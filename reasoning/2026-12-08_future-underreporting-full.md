# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-08 (Tuesday) · **information cutoff** the repository as it stands on
2026-12-08 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-12-06 (epi week 49, Mon 30 Nov – Sun 6 Dec 2026)
**anchor_date** 2026-12-05 (Saturday) · **anchor** 12 758 confirmed cases / 6 332 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-12-08_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-12-01 file; 3 717 bytes)
**Model code** `reasoning/code/2026-12-08_nowcast_delay_model.py`
(standard library + numpy; 120 000 parameter replicates, seed 20261208, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~6 s)
**Prior run scored against** `forecasts/future_underreporting/2026-12-01_full.csv` and
`reasoning/2026-12-01_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the published history is read from the repository and the previous run is scored
inside the script (§11 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 49: of the DRC cases and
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

**Both of the 2026-12-01 run's largest lengthening calls cleared inside a week, the case and death
series separated for the first time, and the +3/+4 windows now straddle Christmas and New Year.**
The two death-side signals that dominated EW48 — the collapse of national death alerts at the
observation edge (108 then **56** on 28–29 Nov) and Ituri's second week of collapsed post-mortem
swabbing — both ended: death alerts ran **160, 159, 170, 179, 170, 154** through the anchor day and
Ituri performed **65 of 75 swabs on 30 November** at failure rates (11–23 %) that are its long-run
norm. The death-side truncation did not vanish, it **moved**: North Kivu, now **56.6 %** of the
week's cases, carried **65 burial alerts over on 2 December and 87 over on 5 December, the anchor
day**, against 88 alerts notified that day, and left two bodies "neither secured nor swabbed" on
4 December. On the case side the laboratory signal **reversed for the second consecutive week** —
tests per confirmed case **+6.91 %** on received samples — the front end widened (national alerts
**+22.3 %**, all seven provinces transmitting on five of six days, no case-province blackout), and
North Kivu's rings and household decontamination jumped **+12.5** and **+14.4 pp**. Against that,
the contact register **collapsed −28 % in four days** (Ituri −62 %) while the published follow-up
rate rose, so that rate gain is an artefact; the pending-sample pool reopened in **North Kivu**
(86 and 102 samples untested on 2–3 December) though it is clean on the anchor day; and security,
strikes and unpaid September–October bonuses are at least as bad as last week, with a notified body
at **Aero Matari (Isiro) neither investigated nor sampled on 5 December** because access was refused.
The two metrics diverged sharply: Mon–Sat cases **432 → 392 (−9.26 %)** while Mon–Sat deaths
**224 → 250 (+11.61 %)**, so the dynamical-bias term now points in **opposite directions** for the
two metrics for the first time in the run series.

Net: **cases `unreported_this_week` 0.837 → 0.835, tail `s4` 0.131 → 0.146; deaths 0.886 → 0.887,
tail 0.231 → 0.251.** Both headlines are nearly flat and both tails are **fatter**, and that is the
whole story of the run: the week's pipeline evidence is close to a wash at horizon 0 (§10 shows the
entire net case adjustment is worth **+0.002** on `u0`), while the **new holiday-deferral channel**
and the re-anchored batch window move mass out of weeks +3/+4 into the post-+4 residual
(**+0.013** on the case tail, **+0.016** on the death tail).

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°205 (reporting day 5 Dec) records 90 new confirmed cases and 43 confirmed deaths across Ituri, Nord-Kivu, Haut-Uélé and Tshopo; the outbreak remains active in eight provinces, 69 of 178 health zones (38.8 %), 249 of 3 104 health areas |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-12-05** (197 dated rows). Last row **12 758 / 6 332**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-12-05** (Saturday).
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-12-08 (a Tuesday) is **2026-12-06**, which the script asserts to be a Sunday. The cohort is
  the seven days **Mon 30 Nov – Sun 6 Dec 2026 (epi week 49)**. The script asserts the four horizon
  week endings are **2026-12-13 / 2026-12-20 / 2026-12-27 / 2027-01-03**.
* **FRAME CHANGE OF THE RUN, part 1: the cohort week is right-truncated in the DATA as well as by
  reporting delay.** Six of the seven cohort days are published; **Sunday 6 December is not**. The
  2026-12-01 run had a fully observed week and retired the completion rule; it **returns here for
  one day only**, and — a deliberate change — it is used **only** for the implied counts of §6. The
  published fractions never touch it, because `u0` is defined on the whole cohort week either way
  and this run takes its week-on-week growth from the **like-for-like Mon–Sat** comparison, which
  needs no completion at all.
* **FRAME CHANGE OF THE RUN, part 2: the +3 and +4 horizon weeks are the Christmas and New Year
  weeks.** Horizon +3 is Mon 21 – Sun 27 December and horizon +4 is Mon 28 December – Sun 3 January.
  This is the first time in the run series that a public-holiday period falls inside the forecast
  window; §4.3 adds a channel for it.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror carries `latest_date`
  **2026-12-05** on cases (12 758), deaths (6 332), recoveries (3 596) and the isolation census
  (1 019). The anchor day's INSP source is SitRep **N°205**.
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — a **fifth** consecutive week. Durable.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — a **ninth**
    consecutive week.
  * The six published cohort days carry both metrics with no blank cell.
* **The series never revises.** Verified two ways. (a) The script asserts that every value the
  previous run quoted is byte-for-byte unchanged, *including its own anchor*: 2026-10-30 = 10 414 /
  5 058, 2026-10-31 = 10 467 / 5 103, 2026-11-07 = 10 920 / 5 323, 2026-11-14 = 11 376 / 5 568,
  2026-11-20 = 11 762 / 5 775, 2026-11-22 = 11 886 / 5 832, 2026-11-29 = **12 366 / 6 082**. (b) A
  direct **vintage diff** across the five previous data-sync commits
  (`git show <commit>:data/processed/DRC_numerical_data_daily.csv`) returns **zero** retrospective
  changes to any case or death value; the single difference anywhere in the history is one blank
  cell later filled (2026-10-30 deaths). This is structural and load-bearing for §7: *backfill can
  only ever appear as an addition to a **later** reporting week, never as a correction to the week
  it belongs to*, so occurrence-date backfill is invisible in this series by construction.
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).

### 2.2 The WHO onset-to-report anchor — unchanged, and now **20 days stale**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**) is
still the only direct measurement of a delay in this outbreak:

> "… weeks 44 to 46 are still incomplete because of the delay between symptom onset and reporting,
> **whose median is five days and whose 90th percentile is 14 days**."

A lognormal with median 5.0 d and p90 14.0 d has `σ = ln(14/5)/1.2816 = 0.8034` and mean
`5 · exp(σ²/2) = 6.90 d`. A search of all three summary files for "situation report 28",
"situation report 29", "data as of 22 November", "data as of 29 November" and "data as of
6 December" returns **nothing**: there is still no newer WHO external situation report anywhere in
the repository, so the anchor was computed on data ending **20 days before the anchor day** and
before every pipeline change measured below. Its staleness is named in §3.12 as the single largest
unpriced risk of this run.

The three reasons it cannot be adopted raw are unchanged (right truncation; measured on the
onset-dated subset only; DHIS2 "reporting" ≠ appearing in the INSP national cumulative), and the
band stays `m_od ∈ 5.0 × U(0.88, 1.32)` before this week's adjustment.

### 2.3 `w_od` — the in-week route now reconciles on **two** days, and reads lower

The composition weight `w_od` (share of the eventually-reported cohort travelling the fast,
onset-dated channel) rests on three routes:

1. **INSP's 27 July onset-curve coverage** (`context_summary` 67): the symptom-onset curve covered
   **2 567 of 3 360** confirmed cases = **76.4 %**. Four and a half months old.
2. **The WHO week-43/44 cross-check** of the 2026-11-24 run: implied `w_od` **0.748** and **0.695**.
   Computed on data to 15 November.
3. **The in-week specimen-origin route.** `npi_summary` **5** and `context_summary` **265** publish
   North Kivu positivity by specimen origin on every cohort day, but **counts** as well as
   percentages on only two:

| day | NK new samples × positivity | NK post-mortem samples × positivity | implied new confirmations | NK confirmed cases | post-mortem share |
|---|---|---|---|---|---|
| 30 Nov | 139 × 10 % = 13.9 | 49 × 33 % = 16.2 | 30.1 | **30** | **16.2 / 30.1 = 54 %** |
| 2 Dec | 116 × 11.2 % = 13 | 50 × 30 % = 15 | 28 | 42 | **15 / 28 = 54 %** |

The 30 November row **reconciles exactly** (30.1 implied against 30 confirmed) — the first clean
reconciliation this route has produced. Both days give **54 %**. Ituri runs far lower but is
volatile: 27 Nov **2 of 25 positives** from deaths (8 %), 5 Dec **29 of 43** confirmations from new
living samples, leaving ~33 % from other origins. Taking Ituri at **20 %** (between the two) and
weighting by the week's provincial case shares (**NK 56.6 %, Ituri 39.5 %, others 3.9 %**):

```
post-mortem-ascertained share ~ 0.566 x 0.54 + 0.395 x 0.20 + 0.039 x 0.20 = 0.39   ->  w_od ~ 0.61
```

The composition shift is driven as much by **weight** as by level: North Kivu, the province with the
high post-mortem share, rose from 53.1 % to 56.6 % of the week's cases. As last week, the in-week
route is **blended at 50 %** with the two stale ones rather than adopted:
`w_od_mid = 0.76 + 0.5 × (0.61 − 0.76) = 0.685`, i.e. **shift −0.08** from base, giving
**U(0.62, 0.74)**, mid **0.68**. §8 prices both edges.

### 2.4 The 29 October Ituri harmonisation — 37 days parked, confirmed a **sixth** time

`context_summary` **342** (unchanged): the 29 October harmonisation between the national
data-management pillar and the Ituri provincial incident-management system raised Ituri's cumulative
deaths **3 436 → 3 750 (+314)**. SitRep N°169 (30 Oct) printed national **5 372**; N°170 (31 Oct)
printed **5 103**. The script asserts both chains:

```
5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372     <- printed, then withdrawn
5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103     <- the chain the series carries
```

The cohort week's death chain reads **+40 +40 +47 +49 +31 +43** — smooth, 31–49 a day, **no step
anywhere**, with the national CFR printed **49.3 → 49.4 → 49.5 → 49.6 → 49.6 → 49.6 %** across the
six published cohort days (`spread_summary` entry 0, SitReps N°200–205): a steady rise with no
discontinuity. **The +314 has not re-entered.** It is **5.0 %** of the national cumulative confirmed
deaths, parked for **37 days**. The overdue counter 22 Jul → 5 Dec is now **136 days**; the one
harmonisation actually observed to arrive took **99 days**.

**The sibling stall was NOT re-confirmed inside the cohort week.** `context_summary` 67 (the 493
Ituri deaths "to be allocated") still ends on **20 November** — now 15 days stale. No new
information, so `q_deaths` takes only a **sixth decaying raise of +0.4 %** (after +8.0, +5.5, +2.5,
+1.0, +0.5).

### 2.5 Qualitative summaries used

`context_summary` **18** (contact follow-up), **29 / 276** (laboratory network, functionality,
pending samples), **62** (treatment-centre occupancy), **63 / 70** (safe burials, post-mortem
swabbing, the North Kivu carry-over backlog), **67** (the 493 unallocated deaths and the onset-curve
coverage), **134** (North Kivu reporting), **150** (Haut-Uélé point-of-entry completeness and
network failures), **194 / 242** (national reporting completeness and the contact-denominator
artefact), **206 / 284 / 434 / 439 / 441** (security and access), **230** (unauthorised exits from
isolation), **237** (Ituri rings), **261 / 379 / 380 / 443 / 444** (refusals, rumours, resistance),
**265** (positivity by specimen origin), **277** (nutritional gaps at the facility-network level),
**342** (the harmonisation), **371** (strikes and payment arrears), **388** (North Kivu rings),
**393 / 414** (mobility and the movement of bodies), **394 / 436 / 442** (logistics and supply),
**405** (the onset-to-report delay), **406** (Nord-Ubangi capacity), **410 / 428 / 431 / 440**
(newly affected provinces).
`npi_summary` **0** (alert cascade), **5** (laboratory throughput by province).
`pharma_summary.json` was **deliberately not used**: its recent content is clinical and
treatment-protocol material, which falls outside this task's safety boundary, and nothing in it is
needed for a reporting-delay estimate.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — **the two metrics have separated**

| week ending | Δcases 7 d | Δdeaths 7 d |
|---|---|---|
| 2026-10-25 | 508 | 285 |
| 2026-11-01 (EW44) | 472 | 239 |
| 2026-11-08 (EW45) | 458 | 228 |
| 2026-11-15 (EW46) | 442 | 239 |
| 2026-11-22 (EW47) | 454 | 239 |
| 2026-11-29 (EW48) | 480 | 250 |
| **2026-12-06 (EW49), Mon–Sat only** | **392** | **250** |

Because Sunday 6 December is unpublished, growth is taken **like for like on Mon–Sat**, which needs
no completion assumption:

```
cases : 392 / 432 = 0.9074   (-9.26 %)        deaths : 250 / 224 = 1.1161   (+11.61 %)
```

This is the **first week of the run series in which the two metrics move in opposite directions**,
and it is large: the report-date death-to-case ratio jumped from **250/480 = 52.1 %** (EW48, full
week) to **250/392 = 63.8 %** (EW49, Mon–Sat). Deaths arriving faster than cases in report-date
terms is exactly what death **backfill** looks like in a series that never revises, and it is one of
the reasons `q_deaths` is raised again and the death tail stays the fatter of the two.

**Dynamical-bias consequence.** Charniga et al. 2024 (§9 ref 4, verbatim): *"During the increasing
phase of an epidemic, patients who were infected recently are overrepresented in the recent data,
leading to underestimation of delay intervals. Conversely, when the epidemic is decreasing …
overestimation."* `DYNBIAS_PER_PCT = 0.104 %` per 1 % weekly rise, capped at 1.2 %:

```
cases : 0.104 x (-9.26) = -0.963 %        deaths : 0.104 x (+11.61) = +1.207 % -> capped +1.200 %
```

Provincial composition: **North Kivu 222 of the 392 cases (56.6 %)**, Ituri 155 (39.5 %),
Haut-Uélé 14 (3.6 %), Tshopo 1 — North Kivu's share has risen for the second week running.

### 3.2 Laboratory throughput — the direction reversed **again**

| | samples | cases | tests per confirmed case |
|---|---|---|---|
| EW48 (23–28 Nov), analysed | 3 250 | 432 | **7.523** |
| **EW49 (30 Nov–5 Dec), analysed** | **3 189** | **392** | **8.135 (+8.14 %)** |
| EW48 (23–28 Nov), received | 3 551 | 432 | **8.220** |
| **EW49 (30 Nov–5 Dec), received** | **3 445** | **392** | **8.788 (+6.91 %)** |

More tests per confirmed case is the **expansion** signature, pointing to a **shorter** confirmation
delay. It reverses EW48, which itself reversed EW45/46/47. The conservative **received-based** signal
(+6.91 %) is the one carried, as in the previous run, so the backlog of §3.3 is not double-counted
between `ADJ_CASES_LAB` and `ADJ_CASES_PENDING`.

Direction history: EW45 short, EW46 short, EW47 short, EW48 **long**, EW49 short → the direction run
is again **1**, so `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run − 1)) = 0.50`. **New this run:**
`LAB_FLIPFLOP_DAMP = 0.75`, because the indicator has now reversed in **two consecutive weeks** and
the 2026-12-01 run's scoring item 4 recorded that its reading "did not survive one week".
`LAB_TPC_CAP = 8.0 %` is kept.

```
ADJ_CASES_LAB = -0.392 x min(6.91, 8.0) x 0.50 x 0.75 = -1.016 %     <- the largest single adjustment
```

### 3.3 Pending samples — the pool **moved to North Kivu**, and the anchor day is clean

(`context_summary` 29, 276; `npi_summary` 5; received minus analysed on the provincial lines)

| day | pending | of received | share |
|---|---|---|---|
| 30 Nov | 6 (NK 1, Nord-Ubangi 5) | 520 | 1.2 % |
| 1 Dec | 2 (NK) | 545 | 0.4 % |
| **2 Dec** | **86 (NK 274 received, 188 analysed)** | 653 | **13.2 %** |
| **3 Dec** | **107 (NK 102, Nord-Ubangi 2, Bas-Uele 3)** | 595 | **18.0 %** |
| 4 Dec | 6 (NK) | 547 | 1.1 % |
| **5 Dec (THE ANCHOR DAY)** | **3 (NK 294 received, 291 analysed; Ituri 253 of 253 tested)** | 585 | **0.5 %** |
| **week** | **210** | **3 445** | **6.10 %** |

Against EW48's **8.70 %**. The pool has **halved and moved**: it is now a North Kivu phenomenon
(31–35 % of that province's day on 2–3 December) rather than an Ituri one, and crucially it is
**closed on the anchor day** rather than open on it as last week. The adjustment is therefore made a
**formula on the measured week share** rather than a hand-set level:

```
ADJ_CASES_PENDING = PENDING_PER_PP (0.1034, calibrated so 8.70 % reproduced the previous run's
                    +0.90 %) x 6.10 = +0.630 %
