# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-15 (Tuesday) · **information cutoff** the repository as it stands on
2026-12-15 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-12-13 (epi week 50, Mon 7 Dec – Sun 13 Dec 2026)
**anchor_date** 2026-12-12 (Saturday) · **anchor** 13 210 confirmed cases / 6 598 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-12-15_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-12-08 file; 3 717 bytes)
**Model code** `reasoning/code/2026-12-15_nowcast_delay_model.py`
(standard library + numpy; 120 000 parameter replicates, seed 20261215, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~8 s)
**Prior run scored against** `forecasts/future_underreporting/2026-12-08_full.csv` and
`reasoning/2026-12-08_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the published history is read from the repository and the previous run is scored
inside the script (§8 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 50: of the DRC cases and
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

**Epi week 50 is the cleanest-reconciling week of the run series and the one in which the two
metrics part company most sharply at the channel level.** All four reconciliation axes close
exactly (§3), and for the first time the Ituri specimen-origin route closes on **every** day that
carries counts — 10 Dec 14 + 10 = 24, 11 Dec 15 + 7 = 22, 12 Dec 13 + 1 = 14, each against the
province's reported new confirmations, with the post-mortem positives equalling the reported
community deaths exactly (10, 7, 1). That turns `w_od`, the biggest judgement in the case model,
from an inference off positivity ratios into a **measurement**. On the headline numbers both
metrics now fall week on week (Mon–Sat cases **392 → 370, −5.61 %**; deaths **250 → 214,
−14.40 %**) — but the **entire** death fall sits in the community channel (**158 → 121, −23.4 %**)
while the intra-CTE channel is **flat (+1.1 %)**, and the community channel is precisely the one
INSP documents as throttled this week: North Kivu swabbed **two bodies on 8 December against 69
burials carried out**, carried a burial-alert queue of **99 / 89 / 76 / 78** on every published day,
and Tshopo turned 8–17 burial alerts a day into **one to three swabs** with no complete burial. So
the death-side fall is read as a pipeline effect, not as a shortening, and the dynamical-bias term
is no longer read off the death series at all (§4.2, §4.3). The case pipeline improved at the
**back** end (pending share 6.09 → **2.83 %**, tests per case flat, Ituri rings 78.3 → **82.7 %**,
contact register stable at −0.72 % within the week after last week's −28 % collapse) and worsened
at the **front** end (alerts −5.2 %, **investigation of validated alerts 100 → 88.9 %**, North Kivu
rings −2.5 pp and households −7.7 pp, Haut-Uélé point-of-entry reporting collapsing on three of six
days). And for the first time a batch revision of the **death** series is announced as **in
progress**, on every day 6–12 December: the Ituri/Tshopo harmonisation, **493 unallocated Ituri
deaths**, and INSP's own statement that "the figures currently published for Ituri and Tshopo may
still be revised".

Net: **cases `unreported_this_week` 0.835 → 0.834, tail `s4` 0.146 → 0.140; deaths 0.887 → 0.888,
tail 0.251 → 0.244.** Both headlines are flat to three decimals, and both tails are **thinner** —
not because the pipeline got faster at the far end (`b_h` was *extended* and `q_deaths` *raised*)
but because the **holiday window moved one horizon earlier** relative to the cohort: 24 December is
now day 17 rather than day 24, so mass deferred out of `l_2` lands mostly **inside** the `+3` and
`+4` weeks rather than beyond them (§4.3). That is the whole story of the tail move, and §8 isolates
it.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°212 (reporting day 12 Dec) records 52 new confirmed cases and 23 confirmed deaths across Ituri, Nord-Kivu and Haut-Uélé; `context_summary` 129 records transmission still sustained in Ituri and North Kivu with 19 health zones at ≥ 42 days without a new confirmed case |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-12-12** (204 dated rows). Last row **13 210 / 6 598**; the script asserts it.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-12-12** (Saturday).
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-12-15 (a Tuesday) is **2026-12-13**, which the script asserts to be a Sunday. The cohort is
  the seven days **Mon 7 Dec – Sun 13 Dec 2026 (epi week 50)**. The script asserts the four horizon
  week endings are **2026-12-20 / 2026-12-27 / 2027-01-03 / 2027-01-10**.
* **The cohort week is right-truncated in the DATA as well as by reporting delay.** Six of seven
  cohort days are published; **Sunday 13 December is not**. As in the 2026-12-08 run the completion
  rule is used **only** for the implied counts of §6; the published fractions take their
  week-on-week comparison from the **like-for-like Mon–Sat** pairing, which needs no completion.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror carries `latest_date`
  **2026-12-12** on cases (13 210), deaths (6 598), recoveries (3 721) and the isolation census
  (1 082). The anchor day's INSP source is SitRep **N°212**.
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — a **sixth** consecutive week. Durable.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — a **tenth**
    consecutive week.
  * The six published cohort days carry both metrics with no blank cell.
* **The series never revises.** Verified two ways. (a) The script asserts that every value the
  previous run quoted is unchanged, *including its own anchor*: 2026-10-30 = 10 414 / 5 058,
  2026-10-31 = 10 467 / 5 103, 2026-11-07 = 10 920 / 5 323, 2026-11-14 = 11 376 / 5 568,
  2026-11-20 = 11 762 / 5 775, 2026-11-22 = 11 886 / 5 832, 2026-11-29 = 12 366 / 6 082,
  2026-12-05 = **12 758 / 6 332**. (b) A direct **vintage diff across all ten data-sync commits**
  of this file (`git show <commit>:data/processed/DRC_numerical_data_daily.csv`, vintages
  2026-10-13 … 2026-12-15) returns **exactly one** change in the whole history: the blank
  2026-10-30 death cell being filled (`10 414/''` → `10 414/5 058`) between the 2026-11-03 and
  2026-11-10 vintages. **No case or death value has ever been revised in place.** This is
  structural and load-bearing for §7: *backfill can only ever appear as an addition to a **later**
  reporting week, never as a correction to the week it belongs to*, so occurrence-date backfill is
  invisible in this series by construction and the published fractions themselves remain
  unscorable.
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).

### 2.2 The WHO onset-to-report anchor — unchanged, and now **27 days stale**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**) is
still the only direct measurement of a delay in this outbreak:

> "… weeks 44 to 46 are still incomplete because of the delay between symptom onset and reporting,
> **whose median is five days and whose 90th percentile is 14 days**."

A lognormal with median 5.0 d and p90 14.0 d has `σ = ln(14/5)/1.2816 = 0.8034` and mean
`5 · exp(σ²/2) = 6.90 d`. A grep of all four summary files for `situation report 2[6-9]` returns
**only "situation report 27"** (43 hits), and for `data as of … November/December 2026` returns
only 1 Nov, 7 Nov and 15 Nov. There is still **no WHO external situation report 28** anywhere in
the repository, so the anchor was computed on data ending **27 days before the anchor day** and
before every pipeline change measured below. Its staleness is named in §3.12 as the single largest
unpriced risk of this run.

The three reasons it cannot be adopted raw are unchanged (right truncation; measured on the
onset-dated subset only; DHIS2 "reporting" ≠ appearing in the INSP national cumulative), and the
band stays `m_od ∈ 5.0 × U(0.88, 1.32)` before this week's adjustment.

### 2.3 `w_od` — the in-week route is now a **measurement**, and it reads higher

The composition weight `w_od` (share of the eventually-reported cohort travelling the fast,
onset-dated channel) rested in previous runs on (1) INSP's 27 July onset-curve coverage
(`context_summary` 67: 2 567 of 3 360 = **76.4 %**, now four and a half months old), (2) two stale
WHO week-43/44 cross-checks, and (3) an in-week route built from **positivity percentages** weighted
by provincial case shares — a route that reconciled on only one or two days.

**This week the route closes exactly, three days running, on counts.** `context_summary` **265** and
`npi_summary` **5** publish Ituri's specimen-origin counts on 10–12 December, and
`spread_summary` entries 0 and 1 publish the same days' confirmations and their community/CTE split:

| day | Ituri new-sample positives | Ituri post-mortem positives | sum | Ituri new confirmed cases | Ituri community deaths confirmed by post-mortem swab |
|---|---|---|---|---|---|
| 10 Dec | 14 (of 58) | **10** (of 74) | **24** | **24** ✓ | **10** ✓ |
| 11 Dec | 15 (of 116) | **7** (of 52) | **22** | **22** ✓ | **7** ✓ |
| 12 Dec | 13 (of 102) | **1** (of 69) | **14** | **14** ✓ | **1** ✓ |

Two identities hold **exactly** on all three days: `new + post-mortem = confirmations`, and
`post-mortem positives = community deaths confirmed by post-mortem swab`. Together they establish
that a **community death confirmed by post-mortem swab is a confirmed case that never travelled the
onset-dated living-case channel**. The national post-mortem share can therefore be read straight off
the day table of §3 rather than estimated:

```
raw post-mortem share  = community deaths / confirmed cases (Mon-Sat) = 121 / 370 = 32.70 %
```

Because the community channel is itself throttled this week (§3b), that raw share **understates**
the cohort's eventual post-mortem share. Applying the same throttle correction as `w_com`
(community count 121 → 135.0, cohort 370 → 384.0):

```
corrected post-mortem share = 135.0 / 384.0 = 35.2 %   ->  W_OD_INWEEK = 1 - 0.352 = 0.648
W_OD_SHIFT = round(0.50 x (0.648 - 0.76), 2) = -0.06   ->  w_od ~ U(0.64, 0.76), mid 0.700
```

against last week's mid **0.685**. The blend weight 0.50 against the 0.76 base is unchanged from
the three previous runs: the in-week route measures the *reported* composition of one week, the base
measures the *cohort* composition over the outbreak, and neither dominates.

**North Kivu does NOT reconcile the same way** — 10 Dec 15 + 14 = 29 against 42 confirmed, 11 Dec
16 + 10 = 26 against 29, 12 Dec 13 + 12 = 25 against 35. The province is confirming cases from
samples taken on **earlier** days. That is itself a lag signal; it is priced in
`ADJ_CASES_PROVREPORT`, not in `w_od`, and it is listed in §3.12 as a quantity the evidence bounds
but does not measure.

### 2.4 The 29 October Ituri harmonisation — 44 days parked, and a **new, live** one announced

The 29 October Ituri +314 death batch, withdrawn before it settled, is now **44 days** unsettled and
has not re-entered: the EW50 death chain is smooth and the printed national CFR moves 49.8 → 49.7 →
49.8 → 49.9 → 50.0 → 49.9 % with no step (`spread_summary` 0, SitReps N°207–212).

What is **new** this week is that `context_summary` **445** records an *in-progress* reconciliation
on **every day 6–12 December**:

> "a work of harmonisation and reconciliation of the data is under way between the team of the Data
> Management pillar and the provinces of Ituri and Tshopo, and … a harmonisation meeting with the
> stakeholders will be held for validation … 493 confirmed deaths are still carried on a separate
> 'to be allocated' line [in Ituri] … so the figures currently published for Ituri and Tshopo may
> still be revised."

This is the first week in which a batch revision of the **death** series is announced as in progress
rather than inferred from history. It is the basis for raising `q_deaths` (§4.1) and for
re-escalating `ADJ_CTE_RECONCILE` (§4.2) rather than unwinding it.

### 2.5 Qualitative summaries used

`data/context-summaries/context_summary.json` (461 entries), `data/spread-summaries/spread_summary.json`
(98), `data/npi-summaries/npi_summary.json` (260). Entries used by index: ctx 18, 19, 28, 29, 37,
62, 70, 95, 121, 129, 130, 150, 156, 194, 196, 204, 209, 215, 225, 230, 237, 242, 261, 265, 274,
284, 341, 371, 379, 386, 388, 395, 405, 423, 435, 441, 443–460; spread 0, 1, 2, 3, 8; npi 0, 5, 11,
13, 24, 106, 113, 132, 152, 210, 225, 226, 249.

`pharma_summary.json` was read only far enough to establish that its recent content is
treatment-protocol material, and was then **excluded from this analysis entirely** under the safety
boundary. Where a bed-occupancy or facility-availability share was needed (§3.9), it was taken from
`context_summary` 62 and `npi_summary` 11, which carry the population-level occupancy figure without
the protocol material.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — **both metrics now fall, for opposite reasons**

| week ending | Δ cases | Δ deaths |
|---|---|---|
| 2026-11-01 | 472 | 239 |
| 2026-11-08 | 458 | 228 |
| 2026-11-15 | 442 | 239 |
| 2026-11-22 | 454 | 239 |
| 2026-11-29 | 480 | 250 |
| **2026-12-06 (EW49, now fully observed)** | **474** | **302** |

Like-for-like **Mon–Sat**:

```
EW49  392 cases / 250 deaths            EW50  370 cases / 214 deaths
cases   370/392 = 0.9439  (-5.61 %)     deaths  214/250 = 0.8560  (-14.40 %)
```

`ADJ_CASES_DYNBIAS = 0.104 × (−5.61) = −0.584 %` (Charniga et al. 2024: a *decreasing* epidemic
leads to *overestimation* of delay intervals, so a fall shortens the modelled delay; coefficient and
±1.20 % cap unchanged from the 2026-12-08 run).

### 3.2 **The death fall is entirely in one channel** — the central finding of the run

`spread_summary` 0 publishes the community / intra-CTE split of confirmed deaths every day. Summing
Mon–Sat:

| | EW49 Mon–Sat | EW50 Mon–Sat | change |
|---|---|---|---|
| community deaths | 158 | **121** | **−23.42 %** |
| intra-CTE deaths | 92 | **93** | **+1.09 %** |
| confirmed cases | 392 | **370** | −5.61 % |

The **unthrottled** channel is flat. The channel that fell is the one INSP documents as throttled
all week (§3.8). Treating a documented throughput failure as evidence of a faster pipeline would be
exactly backwards, so the death dynamical-bias term is **decomposed**:

```
raw suppression  = 1 - (community ratio / case ratio) = 1 - 0.7658/0.9439 = 18.86 %
THROTTLE_ATTRIB_DAMP = 0.55            effective suppression = 10.38 %
throttle-corrected community count     121 / (1 - 0.1038) = 135.0
corrected community share              135.0 / (135.0 + 93) = 0.5921   (raw 0.5654)

