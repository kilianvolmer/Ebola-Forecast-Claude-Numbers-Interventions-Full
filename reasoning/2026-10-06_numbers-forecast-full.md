# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-10-06 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-10-06T00:00Z
**Output CSV** `forecasts/numbers/2026-10-06_full.csv` — 16 rows, DRC only, 27-column header
**Model code** `reasoning/code/2026-10-06_numbers_model.py` (identical copy at
`forecasts/numbers/2026-10-06_numbers_model.py`) — deterministic (seed 20261006,
200 000 Monte-Carlo paths, `numpy.random.default_rng`), prints the whole derivation, scores
every prior run of this deliverable, and exits non-zero if any of its 64 self-checks fails.
Reproduce with:

```
python3 reasoning/code/2026-10-06_numbers_model.py
```

Every value in the CSV is produced by that script. **No forecast number is typed in by hand.**
Each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment; this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected
cases are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables
(`forecasts/spread/`, `forecasts/turning_points/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline — the decline stalled, and the denominator check now points the other way.** The
two-week fall that the 2026-09-22 and 2026-09-29 runs called (596 → 472 → 395 on
Saturday-ending weeks) has reversed. On Friday-ending weeks the series reads **501 → 375 →
453**, a **+20.8%** step into the anchor week. Last run's decisive argument was that national
positivity fell (17.9% → 13.8%) while sample throughput *rose* — a signature that cannot be
produced by a testing artifact. **That signature has now flipped**: over 28 Sep–2 Oct INSP
analysed **1 957 samples (391/day, down ~8%) at 16.7% positivity (up 2.8 pp)**. Confirmations
rose while the denominator fell, so the rise is real and, if anything, understated. The rise is
**compositional**: North Kivu's confirmations went 17.3 → **22.3 per day (+29%)**, it opened a
new health zone (Alimbongo, 2 Oct, 4 cases incl. 2 deaths) and its contact follow-up collapsed
to **60.2%**; Ituri was flat (34.6 → 35.8/day). Against that, the eight-week trend is still
mildly negative, and the mean weekly log step is **−0.048 with a standard error of 0.072** —
statistically indistinguishable from flat. The central path is therefore **near-flat**
(−2.3%/week at +1, damping to −1.4%/week at +4) with **wider bands than last run**. DRC
cumulative confirmed cases **8 442 → 10 304** (90% 9 558–11 616) and deaths **4 080 → 5 001**
(90% 4 645–5 630) by 2026-11-01.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference series**: DRC national daily cumulative confirmed cases / deaths, 2026-05-14 → **2026-10-02** (133 reporting days). Every count in this forecast traces here. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance (scrape of the INSP sitrep mirror `INRB-UMIE/BDBV2026-Data`); the blank 2026-08-05 row |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°136–N°141** verbatim national and **provincial daily** figures for reporting days 27 September – 2 October; the published provincial cumulatives at 2026-09-25, 2026-09-26 and 2026-10-02; daily national samples analysed / positives |
| `data/npi-summaries/npi_summary.json` | INSP daily national samples analysed and positives (28 Sep – 2 Oct); national and provincial **contact-follow-up** rates to 2 October; ring opening and household decontamination in North Kivu; alerts verified / validated / investigated |
| `data/context-summaries/context_summary.json` | the ERVEBO stock-out in Ituri (30 Sep), unswabbed bodies and refusals in Ituri, the Beni morgue incidents in North Kivu, Bas-Uélé stock-outs and resistance, traveller volumes, the `surveillance_data_quality` note on omitted indicators |
| `data/pharma-summaries/pharma_summary.json` | vaccine and treatment-capacity status — used to decide whether any **pharmaceutical intervention effect** is possible inside the window (§5) |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-09-29_full.csv` | retrospective scoring of this deliverable's own prior runs (§7) |
| `reasoning/2026-09-29_numbers-forecast-full.md` | prior forecast — used **as a prior, not copied**; also the carrier for the INSP N°121/N°128 provincial weekly splits for 2026-09-13…09-19 and 2026-09-20…09-26, each of which is re-validated here by exact closure (§1.4) |

**No current-outbreak figure in this document comes from the web.** Web sources are used only
for method, high-level parameters and external forecast context, and each is cited in §1.2.

### 1.2 Method, high-level parameters and external forecast context (web), each checked 2026-10-06

- **Nash RK et al.**, "Ebola virus disease mathematical models and epidemiological parameters:
  a systematic review", *Lancet Infect Dis* 2024;24(12):e762–e773.
  <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract> (also PMID 39127058).
  Random-effect pooled **symptom-onset-to-death 9.3 d (95% CI 8.5–10.1)**, serial interval
  15.4 d (13.2–17.5). The warrant for keeping a *lagged* component in the deaths model
  (`PSI_LAG_W` < 1).
- **Funk S et al.**, "Assessing the performance of real-time epidemic forecasts: a case study of
  Ebola in the Western Area region of Sierra Leone, 2014-15", *PLOS Comput Biol*
  2019;15(2):e1006785.
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785>
  Verbatim: *"Calibration of forecasts from the semi-mechanistic model were good for a maximum
  of one or two weeks, but deteriorated rapidly at longer forecasting horizons."* The warrant
  for `SD_RW` and for damping the trend rather than extrapolating it.
- **Gardner ES Jr & McKenzie E**, "Forecasting Trends in Time Series", *Management Science*
  1985;31(10):1237–1246. <https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237>
  Damped-trend exponential smoothing: *"forecast accuracy can be improved by either damping or
  ignoring altogether trends which have a low probability of persistence."* The warrant for
  `PHI` and `PROV_DAMP`. **φ = 0.85 is a judgement inside the conventional range, not a quoted
  value**; it is held at the value used by the previous nine runs so the runs stay comparable.
- **MacNeil A et al.**, "Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus
  Infection, Uganda", *Emerg Infect Dis* 2010;16(12):1969–1972.
  <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> — *"Of the 43 cases confirmed from
  acute-phase samples, 17 deaths occurred, for a proportion of 40%."*
- **Kratz T et al.**, "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo,
  2012", *PLOS ONE* 2015;10(6):e0129333. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>
  — *"36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)."*
  MacNeil and Kratz together give the **historical BDBV confirmed-case CFR band [40.0%, 54.8%]**
  (`BDBV_CFR_LO` / `BDBV_CFR_HI`), asserted at every horizon and every sampled quantile.
- **External forecast context** (population-level only, used as sanity checks, not as inputs):
  - CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo
    Virus, 2026", *MMWR* 75(22), published 2026-06-11.
    <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> — 90-day projections to 2026-08-22
    under four isolation-coverage scenarios; ≥4 000 deaths had probability **69%** under poor
    (20%) isolation, **22%** under moderate (50%) and **3%** under high (70%), and ≥10 000 cases
    **85%** under poor and **6%** under high. At CDC's own horizon (2026-08-22) the in-repo
    series stood at **5 514 confirmed cases and 2 642 confirmed deaths** — below both of those
    thresholds, so the realised path was *slower* than CDC's poor-isolation scenario. The series
    crossed 4 000 deaths only on **2026-09-30**, about six weeks after that horizon, and is
    forecast here to pass 10 000 cases around **2026-10-25 to 11-01**. The realised path
    therefore sits between CDC's "poor" and "moderate" isolation scenarios. That is consistent
    with the **partial** control this forecast centres on, and it is why neither a strong turn
    nor renewed exponential growth is centred.
  - "Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus
    in Ituri Province, DR Congo…: a recalibrated stochastic modelling study", *Lancet Infect
    Dis*, published 2026-06-25, DOI 10.1016/S1473-3099(26)00320-8.
    <https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext>
    — central scenario projected a median 990 cumulative confirmed cases by 2026-06-24
    (90% PI 709–1 293). The series was at **1 155 on 2026-06-24**, i.e. inside that interval but
    above its median. Noted as calibration history only; it anchors nothing here.
  - epiforecasts, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak",
    <https://epiforecasts.io/BVDOutbreakSize/v1/> — last updated 2026-09-09 with data to
    2026-09-06, therefore **stale relative to this anchor** and not used as an input. It is
    cited for one methodological caution it documents: the INSP sitreps **stopped publishing the
    daily new-suspected-case count on 2026-08-06**, so suspect-side series are frozen and only
    the confirmed series (this forecast's target) remains continuous.
  - WHO Disease Outbreak News, "Ebola disease caused by Bundibugyo virus – Democratic Republic
    of the Congo" (DON618), published **2026-09-25**, data as of 2026-09-23.
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618> — reports **7 890
    confirmed cases and 3 799 deaths (CFR 48.1%)** as of 23 September. That is an exact match to
    the in-repo series row for 2026-09-23 (7 890 / 3 799). **External agreement check: no
    disagreement with the reference series.**

### 1.3 Anchor

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The CSV ends **2026-10-02**, and the latest INSP reporting
day represented anywhere in the qualitative summaries is also 2026-10-02 (SitRep **N°141**,
published 2026-10-03). There is no sitrep for reporting day 3–5 October in the repository, so
**the anchor is exactly the last CSV row.**

> **DRC anchor — 2026-10-02: 8 442 confirmed cases, 4 080 confirmed deaths (reported CFR 48.33%).**
> 2026-10-02 is a **Friday**, so every fitted 7-day window below is day-of-week neutral.

Other countries are out of scope for this deliverable: `country` = `DRC` only, per the brief.

### 1.4 Source agreement at the anchor — five checks, all exact and all asserted in the script

**(a) Daily reconciliation.** INSP's national daily counts quoted verbatim in
`spread_summary.json` for reporting days 27 September – 2 October — cases **49, 55, 53, 76, 76,
66** (= 375) and deaths **23, 30, 28, 36, 24, 38** (= 179) — reproduce the CSV day-differences
exactly, and INSP N°141 states the cumulative totals as *"8,442 confirmed cases and 4,080
confirmed deaths (case fatality 48.3%)"*, matching the CSV row for 2026-10-02.

**(b) Provincial closure at both ends of the anchor week.** INSP's provincial cumulatives sum
exactly to the national total at **2026-09-26** (6 155 + 1 523 + 331 + 43 + 10 + 3 + 2 =
**8 067**) and at **2026-10-02** (6 370 + 1 657 + 352 + 48 + 10 + 3 + 2 = **8 442**). All seven
components at both ends are separately published by INSP in the provincial records — this is
not a reconstruction that only closes on the total.

**(c) A third, independent closure.** The provincial cumulatives at **2026-09-25** (6 098 +
1 506 + 328 + 43 + 9 + 3 + 2 = **7 989**) also close exactly, which is what makes the
Friday-ending provincial anchor week (§3.4) buildable. Of these, North Kivu 1 506, Haut-Uélé 328
and Tshopo 43 are published; Ituri 6 098 and Bas-Uélé 9 are the residuals forced by the closure,
and Ituri's is then corroborated independently because the published Ituri daily counts for
26 Sep – 2 Oct (57, 27, 36, 32, 43, 49, 28 = 272) rebuild 6 098 → **6 370**, the published
figure.

**(d) Laboratory closure.** INSP's national daily lab lines for 28 Sep – 2 Oct give positives
**55, 53, 76, 76, 66** — identical to the national new-confirmed-case counts for the same days,
so "new confirmed case" and "positive sample" are the same object in this series.

**(e) Anchor day-of-week.** 2026-10-02 is a Friday; every weekly window used below contains
each weekday exactly once.

---

## 2. Frame

| horizon | horizon_date | days_from_anchor | span of the `new` window |
|---|---|---|---|
| +1 | 2026-10-11 | **9** | **9 d — bridging interval 2026-10-03 … 2026-10-11 inclusive** |
| +2 | 2026-10-18 | 16 | 7 d |
| +3 | 2026-10-25 | 23 | 7 d |
| +4 | 2026-11-01 | 30 | 7 d |

These are the first four Sundays strictly after `forecast_date` 2026-10-06. Because the anchor
is a **Friday**, the **+1 window is 9 days, not 7**: a full week plus an extra Saturday and an
extra Sunday. Spans sum to 30 = `days_from_anchor` at +4 (asserted). This is the longest
bridging window this deliverable has had, and it is the main reason the +1 `new` numbers look
large beside last run's.

---

## 3. Reading the dynamics

### 3.1 The national weekly series (Friday-ending, day-of-week neutral)

| week ending | new cases | new deaths | ψ = deaths/cases | ratio vs prev |
|---|---|---|---|---|
| 2026-08-14 | 634 | 356 | 0.562 | — |
| 2026-08-21 | 615 | 334 | 0.543 | 0.970 |
| 2026-08-28 | 487 | 256 | 0.526 | 0.792 |
| 2026-09-04 | 577 | 272 | 0.471 | 1.185 |
| 2026-09-11 | 591 | 303 | 0.513 | 1.024 |
| 2026-09-18 | 501 | 239 | 0.477 | 0.848 |
| 2026-09-25 | 375 | 176 | 0.469 | **0.749** |
| **2026-10-02 (anchor)** | **453** | **228** | **0.503** | **1.208** |

> Mean weekly log step over the last 7 steps = **−0.0480**, sd 0.190, **se 0.072**.
> 95% interval for the mean step **[−0.188, +0.092]**, i.e. weekly ratio **[0.828, 1.097]**.
> **The trend is not statistically distinguishable from flat.** This single fact is what
> `SD_OFFSET` prices and is the main reason the bands are wider than last run's.

**Level.** Trailing weekly-equivalents ending at the anchor: 7 d **453**, 14 d 414, 21 d 443,
28 d 480. Unlike last run — where 395 / 414 / 434 / … was strictly monotone and so looked like a
genuine sustained decline — this ordering is **not monotone**. The current level is genuinely
ambiguous, which is what `LEVEL_BLEND_PREV` prices.

### 3.2 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump in this outbreak is the **2026-07-22
  DHIS2 harmonisation** of the Ituri and North Kivu provincial databases (+369 cases /
  +236 deaths in the CSV that day). Every week used to fit growth here begins **2026-08-08 or
  later** — asserted in the script, so the adjustment is *proved* irrelevant rather than applied
  blind.
- **Right-truncation.** INSP publishes cumulative totals daily and every fitted window is a full
  7 days, so no partial week is ever compared with a full one.
- **A mis-scraped non-target column, deliberately not read as signal.** As documented last run,
  `national_suspected_cases_in_isolation` carried INSP's *daily samples analysed* rather than
  patients in isolation for 23–25 September. The target columns are unaffected; the column is
  not used.
- **Indicators INSP has stopped publishing.** `context_summary.json` (`surveillance_data_quality`,
  national, 27 Sep – 2 Oct) records that the **active-health-zone count** was omitted from N°136
  and N°140, and that provincial point-of-entry traveller components did not reconcile with the
  published global total on 27 September, so Africa CDC carries values forward. None of these is
  a model input; they are noted because they show the sitrep's *non-target* fields degrading
  while the confirmed-case/death fields stay complete.

### 3.3 The testing check — the decisive fact of the week, and it has flipped sign

National sample throughput and positivity, from INSP's daily lab lines
(`npi_summary.json`, `spread_summary.json`):

| day | samples analysed | positive | positivity |
|---|---|---|---|
| 28 Sep | 380 | 55 | 14.5% |
| 29 Sep | 328 | 53 | 16.2% |
| 30 Sep | 474 | 76 | 16.0% |
| 1 Oct | 452 | 76 | 16.8% |
| 2 Oct | 323 | 66 | **20.4%** |
| **28 Sep – 2 Oct** | **1 957** | **326** | **16.66%** (391.4/day) |
| *22–26 Sep (previous week)* | *2 123* | *294* | *13.85%* (424.6/day) |

> Throughput **down ~8%**, positivity **up 2.8 pp**, confirmations **up**.
> A denominator artifact would show the opposite signs. **The rise in confirmed cases is not a
> testing artifact; if anything the lower throughput understates it.** Asserted in the script.

This is the exact mirror image of last week's finding, and it is why last week's steep decline
is not extrapolated.

### 3.4 Provincial decomposition (bottom-up)

Three exactly-closing, non-overlapping, contiguous windows. A and B are Saturday-ending weeks
built from INSP N°121 / N°128 / N°135; C is the six days from N°135 to N°141. All three sum
exactly to the national day-differences (asserted), and A and B are the same two windows the
previous run used, so the two runs' provincial reads are directly comparable.

| window | days | Ituri | North Kivu | Haut-Uélé | Other | total |
|---|---|---|---|---|---|---|
| A 2026-09-13…09-19 | 7 | 298 | 133 | 28 | 13 | **472** |
| B 2026-09-20…09-26 | 7 | 242 | 121 | 24 | 8 | **395** |
| C 2026-09-27…10-02 | 6 | 215 | 134 | 21 | 5 | **375** |

Per-day rates and the adopted growth, with window centres at −16, −9 and −2.5 days from the
anchor (so the 1-step gap is 6.5 d = 0.929 wk and the 2-step gap is 13.5 d = 1.929 wk):

| province | A/day | B/day | C/day | 1-step log/wk | 2-step log/wk | **adopted** |
|---|---|---|---|---|---|---|
| **Ituri** | 42.57 | 34.57 | 35.83 | +0.0386 | −0.0893 | **−0.0127** |
| **North Kivu** | 19.00 | 17.29 | **22.33** | **+0.2759** | +0.0838 | **+0.0899** |
| Haut-Uélé | 4.00 | 3.43 | 3.50 | +0.0222 | −0.0692 | **−0.0118** |
| Other (Tshopo, Bas-Uélé, South Kivu, Sud Ubangi) | 1.86 | 1.14 | 0.83 | −0.3401 | −0.4155 | **0.0000** |

The adopted rate is a **rule, not a per-province judgement**, so the bottom-up path cannot be
tuned province by province:

```
r̂_p      = PROV_STEP1_WEIGHT × (1-step log/wk) + (1 − PROV_STEP1_WEIGHT) × (2-step log/wk)
adopted_p = PROV_DAMP × r̂_p                        [PROV_STEP1_WEIGHT = 0.50, PROV_DAMP = 0.50]
adopted_Other = max(adopted_Other, OTHER_FLOOR)     [OTHER_FLOOR = 0.0]
```

`OTHER_FLOOR = 0.0` is the one component-specific judgement and it is documented: "Other" runs
at 5–13 cases/week, so its realised step is noise, and it is the **geographic-expansion
channel**. Projecting a decline there is not defensible, so it is floored at flat.

The provincial **levels** are the Friday-ending anchor week, rebuilt from the published
cumulatives at 2026-09-25 and 2026-10-02 (§1.4c): Ituri 272, North Kivu 151, Haut-Uélé 24,
Other 6 — **summing to 453**, the national anchor week (asserted).

Implied bottom-up national step-1 growth, arithmetic in full:

```
272·e^(−0.0127) + 151·e^(+0.0899) + 24·e^(−0.0118) + 6·e^0
  = 268.6 + 165.2 + 23.7 + 6.0 = 463.5
g_bu = ln(463.5 / 453) = +0.0229 /week   (ratio 1.023)
```

### 3.5 Top-down growth

Log-linear OLS on log(weekly new cases), Friday-ending windows:

| window | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| last 4 weeks | −0.1087 | 0.0704 | 0.897 |
| last 5 weeks | −0.0939 | 0.0415 | 0.910 |
| last 6 weeks | −0.0520 | 0.0364 | 0.949 |
| last 8 weeks | −0.0562 | 0.0193 | 0.945 |
| **inverse-variance blend** | **−0.0631** | — | **0.939** |

Poisson GLM on daily new cases, linear trend (per week) + day-of-week dummies, IRLS:

| window | slope (log/week) | weekly ratio |
|---|---|---|
| last 21 days | −0.0542 | 0.947 |
| last 28 days | −0.1129 | 0.893 |
| last 35 days | −0.0933 | 0.911 |
| last 42 days | −0.0498 | 0.951 |
| **mean of the four** | **−0.0775** | **0.925** |

**Adopted `g_top` = midpoint of the two pooled reads = −0.0703/week (ratio 0.932)** — a rule, so
the two fit families get equal say; asserted to lie between them. All eight fits remain
negative — the *longer* history still says decline — but every one of them is shallower than the
corresponding fit last run, and the ordering has changed in a diagnostic way: the **21-day
Poisson read, which last run was by far the steepest of the eight at −0.2076, is now −0.0542**,
the third-shallowest. A declining series whose most recent slice is among its shallowest reads
is a decline that has stopped steepening.

### 3.6 The central path

```
g_cen = BOTTOM_UP_WEIGHT · g_bu + (1 − BOTTOM_UP_WEIGHT) · g_top
      = 0.50 · (+0.0229) + 0.50 · (−0.0703) = −0.0237 /week   (ratio 0.977)
```

`BOTTOM_UP_WEIGHT = 0.50`, **down from 0.60**. Last run the two reads agreed to the fourth
decimal place and the weight was immaterial; this run they **straddle zero** and differ by
9.3 pp/week, so the blend is doing real work. When that is true the blend should not be tilted
toward the read that uses the least history, so the weight returns to an even split. (Sensitivity:
at 0.60 the central would be −0.0157/week and the +4 cumulative-case median would rise by ≈70;
at 0.40, −0.0318/week and it would fall by ≈70. The choice is worth about ±0.7% at +4 — smaller
than one step of the random walk.)

**Level.** `LEVEL_BLEND_PREV = 0.20` (up from 0.12):

```
L₀ = 453^0.80 × 375^0.20 = 436.2      (−3.7% on the anchor week)
```

The blend is larger than last run's because the two most recent weekly reads disagree by 19% in
log and the trailing 7/14/21/28-day reads are not monotone (§3.1). **Independent cross-check,
asserted in the script:** the 21-day trailing weekly mean is **443.0**, only **1.5%** above
L₀ — two different routes (geometric blend of two weeks; flat mean of three) land on the same
level.

**Damped trend**, `PHI = 0.85`, cumulative factors D = 1, 1.85, 2.5725, 3.1866:

| step | rate = L₀·e^(g_cen·D) | weekly-equivalent new cases |
|---|---|---|
| +1 | 436.2 · e^(−0.0237) | **426.0** |
| +2 | 436.2 · e^(−0.0439) | **417.5** |
| +3 | 436.2 · e^(−0.0610) | **410.4** |
| +4 | 436.2 · e^(−0.0755) | **404.5** |

i.e. 453 → 426 → 417 → 410 → 404, about **−2.3%/week at +1 easing to −1.4%/week at +4**.

**No turning point is imposed, in either direction.** The near-flat central is not a judgement
that the outbreak has stopped declining; it is what the two structural reads give when they
straddle zero. Damping (`PHI`) and `PROV_DAMP` are the only concessions to mean reversion, and
they are the literature-warranted ones. Note what damping does *this* week: because the
bottom-up read is positive, damping pulls the central path **down**, not up — the same rule that
protected against over-extrapolating the decline last week protects against over-extrapolating
the rebound now.

### 3.7 Deaths

`PSI_LAG_W` is raised from 0.65 to **0.75** this run, and the reason is evidential rather than
statistical. Between **57% and 79%** of each day's confirmed deaths in the anchor week were
**community deaths ascertained by post-mortem swab** (INSP N°136–141: 18/23, 17/30, 22/28,
28/36, 19/24, 22/38). For those, the case and the death are confirmed on the **same reporting
day**, so most reported deaths carry no reporting lag behind their own confirmation at all.
Nash et al.'s 9.3-day onset-to-death still motivates a lagged component for the intra-CTE
deaths, which is what the remaining 0.25 represents.

```
ψ′_t = deaths_t / (0.75·cases_t + 0.25·cases_{t−1})
```

| week ending | same-window ψ | lag-blended ψ′ |
|---|---|---|
| 2026-09-04 | 0.4714 | 0.4905 |
| 2026-09-11 | 0.5127 | 0.5157 |
| 2026-09-18 | 0.4770 | 0.4565 |
| 2026-09-25 | 0.4693 | 0.4330 |
| **2026-10-02** | **0.5033** | **0.5260** |

Pooled over the last 1 / 2 / 3 / 4 / 5 weeks: **0.5260 / 0.4810 / 0.4716 / 0.4849 / 0.4861**.

**Adopted `PSI0` = midpoint of the 2-week and 5-week pools = 0.4835** (a rule; asserted to lie
between them). Arithmetic check, asserted in the script:

```
0.4835 × (0.75·453 + 0.25·375) = 0.4835 × 433.5 = 209.6   vs 228 realised   → −8.1%
```

That −8.1% is larger than last run's −1.8% and is **deliberate**: the anchor week realised
ψ′ = 0.5260, above *every* pooled value, and shrinking a high week toward the pool is the whole
point of pooling. `PSI_SPREAD` (0.080) and `PSI_WALK` (0.045) carry the residual — a path whose
ψ′ sits at the anchor week's 0.5260 is about 0.55 sd out, well inside the bulk.

**`PSI_DRIFT` is derived, not free.** Provincial cumulative CFRs at the anchor are Ituri 46.0%
(2 933/6 370), North Kivu **59.1%** (979/1 657), Haut-Uélé 41.5%, Other 33.3%. Weighting them by
the projected provincial case mix gives a composition-weighted CFR of **0.4998** now and
**0.5101** after the 3.187 damped steps to +4 — an implied **+0.00257/step**. Only half is taken
(`PSI_DRIFT_DAMP = 0.50`, because the composition shift rests on the already-damped provincial
rates and the provincial CFRs are *cumulative*, not incident, ratios), giving
**`PSI_DRIFT` = +0.00129/step** — about 1.1% of ψ′'s level over the whole four weeks. It is the
only non-zero drift in the deaths model.

Implied cumulative reported CFR at the medians runs **48.42% → 48.46% → 48.51% → 48.54%**
against 48.33% at the anchor — essentially flat, inside the operating guard rail [43%, 57%] and
inside the historical BDBV band [40.0%, 54.8%], both asserted at the 5th, 50th and 95th
percentile of every horizon.

---

## 4. Simulation — one joint predictive distribution

200 000 Monte-Carlo paths, seed 20261006. On each path the log weekly-equivalent case rate at
step *k* is

```
log rate_k = log(L₀) + g_cen·D_k + ε_level + offset·D_k + g_regime·(D_k − 1) + RW_k
```

so that `new` and `cumulative` at all four horizons come from **one joint distribution**, and
the CSV reports its marginal quantiles. Deaths on the same path are
`ψ_k · (0.75·rate_k + 0.25·rate_{k−1})`, with `rate_0` = the observed anchor week (453). The +1
window is scaled by its day-of-week-weighted length (§4.3).

| component | parameter | value | what it rests on |
|---|---|---|---|
| step-1 log-level shock (drawn once, carried to all four steps) | `SD_LEVEL1` | **0.135** (was 0.125) | the 375 → 453 reversal and the non-monotone trailing reads mean the current rate is less well pinned down than last week |
| per-step log random walk (fresh each step, accumulates) | `SD_RW` | 0.145 | Funk et al. 2019 — calibration "deteriorated rapidly at longer forecasting horizons" |
| persistent growth offset (drawn once, weight `D_k`) | `SD_OFFSET` | **0.100** (was 0.085) | the mean weekly log step is −0.048 with **se 0.072**; the two structural reads (+0.023, −0.070) straddle zero. The trend's sign is not established, so the offset must be able to express either |
| control regime, from +2 | `P_CONTROL`, `G_CONTROL` | **0.24** (was 0.28), −0.080/step | the eight top-down fits are all still negative and response capacity is being added; but last week's decisive control evidence reversed, so the weight is cut |
| expansion regime, from +2 | `P_EXPANSION`, `G_EXPANSION` | **0.28** (was 0.22), **+0.090** (was 0.085) | §5 — North Kivu +29%/day-rate, a new health zone, NK contact follow-up at 60.2%, positivity rising at lower throughput. **First run in which expansion outweighs control** |
| observation noise | `NB_SIZE_CASES` / `_DEATHS` | 100 / 80 | weekly CV 10.0% / 11.2%; fitted daily quasi-Poisson dispersion understates weekly noise |
| backlog dump | `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.11/week, 110 cases, 0.55, 0.60 deaths per dumped case | one documented dump in ~19 weeks = 0.053 base, raised because Ituri still attributes unswabbed bodies to want of inputs/teams at Mandima and INSP N°141 reports **493 Ituri confirmed deaths still to be allocated by health zone**. The dump carries deaths at 0.60/case because the 2026-07-22 dump did (236/369 = 0.64) — retrospective case-finding is dominated by post-mortem confirmations. Without this the upper tail would imply an implausibly low CFR on exactly the paths where a dump lands |
| ψ′ level spread / walk / drift | `PSI_SPREAD`, `PSI_WALK`, `PSI_DRIFT` | 0.080 / 0.045 / +0.00129 | realised lag-blended ψ′ spans 0.4330–0.5260 over five weeks |
| CFR guard rail | `CFR_LO`, `CFR_HI` | 0.43, 0.57 | applied **path-wise** to cumulative deaths, which are also forced non-decreasing, so no path implies an impossible CFR |

**Dependence between horizons.** Three components are explicitly persistent and are what makes
the cumulative bands widen faster than the `new` bands: the **step-1 level shock** (drawn once,
carried to all four steps), the **growth offset** (drawn once, applied with weight `D_k`), and
the **regime** (drawn once, applied from +2 with weight `D_k − 1`). Only the random walk and the
observation noise are fresh at each step, and the random walk accumulates as √k. The result is
strong positive dependence: if the trend is steeper than the central read, it is steeper at
every horizon, not independently re-drawn each week — which is the epidemiologically honest
structure and is what makes `cumulative` quantiles legitimate to report separately from the sum
of `new` quantiles.

**What the joint distribution says about named scenarios** (printed by the script):

| scenario | probability |
|---|---|
| +4 weekly new cases < 300 (the pre-anchor decline resumes and holds) | **0.241** |
| +4 weekly new cases > 550 (a clear resurgence) | **0.291** |
| cumulative cases at +4 above 11 000 | 0.162 |
| cumulative cases at +4 below 9 500 (a sharp *sustained* turn, ≈−20%/wk) | 0.035 |
| cumulative deaths at +4 above 5 000 | 0.502 |
| at least one backlog-style retrospective dump inside the 30 days | 0.393 |

That the decline-resumes and resurgence scenarios carry nearly equal weight (24% vs 29%) is the
intended expression of §3.1's finding that the trend is not distinguishable from flat.

### 4.3 Day-of-week index and the 9-day bridging factor

Fitted on the 56 days (8 complete weeks) ending at the anchor, then **shrunk 50% toward 1.0**
(`DOW_SHRINK = 0.50`) because each index rests on 8 observations and the *pattern* is stable but
its *magnitude* is not:

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|---|---|---|---|---|---|---|---|
| cases/day | 70.4 | 73.3 | 83.8 | 73.5 | 80.0 | 80.5 | 67.8 |
| raw index | 0.931 | 0.969 | 1.108 | 0.972 | 1.058 | 1.065 | 0.896 |
| **index used** | 0.966 | 0.985 | 1.054 | 0.986 | 1.029 | **1.032** | **0.948** |
| deaths index used | 1.013 | 0.997 | 0.976 | 0.942 | 1.013 | **1.039** | **1.022** |

The +1 window 2026-10-03 … 2026-10-11 is a full week plus an extra **Saturday and Sunday**:

```
cases : day-of-week-weighted days = 7 + 1.032 + 0.948 = 8.981  → F1_CASES  = 8.981/7 = 1.2829
deaths: day-of-week-weighted days = 7 + 1.039 + 1.022 = 9.061  → F1_DEATHS = 9.061/7 = 1.2944
```

So the +1 `new` medians are, to first order, `426.0 × 1.2829 = 546.6` cases and
`0.4848 × (0.75·426.0 + 0.25·453) × 1.2944 = 271.6` deaths; the remaining ≈13 cases and ≈7
deaths in the reported medians (560 / 279) are the 13.5% chance of a backlog dump landing inside
a 9-day window pulling the median up.

### 4.4 Interval calibration

§7 scores **60** prior DRC cumulative forecast–outturn pairs: **27/60 = 45.0%** inside the
nominal 50% band and **55/60 = 91.7%** inside the nominal 90% band. The 90% band is well
calibrated and is left alone. For the inner bands, the half-width scaling that would take 45.0%
coverage to 50% under a normal working assumption is z(0.750)/z(0.725) = 0.6745/0.5978 =
**1.1284**; **half** of that is applied (`CAL_HALF = 0.5` → **`CAL50 = 1.0642`**, capped by
`CAL50_CAP = 1.20`), because 27/60 is within one standard error of 50% and the correction should
not overshoot on n = 60. The correction is applied in full to every band at or below 50% and
tapered linearly to 1.000 at the 90% band.

---

## 5. Intervention effects inside the window — assessed, not assumed

**Pharmaceutical: no curve-bending effect is possible inside these four weeks, and none is
modelled.** From `pharma_summary.json` and `context_summary.json` (Africa CDC / INSP, reporting
days to 2026-10-02): ERVEBO is deployed only to front-line providers and as *compassionate*
vaccination, in numbers that are negligible against province-scale populations — **Bas-Uélé
1 147 people vaccinated = 8.7% of a 13 202 target** (2 Oct), **Ituri cumulative 817** (30 Sep),
Sud Ubangi 300 doses acquired, Viadana's compassionate vaccination opened on 2 Oct with **13
people**. Supply is going backwards in the epicentre: a **temporary ERVEBO stock-out halted
vaccination and the associated research activity in Ituri on 30 September**, and INSP published
no vaccination figure for Ituri on 1 or 2 October. Reported vaccination gaps include
non-operational ultra-cold-chain units, no validated micro-plan and no available vaccination
funds in Bas-Uélé, and a PPL/TPL target still to be redefined in Ituri. **Nothing in the
repository dated on or before the cutoff reports a BDBV-effective vaccine or therapeutic in
programmatic use**; the ERVEBO/Bundibugyo question is an evaluation, not a deployed
intervention. No pharmaceutical term enters the model.

**Non-pharmaceutical: capacity is being added, but the measurable indicators moved the wrong
way** — which is why `P_EXPANSION` (0.28) exceeds `P_CONTROL` (0.24) for the first time in this
deliverable. All items in-repo and dated inside the anchor week:

- **National contact follow-up fell to 73.1%** on 2 October (23 876 of 32 654), down from 81.3%
  the previous day and far below the 95% operational target, after a mid-week recovery
  (74.7% → 75.9% → 82.0% → 78.7% → 80.6% → 81.3% → **73.1%**). **North Kivu collapsed to 60.2%**
  (8 793/14 595) — the lowest provincial rate of any major province all week.
- **North Kivu ring opening fell to 60.0%** (15 of 25 expected rings, 2 Oct, from 83.3% on
  27 Sep), and **household decontamination to 23.3%** (7 of 30), INSP attributing it explicitly
  to *community resistance combined with a lack of teams and of mobility*; no decontaminated
  household received a kit on 1 or 2 October.
- **A new health zone was affected**: Alimbongo (North Kivu) on 2 October, with 4 confirmed
  cases including 2 deaths — the first new zone in over a week, taking the national count to
  **64 of 167 health zones (38.3%)** in seven provinces.
- **Ituri**: 10 of its bodies went unswabbed on 2 October for want of inputs/teams at Mandima or
  family refusal; 49 of 69 safe-burial alerts (71.0%) led to a burial; INSP lists persisting
  resistances at Bambu, Rwampara, Mangala and Fataki; a validated live suspected case again
  refused transfer (Mankoko 2, Mambasa).
- **North Kivu**: the security pillar again had to restore order at the Beni general referral
  hospital morgue on 1 October, where a family was attempting to recover a confirmed case's body
  by force.
- **Bas-Uélé** still has **no standardised treatment centre and no ambulance**; chlorine stock
  25 kg, diesel out of stock; a school-vaccination rumour at Titule caused parents to withdraw
  children from school (28–29 Sep).
- Traveller volumes through monitored points remain very high (**268 489 on 2 October**), with
  Haut-Uélé, Bas-Uélé, South Kivu and Sud Ubangi transmitting no point-of-entry report at all.

**Against that**, and the reason `P_CONTROL` stays at 0.24 rather than lower: all eight
top-down fits are still negative; alert investigation ran at ~100% every day of the week with
207–255 suspected cases transferred to treatment/transit centres daily; the Mabalako/Mangina
treatment centre was validated by the local security council on 2 October; the CTE Meteo
extension (to 30 beds), the Bafwasende CTE, the Kongakonga isolation site and the Buta transit
centre are all under construction; and Tshopo is in an INSP-described *accalmie*.

**So the model assumes no net NPI-driven inflection inside the window**: the central path is the
statistical trend, and the NPI evidence enters only through the regime mixture and the interval
widths.

---

## 6. Results

**DRC — anchor 2026-10-02: 8 442 confirmed cases, 4 080 confirmed deaths**

| h | horizon_date | d | span | **new cases** median | 50% | 80% | 90% |
|---|---|---|---|---|---|---|---|
| +1 | 2026-10-11 | 9 | 9 d | **560** | 465–672 | 400–780 | 367–850 |
| +2 | 2026-10-18 | 16 | 7 d | **431** | 336–547 | 276–665 | 246–745 |
| +3 | 2026-10-25 | 23 | 7 d | **426** | 315–571 | 246–724 | 214–834 |
| +4 | 2026-11-01 | 30 | 7 d | **422** | 296–595 | 222–785 | 188–927 |

| h | **cumulative cases** median | 50% | 80% | 90% |
|---|---|---|---|---|
| +1 | **9 002** | 8 907–9 114 | 8 842–9 222 | 8 809–9 292 |
| +2 | **9 441** | 9 267–9 647 | 9 149–9 845 | 9 088–9 979 |
| +3 | **9 874** | 9 605–10 203 | 9 428–10 528 | 9 336–10 751 |
| +4 | **10 304** | 9 924–10 782 | 9 681–11 272 | 9 558–11 616 |

| h | **new deaths** median | 50% | 80% | 90% |
|---|---|---|---|---|
| +1 | **279** | 235–332 | 205–385 | 190–419 |
| +2 | **211** | 165–270 | 136–328 | 120–368 |
| +3 | **209** | 155–281 | 122–356 | 105–410 |
| +4 | **208** | 146–293 | 109–387 | 92–456 |

| h | **cumulative deaths** median | 50% | 80% | 90% | implied CFR |
|---|---|---|---|---|---|
| +1 | **4 359** | 4 315–4 412 | 4 285–4 465 | 4 270–4 499 | 48.42% |
| +2 | **4 575** | 4 493–4 674 | 4 437–4 769 | 4 409–4 833 | 48.46% |
| +3 | **4 790** | 4 661–4 946 | 4 576–5 101 | 4 533–5 208 | 48.51% |
| +4 | **5 001** | 4 820–5 230 | 4 703–5 464 | 4 645–5 630 | 48.53% |

The CSV carries all nine nested bands (10%…90%); the three shown here are a readable subset.

**Reading the medians.** Per day: cases **62.2 → 61.6 → 60.9 → 60.3** against 64.7/day in the
anchor week; deaths **31.0 → 30.1 → 29.9 → 29.7** against 32.6/day. The +1 new-case median of
560 against a central weekly rate of 426.0 is almost entirely the **9-day bridging window**
(426.0 × 1.2829 = 546.6, §4.3); the remaining ≈13 is the 13.5% chance of a backlog dump landing
inside it.

**Two independent sanity checks on the +4 cumulative-case median** (neither used to fit):
replaying the last 30 days verbatim gives 8 442 + (8 442 − 6 342) = **10 542**; replaying the
last 14 days at their own rate gives 8 442 + 59.1×30 = **10 215**. The reported median
**10 304** sits between them, nearer the 14-day read — which is where a mildly declining series
should sit. For deaths the same two checks give **5 088** and **4 946** against the reported
**5 001**.

**Why the cumulative medians are not anchor + Σ(new medians).** Only at +1 do they coincide
(8 442 + 560 = 9 002, and the same holds at *every* one of the 19 quantiles — enforced exactly).
At +2..+4 the CSV reports the **marginal quantiles of the joint distribution**, and quantiles do
not add: anchor + Σ(new medians) gives 9 433 / 9 859 / 10 281 against the reported
9 441 / 9 874 / 10 304 (deaths: 4 570 / 4 779 / 4 987 against 4 575 / 4 790 / 5 001). The 8–23
case gap is the expected consequence of positively dependent, right-skewed weekly increments.
Every *path* still satisfies cumulative = anchor + Σ(new) exactly, by construction.

**Interval widths — monotone widening at every band, as required:**

| series | 50% widths (+1…+4) | 90% widths (+1…+4) |
|---|---|---|
| cases, new | 207, 211, 256, 299 | 483, 499, 620, 739 |
| cases, cumulative | 207, 380, 598, 858 | 483, 891, 1 415, 2 058 |
| deaths, new | 97, 105, 126, 147 | 229, 248, 305, 364 |
| deaths, cumulative | 97, 181, 285, 410 | 229, 424, 675, 985 |

**How the widths change, and why.** At +1 the uncertainty is the level shock, one random-walk
step, observation noise and the backlog, and the 9-day bridging window inflates the *absolute*
band (a longer window is a larger count, so the band is wider in counts while similar in
relative terms — the +1 `new`-case 90% band is ×0.66…×1.52 around the median). From +2 the
growth offset and the regime start to bite with weight `D_k` and `D_k − 1`, and the random walk
accumulates as √k, so the `new` bands widen steadily. For `cumulative` the widening is faster
still, because a path that is high at +2 is high at +3 and +4 as well and those errors add: the
90% cumulative-case width more than **quadruples** from +1 to +4.

---

## 7. How the prior runs scored, and what changed as a result

Scoring every prior `forecasts/numbers/*_full.csv` DRC **cumulative** row whose horizon date now
has an observed value in the reference series: **60 forecast–outturn pairs**, of which
**27/60 = 45.0%** fall inside the nominal 50% band and **55/60 = 91.7%** inside the nominal 90%
band. The 90% band is well calibrated; the 50% band has been mildly over-confident for four
consecutive runs, which is why `CAL50 = 1.0642` is applied (§4.4).

**+1 horizon of every prior run** (cumulative; z = (obs − median)/half-width × 0.6745, i.e.
roughly how many standard deviations the outturn landed from the median):

| run | metric | horizon date | median | 50% band | observed | z |
|---|---|---|---|---|---|---|
| 2026-07-28 | cases | 2026-08-02 | 3 982 | 3 888–4 092 | 3 802 | −1.19 |
| 2026-07-28 | deaths | 2026-08-02 | 1 781 | 1 718–1 859 | 1 707 | −0.71 |
| 2026-08-04 | cases | 2026-08-09 | 4 336 | 4 269–4 417 | 4 381 | +0.41 |
| 2026-08-04 | deaths | 2026-08-09 | 1 983 | 1 945–2 029 | 2 011 | +0.45 |
| 2026-08-11 | cases | 2026-08-16 | 4 934 | 4 849–5 033 | 5 021 | +0.64 |
| 2026-08-11 | deaths | 2026-08-16 | 2 284 | 2 235–2 344 | 2 378 | +1.16 |
| 2026-08-18 | cases | 2026-08-23 | 5 745 | 5 654–5 849 | 5 584 | −1.11 |
| 2026-08-18 | deaths | 2026-08-23 | 2 759 | 2 706–2 822 | 2 680 | −0.92 |
| 2026-08-25 | cases | 2026-08-30 | 6 194 | 6 122–6 276 | 6 100 | −0.82 |
| 2026-08-25 | deaths | 2026-08-30 | 3 013 | 2 970–3 063 | 2 950 | −0.91 |
| 2026-09-01 | cases | 2026-09-06 | 6 607 | 6 539–6 688 | 6 686 | +0.72 |
| 2026-09-01 | deaths | 2026-09-06 | 3 218 | 3 184–3 258 | 3 226 | +0.15 |
| 2026-09-08 | cases | 2026-09-13 | 7 257 | 7 170–7 359 | 7 258 | +0.01 |
| 2026-09-08 | deaths | 2026-09-13 | 3 491 | 3 452–3 536 | 3 510 | +0.31 |
| 2026-09-15 | cases | 2026-09-20 | 7 912 | 7 827–8 010 | 7 733 | −1.32 |
| 2026-09-15 | deaths | 2026-09-20 | 3 820 | 3 779–3 865 | 3 732 | −1.38 |
| **2026-09-22** | cases | 2026-09-27 | 8 210 | 8 118–8 318 | **8 116** | **−0.63** |
| **2026-09-22** | deaths | 2026-09-27 | 3 936 | 3 889–3 990 | **3 924** | **−0.16** |

Mean z over the 18 scorable +1 pairs is **−0.296**: a persistent mild **over-prediction** across
the whole history. The 2026-09-22 run's +1, newly scorable this week, confirms last run's
interim diagnostic almost exactly (it predicted 8 210 and ≈8 117 was implied; 8 116 was
observed).

**The 2026-09-29 run's +1 (2026-10-04) is two days beyond the data horizon and is not formally
scorable. Interim diagnostic, built only from in-repo numbers:** carrying the anchor-week rate
forward over 3–4 October with the fitted day-of-week index gives cumulative cases
8 442 → **≈8 570** against a predicted median of **8 493** (50% 8 424–8 575, 90% 8 350–8 712) —
i.e. **at the top of its 50% band** — and deaths 4 080 → **≈4 147** against a predicted **4 106**
(50% 4 067–4 151), also near the top of the 50% band. **Last run under-predicted both metrics,
for the first time in four runs.**

That is the key lesson this week, and it cuts against the long-run record: the deliverable's
historical bias is over-prediction (mean z −0.30), but the one time it leaned hardest on a
decline — last run, which cut the central path to −6.3%/week on two falling weeks plus a
favourable testing signal — the outbreak turned back up. **The correct response is not to add a
tilt in either direction but to stop treating a two-point trend as a trend**, which is what
`BOTTOM_UP_WEIGHT` 0.60 → 0.50, `LEVEL_BLEND_PREV` 0.12 → 0.20 and `SD_OFFSET` 0.085 → 0.100 do.

**What changed in this run because of that:**

| quantity | 2026-09-29 run | this run | why |
|---|---|---|---|
| DRC anchor | 8 067 / 3 901 (2026-09-26, Sat) | **8 442 / 4 080** (2026-10-02, Fri) | +375 / +179 realised over 6 days |
| +1 bridging window | 8 days | **9 days** | the anchor is a Friday, so the window holds two Saturdays and two Sundays |
| anchor-week level | 395/wk | **453/wk** | +14.7% on last run's anchor week |
| testing diagnostic | throughput **up** 15–23%, positivity **down** 17.9→13.8% ⇒ decline real | throughput **down** 8%, positivity **up** 13.9→16.7% ⇒ **rise real** | the decisive signal reversed |
| central weekly-new path | 370 → 306 (≈−6%/wk) | **426 → 404** (≈−2%/wk) | the two structural reads now straddle zero |
| Ituri adopted rate | −0.074/week | **−0.013/week** | its per-day rate stopped falling (34.6 → 35.8) |
| North Kivu adopted rate | −0.124/week | **+0.090/week** | 17.3 → 22.3 per day; a new health zone (Alimbongo) |
| bottom-up weight | 0.60 | **0.50** | the two reads now disagree by 9.3 pp/wk, so the blend is load-bearing |
| level blend on prev. week | 0.12 | **0.20** | the trailing 7/14/21/28-d reads are no longer monotone |
| `PSI_LAG_W` | 0.65 | **0.75** | 57–79% of the week's confirmed deaths were same-day post-mortem community confirmations |
| ψ′₀ | 0.470 | **0.4835** | the 2-week/5-week pools both rose |
| ψ′ drift | 0.000 | **+0.00129/step** (derived) | North Kivu (CFR 59.1%) is taking a rising share of confirmations |
| step-1 / RW / offset sds | 0.125 / 0.145 / 0.085 | **0.135** / 0.145 / **0.100** | the level *and* the trend are both less determined than last week |
| control / expansion regime | 0.28 / 0.22 | **0.24 / 0.28** | first run in which expansion outweighs control |
| interval calibration | CAL50 = 1.048 (52 pairs, 46.2%) | **CAL50 = 1.064** (60 pairs, 45.0%) | re-derived, half-applied |
| cum cases at 2026-10-11 | 8 854 (90% 8 583–9 258) [+2] | **9 002** (8 809–9 292) [+1] | +148 (+1.7%) |
| cum cases at 2026-10-25 | 9 514 (90% 8 960–10 434) [+4] | **9 874** (9 336–10 751) [+3] | **+360 (+3.8%)** |
| cum deaths at 2026-10-25 | 4 596 (90% 4 290–5 093) [+4] | **4 790** (4 533–5 208) [+3] | +194 (+4.2%) |

---

## 8. Self-checks (64/64 pass; the script exits non-zero otherwise)

Run by `reasoning/code/2026-10-06_numbers_model.py`, and independently re-verified against the
written file:

- header matches the specified 27 columns exactly; **16 rows**; `country` = `DRC` on all of
  them; all 16 metric × type × horizon combinations present exactly once
- `forecast_date` 2026-10-06, `anchor_date` 2026-10-02, `days_from_anchor` 9/16/23/30,
  `horizon_date` 2026-10-11 / 10-18 / 10-25 / 11-01 on +1…+4
- every value a **non-negative integer**; `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on
  all 16 rows
- `new` at +1 covers the **9-day bridging interval**; `new` at +2..+4 covers 7 days; spans sum to
  30 = `days_from_anchor` at +4
- **+1 cumulative = anchor + +1 new at every one of the 19 quantiles**, for both metrics
- every cumulative quantile **≥ anchor** and **non-decreasing across horizons**
- interval widths **non-narrowing with horizon** on all 4 series × 3 sampled bands
- implied cumulative CFR inside the operating guard rail [43%, 57%] *and* the historical BDBV
  band [40.0%, 54.8%] at the 5th, 50th and 95th percentile of every horizon; cumulative deaths
  forced non-decreasing path-wise
- every new-case and new-death median strictly positive
- source reconciliations of §1.4: INSP N°136–141 daily counts reproduce the CSV day-differences
  for both metrics; the provincial split closes exactly on the national in all three fitted
  windows (472 / 395 / 375) and at 2026-09-25, 09-26 and 10-02; the anchor-week provincial levels
  sum to 453; national lab positives equal national new confirmed cases on every day
- **positivity rose while throughput fell** (asserted, so the "not a testing artifact" claim is
  checked rather than asserted in prose)
- no fitted week touches the 2026-07-22 DHIS2 dump; `g_top` lies between the two pooled top-down
  reads; `g_cen` lies between the bottom-up and top-down reads; `PSI0` lies between the 2-week
  and 5-week pooled ψ′; `PSI_DRIFT` lies between 0 and the derived composition drift; the level
  blend moves the anchor week by ≤5%

---

## 9. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. **Reporting continues in its current form** — daily INSP sitreps, same case definition, same
   confirmed/probable split. A definitional change or a second DHIS2 harmonisation would break
   the forecast; the latter is priced at 11%/week (39% over the 30 days). The sitreps have
   *already* stopped publishing some fields (daily new suspected cases since 2026-08-06; active
   health zones omitted from N°136 and N°140), so this assumption is about the **confirmed**
   series specifically, which remains complete.
2. **The anchor week's rise is real but does not persist at its realised rate.** The realised
   step was +20.8%/week; the adopted central is **−2.3%/week** at +1. Symmetrically with last
   run — which damped a −21%/−16% realised decline to −6.3% and was then wrong in the other
   direction — the damping is deliberate and its cost is named. Constant-growth paths run
   forward from the anchor week (453/wk, with the 9-day bridging factor applied at +1) land in
   this forecast's +4 cumulative-case distribution as follows — this is the single most useful
   table for judging whether the bands are honest:

   | constant weekly growth from the anchor week | +4 cumulative cases | percentile in this forecast |
   |---|---|---|
   | **+20.8%/wk** (the anchor week's own realised step, repeated) | 11 568 | **94.5th** |
   | **0%/wk** (flat at 453/week) | 10 382 | 55.2nd |
   | **−5%/wk** | 10 160 | 40.1st |
   | **−15%/wk** | 9 778 | 14.5th |
   | **−20.8%/wk** (the realised step two weeks before the anchor, sustained) | 9 590 | 6.0th |

   Both of the two most recent *realised* weekly steps, extrapolated for four weeks, sit just
   inside the 90% band on opposite sides — which is the right place for them. Neither is
   excluded, neither is centred.
3. **The North Kivu rebound is the dominant driver and is not assumed to accelerate.** NK's
   realised 1-step rate is +27.6%/week; the adopted rate is **+9.0%/week** after the
   `PROV_STEP1_WEIGHT`/`PROV_DAMP` rule. NK is 33% of weekly confirmations and carries the
   highest provincial CFR (59.1%), so it drives both the case path and the small positive ψ
   drift. Arithmetic of the risk: the central path puts NK at 151·e^(0.0899×3.1866) =
   **201 cases/week** at +4; if instead NK held its realised +27.6%/week for four full weeks it
   would reach 151·e^(0.2759×4) = **455/week**, i.e. ≈**250 cases/week more** than the central
   path from that one province alone.
4. **Falling contact follow-up does not translate into a step change in reported counts.** The
   model treats the 81.3% → 73.1% slide (NK 60.2%) as widening uncertainty, not a level shift.
   If it is instead suppressing detection, reported counts fall *faster* than forecast in the
   near term and then partly return through the post-mortem channel — a pattern the random walk
   plus the regime mixture can express but does not centre on.
5. **ψ′ reverts toward its 5-week pool rather than staying at the anchor week's 0.5260**, and
   the community-death share stays high enough to justify `PSI_LAG_W` = 0.75. If the community
   share fell sharply (better live-case detection), the effective lag would lengthen and deaths
   at +1 would come in below the median.
6. **Day-of-week structure persists** — Sunday weakest and Saturday strongest for cases — so the
   9-day +1 window is worth 8.981 day-of-week-weighted days. The indices are shrunk 50% precisely
   because this is the weakest-evidenced assumption in the frame; at zero shrinkage F1_CASES
   would be 1.2801 and at full shrinkage 1.2857, a ±0.3% effect on the +1 median.

**Where the data were too thin for a defensible forecast**

- **Provincial cumulatives before 2026-09-12** are not quotable from the current
  `spread_summary.json` narrative window, and 2026-09-18 and 2026-09-11 provincial figures are
  not published at all. That is why the bottom-up model uses the three windows A/B/C — two
  Saturday-ending weeks and one 6-day window — rather than a clean run of Friday-ending weeks,
  and why the window centres (−16, −9, −2.5 days) are carried explicitly in the arithmetic.
- **Provincial deaths are not published as a provincial time series.** The provincial CFRs used
  in the ψ-drift derivation are **cumulative** ratios, which is exactly why only half of the
  derived drift is taken.
- **The 27 September lab line is missing** from the national narrative (INSP N°136 reports no
  samples-analysed figure), so the testing comparison in §3.3 covers 28 Sep – 2 Oct (5 days)
  against 22–26 Sep (5 days). Equal-length windows, but the anchor week's first day is not in
  the denominator check.
- **Sud Ubangi and South Kivu remain essentially unmonitorable** — 2 and 3 cumulative cases, no
  confirmations in the window, and no point-of-entry reporting from Sud Ubangi. Both sit inside
  the "Other" residual, floored at flat growth precisely because they cannot be fitted.
- **Sub-provincial (health-zone) dynamics are not modelled.** North Kivu's zones moved in
  opposite directions within the anchor week (on 2 October: Beni 9, Katwa 8, Alimbongo 4,
  Mabalako 3, …), and there is no consistent health-zone time series in the repository to fit, so
  each province is a single compartment. Alimbongo's appearance is handled through the regime
  mixture and `OTHER_FLOOR`, not through a zone-level model.
- **The alert series remains unusable as a detection-effort covariate** — daily alerts swing
  1 812 → 2 688 with validation rates 15.9% → 27.3% and no stable relationship to confirmations.
  Testing volume, positivity and contact follow-up are used instead.
