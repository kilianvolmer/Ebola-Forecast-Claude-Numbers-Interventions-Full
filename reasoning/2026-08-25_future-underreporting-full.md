# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-08-25 · **current_week_ending** 2026-08-23 (epi week 34, Mon 17 Aug – Sun 23 Aug 2026)
**anchor_date** DRC **2026-08-22** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-08-25_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-08-25_nowcast_delay_model.py` (numpy seed 20260825)
**Prior runs compared against** `forecasts/future_underreporting/2026-08-18_full.csv`,
`2026-08-11_full.csv`, `2026-08-04_full.csv`, `2026-07-28_full.csv` and
`reasoning/2026-08-18_future-underreporting-full.md` (used as a prior, not copied)

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly
occurred in epi week 34 (17 – 23 Aug 2026), what share was missing from that week's report
and what share arrives as **late reports** in each of the following four weeks. It is **not**
a four-week count forecast, and it is **distinct from the permanent undercount** (cases/deaths
never captured), estimated separately in `forecasts/underreporting/`. The only bridge between
the two is `still_unreported_fraction` at horizon `+4` — the residual expected still to be
missing after four weeks, of which the permanent undercount is a subset.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: **2026-08-22**`; INSP SitRep N°0100 (data of 22 Aug) records 55 new confirmed cases and 36 confirmed deaths and states the outbreak remains active across Ituri, North Kivu and Haut-Uélé; six affected provinces, 55 health zones |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026; the 42-day countdown completed on 2 Aug** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. WHO's report of **16 Aug 2026** records **31 consecutive days without a new confirmed case** since the last patient's discharge on 16 Jul, with all identified contacts through follow-up and no further cases; Uganda is retained by WHO only as a country "at particularly high risk of importation" |
| France | **excluded** | Single **imported** case, no local transmission (ALIMA physician, notified 24 Jun, discharged 4 Jul); `spread_summary.json` `status: ended`, `last_confirmed_case_date: 2026-06-24` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt); `last_confirmed_case_date: null`, one report-history entry only, and absent from WHO's country summary table |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of
the inclusion rule ("active/ongoing reported transmission") Uganda would now be excluded
outright: its 42 days elapsed on 2 Aug, its dashboard has not refreshed for **28 days**, and
no Ugandan source has been added to the repository since 28 Jul. It is retained because the
standing task scope names it and to keep the series comparable across runs, but **its EW34
true cohort is almost certainly zero** and its implied late counts are ≈0. Its figures answer
a strictly conditional question: *if* a case or death had truly occurred in Uganda in EW34
(a re-introduction), what share would be missing from that week's Ugandan reporting and how
fast would it fill in? Readers wanting an active-transmission-only answer should use the DRC
rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-08-22**.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-08-20`, cases `5375`, deaths `2557`), with INSP fallbacks scraped for
  **2026-08-22** (SitRep **n°100**, <https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/>),
  **2026-08-21** (n°99), **2026-08-18** (n°96), **2026-08-16** (n°94), plus the older gap
  fallbacks (n°92, n°91, n°90, n°84, n°83, n°71, n°68, n°61, n°59).
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` (the 2026-07-21 and 2026-07-28 snapshots are **identical in all
  15 fields** except `total_persons_tested`, 2 482 → 3 525) and `..._metadata.json`
  (`dashboard_as_of_date: 2026-07-28`, `dashboard_updated_relative: "**Updated 28 days
  ago**"`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**,
  i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`,
`report_history` running through **2026-08-23** (INSP N°0100, data of 22 Aug). **New this
run:** the repository now contains **WHO AFRO's weekly External Situation Report 14 and an
Africa CDC brief, both with data as of 16 Aug 2026** (`report_history` entries
`2026-08-16_afro_who_reports.pdf` and `2026-08-16_bundibugyo_sitrep.pdf`). Last run had no
WHO source newer than 2 Aug and no Africa CDC brief newer than 10 Aug, so EW33 was
INSP-only; EW33 now has an authoritative cross-check. **EW34 itself is again INSP-only.**

### 2.1 Three data-quality repairs applied to the anchor series (documented, not silent)

1. **Deaths and "recovered" are transposed by the scraper on 2026-08-12, -13, -14, -18 and
   -21.** The raw CSV carries deaths 634 / 749 / 777 / *(blank)* / 2 606 and "recovered"
   2 184 / 2 214 / 2 272 / 2 476 / 5 458. The second series is the death series: it
   interpolates monotonically between the confirmed deaths of 11 Aug (2 128) and 22 Aug
   (2 642), whereas 634 < 2 128 would be a regression. On 2026-08-21 the transposition also
   swallows the case value (5 458 sits in the "recovered" column and 2 606 — the deaths — in
   the case column). Confirmed independently by `spread_summary.json`, which attaches the
   SitRep numbers N°090…N°099 to the reporting days 12…21 Aug.
2. **2026-08-16 carries no death value.** **WHO's weekly External Situation Report 14, data
   as of 16 Aug 2026** (`spread_summary.json`) supplies **2 378** confirmed deaths against
   **5 021** confirmed cases. WHO is the more authoritative source on a matching date, and
   its case figure agrees exactly with the CSV. *This single substitution makes every EW34
   day reconcile exactly* (§2.2), which is itself the check that the repair is right.
3. **2026-08-22 carries no case value.** The fallback scraped 2 642 (the deaths) into the
   case column and 1 200 (recovered) into the recovered column; the case cumulative is
   reconstructed as 5 458 (21 Aug) + the **55 new confirmations announced by INSP SitRep
   N°0100** (`spread_summary.json`) = **5 513**.

The 2026-08-06 row (`5, 53, 3, 4, , 2`) is again "last 24 h" quantities scraped into
cumulative columns; the 05–08 Aug block repairs are carried over unchanged from the
2026-08-18 run (Africa CDC brief No. 80 for 5 Aug → 4 053 / 1 851; INSP N°084 for 6 Aug →
4 120 / 1 887; N°085 for 7 Aug → 4 209 / 1 916; N°086 / Africa CDC No. 83 for 8 Aug →
4 294 / 1 960).

### 2.2 The anchor row's label equals its data date, verified day by day

`report_history` pairs `date_report 2026-08-23` with `file_name 2026-08-22_INSP_report.pdf`
(INSP publishing on D+1), and every EW34 day's **announced** new confirmations and deaths
reconcile with the cumulative differences of the corrected series:

| data date | SitRep | announced new cases | Δ cum. cases | announced new deaths | Δ cum. deaths |
|---|---|---|---|---|---|
| 2026-08-16 | N°094 | 76 | — *(5 021)* | 53 | — *(2 378, WHO ESR 14)* |
| 2026-08-17 | N°095 | 84 | **+84** ✓ | 42 | **+42** ✓ |
| 2026-08-18 | N°096 | 103 | **+103** ✓ | 56 | **+56** ✓ |
| 2026-08-19 | N°097 | 81 | **+82** *(+1 retrospective, §3.2)* | 40 | **+40** ✓ |
| 2026-08-20 | N°098 | 85 | **+85** ✓ | 41 | **+41** ✓ |
| 2026-08-21 | N°099 | 83 | **+83** ✓ | 49 | **+49** ✓ |
| 2026-08-22 | N°0100 | 55 | *(cum. reconstructed)* | 36 | **+36** ✓ |

**EW34 is therefore 6 of 7 days observed (17–22 Aug)** — the same convention as last run.
The *fractions* are unaffected (they are defined against EW34's own report of Sun 23 Aug),
but the implied counts rest on a one-day completion.

### 2.3 The corrected daily national series used throughout

| data date | cum. cases | cum. deaths | Δ cases | Δ deaths | source of the value |
|---|---|---|---|---|---|
| 2026-08-09 | 4 381 | 2 011 | | | INSP N°087 (CSV) |
| 2026-08-16 | 5 021 | **2 378** | +640 (wk) | +367 (wk) | CSV cases / **WHO ESR 14** deaths |
| **2026-08-17** | 5 105 | 2 420 | +84 | +42 | INSP N°095 |
| **2026-08-18** | 5 208 | 2 476 | +103 | +56 | INSP N°096 (deaths from transposed col.) |
| **2026-08-19** | 5 290 | 2 516 | +82 *(81 announced)* | +40 | INSP N°097 |
| **2026-08-20** | 5 375 | 2 557 | +85 | +41 | INSP N°098 (CSV / GitHub) |
| **2026-08-21** | 5 458 | 2 606 | +83 | +49 | INSP N°099 (both from transposed cols.) |
| **2026-08-22** | **5 513** | **2 642** | +55 | +36 | INSP N°0100 (cases reconstructed) |

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — the flow has turned back DOWN

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch (cases / deaths) | de-batched cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | **272 / 174** (WHO ESR 11) | 567 | 296 |
| 2026-08-02 (EW31) | 7 | **+540** | **+270** | 5 / 31 (INSP) | 535 | 239 |
| 2026-08-09 (EW32) | 7 | **+579** | **+304** | ≈0 / ≈36 | 579 | 268 |
| 2026-08-16 (EW33) | 7 | **+640** | **+367** | +1 / +3 | 639 | 364 |
| **2026-08-23 (EW34)** | **6 of 7 (17–22 Aug)** | **+492** *(partial)* | **+264** *(partial)* | **+1 / 0** | 491 | 264 |

Completing EW34's missing Sunday two ways: ×7/6 gives **574 cases / 308 deaths**; using the
mean Sunday share of the three preceding full weeks (cases 0.123 = mean of 54/540, 87/579,
76/640; deaths 0.166 = mean of 50/270, 51/304, 53/367) gives **561 / 316**. Take **565 cases
and 312 deaths**.

That is **−11.7 % on cases and −15.0 % on deaths against EW33** — the report-date flow now
runs 540 → 579 → 640 → ≈565 cases and 270 → 304 → 367 → ≈312 deaths. **The flow has reversed
direction for the third consecutive week**, which is itself the most important methodological
fact of this run (§4, §7.4).

Two independent corroborations that EW33 was the peak of the report-date flow, not EW34:

* **WHO ESR 14 (data 16 Aug)** puts the most recent 21 days (27 Jul – 16 Aug) at **1 759
  confirmed cases and 941 confirmed deaths, +121 cases (+7.4 %) and +25 deaths (+2.7 %)** on
  the preceding 21 days — deceleration already visible at the 21-day scale — and credits
  **Ituri** with **1 356 cases (−68, −4.8 %) and 671 deaths (−97, −12.6 %)** over the same
  window, i.e. the epicentre was already shrinking.
* WHO nonetheless judges on 16 Aug that the outbreak **"has not yet entered a clear declining
  phase"**, its seven-day moving average having exceeded **90 confirmed cases per day** over
  the first 95 days, and the crude case-fatality ratio rising 45.9 % → **47.4 %**.

The growth parameter for the implied-count arithmetic is therefore cut to
`G ∈ [0.78, 1.02]`, central **0.88** (from 0.98–1.22, central 1.10). The upper bound is kept
above 1.0 because the anchor day is itself degraded (§3.3) and a dump could still land.

*Retrospective check of last run's volume call:* the 2026-08-18 run extrapolated EW33 at
**658 cases / 366 deaths**; the realised figures are **640 / 367** — cases over-read by
2.8 %, deaths exact. That is a large improvement on the previous week's 11 % under-read and
vindicates the 6-of-7-day anchor convention. The **direction** call (G raised to 1.10) was
again wrong.

### 3.2 The batch channel is now dry for a FIFTH consecutive week

Every documented retrospective movement inside EW34:

* **19 Aug (N°097)** — "the harmonisation of data with **Tshopo** province raised that
  province's cumulative confirmed cases from **14 to 15** through the addition of **one
  retrospective case**" (no date given for the case), which lands at Makiso-Kisangani
  (5 → 6 cumulative). This is the whole of EW34's labelled batch: **+1 case, 0 deaths**,
  and it is exactly the +1 discrepancy between the 81 announced and the +82 cumulative
  movement on 19 Aug (§2.2).
* **Allocation, not counting** — the Ituri health-zone tables carry treatment-centre deaths
  still "**to be allocated**" by health zone: 130 (15 Aug) → **187** (19 Aug) → **206**
  (20 Aug) → **223** (21 Aug) → **233** (22 Aug). These deaths *are* in the national totals;
  this is a geographic-attribution backlog, **excluded** from `q`. It is nevertheless the
  fastest-growing database-divergence signal in the outbreak (+103 in seven days, against
  +46 in the three days of EW33).

Batch shares of a week's reports:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = **0.009** | 31/270 = **0.115** |
| EW32 alone | ≈0/579 = **0.000** | ≈36/304 = **0.118** |
| EW33 alone | 1/640 = **0.002** | 3/367 = **0.008** |
| EW34 alone (partial) | 1/492 = **0.002** | 0/264 = **0.000** |
| EW30–34 pooled | 279/3 090 = **0.090** | 244/1 675 = **0.146** |
| EW31–34 pooled *(post-dump)* | 7/2 251 = **0.003** | 70/1 205 = **0.058** |

**Nowcast-It running-median check** (ref 1: replace the last data point by the running median
of the previous three; the excess is an *upper bound* on the implied batch):

| week | daily case excesses | Σ | share | daily death excesses | Σ | share |
|---|---|---|---|---|---|---|
| EW33 (10–15 Aug) | 0, 32, 12, 0, 17, 3 | 64 | 0.113 | 6, 17, 5, 0, 2, 0 | 30 | 0.096 |
| **EW34 (17–22 Aug)** | 0, **19**, 0, 1, 0, **0** | **20** | **0.041** | 0, 3, 0, 0, **8**, 0 | **11** | **0.042** |

The bound has more than halved for cases and more than halved for deaths. The one non-trivial
case excess (18 Aug, +19) coincides with **alert volume rising 72.4 % in two days, from 1 067
on 16 Aug to 1 840 on 18 Aug**, of which 388 of 389 validated suspects (99.7 %) were
investigated — a surveillance surge, not a database dump. The 21 Aug death excess (+8)
coincides with 93 death alerts received in Ituri (13 carried over) and 60 bodies swabbed —
again field activity, not backfill.

Net: **`q_cases ~ U(0.05, 0.18)`** (central 0.115, from 0.145) and
**`q_deaths ~ U(0.09, 0.24)`** (central 0.165, from 0.195).

**The channel is now 31 days overdue.** The last full provincial harmonisation was 22 Jul
(cases 2 536 → 2 905, deaths 1 033 → 1 269) against an observed cadence of 17–19 days
(16 Jun → ~5 Jul → 22 Jul). What has appeared instead, without interruption, is a stream of
small *labelled* reconciliations: 25 Jul Wamba +1 case; 26 Jul Katwa −2 deaths; 27 Jul North
Kivu +11 deaths; 30 Jul Haut-Uélé +7 deaths; 2 Aug North Kivu +9 retrospective deaths and
Haut-Uélé +4; 12 Aug Haut-Uélé −2 cases / +3 deaths; 15 Aug Makiso +1 case; 19 Aug Tshopo +1
case. The harmonisation-delay support is shifted marginally earlier — **U(6, 33) days** from
occurrence (from U(7, 34)) — and kept wide, because if the mechanism has genuinely been
replaced the lumpy channel may never fire again at 2018-19 scale.

### 3.3 Onset-vs-report gap: the periphery came back, the epicentre wobbled on the anchor day

This is the mirror image of EW33, where a fast epicentre faced a dark periphery.

**Faster (accelerants — dominated by the periphery this week):**

* **Tshopo resumed transmitting.** After sending no alert data at all on 13, 14 and 15 Aug
  ("Tshopo remains non-reporting"), it filed **49 alerts on 17 Aug** (4 validated, all
  investigated) and **111 on 18 Aug** (+126 %, 11 validated, all investigated), and held
  contact follow-up at **100 %** on 17, 19, 20 and 22 Aug (99.2 % on 21).
* **Bas-Uélé, which had transmitted nothing since becoming the sixth affected province on
  12 Aug, now files alerts daily** (3 on 17 Aug, 5 on 18, 6 on 19, 5 on 20, 2 on 21, 6 on 22)
  and lifted contact follow-up from **18.6 %** (17 Aug, 35/188) to **59.5 %** (19 and 20 Aug),
  51.3 % (21) and 53.4 % (22).
* **South Kivu resumed on 17 Aug** (10 alerts, 5 validated and all investigated) after
  transmitting nothing for 16 Aug.
* **Point-of-entry activation recovered**: 76.7 % (17 Aug) → **92.1 %** (18) → **98.7 %** (19)
  → 100 % in Ituri, North Kivu and South Kivu (20) → **98.1 %** (21), with Ituri filing 59 of
  60 site reports (98.3 %) on 19 Aug and 98.6 % of 303 830 and 318 703 travellers screened on
  20 and 21 Aug.
* **Alert verification and investigation rebounded across the week**: 88.9 % verified /
  99.7 % of validated suspects investigated (18 Aug), 84.4 % / 79.4 % (20 Aug), 89.9 % /
  **100 %** (21 Aug), **95.3 %** / 93.4 % (22 Aug).
* **Ituri's test positivity fell sharply on stable throughput** — **30.9 %** (15 Aug) →
  **18.1 %** (17 Aug, 52/287) → 26.7 % (18 Aug, 82/307) → 21.1 % (19 Aug, 56/265) →
  **18.3 %** (20 Aug, 63/344). Falling positivity on stable-to-rising throughput is the first
  sign in this outbreak that the epicentre's testing denominator has caught up with
  incidence.

**Slower (drags):**

* **17 August was the weakest investigation day of the whole period**: of 1 654 alerts only
  1 239 (74.9 %) were verified, 394 (31.8 %) validated as suspected cases and only **291
  (73.9 %)** of those investigated — with 726 of the alerts arising in Ituri alone.
* **The anchor day itself (22 Aug) is materially degraded — new this week, and inside the
  epicentre.** *Eight of Ituri's health zones did not transmit their contact-follow-up data*,
  so the province's contacts to follow fell from **13 629 to 6 940** (−49 %) and the national
  denominator from **23 492 to 17 127** (−27 %); alert volume fell from **1 656 to 1 164**
  (−30 %); only **36.0 % of the strategic points of entry and control were functional
  nationally (9 of 25)**, with reporting completeness of 45 % in Haut-Uélé (5/11), 55.5 % in
  South Kivu (5/9), 77.3 % in Tshopo (17/22) and 42.1 % in Bas-Uélé (8/19). The day's
  confirmations fell to **55** (Ituri 35), the lowest daily figure in weeks. **Part of that
  fall is a reporting artefact, not epidemiology** — this is precisely the right-truncation
  the estimate is about.
* **Haut-Uélé remains the weakest reporting province**: contact follow-up 64.3 % (17 Aug) →
  59.1 % (18) → **56.6 %** (19) → 61.6 % (20) → 65.2 % (21) → 77.9 % (22); **no alert data at
  all for 19 Aug**, so the national alert table covered only five provinces; absent from the
  point-of-entry table on 20 and 21 Aug; three health zones (Boma Mangbetu, Gombari, Rungu)
  transmitted no infection-prevention data on 17 Aug; and **five of its points of control were
  on strike for want of remuneration** on 22 Aug, after six had been struck out on 17–18 Aug.
* **Infection-prevention reporting is contracting**: only 9 of Ituri's 14 health zones
  reported on 16, 17 and 18 Aug; only 7 of North Kivu's 12 on 17 and 22 Aug and 6 of 12 on
  18 Aug, with five zones (Vuhovi, Kalunguta, Masereka, Lubero, Goma) transmitting nothing on
  20 Aug. Community-feedback reporting covered only **8 of Ituri's 28 affected health zones
  and 2 of North Kivu's** for 17 Aug (19 %, against 23 % in the preceding period). The
  security pillar received no data from North Kivu, Ituri, Haut-Uélé or Tshopo for 18 Aug.
* **Ring infection-prevention remains collapsed in the epicentre**: Ituri opened **21 of 97**
  expected rings (21.6 %) on 16 Aug, **19 of 70** (27.1 %) on 19 Aug and **17 of 52** (32.7 %)
  on 20 Aug, with "**addresses that could not be found**", insecurity, insufficient teams and
  an input stockout at Mandima (22 Aug) among the stated reasons. Un-locatable cases are the
  ones whose contacts, and therefore whose secondary cases, report late or not at all.
* **Positivity in the newest foci is extreme**: Haut-Uélé **53.3 %** (18 Aug, 8/15), 23.3 %
  (19 Aug, 7/30), **31.2 %** (20 Aug, 5/16); Bas-Uélé **50.0 %** (18 Aug, 1/2). The provinces
  that just started reporting are testing almost nobody who is not already very likely
  positive.
* **Contact tracing is far less complete than the follow-up rate suggests.** Africa CDC's
  standing caution (12–13 Aug, repeated 16 Aug) is that each confirmed case has about **eight
  contacts listed against a target of 40–60**, so against an expected 78 000–118 000 contacts
  the actual tracing rate is **17.7–26.5 %** of the expected level. WHO adds on 16 Aug that
  contacts under follow-up rose from 16 183 (9 Aug) to **19 630 (+21.3 %)** while only 82.2 %
  were seen, below its **95 %** operational target.
* **WHO's own laboratory caveat (16 Aug)**: "operational gaps persisted in **specimen
  transport, the timely return of results, laboratory reporting and data integration**".
* **Internal inconsistencies persist** — INSP's text of 17 Aug describes the same
  contact-follow-up rates as both above and below the 85 % threshold in different sections of
  the same report, and the 21 Aug key-indicator box gives 84.7 % against 84.4 % in the table.

Net for the **case** cohort: the epicentre indicators are **flat** for a third week
(investigation of validated suspects averaged 89.3 % across EW34 against 89.0 % across EW33;
contact follow-up 84.1 % against 83.8 %; laboratory throughput ≈420–490 samples/day against
376–516), while the extreme province-level bimodality of EW33 has **partly resolved**. So `m`
**holds** and `s` **narrows slightly**.

### 3.4 Deaths: attribution still runs behind confirmation, on essentially unchanged terms

* Community share of confirmed deaths in EW34: **29/42 (69.0 %)** on 17 Aug, **35/56
  (62.5 %)** on 18, **23/40 (57.5 %)** on 19, **18/41 (43.9 %)** on 20, **27/49 (55.1 %)** on
  21, **23/36 (63.9 %)** on 22 — pooled **155/264 = 58.7 %**, against 58.2 % in EW33 and
  67–71 % in EW32. **WHO's report of 16 Aug is the authority on the level**: over the previous
  six weeks an average of about **162 community deaths and 98 treatment-facility deaths per
  week**, community deaths **≈60 %** of all confirmed deaths, which WHO reads as "persistent
  challenges in early case detection, referral and access to designated treatment facilities".
* **Post-mortem swab coverage remains incomplete and is being actively obstructed.** Ituri:
  **58 of 85** death alerts swabbed on 17 Aug (68.2 %) with 15 failures and 73 safe burials;
  **45 of 82** on 20 Aug (54.9 %) with 15 swab failures; **60 of 76** taken in charge on
  21 Aug (78.9 %) with 16 failures and 72 of 93 burials (77.4 %); **12 swab failures** on
  22 Aug. North Kivu swabbed all 44 of its death alerts on 20 Aug (100 %) but a resistance
  prevented swabbing at Kalau (Beni) on 21 Aug. Bas-Uélé's single death alert at Likati
  produced **neither swab nor burial** because of family opposition (19 Aug), and the Buta
  body was removed by relatives (17 Aug). Ituri families are recorded refusing post-mortem
  swabs on bodies **held in morgues**.
* **Burial and swab teams are being attacked**: a burial vehicle was stoned at Mungamba
  (Komanda) on 19 Aug and the team continued under FARDC escort; a North Kivu team was
  attacked at Kasanga Tuha on 19 Aug leaving several injured and one probable death; teams
  were driven off with machetes at Rwampara on 21 Aug and Kilo on 22 Aug.
* **Crude case fatality is still rising** (45.9 % → **47.4 %** at 16 Aug, WHO ESR 14), with
  North Kivu at **70.5 %** against Ituri's 44.1 % — the province supplies 16.7 % of the
  21-day cases but 24.0 % of the deaths. Very high provincial CFR is the signature of very
  late detection, i.e. of a *case* denominator problem, not of a death delay.

For the majority still detected post-mortem, onset → ascertainment ≈ onset → death (WHO's
**median 8 days**, with almost half of deaths inside the first week of illness) **plus** a
post-mortem swab, laboratory confirmation and national consolidation. Nothing in EW34 moves
that: the community share, the swab coverage and the obstruction pattern are all within a
point or two of EW33. `m_deaths` **holds**; `s_deaths` narrows only marginally.

### 3.5 Both institutions still flag the recent data as incomplete

INSP's standing footnotes are unchanged: figures are "liable to change after harmonisation of
data across the levels of the health pyramid", the data are "updated following the continuous
DHIS2 cleaning, reclassification and harmonisation process", suspected community deaths are
"under in-depth investigation for possible reclassification", and the fluctuations of the
epidemic curve "must be interpreted with caution because of **notification delays and the
progressive consolidation of the data**", with the most recent period of the symptom-onset
curve explicitly flagged as potentially incomplete. WHO "again shades the most recent
epidemiological week of its curve as incomplete because of reporting delays". The last
measured onset-date completeness remains **3 066 of 3 874 = 79.1 %** (data of 3 Aug); no more
recent figure exists in the repository.

**One cross-source reconciliation caveat worth recording.** WHO ESR 14 states its "last
7 days" as **564 confirmed cases and 314 confirmed deaths** with data as of 16 Aug. Those are
exactly INSP's report-date increments for **9 → 15 Aug** (4 381 → 4 945 and 2 011 → 2 325),
not for 10 → 16 Aug (640 / 367). WHO's weekly window therefore closes one day before its
stated as-of date. Its **cumulative** figures (5 021 / 2 378) do align with the 16 Aug
reporting day and are used as such (§2.1); its 7-day increment is **not** used for the weekly
table.

### 3.6 Uganda: what changed since the 2026-08-18 run

* **The dashboard is now 28 days stale.** `dashboard_as_of_date` is still **2026-07-28** and
  `dashboard_updated_relative` reads "**Updated 28 days ago**" (21 days last week). The
  Ugandan anchor is **26 days before** the current week-ending, against 19 days last week.
* **No new Ugandan surveillance source entered the repository this week.** The only Ugandan
  content is WHO's report of 16 Aug: **31 consecutive days without a new confirmed case**
  since the last patient's discharge on 16 Jul, all contacts through follow-up, and the risk
  of cross-border reintroduction still elevated.
* **Detection capability is documented as maintained**, which is why Uganda's `m` is held: a
  Ugandan team joined the case-management evaluation at the Kitatumba treatment centre
  (Butembo) on 16, 17 and 18 Aug; WHO reiterates on 16 Aug that screening was reinforced at
  Ugandan airports, high-risk border crossings, ports and internal transit routes; and on
  14–15 Aug WHO, Africa CDC and CEMAC convened a meeting in Bangui at which Uganda, DRC, CAR,
  Republic of Congo and South Sudan identified priority risk corridors and drafted a
  multi-country cross-border framework.
* **Reintroduction pressure remains high**: DRC's outbreak now spans six provinces and 55
  health zones, WHO flags the Kisangani transport hub in particular, and 246 466–318 703
  travellers a day pass DRC's monitored crossings.

Net: only the **publication cadence** changes — `pub` widened from U(0, 14) to
**U(0, 17) days**.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference
(symptom-onset) week and columns = reporting delay, and the delay PMF is applied to the
right-truncated most recent row (§6, refs 1–3, 7). Because DRC and Uganda publish
**report-date cumulative counts** and no public reporting triangle, the delay PMF is specified
**parametrically** from §3 plus published EVD and nowcasting benchmarks (§6) and propagated by
Monte Carlo over parameter uncertainty (200 000 draws in 400 parameter replicates; `numpy`
seed 20260825).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW34):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 17) -> dashboard publication cadence (static for 28 days)
```

Present in EW34's report iff `j + D ≤ 6` (the report of Sun 23 Aug); present by the end of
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
| DRC cases | U(4.6, 8.0) | U(0.66, 1.00) | U(0.05, 0.18) | U(6, 33) | U(0.13, 0.38) | — |
| DRC deaths | U(6.6, 11.0) | U(0.78, 1.10) | U(0.09, 0.24) | U(6, 33) | U(0.09, 0.29) | — |
| Uganda cases | U(6.5, 16.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 17) |
| Uganda deaths | U(8.5, 18.0) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 17) |