ADJ_COM_DYNBIAS  = 0.104 x (-5.61)  = -0.584 %   <- the CASE ratio, not the community ratio
ADJ_CTE_DYNBIAS  = 0.104 x (+1.09)  = +0.113 %   <- the unthrottled channel's own ratio
ADJ_COM_THROTTLE = 0.040 x 18.86 x 0.55 = +0.415 %   (NEW channel)
```

`THROTTLE_ATTRIB_DAMP = 0.55` is a **judgement call**, named as such. It rests on: the intra-CTE
channel being flat; cases falling only 5.6 %; North Kivu's cumulative CFR stable at 57.3 % all week;
and against that, the genuine possibility that EW49's 302 deaths were themselves a catch-up surge
whose reversion is real. A purely mechanistic reading (suppressed fraction × clearance lag ÷ channel
mean) would put the community lengthening near **+5 %**; the charge is kept at the scale of the
other named channels and **both extremes are carried in the sensitivity grid** (§8), where they move
median `u0` by −0.001 and +0.003.

### 3.3 Laboratory throughput — the indicator is **flat**, and carries almost no information

Both weeks are built on the **same** basis — the provincial received/analysed lines of `npi_summary`
5 and `context_summary` 29 — so the comparison is like-for-like:

| day | received | analysed | pending |
|---|---|---|---|
| 7 Dec | 433 | 421 | 12 |
| 8 Dec | 615 | 610 | 5 |
| 9 Dec | 584 | 578 | 6 |
| 10 Dec | 473 | 461 | 12 |
| 11 Dec | 570 | 530 | **40** |
| 12 Dec | 581 | 564 | 17 |
| **week** | **3 256** | **3 164** | **92** |
| EW49 Mon–Sat (same construction) | 3 445 | 3 235 | — |

```
tests per confirmed case, RECEIVED : 8.788 -> 8.800   (+0.13 %)   <- carried
tests per confirmed case, ANALYSED : 8.253 -> 8.551   (+3.62 %)
ADJ_CASES_LAB = -0.392 x 0.134 x LAB_WEIGHT 0.70 x LAB_FLIPFLOP_DAMP 1.00 = -0.037 %
```

`LAB_FLIPFLOP_DAMP` is **released to 1.00** because there was no direction reversal (expansion, then
expansion); `LAB_WEIGHT` rises 0.50 → 0.70 on a direction run of two. Both are moot: at +0.13 % the
channel is worth less than four one-thousandths of a percent.

### 3.4 Pending samples — the pool **halved**, with one named contradiction

```
pending share   EW48 8.70 %  ->  EW49 6.09 %  ->  EW50 2.83 %
ADJ_CASES_PENDING = PENDING_PER_PP 0.1034 x 2.83 = +0.292 %     (EW49 +0.630 %)
```

The largest single-day pending is **North Kivu's 34 of 293 on 11 December**, two days before the
week ends. The anchor day is nearly clean (NK 6 of 306).

**Named contradiction, not absorbed into the point estimate.** INSP's Tshopo *aggregate* for
7–11 December (`context_summary` 29: "46 samples collected and received … for a single sample
analysed with a valid result") contradicts its own four daily Tshopo lines (9 + 23 + 6 + 15 = 53
received, all resolved into validated or non-validated results). The **daily** lines are used, as
in EW49, so the two weeks remain comparable; the aggregate is carried as a sensitivity row
(§8: `u0` and `s4` both move **0.000**) and the contradiction itself is charged to
`ADJ_CASES_PROVREPORT`. Bas-Uélé separately carried **36 samples in report** between its health-zone
offices and its laboratory on 11 December — a standing stock outside the daily flow, not counted.

### 3.5 The front-end cascade — **worse**, and one new channel

`npi_summary` 0 and `context_summary` 209/215 publish the national cascade every day:

| day | alerts | verified | validated | investigated | transferred | death alerts |
|---|---|---|---|---|---|---|
| 7 Dec | 4 400 | 4 400 | 499 | 499 | 262 | 138 |
| 8 Dec | 5 944 | 5 856 | 566 | 566 | 385 | 179 |
| 9 Dec | 4 955 | 4 955 | 566 | **444 (78.4 %)** | 267 | 180 |
| 10 Dec | 4 593 | 4 593 | 439 | **370 (84.3 %)** | 216 | 143 |
| 11 Dec | 4 849 | 4 849 | 510 | **439 (86.1 %)** | 275 | 198 |
| 12 Dec | 4 787 | 4 787 | 447 | **374 (83.7 %)** | 219 | **205** |

* **Alert volume.** EW49 mean 5 194 → EW50 mean 4 921, **−5.24 %**. Last week's +22.3 % rise was
  transient, so the hand-set `ADJ_CASES_ALERTVOL = −0.250 %` is replaced by a **formula** calibrated
  to reproduce it at its own input: `ALERTVOL_PER_PCT = 0.250/22.3 = 0.01121 %/%`, giving
  `ADJ_CASES_ALERTVOL = −0.01121 × (−5.24) = +0.059 %`.
* **NEW: the investigation gap.** In EW49 verification *and investigation* were 100 % on all six
  days. In EW50 investigation of validated alerts runs 78.4–86.1 % on four of six days:
  `2 692 / 3 027 = 88.9 %`, a **−11.07 pp** fall.
  `ADJ_CASES_INVESTGAP = INVEST_PER_PP 0.045 × 11.07 = +0.498 %` — the week's largest single
  case-side charge after `PROVREPORT`. `INVEST_PER_PP` is a **judgement call**: it is set so that a
  double-digit-pp collapse in the step immediately upstream of transfer scores at the same order as
  the other named structural channels (0.4–0.5 %), and it is tested in the grid.
* **Transfer.** `transferred/validated` 49.43 % → 53.65 %, **+4.22 pp**.
  `ADJ_CASES_TRANSFER = −0.16 × 4.22 × TRANSFER_DAMP 0.60 = −0.405 %`. The damp is new and
  specific: 8 December is INSP's own internally inconsistent day (its alert components do not sum to
  its stated total) and is the single highest transfer day (68.0 %), so the measured gain is taken
  at 60 %.
* **Contact follow-up and its base.** Rates 81.2 / 81.6 / 83.8 / 80.0 / 82.8 / 82.0 → mean
  **81.90 %** against EW49's 81.47 % (**+0.43 pp**). Crucially the register is now **stable within
  the week**: 31 581 → 31 353 (**−0.72 %**), far below the 15 % trigger, so
  `CFU_BASE_ARTEFACT_DAMP` is **released to 1.00**.
  `ADJ_CASES_CFU = −0.40 × 0.43 × 0.70 × 1.00 = −0.121 %`. Week on week the register is still
  **−13.1 %** below EW49's mean, but it has **rebuilt +10.7 %** off its 5 December trough of 28 319,
  so `ADJ_CASES_CONTACTBASE` unwinds 0.350 → target 0.100 at `UNWIND_FLOOR` → **+0.163 %**.
* **Rings and households.** Ituri ring opening **78.3 → 82.7 %** (+4.4 pp) →
  `ADJ_CASES_RING = −0.10 × 4.4 × 0.70 = −0.309 %`. North Kivu rings **72.6 → 70.2 %** (−2.5 pp) and
  households **54.1 → 46.3 %** (−7.7 pp), the 12 December figure being **5 of 31 households
  (16.1 %)** →
  `ADJ_CASES_NKRING = −0.10 × (−5.09) × NKRING_DAMP 0.33 = +0.168 %` — **a sign flip** from EW49's
  −0.445 %.
* **Unclassified-suspect stock** (series column): EW49 mean 1 140.8 → EW50 mean 1 064.3
  (**−6.71 %**) → `ADJ_CASES_ISOQUEUE = 0.09 × (−6.71) × 0.60 = −0.362 %` and
  `ADJ_CTE_CENSUS = 0.12 × (−6.71) × 0.60 = −0.483 %`.

### 3.6 Post-mortem ascertainment — the signal **weakened sharply**

`context_summary` 265 and `npi_summary` 5 give post-mortem and new-sample positivity on twelve
province-days. The ratio (post-mortem ÷ new-sample) reads 1.03, 0.76, 0.93, 1.78, 3.35, 0.69, 1.33,
0.56, 1.64, 1.05, 3.45, 0.11 — **mean 1.39**, and **below 1 on six of twelve**. In EW49 it ran
2.1–3.3× on *all six* days. With `PMASCERT_PER_RATIO = 0.450/(2.70−1) = 0.2647 %` per unit of ratio
excess, the target is `0.2647 × 0.39 = +0.103 %`; unwound from +0.450 at `UNWIND_FLOOR` →
**+0.190 %**.

### 3.7 Provincial reporting completeness — **eleven** named holes, raised to +0.500 %

`ADJ_CASES_PROVREPORT` is raised 0.237 → **+0.500 %** on the following, all inside the cohort week:

1. Haut-Uélé point-of-entry completeness **29.4 / 23.5 / 29.4 %** on 7, 9 and 12 December
   (ctx 150), the 9 December collapse explicitly attributed to connectivity and mobility.
2. Haut-Uélé's laboratory network covering **3 of 13 health zones (23 %) on every day** (ctx 150).
3. Only **23 of Ituri's 36 health zones** reported to the surveillance pillar on 12 December
   (ctx 194).
4. Ituri's community-engagement reporting covering **10 of 28 health zones (36 %)** on 9 December
   (ctx 194).
5. The **Mangala treatment centre unreachable** on 10 December — case-management data 27 of 28
   structures (ctx 62, ctx 194).
6. **South Kivu absent from the national alert tables** on 7, 8 and 9 December (ctx 121).
7. **Nord-Ubangi transmitted no point-of-entry indicator at all** on 11 December (ctx 19).
8. 8 December: verified + validated + invalidated **do not sum** to the stated alert total
   (ctx 209).
9. 9 December: **566 validated suspects carried forward unchanged** while the alert denominator fell
   ~17 % (ctx 209).
10. 12 December: national verification stated at **100 %** while Ituri reports **96.4 %** (ctx 209).
11. Tshopo's 7–11 December sample aggregate contradicting its own daily lines (§3.4).

### 3.8 Deaths: the community channel — **the truncation is downstream of alerting**

`context_summary` 70 and 341 publish the burial pillar's daily arithmetic:

| day | North Kivu | Ituri |
|---|---|---|
| 7 Dec | opened with **87** carried over + 84 new, 69 burials, 77 swabbed, **99 carried over** | 39 of 54 alerts (72.2 %), 35 of 42 swabbed (13 % failures) |
| 8 Dec | 62 received, 69 burials, **two bodies swabbed**, 8 sampling failures, **89 postponed**, two bodies at Musienene neither swabbed nor secured | 62 of 84 (74 %), 59 of 70 swabbed (11 %) |
| 9 Dec | 72 carried over + 92 received, 87 burials, 83 swabbed, **76 postponed** | 62 of 108 (57.4 %), 79 of 91 swabbed (15 %), 27 postponed |
| 11 Dec | 57 burials against 80 alerts (71.3 %), 68 swabbed | 67 of 83 (80.7 %), 61 of 79 swabbed |
| 12 Dec | 72 received on top of **76** carried over, 59 burials, 58 swabbed, **78 postponed**, three bodies at Musienene and Kalunguta not secured (body bag refused) | 50 of 67 (74.6 %), 52 of 58 swabbed, 8 postponed |

* **The front end is sound.** National death alerts ran **138, 179, 180, 143, 198, 205** (mean
  173.8 against EW49's 165.3), with the **anchor day the highest of the week**. The EW48 collapse at
  the observation edge has not recurred for a second week, so `ADJ_COM_DEATHALERTS` unwinds a second
  step (0.1375 → **+0.034 %**). **The truncation is downstream, in burial and swabbing.**
* **North Kivu's queue never clears.** 99 / 89 / 76 / 78 on every published day, mean **85.5**
  against EW49's two observations (65 and 87). The hand-set `ADJ_COM_NKBACKLOG = +0.850 %` becomes a
  **formula**, `NKBACKLOG_PER_ALERT = 0.850/87 = 0.00977 %` per queued alert, giving
  `0.00977 × 85.5 = +0.835 %` — still the single largest death-side charge.
* **NEW: `ADJ_COM_NKSWAB`.** North Kivu's daily swabs read 77, **2**, 83, 68, 58. Against the
  running median 68 the weekly deficit is `1 − 288/340 = 15.3 %`, in a province carrying
  `139/214 = 65.0 %` of the week's confirmed deaths.
  `ADJ_COM_NKSWAB = NKSWAB_PER_PCT 0.0302 × 15.3 × 0.650 = +0.300 %`. `NKSWAB_PER_PCT` is
  **calibrated** so the channel scores at one third of EW49's multi-week Ituri swab channel
  (+0.700 %), the duration ratio of a one-day collapse to a two-week one, scaled by the province
  weight.
* **Ituri burial completion** EW49 72.42 % → EW50 **71.76 %** (five published days; 10 December is
  not published) → `ADJ_COM_BURIAL = −0.28 × (−0.66) × 0.50 = +0.093 %`. Ituri's **swab failure
  rates stayed 10–15 %**, its long-run band, so `ADJ_COM_SWABCOLLAPSE` unwinds 0.325 → 0.100 at
  `UNWIND_FLOOR` → **+0.156 %**.
* **Tshopo flips sign.** 8 Dec one burial and one swab against 12 morgue alerts; 9 Dec one and one
  against 8, with **two of 13 swabs** carried out and 10 of 28 suspects sampled; 11 Dec **17 burial
  alerts → one swab, no complete burial**; 12 Dec 12 alerts → three swabs, again no complete burial.
  INSP's own words: post-mortem ascertainment in the province "remains almost entirely unachieved".
  `ADJ_COM_TSHOPO` moves **−0.100 → +0.150 %**, capped small because the province carries under 1 %
  of confirmed deaths.
* **Security raised to +0.400 %.** 7 Dec two bodies from an ADF-attributed attack at Belabela
  (Mandima) not sampled, three bodies intercepted at Ituri's crossings and only one secured; 8 Dec
  five bodies intercepted at Ituri's crossings with no swab taken; 11 Dec Haut-Uélé lost one body
  taken away before the burial team arrived; 12 Dec the Tshopo PK15 body not intercepted because the
  taxi drivers refused; 11–12 Dec the Ganga pay-administration commission sequestered; aggressions
  against responders named on 8, 10, 11 and 12 December.

### 3.9 Deaths: the intra-CTE channel

* **Bed occupancy flips the sign of `ADJ_CTE_OCCUPANCY`.** North Kivu's overall occupancy ran
  **63.9, 76.0, 80.0, 80.2, 79.7, 77.0 %** across the cohort week (npi 11), and `context_summary`
  62 (10 Dec) describes the North Kivu network as **saturated**. EW49's credit of −0.350 % for
  falling occupancy is withdrawn and the channel becomes a formula on the measured move:
  `ADJ_CTE_OCCUPANCY = OCC_PER_PP 0.020 × (+13.1 pp) = +0.262 %`.
* **`ADJ_CTE_RECONCILE` is re-escalated, not unwound**: 0.188 → **+0.450 %**, on §2.4's in-progress
  Ituri/Tshopo harmonisation reported on all seven days with 493 deaths unallocated.
* **`ADJ_CTE_STRIKE` raised 0.200 → +0.300 %**: the Masereka transit-centre stoppage persisted 8–9
  December "strongly affecting case management"; INSP names "the impact of the health professionals'
  strike movements on the functioning of the health areas and of the health facilities" on
  12 December; the community-engagement pillar's members' pay is delayed in Tshopo on 11 and
  12 December with "a duplication of names on that province's payment lists" (ctx 371).
* `ADJ_CTE_STOCKOUT` +0.100 % and `ADJ_CTE_UNAUTHEXIT` +0.150 % held — ctx 37 records discharges
  without medical advice on 7, 8, 9, 11 and **12 December (five suspects left the CT Jina)**, ctx 230
  a confirmed case absconded from Viadana, ctx 204 **18 suspected cases left unisolated in Tshopo**
  on 12 December. `ADJ_CTE_NORDUBANGI` unwinds to **+0.012 %**.

### 3.10 The batch channel: the running-median bound

Nowcast-It's rule (replace the latest point by the running median of the previous three; the excess
bounds the batch share):

```
cases  daily [48, 68, 81, 68, 53, 52]  lead-in [51, 90, 82]  excesses [0,0,13,0,0,0]  13/370 = 0.035
deaths daily [32, 29, 50, 50, 30, 23]  lead-in [31, 43, 52]  excesses [0,0,18,18,0,0] 36/214 = 0.168
```

The **case** bound is the **lowest of the run series** (EW48 0.088, EW49 0.099) and the **death**
bound the **highest** (EW48 0.112, EW49 0.136), driven by the 9–10 December pair of 50s against a
running median of 32. `q` moves in opposite directions accordingly (§4.1).

### 3.11 The four reconciliation axes — all close exactly

| axis | check | result |
|---|---|---|
| 1 | community + intra-CTE = the day's confirmed deaths | **6 of 6** |
| 2 | Ituri new-sample + post-mortem positives = Ituri confirmations, and post-mortem positives = community deaths | **3 of 3 days, both identities** (§2.3) |
| 3 | series increment = narrative new count | cases **6 of 6**, deaths **6 of 6** |
| 4 | provincial counts sum to the day's national cases | **6 of 6** |

No previous week in the run series closed all four. (The one axis that fails is North Kivu's
specimen-origin route, §2.3 — a *provincial* failure inside an otherwise exact national picture.)

### 3.12 What the permitted evidence does **not** let me assess

* **No reporting triangle and no onset-date curve by delay.** The delay PMF is **specified**, not
  estimated. Everything downstream inherits that.
* **No new WHO measurement.** The onset-to-report anchor is **27 days stale** at the anchor day and
  there is no situation report 28 anywhere in the repository. This is the largest unpriced risk.
* **No death-to-report delay is published for either death channel.**
* **No turnaround-time series**: §3.3's tests-per-case is a proxy and the cap is a cap.
* **THE CENTRAL AMBIGUITY OF THIS RUN.** Whether the −23 % fall in reported community deaths is a
  true decline or a throttled pipeline is **not determinable** from INSP's published counts.
  `THROTTLE_ATTRIB_DAMP = 0.55` is a judgement; both extremes are in the grid.
* **INSP contradicts itself inside the cohort week on at least four counts** (§3.7 items 8–11).
  Which side is right is not determinable; both readings are carried.
* **North Kivu's confirmation lag is bounded, not measured** (§2.3).
* **Whether the 29 October +314 ever re-enters is unknown at 44 days**, and whether the *announced*
  Ituri/Tshopo reconciliation and the 493 unallocated deaths land inside the forecast window is
  unknown. `q_deaths` prices it as a probability, not as a date.
* **Strike, security, supply and payment-arrears effects cannot be separated** from one another.
* **The holiday channel still has no in-outbreak evidence.** This outbreak began in May 2026 and has
  never passed an end-of-year period, so `HOLIDAY_DEFER_PROB` is pure prior — and it now reaches one
  horizon earlier than last week (§4.3).
* **Never-reported is out of scope here.** EW50 supplies fresh examples (the Mandima ADF bodies,
  the Tshopo PK15 body, five unswabbed bodies at Ituri's crossings, three unsecured at Musienene and
  Kalunguta); they belong to the separate underreporting task.
* **No public coherence check was fetched on the counts**: the run parameters forbid taking any
  current-outbreak figure from the web, so ECDC and WHO figure pages were deliberately not used for
  that purpose.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the WHO onset-to-report measurement of §2.2, (b) the in-repo pipeline
evidence of §2–§3 and (c) published EVD and nowcasting benchmarks (§9), then propagated by Monte
Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 7 Dec … 6 = Sun 13 Dec,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
   cases  : w_od     * Lognormal(m_od,  s_od)     <- WHO-anchored, ONSET-DATED
          + (1-w_od) * Lognormal(m_pm,  s_pm)     <- NON-ONSET-DATED / POST-MORTEM
   deaths : w_com    * Lognormal(m_com, s_com)    <- COMMUNITY
          + (1-w_com)* Lognormal(m_cte, s_cte)    <- INTRA-CTE
```

