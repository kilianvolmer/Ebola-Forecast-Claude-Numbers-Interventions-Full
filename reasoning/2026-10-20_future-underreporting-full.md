# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-20 (Tuesday) · **information cutoff** 2026-10-20T00:00Z
**current_week_ending** 2026-10-18 (epi week 42, Mon 12 Oct – Sun 18 Oct 2026)
**anchor_date** 2026-10-18 (Sunday) · **anchor** 9 552 confirmed cases / 4 602 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-10-20_full.csv` (18 rows, CRLF, header byte-identical to the 2026-10-13 file)
**Model code** `reasoning/code/2026-10-20_nowcast_delay_model.py`
(standard library only — no numpy/scipy in this environment; 120 000 parameter replicates, seed 20261020, delay probabilities evaluated analytically inside each replicate)
**Prior run scored against** `forecasts/future_underreporting/2026-10-13_full.csv` and `reasoning/2026-10-13_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this working tree; the previous run is read from the repository (§7).

This estimates **recoverable reporting delay (backfill)** for epi week 42: of the DRC cases
and deaths of that week **that will eventually be reported as confirmed**, what share was
missing from the report covering that week, and what share arrives as **late reports** in
each of the following four weeks. It is **not** a four-week count forecast, and it
**excludes cases and deaths that are never reported at all** — those belong to the separate
underreporting task in `forecasts/underreporting/`, handled in parallel by another agent.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

**The structural news of this run is that the anchor lands exactly on the cohort week's last
day.** `anchor_date == current_week_ending == 2026-10-18`, so **epi week 42 is observed 7 of 7
days** and the qualitative summaries reach **reporting day 18 October** (INSP SitRep N°157,
published 19 Oct) — the narrowest information lag of this whole run series. For the first time
every week-on-week comparison below is a clean 7-day-against-7-day one, with no weekend-share
imputation anywhere in the published fractions.

Against that clean read, **the pipeline split from last week reversed on both sides**. The
front end, which last week was "the strongest of the outbreak", gave back much of its gain:
alert verification **99.1 % → 97.5 %**, investigation **100 % → 97.8 %** with Ituri suspects
left uninvestigated on two days, contact follow-up **81.4 % → 78.9 %** with **Bunia collapsing
to 24.9–27.7 %** of ~3 600 contacts, and Ituri ring opening **57.7 % → 52.6 %**. The back end,
which last week was explicitly capacity-constrained, eased: the national isolation census fell
**−3.8 %** off its record, North Kivu's share of patients outside standards-compliant
structures went **33.1 % → 20.2 %** by 18 October, and the Mambasa bed refusals were not
repeated. Two further facts frame the week: the **running-median lumpiness bound doubled**
(0.043 → 0.088) in a week whose Saturday-to-Sunday swing was **40 → 97 confirmations**, and the
**Ituri "deaths to be allocated" block reappeared on 16 October at exactly 493**, unchanged from
2 October.

Net: **cases' `unreported_this_week` 0.795 → 0.800 with a markedly thicker tail (`s4` 0.101 →
0.116); deaths' 0.880 → 0.878 with `s4` 0.180 → 0.190.**

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°157 (reporting day 18 Oct) records 97 new confirmed cases and 41 confirmed deaths; "active community transmission" continues in Ituri, North Kivu and Haut-Uélé |
| Uganda, France, Kenya, and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-10-18** (150 dated rows). Last row **9 552 / 4 602**, matching the
  runtime contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date strictly before `forecast_date`
  carrying either cumulative metric is **2026-10-18**, which is also the latest Sunday on or
  before 2026-10-20. So `anchor_date == current_week_ending` and **no day of the cohort week is
  missing from the series** (script §1 prints `cohort-week days missing: none`).
* `data/processed/DRC_numerical_data_daily_metadata.json` —
  **the GitHub mirror was downloaded this run** (`downloaded_this_run: true`,
  `used_local_cache: false`, `latest_date 2026-10-16`, cases 9 415 / deaths 4 536), against last
  run's stale cache. The INSP fallback supplied **2026-10-18** directly
  (`insp_fallback`, SitRep N°157) and `insp_gap_fallbacks` added **2026-10-15 and 2026-10-17**
  (SitReps N°154, N°156) with values identical to the series.
* **The two blank cells did NOT fill in.** `2026-10-07` and `2026-10-08` still carry no
  cumulative case or death value, although the mirror was refreshed and now reaches 2026-10-16.
  `insp_gap_fallbacks` shows the INSP parser still returning the spurious **4 / 2** for both
  days, and the mirror has no row for either. **This is a durable hole in the mirror, not the
  transient staleness last week's file diagnosed** — a correction recorded in §7(9). The two
  values remain recoverable from the in-repo narrative (8 787 / 4 242 and 8 845 / 4 275), and
  the chain closes to the unit on both sides, but the *numeric file* has now failed to repair
  itself across a full successful re-sync.
