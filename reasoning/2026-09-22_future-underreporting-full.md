# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-09-22 · **current_week_ending** 2026-09-20 (epi week 38, Mon 14 Sep – Sun 20 Sep 2026)
**anchor_date** DRC **2026-09-19** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-09-22_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-09-22_nowcast_delay_model.py` (numpy seed 20260922)
**Prior runs compared against** `forecasts/future_underreporting/2026-09-15_full.csv`,
`2026-09-08_full.csv` … `2026-07-28_full.csv` and
`reasoning/2026-09-15_future-underreporting-full.md` (used as a **prior, not copied**)

This estimates **recoverable reporting delay (backfill)**: of the cases and deaths that truly
occurred in epi week 38 (14–20 Sep 2026), what share was missing from that week's report, and
what share arrives as **late reports** in each of the following four weeks. It is **not** a
four-week count forecast, and it is **distinct from the permanent undercount** (cases and
deaths never captured at all), which is estimated separately in `forecasts/underreporting/`.
The only bridge between the two is `still_unreported_fraction` at horizon `+4` — the residual
expected still to be missing four weeks after the week ended, of which the permanent
undercount is a subset.

**The structural news of this run is a single, coherent finding: the reported case flow fell
19.5 % while the laboratory did 26.4 % less testing at a higher positivity.** EW38's
report-date increments dropped sharply on both metrics (cases Mon–Sat 514 → 414, deaths
249 → 189), but the pipeline that produces those increments contracted at least as fast:
national samples analysed fell from 508.8/day to 374.5/day while pooled positivity rose from
15.5 % to 18.4 %, and in the epicentre, Ituri, throughput fell 36.1 % as positivity rose
15.1 % → 23.1 %. This is not a capacity ceiling — WHO records **26 active laboratories with
combined capacity above 4 700 samples a day**, i.e. ~8 % utilisation — it is a queue in sample
flow, transport and result return. Validated suspected cases did not fall with the case
count, and the share of them referred to a treatment or transit centre fell from 49.9 % to
34.3 % (46.9 % after removing a one-day surge). On the death side the community channel's
front end held (Ituri death alerts 88.7 → 91.2 per day, swab coverage 66.9 % → 68.8 %) while
confirmed community deaths fell 32.9 %. The delay therefore **lengthened** this week and
`unreported_this_week` rises on both metrics, against a deliberately moderating counterweight
from Charniga et al.'s dynamical bias (§4) and from North Kivu, whose own pipeline is visibly
catching up.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` DRC record `status: active`, `last_confirmed_case_date: **2026-09-19**`; INSP SitRep N°128 (reporting day 19 Sep) records 58 new confirmed cases and 23 confirmed deaths and states that Ituri, North Kivu, Haut-Uélé, Tshopo and Bas-Uélé each notified at least one confirmed case in the preceding seven days, which INSP reads as "active and persistent community transmission"; **63 of 167 affected health zones (37.7 %)** across **seven** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé, Sud Ubangi), Dungu (Haut-Uélé) newly affected on 18 Sep |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. Dashboard static for **56 days** (`numerical_data_uganda_metadata.json`: `dashboard_as_of_date 2026-07-28`, `dashboard_updated_relative "Updated 56 days ago"`). Newest Uganda-specific evidence in the repository: **WHO External Situation Report 18, data as of 13 Sep 2026**, which recategorises Uganda as a **Priority 1B** country, records that screening and public health measures "remained reinforced at airports, high-risk border crossings, major ports and internal transit routes in Uganda", and notes a **Ugandan mobile laboratory activated in Butembo** (DRC); ESR 17 (data of 6 Sep) lists Uganda's status as **ended**, totals unchanged at 20 confirmed cases / 2 confirmed deaths plus 1 probable case and 1 probable death |
| France | **excluded** | Single **imported** case (24 Jun), no local transmission; `spread_summary.json` `status: ended` |
| Germany | **excluded** | Single **medevac** case (logistician infected in Bunia, evacuated to Frankfurt), no local transmission, `first_case_date: null` — a medevac-only record, excluded under the task's inclusion rule |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of
the inclusion rule ("active/ongoing reported transmission") Uganda would be excluded: its
42-day countdown completed on 2 Aug, its dashboard has been static for eight weeks, and WHO
carries its status as *ended*. It is retained because the standing task scope names it and to
keep the series comparable across runs, but **its EW38 true cohort is almost certainly zero**
and its implied late counts are ≈0. Its figures answer a strictly conditional question: *if* a
case or death had truly occurred in Uganda in EW38 (a re-introduction), what share would be
missing from that week's Ugandan reporting and how fast would it fill in? Readers wanting an
active-transmission-only answer should use the DRC rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-09-18** (120 data rows).
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream mirror
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-09-16`, cases `7475`, deaths `3605`), plus an **INSP fallback scrape for
  2026-09-18** (SitRep **n°127**, post `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`, PDF
  `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_127_18_09_2026.pdf`,
  cases `7614`, deaths `3676`).
* **The 2026-09-19 point is taken from `data/spread-summaries/spread_summary.json`**
  (`report_history` entry `date_report 2026-09-20`, `file_name 2026-09-19_INSP_report.pdf`;
  INSP SitRep **N°128**, 58 new confirmed cases, 13 community deaths confirmed by post-mortem
  swab and 10 intra-CTE deaths, cumulative **7 672 / 3 699**). It reconciles exactly with the
  CSV's last row: 7 614 + 58 = 7 672 and 3 676 + (13 + 10) = 3 699. **anchor_date is therefore
  2026-09-19**, one day later than the numerical CSV.
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` and `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`,
  `"Updated 56 days ago"`, `latest_cumulative_confirmed_cases: 20`,
  `latest_total_persons_tested: 3525`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**,
  i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`, with
`report_history` running through **INSP N°128 (reporting day 2026-09-19)**. New material this
run: INSP daily reports N°122–N°128 and **WHO External Situation Report 18 (data as of
13 Sep 2026)**.

### 2.1 The anchor week reconciles day by day on three independent axes

The seven EW38 rows (2026-09-13 … 2026-09-19) **required no repair**. Every day's cumulative
difference equals the day's announced new confirmations and deaths in the INSP situation
reports recorded in `spread_summary.json`:

| date | SitRep | cum. cases | Δcases | announced | cum. deaths | Δdeaths | announced (community + intra-CTE) | lab positives |
|---|---|---|---|---|---|---|---|---|
| Sun 13 Sep | N°122 | 7 258 | — | — | 3 510 | — | — | 58 |
| Mon 14 Sep | N°123 | 7 345 | 87 | 87 ✓ | 3 545 | 35 | 26 + 9 ✓ | **87 ✓** |
| Tue 15 Sep | N°124 | 7 404 | 59 | 59 ✓ | 3 577 | 32 | 16 + 16 ✓ | **59 ✓** |
| Wed 16 Sep | N°125 | 7 475 | 71 | 71 ✓ | 3 605 | 28 | 18 + 10 ✓ | **71 ✓** |
| Thu 17 Sep | N°126 | 7 541 | 66 | 66 ✓ | 3 639 | 34 | 16 + 18 ✓ | **66 ✓** |
| Fri 18 Sep | N°127 | 7 614 | 73 | 73 ✓ | 3 676 | 37 | 25 + 12 ✓ | **73 ✓** |
| Sat 19 Sep | N°128 | 7 672 | 58 | 58 ✓ | 3 699 | 23 | 13 + 10 ✓ | **58 ✓** |
| **Mon–Sat** | | | **414** | | | **189** | **114 + 75** | **414** |

Second axis: for **all six observed days** the day's case increment equals the day's
**national laboratory positive count** summed over provinces (`npi_summary.json` entry 5) —
the tightest such agreement of this series so far (EW37 matched on four of six days). The
script asserts this in `selfcheck_lab()`; output: `ALL SIX DAYS AGREE`.

Third axis: **WHO ESR 18, data as of 13 September 2026**, independently records "7 258
confirmed cases including 3 510 deaths (case fatality 48.4 %)" — matching this series exactly
on the matching date. The WHO/MoH-over-aggregator reconciliation rule therefore needs no
application this run: the authoritative sources agree, and Africa CDC's daily alert figures
for 9 and 13 Sep also match INSP's.

Carried-over repairs to **earlier** weeks (documented in prior runs, unchanged here and
outside the EW38 cohort): 2026-08-27/29 column transpositions, the 2026-08-30 scraper
mis-parse, the 2026-08-25 death value 2 744 (INSP N°103), the 2026-08-12/13/14/18/21
transpositions, 2026-08-16 deaths 2 378, and the 05–08 Aug block.

### 2.2 The anchor is Saturday: EW38 is 6 of 7 days observed

The newest INSP report carries the reporting day **Sat 19 Sep**, so the anchor sits one day
inside the week-ending. Sunday 20 Sep is completed by the series' established convention —
the mean Sunday share of the seven completed post-dump weeks EW31–EW37:

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | EW37 | mean |
|---|---|---|---|---|---|---|---|---|
| cases | 0.100 | 0.150 | 0.119 | 0.124 | 0.114 | 0.140 | 0.101 | **0.1213** |
| deaths | 0.185 | 0.168 | 0.144 | 0.126 | 0.144 | 0.185 | 0.123 | **0.1537** |

EW38 completed: cases 414 / (1 − 0.1213) = **471.1**, deaths 189 / (1 − 0.1537) = **223.3**.
Realised errors of this convention on cases over its five previous uses: −2.8 %, 0.0 %,
+0.4 %, −2.0 %, **+2.6 %** (EW37 predicted 587, realised 572; deaths predicted 296, realised
284, +4.2 %). **This completion feeds the implied-count arithmetic only** (§5); the horizon-0
reference remains the report covering through Sun 20 Sep, as in every previous run.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — a sharp two-sided fall

| week | days | Δcases | Δdeaths | documented batch (c/d) | batch share (c/d) |
|---|---|---|---|---|---|
| EW30 | 7 | 839 | 470 | 272 / 174 | 0.324 / 0.370 |
| EW31 | 7 | 540 | 270 | 5 / 31 | 0.009 / 0.115 |
| EW32 | 7 | 579 | 304 | 0 / 36 | 0.000 / 0.118 |
| EW33 | 7 | 640 | 367 | 1 / 3 | 0.002 / 0.008 |
| EW34 | 7 | 563 | 302 | 2 / 0 | 0.004 / 0.000 |
| EW35 | 7 | 516 | 270 | 0 / 0 | 0.000 / 0.000 |
| EW36 | 7 | 586 | 276 | 0 / 0 | 0.000 / 0.000 |
| EW37 | 7 | 572 | 284 | 0 / 0 | 0.000 / 0.000 |
| **EW38** | **6** | **414** | **189** | **0 / 0** | **0.000 / 0.000** |

Like-for-like Mon–Sat: cases **514 → 414 (−19.5 %)**, deaths **249 → 189 (−24.1 %)**.
Completed full weeks: cases 572 → 471 (−17.6 %), deaths 284 → 223 (−21.4 %).

Taken alone this is the largest one-week fall since the 22 July dump week. The whole question
for this forecast is **how much of it is a true decline in occurrence and how much is the
pipeline reporting less of what occurred** — the first leaves `unreported_this_week` alone,
the second raises it. §3.2–§3.4 answer that; §4 applies the Charniga correction that stops the
second reading being double-counted.

### 3.2 The laboratory contracted while positivity rose — the decisive evidence

Per-province INSP figures summed (`npi_summary.json` entry 5; 11–12 Sep carry no laboratory
detail, so EW37's comparator uses its five published days, 7–10 and 13 Sep):

| | samples | days | per day | positives | positivity |
|---|---|---|---|---|---|
| EW37 (7, 8, 9, 10, 13 Sep) | 2 544 | 5 | **508.8** | 394 | **15.5 %** |
| EW38 (14–19 Sep) | 2 247 | 6 | **374.5 (−26.4 %)** | 414 | **18.4 % (+2.9 pp)** |

Province-stratified, the two that matter:

| | EW37 samples/day | EW37 positivity | EW38 samples/day | EW38 positivity | move |
|---|---|---|---|---|---|
| **Ituri** (56–66 % of the day's cases) | 286.8 | 15.1 % | **183.3** | **23.1 %** | **−36.1 % throughput, +8.0 pp positivity** |
| **North Kivu** | 150.0 | 20.7 % | **155.2** | **13.0 %** | +3.4 % throughput, −7.7 pp positivity |

A **falling testing denominator at rising positivity** is the textbook signature of a pipeline
that is falling behind: the same underlying infections generate a higher share of positives
among a shrunken tested sample. The epicentre shows it starkly; North Kivu shows exactly the
opposite and is catching up.

Crucially this is **not** a capacity constraint. WHO (data of 13 Sep) records diagnostic
capacity expanded "from two laboratories at the onset of the outbreak to **26 active
laboratories** … providing a reported combined testing capacity of **more than 4 700 samples a
day**", up from 25 laboratories and >3 180/day on 6 Sep, with new capacity in Butembo through
the activation of a Ugandan mobile laboratory. Utilisation therefore fell to **374.5 / 4 700
≈ 8 %**. WHO itself names the binding constraints — "improved turnaround-time data capture,
specimen management and partner reporting" — i.e. sample flow and result return, which is a
**queue**, not an absence of disease.

### 3.3 The suspect side did not fall with the case side

INSP daily alerts and validated suspected cases (`context_summary.json` entry 209):

| | alerts | verified | rate | validated suspects | referred to CT/CTE | referral rate |
|---|---|---|---|---|---|---|
| EW37 (Mon–Sat) | 11 744 | 9 600 | 81.7 % | 2 369 | 1 181 | **49.9 %** |
| EW38 (Mon–Sat) | **13 904** | 11 539 | **83.0 %** | **3 369** | 1 157 | **34.3 %** |
| EW38 de-spiked (drop 17 Sep) | — | — | — | 2 040 | 956 | **46.9 %** |

WHO's own weekly figures corroborate the verification level and its deterioration: 31 Aug –
6 Sep 12 268/13 730 = **89.4 %**; 7–13 Sep 11 366/13 709 = **82.9 %**. EW38's 83.0 % is flat
against EW37 at that deteriorated level.

Two specific EW38 signals:

* **17 Sep is a one-day validated-suspect surge**: 2 819 alerts and **1 329 validated
  suspects** (Ituri 1 058), collapsing to 1 852 alerts and 360 validated (Ituri 232) the next
  day. It produced **no case spike** — 66 confirmations that day, unremarkable — and only 201
  referrals. Suspects were validated but not tested. This is the clearest single piece of
  queue evidence in the week, and it is the reason the de-spiked comparison is reported
  alongside the raw one: on the de-spiked basis validated suspects are **+5.2 %** against
  EW37 while confirmations fell 19.5 %.
* **Investigation coverage fell below 100 % for the first time in this stretch** — 97.7 % on
  19 Sep (INSP), after WHO had already recorded 95.6 % for 7–13 Sep against 100 % for
  31 Aug – 6 Sep. National contact follow-up fell **87.8 % → 79.9 %** on 19 Sep, which INSP
  attributes explicitly to **a fall in reporting completeness in several health zones**.

Against these, **point-of-entry reporting completeness improved**: 82.1, 83.1, 95.6, 93.9,
92.1, 96.2 % over 14–19 Sep, mean **90.5 %**, against a mean 84.9 % over EW37's six published
days (71.1, 84.6, 88.0, 86.3, 88.9, 90.6 %), with all strategic points of entry and control
reported functional (100 %) on 17, 18 and 19 Sep.

### 3.4 Deaths: the community channel's output fell while its front end did not

INSP reports the two death-ascertainment channels separately every day. Mon–Sat:

| | community deaths (post-mortem swab) | intra-treatment-centre deaths | community share |
|---|---|---|---|
| EW36 | 171 | 54 | **76.0 %** |
| EW37 | 170 | 79 | **68.3 %** |
| EW38 | **114 (−32.9 %)** | **75 (−5.1 %)** | **60.3 %** |

The death fall is almost entirely the **community** channel. But the front end of that channel
did not contract:

* Ituri safe-burial **death alerts** ran at 88.7/day in EW37 (92, 75, 96, 95, 82, 92) and
  **91.2/day** on EW38's four published days (79, 83, 104, 99) — **+2.9 %**.
* Ituri **swab coverage of those alerts improved slightly**, 356/532 = 66.9 % → 251/365 =
  **68.8 %** (54/79, 61/83, 69/104, 67/99).
* North Kivu swabbed **58/58 (15 Sep), 56/56 (16 Sep), 60/61 (17 Sep), 42/44 (18 Sep)**.

Flat alerts, slightly better swabbing, a third fewer confirmed community deaths — and the swab
results run through the **same laboratory that lost 26 % of its throughput**. The community
death channel therefore has a **result queue**, which is why `m_com` is lengthened (§4).

Failures that stay in `p_perm_deaths` rather than in the delay: **10 bodies left unswabbed at
Fataki and Mandima on 15 Sep** for want of inputs and teams and through family refusal; **12
of 79 bodies (15.2 %) unswabbed in Ituri on 19 Sep**; a body intercepted at Uguro on 14 Sep
that could not be swabbed (half of Ituri's intercepted bodies that day); a body at the CM
Horizon in Tshopo unswabbed on 15 Sep because the sampling team could not be mobilised;
**Haut-Uélé recorded 14 safe-burial alerts on 17 Sep but carried out only four burials**.

Intra-CTE deaths report from inside the system and fell only 5.1 %, but **42–46 % of North
Kivu's hospitalised patients are still cared for outside standards-compliant structures**
(14 Sep 45 %, 15–16 Sep 42.1 %, 17 Sep 46.2 %, 18 Sep 42.9 %, 19 Sep 42.0 %), with no bed at
Butembo or Katwa on any day — a slower return path, so `m_cte` is not shortened.

### 3.5 The batch channel is dry for a ninth week — but overdue, not closed

No entry anywhere in `context_summary.json`, `spread_summary.json`, `npi_summary.json` or
`pharma_summary.json` dated 13–19 September 2026 mentions a retrospective case, a
retrospective death, a provincial database harmonisation, a reclassification or a backlog
(searched programmatically for `retrospectiv|harmonis|reclassif|backlog` co-occurring with a
13–19 September date: **zero hits**). The last documented batch events anywhere in the corpus
are **19 Aug** (Tshopo +1 retrospective case) and **22 Aug** (Haut-Uélé +1 after data
correction). EW35–EW38 are all literally empty on both metrics.

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content) gives:

| | EW37 (full week) | EW38 (6 observed days) |
|---|---|---|
| cases, daily excesses | 0, 4, 17, 0, 5, 0, 0 → **26 of 572 = 0.045** | 0, 0, 12, 0, 7, 0 → **19 of 414 = 0.046** |
| deaths, daily excesses | 0, 2, 0, 8, 0, 0, 0 → **10 of 284 = 0.035** | 0, 0, 0, 2, 5, 0 → **7 of 189 = 0.037** |

(On the like-for-like 6-observed-day basis reported last run, EW37's bounds were 0.051 and
0.040, so both fell again.) `q_cases` is trimmed 0.035–0.155 → **0.030–0.150** and `q_deaths`
0.07–0.21 → **0.06–0.19**.

**The trims are small, not proportional to the bounds, because the channel is overdue rather
than closed.** The last full provincial harmonisation was 22 Jul — **59 days** before the
anchor, against an observed cadence of 17–19 days. And the Ituri "to be allocated"
treatment-centre death block, which grew 345 (1 Sep) → 366 (5 Sep) → 387 (7 Sep) → **408
(8 Sep)**, has simply **stopped being published since 8 Sep**: that is opacity, not
resolution. `q_deaths` stays above `q_cases` because the one observed full harmonisation
(22 Jul) moved deaths proportionally far more than cases (+236 on a base of 1 033 = +22.8 %;
+369 on 2 536 = +14.5 %). `b_h` is widened 46 → **50** days to track the overdue cadence
against van de Kassteele et al.'s D = 42 reference point.

**Why the dry weeks do not mean "no backfill".** The published series is a **report-date
cumulative** that is never revised backwards: a late report for an EW38 occurrence appears as
part of the *report-date increment of a later week*, not as a visible revision to EW38. The
batch channel `q` captures only the *additional*, lumpy harmonisation route. The routine
delay — which carries ~90 % of the mass — is invisible in this series by construction, which
is exactly why the delay PMF must be specified from pipeline evidence and external benchmarks
rather than read off a reporting triangle (§4).

### 3.6 Between-province divergence, and both institutions still flagging the data

`s_cases` is widened 0.70–1.10 → **0.72–1.14**, because the provinces are diverging in
*opposite* directions:

* **Ituri** −36.1 % throughput at +8.0 pp positivity against **North Kivu** +3.4 % at −7.7 pp
  (§3.2); Ituri's community-engagement reporting covered only **8 of 28 health zones on
  17 Sep (29 %)**, 11 of 28 on 18 Sep and 13 of 28 on 19 Sep, with no numerical data on
  interventions around cases on any of the three days; INSP repeats on 17, 18 and 19 Sep that
  **alerts are weakly encoded in the DHIS2 Tracker** and that mobility is insufficient at
  Rwampara and Bunia.
* **Sud Ubangi** carries all alert indicators as "not available" on 14, 16 and 19 Sep and
  appears in none of the point-of-entry or case-management sections; its two community deaths'
  samples were sent to the INRB with **results still awaited on 18 Sep** — a named, visible
  piece of right-truncation. Its contact-follow-up denominator was finally re-measured
  (41.0 % carried unchanged since 13 Sep → 73.5 % on 17 Sep → 100 % on 18 Sep).
* **Bas-Uélé** had activated only **14 of 41 points of control (34.1 %) on 15 Sep** and 16 of
  41 (39.0 %) on 16 Sep, with no trained health personnel and mobility and connectivity
  problems, and was still searching on 18 Sep for contacts never seen at the 35th day in Buta
  and the 23rd day in Ganga, Poko and Viadana.
* **Haut-Uélé** was the weakest province on contact follow-up on 19 Sep (**73.6 %**) and
  carried out only four of 14 alerted burials on 17 Sep; a new health zone, **Dungu**, was
  affected on 18 Sep.
* INSP's own contact-tracing denominator is unstable: 35 158 (14 Sep) → 32 094 → 29 873 →
  31 902 → 30 541 → 32 958 (19 Sep), and published follow-up rates do not reconcile between
  consecutive reports (`context_summary.json` entry 242).

**WHO ESR 18 (data of 13 Sep)** judges the outbreak "uncontrolled and increasingly
heterogeneous": the national 21-day decline (cases −6.1 %, deaths −14.7 %) "masks a pronounced
geographic redistribution", Ituri −25.0 % on cases against **North Kivu +76.1 %**. WHO's
standing caution that recent declines should be read cautiously "given reporting delays and
retrospective data reconciliation" (issued for 23 Aug and 6 Sep) is WHO explicitly stating
that the most recent points are not final — the quantity this forecast estimates.
`data/processed/outdated_INSP_reports.csv` records INSP situation reports superseded **in
place**: the publisher itself treats published reports as revisable.

### 3.7 Uganda: what changed since the 2026-09-15 run

* **The dashboard is now 56 days stale** (`"Updated 56 days ago"`, 49 last run), and the
  anchor (2026-07-28) is now **54 days behind the week-ending**. `pub` widened
  U(0, 27) → **U(0, 31) days**.
* **WHO ESR 18 (data of 13 Sep 2026)** is the freshest Uganda-relevant evidence: Uganda is
  recategorised as a **Priority 1B** country; screening and public health measures "remained
  reinforced at airports, high-risk border crossings, major ports and internal transit routes
  in Uganda"; and a **Ugandan mobile laboratory was activated in Butembo**, i.e. Uganda is
  exporting diagnostic capacity rather than losing it. Uganda's `m` is therefore **held**:
  detection capability is being maintained; only the *publication* cadence has degraded.

---

## 4. Method and priors

**Occurrence-date nowcasting.** Rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (§6 refs 1–3, 7). DRC and Uganda publish **report-date
cumulative counts and no public reporting triangle**, so the delay PMF is specified
*parametrically* from (a) in-repo evidence on this outbreak's pipeline and its documented
retrospective revisions (§2–§3) and (b) published EVD and nowcasting delay benchmarks (§6),
then propagated by Monte Carlo over parameter uncertainty (200 000 draws, 400 replicates,
seed 20260922).

**Delay model** for one true case/death with occurrence day `j` (0 = Mon … 6 = Sun of EW38,
uniform within the week):

```
with prob p_perm             -> never reported (permanent undercount; NOT the target,
                                enters only through the >+4wk residual bridge)
