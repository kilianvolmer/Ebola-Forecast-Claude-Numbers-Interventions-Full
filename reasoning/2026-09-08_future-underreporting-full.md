# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-09-08 · **current_week_ending** 2026-09-06 (epi week 36, Mon 31 Aug – Sun 6 Sep 2026)
**anchor_date** DRC **2026-09-05** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-09-08_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-09-08_nowcast_delay_model.py` (numpy seed 20260908)
**Prior runs compared against** `forecasts/future_underreporting/2026-09-01_full.csv`,
`2026-08-25_full.csv`, `2026-08-18_full.csv`, `2026-08-11_full.csv`, `2026-08-04_full.csv`,
`2026-07-28_full.csv` and `reasoning/2026-09-01_future-underreporting-full.md`
(used as a prior, **not** copied)

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly
occurred in epi week 36 (31 Aug – 6 Sep 2026), what share was missing from that week's
report and what share arrives as **late reports** in each of the following four weeks. It
is **not** a four-week count forecast, and it is **distinct from the permanent undercount**
(cases/deaths never captured), estimated separately in `forecasts/underreporting/`. The only
bridge between the two is `still_unreported_fraction` at horizon `+4` — the residual
expected still to be missing after four weeks, of which the permanent undercount is a
subset.

**The structural news of this run is threefold.** (1) The anchor returns to a **6-of-7-day
week** (INSP's newest report carries the reporting day of Sat 5 Sep), so the Sunday is
completed by the series' established convention for the count arithmetic only. (2) **The
report-date case flow turned UP for the first time in four weeks** — +10.3 % on a Mon-to-Sat
comparison, breaking a three-week decline — which reverses the sign of the dynamical bias
that argued last week for shortening the case delay. (3) **INSP itself, for the first time
in this series, questioned the reporting period of a day inside the anchor week**: it
reported a +50.2 % surge in alerts on 31 Aug and stated that this "requires a verification
of the completeness and of the **temporal scope** of the reporting".

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: **2026-09-05**`; INSP SitRep N°114 (data of 5 Sep) records 82 new confirmed cases and 41 confirmed deaths and states the outbreak remains active; **61 of 151 health zones (40.4 %)** across six provinces (Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11) — up from 60 at the end of EW35 after Kayna (North Kivu) was added on 4 Sep |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026; the 42-day countdown completed on 2 Aug** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. Its dashboard has not refreshed for **42 days** (`numerical_data_uganda_metadata.json`: `dashboard_as_of_date 2026-07-28`, `dashboard_updated_relative "Updated 42 days ago"`). The newest Uganda-specific surveillance source in the repository is **WHO External Situation Report 15, data as of 23 Aug 2026** (38 consecutive days without a confirmed case since the last patient's discharge on 16 Jul; all identified contacts completed follow-up; status "controlled"; historical totals 20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death) |
| France | **excluded** | Single **imported** case, no local transmission (ALIMA physician, notified 24 Jun, discharged 4 Jul); `spread_summary.json` `status: ended` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt); `first_case_date: null`, `last_confirmed_case_date: null`, one report-history entry only. The record's `status` field reads `active`, but with no case date and no local transmission it is a medevac-only record and is excluded under the task's inclusion rule |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of
the inclusion rule ("active/ongoing reported transmission") Uganda would be excluded
outright: its 42 days elapsed on 2 Aug, its dashboard has been static for six weeks, and
Africa CDC's executive brief **No. 105 for the data of 31 Aug 2026** states that DRC is the
**only active outbreak setting**, Uganda's outbreak having been declared over on 28 Jul
2026. It is retained because the standing task scope names it and to keep the series
comparable across runs, but **its EW36 true cohort is almost certainly zero** and its
implied late counts are ≈0. Its figures answer a strictly conditional question: *if* a case
or death had truly occurred in Uganda in EW36 (a re-introduction), what share would be
missing from that week's Ugandan reporting and how fast would it fill in? Readers wanting an
active-transmission-only answer should use the DRC rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-09-05**.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-09-05`, cases `6604`, deaths `3175`, recovered `1548`, suspected in
  isolation `851`), plus an **INSP fallback scrape for 2026-09-05** (SitRep **n°114**,
  post `https://insp.cd/sitrep-n114-mvebdb-06-09-2026/`, PDF
  `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_114_05_09_2026.pdf`) covering
  the three suspected-case columns that the GitHub mirror no longer carries.
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` (the 2026-07-21 and 2026-07-28 snapshots identical in all 15
  fields except `total_persons_tested`, 2 482 → 3 525) and `..._metadata.json`
  (`dashboard_as_of_date: 2026-07-28`, `"Updated 42 days ago"`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in
  place**, i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`,
`report_history` running through **2026-09-06** (INSP N°114, data of 5 Sep). **New this
run:** the repository gains **WHO External Situation Report 15 (data as of 23 Aug 2026)** —
the first WHO source since ESR 14 of 16 Aug — plus Africa CDC executive briefs for the data
of 29, 30 and 31 Aug and of 1–4 Sep 2026. The WHO report's cumulative totals for 23 Aug
(**5 584 confirmed cases, 2 680 confirmed deaths**, +563/+302 since ESR 14) **match INSP
SitRep N°101 exactly on the matching date**, so no authority conflict arises and the
authoritative-source rule needs no application this run.

### 2.1 Data-quality repairs applied to the anchor series (documented, not silent)

1. **The six EW36 rows required NO repair.** `DRC,2026-08-31,6186,3007,1409` …
   `DRC,2026-09-05,6604,3175,1548` are all in their correct columns and monotone, and every
   day's cumulative difference equals the day's announced new confirmations and deaths in
   INSP SitReps N°109 – N°114 (§2.2). This is the first anchor week of the series with a
   clean scrape on every day.
2. **Carried over from previous runs** (they affect only the pre-anchor comparison weeks):
   2026-08-27 and 2026-08-29 are column-transposed and carry no case value — 5 863 and
   6 041 come from `spread_summary.json` (INSP N°105, N°107); 2026-08-30 was filled by the
   fallback scraper with the day's 39 deaths in the case column and the 6 100 cumulative
   cases in the recovered column — 6 100 / 2 950 come from INSP N°108; 2026-08-25's death
   value in the CSV (2 755) reconciles with neither neighbour and **2 744** is used (INSP
   N°103, and the `insp_parser_preferred_overrides` entry in the metadata for that exact
   date, which records 5 713 / 2 744; arithmetic settles it: 2 715 + 29 announced = 2 744
   and 2 786 − 42 announced = 2 744, whereas 2 786 − 2 755 = 31 ≠ 42); the
   12/13/14/18/21 Aug transpositions; 2026-08-16 deaths **2 378** (INSP N°094, WHO ESR 14
   agreeing); the 05–08 Aug block repairs.

### 2.2 The anchor week reconciles day by day, and the laboratory series closes it again

`report_history` pairs `date_report 2026-09-06` with `file_name 2026-09-05_INSP_report.pdf`
(INSP publishing on D+1). Every EW36 day's announced confirmations and deaths reconcile with
the cumulative differences of the series, **and** with the day's laboratory positives:

| data date | SitRep | new cases | Δ cum. cases | new deaths (comm. + CTE) | Δ cum. deaths | lab positives / samples (nat.) |
|---|---|---|---|---|---|---|
| 2026-08-31 | N°109 | 86 | **+86** ✓ | 43 + 14 = 57 | **+57** ✓ | 86 / 506 (17.0 %) ✓ |
| 2026-09-01 | N°110 | 64 | **+64** ✓ | 25 + 7 = 32 | **+32** ✓ | 63 itemised + 1 Tshopo = 64 / 484 (13.0 %) ✓ |
| 2026-09-02 | N°111 | 92 | **+92** ✓ | 24 + 9 = 33 | **+33** ✓ | 92 / 408 (22.5 %) ✓ |
| 2026-09-03 | N°112 | 94 | **+94** ✓ | 17 + 6 = 23 | **+23** ✓ | 94 / 514 (18.3 %) ✓ |
| 2026-09-04 | N°113 | 86 | **+86** ✓ | 30 + 9 = 39 | **+39** ✓ | 86 / 575 (15.0 %) ✓ |
| 2026-09-05 | N°114 | 82 | **+82** ✓ | 32 + 9 = 41 | **+41** ✓ | 82 / 404 (20.3 %) ✓ |

