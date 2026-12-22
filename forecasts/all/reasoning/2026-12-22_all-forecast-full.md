# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-12-22** (Tuesday) · information cutoff = the repository as it stands on
2026-12-22 · **`anchor_date` = 2026-12-18** (a **Friday**) · **anchor 13 566 confirmed cases /
6 800 confirmed deaths** (3 815 recovered, 1 036 suspected cases in isolation) · one pass, one
shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-12-22_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-12-22_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-12-22_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-12-22_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-12-22_full.csv` | 18 |

Code, all under `forecasts/all/scripts/`:

* `diagnostics_2026-12-22.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-12-22.py` — the model (numpy seed `20261222`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**. Its level and
  growth inputs are **re-derived from the series inside the script** and asserted against the
  diagnostics, so no level number is typed in by hand.
* `validate_2026-12-22.py` — the self-check; **3 662 assertions, all pass**, including the Step-4
  reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy; no scipy in this image, so the incomplete-gamma CDF
used in §3.5 is coded by series expansion / continued fraction inside the script).

> **Headline.** **A named, dated reporting shock ran through the middle of the week and the whole
> forecast set is organised around it.** A **strike of the response providers in the Beni, Oicha
> and Mabalako health zones of North Kivu began on 14 December and was lifted on the evening of
> 17 December**; daily confirmations ran **68, 46, 53, 48** on 14–17 December (53.75/day =
> 376.2/wk) against **452.0/wk** in the pre-strike week and **504.0/wk** on 18–19 December after
> it was lifted. That is why the 2026-12-15 run's `+1` block landed at the **34.3rd** percentile on
> cases and the **30.0th** on deaths, and why the 2026-12-08 run's `+2` and the 2026-12-01 run's
> `+3` covering the same week landed at 30.9/33.3 and 34.2/50.6. **Second structural point:** the
> processed series carries a 2026-12-19 row whose case and death cells are **empty**, so the spec's
> anchor is 2026-12-18 — but the same repository's `spread_summary.json` records **INSP sitrep
> N°219 for the reporting day of 19 December: 71 new confirmed cases, 43 confirmed deaths,
> cumulative 13 637 / 6 843**, which reconciles to the series exactly. That day is the **first day
> of the `+1` block**, so it is carried as **observed** (with revision noise) and every level,
> growth and ratio read is taken at `OBS_END = 2026-12-19`. **Third:** the calendar moved another
> block — `+1` (19–27 Dec) now contains **Christmas**, `+2` (28 Dec – 3 Jan) **New Year**, `+3`
> (4–10 Jan) is the **recovery week** and `+4` (11–17 Jan) is normal, so **nothing displaced leaves
> the window**. `LEVEL_C` moves 449.8 → **434.8/week**, `RHO0` 0.5896 → **0.5786**, and the central
> rate is **−2.23 %/week** (Rt proxy 0.952) after a derived **+0.8 %/week strike correction** to the
> growth reads. Medians: **539 cases / 322 deaths** in the 9-day block to 27 December, cumulative
> **14 961 cases / 7 630 deaths by 10 January** and **15 380 / 7 885 by 17 January**.

---

## 0. What changed since the 2026-12-15 run, and the score

No forecast is mounted under `prior_forecasts/`; the previous run is mounted in-repo at
`forecasts/all/*/2026-12-15_full.csv` and `forecasts/all/reasoning/2026-12-15_all-forecast-full.md`,
and the history is scored directly out of `forecasts/all/*/` by `diagnostics_2026-12-22.py` §7,
which scores **every horizon on its own block** (a `+k` row for `k ≥ 2` is the increase over the
seven days ending at the horizon date). Percentiles are read off the published 19-point quantile
grid by linear interpolation. The scoring series includes the 2026-12-19 sitrep fill.

### 0.1 Score of the week 2026-12-13 … 2026-12-20

`C[12-19] − C[12-12] = 13 637 − 13 210 = 427` cases and `D = 6 843 − 6 598 = 245` deaths in seven
days.

| run | horizon | block | observed | cases median | **cases pct** | deaths median | **deaths pct** |
|---|---|---|---|---|---|---|---|
| 2026-12-15 | `+1` (8 d) | 12-12 → 12-20 | 7 of 8 d | 510 | **34.3** | 302 | **30.0** |
| 2026-12-08 | `+2` (7 d) | 12-13 → 12-20 | 6 of 7 d | 455 | **30.9** | 263 | **33.3** |
| 2026-12-01 | `+3` (7 d) | 12-13 → 12-20 | 6 of 7 d | 458 | **34.2** | 242 | **50.6** |
| 2026-11-24 | `+4` (7 d) | 12-13 → 12-20 | 6 of 7 d | 376 | **62.3** | 203 | **71.5** |

**All four runs that forecast this week came in high on cases.** That is one week, not a bias: the
`+1` case percentiles of the last six runs are **30.7, 42.1, 85.5, 57.1, 47.9, 34.3** (mean
**49.6**) and the deaths **43.0, 40.0, 70.0, 92.2, 53.3, 30.0** (mean **54.8**).

### 0.2 What that says, and what I changed as a result

The miss has a **named, dated cause inside the week** rather than a modelling cause, so the level
machinery is **kept structurally unchanged** and the strike is handled explicitly.

1. **The provider strike.** `npi_summary.json`: "seven points of control of the Beni, Oicha and
   Mabalako health zones being on strike since 14 December 2026 because of the non-payment of their
   performance bonuses for more than three months"; `context_summary.json`: "the infection
   prevention and control and safe and dignified burial activities of the Beni health zone were
   paralysed by demonstrators demanding the payment of their incentives, the providers of the
   Masereka transit centre were on strike … **the strike of the response providers was lifted in
   the evening of 17 December 2026**". National contact follow-up: **82.0 % (12 Dec) → 79.0 → 74.4
   → 74.4 → 74.4 → 73.5 (17 Dec) → 77.8 → 78.9 %**; North Kivu **78.5 → 65.6 % at the trough →
   75.7 %**; the Beni health zone saw **32 % of its contacts on 17 December** and 55 % on 19
   December, with **2 293 and then 1 341 contacts lost to follow-up for more than 72 hours**.
2. **A new named parameter, `STRIKE_READ_ADJ = +0.008/week`, derived rather than asserted** (§2.4
   of the script). Three of the eleven case growth reads are strike-contaminated. The strike-neutral
   counterfactual for the anchor week is the 2-week total, `879/2 = 439.5/wk`, which spans both the
   strike and its catch-up, so the 7-on-7 read should be `ln(439.5/452) = −0.02803` rather than
   `−0.05690`: **+0.02887**. The 14- and 17-increment daily fits (−0.06620, −0.06464) are driven by
   the same four depressed days and take a correction of the same order, **+0.03** each. Spread over
   eleven reads: `(0.02887 + 0.03 + 0.03)/11 = **+0.0081/wk**`.
3. **`L0_SD` raised 0.088 → 0.094** even though the six blend estimators *converged* (they span
   425.0–454.0, **6.8 %**, against 8 % last week). That narrowness is spurious: all six load on the
   same contaminated week. The honest spread is the daily one — **376.2/wk** on the strike days
   against **504.0/wk** on the two days after it was lifted, a 34 % range.
4. **A deaths-only strike backlog term, `P_STRIKE_D = 0.60` × `U(0.02, 0.07)` on the `+1` block.**
   North Kivu was still carrying **101 deferred death alerts on 19 December against 78 on
   13 December**, Tshopo **48 deferrals with no swab taken at all**, Haut-Uele failed **all three**
   of its post-mortem swabs on 14 December. No case-side twin: the case catch-up is already visible
   in the 73 and 71 printed on 18–19 December.
5. **The 2026-12-19 sitrep day is carried as observed**, with `OBS_SIG_C = 0.030` /
   `OBS_SIG_D = 0.040` revision noise (§1 below).
6. **`COMP_SHRINK` cut back 0.22 → 0.15** — the mirror of last week's decision. Ituri's −21.8 % is
   partly a *detection* read (§2.3).
7. **The holiday mechanism re-dated and re-scaled.** Christmas now sits in `+1`, New Year in `+2`,
   the recovery week is `+3`, `+4` is normal, and **nothing leaves the window**. Because `+1`'s
   forward part is eight days rather than seven, the displaced *share* is scaled by 7/8 so the
   displaced *quantity* stays "about one reporting day's worth": `HOL1 = U(0.0263, 0.1138)`.
8. **`P_MISS` re-dated** `[0.04, 0.11, 0.14, 0.05]` → **`[0.11, 0.14, 0.06, 0.05]`**, and the base
   lifted from 0.04–0.05 to **0.05–0.06** because the series has just produced a **ninth hole** —
   the 2026-12-19 row exists but its case and death cells are empty.
9. **`RHO0_SD` cut 0.070 → 0.063** (the four ratio reads converged to ±1.1 %) and
   **`RHO_DRIFT_MU` cut +0.005 → +0.003** (the raw ratio drift collapsed to +0.00190/wk).
10. **`ASC_SIG` 0.028 → 0.032 and `ASC_D_SIG` 0.025 → 0.029** — ascertainment demonstrably moved
    inside the week, and that is the channel through which a repeat would act.
11. **Underreporting:** `CFR_OBS` 0.565 → **0.572**, `rho_D` 0.670 → **0.660**, and the
    `RHO_C_TILT` introduced last week is **retired (+0.020 → 0.000)** rather than reversed, with
    `RHO_C_EXTRA` widened 0.11 → 0.12. Net `rho_C` **0.483 → 0.459**.
12. **Late reporting:** the cohort **2026-12-14 … 2026-12-20 is exactly the strike week**, so a new
    **certain** compression term `LR_STR` runs over cohort days 0–4 at `U(0.60, 0.90)` of normal
    speed; `PM_SHARE_C` 0.340 → **0.360** and `COMM_SHARE_D` 0.578 → **0.630** (both reversed);
    `unreported_this_week` rises 0.721 → **0.756** (cases) and 0.353 → **0.394** (deaths).
13. **Spillover: the hazard window is corrected to the spec's window.** The event is "reported
    **after the information cutoff** and by `horizon_date`", so the window is **2026-12-23 …
    horizon = 5, 12, 19, 26 days**, not the 9/16/23/30 days from the anchor that the 2026-11-10 …
    2026-12-15 runs used. On the *old* convention this run's `+4` would read **0.143** against
    0.146 last week; on the corrected one it reads **0.125** (§3.3).

### 0.3 Other calls that resolved

* **Turning points.** Scoring the 2026-12-15 run's `+1` on **its own** convention (its fixed level
  449.79, its fixed `C = −0.01168`, band ±0.045) with the realised weekly-equivalent of 427.0:
  `lg = ln(427.0/449.79)/(8/7) = −0.04550/wk`, inside `C ± 0.045 = [−0.0567, +0.0333]`, so **cases
  resolve to `continued_trend`** — that run's **modal** regime at 0.36. Deaths: 245.0 against its
  `LEVEL_D` of 265.18 gives `lg = −0.06926/wk`, outside `[−0.0517, +0.0383]` and below `C`, so
  **deaths resolve to `peak_decline`**, written at **0.35** — its joint-highest regime with
  `reacceleration` (0.36). Both resolutions are **provisional** (seven of eight days observed).
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-12-20 was 0.044 at `+1`; local 0.000.
  **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-12-19.** The zero record now runs to **180 days / 25.7 weeks** at the anchor, over which DRC
  has reported a further **12 518** confirmed cases. The repository's non-DRC country entries have
  not been updated since **2026-11-15**; UKHSA week 50 independently confirms Uganda over, Kenya
  with no case since 19 October and Nigeria Ebola-free since 7 December.
* **The Ituri mortality harmonisation did not land, again** — **50** reporting days of
  non-occurrence. And the signal weakened: the "a harmonisation meeting with the stakeholders will
  be held for validation" language, present every day 6–17 December, **drops out of the 18 and
  19 December highlights**, leaving only the bare "**493 confirmed deaths to be allocated**" line in
  the Ituri health-zone table. `P_HARM` is **held at 0.09** — the weaker language and the longer run
  of non-occurrence offset by the year end, which is when books are closed.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases, deaths **and recovered**, 2026-05-14 … **2026-12-18**; the anchor and every weekly total, growth read, fit, CFR read, outcome-pool read, reporting-gap read and day-of-week read below. **The 2026-12-19 row is present but its case and death cells are empty** (recovered 3 849, under investigation 909). |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°213–N°219** (reporting days 13–19 Dec): per-day national counts **including the 2026-12-19 fill (71 cases, 43 deaths, cumulative 13 637 / 6 843)**, **per-day province splits**, **community-vs-treatment-centre death splits**, the per-health-zone hotspot lists, the 42-day counters (Sud-Ubangi 87 d, Bas-Uele 70 d, Nord-Ubangi 37 d at 18 December) and the Kenya / Nigeria / Uganda / Switzerland / United Kingdom / France / Germany country records (none updated since 2026-11-15) |
| `data/context-summaries/context_summary.json` | daily national contact-follow-up rates **and denominators** 12–19 Dec, the Beni 'ville morte' and pressure-group record, the provider strike and its lifting, the daily burial/post-mortem-swab performance and backlog by province, bed occupancy, laboratory reporting completeness, the MSF withdrawal from Nord-Ubangi, the Teturi (Mambasa) access block, the Rungu contact displacement, the Ituri mining-landslide deaths, and the record of the 493 unallocated Ituri deaths |
| `data/npi-summaries/npi_summary.json` | daily alert counts and the verification/validation/investigation/transfer cascade (4 298 / 4 724 / 5 793 / 4 531 / 5 533 / 5 361 / 5 172 alerts on 13–19 Dec), per-province point-of-entry activity and completeness, the point-of-control strike in Beni/Oicha/Mabalako, the contact-follow-up series |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: **North Kivu 153 / 274 / 34 / 85 / 113 / 188 people vaccinated on 14–19 Dec for a cumulative 10 643, with the doses received rising 10 500 → 14 500 on 18 December and 3 856 left at 19 December**; **Haut-Uele 10 077 of 10 100 doses used, ZERO remaining, 95 % coverage of 10 602 pre-registered, 12 of 13 health zones**; Tshopo 238 doses left; the TUMAINI project launch at Beni (19 Dec) |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-12-15_full.csv`, `…/2026-12-08…`, `…/2026-12-01…`, `…/2026-11-24…`, `forecasts/all/reasoning/2026-12-15_all-forecast-full.md` | the four previous combined runs, scored in §0 |