with prob (1-p_perm)*(1-q)   -> routine pipeline, D ~ Lognormal(median m, sigma s) days
                                [DRC deaths: two-component mixture, below]
with prob (1-p_perm)*q       -> database-harmonisation / batch channel,
                                D ~ Uniform(a_h, b_h) days
Uganda only: D += Uniform(*pub)  -> dashboard publication cadence
```

Present in EW38's report iff `j + D <= 6` (the report covering through Sun 20 Sep); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence

```
u0  = 1 - (1-p_perm) * P(j+D <= 6)
l_k = (1-p_perm) * [ P(j+D <= 6+7k) - P(j+D <= 6+7(k-1)) ]
s_k = u0 - sum_{i<=k} l_i                      (s_4 = residual after +4)
```

The coherence identities hold **exactly within every Monte Carlo draw**. Because the median of
a difference is not the difference of medians, the *published* `still_unreported` medians are
re-derived from the 3-dp-rounded medians of `u0` and `l_k`, so the identities also hold exactly
at published precision; the intervals come from the raw Monte Carlo and are widened where
necessary to bracket the re-derived median.

### The dynamical-bias correction that keeps the lengthening moderate

Charniga et al. 2024 (§6 ref 4): "**When the epidemic is decreasing, patients with long delays
are overrepresented in the recent data, leading to the overestimation of delay intervals.**"
EW38's report-date flow fell sharply. Any inference that reads "fewer confirmations per unit of
pipeline effort ⇒ longer delay" is therefore partly measuring the decline itself. This is the
explicit reason `m_cases` is lengthened by ~11 % on the central value rather than by the
~26 % that the raw throughput contraction would suggest, and the reason `m_cte` is essentially
held. It is also why the case-side and death-side moves are kept close to each other rather
than tracking the very different raw falls (−19.5 % vs −24.1 %).

### Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | a_h, b_h | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(5.0, 8.6) | U(0.72, 1.14) | U(0.030, 0.150) | 6, 50 | U(0.14, 0.38) | — |
| DRC deaths — community | U(8.4, 13.0) | U(0.90, 1.26) | U(0.06, 0.19) | 6, 50 | U(0.11, 0.31) | — |
| DRC deaths — intra-CTE | U(6.2, 9.0) | U(0.55, 0.88) | (same) | (same) | (same) | — |
| DRC deaths — `w_com` | U(0.55, 0.72) | | | | | |
| Uganda cases | U(6.5, 17.0) | U(0.60, 1.00) | U(0.01, 0.05) | 10, 30 | U(0.05, 0.22) | U(0, 31) |
| Uganda deaths | U(8.5, 19.0) | U(0.65, 1.05) | U(0.02, 0.06) | 10, 30 | U(0.03, 0.15) | U(0, 31) |

**Level check against the EVD benchmark** (prior midpoints, printed by the script):

| block | routine mean delay | full mixture mean | 2026-09-15 run |
|---|---|---|---|
| DRC cases | **10.48 d** | **12.06 d** | 9.22 / 10.81 |
| DRC deaths | **15.76 d** | **17.29 d** | 14.85 / — |
| Uganda cases | 16.18 d | 16.30 d | — |
| Uganda deaths | 19.73 d | 19.74 d | — |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§6 ref 5). This run's DRC-case mixture mean of
12.06 d sits **just above** that benchmark where last run's 10.81 d sat just below — the
intended direction for a week in which the pipeline demonstrably slowed, and a ~4 % excess over
the 2018–19 upper CI that is a deliberate, disclosed judgement rather than an accident. The
DRC-death mixture mean of 17.29 d sits above it, as it should: death ascertainment runs through
swab, burial team and laboratory.

### Changes from the 2026-09-15 run, and why

| parameter | 2026-09-15 | 2026-09-22 | reason |
|---|---|---|---|
| DRC cases `m` | U(4.5, 7.8) | **U(5.0, 8.6)** | national throughput −26.4 %/day at positivity +2.9 pp; Ituri −36.1 % at +8.0 pp; utilisation ~8 % of a 4 700/day capacity, so a queue not a ceiling; validated suspects +5.2 % de-spiked while confirmations fell 19.5 %; 17 Sep suspect surge with no case spike; investigation coverage below 100 % for the first time; contact follow-up 87.8 % → 79.9 % on falling reporting completeness. Moderated by North Kivu catching up, PoE completeness 84.9 % → 90.5 %, and Charniga's dynamical bias |
| DRC cases `s` | U(0.70, 1.10) | **U(0.72, 1.14)** | provinces diverging in opposite directions; Sud Ubangi silent; Bas-Uélé 34–39 % of control points activated without trained staff; Haut-Uélé 4 of 14 alerted burials, 73.6 % follow-up |
| DRC cases `q` | U(0.035, 0.155) | **U(0.030, 0.150)** | ninth dry week, fourth literally empty; running-median bound 0.051 → 0.046 (6-day basis) |
| DRC deaths `q` | U(0.07, 0.21) | **U(0.06, 0.19)** | bound 0.040 → 0.037; still above `q_cases` (22 Jul harmonisation moved deaths +22.8 % vs cases +14.5 %; the unallocated-death block is no longer published at all) |
| DRC deaths `m_com` | U(7.8, 12.2) | **U(8.4, 13.0)** | death alerts/day +2.9 % and swab coverage 66.9 % → 68.8 % while confirmed community deaths fell 32.9 % — a swab-result queue behind the same contracted laboratory |
| DRC deaths `m_cte` | U(6.2, 8.8) | **U(6.2, 9.0)** | intra-CTE deaths ~flat (−5.1 %) and inside the system, but 42–46 % of North Kivu's inpatients are outside standards-compliant structures |
| DRC deaths `w_com` | U(0.60, 0.76) | **U(0.55, 0.72)** | observed community share 0.760 → 0.683 → **0.603** |
| `b_h` (DRC) | 46 | **50** | 59 days since the last full provincial harmonisation (22 Jul) against a 17–19-day observed cadence |
| DRC cases `p_perm` | U(0.13, 0.36) | **U(0.14, 0.38)** | testing contraction; referral of investigated suspects 49.9 % → 34.3 % (46.9 % de-spiked); investigation <100 %; Ituri community engagement 29–46 % of zones with no numerical intervention data; Bas-Uélé and Sud Ubangi gaps; partly offset by PoE ~90.5 % and 26 laboratories |
| DRC deaths `p_perm` | U(0.10, 0.30) | **U(0.11, 0.31)** | 10 unswabbed bodies at Fataki/Mandima (15 Sep), 12 of 79 unswabbed in Ituri (19 Sep), a Tshopo body unswabbed for want of a team, Haut-Uélé 4 of 14 burials; offset by North Kivu 58/58, 56/56, 60/61, 42/44 |
| Uganda `pub` | U(0, 24) → U(0, 27) | **U(0, 31)** | dashboard static for 56 days (49 last run); anchor 54 days behind the week-ending |
| Uganda `m` | unchanged | **unchanged** | WHO ESR 18 (data of 13 Sep) documents maintained screening and public health measures and a Ugandan mobile laboratory deployed into Butembo |

### Sensitivity (median `u0` / `s4`, one block at a time, **paired** random stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.867** | **0.332** |
| DRC cases `m` held at U(4.5, 7.8) | 0.851 (−0.016) | 0.323 (−0.009) |
| DRC cases `s` held at U(0.70, 1.10) | 0.871 (+0.004) | 0.330 (−0.002) |
| DRC cases `q` held at U(0.035, 0.155) | 0.869 (+0.002) | 0.335 (+0.003) |
| DRC cases `p_perm` held at U(0.13, 0.36) | 0.865 (−0.002) | **0.319 (−0.013)** |
| DRC cases `b_h` back to 46 | 0.867 (+0.000) | 0.327 (−0.005) |
| **baseline (DRC deaths)** | **0.911** | **0.338** |
| DRC deaths `m_com` held at U(7.8, 12.2) | 0.905 (−0.006) | 0.329 (−0.009) |
| DRC deaths `w_com` fixed at EW38's 0.603 | 0.910 (−0.001) | 0.333 (−0.005) |
| DRC deaths `w_com` held at U(0.60, 0.76) | 0.911 (+0.000) | 0.341 (+0.003) |
| DRC deaths `q` held at U(0.07, 0.21) | 0.912 (+0.001) | 0.340 (+0.002) |
| **baseline (Uganda cases)** | **0.997** | **0.538** |
| Uganda cases `pub` held at U(0, 27) | 0.997 (−0.000) | **0.475 (−0.063)** |

(The sensitivity baselines are recomputed on the paired stream and so differ from the published
medians by ≤0.004 — pure Monte Carlo noise.)

Read: **`unreported_this_week` is robust to everything except `m`.** Only the case-side `m`
move exceeds 0.005 on `u0` (−0.016 if reverted), which is the honest statement that this
week's headline change *is* the delay-lengthening judgement and nothing else. The four-week
**residual** `s4` is driven mainly by `p_perm` (DRC) and by the publication cadence (Uganda).
That is the expected ordering: `u0` is dominated by the bulk of the delay distribution, `s4` by
its tail and by the permanent floor.

---

## 5. Results, and how they map to the reported quantities

| country | metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.867** (0.807–0.915) | 0.305 | 0.133 | 0.061 | 0.036 | **0.332** (0.209–0.427) |
| DRC | deaths | **0.908** (0.874–0.936) | 0.284 | 0.156 | 0.080 | 0.050 | **0.338** (0.253–0.411) |
| Uganda | cases | **0.997** (0.990–0.998) | 0.043 | 0.104 | 0.145 | 0.163 | **0.542** (0.388–0.652) |
| Uganda | deaths | **0.998** (0.991–0.998) | 0.040 | 0.098 | 0.139 | 0.164 | **0.557** (0.416–0.654) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual @ +4 |
|---|---|---|---|---|
| DRC cases | 35.2 % | 50.5 % | 61.7 % | 0.332 |
| DRC deaths | 31.3 % | 48.5 % | 62.8 % | 0.338 |
| Uganda cases | 4.3 % | 14.7 % | 45.6 % | 0.542 |
| Uganda deaths | 4.0 % | 13.8 % | 44.2 % | 0.557 |

**Reading the DRC numbers.** About **87 % of EW38's true cases** and **91 % of its true
deaths** were not in the report covering that week. This is *not* mostly permanent loss: for
cases, **35 % of the gap closes within one week** and **62 % within four**, leaving 0.332 of the
cohort still missing at +4. Deaths start slower (31.3 % in +1) but catch up and slightly
overtake by +4 (62.8 %) — the shape effect of the two-component model: the intra-CTE share,
though now only 40 % of deaths, reports fast, while the community share drags the first week.

The DRC case profile is still **front-loaded** (0.305, 0.133, 0.061, 0.036 — a steep 1–2-week
lab catch-up) but flatter than last week's (0.323, 0.130, 0.056, 0.033), which is exactly what a
lengthened `m` does. The DRC death profile is **flatter** again (0.284, 0.156, 0.080, 0.050),
reflecting the swab → burial-team → laboratory → consolidation chain. Uganda's profile is
**back-loaded** (0.043, 0.104, 0.145, 0.163 — rising with horizon), because it is dominated by
the *publication* cadence rather than by epidemiological delay: a static dashboard means
nothing arrives until it refreshes.

### Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes onset weeks. Under
week-on-week growth `G` of the true occurrence cohort,
`R_W = I_W * [ sum_k w_k / G^k + tail / G^5.5 ]` with `w_0 = 1 - u0`, `w_k = l_k`.
`R_W` is EW38's report-date total with the Sunday completed (471 cases, 223 deaths). `G` is
re-centred **[0.82, 1.10], central 0.94** (last run: [0.90, 1.16], central 1.02), because the
realised de-batched EW36 → EW37 ratios were **0.976 (cases) and 1.029 (deaths) — both inside
last run's interval, the first fully covered run of this series**, retiring the case-side
upward bias documented in five of the six preceding runs; because the EW38 report-date ratio of
0.824 on cases **overstates** the true decline given the testing contraction; and because WHO's
own 21-day comparison to 13 Sep is −6.1 % on cases and −14.7 % on deaths with North Kivu
+76.1 %.

| | G = 0.82 | G = 0.94 | G = 1.10 |
|---|---|---|---|
| DRC cases: true EW38 cohort | 425 | **569** | 744 |
| — in EW38's own report | 57 | **76** | 99 |
| — arriving late, +1…+4 | 228 | **304** | 398 |
| — still missing at +4 | 141 | **189** | 247 |
| DRC deaths: true EW38 cohort | 171 | **245** | 344 |
| — in EW38's own report | 16 | **23** | 32 |
| — arriving late, +1…+4 | 97 | **140** | 196 |
| — still missing at +4 | 58 | **83** | 116 |

Uganda's implied counts are ≈0 on a cohort that is almost certainly empty.

### Retrospective check of the 2026-09-15 forecast

* That run set `G ∈ [0.90, 1.16]`, central 1.02. The realised de-batched **EW36 → EW37 ratios
  are 0.976 (cases) and 1.029 (deaths) — BOTH INSIDE the interval**, the first fully covered
  run of this series, after five of six runs in which the case ratio exceeded the interval. The
  re-centring of `G` upward last run was correct; this run re-centres downward on the strength
  of EW38's flow and WHO's 21-day comparison.
* Its Sunday-completion convention predicted 587 cases / 296 deaths for EW37; realised
  **572 / 284** (errors +2.6 %, +4.2 %). Over five uses the convention's case errors are
  −2.8 %, 0.0 %, +0.4 %, −2.0 %, +2.6 % — essentially unbiased, with a mild over-prediction
  tendency on deaths.
* Its two `q` cuts are vindicated: a ninth dry week, both running-median bounds fell again, and
  no retrospective case or death appeared anywhere in EW38.
* Its two-component death model, introduced last run, earns its keep this week: the community
  share moved again (0.683 → 0.603) and the two channels moved in opposite directions
  (community −32.9 %, intra-CTE −5.1 %), which a single lognormal could not represent.

### Change versus 2026-09-15

| | `u0` 09-15 → 09-22 | `s4` 09-15 → 09-22 | within-+4 recovery |
|---|---|---|---|
| DRC cases | 0.851 → **0.867** (+0.016) | 0.309 → **0.332** (+0.023) | 63.7 % → 61.7 % |
| DRC deaths | 0.904 → **0.908** (+0.004) | 0.317 → **0.338** (+0.021) | 64.9 % → 62.8 % |
| Uganda cases | 0.997 → **0.997** (0.000) | 0.486 → **0.542** (+0.056) | 51.3 % → 45.6 % |
| Uganda deaths | 0.998 → **0.998** (0.000) | 0.501 → **0.557** (+0.056) | 49.8 % → 44.2 % |

**DRC completeness deteriorated this week on both metrics, and the deterioration is
concentrated in the delay rather than in the batch channel.** The batch channel is cleaner than
ever (ninth dry week, both bounds falling) and point-of-entry reporting improved, but the
laboratory that converts suspects into confirmed cases and bodies into confirmed deaths
contracted 26 % at rising positivity while the suspect flow held up. Uganda drifts further only
because its dashboard is another week staler.

---

## 6. Methodological and benchmark sources (web; **no current-outbreak figures taken from the web**)

Accessed/re-verified **2026-09-22** unless noted.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · preprint medRxiv 2025.08.19.25333998. **Re-verified directly this run.**
   Reverse-time-hazard nowcasting on right-truncated triangular matrices; conditional delay
   probability `1 − ĝ(x) = #{X ≤ x−1} / #{X ≤ x}`. Surges handled by "replacing the last data
   point … as the running median of the previous three data points" — the rule applied in
   §3.5. Also: cases with "excessively long reporting delays" are excluded as they distort the
   hazard, and a variable window `m` restricts estimation to recent stable reporting periods.
