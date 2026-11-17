# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-17 (Tuesday) · **information cutoff** the repository as it stands on
2026-11-17 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-11-15 (epi week 46, Mon 9 Nov – Sun 15 Nov 2026)
**anchor_date** 2026-11-14 (Saturday) · **anchor** 11 376 confirmed cases / 5 568 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-11-17_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-11-10 file; 3 717 bytes)
**Model code** `reasoning/code/2026-11-17_nowcast_delay_model.py`
(standard library only; 120 000 parameter replicates, seed 20261117, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~1 min)
**Prior run scored against** `forecasts/future_underreporting/2026-11-10_full.csv` and
`reasoning/2026-11-10_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the previous profile is read from the repository and scored inside the script
(§11 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 46: of the DRC cases and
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

**Everything the previous run banked as deteriorating came back, and the queue moved one step
downstream.** Contact follow-up recovered **79.80 % → 82.60 %** on the Mon–Sat mean (+2.80 pp after
last week's −4.58 pp); Ituri's IPC ring opening went from a pooled **69.7 % to 79.6 %**, touching
47/47 on 12 November; the **262 validated suspects left uninvestigated on 6 November cleared
entirely** and alert verification went back to 99.6–100 %; the Viadana strike front in Bas-Uele was
**formally lifted on 13 November**; and the laboratory network expanded hard — **594.2 samples a day
against 460.0, positivity 13.65 % → 11.24 %, tests per confirmed case +21.4 %**. Against that, the
problem has migrated from the front end to the **confirmation queue and the post-mortem channel**:
on the anchor day **118 of North Kivu's 250 samples were still being processed** (1.0 % two days
earlier) and the **Yakoma laboratory was non-operational, blocking 51 samples and preventing any
sampling in Nord-Ubangi at all**; the **suspect isolation census jumped 1 025.6 → 1 386.2 (+35.2 %)**
while confirmations stayed flat; **post-mortem samples ran at 15–27 % positivity against 4–12 % for
living suspects**, the in-repo summary concluding that "a large share of infections is still being
ascertained only after death"; and **Ituri's contact register halved in a single day
(11 510 → 5 298, −54 %)**, taking the national base down 23.5 %. On the death side the two metrics
parted company for the first time in this run series: **cases are flat (×0.995 Mon–Sat) while deaths
are clearly rising (×1.086)**, which reverses the sign of the dynamical-bias correction for deaths.
Ituri's burial completion recovered **58.9 % → 61.75 %** but Tshopo's burial channel **failed
completely on five named days**, and Ituri's own post-mortem swab indicator **contradicts itself**
(printed failure shares 12–20 % against raw counts implying 50–83 %), so it is read as uninformative.
Meanwhile the **+314 Ituri harmonisation is 17 days parked** and Ituri's **493 deaths "to be
allocated" have not moved in 27 days**.

Net: **cases `unreported_this_week` 0.802 → 0.800 with the tail essentially flat (`s4`
0.134 → 0.133); deaths 0.883 → 0.885, tail 0.217 → 0.225.** The case headline barely moves because
seven shortening channels and seven lengthening channels very nearly cancel; the death tail moves
because the lumpy channel acquired a second, independent stalled instance.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°184 (reporting day 14 Nov) records 60 new confirmed cases and 36 confirmed deaths across Ituri, Nord-Kivu, Haut-Uélé and Tshopo; the outbreak remains active in eight provinces, 68 of 178 health zones (38.2 %), 248 of 3 104 health areas |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-11-14** (176 dated rows). Last row **11 376 / 5 568**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-11-14** (Saturday).
* **`current_week_ending` is derived from the calendar.** The rule is *the latest Sunday on or
  before `forecast_date`*. 2026-11-17 is a Tuesday, so that Sunday is **2026-11-15**, which the
  script asserts to be a Sunday. The cohort is therefore the seven days
  **Mon 9 Nov – Sun 15 Nov 2026 (epi week 46)**, and the week extends **one day past the anchor**,
  exactly as the contract anticipates. `days_from_anchor`: horizon 0 = +1 d; +1..+4 = +8, +15, +22,
  +29 d. The script asserts the four horizon week endings are **2026-11-22 / -29 / 2026-12-06 /
  -13**, i.e. the first four Sundays strictly after `forecast_date`.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror reports
  `downloaded_this_run: false` for every column while nevertheless carrying `latest_date`
  **2026-11-14** on cases (11 376), deaths (5 568), recoveries (3 083) and the isolation census
  (1 681). The anchor day's INSP source is SitRep **N°184**
  (`insp_fallback`: `2026-11-14_INSP_report.pdf`).
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — a **sixth**
    consecutive week. Durable, not lagging.
  * `2026-11-02` **has still no row at all** in the series. Last week's "double blackout" did
    **not** fill, which confirms the prior run's diagnosis that it was a hole and not a lag.
  * **The cohort week itself is clean.** All six published days (9–14 Nov) carry both metrics, no
    blank cell, and `github_parser_conflicts` records **nothing after 2026-11-06**. This is the
    cleanest cohort week of the run series, which matters for *evidence quality* even though the
    evidence itself is mixed.
* **The series never revises.** The script asserts that every value the previous run quoted is
  unchanged: 2026-10-30 still carries the **pre-harmonisation 5 058**, 2026-10-31 still 10 467 /
  5 103, 2026-11-07 still 10 920 / 5 323. This is structural and load-bearing for §7: *backfill can
  only ever appear as an addition to a **later** reporting week, never as a correction to the week it
  belongs to*, so occurrence-date backfill is invisible in this series by construction.
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession** (log still ends
  2026-10-05).
* `report_history` in `spread_summary.json` and `npi_summary.json` now runs through
  `date_report 2026-11-15`, `file_name 2026-11-14_INSP_report.pdf`: the qualitative summaries cover
  the anchor day.

### 2.2 The 29 October Ituri harmonisation — still parked, 17 days on, and now with a sibling

`context_summary` **342** (last report 2026-11-01, unchanged this week): the 29 October
harmonisation between the national data-management pillar and the Ituri provincial incident-
management system covered **97 % of the province's health zones** and raised Ituri's cumulative
deaths **3 436 → 3 750 (+314)**. SitRep N°169 (30 Oct) printed national **5 372** at CFR 51.6 %;
SitRep N°170 (31 Oct) printed **5 103**. The script asserts both chains:

```
5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372     <- printed, then withdrawn
5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103     <- the chain the series carries
```

The national death chain across every reporting day for which the previous day is published reads

```
31Oct:+45  01Nov:+23  04Nov:+32  05Nov:+37  06Nov:+35  07Nov:+21
08Nov:+31  09Nov:+33  10Nov:+46  11Nov:+38  12Nov:+34  13Nov:+27  14Nov:+36
```

— smooth, 21–46 a day, **no step anywhere**, with the national CFR printed **48.7–48.9 %** on every
reporting day of the cohort week (`spread_summary` entry 0, SitReps N°179–184). **The +314 has not
re-entered.** It is **5.6 %** of the national cumulative confirmed deaths (314 / 5 568) and
**1.47×** one whole week of national death reporting (314 / 214), parked for **17 days**. The
overdue counter 22 Jul → 15 Nov is now **116 days** (109 last week); the one harmonisation actually
observed to arrive took **99 days**.

**New this run — a second, independent stalled channel.** `context_summary` **67** (reporting day
12 Nov): the Ituri health-zone table **again carries 493 confirmed deaths as "to be allocated"** —
deaths that occurred in the province's treatment centres and are still awaiting classification by
health zone — **the same figure as on 16 October, i.e. unchanged for 27 days**, about 13 % of the
province's confirmed deaths. Those deaths *are* in the national cumulative, so this does **not**
move the count; it is independent evidence that **retrospective death processing in the epicentre is
stalled**, which is precisely the channel `q_deaths` and `b_h` price.

**This still cuts both ways.** It is strong evidence that a lumpy channel exists and resolves very
slowly (raises `q_deaths`, lengthens `b_h`). But an exercise the national pipeline has now declined
for seventeen days may end as **never-reported** rather than late-reported — the *other* task. That
is why this run's `q_deaths` raise is **+2.5 %**, a third raise smaller than the last (§4.2).

### 2.3 The cohort week reconciles on three axes — 7 of 7 days on each

Daily figures from `spread_summary.json` entry 0 (the DRC country record, daily INSP narrative,
SitReps N°178–184); sample totals from `npi_summary.json` entry 5 and `context_summary` entry 265.
They are embedded in the script as a table and then **checked against the series**, not trusted.

| day | SitRep | new cases | new deaths | community | intra-CTE | samples |
|---|---|---|---|---|---|---|
| Sun 8 Nov | N°178 | 70 | 31 | 22 | 9 | 614 |
| Mon 9 Nov | N°179 | 52 | 33 | 19 | 14 | 557 |
| Tue 10 Nov | N°180 | 72 | 46 | 30 | 16 | 603 |
| Wed 11 Nov | N°181 | 83 | 38 | 28 | 10 | 647 |
| Thu 12 Nov | N°182 | 57 | 34 | 19 | 15 | 602 |
| Fri 13 Nov | N°183 | 62 | 27 | 14 | 13 | 485 |
| Sat 14 Nov | N°184 | 60 | 36 | 14 | 22 | 634 |

1. **Community + intra-CTE = the day's confirmed deaths, exactly, on 7 of 7 days**
   (22+9=31, 19+14=33, 30+16=46, 28+10=38, 19+15=34, 14+13=27, 14+22=36). Asserted.
2. **Laboratory positives of the day = the day's new confirmations on 7 of 7 days**
   (70/614, 52/557, 72/603, 83/647, 57/602, 62/485, 60/634). Asserted.
3. **Series increment = narrative new count on 7 of 7 days**, with no ±1 differences anywhere.
   Asserted.

The table spans Sun 8 Nov — EW45's Sunday, **now observed** — through Sat 14 Nov. The cohort's own
Sunday, **15 November, is unobserved**: that is the whole of this week's missing evidence.
`cum(14 Nov) − cum(8 Nov)` = **386 cases / 214 deaths** over the six published cohort days.

### 2.4 Qualitative summaries used

`context_summary` **18** (contact follow-up), **19** (points of entry/control), **29** (laboratory
network, supplies, pending samples), **62 / 365** (treatment-centre occupancy and care outside the
network), **63 / 70** (safe burials and post-mortem swabbing), **67** (the 493 unallocated deaths),
**150** (Haut-Uélé reporting), **189 / 206 / 261 / 262 / 376** (security and resistance), **194 /
242 / 265 / 274 / 341** (surveillance data quality, positivity, denominators), **225** (Sud-Ubangi),
**237** (Ituri rings), **342** (the harmonisation), **371 / 372** (strikes and payment arrears);
`npi_summary` **0** (alert cascade), **4** (burials), **5** (laboratory throughput), **13** (points
of control), **112 / 113** (Tshopo), **226** (Bafwasende suspension).
`pharma_summary.json` was **deliberately not used**: its recent content is clinical and
treatment-protocol material, which falls outside this task's safety boundary, and nothing in it is
needed for a reporting-delay estimate.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments: the metrics part company

| week ending | Δcases 7 d | Δdeaths 7 d | **Δcases Mon–Sat** | **Δdeaths Mon–Sat** |
|---|---|---|---|---|
| 2026-10-18 | 486 | 221 | 389 | 180 |
| 2026-10-25 | 508 | 285 | 412 | 239 |
| 2026-11-01 (EW44) | 472 | 239 | 407 | 216 |
| 2026-11-08 (EW45) | **458** | **228** | 388 | 197 |
| **2026-11-15 (EW46)** | — | — | **386** | **214** |

Like-for-like Mon–Sat: **cases ×0.9948 (−0.5 %), deaths ×1.0863 (+8.6 %)**. Last week both metrics
fell; this week cases are flat and deaths are clearly rising. **This is the first week of the run
series in which the two metrics move in opposite directions**, and it flips the sign of the
dynamical-bias correction on the death side.

**Dynamical-bias consequence.** Charniga et al. 2024 (§9 ref 4): "during the increasing phase of an
epidemic, patients with short delays are overrepresented in the recent data"; "when the epidemic is
decreasing, patients with long delays are overrepresented". The model applies
`DYNBIAS_PER_PCT = 0.104 %` of **lengthening** per 1 % weekly **rise** (and shortening per 1 % fall),
capped at 1.2 %:

```
cases : 0.104 x (-0.52) = -0.05 %       deaths : 0.104 x (+8.63) = +0.90 %
```

**Caveat carried from last run:** part of the *report-date* movement may itself **be** a change in
the delay rather than in occurrence, in which case the correction partly cancels a signal it should
not. The coefficient is held small and §8's growth interval is kept wide for that reason.

### 3.2 Laboratory throughput: a large expansion from a denominator that no longer means the same thing

Like-for-like Tue–Sat (five published days each side):

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW45 Tue–Sat (3–7 Nov) | 2 300 | 460.0 | 314 | 13.65 % | **7.325** |
| **EW46 Tue–Sat (10–14 Nov)** | **2 971** | **594.2 (+29.2 %)** | 334 | **11.24 % (−2.41 pp)** | **8.895 (+21.4 %)** |

More tests, lower positivity, more tests per confirmed case: the **expansion** signature, pointing
to a **shorter** confirmation delay. The direction history is EW38 long → EW39 short → EW40 long →
EW41 short → EW42 short → EW43 short → EW44 long → EW45 short → **EW46 short**, i.e. **direction run
length 2**, so the standing damping rule `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run_length − 1))` gives
**0.60**.

**The magnitude rule had to be fixed, and this is the methodological change of the run.** The prior
rule was linear at **0.392 % of shortening per 1 % of tests-per-confirmed-case** (the coefficient
implied by the 2026-11-10 run's own −2.00 % for +5.1 %). Fed this week's **+21.4 %** it returns
**−8.40 %** — about five times the largest move the series has ever made. Two reasons to cap it:

* **The denominator is no longer comparable.** The published sample totals now openly mix **new
  suspect samples with control re-samples and post-mortem samples**: North Kivu 9 Nov **131 new,
  65 re-samples, 54 from deaths**; 13 Nov **78 new, 35 re-samples, 37 deaths**; Ituri 12 Nov **29 of
  230 are re-samples** (`npi_summary` 5). Virological follow-up is not case-finding, so
  tests-per-confirmed-case overstates the expansion in case ascertainment.
* **The mapping saturates.** A network already reporting >5 000 samples/day of capacity does not
  halve its turnaround by adding 30 % more runs when the binding constraints are sampling,
  transport and power — all three of which are *named as binding* inside the cohort week.

So `LAB_TPC_CAP = 8.0 %` is introduced, and `ADJ_CASES_LAB = −0.392 × min(21.4, 8.0) × 0.60 =
−1.88 %`. §8 prices the cap explicitly: removing it moves the headline by only −0.007.

**The other half of the laboratory story points the opposite way.** On the **anchor day**
(14 November) `context_summary` 29 and `npi_summary` 5 record that **118 of North Kivu's 250 samples
were still being processed (47 %)**, that the **Yakoma laboratory in Nord-Ubangi was
non-operational, blocking 51 pending samples and preventing any sampling in the province at all**,
and that Bas-Uele sent no sample to Isiro. On 12 November the comparable North Kivu figure was
**3 of 309 (1.0 %)**, so this pool **opened inside the cohort week**. This is the most direct
right-truncation evidence of the week — a named, counted, unresolved pool sitting exactly at the
edge of the observation window — and it is carried as `ADJ_CASES_PENDING = +0.90 %`, with the
equipment and consumable failures (Kisangani in stock-out of buffer and near stock-out of diesel on
11 Nov; Tshopo pre-stock-out of diesel and persistent invalid swabs on 8 Nov) carried separately as
`ADJ_CASES_LABSUPPLY = +0.30 %`.

**And a structural one.** `context_summary` 265 records for 11–14 November that **post-mortem
samples run at 15–27 % positivity in North Kivu and 19.2 % in Ituri against 4–12 % for new living
suspects on the same days**, the summary's own conclusion being that "a large share of infections is
still being ascertained only after death". A case first ascertained at death carries the
**onset-to-death delay plus the swab delay**, not the onset-to-test delay. Carried as
`ADJ_CASES_PMASCERT = +0.60 %`.

### 3.3 The front-end cascade: a broad recovery, on a visibly shrinking base

**Contact follow-up** (`context_summary` 18, `npi_summary` 3), national daily % seen, Mon–Sat:

| | Mon | Tue | Wed | Thu | Fri | Sat | mean |
|---|---|---|---|---|---|---|---|
| EW45 (2–7 Nov) | 84.4 | 83.9 | 82.7 | 82.6 | 75.4 | 69.8 | **79.80 %** |
| **EW46 (9–14 Nov)** | 79.7 | 85.5 | 80.9 | 82.6 | 83.8 | 83.1 | **82.60 %** |

**+2.80 pp**, reversing last week's −4.58 pp. **But the base collapsed inside the week**
(`context_summary` 242): contacts under follow-up fell **33 828 → 25 864 (−23.5 %) in a single
day**, driven by **Ituri 11 510 → 5 298 (−54 %)**, with North Kivu 19 127 → 17 074. Whether that is
a register clean-up or a loss of visibility is **not determinable from the permitted evidence**, and
the two readings have opposite implications. The damping on this channel is therefore cut
**0.70 → 0.50**: `ADJ_CASES_CFU = −0.40 × 2.80 × 0.50 = −0.56 %`. The register collapse itself is
carried as a **separate lengthening** channel, `ADJ_CASES_CONTACTBASE = +0.70 %`: contacts under
follow-up are the fastest route from onset to test, and a halved register in the epicentre removes
that route for part of the cohort.

**Alert cascade** (`npi_summary` 0):

| day | notified | verified | validated | investigated | transferred (of investigated) |
|---|---|---|---|---|---|
| 10 Nov | 4 157 (7 prov) | 99.8 % | 563 | 562 (99.8 %) | 306 (54.4 %) |
| 11 Nov | 4 429 (6 prov) | 99.6 % | 525 | 522 (99.4 %) | 267 (51.1 %) |
| 12 Nov | 2 390 (6 prov) | 100 % | 349 | 349 (100 %) | 210 (60.2 %) |
| 13 Nov | 4 384 (7 prov) | 100 % | 612 | 612 (100 %) | 277 (45.3 %) |
| 14 Nov | 4 108 (6 prov) | 100 % | 394 | 394 (100 %) | 172 (43.7 %) |

**EW45's named backlog has cleared**: the 262 validated suspects left uninvestigated on 6 November,
the 92.3 % verification and the narrative/table contradiction are all gone, with investigation
coverage 99.4–100 % and verification back to 99.6–100 %. `ADJ_CASES_INVESTBACK = −0.90 %` exactly
reverses the prior run's +0.90 % for the same, now-resolved, event. Against that, **transfer within
24 h slipped**: mean **50.9 %** this week against WHO's **53.1 %** for 26 Oct – 1 Nov and 54.9 % the
week before, so `ADJ_CASES_TRANSFER = 0.16 × 2.2 = +0.35 %`.

**IPC ring opening** (`context_summary` 237): Ituri pooled **(47+31)/(47+51) = 79.6 %** across the
two days with ring counts (47/47 on 12 Nov, 31/51 on 14 Nov) against EW45's pooled **62/89 =
69.7 %** — **+9.9 pp**. `ADJ_CASES_RING = −0.10 × 9.9 × 0.70 = −0.69 %`.

**Strikes** (`context_summary` 371, 372, 339): **one front formally lifted** — the four points of
control of the Viadana health zone in Bas-Uele (PK12 Isiro, Nawiwi, Zambasende, PK7) **officially
resumed on 13 November** after talks, ending a standstill that had lasted since the strike began.
Offsetting it, **three Ituri crossings (Base Yedi, Pont Shari, Bavamazuwa 2) went on strike over
unpaid September and October bonuses** and the **Kasenyi treatment-centre providers remained out on
8–13 November**. `ADJ_CASES_STRIKES = −0.30 %`: a **partial** unwind of last week's +1.10 %.

**Security** (`context_summary` 189, 206, 261, 262, 376; `npi_summary` 226): no **new** stoppage
opened. Bafwasende's suspension is confirmed for 7–9 November and thereafter appears as
"persistent insecurity and threats" rather than a declared stoppage; **Avakubi** and **Butuhe**
remain closed (Butuhe about seven weeks); but on 13 November **three of four notified resistances
were broken** and the **Governor convened the partners and the Bafwasende notability** to end the
crisis. `ADJ_CASES_SECURITY = −0.20 %`: a small partial unwind of last week's +1.00 %.

**Points of control** (`context_summary` 19, `npi_summary` 13): **none** of the suspected cases
detected at crossings was transferred to a transit or treatment centre on 13 or 14 November **in any
province (0 % everywhere)**; none of the bodies intercepted at Ituri's crossings was swabbed or
secured on 12, 13 or 14 November; and on 14 November Ituri's **narrative reports 23 living alerts
and 14 lifeless bodies while its indicator table records 5 and 3**. `ADJ_CASES_POE = +0.25 %`.

**The unclassified-suspect queue** (series column `national_suspected_cases_in_isolation`, a
**stock**): Tue–Sat mean **1 025.6 → 1 386.2 (+35.2 %)** while confirmations stayed flat. It is also
**volatile** (651 on 9 Nov against 1 681 on 14 Nov) and its definition **visibly widened inside the
week**: North Kivu reports **252 of 604 patients cared for outside the treatment and transit
centres** on 10 November and Bas-Uele **23 suspects isolated in ordinary health establishments**
(`context_summary` 62). It is therefore **capped at `ISO_CAP = 10 %` and damped `ISO_DAMP = 0.60`**:
`ADJ_CASES_ISOQUEUE = 0.09 × 10.0 × 0.60 = +0.54 %`.

### 3.4 The batch channel: the running-median bound

The **Nowcast-It running-median rule** (Tariq et al. 2025, §9 ref 1: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 6–8 November as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW46 (6 d) | 52, 72, 83, 57, 62, 60 | 0, 20, 13, 0, 0, 0 | **33 / 386 = 0.085** |
| deaths EW46 (6 d) | 33, 46, 38, 34, 27, 36 | 2, 15, 5, 0, 0, 2 | **24 / 214 = 0.112** |

Both are ordinary daily wiggle on bases near 60 and 35, not batch dumps; the bound is loose. **No
reconstruction was needed this week** — unlike EW45, where the missing 2 November would have doubled
the naive bound. As in every week since July, the rule remains **blind to the real death batch**,
because the +314 was withdrawn before it settled and so never entered the series the rule operates on.

### 3.5 Deaths: the community channel

(`context_summary` 19, 63, 70, 341; `npi_summary` 4, 112, 113)

* **Ituri safe-burial completion**: EW45 **58.9 %** (4 Nov, the week's only published reading) →
  EW46 **66, 63, 59, 59 % (9, 12, 13, 14 Nov), mean 61.75 %** — **+2.85 pp**, but still **10.8 pp
  below** EW44's 72.5 % (31 Oct). `ADJ_COM_BURIAL = −0.28 × 2.85 × 0.70 = −0.56 %`.
* **Ituri post-mortem swab completion — the indicator does not reconcile with itself.** INSP's
  *printed failure shares* are 18 % (9 Nov), 12 % (12 Nov), 20 % (13 Nov), 20 % (14 Nov), implying
  **80–88 % completion**, a large improvement on EW45's 69.0 %. Its *raw swabbed/failure counts* for
  the same days are **38/8 (82.6 %), 23/23 (50.0 %), 44/23 (65.7 %)**, mean **66.1 %** — a slight
  deterioration. The two readings of the same published indicator point opposite ways on the same
  days. **`ADJ_COM_SWAB` is therefore set to zero** and the ambiguity is carried into `s_com`
  instead of into `m_com`.
* **Tshopo: total failure on five named days.** 0 of 10 alerts (9 Nov); 0 of 7 with no body swabbed
  and three postponed (11 Nov); nine failures with no body swabbed (12 Nov); 0 of 5 (13 Nov); five
  bodies left unswabbed (14 Nov) — attributed to the **non-execution of the provincial decree** and
  to community and family resistance. The in-repo summary's own words: "**the deaths of the day
  again escape laboratory ascertainment**". `ADJ_COM_TSHOPO = +0.80 %` (held well below the
  face-value signal because part of that mass is **never-reported**, the other task's).
* **North Kivu**: postponements **25/day (4 Nov) → 16, 15, 20 (12–14 Nov)**, so the queue
  **shortened** (`ADJ_COM_NK_QUEUE = −0.25 %`); but **six bodies (13 Nov) and two (14 Nov) were
  "secured without a swab"** at Mabalako, Vuhovi and Manguredjipa — a **new named leak**, since a
  body secured without a swab cannot become a confirmed death that day
  (`ADJ_COM_NK_NOSWAB = +0.30 %`).
* **Haut-Uélé and Bas-Uélé**: Haut-Uélé completed 5 of 7 alerts twice with failures attributed to
  community resistance; Bas-Uélé carried out **no burial by its dedicated teams on 12, 13 or 14
  November** though it swabbed 22 bodies at Dakwa and Buta. `ADJ_COM_HU_BU = +0.20 %`.
* **Points of control**: 0 % of the bodies intercepted at Ituri's crossings swabbed or secured on
  12–14 November, and on 12 November a body travelling Mongbwalu → Bunia **crossed the Mudzi Bala
  barrier uncontrolled amid threats against the providers**. `ADJ_COM_POE_BODIES = +0.25 %`.
* **Community share of confirmed deaths**, like-for-like Tue–Sat: EW45 **97/159 = 61.0 %** →
  EW46 **105/181 = 58.0 %**, **−3.0 pp** (Mon–Sat EW46 is 124/214 = 57.9 %). `w_com` is re-centred
  down to **U(0.545, 0.655)**, mid **0.600**.

### 3.6 Deaths: the intra-CTE channel

(`context_summary` 62, 365, 371, 372; `npi_summary` 0)

* **Capacity eased.** North Kivu treatment-centre occupancy **41 % (13 Nov) and 35 % (14 Nov)** —
  "the saturation of early November has receded". `ADJ_CTE_OCCUPANCY = −0.35 %`.
* **But care is happening outside the network.** 252 of 604 patients (10 Nov), 212 of 540 (11 Nov),
  227 (13 Nov) and 153 (14 Nov) were **cared for outside a treatment or transit centre** in North
  Kivu; Bas-Uélé keeps 23–25 suspects in ordinary health establishments; Nord-Ubangi has **no
  treatment centre at all**. A death outside the formal network is slower to register as an
  intra-CTE death. `ADJ_CTE_OUTSIDE = +0.60 %`.
* **A treatment centre is on strike.** The **Kasenyi** providers (Ituri) were out over non-payment
  on 8–13 November, "part of the epicentre's treatment capacity remains at a standstill".
  `ADJ_CTE_STRIKE = +0.40 %`.
* **The census surge**, capped and damped as in §3.3, with the coefficient cut from the prior run's
  0.31 to **0.20** to avoid double counting with `ADJ_CTE_OUTSIDE` (the prior coefficient was fitted
  on ±4 % census moves): `ADJ_CTE_CENSUS = 0.20 × 10.0 × 0.60 = +1.20 %`.
* **Partial unwind of last week's non-reporting flag.** The 71 %/79 % North Kivu case-management
  completeness flag is **not renewed** inside the cohort week. Because non-renewal is weak evidence,
  only a quarter of last week's +1.20 % is released: `ADJ_CTE_NONREPORT = −0.30 %`.

### 3.7 The Sunday-share rule, now scorable — and it passed

| week ending | Sunday share, cases | deaths |
|---|---|---|
| 2026-10-11 | 19.0 % | 19.3 % |
| 2026-10-18 | 20.0 % | 18.6 % |
| 2026-10-25 | 18.9 % | 16.1 % |
| 2026-11-01 (EW44) | 13.8 % | 9.6 % |
| **2026-11-08 (EW45)** | **15.3 %** | **13.6 %** |

The 2026-11-10 run drew the Sunday share over **U(0.11, 0.20), centre 0.155** and completed EW45 at
**459 cases / 233 deaths**. EW45's Sunday is now observed — **70 cases / 31 deaths** — giving a
realised week of **458 / 228** and shares of **15.3 % / 13.6 %**. **Completion errors +0.2 % and
+2.2 %**, against the run before's +5.1 % / +10.0 %. **The rule is kept unchanged**: a rule that has
just scored well is not re-fitted.

### 3.8 What the permitted evidence does **not** let me assess

* **No reporting triangle and no published onset-date curve for this outbreak**, so the delay PMF is
  *specified*, not *estimated*. **This remains the dominant uncertainty**, and it is why §4.1's
  priors are wide and why §8's sensitivity grid matters more than the point medians.
* **No turnaround-time series.** WHO still names turnaround-time data capture as a network gap, so
  the single most direct measurement of `m` is absent; §3.2 is a *proxy*.
* **No onset-to-report or death-to-report gap** is published by INSP or WHO for this outbreak.
* **The sample totals cannot be decomposed.** They are "of the laboratories that transmitted their
  data" and mix new, control re-sample and post-mortem specimens in proportions that change daily.
  Hence `LAB_TPC_CAP` — a cap, not a correction, because the correction cannot be computed.
* **The contact, alert and burial denominators are not comparable day to day.** The alert table
  covered 6 or 7 of 8 provinces on different days of the cohort week; Haut-Uélé's alert indicators
  were carried as zero on 12 November although it transmitted contacts and 12 of its 13 points of
  control reported; Sud-Ubangi dropped in and out; the national contact base fell 23.5 % in a day.
  **Whether Ituri's −54 % is a register clean-up or a loss of visibility is not determinable from
  the permitted evidence**, and the two readings have opposite implications for the delay. The model
  carries both directions as separate damped parameters rather than choosing.
* **Ituri's own swab indicator contradicts itself** (§3.5), so the single most direct death-side
  ascertainment measure is unusable this week.
* **The cohort week's Sunday (15 November) is not observed at all**, so the week's own completion is
  an inference — though the completion rule has now scored well once.
* **Circularity.** Part of any week-on-week movement in the *report-date* series may itself *be* a
  change in the delay rather than in occurrence. The dynamical-bias coefficient is held small
  (−0.05 % / +0.90 %) and §8's growth interval kept wide for this reason.
* **Whether the +314 ever re-enters the national cumulative is unknown.** If it never does, that
  mass is **never-reported** (the other task), not late-reported, and `q_deaths` is too high. No
  in-repo source settles it seventeen days on.
* **Strike, security, supply and payment-arrears effects cannot be separated** from one another;
  they are carried as separate named parameters only because they are reported as separate causes.
* **Never-reported is out of scope here, and EW46 supplies fresh examples**: the Yakoma samples that
  could not be *taken* at all, and Tshopo's unswabbed bodies. They belong to the separate
  underreporting task.
* **No public coherence check was fetched.** The run parameters forbid taking any current-outbreak
  figure from the web, so the ECDC and WHO figure pages used by earlier runs were deliberately not
  consulted. The series therefore stands unchecked against the public record; that is a stated cost
  of the instruction, not an oversight.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and
nowcasting benchmarks (§9), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 9 Nov … 6 = Sun 15 Nov,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW46's own report iff `j + D <= 6` (the report covering through Sun 15 Nov); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261117**. The script asserts both
identities and the pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median and
the target built from the **rounded** published `u0` and `l_k` medians. This makes the identities
exact **in the written file** while preserving the Monte Carlo interval widths; the cross-row
ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within
each row re-imposed after that. The shifts this run (printed by the script) are
**cases +0.0014, +0.0076, +0.0082, +0.0078** and **deaths +0.0014, +0.0027, +0.0034, +0.0045** for
k = 1…4. The **raw** Monte Carlo medians of `still_unreported_+4` are therefore **0.1252** (cases)
and **0.2205** (deaths) against the published **0.133** and **0.225**; last run's raw values were
0.1263 and 0.2150. **On the raw medians the case tail is flat (−0.001) and the death tail thickened
(+0.0055)** — so this run's tail move is real on the death side and absent on the case side, not an
artefact of the rounding shift.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h |
|---|---|---|---|---|
| **DRC cases** | U(4.873, 8.389) | U(0.78, 1.28) | U(0.044, 0.147) | U(56, 116) |
| **DRC deaths — community** | U(9.046, 14.077) | U(0.96, 1.46) | U(0.0769, 0.2204) | (same) |
| **DRC deaths — intra-CTE** | U(6.782, 9.610) | U(0.56, 0.99) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.545, 0.655) | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally).

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-11-17_nowcast_delay_model.py`
(§5 of the script), and the script prints each contribution separately. **Every `ADJ_*` is a
week-on-week CHANGE applied multiplicatively to the 2026-11-10 band, not a level.**

