# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-06 (Tuesday) · **information cutoff** 2026-10-06 00:00 UTC
**current_week_ending** 2026-10-04 (epi week 40, Mon 28 Sep – Sun 4 Oct 2026)
**anchor_date** 2026-10-02 · **anchor** 8 442 confirmed cases / 4 080 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-10-06_full.csv` (18 rows)
**Model code** `reasoning/code/2026-10-06_nowcast_delay_model.py`
(numpy seed 20261006, 200 000 parameter replicates, delay probabilities evaluated analytically)
**Prior run compared against** `forecasts/future_underreporting/2026-09-29_full.csv` and
`reasoning/2026-09-29_future-underreporting-full.md` (a prior, not copied). No
`prior_forecasts/` mount was provided; the previous run is read from the repository.

This estimates **recoverable reporting delay (backfill)** for epi week 40: of the DRC cases
and deaths of that week **that will eventually be reported as confirmed**, what share was
missing from the report covering that week, and what share arrives as **late reports** in
each of the following four weeks. It is **not** a four-week count forecast, and it
**excludes cases and deaths that are never reported at all** — those belong to the separate
underreporting task in `forecasts/underreporting/`.

> **Denominator.** As from the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones). The script also prints the pre-2026-09-29
> ("true cohort") parameterisation as a reconciliation diagnostic: on that older basis this
> week's figures would be `u0` 0.855 / `s4` 0.335 (cases) and 0.903 / 0.358 (deaths), against
> 0.846 / 0.316 and 0.902 / 0.342 last week.

**The structural news of this run is that the two-week decline stopped and reversed, and the
laboratory signal flipped back.** EW39's report-date flow fell ~20 % on a rising testing
denominator; EW40's rose **+27.3 % (cases)** and **+30.0 % (deaths)** on a *falling* one.
National throughput 417.0 → **391.4 samples/day (−6.1 %)**, pooled positivity 12.28 % →
**16.66 % (+4.38 pp)**, tests per confirmed case **8.14 → 6.00 (−26.3 %)**. At the same time
the **dynamical-bias correction reverses sign with it**: last week the epidemic was declining,
so naive recent-delay reads were biased *long* and fought the evidence; this week it is
rising, so they are biased **short** and **agree** with the evidence. Both now point the same
way — the EW40 cohort is *less* complete than EW39's. Against that, the alert cascade ended
the week at its two best days ever (verification 99.6 % and 99.9 %, investigation 100 %), and
the GitHub mirror caught up completely. `m_cases` is therefore lengthened about **5.6 %** —
a partial step back, not a full reversion to the EW38-era level.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°141 (reporting day 2 Oct) records 66 new confirmed cases and 38 confirmed deaths and "active and sustained community transmission" in Ituri, North Kivu and Haut-Uélé (`context_summary` 118) |
| Uganda, France, Germany | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-10-02** (134 data rows). Last row **8 442 / 4 080**. The anchor is a
  **Friday**, so EW40 is **5 of 7 days observed** (last run it was 6 of 7).
* `data/processed/DRC_numerical_data_daily_metadata.json` —
  **the upstream mirror has caught up.** `insp_gap_fallbacks` now lists **no September or
  October date at all** (its newest entry is 2026-08-29), against the previous run, where
  **eleven of the last sixteen days** came from INSP fallback scrapes. The GitHub mirror
  (`INRB-UMIE/BDBV2026-Data`) carries `latest_date 2026-10-02, latest_value 8442` for cases
  and `4080` for deaths, downloaded this run (`downloaded_this_run: true`), and is the
  `preferred_source` on every day from 2026-09-23 to 2026-10-01 in `github_parser_conflicts`.
  The report behind the anchor week's last day is INSP **N°141**, post
  `https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`.
* `data/spread-summaries/spread_summary.json` `report_history` runs through
  `date_report 2026-10-03`, `file_name 2026-10-01_n141_INSP_report.pdf`. The newest
  *reporting day* covered by the qualitative summaries is **Friday 2 October** (SitRep N°141),
  matching the series. The cutoff is 2026-10-06, so **three reporting days (3, 4, 5 Oct) are
  missing at the cutoff**, against two last run — the series' own lag widened from 3 to 4 days.
* `data/processed/outdated_INSP_reports.csv` — **a new in-place supersession on
  2026-10-05**: `2026-10-01_INSP_report.pdf` (N°140) superseded by
  `2026-10-01_n141_INSP_report.pdf`. That is the **fifth** such event in the series and the
  **second in ten days** (the first was N°131 of 22 Sep, superseded on 26 Sep). The publisher
  revises published reports in place, right at the cohort boundary.

### 2.2 A backfill event directly observed in the reference series

At the 2026-09-29 cutoff the file carried a **blank confirmed-deaths cell for 2026-09-16**,
and that run repaired it **in memory** to 3 605 from INSP SitRep N°125. **The cell is now
present in the file and carries exactly 3 605.** The upstream mirror backfilled it during the
intervening week, at precisely the value inferred a week earlier.

This is the **only directly observed backfill event the reference series can supply**, because
the published series is a report-date cumulative that is never revised backwards (§3.6). It is
a data-pipeline backfill rather than a case-level one, but it validates the premise of this
whole forecast and it validates last week's inference. The script now **asserts** the arrived
value rather than repairing it (`_BACKFILLED` / `BACKFILL_OBSERVED`).

### 2.3 The anchor week reconciles day by day on three independent axes

INSP SitReps N°137–N°141 (`spread_summary.json` entry 0; `npi_summary.json` entry 5;
`context_summary.json` entries 94, 141, 265) against the series:

| date | SitRep | cum. cases | Δcases | cum. deaths | Δdeaths | community + intra-CTE | samples | lab positives |
|---|---|---|---|---|---|---|---|---|
| Sun 27 Sep | N°136 | 8 116 | — | 3 924 | — | 18 + 5 ✓ | 270 | 49 |
| Mon 28 Sep | N°137 | 8 171 | 55 | 3 954 | 30 | 17 + 13 ✓ | 380 | **55 ✓** |
| Tue 29 Sep | N°138 | 8 224 | 53 | 3 982 | 28 | 22 + 6 ✓ | 328 | **53 ✓** |
| Wed 30 Sep | N°139 | 8 300 | 76 | 4 018 | 36 | 28 + 8 ✓ | 474 | **76 ✓** |
| Thu 1 Oct | N°140 | 8 376 | 76 | 4 042 | 24 | 19 + 5 ✓ | 452 | **76 ✓** |
| Fri 2 Oct | N°141 | 8 442 | 66 | 4 080 | 38 | 22 + 16 ✓ | 323 | **66 ✓** |
| **Mon–Fri** | | | **326** | | **156** | **108 + 48** | **1 957** | **326** |

The script asserts all three axes (`selfcheck_series`, all **YES**): every day's case increment
equals that day's national laboratory positive count on all ten transcribed EW39+EW40 days;
the transcribed province sample rows reproduce INSP's published national sample total on every
day; and the community/intra-CTE splits reproduce the series' daily death increments exactly.
(On 1 Oct, 18 further Bas-Uélé samples were *sent* to the Isiro laboratory with results still
awaited, `context_summary` 161, so they are correctly outside that day's analysed total.)

**External coherence (not a data source).** ECDC's outbreak page, last updated 5 October 2026
with figures "up until 2 October", publishes **8 442 confirmed cases and 4 080 deaths** and
**73.1 % of identified case contacts under follow-up** — matching the in-repo series and the
in-repo 2 October contact-follow-up figure exactly. It adds, in its own words, that *"Data
reported by DRC on confirmed cases and deaths are under continuous review and harmonisation"*
(<https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>, fetched
2026-10-06). **No current-outbreak figure is taken from it.** There is **no new WHO external
situation report** in the repository — the newest is still ESR 19, data as of 20 September —
so there is no fresh WHO weekly cross-check this run.

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°141
(reporting day 2026-10-02). Entries relied on: `npi_summary` 5 (daily samples analysed and
positives by province), 24 (Ituri community alerts); `context_summary` 7, 30, 63, 74, 237
(Ituri infection-prevention, burial, swabs, strike, transport), 17 (surveillance data quality,
unallocated deaths), 18 and 242 (contact follow-up), 70 (national safe-burial performance),
85, 126 (security/access), 89, 134 (North Kivu), 94, 141 (community vs facility deaths), 101,
172, 194 (pillar reporting completeness), 150 (Haut-Uélé), 157 (care outside standards-
compliant structures), 161, 186, 195, 196 (Bas-Uélé), 209 (national alert cascade), 215
(investigation-to-referral gap), 225 (Sud Ubangi), 265 (daily positivity); `spread_summary` 0
and 1 (daily national and Ituri SitRep narrative); `pharma_summary` 3 (bed occupancy).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The anchor is a Friday: EW40 is 5 of 7 days observed

Last run the anchor was a Saturday and the week was completed with the mean **Sunday** share;
this run needs the mean **Saturday + Sunday** share, computed in the script over the nine
completed post-dump weeks EW31–EW39 (not typed in):

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | EW37 | EW38 | EW39 | **mean** |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | 0.237 | 0.297 | 0.278 | 0.224 | 0.300 | 0.280 | 0.253 | 0.251 | **0.332** | **0.2724** |
| deaths | 0.319 | 0.312 | 0.289 | 0.245 | 0.326 | 0.333 | 0.257 | 0.252 | **0.375** | **0.3009** |

EW40 completed: cases 326 / (1 − 0.2724) = **448.1**, deaths 156 / (1 − 0.3009) = **223.2**.

**This rule is weaker than last week's**, because two days must be imputed rather than one.
Leave-one-out backtest (script §1): case errors −1.5 %, +6.4 %, −5.6 %, −1.7 %, +2.2 %,
+2.3 %, **−9.1 %**; death errors +3.9 %, +8.9 %, −4.9 %, −5.0 %, +6.8 %, +6.4 %, **−11.8 %**.
Mean absolute error ≈ 4.1 % (cases) and 6.8 % (deaths), and the worst miss is the most recent
week — because **EW39's weekend share (0.332 / 0.375) was the highest of the nine weeks**, the
26 September Mandima consolidation falling on a Saturday. **The completion feeds the
implied-count arithmetic only (§6); the published fractions do not depend on it**, because
horizon 0 is defined as the report covering through Sunday 4 October either way.

*Last run's convention, scored:* it predicted **380.5** cases and **199.5** deaths for EW39;
realised **383 / 192** — errors **−0.7 %** and **+3.9 %**.

### 3.2 Report-date weekly increments: the decline stopped

| week | days | Δcases | Δdeaths |
|---|---|---|---|
| EW36 | 7 | 586 | 276 |
| EW37 | 7 | 572 | 284 |
| EW38 | 7 | 475 | 222 |
| EW39 | 7 | **383** | **192** |
| **EW40** | **5 (Mon–Fri)** | **326** | **156** |

Like-for-like **Mon–Fri**: cases **256 → 326 (+27.3 %)** against EW39 but **356 → 326
(−8.4 %)** against EW38; deaths **120 → 156 (+30.0 %)** against EW39 but **166 → 156
(−6.0 %)** against EW38. Completed-week ratios: EW39 → EW40 **1.170** (cases) and **1.162**
(deaths); EW38 → EW40 over two weeks **0.943** and **1.005**.

**Read carefully, this is a trough unwinding, not a resurgence.** EW39's Mon–Fri was depressed
*and* its weekend share was the series' highest — i.e. EW39 redistributed within itself. Over
two weeks the level is roughly flat. That matters for the delay in two opposite ways, and both
are used below: a week-to-week *redistribution* argues for a wider σ (§4.2), while a *rising*
occurrence trajectory argues for a longer m through dynamical bias (§4.3).

### 3.3 The laboratory signal flipped back — the decisive evidence, reversed again

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), five days each,
like-for-like Mon–Fri:

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW39 (21–25 Sep) | 2 085 | 417.0 | 256 | 12.28 % | **8.14** |
| **EW40 (28 Sep – 2 Oct)** | **1 957** | **391.4 (−6.1 %)** | 326 | **16.66 % (+4.38 pp)** | **6.00 (−26.3 %)** |

Province-stratified:

| | EW39 samples/day | EW39 positivity | EW40 samples/day | EW40 positivity | move |
|---|---|---|---|---|---|
| **Ituri** | 227.2 | 13.29 % | **209.2** | **17.97 %** | −7.9 % throughput, **+4.68 pp** |
| **North Kivu** | 165.0 | 9.82 % | **150.4** | **15.43 %** | −8.8 % throughput, **+5.61 pp** |
| **Haut-Uélé** | 15.4 | 22.08 % | **17.4** | **19.54 %** | +13.0 % throughput, −2.54 pp |

A **falling testing denominator at rising positivity** is the mirror image of EW39's evidence
and the same signature on which the 2026-09-22 run lengthened `m`. **But it is confounded, and
the confounder is now disclosed in the opposite direction to last week.** Last week's file
stated: "with fewer true infections, constant testing effort yields more tests per confirmed
case, so part of the 5.43 → 7.51 improvement is the decline itself". Symmetrically, with *more*
confirmations now, constant effort yields *fewer* tests per case, so part of the 8.14 → 6.00
fall is the rise itself. **The fall is therefore read as evidence, not as measurement**, and is
one of several inputs to a ~5.6 % lengthening rather than a large one.

Capacity remains far from binding: WHO (data of 20 Sep) records 26 active laboratories with a
combined capacity of more than 4 700 samples per day, so utilisation is 391.4 / 4 700 ≈ **8.3 %**.
The constraint is flow and result return, which is what `m` represents.

### 3.4 The alert cascade: one catastrophic day, then the two best days of the series

INSP national daily figures (`context_summary.json` entry 209). EW39 publishes no national
alert line on 23 Sep and no verification/investigation/referral line on 21 and 24 Sep; EW40
publishes the national line only for 30 Sep, 1 and 2 Oct.

| | alerts/day | verification | validated/day | investigation of validated | referral of validated |
|---|---|---|---|---|---|
| EW39 (published days) | 2 169 | **94.2 %** | 357 | 96.0 % | 47.7 % |
| **EW40 (published days)** | **2 528 (+16.5 %)** | **84.9 %** | **448 (+25.5 %)** | **98.7 %** | **50.2 %** |

The weekly verification average hides the shape, and the shape is the point:

* **30 Sep — 2 688 alerts, only 1 556 verified (57.9 %), the lowest verification share of the
  series**: more than a thousand alerts raised that day were left unverified.
* **1 Oct — 2 402 alerts, 2 393 verified (99.6 %)**, **514 validated** (the highest in weeks),
  **all 514 investigated (100 %)**, 255 transferred.
* **2 Oct — 2 493 alerts, 2 492 verified (99.9 %)**, 405 validated, **all investigated (100 %)**.

So a one-day backlog was created and **cleared within a single day**, with validated suspects
jumping 425 → 514 as it cleared. That is a *short-lag* pipeline recovering, and it is the main
reason `m` is not lengthened to the EW38-era level. Validated suspects rose **+25.5 %**, in
step with confirmations (+27.3 %) — what a genuine incidence rise looks like when detection
effort holds, not what a slowing pipeline looks like.

**Against that**, five things did not improve:

* **Contact follow-up is flat and ended badly**: 82.0, 78.7, 80.6, 81.3, **73.1 %** (28 Sep –
  2 Oct), mean **79.1 %** against EW39's 79.65 %, with **North Kivu at 60.2 %** on 2 Oct —
  almost two in five contacts unseen in the province with the highest case fatality
  (`context_summary` 18).
* **Ituri's operations degraded**: ring opening 42.4 %, 55.9 %, 56.1 %, 62.1 %, **53.8 %**
  across the week, the last attributed to want of teams at Komanda, Mangala and Mandima **and
  to a strike of the teams at Bunia**; the burial and infection-prevention teams of Kilo,
  Nia-Nia, Mandima, Damas and Fataki are short of transport (`context_summary` 74, 30, 237).
* **Haut-Uélé's entire provincial alert table was zero on 29 September** — alerts received,
  verified, validated, invalidated, investigated and transferred all nil — although the
  province reported four new confirmed cases the same day (`context_summary` 150).
* **Bas-Uélé's results were in flight**: 18 samples sent to the Isiro laboratory on 1 October
  with results still awaited (`context_summary` 161); the province referred **not one** of its
  18, 32 and 20 validated suspects on 30 Sep, 1 and 2 Oct (`context_summary` 186).
* **Reconciliation failures continued**: the contact-follow-up comparators fail to match the
  surveillance section on 27, 28, 29 September and again on 2 October; the 1 October report's
  surveillance section gives 2 402 alerts while its own provincial table totals 2 441; the
  safeguarding share is published as 57.1 % where two of seven is 28.6 %; and the security
  pillar's section on 2 October carries its heading with no activity at all
  (`context_summary` 242, 172, 194).

Point-of-entry reporting completeness did improve: 84.8, 97.0, 97.0, 98.0, 93.9 % over
28 Sep – 2 Oct, mean **94.1 %** against EW39's 91.8 % (`context_summary` 194, 19).

### 3.5 Deaths: a 52 % jump in the community channel against a *shrinking* front end

`spread_summary` entry 0 and `context_summary` 94/141, day by day (community post-mortem swab,
intra-treatment-centre):

| | community | intra-CTE | community share |
|---|---|---|---|
| EW36 | 171 | 54 | 76.0 % |
| EW37 | 170 | 79 | 68.3 % |
| EW38 | 114 | 75 | 60.3 % |
| EW39 (Mon–Sat) | 105 | 64 | 62.1 % |
| **EW39 Mon–Fri** | **71** | **49** | **59.2 %** |
| **EW40 Mon–Fri** | **108 (+52.1 %)** | **48 (−2.0 %)** | **69.2 %** |

The two channels moved in opposite directions for the third week running, and the community
share is back to its EW37 level. **The front end did not rise with it**: Ituri's safe-burial
alert denominator ran at 82, 82, 76, 92, 69 = 80.2/day over EW40 against 90.25/day over EW39's
four published days — **down 11 %**. And Ituri's **swab coverage of that denominator fell**:

* EW39 (21–24 Sep): 68/94, 71/104, 66/91, 52/72 = **257/361 = 71.2 %**
* EW40 (28, 30 Sep, 1, 2 Oct): 58/82, 55/76, 63/92, 38/69 = **214/319 = 67.1 % (−4.1 pp)**
  (29 Sep publishes the burials acted on and the 15 bodies *not* swabbed but no swab count, so
  it is excluded from the ratio.)

The last day is the worst: **2 October, 38 of 69 alerts swabbed (55.1 %)**, and the day's
**69 alerts include eight carried over from previous days** — the first explicit carry-over
recorded in this series (`context_summary` 63). Unswabbed bodies ran at 19 (28 Sep), 15
(29 Sep), 27 (1 Oct) and 10 (2 Oct), attributed to want of inputs and of teams at Mandima or to
refusals by the families (`context_summary` 7, 63, 237).

**The epicentre is no longer the whole story, and that cuts the other way.** On 2 October
**North Kivu recorded 33 of the day's 66 confirmations against Ituri's 28** — the first day
North Kivu exceeded Ituri — and North Kivu's death ascertainment is far stronger: **43 of 45
burial alerts swabbed (95.6 %) on 30 September and 51 of 51 (100 %) on 2 October**, with its
community-alert notification jumping to **71.7 % of expectation** on 2 October after 39–43 % on
the preceding days (`context_summary` 70, 89, 134). Haut-Uélé acted on 83.3–85.7 % of its
burial alerts. So the compositional shift towards North Kivu partly offsets Ituri's
deterioration — which is why `m_com` is lengthened only ~2.4 % and the main death-side change
is the **weight** `w_com`, not the channel speed.

The intra-CTE return path did **not** improve: North Kivu still held **28.9 %, 29.2 % and
28.3 %** of its inpatients outside standards-compliant structures (EW39: 18.9–32.2 %); no
capacity actually opened in EW40 (the Mabalako centre at Mangina was only *validated* for
construction on 2 October); the national isolation census **rose again** — 759, 851, 842, 869,
846 — against EW39's 773–893; and Bas-Uélé still has neither a standards-compliant treatment
centre nor an ambulance, holding 16 suspects across four non-compliant transit centres, while
Pawa and Wamba (Haut-Uélé) still have none (`context_summary` 157, 6, 196).

Failures that belong to the **permanent undercount** rather than to the delay — and so to the
`p_perm` diagnostic, not to `m`: Ituri's 19/15/27/10 unswabbed bodies; **Bas-Uélé carrying out
no safe and dignified burial at all on 30 September or 1 October** despite five and then three
bodies swabbed, and a burial failure in the Triangle health area of Buta on 2 October; hardened
resistance to the swab at Bomea (Buta); and persisting resistances at Bambu, Rwampara, Mangala,
Fataki and Nizi (`context_summary` 195, 70, 63).

### 3.6 The batch channel: dry for an eleventh week, but the attribution backlog grew and was republished

No entry anywhere in `context_summary.json`, `spread_summary.json`, `npi_summary.json` or
`pharma_summary.json` dated 27 September – 6 October 2026 mentions a retrospective case, a
retrospective death, a provincial database harmonisation, a reclassification or a backlog
(searched for `retrospectiv|harmonis|harmoniz|reclassif|backlog|arriér|rattrapage|catch-up`
co-occurring with a 20 Sep – 6 Oct date: the only hits are Ituri's **vaccination** figures
"after harmonisation of the data of 26 September", which are not case or death counts). The
last documented count-level batch events remain **19 Aug** and **22 Aug**; the last **full
provincial harmonisation was 22 July**, now **72 days** before the anchor against an observed
cadence of 17–19 days.

**But three things reopened the channel this week:**

1. **The Ituri "to be allocated" treatment-centre death block was republished** in SitRep
   N°141 (reporting day 2 Oct) at **493 deaths** — the first publication since **408 on
   8 September**, i.e. **+85 (+20.8 %) over 24 days of silence** (`spread_summary` 1,
   `context_summary` 17). The attribution backlog is live and *larger*, not resolved.
2. **INSP superseded its 1 October report in place on 5 October**
   (`data/processed/outdated_INSP_reports.csv`) — the second in-place supersession in ten days.
3. **ECDC states publicly** that DRC's confirmed case and death data are "under continuous
   review and harmonisation" (§2.3).

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content) — computed by the script, with 25–27 Sep as lead-in:

| | daily excesses (Mon…Fri) | bound |
|---|---|---|
| cases EW39 (6 d) | 0, 0, 23, 9, 0, 22 | 54 / 334 = **0.162** |
| **cases EW40 (5 d)** | **6, 0, 23, 21, 0** | **50 / 326 = 0.153** |
| deaths EW39 (6 d) | 0, 0, 0, 14, 0, 29 | 43 / 169 = **0.254** |
| **deaths EW40 (5 d)** | **7, 0, 8, 0, 10** | **25 / 156 = 0.160** |

The case bound is essentially flat; the death bound **fell by more than a third** — the
26 September Mandima consolidation that drove last week's `q_deaths` raise was not repeated.
And the two EW40 case excesses sit on the week's two **highest testing days** (30 Sep, 474
samples; 1 Oct, 452 samples), so they are throughput-explained rather than obviously
retrospective. `q_cases` is therefore essentially held and `q_deaths` lowered — but `q_deaths`
stays well above `q_cases` because of the 493-deep unallocated block.

**Why the dry weeks do not mean "no backfill".** The published series is a **report-date
cumulative** that is never revised backwards: a late report for an EW40 occurrence appears
inside the *report-date increment of a later week*, never as a visible revision to EW40. `q`
captures only the *additional*, lumpy harmonisation route. The routine delay — which carries
~90 % of the mass — is invisible in this series by construction, which is why the delay
distribution must be specified from pipeline evidence and external benchmarks rather than read
off a reporting triangle.

### 3.7 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public
  onset-by-delay matrix for this outbreak and no published onset-date curve. The delay PMF is
  *specified*, not *estimated*. This is the dominant uncertainty.
* **No turnaround-time series**, so the single most direct measurement of `m` is absent.
* **No onset-to-report gap.** Neither INSP nor WHO publishes the interval between symptom onset
  and confirmation, so §3.3's testing-intensity ratio is a *proxy* for the delay, not a
  measurement of it.
* **Two of the cohort's seven days are unobserved.** The anchor is a Friday, so Saturday
  3 and Sunday 4 October are not in the series at all, and the completion rule that fills them
  carries ±4–7 % backtest error (§3.1). This affects §6 only.
* **The national alert line is published on only three of the five EW40 days** (28 and
  29 September are absent nationally), so the cascade is scored on three days against EW39's
  five, and the weekly verification mean is dominated by a single catastrophic day.
* **Ituri publishes no swab count for 29 September**, so the epicentre's swab coverage is
  scored on four of five days.
* **No new WHO external situation report** at this cutoff, so there is no independent weekly
  reconciliation of the series this run (last run there was).
* **Security and access** are described qualitatively — infection-prevention and burial
  activities suspended at Nizi for insecurity on 28 September, escorted burials and a forced
  attempt to recover a body from the Beni morgue on 1 October, the Bunia team strike — but
  never quantified, so their contribution to the delay tail cannot be separated out.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset) week and columns by reporting delay; the delay distribution is applied to the
right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date cumulative counts
and **no public reporting triangle**, so the delay distribution is specified *parametrically*
from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and nowcasting
benchmarks (§8), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 28 Sep … 6 = Sun 4 Oct,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW40's own report iff `j + D <= 6` (the report covering through Sun 4 Oct); present
by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: 200 000 replicates, seed 20261006.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median
and `u0 − Σ l`, which makes the identities exact **at published 3-dp precision** while
preserving the Monte Carlo interval widths. The shifts this run (printed by the script) are
**cases +0.0018, +0.0071, +0.0073, +0.0074** and **deaths +0.0010, +0.0012, +0.0023, +0.0027**
for k = 1…4. The raw Monte Carlo medians of `still_unreported_+4` are therefore **0.106**
(cases) and **0.176** (deaths) against the published **0.113** and **0.179**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | (diagnostic p_perm) |
|---|---|---|---|---|---|
| **DRC cases** | U(4.9, 8.2) | U(0.76, 1.20) | U(0.045, 0.160) | U(48, 72) | U(0.14, 0.37) |
| **DRC deaths — community** | U(8.1, 12.7) | U(0.94, 1.32) | U(0.065, 0.200) | U(48, 72) | U(0.12, 0.32) |
| **DRC deaths — intra-CTE** | U(6.2, 8.8) | U(0.56, 0.90) | (same) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.60, 0.76) | | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-09-29 | **2026-10-06** | basis |
|---|---|---|---|
| cases `m` | U(4.6, 7.8) | **U(4.9, 8.2)** (midpoint 6.20 → **6.55 d**, +5.6 %) | The EW39 laboratory expansion that justified last week's shortening **reversed**: throughput −6.1 % national, −7.9 % Ituri, −8.8 % North Kivu; positivity +4.38 pp national, +4.68 pp Ituri, +5.61 pp North Kivu; tests per confirmed case 8.14 → 6.00. Alert verification collapsed to **57.9 % on 30 Sep**, the lowest of the series. Ituri ran at 42–62 % ring opening with a **team strike at Bunia** and transport shortfalls in five health zones; Haut-Uélé's whole alert table was zero on 29 Sep; 18 Bas-Uélé samples were still awaiting results on 1 Oct; the series' lag to the cutoff widened 3 → 4 days. **Decisively, the dynamical-bias correction now points the same way** (§4.3). Lengthened only partially — not back to the EW38-era 6.80 d — because verification reached **99.6 % and 99.9 %** on 1–2 Oct with **100 % investigation**, referral of validated rose 47.7 → 50.2 %, validated suspects rose +25.5 % in step with confirmations, and **the GitHub mirror caught up entirely** (zero September fallbacks against eleven of the last sixteen days last run) |
| cases `s` | U(0.72→0.74, 1.14→1.16) | **U(0.76, 1.20)** | Within-week lumpiness flat (bound 0.162 → 0.153), but **between-week sloshing is now visible**: EW39's weekend share was the highest of nine weeks and EW40 Mon–Fri rebounded +27.3 % while sitting 8.4 % *below* EW38 Mon–Fri. The 30 Sep verification collapse and its one-day clearance add a short lumpy tail; provinces diverged again (North Kivu overtook Ituri on 2 Oct; Haut-Uélé went dark on 29 Sep) |
| cases `q` | U(0.040, 0.165) | **U(0.045, 0.160)** (held) | Bound eased 0.162 → 0.153 and its two excess days (30 Sep +23, 1 Oct +21) sit on the week's two **highest** testing days, so they are throughput-explained — upper end trimmed. Lower end raised: **INSP superseded its 1 October report in place on 5 October**, the second in-place supersession in ten days, and ECDC states the counts are "under continuous review and harmonisation" |
| deaths `m_com` | U(7.9, 12.4) | **U(8.1, 12.7)** (+2.4 %) | Ituri swab coverage of its burial-alert denominator **71.2 % → 67.1 %**, collapsing to **55.1 % on 2 Oct**, when the day's 69 alerts **included eight carried over** — the first explicit carry-over in this series; 19/15/27/10 unswabbed bodies; Mandima short of inputs and teams; Bunia teams on strike. Lengthened only slightly because **North Kivu swabbed 95.6 % and 100 %** and is where the weight is moving (33 of 66 confirmations on 2 Oct) |
| deaths `m_cte` | U(6.0, 8.6) | **U(6.2, 8.8)** (+2.7 %) | **No capacity actually opened** in EW40 (Mabalako only *validated* for construction, 2 Oct); North Kivu held 28.9/29.2/28.3 % of inpatients outside standards-compliant structures, no better than EW39; the isolation census **rose** (759 → 869); Bas-Uélé still has no compliant centre and no ambulance, 16 suspects in four non-compliant transit centres; Pawa and Wamba still have none |
| deaths `w_com` | U(0.56, 0.72) | **U(0.60, 0.76)** | Observed community share 0.760 → 0.683 → 0.603 → 0.621 → **0.692**; like-for-like Mon–Fri **0.592 → 0.692**, community deaths **+52.1 %** against intra-CTE **−2.0 %**. **This compositional shift to the slower channel is the largest single death-side change of the week** |
| deaths `q` | U(0.075, 0.225) | **U(0.065, 0.200)** | Running-median bound **0.254 → 0.160**: the 26 September Mandima consolidation that drove last week's raise was not repeated. Stays well above `q_cases` because the Ituri "to be allocated" death block was **republished at 493 after 24 days of silence, up from 408 (+20.8 %)**, and because the one observed full harmonisation (22 Jul) moved deaths +22.8 % against cases +14.5 % |
| `b_h` | U(46, 66) | **U(48, 72)** | Upper end = the elapsed interval since the last full provincial harmonisation (22 Jul → 2 Oct = **72 days**) against an observed 17–19-day cadence; lower end stays above van de Kassteele et al.'s D ≈ 42 d (~99 % complete in six weeks in a **strong** European system). Under the eventually-reported denominator the >+4-week residual is driven entirely by this tail, so `b_h` is drawn rather than fixed |
| `p_perm` (diagnostic only) | cases U(0.13,0.36), deaths U(0.11,0.31) | **cases U(0.14, 0.37), deaths U(0.12, 0.32)** | cases: rising positivity, falling tests per case, North Kivu community-alert notification at 39–43 % of expectation on three of five days. deaths: Ituri's unswabbed bodies, **Bas-Uélé carrying out no safe burial at all on 30 Sep or 1 Oct**, hardened swab resistance at Bomea; offset by North Kivu's 95.6–100 % and Haut-Uélé's 83–86 % |

### 4.3 The dynamical-bias correction reverses sign, and now agrees with the evidence

Charniga et al. 2024 (§8 ref 4, re-verified directly this run): "during the increasing phase of
an epidemic, patients with short delays are overrepresented … leading to underestimation of
delay intervals", while "when the epidemic is decreasing, patients with long delays are
overrepresented in the recent data, leading to the overestimation of delay intervals". The same
paper adds that "not accounting for right truncation can lead to underestimating the mean
delay", and that Park and colleagues showed "ignoring right truncation for a fast-growing
epidemic with relatively long delays could result in underestimation of the mean delay
distribution by up to 50 %".

Last week the report-date flow was *falling*, so this argument said the naive read was biased
**long** and it **fought** the laboratory evidence, damping the shortening. **This week the flow
is rising, so the argument says the naive read is biased short, and it agrees with the
laboratory evidence** — the first time in three runs that the two point the same way. That is
why `m` is lengthened at all.

**It is deliberately not used to lengthen further**, for two reasons, both disclosed:
(i) the growth here is modest and partly artificial — the two-week EW38 → EW40 ratio is 0.943,
so this is a trough unwinding rather than the "fast-growing epidemic" to which Park's up-to-50 %
applies; and (ii) the tests-per-case fall is itself mechanically inflated by the very rise that
triggers the correction (§3.3), so counting both at full weight would double-count one
phenomenon.

### 4.4 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-09-29 run |
|---|---|---|---|
| DRC cases | **10.75 d** | **13.04 d** | 9.87 / 12.04 |
| DRC deaths | **16.73 d** | **18.88 d** | 15.60 / 17.91 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). This run's **routine** case mean of
10.75 d sits *below* that CI; the **mixture** mean of 13.04 d sits ~9.6 % above its upper bound.
That excess is deliberate and disclosed: it is entirely the lumpy channel, whose length is
pinned to a harmonisation now **72 days overdue** and to a 493-deep unallocated death block, in
an outbreak more than twice the size of the 2018–19 one. The DRC-death mixture mean of 18.88 d
sits well above it, as it should: death ascertainment runs through swab → burial team →
laboratory → consolidation, and the community channel now carries ~69 % of the weight.

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
fetched 2026-10-06) uses an **onset-to-report delay with implied mean ≈ 4 days**, an
**onset-to-admission delay with implied mean ≈ 4 days** and an **onset-to-death delay with
implied mean ≈ 13 days**, all from a Bayesian reanalysis of the 2012 Isiro line list. Report-as-
confirmed sits downstream of admission (testing, result return, consolidation), so a routine
case mean of 10.8 d and a death mean of 16.7 d are consistent with those anchors.
**No current-outbreak count is taken from that page.**

### 4.5 Sensitivity (median `u0` / `s4`, one block at a time, paired random stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.805** | **0.105** |
| cases `m` held at 2026-09-29's U(4.6, 7.8) | **0.793 (−0.012)** | 0.100 (−0.005) |
| cases `m` at the EW38-era U(5.0, 8.6) | 0.813 (+0.008) | 0.109 (+0.004) |
| cases `s` held at U(0.74, 1.16) | 0.809 (+0.004) | 0.101 (−0.005) |
| cases `q` held at U(0.040, 0.165) | 0.805 (−0.000) | 0.106 (+0.000) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.805 (0.000) | **0.085 (−0.020)** |
| `b_h` held at U(46, 66) | 0.805 (0.000) | 0.102 (−0.004) |
| **baseline (DRC deaths)** | **0.875** | **0.176** |
| deaths `m_com` held at U(7.9, 12.4) | 0.873 (−0.002) | 0.173 (−0.003) |
| deaths `m_cte` held at U(6.0, 8.6) | 0.873 (−0.002) | 0.176 (−0.001) |
| deaths `w_com` held at U(0.56, 0.72) | 0.875 (−0.000) | 0.171 (−0.005) |
| deaths `q` held at U(0.075, 0.225) | 0.878 (+0.003) | **0.183 (+0.007)** |
| deaths `b_h` held at U(46, 66) | 0.875 (0.000) | 0.171 (−0.005) |

(Sensitivity baselines are recomputed on a 60 000-draw paired stream and so differ from the
published medians by ≤ 0.008 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is the `m` judgement and nothing else** — reverting `m_cases` alone
to last week's range moves `u0` by −0.012, slightly more than the whole week-on-week change of
+0.009. **The death headline is robust to everything** (max ±0.003), which is the honest
statement that this week's death-side changes are *compositional* (`w_com`) and *tail-side*
(`q`, `b_h`), not changes in how fast the pipeline runs: they move `s4` by up to ±0.007 while
leaving `u0` unmoved. The four-week residual `s4` is driven by the **tail** parameters `b_h`
and `q`, which is the expected ordering once never-reported cases are excluded.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.805** (0.742 – 0.861) | 0.400 | 0.166 | 0.080 | 0.046 | **0.113** (0.066 – 0.166) |
| **deaths** | **0.875** (0.842 – 0.905) | 0.345 | 0.189 | 0.099 | 0.063 | **0.179** (0.131 – 0.227) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **49.7 %** | 70.3 % | **86.0 %** | 0.113 |
| deaths | **39.5 %** | 61.0 % | **79.5 %** | 0.179 |

**Reading the numbers.** About **81 % of epi week 40's eventually-reported cases** and **88 %
of its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6.5 days against occurrence days spread across the
week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **half the gap closes within one week** and **86 % within four**,
leaving just over a tenth of the cohort arriving later than four weeks. Deaths start slower
(39.5 % in +1) and stay slower throughout (79.5 % within +4, residual 0.179), because death
ascertainment runs through the post-mortem swab → burial team → laboratory → consolidation
chain, and that chain now carries ~69 % of the weight.

The case profile is **steeply front-loaded** (0.400, 0.166, 0.080, 0.046) — a fast 1–2-week
laboratory catch-up, marginally flatter than last week's because `m` lengthened. The death
profile is **flatter and longer-tailed** (0.345, 0.189, 0.099, 0.063 with a 0.179 residual),
which is the two-component model doing its job: the intra-CTE share (now ~31 % of deaths)
reports fast from inside the system, while the community share drags.

Empirically this shape is conservative in the right direction: Wolffram et al. (§8 ref 3,
re-verified directly this run) found that in **Germany** same-day values covered only 50–60 %
of ultimately reported hospitalizations, "around 85 % were reached after 14 days", and "even
after 70 days, there were upward corrections of more than 3 %", with teams' chosen maximum
delays of ~40 days judged "too low". A ~11 % (cases) / ~18 % (deaths) residual beyond four
weeks in DRC is modest against that benchmark.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`, with `R_W` the Sat+Sun-completed EW40
report-date total (**448.1 cases, 223.2 deaths**, §3.1).

