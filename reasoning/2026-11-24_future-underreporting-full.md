# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-24 (Tuesday) · **information cutoff** the repository as it stands on
2026-11-24 (the shared issue time in the pipeline runtime contract)
**current_week_ending** 2026-11-22 (epi week 47, Mon 16 Nov – Sun 22 Nov 2026)
**anchor_date** 2026-11-20 (Friday) · **anchor** 11 762 confirmed cases / 5 775 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-11-24_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-11-17 file; 3 717 bytes)
**Model code** `reasoning/code/2026-11-24_nowcast_delay_model.py`
(standard library only; 120 000 parameter replicates, seed 20261124, delay probabilities
evaluated analytically inside each replicate; produces **every** value in the CSV; ~2 min)
**Prior run scored against** `forecasts/future_underreporting/2026-11-17_full.csv` and
`reasoning/2026-11-17_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the whole published history is read from the repository and the previous run is
scored inside the script (§11 of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 47: of the DRC cases and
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

**WHO has published an onset-to-report delay for this outbreak, and it is the first direct
measurement the task has ever had.** `context_summary` **405** (WHO external situation report 27,
data as of 15 November 2026) states that the DHIS2 line-list weeks 44–46 are incomplete "because of
the delay between symptom onset and reporting, **whose median is five days and whose 90th
percentile is 14 days**". Every previous run in this series listed the absence of exactly that
quantity as *the* dominant uncertainty. It cannot be adopted raw — it is right-truncated, it is
measured on the **onset-dated subset only**, and "reporting" into DHIS2 is not identical to
appearing in the INSP national cumulative — so the case block is **restructured into two routine
channels**: a fast **onset-dated** channel anchored on the WHO measurement and a slow
**non-onset-dated / post-mortem-ascertained** channel anchored on the published onset-to-death
delay, mixed by the onset-dated share `w_od`, which **three independent routes put at 0.70–0.76**.
That restructuring is worth **+0.021** on the case headline and **−0.011** on its tail, and it is
the methodological change of the run. The week's pipeline evidence is unusually two-sided and
largely **cancels** (net −2.10 % on the case medians, from thirteen named channels): the named
pending-sample pool that sat at last week's observation edge **cleared at the epicentre** (all
fifteen Ituri laboratories operational on the anchor day, **no sample left in process**), the
contact-register "collapse" of last week **reversed within one day**, alert verification and
investigation ran at **100 % on all five cohort days**, and tests per confirmed case rose **+8.45 %**;
against that, Ituri's ring opening fell **81.3 % → 66.0 %**, the unclassified-suspect queue rose a
second time (**+58.0 %**), and new security blockages closed decontamination on two North Kivu axes.
On the death side the week has one dominant, dated signal: **post-mortem swabbing collapsed in both
main provinces over the last three cohort days** (Ituri 85 → 69 → 11 → 10 → 8 bodies swabbed; North
Kivu 75 → 5 → 2 → 59) while burials carried on, so bodies are being buried **without** the swab that
makes a community death a confirmed death.

Net: **cases `unreported_this_week` 0.800 → 0.816, tail `s4` 0.133 → 0.117; deaths 0.885 → 0.886,
tail 0.225 → 0.231.** The case headline rises and its tail falls because the new structure is
*more over-dispersed at a lower mean*: a shorter body (WHO's median 5 d) with an explicit slow
quarter. The death row barely moves because the swabbing collapse (+1.20 %) is nearly offset by a
burial-completion recovery, a partial Tshopo unwind and a point-of-entry unwind.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°190 (reporting day 20 Nov) records 39 new confirmed cases and 23 confirmed deaths across Ituri, Nord-Kivu and Haut-Uélé; the outbreak remains active in eight provinces, 68 of 178 health zones (38.2 %), 248 of 3 104 health areas |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-11-20** (182 dated rows). Last row **11 762 / 5 775**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-11-20** (Friday).
* **`current_week_ending` is derived from the calendar**: the latest Sunday on or before
  2026-11-24 (a Tuesday) is **2026-11-22**, which the script asserts to be a Sunday. The cohort is
  the seven days **Mon 16 Nov – Sun 22 Nov 2026 (epi week 47)**. `days_from_anchor`: horizon 0 =
  **+2 d**; +1..+4 = +9, +16, +23, +30 d. The script asserts the four horizon week endings are
  **2026-11-29 / 2026-12-06 / 2026-12-13 / 2026-12-20**, i.e. the first four Sundays strictly after
  `forecast_date`, exactly as the contract requires.
* **The cohort week extends TWO days past the anchor.** Saturday 21 and Sunday 22 November are
  **both** unobserved, against **one** unobserved day in each of the previous seven runs. Only
  **5 of the cohort's 7 days** are published. This does not change the *definition* of `u0` (the
  cohort is the whole week either way) but it halves the weekend evidence and forces the completion
  rule used for the implied counts to be rebuilt (§3.2).
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror reports
  `downloaded_this_run: false` for every column while carrying `latest_date` **2026-11-20** on cases
  (11 762), deaths (5 775) and the isolation census (2 036). The anchor day's INSP source is SitRep
  **N°190** (`insp_fallback`: `2026-11-20_INSP_report.pdf`).
* **Pipeline holes, full inventory** (printed by the script):
  * `2026-11-02` **still has no row at all** — a third consecutive week. Durable.
  * `2026-10-07` and `2026-10-08` still carry **no cumulative case or death value** — a **seventh**
    consecutive week.
  * The five published cohort days (16–20 Nov) carry both metrics with no blank cell, and
    `github_parser_conflicts` records nothing after 2026-11-06.
* **The series never revises.** The script asserts that every value the previous run quoted is
  byte-for-byte unchanged, including the previous run's own anchor: 2026-10-30 = **5 058** (still
  pre-harmonisation), 2026-10-31 = 10 467 / 5 103, 2026-11-07 = 10 920 / 5 323, 2026-11-14 =
  11 376 / 5 568. This is structural and load-bearing for §7: *backfill can only ever appear as an
  addition to a **later** reporting week, never as a correction to the week it belongs to*, so
  occurrence-date backfill is invisible in this series by construction.
* `data/processed/outdated_INSP_reports.csv` — no new in-place supersession (log still ends
  2026-10-05).
* `report_history` in `spread_summary.json` and `npi_summary.json` now runs through
  `date_report 2026-11-21`, `file_name 2026-11-20_INSP_report.pdf`: the qualitative summaries cover
  the anchor day.

### 2.2 **The new evidence: a published onset-to-report delay**

`context_summary` **405** (WHO external situation report 27, data as of **15 November 2026**):

> "confirmed cases recorded in the DHIS2 line list by week of symptom onset peaked between late
> July and mid-August, remained above 400 per week until mid-September and have declined gradually
> since, to **370 in week 43** and **306 in week 44**, but … weeks 44 to 46 are still incomplete
> because of the delay between symptom onset and reporting, **whose median is five days and whose
> 90th percentile is 14 days**."

A lognormal with median 5.0 d and 90th percentile 14.0 d has
`σ = ln(14/5)/1.2816 = **0.8034**` and mean `5 · exp(0.8034²/2) = **6.90 d**`.

**Three reasons it cannot be adopted raw**, each priced:

1. **It is right-truncated.** WHO computed it from the line list as it stood on 15 November, so
   cases not yet reported contribute nothing and the tail is censored. Charniga et al. 2024 (§9
   ref 4, quoted verbatim from the fetched preprint): *"Not accounting for right truncation can
   lead to underestimating the mean delay"*; *"Right truncation causes the observed forward
   distribution to be shorter than the true underlying"* one; and Park et al., cited there, put the
   understatement at *"up to 50 %"* for a **fast-growing** epidemic with long delays. This outbreak
   is flat to slightly declining — WHO's own figures in `spread_summary` entry 0 give **1 369**
   confirmed cases in weeks 44–46 against **1 468** in weeks 41–43 (**−6.7 %**) — and Charniga et
   al. add that *"in a declining epidemic, right truncation will have a smaller impact on the
   forward distribution"*. So the correction belongs at the **small** end of that range.
2. **It is measured on the onset-dated subset only.** Only cases with a recorded symptom-onset date
   appear in that curve. The one published coverage figure for this outbreak
   (`context_summary` **67**, INSP's analyses for 27 July 2026) is that the symptom-onset curve
   covered **2 567 of 3 360** confirmed cases = **76.4 %**. The missing quarter is predominantly the
   post-mortem-ascertained cases — the slowest. **This task's cohort is all cases that will
   eventually be reported as confirmed, including those.**
3. **"Reporting" into DHIS2 is not identical to appearing in the INSP national cumulative**, and
   the direction of that difference is not determinable from the permitted evidence. (Axis 2 of
   §2.4 shows the national cumulative increments with the day's laboratory positives; whether the
   line-list entry precedes or follows that is not published.)

**Internal cross-check of the onset-dated share, from the same WHO paragraph.** If the onset-week
curve contains only onset-dated cases, then for onset week *w*

```
(onset-week count as of 15 Nov) = w_od · I_w · F_od(days elapsed),
```

and in a flat epidemic `I_w` is approximated by the **report**-week increment of the in-repo series.
Using the WHO-implied `F_od` (median 5.0, σ 0.8034), averaged over the week's seven onset days:

| onset week | WHO onset count | report-week increment (series) | `F_od` | implied `w_od` |
|---|---|---|---|---|
| week 43 (19–25 Oct) | 370 | 10 060 − 9 552 = **508** | F(21..27) = 0.974 | **0.748** |
| week 44 (26 Oct – 1 Nov) | 306 | 10 532 − 10 060 = **472** | F(14..20) = 0.933 | **0.695** |

Both land at **0.69–0.75**, against the independent July figure of **0.764**. Three routes, one
number — so `w_od ~ U(0.70, 0.82)`, mid **0.76**. *Caveat*: the cross-check assumes the report-week
increment approximates true onset-week incidence; if the report-date series is itself running ahead
on a backlog, `w_od` is **lower** and `u0` **higher**. That direction is not determinable here, and
the sensitivity grid carries both edges.

### 2.3 The 29 October Ituri harmonisation — 24 days parked; the sibling stall confirmed a third time

`context_summary` **342** (unchanged): the 29 October harmonisation between the national
data-management pillar and the Ituri provincial incident-management system covered **97 %** of the
province's health zones and raised Ituri's cumulative deaths **3 436 → 3 750 (+314)**. SitRep N°169
(30 Oct) printed national **5 372**; N°170 (31 Oct) printed **5 103**. The script asserts both
chains:

```
5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372     <- printed, then withdrawn
5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103     <- the chain the series carries
```

The national death chain across every reporting day since reads

```
31Oct:+45 01Nov:+23 04Nov:+32 05Nov:+37 06Nov:+35 07Nov:+21 08Nov:+31 09Nov:+33 10Nov:+46
11Nov:+38 12Nov:+34 13Nov:+27 14Nov:+36 15Nov:+25 16Nov:+37 17Nov:+48 18Nov:+37 19Nov:+37 20Nov:+23
```

— smooth, 21–48 a day, **no step anywhere**, with the national CFR printed **48.9 %** on 16–18 Nov
and **49.1 %** on 19–20 Nov (`spread_summary` entry 0, SitReps N°186–190). **The +314 has not
re-entered.** It is **5.4 %** of the national cumulative confirmed deaths and **1.73×** one Mon–Fri
block of national death reporting, parked for **24 days**. The overdue counter 22 Jul → 22 Nov is
now **123 days**; the one harmonisation actually observed to arrive took **99 days**.

**The sibling stall is confirmed a third time.** `context_summary` **67**: the Ituri health-zone
table of **20 November** again carries **493** confirmed deaths as "to be allocated" — the same
figure as on 16 October and 12 November, i.e. unchanged for **35 days**. Those deaths are already in
the national cumulative, so this does not move the count; it is independent evidence that
**retrospective death processing in the epicentre is stalled**. Read the other way, the longer both
exercises stay out the more of that mass ends **never-reported** — the other task's. Hence the
**fourth decaying raise** to `q_deaths`: **+1.0 %** (after +8.0, +5.5, +2.5).

### 2.4 The cohort week against three independent axes — and one failure

Daily figures from `spread_summary.json` entry 0 (daily INSP narrative, SitReps N°185–190); sample
totals from `npi_summary.json` entry 5 and `context_summary` entries 29 / 265. They are embedded in
the script as a table and then **checked against the series**, not trusted.

| day | SitRep | new cases | new deaths | community | intra-CTE | samples | series Δcases | Δdeaths |
|---|---|---|---|---|---|---|---|---|
| Sun 15 Nov | N°185 | 56 | 25 | 18 | 7 | 435 | 56 | 25 |
| Mon 16 Nov | N°186 | 72 | **39** | 20 | 19 | 488 | 72 | **37** ← −2 |
| Tue 17 Nov | N°187 | **109** | 48 | 34 | 14 | 668 | 109 | 48 |
| Wed 18 Nov | N°188 | 67 | 37 | 24 | 13 | 643 | 67 | 37 |
| Thu 19 Nov | N°189 | 43 | 37 | 22 | 15 | 753 | 43 | 37 |
| Fri 20 Nov | N°190 | 39 | 23 | 17 | 6 | 625 | 39 | 23 |

1. **Community + intra-CTE = the day's confirmed deaths, exactly, on 6 of 6 days.** Asserted.
2. **Laboratory positives of the day = the day's new confirmations on 6 of 6 days.** Asserted.
3. **Series increment = narrative new count: 6 of 6 on cases, 5 of 6 on deaths.** 16 November is a
   **−2 mismatch** (series +37, narrative 39, whose own components sum to 39). It is the first
   axis-3 failure since the 2026-11-03 run, and it is why `q_cases` is **raised 1.5 %** rather than
   released.

`cum(20 Nov) − cum(15 Nov)` = **330 cases / 182 deaths** over the five published cohort days.

### 2.5 Qualitative summaries used

`context_summary` **18** (contact follow-up and its base), **19** (points of entry/control), **29**
(laboratory network, supplies, pending samples), **63 / 70** (safe burials and post-mortem
swabbing), **67** (the 493 unallocated deaths and the onset-curve coverage), **194 / 242 / 265 /
270 / 276** (surveillance data quality, positivity, denominators), **237** (Ituri rings), **342**
(the harmonisation), **365 / 385 / 404 / 406 / 408** (treatment-centre occupancy, care outside the
network, input availability), **371 / 372** (strikes and payment arrears), **388** (North Kivu
rings), **394** (Nord-Ubangi logistics), **395 / 409 / 420** (security), **405** (**the onset-to-report
delay**), **421** (the Buta laboratory).
`npi_summary` **0** (alert cascade), **5** (laboratory throughput), **13** (points of control),
**238 / 240 / 242** (Nord-Ubangi).
`pharma_summary.json` was **deliberately not used**: its recent content is clinical and
treatment-protocol material, which falls outside this task's safety boundary, and nothing in it is
needed for a reporting-delay estimate.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments and the within-week shape

Like-for-like **Mon–Fri**, because the anchor is a Friday:

| week ending | Δcases 7 d | Δdeaths 7 d | **Δcases Mon–Fri** | **Δdeaths Mon–Fri** | Sat+Sun share c / d |
|---|---|---|---|---|---|
| 2026-10-18 | 486 | 221 | 349 | 155 | 0.282 / 0.299 |
| 2026-10-25 | 508 | 285 | 324 | 201 | 0.362 / 0.295 |
| 2026-11-01 (EW44) | 472 | 239 | 354 | 171 | 0.250 / 0.285 |
| 2026-11-08 (EW45) | 458 | 228 | 346 | 176 | 0.245 / 0.228 |
| 2026-11-15 (EW46) | **442** | **239** | 326 | 178 | 0.262 / 0.255 |
| **2026-11-22 (EW47)** | — | — | **330** | **182** | — (unobserved) |

Mon–Fri ratios: **cases ×1.0123 (+1.23 %), deaths ×1.0225 (+2.25 %)**. The two metrics have
**re-converged** after one week apart (last week: −0.5 % / +8.6 %), and the death growth has
decelerated sharply.

**Dynamical-bias consequence.** Charniga et al. 2024 (§9 ref 4, verbatim): *"During the increasing
phase of an epidemic, patients who were infected recently are overrepresented in the recent data,
leading to underestimation of delay intervals. Conversely, when the epidemic is decreasing …
overestimation."* The model applies `DYNBIAS_PER_PCT = 0.104 %` of **lengthening** per 1 % weekly
**rise**, capped at 1.2 %:

```
cases : 0.104 x (+1.23) = +0.128 %       deaths : 0.104 x (+2.25) = +0.234 %
```

**The within-week shape is the week's most striking feature.** Daily cases ran
**72, 109, 67, 43, 39**; national positivity **14.8 %, 16.3 %, 10.4 %, 5.7 %, 6.2 %**. The 17 November
spike (+51.4 % on the previous day, **71 of the 109 in North Kivu**) sits exactly where the previous
run's named pending pool would resolve: **118 of North Kivu's 250 samples were still being processed
on 14 November** (`context_summary` 29). The 19–20 November readings are the two lowest daily case
counts since early October on the two **largest** sample days of the series (**753** and **625**).
That pattern — a one-day burst in one province followed by collapsed positivity there — reads as a
**2–3-day laboratory backlog clearing**, i.e. *exactly the backfill this task estimates, arriving
inside the following reporting week*. It is dispersion of the routine channel, not a new
lumpy-channel mass, so it widens `s_od` and does **not** raise `q_cases` (§4.2).

### 3.2 The completion rule must be rebuilt: two unobserved days

With Sat **and** Sun missing, the Sunday-share rule of the previous eight runs no longer applies.
The Sat+Sun share of the reporting week over the eight observed weeks is

```
cases  0.332 0.331 0.328 0.282 0.362 0.250 0.245 0.262   mean 0.299   last 3 mean 0.252
deaths 0.375 0.304 0.283 0.299 0.295 0.285 0.228 0.255   mean 0.290   last 3 mean 0.256
```

`SATSUN_SHARE = U(0.21, 0.31)`, centre **0.26**, centred on the **November regime** rather than the
8-week mean, because the weekend share stepped down at the start of November and because the
previous run's Sunday rule **over**-predicted the share and therefore over-completed the week
(§7 item 1). This feeds the implied counts only; it does not touch the published fractions.

### 3.3 Laboratory throughput

Like-for-like Mon–Fri (five published days each side):

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW46 Mon–Fri (9–13 Nov) | 2 894 | 578.8 | 326 | 11.26 % | **8.877** |
| **EW47 Mon–Fri (16–20 Nov)** | **3 177** | **635.4 (+9.8 %)** | 330 | **10.39 % (−0.88 pp)** | **9.627 (+8.45 %)** |

More tests, lower positivity, more tests per confirmed case: the **expansion** signature, pointing
to a **shorter** confirmation delay. Direction history EW38 long … EW45 short, EW46 short, **EW47
short** → **direction run length 3**, so `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run − 1)) = **0.70**`.
`LAB_TPC_CAP = 8.0 %` (introduced last run) is **kept**: the sample totals still openly mix new
suspect samples with control re-samples and post-mortem samples (19 Nov North Kivu: **113 new, 130
follow-up controls, 15 from deaths**, `npi_summary` 5), and WHO states for 15 November that the
priority has shifted *"from expansion to consolidation"*, i.e. the throughput-to-turnaround mapping
is saturating. The raw signal (+8.45 %) is barely above the cap this week, so the cap does not bind
hard — the sensitivity grid shows removing it moves the headline by **−0.000**.

`ADJ_CASES_LAB = −0.392 × min(8.45, 8.0) × 0.70 = **−2.195 %**` — the largest single shortening.

### 3.4 Pending samples — the direct right-truncation evidence, and it cleared

(`context_summary` 29, `npi_summary` 5)

| day | named pending pool |
|---|---|
| 14 Nov (**last week's anchor**) | 118 of North Kivu's 250 samples still being processed; Yakoma laboratory non-operational, 51 blocked |
| 15 Nov | 60 of Ituri's samples still in process; 51 Nord-Ubangi pending or awaiting re-collection |
| 16 Nov | **1 of North Kivu's 165** samples still being analysed; 8 in progress in Nord-Ubangi |
| 19 Nov | 26 awaiting processing at Buta (Bas-Uele); 26 under analysis in Nord-Ubangi |
| **20 Nov (this anchor)** | **all 15 Ituri laboratories operational (100 %), 320 samples tested, NONE left in process**; North Kivu 208 received and analysed. Residual pool only in the two newly affected provinces: Buta 19 received / 10 analysed / **7 non-conforming** / 2 under analysis / 2 referred on; Nord-Ubangi 17 analysed, 2 invalid, **16 carried over** |

The pool that sat at last week's observation edge has **resolved in the two provinces carrying
~90 % of national cases** and survives only where the case numbers are negligible (Bas-Uele and
Nord-Ubangi returned **no positive** on 19–20 Nov). `ADJ_CASES_PENDING = **−0.90 %**` — a full
unwind under the convention adopted last run (*a named, dated cause that ends is reversed in full*)
— with `ADJ_CASES_LABSMALLPROV = **+0.25 %**` carried separately for the residual.

### 3.5 The front-end cascade

**Contact follow-up** (`context_summary` 18), national daily % seen, Mon–Fri:

| | Mon | Tue | Wed | Thu | Fri | mean |
|---|---|---|---|---|---|---|
| EW46 (9–13 Nov) | 79.7 | 85.5 | 80.9 | 82.6 | 83.8 | **82.50 %** |
| **EW47 (16–20 Nov)** | 81.6 | 82.6 | 79.2 | 85.3 | 81.2 | **81.98 %** |

**−0.52 pp**, a wash. **And last week's register "collapse" reversed within one day.** The
2026-11-17 run carried `ADJ_CASES_CONTACTBASE = +0.70` for a base that fell 33 828 → 25 864
(−23.5 %) on 14 Nov, driven by Ituri 11 510 → 5 298 (−54 %). The base was **35 559 again on
15 November** and **35 643 on the anchor day**: it was a one-day *transmission* artefact, not a
register collapse. Mon–Fri base 36 045 → 33 329 (**−7.5 %**), a gentle decline consistent with WHO's
week-46 average of 34 521 against 36 005 in week 45 (−4.1 %) and with the Director-General's note of
11 November that "more than 1 000 contacts had been lost to follow-up". So `CFU_DAMP` is restored
**0.50 → 0.70** (the denominator is comparable again) and `ADJ_CASES_CONTACTBASE = **−0.55 %**` —
the +0.70 unwound, net of +0.15 for the real, gentler decline.

**Alert cascade** (`npi_summary` 0):

| day | notified | verified | validated | investigated | transferred (of investigated) |
|---|---|---|---|---|---|
| 16 Nov | 4 232 | 100 % | 529 | 529 (100 %) | 263 (49.7 %) |
| 17 Nov | 4 258 | 100 % | 444 | 444 (100 %) | 245 (55.2 %) |
| 18 Nov | 4 495 | 100 % | 527 | 527 (100 %) | 271 (51.4 %) |
| 19 Nov | 4 565 | 100 % | 518 | 518 (100 %) | 283 (54.6 %) |
| 20 Nov | 4 604 | 100 % | 573 | 573 (100 %) | 292 (51.0 %) |

**Verification and investigation were 100 % on all five cohort days — the cleanest front end of the
run series**, with notification volume rising every day (4 232 → 4 604). Transfer within 24 h
improved to **52.38 %** against **50.94 %** for EW46's five published days (**+1.45 pp**; WHO's
week-46 figure over 9–14 Nov is 1 488/2 942 = 50.6 %). `ADJ_CASES_TRANSFER = −0.16 × 1.45 =
**−0.231 %**`.

**IPC ring opening, Ituri** (`context_summary` 237), pooled over the days carrying ring counts:
EW46 **205/252 = 81.3 %** → EW47 **68/103 = 66.0 %**, **−15.3 pp**. The damping is cut
**0.70 → 0.50**: the daily series reads 89.1, 85.2, 100, 60.8, 74.1, 82.1, 61.5, 59.2 % over eleven
days on expected-ring denominators of 46, 54, 47, 51, 54, 28, 26, 49 — it is dominated by
denominator movement, and this run series has now recorded three times that single-week front-end
moves mean-revert. `ADJ_CASES_RING = −0.10 × (−15.3) × 0.50 = **+0.766 %**`.

**Unclassified-suspect queue** (series column `national_suspected_cases_in_isolation`, a **stock**):
Mon–Fri mean **1 180.2 → 1 864.6 (+58.0 %)**, a **second** consecutive large rise while
confirmations stayed flat. Capped at `ISO_CAP = 10 %` and damped `ISO_DAMP = 0.60`:
`ADJ_CASES_ISOQUEUE = 0.09 × 10.0 × 0.60 = **+0.54 %**`. The cap does almost all the work, which is
the point — the indicator repeats values across days (1 743 on both 16 and 17 Nov) and its
definition visibly widened in EW46.

**Security** (`context_summary` 409, 420, 376): a **new** named blockage — ring opening and
decontamination in North Kivu hampered by security on the **Mabalako–Aloya axis** and **west of
Kalunguta** on 17 *and* 18 November, with only **3 of 24** identified households decontaminated;
Avakubi still closed; **Butuhe** confirmed closed on 20 November following the incident of
26 September, now ~2 months. `ADJ_CASES_SECURITY = **+0.30 %**`.

**Strikes** (`context_summary` 371, 372): composition roughly unchanged — the Kasenyi treatment
centre is **not** renewed inside the cohort week (last named 13 Nov), but Tchomia is out on 17, 18
and 20 Nov, a Bas-Uele providers' strike is named on 17 Nov, a **total strike** at the Pk25 Koteli
health centre blocked a swab on 20 Nov, and generalised payment delays are named across four
provinces on 16 Nov. `ADJ_CASES_STRIKES = **+0.10 %**`.

**Points of control** (`context_summary` 19): on 19 Nov no suspected case detected at the crossings
was transferred in North Kivu, South Kivu, Tshopo, Haut-Uélé or Bas-Uele (0 %) against 1 of 2 in
Ituri; but on **20 Nov transfers ran at 100 % in Ituri, North Kivu and Bas-Uele**, against **0 %
everywhere** last week. `ADJ_CASES_POE = **−0.15 %**`, a partial unwind of +0.25.

**Post-mortem vs living positivity** (`context_summary` 265): the gap **narrowed sharply**. EW46 had
North Kivu deaths at 15–27 % against 4–12 % for living suspects; on **19 Nov** North Kivu reports
**2.7 %** among new samples (3 of 113), **6.7 %** among swabs taken from the dead (1 of 15) and
**0 %** among 130 follow-up controls. The ratio survives (~2.5×) at a fraction of the level, so
`ADJ_CASES_PMASCERT = **−0.30 %**`, a partial release of last week's +0.60.

### 3.6 Deaths: the community channel — the week's dominant signal

(`context_summary` 19, 63, 70, 394; `npi_summary` 4)

* **Ituri safe-burial completion**: EW46 [66.0, 63.0, 59.0, 59.0, 80.7] mean **65.54 %** → EW47
  [75.0, 64.0, 80.7, 66.2, 68.0] mean **70.78 %**, **+5.24 pp**. `BURIAL_DAMP` is cut **0.70 → 0.50**
  on the same mean-reversion argument as the rings: `ADJ_COM_BURIAL = −0.28 × 5.24 × 0.50 =
  **−0.734 %**`.
* **Post-mortem swabbing collapsed in both main provinces over the last three cohort days**, while
  burials carried on:

  | | 16 Nov | 17 Nov | 18 Nov | 19 Nov | 20 Nov |
  |---|---|---|---|---|---|
  | Ituri bodies swabbed | 85 | 69 | **11** | **10** | **8** |
  | North Kivu bodies swabbed | — | 75 | **5** | **2** | 59 |

  Ituri completed **71 of 88** alerts on 18 Nov but swabbed **eleven** bodies; **49 of 74** on 19 Nov
  with **ten**; **59 of 87** on 20 Nov with **eight** and 22 burial failures (23 %). A confirmed
  **community** death requires a post-mortem swab, so a body buried without one cannot become a
  confirmed death that day. Yet the reported community deaths of those same days were **24, 22, 17**
  — the pipeline was running on swabs taken **earlier**. That is direct, dated evidence both of a
  swab-to-report lag *and* of a pool of 18–20 November deaths that cannot yet have been ascertained.
  `ADJ_COM_SWABCOLLAPSE = **+1.20 %**` — the largest single adjustment of the run, and held **far**
  below face value (a 90 % fall in daily swabbing would imply much more) because a large part of
  that mass is **never-reported** (the other task), because North Kivu recovered to 59 swabs on the
  anchor day, and because the indicator is a province-day count with no denominator published on
  19–20 November.
* **Tshopo partly recovered.** WHO's week-46 measure has completion rising **34.7 % → 62.2 %**
  (23 of 37) with national refusals falling **151 → 52** and national completion flat at 90.4 %; in
  EW47 Tshopo carried out 4 of 11 alerts with 1 body swabbed (17 Nov), 1 of 4 (19 Nov) and a single
  burial after a resistance was broken (20 Nov), with three secured bodies still held awaiting their
  families. Weak, but no longer the **total failure on five named days** that earned last week's
  +0.80. `ADJ_COM_TSHOPO = **−0.40 %**`, a partial unwind.
* **North Kivu**: 3 bodies left unsecured after failures at Kalunguta (2) and Musienene (1) and 2
  more unsecured and unswabbed at Mutwanga and Vuhovi on 20 Nov — the same named leak as last week
  at a slightly wider scale (`ADJ_COM_NK_NOSWAB = **+0.10 %**`); postponements ~19–22/day against
  ~17 (`ADJ_COM_NK_QUEUE = **+0.05 %**`).
* **Points of control**: Ituri's pillar recorded its **73rd positive** — a body intercepted on
  18 Nov whose swab returned **positive on 19 Nov**, a working **one-day** channel — and Bas-Uele
  swabbed 50 % of its intercepted bodies on 20 Nov, against 0 % everywhere last week; but a body at
  Pk25 Koteli went unswabbed for a total strike, and no intercepted body was swabbed outside Ituri
  and Bas-Uele. `ADJ_COM_POE_BODIES = **−0.10 %**`.
* **Nord-Ubangi**: the Yakoma death alert of 19 Nov could not lead to a burial at all "because of a
  problem of mobility" — logistics gaps now blocking burial operations themselves
  (`ADJ_COM_NORDUBANGI = **+0.15 %**`).
* **Community share of confirmed deaths**, like-for-like Mon–Fri: EW46 **110/178 = 61.8 %** → EW47
  **117/184 = 63.6 %**, **+1.8 pp** — the first clear rise after last week's fall. `w_com` is shifted
  bodily **+0.018** to **U(0.563, 0.673)**, mid **0.618**.

### 3.7 Deaths: the intra-CTE channel — saturation returned

(`context_summary` 365, 385, 404, 406, 408; `npi_summary` 238)

* **Occupancy**: North Kivu was 41 % (13 Nov) and 35 % (14 Nov) last week → **72 % (17 Nov), 82.7 %
  (18), 83.2 % (19), 82.7 % (20)**, with 88–90 % on the **suspect** beds and INSP's own words that
  *"the saturation of the suspect beds has returned"*. `ADJ_CTE_OCCUPANCY = **+0.70 %**` — reversing
  last week's −0.35 and adding the same again for the new, higher level.
* **Care outside the network**: North Kivu 263, 279, 243, 240 (17–20 Nov), mean **256** against
  **211** last week (**+21 %**); Ituri held **611** patients on the anchor day with weak reception
  capacity named at Kilo, Mangala, Mandima and Biakato; Nord-Ubangi ran at **160 %** then **125 %**
  at Wapinda. `ADJ_CTE_OUTSIDE = **+0.25 %**`.
* **Input availability at the epicentre**: four of the six Bunia-area treatment centres transmitting
  data (**66.7 %**) were in confirmed stock-out of essential inputs on 17 **and** 18 November, one of
  them for seven days. `ADJ_CTE_STOCKOUT = **+0.30 %**`.
* **Strike**: the Kasenyi strike is not renewed inside the cohort week. `ADJ_CTE_STRIKE =
  **−0.40 %**`, a full unwind.
* **Census**: `ISO_PER_PCT_CTE` is cut **0.20 → 0.12** — a *third* consecutive capped rise in a stock
  indicator whose definition widened would otherwise compound without check. `ADJ_CTE_CENSUS =
  0.12 × 10.0 × 0.60 = **+0.72 %**`.

### 3.8 The batch channel: the running-median bound

The **Nowcast-It running-median rule** (Tariq et al. 2025, §9 ref 1: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 13–15 November as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW47 (5 d) | 72, 109, 67, 43, 39 | 12, 49, 0, 0, 0 | **61 / 330 = 0.185** |
| deaths EW47 (5 d) | 37, 48, 37, 37, 23 | 10, 12, 0, 0, 0 | **22 / 182 = 0.121** |

The **case bound more than doubled** (0.085 → 0.185), driven almost entirely by 17 November. It is
an upper bound and it is **attributable** (§3.1), so it is carried as dispersion in `s_od`, not as
lumpy-channel mass. As in every week since July, the rule remains **blind to the real death batch**,
because the +314 was withdrawn before it settled and so never entered the series the rule operates on.

### 3.9 What the permitted evidence does **not** let me assess

* **Still no reporting triangle and no onset-date curve *by delay*.** WHO now publishes two
  **summary statistics** of the onset-to-report delay but not the distribution, not a confidence
  interval, not the sample it was computed on and not the truncation adjustment, if any. The delay
  PMF is still *specified*, not *estimated* — but it is now specified around a **measured anchor**
  rather than around external analogues.
* **No death-to-report delay is published**, for either death channel. The death block therefore
  keeps the structure and level of the previous runs, adjusted only week-on-week. **Two pieces of
  this week's evidence pull it in opposite directions and neither can be resolved**: the **one-day**
  swab-to-result turnaround observed at Mudzi Bala says the fast part of the community channel may
  be much shorter than `m_com ≈ 11.6 d`; the three-day swabbing collapse says the slow part is much
  longer. §8 prices the first with an explicit "m_com shortened 20 %" row (**u0 −0.020,
  s4 −0.025**) — the largest single sensitivity on the death side.
* **No turnaround-time series.** WHO still names "turnaround-time monitoring" as a network gap on
  15 November, so §3.3 is a proxy.
* **The sample totals cannot be decomposed** — "of the laboratories that transmitted their data",
  mixing new, control re-sample and post-mortem specimens in daily-varying proportions. Hence the
  cap, which is a cap and not a correction, because the correction cannot be computed.
* **`w_od` rests on a 27 July coverage figure and on a cross-check that assumes the report-week
  increment approximates true onset-week incidence.** If the report-date series is itself running
  ahead on a backlog, `w_od` is lower and `u0` higher. §8 carries both edges
  (`w_od = 1` → **0.771**; `w_od ~ U(0.62, 0.74)` → **0.831**).
* **Two of the cohort's seven days are unobserved**, against one in every previous run, and the
  Sunday-share rule being replaced has just half-failed.
* **Whether the 17 November spike is a cleared laboratory backlog or a genuine burst of
  transmission is not directly determinable**; the attribution to North Kivu's 118 pending samples
  of 14 November is an inference from two in-repo facts, not a published statement.
* **Whether the +314 ever re-enters is unknown** 24 days on. If it never does, that mass is
  never-reported (the other task) and `q_deaths` is too high.
* **Strike, security, supply and payment-arrears effects cannot be separated** from one another.
* **Never-reported is out of scope here**, and EW47 supplies fresh examples: the seven samples
  declared non-conforming at Buta, the bodies buried without a swab, the Yakoma death alert that
  could not be reached at all.
* **No public coherence check was fetched**: the run parameters forbid taking any current-outbreak
  figure from the web, so the ECDC and WHO figure pages used by earlier runs were deliberately not
  consulted. That is a stated cost of the instruction, not an oversight. (WHO's week-46 totals of
  **442 confirmed cases and 239 confirmed deaths** do appear as an in-repo coherence check, via
  `spread_summary` entry 0, and they match the now-complete series exactly.)

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 12). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) **the WHO onset-to-report measurement of §2.2**, (b) the in-repo pipeline
evidence of §2–§3 and (c) published EVD and nowcasting benchmarks (§9), then propagated by Monte
Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 16 Nov … 6 = Sun 22 Nov,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel, D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
   cases  : w_od     * Lognormal(m_od,  s_od)     <- WHO-anchored, ONSET-DATED       (NEW)
          + (1-w_od) * Lognormal(m_pm,  s_pm)     <- NON-ONSET-DATED / POST-MORTEM   (NEW)
   deaths : w_com    * Lognormal(m_com, s_com)
          + (1-w_com)* Lognormal(m_cte, s_cte)
```

