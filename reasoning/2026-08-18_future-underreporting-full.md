# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-08-18 · **current_week_ending** 2026-08-16 (epi week 33, Mon 10 Aug – Sun 16 Aug 2026)
**anchor_date** DRC **2026-08-15** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-08-18_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-08-18_nowcast_delay_model.py` (numpy seed 20260818)
**Prior runs compared against** `forecasts/future_underreporting/2026-08-11_full.csv`,
`2026-08-04_full.csv`, `2026-07-28_full.csv` and `reasoning/2026-08-11_future-underreporting-full.md`

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly occurred
in epi week 33 (10 – 16 Aug 2026), what share was missing from that week's report and what share
arrives as **late reports** in each of the following four weeks. It is **not** a four-week count
forecast, and it is **distinct from the permanent undercount** (cases/deaths never captured),
estimated separately in `forecasts/underreporting/`. The only bridge between the two is
`still_unreported_fraction` at horizon `+4` — the residual expected still to be missing after four
weeks, of which the permanent undercount is a subset.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: **2026-08-15**`; INSP SitRep N°093 (data of 15 Aug) records 101 new confirmed cases and 33 confirmed community deaths and states the outbreak remains active; a **sixth province, Bas-Uélé**, became affected on 12 Aug and a 55th health zone (Tshopo HZ) on 13 Aug |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026; the 42-day countdown completed on 2 Aug** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. WHO ESR 12 (data as of 2 Aug 2026): 20 confirmed cases, 2 confirmed deaths (+1 probable each), single district Kampala, 42 days elapsed, last patient discharged 16 Jul, all contacts through 21-day follow-up. Africa CDC executive briefs **No. 79–83** (reporting dates 4–8 Aug) each retain Uganda "only as a closed-outbreak historical total for continental reporting", its figures "not included in DRC operational indicators" |
| France | **excluded** | Single **imported** case, no local transmission (ALIMA physician, notified 24 Jun, discharged 4 Jul; WHO ESR 12: 29 days since discharge, five flight contacts cleared); `status: silent` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt University Hospital); explicitly absent from WHO's country summary table |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of the
inclusion rule ("active/ongoing reported transmission") Uganda would now be excluded outright: its
42 days elapsed on 2 Aug, its dashboard has not refreshed for **21 days**, and no Ugandan source has
been added to the repository since 28 Jul. It is retained because the standing task scope names it
and to keep the series comparable across runs, but **its EW33 true cohort is almost certainly zero**
and its implied late counts are ≈0. Its figures answer a strictly conditional question: *if* a case
or death had truly occurred in Uganda in EW33 (a re-introduction), what share would be missing from
that week's Ugandan reporting and how fast would it fill in? Readers wanting an
active-transmission-only answer should use the DRC rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-08-15** (last row 4 945 confirmed cases / 2 325 confirmed deaths / 1 040
  recovered).
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-08-11`, `latest_value 4566`), with INSP fallbacks scraped for **2026-08-15**
  (SitRep **n°93**, <https://insp.cd/sitrep-n093-mvebdb-15-08-2026/>), **2026-08-14** (n°92),
  **2026-08-13** (n°91, <https://insp.cd/sitrep-n091-mvebdb-13-08-2026/>) and **2026-08-12** (n°90),
  plus the older gap fallbacks (n°84, n°83, n°71, n°68, n°61, n°59).
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**, 66 rows,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` (the 2026-07-21 and 2026-07-28 snapshots are **identical in all 15
  fields**) and `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`,
  `dashboard_updated_relative: "**Updated 21 days ago**"`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**, i.e.
  published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`, `report_history`
running through **2026-08-16** (INSP through the data of 15 Aug). **Africa CDC's last brief in the
repository is for 10 Aug and WHO AFRO's last external situation report is ESR 12, data as of
2 Aug** — so for EW33 itself INSP is the only source, and there is no independent WHO/Africa CDC
cross-check of the current week. That is itself a change from last run and widens uncertainty.

### 2.1 Two data-quality repairs applied to the anchor series (documented, not silent)

1. **The rows `2026-08-12`, `2026-08-13` and `2026-08-14` have their `confirmed_deaths` and
   `recovered_cases` columns transposed by the scraper.** The raw CSV carries deaths 634 / 749 / 777
   and "recovered" 2 184 / 2 214 / 2 272. The second series is the death series: it interpolates
   exactly between the confirmed deaths of 11 Aug (2 128) and 15 Aug (2 325), whereas 634 < 2 128
   would be a regression. The correction is confirmed independently by `spread_summary.json`, which
   attributes **2 184** cumulative confirmed deaths to SitRep N°090 (12 Aug), **2 214** to N°091
   (13 Aug) and **2 272** to N°092 (14 Aug). Deaths are read from the `recovered` column for those
   three rows.
2. **Two days are mislabelled or missing in the upstream GitHub block and are restored from the
   summaries.** The row labelled `2026-08-08` carries 4 209 / 1 916, which the spread summary
   attributes to **SitRep N°085, reporting day 7 August**; the data of **8 August** (N°086 and
   Africa CDC brief No. 83: **4 294 / 1 960**) are absent from the CSV altogether; the row labelled
   `2026-08-09` carries 4 381 / 2 011, which is **N°087, reporting day 9 August**. The row
   `DRC,2026-08-06,5,53,3,4,,2` is again "last 24 h" quantities scraped into cumulative columns and
   is replaced by N°084's cumulative **4 120 / 1 887**; `2026-08-05` (which carries only
   `suspected_cases_under_investigation` = 14 673, in fact *contacts seen in 24 h*) is replaced by
   Africa CDC brief No. 80's **4 053 / 1 851**.

**The anchor row's label equals its data date this run** — unlike the 2026-08-11 run, where the
label ran one day ahead. Three checks: (a) the SitRep numbering in `spread_summary.json` pairs
N°090…N°093 with the reporting days 12…15 Aug; (b) the daily provincial confirmations reconcile
exactly with the cumulative differences — 12 Aug Ituri 67 + North Kivu 25 + Haut-Uélé 6 + Tshopo 1 +
Bas-Uélé 1 = **100** against +99 cumulative (the −1 is the Haut-Uélé harmonisation, §3.2), 13 Aug
41 + 16 + 4 + 1 = **62** against +62, 14 Aug 85 + 19 + 12 = **116** against +116; (c) `report_history`
pairs `date_report 2026-08-16` with `file_name 2026-08-15_INSP_report.pdf`, INSP publishing on D+1.
**EW33 is therefore 6 of 7 days observed (10–15 Aug).** The *fractions* are unaffected — they are
defined against EW33's own report of Sun 16 Aug — but the implied counts rest on a one-day
extrapolation.

### 2.2 The corrected daily national series used throughout

| data date | cum. cases | cum. deaths | Δ cases | Δ deaths | source of the value |
|---|---|---|---|---|---|
| 2026-07-19 | 2 423 | 967 | | | CSV |
| 2026-07-26 | 3 262 | 1 437 | +839 | +470 | CSV |
| 2026-08-02 | 3 802 | 1 707 | +540 | +270 | CSV |
| 2026-08-03 | 3 874 | 1 751 | +72 | +44 | CSV |
| 2026-08-04 | 3 973 | 1 801 | +99 *(restated 85)* | +50 | CSV |
| 2026-08-05 | 4 053 | 1 851 | +80 | +50 | Africa CDC brief No. 80 |
| 2026-08-06 | 4 120 | 1 887 | +67 | +36 | INSP N°084 |
| 2026-08-07 | 4 209 | 1 916 | +89 | +29 | INSP N°085 / Africa CDC No. 82 |
| 2026-08-08 | 4 294 | 1 960 | +85 | +44 | INSP N°086 / Africa CDC No. 83 |
| 2026-08-09 | 4 381 | 2 011 | +87 | +51 | INSP N°087 / Africa CDC No. 84 |
| **2026-08-10** | 4 449 | 2 061 | +68 | +50 | INSP N°088 / Africa CDC No. 85 |
| **2026-08-11** | 4 566 | 2 128 | +117 *(118 announced)* | +67 | INSP N°089 — **record day** |
| **2026-08-12** | 4 665 | 2 184 | +99 *(100 announced)* | +56 *(53 announced)* | INSP N°090 |
| **2026-08-13** | 4 727 | 2 214 | +62 | +30 | INSP N°091 |
| **2026-08-14** | 4 843 | 2 272 | +116 | +58 | INSP N°092 |
| **2026-08-15** | 4 945 | 2 325 | +102 *(101 announced)* | +53 | INSP N°093 |

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — the flow has turned back UP

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch (cases / deaths) | de-batched cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | **272 / 174** (WHO ESR 11) | 567 | 296 |
| 2026-08-02 (EW31) | 7 | **+540** | **+270** | ≈5 / ≈31 (INSP) | 535 | 239 |
| 2026-08-09 (EW32) | 7 | **+579** | **+304** | ≈0 *(net −14 restatement)* / ≈36 | 579 | 268 |
| **2026-08-16 (EW33)** | **6 of 7 (10–15 Aug)** | **+564** *(partial)* | **+314** *(partial)* | **−1 net / +3** | ≈656 | ≈362 |

Full-week EW33 by ×7/6 extrapolation: **658 cases and 366 deaths**, i.e. **+13.6 % on cases and
+20.5 % on deaths against EW32**. This **reverses the flattening** the 2026-08-11 run inferred
(it read EW32 as ≈520 cases against EW31's 540; the realised figure is **579**, an 11 % under-read).
The epidemic's report-date flow now runs 540 → 579 → ≈658 cases and 270 → 304 → ≈366 deaths.

The growth parameter for the implied-count arithmetic is therefore raised to `G ∈ [0.98, 1.22]`,
central **1.10** (from 0.85–1.10, central 0.95).

### 3.2 The batch channel is now dry for a FOURTH consecutive week — and the mechanism has changed

Every documented retrospective movement inside EW33:

* **12 Aug (N°090)** — "the cumulative figures of **Haut-Uélé have been harmonised with the
  provincial management team**". Haut-Uélé went 115 cases / 51 deaths (11 Aug) → 119 / 55 with
  6 new cases and 1 new community death reported, i.e. harmonisation **removed 2 cases and added
  3 deaths**. Nationally the day announced 100 new cases against +99 cumulative and 53 new deaths
  against +56 cumulative — the same −1 / +3.
* **15 Aug (N°093)** — a footnote records that **one confirmed case in Makiso-Kisangani (Tshopo)
  registered on 14 August had been omitted from the cumulative total of SitRep 092**, which is why
  the cumulative rises by 102 while 101 new cases are reported; separately **Mangobo rises from 1
  to 2 cumulative cases with no entry in the day's new-case column and no date given**.
* **Allocation, not counting**: the report carries **84 (12 Aug), 98 (13 Aug) and 130 (15 Aug)**
  confirmed deaths that occurred in Ituri treatment centres as still "**to be allocated**" by health
  zone. These deaths *are* in the national totals — this is a geographic-attribution backlog, not a
  count backlog, and it is **excluded** from `q`. It is nevertheless a growing signal of database
  divergence (+46 in three days).

Batch shares of a week's reports:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = **0.009** | 31/270 = **0.115** |
| EW32 alone | ≈0/579 = **0.000** | ≈36/304 = **0.118** |
| EW33 alone (partial) | −1…+2 / 564 = **0.000–0.004** | 3/314 = **0.010** |
| EW30–33 pooled | 279/2 522 = **0.111** | 244/1 358 = **0.180** |
| EW31–33 pooled *(post-dump)* | 7/1 683 = **0.004** | 70/888 = **0.079** |

**Nowcast-It running-median check** (ref 1: replace a spike by the running median of the previous
three data points; the excess is the implied batch):

| week | daily case excesses | Σ | share | daily death excesses | Σ | share |
|---|---|---|---|---|---|---|
| EW32 (3–9 Aug) | 3, 27, 8, 0, 9, 5, 2 | 54 | 0.093 | 8, 6, 0, 0, 0, 8, 15 | 37 | 0.122 |
| EW33 (10–15 Aug) | 0, **32**, 12, 0, 17, 3 | 64 | **0.113** | 6, **17**, 5, 0, 2, 0 | 30 | **0.096** |

The two large case excesses are **testing surges, not database dumps**: 11 Aug's +32 coincides with
**516 samples analysed nationally** (against 405 on 9 Aug and 376 on 10 Aug) at a positivity of
22.9 % barely above the previous day's 20.7 %, and 14 Aug's +17 with Ituri's throughput rising from
284 to **336 samples**. The running-median share is therefore an **upper bound** on `q`, not an
estimate of it.

Net: **`q_cases ~ U(0.07, 0.22)`** (central 0.145, down from 0.18) and
**`q_deaths ~ U(0.11, 0.28)`** (central 0.195, down from 0.235).

**The channel is overdue, but the mechanism has visibly shifted.** The observed harmonisation
cadence was 16 Jun → ~5 Jul → 22 Jul, i.e. 17–19 days; at the anchor it is **24 days** since 22 Jul
with no large dump, **25 days** by the week-ending. What has appeared instead is a stream of small,
continuous, *labelled* reconciliations — North Kivu (26 Jul, 27 Jul, 2 Aug, 4 Aug), Haut-Uélé
(12 Aug), the single Makiso case (15 Aug). Either reading keeps the harmonisation-delay support
early: **U(7, 34) days** from occurrence (from U(8, 36)), which puts most of its mass in +1…+3. The
support is deliberately kept wide because if the mechanism has genuinely changed the lumpy channel
may never fire again at 2018-19 scale.

### 3.3 Onset-vs-report gap: the EPICENTRE pipeline recovered sharply, the PERIPHERY went dark

This reverses the direction of the 2026-08-11 run, which found EW32 slower than EW31.

**Faster (accelerants — the dominant signal for the case cohort):**

* **Investigation of validated suspected cases recovered from EW32's collapse.** Across the five/six
  provinces: **100 %** on 8 Aug (all 258 validated suspects investigated) and **100 %** on 9 Aug
  (242 of 1 426 alerts validated, all investigated); **99.7 %** on 11 Aug (324 validated);
  **87.2 %** on 12 Aug (286 of 328); **94.5 %** on 13 Aug (312 of 330); **82.9 %** on 14 Aug
  (334 of 403); **80.5 %** on 15 Aug (306 of 380). EW32's comparators were 68.8 % on 7 Aug and
  INSP's own ranked-challenge figure of **27.8 %** on 6 Aug.
* **Alert verification is near-complete**: 92.7 % (10 Aug), 92.2 % (11), 90.7 % (12), **97.1 %**
  (13), 91.2 % (14), 91.0 % (15) of 1 531–1 730 alerts a day.
* **Laboratory throughput up ≈25 %.** Nationally **400** samples on 8 Aug (85 confirmations,
  21.3 %), **405** on 9 Aug (87, 21.5 %), **376** on 10 Aug (78, 20.7 %), **516** on 11 Aug
  (118, 22.9 %); on 15 Aug Ituri alone analysed 288 + 79 = **367** samples with North Kivu 133,
  Haut-Uélé 9 and Tshopo 6 (≈515 nationally). EW32 ran at 326–405.
* **Contact follow-up improved and crossed its threshold.** 84.6 % (8 Aug), 86.7 % (9 Aug),
  84.2 % (12 Aug, 17 460/20 740), 82.6 % (13 Aug, 18 113/21 926), 83.2 % (14 Aug, 13 987/16 802),
  **85.3 %** (15 Aug, 20 791/24 383) — on a denominator that itself grew by 42 %.
* **Two of EW32's dark health zones were reopened**: the coordination pillar reports on 14 Aug "the
  relaunch of the silent health zones of **Damas and Kambala** for the regular transmission of their
  data" — precisely the zones that in EW32 carried cumulative cases with **no contact listed at
  all**.
* **Ituri point-of-entry reporting completeness reached 60 of 60 sites (100 %)** on 14 Aug.

**Slower (drags — concentrated in the periphery and in the death channel):**

* **Tshopo is entirely non-reporting.** No alert data at all for 13, 14 and 15 Aug, INSP stating
  explicitly that "the province's alert data are not available for the period considered" and that
  "**Tshopo remains non-reporting**"; no point-of-entry data for 14 Aug; 7 of 20 control points
  activated (35.0 %) with completeness 57.1 %.
* **Bas-Uélé, the sixth affected province (12 Aug), has never transmitted surveillance data.** Its
  alert indicators are carried as "not available" on 12, 13 and 14 Aug, "so the province's
  epidemiological picture cannot be monitored from the outset of its involvement". Its index case —
  a man in his twenties in Buta — had an **estimated symptom onset of 1 August and was confirmed
  only on 12 August, post-mortem: an observed onset→national-report delay of 11 days**, in the upper
  tail of the case delay assumed below.
* **Haut-Uélé remains the weakest province.** No data at all on 10 Aug; alert detection collapsed to
  26 (12 Aug), **5** (13 Aug), 31 (14 Aug), **7** (15 Aug); contact follow-up 69.7 %, 69.7 %,
  61.6 % ("insufficient internal completeness"), 61.8 % with **four health zones not reporting**;
  10 of 38 priority points of entry activated (26.3 %).
* **Industrial action now has a direct reporting mechanism.** On 15 Aug INSP reports non-payment of
  the point-of-entry providers in Ituri, North Kivu and Haut-Uélé, "which caused a **strike that
  deprived six points of control of Haut-Uélé of reporting**", and attributes the limited opening of
  infection-prevention rings in Ituri partly to a strike of the decontamination workers.
* **Ring infection-prevention has collapsed in the epicentre**: Ituri opened **19 of 143** rings on
  12 Aug, **23 of 115** on 14 Aug and **21 of 171** on 15 Aug (12–20 %), with "**addresses that
  could not be found**" among the stated reasons and reporting completeness of 9 of its 12–14 health
  zones. Un-locatable cases are the ones whose contacts, and therefore whose secondary cases, report
  late or not at all.
* **Positivity is rising on rising throughput** — Ituri 20.8 % (6 Aug), 26.0 % (8 Aug), 26.9 %
  (12 Aug), **30.9 %** (15 Aug). Testing capacity is growing but not fast enough to overtake true
  incidence: the classic signature of an incomplete denominator.
* **Internal inconsistencies persist**: the 14 Aug report's key messages state a 94.5 %
  investigation rate against the 82.9 % in its own surveillance section.

Net for the **case** cohort: Ituri and North Kivu supply ≈93 % of confirmations (Ituri alone 84.8 %
of the cumulative and 73–88 % of each day's), and their pipeline is measurably faster than in EW32,
so `m` comes **down**. But the system is now sharply **bimodal** — a fast epicentre against a dark
periphery — so `s` **widens**.

### 3.4 Deaths: attribution still runs behind confirmation, but slightly less so

* Community share of confirmed deaths in EW33: **28 of 53 (52.8 %)** on 12 Aug, **14 of 30
  (46.7 %)** on 13 Aug, **38 of 58 (65.5 %)** on 14 Aug, **33 of 53 (62.3 %)** on 15 Aug — mean
  **58.2 %**, against 67–71 % in EW32 and the 55.4 % cumulative figure of WHO ESR 12.
* Deceased share of Ituri's *new confirmations*: 9/67 (13.4 %) on 12 Aug, 5/41 (12.2 %) on 13 Aug,
  31/85 (36.5 %) on 14 Aug, 30/89 (33.7 %) on 15 Aug.
* Burial coverage remains incomplete: Ituri 70 of 88 alerts (79.5 %) on 12 Aug with 50 bodies
  swabbed, **50 of 77 (65 %)** on 13 Aug with 40 swabbed, 76 of ~95 (80 %) on 14 Aug with 69
  swabbed; North Kivu swabbed 37 and buried 37 of 51 on 15 Aug with **two failures caused by
  community resistance** at Beni and Kalunguta.
* WHO ESR 12 remains the authority on the interval: "more than half (**55.4 %**) of all confirmed
  deaths continue to occur outside designated treatment facilities" and "recent analyses indicate a
  **median interval of eight days from symptom onset to death**".

For the majority still detected post-mortem, onset → ascertainment ≈ onset → death (median 8 days)
**plus** a post-mortem swab, laboratory confirmation and national consolidation. The slightly lower
community share pulls the death `m` down a little; the persistent bimodality (ETC deaths report
next day) keeps `s` wide.

### 3.5 Both institutions still flag the current week as incomplete

INSP repeats in its EW33 reports that the fluctuations of an epidemic curve showing sustained
transmission "must be interpreted with caution because of **notification delays and the progressive
consolidation of the data**", with the most recent period of the curve explicitly flagged as
potentially incomplete; WHO ESR 12 "again shades the most recent epidemiological week of its curve
as incomplete because of reporting delays". The last measured onset-date completeness remains
**3 066 of 3 874 = 79.1 %** (data of 3 Aug); no more recent figure is published in the repository.

### 3.6 Uganda: what changed since the 2026-08-11 run

* **The dashboard is now 21 days stale.** `dashboard_as_of_date` is still **2026-07-28** and
  `dashboard_updated_relative` reads "**Updated 21 days ago**" (it read "10 days ago" last week).
  The Ugandan anchor is **19 days before** the current week-ending, against 12 days last week.
* **No new Ugandan source of any kind entered the repository this week**; Africa CDC's briefs 79–83
  (4–8 Aug) each retain Uganda only as a closed historical total, and its last brief is 10 Aug.
* Reconciliation on matching dates is unchanged and exact at weekly granularity (WHO 20 confirmed /
  2 confirmed deaths = dashboard 20 / 2 on 26 Jul and 2 Aug); one probable case and one probable
  death have never been reclassified (a small permanent residual, not backfill).
* Reintroduction pressure **rose**: the DRC outbreak reached a sixth province and Nia-Nia on the
  Ituri/Haut-Uélé boundary this week, and 221 313–298 850 travellers a day pass DRC points of entry.
  Detection capability is intact if reactivated (four laboratories, sub-24 h turnaround) but
  surveillance is passive.

Net: a re-introduction occurring in EW33 would be detected more slowly and, above all, **published
much later** than during the active phase; the publication-cadence lag prior is widened from
U(0, 10) to **U(0, 14) days**.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference (symptom-onset)
week and columns = reporting delay, and the delay PMF is applied to the right-truncated most recent
row (§6, refs 1–3). Because DRC and Uganda publish **report-date cumulative counts** and no public
reporting triangle, the delay PMF is specified **parametrically** from §3 plus published EVD and
nowcasting benchmarks (§6) and propagated by Monte Carlo over parameter uncertainty (200 000 draws
in 400 parameter replicates; `numpy` seed 20260818).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW33):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 14) -> dashboard publication cadence (static for 21 days)
```