* `github_parser_conflicts` records one new EW41/EW42-adjacent conflict: on **2026-10-11** the
  mirror gives **9 066** against the parser's 9 065; the mirror value was retained. The
  narrative for SitRep N°150 reports exactly this ("9,065 … the report's narrative and
  health-zone table giving 9,066"). The 1-unit discrepancy propagates through the cohort week,
  which is why the narrative daily increments sum to 487 cases while the series difference is
  **486**. Both are reported; the series value is used for everything quantitative.
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession.** The log still
  ends at 2026-10-05.
* `report_history` in all four summary files now runs through `date_report 2026-10-19`,
  `file_name 2026-10-18_INSP_report.pdf`. **The newest reporting day covered by the qualitative
  summaries is Sunday 18 October**, i.e. the cohort week's own last day — against two missing
  reporting days last run.

### 2.2 Backfill events directly observed

1. **Last run's cohort week filled in and can now be scored.** EW41 was published as 6 of 7
   days (375 cases / 188 deaths Mon–Sat). Sunday 11 October arrived at **88 cases and 45
   deaths**, completing EW41 at **463 / 233**. The prior run's Sunday-share completion rule
   predicted **427.4 / 221.1** — errors **−7.7 %** and **−5.1 %** (§7(1)).
2. **The pipeline's own backfill is now asymmetric.** The 2026-09-16 blank cell arrived at its
   inferred value a fortnight ago; the 2026-10-07/08 blanks did **not** arrive despite a
   successful mirror download. The pipeline backfills, but not reliably.
3. **The Ituri attribution backlog is confirmed stale.** `context_summary` 67: the Ituri
   health-zone table of **16 October** carries **493 confirmed deaths "to be allocated"** —
   *identical* to its 2 October value, after a fortnight's silence, and up from 223/233 in late
   August. The backlog is neither growing nor clearing; it is parked.
4. **Downstream aggregators lag the in-repo anchor.** ECDC's public page, last updated
   **19 October 2026 14:35**, carries DRC at **9 455 / 4 561 "from data up until 17 October"** —
   exactly the in-repo 2026-10-17 row, i.e. **one day behind the anchor** — and repeats that
   DRC's confirmed case and death data are *"under continuous review and harmonisation"*
   (<https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>,
   fetched 2026-10-20). **No current-outbreak figure is taken from the web**; this is a public
   coherence check only, and it is itself a small, observable reporting delay.

The published series is a **report-date cumulative that is never revised backwards**, so
occurrence-date backfill is invisible in it by construction (§3.8). What is visible is the
*pipeline* backfill, and it is live in both directions.

### 2.3 The cohort week reconciles day by day on four independent axes

INSP SitReps N°151–N°157 (`spread_summary.json` entries 0 and 1; `npi_summary.json` entry 5;
`context_summary.json` entries 209, 215) against the series. Script §2:

| date | SitRep | cases | community | intra-CTE | deaths | samples | lab + |
|---|---|---|---|---|---|---|---|
| Mon 12 Oct | N°151 | 79 | 18 | 11 | 29 | 419 | 79 |
| Tue 13 Oct | N°152 | 68 | 20 | 11 | 31 | 394 | 68 |
| Wed 14 Oct | N°153 | 65 | 22 | 15 | 37 | 506 | 65 |
| Thu 15 Oct | N°154 | 71 | 18 | 14 | 32 | 462 | 71 |
| Fri 16 Oct | N°155 | 67 | 18 | 8 | 26 | 455* | 65* |
| Sat 17 Oct | N°156 | **40** | 9 | 16 | 25 | 411 | 40 |
| Sun 18 Oct | N°157 | **97** | 30 | 11 | 41 | 500 | 97 |
| **EW42** | | **487** | **135** | **86** | **221** | **3 147** | **485** |

\* 16 Oct publishes no national sample total; 455 is the sum of the five provincial lines
(Ituri 155, North Kivu 239, Haut-Uélé 28, Tshopo 7, Bas-Uélé 26). The two Nord-Ubangi positives
of that day sit outside the laboratory table, which is the single Axis-3 exception.

* **Axis 1** — community + intra-CTE deaths **135 + 86 = 221** = the series' EW42 death
  increment. **YES.** EW41 closes the same way: **157 + 76 = 233**.
* **Axis 2** — the narrative daily increments chain from 9 066 to 9 553 against the series'
  9 552; the 1-unit gap is the documented SitRep N°150 counter-vs-table discrepancy (§2.1).
* **Axis 3** — each day's confirmations equal that day's laboratory positives on **6 of 7
  days**, the exception being the two Nord-Ubangi positives of 16 October.
* **Axis 4 (new this run)** — the laboratory table's positives **taken from deceased persons**
  should equal the community post-mortem death channel. **EW41: 157 vs 157, exact.**
  EW42: 138 vs 135 (+3, day-level differences on 13, 14 and 16 October between the two tables).
  This is the strongest independent confirmation yet that the two-component death model matches
  how INSP actually counts.

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°157
(reporting day 2026-10-18). Entries relied on: `npi_summary` **5** (daily samples analysed and
positives by province, with the living/deceased split of positives, and WHO's 4 Oct laboratory
network statement); `context_summary` **18** (contact follow-up), **19** (points of entry,
referral failures, reporting completeness), **63** (Ituri post-mortem sampling refusals),
**67** (Ituri "deaths to be allocated"), **70** (national safe-burial performance and the North
Kivu carry-over), **157** (care and deaths outside standards-compliant structures), **182**
(North Kivu family refusals), **194** (pillar reporting completeness and internal
inconsistencies), **209** (national alert cascade), **215** (investigation-to-referral gap),
**237** (Ituri rings and decontamination), **282, 286, 290, 295–301** (mid-October site
constraints: Bas-Uélé vaccine stockout and the PK12 Isiro strike, Tshopo equipment, the Oicha
and Kyondo hospital baselines, the impassable Bundji cemetery road at Beni, Haut-Uélé's care
subsidy deficit, Tshopo's 551-person vaccination reconciliation gap, the Pawa treatment
centre's physical state, the Mudzi Bala drivers' protest); `spread_summary` **0** and **1**
(daily national and Ituri SitRep narrative); `pharma_summary` 69 (vaccination cadence, used
only as context on reporting rhythm).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The cohort week is fully observed — the first time in this run series

`anchor_date == current_week_ending == 2026-10-18`. No day is imputed; the EW42 report-date
increment is read straight off the series as **486 cases / 221 deaths**. Every week-on-week
comparison below is **7 days against 7 days**.

*What this removes:* last run's single largest methodological risk — the weekend-share
completion rule — is gone from both the published fractions and the implied-count arithmetic.
*What it does not remove:* horizon 0 is defined as "reported by `current_week_ending`" either
way, so this changes the *evidence quality*, not the definition.

### 3.2 Report-date weekly increments: a plateau, not a decline

| week | days | Δcases | Δdeaths |
|---|---|---|---|
| EW37 | 7 | 572 | 284 |
| EW38 | 7 | 475 | 222 |
| EW39 | 7 | 383 | 192 |
| EW40 | 7 | 487 | 224 |
| EW41 | 7 | **463** | **233** |
| **EW42** | **7** | **486** | **221** |

EW41 → EW42 ratios **1.050** (cases) and **0.948** (deaths); EW40 → EW42 two-week ratios
**0.998** and **0.987**. The case flow is on a **plateau around 460–490 a week** and deaths
around **220–235**. Last week's "−12.4 % decline" was a 6-day artefact of a Saturday anchor; the
completed EW41 was 463, not the 427 the completion rule implied.

**This flips the dynamical-bias argument.** Charniga et al. 2024 (re-verified directly
2026-10-20): right truncation "biases … toward shorter intervals"; "during the increasing phase
of an epidemic, patients with short delays are overrepresented in the recent data, leading to
underestimation of delay intervals"; "when the epidemic is decreasing, patients with long
delays are overrepresented in the recent data". Last week the flow read as falling and the
argument said "biased long". **This week the flow is flat-to-rising, so the argument says the
naive read is biased SHORT and supports a lengthening** — the same direction as the cascade and
contact-follow-up evidence, and the opposite of the laboratory indicator. It is used at low
weight (about **+0.7 %** on `m_cases`, of roughly +1 % it would justify alone) because a
plateau is a weak signal.

### 3.3 The laboratory signal did NOT flip — for the first time in five weeks

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), seven published
days each:

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW41 (5–11 Oct) | 2 916 | 416.6 | 463 | 15.88 % | **6.298** |
| **EW42 (12–18 Oct)** | **3 147** | **449.6 (+7.9 %)** | 485 | **15.41 % (−0.47 pp)** | **6.489 (+3.0 %)** |