`G` is re-centred **[0.88, 1.30], central 1.05** (last run: [0.72, 0.98], central 0.84). Upper
reference: the realised EW39 → EW40 completed ratios of 1.170 and 1.162, which however unwind
the EW39 trough rather than measuring occurrence growth. Lower reference: the two-week
EW38 → EW40 ratio of 0.943 and 1.005. WHO ESR 19 decomposes the national trajectory into a
declining epicentre (Ituri **−25.8 %**) and an expanding second focus (North Kivu **+72.7 %**)
over consecutive 21-day periods.

| | G = 0.88 | **G = 1.05** | G = 1.30 |
|---|---|---|---|
| cases: eventually-reported EW40 cohort | 348 | **487** | 659 |
| — in EW40's own report | 68 | **95** | 129 |
| — arriving late, +1…+4 | 241 | **337** | 456 |
| — arriving later than +4 | 39 | **55** | 74 |
| deaths: eventually-reported EW40 cohort | 163 | **248** | 365 |
| — in EW40's own report | 20 | **31** | 46 |
| — arriving late, +1…+4 | 113 | **173** | 254 |
| — arriving later than +4 | 29 | **44** | 65 |
| **implied cohort CFR** | 46.7 % | **51.0 %** | 55.4 % |

The series' crude cumulative CFR at the anchor is **48.3 %** (4 080 / 8 442). The implied EW40
cohort CFR of **51.0 %** at the central `G` sits 2.7 pp above it — and **this is the expected
direction this week, not a warning sign**: North Kivu, whose cumulative confirmed-case fatality
is **59.1 %** against Ituri's 46.0 %, supplied 33 of the 66 confirmations on 2 October, so the
EW40 cohort is drawn from a higher-fatality mix than the outbreak to date. The check
nonetheless mildly favours the lower half of the `G` interval, consistent with the "trough
unwinding" reading of §3.2.