The nominal arrival day is `T = j + D`, then the holiday deferral of §4.3 is applied. Present in
EW50's own report iff `T ≤ 6`; present by the end of horizon week `+k` iff `T ≤ 6 + 7k`. Hence,
**inside every draw**

```
u0  = 1 - P(T <= 6)
l_k =     P(T <= 6+7k) - P(T <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(T <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(T ≤ x) = (1/7) Σ_{j=0..6} F_D(x−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261215**. The normal CDF uses the
Abramowitz & Stegun 7.1.26 rational approximation (absolute error < 1.5 × 10⁻⁷, far below the third
decimal place written out). The script asserts both identities, the pointwise monotonicity and
`0 ≤ · ≤ 1` on **every draw**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.434, 6.651)** mid **5.54** | U(0.70, 1.00) | U(0.04565, 0.15065) | U(56, 143) | `w_od` **U(0.64, 0.76)** |
| **DRC cases — post-mortem** | **U(12.093, 17.131)** mid **14.61** | U(0.60, 0.95) | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | **U(9.224, 14.354)** mid **11.79** | U(0.96, 1.50) | U(0.0901, 0.2357) | (same) | `w_com` **U(0.495, 0.605)** |
| **DRC deaths — intra-CTE** | **U(6.843, 9.697)** mid **8.27** | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally). The **base** bands, before this week's adjustments, are unchanged from the 2026-12-01
and 2026-12-08 runs: `m_od ∈ 5.0 × U(0.88, 1.32)`, `m_pm ∈ U(12.0, 17.0)`,
`m_com ∈ U(9.046, 14.077)`, `m_cte ∈ U(6.782, 9.610)`. The net adjustments of §4.2 are applied **to
the base**, not compounded on last week's bands — each week's `ADJ_*` set is a complete re-statement
of the deviation from baseline, which is why "unwinds" appear explicitly.

* **`b_h` re-anchored to U(56, 143)** on the observed overdue interval 22 Jul → 12 Dec = 143 days,
  with the 29 October batch still unsettled at 44 days.
* **`q_cases` unwound toward base**: EW49's +0.003 raise (for the 5 December spike, which is outside
  this cohort) is unwound at `UNWIND_FLOOR`, leaving +0.00075 → **U(0.04565, 0.15065)**, mid 0.0982.
  The mid sits **above** the week's running-median bound of 0.035, as it has in every quiet week:
  the bound is blind to a smooth batch by construction (§3.10), and the 29 October case-side
  harmonisation is still live.
* **`q_deaths` raised +0.008** → **U(0.0901, 0.2357)**, mid **0.1629**, which sits just **below**
  the week's death bound of 0.168. This **breaks six consecutive decaying raises** (+8.0, +5.5,
  +2.5, +1.0, +0.5, +0.4) and is the first raise driven by evidence **inside the cohort week** — the
  announced, in-progress Ituri/Tshopo reconciliation of §2.4 — rather than by the history of the
  22 July and 29 October batches.
* `s_com` stays at **U(0.96, 1.50)**: the community channel is still sharply bimodal across
  provinces (North Kivu swabbing 83 bodies one day and two the next; Tshopo at one to three a day).

### 4.2 Every judgement call, and what it rests on

Each row is a **named constant** in `reasoning/code/2026-12-15_nowcast_delay_model.py`, and the
script prints every contribution separately.

**DRC cases, net +0.773 %** (seventeen channels, eleven lengthening, six shortening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_PROVREPORT` | **+0.500 %** | eleven named reporting holes and self-contradictions (§3.7) |
| `ADJ_CASES_INVESTGAP` | **+0.498 %** | investigation of validated alerts 100 → 88.9 %, `0.045 × 11.07` (§3.5) — **NEW** |
| `ADJ_CASES_SECURITY` | **+0.400 %** | Mandima ADF bodies, Ganga sequestration, Pawa/Boma Mangbetu RECO access limits, Tshopo PK15 refusal (§3.8) |
| `ADJ_CASES_PENDING` | **+0.292 %** | `0.1034 × 2.83 %` pending share (§3.4) |
| `ADJ_CASES_STRIKES` | **+0.200 %** | Masereka stoppage; strike movements named every day; Tshopo payment delays and duplicate pay lists |
| `ADJ_CASES_PMASCERT` | **+0.190 %** | post-mortem/new-sample ratio 2.70 → 1.39, unwound at `UNWIND_FLOOR` (§3.6) |
| `ADJ_CASES_NKRING` | **+0.168 %** | NK rings −2.5 pp, households −7.7 pp, damped 0.33 (§3.5) — **sign flip** |
| `ADJ_CASES_CONTACTBASE` | **+0.163 %** | register rebuilt +10.7 % off its trough, unwound at `UNWIND_FLOOR` (§3.5) |
| `ADJ_CASES_NETWORK` | **+0.100 %** | Lolwa and Bavamazuwa 2 did not transmit for want of connectivity (7 Dec); Haut-Uélé's 9 Dec collapse attributed to connectivity |
| `ADJ_CASES_ALERTVOL` | **+0.059 %** | `−0.01121 × (−5.24 %)` (§3.5) — **formula replaces a constant** |
| `ADJ_CASES_LABSECURITY` | **+0.022 %** | second unwind step, no recurrence |
| `ADJ_CASES_LAB` | **−0.037 %** | tests per confirmed case +0.13 % on received; `LAB_WEIGHT 0.70`, flip-flop damp released (§3.3) |
| `ADJ_CASES_CFU` | **−0.121 %** | follow-up +0.43 pp on a now-stable base; artefact damp released (§3.5) |
| `ADJ_CASES_RING` | **−0.309 %** | Ituri ring opening 78.3 → 82.7 %, damped 0.70 (§3.5) |
| `ADJ_CASES_ISOQUEUE` | **−0.362 %** | unclassified-suspect stock −6.71 %, damped 0.60 (§3.5) |
| `ADJ_CASES_TRANSFER` | **−0.405 %** | `−0.16 × 4.22 pp × 0.60` (§3.5) |
| `ADJ_CASES_DYNBIAS` | **−0.584 %** | cases −5.61 % w/w Mon–Sat (§3.1) |

