# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-29 (Tuesday) · **information cutoff** 2026-12-29T01:14Z (the shared issue
time in the pipeline runtime contract)
**current_week_ending** 2026-12-27 (epi week 52, Mon 21 Dec – Sun 27 Dec 2026)
**anchor_date** 2026-12-25 (Friday) · **anchor** 14 001 confirmed cases / 7 066 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-12-29_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-12-22 file; 3 717 bytes)
**Model code** `reasoning/code/2026-12-29_nowcast_delay_model.py`
(standard library + numpy; 120 000 parameter replicates, seed 20261229, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~10 s)
**Previous run scored against** `forecasts/future_underreporting/2026-12-22_full.csv` and
`reasoning/2026-12-22_future-underreporting-full.md`. **No `prior_forecasts/` mount exists in this
working tree**; the published history is read from the repository and the previous run is scored
inside the script (§8 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 52: of the DRC cases and
deaths of that week **that will eventually be reported as confirmed**, what share was missing from
the reports covering that week, and what share arrives as **late reports** in each of the following
four weeks. It is **not** a four-week count forecast, and it **excludes cases and deaths that are
never reported at all** — those belong to the separate underreporting task in
`forecasts/underreporting/`.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

---

## 0. The week in one paragraph

**Epi week 52 is the week backfill stopped being an inference and became an observation, and the
week the holiday window moved inside the cohort itself.** On **26 December** INSP reported 47 new
confirmed cases "in the past 24 hours", confirmed that figure with its own province split
(Ituri 10 + North Kivu 37 = 47), and then carried the national cumulative from **14 001 to
14 082** — a rise of **81**. The **34-case** remainder, together with **+4 deaths on 24 December**
and **+14 on 26 December** (and a **−1** correction on 27 December), entered the database without
being counted as any day's notifications. That is **+34 cases and +17 deaths of retrospective
addition inside one week** — 7.87 % and 6.54 % of the week's cumulative increment — and it is the
**first directly observed backfill of the run series**. Second, because `current_week_ending` has
marched forward to 27 December, cohort day 0 is **Mon 21 December**, so the end-of-year window
(24 Dec – 4 Jan) is **days 3 to 14** of the cohort: for the first time it **reaches inside
`u0` itself**, and for the first time it can be **measured** rather than assumed — the response
pipeline's throughput on 25–27 December fell **22.7 % (alerts), 27.5 % (validated), 24.8 %
(transferred)** against the same week's Mon–Thu, against a day-of-week control of −2.3 / −13.8 /
−14.0 % in EW51. Net: **cases `unreported_this_week` 0.839 → 0.863, tail `s4` 0.142 → 0.145;
deaths 0.887 → 0.900, tail 0.246 → 0.237.** The sensitivity grid (§8) shows the whole of the case
headline's move is the **calendar frame**, not this week's parameters: running last week's entire
parameter set through this week's frame gives **exactly 0.863** as well.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°227 (reporting day 27 Dec) records 59 new confirmed cases and 26 confirmed deaths in Ituri, North Kivu and Haut-Uélé, cumulative 14 141 / 7 139, 69 of 178 health zones affected across eight provinces, transmission active |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series, its provenance, and two new holes inside the cohort week

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-12-27** (219 dated rows). The script asserts the derived anchor.
* **`anchor_date` is derived, not assumed**: the latest date on or before the cutoff carrying
  either cumulative metric in the **series file** is **2026-12-25** (Friday), **14 001 / 7 066**.
  The 2026-12-26 row carries only the isolation census (229) and the 2026-12-27 row only
  recoveries (3 963) and the isolation census (900).
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-12-29 (a Tuesday) is **2026-12-27**, asserted to be a Sunday. The cohort is the seven days
  **Mon 21 Dec – Sun 27 Dec 2026 (epi week 52)**. The four horizon week endings are asserted to be
  **2027-01-03 / 2027-01-10 / 2027-01-17 / 2027-01-24**, which match the contract exactly.
* **The anchor is two days before `current_week_ending`.** The series file stops at 25 December
  while the **narrative covers all seven cohort days**: `spread_summary` 0 carries SitReps N°221
  to **N°227** (reporting days 21 → 27 December, the last published 28 December). This is the
  **reverse** of last week, when the Sunday was missing entirely and a completion rule was needed;
  **no completion rule is used this run**.
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — an **eighth** consecutive week.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative value** — a **twelfth** consecutive
    week.
  * **`2026-12-19`, last run's new hole, HAS been back-filled** — at **13 637 / 6 843**, exactly
    the cumulative pair SitRep N°219 carried in the narrative when the 2026-12-22 run read it
    (that run's §2.1 records the same figures). This is a **second instance of the only revision
    this series ever shows** — a blank cell being filled — and it says the hole closes within about
    a week, and closes at the narrative's own value. It is the direct warrant for using the
    narrative for 26–27 December in §2.2 and §6 without a completion rule.
  * **`2026-12-26` and `2026-12-27` are new, and both lie inside the cohort week.**
* **The series never revises.** The script asserts that **every** value the previous run quoted is
  unchanged, including its own anchor: 2026-10-30 = 10 414 / 5 058 … 2026-12-12 = 13 210 / 6 598
  and **2026-12-18 = 13 566 / 6 800**. In the file's whole published history the only change ever
  observed was a blank cell being filled. This is structural and load-bearing: *backfill can only
  ever appear as an addition to a **later** reporting week, never as a correction to the week it
  belongs to*, so occurrence-date backfill is invisible in this series by construction and the
  published fractions themselves remain unscorable. **What is new this week is that the addition
  has now been seen directly (§2.2).**
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).

### 2.2 The cohort week's day table, and the first directly observed batch of the run series

From `spread_summary.json` entry 0 (SitReps N°220–227), cross-checked against the series on every
day the series publishes:

| reporting day | new cases | new deaths | community | intra-CTE | cum cases | cum deaths |
|---|---|---|---|---|---|---|
| Sun 20 Dec (EW51) | 72 | 36 | 26 | 10 | 13 709 | 6 879 |
| **Mon 21 Dec** | 50 | 38 | 24 | 14 | 13 759 | 6 917 |
| **Tue 22 Dec** | 69 | 38 | 26 | 12 | 13 828 | 6 955 |
| **Wed 23 Dec** | 47 | 19 | 12 | 7 | 13 875 | 6 974 |
| **Thu 24 Dec** | 71 | 43 | 28 | 15 | 13 946 | **7 021** |
| **Fri 25 Dec** | 55 | 45 | 25 | 20 | 14 001 | 7 066 |
| **Sat 26 Dec** | 47 | 34 | 14 | 20 | **14 082** | **7 114** |
| **Sun 27 Dec** | 59 | 26 | 17 | 9 | 14 141 | **7 139** |

**Reconciliation axis 1** (community + intra-CTE = the day's confirmed deaths) closes **7 of 7**.
**Axis 3** (the cumulative advances by exactly the day's notified new count) **breaks on three of
seven days** — the first break of the run series:

```
24 Dec   6 974 + 43 = 7 017   published 7 021    deaths  +4
26 Dec  14 001 + 47 = 14 048  published 14 082   cases  +34
        7 066 + 34 = 7 100    published 7 114    deaths +14
27 Dec   7 114 + 26 = 7 140   published 7 139    deaths  -1
```

```
EW52 cumulative increment   cases 14 141 - 13 709 = 432     deaths 7 139 - 6 879 = 260
EW52 notified new counts    cases                   398     deaths               243
RETROSPECTIVE ADDITION      cases  +34 = 7.87 % of the increment   deaths +17 = 6.54 %
```

On 26 December INSP states 47 new cases in the past 24 hours *and* confirms it with the province
split (Ituri 10 + North Kivu 37 = 47), so the 34 is not a mis-read of a day's total; it is material
that entered the national cumulative without being any day's notification. **This is a FLOOR on the
batch channel, not a point estimate**: any late report that INSP folds into a day's "new in 24 h"
count is invisible to this test.

**Why it probably matters more than its size.** `context_summary` 445 records INSP announcing the
Ituri/Tshopo data harmonisation as "in progress, validation meeting pending", with **493 Ituri
confirmed deaths carried as 'to be allocated'**, on **every day from 6 to 19 December**. A regex
sweep of all four summary files finds **no such statement anywhere after 19 December**; seven days
later the addition above lands. The reading carried here is that a **first tranche** of that
harmonisation has landed. It is far too small to be the 493, so the batch channel is **damped, not
released** (§4.1).

### 2.3 The WHO onset-to-report anchor — unchanged, and now **40 days stale**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**) is
still the only direct measurement of a delay in this outbreak:

> "… weeks 44 to 46 are still incomplete because of the delay between symptom onset and reporting,
> **whose median is five days and whose 90th percentile is 14 days**."

A lognormal with median 5.0 d and p90 14.0 d has `σ = ln(14/5)/1.2816 = 0.8034` and mean
`5 · exp(σ²/2) = 6.90 d`. A regex sweep for `situation report (2[5-9]|3[0-9])` still returns only
reports 25 and 27: there is **no situation report 28** anywhere in the repository, so the anchor was
computed on data ending **40 days before the anchor day**. The three reasons it cannot be adopted
raw are unchanged (right truncation; measured on the onset-dated subset only; DHIS2 "reporting" ≠
appearing in the INSP national cumulative), and the band stays `m_od ∈ 5.0 × U(0.88, 1.32)` before
this week's adjustment.

### 2.4 `w_od` — the in-week measurement closes on **five** days, not three

The composition weight `w_od` (share of the eventually-reported cohort travelling the fast,
onset-dated channel) is read off Ituri's specimen-origin identity: *a confirmed case is either a
new-sample positive or a post-mortem positive*. `npi_summary` 5 publishes all three sample classes
on five EW52 days, and `spread_summary` 0 gives the province's confirmations:

| day | Ituri new-sample positives | Ituri post-mortem positives | sum | Ituri confirmed cases |
|---|---|---|---|---|
| 21 Dec | 9 (of 105) | 6 (of 69) | **15** | **15** ✓ |
| 24 Dec | 11 (of 91) | 9 (of 50) | **20** | **20** ✓ |
| 25 Dec | 7 (of 59) | 7 (of 69) | **14** | **14** ✓ |
| 26 Dec | 8 (of 84) | 2 (of 77) | **10** | **10** ✓ |
| 27 Dec | 7 (of 78) | 5 (of 59) | **12** | **12** ✓ |

Re-sampling positives (10, 11, 11, 12, 8) are not new confirmations on any of the five days.

```
post-mortem share = community deaths / notified confirmed cases = 146 / 398 = 36.68 %
W_OD_INWEEK = 1 - 0.3668 = 0.633        (EW51 route 0.641, measured the same way)
W_OD_SHIFT  = round(0.50 x (0.633 - 0.76), 2) = -0.06  ->  w_od ~ U(0.64, 0.76), mid 0.700
```

The blend weight 0.50 against the 0.76 base is unchanged for the fifth run, and the shift is
unchanged at −0.06 for the fifth run.

**North Kivu again does not reconcile**, and in both directions: 21 Dec 20 + 19 = 39 against 35
confirmed; 23 Dec 25 + 12 = 37 against 28; **26 Dec 16 + 11 = 27 against 37**. The province is
confirming cases from samples taken on other days. That is itself a lag signal; it is priced in
`ADJ_CASES_PROVREPORT`, not in `w_od`.

### 2.5 Qualitative summaries used

`data/context-summaries/context_summary.json` (**489** entries, 17 new this week),
`data/spread-summaries/spread_summary.json` (98), `data/npi-summaries/npi_summary.json` (**271**,
4 new). Entries used by index: ctx 1, 18, 28, 29, 62, 70, 150, 177, 191, 194, 209, 215, 242, 341,
371, 388, 395, 404, 428, 431, 439, 445, 450, 464, **472–488** (the new ones); spread 0, 1;
npi 0, 5, 11, 12, 13, 17, 24, 69, 70, 74, 119, 132, **265, 269, 270**.

`pharma_summary.json` was read only far enough to establish that its recent content is
treatment-protocol and vaccination-logistics material, and was then **excluded from this analysis
entirely** under the safety boundary. Where a bed-occupancy or facility-availability share was
needed (§3.9) it was taken from `npi_summary` 11 and `context_summary` 486, which carry the
population-level occupancy figure without the protocol material.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments and the growth window

| week ending | Δ cases | Δ deaths |
|---|---|---|
| 2026-11-29 | 480 | 250 |
| 2026-12-06 | 474 | 302 |
| 2026-12-13 | 438 | 251 |
| **2026-12-20 (EW51, fully observed)** | **431** | **244** |
| **2026-12-27 (EW52, narrative cumulative)** | **432** | **260** |

**The like-for-like window this week is NOTIFIED vs NOTIFIED, Mon–Sun.** EW51 carries **no**
retrospective addition (axis 3 closed on all its days), so its cumulative increment *is* its
notified total; EW52's cumulative increment mixes in 34 cases and 17 deaths that belong to **other**
occurrence weeks. Comparing notified with notified is therefore the only honest window:

```
cases   398/431 = 0.9234  (-7.66 %)     deaths  243/244 = 0.9959  (-0.41 %)
cumulative-basis alternative            432/431 = +0.23 %  /  260/244 = +6.56 %   (in the grid)
```

`ADJ_CASES_DYNBIAS = 0.104 × (−7.66) = −0.796 %` and `ADJ_*_DYNBIAS (deaths) = 0.104 × (−0.41) =
−0.043 %` (Charniga et al. 2024: a *decreasing* epidemic leads to *overestimation* of delay
intervals, so a fall shortens the modelled delay; coefficient and ±1.20 % cap unchanged). The
cumulative-basis reading moves `u0` by **+0.001** (§8), so the choice is not load-bearing.

### 3.2 The death channels, and last week's throttle rule

| | EW51 Mon–Sun | EW52 Mon–Sun | change |
|---|---|---|---|
| community deaths | 155 | **146** | **−5.81 %** |
| intra-CTE deaths | 89 | **97** | **+8.99 %** |
| confirmed deaths (notified) | 244 | **243** | −0.41 % |
| confirmed cases (notified) | 431 | **398** | −7.66 % |

The channels reverse again — the third consecutive week in which one channel moves against the
other. The throttle indicator is therefore positive, but small:

```
raw suppression = 1 - (community ratio / death ratio) = 1 - 0.9419/0.9959 = +5.42 %
ADJ_COM_THROTTLE = 0.040 x 5.42 x THROTTLE_ATTRIB_DAMP 0.55 = +0.119 %
```

`THROTTLE_ATTRIB_DAMP = 0.55` is kept unchanged: it was vindicated quantitatively on the
EW50 → EW51 test last run (+1.5 % error against −9.0 %) and nothing this week bears on it.

**Dynamical bias on the death channels** is taken at the **metric level** for both channels, under
the symmetric rule introduced last run: a channel's own ratio may be used only when that channel's
throughput indicators are stable within the week, and neither is — the community channel is
working a falling but still large North Kivu burial queue (§3.8) while the intra-CTE channel sits
behind a transfer ratio that fell 6.9 pp (§3.5).

### 3.3 Laboratory throughput — the capacity proxy **reverses**

Both weeks are built on the same basis — the provincial received/analysed lines of `npi_summary` 5
and `context_summary` 29, summed over the provinces publishing a figure, on **seven days each**:

| | received | analysed | pending |
|---|---|---|---|
| EW51 (14–20 Dec) | 4 189 | 4 021 | 168 |
| **EW52 (21–27 Dec)** | **3 700** | **3 557** | **143** |

```
tests per confirmed case, RECEIVED : 9.719 -> 9.296   (-4.35 %)
ADJ_CASES_LAB = -0.392 x -4.350 x LAB_WEIGHT 0.70 x FLIPFLOP 1.00 = +1.194 %
pending share  4.01 % -> 3.86 %      ADJ_CASES_PENDING = 0.1034 x 3.86 = +0.400 %
```

Three notes. (a) The `LAB_TPC_CAP = 8.0 %` that **bound** last week no longer binds — the move is
−4.35 %. (b) `LAB_FLIPFLOP_DAMP` stays at **1.00**: the existing rule needs **two** consecutive
direction reversals and this is the first after three expansions; inventing a one-reversal damp to
soften an inconvenient charge is exactly the failure mode these runs avoid. (c) The pending pool
looks calm in the aggregate but is concentrated: **North Kivu alone carried 26 pending on 23 Dec,
38 on 24 Dec and 30 on 27 Dec**, and `context_summary` 29 names "a backlog reappeared in North Kivu"
on 23 and 24 December. The proxy's known weakness — that roughly a quarter to a third of the
published volume is repeat / virological-follow-up sampling in both weeks — is named here rather
than priced.

### 3.4 The front-end cascade — volume flat, **conversion worse on every step**

`npi_summary` 0 publishes the national cascade every day:

| day | alerts | verified | validated | investigated | transferred | death alerts |
|---|---|---|---|---|---|---|
| 21 Dec | 5 649 | 5 649 (100 %) | 493 | **358 (72.6 %)** | 221 | 145 |
| 22 Dec | 5 665 | 5 665 (100 %) | 462 | 393 (85.1 %) | 259 | 144 |
| 23 Dec | 5 949 | 5 949 (100 %) | 517 | **394 (76.2 %)** | 232 | 182 |
| 24 Dec | 5 362 | 5 362 (100 %) | 585 | **403 (68.9 %)** | 238 | 193 |
| 25 Dec | **4 150** | 4 150 (100 %) | **291** | 231 (79.4 %) | **124** | 134 |
| 26 Dec | 5 006 | 5 006 (100 %) | 466 | 382 (82.0 %) | 232 | 168 |
| 27 Dec | **3 953** | 3 953 (100 %) | 361 | 282 (78.1 %) | 180 | 115 |

* **Alert volume is flat.** EW51 mean 5 095.3 → EW52 **5 104.9**, **+0.19 %**.
  `ADJ_CASES_ALERTVOL = −0.01121 × 0.19 = −0.002 %`. Verification was **100 % on all seven days of
  both weeks**.
* **The investigation gap widened again.** `2 443 / 3 175 = 76.94 %` of validated alerts
  investigated, against **82.52 %** in EW51 (seven days) and 100 % in EW49. On the absolute
  shortfall restatement adopted last run:
  `ADJ_CASES_INVESTGAP = 0.045 × 23.06 pp = +1.037 %`.
* **Transfer collapsed — the week's second-largest charge.** `transferred/validated`
  **53.68 % → 46.80 %** (**−6.88 pp**). `TRANSFER_DAMP` stays released at 1.00 because every one of
  the seven cascade days is internally consistent (alerts = living + deaths, validated + invalidated
  = alerts): `ADJ_CASES_TRANSFER = −0.16 × (−6.88) = +1.100 %`. INSP names the mechanism itself:
  "the non-transfer of validated alerts" (26 Dec), "refusals of transfer and of isolation … 87 % of
  them not isolated in Tshopo" (24 Dec, ctx 480), "87 % of non-transfers in Tshopo and refusals of
  transfer in Haut-Uélé" (21 Dec).
* **Contact follow-up improved — on a shrinking perimeter.** Rates 78.6 / 80.9 / 78.9 / 80.2 /
  **84.5** / 80.0 / **71.2 %** → mean **79.19 %** against EW51's 75.83 % (**+3.36 pp**). But the
  **25 December figure excludes North Kivu entirely** (its data were unavailable) and the 26
  December figure excludes Haut-Uélé; the register base ran
  **30 712 → 26 443 → 31 038 → 26 150 → 7 698 → 24 106 → 23 018**, a **largest daily swing of
  213 %**. The `CFU_BASE_SWING_TRIGGER = 15 %` rule added last run fires again →
  `CFU_BASE_ARTEFACT_DAMP = 0.50`, so `ADJ_CASES_CFU = −0.40 × 3.36 × 0.70 × 0.50 = −0.470 %`.
  Dropping 25 December gives a mean of 78.30 % and `dCFU = +2.47 pp`; that reading moves `u0` by
  **0.000** (§8).
* **Rings and households.** Both weeks recomputed on the **aggregate** basis inside the script.
  Ituri ring opening **73.8 → 63.3 %** (−10.5 pp) → `ADJ_CASES_RING = −0.10 × (−10.5) × 0.70 =
  +0.732 %`. North Kivu rings **48.5 → 58.8 %** (+10.3 pp) and households **23.6 → 35.6 %**
  (+12.0 pp) → `ADJ_CASES_NKRING = −0.10 × 11.15 × 0.33 = −0.368 %`. (North Kivu's EW51 is six
  days because 20 December publishes no ring line; Ituri's is seven for both weeks. North Kivu's
  27 December line is **26 of 75 rings** on a reporting base of 11 of 14 health zones, "in a context
  of a limited strike of the decontamination team at Oicha".)
* **`ADJ_CASES_CONTACTBASE` re-escalated 0.350 → +0.450** on the 213 % register swing, Ituri
  shedding **Bunia, Mandima, Mambasa and Nia-Nia** from its own denominator on 27 December and six
  zones on 22 December, and North Kivu's complete absence on 25 December.

### 3.5 Post-mortem ascertainment — the ratio stabilises just above 1

`npi_summary` 5 publishes new-sample and death positivity on the same definition on **twelve**
province-days of EW52 (last run had five): 1.72, 1.01, 1.75, 1.28, 1.67, 1.49, 2.31, 0.85, 1.00,
0.27, 1.71, 0.94 — **mean 1.334** (EW51 1.19 on five days, EW50 1.39, EW49 2.70). With
`PMASCERT_PER_RATIO = 0.450/(2.70−1) = 0.2647 %` per unit of ratio excess the target is
`0.2647 × 0.334 = +0.088 %`, which is **above** the +0.085 % published last week, so the unwind rule
takes the target directly: **+0.088 %**. The day set is widened this run and that is stated rather
than hidden; the channel is worth 0.088 % and nothing turns on it.

### 3.6 Provincial reporting completeness — **fourteen** named holes, three of them whole-province

`ADJ_CASES_PROVREPORT` is **raised 0.500 → +0.650 %** on the following, all inside or immediately
adjacent to the cohort week:

1. **North Kivu transmitted no contact-follow-up data at all on 25 December** (ctx 18) — the
   province carrying most of the transmission, absent from the national rate.
2. **North Kivu transmitted no clinical data at all on 26 December** (npi 11); the national
   isolation census for that day is **229 excluding North Kivu**, and the series column records
   exactly that.
3. **Haut-Uélé transmitted no contact-follow-up data on 26 December** (ctx 18).
4. **Bas-Uélé absent from the alert cascade on 26 December** — six provinces reported, not seven.
5. **North Kivu's 24 December burial line is 23 December's, carried forward** ("North Kivu, whose
   figures are those of 23 December", ctx 70).
6. Ituri's contact-follow-up perimeter lost **Bunia, Mandima, Mambasa and Nia-Nia** on 27 December
   and six zones on 22 December (ctx 18).
7. Haut-Uélé laboratory reporting **3 of 13 laboratories (23.1 %) on every day 21–27 December**
   (npi 5).
8. Haut-Uélé point-of-entry completeness **5 of 17 (29–38 %)** on 21, 25 and 27 December (npi 13).
9. Ituri community-engagement reporting **8–11 of 28 health zones (28.6–39 %)** (npi 24, ctx 475).
10. North Kivu point-of-entry completeness **16 of 23 (69.6 %)** on 23–25 December; Ituri falls to
    **47 of 62 (75.8 %)** on 27 December (npi 13, ctx 28).
11. North Kivu CTE completeness **86 %** with Beni and Oicha missing (23 Dec) and Mabalako and
    Mutwanga missing (24 Dec) (npi 11).
12. North Kivu's burial reporting base **11 of 14 health zones (78.6 %)** on 27 December (npi 17).
13. The coordination pillar names "a strong heterogeneity of the completeness, of the promptness and
    of the reconciliation of the data, with **tables frozen at 10 or at 19 December**" (ctx 194,
    464, 20–21 Dec).
14. **Kisanga island**: Ebola confirmed at Kisangani after **more than 30 community deaths**,
    announced on 26 December by the provincial Minister of Health **without any case number**, and
    "not reflected in the province's published figures, which still record no new confirmed case
    that day" (ctx 487).

### 3.7 Deaths: the community channel — the queue falls, the burials fail

`context_summary` 70 and `npi_summary` 70 publish the burial pillar's daily arithmetic.

* **North Kivu's deferred queue fell from the run-series high.** 116 (21 Dec, from its own
  arithmetic 109 alerts + 96 carried − 89 burials), 98, 46, 77, 76, 65 — mean **79.7** against
  EW51's 99.3. `ADJ_COM_NKBACKLOG = 0.00977 × 79.7 = +0.778 %` (EW51 +0.970 %), the formula moving
  on its own. 24 December is **dropped**, because INSP republishes 23 December's figures for that
  day; including it gives 74.9 and +0.731 %. INSP's own 27 December line is internally inconsistent
  (65 declared deferrals, 74 calculated, 57 of them at Beni).
* **Ituri's burial completion reversed sharply.** EW51 **78.86 %** → EW52 **73.04 %** (−5.82 pp,
  seven days each, aggregate basis) → `ADJ_COM_BURIAL = −0.28 × (−5.82) × 0.50 = +0.815 %` — a
  **charge**, where last week the same channel was the week's largest **credit**. Ituri's swab
  failure rates ran **7.5–19 %**, above the 4–13 % long-run band on two days, so
  `ADJ_COM_SWABCOLLAPSE` is **raised 0.114 → +0.150 %**.
* **North Kivu's swabbing improved**: 88, 95, 88, 73, 65 (mean 81.8) against EW51's 78, 75, 78, 65
  (mean 74.0). Deficit 0 → `ADJ_COM_NKSWAB = +0.000 %`.
* **The front end rose in volume but softened at the edge.** National death alerts ran
  145, 144, 182, 193, 134, 168, 115 (mean 154.4) against EW51's 137.6 — **+12.3 %** week on week,
  so the week-on-week term is zero-clipped — but the last two days (141.5) sit **11.3 %** below the
  first five (159.6). `ADJ_COM_DEATHALERTS = 0.01451 × 11.3 = +0.165 %`.
* **Tshopo failed outright, and is the week's largest single raise: +0.250 → +0.600 %.**
  23 Dec: **no burial and no swab of the province's 16 alerts**, one failure, 15 deferrals.
  24 Dec: **one** burial of 16 alerts, two swabs, **18 failures**, 69 deferred after 72 carried
  over. 26 Dec: 80 carried over + 10 received, **no burial and no swab at all**, 17 failures,
  **73 deferred**. 24 Dec: **87 % of validated alerts not isolated** (ctx 480). And the **Kisanga
  island cluster** (§3.6 item 14): more than 30 community deaths, confirmed, absent from the
  province's published figures. More than 30 deaths is of the order of **12 % of a national week**,
  so the usual "capped small because the province carries under 1 % of deaths" argument does not
  hold this week.
* **Bas-Uélé raised 0.150 → +0.250 %**: **no safe burial and no swab at all** on 20, 21, 23, 25 and
  27 December, against the background of the health-zone infection-prevention supervisors' strike
  (ctx 70).
* **New channel `ADJ_COM_BENIMORGUE = +0.150 %`**: the **morgue of the Beni general referral
  hospital is saturated**, with **36 bodies carried in report** on 23 December and the incident
  management system giving cross-cutting support to its decongestion (ctx 476); 57–60 of North
  Kivu's deferrals are at Beni on 26–27 December.
* **Haut-Uélé unwinds 0.080 → +0.065 %** (4/5, 4/5, 5/5, 1/1 alerts cleared, occasional failures at
  Durba and Watsa).
* **Security raised 0.400 → +0.450 %** on both sides: elements of the FARDC **assaulted the
  providers of the FONER point of control** in Mambasa on 25 December and stole and damaged its
  equipment (ctx 483); the **Butsili health centre was vandalised and nurses at Masereka threatened
  with weapons** on 26 December (ctx 485); the **safe-burial team refused to deploy for insecurity
  at Banase/Zunguluka** on 24 December, where a body intercepted at a crossing went unswabbed
  (ctx 482); 96 of Rungu's contacts remained displaced by armed exactions all week.

### 3.8 Deaths: the intra-CTE channel

* **`ADJ_CTE_RECONCILE` lowered 0.450 → +0.300 %** — the first move on this channel in four weeks.
  The daily harmonisation announcement **stops after 19 December** and a **+17-death retrospective
  addition lands on 24 and 26 December** (§2.2). Lowered, not released: the 493 unallocated Ituri
  deaths were never withdrawn and nothing says the validation meeting happened.
* **`ADJ_CTE_STRIKE` lowered 0.450 → +0.350 %**: the North Kivu providers' strike that ran through
  EW51 was lifted on 17 December, but strikes persist and have spread — seven points of control in
  Beni, Oicha and Mabalako still on strike on 21 December over three months of unpaid bonuses
  (npi 13); the **Bas-Uélé IPC supervisors' strike** (23, 25, 27 Dec); "the strike of the health
  professionals affecting the management of the health areas" (24 Dec, npi 0); "a limited strike of
  the decontamination team at Oicha" (27 Dec, npi 17).
* **`ADJ_CTE_STOCKOUT` raised 0.100 → +0.150 %**: a Tyvek/Tychem **pre-rupture in Tshopo flagged as
  a 24–72-hour priority alert**, **no IPC kit distributed in North Kivu at all** on 25 December
  (npi 12), and North Kivu flagging urgent needs in GeneXpert cartridges, fuel, cryotubes and a
  freezer (npi 5, 25 Dec).
* **`ADJ_CTE_NORDUBANGI` raised 0.050 → +0.080 %** (MSF support in Yakoma and Wapinda ends
  31 December; **PALM announced its withdrawal** on 22 December, ctx 478; the UNICEF SBC mission
  closed on 20 December, ctx 474) and a **new `ADJ_CTE_MSFTSHOPO = +0.080 %`** for the announced
  **reduction of MSF personnel at the Tshopo treatment centre** (ctx 479).
* **`ADJ_CTE_UNAUTHEXIT` held at +0.200 %** (escapes named as a case-management challenge on 21 and
  22 December; a Tshopo discharge on 26 December of a patient who "had absconded").
* **`ADJ_CTE_OCCUPANCY = 0.020 × (+2.78 pp) = +0.056 %`**, from North Kivu's **454 of 562 beds
  (80.8 %)** on 27 December, with **suspect beds at 249 of 273 (91 %)** (ctx 486), against EW51's
  four published days (mean 78.0 %). Thin: 27 December is the only EW52 day publishing a ratio.

### 3.9 The isolation census — a confound found, and a new named rule

The series' `national_suspected_cases_in_isolation` column fell from an EW51 six-weekday mean of
**1 083.2** to an EW52 mean of **891.3** (**−17.7 %**; 26 December is excluded because it omits
North Kivu). Under the existing rule a falling unclassified-suspect stock is a **credit** of
`0.09 × (−10.0 capped) × 0.60 = −0.540 %` on the case side and −0.720 % on the intra-CTE side.

That reading is wrong this week, and the cascade says why: the stock fell **while the transfer
ratio fell 6.88 pp**. Validated suspects are not being classified faster; they are **not being
isolated at all** — INSP says so directly (87 % of Tshopo's validated alerts not isolated; "the
non-transfer of validated alerts" named as a national challenge). Hence a **new named rule**:

```
ISO_TRANSFER_CONFOUND_TRIGGER = -3.0 pp on transferred/validated in the same week
if the trigger fires and the census move is NEGATIVE, the credit is ZERO-CLIPPED
```

`ADJ_CASES_ISOQUEUE = +0.000 %`, `ADJ_CTE_CENSUS = +0.000 %`. The rule is **not retro-fitted**:
EW51's `dTR` was **+0.74 pp**, so it would not have fired then. Turning it off moves `u0` by
**−0.001** (§8).

### 3.10 The batch channel: two bounds, and for the first time they bracket

```
running-median CEILING (Nowcast-It rule)
  cases  daily [50,69,47,71,55,81,59]  lead-in [73,71,72]  excess 47/432 = 0.109
  deaths daily [38,38,19,47,45,48,25]  lead-in [33,43,36]  excess 21/260 = 0.081
observed-addition FLOOR (section 2.2)
  cases  34/432 = 0.079        deaths 17/260 = 0.065
```

The case ceiling falls 0.162 → **0.109** and the death ceiling falls for a third consecutive week
(0.168 → 0.130 → **0.081**). The floors are new. For the first time the two bound the channel from
both sides on both metrics, and they bracket a narrow range.

### 3.11 What the permitted evidence does **not** let me assess

* **No reporting triangle and no onset-date curve by delay.** The delay PMF is **specified**, not
  estimated. Everything downstream inherits that.
* **No new WHO measurement.** The onset-to-report anchor is **40 days stale** and there is no
  situation report 28 anywhere in the repository.
* **No death-to-report delay** is published for either death channel.
* **THE CENTRAL AMBIGUITY OF THIS RUN.** The 34-case / 17-death retrospective addition is a direct
  observation of backfill, but **its occurrence dates are not published**. It measures the *rate* at
  which late material arrives, not which cohort it came from, and it bounds the batch channel only
  **from below**.
* **Whether the Ituri/Tshopo harmonisation has landed is not determinable.** The announcement stops
  after 19 December and a small addition lands on 26 December; the 493 unallocated deaths are never
  mentioned again either way.
* **The Kisanga cluster cannot be sized.** More than 30 community deaths, confirmed, with no case
  number released and nothing in the province's published figures. How many will enter the national
  series, and when, is unknown; how many never will belongs to the separate underreporting task.
* **The holiday calibration rests on one week and one control week**, and the control week is itself
  atypical — EW51's Friday and Saturday were its two largest days (the strike-release catch-up) and
  its Sunday unusually small. Two reasonable constructions give **0.15** and **0.10** (§4.3); the
  band is deliberately no tighter than their difference.
* **North Kivu's confirmation lag is bounded, not measured** (§2.4), and this week it fails the
  specimen-origin identity in **both** directions.
* **INSP contradicts itself inside the cohort week on at least four counts**: the 26 December
  cumulative against its own notified count; North Kivu's 24 December burial line repeating
  23 December's; 65 declared deferrals against 74 calculated on 27 December; and the −1 death on
  27 December.
* **Strike, security, supply, partner-withdrawal and holiday effects cannot be separated**, and a
  **second epidemic (anthrax at Mutwanga, ctx 472) now shares the same provincial teams**.
* **Never-reported is out of scope here.** EW52 supplies fresh examples (the body intercepted at an
  Ituri crossing on 24 December and not swabbed; Tshopo's 73 deferred alerts with no swab on
  26 December; **bodies arriving unalerted in Nord-Ubangi from Bas-Uélé and Tshopo**, ctx 477).
* **No public coherence check was fetched on the counts**: the run parameters forbid taking any
  current-outbreak figure from the web. A bounded web search (§10) again found **no public nowcast,
  delay distribution or right-truncation correction for this outbreak**.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§10 refs 1–4). DRC publishes report-date cumulative
counts and **no public reporting triangle**, so the delay distribution is specified *parametrically*
from (a) the WHO onset-to-report measurement of §2.3, (b) the in-repo pipeline evidence of §2–§3 and
(c) published EVD and nowcasting benchmarks (§10), then propagated by Monte Carlo over parameter
uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 21 Dec … 6 = Sun 27 Dec,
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
EW52's own reports iff `T ≤ 6`; present by the end of horizon week `+k` iff `T ≤ 6 + 7k`. Hence,
**inside every draw**

```
u0  = 1 - P(T <= 6)
l_k =     P(T <= 6+7k) - P(T <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(T <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each probability
is evaluated analytically (`P(T ≤ x) = (1/7) Σ_{j=0..6} F_D(x−j)`), so the only Monte Carlo noise is
over parameters: **120 000 replicates, seed 20261229**. The normal CDF uses the Abramowitz & Stegun
7.1.26 rational approximation (absolute error < 1.5 × 10⁻⁷, far below the third decimal place
written out). The script asserts both identities, the pointwise monotonicity and `0 ≤ · ≤ 1` on
**every draw**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.621, 6.931)** mid **5.78** | U(0.70, 1.00) | U(0.0549, 0.1599) | U(56, 158) | `w_od` **U(0.64, 0.76)** |
| **DRC cases — post-mortem** | **U(12.602, 17.853)** mid **15.23** | U(0.60, 0.95) | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | **U(9.363, 14.570)** mid **11.97** | U(0.96, 1.50) | U(0.0701, 0.2157) | (same) | `w_com` **U(0.554, 0.664)** |
| **DRC deaths — intra-CTE** | **U(6.862, 9.723)** mid **8.29** | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout. The **base** bands, before this week's adjustments, are unchanged from the
2026-12-01 run onwards: `m_od ∈ 5.0 × U(0.88, 1.32)`, `m_pm ∈ U(12.0, 17.0)`,
`m_com ∈ U(9.046, 14.077)`, `m_cte ∈ U(6.782, 9.610)`. The net adjustments of §4.2 are applied **to
the base**, not compounded on last week's bands — each week's `ADJ_*` set is a complete re-statement
of the deviation from baseline.

* **`b_h` re-anchored to U(56, 158)** on the observed overdue interval 22 Jul → 27 Dec = 158 days.
* **`q_cases` HELD at U(0.0549, 0.1599), mid 0.1074.** The first direct measurement of the run
  series (**0.079**) falls inside the band and close to its mid, and the ceiling (0.109) also falls
  inside it. That is a **validation**, not a reason to move. Both the floor and the ceiling are run
  as point values in the grid (§8), where they move `u0` by ≤ 0.004.
* **`q_deaths` LOWERED 0.020 → U(0.0701, 0.2157), mid 0.1429.** Three indicators now point the same
  way: the running-median ceiling has fallen for a third consecutive week (0.168 → 0.130 →
  **0.081**); the direct floor is **0.065**; and the daily harmonisation announcement that set the
  band high has **stopped**, while a first tranche landed (§2.2). It is lowered only 0.020 — not
  released — because the 493 unallocated Ituri deaths were never withdrawn and the **Kisanga cluster
  is a new unlanded batch**. Holding the band entirely is in the grid (`u0` +0.002, `s4` +0.012).
* **`w_com` stays a three-week mean** (the rule introduced last run, because the cohort's eventual
  composition is structural while any one week's reported share is exactly the quantity differential
  delay contaminates):
  `EW50 corrected 0.592 ; EW51 155/244 = 0.635 ; EW52 146/243 = 0.601  ->  mid 0.609`,
  half-width 0.055 carried from the base → `U(0.554, 0.664)` (last run mid 0.615).
* `s_com` stays at U(0.96, 1.50): the community channel is still sharply bimodal across provinces
  (North Kivu swabbing 65–95 bodies a day while Tshopo takes **none at all** against 90 alerts).

### 4.2 Every judgement call, and what it rests on

Each row is a **named constant or formula** in `reasoning/code/2026-12-29_nowcast_delay_model.py`,
and the script prints every contribution separately.

**DRC cases, net +5.017 %** (seventeen channels, fourteen lengthening, three shortening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_LAB` | **+1.194 %** | tests per confirmed case 9.72 → 9.30 (−4.35 %), weight 0.70 (§3.3) |
| `ADJ_CASES_TRANSFER` | **+1.100 %** | transferred/validated −6.88 pp, damp released (§3.4) |
| `ADJ_CASES_INVESTGAP` | **+1.037 %** | `0.045 × 23.06 pp` shortfall from complete investigation (§3.4) |
| `ADJ_CASES_RING` | **+0.732 %** | Ituri ring opening 73.8 → 63.3 %, damped 0.70 (§3.4) |
| `ADJ_CASES_PROVREPORT` | **+0.650 %** | fourteen named holes, three whole-province (§3.6) |
| `ADJ_CASES_CONTACTBASE` | **+0.450 %** | register swing 213 %, Ituri shedding four zones (§3.4) |
| `ADJ_CASES_SECURITY` | **+0.450 %** | FARDC assault on responders, Butsili, Banase/Zunguluka (§3.7) |
| `ADJ_CASES_STRIKES` | **+0.400 %** | strikes persist and spread to Bas-Uélé and Oicha (§3.8) |
| `ADJ_CASES_PENDING` | **+0.400 %** | `0.1034 × 3.86 %` pending share (§3.3) |
| `ADJ_CASES_NETWORK` | **+0.150 %** | water cut at 21 Ituri points of control; partner withdrawals; anthrax at Mutwanga |
| `ADJ_CASES_PMASCERT` | **+0.088 %** | post-mortem/new-sample ratio 1.334 on twelve days (§3.5) |
| `ADJ_CASES_LABSECURITY` | **+0.001 %** | fourth unwind step, no recurrence |
| `ADJ_CASES_ISOQUEUE` | **+0.000 %** | zero-clipped by `ISO_TRANSFER_CONFOUND` (§3.9) |
| `ADJ_CASES_ALERTVOL` | **−0.002 %** | alerts +0.19 % week on week (§3.4) |
| `ADJ_CASES_NKRING` | **−0.368 %** | NK rings +10.3 pp, households +12.0 pp, damped 0.33 |
| `ADJ_CASES_CFU` | **−0.470 %** | contact follow-up +3.36 pp, damped 0.70 × 0.50 (§3.4) |
| `ADJ_CASES_DYNBIAS` | **−0.796 %** | notified cases −7.66 % w/w Mon–Sun (§3.1) |

**DRC deaths, community, net +3.501 %**: `ADJ_COM_BURIAL` **+0.815 %**, `ADJ_COM_NKBACKLOG`
**+0.778 %**, `ADJ_COM_TSHOPO` **+0.600 %**, `ADJ_COM_SECURITY` **+0.450 %**, `ADJ_COM_BASUELE`
**+0.250 %**, `ADJ_COM_DEATHALERTS` **+0.165 %**, `ADJ_COM_SWABCOLLAPSE` **+0.150 %**,
`ADJ_COM_BENIMORGUE` **+0.150 %** (new), `ADJ_COM_THROTTLE` **+0.119 %**, `ADJ_COM_HAUTUELE`
**+0.065 %**, `ADJ_COM_ITURIPENDING` **+0.001 %**, `ADJ_COM_NKSWAB` **+0.000 %**; against
`ADJ_COM_DYNBIAS` **−0.043 %** (§3.2, §3.7).

**DRC deaths, intra-CTE, net +1.174 %**: `ADJ_CTE_STRIKE` **+0.350 %**, `ADJ_CTE_RECONCILE`
**+0.300 %**, `ADJ_CTE_UNAUTHEXIT` **+0.200 %**, `ADJ_CTE_STOCKOUT` **+0.150 %**,
`ADJ_CTE_NORDUBANGI` **+0.080 %**, `ADJ_CTE_MSFTSHOPO` **+0.080 %** (new), `ADJ_CTE_OCCUPANCY`
**+0.056 %**, `ADJ_CTE_CENSUS` **+0.000 %**; against `ADJ_CTE_DYNBIAS` **−0.043 %** (§3.8, §3.9).

**New or changed rules this run.** (a) **`ISO_TRANSFER_CONFOUND`** (§3.9) — zero-clips the
isolation-census credit when the transfer ratio falls with it; non-binding on EW51. (b) **The
holiday-deferral probability becomes a measurement** (§4.3), replacing a pure prior.
(c) **The growth window is stated as notified-vs-notified** and the cumulative basis demoted to the
grid, because EW52's increment now contains other weeks' backfill (§3.1). (d) **Two new death-side
channels**, `ADJ_COM_BENIMORGUE` and `ADJ_CTE_MSFTSHOPO`, each with a single named source. (e) The
`w_od` day set widens from three days to five and the post-mortem ratio set from five province-days
to twelve; both are stated. (f) `LAB_FLIPFLOP_DAMP` stays at 1.00 under the existing two-reversal
rule even though it would have softened an inconvenient charge.

### 4.3 The holiday-deferral channel — **measured for the first time, and it now reaches into `u0`**

Cohort day 0 is **Mon 21 December**, so 24 December is **day 3** and 4 January is **day 14**. The
horizon thresholds are `u0 ≤ 6 | +1 ≤ 13 | +2 ≤ 20 | +3 ≤ 27 | +4 ≤ 34`.

```
HOLIDAY_WINDOW      = days 3 .. 14 from Mon 21 Dec  =  24 December 2026 .. 4 January 2027
HOLIDAY_DEFER_PROB  ~ U(0.06, 0.24)        mid 0.15     (2026-12-22 run: U(0.08,0.30), PURE PRIOR)
HOLIDAY_EXTRA_DELAY ~ U(5, 14) days                     (unchanged)
```

**The window opens on day 3, so for the first time in the run series it touches `u0`.** It opened on
day 24 in the 2026-12-08 run, day 17 on 2026-12-15 and day 10 on 2026-12-22, each time leaving the
headline provably free of the holiday prior. That protection is gone this week — and in exchange the
prior stops being a prior.

**Calibration.** The cohort week contains three holiday days (Christmas, Boxing Day and the Sunday
after), and the cascade of §3.4 measures the pipeline's throughput on each of them. Two
constructions, both printed by the script:

| construction | alerts | validated | transferred | mean |
|---|---|---|---|---|
| **A** — Fri–Sun fall against the same week's Mon–Thu, EW52 | −22.7 % | −27.5 % | −24.8 % | |
| **A** — the same ratio in EW51 (day-of-week control) | −2.3 % | −13.8 % | −14.0 % | |
| **A** — excess attributable to the holiday | **−20.5 pp** | **−13.7 pp** | **−10.7 pp** | **−15.0 pp** |
| **B** — each holiday day against the same weekday of EW51, normalised by the Mon–Thu week-on-week change | −20.9 % | −9.5 % | −0.4 % | **−10.2 %** |

Construction A is published (`HOL_MID = 0.15`) because it needs only within-week ratios; construction
B (0.10) is **inside the band** and carried in the grid, where it moves `u0` by −0.006 (cases) and
−0.005 (deaths). They differ because EW51's own Friday and Saturday were its two largest days
(strike-release catch-up) and its Sunday unusually small, which **inflates** construction A's
estimate of the excess — so the published mid is, if anything, the conservative-upward of the two.
The band half-width is 0.09, no tighter than the distance between the two constructions.

**Double-counting check.** The pipeline channels of §3 are **week-on-week** comparisons; the holiday
channel is a **within-week calendar** effect. The two largest week-on-week charges are measured on
the four **non-holiday** days as well: `transferred/validated` is **46.18 %** on 21–24 December
against 46.80 % for the full week, and `investigated/validated` **75.26 %** against 76.94 %. Both
are at least as bad without the holiday days, so neither is a restatement of the holiday dip.

**What it does.** Isolated on a paired 40 000-draw stream:

| metric | `u0` | `l_1` | `l_2` | `l_3` | `l_4` | `s_4` |
|---|---|---|---|---|---|---|
| cases, holiday **ON** | 0.863 | 0.332 | 0.224 | 0.113 | 0.049 | 0.142 |
| cases, holiday **OFF** | 0.844 | 0.381 | 0.181 | 0.088 | 0.049 | 0.142 |
| **difference** | **+0.019** | **−0.049** | **+0.043** | **+0.025** | **+0.000** | **+0.000** |
| deaths, holiday **ON** | 0.900 | 0.275 | 0.212 | 0.117 | 0.059 | 0.234 |
| deaths, holiday **OFF** | 0.886 | 0.315 | 0.180 | 0.095 | 0.059 | 0.234 |
| **difference** | **+0.014** | **−0.040** | **+0.032** | **+0.022** | **+0.000** | **+0.000** |

**If a reader rejects the holiday channel outright, the correction is: subtract ~0.019 (cases) or
~0.014 (deaths) from `u0`, add ~0.049 / ~0.040 back to `l_1`, and subtract ~0.043 / ~0.032 from
`l_2` and ~0.025 / ~0.022 from `l_3`; the tail does not move.**

The evidential basis for having a channel at all was methodological (§10 refs 6, 7); this week it is
**also empirical, in this outbreak**: INSP published a SitRep on every one of the three holiday days,
so the national publication cadence is not calendar-driven — what slowed is the confirmation chain,
provincial upward transmission and data management. North Kivu transmitted **no contact-follow-up
data on 25 December and no clinical data on 26 December**; Bas-Uélé dropped out of the alert cascade
on 26 December; Haut-Uélé transmitted no follow-up data on 26 December; and no IPC kit at all was
distributed in North Kivu on 25 December.

### 4.4 Published medians

The median of a difference is not the difference of medians, so the `still_unreported` rows are
shifted bodily by the offset between their raw Monte Carlo median and the target built from the
**rounded** published `u0` and `l_k` medians. This makes the identities exact **in the written file**
while preserving the Monte Carlo interval widths; the cross-row ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`)
is then re-imposed column by column, and ascending order within each row after that. The shifts this
run (printed by the script) are **cases +0.0015, +0.0020, +0.0021, +0.0032** and **deaths +0.0014,
+0.0016, +0.0025, +0.0034** for k = 1…4. The **raw** Monte Carlo medians of `still_unreported_+4` are
**0.1418** (cases) and **0.2336** (deaths) against the published **0.145** and **0.237**, so neither
tail value is an artefact of the rounding shift.

### 4.5 Level check against the benchmarks (script output)

| block | channel means | routine mixture | full mixture | 2026-12-22 run |
|---|---|---|---|---|
| DRC cases | 8.29 d (onset-dated) / 20.56 d (post-mortem) | **11.97 d** | **16.75 d** | 11.66 / 16.26 |
| DRC deaths | 25.50 d (community) / 11.24 d (intra-CTE) | **19.93 d** | **25.15 d** | 19.61 / 25.29 |

* **(a) WHO, this outbreak** (the anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **8.29 d** —
  **+20 %**, against +17 % last week. Park et al. put the understatement at "up to 50 %" for a
  **fast-growing** epidemic; this one is **falling** on cases and flat on deaths, so the allowance
  belongs at the low end of that range, which is where it sits — but it has drifted up for four
  consecutive weeks and that drift is named here as something to watch.
* **(b) epiforecasts.io**: onset-to-**notification** implied mean ≈ **20 d**. The modelled
  post-mortem channel's mean is **20.56 d** and sits essentially on that anchor.
* **(c) Chowell et al.**: mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North Kivu 2018–19.
  The comparable quantity is the case **routine** mean, here **11.97 d** — **just above** the
  published interval for the first time in four weeks, by 0.07 d. Noted, not corrected.
* **(d)** The excess of the full mixture over all of these is the lumpy channel, which this week is
  bounded from **both** sides for the first time (§3.10).

---

## 5. Results

`forecasts/future_underreporting/2026-12-29_full.csv`, medians with 90 % intervals in brackets.

### DRC cases

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-27 | **0.863** | 0.823 – 0.896 |
| `late_report_fraction` | +1 | 2027-01-03 | 0.332 | 0.289 – 0.382 |
| `late_report_fraction` | +2 | 2027-01-10 | 0.224 | 0.189 – 0.257 |
| `late_report_fraction` | +3 | 2027-01-17 | 0.113 | 0.091 – 0.135 |
| `late_report_fraction` | +4 | 2027-01-24 | 0.049 | 0.039 – 0.061 |
| `still_unreported_fraction` | +1 | 2027-01-03 | 0.531 | 0.458 – 0.596 |
| `still_unreported_fraction` | +2 | 2027-01-10 | 0.307 | 0.250 – 0.362 |
| `still_unreported_fraction` | +3 | 2027-01-17 | 0.194 | 0.145 – 0.243 |
| `still_unreported_fraction` | +4 | 2027-01-24 | **0.145** | 0.102 – 0.191 |

### DRC deaths

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-27 | **0.900** | 0.869 – 0.928 |
| `late_report_fraction` | +1 | 2027-01-03 | 0.274 | 0.236 – 0.321 |
| `late_report_fraction` | +2 | 2027-01-10 | 0.213 | 0.181 – 0.247 |
| `late_report_fraction` | +3 | 2027-01-17 | 0.117 | 0.098 – 0.138 |
| `late_report_fraction` | +4 | 2027-01-24 | 0.059 | 0.049 – 0.070 |
| `still_unreported_fraction` | +1 | 2027-01-03 | 0.626 | 0.564 – 0.681 |
| `still_unreported_fraction` | +2 | 2027-01-10 | 0.413 | 0.349 – 0.471 |
| `still_unreported_fraction` | +3 | 2027-01-17 | 0.296 | 0.232 – 0.357 |
| `still_unreported_fraction` | +4 | 2027-01-24 | **0.237** | 0.176 – 0.298 |

Identities on the published medians: cases `0.332 + 0.224 + 0.113 + 0.049 = 0.718`, `+ 0.145 =
0.863` ✓; deaths `0.274 + 0.213 + 0.117 + 0.059 = 0.663`, `+ 0.237 = 0.900` ✓.

**How to read it.** About **86 %** of the cases and **90 %** of the deaths that epi week 52 will
eventually contribute were missing from the reports covering that week — the highest headline of the
run series on both metrics, and the first in which the end-of-year window is part of the reason.
Cases backfill fast but less front-loaded than usual: **0.332** of the 0.863 missing arrives in week
+1 and **0.556** within two weeks, leaving **14.5 %** of the cohort outstanding after four weeks.
Deaths backfill slower at every horizon: **0.274** of 0.900 in week +1, **41.3 %** of the cohort
still missing after two weeks and **23.7 %** after four. **The unusually flat `l_1` and unusually
fat `l_2` on both metrics are the holiday channel** (§4.3) moving mass out of the week ending
3 January — which contains New Year — into the week ending 10 January. They are a **calendar**
feature, not a pipeline one.

---

## 6. Implied counts (context only — **not** a count forecast)

The cohort week is **fully observed in the narrative**, so unlike every run since 2026-10-06 **no
completion rule is needed**. `R_W` (the reports made in EW52's own week) = **398 cases / 243 deaths**
on the **notified** basis. The 34 cases and 17 deaths of the retrospective addition are **excluded**:
they belong to earlier occurrence weeks, which is exactly the distinction this task exists to draw.

```
R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ]
```

| G | metric | eventually-reported cohort | in its own report | late +1..+4 | later than +4 |
|---|---|---|---|---|---|
| 0.90 | cases | 313 | 43 | 225 | 45 |
| 0.90 | deaths | 181 | 18 | 120 | 43 |
| 1.00 | cases | 398 | 55 | 286 | 58 |
| 1.00 | deaths | 243 | 24 | 161 | 58 |
| 1.08 | cases | 464 | 64 | 333 | 67 |
| 1.08 | deaths | 294 | 29 | 195 | 70 |

**Degeneracy warning, unchanged:** at `G = 1` the bracket collapses to 1 on both metrics, so the
implied cohort CFR there is identically the week's own report-date ratio and carries no independent
information. These are **context** numbers.

---

## 7. Comparison with the 2026-12-22 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-12-22_full.csv` and
`reasoning/2026-12-22_future-underreporting-full.md`, and is scored inside the script. Published
then: cases `u0` **0.839** / `s4` **0.142**; deaths `u0` **0.887** / `s4` **0.246**.

**What can and cannot be scored.** The published series never revises (§2.1), so occurrence-date
backfill for EW51 is invisible in it **by construction** and the published fractions themselves
remain unscorable *as fractions*. What *is* scorable: the completion rule, the growth interval, each
judgement call against the next week's evidence, and the pipeline diagnoses. **This week, for the
first time, the existence and rough magnitude of backfill is itself observable** (§2.2) — which
tests the whole premise of the task rather than any one number, and it survives: a week's reports do
contain material that belongs to earlier weeks, at a visible rate of ~8 % of cases and ~6.5 % of
deaths, and the model's `q` channel was already centred near those values.

1. **Completion rule — RESOLVED, BOTH METRICS INSIDE.** EW51's Sunday 20 December increment is
   **72 cases / 36 deaths**. Realised Sunday shares **16.71 %** (cases, band `U(10.0, 19.5) %`) and
   **14.75 %** (deaths, band `U(8.5, 18.5) %`) — both inside. Implied full weeks 421 and 240 against
   realised **431** and **244**, **−2.3 %** and **−1.6 %** — a third consecutive week of a small
   downward bias on both metrics. → Not corrected, because **no completion rule is needed this run**;
   noted for the next week that needs one.
2. **Growth interval — BOTH INSIDE.** Realised Mon–Sun notified ratios: cases **0.923** on
   `[0.90, 1.08]`, deaths **0.996** on `[0.82, 1.18]`.
3. **THE CENTRAL CALL OF LAST RUN — SUPPORTED.** Last run read the 18–19 December case surge
   (73, 71) as **strike-release catch-up** rather than a genuine rise, and said the two readings
   pulled the estimate in opposite directions. EW52's notified cases fall to **398** from 431
   (**−7.7 %**) with no strike to blame and transmission still described as sustained in Ituri and
   North Kivu. A genuine rise would not have unwound in a week. The Mon–Fri sensitivity row carried
   then is the one that pointed the right way.
4. **THE HOLIDAY CHANNEL, A PURE PRIOR SINCE 2026-12-08 — NOW MEASURED, AND THE PRIOR WAS TOO
   HIGH.** The day-of-week-controlled contraction gives **0.15** against the prior mid of **0.19**.
   → band re-anchored on the measurement, half-width tightened only to the distance between the two
   constructions.
5. **`q_deaths`'s broken decay — PARTIALLY RESOLVED.** The announcement that justified holding the
   band stops after 19 December and a +17-death retrospective addition lands. → band lowered 0.020,
   `ADJ_CTE_RECONCILE` lowered 0.450 → +0.300.
6. **`ADJ_CASES_LAB`, whose 8 % cap BOUND last run at −2.195 % — THE INDICATOR REVERSED.** Tests per
   confirmed case 9.72 → 9.30, so the channel flips to a **+1.194 %** charge with the cap no longer
   binding. → holding `LAB_WEIGHT` at 0.70 rather than inventing a damp was right; the same
   discipline is applied to `LAB_FLIPFLOP_DAMP` this week.
7. **`ADJ_CASES_CFU`, last run's largest case-side charge (+0.887 % on −6.33 pp) — THE FALL
   REVERSED** (+3.36 pp) and the channel becomes a **−0.470 %** credit. The
   `CFU_BASE_SWING_TRIGGER` added last run fires again (swing 213 %), which is what keeps the credit
   small — the improvement is partly a shrunken perimeter, and North Kivu is simply absent on
   25 December.
8. **`ADJ_COM_NKBACKLOG`, a formula since 2026-12-15 — IT SELF-CORRECTED DOWNWARDS.** The queue fell
   99.3 → **79.7** and the charge fell 0.970 → **0.778 %** with no hand intervention. Third
   consecutive week in which a converted formula moved on its own and in the right direction.
9. **`ADJ_COM_BURIAL`, last run's largest death-side CREDIT (−1.203 % on Ituri's +8.59 pp) — THE
   IMPROVEMENT REVERSED** (−5.82 pp) and the channel is now a **+0.815 %** charge. Two consecutive
   reversals argue the 0.50 damp on this channel is right and should not be released.