Present in EW47's own report iff `j + D <= 6` (the report covering through Sun 22 Nov); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261124**. The script asserts both
identities and the pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median and
the target built from the **rounded** published `u0` and `l_k` medians. This makes the identities
exact **in the written file** while preserving the Monte Carlo interval widths; the cross-row
ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within
each row re-imposed after that. The shifts this run (printed by the script) are
**cases +0.0005, +0.0012, +0.0015, +0.0024** and **deaths +0.0006, +0.0015, +0.0026, +0.0032** for
k = 1…4 — the smallest shifts of the run series. The **raw** Monte Carlo medians of
`still_unreported_+4` are **0.1146** (cases) and **0.2278** (deaths) against the published **0.117**
and **0.231**, so both of this run's tail moves are real and not artefacts of the rounding shift.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | mixture weight |
|---|---|---|---|---|---|
| **DRC cases — onset-dated** | **U(4.308, 6.462)** mid **5.38** | **U(0.70, 1.00)** | U(0.0447, 0.1492) | U(56, 123) | `w_od` **U(0.70, 0.82)** |
| **DRC cases — post-mortem** | **U(11.748, 16.644)** mid **14.20** | **U(0.60, 0.95)** | (same) | (same) | 1 − `w_od` |
| **DRC deaths — community** | U(9.091, 14.147) mid 11.62 | U(0.96, 1.48) | U(0.0777, 0.2226) | (same) | `w_com` **U(0.563, 0.673)** |
| **DRC deaths — intra-CTE** | U(6.904, 9.783) mid 8.34 | U(0.56, 1.00) | (same) | (same) | 1 − `w_com` |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally).