The reconciliation is tighter than in any previous week and closes at **three** levels:

* **Provincial:** the SitRep's provincial split of the day's confirmations equals the
  provincial laboratory positives, day by day — 31 Aug Ituri 49 / North Kivu 32 /
  Haut-Uélé 5; 2 Sep 60 / 25 / 5 + Tshopo 2; 3 Sep 60 / 25 / 9; 4 Sep 53 / 31 / 2; 5 Sep
  49 / 31 / 2.
* **Vital status:** the *deceased* fraction of the day's positives equals the day's
  swab-confirmed community deaths exactly — 31 Aug 21 + 21 + 1 = **43** = 43; 3 Sep
  10 + 7 = **17** = 17; 4 Sep 16 + 14 = **30** = 30; 5 Sep 15 + 17 = **32** = 32 (1 and
  2 Sep differ by one, the unitemised Tshopo positive).
* **National:** cumulative 6 100 / 2 950 (30 Aug) → **6 604 / 3 175** (5 Sep).

This is the check that the anchor week contains **no unlabelled injection of previously
confirmed cases** through the laboratory channel: every confirmation counted is a fresh
positive result. Six-day totals: **+504 cases, +225 deaths**; crude CFR 44.6 % on the week,
cumulative confirmed CFR 3 175/6 604 = **48.1 %**.

### 2.3 Completing the Sunday (for the count arithmetic only)

The anchor is Sat 5 Sep, so day 7 (Sun 6 Sep) is unobserved. As in the 2026-08-04, -08-11,
-08-18 and -08-25 runs, it is completed by the **mean Sunday share of a full week** over the
five completed post-dump weeks:

| week ending | Sunday cases / week | Sunday deaths / week |
|---|---|---|
| 2026-08-02 (EW31) | 54/540 = 0.100 | 50/270 = 0.185 |
| 2026-08-09 (EW32) | 87/579 = 0.150 | 51/304 = 0.168 |
| 2026-08-16 (EW33) | 76/640 = 0.119 | 53/367 = 0.144 |
| 2026-08-23 (EW34) | 70/563 = 0.124 | 38/302 = 0.126 |
| 2026-08-30 (EW35) | 59/516 = 0.114 | 39/270 = 0.144 |
| **mean** | **0.1215** | **0.1535** |

so EW36's completed report-date total is **504/(1 − 0.1215) = 574 cases** and
**225/(1 − 0.1535) = 266 deaths**. The convention's realised error on cases over its three
previous uses was **−2.8 %, 0.0 % and +0.4 %**. **This completion affects §5's implied
counts only** — the published fractions do not use it, and the horizon-0 reference remains
the report covering through Sun 6 Sep, as in every previous run.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — the case decline breaks

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch (cases / deaths) | de-batched cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | **272 / 174** (WHO ESR 11) | 567 | 296 |
| 2026-08-02 (EW31) | 7 | **+540** | **+270** | 5 / 31 | 535 | 239 |
| 2026-08-09 (EW32) | 7 | **+579** | **+304** | ≈0 / ≈36 | 579 | 268 |
| 2026-08-16 (EW33) | 7 | **+640** | **+367** | 1 / 3 | 639 | 364 |
| 2026-08-23 (EW34) | 7 | **+563** | **+302** | 2 / 0 | 561 | 302 |
| 2026-08-30 (EW35) | 7 | **+516** | **+270** | 0 / 0 | 516 | 270 |
| **2026-09-06 (EW36)** | **6 of 7** | **+504 obs → 574 est** | **+225 obs → 266 est** | **0 / 0** | **574** | **266** |

* **Like-for-like Mon-to-Sat**, which needs no extrapolation: cases **457 → 504 (+10.3 %)**,
  deaths **231 → 225 (−2.6 %)**.
* On the completed week: cases **516 → 574 (+11.2 %)**, deaths **270 → 266 (−1.6 %)**.

So the three-week case decline (−12.0 %, −8.3 %) **has broken**, while deaths are flat. The
metrics now disagree in sign — which is itself the classic signature WHO warns about (§3.5).

*Retrospective check of last run's calls.* The 2026-09-01 run set `G` (week-on-week growth
of the true occurrence cohort, used only for implied counts) at central **0.91** on
[0.80, 1.02]. The realised de-batched report-date ratios are **1.112** (cases — *above* the
interval, the fourth wrong direction call in five) and **0.984** (deaths — inside). `G` is
therefore re-centred on **1.00** with support **[0.88, 1.12]**, the width kept because the
two metrics disagree in sign and because WHO explicitly declines to call a decline (§3.5).

### 3.2 The batch channel is dry for a seventh week — but the death series is now much lumpier

**EW36's labelled retrospective movement is again literally zero on both metrics.** SitReps
N°109 – N°114 record no retrospective case, no retrospective death, no provincial
harmonisation and no reclassification. This is the **seventh consecutive dry week** and the
**second consecutive week** with an empty labelled batch on *both* metrics.

Batch shares of a week's reports:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = 0.009 | 31/270 = 0.115 |
| EW32 alone | ≈0/579 = 0.000 | ≈36/304 = 0.118 |
| EW33 alone | 1/640 = 0.002 | 3/367 = 0.008 |
| EW34 alone | 2/563 = 0.004 | 0/302 = 0.000 |
| EW35 alone | 0/516 = 0.000 | 0/270 = 0.000 |
| **EW36 alone** | **0/504 = 0.000** | **0/225 = 0.000** |
| EW31–36 pooled *(post-dump)* | 8/3 342 = **0.0024** | 70/1 738 = **0.040** |

**Nowcast-It running-median check** (ref 1: replace the last data point by the running median
of the previous three; the excess is an *upper bound* on the implied batch):

| week | daily case excesses | Σ | share | daily death excesses | Σ | share |
|---|---|---|---|---|---|---|
| EW35 (24–30 Aug, 7 d) | 2, 0, 11, 0, 13, 15, 0 | 41 | 0.079 | 0, 0, 7, 3, 0, 11, 1 | 22 | 0.081 |
| **EW36 (31 Aug – 5 Sep, 6 d)** | 4, 0, **28**, 8, 0, 0 | **40** | **0.079** | **18**, 0, 0, 0, 7, 8 | **33** | **0.147** |

**The case bound held exactly; the death bound nearly doubled.** And the single largest
component of the death bound is **31 August** (+18 over the running median: 57 confirmed
deaths, 43 of them community deaths confirmed by swab) — which is *the very day* on which:

* **INSP reported a +50.2 % surge in alerts received, 1 628 → 2 445, with validated
  suspected cases rising 258 → 454, and stated that "this evolution requires a verification
  of the completeness and of the *temporal scope* of the reporting"** (record
  `surveillance_data_quality / national / 2026-08-31` in `context_summary.json`);
* **Africa CDC repeated the caution, describing the 50.2 % spike as requiring urgent
  data-quality verification of reporting completeness and reporting-period scope.**