**DRC deaths, community, net +1.969 %**: `ADJ_COM_NKBACKLOG` **+0.835 %**, `ADJ_COM_THROTTLE`
**+0.415 %** (new), `ADJ_COM_SECURITY` **+0.400 %**, `ADJ_COM_NKSWAB` **+0.300 %** (new),
`ADJ_COM_SWABCOLLAPSE` **+0.156 %**, `ADJ_COM_BASUELE` **+0.150 %**, `ADJ_COM_TSHOPO` **+0.150 %**
(sign flip), `ADJ_COM_BURIAL` **+0.093 %**, `ADJ_COM_DEATHALERTS` **+0.034 %**,
`ADJ_COM_ITURIPENDING` **+0.019 %**; against `ADJ_COM_DYNBIAS` **−0.584 %** (§3.2, §3.8).

**DRC deaths, intra-CTE, net +0.905 %**: `ADJ_CTE_RECONCILE` **+0.450 %**, `ADJ_CTE_STRIKE`
**+0.300 %**, `ADJ_CTE_OCCUPANCY` **+0.262 %** (sign flip, now a formula), `ADJ_CTE_UNAUTHEXIT`
**+0.150 %**, `ADJ_CTE_DYNBIAS` **+0.113 %**, `ADJ_CTE_STOCKOUT` **+0.100 %**, `ADJ_CTE_NORDUBANGI`
**+0.012 %**; against `ADJ_CTE_CENSUS` **−0.483 %** (§3.9).