**Changes from the 2026-08-18 run, and why**

| parameter | 2026-08-18 | 2026-08-25 | reason |
|---|---|---|---|
| DRC `m` (both) | 4.6–8.0 / 6.6–11.0 | **unchanged** | first non-reversal in four runs. Epicentre indicators flat for a third week (investigation of validated suspects 89.3 % vs 89.0 %; contact follow-up 84.1 % vs 83.8 %; throughput ≈420–490 vs 376–516/day). Death channel unchanged (community share 58.7 % vs 58.2 %; swab coverage 55–79 %). Ref 8 (Charniga et al. 2024) additionally warns that in a **decreasing** phase long delays are over-represented in recent data, so the 22 Aug slowdown must **not** be read as a lengthening |
| DRC `s` (both) | 0.68–1.02 / 0.80–1.12 | **0.66–1.00 / 0.78–1.10** | EW33's province-level bimodality partly resolved: Tshopo reported again from 17 Aug (49 then 111 alerts; follow-up 100 %), Bas-Uélé now files alerts daily and lifted follow-up 18.6 % → 51–60 %, South Kivu resumed 17 Aug, PoE activation 76.7 % → ~98 %. Narrowed only slightly because new partial reporting appeared *inside* Ituri on the anchor day and Haut-Uélé lost five points of control to a pay strike |
| DRC `q` | 0.07–0.22 / 0.11–0.28 | **0.05–0.18 / 0.09–0.24** | fifth consecutive dry week; EW34's documented batch is **+1 case / 0 deaths** (19 Aug Tshopo); pooled EW31–34 shares 0.003 (cases) and 0.058 (deaths); Nowcast-It running-median upper bound collapsed from 0.113/0.096 to **0.041/0.042** |
| harm. delay | U(7, 34) | **U(6, 33)** | 31 days now since the 22 Jul dump against a 17–19-day cadence. Kept wide because the mechanism may have been replaced rather than merely postponed |
| DRC cases `p_perm` | U(0.14, 0.40) | **U(0.13, 0.38)** | Ituri positivity FELL 30.9 % → 18.1/26.7/21.1/18.3 % on stable throughput (first denominator catch-up of the outbreak) and three dark provinces resumed. Against: Ituri rings 21.6–32.7 % with un-locatable addresses, Africa CDC's 17.7–26.5 % contact-tracing completeness, Haut-Uélé positivity 53.3 % |
| DRC deaths `p_perm` | U(0.09, 0.30) | **U(0.09, 0.29)** | essentially unchanged; WHO's ≈60 % community-death share over six weeks, 12–16 swab failures a day in Ituri, teams attacked at Mungamba, Kasanga Tuha, Rwampara and Kilo |
| Uganda `pub` | U(0, 14) | **U(0, 17)** | dashboard static for 28 days; no Ugandan surveillance source since 28 Jul |
| Uganda `m`, `q`, `p_perm` | — | **unchanged** | detection capability documented as maintained (Kitatumba evaluation 16–18 Aug; Bangui cross-border framework 14–15 Aug; reinforced PoE screening) |
| growth `G` (implied counts only) | 0.98–1.22, central 1.10 | **0.78–1.02, central 0.88** | de-batched report-date flow 535 → 579 → 639 → ≈564 cases and 239 → 268 → 364 → ≈312 deaths; WHO's 21-day Ituri window already −4.8 % cases / −12.6 % deaths |
| implied-count `R_W` | observed full-week EW33 (658/366) | **observed full-week EW34 (565/312)** | 492/264 over six observed days, completed with the mean Sunday share of the three preceding full weeks and cross-checked by ×7/6 |