| parameter | 2026-11-10 | **2026-11-17** | basis |
|---|---|---|---|
| cases `m` | U(4.92, 8.47) mid 6.70 | **U(4.873, 8.389)** mid **6.63** (**−0.95 %**) | **A near-wash built from fourteen separately named, separately damped channels, seven each way.** Shortening (−4.59 %): `ADJ_CASES_LAB` **−1.88 %** (expansion signature, −0.392 × min(21.4, **8.0**) × `LAB_WEIGHT` 0.60; §3.2); `ADJ_CASES_INVESTBACK` **−0.90 %** (the 262-suspect backlog of 6 Nov cleared; verification 92.3 % → 99.6–100 %; exactly reverses the prior run's +0.90 % for the same event); `ADJ_CASES_RING` **−0.69 %** (Ituri ring opening 69.7 % → 79.6 %, 0.10 %/pp damped 0.70); `ADJ_CASES_CFU` **−0.56 %** (contact follow-up +2.80 pp Mon–Sat, 0.40 %/pp damped **0.50**, cut from 0.70 because the base collapsed 23.5 % in a day); `ADJ_CASES_STRIKES` **−0.30 %** (Viadana's four points of control formally resumed 13 Nov, offset by three Ituri crossings newly out and Kasenyi still out — a **partial** unwind of +1.10 %); `ADJ_CASES_SECURITY` **−0.20 %** (no new stoppage; 3 of 4 resistances broken 13 Nov and a Governor-level mediation — a partial unwind of +1.00 %); `ADJ_CASES_DYNBIAS` **−0.05 %** (cases −0.5 % w/w). Lengthening (+3.64 %): `ADJ_CASES_PENDING` **+0.90 %** (118 of North Kivu's 250 anchor-day samples still being processed, against 1.0 % on 12 Nov, plus 51 blocked at Yakoma); `ADJ_CASES_CONTACTBASE` **+0.70 %** (Ituri's contact register halved in a day, 11 510 → 5 298); `ADJ_CASES_PMASCERT` **+0.60 %** (post-mortem positivity 15–27 % against 4–12 % for living suspects; "a large share of infections is ascertained only after death"); `ADJ_CASES_ISOQUEUE` **+0.54 %** (unclassified-suspect queue +35.2 %, capped at 10 % and damped 0.60); `ADJ_CASES_TRANSFER` **+0.35 %** (0.16 %/pp × 2.2 pp fall in the 24-h isolation/transfer share); `ADJ_CASES_LABSUPPLY` **+0.30 %** (Yakoma non-operational with no sampling at all in the province; Kisangani in stock-out of buffer); `ADJ_CASES_POE` **+0.25 %** (0 % of crossing-detected suspects transferred on 13–14 Nov in every province; Ituri's narrative and indicator table disagree 23/14 against 5/3). |
| cases `s` | U(0.78, 1.28) | **U(0.78, 1.28)** — **unchanged** | The stoppage set changed composition but not magnitude: Viadana and the investigation backlog came back, Yakoma and the North Kivu processing pool went out. Site-level, episodic, zero-reporting events remain the week's characteristic event, so the dispersion earned last week is neither added to nor given back. |
| cases `q` | U(0.045, 0.150) mid 0.0975 | **U(0.044, 0.147)** mid **0.0955** (−2 %) | The cohort week opened **no new hole**: six of six days published, itemised and reconciling on three axes, with no github/parser conflict. That releases part of last week's raise for the 2 Nov double blackout. Only part, because **2 Nov did not fill** and 2026-10-07/08 are blank for a **sixth** week — the durable holes are now confirmed durable. |
| deaths `m_com` | U(8.90, 13.85) mid 11.38 | **U(9.046, 14.077)** mid **11.56** (**+1.64 %**) | `ADJ_COM_DYNBIAS` **+0.90 %** (deaths +8.6 % w/w — the term flipped sign, and it is now the largest single contributor); `ADJ_COM_TSHOPO` **+0.80 %** (burial channel in total failure on five named days, "the deaths of the day again escape laboratory ascertainment" — held well below face value because part of that mass is never-reported); `ADJ_COM_NK_NOSWAB` **+0.30 %** (6 then 2 bodies "secured without a swab" at Mabalako, Vuhovi, Manguredjipa); `ADJ_COM_POE_BODIES` **+0.25 %** (0 % of bodies intercepted at Ituri's crossings swabbed or secured on 12–14 Nov; one crossed Mudzi Bala uncontrolled); `ADJ_COM_HU_BU` **+0.20 %**. Against: `ADJ_COM_BURIAL` **−0.56 %** (Ituri burial completion 58.9 % → 61.75 %, 0.28 %/pp damped 0.70); `ADJ_COM_NK_QUEUE` **−0.25 %** (postponements 25 → ~17/day). `ADJ_COM_SWAB` **0.00 %** — the indicator contradicts itself (§3.5). |
| deaths `s_com` | U(0.96, 1.44) | **U(0.96, 1.46)** | Upper end +0.02. Tshopo's total failure against Ituri's partial recovery is a **widening spread across provinces**, and the week's most direct ascertainment indicator disagrees with itself, which is dispersion the median cannot carry. |
| deaths `m_cte` | U(6.62, 9.38) mid 8.00 | **U(6.782, 9.610)** mid **8.20** (**+2.45 %**) | `ADJ_CTE_CENSUS` **+1.20 %** (census +35.2 %, capped at 10 % and damped 0.60, with the coefficient cut 0.31 → **0.20** to avoid double counting with `ADJ_CTE_OUTSIDE`); `ADJ_CTE_DYNBIAS` **+0.90 %**; `ADJ_CTE_OUTSIDE` **+0.60 %** (252 of 604, then 212 of 540, 227 and 153 patients cared for outside a treatment or transit centre; Bas-Uélé's suspects in ordinary establishments; Nord-Ubangi with none at all); `ADJ_CTE_STRIKE` **+0.40 %** (Kasenyi providers out 8–13 Nov). Against: `ADJ_CTE_OCCUPANCY` **−0.35 %** (North Kivu occupancy 41 % then 35 %, "the saturation of early November has receded"); `ADJ_CTE_NONREPORT` **−0.30 %** (the 71 %/79 % completeness flag not renewed — only a quarter of last week's +1.20 % released, because non-renewal is weak evidence). |
| deaths `s_cte` | U(0.56, 0.96) | **U(0.56, 0.99)** | +0.03. The census swung 651 → 1 681 inside one week on a definition that visibly widened. |
| deaths `w_com` | U(0.565, 0.675) mid 0.620 | **U(0.545, 0.655)** mid **0.600** | Like-for-like Tue–Sat community share of confirmed deaths **61.0 % → 58.0 %**, the first clear fall after three rises and a flat week. The prior run's small downward re-centring is **confirmed** and extended. |
| deaths `q` | U(0.075, 0.215) mid 0.1375→0.145 | **U(0.0769, 0.2204)** mid **0.1486** | Raised **2.5 %** — a **third consecutive decaying raise** (+8.0 %, +5.5 %, +2.5 %). Up: the +314 is confirmed real and confirmed unabsorbed for **17 days** (5.6 % of the national cumulative, 1.47× a week of death reporting), and a **second independent stall** surfaced — Ituri's **493 deaths "to be allocated", unchanged for 27 days**. Held down by the same facts read the other way: the longer INSP declines the exercise, the more of that mass may end **never-reported** — the other task's. |
| `b_h` | U(56, 109) | **U(56, 116)** | Re-anchored on the observed overdue interval: 22 Jul → 15 Nov = **116 days**, the 29 October batch still unsettled. Lower end unchanged, above van de Kassteele et al.'s D ≈ 42 d. Under the eventually-reported denominator the >+4-week residual is driven almost entirely by this tail, so `b_h` is drawn rather than fixed. **This mechanism is also the main driver of the `s4` drift flagged in §7, item 9.** |
| Sunday share (implied counts only) | U(0.11, 0.20) | **U(0.11, 0.20)** — **unchanged** | Scored and passed (§3.7): completion errors +0.2 % / +2.2 %. |
| `G` (implied counts only) | 0.94 on [0.80, 1.08] | **1.00 on [0.84, 1.16]** | Realised Mon–Sat ratios 0.995 (cases, inside but above centre) and **1.086 (deaths, just outside the upper edge)**. |

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-11-10 run |
|---|---|---|---|
| DRC cases | **11.51 d** | **14.81 d** | 11.62 / 14.79 |
| DRC deaths | **19.28 d** | **23.25 d** | 18.94 / 22.60 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§9 ref 5). **The comparable quantity is the routine
mean**, and this run's **11.51 d is −0.8 % from that point estimate** and inside the CI, as last
week's 11.62 d was. Nothing in the model targets 11.6; it is a coincidence of the evidence, not a
calibration, and the fact that it has now landed there twice from opposite directions is mildly
reassuring about the *level*.

The **mixture** mean of 14.81 d sits ~24 % above the CI's upper bound; that entire excess is the
lumpy channel, pinned to a route **observed to run 99 days and now 17 days unsettled on its second
instance**, in an outbreak more than twice the size of the 2018–19 one.

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
**re-fetched 2026-11-17 and unchanged**) uses an **onset-to-report Gamma with implied mean ≈ 4
days**, an **onset-to-death delay (two convolved Gammas) with implied mean ≈ 13 days**, and reports
an **onset-to-notification delay of mean ≈ 20 days that it deliberately does not use** — all from a
Bayesian reanalysis of the 2012 Isiro line list. Report-as-confirmed sits downstream of detection
and upstream of notification, so a routine case mean of **11.5 d** and a death mean of **19.3 d**
sit between those two anchors, as they should. **No current-outbreak count is taken from that page.**

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.800** (0.735 – 0.860) | 0.387 | 0.159 | 0.077 | 0.044 | **0.133** (0.078 – 0.194) |
| **deaths** | **0.885** (0.853 – 0.915) | 0.321 | 0.182 | 0.097 | 0.060 | **0.225** (0.169 – 0.281) |