That is the first time in this series that the national institute has itself questioned the
*reporting period* of a day inside the anchor week. It is direct in-repo evidence for an
unlabelled retrospective component, and it falls on the death metric. The alert flow then
swung violently for the rest of the week — **1 705 (−30.3 %), 2 610 (+53.1 %), 1 792
(−31.3 %), 2 144 (+19.6 %), 1 628 (−24.1 %)** — with INSP's own highlights recording the
±30–53 % daily swings.

**The harmonisation channel is now 45 days overdue.** The last full provincial harmonisation
was 22 Jul (cases 2 536 → 2 905, deaths 1 033 → 1 269) against an observed cadence of 17–19
days (16 Jun → ~5 Jul → 22 Jul). Two live signals that *something* still awaits
reconciliation:

* Ituri's treatment-centre deaths carried as "**to be allocated**" by health zone grew
  **329 (30 Aug) → 339 (31 Aug) → 345 (1 Sep) → 354 (3 Sep) → 361 (4 Sep) → 366 (5 Sep)**.
  These deaths *are* inside the national totals — a geographic-attribution backlog,
  **excluded** from `q` — but the block has grown by +37 in six days and +133 since 22 Aug.
* **Africa CDC called in its briefs on the data of 29, 30 and 31 Aug 2026 for unventilated
  or pending data to be reconciled quickly.**

Net: `q_cases` **cut modestly** to `U(0.04, 0.17)` (central 0.105) on a seventh dry week —
the cut is small because the running-median bound held at 0.079 and the channel is 45 days
silent; `q_deaths` **raised** to `U(0.09, 0.25)` (central 0.17) on the doubled bound and
INSP's own temporal-scope flag. The harmonisation-delay support is **widened at the top
again, U(6, 38) → U(6, 42)**; the 42-day cap is ref 13's maximum-delay benchmark from a
strong European system, not a free parameter.

### 3.3 Onset-vs-report gap: last week's acceleration signal half reverses

Last week's shortening of `m_cases` rested on four indicators moving together. **Two of the
four have now turned.**

**Turned against (drags):**

* **National laboratory throughput is flat to down**: 506 / 484 / 408 / 514 / 575 / 404
  samples per day on 31 Aug – 5 Sep — **2 891 over six days, ≈482/day** — against EW35's
  ≈2 936 over six days (≈489/day).
* **Pooled national positivity ROSE from 15.1 % to 17.4 %** (504/2 891), by day
  17.0 / 13.0 / 22.5 / 18.3 / 15.0 / **20.3 %**. Ituri ran 19.2 / 11.2 / 22.5 / 20.9 / 15.5
  / 16.8 %; **North Kivu rose sharply to 14.2 / 18.1 / 22.7 / 14.2 / 16.4 / 32.3 %** against
  4.0–11.9 % a week earlier. *Rising positivity on flat throughput is the reverse of last
  week's signature*: the testing denominator has stopped catching up with incidence.
* **Point-of-entry reporting completeness fell**: 76.3 / 79.1 / 82.8 / 86.3 / 78.9 / 84.6 %
  (mean **81.3 %**) against EW35's mean 83.4 %, below the 85 % threshold on five of six days.
* **Only ONE of Ituri's 11 strategic points of entry and control (9.09 %) functioned without
  interruption on every day of the week**; nationally only **31.8 %** of strategic points
  were functional on 5 Sep. The **pay strike widened** from three Ituri points of control on
  31 Aug (Nzebi, Frigo, Galay) to **eight on 2 Sep** (adding Pont Ituri, Makoko 2, Mabakese,
  Bey, Foner Mambasa), with Avakubi non-functional for security reasons throughout.
* **Province non-reporting persisted and in places worsened**: South Kivu transmitted **no
  alert data at all on 1, 3 and 5 Sep** and **no report whatever on 3 Sep**; Bas-Uélé
  published **no point-of-entry completeness indicator on 2, 3 and 5 Sep** and transmitted
  **no point-of-entry report at all on 4 Sep**, and on 5 Sep **none of its suspected cases
  was investigated within 24 hours (0 %)**; Haut-Uélé lost **five points of entry (Doko,
  Dusu, Apodo, Aungba, Gossamu) to a lack of connection** on 5 Sep and appears in none of
  the IPC, risk-communication or logistics sections on 1–4 Sep; North Kivu's IPC reporting
  covered **7 of 15 health zones (46 %)** on 5 Sep; Tshopo's contact follow-up collapsed
  from 100 % (1 Sep) to 59.8 % (2 Sep).
* **Cases are being notified without usable identifying data**: INSP reports for 4 Sep that
  **no ring could be opened around Tshopo's 20th, 21st and 22nd confirmed cases** — community
  resistance for the first and **the absence of an address for the other two** — corroborated
  by Africa CDC on 3 and 4 Sep. Ituri's ring opening collapsed to **12 of 41 expected
  (29.0 %)**, described by INSP as "very incomplete".

**Still favourable (accelerants):**

* **Investigation of validated suspected cases was 100 % on every single day** — 454/454
  (31 Aug), 348/348 (1 Sep), 433/433 (2), 345/345 (3), 399/399 (4), 286/286 (5) — a second
  consecutive perfect week.
* **National contact follow-up improved**: 88.0 / 89.0 / 86.5 / 88.5 / 86.0 / 85.7 % (mean
  **87.3 %**), **above the 85 % threshold on 6 of 6 days** against 3 of 7 in EW35 (mean
  84.0 %), on a contacts-to-follow denominator that grew from 18 784 to 25 500.
