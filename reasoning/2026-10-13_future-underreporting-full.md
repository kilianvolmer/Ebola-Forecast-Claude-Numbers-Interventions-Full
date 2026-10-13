# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-13 (Tuesday) · **information cutoff** 2026-10-13 00:00 UTC
**current_week_ending** 2026-10-11 (epi week 41, Mon 5 Oct – Sun 11 Oct 2026)
**anchor_date** 2026-10-10 (Saturday) · **anchor** 8 978 confirmed cases / 4 336 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-10-13_full.csv` (18 rows)
**Model code** `reasoning/code/2026-10-13_nowcast_delay_model.py`
(numpy seed 20261013, 200 000 parameter replicates, delay probabilities evaluated analytically)
**Prior run compared against** `forecasts/future_underreporting/2026-10-06_full.csv` and
`reasoning/2026-10-06_future-underreporting-full.md` (a prior, not copied). No
`prior_forecasts/` mount was provided; the previous run is read from the repository.

This estimates **recoverable reporting delay (backfill)** for epi week 41: of the DRC cases
and deaths of that week **that will eventually be reported as confirmed**, what share was
missing from the report covering that week, and what share arrives as **late reports** in
each of the following four weeks. It is **not** a four-week count forecast, and it
**excludes cases and deaths that are never reported at all** — those belong to the separate
underreporting task in `forecasts/underreporting/`.

> **Denominator.** As from the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones). The script also prints the pre-2026-09-29
> ("true cohort") parameterisation as a reconciliation diagnostic: on that older basis this
> week's figures would be `u0` 0.846 / `s4` 0.317 (cases) and 0.908 / 0.372 (deaths), against
> 0.855 / 0.335 and 0.903 / 0.358 last week.

**The structural news of this run is a clean split between the two halves of the pipeline.**
The **front end improved markedly**: laboratory throughput rose 9.0 % per day while positivity
fell 1.78 pp and tests per confirmed case rose 11.9 %; alert verification went from 84.9 % to
**99.0 %** with **investigation at 100 % on every published day**; contact follow-up rose
2.4 pp. The **back end deteriorated**: referral of investigated suspects fell 50.9 % → 48.7 %;
the national isolation census rose 14.1 % to a **record 1 066**; validated alerts were
**refused admission at the Mambasa treatment centre for lack of places** on 9 and 10 October;
and North Kivu — until now the strongest death-ascertainment performer in the country — now
carries an **explicit backlog of bodies carried over to the following day (44, 42, 51, 37,
48)**. Cases are confirmed by the front end and deaths by the back end, so `m_cases` is
**shortened ~3.8 %** while `m_cte` is **lengthened 6.0 %** and `m_com` **1.9 %**. Two further
facts frame the week: the GitHub data mirror **went stale again**, leaving two cells of the
reference series blank, and the laboratory indicator has now **flipped direction four weeks
running**, so it is acted on at about half weight.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°149 (reporting day 10 Oct) records 64 new confirmed cases and 21 confirmed deaths; "active and sustained community transmission" continues in Ituri, North Kivu and Haut-Uélé |
| Uganda, France, Kenya | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. (WHO ESR 21 records Kenya as a fourth affected country; that is spillover, not DRC backfill.) |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-10-10** (141 data rows). Last row **8 978 / 4 336**. The anchor is a
  **Saturday**, so EW41 is **6 of 7 days observed** (last run, a Friday anchor, gave 5 of 7).
* `data/processed/DRC_numerical_data_daily_metadata.json` —
  **the upstream mirror has gone stale again.** `github.files[*].downloaded_this_run` is
  **false** with `used_local_cache: true` and `latest_date 2026-10-06` for both the case and
  the death file, against last run's "downloaded this run, latest 2026-10-02". Every day from
  **2026-10-07 to 2026-10-10** therefore required an INSP gap-fallback scrape
  (`insp_gap_fallbacks`, SitReps N°146–149), and **four October dates are back in that list**
  after last run recorded none at all for September or October.
* **Two cells of the reference series are blank.** On 2026-10-07 and 2026-10-08 the INSP
  parser returned the spurious values **4** (cases) and **2** (deaths) — the same failure mode
  recorded in `github_parser_conflicts` for 1, 4, 5 and 6 October, where the mirror supplied
  the correct value — and with the mirror stale there was nothing to override them, so both
  cells were left empty. 2026-10-11 (Sunday) is not yet reported at the cutoff.
* `data/spread-summaries/spread_summary.json` `report_history` runs through
  `date_report 2026-10-11`, `file_name 2026-10-10_INSP_report.pdf`. The newest *reporting day*
  covered by the qualitative summaries is **Saturday 10 October** (SitRep N°149), matching the
  series. The cutoff is 2026-10-13, so **two reporting days (11, 12 Oct) are missing at the
  cutoff**, against three last run — the series' own lag **narrowed** from 4 to 3 days.
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession this week.** The
  log still ends at 2026-10-05 (N°140 superseded by N°141), the fifth such event. (The 7 Oct
  fallback entry carries `post_url .../sitrep-n146-mve-bdbv-07-10-2026-**2**/` and
  `pdf_url .../SitRep_MVEBDB_146_07_10_2026-**1**.pdf`, which look like a re-upload of that
  day's report, but the supersession log does not record it, so it is noted and **not** counted
  as evidence.)

### 2.2 Backfill events directly observed in the reference series

1. **Last run's observation was that the blank 2026-09-16 confirmed-deaths cell arrived at
   exactly 3 605.** It is still there. The pipeline demonstrably backfills.
2. **This run observes the mirror image: two fresh blanks.** 2026-10-07 and 2026-10-08 carry no
   cumulative case or death value. They are **recovered from the in-repo narrative**
   (`spread_summary.json` entry 0): SitRep N°146 states the country "reaches 8,787 cumulative
   confirmed cases and 4,242 confirmed deaths" and N°147 "8,845 cumulative confirmed cases and
   4,275 confirmed deaths". Both reconcile exactly with the neighbouring series rows and with
   the day's laboratory and death-channel counts (§2.3). The script asserts this.
3. **An entire reporting day is missing from the series.** There is **no 2026-10-03 row** and
   no SitRep N°142 anywhere in the repository. Its increment is recovered by difference from
   the 4 October cumulative: **102 confirmed cases and 34 confirmed deaths** — the largest
   single-day case count since the 2026-07-22 batch dump, and a report-gap catch-up rather
   than a measured day.

Together these are the strongest direct evidence of delay the series can supply. The published
series is a **report-date cumulative that is never revised backwards** (§3.8), so case-level
backfill is invisible in it by construction; what is visible is the *pipeline* backfill, and it
is live in both directions this week.

### 2.3 The cohort week reconciles day by day on three independent axes

INSP SitReps N°144–N°149 (`spread_summary.json` entry 0; `npi_summary.json` entry 5;
`context_summary.json` entries 265, 209) against the series. Script section 1, all three axes
**YES**:

| date | SitRep | cum. cases | Δcases | cum. deaths | Δdeaths | community + intra-CTE | samples | lab positives |
|---|---|---|---|---|---|---|---|---|
| Sun 4 Oct | N°143 | 8 603 | — | 4 148 | — | 23 + 11 | 331 | 59 |
| Mon 5 Oct | N°144 | 8 665 | 62 | 4 178 | 30 | 20 + 10 ✓ | 311 | **62 ✓** |
| Tue 6 Oct | N°145 | 8 728 | 63 | 4 205 | 27 | 17 + 10 ✓ | 523 | **63 ✓** |
| Wed 7 Oct | N°146 | **8 787*** | 59 | **4 242*** | 37 | 26 + 11 ✓ | 393 | **59 ✓** |
| Thu 8 Oct | N°147 | **8 845*** | 58 | **4 275*** | 33 | 14 + 19 ✓ | 390 | **58 ✓** |
| Fri 9 Oct | N°148 | 8 914 | 69 | 4 315 | 40 | 30 + 10 ✓ | 431 | **69 ✓** |
| Sat 10 Oct | N°149 | 8 978 | 64 | 4 336 | 21 | 13 + 8 ✓ | 445 | **64 ✓** |
| **Mon–Sat** | | | **375** | | **188** | **120 + 68** | **2 493** | **375** |

\* recovered from the narrative because the series cell is blank (§2.2).

Axis 1 — every day's case increment equals that day's national laboratory positive count.
Axis 2 — community + intra-CTE deaths equals that day's death increment, every day.
Axis 3 — the narrative cumulative equals the series cumulative on every day the series carries
one. The two recovered cells sit inside a chain that closes to the unit on both sides
(8 728 + 59 = 8 787; 8 787 + 58 = 8 845; 8 845 + 69 = 8 914 ✓).

**External coherence (not a data source).**
(i) In-repo: `spread_summary.json` entry 0 reports **WHO AFRO external situation report 21**
(data as of 4 October) publishing "**487 confirmed cases and 224 confirmed deaths … in the week
ending 4 October**" — exactly the EW40 series increments computed in §3.2.
(ii) Web: ECDC's outbreak page, last updated **12 October 2026** with DRC figures to
**10 October**, matches the in-repo anchor date, and repeats that *"Data reported by DRC on
confirmed cases and deaths are under continuous review and harmonisation"*
(<https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>, fetched
2026-10-13). **No current-outbreak figure is taken from the web.**

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°149
(reporting day 2026-10-10). Entries relied on: `npi_summary` 5 (daily samples analysed and
positives by province, with the new living/deceased split of positives); `context_summary`
7, 30, 56, 62, 237 (Ituri rings, decontamination, teams, transport), 18 (contact follow-up),
19 (points of entry, bed refusals, ambulance failure), 63 (Ituri post-mortem swab refusals),
70 (national safe-burial performance and the North Kivu carry-over backlog), 89, 100, 134
(North Kivu), 150, 176, 184 (Haut-Uélé), 157 (care outside standards-compliant structures),
186, 196, 214, 219, 274, 283 (Bas-Uélé), 194 (pillar reporting completeness), 198, 206, 238,
262, 271, 278, 284 (security and access), 209 (national alert cascade), 215
(investigation-to-referral gap), 225 (Sud Ubangi), 241 (Isiro construction), 265 (daily
positivity), 276 (laboratory network consolidation); `spread_summary` 0 and 1 (daily national
and Ituri SitRep narrative, including WHO ESR 21); `pharma_summary` 69 (vaccination cadence,
used only as context on reporting rhythm).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The anchor is a Saturday: EW41 is 6 of 7 days observed

One day (Sunday 11 October) must be imputed, against two last run. The script computes the
mean **Sunday** share over the ten completed post-dump weeks EW31–EW40 (not typed in):

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | EW37 | EW38 | EW39 | EW40 | **mean** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cases | .1000 | .1503 | .1187 | .1243 | .1143 | .1399 | .1014 | .1284 | .1279 | .1211 | **0.1227** |
| deaths | .1852 | .1678 | .1444 | .1258 | .1444 | .1848 | .1232 | .1486 | .1198 | .1518 | **0.1496** |

(EW40's Sunday increment comes from SitRep N°143 rather than a series difference, because the
2026-10-03 row is absent.)

EW41 completed: cases 375 / (1 − 0.1227) = **427.4**, deaths 188 / (1 − 0.1496) = **221.1**.

**This rule is much stronger than last week's**, because only one day is imputed. Leave-one-out
backtest (script §2): case errors +2.88 %, −3.48 %, +0.49 %, −0.21 %, +1.05 %, −2.18 %,
+2.70 %, −0.73 %, −0.67 %, +0.19 %; death errors −4.63 %, −2.37 %, +0.68 %, +3.11 %, +0.67 %,
−4.58 %, +3.45 %, +0.12 %, +3.91 %, −0.29 %. Mean absolute error **1.46 %** (cases) and
**2.38 %** (deaths), against last week's two-day rule at 4.1 % / 6.8 %. **The completion feeds
the implied-count arithmetic (§6) only; the published fractions do not depend on it**, because
horizon 0 is defined as the report covering through Sunday 11 October either way.

*Last run's convention, scored:* it predicted **448.1** cases and **223.2** deaths for EW40;
realised **487 / 224** — errors **−8.0 %** and **−0.4 %**. The case miss is *entirely* the
unpublished Saturday 3 October, whose 102 confirmations no weekend-share rule could have
anticipated; the death side was almost exact.

### 3.2 Report-date weekly increments: the flow turned down again

| week | days | Δcases | Δdeaths |
|---|---|---|---|
| EW37 | 7 | 572 | 284 |
| EW38 | 7 | 475 | 222 |
| EW39 | 7 | 383 | 192 |
| EW40 | 7 | **487** | **224** |
| **EW41** | **6 (Mon–Sat)** | **375** | **188** |

Like-for-like **Mon–Sat**: cases **428 → 375 (−12.4 %)**; deaths **190 → 188 (−1.1 %)**.
Completed-week ratios: EW40 → EW41 **0.878** (cases) and **0.987** (deaths); the two-week
EW39 → EW41 ratios are **1.116** and **1.151**.

**Read carefully, EW40 was inflated by its own report gap.** Of EW40's 487 cases, **102 (21 %)
fell on the unpublished Saturday 3 October** and arrived in the 4 October cumulative. Strip
that catch-up character out and EW40 was not as high as it looks, so EW41's −12.4 % overstates
the decline. Over two weeks the level is modestly *rising*. Both readings are used below: the
one-week decline drives the dynamical-bias correction (§4.3), the two-week rise restrains it.

### 3.3 The laboratory signal flipped back — for the fourth week running

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), six published
reporting days each, like-for-like:

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW40 (28 Sep – 4 Oct, 6 published days) | 2 288 | 381.3 | 385 | 16.83 % | **5.94** |
| **EW41 (5–10 Oct)** | **2 493** | **415.5 (+9.0 %)** | 375 | **15.04 % (−1.78 pp)** | **6.65 (+11.9 %)** |

A **rising testing denominator at falling positivity with more tests per confirmed case** is the
"expansion" signature — the same signature on which the 2026-09-29 run *shortened* `m`, and the
exact mirror of last week's evidence. It is confounded in the opposite direction to last week's:
with *fewer* confirmations now, constant effort yields *more* tests per case, so part of the
5.94 → 6.65 improvement is the decline itself.

**The decisive fact is that this indicator has now flipped in each of the last four weeks:**
EW38 long → EW39 short → EW40 long → EW41 short. Last run's file already drew the conclusion
("it is a noisy, confounded indicator, and this run therefore moves `m` by half of what that
indicator alone would imply"); a fourth flip confirms it. `m_cases` is therefore shortened by
about half of what the indicator alone would support.

Capacity remains far from binding: WHO (in-repo, `npi_summary` 5, data of 4 Oct) records 26
active laboratories with combined capacity above 4 700 samples per day, so utilisation is
415.5 / 4 700 ≈ **8.8 %**. WHO adds that the priority has shifted "from expansion to
consolidation and sustained performance", explicitly listing **turnaround-time monitoring**
among the gaps — i.e. the constraint is flow and result return, which is what `m` represents.

### 3.4 The alert cascade: the best verification of the series, but the epicentre went dark twice

INSP national daily figures (`context_summary.json` entries 209 and 215):

| date | alerts | verified | ver % | validated | investigated | transferred | ref % | note |
|---|---|---|---|---|---|---|---|---|
| 30 Sep | 2 688 | 1 556 | 57.9 % | 425 | 407 | 213 | 52.3 % | worst of the series |
| 1 Oct | 2 402 | 2 393 | 99.6 % | 514 | 514 | 255 | 49.6 % | |
| 2 Oct | 2 493 | 2 492 | 99.9 % | 405 | 405 | 207 | 51.1 % | |
| **6 Oct** | **3 035** | **3 035** | **100 %** | 494 | 494 | 256 | 51.8 % | |
| **7 Oct** | **3 197** | **3 197** | **100 %** | 506 | 506 | 267 | 52.8 % | |
| **8 Oct** | 1 722 | 1 722 | **100 %** | 270 | 270 | 114 | 42.2 % | **Ituri + Sud-Ubangi absent** |
| **9 Oct** | 3 149 | 3 059 | 97.1 % | 473 | 473 | 219 | 46.3 % | |
| **10 Oct** | 1 713 | 1 672 | 97.6 % | 310 | 310 | 143 | 46.1 % | **Ituri + Sud-Ubangi absent** |

Weighted over published days: verification **84.9 % → 99.0 % (+14.0 pp)**, with **investigation
at 100 % on every single EW41 day**. That is the strongest front-end week of the outbreak and
the principal reason `m_cases` shortens.

**Against that, five things did not improve:**

* **Referral of investigated suspects fell**: 50.9 % → **48.7 %** weighted (WHO's own weekly
  figure for 28 Sep – 4 Oct is 52.4 %, "broadly unchanged from 51.2 % previously"). INSP's
  daily reads fall to **42.2 %** and **46.1 %** on 8 and 10 October (`context_summary` 215).
* **The epicentre transmitted no alert data at all on 8 October and neither alert nor
  contact-follow-up data on 10 October** (`context_summary` 194, 18), so the national alert
  series is not comparable day to day and the week's cascade is scored on an incomplete
  denominator. Ituri's community-engagement reporting covered 10 of 28 health zones (36 %) on
  8 and 9 October.
* **Points of entry are failing to convert detection into referral at the epicentre**: on
  9 October the one validated live alert at Mabakese was not referred **for want of places at
  the Mambasa treatment centre** (0 % transfer); on 10 October only **1 of Ituri's 5 validated
  live alerts was referred (20 %)**, two having been **refused admission for lack of places**
  and two having refused transfer. On 5 October a validated suspect in North Kivu could not be
  evacuated **for want of an ambulance** (0 % transfer) (`context_summary` 19).
* **Security closed three crossings and forced escorted work**: Avakubi and Zunguluka (Ituri)
  non-functional on 9 and 10 October; Butuhe (North Kivu) closed for a fortnight; a
  decontamination team attacked at Boikeni on 7 October and a burial team at Bundji on 8–9
  October, with **all** North Kivu burial, swabbing and decontamination work under escort
  throughout 7–10 October; in Tshopo a surveillance focal point was seriously wounded on
  6 October (`context_summary` 198, 262, 271, 278, 284).
* **Contact follow-up improved but stayed far below target**: 80.4, 82.0, 80.0, 83.5, 83.1,
  81.0 % (mean **81.7 %** against EW40's **79.2 %**), never reaching the 95 % threshold, with
  North Kivu at 76.0–80.2 % and the epicentre excluded from the 10 October figure
  (`context_summary` 18).

### 3.5 Deaths: the weight moved back to the faster channel while a new queue opened behind it

`spread_summary` entry 0, day by day (community post-mortem swab, intra-treatment-centre):

| | community | intra-CTE | community share |
|---|---|---|---|
| EW37 | 170 | 79 | 68.3 % |
| EW38 | 114 | 75 | 60.3 % |
| EW39 (Mon–Sat) | 105 | 64 | 62.1 % |
| **EW40 (6 published days)** | **131** | **59** | **68.9 %** |
| **EW41 (6 days)** | **120 (−8.4 %)** | **68 (+15.3 %)** | **63.8 % (−5.1 pp)** |

So last week's shift *to* the slow channel partly reversed: `w_com` comes down from a midpoint
of 0.680 to **0.645**. The observed weekly shares oscillate in a 60–70 % band and the prior
follows that band rather than the last point.

**But the community pipeline is visibly queueing, and in a new place.** Until this week North
Kivu was the country's strongest performer (100 % of burial alerts acted on and 95.6–100 %
swabbed in EW40). It now carries an **explicit backlog of bodies carried over to the following
day — 44 (4 Oct, WHO), 42 (5 Oct), 51 (8 Oct), 37 (9 Oct), 48 (10 Oct)** — and acted on only
**50 of 87 expected burials on 9 October (64.9 %)** and **53 of 101 on 10 October (52.5 %)**,
although **its swabbing records no failure at all** (`context_summary` 70). Bodies it reaches
are still sampled; it is reaching about half of them.

At the epicentre the denominator grew and coverage of it fell:

* Ituri's **burial-alert denominator** rose from **82.6/day (EW40)** to **100.0/day (EW41),
  +21.1 %**, and only **66.5 %** of alerts produced a safe burial (61.5, 78.0, 73.6, 57.6,
  62.6, 64.8 %).
* Ituri's **swab coverage of that denominator improved**, 68.3 % → **72.5 % (+4.2 pp)**:
  65/96, 69/100, 84/106, 67/99, 65/91, 85/108. Refusals and resistance nonetheless defeated
  **20.8 %, 32.3 %, 28.6 % and 21.3 %** of sampling attempts on 7–10 October, at Bambu,
  Mambasa, Mangala, Fataki, Mandima, Komanda, Nyankunde, Mongbwalu and Nia-Nia
  (`context_summary` 63), and INSP lists insufficient teams at Komanda, Mangala and Mandima and
  insufficient safe-burial inputs on 9 and 10 October (`context_summary` 237).

These two pull in opposite directions, which is why **`m_com` is lengthened only 1.9 %**: the
queue is in the burial/collection step, not in the laboratory step.

The **intra-CTE return path**, by contrast, deteriorated unambiguously, and for the first time
the constraint is explicit:

* the national **isolation census** rose from a mean of 843.8 (EW40) to **962.8 (EW41),
  +14.1 %**, with a **record 1 066 on 6 October** (series column
  `national_suspected_cases_in_isolation`);
* North Kivu's share of patients held **outside standards-compliant structures** reached its
  worst level yet — **33.1 % (7 Oct)**, 31.4, 31.2, 31.2 % — against 29.4 % mean in EW40
  (`context_summary` 157);
* **admissions were refused for lack of places at the Mambasa treatment centre** on 9 and
  10 October (`context_summary` 19) — the first explicit bed refusal at the epicentre;
* **Bas-Uélé's non-compliant transit census rose from 16 to 26** patients across nine sites,
  and **two confirmed Ganga cases were still not isolated on 9 October**, their secure transfer
  only "being planned as a matter of urgency" (`context_summary` 196, 215).

Hence **`m_cte` is lengthened 6.0 %**, the largest single parameter move of this run.

Failures that belong to the **permanent undercount** rather than to the delay — and so to the
`p_perm` diagnostic, not to `m`: Ituri's 22/32/26/23 unswabbed bodies and the hardened
resistances behind them; the Tshopo bodies not swabbed (3 of 8 expected on 7 October); and
Bas-Uélé's continuing burial failures.

### 3.6 The batch channel: the lumpiness bound collapses on cases, eases on deaths

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script:

| | daily excesses | bound |
|---|---|---|
| cases EW40 (7 d, incl. recovered 3 Oct) | 6, 0, 23, 21, 0, 26, 0 | 76 / 487 = **0.156** |
| **cases EW41 (6 d)** | **0, 1, 0, 0, 10, 5** | **16 / 375 = 0.043** |
| deaths EW40 (7 d) | 7, 0, 8, 0, 10, 0, 0 | 25 / 224 = **0.112** |
| **deaths EW41 (6 d)** | **0, 0, 7, 3, 7, 0** | **17 / 188 = 0.090** |

EW41's daily case counts — **62, 63, 59, 58, 69, 64** — are the smoothest run of the whole
series (coefficient of variation ≈ 6 %). The case bound falls by **72 %**; the death bound eases
by about a fifth. `q_cases` is cut accordingly and `q_deaths` only trimmed.

### 3.7 Why `q` does not fall to zero

* The last **full provincial harmonisation was 22 July**, now **80 days** before the anchor
  against an observed cadence of 17–19 days. `b_h` follows it up to 80.
* Ituri's **"confirmed deaths still to be allocated by health zone" block** stood at **493** on
  2 October (`spread_summary` 1) and **has not been republished since — silent again for eight
  days**. The attribution backlog is unresolved, not cleared.
* The **data pipeline itself backfilled in both directions this week** (§2.2): two fresh blanks
  created by a stale mirror, after last week's blank arrived at the inferred value.
* **ECDC states publicly** that DRC's confirmed case and death data are "under continuous
  review and harmonisation" (§2.3).

**Why the quiet weeks do not mean "no backfill".** The published series is a **report-date
cumulative** that is never revised backwards: a late report for an EW41 occurrence appears
inside the *report-date increment of a later week*, never as a visible revision to EW41. `q`
captures only the *additional*, lumpy harmonisation route. The routine delay — which carries
~90 % of the mass — is invisible in this series by construction, which is why the delay
distribution must be specified from pipeline evidence and external benchmarks rather than read
off a reporting triangle.

### 3.8 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public
  onset-by-delay matrix for this outbreak and no published onset-date curve. The delay PMF is
  *specified*, not *estimated*. This is the dominant uncertainty.
* **No turnaround-time series.** WHO names turnaround-time monitoring as a gap still to be
  closed, so the single most direct measurement of `m` is absent.
* **No onset-to-report gap.** Neither INSP nor WHO publishes the interval between symptom onset
  and confirmation, so §3.3's testing-intensity ratio is a *proxy* for the delay, not a
  measurement of it.
* **One of the cohort's seven days is unobserved** (Sunday 11 October), and **two more were
  blank in the reference series** and had to be recovered from the narrative. The recovery is
  exact and triply reconciled, but it depends on the qualitative summaries rather than on the
  numeric file.
* **The epicentre is missing from the national alert and contact-follow-up tables on two of six
  days**, so the cascade is scored on an incomplete and non-comparable denominator.
* **Ituri publishes no direct swab count for 7–10 October**, only the number of failures, so the
  epicentre's swab coverage on those days is a complement (alerts − failures), not a published
  figure.
* **The 2026-10-03 reporting day does not exist in the repository at all**, so EW40's internal
  shape — and therefore the like-for-like comparison that drives the dynamical-bias correction
  — rests on one day recovered by difference.
* **Security and access** are quantified only as counts of closed crossings and incidents
  (three crossings down, four assaults, all North Kivu burial work under escort); their
  contribution to the delay tail cannot be separated out.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset) week and columns by reporting delay; the delay distribution is applied to the
right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date cumulative counts
and **no public reporting triangle**, so the delay distribution is specified *parametrically*
from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and nowcasting
benchmarks (§8), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 5 Oct … 6 = Sun 11 Oct,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW41's own report iff `j + D <= 6` (the report covering through Sun 11 Oct); present
by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: 200 000 replicates, seed 20261013. The script asserts
both identities and the pointwise monotonicity (script §5, all OK).

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median
and the target built from the **rounded** published `u0` and `l_k` medians, which makes the
identities exact **in the written file** while preserving the Monte Carlo interval widths. The
shifts this run (printed by the script) are **cases +0.0020, +0.0069, +0.0073, +0.0076** and
**deaths +0.0008, +0.0011, +0.0015, +0.0021** for k = 1…4. The raw Monte Carlo medians of
`still_unreported_+4` are therefore **0.093** (cases) and **0.178** (deaths) against the
published **0.101** and **0.180**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | (diagnostic p_perm) |
|---|---|---|---|---|---|
| **DRC cases** | U(4.70, 7.90) | U(0.74, 1.17) | U(0.035, 0.135) | U(52, 80) | U(0.13, 0.36) |
| **DRC deaths — community** | U(8.30, 12.90) | U(0.94, 1.32) | U(0.060, 0.185) | U(52, 80) | U(0.13, 0.34) |
| **DRC deaths — intra-CTE** | U(6.60, 9.30) | U(0.56, 0.90) | (same) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.57, 0.72) | | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-10-06 | **2026-10-13** | basis |
|---|---|---|---|
| cases `m` | U(4.9, 8.2) | **U(4.70, 7.90)** (midpoint 6.55 → **6.30 d**, −3.8 %) | **For shortening:** laboratory throughput **+9.0 %/day** at positivity **−1.78 pp** with **+11.9 % tests per confirmed case** (§3.3); alert verification **84.9 → 99.0 %** with **investigation at 100 % on every published day** and validated suspects averaging ~400/day (§3.4); contact follow-up **+2.4 pp**; the series' lag to the cutoff **narrowed 4 → 3 days**; and the dynamical-bias correction now points the **same** way (§4.3). **Against:** referral of investigated **50.9 → 48.7 %**; the **epicentre transmitted no alert data on 8 and 10 Oct**; the **GitHub mirror went stale again**, leaving two blank cells in the reference series after last week's complete catch-up; two Ituri crossings non-functional for insecurity. **Moved by about half of what the laboratory indicator alone implies**, because that indicator has now flipped **four weeks running**. Lands between the 2026-09-29 midpoint (6.20 d) and the 2026-10-06 midpoint (6.55 d) |
| cases `s` | U(0.76, 1.20) | **U(0.74, 1.17)** | Narrowed slightly. EW41's daily case counts (62, 63, 59, 58, 69, 64) are the **smoothest run of the series** and the running-median lumpiness bound collapses **0.156 → 0.043**. Not narrowed further: the immediate lead-in contains the unpublished Saturday 3 Oct with **102** confirmations, and the epicentre went dark in the national tables on two of six days, so some of the smoothness may be an artefact of what is published |
| cases `q` | U(0.045, 0.160) | **U(0.035, 0.135)** | The running-median bound fell **72 %** and no excess day exceeds 10. Floor kept well above zero: the pipeline demonstrably backfills (**two blank cells created this week**, last week's blank arrived at the inferred value), the harmonisation is **80 days overdue**, and ECDC states the counts are "under continuous review and harmonisation" |
| deaths `m_com` | U(8.1, 12.7) | **U(8.30, 12.90)** (+1.9 %) | **North Kivu now carries an explicit, quantified, persistent backlog of bodies carried over to the following day — 44, 42, 51, 37, 48 — with burial coverage falling from 100 % to 52.5–64.9 %**; Ituri's burial-alert denominator **+21.1 %/day** with only **66.5 %** of alerts acted on; refusals defeating **20.8–32.3 %** of Ituri's sampling attempts; all North Kivu burial, swabbing and decontamination work **under escort** after two assaults. **Lengthened only slightly** because Ituri's swab coverage **improved 68.3 → 72.5 %** and North Kivu records **no swab failure at all** — the queue is in the collection step, not the laboratory step |
| deaths `m_cte` | U(6.2, 8.8) | **U(6.60, 9.30)** (+6.0 %) — **the largest move of this run** | The intra-treatment-centre return path is now **explicitly capacity-constrained**: validated alerts **refused admission at the Mambasa treatment centre for lack of places on 9 and 10 Oct**; national isolation census **+14.1 % to a record 1 066**; North Kivu's share of patients outside standards-compliant structures at its **worst level yet (33.1 %)**; Bas-Uélé's non-compliant transit census **16 → 26** with **two confirmed cases still not isolated on 9 Oct**; referral of investigated suspects falling |
| deaths `w_com` | U(0.60, 0.76) | **U(0.57, 0.72)** (midpoint 0.680 → **0.645**) | Observed community share of confirmed deaths, like-for-like six published days: **68.9 % → 63.8 %**, community **−8.4 %** against intra-CTE **+15.3 %**. Weekly series 76.0, 68.3, 60.3, 62.1, 68.9, 63.8 — it oscillates in a 60–70 % band, so the prior tracks the band rather than the last point. This partly **reverses** last week's shift to the slow channel |
| deaths `q` | U(0.065, 0.200) | **U(0.060, 0.185)** | Running-median death bound **0.112 → 0.090**, eased but not collapsed. Stays well above `q_cases` because the Ituri **"to be allocated" block of 493 confirmed deaths has gone silent again without being resolved**, and because the one observed full harmonisation (22 Jul) moved deaths **+22.8 %** against cases **+14.5 %** |
| `b_h` | U(48, 72) | **U(52, 80)** | Upper end = the elapsed interval since the last full provincial harmonisation (22 Jul → 10 Oct = **80 days**) against an observed 17–19-day cadence; lower end stays above van de Kassteele et al.'s D ≈ 42 d (~99 % complete in six weeks in a **strong** European system). Under the eventually-reported denominator the >+4-week residual is driven entirely by this tail, so `b_h` is drawn rather than fixed |
| `p_perm` (diagnostic only) | cases U(0.14,0.37), deaths U(0.12,0.32) | **cases U(0.13, 0.36), deaths U(0.13, 0.34)** | cases: positivity fell 1.78 pp on a 9 % larger testing denominator, so the unobserved share eases marginally. deaths: North Kivu's burial coverage halved, Ituri's refusals ran 20.8–32.3 %, Tshopo swabbed 3 of 8 expected bodies on 7 Oct |

### 4.3 The dynamical-bias correction reverses sign again — and again agrees with the evidence

Charniga et al. 2024 (§8 ref 4, re-verified directly this run): right truncation produces "an
overrepresentation of shorter intervals when estimating delays"; "during the increasing phase of
an epidemic, patients with short delays are overrepresented in the recent data"; and "when the
epidemic is decreasing, patients with long delays are overrepresented in the recent data" —
i.e. a decline **overestimates** the delay.

Last week the flow was rising, so the argument said the naive read was biased short and it
agreed with a lengthening. **This week the Mon–Sat flow fell 12.4 %, so the argument says the
naive read is biased long, and it agrees with the laboratory evidence** — for the second week
running the two point the same way, now both toward shortening.

**It is deliberately not used to shorten further**, for two disclosed reasons: (i) the apparent
decline is inflated by EW40's unpublished Saturday, 102 of whose 487 cases were a report-gap
catch-up, and the two-week EW39 → EW41 ratio is **1.116** (cases) and **1.151** (deaths), i.e.
*rising*; and (ii) the tests-per-case improvement is itself mechanically produced by the very
decline that triggers the correction (§3.3), so counting both at full weight would double-count
one phenomenon.

### 4.4 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-10-06 run |
|---|---|---|---|
| DRC cases | **10.08 d** | **12.29 d** | 10.75 / 13.04 |
| DRC deaths | **16.84 d** | **19.19 d** | 16.73 / 18.88 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). This run's **routine** case mean of
10.08 d sits *below* that CI; the **mixture** mean of 12.29 d sits ~3 % above its upper bound —
noticeably closer than last week's 13.04 d. That remaining excess is entirely the lumpy channel,
pinned to a harmonisation now **80 days overdue** and to a 493-deep unallocated death block, in
an outbreak more than twice the size of the 2018–19 one. The DRC-death mixture mean of 19.19 d
sits well above it, as it should: death ascertainment runs through swab → burial team →
laboratory → consolidation, and that chain still carries ~64 % of the weight while its two main
provinces both now hold queues.

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
re-fetched 2026-10-13 and **unchanged**) uses an **onset-to-report delay with implied mean
≈ 4 days**, an **onset-to-admission delay with implied mean ≈ 4 days** and an **onset-to-death
delay with implied mean ≈ 13 days**, all from a Bayesian reanalysis of the 2012 Isiro line list.
Report-as-confirmed sits downstream of admission (testing, result return, consolidation), so a
routine case mean of 10.1 d and a death mean of 16.8 d are consistent with those anchors.
**No current-outbreak count is taken from that page.**

### 4.5 Sensitivity (median `u0` / `s4`, one block at a time, paired random stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.795** | **0.093** |
| cases `m` held at 2026-10-06's U(4.9, 8.2) | **0.804 (+0.009)** | 0.097 (+0.004) |
| cases `m` at 2026-09-29's U(4.6, 7.8) | 0.791 (−0.004) | 0.092 (−0.001) |
| cases `s` held at U(0.76, 1.20) | 0.792 (−0.003) | 0.097 (+0.004) |
| cases `q` held at U(0.045, 0.160) | 0.799 (+0.004) | **0.103 (+0.009)** |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.795 (0.000) | **0.072 (−0.021)** |
| `b_h` held at U(48, 72) | 0.795 (0.000) | 0.089 (−0.004) |
| **baseline (DRC deaths)** | **0.880** | **0.178** |
| deaths `m_com` held at U(8.1, 12.7) | 0.878 (−0.002) | 0.175 (−0.002) |
| deaths `m_cte` held at U(6.2, 8.8) | **0.875 (−0.004)** | 0.176 (−0.002) |
| deaths `w_com` held at U(0.60, 0.76) | 0.879 (−0.000) | 0.182 (+0.004) |
| deaths `q` held at U(0.065, 0.200) | 0.881 (+0.001) | 0.182 (+0.004) |
| deaths `b_h` held at U(48, 72) | 0.880 (0.000) | 0.172 (−0.006) |

(Sensitivity baselines are recomputed on a 60 000-draw paired stream and so differ from the
published medians by ≤ 0.008 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is the `m` judgement and nothing else** — reverting `m_cases` alone to
last week's range moves `u0` by **+0.009**, which is exactly the whole week-on-week change of
−0.010. Going all the way to the 2026-09-29 range would move it only a further −0.004, so the
chosen midpoint sits where it should between the two. **The death headline is now driven by
`m_cte`** (−0.004 if reverted), the first time a capacity parameter rather than a compositional
one has led the death side; `w_com` and `q_deaths` move only the tail. The four-week residual
`s4` is driven by the **tail** parameters `b_h` and `q`, which is the expected ordering once
never-reported cases are excluded.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.795** (0.729 – 0.854) | 0.416 | 0.164 | 0.074 | 0.040 | **0.101** (0.057 – 0.151) |
| **deaths** | **0.880** (0.848 – 0.909) | 0.346 | 0.193 | 0.100 | 0.061 | **0.180** (0.132 – 0.227) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **52.3 %** | 73.0 % | **87.4 %** | 0.101 |
| deaths | **39.3 %** | 61.2 % | **79.5 %** | 0.180 |

**Reading the numbers.** About **80 % of epi week 41's eventually-reported cases** and **88 % of
its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6.3 days against occurrence days spread across the
week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **just over half the gap closes within one week** and **87 % within
four**, leaving about a tenth of the cohort arriving later than four weeks. Deaths start slower
(39.3 % in +1) and stay slower throughout (79.5 % within +4, residual 0.180), because death
ascertainment runs through the post-mortem swab → burial team → laboratory → consolidation
chain, and that chain still carries ~64 % of the weight while both of its main provinces now
hold queues.

The case profile is **steeply front-loaded** (0.416, 0.164, 0.074, 0.040) — a fast 1–2-week
laboratory catch-up, marginally *steeper* than last week's because `m` shortened. The death
profile is **flatter and longer-tailed** (0.346, 0.193, 0.100, 0.061 with a 0.180 residual),
which is the two-component model doing its job: the intra-CTE share (now ~36 % of deaths)
reports faster from inside the system, while the community share drags — though this week the
intra-CTE component itself slowed, which is why the death headline did not fall with the case
headline.

Empirically this shape is conservative in the right direction: Wolffram et al. (§8 ref 3,
re-verified directly this run) found that in **Germany** same-day values covered only 50–60 % of
ultimately reported hospitalizations, "around 85 % were reached after 14 days", and upward
corrections of more than 3 % were still occurring "even after 70 days", with teams' chosen
maximum delays of ~40 days judged "too low". A ~10 % (cases) / ~18 % (deaths) residual beyond
four weeks in DRC is modest against that benchmark.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`, with `R_W` the Sunday-completed EW41
report-date total (**427.4 cases, 221.1 deaths**, §3.1).

