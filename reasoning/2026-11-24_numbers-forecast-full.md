# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-11-24 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands on 2026-11-24; nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-11-24_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-11-17_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-11-24_numbers_model.py`

```
python3 reasoning/code/2026-11-24_numbers_model.py              # the published run
python3 reasoning/code/2026-11-24_numbers_model.py --no-write   # same, writes nothing
python3 reasoning/code/2026-11-24_numbers_model.py W_BASE=0.85  # any parameter overridden
```

Deterministic (seed 20261124, 200 000 Monte-Carlo paths), pure standard library, no network.
Two consecutive runs write a byte-identical CSV (md5 `e0b07f5d0dccf1df1a2c2b718e184c41`).
The script prints its whole derivation, scores every prior run in `forecasts/numbers/`,
backtests its own point rule, runs **61 self-checks** and exits non-zero if any fails.
**Every value in the CSV is produced by that script; no forecast number is typed in by hand.**
Every judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in that series. Probable and suspected cases
are not part of the target; they enter only through interval width. This forecasts **reported
counts only** — not true epidemic size, not the timing of a curve-shape change, not spillover
to other countries, and not under-ascertainment. Those are sibling deliverables.

---

## Headline

**The plateau has tilted very slightly downward, and nothing in the evidence turns it into a
decline.** Anchor-aligned (Friday-ending) weekly confirmations now run **538 → 464 → 438 → 446**
and weekly confirmed deaths **255 → 244 → 230 → 243**. WHO's own published read for 2026-11-20
says the same thing in different words: the three-week totals fell **6.7 % (cases) and 4.6 %
(deaths)** between weeks 41–43 and 44–46 — which the reference series reproduces almost exactly
at −5.8 % and −4.5 % — while there is "no downward trend over the last six weeks" in the daily
count, and the response "is still not reaching the performance required to interrupt
transmission."

Two genuinely new things this week:

* **The last two reported days are low — 43 and 39 confirmations against a 63.4/day level —
  and they are not a testing artefact.** National throughput *rose* from ~556 to ~689 samples a
  day while positivity *halved*, 11.9 % → 6.0 %. That is a yield signal, not a denominator
  collapse. But two days cannot carry a trend, the denominator is contaminated by control
  re-samples and swabs taken from the dead, and the national isolation census roughly doubled
  (1 010 → 2 036) over the same fortnight, which inflates exactly the low-yield part of that
  denominator. The read is therefore **capped at −8 %/week and given 6 % weight** (§5.5).
* **The low case days did not transmit into deaths.** Deaths on the same two days were 37 and
  23, a death/case ratio of 0.73 against a 0.54 baseline. So the model does not feed the raw
  tail into the death-lag kernel (§6.3).

Net: **−1.76 %/week at the anchor for cases, damped to −0.92 %/week by +4; −0.29 %/week for
deaths.** DRC cumulative confirmed cases **11 762 → 13 639** (90 % 13 257–14 142) and deaths
**5 775 → 6 836** (90 % 6 611–7 179) by 2026-12-20.

**The second thing that changed is the width, and this is the substantive revision.** Scoring
all 44 fully observable `new` rows from this deliverable's own previous runs shows the published
**90 % band has covered 100 % of observations at every horizon** and the 80 % band 95 %, while
the 10 % and 20 % bands are close to nominal. The centre has been right since 2026-11-10; the
shoulders have been far too heavy. This run does not apply a blanket narrowing factor (that
would squeeze a centre that is already correct). It cuts the tail-fattening terms —
`G_REGIME` 0.095 → **0.058**, `P_HARM` 0.08 → **0.06**, `P_BACKLOG` 0.09 → **0.04** — and sets
the remaining structural terms so the simulated `sd(log new)` lands on the measured
realised-error profile with a small cushion (§10, §11). The +4 90 % band for new cases narrows
from a ratio of 2.49 to **2.31**; +2 and +3 widen slightly.

