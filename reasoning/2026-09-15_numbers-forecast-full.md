# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date** 2026-09-15 (Tuesday, from the run context)
**Output CSV** `forecasts/numbers/2026-09-15_full.csv` — 32 rows, 16 per country
**Script** `forecasts/numbers/2026-09-15_numbers_model.py` — deterministic (seed 20260915,
400 000 Monte-Carlo draws), prints the whole derivation, scores the prior runs, and exits
non-zero if any of its **66** integrity assertions and self-checks fails. Reproduce with:

```
python3 forecasts/numbers/2026-09-15_numbers_model.py
```

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths,
and the weekly increments between the horizons, as they will appear in INSP / WHO reporting.
Probable and suspected cases are excluded from the target; they enter only as covariates for
interval width. This forecasts **reported counts only** — not the true epidemic size, not the
timing of a curve-shape change, not spillover to new countries, and not under-ascertainment.
Those are the sibling deliverables (`forecasts/spread/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline — the read changed this week.** The national curve has turned back up, and the
reason is compositional rather than national: **Ituri is genuinely declining while North Kivu
is genuinely growing at ~+45%/week**, and North Kivu has gone from 22% to 45% of weekly
national confirmations in three weeks. DRC cumulative confirmed cases 7 200 → **10 022**
(90% 9 076–11 625) and deaths 3 475 → **4 844** (90% 4 389–5 617) by 2026-10-11. Uganda's
outbreak is closed; its rows are a re-introduction forecast with a median of zero and a small
genuine upper tail.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily national cumulative confirmed cases/deaths; 114 rows, 2026-05-14 → **2026-09-12** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance; the recorded scraper gap-fallback for 2026-08-05 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new confirmed cases (all zero after 2026-06-21; series ends 2026-07-28) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cumulative confirmed cases, 2 deaths |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 49 days ago" |
| `data/spread-summaries/spread_summary.json` | INSP SitRep N°083 and N°111–N°121 verbatim daily national **and provincial** figures; WHO external situation report 17; Uganda closure narrative |
| `data/npi-summaries/npi_summary.json` | INSP daily **lab samples analysed and positives by province**; alerts, contact follow-up, SDB, bed occupancy |
| `data/pharma-summaries/pharma_summary.json` | ETC/CT capacity and construction, ERVEBO status and the Buta stockout, BDBV vaccine trial stage |
| `data/context-summaries/context_summary.json` | insecurity, community resistance, unpaid responders, pillar-reporting completeness |
| `reasoning/2026-09-08_numbers-forecast-full.md` and earlier | prior (used as a prior and for continuity, **not** copied) |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-09-08_full.csv` | retrospective scoring (§8) |

No current-outbreak figure in this document comes from the web.

### 1.2 Method and parameters from the literature (web) — each re-verified on 2026-09-15

- **Nash RK et al., "Ebola virus disease mathematical models and epidemiological parameters:
  a systematic review", Lancet Infect Dis 2024;24(12):e762–e773.**
  <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> ·
  <https://pubmed.ncbi.nlm.nih.gov/39127058/>
  Random-effect pooled **serial interval 15.4 d (95% CI 13.2–17.5)**; incubation 8.5 d
  (7.7–9.2); **symptom-onset-to-death 9.3 d (8.5–10.1)**; onset-to-recovery 13.0 d
  (10.4–15.7). Used for the generation interval in the R_eff **diagnostic** and as the warrant
  for the deaths-lag blend (onset-to-death ≈ one reporting week).
- **Funk S et al., "Assessing the performance of real-time epidemic forecasts: a case study of
  Ebola in the Western Area region of Sierra Leone, 2014-15", PLOS Comput Biol
  2019;15(2):e1006785.**
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785>
  Re-verified verbatim: *"Calibration of forecasts from the semi-mechanistic model were good
  for a maximum of one or two weeks, but deteriorated rapidly at longer forecasting horizons"*;
  *"increasing evidence of miscalibration for forecast horizons of three weeks or more"*; and
  the team *"only published forecasts up to 3 weeks ahead, as longer forecasting horizons were
  not considered appropriate."* This is the direct warrant for the aggressive interval widening
  at +3/+4 and for damping the trend: a four-week-ahead EVD point forecast is not a credible
  object, so the honest deliverable is a wide band.
- **Gardner ES Jr & McKenzie E, "Forecasting Trends in Time Series", Management Science
  1985;31(10):1237–1246.** <https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237>
  Damped-trend exponential smoothing; the damping parameter is an autoregressive term on the
  trend, introduced precisely because *"forecast accuracy can be improved by either damping or
  ignoring altogether trends which have a low probability of persistence"*.
  **φ = 0.85** adopted — a judgement inside the conventional range, **not** a quoted value.
- **Wallinga J & Lipsitch M, "How generation intervals shape the relationship between growth
  rates and reproductive numbers", Proc R Soc B 2007;274(1609):599–604.**
  <https://doi.org/10.1098/rspb.2006.3754>
  R = 1/M(−r), with the gamma generation-interval specialisation R = (1 + rθ)^k.
  **R_eff is reported as a diagnostic only; it does not generate the forecast.**
- **MacNeil A et al., "Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus
  Infection, Uganda", Emerg Infect Dis 2010;16(12):1969–1972.**
  <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article>
  Re-verified verbatim: *"Of the 43 cases confirmed from acute-phase samples, 17 deaths
  occurred, for a proportion of 40%."* This is the correct comparator here, because the target
  of this forecast is confirmed cases.
- **Kratz T et al., "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo,
  2012: Signs and Symptoms, Management and Outcomes", PLOS ONE 2015;10(6):e0129333.**
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>
  **CORRECTION to the previous run.** The 2026-09-08 script header and reasoning asserted an
  aggregate CFR of "53.8% (28/52)". The paper says *"On 26 Nov 2012 MoH declared the end of the
  epidemic with 36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR
  54,8%)"* — i.e. **34/62 = 54.8%** — with *"CFR of ETC cases (all confirmed) was 50.0%"* and
  *"The CFR for community cases was 55.9%, i.e. 93.8% for probable and 22.2% for confirmed
  cases."* The historical BDBV sanity band is therefore **40% – 54.8%**, and the self-check
  bound is restored from 0.538 to 0.548. The forecast's implied CFR (~48.3%) sits well inside
  either version, so **only the citation and the check bound change, not the numbers.**

