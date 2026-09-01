# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-09-01 · **current_week_ending** 2026-08-30 (epi week 35, Mon 24 Aug – Sun 30 Aug 2026)
**anchor_date** DRC **2026-08-30** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-09-01_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-09-01_nowcast_delay_model.py` (numpy seed 20260901)
**Prior runs compared against** `forecasts/future_underreporting/2026-08-25_full.csv`,
`2026-08-18_full.csv`, `2026-08-11_full.csv`, `2026-08-04_full.csv`, `2026-07-28_full.csv` and
`reasoning/2026-08-25_future-underreporting-full.md` (used as a prior, not copied)

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly
occurred in epi week 35 (24 – 30 Aug 2026), what share was missing from that week's report
and what share arrives as **late reports** in each of the following four weeks. It is **not**
a four-week count forecast, and it is **distinct from the permanent undercount** (cases/deaths
never captured), estimated separately in `forecasts/underreporting/`. The only bridge between
the two is `still_unreported_fraction` at horizon `+4` — the residual expected still to be
missing after four weeks, of which the permanent undercount is a subset.

**The structural news of this run: EW35 is the first anchor week of the series with 7 of 7
days observed.** The four previous runs all rested on a 6-of-7-day anchor completed by
extrapolation. INSP SitRep N°108 carries the reporting day of **30 August 2026**, which *is*
the week-ending. The implied-count arithmetic in §5 therefore uses an **observed** weekly
total for the first time, not an estimate.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: **2026-08-30**`; INSP SitRep N°108 (data of 30 Aug) records 59 new confirmed cases and 39 confirmed deaths and states the outbreak remains active; **60 of 151 health zones (39.7 %)** across six provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé) — up from 57 at the end of EW34 |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026; the 42-day countdown completed on 2 Aug** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. Its dashboard has not refreshed for **35 days** (`numerical_data_uganda_metadata.json`: `dashboard_as_of_date 2026-07-28`, `dashboard_updated_relative "Updated 35 days ago"`) and the newest Uganda-specific source in the repository is **Africa CDC brief No. 83 of 8 Aug 2026** |
| France | **excluded** | Single **imported** case, no local transmission (ALIMA physician, notified 24 Jun, discharged 4 Jul); `spread_summary.json` `status: ended` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt); `last_confirmed_case_date: null`, one report-history entry only |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of
the inclusion rule ("active/ongoing reported transmission") Uganda would be excluded outright:
its 42 days elapsed on 2 Aug, its dashboard has been static for five weeks, and no Ugandan
surveillance source has entered the repository since 8 Aug. It is retained because the
standing task scope names it and to keep the series comparable across runs, but **its EW35
true cohort is almost certainly zero** and its implied late counts are ≈0. Its figures answer
a strictly conditional question: *if* a case or death had truly occurred in Uganda in EW35
(a re-introduction), what share would be missing from that week's Ugandan reporting and how
fast would it fill in? Readers wanting an active-transmission-only answer should use the DRC
rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-08-30**.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-08-28`, cases `5945`, deaths `2862`), plus an **INSP fallback scrape for
  2026-08-30** (SitRep **n°108**, <https://insp.cd/sitrep-n108-mvebdb-30-08-2026/>,
  PDF `SitRep_MVEBDB_108_30_08_2026.pdf`) and the older gap fallbacks.
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` (the 2026-07-21 and 2026-07-28 snapshots identical in all 15
  fields except `total_persons_tested`, 2 482 → 3 525) and `..._metadata.json`
  (`dashboard_as_of_date: 2026-07-28`, `"Updated 35 days ago"`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**,
  i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`,
`report_history` running through **2026-08-31** (INSP N°108, data of 30 Aug). **New this run:**
the repository gains **Africa CDC executive briefs for the data of 25, 26, 27 and 28 Aug 2026**
— the first non-INSP sources *inside* the anchor week since EW33. There is still **no WHO
source newer than the External Situation Report 14 of 16 Aug 2026**, so EW34 and EW35 remain
without a WHO cross-check.

### 2.1 Data-quality repairs applied to the anchor series (documented, not silent)

1. **2026-08-27 and 2026-08-29 are column-transposed and carry no case value.** The raw CSV
   rows read `DRC,2026-08-27,2824,,1318` and `DRC,2026-08-29,2911,,1366`: 2 824 and 2 911 are
   the **death** cumulatives (they interpolate monotonically between 2 786 on 26 Aug and
   2 950 on 30 Aug) and 1 318 / 1 366 the recovered. The case cumulatives **5 863** and
   **6 041** come from `spread_summary.json` (INSP SitRep **N°105** and **N°107**).
2. **2026-08-30, the anchor row, is mis-parsed by the INSP fallback scraper.** The metadata's
   `insp_fallback` block assigns `national_cumulative_confirmed_cases: "39"` and
   `national_cumulative_recovered_cases: "6100"`. **39 is the day's confirmed deaths and
   6 100 the cumulative confirmed cases**, per INSP SitRep N°108 in `spread_summary.json`
   ("59 new confirmed cases … 19 community deaths confirmed by swab and 20 intra-CTE deaths …
   the national cumulative reaches 6,100 confirmed cases and 2,950 confirmed deaths").
   The death cumulative **2 950** is taken from the same source.
3. **2026-08-25's death value in the CSV (2 755) reconciles with neither neighbour.** INSP
   SitRep N°103 gives **2 744** in its summary and provincial tables (its key-messages box
   wrongly repeats the previous day's 5 656 / 2 715 — an internal inconsistency recorded
   verbatim in `context_summary.json`). Arithmetic settles it: 2 715 + 29 announced = **2 744**
   and 2 786 − 42 announced = **2 744**, whereas 2 786 − 2 755 = 31 ≠ 42. This is a *mid-week*
   value and does not affect the Sunday-to-Sunday weekly increments used throughout.
4. **Carried over:** the 12/13/14/18/21 Aug transpositions and the 05–08 Aug block repairs.
   **The one substitution the last run had to make from WHO is now independently confirmed by
   INSP itself**: the 16 Aug death cumulative of **2 378**, taken last week from WHO ESR 14
   because the CSV was blank, is stated verbatim by INSP SitRep N°094 in `spread_summary.json`
   ("5,021 confirmed cases and 2,378 confirmed deaths"). That retrospectively validates the
   authoritative-source rule applied last run.

### 2.2 The anchor week reconciles day by day, and the laboratory series closes it

`report_history` pairs `date_report 2026-08-31` with `file_name 2026-08-30_INSP_report.pdf`
(INSP publishing on D+1). Every EW35 day's announced confirmations and deaths reconcile with
the cumulative differences of the corrected series, **and** with the day's laboratory positives:

| data date | SitRep | new cases | Δ cum. cases | new deaths (comm. + CTE) | Δ cum. deaths | lab positives (nat.) |
|---|---|---|---|---|---|---|
| 2026-08-24 | N°102 | 72 | **+72** ✓ | 18 + 17 = 35 | **+35** ✓ | — |
| 2026-08-25 | N°103 | 57 | **+57** ✓ | 11 + 18 = 29 | **+29** ✓ | 57 (430 samples, 13.3 %) ✓ |
| 2026-08-26 | N°104 | 81 | **+81** ✓ | 35 + 7 = 42 | **+42** ✓ | 81 (372 samples, 21.8 %) ✓ |
| 2026-08-27 | N°105 | 69 | **+69** ✓ | 23 + 15 = 38 | **+38** ✓ | 69 (498 samples, 13.9 %) ✓ |
| 2026-08-28 | N°106 | 82 | **+82** ✓ | 24 + 14 = 38 | **+38** ✓ | 82 (569 samples, 14.4 %) ✓ |
| 2026-08-29 | N°107 | 96 | **+96** ✓ | 41 + 8 = 49 | **+49** ✓ | 96 (537 samples, 17.9 %) ✓ |
| 2026-08-30 | N°108 | 59 | **+59** ✓ | 19 + 20 = 39 | **+39** ✓ | 59 (530 samples, 11.1 %) ✓ |

Every daily confirmation count equals the day's national laboratory positive count exactly —
a strong internal-consistency check that the anchor week contains **no unlabelled injection of
previously confirmed cases**. Weekly totals: **+516 cases, +270 deaths**, from cumulative
5 584 / 2 680 (23 Aug) to **6 100 / 2 950** (30 Aug); crude CFR 48.4 %.

### 2.3 The corrected daily national series used throughout

| data date | cum. cases | cum. deaths | Δ cases | Δ deaths | source of the value |
|---|---|---|---|---|---|
| 2026-08-16 | 5 021 | 2 378 | | | INSP N°094 (deaths; WHO ESR 14 agrees) |
| 2026-08-23 | 5 584 | 2 680 | +563 (wk) | +302 (wk) | INSP N°101 |
| **2026-08-24** | 5 656 | 2 715 | +72 | +35 | INSP N°102 (CSV) |
| **2026-08-25** | 5 713 | **2 744** | +57 | +29 | INSP N°103 (deaths repaired, §2.1) |
| **2026-08-26** | 5 794 | 2 786 | +81 | +42 | INSP N°104 (CSV) |
| **2026-08-27** | **5 863** | 2 824 | +69 | +38 | INSP N°105 (cases from summary) |
| **2026-08-28** | 5 945 | 2 862 | +82 | +38 | INSP N°106 (CSV / GitHub) |
| **2026-08-29** | **6 041** | 2 911 | +96 | +49 | INSP N°107 (cases from summary) |
| **2026-08-30** | **6 100** | **2 950** | +59 | +39 | INSP N°108 (both repaired, §2.1) |

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — a third consecutive decline, and the first correct direction call

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch (cases / deaths) | de-batched cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | **272 / 174** (WHO ESR 11) | 567 | 296 |
| 2026-08-02 (EW31) | 7 | **+540** | **+270** | 5 / 31 | 535 | 239 |
| 2026-08-09 (EW32) | 7 | **+579** | **+304** | ≈0 / ≈36 | 579 | 268 |
| 2026-08-16 (EW33) | 7 | **+640** | **+367** | 1 / 3 | 639 | 364 |
| 2026-08-23 (EW34) | 7 | **+563** | **+302** | **2 / 0** | 561 | 302 |
| **2026-08-30 (EW35)** | **7 of 7** | **+516** | **+270** | **0 / 0** | **516** | **270** |

**EW34 → EW35 is −8.3 % on cases and −10.6 % on deaths**, after EW33 → EW34's −12.0 % and
−17.7 %. The report-date flow now runs 640 → 563 → 516 cases and 367 → 302 → 270 deaths: three
consecutive weeks of decline, with the *rate* of decline itself easing.

*Retrospective check of last run's calls.* The 2026-08-25 run extrapolated EW34 at **565 cases
/ 312 deaths** from a 6-of-7-day anchor; the realised full week is **563 / 302** — cases
over-read by **0.4 %**, deaths by 3.3 %. That vindicates the 6-of-7-day convention twice over
(EW33 was −2.8 % / exact). More importantly, **the direction call was right for the first
time in the series**: `G` was cut to a central 0.88 on a support of [0.78, 1.02], and the
realised de-batched ratios are 516/561 = **0.920** (cases) and 270/302 = **0.894** (deaths) —
both inside the interval, straddling the centre. `G` is therefore nudged to central **0.91**
on **[0.80, 1.02]**, the top kept above 1 because the running-median bound doubled (§3.2) and
because 30 Aug is a Sunday (ref 12's weekday effect).

### 3.2 The batch channel is completely dry for the first time — but the daily series is lumpier

**EW35's labelled retrospective movement is literally zero on both metrics.** SitReps N°102 –
N°108 record no retrospective case, no retrospective death, no provincial harmonisation and no
reclassification. This is the **sixth consecutive dry week** and the first week of the outbreak
with an empty labelled batch on *both* metrics. (EW34 is revised upward from the last run's
count of 1 case to **2**: the 19 Aug Tshopo retrospective case *and* the 22 Aug Haut-Uélé case
"added following data correction and reconciliation … not counted among the day's 55 new
confirmations".)

Batch shares of a week's reports:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = 0.009 | 31/270 = 0.115 |
| EW32 alone | ≈0/579 = 0.000 | ≈36/304 = 0.118 |
| EW33 alone | 1/640 = 0.002 | 3/367 = 0.008 |
| EW34 alone | 2/563 = 0.004 | 0/302 = 0.000 |
| **EW35 alone** | **0/516 = 0.000** | **0/270 = 0.000** |
| EW31–35 pooled *(post-dump)* | 8/2 838 = **0.003** | 70/1 513 = **0.046** |

**Nowcast-It running-median check** (ref 1: replace the last data point by the running median
of the previous three; the excess is an *upper bound* on the implied batch), recomputed over
full 7-day weeks:

| week | daily case excesses | Σ | share | daily death excesses | Σ | share |
|---|---|---|---|---|---|---|
| EW34 (17–23 Aug) | 0, 19, 0, 1, 0, 0, 0 | 20 | 0.036 | 0, 3, 0, 0, 8, 0, 0 | 11 | 0.036 |
| **EW35 (24–30 Aug)** | 2, 0, **11**, 0, **13**, **15**, 0 | **41** | **0.079** | 0, 0, **7**, 3, 0, **11**, 1 | **22** | **0.081** |

**The bound has roughly doubled on both metrics** while the labelled batch went to zero. That
apparent contradiction is resolved by looking at what the spikes are made of:

* **26 Aug (+11 cases, +7 deaths):** Ituri returned **52 positives from only 152 samples
  (34.2 %)** — the lowest throughput day of the week at the highest positivity — of which
  **21 were deceased**; nationally **35 of the day's 42 deaths (83.3 %) were community deaths
  confirmed by post-mortem swab**, with 87 death alerts received in Ituri and 65 bodies
  swabbed.
* **29 Aug (+15 cases, +11 deaths):** Ituri returned 61 positives from 342 samples of which
  **28 were deceased**, North Kivu's positivity jumped to 17.8 % (28 of 157) from 6.5 % the
  day before, and **41 of the day's 49 deaths (83.7 %) were community deaths**.

These are **post-mortem-swab surges inside the routine pipeline**, not database dumps: the
events are newly confirmed, and their occurrence-to-report delay is long because they were
detected only at death. They therefore belong in the lognormal tail (they raise `s`), not in
the harmonisation channel (they do **not** raise `q`). The exact agreement of daily
confirmations with daily laboratory positives (§2.2) is the check that no already-confirmed
case was re-injected.

**The harmonisation channel is now 39 days overdue.** The last full provincial harmonisation
was 22 Jul (cases 2 536 → 2 905, deaths 1 033 → 1 269) against an observed cadence of 17–19
days (16 Jun → ~5 Jul → 22 Jul). Two live signals that *something* still awaits reconciliation:

* Ituri's treatment-centre deaths carried as "**to be allocated**" by health zone grew
  **233 (22 Aug) → 280 (25 Aug) → 314 (29 Aug) → 329 (30 Aug)**. These deaths *are* inside the
  national totals — a geographic-attribution backlog, **excluded** from `q` — but the
  divergence is now +96 in eight days.
* **Africa CDC explicitly calls, in its briefs on the data of 27 and 28 Aug 2026, for
  discordant or "unventilated" data to be reconciled quickly.**

Net: `q_cases` **held** at `U(0.05, 0.18)` (central 0.115) — the running-median bound of 0.079
sits comfortably inside it, and cutting it on a zero labelled count would ignore that bound;
`q_deaths` cut marginally to `U(0.08, 0.23)` (central 0.155) on two consecutive fully-dry death
weeks. The harmonisation-delay support is **widened at the top, U(6, 33) → U(6, 38) days**: an
EW35 event destined for the batch channel must wait longer than a July one did, because the
channel that would carry it has not fired for 39 days.

### 3.3 Onset-vs-report gap: the epicentre pipeline genuinely accelerated

This is the first week of the series with a step change in the epicentre indicators that is
not noise-shaped, corroborated on four independent measures at once.

**Faster (accelerants):**

* **Investigation of validated suspected cases was 100 % on every single day of EW35** —
  390/390 (25 Aug), 431/431 (26), 400/400 (27), 395/395 (28), 320/320 (29), 258/258 (30) —
  against an EW34 mean of **89.3 %** with a 73.9 % worst day.
* **Alert volume rose sharply**: 2 371 / 2 026 / 2 033 / 2 025 / 1 830 / 1 628 per day on
  25–30 Aug, against EW34's 1 164 – 1 840. Verification 91.7 / 82.8 / 86.3 / 80.9 / 77.4 /
  94.7 % (mean 85.6 %).
* **National laboratory throughput rose**: ≈430 / 372 / 498 / 569 / 537 / 530 samples per day
  (2 936 for the six documented days) against EW34's ≈420 – 490.
* **National positivity fell**: ≈13.3 / 21.8 / 13.9 / 14.4 / 17.9 / **11.1 %**, pooled
  444/2 936 = **15.1 %**, against EW34's 18 – 27 %. Ituri ran 14.7 / 34.2 / 14.7 / 18.4 / 17.8
  / **14.1 %**; North Kivu fell to **4.0 – 11.9 %** except the 29 Aug post-mortem surge.
  *Falling positivity on rising throughput with 100 % suspect investigation is the signature of
  a testing denominator catching up with incidence*, i.e. a shorter occurrence→confirmation
  delay.
* **The contact denominator recovered and grew**: contacts to follow 24 106 (24 Aug) → 21 959
  (25) → 26 850 (26) → **28 372 (27)** → 25 015 (28) → 22 463 (29) → 24 330 (30), against the
  22 Aug collapse to 17 127.
* Teams were deployed in Bas-Uélé on 30 Aug for contact follow-up, alert verification and
  active case search.

**Slower (drags — the periphery did not improve, and the crossings got worse):**

* **Contact follow-up is flat and mostly below threshold**: 80.9 / 84.6 / 82.3 / 87.3 / 84.4 /
  82.4 / 86.3 % on 24–30 Aug, mean **84.0 %** against EW34's 84.1 %, below the 85 % threshold
  on four of seven days.
* **Province non-reporting continued and in places worsened**: **11 of Ituri's health zones
  sent no contact-follow-up data on 24 Aug** (against six on 23 Aug and eight on 22 Aug);
  **Haut-Uélé transmitted no alert or contact data at all on 25 Aug** and is marked "not
  available" throughout the national alert table; South Kivu transmitted no alert data on
  **26 and 28 Aug**; alerts came from only **five of six provinces on 29 and 30 Aug**;
  Tshopo's contact follow-up collapsed to **44 % on 29 Aug** from 100 % on the other days;
  Bas-Uélé held **48.2 – 63.3 %** all week.
* **Only ONE of Ituri's 11 strategic points of entry and control (9.09 %) functioned without
  interruption** on 24, 25, 26, 27 and 29 Aug. National point-of-entry reporting completeness
  ran 80.1 / 81.9 / 83.2 / 89.5 / 84.8 / 80.8 / 83.7 % (mean **83.4 %**, below the 85 %
  threshold on six of seven days), with Bas-Uélé **22.2 %** (24 Aug), 35.0 %, 50.0 %, n/a,
  60 %, 45 %, 55 %; Haut-Uélé 36 – 72.7 %; South Kivu 55.5 %; only **7 of Tshopo's 20** planned
  points of control activated.
* **A pay strike closed five Haut-Uélé points of control** (Dusu, Apodo, Aungba, PK6 Niangara,
  Gossamu) on 24–26 Aug; by 29–30 Aug the strike attribution is dropped but six Haut-Uélé
  points still transmit nothing.
* **Positivity in the newest foci remains extreme**: Haut-Uélé returned **eleven positives
  from eleven samples (100 %) on 27 Aug**, then 17.4 % (28), 22.6 % (29) and **35.2 %** (30) —
  the newest provinces still test almost nobody who is not already very likely positive.
* **Internal inconsistencies persist**: the 25 Aug report's key messages give 5 656 / 2 715
  against 5 713 / 2 744 in its own tables; the 26 Aug key messages state 68.0 % of suspected
  cases investigated where the surveillance section states 431/431 = 100 %; and **Africa CDC's
  own briefs on the data of 25–28 Aug carry inconsistent report numbers (No. 99, 104, 101,
  102) citing DRC SitReps No. 103, 104, 104 and 106**, so the provenance of the figures they
  publish cannot be traced reliably — which is why the new non-INSP sources are used only as
  corroboration, never to override INSP on a matching date.

Net for the **case** cohort: the epicentre — 70.0 % of EW35's confirmations (361 of 516;
Ituri + North Kivu 469 of 516 = 90.9 %) — is measurably faster, while the periphery (Haut-Uélé
41, Tshopo 4, Bas-Uélé 2 = 9.1 % of the cohort) is unchanged to worse. So `m_cases` is
**shortened modestly** and `s_cases` **re-widened** to carry the sharpened bimodality.

### 3.4 Deaths: attribution moved the other way

* **Community share of confirmed deaths ROSE to 63.3 %** in EW35 — 18/35 (24 Aug), 11/29 (25),
  35/42 (26), 23/38 (27), 24/38 (28), 41/49 (29), 19/39 (30), pooled **171/270** — against
  **171/302 = 56.6 %** in EW34 and WHO's six-week benchmark of ≈60 %. More of the death cohort
  now needs a post-mortem swab before it can be counted.
* **Ituri's swab coverage of death alerts fell across the week**: 62 of 83 (74.7 %) on 23 Aug,
  71 of 86 (**82.6 %**) on 25, 65 of 87 (74.7 %) on 26, 66 of 98 (**67.3 %**) on 27, and 48 of
  83 (**57.8 %**, nine failures, nine bodies unswabbed for community resistance) on 30 Aug.
* **Post-mortem confirmation at the crossings collapsed**: of three lifeless bodies intercepted
  on 25 Aug only one (**33.3 %**) was swabbed and secured; on 26 Aug the single body
  intercepted at Magambe (Isiro) was **released by the security services before it could be
  swabbed (0 %)**; a body at Mangina (Komanda) could not be swabbed for security reasons on
  both 24 and 25 Aug.
* **Refusals and violence persist**: refusals of sampling at Nia-Nia and of swab at Alimasi all
  week; resistance at Bambu, Fataki and Mandima on 30 Aug; two burial-team members assaulted at
  Rwampara (Makabo) on 24 Aug and a team member killed in a road traffic accident at Bambu; the
  Bundji cemetery road (Beni) impassable on 26–30 Aug, the security pillar having to escort the
  burial team there on 29 Aug.

For the majority still detected post-mortem, onset → ascertainment ≈ onset → death (WHO's
**median 8 days**) **plus** a post-mortem swab, laboratory confirmation and national
consolidation. `m_deaths` is therefore **nudged slower** and `s_deaths` **re-widened**.

### 3.5 Both institutions still flag the recent data as incomplete

INSP's standing footnotes are unchanged: figures are "liable to change after harmonisation of
data across the levels of the health pyramid", the data are "updated following the continuous
DHIS2 cleaning, reclassification and harmonisation process", suspected community deaths are
"under in-depth investigation for possible reclassification", and the fluctuations of the
epidemic curve "must be interpreted with caution because of **notification delays and the
progressive consolidation of the data**", with the most recent period of the symptom-onset
curve explicitly flagged as potentially incomplete. WHO "again shades the most recent
epidemiological week of its curve as incomplete because of reporting delays". **The last
measured onset-date completeness remains 3 066 of 3 874 = 79.1 % (data of 3 Aug)** — now four
weeks old; no more recent figure exists in the repository.

### 3.6 Uganda: what changed since the 2026-08-25 run

* **The dashboard is now 35 days stale** (`"Updated 35 days ago"`, 28 last week). The Ugandan
  anchor is **33 days before** the current week-ending, against 26 last week.
* **No new Ugandan surveillance source entered the repository this week.** The newest
  Uganda-specific item remains Africa CDC brief **No. 83 of 8 Aug 2026** (Uganda retained only
  as a closed-outbreak historical total: 20 confirmed cases, 2 deaths, 18 recoveries, 4
  health-worker infections, one affected district, excluded from DRC operational indicators);
  WHO's 16 Aug report mentions Uganda only as a country at elevated importation risk. The
  evidence that detection capability is being *maintained* is itself now three weeks old.
* **Reintroduction pressure remains high**: DRC's outbreak now spans **60 of 151 health zones**
  in six provinces (57 a week ago), and **254 483 – 323 949 travellers a day** passed DRC's
  monitored crossings during EW35.

Net: `pub` widened from U(0, 17) to **U(0, 21) days**, and Uganda's `m` upper bounds widened
(cases 16.0 → 17.0, deaths 18.0 → 19.0 days) to reflect the ageing evidence base.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference
(symptom-onset) week and columns = reporting delay, and the delay PMF is applied to the
right-truncated most recent row (§6, refs 1–3, 7, 13). Because DRC and Uganda publish
**report-date cumulative counts** and no public reporting triangle, the delay PMF is specified
**parametrically** from §3 plus published EVD and nowcasting benchmarks (§6) and propagated by
Monte Carlo over parameter uncertainty (200 000 draws in 400 parameter replicates; `numpy`
seed 20260901).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW35):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 21) -> dashboard publication cadence (static for 35 days)
```

Present in EW35's report iff `j + D ≤ 6` (the report of Sun 30 Aug); present by the end of
horizon week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published `still_unreported`
medians are re-derived from the *3-dp-rounded* medians of `u0` and `l_k` so that they hold
exactly at the published precision too.

### Priors

| | m (days) | s | q | harm. delay (days) | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(4.4, 7.7) | U(0.68, 1.03) | U(0.05, 0.18) | U(6, 38) | U(0.13, 0.37) | — |
| DRC deaths | U(6.7, 11.2) | U(0.80, 1.12) | U(0.08, 0.23) | U(6, 38) | U(0.10, 0.30) | — |
| Uganda cases | U(6.5, 17.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 21) |
| Uganda deaths | U(8.5, 19.0) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 21) |

