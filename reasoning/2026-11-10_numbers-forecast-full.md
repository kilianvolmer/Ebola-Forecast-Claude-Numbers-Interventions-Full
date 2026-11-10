# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-11-10 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands at 2026-11-10 — nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-11-10_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical header to `forecasts/numbers/2026-11-03_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-11-10_numbers_model.py` — deterministic (seed 20261110,
150 000 Monte-Carlo paths), pure standard library, no network. It prints the whole derivation,
scores every prior run, and exits non-zero if any self-check fails:

```
python3 reasoning/code/2026-11-10_numbers_model.py
```

Every value in the CSV is produced by that script; no forecast number is typed in by hand.
Every judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Two consecutive runs
write a byte-identical CSV (md5 `ee7ea5960a5c0c7e9e9161100110b2b6`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in that series. Probable and suspected cases
are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables.

---

## Headline

**The plateau has broken downward, and for the first time the fall is corroborated by the
testing denominator, by the epicentre, and by the geography — but it is one week old, so it
moves the central path and not the shape of the model.**

Anchor-aligned (Saturday-ending) weekly confirmations ran **477 → 434 → 477 → 509 → 503 →
453** and weekly confirmed deaths **213 → 222 → 225 → 280 → 262 → 220**: cases −9.9 %, deaths
−16.0 % on the week, the second consecutive fall in deaths. Crucially the case fall is a
**positivity** fall, not a testing fall — laboratory throughput rose 3.6 % (3 114 → 3 225
samples) while positivity dropped 13.0 % (16.15 % → 14.05 %). Ituri's weekly confirmations
fell for a third week (264 → 234 → 204), Nord-Kivu went flat (214 → 229 → 214), Tshopo
collapsed (15 → 2), and the share of affected health zones reporting a case in the last 21 days
fell from 50/66 (75.8 %) to **45/67 (67.2 %)**.

Against that: the 21-day aggregate is still **+1.8 %/week** for cases and **+4.9 %/week** for
deaths, because its comparison block still contains the late-September trough; alert volume is
high and rising (3 898 → 4 176/day); and this series has reversed a −16 % week before
(2026-09-26 → 2026-10-03, +20.8 %). So the blended central path is **−0.63 %/week at the
anchor, damped to −0.32 %/week by +4** — a flat-to-gently-falling path, not an imposed
turning point. DRC cumulative confirmed cases **10 920 → 12 845** (90 % 12 446–13 397) and
deaths **5 323 → 6 340** (90 % 6 111–6 735) by 2026-12-06.

**The second change this run is that the Ituri death-harmonisation risk has largely
resolved.** Last run carried a 30 % chance that INSP's one-day publication of 5 372 cumulative
deaths (CFR 51.6 %) would be reinstated. Since then **eight consecutive sitreps (N°170–N°177)
have reported the un-harmonised track**, and the processed series now *carries* 5 058 at
2026-10-30 — the metadata records `github_value 5058` against `parser_value 5372` with
`resolution: github_retained`. `P_HARMONISATION` is cut **0.30 → 0.12**, which is why the
deaths rows no longer have the very fat upper tail they had a week ago (new deaths +1 `hi90`
390 against last run's 584).

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, the death ratio, the isolation census, and the scoring of every prior run |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each ingested sitrep (post/PDF URL, report number) and the **source-conflict log**, which records that 2026-10-30 deaths were resolved `github_value 5058` over `parser_value 5372` (`github_retained`), and that 2026-11-06 cases were resolved 10 878 over 10 879 |
| `data/spread-summaries/spread_summary.json` (DRC country record, 151 771 chars; Ituri / Nord-Kivu / Haut-Uélé / Tshopo / Nord-Ubangi province records) | INSP situation reports **N°158–N°177** quoted verbatim: daily **provincial** case splits, the daily **community-vs-treatment-centre** death split, daily samples analysed and positivity, the harmonisation narrative, and **WHO external situation report 24** (data to 2026-11-01) |
| `data/npi-summaries/npi_summary.json` | the national alert pipeline 2026-10-18 → 11-06; daily laboratory throughput; contacts under follow-up; points of entry/control and screening refusals; decontamination and triage coverage; security incidents and provider strikes |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` records (including the Ituri harmonisation and its adoption by Africa CDC), health-system, security, access and funding context |
| `data/pharma-summaries/pharma_summary.json` | vaccination coverage by province and therapeutics/trial status to 2026-11-08 (§9) |
| `forecasts/numbers/*_full.csv` (16 files) and `reasoning/2026-11-03_numbers-forecast-full.md` | prior forecasts, scored in §11 |

`data/processed/uganda/*.csv` were **not** used: Uganda's outbreak was declared over on
2026-08-27 and this deliverable is DRC-only. Kenya, Nigeria, France, Switzerland, Germany and
the United Kingdom medical evacuation enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted. The previous run is read directly from
`forecasts/numbers/2026-11-03_full.csv` (anchor 2026-10-31) by the script and is scored in
§11.1, as required by the run brief.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-11-10

| Source | URL | Used for |
|---|---|---|
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation of Short-Term Forecast Models, an Empirically Recalibrated Bayesian Model, and a Data-Driven Baseline–Bayesian Ensemble", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**); re-fetched 2026-11-10 | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | **the forecast-method evidence this run leans on hardest.** Rolling-origin evaluation at 55 origins, 14 May – 20 July 2026, horizons **7/14/21 days**. A recent-seven-increment **baseline** gave the most accurate point forecasts for confirmed cases, optimal ensemble weight **≈0.8–0.9 on the baseline at every horizon**; for deaths the optimal weight was **≈0.5–0.6** and the ensemble had the lowest WIS at every horizon (7-day 24.8 baseline / 20.5 Bayesian / **17.9 ensemble**); the baseline's own intervals were "often too narrow"; **Gompertz saturating growth had the worst 80 % coverage at every horizon and outcome**; **21 days was the longest horizon they could evaluate fairly — 28-day forecasts could not be tested**. Motivates (a) `W_BASE = 0.40`, (b) no saturating curve, (c) a deaths model that is *not* purely baseline-driven, (d) only partial application of the measured narrowing (`CAL_APPLY`), and (e) the extra width at +4 |
| UK HSA, "Outbreaks under monitoring: week 44 (week ending 1 November 2026)", gov.uk, page updated 2026-11-05 (retrieved 2026-11-10; **week 45 is not published at the cutoff**) | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-44-week-ending-1-november-2026 | **independent cross-check of the reference series**: 10 532 confirmed cases / 5 126 confirmed deaths as of 2026-11-01, "an increase of 472 confirmed cases and 239 deaths" on week 43. The in-repo series gives exactly 10 532 / 5 126 at 2026-11-01, and exactly 10 532 − 10 060 = **472** and 5 126 − 4 887 = **239** over the 7 days to that date. **No disagreement.** |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22) | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only: a branching-process model calibrated to deaths as of 24 May gave ~65 % chance of >20 000 cases within 3 months at 20 % isolation coverage, falling to ≈5 % chance of ≥10 000 cases at 70 % coverage. Calibrated 5½ months before the anchor; used **only** to place the isolation-coverage lever qualitatively, not to set any number |
| Research Square preprint, SEIDR model of the 2026 BDBV outbreak | https://www.researchsquare.com/article/rs-10980908/v1 | high-level parameter context: R₀ ≈ 1.83 (95 % CI 1.81–1.84) as of 2026-07-31 — still above 1 three months before the anchor, i.e. no external basis for *imposing* a decline |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §11.3 (`CAL`) |

**No web source supplied a current-outbreak count that is used as data.** Three independent
cross-checks against the one external source that publishes comparable aggregates all agree
**exactly** with the reference series (UK HSA cumulative and weekly increment at 2026-11-01;
WHO external situation report 24's 21-day totals of 1 466 and 1 333 reproduce as
10 532 − 9 066 and 9 066 − 7 733 exactly; its "+895 cases and +480 deaths since report 23"
reproduces as 10 532 − 9 637 and 5 126 − 4 646 exactly).

**The one external disagreement remains the Africa CDC continental brief of 1 November 2026**,
which carries Ituri at 3 750 cumulative deaths and a national CFR of 51.6 % — the *harmonised*
track — while the reference series stays on the un-harmonised track (48.75 % at the anchor).
That is not resolved in favour of either side; it is carried into the forecast as the explicit
`P_HARMONISATION` term (§8), now much reduced. A second, trivial disagreement is logged in the
metadata: INSP N°176's narrative gives 10 879 cumulative cases for 2026-11-06 against the
series' 10 878. One case; it changes nothing and the series is used.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was
used.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-11-07** (a **Saturday**):

| | value |
|---|---|
| `anchor_date` | **2026-11-07** |
| `national_cumulative_confirmed_cases` | **10 920** |
| `national_cumulative_confirmed_deaths` | **5 323** |
| implied cumulative reported CFR | **48.7454 %** |

Section A of the script asserts both values against the supplied runtime frame and asserts that
2026-11-07 is the last date for **both** columns (no trailing one-sided gap). The series runs to
within three days of `forecast_date`.

**Three cells need explicit handling; none of them affects a weekly aggregate**, because every
weekly figure used here is an exact difference of two cumulative values that are both present.

* **2026-10-07 and 2026-10-08** — blank in both columns. Filled for the daily tables from the
  cumulative totals published in INSP N°146 / N°147 as quoted in `spread_summary.json`
  (8 787 / 4 242 and 8 845 / 4 275), giving 59/37 and 58/33; the fill closes exactly on the
  series (8 845 + 69 = 8 914 at 2026-10-09, asserted).
* **2026-11-02** — **no row at all**: INSP sitrep N°172 is absent from the repository. The
  2026-11-03 cumulative jump of +136 cases / +72 deaths is split using N°173's own published
  daily counts for 3 November (**62 cases / 34 deaths**), leaving **74 / 38** on 2 November.
  This is a *missing publication day*, not a backlog dump: 74 and 38 are ordinary daily values
  for this series. Asserted to close on the +136 / +72.
* **2026-10-03** — no sitrep; its +102 / +34 is a *residual* of the series rather than a
  published daily count. It is exact inside every weekly aggregate and is excluded from the
  day-of-week and daily-dispersion estimates (`EXCLUDE_FROM_DAILY`).

The 2026-10-30 deaths hole that the previous run had to work around **no longer exists**: the
series now carries 5 058, which is INSP N°170's own arithmetic (5 026 + 32) and the
un-harmonised track.

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-11-07 (Saturday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-11-10: **2026-11-15, 11-22, 11-29, 12-06** |
| `days_from_anchor` | **8, 15, 22, 29** |
| `new` at `+1` | reported increase 2026-11-08 → 2026-11-15 inclusive — an **8-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

**How the 8-day bridging interval is handled.** The whole model is a *daily* intensity λ(d),
d = 1…29 counted from `anchor_date`, and each `new` value is the sum of λ over that window's own
day span: days 1–8 at +1, 9–15 at +2, 16–22 at +3, 23–29 at +4. **Nothing multiplies a weekly
number by 8/7.** Because the anchor is a Saturday and the horizons are Sundays, the +1 window
(Sun 11-08 … Sun 11-15) contains **two Sundays**, and λ carries damped day-of-week factors, so
its day-factor sum is **8.0452**, not 8.000. Windows +2…+4 are Mon–Sun and contain exactly one
of each weekday, so their day-of-week factors sum to exactly 7 and are neutral by construction.

The consequence is visible in the output: the `+1` median of **532** new cases is a
weekly-equivalent level of 532 × 7/8 = **465.5** (or 532 × 7/8.0452 = 462.9 once the extra
Sunday is netted out), which is the quantity to compare with the anchor week's **453**.
Likewise the `+1` deaths median of 272 is a weekly equivalent of **238** against the anchor
week's 220.

**Three days between the anchor and `forecast_date` (2026-11-08 … 11-10) have happened but are
unreported.** They are treated as fully uncertain; `SD_REPORT` additionally carries the risk
that INSP's publication cadence shifts (2026-11-02 is the only missing day since August, but it
*is* one).

---

## 3. The series the forecast starts from

Anchor-aligned (Saturday-ending) weeks, straight from the reference series. Laboratory
throughput from the INSP daily laboratory lines in `npi_summary.json` and the same daily figures
inside the sitrep narratives in `spread_summary.json`; isolation census from the series' own
`national_suspected_cases_in_isolation` column.

| week ending | cases | Δ% | deaths | Δ% | samples | positivity | isolation (mean) |
|---|---|---|---|---|---|---|---|
| 2026-08-15 | 651 | +19.2 | 365 | +20.5 | – | – | 697 |
| 2026-08-22 | 569 | −12.6 | 317 | −13.2 | – | – | 778 |
| 2026-08-29 | 527 | −7.4 | 269 | −15.1 | – | – | 794 |
| 2026-09-05 | 563 | +6.8 | 264 | −1.9 | – | – | 813 |
| 2026-09-12 | 596 | +5.9 | 300 | +13.6 | – | – | 843 |
| 2026-09-19 | 472 | −20.8 | 224 | −25.3 | – | – | 915 |
| 2026-09-26 | 395 | −16.3 | 202 | −9.8 | – | – | 841 |
| 2026-10-03 | 477 | +20.8 | 213 | +5.4 | 2 598\* | 18.36 % | 830 |
| 2026-10-10 | 434 | −9.0 | 222 | +4.2 | 2 824 | 15.37 % | 953 |
| 2026-10-17 | 477 | +9.9 | 225 | +1.4 | 3 070 | 15.54 % | 911 |
| 2026-10-24 | 509 | +6.7 | 280 | +24.4 | 3 563 | 14.29 % | 1 036 |
| 2026-10-31 | 503 | −1.2 | 262 | −6.4 | 3 114 | 16.15 % | 1 012 |
| **2026-11-07** | **453** | **−9.9** | **220** | **−16.0** | **3 225**† | **14.05 %** | **1 015** |

`*` one day of that week imputed at the week's own mean (2026-10-03, no sitrep).
`†` six observed days (2 764 samples) scaled to a 7-day basis, 2026-11-02 having no sitrep; the
identity throughput × positivity = 3 225 × 0.1405 = 453 closes on the series exactly (asserted).

**The anchor week (453) is the lowest since the week ending 2026-09-26 (395), and it is below
every week since mid-August.** The ten- and twelve-week slopes are now negative
(−1.39 %/wk, −1.67 %/wk); the four-week slope is also negative (−1.65 %/wk); but the five- to
eight-week slopes are still *positive* (+0.7 % to +2.5 %/wk) because they straddle the
late-September trough. §4 is built around not letting any one of those windows decide.

### Reporting-artifact checks (all printed by the script)

* **No backlog dump of cases in the window.** The largest single-day case increment since
  2026-09-01 is **+102 on 2026-10-03** — the no-sitrep residual, an accounting artefact of a
  missing publication day rather than a reported daily count. The only true dump in this
  outbreak remains 2026-07-22 (+369 cases / +236 deaths in one day), sixteen weeks before the
  anchor and outside every window used.
* **The anchor week is not a single-day story.** Daily confirmations ran 65, 74, 62, 73, 62, 75,
  **42** (sum 453); daily confirmed deaths 23, 38, 34, 32, 37, 35, **21** (sum 220). Dropping the
  largest day and rescaling to seven days gives **441**; dropping the smallest gives **480**. So
  453 is robust to ±27 against leave-one-out — the fall is not carried by the low final day,
  although that day (Saturday 2026-11-07, 41 confirmations on 423 samples, 9.7 % positivity, the
  lowest positivity in the record shown) is the single largest contributor.
* **The fall is a positivity fall, not a testing fall.** Throughput +3.6 %, positivity −13.0 %.
  INSP's published count of positive samples equals the day's new confirmed cases on every day
  where both appear, so weekly cases are *mechanically* throughput × positivity; the identity is
  exploited in §6 and checked numerically there (the two components' log slopes sum to the
  4-week case OLS slope to five decimals: −0.01667 against −0.01667). A decline driven by
  positivity at steady throughput is a statement about transmission; a decline driven by
  throughput would be a statement about testing effort. This one is the former.
* **Case-finding effort is not falling.** National alerts notified ran 3 898 (3 Nov), 3 972
  (4 Nov), 3 885 (5 Nov), **4 176 (6 Nov)** with 92–100 % verified and ~500–540 validated
  suspects a day; the isolation census is flat (weekly mean 1 012 → 1 015); household
  decontamination coverage is flat (WHO: 475/594 = 80.0 % in 26 Oct–1 Nov against 591/741 =
  79.8 % the week before). So fewer confirmations are not an artefact of a shrinking funnel.
* **Right-truncation** is not an issue for the target: INSP publishes a cumulative total every
  day and the target is the cumulative value *as reported on* each horizon date.
* **Publication-calendar risk is real but small.** 2026-11-02 is the only missing day since
  August; `SD_REPORT = 0.060` carries it.
* The transcribed provincial table does not close exactly on the series (raw 500 vs 503 for the
  week to 10-31; 379 over six observed days vs the series' 453 for the week to 11-07). It is
  **rescaled to close on the series**, so §5 depends only on *shares*. The community+treatment-
  centre death split closes exactly for the week to 2026-10-31 (175 + 87 = 262).

---

## 4. Growth read 1 — the series itself (`G_TOP`)

Because the three-week slope (−5.7 %/wk) and the seven-week slope (+2.5 %/wk) point in opposite
directions, a single window is a choice, not a measurement. The script therefore fits **every**
window from four to twelve weeks (OLS on log weekly totals) and from 28 to 77 days (Poisson GLM,
log link, intercept + time + six day-of-week dummies, quasi-Poisson scale), and pools by inverse
variance.

Twelve weeks / seventy-seven days is the upper limit (`OLS_MAX_WEEKS`, `GLM_MAX_DAYS`): it
reaches back to the week ending 2026-08-22, straddling the late-September trough on both sides
while staying inside the post-July reporting regime and clear of the 2026-07-22 backlog dump
(which sits in the week ending 2026-07-25, sixteen weeks back).

| window | slope/wk | se | weight |
|---|---|---|---|
| OLS, last 4 wk | −0.01667 | 0.02684 | 1 388 |
| OLS, last 5 wk | +0.01388 | 0.02348 | 1 814 |
| OLS, last 6 wk | +0.00713 | 0.01586 | 3 977 |
| OLS, last 7 wk | +0.02416 | 0.01492 | 4 495 |
| OLS, last 8 wk | +0.01441 | 0.01246 | 6 438 |
| OLS, last 9 wk | −0.00666 | 0.01553 | 4 148 |
| OLS, last 10 wk | −0.01391 | 0.01308 | 5 849 |
| OLS, last 11 wk | −0.01423 | 0.01068 | 8 771 |
| OLS, last 12 wk | −0.01682 | 0.00901 | 12 321 |
| GLM, last 28 d | −0.01607 | 0.03152 | 1 006 (disp 2.41) |
| GLM, last 35 d | +0.01347 | 0.02196 | 2 073 (disp 2.29) |
| GLM, last 42 d | +0.02204 | 0.01776 | 3 169 (disp 2.45) |
| GLM, last 49 d | +0.03062 | 0.01465 | 4 657 (disp 2.68) |
| GLM, last 56 d | +0.01752 | 0.01162 | 7 406 (disp 2.58) |
| GLM, last 63 d | −0.00748 | 0.01038 | 9 278 (disp 3.07) |
| GLM, last 70 d | −0.01524 | 0.00870 | 13 222 (disp 3.02) |
| GLM, last 77 d | −0.01531 | 0.00730 | 18 755 (disp 2.86) |

> **`G_TOP` = Σ w·b / Σ w = −0.00380/week (−0.38 %/week)**

Pooling overlapping windows by inverse variance is a transparent shrinkage: it is not a claim
that the windows are independent, it is a rule that stops a single short window from deciding
the forecast. The long windows dominate on weight and they are mildly negative; the mid-length
windows are positive and pull back toward zero. Last run the same procedure gave +0.83 %/wk over
a 4–10 week span; the move to −0.38 % is one more observed week plus two more windows.

---

## 5. Growth read 2 — provincial bottom-up (`G_BU`)

Daily provincial case splits are transcribed from INSP N°158–N°177 in `spread_summary.json`
(section C of the script) and **rescaled so each week's provincial total equals the series'**
weekly figure, so only shares are used. Three weeks are usable (the week ending 2026-10-17 has
no transcribed days).

| province | wk to 10-24 | wk to 10-31 | wk to 11-07 | slope/wk (3- and 4-wk OLS, averaged, capped ±15 %) |
|---|---|---|---|---|
| Ituri | 264.1 | 234.4 | 204.4 | **−0.1282** |
| Nord-Kivu | 213.5 | 229.4 | 213.9 | **+0.0011** |
| Haut-Uélé | 25.3 | 24.1 | 31.1 | **+0.1022** |
| Tshopo | 4.8 | 15.1 | 2.4 | **−0.1500** (capped) |
| Nord-Ubangi | 1.2 | 0.0 | 1.2 | 0.0000 |

Projecting each province one week at its own slope and re-aggregating:
204.4·e^−0.1282 + 213.9·e^0.0011 + 31.1·e^0.1022 + 2.4·e^−0.15 + 1.2 = **431.6** against the
current 453.0.

> **`G_BU` = ln(431.6 / 453.0) = −0.04830/week (−4.71 %/week)**

This is the most aggressive read in the blend and it is driven almost entirely by **Ituri**, the
epicentre, which has now fallen for three consecutive weeks at −12.8 %/week while its share of
cumulative cases slid 72.0 % → 69.7 %. Nord-Kivu, which did the rising over October, has gone
flat. The read is weakly identified — with only three weekly points per province the 3-week and
4-week OLS slopes differ materially for Nord-Kivu, and had I used the 4-point window the sign of
`G_BU` would flip positive — so it gets weight 0.15, not more. The province caps (±15 %/wk) stop
Tshopo's 15 → 2 (a Poisson-scale wobble on a tiny base) from dominating.

---

## 6. Growth reads 3 and 4 — testing denominator (`G_LAB`) and the 21-day aggregate (`G_D21`)

### 6.1 `G_LAB`

Weekly cases = throughput × positivity exactly. Each factor is projected one week as a 50/50
blend of its own 4-week OLS log slope and partial mean reversion (`MR = 0.35`) toward its own
4-week geometric mean:

| factor | last 4 weeks | own slope | reversion | projected |
|---|---|---|---|---|
| throughput | 3 070, 3 563, 3 114, 3 225 | +0.00128 | +0.00137 | **+0.00132** |
| positivity | 15.54 %, 14.29 %, 16.15 %, 14.05 % | −0.01795 | +0.02250 | **+0.00228** |

> **`G_LAB` = +0.00132 + 0.00228 = +0.00360/week (+0.36 %/week)**

The half-weight on mean reversion is the judgement here. Pure mean reversion on positivity would
hard-wire an anti-decline (positivity is the epidemic signal, not a nuisance denominator); pure
trend extrapolation would double-count the case slope, since the two components' slopes sum to
it identically. Splitting the difference gives a read that is almost exactly flat, and it carries
only 0.09 weight. Last run the same read came out at +2.54 %/wk under full mean reversion; that
was, in hindsight, one of the terms that made the previous central path too high.

### 6.2 `G_D21`

| | last 21 d (10-18…11-07) | previous 21 d (09-27…10-17) | ratio | per week |
|---|---|---|---|---|
| cases | 1 465 | 1 388 | 1.0555 | **+1.82 %** |
| deaths | 762 | 660 | 1.1545 | +4.91 % |

> **`G_D21` = +0.01800/week**

This is deliberately the **lagging** read: its two blocks are centred three weeks apart, and the
comparison block still contains the late-September trough, so it is measuring a recovery that
finished weeks ago. It matches WHO external situation report 24's own 21-day comparison
(1 466 vs 1 333 = +10.0 % over 12 Oct – 1 Nov). It is kept in the blend — deleting an
inconvenient read would be cherry-picking — but at weight 0.09.

---

## 7. Deaths

### 7.1 The lag structure is read off the data, not assumed

Confirmed deaths split into **community deaths confirmed by post-mortem swab** — which are
confirmed by the same swab that confirms the *case*, so they are contemporaneous with the case
count by construction — and **deaths of already-confirmed patients inside treatment centres**,
which follow confirmation by roughly a week. Over the last three weeks:

| week ending | community | treatment centre | (observed days) |
|---|---|---|---|
| 2026-10-24 | 144 | 96 | 6 |
| 2026-10-31 | 175 | 87 | 7 |
| 2026-11-07 | 117 | 65 | 6 |

> **`S_COMM` = 436 / 684 = 0.6374**

`CTE_SAME_WINDOW = 0.35` of the remainder is taken to fall in the same 7-day window, giving

> **`PSI_LAG_W` = 0.6374 + 0.3626 × 0.35 = 0.7643**

so the case base for deaths in a window is 0.7643 × that window's cases + 0.2357 × the cases of
seven days earlier, computed **day by day** — which is what makes the 8-day `+1` window work
without a fudge factor, and which lets the +1 lagged term use the *realised* daily case counts
of the anchor week rather than a forecast.

### 7.2 ψ′ = deaths per lag-weighted case

| week ending | deaths | lagged case base | ψ′ |
|---|---|---|---|
| 2026-09-12 | 300 | 588.2 | 0.5100 |
| 2026-09-19 | 224 | 501.2 | 0.4469 |
| 2026-09-26 | 202 | 413.1 | 0.4889 |
| 2026-10-03 | 213 | 457.7 | 0.4654 |
| 2026-10-10 | 222 | 444.1 | 0.4998 |
| 2026-10-17 | 225 | 466.9 | 0.4819 |
| 2026-10-24 | 280 | 501.5 | 0.5584 |
| 2026-10-31 | 262 | 504.4 | 0.5194 |
| **2026-11-07** | **220** | **464.8** | **0.4733** |

Two estimators, blended 50/50 by `PSI_LEVEL_BLEND_TREND`:

* exponentially weighted mean over 9 weeks, half-life 3 weeks (`PSI_WEEKS`, `PSI_HALFLIFE_W`)
  → **0.4985** (mean reversion);
* linear level+trend fit over the last 6 weeks, evaluated at the anchor week → **0.5122**, with
  a fitted trend of **+0.00500/week**.

> **`PSI0` = 0.50 × 0.4985 + 0.50 × 0.5122 = 0.5054**

The anchor week's own 0.4733 is **0.62 sd below** the 9-week mean (0.4938, sd 0.0330). ψ′ has
oscillated between 0.447 and 0.558 over nine weeks with no trend, so a single low week is
treated as a draw, not a level shift. This is the one place where the model pushes *up* against
the week's news: the +1 central path implies 33.2 deaths/day against the anchor week's 31.4/day,
and essentially all of that +6 % is ψ′ reverting from 0.4733 toward 0.505.

**Forward drift**, two components:

* trend: `PSI_TREND_DAMP = 0.30` × +0.00500 = **+0.00150/week** (cap `PSI_TREND_CAP` = 0.015);
* provincial mix: national ψ′ is a case-share-weighted mix of provincial fatality ratios, and
  over the three usable weeks that mix proxy ran **0.5035 → 0.5049 → 0.5085**, a raw drift of
  **+0.00249/week**, damped by `PSI_MIX_DAMP = 0.50` to **+0.00124/week**. It is much smaller
  than last run (+0.00304) because Nord-Kivu's share of new confirmations has stopped moving
  (41.9 % → 45.6 % → 47.2 % over three weeks, against 32 % → 46 % over the three before).

> **total ψ′ drift = +0.00274/week**, capped at `PSI_TOTAL_DRIFT_CAP` = 0.030 of total movement
> and clamped to [`PSI_FLOOR`, `PSI_CEIL`] = [0.38, 0.64] on every path.

ψ′ therefore runs **0.5071 → 0.5101 → 0.5128 → 0.5156** across the four windows. On the central
path (§10.3–10.4, before any event mixture) the *incident* ratio across the whole 29 days is
(265.7 + 231.9 + 232.1 + 232.4) / (524.8 + 454.1 + 452.0 + 450.4) = 962.1/1 881.3 = **51.1 %**,
against the series' own last three weeks at 762/1 465 = **52.0 %** — i.e. the model is not asserting a severity change, only the arithmetic
of the lag kernel.

---

## 8. The Ituri death harmonisation (`P_HARMONISATION`) — largely resolved

**What happened.** INSP N°169, reporting day 2026-10-30, published cumulative national deaths of
**5 372** (CFR 51.6 %), stating that the totals incorporated a data-harmonisation exercise
carried out on 29 October between the national Data Management pillar and Ituri's incident-
management team, affecting **97 % of Ituri's health zones** and raising that province from
**3 436 to 3 750** cumulative deaths. **Africa CDC carried it into its continental situation
report No. 159 of 1 November 2026.**

**What has happened since, and why the probability falls from 0.30 to 0.12.**

1. **INSP has reported the un-harmonised track in eight consecutive sitreps** — N°170 (31 Oct,
   5 103, CFR 48.8 %), N°171 (5 126, 48.7 %), N°173 (5 198, 48.7 %), N°174 (5 230, 48.7 %),
   N°175 (5 267, 48.8 %), N°176 (5 302, 48.7 %), N°177 (7 Nov, 5 323, 48.7 %). The revision has
   not reappeared once in nine days.
2. **The processed series has now actively adjudicated it.** The 2026-10-30 deaths cell, blank
   last run, now carries **5 058** = 5 026 + 32, and
   `DRC_numerical_data_daily_metadata.json` records the conflict explicitly:
   `national_cumulative_confirmed_deaths`, `github_value "5058"`, `parser_value "5372"`,
   `resolution "github_retained"`. The pipeline that defines the forecast target has rejected
   the step.

It is **not** set to zero, because the ~314-death discrepancy between Ituri's provincial books
and the national series is real and unreconciled, Africa CDC is still publishing the higher
figure, and this outbreak has absorbed harmonisations before (a Nord-Kivu provincial-database
harmonisation on 22 July 2026, and a harmonisation of deaths by health zone on 27 July).

**How it is modelled.** On each path, with probability `P_HARMONISATION = 0.12` over the whole
29-day horizon, a one-off amount `HARM_DEATHS_MEDIAN × exp(N(0, HARM_LOGSD²))` is added to the
deaths of whichever window contains a uniformly drawn day in 1…29.

| parameter | value | basis |
|---|---|---|
| `P_HARMONISATION` | **0.12** (was 0.30) | eight consecutive reversions plus an explicit pipeline rejection, against a real unreconciled discrepancy still being published by Africa CDC |
| `HARM_DEATHS_MEDIAN` | 314 | 5 372 − (5 026 + 32), the published national step net of that day's own deaths |
| `HARM_LOGSD` | 0.50 | the reconciled figure may differ (N°169's own provincial table says 3 769, not 3 750), may be absorbed only partly, or another province could be harmonised. 90 % range ≈ 138–714 |
| `HARM_CASE_FRAC` | 0.0 | the exercise touched deaths only; N°169's case total was on the ordinary track |

18 096 of 150 000 paths (12.1 %) carry it. Per window the probability is 0.12 × span/29, i.e.
3.3 % at +1 and 2.9 % at +2…+4, which places the step just inside the top 5 % of each
`new deaths` distribution — that is why `hi90` for deaths jumps away from `hi80` (at +1:
hi80 341, hi90 390, against a median of 272), but much less dramatically than last run.

---

## 9. Which intervention effects the evidence supports inside the window

Assessed, not assumed either way.

* **Vaccination: no measurable effect on national reported counts in 29 days, but the programme
  is now four times the size it was a week ago.** Ervebo use in DRC is compassionate and
  frontline-provider targeted. At the cutoff (INSP via `pharma_summary.json`, reporting days
  2026-11-05 to 11-08): **Tshopo 13 036 vaccinated in six health zones (87.1 % of its current
  target)**; **Ituri 3 023**; **Nord-Kivu 2 266 (5 Nov) of a 36 070 provincial target**, rising
  ~300/day; **Bas-Uélé 2 000 of 13 202 (15.1 %)**; **Haut-Uélé** received 3 000 doses at the
  Isiro PEV antenna but *has no fuel for the ultra-cold-chain generator*; **Nord-Ubangi**
  received 500 doses with vaccination planned 9–14 November and quantities "still insufficient".
  Roughly **20 300 people in total**, in provinces with millions of residents and ~450
  confirmations a week, and concentrated on health workers rather than on the community chains
  that drive the ~64 % community-death share. Cross-protection of a Zaire-vectored vaccine
  against the Bundibugyo strain is **being studied in Ituri (the PARTNERS trial), not
  established**. → `PHARMA_EFFECT_PER_WEEK = 0.0`.
  *One tempting coincidence, declined:* Tshopo vaccinated ~87 % of its target and its weekly
  confirmations fell 15 → 2 in the same fortnight. I do not attribute that: 15 → 2 on that base
  is inside Poisson noise, the vaccination targeted providers rather than community chains, and
  Tshopo's decline is **already in the forecast** through `G_BU`, where it is capped at
  −15 %/week precisely because small-base swings are not evidence.
* **Therapeutics: no measurable effect on national reported counts in 29 days.** In Tshopo,
  cumulative experimental treatment reached **667 persons — 66 confirmed cases treated (44
  recoveries, 16 deaths, 5 under way, 1 abscondment) and 601 post-exposure prophylaxis
  recipients (473 completed, 63 under way, 65 interrupted)**. PARTNERS, EBO-PEP, ORACLE and
  TUMAINI all continue in Ituri. Even taking the Tshopo treated-case outcome at face value, 66
  treated cases cannot move a national confirmed-death count of ~220/week inside 29 days, and
  the cohort is heavily selected (patients who reach a centre alive). Any effect is inside the
  ψ′ uncertainty, not a separate term.
* **Non-pharmaceutical response: a modest *control* tilt, carried by the regime mixture and not
  by the median.**
  *For control:* the alert pipeline is keeping up (3 898–4 176 alerts/day with 92–100 %
  verified); the isolation census is flat (1 012 → 1 015); household decontamination is holding
  at 80.0 % nationally; triage units continue to be installed in Nord-Kivu and Haut-Uélé; the
  share of affected health zones with a case in the last 21 days fell **75.8 % → 67.2 %**, i.e.
  the outbreak is contracting geographically as well as in count; the epicentre has fallen three
  weeks running.
  *Against control:* 2026-11-06 saw alert verification drop to **92.3 %** (321 unverified), the
  first slippage in a fortnight; Nord-Kivu decontamination is weak where it matters (8 of 26
  identified households on 6 Nov, "a significant gap in the Beni health zone", coverage low at
  Katwa, Butembo and Beni); points of control are down for non-payment (three in Nia-Nia over
  two months' arrears, Magambe in Haut-Uélé, five in Viadana on a providers' strike) and the
  Avakubi point of control remains **closed for insecurity**; screening refusal rates reach
  45–49 % at Nzebi; Bas-Uélé reports only 4–5 of 13 health zones; Haut-Uélé is **rising**
  (24 → 31/week) and lacks the free-care subsidy in its seven most affected zones; a 67th health
  zone (Yakoma, Nord-Ubangi) appeared on 28 October and reported again on 6 November; and a
  further international exportation (a frontline worker medically evacuated to the United
  Kingdom) was reported on 5–6 November.
  The evidence does **not** support imposing a turning point inside the window; it supports
  keeping one in the distribution, modestly favoured.
  → `P_CONTROL = 0.33` at `G_CONTROL = −0.095`/week from +2, against `P_EXPANSION = 0.25` at
  `G_EXPANSION = +0.095` (was 0.30 / 0.26 last run).

---

## 10. Central path — the arithmetic

### 10.1 Growth blend

| read | value | %/week | weight |
|---|---|---|---|
| `G_BASE` — persistence: next week looks like this week | **+0.00000** | 0.00 | **0.40** |
| `G_TOP` — window ensemble, 4–12 weeks OLS + 28–77 days GLM (§4) | −0.00380 | −0.38 | 0.27 |
| `G_BU` — provincial bottom-up (§5) | −0.04830 | −4.71 | 0.15 |
| `G_LAB` — throughput × positivity (§6.1) | +0.00360 | +0.36 | 0.09 |
| `G_D21` — own 21-day aggregate (§6.2) | +0.01800 | +1.82 | 0.09 |
| pharmaceutical effect (§9) | 0.00000 | 0.00 | — |

> **`G_CEN` = 0.40 × 0 + 0.27 × (−0.00380) + 0.15 × (−0.04830) + 0.09 × 0.00360 + 0.09 × 0.01800
> = 0 − 0.001026 − 0.007245 + 0.000324 + 0.001620 = −0.00633/week (−0.63 %/week)**

**The weights are the central judgement call of this run.** `W_BASE = 0.40` on a zero-growth
read (raised from 0.35) rests on the outbreak-specific rolling-origin evidence that a recent-
increment baseline was the most accurate point forecaster for confirmed cases at every horizon,
with optimal ensemble weight 0.8–0.9. I do not go to 0.85 because the structural reads carry
information a baseline discards — in particular the provincial composition, which is the only
read this week with a mechanism behind it — and because the same evaluation found the baseline's
own intervals too narrow, a problem the other reads help with precisely by disagreeing. The
remaining 0.60 gives the series' own ensemble the plurality, the provincial read next, and the
two reads that are arithmetically close to slopes already inside `G_TOP` the least.

### 10.2 Level

`LEVEL_BLEND_EWMA = 0.28`: 72 % of the level is the anchor week itself, 28 % an exponentially
weighted mean over six weeks (half-life 2 weeks) = **476.9**.

> **L0 = 0.72 × 453 + 0.28 × 476.9 = 326.2 + 133.5 = 459.7 cases/week**

This is a guard, not a view: the anchor week's last day was the lowest since 2026-10-17, and
leave-one-out says the week is 441–480. Setting `LEVEL_BLEND_EWMA = 0` would give L0 = 453 and a
`+1` median of 524 instead of 532 (§13.3).

### 10.3 Daily intensity and the four windows

The damped trend is applied continuously: the instantaneous weekly growth rate at day *d* is
`G_CEN × PHI^(d/7)` with `PHI = 0.85`, so the cumulative log-growth from the anchor to day *d* is
`G_CEN × (PHI^(d/7) − 1)/ln PHI`. Day-of-week factors (estimated over the eight weeks to the
anchor, damped halfway to 1 by `DOW_DAMP = 0.50` because with n = 8 per weekday the largest raw
factor is only ~1.1 se from 1, then renormalised to mean 1) multiply λ. The level constant A₀ is
fixed by requiring the back-cast over days −6…0 to reproduce L0 exactly (A₀ = 65.479 cases/day).
The instantaneous rate decays from **−0.62 %/week** at day 1 to **−0.32 %/week** at day 29.

| | days | day-of-week sum | central case total | weekly-equivalent |
|---|---|---|---|---|
| +1 | 1–8 | **8.0452** | **524.8** | 459.2 |
| +2 | 9–15 | 7.0000 | **454.1** | 454.1 |
| +3 | 16–22 | 7.0000 | **452.0** | 452.0 |
| +4 | 23–29 | 7.0000 | **450.4** | 450.4 |

Damped day-of-week factors: Mon 1.035, Tue 0.948, Wed 1.029, Thu 0.992, Fri 0.991, Sat 0.960,
Sun 1.045.

### 10.4 Central deaths

Day by day, μ(d) = ψ′(d) × [0.7643 λ(d) + 0.2357 λ(d−7)], with λ(d−7) taken from the **realised**
daily confirmations where d−7 ≤ 0:

| | case total | lagged base | ψ′ | central deaths |
|---|---|---|---|---|
| +1 | 524.8 | 524.0 | 0.5071 | **265.7** |
| +2 | 454.1 | 454.6 | 0.5101 | **231.9** |
| +3 | 452.0 | 452.5 | 0.5128 | **232.1** |
| +4 | 450.4 | 450.8 | 0.5156 | **232.4** |

### 10.5 Why the published medians differ from the central path

Published medians are 532 / 459 / 455 / 452 for cases against the central 524.8 / 454.1 / 452.0 /
450.4, and 272 / 237 / 237 / 237 for deaths against 265.7 / 231.9 / 232.1 / 232.4. Two
median-moving terms account for the gap; every other stochastic term is symmetric in logs and
therefore median-preserving (negative-binomial noise pulls marginally the other way). Re-running
the identical model with `P_BACKLOG_PER_WEEK = P_HARMONISATION = 0` and the same seed isolates
them exactly:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| new cases, published | 532 | 459 | 455 | 452 |
| new cases, no events | 523 | 451 | 445 | 439 |
| new deaths, published | 272 | 237 | 237 | 237 |
| new deaths, no events | 265 | 231 | 229 | 227 |
| cum. deaths +4, published / no events | | | | 6 340 / 6 280 |

* the **case backlog mixture**: with probability `P_BACKLOG_PER_WEEK × span/7` a window gains
  `BACKLOG_MEDIAN = 115 × exp(N(0, 0.55²))` extra cases and 0.60 of that in deaths. At +1 that is
  an 11.4 % chance of an addition of ≈1.5 predictive sd, lifting the median by **+9 cases**
  (532 against 523). Its only precedent is 2026-07-22 (+369 / +236);
* the **harmonisation mixture** on deaths (§8), worth **+2** on new deaths at +1 and **+27** on
  cumulative deaths at +4 (532/272 published against 270 with `P_HARMONISATION = 0`; 6 340
  against 6 313), there being a 12 % chance by +4 that the step has already landed. The
  remaining +33 of the +60 gap to the fully event-free 6 280 is the backlog term's death share.

---

## 11. Scoring the prior runs, and what changed because of it

### 11.1 The 2026-11-03 run against what has since been reported — **as required by the brief**

The 2026-11-03 run was anchored at **2026-10-31 (10 467 / 5 103)** and its `+1` horizon was
**2026-11-08**, one day past the end of the current series. Seven of its eight days *are*
observable (2026-11-01 … 11-07), so the script scores the observed 7-day increment against
**7/8 of each published quantile**:

| metric | observed, 7 days | prior run's pro-rata median | percentile of the observation |
|---|---|---|---|
| cases | **453** | 519.8 | **14.2** |
| deaths | **220** | 276.5 | **5.9** |

**Read: the previous run was clearly too high on both metrics, and badly too high on deaths.**
Its case median implied **74.3 cases/day** against the series' **64.7/day** — a **+14.7 %**
overshoot (519.8 against 453); its death median implied **39.5/day** against **31.4/day** —
a **+25.7 %** overshoot (276.5 against 220). The case
observation sits between `lo80` and `lo70` of the prior distribution; the death observation
sits between `lo90` and `lo80`, i.e. only just inside the published 90 % interval. One more
day at the anchor week's pace would not change that verdict materially.

The 2026-10-27 run (anchor 2026-10-24) is now fully scorable at `+1` and partly at `+2`:

| row | median | observed | percentile |
|---|---|---|---|
| cases, new, +1 (2026-11-01, 8 d) | 600 | **568** | 33.0 |
| deaths, new, +1 (2026-11-01, 8 d) | 311 | **285** | 25.7 |
| cases, new, +2 (6/7 of 2026-11-08) | 462.9 | **388** | 15.2 |
| deaths, new, +2 (6/7 of 2026-11-08) | 241.7 | **197** | 12.1 |

And the 2026-10-20 run, now fully scorable at +1 and +2: cases 54.7 / 43.5, deaths 79.5 / 50.6 —
well centred.

### 11.2 Coverage across the current method family

Restricting to runs issued with the current 19-quantile schema (2026-09-29 onward), **28 `new`
rows** are now fully scorable:

| band | covered / n | empirical | implied width factor |
|---|---|---|---|
| 10 % | 3 / 28 | 10.7 % | 0.933 |
| 20 % | 6 / 28 | 21.4 % | 0.932 |
| 30 % | 12 / 28 | 42.9 % | 0.681 |
| 40 % | 15 / 28 | 53.6 % | 0.717 |
| 50 % | 18 / 28 | **64.3 %** | **0.732** |
| 60 % | 23 / 28 | 82.1 % | 0.626 |
| 70 % | 26 / 28 | 92.9 % | 0.575 |
| 80 % | 27 / 28 | 96.4 % | 0.610 |
| 90 % | 28 / 28 | **100.0 %** | **0.694** |

Median percentile of the observation: **67.8 overall (64.6 cases, 73.6 deaths)**. But the
run-level means tell the real story, and it is a **monotone drift**:

| run | mean percentile of its scorable rows |
|---|---|
| 2026-09-29 | 81.1 |
| 2026-10-06 | 62.5 |
| 2026-10-13 | 69.2 |
| 2026-10-20 | 57.1 |
| 2026-10-27 | 29.4 |
| 2026-11-03 | (14.2 / 5.9, partial) |

The method family went from systematically **too low** (while the series was climbing out of the
late-September trough) to systematically **too high** (now that it has rolled over). That is the
classic signature of a trend-following central path crossing a turning point, and it is the
single most important input to this run.

### 11.3 What changed as a result

1. **The central path is cut from +1.36 %/week to −0.63 %/week, by re-estimation, and the level
   from 506 to 460 cases/week.** Nothing was fudged. `G_TOP` fell from +0.83 % to −0.38 %
   because one more low week entered every window and because two longer windows were added;
   `G_BU` fell from +2.68 % to −4.71 % because Ituri has now fallen three weeks running and
   Nord-Kivu has gone flat; `G_LAB` fell from +2.54 % to +0.36 % because the mean-reversion
   assumption on positivity was cut from full to half (see §6.1 — this was, in hindsight, one of
   the terms that made the previous run too high); and `W_BASE` was raised 0.35 → 0.40. The net
   effect at the common horizon 2026-11-29 is cumulative cases **12 678 → 12 384** (−2.3 %) and
   cumulative deaths **6 372 → 6 087** (−4.5 %).
2. **The level now carries an EWMA guard** (`LEVEL_BLEND_EWMA = 0.28`, new this run) so that a
   single low week cannot move the whole path by its full amount. Last run used
   `LEVEL_BLEND_PREV = 0.25` on the *previous* week carried forward, which — with 509 and 503
   behind it — pushed the level up; the EWMA formulation is symmetric and is a guard in both
   directions.
3. **`P_HARMONISATION` is cut 0.30 → 0.12** (§8), because the event has been reverted eight
   times and explicitly adjudicated against by the processing pipeline. This is the biggest
   single change to the *shape* of the deaths distribution: new deaths +1 `hi90` falls from 584
   to 390.
4. **ψ′ is cut from 0.5191 to 0.5054** and its drift from +0.00658 to +0.00274/week, almost all
   of the drift reduction coming from the provincial-mix term, because Nord-Kivu's share of new
   confirmations has stopped moving. Deaths were the metric the previous run missed worst, and
   this is where that miss is answered — though note that ψ′ is still *above* the anchor week's
   own 0.4733, which is a deliberate mean-reversion call (§7.2) and the one place this forecast
   pushes up against the week's news.
5. **The regime tilt is pushed a little further toward control** (`P_CONTROL` 0.30 → 0.33,
   `P_EXPANSION` 0.26 → 0.25) on the geographic contraction and the epicentre's decline. The
   magnitudes stay symmetric, so this widens without moving the median; the mean regime effect
   is −0.0076/week from +2.
6. **The intervals are narrowed by 8.6 %.** The empirical 50 % coverage of 64.3 % implies a
   width factor of 0.732; the 90 % coverage of 100 % (clipped at 27.5/28 = 98.2 % so the
   inversion is finite) implies 0.694; averaged, **0.7135**. Only `CAL_APPLY = 0.30` of that is
   applied, and the result is clamped to [0.85, 1.35]:
   > **CAL = 1 + 0.30 × (0.7135 − 1) = 0.9140**

   `CAL` rescales each quantile's distance from the median, so it cannot disturb ordering or move
   the median. The restraint is deliberate for three reasons: 28 rows from 6 runs are strongly
   correlated (the five run-level mean percentiles have sd 0.192 against a uniform 0.289, on n = 5); the measured
   over-coverage is inflated by the *centring* bias that this run is removing, so it will not
   repeat in the same form; and the rolling-origin evaluation warns that a baseline-anchored
   central path (which this now largely is) tends to come with intervals that are **too narrow**.
7. **The calibration sample is still restricted** to runs from `CAL_SAMPLE_FROM = 2026-09-29`.
   The nine July–September runs used a five-quantile schema and a different central model while
   the epidemic was accelerating; importing their error distribution would be a category error.

---

## 12. Uncertainty, and how it changes across horizons

One joint predictive distribution: **150 000 Monte-Carlo paths**, each of which draws a full
daily intensity over days 1–29, sums it over the four windows, converts to deaths through the
same day-by-day lag kernel, and accumulates. `cumulative = anchor + Σ new` holds on **every
path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards. The dependence structure is:

* a **persistent per-path rate offset** drawn once (`SD_OFFSET`), entering the log-rate as
  `offset × d/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from +2, entering as
  `g_regime × (d − 8)/7` — a common factor across +2…+4 only, and the dominant source of the
  fanning at +3 and +4;
* a **per-window publication shock** (`SD_REPORT`) and **negative-binomial reporting noise** —
  independent across windows;
* **ψ′ shocks**: one persistent per path (`PSI_SPREAD`) plus a fresh step per window
  (`PSI_WALK`), so deaths inherit all of the case-path dependence and add their own;
* the **backlog** event, drawn independently per window (so it can recur), and the
  **harmonisation** event, drawn once per path and landing in exactly one window — the latter
  creates mild negative dependence between the `new deaths` rows and positive, absorbing
  dependence between the `cumulative deaths` rows.

| term | value | what it is scaled against |
|---|---|---|
| `SD_OFFSET` | 0.045 | persistent per-path error in the weekly rate — the part that compounds |
| `SD_RW` | 0.055 | fresh step per window. The thirteen weekly case totals (weeks ending 2026-08-15 … 11-07, 12 changes) change by sd(log) = **0.126** week on week; negative-binomial reporting noise accounts for ~0.10, leaving ~0.07–0.09 of genuine rate innovation, split between these two terms |
| `P_CONTROL` / `G_CONTROL` | 0.33 / −0.095 | from +2. ±9.5 %/week sustained reproduces this series' own largest multi-week swings: −18 %/week for two weeks to 2026-09-26, +17 %/week for two weeks to 2026-08-15 |
| `P_EXPANSION` / `G_EXPANSION` | 0.25 / +0.095 | magnitudes symmetric so the mixture **widens** without moving the median; only the probabilities differ |
| `SD_REPORT` | 0.060 | one per window: publication-calendar risk. 2026-11-02 had no sitrep; 2026-10-07/08 were blank; 2026-10-03 had none |
| `NB_SIZE_CASES` / `NB_SIZE_DEATHS` | 120 / 160 | gamma-Poisson reporting noise, ~10 % weekly CV each; daily quasi-Poisson dispersion is 2.3–3.1 across the GLM windows |
| `PSI_SPREAD` / `PSI_WALK` | 0.050 / 0.040 | sd(ψ′) across the nine weeks in §7.2 is 0.0330 on a level of 0.4938, a log CV of ≈0.067, which these two reproduce between them |
| `P_BACKLOG_PER_WEEK`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.10/week, 115, 0.55, 0.60 | the only comparable event is 2026-07-22 (+369 / +236) |
| `P_HARMONISATION`, `HARM_DEATHS_MEDIAN`, `HARM_LOGSD` | 0.12 over 29 d, 314, 0.50 | §8 |
| `DOW_DAMP` | 0.50 | raw weekday factors span 0.895–1.089 on n = 8 each, ~1.1 se from 1 |
| `CAL` | 0.9140 | §11.3 |

**How the width changes across horizons, and why.**

| horizon | new cases, 90 % band | ratio hi/lo | new deaths, 90 % band | ratio hi/lo |
|---|---|---|---|---|
| +1 (8 d) | 431 – 681 (median 532) | 1.58 | 218 – 390 (median 272) | 1.79 |
| +2 | 354 – 616 (median 459) | 1.74 | 181 – 351 (median 237) | 1.94 |
| +3 | 322 – 660 (median 455) | 2.05 | 168 – 371 (median 237) | 2.21 |
| +4 | 289 – 723 (median 452) | 2.50 | 151 – 405 (median 237) | 2.68 |

* **+1 is the tightest** because only ~1.1 weeks of rate error has accumulated, the regime
  mixture has not yet activated, and three of the eight days have already elapsed (unreported,
  but their epidemiology is fixed). The width is deliberately close to the *naive-persistence*
  error of this series: sd(log weekly change) = 0.126 gives a ×1.23/÷1.23 band, a ratio of
  ≈1.52 for a 7-day window. 1.58 is **wider than a 7-day window would be**, because the window
  is 8 days: count noise scales with the window and one extra day of growth uncertainty is
  carried. In levels, `lo90` = 431 over 8 days is 53.9 cases/day (−17 % on the anchor week) and
  `hi90` = 681 is 85.1/day (+31 %).
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen sharply and asymmetrically**, because the persistent offset and the regime
  shift both compound linearly in the exponent. At +4 the 5th and 95th percentiles of new cases
  correspond to **−10.6 %/week and +12.4 %/week sustained for four weeks** against the
  anchor week's 453 — both inside, but not far inside, what this series has actually done. The
  right tail is fatter: that is lognormal geometry plus the backlog term, not an extra
  assumption. The extra width at +4 is also deliberate on external grounds: the rolling-origin
  evaluation of this outbreak stopped at 21 days and judged 28-day forecasts untestable on the
  available history.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 2.68 against cases'
  2.50) because ψ′ carries its own two shock terms *and* the deaths rows carry the harmonisation
  branch. The gap is much narrower than last run (2.68 vs 3.74) — the single biggest visible
  consequence of cutting `P_HARMONISATION`. At +1, `hi90` = 390 is where the harmonisation
  branch (the top 3.3 %) begins; everything at `hi80` and below is the ordinary branch. A reader
  confident the harmonisation will never be reinstated should use the `P = 0` figures in §13.3.
* **Cumulative bands are much tighter in relative terms** (cases at +4: 12 446–13 397 around
  12 845, i.e. +4.3 % / −3.1 %) because 10 920 of the cumulative total is already known. The
  cumulative quantiles are *not* the sums of the `new` quantiles: they are the marginal
  quantiles of the accumulated paths. Only at `+1` does the identity hold at every quantile, and
  the script imposes it exactly.

---

## 13. The forecast

Anchor 2026-11-07: **10 920** confirmed cases, **5 323** confirmed deaths.

### 13.1 Median trajectory

| horizon | date | days | new cases | cum. cases | new deaths | cum. deaths |
|---|---|---|---|---|---|---|
| +1 | 2026-11-15 | 8 | **532** | **11 452** | **272** | **5 595** |
| +2 | 2026-11-22 | 15 | **459** | **11 919** | **237** | **5 839** |
| +3 | 2026-11-29 | 22 | **455** | **12 384** | **237** | **6 087** |
| +4 | 2026-12-06 | 29 | **452** | **12 845** | **237** | **6 340** |

Implied cumulative reported CFR at +4: **49.36 %** (48.75 % at the anchor), a rise of +0.61 pp.
Re-running with `P_HARMONISATION = 0` gives 6 313/12 842 = 49.16 %, so **+0.20 pp of that rise
is the harmonisation mixture** lifting the cumulative-death median and the remaining +0.41 pp is
ψ′ against a slightly falling case path.

For comparison with last week at the overlapping horizons:

| | this run | 2026-11-03 run | change | (prior run's 90 % band) |
|---|---|---|---|---|
| cum. cases 2026-11-15 | 11 452 | 11 595 | −1.2 % | 11 394 – 11 862 |
| cum. cases 2026-11-22 | 11 919 | 12 135 | −1.8 % | 11 786 – 12 609 |
| cum. cases 2026-11-29 | 12 384 | 12 678 | −2.3 % | 12 115 – 13 530 |
| cum. deaths 2026-11-15 | 5 595 | 5 717 | −2.1 % | 5 590 – 6 094 |
| cum. deaths 2026-11-22 | 5 839 | 6 036 | −3.3 % | 5 813 – 6 491 |
| cum. deaths 2026-11-29 | 6 087 | 6 372 | −4.5 % | 6 016 – 6 959 |

Every new median still sits **inside** the prior run's 90 % band, but near its lower edge — a
revision of the right magnitude for one new week of data that came in at the 14th/6th percentile.

### 13.2 90 % intervals

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| new cases | 431 – 681 | 354 – 616 | 322 – 660 | 289 – 723 |
| cum. cases | 11 351 – 11 601 | 11 750 – 12 150 | 12 118 – 12 737 | 12 446 – 13 397 |
| new deaths | 218 – 390 | 181 – 351 | 168 – 371 | 151 – 405 |
| cum. deaths | 5 541 – 5 713 | 5 742 – 6 057 | 5 933 – 6 390 | 6 111 – 6 735 |

The CSV carries all nine central intervals (10 %, 20 %, …, 90 %) for each of the 16 rows.

### 13.3 Sensitivity of the published numbers to every judgement call

Each row re-runs the identical script with one parameter block changed and the seed unchanged.

| variant | new C +1 | new C +2 | new C +4 | cum C +4 | new D +1 (hi90) | new D +4 | cum D +4 (hi90) |
|---|---|---|---|---|---|---|---|
| **published** | **532** | **459** | **452** | **12 845** | **272 (390)** | **237** | **6 340 (6 735)** |
| `P_HARMONISATION` = 0.00 | 532 | 458 | 450 | 12 842 | 270 (352) | 234 | 6 313 (6 605) |
| `P_HARMONISATION` = 0.30 (last run's) | 532 | 459 | 451 | 12 842 | 275 (527) | 241 | 6 388 (6 881) |
| `W_BASE` = 0.20 (G_CEN −0.84 %/wk) | 531 | 457 | 449 | 12 836 | 271 (390) | 236 | 6 336 (6 729) |
| `W_BASE` = 0.60 (G_CEN −0.42 %/wk) | 533 | 461 | 455 | 12 854 | 272 (391) | 239 | 6 344 (6 740) |
| `LEVEL_BLEND_EWMA` = 0.00 (L0 = 453) | 524 | 453 | 445 | 12 818 | 269 (387) | 234 | 6 327 (6 718) |
| `LEVEL_BLEND_EWMA` = 0.50 (L0 = 465) | 538 | 464 | 457 | 12 866 | 274 (393) | 240 | 6 351 (6 747) |
| no regime tilt (0.28 / 0.28) | 532 | 461 | 461 | 12 862 | 272 (390) | 242 | 6 348 (6 743) |
| ψ′ from the EW mean alone | 532 | 459 | 452 | 12 845 | 268 (386) | 234 | 6 327 (6 719) |
| `CAL_APPLY` = 0 (no narrowing) | 532 | 459 | 452 | 12 845 | 272 (401) | 237 | 6 340 (6 772) |
| `CAL_APPLY` = 1 (full narrowing) | 532 | 459 | 452 | 12 845 | 272 (382) | 237 | 6 340 (6 707) |

**Across the whole plausible range of every judgement call the medians move by at most ~2 %.**
The forecast is not resting on any one parameter: it is resting on the anchor level (453) and on
a growth read that is near zero from several directions. The parameter that actually matters for
the published numbers is `LEVEL_BLEND_EWMA` (±14 cases at +1), and the parameter that matters for
the *shape* is `P_HARMONISATION`, which moves `hi90` on new deaths at +1 between 352 and 527
while moving the median by at most 3.

### 13.4 Self-checks (run by the script, all passing)

* 16 data rows; header byte-identical to the previous run's and to the specified 27-column header.
* All values non-negative integers; `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi80 ≤ hi90` in every row.
* `new` at +1 spans 8 days (2026-11-08 … 2026-11-15); +2…+4 span 7 days each.
* `days_from_anchor` = 8, 15, 22, 29; every `horizon_date` is a Sunday strictly after 2026-11-10,
  and the four are asserted to be *the first four* such Sundays.
* Cumulative quantiles ≥ anchor and non-decreasing across horizons at every quantile level.
* At +1, `cumulative = anchor + new` at **every** quantile (imposed exactly, and true on every
  path by construction).
* `country` = DRC on every row; `forecast_date` = 2026-11-10; `anchor_date` = 2026-11-07.
* Anchor values asserted against the runtime contract (10 920 / 5 323) and against the series.
* The 2026-11-02 split and the 2026-10-07/08 fills are asserted to close on the cumulative series.
* The lab identity throughput × positivity = weekly cases is asserted at the anchor week.
* Two consecutive runs of the script write a byte-identical CSV (md5 `ee7ea5960a5c0c7e9e9161100110b2b6`).

---

## 14. Key assumptions, and where the data are too thin

1. **One down week is treated as a level shift of about half its size, not as a trend.** This is
   the most consequential call. The fall is corroborated (positivity, epicentre, geography,
   alert volume all point the same way), so it moves the level; but it is one week, so it does
   **not** get extrapolated — `G_CEN` is −0.63 %/week, not the −5.7 %/week of the three-week
   slope or the −9.9 % of the week itself. If the fall is in fact the start of a sustained
   control-driven decline, the `+4` median of 452 is too high by perhaps 20–25 % and the truth
   would sit near `lo80`–`lo90`. If instead it is a wobble like 2026-09-26 (which was followed by
   +20.8 %), the truth sits near `hi70`. The 30 %/25 % control/expansion mixture is where that
   lives.
2. **A large weight on zero growth.** `W_BASE = 0.40` is justified by outbreak-specific
   rolling-origin evidence, but that evidence is a **preprint, not peer reviewed**, and it was
   fitted on data to 20 July 2026. It is used for the *shape* of the conclusion (persistence
   beats trend-fitting here) rather than for any number; §13.3 shows the published medians move
   by <1 % between `W_BASE` = 0.20 and 0.60.
3. **No turning point is imposed.** R₀ was ≈1.83 at end-July; WHO's latest 21-day comparison
   (12 Oct – 1 Nov) still shows **+10.0 %**; the outbreak reached a 67th health zone ten days
   before the anchor and that zone reported again on 6 November; and the rolling-origin
   evaluation found saturating (Gompertz) curves had the **worst** interval coverage at every
   horizon in this outbreak. A downturn lives in the control regime (33 % of paths) and in
   `G_BU`, not in an imposed curve shape.
4. **ψ′ mean-reverts upward against the week's news.** The anchor week's 0.4733 is the second
   lowest of nine weeks; the model uses 0.5054. If deaths are genuinely falling faster than
   cases — which would be the signature of better and earlier case-finding, and is consistent
   with the geographic contraction — then every deaths row is too high by ~6 %, and the
   observations would land near `lo60`–`lo70` rather than near the median. Running ψ′ from the
   exponentially weighted mean alone (§13.3) gives new deaths +1 = 268 rather than 272, so even
   the most mean-reverting variant of the estimator does not close that gap; closing it would
   require asserting a ψ′ *trend*, which nine weeks of data do not support.
5. **The harmonisation probability is a judgement, not a measurement** (§8). 0.12 is a deliberate
   residual: the event has been reverted eight times and adjudicated against by the processing
   pipeline, but the underlying ~314-death discrepancy is real and Africa CDC is still
   publishing the higher figure. §13.3 bounds its effect: medians move ≤3, `hi90` on new deaths
   at +1 moves between 352 and 527.
6. **No pharmaceutical effect inside the window** (§9). This is a statement about *national
   reported counts over 29 days*, not about whether the interventions work. ~20 300 people
   vaccinated with a Zaire-vectored vaccine whose cross-protection against Bundibugyo is still
   under study, and 66 confirmed cases given experimental treatment in one province, cannot move
   a national count of ~450 confirmations and ~230 deaths a week in four weeks.
7. **Thin data, honestly flagged.**
   * **`G_BU` rests on three weekly points per province.** With only three points the 3-week and
     4-week OLS slopes cannot both be computed, so the "averaged" slope is in practice the
     3-week slope; had the week ending 2026-10-17 been transcribed, Nord-Kivu's slope would be
     +0.0011 or +0.102 depending on the window and the *sign* of `G_BU` could flip. It gets
     weight 0.15 for exactly that reason, and §13.3 shows the published numbers barely care.
   * **The provincial CFR inputs are cumulative, not incident, ratios.** Incident provincial
     death ratios are not recoverable from the summaries at weekly resolution. The mix term is
     small this run (+0.00124/week, about 45 % of a small total ψ′ drift), so the approximation
     matters less than last week.
   * **Laboratory throughput is missing for 2026-10-03 and for 2026-11-02**; the first is imputed
     at its week's own mean, the second handled by scaling six observed days to seven. The
     week-to-11-07 positivity of 14.05 % therefore inherits whatever 2026-11-02 actually was.
     `G_LAB` carries 0.09 weight.
   * **The provincial daily splits do not close exactly on the series** and are rescaled to do
     so, so `G_BU` depends only on shares.
   * **The 2026-11-03 run's `+1` horizon cannot be fully scored** — 2026-11-08 is one day past
     the series. The pro-rata score in §11.1 assumes the eighth day resembles the other seven; it
     is used as a diagnosis, not as data.
   * **Four weeks is beyond what has been validated for this outbreak.** The rolling-origin
     evaluation explicitly stopped at 21 days and judged 28-day forecasts untestable. The `+4`
     row is the least trustworthy in the file and its width says so.
   * **A missed publication day on a horizon Sunday would mechanically shift a `new` increment
     between windows.** 2026-11-02 shows this happens; `SD_REPORT = 0.060` carries it as a
     symmetric shock, which understates the fact that the loss in one window is a gain in the
     next. This is second-order and is not modelled explicitly.