At the three horizons shared with last week the cumulative case medians move **−0.37 %,
−0.58 %, −0.77 %** and the death medians **+0.00 %, +0.05 %, +0.05 %**.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, the death ratio, the day-of-week factors, the reporting-artefact checks and the scoring of every prior run |
| `data/context-summaries/context_summary.json` | `risk_assessment` record for DRC, report date **2026-11-20** (WHO's weekly read: the three-week aggregate comparison, 48 of 68 health zones with active transmission, 22 of 54 comparable zones rising / 28 falling, and the response-performance verdict); `surveillance_data_quality` records for DRC, Haut-Uélé and national (daily samples analysed and positivity 2026-11-06 … 11-20; contact-follow-up rates 17–20 Nov; point-of-entry completeness; the 493 unallocated Ituri confirmed deaths on 2026-10-16 / 11-12 / 11-20); `security_access` records (Mabalako–Aloya, west of Kalunguta, Butuhe closed since 26 Sept) |
| `data/npi-summaries/npi_summary.json` | contact-follow-up series, safe-burial realisation rates, ring opening and decontamination coverage, provider strikes, the national isolation census (2 036 on 2026-11-20) |
| `data/pharma-summaries/pharma_summary.json` | vaccination coverage by province to 2026-11-21 and trial/therapeutic status (§7) |
| `data/spread-summaries/spread_summary.json` | provincial context (Ituri 68.3 % of cumulative and 59.0 % of new confirmations on 2026-11-20; North Kivu 38.5 % of new cases with 55.9 % lethality) |
| `forecasts/numbers/*_full.csv` (18 files) and `reasoning/2026-11-17_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-11-24

| Source | URL | Used for |
|---|---|---|
| ECDC, "Updates for Ebola disease outbreak caused by Bundibugyo virus – Multi-country – 2026", event page `2026-EIP-00026`, latest entry **19 November 2026** | https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026 | **independent cross-check of the reference series** on eight dates, 2026-11-04 … 2026-11-16. Every one agrees exactly: e.g. the 19 Nov update carries 11 504 confirmed cases / 5 630 deaths with data to 16 Nov, and the series gives exactly 11 504 / 5 630 at 2026-11-16. ECDC's latest entry is behind the series (data to 11-16 vs the anchor at 11-20), so **no external figure exists for the anchor and there is nothing to reconcile**. The eight pairs are hard-coded in section D of the script and asserted. |
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026** (indicators as of 30 October) | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Defines Scenario A (rapid control), B (persistent clusters, case rate not clearly declining) and C (large sustained outbreak, rising case rate, expanding footprint); judges **C most likely with several B indicators and no indicator matching A**, with moderate confidence; states explicitly that *none* of the indicators suggests rapid control within three months; warns that reported cases "may have stabilized" but that reporting lags or declines in reporting could mask continued growth. Also the basis for the pharmaceutical judgement in §7: no vaccine or therapeutic with demonstrated effectiveness against Bundibugyo virus is approved, Ervebo's effect against this strain is unclear, candidates are in early trials. It publishes **no numerical projection**, so it sets no number here — it sets the *symmetry* of the regime mixture and the refusal to impose a turning point. |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the forecast-method evidence behind `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon that could be fairly evaluated. Motivates (a) the large `W_BASE`, (b) no saturating curve, (c) the extra width at +4. |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to deaths as of 24 May, nearly six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number. |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |

**No web source supplied a current-outbreak count that is used as data.** The ECDC figures are
used only as assertions that the reference series and an independent publisher agree.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— e.g. the *count* of samples analysed nationally, never how a sample is processed.

### 1.3 The one standing external disagreement

Africa CDC's continental brief of 2026-11-01 and ECDC's 2026-11-05 entry both carry the
**harmonised** Ituri death track (+314 deaths; national CFR 51.6 %). The reference series stays
on the **un-harmonised** track — CFR **49.10 %** at the anchor — and the Ituri health-zone table
has carried the same **493 unallocated confirmed deaths** on 2026-10-16, 2026-11-12 and
2026-11-20, i.e. four clean weeks running. It is carried here as the explicit `P_HARM` branch
(probability **0.06** over the 30-day window, median +300 deaths, log-sd 0.50), landing in
exactly one window on the paths that draw it — a deaths-only, right-tail event — **not** as a
shift of the central path.

---

## 2. Frame

```
forecast_date   2026-11-24
anchor_date     2026-11-20   (latest date on or before the cutoff on which the DRC
                              series reports cumulative confirmed cases or deaths)
anchor          11 762 cumulative confirmed cases
                 5 775 cumulative confirmed deaths     (CFR 49.10 %)
country         DRC

+1  2026-11-29   days_from_anchor  9   new = 2026-11-21 .. 2026-11-29   (9 days, bridging)
+2  2026-12-06   days_from_anchor 16   new = 2026-11-30 .. 2026-12-06   (7 days)
+3  2026-12-13   days_from_anchor 23   new = 2026-12-07 .. 2026-12-13   (7 days)
+4  2026-12-20   days_from_anchor 30   new = 2026-12-14 .. 2026-12-20   (7 days)
```

The `+1` window is **9 days**, not 7 — two days longer than a week. Three of those nine days
(21, 22, 23 November) have already elapsed at the forecast date and a fourth is in progress;
their epidemiology is fixed but unreported. That makes `+1` both *wider* than a 7-day window
would be (one-and-two-sevenths of a week of count noise and growth uncertainty) and *not* as
much wider as a pure 9-day-ahead forecast would be.

`cumulative` at each horizon = the reported cumulative count on that date. On **every simulated
path** `cumulative = anchor + Σ new`, so the `new` and `cumulative` rows are marginals of one
object. The quantiles are not additive: only at `+1` does each cumulative quantile equal
anchor + the matching `new` quantile, and the script imposes that identity exactly.

---

## 3. The series the forecast starts from

180 rows carry a confirmed-case value, 2026-05-14 → 2026-11-20. Two reporting gaps in the last
90 days — 2026-10-09 covers three days, 2026-11-03 covers two — are spread evenly over the days
they cover so that weekly aggregates are not distorted by a missed sitrep. **Every Sunday since
2026-09-01 is reported individually**, which matters because all four horizons are Sundays.

Anchor-aligned weekly totals (week ending Friday; k = 0 is the week ending 2026-11-20):

| k | week ending | new cases | new deaths | deaths/cases |
|---|---|---|---|---|
| 0 | 2026-11-20 | 446 | 243 | 0.5448 |
| 1 | 2026-11-13 | 438 | 230 | 0.5251 |
| 2 | 2026-11-06 | 464 | 244 | 0.5259 |
| 3 | 2026-10-30 | 538 | 255 | 0.4740 |
| 4 | 2026-10-23 | 461 | 267 | 0.5792 |
| 5 | 2026-10-16 | 501 | 221 | 0.4411 |
| 6 | 2026-10-09 | 472 | 235 | 0.4979 |
| 7 | 2026-10-02 | 453 | 228 | 0.5033 |

Last 10 daily increments — cases `83 57 62 60 56 72 109 67 43 39`, deaths
`38 34 27 36 25 37 48 37 37 23`.

### 3.1 Reporting-artefact checks (all printed by the script)

**The two-day tail dip.** Last-2-day mean / prior-5-day mean = **0.563**, well below the 0.80
threshold the script uses to define a dip. Two independent checks:

1. *Does this series rebound after a tail dip?* Over 141 historical origins, the 17 with that
   ratio below 0.80 went on to a next-9-day total that was **0.984 ×** the trailing-7 pro rata;
   the other 124 origins ran at **1.075 ×**. So a tail dip here is **not** followed by a
   catch-up above the trailing week. **No upward bridging correction is applied** — the
   trailing week already contains the dip, and the level estimator in §4 uses that week.
2. *Is it a testing artefact?* No — see §5.5. Throughput went up, positivity went down.

**Day of week.** Over the last 56 days the raw weekday factors are mild (Thu 0.92, Fri 0.91,
Wed 1.07, Sun 1.07) and about 1.1 standard errors from 1 on n = 8 each, so they are damped by
half (`DOW_DAMP = 0.50`) and renormalised to mean 1: Mon 1.013, Tue 1.012, Wed 1.027, Thu 0.963,
Fri 0.958, Sat 0.989, Sun 1.038. Over a 7-day window they cancel exactly; over the 9-day `+1`
window they are worth **+0.2 %**. Kept for completeness, not because they matter.

**Publication calendar.** 2026-11-02 has no sitrep; 2026-10-07 and 2026-10-08 carry no
confirmed counts; 2026-10-03, 2026-07-16 and 2026-07-29 are absent. A missing Sunday would move
a whole window's reported increment. This is what `SD_REPORT = 0.078` (one shock per window,
independent across windows) is for.