2. **Johnson K.E., Tang M.L., Tyszka E., Jones L., Nemcova B., Wolffram D., Ergas R., Reich N.G.,
   Funk S., Mellor J., Bracher J., Abbott S., "Baseline nowcasting methods for handling delays
   in epidemiological data", *Wellcome Open Research* 2026;10:614,
   doi:10.12688/wellcomeopenres.25027.2, PMID 41868477** (v2, 14 Feb 2026; v1 5 Nov 2025) —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. **CITATION UPGRADE THIS
   RUN**: the preprint/blog cited by previous runs of this series is now a peer-reviewed
   article, verified directly. Reporting triangle — "in wide format, where each reference time
   is a row and each reporting delay is a column, this data is known as the 'reporting
   triangle'"; right truncation — "recent events are systematically under-represented because
   reporting delays cause some portion of these events to not yet be present in the real-time
   surveillance data"; uncertainty quantified from "past nowcast errors compared to observed
   values as of the current nowcast date".
3. **Wolffram D., Abbott S., an der Heiden M., Funk S., Günther F., Hailer D. et al.,
   "Collaborative nowcasting of COVID-19 hospitalization incidences in Germany", *PLOS Comput
   Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** "The remaining uncertainty was generally underestimated"
   — the direct justification for the wide parameter priors here. Same-day values covered
   **50–60 %** of the ultimately reported hospitalizations, **~85 % were reached after 14 days**,
   and "even after 70 days, there were upward corrections of more than 3 %" — the empirical
   shape this model's front-loaded case profile and long `b_h` tail both reflect.
