# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-11-03 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-11-03T01:05Z — nothing published after that time is used
**Output CSV** `forecasts/numbers/2026-11-03_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical header to `forecasts/numbers/2026-10-27_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-11-03_numbers_model.py` — deterministic (seed 20261103,
150 000 Monte-Carlo paths), pure standard library, no network. It prints the whole
derivation, scores every prior run, and exits non-zero if any self-check fails:

```
python3 reasoning/code/2026-11-03_numbers_model.py
```

Every value in the CSV is produced by that script; no forecast number is typed in by hand.
Each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Two consecutive runs
reproduce the CSV byte-for-byte (md5 `12ee39ecbe622c1393a3e5634f620903`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in that series. Probable and suspected cases
are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables.

---

## Headline

**The rise has stopped; the big new uncertainty is a reporting artefact, not transmission.**
National weekly confirmations over the five anchor-aligned (Saturday-ending) weeks to
2026-10-31 ran **477 → 434 → 477 → 509 → 503**, and weekly confirmed deaths
**213 → 222 → 225 → 280 → 262** — two flat weeks at the top of a recovery out of the
late-September trough. The epicentre is now *shrinking*: Ituri's weekly confirmations fell
**280 → 261 → 233** over the last three weeks while Nord-Kivu rose **153 → 225 → 228** and is
within four cases a week of Ituri. Laboratory throughput, which jumped 16 % in the previous
anchor week, **fell back 12.6 %** (3 563 → 3 114 samples) while positivity rose (14.29 % →
16.15 %), so the two factors cancelled and the case count barely moved. The alert
backlog that was the main upside risk a week ago has cleared (Nord-Kivu carried 626 unverified
alerts on 23 Oct; nationally on 31 Oct, 3 209 of 3 246 alerts were verified and only 12
validated suspects were left uninvestigated). The central path is therefore
**+1.36 %/week at the anchor, damped to +0.74 %/week by +4** — half the previous run's
+2.73 %/week. DRC cumulative confirmed cases **10 467 → 12 678** (90 % 12 115–13 530) and
deaths **5 103 → 6 372** (90 % 6 016–6 959) by 2026-11-29.

**The new feature of this run is an explicit retrospective-harmonisation term on deaths.** INSP
situation report N°169 (reporting day 30 Oct) published national cumulative deaths of **5 372**
and a CFR of **51.6 %**, incorporating a data-harmonisation exercise carried out on 29 October
between the national data-management pillar and Ituri's incident-management team that touched
**97 % of Ituri's health zones** and raised the province from **3 436 to 3 750** cumulative
deaths. INSP's **N°170 did not carry it forward** — it reports 5 103, exactly the
un-harmonised track — and the processed series consequently has a hole at 2026-10-30 for
deaths. But **Africa CDC carried the revision into its continental brief of 1 November 2026**.
A reinstated harmonisation would add roughly **+314 confirmed deaths in a single publication
day**, more than a normal week. This is modelled as a 30 %-probability one-off step
(`P_HARMONISATION`), and it is the reason the deaths rows have a much fatter upper tail than
the case rows at every horizon.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, the weekly table, every growth fit, the death ratio, the isolation census, and the scoring of every prior run |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each ingested sitrep (post/PDF URL, report number) and confirmation that the 2026-10-30 raw deaths value was **5372** and was dropped from the processed series |
| `data/spread-summaries/spread_summary.json` (DRC country record, 142 530 chars; Ituri, Nord-Kivu, Haut-Uélé, Nord-Ubangi province records) | INSP situation reports **N°146–N°170** quoted verbatim: daily **provincial** case splits and the daily **community-vs-CTE** death split (§4, §7), daily samples analysed and positivity, cumulative totals, the Ituri harmonisation narrative (§8), the WHO AFRO weekly external situation report 23 aggregate, Africa CDC situation reports Nos 153/154/159 |
| `data/npi-summaries/npi_summary.json` | national daily **samples analysed / positivity** 22 Sep – 31 Oct (§5); the national alert pipeline and its backlog; contacts under follow-up; points of entry/control; decontamination, triage and burial coverage; security incidents |
| `data/context-summaries/context_summary.json` | the `surveillance_data_quality` record for Ituri dated 2026-10-29 that documents the harmonisation and its adoption by Africa CDC; surveillance, health-system, security and funding context |
| `data/pharma-summaries/pharma_summary.json` | vaccination and therapeutics status to 2026-10-31 (§9) |
| `forecasts/numbers/*_full.csv` (14 files) and `reasoning/2026-10-27_numbers-forecast-full.md` | prior forecasts, scored in §11 |

`data/processed/uganda/*.csv` were not used: Uganda's outbreak was declared over on 2026-08-27
and this deliverable is DRC-only. Other countries — the Kenya cluster (9 confirmed, 2 deaths),
the Nigeria case, the Swiss medical evacuation — enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted. The previous run is read directly from
`forecasts/numbers/2026-10-27_full.csv` and `reasoning/2026-10-27_numbers-forecast-full.md`,
and is scored in §11.1.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-11-03

| Source | URL | Used for |
|---|---|---|
| "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation …", medRxiv preprint 2026.07.28.26359159 (fetched 2026-11-03; preprint, not peer reviewed) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | **the forecast-method evidence this run leans on hardest.** A recent-increment **baseline** gave the most accurate point forecasts for confirmed cases, with optimal ensemble weight **≈0.8–0.9 on the baseline at every horizon**; for deaths the optimal blend was near-even (0.5–0.6) and the ensemble beat both components at every horizon (7-day WIS 24.8 baseline / 20.5 Bayesian / **17.9 ensemble**); the baseline's own intervals were "often too narrow"; **Gompertz saturating growth had the worst interval coverage at every horizon and for both outcomes** (80 % coverage ≈26–34 % for cases, 0–24 % for deaths); recalibration lifted Bayesian 80 % coverage for cases 60 %→80 % at 7 d and 41 %→77 % at 14 d, and for deaths 33 %→96 % at 7 d; **7, 14 and 21 days were evaluated and 21 days judged the longest reliable operational horizon — 28-day forecasts could not be tested fairly**. This motivates (a) the large persistence weight `W_BASE = 0.35`, (b) no saturating curve, (c) only a modest narrowing in §11.3 despite generous measured coverage, and (d) the extra width at +4 |
| UK HSA, "Outbreaks under monitoring: week 43 (week ending 25 October 2026)", gov.uk, updated 2026-10-29 (retrieved 2026-11-03; week 44 not published at the cutoff) | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-43-week-ending-25-october-2026 | **independent cross-check of the reference series**: 10 060 confirmed cases / 4 887 confirmed deaths as of 2026-10-25, +508 cases and +285 deaths on the week. The in-repo series gives exactly 10 060 / 4 887 at 2026-10-25 and exactly +508 / +285 over the 7 days to that date. **No disagreement.** |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22) | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only: a branching-process model calibrated to deaths as of 24 May gave a 65 % chance of >20 000 cases within 3 months at 20 % isolation coverage, falling to ≈5 % chance of ≥10 000 cases at 70 % coverage. Calibrated five months before the anchor; used **only** to place the isolation-coverage lever qualitatively, not to set any number |
| Research Square preprint, SEIDR model of the 2026 BDBV outbreak | https://www.researchsquare.com/article/rs-10980908/v1 | high-level parameter context: R₀ ≈ 1.83 (95 % CI 1.81–1.84) as of 2026-07-31 — still above 1, i.e. no basis for imposing a decline |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §11.3 (`CAL`) |

ECDC's week-44 communicable-disease-threats report was sought and is **not published at the
cutoff** (its week-43 edition covers data to 24 October and adds nothing to the UK HSA
cross-check). WHO AFRO external situation report **24** is likewise not published at the
cutoff; report 23 (data to 2026-10-19) is quoted from the in-repo summaries and is now 12 days
stale, so §6 recomputes the same 21-day comparison from the reference series itself.

**No web source supplied a current-outbreak count that is used as data**, and where an external
source can be compared with the reference series (UK HSA at 2026-10-25) it agrees exactly. The
**one external disagreement found this run is the Africa CDC brief of 1 November 2026**, which
carries Ituri at 3 750 cumulative deaths and a national CFR of 51.6 % — i.e. the harmonised
track — while the reference series stays on the un-harmonised track at 5 103 / 48.75 %. That
disagreement is not resolved in favour of either side: it is carried into the forecast as the
explicit `P_HARMONISATION` term (§8). Nothing was taken from any source about laboratory
methods, specimen handling, diagnostics, clinical treatment or any other protocol-level detail;
where a source mixes such material with public-health context, only the high-level
population-level finding was used.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-10-31** (a **Saturday**):

| | value |
|---|---|
| `anchor_date` | **2026-10-31** |
| `national_cumulative_confirmed_cases` | **10 467** |
| `national_cumulative_confirmed_deaths` | **5 103** |
| implied cumulative reported CFR | **48.7532 %** |

Both are asserted against the supplied runtime frame in section A of the script, which also
asserts that 2026-10-31 is the last date for **both** columns (no trailing one-sided gap). The
series runs to within three days of `forecast_date`.

**Three cells are missing and each is handled explicitly.**

* **2026-10-07 and 2026-10-08** — both columns blank. They lie strictly inside a weekly
  aggregate, where the weekly figure is exact because it is a difference of cumulative values,
  so **no reconstruction is needed for any weekly quantity**. For the daily Poisson GLM they are
  filled from INSP N°146/N°147 as quoted in `spread_summary.json` (cumulative 8 787 / 4 242 and
  8 845 / 4 275); the fill closes exactly on the series (8 845 + 69 = 8 914 at 2026-10-09).
* **2026-10-30, deaths only** — the processed series drops this cell. The metadata file records
  the raw ingested value as **5 372**, the harmonised figure. INSP's own N°170 then reports
  5 103 = 5 026 (29 Oct) **+ 32** (deaths of 30 Oct) **+ 45** (deaths of 31 Oct), so the series
  at the anchor is on the un-harmonised track. For the **daily** tables only, 2026-10-30 is
  reconstructed as **5 026 + 32 = 5 058**, and the script asserts 5 058 + 45 = 5 103. No weekly
  quantity depends on this, because both Saturday endpoints (10-24 and 10-31) are present.
* **2026-10-03** has no sitrep in the repository. Its increment (+102 cases / +34 deaths) is a
  *residual* of the series, not a published daily count. It is kept in every weekly aggregate
  (exact) and excluded from the daily GLM; its laboratory throughput is likewise missing and is
  imputed at that week's own mean of the six observed days (marked `*` in §3).

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-10-31 (Saturday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-11-03: **2026-11-08, 11-15, 11-22, 11-29** |
| `days_from_anchor` | **8, 15, 22, 29** |
| `new` at `+1` | reported increase 2026-11-01 → 2026-11-08 inclusive — an **8-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

**How the 8-day bridging interval is handled.** The whole model is a *daily* intensity λ(d),
d = 1…29 counted from `anchor_date`, and each `new` value is the sum of λ over that window's
own day span: days 1–8 at +1, 9–15 at +2, 16–22 at +3, 23–29 at +4. Nothing multiplies a weekly
number by 8/7. The consequence is visible in the output: the `+1` median of **594** new cases is
a weekly-equivalent level of 594 × 7/8 = **520**, which is the quantity to compare with the
anchor week's 503, and **74.3 cases/day** against the anchor week's 71.9/day. Likewise the `+1`
deaths median of 316 is **39.5/day** against the anchor week's 37.4/day.

**Three days between the anchor and `forecast_date` (2026-11-01 … 11-03) have happened but are
unreported.** They are treated as fully uncertain; `SD_REPORT` carries the risk that INSP's
publication cadence shifts.

---

## 3. The series the forecast starts from

Anchor-aligned (Saturday-ending) weeks, straight from the reference series. Laboratory
throughput from `npi_summary.json` (and the same daily figures inside the sitrep narratives in
`spread_summary.json`); isolation census from the series' own
`national_suspected_cases_in_isolation` column.

| week ending | cases | Δ% | deaths | Δ% | samples | positivity | isolation (mean) |
|---|---|---|---|---|---|---|---|
| 2026-08-15 | 651 | | 365 | | – | – | 697 |
| 2026-08-22 | 569 | −12.6 | 317 | −13.2 | – | – | 778 |
| 2026-08-29 | 527 | −7.4 | 269 | −15.1 | – | – | 794 |
| 2026-09-05 | 563 | +6.8 | 264 | −1.9 | – | – | 813 |
| 2026-09-12 | 596 | +5.9 | 300 | +13.6 | – | – | 843 |
| 2026-09-19 | 472 | −20.8 | 224 | −25.3 | – | – | 915 |
| 2026-09-26 | 395 | −16.3 | 202 | −9.8 | – | – | 841 |
| 2026-10-03 | 477 | +20.8 | 213 | +5.4 | 2 598* | 18.36 % | 830 |
| 2026-10-10 | 434 | −9.0 | 222 | +4.2 | 2 824 | 15.37 % | 953 |
| 2026-10-17 | 477 | +9.9 | 225 | +1.4 | 3 070 | 15.54 % | 911 |
| 2026-10-24 | 509 | +6.7 | 280 | +24.4 | 3 563 | 14.29 % | 1 036 |
| **2026-10-31** | **503** | **−1.2** | **262** | **−6.4** | **3 114** | **16.15 %** | **1 012** |

`*` one day of the week imputed at the week's own mean (2026-10-03, no sitrep).

**The single most important thing in this table is that the anchor week (503) is *below* the
level of mid-September (596) and late August (527–569).** Over the last ten weeks the series is
flat-to-declining; over the last four it is steeply rising. The four-week slope is measuring the
**recovery out of the late-September trough**, not a trend. §4 is built around not confusing the
two.

### Reporting-artifact checks (all printed by the script)

* **No backlog dump of cases in the window.** The largest single-day case increment since
  2026-09-01 is **+102 on 2026-10-03** — the no-sitrep residual, i.e. an accounting artefact of
  a missing publication day, not a reported daily count. The only true dump in this outbreak
  remains 2026-07-22 (+369 cases / +236 deaths in one day), fifteen weeks before the anchor.
* **The anchor week is not a single-day story in either direction.** Daily confirmations ran
  96, 81, 52, 81, 77, 63, 53 (sum 503); daily confirmed deaths 46, 41, 32, 32, 34, 32, 45 (sum
  262). Dropping each series' own largest day leaves 407 cases and 216 deaths over six days,
  i.e. **475 cases and 252 deaths on a seven-day basis** — still a plateau either way.
* **Testing is oscillating, not trending.** INSP's published count of positive samples equals
  the day's new confirmed cases on every day where both appear, so weekly cases are
  *mechanically* throughput × positivity. That identity is exploited in §5 and checked
  numerically there (the two components' log slopes sum to the 4-week case OLS slope to
  five decimals).
* **Right-truncation** is not an issue for the target: the target is the cumulative value *as
  reported on* each horizon date, and INSP publishes a cumulative total every day.
* **The 2026-10-30 deaths hole is a harmonisation artefact, not a reporting lag**, and is
  modelled as an upside step rather than smoothed away (§8).
* The transcribed provincial table over-counts the last three weeks by +1 / +10 / −3 against the
  series (478 vs 477, 519 vs 509, 500 vs 503) because of day-to-day revisions; it is rescaled to
  close on the series so §4 depends only on *shares*. The community+CTE death split closes to
  768 against the series' 767 over the same three weeks.

---

## 4. Growth read 1 — the series itself (`G_TOP`)

Because the four-week slope and the ten-week slope point in opposite directions, a single
window is a choice, not a measurement. The script therefore fits **every** window from the
shortest that can estimate a slope out to ten weeks / seventy days, at weekly (OLS on log
weekly totals) and daily (Poisson GLM, log link, intercept + time + six day-of-week dummies)
resolution, and pools by inverse variance.

Ten weeks / seventy days is the upper limit because it straddles the late-September trough on
both sides while staying inside the post-July reporting regime and clear of the 2026-07-22
backlog dump. Pooling overlapping windows by inverse variance is a transparent shrinkage
device, not an independent meta-analysis; it is used precisely because it is the *window
choice*, not the data, that drives a single-window answer here.

| weekly OLS window | slope/week | %/week | se |
|---|---|---|---|
| 4 weeks | +0.05076 | +5.21 | 0.01714 |
| 5 weeks | +0.02656 | +2.69 | 0.01712 |
| 6 weeks | +0.04279 | +4.37 | 0.01461 |
| 7 weeks | +0.02493 | +2.52 | 0.01460 |
| 8 weeks | −0.00403 | −0.40 | 0.01995 |
| 9 weeks | −0.01348 | −1.34 | 0.01639 |
| 10 weeks | −0.01395 | −1.39 | 0.01308 |
| **inverse-variance pooled** | **+0.01552** | **+1.56** | |

| daily Poisson GLM | slope/week | %/week | se | dispersion |
|---|---|---|---|---|
| 28 days (n=28) | +0.04975 | +5.10 | 0.03024 | 2.19 |
| 35 days (n=34) | +0.04730 | +4.84 | 0.02364 | 2.46 |
| 42 days (n=41) | +0.05046 | +5.18 | 0.01824 | 2.59 |
| 49 days (n=48) | +0.02804 | +2.84 | 0.01438 | 2.64 |
| 56 days (n=55) | −0.00567 | −0.57 | 0.01279 | 3.29 |
| 63 days (n=62) | −0.01544 | −1.53 | 0.01048 | 3.21 |
| 70 days (n=69) | −0.01542 | −1.53 | 0.00860 | 3.00 |
| **inverse-variance pooled** | **+0.00108** | **+0.11** | | |

> **`G_TOP` = ½ (+0.01552 + 0.00108) = +0.00830/week (+0.83 %/week).**

This is the biggest single change from last run, where the same construction used only the 4–8
week OLS windows and 28/42-day GLM windows and returned **+2.35 %/week**. Both the old and the
new numbers are honest readings of the same data; the difference is entirely the window range,
and the new range is the one that does not sit on one side of the trough.

---

## 5. Growth read 2 — provincial bottom-up (`G_BU`)

INSP daily provincial splits for all 21 days 2026-10-11 → 2026-10-31, rescaled so each week
closes exactly on the reference series.

| week ending | Ituri | Nord-Kivu | Haut-Uélé | other | raw | series |
|---|---|---|---|---|---|---|
| 2026-10-17 | 279.4 | 152.7 | 28.9 | 16.0 | 478 | 477 |
| 2026-10-24 | 256.0 | 220.7 | 27.5 | 4.9 | 519 | 509 |
| **2026-10-31** | **234.4** | **229.4** | **24.1** | **15.1** | **500** | **503** |

Each component gets its own 3-week log-linear slope, damped by `PROV_DAMP = 0.50`; components
averaging fewer than `SMALL_COMPONENT_MIN_WEEKLY = 20` cases a week are pooled into "other" and
given the national rate, so a four-case province cannot drive a national estimate.

| province | raw g/week | damped | projected week +1 |
|---|---|---|---|
| Ituri | **−0.0878** | −0.0439 | 224.3 |
| Nord-Kivu | **+0.2035** | +0.1017 | 253.9 |
| Haut-Uélé | −0.0906 | −0.0453 | 23.1 |
| other (pooled at the national rate) | — | — | 15.1 |
| **total** | | | **516.5** |

> **`G_BU` = ln(516.5 / 503) = +0.02646/week (+2.68 %/week).**

The composition story is the substantive one: **Nord-Kivu overtakes Ituri inside the forecast
window on this path** (253.9 vs 224.3 in week +1). That matters for deaths, because Nord-Kivu's
cumulative confirmed-case fatality is 1 382/2 479 = **55.7 %** against Ituri's 3 483/7 412 =
**47.0 %** (INSP N°170 via `spread_summary.json`) — it is the reason §7 carries a positive
provincial-mix drift. `W_BU = 0.17`: three points per province is a noisy fit and the shares do
oscillate (Nord-Kivu was 32.0 % → 42.5 % → 45.9 % of new confirmations), so it informs the
direction more than the magnitude.

---

## 6. Growth reads 3 and 4 — testing denominator (`G_LAB`) and the 21-day aggregate (`G_D21`)

### 6.1 `G_LAB`

Because INSP's daily positives *are* the day's new confirmations, weekly cases decompose
exactly into throughput × positivity:

| week ending | samples | cases | positivity |
|---|---|---|---|
| 2026-10-10 | 2 824 | 434 | 15.37 % |
| 2026-10-17 | 3 070 | 477 | 15.54 % |
| 2026-10-24 | 3 563 | 509 | 14.29 % |
| 2026-10-31 | 3 114 | 503 | 16.15 % |

Log-linear over those four weeks: throughput **+0.04422/week**, positivity **+0.00654/week**.
Their sum is **+0.05076**, identical to the 4-week case OLS slope — the identity check the
script asserts. Both are damped by the **same** factor (`THRU_DAMP = POS_DAMP = 0.50`), so the
decomposition cannot smuggle in a directional prior:

> **`G_LAB` = 0.50 × 0.04422 + 0.50 × 0.00654 = +0.02538/week (+2.57 %/week).**

**Honest caveat, which is why `W_LAB` falls from 0.25 to 0.11 this run.** With equal damping
this read is arithmetically ½ × the four-week case slope — a shrinkage of a read already inside
`G_TOP`, not an independent signal. It earned a larger weight last week because there was a real
story to discount (an 11 %/week throughput surge). **That surge reversed**: throughput fell 12.6 %
on the week while positivity rose 13.0 %, and over four weeks neither factor has a trend
distinguishable from oscillation. Capacity is not the binding constraint — WHO reported 26
active laboratories with combined capacity over 5 000 samples/day on 19 October against actual
use of ~445 samples/day — so the denominator is set by alert investigation and specimen
collection, which §9 shows is running flat.

### 6.2 `G_D21`

WHO external situation report 23 (data to 2026-10-19) gave +10.4 % cases and +7.5 % deaths on a
21-day-over-21-day basis. That is 12 days stale, so the same comparison is recomputed from the
reference series to the anchor:

* cases: **1 489** (2026-10-11 … 10-31) against **1 306** (2026-09-20 … 10-10) = **+14.0 %**
  → ln(1.1401) × 7/21 = **+0.04371/week (+4.47 %)**
* deaths: **767** against **637** = **+20.4 %** → **+0.06191/week (+6.39 %)**

This is the most bullish read in the file and gets the smallest weight (`W_D21 = 0.09`): a
21-day-over-21-day ratio anchored on the trough is a lagging momentum measure, and it says
nothing about the last two weeks having been flat.

---

## 7. Deaths

### 7.1 The lag structure is read off the data, not assumed

Confirmed deaths split into **community deaths confirmed by post-mortem swab** — which are
confirmed by the same swab that confirms the *case*, so they are contemporaneous with the case
count by construction — and **deaths of already-confirmed patients inside treatment centres**,
which follow confirmation by roughly a week. Over the last three weeks the community share is

> 491 of 768 = **0.6393** (`S_COMM`)

`CTE_SAME_WINDOW = 0.35` of the remainder is taken to fall in the same 7-day window, giving

> `PSI_LAG_W` = 0.6393 + 0.3607 × 0.35 = **0.7656**

so the case base for deaths in a window is 0.7656 × that window's cases + 0.2344 × the cases of
the window seven days earlier, computed **day by day** — which is what makes the 8-day `+1`
window work without a fudge factor.

### 7.2 ψ′ = deaths per lag-weighted case

| week ending | deaths | lagged case base | ψ′ |
|---|---|---|---|
| 2026-09-12 | 300 | 588.3 | 0.5100 |
| 2026-09-19 | 224 | 501.1 | 0.4470 |
| 2026-09-26 | 202 | 413.1 | 0.4890 |
| 2026-10-03 | 213 | 457.8 | 0.4653 |
| 2026-10-10 | 222 | 444.1 | 0.4999 |
| 2026-10-17 | 225 | 466.9 | 0.4819 |
| 2026-10-24 | 280 | 501.5 | 0.5583 |
| **2026-10-31** | **262** | **504.4** | **0.5194** |

Two estimators, blended 50/50 by `PSI_LEVEL_BLEND_TREND`:

* exponentially weighted mean over 8 weeks, half-life 3 weeks (`PSI_WEEKS`, `PSI_HALFLIFE_W`)
  → **0.5063** (pure mean reversion);
* linear level+trend fit over the last 6 weeks, evaluated at the anchor week → **0.5318**, with
  a fitted trend of **+0.01180/week**.

> **`PSI0` = 0.50 × 0.5063 + 0.50 × 0.5318 = 0.5191**

The anchor week's own 0.5194 is +0.72 sd above the 8-week mean (sd ≈ 0.0321) — the fourth
consecutive week at or above the mean, and the second consecutive week above 0.51. So the level
shift is better supported than it was a week ago (when it rested on one week at 0.5583), but it
is also smaller than that single week suggested.

**Forward drift**, two components:

* trend: `PSI_TREND_DAMP = 0.30` × +0.01180 = **+0.00354/week** (cap `PSI_TREND_CAP` = 0.015);
* provincial mix: national ψ′ is a case-share-weighted mix of provincial ratios, and over the
  last three weeks that mix proxy ran **0.4969 → 0.5066 → 0.5091**, a raw drift of
  **+0.00609/week**, damped by `PSI_MIX_DAMP = 0.50` to **+0.00304/week**. Unlike last run
  (−0.00007, i.e. nothing), this term now bites, and for an identifiable reason: Nord-Kivu's
  share of new confirmations rose from 32.0 % to 45.9 % over three weeks and its confirmed-case
  fatality is 55.7 % against Ituri's 47.0 %.

> **total ψ′ drift = +0.00658/week**, with total movement capped at `PSI_TOTAL_DRIFT_CAP` = 0.030
> and ψ′ clamped to [`PSI_FLOOR`, `PSI_CEIL`] = [0.38, 0.64] on every path.

ψ′ therefore runs **0.5238 → 0.5303 → 0.5369 → 0.5435** across the four windows. On the
central (shock-free) path that gives a cumulative reported CFR of **49.5 % at +4** against
48.75 % at the anchor, and the identical model with the harmonisation term switched off
publishes a +4 median of 6 285 deaths on 12 678 cases = **49.6 %** — close to the +0.5 pp per
four weeks the series has actually done (48.3 % on 2026-10-03 → 48.75 % on 2026-10-31).

---

## 8. The retrospective Ituri death harmonisation (`P_HARMONISATION`) — new this run

**What happened.** INSP N°169, reporting day 2026-10-30, published cumulative national deaths of
**5 372** (CFR 51.6 %) and stated that the totals "incorporate a data-harmonisation exercise
carried out on 29 October 2026" between the national Data Management pillar and the provincial
MVE-BDBV incident-management team for **Ituri Province**, "affecting 97 % of its health zones"
and raising Ituri's cumulative deaths **from 3 436 to 3 750** (the provincial table in the same
report gives 3 769 — an internal inconsistency). INSP N°170, reporting day 2026-10-31, reports
Ituri at **3 483** = 3 436 + 19 + 28 and the nation at **5 103** = 5 026 + 32 + 45: the
un-harmonised track, with the revision silently dropped. The processed series carries the case
value for 10-30 (10 414, which is on the ordinary track: 10 351 + 63) and leaves the deaths cell
blank.

**Why it is a live forecast risk rather than a closed episode.** The exercise was a formal joint
reconciliation covering nearly the whole epicentre, and **Africa CDC carried it into its
continental situation report No. 159 of 1 November 2026**, reporting Ituri at 3 750 and the
national CFR at 51.6 % (`context_summary.json`, `surveillance_data_quality`, Ituri Province,
starting_date 2026-10-29). Reconciliations of that size normally land. If it is reinstated and
persists for more than a day, the reference series gains the step.

**How it is modelled.** On each path, with probability `P_HARMONISATION = 0.30` over the whole
29-day horizon, a one-off amount `HARM_DEATHS_MEDIAN × exp(N(0, HARM_LOGSD²))` is added to the
deaths of whichever window contains a uniformly drawn day in 1…29.

| parameter | value | basis |
|---|---|---|
| `P_HARMONISATION` | 0.30 | it has been computed, published once and adopted by Africa CDC (upside) but immediately reverted by INSP itself and rejected by the processed series (downside). A deliberate middle; see §13.3 |
| `HARM_DEATHS_MEDIAN` | 314 | 5 372 − (5 026 + 32), i.e. the published national step net of the day's own deaths |
| `HARM_LOGSD` | 0.50 | the reconciled figure may differ (3 750 vs 3 769 in the same report), it may be absorbed only partly, and Nord-Kivu or Haut-Uélé could be harmonised too. 90 % range ≈ 138–714 |
| `HARM_CASE_FRAC` | 0.0 | the 29 Oct exercise touched deaths only; N°169's case total is on the ordinary track |

**What it does to the numbers.** 44 783 of 150 000 paths (29.9 %) carry it. Per window the
probability is 0.30 × span/29, i.e. 8.3 % at +1 and 7.2 % at +2…+4, which puts the step inside
the top decile of each `new deaths` distribution — that is why `hi80` and `hi90` for deaths jump
away from `hi70` (at +1: hi70 389, hi80 434, hi90 584, against a median of 316). More precisely, at +1 the harmonisation branch occupies the top
8.3 % of the mixture, so `hi80` = 434 is the *ordinary* branch's ≈98th percentile pushed
outward, while `hi90` = 584 sits inside the harmonisation branch itself. On the cumulative
rows the effect compounds differently: at +4 there is a 30 % chance the step has already
landed, which lifts the *median* of the mixture to the ≈71st percentile of the
no-harmonisation branch — from **6 285** (the identical model with `P_HARMONISATION = 0`) to
the published **6 372**, i.e. **+87**. That is also why the implied cumulative CFR at +4 is
50.3 % rather than the 49.6 % the same model gives with the term switched off.

---

## 9. Which intervention effects the evidence supports inside the window

Assessed, not assumed either way.

* **Vaccination: no measurable effect on national reported counts in 29 days.** Ervebo use in
  DRC is compassionate and front-line-provider targeted. At the anchor (INSP and Africa CDC via
  `pharma_summary.json`): **Ituri 2 448 cumulative vaccinated** (233 on 31 Oct alone — the
  programme is genuinely accelerating, from 1 748 on 26 Oct); **Bas-Uélé's campaign ENDED** at
  **1 943 of 13 202 targeted (14.7 %)** with its ultra-cold-chain units still not operational;
  **Nord-Kivu 800 of 7 105 expected in Beni**; **Haut-Uélé stopped on 27 October** when the Isiro
  PEV antenna generator failed; **Tshopo still awaiting activation of its PEV continuity plan**.
  Fewer than ~5 500 people in total, in provinces with millions of residents and ~500
  confirmations a week. Cross-protection of a Zaire-vectored vaccine against the Bundibugyo
  strain is **being studied in Ituri, not established**. → `PHARMA_EFFECT_PER_WEEK = 0.0`.
* **Therapeutics: no measurable effect on national reported counts in 29 days.** PARTNERS
  continues across Ituri treatment centres; EBO-PEP, ORACLE-BDBV and TUMAINI are at
  protocol/launch stage; in Tshopo cumulative experimental treatment reached 45 confirmed cases
  and 481 people had received post-exposure prophylaxis by 18 October, and 22 front-line
  providers at Bafwasende interrupted prophylaxis on 28 October because of insecurity.
  Trial-scale enrolment cannot move a national confirmed-death count of ~260/week inside the
  window; any effect is inside the ψ′ uncertainty, not a separate term.
* **Non-pharmaceutical response: now a modest *control* tilt rather than an expansion tilt, but
  still carried by the regime mixture and not by the median.**
  *For control:* the alert pipeline has caught up — on 31 Oct, **3 209 of 3 246 alerts (98.9 %)
  were verified**, 494 of 506 validated suspects (97.6 %) were investigated and only **12
  remained uninvestigated**, against a Nord-Kivu backlog of 626 unverified alerts on 23 October;
  the isolation census is flat (weekly mean 1 036 → 1 012); contacts under follow-up are flat at
  ~36–38 k; decontamination coverage in Ituri hit 74/74 households on 31 Oct; triage units
  continue to be installed in Nord-Kivu and Haut-Uélé.
  *Against control:* national contact follow-up is **86.6 %**, below the 95 % target, and only
  **79.3 % in Nord-Kivu** (66.2 % at Beni, 61.9 % at Kalunguta) and 73.0 % in Tshopo, where a
  health-personnel strike and aggression against teams continue; Nord-Kivu's treatment and
  transit centres are at **87.3 % occupancy** with **143 patients cared for outside them**;
  Bas-Uélé still has **50 suspected cases isolated in health facilities for lack of a functional
  treatment centre** (Buta's is 50 % built); a **67th health zone (Yakoma, Nord-Ubangi)** appeared
  on 28 October; a point-of-control hut was **burned at Maboya on the night of 29–30 October**,
  Butuhe has been closed since 26 September, an ETC building was burned at Bafwasende and two
  confirmed cases remain absconded there; provider strikes over non-payment continue in Bas-Uélé.
  The evidence does **not** support imposing a turning point inside the window; it supports
  keeping one in the distribution, slightly favoured.
  → `P_CONTROL = 0.30` at `G_CONTROL = −0.095`/week from +2, against `P_EXPANSION = 0.26` at
  `G_EXPANSION = +0.095`.

---

## 10. Central path — the arithmetic

### 10.1 Growth blend

| read | value | %/week | weight |
|---|---|---|---|
| `G_BASE` — persistence: next week looks like this week | **+0.00000** | 0.00 | **0.35** |
| `G_TOP` — window ensemble, 4–10 weeks OLS + 28–70 days GLM (§4) | +0.00830 | +0.83 | 0.28 |
| `G_BU` — provincial bottom-up (§5) | +0.02646 | +2.68 | 0.17 |
| `G_LAB` — throughput × positivity, both mean-reverted (§6.1) | +0.02538 | +2.57 | 0.11 |
| `G_D21` — own 21-day aggregate (§6.2) | +0.04371 | +4.47 | 0.09 |
| pharmaceutical effect (§9) | 0.00000 | 0.00 | — |

> **`G_CEN` = 0.35 × 0 + 0.28 × 0.00830 + 0.17 × 0.02646 + 0.11 × 0.02538 + 0.09 × 0.04371
> = 0 + 0.002324 + 0.004498 + 0.002792 + 0.003934 = +0.01355/week (+1.36 %/week)**

**The weights are the central judgement call of this run.** `W_BASE = 0.35` on a zero-growth
read is new, and it is not a hunch: the rolling-origin evaluation of *this outbreak* found a
recent-increment baseline was the most accurate point forecaster for confirmed cases at every
horizon, with optimal ensemble weight **0.8–0.9**. I do not go to 0.85, because the structural
reads below carry information a baseline discards (the provincial composition in particular),
and because the same evaluation found the baseline's own intervals too narrow — a problem the
other reads help with by disagreeing. The remaining 0.65 is distributed so that the series' own
ensemble gets the plurality, the provincial read next (it is the only one with a mechanism
behind it this week), and the two reads that are arithmetically close to short-window slopes
already inside `G_TOP` get the least.

### 10.2 Level

`LEVEL_BLEND_PREV = 0.25`: a quarter of the level is taken from the previous week carried
forward at `G_CEN`. With 509 and 503 almost identical this barely moves anything — unlike last
run, when it was doing real work.

> **L0 = 0.75 × 503 + 0.25 × (509 × e^0.01355) = 377.25 + 128.98 = 506.2 cases/week**

### 10.3 Daily intensity and the four windows

The damped trend is applied continuously: the instantaneous weekly growth rate at day *d* is
`G_CEN × PHI^(d/7)` with `PHI = 0.85`, so the cumulative log-growth from the anchor to day *d* is
`G_CEN × (PHI^(d/7) − 1)/ln PHI`. The level constant A₀ is fixed by requiring the back-cast over
days −6…0 to reproduce L0 (A₀ = 72.88 cases/day). The instantaneous rate decays from
**+1.23 %/week** across the `+1` window to **+0.74 %/week** across the `+4` window.

| | days | λ at window end | central case total | weekly-equivalent |
|---|---|---|---|---|
| +1 | 1–8 | 73.78/day | **586.7** | 513.4 |
| +2 | 9–15 | 74.55/day | **519.6** | 519.6 |
| +3 | 16–22 | 75.21/day | **524.5** | 524.5 |
| +4 | 23–29 | 75.77/day | **528.8** | 528.8 |

### 10.4 Central deaths

Day by day, μ(d) = ψ′(d) × [0.7656 λ(d) + 0.2344 λ(d−7)], with λ(d−7) taken from the observed
weekly means where d−7 ≤ 0:

| | case total | lagged base | ψ′ | central deaths |
|---|---|---|---|---|
| +1 | 586.7 | 584.2 | 0.5238 | **306.0** |
| +2 | 519.6 | 518.2 | 0.5303 | **274.8** |
| +3 | 524.5 | 523.4 | 0.5369 | **281.0** |
| +4 | 528.8 | 527.8 | 0.5435 | **286.8** |

### 10.5 Why the published medians differ from the central path

Published medians are 594 / 527 / 531 / 535 for cases against the central 586.7 / 519.6 / 524.5 /
528.8, and 316 / 284 / 293 / 301 for deaths against 306.0 / 274.8 / 281.0 / 286.8. Two
median-moving terms account for the gap; every other stochastic term is symmetric in logs and
therefore median-preserving (negative-binomial noise pulls marginally the other way).

* the **case backlog mixture**: with probability `P_BACKLOG × span/7` a window gains
  `BACKLOG_MEDIAN = 115 × exp(N(0, 0.55²))` extra cases and 0.60 of that in deaths. At +1 that is
  an 11.4 % chance of an addition of ≈1.5 predictive sd, lifting the median by ≈+7 cases;
* the **harmonisation mixture** on deaths (§8), worth ≈+5 at +1 and more on the cumulative rows.

---

## 11. Scoring the prior runs, and what changed because of it

### 11.1 The 2026-10-27 run against what has since been reported

The 2026-10-27 run was anchored at 2026-10-24 (9 964 / 4 841) and its `+1` horizon is
**2026-11-01**, one day past the end of the series. Seven of its eight days *are* observable
(2026-10-25 … 10-31), so the script scores the observed 7-day increment against **7/8 of each
published quantile**:

| metric | observed, 7 days | prior run's pro-rata median | percentile of the observation |
|---|---|---|---|
| cases | **503** | 525.0 | **36.6** |
| deaths | **262** | 272.1 | **38.7** |

**Read: the previous run was slightly too high, on both metrics, for the first time in this
series of runs.** Its case median implied **75.0 cases/day** and the series delivered
**71.9/day** (a 4.3 % overshoot); its death median implied **39.0/day** against **37.4/day** (a
4.3 % overshoot). Both landed between the 30 % and 40 % lower bounds — comfortably inside, but
on the low side of the median rather than the high side.

The 2026-10-20 run is now fully scorable at `+1` and partly at `+2`:

| row | median | observed | percentile |
|---|---|---|---|
| cases, new, +1 (2026-10-25, 7 d) | 494 | **508** | 54.7 |
| deaths, new, +1 (2026-10-25, 7 d) | 236 | **285** | 79.5 |
| cases, new, +2 (6/7 of 2026-11-01) | 427.7 | **407** | 44.2 |
| deaths, new, +2 (6/7 of 2026-11-01) | 204.0 | **216** | 57.3 |

### 11.2 Coverage across the current method family

Restricting to runs issued with the current 19-quantile schema (2026-09-29 onward), **20 `new`
rows** are now fully scorable:

| band | covered / n | empirical |
|---|---|---|
| 10 % | 2 / 20 | 10.0 % |
| 20 % | 2 / 20 | 10.0 % |
| 30 % | 6 / 20 | 30.0 % |
| 40 % | 8 / 20 | 40.0 % |
| 50 % | 10 / 20 | **50.0 %** |
| 60 % | 15 / 20 | 75.0 % |
| 70 % | 18 / 20 | 90.0 % |
| 80 % | 19 / 20 | 95.0 % |
| 90 % | 20 / 20 | 100.0 % |

Median percentile of the observation: **74.6 overall (70.8 cases, 76.0 deaths)**. That is a much
better picture than a week ago: the 50 % band is exactly calibrated, the 30–40 % bands are
exactly calibrated, and only the outer bands over-cover. The residual under-centring is
concentrated in the two oldest runs (2026-09-29 and 2026-10-06, which were issued while the
series was climbing out of the trough and missed badly). The two fully-scorable rows from the
2026-10-20 run sit at percentiles 54.7 and 79.5, its two partly-scorable `+2` rows at 44.2 and
57.3, and the partly-scorable 2026-10-27 rows at 36.6 and 38.7 — i.e. the recent runs are
roughly centred, with deaths still the weaker of the two.

### 11.3 What changed as a result

1. **The central path is cut roughly in half, by re-estimation.** `G_CEN` falls from
   **+2.73 %/week** to **+1.36 %/week**. Nothing was fudged: `G_TOP` fell from +2.35 % to
   +0.83 % because the window ensemble was widened to span the trough symmetrically (§4), `G_BU`
   fell from +4.58 % to +2.68 % because Ituri turned down, and a zero-growth persistence read
   was added at weight 0.35 on the strength of the outbreak-specific rolling-origin evidence.
   This is the direct response to the prior run landing at the 37th/39th percentile and to the
   case series going flat.
2. **The regime tilt is flipped from expansion to control** (`P_CONTROL` 0.26 → 0.30,
   `P_EXPANSION` 0.28 → 0.26), because the alert backlog that justified the expansion tilt has
   cleared and the epicentre has turned down. The magnitudes stay symmetric, so this widens
   without moving the median; the mean regime effect is −0.0038/week.
3. **ψ′ is nudged down and its drift reattributed.** `PSI0` goes 0.5160 → 0.5191 (essentially
   unchanged), but the drift rises from +0.00486 to +0.00658/week and now comes mostly from the
   **provincial mix** rather than from the time trend, because Nord-Kivu — whose confirmed-case
   fatality is 55.7 % against Ituri's 47.0 % — has gone from 32 % to 46 % of new confirmations in
   three weeks. That is a mechanism, not an extrapolation.
4. **A new, explicit discrete risk was added for deaths** (§8). Last run had no term for it
   because the event had not happened. This is the biggest single change to the shape of the
   deaths distribution.
5. **The intervals are narrowed only slightly.** The empirical 50 % coverage of exactly 50.0 %
   implies a width factor of 1.000; the 90 % coverage of 100 % (clipped at 19.5/20 = 97.5 % so
   the inversion is finite) implies 0.734; averaged, 0.867. Only `CAL_APPLY = 0.30` of that is
   applied, and the result is clamped to [0.90, 1.35]:
   > **CAL = 1 + 0.30 × (0.867 − 1) = 0.9601**

   `CAL` rescales each quantile's distance from the median, so it cannot disturb ordering or move
   the median. The restraint is deliberate: 20 rows from 5 runs are strongly correlated, and the
   rolling-origin evaluation warns that a baseline-anchored central path (which this now largely
   is) tends to come with intervals that are **too narrow**, not too wide.
6. **The calibration sample is still restricted** to runs from `CAL_SAMPLE_FROM = 2026-09-29`.
   The nine July–September runs used a five-quantile schema and a different central model while
   the epidemic was accelerating; importing their error distribution would be a category error.

---

## 12. Uncertainty, and how it changes across horizons

One joint predictive distribution: **150 000 Monte-Carlo paths**, each of which draws a full
daily intensity over days 1–29, sums it over the four windows, converts to deaths through the
same day-by-day lag kernel, and accumulates. `cumulative = anchor + Σ new` holds on **every
path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards. The dependence structure is:

* a **persistent per-path rate offset** drawn once (`SD_OFFSET`) — the component that compounds
  across all four horizons and makes them strongly positively correlated;
* an **undamped random walk** gaining one fresh step per window (`SD_RW`) — correlation decaying
  with horizon distance;
* a **regime shift** drawn once per path and switched on from +2 — a common factor across
  +2…+4 only;
* a **per-window publication shock** (`SD_REPORT`) and **negative-binomial reporting noise** —
  independent across windows;
* **ψ′ shocks**: one persistent per path (`PSI_SPREAD`) plus a fresh step per window
  (`PSI_WALK`), so deaths inherit all the case-path dependence and add their own;
* the **backlog** and **harmonisation** events, each drawn once per path and landing in exactly
  one window — so they create negative dependence between the `new` rows (a step in one window
  is not in another) and positive, absorbing dependence between the `cumulative` rows.

| term | value | what it is scaled against |
|---|---|---|
| `SD_OFFSET` | 0.045 | persistent per-path error in the weekly rate — the part that compounds |
| `SD_RW` | 0.055 | fresh step per window. The twelve weekly case totals change by sd(log) = **0.124** week on week (11 changes, weeks ending 2026-08-15 … 10-31); negative-binomial reporting noise accounts for ~0.10, leaving ~0.07–0.09 of genuine rate innovation, split between these two terms |
| `P_CONTROL` / `G_CONTROL` | 0.30 / −0.095 | from +2. ±9.5 %/week sustained reproduces the series' own largest multi-week swings: −18 %/week for two weeks to 2026-09-26, +17 %/week for two weeks to 2026-08-15 |
| `P_EXPANSION` / `G_EXPANSION` | 0.26 / +0.095 | magnitudes symmetric so the mixture **widens** without moving the median; only the probabilities differ |
| `SD_REPORT` | 0.060 | one per window: publication-calendar risk. 2026-10-03 had no sitrep; 2026-10-07/08 were blank; 2026-10-30 is blank for deaths |
| `NB_SIZE_CASES` / `NB_SIZE_DEATHS` | 120 / 160 | gamma-Poisson reporting noise, ~0.10 weekly CV each; daily quasi-Poisson dispersion is 2.2–3.3 across the GLM windows |
| `PSI_SPREAD` / `PSI_WALK` | 0.050 / 0.040 | sd(ψ′) across the eight weeks in §7.2 is 0.0321 on a level of ≈0.50, a log CV of ≈0.064, which these two reproduce between them |
| `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.10/week, 115, 0.55, 0.60 | the only comparable event is 2026-07-22 (+369 / +236) |
| `P_HARMONISATION`, `HARM_DEATHS_MEDIAN`, `HARM_LOGSD` | 0.30 over 29 d, 314, 0.50 | §8 |
| `CAL` | 0.9601 | §11.3 |

**How the width changes across horizons, and why.**

| horizon | new cases, 90 % band | ratio hi/lo | new deaths, 90 % band | ratio hi/lo |
|---|---|---|---|---|
| +1 (8 d) | 482 – 753 (median 594) | 1.56 | 249 – 584 (median 316) | 2.35 |
| +2 | 395 – 717 (median 527) | 1.82 | 209 – 521 (median 284) | 2.49 |
| +3 | 346 – 821 (median 531) | 2.37 | 189 – 553 (median 293) | 2.93 |
| +4 | 293 – 978 (median 535) | 3.34 | 166 – 621 (median 301) | 3.74 |

* **+1 is the tightest** because only ~1.1 weeks of rate error has accumulated, the regime
  mixture has not yet activated, and three of the eight days have already elapsed (unreported,
  but their epidemiology is fixed). The width is deliberately close to the *naive-persistence*
  error of this series: sd(log weekly change) = 0.124 gives a ×1.23/÷1.23 band, a ratio of ≈1.50.
  It is **wider than a 7-day window would be**, because the window is 8 days: count noise scales
  with the window and one extra day of growth uncertainty is carried.
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen sharply and asymmetrically**, because the persistent offset and the regime
  shift both compound linearly in the exponent. At +4 the 5th and 95th percentiles of new cases
  correspond to **−12.6 %/week and +18.1 %/week sustained for four weeks** against the anchor
  week's 503, both inside — but not far inside — what this series has actually done. The right
  tail is fatter: that is lognormal geometry plus the backlog term, not an extra assumption.
  The extra width at +4 is also deliberate on external grounds: the rolling-origin evaluation of
  this outbreak stopped at 21 days and judged 28-day forecasts untestable on the available
  history.
* **Deaths are proportionally much wider than cases at every horizon**, and the gap is larger
  than last run (+4 ratio 3.74 against cases' 3.34), because ψ′ carries its own two shock terms
  *and* the deaths rows carry the harmonisation branch. The upper deaths bands are **mixture
  bands**: at +1, hi90 = 584 lies inside the harmonisation branch and hi80 = 434 is the
  ordinary branch's extreme tail pushed outward by it, while the median and everything below it
  are essentially untouched. A reader who is confident the harmonisation will not be reinstated
  should use the `P_HARMONISATION = 0` figures tabulated in §14.4.
* **Cumulative bands are much tighter in relative terms** (cases at +4: 12 115–13 530 around
  12 678, i.e. +6.7 % / −4.4 %) because 10 467 of the cumulative total is already known. The
  cumulative quantiles are *not* the sums of the `new` quantiles: they are the marginal quantiles
  of the accumulated paths. Only at `+1` does the identity hold at every quantile, and the script
  imposes it exactly (`CC[0] = anchor + NC[0]`, `CD[0] = anchor + ND[0]`).

---

## 13. The forecast

Anchor 2026-10-31: **10 467** confirmed cases, **5 103** confirmed deaths.

### Median trajectory

| horizon | date | days | new cases | cum. cases | new deaths | cum. deaths |
|---|---|---|---|---|---|---|
| +1 | 2026-11-08 | 8 | **594** | **11 061** | **316** | **5 419** |
| +2 | 2026-11-15 | 15 | **527** | **11 595** | **284** | **5 717** |
| +3 | 2026-11-22 | 22 | **531** | **12 135** | **293** | **6 036** |
| +4 | 2026-11-29 | 29 | **535** | **12 678** | **301** | **6 372** |

Implied cumulative reported CFR at +4: **50.3 %** (48.75 % at the anchor), a rise of +1.56 pp.
Just over half of it (+0.82 pp, to 49.6 %) is the ψ′ drift plus the case path; the rest
(+0.74 pp) is the harmonisation mixture lifting the cumulative-death median.

For comparison with last week at the overlapping horizon **2026-11-22**: this run gives 12 135
cumulative cases and 6 036 cumulative deaths; the 2026-10-27 run gave **12 244** and **6 042**.
The case path is revised down 0.9 %; the death path is essentially unchanged, because a lower
case path and the new harmonisation term cancel.

### 90 % intervals

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| new cases | 482 – 753 | 395 – 717 | 346 – 821 | 293 – 978 |
| cum. cases | 10 949 – 11 220 | 11 394 – 11 862 | 11 786 – 12 609 | 12 115 – 13 530 |
| new deaths | 249 – 584 | 209 – 521 | 189 – 553 | 166 – 621 |
| cum. deaths | 5 352 – 5 687 | 5 590 – 6 094 | 5 813 – 6 491 | 6 016 – 6 959 |

The CSV carries all nine central intervals (10 %, 20 %, …, 90 %) for each of the 16 rows.

### Self-checks (run by the script, and independently re-verified against the written CSV)

* 16 data rows; header byte-identical to the previous run's and to the specified 27-column header.
* All values non-negative integers; `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi80 ≤ hi90` in every row.
* `new` at +1 spans 8 days (2026-11-01 … 2026-11-08); +2…+4 span 7 days each.
* `days_from_anchor` = 8, 15, 22, 29; every `horizon_date` is a Sunday strictly after 2026-11-03.
* Cumulative quantiles ≥ anchor and non-decreasing across horizons at every quantile level.
* At +1, `cumulative = anchor + new` at **every** quantile (imposed exactly, and true on every
  path by construction).
* `country` = DRC on every row; `forecast_date` = 2026-11-03; `anchor_date` = 2026-10-31.
* Two consecutive runs of the script write a byte-identical CSV.

---

## 14. Key assumptions, and where the data are too thin

1. **The four-week rise was recovery, not trend.** This is the single most consequential call and
   the one that cut the central path in half. It rests on the anchor week (503) being *below*
   mid-September (596) and late August (527–569), on the ten-week and seventy-day slopes being
   negative, and on the last two weeks being flat. If instead the September dip was itself the
   artefact (a reporting lull) and the true level is rising at the four-week rate, the central
   path is too low by roughly 2 %/week and the +4 median would be about 585 rather than 535 —
   inside, but in the upper half of, the published `+4` band. `OLS_MAX_WEEKS` / `GLM_DAYS` are
   where that call lives.
2. **A large weight on zero growth.** `W_BASE = 0.35` is justified by outbreak-specific
   rolling-origin evidence, but that evidence is a **preprint, not peer reviewed**, and it was
   fitted on data to mid-July. It is used for the *shape* of the conclusion (persistence beats
   trend-fitting here) rather than for any number.
3. **No turning point is imposed.** R₀ was ≈1.83 at end-July; WHO's last 21-day comparison showed
   incidence rising in 31 of 52 reporting health zones; the outbreak reached a 67th health zone
   nine days before the anchor; and the rolling-origin evaluation found saturating (Gompertz)
   curves had the **worst** interval coverage at every horizon in this outbreak. A downturn lives
   in the control regime (30 % of paths), not in the median. The epicentre's three-week decline
   enters through `G_BU`, which is damped by half.
4. **The harmonisation probability is a judgement, not a measurement** (§8). Nothing in the
   repository or on the open web at the cutoff says whether INSP will reinstate the 29 October
   reconciliation. 0.30 is a deliberate middle between "a formal national-provincial
   reconciliation covering 97 % of the epicentre's health zones, already adopted by Africa CDC"
   and "INSP's very next report dropped it and the processed series rejected it". The script
   was re-run at 0.00, 0.15 and 0.50 with every other parameter and the seed unchanged; the
   deaths rows move as follows (the case rows are untouched, since `HARM_CASE_FRAC = 0`):

   | | P=0.00 | P=0.15 | **P=0.30 (published)** | P=0.50 |
   |---|---|---|---|---|
   | new deaths +1, median | 311 | 313 | **316** | 320 |
   | new deaths +1, hi90 | 404 | 459 | **584** | 680 |
   | new deaths +4, median | 291 | 297 | **301** | 310 |
   | new deaths +4, hi90 | 522 | 572 | **621** | 690 |
   | cum. deaths +4, median | 6 285 | 6 326 | **6 372** | 6 451 |
   | cum. deaths +4, hi90 | 6 731 | 6 867 | **6 959** | 7 055 |

   The medians move by at most ±3 % across the whole range of the parameter and the lower
   bounds not at all; it is the upper decile that carries the assumption.
5. **ψ′ is modelled on reported, confirmed quantities only.** It is a *reporting* ratio, not a
   clinical case-fatality ratio, and it moves with the community-death share and the provincial
   mix as much as with severity. Its 0.64 community share is the main reason it sits near 0.52:
   community deaths are, by construction, both a case and a death in the same report.
6. **No pharmaceutical effect inside the window** (§9). This is a statement about *national
   reported counts over 29 days*, not about whether the interventions work.
7. **Thin data, honestly flagged.**
   * **The provincial CFR inputs are cumulative, not incident, ratios.** Incident provincial death
     ratios are not recoverable from the summaries at weekly resolution. This run the mix term is
     no longer negligible (+0.00304/week, about 46 % of the total ψ′ drift), so this
     approximation now matters: cumulative CFRs are backward-looking and understate how fast a
     province's *current* ratio can move.
   * **Laboratory throughput is missing for 2026-10-03** and the national total for 2026-10-16 is
     reconstructed from the provincial lines (155 + 239 + 28 + 7 + 26 = 455). Both sit inside
     §6.1's four-week fit; the effect on `G_LAB` is within rounding, and `G_LAB` carries 0.11
     weight.
   * **The provincial daily splits do not close exactly on the series** (+1, +10, −3 over the last
     three weeks). They are rescaled to close, so `G_BU` depends only on the *shares*.
   * **The 2026-10-27 run's `+1` horizon cannot be fully scored** — 2026-11-01 is one day past the
     series. The pro-rata score in §11.1 assumes the eighth day resembles the other seven; it is
     used as a diagnosis, not as data.
   * **Four weeks is beyond what has been validated for this outbreak.** The rolling-origin
     evaluation explicitly stopped at 21 days and judged 28-day forecasts untestable. The `+4`
     row is the least trustworthy in the file and its width says so.
   * **The 2026-10-30 deaths reconstruction (5 058)** is used only in the daily tables; it is
     INSP's own arithmetic (5 026 + 32) and closes exactly on the anchor, but it is a
     reconstruction, not a published cumulative.