**Changes from the 2026-08-25 run, and why**

| parameter | 2026-08-25 | 2026-09-01 | reason |
|---|---|---|---|
| DRC cases `m` | 4.6–8.0 | **4.4–7.7** | first non-noise step change in the series: validated suspects investigated **100 % on 7/7 days** (vs 89.3 % mean, 73.9 % worst day in EW34); alerts 1 628–2 371/day (vs 1 164–1 840); throughput ≈372–569/day (vs ≈420–490); national positivity 15.1 % pooled (vs 18–27 %), North Kivu down to 4.0–11.9 %. Move kept small (−0.25 d on the median) because the periphery did not improve and ref 8 warns a declining phase biases data-driven delay estimates *upward* |
| DRC deaths `m` | 6.6–11.0 | **6.7–11.2** | community share of confirmed deaths 56.6 % → **63.3 %**; Ituri swab coverage 74.7 → 82.6 → 74.7 → 67.3 → **57.8 %**; intercepted-body swabbing at crossings 33.3 % then **0 %** |
| DRC `s` (both) | 0.66–1.00 / 0.78–1.10 | **0.68–1.03 / 0.80–1.12** | bimodality **sharpened**, not resolved: epicentre at 100 % investigation while 11 Ituri health zones sent no contact data on 24 Aug, Haut-Uélé nothing at all on 25 Aug, South Kivu nothing on 26 and 28 Aug, Tshopo follow-up 44 % on 29 Aug, Bas-Uélé 48–63 %, and only 1 of Ituri's 11 strategic crossings working. Also absorbs the 26/29 Aug post-mortem surges |
| DRC `q` cases | 0.05–0.18 | **unchanged** | labelled batch is **zero**, but the Nowcast-It running-median bound **doubled** to 0.079; cutting `q` on the labelled count alone would ignore that bound |
| DRC `q` deaths | 0.09–0.24 | **0.08–0.23** | two consecutive fully-dry death weeks; pooled EW31–35 death batch share 0.046 |
| harm. delay | U(6, 33) | **U(6, 38)** | **39 days** now since the 22 Jul dump against a 17–19-day cadence; Ituri's "to be allocated" deaths 233 → 329 in eight days; Africa CDC calls on 27–28 Aug for "unventilated" data to be reconciled |
| DRC cases `p_perm` | 0.13–0.38 | **0.13–0.37** | falling positivity on rising throughput. Against: Haut-Uélé 11/11 positives (100 %) on 27 Aug and 35.2 % on 30 Aug; community-death share up; Ituri crossings at 9.09 % |
| DRC deaths `p_perm` | 0.09–0.29 | **0.10–0.30** | falling swab coverage, 0–33 % swabbing of intercepted bodies, persistent refusals (Nia-Nia, Alimasi, Bambu, Fataki, Mandima) and assaults (Rwampara 24 Aug; Bundji road impassable 26–30 Aug) |
| Uganda `pub` | U(0, 17) | **U(0, 21)** | dashboard static for **35 days**; anchor 33 days behind the week-ending |
| Uganda `m` upper | 16.0 / 18.0 | **17.0 / 19.0** | newest Ugandan source is 8 Aug; the maintained-capability evidence is three weeks old |
| growth `G` (implied counts only) | 0.78–1.02, central 0.88 | **0.80–1.02, central 0.91** | realised de-batched ratios 0.920 (cases) / 0.894 (deaths) — inside last run's interval and near its centre |
| implied-count `R_W` | extrapolated EW34 (565/312) | **OBSERVED full-week EW35 (516/270)** | 7 of 7 days observed; no completion arithmetic needed |