**How the two new case bands are built.** The **base** bands, before this week's week-on-week
adjustments, are

* `m_od ∈ WHO median 5.0 × U(0.88, 1.32)`. The lower edge allows the WHO figure to be slightly
  **high** (DHIS2 entry could lag the SitRep laboratory tally); the upper edge is a **32 %
  right-truncation and definitional inflation**, well inside Park et al.'s "up to 50 %" for a
  fast-growing epidemic, and this one is flat to declining, where Charniga et al. say the impact is
  smaller.
* `s_od ∈ U(0.70, 1.00)` around the WHO-implied **0.8034**, the upper end raised for the censored
  tail and for the 17 November laboratory-backlog lumpiness.
* `m_pm ∈ U(12.0, 17.0)` — the published **onset-to-death** delay (epiforecasts.io, two convolved
  Gammas, implied mean ≈ 13 d) plus a swab-and-result lag that the in-repo evidence dates at **one
  day when it works** (Mudzi Bala, 18→19 Nov) and at days-to-weeks when it does not.
* `s_pm ∈ U(0.60, 0.95)`.

The **net week-on-week adjustment is applied to both channels**, because the WHO measurement is
dated **15 November — the previous cohort week's own end** — so there is no vintage mismatch to
correct for.

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-11-24_nowcast_delay_model.py` (§5 of
the script), and the script prints each contribution separately.

**DRC cases, net −2.097 %** (thirteen channels, six shortening, seven lengthening):

| parameter | value | basis |
|---|---|---|
| `ADJ_CASES_LAB` | **−2.195 %** | expansion signature, −0.392 × min(8.45, **8.0**) × `LAB_WEIGHT` 0.70 (§3.3) |
| `ADJ_CASES_PENDING` | **−0.90 %** | full unwind: zero samples left in process in Ituri on the anchor day, 1 of 165 in North Kivu on 16 Nov, against 118 of 250 on 14 Nov (§3.4) |
| `ADJ_CASES_CONTACTBASE` | **−0.55 %** | unwind of +0.70 — the register "collapse" reversed within one day — net of +0.15 for the real −7.5 % Mon–Fri drift (§3.5) |
| `ADJ_CASES_PMASCERT` | **−0.30 %** | partial release of +0.60: post-mortem/living positivity gap 15–27 % vs 4–12 % → 6.7 % vs 2.7 % |
| `ADJ_CASES_TRANSFER` | **−0.231 %** | −0.16 %/pp × +1.45 pp in the 24-h isolation/transfer share |
| `ADJ_CASES_POE` | **−0.15 %** | partial unwind of +0.25: crossing-detected suspects transferred at 100 % in three provinces on 20 Nov against 0 % everywhere last week |
| `ADJ_CASES_RING` | **+0.766 %** | Ituri ring opening 81.3 → 66.0 %, 0.10 %/pp damped **0.50** (cut from 0.70) |
| `ADJ_CASES_ISOQUEUE` | **+0.54 %** | unclassified-suspect queue +58.0 %, capped at 10 % and damped 0.60 |
| `ADJ_CASES_SECURITY` | **+0.30 %** | new named blockage: Mabalako–Aloya and west of Kalunguta, 3 of 24 households decontaminated on 17 Nov; Avakubi and Butuhe still closed |
| `ADJ_CASES_LABSMALLPROV` | **+0.25 %** | residual pending pool in Bas-Uele and Nord-Ubangi; 7 of 19 Buta samples non-conforming; a second platform called "an absolute necessity" |
| `ADJ_CASES_CFU` | **+0.146 %** | contact follow-up −0.52 pp, 0.40 %/pp damped **0.70** (restored) |
| `ADJ_CASES_DYNBIAS` | **+0.128 %** | cases +1.23 % w/w |
| `ADJ_CASES_STRIKES` | **+0.10 %** | Kasenyi not renewed; Tchomia out 17, 18, 20 Nov; Bas-Uele strike; Pk25 Koteli total strike blocked a swab |
| `q_cases` | **+1.5 %** → U(0.0447, 0.1492) | the 16 Nov ±2 reconciliation discrepancy; 2026-11-02 absent for a third week; 2026-10-07/08 blank for a seventh. **Not** raised for the 17 Nov spike, which is a 2–3-day laboratory backlog and belongs in `s_od` |
| `b_h` | **U(56, 123)** | re-anchored on the observed overdue interval 22 Jul → 22 Nov; the 29 Oct batch still unsettled |

**DRC deaths, community, net +0.500 %**: `ADJ_COM_SWABCOLLAPSE` **+1.20 %**, `ADJ_COM_DYNBIAS`
**+0.234 %**, `ADJ_COM_NORDUBANGI` **+0.15 %**, `ADJ_COM_NK_NOSWAB` **+0.10 %**, `ADJ_COM_NK_QUEUE`
**+0.05 %**; against `ADJ_COM_BURIAL` **−0.734 %**, `ADJ_COM_TSHOPO` **−0.40 %**,
`ADJ_COM_POE_BODIES` **−0.10 %** (all §3.6). `s_com` → **U(0.96, 1.48)** (+0.02): Ituri's swabbing
collapsed while its burials held, North Kivu collapsed then recovered in one day, and WHO's weekly
Tshopo measure contradicts INSP's daily one — dispersion the median cannot carry.

**DRC deaths, intra-CTE, net +1.804 %**: `ADJ_CTE_CENSUS` **+0.72 %**, `ADJ_CTE_OCCUPANCY`
**+0.70 %**, `ADJ_CTE_STOCKOUT` **+0.30 %**, `ADJ_CTE_OUTSIDE` **+0.25 %**, `ADJ_CTE_DYNBIAS`
**+0.234 %**; against `ADJ_CTE_STRIKE` **−0.40 %** (§3.7). `s_cte` → **U(0.56, 1.00)**.

**`w_com`** shifted **+0.018** on the like-for-like Mon–Fri community share (61.8 → 63.6 %).
**`q_deaths`** raised **+1.0 %** — the fourth decaying raise after +8.0, +5.5, +2.5 (§2.3).

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-11-17 run |
|---|---|---|---|
| DRC cases | **10.55 d** | **14.16 d** | 11.51 / 14.81 |
| DRC deaths | **19.91 d** | **24.08 d** | 19.28 / 23.25 |

* **(a) WHO, this outbreak** (the new anchor): onset-to-report median 5 d, p90 14 d, implied mean
  **6.90 d**. That measures the **onset-dated** channel, whose modelled mean here is **7.73 d** —
  **+12 %**, which is the right-truncation and definitional allowance of §2.2, inside the small end
  of Park et al.'s range.
* **(b) epiforecasts.io** (§9 ref 10; re-fetched **2026-11-24** and **unchanged**, data to 6 Sep
  2026): onset-to-report Gamma implied mean ≈ **4 d**, onset-to-death (two convolved Gammas) implied
  mean ≈ **13 d**, onset-to-**notification** implied mean ≈ **20 d** which that analysis deliberately
  does not use. The modelled post-mortem channel's mean is **19.17 d** — the onset-to-death anchor
  plus a swab-and-result lag — and sits just below the notification anchor, as it should.
* **(c) Chowell et al.** (§9 ref 5): mean reporting delay **11.6 d (95 % CI 11.3–11.9)** in North
  Kivu 2018–19. The comparable quantity is the case **routine** mean, here **10.55 d (−9.0 %)**
  against 11.51 d last week. **The fall is deliberate**: a direct measurement inside *this* outbreak
  outranks a 2018–19 external analogue for a different (report-date) quantity in an outbreak less
  than half the size. §8 prices it with a row that restores the previous structure entirely.
* **(d)** The excess of the full mixture mean (14.16 d) over all of these is the lumpy channel,
  pinned to a route **observed to run 99 days and now 24 days unsettled on its second instance**.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.816** (0.770 – 0.856) | 0.407 | 0.172 | 0.078 | 0.042 | **0.117** (0.079 – 0.159) |
| **deaths** | **0.886** (0.853 – 0.917) | 0.316 | 0.181 | 0.097 | 0.061 | **0.231** (0.173 – 0.289) |

`still_unreported` medians: cases **0.409 / 0.237 / 0.159 / 0.117**; deaths **0.570 / 0.389 /
0.292 / 0.231**.

**How to read it.** About **81.6 %** of EW47's eventually-reported cases and **88.6 %** of its
eventually-reported deaths were missing from the report covering the week ending 22 November. Cases
backfill fast: **50 %** of the missing case mass arrives in week +1 alone and **86 %** within four
weeks, leaving **11.7 %** of the cohort arriving later than +4. Deaths backfill markedly more
slowly: **36 %** of the missing death mass arrives in +1 and **74 %** within four weeks, leaving
**23.1 %** arriving later than +4 — a tail **97 % fatter** than the case one, and the direct
expression of the harmonisation channel of §2.3 and the swabbing collapse of §3.6.

**Identity check on the published medians** (exact by construction, §4):
cases 0.407 + 0.172 + 0.078 + 0.042 + 0.117 = **0.816** = `u0`;
deaths 0.316 + 0.181 + 0.097 + 0.061 + 0.231 = **0.886** = `u0`.
And `s_k = u0 − Σ_{j≤k} l_j` row by row: cases 0.816 − 0.407 = 0.409 ✓, 0.409 − 0.172 = 0.237 ✓,
0.237 − 0.078 = 0.159 ✓, 0.159 − 0.042 = 0.117 ✓.

**Change versus 2026-11-17:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.800 → **0.816** (+0.016) | 0.133 → **0.117** (−0.016) | 0.1252 → 0.1146 (−0.011) |
| deaths | 0.885 → **0.886** (+0.001) | 0.225 → **0.231** (+0.006) | 0.2205 → 0.2278 (+0.007) |

The case move is **entirely structural**: §8 shows that running this week's identical `ADJ_*` block
through the previous single-lognormal structure gives **0.796 / 0.125**, i.e. the pipeline evidence
on its own would have moved the headline **−0.004**, and the WHO-anchored restructuring supplies
**+0.021 / −0.011**.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **EW47 is covered 5 of 7 days**, so `R_W`
must first be completed.

**Sat+Sun completion** (§3.2), drawn over **U(0.21, 0.31)**, centre **0.26**:

| | Mon–Fri observed | completed week (centre) | range |
|---|---|---|---|
| cases | 330 | **446** | 418 – 478 |
| deaths | 182 | **246** | 230 – 264 |

EW46's realised full week was 442 / 239, so EW47 is implied **+0.9 % / +2.9 %**.
`G` is centred **1.00 on [0.86, 1.14]** (narrowed from [0.84, 1.16] because the two metrics have
re-converged; all four realised ratios — full-week EW46/EW45 0.965 / 1.048 and Mon–Fri EW47/EW46
1.012 / 1.023 — are inside the previous interval).

| | G = 0.86 | **G = 1.00** | G = 1.14 |
|---|---|---|---|
| cases: eventually-reported EW47 cohort | 329 | **446** | 552 |
| — in EW47's own report | 60 | **82** | 102 |
| — arriving late, +1…+4 | 230 | **312** | 386 |
| — arriving later than +4 | 38 | **52** | 65 |
| deaths: eventually-reported EW47 cohort | 162 | **246** | 330 |
| — in EW47's own report | 18 | **28** | 38 |
| — arriving late, +1…+4 | 106 | **161** | 216 |
| — arriving later than +4 | 37 | **57** | 76 |
| **implied cohort CFR** | 49.3 % | **55.2 %** | 59.8 % |

The same degeneracy as last week applies: at `G = 1` the bracket collapses to 1 for both metrics, so
the implied cohort CFR is identically the completed week's own report-date ratio (**55.2 %**) and
carries no information; away from `G = 1` it says the series' crude cumulative CFR of **49.1 %**
(5 775 / 11 762) is recovered only at `G ≈ 0.86`. **None of this feeds the published fractions.**

---

## 7. Comparison with the 2026-11-17 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-11-17_full.csv` and
`reasoning/2026-11-17_future-underreporting-full.md`, and is scored inside the script (§11 of its
printed output). Published then: cases `u0` 0.800 / `s4` 0.133; deaths `u0` 0.885 / `s4` 0.225.