**Backlogs.** One comparable event in 27 weeks: 2026-07-22, +369 cases and +236 deaths in a
single day. That empirical rate, 0.037/week, is `P_BACKLOG = 0.04`.

---

## 4. The level at the anchor (`L0`)

`L0` = exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with the **fitted** weekly slope, half-life `LEVEL_HALFLIFE_WK = 1.6`
weeks (38 % of the weight on the most recent week, 86 % on the most recent four). Shorter is too
exposed to the two-day tail dip; longer carries the higher mid-October level into a plateau that
has since stepped down.

```
cases   weeks used 446 438 464 538 461 501   slope -2.523 %/wk
        L0_CASES  = 443.88 per week = 63.41 per day   (trailing week 446 = 63.71/day)
deaths  weeks used 243 230 244 255 267 221   slope -0.049 %/wk
        L0_DEATHS = 241.69 per week = 34.53 per day   (trailing week 243 = 34.71/day)
        psi0 = 241.69 / 443.88 = 0.5445
```

For comparison the pooled death/case ratio is 0.5319 over the last 3 weeks, 0.5126 over 6 and
0.5008 over 12. `psi0` is **not** an independent assumption: it is the ratio of two levels
estimated the same way. Self-check: `L0` is within 10 % of the trailing week for both metrics.

---

## 5. Growth reads for cases (`G_CASES`)

Five reads, weights summing to 1. The blend is the weighted sum (persistence contributes 0).

| read | value %/week | weight | what it is |
|---|---|---|---|
| `G_BASE` persistence | +0.000 | **0.42** | §5.1 |
| `G_GLM` Poisson GLM, 42 d of daily counts, damped DOW | **−2.517** | 0.20 | §5.2 |
| `G_WK` log-linear on the 6 trailing weekly totals | **−2.523** | 0.16 | §5.3 |
| `G_WHO` WHO three-week aggregate | **−2.312** | 0.16 | §5.4 |
| `G_LAB` testing denominator, **capped** | **−8.000** | 0.06 | §5.5 |

```
G_CASES = 0.42(0) + 0.20(−0.02517) + 0.16(−0.02523) + 0.16(−0.02312) + 0.06(−0.08000)
        = 0 − 0.005034 − 0.004037 − 0.003699 − 0.004800
        = −0.017570  =  −1.757 % / week
```

This is **gmul 0.70** of the fitted six-week slope (−1.757 / −2.523).

### 5.1 Why persistence carries the largest single weight

Three independent pieces of evidence:

* **My own backtest, printed by the script.** 51 origins between 2026-09-01 and 30 days before
  the anchor, with exactly the window structure of the four horizons (9 d, then three 7 d):

  ```
  cases  gmul=0.0  +1 bias −0.057  +2 −0.087  +3 −0.090  +4 −0.068   (rmse .146 .177 .166 .117)
  cases  gmul=0.5  +1 bias −0.027  +2 −0.049  +3 −0.047  +4 −0.020   (rmse .144 .181 .168 .120)
  cases  gmul=1.0  +1 bias +0.013  +2 +0.015  +3 +0.035  +4 +0.076   (rmse .154 .212 .210 .191)
  ```
  Pure persistence over-predicts by 6–9 log points; the full six-week slope under-predicts by up
  to 8 (cases) and 16 (deaths). The low-bias region is between, and **gmul 0.70 interpolates to
  a bias of roughly −1 to +2 points**. On rmse, persistence is best at +3/+4 and gmul 0.5 is
  best at +1.
* **The external rolling-origin evaluation** of this same outbreak put optimal ensemble weight
  0.8–0.9 on a recent-increment baseline for confirmed cases.
* **WHO's own published read for 2026-11-20** is "no downward trend over the last six weeks" in
  the daily confirmed-case count.

### 5.2–5.3 The two estimators of the six-week trend

`G_GLM` (−2.517 %/wk, quasi-Poisson dispersion 3.16 on 42 days of daily counts with weekday
terms) and `G_WK` (−2.523 %/wk on six weekly totals) are **two estimators of the same thing**
and land within 0.006 points of each other. Their combined 0.36 is really one read; they are
kept separate only so the sensitivity table can show that neither drives the answer (dropping
both and giving the weight to persistence moves the +4 cumulative case median by **+30, i.e.
+0.22 %**).

### 5.4 WHO's three-week aggregate, reproduced from the series

From `data/context-summaries/context_summary.json`, `risk_assessment`, DRC, report date
2026-11-20: *"the three-week totals fell only marginally, by 6.7 % for cases and 4.6 % for
deaths, between weeks 41–43 and weeks 44–46."*

The script reproduces both from the reference series:

```
cases  wk41-43 = 1457 -> wk44-46 = 1372 :  -5.8 %   (WHO: -6.7 %)
deaths wk41-43 =  739 -> wk44-46 =  706 :  -4.5 %   (WHO: -4.6 %)
G_WHO (cases)  = ln(1 - 0.067) / 3 = -0.02312 / week
G_WHO (deaths) = ln(1 - 0.046) / 3 = -0.01570 / week
```

Because the series reproduces WHO's figures almost exactly, this is a **near-duplicate** of the
series read, not independent information — hence a middling weight (0.16), not a large one. The
death version matching to 0.1 points is the single strongest sign that the repository's series
and WHO's are the same counting frame.

### 5.5 The testing denominator (`G_LAB`), and why it is capped

National daily samples analysed and positives, as quoted in the repository's own JSON summaries
(only the **counts** are used):

| date | positives | samples | positivity | series daily cases |
|---|---|---|---|---|
| 2026-11-06 | 76 | 456 | 16.67 % | 75.0 |
| 2026-11-10 | 72 | 603 | 11.94 % | 72 |
| 2026-11-11 | 83 | 647 | 12.83 % | 83 |
| 2026-11-12 | 57 | 602 | 9.47 % | 57 |
| 2026-11-13 | 62 | 485 | 12.78 % | 62 |
| 2026-11-14 | 60 | 634 | 9.46 % | 60 |
| 2026-11-15 | 56 | 435 | 12.87 % | 56 |
| 2026-11-16 | 72 | 488 | 14.75 % | 72 |
| 2026-11-19 | 43 | 753 | 5.71 % | 43 |
| 2026-11-20 | 39 | 625 | 6.24 % | 39 |

