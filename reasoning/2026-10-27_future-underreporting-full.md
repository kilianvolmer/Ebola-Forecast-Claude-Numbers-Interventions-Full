# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-27 (Tuesday) · **information cutoff** 2026-10-27T00:00Z
**current_week_ending** 2026-10-25 (epi week 43, Mon 19 Oct – Sun 25 Oct 2026)
**anchor_date** 2026-10-24 (Saturday) · **anchor** 9 964 confirmed cases / 4 841 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-10-27_full.csv` (18 rows, CRLF, header byte-identical to the 2026-10-20 file)
**Model code** `reasoning/code/2026-10-27_nowcast_delay_model.py`
(standard library only — no numpy/scipy in this environment; 120 000 parameter replicates, seed 20261027, delay probabilities evaluated analytically inside each replicate)
**Prior run scored against** `forecasts/future_underreporting/2026-10-20_full.csv` and `reasoning/2026-10-20_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this working tree; the previous run is read from the repository (§7).

This estimates **recoverable reporting delay (backfill)** for epi week 43: of the DRC cases and
deaths of that week **that will eventually be reported as confirmed**, what share was missing
from the report covering that week, and what share arrives as **late reports** in each of the
following four weeks. It is **not** a four-week count forecast, and it **excludes cases and
deaths that are never reported at all** — those belong to the separate underreporting task in
`forecasts/underreporting/`, handled in parallel by another agent.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

**The structural fact of this run is that the anchor falls one day short of the cohort week.**
`anchor_date` 2026-10-24 (Sat) < `current_week_ending` 2026-10-25 (Sun), so **epi week 43 is
observed 6 of 7 days** and the qualitative summaries reach **reporting day 24 October** (INSP
SitRep N°163, published 25 Oct). Every week-on-week comparison below is therefore made
**Mon–Sat against Mon–Sat**, and the implied-count arithmetic of §6 completes the week with an
explicitly drawn Sunday share. Horizon 0 is *defined* as "reported by Sunday 25 October" either
way, so the missing day changes the **evidence quality**, not the definition.

Against that, the week is genuinely two-sided and the two sides are **provincial**. The
Ituri-led front end improved more sharply than in any week of this run series — contact
follow-up **79.3 % → 84.5 %**, Ituri ring opening **52.6 % → ~72 %**, referral of investigated
suspects **47.8 % → 53.7 %** — and the laboratory expanded for a **third consecutive week**
(throughput **+15.7 %/day**, positivity **−0.88 pp**, tests per confirmed case **+9.3 %**,
national capacity **4 700 → >5 000** samples a day, a new laboratory at **Biakato inside the
Ituri epicentre axis**). But **North Kivu**, whose share of new confirmations rose
**32.2 % → 41.9 %** in one week, opened the first explicitly named day-scale backlog of the
series: **972 alerts carried over from the previous day** on 23 October, **626 of 2 074
unverified**, **85 of the 100 suspects left uninvestigated nationally**, a standing queue of
**44–57 bodies** awaiting family agreement, and **97.9 %** occupancy of its beds for suspected
cases. Two further facts frame the week: the national isolation census set a **new record
(1 130 on 22 October, mean +15.2 %)**, and INSP applied a **visible −10-case de-duplication to
its own cumulative on 21 October** — the first directly observed backward revision inside a
cohort week in this run series.