A rising testing denominator at falling positivity with more tests per confirmed case is the
"expansion" signature, pointing to a **shorter** delay. The sequence of this indicator is now
EW38 long → EW39 short → EW40 long → EW41 short → **EW42 short**: the **first repeat in five
weeks**. That earns it some credibility, but the move is **about three times weaker** than
EW41's (+9.0 % / −1.78 pp / +11.9 %), and the half-weight damping rule introduced last run is
kept. It is worth roughly **−1.3 %** on `m_cases`.

Capacity remains far from binding: WHO (in-repo, `npi_summary` 5, data of 4 Oct) records 26
active laboratories with combined capacity above 4 700 samples a day, so utilisation is
449.6 / 4 700 ≈ **9.6 %**. The constraint is flow and result return, which is what `m`
represents, and WHO explicitly lists **turnaround-time monitoring** among the gaps still open.

### 3.4 The alert cascade gave back last week's gain

INSP national daily figures (`context_summary` 209, 215):

| date | alerts | verified | ver % | validated | investigated | inv % | ref % |
|---|---|---|---|---|---|---|---|
| 12 Oct | 3 098 | 3 047 | 98.4 % | 522 | 496 | **95.0 %** | 52.8 % |
| 13 Oct | 3 140 | 3 080 | 98.1 % | 513 | 506 | 98.6 % | 62.6 % |
| 14 Oct | 4 048 | 3 988 | 98.5 % | 612 | 612 | 100 % | **39.5 %** |
| 15 Oct | 3 779 | 3 421 | **90.5 %** | 545 | 528 | 96.9 % | 45.5 % |
| 16 Oct | 3 320 | 3 289 | 99.1 % | 530 | 513 | 96.8 % | 52.8 % |
| 17 Oct | 2 659 | 2 651 | 99.7 % | 458 | 450 | 98.3 % | **33.6 %** |
| 18 Oct | 3 244 | 3 241 | 99.9 % | 474 | 468 | 98.7 % | 49.6 % |

Weighted: verification **99.1 % → 97.5 % (−1.6 pp)**, investigation **100 % → 97.8 % (−2.2 pp)**,
referral of investigated **47.8 % → 48.0 %** (flat), alert volume **2 553 → 3 327 a day (+30 %)**.

**Investigation is no longer complete** — 26 Ituri suspects left uninvestigated on 12 October
and 7 on 13 October — and that was *the* fact on which last run shortened `m_cases`. The
referral troughs are deeper than EW41's (**39.5 %**, **33.6 %**). **Bas-Uélé transferred none of
its investigated suspects on 12, 13, 15 and 16 October** and carried **15 → 18 → 33 verified
patients left in the community**; **Tshopo's confirmed cases "lost to view" rose 2 → 3 → 7**
across the week (`context_summary` 215). Points of entry detected **4–14 alerts** against
**265 000–275 500 travellers** a day (`context_summary` 19), with North Kivu's point-of-control
alerts repeatedly "not handled in time" and the PK12 Isiro control staff first resigning
(12 Oct) and then on strike for non-payment (18 Oct) (`context_summary` 286).

### 3.5 Contact follow-up: the clearest front-end regression

`context_summary` 18, national daily rate:

| | 12 | 13 | 14 | 15 | 16 | 17 | 18 Oct | mean |
|---|---|---|---|---|---|---|---|---|
| EW42 | 77.6 | 81.8 | 78.0 | 79.2 | 79.1 | 80.0 | 76.9 | **78.94 %** |
| EW41 (5–11 Oct) | 80.4 | 82.0 | 80.0 | 83.5 | 83.1 | 81.0 | 79.5 | **81.36 %** |

**−2.41 pp**, never within 15 pp of the 95 % threshold. Ituri, the epicentre, is the weakest
province on every day it reports (**74.4, 69.9, 76.3, 69.9 %**), and within it **Bunia collapses
to 24.9 % (16 Oct), 27.7 % (17 Oct) and 26.0 % (18 Oct)** of ~3 600 contacts; North Kivu carries
**~1 750 contacts never seen at all**, 1 418 of them at Beni, with **Manguredjipa at 0.0 %**
(zero of 215) on 17 October. Contacts seen on schedule are the fastest route from onset to
confirmation; a collapse at the epicentre's main city lengthens the onset-to-report delay
directly. Ituri's **ring opening** fell with it, **57.7 % → 52.6 %** (47.3, 18.4, 55.6, 61.5,
31.7, 77.1, 76.9 %), INSP calling it "insufficient" and then "very insufficient" and attributing
it to too few teams at Komanda, Mangala and Mandima (`context_summary` 237).

### 3.6 Deaths: the capacity squeeze eased, the collection queue did not

**The community post-mortem channel.** The only like-for-like comparison the summaries support
is **swabs per published burial alert**, because EW41 publishes no "bodies awaiting a swab"
denominator:

