# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-03 (Tuesday) · **information cutoff** 2026-11-03T01:05Z
**current_week_ending** 2026-11-01 (epi week 44, Mon 26 Oct – Sun 1 Nov 2026)
**anchor_date** 2026-10-31 (Saturday) · **anchor** 10 467 confirmed cases / 5 103 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-11-03_full.csv` (18 rows, CRLF, header byte-identical to the 2026-10-27 file)
**Model code** `reasoning/code/2026-11-03_nowcast_delay_model.py`
(standard library only — no numpy/scipy in this environment; 120 000 parameter replicates, seed 20261103, delay probabilities evaluated analytically inside each replicate; ~25 s)
**Prior run scored against** `forecasts/future_underreporting/2026-10-27_full.csv` and `reasoning/2026-10-27_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this working tree; the previous run is read from the repository (§7).

This estimates **recoverable reporting delay (backfill)** for epi week 44: of the DRC cases and
deaths of that week **that will eventually be reported as confirmed**, what share was missing
from the report covering that week, and what share arrives as **late reports** in each of the
following four weeks. It is **not** a four-week count forecast, and it **excludes cases and
deaths that are never reported at all** — those belong to the separate underreporting task in
`forecasts/underreporting/`, handled in parallel by another agent.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

---

## 0. The week in one paragraph

**The lumpy death-harmonisation channel, which this model has carried as an inference for ten
weeks, became directly observable this week — and then was retracted.** On 29 October INSP and
the Ituri provincial incident-management system ran a retrospective harmonisation covering
**97 % of the province's health zones**, raising Ituri's cumulative confirmed deaths from
**3 436 to 3 750 (+314)**. SitRep N°169 (30 Oct) duly printed a national cumulative of **5 372**
with a case fatality of 51.6 %; SitRep N°170 (31 Oct) printed **5 103**, i.e. the
**pre-harmonisation chain**, and Africa CDC's continental brief of 1 November still carries the
revision. The repository pipeline refused the 5 372 and left **2026-10-30 deaths blank**. Against
that, almost everything else in EW44 points the other way: last week's **972-alert Nord-Kivu
carry-over cleared** (verification 84.2 % → 100 % / 93.3 %; Nord-Kivu's uninvestigated suspects
86 → **1** on 31 October), Ituri ring opening rose **72.4 % → 79.1 %**, contact follow-up rose
again (**+1.18 pp**), the record isolation census **eased 3.9 %**, and the **+32.8 % death surge
of EW43 reversed to −9.6 %**. Two new drags opened: the **laboratory contracted** for the first
time in four weeks (throughput **−14.0 %/day**, positivity **+1.55 pp**, tests per confirmed case
**−12.9 %**) with consumable and equipment shortages named at Beni and Kisangani, and a
**strike channel** appeared (Tshopo health personnel, Bas-Uélé and Kasenyi response providers,
Haut-Uélé providers unpaid for more than two months) that stops reporting from named sites
outright.