The positives equal the series' own daily confirmed-case increments on **every** date (the
2026-11-06 row is 76 against the series' 75). That is the check that the
denominators belong to the same counting frame, and it is a self-check in the script.

```
positivity 2026-11-10..16 = 462/3894 = 11.86 %
positivity 2026-11-19..20 =  82/1378 =  5.95 %
block centres 6.5 days apart = 0.93 weeks
raw read = ln(0.0595 / 0.1186) / 0.93 = -74.3 % / week      <-- not usable
CAPPED at LAB_CAP = 8 %/week  ->  G_LAB = -8.0 % / week,  weight 0.06
```

**Why cap rather than use it.** The denominator mixes new suspect samples with control
re-samples of recovering patients and swabs taken from the dead; on 2026-11-19 North Kivu alone
contributed 130 follow-up controls at 0 % positivity out of a national 753. The national
isolation census roughly doubled over the same fortnight (1 010 on 2026-11-07 → 2 036 on
2026-11-20), which inflates precisely that low-yield part of the denominator. Two days cannot
carry a trend. The cap is 8 %/week, the largest *sustained* multi-week change this series has
made. **Direction kept, magnitude disciplined.**

What the read *does* establish, and is used for, is the negative: **the two low days at the end
of the series are not a testing artefact.** Samples/day rose 556 → 689 (+24 %) while positivity
fell. With the read uncapped the +4 cumulative case median would be 124 lower (−0.91 %); dropped
entirely it would be 16 higher (+0.12 %).

### 5.6 Trend damping (`PHI = 0.85`)

Instantaneous growth at *w* weeks ahead = `G_CASES × 0.85^w`: −1.49 %/wk at week 1, −1.27 % at
2, −1.08 % at 3, **−0.92 % at 4**. Funk et al. find epidemic-forecast calibration good at 1–2
weeks and deteriorating fast beyond; CDC's 2 November assessment says none of its indicators
suggests rapid control within three months. Damping stops a modest six-week slope being
extrapolated for a further month. Removing it entirely moves the +4 cumulative case median by
−14 (−0.10 %); hardening it to 0.70 moves it +12 (+0.09 %).

### 5.7 What is *not* in the blend

A **provincial bottom-up** read is deliberately absent. The 2026-11-17 run scored its own
bottom-up read, found it had missed, and cut its weight from 0.15 to 0.08; the provincial splits
are also the part of the picture most affected by the reporting gaps documented in §12 (Haut-Uélé
transmitted no alert data at all on 17, 19 and 20 November; Ituri's community-engagement pillar
reported from 10 of 28 health zones). It is not re-introduced.

---

## 6. Deaths

### 6.1 The lag structure is read off the data

Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks at **lag 0
(r = 0.906)** and decays monotonically (r = 0.878 at 1 day, 0.797 at 3, 0.548 at 7). That is
what the series should look like when roughly three in five deaths occur in the community and
are confirmed post mortem, so one event enters the case series and the death series on the same
day. The kernel is front-loaded with a short tail for deaths of patients already admitted:

```
LAG = [0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01]   (lags 0..6 days, mean lag 1.25 days)
```

With case intensity this flat the kernel is near-inert: replacing it with a flat 1/7 kernel
moves the +4 cumulative death median by **+3 (+0.05 %)**. Its exact shape is therefore not a
material judgement call.

### 6.2 Death growth and the drift in ψ

Same three structural reads, no testing read (that is a case-side signal), so `W_LAB`'s weight
is folded into persistence: 0.42 + 0.06 = **0.48**.

```
G_DEATHS = 0.48(0) + 0.20(-0.00141) + 0.16(-0.00049) + 0.16(-0.01570)
         = -0.000282 - 0.000078 - 0.002512
         = -0.002872  =  -0.287 % / week
```

The model does **not** forecast deaths independently. It forecasts ψ(t), deaths per
lag-weighted case, pinned so that implied death growth equals this blend:

```
G_PSI = G_DEATHS - G_CASES = -0.00287 - (-0.01757) = +0.01470 = +1.470 % / week
psi(t) = 0.5445 * exp( integral of G_PSI * PHI^u du, 0..t/7 weeks )
```

**This is the key consistency check of the run.** The drift in ψ falls out of two separately
estimated blends — and the *measured* drift in the weekly death/case ratio over the last eight
weeks is **+1.367 %/week**. The script asserts the two agree within 1.5 points/week; they agree
within 0.10. Independently, the mechanism is visible in the provincial split: INSP for
2026-11-20 has North Kivu — lethality **55.9 %**, above the national average — taking 38.5 % of
new confirmations against Ituri's 59.0 %, so a rising North Kivu share pushes ψ up.

Forcing ψ drift to zero would lower the +4 cumulative death median by **26 (−0.39 %)**. That is
the largest single sensitivity in the whole table, and it is the one that is externally
corroborated.

### 6.3 The pre-anchor input to the kernel — a judgement call worth stating

The kernel reaches back up to six days before the anchor. For those already-reported days the
model uses its own **smoothed anchor-level intensity**, not the raw reported counts. Reason:
the last two reported days are 43 and 39 confirmations against a 63.4/day level, but the deaths
reported on the same two days are **37 and 23 — a ratio of 0.73 against a 0.54 baseline**. The
low case days did *not* transmit into low death days. Feeding the raw tail into the kernel would
impose a drop on `+1` deaths that the death series itself contradicts. Using the raw days
instead would lower the +4 cumulative death median by **7 (−0.11 %)** and the `+1` death median
by about 2 %.

---

## 7. Which intervention effects the evidence supports inside the window

