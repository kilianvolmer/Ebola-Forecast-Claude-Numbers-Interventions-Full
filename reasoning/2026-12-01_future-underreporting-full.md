# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-01 (Tuesday) · **information cutoff** the repository as it stands on
2026-12-01 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-11-29 (epi week 48, Mon 23 Nov – Sun 29 Nov 2026)
**anchor_date** 2026-11-29 (Sunday) · **anchor** 12 366 confirmed cases / 6 082 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-12-01_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-11-24 file; 3 717 bytes)
**Model code** `reasoning/code/2026-12-01_nowcast_delay_model.py`
(standard library only; 120 000 parameter replicates, seed 20261201, delay probabilities evaluated
analytically inside each replicate; produces **every** value in the CSV; ~2 min)
**Prior run scored against** `forecasts/future_underreporting/2026-11-24_full.csv` and
`reasoning/2026-11-24_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the whole published history is read from the repository and the previous run is
scored inside the script (§9 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 48: of the DRC cases and
deaths of that week **that will eventually be reported as confirmed**, what share was missing from
the report covering that week, and what share arrives as **late reports** in each of the following
four weeks. It is **not** a four-week count forecast, and it **excludes cases and deaths that are
never reported at all** — those belong to the separate underreporting task in
`forecasts/underreporting/`.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

---

## 0. The week in one paragraph

**The two largest shortening signals of the 2026-11-24 run both reversed inside five days, and the
cohort week is the first fully observed week since 2026-09-22.** That run read an *expansion*
signature in the laboratory network (tests per confirmed case **+8.45 %**) and unwound its
pending-sample adjustment **in full** on the strength of one clean anchor day ("all fifteen Ituri
laboratories operational, 320 samples tested, **none left in process**", 20 Nov). In EW48 tests per
confirmed case fell **−10.4 %** on received samples (−18.1 % on analysed) while positivity rose, and
the pending pool reopened **in the epicentre and on the anchor day itself**: Ituri had **125 of 232**
samples untested on 25 Nov, **65 of 231** under analysis on 27 Nov and **44 of 193** untested on
**29 November**, the anchor day — **14.2 %** of the province's week and **8.7 %** of the national
week. Against that, three EW47 lengthening calls genuinely unwound: the unclassified-suspect stock
**collapsed −39.5 %**, Ituri ring opening bounced **66.0 → 77.1 %**, and the contact register widened
**+16.3 %**. The front end deteriorated in a slower, more durable way instead — national contact
follow-up fell **80.86 → 79.11 %** on a *rising* denominator with four consecutive daily declines to
**74.4 %**, 24-hour transfer fell **−1.46 pp**, and on **28 November North Kivu — 53 % of the week's
cases — transmitted no alert data at all**. On the death side the week's dominant signal is at the
observation edge: national **death alerts collapsed from a five-day mean of 173.8 to 108 and then
56** on 28–29 November, while Ituri's post-mortem swabbing stayed collapsed for a second week
(**42, 9, 17, 5** bodies against alert volumes of 83, 74, 100, 81) and North Kivu's recovered
completely (**79 of 89** bodies swabbed on 27 Nov; 55–78 post-mortem samples a day at 24–34 %
positivity). All three internal reconciliation axes are clean on **7 of 7** days — the cleanest of
the run series — and the running-median batch bound on cases **more than halved** (0.185 → 0.088),
so the lengthening comes from the **routine** channel, not from new lumpy mass.

Net: **cases `unreported_this_week` 0.816 → 0.837, tail `s4` 0.117 → 0.131; deaths 0.886 → 0.886,
tail 0.231 → 0.231.** The death headline is unchanged to three decimals and that is *not* inertia:
§8 shows this week's death-side evidence netting to **+0.000** on `u0`, the community lengthening
(+2.19 % on `m_com`) being offset almost exactly by `w_com` falling 2.8 pp towards the faster
intra-CTE channel.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°199 (reporting day 29 Nov) records 48 new confirmed cases and 26 confirmed deaths across Ituri, Nord-Kivu and Tshopo; the outbreak remains active in eight provinces, 69 of 178 health zones (38.8 %), 249 of 3 104 health areas |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-11-29** (191 dated rows). Last row **12 366 / 6 082**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-11-29** (Sunday).
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-12-01 (a Tuesday) is **2026-11-29**, which the script asserts to be a Sunday. The cohort is
  the seven days **Mon 23 Nov – Sun 29 Nov 2026 (epi week 48)**. `days_from_anchor`: horizon 0 =
  **+0 d**; +1..+4 = +7, +14, +21, +28 d. The script asserts the four horizon week endings are
  **2026-12-06 / 2026-12-13 / 2026-12-20 / 2026-12-27**.
* **FRAME CHANGE OF THE RUN: all seven cohort days are published, and the anchor *is* the week
  end.** The 2026-11-24 run had **two** unobserved days and the eight before it one. The week's own
  report (SitRep **N°199**, reporting day 29 Nov) exists. This does not change the *definition* of
  `u0` — the cohort is the whole week either way — but it **retires the Sat+Sun completion rule**
  that the previous ten runs needed for the implied counts (§6), and it removes a whole layer of
  extrapolation error from them.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror reports
  `downloaded_this_run: true` for every column, with `latest_date` **2026-11-29** on cases (12 366),
  deaths (6 082), recoveries (3 421) and the isolation census (1 194). The anchor day's INSP source
  is SitRep **N°199** (`insp_fallback`: `2026-11-29_INSP_report.pdf`,
  `https://insp.cd/sitrep-n199-mve-bdbv-29-11-2026/`).
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — a **fourth** consecutive week. Durable.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — an **eighth**
    consecutive week.
  * The seven cohort days carry both metrics with no blank cell, and `github_parser_conflicts`
    records nothing after 2026-11-06.
* **The series never revises.** The script asserts that every value the previous run quoted is
  byte-for-byte unchanged, including the previous run's own anchor: 2026-10-30 = **5 058** (still
  pre-harmonisation), 2026-10-31 = 10 467 / 5 103, 2026-11-07 = 10 920 / 5 323, 2026-11-14 =
  11 376 / 5 568, 2026-11-20 = **11 762 / 5 775**, 2026-11-22 = 11 886 / 5 832. This is structural
  and load-bearing for §7: *backfill can only ever appear as an addition to a **later** reporting
  week, never as a correction to the week it belongs to*, so occurrence-date backfill is invisible
  in this series by construction.
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).
* `report_history` in `spread_summary.json` and `npi_summary.json` now runs through
  `date_report 2026-11-30`, `file_name 2026-11-29_INSP_report.pdf`: the qualitative summaries cover
  the anchor day.

### 2.2 The WHO onset-to-report anchor — **unchanged, and now 14 days stale**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**) is
still the only direct measurement of a delay in this outbreak:

> "… weeks 44 to 46 are still incomplete because of the delay between symptom onset and reporting,
> **whose median is five days and whose 90th percentile is 14 days**."

A lognormal with median 5.0 d and p90 14.0 d has `σ = ln(14/5)/1.2816 = **0.8034**` and mean
`5 · exp(σ²/2) = **6.90 d**`. **There is no WHO week-47 situation report in the repository** — a
search of all three summary files for "week 47" / "situation report 28" returns nothing — so the
anchor was computed on data **ending before every pipeline change measured below**. Its staleness is
named in §3.9 as the single largest unpriced risk of this run.

The three reasons it cannot be adopted raw are unchanged from the 2026-11-24 run (right truncation;
measured on the onset-dated subset only; DHIS2 "reporting" ≠ appearing in the INSP national
cumulative), and the band stays `m_od ∈ 5.0 × U(0.88, 1.32)` before this week's adjustment.

### 2.3 `w_od` — a **third** route, and the first one measured inside the cohort week

The composition weight `w_od` (share of the eventually-reported cohort travelling the fast,
onset-dated channel) previously rested on two routes, both now stale:

1. **INSP's 27 July onset-curve coverage** (`context_summary` 67): the symptom-onset curve covered
   **2 567 of 3 360** confirmed cases = **76.4 %**. Four months old.