**The 2026-12-19 disagreement, stated.** The processed CSV and the in-repo sitrep summary disagree
about whether 19 December has a published count. The sitrep summary carries it
(`13 566 + 71 = 13 637`, `6 800 + 43 = 6 843` — internally consistent with the processed series),
the processed CSV leaves the cells empty. The spec's `anchor_date` rule reads the **processed
series**, so `anchor_date = 2026-12-18` and `anchor = 13 566 / 6 800` and every CSV says so. The
sitrep day is used only as the **observed first day of the `+1` block**, carried with a 3 % / 4 %
log revision noise rather than as an exact number, precisely because the two in-repo sources
disagree about its availability. A smaller disagreement of the same kind: the 13 December sitrep
prints "67 new confirmed cases" where the cumulative series moves by 68, a one-case
reclassification; the series is taken as the reference in every case.

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Updates for Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | latest entry **2026-12-17**, fetched 2026-12-22 | **external check**: DRC **13 392 confirmed cases and 6 710 related deaths** as of 16 December with data to 15 December — the in-repo series row for **2026-12-15** to the unit; **1 135 patients hospitalised in isolation and 3 782 recovered**, also the in-repo 15 December row to the unit; "an additional 435 confirmed cases and 264 deaths" since the 10 December update against in-repo differences of 436 and 265. Reports **no counts for any land neighbour**. Confirms the harmonised base is **not** being carried. |
| UKHSA, *Outbreaks under monitoring: week 50 (week ending 13 December 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-50-week-ending-13-december-2026 | fetched 2026-12-22 | **external check**: DRC **13 210 / 6 598 as of 12 December**, reproduced **exactly** by the in-repo series, up 322 cases and 182 deaths on week 49 (`13 210 − 12 888 = 322`, `6 598 − 6 416 = 182`). Ituri 8 590 / 4 089; North Kivu 3 863 / 2 212. Uganda's outbreak over since 27 August (20 confirmed, 2 deaths, last case discharged 16 July); Kenya 9 / 2, no case since 19 October; **Nigeria declared Ebola-free 7 December 2026**. PHEIC still in force (Emergency Committee 17 November). WHO risk **very high in the DRC**. **No week-51 edition published at the cutoff.** |
| CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the DRC*, https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | assessment still dated **2026-11-02**, checked 2026-12-22 | the published scenario framing **through January 2027**, used **qualitatively**: **Scenario C** (very large, sustained, high-intensity transmission in multiple areas, expanding footprint, higher cross-border risk) most likely with **moderate confidence**, several indicators consistent with B, **none** with A; only 15–20 % of cases arise from known contacts; Africa CDC's 30–40 % detection estimate (August 2026); 67 % of deaths in the community (10 September). The main external reason `R_PRIOR` is only −0.018/week and the `+1` upside is kept generous. No counts taken from it. |
| WHO, *Ebola disease caused by Bundibugyo virus – Democratic Republic of the Congo* (Disease Outbreak News and the 12 November 2026 EPI-WIN epidemiological update), https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON602 , https://cdn.who.int/media/docs/default-source/crs-crr/epi-win-bvd-epi-update-12-nov.pdf | 2026-11-12, checked 2026-12-22 | **population-level statement used for the intervention assessment only**: there is **no approved vaccine or specific treatment for Bundibugyo virus disease**, so control rests on case finding, isolation, contact tracing, safe burials and community engagement. This is why the forecast carries **no explicit pharmaceutical effect term** despite the 4 000-dose Ervebo resupply (§2.4). No operational material taken from it. |
| Nsoesie, Beckman, Marsden-Haug et al., *Comparing Observed with Predicted Weekly Influenza-Like Illness Rates during the Winter Holiday Break, United States, 2004–2013*, PLOS ONE 2015, https://pmc.ncbi.nlm.nih.gov/articles/PMC4674102 | 2015 | **method** for the holiday mechanism in §2.4/§2.5: the authors treat "the 2-week period that covered New Year's Day" as the disruption window and list **surveillance reporting** among the affected channels. Shape only; the magnitude comes from the in-repo reporting-gap record. |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: a reporting rate of roughly **0.5** at that date. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk and its time-varying Poisson-regression version; a structural template for a crude hazard, not a numerical neighbour prior. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %; South Sudan named the most urgent preparedness priority. None occurred in the **26 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10, carried forward | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for **population-level deployment and activity
counts**; the laboratory material used is **throughput, backlog, reporting completeness and
positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-12-22
anchor_date         2026-12-18   (latest date on or before the cutoff on which the PROCESSED
                                  series reports either metric.  A FRIDAY.)
anchor              13 566 confirmed cases, 6 800 confirmed deaths (3 815 recovered)
OBS_END             2026-12-19   (a Saturday; the in-repo sitrep N 219 fill, +71 cases /
                                  +43 deaths, cumulative 13 637 / 6 843 -- day 0 of the model)
horizons +1..+4     2026-12-27, 2027-01-03, 2027-01-10, 2027-01-17  (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    9, 16, 23, 30
block length        9, 7, 7, 7 days for the "new" counts (forward-simulated 8, 7, 7, 7)
blocks              +1  2026-12-19 .. 2026-12-27   contains CHRISTMAS (25 Dec); 1st day OBSERVED
                    +2  2026-12-28 .. 2027-01-03   contains NEW YEAR (1 Jan)
                    +3  2027-01-04 .. 2027-01-10   post-holiday RECOVERY week
                    +4  2027-01-11 .. 2027-01-17   normal week
current_week_ending 2026-12-20   (latest Sunday on or before 2026-12-22; TWO DAYS PAST the anchor)
horizon_week_ending 2026-12-27, 2027-01-03, 2027-01-10, 2027-01-17  == horizon_date
spillover window    2026-12-23 .. horizon_date = 5, 12, 19, 26 days (AFTER the cutoff, per spec)
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-12-14 … 2026-12-20** — **exactly the strike week** —
and because the series (with the fill) ends 2026-12-19 the **last cohort day has no visible first
reports**; the cohort shares in §3.5 are read over the six cohort days that are present and
cross-checked against the full week to `OBS_END`.

**Data holes.** The processed series carries **eight** reporting-day gaps in 208 reporting days
(2026-05-17 g3, 06-13 g2, 06-27 g2, 06-29 g2, 07-17 g2, 07-30 g3, 10-09 g3, 11-03 g2) — 11 missing
days in 219 calendar days, **5.0 %** — the last 60 days contain **one** (2026-11-03). **Plus a
ninth hole, the most recent day of all: the 2026-12-19 row exists but its case and death cells are
empty.** That is the empirical basis for `P_MISS` at `+3`/`+4` and, with the clustering of three of
the eight around the June/July public holidays, for raising it at `+1`/`+2` (§2.4).

Kenya (9 confirmed, 2 deaths, no case since 19 Oct), Nigeria (1 confirmed, **Ebola-free
7 December 2026**), Switzerland (2 medical evacuations), France (1 travel-associated, ended),
Germany (1 medical evacuation) and the United Kingdom (1 medical evacuation) share **no land
border** with DRC, so under the spec none is in the neighbour set. They matter as evidence (§3.3),
not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`, plus the 12-19 sitrep fill)

Weekly totals on the **`OBS_END`-aligned** calendar (weeks ending **Saturday**):

| week ending | cases | /day | deaths | /day | deaths ÷ cases | recoveries | outcome-unknown pool |
|---|---|---|---|---|---|---|---|
| 2026-10-17 | 477 | 68.1 | 225 | 32.1 | 0.472 | 174 | 2 364 |
| 2026-10-24 | 509 | 72.7 | 280 | 40.0 | 0.550 | 140 | 2 453 |
| 2026-10-31 | 503 | 71.9 | 262 | 37.4 | 0.521 | 154 | 2 540 |
| 2026-11-07 | 453 | 64.7 | 220 | 31.4 | 0.486 | 116 | 2 657 |
| 2026-11-14 | 456 | 65.1 | 245 | 35.0 | 0.537 | 143 | 2 725 |
| 2026-11-21 | 445 | 63.6 | 242 | 34.6 | 0.544 | 182 | 2 746 |
| 2026-11-28 | 497 | 71.0 | 246 | 35.1 | 0.495 | 141 | 2 856 |
| 2026-12-05 | 440 | 62.9 | 276 | 39.4 | 0.627 | 190 | 2 830 |
| 2026-12-12 | 452 | 64.6 | 266 | 38.0 | 0.588 | 125 | 2 891 |
| **2026-12-19** | **427** | **61.0** | **245** | **35.0** | **0.574** | **128** | **2 945** |

Daily increments 13–19 Dec: **68, 68, 46, 53, 48, 73, 71** cases and **37, 43, 32, 31, 26, 33, 43**
deaths. The shape is the whole story:

```
PRE-strike   6-12 Dec  452 cases  (64.57/day = 452.0/wk)
STRIKE      14-17 Dec  215 cases  (53.75/day = 376.2/wk)   <- providers on strike in Beni/Oicha/Mabalako
POST-strike 18-19 Dec  144 cases  (72.00/day = 504.0/wk)   <- strike lifted the evening of 17 Dec
```

Trailing windows at `OBS_END`:

```
last  2 days  144 cases  (72.00/day = 504.0/wk)   deaths  76  (38.00/day = 266.0/wk)
last  3 days  192        (64.00/day = 448.0/wk)   deaths 102  (34.00/day = 238.0/wk)
last  5 days  291        (58.20/day = 407.4/wk)   deaths 165  (33.00/day = 231.0/wk)
last  7 days  427        (61.00/day = 427.0/wk)   deaths 245  (35.00/day = 245.0/wk)
last 10 days  600        (60.00/day = 420.0/wk)   deaths 348  (34.80/day = 243.6/wk)
last 14 days  879        (62.79/day = 439.5/wk)   deaths 511  (36.50/day = 255.5/wk)
last 21 days 1319        (62.81/day = 439.7/wk)   deaths 787  (37.48/day = 262.3/wk)
last 28 days 1816        (64.86/day = 454.0/wk)   deaths 1033 (36.89/day = 258.2/wk)
```

**The outcome pool kept growing.** `cases − deaths − recovered` at each week end: 2 746 (21 Nov),
2 856, 2 830, 2 891, **2 945** (19 Dec), on weekly recoveries 182, 141, 190, 125, **128**. Last
week's unwinding of the outcome-recording catch-up continued, so **the 245 deaths printed this week
are a real flow, not a recording artefact** — deaths plus recoveries (245 + 128 = 373) again fall
well short of the week's 427 cases.

Growth reads (`r` per week, natural log; `diagnostics_2026-12-22.py` §4):

```
 7-on- 7  cases  452 ->  427   r = -0.05690   deaths  266 ->  245   r = -0.08224
14-on-14  cases  937 ->  879   r = -0.03195   deaths  522 ->  511   r = -0.01065
28-on-28  cases 1857 -> 1816   r = -0.00558   deaths  969 -> 1033   r = +0.01599
weekly log-linear fit slopes  cases  4wk -0.04285  5wk -0.01775  6wk -0.01153  8wk -0.01374
                             deaths  4wk -0.00491  5wk +0.01028  6wk +0.01139  8wk +0.01016
daily log-linear fits         cases  14d -0.06620  17d -0.06464  21d -0.00434  28d -0.03823
                             deaths  14d -0.10980  17d -0.10996  21d -0.06012  28d -0.00293
   (fitted to the published reporting-day increments, each divided by its own block length)
```

Week-on-week log ratios over the last 11 weeks have sd **0.0798** (cases, down from 0.0977) and
**0.1078** (deaths, up from 0.1035); residual sd about the 8-week log-linear fit is **0.0466** and
**0.0654**. Day-of-week ratios since 1 September: Sun 1.030, Mon 0.988, Tue 0.966, **Wed 1.076**,
Thu 0.990, **Fri 0.943**, Sat 0.999. The anchor's weekday (Friday) is the **lowest** of the week,
which is a further reason not to read the level off the anchor day alone.

**The anchor level.** All six inputs are re-derived from the series inside the model script and
asserted against the diagnostics:

```
LEVEL_C  = 0.16 x 425.04 + 0.14 x 435.84 + 0.12 x 454.00 + 0.22 x 439.50
         + 0.18 x 432.08 + 0.18 x 427.00
         = 68.01 + 61.02 + 54.48 + 96.69 + 77.77 + 76.86 = 434.83 cases/week (62.12/day)
LEVEL_D_BLEND
         = 0.16 x 256.02 + 0.14 x 259.94 + 0.12 x 258.25 + 0.22 x 255.50
         + 0.18 x 243.84 + 0.18 x 245.00 = 252.55 deaths/week
RHO0     = 0.50 x (252.55/434.83) + 0.30 x (511/879) + 0.20 x (1033/1816)
         = 0.50 x 0.58080 + 0.30 x 0.58134 + 0.20 x 0.56883
         = 0.29040 + 0.17440 + 0.11377 = 0.57857 reported deaths per reported case
LEVEL_D  = RHO0 x LEVEL_C = 251.58 deaths/week (35.94/day)
```

(`RECENT_C` = 432.08/wk and `RECENT_D` = 243.84/wk are the half-life-3-day EWMAs of the last ten
daily increments, ×7; `LAST2` are the two-week means 439.50 and 255.50.)

**Cross-check on `LEVEL_C`.** The seven daily increments to `OBS_END` are 46, 48, 53, 68, 68, 71,
73. Their **median is 68/day = 476.0/week** and the 20 %-trimmed mean (dropping 73 and 46) is
61.60/day = **431.2/week**. `LEVEL_C` = 434.83 sits just above the trimmed mean and 8.6 % below the
median — the two robust estimators disagree because the week is **bimodal** (four strike days at
46–53 against three at 68–73), not noisy. The six blend estimators span 425.0–454.0 (**6.8 %**) but
that is spurious agreement: they all load on the same week. **The strike-neutral estimator is the
2-week total, 439.50/wk**, which sits **1.1 % above** the blend; the blend is left where the data
put it and `L0_SD` carries the doubt.

**The death ratio: stopped moving.** Decomposing by province, from the per-day province splits and
the community/in-centre death splits in `spread_summary.json`:

| | week to 2026-12-12 | week to 2026-12-19 |
|---|---|---|
| Ituri cases | 170 | **133** |
| North Kivu cases | 270 | **287** |
| Haut-Uele cases | 11 | **6** |
| Tshopo cases | 1 | **0** |
| sitrep sum | 452 | **426** (series 427) |
| national deaths | 266 | **245** |
| deaths ÷ cases | 0.588 | **0.574** |
| community deaths | 157 (0.590 of deaths) | **158 (0.648)** |
| community deaths ÷ cases | 0.347 | **0.370** |

The four flow ratio reads (7d 0.57377, 14d 0.58134, 28d 0.56883, level-ratio 0.58080) now span only
**±1.1 %** about 0.5786, against ±4 % last week: the December death step has been absorbed into the
base. Against further persistence: the hard ceiling that the **outcome-known** ratio
`6 843/(6 843 + 3 849) = 0.64001` places on a sustained weekly `d/c`. `RHO0` = 0.5786 is the
compromise; `RHO0_SD` = 0.063 is the honest width; `RHO_CAP` = 0.72 is the clip.

**The national drift.** Eleven documented reads — the three ratio reads, the four weekly log-linear
fits and the four daily log-linear fits above:

```
-0.05690, -0.03195, -0.00558,                       (the three ratio reads)
-0.04285, -0.01775, -0.01153, -0.01374,             (weekly fits, 4/5/6/8 weeks)
-0.06620, -0.06464, -0.00434, -0.03823              (daily fits, last 14/17/21/28 increments)
                                          simple mean = -0.03216/week
STRIKE_READ_ADJ = +0.0081  (derived in 0.2; written as +0.008)
R0_NATIONAL = 0.70 x (-0.03216 + 0.008) + 0.30 x (-0.018)
            = 0.70 x (-0.02416) - 0.0054 = -0.01691 - 0.0054 = -0.02231/week
```

The forward prior `R_PRIOR = −0.018/week` is a judgement, named as one, and **held unchanged** for
the third run because the two sides of the week cancel (§2.4).

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.02231/week = −0.003187/day` gives `Rt = (1 + r·θ)^k = (1 − 0.018016)^2.707 = **0.9520**`.
At the *uncorrected* raw read of −0.03216/week the proxy is **0.9313**; `R_INF_MU = −0.022/week`
corresponds to **Rt ≈ 0.9526**. The implied halving time at the central rate is **31 weeks** —
still the correct way to say "the reported case curve is flat to slightly falling".

The eleven **death** reads average **−0.03025/week**. The implied ratio drift is
`−0.03025 − (−0.03216) = **+0.00190/week**`, an eighth of last week's +1.68 %/wk;
`RHO_DRIFT_MU` = **+0.003** (one third of the read would be +0.0006; it is held above that because
North Kivu, the province with the country's highest cumulative lethality — **57.0–57.2 %** on
13–19 December per the sitreps — went from 59.7 % to **67.4 %** of the national weekly count).

### 2.3 Composition: Ituri versus the extension

Rebuilt from the per-day province splits in the national entry of `spread_summary.json`
(sitreps N°213–N°219). The week reconciles to **426** against the national series' **427** (the
13 December sitrep's "67 new confirmed cases" against a cumulative move of 68).

| week ending | Ituri | North Kivu | Haut-Uele | Tshopo | extension | national | Ituri share |
|---|---|---|---|---|---|---|---|
| 2026-12-12 | 170 | 270 | 11 | 1 | 282 | 452 | 0.376 |
| **2026-12-19** | **133** | **287** | **6** | **0** | **293** | **426** | **0.312** |

```
COMP_READ_I = ln(133/170) = -0.24545/week    COMP_READ_E = ln(293/282) = +0.03827/week
                                             (North Kivu alone  ln(287/270) = +0.06106)
LVL_I_RAW   = 0.5 x 133 + 0.5 x (170+133)/2 = 142.25
LVL_E_RAW   = 0.5 x 293 + 0.5 x (282+293)/2 = 290.25
scale       = 434.83 / 432.50 = 1.00539   ->   LVL_I = 143.02, LVL_E = 291.81
mbar        = (143.02 x (-0.24545) + 291.81 x (+0.03827)) / 434.83 = -0.05505
R_I_MU = R0_NATIONAL + 0.15 x (-0.24545 + 0.05505) = -0.02231 - 0.02856 = -0.05087
R_E_MU = R0_NATIONAL + 0.15 x (+0.03827 + 0.05505) = -0.02231 + 0.01400 = -0.00831
check: (143.02 x (-0.05087) + 291.81 x (-0.00831)) / 434.83 = -0.02231 == R0_NATIONAL  (exact,
        asserted in the script)
```

`COMP_SHRINK` is **cut back** 0.22 → **0.15**, the mirror of last week's decision, because this
week's component read is partly a **detection** read where last week's was a transmission one:

* **Ituri's −21.8 % is not corroborated by its own surveillance.** Its contact-follow-up table
  covered **"only 12 health zones and excluding Bunia and Rwampara"** on 18 December and
  **14 health zones "still excluding Bunia"** on 19 December — Bunia being one of its largest
  zones; its contacts under follow-up swung **8 600 → 4 658 → 8 509 → 8 872 → 4 027 → 6 241 →
  6 531** across the week; its post-mortem swab failures rose to **nine of 71 (12 %)** on
  18 December and **nine of 68** on 19 December against three of 73 (4 %) on 16 December; two
  mining-landslide deaths at its crossings **could not be swabbed** (15 December); and insecurity
  **blocks the response around the cases at Teturi (Mambasa)** (13 December). Its bed occupancy was
  only **30 %**, so detection is not capacity-limited — but its reporting is demonstrably partial.
* **North Kivu's +6.1 % is corroborated**: a third consecutive rise, bed occupancy **77 %** overall
  with **90–93 % of suspect beds** full (684 patients on 15 and 16 December), and Beni heading
  every daily hotspot list (19, 12, 7, 15, 17, 17 cases on 14–19 December).
* The extension's falls are **Haut-Uele 11 → 6** and **Tshopo 1 → 0**, both tiny and both
  detection: Haut-Uele's laboratory reporting completeness stayed at **three of 13 (23.1 %)** all
  week with a sample table that does not reconcile (**62 samples against 55 positives** on
  19 December), and Tshopo took **no post-mortem swab at all** on 19 December against 14 failures
  and 48 deferrals.

### 2.4 Surveillance, response, the strike, the holidays and the harmonisation

**The provider strike is the week's organising fact.** It began on **14 December** in the Beni,
Oicha and Mabalako health zones over **more than three months of unpaid performance bonuses**, it
**paralysed infection-prevention and safe-burial activities at Beni**, the **Masereka transit
centre providers struck too**, and it was **lifted on the evening of 17 December**. Seven
**points of control** in the same zones were still on strike on 19 December. Alongside it, a
**'ville morte' shutdown at Beni on 16 December left seven ambulance calls unanswered**, with a
demonstration by pressure groups "denouncing the coordination of the response, accompanied by
incidents and escapes at the treatment centre and by refusals of decontamination, of transfer or
of investigation"; a further shutdown planned at Musienene was averted on 17 December.

**The alerting machinery held up; the death-alert channel did not.** Alerts notified in the seven
reporting provinces on 13–19 December: **4 298, 4 724, 5 793, 4 531, 5 533, 5 361, 5 172** — a
weekly total of **35 412** against 33 777 the week before — **all verified (100 %)** on every day;
**3 404** validated as suspected cases (3 388 last week); **1 817 (53.4 %) transferred** to a
transit or treatment centre against 52.4 %. But **death alerts fell 1 194 → 1 020 (−14.6 %)**, and
the **investigation rate of validated suspects fell 97.2 % (16 Dec) → 82.6 → 80.4 → 79.6 %**.

**What improved in the window, all dated.**
*The strike ended and contact follow-up turned the same day*: 73.5 % (17 Dec) → 77.8 → **78.9 %**,
North Kivu 67.6 → 72.9 → **75.7 %**, Beni 32 % → 43 % → **55 %**.
*A 4 000-dose Ervebo resupply reached the growth province*: North Kivu's cumulative doses received
rose **10 500 → 14 500 on 18 December**, leaving **3 856** after 10 643 vaccinated, against a stock
of **242** on 16 December; the **TUMAINI project vaccination was launched at Beni on 19 December**.
*Transmission chains keep closing*: **19 health zones past 42 days** without a confirmed case and
five more between 22 and 42; **Sud-Ubangi 87 days** and **Bas-Uele 70 days** past the threshold;
**Nord-Ubangi on its 37th day, five short**; **no new health zone affected on any day** (69 of 178,
38.8 %, and 249 of 3 104 health areas, unchanged since 22 November).
*Sud-Ubangi's essential care is normal* and confirmed so on 12, 14, 15, 17 and 19 December.

**What argues the other way, all dated.**
**1 341 contacts at Beni were lost to follow-up for more than 72 hours** at 19 December (2 293 at
17 December) — future cases that are not under observation, inside the province that is two thirds
of the national count. **MSF announced on 13 December that it will cease activities in the Yakoma
and Wapinda health zones of Nord-Ubangi**, support ending **31 December**, i.e. inside this window.
**Haut-Uele's Ervebo stock is at zero** since 16 December. The **Rungu health zone saw 12 of its
131 contacts (9.2 %) on 18 December**, 119 having fled armed exactions; 32 of 131 on 19 December.
**Community resistance defeated all three of Haut-Uele's post-mortem swabs on 14 December**, with a
secured body taken back by its family at Watsa. **Tshopo left 10–12 suspected cases unisolated a
day** on refusals of isolation and transfer. **Burial backlogs grew**: North Kivu deferred **99,
96, 110** and **101** death alerts on 15, 16, 17 and 19 December, its burial flows explicitly
"disturbed by the strike of the providers at Beni". **Coordination**: INSP names "strikes of
providers linked to the delays and arrears in the payment of the bonuses which paralyse certain
field activities" every day 14–19 December. WHO's published expectation of a **surge in Ituri**
(8 December) still stands.

**Pharmaceutical effect within the window: assessed, and deliberately not carried as a term.** WHO
states that **no approved vaccine or specific treatment exists for Bundibugyo virus disease**; the
Ervebo deployment here is investigational/compassionate, and this week the campaign in the growth
province ran at **153, 274, 34, 85, 113, 188** doses a day — a collapse during the strike (the
vaccination pillar itself names "the fall of 87.6 % in the vaccinations declared on 16 December,
34 against 274") — before the resupply. With a ~15-day generation interval plus a ~7-day
report delay, **almost none of an 18 December resupply can reach *reported* counts inside a 30-day
window**. The forecast therefore carries **no explicit pharmaceutical effect term**; vaccination
enters only through (a) the `control` changepoint branch, raised a notch to 0.34, and (b) the
−0.018/week forward prior, held. Both are stated as judgements.

**The end-of-year holidays — the mechanism now sits entirely inside the window.**
`+1` = 19–27 December contains **Christmas**; `+2` = 28 December – 3 January contains **New Year**;
`+3` = 4–10 January is the **recovery week**; `+4` = 11–17 January is normal. So **nothing
displaced leaves the window**, and the in-repo precedent is dip-then-batch, not loss: **two** of
the series' **eight** reporting-day gaps fall squarely in a public-holiday fortnight (**2026-06-27
g2** and **2026-06-29 g2**, either side of Independence Day on 30 June) and a **third**, the 3-day
gap reported on **2026-07-30**, arrived as a **245-case, 100-death batch** covering 28–30 July.
Base rate of gaps ~5 % of days; holiday-fortnight rate several times that on a small sample.
Method reference: Nsoesie et al. (PLOS ONE 2015) treat "the 2-week period that covered New Year's
Day" as the surveillance-disruption window and name **surveillance reporting** among the affected
channels.

Implementation (§2.5): `P_HOL = 0.55`; on holiday paths **block `+1`'s forward (8-day) part** sheds
**U(0.0263, 0.1138)** of its reported flow — the 7-day figures 0.03–0.13 scaled by 7/8 so the
displaced *quantity* (0.21–0.91 days of flow) is unchanged — **60 %** of which lands in `+2` and
**40 %** in `+3`; block `+2` then sheds **U(0.04, 0.15)**, **70 %** of which lands in `+3` and
**30 %** in `+4`. Realised effect on the medians: `+1` **539 against 558** on non-holiday paths
(**−3.4 %**), `+2` **410 against 422** (**−2.8 %**), `+3` **442 against 419** (**+5.5 %**) and `+4`
**415 against 407** (**+2.0 %**). `P_MISS` is **`[0.11, 0.14, 0.06, 0.05]`**. **The magnitude of
the holiday effect is assumed, not measured**, and is flagged as the single largest modelling
assumption in this run.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
that raised Ituri's cumulative deaths **3 436 → 3 750 (+314)**; N°170 reverted to 5 103, and
**every sitrep through N°219 of 19 December stays on the unharmonised base**. Both external
trackers reproduce the in-repo series exactly again (UKHSA week 50: 13 210 / 6 598 at 12 December;
ECDC 17 December entry: 13 392 / 6 710 with data to 15 December). A constant-hazard read over **50**
reporting days of non-occurrence would put the forward hazard near 0.010/week → P ≈ 0.042 over
30 days; the **validation-meeting** language **drops out** of the 18 and 19 December highlights,
leaving only the bare **493 "to be allocated"** line — but the window contains the **year end**.
`P_HARM` is therefore **held at 0.09** with block weights tilted to the year-end blocks
**[0.26, 0.30, 0.24, 0.20]**. The step is drawn as `314 × U(0.75, 1.45)` and split across two
blocks with probability 0.40. **No case step is carried**: N°169's case total matched the series.

### 2.5 Model (`all_forecast_2026-12-22.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, day 0 = `OBS_END` =
2026-12-19, each a geometric path whose weekly drift is an AR(1) relaxing toward `R_INF`:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.094
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.050
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.78
R_INF ~ N(-0.022, 0.042)                                                    RW_SD = 0.036
changepoint with P_CP = 0.48 at a uniform time in the window, branch probabilities
   [control 0.34, extension escalation 0.36, Ituri rebound 0.30]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.032/wk (cases), ASC_D_SIG = 0.029/wk (deaths)
deaths:  rho_eff(t) = clip( RHO0*exp(N(0,0.063)) * exp(t*rho_drift), 0.30, 0.72 )
         lamD(t) = rho_eff(t) * lamC(t - LAG_D) * [lamC(0)/lamC(-LAG_D)] * exp(A_D - A_C)
         LAG_D = 5 days;  rho_drift ~ N(+0.003, 0.024)
```

The bracketed factor renormalises **per path**, so `lamD(0) = rho·lamC(0)` exactly (asserted in
the script): the lag changes the forward dynamics, not the anchor.

Block observation layer. The `+1` block is **9 days of which the first is observed**, so the
layer acts on the **forward** 8 days and the observed day is added afterwards:

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / fwd_len)     SIG_C = 0.058, SIG_D = 0.088
holiday displacement  P_HOL = 0.55; +1(fwd) sheds U(0.0263,0.1138) (60% to +2, 40% to +3);
                      +2 then sheds U(0.04,0.15) (70% to +3, 30% to +4).  NOTHING leaves.
deferral              P_DEFER = 0.15, U(0.05, 0.22) of a block slips into the next; the anchor
                      block -- the same 8 days as forward block 0 -- carries the same draw IN
strike backlog        DEATHS ONLY: P_STRIKE_D = 0.60, +1 uplifted by U(0.02, 0.07)
Ituri harmonisation   deaths only, as 2.4, P_HARM = 0.09, block weights [.26,.30,.24,.20]
observed day          +71 cases / +43 deaths x lognormal(sd 0.030 / 0.040) added to +1
backlog dump          P_DUMP_C = 0.065 x U(0.04,0.16); P_DUMP_D = 0.040 x U(0.04,0.18)
missing horizon day   P_MISS = [0.11, 0.14, 0.06, 0.05]; the block loses U(0.7,1.0) days of its
                      own daily flow to the next block
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-12-22_full.csv` (16 rows)

**Written medians and 90 % intervals.**

| horizon | block | metric | **new median** | 90 % | **cumulative median** | 90 % |
|---|---|---|---|---|---|---|
| `+1` | 19–27 Dec (9 d) | cases | **539** | 443–651 | **14 105** | 14 009–14 217 |
| `+1` | | deaths | **322** | 255–420 | **7 122** | 7 055–7 220 |
| `+2` | 28 Dec–3 Jan (7 d) | cases | **410** | 305–545 | **14 517** | 14 360–14 709 |
| `+2` | | deaths | **240** | 174–349 | **7 365** | 7 257–7 564 |
| `+3` | 4–10 Jan (7 d) | cases | **442** | 304–642 | **14 961** | 14 708–15 297 |
| `+3` | | deaths | **259** | 177–394 | **7 630** | 7 464–7 926 |
| `+4` | 11–17 Jan (7 d) | cases | **415** | 261–683 | **15 380** | 14 994–15 944 |
| `+4` | | deaths | **244** | 153–408 | **7 885** | 7 640–8 270 |

**The shape.** Median weekly-equivalent case flow across the four blocks: `539×7/9 = 419.4`, then
**409.6**, **441.9**, **415.4** — a Christmas dip, a New Year dip, a recovery-week catch-up, then a
normal week. Deaths: **250.8, 239.6, 259.0, 244.5**. The non-monotone median is **by design and is
the calendar, not the epidemic**: on non-holiday paths the same four weekly-equivalent medians are
**434.0** (= 558×7/9), **422**, **419**, **407**, i.e. monotonically falling at
`ln(407/434.0)/3 = −2.14 %/week`, essentially the model's central rate of −2.23 %/week.

**`+1` is anchored on an observed day.** `new +1 = 71 (observed, 19 Dec) + the forward 8 days`.
The median forward total is `539 − 71 = 468` over 8 days = 58.5/day, against a `LEVEL_C` of
62.12/day; the 5.8 % shortfall is the holiday displacement (−3.4 %), the missing-horizon-day term
(`0.11 × 0.85/9 ≈ −1.0 %`) and the central drift over 4.5 days (−1.4 %).

**Scenario placements against the written `+1` (9-day) case distribution** (model script §9):

| scenario | implied 9-day block | percentile |
|---|---|---|
| flat at the four strike days (376.2/wk) | 483.7 | 17.5 |
| flat at the last observed week (427/wk) | 549.0 | **56.3** |
| flat at the 20 %-trimmed mean (431.2/wk) | 554.4 | 59.8 |
| flat at the EWMA (432.1/wk) | 555.5 | 60.5 |
| flat at the strike-neutral 2-week mean (439.5/wk) | 565.1 | **66.2** |
| flat at the 4-week mean (454/wk) | 583.7 | 75.9 |
| flat at the robust daily median (476/wk) | 612.0 | 86.7 |
| flat at the two post-strike days (504/wk) | 648.0 | 94.5 |
| last run's central level (449.8/wk) continuing | 578.3 | 73.3 |

Read: the distribution says a flat continuation at the strike-depressed week is a **coin flip**
(56th percentile), a flat continuation at the strike-neutral 2-week mean is **two-to-one against**
(66th) — and the difference between those two is exactly the Christmas displacement. For deaths,
flat at the last week (245/wk → 315) sits at the **43.5th** percentile and flat at the 2-week mean
(255.5/wk → 328.5) at the **55.2nd**.

**Interval width across horizons.** 90 % width as a share of the median: cases **38.6 → 58.4 →
76.6 → 101.6 %**; deaths **51.2 → 73.1 → 83.6 → 104.3 %**. Three things widen it with horizon: the
AR(1) drift innovations compound (`RW_SD = 0.036/wk` on a random walk), the ascertainment random
walks compound (`ASC_SIG√t`), and the changepoint has more of the window to bite in. Two things
make `+1` unusually **narrow** this week: one of its nine days is already observed, and the shared
anchor-level draw (`L0_SD = 0.094`) is the dominant term only at short horizon. Deaths are wider
than cases at every horizon because they carry `RHO0_SD = 0.063` and `RHO_DRIFT_SD = 0.024` on top
of the case path, plus the harmonisation branch and the strike backlog.

**Backlog / truncation artefacts explicitly carried.** (i) The **strike catch-up** is already in
the anchor data (73 and 71 on 18–19 December) and so enters through the level, not as a separate
case-side term. (ii) The **deaths-only** burial/swab backlog that had *not* cleared by 19 December
(101 deferred alerts in North Kivu, 48 in Tshopo) is a named `+1` uplift. (iii) The **holiday**
displacement moves reported mass between blocks without destroying it. (iv) The **missing-horizon-
day** term carries a block's last day forward. (v) The `P_DEFER` carry-**in** from the anchor block
is unbiased because the anchor block is the same 8 days as forward block 0.

**Joint distribution, not separate quantiles.** `cumulative = anchor + Σ new` on **every one of the
250 000 paths**, so the cumulative quantiles are the quantiles of the path sums, not sums of
quantiles. At `+1` and only at `+1` each cumulative quantile equals `anchor + the new quantile`
(asserted at all 19 levels: e.g. cases `lo90` `13 566 + 443 = 14 009`; `hi90` `13 566 + 651 =
14 217`). From `+2` on they diverge: `+2` cases `median 14 517 ≠ 14 105 + 410 = 14 515` and
`hi90 14 709 < 14 217 + 545 = 14 762`, because the paths that are high at `+1` are not uniformly the
paths that are high at `+2` (the holiday displacement makes them **anti**-correlated between `+1`
and `+2`). Cumulative quantiles are ≥ the anchor and non-decreasing across horizons at every level
(asserted).

**Death-to-case relationship.** The implied reported ratio on the medians runs **0.598, 0.585,
0.586, 0.588** against `RHO0 = 0.5786` — slightly above, which is `RHO_DRIFT_MU = +0.003/wk`, the
harmonisation branch and the observed day's own 43/71 = 0.606.

### 3.2 Turning points — `forecasts/all/turning_points/2026-12-22_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 497 → 440 → 452 → **427**;
7-on-7 **−5.69 %**, 14-on-14 **−3.20 %/wk**, 28-on-28 **−0.56 %/wk**; fitted slopes −4.29 % (4 wk),
−1.78 % (5 wk), −1.15 % (6 wk), −1.37 % (8 wk) and −6.6 %, −6.5 %, −0.4 %, −3.8 % on the last
14/17/21/28 **daily** increments; eleven-read mean **−3.22 %/week**, **−2.42 %/week** after the
derived strike correction; model current rate **−2.23 %/week**, **Rt proxy 0.952**, implied halving
time 31 weeks. The curve is flat-to-falling for the seventh week, but the fall this week is
**contaminated**: four of its seven days sit inside a provider strike and the two days after the
strike was lifted printed 73 and 71 (504/wk equivalent). Composition: Ituri **−24.5 %/wk** on
demonstrably partial reporting, North Kivu **+6.1 %/wk** for a third week on saturated suspect beds.
*Deaths:* 246 → 276 → 266 → **245**; 7-on-7 **−8.22 %**, 14-on-14 **−1.07 %/wk**, 28-on-28
**+1.60 %/wk**; eleven-read mean **−3.03 %/week**. The death series remains the noisier of the two
about trend (residual sd about the 8-week fit 0.0654 against 0.0466; week-on-week log sd 0.1078
against 0.0798).

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the
horizon — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in
§3.1 (at `+1`, `new × 7/9`). Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 434.83 (cases) or LEVEL_D = RHO0*LEVEL_C = 251.58 (deaths)
C    = -0.02231 (cases)  /  -0.01931 (deaths; = R0_NATIONAL + RHO_DRIFT_MU)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**: the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw, and the **one-off reporting
layer is included** (the spec defines the regimes on the reported series and says reporting
artifacts can change them, so block noise, the deferral, the missing-day carry-forward, the
**holiday displacement**, the strike backlog, the dump, the harmonisation step and the observed
19 December day are all inside `new_k`).

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.39 | 0.61 | 0.08 | **0.33** | 0.20 |
| cases | +2 | 0.43 | 0.57 | 0.09 | **0.30** | 0.18 |
| cases | +3 | 0.45 | 0.55 | 0.11 | 0.15 | **0.29** |
| cases | +4 | 0.45 | 0.55 | 0.10 | 0.22 | 0.23 |
| deaths | +1 | 0.32 | 0.68 | 0.06 | 0.29 | **0.33** |
| deaths | +2 | 0.40 | 0.60 | 0.07 | **0.31** | 0.22 |
| deaths | +3 | 0.44 | 0.56 | 0.10 | 0.15 | **0.31** |
| deaths | +4 | 0.48 | 0.52 | 0.09 | 0.20 | 0.23 |

**Reading them.**

* **The holiday signature is the dominant feature, and it is a reporting artifact, stated as one.**
  `+1` (Christmas) and `+2` (New Year) tilt to **`peak_decline`**; the recovery week `+3` **reverses
  to `reacceleration`** on both metrics (0.29/0.15 for cases, 0.31/0.15 for deaths); `+4`, a normal
  week, returns to **near-symmetry** (0.22/0.23 and 0.20/0.23). The latent-only classification —
  the same paths with the one-off reporting layer removed — gives `peak_decline / reacceleration`
  of **0.254/0.219, 0.249/0.206, 0.259/0.219, 0.265/0.229** for cases and 0.284/0.245, 0.235/0.185,
  0.237/0.191, 0.247/0.205 for deaths: **near-symmetric at every horizon**. The entire tilt is the
  calendar. The validator asserts all four shapes.
* **Deaths at `+1` tilt the *other* way, to `reacceleration` (0.33 against 0.29), and that is not an
  error.** The 9-day `+1` block contains the already-observed **19 December day, which printed
  43 confirmed deaths — a 301/week equivalent against `LEVEL_D` = 251.6** — and it also carries the
  strike's burial/swab backlog term. The median `lg` for deaths `+1` is **−0.0024/wk**, i.e. *above*
  `C_deaths = −0.0193`, where the cases `+1` median `lg` is **−0.0281/wk**, below `C_cases`.
* **`plateau` is larger this run (0.06–0.11 against 0.02–0.06).** That is arithmetic. With
  `C = −0.02231` for cases the `continued_trend` set is `lg ∈ [−0.0673, +0.0227]` and `plateau` is
  `{|lg| ≤ 0.045}` **minus** that — the band `(0.0227, 0.0450]`, of width **0.0223** against 0.0117
  last run. For deaths the sliver is **0.0193** wide. The more negative the current trend, the more
  genuinely "substantial" it is for the curve to go flat.
* **`peak_decline` can be read straight off the written Numbers quantiles.** At `+1` the case
  boundary is the weekly flow `434.83 × exp((−0.02231 − 0.045) × 9/7) = 398.8`, i.e. a 9-day block
  of **512.7**; the mass of the written `+1` `new` distribution below that is **0.327** against a
  written `peak_decline` of **0.33**. The same check at `+2`, `+3`, `+4` gives case boundaries of
  372.8, 348.6, 325.9 and masses 0.297, 0.154, 0.217 against written 0.30, 0.15, 0.22; for deaths
  the boundaries are 297.8 (block), 217.2, 203.7, 191.0 and the masses 0.287, 0.305, 0.149, 0.201
  against written 0.29, 0.31, 0.15, 0.20. **All sixteen agree** (asserted in the validator to
  within 0.045).
* **Deaths carry more `any_substantial_change` than cases at `+1`** (0.68 vs 0.61) because the death
  block is wider (90 % width 51.2 % of the median against 38.6 %), so more mass escapes a band of
  fixed width. Excluding the harmonisation paths, deaths `+1` barely moves (median 321 vs 322), so
  the harmonisation branch is worth under 0.01 of the `+1` reacceleration.

### 3.3 Spillover — `forecasts/all/spread/2026-12-22_full.csv` (80 rows)

**The window is corrected this run.** The spec's event is "reported **after the information
cutoff** and by `horizon_date`", so the hazard runs **2026-12-23 … horizon = 5, 12, 19, 26 days**.
The 2026-11-10 … 2026-12-15 runs integrated over `days_from_anchor` (9/16/23/30 here), which
double-counted the anchor-to-cutoff gap. On the old convention this run's `+4` would read
**0.143** against 0.146 last week; the corrected figure is **0.125**. The implied weekly
all-neighbour hazard — the comparable quantity — falls **0.0381 → 0.0360**.

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then DRC
has reported **12 518** further confirmed cases to the anchor and **no land neighbour has reported a
single confirmed BDBV case**. ECDC's 17 December entry reports **no counts for any land neighbour**;
UKHSA week 50 lists Uganda's outbreak as over, Kenya with no case since 19 October, and Nigeria
Ebola-free since 7 December. Weighting each elapsed week by that week's DRC case flow relative to
the `OBS_END` week gives **29.50 anchor-week equivalents** of zero (26.92 last run). Against a
lognormal prior on the all-neighbour weekly hazard (median 0.10, 90 % 0.02–0.40), the zero-count
posterior mean is **λ_A = 0.04282/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
fifteen weeks to `OBS_END` — the Kenya index transiting Kampala on 2 October and the Nigeria index
flying out of Uganda on 3 October — give 0.133/week, trimmed to **0.100/week** (0.105 last run)
because both downstream chains are formally closed and no third presence has been documented in
eleven weeks. Multiplying by `P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT` of
1.10 gives **λ_B = 0.02750/week**. Blending `λ_ANY = 0.68·λ_A + 0.32·λ_B = **0.03792/week**`, with
the weight on the zero record raised 0.67 → 0.68 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using the **2-week mean** weekly
confirmed cases from §2.3 plus an undetected floor (Ituri 151.5, North Kivu 278.5, Haut-Uele 8.5,
Tshopo 0.5, South Kivu 0 at the full `UNDETECTED_FLOOR` = 3.0; **Bas-Uele and the Ubangis at
`ENDED_FLOOR` = 2.0**, because Sud-Ubangi is 87 days and Bas-Uele 70 days past the 42-day threshold
at 18 December and Nord-Ubangi is 37 days silent). Corridor weights `w_ip` are **static geography
plus the mobility README**, carried over unchanged from the 2026-11-24 run. Shares are `E_i^0.75`.

| neighbour | E_i | share | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|---|---|
| **Uganda** | 259.2 | 0.600 | 0.02275 | 0.296 | 0.016 → 0.037 → 0.058 → **0.078** | 0.020 |
| **South Sudan** | 45.5 | 0.163 | 0.00617 | 0.824 | 0.004 → 0.010 → 0.016 → **0.021** | 0.008 |
| **Rwanda** | 25.2 | 0.104 | 0.00396 | 0.138 | 0.003 → 0.007 → 0.011 → **0.014** | 0.002 |
| **Burundi** | 10.6 | 0.055 | 0.00207 | 0.000 | 0.001 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Central African Republic** | 4.2 | 0.027 | 0.00102 | 0.000 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Tanzania** | 3.5 | 0.024 | 0.00089 | 0.000 | 0.001 → 0.002 → 0.002 → **0.003** | 0.001 |
| **Zambia** | 1.6 | 0.013 | 0.00049 | 0.000 | 0.000 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Republic of the Congo** | 1.1 | 0.010 | 0.00037 | 0.000 | 0.000 → 0.001 → 0.001 → **0.001** | 0.000 |
| **Angola** | 0.5 | 0.005 | 0.00020 | 0.354 | 0.000 → 0.000 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | — | — | 0.026 → 0.061 → 0.094 → **0.125** | 0.034 |

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **60 %** of all neighbour hazard, up from 59 %, because the corridor's own
  province is now **two thirds of the national count** (287 of 427) with Beni, Mutwanga, Butembo,
  Katwa, Kalunguta, Kyondo, Mabalako, Oicha and Musienene all in the daily hotspot lists of 13–19
  December. Its **Ituri share falls 0.333 → 0.296** accordingly. The seven DRC→Uganda crossings in
  the mobility README carry **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe and
  Kamango/Busunga in Beni/Mutwanga. The corridor multiplier is held at **0.80** because the two
  sides cancel: more cases next to the corridor, but **seven of North Kivu's points of control (in
  Beni, Oicha and Mabalako) were on strike from 14 December and had not returned by 19 December**,
  with only 16 of 23 strategic sites declared (69.6 %) and report completeness 60.9 %.
* **South Sudan** keeps the second rank at an unchanged multiplier of **0.97** while its exposure
  *falls* with Haut-Uele's flow (11 → 6 cases). Haut-Uele's point-of-entry completeness **recovered**
  (five of 17, 29 %, on 13–14 December to 13–14 of 17, 76–82 %, on 15–19 December) but its
  laboratory reporting stayed at **three of 13 (23.1 %)** all week with a sample table that does not
  reconcile (**62 samples against 55 positives**, 19 December), its contact follow-up was the second
  lowest in the country (77.4 %), its **Ervebo stock has been at zero since 16 December**, community
  resistance defeated **all three** of its post-mortem swabs on 14 December, and the **Rungu health
  zone saw 12 of its 131 contacts (9.2 %)** on 18 December after 119 fled armed exactions. Its
  exposure is **82 %** Ituri-driven and it shares the highest `q_local` (0.52) with CAR. The
  published 12-week ≈69 % figure from the June modelling study has now failed for **26 weeks** and
  its **level** is not used; its **ranking** (South Sudan ≫ Rwanda ≫ Burundi) is, and the validator
  asserts it at every horizon.
* **Rwanda** holds its share at **0.104**: 70 % of its exposure weight sits on North Kivu, which
  rose again. Multiplier 0.75 for dense surveillance; lowest `q_local` (0.24).
* **Central African Republic** stays below Burundi (share 0.027) because its exposure is now almost
  entirely floor — and its multiplier is held at the maximum **1.00** precisely because what remains
  is unobserved and is about to become more so: **MSF announced on 13 December that it will cease
  activities in the Yakoma and Wapinda health zones of Nord-Ubangi, support ending 31 December**,
  inside this window; Nord-Ubangi registered **0 % point-of-entry report completeness and no
  traveller at all** on 13 December; Bas-Uele covered **28–30 of its 61 sites (46–49 %)** with the
  national border-hygiene services not functional.
* **Burundi and Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29 but
  which is **absent from the national alert table throughout the window** and reports the country's
  weakest point-of-entry coverage; its undetected floor stays at the full 3/week.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals, each at or
  under 0.2 % at `+4`.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and each
is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it at or below the independent sum. Because the CSV carries three decimal places, the
Fréchet bounds `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` are **re-imposed on the rounded values** before
`ANY` is written (then made monotone by a running maximum). The written values satisfy the bounds at
every horizon: `+1` 0.016 ≤ 0.026 ≤ 0.026; `+2` 0.037 ≤ 0.061 ≤ 0.064; `+3` 0.058 ≤ 0.094 ≤ 0.099;
`+4` **0.078 ≤ 0.125 ≤ 0.132**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally acquired
case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is **0.000 at +1**
(the 5-day post-cutoff block is far shorter than the 11-day lag) and 0.008 / 0.022 / 0.034
thereafter; `local ≤ imported` holds by construction and is asserted, as is the all-zero `+1`
column. The conditional-on-importation record is not negligible — Uganda's May importation produced
5 local cases and Kenya's October index produced 8 secondary cases — which is why `q_local` is
0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the mobility
file does not cover and which are the likeliest route for an unobserved importation; neighbour-side
testing capacity and case definitions, so a neighbour's *detection* probability is assumed rather
than measured; whether the point-of-control strike in Beni/Oicha/Mabalako has raised the chance that
an infectious traveller crossed into Uganda unscreened during 14–19 December, which no source
quantifies; South Sudan's and CAR's border-district surveillance, for which the repository carries
no indicator at all; whether the end-of-year holidays change cross-border movement in either
direction, which no in-repo source addresses; and whether anything has changed in any neighbour
since **2026-11-15**, the latest report date on any non-DRC country entry in the repository. The
level of `ANY` is therefore the least evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-12-22_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-12-18** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.660, sigma 0.440)        90% CI ~ [0.49, 0.80]
CFR_obs  ~ 0.572 * lognormal(cv 0.046)
rho_C    = rho_D * CFR_true / CFR_obs * exp(RHO_C_TILT) * lognormal(sigma 0.12)
           [RHO_C_TILT = 0.000 this run -- retired, not reversed]