### 1.3 The one data repair, forced by the repository

- **2026-08-05 gap fill = 4 053 cases / 1 850 deaths.** The row is blank on both count columns
  and `DRC_numerical_data_daily_metadata.json` records the scraper's garbage fallback
  (`"national_cumulative_confirmed_cases": "1"`). INSP SitRep N°083 for the reporting day of
  5 August 2026, quoted verbatim in `spread_summary.json`, records 4 053 cumulative confirmed
  cases and 1 850 confirmed deaths, with 80 new confirmed cases and 49 confirmed deaths.
  Pinned on both sides and asserted in the script: **3 973 + 80 = 4 053**, **1 801 + 49 = 1 850**;
  forward **4 053 + 67 = 4 120** and **1 850 + 37 = 1 887** (N°084). All eleven of last run's
  hand repairs are fixed upstream and are re-asserted against the CSV as delivered.

### 1.4 Source agreement at the anchor — four independent checks, all exact

**(a) INSP N°116–N°121 daily reconciliation.** The six most recent reporting days reproduce the
CSV day-differences exactly on both metrics, with deaths decomposed as (community post-mortem
swab + intra-CTE):

| reporting day | CSV new cases | INSP | CSV new deaths | INSP comm + CTE |
|---|---|---|---|---|
| 2026-09-07 (N°116) | 71 | 71 | 41 | 31 + 10 = 41 |
| 2026-09-08 (N°117) | 86 | 86 | 43 | 19 + 24 = 43 |
| 2026-09-09 (N°118) | 99 | 99 | 39 | 29 + 10 = 39 |
| 2026-09-10 (N°119) | 80 | 80 | 49 | 31 + 18 = 49 |
| 2026-09-11 (N°120) | 91 | 91 | 39 | 32 + 7 = 39 |
| 2026-09-12 (N°121) | 87 | 87 | 38 | 28 + 10 = 38 |

**(b) Provincial closure at the anchor.** INSP N°121's provincial cumulatives sum *exactly* to
the national anchor: Ituri 5 615 + North Kivu 1 269 + Haut-Uélé 279 + Tshopo 28 + Bas-Uélé 5 +
South Kivu 3 + Sud Ubangi 1 = **7 200** cases, and 2 559 + 786 + 115 + 10 + 3 + 1 + 1 = **3 475**
deaths.

**(c) WHO weekly cross-check.** WHO external situation report 17, data as of 2026-09-06, records
6 686 cumulative confirmed cases and 3 226 confirmed deaths, *"586 confirmed cases and 276
confirmed deaths more than in report 16"*. The CSV reproduces the level (6 686 / 3 226 on
2026-09-06) and the delta (6 686 − 6 100 = 586; 3 226 − 2 950 = 276) exactly.

**(d) Sunday week-ending, verified not assumed.** Every WHO weekly "data as of" date in the
repository — 2026-07-19, 07-26, 08-02, 08-09, 08-16, 08-23, 08-30, 09-06 — is a Sunday.

Where an aggregator and WHO/INSP differ on a matching date, WHO/INSP is taken.

> **DRC anchor — 2026-09-12: 7 200 confirmed cases, 3 475 confirmed deaths (CFR 48.26%).**
> **Uganda anchor — 2026-09-06: 20 confirmed cases, 2 confirmed deaths (outbreak ended).**