4. **Charniga K., Park S.W., Akhmetzhanov A.R. et al., "Best practices for estimating and
   reporting epidemiological delay distributions of infectious diseases", *PLoS Comput Biol*
   20(10):e1012520 (2024), doi:10.1371/journal.pcbi.1012520** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>. **Re-verified directly this run and
   load-bearing this week** (§4): right truncation means "not accounting for right truncation
   can lead to underestimating the mean delay" and causes "the observed forward distribution to
   be shorter than the true underlying distribution"; and on dynamical bias, "during the
   increasing phase of an epidemic, patients with short delays are overrepresented in the
   recent data, leading to underestimation of delay intervals", while "**when the epidemic is
   decreasing, patients with long delays are overrepresented in the recent data, leading to the
   overestimation of delay intervals**".
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/> ·
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Re-confirmed via
   indexed search this run** (the publisher page and the PubMed record both refuse automated
   fetch). **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to
   6.0 days; delay estimation accounts for the right-truncation of the data-generating process
   using survival-analysis techniques and reverse-time hazards; nowcasts failed "when the
   reported incidence abruptly changed over time" — a caution that applies directly to EW38.
   **The sole external anchor for the level of `m`** (§4).
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search, as in previous runs). Mean reporting delay declined
   **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in
   September 2018** — the basis for a long but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "**The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data
   point**", using "a non-parametric actuaries method that adapts survival analysis for use with
   right truncated Ebola weekly incidence data". The excluded point is precisely the quantity
   estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. The benchmark that 99 % of cases are
   reported within roughly six weeks in a strong European surveillance system — the reference
   point for `b_h`, explicitly relaxed to 50 days here (§3.5) because DRC's harmonisation
   cadence is 59 days overdue.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", *NEJM*
    2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
    completeness only.* The indexed statement "median time from an alert of onset of illness to
    official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could again **not** be
    verified directly (paywalled), so it is again **not** used to anchor `m`.