`G` is re-centred **[0.80, 1.18], central 0.95** (last run: [0.88, 1.30], central 1.05). Lower
reference: the realised EW40 → EW41 completed ratios of **0.878** and **0.987**, which however
unwind EW40's report-gap catch-up rather than measuring occurrence growth. Upper reference: the
two-week EW39 → EW41 ratios of **1.116** and **1.151**.

| | G = 0.80 | **G = 0.95** | G = 1.18 |
|---|---|---|---|
| cases: eventually-reported EW41 cohort | 272 | **390** | 546 |
| — in EW41's own report | 56 | **80** | 112 |
| — arriving late, +1…+4 | 189 | **271** | 380 |
| — arriving later than +4 | 28 | **39** | 55 |
| deaths: eventually-reported EW41 cohort | 122 | **196** | 309 |
| — in EW41's own report | 15 | **24** | 37 |
| — arriving late, +1…+4 | 85 | **137** | 216 |
| — arriving later than +4 | 22 | **35** | 56 |
| **implied cohort CFR** | 44.8 % | **50.2 %** | 56.5 % |

The series' crude cumulative CFR at the anchor is **48.3 %** (4 336 / 8 978). The implied EW41
cohort CFR of **50.2 %** at the central `G` sits 1.9 pp above it — a smaller gap than last run's
2.7 pp, consistent with the community death share falling back. North Kivu, whose cumulative
confirmed-case fatality runs above the national average, continues to supply a large share of
confirmations, so a cohort CFR slightly above the cumulative figure is the expected direction.