**What can and cannot be scored.** The published series is a report-date cumulative that **never
revises** — the script asserts that every pre-cohort value the previous run quoted, *including its
own anchor*, is byte-for-byte unchanged — so occurrence-date backfill for EW46 is invisible in it
**by construction**. What *is* scorable: (a) the completion rule, (b) the growth interval, (c) each
judgement call against the next week's evidence, (d) the pipeline diagnoses. On each:

1. **Completion rule — HALF FAILED, and is rebuilt.** It drew the Sunday share over U(0.11, 0.20)
   centre 0.155 and completed EW46 at **457 cases / 253 deaths**. Realised **442 / 239**, Sunday
   shares **12.7 %** (cases, inside but in the bottom quarter) and **10.5 %** (deaths, **below** the
   lower edge). Completion errors **+3.4 %** and **+5.9 %**, both over-completions, against
   +0.2 %/+2.2 % the week before. → rebuilt for **Sat+Sun** (two unobserved days now) and centred on
   the November regime rather than the 8-week mean (§3.2).
2. **Growth interval — PASSED.** 1.00 on [0.84, 1.16]; realised full-week EW46/EW45 **0.965 /
   1.048** and Mon–Fri EW47/EW46 **1.012 / 1.023** — all inside. → narrowed to **[0.86, 1.14]**.