---

## 7. Comparison with the 2026-09-29 forecast, and what changed

What can be checked against what has since been observed:

1. **A backfill event was directly observed, and last week's inference was vindicated.** The
   2026-09-16 confirmed-deaths cell, blank at last week's cutoff and repaired in memory to
   3 605 from SitRep N°125, **has arrived in the file at exactly 3 605** (§2.2). The upstream
   mirror also backfilled all eleven September days that last week required INSP fallback
   scrapes, so `insp_gap_fallbacks` now carries **no September date at all**. The data pipeline
   demonstrably backfills, and it did so within one week.
2. **Its Sunday-completion convention worked again**: 380.5 predicted against **383** realised
   on cases (−0.7 %) and 199.5 against **192** on deaths (+3.9 %). Over seven uses the case
   errors are −2.8 %, 0.0 %, +0.4 %, −2.0 %, +2.6 %, −0.8 %, −0.7 % — essentially unbiased.
   **The rule is weaker this week** because the Friday anchor forces two days to be imputed;
   its backtest error is ±4–7 % (§3.1), and that is disclosed as a limit on §6 only.
3. **Its central case judgement — that the delay had shortened — is now partly reversed by the
   data it rested on.** It shortened `m_cases` on EW39's rising throughput at falling
   positivity. One week later throughput fell 6.1 % and positivity rose 4.38 pp, and tests per
   confirmed case went 8.14 → 6.00. The laboratory signal has now flipped in each of the last
   three weeks, which is itself the finding: **it is a noisy, confounded indicator, and this run
   therefore moves `m` by half of what that indicator alone would imply.**
