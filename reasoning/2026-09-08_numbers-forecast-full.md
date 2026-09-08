# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date** 2026-09-08 (Tuesday, from the run context)
**Output CSV** `forecasts/numbers/2026-09-08_full.csv` (32 rows = 16 per country)
**Script** `scripts/forecast_numbers_2026-09-08.py` — deterministic (seed 20260908,
400 000 draws), prints the whole derivation, scores the prior runs, and exits non-zero if
any of its 26 self-checks fails. Reproduce with:

```
python3 scripts/forecast_numbers_2026-09-08.py
```

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths,
and the weekly increments between the horizons, as they will appear in INSP / WHO / Africa
CDC reporting. Probable and suspected cases are excluded from the target (they are used
only as covariates for interval width). This forecasts **reported counts only** — not the
true epidemic size, not the timing of a curve-shape change, not spillover to new countries,
and not under-ascertainment. Those are the sibling deliverables
(`forecasts/spread/`, `forecasts/underreporting/`, `forecasts/future_underreporting/`).

**Headline.** DRC is on a **plateau, not a decline**: cumulative confirmed cases
6 604 → **8 944** (90% 8 196–10 163) and deaths 3 175 → **4 312** (90% 3 959–4 894) by
2026-10-04. Uganda's outbreak is closed; its rows are a re-introduction forecast with a
median of zero.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily national cumulative confirmed cases/deaths/recoveries; 106 usable rows, 2026-05-14 → 2026-09-05 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance; the recorded garbage gap-fallback for 2026-08-05 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new confirmed cases (all zero after 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cumulative confirmed cases, 2 deaths |
| `data/spread-summaries/spread_summary.json` | INSP SitRep N°083 and N°109–N°114 verbatim daily figures; provincial cumulatives; Uganda closure narrative |
| `data/npi-summaries/npi_summary.json` | alerts/verification, contact follow-up rates, SDB and swab refusals, bed occupancy |
| `data/pharma-summaries/pharma_summary.json` | ETC/CT capacity and construction status, Ervebo ring-vaccination status and stockouts |
| `data/context-summaries/context_summary.json` | insecurity, mobility, community resistance |
| `reasoning/2026-09-01_numbers-forecast-full.md` and earlier | prior (used as a prior and for continuity, **not** copied) |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-09-01_full.csv` | retrospective scoring (§7) |

No current-outbreak figure in this document comes from the web.

### 1.2 Method and parameters taken from the literature (web) — each verified this run

Every parameter below was re-fetched and checked on 2026-09-08; two of the values carried
in the previous run's script header were **wrong and are corrected here**.

- **Nash RK et al., "Ebola virus disease mathematical models and epidemiological
  parameters: a systematic review", Lancet Infect Dis 2024;24(12):e762–e773.**
  <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> ·
  <https://pubmed.ncbi.nlm.nih.gov/39127058/>
  Random-effect pooled estimates: **serial interval 15.4 d (95% CI 13.2–17.5)**,
  incubation 8.5 d (7.7–9.2), **symptom-onset-to-death 9.3 d (8.5–10.1)**,
  onset-to-recovery 13.0 d (10.4–15.7). Verified verbatim. Used for the generation
  interval in the R_eff **diagnostic** and to justify the deaths-lag blend.
- **Funk S et al., "Assessing the performance of real-time epidemic forecasts: a case
  study of Ebola in the Western Area region of Sierra Leone, 2014-15", PLOS Comput Biol
  2019;15(2):e1006785.**
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785>
  Verified verbatim: *"Calibration of forecasts from the semi-mechanistic model were good
  for a maximum of one or two weeks, but deteriorated rapidly at longer forecasting
  horizons"*; *"Calibration of all model variants was poor four weeks or more ahead"*;
  and *"during the epidemic, we only published forecasts up to 3 weeks ahead, as longer
  forecasting horizons were not considered appropriate."*
  This is the direct warrant for the aggressive interval widening at +3/+4 and for the
  damping — a four-week-ahead EVD point forecast is not a credible object, so the honest
  deliverable is a wide band.
- **Gardner ES Jr & McKenzie E, "Forecasting Trends in Time Series", Management Science
  1985;31(10):1237–1246.** <https://pubsonline.informs.org/doi/10.1287/mnsc.31.10.1237>
  Damped-trend exponential smoothing; the autoregressive-damping parameter φ is in
  practice "rarely less than 0.8". **φ = 0.85** adopted, inside that range.
- **Wallinga J & Lipsitch M, Proc R Soc B 2007;274:599–604** (R = 1/M(−r), the moment
  generating function of the generation interval), with the gamma specialisation in
  **Park SW et al., Epidemics 2019;27:12–18.** R_eff is reported as a **diagnostic only**;
  it does not generate the forecast.
- **MacNeil A et al., "Proportion of Deaths and Clinical Features in Bundibugyo Ebola
  Virus Infection, Uganda", Emerg Infect Dis 2010;16(12):1969–72.**
  <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article>
  **~40%** proportion of deaths among case-patients **confirmed by acute diagnostic
  specimens** — the correct comparator here, since this forecast targets confirmed cases.
  (The whole-outbreak figure counting putative cases was 37/93 = 25%.)
- **Kratz T et al., "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the
  Congo, 2012", PLOS ONE 2015;10(6):e0129333.**
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>
  **CORRECTION:** the aggregate CFR is **53.8% (28/52)**, not the 54.8% asserted in the
  previous run's script header; **50.0% (9/18)** among ETC-treated confirmed patients.
  The historical BDBV sanity band is therefore **40% – 53.8%**, and the self-check bound
  was tightened from 0.548 to 0.538 accordingly. The forecast's implied CFR (~48.2%) sits
  well inside either band, so the numbers are unaffected — but the citation is now right.

### 1.3 Data repairs — one this run, forced by the repository and asserted in the script

Last week's run had to repair eleven values by hand. **Those have all been fixed upstream**;
the script re-asserts each of the eleven against the CSV as delivered and passes, so the
only remaining repair is:

- **2026-08-05 gap fill = 4 053 cases / 1 850 deaths.** The row is blank on both columns
  and `DRC_numerical_data_daily_metadata.json` records the scraper's garbage fallback
  (`"national_cumulative_confirmed_cases": "1"`). INSP SitRep N°083 for the reporting day
  of 5 August 2026, quoted verbatim in `spread_summary.json`, records *"4,053 cumulative
  confirmed cases and 1,850 confirmed deaths (case fatality 45.7%), with 80 new confirmed
  cases, 49 confirmed deaths"*. Arithmetic proof from INSP's own day counts, asserted in
  the script: 3 973 + 80 = 4 053, 1 801 + 49 = 1 850, and forward 4 053 + 67 = 4 120 (N°084)
  with 1 850 + 37 = 1 887. The value is pinned on both sides.

### 1.4 Source agreement at the anchor

The anchor is unusually well corroborated this week — four independent checks, all exact:

- **INSP N°109–N°114 daily reconciliation.** The six most recent reporting days reproduce
  the CSV differences *exactly*, on both metrics, with deaths decomposed as
  (community post-mortem + intra-CTE):

  | day | CSV new cases | INSP | CSV new deaths | INSP comm + CTE |
  |---|---|---|---|---|
  | 2026-08-31 | 86 | 86 | 57 | 43 + 14 = 57 |
  | 2026-09-01 | 64 | 64 | 32 | 25 + 7 = 32 |
  | 2026-09-02 | 92 | 92 | 33 | 24 + 9 = 33 |
  | 2026-09-03 | 94 | 94 | 23 | 17 + 6 = 23 |
  | 2026-09-04 | 86 | 86 | 39 | 30 + 9 = 39 |
  | 2026-09-05 | 82 | 82 | 41 | 32 + 9 = 41 |

- **Provincial closure.** INSP N°114's provincial cumulatives sum *exactly* to the national
  anchor: Ituri 5 326 + North Kivu 1 000 + Haut-Uélé 249 + Tshopo 22 + South Kivu 3 +
  Bas-Uélé 4 = **6 604** cases, and likewise **3 175** deaths.
- **WHO weekly cross-check.** WHO external situation report 15 (data as of 2026-08-23)
  states 563 new confirmed cases and 302 new confirmed deaths since report 14
  (as of 2026-08-16); the series reproduces 563 / 302 exactly.
- **Africa CDC continental identity.** Brief No. 77 (2 Aug) 3 822 / 1 709 = DRC 3 802 / 1 707
  + Uganda 20 / 2, and No. 83 (8 Aug) 4 314 / 1 962 = DRC 4 294 / 1 960 + Uganda 20 / 2.
  Where WHO/INSP and an aggregator differ on a matching date, WHO/INSP is taken.

**DRC anchor — 2026-09-05: 6 604 confirmed cases, 3 175 confirmed deaths (CFR 48.08%).**

---

## 2. Frame

**Reporting week-ending is Sunday — verified, not assumed.** Every WHO weekly "data as of"
date in the repository (2026-07-19, 07-26, 08-02, 08-16, 08-23) is a Sunday.

The four horizons are the next four Sunday week-endings on/after `forecast_date`
2026-09-08. Note 2026-09-06 was a Sunday but falls *before* the forecast date, so it is
correctly excluded.

| horizon | date | DRC days_from_anchor | window span |
|---|---|---|---|
| +1 | 2026-09-13 | 8 | 8 d |
| +2 | 2026-09-20 | 15 | 7 d |
| +3 | 2026-09-27 | 22 | 7 d |
| +4 | 2026-10-04 | 29 | 7 d |

The DRC anchor (2026-09-05) is a **Saturday**, so the +1 window is **8 days, not 7**. This
is the single most common way to get this run wrong: the +1 increment must carry 8 days of
incidence, which is why the +1 median new-case count (653) is *higher* than +2 (566) even
though the underlying rate is flat-to-falling. Per-day the path is 81.6 → 80.9 → 80.3 → 79.9.
Spans sum to 29 = days_from_anchor at +4 (asserted).

`+0` is the anchor date, so cumulative = anchor + running sum of weekly-new by construction
(asserted exactly on the medians).

### Affected countries

- **DRC — active transmission.** Included. INSP N°114: outbreak active, 61 of 151 health
  zones (40.4%) affected across six provinces, most recent confirmed case 2026-09-05.
- **Uganda — closed, but retained as a re-introduction forecast.** Uganda's MoH declared
  the outbreak **over on 2026-07-28**; last confirmed case 2026-06-21; last patient
  discharged 2026-07-16; 20 confirmed cases / 2 deaths retained by Africa CDC only as a
  historical continental total and excluded from DRC operational indicators. Strictly it is
  *not* a country with ongoing transmission, so **its four rows per metric are a
  re-introduction/importation forecast, not an active-transmission forecast** — a median of
  zero with a small non-zero upper tail. It is retained because WHO report 15 explicitly
  keeps the risk live (*"the continued high level of transmission in neighbouring eastern
  Democratic Republic of the Congo means the risk of cross-border reintroduction
  remains"*), and for schema continuity with all six prior runs.
- **Excluded:** medevac-only cases recovered abroad, and all countries with no confirmed
  case.

**Uganda anchor — 2026-08-23: 20 confirmed cases, 2 deaths.** This is the newest date on
which the repository *explicitly states* Uganda's confirmed totals (WHO report 15). Its
internal consistency is asserted: WHO's "38 consecutive days without a new confirmed case
since the last patient was discharged on 16 July 2026" gives 2026-07-16 + 38 d = 2026-08-23
exactly. Uganda's days_from_anchor are therefore 21/28/35/42 with a 21-day +1 window.

---

## 3. DRC — reading the dynamics

### 3.1 Reporting artifacts

- **Backlog.** WHO report 11 attributed **272 retrospective cases / 174 retrospective
  deaths** to the 22 July DHIS2 harmonisation of the Ituri and North Kivu provincial
  databases. That belongs to the week ending **2026-07-26 only**; reports 12, 14 and 15
  flag no retrospective component for any later week. The subtraction is applied by
  **date, not by index** (the previous script's index-based check was off by one — see §8),
  taking that week from 839 → 567 cases and 470 → 296 deaths, and is asserted to leave
  every other week untouched.
- **Right-truncation.** The anchor (2026-09-05) is mid-week. The partial week 08-31 → 09-05
  is 6 of 7 days and is **never compared directly** to a full week; it is completed by the
  fitted day-of-week weights (§3.2) before use.
- **Testing volume is not scaling.** INSP for 2026-09-05: Ituri 49 positives / 292 samples
  (16.8% positivity), North Kivu 31/96 (32.3%), Haut-Uélé 2/8. Sample throughput is broadly
  stable, so the case curve is not being bent by a testing ramp. North Kivu's 32.3%
  positivity is high and indicates **under-testing there**, which is an upside risk to
  reported counts, not a reason to discount them.
- **No fake turn.** Alert notification fell 31.3% day-on-day on 3 September, but alert
  *volume* is a workload measure, not incidence; verification stayed at 84–91%.

### 3.2 Weekly reported-new series (Mon–Sun, backlog-adjusted)

| week ending | cases | deaths | adj. cases | adj. deaths | ratio | ψ = d/c |
|---|---|---|---|---|---|---|
| 2026-07-19 | 460 | 248 | 460 | 248 | — | 0.539 |
| 2026-07-26 | 839 | 470 | **567** | **296** | 1.233 | 0.522 |
| 2026-08-02 | 540 | 270 | 540 | 270 | 0.952 | 0.500 |
| 2026-08-09 | 579 | 304 | 579 | 304 | 1.072 | 0.525 |
| 2026-08-16 | 640 | 367 | 640 | 367 | 1.105 | 0.573 |
| 2026-08-23 | 563 | 302 | 563 | 302 | 0.880 | 0.536 |
| 2026-08-30 | 516 | 270 | 516 | 270 | 0.917 | 0.523 |
| 2026-09-06 (nowcast) | ~577 | ~265 | — | — | 1.119 | 0.447 |

**The key read of this run.** Last week the series looked like a clean two-week decline
(640 → 563 → 516). It did not continue. Rolling 7-day totals turn back up over the final
week — 488, 487, 527, 516, 530, 537, 548, 573, 577, **563** for the days ending 08-27
through 09-05 — and the DOW-completed nowcast for the week ending 2026-09-06 is ~577,
*above* the 516 of the week before. The 08-30 week is now best read as the **trough of a
plateau**, not a point on a downward trend. The weekly path is 540, 579, 640, 563, 516,
~577: noise around ~560–580, with no sustained direction. **I therefore do not impose a
turning point**; last week's decline was not confirmed by the data.

### 3.3 Where the level is at the anchor

Eight independent reads, all advanced to 2026-09-05:

| construction | raw /day | DOW-adjusted |
|---|---|---|
| last 3 d trailing mean | 87.33 | 85.38 |
| last 4 d trailing mean | 88.50 | 85.85 |
| last 7 d trailing mean | 80.43 | 80.43 |
| last 14 d trailing mean | 77.86 | 77.86 |
| last 21 d trailing mean | 79.00 | 79.00 |
| partial week, DOW-adjusted | 84.00 | 82.47 |
| Poisson GLM+DOW level, 14 d | — | 82.60 |
| Poisson GLM+DOW level, 21 d | — | 78.39 |
| Poisson GLM+DOW level, 28 d | — | 74.41 |
| Poisson GLM+DOW level, 34 d | — | 77.63 |

Pool: min 74.41, median 78.70, mean 79.10, max 82.60.
**Adopted λ₀ = 80.5 confirmed cases/day.** The trailing 7 days (08-30 → 09-05) contain each
weekday exactly once and give 80.43/day — **DOW-neutral with no model assumption at all** —
which is why λ₀ is set essentially there rather than at the noisier 3–4-day mean (85–86).

Fitted day-of-week index (34-day trend-controlled Poisson GLM):
Mon 0.922, Tue 1.066, Wed 1.055, Thu 0.919, Fri 1.116, Sat 1.034, **Sun 0.889**.
Sunday is the weakest reporting day — relevant because every horizon is a Sunday.

### 3.4 Growth: two constructions, deliberately blended

**Top-down** (three non-overlapping fits, inverse-variance blended):

| fit | slope/wk | se | ratio |
|---|---|---|---|
| log-linear, 5 weekly totals 08-02..08-30 | −0.01189 | 0.02886 | 0.9882 |
| Poisson GLM+DOW, daily, 21 d 08-16..09-05 | −0.00542 | 0.04960 | 0.9946 |
| Poisson GLM+DOW, daily, 28 d 08-09..09-05 | −0.05303 | 0.03339 | 0.9484 |
| **inverse-variance blend** | **−0.04170** | | **0.9592** |

**Bottom-up provincial recomposition**, 2026-08-30 → 2026-09-05 (both endpoints asserted to
sum exactly to national), DOW-adjusted per-day rates against the previous week:

| province | 30 Aug → 5 Sep | +6 d | adj/day | prev wk/day | direction | cum CFR |
|---|---|---|---|---|---|---|
| Ituri | 5 016 → 5 326 | +310 | 50.73 | 51.57 | flat −1.6% | 45.0% |
| North Kivu | 836 → 1 000 | +164 | 26.84 | 15.43 | **RISING +73.9%** | 65.9% |
| Haut-Uélé | 222 → 249 | +27 | 4.42 | 5.86 | slowing −24.6% | 42.2% |
| Tshopo | 19 → 22 | +3 | 0.49 | 0.57 | slowing −14.1% | 40.9% |
| South Kivu | 3 → 3 | 0 | 0.00 | 0.00 | flat | 33.3% |
| Bas-Uélé | 4 → 4 | 0 | 0.00 | 0.29 | slowing | 75.0% |
| **TOTAL** | 6 100 → 6 604 | +504 | **82.47** | 73.71 | | 48.1% |

(The provincial rates are asserted to sum to the DOW-adjusted national rate.)

This is the substantive story: **Ituri, 61.5% of current new confirmations, is flat; North
Kivu, now 32.5%, is rising ~74% week-on-week** and its 65.9% cumulative CFR plus 32.3% test
positivity say it is being detected late and incompletely. Adopting per-province forward
growth damped well inside each realised step (Ituri −0.045, North Kivu +0.120, Haut-Uélé
−0.050, others 0) and share-weighting gives **bottom-up +0.00869/wk (ratio 1.0087)**.

The two constructions disagree in sign — top-down 0.959, bottom-up 1.009 — which is exactly
what a plateau with a shifting internal composition looks like. I take the mean rather than
choose:

**Central weekly log-growth r = ½(−0.04170 + 0.00869) = −0.01650 (ratio 0.9836)**,
damped by φ = 0.85 (Gardner & McKenzie) over the four steps:
−0.01650, −0.01403, −0.01192, −0.01013. That is a near-flat path with a very slight decline
— about −1.6% in week 1 easing to −1.0% by week 4.

### 3.5 R_eff diagnostic (does not generate the forecast)

Wallinga–Lipsitch R = 1/M(−r) with a gamma generation interval, mean 15.4 d and sd 9.3 d
(Nash et al. 2024). Because the GI mean (15.4 d) is more than twice the reporting week, a
modest weekly ratio maps to an R_eff close to 1:

| basis | weekly ratio | R_eff |
|---|---|---|
| w/e 2026-08-16 | 1.105 | 1.24 |
| w/e 2026-08-23 | 0.880 | 0.74 |
| w/e 2026-08-30 | 0.917 | 0.82 |
| w/e 2026-09-06 nowcast | 1.119 | 1.27 |
| top-down blend | 0.975 | 0.94 |
| bottom-up blend | 1.009 | 1.02 |
| **central path, step 1** | **0.992** | **0.98** |

R_eff is oscillating tightly around 1 — the signature of a plateau, and a warning that
week-to-week ratios are far too noisy to read as a trend at this GI length.

### 3.6 Evidence behind the trend sign and the interval width

**Pushing up / widening the upper tail** (all from the newest in-repo summaries):

- **North Kivu bed occupancy 115.0%** — over-saturated, "some patients continued to be
  cared for in non-standard structures" (INSP, 2026-09-05).
- **Ituri isolation capacity saturated for suspected cases** at Nizi, Mambasa and Mandima,
  with **39 patients in critical condition**; the Nizi extension and Bambu construction are
  *still under way and delayed*; Africa CDC repeatedly lists "stabilizing capacity at the
  saturated Ituri sites (Lita, Nizi, Mambasa, Logo, Bambu)" as a call to action.
- **Community resistance is worsening.** On 2026-09-05 **30 bodies could not be swabbed**
  because of resistance at Nyankunde, Rwampara, Nia-Nia, Tchomia, Mangala, Mandima and
  Fataki — up from 7 the previous day. 19 refusals of isolation in Ituri; a patient escaped
  the Isiro ETC and "categorically refused to return". Unswabbed community deaths are
  simultaneously missed transmission and deferred confirmations.
- **Contact follow-up is below target where the epidemic is growing.** 85.7% nationally
  (20 459/23 880) — barely above the 85% threshold — but Ituri 90.9% vs **North Kivu 83.5%,
  Haut-Uélé 70.1%, Bas-Uélé 70.4%, Tshopo 69.6%**.
- **Bas-Uélé has no standards-compliant CTE/CT and no ambulance**, plus "insufficient teams
  dedicated to surveillance activities" — a province that cannot isolate a case.
- **Vaccination cannot be assumed to bend this curve.** The deployed vaccine is **Ervebo, a
  Zaire-ebolavirus vaccine**, and cross-protection against Bundibugyo is **not established**
  (`pharma_summary.json`; cf. Emerg Infect Dis 2026;32(8) on ferrets vaccinated with an EBOV
  vaccine showing only cross-*reactive* antibodies). There is also an active **Ervebo
  stockout at Buta** suspending PPL/TPL vaccination in Bas-Uélé, with residual stock at
  zero. I give ring vaccination **no** credit for a downturn.

**Pushing down:**

- Daily new confirmations eased over the final three days: 94 → 86 → 82.
- **No newly affected health zone on 2026-09-05**; the count held at 61/151 (the previous
  day added Kayna in North Kivu). Affected health areas static at 246/3 104 (7.9%).
- Ituri — the largest share — is flat to very slightly slowing.
- National contact follow-up held just above threshold; verification 84.1% with 100% of
  validated suspected cases investigated.

**Net.** The negatives are concentrated exactly where growth is (North Kivu) and the
positives are thin and recent. So: a central path that is **flat with a slight decline**,
and a **deliberately asymmetric** uncertainty structure with more weight on renewed
expansion (0.22) than on control taking hold (0.18).

### 3.7 Deaths: a data-estimated, lag-blended incident CFR

Deaths lag cases (onset-to-death 9.3 d, Nash et al. 2024 — comparable to the reporting
week), so the death increment is driven by a blend of the current and previous window's case
rate: **ψ′ applied to 0.65 × rate(window) + 0.35 × rate(previous window)**. Estimating ψ′
under the *same* blend it is used in avoids a bias that a naive same-window d/c would carry:

| week ending | ψ (same window) | ψ′ (lag-blended) |
|---|---|---|
| 2026-08-09 | 0.5250 | 0.5377 |
| 2026-08-16 | 0.5734 | 0.5932 |
| 2026-08-23 | 0.5364 | 0.5119 |
| 2026-08-30 | 0.5233 | 0.5071 |
| 2026-09-06 (nowcast) | 0.4464 | 0.4761 |

Rolling same-window ψ at the anchor: **7-day 0.4689, 14-day 0.4890, 21-day 0.5124** — a
clear, monotone *softening* of the incident death ratio over three weeks.

**Adopted ψ′ = 0.483** ~ LogNormal(ln 0.483, 0.085), with a per-week random walk sd 0.048
and a small drift of +0.2%/week reflecting the province-mix shift toward high-CFR North Kivu
(65.9%). Arithmetic sanity: 0.483 × 80.5/day × 7 = **272 deaths/week**, against 264 realised
in the trailing 7 days — consistent.

Corroborating CFR reads at the anchor:
- Cumulative reported CFR **48.08%** (6 604 → 3 175). It was 48.36% on 2026-08-30 — the
  **first fall of the outbreak**.
- Resolved-outcome CFR **67.2%** (3 175 / (3 175 + 1 548 recoveries)) — an upper bound,
  inflated because 1 881 confirmed cases still have no recorded outcome.
- Historical BDBV band **40% – 53.8%** (MacNeil 2010; Kratz 2015).

A hard guard rail clips the simulated cumulative CFR to **[0.43, 0.57]** and forces
cumulative deaths non-decreasing. The implied cumulative CFR on the median path is
**48.11% → 48.14% → 48.18% → 48.21%**, inside both the guard rail and the historical band.

### 3.8 Simulation mechanics and uncertainty budget

400 000 paths. Per path: a log-normal level offset on λ₀; a persistent per-path growth
offset; a per-step log random walk; a three-way regime mixture applied from window 2; a
backlog-dump mixture; and negative-binomial observation noise. Quantiles are the 5/25/50/75/95th
percentiles of the simulated increments; cumulatives are anchor + cumulative sum, so the
band is on the **increment** and cumulative ≥ anchor by construction.

| component | value | rationale |
|---|---|---|
| step-1 log-level sd | 0.115 | the eight level reads span 74.4–82.6 |
| per-step RW innovation sd | 0.130 | Funk et al. 2019 — calibration decays fast beyond 1–2 wk |
| persistent growth offset sd | 0.052 | top-down/bottom-up disagree by 0.050 in log terms |
| NegBin size, cases / deaths | 110 / 85 | fitted daily dispersion 1.19–3.21 |
| dump probability / 7 d | 0.12 | one 272-case harmonisation in ~11 weeks |
| dump median (cases) | 110 | scaled below the single observed 272 event |
| P(control regime) | 0.18 → −0.09/wk | contact tracing above threshold; HZ count static |
| P(expansion regime) | 0.22 → +0.06/wk | North Kivu +74%, saturation, resistance, no BDBV vaccine |

The asymmetry (0.22 expansion vs 0.18 control) is the single deliberate judgement carried
from §3.6, and it is what makes the upper tail longer than the lower one at +3/+4
(e.g. +4 new cases: median 559, 90% 297–1 036).

---

## 4. Uganda — re-introduction forecast

Uganda has **79 case-free days** at the forecast date (last confirmed case 2026-06-21),
11.29 weeks, and the outbreak was declared over on 2026-07-28. The forecast is therefore a
hazard model for a *new* importation being confirmed, not a transmission model.

- **Rule of three** on zero events in 11.29 case-free weeks gives a weekly hazard upper
  bound of 3/11.29 = **0.266/week**.
- Adopted hazard **~ LogNormal(ln 0.075, 0.50) per week**, drawn **once per path** (so this
  is parameter uncertainty, not observation noise): E[hazard] 0.085/wk, 95th percentile
  0.171/wk — comfortably inside the rule-of-three bound.
- Cluster size given an introduction: 1 with p 0.50, then a tail to 12; **E[size] 2.23**.
  60% of a cluster is assumed confirmed in the introduction window and the remainder carries
  into the next.
- Deaths from Uganda's own realised CFR, **2/20 = 10%**.

**P(Uganda reports ≥1 newly confirmed case in the four weeks) = 36.9%**; per-window
+1 17.2%, +2 18.7%, +3 10.6%, +4 10.7%.

This is consistent with the sibling `forecasts/spread/2026-09-08_full.csv`, which puts the
cumulative probability of a DRC→Uganda imported case at 0.32 by +4 (against 0.369 here) and
local transmission at only 0.04 — agreement to ~5 percentage points from an independently
built model.

Result: **median 0 new cases and 0 new deaths at every horizon**, cumulative holding at
20 / 2, with the upper bounds carrying the genuine upside (hi90 = 2 new cases per window;
cumulative cases hi90 rising 22 → 24 → 25 → 25; deaths hi90 3). Per the brief, the near-zero
median is **not** allowed to collapse the upper bound to zero.

**Known conservatism, stated plainly.** Because the Uganda anchor is 2026-08-23 (the newest
date the repository explicitly states its totals), the +1 window is 21 days — yet reporting
through 2026-09-06 already confirms no new Ugandan case in the first ~14 of those days. The
+1 hazard is therefore mildly overstated. The effect is immaterial at the reported precision
(median 0, hi90 2 either way) and it errs toward a wider band, so I left it rather than
introduce an anchor the repository does not explicitly support.

---

## 5. Results

### DRC — anchor 2026-09-05: 6 604 confirmed cases, 3 175 confirmed deaths

| h | date | d | new cases (50% / 90%) | cum cases (50% / 90%) |
|---|---|---|---|---|
| +1 | 2026-09-13 | 8 | **653** (566–755 / 461–936) | **7 257** (7 170–7 359 / 7 065–7 540) |
| +2 | 2026-09-20 | 15 | **566** (474–677 / 367–880) | **7 823** (7 671–8 022 / 7 473–8 346) |
| +3 | 2026-09-27 | 22 | **562** (453–698 / 331–951) | **8 385** (8 154–8 701 / 7 851–9 214) |
| +4 | 2026-10-04 | 29 | **559** (432–721 / 297–1 036) | **8 944** (8 617–9 402 / 8 196–10 163) |

| h | date | d | new deaths (50% / 90%) | cum deaths (50% / 90%) | implied CFR |
|---|---|---|---|---|---|
| +1 | 2026-09-13 | 8 | **316** (277–361 / 229–443) | **3 491** (3 452–3 536 / 3 404–3 618) | 48.11% |
| +2 | 2026-09-20 | 15 | **275** (230–329 / 177–429) | **3 766** (3 695–3 858 / 3 604–4 010) | 48.14% |
| +3 | 2026-09-27 | 22 | **274** (220–340 / 161–463) | **4 040** (3 931–4 189 / 3 789–4 432) | 48.18% |
| +4 | 2026-10-04 | 29 | **272** (211–351 / 145–505) | **4 312** (4 157–4 530 / 3 959–4 894) | 48.21% |

Implied median daily rates: 81.6, 80.9, 80.3, 79.9 cases/day; 39.5, 39.3, 39.1, 38.9 deaths/day.
(+1 new > +2 new only because the +1 window is 8 days — see §2.)

### Uganda — anchor 2026-08-23: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| h | date | d | new cases (90%) | cum cases (90%) | new deaths (90%) | cum deaths (90%) |
|---|---|---|---|---|---|---|
| +1 | 2026-09-13 | 21 | 0 (0–2) | 20 (20–22) | 0 (0–1) | 2 (2–3) |
| +2 | 2026-09-20 | 28 | 0 (0–2) | 20 (20–24) | 0 (0–1) | 2 (2–3) |
| +3 | 2026-09-27 | 35 | 0 (0–2) | 20 (20–25) | 0 (0–1) | 2 (2–3) |
| +4 | 2026-10-04 | 42 | 0 (0–2) | 20 (20–25) | 0 (0–1) | 2 (2–3) |

### Change against the 2026-09-01 run on the three overlapping horizons

| horizon | 2026-09-01 cum cases | this run | Δ | 2026-09-01 cum deaths | this run | Δ |
|---|---|---|---|---|---|---|
| 2026-09-13 | 7 094 | 7 257 | **+163** | 3 477 | 3 491 | +14 |
| 2026-09-20 | 7 560 | 7 823 | **+263** | 3 725 | 3 766 | +41 |
| 2026-09-27 | 8 009 | 8 385 | **+376** | 3 964 | 4 040 | +76 |

The upward revision is entirely the growth read of §3.2/§3.4: last week's apparent decline
did not continue, so the plateau is being carried forward from a higher level. Deaths are
revised up much less because the incident CFR softened at the same time (ψ′ 0.507 → 0.483),
which partly offsets the higher case path — the two revisions are independent and pull
against each other, which is a mild consistency check on both.

---

## 6. Key assumptions, and where the data were too thin

1. **Sunday week-ending**, verified from WHO "as of" dates, and an **8-day +1 window**
   because the anchor is a Saturday. If INSP's reporting cadence shifted, every horizon
   shifts.
2. **The plateau is real and no turning point is imposed.** This is the load-bearing
   judgement. Last week's 640 → 563 → 516 decline reversed; I do not extrapolate either the
   decline or the reversal, and the central path is near-flat. If the recent 3-day easing
   (94 → 86 → 82) is the start of a genuine downturn, outturns will sit in the lower half of
   the band — which the 0.18-weight control regime and the lo90 of 8 196 at +4 accommodate.
3. **The forecast targets confirmed counts only.** Probable and suspected cases are
   excluded. With 14 673 cumulative suspected cases and 851 patients currently in
   isolation, a decision to reclassify a batch of probables as confirmed would break the
   forecast in a way no model here can anticipate; the dump mixture (p 0.12/week, median
   110) covers *routine* harmonisation only, not a definitional change.
4. **Ervebo is given no credit against BDBV.** Cross-protection is not established. If a
   BDBV-specific countermeasure were deployed at scale within four weeks, the forecast would
   be too high — but nothing in `pharma_summary.json` suggests that.
5. **Deaths follow cases through a lag blend with a data-estimated ψ′**, guard-railed to a
   cumulative CFR in [0.43, 0.57]. The 1 881 confirmed cases with no recorded outcome are
   the main risk: a reconciliation of that backlog could move reported deaths sharply
   without any change in transmission.
6. **Too thin for a defensible independent forecast — stated rather than modelled:**
   - **Province- and health-zone-level forecasts.** South Kivu (3 cases) and Bas-Uélé (4)
     are single-digit and static; Tshopo (22) is near-static. These enter only as shares of
     the national bottom-up recomposition. No sub-national numbers are issued.
   - **Uganda's hazard level.** Zero events in 11.29 weeks bounds the hazard but does not
     estimate it; the 0.075/week median is a judgement disciplined by the rule of three
     (0.266) and cross-checked against the independent spread model (0.32 vs 0.369 by +4),
     not a fitted value.
   - **Probable/suspected trajectories**, and any Uganda cluster-size distribution beyond
     the E[size] = 2.23 assumption drawn from the 2026 Kampala cluster's own history.
7. **Four weeks ahead is at the edge of credibility for EVD** (Funk et al. 2019:
   calibration "poor four weeks or more ahead"; that team published only to 3 weeks). The
   +4 90% interval for cumulative cases spans 8 196–10 163 — a ±11% band — and that width is
   the honest output, not a hedge.

---

## 7. Scoring the seven prior runs against outturn

DRC cumulative, scored only on horizon dates that now have observed data (28 scorable
forecast–outturn pairs across the six prior CSVs):

- **10/28 = 36% inside the nominal 50% band** (Clopper-Pearson 95% CI 18.6%–55.9%)
- **27/28 = 96% inside the nominal 90% band** (95% CI 81.7%–99.9%)

Both nominal levels lie inside their confidence intervals, so there is **no significant
evidence of miscalibration** and I have not re-widened the bands on this evidence. The one
90% miss was the 2026-08-18 run's +2 (predicted 6 487, 90% 6 111–7 037; observed 6 100) —
that run extrapolated the mid-August rise through a peak that then broke, the mirror image
of the error available this week if the plateau turns out to be a decline. The 50%
under-coverage is driven by level misses of exactly that kind rather than by
under-dispersion per horizon, which is why the response is a wider *growth* offset (§3.8)
rather than uniformly fatter observation noise.

The 2026-09-01 run's +1 horizon (2026-09-06) is **one day beyond the data horizon and is not
scorable**. Interim diagnostic only: cumulative cases already stood at 6 604 on 2026-09-05,
so the outturn is bounded below by 6 604; a Sunday at the anchor level with the fitted Sunday
index (0.889) implies ~6 676, against a predicted 6 607 (50% 6 539–6 688) — i.e. that
forecast will likely land at or just above the top of its 50% band, consistent with the
upward revision made here.

---

## 8. Self-check — all 26 executed in the script, which exits non-zero on failure

Passing: header matches the specification exactly; 32 rows, 16 per country;
lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90 on all 32 rows; all values non-negative integers;
50% and 90% widths non-decreasing with horizon for every one of the eight series;
cumulative median = anchor + cumsum(new medians) *exactly* and every cumulative bound
≥ anchor; implied cumulative CFR inside [0.43, 0.57] and inside the historical BDBV band
40%–53.8%; every DRC new-case median > 0. Plus the data-integrity checks of §1.4 and §2
(INSP N°109–N°114 daily reconciliation on both metrics, provincial sums equal to the
national anchor, WHO report 15's 563/302, two Africa CDC continental identities, WHO "as of"
dates all Sundays, horizon dates all Sundays ≥ forecast_date, span sums, the backlog
subtraction applied to w/e 2026-07-26 and to no other week, provincial rates summing to the
national rate, Uganda's zero-run and the 38-day discharge arithmetic).

Interval widths (50% / 90%), confirming monotone widening:

```
DRC    cases  new         50% [189, 203, 245, 289]   90% [475, 513, 620, 739]
DRC    cases  cumulative  50% [189, 351, 547, 785]   90% [475, 873, 1363, 1967]
DRC    deaths new         50% [ 84,  99, 120, 140]   90% [214, 252, 302, 360]
DRC    deaths cumulative  50% [ 84, 163, 258, 373]   90% [214, 406, 643, 935]
Uganda cases  cumulative  50% [  0,   1,   1,   1]   90% [  2,   4,   5,   5]
```

### Three defects found in the inherited script and fixed this run

The partially-written `scripts/forecast_numbers_2026-09-08.py` left by the interrupted
attempt was sound in design but had not been executed end-to-end. It did not run, and two
of its statements were wrong:

1. **`np.arange(len(v), float)`** — parsed as `arange(start, stop)`, raising `TypeError` and
   aborting the run before any output. Corrected to `np.arange(len(v), dtype=float)`.
2. **Off-by-one in the backlog self-check** (`adj[2]`, which is the week ending 2026-08-02,
   not 2026-07-26). The *adjustment* was applied correctly; only the check was wrong, and it
   was failing. Rewritten to locate the week **by date** — as the code's own comment said it
   should — and additionally to assert that no other week was altered.
3. **Off-by-one in the growth fit window.** `[c for _, c, _ in adj][3:]` yielded 4 weekly
   totals starting 2026-08-09, while the label and comment both claimed "5 weekly totals
   08-02..08-30". This was materially wrong, not cosmetic: it gave a slope of −0.04738/wk
   instead of −0.01189/wk, biasing the whole forecast downward. Rewritten to select by date
   with an assertion on the count.

Separately, the inherited header mis-stated the Kratz 2015 Isiro CFR as 54.8%; the paper
reports **53.8% (28/52)** (§1.2). Corrected, along with the corresponding self-check bound.