**`w_od`** shifted **−0.06** from base on the measured in-week route (§2.3): mid **0.700** against
0.685 last week. **`w_com`** shifted **−0.040** on the *throttle-corrected* community share (§3.2):
mid **0.550** against 0.584 last week. Taking the raw reported share instead would have given mid
0.523; that row is in the grid.

**New or changed rules this run.** `THROTTLE_ATTRIB_DAMP = 0.55` and the channel decomposition of
the death fall (§3.2); `INVEST_PER_PP = 0.045` (§3.5); `TRANSFER_DAMP = 0.60` on an
internally inconsistent day; `ALERTVOL_PER_PCT`, `NKBACKLOG_PER_ALERT` and `OCC_PER_PP` replacing
hand-set constants, each calibrated to reproduce the 2026-12-08 value at the 2026-12-08 input;
`NKSWAB_PER_PCT = 0.0302`; `LAB_FLIPFLOP_DAMP` released to 1.00 and `LAB_WEIGHT` raised to 0.70;
`CFU_BASE_ARTEFACT_DAMP` released to 1.00 (trigger 15 %, measured −0.72 %); `UNWIND_FLOOR = 0.75`
carried forward and binding on **seven** channels.

### 4.3 The holiday-deferral channel — **it now reaches one horizon earlier**

Cohort day 0 is **Mon 7 December**, so 24 December is **day 17** and 4 January is **day 28**. The
horizon thresholds are `u0 ≤ 6 | +1 ≤ 13 | +2 ≤ 20 | +3 ≤ 27 | +4 ≤ 34`.

```
HOLIDAY_WINDOW      = days 17 .. 28 from Mon 7 Dec  =  24 December 2026 .. 4 January 2027
HOLIDAY_DEFER_PROB  ~ U(0.08, 0.30)        mid 0.19     (unchanged)
HOLIDAY_EXTRA_DELAY ~ U(5, 14) days                     (unchanged)
```

**What changed.** Last week the window opened on day 24 and `l_2` closed on day 20, so the channel
could touch only `l_3`, `l_4` and `s_4`, and the 2026-12-08 run used a closed form (no deferred mass
could arrive by the next threshold). **This week the window opens on day 17, inside the `+2` week
(days 14–20)**, so it now moves mass out of `l_2` as well. It still **cannot touch `u0` (day ≤ 6) or
`l_1` (days 7–13), because 17 > 13**: the headline and the first late-report week remain **provably
free** of the holiday prior. The closed form no longer holds, so the deferral is computed **bin by
bin** against every affected threshold:

```
for each threshold T in {20, 27, 34}:
    lost(T) = h * sum over 1-day bins b in [17, 28) with midpoint c = b+0.5 <= T of
                  mass(b) * P(c + Delta > T),   Delta ~ U(5, 14)
    P(T) <- P(T) - lost(T);   then P is forced non-decreasing across T
```

**Why the tails got thinner despite `b_h` being extended and `q_deaths` raised.** Mass deferred out
of days 17–20 lands on days 22–34 — mostly **inside** the `+3` and `+4` weeks. Last week, deferral
from days 24–27 landed on days 29–41, mostly **beyond** `+4`. So the same prior that fattened `s_4`
by +0.013/+0.016 last week now fattens `l_3` and `l_4` instead: the grid (§8) shows
holiday-off → baseline worth **+0.007** on the case tail and **+0.008** on the death tail, against
+0.013/+0.016 a week ago. That, plus the thinner `l_2`, is the whole of this week's tail move.