11. *Attempted and not used*: the Lancet Global Health safe-and-dignified-burial propensity-score
    analysis for eastern DRC 2018–19
    (<https://www.thelancet.com/journals/langlo/article/PIIS2214-109X(25)00220-7/fulltext>)
    was sought as an external anchor for the **community-death** delay component but returned
    HTTP 403 to automated fetch. **No figure from it is used**; `m_com` rests entirely on the
    in-repo INSP burial/swab pipeline evidence of §3.4.

No current-outbreak figure is taken from any of these. All DRC and Uganda counts, dates,
laboratory throughput, alert, point-of-entry, swab, burial and occupancy figures come from
`data/processed/` and `data/*-summaries/` as cited inline in §2–§3.

---

## 7. Main uncertainties

1. **No public reporting triangle.** DRC and Uganda publish report-date cumulative counts, not
   onset-by-delay matrices. The delay PMF is therefore *specified* from pipeline evidence and
   external benchmarks, not *estimated* from data. This is the dominant uncertainty and the
   reason the priors are wide. The one internal check available — the dry-week evidence and the
   running-median bounds — constrains only the batch channel `q`, which carries ~9 % of the mass.
2. **The central judgement of this run is not identified by the data.** The 19.5 % fall in
   reported cases is *some* mixture of a true decline and a pipeline slowdown, and the split is
   inferred, not measured. The sensitivity table shows that reverting `m_cases` alone returns
   `u0` to 0.851 — i.e. **the entire week-on-week change in the headline number is this one
   judgement**. If the decline is in fact wholly real and the testing contraction merely tracked
   falling demand, last week's figures would be closer to right. Two facts argue against that
   reading — positivity *rose* while testing fell, and validated suspects did not fall — but
   neither is decisive.
3. **Charniga's dynamical bias cuts the other way and is only crudely offset.** In a declining
   epidemic long delays are overrepresented in recent data, so a naive reading of this week's
   evidence overestimates the delay. The correction applied here is a judgemental damping of the
   `m` move (≈11 % instead of ≈26 %), not a formal adjustment.
4. **A report-date series cannot show backfill directly.** Late reports enter as part of a later
   week's increment, never as a revision to EW38. The nine-week dry run therefore bounds the
   *lumpy* channel only; it is **not** evidence that the routine delay is short.
5. **The Sunday completion.** EW38 is 6 of 7 days observed. The convention has erred −2.8 % …
   +2.6 % on cases historically, and it affects only the implied-count context (§5), not the
   published fractions.
6. **`p_perm` is not identified by this model.** It is a prior, drawn from the companion
   permanent-underreporting analysis' evidence base, and it sets the floor under `s4`. The
   sensitivity table shows it is the single largest driver of `s4` for DRC cases (±0.013).
7. **The unallocated-death block has gone dark.** It grew monotonically to 408 on 8 Sep and has
   not been published since. Its disappearance from the reports is treated here as opacity (a
   reason not to cut `q_deaths` hard), but it could equally mean it was quietly resolved — in
   which case `q_deaths` is too high.
8. **The 17 September validated-suspect surge is the single most consequential outlier.** It is
   read here as a queue (1 329 validated suspects, 66 confirmations, 201 referrals; Ituri 1 058
   → 232 the next day). If instead it is a data-entry artefact, the de-spiked comparison in §3.3
   is the right one and the case for lengthening `m` is correspondingly weaker.
9. **Ituri and North Kivu are moving in opposite directions.** A national-average delay PMF
   understates the spread between a slowing epicentre and an accelerating North Kivu; this is
   absorbed into a wider `s`, but a province-stratified nowcast remains the honest next step and
   is now the single most valuable model improvement available.
10. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty). Its
    dashboard has been static for 56 days and its status is *ended*. Its rows must not be pooled
    or averaged with DRC's, and its `still_unreported_+4` must **not** be read as a bridge to a
    permanent undercount (see §8).