4. **Its death-side diagnosis was right and has been overtaken.** It read EW39 as a draining
   swab-result queue surfacing in a single Saturday consolidation at Mandima. EW40 shows the
   consolidation was not repeated (death lumpiness bound 0.254 → 0.160) but that the community
   channel has since risen **+52.1 %** against a *shrinking* Ituri front end — so what it called
   a queue has now largely arrived, and a **new** one is forming behind a falling Ituri swab
   coverage and eight explicitly carried-over burial alerts.
5. **Its `q_deaths` raise was correctly timed and is now unwound.** It raised `q_deaths` on the
   26 September spike; the spike did not recur, and `q_deaths` comes back down. Conversely its
   `q_cases` raise is held, because the case lumpiness bound did not fall.
6. **Its growth interval was too low.** It set `G ∈ [0.72, 0.98]`, central 0.84. The realised
   EW39 → EW40 completed ratios are **1.170** and **1.162**, above the whole interval. `G` is
   re-centred to [0.88, 1.30], central 1.05 — but deliberately below the realised ratio,
   because the two-week ratio is 0.943 and the implied-cohort-CFR check favours the lower half.
7. **Its `b_h` upper bound of 66 days was already being overtaken** as the harmonisation aged;
   it is now 72 days overdue, and `b_h` follows.