3. **`q_deaths` / the harmonisation — VINDICATED A FOURTH TIME.** The +314 has not re-entered in
   **24 days**; the death chain is smooth and the CFR printed 48.9–49.1 % on every cohort day. The
   **493** unallocated Ituri deaths are confirmed a **third** time at the same value, **35 days** on.
   → `q_deaths` **+1.0 %**, `b_h` to U(56, **123**).
4. **Its `ADJ_CASES_CONTACTBASE` +0.70 — WRONG, AND REVERSED WITHIN ONE DAY.** The 23.5 % national
   and 54 % Ituri fall of 14 Nov was a reporting artefact; the base was back to 35 559 on 15 Nov. →
   unwound. **This is the third consecutive run in which a single-day front-end move mean-reverted**,
   and it is why `RING_DAMP` and `BURIAL_DAMP` are **both cut to 0.50** here.
5. **Its `ADJ_CASES_PENDING` +0.90 — CORRECT AT THE TIME, NOW RESOLVED.** 118 of North Kivu's 250
   samples pending on 14 Nov; 1 of 165 on 16 Nov; **zero** left in process in Ituri on 20 Nov. The
   pool most likely surfaced as the **17 Nov spike of 109** (71 of them in North Kivu) — *exactly the
   backfill this task estimates, arriving inside the following reporting week, and the closest thing
   to a direct observation of the mechanism the run series has had*. → unwound in full, and the
   episode carried into `s_od` as dispersion, not into `q`.