* **Alert volume remained high** (mean 2 054/day against EW35's ≈1 985) with verification
  84.1 / 95.7 / 99.0 / 84.4 / 91.2 / 84.1 %.
* WHO reports (data of 23 Aug) that the network now runs **22 active laboratories with 42
  RadiOne point-of-care PCR and nine RT-PCR platforms, capacity exceeding 3 036 samples per
  day**, against a demand of ≈400–500 specimens a day — so throughput is constrained by
  sample *collection*, not by laboratory capacity.

Net for the **case** cohort: the epicentre pipeline is **no faster than in EW35 and arguably
slower**, while the periphery deteriorated further. `m_cases` is therefore **lengthened back
modestly**, 4.4–7.7 → **4.6–7.9** days (central 6.05 → 6.25, +3.3 %) — a partial reversal of
last week's shortening — and `s_cases` widened to 0.68–1.05.

### 3.4 Deaths: the cohort is now overwhelmingly post-mortem-ascertained

* **The community share of confirmed deaths jumped from 63.3 % to 76.0 %** — 43/57 (31 Aug),
  25/32 (1 Sep), 24/33 (2), 17/23 (3), 30/39 (4), 32/41 (5), pooled **171/225** — against
  WHO's six-week benchmark of ≈56.6 % for the week to 23 Aug.
* **The mechanism is a halving of intra-CTE deaths, not a rise in community deaths.**
  Community deaths were **171 in EW35 and 171 in EW36** (identical), while intra-treatment-
  centre deaths fell from **99 over EW35's seven days to 54 over EW36's six** (Mon-to-Sat:
  79 → 54, **−31.6 %**). So the death metric now depends on the *slowest* ascertainment
  channel for three quarters of its volume.
* **Ituri's swab coverage of death alerts deteriorated sharply**: 61/93 = 65.6 % (31 Aug),
  **65/126 = 51.6 %** (1 Sep), 56/91 = 61.5 % (2), 48/83 = 57.8 % (3), 52/80 = 65.0 % (4),
  56/104 = 53.8 % (5) — pooled **338/577 = 58.6 %** against ≈71 % in EW35.
* **108 bodies could not be swabbed in Ituri for community resistance in six days** — 9, 42,
  11, 9, 7, 30 — against ≈9 a day in EW35, with named resistance at Bambu, Mandima, Fataki,
  Rwampara, Nyankunde, Bunia, Tchomia, Lita, Mangala, Kilo and Nia-Nia. A response team was
  assaulted at Mataba (Kalunguta) on 3 Sep in the same health area where resistance blocked
  a swab.
* **An explicit day-scale queue is now visible in the death channel**: Ituri carried over
  **10 death-alert files to 3 Sep, 6 to 4 Sep and 7 to 5 Sep**; North Kivu carried over
  **21 to 4 Sep and 16 to 5 Sep**.
* **Bimodality between provinces sharpened**: North Kivu swabbed **45/46 (97.8 %), 44/44
  (100 %) and 43/43 (100 %)** of its bodies on 3–5 Sep while Ituri managed 51.6–65.6 %.

For the three quarters of the cohort detected post-mortem, onset → ascertainment ≈ onset →
death (WHO's **median 8 days**) **plus** a post-mortem swab that fails four times in ten,
laboratory confirmation and national consolidation. `m_deaths` is therefore **nudged slower
again**, 6.7–11.2 → **6.9–11.6** days (central 8.95 → 9.25), and `s_deaths` widened to
0.82–1.16.

### 3.5 Both institutions still flag the recent data as incomplete — and WHO now quantifies why

INSP's standing footnotes are unchanged: figures are "liable to change after harmonisation of
data across the levels of the health pyramid", the data are "updated following the continuous
DHIS2 cleaning, reclassification and harmonisation process", suspected community deaths are
"under in-depth investigation for possible reclassification", and the fluctuations of the
epidemic curve "must be interpreted with caution because of **notification delays and the
progressive consolidation of the data**", with the most recent period of the symptom-onset
curve explicitly flagged as potentially incomplete.

**New and directly on point, WHO ESR 15 (data of 23 Aug 2026)** cautions that the 3.1 %
decline in confirmed cases over the most recent 21 days "should be interpreted cautiously,
given the small magnitude of the decline and **the potential influence of reporting delays
and retrospective data reconciliation**", and that it "**does not yet provide clear evidence
of declining transmission**". It adds the decisive observation for this run's
cases-versus-deaths split: "where fatal infections are more consistently ascertained than
non-fatal ones, a reduction in reported cases without a corresponding reduction in deaths —
as in Bunia, where **deaths rose 29.8 % while reported cases fell 6.6 %** — may reflect
differences in case ascertainment, reporting delays or the lag between case detection and
death rather than a true decline in transmission." WHO also names "**improved turnaround-time
data capture**, specimen management and partner reporting" among its priorities for the
laboratory network — i.e. the delay itself is not currently measured.

**The last measured onset-date completeness remains 3 066 of 3 874 = 79.1 % (data of
3 Aug)** — now five weeks old; no more recent figure exists in the repository. The nearest
newer proxy is WHO's age-and-sex completeness, **4 807 of 5 584 = 86.1 %** at 23 Aug against
3 415 of 3 874 = 88.2 % at 3 Aug, i.e. roughly stable.

### 3.6 Uganda: what changed since the 2026-09-01 run

* **The dashboard is now 42 days stale** (`"Updated 42 days ago"`, 35 last week). The Ugandan
  anchor is **40 days before** the current week-ending, against 33 last week.
* **A newer Uganda-specific source DID enter the repository**: WHO ESR 15 (data as of
  23 Aug) records 38 consecutive days without a confirmed case since the last patient's
  discharge on 16 Jul, all identified contacts having completed follow-up with no further
  cases, and the outbreak status "controlled"; the rapid risk assessment of 20 Aug keeps the
  risk of further spread **high** for DRC's land neighbours, Uganda among them. Africa CDC
  No. 105 (data of 31 Aug) reiterates that DRC is the only active outbreak setting.
* **Reintroduction pressure remains high**: DRC's outbreak now spans **61 of 151 health
  zones** in six provinces, and **258 604 – 276 254 travellers a day** passed DRC's monitored
  crossings during EW36.

Net: `pub` widened from U(0, 21) to **U(0, 24) days** on the staler dashboard, but Uganda's
`m` is **held** (cases 6.5–17.0, deaths 8.5–19.0) rather than widened again, because for the
first time in three runs the evidence that Ugandan detection capability is being *maintained*
is less than three weeks old.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference
(symptom-onset) week and columns = reporting delay, and the delay PMF is applied to the
right-truncated most recent row (§6, refs 1–3, 7, 13, 14). Because DRC and Uganda publish
**report-date cumulative counts** and no public reporting triangle, the delay PMF is
specified **parametrically** from §3 plus published EVD and nowcasting benchmarks (§6) and
propagated by Monte Carlo over parameter uncertainty (200 000 draws in 400 parameter
replicates; `numpy` seed 20260908).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW36):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 24) -> dashboard publication cadence (static for 42 days)
```

Present in EW36's report iff `j + D ≤ 6` (the report covering through Sun 6 Sep); present by
the end of horizon week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published
`still_unreported` medians are re-derived from the *3-dp-rounded* medians of `u0` and `l_k`
so that they hold exactly at the published precision too. **Note on the 6-of-7-day anchor:**
the horizon-0 reference is the report *covering through Sunday 6 Sep* (published 7 Sep), not
the anchor report of 5 Sep. This is the convention of five of the six previous runs and is
kept for comparability; the alternative (anchoring horizon 0 on the Saturday report,
`j + D ≤ 5`) would raise `unreported_this_week` for DRC cases by roughly +0.02.

### Priors

| | m (days) | s | q | harm. delay (days) | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(4.6, 7.9) | U(0.68, 1.05) | U(0.04, 0.17) | U(6, 42) | U(0.14, 0.38) | — |
| DRC deaths | U(6.9, 11.6) | U(0.82, 1.16) | U(0.09, 0.25) | U(6, 42) | U(0.11, 0.32) | — |
| Uganda cases | U(6.5, 17.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 24) |
| Uganda deaths | U(8.5, 19.0) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 24) |

**Changes from the 2026-09-01 run, and why**

| parameter | 2026-09-01 | 2026-09-08 | reason |
|---|---|---|---|
| DRC cases `m` | 4.4–7.7 | **4.6–7.9** | partial reversal of last week's shortening: throughput flat-to-down (≈482 vs ≈489 samples/day), pooled positivity **up 15.1 % → 17.4 %** (North Kivu 4.0–11.9 % → 14.2–32.3 %), PoE completeness 83.4 % → 81.3 %, eight Ituri points of control on strike, Tshopo cases notified without an address. And the report-date case flow **turned up +10.3 %**, so ref 8's dynamical bias now runs the other way (in an *increasing* phase short delays are over-represented, biasing a data-driven estimate **downward**). Offsetting: 100 % suspect investigation on 6/6 days and contact follow-up 84.0 % → 87.3 % |
| DRC deaths `m` | 6.7–11.2 | **6.9–11.6** | community share of confirmed deaths 63.3 % → **76.0 %** because intra-CTE deaths halved (79 → 54 Mon-to-Sat); Ituri swab coverage of death alerts ≈71 % → **58.6 %**; **108 bodies unswabbed for community resistance in six days**; death-alert files explicitly carried over day to day (Ituri 10/6/7, North Kivu 21/16) |
| DRC `s` (both) | 0.68–1.03 / 0.80–1.12 | **0.68–1.05 / 0.82–1.16** | province-level bimodality sharpened again: North Kivu swabbing 97.8–100 % of bodies against Ituri's 51.6–65.6 %; South Kivu silent on 1, 3, 5 Sep and absent entirely on 3 Sep; Bas-Uélé at 0 % 24-hour investigation on 5 Sep with no PoE report on 4 Sep; Haut-Uélé losing five crossings to connectivity; North Kivu IPC covering 7 of 15 zones |
| DRC `q` cases | 0.05–0.18 | **0.04–0.17** | seventh consecutive dry week, second literally empty; pooled EW31–36 labelled share 0.0024. Cut kept small because the running-median bound **held** at 0.079 and the channel is 45 days silent |
| DRC `q` deaths | 0.08–0.23 | **0.09–0.25** | running-median bound **0.081 → 0.147**, its largest component the 31 Aug death spike on the day INSP itself said the reporting's **temporal scope** needed verification (+50.2 % alerts, 1 628 → 2 445) and Africa CDC called for urgent verification of "reporting-period scope" |
| harm. delay | U(6, 38) | **U(6, 42)** | **45 days** now since the 22 Jul dump against a 17–19-day cadence; Ituri's "to be allocated" deaths 329 → 366 in six days; Africa CDC calls of 29–31 Aug to reconcile "unventilated or pending" data. The 42-day cap is ref 13's D = 42 benchmark |
| DRC cases `p_perm` | 0.13–0.37 | **0.14–0.38** | rising positivity at flat throughput; Ituri ring opening 29.0 % ("very incomplete"); Tshopo confirming cases with no address; nine of eleven Ituri crossings down |
| DRC deaths `p_perm` | 0.10–0.30 | **0.11–0.32** | Ituri swab coverage 58.6 % and 108 refusals in six days, partly offset by North Kivu's 97.8–100 % |
| Uganda `pub` | U(0, 21) | **U(0, 24)** | dashboard static for **42 days**; anchor 40 days behind the week-ending |
| Uganda `m` | 6.5–17.0 / 8.5–19.0 | **unchanged** | the *newest* Uganda-specific source is now WHO ESR 15 (data of 23 Aug), fresher than last run's 8 Aug Africa CDC brief, and it documents maintained detection (38 days case-free, all contacts discharged) |
| growth `G` (implied counts only) | 0.80–1.02, central 0.91 | **0.88–1.12, central 1.00** | realised de-batched ratios **1.112** (cases, above the interval) and 0.984 (deaths, inside); the metrics now disagree in sign and WHO declines to call a decline |
| implied-count `R_W` | observed EW35 (516/270) | **EW36, 6 days observed (504/225) + Sunday completion → 574/266** | 6-of-7-day anchor; completion by the mean EW31–35 Sunday share (§2.3) |

**Anchoring of `m`.** With m = 6.25 and s = 0.865 the DRC case delay has mean
6.25·e^{0.374} = **9.1 days**; with m = 9.25 and s = 0.99 the death delay has mean
9.25·e^{0.490} = **15.1 days**. These straddle the North Kivu 2018–19 benchmark **mean
11.6 days (95 % CI 11.3–11.9)** (ref 4), cases faster (22 active laboratories, ≈482 samples
analysed nationally per day) and deaths slower (post-mortem-dominated ascertainment on WHO's
8-day onset→death median, with a swab that fails four times in ten). The *shape* — a long,
shrinking tail — follows ref 5 (mean delay fell **81.1 %, from 17.4 to 3.3 weeks**, over the
first five months of the 2018–19 epidemic); this outbreak is ~17 weeks old. Ref 3 is the
scale check from a **well-functioning** system: German COVID-19 hospitalisation nowcasting
had same-day completeness of only **50–60 %**, "around **85 % were reached after 14 days**",
and "even after 70 days, there were **upward corrections of more than 3 %**" — measured from
*hospitalisation*, not symptom onset, so an onset-week completeness of ~14 % for eastern DRC
is of a plausible order. Ref 11 is the corresponding check for **deaths**: only **17.8 % of
COVID-19 deaths were reported without delay or the day after, while 40.5 % were reported
more than 30 days late**. Ref 12 bounds the plausible month-scale drift in `m` at roughly
±3 days (median delay 5 days in week 10 → 8 days in week 14) and documents the weekday
effect. Ref 13 supplies the **maximum-delay** benchmark (Dutch measles 2013–14: average
delay 12 days, **99 % of cases reported within 6 weeks (42 days)**, D = 42) — the direct
warrant both for the harmonisation cap and for a non-trivial `still_unreported_+4`.
**New this run, ref 14** (Höhle & an der Heiden 2014) supplies three things: the canonical
framing of the target as "**occurred-but-not-yet-reported events**"; the treatment of
**right-truncation of the reporting delay distribution** under a time-homogeneity
assumption (via a generalized Dirichlet prior) — the assumption this run's *separate discrete
harmonisation channel* is designed to avoid imposing; and the finding that **intervention
measures altered the delay distribution**, which is the published warrant for treating `m`
as time-varying and re-estimating it every week rather than fixing it. *Not used:* the NEJM
6.0-day median alert→confirmed-report figure (ref 6) remains paywalled and unverifiable.

**`p_perm` is not the object of this estimate.** It enters only so that
`still_unreported_+4` is a proper bridge, and is given a wide prior on independent in-repo
evidence that permanent loss for a *current-week* cohort is material: pooled positivity
rising to 17.4 % with North Kivu at 32.3 % on 5 Sep; three quarters of confirmed deaths
detected only post-mortem with Ituri swab coverage at 58.6 % and 108 bodies lost to
resistance in six days; Tshopo confirming cases for which no ring can be opened because no
address exists; Ituri opening 12 of 41 expected rings; Africa CDC's standing estimate that
actual contact tracing runs at **17.7–26.5 %** of the expected level (≈8 contacts listed per
case against a target of 40–60), repeated for the data of 31 Aug; and the precedent of the
Mongbwalu retrospective review, which surfaced 45 community deaths never notified.

### Sensitivity (medians; same seed, one parameter block at a time)

| variant | DRC cases `u0` | DRC cases `s4` | DRC deaths `u0` | DRC deaths `s4` |
|---|---|---|---|---|
| **chosen** | **0.857** | **0.311** | **0.904** | **0.339** |
| harm. delay U(6, 38) *(last run)* | 0.857 | 0.304 | 0.904 | 0.329 |
| harm. delay U(6, 49) | 0.857 | 0.320 | 0.904 | 0.353 |
| harm. delay U(14, 49) | 0.857 | 0.328 | 0.904 | 0.366 |
| `q` at last run's values | 0.860 | 0.316 | 0.902 | 0.336 |
| `q` at the running-median bounds (c 0.02–0.14, d 0.06–0.24) | 0.853 | 0.307 | 0.902 | 0.337 |
| `q_deaths` **not** raised (0.08–0.23) | 0.857 | 0.311 | 0.902 | 0.336 |
| `m` held at last run's values | 0.852 | 0.311 | 0.900 | 0.337 |
| `m` slower (5.4–9.0 / 7.7–12.4) | 0.884 | 0.324 | 0.915 | 0.349 |
| `m` faster (4.0–7.1 / 6.1–10.8) | 0.837 | 0.306 | 0.893 | 0.330 |
| `s` at last run's values | 0.859 | 0.312 | 0.908 | 0.335 |
| `p_perm` at last run's values | 0.856 | 0.302 | 0.902 | 0.324 |

`unreported_this_week` is driven almost entirely by `m` (0.837–0.884 for cases across the
plausible range) and is **completely insensitive** to the harmonisation-delay support; the
**residual at +4** is the reverse, moving ±0.01–0.03 with that support and ±0.01 with
`p_perm`. That is the honest split: how *much* is missing now is a routine-pipeline
question, how *fast* the tail closes is a harmonisation-timing question. Note that **this
run's whole `m` lengthening moves the case headline by only 0.005** (0.852 held → 0.857
chosen) and **the whole `q_deaths` raise moves the death headline by 0.002** and its residual
by 0.003 — well inside the 90 % intervals. The intervals, not the points, carry the
information.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.857** (0.797–0.913) | 0.326 | 0.130 | 0.057 | 0.033 | **0.311** (0.201–0.416) |
| DRC | deaths | **0.904** (0.860–0.941) | 0.261 | 0.152 | 0.091 | 0.061 | **0.339** (0.237–0.424) |
| Uganda | cases | **0.996** (0.988–0.998) | 0.060 | 0.136 | 0.187 | 0.184 | **0.429** (0.257–0.566) |
| Uganda | deaths | **0.997** (0.989–0.998) | 0.051 | 0.127 | 0.179 | 0.186 | **0.454** (0.302–0.571) |

Horizon week-endings: +1 = 2026-09-13, +2 = 2026-09-20, +3 = 2026-09-27, +4 = 2026-10-04.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | **38.0 %** | 53.2 % | 63.7 % | 0.311 |
| DRC deaths | 28.9 % | 45.7 % | 62.5 % | 0.339 |
| Uganda cases | 6.0 % | 19.7 % | 56.9 % | 0.429 |
| Uganda deaths | 5.1 % | 17.9 % | 54.5 % | 0.454 |

* **DRC cases** remain the least incomplete metric of the run (0.857, essentially unchanged
  from 0.855) and still recover fastest in the first week (38.0 %, marginally slower than
  38.6 %). The small deterioration is driven by the reversal of last week's two laboratory
  indicators — positivity up 15.1 % → 17.4 % on flat throughput — partly offset by a second
  perfect week of suspect investigation and a genuinely better contact-follow-up rate. The
  residual rises 0.295 → **0.311** because the harmonisation channel is now 45 days silent
  and because the periphery (nine of eleven Ituri crossings down, Bas-Uélé at 0 % 24-hour
  investigation, Tshopo confirming cases with no address) got worse, not better.
* **DRC deaths** drag more than cases at every horizon and their residual rises 0.305 →
  **0.339**, extending the reversal of ordering that began last run. This is not a
  parameter choice: **three quarters of this week's confirmed deaths (76.0 %, up from
  63.3 %) needed a post-mortem swab**, because intra-CTE deaths halved; **Ituri swabbed only
  58.6 % of its death alerts and lost 108 bodies to community resistance in six days**;
  and death-alert files are now visibly queueing from one day to the next. The `q_deaths`
  raise contributes only 0.003 of the residual move — the rest is `m`, `s` and `p_perm`.
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2`,
  `late_+3` and `late_+4` far exceed `late_+1`: a re-introduction with onset mid-EW36 would
  be confirmed around day 10–19 and then wait for a dashboard that has not refreshed in
  42 days, landing in week +3 or +4 more often than in any earlier week. Its `late_+1` fell
  again, 0.065 → 0.060, and its residual rose 0.398 → 0.429 (cases) and 0.417 → 0.454
  (deaths).

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset
weeks. Under exponential growth `G` of the true occurrence cohort,
`R_W = I_W · Σ_k w_k/G^k` with `w_0 = 1−u0`, `w_k = l_k` and a `>+4`-week tail
`(1−p_perm) − Σ_{k≤4} w_k` placed at an effective lag of 5.5 weeks. `R_W` is EW36's
report-date total — **504 cases / 225 deaths observed over six days, completed to 574 / 266**
by the mean EW31–35 Sunday share (§2.3).