---

## 7. Comparison with the 2026-10-06 forecast, and what changed

What can be checked against what has since been observed:

1. **Its Sat+Sun completion of EW40 undershot on cases and was near-exact on deaths**: 448.1
   predicted against **487** realised (−8.0 %) and 223.2 against **224** (−0.4 %). The entire
   case miss is the **unpublished Saturday 3 October**, which carried **102** confirmations and
   has no SitRep anywhere in the repository — a failure mode no weekend-share rule can
   anticipate, and itself a reporting-delay event. This run returns to a **one-day** Sunday rule
   whose leave-one-out error is **1.46 % / 2.38 %**, a third of last week's two-day rule.
2. **WHO independently confirmed the realised week.** WHO AFRO ESR 21 (in-repo via
   `spread_summary` 0) publishes "487 confirmed cases and 224 confirmed deaths … in the week
   ending 4 October" — exactly the series increments. The reference series is externally sound.
3. **Its central case judgement — that the delay had lengthened — is again partly reversed by
   the data it rested on.** It lengthened `m_cases` on EW40's falling throughput at rising
   positivity. One week later throughput rose 9.0 %, positivity fell 1.78 pp and tests per
   confirmed case went 5.94 → 6.65. **The laboratory indicator has now flipped in each of the
   last four weeks.** That is the finding, and this run therefore moves `m` only about half of
   what the indicator alone implies, landing between the last two runs' midpoints rather than
   fully reverting.
