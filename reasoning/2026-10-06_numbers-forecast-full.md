# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-10-06 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-10-06T00:00Z — nothing published on 2026-10-06 is used
**Output CSV** `forecasts/numbers/2026-10-06_full.csv` — 16 rows, DRC only, 27-column header
**Model code** `reasoning/code/2026-10-06_numbers_model.py` — deterministic (seed 20261006,
200 000 Monte-Carlo paths), pure standard library, prints the whole derivation, scores every
prior run, and exits non-zero if any self-check fails. Reproduce with:

```
python3 reasoning/code/2026-10-06_numbers_model.py
```

Every value in the CSV is produced by that script. No forecast number is typed in by hand; each
judgement call is a **named parameter in section P of the script**, with the evidence it rests on
in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected cases
are excluded from the target; they enter only through interval width. This forecasts **reported
counts only** — not the true epidemic size, not the timing of a curve-shape change, not spillover
to other countries, and not under-ascertainment. Those are sibling deliverables
(`forecasts/spread/`, `forecasts/turning_points/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline — the decline the last two runs called has stalled.** National weekly confirmations
went **501 → 375 → 453** over the three anchor-aligned weeks to 2026-10-02: the 09-25 trough was
not the start of a collapse, it was a one-week dip that has reversed. The reversal is corroborated
on the denominator side and in the wrong direction for a benign reading: national sample
throughput **fell** from 425/day (the four days of 22–25 September for which INSP published
national lab lines) to **378/day** in the anchor week, while positivity **rose** from 12.7% to
**17.1%**, reaching **20.4% on 2 October**. Both main provinces rebounded — Ituri 223 → 272 and
North Kivu 118 → **151**, with a newly affected health zone (Alimbongo) on 2 October and Africa CDC
repeating its call for more CTE/CT capacity there. Against that, the three- and four-week trends
are still clearly negative (21-day over 21-day: **−19.7%**). The central path therefore flattens to
**≈ −2.1%/week** rather than last run's −6.3%, the expansion regime now outweighs the control
regime for the first time, and the bands are wider. DRC cumulative confirmed cases
**8 442 → 10 325** (90% 9 554–11 689) and deaths **4 080 → 5 003** (90% 4 639–5 643) by 2026-11-01.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the only source of current-outbreak counts.** Anchor, daily increments, weekly table, day-of-week fit, growth fits, death ratio, prior-run scoring |
| `data/spread-summaries/spread_summary.json` (DRC country record) | INSP situation reports N°120–141 quoted verbatim: the daily **provincial** case splits used for the bottom-up decomposition (§4), the daily community vs intra-CTE death split, the daily sample/positivity lines, health-zone counts |
| `data/context-summaries/context_summary.json` | national sample throughput and positivity 25 Sep – 2 Oct; contact-follow-up series and its internal inconsistencies; ERVEBO stock-out in Ituri; Tshopo/Haut-Uélé/Bas-Uélé service-continuity assessments |
| `data/npi-summaries/npi_summary.json` | national daily samples analysed / positives for 22–23 September; response activities (CTE construction, IPC, community engagement) |
| `data/pharma-summaries/pharma_summary.json` | vaccination and treatment status (§7) |
| `forecasts/numbers/*_full.csv`, `reasoning/2026-09-29_numbers-forecast-full.md` | prior forecasts, scored in §8 |

`data/processed/uganda/*.csv` were read and are **not used**: Uganda's outbreak is recorded as
ended (last confirmed case 2026-06-21, all 831 contacts completed follow-up by 2026-07-05), and
this deliverable is DRC-only. Other countries enter only through the spillover deliverable.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-10-06

| Source | URL | Used for |
|---|---|---|
| WHO Disease Outbreak News 2026-DON618, published **2026-09-25** | https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 | independent confirmation of the reference series at a mid-window date (7 890 cases / 3 799 deaths as of 23 Sep 2026 — **reproduces the in-repo series exactly**, asserted in the script); qualitative trend read: Ituri "gradual decline from peak", North Kivu "substantial increase … followed by a decline", Haut-Uélé "sustained transmission", Tshopo "renewed transmission activity"; conflict/insecurity/displacement named as constraints |
| "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models…", medRxiv preprint 2026.07.28.26359159 | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full | **forecast-method evidence specific to this outbreak**: a recent-7-day-mean **baseline** was the most accurate point forecaster for confirmed cases (median APE 3.2% / 5.9% / 10.7% at 7 / 14 / 21 days), optimal ensemble weight on the baseline for cases w ≈ 0.8–0.9; a Bayesian negative-binomial model needed empirical recalibration to fix **systematic under-prediction** (80% coverage 66.7% → 80.0% at 7 d, 41.0% → 76.9% at 14 d); calibration held at 21 days but **never at 28 days** |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly at longer horizons → `SD_RW`, `PHI` |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §6 (`CAL50`) |

No web source supplied a current-outbreak count. Where the WHO DON and the series could be
compared, they agree exactly.

### 1.3 Anchor

The latest date on or before the cutoff on which the DRC series reports either cumulative
confirmed cases or deaths is **2026-10-02** (a Friday; the series stops four days before
forecast_date):

| | value |
|---|---|
| `anchor_date` | **2026-10-02** |
| `national_cumulative_confirmed_cases` | **8 442** |
| `national_cumulative_confirmed_deaths` | **4 080** |
| implied cumulative reported CFR | **48.33%** |

Both are asserted in the script.

### 1.4 Source agreement at and around the anchor — four checks, all exact and all asserted

**(a)** WHO DON618 (25 Sep 2026): 7 890 / 3 799 as of 23 Sep 2026 = the series' 2026-09-23 row.
**(b)** The 22 daily **provincial** splits from INSP N°120–141 sum to the national daily increment
in the reference series on **every one of the 22 days** (2026-09-11 … 2026-10-02).
**(c)** The provincial weekly table closes exactly on the national weekly totals in all three
anchor-aligned weeks: 501, 375, 453.
**(d)** Daily confirmed cases **equal** INSP's daily count of positive samples on every day where
both are published (24 Sep 56/56, 25 Sep 43/43, 26 Sep 78/78, 28 Sep 55/55, 29 Sep 53/53,
30 Sep 76/76, 1 Oct 76/76, 2 Oct 66/66). The case series is therefore *mechanically* throughput ×
positivity, which is what makes §3.3 a direct decomposition rather than an analogy.

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-10-02 |
| horizons `+1..+4` | the first four Sundays strictly after 2026-10-06: **2026-10-11, 10-18, 10-25, 11-01** |
| `days_from_anchor` | **9, 16, 23, 30** |
| `new` at `+1` | reported increase 2026-10-03 → 2026-10-11 inclusive — a **9-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

The 9-day bridging window spans **two Saturdays and two Sundays**. Sunday is the weakest reporting
day in every window fitted (day-of-week index 0.871) and Saturday is average (1.057), so the window
is worth **1.2753 weekly-equivalents**, not the naive 9/7 = 1.2857. The index is the mean of four
Poisson-GLM fits (28/35/42/56 days) and sums to 7 by construction:

```
Mon 0.931  Tue 0.896  Wed 1.150  Thu 1.038  Fri 1.057  Sat 1.057  Sun 0.871
```

+2, +3 and +4 are exactly one week each, so their weight is exactly 1.0000.

---

## 3. Reading the dynamics

### 3.1 The national weekly series (anchor-aligned, Friday-ending, day-of-week neutral)

| week ending | new cases | new deaths | deaths/cases | ratio vs prev |
|---|---|---|---|---|
| 2026-08-07 | 535 | 295 | 0.551 | 0.893 |
| 2026-08-14 | 634 | 356 | 0.562 | 1.185 |
| 2026-08-21 | 615 | 334 | 0.543 | 0.970 |
| 2026-08-28 | 487 | 256 | 0.526 | 0.792 |
| 2026-09-04 | 577 | 272 | 0.471 | 1.185 |
| 2026-09-11 | 591 | 303 | 0.513 | 1.024 |
| 2026-09-18 | 501 | 239 | 0.477 | 0.848 |
| 2026-09-25 | 375 | 176 | 0.469 | **0.749** |
| **2026-10-02 (anchor)** | **453** | **228** | **0.503** | **1.208** |

**Level.** Trailing weekly-equivalents: 7 d **453**, 10 d 435, 14 d 414, 21 d 443, 28 d 480. Unlike
last run, the ordering is **not** monotone — the 7-day read is above the 14-day and 21-day reads.
That is the signature of a level with noise around it, not of a sustained decline. The week-to-week
log innovation of the weekly series (10 steps, dump week excluded) has **sd 0.1913** with mean
−0.058: a single −25% or +21% step is well inside one standard deviation of zero. Both the 09-25
trough and the 10-02 rebound are therefore ordinary draws.

**Daily detail of the anchor week** (new confirmed cases, 26 Sep → 2 Oct): 78, 49, 55, 53, 76, 76,
**66**. The last three days average 72.7/day against a weekly mean of 64.7/day.

### 3.2 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump in this outbreak is the **2026-07-22 DHIS2
  harmonisation** of the Ituri and North Kivu provincial databases (+369 cases / +236 deaths in the
  CSV that day). The longest window actually used to fit growth is 8 weekly points (from
  2026-08-08) and 56 daily points (from 2026-08-08); both start **after** the dump. Asserted in the
  script, so the adjustment is *proved* irrelevant rather than applied blind.
- **Right-truncation.** INSP publishes cumulative totals daily, and both the anchor and the start of
  every fitted week are full reporting days, so no partial week is compared with a full one.
- **The data horizon, not the epidemic, moved.** The series stops on 2026-10-02 while forecast_date
  is 2026-10-06; last run the gap was three days, now four. This is a data-pull artifact, not a
  reporting interruption: INSP sitreps N°139/140/141 (for 30 Sep, 1 Oct, 2 Oct) are all present in
  the qualitative summaries, and pharma/NPI records run to report date 2026-10-03. The consequence
  is purely that the +1 window is 9 days rather than 8, which widens the **absolute** +1 band.
- **A scraping artifact in a non-target column, deliberately not read as signal.** As in the last
  run, `national_suspected_cases_in_isolation` intermittently carries INSP's *samples analysed*
  rather than patients in isolation (e.g. 2026-09-23/24/25 = 453/446/474, which are exactly the
  day's sample counts). It does not touch the target columns and is not used.

### 3.3 The testing check — last run's decisive fact has reversed sign

National sample throughput and positivity, from INSP's daily lab lines (`npi_summary.json`,
`spread_summary.json`, `context_summary.json`). Positives equal the day's confirmed cases (§1.4d).

| day | samples analysed | positive | positivity |
|---|---|---|---|
| 22 Sep | 328 | 47 | 14.3% |
| 23 Sep | 453 | 70 | 15.5% |
| 24 Sep | 446 | 56 | 12.6% |
| 25 Sep | 474 | 43 | 9.1% |
| **22–25 Sep (the days INSP published nationally)** | **1 701** | **216** | **12.7%** (425/day) |
| 26 Sep | 422 | 78 | 18.5% |
| 27 Sep | 270 | 49 | 18.1% |
| 28 Sep | 380 | 55 | 14.5% |
| 29 Sep | 328 | 53 | 16.2% |
| 30 Sep | 474 | 76 | 16.0% |
| 1 Oct | 452 | 76 | 16.8% |
| 2 Oct | 323 | 66 | **20.4%** |
| **anchor week 26 Sep – 2 Oct** | **2 649** | **453** | **17.1%** (378/day) |

> Throughput **down ≈11%**, positivity **up** 12.7% → 17.1%, confirmations **up 21%**.
> Last run wrote that throughput up + positivity down + confirmations down meant "the fall in
> confirmed cases is not a testing artifact". **All three signs have now flipped.** The 09-25
> trough was at least partly a denominator effect — a week of high-volume, low-yield testing — and
> the rebound is a week of lower-volume, higher-yield testing on top of real transmission.

Provincially on 2 October, **North Kivu positivity was 28.4%** (33 of 116) against Ituri 16.4%
(28 of 171): the yield is now highest where the counts are growing fastest.

**Contact tracing is not consistent with a collapsing epidemic either.** The contact denominator
rose through the turn of the month — 30 751 under follow-up (29 Sep), 32 363 (30 Sep), 31 092
(1 Oct), **32 654** (2 Oct) — while the follow-up *rate* stayed erratic and fell to **73.1%** on
2 October. INSP's own published comparators do not reconcile on 27, 28, 29 September or 2 October
(the surveillance section and the key messages give different values, and on 28–29 September even
different *directions* of change). A growing contact pool with a falling follow-up rate is a
detection-pressure signal in both directions and is priced into interval width, not into the level.

### 3.4 Provincial decomposition (bottom-up)

Weekly new confirmed cases, summed from the 22 daily INSP provincial splits (§1.4b–c). All three
columns close exactly on the national weekly totals.

| province | w/e 09-18 | w/e 09-25 | **w/e 10-02** | 1-step log | 2-step log/wk | **adopted** |
|---|---|---|---|---|---|---|
| **Ituri** | 304 | 223 | **272** | +0.1986 | −0.0556 | **+0.0358** |
| **North Kivu** | 156 | 118 | **151** | +0.2466 | −0.0163 | **+0.0576** |
| Haut-Uélé | 26 | 26 | **24** | −0.0800 | −0.0400 | **−0.0300** |
| Other (Tshopo, Bas-Uélé, Sud Ubangi) | 15 | 8 | **6** | −0.2877 | −0.4581 | **0.0000** |
| **total** | 501 | 375 | **453** | | | |

The adopted rate is a **rule, not a per-province judgement**, so the bottom-up path cannot be tuned
province by province:

```
r̂_p      = PROV_STEP1_WEIGHT × (1-step log) + (1 − PROV_STEP1_WEIGHT) × (2-step log/wk)
adopted_p = PROV_DAMP × r̂_p                        [PROV_STEP1_WEIGHT = 0.50, PROV_DAMP = 0.50]
adopted_Other = max(adopted_Other, OTHER_FLOOR)     [OTHER_FLOOR = 0.0]
```

`OTHER_FLOOR = 0.0` is the one component-specific judgement and it is documented: "Other" runs at
5–15 cases/week, so its realised step is noise, and it is the **geographic-expansion channel** —
64 of 167 health zones in 7 provinces, Alimbongo (North Kivu) newly affected 2 October, Dungu on the
South Sudan border, Bas-Uélé's response still being established. Projecting a decline off six cases
is not defensible, so it is floored at flat.

Implied bottom-up one-step national growth, arithmetic in full:

```
272·e^(+0.0358) + 151·e^(+0.0576) + 24·e^(−0.0300) + 6·e^0
  = 281.9 + 159.9 + 23.3 + 6.0 = 471.1
g_bu = ln(471.1 / 453) = +0.0393 /week   (ratio 1.0400)
```

### 3.5 Top-down growth

Log-linear OLS on log(weekly new cases), anchor-aligned windows:

| window | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| last 4 weeks | −0.1087 | 0.0704 | 0.897 |
| last 5 weeks | −0.0939 | 0.0415 | 0.910 |
| last 6 weeks | −0.0520 | 0.0364 | 0.949 |
| last 8 weeks | −0.0562 | 0.0193 | 0.945 |
| **inverse-variance blend** | **−0.0631** | — | **0.939** |

Poisson GLM on daily new cases, linear trend (per week) + day-of-week dummies, IRLS:

| window | slope (log/week) | weekly ratio | quasi-Poisson dispersion |
|---|---|---|---|
| last 21 days | −0.0542 | 0.947 | 2.77 |
| last 28 days | −0.1129 | 0.893 | 2.41 |
| last 35 days | −0.0933 | 0.911 | 2.06 |
| last 42 days | −0.0498 | 0.951 | 2.53 |
| **mean of the four** | **−0.0775** | **0.925** | |

**Adopted `g_top` = midpoint of the two pooled reads = −0.0703/week (ratio 0.932)** — a rule, so
the two fit families get equal say; asserted to lie between them. All eight fits remain negative.
The independent 21-day comparison agrees: cases in 2026-09-12 … 10-02 = 1 329 against 1 655 in the
preceding 21 days, **−19.7%**, i.e. −7.1%/week.

### 3.6 The central path

```
g_cen = BOTTOM_UP_WEIGHT · g_bu + (1 − BOTTOM_UP_WEIGHT) · g_top
      = 0.45 · (+0.0393) + 0.55 · (−0.0703) = −0.0210 /week   (ratio 0.9792)
```

`BOTTOM_UP_WEIGHT = 0.45` (**down from 0.60** last run). Last run the two reads agreed to four
decimal places and the weight was immaterial; now they **straddle zero** and differ by 0.110
log/week, so the weight is load-bearing and must be argued rather than inherited. It is cut below
one-half because the bottom-up gives half its weight to a single week's step in a series whose
week-to-week log sd is 0.1913 (§3.1) — Ituri's +0.199 step is one sd from zero — while the
top-down fits pool 4–8 weeks. It is not cut further because the decomposition closes exactly in all
three weeks (§1.4c) and is the only read that sees North Kivu's rebound, which the national
aggregate smears into Ituri's decline.

**Level.** `LEVEL_BLEND_PREV = 0.12`:

```
L₀ = 453^0.88 × 375^0.12 = 442.8      (−2.2% on the anchor week)
```

The blend is small — and the direction of the blend has reversed, because the anchor week is now an
*up*-week and blending pulls the level *down*. Two independent checks are asserted in the script:
L₀ = 442.8 reproduces the **10-day day-of-week-neutral trailing rate (435.4)** to within 1.7%, and
it sits inside the envelope of the 7/14/21-day trailing reads (414–453). It is kept small rather
than pushed toward the 14-day read because the medRxiv rolling-origin evaluation of *this* outbreak
found a recent-7-day-mean baseline the most accurate point forecaster for confirmed cases at
7–21 days, with optimal ensemble weight 0.8–0.9 on the baseline.

**Damped trend**, `PHI = 0.85`, cumulative factors D = 1, 1.85, 2.5725, 3.1866:

| step | rate = L₀·e^(g_cen·D) | weekly rate | window (weeks) | central new cases |
|---|---|---|---|---|
| +1 | 442.8 · e^(−0.0210) | **433.6** | 1.2753 | **553.0** |
| +2 | 442.8 · e^(−0.0389) | **426.0** | 1.0000 | **426.0** |
| +3 | 442.8 · e^(−0.0540) | **419.5** | 1.0000 | **419.5** |
| +4 | 442.8 · e^(−0.0669) | **414.2** | 1.0000 | **414.2** |

i.e. a weekly rate of 453 → 434 → 426 → 420 → 414, about **−2.1%/week at +1 easing to −1.3%/week at
+4**. That is a much flatter path than last run's 395 → 370 → 344 → 323 → 306.

**No turning point is imposed, and none is removed.** The three- and four-week trends are still
negative and are carried through `g_top`; the one-week rebound is carried through `g_bu`; the
blend lands at a mild decline. Nothing in the evidence supports *either* a resumption of growth as
the central case *or* the 6%/week decline of last run.

### 3.7 Deaths

**The lag weight is set from the data, not from literature.** In the anchor week **160 of the 228
confirmed deaths (70.2%) were community deaths confirmed by post-mortem swab** (34, 18, 17, 22, 28,
19, 22 across 26 Sep – 2 Oct), against 68 intra-CTE deaths. A post-mortem confirmation enters the
case series and the death series on the **same day**, so most confirmed deaths do not lag the case
count at all. The share is also rising: it was 106/176 = 60.2% in the previous week. Hence
`PSI_LAG_W = 0.80` (up from 0.65 last run). The incident ratio ψ′ is estimated under the same blend
it is used in, which removes the bias a naive same-window ratio carries when the case rate moves:

```
ψ′_t = deaths_t / (0.80·cases_t + 0.20·cases_{t−1})        [PSI_LAG_W = 0.80]
```

| week ending | deaths | lag-blended denominator | ψ′ |
|---|---|---|---|
| 2026-09-04 | 272 | 559.0 | 0.4866 |
| 2026-09-11 | 303 | 588.2 | 0.5151 |
| 2026-09-18 | 239 | 519.0 | 0.4605 |
| 2026-09-25 | 176 | 400.2 | 0.4398 |
| **2026-10-02** | **228** | **437.4** | **0.5213** |

Pooled over the last 2 / 3 / 4 weeks: **0.4823 / 0.4740 / 0.4864**.

**Adopted `PSI0` = 0.485, `PSI_DRIFT` = 0.000.** Asserted to lie inside that envelope, and placed at
its top because the anchor week realised 0.521 and the post-mortem share — which carries ψ upward —
is rising. Arithmetic check, asserted in the script:

```
0.485 × (0.80·453 + 0.20·375) = 0.485 × 437.4 = 212.1   vs 228 realised   → −7.0%
```

Drift is **zero** because the two composition arguments cancel. Ituri has fallen to 60% of weekly
confirmations (272/453) while North Kivu has risen to 33% (151/453); INSP reports North Kivu's
cumulative provincial case fatality at **59.1%** on 2 October against **48.3%** nationally, so that
shift argues ψ *up*. Against it, North Kivu's growth is concentrated in newly affected zones
(Alimbongo, Kayna, Lubero) where cases are more often detected alive and in facility, which argues
ψ *down*. Neither effect is quantifiable from the published series — provincial deaths are not a
time series (§10) — so the net drift is set to zero rather than guessed.

Central death path, `death_rate_k = PSI0 · (0.80·rate_k + 0.20·rate_{k−1})`, with
`rate_0` = the anchor week's 453:

| step | arithmetic | weekly death rate | central new deaths |
|---|---|---|---|
| +1 | 0.485·(0.80·433.6 + 0.20·453) | 212.2 | **270.6** (×1.2753) |
| +2 | 0.485·(0.80·426.0 + 0.20·433.6) | 207.3 | **207.3** |
| +3 | 0.485·(0.80·419.5 + 0.20·426.0) | 204.1 | **204.1** |
| +4 | 0.485·(0.80·414.2 + 0.20·419.5) | 201.4 | **201.4** |

Implied cumulative reported CFR on the central path: **48.37% → 48.38% → 48.39% → 48.40%** against
48.33% at the anchor — flat, and inside the operating guard rail [43%, 57%], which is asserted at
every horizon on the *published medians* and enforced **path-wise** in the simulation.

---

## 4. Simulation — one joint predictive distribution

200 000 Monte-Carlo paths, seed 20261006. On each path the log weekly case rate at step *k* is the
central increment plus the components below, so `new` and `cumulative` at all four horizons come
from **one joint distribution** and the CSV reports its marginal quantiles.

| component | parameter | value | what it rests on |
|---|---|---|---|
| step-1 log-level shock | `SD_LEVEL1` | **0.135** (↑ from 0.125) | the two most recent weeks differ by 21% and the trailing 7/14/21-day reads are no longer monotone; the testing denominator moved against the counts |
| per-step log random walk | `SD_RW` | 0.145 | Funk et al. 2019 (calibration deteriorates rapidly with horizon); the medRxiv evaluation of this outbreak found calibration held at 21 days but **never at 28** — our +4 is 30 days from anchor |
| persistent growth offset | `SD_OFFSET` | **0.105** (↑ from 0.085) | the bottom-up (+0.039/wk) and top-down (−0.070/wk) reads straddle zero, a spread of 0.109 log/week. At this sd, a reassertion of the three-week trend (g_top = −7.0%/week, held undamped to +4) lands at the **31st percentile** of the +4 cumulative-case distribution, and a sustained expansion regime (+8.5%/week) at the **74th** — both computed and printed by section F2 of the script, and both where scenarios with this much support belong |
| control regime, from +2 | `P_CONTROL`, `G_CONTROL` | **0.25**, −0.080/step | 21-day over 21-day −19.7%; Ituri down over three weeks; Tshopo in a lull (INSP, 1–2 Oct); CTE capacity and frontline vaccination still scaling |
| expansion regime, from +2 | `P_EXPANSION`, `G_EXPANSION` | **0.28**, +0.085/step | **now above control, a reversal from last run**: North Kivu 118 → 151 with Alimbongo newly affected and Africa CDC repeatedly calling for more CTE/CT capacity there; positivity 9.1% → 20.4% on a falling denominator; ERVEBO stock-out halted Ituri vaccination 30 Sep – 1 Oct; contact follow-up down to 73.1% with a rising contact pool; §8's finding that this deliverable has over-predicted decline at +1 |
| observation noise | `NB_SIZE_CASES` / `_DEATHS` | 100 / 150 | fitted daily quasi-Poisson dispersion 2.1–2.8 implies ~7.5% weekly CV, which understates weekly noise; 100 / 150 give ~10.0% / 10.7% |
| ψ′ spread / walk / drift | `PSI_SPREAD`, `PSI_WALK`, `PSI_DRIFT` | 0.065 / 0.040 / 0.000 | realised ψ′ spans 0.4398–0.5213 over five weeks (log sd ≈ 0.068); spread + walk + observation noise reproduces that envelope at +1 |
| backlog dump | `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.09/week, 110 cases, 0.55, 0.60 deaths per dumped case | one documented dump in ~16 weeks = 0.063 base, raised because INSP is intermittently omitting headline indicators (active health zones absent from N°136 and N°140, infected health-care workers absent from N°141) and three provincial databases are still consolidating. The dump carries deaths at 0.60 per case because the 2026-07-22 dump did (+369/+236 = 0.64) — retrospective case-finding is dominated by post-mortem confirmations. Without this the upper tail would imply an implausibly low CFR on exactly the paths where a dump lands |
| CFR guard rail | `CFR_LO`, `CFR_HI` | 0.43, 0.57 | applied **path-wise** to cumulative deaths, which are also forced non-decreasing, so no path implies an impossible CFR |

**Dependence between horizons.** Four components are drawn **once per path** and are what make the
cumulative bands widen faster than the `new` bands: the step-1 level shock (carried to all four
steps), the growth offset (applied with weight `D_k`), the regime (applied from +2 with weight
`D_k − 1`), and the ψ level shock. Only the two random walks and the observation noise are fresh at
each step, and the random walks accumulate. The result is strong positive dependence across
horizons, which is the epidemiologically honest structure: if the decline is steeper than the
central read, it is steeper at *every* horizon, not independently re-drawn each week. It is also
what makes the `+1` cumulative quantiles exactly equal to anchor + the `+1` new quantiles while the
later cumulative quantiles are *not* the sum of the `new` quantiles.

**Why the widths change as they do across horizons.** At +1 the uncertainty is the level, one
random-walk step and observation noise; the 9-day window adds to the *absolute* width (a longer
window is a larger count) while leaving the relative width close to a week's. From +2 the growth
offset and the regime bite with weight `D_k`, and the random walk accumulates as √k, so the bands
widen steadily: the 90% band on weekly `new` cases runs 369–857 at +1 (−35%/+52% of the median),
247–760 at +2, 214–853 at +3 and 188–947 at +4 (−56%/+121%). For `cumulative` the widening is
faster still, because a path that is high at +2 is high at +3 and +4 and those errors add: 8 811–
9 299 at +1 (−2.2%/+3.3%) opens to 9 554–11 689 at +4 (−7.5%/+13.2%). The +4 band is deliberately wide:
it is 30 days from anchor, and the medRxiv rolling-origin study of this outbreak found no model in
its set stayed calibrated at 28 days.

---

## 5. Results

`forecasts/numbers/2026-10-06_full.csv` — 16 rows. Medians and three of the nine bands:

**Cases**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (9 d) | 2026-10-11 | 369 | 468 | **564** | 677 | 857 |
| new | +2 | 2026-10-18 | 247 | 340 | **436** | 555 | 760 |
| new | +3 | 2026-10-25 | 214 | 318 | **432** | 581 | 853 |
| new | +4 | 2026-11-01 | 188 | 298 | **428** | 606 | 947 |
| cumulative | +1 | 2026-10-11 | 8 811 | 8 910 | **9 006** | 9 119 | 9 299 |
| cumulative | +2 | 2026-10-18 | 9 090 | 9 272 | **9 450** | 9 661 | 10 002 |
| cumulative | +3 | 2026-10-25 | 9 337 | 9 612 | **9 889** | 10 226 | 10 798 |
| cumulative | +4 | 2026-11-01 | 9 554 | 9 932 | **10 325** | 10 819 | 11 689 |

**Deaths**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (9 d) | 2026-10-11 | 191 | 235 | **277** | 328 | 410 |
| new | +2 | 2026-10-18 | 123 | 167 | **213** | 270 | 368 |
| new | +3 | 2026-10-25 | 106 | 156 | **211** | 283 | 412 |
| new | +4 | 2026-11-01 | 93 | 146 | **210** | 295 | 460 |
| cumulative | +1 | 2026-10-11 | 4 271 | 4 315 | **4 357** | 4 408 | 4 490 |
| cumulative | +2 | 2026-10-18 | 4 409 | 4 493 | **4 575** | 4 672 | 4 830 |
| cumulative | +3 | 2026-10-25 | 4 531 | 4 660 | **4 790** | 4 947 | 5 213 |
| cumulative | +4 | 2026-11-01 | 4 639 | 4 818 | **5 003** | 5 236 | 5 643 |

Implied cumulative reported CFR at the medians: **48.38% / 48.41% / 48.44% / 48.46%**, against
48.33% at the anchor.

The medians sit slightly above the §3.6/§3.7 central path (564 vs 553 central new cases at +1)
because the backlog component is one-sided: with ~11% probability of a dump in the 9-day +1 window
it lifts the median by a few cases while fattening the right tail.

**Traceability.** Every CSV value is `row()` in section H of the script applied to the sorted
Monte-Carlo sample for that metric × type × horizon, with the inner bands scaled by `CAL50` and
the scaling tapered linearly to 1.000 at the 90% band (§6). The sample is produced by section F
from the parameters in section P, the central path in section E, the growth fits in section C and
the provincial decomposition in section D — all printed in full when the script runs.

---

## 6. Interval calibration from the realised record

Scoring every prior `forecasts/numbers/*_full.csv` DRC **cumulative** row whose horizon date now has
an observed value in the reference series: **60 forecast–outturn pairs**, of which **27/60 = 45.0%**
fall inside the nominal 50% band and **55/60 = 91.7%** inside the nominal 90% band. The 90% band is
close to nominal and is left alone. For the inner bands, the half-width scaling that would take
45.0% coverage to 50% under a normal working assumption is z(0.750)/z(0.725) = 0.6745/0.5978 =
**1.1284**; **half** of that is applied (`CAL_HALF = 0.5` → `CAL50 = 1.0642`, capped by
`CAL50_CAP = 1.20`), because 27/60 is within one standard error of 50% and the correction should
not overshoot on n = 60. The correction is applied in full to every band at or below 50% and
tapered linearly to 1.000 at the 90% band.

---

## 7. Intervention effects inside the window — assessed, not assumed

**Pharmaceutical: no turning point is possible inside these four weeks, and none is modelled.**
From `pharma_summary.json` and `context_summary.json` at the cutoff:

- ERVEBO is deployed **only** for frontline-provider and compassionate vaccination against a
  Bundibugyo-species outbreak, with an Ervebo/Bundibugyo **cross-immunity study** still being
  evaluated in Ituri (2 Oct, with MSF support). There is no record in the repository of a
  BDBV-effective vaccine or therapeutic in programmatic use.
- The numbers are small and the supply is fragile. Bas-Uélé reached **1 147 people vaccinated,
  8.7% of a 13 202 provincial target**, on 2 October, with the ultra-cold-chain units
  non-operational, no validated micro-plan and no available vaccination funds. In **Ituri — the
  epicentre — a temporary ERVEBO stock-out halted vaccination and the associated research on
  30 September**, after 86 people were vaccinated that day for a cumulative 817; the 1 October
  report carries no Ituri vaccination activity at all, and by 2 October the province's stated
  vaccination challenge is that the frontline target still has to be redefined.
- Compassionate-treatment inputs (INRB) were received in Tshopo on 28 September. Volumes and
  coverage are not reported, and nothing in the record supports a population-level mortality effect
  inside four weeks.

**Non-pharmaceutical: real, incremental, and already in the realised trend.** CTE/transit-centre
construction continues at Buta (Bas-Uélé), Bafwasende and Kongakonga (Tshopo), the CTE Meteo
extension in Kisangani, and a Mabalako CTE at Mangina validated by the local security council on
2 October; medicines and IPC inputs continue to be delivered. These are capacity additions on a
weeks-to-months timescale, not step changes; they are already embedded in the fitted trend and are
the main support for `P_CONTROL`.

**Working against them, inside the window:** Africa CDC's standing call for **increased CTE/CT
capacity in North Kivu** (repeated 1 and 2 October) while North Kivu's bed occupancy ran 63.0% in
normed structures with 21 patients in critical condition; the absence of a standards-compliant CTE
and of an ambulance in Bas-Uélé, described as a major operational challenge every day to 2 October;
a vaccination rumour at Titule (Bas-Uélé) that pulled children out of school on 28 September;
recurring refusals in Tshopo; and essential-service collapse in Haut-Uélé (Nebobongo: attendance
−40%, only 43% of services functional) and Bas-Uélé (Ganga: utilisation 35–39% against 60%
expected, no functional triage zone anywhere in the zone, one frontline provider infected). WHO
(DON618, 25 Sep) names conflict, insecurity, displacement and limited access as constraints on
surveillance, case detection, contact tracing and IPC.

**Net:** the evidence supports a *mild* continuing downward pressure on transmission and a
*material* upward pressure on both transmission and detection in the newly and re-activating areas.
That is exactly the asymmetry encoded by `P_EXPANSION` (0.28) > `P_CONTROL` (0.25) with
`G_EXPANSION` (+0.085) slightly above `|G_CONTROL|` (0.080) — a modest net upside tilt on the
regime mixture, on top of a mildly declining central path.

---

## 8. How the prior runs scored, and what changed as a result

**+1 horizon of every prior run that is now observable** (cumulative; "z-ish" = (obs − median) /
half-width × 0.6745, i.e. roughly how many standard deviations the outturn landed from the median):

| run | metric | horizon date | median | 50% band | observed | z-ish |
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
| 2026-09-22 | cases | 2026-09-27 | 8 210 | 8 118–8 318 | **8 116** | −0.63 |
| 2026-09-22 | deaths | 2026-09-27 | 3 936 | 3 889–3 990 | **3 924** | −0.16 |

Mean z-ish over the 18 scorable +1 pairs is **−0.296**: a persistent mild over-prediction. All 60
cumulative pairs: 45.0% inside the 50% band, 91.7% inside the 90% band.

### 8.1 The 2026-09-29 run's +1 (2026-10-04) — the comparison this run was asked to make

The data horizon stops on 2026-10-02, two days short of that run's +1 date, so it is **not formally
scorable**. The interim diagnostic, using this run's own fitted day-of-week index:

```
cumulative cases 2026-10-02 = 8 442
2026-10-03 (Sat, index 1.057) + 2026-10-04 (Sun, 0.871) = 1.928 weighted days
anchor-week rate 453 / 7 = 64.71 per weighted day   →  +124.8
implied 2026-10-04 cumulative cases  ≈ 8 567
implied 2026-10-04 cumulative deaths ≈ 4 080 + (228/7)·1.928 ≈ 4 143
```

Against the 2026-09-29 forecast: cases median 8 493, hi40 8 556, hi50 8 575 → ≈ **8 567 lands near
the 73rd percentile**; deaths median 4 106, hi40 4 140, hi50 4 151 → ≈ **4 143 near the 71st
percentile**. Both inside the 50% band, but clearly on the **high** side — the first time in four
runs that the outturn has come in *above* the median, and the direct opposite of the risk that run
was guarding against.

More diagnostically: that run's `new` median of 426 over its 8-day window implied a weekly rate of
**378**. The realised rate over 2026-09-27 … 10-02, day-of-week weighted, was **441.7** — the
central path was **17% too low**. Its forecast weekly path (370 → 344 → 323 → 306) is already
below the realised 453 at step 0.

**What changed in this run because of that:**

| quantity | 2026-09-29 run | this run | why |
|---|---|---|---|
| DRC anchor | 8 067 / 3 901 (2026-09-26) | **8 442 / 4 080** (2026-10-02) | +375 / +179 realised over six days |
| central weekly path | 395 → 370 → 344 → 323 → 306 (≈−6.3%/wk) | **453 → 434 → 426 → 420 → 414** (≈−2.1%/wk) | the decline stalled; positivity up on a falling denominator; both main provinces rebounded |
| testing read | throughput ↑, positivity ↓ ⇒ "not a testing artifact" | **throughput ↓ 11%, positivity ↑ 12.7%→17.1%** | all three signs flipped; the 09-25 trough was partly a denominator effect |
| Ituri adopted rate | −0.074/week | **+0.036/week** | 223 → 272 |
| North Kivu adopted rate | −0.124/week | **+0.058/week** | 118 → 151, plus a newly affected health zone |
| bottom-up weight | 0.60 | **0.45** | the two reads now straddle zero, so the weight is load-bearing and must favour the pooled estimator |
| level blend on prev. week | 0.12 (pulled level **up**) | **0.12** (pulls level **down**) | same weight, reversed direction, because the anchor week is now an up-week; checked against the 10-day trailing rate |
| ψ lag weight | 0.65 | **0.80** | 70.2% of the anchor week's confirmed deaths were same-day post-mortem confirmations, up from 60.2% |
| ψ′₀ | 0.470 | **0.485** | pooled envelope 0.474–0.486; anchor week realised 0.521 |
| step-1 / offset sds | 0.125 / 0.085 | **0.135 / 0.105** | the level and the sign of the trend are both less determined than last run |
| control / expansion regime | 0.28 / 0.22 (control-tilted) | **0.25 / 0.28 (expansion-tilted)** | first reversal of the tilt since the 2026-09-15 run |
| interval calibration | CAL50 = 1.0482 (52 pairs, 46.2%) | **CAL50 = 1.0642** (60 pairs, 45.0%) | re-derived, half-applied |
| cum cases at 2026-10-11 | 8 854 (90% 8 583–9 258) [its +2] | **9 006** (8 811–9 299) [+1] | +152 (+1.7%) |
| cum cases at 2026-10-25 | 9 514 (90% 8 960–10 434) [its +4] | **9 889** (9 337–10 798) [+3] | **+375 (+3.9%)** |
| cum deaths at 2026-10-25 | 4 596 (90% 4 290–5 093) [its +4] | **4 790** (4 531–5 213) [+3] | +194 (+4.2%) |

---

## 9. Self-checks (all pass; the script exits non-zero otherwise)

Run by `reasoning/code/2026-10-06_numbers_model.py` and independently re-verified against the
written file:

- header matches the specified 27 columns exactly; **16 rows**; `country` = `DRC` on all of them;
  all 16 metric × type × horizon combinations present exactly once
- `forecast_date` 2026-10-06, `anchor_date` 2026-10-02, `days_from_anchor` 9/16/23/30,
  `horizon_date` 2026-10-11 / 10-18 / 10-25 / 11-01 on +1…+4
- every value a **non-negative integer**; `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all
  16 rows
- `new` at +1 covers the **9-day bridging interval**; `new` at +2..+4 covers 7 days; spans sum to
  30 = `days_from_anchor` at +4
- **+1 cumulative = anchor + +1 new at every one of the 19 quantiles**, for both metrics
- every cumulative quantile **≥ anchor** and **non-decreasing across horizons at every quantile**
- interval widths **non-narrowing with horizon** on all 8 series × 3 sampled bands
- implied cumulative reported CFR inside the operating guard rail [43%, 57%] at every horizon;
  cumulative deaths forced non-decreasing and inside the guard rail **path-wise**
- every `new` median strictly positive
- source reconciliations of §1.4: WHO DON618's 7 890 / 3 799 at 2026-09-23 reproduces the series;
  all 22 INSP daily provincial splits sum exactly to the national daily increments; the provincial
  weekly table closes on 501 / 375 / 453
- no week or day used to fit growth touches the 2026-07-22 DHIS2 dump (weekly fits start
  2026-08-08, daily fits start 2026-08-08); `g_top` lies between the two pooled top-down reads;
  `g_cen` lies between the bottom-up and top-down reads; `PSI0` lies inside the 2/3/4-week pooled
  ψ′ envelope and reproduces the anchor week to within 12%; `L0` reproduces the 10-day
  day-of-week-neutral trailing rate to within 4% and sits inside the 7/14/21-day envelope; the
  day-of-week index sums to 7 with Sunday weakest; the +1 window weight is below the naive 9/7

---

## 10. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. **Reporting continues in its current form** — daily INSP sitreps, same case definition, same
   confirmed/probable split, and the series resumes its usual cadence after the 10-02 data horizon.
   A definitional change or a second DHIS2 harmonisation would break the forecast; the latter is
   priced at 9%/week.
2. **The 09-25 trough and the 10-02 rebound are both noise around a mildly declining level**, not a
   turning point in either direction. This is the central judgement of the run. It rests on the
   week-to-week log sd of 0.1913 (both steps are within one sd of zero), on the non-monotone
   trailing reads, and on the testing decomposition of §3.3. If instead the rebound is the start of
   a genuine re-acceleration led by North Kivu, the +3/+4 outturn lands in the upper quarter of
   these bands; if the three-week trend reasserts itself at −7.0%/week (g_top, held undamped), the +4
   cumulative lands at **10 046, the 31st percentile**, and a sustained +8.5%/week expansion
   regime at **10 775, the 74th**. Both are comfortably inside the 80% band by construction
   (`SD_OFFSET = 0.105`); section F2 of the script computes and prints both locations.
3. **North Kivu's rebound is treated as a level shift with persistence, not as a new exponential.**
   `PROV_DAMP = 0.50` halves its +0.247 one-step rate before it enters the projection. If North
   Kivu is in fact re-entering exponential growth — its positivity was 28.4% on 2 October and a new
   health zone was affected the same day — this forecast is too low, and that is the single largest
   named upside risk.
4. **Falling and internally inconsistent contact follow-up does not produce a step change in
   reported counts.** The model treats it as widening uncertainty. If it is instead suppressing
   detection, reported counts fall faster than forecast in the near term and partly return through
   the post-mortem channel, where they are still confirmed and counted — a pattern the random walk
   plus the regime mixture can express but does not centre on.
5. **ψ′ stays near 0.485 with zero drift**, 80% of a window's deaths track that window's cases, and
   Sunday remains the weakest reporting day, so the 9-day +1 window is worth 1.2753 weeks.

**Where the data were too thin for a defensible forecast**

- **National sample throughput before 22 September** is still not published in the repository at the
  national level, so the throughput comparison in §3.3 uses the four days of the previous week for
  which INSP did publish national lab lines (22–25 September), not a full week. The comparison is
  used as a **check on sign**, not as a covariate in the model; a full-week denominator could move
  the 12.7% figure by a point or two without changing the direction.
- **Provincial deaths** are not published as a provincial time series; the provincial CFR figures
  quoted in §3.7 are INSP's own cumulative provincial ratios, used **diagnostically**. The deaths
  model is national.
- **Provincial cumulatives before 2026-09-11** are not quotable from the current
  `spread_summary.json` narrative window, so the bottom-up model uses exactly the three weeks that
  are fully supported by daily splits — a 1-step and a 2-step rate, and nothing longer. With only
  three points the bottom-up read is intrinsically noisy, which is why `BOTTOM_UP_WEIGHT` was cut.
- **Sud Ubangi** (1 confirmed case in the three fitted weeks) and **Bas-Uélé** (1–2 per week) cannot
  be fitted at all; they sit inside the "Other" residual, floored at flat growth for that reason.
- **Sub-provincial (health-zone) dynamics are not modelled.** North Kivu's zones move in opposite
  directions within a week (Alimbongo newly affected 2 October with 4 cases including 2 deaths,
  while Manguredjipa and Biena have not reported since 22 and 29 September), and there is no
  consistent health-zone time series in the repository to fit. Each province is a single
  compartment; zone-level flares are handled through the regime mixture.
- **The alert series remains unusable as a detection-effort covariate** — INSP's own 1 October
  report gives 2 402 alerts in the surveillance section against 2 441 in the provincial table of
  the same report. Testing volume, positivity and the contact denominator are used instead.
- **The contact-follow-up rate cannot be used as a quantitative covariate**, because INSP's
  published comparators do not reconcile with its own surveillance sections on 27, 28, 29 September
  or 2 October, and on 28–29 September the reported *direction* of change was contradictory within
  a single report. It is used qualitatively, to widen intervals.
