# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-12-08** (Tuesday) · information cutoff = the repository as it stands on
2026-12-08 · **`anchor_date` = 2026-12-05** (a **Saturday**) · **anchor 12 758 confirmed cases /
6 332 confirmed deaths** (3 596 recovered, 1 019 suspected cases in isolation) · one pass, one
shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-12-08_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-12-08_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-12-08_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-12-08_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-12-08_full.csv` | 18 |

Code, all under `forecasts/all/scripts/` (the repo convention for the combined run):

* `diagnostics_2026-12-08.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-12-08.py` — the model (numpy seed `20261208`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**. Its level and
  growth inputs are **re-derived from the series inside the script** and asserted against the
  diagnostics, so no level number is typed in by hand.
* `validate_2026-12-08.py` — the self-check; **909 assertions, all pass**, including the Step-4
  reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; no scipy in this image, so the
incomplete-gamma CDF used in §3.5 is coded by series expansion / continued fraction inside the
script).

> **Headline.** **Cases flat, deaths stepped up, and the calendar is about to interfere.** The
> case side behaved: the 2026-12-01 run's `+1` block is six of seven days observed at 392 cases,
> a flat-extrapolated **457.3** against a median of 464 — the **44.4th percentile**, the best
> call in three weeks, and the level blend repaired on 2026-12-01 is therefore **kept unchanged**
> (`LEVEL_C` = **460.6/week**, against 466.0 last run). The death side did not: the same block
> ran **250 deaths in six days** (291.7 extrapolated) against a median of 243 — the **89.4th
> percentile** — and the *same* calendar week scores 89.4 / 91.8 / 79.5 / 71.5 against the `+1`,
> `+2`, `+3` and `+4` of the four most recent runs. **Four consecutive models were low on
> deaths.** Daily death increments ran 40, 40, 47, 49, 31, 43 (41.7/day) against 35.7/day in the
> week before; the anchor-aligned week carries **276 deaths on 440 cases, a ratio of 0.627**
> against a 28-day read of 0.549. The step is **present in both main provinces** (Ituri
> 0.462 → 0.579, North Kivu 0.573 → 0.664), so it is not compositional, and it ran for **five
> consecutive days**, so it is not one batch — but **recoveries jumped with it** (190 in the week
> against 141) and the outcome-unknown pool **fell for the first time in the record** (2 856 →
> 2 830 after rising every week from 2 364 on 17 October), so part of it is outcome-recording
> catch-up. The model therefore carries `RHO0` = **0.568** (death level **261.6/week**, between
> the four-week base of 252 and the last week's 276), `RHO0_SD` raised **0.052 → 0.080**, and a
> deliberately tiny forward drift on the ratio (+0.6 %/week against a raw read of +6.5 %/week)
> **capped at 0.72**, because the outcome-known ceiling is 0.638. The third new thing is the
> **calendar**: the anchor is a **Saturday**, so `+1` is an **8-day** bridging block, and `+3`
> (21–27 Dec) contains Christmas while `+4` (28 Dec – 3 Jan) contains New Year. A named holiday
> reporting-displacement mechanism (`P_HOL` = 0.55) is added, justified by the in-repo record —
> **three of the series' eight reporting-day gaps fall in the Independence-Day and end-July
> holiday fortnights** — and it is the reason the `+3` and `+4` case medians sit 4 % below where
> the latent curve puts them (430 and 423 against 448 and 443 on non-holiday paths).
> Medians: **523 cases / 299 deaths** in the 8-day block to 13 December, cumulative
> **14 172 cases / 7 152 deaths by 27 December** and **14 599 / 7 411 by 3 January**.

---

## 0. What changed since the 2026-12-01 run, and the score

No forecast is mounted under `prior_forecasts/`; the history is scored directly out of
`forecasts/all/*/` by `diagnostics_2026-12-08.py` §7. Percentiles are read off the published
19-point quantile grid by linear interpolation.

**A scoring repair.** Previous runs scored a published `+2` row against the whole span from the
anchor; that is wrong, because a `+k` row for `k ≥ 2` is the increase over the **seven days
ending at the horizon date**, not over `days_from_anchor` days. §7 of the diagnostics now scores
every horizon on **its own block**, which makes three extra horizons per run usable and is why
the table below is four times the size of last week's.

### 0.1 Score of the week 2026-11-30 … 2026-12-06 (six of seven days observed)

`C[12-05] − C[11-29] = 12 758 − 12 366 = 392` cases and `D = 6 332 − 6 082 = 250` deaths in six
days; flat-extrapolated to the seven-day block, **457.3 cases and 291.7 deaths** (Sunday's
day-of-week ratio is 1.000, so a flat extrapolation is unbiased for the missing day).

| run | horizon | cases median | **cases pct** | deaths median | **deaths pct** |
|---|---|---|---|---|---|
| 2026-12-01 | `+1` | 464 | **44.4** | 243 | **89.4** |
| 2026-11-24 | `+2` | 402 | **76.2** | 216 | **91.8** |
| 2026-11-17 | `+3` | 444 | **55.1** | 236 | **79.5** |
| 2026-11-10 | `+4` | 453 | **51.3** | 239 | **71.5** |

**Fully resolved blocks** also scored this run: 2026-11-24 `+1` (9 d) 604 cases / 307 deaths →
85.5 / 70.0; 2026-11-17 `+1` (8 d) 510 / 264 → 42.1 / 40.0 and `+2` (7 d) 480 / 250 → 66.0 /
60.0; 2026-11-10 `+1` (8 d) 512 / 270 → 30.7 / 43.0, `+2` 454 / 239 → 42.2 / 46.7, `+3` 480 /
250 → 57.5 / 55.6.

**Running score of the `+1` case percentile across eleven runs:** 95, 55, 73, 50, 52, 19, 37, 31,
42, 86, **44**. Mean ≈ **53**; mean of the last four ≈ **51**. Deaths `+1`: 80, 55, 65, >95, 55,
5, 54, 43, 40, 70, **89**; mean ≈ **59**, and **the last two and the whole of the 0.1 table sit
high**.

### 0.2 What that says, and what I changed as a result

The case machinery is working and the death machinery is not. The two are therefore treated
differently this week.

1. **The case level blend is left exactly as it was** — weights (fit4, fit5, mean4, last-2-wk,
   EWMA, last-week) = 0.16/0.14/0.12/0.22/0.18/0.18 — because it scored 42nd, 86th and 44th on
   the last three `+1` blocks and was repaired only two weeks ago. `LEVEL_C` falls 466.0 →
   **460.6/week** purely because the inputs moved. Resisting the urge to re-tune a blend that
   just produced a 44th-percentile call *is* the decision.
2. **The death level is rebuilt.** `RHO0` moves from `0.50·(LEVEL_D/LEVEL_C) + 0.50·CFR_28d` to
   `0.50·(LEVEL_D_blend/LEVEL_C) + 0.30·CFR_14d + 0.20·CFR_28d` = **0.56793**, because the 28-day
   window now straddles the step. Death level **243.9 → 261.6/week** (+7.3 %).
3. **`RHO0_SD` 0.052 → 0.080** and **`RHO_DRIFT_SD` 0.012 → 0.030**, because the four ratio reads
   now span 0.549–0.627 where last week they agreed to 0.3 %.
4. **A ratio cap is introduced.** `rho_eff` is clipped to **[0.30, 0.72]**: the eleven death reads
   average +6.5 %/week, but a flat case curve with a ratio growing at that rate would pass the
   **outcome-known ceiling of 0.638** inside three weeks. The read is shrunk by a factor of ten to
   `RHO_DRIFT_MU` = **+0.006/week**.
5. **An end-of-year holiday displacement is added** (`P_HOL` = 0.55; block `+3` sheds
   U(0.02, 0.12), half of it into `+4` and half into January; block `+4` sheds U(0.04, 0.18) into
   January), and `P_MISS` is raised at `+3`/`+4` to **0.10 / 0.14** (§2.4).
6. **`R_PRIOR` is weakened −0.020 → −0.018** and `R_INF_MU` −0.025 → **−0.022**: the control
   evidence deteriorated inside the window (two provincial vaccine stock-outs, a 28 % collapse of
   the contact denominator, armed incursions) even though the counts stayed flat.
7. **Changepoint branches re-balanced** [control 0.40, extension escalation 0.38, Ituri rebound
   0.22] → **[0.36, 0.32, 0.32]** with `P_CP` 0.44 → **0.46** (§2.5).
8. **`COMP_SHRINK` 0.20 → 0.15**: the extension's −10.9 % read is Haut-Uele 38 → 14 and Tshopo
   9 → 2 in two provinces whose detection demonstrably failed inside the week, while North Kivu —
   94 % of the extension — was *exactly* flat (§2.3).
9. **Dispersion up on both metrics**: `L0_SD` 0.090 → **0.095**, `SIG_C` 0.058 → **0.060**,
   `SIG_D` 0.080 → **0.085**, `ASC_SIG` 0.025 → **0.030**, `ASC_D_SIG` 0.022 → **0.026**.
10. **Underreporting:** `CFR_OBS` 0.522 → **0.550** (CV 0.030 → 0.045) and `rho_D` 0.645 →
    **0.665**, so by the CFR identity the case reporting rate **falls** 0.493 → **0.482** (§3.4).
11. **Late reporting:** `PM_SHARE_C` 0.327 → **0.400** — the share of *cases* first detected at
    death rose by a fifth in one week — so `unreported_this_week` for cases rises 0.711 →
    **0.741**; the administrative arms rise to 0.115/0.130 and `P_DRAG` to 0.27; and the holiday
    compresses the effective reporting time in the `+3`/`+4` weeks (§3.5).
12. **Spillover:** `ANY_NEIGHBOUR` imported at `+4` is **0.151** over 29 days against 0.156 over
    28 days, an implied weekly hazard of **0.0395** against 0.0424 — one more week of zero, and a
    marginally lower trajectory. South Sudan's multiplier is raised 0.92 → **0.95** (§3.3).

### 0.3 Other calls that resolved

* **Turning points.** Scoring the 2026-12-01 run's `+1` on **its own** convention (its fixed level
  466.03, its fixed `C` = −0.00258, band ±0.045) with the realised weekly-equivalent of 457.3:
  `lg = ln(457.3/466.03)/1 = −0.0189/wk`, which lies inside `C ± 0.045 = [−0.0476, +0.0424]`, so
  **cases resolve to `continued_trend`** — the regime that run wrote at **0.31**, its
  second-highest after `peak_decline` at 0.35. Deaths: 291.7 against its `LEVEL_D` of 243.91 gives
  `lg = +0.1789/wk`, far above `C + 0.045`, so **deaths resolve to `reacceleration`**, written at
  **0.36** — again that run's second-highest, a hair behind `peak_decline` at 0.37. Both
  resolutions are **provisional**, because the block is six of seven days observed and the seventh
  is extrapolated. The convention is **retained unchanged**; what the resolution says is that the
  near-symmetric `peak_decline`/`reacceleration` split that run wrote was the right shape for
  cases and the wrong *level* for deaths, which is the §0.2 conclusion reached independently.
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-12-06 was 0.043 at `+1`; local 0.000.
  **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-12-05.** The zero record now runs to **167 days / 23.9 weeks** since Uganda's last case
  (2026-06-21), over which DRC has reported a further **11 710** confirmed cases.
* **The Ituri mortality harmonisation did not land, again.** Daily death increments 30 Nov –
  5 Dec were 40, 40, 47, 49, 31, 43 — a level shift, but **no step**: the largest single-day
  change is 18, against a harmonisation of +314. ECDC's entry of 3 December gives Ituri
  **8 320 / 3 932** at 1 December, which is the in-repo *unharmonised* province figure to the
  unit.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases, deaths **and recovered**, 2026-05-14 … **2026-12-05**; the anchor and every weekly total, growth read, fit, CFR read, outcome-pool read, reporting-gap read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the upstream INSP files (latest date 2026-12-05, latest values 12 758 / 6 332 / 3 596) |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°190–N°205** (reporting days 20 Nov – 5 Dec): per-day national counts, community-vs-treatment-centre death splits, province splits and laboratory volume/positivity; the **Ituri and North Kivu provincial cumulative case *and death* series** for 17 Nov – 5 Dec (used for the component split in §2.3 and the provincial death-ratio decomposition in §2.2); the Kenya / Nigeria / Uganda / Switzerland / United Kingdom / France / Germany country records |
| `data/context-summaries/context_summary.json` | daily national and provincial laboratory positivity, contact-follow-up rates **and denominators** 1–5 Dec, burial and swab performance by province, bed occupancy and patient census, point-of-entry completeness and traveller volumes, isolation-transfer rates, the Tshopo sampling collapse of 4 Dec, the Bas-Uele unauthorised-departure surge of 3 Dec, the Rungu and Ango armed incursions, the Lubunga arrests, the Aero Matari access refusal, and the record of the 493 unallocated Ituri deaths |
| `data/npi-summaries/npi_summary.json` | daily alert counts and verification rates (5 347 / 5 728 / 4 487 / 5 651 / 4 625 on 1–5 Dec in seven provinces, **100 % verified**, 9–10 % validated), per-province burial-alert and swab counts and **carry-overs**, the point-of-entry and point-of-control activity log and traveller volumes |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: **North Kivu Ervebo stock 523 (1 Dec) → 213 (2 Dec) → 4 (3 Dec) doses** for a cumulative 7 495 vaccinated; **Haut-Uele 6 099 of 6 100 doses used by 2 Dec, stock zero on 5 Dec**, 4 000 new doses at Durba on 4 Dec and 80 vaccinated on 5 Dec at 87 % of 7 011 pre-registered; Ituri ring opening 5/5, 23/30, 10/16, 26/35, 9/9 on 1–5 Dec; the free-of-charge-care launch in Ituri (30 Nov) |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-12-01_full.csv`, `…/2026-11-24_full.csv`, `…/2026-11-17_full.csv`, `…/2026-11-10_full.csv`, `forecasts/all/reasoning/2026-12-01_all-forecast-full.md` | the four previous combined runs, scored in §0 |

**Note on the feed.** The repository's series runs to reporting day **2026-12-05**, three days
behind the cutoff, and the anchor is a **Saturday**. Two consequences: the `+1` bridging block is
**8 days**, and `current_week_ending` (2026-12-06) is **one day past the anchor**, so the last day
of the late-reporting cohort has **no visible first reports at all** — the opposite of last run.

Kenya (9 confirmed, 2 deaths, no case since 19 Oct), Nigeria (1 confirmed), Switzerland (2 medical
evacuations), France (1 travel-associated, ended), Germany (1 medical evacuation) and the United
Kingdom (1 medical evacuation) share **no land border** with DRC, so under the spec none is in the
neighbour set. They matter as evidence (§3.3), not as rows.

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Updates for Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | latest entry **2026-12-03** (data as of 2 Dec, cut-off 1 Dec), fetched 2026-12-08 | **external check**: DRC **12 484 confirmed cases and 6 162 related deaths**, **identical to the in-repo series at 2026-12-01** (12 484 / 6 162), with the stated increase of **+463 cases and +258 deaths** on the 26 Nov entry matching the in-repo differences exactly; Ituri **8 320 / 3 932**, again the in-repo *unharmonised* province figure; **81.2 %** of identified contacts under follow-up, matching the in-repo 1 December read of 32 065 of 39 496. Besides DRC it reports only the Nigeria case medically evacuated to Switzerland — **no land neighbour**. |
| UKHSA, *Outbreaks under monitoring: week 48 (week ending 29 November 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-48-week-ending-29-november-2026 | fetched 2026-12-08 | **external check**: DRC **12 426 confirmed cases and 6 122 confirmed deaths as of 30 November**, reproduced **exactly** by the in-repo series, with a stated weekly increase of **664 cases and 347 deaths** on week 47 (`12 426 − 11 762 = 664`, `6 122 − 5 775 = 347`). Confirms the series and that the harmonised base is **not** being carried. Uganda's outbreak declared over 27 August (20 confirmed, 2 deaths); Kenya 9 / 2 with no case since 19 October and no transmission outside the cluster; Nigeria 1 case, no additional. WHO risk **very high in DRC**, low globally. No week-49 edition published at the cutoff. |
| CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | assessment still as of **2026-11-02**, checked 2026-12-08 | the published scenario framing **through January 2027**, used **qualitatively**: **Scenario C** (very large, sustained, high-intensity transmission in multiple areas, higher cross-border risk) assessed most likely with moderate confidence, several indicators consistent with Scenario B, **none** with Scenario A, and the caution that an apparent stabilisation "may reflect reporting lags or under-detection rather than real control". The main external reason `R_PRIOR` is only −0.018/week and the `+1` upside is kept generous. No counts taken from it. |
| Al Jazeera, *Africa CDC says Ebola outbreak in DR Congo still not under control*, https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **2026-11-15**, carried forward | public response context, **qualitative only**: over **80 %** of new cases arise outside known contact lists and over **65 %** of deaths occur in the community. Corroborates §3.4 and §3.5 (the in-repo community death share for the cohort week is 0.632). |
| Nsoesie, Beckman, Marsden-Haug et al., *Comparing Observed with Predicted Weekly Influenza-Like Illness Rates during the Winter Holiday Break, United States, 2004–2013*, PLOS ONE 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4674102 | 2015 | **method** for the new holiday mechanism in §2.4/§2.5: the authors treat "the 2-week period that covered New Year's Day" as the disruption window and list **surveillance reporting** alongside mixing and care-seeking among the affected channels. Used for the *shape* of the assumption only; the magnitude comes from the in-repo reporting-gap record. |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: a reporting rate of roughly **0.5** at that date. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk and its time-varying Poisson-regression version; used as the structural template for a crude hazard, not as a numerical neighbour prior. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the **24 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10, carried forward | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for **population-level deployment and activity
counts**; the laboratory material used is **throughput and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-12-08
anchor_date         2026-12-05   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present.  A SATURDAY.)
anchor              12 758 confirmed cases, 6 332 confirmed deaths (3 596 recovered)
horizons +1..+4     2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    8, 15, 22, 29
block length        8, 7, 7, 7 days for the "new" counts
current_week_ending 2026-12-06   (latest Sunday on or before 2026-12-08; ONE DAY PAST the anchor)
horizon_week_ending 2026-12-13, 2026-12-20, 2026-12-27, 2027-01-03  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-11-30 … 2026-12-06**, and because the series ends
2026-12-05 the **last cohort day has no visible first reports**; the cohort shares in §3.5 are
read over the six cohort days that are present and cross-checked against the full
anchor-aligned week.

**Data holes.** The whole series carries **eight** reporting-day gaps in 195 reporting days
(2026-05-17 g3, 06-13 g2, 06-27 g2, 06-29 g2, 07-17 g2, 07-30 g3, 10-09 g3, 11-03 g2) — 11 missing
days in 206 calendar days, **5.3 %**. The last 60 days contain two (2026-10-09, 2026-11-03) and
the **32 days to the anchor contain none**. That is the empirical basis for `P_MISS` at `+1`/`+2`
and, with the clustering of three of the eight around the June/July public holidays, for raising
it at `+3`/`+4` (§2.4).

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending **Saturday**, the anchor's
weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-09-19 | 472 | 67.4 | 224 | 32.0 | 0.475 |
| 2026-09-26 | 395 | 56.4 | 202 | 28.9 | 0.511 |
| 2026-10-03 | 477 | 68.1 | 213 | 30.4 | 0.447 |
| 2026-10-10 | 434 | 62.0 | 222 | 31.7 | 0.512 |
| 2026-10-17 | 477 | 68.1 | 225 | 32.1 | 0.472 |
| 2026-10-24 | 509 | 72.7 | 280 | 40.0 | 0.550 |
| 2026-10-31 | 503 | 71.9 | 262 | 37.4 | 0.521 |
| 2026-11-07 | 453 | 64.7 | 220 | 31.4 | 0.486 |
| 2026-11-14 | 456 | 65.1 | 245 | 35.0 | 0.537 |
| 2026-11-21 | 445 | 63.6 | 242 | 34.6 | 0.544 |
| 2026-11-28 | 497 | 71.0 | 246 | 35.1 | 0.495 |
| **2026-12-05** | **440** | **62.9** | **276** | **39.4** | **0.627** |

**0.627 is the highest ratio in the whole table**; the eleven weeks before it span 0.447–0.550.
Daily increments 30 Nov – 5 Dec: **60, 58, 66, 67, 51, 90** cases and **40, 40, 47, 49, 31, 43**
deaths, with daily `d/c` of 0.667, 0.690, 0.712, 0.731, 0.608, 0.478 — **five consecutive days
above 0.60**. Trailing windows of daily flow:

```
last  2 days  141 cases  (70.50/day = 493.5/wk)   deaths  74  (37.00/day = 259.0/wk)
last  3 days  208        (69.33/day = 485.3/wk)   deaths 123  (41.00/day = 287.0/wk)
last  5 days  332        (66.40/day = 464.8/wk)   deaths 210  (42.00/day = 294.0/wk)
last  7 days  440        (62.86/day = 440.0/wk)   deaths 276  (39.43/day = 276.0/wk)
last 10 days  669        (66.90/day = 468.3/wk)   deaths 389  (38.90/day = 272.3/wk)
last 14 days  937        (66.93/day = 468.5/wk)   deaths 522  (37.29/day = 261.0/wk)
last 21 days 1382        (65.81/day = 460.7/wk)   deaths 764  (36.38/day = 254.7/wk)
last 28 days 1838        (65.64/day = 459.5/wk)   deaths 1009 (36.04/day = 252.2/wk)
```

**The outcome pool.** `cases − deaths − recoveries` at each anchor-aligned week end: 2 364
(17 Oct), 2 453, 2 540, 2 657, 2 725, 2 746, **2 856** (28 Nov), **2 830** (5 Dec). It rose every
week for seven weeks and then **fell**. Weekly recoveries over the same weeks: 174, 140, 154, 116,
143, 182, 141, **190**. Deaths plus recoveries in the anchor week (276 + 190 = 466) **exceed** the
week's 440 cases, where in the week before (246 + 141 = 387) they fell well short of 497. That is
the signature of an outcome-recording catch-up, and it is why §2.2 of the model treats the death
step as **part real, part catch-up**.

Growth reads (`r` per week, natural log; `diagnostics_2026-12-08.py` §4):

```
 7-on- 7  cases  497 ->  440  r = -0.12182   deaths  246 ->  276  r = +0.11507
14-on-14  cases  901 ->  937  r = +0.01959   deaths  487 ->  522  r = +0.03470
28-on-28  cases 1942 -> 1838  r = -0.01376   deaths  987 -> 1009  r = +0.00551
log-linear fit slopes  cases  4wk +0.00034  5wk +0.00279  6wk -0.01187  8wk -0.01245
                      deaths  4wk +0.03738  5wk +0.04576  6wk +0.01666  8wk +0.00776
fit endpoints          cases  4wk 459.20  5wk 460.33   4wk arithmetic mean 459.50
                      deaths  4wk 266.42  5wk 268.66   4wk arithmetic mean 252.25
daily log-linear fits  cases  14d -0.03493  17d +0.11395  21d +0.01129  28d +0.00172
                      deaths  14d +0.17260  17d +0.15341  21d +0.08435  28d +0.04181
   (fitted to the published reporting-day increments, each divided by its own block length)
```

Week-on-week log ratios over the last 11 weeks have sd **0.1130** (cases) and **0.1093**
(deaths); residual sd about the 8-week log-linear fit is **0.0497** and **0.0856**. Day-of-week
ratios since 1 September: Mon 0.980, Tue 0.963, Wed 1.090, Thu 0.990, **Fri 0.949**, **Sat 1.013**,
Sun 1.000. Saturday — the anchor's weekday — is **not** systematically high, so the 90 reported on
Saturday 5 December is a genuinely high day, not a calendar effect.

**The anchor level.** All six inputs are re-derived from the series inside the model script and
asserted against the diagnostics:

```
LEVEL_C  = 0.16 x 459.20 + 0.14 x 460.33 + 0.12 x 459.50 + 0.22 x 468.50
         + 0.18 x 473.67 + 0.18 x 440.00
         = 73.47 + 64.45 + 55.14 + 103.07 + 85.26 + 79.20 = 460.59 cases/week (65.80/day)
LEVEL_D_BLEND
         = 0.16 x 266.42 + 0.14 x 268.66 + 0.12 x 252.25 + 0.22 x 261.00
         + 0.18 x 280.35 + 0.18 x 276.00 = 268.07 deaths/week
RHO0     = 0.50 x (268.07/460.59) + 0.30 x (522/937) + 0.20 x (1009/1838)
         = 0.50 x 0.58202 + 0.30 x 0.55710 + 0.20 x 0.54897
         = 0.29101 + 0.16713 + 0.10979 = 0.56793 reported deaths per reported case
LEVEL_D  = RHO0 x LEVEL_C = 261.58 deaths/week (37.37/day)
```

(`RECENT_C` = 473.67/wk and `RECENT_D` = 280.35/wk are the half-life-3-day EWMAs of the last ten
daily increments, ×7; `LAST2` are the two-week means 468.50 and 261.00.)

**Cross-check on `LEVEL_C`.** The seven daily increments to the anchor are 48, 51, 58, 60, 66, 67,
90. Their **median is 60/day = 420/week** and the 20 %-trimmed mean (dropping 90 and 48) is
60.4/day = **422.8/week**. Both robust estimators now sit **below** `LEVEL_C` = 460.6 — the
reverse of last week — because both discard the single 90 of Saturday 5 December (Ituri 43 against
15 the day before, on the week's highest positivity, 20.3 % of 443 samples) which the 2-week mean
(468.5), the 14-day flow (468.5/wk) and the 28-day flow (459.5/wk) all absorb. `LEVEL_C` sits
4.7 % above the last week and 9.7 % above the robust median. That gap **is** the rule adopted on
2026-12-01 — do not let a short window move the level — and it is the rule that produced this
week's 44th-percentile call, so it is kept.

**Why the death step is believed in part.** Decomposing it by province, from the Ituri and North
Kivu **cumulative death** series in `spread_summary.json`:

| province | week to 2026-11-28 | week to 2026-12-05 | d/c before | d/c after |
|---|---|---|---|---|
| Ituri | 197 cases / 91 deaths | 171 / 99 | 0.462 | **0.579** |
| North Kivu | 253 / 145 | 253 / 168 | 0.573 | **0.664** |
| national | 497 / 246 | 440 / 276 | 0.495 | **0.627** |

The step is in **both** provinces by a similar amount (+0.117 and +0.091), so it is **not** a
composition effect — though composition pushes the same way, because North Kivu's **cumulative**
case fatality is 2 042/3 593 = **56.8 %** against Ituri's 3 994/8 420 = **47.4 %**, and North Kivu
is now **57.5 %** of the national weekly count. Against persistence: the outcome-pool evidence
above, and the hard ceiling that the **outcome-known** ratio 6 332/(6 332 + 3 596) = **0.6378**
places on a sustained weekly `d/c`. `RHO0` = 0.568 is the compromise; `RHO0_SD` = 0.080 is the
honest width; `RHO_CAP` = 0.72 is the ceiling.

**The national drift.** Eleven documented reads — the three ratio reads, the four weekly
log-linear fits and the four daily log-linear fits above:

```
-0.12182, +0.01959, -0.01376,                       (the three ratio reads)
+0.00034, +0.00279, -0.01187, -0.01245,             (weekly fits, 4/5/6/8 weeks)
-0.03493, +0.11395, +0.01129, +0.00172              (daily fits, last 14/17/21/28 increments)
                                          simple mean = -0.00410/week
R0_NATIONAL = 0.70 x (-0.00410) + 0.30 x (-0.018) = -0.00287 - 0.0054 = -0.00827/week
```

The forward prior `R_PRIOR = −0.018/week` is a judgement, named as one, and **weaker than last
week's −0.020** for dated reasons inside the window (§2.4).

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.00827/week = −0.001181/day` gives `Rt = (1 + r·θ)^k = (1 − 0.006677)^2.707 = **0.9820**`.
At the raw read of −0.00410/week the proxy is **0.9911**; `R_INF_MU = −0.022/week` corresponds to
**Rt ≈ 0.953**. The implied halving time at the central rate is **84 weeks** — still the correct
way to say "the reported case curve is flat".

The eleven **death** reads average **+0.06500/week**, which is what pushed `RHO_DRIFT_MU` off
zero — but only to **+0.006**, a tenth of the read, for the ceiling reason given above.

### 2.3 Composition: Ituri versus the extension

Rebuilt from the Ituri and North Kivu **provincial cumulative series** (sitreps N°187–N°205) plus
the per-day province splits in the national entry. Both anchor-aligned weeks reconcile **exactly**
to the national series:

| week ending | Ituri | North Kivu | Haut-Uele | Tshopo | extension | national | Ituri share |
|---|---|---|---|---|---|---|---|
| 2026-11-28 | 197 | 253 | 38 | 9 | 300 | 497 | 0.396 |
| **2026-12-05** | **171** | **253** | **14** | **2** | **269** | **440** | **0.389** |

(`197 + 253 + 38 + 9 = 497` and `171 + 253 + 14 + 2 = 440`, no rescaling needed.)

```
COMP_READ_I = ln(171/197) = -0.14154/week     COMP_READ_E = ln(269/300) = -0.10907/week
LVL_I_RAW   = 0.5 x 171 + 0.5 x (197+171)/2 = 177.50
LVL_E_RAW   = 0.5 x 269 + 0.5 x (300+269)/2 = 276.75
scale       = 460.59 / 454.25 = 1.01396   ->   LVL_I = 179.98, LVL_E = 280.61
mbar        = (179.98 x (-0.14154) + 280.61 x (-0.10907)) / 460.59 = -0.12176
R_I_MU = R0_NATIONAL + 0.15 x (-0.14154 + 0.12176) = -0.00827 - 0.00297 = -0.01124
R_E_MU = R0_NATIONAL + 0.15 x (-0.10907 + 0.12176) = -0.00827 + 0.00190 = -0.00637
check: (179.98 x (-0.01124) + 280.61 x (-0.00637)) / 460.59 = -0.00827 == R0_NATIONAL  (exact,
        asserted in the script)
```

`COMP_SHRINK` is **cut** 0.20 → **0.15**, and the surviving tilt is only ±0.2 %/week, because
this week's component read is almost certainly **not** a transmission signal:

* **North Kivu — 94 % of the extension — was exactly flat**, 253 → 253, and its *contact list
  grew* (17 955 on 1 Dec → 18 360 on 2 Dec → 18 872 on 4 Dec) while carrying the country's
  **lowest** follow-up rate (76.4–78.1 %);
* the whole of the extension's fall is **Haut-Uele 38 → 14** and **Tshopo 9 → 2**, in two
  provinces whose detection demonstrably failed inside the week: Haut-Uele ran **three of its 13
  laboratories (23 %)** on 3 December and its point-of-entry completeness fell **82 % → 71 %**
  (12 of 17 points) by 5 December; Tshopo sampled **two of its 19 validated suspected cases
  (11 %)** on 4 December, took **no post-mortem swab at all** that day and carried over **all 12**
  of its safe-burial alerts;
* **Ituri's own −14.2 %** arrives with a contact list that collapsed **17 568 → 9 252 → 6 756
  (−62 %)** in four days, and the week ended with **43 Ituri cases on 5 December against 15 on
  4 December**.

So this week the composition read is mostly a *detection* read, and it is given little weight.

### 2.4 Surveillance, response, the holidays and the harmonisation

**Testing stayed wide; positivity eased.** Weekly laboratory volume and positivity parsed from the
sitreps: week to 28 Nov **3 560 samples (508.6/day), 497 positive, 13.96 %**; week to 5 Dec
**3 608 samples (515.4/day), 440 positive, 12.20 %**. Daily positivity 30 Nov – 5 Dec: 12.4, 10.7,
11.6, 13.6, **8.1**, **20.3 %**. Alert volume **rose sharply**: 5 347, 5 728, 4 487, 5 651, 4 625
notified on 1–5 December in seven provinces, **100 % verified** on every day, 9–10 % validated as
suspected cases.

**What improved in the window, all dated.** No new health zone for a fortnight (**69 of 178**,
38.8 %, and 249 of 3 104 health areas, unchanged on every day 30 Nov – 5 Dec); bed pressure easing
in both main provinces (North Kivu **718 patients / 74 % occupancy on 1 Dec → 613 / 63 % on
5 Dec**; Ituri **370 / 34 % → 312 / 29 %**); the suspect-isolation census down **2 208 (21 Nov) →
1 019 (5 Dec)**; North Kivu's transport reinforced (**100 motorcycles and five ambulances**
delivered 2 December, 21 of 22 ambulance calls met on 5 December); **4 000 new Ervebo doses** at
Durba on 4 December; Ituri ring opening at **9 of 9** on 5 December; free-of-charge care launched
officially in Ituri on 30 November.

**What argues the other way, all dated.** **Both growth provinces ran out of vaccine inside the
window**: North Kivu's Ervebo stock fell **523 (1 Dec) → 213 (2 Dec) → 4 doses (3 Dec)** for a
cumulative 7 495 vaccinated, and Haut-Uele had used **6 099 of its 6 100 doses by 2 December** and
stood at **zero on 5 December** with coverage stalled at 87 % of 7 011 pre-registered. **National
contact follow-up stayed below the 95 % threshold on every day** (81.2 %, 80.3 %, 82.x %, 82.4 %,
81.x %) and the **denominator collapsed 39 496 → 28 319 (−28 %)** in four days, entirely in Ituri
(−62 %). **About half of investigated suspected cases stayed outside isolation** — 280 of 531.
**Tshopo's sampling collapsed** on 4 December. **Bas-Uele** recorded **18 unauthorised departures
among 23 isolation exits** on 3 December and produced **neither burial nor swab** for its single
death alert on 4 December. **Burial-alert backlogs grew in North Kivu** (65 carried over on 2 Dec,
86 on 4 Dec, 87 on 5 Dec) and Ituri carried 12 over on 5 December with 13 swab failures.
**Security:** armed incursion in the Sasa chiefdom (Ango, Bas-Uele) on 1–2 December; an incursion
in Rungu (Haut-Uele) that **emptied the Mambunga and Vube health areas and scattered their listed
contacts and community relays**; attempted sabotage of the Ngongolio health centre (Beni) on
1 December; persistent threats on the Butembo axis on 4–5 December; **two treating physicians
arbitrarily arrested** in Lubunga (Tshopo) on 3–5 December; and on 5 December the response team
was **refused access by the security services** to a notified lifeless body at the Aero Matari
point of control (Isiro), so that alert could be neither investigated nor sampled. **Unpaid
September/October bonuses** are recorded on 5 December as causing **general demotivation** of
front-line providers. **Standing backlog:** the Ituri health-zone table still carries **493
confirmed deaths "to be allocated"**.

**Pharmaceutical effect within the window: assessed, and judged to have gone backwards.** This is
a change from last week. The campaign had shifted toward rings around cases, and that continued
(Ituri 5/5, 23/30, 10/16, 26/35, 9/9 rings opened on 1–5 December; North Kivu 14 of 25 and 15 of
23). But **the two provinces that matter both exhausted their Ervebo stock inside the window** —
North Kivu down to four doses on 3 December, Haut-Uele to zero on 5 December before resupply — so
for several days ring vaccination in the growth province could not proceed at all. With a ~15-day
generation interval, almost none of this can show in **reported** counts before the end of the
window in any case. The forecast therefore still carries **no explicit pharmaceutical effect
term**; what vaccination does is enter (a) the `control` changepoint branch, **cut** 0.40 → 0.36
for the stock-outs, and (b) the −0.018/week forward prior, **weakened** from −0.020. Both are
stated as judgements.

**The end-of-year holidays — a new, named mechanism.** Block `+3` is 21–27 December and contains
**Christmas**; block `+4` is 28 December – 3 January and contains **New Year**; the `+4` horizon
day is the Sunday after New Year. Two things motivate an explicit term:

* **In-repo precedent.** **Two** of the series' **eight** reporting-day gaps fall squarely in a
  public-holiday fortnight — **2026-06-27 (gap 2)** and **2026-06-29 (gap 2)**, either side of
  Independence Day (30 June) — and a **third**, the 3-day gap reported on **2026-07-30** that
  arrived as a **245-case, 100-death batch** covering 28–30 July, falls in the run-up to Parents'
  Day (1 August); that third attribution is weaker and is flagged as such. The remaining five
  (2026-05-17, 06-13, 07-17, 10-09, 11-03) have no holiday association. So the base rate of gaps
  is ~5 % of days and the holiday-fortnight rate is several times that, on a small sample. The
  pattern is *dip, then batch* — a displacement, not a loss, which is how it is modelled.
* **Published method.** Nsoesie et al. (PLOS ONE 2015) treat "the 2-week period that covered New
  Year's Day" as the surveillance-disruption window and name **surveillance reporting** among the
  affected channels.

Implementation (§2.5): `P_HOL = 0.55`; on holiday paths block `+3` sheds **U(0.02, 0.12)** of its
reported flow, half of which lands in `+4` and half in January, and block `+4` sheds
**U(0.04, 0.18)** into January. Realised effect on the medians: the `+3` case median is **430
against 448** on non-holiday paths (**−4.0 %**) and the `+4` median **423 against 443**
(**−4.5 %**). `P_MISS` is raised to **0.10** and **0.14** at those horizons against a base rate of
~5 %. The counterpart upside — a year-end consolidation producing a batch — is carried by the
slightly raised dump probabilities (`P_DUMP_C` 0.060 → 0.065, `P_DUMP_D` 0.032 → 0.040) and by the
harmonisation branch below.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
that raised Ituri's cumulative deaths **3 436 → 3 750 (+314)**; N°170 reverted to 5 103, and
**every sitrep through N°205 of 5 December stays on the unharmonised base** (the week's death
increments are a level shift, not a step: the largest single-day change is 18). Both external
trackers reproduce the in-repo series exactly again (UKHSA week 48: 12 426 / 6 122 at 30 November;
ECDC 3 December entry: 12 484 / 6 162 at 1 December with Ituri at 8 320 / 3 932). A
constant-hazard read over **36** reporting days of non-occurrence would put the forward hazard
near 0.014/week → P ≈ 0.055 over four weeks; but the window now contains the **year end**, the
natural occasion for an annual consolidation, so `P_HARM` is set **0.07 → 0.08** and the block
weights are tilted **later** ([0.22, 0.24, 0.26, 0.28] against [0.30, 0.27, 0.23, 0.20]). The step
is drawn as `314 × U(0.75, 1.45)` and split across two blocks with probability 0.40. **No case
step is carried**: N°169's case total matched the series exactly.

### 2.5 Model (`all_forecast_2026-12-08.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric path
whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.095
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.048
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.78
R_INF ~ N(-0.022, 0.042)                                                    RW_SD = 0.036
changepoint with P_CP = 0.46 at a uniform time in the window, branch probabilities
   [control 0.36, extension escalation 0.32, Ituri rebound 0.32]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.030/wk (cases), ASC_D_SIG = 0.026/wk (deaths)
deaths:  rho_eff(t) = clip( RHO0*exp(N(0,0.080)) * exp(t*rho_drift), 0.30, 0.72 )
         lamD(t) = rho_eff(t) * lamC(t - LAG_D) * [lamC(0)/lamC(-LAG_D)] * exp(A_D - A_C)
         LAG_D = 5 days;  rho_drift ~ N(+0.006, 0.030)
```

The bracketed factor renormalises **per path**, so `lamD(0) = rho·lamC(0)` exactly (asserted in
the script): the lag changes the forward dynamics, not the anchor.

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.060, SIG_D = 0.085
missing horizon day   P_MISS = [0.04, 0.05, 0.10, 0.14]; the block loses U(0.7,1.0) days of its
                      own daily flow to the next block
deferral              P_DEFER = 0.13, U(0.05, 0.22) of a block slips into the next; the anchor
                      block -- same 8-day length as block 0 -- carries the same draw IN
holiday displacement  P_HOL = 0.55; block +3 sheds U(0.02,0.12) (half to +4, half out of the
                      window); block +4 sheds U(0.04,0.18) out of the window
backlog dump          P_DUMP_C = 0.065 x U(0.04,0.16); P_DUMP_D = 0.040 x U(0.04,0.18)
Ituri harmonisation   deaths only, as 2.4, P_HARM = 0.08, block weights [.22,.24,.26,.28]
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-12-08_full.csv` (16 rows)

Medians and 90 % intervals of the written rows (**`+1` is an 8-day block**, the rest 7 days):

| horizon | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|
| +1 2026-12-13 (8 d) | **523** [426, 635] | **13 281** [13 184, 13 393] | **299** [230, 394] | **6 631** [6 562, 6 726] |
| +2 2026-12-20 (7 d) | **455** [347, 595] | **13 739** [13 575, 13 937] | **263** [193, 370] | **6 897** [6 779, 7 081] |
| +3 2026-12-27 (7 d) | **430** [295, 627] | **14 172** [13 903, 14 521] | **250** [169, 384] | **7 152** [6 972, 7 440] |
| +4 2027-01-03 (7 d) | **423** [261, 696] | **14 599** [14 190, 15 178] | **249** [152, 425] | **7 411** [7 146, 7 808] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 65.80` cases/day at the anchor; the block is
eight days with mid-point 4.5 days out, so
`8 × 65.80 × exp(−0.00827 × 4.5/7) = 526.4 × 0.99470 = 523.6`, and the observation layer (the
deferral carry-in roughly offsetting the missing-day loss) leaves the median at **523.3 → 523**.
Per day that is **65.4/day**, against 62.9/day realised over the last 7 days, 66.9/day over 14 and
65.6/day over 28. Deaths: `LEVEL_D/7 = 37.37`/day,
`8 × 37.37 × exp(−0.00227 × 4.5/7) = 298.9 × 0.99854 = 298.5` → **299**. Excluding harmonisation
paths entirely the death medians would be **298 / 261 / 248 / 245** with 90 % bands [230, 382],
[193, 351], [169, 361], [151, 398].

Weekly-equivalent median flows across the four blocks: **457.9, 455.3, 429.8, 423.3** cases and
**261.6, 262.7, 250.3, 248.5** deaths. The 5 % step down between `+2` and `+3` is the **holiday
displacement**, not the latent curve: on non-holiday paths the `+3` and `+4` case medians are
**448** and **443**. Deaths edge up 0.5 % from `+1` to `+2` because the `+1` block is eight days
long and the 5-day death lag puts its average slightly early on the curve; the validator allows
exactly that 1 % tolerance on deaths and none on cases.

**Scenario readouts against the written `+1` distribution** (what the forecast says about the
8-day block 2026-12-06 … 2026-12-13):

| scenario | 8-day block | percentile |
|---|---|---|
| *cases* flat at the EWMA (473.7/wk) | 541.3 | **61.7** |
| *cases* flat at the two-week mean (468.5/wk) | 535.4 | 58.0 |
| *cases* last run's central level (466.0/wk) | 532.6 | 56.1 |
| *cases* the central path (460.6/wk, −0.83 %/wk) | 523.6 | 50.2 |
| *cases* flat at the four-week mean (459.5/wk) | 525.1 | 51.2 |
| *cases* flat at the last 8 observed days (504) | 504.0 | 37.1 |
| *cases* flat at the last observed week (440/wk) | 502.9 | 36.3 |
| *cases* flat at the robust median of the last 7 days (420/wk) | 480.0 | **23.0** |
| *deaths* flat at the last 6 days (41.67/day) | 333.3 | **75.6** |
| *deaths* flat at the last observed week (276/wk) | 315.4 | 63.5 |
| *deaths* the central path (261.6/wk) | 298.5 | 49.6 |
| *deaths* flat at the two-week mean (261/wk) | 298.3 | 49.4 |
| *deaths* flat at the four-week mean (252.25/wk) | 288.3 | 40.7 |
| *deaths* last run's central level (243.9/wk) | 278.7 | **32.7** |

So this run's central statement is **"cases flat at about 461 a week; deaths stepped up to about
262 a week"**. It puts about **36 %** on the case block coming in at or below a flat continuation
of the last week, and about **24 %** on the death block coming in at or above a continuation of
the last six days — which is the correct posture after four consecutive runs that were low on
deaths but well calibrated on cases.

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence at
`+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `12 758 + 426 = 13 184` and
`12 758 + 635 = 13 393`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 14 190 is **1 432** above the anchor, whereas
adding the four `new` lo90s (426 + 347 + 295 + 261) would give **1 329**, because no single path
sits at the 5th percentile of every block. Cumulative quantiles are ≥ anchor and non-decreasing
across horizons at every level.

**Interval width across horizons.** The 90 % width of `new` cases is **39.8 %, 54.6 %, 77.3 %,
102.9 %** of the median; for deaths **54.8 %, 67.1 %, 85.8 %, 109.8 %**. Four things widen them:
the drift random walk (`RW_SD = 0.036/week`) integrates to a log-level sd growing like `t^{3/2}`;
the ascertainment walk adds `0.030·√t`; the changepoint mixture (P = 0.46) has had more time to
bite; and at `+3`/`+4` the **holiday displacement** adds a bimodal component of its own. What does
**not** widen is the one-off block noise — indeed it *shrinks* from `+1` to `+2` because the `+1`
block is longer (`SIG·√(7/8)`), which is why the `+1` width is not as narrow as the pure process
noise would suggest. **Deaths are wider than cases at every horizon this run**, which is new: they
carry `RHO0_SD = 0.080` on the level ratio (against 0.052 last week), their own ascertainment
walk, a larger block noise and the harmonisation branch. The `+1` log sd is **0.121** for cases
and **0.164** for deaths, against the series' own week-on-week log sds of 0.113 and 0.109.

**Backlog/testing/truncation artifacts handled explicitly:** the eight reporting-day gaps motivate
`P_MISS`, and their holiday clustering motivates its rise at `+3`/`+4`; the growing burial-alert
carry-overs in North Kivu (65 → 86 → 87) and Ituri's 12 are the directly observed transfer that
motivates `P_DEFER`; the pending Ituri harmonisation is the one named backlog; the Christmas/New
Year displacement is the one named calendar artifact; and the recent level is read in the light of
§3.5 (see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-12-08_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 456 → 445 → 497 → **440**;
7-on-7 **−12.2 %**, 14-on-14 **+2.0 %/wk**, 28-on-28 **−1.4 %/wk**; fitted slopes +0.03 % (4 wk),
+0.28 % (5 wk), −1.19 % (6 wk), −1.25 % (8 wk) and −3.5 %, +11.4 %, +1.1 %, +0.2 % on the last
14/17/21/28 **daily** increments; eleven-read mean **−0.41 %/week**; model current rate
**−0.83 %/week**, Rt proxy **0.982**. The distinctive feature is that the *national* curve is flat
while its *components* are now all pointing down for different reasons: Ituri −14.2 %/week on a
collapsing contact list, North Kivu exactly flat, Haut-Uele and Tshopo −66 % on failed detection.
*Deaths:* 245 → 242 → 246 → **276**; 7-on-7 **+11.5 %**, 14-on-14 **+3.5 %/wk**, 28-on-28
**+0.6 %/wk**; the eleven-read mean is **+6.50 %/week** — the first time in this task's history
that the two metrics' reads point in opposite directions by this much. The death series is the
noisier of the two about trend (residual sd about the 8-week fit 0.0856 against 0.0497).

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the
horizon — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in
§3.1 (at `+1`, `new × 7/8`). Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 460.6 (cases) or LEVEL_D = RHO0*LEVEL_C = 261.6 (deaths)
C    = -0.00827 (cases)  /  -0.00227 (deaths; = R0_NATIONAL + RHO_DRIFT_MU)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**: the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw, and the **one-off
reporting layer is included** (the spec defines the regimes on the reported series and says
reporting artifacts can change them, so block noise, the deferral, the missing-day carry-forward,
the **holiday displacement**, the dump and the harmonisation step are all inside `new_k`). One
change: `REF_D` is now the model's own anchor death flow `RHO0 × LEVEL_C` = 261.6 rather than the
six-term death blend (268.1). Last run the two coincided; this run they differ by 2.4 %, and using
the blend would have biased `peak_decline` upward by construction.

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.34 | 0.66 | 0.03 | 0.32 | 0.31 |
| cases | +2 | 0.43 | 0.57 | 0.04 | 0.27 | 0.26 |
| cases | +3 | 0.44 | 0.56 | 0.03 | 0.34 | 0.19 |
| cases | +4 | 0.43 | 0.57 | 0.03 | 0.34 | 0.20 |
| deaths | +1 | 0.26 | 0.74 | 0.01 | 0.36 | 0.37 |
| deaths | +2 | 0.40 | 0.60 | 0.01 | 0.28 | 0.31 |
| deaths | +3 | 0.44 | 0.56 | 0.01 | 0.33 | 0.22 |
| deaths | +4 | 0.44 | 0.56 | 0.01 | 0.32 | 0.23 |

**Reading them.**

* **`plateau` is a sliver again, and that is arithmetic.** With `C = −0.00827` for cases the
  `continued_trend` set is `lg ∈ [−0.0533, +0.0367]` and `plateau` is `{|lg| ≤ 0.045}` **minus**
  that — the band `(0.0367, 0.0450]`, of width **0.0083**. For deaths `C = −0.00227` leaves a
  sliver of width **0.0023**, so deaths' `plateau` is 0.01 and cases' is 0.03–0.04. When the
  current regime is itself near-flat, "the curve goes flat" *is* the current regime. Both widths
  are printed explicitly by the model script.
* **At `+1` and `+2` `peak_decline` and `reacceleration` are near-symmetric** (0.32/0.31 and
  0.27/0.26 for cases; 0.36/0.37 and 0.28/0.31 for deaths) — the right signature of a central rate
  near zero with a band of ±4.5 %/week.
* **At `+3` and `+4` the case split becomes markedly asymmetric** (0.34 against 0.19–0.20), and
  **that asymmetry is entirely the holiday displacement**. The latent-only classification — the
  same paths with the one-off reporting layer removed — gives `peak_decline / reacceleration` of
  **0.294 / 0.255** at `+3` and **0.302 / 0.261** at `+4`, i.e. near-symmetric. The spec says the
  regimes live on the *reported* series and that reporting artifacts can change them; this is the
  clearest example this task has produced, and it is stated rather than hidden.
* **Deaths carry more `any_substantial_change` than cases at `+1`** (0.74 vs 0.66) purely because
  the death block is wider (90 % width 54.8 % of the median against 39.8 %), so more mass escapes a
  band of fixed width. Excluding the harmonisation paths, deaths `+1` barely moves, so the
  harmonisation branch is worth under 0.01 of the `+1` reacceleration.
* **`peak_decline` can be read straight off the written Numbers quantiles.** At `+1` the case
  boundary is the weekly flow `460.6 × exp((−0.00827 − 0.045) × 8/7) = 433.4`, i.e. an 8-day block
  of **495.3**; the mass of the written `+1` `new` distribution below that is **0.315** against a
  written `peak_decline` of **0.32**. The same check at `+2`, `+3`, `+4` gives case boundaries of
  410.9, 389.6, 369.4 and masses 0.267, 0.341, 0.337 against written 0.27, 0.34, 0.34; for deaths
  the boundaries are 283.2 (block), 236.4, 225.5, 215.1 and the masses 0.364, 0.284, 0.331, 0.321
  against written 0.36, 0.28, 0.33, 0.32. **All sixteen agree.**
* **The latent-only sensitivity is printed rather than hidden.** With the one-off reporting
  accidents removed, cases `continued_trend` would read 0.400 / 0.431 / 0.416 / 0.404 and deaths
  0.330 / 0.449 / 0.459 / 0.444. The difference at `+1` (+0.06 for cases, +0.07 for deaths) **is**
  the reporting-artifact contribution to `any_substantial_change` at the shortest horizon.

### 3.3 Spillover — `forecasts/all/spread/2026-12-08_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported **11 710** further confirmed cases and **no land neighbour has reported a single
confirmed BDBV case**. ECDC's 3 December entry mentions only the Nigeria/Switzerland medevac
besides DRC; UKHSA week 48 lists Uganda's outbreak as over, Kenya with no case since 19 October and
no transmission outside its cluster, and Nigeria with no additional case. Weighting each elapsed
week by that week's DRC case flow relative to the anchor week gives **26.63 anchor-week
equivalents** of zero. Against a lognormal prior on the all-neighbour weekly hazard (median 0.10,
90 % 0.02–0.40), the zero-count posterior mean is **λ_A = 0.04522/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
thirteen weeks to 2026-12-05 — the Kenya index transiting Kampala on 2 October and the Nigeria
index flying out of Uganda on 3 October — give 0.154/week, trimmed to **0.120/week** because both
downstream chains are closed and Uganda's 1 November measures have now been in force five weeks.
Multiplying by `P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives
**λ_B = 0.03300/week**. Blending `λ_ANY = 0.66·λ_A + 0.34·λ_B = **0.04106/week**`, with the weight
on the zero record raised 0.65 → 0.66 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using the **2-week mean** weekly
confirmed cases from §2.3 plus an undetected floor of 3/week per province (Ituri 187.0,
North Kivu 256.0, Haut-Uele 29.0, Tshopo 8.5, Bas-Uele 3.0, Ubangis 3.0, South Kivu 3.0). The
corridor weights `w_ip` are **static geography plus the mobility README** and are carried over
unchanged from the 2026-11-24 run; what moves is the provincial flow vector and one multiplier.
Shares are `E_i^0.75` (flattened, because corridor volume is not linear in case flow):

| neighbour | E_i | share | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|---|---|
| **Uganda** | 262.7 | 0.570 | 0.02341 | 0.353 | 0.026 → 0.048 → 0.069 → **0.090** | 0.021 |
| **South Sudan** | 63.5 | 0.197 | 0.00807 | 0.700 | 0.009 → 0.017 → 0.025 → **0.032** | 0.011 |
| **Rwanda** | 24.0 | 0.095 | 0.00389 | 0.176 | 0.004 → 0.008 → 0.012 → **0.016** | 0.002 |
| **Burundi** | 9.7 | 0.048 | 0.00197 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Central African Republic** | 7.5 | 0.040 | 0.00163 | 0.000 | 0.002 → 0.003 → 0.005 → **0.007** | 0.002 |
| **Tanzania** | 3.2 | 0.021 | 0.00085 | 0.000 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Republic of the Congo** | 1.9 | 0.014 | 0.00057 | 0.000 | 0.001 → 0.001 → 0.002 → **0.002** | 0.001 |
| **Zambia** | 1.4 | 0.011 | 0.00046 | 0.000 | 0.001 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Angola** | 0.5 | 0.005 | 0.00021 | 0.422 | 0.000 → 0.000 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | — | — | 0.045 → 0.082 → 0.118 → **0.151** | 0.040 |

**Continuity with last run.** `ANY_NEIGHBOUR` imported at `+4` is 0.151 over **29** days against
0.156 over **28** days last week. Implied weekly hazards: `−ln(1 − 0.156)/4 = 0.0424` then
`−ln(1 − 0.151)/4.143 = 0.0395`. One more week of zero pulls λ_A down and the slightly lower
trajectory written into §3.1 does not push it back; the net is a **7 % cut** in the weekly hazard.

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **57 %** of all neighbour hazard, unchanged in share, with an exposure that
  stays North Kivu-dominated (its Ituri share 0.373 → **0.353**). The seven DRC→Uganda crossings in
  the mobility README carry **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe and
  Kamango/Busunga in Beni/Mutwanga — the health zones now driving the national count. The corridor
  multiplier is held at **0.80** despite five weeks of Ugandan measures because the DRC side is not
  getting tighter: persistent security threats against health providers on the **Butembo axis** on
  4 and 5 December, an attempted sabotage of the **Ngongolio health centre (Beni)** on 1 December,
  and the **Butuhe point of control**, last reported non-functional on 23 November, closed since
  26 September. North Kivu alone moved **109 205 travellers** through its points of entry on
  1 December at ~98 % screening.
* **South Sudan** keeps the second rank and is revised **up** on the multiplier (0.92 → **0.95**)
  for a detection reason rather than an incidence one: Haut-Uele ran **three of its 13
  laboratories** on 3 December, its point-of-entry completeness fell **82 % → 71 %** by 5 December
  on **87 668** travellers, an armed incursion **emptied the Mambunga and Vube health areas
  (Rungu)** on 1 December and scattered their listed contacts and community relays, and on
  5 December the response team was **refused access by the security services** to a notified
  lifeless body at the Aero Matari point of control (Isiro). Its exposure is **70 %** Ituri-driven
  and it shares the highest `q_local` (0.52) with CAR. The published 12-week ≈69 % figure from the
  June modelling study has now failed for 24 weeks and its **level** is not used; its **ranking**
  (South Sudan ≫ Rwanda ≫ Burundi) is, and the validator asserts it.
* **Rwanda** is essentially unchanged (share 0.093 → **0.095**): 70 % of its exposure weight sits
  on North Kivu, which was flat this week. Its multiplier stays 0.75 for dense surveillance and it
  keeps the lowest `q_local` (0.24).
* **Central African Republic** is held at 1.00. Nord-Ubangi's **GeneXpert was installed at Yakoma
  on 4 December** but its detection kits and reagents remain a pending request to WHO and IMA, so
  confirmation capacity there is still contingent; Sud-Ubangi's contact indicators were **"not
  available" on every day 1–5 December** and its assessed private facilities returned an
  infection-prevention score of **6 %** on 4 December.
* **Burundi and Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29 but
  which is **absent from the national alert table on every day of the window** and reports the
  country's lowest point-of-entry completeness (**56 %**); its undetected floor stays at the full
  3/week.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals, each under
  0.3 % at `+4`.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and
each is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it at or below the independent sum. Because the CSV carries three decimal places and
nine hazards of 2×10⁻⁴ … 2.3×10⁻² round to a sum that can move by up to 0.0045, the Fréchet bounds
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` are **re-imposed on the rounded values** before `ANY` is
written (the clip is then made monotone by a running maximum). The written values satisfy the
bounds at every horizon: `+1` 0.026 ≤ 0.045 ≤ 0.046; `+2` 0.048 ≤ 0.082 ≤ 0.084; `+3`
0.069 ≤ 0.118 ≤ 0.124; `+4` **0.090 ≤ 0.151 ≤ 0.162**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally
acquired case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is
**0.000 at +1** (the 8-day block is shorter than the 11-day lag) and 0.008 / 0.024 / 0.040
thereafter; `local ≤ imported` holds by construction and is asserted, as is the all-zero `+1`
column. The conditional-on-importation record is not negligible — Uganda's May importation produced
5 local cases and Kenya's October index produced 8 secondary cases — which is why `q_local` is
0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the mobility
file does not cover and which are the likeliest route for an unobserved importation; neighbour-side
testing capacity and case definitions, so a neighbour's *detection* probability is assumed rather
than measured; whether Uganda's 1 November measures are being enforced at the Beni-area crossings,
and what traffic has used the closed Butuhe axis since 26 September; South Sudan's and CAR's
border-district surveillance, for which the repository carries no indicator at all; whether the
end-of-year holidays change cross-border movement in either direction, which no in-repo source
addresses; and whether anything has changed in any neighbour since **2026-11-15**, the latest
report date on any non-DRC country entry in the repository. The level of `ANY` is therefore the
least evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-12-08_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-12-05** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.665, sigma 0.440)        90% CI ~ [0.49, 0.80]
CFR_obs  ~ 0.550 * lognormal(cv 0.045)
rho_C    = rho_D * CFR_true / CFR_obs * lognormal(sigma 0.11)   [the extra sigma carries the
           direct case-side signals that do not run through the CFR identity]
```

**The `CFR_obs` read (0.550, up from 0.522)** triangulates: published cumulative
`6 332/12 758 = 0.4963`; with the pending Ituri harmonisation `6 646/12 758 = 0.5209`; 28-day
`1 009/1 838 = 0.5490`; 14-day `522/937 = 0.5571`; last 7 days `276/440 = 0.6273`; and an upward
pull from the confirmed cases whose outcome is still pending — **2 830 of the 12 758 confirmed
cases have no recorded outcome** and the series separately reports **1 019** suspected cases in
isolation at the anchor. The outcome-known ratio `6 332/(6 332 + 3 596) = 0.6378` is an upper
bound only, because recoveries are reported far later than deaths. 0.550 sits **just above the
28-day read and just below the 14-day read**; the 7-day read of 0.627 is given little weight,
because one week of outcome catch-up should not move a *cumulative* nowcast, and the CV is raised
0.030 → 0.045 to carry the disagreement.

**The signals behind `rho_D = 0.665`** (up from 0.645, with sigma 0.455 → 0.440). Three movements
toward better death ascertainment and five against:

* **Reported deaths rose 12 % in a week** while the **community share of confirmed deaths fell
  0.655 → 0.623** (172 community against 104 in-centre across all seven reporting days), i.e. a
  smaller share of counted deaths relies on a post-mortem swab;
* **recoveries rose 35 %** and the outcome-unknown pool fell for the first time, so the *outcome*
  side of the death count caught up;
* **North Kivu's burials ran near-complete**: 66 of 68 alerts (1 Dec, 58 swabbed), 78 of 80 (2 Dec,
  75 swabbed), 74 of 80 (3 Dec, 92 %), 80 burials on 5 December.
* Against that: **Tshopo took no post-mortem swab at all on 4 December** and carried over all 12
  of its burial alerts, resuming at two swabs of 13 alerts on 5 December; **Bas-Uele's single death
  alert on 4 December produced neither burial nor swab**, explicitly attributed to weak community
  engagement and weak upward alert reporting; **Ituri ran 62–86 % burial completion** with 11–19
  swab failures a day and 12 alerts carried over on 5 December; **one North Kivu body was neither
  swabbed nor secured after community resistance** on 1 December and two more at Kyondo and
  Mabalako on 4 December; **seven bodies intercepted in Ituri on 3 December** (Ariwara/Ombayi,
  Mandima/Bela, some linked to presumed ADF/NALU attacks) were moved or transferred **without
  immediate swabbing**; and on 5 December a body notified at the **Aero Matari military camp**
  could not be reached at all.

Net: **+0.020**, the largest single-week move in `rho_D` this task has made, and it is driven by
the *observed count of deaths going up* rather than by the burial indicators, which are mixed.

**Signals behind the case side** (carried through the extra σ, raised 0.10 → 0.11, rather than the
CFR identity): the **share of cases first detected at death rose 0.327 → 0.391** in one week
(172 community deaths among 440 confirmed cases); the **contact denominator fell 28 % nationally
and 62 % in Ituri** in four days while the published rate held up on the shrinking base;
**280 of 531 investigated suspected cases stayed outside isolation**; **Tshopo sampled two of its
19 validated suspected cases** on 4 December; **Bas-Uele recorded 18 unauthorised isolation
departures among 23 exits** on 3 December with 47 suspects still in ordinary health structures;
**South Kivu is absent from the alert table on every day of the window** with 56 % point-of-entry
completeness; **Sud-Ubangi's contact indicators were "not available" throughout**; rumours about
fees, the water and stigmatisation are recorded as deterring screening and care-seeking in Ituri,
Tshopo and both Ubangis; Africa CDC's statement that **over 80 % of new cases arise outside known
contact lists**; and the external anchors — BlueDot's ≈0.5 reporting rate in June and Dalziel et
al.'s 0.33–0.83 range for West Africa.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.313 | 0.407 | **0.482** | 0.566 | 0.701 |
| cases | underreporting_rate | 0.299 | 0.434 | **0.518** | 0.593 | 0.687 |
| cases | underreporting_factor | 1.43 | 1.77 | **2.07** | 2.46 | 3.19 |
| deaths | reporting_rate | 0.490 | 0.596 | **0.665** | 0.728 | 0.804 |
| deaths | underreporting_rate | 0.196 | 0.272 | **0.335** | 0.404 | 0.510 |
| deaths | underreporting_factor | 1.24 | 1.37 | **1.50** | 1.68 | 2.04 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.701 = 0.299`), and `underreporting_factor` at `hi90` is
`1/0.313 = 3.19`. Medians map to medians (`1 − 0.482 = 0.518`, `1/0.482 = 2.07`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.550 × 0.482 / 0.665 = 0.3986`,
inside the prior (median 0.408) by construction — the same number §3.1 uses implicitly through
`RHO0`. Implied true cumulative totals: **≈26 470 cases and ≈9 520 deaths** to 2026-12-05, against
12 758 / 6 332 reported (last run ≈25 100 / ≈9 430 against 12 366 / 6 082).

**Why the case reporting rate FELL (0.493 → 0.482).** The CFR identity does the work:
`rho_C = rho_D × CFR_true / CFR_obs`, and `rho_D` rose 0.645 → 0.665 (+3.1 %) while `CFR_obs` rose
0.522 → 0.550 (+5.4 %), so `rho_C` falls by about 2.2 % — `0.493 × 0.978 = 0.482`, which is what
the simulation returns. In words: **death ascertainment improved and the observed CFR rose, and
under a fixed true CFR that means cases are relatively *worse* ascertained**. The direct case-side
evidence agrees independently — the share of cases found only at death rose by a fifth in a week —
which is the first time in this task that the identity and the direct signals have pointed the
same way on a *fall*.

**Signals I could not assess:** no serosurvey; no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all); no capture–recapture between the alert and laboratory
systems; no published onset-date distribution; and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Ituri harmonisation remains the single
observation of the long tail and is treated as **late reporting**, not as never-reported — which
is why it is included in the `CFR_obs` read (the 0.5209 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-12-08_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-12-06` (**2026-11-30 … 2026-12-06**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4. The series ends
2026-12-05, so the **last cohort day has no visible first reports**; the shares below are read over
the six cohort days present and cross-checked against the full anchor-aligned week.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   40.0 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (158 community deaths / 392 cases over the six cohort days
                                 present = 0.4031; 172/440 = 0.3909 over the full week)
        60.0 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  63.2 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        36.8 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      11.5 % of cases, 13.0 % of deaths
scenario spread   delay x lognormal(sigma 0.34 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.27 a dragged-backlog scenario x (1 + U(0.25, 0.90))
holiday           with probability P_HOL = 0.55 the reporting TIME available after cohort day 20
                  (= 2026-12-20) is compressed by a factor U(0.55, 0.90)
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-12-06 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2 / Park et al. make about naive CDF
          differencing)
```

**`PM_SHARE_C` is the headline change**, 0.327 → **0.400**: a fifth more of the case cohort is
now first detected at death, and that arm has a mean delay of 10.5 days against 4.2, so the
blended mean case delay lengthens from 6.26 d to **6.72 d** (7.07 → **7.56 d** with the
administrative arm). The administrative arms are raised (cases 0.105 → **0.115**, deaths 0.120 →
**0.130**) and `P_DRAG` 0.25 → **0.27**, for dated reasons **inside the cohort week**: Tshopo's
sampling collapse and 12 carried-over burial alerts (4 Dec); Haut-Uele running **three of 13
laboratories** (3 Dec); Nord-Ubangi's new GeneXpert at Yakoma **still awaiting kits and reagents**
(4 Dec); **North Kivu carrying 65, 86 and 87 burial alerts** into the following day on 2, 4 and
5 December and Ituri 12 on 5 December; a **strike at the Masereka transit centre** plus five silent
health zones leaving North Kivu's ambulance data **63 % complete** on 5 December; and INSP's own
record for 5 December that delays in paying **September and October bonuses** are causing general
demotivation, alongside airtime and internet shortages at points of control.

**The holiday term in §3.5** compresses only the `+3` and `+4` increments (the weeks ending
27 December and 3 January), because cohort day 20 is 2026-12-20 — which is exactly
`horizon_week_ending +2`. It therefore lengthens the tail without touching `unreported_this_week`
or the `+1`/`+2` late-report fractions.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all
120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so
the identities hold only approximately for the medians — for cases
`0.456 + 0.201 + 0.050 + 0.015 + 0.010 = 0.732` from the written 3-dp values (0.733 at full
precision) against a median `unreported_this_week` of **0.741**; for deaths `0.271 + 0.054 + 0.020 + 0.011 + 0.010 = 0.366` against **0.367**. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the
validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.741** | 0.456 | 0.201 | 0.050 | 0.015 | 0.280 | 0.077 | 0.026 | **0.010** |
| deaths | **0.367** | 0.271 | 0.054 | 0.020 | 0.011 | 0.096 | 0.042 | 0.021 | **0.010** |

Reading: of the cases with onset 30 November – 6 December that will ever be confirmed, only about
**26 %** had been reported by 6 December (0.289 last run); roughly **46 %** arrive in the week to
13 December and another **20 %** in the week to 20 December, leaving **1.0 %** still to arrive
after four weeks (0.6 % last run — the holiday tail). For deaths the cohort is far less truncated
(**37 %** outstanding) because a death in a treatment centre is reported almost immediately and
even a community death waits only for its swab result.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; the burial-alert carry-over counts are
province-day snapshots, not a cohort-level triangle; and **the magnitude of the holiday
compression is assumed, not measured** — the in-repo record gives the *existence* of a
holiday reporting effect (three of eight gaps) but not its size for a Congolese end-of-year, and
no source in the repository addresses December staffing. One gap opened this week: because the
series stops one day short of `current_week_ending`, the final cohort day's own first reports are
**not** visible, which is the opposite of last run.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity
is `new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths.
The regime probabilities are path weights; nothing is classified on the median. The consistency
check runs the other way too: the median case path moves from 65.80 cases/day at the anchor to
**65.4 / 65.0 / 61.4 / 60.5** per day across the four blocks. Measured between the first and last
block mid-points that is `ln(423.3/457.9)/3 = −2.62 %/week`, which is inside `C ± TP_DELTA` of its
own `C = −0.00827` (`|−0.0262 + 0.0083| = 0.0179 ≤ 0.045`) — so the modal regime must be
`continued_trend`, and it is (0.43–0.44 at `+2…+4` for both metrics), which the validator asserts.
Most of that −2.62 %/week is the **holiday**, not the epidemic: on non-holiday paths the same
figure is `ln(443/457.9)/3 = −1.10 %/week`. What the holiday does change is the *split* of the
residual mass, which is why `peak_decline` runs 0.34 against `reacceleration` 0.19–0.20 at
`+3`/`+4` on the reported series and 0.29/0.26 on the latent one.
`peak_decline` can be read straight off the written Numbers quantiles at every horizon for both
metrics: sixteen boundaries, sixteen masses, all agreeing with the written probabilities to within
rounding (§3.2). **All consistent.**

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.030/week` on
cases, `ASC_D_SIG = 0.026/week` on deaths — a 90 % band of roughly ±10 % on the four-week
ascertainment change, wider than last week's ±8 %). **The forecast assumes broadly stable
ascertainment**: the median reporting rates of 0.482 (cases) and 0.665 (deaths) are taken to apply
at the anchor and at every horizon, with no drift in the median. That is a judgement, and it is
the main way these two deliverables could be wrong together — and this week the risk is explicitly
**asymmetric between the metrics**: the case side has a documented deterioration under way (contact
denominator −28 %, half of suspects outside isolation, two provinces' sampling failing), while the
death side has a documented improvement (outcome recording caught up, North Kivu's burials
near-complete). If both continue, reported cases would come in **below** the medians and reported
deaths **above** them, and §3.1 would misread the first as incidence and the second as mortality.
The reported death-to-case relationship is kept consistent with the **different** ascertainment of
the two metrics: `RHO0 = 0.5679` is a *reported* ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.550 × 0.482 / 0.665 = 0.3986` — the same true CFR §3.4
reports, because `rho_C` was derived from that identity. The written Numbers medians imply reported
death-to-case ratios of **0.571, 0.577, 0.582, 0.587** across +1…+4, against 0.627 over the last
week, 0.557 over 14 days, 0.549 over 28 days and `RHO0 = 0.568`; the gentle **upward** tilt is
`RHO_DRIFT_MU` plus the 5-day death lag working on a slightly falling case curve, and every value
sits inside the realised 28-day-to-7-day span, which the validator asserts (together with
`rho_C < rho_D`).

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share that
never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true** cases and
deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.347 | 0.445 | 0.469 | **0.477** | 0.482 |
| deaths | 0.602 | 0.637 | 0.651 | **0.658** | 0.665 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must (the
validator asserts both the rise and the ceiling at every horizon). The `+4` shortfalls
(0.005–0.007) are the recoverable reports still outstanding after four weeks — slightly larger
than last run's 0.003–0.005, which is the holiday tail. The cases curve starts far lower (0.347 at
`+1`) than the deaths curve (0.602) — the correct signature of a cohort in which, for **two fifths**
of cases, the death is the detection event. Plausibility: of every 100 true cases with onset in the
week to 6 December, about **48** will ever be confirmed — **12** of them were confirmed by
6 December (`0.482 × (1 − 0.741) = 0.125`), 35 by 13 December and 48 by 3 January; and of every
100 true deaths, 67 will ever be confirmed, **42** by 6 December (`0.665 × (1 − 0.367) = 0.421`)
and 60 by 13 December. Those are consistent with a week in which 172 of the 440 confirmed cases
were community deaths found by post-mortem swab.

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a flat epidemic
and a stable delay distribution, the backfill flowing *into* each forecast block from earlier onset
weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`460.6 / 0.482 = 956` true onsets/week, whose eventually-confirmed part is `956 × 0.482 = 460.6`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow; the correction term
`exp(r × mean delay)` is `exp(−0.0083 × 7.56/7) ≈ 0.9 %`, far inside `L0_SD = 0.095`. Five
deviations from steady state are modelled explicitly and only there: `P_DEFER = 0.13` (a transfer,
leaving the cumulative coherent), `P_MISS` (the horizon day having no sitrep), the **holiday
displacement** (reports pushed out of `+3`/`+4` into January — the one deviation that *leaves* the
window), `P_DUMP` (a generic backlog, which genuinely adds), and the **Ituri harmonisation**
(`P_HARM = 0.08`). The holiday term is the one place where §3.1 and §3.5 are driven by the *same*
latent event: `P_HOL = 0.55` appears in both, as a displacement of reported counts in §3.1 and as a
compression of available reporting time in §3.5. They are drawn independently (different scenario
sets) but with the same probability and the same justification.

**Reading the week's two movements in this light.** §3.5 says the cohort week's case reports are
**74 %** outstanding, so the 440 printed for the week to 5 December is overwhelmingly composed of
*earlier* onsets — and the 90 printed on Saturday 5 December is not a one-day surge in incidence.
Symmetrically, §3.5 says the death cohort is only **37 %** outstanding, so the 276 deaths printed
for the same week are a much more current measurement: **a death-count move is a stronger signal
about the recent past than a case-count move of the same size**, which is the main reason this run
raises the death level by 7 % on one week of data while leaving the case level essentially where
the four-week base puts it. The procedural lesson carried from 2026-12-01 still applies in the
other direction: a two- or three-day fall in reported *cases* is evidence about reporting, not
incidence, unless positivity falls with it and stays down — and positivity this week was 12.4,
10.7, 11.6, 13.6, **8.1**, **20.3 %**, i.e. it did not.

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily hazard
is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share (`S_i`),
raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly: on
`control` changepoint paths (36 % of changepoints) every neighbour's hazard falls together; on
`extension escalation` paths (32 %) Uganda's and Rwanda's hazards rise most, because both sit
mainly on North Kivu; on `Ituri rebound` paths — now also 32 % — **South Sudan (70 % Ituri)** and
Angola rise most. Concretely, the flat-to-slightly-falling trajectory written into §3.1 is what
holds §3.3's weekly hazard at 0.0395 against 0.0424 last week despite one further week of zero in
all nine neighbours. The same province-level read drives both deliverables: **Ituri's fall to 171
and North Kivu's flat 253 are why Uganda's exposure stays at 57 % of all neighbour hazard while
its Ituri share drops 0.373 → 0.353**; and **Haut-Uele's detection failure — the same failure that
understates the national case count in §3.1, drives `COMP_SHRINK` down in §2.3, raises the
administrative arm in §3.5 and keeps `rho_D`'s sigma wide in §3.4 — is why South Sudan's multiplier
is revised up**, since 70 % of its exposure weight sits on a province that ran three of 13
laboratories, lost two health areas to an armed incursion and was refused access to a notified body
at its own point of control inside the window. The holiday term, by contrast, is deliberately
**not** applied to §3.3: it is a DRC *reporting* artifact, and a neighbour's first confirmed case
would be an event that neighbour reports, not INSP.

---

## 5. Self-check

`validate_2026-12-08.py`: **909 assertions, all pass** (structural + Step-4 reconciliation checks).

* **Headers**: all five header lines are **byte-identical** to the 2026-12-01 run's, and each is
  checked field-by-field against the specification.
* **Numbers**: 16 rows, unique keys, all 19 quantiles non-decreasing on every row, all values
  non-negative integers; `+1` cumulative = anchor + `+1` new **at all 19 levels** for both metrics;
  cumulative ≥ anchor and non-decreasing across horizons at every level; `new` 90 % width
  increasing across horizons both absolutely and as a share of the median; median
  weekly-equivalent flow non-increasing across blocks (with a stated 1 % tolerance for deaths at
  `+2`, explained in §3.1); the holiday step down at `+3` asserted; median reported deaths/cases in
  [0.52, 0.64] **and** inside the realised 28-day-to-7-day read span, and not falling across
  horizons.
* **Turning points**: 40 rows, probabilities to exactly 2 dp in [0,1];
  `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to 1e-9 for all eight
  metric × horizon cells; `continued_trend` the modal single regime at `+2…+4` for both metrics;
  `plateau` ≤ 0.05 everywhere (the sliver arithmetic of §3.2); and the holiday tilt
  (`peak_decline > reacceleration + 0.08` for cases at `+3`/`+4`) asserted explicitly.
* **Spillover**: 80 rows, 3 dp, non-decreasing in k for every neighbour and event,
  `local ≤ imported` everywhere, `local = 0.000` at `+1` for all ten row-groups, Fréchet bounds on
  `ANY` at every horizon for both events, Uganda first on both events at `+4`, and the published
  ranking South Sudan ≥ Rwanda ≥ Burundi retained. DRC never appears as a neighbour row.
* **Underreporting**: 6 rows, no horizon columns, `reporting_rate ∈ (0,1]`, the two derived
  quantities reproduced **exactly** from the written 3-dp reporting rate with the bounds swapped,
  `rho_C < rho_D`, and the implied `CFR_true` = 0.3986 inside the prior's 90 % band.
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and to
  within 0.008 on the medians; `still_unreported` non-increasing in k and ≤
  `unreported_this_week` at all 19 quantile levels; `reporting_rate × (1 − still_+k)` asserted to
  rise in k, never to exceed the reporting rate, and to start above the cohort's own-week share;
  the case cohort asserted to be more right-truncated than the death cohort.
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is identical across numbers,
  turning points and spillover, and equals `{(+1, 8, 2026-12-13), (+2, 15, 2026-12-20),
  (+3, 22, 2026-12-27), (+4, 29, 2027-01-03)}`; `forecast_date = 2026-12-08` and
  `anchor_date = 2026-12-05` in all five; `horizon_week_ending` in the late-reporting file equals
  `horizon_date`; `current_week_ending = 2026-12-06` throughout. The frame's own peculiarities are
  asserted too: the anchor is a **Saturday**, `current_week_ending` is **one day past** it, the
  `+1` bridging interval is **8 days**, every horizon is a Sunday, and `+4` falls in **2027**.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv` inside
  the validator and confirmed to be the latest reporting date on or before the cutoff, with
  `national_cumulative_confirmed_cases = 12758` and `national_cumulative_confirmed_deaths = 6332`.
  All six level inputs per metric are re-derived from the series inside the model script and
  asserted against `diagnostics_2026-12-08.py` §5. Every current-outbreak figure in this file comes
  from an in-repo file and is printed by the diagnostics; every web input is cited with URL and
  date in §1.2 and is methodological, historical, qualitative response context or an external
  cross-check only.