6. **Its `LAB_TPC_CAP` — KEPT AND VINDICATED.** The raw signal this week is **+8.45 %**, barely above
   the cap, so the cap does not bind hard (removing it moves the headline −0.000); but the
   denominator problem it was built for is now **explicit in the source** (19 Nov North Kivu: 113
   new, 130 follow-up controls, 15 from deaths).
7. **Its `w_com` re-centring down — PARTLY REVERSED.** The like-for-like Mon–Fri community share
   rose **61.8 → 63.6 %**. → `w_com` shifted back up by **+0.018**.
8. **Its blank-cell diagnosis — HOLDS.** 2026-11-02 still absent (third week), 2026-10-07/08 blank
   for a seventh. A **new ±2 death discrepancy** appeared on 16 Nov, so `q_cases` is **raised 1.5 %**
   rather than released.
9. **Tail drift — BROKEN ON THE CASE SIDE.** `s4_cases` had risen every week since the denominator
   changed on 2026-09-29 (0.098 → 0.133); the structural change of §2.2 brings it back to **0.117**.
   On the death side it continues (0.225 → **0.231**), driven by `b_h` re-anchoring on an overdue
   counter that grows 7 days a week; the "`b_h` held at U(56, 116)" sensitivity row prices exactly
   that mechanism (**−0.002**), so the mechanism is *not* the whole of the move, and the decaying
   `q_deaths` raise remains the brake.
