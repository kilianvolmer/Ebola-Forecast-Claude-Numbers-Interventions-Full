# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date** 2026-09-22 (Tuesday, from the run context)
**Output CSV** `forecasts/numbers/2026-09-22_full.csv` — 32 rows, 16 per country
**Script** `forecasts/numbers/2026-09-22_numbers_model.py` — deterministic (seed 20260922,
400 000 Monte-Carlo draws), prints the whole derivation, scores every prior run, and exits
non-zero if any of its **73** integrity assertions and self-checks fails. Reproduce with:

```
python3 forecasts/numbers/2026-09-22_numbers_model.py
```

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths, and
the weekly increments between the horizons, as they will appear in INSP / WHO reporting.
Probable and suspected cases are excluded from the target; they enter only as covariates for
interval width. This forecasts **reported counts only** — not the true epidemic size, not the
timing of a curve-shape change, not spillover to new countries, and not under-ascertainment.
Those are the sibling deliverables (`forecasts/spread/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline — the read reverses again, and this time the reversal is testing-verified.** Last
run's central claim was that **North Kivu was growing at ~+45%/week** and dragging the national
curve back up. In the week just closed North Kivu's confirmed cases **halved, 269 → 133**, and
the reason is not a denominator artifact: its **sample throughput rose 6.8%** while its **test
positivity fell from 24.4% to 12.1%**. The national weekly total fell **596 → 472 (−20.8%)**,
its lowest since mid-August, and for the first time **every** top-down growth fit is negative.
Against that, **Ituri is the warning sign**: its confirmed cases were flat (289 → 298) but on a
**38.7% smaller testing denominator** with positivity rising 14.1% → 22.7%, while national
suspects in isolation hit a series high (905–938) and six Ituri CTE/CTs are reported
**saturated for suspected cases** — an ascertainment bottleneck whose risk is to the upside.
So the central path declines, but only ~3%/week, and the upper tail stays fat.
DRC cumulative confirmed cases 7 672 → **9 541** (90% 8 803–10 923) and deaths 3 699 → **4 521**
(90% 4 157–5 218) by 2026-10-18. Uganda's outbreak is closed; its rows are a re-introduction
forecast with a median of zero and a small genuine upper tail.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC daily national cumulative confirmed cases/deaths; 2026-05-14 → **2026-09-18** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance; the scraper gap-fallback that leaves 2026-08-05 blank; the recorded 2026-09-18 INSP fallback (SitRep N°127, `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`) that supplies the last CSV row |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°120–N°128** verbatim national **and provincial** figures — this is where the **2026-09-19 anchor** and the 2026-08-05 gap fill come from; WHO external situation report 18 (data as of 2026-09-13); Uganda closure narrative |
| `data/npi-summaries/npi_summary.json` | INSP daily **lab samples analysed and positives by province** (the decisive testing check); alerts, contact follow-up, SDB |
| `data/context-summaries/context_summary.json` | alert-series instability, contact-follow-up completeness, unpaid and threatened responders, pillar-reporting completeness, Sud Ubangi non-reporting |
| `data/pharma-summaries/pharma_summary.json` | ETC/CT bed occupancy and saturation, ERVEBO research-only status, BDBV vaccine trial stage |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new confirmed cases (all zero after 2026-06-21; series ends 2026-07-28) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda dashboard snapshot: 20 cumulative confirmed cases, 2 deaths, **15 imported + 5 local**, 18 recoveries |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 56 days ago" |
| `reasoning/2026-09-15_numbers-forecast-full.md` | prior (used as a prior, **not** copied); also the carrier for the 2026-09-05 provincial cumulatives — see §1.4 |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-09-15_full.csv` | retrospective scoring (§8) |

No current-outbreak figure in this document comes from the web.

### 1.2 Method and parameters from the literature (web) — each re-verified on 2026-09-22

- **Nash RK et al., "Ebola virus disease mathematical models and epidemiological parameters:
  a systematic review", Lancet Infect Dis 2024;24(12):e762–e773.**
  <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> ·
  <https://pubmed.ncbi.nlm.nih.gov/39127058/>
  Random-effect pooled **serial interval 15.4 d (95% CI 13.2–17.5)**; incubation 8.5 d (7.7–9.2);
  **symptom-onset-to-death 9.3 d (8.5–10.1)**; onset-to-recovery 13.0 d (10.4–15.7). Used for the
  generation interval in the R_eff **diagnostic** and as the warrant for the deaths-lag blend
  (onset-to-death ≈ one reporting week).
- **Funk S et al., "Assessing the performance of real-time epidemic forecasts: a case study of
  Ebola in the Western Area region of Sierra Leone, 2014-15", PLOS Comput Biol 2019;15(2):e1006785.**
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785>
  Verbatim: *"Calibration of forecasts from the semi-mechanistic model were good for a maximum of
  one or two weeks, but deteriorated rapidly at longer forecasting horizons"*, and the team
  *"only published forecasts up to 3 weeks ahead, as longer forecasting horizons were not
  considered appropriate."* The direct warrant for the aggressive interval widening at +3/+4 and
  for damping the trend: a four-week-ahead EVD point forecast is not a credible object, so the
  honest deliverable is a wide band.
- **Gardner ES Jr & McKenzie E, "Forecasting Trends in Time Series", Management Science
  1985;31(10):1237–1246.** <https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237>
  Damped-trend exponential smoothing, introduced because *"forecast accuracy can be improved by
  either damping or ignoring altogether trends which have a low probability of persistence"*.
  **φ = 0.85** adopted — a judgement inside the conventional range, **not** a quoted value.
- **Wallinga J & Lipsitch M, "How generation intervals shape the relationship between growth
  rates and reproductive numbers", Proc R Soc B 2007;274(1609):599–604.**
  <https://doi.org/10.1098/rspb.2006.3754>  R = (1 + rθ)^k for a gamma generation interval.
  **R_eff is reported as a diagnostic only; it does not generate the forecast.**
- **MacNeil A et al., "Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus
  Infection, Uganda", Emerg Infect Dis 2010;16(12):1969–1972.**
  <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> — *"Of the 43 cases confirmed from
  acute-phase samples, 17 deaths occurred, for a proportion of 40%."* Lower bound of the
  historical BDBV band, and the correct comparator because the target here is confirmed cases.
- **Kratz T et al., "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo,
  2012", PLOS ONE 2015;10(6):e0129333.** <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>
  — *"36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)"*.
  Upper bound of the historical BDBV band. Sanity band therefore **[40%, 54.8%]**.

### 1.3 The anchor moves one day past the CSV — and why that is the right call

The daily CSV ends at **2026-09-18 (7 614 / 3 676)**, which the metadata records as an INSP
fallback from SitRep N°127. `spread_summary.json` quotes **INSP SitRep N°128 for the reporting
day of 19 September 2026** verbatim: *"58 new confirmed cases nationally, including 13 community
deaths confirmed by post-mortem swab, together with 10 confirmed intra-CTE deaths, taking the
cumulative national total to 7,672 confirmed cases and 3,699 confirmed deaths (case fatality
48.2%)"*. INSP is the national authority, the figure reconciles exactly (7 614 + 58 = 7 672;
3 676 + 13 + 10 = 3 699), and **2026-09-19 is a Saturday**, which makes every fitted window
day-of-week neutral. Both reconciliations are asserted in the script.

