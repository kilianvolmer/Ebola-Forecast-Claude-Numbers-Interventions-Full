# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-11-24** (Tuesday) · information cutoff = the repository as it stands on
2026-11-24 · **`anchor_date` = 2026-11-20** · **anchor 11 762 confirmed cases / 5 775 confirmed
deaths** (3 240 recovered) · one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-11-24_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-11-24_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-11-24_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-11-24_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-11-24_full.csv` | 18 |

Code, all under `forecasts/all/scripts/` (the repo convention for the combined run):

* `diagnostics_2026-11-24.py` — evidence extraction from the in-repo files; **writes nothing**.
  Every in-repo number quoted below is printed by it.
* `all_forecast_2026-11-24.py` — the model (numpy seed `20261124`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**.
* `validate_2026-11-24.py` — the self-check; **1 706 assertions, all pass**, including the
  Step-4 reconciliation relationships.

Run with `/usr/local/bin/python3.13` (numpy; no scipy in this image, so the incomplete-gamma CDF
used in §3.5 is coded by series expansion / continued fraction inside the script).

> **Headline.** The anchor moves to **Friday 2026-11-20** (the series gained six days: 11-15 …
> 11-20), so `+1` is a **nine-day bridge**. The week is flat — **446 cases against 438**, and the
> matched six-reporting-day windows are *exactly* flat at **386 versus 386** — but a **within-week
> break** opened at the end of it: the daily series ran **56, 72, 109, 67, 43, 39** over
> 11-15…11-20, i.e. a 109-case batch on 17 November (INSP N°187, +51.4 % on the previous day,
> 71 of them North Kivu) and then the **two lowest days since early September**, on the
> **largest sample volumes in the record** (753 samples at **5.7 %** positive on 19 Nov, 625 at
> **6.2 %** on 20 Nov, against 11.24 % over the week to 14 Nov and 14.60 % the week before that).
> North Kivu's positivity among *new* samples from living suspects fell **16.0 % → 2.7 % → 4 %**.
> The model therefore sets the level at **421.1 cases/week** (last run 457.8) — which is also
> where the **median and the trimmed mean of the last seven daily increments** land (420 and 417
> per week) — and the current growth rate at **−2.97 %/week**, an Rt proxy of **0.937**, the first
> clearly negative rate this model has carried. Medians: **~531 new cases over the 9-day bridge to
> 29 November, then ~402 → 388 → 376 a week**, cumulative **13 089 cases / 6 493 deaths by
> 13 December** and **13 469 / 6 705 by 20 December**. Two structural changes follow: the level
> uncertainty is **raised hard** (`L0_SD` 0.062 → **0.100**) so that the `+1` band spans both the
> "break is real" and the "the 17 Nov batch emptied the pipeline" readings, calibrated to the
> empirical week-on-week log sd of 0.136; and deaths now follow an **explicitly lagged** case
> intensity (`LAG_D = 5` days), because the death curve has *not* turned (243 deaths in the week
> to 20 Nov against 230) and forcing it to fall in step with cases from the anchor would over-call
> it. The **+314 Ituri death harmonisation has still not re-entered the series** twenty-one
> reporting days after being published once and withdrawn, and UKHSA (week 46, added 19 Nov) and
> ECDC (updated 19 Nov) both reproduce the in-repo series exactly, so `P_HARM` is cut
> **0.15 → 0.09**.

---

## 0. What changed since the 2026-11-17 run, and the score

No forecast is mounted under `prior_forecasts/`; the history is scored directly out of
`forecasts/all/*/` by `diagnostics_2026-11-24.py` §5. Percentiles are read off the published
19-point quantile grid by linear interpolation.

### 0.1 Score of the resolved horizons

**(a) The 2026-11-10 run's `+1`, now FULLY observed** (anchor 2026-11-07, 8-day block
2026-11-08 … 2026-11-15). `C[11-15] − C[11-07] = 11 432 − 10 920 = 512` cases and
`D = 5 593 − 5 323 = 270` deaths.

| metric | `+1` median | 90 % | observed | **percentile** |
|---|---|---|---|---|
| new cases | **539** | 446 – 639 | 512 | **30.7th** |
| new deaths | **276** | 218 – 510 | 270 | **43.0th** |

(The 2026-11-17 run scored this horizon at 37.2 / 54.0 on a 7-of-8-day extrapolation; the
completed block puts it a little lower.)

**(b) The 2026-11-10 run's `+2`** (7-day block 2026-11-16 … 2026-11-22), 5 of 7 days observed:
330 cases and 182 deaths, 7-day estimates 462.0 and 254.8 against medians 467 and 243 →
**percentiles 46.9 and 59.1**.

**(c) The 2026-11-17 run's `+1`** (anchor 2026-11-14, 8-day block 2026-11-15 … 2026-11-22),
**6 of 8 days observed** (386 cases, 207 deaths). Two extrapolations are reported rather than one,
because the choice matters this week:

| metric | median | 90 % | flat 8-day extrapolation | percentile | last-3-day-rate extrapolation | percentile |
|---|---|---|---|---|---|---|
| cases | **520** | 433 – 614 | 514.7 | **45.6** | 485.3 | **24.1** |
| deaths | **273** | 217 – 376 | 276.0 | **53.8** | 271.7 | **48.7** |

Running score of the `+1` **case** percentile across nine runs: **95, 55, 73, 50, 52, 19, 37, 31,
~46/24** (the last is the 2026-11-17 run on the two extrapolations). The mean over all nine is
about 48 — close to uniform — but the mean of the **last four** is about **33**: the model has
been running a few per cent **high** for a month. That is the single biggest reason the level is
cut 457.8 → 421.1 this run rather than being left near the weekly 446.

Deaths `+1` percentiles: **80, 55, 65, >95, 55, 5, 54, 43, ~49–54** — still over-dispersed at both
ends, but with `P_HARM` cut again the discrete upper branch that caused the >95 and the 5 is now
worth only 9 % of paths.

### 0.2 Other calls that resolved

* **Turning points.** Scoring the 2026-11-17 run's `+1` on **its own** convention (weekly-equivalent
  reported block flow against *its* fixed level 457.79 / 236.92 and its fixed `C` of −0.00722 /
  −0.00522, band ±0.045): on the flat extrapolation **cases `lg = −0.0144` → continued_trend**
  (written 0.41, its modal regime) and **deaths `lg = +0.0168` → continued_trend** (written 0.30);
  on the last-3-day-rate extrapolation cases would resolve to **peak_decline** (`lg = −0.0657`,
  written 0.29) and deaths still to continued_trend (`lg = +0.0029`). Either way the written
  distribution covered the outcome with its first or second regime. The convention is **retained
  unchanged**.
* **Spillover.** Previous `ANY_NEIGHBOUR` imported by 2026-11-22 = 0.053; local = 0.000 at `+1`.
  **No confirmed BDBV case has been reported in any of DRC's nine land neighbours through
  2026-11-20.** The zero record now runs to **152 days / 21.7 weeks** since Uganda's last case
  (2026-06-21), over which DRC has reported a further **10 714** confirmed cases. Kenya was
  released from its last contact on 11 November and began its 42-day countdown on 12 November;
  all 62 Nigerian contacts closed on 13 November.
* **The Ituri mortality harmonisation did not land, again.** Daily death increments 15–20 November
  were 25, 37, 48, 37, 37, 23 — no step, twenty-one reporting days after N°169. Sitreps N°185–190
  all sit on the unharmonised base, as do UKHSA week 46 and ECDC's 19 November update (§1.2).
* **A component read that reversed for the THIRD time.** The 2026-11-17 run set `R_I_MU = +0.005`
  and `R_E_MU = −0.019`; Ituri then fell **−19.5 %** (240.5 → 198.0/week) and the extension rose
  **+22.8 %** (197.5 → 248.0). On matched six-reporting-day windows the direction reverses again
  (Ituri 204 → 170, **North Kivu 140 → 195**). The component signal is now treated as
  uninformative at a one-week horizon.

### 0.3 What I changed as a result

1. **The level blend gains a "recent days" term and a "last three days" term**, and is cut from
   457.8 to **421.1 cases/week**. Weights move from (fit4, fit5, mean4, last-2-wk) =
   0.33/0.27/0.14/0.26 to **(fit4, fit5, mean4, last-2-wk, recent, last-3-d) =
   0.18/0.15/0.07/0.17/0.27/0.16**. Two robust estimators of the same quantity agree with the
   result: the **median of the last seven daily increments is 60/day = 420/week** and the
   20 %-trimmed mean is 59.6/day = **417/week**.
2. **The drift turns clearly negative.** `R0_NATIONAL` −0.0072 → **−0.0297/week** (Rt proxy 0.984
   → **0.937**), set as the simple mean of **thirteen** documented reads (−0.03297, printed by
   `diagnostics_2026-11-24.py` as the "cases MODEL read set") shrunk 10 % toward zero. Last run's
   drift was within noise of zero; this one is not.
3. **Level uncertainty raised hard**: `L0_SD` 0.062 → **0.100**, so that the `+1` block's total
   log sd (≈0.13) matches the **empirical week-on-week log sd of the reported case series over the
   last 11 weeks, 0.136**. Last run's band was materially narrower than that benchmark; with the
   week (446/wk) and the last two days (287/wk) disagreeing by 35 %, it had to widen.
4. **Component drifts pinned to the national drift.** `COMP_SHRINK` 0.50 → **0.15**, and the
   construction is changed so the exposure-weighted mean of the two component drifts equals
   `R0_NATIONAL` **exactly**. `R_I_MU = −0.0371`, `R_E_MU = −0.0225`; the surviving tilt is
   ±0.7 %/week, i.e. immaterial, which is the honest conclusion after three sign flips.
   `R_SD` 0.042 → **0.050**.
5. **Deaths now follow an explicitly lagged case intensity**, `LAG_D = 5` days, renormalised so
   `lamD(0) = rho·lamC(0)` on every path. The death curve has not turned (243 in the week to
   20 Nov against 230), ~34.6 % of confirmed cases are detected *at* death (lag 0) and the rest die
   about a week after confirmation, so the blended lag is ≈ 0.654 × 7.5 ≈ 4.9 days; the empirical
   cross-correlation of the 7-day-smoothed log daily series peaks at lag 0 (+0.609) and decays to
   +0.11 at lag 10, which is why the lag is short rather than 7+. `RHO_DRIFT_MU` +0.002 → **0.000**
   (the lag now carries the effect the drift was standing in for).
6. **Block-transfer terms raised** for a directly observed transfer: `P_DEFER` 0.12 → **0.14**
   (range 0.05–0.24), `P_DUMP_C` 0.055 → **0.065**, `P_DUMP_D` 0.030 → **0.035**, `SIG_C`
   0.060 → **0.062**. The 109-case day of 17 November followed by 43 and 39 *is* the artefact
   these terms model.
7. **`P_HARM` 0.15 → 0.09** (§2.4), on six more reporting days of non-occurrence and two more
   external refusals.
8. **Changepoint branches re-balanced** to [control **0.46**, extension escalation **0.32**, Ituri
   rebound **0.22**] with `P_CP` 0.42 → **0.44**: Ervebo delivery scaled hard inside the cohort week
   (North Kivu 3 352 → 4 828 persons vaccinated in five days, doses received 3 600 → 5 500) and
   Ituri's fall is not a testing artefact (all 15 of its laboratories operational, no sample left
   in process on 20 Nov).
9. **Underreporting: `rho_D` cut 0.655 → 0.640.** Post-mortem swabbing fell away sharply at the end
   of the week (Ituri swabbed **85 bodies on 16 Nov but 11 on 18 Nov, 10 on 19 Nov and 8 on
   20 Nov**; North Kivu completed 72 burials from 84 death alerts on 18 Nov with 5 swabbed) while
   the community share of confirmed deaths **rose 0.596 → 0.646**. `CFR_OBS` 0.525 → 0.527.
10. **Late reporting lengthened**: the post-mortem arm of the case mixture rises **0.320 → 0.346**,
    the community arm of the death mixture **0.596 → 0.646**, the administrative arms
    0.085/0.100 → **0.095/0.110** and `P_DRAG` 0.22 → **0.24**, because Haut-Uele transmitted **no
    alert data at all** on 17, 19 and 20 November and the Bas-Uele and Nord-Ubangi laboratories are
    both constrained. Cases `unreported_this_week` 0.701 → **0.714**, deaths 0.332 → **0.354**.
11. **Spillover revised down again**, 0.175 → **0.161** at `ANY_NEIGHBOUR`/+4: `PRESENCE_RATE`
    0.175 → 0.140 and `W_ZERO_RECORD` 0.62 → 0.64. One neighbour up (**South Sudan** 0.88 →
    **0.90**, because Haut-Uele's detection is visibly failing), one down (**CAR** 1.05 → **1.00**,
    because Nord-Ubangi's own laboratory is now analysing and Sud-Ubangi has gone 48 days without
    a positive).

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case, death and cross-border figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-11-20**; the anchor and every weekly total, growth read, fit, CFR read and day-of-week read below |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the upstream INSP files |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°185–190** (reporting days 15–20 Nov): per-day province splits (Ituri 23/30/35/33/26/23, North Kivu 29/36/71/28/16/15, Haut-Uele 3/6/2/6/1/1, Tshopo 1/0/1/0/0/0), community-vs-treatment-centre death splits (18/7, 20/19, 34/14, 24/13, 22/15, 17/6), the 625-sample/39-positive (6.2 %) national laboratory line of 20 Nov, WHO external sitrep 27 (data as of 15 Nov) and the Kenya / Nigeria / Uganda / Switzerland / United Kingdom country records |
| `data/context-summaries/context_summary.json` | daily national laboratory volume and positivity (15, 16, 19, 20 Nov), provincial new-sample / post-mortem / re-sample positivity splits, contact-follow-up rates 15–20 Nov, burial and swab performance by province, point-of-entry transfer rates, the 493 unallocated Ituri deaths, the Butuhe closure, insecurity and resistance entries |
| `data/npi-summaries/npi_summary.json` | daily alert counts and verification rates (2 755 on 15 Nov, 4 232 on 16 Nov, 4 258 on 17 Nov, all 100 % verified; WHO week 46: 26 919 alerts, 3 846/day, +4.1 % on week 45, 99.9 % verified, 12.6 % validated as suspected cases), transfer counts (162 of 368 on 15 Nov, 245 of 444 on 17 Nov) |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: North Kivu **3 352 (14 Nov) → 3 637 (16 Nov) → 3 901 (17 Nov) → 4 370 (18 Nov) → 4 828 (19 Nov)** persons vaccinated, doses received 3 600 → **5 500**, 671 remaining on 19 Nov; Ituri Bunia 4 169 + Mongbwalu 549 (20 Nov); Haut-Uele **2 653 of 3 300** pre-registered frontline providers (17 Nov); Tshopo **14 823** (19 Nov); Bas-Uele 2 099; a **vaccine pre-stock-out alert in Ituri** on 17–18 Nov; BRAVO study daily figures; trial continuation statements |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed (15 imported / 5 local), 2 deaths, last new case **2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes for seven border health zones (Imperial MRC GIDA, 18 May 2026), used as a static corridor weight |
| `forecasts/all/*/2026-11-17_full.csv`, `forecasts/all/*/2026-11-10_full.csv`, `forecasts/all/reasoning/2026-11-17_all-forecast-full.md` | the two previous combined runs, scored in §0 |

**Note on the feed.** The repository's series ends at reporting day **2026-11-20** although the
cutoff is 2026-11-24; no 21–23 November sitrep is in any summary file. That is a **feed lag**, not
a hole in the INSP series, and it is why `days_from_anchor` is 9/16/23/30 rather than 8/15/22/29.
It also means the first third of the `+1` block has already been published by INSP and is simply
not visible here; nothing in the forecast assumes otherwise.

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Ebola (Bundibugyo virus) multi-country outbreak*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026 | page updated **2026-11-19**, fetched 2026-11-24 | **external check**: DRC **11 504 confirmed cases and 5 630 deaths as of 17 November, data up to 16 November** — **identical to the in-repo series at 2026-11-16** and still unharmonised. Besides DRC it lists only the Nigeria case of 20 October medically evacuated to Switzerland — **no land neighbour**. |
| UKHSA, *Outbreaks under monitoring, week 46 (week ending 15 November 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-46-week-ending-15-november-2026 | added **2026-11-19**, fetched 2026-11-24 | **external check**: DRC **11 376 confirmed cases / 5 568 confirmed deaths as of 14 November**, "an increase of 334 confirmed cases and 181 deaths" on week 45 — reproduced **exactly** by the in-repo series (`11 376 − 11 042 = 334`, `5 568 − 5 387 = 181`). Confirms the series and that the harmonised base is **not** being carried. Kenya 9 confirmed / 2 deaths, none since 19 Oct; Nigeria 1 case; Uganda over, 20 confirmed / 2 deaths. WHO risk: very high in DRC, **high for land-bordering countries**, low elsewhere. |
| UKHSA, *Outbreaks under monitoring in 2026* (collection index), https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026 | last updated **2026-11-19**, fetched 2026-11-24 | confirms week 46 is the latest UKHSA edition at this cutoff. |
| Al Jazeera, *Africa CDC says Ebola outbreak in DR Congo still not under control*, https://www.aljazeera.com/news/2026/11/15/africa-cdc-says-ebola-outbreak-in-dr-congo-still-not-under-control | **2026-11-15**, fetched 2026-11-24 | public response context, used **qualitatively only**: Africa CDC's Director-General states the outbreak is "still not under control" six months in, that **over 80 % of new cases arise outside known contact lists** and **over 65 % of deaths occur in the community**. The first is the main reason `NATIONAL_SHRINK` keeps 10 % of the drift back toward zero (§2.2); the last two corroborate §3.4 and §3.5 (the in-repo community share for 15–20 Nov is 0.646). No counts are taken from it. |
| Dalziel et al., *Unreported cases in the 2014–2016 Ebola epidemic: spatiotemporal variation*, PLoS NTD 2018, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5806896/ | 2018 | method and range for §3.4: reported-proportion estimates spanning **0.33–0.83**, with non-hospitalised deaths outside safe burial as the dominant missing channel. |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: ~1 345 true cases (95 % CI 735–2 255) against the confirmed count of that date, i.e. a reporting rate of roughly **0.5**. A plausibility check, not a fitted input. |
| van Zandvoort, Procter, Azam, Sherratt, Davies (CMMID/LSHTM), *Epidemiology and Risk Profile of Ebola Cases Outside Africa, 1976–May 2026*, https://cmmid.github.io/topics/ebola-bvd/reports/2026-06-08-exportation-risk/exportation_risk.pdf | 2026-06-08 | **method** for §3.3: crude per-case exportation risk and its time-varying Poisson-regression version; headline **0.81 exported cases per 1 000 reported, 0.17 per 1 000 excluding medical evacuations**, for cases *outside Africa* — used as the structural template for a crude hazard, not as a numerical neighbour prior. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the **22 weeks** since; the **ranking** is retained, the **level** is not (§3.3). |
| EpiNow2 documentation, *Understanding delay distributions* and *Model definition: estimate_truncation()*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html , https://epiforecasts.r-universe.dev/EpiNow2/doc/estimate_truncation.html | accessed 2026-11-10 (carried forward; not re-fetched at this cutoff) | method for §3.5: right truncation under-counts recent events; Gamma delay specification; and the warning that **naive CDF differencing is biased because it treats the primary event as occurring at a known exact time** — the reason §3.5 carries a half-day censoring offset. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | same point: real-time delay estimates are biased downward by right truncation, and double censoring matters. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d) — shape 2.707, scale 5.6529 d — used **only** to convert growth rates into the Rt proxies quoted here. |
| CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75, https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | 2026-06-11 | existence and framing of the published scenario work (explicitly "a planning tool"). Too stale to constrain a late-November forecast and **not used numerically**. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used.
The pharma and NPI summaries were read only for **population-level deployment and activity
counts**; the laboratory material used is **throughput and positivity only**.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-11-24
anchor_date         2026-11-20   (latest date on or before the cutoff on which the DRC series
                                  reports either metric; both are present.  A FRIDAY.)
anchor              11 762 confirmed cases, 5 775 confirmed deaths (3 240 recovered)
horizons +1..+4     2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20   (first four Sundays
                                  strictly after forecast_date)
days_from_anchor    9, 16, 23, 30                        <- +1 is a NINE-day bridge
block length        9, 7, 7, 7 days for the "new" counts
current_week_ending 2026-11-22   (latest Sunday on or before 2026-11-24)
horizon_week_ending 2026-11-29, 2026-12-06, 2026-12-13, 2026-12-20  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

The late-reporting cohort is therefore **2026-11-16 … 2026-11-22**; the series ends 2026-11-20, so
the cohort's last **two** days have had no reporting time at all in the visible record (one day
last run) — handled explicitly in §3.5.

**Data holes.** The 15–20 November week is **complete**: sitreps N°185–190 cover all six reporting
days and their parsed province splits sum **exactly** to the national daily increments
(23+29+3+1 = 56, 30+36+6 = 72, 35+71+2+1 = 109, 33+28+6 = 67, 26+16+1 = 43, 23+15+1 = 39), so no
rescaling is needed. The only hole in the 32 days to the anchor is **2026-11-02** (N°172 absent;
the 3 November report carries a two-day increment of 136 cases / 72 deaths). That is the empirical
basis for leaving `P_MISS` where it was (§2.5).

Kenya (9 confirmed, 2 deaths, countdown from 12 Nov), Nigeria (1 confirmed, countdown from
27 Oct), Switzerland (2 medical evacuations, patient discharged 11 Nov), France (1
travel-associated, ended), Germany (1 medical evacuation) and the United Kingdom (1 medical
evacuation, 5 Nov) share **no land border** with DRC, so under the spec none is in the neighbour
set. They matter as evidence (§3.3), not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending Friday, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-09-04 | 577 | 82.4 | 272 | 38.9 | 0.471 |
| 2026-09-11 | 591 | 84.4 | 303 | 43.3 | 0.513 |
| 2026-09-18 | 501 | 71.6 | 239 | 34.1 | 0.477 |
| 2026-09-25 | 375 | 53.6 | 176 | 25.1 | 0.469 |
| 2026-10-02 | 453 | 64.7 | 228 | 32.6 | 0.503 |
| 2026-10-09 | 472 | 67.4 | 235 | 33.6 | 0.498 |
| 2026-10-16 | 501 | 71.6 | 221 | 31.6 | 0.441 |
| 2026-10-23 | 461 | 65.9 | 267 | 38.1 | 0.579 |
| 2026-10-30 | 538 | 76.9 | 255 | 36.4 | 0.474 |
| 2026-11-06 | 464 | 66.3 | 244 | 34.9 | 0.526 |
| 2026-11-13 | 438 | 62.6 | 230 | 32.9 | 0.525 |
| **2026-11-20** | **446** | **63.7** | **243** | **34.7** | **0.545** |

Daily increments 15–20 November: **56, 72, 109, 67, 43, 39** cases and **25, 37, 48, 37, 37, 23**
deaths. Trailing windows of daily case flow:

```
last  2 days   82 cases  (41.0/day = 287.0/wk)
last  3 days  149        (49.7/day = 347.7/wk)      deaths  97  (32.3/day = 226.3/wk)
last  5 days  330        (66.0/day = 462.0/wk)      deaths 182  (36.4/day = 254.8/wk)
last  6 days  386        (64.3/day = 450.3/wk)      deaths 207  (34.5/day = 241.5/wk)
last  7 days  446        (63.7/day = 446.0/wk)      deaths 243  (34.7/day = 243.0/wk)
last 14 days  884        (63.1/day = 442.0/wk)      deaths 473  (33.8/day = 236.5/wk)
```

Sunday-calendar weeks (the UKHSA / ECDC / WHO calendar): 486 (10-18), 508 (10-25), 472 (11-01),
458 (11-08), **442 (11-15)** cases and 221, 285, 239, 228, **239** deaths; the partial week
16–20 November carries 330 cases and 182 deaths over 5 of 7 days. WHO's external sitrep 27 (data
as of 15 Nov, in `spread_summary.json`) independently gives **442 confirmed cases and 239
confirmed deaths for epidemiological week 46** — identical to the in-repo Sunday week — and reports
**1 369 confirmed cases in weeks 44–46 against 1 468 in weeks 41–43, −6.7 %** over three weeks.

Growth reads (`r` per week, natural log; `diagnostics_2026-11-24.py` §2):

```
anchor-aligned  7-on- 7  cases  438 ->  446  r = +0.01810   deaths  230 ->  243  r = +0.05498
               14-on-14  cases 1002 ->  884  r = -0.06265   deaths  499 ->  473  r = -0.02676
               28-on-28  cases 1887 -> 1886  r = -0.00013   deaths  951 ->  972  r = +0.00546
Sunday calendar 7-on- 7  cases  458 ->  442  r = -0.03556   deaths  228 ->  239  r = +0.04712
               14-on-14  cases  980 ->  900  r = -0.04258   deaths  524 ->  467  r = -0.05758
log-linear fit slopes  cases  4wk -0.06203  5wk -0.02718  6wk -0.02523  8wk -0.00665
                      deaths  4wk -0.02037  5wk -0.02916  6wk -0.00049  8wk +0.00702
fit endpoints          cases  4wk 428.2  5wk 443.4   4wk mean 471.5
                      deaths  4wk 235.5  5wk 233.5   4wk mean 243.0
daily log-linear fits  cases  14d -0.02979  17d -0.06531  21d -0.02782  28d -0.06185
                      deaths  14d +0.05674  17d +0.01489  21d +0.00807  28d -0.03936
   (fitted to the published reporting-day increments, each divided by its own block length;
    the 7- and 10-day fits are also printed by the diagnostics but are excluded from the model
    read set as numerically unstable: -0.47/wk and -0.27/wk)
```

Week-on-week log ratios over the last 11 weeks have sd **0.1359** (cases) and **0.1591** (deaths);
residual sd about the 8-week log-linear fit is **0.0613** and **0.0560**. Day-of-week effects are
weak (ratios 0.953–1.102 for cases since 1 September — Friday, the anchor's weekday, is the lowest
at 0.953, so the day-of-week effect explains only about 3 of the 24.7-case gap between the
39 reported on Friday 20 November and the week's 63.7/day mean).

**The anchor level.** The blend keeps the four weekly terms of the previous runs and adds two
recent-days terms, because the question this week is precisely whether the last days are a new
level:

```
RECENT_C = 421.2/wk   exponentially weighted (half-life 3 days) mean of the last 10 daily
                      increments, x7
LAST3_C  = 347.7/wk   the last three daily increments (67+43+39 = 149) x 7/3
LEVEL_C  = 0.18 x 428.2 + 0.15 x 443.4 + 0.07 x 471.5 + 0.17 x 442.0
         + 0.27 x 421.2 + 0.16 x 347.7 = 421.09 cases/week (60.16/day)
LEVEL_D  = 0.18 x 235.5 + 0.15 x 233.5 + 0.07 x 243.0 + 0.17 x 236.5
         + 0.27 x 235.2 + 0.16 x 226.3 = 234.34 deaths/week
RHO0     = 0.45 x (234.34 / 421.09) + 0.55 x (972 / 1886)
         = 0.45 x 0.55650 + 0.55 x 0.51538 = 0.53388 reported deaths per reported case
```

**Cross-check on `LEVEL_C`, and the reason it is where it is.** The seven daily increments to the
anchor are 60, 56, 72, 109, 67, 43, 39. Their **median is 60/day = 420/week** and their
20 %-trimmed mean (dropping 109 and 39) is 59.6/day = **417/week**. Both robust estimators, which
are immune to the single 109 batch *and* to the single lowest day, land within 1 % of the blend.
That is a much better argument for 421 than any particular weighting, and it is why the level is
not left at the raw weekly 446 (which the 109 inflates) nor pulled to the last two days (287,
which two days cannot establish).

`RHO0 = 0.5339` is up from 0.5209, and sits between the 14-day read (0.5351) and the single last
week (0.5448), above the 28-day read (0.5154). That is where a *lagged* metric should sit while
the curve it follows is falling; the level-ratio term is down-weighted 0.50 → 0.45 because
`LEVEL_D/LEVEL_C = 0.5565` is mechanically inflated by the case curve having turned first.

**The national drift.** Thirteen documented reads — the five ratio reads, the four weekly
log-linear fits and the four daily log-linear fits above (the 4-on-4 and 5-on-5 reads are excluded
because both windows are dominated by the 109 batch, and the 10-day daily fit is excluded as
numerically unstable at −0.269/wk):

```
+0.01810, -0.06265, -0.00013, -0.03556, -0.04258,     (the five ratio reads)
-0.06203, -0.02718, -0.02523, -0.00665,               (weekly fits, 4/5/6/8 weeks)
-0.02979, -0.06531, -0.02782, -0.06185                (daily fits, last 14/17/21/28 increments)
                                              simple mean = -0.03297/week
R0_NATIONAL = -0.03297 x 0.90 = -0.02967/week
```

The 10 % shrink toward zero is the standing correction for an epidemic that has repeatedly produced
apparent declines that reversed (the five weeks following a down week in the last 11 changed by
**−25.1 %, +20.8 %, +16.7 %, −5.6 %, +1.8 %**, mean +1.7 %), and for Africa CDC's statement of
15 November that the outbreak is "still not under control".

**Rt proxy.** With the Gamma(15.3 d, 9.3 d) generation interval (shape 2.707, scale 5.6529 d),
`r = −0.02967/week = −0.004239/day` gives `Rt = (1 + r·θ)^k = (1 − 0.023964)^2.707 = 0.9365`.
The relaxation target `R_INF_MU = −0.035/week` corresponds to **Rt ≈ 0.925**. The implied halving
time at the current rate is **23.4 weeks** — a real but slow decline, not a collapse.

### 2.3 Composition: Ituri versus the extension

Reconstructed from the INSP province splits in `spread_summary.json`, rescaled so each week sums
to the national series (`diagnostics_2026-11-24.py` §3; the weeks to 11-13 and 11-20 need
essentially no rescaling — all seven sitrep days published, parsed totals 437 and 446 against 438
and 446):

| week ending | Ituri | extension | national | Ituri share | sitrep days |
|---|---|---|---|---|---|
| 2026-10-02 | 272.0 | 181.0 | 453 | 0.600 | 7 |
| 2026-10-09 | 232.2 | 239.8 | 472 | 0.492 | 6 |
| 2026-10-16 | 282.4 | 218.6 | 501 | 0.564 | 7 |
| 2026-10-23 | 238.8 | 222.2 | 461 | 0.518 | 7 |
| 2026-10-30 | 246.4 | 291.6 | 538 | 0.458 | 7 |
| 2026-11-06 | 212.4 | 251.6 | 464 | 0.458 | 6 |
| 2026-11-13 | 240.5 | 197.5 | 438 | 0.549 | 7 |
| **2026-11-20** | **198.0** | **248.0** | **446** | **0.444** | **7** |

On **matched six-reporting-day windows** the direction reverses relative to the weekly read again:

```
2026-11-09..11-14 (parsed, unscaled)  Ituri 204  North Kivu 140  Haut-Uele 32  Tshopo 9  total 386
2026-11-15..11-20 (parsed, unscaled)  Ituri 170  North Kivu 195  Haut-Uele 19  Tshopo 2  total 386
```

```
Ituri      reads  7on7 -0.1947  2wk -0.0351  4wk -0.0469  fit4 -0.0531  fit5 -0.0399  fit8 -0.0342
           mean of the six = -0.06731
Extension  reads  7on7 +0.2279  2wk -0.0072  4wk +0.0275  fit4 -0.0728  fit5 -0.0170  fit8 +0.0229
           mean of the six = +0.03022
LVL_I = 206.38, LVL_E = 214.71 (the same six-term blend, rescaled to LEVEL_C)
mbar  = (206.38 x (-0.06731) + 214.71 x (+0.03022)) / 421.09 = -0.01757
R_I_MU = R0_NATIONAL + 0.15 x (-0.06731 + 0.01757) = -0.02967 - 0.00746 = -0.03713
R_E_MU = R0_NATIONAL + 0.15 x (+0.03022 + 0.01757) = -0.02967 + 0.00717 = -0.02250
check: (206.38 x (-0.03713) + 214.71 x (-0.02250)) / 421.09 = -0.02967 == R0_NATIONAL  (exact)
```

**Why the construction changed.** Previous runs shrank each component read toward *zero*, which
left the national drift as a by-product of two noisy component reads. This run the national drift
is estimated **first** (from the thirteen national reads) and the components are pinned to it, with
only 15 % of the component spread surviving. The surviving tilt is ±0.7 %/week. That is the honest
statement after three consecutive weeks in which the unshrunk component read was wrong in sign a
week later, and it also means the component split can no longer move the national median — it only
shapes which neighbours' spillover hazards move together (§3.3).

### 2.4 Surveillance, response and the harmonisation

**The testing frame widened again and positivity fell sharply at the end of the week.** From the
daily national laboratory lines in `context_summary.json` and sitrep N°190:

```
week to 2026-10-31   7 reporting days   3 114 samples (444.9/day)   500 positive   16.06 %
week to 2026-11-07   4 reporting days   1 815 samples (453.8/day)   265 positive   14.60 %
week to 2026-11-14   5 reporting days   2 971 samples (594.2/day)   334 positive   11.24 %
week to 2026-11-20   4 reporting days   2 301 samples (575.2/day)   210 positive    9.13 %
  of which   15 Nov   56 / 435 = 12.9 %      19 Nov   43 / 753 =  5.7 %
             16 Nov   72 / 488 = 14.8 %      20 Nov   39 / 625 =  6.2 %
```

The two lowest-positivity days in the parsed record are the two most recent, and they are also the
**two largest sample days** (753 and 625). The provincial detail is sharper still: North Kivu's
positivity among **new samples from living suspects** ran **16.0 % (15 Nov) → 2.7 % (3 of 113,
19 Nov) → 4 % (of 128, 20 Nov)**, while its **post-mortem** positivity stayed at **30 %** (43
samples, 20 Nov) and its re-sample positivity at **35 %**. Ituri on 19 November was 13.6 % at
Bunia and 26.7 % at Mandima. **Two caveats, stated rather than assumed away.** First, the national
denominator explicitly includes re-samples and follow-up tests of known patients — on 19 November
130 of North Kivu's samples were follow-ups at **0 %** positive — so part of the positivity fall is
a denominator effect; excluding those 130 the national read is 43/623 = 6.9 %, still the lowest of
the record. Second, the national positivity figure equals the day's confirmed-case count divided
by the samples analysed, so it is not fully independent of the case series; what it does establish
is that the fall in cases is **not** a fall in testing.

**What improved in the window, all dated:**

* **Vaccination scaled hard.** North Kivu: **3 352** persons vaccinated on 14 Nov → **3 637**
  (16 Nov) → **3 901** (17 Nov) → **4 370** (18 Nov) → **4 828** (19 Nov), with doses received
  raised **3 600 → 5 500** and 671 in stock on 19 Nov, delivered by four mobile teams prioritising
  frontline providers and contacts (18 Nov: 370 providers and 99 contacts in one day). Haut-Uele
  has vaccinated **2 653 of 3 300** pre-registered frontline providers (80.4 %, 17 Nov); Tshopo
  reports **14 823** persons vaccinated cumulatively (19 Nov); Ituri reports Bunia 4 169 and
  Mongbwalu 549 (20 Nov); Bas-Uele 2 099.
* **Alert verification ran at 100 %** on 15, 16 and 17 November (2 755, 4 232 and 4 258 alerts
  notified in the six provinces transmitting data); WHO's week 46 figures are 26 919 alerts,
  3 846/day, **+4.1 %** on week 45, **99.9 %** verified and 12.6 % validated as suspected cases.
* **Contact follow-up** ran 85.1, 81.6, 82.6, 79.2, 85.3, 81.2 % on 15–20 November — the same band
  as the previous week, on a denominator moving between 29 891 and 35 643 and between five and six
  provinces, so the levels are not comparable day to day. WHO's week-46 average is 82.9 % against
  79.9 % in week 45, on 34 521 contacts a day against 36 005 (−4.1 %).
* **Ituri's laboratory network was fully operational** on 20 November: all 15 laboratories
  functioning, 320 samples tested, **none left in process**.
* **Sud-Ubangi has completed 48 days without a new positive case** (20 Nov), and Nord-Ubangi's own
  laboratory has begun analysing locally (15 Nov; 17 samples on 20 Nov).

**What argues the other way, all dated:**

* **Haut-Uele transmitted no alert data at all on 17, 19 and 20 November**, its alert indicators
  carried as zero in the national table; only **three of its 13 laboratories are functional
  (23.1 %)** and only 10 of its 14 points of control reported (71 % completeness). Africa CDC
  judged its two confirmed cases of 17 November "probably incomplete". Its reported case count
  fell 6, 6 → 1, 1 over exactly those days.
* **Half of investigated suspects stayed outside isolation.** On 20 November 292 of 573
  investigated suspected cases (51.0 %) were transferred to a transit or treatment centre — 130 of
  Ituri's 222, 159 of North Kivu's 307, **none** of Bas-Uele's 28, 1 of Nord-Ubangi's 4 and 2 of
  Tshopo's 9.
* **Post-mortem swabbing fell away.** Ituri completed 71 of 88 burial alerts on 15 Nov and swabbed
  64 of 85 bodies (21 failures, 24.7 %), then 92 of 122 alerts and **85 of 107 bodies** on 16 Nov —
  but only **11 bodies** on 18 Nov, **10** on 19 Nov (49 burials from 74 alerts) and **8** on
  20 Nov (59 of 87 alerts, 56 of 78 planned burials, 22 failures, 23 %). North Kivu completed 72
  burials from 84 death alerts on 18 Nov with **5 bodies swabbed** and 22 alerts carried over.
* **Cases keep arising outside the contact lists.** Only **10 of Ituri's 30** new confirmed cases
  of 16 November were known contacts; Africa CDC's Director-General put the national figure at
  **over 80 %** outside known contact lists on 15 November.
* **Security and access.** A positive body was **snatched from the safe-burial team at Musienene**
  (North Kivu) on 18 November; the **Butuhe point of control has been closed since 26 September**,
  so that axis has passed without health control for almost two months; a safety incident occurred
  at a Tshopo treatment centre on 19 November; community structures (Wazalendo) were again relied
  on at Malende to obtain acceptance.
* **Laboratory constraints in the periphery.** The **Buta laboratory (Bas-Uele) is overheating**,
  declared **7 of 19** samples non-conforming on 20 November, had 26 awaiting processing on
  19 November and still has **no functional treatment centre** in the province (48 suspects held in
  ordinary establishments, 19 Nov); **Nord-Ubangi states an absolute necessity** to deploy a second
  testing platform; Tshopo reported a pre-stock-out of cryotubes on 19 November.
* **Supply.** A **vaccine pre-stock-out alert in Ituri** on 17 and 18 November, alongside a 7-day
  stock-out of biohazard bags and chlorine in Bunia and ceftriaxone stock-outs at two treatment
  centres (4 of 6 reporting centres in confirmed stock-out of inputs).
* **A standing mortality backlog.** The Ituri health-zone table of **20 November** still carries
  **493 confirmed deaths "to be allocated"** — the same figure as on 16 October and 12 November.

**Pharmaceutical effect within the window: assessed, and judged real but still modest.** The
campaign has moved from a few thousand frontline providers to roughly **29 000** people vaccinated
across Tshopo (14 823), North Kivu (4 828), Ituri (~4 718), Haut-Uele (2 653) and Bas-Uele (2 099),
and North Kivu's daily rate rose from ~0 to 285–469 a day with doses received up 53 %. Contacts are
now a visible minority of the North Kivu numerator (343 of 4 370 on 18 Nov against 117 of 3 352 on
14 Nov), so ring-type protection is no longer negligible — but it is still **under 8 %** of those
vaccinated, Ituri reported a vaccine pre-stock-out on 17–18 November, and 75 confirmed cases in
Tshopo have received candidate therapeutics against 11 762 nationally. The forecast therefore
carries **no explicit pharmaceutical effect term**; what vaccination does is folded into the
`control` changepoint branch, whose weight is raised 0.42 → **0.46** for precisely this reason plus
the 100 % alert verification.

**The Ituri mortality harmonisation.** INSP sitrep N°169 (reporting day 30 October) published a
national cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
that raised Ituri's cumulative deaths **3 436 → 3 750** (+314) across 97 % of its health zones;
Africa CDC carried it into its 1 November brief. N°170 reverted to 5 103. **Twenty-one reporting
days and twenty sitreps later the series is still on the unharmonised base** (daily death
increments 15–20 Nov: 25, 37, 48, 37, 37, 23 — no step), and both external trackers decline to
carry it (UKHSA 5 568 at 14 Nov, ECDC 5 630 at 16 Nov, each **identical** to the in-repo series).
Modelled as a **constant-hazard** event: the previous run's 0.15-over-four-weeks is ≈0.04/week; six
more days of non-occurrence plus two more external refusals puts the forward hazard near
**0.022/week → P ≈ 0.09 over four weeks**. The step size is drawn as `314 × U(0.75, 1.45)`, landing
in block k with probability [0.30, 0.27, 0.23, 0.20] and split across two blocks with probability
0.40. **No case step is carried**: N°169's case total matched the series exactly, so the
harmonisation touched deaths only.

### 2.5 Model (`all_forecast_2026-11-24.py` §3)

Two components (Ituri, extension) of a daily latent **reported** intensity, each a geometric path
whose weekly drift is an AR(1) relaxing toward `R_INF` with weekly innovations:

```
I(0) = LVL_I/7 * exp(N(0, L0_SD)),  E(0) = LVL_E/7 * exp(N(0, L0_SD))       L0_SD = 0.100
r_I ~ clip(R_I_MU + N(0, R_SD)), r_E ~ clip(R_E_MU + N(0, R_SD))            R_SD  = 0.050
r(t+dt) = R_INF + (r(t) - R_INF) * R_PHI^dt + N(0, RW_SD) * sqrt(dt)        R_PHI = 0.76
R_INF ~ N(-0.035, 0.042)                                                    RW_SD = 0.038
changepoint with P_CP = 0.44 at a uniform time in the window, branch probabilities
   [control 0.46, extension escalation 0.32, Ituri rebound 0.22]
   adding (dI, dE) = (-0.055, -0.055) / (+0.010, +0.075) / (+0.080, +0.010)
persistent ascertainment random walks  ASC_SIG = 0.025/wk (cases), ASC_D_SIG = 0.022/wk (deaths)
deaths:  lamD(t) = rho * lamC(t - LAG_D) * [lamC(0)/lamC(-LAG_D)] * exp(t*rho_drift + A_D - A_C)
         LAG_D = 5 days;  rho = RHO0 * exp(N(0, 0.058));  rho_drift ~ N(0.000, 0.013)
```

The bracketed factor renormalises **per path**, so `lamD(0) = rho·lamC(0)` exactly (asserted in the
script): the lag changes the forward dynamics, not the anchor. With a *constant* growth rate the lag
cancels; what it does is make deaths respond to a **changepoint** or to the AR(1) relaxation five
days after cases do, which is the behaviour the data demand this week (the case curve has turned,
the death curve has not).

Block observation layer (all applied to the block totals, in this order):

```
one-off block noise   lognormal, sd = SIG * sqrt(7 / block_len)     SIG_C = 0.062, SIG_D = 0.085
missing horizon Sunday  P_MISS = [0.04, 0.06, 0.08, 0.10]; the block loses U(0.7,1.0) days of
                        its own daily flow to the next block  (ONE hole in the 32 days to the
                        anchor, 2026-11-02)
deferral              P_DEFER = 0.14, U(0.05, 0.24) of a block slips into the next; the anchor
                      block -- which is NINE days long, matching block 0 -- carries the same draw
                      IN to block 0, so the 9-day bridge is not biased down
backlog dump          P_DUMP_C = 0.065 x U(0.04,0.16); P_DUMP_D = 0.035 x U(0.04,0.18)
Ituri harmonisation   deaths only, as 2.4, P_HARM = 0.09
```

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-11-24_full.csv` (16 rows)

Medians and 90 % intervals of the written rows:

| horizon | block | cases new | cases cumulative | deaths new | deaths cumulative |
|---|---|---|---|---|---|
| +1 2026-11-29 | 9 d | **531** [427, 651] | **12 293** [12 189, 12 413] | **285** [221, 377] | **6 060** [5 996, 6 152] |
| +2 2026-12-06 | 7 d | **402** [301, 541] | **12 698** [12 538, 12 898] | **216** [160, 313] | **6 279** [6 182, 6 468] |
| +3 2026-12-13 | 7 d | **388** [266, 581] | **13 089** [12 834, 13 436] | **209** [145, 321] | **6 493** [6 349, 6 777] |
| +4 2026-12-20 | 7 d | **376** [235, 641] | **13 469** [13 094, 14 040] | **203** [129, 344] | **6 705** [6 497, 7 061] |

**Arithmetic behind the `+1` median.** `LEVEL_C/7 = 60.156` cases/day at the anchor; integrating the
drift over days 1–9 with `r ≈ −0.0297` relaxing toward −0.035 gives
`9 × 60.156 × exp(−0.02967 × 5/7) = 541.4 × 0.97903 ≈ 530.0`, and the observation layer (the
deferral carry-in roughly offsetting the missing-Sunday loss) leaves the median at
**531.2 → 531**. Per day that is **59.0/day**, against 63.7/day realised over the last 7 days,
63.1/day over 14 and 67.4/day over 28. Deaths: `0.53388 × 531 = 283.5`, plus the lag and
harmonisation branches → **285**. Excluding harmonisation paths entirely the deaths medians would
be **283 / 214 / 207 / 201** with 90 % bands [221, 358], [159, 287], [145, 298], [129, 323].

Weekly-equivalent median flows across the four blocks: **413.2, 402.0, 388.1, 376.4** cases and
**221.5, 216.0, 209.2, 203.0** deaths — a median path drifting down about **3.1 %/week**, matching
`R0_NATIONAL` by construction.

**Scenario readouts against the written `+1` distribution** (what the forecast says about six
specific futures for the 9-day block 2026-11-21 … 2026-11-29):

| scenario | 9-day block | percentile of the `+1` distribution |
|---|---|---|
| flat at the last 6 reporting days (64.33/day) | 579.0 | **76.5th** |
| flat at the last observed week (446/wk = 63.7/day) | 573.4 | **74.0th** |
| the 4-week fitted slope (−6.2 %/wk) continuing from 446 | 548.6 | 60.7th |
| the central path (421.1/wk, −2.97 %/wk) | 530.0 | 49.2nd |
| flat at the last 3 days (49.67/day) | 447.0 | **9.1st** |
| flat at the last 2 days (41.0/day) | 369.0 | 4.3rd |

So this run's central statement is **"the break is partly real: about 7 % below a flat week, not
35 % below it"**, and it puts about **25 %** on the block coming in at or above a flat continuation
of the last week and about **9 %** on the last three days' rate persisting. Both tails are
deliberately generous: the `+1` 90 % band spans 427–651, a total log width of 0.42, i.e. a log sd
of about **0.128** against the series' own week-on-week log sd of **0.136**.

**Joint construction.** `new` and `cumulative` come from the *same* paths:
`cumulative_k = anchor + Σ_{j≤k} new_j` on every path, then quantiles are taken per row. Hence at
`+1` each cumulative quantile is exactly `anchor + new` quantile (asserted in the script and
re-asserted in the validator at all 19 levels: e.g. cases `11 762 + 427 = 12 189` and
`11 762 + 651 = 12 413`), while at `+2…+4` the cumulative quantiles are **not** the sum of the
`new` quantiles — the `+4` cumulative `lo90` of 13 094 is **1 332** above the anchor, whereas adding
the four `new` lo90s (427 + 301 + 266 + 235) would give **1 229**, because no single path sits at
the 5th percentile of every block. Cumulative quantiles are ≥ anchor and non-decreasing across horizons at every level.

**Interval width across horizons.** The 90 % width of `new` cases is **42.2 %, 59.8 %, 81.1 %,
107.8 %** of the median; for deaths **54.5 %, 70.7 %, 83.9 %, 105.9 %**. Three things widen them:
the drift random walk (`RW_SD = 0.038/week`) integrates to a log-level sd growing like `t^{3/2}`;
the ascertainment walk adds `0.025·√t`; and the changepoint mixture (P = 0.44) has had more time to
bite. What does **not** widen is the one-off block noise, which is largest at `+1` relative to the
block (`0.062·√(7/9)`) and constant thereafter — which is why the `+1` interval is not as narrow as
the pure process noise would suggest. Deaths are wider than cases at `+1` and `+2` because they
carry `RHO0_SD = 0.058` on the level ratio, a separate ascertainment walk, a larger block noise and
the harmonisation branch; by `+4` the case band has overtaken them, because the changepoint acts on
cases first and reaches deaths only after the 5-day lag. **Note on the comparison:** the `+1` block
is **nine** days against seven for `+2…+4`, so the widths are compared as a **share of the median**,
not in absolute counts; the validator asserts monotonicity on that normalised measure for both
metrics, and separately on absolute widths across the three equal 7-day blocks.

**Backlog/testing/truncation artifacts handled explicitly:** the missing 2 November reporting day
motivates `P_MISS`; the **109-case day of 17 November followed by 43 and 39** is the directly
observed block-transfer artefact that motivates the raised `P_DEFER`, `P_DUMP_C` and `SIG_C`; the
pending harmonisation is the one named backlog; the anchor block is set to **nine** days so the
deferral carry-in matches the 9-day bridge; and the recent level is read in the light of §3.5
(see §4).

### 3.2 Turning points — `forecasts/all/turning_points/2026-11-24_full.csv` (40 rows)

**Current dynamics, both metrics.** *Cases:* weekly reported flow 538 → 464 → 438 → **446**;
7-on-7 **+1.8 %**, 14-on-14 **−6.3 %/wk**, 28-on-28 **−0.0 %/wk**, Sunday-calendar 7-on-7
**−3.6 %**; fitted slopes −6.2 % (4 wk), −2.7 % (5 wk), −2.5 % (6 wk), −0.7 % (8 wk) and −3.0 %,
−6.5 %, −2.8 %, −6.2 % on the last 14/17/21/28 **daily** increments; model current rate
**−2.97 %/week**, Rt proxy **0.937**; implied halving time `ln2 / 0.0297 = 23.4 weeks`. The
distinctive feature is **intra-week**: 56, 72, 109, 67, 43, 39, with the last two days the lowest
since early September on the largest sample volumes of the record. *Deaths:* 255 → 244 → 230 →
**243**; 7-on-7 **+5.5 %**, 14-on-14 **−2.7 %/wk**, 28-on-28 **+0.5 %/wk**; the simple mean of the
same thirteen reads applied to deaths is **+0.16 %/week** (printed by the diagnostics as the
"deaths MODEL read set"), i.e. **the death curve has not turned at all**. The model nonetheless carries deaths down at the case rate, because deaths are a lagged
function of cases (`LAG_D = 5` days) rather than an independent process; what the lag buys is that
deaths respond to the turn five days later than cases, which is why `peak_decline` for deaths is
highest at `+1` and falls thereafter. The death series is also the noisier of the two (week-on-week
log sd 0.1591 against 0.1359).

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000 paths
the classified object is the **weekly-equivalent reported flow** in the block ending at the horizon
— literally `new_k × 7 / block_len_k`, the same quantity whose quantiles are written in §3.1.
Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)      per week
REF  = LEVEL_C = 421.1 (cases) or LEVEL_D = 234.3 (deaths)
C    = -0.02967 (cases)  /  -0.02967 (deaths; = R0_NATIONAL + RHO_DRIFT_MU, and RHO_DRIFT_MU = 0)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg < C
reacceleration    neither, and lg >= C
```

Both conventions introduced on 2026-11-10 are **kept**: the reference is **fixed** at the model's
central level and central rate rather than each path's own anchor draw (a reader scoring this call
sees only the published weekly flow against the published level), and the **one-off reporting
layer is included** (the spec defines the regimes on the reported series and says reporting
artifacts can change them, so block noise, the deferral, the missing-Sunday carry-forward, the dump
and the harmonisation step are all inside `new_k`).

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.37 | 0.63 | 0.11 | 0.26 | 0.26 |
| cases | +2 | 0.43 | 0.57 | 0.12 | 0.24 | 0.21 |
| cases | +3 | 0.45 | 0.55 | 0.12 | 0.25 | 0.18 |
| cases | +4 | 0.44 | 0.56 | 0.12 | 0.26 | 0.18 |
| deaths | +1 | 0.31 | 0.69 | 0.08 | 0.39 | 0.22 |
| deaths | +2 | 0.42 | 0.58 | 0.10 | 0.31 | 0.17 |
| deaths | +3 | 0.48 | 0.52 | 0.10 | 0.28 | 0.14 |
| deaths | +4 | 0.47 | 0.53 | 0.11 | 0.28 | 0.14 |

**Reading them.**

* **`plateau` jumps from 0.02–0.03 last run to 0.08–0.12**, and that is the single most
  informative change in this table. With `C = −0.0297`, the `continued_trend` set is
  `lg ∈ [−0.0747, +0.0153]` and the `plateau` set is the strip `lg ∈ (0.0153, 0.0450]`, of width
  **0.0297** — against a width of 0.0072 last run, when the current regime was itself flat and
  "plateau" was almost entirely absorbed into `continued_trend`. Now that the model's central
  statement is *decline*, "the curve goes flat instead" is a genuinely distinct outcome and it
  carries about one chance in nine.
* **The shape is non-monotone, rising then flattening**, which the spec allows (these are
  point-in-time, not cumulative). The reason is arithmetic: the band is a *rate* band of
  ±4.5 %/week, so at `+1` it allows the weekly flow only ±5.9 % around `REF·exp(C·9/7)` — for
  cases, **[383, 429]** — whereas at `+4` it allows ±21.0 %, **[306, 450]**. A single block's
  reported count lands in a ±6 % window less often than a four-week average rate lands in a ±21 %
  window.
* **`peak_decline` (0.24–0.26 for cases) outranks or ties `reacceleration` (0.18–0.26)** at every
  horizon, for both metrics, which is the model saying the residual risk to the reported curve is
  marginally still to the downside even after a −3.1 %/week central rate is booked as the trend.
* **Deaths carry much more `peak_decline` than cases at `+1`** (0.39 vs 0.26). Two components
  decompose it. First, the 5-day lag: at `+1` the deaths block reflects the case intensity of days
  −4…+4, so a path on which cases fall fast delivers a deaths block that is *low relative to
  `LEVEL_D`* and still classified against a rate band anchored at the unlagged `C`. Second, the
  deaths distribution is simply wider (90 % width 54.5 % of the median at `+1` against 42.2 % for
  cases), so more mass escapes a band of fixed width. Excluding the harmonisation paths, deaths
  `+1` reads `continued 0.315 / plateau 0.084 / peak 0.404 / reac 0.198`, so **about 0.022 of the
  0.22 reacceleration is the harmonisation branch** landing in that block.
* **The latent-only sensitivity is printed by the script and reported here rather than hidden.**
  With the one-off reporting accidents removed, cases `continued_trend` would read
  0.411 / 0.426 / 0.413 / 0.404 and deaths 0.391 / 0.490 / 0.480 / 0.457. The difference at `+1`
  (+0.04 for cases, +0.08 for deaths) **is** the reporting-artifact contribution to
  `any_substantial_change`, and it is larger for deaths because the harmonisation branch sits only
  on that metric.

### 3.3 Spillover — `forecasts/all/spread/2026-11-24_full.csv` (80 rows)

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then DRC
has reported **10 714** further confirmed cases and **no land neighbour has reported a single
confirmed BDBV case** (ECDC's 19 November page lists only the Nigeria/Switzerland medevac besides
DRC; WHO's external sitrep 27 country table lists only DRC, Kenya, Nigeria, Uganda and France).
Weighting each elapsed week by that week's DRC case flow relative to the anchor week gives **24.05
anchor-week equivalents** of zero. Against a lognormal prior on the all-neighbour weekly hazard
(median 0.10, 90 % 0.02–0.40), the zero-count posterior mean is **λ_A = 0.0477/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
eleven weeks to 2026-11-20 — the Kenya index transiting Kampala on 2 October and the Nigeria index
flying out of Uganda on 3 October — give 0.182/week, trimmed to **0.140/week** because Uganda's
1 November measures have now been in force three weeks and **both downstream chains are closed**:
Kenya discharged its last patient and released its final 11 contacts on 11 November (42-day
countdown from 12 November), and all 62 Nigerian contacts completed follow-up by 13 November, with
seven further suspected cases from five Nigerian states all negative. Multiplying by
`P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT` of 1.10 gives **λ_B =
0.0385/week**. Blending `λ_ANY = 0.64·λ_A + 0.36·λ_B = 0.0444/week`, with the weight on the zero
record raised 0.62 → 0.64 for one more week of zero.

**Allocation across neighbours.** Each neighbour's exposure is
`E_i = Σ_p w_{ip} · provincial weekly flow_p × multiplier_i`, using 4-week mean weekly confirmed
cases plus an undetected floor of 3/week per affected province (Ituri 224.3, North Kivu 210.1,
Haut-Uele 28.9, Tshopo 7.6, Ubangis 0.5, Bas-Uele 0.0, South Kivu closed → half floor). Shares are
`E_i^0.75` (flattened, because corridor volume is not linear in case flow). The resulting weekly
hazards and probabilities:

| neighbour | λ (/wk) | Ituri share of its exposure | imported +1 → +4 | local +4 |
|---|---|---|---|---|
| **Uganda** | 0.02500 | 0.441 | 0.031 → 0.053 → 0.075 → **0.095** | 0.023 |
| **South Sudan** | 0.00955 | 0.721 | 0.012 → 0.021 → 0.029 → **0.038** | 0.013 |
| **Rwanda** | 0.00388 | 0.239 | 0.005 → 0.009 → 0.012 → **0.016** | 0.002 |
| **Central African Republic** | 0.00191 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.003 |
| **Burundi** | 0.00183 | 0.000 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Tanzania** | 0.00080 | 0.000 | 0.001 → 0.002 → 0.003 → **0.003** | 0.001 |
| **Republic of the Congo** | 0.00072 | 0.000 | 0.001 → 0.002 → 0.002 → **0.003** | 0.001 |
| **Zambia** | 0.00044 | 0.000 | 0.001 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Angola** | 0.00023 | 0.516 | 0.000 → 0.001 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | 0.054 → 0.092 → 0.128 → **0.161** | 0.045 |

**Per-neighbour judgements, each tied to evidence.**

* **Uganda** carries **56 %** of all neighbour hazard. The seven DRC→Uganda crossings in the
  mobility README carry **4 357 passengers/day**, 54 % of them through Mutwanga/Mpondwe (1 047) and
  Kamango/Busunga (1 308) in Beni/Mutwanga, plus 593/day through **Mahagi/Goli**. Uganda's
  1 November measures (non-essential DRC nationals returned at their own cost, 21-day quarantine for
  returning Ugandans, no transit, a no-fly list for contacts) keep the corridor multiplier at
  **0.80** and `q_local` at **0.36** — those measures quarantine precisely the people who would seed
  onward chains. The multiplier is **not** cut further this week because the **Butuhe point of
  control (North Kivu) has been closed since 26 September**, so one axis on the most-travelled side
  of the border passes with no health control at all.
* **South Sudan** keeps the second rank and is revised **up** (multiplier 0.88 → **0.90**) for a
  detection reason rather than an incidence one: **Haut-Uele, the province that fronts South Sudan,
  transmitted no alert data at all on 17, 19 and 20 November**, only **three of its 13 laboratories
  are functional (23.1 %)** and only 10 of its 14 points of control reported. Its reported case
  count fell to 1/day over exactly those days, which the model reads as understatement rather than
  control. Its exposure is 72 % Ituri-driven and it shares the highest `q_local` (0.52) with CAR.
  The published 12-week ≈69 % figure from the June modelling study has now failed for 22 weeks and
  its **level** is not used; its **ranking** (South Sudan ≫ Rwanda ≫ Burundi) is.
* **Central African Republic** is revised **down** (1.05 → **1.00**): last run's uplift rested on
  the Yakoma laboratory being non-operational with 51 blocked samples, and that has reversed —
  Nord-Ubangi's own laboratory has effectively started analyses (15 Nov) and analysed 17 samples on
  20 Nov, while **Sud-Ubangi has completed 48 days without a new positive case**. The uplift lapses.
* **Rwanda, Burundi, Tanzania** rest on South Kivu, whose provincial episode closed on 2026-05-29
  (half floor only), and on the margins of North Kivu; Rwanda keeps a low `q_local` (0.24) because
  of its dense surveillance.
* **Republic of the Congo, Zambia and Angola** are the fluvial and far-south residuals.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
WHO's common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and each
is scaled day by day by the *same* simulated Ituri and extension trajectories raised to
`TRAJ_POW = 0.90`. `ANY` is then `E[1 − exp(−Σ_i H_i)]` over paths, i.e. **positive dependence**,
which keeps it strictly below the independent sum. The written values satisfy the required bounds at
every horizon: `+1` 0.031 ≤ 0.054 ≤ 0.055; `+2` 0.053 ≤ 0.092 ≤ 0.096; `+3` 0.075 ≤ 0.128 ≤ 0.135;
`+4` **0.095 ≤ 0.161 ≤ 0.174**.

**Local transmission** is the importation hazard lagged **11 days** (import → first locally acquired
case confirmed) and multiplied by `q_local`. That is why `ANY_NEIGHBOUR` local is **0.000 at +1**
(the 9-day block is shorter than the 11-day lag) and 0.012 / 0.029 / 0.045 thereafter;
`local ≤ imported` holds by construction and is asserted, as is the all-zero `+1` column. The
conditional-on-importation record is not negligible — Uganda's May importation produced 5 local
cases and Kenya's October index produced 8 secondary cases (4 relatives and 4 hospital staff, all
inside quarantine) — which is why `q_local` is 0.24–0.52 rather than near zero.

**Drivers I could not assess:** informal (unofficial) crossing volumes anywhere, which the mobility
file does not cover and which are the likeliest route for an unobserved importation; neighbour-side
testing capacity and case definitions, so a neighbour's *detection* probability is assumed rather
than measured; whether Uganda's 1 November measures are being enforced at the Beni-area crossings,
and in particular what traffic has used the closed Butuhe axis since 26 September; and South Sudan's
and CAR's border-district surveillance, for which the repository carries no indicator at all. The
level of `ANY` is therefore the least evidence-constrained number in this set.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-11-24_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-11-20** that is never reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.640, sigma 0.460)        90% CI ~ [0.46, 0.79]
CFR_obs  ~ 0.527 * lognormal(cv 0.030)
rho_C    = rho_D * CFR_true / CFR_obs * lognormal(sigma 0.10)   [the extra sigma carries the
           direct case-side signals that do not run through the CFR identity]
```

**The `CFR_obs` read (0.527, up from 0.525)** triangulates: published cumulative
`5 775/11 762 = 0.4910`; with the pending Ituri harmonisation `6 089/11 762 = 0.5177`; 28-day
`972/1 886 = 0.5154`; 28-day with a 3-day case lag `0.5136`; 14-day `473/884 = 0.5351`; last 7 days
`243/446 = 0.5448`; and an upward pull from the confirmed cases whose outcome is still pending:
**2 747 of the 11 762 confirmed cases have no recorded outcome** (11 762 − 5 775 deaths − 3 240
recoveries), and the series separately reports **2 036** suspected cases in isolation at the anchor
(up from 1 681 a week earlier). The outcome-known ratio `5 775/(5 775 + 3 240) = 0.6406` is an upper
bound only, because recoveries are reported far later than deaths.

**The signals behind `rho_D = 0.640`** (cut from 0.655, with `sigma` widened 0.455 → 0.460). Two
movements, both adverse and both dated:

* **The community share of confirmed deaths rose 0.596 → 0.646** (135 community against 74
  in-centre across all six reporting days 15–20 November, published without scaling), i.e. a larger
  share of the deaths that *are* counted are found only by post-mortem swab. Africa CDC's
  Director-General put the national figure at **over 65 %** on 15 November.
* **Post-mortem swabbing capacity fell away over the same days.** Ituri swabbed **85 of 107 bodies
  on 16 November** but only **11 on 18 November, 10 on 19 November and 8 on 20 November**, with 22
  swab failures (23 %) and 14 postponements on 20 November and burial teams lacking at Damas,
  Mambasa and Gety; North Kivu completed 72 burials from 84 death alerts on 18 November with **5
  bodies swabbed** and 22 alerts carried over; Haut-Uele recorded a community refusal at Isiro on
  15 November with no safe burial carried out.

A detection channel that is becoming more important while losing capacity is the exact situation in
which death ascertainment falls, which is why the median moves down and the band widens.

**Signals behind the case side** (carried through the extra σ rather than the CFR identity):
Africa CDC's statement that **over 80 % of new cases arise outside known contact lists** (15 Nov),
corroborated in-repo by **only 10 of Ituri's 30** new confirmed cases of 16 November being known
contacts; **51.0 % of investigated suspected cases transferred to isolation** on 20 November (none
of Bas-Uele's 28); point-of-entry transfer at **0 %** in North Kivu, South Kivu, Tshopo, Haut-Uele
and Bas-Uele on 19 November; the **Butuhe point of control closed since 26 September**; contact
follow-up at 79–85 % on a moving denominator; the **493 Ituri deaths still "to be allocated"** since
16 October; Bas-Uele holding 48 suspects in ordinary health establishments with no functional
treatment centre; and the external anchors — BlueDot's ≈0.5 reporting rate in June and Dalziel et
al.'s 0.33–0.83 range for West Africa.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.309 | 0.407 | **0.484** | 0.569 | 0.704 |
| cases | underreporting_rate | 0.296 | 0.431 | **0.516** | 0.593 | 0.691 |
| cases | underreporting_factor | 1.42 | 1.76 | **2.07** | 2.46 | 3.24 |
| deaths | reporting_rate | 0.455 | 0.566 | **0.640** | 0.708 | 0.791 |
| deaths | underreporting_rate | 0.209 | 0.292 | **0.360** | 0.434 | 0.545 |
| deaths | underreporting_factor | 1.26 | 1.41 | **1.56** | 1.77 | 2.20 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.704 = 0.296`), and `underreporting_factor` at `hi90` is
`1 / 0.309 = 3.24`. Medians map to medians (`1 − 0.484 = 0.516`, `1/0.484 = 2.07`).

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.527 × 0.484 / 0.640 = 0.3985`,
inside the prior (median 0.408) by construction — the same number §3.1 uses implicitly through
`RHO0`. Implied true cumulative totals: **≈24 300 cases and ≈9 030 deaths** to 2026-11-20, against
11 762 / 5 775 reported (last run ≈22 850 / ≈8 500 against 11 376 / 5 568).

**Why the case reporting rate fell (0.498 → 0.484) although `CFR_obs` barely moved.** The CFR
identity does the work: `rho_C = rho_D × CFR_true / CFR_obs`, and `rho_D` fell 0.655 → 0.640
(−2.3 %) while `CFR_obs` rose 0.525 → 0.527 (+0.4 %), so `rho_C` falls by about 2.7 % —
0.498 × 0.973 = 0.485, which is what the simulation returns. In words: the week's evidence is that
**death ascertainment got worse**, and under a fixed true CFR that drags the case side down with it.
The cumulative estimate should in any case move slowly: one week adds 3.4 % to the denominator.

**Signals I could not assess:** no serosurvey, no burial-swab *denominator* (how many deaths in
affected zones generate an alert at all), no capture–recapture between the alert and laboratory
systems, no published onset-date distribution, and no revision history of the cumulative series from
which to measure ascertainment drift directly. The Ituri harmonisation is the single observation of
the long tail and it is treated as **late reporting**, not as never-reported — which is why it is
included in the `CFR_obs` read (the 0.5177 line) rather than excluded from it.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-11-24_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-11-22` (**2026-11-16 … 2026-11-22**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   34.6 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem swab
                                (= 133.7 post-mortem-confirmed deaths / 386 cases, 15-20 Nov:
                                   135 community of the 209 split published over six days,
                                   scaled to the period's 207 confirmed deaths)
        65.4 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  64.6 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)  death -> swab -> result -> sitrep
        35.4 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      9.5 % of cases, 11.0 % of deaths
scenario spread   delay x lognormal(sigma 0.34 cases / 0.35 deaths), and with probability
                  P_DRAG = 0.24 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven cohort days; a member with onset on cohort day j has
          6 - j + 0.5 days of reporting time before 2026-11-22 (the half day is the censoring
          correction: onset is uniform within its day, so the expected available time is the
          mid-day value -- the exact point EpiNow2 / Park et al. make about naive CDF
          differencing)
```

The administrative arm is **raised** (cases 0.085 → **0.095**, deaths 0.100 → **0.110**) and
`P_DRAG` 0.22 → **0.24**, for dated, specific reasons **inside the cohort week**: **Haut-Uele
transmitted no alert data at all on 17, 19 and 20 November**, its alert indicators carried as zero in
the national table, with only three of its 13 laboratories functional; **Tshopo notified 0 confirmed
cases on four of the six reporting days** and reported a pre-stock-out of cryotubes on 19 November;
**Sud-Ubangi's contact data were unavailable** on 20 November; the **Buta laboratory (Bas-Uele) is
overheating**, declared 7 of 19 samples non-conforming on 20 November, sent 2 on to Isiro and had 26
awaiting processing on 19 November; and **Nord-Ubangi states an absolute necessity** to deploy a
second testing platform. Against that, alert verification ran at **100 %** on 15–17 November and all
15 of **Ituri's laboratories were operational on 20 November with no sample left in process**, which
is why the arms are raised by one point rather than several.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on all 120 000
scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per quantity, so the
identities hold only approximately for the medians — for cases
`0.460 + 0.182 + 0.046 + 0.011 + 0.006 = 0.705` against a median `unreported_this_week` of **0.714**;
for deaths `0.272 + 0.048 + 0.020 + 0.009 + 0.006 = 0.355` against **0.354**. At every quantile level
`still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the validator checks at
all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.714** | 0.460 | 0.182 | 0.046 | 0.011 | 0.246 | 0.064 | 0.017 | **0.006** |
| deaths | **0.354** | 0.272 | 0.048 | 0.020 | 0.009 | 0.082 | 0.035 | 0.015 | **0.006** |

Reading: of the cases with onset 16–22 November that will ever be confirmed, only about **29 %** had
been reported by 22 November; roughly **46 %** arrive in the week to 29 November and another **18 %**
in the week to 6 December, leaving **0.6 %** still to arrive after four weeks. For deaths the cohort
is far less truncated (**35 %** outstanding) because a death in a treatment centre is reported almost
immediately and even a community death waits only for its swab result.

**Why both figures rose (cases 0.701 → 0.714, deaths 0.332 → 0.354).** Every component moved the
same way this week. On the case side the post-mortem arm rose **0.320 → 0.346** (lengthening the
mixture: its mean delay is 10.5 d against 4.2 d) and the administrative arm 0.085 → 0.095, so the
blended mean case delay rises from 6.22 d to **6.38 d** (7.11 d with the administrative arm). On the
death side the community arm rose **0.596 → 0.646** and the administrative arm 0.100 → 0.110, so the
blended mean death delay rises from 1.97 d to **2.09 d** (3.40 d with the administrative arm). A
back-of-envelope check agrees: the mean cohort member has ~3.5 days of reporting time against a
blended mean case delay of 6.88 d including the administrative arm, so roughly 29 % reported is the
right order.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and no
reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates are published) rather than fitted to observed backfill; there is no revision history
of the cumulative series, so the only direct observation of the long tail is the Ituri harmonisation,
which belongs to cohorts months earlier and informs the **shape** of the administrative arm but
cannot calibrate this cohort; and the sample-backlog counts (26 at Buta, 26 in Nord-Ubangi) are
province-day snapshots, not a cohort-level triangle. One new gap this week: the cohort's **last two
days have no visible reporting at all** in the repository (the feed ends 2026-11-20), so the usual
partial check of the cohort's own first reports against the series is unavailable.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** The same object, not merely the same model: the classified quantity is
`new_k × 7/block_len_k`, i.e. the Numbers `new` draws themselves, over the same 250 000 paths. The
regime probabilities are path weights; nothing is classified on the median. The consistency check
runs the other way too: the median case path moves from 60.16 cases/day at the anchor to **59.0 /
57.4 / 55.4 / 53.8** per day across the four blocks (531/9, 402/7, 388/7, 376/7). Measured between
the first and last block mid-points that is `ln(376.4/413.2)/3 = −3.11 %/week`, inside ±`TP_DELTA` of
its own `C = −0.0297` (`|−0.0311 + 0.0297| = 0.0014`) — so the modal regime must be
`continued_trend`, and it is (0.37–0.45), which the validator asserts at `+2…+4`. The
`peak_decline` probability can be read straight off the written Numbers quantiles: at `+4` the
regime boundary is the weekly flow `421.1 × exp((−0.0297 − 0.045) × 30/7) = 305.8` cases, and the
written `+4` `new` row has `lo50 = 303` and `lo40 = 317`, so the mass below 305.8 is about
**0.254** — against a written `peak_decline` of **0.26**, the small excess being paths whose rate
is inside the band but whose one-off reporting noise pushes the printed block below it.
**0.26 is consistent.**

**Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters only as
*change* over the window, through the persistent reporting random walks (`ASC_SIG = 0.025/week` on
cases, `ASC_D_SIG = 0.022/week` on deaths — a 90 % band of roughly ±8 % on the four-week ascertainment
change). **The forecast assumes broadly stable ascertainment**: the median reporting rates of 0.484
(cases) and 0.640 (deaths) are taken to apply at the anchor and at every horizon, with no drift in
the median. That is a judgement, and it is the main way these two deliverables could be wrong
together — and this week the risk is unusually concrete and one-directional. If the falling
positivity is partly a detection failure rather than a falling incidence (Haut-Uele off the alert
table on three of six days, Ituri's post-mortem swabbing down from 85 bodies to 8, half of
investigated suspects left outside isolation), then the reported counts come in **below** the
medians *and* the true reporting rate falls, so §3.1 and §3.4 mislead in the same direction. The
reported death-to-case relationship is kept consistent with the **different** ascertainment of the
two metrics: `RHO0 = 0.5339` is a *reported* ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.527 × 0.484 / 0.640 = 0.399` — the same true CFR §3.4
reports, because `rho_C` was derived from that identity. The written Numbers medians imply reported
death-to-case ratios of **0.536, 0.537, 0.539, 0.539** across +1…+4, against 0.545 last week, 0.5351
over 14 days, 0.5154 over four weeks and `RHO0 = 0.5339`; the gentle **upward** tilt is the 5-day
death lag working on a falling case curve, which is exactly the right sign. The validator asserts
each of these four ratios lies in [0.47, 0.58], that they do not fall across horizons (to a 0.005
rounding tolerance), and that `rho_C < rho_D`.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share that
never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true** cases and
deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.365 | 0.453 | 0.475 | **0.481** | 0.484 |
| deaths | 0.587 | 0.618 | 0.630 | **0.636** | 0.640 |

Both converge on their §3.4 reporting rates from below and never exceed them, as they must (the
validator asserts both the rise and the ceiling at every horizon). The `+4` shortfalls (0.003–0.004)
are the recoverable reports still outstanding after four weeks. The cases curve starts far lower
(0.365 at +1) than the deaths curve (0.587) — the correct signature of a cohort in which, for over a
third of cases, **the death is the detection event**. Plausibility: of every 100 true cases with
onset in the week to 22 November, about **48** will ever be confirmed — **14** of them were confirmed
by 22 November (`0.484 × (1 − 0.714) = 0.138`), 37 by 29 November and 48 by 20 December; and of every
100 true deaths, 64 will ever be confirmed, **41** by 22 November (`0.640 × (1 − 0.354) = 0.413`) and
59 by 29 November. Those are consistent with an outbreak in which post-mortem swabbing is the main
detection channel for a third of chains and in which the published post-mortem positivity (27–37 % in
North Kivu on 17–18 November, 30 % on 20 November) runs far above living-suspect positivity
(2.7–16 %).

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a slowly declining
epidemic and a stable delay distribution, the backfill flowing *into* each forecast block from
earlier onset weeks nearly equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor,
`421.1 / 0.484 = 871` true onsets/week, whose eventually-confirmed part is `871 × 0.484 = 421.1`.
That is why §3.1 does **not** add a backfill ramp on top of the latent flow. (Strictly, a declining
epidemic with a mean reporting delay of ~6.9 days makes the *reported* count run about
`exp(0.0297 × 6.9/7) ≈ 3 %` above the contemporaneous true-onset flow times the reporting rate;
that bias is inside the level uncertainty `L0_SD = 0.100` and is not separately modelled.) Four deviations
from steady state are modelled explicitly and only there: `P_DEFER = 0.14` (a block's reports
slipping forward — a transfer, leaving the cumulative coherent), `P_MISS` (the horizon Sunday having
no sitrep, so the block loses ~1 day to the next), `P_DUMP_C = 0.065` / `P_DUMP_D = 0.035` (a generic
backlog, which genuinely adds), and the **Ituri harmonisation** (`P_HARM = 0.09`), the one deviation
that is named, quantified and dated. **Reading the recent dip in this light:** §3.5 says the cohort
week's reports are 71 % outstanding, so the 446 printed for the week to 20 November is overwhelmingly
composed of *earlier* onsets, and the 43 and 39 of 19–20 November are **not** a truncation artefact
of those two days — the cases confirmed on those days mostly had onsets a week earlier. What §3.5
does warn is that a reporting slowdown would produce the same two low days with unchanged incidence
underneath, and the repository gives three concrete candidates inside exactly those days (Haut-Uele
off the alert table on 19 and 20 November, Ituri's swabbed bodies down to 10 and 8, Tshopo reporting
nothing). That possibility is carried in the `+1` upside, where `hi90 = 651` is **13.5 % above** the
9-day equivalent of the last observed week (573.4), and in the `plateau + reacceleration` mass of
§3.2 (0.37 at `+1` for cases). The corresponding downside — that the break is real and deepens — is
carried in `lo90 = 427`, **25.5 % below** that same reference, and in `peak_decline` (0.26).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily hazard
is scaled by the *simulated* Ituri and extension trajectories with its own Ituri share (`S_i`),
raised to `TRAJ_POW = 0.90`, so §3.1's trajectory and §3.2's regimes propagate directly: on `control`
changepoint paths (46 % of changepoints) every neighbour's hazard falls together; on `extension
escalation` paths the CAR, Republic of the Congo, Burundi, Tanzania and Zambia hazards rise most and
Uganda's rises about half as much (its exposure is 44 % Ituri); on `Ituri rebound` paths **South
Sudan (72 % Ituri)** and Angola rise most. Concretely, the newly negative trajectory written into
§3.1 is what lets §3.3 fall from 0.175 to **0.161** at `ANY`/+4 despite the epidemic being at a
record cumulative size: the 30-day median trajectory multiplier is now **below 1 on most paths**
rather than near 1, so the hazard integral is smaller than a flat-trajectory version of the same
model would give. The same province-level read drives both: **Ituri's fall to 198/week is why
Uganda's Mahagi/Goli and Aru/Vurra corridors contribute less and why Uganda's absolute hazard drops
0.0274 → 0.0250/week** even though it still carries 56 % of all neighbour risk, while **Haut-Uele's
reporting failure — the same failure that depresses the national case count in §3.1 and inflates the
administrative arm in §3.5 — is why South Sudan is revised up**, since 65 % of its exposure weight
sits on a province whose detection is visibly not working.

---

## 5. Self-check

`validate_2026-11-24.py`: **1 706 assertions, all pass** (structural + Step-4 reconciliation checks).

* **Headers** match the contract exactly, column for column, in all five files, and are
  byte-identical to their `2026-11-17_full.csv` predecessors (verified by direct comparison).
* **Row counts**: numbers 16 (2 metrics × 2 types × 4 horizons), turning points 40
  (2 × 5 events × 4), spillover 80 (10 × 2 events × 4), underreporting 6 (3 × 2), late reporting 18
  (9 per metric). Key uniqueness asserted in each.
* **Interval ordering** `lo90 ≤ … ≤ median ≤ … ≤ hi90` at all 19 levels in numbers, underreporting
  and late reporting; non-negative integers in numbers; fractions in [0, 1] in late reporting;
  probabilities in [0, 1] with the required 2-dp / 3-dp formatting.
* **Numbers**: `+1` cumulative = anchor + `+1` new at every quantile; cumulative ≥ anchor; cumulative
  non-decreasing across horizons at every quantile and on the medians; `new` 90 % width **as a share
  of the median** widens with the horizon for both metrics (42.2 → 59.8 → 81.1 → 107.8 % cases,
  54.5 → 70.7 → 83.9 → 105.9 % deaths), and absolute widths widen across the three equal 7-day blocks — the normalised test is
  used because `+1` is a nine-day block this run; median weekly-equivalent flow falls across the four
  blocks for both metrics.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` to the written 2 dp, for all
  eight metric × horizon cells; probabilities derived from the Numbers paths; non-monotone across
  horizons, which the spec permits; the modal single regime for cases at `+2…+4` is asserted to be
  `continued_trend`, matching the median path of §3.1 (0.43 / 0.45 / 0.44 for cases); and
  `peak_decline ≥ reacceleration` is
  asserted for both metrics at every horizon, matching the falling medians.
* **Spillover**: non-decreasing in k; `local ≤ imported`; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at all
  four horizons for both events; `ANY` imported strictly increasing; `local_transmission` asserted to
  be exactly 0.000 at `+1` for every neighbour (9-day block < 11-day lag); Uganda asserted first on
  both events at `+4`.
* **Underreporting**: `underreporting_rate` and `underreporting_factor` are exact monotone transforms
  of the written `reporting_rate` with bounds swapped; `rho_C < rho_D` asserted.
* **Late reporting**: the identities hold exactly on every scenario (asserted in the model) and to
  within 0.01 on the medians; `still_unreported` non-increasing in k and ≤ `unreported_this_week` at
  all 19 quantile levels; `reporting_rate × (1 − still_+k)` asserted to rise in k and never to exceed
  the reporting rate.
* **Shared frame**: `{horizon, days_from_anchor, horizon_date}` is identical across numbers, turning
  points and spillover, and equals `{(+1, 9, 2026-11-29), (+2, 16, 2026-12-06), (+3, 23, 2026-12-13),
  (+4, 30, 2026-12-20)}`; `forecast_date = 2026-11-24` and `anchor_date = 2026-11-20` in all five;
  `horizon_week_ending` in the late-reporting file equals `horizon_date`; `current_week_ending =
  2026-11-22` throughout.
* **Traceability**: the anchor is re-read from `data/processed/DRC_numerical_data_daily.csv` inside
  the validator and confirmed to be the latest reporting date on or before the cutoff, with
  `national_cumulative_confirmed_cases = 11762` and `national_cumulative_confirmed_deaths = 5775`.
  Every current-outbreak figure in this file comes from an in-repo file and is printed by
  `diagnostics_2026-11-24.py`; every web input is cited with URL and date in §1.2 and is
  methodological, historical, qualitative response context or an external cross-check only.