**Anchoring of `m`.** With m = 6.05 and s = 0.855 the DRC case delay has mean
6.05·e^{0.366} = **8.7 days**; with m = 8.95 and s = 0.96 the death delay has mean **14.2
days**. These straddle the North Kivu 2018–19 benchmark **mean 11.6 days (95 % CI 11.3–11.9)**
(ref 4), cases faster (decentralised laboratories, ≈372–569 samples analysed nationally per
day) and deaths slower (post-mortem-dominated ascertainment on WHO's 8-day onset→death
median). The *shape* — a long, shrinking tail — follows ref 5 (mean delay fell **81.1 %, from
17.4 to 3.3 weeks**, over the first five months of the 2018–19 epidemic); this outbreak is ~16
weeks old. Ref 3 is the scale check from a **well-functioning** system: German COVID-19
hospitalisation nowcasting had same-day completeness of only **50–60 %**, "around **85 % were
reached after 14 days**", and "even after 70 days, there were **upward corrections of more than
3 %**" — measured from *hospitalisation*, not *symptom onset*, so an onset-week completeness of
~15 % for eastern DRC is of a plausible order. Ref 11 is the corresponding check for
**deaths**: only **17.8 % of COVID-19 deaths were reported without delay or the day after,
while 40.5 % were reported more than 30 days late**. Ref 12 bounds the plausible month-scale
drift in `m` at roughly ±3 days (median delay 5 days in week 10 → 8 days in week 14) and
documents the weekday effect that makes the Sunday 30 Aug figure of 59 confirmations partly an
artefact. **New this run, ref 13** (van de Kassteele, Eilers & Wallinga 2019) supplies two
things the run needed: (a) a *maximum-delay* benchmark from a strong European system — in the
2013–14 Dutch measles outbreak the "average reporting delay was **12 days** and **99 % of all
cases were being reported within 6 weeks (42 days)**", i.e. a four-week horizon does **not**
close the tail even there, which is the direct warrant for a non-trivial `still_unreported_+4`;
and (b) the warning that in a smooth nowcast "any **sudden changes in the reporting process
will be manifested as gradual trends**", which is exactly why the lumpy harmonisation channel
is kept as a **separate discrete component** rather than folded into the lognormal. It also
notes that "as we go further back in time, more symptomatic cases are being reported. As a
result, the **prediction interval gets narrower**" — the justification for the wide intervals
on a current-week cohort. *Not used:* the NEJM 6.0-day median alert→confirmed-report figure
(ref 6) remains paywalled and unverifiable.