> **DRC anchor — 2026-09-19: 7 672 confirmed cases, 3 699 confirmed deaths (CFR 48.21%).**
> **Uganda anchor — 2026-09-06: 20 confirmed cases, 2 confirmed deaths (outbreak ended).**

### 1.4 The one data repair, and the one value carried from the prior run

- **2026-08-05 gap fill = 4 053 cases / 1 850 deaths.** The CSV row is blank on both count
  columns and the metadata records the scraper's garbage fallback. INSP SitRep N°083, quoted
  verbatim in `spread_summary.json` (*"N°083 for the reporting day of 5 August 2026 records
  4,053 cumulative confirmed cases and 1,850 confirmed deaths"*), supplies it. Pinned on both
  sides and asserted: 3 973 + 80 = 4 053, 1 801 + 49 = 1 850; forward 4 053 + 67 = 4 120 and
  1 850 + 37 = 1 887.
- **Provincial cumulatives at 2026-09-05** (Ituri 5 326, North Kivu 1 000, Haut-Uélé 249) and at
  **2026-08-29** (4 972 / 828 / 216) are carried from `reasoning/2026-09-15_numbers-forecast-full.md`
  §3.4, because the `spread_summary.json` narrative window has since **rolled past** INSP N°107
  and N°114. They are not taken on trust: they are re-validated by two independent closure checks
  in §3.4 below, both of which pass to within 2%.

### 1.5 Source agreement at the anchor — four independent checks, all exact

**(a) INSP N°122–N°128 daily reconciliation.** The seven reporting days 2026-09-13 … 2026-09-19
reproduce the CSV day-differences on cases exactly: 58, 87, 59, 71, 66, 73, 58 (sum 472).

**(b) Provincial closure at the anchor.** INSP N°128's provincial cumulatives sum *exactly* to the
national anchor: Ituri 5 913 + North Kivu 1 402 + Haut-Uélé 307 + Tshopo 39 + Bas-Uélé 7 +
South Kivu 3 + Sud Ubangi 1 = **7 672** cases, and 2 703 + 850 + 126 + 14 + 4 + 1 + 1 = **3 699**
deaths.

**(c) WHO weekly cross-check.** WHO external situation report 18, data as of 2026-09-13, records
7 258 cumulative confirmed cases and 3 510 confirmed deaths, *"Since report 17 a further 572
confirmed cases and 284 confirmed deaths were reported"*. The CSV reproduces the level
(7 258 / 3 510 on 2026-09-13) and the deltas (7 258 − 6 686 = 572; 3 510 − 3 226 = 284) exactly.

**(d) Sunday week-ending, verified not assumed.** Every WHO weekly "data as of" date in the
repository — 2026-07-19, 07-26, 08-02, 08-09, 08-16, 08-23, 08-30, 09-06 and **09-13** — is a
Sunday.

Where an aggregator (Africa CDC) and WHO/INSP differ on a matching date, WHO/INSP is taken.

---

## 2. Frame

| horizon | date | DRC days_from_anchor | DRC span | Uganda days_from_anchor |
|---|---|---|---|---|
| +1 | 2026-09-27 | 8 | **8 d** | 21 |
| +2 | 2026-10-04 | 15 | 7 d | 28 |
| +3 | 2026-10-11 | 22 | 7 d | 35 |
| +4 | 2026-10-18 | 29 | 7 d | 42 |

The horizons are the next four Sunday week-endings **on/after** `forecast_date` 2026-09-22.
2026-09-20 was a Sunday but falls *before* the forecast date, so it is correctly excluded — which
is why +1 is 2026-09-27.

The DRC anchor (2026-09-19) is a **Saturday**, so the +1 window is **8 days, not 7**, and it
contains **two Sundays**. Sunday is the weakest day in the fitted day-of-week index (§3.2), so in
DOW-weighted terms the +1 window carries **7.880** days of incidence, not 8. Spans sum to
29 = days_from_anchor at +4 (asserted). `+0` is the anchor date, so cumulative = anchor + running
sum of weekly-new by construction (asserted exactly on the medians).

### Affected countries

- **DRC — active transmission. Included.** INSP N°128: outbreak active, **63 of 167 affected
  health zones (37.7%) across seven provinces** (Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé,
  South Kivu, Sud Ubangi); Dungu (Haut-Uélé, bordering South Sudan) became the 63rd on 2026-09-18;
  most recent confirmed case 2026-09-19.
- **Uganda — closed, retained as a re-introduction forecast.** Uganda's MoH declared the outbreak
  over on 2026-07-28; last confirmed case 2026-06-21; last patient discharged 2026-07-16. WHO
  external situation report 17 (data as of 2026-09-06) lists its status as **ended**, cumulative
  totals unchanged at 20 confirmed / 2 confirmed deaths (plus 1 probable case and 1 probable
  death). Strictly it is **not** a country with ongoing transmission, so its rows are a
  **re-introduction/importation forecast, not an active-transmission forecast** — median zero with
  a small non-zero upper tail. Retained because WHO continues to assess the risk of spread to
  countries sharing a land border with DRC as high, and for schema continuity with all eight
  prior runs.
- **Excluded:** medevac/imported-only countries with no local transmission — France (single
  imported case, 2026-06-24, outbreak ended) and Germany (single US humanitarian worker medically
  evacuated to Frankfurt; WHO does not even list it in the country summary table). Both are
  explicitly excluded by the brief.

---

## 3. Reading the DRC dynamics

### 3.1 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump is the 2026-07-22 DHIS2 harmonisation of the
  Ituri and North Kivu provincial databases (+369 cases / +236 deaths in the CSV that day; WHO
  report 11 attributes 272 retrospective cases / 174 retrospective deaths to it). It belongs to the
  week ending 2026-07-25 **only**. Every week used to fit growth here begins 2026-08-01 or later —
  asserted in the script, so the adjustment is *proved* irrelevant rather than applied blind.
- **Right-truncation.** INSP publishes cumulative totals daily and the anchor is a Saturday, so no
  partial week is ever compared with a full one. Growth is read off Saturday-ending 7-day windows,
  each of which contains every weekday exactly once.
- **Reporting completeness *at* the anchor — new this week.** INSP attributes the fall in national
  contact follow-up on 2026-09-19 (87.8% → 79.9%) explicitly to *"a fall in reporting completeness
  in several health zones"*, and the repository's own reading of the alert series is that it
  *"cannot be read as a stable measure of detection effort"* (Ituri's validated suspected cases
  moved 1 058 → 232 in one day, national alerts 2 819 → 1 852 → 2 399 on 17/18/19 September).
  This does not bias the cumulative counts, but it does mean the **level** at the anchor is less
  certain than usual, and it is why the step-1 log-level sd is raised.

### 3.2 The national series

Saturday-ending, DOW-neutral 7-day windows (new confirmed cases / deaths):

| week ending | cases | deaths | ψ = deaths/cases | ratio vs prev |
|---|---|---|---|---|
| 2026-08-01 | 548 | 252 | 0.460 | 0.640 |
| 2026-08-08 | 546 | 303 | 0.555 | 0.996 |
| 2026-08-15 | 651 | 365 | 0.561 | 1.192 |
| 2026-08-22 | 569 | 317 | 0.557 | 0.874 |
| 2026-08-29 | 527 | 269 | 0.510 | 0.926 |
| 2026-09-05 | 563 | 264 | 0.469 | 1.068 |
| 2026-09-12 | 596 | 300 | 0.503 | 1.059 |
| **2026-09-19 (anchor)** | **472** | **224** | **0.475** | **0.792** |

**Level at the anchor.** Trailing means run 3 d 65.7, 4 d 67.0, 7 d 67.4, 10 d 73.0, 14 d 76.3,
21 d 77.7, 28 d 77.1 cases/day — i.e. **472 / 511 / 534 / 544 / 540 per week** on the 7/10/14/21/28-day
windows. The anchor week sits 12–13% below every longer trailing mean: the level itself is genuinely
contested this week, which is priced directly into the step-1 uncertainty.

**Day-of-week index** (42-day trend-controlled Poisson GLM, normalised to mean 1):
Mon 0.958 · Tue 1.001 · Wed 1.085 · Thu 0.950 · Fri 1.112 · Sat 1.013 · **Sun 0.880**.
Sunday is the weakest day — which matters because every horizon is a Sunday and the +1 window
contains two of them.

### 3.3 The testing check — the decisive fact of the week

From INSP's daily province-level laboratory lines in `npi_summary.json`:

| province | window | samples | positives | samples/day | positivity |
|---|---|---|---|---|---|
| **Ituri** | 2026-09-07 → 09-10 | 1 223 | 173 | 305.8 | 14.1% |
| **Ituri** | 2026-09-13 → 09-19 | 1 311 | **298** | **187.3 (−38.7%)** | **22.7%** |
| **North Kivu** | 2026-09-07 → 09-10 | 586 | 143 | 146.5 | 24.4% |
| **North Kivu** | 2026-09-13 → 09-19 | 1 095 | **133** | **156.4 (+6.8%)** | **12.1%** |

Both provinces' weekly lab positives equal their weekly new confirmed cases exactly (298 and 133),
which is asserted in the script.

- **North Kivu's fall is real.** Throughput *up*, positivity *halved*. A denominator artifact would
  show the opposite. This single fact reverses last run's central claim (+45%/week in North Kivu)
  and is corroborated by the province's own daily series — 12, 21, 21, 27, 20, 18, 14 — which is
  itself mildly declining within the week.
- **Ituri's flat count is the warning.** Throughput *down 38.7%*, positivity *up from 14.1% to
  22.7%*, confirmed cases flat. Ituri's count is now being carried by yield per test rather than by
  test volume. Three further facts point the same way: national suspects in isolation reached a
  **series high of 905–938** on 13–16 September (against 813–851 a week earlier); INSP reports the
  **CTE/CT of Nizi, Mambasa, Lolwa, Kilo, Mangala and Mandima saturated for suspected cases** on
  every day of the week; and Ituri's community-engagement pillar reported from only **8–13 of its
  28 health zones**. The risk this carries is to the **upside** — a throughput catch-up would
  confirm a backlog rather than reveal a decline.

### 3.4 Growth

**Top-down.** For the first time in this outbreak *every* fit is negative:

| fit | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| log-linear, last 4 Saturday-weeks | −0.0274 | 0.0513 | 0.973 |
| log-linear, last 5 Saturday-weeks | −0.0251 | 0.0297 | 0.975 |
| log-linear, last 6 Saturday-weeks | −0.0401 | 0.0213 | 0.961 |
| log-linear, last 8 Saturday-weeks | −0.0133 | 0.0145 | 0.987 |
| **inverse-variance blend of the four** | **−0.0225** | — | **0.978** |
| Poisson GLM + DOW, 21 d | −0.0838 | — | 0.920 |
| Poisson GLM + DOW, 28 d | −0.0245 | — | 0.976 |
| Poisson GLM + DOW, 35 d | −0.0229 | — | 0.977 |
| Poisson GLM + DOW, 42 d | −0.0395 | — | 0.961 |
| **mean of the four daily GLM fits** | **−0.0427** | — | **0.958** |

**Adopted g_top = −0.035/week**, between the two pooled reads (asserted). The 14-day GLM
(−0.2333) is reported but excluded: it is dominated by the single level shift it is being asked to
measure.

**Bottom-up.** New confirmed cases per Saturday-ending week, from INSP provincial cumulatives:

| province | w/e 09-05 | w/e 09-12 | w/e 09-19 | last log-step | share now |
|---|---|---|---|---|---|
| **Ituri** | 354 | 289 | **298** | **+0.031** | 63.1% |
| **North Kivu** | 172 | 269 | **133** | **−0.704** | 28.2% |
| Haut-Uélé | 33 | 30 | 28 | −0.069 | 5.9% |
| Other (Tshopo, Bas-Uélé, South Kivu, Sud Ubangi) | 4 | 8 | 13 | +0.486 | 2.8% |
| **total** | 563 | 596 | **472** | | 100% |

(Provincial cumulatives: Ituri 4 972 → 5 326 → 5 615 → 5 913; North Kivu 828 → 1 000 → 1 269 →
1 402; Haut-Uélé 216 → 249 → 279 → 307 on 08-29, 09-05, 09-12, 09-19. The "Other" residual is
national minus those three: 25 → 29 → 37 → 50, non-decreasing and small, and at 2026-09-19 it
reproduces INSP N°128's Tshopo 39 + Bas-Uélé 7 + South Kivu 3 + Sud Ubangi 1 = 50.)

**Two closure checks re-validate the carried 08-29 / 09-05 values.** (i) Each week's provincial
new-case figures sum exactly to the national weekly new cases (563, 596, 472). (ii) WHO external
situation report 18's independent 21-day provincial totals for 24 Aug – 13 Sep — *"cases fell
25.0% in Ituri (1,338 to 1,004) and 16.7% in Haut-Uele (120 to 100) while rising 76.1% in
Nord-Kivu (314 to 553)"* — match the three Saturday-weeks to 2026-09-12 to within 2%:
Ituri 1 008 vs 1 004, North Kivu 555 vs 553, Haut-Uélé 106 vs 100. The WHO provincial numbers also
sum to its own stated national 1 674. All three checks are asserted in the script.

**Adopted forward provincial weekly log growth**, each damped inside its realised step:

| province | realised last step | other reads | **adopted** | rationale |
|---|---|---|---|---|
| Ituri | +0.031 | 4-wk trend −0.081; WHO 21-d −0.096 | **−0.045** | between them, nearer zero than the WHO read — the flat count sits on a 39% smaller testing denominator |
| North Kivu | −0.704 | 4-wk trend +0.091 | **−0.100** | **damped by a factor of seven**; the positivity collapse at rising volume says the fall is real, but the province was at its highest-ever incidence a fortnight ago |
| Haut-Uélé | −0.069 | 43 → 33 → 30 → 28 | **−0.030** | mild decline |
| Other | +0.486 | — | **+0.050** | INSP names a Tshopo *rebound* (5 cases 17 Sep, 3 on 18 Sep); Dungu newly affected 18 Sep. Small base, kept modest |

### 3.5 The central path

Damped-trend recomposition with **φ = 0.85**, cumulative damping factors 1, 1.85, 2.5725, 3.1866.
Component levels are the anchor-week values after a **20% geometric blend with the previous week** —
the only concession made to the possibility that a single −21% week is partly noise or partly
incomplete reporting. It lifts the national level from 472 to **489.5**, i.e. by **3.7%** (asserted
to be at most 6%). The bottom-up path re-sums the four components at their own adopted rates; the
top-down path applies g_top to the national total; the two are combined **geometrically, bottom-up
weighted 0.55** (last run 0.60 — the weight comes *down* because the component with the testing
confound, Ituri, is now the dominant one).

| step | bottom-up | top-down | **blended** | log growth vs previous |
|---|---|---|---|---|
| +1 | 461.6 | 472.6 | **466.6** | −0.0116 |
| +2 | 439.6 | 458.8 | **448.1** | −0.0403 |
| +3 | 421.9 | 447.3 | **433.2** | −0.0340 |
| +4 | 407.6 | 437.8 | **420.9** | −0.0286 |

The central weekly-equivalent rate runs **472 → 467 → 448 → 433 → 421**, about **−3%/week**.

**No turning point is imposed.** The turn is *read out of the data* — every top-down fit negative,
North Kivu's positivity halved at rising volume. The damping and the sub-realised provincial rates
are the only concessions to mean reversion, and they are the literature-warranted ones. The step-1
median is deliberately close to the anchor week, because one −21% week is not enough to re-level
the series on its own.

**R_eff diagnostic only** (Wallinga–Lipsitch with a gamma generation interval, mean 15.4 d, sd 9.3 d
[Nash et al.]): national anchor-week ratio 0.792 → **0.57**; Ituri last step 1.031 → 1.07;
North Kivu last step 0.494 → **0.10**; central step-1 ratio 0.988 → 0.97. The national and North
Kivu diagnostics are both well below 1 — and the fact that the forecast is *far* less optimistic
than they are is deliberate: a one-week ratio is a badly over-dispersed estimator of R.
**This diagnostic does not generate the forecast.**

### 3.6 Deaths — a data-estimated, lag-blended incident ratio

Symptom-onset-to-death is 9.3 d (8.5–10.1) [Nash et al.] ≈ one reporting week, so deaths in a
window are driven by a blend of that window's and the previous window's case rate. The incident
ratio ψ′ is therefore **estimated under the same blend it is used in** (0.65 × current + 0.35 ×
previous), which removes the bias a naive same-window ratio carries when the case rate is moving —
and the case rate is moving sharply this week, so the correction is large:

| week ending | same-window ψ | lag-blended ψ′ |
|---|---|---|
| 2026-08-22 | 0.557 | 0.530 |
| 2026-08-29 | 0.510 | 0.497 |
| 2026-09-05 | 0.469 | 0.480 |
| 2026-09-12 | 0.503 | 0.513 |
| **2026-09-19** | 0.475 | **0.435** |

Pooled over the last 1 / 2 / 3 / 4 weeks: ψ′ = 0.4346 / 0.4764 / 0.4775 / 0.4822.

**Adopted ψ′₀ = 0.455, drift 0.000/step** — between the anchor week's own 0.4346 and the pooled
two-week 0.4764 (asserted to lie between the 1-week and 4-week pooled values), and revised **down**
from last run's 0.500 because last run over-predicted deaths. Arithmetic check, asserted:
0.455 × (0.65 × 472 + 0.35 × 596) = 0.455 × 515.4 = **234.5** against **224** deaths realised in the
anchor week — **+4.7%**.

**Composition now argues ψ down, not up.** North Kivu's *cumulative* CFR is **60.6%** against
Ituri's **45.7%**; with North Kivu's share of weekly confirmations falling from 45.1% to 28.2%, the
national ratio should drift *down*, the opposite of last run's argument. That is the second,
independent reason the drift is set to zero rather than positive.

Cumulative reported CFR at the anchor: **3 699 / 7 672 = 48.21%**. Implied forecast cumulative CFR:
47.94% → 47.75% → 47.56% → **47.38%** — inside the operating guard rail [43%, 57%] and inside the
historical BDBV band [40%, 54.8%], both asserted at every horizon.

### 3.7 What the qualitative summaries do to the trend and the intervals

The qualitative record is the reason the decline is *damped* rather than extrapolated, and the
reason the upper tail stays fat:

- **No pharmaceutical turning point is possible inside the horizon.** WHO's SAGE concluded on
  2026-08-19 that *"available evidence remains insufficient to support the programmatic use of
  ERVEBO for the prevention of Bundibugyo virus disease and that its efficacy against BVD in humans
  remains unknown"*; ERVEBO is used only under research protocol (Phase 3 trial, BRAVO study,
  off-label with informed consent). The BDBV-specific candidates — Oxford ChAdOx1 and Moderna's
  mRNA candidate — remain in **Phase 1**, with first Oxford results only expected end-September
  2026. The frontline-worker campaign launched at Bunia on 2026-09-19 with MSF support is an
  ERVEBO research campaign, not a protective intervention against BDBV.
- **Responders are unpaid and, in North Kivu, threatened.** INSP repeats on 17–18 September that
  **86.6% of North Kivu's IPC/WASH pillar are not on the payment list**; its police and security
  agents guarding health facilities are unpaid; there are **threats against providers at the
  points of control and against an IPC actor**, repeated again for 19 September; and the security
  pillar transmitted **no data at all** for 18 September.
- **North Kivu's treatment capacity is saturated even as its cases fall.** Standardised-structure
  occupancy ran **96.9% / 95.2% / 98.2% / 95.6%** on 16–19 September with 42–46% of hospitalised
  patients cared for *outside* the standardised structures.
- **Sud Ubangi, the 7th province, still transmits essentially no surveillance data** — all alert
  indicators carried as "not available" again on 19 September. Its epidemiology cannot be
  monitored.
- **Pillar reporting remains patchy**: Ituri's community-engagement reporting covered 8/28 health
  zones (29%) on 17 September and 13/28 (46%) on 19 September, with no numerical data on
  interventions around cases; Haut-Uélé transmitted no continuity-of-care data for 19 September;
  South Kivu is absent from the 18 September provincial alert table.
- **Tshopo is rebounding and the outbreak is still adding geography**: Tshopo 8 → 11 → and INSP
  explicitly describes a *rebound*; Dungu health zone (Haut-Uélé), **bordering South Sudan**,
  became the 63rd affected zone on 18 September.

Net effect: the central trend is left as the data give it (a damped decline, no imposed inflection),
and the regime mixture in §4 is only **mildly tilted to control** (25% control vs 20% expansion) —
a much smaller tilt than the evidence for a decline might suggest, precisely because of the Ituri
ascertainment bottleneck and the list above.

---

## 4. Simulation and the uncertainty budget

400 000 Monte-Carlo paths, seed 20260922. Per step the log weekly-equivalent rate takes the central
increment plus:

| component | value | justification |
|---|---|---|
| step-1 log-level sd | **0.135** | trailing 7/14/21/28-day reads run 472 / 534 / 544 / 540 per week — the level is contested — and INSP reports a completeness fall on the anchor day itself |
| per-step log random walk sd | **0.145** | Funk et al. 2019: calibration degrades rapidly beyond 1–2 weeks |
| persistent growth-offset sd | **0.085** | adopted −0.035/week against a realised −0.233: whether the turn persists is the single most uncertain parameter in the model |
| control regime | p = 0.25, −0.080/step from +2 | the decline may be real and deepen (North Kivu positivity) |
| expansion regime | p = 0.20, +0.080/step from +2 | §3.3 and §3.7: Ituri testing bottleneck at record suspects-in-isolation, saturated North Kivu beds, unpaid and threatened responders, unmonitored Sud Ubangi, Tshopo rebound, no BDBV vaccine |
| observation noise | negative binomial, size 100 (cases) / 80 (deaths) | fitted daily quasi-Poisson dispersion 1.71–2.62 understates weekly noise |
| backlog dump | p = 0.12 per week, lognormal median 110 cases | one 272-case DHIS2 harmonisation in ~13 weeks of reporting (base 0.077), raised for the current Ituri sample-throughput deficit |
| ψ′ spread / walk / drift | 0.085 / 0.048 / 0.000 | realised ψ′ range 0.435–0.530 over five weeks |

All three of the log-scale sds are **raised** from last run (0.110 → 0.135, 0.135 → 0.145,
0.065 → 0.085), in direct response to §8's finding that last run's +1 outturn landed just inside
its lower 90% bound.

Deaths are simulated from ψ′ × (0.65 × current + 0.35 × previous) weekly rate, then the cumulative
path is clipped **path-wise** into the CFR guard rail [43%, 57%] and forced non-decreasing, so no
path can imply an epidemiologically impossible CFR.

The cumulative **median** is redefined as anchor + cumsum(new medians) so the brief's identity
holds exactly; the bounds stay simulation-based, are floored at the anchor, and are only widened if
that redefinition would break the ordering.

**Explicit 50%-band calibration.** Section 8 scores 19 of 44 prior cumulative pairs inside the
nominal 50% band (43.2%) against 41 of 44 (93.2%) inside the nominal 90% band. The 90% band needs
no adjustment. For the 50% band, the half-width scaling that would take 43.2% coverage to 50% under
a normal working assumption is z(0.750)/z(0.716) = 0.6745/0.5729 = 1.177; **half** of that
correction is applied (**CAL50 = 1.09**), because 19/44 is only about one standard error from 50%
and the correction should not overshoot on n = 44. It is applied to DRC only; Uganda's 50% band is
degenerate by construction.

---

## 5. Results

**DRC — anchor 2026-09-19: 7 672 confirmed cases, 3 699 confirmed deaths**

| h | date | d | new cases (50% / 90%) | cumulative cases (50% / 90%) |
|---|---|---|---|---|
| +1 | 2026-09-27 | 8 | **538** (446–646 / 356–816) | **8 210** (8 118–8 318 / 8 028–8 488) |
| +2 | 2026-10-04 | 15 | **458** (357–584 / 265–787) | **8 668** (8 501–8 889 / 8 327–9 210) |
| +3 | 2026-10-11 | 22 | **443** (324–599 / 221–868) | **9 111** (8 851–9 471 / 8 583–10 011) |
| +4 | 2026-10-18 | 29 | **430** (293–620 / 184–974) | **9 541** (9 171–10 075 / 8 803–10 923) |

| h | date | d | new deaths (50% / 90%) | cumulative deaths (50% / 90%) | implied CFR |
|---|---|---|---|---|---|
| +1 | 2026-09-27 | 8 | **237** (190–291 / 144–369) | **3 936** (3 889–3 990 / 3 843–4 068) | 47.94% |
| +2 | 2026-10-04 | 15 | **203** (151–266 / 107–368) | **4 139** (4 049–4 250 / 3 962–4 415) | 47.75% |
| +3 | 2026-10-11 | 22 | **194** (137–271 / 90–405) | **4 333** (4 196–4 514 / 4 067–4 793) | 47.56% |
| +4 | 2026-10-18 | 29 | **188** (123–280 / 76–457) | **4 521** (4 333–4 789 / 4 157–5 218) | 47.38% |

Note the +1 new-case median of **538** against a central weekly rate of 466.6: the +1 window is
8 days (7.880 DOW-weighted days), which alone takes 466.6 → 525, and the 13.7% chance of a backlog
dump in that window carries the median the rest of the way. Per-day the medians are
67.3 → 65.4 → 63.3 → 61.4 cases and 29.7 → 29.0 → 27.7 → 26.9 deaths — a smooth, shallow decline.

**Uganda — anchor 2026-09-06: 20 confirmed cases, 2 confirmed deaths (outbreak ended 2026-07-28)**

Case-free for **93 days (13.29 weeks)** at the forecast date. Rule-of-three upper bound on the
weekly re-introduction hazard = 3/13.29 = **0.226/week**. Adopted hazard ~ LogNormal(ln 0.070, 0.50):
mean 0.079/week, p95 0.159/week — inside the rule-of-three bound (asserted). The median hazard is
nudged from last run's 0.075 to 0.070 because **border pressure has eased**: the DRC health zones
adjoining Uganda are quiet (Aru's last confirmed case 2026-08-28, Ariwara silent since 2026-08-17,
Mahagi ended 2026-07-27).

**Cluster size is now taken from Uganda's own episode rather than from a literature prior**: the
in-repo dashboard records **15 imported + 5 local = 20 confirmed cases**, so the mean total per
introduction is 20/15 = **1.333**, implying a geometric offspring parameter R = 0.250. Deaths use
Uganda's own realised CFR, 2/20 = 10%. **P(≥ 1 newly confirmed Ugandan case within the four
windows) = 36.1%** — higher than last run's 33.0% only because the +1 window is now three weeks
long (anchor 2026-09-06 → first eligible Sunday 2026-09-27), not because the hazard rose.