2. **The WHO week-43/44 cross-check** of the 2026-11-24 run: implied `w_od` **0.748** and **0.695**.
   Computed on data to 15 November.

**New this run.** `context_summary` **265** and `npi_summary` **5** publish positivity *by specimen
origin* for North Kivu on five of the seven cohort days. Reconciling those with the province's own
daily confirmations (`spread_summary` entry 0):

| day | NK new samples × positivity | NK post-mortem samples × positivity | implied new confirmations | NK confirmed cases | post-mortem share |
|---|---|---|---|---|---|
| 25 Nov | 111 × 14 % = 15.5 | 56 × 34 % = 19.0 | 34.5 | 36 | **~55 %** |
| 29 Nov | 126 × 13 % = 16.4 | 55 × 24 % = 13.2 | 29.6 | 31 | **~45 %** |

Ituri runs far lower (27 Nov: **2 of its 25 positives** came from deaths, ~8 %). Weighting by the
week's provincial case shares (**NK 53.1 %, Ituri 38.5 %, others 8.3 %**):

```
post-mortem-ascertained share ~ 0.531 x 0.50 + 0.385 x 0.08 + 0.083 x 0.20 = 0.31   ->  w_od ~ 0.69
```

That is **below** the 2026-11-24 band's lower edge of 0.70. It is the **only** route measured inside
the cohort week, but it is the weakest arithmetically: the same reconciliation **fails** on 27 Nov
(31 + 25 = 56 implied against 43 confirmed in North Kivu), because a post-mortem positive may belong
to an already-confirmed case. `w_od` is therefore shifted down **0.04** to **U(0.66, 0.78)**, mid
**0.72** — a compromise between one in-week route and two stale ones, not an adoption of 0.69.
§8 prices both edges.

### 2.4 The 29 October Ituri harmonisation — 31 days parked, confirmed a **fifth** time

`context_summary` **342** (unchanged): the 29 October harmonisation between the national
data-management pillar and the Ituri provincial incident-management system raised Ituri's cumulative
deaths **3 436 → 3 750 (+314)**. SitRep N°169 (30 Oct) printed national **5 372**; N°170 (31 Oct)
printed **5 103**. The script asserts both chains:

```
5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372     <- printed, then withdrawn
5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103     <- the chain the series carries
```

The cohort week's death chain reads **+35 +37 +39 +35 +47 +31 +26** — smooth, 26–47 a day, **no step
anywhere**, with the national CFR printed **49.1–49.2 %** on every cohort day (`spread_summary`
entry 0, SitReps N°193–199). **The +314 has not re-entered.** It is **5.2 %** of the national
cumulative confirmed deaths, parked for **31 days**. The overdue counter 22 Jul → 29 Nov is now
**130 days**; the one harmonisation actually observed to arrive took **99 days**.

**The sibling stall was NOT re-confirmed inside the cohort week.** `context_summary` 67 (the 493
Ituri deaths "to be allocated") still ends on **20 November**. No new information, so `q_deaths` takes
only a **fifth decaying raise of +0.5 %** (after +8.0, +5.5, +2.5, +1.0) rather than more.

### 2.5 Qualitative summaries used

`context_summary` **18** (contact follow-up and its base), **19 / 194 / 209 / 242 / 435** (point-of-
entry and national reporting completeness, alert-table coverage, the surveillance-data-transmission
bottleneck), **29 / 276** (laboratory network, functionality, pending samples), **62** (treatment-
centre occupancy), **63 / 70 / 431** (safe burials, post-mortem swabbing, community death alerts),
**67** (the 493 unallocated deaths and the onset-curve coverage), **134** (North Kivu reporting and
its reconciliation failure), **165 / 349 / 376 / 420 / 429 / 433 / 434** (security and displacement),
**203 / 348 / 430 / 432 / 437** (refusals, rumours, stigma), **237** (Ituri rings), **265**
(positivity by specimen origin), **277** (nutritional gaps at the facility-network level), **342**
(the harmonisation), **371** (strikes and payment arrears), **388** (North Kivu rings), **405**
(the onset-to-report delay), **406** (Nord-Ubangi capacity).
`npi_summary` **0** (alert cascade), **5** (laboratory throughput).
`pharma_summary.json` was **deliberately not used**: its recent content is clinical and
treatment-protocol material, which falls outside this task's safety boundary, and nothing in it is
needed for a reporting-delay estimate.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — the series has turned up

Full Sunday-ending weeks (the cohort week is complete for the first time since 2026-09-22):

| week ending | Δcases 7 d | Δdeaths 7 d |
|---|---|---|
| 2026-10-25 | 508 | 285 |
| 2026-11-01 (EW44) | 472 | 239 |
| 2026-11-08 (EW45) | 458 | 228 |
| 2026-11-15 (EW46) | 442 | 239 |
| 2026-11-22 (EW47) | 454 | 239 |
| **2026-11-29 (EW48)** | **480** | **250** |

`EW48/EW47` = **1.0573 (+5.73 %)** on cases, **1.0460 (+4.60 %)** on deaths — the highest weekly case
increment since 25 October. (The EW47 *narrative* sums are 454 / **241**; the series carries 239, the
2-death gap being the 16 Nov reconciliation discrepancy the 2026-11-24 run recorded. Growth uses the
**series**.) Provincial composition has changed: **North Kivu 255 of the 480 cases (53.1 %)**, Ituri
185 (38.5 %), Haut-Uélé 30, Tshopo 10 — the first week in which the original epicentre is not the
largest contributor.

**Dynamical-bias consequence.** Charniga et al. 2024 (§9 ref 4, verbatim): *"During the increasing
phase of an epidemic, patients who were infected recently are overrepresented in the recent data,
leading to underestimation of delay intervals. Conversely, when the epidemic is decreasing …
overestimation."* `DYNBIAS_PER_PCT = 0.104 %` of lengthening per 1 % weekly rise, capped at 1.2 %:

```
cases : 0.104 x (+5.73) = +0.596 %       deaths : 0.104 x (+4.60) = +0.479 %
```

### 3.2 Laboratory throughput — **the direction reversed**

| | samples | cases | positivity | **tests per confirmed case** |
|---|---|---|---|---|
| EW47 (16–22 Nov), analysed | 4 239 | 454 | 10.71 % | **9.337** |
| **EW48 (23–29 Nov), analysed** | **3 669** | **480** | **13.08 %** | **7.644 (−18.13 %)** |
| **EW48 (23–29 Nov), RECEIVED** | **4 017** | **480** | **11.95 %** | **8.369 (−10.37 %)** |

Fewer tests per confirmed case *and* higher positivity is the **contraction** signature, pointing to
a **longer** confirmation delay. It reverses EW45/46/47. **The conservative, received-based signal
(−10.37 %) is the one carried**, because the *analysed* total is itself depressed by the backlog of
§3.3 and would double-count it — a deliberate change from the 2026-11-24 run, which had no received
series to use.

Direction history EW45 short, EW46 short, EW47 short, **EW48 long** → direction run length **resets
to 1**, so `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run − 1)) = **0.50**`. `LAB_TPC_CAP = 8.0 %` is kept:
the sample totals still openly mix new, control re-sample and post-mortem specimens (26 Nov Ituri
313 = **127 new + 113 control + 73 from deaths**; 27 Nov North Kivu 336 = **217 + 38 + 78**,
`npi_summary` 5).

```
ADJ_CASES_LAB = -0.392 x min(10.37, 8.0) x 0.50 = +1.568 %        <- the largest single adjustment
```

### 3.3 Pending samples — the direct right-truncation evidence, and it **reopened in the epicentre**

(`context_summary` 29, 276; `npi_summary` 5)

| day | Ituri received | Ituri analysed | pending |
|---|---|---|---|
| 23 Nov | 244 | 244 | 0 |
| 24 Nov | 211 | 211 | 0 |
| **25 Nov** | **232** | **107** | **125** |
| 26 Nov | 313 | 313 | 0 |
| **27 Nov** | **231** | **166** | **65** |
| 28 Nov | 225 | 225 | 0 |
| **29 Nov (THE ANCHOR DAY)** | **193** | **149** | **44** |
| **Ituri week** | **1 649** | **1 415** | **234 = 14.2 %** |
| **national week** | **4 017** | **3 669** | **348 = 8.7 %** |