**Anchoring of `m`.** With m = 6.3 and s = 0.83 the DRC case delay has mean 6.3·e^{0.345} =
**8.9 days**; with m = 8.8 and s = 0.94 the death delay has mean **13.7 days**. These straddle
the North Kivu 2018–19 benchmark **mean 11.6 days (95 % CI 11.3–11.9)** (ref 4), cases faster
(decentralised laboratories, ≈420–490 samples analysed nationally per day) and deaths slower
(post-mortem-dominated ascertainment on WHO's 8-day onset→death median). The *shape* — a long,
shrinking tail — follows ref 5 (mean delay fell **81.1 %, from 17.4 to 3.3 weeks**, over the
first five months of the 2018–19 epidemic); this outbreak is ~15 weeks old. Ref 3 is the scale
check from a **well-functioning** system: German COVID-19 hospitalisation nowcasting had
same-day completeness of only **50–60 %**, "around **85 % were reached after 14 days**", and
"even after 70 days, there were **upward corrections of more than 3 %**" — measured from
*hospitalisation*, not *symptom onset*, so an onset-week completeness of ~13 % for eastern DRC
is of a plausible order. Ref 11 is the corresponding check for **deaths**: only **17.8 % of
COVID-19 deaths were reported without delay or the day after, while 40.5 % were reported more
than 30 days late**. **New this run, ref 12** (Günther et al. 2021) is the direct warrant for
*holding* `m` rather than chasing weekly indicator noise while keeping the intervals wide: its
median reporting delay moved from **5 days in week 10 to 8 days in week 14** and "ignoring such
changes can severely bias the predicted number of disease onsets" — a ±3-day drift over a
month is exactly the range spanned by the `m` prior, and it also documents a **weekday effect
on reported case numbers**, which is why the 22 Aug (Saturday) figure of 55 confirmations is
treated as partly an artefact rather than as a level shift. *Not used:* the NEJM 6.0-day
median alert→confirmed-report figure (ref 6) remains paywalled and unverifiable.

**`p_perm` is not the object of this estimate.** It enters only so that
`still_unreported_+4` is a proper bridge, and is given a wide prior on independent in-repo
evidence that permanent loss for a *current-week* cohort is material: Haut-Uélé positivity
53.3 % and Bas-Uélé 50.0 %; ≈59 % of confirmed deaths detected only post-mortem, with 12–16
swab failures a day in Ituri and burial teams attacked; 21.6–32.7 % ring coverage with
"addresses that could not be found"; Africa CDC's estimate that actual contact tracing runs at
17.7–26.5 % of the expected level; and the precedent of the Mongbwalu retrospective review,
which surfaced community deaths never notified.

### Sensitivity (medians; same seed, one parameter block at a time)

| variant | DRC cases `u0` | DRC cases `s4` | DRC deaths `u0` | DRC deaths `s4` |
|---|---|---|---|---|
| **chosen** | **0.868** | **0.292** | **0.903** | **0.265** |
| harm. delay U(5, 42) | 0.868 | 0.313 | 0.902 | 0.294 |
| harm. delay U(7, 34) *(last run)* | 0.868 | 0.294 | 0.903 | 0.268 |
| harm. delay U(12, 45) | 0.868 | 0.324 | 0.903 | 0.313 |
| `q` at last run's values | 0.872 | 0.290 | 0.906 | 0.264 |
| `q` lower (0.02–0.12 / 0.05–0.18) | 0.860 | 0.288 | 0.896 | 0.264 |
| `m` slower (5.2–8.8 / 7.2–11.8) | 0.884 | 0.296 | 0.913 | 0.273 |
| `m` faster (4.0–7.0 / 6.0–10.0) | 0.842 | 0.288 | 0.889 | 0.254 |
| `s` at last run's values | 0.866 | 0.295 | 0.900 | 0.266 |

`unreported_this_week` is driven almost entirely by `m` (0.842–0.884 for cases across the
plausible range) and is **completely insensitive** to the harmonisation-delay support; the
**residual at +4** is the reverse, moving ±0.02–0.05 with that support. That is the honest
split: how *much* is missing now is a routine-pipeline question, how *fast* the tail closes is
a harmonisation-timing question.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.868** (0.799–0.918) | 0.333 | 0.141 | 0.063 | 0.039 | **0.292** (0.173–0.392) |
| DRC | deaths | **0.903** (0.852–0.942) | 0.287 | 0.178 | 0.102 | 0.071 | **0.265** (0.164–0.350) |
| Uganda | cases | **0.994** (0.983–0.998) | 0.089 | 0.199 | 0.228 | 0.144 | **0.334** (0.174–0.448) |
| Uganda | deaths | **0.996** (0.986–0.998) | 0.073 | 0.181 | 0.223 | 0.160 | **0.359** (0.221–0.462) |

Horizon week-endings: +1 = 2026-08-30, +2 = 2026-09-06, +3 = 2026-09-13, +4 = 2026-09-20.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | **38.4 %** | 54.6 % | 66.4 % | 0.292 |
| DRC deaths | 31.8 % | 51.5 % | **70.7 %** | 0.265 |
| Uganda cases | 9.0 % | 29.0 % | 66.4 % | 0.334 |
| Uganda deaths | 7.3 % | 25.5 % | 64.0 % | 0.359 |

* **DRC cases** recover fastest in the first week — faster again than last run (38.4 % against
  36.0 %) — because a smaller share of the cohort now sits in the slow harmonisation channel
  (`q` central 0.145 → 0.115) and more of it in the routine pipeline. They still leave the
  largest four-week residual among the DRC metrics, because the missing tail is dominated by
  cases never confirmed at all in a system whose newest provinces test at 50 % positivity and
  whose epicentre can open only a fifth to a third of its infection-prevention rings.
* **DRC deaths** drag in +1 and +2 (attribution needs the case confirmed first; community
  deaths — 59 % of this week's — need a post-mortem swab after WHO's 8-day median
  onset→death, and Ituri swabbed only 55–79 % of its death alerts) but end up **more complete**
  at +4 than cases. The ordering established three runs ago is retained and is consistent with
  the companion permanent-undercount estimate, which also puts deaths well below cases.
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2` and
  `late_+3` far exceed `late_+1`: a re-introduction with onset mid-EW34 would be confirmed
  around day 10–17 and then wait for a dashboard that has not refreshed in 28 days, landing in
  week +2 or +3 far more often than in +1. Its `late_+1` fell again, 0.106 → 0.089.

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset weeks.
Under exponential growth `G` of the true occurrence cohort, `R_W = I_W · Σ_k w_k/G^k` with
`w_0 = 1−u0`, `w_k = l_k` and a `>+4`-week tail `(1−p_perm) − Σ_{k≤4} w_k` placed at an
effective lag of 5.5 weeks. `R_W` is the **observed full-week EW34 report-date total**
(565 cases / 312 deaths, §3.1).

| G | true EW34 cases | in EW34's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.78 | 481 | 64 | 277 | 141 |
| **0.88** | **611** | **81** | **352** | **178** |
| 1.02 | 782 | 103 | 450 | 228 |

| G | true EW34 deaths | in EW34's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.78 | 214 | 21 | 136 | 57 |
| **0.88** | **291** | **28** | **186** | **77** |
| 1.02 | 401 | 39 | 256 | 106 |

So roughly **280–450 EW34 cases and 135–255 EW34 deaths are expected to arrive as late reports
during 24 Aug – 20 Sep 2026** — overwhelmingly as ordinary daily confirmations belonging to
earlier onset, plus (on the observed 17–19-day cadence, now 31 days overdue) a possible further
provincial-database harmonisation of the 22 July type inside +1…+2. These figures are **30–40 %
below last run's 490–680 cases and 270–410 deaths**, almost entirely because the report-date
flow turned down and `G` fell from 1.10 to 0.88, not because the delay itself changed. Uganda:
implied late counts ≈ 0, the cohort being almost certainly empty. The implied EW34
deaths/cases ratio of 291/611 = 48 % tracks the reported series (EW34 partial 264/492 = 54 %;
cumulative confirmed CFR 2 642/5 513 = 47.9 %, and WHO ESR 14's 47.4 % at 16 Aug); the excess
over any plausible true CFR is the signature of post-mortem-dominated ascertainment, i.e. of
the *permanent case* undercount, not of backfill.

### Retrospective check of the 2026-08-18 forecast against what has since been observed

* **The EW33 volume call was good.** Last run extrapolated 658 cases / 366 deaths from a
  6-of-7-day anchor; the realised full week is **640 / 367** (cases −2.8 %, deaths exact).
  The 6-of-7-day convention is retained unchanged.
* **The direction call was wrong for a third consecutive week.** `G` was raised to a central
  1.10 on EW32→EW33's acceleration; EW34 turned **down 12 % on cases and 15 % on deaths**.
  Three consecutive direction reversals are strong evidence that the week-to-week flow signal
  is noise-dominated, so `G`'s support is kept wide (0.78–1.02) and *not* extrapolated.
* **The batch-timing call was wrong for a fifth consecutive week.** Last run put ≈0.145 of the
  EW33 case cohort in the harmonisation channel; EW34's labelled retrospective movement is
  **one case**. Response: `q` cut again for both metrics, with the sensitivity of
  `still_unreported_+4` to the harmonisation support published in §4.
* **The pipeline-speed call is held for the first time.** After two reversals in successive
  runs, `m` is left unchanged in both metrics: EW34's epicentre indicators are statistically
  indistinguishable from EW33's, and what changed is the *periphery* (which is 5–7 % of the
  cohort) and the *anchor day* (which ref 12's weekday effect and ref 8's dynamical-bias
  warning both counsel against over-reading).
* **The `+1` late fraction itself is still NOT directly checkable.** In report-date data a
  late report of an EW33 onset is indistinguishable from an on-time report of an EW34 onset,
  except when it comes through the batch channel and is labelled as such. This is a structural
  limitation of the published data, not an oversight, and it is why the delay PMF remains
  parametric.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.873 → **0.868** with the
  residual 0.309 → **0.292**; DRC deaths 0.903 → **0.903** with the residual 0.283 → **0.265**;
  Uganda 0.993 → **0.994** (cases) and 0.994 → **0.996** (deaths), both with later backfill and
  larger residuals because the dashboard is now 28 days stale.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed/re-verified **2026-08-25** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>. **Re-verified
   directly this run.** Reverse-time-hazard nowcasting; empirical delay PMF
   `ĝ_x = n_{+x}/N_{+x}` where `n_{+x}` are events with delay = x and `N_{+x}` those with delay
   ≤ x, estimating `Pr(X = x | X ≤ x)`; truncation adjustment as the telescoping product
   `î(t) = N(t;C)/∏[1−ĝ_u]`, with `∏[1−ĝ_u] = Pr(X ≤ C−t | X ≤ C)`. Moving window `m` tested at
   3, 6, 7, 8, 9 and 11 weeks: **m = 7 best on the 3 Mar 2019 DRC Ebola snapshot (MAE 1.66,
   MSE 15.13, 95 % PI coverage 95.34 %)**, m = 8 best on 10 Mar (MAE 1.85, MSE 29.9, coverage
   95.45 %), m = 3 best on 19 Mar (MAE 2.17). Sudden surges handled "by replacing the last data
   point … as the **running median of the previous three data points**" — the rule applied in
   §3.2. Performance evaluated against "true incidence reported **eight weeks later**", the
   authors noting that completeness timing varies by disease and surveillance system.
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   and preprint medRxiv 2025.08.14.25333653. "An empirically-driven **chain ladder** nowcasting
   method, based on the approach used by Wolffram et al. (2023) as a reference model in the
   German COVID Nowcast Hub", adapted from actuarial science, which "uses historical reporting
   patterns to estimate not-yet-reported cases"; reporting triangle with rows = reference time,
   columns = delay; the authors "recommend tuning it for your context".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", PLOS Comput Biol 19(8):e1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394> ·
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC10446237/>. **Re-verified directly this run.**
   Quantitative scale check on right-truncation in a **strong** surveillance system:
   "**Same-day values covered 50–60 % of the ultimately reported hospitalizations**, with a
   slight upward trend over the study period"; "**around 85 % were reached after 14 days**";
   "even after 70 days, there were **upward corrections of more than 3 %**"; state-level spread
   "In Bremen (HB) it exceeded 75 %, whereas it was below 50 % in Saxony (SN) and Hamburg (HH)".
   Also: models that "based uncertainty intervals directly on the errors of past real-time
   nowcasts" were better calibrated, most model-based intervals being overconfident — the
   justification for the wide parameter priors used here.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; nowcasts failed "when the
   reported incidence abruptly changed over time" — the caveat that applies directly to §3.1's
   third consecutive direction reversal. (Publisher page 403s to automated fetch; figures
   re-confirmed via indexed search this run.)
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI
   2.7–4.2) in September 2018** — basis for a long but shrinking tail. (Publisher page 403s to
   automated fetch; figures confirmed via indexed search.)
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "the median time from an alert of onset of illness
   to official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could again **not**
   be verified directly (paywalled), so it is again **not** used to anchor `m`.
7. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* 17(169):20200447 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568> ·
   <https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/>. "**The uncertainty
   in the reporting delay is greatest in the most recently reported (last observed) weekly
   incidence data point; thus, we exclude the last weekly incidence data point in the
   analysis**", using "a non-parametric actuaries method that adapts survival analysis for use
   with right truncated Ebola weekly incidence data by employing point estimation based on
   reverse time hazards". The excluded point is precisely the quantity estimated here.
8. **Charniga K., Park S.W., Akhmetzhanov A.R. et al., "Best practices for estimating and
   reporting epidemiological delay distributions of infectious diseases", *PLoS Comput Biol*
   20(10):e1012520 (2024), doi:10.1371/journal.pcbi.1012520** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/> (arXiv 2405.08841). **Re-verified
   directly this run, and load-bearing for this run's central judgement.** "Right truncation is
   common in data where case ascertainment depends on the secondary event… Not accounting for
   right truncation can lead to underestimating the mean delay." And, decisively for EW34:
   "**During the increasing phase of an epidemic, patients with short delays are
   overrepresented in the recent data, leading to underestimation of delay intervals.
   Conversely, when the epidemic is decreasing, patients with long delays are overrepresented
   in the recent data, leading to the overestimation of delay intervals.**" The authors further
   advise "**do not adjust for right truncation and dynamical bias at the same time**", since
   doing so over-adjusts. This is why `m` is held rather than raised on the 22 Aug slowdown, and
   why the within-week uniform occurrence day and the growth-corrected count arithmetic in §5
   are kept separate.
9. **"Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC"** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/>. Independent benchmark for *date* rather
   than *report* incompleteness in EVD line lists: "in about **30 %** of the remaining records,
   either their dates of onset or removal were missing", requiring imputation. Directly
   comparable to INSP's 79.1 % onset-date completeness (§3.5).
10. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg
    Infect Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. "The median
    time from alert transmission to the arrival of the investigation team on site was **11
    minutes (IQR 10–15)**"; "an investigation was initiated within 2 hours … for **188 184
    (96.6 %)** alerts". The alert step is not normally binding when the system works — which is
    why EW34's 73.9 %–100 % investigation of validated suspects is read as ordinary variation
    and the non-reporting provinces as genuine degradation.
11. **Carvalho C.A. et al., "Delay in death reporting affects timely monitoring and modeling of
    the COVID-19 pandemic", *Cadernos de Saúde Pública* 37(7), 2021,
    doi:10.1590/0102-311x00292320** — <https://pubmed.ncbi.nlm.nih.gov/34406216/> ·
    <https://www.scielo.br/j/csp/a/hLW4yM3qKGBDk8kp9ZdxNCf/>. "Only **17.8 % of deaths were
    reported without delay or the day after, while 40.5 % were reported more than 30 days
    late**"; "Nowcasting has proven somewhat effective in improving the quality of mortality
    data, but only at the peak of the pandemic". Quantitative support for the **death** channel
    being both later and heavier-tailed than the case channel — the basis for
    `s_deaths ∈ U(0.78, 1.10)` and for keeping a substantial `>+4`-week death tail.
12. **NEW this run — Günther F., Bender A., Katz K., Küchenhoff H., Höhle M., "Nowcasting the
    COVID-19 pandemic in Bavaria", *Biometrical Journal* 63(3):490–502 (2021),
    doi:10.1002/bimj.202000112** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7753318/> ·
    <https://onlinelibrary.wiley.com/doi/full/10.1002/bimj.202000112>. **Verified directly this
    run.** Hierarchical Bayesian nowcast whose delay model includes "a categorical **weekday
    effect of the reporting day** with a common effect for holidays and Sunday, since there are
    **substantial differences in the reported case numbers over the week**", and whose delay
    distribution is explicitly time-varying: the **median delay increased from 5 days (week 10)
    to 8 days (week 14)**, the authors finding that "**ignoring such changes can severely bias
    the predicted number of disease onsets**". Two direct uses here: (a) it bounds the plausible
    month-scale drift in `m` at roughly ±3 days, which is the width of the `m` prior, and
    justifies holding the point while keeping the interval; (b) it is the warrant for treating
    the Saturday 22 Aug figure of 55 confirmations as partly a reporting-day artefact rather
    than a level shift. It also reports that ~50–60 % of cases lacked symptom-onset information
    "in the weeks close to now" — the same phenomenon as INSP's 79.1 % onset-date completeness.

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both
   WHO and INSP shade as incomplete. If the cohort were instead defined by *local notification*
   week (the reference implicit in the provincial databases and in INSP's notification-week
   curve), `unreported_this_week` would collapse to roughly the harmonisation weight alone
   (≈0.115 cases, ≈0.165 deaths). Stated explicitly for that reason.
2. **EW34 has no independent cross-check.** WHO ESR 14 and the Africa CDC brief of 16 Aug close
   the EW33 gap, but the newest non-INSP source in the repository is still 16 Aug, so **all six
   observed EW34 days rest on INSP alone**. If WHO's next report reveals a reconciliation inside
   EW34 that INSP did not label, `q` is understated. WHO's 7-day window also closes a day early
   (§3.5), so future cross-checks must be aligned on cumulative totals, not increments.
3. **The batch channel: postponed or replaced?** The +1…+4 late fractions are published as a
   smooth PMF, but the lumpy channel fires discretely and has now been silent for **31 days**
   against a 17–19-day cadence, while small labelled reconciliations continue. If a
   22-July-scale harmonisation lands in week +2, the realised `late_+2` will be much larger than
   0.141 and `late_+1`/`late_+3` correspondingly smaller; if the mechanism has been permanently
   replaced, `still_unreported_+4` is overstated. §4's sensitivity table bounds the effect on the
   residual at roughly ±0.02–0.05. The Ituri "to be allocated" death backlog (130 → 233 in seven
   days) is the strongest live signal that *something* still has to be reconciled — but it is a
   geographic backlog inside the totals, not a count backlog, and is deliberately excluded.
4. **The deceleration may be reporting, not epidemiology — and the direction signal is noise.**
   EW34's −12 % on cases rests heavily on the anchor day, when eight of Ituri's health zones did
   not transmit contact data, alerts fell 30 % and only 36 % of strategic points of entry were
   functional. Three consecutive weeks of reversed direction (EW32 flat, EW33 +14 %, EW34 −12 %)
   confirm ref 4's finding that nowcasts fail "when the reported incidence abruptly changed over
   time". Ref 8's dynamical bias cuts the other way: in a genuinely declining phase, long delays
   are over-represented in recent data, so a *data-driven* delay estimate would be biased
   upward. The parametric `m` is deliberately insulated from both effects.
5. **The periphery is now visible but shallow.** Tshopo, Bas-Uélé and South Kivu resumed
   reporting inside EW34 — but Bas-Uélé follows only half its contacts and files 42 % of its
   point-of-entry reports, Haut-Uélé sent no alerts at all on 19 Aug and lost five points of
   control to a pay strike, and the newest foci test at 50 % positivity. Resumed transmission of
   *indicators* is not the same as complete ascertainment of *cases*; if their true share is
   larger than their reported 5–7 %, both `s` and `p_perm` are understated.
6. **Deaths vs cases split.** Deaths of already-confirmed treatment-centre patients report within
   a day, while community deaths (59 % of this week's) need a post-mortem swab after WHO's 8-day
   median onset→death interval, and Ituri swabbed only 55–79 % of its death alerts with 12–16
   failures a day and teams driven off with machetes at Rwampara and Kilo. The bimodality is
   absorbed into a wider `s`; an explicit two-component death model could shift
   `unreported_this_week` for deaths by ±0.04.
7. **`m` has now been held rather than revised — a deliberate change of policy.** It went
   4.5–8.0 (2026-08-04) → 5.0–8.5 (2026-08-11) → 4.6–8.0 (2026-08-18) → **unchanged** here. Two
   of the three previous moves were subsequently reversed. Ref 12 shows the median delay can
   genuinely drift by ~3 days over a month, so the risk of *under*-reacting is real; but the
   week-to-week indicator signal has repeatedly proved noise-dominated, and the interval already
   spans that drift.
8. **Onset-date completeness caps what any onset-week estimate can mean.** The last published
   figure is **79.1 %** (3 066 of 3 874 confirmed cases with vital status and onset date, data of
   3 Aug), now three weeks old. Part of what is modelled as reporting delay is delay in *dating*,
   not in reporting — the same phenomenon ref 9 quantifies at ~30 % missing onset/removal dates
   for 2018–2020 and ref 12 at 50–60 % missing onset information near the present.
9. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the 42-day
   countdown having completed on 2 Aug, and its anchor is now **26 days** older than the week
   end. Its intervals are correspondingly wide and are compressed only by the [0,1] ceiling
   (`hi90` sits at the 0.998 clamp for `unreported_this_week`). Uganda rows must not be pooled or
   averaged with DRC's.
10. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains `p_perm`
    (never reported) *plus* the part of the delay tail beyond four weeks, and should be read as an
    **upper bound on the permanent undercount for this week's cohort**: DRC cases 0.292, DRC
    deaths 0.265, Uganda cases 0.334, Uganda deaths 0.359.

    Against the **same-day companion permanent-undercount run**
    (`forecasts/underreporting/2026-08-25_full.csv`, separately estimated, **same anchor
    2026-08-22**: DRC cases `underreporting_rate` **0.392**, 90 % 0.248–0.539; DRC deaths
    **0.191**, 90 % 0.097–0.333) the **deaths** bridge behaves as it should — 0.265 > 0.191,
    the gap being the part of the delay tail that runs beyond +4 weeks; the companion's death
    figure is also almost exactly this run's current-week `p_perm` central value (0.19), which
    is a reassuring independent coincidence rather than a construction. For **cases** the
    four-week residual (0.292) again sits below the companion figure (0.392), as in the three
    previous runs. That is not an inconsistency to be smoothed away: the companion estimate is
    an **outbreak-cumulative** undercount dominated by April–May 2026, when about six weeks of
    transmission in Mongbwalu went entirely undetected and a retrospective record review
    surfaced community and hospital deaths never notified, whereas this residual applies to a
    **current-week** cohort in a system that now analyses 420–490 samples a day at a falling
    epicentre positivity. The two refer to different cohorts and must not be differenced
    directly; the ordering that must hold is `still_unreported_+4 ≥ p_perm(current week)`, and
    with current-week `p_perm` priors centred on 0.255 (cases) and 0.19 (deaths) it does.

    *One divergence to flag.* The parallel combined-pipeline run
    `forecasts/all/underreporting/2026-08-25_full.csv` (same anchor) puts DRC deaths at
    **0.350** rather than 0.191. Read as an outbreak-cumulative figure that changes nothing
    here; but if a *current-week* death `p_perm` really were 0.35, it would exceed this run's
    `still_unreported_+4` of 0.265 and the bridge would fail — the honest reading of that
    scenario is that the death delay tail beyond +4 weeks is under-modelled, i.e. `late_+3`
    and `late_+4` for deaths are too large. That is the direction in which the death channel is
    most likely to be wrong, and it is why `s_deaths` is kept at the top of the plausible range.

    **Uganda is the exception and must not be read as a bridge.** The same-day companion gives
    Uganda deaths `underreporting_rate` **0.342** (anchor 2026-08-16), just below the 0.359
    residual here — but that figure describes the **closed cumulative totals** (the one probable
    death of three never reclassified, 1/3 ≈ 0.333), not an EW34 occurrence cohort, which is
    almost certainly empty.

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
* `forecast_date` 2026-08-25, `current_week_ending` 2026-08-23, `anchor_date` **2026-08-22**
  (DRC) / 2026-07-28 (Uganda), horizon week-endings 2026-08-30 / 09-06 / 09-13 / 09-20 on every
  row (checked programmatically).
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
* Script self-check output: `problems: 0`.