| h | date | d | new cases (90%) | cum cases (90%) | new deaths (90%) | cum deaths (90%) |
|---|---|---|---|---|---|---|
| +1 | 2026-09-27 | 21 | 0 (0–1) | 20 (20–21) | 0 (0–1) | 2 (2–3) |
| +2 | 2026-10-04 | 28 | 0 (0–1) | 20 (20–22) | 0 (0–1) | 2 (2–3) |
| +3 | 2026-10-11 | 35 | 0 (0–1) | 20 (20–22) | 0 (0–1) | 2 (2–3) |
| +4 | 2026-10-18 | 42 | 0 (0–1) | 20 (20–23) | 0 (0–1) | 2 (2–3) |

Two deliberate, documented conservatisms on the Uganda rows, both required by the brief's rule that
a near-zero median must not collapse the upper bound to zero:

1. **Every "new"-row 90% upper bound is floored at 1 before a running maximum is applied.** The raw
   p95 of new deaths is 0 in a single week, because P(a re-introduction **and** a death from it)
   < 5%; one newly confirmed case or death is the smallest genuine upside there is.
2. **Cumulative upper bounds are floored at anchor + 1** and carried forward as a running maximum,
   so the bands cannot narrow with the horizon. Uganda's +1 window is three weeks long against one
   week for +2..+4, so the raw p95 would otherwise fall back — a feature of the *frame*, not the
   epidemiology.