**Pharmaceutical — no distinct effect applied, and this is a judgement, not an omission.** CDC's
2026-11-02 scenario assessment states that no vaccine or therapeutic with demonstrated
effectiveness against Bundibugyo virus is approved, that Ervebo's effect against this strain is
unclear, and that candidates are in early trials. The repository's pharma summaries to
2026-11-21 describe a campaign aimed overwhelmingly at frontline providers and contacts, at a
scale that cannot move a national confirmation count inside four weeks: Tshopo 14 968 vaccinated
(100.1 % of its provincial target), Haut-Uélé 3 522 of 4 428 registered (79.5 %), North Kivu
4 828 with 671 of 5 500 doses left and 10 000 more needed, Ituri 4 169 at Bunia and 549 at
Mongbwalu, Bas-Uélé stalled near 2 000 of 13 202 (15 %). A pre-stock-out alert was raised in
Ituri on 2026-11-17 and North Kivu's dose shortage is named by WHO as a constraint on the
response. Whatever effect exists is already inside the realised six-week trend that `G_GLM` and
`G_WK` measure; nothing supports adding a separate step down inside the window.

**Non-pharmaceutical — likewise folded into the measured trend, because the operational
indicators are flat-to-deteriorating, not improving.** National contact follow-up 82.6 %
(17 Nov), 79.2 % (18 Nov), 85.3 % (19 Nov), 81.2 % (20 Nov) against a 95 % threshold, with North
Kivu — the largest workload — consistently the worst covered (70.7 %–80.1 %); safe-burial
realisation 64–68 % in Ituri with alerts postponed for team shortfalls; ring opening and
decontamination blocked by insecurity on the Mabalako–Aloya axis and west of Kalunguta; the
Butuhe point of control closed since the 26 September security incident; recurring provider
strikes over unpaid salaries in Bas-Uélé, Ituri, Haut-Uélé and Tshopo (one on 2026-11-20
prevented a swab at the Pk25 Koteli control point; a strike movement at Tchomia continued to
hamper IPC work in Ituri). WHO's own read for 2026-11-20: the response is still not reaching the
performance required to interrupt transmission — only half of investigated suspects isolated
within 24 h, more than 1 000 contacts lost to follow-up, three in five deaths still in the
community. These enter the forecast as **width**, on both sides.

**Turning point — none imposed.** Transmission remained active in 48 of the 68 affected health
zones (70.6 %); incidence was rising in 22 of the 54 zones comparable between the two most recent
three-week periods and falling in 28; Mangala and Mambasa (Ituri), Mutwanga and Oicha (North
Kivu) are intensifying while Mandima, Bunia and Rwampara fall; Haut-Uélé reported a new health
zone. That is a slow, uneven drift, not a turn.

---

## 8. Central path — the arithmetic

Daily case intensity, days 1…30 from the anchor:

```
lambda_c(t) = (L0_CASES / 7) * exp( G_CASES * (PHI^(t/7) - 1) / ln(PHI) ) * DOW(weekday)
            = 63.4114 * exp( -0.017570 * (0.85^(t/7) - 1) / (-0.162519) ) * DOW
```

Worked out day by day over the 9-day `+1` window:

| t | date | wd | cumulative log growth | growth factor | DOW | λ_c(t) |
|---|---|---|---|---|---|---|
| 1 | 2026-11-21 | Sat | −0.00248 | 0.99752 | 0.989 | 62.56 |
| 2 | 2026-11-22 | Sun | −0.00491 | 0.99511 | 1.038 | 65.50 |
| 3 | 2026-11-23 | Mon | −0.00727 | 0.99275 | 1.013 | 63.77 |
| 4 | 2026-11-24 | Tue | −0.00959 | 0.99046 | 1.012 | 63.56 |
| 5 | 2026-11-25 | Wed | −0.01185 | 0.98822 | 1.027 | 64.36 |
| 6 | 2026-11-26 | Thu | −0.01406 | 0.98604 | 0.963 | 60.21 |
| 7 | 2026-11-27 | Fri | −0.01622 | 0.98391 | 0.958 | 59.77 |
| 8 | 2026-11-28 | Sat | −0.01833 | 0.98184 | 0.989 | 61.58 |
| 9 | 2026-11-29 | Sun | −0.02039 | 0.97982 | 1.038 | 64.49 |
|   |            |     |          |            | **sum** | **565.8** |

and for the three full weeks: days 10–16 **431.6**, days 17–23 **426.4**, days 24–30 **422.1**.

Deaths on the central path: 310.7, 241.2, 240.6, 240.1 — flat, because ψ rising at +1.47 %/week
almost exactly offsets cases falling at −1.76 %/week damped.

### 8.1 Why the published medians differ slightly from the central path

| window | central | published median | difference |
|---|---|---|---|
| +1 cases | 565.8 | 568 | +0.4 % |
| +2 cases | 431.6 | 433 | +0.3 % |
| +3 cases | 426.4 | 428 | +0.4 % |
| +4 cases | 422.1 | 424 | +0.5 % |
| +1 deaths | 310.7 | 313 | +0.7 % |
| +2…+4 deaths | 241.2 / 240.6 / 240.1 | 243 / 243 / 243 | +0.8 / +1.0 / +1.2 % |

Two causes, both structural rather than assumptions:

1. **Jensen on the persistent offset.** Each path carries a rate offset `ε₀·(t/7)` with
   `ε₀ ~ N(0, 0.032²)`. Summing `exp(ε₀·t/7)` over the days of a window is convex in *t*, so the
   window total of every path — positive and negative `ε₀` alike — sits slightly above the
   midpoint approximation.
2. **The backlog branch** adds `130·exp(N(0, 0.65²))` cases (and 0.55 of that in deaths) to a
   window with probability 0.04 per week. A rare, large, strictly positive addition pushes the
   50th percentile up by a few tenths of a percent, more for deaths because they also carry the
   `P_HARM` branch.

Neither moves the *story*: the median path is 63.1 → 61.9 → 61.1 → 60.6 cases/day against an
anchor week of 63.71/day, and 34.8 → 34.7 → 34.7 → 34.7 deaths/day against 34.71/day.

---

## 9. The forecast

### 9.1 Median trajectory

| horizon | date | new cases | cum cases | new deaths | cum deaths |
|---|---|---|---|---|---|
| anchor | 2026-11-20 | — | **11 762** | — | **5 775** |
| +1 (9 d) | 2026-11-29 | **568** | **12 330** | **313** | **6 088** |
| +2 | 2026-12-06 | **433** | **12 770** | **243** | **6 336** |
| +3 | 2026-12-13 | **428** | **13 206** | **243** | **6 585** |
| +4 | 2026-12-20 | **424** | **13 639** | **243** | **6 836** |