| G | true EW36 cases | in EW36's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.88 | 622 | 89 | 339 | 193 |
| **1.00** | **775** | **111** | **423** | **241** |
| 1.12 | 916 | 131 | 500 | 285 |

| G | true EW36 deaths | in EW36's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.88 | 247 | 24 | 140 | 84 |
| **1.00** | **339** | **33** | **191** | **115** |
| 1.12 | 429 | 41 | 242 | 145 |

So roughly **340–500 EW36 cases and 140–240 EW36 deaths are expected to arrive as late
reports during 7 Sep – 4 Oct 2026** — overwhelmingly as ordinary daily confirmations
belonging to earlier onset (including post-mortem confirmations of community deaths, running
at 72–78 % of each day's deaths), plus, on the observed 17–19-day cadence now 45 days
overdue, a possible provincial-database harmonisation of the 22 July type inside +1…+3.
These are **20–30 % above last run's 260–400 cases and 115–210 deaths**, almost entirely
because the report-date flow turned up and `R_W` rose from 516 to 574 and because `G` was
re-centred from 0.91 to 1.00, not because the delay itself lengthened much. Uganda: implied
late counts ≈ 0, the cohort being almost certainly empty. The implied EW36 deaths/cases ratio
of 339/775 = **44 %** tracks the reported series (EW36 266/574 = 46 %; cumulative confirmed
CFR 3 175/6 604 = **48.1 %**); the excess over any plausible true CFR is the signature of
post-mortem-dominated ascertainment, i.e. of the *permanent case* undercount, not of
backfill.

### Retrospective check of the 2026-09-01 forecast against what has since been observed

* **The EW35 volume figure needed no check** — it was 7 of 7 days observed. The Sunday
  completion convention returns this week and its three-run error record on cases is
  −2.8 %, 0.0 %, +0.4 %.
* **The direction call was WRONG again, and in the opposite direction to the previous
  failures.** `G` was set at central 0.91 on [0.80, 1.02]; the realised de-batched case
  ratio is **1.112**, *above* the interval. After one correct call the series is back to
  four wrong calls in five. `G` is therefore re-centred on 1.00 and its support **widened**
  rather than narrowed, and the deaths/cases divergence in sign is carried explicitly.
* **The `q_cases` hold was vindicated in one sense and not in another.** The labelled batch
  was zero for a seventh week (arguing for a cut) but the running-median bound held at
  0.079 (arguing against). The response is a small cut, 0.115 → 0.105 central.
* **The `q_deaths` cut was wrong.** It was trimmed to 0.155 central last run on two dry
  death weeks; the running-median bound then nearly doubled and INSP itself flagged the
  temporal scope of 31 Aug's reporting. It is raised to 0.17.
* **The `m_cases` shortening was premature.** Two of its four supporting indicators reversed
  within the week. This run partially reverses it (+3.3 %) and the honest lesson —
  consistent with ref 14's finding that the delay distribution moves with the response — is
  that weekly `m` moves of this size are inside the noise: they are worth 0.005 on the
  headline, and the run's information is in the interval.
* **The `m_deaths` slowing call was right and is extended.** Last run nudged it slower on a
  six-point rise in the community-death share; the share then rose a further **12.7 points**
  to 76.0 % and Ituri's swab coverage fell another 12 points.
* **The `+1` late fraction is still NOT directly checkable.** In report-date data a late
  report of an EW35 onset is indistinguishable from an on-time report of an EW36 onset,
  except when it comes through the batch channel and is labelled as such. This is a
  structural limitation of the published data, not an oversight, and it is why the delay PMF
  remains parametric.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.855 → **0.857** with the
  residual 0.295 → **0.311**; DRC deaths 0.904 → **0.904** with the residual 0.305 →
  **0.339**; Uganda 0.996 → **0.996** (cases) and 0.996 → **0.997** (deaths), both with later
  backfill and larger residuals because the dashboard is now 42 days stale.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed/re-verified **2026-09-08** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>. **Re-verified
   directly this run.** Reverse-time-hazard nowcasting; empirical delay PMF
   `ĝ_x = n_{+x}/N_{+x}`, "the empirical conditional probability (Pr̂(X = x | X ≤ x))";
   truncation adjustment as the telescoping product
   `∏_{u=C−t+1}^{C}[1−ĝ_u] = Pr̂(X ≤ C−t | X ≤ C)`. Surges handled "by … **replacing the last
   data point … as the running median of the previous three data points**" — the rule applied
   in §3.2. Moving-window results on the DRC Ebola snapshots: m = 7 best on 3 Mar 2019
   (**MAE 1.66, MSE 15.13, 95 % PI coverage 95.34 %**), m = 8 best on 10 Mar (MAE 1.85,
   MSE 29.9, 95.45 %), m = 3 lowest MSE on 10 Mar (12.6). Performance evaluated "against the
   **true incidence reported eight weeks later** (n = 8) for the same dates of onset". Also,
   directly relevant to this run's daily-vs-weekly choice: "**weekly time intervals are mostly
   used as a compromise between maximizing temporal resolution and reducing reporting
   irregularities in batch-reported daily counts and inaccuracies in retrospectively
   ascertained dates of onset**".
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   and preprint medRxiv 2025.08.14.25333653. **Re-verified directly this run.** An
   empirically-driven **chain ladder** method that "uses historical reporting patterns to
   estimate not-yet-reported cases"; reporting triangle in which "rows are 'reference times',
   e.g. symptom onset date or date of hospital admissions and columns are reporting delays";
   "the cases from the most recent time will be incomplete because cases reported with longer
   delays have yet to be observed, i.e. these events are '**right-truncated**'"; and the
   authors' guidance that exploratory analysis "revealed differences by age group and weekday
   effects — tuning our baselinenowcast specification to account for this improved performance
   over the default, and **we recommend tuning it for your context**".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", PLOS Comput Biol 19(8):e1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394> ·
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC10446237/>. "**Same-day values covered 50–60 %
   of the ultimately reported hospitalizations**"; "**around 85 % were reached after 14
   days**"; "even after 70 days, there were **upward corrections of more than 3 %**";
   state-level spread "In Bremen (HB) it exceeded 75 %, whereas it was below 50 % in Saxony
   (SN) and Hamburg (HH)". Also: models that "based uncertainty intervals directly on the
   errors of past real-time nowcasts" were better calibrated, most model-based intervals
   being overconfident — the justification for the wide parameter priors.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Re-confirmed via
   indexed search this run** (publisher page 403s to automated fetch): **mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; the delay estimation
   "takes into account the inherent right-truncation of the data-generating process … employs
   survival analysis techniques and uses point estimation based on reverse-time hazards";
   nowcasts failed "when the reported incidence abruptly changed over time".
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI
   2.7–4.2) in September 2018** — basis for a long but shrinking tail.
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "the median time from an alert of onset of
   illness to official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could
   again **not** be verified directly (paywalled), so it is again **not** used to anchor `m`.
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
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (arXiv 2405.08841). "Right truncation
   is common in data where case ascertainment depends on the secondary event… Not accounting
   for right truncation can lead to underestimating the mean delay." And, **decisive in the
   opposite direction this week**: "**During the increasing phase of an epidemic, patients
   with short delays are overrepresented in the recent data… Conversely, when the epidemic is
   decreasing, patients with long delays are overrepresented in the recent data, leading to
   the overestimation of delay intervals.**" EW36's case flow *rose* 10.3 %, so a data-driven
   estimate would now be biased **downward** — the direct warrant for lengthening `m_cases`
   back rather than shortening it again. The authors further advise "**do not adjust for right
   truncation and dynamical bias at the same time**", which is why the within-week uniform
   occurrence day and the growth-corrected count arithmetic in §5 are kept separate.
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
    why EW36's second consecutive week of 100 % investigation of validated suspects is read as
    the system working, and the non-reporting provinces as genuine degradation.
