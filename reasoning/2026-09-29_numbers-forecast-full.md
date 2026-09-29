# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-09-29 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-09-29 00:00 UTC
**Output CSV** `forecasts/numbers/2026-09-29_full.csv` — 16 rows, DRC only, 27-column header
**Model code** `reasoning/code/2026-09-29_numbers_model.py` — deterministic (seed 20260929,
200 000 Monte-Carlo paths), pure standard library, prints the whole derivation, scores every
prior run, and exits non-zero if any of its self-checks fails. Reproduce with:

```
python3 reasoning/code/2026-09-29_numbers_model.py
```

Every value in the CSV is produced by that script. No forecast number is typed in by hand;
each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected
cases are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables
(`forecasts/spread/`, `forecasts/turning_points/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline.** The turn the 2026-09-22 run called has held for a second week and is now
corroborated on the denominator side. National weekly confirmations fell **596 → 472 → 395**
while daily sample throughput *rose* (≈344/day for Ituri + North Kivu in the previous week to
**425/day nationally** on 22–26 September) and positivity *fell* (**17.9% → 13.8%**). Last
run's single largest named upside risk — that Ituri's count was flat only because its testing
throughput had collapsed, so a catch-up would reveal a backlog — has now been **tested**:
Ituri's throughput recovered ~29% (187 → ~240 samples/day) and its confirmations still fell
298 → 242. Against that, the anchor week **ended on a flare**: 78 cases on 26 September, the
week's highest day, national positivity back to 18.5%, INSP flagging "a marked rise in
confirmed-case notification in the province, concentrated in Mandima health zone (9 vs 25
cases, +177.8%)"; and national contact follow-up fell through the week, 84.5% → **74.7%**.
So the central path declines at a damped **≈6%/week** rather than at the realised 16–21%, and
the upper tail stays fat. DRC cumulative confirmed cases **8 067 → 9 514** (90% 8 960–10 434)
and deaths **3 901 → 4 596** (90% 4 290–5 093) by 2026-10-25.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference series**: DRC national daily cumulative confirmed cases / deaths, 2026-05-14 → **2026-09-26**. Every count in this forecast traces here. |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance (scrape of the INSP sitrep mirror `INRB-UMIE/BDBV2026-Data`); the blank 2026-08-05 row |
| `data/spread-summaries/spread_summary.json` | INSP SitRep **N°129–N°135** verbatim national and **provincial daily** figures for reporting days 20–26 September; the published provincial cumulatives at 2026-09-26 (Ituri 6 155, Bas-Uélé 10); daily national samples analysed / positives |
| `data/npi-summaries/npi_summary.json` | INSP daily national samples analysed and positives (22–26 Sep); Ituri daily lab lines (13–21 Sep); national and provincial **contact-follow-up** rates to 26 September |
| `data/context-summaries/context_summary.json` | security incident at the Vulemba control point (26 Sep), Mambasa hospital fire, Haut-Uélé and Bas-Uélé stockouts, Tshopo refusals, Wamba water failure, Sud Ubangi status |
| `data/pharma-summaries/pharma_summary.json` | vaccine and treatment-capacity status — used to decide whether any **pharmaceutical intervention effect** is possible inside the window (§5) |
| `forecasts/numbers/2026-07-28_full.csv` … `2026-09-22_full.csv` | retrospective scoring of this deliverable's own prior runs (§7) |
| `reasoning/2026-09-22_numbers-forecast-full.md` | prior forecast — used **as a prior, not copied**; also the carrier for the INSP N°128 provincial cumulatives at 2026-09-19, which are re-validated here by three exact closure checks (§3.3) |

**No current-outbreak figure in this document comes from the web.**

### 1.2 Method and high-level parameters from the literature (web), each re-checked 2026-09-29

- **Nash RK et al.**, "Ebola virus disease mathematical models and epidemiological parameters:
  a systematic review", *Lancet Infect Dis* 2024;24(12):e762–e773.
  <https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract>
  Random-effect pooled **symptom-onset-to-death 9.3 d (95% CI 8.5–10.1)** ≈ one reporting week.
  This is the warrant for the one-week lag blend in the deaths model (`PSI_LAG_W`).
- **Funk S et al.**, "Assessing the performance of real-time epidemic forecasts: a case study of
  Ebola in the Western Area region of Sierra Leone, 2014-15", *PLOS Comput Biol*
  2019;15(2):e1006785.
  <https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785>
  Verbatim: *"Calibration of forecasts from the semi-mechanistic model were good for a maximum
  of one or two weeks, but deteriorated rapidly at longer forecasting horizons."* The warrant
  for `SD_RW` and for damping the trend rather than extrapolating it: a four-week-ahead EVD
  point forecast is not a credible object, so the honest deliverable is a widening band.
- **Gardner ES Jr & McKenzie E**, "Forecasting Trends in Time Series", *Management Science*
  1985;31(10):1237–1246. <https://pubsonline.informs.org/doi/abs/10.1287/mnsc.31.10.1237>
  Damped-trend exponential smoothing: *"forecast accuracy can be improved by either damping or
  ignoring altogether trends which have a low probability of persistence."* The warrant for
  `PHI` and `PROV_DAMP`. **φ = 0.85 is a judgement inside the conventional range, not a quoted
  value**; it is held at the value used by the previous eight runs of this deliverable so the
  runs stay comparable.
- **MacNeil A et al.**, "Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus
  Infection, Uganda", *Emerg Infect Dis* 2010;16(12):1969–1972.
  <https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article> — *"Of the 43 cases confirmed from
  acute-phase samples, 17 deaths occurred, for a proportion of 40%."*
- **Kratz T et al.**, "Ebola Virus Disease Outbreak in Isiro, Democratic Republic of the Congo,
  2012", *PLOS ONE* 2015;10(6):e0129333. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/>
  — *"36 confirmed, 21 probable and 5 suspect cases, including 34 fatalities (CFR 54,8%)."*
  MacNeil and Kratz together give the **historical BDBV confirmed-case CFR band [40.0%, 54.8%]**
  asserted as a sanity check at every horizon (`BDBV_CFR_LO` / `BDBV_CFR_HI`).

### 1.3 Anchor

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The CSV ends **2026-09-26**, and that is also the latest
INSP reporting day represented anywhere in the qualitative summaries (SitRep **N°135**,
published 2026-09-27). There is no sitrep for reporting day 27 or 28 September in the
repository, so — unlike the 2026-09-22 run, which could legitimately advance its anchor one day
past the CSV using a quoted sitrep — **the anchor here is exactly the last CSV row.**

> **DRC anchor — 2026-09-26: 8 067 confirmed cases, 3 901 confirmed deaths (reported CFR 48.36%).**
> 2026-09-26 is a **Saturday**, so every fitted week is day-of-week neutral.

Other countries are out of scope for this deliverable: `country` = `DRC` only, per the brief.

### 1.4 Source agreement at the anchor — four checks, all exact and all asserted in the script

**(a) Daily reconciliation.** INSP's national daily counts quoted verbatim in
`spread_summary.json` for reporting days 20–26 September — 61, 40, 47, 70, 56, 43, 78 — sum to
**395** and reproduce the CSV day-differences exactly. INSP N°135 states the cumulative totals
as *"8,067 confirmed cases and 3,901 confirmed deaths (case fatality 48.4%)"*, matching the CSV
row for 2026-09-26.

**(b) Provincial closure at both ends of the anchor week.** INSP N°128's provincial cumulatives
at 2026-09-19 sum exactly to that day's national total (5 913 + 1 402 + 307 + 39 + 7 + 3 + 1 =
**7 672**). Adding the anchor week's provincial new cases (Ituri 242, North Kivu 121,
Haut-Uélé 24, Tshopo 4, Bas-Uélé 3, Sud Ubangi 1) gives 6 155 + 1 523 + 331 + 43 + 10 + 3 + 2 =
**8 067**, the national anchor. Two of those build-ups are then confirmed against figures INSP
published independently on 26 September: **Ituri 6 155** and **Bas-Uélé 10**. This is a strong
check: the provincial decomposition used for the bottom-up growth model is not a reconstruction
that only closes on the total — two of its components are separately published and match.

**(c) Laboratory closure.** INSP's national daily lab lines for 22–26 September give positives
47, 70, 56, 43, 78 — identical to the national new-confirmed-case counts for the same days, so
"new confirmed case" and "positive sample" are the same object in this series.

**(d) Anchor day-of-week.** 2026-09-26 is a Saturday; every weekly window used below contains
each weekday exactly once.

---

## 2. Frame

| horizon | horizon_date | days_from_anchor | span of the `new` window |
|---|---|---|---|
| +1 | 2026-10-04 | **8** | **8 d — bridging interval 2026-09-27 … 2026-10-04 inclusive** |
| +2 | 2026-10-11 | 15 | 7 d |
| +3 | 2026-10-18 | 22 | 7 d |
| +4 | 2026-10-25 | 29 | 7 d |

These are the first four Sundays strictly after `forecast_date` 2026-09-29. Because the anchor
is a Saturday, the **+1 window is 8 days, not 7, and contains two Sundays**. Sunday is the
weakest reporting day in the fitted day-of-week index (0.888, §4.3), so in day-of-week-weighted
terms the +1 window carries **7.888** days of incidence rather than 8.000 — a scaling factor
`F1 = 7.888/7 = 1.1269` on the weekly-equivalent rate. Spans sum to 29 = `days_from_anchor` at
+4 (asserted).

---

## 3. Reading the dynamics

### 3.1 The national weekly series (Saturday-ending, day-of-week neutral)

| week ending | new cases | new deaths | ψ = deaths/cases | ratio vs prev |
|---|---|---|---|---|
| 2026-08-01 | 548 | 252 | 0.460 | — |
| 2026-08-08 | 546 | 303 | 0.555 | 0.996 |
| 2026-08-15 | 651 | 365 | 0.561 | 1.192 |
| 2026-08-22 | 569 | 317 | 0.557 | 0.874 |
| 2026-08-29 | 527 | 269 | 0.510 | 0.926 |
| 2026-09-05 | 563 | 264 | 0.469 | 1.068 |
| 2026-09-12 | 596 | 300 | 0.503 | 1.059 |
| 2026-09-19 | 472 | 224 | 0.475 | **0.792** |
| **2026-09-26 (anchor)** | **395** | **202** | **0.511** | **0.837** |

**Level.** Trailing weekly-equivalents: 7 d **395**, 10 d 414, 14 d 434, 21 d 488, 28 d 507.
The anchor week sits below every longer trailing mean, and the ordering is strictly monotone —
which is what a genuine sustained decline looks like, not what a one-week reporting dip looks
like. Compare last run, where the 7-day read (472) sat 12–13% below *all* the longer reads with
no second week to confirm it; that gap has now been confirmed and widened.

**Daily detail of the anchor week** (new confirmed cases): 61, 40, 47, 70, 56, 43, **78**.
The week *ended* on its highest day. This is the single most important qualification on the
decline and is priced into `LEVEL_BLEND_PREV` and `P_EXPANSION`.

### 3.2 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump in this outbreak is the **2026-07-22
  DHIS2 harmonisation** of the Ituri and North Kivu provincial databases (+369 cases / +236
  deaths in the CSV that day). It belongs to the week ending 2026-07-25 only. Every week used
  to fit growth here begins **2026-08-01 or later** — asserted in the script, so the adjustment
  is *proved* irrelevant rather than applied blind.
- **Right-truncation.** INSP publishes cumulative totals daily and the anchor is a Saturday, so
  no partial week is ever compared with a full one.
- **A scraping artifact in a non-target column, deliberately not read as signal.** The CSV
  column `national_suspected_cases_in_isolation` appears to halve at the end of the week:
  885 (22 Sep) → **453, 446, 474** (23–25 Sep). Those three numbers are INSP's **daily samples
  analysed**, not patients in isolation: INSP N°134 states *"828 patients in isolation"* for
  25 September and N°135 *"773 patients in isolation"* for 26 September, while N°134 states
  *"of 474 new samples analysed nationally, 43 were positive"*. The scraper has picked up the
  wrong quantity for those rows. This does not touch the target columns, but it would have been
  a large false signal (a supposed 50% collapse in isolation capacity or suspect ascertainment),
  and it is explicitly excluded.

### 3.3 The testing check — the decisive fact of the week

National sample throughput and positivity, from INSP's daily lab lines
(`npi_summary.json`, `spread_summary.json`):

| day | samples analysed | positive | positivity |
|---|---|---|---|
| 22 Sep | 328 | 47 | 14.3% |
| 23 Sep | 453 | 70 | 15.5% |
| 24 Sep | 446 | 56 | 12.6% |
| 25 Sep | 474 | 43 | 9.1% |
| 26 Sep | 422 | 78 | 18.5% |
| **22–26 Sep total** | **2 123** | **294** | **13.8%** (425/day) |

Against the previous week, for which INSP published province-level lines only: **Ituri 1 311
samples / 298 positives** and **North Kivu 1 095 / 133** over 13–19 September — 2 406 samples,
431 positives, **17.9%** positivity, **344/day for those two provinces alone**.

> Throughput **up** ≈15–23%, positivity **down** from 17.9% to 13.8%, confirmations down 16%.
> A denominator artifact would show the opposite signs. **The fall in confirmed cases is not a
> testing artifact.**

Ituri specifically — last run's named risk, now tested. Ituri ran **187 samples/day at 22.7%
positivity** over 13–19 September, and last run wrote that *"if Ituri's sample throughput
recovers to its early-September level of ~306/day at anything like its current 22.7%
positivity, the +1 window alone could land near the top of the 90% band… This is the single
largest upside risk in the forecast."* Ituri's throughput did recover, to **202 / 315 / 212**
samples on 24 / 25 / 26 September (≈240/day, +29%), and its confirmations **still fell**,
298 → 242, at 17.3% / 9.8% / 26.9% daily positivity. The hypothesised backlog did not
materialise. That is the main reason the central path this week is a genuine decline rather
than a hedge.

**The counter-signal, and it is real.** National contact follow-up deteriorated steadily
through the anchor week: **84.5% (21 Sep) → 78.3% → 83.4% → 79.2% → 77.8% → 74.7% (26 Sep)**,
with Ituri falling **85.5% → 73.2%** and Tshopo hitting 34.8% on 24 September. Ituri's listed
contact pool fell from 19 664 (20 Sep) to 13 424 (26 Sep). Some of that is mechanical (fewer
cases ⇒ fewer contacts), but a 10-point fall in the *rate* is an effort/completeness signal, and
a weakening contact system produces exactly the pattern seen on 26 September: **34 of the day's
49 deaths were community deaths confirmed by post-mortem swab**, i.e. cases first detected dead.
For a *reported-count* target this cuts both ways — weaker detection lowers reported counts now,
but drives later cases into the post-mortem channel, where they are still confirmed and counted.

### 3.4 Provincial decomposition (bottom-up)

Weekly new confirmed cases. The 09-26 column is summed from INSP's daily provincial splits
quoted verbatim in `spread_summary.json`; the two earlier columns come from INSP provincial
cumulatives (N°121, N°128). All three columns sum exactly to the national weekly totals, and the
09-26 column reproduces two independently published provincial cumulatives (§1.4b).

| province | w/e 09-12 | w/e 09-19 | **w/e 09-26** | 1-step log | 2-step log/wk | **adopted** |
|---|---|---|---|---|---|---|
| **Ituri** | 289 | 298 | **242** | −0.2082 | −0.0887 | **−0.0742** |
| **North Kivu** | 269 | 133 | **121** | −0.0946 | −0.3995 | **−0.1235** |
| Haut-Uélé | 30 | 28 | **24** | −0.1542 | −0.1116 | **−0.0664** |
| Other (Tshopo, Bas-Uélé, South Kivu, Sud Ubangi) | 8 | 13 | **8** | −0.4855 | 0.0000 | **0.0000** |
| **total** | 596 | 472 | **395** | | | |

The adopted rate is a **rule, not a per-province judgement**, so the bottom-up path cannot be
tuned province by province:

```
r̂_p      = PROV_STEP1_WEIGHT × (1-step log) + (1 − PROV_STEP1_WEIGHT) × (2-step log/wk)
adopted_p = PROV_DAMP × r̂_p                        [PROV_STEP1_WEIGHT = 0.50, PROV_DAMP = 0.50]
adopted_Other = max(adopted_Other, OTHER_FLOOR)     [OTHER_FLOOR = 0.0]
```

`OTHER_FLOOR = 0.0` is the one component-specific judgement and it is documented: "Other" runs
at 8–13 cases/week, so its realised step is noise, and it is the **geographic-expansion
channel** — 7 affected provinces and 63 of 167 health zones, Dungu (Haut-Uélé, bordering South
Sudan) newly affected 18 September, Sud Ubangi's second case 22 September, Bas-Uélé 7 → 10 cases
in the anchor week. Projecting a decline there is not defensible, so it is floored at flat.

Implied bottom-up national step-1 growth, arithmetic in full:

```
242·e^(−0.0742) + 121·e^(−0.1235) + 24·e^(−0.0664) + 8·e^0
  = 224.7 + 106.9 + 22.5 + 8.0 = 362.1
g_bu = ln(362.1 / 395) = −0.0870 /week   (ratio 0.9167)
```

### 3.5 Top-down growth

Log-linear OLS on log(weekly new cases), Saturday-ending windows:

| window | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| last 4 weeks | −0.1296 | 0.0445 | 0.878 |
| last 5 weeks | −0.0753 | 0.0405 | 0.928 |
| last 6 weeks | −0.0600 | 0.0280 | 0.942 |
| last 8 weeks | −0.0437 | 0.0183 | 0.957 |
| **inverse-variance blend** | **−0.0592** | — | **0.943** |

Poisson GLM on daily new cases, linear trend (per week) + day-of-week dummies, IRLS:

| window | slope (log/week) | weekly ratio |
|---|---|---|
| last 21 days | −0.2076 | 0.813 |
| last 28 days | −0.1245 | 0.883 |
| last 35 days | −0.0697 | 0.933 |
| last 42 days | −0.0551 | 0.946 |
| **mean of the four** | **−0.1142** | **0.892** |

**Adopted `g_top` = midpoint of the two pooled reads = −0.0867/week (ratio 0.917)** — a rule,
so the two fit families get equal say; asserted to lie between them. Every one of the eight
fits is negative, for the second consecutive run.

### 3.6 The central path

```
g_cen = BOTTOM_UP_WEIGHT · g_bu + (1 − BOTTOM_UP_WEIGHT) · g_top
      = 0.60 · (−0.0870) + 0.40 · (−0.0867) = −0.0869 /week   (ratio 0.9168)
```

`BOTTOM_UP_WEIGHT = 0.60` (up from 0.55 last run) because the provincial decomposition now
closes exactly at both ends of the week *and* two of its components are independently published
(§1.4b) — it is no longer resting on carried values alone. The two reads agree to the fourth
decimal place, so the weight barely matters this week; that agreement is itself reassuring.

**Level.** `LEVEL_BLEND_PREV = 0.12` (down from 0.20 last run):

```
L₀ = 395^0.88 × 472^0.12 = 403.5      (+2.2% on the anchor week)
```

The blend is smaller than last run because the decline is now two weeks old and
testing-verified, so the anchor week is far less likely to be an accident. It is not zero
because the anchor week **ended on its highest day** with an explicit INSP flare warning.

**Damped trend**, `PHI = 0.85`, cumulative factors D = 1, 1.85, 2.5725, 3.1866:

| step | rate = L₀·e^(g_cen·D) | weekly-equivalent new cases |
|---|---|---|
| +1 | 403.5 · e^(−0.0869) | **369.9** |
| +2 | 403.5 · e^(−0.1608) | **343.6** |
| +3 | 403.5 · e^(−0.2236) | **322.7** |
| +4 | 403.5 · e^(−0.2769) | **305.9** |

i.e. 395 → 370 → 344 → 323 → 306, about **−6.3%/week at +1 easing to −5.2%/week at +4**.

**No turning point is imposed.** The turn is read out of the data — every top-down fit negative,
two consecutive falling weeks, positivity down at higher throughput. Damping (`PHI`) and
`PROV_DAMP` are the only concessions to mean reversion, and they are the literature-warranted
ones. The central decline is deliberately **much shallower than the realised −21% and −16%**:
a damped-trend model treats a two-point trend as having a low probability of full persistence,
and the Mandima flare on the last day of the week is direct evidence for that caution.

### 3.7 Deaths

Symptom-onset-to-death is 9.3 d (8.5–10.1) [Nash et al.] ≈ one reporting week, so deaths in a
window are driven by a blend of that window's and the previous window's case rate. The incident
ratio ψ′ is therefore **estimated under the same blend it is used in**, which removes the bias a
naive same-window ratio carries when the case rate is moving — and it is moving sharply:

```
ψ′_t = deaths_t / (0.65·cases_t + 0.35·cases_{t−1})        [PSI_LAG_W = 0.65]
```

| week ending | same-window ψ | lag-blended ψ′ |
|---|---|---|
| 2026-08-29 | 0.510 | 0.4966 |
| 2026-09-05 | 0.469 | 0.4797 |
| 2026-09-12 | 0.503 | 0.5133 |
| 2026-09-19 | 0.475 | 0.4346 |
| **2026-09-26** | **0.511** | **0.4787** |

Pooled over the last 1 / 2 / 3 / 4 weeks: **0.4787 / 0.4545 / 0.4771 / 0.4778**.

**Adopted `PSI0` = 0.470, `PSI_DRIFT` = 0.000.** Asserted to lie between the 2-week and 4-week
pooled values. Revised **up** from last run's 0.455 because the anchor week realised 0.4787 —
last run's cut was one week too aggressive. Arithmetic check, asserted in the script:

```
0.470 × (0.65·395 + 0.35·472) = 0.470 × 421.95 = 198.3   vs 202 realised   → −1.8%
```

Drift is **zero** because the two composition arguments now cancel. Ituri (cumulative CFR 46.0%)
has risen to 61% of weekly confirmations, which argues ψ *down*; but Ituri's own community-death
share rose sharply in the anchor week (27 of its 57 cases on 26 September were post-mortem
community confirmations), which argues ψ *up*.

During a decline the lag blend makes the *same-window* ratio exceed ψ′:
0.470 × (0.65 + 0.35 · 395/369.9) = **0.481** at +1, and the model's +1 medians reproduce that
(205/426 = 0.481). Implied cumulative reported CFR runs **48.35% → 48.34% → 48.32% → 48.31%**
against 48.36% at the anchor — flat, inside the operating guard rail [43%, 57%] and inside the
historical BDBV band [40.0%, 54.8%], both asserted at every horizon.

---

## 4. Simulation — one joint predictive distribution

200 000 Monte-Carlo paths, seed 20260929. On each path the log weekly-equivalent case rate at
step *k* is the central increment plus the following, so that `new` and `cumulative` at all four
horizons come from **one joint distribution** and the CSV reports its marginal quantiles.

| component | parameter | value | what it rests on |
|---|---|---|---|
| step-1 log-level shock | `SD_LEVEL1` | 0.125 | the trailing 7/10/14-day weekly-equivalents (395/414/434) now agree on direction and the provincial split closes exactly — down from 0.135. Still large: contact follow-up fell to 74.7% and the week ended on its highest day. |
| per-step log random walk | `SD_RW` | 0.145 | Funk et al. 2019 — calibration "deteriorated rapidly at longer forecasting horizons" |
| persistent growth offset | `SD_OFFSET` | 0.085 | the trend's *direction* is well supported; its *magnitude* is not. The adopted −8.7%/week is a heavily damped read of realised steps of −21% and −16%. At this sd, a continuation of the realised rate to +4 sits near the 15th–20th percentile — where a scenario with this much support belongs, rather than in the extreme tail. |
| control regime, from +2 | `P_CONTROL`, `G_CONTROL` | 0.28, −0.080/step | positivity down at higher throughput; North Kivu down two weeks running (269→133→121); every top-down fit negative; and §7's finding that this deliverable has over-predicted at +1 more often than under-predicted, the two most recent scorable runs by ≈1.3 half-widths |
| expansion regime, from +2 | `P_EXPANSION`, `G_EXPANSION` | 0.22, +0.085/step | §5 — the anchor week ended on a flare, not a trough |
| observation noise | `NB_SIZE_CASES` / `_DEATHS` | 100 / 80 | weekly CV 10.0% / 11.2%; fitted daily quasi-Poisson dispersion (1.7–2.6) understates weekly noise |
| backlog dump | `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_DEATH_FRAC` | 0.11/week, 110 cases, 0.60 deaths per dumped case | one documented dump in ~14 weeks = 0.071 base, raised because Ituri's throughput is still below its early-September level. The dump carries deaths at 0.60 per case because the 2026-07-22 dump did (+369/+236 = 0.64, far above the incident ψ′, since retrospective case-finding is dominated by post-mortem confirmations). Without this the upper tail would imply an implausibly low CFR on exactly the paths where a dump lands. |
| ψ′ spread / walk / drift | `PSI_SPREAD`, `PSI_WALK`, `PSI_DRIFT` | 0.080 / 0.045 / 0.000 | realised lag-blended ψ′ spans 0.4346–0.5304 over five weeks |
| CFR guard rail | `CFR_LO`, `CFR_HI` | 0.43, 0.57 | applied **path-wise** to cumulative deaths, which are also forced non-decreasing, so no path implies an impossible CFR |

**Dependence between horizons.** Three of the components are explicitly persistent across
horizons and are what makes the cumulative bands widen faster than the `new` bands: the step-1
level shock (drawn once, carried to all four steps), the growth offset (drawn once, applied with
weight `D_k`), and the regime (drawn once, applied from +2 with weight `D_k − 1`). Only the
random walk and the observation noise are fresh at each step, and the random walk accumulates.
The result is strong positive dependence between horizons, which is the epidemiologically
honest structure: if the decline is steeper than the central read, it is steeper at every
horizon, not independently re-drawn each week.

**Interval calibration.** §7 scores 52 prior DRC cumulative forecast–outturn pairs: **24/52 =
46.2%** inside the nominal 50% band and **49/52 = 94.2%** inside the nominal 90% band. The 90%
band is well calibrated and is left alone. For the inner bands, the half-width scaling that
would take 46.2% coverage to 50% under a normal working assumption is
z(0.750)/z(0.731) = 0.6745/0.6154 = **1.096**; **half** of that is applied
(`CAL_HALF = 0.5` → `CAL50 = 1.0482`, capped by `CAL50_CAP = 1.20`), because 24/52 is well
within one standard error of 50% and the correction should not overshoot on n = 52. The
correction is applied in full to every band at or below 50% and tapered linearly to 1.000 at
the 90% band.

**Why the widths change as they do across horizons.** At +1 the only uncertainty is the level,
one random-walk step, and observation noise, and the 8-day bridging window itself adds a little
(a longer window is a larger count, so the *absolute* band is wider than a 7-day band would be
while the relative band is similar). From +2 the growth offset and the regime start to bite with
weight `D_k`, and the random walk accumulates as √k, so the bands widen steadily. For
`cumulative` the widening is faster still, because a path that is high at +2 is high at +3 and
+4 as well and those errors add.

---

## 5. Intervention effects inside the window — assessed, not assumed

**Pharmaceutical: no turning point is possible inside these four weeks, and none is modelled.**
From `pharma_summary.json`: ERVEBO is used only under research protocol against BDBV; WHO's
Vaccine Technical Advisory Group had, as of 2026-08-09, prioritised ERVEBO as an *arm* in
**planned Phase II/III BVD vaccine trials**, with the protocol still "in the final stages of
development", and a vaccine-effectiveness evaluation of prior Ebola vaccination against BDBV
still had its protocol "under final review". Nothing in the repository dated on or before the
cutoff reports a BDBV-effective vaccine or therapeutic in programmatic use. Worse, supply is
going backwards where vaccination *is* under way: Bas-Uélé's **ERVEBO stock stood at zero doses
on 24 September** with resupply awaited, and only 1 000 people (7.6% of a 13 202 target) had
been vaccinated in the province, with nobody at all at Aketi, Ango or Bili.

**Non-pharmaceutical: the response is expanding but its measurable indicators are
deteriorating.** Capacity is being added (a transit centre under construction at Buta HGR
through 22–26 September; case-management and vaccination inputs deployed; Gwaka CTE operational
and supplied in Sud Ubangi; provincial political leadership engaged in Tshopo). But the one
quantitative NPI indicator with a continuous series — contact follow-up — fell through the
anchor week to **74.7%**, far below the 95% operational target, in every major province. So the
model assumes **no net NPI-driven inflection inside the window**: the central path is the
statistical trend, and the NPI evidence enters only through the regime mixture, where it is the
main reason `P_EXPANSION` stays as high as 0.22 against `P_CONTROL` 0.28.

**The concrete downside-to-control / upside-to-cases items behind that mixture**, all in-repo
and all dated inside the anchor week:

- Ituri's 26 September flare: 57 cases, INSP flagging *"a marked rise in confirmed-case
  notification in the province, concentrated in Mandima health zone (9 vs 25 cases, +177.8%)"*,
  with 27 of the 57 confirmed post-mortem in the community.
- National contact follow-up 84.5% → **74.7%** across the week; Ituri 85.5% → 73.2%.
- **A response worker was shot dead** at the Vulemba control point (Butuhe health area,
  Kalunguta HZ, North Kivu) at about 12:25 on 26 September. Insecurity also continued to
  constrain safe burials in Mandima.
- Six suspected cases **left the Mambasa Ebola treatment centre against medical advice** after a
  fire at the general referral hospital, returning untested to the community.
- A body arriving from Uganda and intercepted at the Dele control point (Rwampara, Ituri) on
  26 September **could not be swabbed** for want of security-team cooperation — 0% of bodies
  intercepted at Ituri's crossings that day were swabbed.
- A rumour attributing child deaths to the Ebola vaccine is circulating in North Kivu; refusals
  recur daily in Tshopo (resolved same-day, but recurring); the Wamba HGR and ETC have **no
  water source**; major medicine stockouts persist across four Haut-Uélé health zones.
- Geographic expansion continues: 7 provinces, 63 of 167 health zones, 246 of 3 104 health
  areas.

---

## 6. Results

**DRC — anchor 2026-09-26: 8 067 confirmed cases, 3 901 confirmed deaths**

| h | horizon_date | d | span | **new cases** median | 50% | 80% | 90% |
|---|---|---|---|---|---|---|---|
| +1 | 2026-10-04 | 8 | 8 d | **426** | 357–508 | 309–590 | 283–645 |
| +2 | 2026-10-11 | 15 | 7 d | **353** | 280–443 | 231–537 | 206–601 |
| +3 | 2026-10-18 | 22 | 7 d | **332** | 249–437 | 197–550 | 172–628 |
| +4 | 2026-10-25 | 29 | 7 d | **315** | 226–433 | 171–563 | 146–658 |

| h | **cumulative cases** median | 50% | 80% | 90% |
|---|---|---|---|---|
| +1 | **8 493** | 8 424–8 575 | 8 376–8 657 | 8 350–8 712 |
| +2 | **8 854** | 8 723–9 007 | 8 631–9 158 | 8 583–9 258 |
| +3 | **9 193** | 8 994–9 431 | 8 856–9 668 | 8 784–9 829 |
| +4 | **9 514** | 9 240–9 853 | 9 055–10 193 | 8 960–10 434 |

| h | **new deaths** median | 50% | 80% | 90% |
|---|---|---|---|---|
| +1 | **205** | 166–250 | 138–294 | 123–325 |
| +2 | **169** | 128–220 | 101–272 | 87–309 |
| +3 | **158** | 114–216 | 86–276 | 72–320 |
| +4 | **149** | 102–213 | 74–283 | 61–333 |

| h | **cumulative deaths** median | 50% | 80% | 90% | implied CFR |
|---|---|---|---|---|---|
| +1 | **4 106** | 4 067–4 151 | 4 039–4 195 | 4 024–4 226 | 48.35% |
| +2 | **4 280** | 4 207–4 366 | 4 153–4 449 | 4 126–4 505 | 48.34% |
| +3 | **4 442** | 4 332–4 574 | 4 254–4 703 | 4 213–4 792 | 48.32% |
| +4 | **4 596** | 4 447–4 778 | 4 343–4 964 | 4 290–5 093 | 48.31% |

The CSV carries all nine nested bands (10%…90%); the three shown here are a readable subset.

**Reading the medians.** Per day: cases **53.3 → 50.4 → 47.4 → 45.0** against 56.4/day in the
anchor week; deaths **25.6 → 24.1 → 22.6 → 21.3** against 28.9/day. The +1 new-case median of
426 against a central weekly rate of 369.9 is almost entirely the 8-day bridging window
(369.9 × 1.1269 = **416.8**); the remaining ≈9 is the 11% chance of a backlog dump pulling the
median up.

**Why the cumulative medians are not anchor + Σ(new medians).** Only at +1 do they coincide
(8 067 + 426 = 8 493, and the same holds at *every* quantile — enforced exactly). At +2..+4
the CSV reports the **marginal quantiles of the joint distribution**, and quantiles do not add:
anchor + Σ(new medians) gives 8 846 / 9 178 / 9 493 against the reported 8 854 / 9 193 / 9 514.
The 8–21 case gap is the expected consequence of positively dependent, right-skewed weekly
increments. Every path still satisfies cumulative = anchor + Σ(new) exactly, by construction.

**Interval widths — monotone widening at every band, as required:**

| series | 50% widths (+1…+4) | 90% widths (+1…+4) |
|---|---|---|
| cases, new | 151, 163, 188, 207 | 362, 395, 456, 512 |
| cases, cumulative | 151, 284, 437, 613 | 362, 675, 1 045, 1 474 |
| deaths, new | 84, 92, 102, 111 | 202, 222, 248, 272 |
| deaths, cumulative | 84, 159, 242, 331 | 202, 379, 579, 803 |

---

## 7. How the prior runs scored, and what changed as a result

Scoring every prior `forecasts/numbers/*_full.csv` DRC **cumulative** row whose horizon date now
has an observed value in the reference series: **52 forecast–outturn pairs**, of which
**24/52 = 46.2%** fall inside the nominal 50% band and **49/52 = 94.2%** inside the nominal 90%
band. The 90% band is well calibrated; the 50% band is mildly over-confident for a third
consecutive run, which is why `CAL50 = 1.0482` is applied (§4).

**+1 horizon of every prior run** (cumulative; "z-ish" = (obs − median)/half-width × 1.645, i.e.
roughly how many standard deviations the outturn landed from the median):

| run | metric | horizon date | median | 50% band | observed | z-ish |
|---|---|---|---|---|---|---|
| 2026-07-28 | cases | 2026-08-02 | 3 982 | 3 888–4 092 | 3 802 | −1.14 |
| 2026-07-28 | deaths | 2026-08-02 | 1 781 | 1 718–1 859 | 1 707 | −0.68 |
| 2026-08-04 | cases | 2026-08-09 | 4 336 | 4 269–4 417 | 4 381 | +0.38 |
| 2026-08-04 | deaths | 2026-08-09 | 1 983 | 1 945–2 029 | 2 011 | +0.41 |
| 2026-08-11 | cases | 2026-08-16 | 4 934 | 4 849–5 033 | 5 021 | +0.62 |
| 2026-08-11 | deaths | 2026-08-16 | 2 284 | 2 235–2 344 | 2 378 | +1.07 |
| 2026-08-18 | cases | 2026-08-23 | 5 745 | 5 654–5 849 | 5 584 | −1.07 |
| 2026-08-18 | deaths | 2026-08-23 | 2 759 | 2 706–2 822 | 2 680 | −0.87 |
| 2026-08-25 | cases | 2026-08-30 | 6 194 | 6 122–6 276 | 6 100 | −0.78 |
| 2026-08-25 | deaths | 2026-08-30 | 3 013 | 2 970–3 063 | 2 950 | −0.87 |
| 2026-09-01 | cases | 2026-09-06 | 6 607 | 6 539–6 688 | 6 686 | +0.69 |
| 2026-09-01 | deaths | 2026-09-06 | 3 218 | 3 184–3 258 | 3 226 | +0.14 |
| 2026-09-08 | cases | 2026-09-13 | 7 257 | 7 170–7 359 | 7 258 | +0.01 |
| 2026-09-08 | deaths | 2026-09-13 | 3 491 | 3 452–3 536 | 3 510 | +0.29 |
| **2026-09-15** | cases | 2026-09-20 | 7 912 | 7 827–8 010 | **7 733** | **−1.29** |
| **2026-09-15** | deaths | 2026-09-20 | 3 820 | 3 779–3 865 | **3 732** | **−1.37** |
| 2026-09-22 | cases | 2026-09-27 | 8 210 | 8 118–8 318 | *not yet observed* | — |
| 2026-09-22 | deaths | 2026-09-27 | 3 936 | 3 889–3 990 | *not yet observed* | — |

Mean z-ish over the 16 scorable +1 pairs is **−0.28**: a persistent mild **over-prediction**,
sharply worse in the most recent scorable run.

**The 2026-09-22 run's +1 (2026-09-27) is one day beyond the data horizon and is not formally
scorable. Interim diagnostic:** cumulative cases stood at **8 067** on 2026-09-26; one further
Sunday at the anchor-week rate with the fitted Sunday index (0.888 × 56.43 ≈ 50) implies ≈
**8 117** on 2026-09-27, against a predicted median of 8 210 with a 50% band of 8 118–8 318 —
i.e. essentially *at its lower quartile*, a third consecutive over-prediction, though a smaller
one than the 2026-09-15 run's. Deaths: 3 901 + ≈ 26 ≈ **3 927** against a predicted 3 936 (50%
3 889–3 990) — **on the median**. So last run's *deaths* model was right and its *case* path was
still slightly too high. That asymmetry is exactly what §3.7 acts on: ψ′ went **up** (0.455 →
0.470) while the case trend went **down** (−3%/week → −6.3%/week).

**What changed in this run because of that:**

| quantity | 2026-09-22 run | this run | why |
|---|---|---|---|
| DRC anchor | 7 672 / 3 699 (2026-09-19) | **8 067 / 3 901** (2026-09-26) | +395 / +202 realised |
| central weekly-new path | 467 → 421 (≈−3%/wk) | **370 → 306** (≈−6%/wk) | every fit steepened; the decline is now two weeks old and testing-verified |
| Ituri adopted rate | −0.045/week | **−0.074/week** | its throughput recovered and its cases still fell — the named upside risk was tested and did not fire |
| North Kivu adopted rate | −0.100/week | **−0.124/week** | a second consecutive fall (133 → 121) |
| per-province judgement | four hand-set rates | **one rule** (`PROV_DAMP`, `PROV_STEP1_WEIGHT`) + one documented floor | removes four degrees of freedom |
| bottom-up weight | 0.55 | **0.60** | the provincial split now closes exactly *and* two components are independently published |
| level blend on prev. week | 0.20 | **0.12** | two weeks of decline, not one |
| ψ′₀ | 0.455 | **0.470** | last run cut ψ′ one week too far; the anchor week realised 0.4787 |
| step-1 / RW / offset sds | 0.135 / 0.145 / 0.085 | **0.125** / 0.145 / 0.085 | the level is better determined; the growth magnitude is not |
| control / expansion regime | 0.25 / 0.20 | **0.28 / 0.22** | control tilt widened on the testing evidence and the over-prediction record; expansion weight also raised, for the Mandima flare and the follow-up collapse |
| backlog dump | cases only | **cases + 0.60 deaths per case** | the one documented dump added +369/+236; without this the upper tail implied an impossible CFR |
| interval calibration | 50% band only, CAL50 = 1.09 | **CAL50 = 1.048, tapered 50%→90%** | re-derived from 52 pairs (46.2% coverage), half-applied |
| cum cases at 2026-10-04 | 8 668 (90% 8 327–9 210) [+2] | **8 493** (8 350–8 712) [+1] | −175 (−2.0%) |
| cum cases at 2026-10-18 | 9 541 (90% 8 803–10 923) [+4] | **9 193** (8 784–9 829) [+3] | **−348 (−3.6%)** |
| cum deaths at 2026-10-18 | 4 521 (90% 4 157–5 218) [+4] | **4 442** (4 213–4 792) [+3] | −79 (−1.7%) |

---

## 8. Self-checks (all pass; the script exits non-zero otherwise)

Run by `reasoning/code/2026-09-29_numbers_model.py`, and independently re-verified against the
written file:

- header matches the specified 27 columns exactly; **16 rows**; `country` = `DRC` on all of them;
  all 16 metric × type × horizon combinations present exactly once
- `forecast_date` 2026-09-29, `anchor_date` 2026-09-26, `days_from_anchor` 8/15/22/29,
  `horizon_date` 2026-10-04 / 10-11 / 10-18 / 10-25 on +1…+4
- every value a **non-negative integer**; `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on
  all 16 rows
- `new` at +1 covers the **8-day bridging interval**; `new` at +2..+4 covers 7 days; spans sum to
  29 = `days_from_anchor` at +4
- **+1 cumulative = anchor + +1 new at every one of the 19 quantiles**, for both metrics
- every cumulative quantile **≥ anchor** and **non-decreasing across horizons**
- interval widths **non-narrowing with horizon** on all 8 series × 3 sampled bands
- implied cumulative CFR inside the operating guard rail [43%, 57%] *and* the historical BDBV
  band [40.0%, 54.8%] at every horizon; cumulative deaths forced non-decreasing path-wise
- every new-case median strictly positive
- source reconciliations of §1.4: provincial split sums to the national weekly totals in all
  three weeks; INSP N°128's provincial cumulatives sum to 7 672; the build-up reproduces the
  8 067 anchor and INSP N°135's separately published Ituri 6 155 and Bas-Uélé 10; the previous
  week's lab positives equal the two provinces' confirmed cases
- no fitted week touches the 2026-07-22 DHIS2 dump; `g_top` lies between the two pooled
  top-down reads; `PSI0` lies between the 2-week and 4-week pooled ψ′ and reproduces the anchor
  week to within 6%; the level blend lifts the anchor week by ≤5%

---

## 9. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. **Reporting continues in its current form** — daily INSP sitreps, same case definition, same
   confirmed/probable split. A definitional change or a second DHIS2 harmonisation would break
   the forecast; the latter is priced at 11%/week.
2. **The decline is real but does not persist at the realised rate.** Realised steps were −21%
   and −16%/week; the adopted central is −6.3%/week at +1. If the realised rate did persist, the
   +4 cumulative would land near the 15th–20th percentile of this forecast (≈9 150), inside the
   80% band but below the 50% band. That is a deliberate, named consequence of `PHI` and
   `PROV_DAMP`, and `SD_OFFSET` is set so that scenario is not pushed into the tail.
3. **Ituri's 26 September flare is a one-day event, not the start of a rebound.** This is the
   single largest upside risk and it is *not* symmetric with the downside: Ituri is 61% of
   weekly confirmations, and a Mandima-driven return to ~300 Ituri cases/week would put the
   national total back near 450–500/week and carry the +2/+3 outturn toward the top of the 90%
   band. It is the main reason `P_EXPANSION` is 0.22 and `G_EXPANSION` is +0.085.
4. **Falling contact follow-up does not translate into a step change in reported counts.** The
   model treats the 84.5% → 74.7% slide as widening uncertainty, not as a level shift. If it is
   instead suppressing detection, reported counts fall *faster* than forecast in the near term
   and then partly return through the post-mortem channel — a pattern the random walk plus the
   regime mixture can express but does not centre on.
5. **ψ′ stays near 0.470 with zero drift**, and Sunday remains the weakest reporting day, so the
   8-day +1 window is worth 7.888 day-of-week-weighted days.

**Where the data were too thin for a defensible forecast**

- **National sample throughput before 22 September** is not published in the repository at the
  national level; the previous week's denominator (§3.3) is the Ituri + North Kivu sum, which
  covers ~89% of confirmations but not all of them. The comparison is therefore directionally
  solid but not exact, and it is used as a *check on sign*, not as a covariate in the model.
- **Provincial deaths** are not published as a provincial time series; they are reconstructible
  only from INSP's daily community + intra-CTE decomposition. The provincial CFR figures quoted
  in §3.7 are therefore **diagnostic, not a modelling input** — the deaths model is national.
- **Provincial cumulatives before 2026-09-12** are no longer quotable from the current
  `spread_summary.json` narrative window. The bottom-up model deliberately uses only the three
  weeks that are fully supported, which is why it reads a 1-step and a 2-step rate and nothing
  longer.
- **Sud Ubangi**, the 7th affected province, remains essentially unmonitorable: 2 confirmed
  cases, 1 death, and the province's surveillance indicators were absent or partial for much of
  the period. It sits inside the "Other" residual, which is floored at flat growth precisely
  because it cannot be fitted.
- **Sub-provincial (health-zone) dynamics are not modelled.** Ituri's zones move in opposite
  directions within the same week (on 26 September Mandima 25, Rwampara 8, Nia-Nia 7, Nizi 6,
  Bunia 5), and there is no consistent health-zone time series in the repository to fit, so each
  province is a single compartment. The Mandima flare is handled through the regime mixture
  rather than through a zone-level model.
- **The alert series remains unusable as a detection-effort covariate**; testing volume,
  positivity and contact follow-up are used instead. And one column of the reference file
  (`national_suspected_cases_in_isolation`) is demonstrably mis-scraped for 23–25 September
  (§3.2), which is a reminder that the non-target columns of this series need checking against
  the sitrep text before use.