```

Residual pools elsewhere: Haut-Uélé with only **3 of 13 laboratories operational (23 %)** on 3 and
5 December; Nord-Ubangi's GeneXpert installed at Yakoma on 4 December but **confirmation capacity
still depending on a pending supply of detection kits and reagents**; Bas-Uele 11 of 14 analysed on
3 December. The Nizi and Lita suspensions of 25 November did **not** recur, so
`ADJ_CASES_LABSECURITY` unwinds (§4.2).

### 3.4 The front-end cascade

**Contact follow-up** (`context_summary` 18), national daily % seen, Mon–Sat against Mon–Sat:

| | Mon | Tue | Wed | Thu | Fri | Sat | mean |
|---|---|---|---|---|---|---|---|
| EW48 (23–28 Nov) | 77.6 | 85.1 | 82.1 | 79.2 | 77.6 | 74.4 | **79.33 %** |
| **EW49 (30 Nov–5 Dec)** | 81.3 | 81.2 | 80.3 | 82.6 | 82.4 | 81.0 | **81.47 %** |

**+2.13 pp**, and far more stable (a 2.3-point range against 10.7). **But the denominator
collapsed.** `context_summary` 242, verbatim: *"The contact-tracing denominator collapsed over the
first five days of December 2026 while the published follow-up rate held up, so the rate again rests
on a shrinking base: contacts under follow-up fell from 39 496 on 1 December 2026 to 38 677 on
2 December, 37 217 on 3 December, 31 721 on 4 December and 28 319 on 5 December (−28 % in four
days), the fall being concentrated in Ituri, whose listed contacts dropped from 17 568 to 6 756
(−62 %) while its follow-up rate rose from 84.4 % to 93.3 %."* This is the **mirror image** of EW48,
where the rate fell on a base that rose 16.3 %. Two consequences:

```
ADJ_CASES_CFU = -0.40 %/pp x 2.13 pp x CFU_DAMP (0.70) x CFU_BASE_ARTEFACT_DAMP (0.50) = -0.299 %
ADJ_CASES_CONTACTBASE = +0.350 %     <- SIGN FLIP: a register that loses 28 % in four days is a
                                        narrower net, and a narrower net finds cases later