| Ituri | burial alerts | burials performed | bodies swabbed | swabs / alert |
|---|---|---|---|---|
| EW41 (5–11 Oct) | 668 (95.4/day) | 454 (**68.0 %**) | 491 | **73.5 %** |
| **EW42 (12–18 Oct)** | **686 (98.0/day)** | **461 (67.2 %)** | **488** | **71.1 % (−2.4 pp)** |

EW42 *additionally* publishes "swabbed 488 of 607 bodies = **80.4 %**", with 17.7 % unswabbed on
17 October and 23.9 % on 18 October. **That headline is a narrower denominator with no EW41
equivalent and is explicitly NOT used as a week-on-week move** — a correction to the first draft
of this run's judgement, recorded here because it reversed the sign of the `m_com` decision.

North Kivu's **carry-over of bodies to the following day persists**: 45 (11 Oct), 41 (12 Oct),
0 (13 Oct, when it performed all 39 alerts), **50 pending "for want of the families'
agreement"** (14 Oct), 45 (15 Oct), 44 (16 Oct), 47 then 40 (17–18 Oct) — now explicitly
attributed to family refusal rather than team capacity (`context_summary` 182). Its burial
completion ran **57.9 %** (15 Oct) and **57.7 %** (16 Oct), but **its swabbing records no failure
at all** on the bodies it reaches. The queue is in collection, not in the laboratory step —
which is why `m_com` lengthens only slightly. Added frictions: the **Bundji cemetery road at
Beni is impassable** (16 Oct, `context_summary` 297) and **Bas-Uélé notified no safe-burial
alert at all on 17 October**.

**The intra-treatment-centre channel.** Last run's +6.0 % lengthening rested on three explicit
capacity facts; all three eased within the week:

* national **isolation census** mean **953.1 → 917.1 (−3.8 %)** off the record 1 066 of 6 Oct
  (series column `national_suspected_cases_in_isolation`);
* North Kivu's share of patients **outside standards-compliant structures**: **33.1 %** (7 Oct,
  worst ever) → **25.2, 29.9, 29.9, 28.2, —, 26.0, 20.2 %** across EW42 (`context_summary` 157);
* **no repeat of the Mambasa bed refusals** anywhere in the EW42 narrative.

Not fully unwound: Bas-Uélé transferred nobody on four of seven days with 33 verified patients
in the community; Tshopo reports absent specialists and insufficient resuscitation equipment
(`context_summary` 290); the **Pawa treatment centre has no fence and one latrine**
(`context_summary` 300). Separately, **27 of North Kivu's 49 deaths (55.1 %) on 14 October and
36 of 57 alerted deaths (63.2 %) on 15 October occurred in non-dedicated health establishments**
— such deaths reach the count through the post-mortem swab route, not from inside a treatment
centre.

**Channel weights.** On the now-clean 7-day basis the community share of confirmed deaths went
**67.4 % (157/233) → 61.1 % (135/221)**: community **−14.0 %** against intra-CTE **+13.2 %**.
The weekly series oscillates in a 60–70 % band, so `w_com` tracks the band rather than the last
point.

### 3.7 The batch channel: the case lumpiness bound doubles

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 9/10/11 Oct as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW41 (6 d) | — | — | 16 / 375 = 0.043 |
| **cases EW42 (7 d)** | 79, 68, 65, 71, 67, **40**, **97** | **10, 0, 0, 3, 0, 0, 30** | **43 / 487 = 0.088** |
| deaths EW41 (6 d) | — | — | 17 / 188 = 0.090 |
| **deaths EW42 (7 d)** | 29, 31, 37, 32, 26, 25, **41** | **0, 2, 6, 1, 0, 0, 15** | **24 / 221 = 0.109** |

The case bound **doubles**. EW42 is a lumpy week: **Saturday 17 October 40 confirmations,
Sunday 18 October 97** — a 2.4× swing across one weekend.

### 3.8 The Sunday report is now a catch-up, not a dip

| week ending | Sunday increment | share of the week |
|---|---|---|
| 2026-10-04 | 59 of 487 | 12.1 % |
| 2026-10-11 | **88 of 463** | **19.0 %** |
| 2026-10-18 | **97 of 486** | **20.0 %** |

The flat expectation is 14.3 %, and the 2026-10-13 run's rule was built on a **12.3 %** mean
Sunday share over EW31–EW40. **The weekend rhythm has inverted**: Saturday now dips and Sunday
clears the dip. This matters for the implied-count arithmetic only — horizon 0 is defined by the
report covering through Sunday 18 October either way — but it is **direct evidence of a live,
short, sub-weekly backfill cycle**, and it is why `cases_s` is **widened** rather than narrowed,
and why the extra lumpiness is **not** all pushed into the long batch channel `q` (§4.2).

### 3.9 Why `q` does not fall to zero

* The last **full provincial harmonisation was 22 July**, now **88 days** before the anchor
  against an observed cadence of 17–19 days. `b_h` follows it up to 88.
* Ituri's **"confirmed deaths still to be allocated by health zone" block was republished on
  16 October at exactly 493** — unchanged from 2 October after a fortnight's silence
  (`context_summary` 67).
* The **2026-10-07/08 blanks survived a successful mirror re-sync**: a durable pipeline hole.
* **ECDC states publicly** that DRC's confirmed case and death data are "under continuous review
  and harmonisation" (§2.2).

**Why the quiet weeks do not mean "no backfill".** The published series is a **report-date
cumulative that is never revised backwards**: a late report for an EW42 occurrence appears
inside the *report-date increment of a later week*, never as a visible revision to EW42. `q`
captures only the *additional*, lumpy harmonisation route. The routine delay — which carries
~90 % of the mass — is invisible in this series by construction, which is why the delay
distribution must be specified from pipeline evidence and external benchmarks rather than read
off a reporting triangle.

### 3.10 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public
  onset-by-delay matrix for this outbreak and no published onset-date curve. The delay PMF is
  *specified*, not *estimated*. **This remains the dominant uncertainty.**
* **No turnaround-time series.** WHO names turnaround-time monitoring as a gap still to be
  closed, so the single most direct measurement of `m` is absent.
* **No onset-to-report gap.** Neither INSP nor WHO publishes the interval between symptom onset
  and confirmation, so §3.3's testing-intensity ratio is a *proxy* for the delay, not a
  measurement of it.