11. **Carvalho C.A. et al., "Delay in death reporting affects timely monitoring and modeling of
    the COVID-19 pandemic", *Cadernos de Saúde Pública* 37(7), 2021,
    doi:10.1590/0102-311x00292320** — <https://pubmed.ncbi.nlm.nih.gov/34406216/> ·
    <https://www.scielo.br/j/csp/a/hLW4yM3qKGBDk8kp9ZdxNCf/>. "Only **17.8 % of deaths were
    reported without delay or the day after, while 40.5 % were reported more than 30 days
    late**". Quantitative support for the **death** channel being both later and heavier-tailed
    than the case channel — the basis for `s_deaths ∈ U(0.82, 1.16)` and for the substantial
    `>+4`-week death tail that this run enlarges again.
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
    roughly ±3 days (the width of the `m` prior), and it is the warrant for the Sunday
    completion convention of §2.3.
13. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
    Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
    *Epidemiology* 30(5):737–745 (2019), doi:10.1097/EDE.0000000000001050** —
    <https://pmc.ncbi.nlm.nih.gov/articles/PMC6684223/> · <https://pubmed.ncbi.nlm.nih.gov/31205290/>.
    Bivariate P-spline smoothing of reported cases by time of symptom onset and delay. Three
    load-bearing statements: (a) in the 2013–14 Dutch measles outbreak the "**average reporting
    delay was 12 days and … 99 % of all cases were being reported within 6 weeks (42 days)**",
    with the maximum delay set at **D = 42 days** — so even in a strong European system a
    four-week horizon does not close the tail, which is the warrant both for a non-trivial
    `still_unreported_+4` and for this run's `b_h = 42`; (b) "**modeling sudden changes in the
    reporting process can be challenging. Currently, any sudden changes in the reporting process
    will be manifested as gradual trends**" — the warrant for keeping the lumpy harmonisation
    channel as a *separate discrete component* rather than smoothing it into the lognormal;
    (c) "**As we go further back in time, more symptomatic cases are being reported. As a
    result, the prediction interval gets narrower**" — i.e. uncertainty is by construction
    largest on the current week.