`still_unreported` medians: cases **0.413 / 0.254 / 0.177 / 0.133**; deaths **0.564 / 0.382 /
0.285 / 0.225**.

**How to read it.** About **80 % of EW46's eventually-reported cases** and **88.5 % of its
eventually-reported deaths** were missing from the report covering the week ending 15 November.
Cases backfill fast: **48 %** of the missing case mass arrives in week +1 alone and **83 %** within
four weeks, leaving **13.3 %** of the cohort arriving later than +4. Deaths backfill markedly more
slowly: **36 %** of the missing death mass arrives in +1 and **75 %** within four weeks, leaving
**22.5 %** of the cohort arriving later than +4 — a tail **69 % fatter** than the case one, and the
direct expression of the harmonisation channel of §2.2.

**Identity check on the published medians** (exact by construction, §4):
cases 0.387 + 0.159 + 0.077 + 0.044 + 0.133 = **0.800** = `u0`;
deaths 0.321 + 0.182 + 0.097 + 0.060 + 0.225 = **0.885** = `u0`.
And `s_k = u0 − Σ_{j≤k} l_j` holds row by row: cases 0.800 − 0.387 = 0.413 ✓,
0.413 − 0.159 = 0.254 ✓, 0.254 − 0.077 = 0.177 ✓, 0.177 − 0.044 = 0.133 ✓.