Against the 2026-11-24 anchor day (20 Nov): *"all 15 Ituri laboratories operational, 320 samples
tested, none left in process."* Residual pools elsewhere: Bas-Uele **37 under analysis** (25 Nov) and
**26 of 50 samples non-compliant** (26 Nov, 52 %); Nord-Ubangi **21 under analysis** (26 Nov) and
**9 in transport** (27 Nov); Haut-Uélé with only **3 of 13 laboratories operational (23 %)** on 21,
22, 25, 28 and 29 Nov; Tshopo's sample-transport circuit **disrupted on 22–23 Nov** by the unplanned
withdrawal of the dedicated vehicle.

```
ADJ_CASES_PENDING = +0.90 %
```
— the 2026-11-24 full unwind **restored**, and this time the pool sits in the epicentre and is open
**on** the anchor day rather than two days before it.

**New channel.** Insecurity now removes laboratory capacity directly: the **Nizi** laboratory was
disrupted on 24 Nov (14 of Ituri's 15 functional, 93 %) and **Nizi and Lita** were *suspended* on
25 Nov (13 of 15, 86.7 %) for the precarious security situation, recovering to 15 of 15 on 28 Nov
(`context_summary` 276). `ADJ_CASES_LABSECURITY = **+0.35 %**`.

### 3.4 The front-end cascade

**Contact follow-up** (`context_summary` 18), national daily % seen, full week vs full week — both
weeks are now complete, so this is the first true like-for-like of the run series:

| | Mon | Tue | Wed | Thu | Fri | Sat | Sun | mean |
|---|---|---|---|---|---|---|---|---|
| EW47 (16–22 Nov) | 81.6 | 82.6 | 79.2 | 85.3 | 81.2 | 80.4 | 75.7 | **80.86 %** |
| **EW48 (23–29 Nov)** | 77.6 | 85.1 | 82.1 | 79.2 | 77.6 | **74.4** | 77.8 | **79.11 %** |

**−1.74 pp**, with **four consecutive daily declines** 25–28 Nov to **74.4 %**, the lowest national
figure of the second half of November, and North Kivu stuck at **71.5–73.9 %** throughout. Crucially
the **denominator rose**: contacts under follow-up **33 341 → 38 768 (+16.3 %)**, so this is real
coverage loss, not the register collapse the 2026-11-24 run had to unwind. `CFU_DAMP` stays **0.70**.

```
ADJ_CASES_CFU = 0.40 %/pp x 1.743 pp x 0.70 = +0.488 %
ADJ_CASES_CONTACTBASE = -0.20 %      (a wider register is a wider net; held small because the base
                                      swings +-25 % day to day - 46 424 -> 35 472 -> 37 674 ->
                                      45 944 -> 38 832, context_summary 242)
```

**Alert cascade** (`npi_summary` 0): verification **and** investigation were **100 % on all seven
cohort days** — formally the cleanest front end of the series. 24-hour isolation/transfer of
investigated suspects:

```
EW47 1 713/3 384 = 50.62 %   ->   EW48 1 548/3 149 = 49.16 %   (-1.46 pp)
ADJ_CASES_TRANSFER = -0.16 %/pp x (-1.46) = +0.234 %
```

**IPC ring opening, Ituri** (`context_summary` 237), pooled over the days carrying ring counts:
EW47 **68/103 = 66.0 %** → EW48 **37/48 = 77.1 %**, **+11.1 pp**.
`ADJ_CASES_RING = −0.10 × (+11.1) × 0.50 = **−0.553 %**` (only 2 of 7 cohort days carry an Ituri ring
count, which is why `RING_DAMP` stays at 0.50).
**North Kivu rings** (`context_summary` 388): rings opened **63.6 → 60.1 %** but household
decontamination **29.3 → 39.7 %** on the province now carrying 53 % of cases — the two components
nearly cancel. `ADJ_CASES_NKRING = **−0.10 %**`.

**Unclassified-suspect queue** (series column `national_suspected_cases_in_isolation`, a **stock**):
full-week mean **1 950.7 → 1 180.0 (−39.5 %)** — the **+58.0 % rise the 2026-11-24 run priced has
collapsed back to the EW46 level**. Capped at `ISO_CAP = 10 %`, damped `ISO_DAMP = 0.60`, and then
taken at `UNWIND_FLOOR = 0.75` (§7 item 3):
`ADJ_CASES_ISOQUEUE = 0.09 × (−10.0) × 0.60 × 0.75 = **−0.405 %**`.

### 3.5 Post-mortem ascertainment — the gap reopened wide

(`context_summary` 265, `npi_summary` 5) North Kivu positivity by specimen origin:

| day | new samples | control re-samples | from deaths |
|---|---|---|---|
| 24 Nov | 13 % | 25 % | **28 %** |
| 25 Nov | 14 % | 32 % | **34 %** |
| 26 Nov | 14 % | 45 % | **32 %** |
| 27 Nov | 14.3 % (217) | 44.7 % (38) | **32.1 % (78)** |
| 29 Nov | 13 % (126) | 15 % (34) | **24 % (55)** |

Against the 2026-11-24 anchor week's single reading (19 Nov: 2.7 % new vs 6.7 % from the dead) the
gap has reopened at a far higher *level*, and INSP writes on four of the seven cohort days that
*"a large share of infections continues to be ascertained only at or after death"*.
`ADJ_CASES_PMASCERT = **+0.45 %**` — most of the +0.60 the 2026-11-17 run carried is restored.

### 3.6 Provincial reporting completeness — a named national hole inside the cohort week

(`context_summary` 134, 194, 209, 435)

* **28 Nov: North Kivu transmitted no alert data at all.** INSP's national alert table covers six
  provinces only; the province that notified **26 of the day's 64 confirmed cases** contributed
  nothing to the day's alert, investigation and referral picture. National alerts fell to **2 380**
  and death alerts to **108**. It resumed on 29 Nov with **1 666** alerts.
* **27 and 28 Nov**: the day's national sample total is explicitly *"only the laboratories that
  transmitted their data"*.
* **Tshopo's point-of-entry completeness fell 100 % (25–27 Nov) → 56 % (29 Nov)**; South Kivu sat at
  56 % every day; Sud-Ubangi's contact indicators were "not available" all week.
* 29 Nov, INSP, verbatim bottleneck: *"the poor network coverage in several remote areas delays the
  transmission of surveillance data"*.

`ADJ_CASES_PROVREPORT = **+0.35 %**`; `ADJ_CASES_NETWORK = **+0.10 %**`.

### 3.7 Security and industrial action

(`context_summary` 165, 349, 371, 376, 420, 429, 433, 434) Avakubi (Nia-Nia) and Iga-Barrière (Nizi)
non-functional through the anchor day; **Butuhe** closed for more than two months after the 26 Sep
incident; the **PK12 Isiro point of control destroyed** by striking motorcyclists on 25–26 Nov; the
**Ngongolyo health centre (Beni) vandalised with an attempted arson on 29 Nov**; a response vehicle
**stoned in Haut-Uélé on 29 Nov** alongside refusals of swabbing by families; **~4 000 people
displaced by war arriving in Bunia from the Nizi health zone on 28 Nov**. Strikes: Tchomia renewed
24 Nov, Tshopo health agents 21–22 Nov, a Sud-Ubangi providers' strike 24 Nov, unpaid field bonuses
named across several provinces on 29 Nov.
`ADJ_CASES_SECURITY = **+0.40 %**`; `ADJ_CASES_STRIKES = **+0.15 %**`.

### 3.8 Deaths: the community channel

(`context_summary` 63, 70, 431; `npi_summary` 0)

* **Ituri safe-burial completion**: EW47 [75.4, 64.1, 80.7, 66.2, 67.8, 71.8, 76.3] mean **71.76 %**
  → EW48 [61.4, 64.9, 69.0, 72.8] mean **67.03 %**, **−4.73 pp**.
  `ADJ_COM_BURIAL = −0.28 × (−4.73) × 0.50 = **+0.662 %**` (the EW48 mean is over the four cohort
  days on which INSP published an Ituri completion figure; 24, 28 and 29 Nov carry none).
* **Ituri post-mortem swabbing stayed collapsed for a second week**: **42 (23 Nov), 9 (25), 17 (26),
  5 (27)** bodies swabbed against death-alert volumes of **83, 74, 100, 81**. EW47's six known days
  averaged 39.0; EW48's four average **18.2**. But **North Kivu, now the larger contributor,
  recovered completely**: 92 burials with swabbing (26 Nov), **79 of 89** bodies swabbed (27 Nov),
  and 56 / 78 / 55 post-mortem samples analysed on 25 / 27 / 29 Nov at 24–34 % positivity.
  `ADJ_COM_SWABCOLLAPSE = **+0.70 %**` — cut from +1.20 % and made **Ituri-specific**.
* `ADJ_COM_ITURIPENDING = **+0.30 %**`: on 26 Nov Ituri took **73 samples from deaths whose results
  "remained to be specified"** (`context_summary` 29), and 65 of 231 (27 Nov) and 44 of 193 (29 Nov)
  of its samples were pending — post-mortem ascertainment explicitly in flight at the edge.
* `ADJ_COM_BASUELE = **+0.15 %**`: INSP names *"weak upward reporting of community death alerts"* in
  Bas-Uele and records **no safe and dignified burial at all** on 26 and 27 Nov
  (`context_summary` 431).
* `ADJ_COM_TSHOPO = **−0.30 %**`: Tshopo **completed all 11 of its alerts on 27 Nov** with four swabs
  and 66 % completion on 25 Nov — a further unwind of the total-failure regime of EW46.
* `ADJ_COM_NK_RECOVERY = **−0.45 %**`: the named EW47 leaks (Kalunguta, Musienene, Mutwanga, Vuhovi)
  do not recur at that scale.
* `ADJ_COM_SECURITY = **+0.10 %**`: Haut-Uélé response vehicle stoned, refusals of swabbing.
* **`ADJ_COM_DEATHALERTS = +0.55 %` — the week's dominant truncation signal.** National death alerts
  in the cascade: EW47 125, 163, 128, 194, 142, 207 (mean 159.8) → EW48 **160, 165, 160, 177, 207,
  108, 56** (mean 147.6). The first five cohort days average **173.8**; the last two are **108** and
  **56** — 62 % and 32 % of that level, with North Kivu absent altogether on 28 Nov. A death that is
  not yet an alert cannot be a confirmed death, so the two days at the observation edge are the
  cohort's most incomplete **by construction**.
* **Community share of confirmed deaths**, full week vs full week: EW47 **158/241 = 65.6 %** → EW48
  **157/250 = 62.8 %**, **−2.8 pp**. `w_com` is shifted bodily **−0.028** to **U(0.535, 0.645)**,
  mid **0.590**.

### 3.9 Deaths: the intra-CTE channel

(`context_summary` 62, 134, 277, 371, 406)

* `ADJ_CTE_OCCUPANCY = **−0.25 %**`: pressure **eased**. Ituri 34–36 % (25–29 Nov) against 37–39 %
  (16–20 Nov); North Kivu 73 % on 21 Nov against 82.7–83.2 % on 19–20 Nov. INSP's *"the saturation
  of the suspect beds has returned"* is not repeated.
* `ADJ_CTE_CENSUS = 0.12 × (−10.0) × 0.60 × 0.75 = **−0.540 %**`: the isolation stock fell 39.5 %,
  capped, damped, then taken at `UNWIND_FLOOR`.
* `ADJ_CTE_RECONCILE = **+0.30 %**`: North Kivu's case-management figures **do not reconcile** on
  25 Nov — 161 admissions against 839 "exits", a cumulative recovery total mixed into a daily flow —
  and its case-management completeness was **79 %** on 24 Nov (`context_summary` 134).
* `ADJ_CTE_NORDUBANGI = **+0.20 %**`: all 32 suspect beds occupied on 28 Nov (100 %) and Wapinda at
  **107.7 %** on 29 Nov — over capacity again at the observation edge.
* `ADJ_CTE_STRIKE = **+0.15 %**`; `ADJ_CTE_STOCKOUT = **+0.10 %**` (nutrient gaps named at Rungu,
  Wamba and Pawa in Haut-Uélé; **no** specific nutritional care for any of Bas-Uele's 44–51 isolated
  suspects on 27–28 Nov).

### 3.10 The batch channel: the running-median bound

The **Nowcast-It running-median rule** (Tariq et al. 2025, §9 ref 1: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 20–22 November as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW48 | 69, 66, 68, 87, 78, 64, 48 | 10, 1, 2, 19, 10, 0, 0 | **42 / 480 = 0.088** |
| deaths EW48 | 35, 37, 39, 35, 47, 31, 26 | 12, 2, 4, 0, 10, 0, 0 | **28 / 250 = 0.112** |

The **case bound more than halved** (0.185 → 0.088) and the death bound is near-flat (0.121 →
0.112). The within-week case shape is the smoothest of the run series — no spike above +28 % on the
running median, against +51 % on 17 November. Taken with the clean three-axis reconciliation, this
is why `q` is barely moved: **the lengthening this week comes from the routine channel, not from new
lumpy mass.** As in every week since July, the rule remains **blind to the real death batch**,
because the +314 was withdrawn before it settled.

### 3.11 The three reconciliation axes

| day | SitRep | new cases | new deaths | community | intra-CTE | analysed | received | pos % |
|---|---|---|---|---|---|---|---|---|
| Mon 23 Nov | N°193 | 69 | 35 | 22 | 13 | 505 | 519 | 13.6 |
| Tue 24 Nov | N°194 | 66 | 37 | 18 | 19 | 514 | 535 | 12.4 |
| Wed 25 Nov | N°195 | 68 | 39 | 25 | 14 | 369 | 502 | 13.5 |
| Thu 26 Nov | N°196 | 87 | 35 | 25 | 10 | 750 | 800 | 10.9 |
| Fri 27 Nov | N°197 | 78 | 47 | 32 | 15 | 566 | 647 | 12.1 |
| Sat 28 Nov | N°198 | 64 | 31 | 21 | 10 | 546 | 548 | 11.7 |
| Sun 29 Nov | N°199 | 48 | 26 | 14 | 12 | 419 | 466 | 11.4 |

1. **Community + intra-CTE = the day's confirmed deaths: 7 of 7.** Asserted.
2. **Printed national positivity reconciles with the day's confirmations: 7 of 7**, but only once the
   denominator is allowed to be **received** samples on 23–28 Nov and **analysed** samples on 29 Nov.
   That instability of convention is itself a data-quality finding and is priced in
   `ADJ_CASES_PROVREPORT`, not in `q`.
3. **Series increment = narrative new count: 7 of 7 on cases AND 7 of 7 on deaths.** The cleanest of
   the run series; the 2026-11-24 run's single −2 death discrepancy (16 Nov) does **not** recur.

### 3.12 What the permitted evidence does **not** let me assess

* **Still no reporting triangle and no onset-date curve *by delay*.** The delay PMF remains
  *specified* parametrically, not estimated.
* **No new WHO measurement.** There is no week-47 WHO external situation report in the repository,
  so the anchor (median 5 d, p90 14 d) was computed on data to **15 November — before every pipeline
  change measured above**. This is the single largest unpriced risk of the run; §8's `m_od` rows
  bracket it.
* **No death-to-report delay is published**, for either death channel.
* **No turnaround-time series.** WHO still names turnaround-time monitoring as a network gap, so
  §3.2 is a proxy and the cap is a cap, not a correction.
* **The sample totals cannot be decomposed** into new / control / post-mortem on most days, and the
  printed positivity switches denominator within the same week.
* **Whether the Ituri pending pool of 25–29 Nov is a laboratory backlog or a transport artefact is
  not determinable**: INSP reports counts, not reasons.
* **`w_od` rests on one stale coverage figure, one cross-check that assumes the report-week
  increment approximates onset-week incidence, and one in-week route that does not reconcile exactly
  (§2.3).**
* **Whether the +314 ever re-enters is unknown** 31 days on. If it never does, that mass is
  never-reported (the other task) and `q_deaths` is too high.
* **Strike, security, supply and payment-arrears effects cannot be separated** from one another.
* **Never-reported is out of scope here**, and EW48 supplies fresh examples: 26 of Bas-Uele's 50
  samples non-compliant, bodies buried without a swab in Ituri, and a province whose community death
  alerts do not reach the system at all.
* **No public coherence check was fetched**: the run parameters forbid taking any current-outbreak
  figure from the web, so the ECDC and WHO figure pages used by earlier runs were deliberately not
  consulted. That is a stated cost of the instruction, not an oversight.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the WHO onset-to-report measurement of §2.2, (b) the in-repo pipeline
evidence of §2–§3 and (c) published EVD and nowcasting benchmarks (§9), then propagated by Monte
Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 23 Nov … 6 = Sun 29 Nov,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
   cases  : w_od     * Lognormal(m_od,  s_od)     <- WHO-anchored, ONSET-DATED
          + (1-w_od) * Lognormal(m_pm,  s_pm)     <- NON-ONSET-DATED / POST-MORTEM
   deaths : w_com    * Lognormal(m_com, s_com)
          + (1-w_com)* Lognormal(m_cte, s_cte)
```

Present in EW48's own report iff `j + D <= 6` (the report covering through Sun 29 Nov); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each probability
is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only Monte Carlo noise
is over parameters: **120 000 replicates, seed 20261201**. The script asserts both identities and the
pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median and
the target built from the **rounded** published `u0` and `l_k` medians. This makes the identities
exact **in the written file** while preserving the Monte Carlo interval widths; the cross-row
ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within
each row re-imposed after that. The shifts this run (printed by the script) are
**cases +0.0005, +0.0018, +0.0018, +0.0026** and **deaths +0.0010, +0.0014, +0.0020, +0.0024** for
k = 1…4. The **raw** Monte Carlo medians of `still_unreported_+4` are **0.1284** (cases) and
**0.2286** (deaths) against the published **0.131** and **0.231**, so neither tail value is an
artefact of the rounding shift.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.590, 6.886)** mid **5.74** | U(0.70, 1.00) | U(0.0449, 0.1499) | U(56, 130) | `w_od` **U(0.66, 0.78)** |
| **DRC cases — post-mortem** | **U(12.519, 17.736)** mid **15.13** | U(0.60, 0.95) | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | **U(9.244, 14.385)** mid **11.81** | **U(0.96, 1.50)** | U(0.0781, 0.2237) | (same) | `w_com` **U(0.535, 0.645)** |
| **DRC deaths — intra-CTE** | **U(6.812, 9.652)** mid **8.23** | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally). The **base** bands, before this week's week-on-week adjustments, are unchanged from the
2026-11-24 run: `m_od ∈ 5.0 × U(0.88, 1.32)`, `m_pm ∈ U(12.0, 17.0)`, `m_com ∈ U(9.046, 14.077)`,
`m_cte ∈ U(6.782, 9.610)`. The net adjustments of §4.2 are applied **to the base**, not compounded
on last week's bands — each week's `ADJ_*` set is a complete re-statement of the deviation from
baseline, which is why "unwinds" appear explicitly.

`s_com` is widened **+0.02 to U(0.96, 1.50)**: the community channel is now sharply **bimodal across
provinces** — North Kivu swabbing 79 of 89 bodies while Ituri swabs 5 of 81 and Bas-Uele records no
community death alert at all. CDC, *Behind the Model: Nowcasting* (§9 ref 14, verbatim): *"delay
distributions and their associated uncertainty vary between health facilities, counties, or
states"*. `s_od`, `s_pm` and `s_cte` are unchanged: the smoothest within-week case shape of the
series (§3.10) argues for narrowing, the reopened and province-specific pending pool (§3.3) for
widening, and the two cancel.

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-12-01_nowcast_delay_model.py`, and
the script prints each contribution separately.

**DRC cases, net +4.327 %** (fifteen channels, eleven lengthening, four shortening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_LAB` | **+1.568 %** | contraction signature, −0.392 × min(10.37, **8.0**) × `LAB_WEIGHT` **0.50** (§3.2) |
| `ADJ_CASES_PENDING` | **+0.900 %** | Ituri 125/232 untested 25 Nov, 65/231 27 Nov, **44/193 on the anchor day**; 8.7 % of the national week (§3.3) |
| `ADJ_CASES_DYNBIAS` | **+0.596 %** | cases +5.73 % w/w (§3.1) |
| `ADJ_CASES_CFU` | **+0.488 %** | contact follow-up −1.74 pp on a base that rose 16.3 %, 0.40 %/pp damped 0.70 (§3.4) |
| `ADJ_CASES_PMASCERT` | **+0.450 %** | post-mortem positivity 24–34 % against 13–14 % on new samples, five days running (§3.5) |
| `ADJ_CASES_SECURITY` | **+0.400 %** | Avakubi, Iga-Barrière, Butuhe; PK12 Isiro destroyed; Ngongolyo arson attempt; ~4 000 displaced into Bunia (§3.7) |
| `ADJ_CASES_LABSECURITY` | **+0.350 %** | Nizi disrupted 24 Nov, Nizi **and** Lita suspended 25 Nov for insecurity (§3.3) |
| `ADJ_CASES_PROVREPORT` | **+0.350 %** | North Kivu absent from the national alert table on 28 Nov; sample totals "only the laboratories that transmitted"; Tshopo PoE 100 → 56 % (§3.6) |
| `ADJ_CASES_TRANSFER` | **+0.234 %** | −0.16 %/pp × (−1.46 pp) in the 24-h isolation/transfer share (§3.4) |
| `ADJ_CASES_STRIKES` | **+0.150 %** | Tchomia renewed, Tshopo health agents, Sud-Ubangi providers, unpaid field bonuses (§3.7) |
| `ADJ_CASES_NETWORK` | **+0.100 %** | INSP names poor network coverage as delaying the upward transmission of surveillance data, 29 Nov (§3.6) |
| `ADJ_CASES_RING` | **−0.553 %** | Ituri ring opening 66.0 → 77.1 %, 0.10 %/pp damped 0.50 (§3.4) |
| `ADJ_CASES_ISOQUEUE` | **−0.405 %** | unclassified-suspect stock −39.5 %, capped at 10 %, damped 0.60, taken at `UNWIND_FLOOR` 0.75 (§3.4) |
| `ADJ_CASES_CONTACTBASE` | **−0.200 %** | contact register 33 341 → 38 768 (+16.3 %) (§3.4) |
| `ADJ_CASES_NKRING` | **−0.100 %** | North Kivu household decontamination 29.3 → 39.7 % against rings 63.6 → 60.1 % (§3.4) |
| `q_cases` | **+0.5 %** → U(0.0449, 0.1499) | 2026-11-02 absent a fourth week, 2026-10-07/08 blank an eighth, and North Kivu's missing alert day. Held to +0.5 % because all three axes are clean on 7 of 7 and the running-median bound halved |
| `b_h` | **U(56, 130)** | re-anchored on the observed overdue interval 22 Jul → 29 Nov; the 29 Oct batch still unsettled at 31 days |

**DRC deaths, community, net +2.191 %**: `ADJ_COM_SWABCOLLAPSE` **+0.700 %**, `ADJ_COM_BURIAL`
**+0.662 %**, `ADJ_COM_DEATHALERTS` **+0.550 %**, `ADJ_COM_DYNBIAS` **+0.479 %**,
`ADJ_COM_ITURIPENDING` **+0.300 %**, `ADJ_COM_BASUELE` **+0.150 %**, `ADJ_COM_SECURITY` **+0.100 %**;
against `ADJ_COM_NK_RECOVERY` **−0.450 %** and `ADJ_COM_TSHOPO` **−0.300 %** (all §3.8).

**DRC deaths, intra-CTE, net +0.439 %**: `ADJ_CTE_DYNBIAS` **+0.479 %**, `ADJ_CTE_RECONCILE`
**+0.300 %**, `ADJ_CTE_NORDUBANGI` **+0.200 %**, `ADJ_CTE_STRIKE` **+0.150 %**, `ADJ_CTE_STOCKOUT`
**+0.100 %**; against `ADJ_CTE_OCCUPANCY` **−0.250 %** and `ADJ_CTE_CENSUS` **−0.540 %** (§3.9).

**`w_com`** shifted **−0.028** on the full-week community share (65.6 → 62.8 %).
**`w_od`** shifted **−0.040** on the new in-week route (§2.3).
**`q_deaths`** raised **+0.5 %** — the fifth decaying raise after +8.0, +5.5, +2.5, +1.0 (§2.4).

**`UNWIND_FLOOR = 0.75`, new this run.** A **pure reversal** of a previous adjustment, with no
independent new evidence of its own, is taken at 75 % in its first week; the remainder is released
only after a second clean week. It is the direct consequence of scoring item 3 in §7 and it binds on
`ADJ_CASES_ISOQUEUE` and `ADJ_CTE_CENSUS` here. It is a forward-looking rule change: §8 shows it is
worth **−0.000** on the case headline this week.

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-11-24 run |
|---|---|---|---|
| DRC cases | **11.73 d** | **15.41 d** | 10.55 / 14.16 |
| DRC deaths | **20.58 d** | **24.81 d** | 19.91 / 24.08 |

* **(a) WHO, this outbreak** (the anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **8.23 d** —
  **+19 %**, the right-truncation and definitional allowance of §2.2 now carrying 14 days of measured
  pipeline deterioration on top. Park et al. put the understatement at *"up to 50 %"* for a
  **fast-growing** epidemic; this one grew **+5.7 %** week on week, so the allowance belongs in the
  lower-middle of that range, which is where it sits.
* **(b) epiforecasts.io** (§9 ref 10; **re-fetched 2026-12-01 and unchanged**, data to 6 Sep 2026):
  onset-to-report Gamma implied mean ≈ **4 d**, onset-to-death (two convolved Gammas) implied mean
  ≈ **13 d**, onset-to-**notification** implied mean ≈ **20 d** which that analysis deliberately does
  not use. The modelled post-mortem channel's mean is **20.43 d** — the onset-to-death anchor plus a
  swab-and-result lag — and sits at the notification anchor, slightly above last week's 19.17 d.
* **(c) Chowell et al.** (§9 ref 5): mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North
  Kivu 2018–19. The comparable quantity is the case **routine** mean, here **11.73 d (+1.1 %)**
  against 10.55 d last week. The rise back towards the external analogue is driven by measured
  evidence, not by a change of anchor: the WHO measurement still governs the onset-dated channel,
  and the move comes from `ADJ_CASES_*` and from `w_od` shifting mass to the slow channel.
* **(d)** The excess of the full mixture mean (15.41 d) over all of these is the lumpy channel,
  pinned to a route **observed to run 99 days and now 31 days unsettled on its second instance**.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.837** (0.794 – 0.874) | 0.390 | 0.181 | 0.087 | 0.048 | **0.131** (0.091 – 0.174) |
| **deaths** | **0.886** (0.853 – 0.916) | 0.318 | 0.181 | 0.096 | 0.060 | **0.231** (0.173 – 0.289) |

`still_unreported` medians: cases **0.447 / 0.266 / 0.179 / 0.131**; deaths **0.568 / 0.387 /
0.291 / 0.231**.

**How to read it.** About **83.7 %** of EW48's eventually-reported cases and **88.6 %** of its
eventually-reported deaths were missing from the report covering the week ending 29 November. Cases
backfill fast: **47 %** of the missing case mass arrives in week +1 alone and **84 %** within four
weeks, leaving **13.1 %** of the cohort arriving later than +4. Deaths backfill markedly more
slowly: **36 %** of the missing death mass arrives in +1 and **74 %** within four weeks, leaving
**23.1 %** arriving later than +4 — a tail **76 % fatter** than the case one, and the direct
expression of the harmonisation channel of §2.4, the death-alert collapse at the observation edge
and Ituri's second week of collapsed post-mortem swabbing.

**Identity check on the published medians** (exact by construction, §4):
cases 0.390 + 0.181 + 0.087 + 0.048 + 0.131 = **0.837** = `u0`;
deaths 0.318 + 0.181 + 0.096 + 0.060 + 0.231 = **0.886** = `u0`.
And `s_k = u0 − Σ_{j≤k} l_j` row by row: cases 0.837 − 0.390 = 0.447 ✓, 0.447 − 0.181 = 0.266 ✓,
0.266 − 0.087 = 0.179 ✓, 0.179 − 0.048 = 0.131 ✓.

**Change versus 2026-11-24:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.816 → **0.837** (+0.021) | 0.117 → **0.131** (+0.014) | 0.1146 → 0.1284 (+0.014) |
| deaths | 0.886 → **0.886** (+0.000) | 0.231 → **0.231** (+0.000) | 0.2278 → 0.2286 (+0.001) |

The case move decomposes cleanly in §8: running this week's data through the **2026-11-24 parameter
set entire** reproduces **0.816 / 0.115**, i.e. the harness is stable and the whole move is this
week's evidence; of it, **+0.012** comes from the `m_od` / `m_pm` lengthening and **+0.007** from the
`w_od` shift. The death headline is unchanged to three decimals, and §8's "2026-11-24 parameter set
entire" row for deaths (0.886 / 0.228) shows this is a genuine **offset**, not inertia.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks. Under
week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`.

**EW48 is complete — all seven days published — so `R_W` needs no completion: 480 cases, 250
deaths.** The Sat+Sun completion rule of the previous ten runs is **retired**; its last application
is scored in §7 item 1. `G` is centred **1.03 on [0.90, 1.16]** — above 1 for the first time — on
four realised full-week ratios: 0.965, 1.027, 1.057 (cases) and 1.048, 1.000, 1.046 (deaths).

| | G = 0.90 | **G = 1.03** | G = 1.16 |
|---|---|---|---|
| cases: eventually-reported EW48 cohort | 385 | **507** | 620 |
| — in EW48's own report | 63 | **83** | 101 |
| — arriving late, +1…+4 | 272 | **358** | 438 |
| — arriving later than +4 | 50 | **66** | 81 |
| deaths: eventually-reported EW48 cohort | 188 | **269** | 348 |
| — in EW48's own report | 21 | **31** | 40 |
| — arriving late, +1…+4 | 123 | **176** | 228 |
| — arriving later than +4 | 44 | **62** | 80 |
| **implied cohort CFR** | 48.9 % | **52.9 %** | 56.0 % |

The same degeneracy as in every run applies: at `G = 1` the bracket collapses to 1 for both metrics,
so the implied cohort CFR there is identically the week's own report-date ratio (250/480 =
**52.1 %**) and carries no information; away from `G = 1` it says the series' crude cumulative CFR of
**49.2 %** (6 082 / 12 366) is recovered at `G ≈ 0.90`. **None of this feeds the published
fractions.**

---

## 7. Comparison with the 2026-11-24 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-11-24_full.csv` and
`reasoning/2026-11-24_future-underreporting-full.md`, and is scored inside the script. Published
then: cases `u0` 0.816 / `s4` 0.117; deaths `u0` 0.886 / `s4` 0.231.

**What can and cannot be scored.** The published series is a report-date cumulative that **never
revises** — the script asserts that every pre-cohort value the previous run quoted, *including its
own anchor*, is byte-for-byte unchanged — so occurrence-date backfill for EW47 is invisible in it
**by construction** and the published fractions themselves remain unscorable. What *is* scorable:
the completion rule, the growth interval, each judgement call against the next week's evidence, and
the pipeline diagnoses. On each:

1. **Completion rule — PASSED, and now RETIRED.** It drew the Sat+Sun share over U(0.21, 0.31)
   centre 0.26 and completed EW47 at **446 cases / 246 deaths**. Realised **454 / 239**, with Sat+Sun
   shares **124/454 = 27.3 %** and **57/239 = 23.8 %** — **both inside** the drawn band. Completion
   errors **−1.8 %** and **+2.9 %**, against +3.4 % / +5.9 % for the rule it replaced. The rebuild
   was right; and with all seven cohort days published this week the rule is not needed at all.
2. **Growth interval — PASSED.** 1.00 on [0.86, 1.14]; realised EW48/EW47 **1.057** (cases) and
   **1.046** (deaths), both inside. → re-centred to **1.03 on [0.90, 1.16]**, above 1 for the first
   time, because the report-date series has turned up.
3. **`ADJ_CASES_PENDING` −0.90 % (a FULL unwind) — WRONG WITHIN FIVE DAYS.** Zero samples left in
   process in Ituri on 20 Nov; **125 of 232 untested on 25 Nov** and **44 of 193 on 29 Nov**. The
   convention adopted in the 2026-11-24 run — *"a named, dated cause that ends is reversed in full"*
   — is too sharp for an indicator that is a **daily snapshot of a queue**. → **The methodological
   change of this run: `UNWIND_FLOOR = 0.75`.** The CDC nowcasting explainer (§9 ref 14) states the
   general case: *"delays can vary over time and between locations"*, and *"the data reporting
   structure can change over time as the surveillance system and epidemic develop"*. One clean day
   is not a cleared pipeline.
4. **`ADJ_CASES_LAB` −2.195 % ("the expansion signature") — WRONG IN DIRECTION FOR EW48.** Tests per
   confirmed case fell **−10.4 %** on received samples and positivity rose; the expansion did not
   survive one week. → `LAB_WEIGHT` reset **0.70 → 0.50** on the direction-run rule, the cap kept,
   and the signal switched to **received** rather than analysed samples so the backlog is not
   double-counted between `ADJ_CASES_LAB` and `ADJ_CASES_PENDING`.
5. **`q_deaths` / the harmonisation — VINDICATED A FIFTH TIME.** The +314 has not re-entered in
   **31 days**; the death chain is smooth on all seven cohort days and the CFR printed 49.1–49.2 %
   throughout. But the **493** unallocated Ituri deaths were **not** re-confirmed inside the cohort
   week, so the decaying raise is cut to **+0.5 %**.
6. **Its blank-cell and reconciliation diagnosis — HOLDS, AND IMPROVED.** 2026-11-02 absent a fourth
   week and 2026-10-07/08 blank an eighth, but the 16 Nov −2 death discrepancy did **not** recur: all
   three axes are clean on **7 of 7** days. `q_cases` therefore takes only **+0.5 %**, and for a
   different reason — North Kivu's missing alert day of 28 Nov.
7. **Its `w_com` re-centring up (+0.018) — HALF HELD.** The Mon–Fri community share held (63.6 →
   63.2 %) but the full week fell **65.6 → 62.8 %**. → `w_com` shifted **−0.028**.
8. **Its swab-collapse call (+1.20 %) — HALF VINDICATED.** Ituri's swabbing is still collapsed a week
   later (**42, 9, 17, 5** bodies against alert volumes of 83, 74, 100, 81), but North Kivu recovered
   completely. → cut to **+0.70 %** and made **Ituri-specific**.
9. **Its `RING_DAMP` / `BURIAL_DAMP` cut to 0.50 — VINDICATED.** Ituri ring opening bounced straight
   back, **66.0 → 77.1 %**, exactly the mean reversion the cut was made for — a **fourth** recorded
   instance. Ituri burial completion moved **−4.73 pp**, which the 0.50 damping halves to
   **+0.662 %**. → both damps kept at 0.50.
10. **Tail drift.** `s4_cases` fell 0.133 → 0.117 last run on the structural change; this run it
    rises again, to **0.131**, because the routine median lengthened. The **death headline is
    unchanged at 0.886 to three decimals, and that is not inertia**: §8's "2026-11-24 parameter set
    entire" row shows this week's death-side evidence netting to **+0.000** on `u0`, the community
    lengthening being offset almost exactly by `w_com` falling towards the faster intra-CTE channel.
    `s4_deaths` is flat for the same reason, with the `b_h` re-anchoring (+7 days) and the smaller
    `q_deaths` raise cancelling.

**Methodological changes of this run.** (a) **`UNWIND_FLOOR = 0.75`** (item 3). (b) **The completion
rule retired** — the cohort week is fully observed for the first time since 2026-09-22. (c) **A third,
in-week route to `w_od`** built from specimen-origin positivities (§2.3), which pulls the composition
weight down 0.04. (d) **The laboratory signal taken on received rather than analysed samples**, so
that the backlog is not double-counted. (e) **Two new named channels** — `ADJ_CASES_LABSECURITY` and
`ADJ_CASES_PROVREPORT` — for mechanisms the evidence named for the first time this week.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.837** | **0.128** |
| **2026-11-24 parameter set entire (isolates this week's evidence)** | **0.816 (−0.021)** | **0.115 (−0.014)** |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.788 (−0.050)** | 0.090 (−0.038) |
| `w_od` held at the 2026-11-24 U(0.70, 0.82) | 0.830 (−0.007) | 0.123 (−0.005) |
| `w_od` at U(0.60, 0.72) (the in-week route taken literally) | **0.848 (+0.011)** | 0.137 (+0.008) |
| `m_od` at WHO's raw 5 d, no truncation allowance | **0.812 (−0.026)** | 0.123 (−0.005) |
| `m_od` held at the 2026-11-24 band (no pipeline move) | 0.826 (−0.012) | 0.126 (−0.003) |
| `LAB_TPC_CAP` removed (raw received-based signal −10.37 %) | 0.838 (+0.001) | 0.129 (+0.001) |
| `UNWIND_FLOOR = 1.00` (full unwinds, the 2026-11-24 convention) | 0.837 (−0.000) | 0.128 (−0.000) |
| `s_od` held at U(0.70, 0.90) | 0.842 (+0.004) | 0.124 (−0.004) |
| cases `q` held at the 2026-11-24 band | 0.837 (−0.000) | 0.128 (−0.000) |
| `b_h` held at U(56, 123) | 0.837 (+0.000) | 0.127 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.837 (+0.000) | **0.095 (−0.034)** |
| **baseline (DRC deaths)** | **0.886** | **0.229** |
| **2026-11-24 parameter set entire** | **0.886 (+0.000)** | **0.228 (−0.000)** |
| deaths `m_com` held at the 2026-11-24 band | 0.884 (−0.001) | 0.227 (−0.002) |
| **deaths `m_com` shortened 20 % (fast-swab reading)** | **0.867 (−0.019)** | **0.204 (−0.025)** |
| deaths `w_com` held at the 2026-11-24 U(0.563, 0.673) | 0.885 (−0.000) | 0.233 (+0.004) |
| deaths `s_com` held at U(0.96, 1.48) | 0.886 (+0.001) | 0.228 (−0.001) |
| deaths `m_cte` held at the 2026-11-24 band | 0.887 (+0.001) | 0.229 (+0.001) |
| deaths `q` held at the 2026-11-24 band | 0.885 (−0.000) | 0.228 (−0.000) |
| deaths `b_h` held at U(56, 123) | 0.886 (+0.000) | 0.227 (−0.002) |
| deaths `b_h` at U(42, 46) | 0.886 (+0.000) | **0.176 (−0.052)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the published
medians by ≤ 0.003 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the "2026-11-24 parameter set entire" rows are the most informative in the grid.** On cases
they reproduce last week's published **0.816 / 0.115** exactly, so the harness is stable and the
whole +0.021 move is this week's measured evidence. On deaths they reproduce **0.886 / 0.228**, i.e.
this week's death-side evidence nets to zero on the headline — the community lengthening and the
`w_com` fall cancel. **The case headline remains dominated by the composition parameter `w_od`**:
pushing it to 1 takes `u0` to **0.788**, taking the in-week route literally takes it to **0.848**.
That ±0.03 band is the honest width of this run's biggest judgement, wider than the whole of the
pipeline-evidence move, and it is the row a reader should check first. The `m_od` row shows that
adopting WHO's 5 days raw — i.e. assuming the anchor has not aged at all — would **lower** the
headline by 0.026 but not reverse the direction of the week. **The `b_h at U(42,46)` rows again show
that horizon 0 is essentially robust to the tail assumption while the +4 residual is not** (−0.034
cases, −0.052 deaths — about a quarter of each). On the **death** side the single largest sensitivity
remains the unresolvable tension of §3.12: reading the community channel as **20 % faster** moves
`u0` to **0.867** and `s4` to **0.204**. `UNWIND_FLOOR` is worth **−0.000** on the case headline this
week — it is a forward-looking rule change, not a lever pulled to move this number.

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-12-01** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method, and
none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>.
   Reverse-time-hazard nowcasting on right-truncated triangles, demonstrated on public weekly DRC
   Ebola data; surges handled by "replacing the last data point … as the running median of the
   previous three data points" — the rule applied in §3.10.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>; project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle normalised row
   by row to give the delay distribution; reporting delays "create downward bias in the latest data".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %".
   The empirical shape behind the front-loaded case profile and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>;
   preprint <https://arxiv.org/pdf/2405.08841> (fetched and text-extracted in the 2026-11-24 run;
   carried forward). **Load-bearing in §2.2 and §3.1**, quoted verbatim: *"Not accounting for right
   truncation can lead to underestimating the mean delay"*; *"Park et al. found that ignoring right
   truncation for a fast-growing epidemic with relatively long delays could result in underestimation
   of the mean delay distribution by up to 50 %"*; and, for the dynamical-bias term, *"During the
   increasing phase of an epidemic, patients who were infected recently are overrepresented in the
   recent data, leading to underestimation of delay intervals. Conversely, when the epidemic is
   decreasing … leading to the overestimation of delay intervals."*
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   (Publisher page and PubMed record refuse automated fetch; cited from the indexed record as in
   previous runs.) **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days. The
   external anchor for the level of the case routine mean (§4.3c).
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated fetch;
   cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks (95 % CI
   13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis for a long but
   shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "The uncertainty in the reporting delay is greatest in the most recently reported (last observed)
   weekly incidence data point; thus, we exclude the last weekly incidence data point." The excluded
   point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** — <https://www.researchgate.net/publication/333799937>.
   ~99 % of cases reported within roughly six weeks (D ≈ 42 d) in a strong European surveillance
   system — the lower reference point for `b_h` and the `b_h at U(42,46)` sensitivity rows.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in Germany,
   2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian occurrence-date nowcasting
   framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"** —
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September 2026**,
    last updated 9 September 2026; **re-fetched 2026-12-01 and unchanged**). The anchor for the
    post-mortem channel: onset-to-report Gamma implied mean ≈ **4 days**, onset-to-death (two
    convolved Gammas) implied mean ≈ **13 days**, and an onset-to-**notification** delay of implied
    mean ≈ **20 days** which that analysis deliberately does not use. The page also states that a
    later situation report can revise an earlier total up or down and that this revision process is
    **not modelled** — the mechanism this task estimates. **No current-outbreak count, case, death or
    date is taken from this page.**
11. **WHO, Disease Outbreak News, "Ebola disease caused by Bundibugyo virus — Democratic Republic of
    the Congo and Uganda" (2026-DON614, published 1 August 2026, corrigendum 3 August 2026)** —
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614> (cited from the
    2026-11-03 run's verified fetch; not re-fetched). Directly relevant to `q_deaths`: "the large
    number of reported cases on 22 July represents the completion of a data reconciliation exercise",
    with the matching death spike "including deaths that occurred earlier in the outbreak, rather
    than newly recorded deaths". **Used only as a mechanism statement; no current-outbreak figure is
    taken from it.**
12. **`baselinenowcast` package vignette, "Getting Started with baselinenowcast" (CRAN)** —
    <https://cran.r-project.org/web/packages/baselinenowcast/vignettes/baselinenowcast.html>
    (fetched 2026-11-10; carried forward). Methodological only; load-bearing for §3.12's circularity
    caveat: right-truncated counts "will typically show a decline in the number of reported
    observations in the most recent time points".
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>.
    **Deliberately NOT fetched this run**, because this run's parameters forbid taking
    current-outbreak figures from the web; the absence of that coherence check is recorded in §3.12.
14. **US CDC, Center for Forecasting and Outbreak Analytics, "Behind the Model: Nowcasting"** —
    <https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html> (**fetched
    2026-12-01; new citation this run**). Methodological only, and load-bearing for §4.1 and §7
    item 3, quoted verbatim: *"Due to delays in reporting, all recent infections may not yet be
    captured"*; *"To correct for this, a truncation distribution is included in the model"*;
    *"This delay can be measured by taking snapshots from disease databases over time"*; *"delays can
    vary over time and between locations"*; *"reporting delays may vary due to resource constraints
    or changes in reporting policies"*; *"the data reporting structure can change over time as the
    surveillance system and epidemic develop"*; and *"delay distributions and their associated
    uncertainty vary between health facilities, counties, or states"* — the basis for both the
    `UNWIND_FLOOR` rule and the widened `s_com`.

Two bounded web searches were run on **2026-12-01**:
`Bundibugyo Ebola DRC 2026 nowcast reporting delay backfill right truncation estimate` again
surfaced **no public nowcast, delay-distribution or right-truncation correction for this outbreak** —
the only items returned were WHO AFRO and ECDC situation-report mirrors and WHO Disease Outbreak News
pages, and **no current-outbreak figure from any search result is used**; and
`nowcasting reporting delay distribution partial unwind indicator mean reversion surveillance
pipeline bias` returned ref 14 and the `survinger` delay-correction vignette
(<https://ftp.fau.de/cran/web/packages/survinger/vignettes/delay-correction.html>), the latter
contributing only the general framing that a low reported-fraction means "the delay correction is
doing heavy lifting".

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, bed-occupancy shares and throughput proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model code;
where an in-repo source mixed such content with a population-level finding (for example
treatment-centre stock-out or nutritional-support reporting), only the facility-network availability
share was taken. `pharma_summary.json` was read far enough to establish that its recent content is
treatment-protocol material and was then **excluded from this analysis entirely** (§2.5).

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-12-01_nowcast_delay_model.py
```

(standard library only; ~2 min) prints the full derivation — the series provenance and the derived
anchor and cohort week, the pipeline holes and the no-revision assertion, the three-axis
reconciliation, the weekly-increment / laboratory / pending-sample / front-end / post-mortem /
running-median / harmonisation / death-channel tables, the explicit list of what the evidence cannot
assess, every prior with its named per-signal contribution, the Monte Carlo identities, the four-way
level check, the sensitivity grid, the implied counts with the CFR diagnostic and its degeneracy
warning, and the prior-run scoring — and writes the 18-row CSV.

Checks performed by the script and all passing (and re-verified independently after the run):

* **derivation, not assumption**: `anchor_date`, `current_week_ending`, the cohort days and the four
  horizon week endings are all computed from the series and the calendar; the script asserts
  `anchor 2026-11-29 = 12 366 / 6 082` against the runtime contract, that `current_week_ending` is a
  Sunday, and that the horizons are **2026-12-06 / 2026-12-13 / 2026-12-20 / 2026-12-27**;
* **three-axis reconciliation**: community + intra-CTE deaths equal the day's confirmed deaths on
  **7 of 7** days; printed positivity reconciles with the day's confirmations on **7 of 7**; series
  increments equal narrative new counts on **7 of 7** for cases and **7 of 7** for deaths;
* **no-revision assertion**: 2026-10-30 = 10 414 / 5 058, 2026-10-31 = 10 467 / 5 103, 2026-11-07 =
  10 920 / 5 323, 2026-11-14 = 11 376 / 5 568, 2026-11-20 = 11 762 / 5 775 and 2026-11-22 =
  11 886 / 5 832 are all unchanged since the previous run;
* **harmonisation arithmetic** `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted, and
  the cohort-week death chain printed to show the batch never re-entered;
* **week totals cross-checked against the series**: the narrative days sum to the series increments
  480 / 250 exactly;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.837, deaths 0.886);
* 18 data rows, header **byte-identical** to `2026-11-24_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`;
* file re-read from disk after writing and re-validated independently of the script.