**`p_perm` is not the object of this estimate.** It enters only so that
`still_unreported_+4` is a proper bridge, and is given a wide prior on independent in-repo
evidence that permanent loss for a *current-week* cohort is material: Haut-Uélé returning 11
positives from 11 samples; 63.3 % of confirmed deaths detected only post-mortem with Ituri swab
coverage down to 57.8 %; bodies intercepted at points of control released unswabbed; one of
Ituri's eleven strategic crossings functioning; Africa CDC's standing estimate that actual
contact tracing runs at **17.7–26.5 %** of the expected level (≈8 contacts listed per case
against a target of 40–60); and the precedent of the Mongbwalu retrospective review, which
surfaced community deaths never notified.

### Sensitivity (medians; same seed, one parameter block at a time)

| variant | DRC cases `u0` | DRC cases `s4` | DRC deaths `u0` | DRC deaths `s4` |
|---|---|---|---|---|
| **chosen** | **0.855** | **0.295** | **0.904** | **0.305** |
| harm. delay U(6, 33) *(last run)* | 0.855 | 0.282 | 0.904 | 0.287 |
| harm. delay U(5, 45) | 0.855 | 0.306 | 0.904 | 0.323 |
| harm. delay U(12, 45) | 0.855 | 0.311 | 0.904 | 0.328 |
| `q` at last run's values | 0.855 | 0.295 | 0.905 | 0.304 |
| `q` at the running-median bound (0.02–0.16 both) | 0.851 | 0.293 | 0.897 | 0.298 |
| `m` held at last run's values | 0.863 | 0.299 | 0.902 | 0.302 |
| `m` slower (5.2–8.8 / 7.2–11.8) | 0.880 | 0.306 | 0.911 | 0.313 |
| `m` faster (3.8–6.8 / 5.8–9.8) | 0.832 | 0.292 | 0.885 | 0.290 |
| `s` at last run's values | 0.857 | 0.291 | 0.906 | 0.300 |

