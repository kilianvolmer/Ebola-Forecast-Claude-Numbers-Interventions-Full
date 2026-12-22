# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-12-22 (Tuesday) · **information cutoff** the repository as it stands on
2026-12-22 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-12-20 (epi week 51, Mon 14 Dec – Sun 20 Dec 2026)
**anchor_date** 2026-12-18 (Friday) · **anchor** 13 566 confirmed cases / 6 800 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-12-22_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-12-15 file; 3 717 bytes)
**Model code** `reasoning/code/2026-12-22_nowcast_delay_model.py`
(standard library + numpy; 120 000 parameter replicates, seed 20261222, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~10 s)
**Previous run scored against** `forecasts/future_underreporting/2026-12-15_full.csv` and
`reasoning/2026-12-15_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the published history is read from the repository and the previous run is scored
inside the script (§8 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 51: of the DRC cases and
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

**Epi week 51 is the week a documented strike ran through the middle of the pipeline, and the week
last week's central judgement was tested and held.** Seven points of control in Beni, Oicha and
Mabalako went on strike on **14 December** over more than three months of unpaid bonuses and were
still on strike on 19 December; the wider strike of response providers **paralysed
infection-prevention and safe-burial work in North Kivu** and was lifted only on **the evening of
17 December** (`context_summary` 371). Its fingerprints are all over the cohort week: national
contact follow-up **81.9 → 75.6 %** with North Kivu at **65.6 %** and Beni at **32 %** of its
contacts seen; North Kivu ring activation **7 of 63 (11.1 %)** on 16 December; the Beni *ville
morte* of 16 December with **seven ambulance calls unanswered**; and then the two largest case days
of the week — **73 and 71 confirmations on 18 and 19 December** — immediately after the lifting.
Second, the 2026-12-15 run's central call was that EW50's −23 % fall in community deaths was a
**throttle, not a decline**, and it corrected 121 → 135.0. That is a falsifiable prediction, and it
resolved **this week**: community deaths rebounded to **129** against a no-throttle prediction of
117.4 and a throttle prediction of 131.0 (§3b) — a **+1.5 %** error against **−9.0 %** — while the
North Kivu burial-alert queue grew to the **highest level of the run series** (mean 99.3, peak 110).
The channel was clearing EW50's backlog, not EW51's. Net: **cases `unreported_this_week` 0.834 →
0.839, tail `s4` 0.140 → 0.142; deaths 0.888 → 0.887, tail 0.244 → 0.246.** Both headlines move by
≤ 0.005 and both tails by ≤ 0.002, but the **shape** moves a lot: `l_1` falls 0.390 → **0.358**
(cases) and 0.318 → **0.287** (deaths) while `l_3` nearly doubles, because the holiday window has
marched another seven days earlier relative to the cohort and now sits **inside the `+1` week**
(§4.3, §8).

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°219 (reporting day 19 Dec) records 71 new confirmed cases and 43 confirmed deaths in Ituri and North Kivu; `context_summary` 129 / `spread_summary` 0 record 19 health zones at ≥ 42 days without a new confirmed case and transmission still active |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series, its provenance, and a NEW hole inside the cohort week

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-12-19** (211 dated rows). The script asserts the derived anchor.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-12-18** (Friday), **13 566 / 6 800**. The **2026-12-19 row
  exists but carries no cumulative case or death value** — only recoveries (3 849) and the
  isolation census (909). `data/processed/DRC_numerical_data_daily_metadata.json` shows why: the
  INSP fallback parser for SitRep N°219 picked up `71` and `43` from the report grid, which are the
  day's **new** counts, not cumulative ones, and the pipeline correctly refused them.
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-12-22 (a Tuesday) is **2026-12-20**, asserted to be a Sunday. The cohort is the seven days
  **Mon 14 Dec – Sun 20 Dec 2026 (epi week 51)**. The four horizon week endings are asserted to be
  **2026-12-27 / 2027-01-03 / 2027-01-10 / 2027-01-17**.
* **The cohort week is right-truncated in the DATA on two levels this run**, one more than usual:
  * **Sunday 20 December is not published at all** (no SitRep for that reporting day anywhere in
    the repository — the newest `report_history` entry across all four summary files is
    `date_report` 2026-12-20 carrying `file_name` **2026-12-19**_INSP_report.pdf, i.e. SitRep N°219
    for reporting day 19 December);
  * **Saturday 19 December is published only in the narrative.** `spread_summary` 0 carries SitRep
    N°219 in full — 71 new confirmed cases, 43 confirmed deaths (28 community, 15 in treatment
    centres), cumulative **13 637 / 6 843** — and that cumulative pair is exactly
    `13 566 + 71` and `6 800 + 43`, so the narrative extends the series by one day **consistently to
    the unit** while the series file itself stops at 18 December.
  * The completion rule is used **only** for the implied counts of §6; the published fractions take
    their week-on-week comparison from the **like-for-like Mon–Sat** pairing, which needs no
    completion.
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — a **seventh** consecutive week.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — an
    **eleventh** consecutive week.
  * **`2026-12-19` is new, and it is inside the cohort week** (see above).
  * The five series-published cohort days (14–18 Dec) carry both metrics with no blank cell.
* **The series never revises.** The script asserts that **every** value the previous run quoted is
  unchanged, *including its own anchor*: 2026-10-30 = 10 414 / 5 058, 2026-10-31 = 10 467 / 5 103,
  2026-11-07 = 10 920 / 5 323, 2026-11-14 = 11 376 / 5 568, 2026-11-20 = 11 762 / 5 775,
  2026-11-22 = 11 886 / 5 832, 2026-11-29 = 12 366 / 6 082, 2026-12-05 = 12 758 / 6 332,
  2026-12-06 = 12 840 / 6 384 and **2026-12-12 = 13 210 / 6 598**. In the file's whole published
  history the only change ever observed was a **blank cell being filled** (2026-10-30's death cell).
  This is structural and load-bearing for §7: *backfill can only ever appear as an addition to a
  **later** reporting week, never as a correction to the week it belongs to*, so occurrence-date
  backfill is invisible in this series by construction and the published fractions themselves
  remain unscorable.
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).

### 2.2 The WHO onset-to-report anchor — unchanged, and now **33 days stale**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**) is
still the only direct measurement of a delay in this outbreak:

> "… weeks 44 to 46 are still incomplete because of the delay between symptom onset and reporting,
> **whose median is five days and whose 90th percentile is 14 days**."

A lognormal with median 5.0 d and p90 14.0 d has `σ = ln(14/5)/1.2816 = 0.8034` and mean
`5 · exp(σ²/2) = 6.90 d`. A regex sweep of all four summary files for
`situation report (2[5-9]|3[0-9])` returns **only situation reports 25 and 27**; there is still
**no WHO external situation report 28** anywhere in the repository, so the anchor was computed on
data ending **33 days before the anchor day** and before every pipeline change measured below. Its
staleness is named in §3.12 as the single largest unpriced risk of this run.

The three reasons it cannot be adopted raw are unchanged (right truncation; measured on the
onset-dated subset only; DHIS2 "reporting" ≠ appearing in the INSP national cumulative), and the
band stays `m_od ∈ 5.0 × U(0.88, 1.32)` before this week's adjustment.

### 2.3 `w_od` — the in-week measurement closes again, on three more days

The composition weight `w_od` (share of the eventually-reported cohort travelling the fast,
onset-dated channel) became a **measurement** last run when Ituri's specimen-origin counts closed
against its confirmations on three days. It closes again, on the three days of EW51 that carry
counts (`npi_summary` 5 lab lines against `spread_summary` 1 confirmations):

| day | Ituri new-sample positives | Ituri post-mortem / death positives | sum | Ituri new confirmed cases |
|---|---|---|---|---|
| 14 Dec | 16 (of 93) | **11** (of 64) | **27** | **27** ✓ |
| 15 Dec | 5 | **10** | **15** | **15** ✓ |
| 19 Dec | 16 (of 95) | **9** (of 61) | **25** | **25** ✓ |

Repeat / re-sampling positives (12 on 14 Dec, 5 on 19 Dec) are **not** new confirmations on any of
the three days, so the identity "a confirmed case is either a new-sample positive or a post-mortem
positive" holds and the national post-mortem share can be read straight off the day table:

```
post-mortem share = community deaths / confirmed cases (Mon-Sat) = 129 / 359 = 35.93 %
W_OD_INWEEK = 1 - 0.3593 = 0.641        (EW50 route 0.648, measured the same way)
W_OD_SHIFT  = round(0.50 x (0.641 - 0.76), 2) = -0.06  ->  w_od ~ U(0.64, 0.76), mid 0.700
```

**No throttle correction is applied to the share this week**, because the community channel is not
suppressed — it is the channel that rebounded (§3b). The blend weight 0.50 against the 0.76 base is
unchanged for the fourth run.

**Caveat, named:** on 19 December INSP labels Ituri's third sample class *"virological follow-up"*
rather than *"deaths"*. The identity still closes on the counts (16 + 9 = 25), but the label is not
the same, and the positivity-ratio rows of §3.6 exclude that day on definitional grounds.

**North Kivu again does not reconcile the same way** — 14 Dec 25 + 14 = 39 against 38 confirmed;
15 Dec 19 + 8 = 27 against 30. The province is confirming cases from samples taken on earlier days.
That is itself a lag signal; it is priced in `ADJ_CASES_PROVREPORT`, not in `w_od`.

### 2.4 The Ituri/Tshopo reconciliation — **fourteen consecutive days announced, still not landed**

`context_summary` **445** records the harmonisation as under way on **every day from 6 to 19
December**, with the validation meeting still pending, and on 18 and 19 December it adds:

> "the Ituri health-zone table again carries **493 confirmed deaths as 'to be allocated'**, with no
> health zone of attribution, so the province's zonal series remains incomplete."

So the announced batch revision of the **death** series has neither landed nor been withdrawn after
two weeks. It is the basis for **holding** `q_deaths` and `ADJ_CTE_RECONCILE` rather than either
unwinding or escalating them (§4.1, §4.2). The 29 October Ituri +314 death batch is now **51 days**
unsettled and has not re-entered.

### 2.5 Qualitative summaries used

`data/context-summaries/context_summary.json` (**472** entries, 11 new this week),
`data/spread-summaries/spread_summary.json` (98), `data/npi-summaries/npi_summary.json` (**267**,
7 new). Entries used by index: ctx 18, 19, 28, 29, 37, 62, 70, 121, 129, 150, 156, 194, 204, 209,
215, 230, 237, 242, 261, 265, 341, 371, 379, 386, 388, 394, 395, 405, 414, 423, 431, 435, 441, 445,
**460–471** (the new ones); spread 0, 1, 2, 3, 8; npi 0, 3, 4, 5, 11, 24, 69, 70, 73, 74, 112, 113,
119, 132, 152, 182.

`pharma_summary.json` was read only far enough to establish that its recent content is
treatment-protocol and vaccination-logistics material, and was then **excluded from this analysis
entirely** under the safety boundary. Where a bed-occupancy or facility-availability share was
needed (§3.9), it was taken from `npi_summary` 11 and `context_summary` 62, which carry the
population-level occupancy figure without the protocol material.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — a quiet week at the metric level

| week ending | Δ cases | Δ deaths |
|---|---|---|
| 2026-11-08 | 458 | 228 |
| 2026-11-15 | 442 | 239 |
| 2026-11-22 | 454 | 239 |
| 2026-11-29 | 480 | 250 |
| 2026-12-06 | 474 | 302 |
| **2026-12-13 (EW50, now fully observed)** | **438** | **251** |

Like-for-like **Mon–Sat** (EW51's Saturday from SitRep N°219 via `spread_summary` 0):

```
EW50  370 cases / 214 deaths            EW51  359 cases / 208 deaths
cases   359/370 = 0.9703  (-2.97 %)     deaths  208/214 = 0.9720  (-2.80 %)
```

`ADJ_CASES_DYNBIAS = 0.104 × (−2.97) = −0.309 %` (Charniga et al. 2024: a *decreasing* epidemic
leads to *overestimation* of delay intervals, so a fall shortens the modelled delay; coefficient and
±1.20 % cap unchanged).

**Series-only cross-check, and the week's central ambiguity.** Taking only the five days the series
itself publishes gives **Mon–Fri cases 288/318 = 0.906** and **deaths 165/191 = 0.864** — far more
negative, because 18 and 19 December are the two largest days of the week. Which window is right
depends on whether the 18–19 December surge is **strike-release catch-up** (so the Mon–Sat window
is the honest one) or a **genuine rise** (so the Mon–Fri window understates). The Mon–Sat pairing is
used, as in every previous run; the Mon–Fri reading is carried in the sensitivity grid (§8: `u0`
−0.001).

### 3.2 The death channels **reverse** — and last week's throttle call is tested

`spread_summary` 0 publishes the community / intra-CTE split of confirmed deaths every day. Summing
Mon–Sat:

| | EW50 Mon–Sat | EW51 Mon–Sat | change |
|---|---|---|---|
| community deaths | 121 | **129** | **+6.61 %** |
| intra-CTE deaths | 93 | **79** | **−15.05 %** |
| confirmed deaths | 214 | **208** | −2.80 % |
| confirmed cases | 370 | **359** | −2.97 % |

Exactly the channel last week's run diagnosed as throttled is the one that rose. The throttle
indicator is therefore **negative** this week:

```
raw suppression = 1 - (community ratio / case ratio) = 1 - 1.0661/0.9703 = -9.88 %
ADJ_COM_THROTTLE = 0.040 x max(0, -9.88) x 0.55 = +0.000 %
```

**The test of the throttle reading.** Last week's run corrected EW50's community count 121 → 135.0.
Taking the case ratio as the common trend:

```
no-throttle reading predicts EW51 community = 121   x 0.9703 = 117.4   -> error -9.0 %
throttle    reading predicts EW51 community = 135.0 x 0.9703 = 131.0   -> error +1.5 %
OBSERVED                                                     = 129
```

The throttle reading is vindicated, so `THROTTLE_ATTRIB_DAMP = 0.55` is **kept as a rule** even
though its indicator is zero-clipped this week. And the rebound happened *while* the North Kivu
burial-alert queue reached the highest level of the run series (§3.8): the channel was clearing
EW50's backlog, not EW51's — which is precisely the mechanism this task estimates.

**The dynamical-bias rule, generalised and stated symmetrically (new this run).** A death channel's
dynamical-bias term is read off the **channel's own** report-date ratio only when that channel's
throughput indicators are stable within the week; a channel documented as **catching up** or as
**disrupted** has a delay-driven ratio, so the **metric-level** ratio is used instead.

* community: **catching up** (+6.6 % against a record queue) → metric-level ratio
* intra-CTE: **disrupted** (provider strike 14–17 Dec, Beni *ville morte* 16 Dec, escapes and
  refusals of transfer, seven unanswered ambulance calls) → metric-level ratio

```
ADJ_COM_DYNBIAS = ADJ_CTE_DYNBIAS = 0.104 x (-2.80) = -0.292 %
```

The alternative (each channel on its own ratio: community +0.688 %, intra-CTE −1.200 % at the cap)
is carried in the grid, where it moves `u0` by **0.000** and `s4` by **+0.001**.

### 3.3 Laboratory throughput — the capacity proxy **jumps**, and its cap binds

Both weeks are built on the **same** basis — the provincial received/analysed lines of
`npi_summary` 5 and `context_summary` 29:

| day | received | analysed | pending |
|---|---|---|---|
| 14 Dec | 529 | 498 | 31 |
| 15 Dec | 499 | 455 | 44 |
| 16 Dec | 641 | 633 | 8 |
| 17 Dec | 606 | 568 | 38 |
| 18 Dec | 777 | 750 | 27 |
| 19 Dec | 620 | 601 | 19 |
| **week** | **3 672** | **3 505** | **167** |
| EW50 Mon–Sat (same construction) | 3 256 | 3 164 | 92 |

```
tests per confirmed case, RECEIVED : 8.800 -> 10.228   (+16.23 %)
ADJ_CASES_LAB = -0.392 x 8.000 (CAPPED from +16.23) x LAB_WEIGHT 0.70 x FLIPFLOP 1.00 = -2.195 %
```

**The `LAB_TPC_CAP = 8.0 %` binds for the first time in the run series**, and this is the largest
single channel of the week. Three deliberate choices: `LAB_WEIGHT` is **held at 0.70** (the existing
rule raises it on a direction run of two; there is no rule for a third step, and holding is the
conservative option); `LAB_FLIPFLOP_DAMP` stays released (three expansions in a row, no reversal);
and **no new damp is invented to soften the cap**, because fitting a rule to the answer it produces
is exactly the failure mode these runs try to avoid. Instead the channel is **removed outright** in
the grid (§8: `u0` +0.004). The proxy's known weakness — that roughly a quarter to a third of the
published volume is repeat / virological-follow-up sampling in both weeks, so the denominator is not
purely new-suspect testing — is named here rather than priced.

**Named contradiction:** on 17 December INSP states **275 samples received and 277 analysed** in
North Kivu with three still under analysis. The analysed figure is taken as 275 − 3 = 272 (the
conservative reading) and the contradiction is charged to `ADJ_CASES_PROVREPORT`.

### 3.4 Pending samples — the pool **refilled**

```
pending share   EW48 8.70 %  ->  EW49 6.09 %  ->  EW50 2.83 %  ->  EW51 4.55 %
ADJ_CASES_PENDING = PENDING_PER_PP 0.1034 x 4.55 = +0.470 %   (EW50 +0.292 %)
```

Largest single pending days: North Kivu's 31 of 260 on 14 December and 27 of 462 on 18 December;
Ituri carried 43 of 203 in progress on 15 December. The formula that was vindicated last week by a
*clearing* pool now charges more, with no hand intervention — which is the point of making it a
formula.

### 3.5 The front-end cascade — **verification perfect, investigation worse, reach collapsed**

`npi_summary` 0 and `context_summary` 209/215 publish the national cascade every day:

| day | alerts | verified | validated | investigated | transferred | death alerts |
|---|---|---|---|---|---|---|
| 14 Dec | 4 724 | 4 724 (100 %) | 473 | **358 (75.7 %)** | 242 | 118 |
| 15 Dec | 5 793 | 5 793 (100 %) | 556 | **434 (78.1 %)** | 284 | 160 |
| 16 Dec | 4 531 | 4 531 (100 %) | 492 | 478 (97.2 %) | 277 | 166 |
| 17 Dec | 5 533 | 5 533 (100 %) | 459 | **379 (82.6 %)** | 261 | 134 |
| 18 Dec | 5 361 | 5 361 (100 %) | 542 | **436 (80.4 %)** | 299 | 145 |
| 19 Dec | 5 172 | 5 172 (100 %) | 447 | **356 (79.6 %)** | 252 | 126 |

* **Alert volume.** EW50 mean 4 921 → EW51 mean **5 186**, **+5.37 %**, reversing last week's
  −5.24 %. `ADJ_CASES_ALERTVOL = −0.01121 × (+5.37) = −0.060 %`. Verification was **100 % on all
  six days**, against 98.5 % on 8 December in EW50.
* **The investigation gap widened.** `2 441 / 2 969 = 82.2 %` of validated alerts investigated,
  against 88.9 % in EW50 and 100 % in EW49. The channel is restated as an **absolute** shortfall
  from complete investigation, which reproduces last week's published value at last week's input
  (`0.045 × 11.07 = +0.498 %` against the +0.498 % published then), so no recalibration is
  involved: `ADJ_CASES_INVESTGAP = 0.045 × 17.78 = +0.800 %`.
* **Transfer.** `transferred/validated` 53.65 % → **54.40 %** (+0.74 pp);
  `transferred/investigated` 60.3 % → **66.2 %**. `TRANSFER_DAMP` is **released to 1.00** (no
  internally inconsistent cascade day this week): `ADJ_CASES_TRANSFER = −0.16 × 0.74 = −0.119 %`.
* **Contact follow-up — the largest fall of the run series.** Rates 74.4 / 74.4 / 74.4 / 73.5 /
  77.8 / 78.9 → mean **75.57 %** against EW50's 81.90 % (**−6.33 pp**). North Kivu ran 78.5 % on
  12 December then **70.2 → 66.0 → 65.6 → 67.6 → 72.9 → 75.7 %**, concentrating **84 %** of the
  country's unseen contacts at its trough, with Beni at **32 %** on 17 December and **2 293 contacts
  lost to follow-up for more than 72 hours** — in the documented strike, which INSP itself names as
  the cause. The register is again unstable: 28 842 → 31 873 → 30 910 → **25 055** → 26 575 →
  25 986, a **−18.9 %** single-day swing driven by Ituri's listed contacts falling 8 872 → 4 027 and
  by Ituri publishing 12 (then 14) of its health zones, **without Bunia**.
  A **new named trigger** handles this: `CFU_BASE_SWING_TRIGGER = 15 %` on the **largest daily**
  swing (the existing trigger tests only the within-week first-to-last change, −9.9 % here, and
  would have missed it). It fires → `CFU_BASE_ARTEFACT_DAMP = 0.50`:
  `ADJ_CASES_CFU = −0.40 × (−6.33) × 0.70 × 0.50 = +0.887 %`, the week's largest case-side charge.
  The rule is **not retro-fitted**: EW50's largest daily swing was 4.3 %, so it would have left EW50
  undamped. `ADJ_CASES_CONTACTBASE` is **re-escalated 0.163 → +0.350** for the same reason.
* **Rings and households.** Ituri ring opening **82.7 → 78.2 %** (−4.5 pp) →
  `ADJ_CASES_RING = −0.10 × (−4.5) × 0.70 = +0.317 %`. North Kivu rings **70.2 → 50.9 %**
  (−19.3 pp) and households **46.3 → 27.5 %** (−18.9 pp), with ring activation at **7 of 63
  (11.1 %)** on 16 December (`context_summary` 388) →
  `ADJ_CASES_NKRING = −0.10 × (−19.10) × NKRING_DAMP 0.33 = +0.630 %`.
* **Unclassified-suspect stock** (series column): EW50 mean 1 064.3 → EW51 mean **1 077.0**
  (**+1.19 %**; daily 1 104, 1 135, 1 135, 1 143, 1 036, 909) → `ADJ_CASES_ISOQUEUE = +0.064 %` and
  `ADJ_CTE_CENSUS = +0.086 %`.

### 3.6 Post-mortem ascertainment — the ratio keeps falling toward 1

`npi_summary` 5 gives post-mortem and new-sample positivity on five province-days that publish
both on the same definition: **1.37, 1.00, 1.55, 1.44, 0.58 — mean 1.19** (EW50 1.39, EW49 2.70).
19 December is excluded because INSP labels the third class "virological follow-up" there.
With `PMASCERT_PER_RATIO = 0.450/(2.70−1) = 0.2647 %` per unit of ratio excess, the target is
`0.2647 × 0.19 = +0.050 %`; unwound from +0.190 at `UNWIND_FLOOR` → **+0.085 %**.

### 3.7 Provincial reporting completeness — **twelve** named holes, held at +0.500 %

`ADJ_CASES_PROVREPORT` is held at **+0.500 %** on the following, all inside or immediately adjacent
to the cohort week:

1. Haut-Uélé laboratory reporting **3 of 13 laboratories (23.1 %) on every day 14–19 December**
   (npi 5).
2. Haut-Uélé point-of-entry completeness **5 of 17 points (29 %)** on 14 December (ctx 150),
   recovering to 13 of 17 (76 %) by 19 December.
3. Ituri risk-communication reporting **8 of 28 health zones (28.6 %)** on 14 December, 12 of 28
   after (npi 24).
4. **Ituri's contact-follow-up denominator excludes Bunia** on 18 and 19 December (and Rwampara on
   18 December) — the epicentre's own denominator is incomplete (ctx 18, 242).
5. **Bunia general referral hospital and the Kasenyi treatment centre unreachable** on 19 December
   (npi 11).
6. Bas-Uélé risk-communication reports **4 of 13** (15 Dec) and **5 of 13** (17 Dec); **no health
   zone reaching 50 % of its expected alerts** (17 Dec, ctx 431).
7. **Boma Mangbetu transmitted no contact-follow-up data at all** on 19 December (ctx 18).
8. 17 December: North Kivu states **275 received and 277 analysed**, three still pending (§3.3).
9. Burial tables internally inconsistent on 13 and 16 December (ctx **463**, new): North Kivu's
   flows flagged **by INSP itself** as "to be verified", Ituri's health-zone table showing **more
   burials than alerts** at five zones, Bas-Uélé's summary all zeros against a planned alert.
10. Only **seven of the eight** affected provinces transmitted alert data on every day.
11. **Sud-Ubangi's bed data of 8–10 December still being carried forward on 19 December** (npi 11).
12. **No consolidated security data for North Kivu** on 16 and 19 December (ctx 395); the
    safeguarding reporting perimeter covering **3 of North Kivu's 34 health zones (8.8 %)**
    (ctx 471).

### 3.8 Deaths: the community channel — a record queue behind a rebounding count

`context_summary` 70 and `npi_summary` 70 publish the burial pillar's daily arithmetic:

| day | North Kivu | Ituri |
|---|---|---|
| 14 Dec | one body unsecured at Kalunguta (body bag refused); **burial flows disturbed by the strike of the providers at Beni**; queue into 15 Dec **82** | 38 of 43 alerts (88 %), all 38 swabbed, 3 failures |
| 15 Dec | 82 carried over + 63 received, **45 burials**, **99 deferred** — the backlog grew by a fifth in a day | 66 of 82 (80.5 %), 62 of 68 swabbed, 9 failures |
| 16 Dec | 101 carried over + 87 received, 78 swabbed, 91 burials, **96 deferred** | 64 of 80 (80 %), 69 of 73 swabbed, 3 failures |
| 17 Dec | 96 carried over + 83 received, 75 swabbed, **57 burials**, **110 deferred** — grew by a seventh in a day | 66 of 82 (80 %), 68 of 76 swabbed |
| 18 Dec | 90 received, 78 burials, **no body left unswabbed**; queue into 19 Dec **108** | 56 of 75 (74.7 %), 63 of 71 swabbed, 9 failures |
| 19 Dec | 108 carried over + 74 received, 77 burials, 65 swabbed, **101 deferred** | 57 of 73 (78 %), 62 of 68 swabbed, 9 failures |

* **North Kivu's queue is the highest of the run series.** 82 / 99 / 96 / 110 / 108 / 101, mean
  **99.3** against EW50's 85.5 and EW49's two observations (65, 87).
  `ADJ_COM_NKBACKLOG = NKBACKLOG_PER_ALERT 0.00977 × 99.3 = +0.970 %` — again the single largest
  death-side charge, and again produced by the formula with no hand intervention.
  (14 December is read off the 15 December carry-over and 18 December off the 19 December
  carry-over; INSP's own 15→16 December carry-over is internally inconsistent — 99 deferred,
  101 carried.)
* **North Kivu's swabbing recovered.** 78, 75, 78, 65 on the four days that publish it, with no
  collapse day (EW50 had **two** swabs on 8 December). Deficit against the running median
  `1 − 296/312 = 5.1 %` (EW50 15.3 %), in a province carrying `140/208 = 67.3 %` of the week's
  confirmed deaths → `ADJ_COM_NKSWAB = 0.0302 × 5.1 × 0.673 = +0.104 %` (EW50 +0.300 %).
* **Ituri's burial completion improved sharply**: EW50 71.76 % → EW51 **80.35 %** (+8.59 pp, six
  published days against five) → `ADJ_COM_BURIAL = −0.28 × 8.59 × 0.50 = −1.203 %`, the week's
  largest death-side **credit**. Ituri's swab failure rates stayed **4–13 %**, its long-run band, so
  `ADJ_COM_SWABCOLLAPSE` unwinds 0.156 → 0.100 at `UNWIND_FLOOR` → **+0.114 %**.
* **The front end weakened.** National death alerts ran **118, 160, 166, 134, 145, 126** (mean
  141.5) against EW50's 173.8 — **−18.6 %** week on week, with a mild edge softening
  (last two days 135.5 against the first four's 144.5, **−6.2 %**). The hand-set-then-unwound
  constant becomes a **two-term formula**:
  `ADJ_COM_DEATHALERTS = 0.01451 × 6.2 + 0.01121 × 18.6 = +0.299 %`, where the edge coefficient is
  calibrated to reproduce the EW48 charge of **+0.55 %** at its own −37.9 % edge collapse and the
  week-on-week coefficient is the case-side alert-volume coefficient. Applied to EW50 the formula
  returns **0.000 %** against the +0.034 % unwind remnant published then, so it is not retro-fitted.
* **Tshopo failed outright, and raised.** 14 Dec: **11 community alerts, neither a swab nor a
  burial**. 18 Dec: 12 alerts plus 8 carried over, **one swab**, **11 swab attempts failed**, 8
  deferred, no burial. 19 Dec: **54 alerts received (62 with the carry-over), 14 failures, 48
  deferrals and no post-mortem swab at all** — the province's alert volume multiplied by five
  (ctx 341). `ADJ_COM_TSHOPO` **+0.150 → +0.250**, still capped small (the province carries under
  1 % of confirmed deaths).
* **Haut-Uélé gets its own channel.** 14 Dec: three of six burials, and **all three attempted
  post-mortem swabs failed**, a secured body **taken back by its family at Watsa**, another left at
  the morgue (ctx 465, npi 119). 19 Dec: the single alert swabbed but **with no complete description
  of the death**. New `ADJ_COM_HAUTUELE = +0.080 %`, capped small for the same reason.
* **Security held at +0.400 %.** Beni *ville morte* on 16 December with **seven ambulance calls
  unanswered** and incidents and escapes at the treatment centre; a further shutdown averted at
  Musienene on 17 December (ctx 469); threats against the teams at Mutwanga on 19 December;
  **119 of Rungu's 131 contacts displaced by armed exactions**; insecurity blocking the response at
  Teturi (ctx 462); and two mining-landslide deaths at Ituri's crossings that could not be swabbed
  (ctx 467 — a never-reported example, out of scope here).

### 3.9 Deaths: the intra-CTE channel

* **Bed occupancy kept rising.** North Kivu ran **76.3, 76.5, 77.4, 81.7 %** over 14–17 December
  (npi 11; 18–19 December publish a patient census but no ratio), with **suspect beds at 93 %** on
  16 December. `ADJ_CTE_OCCUPANCY = OCC_PER_PP 0.020 × (+5.4 pp) = +0.108 %`.
* **`ADJ_CTE_RECONCILE` held at +0.450 %** — §2.4: announced on fourteen consecutive days, 493
  deaths still unallocated, neither landed nor withdrawn.
* **`ADJ_CTE_STRIKE` raised 0.300 → +0.450 %**: the Masereka transit-centre stoppage persisted
  15–16 December; the Beni demonstration of 16 December came with escapes at the treatment centre
  and refusals of decontamination, transfer and investigation.
* **`ADJ_CTE_UNAUTHEXIT` raised 0.150 → +0.200 %**: departures without medical advice at Bambu
  (15 Dec), Mambasa (16 Dec) and three of 90 exits (17 Dec); **two patients escaped in Haut-Uélé**
  (19 Dec); escapes named as a case-management challenge on four days.
* `ADJ_CTE_STOCKOUT` held at **+0.100 %** (near-stockout of protective equipment at the Tshopo
  treatment centre on 14 Dec, reported at the facility-network level only).
  `ADJ_CTE_NORDUBANGI` **re-escalated 0.012 → +0.050 %**: MSF announced the cessation of its
  activities in the Yakoma and Wapinda health zones, support ending 31 December (ctx 461).

### 3.10 The batch channel: the running-median bound

Nowcast-It's rule (replace the latest point by the running median of the previous three; the excess
bounds the batch share):

```
cases  daily [68, 46, 53, 48, 73, 71]  lead-in [53, 52, 68]  excesses [15,0,0,0,25,18]  58/359 = 0.162
deaths daily [43, 32, 31, 26, 33, 43]  lead-in [30, 23, 37]  excesses [13,0,0,0, 2,12]  27/208 = 0.130
```

The **case** bound is the **highest of the run series** (EW48 0.088, EW49 0.099, EW50 0.035) and the
**death** bound falls (EW50 0.168). Crucially, the case excess sits on **18–19 December**, the two
days *after* the strike was lifted — a 2–3-day strike-release catch-up, **not** the months-long
harmonisation batch the `q` channel models. `q_cases` is therefore raised only **+0.010**, leaving
its mid (0.107) well below the bound; `q_deaths` is **held** (§4.1).

### 3.11 The reconciliation axes — five close exactly

| axis | check | result |
|---|---|---|
| 1 | community + intra-CTE = the day's confirmed deaths | **6 of 6** |
| 2 | Ituri new-sample + post-mortem positives = Ituri confirmations | **3 of 3 days** (§2.3) |
| 3 | series increment = narrative new count | cases **5 of 5**, deaths **5 of 5** (19 Dec has no series value, and its narrative cumulative matches the series + its own increment exactly) |
| 4 | provincial counts sum to the day's national cases | **6 of 6** |
| 5 | North Kivu community + intra-CTE = North Kivu's own deaths | **6 of 6** |

(The one axis that fails is North Kivu's specimen-origin route, §2.3 — a *provincial* failure inside
an otherwise exact national picture, for a second week.)

### 3.12 What the permitted evidence does **not** let me assess

* **No reporting triangle and no onset-date curve by delay.** The delay PMF is **specified**, not
  estimated. Everything downstream inherits that.
* **No new WHO measurement.** The onset-to-report anchor is **33 days stale** at the anchor day and
  there is no situation report 28 anywhere in the repository. This is the largest unpriced risk.
* **No death-to-report delay** is published for either death channel.
* **No turnaround-time series**: §3.3's tests-per-case is a proxy, and **its cap binds this week**.
* **THE CENTRAL AMBIGUITY OF THIS RUN.** The cohort week straddles a documented strike (14–17 Dec)
  and its release. Whether the 18–19 December case surge (73, 71) is **catch-up of strike-delayed
  confirmations** or a **genuine rise in incidence** is not determinable from report-date counts,
  and the two readings pull the delay estimate in opposite directions. Both windows are in the grid.
* **Whether the community rebound is complete** is also not determinable: EW51's community deaths
  contain an unknown mixture of EW50-occurrence backfill and EW51-occurrence reports.
* **INSP contradicts itself inside or adjacent to the cohort week on at least four counts**
  (275 received / 277 analysed; 99 deferred carried as 101; burial tables showing more burials than
  alerts at five Ituri zones; Bas-Uélé's all-zero summary against a planned alert).
* **North Kivu's confirmation lag is bounded, not measured** (§2.3).
* **Whether the 29 October +314 ever re-enters is unknown at 51 days**, and whether the announced
  Ituri/Tshopo reconciliation and the 493 unallocated deaths land inside the forecast window is
  unknown after fourteen days of daily announcement. `q_deaths` prices it as a probability, not a
  date.
* **Strike, security, supply, payment-arrears and *ville morte* effects cannot be separated.**
* **The holiday channel still has no in-outbreak evidence.** This outbreak began in May 2026 and has
  never passed an end-of-year period, so `HOLIDAY_DEFER_PROB` is pure prior — and it now reaches
  into `l_1` (§4.3).
* **Never-reported is out of scope here.** EW51 supplies fresh examples (the two mining-landslide
  bodies at Ituri's crossings, the body taken back by its family at Watsa, Tshopo's 48 deferred
  alerts with no swab); they belong to the separate underreporting task.
* **No public coherence check was fetched on the counts**: the run parameters forbid taking any
  current-outbreak figure from the web, so ECDC and WHO figure pages were deliberately not used for
  that purpose. A bounded web search (§9) again found **no public nowcast, delay distribution or
  right-truncation correction for this outbreak**.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the WHO onset-to-report measurement of §2.2, (b) the in-repo pipeline
evidence of §2–§3 and (c) published EVD and nowcasting benchmarks (§9), then propagated by Monte
Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 14 Dec … 6 = Sun 20 Dec,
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
EW51's own report iff `T ≤ 6`; present by the end of horizon week `+k` iff `T ≤ 6 + 7k`. Hence,
**inside every draw**

```
u0  = 1 - P(T <= 6)
l_k =     P(T <= 6+7k) - P(T <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(T <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(T ≤ x) = (1/7) Σ_{j=0..6} F_D(x−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261222**. The normal CDF uses the
Abramowitz & Stegun 7.1.26 rational approximation (absolute error < 1.5 × 10⁻⁷, far below the third
decimal place written out). The script asserts both identities, the pointwise monotonicity and
`0 ≤ · ≤ 1` on **every draw**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.502, 6.753)** mid **5.63** | U(0.70, 1.00) | U(0.0549, 0.1599) | U(56, 150) | `w_od` **U(0.64, 0.76)** |
| **DRC cases — post-mortem** | **U(12.279, 17.395)** mid **14.84** | U(0.60, 0.95) | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | **U(9.125, 14.201)** mid **11.66** | U(0.96, 1.50) | U(0.0901, 0.2357) | (same) | `w_com` **U(0.560, 0.670)** |
| **DRC deaths — intra-CTE** | **U(6.860, 9.721)** mid **8.29** | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally). The **base** bands, before this week's adjustments, are unchanged from the 2026-12-01,
2026-12-08 and 2026-12-15 runs: `m_od ∈ 5.0 × U(0.88, 1.32)`, `m_pm ∈ U(12.0, 17.0)`,
`m_com ∈ U(9.046, 14.077)`, `m_cte ∈ U(6.782, 9.610)`. The net adjustments of §4.2 are applied **to
the base**, not compounded on last week's bands — each week's `ADJ_*` set is a complete re-statement
of the deviation from baseline, which is why "unwinds" appear explicitly.

* **`b_h` re-anchored to U(56, 150)** on the observed overdue interval 22 Jul → 19 Dec = 150 days,
  with the 29 October batch still unsettled at 51 days.
* **`q_cases` raised +0.010** → **U(0.0549, 0.1599)**, mid **0.1074**, on the highest case-side
  batch bound of the run series (0.162) — but **only** +0.010, because the reason the bound is high
  (a 2–3-day strike-release catch-up) is not the months-long channel `q` models (§3.10).
* **`q_deaths` held** at **U(0.0901, 0.2357)**, mid **0.1629**. The death bound fell to 0.130, so it
  no longer binds the mid; the band is held because the evidence that set it — the announced,
  still-unlanded Ituri/Tshopo reconciliation and the 493 unallocated deaths — is unchanged. The
  "reconciliation lands" alternative (+0.008) is in the grid.
* **`w_com` becomes a three-week mean** (new rule, §4.2).
* `s_com` stays at **U(0.96, 1.50)**: the community channel is still sharply bimodal across
  provinces (North Kivu swabbing 65–78 bodies a day while Tshopo takes none against 62 alerts).

### 4.2 Every judgement call, and what it rests on

Each row is a **named constant or formula** in `reasoning/code/2026-12-22_nowcast_delay_model.py`,
and the script prints every contribution separately.

**DRC cases, net +2.325 %** (seventeen channels, thirteen lengthening, four shortening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_CFU` | **+0.887 %** | contact follow-up −6.33 pp, damped 0.70 × 0.50 (§3.5) |
| `ADJ_CASES_INVESTGAP` | **+0.800 %** | `0.045 × 17.78 pp` shortfall from complete investigation (§3.5) |
| `ADJ_CASES_NKRING` | **+0.630 %** | NK rings −19.3 pp, households −18.9 pp, damped 0.33 (§3.5) |
| `ADJ_CASES_PROVREPORT` | **+0.500 %** | twelve named reporting holes and self-contradictions (§3.7) |
| `ADJ_CASES_PENDING` | **+0.470 %** | `0.1034 × 4.55 %` pending share (§3.4) |
| `ADJ_CASES_SECURITY` | **+0.400 %** | Beni *ville morte*, Mutwanga threats, Rungu displacement, Teturi (§3.8) |
| `ADJ_CASES_STRIKES` | **+0.400 %** | seven points of control on strike since 14 Dec; providers' strike paralysing IPC and burials, lifted 17 Dec |
| `ADJ_CASES_CONTACTBASE` | **+0.350 %** | register swing 18.9 %, Ituri dropping Bunia (§3.5) |
| `ADJ_CASES_RING` | **+0.317 %** | Ituri ring opening 82.7 → 78.2 %, damped 0.70 |
| `ADJ_CASES_NETWORK` | **+0.100 %** | mobility and transmission gaps named daily (ctx 464, 468) |
| `ADJ_CASES_PMASCERT` | **+0.085 %** | post-mortem/new-sample ratio 1.39 → 1.19, unwound (§3.6) |
| `ADJ_CASES_ISOQUEUE` | **+0.064 %** | unclassified-suspect stock +1.19 %, damped 0.60 |
| `ADJ_CASES_LABSECURITY` | **+0.005 %** | third unwind step, no recurrence |
| `ADJ_CASES_ALERTVOL` | **−0.060 %** | `−0.01121 × (+5.37 %)` (§3.5) |
| `ADJ_CASES_TRANSFER` | **−0.119 %** | `−0.16 × 0.74 pp`, damp released (§3.5) |
| `ADJ_CASES_DYNBIAS` | **−0.309 %** | cases −2.97 % w/w Mon–Sat (§3.1) |
| `ADJ_CASES_LAB` | **−2.195 %** | tests per confirmed case +16.2 %, **capped at 8 %**, weight 0.70 (§3.3) |

**DRC deaths, community, net +0.878 %**: `ADJ_COM_NKBACKLOG` **+0.970 %**, `ADJ_COM_SECURITY`
**+0.400 %**, `ADJ_COM_DEATHALERTS` **+0.299 %**, `ADJ_COM_TSHOPO` **+0.250 %**, `ADJ_COM_BASUELE`
**+0.150 %**, `ADJ_COM_SWABCOLLAPSE` **+0.114 %**, `ADJ_COM_NKSWAB` **+0.104 %**,
`ADJ_COM_HAUTUELE` **+0.080 %** (new), `ADJ_COM_ITURIPENDING` **+0.005 %**, `ADJ_COM_THROTTLE`
**+0.000 %** (zero-clipped); against `ADJ_COM_DYNBIAS` **−0.292 %** and `ADJ_COM_BURIAL`
**−1.203 %** (§3.2, §3.8).

**DRC deaths, intra-CTE, net +1.152 %**: `ADJ_CTE_RECONCILE` **+0.450 %**, `ADJ_CTE_STRIKE`
**+0.450 %**, `ADJ_CTE_UNAUTHEXIT` **+0.200 %**, `ADJ_CTE_OCCUPANCY` **+0.108 %**,
`ADJ_CTE_STOCKOUT` **+0.100 %**, `ADJ_CTE_CENSUS` **+0.086 %**, `ADJ_CTE_NORDUBANGI` **+0.050 %**;
against `ADJ_CTE_DYNBIAS` **−0.292 %** (§3.9).

**`w_od`** shifted **−0.06** from base on the measured in-week route (§2.3): mid **0.700**, the same
as last week because the route itself barely moved (0.648 → 0.641).

**`w_com` — new rule.** Previous runs set the band by shifting a base by the *week-on-week move* in
the community share. That rule chases exactly the quantity differential delay contaminates — EW50
proved it in one direction, EW51 in the other. The cohort's eventual composition is a **structural**
quantity, so `w_com` is now the **three-week mean** of the community share of confirmed deaths, with
EW50 entering at the throttle-corrected value the 2026-12-15 run published:

```
EW49 158/250 = 0.632 ; EW50 corrected 0.592 ; EW51 129/208 = 0.620   ->  mid 0.615
band half-width 0.055 (carried from the base) -> w_com ~ U(0.560, 0.670)   (EW50 mid 0.550)
```

Both the one-week alternative and last week's band are in the grid (§8), where they move `u0` by
≤ 0.001 and `s4` by ≤ 0.009.

**New or changed rules this run.** (a) The **symmetric dynamical-bias rule** for death channels
(§3.2). (b) **`w_com` as a three-week mean.** (c) **`ADJ_COM_DEATHALERTS` becomes a two-term
formula** (edge + week-on-week), returning 0.000 % at EW50's input. (d) **`ADJ_CASES_INVESTGAP`
restated as an absolute shortfall**, reproducing last week's value at last week's input.
(e) **`CFU_BASE_SWING_TRIGGER = 15 %`** on the largest daily register swing, non-binding on EW50.
(f) `TRANSFER_DAMP` released to 1.00; `LAB_WEIGHT` held at 0.70 with the tests-per-case cap binding;
`UNWIND_FLOOR = 0.75` carried forward and binding on four channels.

### 4.3 The holiday-deferral channel — **it now reaches into `l_1`**

Cohort day 0 is **Mon 14 December**, so 24 December is **day 10** and 4 January is **day 21**. The
horizon thresholds are `u0 ≤ 6 | +1 ≤ 13 | +2 ≤ 20 | +3 ≤ 27 | +4 ≤ 34`.

```
HOLIDAY_WINDOW      = days 10 .. 21 from Mon 14 Dec  =  24 December 2026 .. 4 January 2027
HOLIDAY_DEFER_PROB  ~ U(0.08, 0.30)        mid 0.19     (unchanged)
HOLIDAY_EXTRA_DELAY ~ U(5, 14) days                     (unchanged)
```

**What changed, and why it matters more this week than ever.** The window opened on day 24 in the
2026-12-08 run, day 17 in the 2026-12-15 run and **day 10** now. For the first time it lies
**inside the `+1` week (days 7–13)** — the week ending 27 December, which contains Christmas — so it
moves mass out of `l_1`. It still **cannot touch `u0` (day ≤ 6), because 10 > 6: the headline
remains provably free of the holiday prior.** The deferral is computed bin by bin against every
affected threshold, with the resulting CDF forced monotone:

```
for each threshold T in {13, 20, 27, 34}:
    lost(T) = h * sum over 1-day bins b in [10, 21) with midpoint c = b+0.5 <= T of
                  mass(b) * P(c + Delta > T),   Delta ~ U(5, 14)
    P(T) <- P(T) - lost(T);   then P is forced non-decreasing across T
```

**And this week it moves the shape, not the tail.** The script isolates it (§11b of its output;
paired 40 000-draw stream):

| metric | `u0` | `l_1` | `l_2` | `l_3` | `l_4` | `s_4` |
|---|---|---|---|---|---|---|
| cases, holiday **ON** | 0.839 | 0.358 | 0.157 | 0.120 | 0.062 | 0.138 |
| cases, holiday **OFF** | 0.839 | 0.384 | 0.179 | 0.086 | 0.048 | 0.137 |
| **difference** | **+0.000** | **−0.026** | **−0.023** | **+0.034** | **+0.014** | **+0.000** |
| deaths, holiday **ON** | 0.887 | 0.288 | 0.154 | 0.127 | 0.073 | 0.241 |
| deaths, holiday **OFF** | 0.887 | 0.311 | 0.177 | 0.095 | 0.059 | 0.241 |
| **difference** | **+0.000** | **−0.023** | **−0.023** | **+0.032** | **+0.014** | **+0.000** |

The window now sits almost entirely inside the four-horizon span, and the longest deferral it can
impose lands on day 21 + 14 = 35, barely past the `+4` threshold of 34. So the channel shifts mass
from `l_1` and `l_2` into `l_3` and `l_4` and leaves `s_4` untouched — the **opposite** of the
2026-12-08 run, where it fattened the tail by +0.013/+0.016. **If a reader rejects the holiday prior
outright, the correction this week is: add ~0.025 back to `l_1`, ~0.023 to `l_2`, and subtract
~0.034 from `l_3` and ~0.014 from `l_4`; the headline and the tail do not move.**

The evidential basis for having a channel at all is methodological, not outbreak-specific: Altmejd,
Rocklöv & Wallin (§9 ref 15) report that reporting delays *"exhibit a weekday and holiday pattern
that need to be accounted for to draw conclusions from the data"*, and the US CDC nowcasting
explainer (§9 ref 14, **re-fetched 2026-12-22**) lists among the things a nowcast must adjust for
*"day of week and holiday effects, and differences in reporting between population groups or health
facilities"*. The band stays modest because INSP has published a daily SitRep on every Sunday of
this outbreak, so the national publication cadence is not calendar-driven; what slows is the
confirmation chain, provincial upward transmission and the data-management and harmonisation work —
all staffed by people who take the end-of-year break, and already losing front-line staff to unpaid
bonuses and an active strike (§3.5, §3.9).

### 4.4 Published medians

The median of a difference is not the difference of medians, so the `still_unreported` rows are
shifted bodily by the offset between their raw Monte Carlo median and the target built from the
**rounded** published `u0` and `l_k` medians. This makes the identities exact **in the written
file** while preserving the Monte Carlo interval widths; the cross-row ordering
(`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within each row
after that. The shifts this run (printed by the script) are **cases +0.0012, +0.0029, +0.0037,
+0.0044** and **deaths +0.0016, +0.0021, +0.0030, +0.0044** for k = 1…4. The **raw** Monte Carlo
medians of `still_unreported_+4` are **0.1376** (cases) and **0.2416** (deaths) against the
published **0.142** and **0.246**, so neither tail value is an artefact of the rounding shift.

### 4.5 Level check against the benchmarks (script output)

| block | channel means | routine mixture | full mixture | 2026-12-15 run |
|---|---|---|---|---|
| DRC cases | 8.08 d (onset-dated) / 20.03 d (post-mortem) | **11.66 d** | **16.26 d** | 11.49 / 15.54 |
| DRC deaths | 24.85 d (community) / 11.24 d (intra-CTE) | **19.61 d** | **25.29 d** | 18.86 / 24.38 |

* **(a) WHO, this outbreak** (the anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **8.08 d** —
  **+17 %**, against +15 % last week and +13 % the week before. Park et al. put the understatement
  at *"up to 50 %"* for a **fast-growing** epidemic; this one is **falling** on both metrics, so the
  allowance belongs at the low end of that range, which is where it sits.
* **(b) epiforecasts.io** (§9 ref 10; **re-fetched 2026-12-22 and unchanged**, data to 6 Sep 2026,
  last updated 9 Sep 2026): onset-to-report Gamma implied mean ≈ **4 d**, onset-to-death (two
  convolved Gammas) implied mean ≈ **13 d**, onset-to-**notification** implied mean ≈ **20 d**,
  which that analysis deliberately does not use. The modelled post-mortem channel's mean is
  **20.03 d** and sits essentially on that notification anchor.
* **(c) Chowell et al.** (§9 ref 5): mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North
  Kivu 2018–19. The comparable quantity is the case **routine** mean, here **11.66 d** — inside the
  published confidence interval for the third consecutive week.
* **(d)** The excess of the full mixture mean over all of these is the lumpy channel, pinned to a
  route **observed to run 99 days, now 51 days unsettled on its second instance, and with a third
  instance announced on fourteen consecutive days**.

---

## 5. Results

`forecasts/future_underreporting/2026-12-22_full.csv`, medians with 90 % intervals in brackets.

### DRC cases

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-20 | **0.839** | 0.797 – 0.874 |
| `late_report_fraction` | +1 | 2026-12-27 | 0.358 | 0.318 – 0.404 |
| `late_report_fraction` | +2 | 2027-01-03 | 0.157 | 0.133 – 0.184 |
| `late_report_fraction` | +3 | 2027-01-10 | 0.120 | 0.094 – 0.148 |
| `late_report_fraction` | +4 | 2027-01-17 | 0.062 | 0.048 – 0.077 |
| `still_unreported_fraction` | +1 | 2026-12-27 | 0.481 | 0.411 – 0.543 |
| `still_unreported_fraction` | +2 | 2027-01-03 | 0.324 | 0.261 – 0.385 |
| `still_unreported_fraction` | +3 | 2027-01-10 | 0.204 | 0.155 – 0.253 |
| `still_unreported_fraction` | +4 | 2027-01-17 | **0.142** | 0.100 – 0.187 |

### DRC deaths

| quantity | horizon | week ending | median | 90 % interval |
|---|---|---|---|---|
| `unreported_this_week` | 0 | 2026-12-20 | **0.887** | 0.854 – 0.917 |
| `late_report_fraction` | +1 | 2026-12-27 | 0.287 | 0.252 – 0.330 |
| `late_report_fraction` | +2 | 2027-01-03 | 0.154 | 0.130 – 0.183 |
| `late_report_fraction` | +3 | 2027-01-10 | 0.127 | 0.104 – 0.153 |
| `late_report_fraction` | +4 | 2027-01-17 | 0.073 | 0.060 – 0.089 |
| `still_unreported_fraction` | +1 | 2026-12-27 | 0.600 | 0.542 – 0.652 |
| `still_unreported_fraction` | +2 | 2027-01-03 | 0.446 | 0.379 – 0.506 |
| `still_unreported_fraction` | +3 | 2027-01-10 | 0.319 | 0.256 – 0.378 |
| `still_unreported_fraction` | +4 | 2027-01-17 | **0.246** | 0.186 – 0.307 |

Identities on the published medians: cases `0.358 + 0.157 + 0.120 + 0.062 = 0.697`, `+ 0.142 =
0.839` ✓; deaths `0.287 + 0.154 + 0.127 + 0.073 = 0.641`, `+ 0.246 = 0.887` ✓.

**How to read it.** About **84 %** of the cases and **89 %** of the deaths that epi week 51 will
eventually contribute were missing from the report covering that week. Cases backfill fast — 0.358
of the 0.839 missing arrives in week +1 and about three fifths within two weeks — and **14.2 %** of
the cohort is still outstanding after four weeks. Deaths backfill slower at every horizon: only
0.287 of 0.887 arrives in week +1, **44.6 %** of the cohort is still missing after two weeks, and
**24.6 %** after four. The flatter `l_1` and the unusually fat `l_3` on both metrics are the holiday
channel (§4.3) moving mass out of the Christmas week into the week ending 10 January — not a
pipeline feature.

---

## 6. Implied counts (context only — **not** a count forecast)

The cohort week is missing its Sunday, so the implied counts (and only these) use a completion rule.
Observed Sunday shares of the last four fully observed weeks, computed from the series by the
script: **cases 14.3, 10.0, 17.3, 15.5 %; deaths 9.2, 10.4, 17.2, 14.7 %.** All eight observations
fall inside the bands carried from last run, so both bands are **held**:

```
cases  Sunday share ~ U(0.100, 0.195), mid 0.1475  ->  R_W = 359/(1-0.1475) = 421
deaths Sunday share ~ U(0.085, 0.185), mid 0.1350  ->  R_W = 208/(1-0.1350) = 240
R_W = I_W * [ (1-u0) + sum_k l_k / G^k + s4 / G^5.5 ]
```

| G | metric | eventually-reported cohort | in its own report | late +1..+4 | later than +4 |
|---|---|---|---|---|---|
| 0.90 | cases | 333 | 54 | 232 | 47 |
| 0.90 | deaths | 179 | 20 | 114 | 44 |
| 1.00 | cases | 421 | 68 | 294 | 60 |
| 1.00 | deaths | 240 | 27 | 154 | 59 |
| 1.08 | cases | 489 | 79 | 341 | 69 |
| 1.08 | deaths | 291 | 33 | 187 | 72 |

**Degeneracy warning, unchanged:** at `G = 1` the bracket collapses to 1 on both metrics, so the
implied cohort CFR there is identically the week's own report-date ratio and carries no independent
information. These are **context** numbers.

---

## 7. Comparison with the 2026-12-15 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-12-15_full.csv` and
`reasoning/2026-12-15_future-underreporting-full.md`, and is scored inside the script. Published
then: cases `u0` **0.834** / `s4` **0.140**; deaths `u0` **0.888** / `s4` **0.244**.

**What can and cannot be scored.** The published series never revises (§2.1), so occurrence-date
backfill for EW50 is invisible in it **by construction** and the published fractions themselves
remain unscorable. What *is* scorable: the completion rule, the growth interval, each judgement call
against the next week's evidence, and the pipeline diagnoses. EW50 is now **fully observed**
(438 cases / 251 deaths), which makes the first two resolvable — and this week, for the first time
in the run series, a **substantive diagnosis** is resolvable too (item c).

1. **Completion rule — RESOLVED, BOTH METRICS INSIDE.** EW50's Sunday 13 December increment is
   **68 cases / 37 deaths**. Realised Sunday shares **15.53 %** (cases, band `U(10.0, 19.5) %`) and
   **14.74 %** (deaths, band `U(8.5, 18.5) %`) — both inside. Implied full weeks 434 and 247 against
   realised 438 and 251, **−0.9 %** and **−1.6 %**. → widening the death band after the EW49 miss
   was right; **both bands are held unchanged** this run.
2. **Growth interval — BOTH INSIDE.** Realised Mon–Sat ratios: cases **0.970** on `[0.90, 1.08]`,
   deaths **0.972** on the band widened last run to `[0.82, 1.18]`. The death band, broken in both
   directions in consecutive weeks, held at its first test. → both held.
3. **THE THROTTLE READING OF EW50 — VINDICATED, AND QUANTITATIVELY.** This is the item that matters.
   Last run's central call was that EW50's −23.4 % community-death fall was a pipeline throttle, and
   it corrected the count 121 → 135.0 with `THROTTLE_ATTRIB_DAMP = 0.55`. Carried forward on the
   case ratio, that predicts **131.0** for EW51; the no-throttle reading predicts **117.4**; the
   observed figure is **129** (errors **+1.5 %** and **−9.0 %**). → the rule is kept exactly as it
   stands, even though its indicator is zero-clipped this week.
4. **`ADJ_COM_NKBACKLOG`, made a formula last run — RIGHT AGAIN, AND WORSE.** The queue did not
   clear: 85.5 → **99.3**, the highest of the run series, with a peak of 110 on 17 December. The
   formula raised the charge 0.835 → **0.970 %** with no hand intervention.
5. **`ADJ_CASES_PENDING` and `ADJ_CASES_ALERTVOL`, both formulas — BOTH SELF-CORRECTED.** The
   pending pool refilled (2.83 → **4.55 %**) and alerts rebounded (**+5.4 %**) after last week's
   −5.2 %; each formula moved on its own and in the right direction. This is the case **for**
   converting hand-set constants into formulas, and two more are converted this run (items 9, 10).
6. **`ADJ_CASES_CONTACTBASE`, unwound to +0.163 — UNWOUND TOO FAR.** The register destabilised again
   inside this cohort week (largest daily swing **18.9 %**; Ituri dropping Bunia and Rwampara from
   its own denominator). → re-escalated to **+0.350**, and a **second artefact trigger** is added on
   the largest *daily* swing, which the existing first-to-last test missed.
7. **`ADJ_CASES_CFU`, a −0.121 % credit for a +0.43 pp improvement — THE IMPROVEMENT REVERSED
   HARD** (−6.33 pp). The credit was numerically harmless but the direction call was wrong; the
   channel is now the week's largest case-side charge.
8. **`ADJ_CTE_OCCUPANCY`, sign-flipped and made a formula last run — RIGHT.** Occupancy rose again
   across the cohort week (76.3 → **81.7 %**), with suspect beds at **93 %** on 16 December.
9. **`ADJ_COM_DEATHALERTS`, unwound to a +0.034 % remnant — THE SIGNAL CAME BACK.** Death alerts
   fell **−18.6 %** week on week. → the constant becomes a **two-term formula** calibrated on the
   EW48 collapse, which returns 0.000 % at EW50's own input.
10. **`ADJ_CASES_INVESTGAP`, introduced last run — RESTATED AS AN ABSOLUTE SHORTFALL**, which
    reproduces last run's published value at last run's input and removes its dependence on which
    week happens to be the comparator.
11. **`w_od` as a measurement — HELD.** The Ituri specimen-origin identity closed exactly on all
    three days that carry counts for a second week; the route reads **0.641** against 0.648, so the
    shift to base is unchanged at −0.06.
12. **`q_deaths`'s broken decay — NOT YET RESOLVED.** The reconciliation has now been announced on
    fourteen consecutive days without landing and the 493 unallocated deaths are unchanged. Band
    held; `ADJ_CTE_RECONCILE` held at +0.450 for the same reason.
13. **Tail drift and shape.** `s4_cases` 0.146 → 0.140 → **0.142** and `s4_deaths` 0.251 → 0.244 →
    **0.246**: both essentially flat. The real move is in the **shape**: `l_1` 0.390 → **0.358**
    (cases) and 0.318 → **0.287** (deaths), `l_3` 0.074 → **0.120** and 0.082 → **0.127**. That is
    the holiday window arriving in the `+1` week (§4.3) — the third consecutive run in which the
    profile's shape moves mainly for a **calendar** reason, but the first in which it leaves the
    tail alone.

**Methodological changes of this run** are listed in §4.2 and reproduced in §12 of the script's
output.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.839** | **0.138** |
| **2026-12-15 parameter set entire (isolates this week's evidence)** | **0.834 (−0.005)** | **0.129 (−0.009)** |
| **holiday channel OFF** | **0.839 (+0.000)** | **0.137 (−0.000)** |
| **holiday defer prob at 0.45 (severe)** | **0.839 (+0.000)** | **0.138 (+0.000)** |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.785 (−0.054)** | 0.098 (−0.039) |
| `w_od` **unblended** at the in-week route U(0.58, 0.70) | **0.849 (+0.011)** | 0.146 (+0.008) |
| `m_od` at WHO's raw 5 d, no truncation allowance | **0.822 (−0.017)** | 0.134 (−0.004) |
| net case adjustment set to zero | 0.834 (−0.005) | 0.135 (−0.003) |
| **LAB channel removed (its cap binds)** | **0.843 (+0.004)** | 0.140 (+0.003) |
| CFU and NKRING removed (the strike channels) | 0.836 (−0.003) | 0.136 (−0.002) |
| CFU undamped (artefact damp released to 1.00) | 0.840 (+0.002) | 0.139 (+0.001) |
| **growth read on the SERIES-ONLY Mon–Fri window** | **0.837 (−0.001)** | 0.137 (−0.001) |
| `s_od` held at U(0.70, 0.90) | 0.843 (+0.004) | 0.134 (−0.004) |
| cases `q` held at the 2026-12-15 band | 0.837 (−0.002) | 0.132 (−0.006) |
| `b_h` held at U(56, 143) | 0.839 (+0.000) | 0.137 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.839 (+0.000) | **0.098 (−0.040)** |
| **baseline (DRC deaths)** | **0.887** | **0.241** |
| **2026-12-15 parameter set entire** | **0.888 (+0.001)** | **0.232 (−0.009)** |
| **holiday channel OFF** | **0.887 (+0.000)** | **0.241 (−0.000)** |
| **holiday defer prob at 0.45 (severe)** | **0.887 (+0.000)** | **0.242 (+0.000)** |
| **dynbias read off EACH CHANNEL's own ratio** | **0.887 (+0.000)** | **0.242 (+0.001)** |
| `ADJ_COM_NKBACKLOG` removed | 0.886 (−0.001) | 0.240 (−0.001) |
| `ADJ_COM_BURIAL` credit removed | 0.888 (+0.001) | 0.243 (+0.001) |
| `ADJ_CTE_RECONCILE` removed | 0.886 (−0.000) | 0.241 (−0.000) |
| **deaths `m_com` shortened 20 % (fast-swab reading)** | **0.867 (−0.019)** | **0.216 (−0.025)** |
| `w_com` at the RAW current-week share (the old one-week rule) | 0.887 (−0.000) | 0.242 (+0.001) |
| `w_com` held at the 2026-12-15 U(0.495, 0.605) | 0.887 (+0.001) | 0.232 (−0.009) |
| net death adjustments set to zero | 0.885 (−0.002) | 0.240 (−0.002) |
| deaths `q` raised +0.008 (the reconciliation lands) | 0.888 (+0.001) | 0.246 (+0.005) |
| deaths `b_h` held at U(56, 143) | 0.887 (+0.000) | 0.240 (−0.001) |
| deaths `b_h` at U(42, 46) | 0.887 (+0.000) | **0.181 (−0.061)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.004 — Monte Carlo noise plus the median-coherence shift of §4.4. The
holiday channel's real effect is on `l_1`–`l_4`, not on `u0` or `s4`; it is isolated in the table of
§4.3.)

Read:

* **The "2026-12-15 parameter set entire" rows reproduce last week's published numbers closely**
  (0.834/0.129 and 0.888/0.232 against 0.834/0.140 and 0.888/0.244 — the `s4` gap being the holiday
  window re-anchoring of §4.3, a frame change, not a parameter change). The harness is stable and
  every move below is this week's choices. Note this run's `u0` is **+0.005** above last week's
  parameter set on cases: the strike week genuinely lengthens the modelled case delay.
* **The headline is again largely insensitive to the pipeline evidence.** Zeroing the whole net case
  adjustment moves `u0` by −0.005 (the largest such move in several runs, because the net is the
  largest in several runs); removing the two strike channels together moves it by −0.003; zeroing
  both death adjustments moves it by −0.002. At `u0 ≈ 0.84–0.89` the quantity is a saturating
  function of the delay level. **The channels matter for the shape, the tail and the diagnosis of
  where the pipeline is failing far more than for the headline.**
* **The case headline is dominated by `w_od`**: pushing it to 1 takes `u0` to **0.785**; taking the
  in-week route unblended takes it to **0.849**. That is the row a reader should check first.
* **The binding LAB cap costs +0.004 at most**: removing the channel entirely moves `u0` to 0.843.
  So the uncomfortable −2.195 % charge changes little; it is reported transparently rather than
  softened.
* **The strike ambiguity is cheap**: reading growth on the series-only Mon–Fri window moves `u0`
  by **−0.001**.
* **Horizon 0 is robust to the tail assumption while the `+4` residual is not**: `b_h at U(42,46)`
  moves `u0` by 0.000 on both metrics and `s4` by **−0.040** (cases) and **−0.061** (deaths).
* On the **death** side the single largest sensitivity remains the unresolvable tension of §3.12:
  reading the community channel as **20 % faster** moves `u0` to **0.867** and `s4` to **0.216**.

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-12-22** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method, and
none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reverse-time-hazard nowcasting on right-truncated triangles; surges handled by "replacing the
   last data point … as the running median of the previous three data points" — the rule applied in
   §3.10. Its allowance for non-stationarity in delay patterns is the published warrant for §3.2.
   (Cited from previous runs' verified fetches; not re-fetched in full.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>. Reporting triangle normalised row by row to
   give the delay distribution; reporting delays "create downward bias in the latest data".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>; preprint
   <https://arxiv.org/abs/2308.13262> (surfaced again by this run's search).
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %".
   The empirical shape behind the front-loaded case profile and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Load-bearing in §2.2, §3.1 and §3.2**, quoted verbatim: *"Not accounting for right truncation
   can lead to underestimating the mean delay"*; *"Park et al. found that ignoring right truncation
   for a fast-growing epidemic with relatively long delays could result in underestimation of the
   mean delay distribution by up to 50 %"*; and *"During the increasing phase of an epidemic …
   leading to underestimation of delay intervals. Conversely, when the epidemic is decreasing …
   leading to the overestimation of delay intervals."*
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days. The external anchor
   for the level of the case routine mean (§4.5c).
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated fetch;
   cited from the indexed record). Mean reporting delay declined **81.1 %, from 17.4 weeks in May
   2018 to 3.3 weeks in September 2018** — the basis for a long but shrinking tail, i.e. a
   non-trivial `b_h`.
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
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (**re-fetched 2026-12-22**; page data still
    current to **6 September 2026**, last updated 9 September 2026 — **unchanged**). The anchor for
    the post-mortem channel: onset-to-report Gamma implied mean ≈ **4 days**, onset-to-death ≈
    **13 days**, and an onset-to-**notification** delay of implied mean ≈ **20 days** which that
    analysis deliberately does not use. The page also states that a later situation report can
    revise an earlier total up or down as suspects are reclassified, and that this revision process
    is **not modelled** — the mechanism this task estimates. **No current-outbreak count, case,
    death or date is taken from this page.**
11. **WHO, Disease Outbreak News, "Ebola disease caused by Bundibugyo virus — Democratic Republic of
    the Congo and Uganda" (2026-DON614, published 1 August 2026, corrigendum 3 August 2026)** —
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614> (cited from the
    2026-11-03 run's verified fetch; not re-fetched). Directly relevant to `q_deaths`: "the large
    number of reported cases on 22 July represents the completion of a data reconciliation
    exercise", with the matching death spike "including deaths that occurred earlier in the
    outbreak, rather than newly recorded deaths". **Used only as a mechanism statement; no
    current-outbreak figure is taken from it.**
12. **`baselinenowcast` package vignette, "Getting Started with baselinenowcast" (CRAN)** —
    <https://cran.r-project.org/web/packages/baselinenowcast/vignettes/baselinenowcast.html>
    (fetched 2026-11-10; carried forward). Methodological only; load-bearing for §3.12's
    circularity caveat: right-truncated counts "will typically show a decline in the number of
    reported observations in the most recent time points".
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>.
    **Deliberately NOT used this run**, because this run's parameters forbid taking current-outbreak
    figures from the web; the absence of that coherence check is recorded in §3.12.
14. **US CDC, Center for Forecasting and Outbreak Analytics, "Behind the Model: Nowcasting"** —
    <https://www.cdc.gov/cfa-behind-the-model/php/data-research/nowcasting.html> (**re-fetched
    2026-12-22; unchanged**). Methodological only, and load-bearing for §4.1 and §4.3, quoted
    verbatim: recent data are *"right truncated"*, so *"a truncation distribution is included in the
    model, which adjusts results"*; *"Delays may also vary over time and between locations"*; and
    *"These include day of week and holiday effects, and differences in reporting between population
    groups or health facilities."*
15. **Altmejd A., Rocklöv J., Wallin J., "Nowcasting Covid-19 statistics reported with delay: a
    case-study of Sweden", arXiv:2006.06840** — <https://arxiv.org/abs/2006.06840> (fetched
    2026-12-08; carried forward). Methodological only, and the direct basis for §4.3: delays
    *"exhibit a weekday and holiday pattern that need to be accounted for to draw conclusions from
    the data"*.
16. **`surveillance` R package, `nowcast()` reference manual (CRAN)** —
    <https://search.r-project.org/CRAN/refmans/surveillance/html/nowcast.html> (fetched 2026-12-15;
    carried forward, and surfaced again by this run's search). The published warrant for treating a
    delay distribution that changes inside the estimation window: *"the delays are subject to a
    delay distribution, which may, or may not, vary over time"*, with change-point methods for
    *"speed-ups in the reporting process"*. Its own caveat — that change-point modelling *"should be
    used only when detailed information about changes in the delay distribution is available"* — is
    why `THROTTLE_ATTRIB_DAMP` stays damped and both readings are carried.

Two bounded web searches were run on **2026-12-22**:
`nowcasting reporting delay right truncation holiday effect surveillance December 2026 method`,
which returned general nowcasting methodology (refs 3, 14, 16 and a CDC training transcript stating
that weekend and holiday reporting adjustments are possible while unexpected disruptions are not
well captured — directly relevant to §4.3 and to the strike of §3.5); and
`Bundibugyo Ebola DRC 2026 nowcast reporting delay estimate December right truncation`, which again
surfaced **no public nowcast, delay-distribution or right-truncation correction for this outbreak** —
only WHO AFRO, WHO DON and ECDC situation-report mirrors. **No current-outbreak figure from any
search result is used anywhere in this forecast.**

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, bed-occupancy shares and throughput proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model code;
where an in-repo source mixed such content with a population-level finding (for example
treatment-centre stock-out or vaccination-logistics reporting), only the facility-network
availability share was taken. `pharma_summary.json` was read far enough to establish that its recent
content is treatment-protocol and vaccination-logistics material and was then **excluded from this
analysis entirely** (§2.5).

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-12-22_nowcast_delay_model.py
```

is deterministic (seed 20261222) and re-creates
`forecasts/future_underreporting/2026-12-22_full.csv` byte for byte. It asserts, in this order:

* **the derived frame**: `anchor_date` = 2026-12-18 with 13 566 / 6 800; that **2026-12-19 carries
  no cumulative case or death value** while its isolation census (909) is present;
  `current_week_ending` = 2026-12-20 and a Sunday; the cohort week Mon 14 – Sun 20 December; the
  four horizon week endings 2026-12-27 / 2027-01-03 / 2027-01-10 / 2027-01-17;
* **the pipeline-hole inventory**, and that all five series-published cohort days carry both
  metrics;
* **no revision**: the ten values the previous run quoted — including its own anchor — are unchanged;
* **five reconciliation axes** (6/6 community+CTE, 5/5 and 5/5 series-vs-narrative on the days the
  series publishes, 6/6 provincial sums, 6/6 North Kivu channel sums) and the Ituri specimen-origin
  identity on 3/3 days, and that the narrative day table sums to 359 / 208;
* every fraction ∈ [0, 1] on **every draw** and in the written file, to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.839, deaths 0.887);
* the holiday deferral is applied only to bins from day 10 onward, so `u0` is **provably** untouched
  by it (10 > 6), and the deferred CDF is forced monotone across all thresholds;
* 18 data rows, header **byte-identical** to `2026-12-15_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines, 3 717 bytes;
* `horizon_week_ending` = `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`; `country` = `DRC`, `forecast_date`, `anchor_date` and
  `current_week_ending` constant across all 18 rows;
* the file re-read from disk after writing and re-validated independently of the script.