---

## 2. Frame

| horizon | date | DRC days_from_anchor | DRC span | Uganda days_from_anchor |
|---|---|---|---|---|
| +1 | 2026-09-20 | 8 | **8 d** | 14 |
| +2 | 2026-09-27 | 15 | 7 d | 21 |
| +3 | 2026-10-04 | 22 | 7 d | 28 |
| +4 | 2026-10-11 | 29 | 7 d | 35 |

The horizons are the next four Sunday week-endings **on/after** `forecast_date` 2026-09-15.
2026-09-13 was a Sunday but falls *before* the forecast date, so it is correctly excluded — which
is why +1 is 2026-09-20 and not 2026-09-13.

The DRC anchor (2026-09-12) is a **Saturday**, so the +1 window is **8 days, not 7**, and it
contains **two Sundays**. Sunday is the weakest reporting day in the fitted day-of-week index
(below), so in DOW-weighted terms the +1 window carries **7 + g_Sun = 7.867** days of incidence,
not 8. This is applied explicitly rather than by treating the window as 8/7 of a week. Spans sum
to 29 = days_from_anchor at +4 (asserted).

`+0` is the anchor date, so cumulative = anchor + running sum of weekly-new by construction
(asserted exactly on the medians).

### Affected countries

- **DRC — active transmission. Included.** INSP N°121: outbreak active, **62 of 167 affected
  health zones (37.1%) across seven provinces** (Haut-Uélé, Ituri, North Kivu, South Kivu,
  Tshopo, Bas-Uélé and the newly affected **Sud Ubangi**), most recent confirmed case 2026-09-12.
- **Uganda — closed, retained as a re-introduction forecast.** Uganda's MoH declared the outbreak
  over on 2026-07-28; last confirmed case 2026-06-21; last patient discharged 2026-07-16. WHO
  external situation report 17 (data as of 2026-09-06) lists its status as **ended**, with
  cumulative totals unchanged at 20 confirmed cases / 2 confirmed deaths (plus 1 probable case
  and 1 probable death). Strictly it is **not** a country with ongoing transmission, so its four
  rows per metric are a **re-introduction/importation forecast, not an active-transmission
  forecast** — median zero with a small non-zero upper tail. It is retained because WHO continues
  to assess the risk of spread to countries sharing a land border with DRC as **high**, and for
  schema continuity with all seven prior runs.
- **Excluded:** medevac-only cases recovered abroad (the aid worker evacuated to Europe on
  2026-07-12 is explicitly not given a country record in the repository), and all countries with
  no confirmed case.

---

## 3. Reading the DRC dynamics

### 3.1 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump is the 22 July 2026 DHIS2 harmonisation of
  the Ituri and North Kivu provincial databases (+369 cases / +236 deaths in the CSV on that day;
  WHO report 11 attributes 272 retrospective cases / 174 retrospective deaths to it). That belongs
  to the week ending 2026-07-26 **only**; reports 12–17 flag no retrospective component for any
  later week. Every week used to fit growth this run begins 2026-08-02 or later, i.e. strictly
  after the backlog week — asserted in the script, so the adjustment is proved irrelevant rather
  than applied blind.
- **Right-truncation.** The anchor is a Saturday. The partial Mon–Sun week 09-07..09-12 is **never**
  compared to a full week. Growth is read off **Saturday-ending 7-day windows** (each contains
  every weekday exactly once, so it is DOW-neutral with no model assumption) and off complete
  Mon–Sun totals.
- **Testing scale-up — the decisive check this run.** If Ituri's fall and North Kivu's rise were a
  denominator artifact, the whole compositional story collapses. From the INSP daily
  province-level lab lines in `npi_summary.json`:

  | province | window | samples analysed | positives | samples/day | positivity |
  |---|---|---|---|---|---|
  | Ituri | 2026-08-30 → 09-05 | 311+255+347+267+287+341+292 = **2 100** | 44+49+39+60+60+53+49 = **354** | 300.0 | **16.9%** |
  | Ituri | 2026-09-07 → 09-10 | 279+338+312+294 = **1 223** | 41+55+47+30 = **173** | 305.8 (+1.9%) | **14.1%** |
  | North Kivu | 2026-08-30 → 09-05 | 199+224+110+110+176+189+96 = **1 104** | 8+32+20+25+25+31+31 = **172** | 157.7 | **15.6%** |
  | North Kivu | 2026-09-07 → 09-10 | 174+137+139+136 = **586** | 27+27+46+43 = **143** | 146.5 (−7.1%) | **24.4%** |

  **Testing volume is flat in both provinces** (within ±10%), while positivity falls in Ituri and
  rises by more than half in North Kivu. Both moves are changes in the epidemic, not in the
  denominator. Ituri's 354 lab positives for the week ending 2026-09-05 equal its 354 provincial
  new confirmed cases for the same week exactly; North Kivu's 172 likewise.