`unreported_this_week` is driven almost entirely by `m` (0.832–0.880 for cases across the
plausible range) and is **completely insensitive** to the harmonisation-delay support; the
**residual at +4** is the reverse, moving ±0.01–0.04 with that support. That is the honest
split: how *much* is missing now is a routine-pipeline question, how *fast* the tail closes is
a harmonisation-timing question. Note that **the whole of this run's `m` shortening moves the
case headline by only 0.008** (0.863 held → 0.855 chosen), which is well inside the 90 %
interval — the interval, not the point, still carries the information.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.855** (0.788–0.904) | 0.330 | 0.135 | 0.059 | 0.036 | **0.295** (0.183–0.391) |
| DRC | deaths | **0.904** (0.853–0.941) | 0.277 | 0.164 | 0.094 | 0.064 | **0.305** (0.200–0.388) |
| Uganda | cases | **0.996** (0.985–0.998) | 0.065 | 0.154 | 0.207 | 0.172 | **0.398** (0.227–0.515) |
| Uganda | deaths | **0.996** (0.987–0.998) | 0.058 | 0.142 | 0.201 | 0.178 | **0.417** (0.262–0.539) |

Horizon week-endings: +1 = 2026-09-06, +2 = 2026-09-13, +3 = 2026-09-20, +4 = 2026-09-27.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | **38.6 %** | 54.4 % | 65.5 % | 0.295 |
| DRC deaths | 30.6 % | 48.8 % | **66.3 %** | 0.305 |
| Uganda cases | 6.5 % | 22.0 % | 60.0 % | 0.398 |
| Uganda deaths | 5.8 % | 20.1 % | 58.1 % | 0.417 |

