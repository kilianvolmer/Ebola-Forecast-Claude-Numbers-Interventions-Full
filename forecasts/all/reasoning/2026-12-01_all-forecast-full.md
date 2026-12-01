# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-12-01** (Tuesday) · information cutoff = the repository as it stands on
2026-12-01 · **`anchor_date` = 2026-11-29** · **anchor 12 366 confirmed cases / 6 082 confirmed
deaths** (3 421 recovered, 1 194 suspected cases in isolation) · one pass, one shared frame, five
CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-12-01_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-12-01_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-12-01_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-12-01_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-12-01_full.csv` | 18 |

Code, all under `forecasts/all/scripts/` (the repo convention for the combined run):

* `diagnostics_2026-12-01.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-12-01.py` — the model (numpy seed `20261201`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**.
* `validate_2026-12-01.py` — the self-check; **896 assertions, all pass**, including the Step-4
  reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; no scipy in this image, so the
incomplete-gamma CDF used in §3.5 is coded by series expansion / continued fraction inside the
script).

> **Headline.** **The break did not hold.** The 2026-11-24 run read the two low days of 19–20
> November (43 and 39 cases on 753 and 625 samples, 5.7 % and 6.2 % positive) as a step down in
> level and set `LEVEL_C` to 421.1/week; the nine days that followed delivered **604 cases**, the
> **85.5th percentile** of that run's `+1` distribution, and national positivity went straight
> back to **7.8 → 17.1 → 13.6 → 12.4 → 13.5 → 10.9 → 12.1 → 11.7 → 11.4 %**. The anchor is now
> **Sunday 2026-11-29**, so the frame is clean: four equal **7-day** blocks, `days_from_anchor`
> 7/14/21/28, and `current_week_ending` = `anchor_date`. The reported series is **flat with a mild
> upturn**: Sunday weeks 472, 458, 442, **454, 480**; 7-on-7 **+5.6 %**, 14-on-14 **+1.9 %**,
> 28-on-28 **−1.3 %**; the simple mean of eleven documented growth reads is **+0.49 %/week**. The
> model therefore carries `LEVEL_C` = **466.0 cases/week** and a drift of **−0.26 %/week**
> (Rt proxy **0.994**) — essentially flat, the most honest statement the data support — against
> last run's −2.97 %/week. Medians: **~464 → 463 → 458 → 453 new cases a week**, cumulative
> **13 755 cases / 6 816 deaths by 20 December** and **14 211 / 7 063 by 27 December**. The one
> genuinely new structural signal is **compositional**: Ituri fell 199 → **185** a week while
> **North Kivu rose 227 → 255** on the back of Beni, took the month's only new health zone
> (Kibirizi, 22 Nov), ran the country's worst contact follow-up (67.8–77.0 %) and transmitted
> **no alert data at all on 28 November**. The extension escalation changepoint branch is raised
> 0.32 → **0.38** for that. The Ituri **+314** death harmonisation has still not re-entered the
> series **thirty** reporting days after being published once and withdrawn, and both UKHSA
> (week 47, updated 26 Nov) and ECDC (entry of 26 Nov) reproduce the in-repo series exactly, so
> `P_HARM` is cut **0.09 → 0.07**.

---

## 0. What changed since the 2026-11-24 run, and the score

No forecast is mounted under `prior_forecasts/`; the history is scored directly out of
`forecasts/all/*/` by `diagnostics_2026-12-01.py` §7. Percentiles are read off the published
19-point quantile grid by linear interpolation.

### 0.1 Score of the resolved horizons

**(a) The 2026-11-24 run's `+1`, now FULLY observed** (anchor 2026-11-20, 9-day block
2026-11-21 … 2026-11-29). `C[11-29] − C[11-20] = 12 366 − 11 762 = 604` cases and
`D = 6 082 − 5 775 = 307` deaths.

| metric | `+1` median | 90 % | observed | **percentile** |
|---|---|---|---|---|
| new cases | **531** | 427 – 651 | **604** | **85.5th** |
| new deaths | **285** | 221 – 377 | **307** | **70.0th** |

**(b) The 2026-11-17 run's `+1`, now fully observed** (anchor 2026-11-14, 8-day block
2026-11-15 … 2026-11-22): 510 cases against a median of 520 → **42.1st**; 264 deaths against 273
→ **40.0th**. (That run was scored last week on a 6-of-8-day extrapolation at 45.6 / 53.8; the
completed block puts it slightly lower.)

**(c) The 2026-11-10 run's `+2`, now fully observed** (15-day block 2026-11-08 … 2026-11-22):
966 cases against a median of 467 — but that median is a **7-day** block quantity against a
15-day realisation, so the >95 reading printed by the diagnostics is a block-length artefact, not
a miss, and is disregarded. The same applies to the `+2` rows of the other two runs.

**Running score of the `+1` case percentile across ten runs:** 95, 55, 73, 50, 52, 19, 37, 31,
**42**, **86**. Mean over all ten ≈ **54**; mean of the last four ≈ **44**. Deaths `+1`:
80, 55, 65, >95, 55, 5, 54, 43, **40**, **70**.

### 0.2 What that says, and what I changed as a result

The 2026-11-24 run's error was **not** in its width — 604 sat comfortably inside its 90 % band —
but in its **median**. It was produced by two terms of the level blend that between them carried
**43 %** of the weight: `RECENT_C` (an EWMA of the last ten daily increments, half-life 3 days,
0.27) and `LAST3_C` (the last three daily increments, 0.16). Those two terms encoded the 19–20
November dip as a level change. It was not one.

1. **`LAST3_C` is removed from the blend and replaced by the last complete week.** Weights move
   from (fit4, fit5, mean4, last-2-wk, recent, **last-3-d**) = 0.18/0.15/0.07/0.17/0.27/0.16 to
   (fit4, fit5, mean4, last-2-wk, recent, **last-week**) = **0.16/0.14/0.12/0.22/0.18/0.18**. The
   justification is empirical and stated as a rule rather than a one-off: with day-of-week ratios
   spanning 0.956 (Fri) to 1.097 (Wed) and a week-on-week log sd of 0.124, three consecutive days
   cannot distinguish a level change from noise, and this is the second time a three-day read has
   moved the median in the wrong direction.
2. **The level rises 421.1 → 466.0 cases/week** and the drift from −2.97 %/week to
   **−0.26 %/week** (Rt proxy 0.937 → **0.994**).
3. **The drift construction changes shape.** Last run took a simple mean of thirteen reads and
   shrank it 10 % toward zero. This run the eleven-read mean is itself **+0.49 %/week** — i.e. the
   data say "flat, possibly rising" — so a shrink toward zero would be meaningless. Instead the
   read is blended with an explicit, named **forward prior** of **−0.020/week**
   (`W_READ = 0.70`, `R_PRIOR = −0.020`), justified in §2.4 and §2.5 by the response scale-up and
   by WHO's own three-week read, and openly weak because Africa CDC and CDC CFA both say the
   outbreak is not under control.
4. **Level uncertainty is cut only slightly**, `L0_SD` 0.100 → **0.090**. The series' dispersion
   did fall (week-on-week log sd 0.136 → **0.124**; residual sd about the 8-week fit 0.061 →
   **0.041**), but the level estimators still disagree by 8 % between the last week (480) and the
   EWMA (454.5), so the `+1` block keeps a log sd of **0.119** against the series benchmark of
   0.124.
5. **`R_INF_MU` −0.035 → −0.025** (relaxation target; Rt proxy 0.946). Four flat weeks make a
   −3.5 %/week attractor too strong an assumption.
6. **The component split is re-estimated from in-repo provincial data and given slightly more
   weight**, `COMP_SHRINK` 0.15 → **0.20** (§2.3).
7. **Changepoint branches re-balanced** to [control **0.40**, extension escalation **0.38**,
   Ituri rebound 0.22] (§2.5).
8. **`P_HARM` 0.09 → 0.07**; **`P_DEFER` 0.14 → 0.13**; **`SIG_C`/`SIG_D` 0.062/0.085 →
   0.058/0.080**; **`RHO0_SD` 0.058 → 0.052** (§2.6, §2.2).
9. **Underreporting: `rho_D` 0.640 → 0.645** and `CFR_OBS` 0.527 → **0.522** (§3.4), so the case
   reporting rate rises 0.484 → **0.493**.
10. **Late reporting: the administrative arms rise** (cases 0.095 → **0.105**, deaths 0.110 →
    **0.120**) and `P_DRAG` 0.24 → **0.25**, while the post-mortem arm falls 0.346 → **0.327** and
    the community death arm 0.646 → **0.628**. Net: cases `unreported_this_week` 0.714 →
    **0.711**, deaths 0.354 → **0.357** (§3.5).
11. **Spillover:** `ANY_NEIGHBOUR` imported at `+4` is **0.156** over 28 days against 0.161 over
    30 days last run — an implied weekly hazard of 0.0406 against 0.0409, i.e. **unchanged**. What
    moves inside it is the allocation: **Rwanda up** (share 0.087 → 0.093) because North Kivu is
    now the largest component, **South Sudan down on exposure but up on multiplier** (0.90 →
    **0.92**), **Uganda essentially flat** at 57 % of all neighbour hazard (§3.3).

### 0.3 Other calls that resolved

* **Turning points.** Scoring the 2026-11-24 run's `+1` on **its own** convention (the weekly
  equivalent of the realised 9-day block, `604 × 7/9 = 469.8`, against *its* fixed level 421.09
  and its fixed `C` of −0.02967, band ±0.045): `lg = ln(469.8/421.09)/(9/7) = +0.0850/wk`, which
  is **> C + 0.045** and **> +0.045**, so it resolves to **reacceleration** — the regime that run
  wrote at **0.26** for cases at `+1`, its joint-second. For deaths, `307 × 7/9 = 238.8` against
  234.34 gives `lg = +0.0146/wk`, which is inside `C ± 0.045` because `C = −0.02967`
  (|+0.0146 + 0.0297| = 0.0443 ≤ 0.045), so deaths resolve — barely — to **continued_trend**,
  written at 0.31. The convention is **retained unchanged**; what the resolution says is that the
  *level*, not the convention, was the problem.
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-11-29 was 0.054 at `+1`; local 0.000.
  **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-11-29.** The zero record now runs to **161 days / 23.0 weeks** since Uganda's last case
  (2026-06-21), over which DRC has reported a further **11 318** confirmed cases.
* **The Ituri mortality harmonisation did not land, again.** Daily death increments 23–29
  November were 35, 37, 39, 35, 47, 31, 26 — no step, thirty reporting days after N°169.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-11-29**; the anchor and every weekly total, growth read, fit, CFR read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the upstream INSP files |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°184–199** (reporting days 14–29 Nov): per-day national counts, community-vs-treatment-centre death splits, province splits and laboratory volume/positivity; the **Ituri and North Kivu provincial cumulative series** for 17–29 November (used to rebuild the component split in §2.3); the Kenya / Nigeria / Uganda / Switzerland / United Kingdom / France / Germany country records; WHO external sitrep 27 (data as of 15 Nov) |
| `data/context-summaries/context_summary.json` | daily national and provincial laboratory positivity (new samples vs re-samples vs samples taken from deaths), contact-follow-up rates and denominators 22–29 Nov, burial and swab performance by province, point-of-entry completeness and traveller volumes, isolation-transfer rates, bed occupancy, the Butuhe closure, the Avakubi / Iga Barriere closures, insecurity and resistance entries, and the record of the 493 unallocated Ituri deaths |
| `data/npi-summaries/npi_summary.json` | daily alert counts and verification rates (2 380 on 28 Nov in six provinces, 100 % verified, North Kivu contributing none; 3 492 on 29 Nov in seven provinces, +47 % in a day on North Kivu's return with 1 666 alerts, 100 % verified, 9.8 % validated, 52.3 % of investigated suspects transferred), the point-of-entry and point-of-control activity log (the Foner Kasindi alert of 23 Nov, the new Pont Kibali / Pont Nzoro control points of 23 Nov, the Aungba corridor, the 'Fleuve sans Ebola' river-transport briefings of 26–27 Nov), WHO week-46 alert and contact aggregates |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: North Kivu **5 342 (23 Nov) → 6 019 (25) → 6 459 (26) → 6 653 (27) → 6 794 (28) → 6 800 (29)** persons vaccinated, doses received **7 500**, contacts vaccinated 496 → **819**, Beni 66.9–69.4 % of the provincial total; Haut-Uele 4 345 (23 Nov) → **5 474** (29 Nov, 86 % coverage, 626 doses left) and **six vaccination rings** opened around cases on 29 Nov; Tshopo **15 964** (27 Nov, 106.7 % of plan); Ituri — mobile vaccination units (UIV) launched in **Mandima, Rwampara, Komanda and Tchomia** on 23 Nov, ring opening 16 of 22 (28 Nov) and 21 of 26 (29 Nov); the launch of free-of-charge care in 14 Ituri health zones (27 Nov); BRAVO study daily figures |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-11-24_full.csv`, `…/2026-11-17_full.csv`, `…/2026-11-10_full.csv`, `forecasts/all/reasoning/2026-11-24_all-forecast-full.md` | the three previous combined runs, scored in §0; the 2026-11-24 reasoning file is also the source of the Friday-week Ituri/extension history quoted for context in §2.3 (it is an in-repo derivation of the same INSP province splits) |

**Note on the feed.** The repository's series now runs to reporting day **2026-11-29**, two days
behind the cutoff, and the summaries carry entries dated up to **2026-11-30**. There is **no feed
lag at the anchor** this run, which is why `days_from_anchor` is 7/14/21/28 rather than the
9/16/23/30 of last week, and why the late-reporting cohort week ends exactly at the anchor.

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Updates for Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | latest entry **2026-11-26**, fetched 2026-12-01 | **external check**: DRC **12 021 confirmed cases including 5 904 related deaths as of 25 November, data up until 24 November** — **identical to the in-repo series at 2026-11-24** (12 021 / 5 904) and still unharmonised. Besides DRC it mentions only the Nigeria case of 20 October medically evacuated to Switzerland — **no land neighbour**. |
| UKHSA, *Outbreaks under monitoring: week 47 (week ending 22 November 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-47-week-ending-22-november-2026 | updated **2026-11-26**, fetched 2026-12-01 | **external check**: DRC **11 762 confirmed cases and 5 775 confirmed deaths as of 20 November**, an increase of **386 cases and 207 deaths** on the week-46 report — reproduced **exactly** by the in-repo series (`11 762 − 11 376 = 386`, `5 775 − 5 568 = 207`). Confirms the series and that the harmonised base is **not** being carried. Kenya 9 confirmed / 2 deaths, none since 19 Oct; Nigeria 1 case, no additional; Uganda's outbreak declared over 27 August, 20 confirmed / 2 deaths. WHO risk: very high in DRC, **high for countries with land borders adjoining the DRC**, low elsewhere. |
| CDC Center for Forecasting and Outbreak Analytics, *Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo*, https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | assessment as of **2026-11-02**, fetched 2026-12-01 | the published scenario framing through January 2027, used **qualitatively**: **Scenario C** (very large, sustained outbreak, high-intensity transmission in multiple areas, geographic expansion, higher cross-border risk) assessed **most likely with moderate confidence**, several indicators consistent with Scenario B, **none** with Scenario A; reported cases "have stabilized in recent weeks" but CDC cautions this "may reflect reporting lags or under-detection rather than real control". This is the main external reason `R_PRIOR` is only −0.020/week and `W_READ` only 0.70 (§2.4), and the main external reason the `+1` upside is kept generous. No counts taken from it. |
| Al Jazeera, *Africa CDC says Ebola outbreak in DR Congo still not under control*, https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **2026-11-15**, carried forward from the 2026-11-24 run | public response context, **qualitative only**: over **80 %** of new cases arise outside known contact lists and over **65 %** of deaths occur in the community. Corroborates §3.4 and §3.5 (the in-repo community share for 23–29 Nov is 0.628). |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-the-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: ~1 345 true cases (95 % CI 735–2 255) against the confirmed count of that date, i.e. a reporting rate of roughly **0.5**. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk and its time-varying Poisson-regression version; headline **0.81 exported cases per 1 000 reported, 0.17 per 1 000 excluding medical evacuations**, for cases *outside Africa* — used as the structural template for a crude hazard, not as a numerical neighbour prior. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the **23 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10, carried forward | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |
| CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | 2026-06-11 | existence and framing of the published scenario work (explicitly "a planning tool"). Too stale to constrain a December forecast and **not used numerically**. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for **population-level deployment and activity
counts**; the laboratory material used is **throughput and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-12-01
anchor_date         2026-11-29   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present.  A SUNDAY.)
anchor              12 366 confirmed cases, 6 082 confirmed deaths (3 421 recovered)
horizons +1..+4     2026-12-06, 2026-12-13, 2026-12-20, 2026-12-27   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    7, 14, 21, 28
block length        7, 7, 7, 7 days for the "new" counts
current_week_ending 2026-11-29   (latest Sunday on or before 2026-12-01 == anchor_date)
horizon_week_ending 2026-12-06, 2026-12-13, 2026-12-20, 2026-12-27  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-11-23 … 2026-11-29**, and because the series ends
exactly at `current_week_ending` every cohort day has its *own* first reports visible — the
cleanest configuration this task has had in a month.

**Data holes.** The last **26** days to the anchor are complete: one sitrep per reporting day,
N°174–N°199, and the parsed province splits sum **exactly** to the national daily increments on
every day of the cohort week (34+34+1 = 69, 26+31+7+2 = 66, 20+36+9+3 = 68, 27+54+3+3 = 87,
32+43+3 = 78, 30+26+7+1 = 64, 16+31+1 = 48). The only two gaps in the last 60 days are
**2026-10-09** (3-day increment) and **2026-11-02** (2-day increment). That is the empirical
basis for leaving `P_MISS` where it was (§2.6).

Kenya (9 confirmed, 2 deaths, 42-day countdown from 12 Nov), Nigeria (1 confirmed, countdown from
27 Oct), Switzerland (2 medical evacuations, patient discharged 11 Nov), France (1
travel-associated, ended), Germany (1 medical evacuation) and the United Kingdom (1 medical
evacuation, 5 Nov) share **no land border** with DRC, so under the spec none is in the neighbour
set. They matter as evidence (§3.3), not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending Sunday, the anchor's weekday — the
same calendar UKHSA, ECDC and WHO use):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-09-13 | 572 | 81.7 | 284 | 40.6 | 0.497 |
| 2026-09-20 | 475 | 67.9 | 222 | 31.7 | 0.467 |
| 2026-09-27 | 383 | 54.7 | 192 | 27.4 | 0.501 |
| 2026-10-04 | 487 | 69.6 | 224 | 32.0 | 0.460 |
| 2026-10-11 | 463 | 66.1 | 233 | 33.3 | 0.503 |
| 2026-10-18 | 486 | 69.4 | 221 | 31.6 | 0.455 |
| 2026-10-25 | 508 | 72.6 | 285 | 40.7 | 0.561 |
| 2026-11-01 | 472 | 67.4 | 239 | 34.1 | 0.506 |
| 2026-11-08 | 458 | 65.4 | 228 | 32.6 | 0.498 |
| 2026-11-15 | 442 | 63.1 | 239 | 34.1 | 0.541 |
| 2026-11-22 | 454 | 64.9 | 239 | 34.1 | 0.526 |
| **2026-11-29** | **480** | **68.6** | **250** | **35.7** | **0.521** |

Daily increments 23–29 November: **69, 66, 68, 87, 78, 64, 48** cases and **35, 37, 39, 35, 47,
31, 26** deaths. Trailing windows of daily case flow:

```
last  2 days  112 cases  (56.00/day = 392.0/wk)   deaths  57  (28.50/day = 199.5/wk)
last  3 days  190        (63.33/day = 443.3/wk)   deaths 104  (34.67/day = 242.7/wk)
last  5 days  345        (69.00/day = 483.0/wk)   deaths 178  (35.60/day = 249.2/wk)
last  7 days  480        (68.57/day = 480.0/wk)   deaths 250  (35.71/day = 250.0/wk)
last 10 days  643        (64.30/day = 450.1/wk)   deaths 330  (33.00/day = 231.0/wk)
last 14 days  934        (66.71/day = 467.0/wk)   deaths 489  (34.93/day = 244.5/wk)
last 28 days 1834        (65.50/day = 458.5/wk)   deaths 956  (34.14/day = 239.0/wk)
```

Growth reads (`r` per week, natural log; `diagnostics_2026-12-01.py` §4):

```
 7-on- 7  cases  454 ->  480  r = +0.05569   deaths  239 ->  250  r = +0.04500
14-on-14  cases  900 ->  934  r = +0.01854   deaths  467 ->  489  r = +0.02302
28-on-28  cases 1929 -> 1834  r = -0.01263   deaths  978 ->  956  r = -0.00569
log-linear fit slopes  cases  4wk +0.01675  5wk +0.00248  6wk -0.01245  8wk -0.00638
                      deaths  4wk +0.02763  5wk +0.01371  6wk -0.01737  8wk +0.00368
fit endpoints          cases  4wk 470.0  5wk 463.3   4wk mean 458.5
                      deaths  4wk 249.0  5wk 245.5   4wk mean 239.0
daily log-linear fits  cases  14d -0.02540  17d +0.01480  21d +0.00357  28d -0.00129
                      deaths  14d -0.06709  17d +0.02016  21d -0.02736  28d +0.00287
   (fitted to the published reporting-day increments, each divided by its own block length)
```

Week-on-week log ratios over the last 11 weeks have sd **0.1241** (cases) and **0.1451**
(deaths); residual sd about the 8-week log-linear fit is **0.0410** and **0.0764**. Day-of-week
ratios since 1 September: Mon 0.988, Tue 0.970, Wed 1.097, Thu 0.984, **Fri 0.956**, Sat 0.981,
**Sun 1.000**. Sunday — the anchor's weekday — is *not* systematically low, so the 48 reported on
Sunday 29 November is a genuinely low day, not a calendar effect; it is also a single day.

**The anchor level.**

```
RECENT_C = 454.5/wk   exponentially weighted (half-life 3 days) mean of the last 10 daily
                      increments, x7
LASTWK_C = 480.0/wk   the last complete anchor-aligned week
LEVEL_C  = 0.16 x 470.0 + 0.14 x 463.3 + 0.12 x 458.5 + 0.22 x 467.0
         + 0.18 x 454.5 + 0.18 x 480.0
         = 75.20 + 64.86 + 55.02 + 102.74 + 81.82 + 86.40 = 466.03 cases/week (66.58/day)
LEVEL_D  = 0.16 x 249.0 + 0.14 x 245.5 + 0.12 x 239.0 + 0.22 x 244.5
         + 0.18 x 234.6 + 0.18 x 250.0 = 243.91 deaths/week
RHO0     = 0.50 x (243.91 / 466.03) + 0.50 x (956 / 1834)
         = 0.50 x 0.52337 + 0.50 x 0.52126 = 0.52232 reported deaths per reported case
```

**Cross-check on `LEVEL_C`.** The seven daily increments to the anchor are 48, 64, 66, 68, 69,
78, 87. Their **median is 68/day = 476/week** and the 20 %-trimmed mean (dropping 87 and 48) is
69.0/day = **483/week**. Both robust estimators sit **above** `LEVEL_C` = 466, which is where the
blend should be: it still leans toward the four-week base of 458.5 rather than chasing the week,
but it no longer sits 10 % below every robust estimator the way last run's 421 did (whose
comparable robust reads were 420 and 417, i.e. that run's blend was *consistent* with the
estimators it used — the error was in which days to use at all).

`RHO0 = 0.5223` is now the most stable quantity in the set: 7-day 0.5208, 14-day 0.5236, 28-day
0.5213, level ratio 0.5234 — a spread of 0.3 %, against 0.5154–0.5565 last run. That is why the
level-ratio term is restored to an equal 0.50 weight and `RHO0_SD` cut 0.058 → 0.052.

**The national drift.** Eleven documented reads — the three ratio reads, the four weekly
log-linear fits and the four daily log-linear fits above:

```
+0.05569, +0.01854, -0.01263,                       (the three ratio reads)
+0.01675, +0.00248, -0.01245, -0.00638,             (weekly fits, 4/5/6/8 weeks)
-0.02540, +0.01480, +0.00357, -0.00129              (daily fits, last 14/17/21/28 increments)
                                          simple mean = +0.00488/week
R0_NATIONAL = 0.70 x (+0.00488) + 0.30 x (-0.020) = +0.003416 - 0.006 = -0.00258/week
```

The forward prior `R_PRIOR = −0.020/week` is a judgement and is named as one. It rests on three
dated things and is deliberately weak:

* **the response scale-up inside the window** — North Kivu's cumulative vaccinated rose
  **5 342 (23 Nov) → 6 800 (29 Nov)** with doses received at 7 500 and contacts vaccinated
  496 → **819**; Haut-Uele reached **5 474** (86 % coverage) and opened **six vaccination rings
  around cases** on 29 Nov; Ituri launched **mobile vaccination units** in Mandima, Rwampara,
  Komanda and Tchomia on 23 Nov and opened **21 of 26 rings** on 29 Nov; Tshopo passed 100 % of
  its plan at **15 964**; alert verification ran at **100 %** on both 28 and 29 Nov;
* **WHO's own three-week read** in external sitrep 27 — 1 369 confirmed cases in weeks 44–46
  against 1 468 in weeks 41–43, **−6.7 %**, i.e. −2.3 %/week — and the in-repo 28-on-28 read of
  **−1.26 %/week**;
* against which: Africa CDC's 15 November statement that the outbreak is "still not under
  control" with **>80 %** of new cases outside contact lists, and **CDC CFA's 2 November
  assessment that Scenario C is the most likely and that the apparent stabilisation "may reflect
  reporting lags or under-detection rather than real control"**.

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.00258/week = −0.000369/day` gives `Rt = (1 + r·θ)^k = (1 − 0.002084)^2.707 = **0.9944**`.
At the raw read of +0.00488/week the proxy is **1.0107**. The relaxation target
`R_INF_MU = −0.025/week` corresponds to **Rt ≈ 0.946**. The implied halving time at the current
rate is **268 weeks** — which is the correct way to say "the reported curve is flat".

### 2.3 Composition: Ituri versus the extension

Rebuilt from the **provincial cumulative series** parsed out of the Ituri and North Kivu entries
of `spread_summary.json` (sitreps N°187–N°199, reporting days 2026-11-17 … 2026-11-29), with
16–17 November taken from the per-day province splits in the national entry
(`diagnostics_2026-12-01.py` §6). Both Sunday weeks reconcile **exactly** to the national series:

| week ending | Ituri | North Kivu | Haut-Uele | Tshopo | extension | national | Ituri share |
|---|---|---|---|---|---|---|---|
| 2026-11-22 | 199 | 227 | 27 | 1 | 255 | 454 | 0.438 |
| **2026-11-29** | **185** | **255** | **30** | **10** | **295** | **480** | **0.385** |

(`199 + 227 + 27 + 1 = 454` and `185 + 255 + 30 + 10 = 480`, no rescaling needed.) For longer
context, the 2026-11-24 run's Friday-week table gave Ituri shares of 0.600, 0.492, 0.564, 0.518,
0.458, 0.458, 0.549, 0.444 over the eight weeks to 2026-11-20. **0.385 is the lowest value in
that whole record.**

```
COMP_READ_I = ln(185/199) = -0.07295/week     COMP_READ_E = ln(295/255) = +0.14571/week
LVL_I_RAW   = 0.5 x 185 + 0.5 x (199+185)/2 = 188.5
LVL_E_RAW   = 0.5 x 295 + 0.5 x (255+295)/2 = 285.0
scale       = 466.03 / 473.5 = 0.98424   ->   LVL_I = 185.53, LVL_E = 280.51
mbar        = (185.53 x (-0.07295) + 280.51 x (+0.14571)) / 466.03 = +0.05866
R_I_MU = R0_NATIONAL + 0.20 x (-0.07295 - 0.05866) = -0.00258 - 0.02632 = -0.02891
R_E_MU = R0_NATIONAL + 0.20 x (+0.14571 - 0.05866) = -0.00258 + 0.01741 = +0.01483
check: (185.53 x (-0.02891) + 280.51 x (+0.01483)) / 466.03 = -0.00258 == R0_NATIONAL  (exact,
        asserted in the script)
```

`COMP_SHRINK` is raised 0.15 → **0.20**. Last run cut it to 0.15 because the component read had
flipped sign three weeks running. It is raised now — but only a little — because for the first
time the read is **corroborated by something other than the case counts**:

* North Kivu carries the **worst contact follow-up in the country all week** (67.8 % on 25 Nov,
  73.9 % on 26, 71.7 % on 27, 73.7 % on 28, 71.5 % on 29, on a denominator of 16 000–19 100);
* its **suspect beds are near saturation** (83.2 %, 227 of 273, on 27 Nov) while its confirmed
  beds run at 52.9 %, and it held 699 patients at beds on 29 Nov against Ituri's 367;
* **Kibirizi (North Kivu) became the 69th affected health zone on 22 November** — the only new
  zone in weeks;
* a Beni workshop on **28 November recommended closing private health facilities that sequester
  suspected patients**, i.e. an identified, unaddressed transmission channel in the growing
  province;
* and North Kivu **transmitted no alert data at all on 28 November**, returning on 29 November
  with 1 666 alerts (a 47 % one-day jump in the national total).

Meanwhile Ituri's own contact denominator collapsed from **27 955 (25 Nov) to 16 746 (26 Nov)**
and back to 25 268 (28 Nov) and 16 447 (29 Nov), its burial completion ran 52.8–72 % and its
post-mortem swabbing fell to 5–17 bodies a day. So Ituri's fall is **not** cleanly a control
signal either; that is why only a fifth of the component spread survives, and why the surviving
tilt is ±1.7 %/week rather than ±6 %.

### 2.4 Surveillance, response and the harmonisation

**Positivity recovered and testing stayed wide.** From the daily national laboratory lines in
`context_summary.json` and sitreps N°190–199:

```
19 Nov   43 / 753 =  5.7 %        24 Nov   66 / 514 = 12.4 %
20 Nov   39 / 625 =  6.2 %        25 Nov   68 / 369 = 13.5 %
21 Nov   59 / 752 =  7.8 %        26 Nov   87 / 750 = 10.9 %
22 Nov   65 / 310 = 17.1 %        27 Nov   78 / 566 = 12.1 %
23 Nov   69 / 505 = 13.6 %        28 Nov   64 / 546 = 11.7 %
                                  29 Nov   48 / 419 = 11.4 %
week to 2026-11-29   7 reporting days   3 669 samples (524.1/day)   480 positive   13.08 %
```

The two lowest-positivity days in the record remain 19 and 20 November and they were followed by
seven days in the 10.9–17.1 % band. The provincial detail is the important part for §3.4: on
27 November North Kivu ran **14.3 % on 217 new samples, 44.7 % on 38 re-samples and 32.1 % on 78
samples taken from deaths**; on 29 November **13 % on new samples, 15 % on re-samples and 24 % on
samples taken from deaths**. INSP's own summary is that **samples taken from deaths test positive
about twice as often as samples from living suspects** — a direct statement that a large share of
chains is ascertained only at or after death.

**What improved in the window, all dated.** North Kivu's vaccination coverage (above) with the
contact share rising from 9.3 % to 12.0 % of those vaccinated; **six vaccination rings opened in
Haut-Uele** on 29 Nov and **21 of 26 rings opened in Ituri** on 29 Nov with 30 households, nine
health facilities and seven schools decontaminated; **100 % alert verification** on 28 and
29 Nov; **free-of-charge care launched in 14 Ituri health zones** on 27 Nov; North Kivu's
post-mortem swabbing recovered sharply (92 burials all swabbed on 26 Nov, **79 of 89 bodies
swabbed** on 27 Nov, against 5 of 72 on 18 Nov); two **new points of control** in Haut-Uele (Pont
Kibali, Pont Nzoro, 23 Nov) and a screening corridor at Aungba; the Bas-Uele treatment centre
reached **60 %** of completion; the 'Fleuve sans Ebola' briefings of Congo River transport
providers began in Tshopo on 26–27 Nov.

**What argues the other way, all dated.** **Contact follow-up fell on four consecutive days** to
**74.4 % on 28 November**, the lowest national figure of the second half of November, on a
denominator that swung from 46 424 (25 Nov) to 35 472 (26 Nov) to 37 674 (27 Nov) to 45 944
(28 Nov) to 38 832 (29 Nov) — so the published rates are not comparable day to day and the
29 November "recovery" to 77.8 % rests partly on Ituri shedding 8 800 contacts in a day. **Half
of investigated suspects stayed outside isolation** (50.2 % transferred on 24 Nov, **43.7 % on
28 Nov**, 52.3 % on 29 Nov). **North Kivu contributed no alert data on 28 November.** **South
Kivu is absent from the alert and contact tables altogether** and its point-of-entry completeness
is the country's lowest at **56 %**; **Sud-Ubangi transmitted no contact data on 27, 28 or
29 November**; **Tshopo's point-of-entry completeness fell from 100 % to 56 % on 29 November**.
**Haut-Uele ran three of its 13 laboratories** (23.1 %) on 21, 22 and 25 November, lost six
points of control to network failure on 22 November, and on **29 November neither swabbed nor
secured either of the two lifeless bodies intercepted at its crossings — a gap INSP itself flags
as a critical health-security gap**. **Bas-Uele** recorded repeated **unauthorised departures from
isolation without any laboratory result** (nine of 21 exits on 24 Nov) and still holds 44 suspects
in ordinary health establishments. **Ituri** had **65 of 231 samples still under analysis** on
27 November and the results of its **73 samples taken from deaths "remained to be specified"** on
26 November; its burial completion ran **52.8 % (24 Nov), 64.9 % (25 Nov), 69 % (26 Nov), 72 %
(27 Nov)** with 5–17 bodies swabbed on the last three of those days. **Security and access:** the
**Butuhe point of control is still non-functional** (23 Nov) — closed since 26 September; the
**Avakubi (Nia-Nia) and Iga Barriere (Nizi) points of control were closed by insecurity** on
24–28 November; a response vehicle was **stoned in Haut-Uele on 29 November**; families refused
or withdrew consent to post-mortem swabbing in Haut-Uele on 23, 25 and 29 November and in North
Kivu on 23, 27 and 29 November. **Standing backlog:** the Ituri health-zone table still carried
**493 confirmed deaths "to be allocated"** at its last appearance (20 November), unchanged since
16 October.

**Pharmaceutical effect within the window: assessed, and judged real but still modest.** Roughly
**35 000** people have now been vaccinated across Tshopo (15 964), North Kivu (6 800), Haut-Uele
(5 474), Ituri (≈4 700 recorded plus the new mobile units) and Bas-Uele (2 099), and the campaign
has visibly shifted from frontline providers toward **rings around cases** (Ituri 21 of 26 rings
on 29 Nov; Haut-Uele six rings on 29 Nov; North Kivu's contacts vaccinated 496 → 819 in six days).
That is a genuine change of kind, not only of scale. But contacts are still **12 %** of North
Kivu's vaccinated total, Ituri publishes no cumulative provincial figure at all, and the
generation interval is ~15 days, so very little of this can show up in **reported** counts before
the end of the window. The forecast therefore carries **no explicit pharmaceutical effect term**;
what vaccination does is enter (a) the `control` changepoint branch, kept at a large 0.40 weight,
and (b) the −0.020/week forward prior in `R0_NATIONAL`. Both are stated as judgements.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
that raised Ituri's cumulative deaths **3 436 → 3 750** (+314); Africa CDC carried it into its
1 November brief. N°170 reverted to 5 103, and **every sitrep through N°199 of 29 November stays
on the unharmonised base** (daily death increments 23–29 Nov: 35, 37, 39, 35, 47, 31, 26 — no
step). Both external trackers refuse it again this week: **UKHSA week 47** (updated 26 Nov) gives
11 762 / 5 775 at 20 November and **ECDC** (entry of 26 Nov) gives 12 021 / 5 904 at 24 November,
each **identical** to the in-repo series on those dates. Modelled as a **constant-hazard** event:
thirty reporting days of non-occurrence put the forward hazard near **0.017/week → P ≈ 0.07 over
four weeks**. The step size is drawn as `314 × U(0.75, 1.45)`, landing in block k with probability
[0.30, 0.27, 0.23, 0.20] and split across two blocks with probability 0.40. **No case step is
carried**: N°169's case total matched the series exactly, so the harmonisation touched deaths only.

### 2.5 Model (`all_forecast_2026-12-01.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric path
whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.090
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.048
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.78
R_INF ~ N(-0.025, 0.042)                                                    RW_SD = 0.036
changepoint with P_CP = 0.44 at a uniform time in the window, branch probabilities
   [control 0.40, extension escalation 0.38, Ituri rebound 0.22]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.025/wk (cases), ASC_D_SIG = 0.022/wk (deaths)
deaths:  lamD(t) = rho * lamC(t - LAG_D) * [lamC(0)/lamC(-LAG_D)] * exp(t*rho_drift + A_D - A_C)
         LAG_D = 5 days;  rho = RHO0 * exp(N(0, 0.052));  rho_drift ~ N(0.000, 0.012)
```

The bracketed factor renormalises **per path**, so `lamD(0) = rho·lamC(0)` exactly (asserted in
the script): the lag changes the forward dynamics, not the anchor.

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.058, SIG_D = 0.080
missing horizon Sunday  P_MISS = [0.04, 0.06, 0.08, 0.10]; the block loses U(0.7,1.0) days of
                        its own daily flow to the next block  (TWO holes in the last 60 days,
                        NONE in the last 26)
deferral              P_DEFER = 0.13, U(0.05, 0.22) of a block slips into the next; the anchor
                      block -- same length as block 0 -- carries the same draw IN to block 0
backlog dump          P_DUMP_C = 0.060 x U(0.04,0.16); P_DUMP_D = 0.032 x U(0.04,0.18)
Ituri harmonisation   deaths only, as 2.4, P_HARM = 0.07
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-12-01_full.csv` (16 rows)

Medians and 90 % intervals of the written rows (every block is 7 days this run):

| horizon | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|
| +1 2026-12-06 | **464** [379, 560] | **12 830** [12 745, 12 926] | **243** [191, 313] | **6 325** [6 273, 6 395] |
| +2 2026-12-13 | **462** [358, 591] | **13 294** [13 147, 13 469] | **243** [187, 326] | **6 570** [6 483, 6 712] |
| +3 2026-12-20 | **458** [323, 649] | **13 755** [13 504, 14 075] | **242** [174, 346] | **6 816** [6 680, 7 060] |
| +4 2026-12-27 | **453** [287, 722] | **14 211** [13 818, 14 760] | **240** [157, 376] | **7 063** [6 859, 7 390] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 66.58` cases/day at the anchor; integrating
the drift over days 1–7 with `r ≈ −0.00258` relaxing toward −0.025 gives
`7 × 66.58 × exp(−0.00258 × 4/7) = 466.0 × 0.99853 ≈ 465.3`, and the observation layer (the
deferral carry-in roughly offsetting the missing-Sunday loss) leaves the median at
**464.4 → 464**. Per day that is **66.3/day**, against 68.6/day realised over the last 7 days,
66.7/day over 14 and 65.5/day over 28. Deaths: `0.52232 × 464 = 242.4`, plus the lag and
harmonisation branches → **243**. Excluding harmonisation paths entirely the deaths medians would
be **242 / 242 / 240 / 238** with 90 % bands [191, 303], [186, 311], [174, 330], [157, 361].

Weekly-equivalent median flows across the four blocks: **464.4, 462.5, 458.4, 452.7** cases and
**243.3, 243.4, 241.9, 239.6** deaths — a median path drifting down about **0.8 %/week** between
the first and last block mid-points, close to `R0_NATIONAL` by construction (the small extra is
the AR(1) pulling toward `R_INF_MU = −0.025`).

**Scenario readouts against the written `+1` distribution** (what the forecast says about six
specific futures for the 7-day block 2026-11-30 … 2026-12-06):

| scenario | 7-day block | percentile of the `+1` distribution |
|---|---|---|
| the 7-on-7 read (+5.57 %/wk) continuing from 480 | 495.5 | **72.1st** |
| flat at the last observed week (480/wk) | 480.0 | 61.8th |
| flat at the two-week mean (467/wk) | 467.0 | 52.0nd |
| the central path (466.0/wk, −0.26 %/wk) | 465.3 | 50.7th |
| flat at the four-week mean (458.5/wk) | 458.5 | 45.3rd |
| flat at the last 3 days (63.33/day) | 443.3 | 33.9th |
| **last run's central level (421.1/wk) continuing** | 421.1 | **19.6th** |

So this run's central statement is **"flat at about 466 a week"**, and it puts about **38 %** on
the block coming in at or above a flat continuation of the last week and about **20 %** on last
run's level turning out to have been right after all. Both tails are deliberately generous: the
`+1` 90 % band spans 379–560, a log sd of **0.119** against the series' own week-on-week log sd
of **0.124**, and it covers nearly the entire range of realised weekly values over the last
eleven weeks (383 to 572).

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence at
`+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `12 366 + 379 = 12 745` and
`12 366 + 560 = 12 926`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 13 818 is **1 452** above the anchor, whereas
adding the four `new` lo90s (379 + 358 + 323 + 287) would give **1 347**, because no single path
sits at the 5th percentile of every block. Cumulative quantiles are ≥ anchor and non-decreasing
across horizons at every level.

**Interval width across horizons.** The 90 % width of `new` cases is **39.1 %, 50.4 %, 71.0 %,
96.1 %** of the median; for deaths **50.1 %, 57.4 %, 70.9 %, 91.4 %**. Three things widen them:
the drift random walk (`RW_SD = 0.036/week`) integrates to a log-level sd growing like `t^{3/2}`;
the ascertainment walk adds `0.025·√t`; and the changepoint mixture (P = 0.44) has had more time
to bite. What does **not** widen is the one-off block noise, which is constant across these four
equal blocks — which is why the `+1` interval is not as narrow as the pure process noise would
suggest. Deaths are wider than cases at `+1` and `+2` because they carry `RHO0_SD = 0.052` on the
level ratio, a separate ascertainment walk, a larger block noise and the harmonisation branch; by
`+3` the case band has overtaken them, because the changepoint acts on cases first and reaches
deaths only after the 5-day lag. Because every block is 7 days this run, the validator asserts
monotonicity on **both** the absolute widths and the widths as a share of the median.

**Backlog/testing/truncation artifacts handled explicitly:** the two multi-day reporting gaps of
the last 60 days motivate `P_MISS`; **North Kivu's missing alert day of 28 November and its
1 666-alert return on 29 November** are the directly observed block-transfer artefact that
motivates `P_DEFER`; the pending Ituri harmonisation is the one named backlog; and the recent
level is read in the light of §3.5 (see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-12-01_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 458 → 442 → 454 → **480**;
7-on-7 **+5.6 %**, 14-on-14 **+1.9 %/wk**, 28-on-28 **−1.3 %/wk**; fitted slopes +1.7 % (4 wk),
+0.2 % (5 wk), −1.2 % (6 wk), −0.6 % (8 wk) and −2.5 %, +1.5 %, +0.4 %, −0.1 % on the last
14/17/21/28 **daily** increments; eleven-read mean **+0.49 %/week**; model current rate
**−0.26 %/week**, Rt proxy **0.994**. The distinctive feature is that the *national* curve is flat
while its *components* are not: Ituri −7.3 %/week, the extension +14.6 %/week on the week.
*Deaths:* 228 → 239 → 239 → **250**; 7-on-7 **+4.5 %**, 14-on-14 **+2.3 %/wk**, 28-on-28
**−0.6 %/wk**; the mean of the same eleven reads applied to deaths is **+0.17 %/week**. The death
series is the noisier of the two (week-on-week log sd 0.1451 against 0.1241, residual sd about the
8-week fit 0.0764 against 0.0410).

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the horizon
— literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in §3.1
(and this run `block_len_k = 7`, so it is the block total itself). Nothing is classified on the
median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 466.0 (cases) or LEVEL_D = 243.9 (deaths)
C    = -0.00258 (cases)  /  -0.00258 (deaths; = R0_NATIONAL + RHO_DRIFT_MU, and RHO_DRIFT_MU = 0)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**: the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw, and the **one-off
reporting layer is included** (the spec defines the regimes on the reported series and says
reporting artifacts can change them, so block noise, the deferral, the missing-Sunday
carry-forward, the dump and the harmonisation step are all inside `new_k`).

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.31 | 0.69 | 0.01 | 0.35 | 0.33 |
| cases | +2 | 0.45 | 0.55 | 0.01 | 0.28 | 0.26 |
| cases | +3 | 0.45 | 0.55 | 0.01 | 0.29 | 0.25 |
| cases | +4 | 0.44 | 0.56 | 0.01 | 0.30 | 0.25 |
| deaths | +1 | 0.26 | 0.74 | 0.01 | 0.37 | 0.36 |
| deaths | +2 | 0.43 | 0.57 | 0.01 | 0.28 | 0.28 |
| deaths | +3 | 0.50 | 0.50 | 0.01 | 0.25 | 0.24 |
| deaths | +4 | 0.49 | 0.51 | 0.01 | 0.26 | 0.24 |

**Reading them.**

* **`plateau` collapses from 0.08–0.12 last run to 0.01, and that is arithmetic, not a change of
  view.** With `C = −0.00258`, the `continued_trend` set is `lg ∈ [−0.0476, +0.0424]` and the
  `plateau` set is `{|lg| ≤ 0.045}` **minus** that — i.e. the sliver `lg ∈ (0.0424, 0.0450]`, of
  **width 0.0026**. When the current regime is itself flat, "the curve goes flat" *is* the
  current regime, so the mass that last week sat in `plateau` (because `C` was −0.0297 and a flat
  curve was a genuine change) is this week inside `continued_trend`. The same thing happened in
  earlier flat-regime runs. It is printed explicitly by the model script.
* **`peak_decline` and `reacceleration` are near-symmetric** (0.35 / 0.33 at `+1` for cases,
  0.30 / 0.25 at `+4`) — the right signature of a central rate of −0.26 %/week with a band of
  ±4.5 %/week: a flat regime splits its residual risk nearly evenly, tilting slightly to the
  downside only because `R_INF` pulls the far horizons down.
* **The shape is non-monotone, rising then flattening**, which the spec allows. The reason is
  arithmetic: the band is a *rate* band of ±4.5 %/week, so at `+1` it allows the weekly flow only
  ±4.6 % around `REF·exp(C·1)` — for cases, **[444, 486]** — whereas at `+4` it allows ±19.7 %,
  **[385, 552]**. A single week's reported count lands in a ±4.6 % window far less often than a
  four-week average rate lands in a ±20 % window.
* **Deaths carry more `any_substantial_change` than cases at `+1`** (0.74 vs 0.69) purely because
  the deaths block is wider (90 % width 50.1 % of the median at `+1` against 39.1 % for cases), so
  more mass escapes a band of fixed width. Excluding the harmonisation paths, deaths `+1` reads
  `continued 0.260 / plateau 0.007 / peak 0.382 / reac 0.351`, so the harmonisation branch is
  worth only about 0.015 of the `+1` reacceleration.
* **`peak_decline` can be read straight off the written Numbers quantiles.** At `+1` the regime
  boundary is the weekly flow `466.0 × exp((−0.00258 − 0.045) × 1) = 444.4` cases; the written
  `+1` `new` row has `lo40 = 438` (30th percentile) and `lo30 = 445` (35th percentile), so the
  mass below 444.4 is about **0.346** — against a written `peak_decline` of **0.35**. The same
  check at `+2`, `+3`, `+4` gives boundaries of 423.7, 404.0, 385.3 and masses of 0.283, 0.286,
  0.298 against written 0.28, 0.29, 0.30. All four are printed by the model script.
* **The latent-only sensitivity is printed rather than hidden.** With the one-off reporting
  accidents removed, cases `continued_trend` would read 0.400 / 0.440 / 0.421 / 0.406 and deaths
  0.371 / 0.521 / 0.507 / 0.474. The difference at `+1` (+0.09 for cases, +0.11 for deaths) **is**
  the reporting-artifact contribution to `any_substantial_change` at the shortest horizon, where
  a single week's block noise matters most.

### 3.3 Spillover — `forecasts/all/spread/2026-12-01_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported **11 318** further confirmed cases and **no land neighbour has reported a single
confirmed BDBV case**. ECDC's 26 November entry mentions only the Nigeria/Switzerland medevac
besides DRC; WHO's external sitrep 27 country table lists only DRC, Kenya, Nigeria, Uganda and
France. Weighting each elapsed week by that week's DRC case flow relative to the anchor week gives
**23.58 anchor-week equivalents** of zero. Against a lognormal prior on the all-neighbour weekly
hazard (median 0.10, 90 % 0.02–0.40), the zero-count posterior mean is **λ_A = 0.0482/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
twelve weeks to 2026-11-29 — the Kenya index transiting Kampala on 2 October and the Nigeria index
flying out of Uganda on 3 October — give 0.167/week, trimmed to **0.130/week** because both
downstream chains are closed (Kenya's last patient discharged and its final 11 contacts released
on 11 November, 42-day countdown from 12 November; all 62 Nigerian contacts closed on
13 November, with seven further suspected cases from five Nigerian states all negative) and
Uganda's 1 November measures have now been in force four weeks. Multiplying by
`P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives
**λ_B = 0.0358/week**. Blending `λ_ANY = 0.65·λ_A + 0.35·λ_B = **0.0438/week**`, with the weight on
the zero record raised 0.64 → 0.65 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using the **2-week mean** weekly
confirmed cases from §2.3 plus an undetected floor of 3/week per province (Ituri 192.0, North Kivu
241.0, Haut-Uele 28.5, Tshopo 5.5, Bas-Uele 0, Ubangis 0, South Kivu 0). The corridor weights
`w_ip` are **static geography plus the mobility README** and are carried over unchanged from the
2026-11-24 run; what moves is the provincial flow vector and two multipliers. Shares are
`E_i^0.75` (flattened, because corridor volume is not linear in case flow). The resulting weekly
hazards and probabilities:

| neighbour | E_i | share | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|---|---|
| **Uganda** | 259.5 | 0.568 | 0.02490 | 0.373 | 0.025 → 0.048 → 0.071 → **0.093** | 0.021 |
| **South Sudan** | 64.8 | 0.201 | 0.00880 | 0.692 | 0.009 → 0.017 → 0.026 → **0.034** | 0.011 |
| **Rwanda** | 23.3 | 0.093 | 0.00408 | 0.189 | 0.004 → 0.008 → 0.012 → **0.016** | 0.002 |
| **Burundi** | 9.3 | 0.047 | 0.00205 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Central African Republic** | 7.8 | 0.041 | 0.00179 | 0.000 | 0.002 → 0.004 → 0.005 → **0.007** | 0.002 |
| **Tanzania** | 3.0 | 0.020 | 0.00088 | 0.000 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Republic of the Congo** | 1.9 | 0.014 | 0.00062 | 0.000 | 0.001 → 0.001 → 0.002 → **0.003** | 0.001 |
| **Zambia** | 1.3 | 0.011 | 0.00048 | 0.000 | 0.000 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Angola** | 0.5 | 0.005 | 0.00022 | 0.444 | 0.000 → 0.000 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | — | — | 0.043 → 0.083 → 0.121 → **0.156** | 0.040 |

**Continuity with last run.** `ANY_NEIGHBOUR` imported at `+4` is 0.156 over **28** days against
0.161 over **30** days last week. Implied weekly hazards: `−ln(1 − 0.161)/4.286 = 0.0409` then
`−ln(1 − 0.156)/4 = 0.0424`. The level is essentially unchanged; one further week of zero pulls
λ_A down, and the flat (rather than falling) DRC trajectory written into §3.1 pushes the integral
back up by about as much.

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **57 %** of all neighbour hazard, essentially unchanged in share but now with
  a **North Kivu-dominated** exposure (its Ituri share falls 0.441 → **0.373**). The seven
  DRC→Uganda crossings in the mobility README carry **4 357 passengers/day**, 54 % of them through
  Mutwanga/Mpondwe (1 047) and Kamango/Busunga (1 308) in Beni/Mutwanga — exactly the health zones
  now driving the national count (Beni 28, 21, 12, 15 cases on 26–29 Nov; Mutwanga and Oicha
  reporting daily). Uganda's 1 November measures keep the corridor multiplier at **0.80** and
  `q_local` at **0.36**. The multiplier is **not** cut despite four weeks of measures because
  (a) the **Butuhe point of control has been closed since 26 September** and was still listed as
  non-functional on 23 November, and (b) on **23 November a contact of a confirmed case was
  validated at the Foner Kasindi control point** — the main Uganda crossing — and referred to the
  Bulongo transit centre.
* **South Sudan** keeps the second rank and is revised **up** on the multiplier (0.90 → **0.92**)
  for a detection reason rather than an incidence one: on **29 November neither of the two
  lifeless bodies intercepted at Haut-Uele's points of control was swabbed or secured**, which
  INSP itself flags as a critical health-security gap; only three of the province's 13
  laboratories ran on 21, 22 and 25 November; its point-of-entry completeness was 57–81 % all
  week. Partly offset by two **new points of control** (Pont Kibali, Pont Nzoro, 23 Nov) and the
  Aungba screening corridor, which is why the step is +0.02. Its exposure is 69 % Ituri-driven and
  it shares the highest `q_local` (0.52) with CAR. The published 12-week ≈69 % figure from the
  June modelling study has now failed for 23 weeks and its **level** is not used; its **ranking**
  (South Sudan ≫ Rwanda ≫ Burundi) is, and the validator asserts it.
* **Rwanda** is revised **up** (share 0.087 → **0.093**, λ 0.00388 → 0.00408) purely through the
  compositional shift: 70 % of its exposure weight sits on North Kivu, which grew 12 %. Its
  multiplier stays at 0.75 for dense surveillance and it keeps the lowest `q_local` (0.24).
* **Central African Republic** is held at 1.00. Nord-Ubangi still had 21–35 samples under analysis
  on 21 and 26 November and nine still in transport on 27 November; Sud-Ubangi transmitted no
  contact data on 27–29 November and reports demotivated community relays and a providers' strike.
* **Burundi and Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29 but
  which is **absent from the national alert and contact tables entirely** and reports the
  country's lowest point-of-entry completeness (56 %) on 7 000–10 000 travellers a day; that is
  why South Kivu's undetected floor is restored to the **full** 3/week this run rather than the
  half floor used last run.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals. The
  'Fleuve sans Ebola' briefing of Congo River transport providers in Tshopo (26–27 Nov) is a
  mitigation on exactly that channel and is the reason the Republic of the Congo multiplier is not
  raised.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and
each is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it at or below the independent sum. Because the CSV carries three decimal places and
nine hazards of 2×10⁻⁴ … 2.5×10⁻² round to a sum that can move by up to 0.0045, the Fréchet bounds
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` are **re-imposed on the rounded values** before `ANY` is
written (the clip is then made monotone by a running maximum; both bounds are non-decreasing in k,
so the clip survives it). The written values satisfy the bounds at every horizon: `+1`
0.025 ≤ 0.043 ≤ 0.044; `+2` 0.048 ≤ 0.083 ≤ 0.085; `+3` 0.071 ≤ 0.121 ≤ 0.127; `+4`
**0.093 ≤ 0.156 ≤ 0.168**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally
acquired case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is
**0.000 at +1** (the 7-day block is shorter than the 11-day lag) and 0.006 / 0.022 / 0.040
thereafter; `local ≤ imported` holds by construction and is asserted, as is the all-zero `+1`
column. The conditional-on-importation record is not negligible — Uganda's May importation
produced 5 local cases and Kenya's October index produced 8 secondary cases (4 relatives and
4 hospital staff, all inside quarantine) — which is why `q_local` is 0.24–0.52 rather than near
zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the
mobility file does not cover and which are the likeliest route for an unobserved importation;
neighbour-side testing capacity and case definitions, so a neighbour's *detection* probability is
assumed rather than measured; whether Uganda's 1 November measures are being enforced at the
Beni-area crossings, and what traffic has used the closed Butuhe axis since 26 September; South
Sudan's and CAR's border-district surveillance, for which the repository carries no indicator at
all; and whether anything has changed in any neighbour since **2026-11-15**, which is the latest
report date on any non-DRC country entry in the repository. The level of `ANY` is therefore the
least evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-12-01_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-11-29** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.645, sigma 0.455)        90% CI ~ [0.46, 0.79]
CFR_obs  ~ 0.522 * lognormal(cv 0.030)
rho_C    = rho_D * CFR_true / CFR_obs * lognormal(sigma 0.10)   [the extra sigma carries the
           direct case-side signals that do not run through the CFR identity]
```

**The `CFR_obs` read (0.522, down from 0.527)** triangulates: published cumulative
`6 082/12 366 = 0.4918`; with the pending Ituri harmonisation `6 396/12 366 = 0.5172`; 28-day
`956/1 834 = 0.5213`; 14-day `489/934 = 0.5236`; last 7 days `250/480 = 0.5208`; and an upward
pull from the confirmed cases whose outcome is still pending: **2 863 of the 12 366 confirmed
cases have no recorded outcome** (12 366 − 6 082 deaths − 3 421 recoveries), and the series
separately reports **1 194** suspected cases in isolation at the anchor. The outcome-known ratio
`6 082/(6 082 + 3 421) = 0.6400` is an upper bound only, because recoveries are reported far later
than deaths. The three recent-window reads now agree to within 0.3 %, which is why `CFR_OBS` moves
down to the middle of them rather than up toward the last week.

**The signals behind `rho_D = 0.645`** (up from 0.640, with `sigma` 0.460 → 0.455). Two movements
toward better death ascertainment and three against:

* **The community share of confirmed deaths fell 0.656 → 0.628** (157 community against 93
  in-centre across all seven reporting days 23–29 November, published without scaling), i.e. a
  slightly smaller share of counted deaths is found only by post-mortem swab.
* **North Kivu's post-mortem swabbing recovered sharply**: 92 burials, all swabbed, on
  26 November; **79 of 89 bodies swabbed** on 27 November — against 5 bodies swabbed of 72 burials
  on 18 November, the observation that drove last week's cut.
* Against that: **Ituri's swabbing stayed poor** (51 of 73 bodies on 21 Nov, 42 on 23 Nov with 11
  failures, **9** on 25 Nov, 17 on 26 Nov, **5** on 27 Nov, burial completion 52.8–72 %, 18
  failures and 14 postponements on 27 Nov); **Haut-Uele recorded repeated family refusals of
  swabbing** (23, 25 and 29 November, including consent withdrawn after initial agreement) and
  **0 of 2 bodies intercepted at its points of control were swabbed or secured on 29 November**;
  and **North Kivu still lost bodies to community resistance** at Musienene, Mutwanga and
  Kalunguta (27 Nov) and at one burial on 29 Nov.

Net: **+0.005 only**. The sigma is barely narrowed because the provincial picture is now
*divergent* rather than uniformly bad, which is itself a source of uncertainty about the national
aggregate.

**Signals behind the case side** (carried through the extra σ rather than the CFR identity):
**43.7 % of investigated suspected cases transferred to isolation on 28 November** and 52.3 % on
29 November (50.2 % on 24 November, with none of Bas-Uele's 16 and 2 of Tshopo's 19); **contact
follow-up down to 74.4 % on 28 November** after four consecutive daily falls, on a denominator
swinging by ±23 % a day; **North Kivu's private facilities sequestering suspected patients**
(Beni workshop recommendation, 28 Nov); **unauthorised departures from isolation without any
laboratory result in Bas-Uele** (nine of 21 exits on 24 Nov, two of four on 25 Nov, three of 16 on
27 Nov); **South Kivu absent from the alert and contact tables** with 56 % point-of-entry
completeness; **Sud-Ubangi's contact indicators "not available"** on 27–29 November; the
**Butuhe point of control closed since 26 September** and **Avakubi and Iga Barriere closed by
insecurity**; the **493 Ituri deaths still "to be allocated"**; INSP's own observation that
**samples taken from deaths test positive about twice as often as samples from living suspects**;
Africa CDC's statement that **over 80 % of new cases arise outside known contact lists**; and the
external anchors — BlueDot's ≈0.5 reporting rate in June and Dalziel et al.'s 0.33–0.83 range for
West Africa.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.316 | 0.415 | **0.493** | 0.578 | 0.715 |
| cases | underreporting_rate | 0.285 | 0.422 | **0.507** | 0.585 | 0.684 |
| cases | underreporting_factor | 1.40 | 1.73 | **2.03** | 2.41 | 3.16 |
| deaths | reporting_rate | 0.462 | 0.572 | **0.645** | 0.712 | 0.793 |
| deaths | underreporting_rate | 0.207 | 0.288 | **0.355** | 0.428 | 0.538 |
| deaths | underreporting_factor | 1.26 | 1.40 | **1.55** | 1.75 | 2.16 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.715 = 0.285`), and `underreporting_factor` at `hi90` is
`1 / 0.316 = 3.16`. Medians map to medians (`1 − 0.493 = 0.507`, `1/0.493 = 2.03`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.522 × 0.493 / 0.645 = 0.3988`,
inside the prior (median 0.408) by construction — the same number §3.1 uses implicitly through
`RHO0`. Implied true cumulative totals: **≈25 100 cases and ≈9 430 deaths** to 2026-11-29, against
12 366 / 6 082 reported (last run ≈24 300 / ≈9 030 against 11 762 / 5 775).

**Why the case reporting rate rose (0.484 → 0.493).** The CFR identity does the work:
`rho_C = rho_D × CFR_true / CFR_obs`, and `rho_D` rose 0.640 → 0.645 (+0.8 %) while `CFR_obs` fell
0.527 → 0.522 (−0.9 %), so `rho_C` rises by about 1.8 % — `0.484 × 1.018 = 0.493`, which is what
the simulation returns. In words: the week's evidence is that **death ascertainment got slightly
better and the observed CFR slightly lower**, and under a fixed true CFR that lifts the case side
with it. The cumulative estimate should in any case move slowly: the nine days since the previous
anchor added 5.1 % to the denominator (604 on 11 762) and one further week adds about 4 %.

**Signals I could not assess:** no serosurvey, no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all), no capture–recapture between the alert and laboratory
systems, no published onset-date distribution, and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Ituri harmonisation remains the single
observation of the long tail and is treated as **late reporting**, not as never-reported — which
is why it is included in the `CFR_obs` read (the 0.5172 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-12-01_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-11-29` (**2026-11-23 … 2026-11-29**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   32.7 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (= 157 community deaths / 480 cases, 23-29 Nov, published
                                   without scaling and reconciling exactly to the series)
        67.3 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  62.8 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        37.2 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      10.5 % of cases, 12.0 % of deaths
scenario spread   delay x lognormal(sigma 0.34 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.25 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-11-29 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2 / Park et al. make about naive CDF
          differencing)
```

The administrative arm is **raised** (cases 0.095 → **0.105**, deaths 0.110 → **0.120**) and
`P_DRAG` 0.24 → **0.25**, for dated, specific reasons **inside the cohort week**: **Ituri had 65 of
its 231 samples still under analysis on 27 November** and the breakdown of the results of its **73
samples taken from deaths "remained to be specified"** on 26 November; **Bas-Uele still had 37
samples under analysis on 25 November** and publishes internally inconsistent laboratory lines;
**Nord-Ubangi had 21 samples under analysis on 26 November and nine still in transport on
27 November**; **Tshopo's dedicated Ebola sample-transport vehicle was withdrawn, significantly
disrupting the circuit on both 22 and 23 November**; **Haut-Uele ran three of its 13
laboratories**; **North Kivu transmitted no alert data at all on 28 November** and INSP notes the
day's laboratory total "covers only the laboratories that transmitted their data"; and INSP lists
**poor network coverage delaying the upward transmission of surveillance data** among the national
point-of-entry bottlenecks on **29 November**. Against that, alert verification ran at **100 %**
on 28–29 November and North Kivu's own swabbing recovered, which is why the arms are raised by one
point rather than several.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all 120 000
scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so the
identities hold only approximately for the medians — for cases
`0.458 + 0.178 + 0.047 + 0.012 + 0.006 = 0.701` against a median `unreported_this_week` of
**0.711**; for deaths `0.269 + 0.050 + 0.021 + 0.010 + 0.007 = 0.357` against **0.357**. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the
validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.711** | 0.458 | 0.178 | 0.047 | 0.012 | 0.244 | 0.065 | 0.019 | **0.006** |
| deaths | **0.357** | 0.269 | 0.050 | 0.021 | 0.010 | 0.088 | 0.038 | 0.017 | **0.007** |

Reading: of the cases with onset 23–29 November that will ever be confirmed, only about **29 %**
had been reported by 29 November; roughly **46 %** arrive in the week to 6 December and another
**18 %** in the week to 13 December, leaving **0.6 %** still to arrive after four weeks. For deaths
the cohort is far less truncated (**36 %** outstanding) because a death in a treatment centre is
reported almost immediately and even a community death waits only for its swab result.

**Why the two figures barely moved** (cases 0.714 → 0.711, deaths 0.354 → 0.357). The components
moved in **opposite** directions this week and nearly cancelled. On the case side the post-mortem
arm fell **0.346 → 0.327** (shortening the mixture: its mean delay is 10.5 d against 4.2 d) while
the administrative arm rose 0.095 → 0.105, so the blended mean case delay moves from 6.38 d to
**6.26 d** and from 7.11 d to **7.07 d** with the administrative arm. On the death side the
community arm fell **0.646 → 0.628** and the administrative arm rose 0.110 → 0.120, so the blended
mean death delay goes from 2.09 d to **2.04 d** and from 3.40 d to **3.48 d** with the
administrative arm. A back-of-envelope check agrees: the mean cohort member has ~3.5 days of
reporting time against a blended mean case delay of 7.07 d including the administrative arm, so
roughly 29 % reported is the right order.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision
history of the cumulative series, so the only direct observation of the long tail is the Ituri
harmonisation, which belongs to cohorts months earlier and informs the **shape** of the
administrative arm but cannot calibrate this cohort; and the sample-backlog counts (65 in Ituri,
37 in Bas-Uele, 21 in Nord-Ubangi) are province-day snapshots, not a cohort-level triangle. One
gap closed this week: the series now ends exactly at `current_week_ending`, so for the first time
in a month every cohort day's own first reports are visible.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity
is `new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths.
The regime probabilities are path weights; nothing is classified on the median. The consistency
check runs the other way too: the median case path moves from 66.58 cases/day at the anchor to
**66.3 / 66.1 / 65.5 / 64.7** per day across the four blocks (464/7, 462/7, 458/7, 453/7).
Measured between the first and last block mid-points that is `ln(452.7/464.4)/3 = −0.85 %/week`,
inside ±`TP_DELTA` of its own `C = −0.00258` (`|−0.0085 + 0.0026| = 0.0059`) — so the modal regime
must be `continued_trend`, and it is (0.31–0.45), which the validator asserts at `+2…+4`. The
`peak_decline` probability can be read straight off the written Numbers quantiles at every
horizon: boundaries 444.4 / 423.7 / 404.0 / 385.3 and masses 0.346 / 0.283 / 0.286 / 0.298 against
written 0.35 / 0.28 / 0.29 / 0.30. **All four are consistent.**

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.025/week` on
cases, `ASC_D_SIG = 0.022/week` on deaths — a 90 % band of roughly ±8 % on the four-week
ascertainment change). **The forecast assumes broadly stable ascertainment**: the median reporting
rates of 0.493 (cases) and 0.645 (deaths) are taken to apply at the anchor and at every horizon,
with no drift in the median. That is a judgement, and it is the main way these two deliverables
could be wrong together. This week the risk is **two-sided** rather than one-directional, which is
new: a continuing deterioration in contact follow-up (74.4 % on 28 Nov) and isolation transfer
(43.7 % on 28 Nov) would push reported counts below the medians *and* lower the true reporting
rate; but North Kivu's swabbing recovery and the 100 % alert verification of 28–29 November could
equally push ascertainment up, in which case the reported counts would come in **above** the
medians for a reason §3.1 would misread as incidence. The reported death-to-case relationship is
kept consistent with the **different** ascertainment of the two metrics: `RHO0 = 0.5223` is a
*reported* ratio, and `CFR_true = CFR_obs × rho_C / rho_D = 0.522 × 0.493 / 0.645 = 0.3988` — the
same true CFR §3.4 reports, because `rho_C` was derived from that identity. The written Numbers
medians imply reported death-to-case ratios of **0.524, 0.526, 0.528, 0.529** across +1…+4,
against 0.5208 over the last week, 0.5236 over 14 days, 0.5213 over 28 days and `RHO0 = 0.5223`;
the gentle **upward** tilt is the 5-day death lag working on a very slightly falling case curve,
which is the right sign. The validator asserts each of these four ratios lies in [0.46, 0.58],
that they do not fall across horizons (to a 0.005 rounding tolerance), and that `rho_C < rho_D`.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share that
never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true** cases and
deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.373 | 0.461 | 0.484 | **0.490** | 0.493 |
| deaths | 0.588 | 0.620 | 0.634 | **0.640** | 0.645 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must (the
validator asserts both the rise and the ceiling at every horizon). The `+4` shortfalls
(0.003–0.005) are the recoverable reports still outstanding after four weeks. The cases curve
starts far lower (0.373 at `+1`) than the deaths curve (0.588) — the correct signature of a cohort
in which, for about a third of cases, **the death is the detection event**. Plausibility: of every
100 true cases with onset in the week to 29 November, about **49** will ever be confirmed — **14**
of them were confirmed by 29 November (`0.493 × (1 − 0.711) = 0.143`), 37 by 6 December and 49 by
27 December; and of every 100 true deaths, 65 will ever be confirmed, **41** by 29 November
(`0.645 × (1 − 0.357) = 0.415`) and 59 by 6 December. Those are consistent with an outbreak in
which INSP itself reports that **samples taken from deaths test positive about twice as often as
samples from living suspects** (24–32 % against 13–22 % in North Kivu on 27–29 November).

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a flat epidemic
and a stable delay distribution, the backfill flowing *into* each forecast block from earlier
onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`466.0 / 0.493 = 946` true onsets/week, whose eventually-confirmed part is `946 × 0.493 = 466.0`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow — and the argument is
tighter this run than last, because the epidemic is flat (`|r| = 0.26 %/week`), so the correction
term `exp(r × mean delay)` is `exp(−0.0026 × 7.07/7) ≈ 0.26 %`, an order of magnitude smaller than
the 3 % carried last week and far inside `L0_SD = 0.090`. Four deviations from steady state are
modelled explicitly and only there: `P_DEFER = 0.13` (a block's reports slipping forward — a
transfer, leaving the cumulative coherent), `P_MISS` (the horizon Sunday having no sitrep, so the
block loses ~1 day to the next), `P_DUMP_C = 0.060` / `P_DUMP_D = 0.032` (a generic backlog, which
genuinely adds), and the **Ituri harmonisation** (`P_HARM = 0.07`), the one deviation that is
named, quantified and dated.

**Reading the recent dip in this light** — and this is the reconciliation that last run got wrong.
§3.5 says the cohort week's reports are 71 % outstanding, so the 480 printed for the week to
29 November is overwhelmingly composed of *earlier* onsets. The same was true of the 43 and 39 of
19–20 November: those were **not** a truncation artefact of those two days, because the cases
confirmed on them mostly had onsets a week earlier. What §3.5 said then, and says again now, is
that a *reporting* slowdown produces exactly that pattern with unchanged incidence underneath —
and that is what happened: North Kivu's positivity among new samples fell to 2.7 % on 19 November
and was back at 14.3–22 % by 27–28 November. The lesson taken into §3.1 is procedural: **a two- or
three-day fall in reported counts is evidence about reporting, not about incidence, unless
positivity falls with it and stays down.** The symmetric warning applies now: the week's 480 is
itself partly a *recovery* of reports deferred out of 19–20 November, which is one reason
`LEVEL_C` is set 3 % below the week rather than at it, and the residual uncertainty is carried in
the `+1` band (`lo90 = 379`, **21 % below** the last week; `hi90 = 560`, 17 % above it) and in the
near-symmetric `peak_decline` / `reacceleration` split of §3.2 (0.35 / 0.33 at `+1`).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily hazard
is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share (`S_i`),
raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly: on
`control` changepoint paths (40 % of changepoints) every neighbour's hazard falls together; on
`extension escalation` paths — now 38 % — Uganda's and Rwanda's hazards rise most, because both
sit mainly on North Kivu; on `Ituri rebound` paths **South Sudan (69 % Ituri)** and Angola rise
most. Concretely, the **flat** trajectory written into §3.1 is what keeps §3.3 at essentially the
same weekly hazard as last week (0.0424 against 0.0409) despite one further week of zero in all
nine neighbours: last run's falling trajectory multiplier was below 1 on most paths and shrank the
hazard integral; this run's is near 1. The same province-level read drives both deliverables:
**Ituri's fall to 185/week and North Kivu's rise to 255/week are why Uganda's exposure stays at
57 % of all neighbour hazard while its Ituri share drops 0.441 → 0.373, and why Rwanda is revised
up**; and **Haut-Uele's detection failure — the same failure that understates the national case
count in §3.1, raises the administrative arm in §3.5 and widens `rho_D` in §3.4 — is why South
Sudan's multiplier is revised up**, since 65 % of its exposure weight sits on a province that on
29 November swabbed neither of the two bodies intercepted at its crossings.

---

## 5. Self-check

`validate_2026-12-01.py`: **896 assertions, all pass** (structural + Step-4 reconciliation checks).

* **Headers** match the contract exactly, column for column, in all five files, and are
  **byte-identical** to their `2026-11-24_full.csv` predecessors: the validator compares both the
  parsed field list and the raw first line of each file.
* **Row counts**: numbers 16 (2 metrics × 2 types × 4 horizons), turning points 40
  (2 × 5 events × 4), spillover 80 (10 × 2 events × 4), underreporting 6 (3 × 2), late reporting 18
  (9 per metric). Key uniqueness asserted in each.
* **Interval ordering** `lo90 ≤ … ≤ median ≤ … ≤ hi90` at all 19 levels in numbers, underreporting
  and late reporting; non-negative integers in numbers; fractions in [0, 1] in late reporting;
  probabilities in [0, 1] with the required 2-dp / 3-dp formatting.
* **Numbers**: `+1` cumulative = anchor + `+1` new at every quantile; cumulative ≥ anchor;
  cumulative non-decreasing across horizons at every quantile; `new` 90 % width widens with the
  horizon both **absolutely** and **as a share of the median** for both metrics (39.1 → 50.4 →
  71.0 → 96.1 % cases, 50.1 → 57.4 → 70.9 → 91.4 % deaths); median weekly-equivalent flow does not
  rise across the four blocks for either metric.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to the written 2 dp, for all
  eight metric × horizon cells; probabilities derived from the Numbers paths; non-monotone across
  horizons, which the spec permits; `continued_trend` asserted to be the modal single regime at
  `+2…+4` for both metrics, matching the near-flat median path of §3.1; and `plateau ≤ 0.03`
  asserted at every cell, which is the arithmetic consequence of a flat current regime documented
  in §3.2.
* **Spillover**: non-decreasing in k; `local ≤ imported`; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all four horizons for both events **on the written 3-dp values**; `ANY` imported strictly
  increasing; `local_transmission` asserted to be exactly 0.000 at `+1` for every neighbour (7-day
  block < 11-day lag); Uganda asserted first on both events at `+4`; the published ranking
  South Sudan > Rwanda > Burundi asserted on imported at `+4`.
* **Underreporting**: `underreporting_rate` and `underreporting_factor` are exact monotone
  transforms of the written `reporting_rate` with bounds swapped; `rho_C < rho_D` asserted; the
  implied `CFR_true` of 0.3988 asserted inside the prior's 90 % band.
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and to
  within 0.01 on the medians; `still_unreported` non-increasing in k and ≤ `unreported_this_week`
  at all 19 quantile levels; `reporting_rate × (1 − still_+k)` asserted to rise in k, never to
  exceed the reporting rate, and to start above the cohort's own-week share; the case cohort
  asserted to be more right-truncated than the death cohort.
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is identical across numbers,
  turning points and spillover, and equals `{(+1, 7, 2026-12-06), (+2, 14, 2026-12-13),
  (+3, 21, 2026-12-20), (+4, 28, 2026-12-27)}`; `forecast_date = 2026-12-01` and
  `anchor_date = 2026-11-29` in all five; `horizon_week_ending` in the late-reporting file equals
  `horizon_date`; `current_week_ending = 2026-11-29` throughout.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv` inside
  the validator and confirmed to be the latest reporting date on or before the cutoff, with
  `national_cumulative_confirmed_cases = 12366` and `national_cumulative_confirmed_deaths = 6082`.
  Every current-outbreak figure in this file comes from an in-repo file and is printed by
  `diagnostics_2026-12-01.py`; every web input is cited with URL and date in §1.2 and is
  methodological, historical, qualitative response context or an external cross-check only.