* **The alert denominator is not comparable day to day**: South Kivu transmitted no surveillance
  data on 13–16 October, Sud-Ubangi was "not available" on 16–18 October, and the number of
  reporting provinces swung between five and seven (`context_summary` 194, 209).
* **The reports are internally inconsistent in several places this week** — two different
  investigation denominators for 14 October, verification given as 92.9 % where the figures
  imply 90.5 % on 15 October, a contact-follow-up rate described as having "progressed" when it
  fell, highlights dated "16 September" (`context_summary` 194). Precision beyond ~1 pp on these
  indicators is not real.
* **Ituri's swab denominator changed definition between EW41 and EW42** (§3.6), which is why the
  comparison is forced onto the burial-alert denominator and the attractive 80.4 % figure is
  discarded.
* **No per-day North Kivu burial-alert denominator** for most of EW42, so its carry-over is
  tracked as an absolute queue rather than a coverage share.
* **Security and access** are quantified only as incident counts (a drivers' protest closing
  Mudzi Bala, two unprepared North Kivu referral hospitals, an impassable cemetery road); their
  contribution to the delay tail cannot be separated out.
* **The never-reported fraction is out of scope here** and is estimated separately.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and
nowcasting benchmarks (§8), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 12 Oct … 6 = Sun 18 Oct,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW42's own report iff `j + D <= 6` (the report covering through Sun 18 Oct); present
by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: 120 000 replicates, seed 20261020. The script asserts both
identities and the pointwise monotonicity on **every draw** (§5 of the script, all OK).

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median
and the target built from the **rounded** published `u0` and `l_k` medians, which makes the
identities exact **in the written file** while preserving the Monte Carlo interval widths; the
cross-row ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column. The shifts
this run (printed by the script) are **cases +0.0014, +0.0063, +0.0066, +0.0060** and
**deaths +0.0007, +0.0011, +0.0020, +0.0025** for k = 1…4. The raw Monte Carlo medians of
`still_unreported_+4` are therefore **0.110** (cases) and **0.188** (deaths) against the
published **0.116** and **0.190**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h |
|---|---|---|---|---|
| **DRC cases** | U(4.85, 8.05) | U(0.76, 1.20) | U(0.042, 0.152) | U(56, 88) |
| **DRC deaths — community** | U(8.38, 13.03) | U(0.95, 1.35) | U(0.065, 0.200) | (same) |
| **DRC deaths — intra-CTE** | U(6.38, 9.00) | U(0.56, 0.90) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.55, 0.70) | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-10-13 | **2026-10-20** | basis |
|---|---|---|---|
| cases `m` | U(4.70, 7.90) | **U(4.85, 8.05)** (midpoint 6.30 → **6.45 d**, +2.4 %) | **For shortening (−1.3 %):** the laboratory indicator points the same way for the first time in five weeks — throughput **+7.9 %/day**, positivity **−0.47 pp**, tests per confirmed case **+3.0 %** (§3.3) — but ~3× weaker than EW41's, so the half-weight damping rule is kept; and the narrative lag narrowed to **one day**. **Against, and larger (+3.0 %):** verification **99.1 → 97.5 %**; investigation **100 → 97.8 %** with 26 then 7 Ituri suspects left uninvestigated; contact follow-up **81.4 → 78.9 %** with **Bunia at 24.9–27.7 %** of ~3 600 contacts; Ituri ring opening **57.7 → 52.6 %**; referral troughs of **39.5 %** and **33.6 %**; points of entry detecting 4–14 alerts for 265 000–275 500 travellers a day. **Plus the dynamical-bias correction (+0.7 %, §3.2).** Lands between the 2026-10-13 midpoint (6.30) and the 2026-10-06 one (6.55) |
| cases `s` | U(0.74, 1.17) | **U(0.76, 1.20)** | Widened back to the 2026-10-06 range. EW41's daily counts were the smoothest run of the series; EW42's (79, 68, 65, 71, 67, **40**, **97**) swing 2.4× across one weekend, and §3.8 shows the Sunday report has turned into a **short-delay catch-up**. That dispersion belongs in `s`, not in the long batch channel |
| cases `q` | U(0.035, 0.135) | **U(0.042, 0.152)** (midpoint 0.085 → **0.097**) | The running-median bound **doubled, 0.043 → 0.088**; the Ituri 493-block was republished **unchanged**; the harmonisation is **88 days** overdue; the 2026-10-07/08 blanks **survived a successful re-sync**. **Held back from a full reversion** to the 2026-10-06 range because part of EW42's lumpiness is the weekend rhythm, which is already carried by the widened `s` and must not be counted twice in a 6-to-88-day batch channel |
| deaths `m_com` | U(8.30, 12.90) | **U(8.38, 13.03)** (+1.0 %) | **The sign of this decision was reversed mid-analysis.** EW42's headline "80.4 % of bodies awaiting a swab" uses a denominator EW41 does not publish; on the common **burial-alert** denominator Ituri went **73.5 → 71.1 % (−2.4 pp)** with burials **68.0 → 67.2 %** — flat to slightly worse. North Kivu's carry-over of **40–50 bodies a day** persists and is now explicitly families' refusal, with burial completion at **57.7–57.9 %**; the Bundji cemetery road at Beni is impassable; Bas-Uélé notified no burial alert at all on 17 Oct. Held to +1.0 % because North Kivu still records **no sampling failure** on the bodies it reaches — the queue is in collection, not in the laboratory step |
| deaths `s_com` | U(0.94, 1.32) | **U(0.95, 1.35)** | Widened a touch: a standing queue of 40–50 bodies held for family agreement lengthens the **right tail** of the community channel without moving its median |
| deaths `m_cte` | U(6.60, 9.30) | **U(6.38, 9.00)** (−3.3 %) | A **partial unwind** of last run's +6.0 %, which rested on an explicit capacity constraint that eased inside one week: isolation census **−3.8 %** off the record 1 066; North Kivu outside standards-compliant structures **33.1 % → 20.2 %** by 18 Oct; **no repeat bed refusal**. Not unwound fully: Bas-Uélé transferred nobody on four of seven days with 33 verified patients in the community, Tshopo reports absent specialists, the Pawa treatment centre is reported physically unfit |
| deaths `w_com` | U(0.57, 0.72) | **U(0.55, 0.70)** (midpoint 0.645 → **0.625**) | Observed community share of confirmed deaths on a clean 7-day basis: **67.4 % → 61.1 %** (community 157 → 135, intra-CTE 76 → 86). The weekly series oscillates in a 60–70 % band, so the prior tracks the band, not the last point |
| deaths `q` | U(0.060, 0.185) | **U(0.065, 0.200)** | Death lumpiness bound **0.090 → 0.109**. Stays above `q_cases` because the Ituri **493-deep unallocated-death block was republished unchanged** after a fortnight's silence, and because the one observed full harmonisation (22 Jul) moved deaths **+22.8 %** against cases **+14.5 %** |
| `b_h` | U(52, 80) | **U(56, 88)** | Upper end = the elapsed interval since the last full provincial harmonisation (**22 Jul → 18 Oct = 88 days**) against an observed 17–19-day cadence; lower end stays above van de Kassteele et al.'s D ≈ 42 d (~99 % complete in six weeks in a **strong** European system). Under the eventually-reported denominator the >+4-week residual is driven **entirely** by this tail, so `b_h` is drawn rather than fixed |

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-10-13 run |
|---|---|---|---|
| DRC cases | **10.60 d** | **13.35 d** | 10.08 / 12.29 |
| DRC deaths | **16.96 d** | **19.88 d** | 16.84 / 19.19 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). **The comparable quantity is the
routine mean**, and this run's **10.60 d sits 8.6 % below that point estimate** — closer to it
than last week's 10.08 d. The **mixture** mean of 13.35 d sits ~12 % above the CI's upper bound;
that entire excess is the lumpy channel, pinned to a harmonisation now **88 days overdue** and
to a 493-deep unallocated death block, in an outbreak more than twice the size of the 2018–19
one. **This is the largest single level-uncertainty in the run** and is the reason `q` is
drawn over a wide range rather than fixed (§4.4 shows it is also the main driver of `s4`).

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated
9 Sep 2026; re-fetched 2026-10-20 and **unchanged**) uses an **onset-to-report delay with
implied mean ≈ 4 days** and an **onset-to-death delay with implied mean ≈ 13 days**, from a
Bayesian reanalysis of the 2012 Isiro line list. Report-as-confirmed sits downstream of
admission (testing, result return, consolidation), so a routine case mean of 10.6 d and a death
mean of 17.0 d are consistent with those anchors. **No current-outbreak count is taken from that
page.**