Net: **cases' `unreported_this_week` 0.800 → 0.797 with a thicker tail (`s4` 0.116 → 0.122);
deaths' 0.878 → 0.881 with `s4` 0.190 → 0.192.**

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°163 (reporting day 24 Oct) records 88 new confirmed cases and 38 confirmed deaths across Ituri, Nord-Kivu and Haut-Uélé; the outbreak remains active in eight provinces |
| Uganda, Kenya, Nigeria, and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-10-24** (156 dated rows). Last row **9 964 / 4 841**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date`
  carrying either cumulative metric is **2026-10-24**. `current_week_ending` is computed as the
  latest Sunday on or before 2026-10-27, i.e. **2026-10-25**. The script prints
  `cohort-week days missing: 2026-10-25` — **6 of 7 days observed**.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror was **not**
  re-downloaded this run (`downloaded_this_run: false`, `used_local_cache: false`), and its
  `latest_date` is **2026-10-21**, three days behind the anchor. **2026-10-22, -23 and -24
  entered through `insp_gap_fallbacks` / `insp_fallback`** (SitReps N°161, N°162, N°163), with
  values identical to the series.
* **The two blank cells still did NOT fill in.** `2026-10-07` and `2026-10-08` carry no
  cumulative case or death value, although the mirror has advanced from 2026-10-16 (last run) to
  2026-10-21. `insp_gap_fallbacks` shows the INSP parser still returning the spurious **4 / 2**
  for both days. **Third consecutive week: a durable hole in the mirror, confirmed.**
* `github_parser_conflicts` records **no new EW43-adjacent conflict**; the list still ends at the
  2026-10-11 mirror-vs-parser 9 066/9 065 discrepancy.
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession.** The log still
  ends at 2026-10-05.
* `report_history` in all four summary files now runs through `date_report 2026-10-25`,
  `file_name 2026-10-24_INSP_report.pdf`. **The newest reporting day covered by the qualitative
  summaries is Saturday 24 October**, i.e. the anchor day.

### 2.2 Backfill events directly observed

1. **A backward revision inside the cohort week — new, and the first of the series.** SitRep
   N°159 (20 Oct) prints cumulative **9 704**; SitRep N°160 (21 Oct) reports **71 new confirmed
   cases** that day, which would give 9 775, but prints cumulative **9 765**. INSP therefore
   applied a **−10-case de-duplication** to its own cumulative on that day, and a matching
   **−1 death** (narrative 41, series increment 40). The mirror — which is INSP's own processed
   series — carries 9 765, so this is INSP's correction and not a parser artefact. The whole
   week reconciles: the narrative daily increments sum to **422 cases**, the series increment is
   **412**, the difference is exactly that **−10**.
2. **The pipeline's own backfill remains asymmetric.** The mirror advanced five days, yet
   2026-10-07/08 are still blank.
3. **The Ituri attribution backlog is silent.** `context_summary` 67 — the **493 confirmed
   deaths "to be allocated" by health zone** — was **not republished at all during EW43** (its
   `report_history` still ends 2026-10-16). Parked, neither growing nor clearing; no new
   information.
4. **Downstream aggregators have caught up.** ECDC's public page, last updated
   **26 October 2026 16:30**, carries DRC **"as of 25 October 2026 (from data up until 24
   October)"** — **exactly the in-repo anchor date**, closing last week's one-day lag — and it
   **no longer carries** the "under continuous review and harmonisation" sentence the 2026-10-20
   run used as a `q` argument
   (<https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>,
   fetched 2026-10-27). **No current-outbreak figure is taken from the web**; this is a public
   coherence check only.

The published series is a **report-date cumulative**, so occurrence-date backfill is invisible in
it by construction (§3.9). What *is* visible is the pipeline's own behaviour — and this week it
showed, for the first time, a **negative** correction as well as the usual forward lags.

### 2.3 The cohort week reconciles on four axes

INSP SitReps N°158–N°163 (`spread_summary.json` entry 0; `npi_summary.json` entry 5;
`context_summary.json` entries 209, 215) against the series. Script §2:

| date | SitRep | cases | community | intra-CTE | deaths | samples | lab + | series Δcases |
|---|---|---|---|---|---|---|---|---|
| Mon 19 Oct | N°158 | 85 | 29 | 15 | 44 | 514 | 85 | 85 |
| Tue 20 Oct | N°159 | 67 | 23 | 18 | 41 | 462 | 67 | 67 |
| Wed 21 Oct | N°160 | **71** | 23 | 18 | **41** | 580 | 71 | **61** |
| Thu 22 Oct | N°161 | 51 | 12 | 18 | 30 | 545 | 51 | 51 |
| Fri 23 Oct | N°162 | 60 | 31 | 15 | 46 | 450 | 60 | 60 |
| Sat 24 Oct | N°163 | 88 | 26 | 12 | 38 | 512 | 88 | 88 |
| **EW43 M–S** | | **422** | **144** | **96** | **240** | **3 063** | **422** | **412** |

* **Axis 1** — community + intra-CTE deaths **144 + 96 = 240** against the series' **239**; the
  **+1** is the 21 October death correction. EW42's Mon–Sat closes **exactly**: 105 + 75 = 180.
* **Axis 2** — the narrative cumulative chain closes on the series on **five of six days**; the
  one exception is the **−10 de-duplication of 21 October** (§2.2.1), printed in full by the
  script.
* **Axis 3** — each day's confirmations equal that day's laboratory positives on **6 of 6 days**.
  The only divergence of the week is the cumulative correction of Axis 2.
* **Axis 4 (new this run)** — **provincial composition.** Ituri **224 (57.7 %) → 219 (51.9 %)**;
  Nord-Kivu **125 (32.2 %) → 177 (41.9 %)**. **Nord-Kivu's share of new confirmations rose
  +9.7 pp in one week**, and Nord-Kivu is precisely the province carrying this week's
  verification, investigation, burial and reporting backlogs. This replaces the previous run's
  Axis 4 (deceased-person laboratory positives vs the community channel), which EW43's reports do
  not publish in comparable form.

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°163
(reporting day 2026-10-24). Entries relied on: `npi_summary` **5** (daily samples analysed and
positives by province, and WHO's 19 Oct laboratory-network statement); `context_summary`
**18** (contact follow-up), **19** (points of entry), **29** / **265** / **276** (laboratory
positivity, backlog and decentralisation), **62** (bed occupancy), **63** (Ituri post-mortem
sampling refusals), **67** (Ituri "deaths to be allocated"), **70** (national safe-burial
performance and WHO's 95 % completion claim), **118** (WHO's trend analysis), **134** (North
Kivu reporting completeness and the 972-alert carry-over), **150** (Haut-Uélé reporting),
**157** (care outside standards-compliant structures), **182** (North Kivu family refusals),
**194** (pillar reporting completeness), **209** (national alert cascade), **215**
(investigation-to-referral gap), **237** (Ituri rings and decontamination), **242** (contact
denominator instability), **262** (armed attack on a point of control); `spread_summary`
**0** (daily national SitRep narrative); `pharma_summary` 69 (vaccination cadence, context on
reporting rhythm only).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The cohort week is observed 6 of 7 days

`anchor_date` = Sat 24 Oct, `current_week_ending` = Sun 25 Oct. The EW43 report-date increment
read off the series is **412 cases / 239 deaths over six days**. Every comparison below is
6 days against 6 days; §6 completes the week with a drawn Sunday share.

*What this adds back:* the weekend-share completion risk that the 2026-10-20 run was free of.
It enters the **implied counts only**, and the script scores the previous rule's error (§7.2).

### 3.2 Report-date weekly increments: cases plateau, deaths jump

| week | Δcases 7 d | Δdeaths 7 d | **Δcases Mon–Sat** | **Δdeaths Mon–Sat** |
|---|---|---|---|---|
| EW39 | 383 | 192 | 334 | 169 |
| EW40 | 487 | 224 | 428 | 190 |
| EW41 | 463 | 233 | 375 | 188 |
| EW42 | 486 | 221 | **389** | **180** |
| **EW43** | — | — | **412** | **239** |

Like-for-like: **cases +5.9 %, deaths +32.8 %**. WHO's own 21-day read (in-repo
`context_summary` 118, data of 19 Oct) is **+10.4 % confirmed cases and +7.5 % confirmed
deaths**, with **Nord-Kivu +22.6 %** against **Ituri +3.7 %**, and describes a "renewed
intensification".

**Dynamical-bias consequence.** Charniga et al. 2024 (re-verified directly 2026-10-27): right
truncation "biases the incubation period and serial interval toward shorter intervals"; "during
the increasing phase of an epidemic, patients with short delays are overrepresented in the
recent data"; "when the epidemic is decreasing, patients with long delays are overrepresented".
The epidemic is in an **increasing phase on both metrics**, so the naive read of the delay is
biased **short** and the correction says **lengthen** — weakly for cases (about **+0.8 %** on
`m_cases`; a 5.9 % rise is a weak signal) and more strongly for deaths, where the one-week move
is **+32.8 %**.

### 3.3 The laboratory signal points "short" for a THIRD consecutive week

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), six published days
each:

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW42 (12–17 Oct) | 2 647 | 441.2 | 388 | 14.66 % | **6.805** |
| **EW43 (19–24 Oct)** | **3 063** | **510.5 (+15.7 %)** | 422 | **13.78 % (−0.88 pp)** | **7.434 (+9.3 %)** |

A rising testing denominator at falling positivity with more tests per confirmed case is the
"expansion" signature, pointing to a **shorter** delay. The sequence of this indicator is now
EW38 long → EW39 short → EW40 long → EW41 short → EW42 short → **EW43 short**: the **third
consecutive confirmation**, and this move is **about three times EW42's**. The half-weight
damping rule introduced on 2026-10-13 is therefore **raised to 0.7 weight** — the single
methodological change of this run (§7.4).

Capacity remains far from binding: WHO (in-repo, `npi_summary` 5 / `context_summary` 276, data
of 19 Oct) records **26 active laboratories with combined reported capacity now above 5 000
samples a day** against >4 700 on 4 October, **the newest established at Biakato in Mandima
health zone — inside the Ituri epicentre axis**. Utilisation 510.5 / 5 000 ≈ **10.2 %**. The
binding constraint is flow and result return, which is what `m` represents, and WHO still lists
**turnaround-time monitoring** among the gaps open.

### 3.4 The alert cascade: referral up, investigation and verification down with a named backlog

INSP national daily figures (`context_summary` 209, 215, 134), Mon–Sat each week:

| | validated | investigated | **inv %** | transferred | **ref %** |
|---|---|---|---|---|---|
| EW42 | 3 180 | 3 105 | **97.6 %** | 1 483 | **47.8 %** |
| **EW43** | **3 124** | **2 892** | **92.6 % (−5.1 pp)** | **1 554** | **53.7 % (+6.0 pp)** |

**Uninvestigated suspects in the week: 75 → 232 (×3.1.)** Alert verification is published on only
three of the six cohort days (19, 20, 23 Oct): **97.2 % (6 d) → 92.3 % (3 d)**.

**The single hardest fact of the week:** on **23 October Nord-Kivu left 626 of its 2 074 alerts
unverified, including 972 alerts carried over from the previous day**, and **85 of the 100
suspects left uninvestigated nationally** were in that province (34 of 49 again on 24 October)
(`context_summary` 134, 209, 215). This is the **first explicitly named day-scale backlog in the
alert stream** of this run series — a queue measured in days, not a coverage percentage.

Pillar reporting deteriorated alongside it (`context_summary` 194): the provincial alert table
covered **seven provinces on 20 October, five on 21–23 and four on 24 October**; Haut-Uélé's
case-management data did not reach the national report on 24 October; only **10 of Ituri's 28
health zones (35.7 %)** transmitted community-engagement data.

### 3.5 Contact follow-up: the clearest front-end improvement of the series

`context_summary` 18, national daily rate:

| | 19 | 20 | 21 | 22 | 23 | 24 Oct | mean |
|---|---|---|---|---|---|---|---|
| EW43 | 77.8 | 79.7 | 84.8 | 89.1 | 88.4 | 87.1 | **84.48 %** |
| EW42 (12–17 Oct) | 77.6 | 81.8 | 78.0 | 79.2 | 79.1 | 80.0 | **79.28 %** |

**+5.20 pp — the largest weekly gain recorded in this run series.** Bunia, which collapsed to
26.0 % on 18 October, recovered to **38.8 %** on 19 October and then dropped out of the critical
list; Ituri reached **86–94 %** on 21–24 October.

**Caveat, load-bearing** (`context_summary` 242): the denominator is not comparable day to day —
**30 130 → 33 736 → 28 067 → 36 218 → 37 552** contacts across six, five, five and four
reporting provinces — and the 23 October report gives **two different numerators for the same
day** (88.4 % and 88.1 %). Precision beyond ~1 pp is not real. WHO's own weekly read for
12–18 October points the **opposite** way (81.4 % → 79.0 %, workload +18.1 %), but it covers the
*previous* week, so the two do not conflict.

Ituri's **ring opening** moved with it (`context_summary` 237): **52.6 % → 21/31, 29/46, 25/41,
24/29, 35/38 = 134/185 = 72.4 %** on the days publishing ratios (plus 76.3 % on 19 October), an
improvement of roughly **+20 pp**.

### 3.6 Deaths: the collection queue worsened on both channels

**The community post-mortem channel.** On the common burial-alert denominator
(`context_summary` 70, 63):

| Ituri | burial alerts | burials performed | bodies swabbed | swabs / alert |
|---|---|---|---|---|
| EW42 (12–18 Oct) | 686 | 461 (67.2 %) | 488 | **71.1 %** |
| **EW43 (19–24 Oct)** | **442 / 366\*** | **293 (66.3 %)** | **245** | **66.9 % (−4.2 pp)** |

\* burial completion uses the five days publishing alerts and burials; swabs per alert uses the
four days publishing both alerts and swabs (23 October publishes neither).

North Kivu's carry-over persists and lengthened: **44 (19 Oct), 57 (20 Oct), 50 (24 Oct)** safe
and dignified burials carried to the following day "for want of the families' agreement"
(`context_summary` 182) — against EW42's 40–50 — and, **new this week, bodies that could not be
swabbed at Vuhovi (19 Oct) and Musienene (20 Oct)** for community/family resistance. **In EW42
North Kivu recorded no sampling failure at all, and that was the explicit reason the 2026-10-20
run held `m_com` back. It is gone** (§7.6).

**Disagreement with the series, recorded and *not* used as a week-on-week move.** WHO reports
(`context_summary` 70) national safe-burial completion rising from **~81 % in early October to
95 % by 19 October** on a three-day moving average, with requests averaging ~180 a day against
140 in September. That cannot be reconciled with INSP's own daily provincial figures (Ituri
**58.6–73.9 %** completion across EW43), and WHO's own text still lists unsuccessful burials,
delayed interventions and incomplete body swabbing as persisting. The INSP daily series is used.

**The intra-treatment-centre channel — the capacity squeeze returned and set a record.**

* national **isolation census** (series column `national_suspected_cases_in_isolation`),
  Mon–Sat mean **913.8 → 1 052.8 (+15.2 %)**, with **1 130 on 22 October — a new record**,
  above the 1 066 of 6 October;
* North Kivu's share of patients **outside treatment and transit centres**: **27.8 % → 29.5 %
  (+1.6 pp)**, peaking at **34.8 %** on 19 October (`context_summary` 157);
* North Kivu's **beds for suspected cases 90.1 %, 84.9 %, 91.7 % and 97.9 %** occupied over
  21–24 October — effectively saturated — with overall occupancy 84.9 % (`context_summary` 62);
* **Bas-Uélé's three confirmed-case beds 100 % occupied** with **86 → 106 → 118** suspects held
  in ordinary health establishments.

This is the same squeeze that drove the 2026-10-13 run's +6.0 % on `m_cte` and that the
2026-10-20 run partly unwound as "a one-week spike". **It came straight back, harder** (§7.5).
Against it: **Ituri's own bed occupancy is only 38–40 %**, so the squeeze is provincial, not
national — which is why the move is capped at +4.0 %.

**Channel weights.** The community share of confirmed deaths on the like-for-like Mon–Sat basis
went **58.3 % → 60.0 %**; on the 7-day basis EW41 was 67.4 % and EW42 61.1 %. **Both channels
surged** (community 105 → 144, **+37.1 %**; intra-CTE 75 → 96, **+28.0 %**), so the death jump is
not a composition artefact. The band has settled lower, around **58–67 %**.

### 3.7 The batch channel: the case lumpiness bound rises again

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running median
of the previous three data points"; the excess is an *upper bound* on the day's batch content),
computed by the script with 16/17/18 Oct as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW42 (7 d) | — | — | 43 / 487 = 0.088 |
| **cases EW43 (6 d)** | **85**, 67, 61, 51, 60, **88** | **18, 0, 0, 0, 0, 28** | **46 / 412 = 0.112** |
| deaths EW42 (7 d) | — | — | 24 / 221 = 0.109 |
| **deaths EW43 (6 d)** | **44**, 41, 40, 30, **46**, 38 | **18, 0, 0, 0, 6, 0** | **24 / 239 = 0.100** |

The **case** bound rises again (0.043 → 0.088 → **0.112** over three weeks); the **death** bound
eases slightly.

### 3.8 The Sunday rhythm — needed for §6, and a live short-delay signal

| week ending | Sunday share, cases | deaths |
|---|---|---|
| 2026-09-27 | 12.8 % | 12.0 % |
| 2026-10-04 | 12.1 % | 15.2 % |
| 2026-10-11 | **19.0 %** | **19.3 %** |
| 2026-10-18 | **20.0 %** | **18.6 %** |
| mean, EW31–EW42 | **13.5 %** | **15.6 %** |

The flat expectation is 14.3 %. **Sunday has turned from a dip into a catch-up day**, and the
2026-10-20 run scored a 12.3 % rule as undershooting EW41 by **7.7 %**. §6 therefore draws the
Sunday share over **U(0.12, 0.21)**, centre **0.165** — spanning both regimes — rather than
using a point rule.

### 3.9 Why `q` does not fall to zero, and why it does not rise far either

**For `q`:**

* the case lumpiness bound rose again to **0.112** (§3.7);
* the last **full provincial harmonisation was 22 July**, now **94 days** before the anchor
  against an observed cadence of 17–19 days; `b_h` follows it up to 94;
* **2026-10-07/08 survived a mirror advance** from 2026-10-16 to 2026-10-21 — durable, third
  week;
* INSP applied a visible **−10-case de-duplication** on 21 October (§2.2.1);
* Ituri's **493-deep unallocated-death block** is still parked.

**Against `q`, new this week:**

* that −10 correction took **days, not weeks**: part of the harmonisation route is fast and does
  not belong in a 6-to-94-day batch channel;
* **ECDC has dropped** the "under continuous review and harmonisation" sentence and **closed its
  lag to the in-repo anchor from one day to zero** (§2.2.4).

`q_cases` therefore rises only modestly (midpoint 0.097 → 0.102) and `q_deaths` is held roughly
flat (0.1325 → 0.127, following its own eased bound).

**Why quiet weeks do not mean "no backfill".** The published series is a **report-date
cumulative**: a late report for an EW43 occurrence appears inside the *report-date increment of a
later week*, never as a visible revision to EW43. `q` captures only the *additional*, lumpy
harmonisation route. The routine delay — which carries ~90 % of the mass — is invisible in this
series by construction, which is why the delay distribution must be specified from pipeline
evidence and external benchmarks rather than read off a reporting triangle.

### 3.10 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public onset-by-delay
  matrix for this outbreak and no published onset-date curve. The delay PMF is *specified*, not
  *estimated*. **This remains the dominant uncertainty.**
* **No turnaround-time series.** WHO still names turnaround-time monitoring as a gap, so the
  single most direct measurement of `m` is absent; §3.3 is a *proxy*.
* **No onset-to-report gap** is published by INSP or WHO.
* **The cohort week's Sunday is not observed at all**, so the week's own completion is an
  inference (§6).
* **Alert verification is published on only 3 of the 6 cohort days.**
* **The alert and contact denominators are not comparable day to day**: the provincial alert
  table covered seven provinces on 20 October, five on 21–23 and **four** on 24 October
  (`context_summary` 194, 209, 242).
* **The reports remain internally inconsistent in places**: two different numerators for the
  23 October contact follow-up; Bas-Uélé publishing a 99.5 % follow-up rate while transmitting no
  alert data at all.
* **WHO's 95 % safe-burial completion cannot be reconciled with INSP's daily provincial figures**
  (§3.6); the disagreement is recorded and the INSP series is used.
* **Security and access** enter only as incident counts (an armed attack on a point of control
  killing a response worker at Kalunguta, a burial team assaulted, the Bole Bole transit centre
  suspended); their contribution to the delay tail cannot be separated out.
* **Composition cannot be separated from timing**: the death jump is part Nord-Kivu's higher
  published case fatality and part a collection queue clearing (§6), and the permitted evidence
  does not let me split them.
* **The never-reported fraction is out of scope here** and is estimated separately.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and
nowcasting benchmarks (§8), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 19 Oct … 6 = Sun 25 Oct,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW43's own report iff `j + D <= 6` (the report covering through Sun 25 Oct); present
by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: **120 000 replicates, seed 20261027**. The script asserts
both identities and the pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median
and the target built from the **rounded** published `u0` and `l_k` medians, which makes the
identities exact **in the written file** while preserving the Monte Carlo interval widths; the
cross-row ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column. The shifts
this run (printed by the script) are **cases +0.0013, +0.0059, +0.0058, +0.0055** and **deaths
+0.0002, +0.0007, +0.0007, +0.0015** for k = 1…4. The raw Monte Carlo medians of
`still_unreported_+4` are therefore **0.1165** (cases) and **0.1905** (deaths) against the
published **0.122** and **0.192**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h |
|---|---|---|---|---|
| **DRC cases** | U(4.72, 8.08) | U(0.78, 1.22) | U(0.046, 0.158) | U(56, 94) |
| **DRC deaths — community** | U(8.55, 13.29) | U(0.96, 1.37) | U(0.062, 0.192) | (same) |
| **DRC deaths — intra-CTE** | U(6.64, 9.36) | U(0.56, 0.90) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.55, 0.68) | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-10-20 | **2026-10-27** | basis |
|---|---|---|---|
| cases `m` | U(4.85, 8.05) | **U(4.72, 8.08)** (midpoint 6.45 → **6.40 d**, −0.8 %; range widened 3.20 → 3.36 d) | **For shortening (≈ −5.0 %):** contact follow-up **79.3 → 84.5 % (+5.20 pp)**, the largest weekly gain of the series, with Bunia off the critical list; Ituri ring opening **52.6 → ~72 % (+20 pp)**; referral of investigated suspects **+6.0 pp**; and the laboratory expansion signature for a **third consecutive week** (throughput **+15.7 %/day**, positivity **−0.88 pp**, tests per confirmed case **+9.3 %**, capacity 4 700 → >5 000 a day, a new laboratory at **Biakato inside the Ituri epicentre axis**) — three confirmations in a row raise the damping weight on that indicator from 0.5 to **0.7**. **Against (≈ +4.2 %):** investigation **97.6 → 92.6 % (−5.1 pp)** with **232** uninvestigated suspects against 75 and a named **972-alert Nord-Kivu carry-over**; pillar reporting falling from seven to **four** reporting provinces; the dynamical-bias correction (+0.8 %, §3.2); a back-end isolation squeeze at a record census (+0.3 %). **Decisive, and why this is a near-wash rather than a clear shortening:** Nord-Kivu's share of new confirmations rose **+9.7 pp** in one week, and Nord-Kivu is precisely the province carrying every backlog, while the improvements are concentrated in Ituri, whose share is falling. |
| cases `s` | U(0.76, 1.20) | **U(0.78, 1.22)** | Widened a further 0.02 at both ends. EW43's daily counts (85, 67, 61, 51, 60, 88) swing *less* than EW42's 2.4×, but the delay distribution is now an explicit **mixture of two provincial regimes** — an Ituri pipeline improving on every front-end indicator and a Nord-Kivu pipeline running a multi-day alert backlog — and that between-province heterogeneity belongs in the dispersion, not the median. The unobserved Sunday adds to it. |
| cases `q` | U(0.042, 0.152) | **U(0.046, 0.158)** (midpoint 0.097 → **0.102**) | Running-median bound **0.088 → 0.112**; 2026-10-07/08 still blank after the mirror advanced to 2026-10-21 (third week); harmonisation **94 days** overdue; and the **−10-case de-duplication of 21 October**, the first directly observed backward revision of the series. **Held back** because that correction took **days**, not weeks, and because ECDC dropped the "continuous review and harmonisation" language while closing its lag to zero. |
| deaths `m_com` | U(8.38, 13.03) | **U(8.55, 13.29)** (midpoint 10.71 → **10.92 d**, +2.0 %) | Ituri swabs per burial alert **71.1 → 66.9 % (−4.2 pp)** on the common denominator, burial completion 67.2 → 66.3 %; North Kivu's family-consent queue **lengthened to 44–57 bodies a day**; and — the reason this is larger than last week's +1.0 % — **North Kivu recorded actual sampling failures** (Vuhovi 19 Oct, Musienene 20 Oct) where in EW42 it recorded none, falsifying the 2026-10-20 run's explicit hold-back. The dynamical-bias correction points the same way and harder here (community deaths **+37.1 %**). WHO's 95 % completion claim is **not** used (§3.6). |
| deaths `s_com` | U(0.95, 1.35) | **U(0.96, 1.37)** | Widened a touch again: a 44–57-body queue held for family agreement, now combined with outright swab refusals, lengthens the **right tail** without moving the median. |
| deaths `m_cte` | U(6.38, 9.00) | **U(6.64, 9.36)** (midpoint 7.69 → **8.00 d**, +4.0 %) | **The 2026-10-20 partial unwind is reversed.** Isolation census **+15.2 %** to a mean of 1 053 with a **new record 1 130** on 22 October; North Kivu outside the dedicated network **+1.6 pp** (peak 34.8 %); its suspect beds at **90.1, 84.9, 91.7, 97.9 %** occupancy; Bas-Uélé's three confirmed-case beds 100 % occupied with **86 → 106 → 118** suspects in ordinary establishments. **Capped at +4.0 %** (not the +6.0 % of 2026-10-13) by the lesson carried forward and because **Ituri's own occupancy is only 38–40 %** — the squeeze is provincial. |
| deaths `s_cte` | U(0.56, 0.90) | **U(0.56, 0.90)** (unchanged) | The intra-treatment-centre return path remains the tightest, least dispersed component. |
| deaths `w_com` | U(0.55, 0.70) | **U(0.55, 0.68)** (midpoint 0.625 → **0.615**) | Community share of confirmed deaths: EW41 67.4 %, EW42 61.1 % (7-day), **EW42 58.3 % → EW43 60.0 %** on the like-for-like basis. The band has settled around 58–67 %, so the upper end comes down while the lower end holds. |
| deaths `q` | U(0.065, 0.200) | **U(0.062, 0.192)** (midpoint 0.1325 → **0.127**) | Essentially flat. The death lumpiness bound **eased 0.109 → 0.100** and the Ituri 493-block was **not republished at all** during EW43. Stays well above `q_cases` because that block is still parked, because the one observed full harmonisation (22 Jul) moved deaths **+22.8 %** against cases **+14.5 %**, and because a **+32.8 %** one-week jump in reported deaths is itself the signature of a collection queue clearing in lumps. |
| `b_h` | U(56, 88) | **U(56, 94)** | Upper end tracks the elapsed interval since the last full provincial harmonisation (**22 Jul → 24 Oct = 94 days**); lower end unchanged, staying above van de Kassteele et al.'s D ≈ 42 d (~99 % complete in six weeks in a **strong** European system). Under the eventually-reported denominator the >+4-week residual is driven almost entirely by this tail, so `b_h` is drawn rather than fixed. |

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-10-20 run |
|---|---|---|---|
| DRC cases | **10.73 d** | **13.77 d** | 10.60 / 13.35 |
| DRC deaths | **17.50 d** | **20.42 d** | 16.96 / 19.88 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). **The comparable quantity is the routine
mean**, and this run's **10.73 d sits 7.5 % below that point estimate** — closer to it than
either of the last two runs. The **mixture** mean of 13.77 d sits ~16 % above the CI's upper
bound; that entire excess is the lumpy channel, pinned to a harmonisation now **94 days overdue**
and a 493-deep unallocated death block, in an outbreak more than twice the size of the 2018–19
one. **This is the largest single level-uncertainty in the run** and is why `q` is drawn over a
wide range rather than fixed (§4.4 shows it is also a main driver of `s4`).

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
re-fetched 2026-10-27 and **unchanged**) uses an **onset-to-report Gamma with implied mean ≈ 4
days** and an **onset-to-death delay (two convolved Gammas) with implied mean ≈ 13 days**, from a
Bayesian reanalysis of the 2012 Isiro line list. Report-as-confirmed sits downstream of
admission (testing, result return, consolidation), so a routine case mean of 10.7 d and a death
mean of 17.5 d are consistent with those anchors. **No current-outbreak count is taken from that
page.**

### 4.4 Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.798** | **0.117** |
| cases `m` held at 2026-10-20's U(4.85, 8.05) | 0.799 (+0.002) | 0.117 (+0.001) |
| cases `m` lengthened to U(4.95, 8.31) (+3 %) | 0.805 (+0.008) | 0.120 (+0.004) |
| cases `s` held at U(0.76, 1.20) | 0.800 (+0.002) | 0.114 (−0.003) |
| cases `q` held at U(0.042, 0.152) | 0.796 (−0.001) | 0.114 (−0.003) |
| `b_h` held at U(56, 88) | 0.798 (0.000) | 0.115 (−0.002) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.798 (0.000) | **0.086 (−0.030)** |
| **baseline (DRC deaths)** | **0.881** | **0.190** |
| deaths `m_com` held at U(8.38, 13.03) | 0.879 (−0.002) | 0.188 (−0.002) |
| deaths `m_cte` held at U(6.38, 9.00) (no squeeze reversal) | **0.878 (−0.003)** | 0.189 (−0.001) |
| deaths `w_com` held at U(0.55, 0.70) | 0.881 (−0.000) | 0.192 (+0.001) |
| deaths `q` held at U(0.065, 0.200) | 0.882 (+0.001) | 0.193 (+0.003) |
| deaths `b_h` held at U(56, 88) | 0.881 (0.000) | 0.189 (−0.002) |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.005 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline barely responds to the `m` judgement at this week's size** — reverting
`m_cases` alone moves `u0` by +0.002, and a full +3 % lengthening would move it only +0.008, so
the near-wash of §4.2 costs little either way. **The case tail is the live part**: `s4` moved
+0.006 this week, and the sensitivity attributes ~0.003 to `q_cases` and ~0.002 to `b_h` —
exactly where the evidence moved (§3.7, §3.9). **The death headline is led by `m_cte`**: without
this run's reversal of the capacity unwind, `u0` would be 0.878 — identical to last week's — so
**that single judgement is the whole of the death-side change.** The `b_h at U(42,46)` row shows
what a strong-surveillance assumption would do: `s4` would fall to 0.086 with `u0` unchanged —
the horizon-0 number is robust to the tail assumption, the +4 residual is not.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.797** (0.732 – 0.854) | 0.396 | 0.160 | 0.076 | 0.043 | **0.122** (0.072 – 0.177) |
| **deaths** | **0.881** (0.850 – 0.910) | 0.342 | 0.190 | 0.098 | 0.059 | **0.192** (0.142 – 0.241) |

Cumulative `still_unreported` medians:

| metric | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | **0.401** | **0.241** | **0.165** | **0.122** |
| deaths | **0.539** | **0.349** | **0.251** | **0.192** |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **49.7 %** | 69.8 % | **84.7 %** | 0.122 |
| deaths | **38.8 %** | 60.4 % | **78.2 %** | 0.192 |

**Reading the numbers.** About **80 % of epi week 43's eventually-reported cases** and **88 % of
its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6.4 days against occurrence days spread across the
week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **just under half the gap closes within one week** and **84.7 %
within four**, leaving about an eighth of the cohort arriving later than four weeks. Deaths start
slower (38.8 % in +1) and stay slower throughout (78.2 % within +4, residual 0.192), because
death ascertainment runs through the post-mortem swab → burial team → laboratory →
consolidation chain, and that chain still carries ~61 % of the weight while North Kivu holds a
standing queue of 44–57 bodies and Ituri's post-mortem sampling is defeated on roughly a third of
its burial alerts.

The case profile is **steeply front-loaded** (0.396, 0.160, 0.076, 0.043) — a fast 1–2-week
laboratory catch-up — but its **tail thickened again** (0.122 against 0.116 last week and 0.101
the week before), which is the batch channel reasserting itself for a second consecutive week.
The death profile is **flatter and longer-tailed** (0.342, 0.190, 0.098, 0.059 with a 0.192
residual), which is the two-component model doing its job: the intra-CTE share (40.0 % of
deaths, the highest of the series) reports faster from inside the system, while the community
share drags — and this week the intra-CTE channel itself slowed, because the system it reports
from is at a record occupancy.

Empirically this shape is conservative in the right direction: Wolffram et al. (§8 ref 3,
re-verified this run) found that in **Germany** same-day values covered only 50–60 % of
ultimately reported hospitalizations, "around 85 % were reached after 14 days", and upward
corrections of more than 3 % were still occurring "even after 70 days", with teams' chosen
maximum delays of ~40 days judged "may have been too low". A ~12 % (cases) / ~19 % (deaths)
residual beyond four weeks in DRC is modest against that benchmark.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **EW43 is observed 6 of 7 days**, so
`R_W` must first be completed.

**Sunday-share completion.** Drawn over **U(0.12, 0.21)**, centre **0.165** — spanning the
long-run mean of EW31–EW42 (cases 13.5 %, deaths 15.6 %) and the inverted last-two-week regime
(cases 19.5 %, deaths 18.9 %). The centre sits well above the long-run mean because the
2026-10-20 run scored a 12.3 % rule as undershooting EW41 by **7.7 %** (§7.2).

| | Mon–Sat observed | completed week (centre) | range |
|---|---|---|---|
| cases | 412 | **493** | 468 – 522 |
| deaths | 239 | **286** | 272 – 303 |

`G` is centred **1.05 on [0.88, 1.30]** (last run: 1.00 on [0.85, 1.18]). References: the
realised EW42 → EW43 Mon–Sat report-date ratios **1.059** (cases) and **1.328** (deaths), and
WHO's 21-day read of a renewed intensification (+10.4 % cases, +7.5 % deaths). **The death ratio
sits above the whole of last run's `G` interval**, which is why it is re-centred up and widened
on the high side.

| | G = 0.88 | **G = 1.05** | G = 1.30 |
|---|---|---|---|
| cases: eventually-reported EW43 cohort | 383 | **537** | 725 |
| — in EW43's own report | 78 | **109** | 147 |
| — arriving late, +1…+4 | 258 | **362** | 489 |
| — arriving later than +4 | 47 | **65** | 88 |
| deaths: eventually-reported EW43 cohort | 207 | **319** | 473 |
| — in EW43's own report | 25 | **38** | 56 |
| — arriving late, +1…+4 | 143 | **220** | 326 |
| — arriving later than +4 | 40 | **61** | 91 |
| **implied cohort CFR** | 54.1 % | **59.5 %** | 65.3 % |

**Reading the implied CFR — a diagnostic and a limitation.** ~59 % at the central `G` sits far
above the series' crude cumulative **48.6 %** (4 841 / 9 964) and above EW42's own report-date
ratio of 45.5 %. It is **not** a model artefact: EW43's own report-date ratio is
**239 / 412 = 58.0 %**, because deaths rose +32.8 % while cases rose +5.9 %. Two readings, both
partly true and **not separable with the permitted evidence**:

1. **composition** — Nord-Kivu, whose published case fatality is 56.1 % against the national
   48.6 %, took **41.9 %** of the week's confirmations against 32.2 % the week before; and
2. **backfill** — part of EW43's death increment is the collection queue clearing for deaths that
   **occurred in earlier weeks** (North Kivu's 44–57-body carry-over, Ituri's unswabbed bodies),
   which inflates `R_W` for deaths relative to the EW43 occurrence cohort.

A constant-`G` identity cannot represent a one-off catch-up surge, so **the death column of this
table is the least reliable part of it.** Reading (2) is itself evidence *for* the long death
delay and the lumpy death channel the model already carries, and is why `deaths_q` stays well
above `q_cases`. None of this feeds the published fractions.

---

## 7. Comparison with the 2026-10-20 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous run was read from the
repository. Published then: cases `u0` 0.800 / `s4` 0.116; deaths `u0` 0.878 / `s4` 0.190.

**What can and cannot be scored.** The published series is a report-date cumulative, so
occurrence-date backfill for EW42 is invisible in it by construction: a late EW42 report appears
inside a *later* reporting week's increment, never as a revision to EW42. What is scorable is
(a) the growth interval, (b) the completion rule, (c) each judgement call against the next
week's evidence, and (d) the pipeline diagnoses.

1. **Its growth interval is the first clear miss in several runs.** It set `G ∈ [0.85, 1.18]`
   central 1.00. Realised EW42 → EW43 Mon–Sat report-date ratios: cases **1.059** (inside, above
   centre) and deaths **1.328** — **outside the interval on the high side**. `G` is re-centred to
   **1.05** and widened to **[0.88, 1.30]**, asymmetrically on the death side.
2. **Its completion rule was not exercised** (its anchor fell on the cohort week's last day). Its
   *scoring* of the 2026-10-13 rule stands and is used: a 12.3 % Sunday share undershot by 7.7 %,
   so this run's Sunday-share prior is centred at **16.5 %**, not 12–13 % (§6).
3. **Its `m_cases` lengthening (+2.4 %) was half right.** The specific deterioration it cited was
   largely a one-week dip — contact follow-up came back **+5.20 pp** and Ituri ring opening by
   ~+20 pp. But a **different** front-end failure opened in its place: investigation **−5.1 pp**
   with **232** uninvestigated suspects and a named **972-alert Nord-Kivu carry-over**. **Lesson
   taken: judge the front end province by province, not nationally** — which is why Axis 4 is now
   a compositional check (§2.3) and why `m_cases` moves only −0.8 % with a **wider** range.
4. **The laboratory damping rule cost it — and is changed.** The 2026-10-13 run introduced a
   half-weight damping after the indicator flip-flopped for four weeks. It has now pointed the
   same way for **three consecutive weeks** (EW41, EW42, EW43), with EW43's move about three
   times EW42's. **The damping weight is raised from 0.5 to 0.7. This is the single
   methodological change of this run.**
5. **Its `m_cte` partial unwind (−3.3 %) was wrong-footed.** It judged the 2026-10-13 capacity
   squeeze "a one-week spike" on a census falling 3.8 % off its record. Within days the census set
   a **new record (1 130 on 22 Oct, mean +15.2 %)**, North Kivu's share outside the dedicated
   network widened again and its suspect beds ran to **97.9 %** occupancy. **The unwind is
   reversed, +4.0 %.** The symmetric lesson now reads: do not unwind a capacity judgement on one
   week's easing either. §4.4 shows this single call is the whole of the death-side `u0` change.
6. **Its `m_com` lengthening (+1.0 %) was right and is extended.** It reversed its own first
   draft once the Ituri swab denominators were made like-for-like; on that same denominator Ituri
   fell a further **−4.2 pp** this week. Its explicit hold-back — "North Kivu records no sampling
   failure on the bodies it reaches" — has now been **falsified** (Vuhovi 19 Oct, Musienene
   20 Oct), so the move is larger this run, **+2.0 %**.
7. **Its `w_com` cut to 0.625 was well aimed.** EW43 came in at **60.0 %** on the like-for-like
   basis against EW42's 58.3 %. The band has settled lower; the prior's upper end comes down to
   0.68.
8. **Its `q_cases` increase was well aimed.** The running-median bound rose again
   (**0.088 → 0.112**), and this week supplied the **first directly observed backward revision**
   of the run series: INSP's own cumulative absorbed a **−10-case de-duplication** on 21 October.
9. **Its diagnosis of the blank cells holds.** The mirror advanced from 2026-10-16 to 2026-10-21
   and 2026-10-07/08 are **still blank**. Durable, third week.
10. **Its `b_h` upper bound of 88 days is again overtaken** (94 days now) and extends to 94.
11. **Its ECDC coherence check has moved.** ECDC's page (last updated 26 Oct 16:30, fetched
    2026-10-27) now carries DRC "as of 25 October 2026 (from data up until 24 October)" —
    **exactly the in-repo anchor date**, closing the one-day lag — and **no longer carries** the
    "under continuous review and harmonisation" sentence the 2026-10-20 run used as a `q`
    argument. That removal is one of the two reasons `q_cases` rises only modestly.

**Change versus 2026-10-20:**

| | `u0` | `s4` |
|---|---|---|
| cases | 0.800 → **0.797** (−0.003) | 0.116 → **0.122** (+0.006) |
| deaths | 0.878 → **0.881** (+0.003) | 0.190 → **0.192** (+0.002) |

**The headlines barely moved; the tails moved again.** On the case side a broad Ituri-led
front-end improvement and a third week of laboratory expansion were very nearly cancelled by a
new Nord-Kivu alert backlog *and* by Nord-Kivu taking a 9.7-pp-larger share of the week's
confirmations — the improvements and the deterioration are in different provinces, and the
deteriorating one is growing. On the death side the reversal of last run's capacity unwind is the
whole of the +0.003. What genuinely changed in both is the **batch channel**: a lumpiness bound
that has risen for two weeks running, a 94-day-overdue harmonisation, a blank cell that survived
another mirror advance, and the first visible backward correction — all loading onto `s4`, not
onto `u0`.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-10-27** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method,
and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   **Re-verified directly this run.** Reverse-time-hazard nowcasting on right-truncated
   triangles: "This data only fills the upper triangular array of the matrix due to
   right-truncation"; surges handled by "replacing the last data point … as the running median of
   the previous three data points" — the rule applied in §3.7. The toolbox has no automatic
   spike-detection rule; the adjustment is a user judgement.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> · CRAN package
   `baselinenowcast`. Reporting triangle in wide format; reporting delays "create downward bias
   in the latest data". The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** "Same-day values covered 50–60 % of the ultimately reported
   hospitalizations"; "around 85 % were reached after 14 days"; "even after 70 days, there were
   upward corrections of more than 3 %"; the "values of around 40 days as chosen by most teams
   may have been too low", and the model using an 84-day maximum delay performed best. The
   empirical shape behind the front-loaded case profile, the non-trivial >+4-week residual and the
   drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Re-verified directly this run and load-bearing (§3.2).** Right truncation "biases the
   incubation period and serial interval toward shorter intervals"; "during the increasing phase
   of an epidemic, patients with short delays are overrepresented in the recent data"; "when the
   epidemic is decreasing, patients with long delays are overrepresented in the recent data".
   Preprint: <https://arxiv.org/pdf/2405.08841>.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/>. (Publisher page and PubMed record refuse
   automated fetch; cited from the indexed record as in previous runs.) **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days; nowcasts failed "when the reported
   incidence abruptly changed over time". **The sole external anchor for the level of `m`**, and
   the caution behind §4.3 — a caution that bites this week, since the death flow changed abruptly.
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks
   (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis
   for a long but shrinking tail, i.e. a non-trivial `b_h`.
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
   the drawn `b_h` range U(56, 94) and the `b_h at U(42,46)` sensitivity row.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"**
    — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September
    2026**, last updated 9 September 2026; **re-fetched 2026-10-27 and unchanged**). Used **only**
    as an external sanity check on the *level* of the delay components (§4.3): onset-to-report
    Gamma with implied mean ≈ 4 days and onset-to-death (two convolved Gammas) with implied mean
    ≈ 13 days, from a Bayesian reanalysis of the 2012 Isiro line list. **No current-outbreak
    count, case, death or date is taken from this page**, and its vintage is seven weeks behind
    this run's anchor.
11. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
    (**last updated 26 October 2026 16:30**; DRC figures "as of 25 October 2026 … from data up
    until 24 October"; fetched 2026-10-27). Used **only** as a public coherence check that the
    in-repo anchor is consistent with the public record — this week they coincide exactly — and
    to record that the "under continuous review and harmonisation" statement it carried on
    19 October **is no longer present** (§2.2, §3.9). The forecast's counts come from
    `data/processed/`.

A single bounded web search for a newer public nowcast of this specific outbreak
(`nowcast reporting delay 2026 Bundibugyo outbreak DRC epiforecasts estimate current size`,
2026-10-27) returned nothing newer than ref 10; no current-outbreak figure from any search
result is used.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above:
counts, coverage shares, completeness percentages, queue lengths and turnaround proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model
code.

---

## 9. Reproduction and self-check

```
python3 reasoning/code/2026-10-27_nowcast_delay_model.py
```

(standard library only; ~25 s) prints the full derivation — the series reconciliation and the
derived anchor, the four-axis assertions including the 21 October correction, the laboratory /
cascade / contact-follow-up / death-channel tables, the running-median bounds, the Sunday-share
history, every prior with its basis, the Monte Carlo identities, the sensitivity grid, the
implied counts with the CFR diagnostic, and the prior-run scoring — and writes the 18-row CSV.

Checks performed by the script and all passing:

* four-axis reconciliation (community + intra-CTE deaths vs the series increment, exact for EW42
  and off by the disclosed +1 for EW43; the narrative cumulative chain vs the series with the
  −10 de-duplication printed and asserted; case increment = laboratory positives on 6 of 6 days;
  the provincial composition shift);
* the runtime-contract assertion `anchor 2026-10-24 = 9 964 / 4 841`, and `anchor_date` /
  `current_week_ending` both **derived** from the series and the calendar rather than assumed;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path,
  and to 3 dp for the published medians (cases 0.797, deaths 0.881);
* 18 data rows, header **byte-identical** to `2026-10-20_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row;
* file re-read after writing and re-validated, and independently re-validated outside the script.