**Change versus 2026-11-10:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.802 → **0.800** (−0.002) | 0.134 → **0.133** (−0.001) | 0.1263 → 0.1252 (−0.001) |
| deaths | 0.883 → **0.885** (+0.002) | 0.217 → **0.225** (+0.008) | 0.2150 → 0.2205 (+0.006) |

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **EW46 is covered 6 of 7 days**, so `R_W`
must first be completed.

**Sunday-share completion.** Drawn over **U(0.11, 0.20)**, centre **0.155** — the rule kept
unchanged after it scored +0.2 % / +2.2 % on EW45 (§3.7).

| | Mon–Sat observed | completed week (centre) | range |
|---|---|---|---|
| cases | 386 | **457** | 434 – 482 |
| deaths | 214 | **253** | 240 – 268 |

`G` is centred **1.00 on [0.84, 1.16]**.

| | G = 0.84 | **G = 1.00** | G = 1.16 |
|---|---|---|---|
| cases: eventually-reported EW46 cohort | 315 | **457** | 583 |
| — in EW46's own report | 63 | **91** | 117 |
| — arriving late, +1…+4 | 210 | **305** | 389 |
| — arriving later than +4 | 42 | **61** | 77 |
| deaths: eventually-reported EW46 cohort | 156 | **253** | 351 |
| — in EW46's own report | 18 | **29** | 40 |
| — arriving late, +1…+4 | 103 | **167** | 232 |
| — arriving later than +4 | 35 | **57** | 79 |
| **implied cohort CFR** | 49.5 % | **55.4 %** | 60.2 % |