Present in EW33's report iff `j + D ≤ 6` (the report of Sun 16 Aug); present by the end of horizon
week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published `still_unreported`
medians are re-derived from the *3-dp-rounded* medians of `u0` and `l_k` so that they hold exactly
at the published precision too.

### Priors

| | m (days) | s | q | harm. delay (days) | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(4.6, 8.0) | U(0.68, 1.02) | U(0.07, 0.22) | U(7, 34) | U(0.14, 0.40) | — |
| DRC deaths | U(6.6, 11.0) | U(0.80, 1.12) | U(0.11, 0.28) | U(7, 34) | U(0.09, 0.30) | — |
| Uganda cases | U(6.5, 16.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 14) |
| Uganda deaths | U(8.5, 18.0) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 14) |

**Changes from the 2026-08-11 run, and why**

| parameter | 2026-08-11 | 2026-08-18 | reason |
|---|---|---|---|
| DRC cases `m` | U(5.0, 8.5) | **U(4.6, 8.0)** | epicentre pipeline recovered: validated-suspect investigation 80.5–100 % across 8–15 Aug against EW32's 68.8 % low and INSP's 27.8 %; national laboratory throughput 376–516/day against 326–405; contact follow-up crossed 85 % on 15 Aug; Damas and Kambala relaunched |
| DRC deaths `m` | U(7.0, 11.5) | **U(6.6, 11.0)** | community share of confirmed deaths fell to a mean 58.2 % (12–15 Aug) from 67–71 % in EW32, so more deaths ascertained inside treatment centres where reporting is next-day; WHO's 8-day onset→death median still floors the community component |
| DRC `s` (both) | 0.65–0.98 / 0.78–1.08 | **0.68–1.02 / 0.80–1.12** | the pipeline is now sharply bimodal: Tshopo non-reporting 13–15 Aug, Bas-Uélé never reporting, Haut-Uélé silent on 10 Aug with 4 health zones missing on 15 Aug, against a fast Ituri/North Kivu core |
| DRC `q` | 0.10–0.26 / 0.15–0.32 | **0.07–0.22 / 0.11–0.28** | fourth consecutive dry week; EW33's documented batch is **−1 net case / +3 deaths**; pooled EW31–33 shares 0.004 (cases) and 0.079 (deaths); the mechanism has shifted to continuous piecemeal reconciliation |
| harm. delay | U(8, 36) | **U(7, 34)** | last full harmonisation 22 Jul = 24 days before the anchor against a 17–19-day cadence; kept wide because the lumpy channel may have been replaced rather than merely postponed |
| DRC cases `p_perm` | U(0.15, 0.42) | **U(0.14, 0.40)** | marginally narrower: better lab throughput and alert investigation, against still-rising Ituri positivity (30.9 % on 15 Aug) and 12–20 % ring coverage with un-locatable addresses |
| DRC deaths `p_perm` | U(0.09, 0.31) | **U(0.09, 0.30)** | essentially unchanged; still ordered below cases |
| Uganda `m`, `pub` | m U(6.0,15.0)/U(8.0,17.0); pub U(0,10) | **m U(6.5,16.0)/U(8.5,18.0); pub U(0,14)** | dashboard static for 21 days; no Ugandan source added since 28 Jul |
| growth `G` (implied counts only) | 0.85–1.10, central 0.95 | **0.98–1.22, central 1.10** | de-batched report-date flow 535 → 579 → ≈656 cases and 239 → 268 → ≈362 deaths |
| implied-count `R_W` | de-batched flow ÷ (1−q) | **the observed full-week EW33 total (658 / 366)** | last run's 1/(1−q) inflation over-predicted report volume by 19–43 % because the dump never fired |