```

`CFU_BASE_ARTEFACT_DAMP = 0.50` is **new this run** and applies whenever the follow-up denominator
moves more than 15 % against the direction of the rate. It rests directly on the quoted sentence.

**Alert cascade** (`npi_summary` 0): verification **and** investigation were **100 % on all six
published cohort days**, and the volume rose sharply:

| | EW48 Mon–Sat | EW49 Mon–Sat |
|---|---|---|
| national alerts, mean | 4 246 | **5 194 (+22.3 %)** |
| provinces transmitting | six on two days (North Kivu absent 28 Nov) | **seven on five of six days** (only Sud-Ubangi missing, 30 Nov) |
| validated as suspected | 11.1 % | 9.9 % |
| 24-h isolation/transfer | 1 369/2 807 = **48.77 %** | 1 521/3 077 = **49.43 %** |

```
ADJ_CASES_ALERTVOL = -0.250 %        (new channel: a wider, more complete front end)
ADJ_CASES_TRANSFER = -0.16 %/pp x (+0.66 pp) = -0.106 %
```

**IPC ring opening, Ituri** (`context_summary` 237), pooled over the days carrying ring counts —
**six of seven cohort days this week against two last week**: EW48 **37/48 = 77.1 %** → EW49
**90/115 = 78.3 %**, **+1.2 pp**. Because the coverage is so much better, `RING_DAMP` is raised
0.50 → **0.70**:
`ADJ_CASES_RING = −0.10 × (+1.2) × 0.70 = **−0.082 %**`.

**North Kivu rings and households** (`context_summary` 388), on the province now carrying 56.6 % of
cases: rings **122/203 = 60.1 % → 162/223 = 72.6 % (+12.5 pp)**; household decontamination
**71/179 = 39.7 % → 113/209 = 54.1 % (+14.4 pp)**. Both components improved this time, unlike last
week when they cancelled. But the province's mean IPC scorecard **fell 56.9 → 49.9 → 42.8 %** over
2–5 December and its ring figures swing 52–82 % within days, so the damping is heavy:
`ADJ_CASES_NKRING = −0.10 × 13.47 × NKRING_DAMP (0.33) = **−0.445 %**`.

**Unclassified-suspect queue** (series column `national_suspected_cases_in_isolation`, a **stock**):
Mon–Sat mean **1 177.7 → 1 140.8 (−3.13 %)**, a small continued decline from the already-unwound
EW48 level and falling monotonically within the week (1 244 → 1 019). Capped at `ISO_CAP = 10 %`,
damped `ISO_DAMP = 0.60`; no `UNWIND_FLOOR` applies because this is not a reversal but a
continuation: `ADJ_CASES_ISOQUEUE = 0.09 × (−3.13) × 0.60 = **−0.169 %**`.

### 3.5 Post-mortem ascertainment — the gap is unchanged and wide

(`context_summary` 265, `npi_summary` 5) North Kivu positivity by specimen origin, EW49:

| day | new samples | control re-samples | from deaths | ratio deaths : new |
|---|---|---|---|---|
| 30 Nov | 10 % (139) | 23 % (57) | **33 % (49)** | 3.3× |
| 1 Dec | 10 % | 19 % | **28 %** | 2.8× |
| 2 Dec | 11.2 % (116) | 22 % (18) | **30 % (50)** | 2.7× |
| 3 Dec | 20 % | 62 % | **42 %** | 2.1× |
| 4 Dec | 13 % | 33 % | **28 %** | 2.2× |
| 5 Dec | 13 % | 20 % | **28 %** | 2.2× |

INSP's own gloss (`context_summary` 265): *"samples taken from deaths continue to test positive
about three times as often as samples from living suspects"*, and *"testing continues to reach only
a fraction of the infections occurring"*. The level and the ratio are both essentially unchanged
from EW48, so `ADJ_CASES_PMASCERT = **+0.450 %**` is held.

### 3.6 Provincial reporting completeness — no blackout, but named holes on the anchor day

(`context_summary` 134, 150, 194, 242)

* **No case-contributing province was absent from the alert table on any cohort day** — the
  single most important improvement on EW48, when North Kivu transmitted nothing at all on
  28 November. South Kivu (not a case province) is absent 1–5 December and Sud-Ubangi carried no
  alert on 30 November.
* **On the anchor day, 5 December**: Ituri's case-management reporting covered **27 of its 28
  sites** because the Kasenyi treatment centre could not be reached, and **North Kivu's ambulance
  data were only 63 % complete because five health zones (Oicha, Katwa, Kalunguta, Musienene and
  Masereka) did not report**, partly for a providers' strike at the Masereka transit centre.
* Point-of-entry completeness 5 December: Haut-Uélé **71 %** (12 of 17), Bas-Uele 86.4 %, North Kivu
  87 %, Tshopo 100 %. Sud-Ubangi's and Bas-Uele's contact indicators were *"not available"* on all
  five days 1–5 December.
* The national laboratory totals are still described as covering *"only the laboratories that
  transmitted their data"*.
* **Printed positivity failed to reconcile on 30 November**: 60 positives of 514 analysed is 11.67 %,
  but INSP printed **12.4 %** (implying a denominator of 484). The other five days reconcile exactly.

Target **+0.20 %**, taken from the previous +0.35 % at `UNWIND_FLOOR`:
`ADJ_CASES_PROVREPORT = **+0.237 %**`; `ADJ_CASES_NETWORK = **+0.100 %**` (INSP lists a lack of
communication material — airtime and internet packages — at points of control on 5 December).

### 3.7 Security, access and industrial action — at least as bad as EW48

(`context_summary` 206, 230, 284, 371, 414, 434, 439, 441, 443, 444)

* **5 December, the anchor day**: INSP lists among the point-of-entry pillar's security challenges
  that *"access is sometimes restricted or refused to the investigation teams by certain security
  services"*, and records that **the response team was refused access to the military camp at the
  Aero Matari point of control (Isiro, Haut-Uélé) where a lifeless body had been notified, so that
  alert could neither be investigated nor sampled**.
* **1 December**: attempted sabotage of the Ngongolio health centre (Beni) by armed individuals —
  the same facility that suffered an attempted arson on 29 November. **1 December**: armed incursion
  at Mambunga and Vube (Rungu, Haut-Uélé), the population fleeing and the response searching for the
  destination of its community relays **and its listed contacts**.
* **1–2 December**: armed incursion in the Sasa chiefdom (Ango, Bas-Uele). **3–5 December**:
  population resistance, threats and assaults in Tshopo, with the **arbitrary arrest of two treating
  physicians** at Lubunga.
* **Bodies in motion in Ituri** (`context_summary` 414): two bodies intercepted and swabbed on
  2 December; **seven bodies intercepted on 3 December, some moved or transferred without immediate
  swabbing**; one body secured at the St Joseph morgue on 4 December **with the swab still to be
  taken**; three bodies secured on 5 December.
* **Strikes and arrears** (`context_summary` 371): INSP reports for 5 December that *"the delays in
  paying the bonuses of front-line providers for September and October are causing a general
  demotivation"*, and a providers' strike at the Masereka transit centre the same day.

`ADJ_CASES_SECURITY = **+0.400 %**`; `ADJ_CASES_STRIKES = **+0.200 %**` (raised from +0.150).

### 3.8 Deaths: the community channel — **the truncation moved to North Kivu**

(`context_summary` 63, 70, 431; `npi_summary` 0)

* **`ADJ_COM_NKBACKLOG = +0.850 %` — new, and the week's dominant death-side truncation signal.**
  `context_summary` 70, verbatim: *"Burial completion continued to lag behind the alert volume in
  early December 2026 and a backlog accumulated in North Kivu … North Kivu carried out 66 of 68
  alerts on 1 December, 78 of 80 on 2 December **with 65 alerts carried over to the following day**,
  74 of 80 (92.5 %) on 3 December, 67 of 88 on 4 December — with two bodies reported neither secured
  nor swabbed at Kyondo and Mabalako — and 80 of 88 on 5 December **with 87 alerts again carried
  over to the next day**."* Eighty-seven alerts carried over on the anchor day is roughly a **full
  day's alert volume** left unprocessed in the province that supplies 56.6 % of the week's cases. A
  death alert that has not been processed cannot yet be a confirmed death, so this is a direct
  right-truncation statement at the observation edge — the same mechanism the previous run priced in
  Ituri, relocated.
* **`ADJ_COM_DEATHALERTS` — right last week, and it cleared.** National death alerts in the cascade:
  EW48 Mon–Sat **160, 165, 160, 177, 207, 108** (and **56** on the Sunday anchor day) → EW49
  **160, 159, 170, 179, 170, 154**, mean **165.3**, with **154 on the anchor day**. The edge collapse
  did not recur. Unwound 0.550 → target 0.000 at `UNWIND_FLOOR`: **+0.138 %**.
* **`ADJ_COM_SWABCOLLAPSE` — right last week, and it cleared.** Ituri: 30 November **65 of 75 swabs
  performed**, 16 bodies swabbed and secured; 2 December 11 swab failures of 92 alerts (12 %);
  3 December 19 failures of 76 (23 %); 5 December 13 failures of 70 (19 %). Against EW48's **42, 9,
  17, 5** bodies swabbed, this is a complete recovery to the province's long-run failure band
  (19–28 % through October and November). Unwound 0.700 → target 0.200 at `UNWIND_FLOOR`:
  **+0.325 %**.
* **`ADJ_COM_BURIAL = −0.756 %`.** Ituri safe-burial completion, EW48 four days [61.4, 64.9, 69.0,
  72.8] mean **67.03 %** → EW49 six days [60/85, 43/60, 74/92, 47/76, 54/63, 45/70] mean
  **72.42 %**, **+5.39 pp**. `−0.28 × 5.39 × BURIAL_DAMP (0.50)`.
* **`ADJ_COM_ITURIPENDING`** — Ituri received and tested its whole day's intake on 30 Nov, 1, 2, 4
  and 5 December (223/223, 221/221, 292/292, 217/217, 253/253). Unwound 0.300 → 0.000:
  **+0.075 %**.
* **`ADJ_COM_SECURITY = +0.300 %`** (raised from +0.100): the Aero Matari refusal on the anchor day,
  seven bodies moved without immediate swabbing on 3 December, one swab outstanding on 4 December.
* **`ADJ_COM_BASUELE = +0.150 %`**: `context_summary` 431, 4 December — *"the single death alert
  recorded in the province (Koteli health zone) gave rise to no safe and dignified burial and to no
  swab, explicitly attributing the failure to a weak community engagement and a weak upward
  reporting of alerts"*.
* **`ADJ_COM_TSHOPO = −0.100 %`** (from −0.300): the province collected all 14 of its samples on
  5 December, but on **4 December only two of its 19 validated suspected cases were sampled (11 %)
  and no swab at all was taken from the reported death alerts**.
* **`ADJ_COM_NK_RECOVERY = −0.200 %`** (from −0.450): North Kivu's swabbing itself is strong
  (69 of 77 bodies on 30 November), but the credit is largely superseded by the carry-over backlog.
* **Community share of confirmed deaths**, Mon–Sat against Mon–Sat: EW48 **143/224 = 63.8 %** →
  EW49 **158/250 = 63.2 %**, **−0.6 pp**. `w_com` is shifted bodily **−0.006** to
  **U(0.529, 0.639)**, mid **0.584**.

### 3.9 Deaths: the intra-CTE channel

(`context_summary` 62, 194, 230, 277, 371, 406)

* `ADJ_CTE_OCCUPANCY = **−0.350 %**`: pressure eased further. Ituri **33 % (30 Nov), 34 % (1 Dec),
  29 % (5 Dec)** against 34–36 % in EW48; Haut-Uélé **43 → 41 → 38 → 15 %** over 1–5 December;
  Tshopo **36.1 → 11.4 %**.
* `ADJ_CTE_CENSUS = 0.12 × (−3.13) × 0.60 = **−0.225 %**`.
* `ADJ_CTE_RECONCILE = **+0.188 %**`: the 25 November non-reconciliation did **not** recur, but on
  the anchor day North Kivu's ambulance data were 63 % complete and Ituri's case-management
  reporting covered 27 of 28 sites. Unwound 0.300 → target 0.150.
* `ADJ_CTE_NORDUBANGI = **+0.050 %**`: INSP states explicitly that *"the over-occupancy reported in
  mid-November has not recurred"* — 25 % occupancy on 3 December, nine suspected cases for 37 beds
  on 5 December. Unwound 0.200 → 0.000.
* `ADJ_CTE_STRIKE = **+0.200 %**`; `ADJ_CTE_STOCKOUT = **+0.100 %**` (nutrient gaps named in several
  Haut-Uélé health zones on 1 and 5 December; five Makeke patients unfed on 2 December; Haut-Uélé's
  Ervebo stock at zero on 5 December before resupply).
* `ADJ_CTE_UNAUTHEXIT = **+0.150 %**` — **new**: `context_summary` 230, 3 December — *"of the day's
  23 exits from isolation 18 were unauthorised departures after clinical improvement at Bondo and
  Dakwa, against only five discharges as non-cases after laboratory analysis"*, with 17 unauthorised
  exits on 30 November. A patient who leaves isolation before status is known postpones, and
  sometimes defeats, the ascertainment of an in-facility outcome.

### 3.10 The batch channel: the running-median bound

The **Nowcast-It running-median rule** (Tariq et al. 2025, §9 ref 1: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 27–29 November as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW49 | 60, 58, 66, 67, 51, **90** | 0, 0, 8, 7, 0, **24** | **39 / 392 = 0.099** |
| deaths EW49 | 40, 40, 47, 49, 31, 43 | 9, 9, 7, 9, 0, 0 | **34 / 250 = 0.136** |

Both bounds rose (cases 0.088 → 0.099, deaths 0.112 → 0.136). The case bound is dominated by a
single day: **5 December, 90 confirmations, +76.5 % on the previous day, national positivity
20.3 %, Ituri 43 cases against 15 the day before at 26.9 % positivity on 108 new samples**. That is
a lumpy-arrival signature and is why `q_cases` is raised **+0.3 %**. On the death side the bound
rises on four mid-week excesses rather than one spike, consistent with the report-date death-to-case
ratio jump of §3.1, and `q_deaths` is raised **+0.4 %**. As in every week since July, the rule
remains **blind to the real death batch**, because the +314 was withdrawn before it settled.

### 3.11 The three reconciliation axes

| day | SitRep | new cases | new deaths | community | intra-CTE | analysed | received | pos % |
|---|---|---|---|---|---|---|---|---|
| Mon 30 Nov | N°200 | 60 | 40 | 26 | 14 | 514 | 520 | 12.4 |
| Tue 1 Dec | N°201 | 58 | 40 | 25 | 15 | 543 | 545 | 10.7 |
| Wed 2 Dec | N°202 | 66 | 47 | 27 | 20 | 567 | 653 | 11.6 |
| Thu 3 Dec | N°203 | 67 | 49 | 30 | 19 | 491 | 595 | 13.6 |
| Fri 4 Dec | N°204 | 51 | 31 | 20 | 11 | 631 | 547 | 8.1 |
| Sat 5 Dec | N°205 | 90 | 43 | 30 | 13 | 443 | 585 | 20.3 |

1. **Community + intra-CTE = the day's confirmed deaths: 6 of 6.** Asserted.
2. **Printed national positivity reconciles with the day's confirmations: 5 of 6** — the failure is
   30 November (§3.6).
3. **Series increment = narrative new count: 6 of 6 on cases AND 6 of 6 on deaths.** The provincial
   breakdown also sums to the day's total on all six days.

### 3.12 What the permitted evidence does **not** let me assess

* **Still no reporting triangle and no onset-date curve *by delay*.** The delay PMF remains
  *specified* parametrically, not estimated.
* **No new WHO measurement.** The anchor (median 5 d, p90 14 d) was computed on data to
  **15 November — 20 days before the anchor day** — and there is no situation report 28 in the
  repository. This is the single largest unpriced risk of the run; §8's `m_od` rows bracket it.
* **No death-to-report delay is published**, for either death channel.
* **No turnaround-time series.** §3.2 is a proxy and the cap is a cap, not a correction.
* **The sample totals cannot be decomposed** into new / control / post-mortem on most days, and the
  printed national positivity failed to reconcile on 30 November on either denominator.
* **Whether the North Kivu pending pool of 2–3 December is a laboratory backlog or a transport
  artefact is not determinable**: INSP reports counts, not reasons.
* **`w_od` rests on one four-and-a-half-month-old coverage figure, two stale cross-checks and one
  in-week route measured on only the two days that carry specimen-origin counts.**
* **Whether the +314 ever re-enters is unknown** 37 days on. If it never does, that mass is
  never-reported (the other task) and `q_deaths` is too high.
* **THE HOLIDAY CHANNEL HAS NO IN-OUTBREAK EVIDENCE AT ALL.** This outbreak began in May 2026 and
  has never yet passed an end-of-year period, so `HOLIDAY_DEFER_PROB` is a **pure prior**, informed
  only by the general literature of §9 refs 14–15. It is given a wide band and the whole channel is
  switched off and doubled in the sensitivity grid.
* **Strike, security, supply and payment-arrears effects cannot be separated** from one another.
* **Never-reported is out of scope here**, and EW49 supplies fresh examples: the Aero Matari body
  never sampled, seven bodies moved without swabbing, Bas-Uele's community deaths never alerted,
  18 unauthorised exits from isolation in one day.
* **No public coherence check was fetched**: the run parameters forbid taking any current-outbreak
  figure from the web, so the ECDC and WHO figure pages used by earlier runs were deliberately not
  consulted. That is a stated cost of the instruction, not an oversight.
* **The Sunday of the cohort week is unobserved**, so the implied counts of §6 carry a completion
  draw. The published fractions do not.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the WHO onset-to-report measurement of §2.2, (b) the in-repo pipeline
evidence of §2–§3 and (c) published EVD and nowcasting benchmarks (§9), then propagated by Monte
Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 30 Nov … 6 = Sun 6 Dec,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
   cases  : w_od     * Lognormal(m_od,  s_od)     <- WHO-anchored, ONSET-DATED
          + (1-w_od) * Lognormal(m_pm,  s_pm)     <- NON-ONSET-DATED / POST-MORTEM
   deaths : w_com    * Lognormal(m_com, s_com)
          + (1-w_com)* Lognormal(m_cte, s_cte)
```