8. **Its two-component death model earns its keep for a third week**: community +52.1 % against
   intra-CTE −2.0 %, which a single lognormal could not represent.

**Change versus 2026-09-29:**

| | `u0` published basis | `s4` published basis | `u0` old ("true cohort") diagnostic | `s4` old diagnostic |
|---|---|---|---|---|
| cases | 0.796 → **0.805** (+0.009) | 0.098 → **0.113** (+0.015) | 0.846 → **0.855** | 0.316 → **0.335** |
| deaths | 0.875 → **0.875** (0.000) | 0.170 → **0.179** (+0.009) | 0.902 → **0.903** | 0.342 → **0.358** |

**Completeness worsened slightly on cases, was flat on deaths, and the tail lengthened on
both.** The laboratory that converts suspects into confirmed cases contracted 6 % while
positivity rose 4.4 pp and alert verification suffered the worst single day of the series;
against that, verification and investigation ended the week at their best levels ever and the
data mirror caught up completely. On deaths the speed is unchanged, but the weight moved to the
slower community channel and the attribution backlog grew by a fifth.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-10-06** unless noted.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reverse-time-hazard nowcasting on right-truncated triangular matrices; surges handled by
   "replacing the last data point … as the running median of the previous three data points" —
   the rule applied in §3.6.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in wide
   format; right truncation means "recent events are systematically under-represented".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** "Same-day values covered 50–60 % of the ultimately
   reported hospitalizations"; "around 85 % were reached after 14 days and even after 70 days,
   there were upward corrections of more than 3 %"; "the accompanying prediction intervals were
   also too narrow for almost all methods", teams having "underestimated the importance of very
   long delays" with maximum delays of ~40 days that "may have been too low". The empirical
   shape behind this model's front-loaded case profile, its non-trivial >+4-week residual, its
   wide priors and its drawn rather than fixed `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Re-verified directly this run and load-bearing (§4.3).** "During the increasing phase of
   an epidemic, patients with short delays are overrepresented … leading to underestimation of
   delay intervals"; "when the epidemic is decreasing, patients with long delays are
   overrepresented … leading to the overestimation of delay intervals"; "not accounting for
   right truncation can lead to underestimating the mean delay"; and Park et al.'s result that
   "ignoring right truncation for a fast-growing epidemic with relatively long delays could
   result in underestimation of the mean delay distribution by up to 50 %". Preprint version:
   <https://arxiv.org/pdf/2405.08841>.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/> ·
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Re-confirmed via
   indexed search this run** (publisher page and PubMed record both refuse automated fetch).
   **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD changing 8.5 → 6.0 days;
   nowcasts failed "when the reported incidence abruptly changed over time" — a caution that
   applies with unusual force to a week in which the reported incidence reversed direction.
   **The sole external anchor for the level of `m`.**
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
   the drawn `b_h` range U(48, 72).
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus
    outbreak"** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to
    **6 September 2026**, last updated 9 September 2026; fetched 2026-10-06). Used **only** as
    an external sanity check on the *level* of the delay components (§4.4): onset-to-report and
    onset-to-admission delays with implied means ≈ 4 days and an onset-to-death delay with
    implied mean ≈ 13 days, from a Bayesian reanalysis of the 2012 Isiro line list, plus its own
    statement that "the most recent weeks rest on fewer streams than earlier ones".
    **No current-outbreak count, case, death or date is taken from this page**, and its vintage
    is four weeks behind this run's anchor.
11. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>
    (last updated 5 October 2026, figures to 2 October; fetched 2026-10-06). Used **only** as a
    public coherence check that the in-repo anchor matches the public record, and for its
    qualitative statement that DRC's confirmed case and death data are "under continuous review
    and harmonisation" (§2.3, §4.2). The forecast's counts come from `data/processed/`.

Every DRC count, date, laboratory throughput, alert, point-of-entry, swab, burial, bed and
occupancy figure in §2, §3 and §6 comes from `data/processed/` and `data/*-summaries/` as cited
inline. Laboratory figures are used only as **population-level surveillance throughput**
(samples analysed, positives, positivity); no laboratory, sampling, diagnostic, clinical or
treatment method enters this forecast.

---

## 9. Main uncertainties

1. **No public reporting triangle.** DRC publishes report-date cumulative counts, not
   onset-by-delay matrices. The delay distribution is *specified* from pipeline evidence and
   external benchmarks, not *estimated*. This is the dominant uncertainty and the reason the
   priors are wide. The only internal checks available — the running-median bounds and the
   one observed pipeline backfill of §2.2 — constrain the batch channel `q`, which carries
   ~10 % of the mass.
2. **The laboratory indicator has flipped sign in each of the last three weeks.** EW38
   contracted, EW39 expanded, EW40 contracted again. Reading tests-per-confirmed-case as a
   delay proxy has therefore produced a lengthening, a shortening and now a lengthening in
   successive runs. This run halves the weight it carries, but the underlying identification
   problem is unsolved: the ratio moves with incidence as well as with pipeline speed, and the
   two cannot be separated from the permitted evidence.
3. **The case headline is one judgement.** The sensitivity table shows that reverting `m_cases`
   alone to last week's range moves `u0` from 0.805 to 0.793 — **more than the entire
   week-on-week change**. Everything else is second-order.
4. **The direction of the EW40 rise is not identified.** A +27.3 % Mon–Fri rebound that leaves
   the level 8.4 % *below* EW38 is consistent with (a) a genuine North-Kivu-driven resurgence,
   (b) EW39 reports slipping into EW40, or (c) both. (a) implies a longer delay through
   dynamical bias; (b) implies a wider σ and a larger `q`. The model does a little of each
   rather than choosing, which is the honest response but widens no interval enough to cover
   being wholly wrong about which.
5. **Two of the cohort's seven days are entirely unobserved** (Sat 3 and Sun 4 October), and
   the completion rule that fills them has ±4–7 % backtest error with its worst miss on the most
   recent week. This affects §6 only; the published fractions do not depend on it.
6. **The death side is flat in `u0` by construction, not by measurement.** Lengthened `m_com`
   and `m_cte` and a heavier `w_com` were offset by a lower `q_deaths`. The sensitivity table
   shows `u0` moving by at most ±0.003 under any single block, so the flat result is robust
   *given* the parameterisation — but it means the published death headline carries less
   information about this week than the case headline does.