14. **NEW this run — Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4
    outbreak in Germany, 2011", *Biometrics* 70(4):993–1002 (2014),
    doi:10.1111/biom.12194** — <https://doi.org/10.1111/biom.12194> ·
    <https://academic.oup.com/biometrics/article-abstract/70/4/993/7419962> ·
    <https://pubmed.ncbi.nlm.nih.gov/24930473/> (author preprint:
    <https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf>). **Citation and
    abstract verified directly this run** (the preprint PDF would not text-extract in this
    environment, so only the publisher abstract is quoted). The canonical Bayesian formulation
    of the target as "**occurred-but-not-yet-reported events**" for real-time public health
    surveillance; negative binomial sampling for the count nature of the series and a
    **generalized Dirichlet distribution to manage right-truncation of the reporting delays
    under a time-homogeneity assumption**; a hierarchical extension combining discrete-time
    survival regression for the delay with penalized splines for the epidemic dynamics; and the
    two conclusions used here — that **accounting for the count nature of the data is
    essential**, and that **intervention measures altered the delay distribution**. The latter
    is the published warrant for treating `m` as a time-varying quantity re-estimated each week
    (§4) rather than fixed, and the time-homogeneity assumption it flags is precisely what this
    run's *separate discrete harmonisation channel* avoids imposing on a pipeline whose batch
    mechanism has been silent for 45 days.

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both
   WHO and INSP shade as incomplete. If the cohort were instead defined by *local
   notification* week (the reference implicit in the provincial databases and in INSP's
   notification-week curve), `unreported_this_week` would collapse to roughly the
   harmonisation weight alone (≈0.105 cases, ≈0.17 deaths). Stated explicitly for that reason.
2. **The 6-of-7-day anchor.** Horizon 0 is referenced to the report covering through Sunday
   6 Sep, one day beyond the anchor, for comparability with five of the six previous runs.
   Anchoring it on the observed Saturday report instead would raise DRC cases'
   `unreported_this_week` by roughly +0.02. The Sunday completion used for the implied counts
   (§2.3) has a three-run track record of −2.8 % / 0.0 % / +0.4 % on cases but is a
   *convention*, not a measurement, and Sunday is the weekday most affected by the reporting-day
   effect ref 12 documents.