**Read the CFR diagnostic with care this week.** At `G = 1` the bracket collapses to 1 for both
metrics, so the implied cohort CFR is *identically* the completed week's own report-date ratio
(**55.4 %**) and carries no information. Away from `G = 1` it says that the series' crude cumulative
CFR of **48.9 %** (5 568 / 11 376) is recovered only at `G ≈ 0.84`, i.e. only if the cohort is
shrinking. The deeper reason the diagnostic is weak this week is that **a single shared `G` is no
longer appropriate**: the two metrics' realised Mon–Sat growth parted company (0.995 against 1.086).
The identity is kept single-`G` for comparability with earlier runs, and this is recorded as its
limit. **None of this feeds the published fractions.**

---

## 7. Comparison with the 2026-11-10 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-11-10_full.csv` and
`reasoning/2026-11-10_future-underreporting-full.md`, and is scored inside the script (§11 of its
printed output). Published then: cases `u0` 0.802 / `s4` 0.134; deaths `u0` 0.883 / `s4` 0.217.

**What can and cannot be scored.** The published series is a report-date cumulative that **never
revises** — the script asserts that every pre-cohort value the previous run quoted is byte-for-byte
unchanged — so occurrence-date backfill for EW45 is invisible in it **by construction**: a late EW45
report appears inside a *later* reporting week's increment, never as a revision to EW45. What *is*
scorable is (a) the completion rule, (b) the growth interval, (c) each judgement call against the
next week's evidence, and (d) the pipeline diagnoses. On each:

1. **Completion rule — PASSED, decisively.** It drew U(0.11, 0.20) centre 0.155 and completed EW45
   at **459 cases / 233 deaths**; realised **458 / 228** (Sunday shares 15.3 % / 13.6 %), errors of
   **+0.2 % and +2.2 %** against the run before's +5.1 % / +10.0 %. → **kept unchanged**. The lesson
   recorded two weeks ago (*a three-week run in a weekday-share indicator is not a regime*) is now
   complemented by its converse: *a rule that has just scored well is not re-fitted either*.
2. **Growth interval — HALF FAILED.** It centred 0.94 on [0.80, 1.08]; realised **0.995** (cases,
   inside but above centre) and **1.086** (deaths, **just outside the upper edge**). The two metrics
   parted company. → re-centred to **1.00 on [0.84, 1.16]**.
3. **`q_deaths` / the harmonisation — VINDICATED AGAIN, and the raise decays again.** The +314 has
   not re-entered in 17 days; the death chain is smooth and the CFR printed 48.7–48.9 % on every day
   of the cohort week. A **second** stalled channel surfaced: Ituri's **493 "to be allocated" deaths
   unchanged for 27 days**. → `q_deaths` **+2.5 %** (after +8.0 %, +5.5 %), `b_h` to U(56, **116**).