### 3.2 The national series

Saturday-ending, DOW-neutral 7-day windows (new confirmed cases / deaths):

| week ending | cases | deaths | ψ = deaths/cases |
|---|---|---|---|
| 2026-08-01 | 548 | 252 | 0.460 |
| 2026-08-08 | 546 | 303 | 0.555 |
| 2026-08-15 | 651 | 365 | 0.561 |
| 2026-08-22 | 569 | 317 | 0.557 |
| 2026-08-29 | 527 | 269 | 0.510 |
| 2026-09-05 | 563 | 264 | 0.469 |
| **2026-09-12 (anchor)** | **596** | **300** | **0.503** |

Complete Mon–Sun totals agree: 540, 579, 640, 563, 516, **586** cases for the weeks ending
2026-08-02 … 2026-09-06.

**Level at the anchor.** Twelve independent reads (trailing 3/4/7/10/14/21/28-day means and
Poisson GLM+DOW fits over 14/21/28/35/42 days) span **78.8 – 89.3 cases/day**, median 84.4.
Adopted λ₀ = 596/7 = **85.14/day** — the model-free, DOW-neutral trailing-7 rate, inside the pool.

**Day-of-week index** (42-day trend-controlled Poisson GLM, normalised to mean 1):
Mon 0.918 · Tue 1.066 · Wed 1.081 · Thu 0.927 · Fri 1.110 · Sat 1.031 · **Sun 0.867**.
Sunday is the weakest day — which matters because every horizon is a Sunday.

### 3.3 Growth, top-down

| fit | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| log-linear on 5 Mon–Sun totals, 08-09 → 09-06 | −0.01913 | 0.02606 | 0.981 |
| Poisson GLM + DOW, daily, 21 d | +0.06143 | 0.03234 | 1.063 |
| Poisson GLM + DOW, daily, 28 d | +0.02076 | 0.02691 | 1.021 |
| **inverse-variance blend** | **+0.01555** | — | **1.0157** |

The top-down fits disagree in sign and average to roughly flat (+1.6%/week). **This is the
mis-specification.**

### 3.4 Growth, bottom-up — why a single national fit is wrong

The national curve is not one curve. It is the sum of two provincial components moving in
opposite directions. New confirmed cases per Saturday-ending 7-day window, from INSP provincial
cumulatives in `spread_summary.json`:

| province | w/e 08-29 | w/e 09-05 | w/e 09-12 | log-ratios | share now |
|---|---|---|---|---|---|
| **Ituri** | 365 | 354 | **289** | −0.031, **−0.203** | 48.5% |
| **North Kivu** | 114 | 172 | **269** | +0.411, **+0.447** | **45.1%** |
| Haut-Uélé | 43 | 33 | 30 | −0.265, −0.095 | 5.0% |
| Other (Tshopo, Bas-Uélé, South Kivu, Sud Ubangi) | 5 | 4 | 8 | −0.223, +0.693 | 1.3% |
| **total** | 527 | 563 | **596** | | 100% |