3. **INSP's own temporal-scope warning is unresolved.** The +50.2 % alert surge of 31 Aug,
   which INSP said "requires a verification of the completeness and of the temporal scope of
   the reporting", coincides with the single largest running-median excess of the week on
   deaths (+18). Whether that day's 57 deaths (43 community) belonged partly to earlier
   occurrence weeks cannot be settled from published report-date data. If they did, `q_deaths`
   is still understated and the death `+1`/`+2` split shifts later; if the surge was purely
   operational (more alerts on the same day's events), `q_deaths` is overstated. The
   sensitivity table bounds the effect on the death headline at 0.002 and on its residual at
   0.003 — small, but the direction is genuinely unknown.
4. **The batch channel: postponed, replaced, or about to fire?** The +1…+4 late fractions are
   published as a smooth PMF, but the lumpy channel fires discretely and has now been silent
   for **45 days** against a 17–19-day cadence, with a seventh consecutive dry labelled week.
   If a 22-July-scale harmonisation lands in week +1 or +2, the realised
   `late_+1`/`late_+2` will be much larger than 0.326/0.130 and `late_+3`/`late_+4`
   correspondingly smaller; if the mechanism has been permanently replaced by continuous DHIS2
   cleaning, `still_unreported_+4` is overstated. §4's sensitivity table bounds the effect on
   the residual at roughly ±0.01–0.03. Ituri's "to be allocated" death backlog (329 → 366 in
   six days, +133 since 22 Aug) and Africa CDC's 29–31 Aug calls to reconcile "unventilated or
   pending" data are the strongest live signals that *something* still has to be reconciled —
   but that backlog is inside the totals, a geographic-attribution problem, and is deliberately
   excluded from `q`.
5. **The `m` moves are inside the noise, and this run reversed one.** Last week `m_cases` was
   shortened 4 % on four indicators; two of the four reversed within seven days and this run
   lengthens it back 3.3 %. The sensitivity table shows the whole move is worth 0.005 on the
   headline. Ref 14's finding that intervention measures alter the delay distribution says the
   quantity really is time-varying; ref 12 bounds the plausible monthly drift at ±3 days. The
   honest reading is that weekly `m` estimates from indicator movements are near the resolution
   limit of the published data, and that the 90 % interval — not the point — is the product.
6. **The case up-turn may be reporting, not epidemiology (and vice versa).** The +10.3 %
   Mon-to-Sat rise coincides with a violently swinging alert flow (±30–53 % day to day), a
   +50.2 % surge INSP itself distrusts, and rising positivity — all consistent with a reporting
   artefact rather than a genuine acceleration. Conversely deaths fell 2.6 % while cases rose
   10.3 %, and WHO's Bunia observation (deaths +29.8 % on cases −6.6 %) shows the opposite
   divergence a fortnight earlier in the same outbreak. Ref 8's dynamical bias flips sign with
   the phase, so the phase misclassification propagates directly into `m`. The parametric `m`
   is deliberately insulated from both effects, and `G`'s support was widened rather than
   narrowed.
7. **Deaths vs cases split, and the widening gap.** The death residual at +4 (0.339) now
   exceeds the case residual (0.311) by 0.028, up from 0.010 last run. The driver — a 12.7-point
   rise in the community-death share to 76.0 % caused by intra-CTE deaths halving — is large
   and would be hard to explain away, but a ratio whose recent history is 67–71 % (EW32),
   58.2 % (EW33), 56.6 % (EW34), 63.3 % (EW35), 76.0 % (EW36) is volatile. An explicit
   two-component death model (fast intra-CTE deaths, slow community deaths) is now the single
   most valuable model improvement available and could shift `unreported_this_week` for deaths
   by ±0.04 and the residual by more. Relatedly, the halving of intra-CTE deaths might itself
   be a *reporting* gap in the case-management pillar rather than a real fall, in which case
   the death cohort's composition is misread.
8. **Onset-date completeness caps what any onset-week estimate can mean.** The last published
   figure is **79.1 %** (3 066 of 3 874 confirmed cases with vital status and onset date, data
   of 3 Aug), now five weeks old; the nearest newer proxy is WHO's 86.1 % age-and-sex
   completeness at 23 Aug. Part of what is modelled as reporting delay is delay in *dating*,
   not in reporting — the same phenomenon ref 9 quantifies at ~30 % missing onset/removal
   dates for 2018–2020. Tshopo's confirmed cases with **no address at all** are the extreme
   case: they are counted nationally but cannot be located, followed, or ringed.
9. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the 42-day
   countdown having completed on 2 Aug, and its anchor is now **40 days** older than the week
   end. Its intervals are correspondingly wide and are compressed only by the [0,1] ceiling
   (`hi90` sits at the 0.998 clamp for `unreported_this_week`). The one thing that improved is
   the *freshness* of the maintained-capability evidence (WHO ESR 15, data of 23 Aug, 38 days
   case-free with all contacts discharged), which is why `m` was held while `pub` was widened.
   Uganda rows must not be pooled or averaged with DRC's.
10. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains
    `p_perm` (never reported) *plus* the part of the delay tail beyond four weeks, and should
    be read as an **upper bound on the permanent undercount for this week's cohort**: DRC cases
    0.311, DRC deaths 0.339, Uganda cases 0.429, Uganda deaths 0.454.

    Against the most recent companion permanent-undercount run
    (`forecasts/underreporting/2026-09-01_full.csv`, separately estimated, anchor 2026-08-30:
    DRC cases `underreporting_rate` **0.385**, 90 % 0.241–0.530; DRC deaths **0.187**, 90 %
    0.093–0.331) the **deaths** bridge holds with room — 0.339 > 0.187, the gap being the part
    of the delay tail running beyond +4 weeks — and this run's further-raised death residual
    also closes on the parallel combined-pipeline figure
    (`forecasts/all/underreporting/2026-09-01_full.csv`, DRC deaths **0.360**): the gap is now
    0.021, against 0.045 last week and 0.085 two weeks ago. For **cases** the four-week
    residual (0.311) again sits below the companion figures (0.385 own pipeline, 0.410
    combined), as in every previous run. That is not an inconsistency to be smoothed away: the
    companion estimates are an **outbreak-cumulative** undercount dominated by April–May 2026,
    when about six weeks of transmission in Mongbwalu went entirely undetected and a
    retrospective record review surfaced 45 community deaths never notified, whereas this
    residual applies to a **current-week** cohort in a system that now runs 22 laboratories and
    analyses ≈482 samples a day. The two refer to different cohorts and must not be differenced
    directly; the ordering that must hold is `still_unreported_+4 ≥ p_perm(current week)`, and
    with current-week `p_perm` priors centred on **0.26** (cases) and **0.215** (deaths) it does
    (0.311 ≥ 0.26; 0.339 ≥ 0.215).

    **Uganda is the exception and must not be read as a bridge.** The same companion run gives
    Uganda deaths `underreporting_rate` **0.341** and cases 0.083 (anchor 2026-08-16, since no
    Ugandan source was newer at the time) — figures describing the **closed cumulative totals**
    (the one probable death of three never reclassified, 1/3 ≈ 0.333, now explicitly confirmed
    by WHO ESR 15's "20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1
    probable death"), not an EW36 occurrence cohort, which is almost certainly empty.

---

## 8. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 ×
  `late_report_fraction` + 4 × `still_unreported_fraction`); header matches the specification
  and the 2026-09-01 file byte for byte.
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row (checked programmatically in the script
  and again by an independent reader of the written CSV).
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly** at
  3 dp (max |residual| 0.000000); `still_unreported` non-increasing in k.
* `horizon` is `0` for and only for `unreported_this_week`, `+1`…`+4` for the other two
  quantities.
* `forecast_date` 2026-09-08, `current_week_ending` 2026-09-06, `anchor_date` **2026-09-05**
  (DRC) / 2026-07-28 (Uganda), horizon week-endings 2026-09-13 / 09-20 / 09-27 / 10-04 on
  every row (checked programmatically).
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
* Script self-check output: `problems: 0`.