4. **Its reading of the alert cascade was vindicated and then exceeded.** It argued that the
   30 September verification collapse was a one-day event cleared within a day, and declined to
   lengthen `m` to the EW38-era level on that basis. EW41 verified **100 %, 100 %, 100 %,
   97.1 %, 97.6 %** with **100 % investigation every day** — the best week of the outbreak. The
   judgement to damp that one bad day was right.
5. **Its death-side diagnosis was half right and has been overtaken in a new place.** It read
   the community channel as deteriorating at Ituri and offset by a strong North Kivu, and
   lengthened `m_com` only 2.4 % for that reason. Ituri's swab coverage has since **improved**
   (68.3 → 72.5 % on this run's six-day basis; 67.1 % was last run's four-day EW40 figure) —
   but **North Kivu, the offset it relied on, has itself developed an explicit
   carry-over backlog of 37–51 bodies a day** and now completes only about half its expected
   burials. The offset it counted on is gone; `m_com` lengthens again, slightly.
6. **Its `w_com` raise was correctly timed and is now partly unwound.** It raised `w_com` on
   EW40's 69 % community share; EW41 came in at **63.8 %**, with intra-CTE up 15.3 %. `w_com`
   comes back down to a 0.645 midpoint.
7. **Its `q_cases` hold is now released.** It held `q_cases` because the case lumpiness bound
   had not fallen; this week the bound **collapsed 0.156 → 0.043** and `q_cases` follows it
   down.