```

**The `CFR_obs` read (0.572, up from 0.565)** triangulates: published cumulative
`6 843/13 637 = 0.5018`; with the pending Ituri harmonisation `7 157/13 637 = 0.5248`; 28-day
`1 033/1 816 = 0.5688`; 14-day `511/879 = 0.5813`; last 7 days `245/427 = 0.5738`; level-ratio
0.5808; and an upward pull from the confirmed cases whose outcome is still pending — **2 945 of the
13 637 confirmed cases have no recorded outcome** and the series separately reports **909** suspected
cases under investigation at 19 December. The outcome-known ratio `6 843/(6 843 + 3 849) = 0.6400` is
an upper bound only. 0.572 sits **just above the 28-day read and below the 14-day**, the same rule as
the last three runs; the fact that the **7-day read (0.5738) is again *below* the 14-day (0.5813)**
is the evidence that the December step is being absorbed rather than extended, and the CV is cut
0.048 → 0.046 because the four flow reads converged to a ±1.1 % band — but no further, because the
published cumulative and the outcome-known ceiling still bracket a 28 % span. The validator asserts
`0.5018 < CFR_OBS < 0.6400`.

**The signals behind `rho_D = 0.660`** (down from 0.670; sigma 0.435 → 0.440). Against death
ascertainment this week:

* the **community share of confirmed deaths reversed**, 0.655 → 0.623 → 0.590 → **0.648**
  (158 community against 86 in-centre across the seven reporting days), so more counted deaths again
  depend on a post-mortem swab — and a community death is a death that was *not* in care;
* **death alerts fell 1 194 → 1 020 (−14.6 %)** while total alerts *rose* 33 777 → 35 412;
* **Haut-Uele failed all three of its attempted post-mortem swabs on 14 December**, with community
  resistance at Isiro, Wamba and Watsa and **a secured body taken back by its family at Watsa**;
* **Ituri's swab failures rose to 12 %** (nine of 71 on 18 December, nine of 68 on 19 December)
  against three of 73 (4 %) on 16 December, and **two mining-landslide deaths could not be swabbed**;
* **Tshopo took no post-mortem swab at all on 19 December** against 14 failures and 48 deferrals,
  and only two of 14 on 13 December;
* **North Kivu's burial backlog ran at 96–110 deferred alerts a day**, "disturbed by the strike of
  the providers at Beni";
* **Bas-Uele** repeatedly carried out no complete safe and dignified burial at all.

For it: North Kivu **left no body unswabbed on 18 December** and swabbed 65–78 a day; alert
verification stayed at **100 %** every day. Net: **−0.010**, one and a half times last week's rise
and no more, because this is a **cumulative** nowcast and one degraded week is ~3 % of the
cumulative denominator.

**Signals behind the case side: the tilt is retired, not reversed.** The CFR identity pushes `rho_C`
down about 2.7 % (because `CFR_obs` rose 1.24 % and `rho_D` fell 1.49 %). The direct case-side
evidence that justified last week's `RHO_C_TILT = +0.020` has **gone into reverse**:

* the **share of cases first detected at death ROSE 0.347 → 0.370** (158 of 427);
* **national contact follow-up fell 82.0 % → 73.5 %** before recovering only to 78.9 %, with the
  **Beni health zone at 32–55 %** and **1 341–2 293 contacts lost to follow-up for more than
  72 hours**;
* the **investigation rate of validated suspected cases fell 97.2 % → 79.6 %**.

Against: **alerts notified rose** 33 777 → 35 412 on 100 % verification; the **transfer rate held**
(53.4 % against 52.4 %); and the strike that caused most of this was **lifted on 17 December**, so
the degradation is transient. The honest answer is therefore to **retire the tilt** (+0.020 → 0.000)
rather than to make it negative, and to widen `RHO_C_EXTRA` 0.11 → **0.12**. Net: `rho_C`
**0.483 → 0.459**.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.295 | 0.386 | **0.459** | 0.541 | 0.674 |
| cases | underreporting_rate | 0.326 | 0.459 | **0.541** | 0.614 | 0.705 |
| cases | underreporting_factor | 1.48 | 1.85 | **2.18** | 2.59 | 3.39 |
| deaths | reporting_rate | 0.485 | 0.591 | **0.660** | 0.723 | 0.800 |
| deaths | underreporting_rate | 0.200 | 0.277 | **0.340** | 0.409 | 0.515 |
| deaths | underreporting_factor | 1.25 | 1.38 | **1.52** | 1.69 | 2.06 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.674 = 0.326`), and `underreporting_factor` at `hi90` is
`1/0.295 = 3.39`. Medians map to medians (`1 − 0.459 = 0.541`, `1/0.459 = 2.18`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.572 × 0.459 / 0.660 = 0.3982`,
inside the prior (median 0.408, 90 % CI [0.30, 0.52]) and a little below it — the gap is the
retired tilt and the widened extra sigma, both named. Implied true cumulative totals at the anchor:
**≈29 530 cases and ≈10 305 deaths** to 2026-12-18, against 13 566 / 6 800 reported (last run
≈27 355 / ≈9 845 against 13 210 / 6 598). The BlueDot external anchor of roughly 0.5 reporting rate
on 9 June and Dalziel's 0.33–0.83 range both still contain the case-side median.

**Signals I could not assess:** no serosurvey; no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all); no capture–recapture between the alert and laboratory
systems; no published onset-date distribution; and no revision history of the cumulative series from
which to measure ascertainment drift directly. The Ituri harmonisation remains the single
observation of the long tail and is treated as **late reporting**, not as never-reported — which is
why it is included in the `CFR_obs` read (the 0.5248 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-12-22_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-12-20` (**2026-12-14 … 2026-12-20**) — **exactly the provider-strike
week** — restricted to those that will **eventually** be reported as confirmed. Never-reported cases
and deaths are §3.4. The series (with the sitrep fill) ends 2026-12-19, so the **last cohort day has
no visible first reports**; the shares below are read over the six cohort days that are present and
cross-checked against the full week to `OBS_END`.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   36.0 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (129 community deaths / 359 cases over the six cohort days
                                 present = 0.3593; 158/427 = 0.3700 over the full week)
        64.0 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  63.0 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        37.0 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      12.8 % of cases, 15.0 % of deaths
scenario spread   delay x lognormal(sigma 0.36 cases / 0.37 deaths), and with probability
                  P_DRAG = 0.31 a dragged-backlog scenario x (1 + U(0.25, 0.90))
STRIKE    CERTAIN: reporting TIME over cohort days 0-4 (14-17 Dec) runs at U(0.60, 0.90) of
          normal speed; the strike was lifted the evening of the 17th
holiday   with probability P_HOL = 0.55 the reporting TIME between cohort days 10 (24 Dec) and
          21 (4 Jan) is compressed by U(0.55, 0.90); after that it runs at normal speed again
onsets    uniform over the seven cohort days; a member's primary event sits at the MIDDLE of
          its day and the observation point at the END of day T, so its available reporting
          time is eff(T + 1) - eff(j + 0.5) on the effective clock eff(.) above.  (This is an
          improvement on the previous runs, which applied the compression to the horizon only;
          it is the exact double-censoring point EpiNow2 / Park et al. make.)
```

**Three changes drive the result, all reversals of last week's.** `PM_SHARE_C` **0.340 → 0.360**
and `COMM_SHARE_D` **0.578 → 0.630** (both read directly from the sitreps), so the blended mean
case delay lengthens 6.34 → **6.47 d** (7.25 → **7.43 d** with the administrative arm) and the
blended mean death delay 1.93 → **2.05 d** (3.52 → **3.84 d**). The administrative arms rise
0.118 → **0.128** (cases) and 0.132 → **0.150** (deaths) on the dated backlog inside the cohort
week — North Kivu's 99/96/110/101 deferred death alerts, Tshopo's 14 failures and 48 deferrals with
no swab taken on 19 December, Haut-Uele's laboratory reporting completeness of three of 13 (23.1 %)
with 62 samples against 55 positives, Bas-Uele's laboratory still without a freezer or refrigerator
and six of 58 weekly samples non-conforming, and the coordination pillar naming strikes over unpaid
bonuses as paralysing field activities on every day 14–19 December. And the **strike compression is
carried as certain**, which is new: the cohort's first four days ran at 60–90 % of normal reporting
speed.

**Identities.** On every scenario `R(T)` is the share reported by the end of cohort day `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence `unreported_this_week = Σ_k late_report_+k +
still_unreported_+4` and `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold
**exactly on all 120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per
quantity, so the identities hold only approximately for the medians — for cases
`0.432 + 0.185 + 0.081 + 0.021 + 0.011 = 0.730` from the written 3-dp values against a median
`unreported_this_week` of **0.756**; for deaths `0.270 + 0.060 + 0.033 + 0.016 + 0.012 = 0.391`
against **0.394**. The 0.026 gap on cases is larger than last run's 0.010 because the scenario
spread is wider (`SCEN_SIG_C` 0.34 → 0.36, `P_DRAG` 0.27 → 0.31, plus the certain strike
compression), which pushes the median of a sum away from the sum of medians. At every quantile
level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the validator
checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.756** | 0.432 | 0.185 | 0.081 | 0.021 | 0.315 | 0.114 | 0.033 | **0.011** |
| deaths | **0.394** | 0.270 | 0.060 | 0.033 | 0.016 | 0.121 | 0.061 | 0.028 | **0.012** |

Reading: of the cases with onset 14–20 December that will ever be confirmed, about **24 %** had
been reported by 20 December (28 % last run); roughly **43 %** arrive in the week to 27 December and
another **19 %** in the week to 3 January, leaving **1.1 %** still to arrive after four weeks. For
deaths the cohort is far less truncated (**39 %** outstanding, against 35 % last run) because a
death in a treatment centre is reported almost immediately and even a community death waits only
for its swab result — but it is **more** truncated than last week because the community share rose
to 0.648 and the burial backlog grew. The `+3` case late-report fraction **rises 0.050 → 0.081**:
that is the holiday compression (cohort days 10–21) pushing mass into the 4–10 January week, the
same recovery-week catch-up that §3.1 and §3.2 carry.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; the burial and sample backlog counts are
province-day snapshots, not a cohort-level triangle; **the magnitudes of both the holiday
compression and the strike compression are assumed, not measured** — the in-repo record gives the
*existence* of each (three of eight gaps around public holidays; the 14–17 December strike and its
lifting) but not their size; and because the series stops one day short of `current_week_ending`,
the final cohort day's own first reports are **not** visible.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity is
`new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths. The
regime probabilities are path weights; nothing is classified on the median. The check runs the other
way too — the `peak_decline` probability equals the mass of the **written** `new` quantile grid below
the regime boundary at all **sixteen** metric×horizon cells (§3.2, asserted to within 0.045). And the
median path is itself inside `continued_trend`: the median weekly-equivalent case flow moves
419.4 → 409.6 → 441.9 → 415.4, which between the first and last block mid-points is
`ln(415.4/419.4)/3 = −0.32 %/week`, inside `C ± 0.045` of its own `C = −0.02231`
(`|−0.0032 + 0.0223| = 0.0191 ≤ 0.045`) — so `continued_trend` must be the modal regime, and it is
(0.39–0.48 everywhere), which the validator asserts.

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only
through *changes* in reporting over the window, not through its level. The assumption is **not**
stable ascertainment: `ASC_SIG = 0.032/wk` and `ASC_D_SIG = 0.029/wk` are random walks on the
reporting rate, both **raised** this week precisely because ascertainment demonstrably moved
(contact follow-up 82.0 → 73.5 → 78.9 %, investigation rate 97.2 → 79.6 %, death alerts −14.6 %).
What is assumed stable is the *expected* reporting rate: the central path carries no drift in
ascertainment, so the §3.4 medians (0.459 cases, 0.660 deaths) are taken to apply through the
window. The reported death-to-case relationship is kept consistent with the different ascertainment
of the two metrics: `RHO0 = 0.5786` is a *reported* ratio and the implied true CFR is
`0.572 × 0.459 / 0.660 = 0.398` — i.e. the reported ratio is high **because cases are much worse
ascertained than deaths** (2.18× against 1.52×), not because the disease got more lethal. §3.1's
medians keep the reported ratio at 0.585–0.598, within 3 % of `RHO0`, so the two deliverables tell
the same story about who is counted.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 covers reports that
never arrive, §3.5 the delay among reports that do. The implied share of the **cohort's true** cases
reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

```
cases : 0.459 x (1 - 0.315) = 0.315   0.459 x (1 - 0.114) = 0.407
        0.459 x (1 - 0.033) = 0.444   0.459 x (1 - 0.011) = 0.454   -> converges on 0.459
deaths: 0.660 x (1 - 0.121) = 0.580   0.660 x (1 - 0.061) = 0.619
        0.660 x (1 - 0.028) = 0.641   0.660 x (1 - 0.012) = 0.652   -> converges on 0.660
```

Both rise monotonically to, and never exceed, the nowcast rate (asserted). By the cohort's own week
only `0.459 × 0.244 = 11.2 %` of its true cases and `0.660 × 0.606 = 40.0 %` of its true deaths have
been reported — a plausible reading for a week in which the detection machinery in the dominant
province was on strike. The two together say: of 100 true cases with onset in that week, about **46**
will **ever** be confirmed; **11.2** had been confirmed by 20 December, **31.5** by 27 December
(+20.3), **40.7** by 3 January (+9.2), **44.4** by 10 January and **45.4** by 17 January, with the
last ~0.5 arriving after four weeks.

**Late reporting ↔ numbers.** The backfill in §3.5 *is* part of the reported counts in §3.1, and the
two are kept consistent in both directions. (i) The cohort's recoverable mass arriving in the week to
27 December (median 0.432 of the cohort) lands inside block `+1`, which is why `+1`'s median weekly
equivalent (419.4) is **above** `+2`'s (409.6) even though the central epidemic rate is negative. (ii)
The **strike dip of 14–17 December is read in the light of §3.5, not taken at face value**: the
cohort's reporting clock was running at 60–90 % of normal speed over exactly those days, which is
simultaneously (a) the reason `unreported_this_week` rises to 0.756, (b) the reason the growth reads
get `STRIKE_READ_ADJ = +0.008/wk`, and (c) the reason `L0_SD` is widened rather than the level cut.
(iii) The **deaths-only** backlog that had not cleared by 19 December appears in *both*: as
`P_STRIKE_D` in §3.1's `+1` block and as the raised `ADMIN_SHARE_D = 0.150` in §3.5. (iv) The
**holiday** term is one latent event with one probability (`P_HOL = 0.55`) shared by §3.1 and §3.5,
and it produces the same shape in both: a dip at `+1`/`+2` and a catch-up at `+3` (Numbers median
441.9 at `+3` against 409.6 at `+2`; late-report fraction 0.081 at `+3` against 0.050 last run).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same simulated trajectories. Each
neighbour's daily hazard is scaled by the *same* 250 000 Ituri and extension paths that generate
§3.1 and §3.2, raised to `TRAJ_POW = 0.90`, blended in that neighbour's own Ituri share. So the
composition shift that §2.3 measured flows straight through: **Uganda's exposure rises to 60 % of
all neighbour hazard and its Ituri share falls 0.333 → 0.296** because North Kivu — the province its
corridor actually touches — went from 59.7 % to 67.4 % of the national count; **South Sudan's
exposure falls** with Haut-Uele's 11 → 6 cases while its multiplier is held for blindness, not
incidence; **CAR's is almost all floor** because the Ubangis and Bas-Uele are past 42 days. The
overall level falls with the DRC trajectory and one more week of zero: the weekly all-neighbour
hazard goes 0.0381 → **0.0360**. And the §3.2 regime probabilities feed the same intuition — a
`peak_decline`-tilted Christmas block and a `reacceleration`-tilted recovery week are a *reporting*
pattern, so they are deliberately **not** allowed to move the spillover hazard: the trajectory
scaling uses the **latent** intensities `lamI`/`lamE`, not the reported block totals.

---

## 5. Self-check

| check | result |
|---|---|
| Row counts | numbers **16**, turning_points **40**, spread **80**, underreporting **6**, future_underreporting **18** |
| Headers | all five match the spec byte for byte (asserted) |
| Shared frame | `forecast_date = 2026-12-22`, `anchor_date = 2026-12-18` in all five; `days_from_anchor = 9/16/23/30` and `horizon_date = 2026-12-27 / 2027-01-03 / 2027-01-10 / 2027-01-17` in the three that carry them; `horizon_week_ending == horizon_date` |
| Anchor | `2026-12-18` is the latest date ≤ the cutoff on which the processed series publishes either metric (asserted directly against the CSV, including that 2026-12-19 is blank) |
| Interval ordering | `lo90 ≤ … ≤ median ≤ … ≤ hi90` on every quantile row of numbers, underreporting and late reporting |
| Numbers | non-negative integers; cumulative ≥ anchor and non-decreasing across horizons at **every** quantile level; `+1` cumulative = anchor + `+1` new at all 19 levels; 90 % width grows with horizon on both metrics |
| Turning points | `continued_trend + any_substantial_change = 1` and `any = plateau + peak_decline + reacceleration` exactly, at 2 dp, for all eight metric×horizon cells; probabilities derived from the Numbers paths and non-monotone across horizons; the four holiday shapes asserted |
| Spillover | non-decreasing in k; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` for both events at all four horizons; Uganda ≥ South Sudan ≥ Rwanda ≥ Burundi at every horizon; local `+1` identically zero; the weekly all-neighbour hazard falls against the 2026-12-15 run |
| Underreporting | three coherent monotone transforms of one written 3-dp reporting rate; medians map to medians; deaths better ascertained than cases; implied `CFR_true` = 0.398 inside the stated prior |
| Late reporting | identities exact on all 120 000 scenarios; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at all 19 levels; fractions in [0,1]; median identity gaps 0.026 (cases) and 0.003 (deaths) |
| Cross-deliverable | `peak_decline` probability = mass of the written `new` grid below the regime boundary at all 16 cells; implied cohort reporting rises in k and converges on the §3.4 rate for both metrics |
| Traceability | every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv`, `data/spread-summaries/spread_summary.json`, `data/context-summaries/context_summary.json`, `data/npi-summaries/npi_summary.json` or `data/pharma-summaries/pharma_summary.json`; every web input is cited with URL and date in §1.2 and supplies **no** current-outbreak count |

`validate_2026-12-22.py`: **3 662 assertions, all pass.**