The nominal arrival day is `T = j + D`. Present in EW49's own report iff `T <= 6`; present by the
end of horizon week `+k` iff `T <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(T <= 6)
l_k =     P(T <= 6+7k) - P(T <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(T <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(T ≤ x) = (1/7) Σ_{j=0..6} F_D(x−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261208**. The normal CDF uses the
Abramowitz & Stegun 7.1.26 rational approximation (absolute error < 1.5 × 10⁻⁷, far below the third
decimal place written out). The script asserts both identities and the pointwise monotonicity on
**every draw**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.362, 6.542)** mid **5.45** | U(0.70, 1.00) | U(0.0479, 0.1529) | U(56, 136) | `w_od` **U(0.62, 0.74)** |
| **DRC cases — post-mortem** | **U(11.895, 16.851)** mid **14.37** | U(0.60, 0.95) | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | **U(9.225, 14.356)** mid **11.79** | U(0.96, 1.50) | U(0.0821, 0.2277) | (same) | `w_com` **U(0.529, 0.639)** |
| **DRC deaths — intra-CTE** | **U(6.871, 9.736)** mid **8.30** | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally). The **base** bands, before this week's week-on-week adjustments, are unchanged from the
2026-12-01 run: `m_od ∈ 5.0 × U(0.88, 1.32)`, `m_pm ∈ U(12.0, 17.0)`, `m_com ∈ U(9.046, 14.077)`,
`m_cte ∈ U(6.782, 9.610)`. The net adjustments of §4.2 are applied **to the base**, not compounded
on last week's bands — each week's `ADJ_*` set is a complete re-statement of the deviation from
baseline, which is why "unwinds" appear explicitly.

`b_h` is re-anchored to **U(56, 136)** on the observed overdue interval 22 Jul → 5 Dec = 136 days,
with the 29 October batch still unsettled at 37 days. `s_com` stays at **U(0.96, 1.50)**: the
community channel is still sharply bimodal across provinces, but the poles have swapped (North Kivu
with 87 alerts queued against Ituri back at its normal swab-failure rate).

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-12-08_nowcast_delay_model.py`, and
the script prints each contribution separately.