* **DRC cases** are the least incomplete metric of the run (0.855, down from 0.868) and
  recover fastest in the first week (38.6 %, up from 38.4 %). The improvement is driven
  entirely by the epicentre: 100 % suspect investigation every day, throughput up, positivity
  down. They still leave a residual of ~0.30 because the missing tail is dominated by cases
  never confirmed alive in a system whose newest provinces test at 22–100 % positivity and
  whose epicentre keeps one of eleven strategic crossings running.
* **DRC deaths** drag more than last run in +1 and +2 (attribution needs the case confirmed
  first; 63.3 % of this week's deaths — up from 56.6 % — needed a post-mortem swab after WHO's
  8-day median onset→death, and Ituri swabbed only 57.8–82.6 % of its death alerts). Their
  four-week residual rises from 0.265 to **0.305** and now **exceeds the case residual**, a
  reversal of the ordering held for four runs. This is deliberate and was pre-announced: the
  2026-08-25 run's uncertainty §7.10 flagged that "the death delay tail beyond +4 weeks is
  under-modelled … `late_+3` and `late_+4` for deaths are too large" as the most likely
  direction of error. EW35's evidence — community share up, swab coverage down, intercepted
  bodies released unswabbed — moved it that way.
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2` and
  `late_+3` far exceed `late_+1`: a re-introduction with onset mid-EW35 would be confirmed
  around day 10–19 and then wait for a dashboard that has not refreshed in 35 days, landing in
  week +3 more often than in any other. Its `late_+1` fell again, 0.089 → 0.065, and its
  residual rose 0.334 → 0.398 (cases) and 0.359 → 0.417 (deaths).

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset weeks.
Under exponential growth `G` of the true occurrence cohort, `R_W = I_W · Σ_k w_k/G^k` with
`w_0 = 1−u0`, `w_k = l_k` and a `>+4`-week tail `(1−p_perm) − Σ_{k≤4} w_k` placed at an
effective lag of 5.5 weeks. `R_W` is the **observed full-week EW35 report-date total**
(516 cases / 270 deaths, §3.1) — an observation, not an extrapolation, for the first time.

| G | true EW35 cases | in EW35's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.80 | 459 | 67 | 257 | 135 |
| **0.91** | **588** | **85** | **329** | **174** |
| 1.02 | 709 | 103 | 397 | 209 |

| G | true EW35 deaths | in EW35's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.80 | 193 | 19 | 116 | 59 |
| **0.91** | **272** | **26** | **163** | **83** |
| 1.02 | 352 | 34 | 211 | 107 |

So roughly **260–400 EW35 cases and 115–210 EW35 deaths are expected to arrive as late reports
during 31 Aug – 27 Sep 2026** — overwhelmingly as ordinary daily confirmations belonging to
earlier onset (including post-mortem confirmations of community deaths, which are running at
83 % of the day's deaths on the surge days), plus, on the observed 17–19-day cadence now 39
days overdue, a possible provincial-database harmonisation of the 22 July type inside +1…+3.
These are **10–20 % below last run's 280–450 cases and 135–255 deaths**, almost entirely
because the report-date flow declined again and `R_W` fell from 565 to 516, not because the
delay itself changed. Uganda: implied late counts ≈ 0, the cohort being almost certainly empty.
The implied EW35 deaths/cases ratio of 272/588 = **46 %** tracks the reported series (EW35
270/516 = 52 %; cumulative confirmed CFR 2 950/6 100 = **48.4 %**); the excess over any
plausible true CFR is the signature of post-mortem-dominated ascertainment, i.e. of the
*permanent case* undercount, not of backfill.

### Retrospective check of the 2026-08-25 forecast against what has since been observed

* **The EW34 volume call was excellent.** Last run extrapolated 565 cases / 312 deaths from a
  6-of-7-day anchor; the realised full week is **563 / 302** (cases **−0.4 %**, deaths +3.3 %).
  Over three runs the convention has produced errors of −2.8 %, 0.0 % and +0.4 % on cases.
* **The direction call was RIGHT for the first time.** `G` was cut to a central 0.88 on
  [0.78, 1.02]; the realised de-batched ratios are 0.920 (cases) and 0.894 (deaths). After
  three consecutive wrong direction calls, one correct call is not yet a pattern, so `G`'s
  support is only narrowed at the bottom (0.78 → 0.80) and its centre moved to 0.91.
* **The batch-timing call was wrong for a sixth consecutive week — but in a new way.** `q` was
  set at ≈0.115 (cases) and ≈0.165 (deaths); EW35's *labelled* retrospective movement is
  **zero on both metrics**, yet the *running-median* bound doubled. The response is to hold
  `q_cases` rather than cut it again, and to reclassify the lumpiness as routine-pipeline
  post-mortem surges (raising `s`) rather than batch.
* **The `m`-holding policy is broken deliberately, once.** Last run held `m` after two
  reversals; this run shortens `m_cases` by 4 % on a four-indicator step change and nudges
  `m_deaths` slower by 2 % on a six-point rise in the community-death share. The sensitivity
  table shows the whole case move is worth 0.008 on the headline.
* **The `+1` late fraction is still NOT directly checkable.** In report-date data a late report
  of an EW34 onset is indistinguishable from an on-time report of an EW35 onset, except when it
  comes through the batch channel and is labelled as such. This is a structural limitation of
  the published data, not an oversight, and it is why the delay PMF remains parametric.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.868 → **0.855** with the
  residual 0.292 → **0.295**; DRC deaths 0.903 → **0.904** with the residual 0.265 → **0.305**;
  Uganda 0.994 → **0.996** (cases) and 0.996 → **0.996** (deaths), both with later backfill and
  larger residuals because the dashboard is now 35 days stale.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed/re-verified **2026-09-01** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>. **Re-verified
   directly this run.** Reverse-time-hazard nowcasting; empirical delay PMF `ĝ_x = n_{+x}/N_{+x}`,
   "the empirical conditional probability (Pr̂(X = x | X ≤ x))"; truncation adjustment as the
   telescoping product `∏_{u=C−t+1}^{C}[1−ĝ_u] = #{X≤C−t}/#{X≤C} ≈ Pr̂(X ≤ C−t | X ≤ C)`.
   Moving window `m = 7` best on the 3 Mar 2019 DRC Ebola snapshot (**MAE 1.66, MSE 15.13,
   95 % PI coverage 95.34 %**), m = 8 best on 10 Mar (MAE 1.85, MSE 29.9, 95.45 %), m = 3 best
   on 19 Mar (MAE 2.17). Sudden surges handled "by … **replacing the last data point … as the
   running median of the previous three data points**" — the rule applied in §3.2. Performance
   evaluated "against the **true incidence reported eight weeks later** (n = 8) for the same
   dates of onset".
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   and preprint medRxiv 2025.08.14.25333653. An empirically-driven **chain ladder** method
   "based on the approach used by Wolffram et al. (2023) as a reference model in the German
   COVID Nowcast Hub", adapted from actuarial science, which "uses historical reporting patterns
   to estimate not-yet-reported cases"; reporting triangle with rows = reference time, columns =
   delay; the authors "recommend tuning it for your context".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", PLOS Comput Biol 19(8):e1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394> ·
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC10446237/>. **Re-verified directly this run.**
   "**Same-day values covered 50–60 % of the ultimately reported hospitalizations**";
   "**around 85 % were reached after 14 days**"; "even after 70 days, there were **upward
   corrections of more than 3 %**"; state-level spread "In Bremen (HB) it exceeded 75 %, whereas
   it was below 50 % in Saxony (SN) and Hamburg (HH)". Also: models that "based uncertainty
   intervals directly on the errors of past real-time nowcasts" were better calibrated, most
   model-based intervals being overconfident — the justification for the wide parameter priors.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; nowcasts failed "when the
   reported incidence abruptly changed over time". (Publisher page 403s to automated fetch;
   figures re-confirmed via indexed search this run.)
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI
   2.7–4.2) in September 2018** — basis for a long but shrinking tail.
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "the median time from an alert of onset of illness
   to official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could again **not**
   be verified directly (paywalled), so it is again **not** used to anchor `m`.
7. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* 17(169):20200447 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568> ·
   <https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/>. "**The uncertainty
   in the reporting delay is greatest in the most recently reported (last observed) weekly
   incidence data point; thus, we exclude the last weekly incidence data point**", using "a
   non-parametric actuaries method that adapts survival analysis for use with right truncated
   Ebola weekly incidence data by employing point estimation based on reverse time hazards".
   The excluded point is precisely the quantity estimated here.
8. **Charniga K., Park S.W., Akhmetzhanov A.R. et al., "Best practices for estimating and
   reporting epidemiological delay distributions of infectious diseases", *PLoS Comput Biol*
   20(10):e1012520 (2024), doi:10.1371/journal.pcbi.1012520** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (arXiv 2405.08841). "Right truncation is
   common in data where case ascertainment depends on the secondary event… Not accounting for
   right truncation can lead to underestimating the mean delay." And, decisively for a third
   consecutive declining week: "**During the increasing phase of an epidemic, patients with
   short delays are overrepresented in the recent data… Conversely, when the epidemic is
   decreasing, patients with long delays are overrepresented in the recent data, leading to the
   overestimation of delay intervals.**" The authors further advise "**do not adjust for right
   truncation and dynamical bias at the same time**". This is why `m_cases` is shortened only
   marginally despite a strong acceleration signal — a data-driven estimate in a declining phase
   would drift the other way — and why the within-week uniform occurrence day and the
   growth-corrected count arithmetic in §5 are kept separate.
9. **"Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC"** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/>. Independent benchmark for *date* rather
   than *report* incompleteness in EVD line lists: "in about **30 %** of the remaining records,
   either their dates of onset or removal were missing". Directly comparable to INSP's 79.1 %
   onset-date completeness (§3.5).
10. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg
    Infect Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. "The median
    time from alert transmission to the arrival of the investigation team on site was **11
    minutes (IQR 10–15)**"; "an investigation was initiated within 2 hours … for **188 184
    (96.6 %)** alerts". The alert step is not normally binding when the system works — which is
    why EW35's 100 % investigation of validated suspects is read as the system working, and the
    non-reporting provinces as genuine degradation.
11. **Carvalho C.A. et al., "Delay in death reporting affects timely monitoring and modeling of
    the COVID-19 pandemic", *Cadernos de Saúde Pública* 37(7), 2021,
    doi:10.1590/0102-311x00292320** — <https://pubmed.ncbi.nlm.nih.gov/34406216/> ·
    <https://www.scielo.br/j/csp/a/hLW4yM3qKGBDk8kp9ZdxNCf/>. "Only **17.8 % of deaths were
    reported without delay or the day after, while 40.5 % were reported more than 30 days
    late**". Quantitative support for the **death** channel being both later and heavier-tailed
    than the case channel — the basis for `s_deaths ∈ U(0.80, 1.12)` and for the substantial
    `>+4`-week death tail that this run enlarges.
12. **Günther F., Bender A., Katz K., Küchenhoff H., Höhle M., "Nowcasting the COVID-19 pandemic
    in Bavaria", *Biometrical Journal* 63(3):490–502 (2021), doi:10.1002/bimj.202000112** —
    <https://pmc.ncbi.nlm.nih.gov/articles/PMC7753318/> ·
    <https://onlinelibrary.wiley.com/doi/full/10.1002/bimj.202000112>. Hierarchical Bayesian
    nowcast whose delay model includes "a categorical **weekday effect of the reporting day**
    with a common effect for holidays and Sunday, since there are **substantial differences in
    the reported case numbers over the week**", and whose delay distribution is explicitly
    time-varying: the **median delay increased from 5 days (week 10) to 8 days (week 14)**, the
    authors finding that "**ignoring such changes can severely bias the predicted number of
    disease onsets**". Two uses here: it bounds the plausible month-scale drift in `m` at
    roughly ±3 days (the width of the `m` prior), and it is the warrant for treating the Sunday
    30 Aug figure of 59 confirmations as partly a reporting-day artefact.