### 4.4 Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.800** | **0.110** |
| cases `m` held at 2026-10-13's U(4.70, 7.90) | 0.795 (−0.005) | 0.108 (−0.002) |
| cases `m` at 2026-10-06's U(4.90, 8.20) | 0.804 (+0.003) | 0.111 (+0.001) |
| cases `s` held at U(0.74, 1.17) | 0.803 (+0.003) | 0.106 (−0.004) |
| cases `q` held at U(0.035, 0.135) | 0.798 (−0.003) | **0.103 (−0.007)** |
| `b_h` held at U(52, 80) | 0.800 (0.000) | 0.106 (−0.004) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.800 (0.000) | **0.083 (−0.027)** |
| **baseline (DRC deaths)** | **0.878** | **0.187** |
| deaths `m_com` held at U(8.30, 12.90) | 0.877 (−0.001) | 0.186 (−0.001) |
| deaths `m_cte` held at U(6.60, 9.30) | **0.880 (+0.003)** | 0.188 (+0.001) |
| deaths `w_com` held at U(0.57, 0.72) | 0.878 (−0.000) | 0.190 (+0.003) |
| deaths `q` held at U(0.060, 0.185) | 0.876 (−0.001) | 0.182 (−0.005) |
| deaths `b_h` held at U(52, 80) | 0.878 (0.000) | 0.182 (−0.005) |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.006 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is the `m` judgement and nothing else** — reverting `m_cases` alone to
last week's range moves `u0` by −0.005, which is exactly the whole week-on-week change of
+0.005. **The case *tail* is a different story**: `s4` moved +0.015 this week, and the
sensitivity attributes ~0.007 of it to `q_cases` and ~0.004 to `b_h`, i.e. the tail thickening
is almost entirely the two batch-channel parameters, exactly where the evidence moved (§3.7,
§3.9). **The death headline is still led by `m_cte`** (+0.003 if reverted); `w_com` and `q` move
only the tail. The `b_h at U(42,46)` row shows what a strong-surveillance assumption would do:
`s4` would fall to 0.083, with `u0` unchanged — the horizon-0 number is robust to the tail
assumption, the +4 residual is not.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.800** (0.737 – 0.857) | 0.402 | 0.163 | 0.076 | 0.043 | **0.116** (0.067 – 0.170) |
| **deaths** | **0.878** (0.846 – 0.907) | 0.345 | 0.188 | 0.096 | 0.059 | **0.190** (0.140 – 0.239) |

Cumulative `still_unreported` medians:

| metric | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.398** | **0.235** | **0.159** | **0.116** |
| deaths | **0.533** | **0.345** | **0.249** | **0.190** |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **50.2 %** | 70.6 % | **85.5 %** | 0.116 |
| deaths | **39.3 %** | 60.7 % | **78.4 %** | 0.190 |

**Reading the numbers.** About **80 % of epi week 42's eventually-reported cases** and **88 % of
its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6.5 days against occurrence days spread across the
week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **just over half the gap closes within one week** and **85.5 % within
four**, leaving about an eighth of the cohort arriving later than four weeks. Deaths start
slower (39.3 % in +1) and stay slower throughout (78.4 % within +4, residual 0.190), because
death ascertainment runs through the post-mortem swab → burial team → laboratory →
consolidation chain, and that chain still carries ~62 % of the weight while North Kivu holds a
standing queue of 40–50 bodies and Ituri's sampling is defeated on roughly three alerts in ten.

