# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-12-01 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands on 2026-12-01; nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-12-01_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-11-24_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-12-01_numbers_model.py`
(identical copy at `forecasts/numbers/2026-12-01_numbers_model.py`)

```
python3 reasoning/code/2026-12-01_numbers_model.py                 # the published run
python3 reasoning/code/2026-12-01_numbers_model.py --no-write      # same, writes nothing
python3 reasoning/code/2026-12-01_numbers_model.py W_LAB=0.06      # any parameter overridden
python3 reasoning/code/2026-12-01_numbers_model.py --npath=40000   # fast, non-published
```

Deterministic (seed 20261201, 200 000 Monte-Carlo paths), pure standard library, no network,
runs in about 15 s. Two consecutive runs write a byte-identical CSV
(md5 `a60e730f992314cd0bd5605d0ad3f574`). The script prints its whole derivation, backtests its
own point rule over 62 rolling origins, scores every prior run in `forecasts/numbers/`, runs
**118 self-checks** and exits non-zero if any fails.
**Every value in the CSV is produced by that script; no forecast number is typed in by hand.**
Every judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`) and the increments between horizons, as they
will appear in that series. Probable and suspected cases are not part of the target; they enter
only through interval width. This forecasts **reported counts only** — not true epidemic size,
not the timing of a curve-shape change, not spillover to other countries, and not
under-ascertainment. Those are sibling deliverables.

---

## Headline

**The plateau held, and the week that the 2026-11-24 run expected to be the softest of the
autumn was instead the strongest of the last five.** Sunday-aligned weekly confirmations now
run **480 → 454 → 442 → 458 → 472 → 508** (k = 0 … 5 back from the anchor) and weekly confirmed
deaths **250 → 239 → 239 → 228 → 239 → 285**. Thirteen weeks of weekly case totals have stayed
inside 383–586, and nine of the last ten inside 442–508.

Three things changed this week, all of them consequences of what the new data did to last
week's reasoning:

* **The two "low days" that drove last week's testing read were noise.** 2026-11-19 and
  2026-11-20 reported 43 and 39 confirmations at 5.7 % and 6.2 % positivity. The 2026-11-24 run
  read that as a possible yield signal, capped it at −8 %/week and gave it 6 % weight. Daily
  positivity since has been 12.4 %, 13.5 %, 10.9 %, 12.1 %, 11.7 %, 11.4 % — straight back onto
  the mid-November level — and the week that followed was 480 confirmations. **`W_LAB` is 0.00
  this run** (§5.5), and the reason is stronger than "it missed": computing the same read with
  14-day blocks instead of ~7-day blocks **reverses its sign**, −5.0 %/week against +4.7 %/week.
  A read whose sign depends on block length is not information.
* **The growth evidence is now genuinely ambiguous, so the central path is close to flat.**
  The fitted weekly log-slope is **+1.68 %/wk over 4 weeks, +0.25 % over 5, −1.25 % over 6,
  −0.64 % over 8, +0.64 % over 10, −0.54 % over 12**; the 42-day Poisson GLM gives −1.58 %/wk,
  the 28-day +0.22 %. `W_BASE` (persistence) rises from 0.42 to **0.66** and
  **`G_CASES` = −0.497 %/week**, damped to −0.26 %/week by +4. That is a whisper, not a trend.
* **The fan is narrowed across the board, not just in the shoulders.** Scoring all 52 fully
  observable `new` rows this deliverable has published on the 19-quantile schema: the nominal
  **30 % band covered 58 %, the 50 % band 77 %, the 80 % band 98 %, the 90 % band 100 %**. The
  centre has been right (bias +0.005 at +1, −0.009 at +3) and the whole distribution has been
  roughly **1.8× too wide**. The 2026-11-24 run cut only the tail terms; that was not enough.
  This run re-targets the continuous terms on the measured error profile and the 90 % band for
  new cases at +4 narrows from a ratio of **2.31 to 1.79**.

**Headline numbers.** DRC cumulative confirmed cases **12 366 → 14 221** (90 % 13 940–14 576)
and confirmed deaths **6 082 → 7 069** (90 % 6 908–7 323) by 2026-12-27. Weekly increments sit
at **462 / 461 / 460 / 458** cases and **242 / 244 / 244 / 244** deaths — flat cases, flat
deaths, implied CFR drifting from 49.18 % to 49.71 %.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, the death ratio, the day-of-week factors, the reporting-artefact checks, the 62-origin backtest and the scoring of every prior run |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` records for DRC: the national laboratory positives/samples series quoted in §5.5 (29 dates, 2026-10-19 … 2026-11-29); laboratory functionality (3 of Haut-Uélé's 13 laboratories operational on 25 and 29 November; all 15 of Ituri's on 28 November); reporting gaps (South Kivu absent from the alert and contact tables on 27 November; Sud-Ubangi's contact indicators "not available" on 27, 28 and 29 November); the 493 unallocated Ituri confirmed deaths (unchanged on 2026-10-16, 11-12, 11-20). `risk_assessment` record for DRC, latest report date **2026-11-20**, carrying WHO's 2026-11-15 situation interpretation |
| `data/npi-summaries/npi_summary.json` | the national contact-follow-up series for 23–29 November; Ituri safe-burial completion 64 % → 69 % → 72 % → 81 % over 25–28 November; the national isolation census (INSP national totals 1 092 on 24 Nov, 1 248 on 25 Nov, 1 183 on 26 Nov, 1 160 on 27 Nov; for 28–29 Nov INSP lists provinces only — North Kivu 681 then 699, Ituri 369 then 367, Haut-Uélé 74 then 53 — while the series' own `national_suspected_cases_in_isolation` column carries 1 222 and 1 194); points of control at Avakubi and Iga-Barrière non-functional for insecurity; the PK12 Isiro point of control destroyed during a motorcyclists' strike on 25–26 November |
| `data/pharma-summaries/pharma_summary.json` | vaccination to 2026-11-29 (§7) |
| `data/spread-summaries/spread_summary.json` | provincial context |
| `forecasts/numbers/*_full.csv` (every prior run) and `reasoning/2026-11-24_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script and scored in §10.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-12-01

| Source | URL | Used for |
|---|---|---|
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026**, indicators as of **30 October 2026** — re-checked on 2026-12-01 and **not updated since** | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Scenario C (very large, sustained, high-intensity transmission in multiple areas) judged most likely with **moderate confidence**; five indicators fit only C, one only B, two both, **none** fits Scenario A (rapid control). Crucially for this run, the **growth-rate indicator is explicitly "not clearly declining or increasing" and is named as the key uncertainty** — which is exactly what the series shows. Also the basis for the pharmaceutical judgement in §7: no vaccine or therapeutic with demonstrated effectiveness against Bundibugyo virus. It publishes **no numerical projection**, so it sets no number here — it sets the *symmetry* of the regime mixture and the refusal to impose a turning point. |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the external evidence behind the large `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon that could be fairly evaluated. Motivates (a) the large `W_BASE`, (b) no saturating curve, (c) the extra width at +4. |
| Bracher, Ray, Gneiting & Reich / COVID-19 Forecast Hub evaluation literature, as surfaced by a 2026-12-01 methodology search (e.g. PMC11098513) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11098513 | two general findings used as method discipline: a persistence-style baseline whose median is last week's incidence is hard to beat, and **interval coverage degrades sharply in phases of rapid change** while over-covering in flat phases. The first supports `W_BASE` = 0.66; the second is why the narrowing in §10.3 is to a *cushioned* version of the realised profile rather than to the realised profile itself. |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to deaths as of 24 May, more than six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number. |

**No web source supplied a current-outbreak count.** Every figure in this forecast traces to
`data/processed/DRC_numerical_data_daily.csv` or to the repository's own extracted summaries.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— for example the *count* of samples analysed nationally, never how a sample is processed.

### 1.3 The one standing external disagreement

Africa CDC's continental brief of 2026-11-01 and ECDC's 2026-11-05 entry both carry the
**harmonised** Ituri death track (the 2026-10-29 harmonisation raised Ituri's cumulative deaths
from 3 436 to 3 750, +314, and the national CFR to 51.6 %). The reference series stays on the
**un-harmonised** track — CFR **49.18 %** at the anchor — and the Ituri health-zone table has
carried the same **493 unallocated confirmed deaths** on 2026-10-16, 2026-11-12 and 2026-11-20,
with nothing in the 21–29 November reporting to change it. It is carried here as the explicit
`P_HARM` branch (probability **0.05** over the 28-day window, median +300 deaths, log-sd 0.50),
landing in exactly one window on the paths that draw it — a deaths-only, right-tail event —
**not** as a shift of the central path. It is trimmed from the 2026-11-24 run's 0.06 on a sixth
clean week.

---

## 2. Frame

```
forecast_date   2026-12-01
anchor_date     2026-11-29   (latest date on or before the cutoff on which the DRC
                              series reports cumulative confirmed cases or deaths)
anchor          12 366 cumulative confirmed cases
                 6 082 cumulative confirmed deaths     (CFR 49.18 %)
country         DRC

+1  2026-12-06   days_from_anchor  7   new = 2026-11-30 .. 2026-12-06   (7 days)
+2  2026-12-13   days_from_anchor 14   new = 2026-12-07 .. 2026-12-13   (7 days)
+3  2026-12-20   days_from_anchor 21   new = 2026-12-14 .. 2026-12-20   (7 days)
+4  2026-12-27   days_from_anchor 28   new = 2026-12-21 .. 2026-12-27   (7 days)
```

**The anchor is itself a Sunday**, so unlike the three previous runs the `+1` bridging interval
is exactly **7 days**, not 8 or 9. Two consequences, both of which narrow `+1` relative to last
week:

1. one week of count noise and growth uncertainty is carried, not one-and-two-sevenths;
2. the day-of-week factors **cancel exactly** in every one of the four window totals (the
   script asserts that the damped factors sum to 7.000 over each window), so no part of the
   answer depends on them. They are retained only for the daily path that feeds the death-lag
   kernel.

Two of the seven `+1` days (30 November and 1 December) have already elapsed at the forecast
date; their epidemiology is fixed but unreported.

`cumulative` at each horizon = the reported cumulative count on that date. On **every simulated
path** `cumulative = anchor + Σ new`, so the `new` and `cumulative` rows are marginals of one
object. The quantiles are not additive: only at `+1` does each cumulative quantile equal
anchor + the matching `new` quantile, and the script imposes that identity exactly.

---

## 3. The series the forecast starts from

189 rows carry a confirmed-case value, 2026-05-14 → 2026-11-29. Three reporting gaps in the last
120 days — 2026-10-07 and 2026-10-08 (covered by the 2026-10-09 report) and 2026-11-02 (covered
by 2026-11-03) — are spread evenly over the days they cover so that weekly aggregates are not
distorted by a missed sitrep. **Every Sunday for the last 13 weeks is reported individually**,
which matters because the anchor and all four horizons are Sundays and every aggregate below is
Sunday-aligned.

| k | week ending | new cases | new deaths | deaths/cases |
|---|---|---|---|---|
| 0 | **2026-11-29** | **480** | **250** | 0.5208 |
| 1 | 2026-11-22 | 454 | 239 | 0.5264 |
| 2 | 2026-11-15 | 442 | 239 | 0.5407 |
| 3 | 2026-11-08 | 458 | 228 | 0.4978 |
| 4 | 2026-11-01 | 472 | 239 | 0.5064 |
| 5 | 2026-10-25 | 508 | 285 | 0.5610 |
| 6 | 2026-10-18 | 486 | 221 | 0.4547 |
| 7 | 2026-10-11 | 463 | 233 | 0.5032 |
| 8 | 2026-10-04 | 487 | 224 | 0.4600 |
| 9 | 2026-09-27 | 383 | 192 | 0.5013 |
| 10 | 2026-09-20 | 475 | 222 | 0.4674 |
| 11 | 2026-09-13 | 572 | 284 | 0.4965 |
| 12 | 2026-09-06 | 586 | 276 | 0.4710 |

Last 10 daily increments — cases `39 59 65 69 66 68 87 78 64 48`, deaths
`23 35 22 35 37 39 35 47 31 26`.

### 3.1 Reporting-artefact checks (all printed by the script)

**The tail.** Last-2-day mean / prior-5-day mean = **0.761**, just below the 0.80 threshold the
script uses to define a dip (56.0/day against 73.6/day; the last day, Sunday 29 November, is 48).
Over 173 historical origins, the **25** with that ratio below 0.80 went on to a next-7-day total
that was **1.002 ×** the trailing week; the other **148** ran at **1.059 ×**. So a tail dip here
is not followed by a catch-up above the trailing week, and **no upward bridging correction is
applied** — the trailing week already contains the dip and the level estimator in §4 uses that
week.

That rule is applied with a caveat this week, because it was wrong last week. The 2026-11-24 run
faced a far sharper tail dip (ratio 0.563) and the same historical test told it the next window
would run at 0.984 × the trailing week; the realised nine days ran at **1.053 ×** pro rata. The
test is a weak statistic on a noisy series. It is used here only to *decline* a correction, never
to impose one.

**Day of week.** Over the last 56 days the raw factors are Mon 1.055, Tue 1.051, Wed 1.042,
Thu 0.949, Fri 0.941, **Sat 0.874**, Sun 1.088 — damped by half (`DOW_DAMP = 0.50`) and
renormalised to mean 1 they become 1.028, 1.026, 1.021, 0.975, 0.971, 0.936, 1.044. **They
cancel exactly over every 7-day window in this run** (asserted). They are used only as the GLM
offset and in the daily path feeding the death kernel.

**Publication calendar.** The three gaps above, plus 2026-10-03, 2026-07-16 and 2026-07-29
earlier in the outbreak. All four horizons fall before Christmas, so no holiday reporting break
is expected inside the window; but a provincial sitrep that fails to arrive moves a whole
window's reported increment, which is what `SD_REPORT = 0.045` is for.

**Backlogs.** One comparable event in 28 weeks: 2026-07-22, **+369 cases and +236 deaths in a
single day**. That empirical rate, 0.036/week, is `P_BACKLOG = 0.035`.

**The isolation census moved, and it is not a case-count artefact.** The
`national_suspected_cases_in_isolation` column jumped from ~1 010 in early November to 2 208 on
2026-11-21 and then fell back to 1 092–1 248 from 2026-11-23 on. The INSP text in
`data/npi-summaries` shows why: on 2026-11-25 the national figure of 1 248 is reported alongside
"261 further patients (three confirmed and 258 suspected) being cared for in health-care
establishments without treatment- or transit-centre status", i.e. the denominator of that census
changed. It does not enter the forecast; it is noted because the 2026-11-24 run used the
doubling as an argument about the testing denominator, and that argument has now expired.

---

## 4. The level at the anchor (`L0`)

`L0` = exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with `DETREND_MUL ×` the **fitted** weekly slope, half-life
`LEVEL_HALFLIFE = 1.6` weeks (weights 1.0000, 0.6484, 0.4204, 0.2726, 0.1768, 0.1146, summing to
2.6329 — 38 % of the weight on the most recent week, 86 % on the most recent four).

`DETREND_MUL = G_CASES / G_WK_C = 0.400` is **not an extra assumption**: it is the ratio the
growth blend in §5 already implies, so the level and the projection use the *same* trend. The
2026-11-24 run de-trended at the full fitted slope while projecting at 0.70 of it; that
inconsistency is removed.

```
cases   weeks used 480 454 442 458 472 508   fitted slope -1.245 %/wk, applied at 0.400
        L0_CASES  = 462.48 per week = 66.069 per day   (trailing week 480 = 68.57/day)
deaths  weeks used 250 239 239 228 239 285   fitted slope -1.737 %/wk, applied at 0.400
        L0_DEATHS = 241.50 per week = 34.500 per day   (trailing week 250 = 35.71/day)
        psi0 = 241.50 / 462.48 = 0.5222
```

`L0_CASES` is 3.6 % below the trailing week and 0.9 % above the four-week mean (458.5); the
script asserts both levels are within 10 % of their trailing week. For comparison the pooled
death/case ratio is 728/1376 = **0.5291** over the last 3 weeks, 1480/2814 = **0.5259** over 6 and
2856/5680 = **0.5028** over 12, so `psi0 = 0.5222` is **not** an independent assumption: it is the
ratio of two levels estimated the same way.

**Why 6 weeks and a 1.6-week half-life.** The backtest in §5.1 sweeps the estimator over 62
rolling origins since 2026-09-01 and 32 since 2026-10-01. Four weeks is noisier at every
horizon, ten weeks drags the September level (572, 586) into the current plateau and biases
every horizon low, and six-to-eight weeks sits on a flat rmse optimum. Within that plateau the
half-life barely matters: moving it to 1.0 or 3.0 weeks moves the +4 cumulative case median by
**+10 and −3** respectively (§12).

---

## 5. Growth reads for cases (`G_CASES`)

Four live reads plus one that is deliberately dropped; weights sum to 1.

| read | value %/week | weight | what it is |
|---|---|---|---|
| `G_BASE` persistence | +0.000 | **0.66** | §5.1 |
| `G_GLM` Poisson GLM, 42 d of daily counts, damped DOW | **−1.582** | 0.14 | §5.2 |
| `G_WK` log-linear on the 6 trailing weekly totals | **−1.245** | 0.08 | §5.3 |
| `G_3WK` 3-week aggregate vs the preceding 3 weeks | **−1.469** | 0.12 | §5.4 |
| `G_LAB` testing denominator | (−4.995, capped) | **0.00** | §5.5 — dropped |

```
G_CASES = 0.66(0) + 0.14(−0.01582) + 0.08(−0.01245) + 0.12(−0.01469) + 0.00(−0.04995)
        = 0 − 0.0022148 − 0.0009960 − 0.0017628
        = −0.0049736  =  −0.4974 % / week
```

This is **0.400 of the fitted six-week slope** (−0.4974 / −1.245), and that same 0.400 is used
to de-trend the level (§4).

### 5.1 Why persistence carries two thirds of the weight

**The slope has no stable sign.** Fitted weekly log-slopes on the Sunday-aligned totals:

| window | 4 wk | 5 wk | 6 wk | 8 wk | 10 wk | 12 wk |
|---|---|---|---|---|---|---|
| cases %/wk | **+1.68** | +0.25 | **−1.25** | −0.64 | +0.64 | −0.54 |
| deaths %/wk | +2.76 | +1.37 | −1.74 | +0.37 | +1.74 | +0.42 |

and the Poisson GLM gives **+0.22 %/wk on 28 days, −1.58 % on 42 days, −0.70 % on 56 days**.
When every second window flips the sign, the honest central path is close to flat.

**The backtest agrees, with this run's exact window structure.** The script re-forecasts
7/7/7/7-day windows from every origin, using the same level estimator, and sweeps the multiplier
`gmul` applied to the fitted slope in *both* the de-trending and the projection:

```
origins from 2026-09-01 (n=62)
  cases  gmul=0.0  bias -0.041 -0.072 -0.080 -0.065   rmse 0.135 0.159 0.160 0.122  (mean 0.144)
  cases  gmul=0.4  bias -0.025 -0.049 -0.050 -0.030   rmse 0.134 0.168 0.169 0.135  (mean 0.151)
  cases  gmul=1.0  bias -0.000 -0.013 -0.005 +0.023   rmse 0.146 0.200 0.212 0.199  (mean 0.189)
origins from 2026-10-01 (n=32)
  cases  gmul=0.0  bias +0.017 +0.006 -0.005 -0.023   rmse 0.060 0.067 0.064 0.070  (mean 0.065)
  cases  gmul=0.4  bias +0.028 +0.022 +0.014 +0.000   rmse 0.079 0.107 0.110 0.110  (mean 0.102)
  cases  gmul=1.0  bias +0.044 +0.045 +0.043 +0.034   rmse 0.118 0.172 0.191 0.200  (mean 0.170)
```

A flat projection has the **lowest rmse at every horizon in both samples**, and the advantage
widens monotonically as `gmul` rises. What `gmul > 0` buys is bias: in the longer sample, which
contains September's decline, `gmul = 0` over-predicts by 4–8 log points and `gmul = 1`
is unbiased. In the recent plateau the ordering reverses and `gmul = 0` *under*-predicts at +1.
**`gmul = 0.400` is the point where the long-sample bias is roughly halved while the recent-sample
rmse penalty is still modest** — and it is a quantity the blend produces rather than one set by
hand.

Two external supports: the rolling-origin evaluation of this same outbreak put optimal ensemble
weight 0.8–0.9 on a recent-increment baseline for confirmed cases; and CDC CFA's own scenario
assessment records the growth-rate indicator as "not clearly declining or increasing" and names
it the key uncertainty.

### 5.2–5.3 The two estimators of the medium-term trend

`G_GLM` (−1.582 %/wk; quasi-Poisson dispersion **2.96** on 42 days of daily counts with damped
weekday terms) and `G_WK` (−1.245 %/wk on six weekly totals) are **two estimators of the same
thing** and land 0.34 points apart. Their combined 0.22 weight is really one read; they are kept
separate so the sensitivity table can show that neither drives the answer (dropping both and
giving the weight to persistence moves the +4 cumulative case median by **+18, i.e. +0.13 %**).

### 5.4 The three-week aggregate, computed from the series at the anchor

WHO's published read (situation interpretation for 2026-11-15, carried in the repository's
`risk_assessment` record with report date 2026-11-20) was that three-week totals fell **6.7 %
for cases and 4.6 % for deaths** between weeks 41–43 and 44–46, with "no downward trend over the
last six weeks". The 2026-11-24 run reproduced that from the series at −5.8 % / −4.5 %.

At this anchor the same statistic, recomputed on the Sunday-aligned series, has **shrunk**:

```
cases   weeks ending 10-25,11-01,11-08 = 1438  ->  11-15,11-22,11-29 = 1376 :  -4.31 %
        G_3WK (cases)  = ln(0.9569)/3 = -0.01469 / week
deaths  weeks ending 10-25,11-01,11-08 =  752  ->  11-15,11-22,11-29 =  728 :  -3.19 %
        G_3WK (deaths) = ln(0.9681)/3 = -0.01081 / week
```

So on WHO's own preferred statistic the decline is now about two thirds of what it was a
fortnight ago. There is no WHO situation interpretation in the repository later than 2026-11-15,
so this is the series speaking, not WHO.

### 5.5 The testing denominator (`G_LAB`), and why it is dropped this run

National daily positives and samples analysed, as quoted in the repository's own JSON summaries
(only the **counts** are used — nothing about how a sample is handled or processed):

| date | pos | samples | positivity | | date | pos | samples | positivity |
|---|---|---|---|---|---|---|---|---|
| 11-10 | 72 | 603 | 11.9 % | | 11-20 | 39 | 625 | 6.2 % |
| 11-11 | 83 | 647 | 12.8 % | | 11-24 | 66 | 514 | 12.8 % |
| 11-12 | 57 | 602 | 9.5 % | | 11-25 | 68 | 369 | 18.4 % |
| 11-13 | 62 | 485 | 12.8 % | | 11-26 | 87 | 750 | 11.6 % |
| 11-14 | 60 | 634 | 9.5 % | | 11-27 | 78 | 566 | 13.8 % |
| 11-15 | 56 | 435 | 12.9 % | | 11-28 | 64 | 546 | 11.7 % |
| 11-16 | 72 | 488 | 14.8 % | | 11-29 | 48 | 419 | 11.5 % |
| 11-19 | 43 | 753 | 5.7 % | | | | | |

Two caveats on the table. The positivity column is computed from the two counts; INSP's own
published percentage agrees on most dates but not on 2026-11-24 (it prints 12.4 % against
66/514 = 12.8 %) or 2026-11-25 (13.5 % against 68/369 = 18.4 %), so the denominator it quoted is
not always the one it divided by. Re-running the block comparison below with 68/504 for
2026-11-25 — the denominator that would reproduce INSP's 13.5 % — gives +5.3 %/week and
−6.3 %/week instead of +4.7 % and −5.0 %: **the sign disagreement survives**, which is the point.

The positives equal the series' own daily confirmed-case increments on **26 of the 29 dates in
the table** (the exceptions are 2026-10-28, off by 3, 2026-11-06, off by 1, and 2026-11-03, a
gap day). That is the check that the laboratory counts and the national confirmed series are the
same counting frame, and it is a self-check in the script.

The read itself is not usable, and the reason is not merely that it missed last week:

```
short blocks  411/3164 = 12.99 % (11-24..11-29) vs 462/3894 = 11.86 % (11-10..11-16)
              block centres 0.93 weeks apart   ->  +4.72 % / week
long  blocks  565/5030 = 11.23 % (11-16..11-29) vs 590/4757 = 12.40 % (11-02..11-15)
              block centres 1.99 weeks apart   ->  -5.00 % / week
```

**The sign reverses with the block length.** The denominator mixes new suspect samples, control
re-samples and post-mortem swabs in unknown and changing proportions — INSP's own text for
2026-11-27 gives North Kivu 14.3 % on 217 new samples, 44.7 % on 38 re-samples and 32.1 % on 78
samples taken from deaths on a single day — and the throughput itself swings from 369 to 753
samples a day inside one week. A ratio whose numerator is the forecast target and whose
denominator is that volatile is not an exposure. **`W_LAB = 0.00`.**

What the table *does* establish is the negative that matters: **2026-11-19 and 2026-11-20 were a
two-day anomaly, not a step down.** The 2026-11-24 run gave that anomaly 6 % weight at −8 %/week
and its `+1` landed at the 66th percentile. The parameter is kept live in the script so a reader
can re-run with `W_LAB=0.06` (the long-block read then enters, capped at ±8 %/week) and see what
it would have done: `G_CASES` becomes −0.797 %/week and the +4 cumulative case median falls
by **17, i.e. −0.12 %** (§12). At `W_LAB=0.20` it would fall by 55, −0.39 %.

### 5.6 Trend damping (`PHI = 0.85`)

Instantaneous growth at *w* weeks ahead = `G_CASES × 0.85^w`: −0.423 %/wk at week 1, −0.359 % at
2, −0.305 % at 3, **−0.260 % at 4**. Funk et al. find epidemic-forecast calibration good at 1–2
weeks and deteriorating fast beyond; CDC's scenario assessment says no indicator suggests rapid
control. With `G_CASES` this small the damping is almost inert — removing it
(`PHI=0.999`) moves the +4 cumulative case median by **−4**, hardening it to 0.70 by **+3**
(§12).

### 5.7 What is *not* in the blend

A **provincial bottom-up** read is deliberately absent, as in the two previous runs. The
reporting will not carry it: South Kivu was absent from the alert and contact tables again on
2026-11-27; Sud-Ubangi's contact indicators were "not available" on 27, 28 and 29 November; only
**3 of Haut-Uélé's 13 laboratories** functioned on 25 and 29 November. A provincial decomposition
built on that is a decomposition of the reporting, not of the epidemic.

---

## 6. Deaths

### 6.1 The lag structure is read off the data

Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks at **lag 0
(r = 0.845)** and decays monotonically (0.806 at 1 day, 0.700 at 3, 0.484 at 7). That is what the
series should look like when a large share of confirmed deaths occur in the community and are
confirmed post mortem — INSP reports 32 of the 47 confirmed deaths of 2026-11-27 (68 %) as
community deaths — so one event enters the case series and the death series on the same day. The
kernel is front-loaded with a short tail for deaths of patients already admitted:

```
LAG = [0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01]   (lags 0..6 days, mean lag 1.25 days)
```

With case intensity this flat the kernel is near-inert; its exact shape is not a material
judgement call.

### 6.2 Death growth comes from ψ, and ψ is estimated directly

The model does **not** forecast deaths independently. It forecasts ψ(t), deaths per lag-weighted
confirmed case, anchored at ψ0 = 0.5222 and drifting at `G_PSI`:

```
last 10 weekly psi:  0.5208 0.5264 0.5407 0.4978 0.5064 0.5610 0.4547 0.5032 0.4600 0.5013
raw log-slope over PSI_NWK = 10 weeks        = +1.101 % / week
shrunk by PSI_SHRINK = 0.50                  ->  G_PSI = +0.551 % / week
G_DEATHS = G_CASES + G_PSI = -0.497 + 0.551  =  +0.053 % / week   (i.e. flat)
```

**Why shrink by half.** ψ has a weekly log-sd of 0.061 over 12 weeks, so the standard error of a
10-week slope is roughly 0.7 points/week and the raw +1.10 is about **1.5 standard errors from
zero**. The slope is also window-sensitive: +1.01 %/wk over 8 weeks, +1.10 over 10, +0.96 over 12,
but **−0.49 over 6**. Shrinking by half is the standard response to a weak, unstable estimate,
and it is the single parameter most worth a reader's attention: forcing it to 0 lowers the +4
cumulative death median by **−9**, forcing it to 1 raises it by **+9** (§12).

**Why the direction is nevertheless positive.** Pooled ψ over weeks 0–4 is 1195/2306 = **0.5182** against
1092/2294 = **0.4760** over weeks 6–10 — a step of **+8.9 %** over five weeks — and the provincial mix explains it: INSP
for 2026-11-20 has North Kivu at a lethality of **55.9 %**, above the national average, taking
38.5 % of new confirmations; and by 2026-11-29 North Kivu holds **699** patients in isolation
against Ituri's **367**, having held fewer than Ituri through October. A rising North Kivu share
pushes ψ up.

**The cross-check.** Running the same three structural reads on deaths directly gives a blend of
**−0.616 %/week** against the ψ route's +0.053 %/week — a gap of **0.67 points/week**, which the
script asserts is under 1.5. The gap is traceable: the 42-day deaths GLM (−2.48 %/wk) and the
six-week deaths slope (−1.74 %/wk) are both dominated by the 285-death week ending 2026-10-25,
an outlier that is about to leave the window. The ψ route is preferred because it also keeps
cases and deaths coherent on every simulated path.

### 6.3 The pre-anchor input to the kernel

The kernel reaches up to six days before the anchor. The 2026-11-24 run used its smoothed level
there, because its last two case days (43, 39) had *not* transmitted into deaths (37, 23 — a
ratio of 0.73 against a 0.54 baseline). **That reason has expired.** This run's last two days are
64 cases / 31 deaths and 48 / 26 — ratios 0.48 and 0.54 against a 0.52 baseline, i.e. internally
consistent. `PREANCHOR_RAW_W = 0.50` therefore gives the raw reported days half the weight. The
effect is small either way: 0.0 moves the +4 cumulative death median by **+2**, 1.0 by **−1**.

---

## 7. Which intervention effects the evidence supports inside the window

**Pharmaceutical — no distinct effect applied, and this is a judgement, not an omission.** CDC's
scenario assessment (re-checked 2026-12-01, unchanged since 2 November) still records "none with
demonstrated effectiveness against this virus" for vaccines and therapeutics. The repository's
pharma summaries to 2026-11-29 show a campaign that accelerated this week but remains aimed
overwhelmingly at frontline providers: North Kivu went 5 233 (22 Nov) → 5 342 → 6 019 → 6 459 →
6 653 → **6 800** (29 Nov) vaccinated, of whom **5 981 are frontline providers and 819 are
contacts**; Haut-Uélé reports 5 474 vaccinated, 86 % of the 6 100 doses received; Ituri continues
Ervebo vaccination of providers at Bunia and Mongbwalu alongside clinical trials. Roughly 2 000
additional people vaccinated in a week, four fifths of them providers, in a country reporting
~460 confirmations a week across six provinces, cannot move a national confirmation count inside
four weeks. Whatever effect exists is already inside the realised trend that `G_GLM` and `G_WK`
measure; nothing supports adding a separate step down inside the window.

**Non-pharmaceutical — likewise folded into the measured trend, and this week the indicators
point both ways.**
*Deteriorating:* the national contact-follow-up rate fell on four consecutive days — 85 % (24
Nov) → 82 % → 79 % → 77 % → **74 %** (28 Nov), recovering only to 77 % on 29 November, against a
95 % threshold; the PK12 Isiro point of control in Bas-Uélé was **destroyed** during a
motorcycle-taxi drivers' strike on 25–26 November; Avakubi (Nia-Nia) and Iga-Barrière (Nizi)
remained non-functional for insecurity throughout the week; about **4 000 people displaced by
war** are arriving in Bunia from the affected Nizi health zone; Bas-Uélé carried out no safe and
dignified burial at all on 26 or 27 November, explicitly attributed to weak community reporting
of death alerts.
*Improving:* Ituri's safe-burial completion rose 64 % → 69 % → 72 % → **81 %** over 25–28
November; all 15 of Ituri's laboratories were functional on 28 November after two were suspended
for insecurity on 25 November; Ituri bed occupancy stayed at 34–36 %, well short of saturation.

These enter the forecast as **width**, on both sides — which is precisely what
`P_CONTROL = P_EXPANSION = 0.27` encodes.

**Turning point — none imposed.** WHO's most recent published read in the repository (2026-11-15)
has transmission active in 48 of 68 affected health zones, incidence rising in 22 of the 54
comparable zones and falling in 28, with Mangala and Mambasa (Ituri) and Mutwanga and Oicha
(North Kivu) intensifying while Mandima, Bunia and Rwampara fall. Nothing in the 21–29 November
reporting changes that picture. That is a slow, uneven drift, not a turn.

---

## 8. Central path — the arithmetic

Daily case intensity, days 1…28 from the anchor:

```
lambda_c(t) = (L0_CASES / 7) * exp( G_CASES * (PHI^(t/7) - 1) / ln(PHI) ) * DOW(weekday)
            = 66.069 * exp( -0.0049736 * (0.85^(t/7) - 1) / (-0.162519) ) * DOW
```

Because the DOW factors sum to exactly 7 over each 7-day window, the window totals are simply
`L0_CASES × exp(cumulative damped growth averaged over the window)`:

| horizon | window | new cases | new deaths | deaths/cases |
|---|---|---|---|---|
| +1 | 2026-11-30 … 2026-12-06 | **461.2** | **240.2** | 0.5209 |
| +2 | 2026-12-07 … 2026-12-13 | **459.3** | **241.9** | 0.5265 |
| +3 | 2026-12-14 … 2026-12-20 | **457.7** | **241.9** | 0.5286 |
| +4 | 2026-12-21 … 2026-12-27 | **456.3** | **242.0** | 0.5303 |

Cases fall by 1.1 % in total across the four weeks; deaths are flat, because ψ rising at
+0.551 %/week slightly more than offsets cases falling at −0.497 %/week damped.

### 8.1 Why the published medians differ slightly from the central path

| window | central | published median | difference |
|---|---|---|---|
| +1 cases | 461.2 | 462 | +0.2 % |
| +2 cases | 459.3 | 461 | +0.4 % |
| +3 cases | 457.7 | 460 | +0.5 % |
| +4 cases | 456.3 | 458 | +0.4 % |
| +1 deaths | 240.2 | 242 | +0.7 % |
| +2…+4 deaths | 241.9 / 241.9 / 242.0 | 244 / 244 / 244 | +0.9 / +0.9 / +0.8 % |

Two causes, both structural rather than assumptions:

1. **Jensen on the persistent offset.** Each path carries a rate offset `ε₀·(t/7)` with
   `ε₀ ~ N(0, 0.026²)`. Summing `exp(ε₀·t/7)` over the days of a window is convex in *t*, so the
   window total of every path — positive and negative `ε₀` alike — sits slightly above the
   midpoint approximation.
2. **The backlog branch** adds `130·exp(N(0, 0.65²))` cases (and 0.60 of that in deaths) with
   probability 0.035 per window. A rare, large, strictly positive addition pushes the 50th
   percentile up by a few tenths of a percent, more for deaths because they also carry the
   `P_HARM` branch. Setting `P_BACKLOG = 0` lowers the +4 cumulative case median by **19**.

Neither moves the story: the median path is 66.0 → 65.9 → 65.7 → 65.4 cases/day against an
anchor week of 68.6/day and a four-week mean of 65.5/day.

---

## 9. The forecast

### 9.1 Median trajectory

| horizon | date | new cases | cum cases | new deaths | cum deaths | implied CFR |
|---|---|---|---|---|---|---|
| anchor | 2026-11-29 | — | **12 366** | — | **6 082** | 49.18 % |
| +1 | 2026-12-06 | **462** | **12 828** | **242** | **6 324** | 49.30 % |
| +2 | 2026-12-13 | **461** | **13 293** | **244** | **6 570** | 49.42 % |
| +3 | 2026-12-20 | **460** | **13 757** | **244** | **6 819** | 49.57 % |
| +4 | 2026-12-27 | **458** | **14 221** | **244** | **7 069** | 49.71 % |

The cumulative medians are 10–14 above `anchor + Σ (new medians)` (14 221 against 14 207 for
cases, 7 069 against 7 056 for deaths), because quantiles do not add: the cumulative rows are
marginal quantiles of the accumulated paths, and the right-skewed branches push the median of a
sum slightly above the sum of medians. At `+1` the identity does hold and is imposed exactly.

### 9.2 90 % intervals, in rates

| horizon | new cases 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 | 388 – 559 | 55.4 / 66.0 / 79.9 | 1.44 | −17.6 … +19.0 |
| +2 | 375 – 573 | 53.6 / 65.9 / 81.9 | 1.53 | −10.5 … +10.7 |
| +3 | 361 – 592 | 51.6 / 65.7 / 84.6 | 1.64 | −8.3 … +8.2 |
| +4 | 345 – 616 | 49.3 / 65.4 / 88.0 | 1.79 | −7.3 … +7.2 |

| horizon | new deaths 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 | 195 – 309 | 27.9 / 34.6 / 44.1 | 1.59 | −21.4 … +24.6 |
| +2 | 191 – 320 | 27.3 / 34.9 / 45.7 | 1.68 | −11.7 … +14.1 |
| +3 | 184 – 333 | 26.3 / 34.9 / 47.6 | 1.81 | −9.1 … +10.7 |
| +4 | 176 – 349 | 25.1 / 34.9 / 49.9 | 1.98 | −7.9 … +9.2 |

Cumulative 90 % bands are far tighter in relative terms because 12 366 / 6 082 is already known:
cases at +4 **13 940 – 14 576** around 14 221 (−2.0 % / +2.5 %), deaths **6 908 – 7 323** around
7 069 (−2.3 % / +3.6 %).

Read as four-week sustained rates, the +4 interval spans **−7.3 %/week to +7.2 %/week** for
cases. Over the last 13 weeks the Sunday-aligned weekly total has ranged 383–586 around a mean of
475; a sustained ±7 %/week for four weeks lands at 345 and 616, i.e. just outside that observed
range on both sides. That is the intended width: wide enough to contain a swing this series has
not yet made, tight enough not to be vacuous.

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-11-24 run against what has since been reported

That run was anchored at **2026-11-20 (11 762 / 5 775)** and its `+1` horizon, 2026-11-29, is now
fully observed. Both of its `+1` rows score cleanly:

| metric | observed (9 days, 11-21 … 11-29) | 2026-11-24 median | 90 % band | percentile of the observation |
|---|---|---|---|---|
| cases | **604** | 568 | 447 – 734 | **66** |
| deaths | **307** | 313 | 247 – 414 | **45** |

**Read: well centred on deaths, 6 % low on cases, both comfortably inside every band.** But the
*reasoning* that produced the case median was wrong in a way worth recording:

* it read the 2026-11-19/20 collapse in positivity as a possible yield signal and gave it 6 %
  weight at −8 %/week; positivity went straight back to 11–14 % (§5.5);
* it applied the historical tail-dip test, which said the next window would run at 0.984 × the
  trailing week; it ran at **1.053 ×**;
* its `G_CASES` of −1.757 %/week was more than three times the −0.53 %/week of the run before
  it (its own §10.4 records the change), and the realised week was the **highest in five**.

Three independent judgements all leaned the same way and all leaned slightly wrong. The response
is not to swing the central path the other way — the error was 6 %, well inside noise — but to
**stop letting short, noisy diagnostics carry trend weight**: `W_LAB` → 0.00, `W_BASE`
0.42 → 0.66, and the tail-dip test demoted to a reason to decline a correction rather than a
reason to believe anything (§3.1).

### 10.2 Every fully scorable run

52 `new` rows issued on the current 19-quantile schema are now fully observable.

| run | n | mean percentile | mean log error |
|---|---|---|---|
| 2026-09-29 | 8 | 81.1 | +0.356 |
| 2026-10-06 | 8 | 62.5 | +0.127 |
| 2026-10-13 | 8 | 66.4 | +0.151 |
| 2026-10-20 | 8 | 50.3 | −0.016 |
| 2026-10-27 | 8 | 22.4 | −0.174 |
| 2026-11-03 | 8 | 22.0 | −0.170 |
| 2026-11-10 | 6 | 50.8 | +0.010 |
| 2026-11-17 | 4 | 49.0 | +0.002 |
| 2026-11-24 | 2 | 55.6 | +0.021 |

The method family was systematically **too low** through late September, crossed centre on
10-20, overshot on 10-27 and 11-03 as the curve appeared to roll over, and has been centred for
four runs running. **The centre is in the right place and this run does not re-cut it**; it is
nudged from −1.757 %/wk to −0.497 %/wk only because the trend evidence itself weakened.

### 10.3 The width — this run's substantive change

Realised error profile, runs from 2026-10-06 on:

| metric | hz | n | bias | sd | rmse |
|---|---|---|---|---|---|
| cases | +1 | 8 | +0.011 | 0.088 | 0.088 |
| cases | +2 | 7 | −0.011 | 0.122 | 0.123 |
| cases | +3 | 6 | −0.024 | 0.143 | 0.146 |
| cases | +4 | 5 | −0.054 | 0.129 | 0.140 |
| deaths | +1 | 8 | −0.001 | 0.121 | 0.121 |
| deaths | +2 | 7 | +0.003 | 0.157 | 0.157 |
| deaths | +3 | 6 | +0.007 | 0.182 | 0.182 |
| deaths | +4 | 5 | −0.038 | 0.147 | 0.151 |

Pooled band coverage over those 52 rows:

| nominal | 10 % | 20 % | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|---|---|---|---|
| covered | 17.3 % | 32.7 % | **57.7 %** | 67.3 % | **76.9 %** | 84.6 % | 96.2 % | 98.1 % | **100 %** |

**Every band over-covers, not only the shoulders.** Inverting the central bands under a normal
approximation gives published/realised sd ratios of 1.74 (10 %), 2.08 (30 %), 1.78 (50 %) and
1.83 (80 %) — a consistent factor of roughly **1.8**. The 2026-11-24 run diagnosed the problem as
shoulders only and cut `G_REGIME`, `P_HARM` and `P_BACKLOG`; the coverage table above is what
that produced, and it is still far too wide.

So this run sets explicit targets and tunes the continuous terms to them. The targets are the
**ordinary-branch** sd — the distribution with no backlog dump and no harmonisation — because the
realised sample contains neither event, so that is the like-for-like comparison. The discrete
branches then sit *on top*, which is why the published total sd exceeds the target.

| metric | hz | realised sd / rmse | backtest rmse, 62 origins (gmul=0) | backtest rmse, 32 recent origins (gmul=0) | **target** | **achieved (ordinary)** | achieved (total) |
|---|---|---|---|---|---|---|---|
| cases | +1 | 0.088 / 0.088 | 0.135 | 0.060 | **0.102** | **0.1037** | 0.1199 |
| cases | +2 | 0.122 / 0.123 | 0.159 | 0.067 | **0.125** | **0.1209** | 0.1350 |
| cases | +3 | 0.143 / 0.146 | 0.160 | 0.064 | **0.145** | **0.1427** | 0.1545 |
| cases | +4 | 0.129 / 0.140 | 0.122 | 0.070 | **0.168** | **0.1689** | 0.1788 |
| deaths | +1 | 0.121 / 0.121 | 0.155 | 0.100 | **0.122** | **0.1252** | 0.1722 |
| deaths | +2 | 0.157 / 0.157 | 0.188 | 0.107 | **0.148** | **0.1414** | 0.1831 |
| deaths | +3 | 0.182 / 0.182 | 0.193 | 0.104 | **0.168** | **0.1633** | 0.2002 |
| deaths | +4 | 0.147 / 0.151 | 0.157 | 0.067 | **0.190** | **0.1914** | 0.2232 |

The targets track the realised profile with a cushion of about 1.15–1.3× at +1 and +2, are
smoothed so the fan grows monotonically (the realised +4 cells are n = 5 and sit *below* +3,
which no credible fan can do), and sit well inside the 62-origin backtest spread at +1 to +3.
Deaths are targeted **13–20 % wider** than cases at every horizon because the realised deaths
errors are **14–38 % larger** than the case errors at the same horizon. The script asserts achieved-vs-target within **0.014** at all
eight cells; the largest miss is 0.0066.

Net effect on the published bands, at the one horizon the two runs share in structure (+4 new
cases): the 90 % ratio falls from **2.31 to 1.79**.

### 10.4 What changed as a result

1. **`W_LAB` 0.06 → 0.00** (§5.5): the read reverses sign with block length, and it misled the
   previous run.
2. **`W_BASE` 0.42 → 0.66**, `G_CASES` −1.757 → **−0.497 %/week**: the trend evidence weakened
   (the three-week aggregate decline shrank from −5.8 % to −4.3 %, the four- and five-week slopes
   turned positive) and the backtest favours flatness in a plateau.
3. **The level and the projection now use the same trend** (`DETREND_MUL = G_CASES / G_WK_C =
   0.400`), removing an inconsistency in the 2026-11-24 run.
4. **ψ drift is estimated directly and shrunk** (`PSI_SHRINK = 0.50`, +0.551 %/week) instead of
   being read off the difference of two blends (+1.470 %/week last run). The direct estimate is
   less than half as large and comes with its own standard error.
5. **The whole fan is narrowed**, not just the tails: `SD_OFFSET` 0.032 → 0.026, `SD_RW`
   0.062 → 0.047, `SD_REPORT` 0.078 → 0.045, `G_REGIME` 0.058 → 0.028, `PSI_WALK` 0.030 → 0.070
   (deaths needed *more* per-window ψ innovation and *less* of everything else), targeted on the
   measured error profile.
6. **`P_HARM` 0.06 → 0.05**, **`P_BACKLOG` 0.04 → 0.035** on a longer clean run.
7. **The pre-anchor kernel input returns to half raw reported days** (§6.3), because this run's
   tail is internally consistent where the previous run's was not.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **200 000 Monte-Carlo paths**, each drawing a full daily
intensity over days 1–28, summing it over the four windows, converting to deaths through the
same day-by-day lag kernel and accumulating. `cumulative = anchor + Σ new` holds on **every
path**, so the `new` and `cumulative` rows are marginals of one object and the dependence between
horizons is explicit, not imposed afterwards.

**Dependence structure**

* a **persistent per-path rate offset** (`SD_OFFSET = 0.026`) entering the log-rate as
  `ε₀ · t/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW = 0.047`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from day 8, entering as
  `g_regime · (t − 7)/7` — a common factor across +2…+4 only, and a source of fanning at +3/+4;
* a **per-window publication shock** (`SD_REPORT = 0.045`) and **gamma-Poisson reporting noise**
  (`NB_CASES = 245`, `NB_DEATHS = 293`) — independent across windows;
* **ψ shocks**: one persistent per path (`PSI_SPREAD = 0.018`) plus a fresh step per window
  (`PSI_WALK = 0.070`), so deaths inherit all of the case-path dependence and add their own;
* the **backlog** event, drawn independently per window so it can recur, and the
  **harmonisation** event, drawn once per path and landing in exactly one window — the latter
  creates mild negative dependence between the `new deaths` rows and positive, absorbing
  dependence between the `cumulative deaths` rows.

**Where the magnitudes come from**

| term | value | scaled against |
|---|---|---|
| `NB_CASES` 245 | weekly CV 7.9 % at μ=462 | the quasi-Poisson dispersion of the daily GLM is 2.96, implying a weekly CV of √(2.96/462) = 8.0 %; independently, the week-on-week log change of the weekly totals has sd 0.111 over the last ten changes, i.e. 0.111/√2 = 0.078 per week if the rate were constant |
| `NB_DEATHS` 293 | weekly CV 8.7 % at μ=242 | the deaths week-on-week log change has sd 0.122, i.e. 0.087 per week — deaths are genuinely lumpier than cases, which is why they get their own value |
| `SD_REPORT` 0.045 | one per window | the publication calendar in §3.1 |
| `SD_OFFSET` 0.026, `SD_RW` 0.047 | — | chosen jointly so that the simulated ordinary-branch sd lands on the §10.3 targets at +1 and +4; the offset dominates at +3/+4, the walk at +1/+2 |
| `P_CONTROL` / `P_EXPANSION` / `G_REGIME` | 0.27 / 0.27 / 0.028 | symmetric because the evidence pulls both ways (§7); ±2.8 %/week sustained for three weeks is a swing this series has made more than once |
| `PSI_SPREAD` / `PSI_WALK` | 0.018 / 0.070 | the weekly log-sd of the death/case ratio over 12 weeks is **0.061**; `PSI_WALK` sits just above it, which is also what the realised deaths error profile demands |
| `P_BACKLOG`, `BACKLOG_MED`, `BACKLOG_LSD`, `BACKLOG_DFRAC` | 0.035/wk, 130, 0.65, 0.60 | one event in 28 weeks; the branch's 95th percentile, 378 cases, sits **at** the 2026-07-22 precedent of +369, and that event carried 236/369 = 0.64 deaths per case |
| `P_HARM`, `HARM_MED`, `HARM_LSD` | 0.05 over 28 d, 300, 0.50 | §1.3 |

### 11.1 Why the regime mixture is symmetric

**Down:** the three-week aggregate is still falling (−4.3 % cases, −3.2 % deaths); Ituri's
Mandima, Bunia and Rwampara are falling and Ituri's bed occupancy is 34–36 %; Ituri's safe-burial
completion rose from 64 % to 81 % across the week; all 15 Ituri laboratories were functional on
28 November.
**Up:** CDC's assessment judges Scenario C most likely with *no* indicator matching rapid
control; the national contact-follow-up rate fell four days running to 74 %; a point of control
was destroyed in a strike and two more are closed for insecurity; about 4 000 war-displaced
people are arriving in Bunia from an affected health zone; the week that just ended was the
highest in five; North Kivu — the higher-lethality province — keeps gaining share.
Neither side is strong enough to tilt the median, so `P_CONTROL = P_EXPANSION = 0.27` and the
mixture **widens without moving the median**.

### 11.2 How the width changes across horizons, and why

* **+1 is the tightest** (ratio 1.44 for cases, against 1.64 for the 2026-11-24 run's +1) for
  three reasons: this window is 7 days rather than 9; only one week of rate error has
  accumulated; the regime mixture has not activated; and two of the seven days have already
  elapsed. In rates, `lo90` = 55.4 cases/day is −19 % on the anchor week and `hi90` = 79.9 is
  +17 %.
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen faster**, because the persistent offset and the regime shift both compound
  linearly in the exponent. At +4 the 5th and 95th percentiles correspond to −7.3 %/week and
  +7.2 %/week sustained for four weeks.
* **The right tail is fatter than the left** at every horizon (e.g. +4 cases: median − lo90 =
  113, hi90 − median = 158). That is lognormal geometry plus the backlog term, not an extra
  assumption.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 1.98 against 1.79)
  because ψ carries its own two shock terms, because the realised deaths error is 14–38 % larger than
  the realised case error at the same horizon, *and* because the death rows carry the
  harmonisation branch. At +1, `hi90` = 309 is already above where the ordinary branch ends; a
  reader confident the harmonisation will never be reinstated should re-run with `P_HARM=0`,
  which moves the +4 cumulative death median by **−7** and trims the right tail.
* **Cumulative bands are much tighter in relative terms** (cases at +4: −2.0 % / +2.5 %) because
  12 366 of the total is already known. Cumulative quantiles are *not* sums of the `new`
  quantiles: they are marginal quantiles of the accumulated paths. Only at `+1` does the identity
  hold at every quantile, and the script imposes it exactly.

---

## 12. Sensitivity of the published medians to every judgement call

Effect on the **+4 cumulative median** (baseline 14 221 cases, 7 069 deaths; 120 000 paths, so
differences below ~10 are simulation noise). Re-run the script with the stated override to
reproduce each line.

| change | `G_CASES` %/wk | +4 cum cases | +4 cum deaths |
|---|---|---|---|
| **published run** | **−0.497** | **14 221** | **7 069** |
| `W_GLM=0 W_WK=0 W_3WK=0` — pure persistence, weight to `W_BASE` | 0.000 | +28 (+0.20 %) | +17 (+0.24 %) |
| `W_GLM=0 W_WK=0` — drop both series-slope estimators | −0.176 | +18 (+0.13 %) | +11 (+0.16 %) |
| `W_GLM=0.42 W_WK=0.24 W_3WK=0.36` — triple the trend weights | −1.492 | −55 (−0.39 %) | −33 (−0.47 %) |
| `W_LAB=0.06` — reinstate the dropped testing read at last run's weight | −0.797 | −17 (−0.12 %) | −10 (−0.14 %) |
| `W_LAB=0.20` — the testing read given a large weight | −1.496 | −55 (−0.39 %) | −33 (−0.47 %) |
| `PHI=0.999` — no trend damping | −0.497 | −4 (−0.03 %) | +1 (+0.01 %) |
| `PHI=0.70` — harder damping | −0.497 | +3 (+0.02 %) | 0 (0.00 %) |
| `LEVEL_HALFLIFE=1.0` — shorter level memory | −0.497 | +10 (+0.07 %) | +6 (+0.08 %) |
| `LEVEL_HALFLIFE=3.0` — longer level memory | −0.497 | −3 (−0.02 %) | −2 (−0.03 %) |
| `LEVEL_NWK=4` — four-week level window | −0.264 | +5 (+0.04 %) | +3 (+0.04 %) |
| `LEVEL_NWK=8` — eight-week level window | −0.449 | +3 (+0.02 %) | +11 (+0.16 %) |
| **`PSI_SHRINK=0.0`** — no ψ drift | −0.497 | 0 | **−9 (−0.13 %)** |
| **`PSI_SHRINK=1.0`** — full measured ψ drift | −0.497 | 0 | **+9 (+0.13 %)** |
| **`PSI_NWK=6`** — ψ slope measured over 6 weeks (−0.49 %/wk) | −0.497 | 0 | **−13 (−0.18 %)** |
| `PREANCHOR_RAW_W=0.0` — kernel fed the smoothed level only | −0.497 | 0 | +2 (+0.03 %) |
| `PREANCHOR_RAW_W=1.0` — kernel fed the raw reported days only | −0.497 | 0 | −1 (−0.01 %) |
| `P_HARM=0.0` — no harmonisation branch | −0.497 | −1 (−0.01 %) | −7 (−0.10 %) |
| `P_BACKLOG=0.0` — no backlog branch | −0.497 | −19 (−0.13 %) | −12 (−0.17 %) |
| `G_REGIME=0.0` — no regime mixture | −0.497 | 0 | 0 |
| `G_REGIME=0.058` — the 2026-11-24 value | −0.497 | +1 (+0.01 %) | +1 (+0.01 %) |

**The central path is robust.** No single judgement call moves the +4 cumulative case median by
as much as **0.4 %** or the death median by as much as **0.5 %**. The largest movers are the two
that are deliberately disciplined — the trend weight and the dropped testing read — and both
would push the forecast *down*, not up.

Width parameters are listed separately in section P of the script: `G_REGIME` → 0 removes the
regime mixture, `P_HARM` → 0 the harmonisation branch, `P_BACKLOG` → 0 the backlog branch, and
`SD_OFFSET`, `SD_RW`, `SD_REPORT`, `PSI_SPREAD`, `PSI_WALK` scale the fan and are pinned by the
achieved-vs-target table in §10.3.

---

## 13. Where the data were too thin for a defensible forecast

* **The sign of the trend.** This is the central irreducible uncertainty. Four-week and
  five-week slopes are positive, six- and eight-week slopes negative, ten-week positive,
  twelve-week negative; the 28-day GLM is positive and the 42-day negative. CDC CFA's own
  assessment records the growth rate as "not clearly declining or increasing" and calls it the
  key uncertainty. The forecast resolves this by weighting persistence at 0.66 and letting the
  remaining 0.34 carry a −1.2 to −1.6 %/week signal, damped. A reader who believes the plateau is
  about to break in either direction will find the relevant quantile in the +3/+4 rows rather
  than in the median.
* **The testing denominator.** Dropped entirely this run (§5.5). The national sample count swings
  from 369 to 753 a day inside one week and mixes new suspects, control re-samples and
  post-mortem swabs in proportions that are reported only sporadically and only for some
  provinces. A clean, stratified positivity series restricted to new samples from living suspects
  would be the single most valuable addition to this forecast; it does not exist in the
  repository.
* **The provincial split.** South Kivu was absent from the alert and contact tables again on
  2026-11-27; Sud-Ubangi transmitted no contact data on 27, 28 or 29 November; only 3 of
  Haut-Uélé's 13 laboratories functioned on 25 and 29 November. A bottom-up provincial forecast is
  not defensible on this reporting and is not attempted (§5.7).
* **ψ.** The drift is +1.10 %/week over 10 weeks but −0.49 %/week over 6, and the 10-week estimate
  is ~1.5 standard errors from zero. Halving it is a disciplined guess, not a measurement; the
  sensitivity table bounds it.
* **The harmonisation.** Whether and when the reference series adopts the +314-death Ituri track
  is a reporting decision, not an epidemiological quantity. It is a 5 % branch — a guess
  disciplined by six clean weeks, not a measurement.
* **The displaced population arriving in Bunia.** About 4 000 people from the affected Nizi
  health zone concentrating in the provincial capital is exactly the kind of event that could
  break the plateau upward inside four weeks. There is no basis in the repository for quantifying
  it, so it enters only through `P_EXPANSION`.
* **Anything beyond 28 days.** The external rolling-origin evaluation of this outbreak stopped at
  21 days and judged 28-day forecasts untestable. The `+4` row is published because the contract
  asks for it, with the widest band of the four.

---

## 14. Self-check

* Ordering holds on all 16 rows (`lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi90`) and every value is a
  non-negative integer — asserted in the script and re-verified by an independent script against
  the written file.
* `new` covers **7 days** at every horizon, the anchor being a Sunday: +1 = 2026-11-30 … 12-06,
  +2 = 12-07 … 12-13, +3 = 12-14 … 12-20, +4 = 12-21 … 12-27.
* Cumulative quantiles are ≥ anchor (12 366 / 6 082) and non-decreasing across horizons at every
  quantile; `+1` cumulative = anchor + `+1` new at **every** quantile, imposed exactly.
* 16 rows; header byte-identical to `forecasts/numbers/2026-11-24_full.csv`; `country` = `DRC`;
  `days_from_anchor` ∈ {7, 14, 21, 28} and consistent with the dates; horizons are the first four
  Sundays strictly after 2026-12-01.
* Every CSV value is produced by `reasoning/code/2026-12-01_numbers_model.py`; the central path is
  reproduced in §8 and the blends in §5 and §6.
* Every current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or to the
  repository's own JSON summaries; every web input is cited in §1.2 with its URL and the date it
  was checked.
* 118 self-checks run inside the script, 0 failed. Two consecutive runs write a byte-identical
  CSV (md5 `a60e730f992314cd0bd5605d0ad3f574`).

**This forecasts reported counts only** — not curve-shape change, not spillover, not
under-ascertainment.