Net: **cases' `unreported_this_week` 0.797 → 0.794 with the tail unchanged (`s4` 0.122 → 0.122);
deaths' 0.878 ← 0.881 with the tail up sharply (`s4` 0.192 → 0.205).** The headline barely moved
on either metric. What moved is the **death tail**, and the reason is a single directly observed
fact rather than an inference.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°170 (reporting day 31 Oct) records 53 new confirmed cases and 45 confirmed deaths across Ituri, Nord-Kivu and Haut-Uélé; the outbreak remains active in eight provinces, 67 of 178 health zones |
| Uganda, Kenya, Nigeria, Switzerland and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-10-31** (163 dated rows). Last row **10 467 / 5 103**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date`
  carrying either cumulative metric is **2026-10-31**. `current_week_ending` is computed as the
  latest Sunday on or before 2026-11-03, i.e. **2026-11-01**. The script prints
  `cohort-week days NOT observed: ['2026-11-01']` — **6 of 7 days observed**, the same structure
  as the previous run.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror was **not**
  re-downloaded this run (`downloaded_this_run: false`); its `latest_date` is **2026-10-29**
  (10 351 / 5 026), **two days behind the anchor** (three last week). **2026-10-30 and 2026-10-31
  entered through `insp_gap_fallbacks` / `insp_fallback`** (SitReps N°169, N°170).
* **The two blank cells still did NOT fill in.** `2026-10-07` and `2026-10-08` carry no cumulative
  case or death value although the mirror advanced from 2026-10-21 to 2026-10-29, and
  `insp_gap_fallbacks` shows the parser still returning the spurious **4 / 2** for both days.
  **Fourth consecutive week: a durable hole, confirmed again.**
* **A new hole opened, inside the cohort week.** `2026-10-30` carries a cumulative **case** value
  (10 414) but **no cumulative death value**. The gap fallback for that date records a parsed
  `national_cumulative_confirmed_deaths = 5372` — the harmonised figure of §2.2.1 — which the
  pipeline **declined** (it is non-monotonic against the 5 103 published the next day). The
  series therefore carries the pre-harmonisation death chain with one missing day.
* `github_parser_conflicts` records **one new EW44-adjacent conflict**: 2026-10-27,
  `national_suspected_cases_in_isolation` github 936 vs parser 36, github retained. A parser
  artefact, not an INSP revision.
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession.** The log still
  ends at 2026-10-05 (five entries).
* `report_history` in `spread`, `npi` and `pharma` summaries now runs through
  `date_report 2026-11-01`, `file_name 2026-10-31_INSP_report.pdf`. **The newest reporting day
  covered by the qualitative summaries is Saturday 31 October**, i.e. the anchor day.

### 2.2 Backfill events directly observed

1. **The 29 October Ituri death harmonisation — published, then retracted.** This is the single
   most informative backfill event of the run series. `context_summary` **342** (new this week,
   `report_history` to 2026-11-01):

   > the exercise carried out on 29 October 2026 between the national data-management pillar and
   > the provincial incident-management system of Ituri affects the data reported for 97 % of the
   > province's health zones and raised the province's cumulative deaths from 3 436 to 3 750,
   > bringing the national cumulative death total to 5 372, so the province's series and the
   > indicators derived from it are not comparable with those published in earlier situation
   > reports.

   The arithmetic closes exactly (script §3): `5 026 (29 Oct) + 32 (30 Oct daily) + 314
   (harmonisation) = 5 372`, and `5 026 + 32 + 45 = 5 103`, the figure SitRep N°170 printed on
   31 October. So the **+314 batch entered the national cumulative on 30 October and left it on
   31 October**. Africa CDC carries the revision into its continental brief of **1 November**
   (same entry), so **INSP and Africa CDC now disagree** on Ituri's cumulative deaths.

   Magnitude: **314 / 5 026 = 6.2 %** of the national cumulative confirmed deaths, **9.1 %** of
   Ituri's own, and **1.45× one week of national death reporting**. Elapsed since the only
   previous observed full reconciliation (22 July 2026): **99 days**.

   **The exercise moved deaths only.** The national case chain closed exactly on 30 October
   (`10 351 + 63 = 10 414`), so the harmonisation route is, this week, a **death-side** route.

2. **A directly observed case backfill of +3.** SitRep N°167 (28 Oct) narrates **78** new
   confirmed cases; the series increment is **81**. The same report shows **Yakoma health zone
   (Nord-Ubangi) appearing in the cumulative table for the first time with 3 confirmed cases**,
   taking Nord-Ubangi from 1 to 2 affected health zones, **while the narrative states that no new
   health zone was affected in the last 24 hours** (`spread_summary` 0; `spread_summary` entry
   90, the Yakoma record, maxrep 2026-10-29). Three cases were added to the cumulative without
   being counted as that day's new confirmations: a small but unambiguous batch.
   **3 / 407 = 0.007 of the cohort week.**

3. **The Ituri attribution backlog is still parked.** `context_summary` **67** — the **493
   confirmed deaths "to be allocated" by health zone** (223 and 233 in late August) — has **not
   been republished since 16 October**. The 29 October exercise of (1) is plainly the same
   machinery operating on the same stock, but the two are not reconciled in any in-repo source,
   so the relationship between the 493 and the +314 cannot be established here.

4. **The pipeline's own backfill remains asymmetric and now has three holes** (§2.1).

5. **Downstream aggregators: the lag reopened.** ECDC's public page, last updated
   **30 October 2026 16:00**, carries DRC **"as of 29 October 2026 (from data up until
   28 October)"** = 10 274 / 4 992
   (<https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>, fetched
   2026-11-03). That matches the in-repo **2026-10-28** row exactly, but is **three days behind
   the anchor** (zero last week), and ECDC has **not** picked up the Ituri harmonisation.
   **No current-outbreak figure is taken from the web**; this is a public coherence check only.

The published series is a **report-date cumulative**, so occurrence-date backfill is invisible in
it by construction (§3.9). What *is* visible is the pipeline's own behaviour — and this week it
showed, for the first time, a **large batch arriving and then being withdrawn**.

### 2.3 The cohort week reconciles on four axes

INSP SitReps N°165–N°170 (`spread_summary.json` entry 0; `context_summary` 265, 209, 215) against
the series. Script §2:

| date | SitRep | cases | community | intra-CTE | deaths | samples | positivity | series Δcases | series Δdeaths |
|---|---|---|---|---|---|---|---|---|---|
| Mon 26 Oct | N°165 | 81 | 28 | 13 | 41 | 383 | 21.4 % | 81 | 41 |
| Tue 27 Oct | N°166 | 52 | 20 | 12 | 32 | 474 | 11.0 % | 52 | 32 |
| Wed 28 Oct | N°167 | **78** | 18 | 14 | 32 | 488 | 16.0 % | **81** | 32 |
| Thu 29 Oct | N°168 | 77 | 20 | 14 | 34 | 430 | 17.9 % | 77 | 34 |
| Fri 30 Oct | N°169 | 63 | 23 | 9 | 32 | 439 | 14.4 % | 63 | **blank** |
| Sat 31 Oct | N°170 | 53 | 26 | 19 | 45 | 421 | 12.6 % | 53 | 77 (over 2 d) |
| **EW44 M–S** | | **404** | **135** | **81** | **216** | **2 635** | **15.3 %** | **407** | **216** |

* **Axis 1** — community + intra-CTE deaths **135 + 81 = 216** against the series' **216**:
  **exact** (EW43 was off by the disclosed +1).
* **Axis 2** — narrative new confirmations **404** against the series' **407**; the whole
  difference is the **+3 Yakoma backfill of 28 October** (§2.2.2), asserted by the script.
* **Axis 3** — each day's confirmations equal that day's laboratory positives on **6 of 6 days**
  (`context_summary` 265).
* **Axis 4 — provincial composition.** Ituri **219 (51.9 %) → 201 (49.8 %)**; Nord-Kivu
  **177 (41.9 %) → 170 (42.1 %)**; Haut-Uélé 24 (5.9 %); Tshopo 9 (2.2 %).
  **Last week's +9.7 pp Nord-Kivu shift did not continue — composition is stable.** This matters,
  because the prior run's decisive argument for a near-wash on `m_cases` was precisely that the
  deteriorating province was growing. It is not growing any more.

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°170
(reporting day 2026-10-31) and Africa CDC 1 November 2026. Entries relied on:
`context_summary` **18** (contact follow-up, daily national and provincial), **29** (laboratory
capacity, consumable and equipment shortages, samples left unclassified), **62** (bed occupancy
and reception capacity), **67** (Ituri "deaths to be allocated"), **70** (safe-burial and
post-mortem sampling performance), **134** (North Kivu reporting completeness and investigation
backlog), **157** (care outside the standards-compliant network), **194** (pillar reporting
completeness), **209** (national alert cascade and verification), **215**
(investigation-to-referral gap), **237** (Ituri rings, decontamination and burial alerts),
**242** (contact-denominator instability), **265** (daily laboratory positivity by province),
**303** (bodies repatriated without post-mortem ascertainment), **339** (Bas-Uélé provider
strike), **341** (burials and post-mortem sampling stopped in Tshopo), **342** (**the 29 October
Ituri harmonisation**); `spread_summary` **0** (daily national SitRep narrative) and **90**
(Yakoma); `npi_summary` **5** (laboratory by province); `pharma_summary` 69 (reporting rhythm
context only).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The cohort week is observed 6 of 7 days

`anchor_date` = Sat 31 Oct, `current_week_ending` = Sun 1 Nov. The EW44 report-date increment read
off the series is **407 cases / 216 deaths over six days**. Every week-on-week comparison below is
**Mon–Sat against Mon–Sat**; §6 completes the week with an explicitly drawn Sunday share.
Horizon 0 is *defined* as "reported by Sunday 1 November" either way, so the missing day changes
the **evidence quality**, not the definition.

### 3.2 Report-date weekly increments: the death surge reverses

| week | Δcases 7 d | Δdeaths 7 d | **Δcases Mon–Sat** | **Δdeaths Mon–Sat** |
|---|---|---|---|---|
| EW39 | 383 | 192 | 334 | 169 |
| EW40 | 487 | 224 | 428 | 190 |
| EW41 | 463 | 233 | 375 | 188 |
| EW42 | 486 | 221 | 389 | 180 |
| EW43 | **508** | **285** | **412** | **239** |
| **EW44** | — | — | **407** | **216** |

Like-for-like: **cases ×0.988 (−1.2 %), deaths ×0.904 (−9.6 %)**. EW43's **+32.8 %** death jump
has **reversed**. That is itself evidence for reading (2) of the prior run's implied-count
diagnostic: part of EW43's death increment was a **collection queue clearing for deaths that
occurred in earlier weeks**, not a step change in the occurrence cohort.

**Dynamical-bias consequence.** Charniga et al. 2024 (§8 ref 4): right truncation "biases the
incubation period and serial interval toward shorter intervals"; "during the increasing phase of
an epidemic, patients with short delays are overrepresented in the recent data"; "when the
epidemic is decreasing, patients with long delays are overrepresented". The epidemic is now
**flat on cases and decreasing on deaths**, so the naive read of the delay is biased **long** and
the correction says **shorten** — negligibly for cases (**−0.2 %**, a 1.2 % move is noise) and
modestly for deaths (**−1.0 %** on both death components, from a 9.6 % fall). **This is the
opposite sign to the last three runs**, and it is the only parameter in the model whose sign
flipped purely because the epidemic turned.

### 3.3 The laboratory signal reverses after three weeks

Per-province INSP figures summed by the script (`spread_summary` 0, `context_summary` 265), six
published days each:

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW43 (19–24 Oct) | 3 063 | 510.5 | 422 | 13.78 % | **7.434** |
| **EW44 (26–31 Oct)** | **2 635** | **439.2 (−14.0 %)** | 404 | **15.33 % (+1.55 pp)** | **6.474 (−12.9 %)** |

A falling testing denominator at rising positivity with fewer tests per confirmed case is the
**contraction** signature, pointing to a **longer** delay. The indicator's history is now
EW38 long → EW39 short → EW40 long → EW41 short → EW42 short → EW43 short → **EW44 long**: a
**first reversal after a run of three**.

Corroborating capacity facts (`context_summary` 29, data of 31 October): the **Beni** laboratory
in North Kivu signals **consumable and equipment needs**, and the **Kisangani** laboratory in
Tshopo is in **pre-stockout** with **two modules of its analysis platform out of order** and its
evening power supply interrupted by a failing regulator. These are population-level capacity and
supply facts; no procedural detail is used or needed.

**Methodological consequence — the one change of this run.** The 2026-10-13 run introduced an ad
hoc half-weight damping on this indicator after it flip-flopped for four weeks; the 2026-10-27 run
**raised it to 0.7** because the indicator had pointed the same way three weeks running. EW44
reversed it within one week. The rule is therefore **formalised and made symmetric**:

```
LAB_WEIGHT = min(0.8, 0.5 + 0.1 * (run_length - 1))
```

which **reproduces the 2026-10-27 run's 0.7** (run of three) and gives **0.5** here (run of one).
It is a named constant in the script and is the single methodological change of this run.

### 3.4 The alert cascade: last week's named backlog cleared

INSP national daily figures (`context_summary` 209, 215, 134):

| | validated | investigated | **inv %** | transferred | **ref %** |
|---|---|---|---|---|---|
| EW43 (6 published days) | 3 124 | 2 892 | **92.6 %** | 1 554 | **53.7 %** |
| **EW44 (3 published days: 26, 27, 30 Oct)** | **1 678** | **1 537** | **91.6 % (−1.0 pp)** | **825** | **53.7 % (−0.1 pp)** |

Essentially flat on both. The decisive movement is elsewhere:

* **Alert verification recovered.** 23 October: 84.2 %, with **Nord-Kivu leaving 626 of its 2 074
  alerts unverified including 972 carried over from the previous day** — the prior run's "single
  hardest fact of the week". 26 October: **100.0 %** of 4 203 alerts in six provinces.
  27 October: **93.3 %**, 266 pending. Mean of the two published EW44 days **96.7 %** against
  **92.3 %** over EW43's three published days (**+4.4 pp**). **The 972-alert carry-over did not
  recur.**
* **North Kivu's investigation gap closed.** 30 October: 86 of the 99 nationally uninvestigated
  suspects were in Nord-Kivu. **31 October: of the province's 211 validated suspects, 210 were
  investigated — one left uninvestigated against 86 the previous day** (`context_summary` 134).

This is the clearest shortening signal of the week, and it falsifies the prior run's biggest
"against" argument within days.

### 3.5 Contact follow-up and ring opening: improvement continues, at a fifth of last week's pace

`context_summary` 18, national daily rate, Mon–Sat:

| | 26 | 27 | 28 | 29 | 30 | 31 Oct | mean |
|---|---|---|---|---|---|---|---|
| EW44 | 84.5 | 85.4 | 87.2 | 84.5 | 85.8 | 86.6 | **85.67 %** |
| EW43 (19–24 Oct) | 77.8 | 79.7 | 84.8 | 89.1 | 88.4 | 87.1 | **84.48 %** |

**+1.18 pp** — against **+5.20 pp** the week before. Provincially the picture is sharply split:
**Ituri 89.3–94.9 %** (strong and improving), **Nord-Kivu 79.3–82.6 % and falling** (66.2 % at
Beni and 61.9 % at Kalunguta on 31 October), **Tshopo 44.5–73.2 %**, which INSP attributes to the
**strike of the health personnel** and to assaults on the teams, and **Haut-Uélé down to 79.4 %**.

Ituri **ring opening** (`context_summary` 237): 23/30, 28/34, 27/35, 31/35, 15/24, 27/33 =
**151/191 = 79.1 %** against EW43's **134/185 = 72.4 %** (**+6.6 pp**).

**Caveat, load-bearing** (`context_summary` 242): the contact denominator is not comparable day to
day — 19 853 (25 Oct, Ituri transmitting nothing) → 34 935 → 38 538 → 36 095 → 37 367 → 37 674 →
36 517. Precision beyond ~1 pp is not real, which is itself a reason the **+1.18 pp** carries a
small weight.

### 3.6 Deaths: Ituri recovered, but absolute stoppages opened elsewhere

**The community post-mortem channel** (`context_summary` 70, 237, 341, 303, 339):

| Ituri | burial alerts | burials performed | completion |
|---|---|---|---|
| EW43 (5 publishing days) | 442 | 293 | **66.3 %** |
| **EW44 (28–31 Oct)** | **335** | **239** | **71.3 % (+5.0 pp)** |

Ituri swabbing, 31 October: **59 of 78 bodies (75.6 %)** with 13 swab failures; on the common
burial-**alert** denominator **59/91 = 64.8 %** against EW43's **66.9 %** (−2.1 pp, but on a
single published day, so weakly weighted).

North Kivu, 31 October: **58 burials on 79 alerts, 59 bodies swabbed, 48 burials postponed, 38 of
them at Beni** — against EW43's standing queue of 44–57. Comparable in size, now **concentrated**
in the health zone with the country's worst contact follow-up.

**New, and the reason the community median does not fall further: absolute stoppages.**

* **Tshopo** carried out **no safe and dignified burial at all on 28 October and swabbed none of
  the six bodies concerned**, and received **11 burial alerts on 29 October with no burial
  carried out**; burials resumed on 31 October with five performed and one body swabbed
  (`context_summary` 341). INSP attributes the interruption to the non-execution of the
  provincial decree's recommendations.
* **Bas-Uélé** carried out **none at all** on 31 October, its response providers being **on
  strike** (`context_summary` 339, 70).
* **None of the four lifeless bodies intercepted at the country's points of entry and control was
  swabbed** on 31 October; **South Kivu** swabbed none of the bodies repatriated across the
  border on 28 and 30 October (`context_summary` 303).

These are **episodic, province-level, absolute** interruptions. They belong in the **dispersion**
of the community delay, not its median — which is exactly how they are handled (§4.2).

**The intra-treatment-centre channel — the squeeze eased, non-reporting replaced it.**

* the national **isolation census** (series column `national_suspected_cases_in_isolation`),
  Mon–Sat mean **1 052.8 → 1 011.7 (−3.9 %)**, **off the 1 130 record of 22 October**;
* North Kivu's treatment and transit centres **86.3–88.5 %** occupied over 27–31 October, against
  EW43's 84.9–97.9 % — **the 97.9 % suspect-bed peak is gone** (`context_summary` 62);
* North Kivu's share of patients **outside** the dedicated network **29.5 % → 29.9 %** — flat
  (`context_summary` 157);
* **Bas-Uélé's suspects held in ordinary health establishments 118 → 50**;
* **Ituri's own occupancy is only 34–40 %**, and Ituri is back to ~50 % of confirmations;
* **against**: the **Kasenyi treatment centre (Ituri) did not report at all on 30 and 31 October**
  because of a strike of its providers; **North Kivu's case-management completeness is 71 %** on
  31 October (79 % on 21 October); **Tshopo's case-management data are not entered in DHIS2**;
  **Haut-Uélé transmitted no case-management data at all on 29 October** (`context_summary` 62,
  194).

**Channel weights.** The community share of confirmed deaths on the like-for-like Mon–Sat basis
went **58.3 % (EW42) → 60.0 % (EW43) → 62.5 % (EW44)** — three consecutive weeks rising. The band
moves up to **57–69 %**.

### 3.7 The batch channel: the running-median bound collapses, the real batch is invisible to it

The **Nowcast-It running-median rule** (Tariq et al. 2025, §8 ref 1: replace a spike by "the
running median of the previous three data points"; the excess is an *upper bound* on the day's
batch content), computed by the script with 23/24/25 Oct as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW42 (7 d) | — | — | 0.088 |
| cases EW43 (6 d) | — | — | 0.112 |
| **cases EW44 (6 d)** | 81, 52, 81, 77, 63, 53 | **0, 0, 0, 0, 0, 0** | **0 / 407 = 0.000** |
| deaths EW42 (7 d) | — | — | 0.109 |
| deaths EW43 (6 d) | — | — | 0.100 |
| **deaths EW44 (6 d)** | 41, 32, 32, 34, 32, **45** | 0, 0, 0, **2**, 0, **13** | **15 / 216 = 0.069** |

**The case bound collapses to zero** — there is no spike at all in the week — and the death bound
eases further. **But the rule operates on the published series, and the published series does not
contain the +314 harmonisation of §2.2.1, because it was withdrawn before it settled.** The
running-median bound is therefore, this week, an *underestimate* of the death batch channel by a
factor of more than twenty, and a fair estimate of the case one. That asymmetry is the whole of
the divergence between `q_cases` (down) and `q_deaths` (up) in §4.2.

### 3.8 The Sunday rhythm — needed for §6, and now a settled regime

| week ending | Sunday share, cases | deaths |
|---|---|---|
| 2026-09-27 | 12.8 % | 12.0 % |
| 2026-10-04 | 12.1 % | 15.2 % |
| 2026-10-11 | **19.0 %** | **19.3 %** |
| 2026-10-18 | **20.0 %** | 18.6 % |
| **2026-10-25** | **18.9 %** | 16.1 % |

The flat expectation is 14.3 %. The case share has printed **19.0 %, 20.0 %, 18.9 %** in three
consecutive weeks: **Sunday is a catch-up day, and that is now a regime, not a blip.** §6 draws
the Sunday share over **U(0.14, 0.22)**, centre **0.18**, up from the prior run's U(0.12, 0.21)
centre 0.165, which it under-completed on the case side by 2.9 % (§7.1).

### 3.9 Why `q_cases` falls and `q_deaths` rises

**For `q_deaths` (up, 0.127 → 0.1375):**

* a **+314-death harmonisation batch published and retracted inside the cohort week** — **6.2 %
  of the national cumulative in one exercise**, 9.1 % of Ituri's, **1.45× one week of national
  death reporting** (§2.2.1);
* the batch is **unsettled**: INSP has withdrawn it, Africa CDC carries it, and no in-repo source
  says when or whether it returns;
* the **493-deep Ituri "to be allocated" block** is still parked and unreconciled with the +314;
* the one observed full reconciliation (22 July) moved deaths **+22.8 %** against cases +14.5 %;
* WHO's own framing of the July event (§8 ref 11, DON614, 1 Aug 2026): the 22 July spike
  "represents the completion of a data reconciliation exercise … including deaths that occurred
  earlier in the outbreak, rather than newly recorded deaths".

**For `q_cases` (down, 0.102 → 0.090):**

* the running-median bound **collapsed 0.112 → 0.000** (§3.7);
* the 29 October harmonisation moved **deaths only**; the national case chain closed exactly;
* **held up by**: the directly observed **+3 Yakoma backfill** (0.007 of the week), the
  2026-10-07/08 holes surviving a **fourth** mirror advance, and the fact that a harmonisation
  route is now demonstrably live and could touch cases next time.

**For `b_h` (U(56, 94) → U(56, 102)):** the prior run's upper bound was an *overdue counter* —
days since the 22 July reconciliation. It proved to be a good proxy for a **real** interval: the
next harmonisation landed on **29 October, 99 days later**. Because the batch was then retracted
and is not yet settled, the upper bound is re-anchored on **22 Jul → 1 Nov = 102 days**. The lower
bound is unchanged, staying above van de Kassteele et al.'s D ≈ 42 d (~99 % complete in six weeks
in a **strong** European system, §8 ref 8).

**Why quiet weeks do not mean "no backfill".** The published series is a **report-date
cumulative**: a late report for an EW44 occurrence appears inside the *report-date increment of a
later week*, never as a visible revision to EW44. `q` captures only the *additional*, lumpy
harmonisation route. The routine delay — which carries ~91 % of case mass and ~86 % of death mass at the prior
midpoints — is invisible in this series by construction, which is why the delay distribution must be specified from pipeline
evidence and external benchmarks rather than read off a reporting triangle.

### 3.10 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public onset-by-delay
  matrix for this outbreak and no published onset-date curve. The delay PMF is *specified*, not
  *estimated*. **This remains the dominant uncertainty.**
* **No turnaround-time series.** WHO still names turnaround-time data capture as a gap, so the
  single most direct measurement of `m` is absent; §3.3 is a *proxy*.
* **No onset-to-report or death-to-report gap** is published by INSP or WHO for this outbreak.
* **The cohort week's Sunday (1 November) is not observed at all**, so the week's own completion
  is an inference (§6).
* **Whether the +314-death harmonisation re-enters the national cumulative, and when, is
  unknown.** INSP (5 103) and Africa CDC (Ituri 3 750, CFR 51.6 %) currently disagree, and no
  in-repo source reconciles them. This is the largest single unresolved fact of the run.
* **Alert verification is published on only 2 of the 6 cohort days**, the full cascade on only 3.
* **The alert and contact denominators are not comparable day to day**; only 5–6 of the 8 affected
  provinces transmit alert data on any given day (`context_summary` 194, 209, 242).
* **Strike effects cannot be separated** from the other delay drivers: Tshopo health personnel,
  Bas-Uélé and Kasenyi response providers, Haut-Uélé providers unpaid for more than two months,
  PK12 Isiro point-of-control providers resigned.
* **Security and access** enter only as incident counts; their contribution to the tail cannot be
  separated out.
* **Never-reported is out of scope here, and EW44 supplies a clean example of it**: of the
  patients discharged in Bas-Uélé, **13 of 52 on 28 October and 30 of 75 on 29 October left
  without biological confirmation because their samples were non-compliant** (`context_summary`
  29). Those are **never classified**, not late-reported, and belong to the separate
  underreporting task.
* **Composition cannot be fully separated from timing** in the death series, although EW44's
  reversal (§3.2) makes the "queue clearing" reading substantially more likely than it was.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and
nowcasting benchmarks (§8), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 26 Oct … 6 = Sun 1 Nov,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW44's own report iff `j + D <= 6` (the report covering through Sun 1 Nov); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: **120 000 replicates, seed 20261103**. The script asserts
both identities and the pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median and
the target built from the **rounded** published `u0` and `l_k` medians, which makes the identities
exact **in the written file** while preserving the Monte Carlo interval widths; the cross-row
ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order
within each row re-imposed after that. The shifts this run (printed by the script) are
**cases +0.0023, +0.0074, +0.0084, +0.0084** and **deaths +0.0004, +0.0010, +0.0016, +0.0024**
for k = 1…4. The **raw** Monte Carlo medians of `still_unreported_+4` are therefore **0.1136**
(cases) and **0.2026** (deaths) against the published **0.122** and **0.205**; last run's raw
values were 0.1165 and 0.1905. **On the raw medians the case tail actually thinned slightly
(−0.003) and the death tail thickened (+0.012)**; the published case value is unchanged at 0.122
because the coherence shift grew with the rounding.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h |
|---|---|---|---|---|
| **DRC cases** | U(4.72, 8.12) | U(0.78, 1.25) | U(0.040, 0.140) | U(56, 102) |
| **DRC deaths — community** | U(8.52, 13.26) | U(0.96, 1.41) | U(0.070, 0.205) | (same) |
| **DRC deaths — intra-CTE** | U(6.52, 9.24) | U(0.56, 0.94) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.57, 0.69) | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-11-03_nowcast_delay_model.py`
(§5 of the script), and the script prints each contribution separately.