Implied CFR at +4 (median over median): **50.12 %**, against 49.10 % at the anchor — the direct
consequence of the ψ drift in §6.2, and a smaller rise than the harmonised track would imply.

### 9.2 90 % intervals, in rates

| horizon | new cases 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (9 d) | 447 – 734 | 49.7 / 63.1 / 81.6 | 1.64 | −19.6 … +24.1 |
| +2 | 327 – 584 | 46.7 / 61.9 / 83.4 | 1.79 | −12.7 … +12.5 |
| +3 | 304 – 613 | 43.4 / 61.1 / 87.6 | 2.02 | −11.0 … +10.2 |
| +4 | 281 – 649 | 40.1 / 60.6 / 92.7 | 2.31 | −10.2 … +9.1 |

| horizon | new deaths 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (9 d) | 247 – 414 | 27.4 / 34.8 / 46.0 | 1.68 | −18.6 … +27.9 |
| +2 | 181 – 340 | 25.9 / 34.7 / 48.6 | 1.88 | −12.1 … +15.8 |
| +3 | 171 – 360 | 24.4 / 34.7 / 51.4 | 2.11 | −10.1 … +12.7 |
| +4 | 160 – 384 | 22.9 / 34.7 / 54.9 | 2.40 | −9.3 … +11.3 |

Cumulative 90 % bands are far tighter in relative terms because 11 762 / 5 775 is already known:
cases at +4 **13 257 – 14 142** around 13 639 (−2.8 % / +3.7 %), deaths **6 611 – 7 179** around
6 836 (−3.3 % / +5.0 %).

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-11-17 run against what has since been reported

That run was anchored at **2026-11-14 (11 376 / 5 568)** and its `+1` horizon was 2026-11-22,
two days past the end of the current series. Six of its eight days *are* observable
(2026-11-15 … 11-20), so the script scores the observed six-day increment against **6/8 of each
published quantile**:

| metric | observed, 6 days | prior run's pro-rata median | percentile of the observation |
|---|---|---|---|
| cases | **386** | 399 | **~40** |
| deaths | **207** | 206 | **~55** |

**Read: the 2026-11-17 run was well centred on deaths and a little high on cases.** The
day-of-week composition of those six days is almost exactly neutral (mean damped factor 1.003
against 1.023 for the two unobserved days), so the pro-rating is sound.

### 10.2 Every fully scorable run

44 `new` rows issued on the current 19-quantile schema are now fully observable.

| run | n | mean percentile of the observation |
|---|---|---|
| 2026-09-29 | 8 | 83.8 |
| 2026-10-06 | 8 | 64.4 |
| 2026-10-13 | 8 | 68.8 |
| 2026-10-20 | 8 | 51.9 |
| 2026-10-27 | 6 | 24.2 |
| 2026-11-03 | 4 | 17.5 |
| 2026-11-10 | 2 | 45.0 |

The method family was systematically **too low** through late September and October, crossed
centre on 10-20, overshot on 10-27 and 11-03 as the curve rolled over, and has been centred
since. That arc is the signature of a trend-following central path crossing a plateau. **The
centre is now in the right place and this run does not re-cut it.**

### 10.3 The width — this run's substantive change

| horizon | n | cov 50 % | cov 80 % | cov 90 % | published sd(log) | realised sd | bias | rmse |
|---|---|---|---|---|---|---|---|---|
| +1 | 14 | 71 % | 93 % | **100 %** | 0.211 | 0.130 | +0.038 | 0.136 |
| +2 | 12 | 42 % | 100 % | **100 %** | 0.292 | 0.190 | +0.037 | 0.194 |
| +3 | 10 | 50 % | 100 % | **100 %** | 0.381 | 0.209 | +0.087 | 0.226 |
| +4 | 8 | 75 % | 88 % | **100 %** | 0.485 | 0.242 | +0.176 | 0.299 |

Pooled over all 44 rows the 10 % band covers 13.6 %, the 20 % band 27.3 %, the 30 % band 45.5 %
— close to nominal — while the 70 %, 80 % and 90 % bands cover 90.9 %, 95.5 % and 100.0 %. **The
distributions have been right in the middle and far too heavy in the shoulders.** A blanket
narrowing factor (what the 2026-11-17 run did, `CAL = 0.9177`) is the wrong instrument: it would
squeeze a centre that is already correct.

So this run sets the **targets** from the realised-error profile by metric and horizon, with a
small cushion, and tunes the structural terms to hit them:

| metric | hz | realised sd / rmse of prior runs | target | achieved |
|---|---|---|---|---|
| cases | +1 | 0.118 / 0.125 | 0.140 | **0.151** |
| cases | +2 | 0.170 / 0.172 | 0.180 | **0.176** |
| cases | +3 | 0.211 / 0.221 | 0.215 | **0.213** |
| cases | +4 | 0.222 / 0.259 | 0.245 | **0.254** |
| deaths | +1 | 0.142 / 0.146 | 0.152 | **0.157** |
| deaths | +2 | 0.208 / 0.213 | 0.198 | **0.192** |
| deaths | +3 | 0.205 / 0.231 | 0.232 | **0.226** |
| deaths | +4 | 0.253 / 0.335 | 0.268 | **0.266** |

The targets track the realised profile, mostly sitting between the realised sd (which assumes
the historical bias away) and the realised rmse (which assumes it repeats in the same form), and
are smoothed across horizons so the fan grows monotonically. The deaths `+2` cell is the one
place the target sits slightly *below* both measured values: the measured deaths sd by horizon
runs 0.142, 0.208, 0.205, 0.253, i.e. `+2` and `+3` are indistinguishable on six and five rows
respectively, and a fan that does not widen from +2 to +3 is not credible. Deaths are targeted
~8 % wider than cases at every horizon because ψ carries its own two shock terms and the death rows carry the
harmonisation branch. `+1` is targeted above its realised value because this run's `+1` window
is **9 days, not 8**, and because the last two reported days are anomalous. The script asserts
achieved-vs-target within 0.022 at all eight cells.

### 10.4 What changed as a result