10. **The run series since the denominator change.** `u0_cases` sat in **0.794–0.805** for eight
    consecutive runs on a model with **no direct delay measurement**. This run has one, and it moves
    the number. That is the point of the exercise, not a failure of stability — but it is also why
    §8's `w_od` rows matter more than the point median.

**Methodological changes of this run.** (a) **The two-channel case structure anchored on WHO's
published onset-to-report delay**, with `w_od` cross-checked three ways — the change of the run.
(b) The completion rule rebuilt for **two** unobserved days and re-centred on the November regime.
(c) `RING_DAMP` and `BURIAL_DAMP` cut 0.70 → 0.50, and `CFU_DAMP` restored 0.50 → 0.70, on the
explicit, now thrice-recorded finding that single-week front-end moves in this outbreak mean-revert
while a denominator that has returned to normal restores comparability. (d) `ISO_PER_PCT_CTE` cut
0.20 → 0.12 to stop a third consecutive capped rise compounding. (e) An attributable one-day spike
is now charged to **dispersion** rather than to the lumpy channel.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.817** | **0.115** |
| **2026-11-17 single-lognormal structure, same `ADJ` block** | **0.796 (−0.021)** | **0.125 (+0.011)** |
| `w_od = 1` (pure WHO channel, no post-mortem one) | **0.771 (−0.045)** | 0.085 (−0.029) |
| `w_od` at U(0.62, 0.74) (slower composition) | **0.831 (+0.015)** | 0.125 (+0.010) |
| `m_od` at WHO's raw 5 d, no truncation allowance | 0.797 (−0.019) | 0.111 (−0.004) |
| `m_pm` shortened to U(10, 13) | 0.810 (−0.006) | 0.101 (−0.013) |
| `s_od` held at U(0.70, 0.90) | 0.821 (+0.004) | 0.110 (−0.004) |
| `LAB_TPC_CAP` removed (raw lab signal) | 0.816 (−0.000) | 0.115 (−0.000) |
| cases `q` held at U(0.044, 0.147) | 0.816 (−0.000) | 0.114 (−0.001) |
| `b_h` held at U(56, 116) | 0.817 (+0.000) | 0.114 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.817 (+0.000) | **0.082 (−0.033)** |
| **baseline (DRC deaths)** | **0.886** | **0.228** |
| deaths `m_com` held at U(9.046, 14.077) | 0.885 (−0.000) | 0.227 (−0.001) |
| **deaths `m_com` shortened 20 % (fast-swab reading)** | **0.866 (−0.020)** | **0.202 (−0.025)** |
| deaths `m_cte` held at U(6.782, 9.610) | 0.884 (−0.001) | 0.227 (−0.001) |
| deaths `s_com` held at U(0.96, 1.46) | 0.886 (+0.001) | 0.227 (−0.001) |
| deaths `w_com` held at U(0.545, 0.655) | 0.886 (+0.000) | 0.225 (−0.002) |
| deaths `q` held at U(0.0769, 0.2204) | 0.885 (−0.000) | 0.227 (−0.001) |
| deaths `b_h` held at U(56, 116) | 0.886 (+0.000) | 0.226 (−0.002) |
| deaths `b_h` at U(42, 46) | 0.886 (+0.000) | **0.177 (−0.050)** |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.003 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is now dominated by the composition parameter `w_od`, not by the median.**
Pushing it to 1 (pretending every eventually-reported case is in the onset-dated line list) takes
`u0` to **0.771**; pushing it down to 0.62–0.74 takes it to **0.831**. That ±0.03 band is the honest
width of this run's biggest judgement, it is wider than the whole of the pipeline-evidence move, and
it is the row a reader should check first. The `m_od` row shows the truncation allowance is worth
**−0.019** if dropped — i.e. adopting WHO's 5 days raw would *lower* the headline by about two
points, not reverse the structural change. **The `b_h at U(42,46)` rows again show that horizon 0 is
essentially robust to the tail assumption while the +4 residual is not** (−0.033 cases, −0.050
deaths — about a quarter and a fifth of their values). On the **death** side the single largest
sensitivity is the unresolvable tension of §3.9: reading the community channel as **20 % faster**
(the one-day Mudzi Bala swab-to-result turnaround) moves `u0` to **0.866** and `s4` to **0.202**.
Every other death-side block moves the headline by ≤ 0.001.

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-11-24** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method, and
none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>; preprint
   <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>.
   Reverse-time-hazard nowcasting on right-truncated triangles, demonstrated on public weekly DRC
   Ebola data; surges handled by "replacing the last data point … as the running median of the
   previous three data points" — the rule applied in §3.8.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/>; project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle normalised row
   by row to give the delay distribution; reporting delays "create downward bias in the latest data".
   The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %".
   The empirical shape behind the front-loaded case profile and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>;
   preprint fetched and text-extracted this run from <https://arxiv.org/pdf/2405.08841>.
   **Load-bearing in §2.2 and §3.1**, quoted verbatim: *"Not accounting for right truncation can lead
   to underestimating the mean delay"*; *"Right truncation causes the observed forward distribution
   to be shorter than the true underlying"*; *"Park et al. found that ignoring right truncation for a
   fast-growing epidemic with relatively long delays could result in underestimation of the mean
   delay distribution by up to 50 %"*; *"In a declining epidemic, right truncation will have a
   smaller impact on the forward distribution"*; and, for the dynamical-bias term, *"During the
   increasing phase of an epidemic, patients who were infected recently are overrepresented in the
   recent data, leading to underestimation of delay intervals. Conversely, when the epidemic is
   decreasing, patients with short delays are underrepresented … leading to the overestimation of
   delay intervals."*
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   (Publisher page and PubMed record refuse automated fetch; cited from the indexed record as in
   previous runs.) **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days. The
   external anchor for the level of the case routine mean, now **demoted below the in-outbreak
   measurement** (§4.3c).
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
    last updated 9 September 2026; **re-fetched 2026-11-24 and unchanged**). **Now load-bearing**, as
    the anchor for the post-mortem channel: onset-to-report Gamma with implied mean ≈ **4 days**,
    onset-to-death (two convolved Gammas, from a Bayesian reanalysis of the 2012 Isiro line list)
    implied mean ≈ **13 days**, and an onset-to-**notification** delay of implied mean ≈ **20 days**
    which that analysis deliberately does not use. The page also states that later situation reports
    can revise earlier totals and that this revision process is not modelled — the mechanism this
    task estimates. **No current-outbreak count, case, death or date is taken from this page.**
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
    (fetched 2026-11-10; carried forward). Methodological only; load-bearing for §3.9's circularity
    caveat: right-truncated counts "will typically show a decline in the number of reported
    observations in the most recent time points".
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>.
    **Deliberately NOT fetched this run**, because this run's parameters forbid taking
    current-outbreak figures from the web; the absence of that coherence check is recorded in §3.9.