The case profile is **steeply front-loaded** (0.402, 0.163, 0.076, 0.043) — a fast 1–2-week
laboratory catch-up — but its **tail is noticeably thicker than last week's** (0.116 against
0.101), which is the batch channel reasserting itself. The death profile is **flatter and
longer-tailed** (0.345, 0.188, 0.096, 0.059 with a 0.190 residual), which is the two-component
model doing its job: the intra-CTE share (now 38.9 % of deaths, near its highest in the
series — EW38 reached 39.7 %) reports faster
from inside the system, while the community share drags.

Empirically this shape is conservative in the right direction: Wolffram et al. (§8 ref 3,
re-verified this run) found that in **Germany** same-day values covered only 50–60 % of
ultimately reported hospitalizations, "around 85 % were reached after 14 days", and upward
corrections of more than 3 % were still occurring "even after 70 days", with teams' chosen
maximum delays of ~40 days judged "too low". A ~12 % (cases) / ~19 % (deaths) residual beyond
four weeks in DRC is modest against that benchmark.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **For the first time in this run series
`R_W` needs no completion**: EW42 is observed 7 of 7 days, so `R_W` = **486 cases, 221 deaths**
straight from the series.

`G` is centred **1.00 on [0.85, 1.18]** (last run: central 0.95 on [0.80, 1.18]). References:
the realised EW41 → EW42 report-date ratios **1.050** (cases) and **0.948** (deaths), and the
EW40 → EW42 two-week ratios **0.998** and **0.987** — a plateau on both metrics.

| | G = 0.85 | **G = 1.00** | G = 1.18 |
|---|---|---|---|
| cases: eventually-reported EW42 cohort | 350 | **486** | 629 |
| — in EW42's own report | 70 | **97** | 126 |
| — arriving late, +1…+4 | 239 | **332** | 430 |
| — arriving later than +4 | 41 | **56** | 73 |
| deaths: eventually-reported EW42 cohort | 145 | **221** | 309 |
| — in EW42's own report | 18 | **27** | 38 |
| — arriving late, +1…+4 | 100 | **152** | 213 |
| — arriving later than +4 | 28 | **42** | 59 |
| **implied cohort CFR** | 41.4 % | **45.5 %** | 49.1 % |

At the central `G = 1.00` the identity degenerates (the cohort equals the report-date total), so
the implied CFR is simply 221/486 = **45.5 %**, **2.7 pp below** the series' crude cumulative CFR
of 48.2 % (4 602 / 9 552). Last run the same arithmetic sat 1.9 pp *above* the cumulative figure.
The sign flipped because the community death share fell to its lowest level since mid-September
and deaths fell 233 → 221 while cases rose 463 → 486. Read as a diagnostic, it says the EW42
*death* cohort is relatively less complete than the case cohort — consistent with the death-side
parameters being the longer ones.

---

## 7. Comparison with the 2026-10-13 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous run was read from the
repository. Published then: cases `u0` 0.795 / `s4` 0.101; deaths `u0` 0.880 / `s4` 0.180.

1. **Its completion of EW41 undershot on both metrics.** It predicted **427.4 cases / 221.1
   deaths** from a Saturday anchor using a 12.3 % / 15.0 % mean Sunday share. Realised:
   **463 / 233** — errors **−7.7 %** and **−5.1 %**. Sunday 11 October carried **88 cases
   (19.0 % of the week)** and **45 deaths (19.3 %)**, about **1.6×** the historical Sunday share.
   A fortnight earlier the comparable rule *over*shot. **The weekend rhythm has inverted**
   (§3.8), and this run relies on no weekend-share completion at all — the anchor falls on the
   cohort week's last day.
2. **Its growth interval was the best-centred of the series.** It set `G ∈ [0.80, 1.18]` central
   0.95; the realised EW41 → EW42 report-date ratios are **1.050** and **0.948**, both inside it
   and straddling the centre. `G` is re-centred to **1.00** on [0.85, 1.18].
3. **Its central case judgement was not reversed this week — the first time in five weeks.** It
   shortened `m_cases` on laboratory expansion; EW42's laboratory indicator points the same way
   again (+7.9 % throughput, −0.47 pp positivity, +3.0 % tests per case), though ~3× weaker. The
   half-weight damping rule it introduced is **kept**, and the shortening is **not extended**.
4. **Its reading of the alert cascade did not hold, and that is the main reason `m_cases` moves
   back up.** It called EW41 "the strongest front-end week of the outbreak" (verification
   99.0 %, investigation 100 % every day) and made that the principal reason to shorten. EW42
   gave much of it back: verification **97.5 %**, investigation **97.8 %**, Ituri suspects left
   uninvestigated on two days, referral troughs of 39.5 % and 33.6 %. Together with contact
   follow-up falling 2.4 pp and Bunia collapsing to ~26 %, this outweighs the laboratory gain.
5. **Its `m_cte` lengthening (+6.0 %, the largest move of that run) proved to be a one-week
   spike.** It rested on the record isolation census of 1 066, the Mambasa bed refusals, and
   33.1 % of North Kivu patients outside standards-compliant structures. All three eased within
   the week (census −3.8 %, no repeat refusal, 26.6 % mean and 20.2 % by 18 Oct). It is **partly
   unwound (−3.3 %)**, not fully, because Bas-Uélé, Tshopo and Pawa still show hard constraints.
   The lengthening was defensible on the evidence of the day; the lesson carried forward is that
   a single week's capacity reading should move `m_cte` by less than 6 %.