---

## 6. Change versus the 2026-09-15 run

| quantity | 2026-09-15 run | this run | change |
|---|---|---|---|
| DRC anchor | 7 200 / 3 475 (2026-09-12) | 7 672 / 3 699 (2026-09-19) | +472 / +224 realised |
| central weekly-new direction | **rising ~+5%/wk** (624 → 722) | **falling ~−3%/wk** (467 → 421) | **direction reversed again** |
| North Kivu adopted rate | **+0.220**/week | **−0.100**/week | positivity 24.4% → 12.1% at rising volume |
| bottom-up weight | 0.60 | 0.55 | the confounded component (Ituri) is now dominant |
| ψ′₀ | 0.500 | **0.455** | deaths came in low; composition now argues ψ down |
| step-1 / RW / offset sds | 0.110 / 0.135 / 0.065 | **0.135 / 0.145 / 0.085** | last run's +1 landed at its lower 90% bound |
| cum cases at 2026-10-04 | 9 283 (90% 8 657–10 257) [+3] | **8 668** (8 327–9 210) [+2] | **−615 (−6.6%)** |
| cum cases at 2026-10-11 | 10 022 (90% 9 076–11 625) [+4] | **9 111** (8 583–10 011) [+3] | **−911 (−9.1%)** |
| cum deaths at 2026-10-11 | 4 844 (90% 4 389–5 617) [+4] | **4 333** (4 067–4 793) [+3] | **−511 (−10.6%)** |
| Uganda | median 0, hi90 cum cases 21–24 | median 0, hi90 cum cases 21–23 | cluster size now from Uganda's own 15 imported + 5 local |