---

## 8. Relation to the permanent undercount (the bridge, stated precisely)

`still_unreported_fraction` at `+4` — **DRC cases 0.332, DRC deaths 0.338** — is the share of
the **EW38 occurrence cohort** expected still to be missing four weeks after that week ended.
The permanent undercount is a **subset** of it: the part that never arrives at all. The
remainder arrives after +4 weeks (the harmonisation channel's long tail, `b_h` up to 50 days).

These are **not** the same quantity as the companion run
`forecasts/underreporting/2026-09-22_full.csv` (same anchor, 2026-09-19), which reports DRC
cases `underreporting_rate` **0.388** (90 % PI 0.245–0.532) and DRC deaths **0.178**
(0.092–0.306). Those are **outbreak-cumulative** quantities over the whole epidemic to the
anchor date; the figures here are **single-week-cohort** quantities. They must not be
differenced, averaged or ranked against each other. That the cumulative case undercount (0.388)
exceeds this week's four-week residual (0.332) is consistent — the cumulative figure carries the
much worse early-outbreak months — and that the cumulative death undercount (0.178) is *below*
this week's death residual (0.338) is also consistent, since the recent death cohort has had far
less time to consolidate than the outbreak average: the *level* of the residual is a timing
statement about a seven-day-old cohort, not an ascertainment statement about the outbreak.

**Uganda is the exception and must not be read as a bridge at all.** Its `+4` residuals (0.542
cases, 0.557 deaths) are dominated by a 56-day publication gap on an outbreak that is over, not
by ascertainment failure. The companion run's Uganda figures (cases `underreporting_rate` 0.082,
deaths 0.339, anchor 2026-09-06) describe the **closed cumulative totals** of a finished episode
and are unrelated to the conditional re-introduction question answered here.

---

## 9. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 ×
  `late_report_fraction` + 4 × `still_unreported_fraction`); header matches the specification
  and the 2026-09-15 file exactly (verified by string comparison: `HEADERS IDENTICAL`).
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row — checked inside the script **and** again
  by an independent reader of the written CSV (`INDEPENDENT CHECK problems: 0`).
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold to **≤1e-9**;
  `still_unreported` non-increasing in k for all four blocks.
* `horizon` is `0` for and only for `unreported_this_week`, `+1`…`+4` for the other two.
* `forecast_date` 2026-09-22, `current_week_ending` 2026-09-20, `anchor_date` **2026-09-19**
  (DRC) / 2026-07-28 (Uganda); horizon week-endings 2026-09-27 / 10-04 / 10-11 / 10-18 on every
  row (checked programmatically).
* The day's laboratory positive count equals the day's case increment on **all six** observed
  EW38 days (`selfcheck_lab()` → `ALL SIX DAYS AGREE`).
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the two unverifiable items (refs 10 and 11)
  explicitly dropped rather than used.
* Script self-check output: `problems: 0`.