13. **NEW this run — van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of
    New Symptomatic Cases During Infectious Disease Outbreaks Using Constrained P-spline
    Smoothing", *Epidemiology* 30(5):737–745 (2019), doi:10.1097/EDE.0000000000001050** —
    <https://pmc.ncbi.nlm.nih.gov/articles/PMC6684223/> · <https://pubmed.ncbi.nlm.nih.gov/31205290/>.
    **Verified directly this run.** Bivariate P-spline smoothing of reported cases by time of
    symptom onset and delay. Three load-bearing statements: (a) in the 2013–14 Dutch measles
    outbreak the "**average reporting delay was 12 days and … 99 % of all cases were being
    reported within 6 weeks (42 days)**", with the maximum delay set at **D = 42 days** — so
    even in a strong European system a four-week horizon does not close the tail, which is the
    direct warrant for a non-trivial `still_unreported_+4`; (b) "**modeling sudden changes in
    the reporting process can be challenging. Currently, any sudden changes in the reporting
    process will be manifested as gradual trends**" — the warrant for keeping the lumpy
    harmonisation channel as a *separate discrete component* rather than smoothing it into the
    lognormal; (c) "**As we go further back in time, more symptomatic cases are being reported.
    As a result, the prediction interval gets narrower**" — i.e. uncertainty is by construction
    largest on the current week, the justification for the interval widths published here. The
    paper also documents a seasonal lengthening ("In July and August, the reporting delays get
    less concentrated"), a reminder that `m` is a time-varying quantity.

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both
   WHO and INSP shade as incomplete. If the cohort were instead defined by *local notification*
   week (the reference implicit in the provincial databases and in INSP's notification-week
   curve), `unreported_this_week` would collapse to roughly the harmonisation weight alone
   (≈0.115 cases, ≈0.155 deaths). Stated explicitly for that reason.
2. **EW35 has no WHO cross-check.** The Africa CDC briefs of 25–28 Aug are the first non-INSP
   sources inside an anchor week since EW33, but Africa CDC's own report numbering is
   self-inconsistent for exactly those four days (Nos. 99, 104, 101, 102 citing DRC SitReps
   Nos. 103, 104, 104, 106), so their provenance "cannot be traced reliably" per
   `context_summary.json`. The newest WHO source is still 16 Aug. If WHO's next report reveals
   a reconciliation inside EW35 that INSP did not label, `q` is understated. WHO's 7-day window
   also closes a day before its stated as-of date, so future cross-checks must be aligned on
   cumulative totals, not increments.
3. **The batch channel: postponed, replaced, or about to fire?** The +1…+4 late fractions are
   published as a smooth PMF, but the lumpy channel fires discretely and has now been silent for
   **39 days** against a 17–19-day cadence, while even the small labelled reconciliations that
   replaced it stopped this week. If a 22-July-scale harmonisation lands in week +1 or +2, the
   realised `late_+1`/`late_+2` will be much larger than 0.330/0.135 and `late_+3`/`late_+4`
   correspondingly smaller; if the mechanism has been permanently replaced,
   `still_unreported_+4` is overstated. §4's sensitivity table bounds the effect on the residual
   at roughly ±0.01–0.04. Ituri's "to be allocated" death backlog (233 → 329 in eight days) and
   Africa CDC's 27–28 Aug call to reconcile "unventilated" data are the strongest live signals
   that *something* still has to be reconciled — but that backlog is inside the totals, a
   geographic-attribution problem, and is deliberately excluded from `q`.
4. **The running-median bound doubled while the labelled batch went to zero.** The
   interpretation adopted here — that the 26 and 29 Aug spikes are post-mortem-swab surges in
   the routine channel, evidenced by 21 and 28 deceased among Ituri's positives and 83 % of
   those days' deaths being community deaths, plus the exact day-by-day agreement of
   confirmations with laboratory positives — is a judgement, not a measurement. If those spikes
   were in fact unlabelled reconciliations, `q_cases` should be nearer 0.08 than 0.115 and the
   `+1`/`+2` split shifts later. The "q at the running-median bound" sensitivity row bounds this
   at 0.004 on the case headline.
5. **The acceleration signal may be an artefact of a falling denominator.** 100 % investigation
   of validated suspects is easier to achieve when the number of validated suspects is falling
   (390 → 431 → 400 → 395 → 320 → 258 across the week) and when whole provinces are not
   reporting. Positivity also falls mechanically if the sampling frame widens faster than
   incidence. The `m` move was therefore kept to 4 % and the interval left wide.
6. **The deceleration may be reporting, not epidemiology.** Three consecutive weeks of decline
   (−12.0 %, then −8.3 % on cases) coincide with persistent province-level non-reporting, a pay
   strike in Haut-Uélé and Ituri running one of eleven strategic crossings. Ref 8's dynamical
   bias cuts the other way: in a genuinely declining phase, long delays are over-represented in
   recent data, so a *data-driven* delay estimate would be biased upward. The parametric `m` is
   deliberately insulated from both effects.
7. **Deaths vs cases split, and the reversed ordering.** For the first time the death residual
   at +4 (0.305) exceeds the case residual (0.295). This is driven by a real six-point rise in
   the community-death share, falling swab coverage and the 0–33 % swabbing of intercepted
   bodies — but a six-point week-on-week move in a ratio whose recent history is 67–71 % (EW32),
   58.2 % (EW33), 56.6 % (EW34), 63.3 % (EW35) is within the observed variation. An explicit
   two-component death model (fast intra-CTE deaths, slow community deaths) could shift
   `unreported_this_week` for deaths by ±0.04 and the residual by more.
8. **Onset-date completeness caps what any onset-week estimate can mean.** The last published
   figure is **79.1 %** (3 066 of 3 874 confirmed cases with vital status and onset date, data
   of 3 Aug), now four weeks old. Part of what is modelled as reporting delay is delay in
   *dating*, not in reporting — the same phenomenon ref 9 quantifies at ~30 % missing
   onset/removal dates for 2018–2020 and ref 12 at 50–60 % missing onset information near the
   present.
9. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the 42-day
   countdown having completed on 2 Aug, and its anchor is now **33 days** older than the week
   end with no Ugandan source newer than 8 Aug. Its intervals are correspondingly wide and are
   compressed only by the [0,1] ceiling (`hi90` sits at the 0.998 clamp for
   `unreported_this_week`). Uganda rows must not be pooled or averaged with DRC's.
10. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains `p_perm`
    (never reported) *plus* the part of the delay tail beyond four weeks, and should be read as
    an **upper bound on the permanent undercount for this week's cohort**: DRC cases 0.295, DRC
    deaths 0.305, Uganda cases 0.398, Uganda deaths 0.417.

    Against the **same-day companion permanent-undercount run**
    (`forecasts/underreporting/2026-09-01_full.csv`, separately estimated, **same anchor
    2026-08-30**: DRC cases `underreporting_rate` **0.385**, 90 % 0.241–0.530; DRC deaths
    **0.187**, 90 % 0.093–0.331) the **deaths** bridge holds comfortably — 0.305 > 0.187, the
    gap being the part of the delay tail running beyond +4 weeks — and this run's raised death
    residual **closes the divergence flagged last week**: the parallel combined-pipeline run
    `forecasts/all/underreporting/2026-08-25_full.csv` put DRC deaths at **0.350**, and the
    2026-08-25 backfill run warned that if a *current-week* death `p_perm` really were 0.35 its
    residual of 0.265 would fail the bridge. At 0.305 the gap is now 0.045 rather than 0.085,
    and with this run's current-week death `p_perm` centred on **0.20** the required ordering
    `still_unreported_+4 ≥ p_perm(current week)` holds with room. For **cases** the four-week
    residual (0.295) again sits below the companion figure (0.385), as in every previous run.
    That is not an inconsistency to be smoothed away: the companion estimate is an
    **outbreak-cumulative** undercount dominated by April–May 2026, when about six weeks of
    transmission in Mongbwalu went entirely undetected and a retrospective record review
    surfaced community and hospital deaths never notified, whereas this residual applies to a
    **current-week** cohort in a system that now analyses 372–569 samples a day at 11–18 %
    epicentre positivity. The two refer to different cohorts and must not be differenced
    directly; the ordering that must hold is `still_unreported_+4 ≥ p_perm(current week)`, and
    with current-week `p_perm` priors centred on 0.25 (cases) and 0.20 (deaths) it does.

    **Uganda is the exception and must not be read as a bridge.** The same-day companion gives
    Uganda deaths `underreporting_rate` **0.341** and cases 0.083 (anchor 2026-08-16, since no
    Ugandan source is newer) — figures describing the **closed
    cumulative totals** (the one probable death of three never reclassified, 1/3 ≈ 0.333), not
    an EW35 occurrence cohort, which is almost certainly empty.

---

## 8. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 ×
  `late_report_fraction` + 4 × `still_unreported_fraction`); header matches the specification
  exactly.
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row (checked programmatically in the script).
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly** at 3 dp
  (max |residual| 0.0000); `still_unreported` non-increasing in k.
* `horizon` is `0` for and only for `unreported_this_week`, `+1`…`+4` for the other two
  quantities.
* `forecast_date` 2026-09-01, `current_week_ending` 2026-08-30, `anchor_date` **2026-08-30**
  (DRC) / 2026-07-28 (Uganda), horizon week-endings 2026-09-06 / 09-13 / 09-20 / 09-27 on every
  row (checked programmatically).
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
* Script self-check output: `problems: 0`.