The evidential basis for having a channel at all is unchanged and is methodological, not
outbreak-specific: Altmejd, Rocklöv & Wallin (§9 ref 15) report that reporting delays *"exhibit a
weekday and holiday pattern that need to be accounted for to draw conclusions from the data"*, and
the US CDC nowcasting explainer (§9 ref 14, **re-fetched 2026-12-15**) lists among the things a
nowcast must adjust for *"day of week and holiday effects, and differences in reporting between
population groups or health facilities"*. The band stays modest because INSP has published a daily
SitRep on every Sunday of this outbreak, so the national publication cadence is not calendar-driven;
what slows is the confirmation chain, provincial upward transmission and the data-management and
harmonisation work — all staffed by people who take the end-of-year break, and already losing
front-line staff to unpaid bonuses (§3.9).

### 4.4 Published medians

The median of a difference is not the difference of medians, so the `still_unreported` rows are
shifted bodily by the offset between their raw Monte Carlo median and the target built from the
**rounded** published `u0` and `l_k` medians. This makes the identities exact **in the written
file** while preserving the Monte Carlo interval widths; the cross-row ordering
(`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within each row
after that. The shifts this run (printed by the script) are **cases +0.0013, +0.0024, +0.0030,
+0.0042** and **deaths +0.0014, +0.0024, +0.0032, +0.0040** for k = 1…4. The **raw** Monte Carlo
medians of `still_unreported_+4` are **0.1358** (cases) and **0.2400** (deaths) against the
published **0.140** and **0.244**, so neither tail value is an artefact of the rounding shift.

### 4.5 Level check against the benchmarks (script output)

| block | channel means | routine mixture | full mixture | 2026-12-08 run |
|---|---|---|---|---|
| DRC cases | 7.95 d (onset-dated) / 19.73 d (post-mortem) | **11.49 d** | **15.54 d** | 11.53 / 15.49 |
| DRC deaths | 25.12 d (community) / 11.21 d (intra-CTE) | **18.86 d** | **24.38 d** | 19.35 / 24.26 |

* **(a) WHO, this outbreak** (the anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **7.95 d** —
  **+15 %**, against +13 % last week and +19 % the week before. Park et al. put the understatement
  at *"up to 50 %"* for a **fast-growing** epidemic; this one is **falling** on both metrics, so the
  allowance belongs at the low end of that range, which is where it sits.
* **(b) epiforecasts.io** (§9 ref 10; **re-fetched 2026-12-15 and unchanged**, data to 6 Sep 2026,
  last updated 9 Sep 2026): onset-to-report Gamma implied mean ≈ **4 d**, onset-to-death (two
  convolved Gammas) implied mean ≈ **13 d**, onset-to-**notification** implied mean ≈ **20 d**,
  which that analysis deliberately does not use. The modelled post-mortem channel's mean is
  **19.73 d** and sits essentially on that notification anchor.
* **(c) Chowell et al.** (§9 ref 5): mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North
  Kivu 2018–19. The comparable quantity is the case **routine** mean, here **11.49 d** — inside the
  published confidence interval for the second consecutive week.
* **(d)** The excess of the full mixture mean over all of these is the lumpy channel, pinned to a
  route **observed to run 99 days, now 44 days unsettled on its second instance, and with a third
  instance announced as in progress**.

---

## 5. Results

`forecasts/future_underreporting/2026-12-15_full.csv`, medians with 90 % intervals in brackets.

### DRC cases

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-13 | **0.834** | 0.791 – 0.870 |
| `late_report_fraction` | +1 | 2026-12-20 | 0.390 | 0.350 – 0.436 |
| `late_report_fraction` | +2 | 2026-12-27 | 0.168 | 0.143 – 0.194 |
| `late_report_fraction` | +3 | 2027-01-03 | 0.074 | 0.059 – 0.090 |
| `late_report_fraction` | +4 | 2027-01-10 | 0.062 | 0.047 – 0.079 |
| `still_unreported_fraction` | +1 | 2026-12-20 | 0.444 | 0.376 – 0.505 |
| `still_unreported_fraction` | +2 | 2026-12-27 | 0.276 | 0.219 – 0.332 |
| `still_unreported_fraction` | +3 | 2027-01-03 | 0.202 | 0.151 – 0.253 |
| `still_unreported_fraction` | +4 | 2027-01-10 | **0.140** | 0.098 – 0.185 |

### DRC deaths

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-13 | **0.888** | 0.856 – 0.918 |
| `late_report_fraction` | +1 | 2026-12-20 | 0.318 | 0.281 – 0.365 |
| `late_report_fraction` | +2 | 2026-12-27 | 0.169 | 0.145 – 0.198 |
| `late_report_fraction` | +3 | 2027-01-03 | 0.082 | 0.069 – 0.097 |
| `late_report_fraction` | +4 | 2027-01-10 | 0.075 | 0.060 – 0.091 |
| `still_unreported_fraction` | +1 | 2026-12-20 | 0.570 | 0.511 – 0.622 |
| `still_unreported_fraction` | +2 | 2026-12-27 | 0.401 | 0.337 – 0.460 |
| `still_unreported_fraction` | +3 | 2027-01-03 | 0.319 | 0.256 – 0.380 |
| `still_unreported_fraction` | +4 | 2027-01-10 | **0.244** | 0.186 – 0.304 |

Identities on the published medians: cases `0.390 + 0.168 + 0.074 + 0.062 = 0.694`, `+ 0.140 =
0.834` ✓; deaths `0.318 + 0.169 + 0.082 + 0.075 = 0.644`, `+ 0.244 = 0.888` ✓.

**How to read it.** About **83 %** of the cases and **89 %** of the deaths that epi week 50 will
eventually contribute were missing from the report covering that week. Cases backfill fast — nearly
half the missing mass (0.390 of 0.834) arrives in week +1 and two thirds within two weeks — and
**14.0 %** of the cohort is still outstanding after four weeks. Deaths backfill slower at every
horizon: only 0.318 of 0.888 arrives in week +1, **40.1 %** of the cohort is still missing after two
weeks, and **24.4 %** after four. The `l_4 ≈ l_3` shape on both metrics is the holiday channel
(§4.3) piling deferred mass into the week ending 10 January, not a pipeline feature.

---

## 6. Implied counts (context only — **not** a count forecast)

The cohort week is missing its Sunday, so the implied counts (and only these) use a completion rule.
Observed Sunday shares of the last four fully observed weeks: **cases 12.7, 14.3, 10.0, 17.3 %;
deaths 10.5, 9.2, 10.4, 17.2 %.** After the EW49 miss recorded in §7(a) the death band is widened on
the high side:

```
cases  Sunday share ~ U(0.100, 0.195), mid 0.1475  ->  R_W = 370/(1-0.1475) = 434
deaths Sunday share ~ U(0.085, 0.185), mid 0.1350  ->  R_W = 214/(1-0.1350) = 247
R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ]
```

| G | metric | eventually-reported cohort | in its own report | late +1..+4 | later than +4 |
|---|---|---|---|---|---|
| 0.90 | cases | 346 | 58 | 240 | 49 |
| 0.90 | deaths | 185 | 21 | 119 | 45 |
| 1.00 | cases | 434 | 72 | 301 | 61 |
| 1.00 | deaths | 247 | 28 | 159 | 60 |
| 1.08 | cases | 501 | 83 | 347 | 70 |
| 1.08 | deaths | 298 | 33 | 192 | 73 |

**Degeneracy warning, unchanged:** at `G = 1` the bracket collapses to 1 on both metrics, so the
implied cohort CFR there is identically the week's own report-date ratio and carries no independent
information. These are **context** numbers.

---

## 7. Comparison with the 2026-12-08 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-12-08_full.csv` and
`reasoning/2026-12-08_future-underreporting-full.md`, and is scored inside the script. Published
then: cases `u0` **0.835** / `s4` **0.146**; deaths `u0` **0.887** / `s4` **0.251**.

**What can and cannot be scored.** The published series never revises (§2.1, now confirmed across
**ten** vintages), so occurrence-date backfill for EW49 is invisible in it **by construction** and
the published fractions themselves remain unscorable. What *is* scorable: the completion rule, the
growth interval, each judgement call against the next week's evidence, and the pipeline diagnoses.
EW49 is now **fully observed** (474 cases / 302 deaths), which makes the first two resolvable.

1. **Completion rule — RESOLVED, ONE MISS.** EW49's Sunday 6 December increment is **82 cases /
   52 deaths**. The realised Sunday shares are **17.30 %** (cases) and **17.22 %** (deaths) against
   the bands `U(10.0, 19.0) %` and `U(9.0, 16.5) %`: cases **inside**, deaths **above the top of the
   band**. Implied full weeks 458 and 287 against realised 474 and 302 — **−3.4 %** and **−5.0 %**.
   → the **death Sunday band is widened on the high side** to `U(8.5, 18.5) %` (§6).
2. **Growth interval — THE DEATH BAND BROKE A SECOND TIME, IN THE OPPOSITE DIRECTION.** Last week it
   was re-centred to 1.00 on [0.90, 1.08] and read metric by metric. Realised Mon–Sat ratios: cases
   **0.944 inside**, deaths **0.856 below the lower edge**. Deaths broke the *same* interval on the
   high side (+11.6 %) and then the low side (−14.4 %) in consecutive weeks. → the death growth band
   is widened to **[0.82, 1.18]** and, more importantly, **the death dynamical-bias term is no
   longer read off the death series at all** (§3.2). This is the single largest methodological
   change of the run.