**Anchoring of `m`.** With m = 6.3 and s = 0.85 the DRC case delay has mean 6.3·e^{0.361} =
**9.0 days**; with m = 8.8 and s = 0.96 the death delay has mean **14.0 days**. These straddle the
North Kivu 2018–19 benchmark **mean 11.6 days (95 % CI 11.3–11.9)** (ref 4), cases faster (19+
decentralised laboratories, 376–516 samples analysed nationally per day) and deaths slower
(post-mortem-dominated ascertainment on WHO's 8-day onset→death median). The one **directly
observed** onset→report delay in the repository — Bas-Uélé's index case, onset 1 Aug, confirmed
12 Aug = **11 days** — is a periphery post-mortem community death and sits in the upper tail of the
case distribution, as it should. The *shape* — a long, shrinking tail — follows ref 5 (mean delay
fell **81.1 %, from 17.4 to 3.3 weeks**, over the first five months of the 2018–19 epidemic); this
outbreak is ~14 weeks old. Ref 3 gives an independent scale check from a **well-functioning**
system: German COVID-19 hospitalisation nowcasting had same-day completeness of only **50–60 %**,
"around **85 % were reached after 14 days**" and "even after 70 days, there were **upward
corrections of more than 3 %**" — and that delay is measured from *hospitalisation*, not from
*symptom onset*, so an onset-week completeness of ~13 % for eastern DRC is of a plausible order.
Ref 11 (new this run) is the corresponding scale check for **deaths**: in São Luís only **17.8 % of
COVID-19 deaths were reported without delay or the day after, while 40.5 % were reported more than
30 days late** — direct support for the heavier `s` and later mass used for the death channel.
*Not used:* the NEJM 6.0-day median alert→confirmed-report figure (ref 6) remains paywalled and
unverifiable, so it is again **not** used to anchor `m`.

**`p_perm` is not the object of this estimate.** It enters only so that `still_unreported_+4` is a
proper bridge, and is given a wide prior on independent in-repo evidence that permanent loss for a
*current-week* cohort is material: Ituri positivity 30.9 % and rising on rising throughput; ~58 % of
confirmed deaths detected only post-mortem; 12–20 % ring-IPC coverage with "addresses that could not
be found"; a whole newly affected province (Bas-Uélé) transmitting no surveillance data at all and
whose only case surfaced 11 days after onset, post-mortem; and the precedent of the Mongbwalu
retrospective review, which surfaced community deaths never notified.

### Sensitivity (medians; same seed, one parameter block at a time)

| variant | DRC cases `u0` | DRC cases `s4` | DRC deaths `u0` | DRC deaths `s4` |
|---|---|---|---|---|
| **chosen** | **0.873** | **0.309** | **0.903** | **0.283** |
| harm. delay U(6, 42) | 0.873 | 0.329 | 0.903 | 0.311 |
| harm. delay U(8, 36) *(last run)* | 0.873 | 0.317 | 0.903 | 0.292 |
| harm. delay U(12, 45) | 0.873 | 0.343 | 0.903 | 0.329 |
| `q` at last run's values | 0.878 | 0.313 | 0.907 | 0.279 |
| `q` lower (0.04–0.16 / 0.07–0.22) | 0.866 | 0.306 | 0.897 | 0.279 |
| `m` at last run's values | 0.884 | 0.311 | 0.909 | 0.285 |
| `m` faster (4.0–7.0 / 6.0–10.0) | 0.849 | 0.301 | 0.890 | 0.269 |
| `s` narrower (0.65–0.95 / 0.75–1.05) | 0.877 | 0.304 | 0.909 | 0.270 |

`unreported_this_week` is driven almost entirely by `m` (0.849–0.884 for cases, i.e. ±0.018 about
the mid-point, across the plausible range) and is
**completely insensitive** to the harmonisation-delay support; the **residual at +4** is the
reverse, moving ±0.02–0.05 with that support. That is the honest split: how *much* is missing now is
a routine-pipeline question, how *fast* the tail closes is a harmonisation-timing question.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.873** (0.805–0.916) | 0.314 | 0.137 | 0.068 | 0.045 | **0.309** (0.193–0.417) |
| DRC | deaths | **0.903** (0.860–0.942) | 0.272 | 0.171 | 0.104 | 0.073 | **0.283** (0.178–0.373) |
| Uganda | cases | **0.993** (0.977–0.998) | 0.106 | 0.236 | 0.214 | 0.122 | **0.315** (0.166–0.436) |
| Uganda | deaths | **0.994** (0.983–0.998) | 0.093 | 0.215 | 0.215 | 0.138 | **0.333** (0.192–0.428) |

Horizon week-endings: +1 = 2026-08-23, +2 = 2026-08-30, +3 = 2026-09-06, +4 = 2026-09-13.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | **36.0 %** | 51.7 % | 64.6 % | 0.309 |
| DRC deaths | 30.1 % | 49.1 % | **68.7 %** | 0.283 |
| Uganda cases | 10.7 % | 34.4 % | 68.3 % | 0.315 |
| Uganda deaths | 9.4 % | 31.0 % | 66.5 % | 0.333 |

* **DRC cases** recover fastest in the first week — faster than last run (36.0 % against 32.4 %) —
  because the laboratory and alert-investigation steps both shortened inside EW33, but they still
  leave the largest four-week residual among the DRC metrics, because the missing tail is dominated
  by cases never confirmed at all in a system where Ituri's positivity is still climbing and 80–88 %
  of infection-prevention rings cannot be opened.
* **DRC deaths** drag in +1 and +2 (attribution needs the case confirmed first; community deaths —
  58 % of this week's — need a post-mortem swab after WHO's 8-day median onset→death) but end up
  **more complete** at +4 than cases. The ordering established two runs ago is retained and is
  consistent with the same-day companion permanent-undercount estimate, which also puts deaths well
  below cases (0.202 vs 0.392, `forecasts/underreporting/2026-08-18_full.csv`, same anchor).
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2` and
  `late_+3` far exceed `late_+1`: a re-introduction with onset mid-EW33 would be confirmed around
  day 10–17 and then wait for a dashboard that has not refreshed in 21 days, landing in week +2 or
  +3 far more often than in +1. Its `late_+1` fell again, from 0.160 to 0.106.

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset weeks. Under
exponential growth `G` of the true occurrence cohort, `R_W = I_W · Σ_k w_k/G^k` with `w_0 = 1−u0`,
`w_k = l_k` and a `>+4`-week tail `(1−p_perm) − Σ_{k≤4} w_k` placed at an effective lag of 5.5
weeks. **`R_W` is taken as the observed full-week EW33 report-date total** (658 cases / 366 deaths,
§3.1) rather than the `1/(1−q)`-inflated steady state used last run, which over-predicted report
volume by 19–43 % because the dump never fired.

| G | true EW33 cases | in EW33's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.98 | 872 | 111 | 492 | 269 |
| **1.10** | **1 043** | **133** | **589** | **322** |
| 1.22 | 1 202 | 153 | 678 | 372 |

| G | true EW33 deaths | in EW33's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.98 | 435 | 42 | 270 | 123 |
| **1.10** | **550** | **53** | **341** | **156** |
| 1.22 | 660 | 64 | 409 | 187 |

So roughly **490–680 EW33 cases and 270–410 EW33 deaths are expected to arrive as late reports
during 17 Aug – 13 Sep 2026** — overwhelmingly as ordinary daily confirmations belonging to earlier
onset, plus (on the observed 17–19-day cadence, now 24–25 days overdue) a possible further
provincial-database harmonisation of the 22 July type inside +1…+2. Uganda: implied late counts
≈ 0, the cohort being almost certainly empty. The implied EW33 deaths/cases ratio of 550/1 043 =
53 % tracks the reported series (EW33 partial 314/564 = 56 %; cumulative confirmed CFR
2 325/4 945 = 47.0 %); the excess over any plausible true CFR is the signature of post-mortem-
dominated ascertainment, i.e. of the *permanent case* undercount, not of backfill.

### Retrospective check of the 2026-08-11 forecast against what has since been observed

* **The EW32 volume was under-read by 11 %.** Last run extrapolated EW32 at ≈475–570 cases (central
  520) and ≈244–293 deaths (central 268); the realised figures are **579 cases and 304 deaths**.
  Cause: an anchor two days short of the week plus a `G` central of 0.95 against a realised ≈1.10.
  Both are corrected here (a full 6-of-7-day anchor and `G` central 1.10).
* **The direction of the pipeline call was wrong again — but in the opposite direction.** Last run
  raised `m` on EW32's collapse in alert investigation; EW33 shows that collapse was transient
  (80.5–100 % investigation of validated suspects). `m` therefore moves back **down**, roughly
  reversing last week's increase. Two consecutive reversals are themselves evidence that the
  week-to-week pipeline signal is noisy; the `s` priors are widened accordingly.
* **The batch-timing call was wrong for a third consecutive week.** Last run put ≈0.13 of the EW32
  cohort in the harmonisation channel on U(8, 38) days, ≈40 % of it inside week +1. EW33's labelled
  retrospective movement is **−1 net case and +3 deaths**. Response: `q` cut again for both metrics
  and the structural interpretation revised (continuous piecemeal reconciliation rather than a
  postponed dump), with the sensitivity of `still_unreported_+4` to the support published in §4.
* **The `+1` late fraction itself is still NOT directly checkable.** In report-date data a late
  report of an EW32 onset is indistinguishable from an on-time report of an EW33 onset, except when
  it comes through the batch channel and is labelled as such. This is a structural limitation of the
  published data, not an oversight, and it is why the delay PMF remains parametric.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.889 → **0.873** with the
  residual 0.338 → **0.309**; DRC deaths 0.920 → **0.903** with the residual 0.301 → **0.283**;
  Uganda 0.988 → **0.993** (cases) and 0.991 → **0.994** (deaths), both with materially later
  backfill and larger residuals because the dashboard is now 21 days stale.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed/re-verified **2026-08-18** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>. **Re-verified directly
   this run.** Reverse-time-hazard nowcasting; empirical delay PMF `ĝ_x = n_{+x}/N_{+x}` where `n_{+x}`
   are cases with delay = x and `N_{+x}` those with delay ≤ x, with the truncation adjustment as the
   telescoping product `î_t = N(t;C)/∏[1−ĝ_u]`; moving window `m` tested at 3, 6, 7, 8, 9 and 11
   weeks, **m = 7 best on the 3 Mar 2019 DRC Ebola snapshot (MAE 1.66, MSE 15.13, 95 % PI coverage
   95.34 %)**, m = 8 best on 10 Mar (MAE 1.85); sudden case surges handled "by replacing the last
   data point … as the **running median of the previous three data points**" — the rule applied in
   §3.2 — and 45-week outlier delays excluded; performance evaluated against "true incidence
   reported **eight weeks later**", with the authors noting no universal completeness threshold
   exists.
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   and preprint medRxiv 2025.08.14.25333653. "An empirically-driven **chain ladder** nowcasting
   method, based on the approach used by Wolffram et al. (2023) as a reference model in the German
   COVID Nowcast Hub", adapted from actuarial science, which "uses historical reporting patterns to
   estimate not-yet-reported cases"; reporting triangle with rows = reference time, columns = delay,
   "light shaded bars corresponding to the cases that have not yet been reported as of the latest
   reference time"; the authors "recommend tuning it for your context".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", PLOS Comput Biol 19(8):e1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394> ·
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC10446237/>. **Re-verified directly this run.**
   Quantitative scale check on right-truncation in a **strong** surveillance system: "**Same-day
   values covered 50–60 % of the ultimately reported hospitalizations**, with a slight upward trend
   over the study period"; "**Around 85 % were reached after 14 days**"; "even after 70 days, there
   were **upward corrections of more than 3 %**"; state-level spread "In Bremen (HB) it exceeded
   75 %, whereas it was below 50 % in Saxony (SN) and Hamburg (HH)". Also: empirically-based
   uncertainty (from the errors of past real-time nowcasts) outperformed model-based intervals — the
   justification for the wide parameter priors used here.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days from 26 Nov 2019; nowcasts
   failed "when the reported incidence abruptly changed over time" — the caveat that applies
   directly to §3.1's re-acceleration. (Publisher page 403s to automated fetch; figures confirmed via
   indexed search this run.)
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2)
   in September 2018** — basis for a long but shrinking tail. (Publisher page 403s to automated
   fetch; figures confirmed via indexed search this run.)
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "the median time from an alert of onset of illness to
   official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could again **not** be
   verified directly (paywalled), so it is again **not** used to anchor `m`.
7. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* 17(169):20200447 — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568> ·
   <https://royalsocietypublishing.org/rsif/article/17/169/20200447/36191/>. "**The uncertainty in
   the reporting delay is greatest in the most recently reported (last observed) weekly incidence
   data point; thus, we exclude the last weekly incidence data point in the analysis (lag of one
   week)**", using "a non-parametric actuaries method that adapts survival analysis for use with
   right truncated Ebola weekly incidence data by employing point estimation based on reverse time
   hazards". The excluded point is precisely the quantity estimated here.
8. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases"** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (arXiv 2405.08841, <https://arxiv.org/pdf/2405.08841>). Censoring, right truncation and dynamical
   bias must be handled jointly — motivates the within-week uniform occurrence day and the
   growth-corrected count arithmetic in §5.
9. **"Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC"** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/>. Independent benchmark for *date* rather than
   *report* incompleteness in EVD line lists: "in about **30 %** of the remaining records, either
   their dates of onset or removal were missing", requiring imputation. Directly comparable to
   INSP's 79.1 % onset-date completeness (§3.5).
10. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg Infect
    Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. "The median time from
    alert transmission to the arrival of the investigation team on site was **11 minutes (IQR
    10–15)**"; "an investigation was initiated within 2 hours … for **188 184 (96.6 %)** alerts".
    The alert step is not normally binding when the system works — which is why EW33's return to
    80.5–100 % investigation of validated suspects is read as a genuine acceleration and the dark
    provinces as genuine degradation.
11. **NEW this run — Carvalho CA. et al., "Delay in death reporting affects timely monitoring and
    modeling of the COVID-19 pandemic", *Cadernos de Saúde Pública* 37(7), 2021,
    doi:10.1590/0102-311x00292320** — <https://pubmed.ncbi.nlm.nih.gov/34406216/> ·
    <https://www.scielo.br/j/csp/a/hLW4yM3qKGBDk8kp9ZdxNCf/> (full record retrieved via the Europe
    PMC REST API). "Only **17.8 % of deaths were reported without delay or the day after, while
    40.5 % were reported more than 30 days late**"; "Nowcasting has proven somewhat effective in
    improving the quality of mortality data, but only at the peak of the pandemic". Quantitative
    support for the **death** channel being both later and heavier-tailed than the case channel —
    the basis for `s_deaths` ∈ U(0.80, 1.12) and for keeping a substantial `>+4`-week death tail.

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both WHO
   and INSP shade as incomplete. If the cohort were instead defined by *local notification* week
   (the reference implicit in the provincial databases and in INSP's notification-week curve),
   `unreported_this_week` would collapse to roughly the harmonisation weight alone (≈0.145 cases,
   ≈0.195 deaths). Stated explicitly for that reason.
2. **INSP is the only source for EW33.** Africa CDC's last brief in the repository is for 10 Aug and
   WHO's last external situation report has data as of 2 Aug, so five of the six EW33 days have **no
   independent cross-check**, and the authoritative WHO decomposition of the weekly increment that
   anchored `q` in the 2026-08-04 and 2026-08-11 runs is now three weeks old. If WHO's next report
   reveals a reconciliation inside EW33 that INSP did not label, `q` is understated.
3. **The batch channel: postponed or replaced?** The +1…+4 late fractions are published as a smooth
   PMF, but the lumpy channel fires discretely and has now been silent for 24–25 days against a
   17–19-day cadence, while small labelled reconciliations (Haut-Uélé 12 Aug, the single Makiso case
   15 Aug) continue. If a 22-July-scale harmonisation lands in week +2, the realised `late_+2` will
   be much larger than 0.137 and `late_+1`/`late_+3` correspondingly smaller; if the mechanism has
   been permanently replaced, `still_unreported_+4` is overstated. §4's sensitivity table bounds the
   effect on the residual at roughly ±0.02–0.05.
4. **The re-acceleration may be testing, not epidemiology.** EW33's +13.6 % on cases coincides with
   a ≈25 % rise in samples analysed, and Ituri's positivity rose rather than fell (20.8 % → 30.9 %).
   Testing scale-up both accelerates catch-up *and* surfaces older backlog, so part of EW33's
   report-date volume belongs to earlier onset weeks — which is exactly the confound this estimate
   cannot resolve from report-date data. Ref 4's nowcasts are documented to fail when incidence
   changes direction abruptly, and EW32→EW33 is such a change.
5. **The periphery is invisible, and it is growing.** Tshopo transmitted no alert data on 13, 14 and
   15 Aug; Bas-Uélé has transmitted none since becoming affected on 12 Aug; Haut-Uélé lost six
   points of control to a pay strike. These provinces are only ~5–7 % of confirmations today, but a
   province whose index case surfaced 11 days after onset and only post-mortem is precisely where a
   long delay tail hides. If their true share is larger than their reported share, both `s` and
   `p_perm` are understated.
6. **Deaths vs cases split.** Deaths of already-confirmed ETC patients report within a day, while
   community deaths (58 % of this week's) need a post-mortem swab after WHO's 8-day median
   onset→death interval, and burial teams reached only 65–80 % of alerts. The bimodality is absorbed
   into a wider `s`; an explicit two-component death model could shift `unreported_this_week` for
   deaths by ±0.04. The 130 Ituri treatment-centre deaths "to be allocated" are a *geographic*
   backlog, already inside the national totals, and are deliberately excluded from `q`.
7. **Two consecutive reversals of the pipeline-speed call.** `m` for DRC cases went 4.5–8.0
   (2026-08-04) → 5.0–8.5 (2026-08-11) → 4.6–8.0 (this run), each time on one week of INSP
   indicators. The week-to-week signal is noisy; the honest reading is that `m` has been roughly
   stable at a central 6.3–6.75 days for a month and that the intervals, not the point, carry the
   information.
8. **Onset-date completeness caps what any onset-week estimate can mean.** The last published figure
   is **79.1 %** (3 066 of 3 874 confirmed cases with vital status and onset date, data of 3 Aug),
   and no more recent one exists in the repository. Part of what is modelled as reporting delay is
   delay in *dating*, not in reporting — the same phenomenon ref 9 quantifies at ~30 % missing
   onset/removal dates for 2018–2020.
9. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the 42-day
   countdown having completed on 2 Aug, and its anchor is 19 days older than the week end. Its
   intervals are correspondingly wide and are compressed only by the [0,1] ceiling (`hi90` sits at
   the 0.998 clamp for `unreported_this_week`). Uganda rows must not be pooled or averaged with
   DRC's.
10. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains `p_perm`
    (never reported) *plus* the part of the delay tail beyond four weeks, and should be read as an
    **upper bound on the permanent undercount for this week's cohort**: DRC cases 0.309, DRC deaths
    0.283, Uganda cases 0.315, Uganda deaths 0.333.

    Against the **same-day companion permanent-undercount run**
    (`forecasts/underreporting/2026-08-18_full.csv`, separately estimated, **same anchor
    2026-08-15**: DRC cases `underreporting_rate` **0.392**, 90 % 0.247–0.540; DRC deaths
    **0.202**, 90 % 0.104–0.349) the **deaths** bridge behaves as it should — 0.283 > 0.202, the gap
    being the part of the delay tail that runs beyond +4 weeks. For **cases** the four-week residual
    (0.309) sits below the companion figure (0.392), as it did last run (0.338 vs 0.354). That is
    not an inconsistency to be smoothed away: the companion estimate is an **outbreak-cumulative**
    undercount dominated by April–May 2026, when about six weeks of transmission in Mongbwalu went
    entirely undetected and a retrospective record review surfaced community and hospital deaths
    never notified, whereas this residual applies to a **current-week** cohort in a system that now
    analyses 376–516 samples a day. The two refer to different cohorts and must not be differenced
    directly; the ordering that must hold is `still_unreported_+4 ≥ p_perm(current week)`, and with
    a current-week `p_perm` prior centred on 0.27 (cases) and 0.195 (deaths) it does. Note that the
    companion's *cumulative* case undercount **rose** this week (0.354 → 0.392) while this run's
    *current-week* recoverable delay **fell** — the two moving in opposite directions is exactly
    what one expects when a faster pipeline clears the recent cohort sooner while the historic
    deficit is revised upward.

    **Uganda is the exception and must not be read as a bridge.** The same-day companion gives
    Uganda deaths `underreporting_rate` **0.343** (anchor 2026-08-08), just above the 0.333 residual
    here — but that figure describes the **closed cumulative totals** (the one probable death of
    three never reclassified, 1/3 ≈ 0.333), not an EW33 occurrence cohort, which is almost certainly
    empty.

---

## 8. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 × `late_report_fraction`
  + 4 × `still_unreported_fraction`); header matches the specification exactly.
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row (checked programmatically in the script).
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly** at 3 dp
  (max |residual| 0.0000); `still_unreported` non-increasing in k.
* `horizon` is `0` for and only for `unreported_this_week`, `+1`…`+4` for the other two quantities.
* `forecast_date` 2026-08-18, `current_week_ending` 2026-08-16, `anchor_date` **2026-08-15** (DRC) /
  2026-07-28 (Uganda), horizon week-endings 2026-08-23 / 08-30 / 09-06 / 09-13 on every row.
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
* Script self-check output: `problems: 0`.