8. **Its claim that the data mirror had "caught up entirely" did not survive the week.** The
   mirror was **not downloaded this run**, four October days fell back to INSP scrapes, and two
   cells of the reference series are **blank**. That is why `q_cases` keeps a non-trivial floor
   despite the collapsed lumpiness bound.
9. **Its growth interval was too high, as the previous one was too low.** It set
   `G ∈ [0.88, 1.30]`, central 1.05; the realised EW40 → EW41 completed ratios are **0.878** and
   **0.987**, at or below the bottom of that interval. `G` is re-centred to [0.80, 1.18],
   central 0.95 — deliberately above the one-week ratio, because EW40 was inflated by its report
   gap and the two-week ratios are 1.116 / 1.151.
10. **Its `b_h` upper bound of 72 days was again overtaken** as the harmonisation aged; it is
    now 80 days overdue, and `b_h` follows.
11. **Its two-component death model earns its keep for a fourth week** — and this week the
    *intra-CTE* component is the one that moved, for the first time: community −8.4 % against
    intra-CTE +15.3 %, with the capacity constraint explicit. A single lognormal could not
    represent that.

**Change versus 2026-10-06:**

| | `u0` published basis | `s4` published basis | `u0` old ("true cohort") diagnostic | `s4` old diagnostic |
|---|---|---|---|---|
| cases | 0.805 → **0.795** (−0.010) | 0.113 → **0.101** (−0.012) | 0.855 → **0.846** | 0.335 → **0.317** |
| deaths | 0.875 → **0.880** (+0.005) | 0.179 → **0.180** (+0.001) | 0.903 → **0.908** | 0.358 → **0.372** |