(Provincial cumulatives used: Ituri 4 607 → 4 972 → 5 326 → 5 615; North Kivu 714 → 828 →
1 000 → 1 269; Haut-Uélé 173 → 216 → 249 → 279 on 08-22, 08-29, 09-05, 09-12. The "Other"
residual is national minus those three: 20 → 25 → 29 → 37, non-decreasing and small, and at
2026-09-12 it reproduces INSP N°121's Tshopo 28 + Bas-Uélé 5 + South Kivu 3 + Sud Ubangi 1 = 37.)

North Kivu's share of weekly national confirmations has gone **21.6% → 30.6% → 45.1% in three
weeks** (114/527, 172/563, 269/596).
Because the growing component's share is rising, **the national rate must turn up even if neither
component changes its own rate.** A single national log-linear fit cannot represent that, and its
disagreement in §3.3 is the symptom.

**A second, independent read on a slower window.** WHO external situation report 17 compares the
21 days 17 Aug – 6 Sep with the preceding 21 days: nationally **1 665 vs 1 759 (−5.3%)**, a modest
decline that *"masks a redistribution of transmission away from Ituri (1 356 to 1 108 cases)
towards North Kivu (293 to 432) and Haut-Uele (100 to 114)"*. Per week that is Ituri
ln(1108/1356)/3 = **−0.067**, North Kivu ln(432/293)/3 = **+0.129**, Haut-Uélé +0.044 — the same
composition shift, measured on a slower-moving window by a different authority.

**Adopted forward provincial weekly log growth**, each damped well inside the realised step and
disciplined by the WHO 21-day read:

| province | realised last step | WHO 21-d per week | **adopted** | rationale |
|---|---|---|---|---|
| Ituri | −0.203 | −0.067 | **−0.092** | between the two reads, nearer the slower one |
| North Kivu | +0.447 | +0.129 | **+0.220** | **below the midpoint** of the two reads — half the realised rate |
| Haut-Uélé | −0.095 | +0.044 | **−0.050** | mild decline |
| Other | +0.693 | — | **+0.100** | Sud Ubangi is a brand-new 7th province; Tshopo/Bas-Uélé sporadic |

Each adopted rate is asserted in the script to be damped inside its realised step.

### 3.5 The central path

Damped-trend recomposition with φ = 0.85, so the cumulative damping factors are
1, 1.85, 2.5725, 3.1866. The bottom-up path re-sums the four provincial components at their own
adopted rates; the top-down path applies the §3.3 blend to the national total. The two are
combined **geometrically, bottom-up weighted 0.60** (last run used 0.50/0.50 — the weight moved
because the composition shift is now corroborated three ways: provincial counts, provincial test
positivity at flat volume, and WHO's 21-day redistribution).

| step | bottom-up | top-down | **blended** | log growth |
|---|---|---|---|---|
| +1 | 636.2 | 605.3 | **623.7** | +0.0454 |
| +2 | 684.9 | 613.4 | **655.3** | +0.0495 |
| +3 | 738.6 | 620.3 | **688.8** | +0.0498 |
| +4 | 794.4 | 626.3 | **722.3** | +0.0476 |

So the central weekly-equivalent rate goes 596 → 624 → 655 → 689 → 722, i.e. about
**+5%/week** — an acceleration relative to the anchor week, but far slower than North Kivu's own
+45%/week, because Ituri (still the larger half) is falling.

**No turning point is imposed.** The data do not support one: the two components are moving in
opposite directions and neither has turned. The damping (φ = 0.85) and the sub-midpoint North Kivu
rate are the only concessions to mean reversion, and they are the literature-warranted ones.

**R_eff diagnostic only** (Wallinga–Lipsitch with a gamma generation interval, mean 15.4 d
[Nash et al.], sd 9.3 d): national w/e 2026-09-12 ratio 1.059 → R_eff 1.13; Ituri last step 0.816
→ **0.61**; North Kivu last step 1.564 → **2.32**; central step-1 ratio 1.046 → 1.10. The
provincial split is stark, and it is exactly the divergence the bottom-up model encodes. **This
diagnostic does not generate the forecast.**

### 3.6 Deaths — a data-estimated, lag-blended incident ratio

Symptom-onset-to-death is 9.3 d (8.5–10.1) [Nash et al.] ≈ one reporting week, so deaths in a
window are driven by a blend of that window's and the previous window's case rate. The incident
ratio ψ′ is therefore **estimated under the same blend it is used in** (0.65 × current + 0.35 ×
previous), which removes the bias a naive same-window deaths/cases ratio carries when the case
rate is moving:

| week ending | same-window ψ | lag-blended ψ′ |
|---|---|---|
| 2026-08-22 | 0.557 | 0.530 |
| 2026-08-29 | 0.510 | 0.497 |
| 2026-09-05 | 0.469 | 0.480 |
| **2026-09-12** | 0.503 | **0.513** |

Rolling same-window ψ: 7 d 0.503, 14 d 0.487, 21 d 0.494, 28 d 0.510.

**Adopted ψ′₀ = 0.500**, inside the last three lag-blended estimates and revised **up** from last
run's 0.483 (last week's deaths came in near the top of the +1 50% band). Arithmetic check,
asserted in the script: 0.500 × 85.14 × 7 = **298.0** against **300** deaths realised in the
trailing 7 days — 0.7% error.

**Composition and CFR.** North Kivu's *cumulative* CFR is 61.9% against Ituri's 45.6%, which would
argue for national ψ drifting up as North Kivu's share rises. But in the anchor week the *incident*
ratios run the other way — Ituri 161/289 = 0.557, North Kivu 127/269 = 0.472 — because North Kivu's
historic 62% reflects a case base found largely through post-mortem community swabs, while its
current surge is detecting more living cases. The two effects roughly cancel, which is why ψ′ is
held flat at 0.500 with a small positive drift (+0.003/step) and a wide spread rather than pushed
up.

Cumulative reported CFR at the anchor: **3 475 / 7 200 = 48.26%** (was 48.08% on 2026-09-05).
Implied forecast cumulative CFR: 48.28% → 48.29% → 48.30% → **48.33%** — inside the operating
guard rail [43%, 57%] and inside the historical BDBV band [40%, 54.8%].

### 3.7 What the qualitative summaries do to the trend and the intervals

Everything in `context`, `npi` and `pharma` pushes the same way — **no turning point is available
inside the horizon, and the uncertainty is asymmetric to the upside**:

- INSP's own key messages for 7–12 September describe North Kivu as presenting a *"worrying
  profile"* with a growing share of daily confirmations (38.0% → 31.4% → 46.5% → 53.8% → 54.9%),
  and **specifically call for the reception capacity of North Kivu's transit and treatment centres
  to be increased rapidly** — i.e. the response is behind the curve there.
- **Community-engagement (CREC) actors in North Kivu have not been paid for more than three months
  and are demotivated.** Community engagement coverage is partial: 210/450 expected community
  alerts notified on 9 September (46.6%), 394/450 on 10 September (87.5%), 241/450 on 11 September
  (53.5%); only 1 010–1 043 of 4 750 targeted people engaged (21–22%); adherence *"remains
  fragile"* at Kalunguta and Vuhovi.
- **The newly affected 7th province, Sud Ubangi, transmits no surveillance data at all** — every
  alert indicator is carried as "not available" for 11 and 12 September, and contact listing around
  its first confirmed case was still under way. Its epidemiology cannot be monitored.
- Pillar reporting is uneven: point-of-entry completeness 71.1% on 7 September, 84.6% on 8
  September; North Kivu's IPC reporting covers only 7 of 15 health zones (46%); South Kivu and
  Bas-Uélé transmit no alert data on several days. INSP calls for preparedness in the **Fluvial
  Corridor** provinces, which it judges insufficient.
- **There is no vaccine that works against BDBV inside this horizon.** ERVEBO is Zaire-specific and
  is only *being evaluated* against BDBV; the BDBV-specific candidates (Oxford ChAdOx1, Moderna
  mRNA-1469) are in **Phase 1**, with first Oxford results only expected end-September 2026. There
  is also an **ERVEBO stock rupture at Buta** with vaccination of detainees and front-line
  personnel suspended. So no pharmaceutical turning point is possible in the next four weeks.

Net effect: the central trend is left as the data give it (no imposed turn), and the regime mixture
in §4 is made **asymmetric to the upside** (25% expansion vs 18% control).

---

## 4. Simulation and the uncertainty budget

400 000 Monte-Carlo paths, seed 20260915. Per step the log weekly-equivalent rate takes the
central increment H[s] plus:

| component | value | justification |
|---|---|---|
| step-1 log-level sd | 0.110 | the eleven level reads span 78.8–89.3/day around λ₀ = 85.14 |
| per-step log random walk sd | 0.135 | Funk et al. 2019: calibration degrades rapidly beyond 1–2 weeks |
| persistent growth-offset sd | 0.065 | bottom-up and top-down differ by 0.050 in step-1 log terms; the North Kivu rate is the single most uncertain parameter in the model |
| control regime | p = 0.18, −0.09/step from +2 | a genuine response effect is possible but not yet visible |
| expansion regime | p = 0.25, +0.07/step from +2 | §3.7: unpaid responders, no vaccine, an unmonitored 7th province |
| observation noise | negative binomial, size 110 (cases) / 85 (deaths) | fitted daily quasi-Poisson dispersion 1.17–2.67 understates weekly noise |
| backlog dump | p = 0.12 per week, lognormal median 110 cases | one 272-case DHIS2 harmonisation in ~12 weeks of reporting |
| ψ′ spread / walk / drift | 0.085 / 0.048 / +0.003 | the realised ψ′ range 0.480–0.594 over six weeks |

Deaths are simulated from ψ′ × (0.65 × current + 0.35 × previous) weekly rate, then the cumulative
path is clipped **path-wise** into the CFR guard rail [43%, 57%] and forced non-decreasing, so no
path can imply an epidemiologically impossible CFR.

The cumulative **median** is redefined as anchor + cumsum(new medians) so the identity in the brief
holds exactly; the 50%/90% bounds stay simulation-based and are only widened if that redefinition
would break the ordering. Cumulative lower bounds are floored at the anchor.

---

## 5. Results

**DRC — anchor 2026-09-12: 7 200 confirmed cases, 3 475 confirmed deaths**

| h | date | d | new cases (50% / 90%) | cumulative cases (50% / 90%) |
|---|---|---|---|---|
| +1 | 2026-09-20 | 8 | **712** (627–810 / 522–978) | **7 912** (7 827–8 010 / 7 722–8 178) |
| +2 | 2026-09-27 | 15 | **667** (559–796 / 432–1 025) | **8 579** (8 416–8 787 / 8 205–9 122) |
| +3 | 2026-10-04 | 22 | **704** (559–883 / 400–1 218) | **9 283** (9 006–9 648 / 8 657–10 257) |
| +4 | 2026-10-11 | 29 | **739** (557–977 / 369–1 449) | **10 022** (9 593–10 605 / 9 076–11 625) |

| h | date | d | new deaths (50% / 90%) | cumulative deaths (50% / 90%) | implied CFR |
|---|---|---|---|---|---|
| +1 | 2026-09-20 | 8 | **345** (304–390 / 254–466) | **3 820** (3 779–3 865 / 3 729–3 941) | 48.28% |
| +2 | 2026-09-27 | 15 | **323** (272–384 / 211–491) | **4 143** (4 064–4 240 / 3 963–4 399) | 48.29% |
| +3 | 2026-10-04 | 22 | **341** (272–427 / 197–588) | **4 484** (4 351–4 656 / 4 184–4 950) | 48.30% |
| +4 | 2026-10-11 | 29 | **360** (273–474 / 182–706) | **4 844** (4 638–5 122 / 4 389–5 617) | 48.33% |

Note the non-monotone new-case medians: **712 at +1 then 667 at +2** even though the underlying
rate is *rising*. That is the 8-day +1 window (7.867 DOW-weighted days) against 7-day windows
afterwards, not a forecast decline. Per-day the medians are 89.0 → 95.3 → 100.6 → 105.6 cases and
43.1 → 46.1 → 48.7 → 51.4 deaths.

**Uganda — anchor 2026-09-06: 20 confirmed cases, 2 confirmed deaths (outbreak ended 2026-07-28)**

Case-free for 86 days (12.29 weeks) at the forecast date. Rule-of-three upper bound on the weekly
re-introduction hazard = 3/12.29 = **0.244/week**. Adopted hazard ~ LogNormal(ln 0.075, 0.50):
mean 0.085/week, p95 0.171/week — inside the rule-of-three bound. Cluster size given an
introduction has E[size] = 2.36 (50% singletons), with an introduction confirming at least one case
in its own window and the remainder carrying into the next. Deaths use Uganda's own realised CFR,
2/20 = 10%. **P(≥ 1 newly confirmed Ugandan case within the four windows) = 33.0%.**

| h | date | d | new cases (90%) | cum cases (90%) | new deaths (90%) | cum deaths (90%) |
|---|---|---|---|---|---|---|
| +1 | 2026-09-20 | 14 | 0 (0–1) | 20 (20–21) | 0 (0–1) | 2 (2–3) |
| +2 | 2026-09-27 | 21 | 0 (0–2) | 20 (20–23) | 0 (0–1) | 2 (2–3) |
| +3 | 2026-10-04 | 28 | 0 (0–2) | 20 (20–24) | 0 (0–1) | 2 (2–3) |
| +4 | 2026-10-11 | 35 | 0 (0–2) | 20 (20–24) | 0 (0–1) | 2 (2–3) |

Two deliberate, documented conservatisms on the Uganda rows, both required by the brief's rule that
a near-zero median must not collapse the upper bound to zero:

1. **Cumulative upper bounds are floored at anchor + 1.** Deaths are the binding case: the simulated
   p95 of cumulative deaths is exactly the anchor at +1/+2, because P(a re-introduction **and** a
   death from it) < 5% in a single window. The floor is what carries the genuine upside there.
2. **The "new"-row upper bounds are carried forward as a running maximum.** Uganda's +1 window is
   14 days long (anchor 2026-09-06, first Sunday horizon 2026-09-20) against 7 days for +2..+4, so
   it genuinely carries twice the introduction hazard, and its spillover lands in +2. The raw p95
   therefore falls back from 2 to 1 at +3/+4 — a feature of the *frame*, not the epidemiology. The
   running maximum keeps the bands from narrowing with the horizon; it is never narrower than the
   simulation justifies.

---

## 6. Change versus the 2026-09-08 run

| quantity | 2026-09-08 run | this run | change |
|---|---|---|---|
| DRC anchor | 6 604 / 3 175 (2026-09-05) | 7 200 / 3 475 (2026-09-12) | +596 / +300 realised |
| central weekly-new direction | flat-to-declining (~560/wk) | **rising ~+5%/wk** (624 → 722) | **direction reversed** |
| bottom-up weight | 0.50 | **0.60** | composition shift corroborated three ways |
| ψ′₀ | 0.483 | **0.500** | deaths came in high |
| cum cases at 2026-09-20 | 7 823 (90% 7 473–8 346) [+2] | **7 912** (7 722–8 178) [+1] | +89 |
| cum cases at 2026-10-04 | 8 944 (90% 8 196–10 163) [+4] | **9 283** (8 657–10 257) [+3] | **+339 (+3.8%)** |
| cum deaths at 2026-09-20 | 3 766 (90% 3 604–4 010) [+2] | **3 820** (3 729–3 941) [+1] | +54 |
| cum deaths at 2026-10-04 | 4 312 (90% 3 959–4 894) [+4] | **4 484** (4 184–4 950) [+3] | **+172 (+4.0%)** |
| Uganda | median 0, hi90 cases 22–25 | median 0, hi90 cases 21–24 | essentially unchanged |

The single substantive change is the **turn from "plateau" to "compositional re-acceleration"**.
Last week the national series looked flat and the two provincial components had only just begun to
diverge; this week North Kivu has grown for a third consecutive week at ~+45%, its test positivity
has risen from 15.6% to 24.4% at flat testing volume, and WHO's own 21-day comparison independently
names the redistribution. That is enough evidence to move the central path, and it is why the
bottom-up weight rose from 0.50 to 0.60.

---

## 7. Self-checks (all pass; the script exits non-zero otherwise)

Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers;
intervals non-narrowing with horizon on all 8 country × metric × type series; cumulative median =
anchor + cumsum(new medians) and every cumulative bound ≥ anchor on all four country × metric
series; implied cumulative CFR inside both the operating guard rail [43%, 57%] and the historical
BDBV band [40%, 54.8%]; every DRC new-case median strictly positive; every Uganda new-row median
zero; 16 rows per country; header exactly as specified; horizon dates are Sundays on/after the
forecast date.

DRC interval widths, confirming monotone widening:

| series | 50% widths | 90% widths |
|---|---|---|
| cases, new | 183, 237, 324, 420 | 456, 593, 818, 1 080 |
| cases, cumulative | 183, 371, 642, 1 012 | 456, 917, 1 600, 2 549 |
| deaths, new | 86, 112, 155, 201 | 212, 280, 391, 524 |
| deaths, cumulative | 86, 176, 305, 484 | 212, 436, 766, 1 228 |

---

## 8. Retrospective calibration of the prior runs

Scoring every prior `forecasts/numbers/*_full.csv` DRC cumulative row whose horizon date now has an
observed value: **36 forecast–outturn pairs**, of which **15/36 = 42%** fall inside the nominal 50%
band and **34/36 = 94%** inside the nominal 90% band. The 90% band is therefore well calibrated;
the 50% band is mildly over-confident but within sampling noise at n = 36.

Both 90% misses come from the same run, 2026-08-18, and in the same direction — over-forecasting
during the late-August dip:

- cases +2 for 2026-08-30: median 6 487, 90% 6 111–7 037, observed **6 100**
- deaths +3 for 2026-09-06: median 3 591, 90% 3 244–4 125, observed **3 226**

The 2026-09-08 run's +1 horizon (2026-09-13) is one day beyond the data horizon and is not
scorable. Interim diagnostic: cumulative cases stood at 7 200 on 2026-09-12, and one further Sunday
at the anchor level with the fitted Sunday index (0.867) implies ≈ 7 274 on 2026-09-13, against a
predicted 7 257 (50% 7 170–7 359) — just above its median. Deaths: 3 475 + ≈ 37 ≈ 3 512 against a
predicted 3 491 (50% 3 452–3 536) — near the top of its 50% band, which is why ψ′ is revised up from
0.483 to 0.500 this run.

---

## 9. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. Reporting continues in its current form — daily INSP SitReps with the same case definition and
   the same confirmed/probable split. A definitional change or a second DHIS2 harmonisation would
   break the forecast; the latter is priced at 12%/week.
2. North Kivu's growth decays rather than persisting at +45%/week. The adopted +22%/week is **below
   the midpoint** of the two independent reads. If it persisted at its realised rate, the +4
   cumulative would land near the top of the 90% band.
3. Ituri's decline continues but slows (−9.2%/week against a realised −20%). If Ituri turned back
   up, the whole path shifts up.
4. ψ′ stays near 0.500. The competing composition effects (North Kivu's high cumulative CFR versus
   its currently *lower* incident death ratio) are assumed to cancel.
5. Sunday remains the weakest reporting day, so the 8-day +1 window is worth 7.867 DOW-weighted days.

**Where the data were too thin for a defensible forecast**

- **Uganda.** There is no active transmission and the national dashboard has not been updated since
  2026-07-28 (metadata: *"Updated 49 days ago"*). The anchor rests entirely on WHO external
  situation report 17's restatement of 20/2 as of 2026-09-06. The four horizons are therefore a
  **re-introduction hazard model**, not an epidemic forecast: a median of zero, a hazard bounded by
  rule-of-three on 86 case-free days, and a deliberately floored upper tail. It should not be read
  as a statement that transmission is occurring.
- **Sud Ubangi**, the 7th affected province, transmits **no surveillance data whatsoever** — every
  alert indicator is "not available" and contact listing around its index case was incomplete at the
  anchor. It contributes 1 confirmed case and cannot be modelled; it sits inside the "Other"
  residual with an adopted +10%/week and is one of the reasons the expansion regime is weighted
  above the control regime.
- **Provincial deaths** are reconstructed from INSP's daily community + intra-CTE decomposition
  rather than from a published provincial death series, so the provincial CFR figures in §3.6 are
  diagnostic rather than a modelling input; the deaths model is national.
- **Sub-provincial (health-zone) dynamics** are not modelled. North Kivu's surge is concentrated in
  Katwa, Beni, Butembo, Musienene and Kalunguta, but there is no consistent health-zone time series
  in the repository to fit, so the province is treated as a single compartment.