| parameter | 2026-10-27 | **2026-11-03** | basis |
|---|---|---|---|
| cases `m` | U(4.72, 8.08) mid 6.40 | **U(4.72, 8.12)** mid **6.42** (**+0.30 %**) | A genuine wash again, from **opposite** components to last week. **Shortening (−3.1 % in total):** `ADJ_CASES_ALERT_CLEARED` **−1.80 %** — the 972-alert Nord-Kivu carry-over did not recur, verification 84.2 % → 100.0 %/93.3 %, Nord-Kivu's uninvestigated suspects **86 → 1** on 31 Oct; `ADJ_CASES_RING` **−0.70 %** (Ituri ring opening 72.4 → 79.1 %); `ADJ_CASES_CFU` **−0.60 %** (contact follow-up +1.18 pp, a fifth of last week's gain, on a denominator comparable only to ~1 pp); `ADJ_CASES_DYNBIAS` **−0.20 %** (cases −1.2 % w/w: flat-to-decreasing phase). **Lengthening (+3.4 %):** `ADJ_CASES_LAB` **+1.30 %** (contraction signature, raw +2.6 % × the run-length weight 0.5, §3.3); `ADJ_CASES_STRIKES` **+1.20 %** (new channel: Tshopo health-personnel strike taking follow-up to 44.5 %, Bas-Uélé provider strike, Kasenyi CTE silent, Haut-Uélé providers unpaid >2 months, PK12 Isiro providers resigned); `ADJ_CASES_LABSUPPLY` **+0.50 %** (Beni consumable and equipment needs; Kisangani pre-stockout, two platform modules out of order, evening power interrupted); `ADJ_CASES_INVEST` **+0.30 %** (investigation 92.6 → 91.6 pp, 30 Oct dip to 78.7 %); `ADJ_CASES_PILLAR` **+0.30 %** (5–6 of 8 provinces in the alert table, Nord-Kivu case-management completeness 71 %, Tshopo not in DHIS2). |
| cases `s` | U(0.78, 1.22) | **U(0.78, 1.25)** | Upper end widened 0.03. Last week's reason (provincial heterogeneity) is **weaker** — composition stabilised — but is replaced by a sharper one: **strike-driven stoppages are site-level and episodic**, so they lengthen the right tail without moving the median. The unobserved Sunday adds to it. |
| cases `q` | U(0.046, 0.158) mid 0.102 | **U(0.040, 0.140)** mid **0.090** | Running-median bound **0.112 → 0.000** (§3.7), and the 29 Oct harmonisation moved **deaths only** — the national case chain closed exactly on 30 Oct. **Held up** by the +3 Yakoma backfill of 28 Oct (0.007 of the week), the 2026-10-07/08 holes surviving a fourth mirror advance, and a harmonisation route that is demonstrably live. |
| deaths `m_com` | U(8.55, 13.29) mid 10.92 | **U(8.52, 13.26)** mid **10.89** (**−0.30 %**) | `ADJ_COM_ITURI_BURIAL` **−1.40 %** (burial completion 66.3 % → **71.3 %**, +5.0 pp on the common denominator — the prior run's lengthening is wrong-footed on its own ground); `ADJ_COM_DYNBIAS` **−1.00 %** (deaths −9.6 % w/w, a clearly decreasing phase). Against: `ADJ_COM_TSHOPO_STOP` **+1.10 %** (two full days of zero burials and zero post-mortem swabs, and 11 alerts unserved on 29 Oct); `ADJ_COM_BASUELE_STRIKE` **+0.40 %**; `ADJ_COM_ITURI_SWAB` **+0.40 %** (swabs per burial alert 66.9 → 64.8 %, a single published day, weakly weighted); `ADJ_COM_NK_QUEUE` **+0.20 %** (48 burials postponed, 38 at Beni). |
| deaths `s_com` | U(0.96, 1.37) | **U(0.96, 1.41)** | Upper end widened 0.04 — the **largest dispersion move of the run series**, and deliberate. Tshopo and Bas-Uélé did not slow down; they **stopped**. A province-level absolute interruption is a tail event, and the right place to put it is the dispersion, not the median. |
| deaths `m_cte` | U(6.64, 9.36) mid 8.00 | **U(6.52, 9.24)** mid **7.88** (**−1.50 %**) | `ADJ_CTE_CENSUS` **−1.20 %** (national isolation census −3.9 %, off the 1 130 record); `ADJ_CTE_NK_BEDS` **−0.90 %** (the 97.9 % suspect-bed peak is gone, centres 86.3–88.5 %); `ADJ_CTE_BASUELE` **−0.30 %** (118 → 50 suspects in ordinary establishments); `ADJ_CTE_DYNBIAS` **−1.00 %**. Against: `ADJ_CTE_NONREPORTING` **+1.80 %** (Kasenyi CTE silent on two days, Nord-Kivu case-management completeness 71 %, Tshopo not in DHIS2, Haut-Uélé silent on 29 Oct); `ADJ_CTE_OUTSIDE` **+0.10 %**. **Only a −1.5 % unwind of last run's +4.0 %**, because the prior run's own lesson reads: *do not unwind a capacity judgement on one week's easing either.* The **driver has changed** from capacity to non-reporting. |
| deaths `s_cte` | U(0.56, 0.90) | **U(0.56, 0.94)** | Widened for the first time in the series: a treatment centre that does not report at all for two days is episodic, and `s_cte` had been the model's tightest component. |
| deaths `w_com` | U(0.55, 0.68) mid 0.615 | **U(0.57, 0.69)** mid **0.630** | Community share of confirmed deaths, like-for-like Mon–Sat: EW42 58.3 %, EW43 60.0 %, **EW44 62.5 %** — three consecutive rises. Both ends move up 0.01–0.02. |
| deaths `q` | U(0.062, 0.192) mid 0.1325→0.127 | **U(0.070, 0.205)** mid **0.1375** | **The week's real news.** A **+314-death Ituri harmonisation published 30 Oct and retracted 31 Oct**: 6.2 % of the national cumulative confirmed deaths in a single exercise, 9.1 % of Ituri's, 1.45× one week of national death reporting, and **still unsettled** — INSP has withdrawn it, Africa CDC carries it. The 493-deep "to be allocated" block remains parked. The raise is deliberately modest (**+8 %**) because one exercise is one observation and because part of the +314 may be *reclassification* between provinces rather than new arrival into the national total, which the in-repo evidence cannot separate. |
| `b_h` | U(56, 88)→U(56, 94) | **U(56, 102)** | Re-anchored from an *overdue counter* to an **observed interval**: the harmonisation that the counter had been predicting landed on **29 Oct, 99 days** after 22 July. 102 = 22 Jul → 1 Nov, the batch not yet settled. Lower end unchanged, above van de Kassteele et al.'s D ≈ 42 d. Under the eventually-reported denominator the >+4-week residual is driven almost entirely by this tail, so `b_h` is drawn rather than fixed. |

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-10-27 run |
|---|---|---|---|
| DRC cases | **10.96 d** | **13.81 d** | 10.73 / 13.77 |
| DRC deaths | **18.03 d** | **21.40 d** | 17.50 / 20.42 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). **The comparable quantity is the routine
mean**, and this run's **10.96 d sits 5.5 % below that point estimate** — closer to it than any
previous run in this series. The **mixture** mean of 13.81 d sits ~16 % above the CI's upper
bound; that entire excess is the lumpy channel, now pinned to a harmonisation route **observed to
run 99 days**, in an outbreak more than twice the size of the 2018–19 one.