The single substantive change is the **turn from "compositional re-acceleration" to "damped
national decline"**. Last week North Kivu had grown for three consecutive weeks at ~+45% and its
test positivity had risen from 15.6% to 24.4%; this week its cases halved and its positivity halved
with them, at *higher* testing volume. That reversal is as well-evidenced as last week's
acceleration was, and it is the reason the whole path moves down ~9–11% at the far horizons.

---

## 7. Self-checks (all 73 pass; the script exits non-zero otherwise)

Ordering `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers;
intervals non-narrowing with horizon on all 8 country × metric × type series; cumulative median =
anchor + cumsum(new medians) and every cumulative bound ≥ anchor on all four country × metric
series; implied cumulative CFR inside both the operating guard rail [43%, 57%] and the historical
BDBV band [40%, 54.8%] at every horizon; every DRC new-case median strictly positive; every Uganda
new-row median zero and no Uganda upper bound collapsed onto the anchor; 16 rows per country;
header exactly as specified; horizon dates are consecutive Sundays on/after the forecast date;
plus the source-reconciliation assertions of §1.3–§1.5 and §3.4.

DRC interval widths, confirming monotone widening:

| series | 50% widths | 90% widths |
|---|---|---|
| cases, new | 200, 227, 275, 327 | 460, 522, 647, 790 |
| cases, cumulative | 200, 388, 620, 904 | 460, 883, 1 428, 2 120 |
| deaths, new | 101, 115, 134, 157 | 225, 261, 315, 381 |
| deaths, cumulative | 101, 201, 318, 456 | 225, 453, 726, 1 061 |

---

## 8. Retrospective calibration of the prior runs

Scoring every prior `forecasts/numbers/*_full.csv` DRC cumulative row whose horizon date now has an
observed value: **44 forecast–outturn pairs**, of which **19/44 = 43%** fall inside the nominal 50%
band and **41/44 = 93%** inside the nominal 90% band. The 90% band is well calibrated; the 50% band
has been mildly over-confident for two consecutive runs, which is why the explicit CAL50 = 1.09
inflation of §4 is applied this run.

All three 90% misses come from the same run, 2026-08-18, and in the same direction —
over-forecasting during the late-August dip:

| run | metric | h | horizon date | median | 90% band | observed |
|---|---|---|---|---|---|---|
| 2026-08-18 | cases | +2 | 2026-08-30 | 6 487 | 6 111–7 037 | **6 100** |
| 2026-08-18 | deaths | +3 | 2026-09-06 | 3 591 | 3 244–4 125 | **3 226** |
| 2026-08-18 | deaths | +4 | 2026-09-13 | 4 036 | 3 535–4 838 | **3 510** |

The 2026-09-15 run's +1 horizon (2026-09-20) is one day beyond the data horizon and is not formally
scorable. **Interim diagnostic:** cumulative cases stood at 7 672 on 2026-09-19, and one further
Sunday at the anchor-week rate with the fitted Sunday index (0.880 × 67.4 ≈ 59) implies ≈ **7 731**
on 2026-09-20, against a predicted median of 7 912 with a 90% band of 7 722–8 178 — i.e. **just
inside its lower 90% bound**. Deaths: 3 699 + ≈ 28 ≈ 3 727 against a predicted 3 820 (90%
3 729–3 941) — **marginally below** its lower 90% bound. That is a clear signal that last run's
central path was too high and its bands too narrow, and it is the direct reason all three log-scale
sds are raised, ψ′ is cut from 0.500 to 0.455, and the 50% band is explicitly inflated this run.

---

## 9. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. Reporting continues in its current form — daily INSP SitReps with the same case definition and
   the same confirmed/probable split. A definitional change or a second DHIS2 harmonisation would
   break the forecast; the latter is priced at 12%/week.
2. **North Kivu's fall is real but does not continue at −70%/week.** The adopted −10%/week is one
   seventh of the realised step. If North Kivu genuinely collapsed toward zero, the +4 cumulative
   would land near the bottom of the 90% band.
3. **Ituri's reported count is roughly flat because its testing throughput is the binding
   constraint, not because transmission has stopped.** The adopted −4.5%/week is deliberately
   nearer zero than the WHO 21-day read (−9.6%/week). If Ituri's sample throughput recovers to its
   early-September level of ~306/day at anything like its current 22.7% positivity, the +1 window
   alone could land near the top of the 90% band. This is the single largest upside risk in the
   forecast and it is *not* symmetric with the downside.
4. ψ′ stays near 0.455. Both the recent trend and the composition shift point the same way (down),
   which is why the drift is zero rather than positive.
5. Sunday remains the weakest reporting day, so the 8-day +1 window is worth 7.880 DOW-weighted
   days.

**Where the data were too thin for a defensible forecast**

- **Uganda.** There is no active transmission and the national dashboard has not been updated since
  2026-07-28 (metadata: *"Updated 56 days ago"*). The anchor rests entirely on WHO external
  situation report 17's restatement of 20/2 as of 2026-09-06; WHO external situation report 18
  (as of 2026-09-13) is in the repository but carries no Uganda update, so the anchor does **not**
  advance. The four horizons are a **re-introduction hazard model**, not an epidemic forecast, and
  should not be read as a statement that transmission is occurring.
- **Sud Ubangi**, the 7th affected province, still transmits **no alert data whatsoever** (all
  indicators "not available" again on 19 September). It contributes 1 confirmed case and 1 death
  and cannot be modelled; it sits inside the "Other" residual and is one of the reasons the
  expansion regime retains 20% weight.
- **Provincial cumulatives before 2026-09-09** are no longer quotable from the current
  `spread_summary.json` narrative window and are carried from the prior reasoning file. They are
  re-validated by two closure checks (§3.4) but they are second-hand within the repository, and a
  bottom-up model that depends on more than three provincial weeks would not be defensible on this
  data.
- **Provincial deaths** are reconstructed from INSP's daily community + intra-CTE decomposition
  rather than from a published provincial death series, so the provincial CFR figures in §3.6 are
  diagnostic rather than a modelling input; the deaths model is national.
- **Sub-provincial (health-zone) dynamics** are not modelled. WHO report 18 shows Ituri's zones
  moving in opposite directions within the province (Rwampara 258 → 106, Bunia 384 → 285, but
  Mongbwalu 50 → 61), and there is no consistent health-zone time series in the repository to fit,
  so each province is treated as a single compartment.
- **The alert series is explicitly unusable as a detection-effort covariate** — the repository's own
  reading is that it *"cannot be read as a stable measure of detection effort"*. Testing volume and
  positivity are used instead, which is why §3.3 carries so much of the analytical weight this run.