4. **The laboratory damping rule — PASSED ON DIRECTION, FAILED ON SCALE.** Its run-length rule
   correctly gives weight **0.60** for a second consecutive "short" reading, and a rule that had
   extrapolated EW44's contraction would have been wrong for the second week running. But its
   **linear magnitude rule**, fed this week's **+21.4 %** tests-per-confirmed-case, returns
   **−8.40 %** — about five times the largest move the series has ever made, from a denominator that
   now openly mixes new, re-sample and post-mortem specimens. → **`LAB_TPC_CAP = 8.0 %` added.**
   This is **the methodological change of the run**, and §8 prices it explicitly: removing the cap
   would move the case headline by only −0.007 but would make the model's largest single parameter
   move rest on an uncheckable denominator.
5. **Its `m_cases` +4.26 % — WRONG-FOOTED FOR THE SECOND WEEK RUNNING, in the opposite direction.**
   It raised `m` on six deteriorating front-end indicators. **Four of the six reversed within one
   week**: contact follow-up **+2.80 pp**, Ituri ring opening **+9.9 pp**, the 262-suspect
   investigation backlog **cleared**, and the Viadana strike front **formally lifted on 13 Nov**.
   The lesson is now recorded twice in two directions: **single-week front-end moves in this
   outbreak mean-revert.** → this run produces a **near-wash on `m_cases` (−0.95 %)** built from
   **fourteen** separately named, separately damped channels, seven each way, and spends the
   uncertainty on `s` rather than on `m`. The sensitivity grid confirms this is the right place to
   be agnostic: reverting the whole of this run's move changes `u0` by **+0.002**.
6. **Its `m_com` +4.44 % — PARTLY WRONG-FOOTED.** Ituri burial completion recovered **+2.85 pp**
   (though still 10.8 pp below EW44), while Tshopo's burial channel failed completely on five days
   and the swab indicator became self-contradictory. → `m_com` **+1.64 %**, now driven mostly by the
   dynamical-bias term rather than by the burial indicators.
7. **Its `w_com` re-centring down — CONFIRMED.** The like-for-like community share fell
   **61.0 % → 58.0 %** after a flat week. → `w_com` to U(0.545, 0.655), mid 0.600.
8. **Its blank-cell diagnosis — HOLDS, but the cohort week is CLEAN.** 2026-11-02 did not fill and
   2026-10-07/08 are blank for a **sixth** week, so the durable holes are confirmed durable; but
   EW46 published all six of its days with no blank cell and no github/parser conflict. →
   `q_cases` released by only 2 %.
9. **Tail drift — FLAGGED, and partly braked.** `s4` has risen every week since the denominator
   changed on 2026-09-29 (cases 0.098 → 0.133, deaths 0.170 → 0.225), largely because **`b_h` is
   re-anchored on an overdue counter that grows by 7 days every week**. The `b_h held at U(56, 109)`
   sensitivity row prices exactly that mechanism (−0.001 cases, −0.002 deaths this week, so the
   mechanism is *not* the whole of the move). The drift is defensible **only while the lumpy channel
   stays LATE rather than NEVER**; the decaying `q_deaths` raise is the brake applied against it, and
   the case tail is **flat this week (−0.001)**, which is the first time the drift has stopped on
   either metric.