**Note the direction of the death move.** `m_com` and `m_cte` both came **down** this week, yet
the death routine mean rose 17.50 → 18.03 d. That is entirely the **dispersion and weight**
changes: a lognormal's mean is `m·exp(s²/2)`, so widening `s_com` to 1.41 and `s_cte` to 0.94 and
raising `w_com` to 0.63 raises the mean while the medians fall. This is the intended
representation of "Tshopo and Bas-Uélé stopped": **typical deaths are reported slightly faster,
unlucky ones much more slowly.**

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
re-fetched **2026-11-03** and **unchanged**) uses an **onset-to-report Gamma with implied mean ≈ 4
days** and an **onset-to-death delay (two convolved Gammas) with implied mean ≈ 13 days**, from a
Bayesian reanalysis of the 2012 Isiro line list. Report-as-confirmed sits downstream of admission
(testing, result return, consolidation), so a routine case mean of 11.0 d and a death mean of
18.0 d are consistent with those anchors. **No current-outbreak count is taken from that page.**

### 4.4 Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.793** | **0.113** |
| cases `m` held at 2026-10-27's U(4.72, 8.08) | 0.793 (−0.001) | 0.113 (−0.000) |
| cases `m` lengthened +3 % | 0.800 (+0.006) | 0.117 (+0.003) |
| cases `s` held at U(0.78, 1.22) | 0.795 (+0.002) | 0.111 (−0.002) |
| cases `q` held at U(0.046, 0.158) | 0.796 (+0.003) | 0.121 (+0.007) |
| `b_h` held at U(56, 94) | 0.793 (+0.000) | 0.112 (−0.002) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.793 (+0.000) | **0.085 (−0.028)** |
| **baseline (DRC deaths)** | **0.878** | **0.202** |
| deaths `m_com` held at U(8.55, 13.29) | 0.878 (+0.000) | 0.202 (+0.000) |
| deaths `m_cte` held at U(6.64, 9.36) (no unwind) | 0.879 (+0.001) | 0.203 (+0.000) |
| deaths `s_com` held at U(0.96, 1.37) | 0.880 (+0.001) | 0.200 (−0.002) |
| deaths `w_com` held at U(0.55, 0.68) | 0.878 (+0.000) | 0.200 (−0.002) |
| deaths `q` held at U(0.062, 0.192) | 0.877 (−0.002) | **0.197 (−0.005)** |
| deaths `b_h` held at U(56, 94) | 0.878 (+0.000) | 0.200 (−0.002) |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.004 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is again almost inert to the `m` judgement** — reverting `m_cases`
alone moves `u0` by −0.001, and a full +3 % lengthening would move it only +0.006, so the wash of
§4.2 costs little either way. **This run's case-side movement is entirely the `q` cut**
(−0.003 on `u0`, −0.007 on `s4`), partly offset on the tail by the wider `b_h` (+0.002).
**On the death side the whole of the `s4` move is the lumpy channel**: `q_deaths` alone accounts
for +0.005 and `b_h` for +0.002, with `s_com` and `w_com` contributing +0.002 each; the two
median unwinds (`m_cte`, `m_com`) together move `u0` by only −0.001. **The 29 October
harmonisation is, quantitatively, the entire story of the death row.** The `b_h at U(42,46)` row
again shows that the horizon-0 number is robust to the tail assumption while the +4 residual is
not.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.794** (0.727 – 0.852) | 0.396 | 0.159 | 0.075 | 0.042 | **0.122** (0.072 – 0.179) |
| **deaths** | **0.878** (0.846 – 0.909) | 0.334 | 0.184 | 0.096 | 0.059 | **0.205** (0.152 – 0.257) |