1. **Central path: −0.53 %/wk → −1.76 %/wk for cases**, because the new week landed below the
   previous central path and because `G_LAB` turned sharply negative. Cumulative case medians at
   the three shared horizons move **−0.37 %, −0.58 %, −0.77 %**.
2. **Deaths barely move at all: +0.00 %, +0.05 %, +0.05 %.** The faster case decline is offset
   almost exactly by a ψ drift that is now explicit and externally corroborated.
3. **`G_REGIME` 0.095 → 0.058**, the single largest contributor to the heavy shoulders.
4. **`P_HARM` 0.08 → 0.06** on a fourth clean week (493 unallocated Ituri deaths unchanged on
   2026-10-16, 11-12 and 11-20).
5. **`P_BACKLOG` 0.09 → 0.04/week**, set to the empirical rate (one event in 27 weeks), with the
   size raised (`BACKLOG_MED` 105 → 130, log-sd 0.55 → 0.65) so the branch's 95th percentile,
   378 cases, sits *at* the one precedent (+369 on 2026-07-22) rather than below it.
6. **The blanket `CAL` factor is removed**, replaced by the per-metric, per-horizon target
   calibration above.
7. **A new read, `G_LAB`**, parsed from the repository's own summaries, capped and given 6 %
   weight; the provincial bottom-up read stays out (§5.7).
8. **The pre-anchor input to the death-lag kernel is now the smoothed level, not the raw tail**
   (§6.3), because the two low case days did not transmit into deaths.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **200 000 Monte-Carlo paths**, each drawing a full daily
intensity over days 1–30, summing it over the four windows, converting to deaths through the
same day-by-day lag kernel and accumulating. `cumulative = anchor + Σ new` holds on **every
path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards.

**Dependence structure**

* a **persistent per-path rate offset** (`SD_OFFSET = 0.032`) entering the log-rate as
  `ε₀ · t/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW = 0.062`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from day 8, entering as
  `g_regime · (t − 7)/7` — a common factor across +2…+4 only, and the dominant source of fanning
  at +3 and +4;
* a **per-window publication shock** (`SD_REPORT = 0.078`) and **gamma-Poisson reporting noise**
  (`NB = 105`, ≈10 % weekly CV) — independent across windows;
* **ψ shocks**: one persistent per path (`PSI_SPREAD = 0.032`) plus a fresh step per window
  (`PSI_WALK = 0.030`), so deaths inherit all of the case-path dependence and add their own;
* the **backlog** event, drawn independently per window so it can recur, and the
  **harmonisation** event, drawn once per path and landing in exactly one window — the latter
  creates mild negative dependence between the `new deaths` rows and positive, absorbing
  dependence between the `cumulative deaths` rows.

**Where the magnitudes come from**

| term | value | scaled against |
|---|---|---|
| `SD_OFFSET` 0.032, `SD_RW` 0.062 | — | weekly case totals change by sd(log) = 0.116 week on week over the last eight changes (deaths 0.123); gamma-Poisson noise accounts for ≈0.10, leaving 0.06–0.09 of genuine rate innovation to split between the two |
| `SD_REPORT` 0.078 | one per window | the publication calendar in §3.1 |
| `P_CONTROL` / `P_EXPANSION` / `G_REGIME` | 0.27 / 0.27 / 0.058 | ±5.8 %/week sustained over three weeks is a swing this series has made; symmetric because the evidence pulls both ways (§11.1) |
| `NB_CASES` / `NB_DEATHS` | 105 / 105 | daily quasi-Poisson dispersion 3.16 (cases) and 1.62 (deaths) across the GLM windows |
| `PSI_SPREAD` / `PSI_WALK` | 0.032 / 0.030 | sd(ψ) across the twelve weekly ratios is 0.0366 on a level of 0.504, a log CV of 0.073, most of which is ordinary counting noise in a ~240-death week (6.5 %) |
| `P_BACKLOG`, `BACKLOG_MED`, `BACKLOG_LSD`, `BACKLOG_DFRAC` | 0.04/wk, 130, 0.65, 0.55 | one event in 27 weeks; 95th percentile of the branch = the 2026-07-22 precedent |
| `P_HARM`, `HARM_MED`, `HARM_LSD` | 0.06 over 30 d, 300, 0.50 | §1.3 |

### 11.1 Why the regime mixture is symmetric

**Down:** WHO's three-week totals fell; Ituri's Mandima, Bunia and Rwampara are falling;
positivity halved on the last two reported days on higher throughput; 22 of 67 health zones
recorded no case over 12 October – 1 November; Sud-Ubangi has completed 48 days without a case.
**Up:** CDC's 2026-11-02 assessment judges Scenario C (large, sustained, rising) most likely,
with *no* indicator matching rapid control; WHO says the response is still not reaching the
performance needed to interrupt transmission; contact follow-up is 79–85 % against a 95 %
threshold; Beni, Mutwanga, Oicha and Haut-Uélé are intensifying; a 68th health zone (Watsa) was
affected on 11 November and Mahagi notified a case after 91 days of silence; strikes and
insecurity constrain the response; North Kivu has a vaccine dose shortage. Neither side is strong
enough to tilt the median, so `P_CONTROL = P_EXPANSION = 0.27` and the mixture **widens without
moving the median**.

### 11.2 How the width changes across horizons, and why

* **+1 is the tightest** (ratio 1.64 for cases) because only about 1.3 weeks of rate error has
  accumulated, the regime mixture has not activated, and three of the nine days have already
  elapsed. It is nonetheless *wider than a 7-day window would be*: count noise scales with the
  window and two extra days of growth uncertainty are carried. In rates, `lo90` = 49.7 cases/day
  is −22 % on the anchor week and `hi90` = 81.6 is +28 %.
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen sharply and asymmetrically**, because the persistent offset and the regime
  shift both compound linearly in the exponent. At +4 the 5th and 95th percentiles of new cases
  correspond to **−10.2 %/week and +9.1 %/week sustained for four weeks** against the anchor
  week's 446 — both inside, but not far inside, what this series has done. The right tail is
  fatter: lognormal geometry plus the backlog term, not an extra assumption.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 2.40 against 2.31)
  because ψ carries its own two shock terms *and* the death rows carry the harmonisation branch.
  At +1, `hi90` = 414 is where the harmonisation branch begins; everything at `hi80` = 383 and
  below is the ordinary branch. A reader confident the harmonisation will never be reinstated
  should re-run with `P_HARM=0`.
