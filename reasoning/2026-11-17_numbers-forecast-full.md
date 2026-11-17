# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-11-17 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands at 2026-11-17 — nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-11-17_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical header to `forecasts/numbers/2026-11-10_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-11-17_numbers_model.py` — deterministic (seed 20261117,
120 000 Monte-Carlo paths), pure standard library, no network. It parses the auxiliary tables
out of the repository's own JSON summaries, prints the whole derivation, scores every prior run,
runs 113 self-checks and exits non-zero if any fails:

```
python3 reasoning/code/2026-11-17_numbers_model.py            # the published run
python3 reasoning/code/2026-11-17_numbers_model.py --no-write W_BASE=0.20 W_TOP=0.53
```

Every value in the CSV is produced by that script; no forecast number is typed in by hand.
Every judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Two consecutive runs
write a byte-identical CSV (md5 `2984acff3875c2a85210de981698f30d`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in that series. Probable and suspected cases
are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables.

---

## Headline

**The downturn I reported a week ago did not continue; the plateau did.** Anchor-aligned
(Saturday-ending) weekly confirmations now run **509 → 503 → 453 → 456** and weekly confirmed
deaths **280 → 262 → 220 → 245**: cases **+0.7 %**, deaths **+11.4 %** on the week. The
−9.9 % / −16.0 % week that ended 2026-11-07 was a dip, not the start of a decline.

Three of the four strands I leaned on last week for the fall have reversed, and one has
strengthened:

* **Ituri rebounded.** The epicentre had fallen three weeks running (264 → 234 → 204); it is
  back to **244**. **Nord-Kivu**, which had gone flat, fell hard (214 → **163**). Neither
  movement has a mechanism behind it that the other week's movement did not.
* **The geographic contraction reversed.** WHO external situation report 25 (data to
  2026-11-07) puts **51 of 67 health zones (76.1 %)** with a confirmed case in the last 21 days,
  against 45 of 67 (67.2 %) in report 24 — back to where it was a fortnight ago. **Watsa**
  (Haut-Uélé) became the 68th affected health zone on 11 November and **Kambala** (Ituri)
  recorded its first case since 30 June.
* **Haut-Uélé is rising** (24 → 31 → **37**/week, and 13 cases on 13 November alone).
* **The one strand that strengthened is the testing denominator.** National throughput rose
  **+25.6 %** on the week (3 225 → ~4 049 samples on a 7-day basis) while positivity fell
  **−19.8 %** (14.05 % → 11.26 %), leaving cases flat. That is a control signal — but a
  contaminated one, because INSP's sample totals include control re-samples and post-mortem
  samples (Nord-Kivu, 9 November: 131 of 250 samples were new), and the latest week rests on
  five of seven published days.

The net of all four reads is **−0.53 %/week at the anchor, damped to −0.27 %/week by +4** —
a flat-to-gently-falling path, essentially unchanged from last week's −0.63 %. DRC cumulative
confirmed cases **11 376 → 13 308** (90 % 12 907–13 862) and deaths **5 568 → 6 582**
(90 % 6 357–6 943) by 2026-12-13.

**The striking result of this run is how little moved.** The new week landed almost exactly on
last week's central path, so at the three overlapping horizons the cumulative medians change by
**−0.09 %, −0.06 %, −0.01 %** (cases) and **+0.07 %, +0.02 %, −0.11 %** (deaths). What changed
is *why*: the previous central path was pulled down by a provincial read that has since been
scored and found wrong, and it is now held at the same level by a baseline that carries more
weight (§11.3).

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, the death ratio, the isolation census, and the scoring of every prior run |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each ingested sitrep (post/PDF URL, report number) and the **source-conflict log**. The 2026-10-30 deaths conflict is still recorded as `github_value 5058` / `parser_value 5372` / `resolution github_retained`, and the only November conflicts are 2026-11-06 cases 10 878 over 10 879 and recovered 2 919 over 2 935. **No new conflict since 2026-11-06.** |
| `data/spread-summaries/spread_summary.json` (DRC country record, 160 156 chars; Ituri / Nord-Kivu / Haut-Uélé / Tshopo / Nord-Ubangi province records) | INSP situation reports **N°150–N°184** quoted verbatim: daily **provincial** case splits, the daily **community-vs-treatment-centre** death split, provincial cumulative CFRs, and **WHO external situation report 25** (data to 2026-11-07). Parsed by the script, not transcribed by hand (§1.4) |
| `data/npi-summaries/npi_summary.json` | daily national **samples analysed** (parsed by the script); contacts under follow-up 2026-11-08 → 11-14; decontamination coverage; points of entry/control; strikes and security incidents |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` records (the Ituri death harmonisation and its adoption by Africa CDC; point-of-entry completeness and the 0 % transfer rates of 13–14 November), health-system, security, access and funding context |
| `data/pharma-summaries/pharma_summary.json` | vaccination coverage by province and therapeutics/trial status to 2026-11-14 (§9) |
| `forecasts/numbers/*_full.csv` (17 files) and `reasoning/2026-11-10_numbers-forecast-full.md` | prior forecasts, scored in §11 |

`data/processed/uganda/*.csv` were **not** used: Uganda's outbreak was declared over on
2026-08-27 and this deliverable is DRC-only. Kenya, Nigeria, France, Switzerland, Germany and
the United Kingdom medical evacuation enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted. The previous runs are read directly from
`forecasts/numbers/*.csv` by the script and are scored in §11.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-11-17

| Source | URL | Used for |
|---|---|---|
| ECDC, communicable disease threats — event page for the 2026 BDBV outbreak, update of **16 November 2026** | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-16 | **independent cross-check of the reference series.** 11 376 confirmed cases (as of 15 Nov) and 5 568 related deaths (data to 14 Nov); "+179 confirmed cases and +97 deaths since the 13 November update (data to 11 November)". The in-repo series gives **exactly** 11 376 / 5 568 at 2026-11-14, exactly 11 376 − 11 197 = **179** and 5 568 − 5 471 = **97**. **No disagreement.** |
| ECDC, same event page, update of 9 November 2026 | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-09 | second cross-check: 10 920 / 5 323 with data to 7 November — the series' own values at 2026-11-07. **No disagreement.** |
| UK HSA, "Outbreaks under monitoring: week 45 (week ending 8 November 2026)", gov.uk (retrieved 2026-11-17; **week 46 is not published at the cutoff**) | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-45-week-ending-8-november-2026 | third cross-check: 11 042 confirmed cases / 5 387 confirmed deaths as of 2026-11-09, "an increase of 510 confirmed cases and 261 deaths" on week 44. The series gives exactly 11 042 / 5 387 at 2026-11-09 and exactly 11 042 − 10 532 = **510**, 5 387 − 5 126 = **261**. **No disagreement.** |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**); re-fetched 2026-11-17 | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | **the forecast-method evidence this run leans on hardest.** Rolling-origin evaluation, horizons 7/14/21 days. A recent-increment **baseline** gave the most accurate point forecasts for confirmed cases, optimal ensemble weight **≈0.8–0.9 on the baseline at every horizon**; for deaths the recalibrated Bayesian model was the better single model (7-day WIS 20.5 against the baseline's 24.8) and the optimal blend was **≈0.5–0.6**; **the baseline's own intervals were "often too narrow"**; the Gompertz saturating-growth model had the worst 80 % coverage and was excluded; **21 days was the longest horizon that could be fairly evaluated**. Motivates (a) `W_BASE = 0.45`, (b) no saturating curve, (c) a deaths model that is not purely baseline-driven, (d) only partial application of the measured narrowing (`CAL_APPLY`), and (e) the extra width at +4 |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only: a branching-process model calibrated to deaths as of 24 May; at 70 % isolation coverage only ~1 in 20 simulations exceeded 10 000 cases within three months. Calibrated nearly six months before the anchor; used **only** to place the isolation-coverage lever qualitatively, not to set any number |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §11.2 (`CAL`) |

**No web source supplied a current-outbreak count that is used as data.** All three independent
cross-checks against sources that publish comparable aggregates agree **exactly** with the
reference series at three different dates.

**The one external disagreement is still the Africa CDC continental brief of 1 November 2026**,
which carries Ituri at 3 750 cumulative deaths and a national CFR of 51.6 % — the *harmonised*
track — while the reference series stays on the un-harmonised track (48.95 % at the anchor).
It is carried into the forecast as the explicit `P_HARMONISATION` term (§8), now further reduced.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— e.g. the *count* of samples analysed, never how they are processed.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-11-14** (a **Saturday**):

| | value |
|---|---|
| `anchor_date` | **2026-11-14** |
| `national_cumulative_confirmed_cases` | **11 376** |
| `national_cumulative_confirmed_deaths` | **5 568** |
| implied cumulative reported CFR | **48.9451 %** |

Section A of the script asserts both values against the supplied runtime frame and asserts that
2026-11-14 is the last date for **both** columns (no trailing one-sided gap). The series runs to
within three days of `forecast_date`, and **every one of the seven days 2026-11-08 … 11-14 is
present** (asserted).

**Three cells elsewhere in the window need explicit handling; none of them affects a weekly
aggregate**, because every weekly figure used here is an exact difference of two cumulative
values that are both present.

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

### 1.4 The auxiliary tables are parsed, not transcribed — and they do not always reconcile

Last week's model carried the provincial splits, the death splits and the sample totals as
**hand-typed tables**. This run **parses all three out of the repository's own JSON summaries at
runtime** (`parse_sitreps()`, `parse_samples()`), over the window 2026-10-10 → anchor, and then
reconciles the parse against the reference series. That change matters: a hand-typed death-split
table in the first draft of this run was wrong for the week ending 2026-10-24 (101/84 against
the true 144/96), which the parser caught.

The reconciliation is printed, and it is **not perfect**:

| check | result |
|---|---|
| daily case totals in the sitrep narrative vs the series | **30 exact, 5 differing** |
| community + treatment-centre deaths vs the series' daily death increment | **26 within 1, 0 differing** |

The five differences are 2026-10-12 (79 vs 78), **2026-10-21 (71 vs 61)**, 2026-10-28 (78 vs 81),
2026-11-06 (76 vs 75) and 2026-11-07 (41 vs 42). The 2026-11-06 one is the conflict the pipeline
metadata itself logs. **This is why the provincial read is used only through *shares*, rescaled
so each week closes exactly on the series**, and why `W_BU` is small. The script checks that at
least 85 % of parsed daily totals reconcile and that every weekly rescale factor is sane.

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-11-14 (Saturday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-11-17: **2026-11-22, 11-29, 12-06, 12-13** |
| `days_from_anchor` | **8, 15, 22, 29** |
| `new` at `+1` | reported increase 2026-11-15 → 2026-11-22 inclusive — an **8-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

**How the 8-day bridging interval is handled.** The whole model is a *daily* intensity λ(d),
d = 1…29 counted from `anchor_date`, and each `new` value is the sum of λ over that window's own
day span: days 1–8 at +1, 9–15 at +2, 16–22 at +3, 23–29 at +4. **Nothing multiplies a weekly
number by 8/7.** Because the anchor is a Saturday and the horizons are Sundays, the +1 window
(Sun 11-15 … Sun 11-22) contains **two Sundays**, and λ carries damped day-of-week factors, so
its day-factor sum is **8.0590**, not 8.000. Windows +2…+4 are Mon–Sun, contain exactly one of
each weekday, and so have a day-factor sum of exactly 7.

The consequence is visible in the output: the `+1` median of **532** new cases is a
weekly-equivalent level of 532 × 7/8 = **465.5** (or 532 × 7/8.059 = 462.1 once the extra Sunday
is netted out), which is the quantity to compare with the anchor week's **456**. Likewise the
`+1` deaths median of 275 is a weekly equivalent of **240.6** against the anchor week's 245.

**Three days between the anchor and `forecast_date` (2026-11-15 … 11-17) have happened but are
unreported.** They are treated as fully uncertain; `SD_REPORT` additionally carries the risk
that INSP's publication cadence shifts (2026-11-02 remains the only missing day since August).

---

## 3. The series the forecast starts from

Anchor-aligned (Saturday-ending) weeks, straight from the reference series; isolation census
from the series' own `national_suspected_cases_in_isolation` column.

| week ending | cases | Δ% | deaths | Δ% | isolation (weekly mean) |
|---|---|---|---|---|---|
| 2026-09-12 | 596 | +5.9 | 300 | +13.6 | 843 |
| 2026-09-19 | 472 | −20.8 | 224 | −25.3 | 915 |
| 2026-09-26 | 395 | −16.3 | 202 | −9.8 | 841 |
| 2026-10-03 | 477 | +20.8 | 213 | +5.4 | 830 |
| 2026-10-10 | 434 | −9.0 | 222 | +4.2 | 953 |
| 2026-10-17 | 477 | +9.9 | 225 | +1.4 | 911 |
| 2026-10-24 | 509 | +6.7 | 280 | +24.4 | 1 036 |
| 2026-10-31 | 503 | −1.2 | 262 | −6.4 | 1 012 |
| 2026-11-07 | 453 | −9.9 | 220 | −16.0 | 1 015 |
| **2026-11-14** | **456** | **+0.7** | **245** | **+11.4** | **1 221** |

**Eight weeks of oscillation between 434 and 509 with no trend.** The ten- and twelve-week OLS
slopes are mildly negative (−0.73 %/wk, −1.36 %/wk); the six- to nine-week slopes are mildly
*positive* (+0.01 % to +1.49 %/wk); the four-week slope is strongly negative (−4.35 %/wk)
because it starts at the 509 of the week to 10-24. §4 is built around not letting any one of
those windows decide.

### Reporting-artifact checks (all printed by the script)

* **No backlog dump of cases in the window.** The largest single-day case increment since
  2026-09-01 is **+102 on 2026-10-03** — the no-sitrep residual, an accounting artefact of a
  missing publication day rather than a reported daily count. The only true dump in this
  outbreak remains 2026-07-22 (+369 cases / +236 deaths in one day), seventeen weeks before the
  anchor and outside every window used.
* **The anchor week is not a single-day story.** Daily confirmations ran 70, 52, 72, 83, 57, 62,
  60 (sum 456); daily confirmed deaths 31, 33, 46, 38, 34, 27, 36 (sum 245). Dropping the
  largest day and rescaling to seven days gives **435**; dropping the smallest gives **471**. So
  456 is robust to ±21 against leave-one-out. **No day in the anchor week is missing** — unlike
  the previous week, which had none for 2 November.
* **Testing is up, positivity is down, cases are flat.** Throughput +25.6 %, positivity −19.8 %.
  INSP's published count of positive samples equals the day's new confirmed cases on every day
  where both appear, so weekly cases are *mechanically* throughput × positivity; the identity is
  exploited in §6 and checked numerically there (the two components' log slopes sum to the
  4-week case OLS slope to five decimals: −0.04346 against −0.04346). **Caveat, and it is the
  reason `W_LAB` is only 0.09:** the throughput denominator includes control re-samples and
  post-mortem samples whose share varies (Nord-Kivu, 9 November: 131 of 250 new; 13 November:
  78 of 150 new), and the latest week has five of seven published days — the two unpublished
  days being the week's two highest-case days. So the measured positivity fall is an upper bound
  on the true fall in case-finding yield.
* **Case-finding effort is not falling.** The isolation census rose from a weekly mean of 1 015
  to **1 221**; contacts under follow-up ran 38 453 / 33 900 / 36 863 / 38 645 / 36 990 /
  33 828 / 25 864 over the week (mean ≈ 34 935, against WHO's 35 673/day average for 1–7
  November), with the follow-up *rate* improving from WHO's 80.6 % for 1–7 November to 80.9–85.5 %
  daily in mid-November — still far below the 95 % operational target.
* **Right-truncation** is not an issue for the target: INSP publishes a cumulative total every
  day and the target is the cumulative value *as reported on* each horizon date.
* **Publication-calendar risk is real but small.** `SD_REPORT = 0.055` carries it.

---

## 4. Growth read 1 — the series itself (`G_TOP`)

Because the four-week slope (−4.35 %/wk) and the eight-week slope (+1.49 %/wk) point in
opposite directions, a single window is a choice, not a measurement. The script therefore fits
**every** window from four to twelve weeks (OLS on log weekly totals) and from 28 to 77 days
(Poisson GLM, log link, intercept + time + six day-of-week dummies, quasi-Poisson scale), and
pools by inverse variance.

Twelve weeks / seventy-seven days is the upper limit (`OLS_MAX_WEEKS`, `GLM_MAX_DAYS`): it
reaches back to the week ending 2026-08-29, straddling the late-September trough on both sides
while staying inside the post-July reporting regime and clear of the 2026-07-22 backlog dump.

| window | slope/wk | se | weight | | window | slope/wk | se | weight |
|---|---|---|---|---|---|---|---|---|
| OLS 4 wk | −0.04346 | 0.01473 | 4 611 | | GLM 28 d | −0.04354 | 0.03190 | 983 (disp 2.44) |
| OLS 5 wk | −0.02066 | 0.01567 | 4 073 | | GLM 35 d | −0.02044 | 0.02186 | 2 092 (2.29) |
| OLS 6 wk | +0.00230 | 0.01676 | 3 559 | | GLM 42 d | +0.00194 | 0.01644 | 3 700 (2.23) |
| OLS 7 wk | +0.00013 | 0.01192 | 7 040 | | GLM 49 d | +0.01072 | 0.01376 | 5 278 (2.36) |
| OLS 8 wk | +0.01494 | 0.01233 | 6 580 | | GLM 56 d | +0.02004 | 0.01173 | 7 262 (2.58) |
| OLS 9 wk | +0.00898 | 0.01015 | 9 707 | | GLM 63 d | +0.01174 | 0.00956 | 10 947 (2.49) |
| OLS 10 wk | −0.00727 | 0.01239 | 6 513 | | GLM 70 d | −0.00769 | 0.00858 | 13 593 (2.86) |
| OLS 11 wk | −0.01321 | 0.01068 | 8 761 | | GLM 77 d | −0.01416 | 0.00734 | 18 540 (2.85) |
| OLS 12 wk | −0.01359 | 0.00889 | 12 648 | | | | | |

> **`G_TOP` = Σ w·b / Σ w = −0.00429/week (−0.43 %/week)**

Pooling overlapping windows by inverse variance is a transparent shrinkage: it is not a claim
that the windows are independent, it is a rule that stops a single short window from deciding
the forecast. Last run the identical procedure gave −0.00380; one more flat week moves it by
0.05 pp. **This read is the stable one.**

---

## 5. Growth read 2 — provincial bottom-up (`G_BU`), and why its weight is cut

Daily provincial case splits are parsed from INSP N°150–N°184 in `spread_summary.json` and
rescaled so each week's provincial total equals the series' weekly figure, so only shares are
used. Five weeks are now usable (last run had three).

| province | 10-17 | 10-24 | 10-31 | 11-07 | 11-14 | slope/wk (3- and 4-wk OLS, averaged, capped ±15 %) |
|---|---|---|---|---|---|---|
| Ituri | 279.4 | 256.0 | 234.4 | 204.4 | **244.0** | **−0.0040** |
| Nord-Kivu | 152.7 | 220.7 | 229.4 | 213.9 | **163.0** | **−0.1343** |
| Haut-Uélé | 28.9 | 27.5 | 24.1 | 31.1 | **37.0** | **+0.1500** (capped) |
| Tshopo | 14.0 | 3.9 | 15.1 | 2.4 | **11.0** | −0.0165 |
| Nord-Ubangi | 2.0 | 1.0 | 0.0 | 1.2 | **1.0** | +0.1500 (capped) |

Projecting each province one week at its own slope and re-aggregating:
244.0·e^−0.0040 + 163.0·e^−0.1343 + 37.0·e^0.15 + 11.0·e^−0.0165 + 1.0·e^0.15 = **440.5**
against the current 456.0.

> **`G_BU` = ln(440.5 / 456.0) = −0.03456/week (−3.40 %/week)**

**This read has now been scored and it missed.** Last week it projected **431.6** for the week
ending 2026-11-14; the realised figure was **456**, an error of **−5.4 %**. And look at what
drives it: last week the −4.71 % came almost entirely from *Ituri* falling three weeks running;
this week the −3.40 % comes almost entirely from *Nord-Kivu* falling. The read produces a
strongly negative number in consecutive weeks for opposite reasons, while the national series
stays flat. That is the signature of a structural bias, not of signal: with five noisy
provincial series and a share-weighted projection, whichever large province happened to be high
last week regresses toward its mean and dominates the aggregate, while the small provinces hit
their +15 % cap.

> **`W_BU` is therefore cut 0.15 → 0.08.** It is not deleted: Ituri and Nord-Kivu together are
> 89 % of the national count and composition genuinely matters for deaths (§7). But it no longer
> gets to move the central path by half a percent a week on its own.

---

## 6. Growth reads 3 and 4 — testing denominator (`G_LAB`) and the 21-day aggregate (`G_D21`)

### 6.1 `G_LAB`

Weekly cases = throughput × positivity exactly. Sample totals are parsed from the INSP daily
laboratory lines in `npi_summary.json`; weeks with unpublished days are put on a 7-day basis by
scaling the published days.

| week ending | samples (7-d basis) | published days | cases | positivity |
|---|---|---|---|---|
| 2026-10-17 | 3 050.8 | 6 | 477 | 15.64 % |
| 2026-10-24 | 3 563.0 | 7 | 509 | 14.29 % |
| 2026-10-31 | 3 114.0 | 7 | 503 | 16.15 % |
| 2026-11-07 | 3 224.7 | 6 | 453 | 14.05 % |
| **2026-11-14** | **4 048.8** | **5** | **456** | **11.26 %** |

Each factor is projected one week as a 50/50 blend (`LAB_TREND_BLEND`) of its own 4-week OLS log
slope and partial mean reversion (`MR = 0.35`) toward its own 4-week geometric mean:

| factor | own 4-wk slope | reversion | projected |
|---|---|---|---|
| throughput | **+0.04184** | −0.05407 | **−0.00612** |
| positivity | **−0.08529** | +0.07170 | **−0.00680** |

> **`G_LAB` = −0.00612 − 0.00680 = −0.01291/week (−1.28 %/week)**

The half-weight on mean reversion is the judgement here, and it matters more this week than
last, because both factors moved a lot. Pure trend extrapolation would double-count the case
slope (the two components' slopes sum to it identically: −0.04346 both ways, asserted); pure
mean reversion would hard-wire the assumption that a 26 % throughput jump is temporary. The
split gives a mildly negative read. WHO's own figure for the preceding week (3 328 samples,
13.2 % positivity for 1–7 November, against this table's 3 224.7 / 14.05 % reconstructed from
six INSP days) is 3 % higher on throughput and 1 pp lower on positivity; using WHO's number
instead would make `G_LAB` slightly *more* negative, so the choice made here is the
conservative one.

### 6.2 `G_D21`

| | last 21 d (10-25…11-14) | previous 21 d (10-04…10-24) | ratio | per week |
|---|---|---|---|---|
| cases | 1 412 | 1 420 | 0.9944 | **−0.19 %** |
| deaths | 727 | 727 | 1.0000 | 0.00 % |

> **`G_D21` = −0.00188/week**

This is deliberately the **lagging** read: its two blocks are centred three weeks apart. Last
run it was the most positive read in the blend (+1.82 %/wk) because its comparison block still
contained the late-September trough; that block has now rolled out and the read is flat. WHO
external situation report 25's own 21-day comparison for 18 Oct – 7 Nov (**1 472 against
1 388, +5.5 %**) is one week older and is 7 cases above the series' own 1 465 for the same
window — the only numeric daylight between WHO and the series anywhere in this run, and far too
small to matter.

---

## 7. Deaths

### 7.1 The lag structure is read off the data, not assumed

Confirmed deaths split into **community deaths confirmed by post-mortem swab** — confirmed by
the same swab that confirms the *case*, hence contemporaneous with the case count by
construction — and **deaths of already-confirmed patients inside treatment centres**, which
follow confirmation by roughly a week. Over the last four weeks (parsed, days where both numbers
are published):

| week ending | community | treatment centre | (days) | series week |
|---|---|---|---|---|
| 2026-10-24 | 144 | 96 | 6 | 280 |
| 2026-10-31 | 175 | 87 | 7 | 262 |
| 2026-11-07 | 117 | 65 | 6 | 220 |
| **2026-11-14** | **146** | **99** | 7 | 245 |

> **`S_COMM` = 582 / 929 = 0.6265**

`CTE_SAME_WINDOW = 0.35` of the remainder is taken to fall in the same 7-day window, giving

> **`PSI_LAG_W` = 0.6265 + 0.3735 × 0.35 = 0.7572**

so the case base for deaths in a window is 0.7572 × that window's cases + 0.2428 × the cases of
seven days earlier, computed **day by day** — which is what makes the 8-day `+1` window work
without a fudge factor, and which lets the +1 lagged term use the *realised* daily case counts
of the anchor week rather than a forecast.

Note the composition shift inside the anchor week: the treatment-centre share rose (99 of 245,
40.4 %, against 65 of 182 = 35.7 % the week before), and on 14 November alone 22 of 36 deaths
were in treatment centres. That is consistent with more confirmed patients being in care (the
isolation census is up 20 %) and it is exactly what the lag kernel is for.

### 7.2 ψ′ = deaths per lag-weighted case

| week ending | deaths | lagged case base | ψ′ |
|---|---|---|---|
| 2026-09-12 | 300 | 588.0 | 0.5102 |
| 2026-09-19 | 224 | 502.1 | 0.4461 |
| 2026-09-26 | 202 | 413.7 | 0.4883 |
| 2026-10-03 | 213 | 457.1 | 0.4660 |
| 2026-10-10 | 222 | 444.4 | 0.4995 |
| 2026-10-17 | 225 | 466.6 | 0.4823 |
| 2026-10-24 | 280 | 501.2 | 0.5586 |
| 2026-10-31 | 262 | 504.5 | 0.5194 |
| 2026-11-07 | 220 | 465.1 | 0.4730 |
| **2026-11-14** | **245** | **455.3** | **0.5381** |

Two estimators, blended 50/50 by `PSI_LEVEL_BLEND_TREND`:

* exponentially weighted mean over 10 weeks, half-life 3 weeks (`PSI_WEEKS`, `PSI_HALFLIFE_W`)
  → **0.5076** (mean reversion);
* linear level+trend fit over the last 6 weeks, evaluated at the anchor week → **0.5208**, with
  a fitted trend of **+0.00360/week**.

> **`PSI0` = 0.50 × 0.5076 + 0.50 × 0.5208 = 0.5142**

The anchor week's own 0.5381 is **+1.17 sd above** the 10-week mean (0.4981, sd 0.0343). ψ′ has
oscillated between 0.446 and 0.559 over ten weeks with no trend, so a single high week is
treated as a draw, not a level shift — **the mirror image of last week's call, when the anchor
week's 0.4730 was 0.62 sd below the mean and the model held ψ′ up at 0.5054. That call was
right: the realised ψ′ came back at 0.5381.** This week the same rule pulls ψ′ *down*, from
0.5381 to 0.5142.

**Forward drift**, two components:

* trend: `PSI_TREND_DAMP = 0.30` × +0.00360 = **+0.00108/week** (cap `PSI_TREND_CAP` = 0.015);
* provincial mix: national ψ′ is a case-share-weighted mix of provincial fatality ratios. Using
  the provinces' own **cumulative** CFRs at the anchor from INSP N°184 (Ituri 7 858/3 715 =
  47.3 %, Nord-Kivu 2 860/1 590 = **55.6 %**, Haut-Uélé 523/223 = 42.6 %, Tshopo 107/33 = 30.8 %,
  residual 25 %), the weekly mix proxy ran **0.5036 → 0.5075 → 0.4944** over the three usable
  weeks, a raw drift of **−0.00463/week**, damped by `PSI_MIX_DAMP = 0.50` to **−0.00231/week**.
  It has flipped sign from last run (+0.00124) because Nord-Kivu — the highest-CFR province —
  fell from 47.2 % to 35.7 % of national confirmations.

> **total ψ′ drift = +0.00108 − 0.00231 = −0.00123/week**, capped at `PSI_TOTAL_DRIFT_CAP`
> = 0.030 and clamped to [`PSI_FLOOR`, `PSI_CEIL`] = [0.38, 0.64] on every path.

ψ′ therefore runs **0.5138 → 0.5131 → 0.5125 → 0.5118** across the four windows. On the central
path (before any event mixture) the *incident* ratio across the whole 29 days is
(270.4 + 233.8 + 232.6 + 231.5) / (526.5 + 455.1 + 453.5 + 452.0) = 968.3/1 887.1 = **51.3 %**,
against the series' own last four weeks at 1 007/1 921 = **52.4 %** — i.e. the model is not
asserting a severity change, only the arithmetic of the lag kernel and a modest mean reversion.

---

## 8. The Ituri death harmonisation (`P_HARMONISATION`) — cut again

**What happened.** INSP N°169, reporting day 2026-10-30, published cumulative national deaths of
**5 372** (CFR 51.6 %), stating that a harmonisation carried out on 29 October between the
national Data Management pillar and Ituri's incident-management team affected **97 % of Ituri's
health zones** and raised that province from **3 436 to 3 750** cumulative deaths. **Africa CDC
carried it into its continental situation report of 1 November 2026.**

**What has happened since, and why the probability falls 0.12 → 0.08.**

1. **INSP has now reported the un-harmonised track in fifteen consecutive sitreps** — N°170
   through N°184 (14 November, 5 568, CFR 48.9 %). The revision has not reappeared once in
   sixteen days.
2. **The processed series still carries the rejection.** The 2026-10-30 deaths cell holds 5 058
   and `DRC_numerical_data_daily_metadata.json` still records `github_value "5058"`,
   `parser_value "5372"`, `resolution "github_retained"`. **No new conflict has been logged for
   any date after 2026-11-06.**
3. Ituri's *provincial* cumulative deaths in N°184 are **3 715** — i.e. the province's own
   published series has climbed to within 35 of the harmonised 3 750 by ordinary accrual, which
   shrinks the unreconciled gap and with it the size of any future step.

It is **not** set to zero, because Africa CDC is still publishing the higher figure, the
underlying discrepancy was never formally withdrawn, and this outbreak has absorbed
harmonisations before (Nord-Kivu provincial databases on 22 July 2026; deaths by health zone on
26–27 July).

| parameter | value | basis |
|---|---|---|
| `P_HARMONISATION` | **0.08** (was 0.12) | fifteen consecutive reversions, an explicit pipeline rejection, and a shrinking gap, against a real discrepancy still being published by Africa CDC |
| `HARM_DEATHS_MEDIAN` | 314 | 5 372 − (5 026 + 32), the published national step net of that day's own deaths |
| `HARM_LOGSD` | 0.50 | the reconciled figure may differ, may be absorbed only partly, or another province could be harmonised. 90 % range ≈ 138–714 |
| `HARM_CASE_FRAC` | 0.0 | the exercise touched deaths only |

On each path, with probability 0.08 over the whole 29-day horizon, a one-off
`HARM_DEATHS_MEDIAN × exp(N(0, HARM_LOGSD²))` is added to whichever window contains a uniformly
drawn day in 1…29. Per window the probability is 0.08 × span/29, i.e. 2.2 % at +1 and 1.9 % at
+2…+4, which places the step just inside the top 5 % of each `new deaths` distribution — the
reason `hi90` for deaths still sits clear of `hi80` (at +1: hi80 338, hi90 377, against a median
of 275). Setting it to zero moves `hi90` at +1 from 377 to 354 and `cumulative deaths hi90` at
+4 from 6 943 to 6 857 (§13.3).

---

## 9. Which intervention effects the evidence supports inside the window

Assessed, not assumed either way.

* **Vaccination: no measurable effect on national reported counts in 29 days.** Ervebo use in
  DRC is compassionate and frontline-provider targeted. At the cutoff
  (INSP via `pharma_summary.json`, reporting days 2026-11-12 to 11-14): **Ituri 3 930 vaccinated**
  (1 686 women and 2 244 men, including 495 children aged 1–5), up from 3 023 on 5 November;
  **Haut-Uélé 1 809 (72 % of its active frontline-provider target)**, with deployment moving
  toward Gombari; **Bas-Uélé 2 260 of 2 500 doses received used**; **Tshopo** ~13 000 across two
  waves, with reporting completeness declining and daily numbers rarely reaching the 400/day
  objective; **Nord-Kivu** ~2 300 at the start of the month against a 36 070 provincial target.
  Roughly **22 000 people in total**, in provinces with millions of residents and ~456
  confirmations a week, concentrated on health workers rather than on the community chains that
  drive the ~63 % community-death share. Cross-protection of a Zaire-vectored vaccine against
  the Bundibugyo strain is **being studied (the PARTNERS and TUMAINI work in Ituri), not
  established**. → `PHARMA_EFFECT_PER_WEEK = 0.0`.
* **Therapeutics: no measurable effect on national reported counts in 29 days.** In Tshopo,
  cumulative experimental treatment reached **709 persons** by 14 November, of whom **68
  confirmed cases** (3 MBP134, 58–65 remdesivir — the two statements in the same report
  disagree) plus 614–628 post-exposure-prophylaxis recipients. 68 treated cases cannot move a
  national confirmed-death count of ~245/week inside 29 days, and the cohort is heavily selected
  (patients who reach a centre alive). Any effect is inside the ψ′ uncertainty, not a separate
  term.
* **Non-pharmaceutical response: close to neutral this week, and that is a change.**
  *For control:* laboratory throughput up 25.6 % with positivity down 19.8 %; the isolation
  census up from 1 015 to 1 221; contact follow-up rates recovering (80.6 % weekly for 1–7
  November → 80.9–85.5 % daily in mid-November); points of control reactivated in Viadana
  (Bas-Uélé) and planning under way for six more in Haut-Uélé; 30 laboratories reporting with
  >5 000 samples/day of stated capacity.
  *Against control:* the 21-day active-health-zone share went **back up** from 67.2 % to
  **76.1 %**; a 68th health zone (**Watsa**) was affected on 11 November and **Kambala** (Ituri)
  reactivated after four and a half months; Nord-Kivu household decontamination is weak and
  getting weaker (26.7–42.9 % of identified households over 10–14 November, with kits not
  provided); on 13 and 14 November **none** of the suspected cases detected at the crossings was
  transferred to a transit or treatment centre in any province, and none of the bodies
  intercepted in Ituri was swabbed or secured; the Kasenyi treatment-centre providers are on
  strike over non-payment; a blood stock-out persists in Ituri; the Yakoma laboratory
  (Nord-Ubangi) is non-operational, blocking 51 pending samples; Bafwasende activities remain
  suspended for insecurity; and contact follow-up is still 10–15 pp below target.
  The evidence does **not** support imposing a turning point inside the window, and it supports
  less of a control tilt than last week.
  → `P_CONTROL = 0.30` at `G_CONTROL = −0.095`/week from +2, against `P_EXPANSION = 0.27` at
  `G_EXPANSION = +0.095` (was 0.33 / 0.25 last run).

---

## 10. Central path — the arithmetic

### 10.1 Growth blend

| read | value | %/week | weight |
|---|---|---|---|
| `G_BASE` — persistence: next week looks like this week | **+0.00000** | 0.00 | **0.45** |
| `G_TOP` — window ensemble, 4–12 wk OLS + 28–77 d GLM (§4) | −0.00429 | −0.43 | 0.28 |
| `G_BU` — provincial bottom-up (§5) | −0.03456 | −3.40 | 0.08 |
| `G_LAB` — throughput × positivity (§6.1) | −0.01291 | −1.28 | 0.09 |
| `G_D21` — own 21-day aggregate (§6.2) | −0.00188 | −0.19 | 0.10 |
| pharmaceutical effect (§9) | 0.00000 | 0.00 | — |

> **`G_CEN` = 0.45 × 0 + 0.28 × (−0.00429) + 0.08 × (−0.03456) + 0.09 × (−0.01291) + 0.10 ×
> (−0.00188) = 0 − 0.001201 − 0.002765 − 0.001162 − 0.000188 = −0.00532/week (−0.53 %/week)**

**The weights are the central judgement call of this run.** `W_BASE = 0.45` on a zero-growth
read (raised from 0.40) rests on the outbreak-specific rolling-origin evidence that a
recent-increment baseline was the most accurate point forecaster for confirmed cases at every
horizon, with optimal ensemble weight 0.8–0.9, *and* on the fact that the one read with the most
mechanism behind it (`G_BU`) has now been scored at one week and was wrong by −5.4 % (§5). I do
not go to 0.85 because the structural reads carry information a baseline discards, and because
the same evaluation found the baseline's own intervals too narrow — a problem the other reads
help with precisely by disagreeing. The 0.07 taken off `G_BU` is split between `W_BASE` (+0.05)
and `W_D21` (+0.01, from 0.09) with `W_TOP` up 0.01.

### 10.2 Level

`LEVEL_BLEND_EWMA = 0.28`: 72 % of the level is the anchor week itself, 28 % an exponentially
weighted mean over six weeks (half-life 2 weeks) = **469.9**.

> **L0 = 0.72 × 456 + 0.28 × 469.9 = 328.3 + 131.6 = 459.89 cases/week**

This is a guard, not a view, and it is symmetric: it pulled *down* from 509 in late October and
it pulls *up* from 456 now. Setting `LEVEL_BLEND_EWMA = 0` would give L0 = 456 and a `+1` median
of 528 instead of 532; setting it to 0.50 gives 536 (§13.3).

### 10.3 Daily intensity and the four windows

The damped trend is applied continuously: the instantaneous weekly growth rate at day *d* is
`G_CEN × PHI^(d/7)` with `PHI = 0.85`, so the cumulative log-growth from the anchor to day *d* is
`G_CEN × (PHI^(d/7) − 1)/ln PHI`. Day-of-week factors (estimated over the eight weeks to the
anchor, damped halfway to 1 by `DOW_DAMP = 0.50` because with n = 8 per weekday the largest raw
factor is only ~1.1 se from 1, then renormalised to mean 1) multiply λ. The level constant A₀ is
fixed by requiring the back-cast over days −6…0 to reproduce L0 exactly (A₀ = 65.539 cases/day).
The instantaneous rate decays from **−0.52 %/week** at day 1 to **−0.27 %/week** at day 29.

Damped day-of-week factors: Mon 1.004, Tue 0.962, Wed 1.043, Thu 0.985, Fri 0.983, Sat 0.964,
Sun 1.059.

| | days | day-of-week sum | central case total | weekly-equivalent |
|---|---|---|---|---|
| +1 | 1–8 | **8.0590** | **526.5** | 460.7 |
| +2 | 9–15 | 7.0000 | **455.1** | 455.1 |
| +3 | 16–22 | 7.0000 | **453.5** | 453.5 |
| +4 | 23–29 | 7.0000 | **452.0** | 452.0 |

### 10.4 Central deaths

Day by day, μ(d) = ψ′(d) × [0.7572 λ(d) + 0.2428 λ(d−7)], with λ(d−7) taken from the **realised**
daily confirmations where d−7 ≤ 0:

| | case total | lag-weighted base | ψ′ | central deaths |
|---|---|---|---|---|
| +1 | 526.5 | 526.2 | 0.5138 | **270.4** |
| +2 | 455.1 | 455.6 | 0.5131 | **233.8** |
| +3 | 453.5 | 453.9 | 0.5125 | **232.6** |
| +4 | 452.0 | 452.4 | 0.5118 | **231.5** |

### 10.5 Why the published medians differ from the central path

Published medians are 532 / 460 / 458 / 457 for cases against the central 526.5 / 455.1 / 453.5 /
452.0, and 275 / 238 / 238 / 237 for deaths against 270.4 / 233.8 / 232.6 / 231.5. Two
median-moving terms account for the gap; every other stochastic term is symmetric in logs and
therefore median-preserving. Re-running the identical model with
`P_BACKLOG_PER_WEEK = P_HARMONISATION = 0` and the same seed isolates them exactly:

| | +1 | +2 | +4 | cum. cases +4 | cum. deaths +4 |
|---|---|---|---|---|---|
| **published** | **532** / **275** | **460** / **238** | **457** / **237** | **13 308** | **6 582** |
| no events at all | 525 / 270 | 453 / — | 446 / 229 | 13 261 | 6 537 |
| `P_HARMONISATION` = 0 only | 533 / 274 | 460 / — | 457 / 235 | 13 310 | 6 565 |

* the **case backlog mixture**: with probability `P_BACKLOG_PER_WEEK × span/7` a window gains
  `BACKLOG_MEDIAN = 115 × exp(N(0, 0.55²))` extra cases and 0.60 of that in deaths. Its only
  precedent is 2026-07-22 (+369 / +236), 17 weeks ago, and `P_BACKLOG_PER_WEEK` is cut
  0.10 → 0.09 for one more clean week. It is worth **+7** on new cases at +1 and **+47** on
  cumulative cases at +4;
* the **harmonisation mixture** on deaths (§8), worth **+1** on new deaths at +1 and **+17** on
  cumulative deaths at +4.

---

## 11. Scoring the prior runs, and what changed because of it

### 11.1 The 2026-11-10 run against what has since been reported — **as required by the brief**

The 2026-11-10 run was anchored at **2026-11-07 (10 920 / 5 323)** and its `+1` horizon was
**2026-11-15**, one day past the end of the current series. Seven of its eight days *are*
observable (2026-11-08 … 11-14), so the script scores the observed 7-day increment against
**7/8 of each published quantile**:

| metric | observed, 7 days | prior run's pro-rata median | percentile of the observation |
|---|---|---|---|
| cases | **456** | 465.5 | **~42** |
| deaths | **245** | 238.0 | **~58** |

**Read: the 2026-11-10 run was well centred on both metrics** — the first run in six weeks of
which that is true. Its case median implied 65.1 cases/day against the series' 65.1/day; its
death median implied 34.0/day against 35.0/day. The recalibration applied on 2026-11-10
(central path cut from +1.36 %/wk to −0.63 %/wk, ψ′ cut from 0.5191 to 0.5054,
`P_HARMONISATION` cut 0.30 → 0.12) worked. **This run therefore does not re-cut the level; it
re-cuts the *reasons*.**

The earlier runs are now more fully scorable:

| run | scorable `new` rows | mean percentile of the observation |
|---|---|---|
| 2026-09-29 | 8 | 81.2 |
| 2026-10-06 | 8 | 61.9 |
| 2026-10-13 | 8 | 66.2 |
| 2026-10-20 | 6 | 51.7 |
| 2026-10-27 | 4 | 22.5 |
| 2026-11-03 | 2 | 12.5 |
| 2026-11-10 (partial, +1 only) | — | ~50 |

The method family went from systematically **too low** (while the series climbed out of the
late-September trough) to systematically **too high** (as it rolled over into the plateau) and
has now returned to centre. That arc — the classic signature of a trend-following central path
crossing a turning point — is the reason this run puts more weight on persistence and less on
the structural reads.

### 11.2 Coverage and the width recalibration

Restricting to runs issued with the current 19-quantile schema (2026-09-29 onward), **36 `new`
rows** are now fully scorable:

| band | covered / n | empirical | implied width factor |
|---|---|---|---|
| 10 % | 4 / 36 | 11.1 % | 0.899 |
| 20 % | 10 / 36 | 27.8 % | 0.713 |
| 30 % | 16 / 36 | 44.4 % | 0.654 |
| 40 % | 19 / 36 | 52.8 % | 0.729 |
| 50 % | 22 / 36 | **61.1 %** | **0.783** |
| 60 % | 27 / 36 | 75.0 % | 0.732 |
| 70 % | 32 / 36 | 88.9 % | 0.651 |
| 80 % | 34 / 36 | 94.4 % | 0.669 |
| 90 % | 36 / 36 | **100.0 %** | **0.669** |

The implied factor is z(nominal)/z(empirical) under a Gaussian predictive shape, with 100 %
coverage clipped to 35.5/36 so the inversion is finite. Averaging the 50 % and 90 % bands gives
**0.7257**, and only `CAL_APPLY = 0.30` of that is applied, clamped to [0.85, 1.35]:

> **CAL = 1 + 0.30 × (0.7257 − 1) = 0.9177**

`CAL` rescales each quantile's distance from the median, so it cannot disturb ordering or move
the median. The restraint is deliberate: 36 rows from 6 runs are strongly correlated (the six
run-level mean percentiles above have sd 0.266 against a uniform 0.289, on n = 6); part of the
measured over-coverage reflects the *centring* bias that the 2026-11-10 run already removed, so
it will not repeat in the same form; and the rolling-origin evaluation warns that a
baseline-anchored central path — which this now largely is — tends to come with intervals that
are too narrow. `CAL_APPLY = 0` would leave `new deaths +1 hi90` at 386 instead of 377;
`CAL_APPLY = 1` would take it to 369 (§13.3).

### 11.3 What changed as a result

1. **The central path barely moves: −0.63 %/week → −0.53 %/week, and L0 459.7 → 459.9.** At the
   three overlapping horizons the cumulative case medians change by −0.09 %, −0.06 % and −0.01 %
   and the death medians by +0.07 %, +0.02 % and −0.11 %. The new week landed on the previous
   central path.
2. **But the composition of the blend changed, because `G_BU` was scored and missed.** `W_BU`
   is cut **0.15 → 0.08** (§5) and `W_BASE` raised **0.40 → 0.45**. Had I kept last week's
   weights, `G_CEN` would be −0.77 %/week and the +4 cumulative case median 13 298 instead of
   13 308 — i.e. the re-weighting is worth +0.1 %, which is the point: it changes what the
   forecast *rests on*, not where it sits.
3. **`G_LAB` flipped from +0.36 % to −1.28 %/week**, because throughput jumped 25.6 % and
   positivity fell 19.8 %. I did **not** let that become the story, because the denominator is
   contaminated by re-samples and the week has five of seven published days; `W_LAB` stays at
   0.09 and the sensitivity table shows deleting the read entirely moves the +4 cumulative case
   median by +0.03 %.
4. **ψ′ rises 0.5054 → 0.5142 and its drift flips from +0.00274 to −0.00123/week.** The level
   rises because the realised ψ′ came in at 0.5381; the drift flips because Nord-Kivu — the
   highest-CFR province, 55.6 % — fell from 47.2 % to 35.7 % of national confirmations.
5. **The regime tilt is pulled back toward neutral** (`P_CONTROL` 0.33 → 0.30, `P_EXPANSION`
   0.25 → 0.27) because the geographic contraction that justified the tilt has reversed: the
   21-day active-health-zone share went 67.2 % → 76.1 %, a 68th zone was affected, and Kambala
   reactivated after four and a half months.
6. **`P_HARMONISATION` is cut 0.12 → 0.08** and **`P_BACKLOG_PER_WEEK` 0.10 → 0.09** on another
   clean week (§8, §10.5).
7. **The intervals are narrowed by 8.2 %** (`CAL` 0.9140 → 0.9177, i.e. almost unchanged, now
   computed from 36 rows rather than 28).
8. **The auxiliary tables are now parsed from the repository's JSON rather than transcribed**
   (§1.4), and the parse is reconciled against the series. This caught a genuine transcription
   error in this run's own first draft (the week to 2026-10-24 death split) and surfaced five
   real narrative-vs-series discrepancies that are now disclosed.

---

## 12. Uncertainty, and how it changes across horizons

One joint predictive distribution: **120 000 Monte-Carlo paths**, each of which draws a full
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
* a **per-window publication shock** (`SD_REPORT`) and **gamma-Poisson reporting noise** —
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
| `SD_RW` | 0.055 | fresh step per window. The weekly case totals change by sd(log) ≈ 0.126 week on week over twelve changes (≈0.084 over the last six); gamma-Poisson reporting noise accounts for ~0.10, leaving ~0.07–0.09 of genuine rate innovation, split between these two terms |
| `P_CONTROL` / `G_CONTROL` | 0.30 / −0.095 | from +2. ±9.5 %/week sustained reproduces this series' own largest multi-week swings: −18 %/week for two weeks to 2026-09-26, +17 %/week for two weeks to 2026-08-15 |
| `P_EXPANSION` / `G_EXPANSION` | 0.27 / +0.095 | magnitudes symmetric so the mixture **widens** without moving the median; only the probabilities differ |
| `SD_REPORT` | 0.055 | one per window: publication-calendar risk (2026-11-02 had no sitrep; 2026-10-07/08 were blank; 2026-10-03 had none) |
| `NB_SIZE_CASES` / `NB_SIZE_DEATHS` | 120 / 160 | gamma-Poisson reporting noise, ~10 % weekly CV each; daily quasi-Poisson dispersion is 2.2–2.9 across the GLM windows |
| `PSI_SPREAD` / `PSI_WALK` | 0.050 / 0.040 | sd(ψ′) across the ten weeks in §7.2 is 0.0343 on a level of 0.4981, a log CV of ≈0.069, which these two reproduce between them |
| `P_BACKLOG_PER_WEEK`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.09/week, 115, 0.55, 0.60 | the only comparable event is 2026-07-22 (+369 / +236) |
| `P_HARMONISATION`, `HARM_DEATHS_MEDIAN`, `HARM_LOGSD` | 0.08 over 29 d, 314, 0.50 | §8 |
| `DOW_DAMP` | 0.50 | raw weekday factors are ~1.1 se from 1 on n = 8 each |
| `CAL` | 0.9177 | §11.2 |

**How the width changes across horizons, and why.**

| horizon | new cases, 90 % band | ratio hi/lo | new deaths, 90 % band | ratio hi/lo |
|---|---|---|---|---|
| +1 (8 d) | 433 – 678 (median 532) | 1.57 | 221 – 377 (median 275) | 1.71 |
| +2 | 355 – 614 (median 460) | 1.73 | 182 – 337 (median 238) | 1.85 |
| +3 | 325 – 663 (median 458) | 2.04 | 168 – 358 (median 238) | 2.13 |
| +4 | 292 – 727 (median 457) | 2.49 | 151 – 393 (median 237) | 2.60 |

* **+1 is the tightest** because only ~1.1 weeks of rate error has accumulated, the regime
  mixture has not yet activated, and three of the eight days have already elapsed (unreported,
  but their epidemiology is fixed). The width is deliberately close to the *naive-persistence*
  error of this series: sd(log weekly change) = 0.126 gives a ×1.23/÷1.23 band, a ratio of
  ≈1.52 for a 7-day window. 1.57 is **wider than a 7-day window would be**, because the window
  is 8 days: count noise scales with the window and one extra day of growth uncertainty is
  carried. In levels, `lo90` = 433 over 8 days is 54.1 cases/day (−17 % on the anchor week) and
  `hi90` = 678 is 84.8/day (+30 %).
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen sharply and asymmetrically**, because the persistent offset and the regime
  shift both compound linearly in the exponent. At +4 the 5th and 95th percentiles of new cases
  correspond to **−10.5 %/week and +12.4 %/week sustained for four weeks** against the anchor
  week's 456 — both inside, but not far inside, what this series has actually done. The right
  tail is fatter: that is lognormal geometry plus the backlog term, not an extra assumption. The
  extra width at +4 is also deliberate on external grounds: the rolling-origin evaluation of
  this outbreak stopped at 21 days and judged 28-day forecasts untestable.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 2.60 against cases'
  2.49) because ψ′ carries its own two shock terms *and* the deaths rows carry the harmonisation
  branch. The gap is narrower than last run (2.60 vs 2.68) — the consequence of cutting
  `P_HARMONISATION` again. At +1, `hi90` = 377 is where the harmonisation branch (the top 2.2 %)
  begins; everything at `hi80` = 339 and below is the ordinary branch. A reader confident the
  harmonisation will never be reinstated should use the `P = 0` figures in §13.3.
* **Cumulative bands are much tighter in relative terms** (cases at +4: 12 907–13 862 around
  13 308, i.e. +4.2 % / −3.0 %) because 11 376 of the cumulative total is already known. The
  cumulative quantiles are *not* the sums of the `new` quantiles: they are the marginal
  quantiles of the accumulated paths. Only at `+1` does the identity hold at every quantile, and
  the script imposes it exactly.

---

## 13. The forecast

Anchor 2026-11-14: **11 376** confirmed cases, **5 568** confirmed deaths.

### 13.1 Median trajectory

| horizon | date | days | new cases | cum. cases | new deaths | cum. deaths |
|---|---|---|---|---|---|---|
| +1 | 2026-11-22 | 8 | **532** | **11 908** | **275** | **5 843** |
| +2 | 2026-11-29 | 15 | **460** | **12 376** | **238** | **6 088** |
| +3 | 2026-12-06 | 22 | **458** | **12 844** | **238** | **6 333** |
| +4 | 2026-12-13 | 29 | **457** | **13 308** | **237** | **6 582** |

Implied cumulative reported CFR at +4: **49.46 %** (48.95 % at the anchor), a rise of +0.51 pp
over four weeks. The series itself moved +0.20 pp in the last week alone, so this is on the
conservative side; re-running with `P_HARMONISATION = 0` gives 6 565/13 310 = 49.32 %, so
**+0.14 pp of the rise is the harmonisation mixture** and the remaining +0.37 pp is ψ′ against a
slightly falling case path.

For comparison with last week at the overlapping horizons:

| | this run | 2026-11-10 run | change | (prior run's 90 % band) |
|---|---|---|---|---|
| cum. cases 2026-11-22 | 11 908 | 11 919 | −0.09 % | 11 750 – 12 150 |
| cum. cases 2026-11-29 | 12 376 | 12 384 | −0.06 % | 12 118 – 12 737 |
| cum. cases 2026-12-06 | 12 844 | 12 845 | −0.01 % | 12 446 – 13 397 |
| cum. deaths 2026-11-22 | 5 843 | 5 839 | +0.07 % | 5 742 – 6 057 |
| cum. deaths 2026-11-29 | 6 088 | 6 087 | +0.02 % | 5 933 – 6 390 |
| cum. deaths 2026-12-06 | 6 333 | 6 340 | −0.11 % | 6 111 – 6 735 |

Every new median sits almost exactly on the prior run's own median — the appropriate revision
for one new week of data that came in at the 42nd/58th percentile of that run's `+1`
distribution.

### 13.2 90 % intervals

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| new cases | 433 – 678 | 355 – 614 | 325 – 663 | 292 – 727 |
| cum. cases | 11 809 – 12 054 | 12 209 – 12 603 | 12 578 – 13 195 | 12 907 – 13 862 |
| new deaths | 221 – 377 | 182 – 337 | 168 – 358 | 151 – 393 |
| cum. deaths | 5 789 – 5 945 | 5 992 – 6 265 | 6 183 – 6 594 | 6 357 – 6 943 |

The CSV carries all nine central intervals (10 %, 20 %, …, 90 %) for each of the 16 rows.

### 13.3 Sensitivity of the published numbers to every judgement call

Each row re-runs the identical script with one parameter block changed and the seed unchanged
(`--no-write NAME=VALUE …`). Where a weight is moved, another is moved to keep the blend summing
to 1, as noted.

| variant | newC +1 | newC +2 | newC +4 | cumC +4 | newD +1 (hi90) | newD +4 | cumD +4 (hi90) |
|---|---|---|---|---|---|---|---|
| **published** | **532** | **460** | **457** | **13 308** | **275 (377)** | **237** | **6 582 (6 943)** |
| no events (backlog = harmonisation = 0) | 525 | 453 | 446 | 13 261 | 270 (330) | 229 | 6 537 (6 812) |
| `P_HARMONISATION` = 0.00 | 533 | 460 | 457 | 13 310 | 274 (354) | 235 | 6 565 (6 857) |
| `P_HARMONISATION` = 0.12 (last run's) | 532 | 461 | 457 | 13 309 | 276 (392) | 238 | 6 591 (6 982) |
| `W_BASE` = 0.20 / `W_TOP` = 0.53 | 532 | 459 | 456 | 13 303 | 275 (377) | 236 | 6 579 (6 940) |
| `W_BASE` = 0.65 / `W_TOP` = 0.08 | 533 | 461 | 458 | 13 311 | 275 (377) | 238 | 6 583 (6 945) |
| `W_BU` = 0.15 (last run's) / `W_BASE` = 0.38 | 531 | 458 | 454 | 13 298 | 275 (376) | 235 | 6 577 (6 937) |
| `W_LAB` = 0.00 / `W_BASE` = 0.54 | 533 | 461 | 459 | 13 312 | 276 (377) | 238 | 6 584 (6 945) |
| `LEVEL_BLEND_EWMA` = 0.00 (L0 = 456) | 528 | 457 | 453 | 13 292 | 273 (375) | 235 | 6 574 (6 933) |
| `LEVEL_BLEND_EWMA` = 0.50 (L0 = 462.9) | 536 | 463 | 460 | 13 320 | 277 (379) | 239 | 6 588 (6 950) |
| no regime tilt (0.285 / 0.285) | 532 | 461 | 461 | 13 315 | 275 (377) | 239 | 6 585 (6 946) |
| ψ′ from the EW mean alone (0.5076) | 532 | 460 | 457 | 13 308 | 272 (373) | 234 | 6 569 (6 927) |
| ψ′ from level+trend alone (0.5208) | 532 | 460 | 457 | 13 308 | 279 (381) | 240 | 6 594 (6 958) |
| `PHI` → 1 (undamped trend) | 532 | 460 | 455 | 13 304 | 275 (377) | 236 | 6 580 (6 940) |
| `CAL_APPLY` = 0 (no narrowing) | 532 | 460 | 457 | 13 308 | 275 (386) | 237 | 6 582 (6 975) |
| `CAL_APPLY` = 1 (full narrowing) | 532 | 460 | 457 | 13 308 | 275 (369) | 237 | 6 582 (6 916) |

**Across the whole plausible range of every judgement call the medians move by at most ~1.5 %,
and the +4 cumulative case median by at most 0.4 %.** The forecast is not resting on any one
parameter: it rests on the anchor level (456 cases, 245 deaths) and on a near-flat growth read,
and the parameters govern the *width* and the *tails* far more than the centre. The two largest
movers are the event mixtures (which are the honest price of the one backlog dump and the one
unreconciled harmonisation in this outbreak's history) and `LEVEL_BLEND_EWMA` (±0.8 % on the
+1 median).

---

## 14. Where the data were too thin for a defensible forecast

* **The two unpublished laboratory days (2026-11-10 and 11-11).** They are the anchor week's two
  highest-case days (72 and 83), so scaling the five published days to a 7-day basis probably
  *under*states throughput and *over*states the positivity fall. I did not adjust for this; I
  down-weighted the read instead (`W_LAB = 0.09`) and said so in §6.1.
* **The composition of the sample denominator.** INSP reports new, re-sampled and post-mortem
  samples separately only for some provinces on some days, so a clean "new living samples"
  denominator cannot be built for the nation. Without it, the measured positivity fall is an
  upper bound on the fall in case-finding yield, and no stronger claim is made from it.
* **Province-level forecasting.** With five weekly points per province and week-on-week swings
  of ±25 % in Nord-Kivu and Ituri alike, the provincial series cannot support a trend estimate
  that the national series does not already contain. `G_BU` is kept at weight 0.08 as a
  composition signal, with ±15 % caps, and nothing finer than province is used.
* **The 21-day active-health-zone share.** The reversal from 67.2 % to 76.1 % is informative
  about geographic contraction stopping, but the two WHO windows overlap by two weeks and the
  denominators differ (67 zones then, 68 now), so it is used qualitatively in §9 to set the
  regime tilt, never as a growth read.
* **The five narrative-vs-series discrepancies in §1.4**, one of them 10 cases (2026-10-21).
  These are not reconciled here; the series is used, and the provincial splits are used only
  through shares rescaled to it.
* **Any effect of vaccination or therapeutics on national counts inside 29 days.** ~22 000
  people vaccinated, almost all frontline providers, and 68 confirmed cases treated in one
  province, against ~456 confirmations a week nationally. There is no basis in the available
  population-level data for a separate term, and one is not fitted; the possibility is inside
  the regime mixture's control branch, not in the median.

---

## 15. Self-check

Run by the script (113 assertions, all passing) and independently re-verified against the written
file:

* header byte-identical to `forecasts/numbers/2026-11-10_full.csv`; **16 data rows**; 16 distinct
  metric × type × horizon combinations; `country` = `DRC` on every row;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row; all values non-negative
  integers;
* `days_from_anchor` = 8, 15, 22, 29; every `horizon_date` a Sunday; +1 strictly after
  `forecast_date`; `new` covers **8 days at +1** and **7 days at +2…+4**;
* every cumulative quantile ≥ the anchor and non-decreasing across horizons; at `+1`,
  cumulative = anchor + new **at every one of the 19 quantiles** (imposed exactly after
  rounding);
* the file on disk matches the rows the script built;
* the parse of the INSP summaries reconciles with the reference series (30/35 daily case totals
  exact, 26/26 death splits within 1), and every weekly provincial rescale factor is sane;
* two consecutive runs write a byte-identical CSV (md5 `2984acff3875c2a85210de981698f30d`).