Cumulative `still_unreported` medians:

| metric | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.398** | **0.239** | **0.164** | **0.122** |
| deaths | **0.544** | **0.360** | **0.264** | **0.205** |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **49.9 %** | 69.9 % | **84.6 %** | 0.122 |
| deaths | **38.0 %** | 59.0 % | **76.7 %** | 0.205 |

**Reading the numbers.** About **79 % of epi week 44's eventually-reported cases** and **88 % of
its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6.4 days against occurrence days spread across the week
(a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **just under half the gap closes within one week** and **84.6 % within
four**, leaving about an eighth of the cohort arriving later than four weeks. Deaths start slower
(38.0 % in +1) and stay slower throughout (76.7 % within +4, residual 0.205), because death
ascertainment runs through the post-mortem swab → burial team → laboratory → consolidation chain,
that chain now carries ~63 % of the weight, and it is the chain a province-scale retrospective
harmonisation operates on.

The case profile is **steeply front-loaded** (0.396, 0.159, 0.075, 0.042) — a fast 1–2-week
laboratory catch-up — and its tail is **unchanged at 0.122** in the published file, having thinned
slightly (0.1165 → 0.1136) on the raw Monte Carlo medians. The death profile is **flatter and
markedly longer-tailed than last week** (0.334, 0.184, 0.096, 0.059 with a **0.205** residual
against 0.192): the two-component model is doing its job, with the intra-CTE share (37.5 % of
deaths) reporting faster from inside the system while the community share drags, and the lumpy
channel on top of both.

**The deaths `+4` residual of 0.205 is the number to watch.** It says that about one death in five
of this week's eventually-reported cohort arrives **more than four weeks** after the week it
occurred in. That is not a modelling flourish: it is what a **+314-death, 99-day-old,
province-scale harmonisation** looks like when it is expressed as a delay distribution.

Empirically this shape is conservative in the right direction: Wolffram et al. (§8 ref 3) found
that in **Germany** same-day values covered only 50–60 % of ultimately reported hospitalizations,
"around 85 % were reached after 14 days", and upward corrections of more than 3 % were still
occurring "even after 70 days", with teams' chosen maximum delays of ~40 days judged "may have
been too low". A ~12 % (cases) / ~21 % (deaths) residual beyond four weeks in DRC is modest
against that benchmark, in a system with no turnaround-time monitoring and a documented 99-day
reconciliation cycle.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **EW44 is observed 6 of 7 days**, so
`R_W` must first be completed.

**Sunday-share completion.** Drawn over **U(0.14, 0.22)**, centre **0.18** (§3.8), up from the
prior run's U(0.12, 0.21) centre 0.165, which completed EW43 at 493 cases against a realised 508.

| | Mon–Sat observed | completed week (centre) | range |
|---|---|---|---|
| cases | 407 | **496** | 473 – 522 |
| deaths | 216 | **263** | 251 – 277 |

`G` is centred **0.98 on [0.82, 1.22]** (last run: 1.05 on [0.88, 1.30]). References: the realised
EW43 → EW44 Mon–Sat report-date ratios **0.988** (cases) and **0.904** (deaths) — both **inside**
the prior interval but both **below its centre**.

| | G = 0.82 | **G = 0.98** | G = 1.22 |
|---|---|---|---|
| cases: eventually-reported EW44 cohort | 327 | **478** | 672 |
| — in EW44's own report | 67 | **99** | 139 |
| — arriving late, +1…+4 | 220 | **321** | 451 |
| — arriving later than +4 | 40 | **58** | 82 |
| deaths: eventually-reported EW44 cohort | 153 | **251** | 395 |
| — in EW44's own report | 19 | **31** | 48 |
| — arriving late, +1…+4 | 103 | **169** | 266 |
| — arriving later than +4 | 31 | **51** | 81 |
| **implied cohort CFR** | 46.9 % | **52.5 %** | 58.8 % |

**Reading the implied CFR.** At the central `G` it is **52.5 %**, against the series' crude
cumulative **48.8 %** (5 103 / 10 467) and EW44's own report-date ratio of **53.1 %**
(216 / 407). Last run the same diagnostic read **59.5 %** against a crude 48.6 % — a 10.9-point
gap that the prior run flagged as the least reliable part of its table. **That gap has closed to
3.7 points**, for exactly the reason the prior run gave as its second reading: EW43's death
increment was partly a **collection queue clearing for deaths of earlier weeks**, and EW44's
−9.6 % confirms it. A constant-`G` identity still cannot represent a one-off catch-up surge, so
the death column remains the least reliable part of this table — but it is materially better
behaved than last week. **None of this feeds the published fractions.**

---

## 7. Comparison with the 2026-10-27 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous run was read from the
repository (`forecasts/future_underreporting/2026-10-27_full.csv`,
`reasoning/2026-10-27_future-underreporting-full.md`) and is scored inside the script (§10 of its
output). Published then: cases `u0` 0.797 / `s4` 0.122; deaths `u0` 0.881 / `s4` 0.192.

**What can and cannot be scored.** The published series is a report-date cumulative, so
occurrence-date backfill for EW43 is invisible in it by construction: a late EW43 report appears
inside a *later* reporting week's increment, never as a revision to EW43. What is scorable is
(a) the completion rule, (b) the growth interval, (c) each judgement call against the next week's
evidence, and (d) the pipeline diagnoses.

1. **Its completion rule was exercised for the first time, and it was good.** It drew the Sunday
   share over U(0.12, 0.21) centre 0.165 and completed EW43 at **493 cases / 286 deaths**.
   EW43's Sunday is now observed: **96 cases / 46 deaths**, giving a realised week of **508 / 285**
   and Sunday shares of **18.9 % / 16.1 %**. **Deaths exact (+0.4 %); cases 2.9 % low.**
   → the Sunday prior rises to **U(0.14, 0.22) centre 0.18**: the case share has printed 19.0 %,
   20.0 % and 18.9 % in three consecutive weeks, so this is a regime.
2. **Its growth interval is fixed.** The 2026-10-20 run missed on the high side; the 2026-10-27
   run re-centred to 1.05 on [0.88, 1.30]; realised **0.988 / 0.904** — **both inside**, both
   below centre. → centre **0.98** on **[0.82, 1.22]**.
3. **Its `m_cases` near-wash (−0.8 %) with a widened range was the right call, and for a reason
   worth keeping.** *Both* of its decisive signals turned out to be one-week phenomena. Its
   biggest "against" argument — the **972-alert Nord-Kivu carry-over** and 232 uninvestigated
   suspects — cleared within days (86 → 1 uninvestigated in Nord-Kivu on 31 Oct). Its biggest
   "for" argument — three weeks of laboratory expansion — **reversed**. And its *decisive*
   argument, that Nord-Kivu's share of confirmations was growing, did not hold: the share moved
   **+0.2 pp**, not +9.7 pp. **Lesson taken: no single weekly front-end indicator may drive the
   case median; the wash stands and the range stays wide.**
4. **The laboratory damping rule cost it again, and is now formalised — the methodological change
   of this run.** The 2026-10-27 run raised the weight from 0.5 to 0.7 on a run of three
   same-direction readings; EW44 reversed within one week. The rule becomes
   `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run_length − 1))`, which **reproduces 0.7** for a run of
   three and gives **0.5** here. It is symmetric, so it can no longer be applied selectively.
5. **Its `m_cte` reversal (+4.0 %) was half right, and is unwound only slightly.** The record
   isolation census eased **−3.9 %** and Nord-Kivu's 97.9 % suspect-bed peak is gone, so part of
   the squeeze was again a one-week spike. But the symmetric lesson the prior run itself drew —
   *do not unwind a capacity judgement on one week's easing either* — is respected: **−1.5 %**,
   not −4.0 %. And the **driver has changed**: the Kasenyi treatment centre reported nothing on
   two days, Nord-Kivu's case-management completeness is 71 %, Tshopo's data are not in DHIS2.
6. **Its `m_com` lengthening (+2.0 %) was wrong-footed on its own ground and right on the tail.**
   Ituri burial completion recovered **+5.0 pp** on the same denominator it had deteriorated on.
   But absolute stoppages opened elsewhere (Tshopo swabbed none of six bodies on 28 Oct and
   performed none of 11 alerts on 29 Oct; Bas-Uélé none at all on 31 Oct). → the **median** comes
   back **−0.3 %** while **`s_com` widens to 1.41**: a tail, not a median, phenomenon.
7. **Its `w_com` cut to 0.615 undershot.** EW44 printed **62.5 %** on the like-for-like basis
   (EW42 58.3 %, EW43 60.0 %). → band raised to U(0.57, 0.69).
8. **Its `q_cases` increase (to 0.102) was an over-read.** The running-median bound collapsed
   **0.112 → 0.000**, and the 29 October harmonisation moved **deaths only**; the national case
   chain closed exactly. → cut to **0.090**, held up only by the +3 Yakoma backfill and the
   durable blank cells.
9. **Its `q_deaths`, held near flat at 0.127, was decisively vindicated — and then some.** It
   argued that `q_deaths` must stay well above `q_cases` because the Ituri block was parked and
   because a full harmonisation had once moved deaths +22.8 %. Eight days later a **+314-death
   Ituri harmonisation was published and retracted**: 6.2 % of the national cumulative in one
   exercise, still unsettled. → raised to **0.1375**. **This single fact is the whole of the
   death-side change in the published file.**
10. **Its `b_h` upper bound of 94 days was a good proxy for a real interval.** The harmonisation
    the "overdue counter" had been predicting landed on **29 October, 99 days** after 22 July.
    → re-anchored to **U(56, 102)** (22 Jul → 1 Nov, batch unsettled).
11. **Its blank-cell diagnosis holds and extends.** 2026-10-07/08 are still blank after the mirror
    advanced 2026-10-21 → 2026-10-29 (**fourth** week), and a **new** hole opened:
    **2026-10-30 deaths**, where the pipeline declined the harmonised 5 372.
12. **Its ECDC coherence check has moved back.** Last week ECDC matched the in-repo anchor
    exactly; this week it carries DRC "as of 29 October 2026 (from data up until 28 October)" =
    10 274 / 4 992 — matching the in-repo 2026-10-28 row exactly, but **three days behind the
    anchor**, and it has not picked up the Ituri harmonisation at all.

**Change versus 2026-10-27:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.797 → **0.794** (−0.003) | 0.122 → **0.122** (0.000) | 0.1165 → 0.1136 (−0.003) |
| deaths | 0.881 → **0.878** (−0.003) | 0.192 → **0.205** (+0.013) | 0.1905 → 0.2026 (+0.012) |

**Both headlines came down by the same small amount, and for the same reason: the week's
front-end news was good on every axis that moves a median.** The alert backlog cleared, rings
opened, follow-up rose, the capacity squeeze eased, and the epidemic stopped growing — which,
through the dynamical-bias correction, pushes the median the same way. Against that, a laboratory
contraction and a new strike channel took almost all of it back on the case side. **What genuinely
changed is the death tail**, and it changed because an inference became an observation: the lumpy
harmonisation channel this model has carried since August was seen operating, at **+314 deaths and
99 days**, inside the cohort week — and then seen being withdrawn, which is why `q_deaths` rises
only 8 % rather than doubling.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-11-03** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method,
and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reverse-time-hazard nowcasting on right-truncated triangles; surges handled by "replacing the
   last data point … as the running median of the previous three data points" — the rule applied
   in §3.7. The toolbox has no automatic spike-detection rule; the adjustment is a user judgement.
   (Verified directly in the 2026-10-27 run; carried forward unchanged.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in wide
   format; reporting delays "create downward bias in the latest data". The framing behind
   horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 %
   were reached after 14 days"; "even after 70 days, there were upward corrections of more than
   3 %"; the "values of around 40 days as chosen by most teams may have been too low". The
   empirical shape behind the front-loaded case profile, the non-trivial >+4-week residual and the
   drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (preprint <https://arxiv.org/pdf/2405.08841>). **Load-bearing in §3.2, and with the opposite
   sign to the last three runs**: "during the increasing phase of an epidemic, patients with short
   delays are overrepresented in the recent data"; "when the epidemic is decreasing, patients with
   long delays are overrepresented in the recent data". EW44 is the first decreasing week of this
   run series on the death metric.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/>. (Publisher page and PubMed record refuse automated
   fetch; cited from the indexed record as in previous runs.) **Mean reporting delay 11.6 days
   (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days; nowcasts failed "when the reported incidence abruptly
   changed over time". **The sole external anchor for the level of `m`**, and the caution behind
   §4.3 — a caution that bites in both directions this week, since the death flow changed abruptly
   in EW43 and abruptly back in EW44.
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated fetch;
   cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks (95 % CI
   13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis for a long
   but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data point."
   The excluded point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. ~99 % of cases reported within roughly
   six weeks (D ≈ 42 d) in a strong European surveillance system — the lower reference point for
   the drawn `b_h` range U(56, 102) and the `b_h at U(42,46)` sensitivity row.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in Germany,
   2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian occurrence-date
   nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"** —
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September
    2026**, last updated 9 September 2026; **re-fetched 2026-11-03 and unchanged**). Used **only**
    as an external sanity check on the *level* of the delay components (§4.3): onset-to-report
    Gamma with implied mean ≈ 4 days and onset-to-death (two convolved Gammas) with implied mean
    ≈ 13 days, from a Bayesian reanalysis of the 2012 Isiro line list. **No current-outbreak
    count, case, death or date is taken from this page**, and its vintage is eight weeks behind
    this run's anchor.
11. **WHO, Disease Outbreak News, "Ebola disease caused by Bundibugyo virus — Democratic Republic
    of the Congo and Uganda" (2026-DON614, published 1 August 2026, corrigendum 3 August 2026)** —
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614> (fetched 2026-11-03).
    **New to this run's reference list, and directly relevant to `q_deaths`:** "the large number of
    reported cases on 22 July represents the completion of a data reconciliation exercise", with
    the matching death spike "including deaths that occurred earlier in the outbreak, rather than
    newly recorded deaths"; and a health zone "awaiting data harmonisation at the health province
    level". This is the **mechanism** the 29 October Ituri exercise instantiates, stated by WHO for
    the July event. **Used only as a mechanism statement; no current-outbreak figure is taken from
    it** — the July figures it carries are superseded by the in-repo series.
12. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
    (**last updated 30 October 2026 16:00**; DRC figures "as of 29 October 2026 … from data up
    until 28 October"; fetched 2026-11-03). Used **only** as a public coherence check that the
    in-repo series is consistent with the public record — ECDC's figures match the in-repo
    2026-10-28 row exactly, three days behind the anchor, and do not reflect the Ituri
    harmonisation. The forecast's counts come from `data/processed/`.

A single bounded web search for a newer public nowcast of this specific outbreak
(`Bundibugyo Ebola DRC 2026 nowcast reporting delay estimate current size epiforecasts`,
2026-11-03) returned nothing newer than ref 10; a second search for the 29 October harmonisation
in the public record (`WHO Ebola Bundibugyo DRC late October 2026 Ituri data harmonisation deaths
revised`) found no public confirmation outside the in-repo Africa CDC brief, which is recorded as
a limitation in §3.10. No current-outbreak figure from any search result is used.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above:
counts, coverage shares, completeness percentages, queue lengths, consumable- and
equipment-availability statements at the facility-network level, and throughput proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model code.

---

## 9. Reproduction and self-check

```
python3 reasoning/code/2026-11-03_nowcast_delay_model.py
```

(standard library only; ~25 s) prints the full derivation — the series provenance and the derived
anchor, the three pipeline holes, the four-axis reconciliation, the harmonisation arithmetic of
§2.2.1 with assertions, the laboratory / cascade / contact-follow-up / death-channel /
running-median tables, the Sunday-share history, every prior with its named per-signal
contribution, the Monte Carlo identities, the level check, the sensitivity grid, the implied
counts with the CFR diagnostic, and the prior-run scoring — and writes the 18-row CSV.

Checks performed by the script and all passing:

* four-axis reconciliation: community + intra-CTE deaths **exactly** equal the series increment
  (135 + 81 = 216); the narrative/series case difference is **exactly** the +3 Yakoma backfill;
  each day's confirmations equal that day's laboratory positives on 6 of 6 days; the provincial
  composition shift is computed and printed;
* the harmonisation arithmetic `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted,
  and the case chain `10 351 + 63 = 10 414` asserted to show the exercise was death-side only;
* the runtime-contract assertion `anchor 2026-10-31 = 10 467 / 5 103`, with `anchor_date`,
  `current_week_ending` and the 6-of-7-day observation count all **derived** from the series and
  the calendar rather than assumed;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.794, deaths 0.878);
* 18 data rows, header **byte-identical** to `2026-10-27_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row
  (2026-11-08 / -15 / -22 / -29, matching the runtime contract);
* file re-read from disk after writing and re-validated.