6. **Its `m_com` lengthening rested on a North Kivu carry-over offset by Ituri, and the offset
   does not survive inspection.** The carry-over is still there (40–50/day, now explicitly
   families' refusal), and **Ituri's apparent improvement is a denominator artefact**: on the
   common burial-alert denominator Ituri went **73.5 → 71.1 %**, not 72.5 → 80.4 %. This run's
   first draft shortened `m_com` on the 80.4 % headline and the decision was **reversed** once
   the denominators were made like-for-like; `m_com` lengthens a further **+1.0 %**.
7. **Its `w_com` cut was well-aimed and is extended.** It cut the midpoint to 0.645; EW41 came
   in at **67.4 %** on the now-complete week and EW42 at **61.1 %**. `w_com` falls to 0.625.
8. **Its `q_cases` cut is the clearest miss and is largely reversed.** It cut `q_cases` on the
   running-median bound collapsing to 0.043. The bound has **doubled to 0.088** in a week whose
   Saturday-to-Sunday swing was 40 → 97. `q_cases` goes back up to a 0.097 midpoint — not all
   the way to the 2026-10-06 range, because part of the new lumpiness is the short weekend cycle
   now carried by the widened `s`. **This, with `b_h`, is why the case tail thickens by +0.015.**
9. **Its diagnosis of the blank cells was only half right.** It attributed 2026-10-07/08 to a
   stale mirror. The mirror **was** downloaded this run (latest 2026-10-16) and both cells are
   **still blank**: the hole is in the mirror itself, not in the sync. That makes the pipeline
   gap durable rather than transient, and it is now part of the `q_cases` floor argument.
10. **Its `b_h` upper bound of 80 days is again overtaken** (88 days now), and the Ituri "to be
    allocated" block reappeared on 16 October at **exactly 493** — unchanged after a fortnight.
    `b_h` extends to 88.
11. **Its two-component death model earns its keep for a fifth week, and this run adds a direct
    test of it.** Axis 4 (§2.3) shows the laboratory table's **positives taken from deceased
    persons** equal the community death channel **exactly** in EW41 (157 = 157) and to within 3
    in EW42. The split the model assumes is the split INSP actually publishes.

**Change versus 2026-10-13:**

| | `u0` | `s4` |
|---|---|---|
| cases | 0.795 → **0.800** (+0.005) | 0.101 → **0.116** (+0.015) |
| deaths | 0.880 → **0.878** (−0.002) | 0.180 → **0.190** (+0.010) |

**The headlines barely moved; the tails moved.** Horizon 0 is governed by the routine median
delay, and the front-end deterioration (cascade, contact tracing) and the laboratory improvement
very nearly cancelled on cases, while the death side's capacity easing and its channel-weight
shift nearly cancelled against a slightly longer community channel. What genuinely changed is
the **batch channel**: a doubled lumpiness bound, a republished-but-unchanged 493-death
attribution block, an 88-day-overdue harmonisation and a blank cell that survived a successful
re-sync all point the same way, and they load onto `s4`, not onto `u0`.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-10-20** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical
method, and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   **Re-verified directly this run.** Reverse-time-hazard nowcasting on right-truncated
   triangles: "This data only fills the upper triangular array of the matrix due to
   right-truncation"; surges handled by "replac[ing] the last data point … as the running median
   of the previous three data points" — the rule applied in §3.7.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> · CRAN package
   `baselinenowcast` 0.2.0. Reporting triangle in wide format; reporting delays "create downward
   bias in the latest data". The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; ~85 % reached
   after 14 days; upward corrections of more than 3 % still occurring after 70 days; "the values
   of around 40 days as chosen by most teams may have been too low". The empirical shape behind
   the front-loaded case profile, the non-trivial >+4-week residual and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Re-verified directly this run and load-bearing (§3.2).** Right truncation "biases the
   incubation period and serial interval toward shorter intervals"; "during the increasing phase
   of an epidemic, patients with short delays are overrepresented in the recent data, leading to
   underestimation of delay intervals"; "when the epidemic is decreasing, patients with long
   delays are overrepresented in the recent data". Preprint: <https://arxiv.org/pdf/2405.08841>.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/>. (Publisher page and PubMed record refuse
   automated fetch; cited from the indexed record as in previous runs.) **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days; nowcasts failed "when the reported
   incidence abruptly changed over time". **The sole external anchor for the level of `m`**, and
   the caution behind §4.3.
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks
   (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis
   for a long but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data
   point." The excluded point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. ~99 % of cases reported within roughly
   six weeks (D ≈ 42 d) in a strong European surveillance system — the lower reference point for
   the drawn `b_h` range U(56, 88) and the `b_h at U(42,46)` sensitivity row.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus
    outbreak"** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to
    **6 September 2026**, last updated 9 September 2026; **re-fetched 2026-10-20 and
    unchanged**). Used **only** as an external sanity check on the *level* of the delay
    components (§4.3): onset-to-report delay with implied mean ≈ 4 days and onset-to-death delay
    with implied mean ≈ 13 days (two convolved Gamma components), from a Bayesian reanalysis of
    the 2012 Isiro line list. **No current-outbreak count, case, death or date is taken from this
    page**, and its vintage is six weeks behind this run's anchor.
11. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
    (**last updated 19 October 2026 14:35**; DRC figures "as of 18 October … from data up until
    17 October"; fetched 2026-10-20). Used **only** as a public coherence check that the in-repo
    anchor is consistent with — and one day ahead of — the public record, and for its
    qualitative statement that DRC's confirmed case and death data are "under continuous review
    and harmonisation" (§2.2, §3.9). The forecast's counts come from `data/processed/`.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above:
counts, coverage shares, completeness percentages and turnaround proxies. No laboratory,
clinical, sample-handling, treatment or other operational protocol detail from any source —
in-repo or web — is used, reproduced or relied on, and none is present in the model code.

---

## 9. Reproduction and self-check

```
python3 reasoning/code/2026-10-20_nowcast_delay_model.py
```

(standard library only; ~25 s) prints the full derivation — series reconciliation and the
derived anchor, the four-axis assertions, the laboratory / cascade / contact-follow-up /
death-channel tables, the running-median bounds, the Sunday-share inversion, every prior with
its basis, the Monte Carlo identities, the sensitivity grid, the implied counts and the
prior-run scoring — and writes the 18-row CSV.

Checks performed by the script and all passing:

* four-axis series reconciliation (community + intra-CTE = death increment, closing for **both**
  EW41 and EW42; narrative cumulative chain vs the series with the 1-unit N°150 discrepancy
  disclosed; case increment = laboratory positives on 6 of 7 days with the Nord-Ubangi exception
  named; laboratory positives from deceased persons vs the community death channel);
* the runtime-contract assertion `anchor 2026-10-18 = 9 552 / 4 602`;
* every fraction ∈ [0, 1];
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile
  level**, both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path,
  and to 3 dp for the published medians (cases 0.800, deaths 0.878);
* 18 data rows, header **byte-identical** to `2026-10-13_full.csv` (including CRLF line
  endings), 19 CRLF-terminated lines in total;
* file re-read after writing and re-validated.