**Methodological changes of this run.** (a) `LAB_TPC_CAP`, above. (b) `ISO_CAP`/`ISO_DAMP` and a
reduced census coefficient (0.31 → 0.20) for the same class of reason — a stock indicator whose
definition widened inside the week. (c) An indicator that **contradicts itself** is now set to zero
and its ambiguity spent on `s`, rather than being read in whichever direction looks defensible
(`ADJ_COM_SWAB`). (d) A partial-unwind convention: when a named, dated cause **ends**, its
adjustment is reversed in full (`ADJ_CASES_INVESTBACK`); when it merely **changes composition**, only
a fraction is reversed (`ADJ_CASES_STRIKES`, `ADJ_CASES_SECURITY`, `ADJ_CTE_NONREPORT`).

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.800** | **0.125** |
| cases `m` held at 2026-11-10's U(4.92, 8.47) | 0.802 (+0.002) | 0.126 (+0.001) |
| cases `m` lengthened a further +3 % | 0.806 (+0.006) | 0.129 (+0.003) |
| **`LAB_TPC_CAP` removed (raw −8.40 % lab signal)** | 0.793 (−0.007) | 0.122 (−0.003) |
| cases `s` held at U(0.78, 1.25) | 0.802 (+0.002) | 0.123 (−0.002) |
| cases `q` held at U(0.045, 0.150) | 0.800 (+0.000) | 0.127 (+0.001) |
| `b_h` held at U(56, 109) | 0.800 (+0.000) | 0.124 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.800 (+0.000) | **0.093 (−0.032)** |
| **baseline (DRC deaths)** | **0.885** | **0.221** |
| deaths `m_com` held at U(8.90, 13.85) | 0.884 (−0.001) | 0.219 (−0.002) |
| deaths `m_cte` held at U(6.62, 9.38) | 0.883 (−0.002) | 0.220 (−0.001) |
| deaths `s_com` held at U(0.96, 1.44) | 0.886 (+0.001) | 0.220 (−0.001) |
| deaths `w_com` held at U(0.565, 0.675) | 0.885 (−0.000) | 0.223 (+0.003) |
| deaths `q` held at U(0.075, 0.215) | 0.884 (−0.001) | 0.219 (−0.002) |
| deaths `b_h` held at U(56, 109) | 0.885 (+0.000) | 0.219 (−0.002) |
| deaths `b_h` at U(42, 46) | 0.885 (+0.000) | **0.172 (−0.048)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.008 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline remains almost inert to the `m` judgement.** Reverting the whole of this
run's net move changes `u0` by **+0.002**; a further +3 % lengthening would change it by +0.006.
That is the right reassurance to have in a week when fourteen channels move at once and some of them
will reverse. **The `LAB_TPC_CAP` row is the one to watch**: without the cap the headline would be
0.793 and the single largest parameter move of the run series would rest on a denominator the
evidence explicitly cannot decompose (§3.8). **The `b_h at U(42,46)` rows again show that horizon 0
is essentially robust to the tail assumption while the +4 residual is not** (−0.032 cases, −0.048
deaths — a quarter and a fifth of their values). **On the death side the `s4` move decomposes**:
reverting `m_com`, `m_cte`, `s_com`, `q` and `b_h` one at a time gives −0.002, −0.001, −0.001, −0.002
and −0.002, while reverting `w_com` gives **+0.003** — i.e. the downward `w_com` re-centring is the
one change that *reduced* the death tail, and the remaining +0.008 is the lumpy channel and the
community median. **The harmonisation batch remains the single most load-bearing judgement in the
death row, and the one with the least evidence behind it.**

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-11-17** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method,
and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>.
   Reverse-time-hazard nowcasting on right-truncated triangles, demonstrated on public weekly DRC
   Ebola data; surges handled by "replacing the last data point … as the running median of the
   previous three data points" — the rule applied in §3.4. The toolbox has no automatic
   spike-detection rule; the adjustment is a user judgement.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.14.25333653.full.pdf>; project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in wide
   format, each row normalised by its sum to give the delay distribution; reporting delays "create
   downward bias in the latest data". The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %";
   the "values of around 40 days as chosen by most teams may have been too low". The empirical shape
   behind the front-loaded case profile, the non-trivial >+4-week residual and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (preprint <https://arxiv.org/pdf/2405.08841>). Load-bearing in §3.1: "during the increasing
   phase of an epidemic, patients with short delays are overrepresented in the recent data"; "when
   the epidemic is decreasing, patients with long delays are overrepresented in the recent data".
   **EW46 is the first week of this run series in which the two metrics are on opposite sides of
   that statement.**
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   (Publisher page and PubMed record refuse automated fetch; cited from the indexed record as in
   previous runs.) **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days;
   nowcasts failed "when the reported incidence abruptly changed over time". **The sole external
   anchor for the level of `m`** (§4.3), and the caution behind this run's wide `s`.
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated fetch;
   cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks (95 % CI
   13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis for a long
   but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "The uncertainty in the reporting delay is greatest in the most recently reported (last observed)
   weekly incidence data point; thus, we exclude the last weekly incidence data point." The excluded
   point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** — <https://www.researchgate.net/publication/333799937>.
   ~99 % of cases reported within roughly six weeks (D ≈ 42 d) in a strong European surveillance
   system — the lower reference point for the drawn `b_h` range U(56, 116) and the `b_h at U(42,46)`
   sensitivity rows.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in Germany,
   2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian occurrence-date
   nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"** —
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September
    2026**, last updated 9 September 2026; **re-fetched 2026-11-17 and unchanged**). Used **only**
    as an external sanity check on the *level* of the delay components (§4.3): onset-to-report Gamma
    with implied mean ≈ 4 days, onset-to-death (two convolved Gammas) implied mean ≈ 13 days, and an
    onset-to-**notification** delay of implied mean ≈ 20 days which that analysis deliberately does
    not use; the page also states that later situation reports can revise earlier totals and that
    this revision process is not modelled — the mechanism this task estimates. **No current-outbreak
    count, case, death or date is taken from this page**, and its vintage is ten weeks behind this
    run's anchor.
11. **WHO, Disease Outbreak News, "Ebola disease caused by Bundibugyo virus — Democratic Republic of
    the Congo and Uganda" (2026-DON614, published 1 August 2026, corrigendum 3 August 2026)** —
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614> (cited from the
    2026-11-03 run's verified fetch; not re-fetched, because the run parameters forbid taking
    current-outbreak figures from the web and nothing beyond the mechanism statement is needed).
    Directly relevant to `q_deaths`: "the large number of reported cases on 22 July represents the
    completion of a data reconciliation exercise", with the matching death spike "including deaths
    that occurred earlier in the outbreak, rather than newly recorded deaths"; and a health zone
    "awaiting data harmonisation at the health province level". This is the **mechanism** the
    29 October Ituri exercise instantiates, stated by WHO for the July event. **Used only as a
    mechanism statement; no current-outbreak figure is taken from it.**
12. **`baselinenowcast` package vignette, "Getting Started with baselinenowcast" (CRAN)** —
    <https://cran.r-project.org/web/packages/baselinenowcast/vignettes/baselinenowcast.html>
    (fetched 2026-11-10; carried forward). Methodological only: the reporting triangle has
    "rows … reference dates and columns … reporting delays"; the delay distribution is "the
    proportion of the final number of cases reported on a particular delay"; and, load-bearing for
    §3.8's circularity caveat, right-truncated counts "will typically show a decline in the number
    of reported observations in the most recent time points".
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>.
    **Deliberately NOT fetched this run.** Previous runs used it as a public coherence check on the
    in-repo series; this run's parameters forbid fetching current-outbreak figures from the web, so
    the check was skipped and its absence is recorded as a limitation in §3.8.

Two bounded web searches were run on **2026-11-17**:
`nowcasting reporting delay distribution right truncation Ebola surveillance method 2026` returned
refs 1 and 2 (and nothing Ebola-specific that is newer), and
`Bundibugyo Ebola DRC 2026 outbreak nowcast reporting delay backfill estimate` surfaced **no public
nowcast or backfill estimate for this outbreak** — the only quantitative items returned were
situation-report mirrors and commentary, and **no current-outbreak figure from any search result is
used**.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, and throughput proxies. No laboratory, clinical,
sample-handling, treatment or other operational protocol detail from any source — in-repo or web —
is used, reproduced or relied on, and none is present in the model code. `pharma_summary.json` was
read far enough to establish that its recent content is treatment-protocol material and was then
**excluded from this analysis entirely** (§2.4).

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-11-17_nowcast_delay_model.py
```

(standard library only; ~1 min) prints the full derivation — the series provenance and the derived
anchor and cohort week, the pipeline holes and the no-revision assertion, the three-axis
reconciliation, the weekly-increment / Sunday-share / laboratory / running-median / harmonisation /
cascade / death-channel tables, the explicit list of what the evidence cannot assess, every prior
with its named per-signal contribution, the Monte Carlo identities, the level check, the sensitivity
grid, the implied counts with the CFR diagnostic and its degeneracy warning, and the prior-run
scoring — and writes the 18-row CSV.

Checks performed by the script and all passing (and re-verified independently after the run):

* **derivation, not assumption**: `anchor_date`, `current_week_ending`, the cohort days and the four
  horizon week endings are all computed from the series and the calendar; the script asserts
  `anchor 2026-11-14 = 11 376 / 5 568` against the runtime contract, that `current_week_ending` is a
  Sunday, and that the horizons are 2026-11-22 / -29 / 2026-12-06 / -13;
* **three-axis reconciliation**: community + intra-CTE deaths equal the day's confirmed deaths on
  **7 of 7** itemised days; laboratory positives equal new confirmations on **7 of 7**; series
  increments equal narrative new counts on **7 of 7**, with no ±1 differences;
* **no-revision assertion**: 2026-10-30 = 5 058, 2026-10-31 = 10 467 / 5 103 and
  2026-11-07 = 10 920 / 5 323 are all unchanged since the previous run;
* **harmonisation arithmetic** `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted, and
  the thirteen-day post-harmonisation death chain printed to show the batch never re-entered;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.800, deaths 0.885);
* 18 data rows, header **byte-identical** to `2026-11-10_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`;
* file re-read from disk after writing and re-validated.