* **Cumulative bands are much tighter in relative terms** (cases at +4: −2.8 % / +3.7 %) because
  11 762 of the total is already known. Cumulative quantiles are *not* sums of the `new`
  quantiles: they are marginal quantiles of the accumulated paths. Only at `+1` does the
  identity hold at every quantile, and the script imposes it exactly.

---

## 12. Sensitivity of the published medians to every judgement call

Effect on the **+4 cumulative median** (baseline central 30-day totals: 1 846 cases,
1 033 deaths). Re-run the script with the stated override to reproduce each line.

| change | +4 cum cases | +4 cum deaths |
|---|---|---|
| `W_BASE` → 0.00 (reads carry everything) | −41 (−0.30 %) | −3 (−0.05 %) |
| `W_BASE` → 0.85 (near pure persistence) | +43 (+0.31 %) | +2 (+0.03 %) |
| drop `G_LAB`, weight to persistence | +16 (+0.12 %) | −1 (−0.01 %) |
| `G_LAB` uncapped (−74.3 %/wk) | −124 (−0.91 %) | +5 (+0.08 %) |
| drop `G_WHO`, weight to persistence | +12 (+0.09 %) | +4 (+0.06 %) |
| drop `G_GLM` **and** `G_WK`, weight to persistence | +30 (+0.22 %) | −1 (−0.01 %) |
| `PHI` 0.85 → 1.00 (no damping) | −14 (−0.10 %) | −0 (−0.01 %) |
| `PHI` 0.85 → 0.70 (harder damping) | +12 (+0.09 %) | +0 (+0.01 %) |
| `LEVEL_HALFLIFE` 1.6 → 1.0 week | −4 (−0.03 %) | −3 (−0.05 %) |
| `LEVEL_HALFLIFE` 1.6 → 3.0 weeks | +3 (+0.03 %) | +3 (+0.05 %) |
| `L0` = trailing week only | +9 (+0.06 %) | +5 (+0.08 %) |
| **ψ drift forced to zero** | +0 (+0.00 %) | **−26 (−0.39 %)** |
| `LAG` → flat 1/7 over lags 0–6 | — | +3 (+0.05 %) |
| pre-anchor kernel input → raw reported days | — | −7 (−0.11 %) |

**The central path is robust.** No single judgement call moves the +4 cumulative case median by
as much as 1 %, and the largest mover — the uncapped testing read — is the one deliberately
disciplined. The largest death-side mover is the ψ drift, which is the one corroborated
independently (§6.2).

Width parameters are listed separately in the script's section H: `G_REGIME` 0.058 → 0 removes
the regime mixture; `G_REGIME` 0.058 → 0.095 restores the 2026-11-17 value; `P_HARM` → 0 removes
the harmonisation branch; `P_BACKLOG` → 0 removes the backlog branch; `SD_OFFSET`, `SD_RW` and
`SD_REPORT` scale the whole fan and are pinned by the achieved-vs-target table in §10.3.

---

## 13. Where the data were too thin for a defensible forecast

* **The two days at the end of the series (43 and 39 cases).** They could be the first two days
  of a genuine step down, or ordinary noise — the series' own daily sd is large (quasi-Poisson
  dispersion 3.16). The positivity evidence says they are not a testing artefact; the historical
  tail-dip test says they will not be caught up; neither says they will persist. They are
  therefore allowed to pull the *level* down via the trailing week but not to set the *trend*.
  This is the single largest irreducible uncertainty in the `+1` row.
* **The testing denominator.** Two days against a seven-day prior block, with a denominator that
  mixes new suspects, control re-samples and post-mortem swabs in unknown and changing
  proportions, while the isolation census doubled. A clean positivity series would be the most
  valuable single addition to this forecast; it does not exist in the repository.
* **The provincial split.** Haut-Uélé transmitted no alert data at all on 17, 19 and 20 November
  and only 3 of its 13 laboratories were functional on 17 November; South Kivu has been absent
  from the alert and contact tables for weeks; Ituri's community-engagement pillar reported from
  10 of 28 health zones. A bottom-up provincial forecast is not defensible on this reporting and
  is not attempted (§5.7).
* **The harmonisation.** Whether and when the reference series adopts the +314-death Ituri track
  is a reporting decision, not an epidemiological quantity. It is represented as a 6 % branch,
  which is a guess disciplined by four clean weeks — not a measurement.
* **December publication.** All four horizons fall before Christmas, so no holiday reporting
  break is expected inside the window; but the response is running on unpaid salaries in several
  provinces and a strike that stops a provincial sitrep would move a whole window's increment.
  That is inside `SD_REPORT`, which is a plausible magnitude, not an estimated one.
* **Anything beyond 30 days.** The external rolling-origin evaluation of this outbreak stopped
  at 21 days and judged 28-day forecasts untestable. The `+4` row is published because the
  contract asks for it, with the widest band of the four.

---

## 14. Self-check

* Ordering holds on all 16 rows (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`) and every value is a
  non-negative integer — asserted in the script and re-verified by an independent script against
  the written file.
* `new` covers **9 days** at `+1` (2026-11-21 … 2026-11-29, the bridging interval from the
  anchor) and **7 days** at `+2`, `+3`, `+4`.
* Cumulative quantiles are ≥ anchor (11 762 / 5 775) and non-decreasing across horizons at every
  quantile; `+1` cumulative = anchor + `+1` new at **every** quantile, imposed exactly.
* 16 rows; header byte-identical to `forecasts/numbers/2026-11-17_full.csv`; `country` = `DRC`;
  `days_from_anchor` ∈ {9, 16, 23, 30} and consistent with the dates; horizons are the first four
  Sundays strictly after 2026-11-24.
* Every CSV value is produced by `reasoning/code/2026-11-24_numbers_model.py`; the central path
  is reproduced by hand in §8 and the blends in §5 and §6.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or to the
  repository's own JSON summaries; every web input is cited in §1.2 with its URL and the date it
  was checked.
* 61 self-checks run inside the script, 0 failed.

**This forecasts reported counts only** — not curve-shape change, not spillover, not
under-ascertainment.