10. **`w_od` as a measurement — STRONGER.** The Ituri specimen-origin identity closed on **three**
    days last run and on **five** this run; the route reads **0.633** against 0.641, so the shift to
    base is unchanged at −0.06 for a fifth consecutive week.
11. **THE ISOLATION-CENSUS CHANNEL — A CONFOUND FOUND.** The census fell 17.7 % while the transfer
    ratio fell 6.88 pp. Reading the fall as a clearing queue would have booked a −0.54 % credit for
    suspects who were simply never isolated. → new named rule, non-binding on EW51.
12. **Tail and shape.** `s4_cases` 0.140 → 0.142 → **0.145** and `s4_deaths` 0.244 → 0.246 →
    **0.237**: cases drift up slightly, deaths down on the lowered `q_deaths`. The real move is the
    **headline** — `u0` 0.839 → **0.863** (cases) and 0.887 → **0.900** (deaths) — and the grid
    shows it is the **frame**, not the parameters: running last run's entire parameter set through
    this run's calendar gives `u0` **0.863** on cases, identical to the baseline.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.863** | **0.142** |
| **2026-12-22 parameter set entire (isolates this week's evidence)** | **0.863 (+0.000)** | 0.137 (−0.004) |
| **holiday channel OFF** | **0.844 (−0.019)** | 0.142 (+0.000) |
| holiday defer prob at the 2026-12-22 prior U(0.08, 0.30) | 0.868 (+0.005) | 0.142 (+0.000) |
| **holiday defer prob at construction B's 0.10** | **0.857 (−0.006)** | 0.142 (+0.000) |
| holiday defer prob at 0.45 (severe) | 0.900 (+0.037) | 0.142 (+0.000) |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.817 (−0.046)** | 0.101 (−0.041) |
| `w_od` unblended at the in-week route U(0.57, 0.69) | 0.874 (+0.011) | 0.151 (+0.010) |
| `m_od` at WHO's raw 5 d, no truncation allowance | 0.848 (−0.015) | 0.138 (−0.004) |
| net case adjustment set to zero | 0.854 (−0.009) | 0.135 (−0.006) |
| TRANSFER channel removed (the week's second largest) | 0.861 (−0.002) | 0.140 (−0.001) |
| RING + TRANSFER removed | 0.860 (−0.003) | 0.139 (−0.002) |
| `ISO_TRANSFER_CONFOUND` rule OFF (credit restored) | 0.862 (−0.001) | 0.141 (−0.001) |
| CFU read on the 25-Dec-excluded perimeter | 0.863 (+0.000) | 0.142 (+0.000) |
| growth read on the CUMULATIVE basis (backfill included) | 0.864 (+0.001) | 0.143 (+0.001) |
| `s_od` held at U(0.70, 0.90) | 0.867 (+0.004) | 0.137 (−0.004) |
| **`q_cases` at the observed-addition floor 0.079** | 0.858 (−0.004) | **0.123 (−0.018)** |
| `q_cases` at the running-median ceiling 0.109 | 0.863 (+0.000) | 0.143 (+0.002) |
| `b_h` held at U(56, 150) | 0.863 (+0.000) | 0.141 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.863 (+0.000) | **0.101 (−0.041)** |
| **baseline (DRC deaths)** | **0.900** | **0.234** |
| **2026-12-22 parameter set entire** | 0.904 (+0.004) | 0.241 (+0.008) |
| **holiday channel OFF** | **0.886 (−0.014)** | 0.234 (+0.000) |
| holiday defer prob at the 2026-12-22 prior U(0.08, 0.30) | 0.904 (+0.004) | 0.234 (+0.000) |
| **holiday defer prob at construction B's 0.10** | **0.895 (−0.005)** | 0.234 (+0.000) |
| **`q_deaths` HELD at the 2026-12-22 band** | 0.902 (+0.002) | **0.245 (+0.012)** |
| `q_deaths` at the observed-addition floor 0.065 | 0.891 (−0.009) | **0.190 (−0.044)** |
| `ADJ_COM_TSHOPO` removed (the Kisanga raise) | 0.899 (−0.000) | 0.233 (−0.001) |
| `ADJ_COM_BURIAL` charge removed | 0.899 (−0.001) | 0.233 (−0.001) |
| `ADJ_CTE_RECONCILE` held at +0.450 | 0.900 (+0.000) | 0.234 (+0.000) |
| **`m_com` shortened 20 % (fast-swab reading)** | **0.883 (−0.017)** | **0.208 (−0.026)** |
| `w_com` at the RAW current-week share | 0.900 (+0.000) | 0.232 (−0.001) |
| `w_com` held at the 2026-12-22 U(0.560, 0.670) | 0.900 (−0.000) | 0.234 (+0.001) |
| net death adjustments set to zero | 0.897 (−0.003) | 0.229 (−0.005) |
| deaths `b_h` at U(42, 46) | 0.900 (+0.000) | **0.179 (−0.054)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the published
medians by ≤ 0.003 — Monte Carlo noise plus the median-coherence shift of §4.4.)

Read:

* **The headline's whole move this week is the CALENDAR.** The "2026-12-22 parameter set entire" row
  returns **0.863** on cases — identical to the baseline — because that row changes the parameters
  but not the frame. The frame change is the holiday window arriving inside the cohort: switching the
  channel off takes `u0` to **0.844**, three points below. On deaths the parameters pull the other
  way by −0.004 (the lowered `q_deaths`).
* **The holiday calibration is the row to check first on the headline.** Between construction B
  (0.857), the published mid (0.863), last week's prior (0.868) and "off" (0.844) there is a 0.024
  spread, most of the headline's week-on-week move.
* **The case headline is otherwise dominated by `w_od`**: pushing it to 1 takes `u0` to **0.817**;
  taking the in-week route unblended takes it to 0.874.
* **The pipeline evidence matters for the shape and the diagnosis far more than for the headline.**
  Zeroing the entire net case adjustment — a record **+5.017 %** this week — moves `u0` by only
  −0.009; removing the two largest charges together moves it by −0.003. At `u0 ≈ 0.86–0.90` the
  quantity is a saturating function of the delay level.
* **Horizon 0 is robust to the tail assumption while the `+4` residual is not**: `b_h` at U(42, 46)
  moves `u0` by 0.000 on both metrics and `s4` by **−0.041** (cases) and **−0.054** (deaths); the
  new `q` floors move `s4` by −0.018 and −0.044.
* On the **death** side the single largest sensitivity remains the unresolvable tension of §3.11:
  reading the community channel as **20 % faster** moves `u0` to **0.883** and `s4` to **0.208**.

---

## 9. Reproduction and self-check

```
python3 reasoning/code/2026-12-29_nowcast_delay_model.py
```

reproduces the CSV byte for byte (seed 20261229) and prints every table in this document. The script
asserts, and an independent check re-verified:

* 18 rows; header **byte-identical** to `2026-12-22_full.csv`; CRLF line endings (19 CRLF, 19 LF);
* every fraction in `[0, 1]`, written to **3 decimal places**;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` **non-increasing in k and ≤ `unreported_this_week` at every one of the 19
  quantile columns**, on both metrics;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly on every one of the
  120 000 draws** and **exactly on the published medians**;
* `forecast_date` 2026-12-29, `anchor_date` 2026-12-25, `current_week_ending` 2026-12-27,
  `country` DRC on every row, and `horizon_week_ending = current_week_ending + 7k` on every row;
* the anchor, the cohort week and the four horizon weeks are **derived** from the series and the
  calendar and then asserted, not typed in;
* every value quoted from the previous run's series is asserted unchanged.

---

## 10. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

All are population-level statistical or epidemiological sources; none contains or contributes
operational biological or clinical method, and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. Surges handled by
   "replacing the last data point … as the running median of the previous three data points" — the
   rule applied in §3.10. (Cited from previous runs' verified fetches; not re-fetched in full.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological data",
   *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>. Reporting triangle normalised row by row;
   reporting delays "create downward bias in the latest data".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>. "Same-day
   values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were reached
   after 14 days"; "even after 70 days, there were upward corrections of more than 3 %". The
   empirical shape behind the front-loaded case profile and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   Load-bearing in §2.3, §3.1 and §3.2: "Not accounting for right truncation can lead to
   underestimating the mean delay", and the Park et al. result that ignoring right truncation in a
   *growing* epidemic understates the delay by up to 50 % while a *falling* epidemic biases the other
   way.
5. **Chowell G. et al.**, North Kivu 2018–19 EVD: mean reporting delay **11.6 d (95 % CI
   11.3–11.9)** — the benchmark for the case routine mixture in §4.5.
6. **epiforecasts.io**, Ebola DRC 2026 delay estimates (data to 6 September 2026): onset-to-report
   implied mean ≈ 4 d, onset-to-death ≈ 13 d, onset-to-**notification** ≈ 20 d — the benchmark for
   the post-mortem channel in §4.5. (Cited from previous runs' verified fetches.)
7. **US CDC, "Behind the Model: Nowcasting"** —
   <https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html> (re-verified by the
   2026-12-22 run; surfaced again by this run's search on 2026-12-29). Backfill as the mechanism by
   which reports are revised upward, and the list of things a nowcast must adjust for, including
   "day of week and holiday effects".
8. **NEW THIS RUN — Love N. et al., "An application of nowcasting methods: cases of norovirus during
   the winter 2023/2024 in England", *Epidemiol Infect* (2025)** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11878933/> (**fetched 2026-12-29**). Population-level
   surveillance-methods content only; nothing operational was read or used. Reports that "the models
   using the partially complete data underpredict the complete cases in the week ending 14 January
   2024", when initial reported counts were low — an empirical instance of a nowcast under-reading a
   post-holiday week — and warns that delay-based models "can perform poorly if these distributions
   change rapidly". That is the published warrant for treating the end-of-year window as a
   **change in the delay distribution** (§4.3) rather than as noise.
9. A **bounded web search on 2026-12-29** (nowcasting/holiday reporting delay; Bundibugyo DRC 2026
   nowcast / right truncation) again found **no public nowcast, delay distribution or
   right-truncation correction for this outbreak**. Nothing from that search was used for any
   current-outbreak figure.

`pharma_summary.json` was deliberately **not** used: its recent content is treatment-protocol and
vaccination-logistics material, excluded entirely under the task's safety boundary. Where
facility-level occupancy was needed it was taken from the population-level lines of `npi_summary` 11
and `context_summary` 486.
