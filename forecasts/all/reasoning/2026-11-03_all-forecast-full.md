# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-11-03** (Tuesday) · **information cutoff 2026-11-03T01:05Z** ·
**`anchor_date` = 2026-10-31** · **anchor 10 467 confirmed cases / 5 103 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-11-03_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-11-03_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-11-03_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-11-03_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-11-03_full.csv` | 18 |

Code, all under `forecasts/all/scripts/`:

* `diagnostics_2026-11-03.py` — evidence extraction from the in-repo series; **writes nothing**.
* `all_forecast_2026-11-03.py` — the model (numpy seed `20261103`; 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); **writes the five CSVs**.
* `validate_2026-11-03.py` — the self-check; **4 382 assertions, all pass**.

Run with `/usr/local/bin/python3.13` (numpy 2.5.3; this image has no scipy, so the
incomplete-gamma CDF used in §3.5 is coded by series expansion inside the script).

> **Headline.** The outbreak is on a plateau that has now held for three weeks at about
> **505 reported confirmed cases a week**: the last five anchor-aligned weeks are
> **477 → 434 → 477 → 509 → 503**, and deaths **213 → 222 → 225 → 280 → 262**. Short-run
> growth has gone flat (7-on-7 **−1.2 %** for cases, **−6.6 %** for deaths) while the
> two-week read is still up (**+5.3 %**, **+9.6 %**) and the four-week read is ≈ 0
> (**−0.2 %**, **+1.3 %**). The composition keeps shifting: **Ituri fell 249 → 234
> cases/week and North Kivu rose 202 → 229**, so the non-Ituri "extension" is now the
> larger half of the epidemic for the first time. The medians are therefore **~580 new
> cases over the 8-day bridge to 8 November, then ~509 → 507 → 504 a week**, i.e. almost
> exactly flat. The one big new feature is **a documented, quantified, once-published
> upward revision of the death series**: INSP sitrep N°169 (30 Oct) carried a national
> cumulative confirmed-death total of **5 372**, incorporating a 29 October harmonisation
> that raised Ituri's cumulative deaths **3 436 → 3 750**; sitrep N°170 (31 Oct) reverted
> to the unharmonised base (**5 103**). A step of **+314 confirmed deaths** is therefore
> pending, and the deaths forecast carries it explicitly at **P = 0.40** of landing inside
> the window. That is why the deaths intervals are strongly right-skewed and why their
> width does not widen with the horizon.

---

## 0. What changed since the 2026-10-27 run, and the score

### 0.1 Score of the previous `+1`

The previous run (anchor 2026-10-24, 9 964 / 4 841) had one horizon inside the now-observed
record: **+1 = 2026-11-01**, an 8-day block 2026-10-25 … 2026-11-01. The series now covers
**seven of those eight days** (2026-10-25 … 2026-10-31), so the score pro-rates to eight days.

| metric | forecast +1 median | 90 % interval | observed 7 d | 8-day equivalent | percentile reached |
|---|---|---|---|---|---|
| new cases | 572 | 466 – 722 | 503 | **574.9** | **51.6th** |
| new deaths | 295 | 242 – 360 | 262 | **299.4** | **55.4th** |

Arithmetic: `C[2026-10-31] − C[2026-10-24] = 10 467 − 9 964 = 503`, `503 × 8/7 = 574.9`;
`D: 5 103 − 4 841 = 262`, `262 × 8/7 = 299.4`. Percentiles by linear interpolation on the
written 19-point quantile grid (`validate`/`all_forecast` print them).

Scored across the last five runs:

| run | +1 cases percentile | +1 deaths percentile |
|---|---|---|
| 2026-09-29 | ≈ 95th | ≈ 80th |
| 2026-10-06 | ≈ 55th | ≈ 55th |
| 2026-10-13 | ≈ 73rd | ≈ 65th |
| 2026-10-20 | ≈ 50th | **> 95th** |
| **2026-10-27** | **≈ 52nd** | **≈ 55th** |

**Both metrics landed on the median.** The 2026-10-27 re-parameterisation of deaths
(`RHO0` 0.472 → 0.5204, `SIG_OBS_D` 0.058 → 0.075, a new `RHO0_SD`) worked: the realised
reported death-to-case ratio for the week was **262/503 = 0.521**, against the assumed
`RHO0 = 0.5204`. That is the strongest single validation this model has had, and the death
block is therefore kept almost unchanged (`RHO0_SD` only trimmed 0.055 → 0.050).

### 0.2 Other calls that resolved

* **Spillover.** Prior `ANY_NEIGHBOUR` imported at +1 (by 2026-11-01) = 0.097; prior
  `local_transmission` at +1 = 0.000 for all nine. **No confirmed BDBV case was reported in
  any of DRC's nine land neighbours by 1 November** (Kenya, Nigeria and Switzerland share no
  land border with DRC). Both calls resolved on the likely side. One observation cannot
  calibrate a 0.097 probability, but it lengthens the zero record by another week (§3.3).
* **Turning points.** Prior cases +1 `continued_trend` = 0.69, deaths +1 = 0.81. Classifying
  the realised outcome on the same reference the model used (its own anchor-week latent flow,
  494.9 cases / 257.5 deaths per week, not the raw last observed week):
  cases `lg = ln(503/494.9)/(8/7) = +0.0142` against `C = +0.0247`, `|lg − C| = 0.0105 ≤ 0.045`
  → **continued_trend**; deaths `lg = ln(262/257.5)/(8/7) = +0.0152` against `C ≈ +0.0207`,
  `|lg − C| = 0.0055` → **continued_trend**. Both resolved to the modal regime.
  *(Had the reference been the raw observed week — 509 cases, 280 deaths — the deaths call
  would have scored `peak_decline`, a 0.05 bucket. That is exactly why the reference must be
  the model's own anchor level: 280 was itself a high week and reverting to 262 is regression
  to the mean, not a change of regime. This run keeps that convention and states it.)*

### 0.3 What I changed as a result

1. **The death block is left almost as it is.** It hit its median; only `RHO0_SD` is trimmed
   0.055 → 0.050 and `RHO0` is re-estimated to **0.5221** on the new week.
2. **Component drifts are shrunk harder.** Last week's unshrunk component reads
   (Ituri +0.005, extension +0.047) were both wrong: Ituri realised **−6.0 %/week** and the
   extension **+16.1 %/week**. This run uses **−0.015** and **+0.050** against raw reads of
   −0.020/−0.013/−0.062 and +0.068/+0.041/+0.150, i.e. roughly 70 % shrinkage of the 7-on-7
   component read toward the fitted slope.
3. **The relaxation target is softened**, `R_INF_MU` −0.035 → **−0.030**. Last week's −0.035
   rested on "a widening testing frame is propping up a flat count"; the testing frame has
   since *narrowed* (510.5 → 444.9 samples/day, −12.8 %) while positivity *rose*
   (13.78 % → 16.06 %). That configuration no longer supports the argument (§2.3).
4. **A named, explicit Ituri mortality-harmonisation branch is added to deaths** (§2.4, §3.1).
   This is new and is the dominant feature of this week's death intervals.
5. **Spillover is revised back down by about 28 %** (§3.3): `ANY_NEIGHBOUR` imported at +4
   goes 0.298 → **0.213**. Four more weeks of zero in all nine neighbours, Kenya's cluster
   closed inside quarantined contacts with no new case since ~20 October, and Nigeria's index
   producing **zero** secondary cases (18 samples tested, only the index positive) and then
   being evacuated out of the region on 26 October.
6. **Turning points are classified on the instantaneous endpoint intensity**, not on a
   trailing 7-day window. A trailing window puts half of the `+1` comparison span *before* the
   anchor and mechanically halves the near-horizon change probabilities (it gave 0.94/0.97
   `continued_trend` at +1, which is not credible for this series). The spec classifies the net
   change **at the end** of +k; the endpoint rate is the right object. This also keeps the
   method comparable with the scored 2026-10-27 run.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case and death figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-10-31**; the anchor and every weekly total, growth read, fit and CFR read in this file |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the pipeline's own record of the **2026-10-30 INSP grid value `national_cumulative_confirmed_deaths = 5372`** (sitrep N°169) and of the 2026-10-31 value 5 103 (N°170) — the direct evidence for §2.4 |
| `data/spread-summaries/spread_summary.json` | INSP sitreps **N°164–170** (reporting days 25–31 Oct): per-day province splits, community-vs-treatment-centre death splits, samples analysed and positivity; the Kenya, Nigeria, Switzerland, Uganda, France and Germany country records; the Ituri harmonisation narrative |
| `data/context-summaries/context_summary.json` | contact-follow-up rates by day and province, the alert → verification → validation → investigation → transfer cascade, laboratory supply and positivity by province, safe-burial and post-mortem-swab performance, point-of-entry volumes and completeness, access/security constraints, the Ituri mortality-harmonisation entry and Africa CDC's carrying of it |
| `data/npi-summaries/npi_summary.json` | alert, burial, decontamination, triage and transit-centre activity for 25–31 Oct |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: Ervebo frontline-provider coverage by province, the PARTNERS / EBO-PEP / Oracle / TUMAINI trial status lines, free-of-charge-care deployment |
| `data/processed/uganda/*.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed, 15 imported / 5 local, 2 deaths, last new case 2026-06-21, dashboard frozen at 2026-07-28 (`latest_cumulative_confirmed_cases = 20`) |
| `forecasts/all/{numbers,turning_points,spread,underreporting,future_underreporting}/2026-10-27_full.csv`, `forecasts/all/reasoning/2026-10-27_all-forecast-full.md` | the previous run, scored in §0; its reconciled INSP province table supplies the four windows before 25 October |

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Ebola (Bundibugyo virus) multi-country outbreak — update*, https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-10-30 | update **2026-10-30** | **external check**: DRC **10 274 confirmed cases / 4 992 deaths**, data up to 28 Oct — **identical to the in-repo series at 2026-10-28**. Kenya 9 confirmed / 2 deaths as of 26 Oct, last case 20 Oct; Nigeria 1 case, 62 contacts under follow-up as of 29 Oct; Switzerland 2 medical evacuations from Nigeria on 26 Oct. States DRC's counts are "under continuous review and harmonisation" (supports §2.4). Repeats WHO's judgement that countries sharing land borders with DRC are at **high** risk (§3.3). |
| ECDC, *Epipulse event 2091*, https://www.ecdc.europa.eu/en/epipulse_event/2091 | page updated **2026-10-21** | external check at 19 Oct (9 637 / 4 646 — identical to the series) and the published judgement that the DRC outbreak "is likely larger than currently reported, given gaps in epidemiological information and limited contact follow-up" (supports §3.4). |
| UKHSA, *Outbreaks under monitoring, week 43 (week ending 25 October 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-43-week-ending-25-october-2026 | page updated **2026-10-29** | **external check**: DRC **10 060 / 4 887 as of 25 Oct** — identical to the in-repo series. WHO risk **very high in DRC, high for land-bordering countries, low elsewhere**; PHEIC maintained (Emergency Committee, 18 Aug 2026). Uganda's outbreak over 27 Aug (20 confirmed, 2 deaths). (The week-44 edition was not published at the cutoff.) |
| BlueDot, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as of June 9, 2026*, https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/ | 2026-06-09 | external anchor for §3.4 only: an independent estimate of ~1 345 true cases (95 % CI 735–2 255) against the confirmed count of that date, i.e. a reporting rate of roughly **0.5**. Used as a plausibility check on `rho_C`, not as a fitted input. |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69 %, Rwanda ≈ 9 %, Burundi ≈ 2 %. None occurred in the 19 weeks since; the **ranking** is retained, the **level** is not (§3.3). |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases*, https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | method: right truncation biases real-time delay estimates downward; double censoring of primary and secondary events matters. This is why §3.5 computes cohort fractions from an explicit onset-day × delay-CDF construction rather than from an apparent empirical delay. |
| EpiNow2 documentation, *Understanding delay distributions*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html | accessed 2026-11-03 | method: parametric (Gamma) delay specification and CDF differencing with the primary event at a known time within the interval — the construction used in §3.5. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d), used **only** to convert growth rates into the Rt proxies quoted here. |
| CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 75, https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | 2026-06-11 | existence and framing of the published scenario work (explicitly "a planning tool", not a forecast); its June projections are too stale to constrain a November forecast and are **not** used numerically. |

No operational biological, laboratory, clinical or protocol material was sought, opened or
used. The pharma and NPI summaries were read only for population-level deployment and
activity counts (§2.5); the laboratory material used is throughput and positivity only.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-11-03
anchor_date         2026-10-31   (latest date on or before the cutoff on which the DRC
                                  series reports either metric; both are present)
anchor              10 467 confirmed cases, 5 103 confirmed deaths (2 824 recovered)
horizons +1..+4     2026-11-08, 2026-11-15, 2026-11-22, 2026-11-29   (first four Sundays)
days_from_anchor    8, 15, 22, 29                         <- +1 is an EIGHT-day bridge
block length        8, 7, 7, 7 days for the "new" counts
current_week_ending 2026-11-01   (latest Sunday on or before 2026-11-03)
horizon_week_ending 2026-11-08, 2026-11-15, 2026-11-22, 2026-11-29  == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo,
                    Rwanda, South Sudan, Tanzania, Uganda, Zambia   (DRC's nine land
                    neighbours)
```

`current_week_ending = 2026-11-01` is forced by the definition (the latest Sunday on or
before `forecast_date = 2026-11-03`), and it is the week after the previous run's
2026-10-25, as the runtime contract anticipated. The late-reporting cohort is therefore
**2026-10-26 … 2026-11-01**; the series ends 2026-10-31, so the cohort's last day has had no
reporting time at all — the same one-day-deeper truncation as last week, handled explicitly
in §3.5 (the construction never observes the cohort's denominator in any week).

**The deaths gap on 2026-10-30 is not missing data — it is the harmonisation** (§2.4). The
metadata records that INSP sitrep N°169 for 30 October reported
`national_cumulative_confirmed_deaths = 5372`; the pipeline blanked it because N°170 for
31 October reports 5 103, which would make the series non-monotone. The two metrics have no
other gaps since 2026-10-09.

Kenya (9 confirmed, 2 deaths), Nigeria (1 confirmed), Switzerland (2 medical evacuations),
France (1 travel-associated, episode ended) and Germany (1 medical evacuation) share **no
land border** with DRC, so under the spec none is in the neighbour set. They matter as
evidence (§3.3), not as rows.

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the **anchor-aligned** calendar (weeks ending Saturday, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-08-15 | 651 | 93.0 | 365 | 52.1 | 0.561 |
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
| **2026-10-31** | **503** | **71.9** | **262** | **37.4** | **0.521** |

Growth reads (`r` per week, natural log):

```
anchor-aligned  7-on- 7  cases  509 ->  503  r = -0.01186   deaths  280 ->  262  r = -0.06645
                14-on-14  cases  911 -> 1012  r = +0.05257   deaths  447 ->  542  r = +0.09635
                28-on-28  cases 1940 -> 1923  r = -0.00220   deaths  939 ->  989  r = +0.01297
Sunday calendar  7-on- 7  cases  486 ->  508  r = +0.04427   deaths  221 ->  285  r = +0.25433
                14-on-14  cases  950 ->  994  r = +0.02264   deaths  457 ->  506  r = +0.05093
                28-on-28  cases 2016 -> 1944  r = -0.00909   deaths  974 ->  963  r = -0.00284
```

Log-linear fits:

```
anchor-aligned  4-week cases level 517.8 slope +0.05076   deaths level 273.9 slope +0.07157
                5-week cases level 505.4 slope +0.02656   deaths level 272.0 slope +0.06462
                8-week cases level 473.1 slope -0.00403   deaths level 244.2 slope +0.00634
                4-week mean cases 480.75                  deaths 247.25
Sunday calendar 4-week cases level 498.7 slope +0.01751   deaths level 264.7 slope +0.06697
                5-week cases level 518.4 slope +0.05628   deaths level 267.6 slope +0.07765
                4-week mean cases 486.00                  deaths 240.75
```

**Unlike last week, the two calendars agree.** The 0.40/0.40/0.20 blend of (4-week fit
endpoint, 5-week fit endpoint, 4-week mean) gives **505.4** on the anchor-aligned calendar and
**504.0** on the Sunday calendar. No cross-calendar blend is needed; the anchor-aligned value
is used because the forecast blocks start at the anchor:

```
LEVEL_FIT_C = 0.40 x 517.8 + 0.40 x 505.4 + 0.20 x 480.75 = 505.4 cases/week  (72.20/day)
LEVEL_FIT_D = 0.40 x 273.9 + 0.40 x 272.0 + 0.20 x 247.25 = 267.8 deaths/week
RHO0        = 0.5 x (267.8 / 505.4) + 0.5 x (989 / 1923) = 0.5 x 0.5299 + 0.5 x 0.5143
            = 0.5221 reported deaths per reported case
```

The half-weight on the pooled four-week ratio is deliberate: the deaths fits are pulled up by
the single 280-death week of 24 October, and the realised ratio last week was 0.5209. The
model's implied death level is `0.5221 × 505.4 = 263.9/week` against an observed 262.

**The national growth rate.** Twelve reads above average to **+0.0187/week**. The model's
component drifts (§2.3) imply an exposure-weighted national
`r0 = (248.5 × (−0.015) + 257.0 × (+0.050)) / 505.4 = +0.01805/week`.
With the Gamma(15.3, 9.3) generation interval (shape 2.707, scale 5.653 d) this is an
**Rt proxy of 1.040**; the relaxation target `R_INF_MU = −0.030/week` corresponds to
**Rt 0.936**. The outbreak is just above the Rt = 1 line and the model pulls it slowly below.

**Province split, 25–31 October** (INSP N°164–170, in `spread_summary.json`):

| day | sitrep | Ituri | N. Kivu | Haut-Uélé | Tshopo | total | samples | positivity |
|---|---|---|---|---|---|---|---|---|
| 10-25 | 164 | 32 | 58 | 0 | 6 | 96 | 479 | 20.1 % |
| 10-26 | 165 | 36 | 36 | 6 | 3 | 81 | 383 | 21.4 % |
| 10-27 | 166 | 31 | 16 | 2 | 3 | 52 | 474 | 11.0 % |
| 10-28 | 167 | 40 | 30 | 6 | 2 | 78 | 488 | 16.0 % |
| 10-29 | 168 | 28 | 45 | 3 | 1 | 77 | 430 | 17.9 % |
| 10-30 | 169 | 34 | 25 | 4 | 0 | 63 | 439 | 14.4 % |
| 10-31 | 170 | 32 | 18 | 3 | 0 | 53 | 421 | 12.6 % |
| **total** | | **233** | **228** | **24** | **15** | **500** | **3 114** | **16.06 %** |

The narrative total (500) is within 3 of the authoritative cumulative increment (503). *The
cumulative series is authoritative*; the province shares are rescaled by `503/500 = 1.006`:

| | Ituri | N. Kivu | Haut-Uélé | Tshopo | total |
|---|---|---|---|---|---|
| 7-day, 25–31 Oct | **234.4** | **229.4** | 24.1 | 15.1 | 503 |

against the preceding windows (each forced to the series):

| window | total | Ituri | extension | Ituri share |
|---|---|---|---|---|
| wk end 2026-10-04 | 487 | 261 | 226 | 0.536 |
| wk end 2026-10-11 | 463 | 245 | 218 | 0.529 |
| wk end 2026-10-18 | 486 | 266 | 220 | 0.547 |
| 2026-10-19..24 (7-d eq.) | 480.7 | 249.4 | 231.3 | 0.519 |
| **2026-10-25..31** | **503** | **234.4** | **268.6** | **0.466** |

**For the first time the extension is larger than Ituri.** Component fits:

```
Ituri      4-week slope -0.01966  endpoint 241.2    5-week slope -0.01324  endpoint 241.2
           7-on-7 ln(234.4/249.4) = -0.0620         4-week mean 248.7
extension  4-week slope +0.06772  endpoint 258.6    5-week slope +0.04052  endpoint 251.6
           7-on-7 ln(268.6/231.3) = +0.1495         4-week mean 234.5
blended levels (0.40/0.40/0.20), rescaled so I0 + E0 = 505.4:  Ituri 248.5, extension 257.0
```

Tshopo's rise (4.6 → 15.1 cases/week) is the other composition change; its cases are
Kisangani-area and Bafwasende, i.e. riverine/interior, not border-facing.

### 2.3 Laboratory throughput and positivity — the argument that changed

```
25-31 Oct : 3 114 samples over 7 days = 444.9/day, 500 positive, positivity 16.06 %
19-24 Oct : 3 063 samples over 6 days = 510.5/day, 422 positive, positivity 13.78 %
            -> throughput -12.8 %/week, positivity +16.5 % relative
            products: 510.5 x 0.1378 = 70.3 cases/day ; 444.9 x 0.1606 = 71.5 cases/day
```

Last week's case for a strongly negative `R_INF_MU` was that a *widening* testing frame was
masking a *falling* yield. This week the configuration is reversed: the frame narrowed and
the yield rose, and the reported count was flat because the two cancelled. A shrinking test
frame with a rising yield is the signature of an **ascertainment-constrained** regime, not of
a decaying epidemic. INSP's report for 31 October names the constraint directly: the Beni
laboratory signals needs in extraction and PCR kits, printer cartridges and sample racks; the
Kisangani laboratory is in pre-stockout of Ebola buffer with two Radione modules out of order
and its solar supply failing in the evening. `R_INF_MU` is therefore softened
**−0.035 → −0.030**, and the case ascertainment random walk is widened **0.022 → 0.025/week**.

### 2.4 The Ituri mortality harmonisation — the dominant new feature

The evidence, all in-repo and all dated:

* INSP sitrep **N°169, reporting day 30 October**: "Cumulative national totals reach 10 414
  confirmed cases and **5 372 confirmed deaths** (case fatality 51.6 %) — totals that
  incorporate a data-harmonisation exercise carried out on **29 October 2026** for Ituri
  Province, affecting **97 % of its health zones** and raising its cumulative death count from
  **3 436 to 3 750**." (`spread_summary.json`; the grid value 5 372 is also recorded in
  `DRC_numerical_data_daily_metadata.json` under `insp_gap_fallbacks`, date 2026-10-30.)
* INSP sitrep **N°170, reporting day 31 October**: 10 467 confirmed cases and **5 103**
  confirmed deaths, case fatality 48.8 % — i.e. the *unharmonised* base.
* Africa CDC's continental brief of **1 November** carries the revision, reporting the
  harmonisation and a national case fatality of **51.6 %**, and states that the mortality
  series published before the revision cannot be compared with those published after it.
* ECDC's 30 October update (web, §1.2) still carries the unharmonised 4 992 at 28 October and
  notes DRC's counts are "under continuous review and harmonisation".

The arithmetic ties out exactly. Pre-harmonisation national cumulative confirmed deaths on
30 October = `5 026 (29 Oct) + 32 (N°169's own count of 32 confirmed deaths on 30 Oct) = 5 058`;
`5 058 + 314 = 5 372`. And `5 058 + 45 (N°170's 45 confirmed deaths on 31 Oct) = 5 103`. So the
harmonised-minus-unharmonised gap at the anchor is **5 372 + 45 − 5 103 = 314 confirmed deaths**
(6.2 % of the cumulative, about 1.2 weeks of current deaths). The Ituri zone tables show the
same one-day appearance and withdrawal — Bunia's entry reads 1 990/686 (29 Oct), **1 873/938**
(30 Oct), 2 007/699 (31 Oct), the 31 October value being a clean continuation of 29 October
(`+17` cases = 9 + 8, `+13` deaths = 6 + 7).

**Only deaths were revised.** The national case total on 30 October (10 414 = 10 351 + 63) is
unrevised, so no case-side harmonisation branch is added.

The model therefore carries a named branch (`P_HARM`, `HARM_STEP`, `HARM_FRAC_*`,
`HARM_BLOCK_P`, `P_HARM_SPLIT`) for the step entering the national confirmed-death series
inside the window. The probability is **0.40**:

* *for* — the exercise is described as carried out, not proposed; it was published once in the
  national grid; Africa CDC has adopted it; and there is an exact precedent on 22 July 2026,
  when integration of the harmonised Ituri and North Kivu databases raised cumulative confirmed
  cases 2 536 → 2 905 (+369) and deaths 1 033 → 1 269 (+236) in a single reporting day and stuck.
* *against* — the 31 October reversion, which the July precedent did not have. INSP published
  the harmonised total and then went back to the unharmonised base the next day.

Size `314 × U(0.60, 1.25)` (mean 290) allows partial integration or a slightly wider revision
once other provinces harmonise; arrival block weights `[0.36, 0.27, 0.21, 0.16]` (sooner is
likelier, because it has already been published once); with probability 0.40 the step is
absorbed over two consecutive reporting weeks 60/40 rather than in a single day.

### 2.5 Surveillance quality (feeds §3.4 and §3.5)

* **Contact follow-up slipped and is still below threshold**: 87.1 % (24 Oct) → 87.2 % (28) →
  **84.5 % (29)** → 85.8 % (30) → **86.6 % (31 Oct)**, 31 621 of 36 517 in the six provinces
  that transmitted, against a 95 % threshold. Worst on 31 Oct: Haut-Uélé **79.4 %** (Boma
  Mangbetu and Wamba 68.8 %), North Kivu **79.3 %** (Beni 66.2 %, Kalunguta 61.9 %), Tshopo
  **73.0 %** — INSP attributing Tshopo's shortfall to a **strike of the health personnel and
  assaults on the teams**. Ituri 94.3 %, Bas-Uélé 100 %. **Nord-Ubangi produced no figure at all.**
* **The epicentre dropped out of the alert table for a whole day**: on **25 October** every one
  of Ituri's alert indicators is carried as "not available" and it transmitted no
  contact-follow-up data — for the province holding 71.7 % of cumulative confirmed cases. It
  returned on 26 October. (Africa CDC notes the national 25 October follow-up rate of 81.6 %
  covers only five provinces and understates the contacts left unseen.)
* **Alert cascade.** Ituri 31 Oct: 1 406 alerts (1 324 living, 82 deaths), 221 validated,
  210 investigated, **112 transferred**, 11 uninvestigated — the largest national gap that day.
  North Kivu carried 100 of 107 uninvestigated nationally on 25 Oct and 86 of 99 on 30 Oct,
  then closed it almost completely on 31 Oct (210 of 211 investigated, 95 transferred), while
  its case-management completeness was only **71 %**.
* **Safe burial / post-mortem swabbing is intermittently failing**: Tshopo carried out **no**
  safe burials on 28 Oct (none of six bodies swabbed) and none on 29 Oct (11 burial alerts),
  attributing it to non-execution of the provincial decree, resuming only on 31 Oct (five
  burials, one swab). Bas-Uélé on 30 Oct transferred **none** of its 20 validated suspects and
  carried out no safe burial. At points of entry on 31 Oct, **none of four intercepted lifeless
  bodies was swabbed** (three in South Kivu).
* **Suspects discharged with no laboratory result**: in Bas-Uélé, 13 of 52 non-cases on 28 Oct
  and **30 of 75** on 29 Oct left the Viadana establishments without biological confirmation
  because their samples were non-compliant.
* **Whole pillars missing**: on 31 Oct Sud-Ubangi and Nord-Ubangi transmitted no alert data at
  all; only five of Haut-Uélé's seven affected health zones transmitted infection-prevention
  data and its security pillar transmitted none; no continuity-of-care data from Haut-Uélé,
  Bas-Uélé or Sud-Ubangi; Tshopo's case-management data are not entered in DHIS2.
* **Access and security deteriorated**: a nurse was **murdered** in Tshopo (reported for
  25 Oct), preventing Bafwasende from transmitting data; a building of the **Bafwasende
  treatment centre was burnt down on 30 October and two confirmed patients escaped**; a hut of
  the **Maboya point of control** (Kalunguta) was burnt in the night of 29–30 Oct; the Butuhe
  point of control has been **closed since 26 September** (five weeks); health staff at Beach
  Bolebole (Haut-Uélé) were threatened on 30 Oct; 22 frontline people interrupted
  post-exposure prophylaxis at Bafwasende on 28 Oct because of insecurity.
* **Point of entry**: 272 771 travellers recorded on 31 Oct with 98 % screened, reporting
  completeness 87.1 % (115 of 132 posts), lowest South Kivu 56 % and Bas-Uélé 64 %.
* **Could not assess**: no seroprevalence survey, no capture–recapture study, no
  excess-mortality estimate, no published reconstruction of the true BDBV curve, and **no
  published reporting triangle** (onset-to-report) for this outbreak. The §3.4 distributions
  are wide by design and the §3.5 delay parameters are inferred from the published cascade,
  not fitted to a triangle.

### 2.6 Interventions inside the forecast window — assessed, and found too small to bend the curve

*Pharmaceutical.* Ervebo remains **compassionate vaccination of frontline providers**, not
ring vaccination of contacts, and it is an EBOV vaccine, not a Bundibugyo-matched one.
As of 31 October: Ituri cumulative **2 448** providers vaccinated (233 that day); North Kivu
**1 000 of a 7 105 Beni sub-target (14.1 %)** with 1 600 of 2 600 doses remaining and the
ultra-cold chain newly installed, against a provincial target of 36 070; **Bas-Uélé's
compassionate vaccination ENDED** at 1 943 of 13 202 (14.7 %) with the ultra-cold-chain units
still not commissioned and field actors unpaid; **Haut-Uélé's provider vaccination is at a
standstill**. The PARTNERS, EBO-PEP, Oracle and TUMAINI trials are reported as continuing,
at the low participant counts recorded in earlier runs. Fewer than ~6 000 providers vaccinated
nationally, in a population-level epidemic running at ~500 confirmed cases a week, cannot move
*national reported counts* by 29 November, so **no pharmaceutical effect is built into the
median path**; the possibility is carried inside the `control_consolidates` branch (38 % of
the 42 % change-point mass, −5.5 %/week on both components).

*Non-pharmaceutical.* Genuinely improving in places — North Kivu's investigation backlog went
from 86 uninvestigated suspects on 30 Oct to one on 31 Oct; point-of-entry transfer and
24-hour investigation both hit 100 % on 31 Oct; decontamination and transit-centre work
continues — but offset by the strike, the arson, the five-week closure of Butuhe, the
laboratory supply gaps and two provinces absent from the alert table. Two opposing effects on
*reported* counts: better isolation lowers transmission while better detection raises
ascertainment. Treated as roughly neutral in the median, with the spread carried by the
change-point branches and the persistent ascertainment random walks.

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-11-03_full.csv` (16 rows)

**Structure.** A two-component model (Ituri; extension = everything else) on a **daily** grid,
because the +1 block is 8 days, because the two components now have opposite drifts, and
because they carry different border exposure (§3.3). For each of 250 000 paths:

```
level      I0 ~ 248.5 x lognormal(0, 0.052)/7    E0 ~ 257.0 x lognormal(0, 0.052)/7  [per DAY]
           (each component's own 4- and 5-window log-linear fit blended 0.40/0.40/0.20 with
            its 4-window mean, then rescaled so I0 + E0 = LEVEL_FIT_C = 505.4/week)
drift      rI ~ N(-0.015, 0.050)/wk   rE ~ N(+0.050, 0.055)/wk     (clipped at |r| <= 0.16)
           r_w = phi*r_{w-1} + (1-phi)*r_inf + N(0, 0.035),  phi ~ U(0.55, 0.85),  w = 1..5
           r_inf ~ N(-0.030, 0.045)/wk  (clipped at |r| <= 0.10)
daily      ln lambda(d) = ln lambda_0 + G((d-0.5)/7), G piecewise linear in the weekly drifts
change pt  P = 0.42 of a sustained additive shift starting at week ~ U(0.3, 3.5):
             control_consolidates  38 %   dI = dE = -0.055/wk
             extension_escalation  40 %   dI = +0.010, dE = +0.075/wk
             ituri_rebound         22 %   dI = +0.080, dE = +0.010/wk
ascertain. shared weekly random walk, sd 0.025/wk, inside the latent REPORTED flow;
           plus a death-specific walk, sd 0.022/wk (post-mortem swab coverage)
deaths     lambda_D(d) = rho_0 x exp(rho_drift*(d-0.5)/7 + ascD) x
                         (0.65*lambda_C(d) + 0.35*lambda_C(d-7))
           rho_0 ~ 0.5221 x lognormal(0, 0.050) ;  rho_drift ~ N(-0.003, 0.016)/wk
blocks     new_k = sum of lambda over its 8 / 7 / 7 / 7 days
observation  x lognormal(0, SIG * sqrt(7/block_len)), SIG_C = 0.100, SIG_D = 0.075
           + horizon immaturity sd [0.010, 0.030, 0.050, 0.070]
           deferral: P = 0.12 that a fraction U(0.04, 0.20) of a block's reports lands in the
                     next block (a transfer); the anchor window gets the same draw as a carry-IN
           dump (cases):  P = 0.055 of a backlog of U(0.10, 0.55) x the block's count
           dump (deaths): P = 0.030 of U(0.05, 0.25) x the block's count  (residual only)
           HARMONISATION (deaths): P = 0.40 of a step 314 x U(0.60, 1.25) landing in block
                     ~ [0.36, 0.27, 0.21, 0.16]; with P = 0.40 split 60/40 over two blocks
```

**Why `W_SAME = 0.65`.** Over 25–31 October the community post-mortem arm ran **175** deaths
and the in-treatment-centre arm **87**, total 262 — community share **0.668** (0.600 the week
before). `W_SAME = 0.65` is the shrunk mean of the two. The model reproduces the split: same-day
component `0.65 × 0.5221 × 505.4 = 171.5/week`, lagged component
`0.35 × 0.5221 × ~497 = 90.8/week`, total **262.3/week** against the observed 262. The
in-centre arm follows the *previous* week's case flow, which is why it is the smoother of the two.

**Resulting medians (the written CSV).**

| horizon | date | block | new cases median [lo90, hi90] | new deaths median [lo90, hi90] | cum cases median | cum deaths median |
|---|---|---|---|---|---|---|
| +1 | 2026-11-08 | 8 d | **580** [474, 710] | **308** [251, 581] | 11 047 | 5 411 |
| +2 | 2026-11-15 | 7 d | **509** [398, 653] | **273** [213, 512] | 11 561 | 5 694 |
| +3 | 2026-11-22 | 7 d | **507** [374, 685] | **271** [200, 485] | 12 073 | 5 992 |
| +4 | 2026-11-29 | 7 d | **504** [342, 737] | **268** [182, 461] | 12 582 | 6 298 |

Excluding the harmonisation branch entirely, the death medians would be **301 / 264 / 262 /
260** and the cumulative medians **5 404 / 5 670 / 5 933 / 6 196**; the branch therefore adds
**+7 / +9 / +9 / +8** to the weekly medians and **+102** to the +4 cumulative median — close to
its mean effect (`0.40 × 290 = 116`), which is the right order for a 40 % event.

**Trace of the median path** (printed by `all_forecast_2026-11-03.py`). With `phi = 0.70`,
`rI0 = −0.015`, `rE0 = +0.050`, `r_inf = −0.030`, the median weekly component drifts are
`rI: −0.0195, −0.0227, −0.0249, −0.0264, −0.0275` and
`rE: +0.0260, +0.0092, −0.0026, −0.0108, −0.0166`. Integrating the daily intensity gives median
latent daily reported case intensities at the block midpoints of
**72.42, 72.53, 72.24, 71.81** per day, i.e. block latents of
`8 × 72.42 = 579.4`, `7 × 72.53 = 507.7`, `7 × 72.24 = 505.7`, `7 × 71.81 = 502.7`. The written
medians (580, 509, 507, 504) sit a few cases above because the anchor-window deferral carries
in at +1 and the backlog dump adds ~0.3 % to the median. In rate terms the forecast is
**72.5 cases/day at +1 falling to 72.0/day at +4, about −0.7 % over four weeks** — flat,
deliberately, because the short reads now say flat, the two-week read says up and the
four-week read says zero. Deaths follow mechanically through the 65/35 lagged mixture and
`rho_drift`, plus the harmonisation branch.

**New vs cumulative.** Every path carries `cum_k = anchor + Σ_{j≤k} new_j`, so the cumulative
quantiles are read off the same joint distribution and do **not** equal the sum of the `new`
quantiles. At +1 alone the two coincide exactly at every level:
`10 467 + 474 = 10 941` (lo90) … `10 467 + 710 = 11 177` (hi90), and
`5 103 + 251 = 5 354` … `5 103 + 581 = 5 684`. The validator asserts this at all 19 levels and
asserts the cumulative quantiles are ≥ anchor and non-decreasing across horizons.

**How the interval width changes.** For **cases** the 90 % width is **236 → 255 → 311 → 395**,
and per day (the like-for-like comparison given the 8-day +1 block) **29.5 → 36.4 → 44.4 →
56.4** — monotone on both bases, both asserted. At +1 almost all of it is one-block reporting
noise (`0.100 × sqrt(7/8) = 0.094`) and level uncertainty (0.052). From +2 onward five terms
accumulate: the random walk on the drift (0.035/wk), the spread of `r_inf` (0.045), the
ascertainment walk (0.025/wk), the change-point branches (±5.5–8 %/week compounding over the
remaining weeks), and the immaturity term (0.010 → 0.070).

For **deaths** the raw 90 % width is **330 → 299 → 285 → 279**, i.e. it *narrows*. That is not
a modelling error: a discrete one-off of mean 290 sits in the upper tail of every block, and it
is largest at +1 because the arrival-block weights are front-loaded and because an 8-day block
has the smallest multiplicative noise to dilute it. The right diagnostics are (i) the width
**excluding** the harmonisation branch, **113 → 121 → 151 → 194** (per day 14.1 → 17.3 → 21.6
→ 27.7), which is monotone, and (ii) the **lower** half-width `median − lo90`,
**57 → 60 → 71 → 86** (per day 7.1 → 8.6 → 10.1 → 12.3), which is also monotone and is what the
validator asserts. The visible kink in the written deaths rows — at +1, `hi60 = 357`,
`hi70 = 395`, `hi80 = 498`, `hi90 = 581` — is exactly where the harmonisation branch begins
(it occupies the top `0.40 × 0.36 = 14.4 %` of the +1 distribution).

**Backlog / truncation artifacts watched.** (i) the **29 October Ituri mortality
harmonisation**, modelled explicitly (§2.4); (ii) the 25 October Ituri alert blackout, which
affected the *alert* table, not the case/death grid (Ituri still reported 32 confirmations
that day), so it informs §3.5's administrative arm rather than §3.1; (iii) the 500-vs-503
narrative/cumulative gap, handled by deferring to the cumulative series; (iv) the 22 July
harmonisation, which remains the empirical basis for `P_DUMP_C = 0.055, U(0.10, 0.55)`; (v)
Tshopo's two-day burial stoppage, which shifts deaths later rather than removing them.

### 3.2 Turning points — `forecasts/all/turning_points/2026-11-03_full.csv` (40 rows)

**Current dynamics, both metrics, on the new-count curves (never the cumulative).**

*Cases.* Weekly new confirmed (anchor-aligned) **477 → 434 → 477 → 509 → 503**. 7-on-7
×0.988 (**−1.19 %/week**), 14-on-14 ×1.108 over two weeks (**+5.26 %/week**), 28-on-28 ×0.991
over four weeks (**−0.22 %/week**); 5-week log-linear slope **+2.66 %/week**, 4-week **+5.08 %**,
8-week **−0.40 %**. Doubling time on the 14-on-14 read **13.2 weeks**; halving time on the
28-on-28 read **315 weeks** — slow drift either way, no decisive doubling or halving.
**Rt proxy at the model's anchor rate 1.040.** The two components pull apart: Ituri's own
7-on-7 is **−0.062/week (−6.0 %)** and the extension's **+0.150/week (+16.1 %)**.

*Deaths.* Weekly new confirmed **213 → 222 → 225 → 280 → 262**. 7-on-7 ×0.936
(**−6.65 %/week**), 14-on-14 ×1.213 over two weeks (**+9.64 %/week**), 28-on-28 ×1.053
(**+1.30 %/week**); 5-week slope **+6.46 %/week**, 4-week **+7.16 %**, 8-week **+0.63 %**. The
death curve stays structurally smoother than the case curve over long windows because 67 % of
confirmed deaths are post-mortem-swab confirmations moving with the **same** day's case flow
and 33 % are in-centre deaths following the flow about a week earlier (the model's
`W_SAME = 0.65` mixture); the 280 → 262 move is the mean reversion the model expected, and the
ratio returned to 0.521 against `RHO0 = 0.5204`. Each metric's regime is read off its own series.

**Derivation from the Numbers distribution.** Nothing is set by hand. For every one of the
same 250 000 paths, the geometric-mean weekly net log change at the **endpoint** of +k is taken
on that metric's own latent **reported** intensity,

```
lg = ln( flow_k / flow_0 ) / (days_from_anchor_k / 7),     flow = 7 x lambda(d)
```

with `flow_0` the model's own anchor-day reported intensity (`7 × λ(0)` — 505.4 cases/week and
263.9 deaths/week), **not** the raw last observed week. §0.2 shows why: scoring last week's
deaths call against the raw 280 would have mislabelled ordinary mean reversion as a regime
change. The reference regime `C` is that path's own current rate, computed from the same
arrays as `ln(flow_0 / flow_{−7})` — which equals the path's exposure-weighted `r0` for cases
(mean +0.0164) and `r0 + rho_drift` for deaths (mean +0.0125).

The intensity used includes the **persistent** ascertainment random walks, so a sustained
reporting change can move the regime; it excludes one-block observation noise and the
**one-off harmonisation step**, because a level shift in one reported week is not a change in
the dynamics of the new-case curve, and the spec classifies on the *net change at the endpoint*
(an up-then-down path is a plateau). This is the judgement call; it is the same one the scored
2026-10-27 run made.

Classification with `TP_DELTA = 0.045` (±4.5 %/week, about ±18 % over four weeks):

```
continued_trend : |lg - C| <= TP_DELTA                   (the current regime persists)
plateau         : otherwise and |lg| <= TP_DELTA         (net near-zero, but a change of regime)
peak_decline    : otherwise and lg < C                   (decisive net downward turn)
reacceleration  : otherwise and lg > C                   (decisive net upward turn)
```

Path weights are summed; the median is never classified on its own.

**Written probabilities.**

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.73 | **0.27** | 0.14 | 0.08 | 0.05 |
| cases | +2 | 0.70 | **0.30** | 0.16 | 0.09 | 0.05 |
| cases | +3 | 0.63 | **0.37** | 0.18 | 0.13 | 0.06 |
| cases | +4 | 0.58 | **0.42** | 0.18 | 0.16 | 0.08 |
| deaths | +1 | 0.83 | **0.17** | 0.09 | 0.05 | 0.03 |
| deaths | +2 | 0.76 | **0.24** | 0.13 | 0.07 | 0.04 |
| deaths | +3 | 0.70 | **0.30** | 0.15 | 0.10 | 0.05 |
| deaths | +4 | 0.63 | **0.37** | 0.17 | 0.14 | 0.06 |

Reading. The most likely single outcome at every horizon is that the current, barely-growing
regime persists, and that probability erodes with the horizon as the drift relaxes toward
`r_inf = −0.030` and the change-point branches bite. The `plateau` band is narrower than last
week — with `C ≈ +0.016` and `TP_DELTA = 0.045`, `continued_trend` covers
`lg ∈ [−0.029, +0.061]` and `plateau` only the sliver `lg ∈ [−0.045, −0.029]` — which is the
correct structural consequence of the current regime *already being* close to a plateau: a
net-zero endpoint is then almost the same event as the current regime persisting, and calling
it a substantial change would be wrong. Substantial-change mass is weighted about **2:1 toward
the downside** (`peak_decline` plus the part of `plateau` reached from above) because `r_inf`
is negative and `control_consolidates` is the largest change-point branch, but less lopsidedly
than last week because `extension_escalation` was re-weighted up (38 % → 40 %) on North Kivu's
202 → 229 and Tshopo's 4.6 → 15.1. Deaths show less change probability at short horizons purely
because the 65/35 lagged mixture damps one week of case movement to `0.65 × (r_1 − r_0)`; by +4
the two metrics converge (0.42 vs 0.37). The probabilities are point-in-time and need not be
monotone. `continued_trend + any_substantial_change = 1` and
`any_substantial_change = plateau + peak_decline + reacceleration` hold exactly on the written
2-dp values, by construction and by assertion.

### 3.3 Spillover — `forecasts/all/spread/2026-11-03_full.csv` (80 rows)

**The calibration, and why it moved back down.** The anchor hazard is an explicit weighted
mixture of two posteriors, as last week, but both strands have moved down.

*(A) The zero-count record.* There have been **zero confirmed BDBV cases in any of DRC's nine
land neighbours** since Uganda's last case with onset 2026-06-21; Uganda's outbreak was
declared over on 27 August (20 confirmed, 2 deaths, 15 imported + 5 local;
`data/processed/uganda/`). That is **18.9 calendar weeks** (2026-06-22 … 2026-10-31), whose
exposure-weighted length — each elapsed week counted in proportion to that week's DRC confirmed
cases divided by the anchor week's 503 — is **18.74 anchor-equivalent weeks** (16.71 last week).
A lognormal prior on the all-neighbour weekly hazard with median 0.10 and 90 % CI [0.02, 0.40]
(which brackets WHO's "high" risk for bordering countries) updated by the Poisson-zero
likelihood `exp(−18.74 λ)` gives

```
posterior mean  lambda_A = 0.0540 / week      (0.0601 last week)
```

*(B) The export channel.* Two BDBV-infectious travellers are documented to have been
physically present in **Uganda**, a land neighbour: the Kenya index (overland Beni → Kampala
on 2 October, Entebbe → Nairobi on 3 October, confirmed and died 5 October in Nairobi) and the
Nigeria index (a 42-year-old woman of Ugandan origin resident in Abuja who travelled to Uganda
on 19 September and returned to Nigeria on 3 October, onset 7 October, confirmed 20 October).
Both were detected only *after* leaving the neighbour, so neither is an imported case reported
*in* Uganda — the event this deliverable prices — but they bound the rate at which infectious
people are in a land neighbour. **No further documented presence has occurred in the four
weeks since**, so the estimator is updated mechanically: 2 presences over the 8 weeks
2026-09-06 … 2026-10-31 = **0.25/week** (0.50/week last week).

```
lambda_B = 0.25 x 0.25 x 1.10 = 0.0688 / week
LAM_ANY_TARGET = 0.58 x 0.0540 + 0.42 x 0.0688 = 0.0602 / week
```

The 58/42 weight (60/40 last week) shifts slightly toward the export channel because the
zero-count strand and the export strand have converged; the zero-count record remains the
longer and more direct evidence about the exact event priced.
`P(≥1 neighbour importation within 4 weeks) = 1 − exp(−4 × 0.0602) = 0.214` before the frailty;
the simulation returns **0.213**.

*What else moved, in both directions.*

* **Down.** Kenya's cluster is closed: nine confirmed, two deaths, all eight secondary cases
  were already in quarantine when they developed symptoms, no new confirmed case in any 24-hour
  period up to the Kenyan situation of 1 November, seven patients clinically stable. Nigeria
  produced **zero** secondary cases: symptomatic contacts in isolation all tested negative, of
  18 samples only the index was positive, and the index and her spouse were **medically
  evacuated to Switzerland on 26 October**, removing the only known infectious person in the
  region from it.
* **Up.** **North Kivu**, whose Beni–Mutwanga–Kasindi/Mpondwe corridor is the busiest Ugandan
  crossing, grew 201.6 → 229.4 cases/week and now carries ~46 % of the national total. Border
  screening on the DRC side degraded: **Butuhe closed since 26 September**, a hut of the
  **Maboya point of control burnt** in the night of 29–30 October, and INSP reports that North
  Kivu's alert cells do not take charge in time of alerts escalated from the points of control.
* **Ambiguous, and the single largest unresolved driver.** Genome sequencing shows Nigeria's
  index virus is **almost identical to the Kenyan index's apart from one base-pair change**,
  which Africa CDC reads as "a similar virus, mutual infection or a common source", with the
  travel route and main source of infection still being established. Both travellers were in
  Uganda in the first days of October. If there was a common source in Uganda, undetected
  Ugandan transmission occurred — which raises the true hazard but *lowers* the probability
  that such an event is **officially confirmed in that neighbour**, which is what this
  deliverable prices. The two effects roughly cancel; they are carried in the frailty spread
  rather than in the level.

**Allocation across neighbours.** An exposure index `E_i = (Σ_p w_{i,p} · n_p) × m_i`, where
`n_p` is the province's four-week average weekly confirmed cases **plus an undetected-incidence
floor of 3.0 cases/week for every affected province** (South Kivu, whose provincial episode is
closed, gets half), `w` the corridor weight and `m_i` a detection-and-connectivity multiplier.
Effective province flows: **Ituri 251.7, North Kivu 199.6, Haut-Uélé 27.0, Tshopo 10.2,
Bas-Uélé 3.5, the Ubangis 4.0, South Kivu 1.5** cases/week.

| neighbour | corridor weights | m | E | share ∝ E^0.75 | λ/week | Ituri share s | q |
|---|---|---|---|---|---|---|---|
| Uganda | Ituri .62, N.Kivu .80, H-Uélé .25, Tshopo .05 | 1.00 | 323.0 | 0.610 | **0.0367** | 0.48 | 0.42 |
| South Sudan | Ituri .25, H-Uélé .65, B-Uélé .35, Tshopo .02 | 0.85 | 69.6 | 0.193 | 0.0116 | 0.77 | 0.52 |
| Rwanda | N.Kivu .10, Ituri .03, S.Kivu .25 | 0.75 | 20.9 | 0.078 | 0.0047 | 0.27 | 0.24 |
| Central African Rep. | Ubangis .85, B-Uélé .60, H-Uélé .10, Tshopo .03 | 0.95 | 8.1 | 0.038 | 0.0023 | 0.00 | 0.52 |
| Burundi | S.Kivu .35, N.Kivu .05 | 0.70 | 7.4 | 0.036 | 0.0022 | 0.00 | 0.42 |
| Tanzania | N.Kivu .02, S.Kivu .05 | 0.60 | 2.4 | 0.016 | 0.0009 | 0.00 | 0.38 |
| Rep. of the Congo | Ubangis .45, Tshopo .10 | 0.85 | 2.4 | 0.015 | 0.0009 | 0.00 | 0.42 |
| Zambia | N.Kivu .010 | 0.55 | 1.1 | 0.009 | 0.0005 | 0.00 | 0.33 |
| Angola | Ituri .002, N.Kivu .002 | 0.55 | 0.5 | 0.005 | 0.0003 | 0.56 | 0.33 |

`EXPO_POW = 0.75` deliberately **flattens** the allocation — a raw proportional split would put
~75 % of the risk on Uganda, and the corridor weights are the least evidenced part of the model.
**Uganda's** weights are unchanged from last week (the Kasindi corridor evidence and both
October exports having transited Uganda still hold), and Uganda's four-week imported
probability is **0.137**, not the ~0.21 a raw share would give, because of the 18.7-week zero
record and a formally closed Ugandan outbreak with heightened vigilance. **South Sudan** keeps
second place for the Aru–Aba and Haut-Uélé (Dungu/Faradje/Watsa) corridors, in line with the
published study's *ranking* but far below its level. **CAR** is held up by the undetected floor
and by Nord-Ubangi, whose Yakoma health zone became the 67th affected health zone on
28 October with three confirmed cases. **Rwanda** has excellent detection and no active health
zone near its border. **Tanzania, Zambia, Angola** have no affected province on their side.

**Link to the DRC trajectory (§3.1 / §3.2).** Each neighbour's *daily* hazard is scaled by
`[s_i · (λ_I(d)/λ_I(0)) + (1−s_i) · (λ_E(d)/λ_E(0))]^0.90`, taken from the **same 250 000
paths**, with `s_i` the Ituri share of that neighbour's exposure. So a path on which the
extension escalates raises CAR, RoC, Burundi, Tanzania and Zambia most (their `s_i = 0`) and
Uganda about half as much (`s_i = 0.48`), while an Ituri rebound raises **South Sudan** most
(`s_i = 0.77`). Because the Numbers medians are near flat, this multiplier is ≈1 at the median
and matters in the tails. Compared with last week, Uganda's `s_i` fell 0.50 → 0.48 and South
Sudan's rose 0.76 → 0.77, following the Ituri/extension composition shift of §2.2.

**Local transmission.** Modelled as a delayed thinning of the importation hazard: only hazard
that has matured **`LOCAL_LAG_D = 11` days** can produce a confirmed local case, and it does so
with probability `q_i`. Because `d_1 = 8 < 11`, `local_transmission` is **0.000 at +1 for every
neighbour**, and `HL ≤ H` is asserted on every path, so `local ≤ imported` holds by
construction. The `q_i` are trimmed ~7 % from last week (Uganda 0.45 → 0.42, South Sudan and
CAR 0.55 → 0.52, RoC/Burundi 0.45 → 0.42, Tanzania 0.40 → 0.38, Zambia/Angola 0.35 → 0.33,
Rwanda 0.25 → 0.24): the empirical record is now **two** importations producing **one** cluster
of eight secondary cases (Kenya, all pre-recognition) and **one** with zero secondary cases
despite a 13-day onset-to-confirmation interval and 62 contacts (Nigeria).

**`ANY_NEIGHBOUR` dependence assumption.** Not independence. The nine hazards share a
multiplicative lognormal frailty `M` (log sd 0.55, the posterior spread on the overall hazard)
plus an independent per-neighbour factor (log sd 0.30), and `ANY = E[1 − exp(−Σ_i Λ_i)]` over
the draws. Justification: the nine hazards are driven by one DRC epidemic, one regional
mobility field and one shared set of control measures, so they move together; the frailty
pushes `ANY` **below** the independence value and toward `max_i p_i`. The bound
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` holds at every horizon — at +4, `0.137 ≤ 0.213 ≤ 0.233` for
imported and `0.039 ≤ 0.063 ≤ 0.064` for local. (Because the individual probabilities are
written to 3 dp, rounding nine of them can push the written sum past an exactly computed `ANY`;
the script rounds first and then re-imposes the bound on the **written** values, adjusting only
the `ANY` row and by at most one unit in the last place.)

**Written probabilities (cumulative, non-decreasing).**

| neighbour | imported +1 | +2 | +3 | **+4** | local +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| Uganda | 0.041 | 0.075 | 0.107 | **0.137** | 0.000 | 0.009 | 0.024 | **0.039** |
| South Sudan | 0.013 | 0.024 | 0.035 | **0.046** | 0.000 | 0.003 | 0.009 | **0.015** |
| Rwanda | 0.005 | 0.010 | 0.015 | **0.020** | 0.000 | 0.001 | 0.002 | **0.003** |
| Central African Republic | 0.003 | 0.005 | 0.007 | **0.010** | 0.000 | 0.001 | 0.002 | **0.003** |
| Burundi | 0.002 | 0.005 | 0.007 | **0.009** | 0.000 | 0.001 | 0.001 | **0.002** |
| Republic of the Congo | 0.001 | 0.002 | 0.003 | **0.004** | 0.000 | 0.000 | 0.001 | **0.001** |
| Tanzania | 0.001 | 0.002 | 0.003 | **0.004** | 0.000 | 0.000 | 0.001 | **0.001** |
| Zambia | 0.001 | 0.001 | 0.002 | **0.002** | 0.000 | 0.000 | 0.000 | **0.000** |
| Angola | 0.000 | 0.001 | 0.001 | **0.001** | 0.000 | 0.000 | 0.000 | **0.000** |
| **ANY_NEIGHBOUR** | **0.066** | **0.119** | **0.168** | **0.213** | **0.000** | **0.015** | **0.039** | **0.063** |

**Drivers I could not assess.** Whether the **Nigeria index was infected in Uganda or shared a
source with the Kenya index** — still under investigation, and the single largest unresolved
driver; informal crossing volumes (the monitored counts, 272 771 travellers on 31 October,
cover formal points only, and completeness was 87.1 % of posts); each neighbour's current
testing capacity and time-to-confirmation for a suspected viral haemorrhagic fever case;
whether any neighbour currently has a suspect under investigation; whether the **nine listed
Kenyan contacts who travelled out of Kenya** have all been traced; and the practical effect of
the cross-border ministerial commitments. These are why the frailty spread is kept at 0.55
rather than narrowed to the Poisson-zero posterior alone.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-11-03_full.csv` (6 rows)

**One reporting-rate distribution per metric, triangulated, then three monotone transforms.**
The triangulation is anchored on the arithmetic linking the two metrics:
`CFR_observed = CFR_true × rho_D / rho_C`, where `rho` is "ever reported as confirmed ÷ true".

`CFR_OBS = 0.518` with a 3.0 % coefficient of variation. The reads it sits among:
cumulative as published `5 103/10 467 = 0.4875`; **cumulative including the pending Ituri
harmonisation `5 417/10 467 = 0.5175`**; 28-day `989/1 923 = 0.5143`; 28-day with a 7-day case
lag `989/1 897 = 0.5213`; 14-day `542/1 012 = 0.5356`; Africa CDC's published harmonised
national case fatality **51.6 %**. The move up from last week's 0.498 is driven entirely by
§2.4: the spec puts *pending* reports in late reporting, not underreporting, so the "ever
reported" death count must include the 314 that INSP has already published once.

Priors, both logit-normal:

* `CFR_true` (share of **all** true infections that die): median **0.408**, σ 0.255 → 90 % CI
  ≈ [0.30, 0.52]. Published BDBV case fatality for confirmed cases sits in the 0.25–0.40 band;
  this outbreak's confirmed CFR is 0.49–0.52 with late presentation, incomplete transfer of
  validated suspects and **66.8 %** of confirmed deaths found in the community — so a true CFR
  toward the top of the historical band is appropriate, but it must be **below** the observed
  confirmed CFR, because unreported infections are biased toward survivors.
* `rho_D` (deaths ever confirmed ÷ true deaths): median **0.648**, σ 0.470 → 90 % CI ≈
  [0.46, 0.80]. Held essentially at last week's 0.645. Upward: post-mortem swabbing is finding
  two thirds of confirmed deaths, and the harmonisation shows that deaths missed at the time
  do eventually get captured. Downward: Tshopo carried out **no** safe burial or swab on 28–29
  October; **none of four intercepted bodies was swabbed** at points of entry on 31 October;
  Bas-Uélé performed no safe burial on 30 October; Sud-Ubangi and Nord-Ubangi transmitted no
  alert data at all on 31 October.
* `rho_C` is then **derived**: `rho_C = rho_D × CFR_true / CFR_obs`, clipped to (0.02, 1].
  Median `0.648 × 0.408 / 0.518 = 0.5104`; the simulated median is **0.502** (the clip and the
  logit-normal skew pull it a little lower).

Cross-checks that were *not* used to fit but must be consistent with `rho_C ≈ 0.50`: national
positivity 16.06 % on a *falling* 444.9 samples/day with named laboratory supply gaps;
30 of 75 Bas-Uélé patients discharged without biological confirmation on 29 October; the
epicentre's alert table absent for a whole day (25 October); contact follow-up 86.6 % nationally
but 61.9 % at Kalunguta and 66.2 % at Beni; ECDC's published judgement that the DRC outbreak
"is likely larger than currently reported, given gaps in epidemiological information and
limited contact follow-up"; and BlueDot's independent June estimate of a reporting rate near
0.5. All point to roughly half of true cases being confirmed.

**Written values.**

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.329 | **0.502** | 0.700 |
| cases | underreporting_rate | 0.300 | **0.498** | 0.671 |
| cases | underreporting_factor | 1.43 | **1.99** | 3.04 |
| deaths | reporting_rate | 0.459 | **0.648** | 0.799 |
| deaths | underreporting_rate | 0.201 | **0.352** | 0.541 |
| deaths | underreporting_factor | 1.25 | **1.54** | 2.18 |

The three quantities are monotone transforms of the one distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`, so
medians map to medians (`1 − 0.502 = 0.498`, `1/0.502 = 1.99`) and bounds swap sides
(`underreporting_rate` lo90 `= 1 − 0.700 = 0.300`; `underreporting_factor` lo90
`= 1/0.700 = 1.43`). The validator checks all 19 levels for both metrics.

Against 2026-10-27 (cases 0.516, deaths 0.645), **case ascertainment is judged to have fallen
slightly again** (0.516 → 0.502) while death ascertainment is flat. That is what the identity
demands when the observed CFR rises on an ever-reported basis while death ascertainment does
not: more of the detection is happening *at death*, and the community share of confirmed deaths
rising 60.0 % → 66.8 % is the direct evidence for it.

**Reports still pending are deliberately excluded here** — they are §3.5, and the Ituri
harmonisation's 314 deaths are the clearest example of a pending report that is *not*
underreporting.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-11-03_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-11-01` (i.e. **2026-10-26 … 2026-11-01**), restricted to those that
will **eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF (no member-level sampling),
following the right-truncation construction in the cited methods literature:

```
cases   34.8 % of the cohort  ~ Gamma(mean 10.5 d, sd 4.5)   onset -> death -> post-mortem swab
                                 (= 175 post-mortem-confirmed deaths / 503 cases, 25-31 Oct)
        65.2 %                ~ Gamma(mean  4.2 d, sd 3.0)   onset -> alert -> validation ->
                                 investigation -> transfer -> laboratory -> sitrep
deaths  66.8 % (community)    ~ Gamma(mean  2.9 d, sd 2.6)   death -> swab -> result -> sitrep
        33.2 % (in-centre)    ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm    ~ Gamma(mean 14 d, sd 9)       8.5 % of cases, 10.0 % of deaths
scenario spread   mean delay x lognormal(0, 0.33) for cases / 0.35 for deaths, and with
                  probability 0.22 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven days of the cohort; a case with onset on day d has 6-d days of
          reporting time before 2026-11-01
```

The administrative arm is raised for cases (0.08 → **0.085**) and, separately, for deaths
(0.08 → **0.10**). The evidence is dated and specific: the **epicentre's entire alert table was
"not available" on 25 October**; Sud-Ubangi and Nord-Ubangi transmitted no alert data on
31 October; Haut-Uélé transmitted neither case-management nor psychosocial data on 29 October
and no security or continuity-of-care data on 31 October; Tshopo's case-management data are not
entered in DHIS2 and the Bafwasende health zone could not transmit at all after a nurse was
killed; North Kivu's case-management completeness was 71 %. The deaths arm is raised further
than the cases arm because the Ituri harmonisation is direct proof that the death-reporting
tail reaches months, not weeks. `P_DRAG` is raised 0.19 → **0.22** for the same reasons.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
one of the 120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then taken per
quantity, so the identities hold only approximately for the medians — for cases
`0.477 + 0.206 + 0.058 + 0.014 + 0.007 = 0.762` against a median `unreported_this_week` of
**0.765**; for deaths `0.350 + 0.053 + 0.020 + 0.010 + 0.007 = 0.440` against **0.440**. At
every quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`,
which the validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.765** | 0.477 | 0.206 | 0.058 | 0.014 | 0.286 | 0.079 | 0.021 | **0.007** |
| deaths | **0.440** | 0.350 | 0.053 | 0.020 | 0.010 | 0.090 | 0.037 | 0.017 | **0.007** |

Reading: of the cases with onset 26 October – 1 November that will ever be confirmed, only
about **23.5 %** had been reported by 1 November; roughly half arrive in the week to
8 November and another 21 % in the week to 15 November, leaving **0.7 % still to arrive after
four weeks**. Cases are essentially as truncated as last week (0.761 → 0.765). The **death
cohort is more truncated than last week** (0.408 → 0.440), for two documented reasons: the
community arm grew from 60.0 % to 66.8 % of confirmed deaths and a community death must wait
for its swab result, whereas an in-centre death is reported almost immediately; and the
administrative arm was raised to 10 %.

*Signals I could not assess:* INSP publishes no onset-date or date-of-death distribution, so
the delay parameters are inferred from the structure of the cascade (alert → verification →
validation → investigation → transfer → laboratory → sitrep, whose daily completion rates *are*
published) rather than fitted to an observed reporting triangle; there is no published revision
history of the cumulative series from which to measure backfill directly — the 30-October
harmonisation is the single best observation of the tail, and it is a months-long historical
backlog belonging to far earlier cohorts, so it informs the *shape* of the administrative arm
but cannot calibrate this cohort's delay; and the 25 October Ituri alert blackout is a
reporting-day hole, not cohort delay, so it informs the administrative arm rather than the main
delay distribution.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** Identical object: the same 250 000 paths, the same latent daily
intensities, the same `r0`. The regime probabilities are path weights, not a classification of
the median. Consistency check: the median case path moves from 72.42 to 71.81 cases/day over the
four block midpoints, about **−0.27 %/week** — comfortably inside ±`TP_DELTA` of its own
`C ≈ +0.016`, so the modal regime must be `continued_trend`, and it is (0.58–0.73). And
`peak_decline` for cases (0.08 → 0.16) is roughly the mass below `lo50` at +4 translated into a
*sustained-rate* statement: `lo50 = 430` at +4 is −14.9 % on the anchor level of 505.4, i.e.
−3.9 %/week, just inside the −4.5 % threshold — so `peak_decline` at +4 should sit a little under
0.25 once the share of that mass arising from one-off reporting noise rather than a rate change
is removed. 0.16 is consistent.

**Numbers ↔ underreporting.** The Numbers forecast **reported** confirmed counts, so
ascertainment enters them only as *change* over the window, through the persistent
reporting-intensity random walks (`ASC_SIG = 0.025/week` on cases, `ASC_D_SIG = 0.022/week` on
deaths). **The forecast assumes broadly stable ascertainment**: the median reporting rates of
0.502 (cases) and 0.648 (deaths) are taken to apply at the anchor and at every horizon, with no
drift in the median. That is a judgement and it is the main way these two deliverables could be
wrong together — laboratory throughput has just fallen 12.8 % in a week with named supply gaps,
and if that continued the reported counts would come in below the medians while the true
reporting rate fell. The random walk puts a 90 % band of roughly ±8 % on the four-week
ascertainment change, which is the honest size of that risk. The reported death-to-case
relationship is kept consistent with the *different* ascertainment of the two metrics:
`RHO0 = 0.5221` is a **reported** ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.518 × 0.502 / 0.648 = 0.401` — inside the §3.4 prior
(median 0.408) by construction, because `rho_C` was derived from that identity. So the Numbers'
implied true CFR and the underreporting nowcast's are the same number. The written Numbers
medians imply a reported death-to-case ratio of **0.531, 0.536, 0.535, 0.532** across +1..+4
(the harmonisation branch lifting it ~2 % above `RHO0 = 0.5221`), against an observed 0.521
last week and 0.514 over four weeks — i.e. the forecast keeps the two metrics in the same
relationship the series shows, with a small documented upward tilt from the pending revision.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share
that never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true**
cases and deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.358 | 0.462 | 0.491 | **0.498** | 0.502 |
| deaths | 0.590 | 0.624 | 0.637 | **0.643** | 0.648 |

Both converge from below on their §3.4 reporting rates and never exceed them, as they must. The
+4 shortfalls (0.004 and 0.005) are the recoverable reports still outstanding after four weeks.
The cases curve starts far lower (0.358 at +1) than the deaths curve (0.590) — the correct
signature of a cohort in which the death increasingly *is* the detection event. The deaths curve
starts lower than last week (0.598 → 0.590) because the community arm grew, which is the same
fact that raised `W_SAME` in §3.1. The Ituri harmonisation sits squarely on the §3.5 side of
this partition: 314 deaths that were *not* reported as confirmed at the time and *will* be, i.e.
late reports from cohorts months earlier — which is precisely why §3.4's `CFR_OBS` was raised to
include them rather than treating them as never-reported.

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a near-flat
epidemic and a stable delay distribution, the backfill flowing *into* each forecast block from
earlier onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor:
`505.4 / 0.502 ≈ 1 007` true onsets/week, whose eventually-confirmed part is
`1 007 × 0.502 = 505`. This is why §3.1 does **not** add a backfill ramp on top of the latent
flow. Three deviations from steady state are modelled explicitly and only there:
`P_DEFER = 0.12` (a block's reports slipping forward — a transfer, leaving the cumulative
coherent), `P_DUMP_C = 0.055` / `P_DUMP_D = 0.030` (a generic backlog, which genuinely adds), and
the **Ituri harmonisation** (`P_HARM = 0.40`), which is the one deviation that is named,
quantified and dated. Reading the recent series in this light: the 2026-10-10 dip to 434 has now
been followed by 477, 509 and 503, so the three weeks together sit on the blended level and the
dip is confirmed as reporting, not epidemiology — which is why the blended level (505.4) is above
the four-week mean (480.75). The 280-death week of 24 October is likewise now confirmed as
partly noise: it reverted to 262 and the ratio returned to 0.521, exactly as the 60/40 split
assumed last week (60 % of the jump carried into the level, the rest left as regression to the
mean inside a widened interval).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily
hazard is scaled by the simulated Ituri and extension trajectories with its own Ituri share, so
the DRC trajectory in §3.1 and the regimes in §3.2 propagate directly: on
`extension_escalation` paths (North Kivu, Haut-Uélé, Tshopo, the Ubangis) the CAR, RoC, Burundi,
Tanzania and Zambia hazards rise and Uganda's rises about half as much; on `ituri_rebound` paths
South Sudan rises most. Because the Numbers medians are near flat, those multipliers are ≈1 at
the median. Consistency of the hotspot read with §2.2: the four exposure terms that matter
(Ituri 251.7, North Kivu 199.6, Haut-Uélé 27.0, Tshopo 10.2 effective cases/week) are exactly
the four provinces INSP reports with daily confirmations throughout 25–31 October, and the
provinces whose relative weight rose this week — **North Kivu** (201.6 → 229.4 cases/week,
41.9 % → 45.6 % of the national total) and **Tshopo** (4.6 → 15.1) — are the ones driving
Uganda's Beni–Kasindi corridor and, through the Kisangani river axis, the interior spread that
does *not* point at a border. The turning-point mass is likewise shared: the 40 %
`extension_escalation` branch that raises `any_substantial_change` for cases at +3/+4 is the
same branch that raises CAR's, RoC's and Burundi's importation hazards in the tails.

---

## 5. Self-check

`validate_2026-11-03.py` re-reads the five written CSVs and asserts, in **4 382 checks**:

* every header matches the specification exactly, character for character;
* row counts **16 / 40 / 80 / 6 / 18**;
* the anchor in the CSVs equals the latest value in `DRC_numerical_data_daily.csv`
  (**10 467 / 5 103 on 2026-10-31**); every horizon is a Sunday; `days_from_anchor` equals the
  actual day difference; `current_week_ending` is the latest Sunday on or before `forecast_date`;
* `forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date` are **identical across all
  three horizon-bearing CSVs** and equal `{2026-11-03, 2026-10-31, (8,15,22,29),
  (11-08, 11-15, 11-22, 11-29)}`; `current_week_ending = 2026-11-01` throughout §3.5 and each
  `horizon_week_ending` equals the corresponding `horizon_date`;
* interval ordering `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` in every quantile row of
  Numbers, Underreporting and Late reporting;
* **Numbers**: non-negative integers; cumulative ≥ anchor and non-decreasing across horizons at
  every quantile; `+1` cumulative `=` anchor `+` `+1` new at all 19 levels for both metrics; the
  90 % width of `new cases` strictly widens with the horizon, both raw and **per day**; for
  deaths the **lower** half-width (`median − lo90`) widens per day, the raw width being
  dominated by the discrete harmonisation branch as explained in §3.1;
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` for all 8 metric × horizon
  cells; probabilities in [0,1] written to exactly 2 dp;
* **Spillover**: 3 dp; non-decreasing in the horizon for all 10 rows × 2 events;
  `local_transmission ≤ imported_case` in all 80 cells; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all 4 horizons for both events; the neighbour set is exactly DRC's nine land neighbours plus
  `ANY_NEIGHBOUR`;
* **Underreporting**: `underreporting_rate[i] = 1 − reporting_rate[18−i]` and
  `underreporting_factor[i] = 1/reporting_rate[18−i]` at all 19 levels for both metrics, within
  the published rounding; `reporting_rate ∈ (0,1]`; 3 dp for rates, 2 dp for the factor;
* **Late reporting**: fractions in [0,1] to 3 dp; `still_unreported` non-increasing in k and
  ≤ `unreported_this_week` at every quantile level; the median identity within 0.02;
* **Cross-deliverable**: the implied share of the cohort's true cases/deaths reported by `+k` is
  increasing in k, never exceeds the §3.4 reporting rate, and closes to within 0.02 of it by +4;
  the implied `CFR_true` lies inside the BDBV plausibility band (0.378 on the published
  cumulative basis, 0.401 on the harmonisation-inclusive basis used in §3.4); the reported
  death-to-case ratio of the Numbers medians lies in [0.40, 0.65] at every horizon.

The model script additionally asserts, during the run, the `+1` cumulative identity, that
`HL ≤ H` for every neighbour and every path (so `local ≤ imported` before rounding), that the
block lengths are 8/7/7/7, that the anchor equals 10 467 / 5 103 on 2026-10-31, and that the
late-reporting identities hold **exactly** on every one of the 120 000 delay scenarios.

Every current-outbreak figure in this file traces to `data/processed/DRC_numerical_data_daily.csv`,
to `data/processed/DRC_numerical_data_daily_metadata.json`, to `data/processed/uganda/`, or to
the in-repo summary JSONs with the INSP situation-report numbers named; every web input is cited
in §1.2 with its URL and date and is used only for method, parameters or external checking.
