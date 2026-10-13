# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-10-13 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-10-13T00:00Z — nothing published on 2026-10-13 is used
**Output CSV** `forecasts/numbers/2026-10-13_full.csv` — 16 rows, DRC only, 27-column header
**Model code** `reasoning/code/2026-10-13_numbers_model.py` — deterministic (seed 20261013,
150 000 Monte-Carlo paths), pure standard library, no network, prints the whole derivation,
scores every prior run, and exits non-zero if any self-check fails. Reproduce with:

```
python3 reasoning/code/2026-10-13_numbers_model.py
```

Every value in the CSV is produced by that script. No forecast number is typed in by hand:
each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Re-running the script
twice reproduces the CSV byte-for-byte (md5 `b8bb69f1…`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected
cases are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables
(`forecasts/spread/`, `forecasts/turning_points/`, `forecasts/underreporting/`,
`forecasts/future_underreporting/`).

**Headline — the plateau continues, and for the first time in three runs the testing signal
agrees with the decline.** National weekly confirmations over the three anchor-aligned weeks to
2026-10-10 went **395 → 477 → 434**; weekly confirmed deaths went **202 → 213 → 222**. The
anchor week is a down-week on cases, and the denominator now corroborates it rather than
contradicting it: national sample throughput **rose 8.7 %** (371 → 403 samples/day) while
positivity **fell** from 16.8 % to 15.4 % and confirmations fell 9.0 %. All three signs are the
exact reverse of the 2026-10-06 run. Contact follow-up recovered from 73.1 % (2 Oct) to 79.7–
82 % (4–7 Oct) on a contact denominator that stopped growing. Against that, the epidemic is
**recomposing**: Ituri's weekly confirmations fell 273 → 212 while North Kivu's rose 121 → 170
→ 187, so North Kivu is now 43 % of national confirmations, it has the higher case fatality
(58.1 % vs Ituri's 46.0 %), its suspect beds were 95.8 % full on 10 October, and geographic
expansion continued (Dakwa, Bas-Uélé newly affected 8 October → 65 of 167 health zones). The
central path is therefore a **mild continuing decline of ≈ −2.3 %/week**, essentially the same
shape as the last run. DRC cumulative confirmed cases **8 978 → 10 750** (90 % 10 044–12 017)
and deaths **4 336 → 5 208** (90 % 4 873–5 801) by 2026-11-08.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, weekly table, day-of-week fit, growth fits, death ratio, prior-run scoring |
| `data/spread-summaries/spread_summary.json` (DRC country record) | INSP situation reports N°129–149 quoted verbatim: daily **provincial** case splits (§5), the daily community vs intra-CTE death split (§7), the cumulative totals used to reconstruct 3, 7 and 8 October (§1.3), the WHO AFRO weekly sitrep 21 cross-check (§1.4), health-zone counts |
| `data/context-summaries/context_summary.json` | national sample throughput and positivity 22 Sep – 10 Oct (§4); contact-follow-up series 2–7 Oct; laboratory-network size; alert-handling, referral-refusal, security and data-completeness context (§8) |
| `data/npi-summaries/npi_summary.json` | national daily samples analysed / positives; response activities (CTE construction, IPC, community engagement) |
| `data/pharma-summaries/pharma_summary.json` | vaccination and treatment status (§8) |
| `forecasts/numbers/*_full.csv`, `reasoning/2026-10-06_numbers-forecast-full.md` | prior forecasts, scored in §9 |

`data/processed/uganda/*.csv` were read and are **not used**: Uganda's outbreak is recorded as
ended (last confirmed case 2026-06-21; WHO/Africa CDC declared it over on 2026-08-27), and this
deliverable is DRC-only. Other countries — including the Kenya importation confirmed 6 October
— enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted in this run; the previous run is read directly from
`forecasts/numbers/2026-10-06_full.csv` and scored in §9.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-10-13

| Source | URL | Used for |
|---|---|---|
| UK HSA, "Outbreaks under monitoring: week 40 (week ending 4 October 2026)", gov.uk, page updated **2026-10-09** | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-40-week-ending-4-october-2026 | **independent cross-check** of the reference series at 2026-10-04 (8 603 confirmed cases / 4 148 confirmed deaths — reproduces the in-repo series exactly, asserted in the script) and the **provincial cumulative split** used for the death-mix drift: Ituri 6 450 cases / 2 968 deaths, North Kivu 1 729 / 1 005; qualitative note of "an increase in the number of new cases" in North Kivu; 64 health zones in 7 provinces |
| "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models, an Empirically Recalibrated Bayesian Model, and a Data-Driven Baseline–Bayesian Ensemble, Using Daily Surveillance Data", medRxiv preprint 2026.07.28.26359159 | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1.full | **forecast-method evidence specific to this outbreak**: a recent-7-increment **baseline** was the most accurate point forecaster for confirmed cases (median APE 3.2 % / 5.9 % / 10.7 % at 7 / 14 / 21 days); optimal ensemble weight on the baseline w ≈ 0.8–0.9 for cases and ≈ 0.5–0.6 for deaths; empirical recalibration of a Bayesian negative-binomial model lifted 80 % coverage from 66.7 % → 80.0 % at 7 d and 41.0 % → 76.9 % at 14 d but only **29.0 % → 51.6 % at 21 d**; **28-day forecasts were never evaluated** because no origin reached the maturity threshold |
| WHO Disease Outbreak News series, most recent item returned by a web search on **2026-10-13** being 2026-DON614 (published **2026-08-01**); the search also returned 2026-DON602/607/608/612 | https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614 | standing risk assessment (very high nationally, high for bordering countries, low elsewhere); PHEIC determined 2026-05-17 and maintained at the Emergency Committee of 2026-08-18; Uganda's outbreak declared over by WHO and Africa CDC on 2026-08-27; Kenya's first confirmed case reported 2026-10-06. No current count is taken from WHO. (2026-DON618 of 2026-09-25, cited by the 2026-10-06 run for its qualitative provincial trend read, was **not** re-fetched this run and nothing here rests on it.) |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly at longer horizons → `SD_RW`, `PHI` |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §6 (`CAL50`) |

No web source supplied a current-outbreak count. Where the UK HSA page and the series can be
compared, they agree exactly.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-10-10** (a Saturday; the series
stops three days before forecast_date):

| | value |
|---|---|
| `anchor_date` | **2026-10-10** |
| `national_cumulative_confirmed_cases` | **8 978** |
| `national_cumulative_confirmed_deaths` | **4 336** |
| implied cumulative reported CFR | **48.2958 %** |

Both are asserted in section A of the script.

**Three days are blank in the processed CSV and are reconstructed from in-repo INSP sitreps.**
These are reconstructions, not interpolations — each closes exactly against the CSV:

| day | source | reconstruction | closure check |
|---|---|---|---|
| 2026-10-03 | no sitrep N°142 in the repo. **N°143** (reporting day 4 Oct) states 59 new cases / 34 deaths of the day and cumulative 8 603 / 4 148, which **is** the CSV's 10-04 row | 8 603 − 59 = **8 544**; 4 148 − 34 = **4 114**, i.e. **+102 cases / +34 deaths on 3 October** | the 10-04 increment it implies equals N°143's own published day count |
| 2026-10-07 | **N°146**: 59 new cases / 37 deaths, cumulative **8 787 / 4 242** | CSV 10-06 (8 728) + 59 = 8 787 ✓; 4 205 + 37 = 4 242 ✓ | closes from the left |
| 2026-10-08 | **N°147**: 58 new cases / 33 deaths, cumulative **8 845 / 4 275** | 8 787 + 58 = 8 845 ✓, and CSV 10-09 (8 914) − N°148's 69 = 8 845 ✓ | **closes from both sides** |

The 2026-10-03 figure is the only one that is a *residual* rather than a published daily count.
It falls on a Saturday and is the largest single day in the recent record, so it is **excluded
from the day-level fits** (day-of-week index, daily Poisson GLM) via `DAILY_FIT_EXCLUDE`, while
being kept in every weekly aggregate, where it is exact because those are cumulative
differences. This is a named, documented choice and the script prints it.

### 1.4 Source agreement at and around the anchor — four checks, all exact and all asserted

**(a)** WHO AFRO weekly external situation report 21 (data as of 4 Oct 2026, quoted in
`spread_summary.json`): "487 confirmed cases and 224 confirmed deaths … in the week ending
4 October", cumulative 8 603 / 4 148. The series gives 8 603 − 8 116 = **487** and
4 148 − 3 924 = **224**. Exact.
**(b)** UK HSA week 40 (gov.uk, updated 2026-10-09): 8 603 / 4 148 at 4 October. Exact.
**(c)** The **20** daily provincial splits from INSP N°129–N°149 sum to the national daily
increment in the reference series on **every one of those 20 days**.
**(d)** INSP's daily count of **positive samples equals the day's new confirmed cases on all 18
days** where both are published (22 Sep – 10 Oct, excluding days with no national lab line).
The case series is therefore *mechanically* throughput × positivity, which is what makes §4 a
direct decomposition rather than an analogy.

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-10-10 (Saturday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-10-13: **2026-10-18, 10-25, 11-01, 11-08** |
| `days_from_anchor` | **8, 15, 22, 29** |
| `new` at `+1` | reported increase 2026-10-11 → 2026-10-18 inclusive — an **8-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

The 8-day bridging window runs Sunday→Sunday and therefore contains **two Sundays**. Sunday is
the weakest reporting day in every window fitted (index 0.886), so the window is worth
**1.1265 weekly-equivalents**, not the naive 8/7 = 1.1429. The index is the mean of four
Poisson-GLM fits (28/35/42/56 days, weekday dummies + trend) and sums to 7 by construction:

```
Mon 0.952   Tue 0.904   Wed 1.115   Thu 1.031   Fri 1.041   Sat 1.072   Sun 0.886
```

+2, +3 and +4 are exactly one week each, so their weight is exactly 1.0000.

---

## 3. Reading the dynamics

### 3.1 The national weekly series (anchor-aligned, Saturday-ending, day-of-week neutral)

| week ending | new cases | new deaths | deaths/cases | ratio vs prev |
|---|---|---|---|---|
| 2026-08-22 | 569 | 317 | 0.557 | — |
| 2026-08-29 | 527 | 269 | 0.510 | 0.926 |
| 2026-09-05 | 563 | 264 | 0.469 | 1.068 |
| 2026-09-12 | 596 | 300 | 0.503 | 1.059 |
| 2026-09-19 | 472 | 224 | 0.475 | 0.792 |
| 2026-09-26 | 395 | 202 | 0.511 | 0.837 |
| 2026-10-03 | 477 | 213 | 0.447 | 1.208 |
| **2026-10-10 (anchor)** | **434** | **222** | **0.512** | **0.910** |

**Level.** Trailing weekly-equivalents for cases: 7 d **434.0**, 14 d 455.5, 21 d 435.3,
28 d 444.5. For deaths: 7 d **222.0**, 14 d 217.5, 21 d 212.3, 28 d 215.2. Neither ordering is
monotone — the case series is a **level with noise around it** (and the death series is, if
anything, drifting very slightly up at short range while down at long range). Four consecutive
weeks now lie in 395–477, a ±9 % band around 435.

**Innovation scale.** The week-to-week log innovation sd of the weekly case series depends on
which weekday the weeks are cut on, so the script computes it under **all seven alignments**
using only weeks entirely after the 2026-07-22 dump:

```
Sat n=10 sd=0.1444   Fri 0.1730   Thu 0.1694   Wed 0.1521   Tue 0.1759   Mon 0.1662   Sun 0.1554
median across alignments: 0.1662
```

So a single −25 % or +21 % week-on-week step is a little over one standard deviation. Both the
09-26 trough (−16 %), the 10-03 rebound (+21 %) and the 10-10 fall-back (−9 %) are ordinary
draws. **No turning point is imposed in either direction.**

**Longer comparisons.** 21-day over 21-day: 1 306 vs 1 631 = **0.8007**, i.e. −7.4 %/week.
14-day over 14-day: 911 vs 867 = **1.0507**, i.e. **+2.5 %/week**. The two disagree in sign,
which is the whole forecasting problem this week and is why `SD_OFFSET` stays near 0.10.

### 3.2 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump in this outbreak is the **2026-07-22
  DHIS2 harmonisation** of the Ituri and North Kivu provincial databases (+369 cases /
  +236 deaths in the CSV that day). The longest window used to fit growth is 8 weekly points
  (first day used 2026-08-16) and 42 daily points (from 2026-08-30); both start **after** the dump,
  asserted in the script, so the adjustment is *proved* irrelevant rather than applied blind.
- **The three blank CSV days are a data-pull artifact, not a reporting interruption.** INSP
  sitreps N°143–N°149 are all present in the qualitative summaries and all reconcile exactly
  (§1.3). The only sitrep genuinely missing from the repository is N°142 for 3 October.
- **The 3 October residual (+102) is handled, not ignored** — kept in weekly totals, dropped
  from day-level fits (§1.3). Keeping it in the day-level fits would have pushed the Saturday
  index from 1.072 to 1.156 and moved `g_top` by +0.003 log/week; the effect on the CSV is
  immaterial, but the cleaner treatment is the documented one.
- **Right-truncation.** INSP publishes cumulative totals daily, and both the anchor and the
  start of every fitted week are full reporting days, so no partial week is compared with a
  full one.
- **A scraping artifact in a non-target column, deliberately not read as signal.** As in prior
  runs, `national_suspected_cases_in_isolation` intermittently carries INSP's *samples
  analysed* rather than patients in isolation. It does not touch the target columns and is not
  used.

---

## 4. The testing check — this week the denominator agrees with the numerator

National sample throughput and positivity, from INSP's daily national laboratory lines
(`npi_summary.json`, `context_summary.json`). Positives equal the day's confirmed cases
(§1.4d). Days on which INSP published no national lab line are absent, so the two earlier
blocks are 5 and 6 published days, not 7.

| window | days | samples | positive | positivity | per day |
|---|---|---|---|---|---|
| 22–26 Sep | 5 | 2 123 | 294 | 13.8 % | 424.6 |
| 27 Sep – 3 Oct | 6 | 2 227 | 375 | **16.8 %** | 371.2 |
| **anchor week 4–10 Oct** | **7** | **2 824** | **434** | **15.4 %** | **403.4** |

> Throughput **up 8.7 %/day**, positivity **down 8.7 %**, confirmations **down 9.0 %**.
> This is the benign combination: the fall in confirmed cases is **not** a denominator effect.
> All three signs are the reverse of the 2026-10-06 run, where throughput fell 11 %, positivity
> rose from 12.7 % to 17.1 % and confirmations rose 21 %. The script asserts the sign pattern.

Two supporting denominators point the same way:

- **Laboratory capacity is not the constraint.** INSP reports **26 active laboratories** as of
  4 October (from two at onset), with combined reported capacity above **4 700 samples/day**
  against the ~400/day actually run. A fall in confirmations cannot be attributed to a
  saturated laboratory network.
- **Contact follow-up recovered and the contact pool stopped growing**: 73.1 % on 2 October
  (23 876 of 32 654), 73.8 % on 3 October, **79.7 %** on 4 October (24 673 of 30 973), 80.4 %
  on 5 October (23 741 of 29 535), ~82 % on 6 October, **80.0 %** on 7 October (24 717 of
  30 891), described by INSP as "fluctuating" through 10 October. Still far below INSP's own
  95 % threshold, and **North Kivu is the weakest province** (76.8 % on 4 October), but the
  direction has reversed.

Counter-signal, and the reason this is not read as a clean turn: the epicentre dropped out of
the national surveillance tables twice inside the window (Ituri's alert indicators "not
available" for 8 October, no alert or contact data for 10 October), community-engagement report
completeness in Ituri was 36–39 %, and referral is failing — of Ituri's five validated live
alerts on 10 October only one was referred (20 %), two were refused admission to Mambasa for
lack of places, and 20–33 % of Ituri's post-mortem sampling attempts were defeated by
resistance over 7–10 October. Detection pressure is therefore moving in both directions at
once, which is priced into interval width, not into the level.

---

## 5. Provincial decomposition (bottom-up)

Weekly new confirmed cases, summed from the 20 daily INSP provincial splits (§1.4c). All three
columns close exactly on the national weekly totals (395 / 477 / 434), asserted in the script.
The 102 cases of 3 October have no published provincial split, so they are allocated **pro rata
to the shares of the other six days of their own week** — a stated rule, applied to that week
only.

| component | w/e 09-26 | w/e 10-03 | **w/e 10-10** | 1-step log | 2-step log/wk | r̂ | **adopted** |
|---|---|---|---|---|---|---|---|
| **Ituri** | 242.0 | 273.5 | **212.0** | −0.2546 | −0.0662 | −0.1604 | **−0.0802** |
| **North Kivu** | 121.0 | 170.4 | **187.0** | +0.0927 | +0.2177 | +0.1552 | **+0.0776** |
| Haut-Uélé | 24.0 | 26.7 | **22.0** | −0.1941 | −0.0435 | −0.1188 | **−0.0594** |
| Other (Tshopo, Bas-Uélé, Sud Ubangi) | 8.0 | 6.4 | **13.0** | +0.7149 | +0.2428 | +0.4788 | **0.0000** |
| **total** | **395** | **477** | **434** | | | | |

The adopted rate is a **rule, not a per-province judgement**:

```
r̂_p       = PROV_STEP1_WEIGHT × (1-step log) + (1 − PROV_STEP1_WEIGHT) × (2-step log/wk)
adopted_p = PROV_DAMP × r̂_p                     [PROV_STEP1_WEIGHT = 0.50, PROV_DAMP = 0.50]
adopted_p = 0  if the component's mean weekly count < SMALL_COMPONENT_MIN_WEEKLY (= 20)
```

The small-component rule is **symmetric** (it is a cap as well as a floor), which is a change
from the 2026-10-06 run's one-sided `OTHER_FLOOR`. "Other" averages 9.1 cases/week over the
three fitted weeks; its realised 6.4 → 13 step is Poisson noise and projecting either an
exponential rise *or* a decline off single digits is indefensible. It is nevertheless the
**geographic-expansion channel** — Dakwa (Bas-Uélé) newly affected on 8 October taking the
national count to 65 of 167 health zones, Adja (Ituri) re-activating on 6 October, Tshopo
sporadic — so flat, not declining, is the right projection and the upside sits in the regime
mixture.

Implied bottom-up one-step national growth, arithmetic in full:

```
212.0·e^(−0.0802) + 187.0·e^(+0.0776) + 22.0·e^(−0.0594) + 13.0·e^0
  = 195.6 + 202.1 + 20.7 + 13.0 = 431.5
g_bu = ln(431.5 / 434) = −0.0058 /week   (ratio 0.9942)
```

**The composition shift is the important output here, not the growth rate.** The mix of weekly
confirmations moves Ituri 0.488 → 0.453 and North Kivu 0.431 → 0.468 in one step: North Kivu
overtakes Ituri as the largest contributor inside the +1 window on the central path. That is
what drives the small positive death drift in §7.

---

## 6. Top-down growth

Log-linear OLS on log(weekly new cases), anchor-aligned windows:

| window | slope (log/week) | se | weekly ratio |
|---|---|---|---|
| last 4 weeks | −0.0063 | 0.0478 | 0.994 |
| last 5 weeks | −0.0624 | 0.0425 | 0.940 |
| last 6 weeks | −0.0614 | 0.0279 | 0.941 |
| last 8 weeks | −0.0439 | 0.0160 | 0.957 |
| **inverse-variance blend** | **−0.0466** | — | **0.955** |

Poisson GLM on daily new cases, linear trend (per week) + weekday dummies, IRLS, 3 October
excluded:

| window | slope (log/week) | weekly ratio | quasi-Poisson dispersion |
|---|---|---|---|
| last 21 days | **+0.0459** | 1.047 | 1.77 |
| last 28 days | −0.0156 | 0.985 | 2.11 |
| last 35 days | −0.0764 | 0.926 | 2.21 |
| last 42 days | −0.0707 | 0.932 | 1.95 |
| **mean of the four** | **−0.0292** | **0.971** | |

**Adopted `g_top` = midpoint of the two pooled reads = 0.5 × (−0.0466 − 0.0292) = −0.0379/week
(ratio 0.963)** — a rule, so the two fit families get equal say; asserted to lie between them.
Note the 21-day GLM is now *positive*: a window that begins in the 09-26 trough reads as growth.
That is exactly why no single window is used.

### 6.1 The central path

```
g_cen = BOTTOM_UP_WEIGHT · g_bu + (1 − BOTTOM_UP_WEIGHT) · g_top
      = 0.45 · (−0.0058) + 0.55 · (−0.0379) = −0.0235 /week   (ratio 0.9768)
```

`BOTTOM_UP_WEIGHT = 0.45`, unchanged from the last run. The weight is much less load-bearing
than it was: the two reads now differ by only 0.032 log/week and **agree in sign**, where last
run they straddled zero and differed by 0.110. It is kept below one-half because the bottom-up
gives half its weight to a single week's step in a series whose log sd is 0.166, and because one
of its three weeks needs the 3 October allocation; it is not cut further because the
decomposition closes exactly on all three national weekly totals and is the only read that sees
the Ituri/North-Kivu recomposition.

**Level.** `LEVEL_BLEND_PREV = 0.12`:

```
L₀ = 434^0.88 × 477^0.12 = 438.9      (+1.1 % on the anchor week)
```

Checked in the script against the envelope of the 7/14/21/28-day trailing reads
(434.0–455.5): 438.9 sits inside it, near the bottom. The blend is kept small because the
medRxiv rolling-origin evaluation of *this* outbreak found a recent-7-increment baseline the
most accurate point forecaster for confirmed cases at 7–21 days, with optimal ensemble weight
0.8–0.9 on that baseline.

**Damped trend**, `PHI = 0.85`, cumulative factors D = 1, 1.85, 2.5725, 3.1866:

| step | rate = L₀·e^(g_cen·D) | weekly rate | window (weeks) | **central new cases** |
|---|---|---|---|---|
| +1 | 438.9 · e^(−0.0235) | **428.8** | 1.1265 | **483.0** |
| +2 | 438.9 · e^(−0.0435) | **420.3** | 1.0000 | **420.3** |
| +3 | 438.9 · e^(−0.0605) | **413.2** | 1.0000 | **413.2** |
| +4 | 438.9 · e^(−0.0749) | **407.3** | 1.0000 | **407.3** |

i.e. a weekly rate of 434 → 429 → 420 → 413 → 407, about **−2.3 %/week at +1 easing to
−1.4 %/week at +4**. Almost the same shape as the last run's 453 → 434 → 426 → 420 → 414, from a
lower starting level.

**No turning point is imposed, and none is removed.** The 6- and 8-week trends are negative and
enter through `g_top`; the 14-day-over-14-day comparison is positive and the 21-day GLM is
positive, and they enter through the near-zero `g_bu` and through `SD_OFFSET`; the blend lands
at a mild decline. Nothing in the evidence supports *either* a collapse *or* a re-acceleration
as the central case.

---

## 7. Deaths

**The lag weight is derived by rule from the data, not from literature.** A community death
confirmed by post-mortem swab enters the case series and the death series on the **same day**,
so it does not lag the case count at all; an intra-CTE death does. From the INSP daily splits:

| week | community deaths | total confirmed deaths | share |
|---|---|---|---|
| 2026-09-27 … 10-03 | 149 | 213 | 70.0 % |
| **anchor week 2026-10-04 … 10-10** | **143** | **222** | **64.4 %** |
| 2-week pooled | 292 | 435 | **67.1 %** |

```
PSI_LAG_W = s + (1 − s)·CTE_SAME_WINDOW = 0.671 + 0.329 × 0.35 = 0.7863   [CTE_SAME_WINDOW = 0.35]
```

down from 0.80 last run because the community share fell from 70.2 % to 64.4 %. (The
3 October community figure is not separately published; the script uses N°143's figure as a
placeholder in the *previous*-week pool only, and the pooled share moves by under one point
under any plausible alternative, so nothing in the CSV turns on it.)

The incident ratio ψ′ is estimated under the same blend in which it is used, which removes the
bias a naive same-window ratio carries when the case rate moves:

```
ψ′_t = deaths_t / (0.7863·cases_t + 0.2137·cases_{t−1})
```

| week ending | deaths | lag-blended denominator | ψ′ |
|---|---|---|---|
| 2026-09-12 | 300 | 588.9 | 0.5094 |
| 2026-09-19 | 224 | 498.5 | 0.4494 |
| 2026-09-26 | 202 | 411.5 | 0.4909 |
| 2026-10-03 | 213 | 459.5 | 0.4636 |
| **2026-10-10** | **222** | **443.2** | **0.5009** |

Pooled over the last 2 / 3 / 4 weeks: **0.4819 / 0.4847 / 0.4750**.
**`PSI0` = the median of the three pooled reads = 0.4819** — a rule, not a pick; asserted to lie
inside the envelope. Arithmetic check, asserted in the script:

```
0.4819 × (0.7863·434 + 0.2137·477) = 0.4819 × 443.2 = 213.6   vs 222 realised   → −3.8 %
```

**`PSI_DRIFT` is now positive and is computed, not assumed.** Last run it was set to zero because
the two composition arguments cancelled. They no longer cancel: the mix is shifting decisively
toward the province with the higher case fatality, and the provincial cumulative CFRs are now
externally available (UK HSA week 40, from INSP's provincial tables): Ituri 2 968/6 450 =
**46.0 %**, North Kivu 1 005/1 729 = **58.1 %**; the remaining components are held at the
national 48.3 %. Applying the §5 mix shift:

```
mix-weighted CFR   0.5142  →  0.5187      raw drift = ln(0.5187/0.5142) = +0.00868 /step
PSI_DRIFT = PSI_MIX_DAMP × raw, capped at PSI_MIX_CAP
          = 0.50 × 0.00868 = +0.00434 log/step        [PSI_MIX_DAMP = 0.50, PSI_MIX_CAP = 0.020]
```

It is halved because the provincial CFRs are *cumulative* ratios used as proxies for *incident*
ones, and capped so that a violent mix swing cannot drive the death forecast on its own. The
whole drift moves ψ from 0.4819 to 0.4903 over four steps — under two CFR points.

Central death path, `death_rate_k = ψ_k · (0.7863·rate_k + 0.2137·rate_{k−1})`, with `rate_0` =
the anchor week's 434:

| step | ψ | arithmetic | weekly death rate | **central new deaths** |
|---|---|---|---|---|
| +1 | 0.4840 | 0.4840·(0.7863·428.8 + 0.2137·434) | **208.1** | **234.4** (×1.1265) |
| +2 | 0.4861 | 0.4861·(0.7863·420.3 + 0.2137·428.8) | **205.2** | **205.2** |
| +3 | 0.4882 | 0.4882·(0.7863·413.2 + 0.2137·420.3) | **202.5** | **202.5** |
| +4 | 0.4903 | 0.4903·(0.7863·407.3 + 0.2137·413.2) | **200.4** | **200.4** |

Central cumulative path and implied cumulative reported CFR:

| horizon | cases | deaths | CFR |
|---|---|---|---|
| 2026-10-18 | 9 461 | 4 570 | 48.31 % |
| 2026-10-25 | 9 881 | 4 776 | 48.33 % |
| 2026-11-01 | 10 295 | 4 978 | 48.36 % |
| 2026-11-08 | 10 702 | 5 178 | 48.39 % |

against 48.30 % at the anchor — essentially flat, and inside the operating guard rail
[43 %, 57 %], which is asserted at every horizon on the published medians and enforced
**path-wise** in the simulation.

---

## 8. Intervention effects inside the window — assessed, not assumed

**Pharmaceutical: no population-level effect is possible inside these four weeks, and none is
modelled.** From `pharma_summary.json` and `context_summary.json` at the cutoff:

- **8 497 people vaccinated across 15 health zones in five provinces as of 4 October** — against
  a national epidemic of ~435 confirmed cases a week across 65 affected health zones. ERVEBO is
  deployed only for frontline-provider and compassionate vaccination; an Ervebo/Bundibugyo
  cross-immunity study was still being evaluated in Ituri.
- **Vaccination in the epicentre has been suspended since 30 September** and was still suspended
  on 10 October, pending supply from the national programme; the cross-immunity study is
  suspended with it. **Bas-Uélé's provincial stock was exhausted from 8 October** at 1 500 of a
  13 202 target (11.4 %), with its ultra-cold-chain units non-operational and no validated
  micro-plan or vaccination funds. Haut-Uélé had vaccinated 399 of 858 pre-registered frontline
  providers by 10 October.
- Investigational treatment and prophylaxis are running at trial scale: three trials continuing
  in Ituri, and in Tshopo a cumulative **439 people had received the experimental treatment, of
  whom 40 were confirmed cases**, by 10 October. Forty treated confirmed cases cannot move a
  national death series running at ~220/week.

**Non-pharmaceutical: real, incremental, and already inside the realised trend.** The
standards-compliant CTE at Isiro (Haut-Uélé) was handed over by WHO on 8 October; CTE and
transit-centre construction continues at Buta, Bafwasende, Konga-Konga and the CTE Meteo
extension in Kisangani; 11 tonnes of medicines were delivered to Bafwasende; the laboratory
network reached 26 active sites with >4 700 samples/day capacity; contact follow-up recovered to
80–82 %. These are capacity additions on a weeks-to-months timescale, not step changes; they are
embedded in the fitted trend and are the main support for `P_CONTROL`.

**Working against them, inside the window:** North Kivu's suspect beds **95.8 % full (158/165)**
with **31.2 % of patients (148) cared for outside a CTE/CT** on 10 October; Ituri's low-capacity
CTE/CTs at Mambasa, Lolwa, Mandima and Biakato refusing referrals, leaving the transfer rate of
suspected cases detected at the province's crossings at **0–20 %** on 9–10 October; two confirmed
cases escaping the Pawa CTE and a community perception of neglect there; a response team attacked
and a surveillance focal point seriously wounded in Kabondo (Tshopo) on 6 October; Bas-Uélé with
no standards-compliant CTE, no ambulance, no diesel stock from 7 October, weak community-death
alerting and contacts suspected of being concealed; 20–33 % of Ituri's post-mortem sampling
attempts defeated by resistance; Ituri and Sud-Ubangi absent from the national alert/contact
tables on 8 and 10 October; continuing geographic expansion (Dakwa newly affected 8 October,
Adja re-activated, the Kenya importation confirmed 6 October). WHO (DON618) names conflict,
insecurity, displacement and limited access as standing constraints.

**Net:** the control evidence improved this week (testing signs, contact follow-up, Isiro CTE,
laboratory capacity) and the expansion evidence is unchanged in kind but now concentrated in
North Kivu. The regime mixture is therefore re-tilted marginally back toward control —
`P_CONTROL = 0.27` against `P_EXPANSION = 0.25` — while keeping the expansion *magnitude*
slightly the larger of the two (`G_EXPANSION = +0.085` vs `G_CONTROL = −0.080`), because
bed saturation and failed referral in a growing province is the kind of condition that
produces a fast upside, not a slow one.

---

## 9. How the prior runs scored, and what changed as a result

**Coverage of every DRC cumulative forecast–outturn pair that is now observable (68 pairs):**

| | 50 % band | 90 % band |
|---|---|---|
| all 68 pairs | 30/68 = **44.1 %** | 61/68 = **89.7 %** |
| +1 (n = 20) | 45.0 % | **100.0 %** |
| +2 (n = 18) | 44.4 % | **83.3 %** |
| +3 (n = 16) | 37.5 % | **81.2 %** |
| +4 (n = 14) | 50.0 % | 92.9 % |

**+1 horizon of every prior run that is now observable** ("z-ish" = (obs − median) / half-width
× 0.6745, i.e. roughly how many standard deviations the outturn landed from the median):

| run | metric | horizon date | median | 50 % band | observed | z-ish |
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
| 2026-09-22 | cases | 2026-09-27 | 8 210 | 8 118–8 318 | 8 116 | −0.63 |
| 2026-09-22 | deaths | 2026-09-27 | 3 936 | 3 889–3 990 | 3 924 | −0.16 |
| **2026-09-29** | cases | 2026-10-04 | 8 493 | 8 424–8 575 | **8 603** | **+0.98** |
| **2026-09-29** | deaths | 2026-10-04 | 4 106 | 4 067–4 151 | **4 148** | **+0.67** |

Mean z-ish over the 20 scorable +1 pairs is **−0.184** — a mild residual over-prediction, much
reduced from −0.296 a week ago, because the two newly scorable pairs both came in high.

### 9.1 The 2026-10-06 run's +1 (2026-10-11) — the comparison this run was asked to make

The data horizon stops on 2026-10-10, **one day short** of that run's +1 date, so it is not
formally scorable. The interim diagnostic, using this run's own fitted day-of-week index:

```
realised 2026-10-03 … 10-10 (8 of the 9 days):            +536 cases, +256 deaths
implied Sunday 2026-10-11 at the anchor-week rate:
    cases   434 × (0.886/7) = +54.9
    deaths  222 × (0.886/7) = +28.1
implied 2026-10-11 cumulative  ≈  9 033 cases  /  4 364 deaths
```

Against the 2026-10-06 forecast: cases median **9 006**, hi10 9 025, hi20 9 045 → ≈ 9 033 lands
near the **57th percentile**; deaths median **4 357**, hi10 4 366 → ≈ 4 364 near the **54th
percentile**. **Both essentially on the median.** That run's central weekly rate of 434 at +1
(564 / 1.2753 = 442 weekly-equivalents) against a realised anchor week of 434 is a 1.8 % error
in the level — the best-centred +1 of the series so far, and a decisive improvement on the
2026-09-29 run, whose +1 landed at the 81st/74th percentile because it projected a 6.3 %/week
decline that did not happen.

**What changed in this run as a result:**

| quantity | 2026-10-06 run | this run | why |
|---|---|---|---|
| anchor | 8 442 / 4 080 (2026-10-02) | **8 978 / 4 336** (2026-10-10) | +536 / +256 realised over eight days |
| week alignment | Friday-ending | **Saturday-ending** | the anchor moved weekday; the whole weekly table is recut |
| blank CSV days | 1 (10-03 absent from the window) | **3 reconstructed and closed** (10-03, 10-07, 10-08) | §1.3 — the daily series is now complete to the anchor |
| central weekly path | 453 → 434 → 426 → 420 → 414 (≈ −2.1 %/wk) | **434 → 429 → 420 → 413 → 407** (≈ −2.3 %/wk) | the shape is **kept**, because it just scored on the median; the level follows the data down |
| testing read | throughput ↓ 11 %, positivity ↑ 12.7→17.1 % ⇒ a denominator effect | **throughput ↑ 8.7 %, positivity ↓ 16.8→15.4 %, cases ↓ 9 %** | all three signs flipped back to the benign combination |
| contact follow-up | 73.1 % and falling, pool growing | **79.7–82 %, pool stable** | recovered over 4–7 October |
| Ituri adopted rate | +0.036/wk | **−0.080/wk** | 273.5 → 212 |
| North Kivu adopted rate | +0.058/wk | **+0.078/wk** | 170.4 → 187; now 43 % of national confirmations |
| bottom-up vs top-down | straddled zero, 0.110 apart | **both negative, 0.032 apart** | the weight (0.45) is no longer load-bearing |
| small "Other" component | one-sided floor at flat | **symmetric flat rule** (mean weekly < 20) | the realised step is now +0.71; a one-sided floor would have let it through |
| ψ lag weight | 0.80 | **0.7863** | community-death share 70.2 % → 64.4 % |
| ψ′₀ | 0.485 (chosen inside envelope) | **0.4819** (median of pooled 2/3/4-wk reads — a rule) | |
| ψ drift | 0.000 ("arguments cancel") | **+0.00434 log/step, computed from the mix shift** | the mix no longer cancels: North Kivu (58.1 % CFR) overtakes Ituri (46.0 %) |
| step-1 sd / offset sd | 0.135 / 0.105 | **0.120 / 0.100** | level better determined (four weeks in 395–477); growth reads agree in sign — but the offset is cut only to 0.100, not 0.090, because 90 % coverage at +2/+3 is 83 %/81 % |
| control / expansion regime | 0.25 / 0.28 (expansion-tilted) | **0.27 / 0.25 (control-tilted)** | the testing and contact-tracing signals both turned |
| backlog probability | 0.09/week | **0.08/week** | 21 weeks since the only dump; the three blank days proved to be a pull artifact, not a backlog |
| interval calibration | CAL50 = 1.0642 (60 pairs, 45.0 %) | **CAL50 = 1.0769** (68 pairs, 44.1 %) | re-derived, half-applied |
| cum cases at 2026-10-18 | 9 450 (90 % 9 090–10 002) [its +2] | **9 468** (9 307–9 712) [+1] | +18 (+0.2 %), far tighter band |
| cum cases at 2026-11-01 | 10 325 (90 % 9 554–11 689) [its +4] | **10 329** (9 827–11 159) [+3] | +4 (+0.0 %) |
| cum deaths at 2026-11-01 | 5 003 (90 % 4 639–5 643) [its +4] | **4 999** (4 765–5 383) [+3] | −4 (−0.1 %) |

The last three rows are the useful summary: the **medians barely moved** at the dates both runs
cover, and the bands tightened because those dates are now one week closer.

---

## 10. Simulation — one joint predictive distribution

150 000 Monte-Carlo paths, seed 20261013. On each path the log weekly case rate at step *k* is

```
log rate_k = log L₀ + g_cen·D_k + lvl + offset·D_k + regime·(D_k − 1) + Σ_{j≤k} rw_j
```

so `new` and `cumulative` at all four horizons come from **one joint distribution** and the CSV
reports its marginal quantiles.

| component | parameter | value | what it rests on |
|---|---|---|---|
| step-1 log-level shock | `SD_LEVEL1` | **0.120** (↓ from 0.135) | four consecutive weeks in 395–477; the 7/14/21/28-day trailing reads span only 434–456; the +1 window is 8 days, not 9. Consistency check, asserted: √(0.120² + 0.145²) = 0.188 against a realised weekly log innovation sd of 0.166 (median over the seven week-cut alignments) — a ratio of 1.13, i.e. the model is slightly wider than the raw innovation scale, which is right because it also carries level and growth uncertainty |
| per-step log random walk | `SD_RW` | 0.145 | Funk et al. 2019; the medRxiv evaluation of this outbreak found recalibrated 80 % coverage falling to 51.6 % at 21 days and **28 days never evaluated** — our +4 is 29 days from the anchor |
| persistent growth offset | `SD_OFFSET` | **0.100** (↓ from 0.105) | the bottom-up (−0.006) and top-down (−0.038) reads agree in sign and are 0.032 apart, which argues for a cut; the **horizon-resolved coverage** of the prior runs (90 % band: 100 % at +1 but 83.3 % at +2 and 81.2 % at +3) argues against cutting it further. 0.100 is the compromise and the script prints the coverage table it is set against |
| control regime, from +2 | `P_CONTROL`, `G_CONTROL` | **0.27**, −0.080/step | testing signs all benign (§4); contact follow-up 73 % → 80–82 % on a stable pool; 26 active laboratories, >4 700 samples/day capacity; Ituri −8.0 %/week damped; Isiro CTE handed over 8 Oct; 21-day over 21-day −19.9 % |
| expansion regime, from +2 | `P_EXPANSION`, `G_EXPANSION` | **0.25**, +0.085/step | North Kivu 121 → 170 → 187 and now 43 % of confirmations, with suspect beds 95.8 % full and 31.2 % of patients outside a CTE/CT; Ituri referrals refused for lack of places (transfer rate 0–20 %); Dakwa newly affected 8 Oct (65 of 167 health zones); Ituri vaccination suspended since 30 Sep; Bas-Uélé stock exhausted, no CTE, no ambulance, no diesel; 14-day over 14-day **+2.5 %/week** |
| observation noise | `NB_SIZE_CASES` / `_DEATHS` | 100 / 150 | fitted daily quasi-Poisson dispersion 1.8–2.2 implies ~7 % weekly CV, which understates weekly noise; 100 / 150 give ~10.0 % / 10.7 % |
| ψ′ spread / walk / drift | `PSI_SPREAD`, `PSI_WALK`, `PSI_DRIFT` | 0.065 / 0.040 / **+0.00434 (computed)** | realised ψ′ spans 0.4494–0.5094 over five weeks (log sd ≈ 0.053); spread + walk + observation noise reproduces that envelope at +1. The drift is derived in §7, not chosen |
| backlog dump | `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.08/week, 110 cases, 0.55, 0.60 deaths per dumped case | one documented dump in ~21 weeks = 0.048 base, raised because three provincial databases are still consolidating and the epicentre dropped out of the national alert/contact tables twice inside the anchor week. The dump carries deaths at 0.60 per case because the 2026-07-22 dump did (+369/+236 = 0.64) — retrospective case-finding is dominated by post-mortem confirmations. Without it the upper tail would imply an implausibly low CFR on exactly the paths where a dump lands |
| CFR guard rail | `CFR_LO`, `CFR_HI` | 0.43, 0.57 | applied **path-wise** to cumulative deaths, which are also forced non-decreasing, so no path implies an impossible CFR |

**Dependence between horizons.** Four components are drawn **once per path** and are what make
the cumulative bands widen faster than the `new` bands: the step-1 level shock (carried to all
four steps), the growth offset (weight `D_k`), the regime (weight `D_k − 1`, active from +2) and
the ψ level shock. Only the two random walks and the observation noise are fresh each step, and
the random walks accumulate. The result is strong positive dependence across horizons, which is
the epidemiologically honest structure: if the decline is steeper than the central read, it is
steeper at *every* horizon rather than being re-drawn each week. It is also what makes the `+1`
cumulative quantiles exactly equal to anchor + the `+1` new quantiles while the later cumulative
quantiles are *not* the sum of the `new` quantiles.

**Where named scenarios land in the +4 cumulative-case distribution** (computed and printed by
the script, not asserted by hand):

| scenario | +4 cumulative cases | percentile |
|---|---|---|
| decisive control turn, −12 %/week sustained | 10 316 | **18.2 %** |
| `g_top` reasserts (−3.7 %/week), held undamped | 10 630 | **41.2 %** |
| flat at the anchor week (434/week) | 10 789 | **52.7 %** |
| sustained expansion +8.5 %/week | 11 200 | **76.0 %** |
| North-Kivu-led re-acceleration +15 %/week | 11 563 | **87.8 %** |

Every scenario with real support in §4–§8 sits inside the 80 % band, and the two that would
require a change of regime sit near its edges. That is where scenarios with this much support
belong.

**Why the widths change as they do across horizons.** At +1 the uncertainty is the level, one
random-walk step and observation noise; the 8-day window adds to the *absolute* width while
leaving the relative width close to a week's. From +2 the growth offset and the regime bite with
weight `D_k`, and the random walk accumulates as √k, so the bands widen steadily: the 90 % band
on `new` cases runs 329–734 at +1 (−33 %/+50 % of the median), 250–732 at +2, 216–818 at +3 and
189–904 at +4 (−54 %/+118 %). For `cumulative` the widening is faster still, because a path that
is high at +2 is high at +3 and +4 and those errors add: **9 307–9 712 at +1 (−1.7 %/+2.6 %)**
opens to **10 044–12 017 at +4 (−6.6 %/+11.8 %)**. The +4 band is deliberately wide: it is 29
days from the anchor, and the medRxiv rolling-origin study of this outbreak reported no
calibrated model at that range.

---

## 11. Results

`forecasts/numbers/2026-10-13_full.csv` — 16 rows. Medians and three of the nine bands:

**Cases**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (8 d) | 2026-10-18 | 329 | 410 | **490** | 585 | 734 |
| new | +2 | 2026-10-25 | 250 | 336 | **426** | 540 | 732 |
| new | +3 | 2026-11-01 | 216 | 312 | **420** | 563 | 818 |
| new | +4 | 2026-11-08 | 189 | 291 | **415** | 583 | 904 |
| cumulative | +1 | 2026-10-18 | 9 307 | 9 388 | **9 468** | 9 563 | 9 712 |
| cumulative | +2 | 2026-10-25 | 9 584 | 9 745 | **9 902** | 10 090 | 10 392 |
| cumulative | +3 | 2026-11-01 | 9 827 | 10 077 | **10 329** | 10 641 | 11 159 |
| cumulative | +4 | 2026-11-08 | 10 044 | 10 390 | **10 750** | 11 211 | 12 017 |

**Deaths**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (8 d) | 2026-10-18 | 171 | 205 | **239** | 279 | 347 |
| new | +2 | 2026-10-25 | 126 | 167 | **210** | 263 | 353 |
| new | +3 | 2026-11-01 | 109 | 156 | **207** | 276 | 397 |
| new | +4 | 2026-11-08 | 95 | 145 | **206** | 288 | 441 |
| cumulative | +1 | 2026-10-18 | 4 507 | 4 541 | **4 575** | 4 615 | 4 683 |
| cumulative | +2 | 2026-10-25 | 4 644 | 4 716 | **4 788** | 4 875 | 5 013 |
| cumulative | +3 | 2026-11-01 | 4 765 | 4 882 | **4 999** | 5 144 | 5 383 |
| cumulative | +4 | 2026-11-08 | 4 873 | 5 037 | **5 208** | 5 426 | 5 801 |

Implied cumulative reported CFR at the medians: **48.32 % / 48.35 % / 48.40 % / 48.45 %**,
against 48.30 % at the anchor — the small rise is the North Kivu mix drift of §7.

The medians sit slightly above the §6.1/§7 central path (490 vs 483.0 central new cases at +1)
because the backlog component is one-sided: with ~9 % probability of a dump in the 8-day +1
window it lifts the median by a few cases while fattening the right tail.

**Traceability.** Every CSV value is `row_quantiles()` in section J of the script applied to the
sorted Monte-Carlo sample for that metric × type × horizon, with the inner bands scaled by
`CAL50` and the scaling tapered linearly to 1.000 at the 90 % band (§12). The sample is produced
by section I from the parameters in section P, the central path in sections F and G, the growth
fits in sections C and D and the provincial decomposition in section E — all printed in full when
the script runs. The `+1` cumulative row is **constructed** as anchor + the `+1` new quantiles,
not re-sampled, so the identity holds exactly at all 19 quantiles.

---

## 12. Interval calibration from the realised record

Scoring every prior `forecasts/numbers/*_full.csv` DRC **cumulative** row whose horizon date now
has an observed value in the reference series (including the three reconstructed days):
**68 forecast–outturn pairs**, of which **30/68 = 44.1 %** fall inside the nominal 50 % band and
**61/68 = 89.7 %** inside the nominal 90 % band.

The 90 % band is close to nominal in aggregate and is left alone at the band level; the
horizon-resolved shortfall at +2/+3 is addressed structurally instead, by not cutting
`SD_OFFSET` as far as the growth agreement alone would justify (§10). For the inner bands, the
half-width scaling that would take 44.1 % coverage to 50 % under a normal working assumption is
z(0.750)/z(0.721) = 0.6745/0.5847 = **1.1538**; **half** of that is applied
(`CAL_HALF = 0.5` → `CAL50 = 1.0769`, capped by `CAL50_CAP = 1.20`), because 30/68 is within one
standard error of 50 % and the correction should not overshoot on n = 68. The correction is
applied in full to every band at or below 50 % and tapered linearly to 1.000 at the 90 % band.

---

## 13. Self-checks (all pass; the script exits non-zero otherwise)

Run by `reasoning/code/2026-10-13_numbers_model.py` and independently re-verified against the
written file:

- header matches the specified 27 columns exactly; **16 rows**; `country` = `DRC` on all of them;
  all 16 metric × type × horizon combinations present exactly once
- `forecast_date` 2026-10-13, `anchor_date` 2026-10-10, `days_from_anchor` 8/15/22/29,
  `horizon_date` 2026-10-18 / 10-25 / 11-01 / 11-08 on +1…+4
- every value a **non-negative integer**; `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on
  all 16 rows
- `new` at +1 covers the **8-day bridging interval**; `new` at +2..+4 covers 7 days; spans sum to
  29 = `days_from_anchor` at +4
- **+1 cumulative = anchor + +1 new at every one of the 19 quantiles**, for both metrics
- every cumulative quantile **≥ anchor** and **non-decreasing across horizons at every quantile**
- interval widths **non-narrowing with horizon** on all 4 metric × type series × 9 bands
- implied cumulative reported CFR inside the operating guard rail [43 %, 57 %] at every horizon;
  cumulative deaths forced non-decreasing and inside the guard rail **path-wise**
- every `new` median strictly positive
- source reconciliations of §1.3/§1.4: the three reconstructed days close against the CSV from
  both sides where both sides exist; WHO AFRO sitrep 21's 487/224 for the week ending 2026-10-04
  reproduces the series; all 20 INSP daily provincial splits sum exactly to the national daily
  increments; INSP's daily positives equal the day's new confirmed cases on all 18 published days
- the anchor week's testing signs are the benign combination (throughput up, positivity down,
  confirmations down)
- no week or day used to fit growth touches the 2026-07-22 DHIS2 dump; `g_top` lies between the
  two pooled top-down reads; `g_cen` lies between the bottom-up and top-down reads; `PSI0` lies
  inside the 2/3/4-week pooled ψ′ envelope and reproduces the anchor week to within 4 %; `L0`
  sits inside the envelope of the 7/14/21/28-day trailing reads; the day-of-week index sums to 7
  with Sunday weakest; the +1 window weight is below the naive 8/7
- √(`SD_LEVEL1`² + `SD_RW`²) is consistent with the realised weekly log innovation sd
- the written CSV is byte-identical across two runs of the script (md5 `b8bb69f1…`)

---

## 14. Key assumptions, and where the data were too thin

**Assumptions that do the work**

1. **Reporting continues in its current form** — daily INSP sitreps, same case definition, same
   confirmed/probable split, and the processed series keeps being filled in at its usual cadence.
   A definitional change or a second DHIS2 harmonisation would break the forecast; the latter is
   priced at 8 %/week. A related, *unmodelled* risk: the processed CSV left 3, 7 and 8 October
   blank even though the underlying sitreps existed. If a horizon date is blank in the processed
   series when this forecast is scored, the row cannot be scored at all — that is a pipeline
   risk, not a distributional one, and nothing in the bands addresses it.
2. **The four-week plateau at ~435 confirmed cases/week is a level with a mild downward drift,
   not a turning point in either direction.** This is the central judgement of the run. It rests
   on the non-monotone trailing reads, on the week-to-week log sd of 0.166 (every recent step is
   within about one sd of zero), on the testing decomposition of §4, and on the fact that the
   14-day and 21-day comparisons disagree in sign. If the 21-day trend reasserts itself the +4
   cumulative lands near the 41st percentile of these bands; if North Kivu drives a genuine
   re-acceleration it lands near the 88th.
3. **North Kivu's growth is treated as a level shift with persistence, not as a new exponential.**
   `PROV_DAMP = 0.50` halves its +0.155 r̂ before it enters the projection. If North Kivu is in
   fact re-entering exponential growth — it is now 43 % of national confirmations, its suspect
   beds were 95.8 % full, 31.2 % of its patients were being cared for outside a CTE/CT and its
   contact follow-up is the country's weakest — this forecast is too low, and that is the single
   largest named upside risk. It is also the main upside in **deaths**, because North Kivu's case
   fatality is 12 points above Ituri's.
4. **The improvement in testing and contact-tracing indicators is a real signal about
   transmission, not only about effort.** The model treats it as support for `P_CONTROL`, not as
   a shift in the central path. If instead it reflects a detection system that is catching up
   with an unchanged epidemic, the central path is slightly too low; if it reflects detection
   that is quietly failing in Ituri (which dropped out of the national tables twice in the week),
   reported counts fall faster than forecast in the near term and partly return through the
   post-mortem channel, where they are still confirmed and counted.
5. **ψ′ stays near 0.482 with a small mix-driven upward drift**, 78.6 % of a window's deaths track
   that window's cases, and Sunday remains the weakest reporting day, so the 8-day +1 window is
   worth 1.1265 weeks.

**Where the data were too thin for a defensible forecast**

- **2026-10-03 has no published daily count and no provincial split.** Its +102 is a residual
  (§1.3); it is excluded from day-level fits and its provincial allocation in §5 is a pro-rata
  rule applied to one week. An alternative allocation that gave all 102 to Ituri would move
  Ituri's adopted rate from −0.080 to −0.114 and `g_bu` from −0.006 to −0.023 — a 1.7 % change in
  the +1 central rate. The CSV is not sensitive to it, but it is a real soft spot.
- **National sample throughput is published irregularly.** Three of the 21 days in the comparison
  window carry no national lab line, so the two pre-anchor blocks in §4 are 5- and 6-day
  averages. The comparison is used as a **check on sign**, not as a covariate.
- **Provincial deaths are not published as a time series.** The provincial CFRs used for the
  ψ drift are INSP's *cumulative* provincial ratios (via the UK HSA page), which is why the drift
  is halved and capped. The deaths model is national.
- **Provincial cumulatives before 2026-09-20 are not quotable** from the current
  `spread_summary.json` narrative window, so the bottom-up model uses exactly the three weeks
  fully supported by daily splits — a 1-step and a 2-step rate, and nothing longer. With three
  points the bottom-up read is intrinsically noisy, which is why `BOTTOM_UP_WEIGHT` stays at 0.45.
- **Tshopo, Bas-Uélé and Sud Ubangi cannot be fitted** (0–10 confirmed cases a week each). They
  sit inside the "Other" residual, projected flat by the small-component rule, with the
  geographic-expansion upside carried by the regime mixture instead.
- **Sub-provincial (health-zone) dynamics are not modelled.** North Kivu's and Ituri's zones move
  in opposite directions within a week and there is no consistent health-zone time series in the
  repository to fit. Each province is a single compartment.
- **The alert series remains unusable as a detection-effort covariate** — its daily total swings
  with the number of provinces that report (3 035 alerts from six provinces on 6 October, 3 197
  on 7 October), and the epicentre was absent from it twice inside the anchor week. Testing
  volume, positivity and the contact denominator are used instead.
- **The contact-follow-up rate is used qualitatively only.** INSP's published comparators have
  repeatedly failed to reconcile with its own surveillance sections, and provincial coverage is
  reported on different denominators from day to day. It widens intervals and sets `P_CONTROL`;
  it is not a quantitative covariate.