**DRC cases, net −0.874 %** (sixteen channels, eight lengthening, eight shortening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_LAB` | **−1.016 %** | expansion signature, −0.392 × min(6.91, 8.0) × `LAB_WEIGHT` 0.50 × `LAB_FLIPFLOP_DAMP` 0.75 (§3.2) |
| `ADJ_CASES_DYNBIAS` | **−0.963 %** | cases −9.26 % w/w Mon–Sat (§3.1) |
| `ADJ_CASES_NKRING` | **−0.445 %** | North Kivu rings +12.5 pp and households +14.4 pp, damped 0.33 (§3.4) |
| `ADJ_CASES_CFU` | **−0.299 %** | follow-up +2.13 pp on a base that fell 28 %, damped 0.70 × 0.50 (§3.4) |
| `ADJ_CASES_ALERTVOL` | **−0.250 %** | national alerts +22.3 %, seven provinces on five of six days (§3.4) |
| `ADJ_CASES_ISOQUEUE` | **−0.169 %** | unclassified-suspect stock −3.13 %, damped 0.60 (§3.4) |
| `ADJ_CASES_TRANSFER` | **−0.106 %** | −0.16 %/pp × (+0.66 pp) in the 24-h isolation/transfer share (§3.4) |
| `ADJ_CASES_RING` | **−0.082 %** | Ituri ring opening 77.1 → 78.3 %, damped 0.70 (§3.4) |
| `ADJ_CASES_PENDING` | **+0.630 %** | 0.1034 × 6.10 % pending share; pool moved to North Kivu, clean on the anchor day (§3.3) |
| `ADJ_CASES_PMASCERT` | **+0.450 %** | post-mortem positivity 2.1–3.3× new-sample positivity on all six days (§3.5) |
| `ADJ_CASES_SECURITY` | **+0.400 %** | Aero Matari access refusal; Ngongolio sabotage; Rungu incursion; Ango incursion; Tshopo arrests (§3.7) |
| `ADJ_CASES_CONTACTBASE` | **+0.350 %** | contact register 39 496 → 28 319 (−28 %) in four days, Ituri −62 % (§3.4) |
| `ADJ_CASES_PROVREPORT` | **+0.237 %** | NK ambulance data 63 % complete and Kasenyi unreachable on the anchor day; 30 Nov positivity does not reconcile (§3.6) |
| `ADJ_CASES_STRIKES` | **+0.200 %** | Sept–Oct bonuses unpaid, "general demotivation" (5 Dec); Masereka strike (§3.7) |
| `ADJ_CASES_NETWORK` | **+0.100 %** | lack of airtime and internet packages at points of control, 5 Dec (§3.6) |
| `ADJ_CASES_LABSECURITY` | **+0.088 %** | Nizi and Lita suspensions did not recur; unwound at `UNWIND_FLOOR` (§3.3) |
| `q_cases` | **+0.3 %** → U(0.0479, 0.1529) | the 5 December spike (90 cases, +76.5 %, 20.3 % positivity); running-median bound 0.088 → 0.099 (§3.10) |
| `b_h` | **U(56, 136)** | overdue interval 22 Jul → 5 Dec; second batch unsettled at 37 days |

**DRC deaths, community, net +1.982 %**: `ADJ_COM_DYNBIAS` **+1.200 %** (capped),
`ADJ_COM_NKBACKLOG` **+0.850 %**, `ADJ_COM_SWABCOLLAPSE` **+0.325 %**, `ADJ_COM_SECURITY`
**+0.300 %**, `ADJ_COM_BASUELE` **+0.150 %**, `ADJ_COM_DEATHALERTS` **+0.138 %**,
`ADJ_COM_ITURIPENDING` **+0.075 %**; against `ADJ_COM_BURIAL` **−0.756 %**, `ADJ_COM_NK_RECOVERY`
**−0.200 %** and `ADJ_COM_TSHOPO` **−0.100 %** (all §3.8).

**DRC deaths, intra-CTE, net +1.312 %**: `ADJ_CTE_DYNBIAS` **+1.200 %**, `ADJ_CTE_STRIKE`
**+0.200 %**, `ADJ_CTE_RECONCILE` **+0.188 %**, `ADJ_CTE_UNAUTHEXIT` **+0.150 %**,
`ADJ_CTE_STOCKOUT` **+0.100 %**, `ADJ_CTE_NORDUBANGI` **+0.050 %**; against `ADJ_CTE_OCCUPANCY`
**−0.350 %** and `ADJ_CTE_CENSUS` **−0.225 %** (§3.9).

**`w_od`** shifted **−0.08** from base: `0.76 + 0.5 × (0.61 − 0.76) = 0.685` (§2.3).
**`w_com`** shifted **−0.006** on the Mon–Sat community share (63.8 → 63.2 %).
**`q_deaths`** raised **+0.4 %** — the sixth decaying raise after +8.0, +5.5, +2.5, +1.0, +0.5
(§2.4), supported by the death-side running-median bound rising 0.112 → 0.136.

**New rules this run.** `LAB_FLIPFLOP_DAMP = 0.75` (two consecutive direction reversals, §3.2);
`CFU_BASE_ARTEFACT_DAMP = 0.50` (follow-up denominator moving >15 % against the rate, §3.4);
`RING_DAMP` raised 0.50 → 0.70 (six of seven cohort days carry an Ituri ring count);
`PENDING_PER_PP = 0.1034` (the pending adjustment becomes a formula on the measured week share);
`UNWIND_FLOOR = 0.75` carried forward from the 2026-12-01 run and binding on **seven** channels.

### 4.3 The holiday-deferral channel — **new this run**

Horizon +3 is the week ending **27 December** and horizon +4 the week ending **3 January**: for the
first time in the run series, a public-holiday period falls inside the forecast window. The channel
is a deferral applied to the nominal arrival day `T`:

```
HOLIDAY_WINDOW      = days 24 .. 35 from Mon 30 Nov  =  24 December 2026 .. 4 January 2027
HOLIDAY_DEFER_PROB  ~ U(0.08, 0.30)        mid 0.19
HOLIDAY_EXTRA_DELAY ~ U(5, 14) days

a report whose nominal arrival falls inside the window is, with probability HOLIDAY_DEFER_PROB,
pushed out by HOLIDAY_EXTRA_DELAY days.
```

**Why this shape.** (a) The window opens on day 24, and horizon +2 closes on day 20, so the channel
**cannot touch `u0`, `l_1` or `l_2`** — it can only move mass out of `l_3` and `l_4` into `s_4`.
That is exactly "shift and fatten the tail", and it leaves the headline untouched, which is the
honest treatment of a parameter with no in-outbreak evidence. (b) Since `HOLIDAY_EXTRA_DELAY ≥ 5`
days and the `+3` week ends only three days after the window opens, **none** of the mass deferred
from 24–27 December can still arrive by 27 December; the script uses that closed form rather than
simulating it. (c) The band is **modest** because INSP has published a daily SitRep on every Sunday
of this outbreak, including the anchor Sundays of previous runs, so the national publication cadence
itself is not weekend- or holiday-driven; what does slow is the confirmation chain, the provincial
upward transmission and the data-management/harmonisation work, all of which are staffed by people
who take the end-of-year break and are already losing front-line staff to unpaid September–October
bonuses (§3.7).

**Why a channel at all.** Altmejd, Rocklöv & Wallin (§9 ref 15, verbatim) report that reporting
delays *"exhibit a weekday and holiday pattern that need to be accounted for to draw conclusions
from the data"* and add *"these extra parameters are created to account for the under-reporting that
occurs during weekend and holidays"*. The US CDC nowcasting explainer (§9 ref 14, verbatim) lists
among the things a nowcast must adjust for *"day of week and holiday effects, and differences in
reporting between population groups or health facilities"*.

Effect on the published numbers (§8 grid): **`s4` cases 0.130 → 0.143 (+0.013)**, **deaths
0.231 → 0.247 (+0.016)**, `u0` unchanged to three decimals on both metrics. Switching the channel
off and doubling it are both in the grid.

### 4.4 Published medians

The median of a difference is not the difference of medians, so the `still_unreported` rows are
shifted bodily by the offset between their raw Monte Carlo median and the target built from the
**rounded** published `u0` and `l_k` medians. This makes the identities exact **in the written
file** while preserving the Monte Carlo interval widths; the cross-row ordering
(`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within each row
after that. The shifts this run (printed by the script) are **cases +0.0011, +0.0019, +0.0018,
+0.0027** and **deaths +0.0014, +0.0020, +0.0030, +0.0035** for k = 1…4. The **raw** Monte Carlo
medians of `still_unreported_+4` are **0.1433** (cases) and **0.2475** (deaths) against the
published **0.146** and **0.251**, so neither tail value is an artefact of the rounding shift.

### 4.5 Level check against the benchmarks (script output)

| block | channel means | routine mixture | full mixture | 2026-12-01 run |
|---|---|---|---|---|
| DRC cases | 7.82 d (onset-dated) / 19.41 d (post-mortem) | **11.53 d** | **15.49 d** | 11.73 / 15.41 |
| DRC deaths | 25.12 d (community) / 11.26 d (intra-CTE) | **19.35 d** | **24.26 d** | 20.58 / 24.81 |

* **(a) WHO, this outbreak** (the anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **7.82 d** —
  **+13 %**, down from +19 % last week because the case-side net adjustment turned negative. Park et
  al. put the understatement at *"up to 50 %"* for a **fast-growing** epidemic; this one is now
  **falling** −9.3 % week on week on the case side, so the allowance belongs at the **low** end of
  that range, which is where it has moved.
* **(b) epiforecasts.io** (§9 ref 10; **re-fetched 2026-12-08 and unchanged**, data to 6 Sep 2026):
  onset-to-report Gamma implied mean ≈ **4 d**, onset-to-death (two convolved Gammas) implied mean
  ≈ **13 d**, onset-to-**notification** implied mean ≈ **20 d**, which that analysis deliberately
  does not use. The modelled post-mortem channel's mean is **19.41 d** and sits essentially on that
  notification anchor.
* **(c) Chowell et al.** (§9 ref 5): mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North
  Kivu 2018–19. The comparable quantity is the case **routine** mean, here **11.53 d** — within the
  published confidence interval, and the closest agreement of the run series.
* **(d)** The excess of the full mixture mean (15.49 d) over all of these is the lumpy channel,
  pinned to a route **observed to run 99 days and now 37 days unsettled on its second instance**.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.835** (0.793 – 0.870) | 0.388 | 0.180 | 0.081 | 0.040 | **0.146** (0.102 – 0.191) |
| **deaths** | **0.887** (0.854 – 0.918) | 0.316 | 0.181 | 0.089 | 0.050 | **0.251** (0.191 – 0.311) |

`still_unreported` medians: cases **0.447 / 0.267 / 0.186 / 0.146**; deaths **0.571 / 0.390 /
0.301 / 0.251**.

**How to read it.** About **83.5 %** of EW49's eventually-reported cases and **88.7 %** of its
eventually-reported deaths were missing from the report covering the week ending 6 December. Cases
backfill fast: **46 %** of the missing case mass arrives in week +1 alone and **83 %** within four
weeks, leaving **14.6 %** of the cohort arriving later than +4. Deaths backfill markedly more
slowly: **36 %** of the missing death mass arrives in +1 and **72 %** within four weeks, leaving
**25.1 %** arriving later than +4 — a tail **72 % fatter** than the case one, and the direct
expression of the harmonisation channel of §2.4, North Kivu's carried-over burial-alert backlog and
the longer community-death ascertainment chain.

**Identity check on the published medians** (exact by construction, §4.4):
cases 0.388 + 0.180 + 0.081 + 0.040 + 0.146 = **0.835** = `u0`;
deaths 0.316 + 0.181 + 0.089 + 0.050 + 0.251 = **0.887** = `u0`.
And `s_k = u0 − Σ_{j≤k} l_j` row by row: cases 0.835 − 0.388 = 0.447 ✓, 0.447 − 0.180 = 0.267 ✓,
0.267 − 0.081 = 0.186 ✓, 0.186 − 0.040 = 0.146 ✓; deaths 0.887 − 0.316 = 0.571 ✓,
0.571 − 0.181 = 0.390 ✓, 0.390 − 0.089 = 0.301 ✓, 0.301 − 0.050 = 0.251 ✓.

**Change versus 2026-12-01:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.837 → **0.835** (−0.002) | 0.131 → **0.146** (+0.015) | 0.1284 → 0.1433 (+0.015) |
| deaths | 0.886 → **0.887** (+0.001) | 0.231 → **0.251** (+0.020) | 0.2286 → 0.2475 (+0.019) |

The headlines are flat and the tails are fatter. §8 decomposes it: running this week's data through
the **2026-12-01 parameter set entire** (including the holiday channel switched off) reproduces
**0.837 / 0.128** on cases and **0.885 / 0.228** on deaths, i.e. the harness is stable and
reproduces last week's published numbers. Of this week's tail move, the **holiday channel is worth
+0.013 (cases) and +0.016 (deaths)** and the rest is `b_h` re-anchoring and the `q` raises. On the
headline, the whole of this week's pipeline evidence nets to **+0.002** on cases and **−0.003** on
deaths — a genuine wash, not inertia.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks. Under
week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`.

**EW49 is NOT complete — Sunday 6 December is unpublished — so `R_W` needs the completion rule
back, for one day.** The observed Sunday share of six full weeks is 18.9, 13.8, 15.3, 12.7, 14.3 and
10.0 % on cases and 16.1, 9.6, 13.6, 10.5, 9.2 and 10.4 % on deaths, so the draws are
`U(0.100, 0.190)` and `U(0.090, 0.165)`:

```
cases  R_W = 392 / (1 - 0.145) = 458          deaths R_W = 250 / (1 - 0.128) = 287
```

`G` is re-centred to **1.00 on [0.90, 1.08]** and — the change that matters — is **no longer assumed
common to the two metrics**, because the realised Mon–Sat ratios were 0.907 (cases) and 1.116
(deaths). The table below is therefore read metric by metric.

| | G = 0.90 | **G = 1.00** | G = 1.08 |
|---|---|---|---|
| cases: eventually-reported EW49 cohort | 366 | **458** | 528 |
| — in EW49's own report | 60 | **76** | 87 |
| — arriving late, +1…+4 | 253 | **316** | 364 |
| — arriving later than +4 | 54 | **67** | 77 |
| deaths: eventually-reported EW49 cohort | 215 | **287** | 344 |
| — in EW49's own report | 24 | **32** | 39 |
| — arriving late, +1…+4 | 137 | **182** | 219 |
| — arriving later than +4 | 54 | **72** | 86 |

**The usual degeneracy applies, and it bites harder this week.** At `G = 1` the bracket collapses to
1 for both metrics, so the implied cohort CFR there is identically the completed week's own
report-date ratio, **287/458 = 62.5 %** — far above the series' crude cumulative CFR of **49.6 %**
(6 332 / 12 758) and above EW48's 52.1 %. That gap is a **restatement of the §3.1 divergence**, not
an epidemiological finding: in a report-date series that never revises, deaths arriving faster than
cases is what death backfill looks like. It is a reason to trust the **long death tail** and to
distrust any attempt to read a cohort CFR off this table. **None of this feeds the published
fractions**, and nor does the completion draw.

---

## 7. Comparison with the 2026-12-01 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-12-01_full.csv` and
`reasoning/2026-12-01_future-underreporting-full.md`, and is scored inside the script. Published
then: cases `u0` 0.837 / `s4` 0.131; deaths `u0` 0.886 / `s4` 0.231.

**What can and cannot be scored.** The published series is a report-date cumulative that **never
revises** — asserted in the script and confirmed independently by diffing five previous data-sync
commits (§2.1) — so occurrence-date backfill for EW48 is invisible in it **by construction** and the
published fractions themselves remain unscorable. What *is* scorable: the completion rule, the
growth interval, each judgement call against the next week's evidence, and the pipeline diagnoses.
On each:

1. **Completion rule — NOT EXERCISED.** EW48 was fully observed, so the rule was retired. It
   returns here for one day and is confined to §6.
2. **Growth interval 1.03 on [0.90, 1.16] — MIXED, AND THE ASSUMPTION BEHIND IT FAILED.** The
   realised Mon–Sat ratios are **0.907 (cases)** and **1.116 (deaths)**: the death ratio is inside
   the interval, the case ratio is **below its lower edge**. The deeper failure is that the
   interval was a *single* `G` for both metrics. → re-centred to **1.00 on [0.90, 1.08]** and, more
   importantly, **read metric by metric** from here on; the dynamical-bias term is now computed
   separately for cases (−0.963 %) and deaths (+1.200 %) and points in opposite directions.
3. **`ADJ_CASES_PENDING` +0.90 % — HELD IN KIND, HALVED IN SIZE, AND MADE A FORMULA.** The pool is
   genuinely still open (86 and 102 samples untested in North Kivu on 2–3 December) but the week
   share fell 8.70 → 6.09 % and the **anchor day is clean** (NK 3 of 294, Ituri 0 of 253). Rather
   than hand-setting a level again, the adjustment is now `PENDING_PER_PP × share`, calibrated so
   that last week's share would reproduce last week's value. This removes one judgement call.
4. **`ADJ_CASES_LAB` +1.568 % ("the contraction signature") — WRONG IN DIRECTION FOR EW49, and the
   indicator has now flipped in two consecutive weeks.** Tests per confirmed case rose **+6.91 %**
   on received samples. → **`LAB_FLIPFLOP_DAMP = 0.75`**, applied on top of the direction-run reset
   of `LAB_WEIGHT` to 0.50. The CDC nowcasting explainer (§9 ref 14) states the general case:
   *"delays can vary over time and between locations"*.
5. **`ADJ_COM_DEATHALERTS` +0.55 % — RIGHT, AND IT CLEARED.** The call was that the 28–29 November
   collapse in death alerts (108 then 56) made the cohort's last two days the most incomplete of the
   week. Alerts ran **154–179 every day** of EW49, **154 on the anchor day**. Unwound at
   `UNWIND_FLOOR`.
6. **`ADJ_COM_SWABCOLLAPSE` +0.70 %, made Ituri-specific — RIGHT, AND IT CLEARED.** Ituri performed
   **65 of 75 swabs on 30 November** and ran 11–23 % failure rates, its long-run band. Making the
   channel province-specific last week was the right call: **the signal did not disappear, it
   moved**, and the province-specific framing let the model follow it to North Kivu's **87 burial
   alerts carried over on the anchor day** rather than discard it. → `ADJ_COM_NKBACKLOG +0.85 %`.
7. **`UNWIND_FLOOR = 0.75` — VINDICATED AND LOAD-BEARING.** Seven channels unwind this week
   (`LABSECURITY`, `PROVREPORT`, `DEATHALERTS`, `SWABCOLLAPSE`, `ITURIPENDING`, `RECONCILE`,
   `NORDUBANGI`). Taking them at 0.75 rather than in full — i.e. retaining `0.25 × (prior − target)`
   on each — keeps **+0.125 %** of lengthening in the case set, **+0.338 %** in the community death
   set and **+0.088 %** in the intra-CTE set that a full unwind would have discarded. Given that
   last week's full unwind of `ADJ_CASES_PENDING` was contradicted within five days, retaining a
   quarter is the cheap insurance the rule was designed to be.
8. **`q_deaths` / the harmonisation — VINDICATED A SIXTH TIME.** The +314 has not re-entered in
   **37 days**; the EW49 death chain is smooth and the printed CFR rises steadily 49.3 → 49.6 % with
   no step. But the **493** unallocated Ituri deaths were **not** re-confirmed inside the cohort week
   (`context_summary` 67 still ends 20 November), so the decaying raise is cut to **+0.4 %**.
9. **Its `w_od` shift down (−0.04) — HELD AND EXTENDED.** The in-week route now reads **0.61**
   against 0.69 a week ago, and for the first time it **reconciles exactly** on one day
   (30 November: 13.9 + 16.2 = 30.1 implied against 30 confirmed) and gives the same post-mortem
   share, 54 %, on both days that carry specimen-origin counts. → shift **−0.08** from base.
10. **Its contact-register diagnosis — REVERSED IN SIGN.** Last week the register widened 16.3 % and
    was credited **−0.20 %** as "a wider net is a wider net". This week it collapsed 28 % in four
    days while the published rate rose, so the rate gain is an artefact (→ `CFU_BASE_ARTEFACT_DAMP`)
    and the narrower net is charged **+0.35 %**. The lesson is symmetric and was already half-learnt
    last week, when the run noted the base "swings ±25 % day to day".
11. **Tail drift.** `s4_cases` 0.117 → 0.131 → **0.146** (+0.015 this week) and `s4_deaths`
    0.231 → **0.251** (+0.020). Of those moves the **new holiday channel alone** is worth
    **+0.013** and **+0.016** (§8), the `b_h` re-anchoring +0.001 each, and the rest the `q` raises.
    It is the first run in which the tail moves mainly for a **calendar** reason rather than a
    pipeline one.

**Methodological changes of this run.** (a) **A holiday-deferral channel** for 24 December –
4 January (§4.3) — the direct answer to the question of whether the New Year period should shift the
tail: **yes, and only the tail**. (b) **`LAB_FLIPFLOP_DAMP = 0.75`** (item 4). (c)
**`CFU_BASE_ARTEFACT_DAMP = 0.50`** (item 10). (d) **`PENDING_PER_PP`**: the pending adjustment
becomes a formula on the measured week share (item 3). (e) **`RING_DAMP` 0.50 → 0.70** on much
better day coverage. (f) **Three new named channels** — `ADJ_CASES_ALERTVOL`, `ADJ_COM_NKBACKLOG`
and `ADJ_CTE_UNAUTHEXIT`. (g) **The dynamical-bias term is now computed per metric**, and the growth
interval is no longer shared (item 2). (h) **Growth is taken on a like-for-like Mon–Sat basis**, so
the published fractions are entirely free of the completion rule.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.834** | **0.143** |
| **2026-12-01 parameter set entire (isolates this week's evidence)** | **0.837 (+0.003)** | **0.128 (−0.015)** |
| **holiday channel OFF** | **0.834 (+0.000)** | **0.130 (−0.013)** |
| **holiday defer prob at 0.45 (severe)** | **0.834 (+0.000)** | **0.161 (+0.018)** |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.775 (−0.059)** | 0.097 (−0.046) |
| `w_od` held at the 2026-12-01 U(0.66, 0.78) | 0.827 (−0.007) | 0.137 (−0.006) |
| `w_od` at U(0.55, 0.67) (the in-week route taken literally) | **0.847 (+0.013)** | 0.153 (+0.010) |
| `m_od` at WHO's raw 5 d, no truncation allowance | **0.820 (−0.015)** | 0.140 (−0.003) |
| net case adjustment set to zero | 0.836 (+0.002) | 0.144 (+0.001) |
| `LAB_TPC_CAP` removed (raw received-based signal) | 0.834 (+0.000) | 0.143 (+0.000) |
| `LAB_FLIPFLOP_DAMP = 1.00` (the 2026-12-01 convention) | 0.834 (−0.001) | 0.143 (−0.000) |
| `s_od` held at U(0.70, 0.90) | 0.838 (+0.004) | 0.139 (−0.004) |
| cases `q` held at the 2026-12-01 band | 0.834 (−0.001) | 0.141 (−0.002) |
| `b_h` held at U(56, 130) | 0.834 (+0.000) | 0.142 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.834 (+0.000) | **0.110 (−0.033)** |
| **baseline (DRC deaths)** | **0.886** | **0.247** |
| **2026-12-01 parameter set entire** | **0.885 (−0.001)** | **0.228 (−0.019)** |
| **holiday channel OFF** | **0.886 (+0.000)** | **0.231 (−0.016)** |
| **holiday defer prob at 0.45 (severe)** | **0.886 (+0.000)** | **0.269 (+0.022)** |
| `ADJ_COM_NKBACKLOG` removed | 0.886 (−0.001) | 0.246 (−0.001) |
| **deaths `m_com` shortened 20 % (fast-swab reading)** | **0.868 (−0.018)** | **0.222 (−0.025)** |
| deaths `w_com` held at the 2026-12-01 U(0.535, 0.645) | 0.886 (−0.000) | 0.248 (+0.001) |
| deaths `s_com` held at U(0.96, 1.48) | 0.887 (+0.001) | 0.246 (−0.001) |
| net death adjustments set to zero | 0.884 (−0.003) | 0.244 (−0.003) |
| deaths `q` held at the 2026-12-01 band | 0.886 (−0.001) | 0.245 (−0.002) |
| deaths `b_h` held at U(56, 130) | 0.886 (+0.000) | 0.246 (−0.001) |
| deaths `b_h` at U(42, 46) | 0.886 (+0.000) | **0.196 (−0.051)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the published
medians by ≤ 0.004 — Monte Carlo noise plus the median-coherence shift of §4.4.)

Read:

* **The "2026-12-01 parameter set entire" rows remain the most informative in the grid.** They
  reproduce last week's published **0.837 / 0.128** (cases) and **0.885 / 0.228** (deaths) almost
  exactly, so the harness is stable and every move below is this week's choices.
* **The headline is almost entirely insensitive to this week's pipeline evidence.** Zeroing the
  whole net case adjustment moves `u0` by **+0.002**; zeroing both death adjustments moves it by
  **−0.003**; removing `ADJ_COM_NKBACKLOG` moves it by **−0.001**. This is an honest and slightly
  uncomfortable finding: at `u0 ≈ 0.84–0.89` the quantity is a saturating function of the delay
  level, and sub-percent changes in a median of 5–12 days barely register. **The channels matter for
  the shape and the tail, and for the narrative of where the pipeline is failing, far more than for
  the headline.**
* **The case headline is dominated by the composition parameter `w_od`**: pushing it to 1 takes `u0`
  to **0.775**, taking the in-week route literally takes it to **0.847**. That ±0.04 band is the
  honest width of this run's biggest judgement and is the row a reader should check first.
* **The holiday channel behaves exactly as designed**: `u0` unchanged to three decimals under every
  variant, `s4` moving **+0.013/+0.016** at the baseline band and **+0.031/+0.038** between "off"
  and "severe". If the reader rejects the holiday prior outright, subtract roughly 0.013 from the
  case tail and 0.016 from the death tail and add it back to `l_3` and `l_4`.
* **Horizon 0 is robust to the tail assumption while the +4 residual is not**: `b_h at U(42,46)`
  moves `u0` by 0.000 on both metrics and `s4` by −0.033 (cases) and −0.051 (deaths), about a
  quarter and a fifth of each.
* On the **death** side the single largest sensitivity remains the unresolvable tension of §3.12:
  reading the community channel as **20 % faster** moves `u0` to **0.868** and `s4` to **0.222**.

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-12-08** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method, and
none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>.
   Reverse-time-hazard nowcasting on right-truncated triangles; surges handled by "replacing the
   last data point … as the running median of the previous three data points" — the rule applied in
   §3.10. (Cited from previous runs' verified fetches; not re-fetched.)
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
   preprint <https://arxiv.org/pdf/2405.08841>. **Load-bearing in §2.2 and §3.1**, quoted verbatim:
   *"Not accounting for right truncation can lead to underestimating the mean delay"*; *"Park et al.
   found that ignoring right truncation for a fast-growing epidemic with relatively long delays
   could result in underestimation of the mean delay distribution by up to 50 %"*; and, for the
   dynamical-bias term, *"During the increasing phase of an epidemic, patients who were infected
   recently are overrepresented in the recent data, leading to underestimation of delay intervals.
   Conversely, when the epidemic is decreasing … leading to the overestimation of delay
   intervals."* **This run is the first in which the second half of that sentence binds**, on the
   case side.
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
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September 2026**,
    last updated 9 September 2026; **re-fetched 2026-12-08 and unchanged**). The anchor for the
    post-mortem channel: onset-to-report Gamma implied mean ≈ **4 days**, onset-to-death (two
    convolved Gammas) implied mean ≈ **13 days**, and an onset-to-**notification** delay of implied
    mean ≈ **20 days** which that analysis deliberately does not use. The page also states that a
    later situation report "can revise an earlier total up or down as suspects are reclassified and
    newly-reporting health zones are added" and that this revision process is **not modelled** — the
    mechanism this task estimates. **No current-outbreak count, case, death or date is taken from
    this page.**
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
    <https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html> (**re-fetched
    2026-12-08**). Methodological only, and load-bearing for §4.1, §4.3 and §7 items 4 and 7, quoted
    verbatim: *"To correct for this, a truncation distribution is included in the model, which
    adjusts results"*; *"However, trends are often not this straightforward, and delays can vary over
    time and between locations"*; and, newly load-bearing for the holiday channel, *"These include
    day of week and holiday effects, and differences in reporting between population groups or
    health facilities."*
15. **Altmejd A., Rocklöv J., Wallin J., "Nowcasting Covid-19 statistics reported with delay: a
    case-study of Sweden", arXiv:2006.06840 (submitted 11 June 2020)** —
    <https://arxiv.org/abs/2006.06840>, full text read at
    <https://ar5iv.labs.arxiv.org/html/2006.06840> (**fetched 2026-12-08; new citation this run**).
    Methodological only, and the direct basis for §4.3, quoted verbatim: *"the Swedish reporting lag
    follows a calendar pattern"*; delays *"exhibit a weekday and holiday pattern that need to be
    accounted for to draw conclusions from the data"*; and, on the modelling choice, *"These extra
    parameters are created to account for the under-reporting that occurs during weekend and
    holidays."*
16. **Wilsens P., Antonio K., Claeskens G., "Machine learning in an expectation-maximisation
    framework for nowcasting", arXiv:2512.07335 (submitted 8 December 2025)** —
    <https://arxiv.org/abs/2512.07335> (**fetched 2026-12-08**). Methodological only; surfaced as a
    current treatment of covariate-driven reporting probabilities including calendar effects. The
    abstract page does not itself contain a holiday statement, so ref 15 rather than this paper is
    the citation §4.3 relies on; it is listed for completeness of the search.

Two bounded web searches were run on **2026-12-08**:
`holiday effect reporting delay nowcasting surveillance Christmas New Year backlog right truncation`
and `nowcasting reporting delay "day of the week" holiday effect public holidays delay distribution
epidemiological surveillance model`, which together produced refs 14–16 and confirmed that **no
holiday-specific delay distribution has been published for any Ebola outbreak**, so §4.3's
parameters are a prior and are treated as one. A third search,
`Bundibugyo Ebola DRC 2026 nowcast reporting delay backfill right truncation estimate`, again
surfaced **no public nowcast, delay-distribution or right-truncation correction for this outbreak** —
only WHO AFRO, WHO DON and ECDC situation-report mirrors — and **no current-outbreak figure from any
search result is used**.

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
python3 reasoning/code/2026-12-08_nowcast_delay_model.py
```

(standard library + numpy; ~6 s) prints the full derivation — the series provenance and the derived
anchor and cohort week, the pipeline holes and the no-revision assertion, the narrative day table
and the three reconciliation axes, the weekly-increment / laboratory / pending-sample / front-end /
post-mortem / running-median / harmonisation / death-channel tables, the explicit list of what the
evidence cannot assess, every prior with its named per-signal contribution, the Monte Carlo
identities, the four-way level check, the sensitivity grid, the implied counts with the CFR
degeneracy warning, and the prior-run scoring — and writes the 18-row CSV.

Checks performed by the script and all passing (and re-verified independently after the run):

* **derivation, not assumption**: `anchor_date`, `current_week_ending`, the cohort days and the four
  horizon week endings are all computed from the series and the calendar; the script asserts
  `anchor 2026-12-05 = 12 758 / 6 332` against the runtime contract, that `current_week_ending` is a
  Sunday, and that the horizons are **2026-12-13 / 2026-12-20 / 2026-12-27 / 2027-01-03**;
* **three-axis reconciliation**: community + intra-CTE deaths equal the day's confirmed deaths on
  **6 of 6** days; series increments equal narrative new counts on **6 of 6** for cases and **6 of 6**
  for deaths; printed positivity reconciles with the day's confirmations on **5 of 6** (the 30 Nov
  failure is named and priced); the provincial breakdown sums to the day's total on **6 of 6**;
* **no-revision assertion**: 2026-10-30, 2026-10-31, 2026-11-07, 2026-11-14, 2026-11-20, 2026-11-22
  and 2026-11-29 are all unchanged since the previous run, and a **vintage diff across five
  data-sync commits** returns zero retrospective changes to any case or death value;
* **harmonisation arithmetic** `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted, and
  the cohort-week death chain printed to show the batch never re-entered;
* **week totals cross-checked against the series**: the narrative days sum to the Mon–Sat series
  increments 392 / 250 exactly;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.835, deaths 0.887);
* the holiday deferral is applied only to arrivals from day 24 onward, so `u0`, `l_1` and `l_2` are
  provably untouched by it, and the deferred CDF is forced monotone across the +3/+4 thresholds;
* 18 data rows, header **byte-identical** to `2026-12-01_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`;
* file re-read from disk after writing and re-validated independently of the script.