**Completeness improved on cases and worsened slightly on deaths — the two metrics moved in
opposite directions for the first time in this series of runs.** The laboratory that converts
suspects into confirmed cases expanded 9 % while positivity fell, and the alert cascade verified
and investigated essentially everything it received; so cases arrive faster and the case tail
thins. Death ascertainment runs through the other half of the pipeline, and that half is now
capacity-constrained in a way it was not before: beds refused at the epicentre, a record
isolation census, and a body-collection backlog in the province that had been carrying the
country's death ascertainment. The two numbers diverge because the two pipelines diverged.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-10-13** unless noted.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reverse-time-hazard nowcasting on right-truncated triangular matrices; surges handled by
   "replacing the last data point … as the running median of the previous three data points" —
   the rule applied in §3.6.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/> · CRAN package
   `baselinenowcast` 0.2.0 (published 2026-02-03), <https://cloud.r-project.org/web/packages/baselinenowcast/index.html>
   (checked 2026-10-13). Reporting triangle in wide format; reporting delays "create downward
   bias in the latest data"; right truncation means recent events are systematically
   under-represented. The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** "Same-day values covered 50–60 % of the ultimately
   reported hospitalizations"; ~85 % reached after 14 days; upward corrections of more than 3 %
   still occurring after 70 days; "the values of around 40 days as chosen by most teams may have
   been too low" and "most teams truncated delay distributions at a too short maximum delay".
   The empirical shape behind this model's front-loaded case profile, its non-trivial >+4-week
   residual, its wide priors and its drawn rather than fixed `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Re-verified directly this run and load-bearing (§4.3).** Right truncation is "the inability
   to observe intervals … greater than a threshold" and leads to "an overrepresentation of
   shorter intervals when estimating delays"; "during the increasing phase of an epidemic,
   patients with short delays are overrepresented in the recent data"; "when the epidemic is
   decreasing, patients with long delays are overrepresented in the recent data". Preprint:
   <https://arxiv.org/pdf/2405.08841>.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/> ·
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. (Publisher page and
   PubMed record refuse automated fetch; cited from the indexed record as in previous runs.)
   **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD changing 8.5 → 6.0 days; nowcasts
   failed "when the reported incidence abruptly changed over time" — a caution that applies with
   force to a week whose immediate lead-in contains a 102-case report-gap catch-up. **The sole
   external anchor for the level of `m`.**
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks
   (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis
   for a long but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "**The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data
   point**". The excluded point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. ~99 % of cases reported within roughly
   six weeks (D ≈ 42 d) in a strong European surveillance system — the lower reference point for
   the drawn `b_h` range U(52, 80).
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus
    outbreak"** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to
    **6 September 2026**, last updated 9 September 2026; re-fetched 2026-10-13 and **unchanged**).
    Used **only** as an external sanity check on the *level* of the delay components (§4.4):
    onset-to-report and onset-to-admission delays with implied means ≈ 4 days and an
    onset-to-death delay with implied mean ≈ 13 days (two convolved Gamma components), from a
    Bayesian reanalysis of the 2012 Isiro line list. **No current-outbreak count, case, death or
    date is taken from this page**, and its vintage is five weeks behind this run's anchor.
11. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
    (last updated **12 October 2026**, DRC figures to **10 October**; fetched 2026-10-13). Used
    **only** as a public coherence check that the in-repo anchor date matches the public record,
    and for its qualitative statement that DRC's confirmed case and death data are "under
    continuous review and harmonisation" (§2.3, §4.2, §3.7). The forecast's counts come from
    `data/processed/`.

**Safety boundary.** Only population-level surveillance quantities are used anywhere above:
counts, coverage shares, completeness percentages and turnaround proxies. No laboratory,
clinical, sample-handling, treatment or other operational protocol detail from any source —
in-repo or web — is used, reproduced or relied on, and none is present in the model code.

---

## 9. Reproduction and self-check

```
python3 reasoning/code/2026-10-13_nowcast_delay_model.py
```

prints the full derivation (series reconciliation, the three-axis assertions, the recovered
blank cells, the Sunday-share backtest, the laboratory / cascade / death-channel tables, the
running-median bounds, every prior with its basis, the Monte Carlo identities, the sensitivity
grid, the implied counts) and writes the 18-row CSV.

Checks performed by the script and all passing:

* three-axis series reconciliation (case increment = laboratory positives; community + intra-CTE
  = death increment; narrative cumulative = series cumulative) — **YES** on every day;
* every fraction ∈ [0, 1];
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile
  level**, both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path,
  and exactly at the published 3-dp precision for the medians;
* 18 data rows, header identical to the specification;
* file re-read after writing and re-validated.