Two bounded web searches were run on **2026-11-24**:
`nowcasting right truncation bias empirical delay distribution underestimates tail surveillance
method` returned ref 4 (and the CDC "Behind the Model: Nowcasting" explainer and the `surveillance`
R package reference, neither of which added anything beyond ref 4); and
`Bundibugyo Ebola DRC 2026 outbreak nowcast reporting delay backfill estimate` again surfaced
**no public nowcast or backfill estimate for this outbreak** — the only quantitative items returned
were situation-report mirrors, ECDC event pages and WHO Disease Outbreak News items, and **no
current-outbreak figure from any search result is used**.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, bed-occupancy shares and throughput proxies. No
laboratory, clinical, sample-handling, treatment or other operational protocol detail from any
source — in-repo or web — is used, reproduced or relied on, and none is present in the model code;
where an in-repo source mixed such content with a population-level finding (for example
treatment-centre stock-out reporting), only the facility-network availability share was taken.
`pharma_summary.json` was read far enough to establish that its recent content is treatment-protocol
material and was then **excluded from this analysis entirely** (§2.5).

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-11-24_nowcast_delay_model.py
```

(standard library only; ~2 min) prints the full derivation — the series provenance and the derived
anchor and cohort week, the pipeline holes and the no-revision assertion, the three-axis
reconciliation including its one failure, the weekly-increment / weekend-share / laboratory /
WHO-anchor / `w_od` cross-check / running-median / harmonisation / cascade / death-channel tables,
the explicit list of what the evidence cannot assess, every prior with its named per-signal
contribution, the Monte Carlo identities, the four-way level check, the sensitivity grid, the
implied counts with the CFR diagnostic and its degeneracy warning, and the prior-run scoring — and
writes the 18-row CSV.

Checks performed by the script and all passing (and re-verified independently after the run):

* **derivation, not assumption**: `anchor_date`, `current_week_ending`, the cohort days and the four
  horizon week endings are all computed from the series and the calendar; the script asserts
  `anchor 2026-11-20 = 11 762 / 5 775` against the runtime contract, that `current_week_ending` is a
  Sunday, and that the horizons are **2026-11-29 / 2026-12-06 / 2026-12-13 / 2026-12-20**;
* **three-axis reconciliation**: community + intra-CTE deaths equal the day's confirmed deaths on
  **6 of 6** itemised days; laboratory positives equal new confirmations on **6 of 6**; series
  increments equal narrative new counts on **6 of 6** for cases and **5 of 6** for deaths, the one
  failure (16 Nov, −2) being asserted explicitly rather than ignored;
* **no-revision assertion**: 2026-10-30 = 5 058, 2026-10-31 = 10 467 / 5 103, 2026-11-07 =
  10 920 / 5 323 and 2026-11-14 = 11 376 / 5 568 are all unchanged since the previous run;
* **harmonisation arithmetic** `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted, and
  the nineteen-day post-harmonisation death chain printed to show the batch never re-entered;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.816, deaths 0.886);
* 18 data rows, header **byte-identical** to `2026-11-17_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row; `horizon = 0` iff
  `quantity = unreported_this_week`;
* file re-read from disk after writing and re-validated independently of the script.