3. **`ADJ_COM_NKBACKLOG` +0.850 %, the EW49 run's dominant death call — RIGHT, AND IT DID NOT
   CLEAR.** The North Kivu queue ran 99 / 89 / 76 / 78 on every published day. → held, and converted
   from a hand-set constant into a formula on the measured queue, so that next week's number follows
   the evidence automatically.
4. **`ADJ_CASES_PENDING`, made a formula last week — VINDICATED.** The pool genuinely cleared:
   8.70 → 6.09 → **2.83 %**. A new 34-sample North Kivu spike on 11 December is inside the measured
   share, not an override. Turning that channel into a formula was the right call and is the
   template for the three further conversions this run.
5. **`LAB_FLIPFLOP_DAMP = 0.75` — VINDICATED.** The indicator is now **flat (+0.13 %)**: it carried
   almost no information, which is exactly what damping it assumed. The damp is released (no
   reversal) but the weight stays below 1.
6. **`ADJ_CASES_ALERTVOL` −0.250 % for a +22.3 % alert rise — THE RISE WAS TRANSIENT.** Alerts fell
   back **−5.2 %**. → the hand-set constant is replaced by a formula so that a transient move
   unwinds itself.
7. **`ADJ_CASES_CONTACTBASE` +0.350 % for the −28 % register collapse — PARTLY WRONG.** The register
   rebuilt **+10.7 %** off its 5 December trough and was stable within this week (−0.72 %). → unwound
   at `UNWIND_FLOOR`, and `CFU_BASE_ARTEFACT_DAMP` released. The lesson (the base "swings ±25 % day
   to day") has now been learnt in both directions.
8. **`ADJ_COM_DEATHALERTS` and `ADJ_COM_SWABCOLLAPSE`, unwound last week — RIGHT TO UNWIND.** Death
   alerts held 138–205 with the anchor day the **highest** of the week; Ituri's swab failure rates
   stayed 10–15 %. Both unwind a second step. The 2026-12-08 run's framing — "the signal did not
   disappear, it **moved**" — held again: it moved from Ituri's swabbing to North Kivu's queue, and
   the province-specific channels followed it.
9. **`ADJ_CTE_OCCUPANCY` −0.350 % — WRONG IN DIRECTION.** North Kivu occupancy rose **63.9 →
   77.0 %** across the cohort week and `context_summary` 62 calls the network **saturated**. → sign
   flipped and made a formula on the measured move.
10. **`q_deaths`'s six decaying raises — THE DECAY IS BROKEN, on in-week evidence.** For six runs
    the raise shrank (+8.0, +5.5, +2.5, +1.0, +0.5, +0.4) because the evidence was historical. This
    week the reconciliation is **announced as in progress on all seven cohort days**, so the raise
    goes back up to **+0.8 %**. `ADJ_CTE_RECONCILE` is re-escalated rather than unwound for the same
    reason.
11. **Its `w_od` route — SUPERSEDED BY A BETTER ONE.** Last week's route read 0.61 from
    positivity-weighted provincial shares with one exact day. This week the same underlying data
    close on **counts**, on **three days**, through **two independent identities**, so the route
    becomes a measurement and reads **0.648**. The shift to base narrows −0.08 → **−0.06**.
12. **Tail drift.** `s4_cases` 0.131 → 0.146 → **0.140** and `s4_deaths` 0.231 → 0.251 → **0.244**.
    Both move **down** despite `b_h` being extended (136 → 143 d) and `q_deaths` raised, because the
    holiday window shifted one horizon earlier relative to the cohort and now deposits its deferred
    mass **inside** `+3`/`+4` rather than beyond `+4` (§4.3). It is the second consecutive run in
    which the tail moves mainly for a **calendar** reason.

**Methodological changes of this run.** (a) The **channel decomposition of the death fall**, with
`ADJ_COM_THROTTLE` and `THROTTLE_ATTRIB_DAMP = 0.55`, and the death dynamical-bias term taken off
the case ratio (item 2). (b) **`w_com` is throttle-corrected** before the shift is taken, because a
throttled channel under-reports its own share of the cohort it will eventually report. (c) **`w_od`
becomes a measurement** (item 11). (d) **The holiday deferral is computed bin by bin** against every
affected threshold, because the closed form no longer holds (item 12). (e) **Three hand-set
constants become formulas** — `ALERTVOL`, `NKBACKLOG`, `CTE_OCCUPANCY` — each calibrated to
reproduce the 2026-12-08 value at the 2026-12-08 input. (f) **One new case channel**,
`ADJ_CASES_INVESTGAP`. (g) **Two damps released** on their own triggers (`LAB_FLIPFLOP_DAMP`,
`CFU_BASE_ARTEFACT_DAMP`). (h) **The death Sunday-share and growth bands are widened** after the
EW49 misses (items 1–2).

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.834** | **0.136** |
| **2026-12-08 parameter set entire (isolates this week's evidence)** | **0.835 (+0.001)** | **0.137 (+0.001)** |
| **holiday channel OFF** | **0.834 (+0.000)** | **0.129 (−0.007)** |
| **holiday defer prob at 0.45 (severe)** | **0.834 (+0.000)** | **0.145 (+0.010)** |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.779 (−0.055)** | 0.095 (−0.041) |
| `w_od` held at the 2026-12-08 U(0.62, 0.74) | 0.838 (+0.004) | 0.139 (+0.003) |
| `w_od` at the **raw** in-week share U(0.61, 0.73) | **0.840 (+0.006)** | 0.140 (+0.004) |
| `m_od` at WHO's raw 5 d, no truncation allowance | **0.817 (−0.017)** | 0.132 (−0.004) |
| net case adjustment set to zero | 0.833 (−0.002) | 0.135 (−0.001) |
| `INVESTGAP` and `PROVREPORT` both removed | 0.832 (−0.002) | 0.135 (−0.001) |
| Tshopo weekly aggregate instead of its daily lines | 0.834 (+0.000) | 0.136 (+0.000) |
| `s_od` held at U(0.70, 0.90) | 0.838 (+0.004) | 0.132 (−0.004) |
| cases `q` held at the 2026-12-08 band | 0.835 (+0.000) | 0.137 (+0.001) |
| `b_h` held at U(56, 136) | 0.834 (+0.000) | 0.135 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.834 (+0.000) | **0.101 (−0.035)** |
| **baseline (DRC deaths)** | **0.888** | **0.240** |
| **2026-12-08 parameter set entire** | **0.887 (−0.001)** | **0.240 (−0.001)** |
| **holiday channel OFF** | **0.888 (+0.000)** | **0.232 (−0.008)** |
| **holiday defer prob at 0.45 (severe)** | **0.888 (+0.000)** | **0.251 (+0.011)** |
| **`THROTTLE_ATTRIB_DAMP = 0` (the fall is a TRUE decline)** | **0.887 (−0.001)** | **0.235 (−0.005)** |
| **THROTTLE at full mechanistic strength (+5 %, damp 1.0)** | **0.891 (+0.003)** | **0.251 (+0.011)** |
| `ADJ_COM_NKBACKLOG` removed | 0.887 (−0.001) | 0.239 (−0.001) |
| `ADJ_CTE_RECONCILE` removed | 0.887 (−0.000) | 0.240 (−0.000) |
| **deaths `m_com` shortened 20 % (fast-swab reading)** | **0.870 (−0.017)** | **0.217 (−0.023)** |
| deaths `w_com` held at the 2026-12-08 U(0.529, 0.639) | 0.887 (−0.000) | 0.245 (+0.005) |
| deaths `w_com` at the **raw** reported share | 0.888 (+0.000) | 0.236 (−0.004) |
| net death adjustments set to zero | 0.885 (−0.002) | 0.238 (−0.003) |
| deaths `q` held at the 2026-12-08 band | 0.886 (−0.001) | 0.236 (−0.005) |
| deaths `b_h` held at U(56, 136) | 0.888 (+0.000) | 0.239 (−0.001) |
| deaths `b_h` at U(42, 46) | 0.888 (+0.000) | **0.183 (−0.058)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the published
medians by ≤ 0.004 — Monte Carlo noise plus the median-coherence shift of §4.4.)

Read:

* **The "2026-12-08 parameter set entire" rows reproduce last week's published numbers almost
  exactly** (0.835/0.137 and 0.887/0.240 against 0.835/0.146 and 0.887/0.251 — the `s4` gap being
  the holiday-window re-anchoring of §4.3, which is a frame change, not a parameter change). The
  harness is stable and every move below is this week's choices.
* **The headline is again almost entirely insensitive to this week's pipeline evidence.** Zeroing
  the whole net case adjustment moves `u0` by **−0.002**; removing the two biggest new case channels
  together moves it by **−0.002**; zeroing both death adjustments moves it by **−0.002**. At
  `u0 ≈ 0.83–0.89` the quantity is a saturating function of the delay level. **The channels matter
  for the shape, the tail and the diagnosis of where the pipeline is failing far more than for the
  headline** — and that remains the honest, slightly uncomfortable finding of this model.
* **The case headline is dominated by `w_od`**: pushing it to 1 takes `u0` to **0.779**; taking the
  raw (uncorrected) in-week share takes it to **0.840**. That is the row a reader should check
  first, and it is **narrower than last week** (+0.006 against +0.013) precisely because the route
  is now measured rather than inferred.
* **The central ambiguity costs less than feared.** Reading the community-death fall as entirely
  true (`THROTTLE_ATTRIB_DAMP = 0`) gives 0.887/0.235; reading it at full mechanistic strength gives
  0.891/0.251. The **whole** span of that judgement is **0.004 on `u0`** and **0.016 on `s4`** —
  smaller than the holiday prior's span. It matters for the narrative, not for the headline.
* **The holiday channel behaves as designed**: `u0` unchanged to three decimals under every variant;
  `s4` moving **+0.007/+0.008** at the baseline band and **+0.016/+0.019** between "off" and
  "severe". If the reader rejects the holiday prior outright, subtract roughly 0.007 from the case
  tail and 0.008 from the death tail and add them back to `l_2`, `l_3` and `l_4`.
* **Horizon 0 is robust to the tail assumption while the +4 residual is not**: `b_h at U(42,46)`
  moves `u0` by 0.000 on both metrics and `s4` by **−0.035** (cases) and **−0.058** (deaths).
* On the **death** side the single largest sensitivity remains the unresolvable tension of §3.12:
  reading the community channel as **20 % faster** moves `u0` to **0.870** and `s4` to **0.217**.

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-12-15** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method, and
none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>.
   Reverse-time-hazard nowcasting on right-truncated triangles; surges handled by "replacing the
   last data point … as the running median of the previous three data points" — the rule applied in
   §3.10. The toolbox *"explicitly allows for non-stationarity in reporting delay patterns, using a
   windowed estimate of the delay distribution to accommodate shifts due to changing surveillance
   systems or field conditions"* — the published warrant for §3.2's throttle channel.
   (Cited from previous runs' verified fetches plus a 2026-12-15 search; not re-fetched in full.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.14.25333653.full.pdf>. Reporting triangle
   normalised row by row to give the delay distribution; reporting delays "create downward bias in
   the latest data".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %".
   The empirical shape behind the front-loaded case profile and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>;
   preprint <https://arxiv.org/pdf/2405.08841>. **Load-bearing in §2.2, §3.1 and §3.2**, quoted
   verbatim: *"Not accounting for right truncation can lead to underestimating the mean delay"*;
   *"Park et al. found that ignoring right truncation for a fast-growing epidemic with relatively
   long delays could result in underestimation of the mean delay distribution by up to 50 %"*; and
   *"During the increasing phase of an epidemic, patients who were infected recently are
   overrepresented in the recent data, leading to underestimation of delay intervals. Conversely,
   when the epidemic is decreasing … leading to the overestimation of delay intervals."* **This is
   the first run in which that second half binds on BOTH metrics.**
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   (Publisher page and PubMed record refuse automated fetch; cited from the indexed record as in
   previous runs.) **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days. The
   external anchor for the level of the case routine mean (§4.5c).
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
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (**re-fetched 2026-12-15**; page data still
    current to **6 September 2026**, last updated 9 September 2026 — **unchanged**). The anchor for
    the post-mortem channel: onset-to-report Gamma implied mean ≈ **4 days**, onset-to-death (two
    convolved Gammas) implied mean ≈ **13 days**, and an onset-to-**notification** delay of implied
    mean ≈ **20 days** which that analysis deliberately does not use (*"We do not use the reanalysis
    onset-to-notification delay, a near-exponential Gamma with mean about 20 d"*). The page also
    states that *"A later situation report can revise an earlier total up or down as suspects are
    reclassified"* and that this revision process is **not modelled** — the mechanism this task
    estimates. **No current-outbreak count, case, death or date is taken from this page.**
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
    observations in the most recent time points". **This is exactly the trap §3.2 is built to
    avoid**: a decline in the most recent reported community deaths is as consistent with truncation
    as with a real fall.
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>.
    **Deliberately NOT used this run**, because this run's parameters forbid taking current-outbreak
    figures from the web; the absence of that coherence check is recorded in §3.12.
14. **US CDC, Center for Forecasting and Outbreak Analytics, "Behind the Model: Nowcasting"** —
    <https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html> (**re-fetched
    2026-12-15; unchanged**). Methodological only, and load-bearing for §4.1, §4.3 and §7 items 5
    and 9, quoted verbatim: *"To correct for this, a truncation distribution is included in the
    model, which adjusts results"*; *"Delays may also vary over time and between locations"*; and
    *"These include day of week and holiday effects, and differences in reporting between population
    groups or health facilities."*
15. **Altmejd A., Rocklöv J., Wallin J., "Nowcasting Covid-19 statistics reported with delay: a
    case-study of Sweden", arXiv:2006.06840** — <https://arxiv.org/abs/2006.06840>, full text at
    <https://ar5iv.labs.arxiv.org/html/2006.06840> (fetched 2026-12-08; carried forward).
    Methodological only, and the direct basis for §4.3: *"the Swedish reporting lag follows a
    calendar pattern"*; delays *"exhibit a weekday and holiday pattern that need to be accounted for
    to draw conclusions from the data"*; *"These extra parameters are created to account for the
    under-reporting that occurs during weekend and holidays."*
16. **`surveillance` R package, `nowcast()` reference manual (CRAN)** —
    <https://search.r-project.org/CRAN/refmans/surveillance/html/nowcast.html> (**fetched
    2026-12-15; new citation this run**). Methodological only, and the published warrant for §3.2's
    treatment of a delay distribution that changes inside the estimation window, quoted verbatim:
    *"the delays are subject to a delay distribution, which may, or may not, vary over time"*; the
    `bayes.trunc.ddcp` method is a *"Fully Bayesian method allowing for change-points in the delay
    distribution, e.g., due to speed-ups in the reporting process"*, and a first-order change-point
    *"allows the delay distribution to change towards faster or slow reporting as time progresses"*.
    The documentation's own caveat — that change-point modelling *"should be used only when detailed
    information about changes in the delay distribution is available"* — is why
    `THROTTLE_ATTRIB_DAMP` is damped to 0.55 and carried at both extremes in §8 rather than applied
    in full.

Three bounded web searches were run on **2026-12-15**:
`nowcasting reporting delay backfill right truncation surveillance 2026 method weekly incidence`;
`time-varying reporting delay distribution nowcasting surveillance disruption changing delay
assumption stable delays` (which produced ref 16 and the ref 1 non-stationarity statement); and
`Bundibugyo Ebola DRC 2026 nowcast reporting delay right truncation December estimate`, which again
surfaced **no public nowcast, delay-distribution or right-truncation correction for this outbreak** —
only WHO AFRO, WHO DON and ECDC situation-report mirrors, the newest around 20 October 2026 — and
**no current-outbreak figure from any search result is used anywhere in this forecast**. A WHO AFRO
weekly external situation report surfaced by the third search was opened but its text could not be
extracted, so nothing is quoted or taken from it.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, bed-occupancy shares and throughput proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model code;
where an in-repo source mixed such content with a population-level finding (for example
treatment-centre stock-out or nutritional-support reporting), only the facility-network availability
share was taken. `pharma_summary.json` was read far enough to establish that its recent content is
treatment-protocol material and was then **excluded from this analysis entirely** (§2.5); the bed
occupancy of §3.9 is taken from `context_summary` 62 and `npi_summary` 11 instead.

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-12-15_nowcast_delay_model.py
```

is deterministic (seed 20261215) and re-creates
`forecasts/future_underreporting/2026-12-15_full.csv` byte for byte. It asserts, in this order:

* **the derived frame**: `anchor_date` = 2026-12-12 with 13 210 / 6 598; `current_week_ending` =
  2026-12-13 and a Sunday; the cohort week Mon 7 – Sun 13 December; the four horizon week endings
  2026-12-20 / 2026-12-27 / 2027-01-03 / 2027-01-10;
* **the pipeline-hole inventory**, and that all six published cohort days carry both metrics;
* **no revision**: the eight values the previous run quoted are unchanged, confirmed independently
  by a **ten-vintage** git diff that returns exactly one change in the file's whole history (a blank
  cell being filled);
* **all four reconciliation axes** (6/6, 6/6, 6/6 and both Ituri identities on 3/3 days), and that
  the narrative day table sums to the Mon–Sat series increments 370 / 214 exactly;
* **the two death-channel sums**: community + intra-CTE = 214 for EW50 and 250 for EW49 Mon–Sat;
* every fraction ∈ [0, 1] on **every draw** and in the written file, to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.834, deaths 0.888);
* the holiday deferral is applied only to bins from day 17 onward, so `u0` and `l_1` are **provably**
  untouched by it (17 > 13), and the deferred CDF is forced monotone across all thresholds;
* 18 data rows, header **byte-identical** to `2026-12-08_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines, 3 717 bytes;
* `horizon_week_ending` = `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`; `country` = `DRC`, `forecast_date`, `anchor_date` and
  `current_week_ending` constant across all 18 rows;
* the file re-read from disk after writing and re-validated independently of the script (and again
  by a separate verification script outside it).
