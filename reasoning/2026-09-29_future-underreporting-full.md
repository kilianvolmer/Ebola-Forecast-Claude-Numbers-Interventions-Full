# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-09-29 (Tuesday) · **information cutoff** 2026-09-29 00:00 UTC
**current_week_ending** 2026-09-27 (epi week 39, Mon 21 Sep – Sun 27 Sep 2026)
**anchor_date** 2026-09-26 · **anchor** 8 067 confirmed cases / 3 901 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-09-29_full.csv` (18 rows)
**Model code** `reasoning/code/2026-09-29_nowcast_delay_model.py` (numpy seed 20260929,
200 000 parameter replicates, delay probabilities evaluated analytically)
**Prior run compared against** `forecasts/future_underreporting/2026-09-22_full.csv` and
`reasoning/2026-09-22_future-underreporting-full.md` (used as a prior, not copied)

This estimates **recoverable reporting delay (backfill)** for epi week 39: of the DRC cases
and deaths of that week **that will eventually be reported as confirmed**, what share was
missing from the report covering that week, and what share arrives as **late reports** in
each of the following four weeks. It is **not** a four-week count forecast, and it
**excludes cases and deaths that are never reported at all** — those belong to the separate
underreporting task in `forecasts/underreporting/`.

> **Definitional correction versus every earlier run of this series.** The 2026-09-22 and
> earlier runs put the *true* cohort in the denominator: they multiplied the reported
> fractions by `(1 − p_perm)` and let the permanent undercount sit inside the `+4` residual
> (that run says so explicitly: "the residual expected still to be missing four weeks after
> the week ended, **of which the permanent undercount is a subset**"). The task definition is
> the opposite — the denominator is the cohort that will *eventually be reported*, and the
> `+4` value is "the share arriving after four weeks (very late reports, **not**
> never-reported ones)". This run uses the correct denominator. The script prints the old
> parameterisation as a diagnostic so the two series can be reconciled: on the old basis this
> week's numbers would be `u0` 0.846 / `s4` 0.316 (cases) and 0.902 / 0.342 (deaths), against
> 0.867 / 0.332 and 0.908 / 0.338 last week. **Read the week-on-week change off those
> diagnostic figures, not off the published ones**, which move mostly because the
> denominator changed.

**The structural news of this run is that last week's central finding reversed.** Epi week 38
was diagnosed as a pipeline slowdown: testing throughput fell 26.4 % while positivity rose
2.9 pp. In epi week 39 the laboratory tested **more** and found a **lower** share positive —
national throughput 374.5 → **417.8 samples/day (+11.6 %)**, pooled positivity 18.42 % →
**13.32 % (−5.10 pp)**, epicentre Ituri 183.3 → **224.7/day (+22.6 %)** at 23.09 % →
**15.43 %**, and **tests per confirmed case 5.43 → 7.51 (+38.3 %)**, the highest of the last
three weeks (EW37 was 6.46). Alert verification recovered 83.0 % → **94.2 %**. At the same
time reporting became visibly **lumpier**: the Nowcast-It running-median bound on within-week
batch content jumped **0.046 → 0.162** on cases and **0.037 → 0.254** on deaths, almost all
of the death excess falling on Saturday 26 September — a 49-death day, 34 of them community
deaths, 27 in Ituri, 74.1 % of those in Mandima alone, on a day when **Ituri's burial pillar
published nothing at all**. The routine delay therefore **shortens** and the lumpy channel
**widens**.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: `status: active`, `last_confirmed_case_date: 2026-09-26`; INSP SitRep N°135 (reporting day 26 Sep) records 78 new confirmed cases and 49 confirmed deaths, "active and persistent community transmission" in Ituri, North Kivu, Haut-Uélé, Tshopo and Bas-Uélé; 63 of 167 health zones (37.7 %) in seven provinces |
| Uganda, France, Germany | **excluded** | The task scope for this run is `country = DRC` only. Uganda's record carries `status: ended` (`last_confirmed_case_date: 2026-06-21`), France and Germany are single imported/medevac records. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-09-26** (128 data rows). Last row 8 067 / 3 901.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance. The upstream mirror is
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`);
  **eleven of the last sixteen** days (2026-09-11, 12, 14, 17, 18, 20, 22, 23, 24, 25 and 26
  September) come from **INSP fallback scrapes** rather than the mirror — 11 of the 27 such
  fallbacks in the whole series fall in the last two and a half weeks, i.e. the mirror itself
  is now lagging. The anchor day comes from SitRep **N°135**, post
  `https://insp.cd/sitrep-n135-mve-bdbv-26-09-2026/`,
  PDF `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_135_26_09_2026.pdf`
  (`values: cases 8067, deaths 3901`).
* `data/spread-summaries/spread_summary.json` `report_history` runs through
  `date_report 2026-09-27`, `file_name 2026-09-26_INSP_report.pdf` — i.e. **the newest report
  available at the cutoff carries the reporting day Saturday 26 September**. There is no
  27 September report, so **`anchor_date = 2026-09-26`** and EW39 is **6 of 7 days observed**.
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**:
  the publisher itself treats published reports as revisable.

### 2.2 Two data-quality repairs, both documented in the script

1. **Missing 2026-09-16 deaths.** The CSV carries a blank confirmed-deaths cell for 16 Sep.
   INSP SitRep N°125 (reporting day 16 Sep) records **7 475 cases and 3 605 deaths**
   (`spread_summary.json` entry 0), and 3 577 + (18 community + 10 intra-CTE) = 3 605 ✓. The
   script repairs the value **in memory only**. Without it, the carried-forward cumulative
   turns the 16/17 September death increments into 0 and 62 and corrupts the EW38
   running-median comparator. Weekly totals are unaffected either way (EW38 deaths =
   3 732 − 3 510 = 222). With the repair the script reproduces last week's published EW38
   bounds **exactly** (0.046 cases, 0.037 deaths), which validates the rule implementation.
2. **`national_suspected_cases_in_isolation` is mis-parsed for 23–25 September.** The CSV
   carries 453, 446, 474 for those days. INSP SitRep N°133 states *"of 446 new samples
   analysed nationally"* **and** *"848 patients in isolation"* for 24 Sep, and N°134 gives
   *474 samples / 828 in isolation* for 25 Sep. The column therefore holds **samples
   analysed**, not the isolation census, on 23–25 Sep. The true census is 885 (22 Sep) → 893
   (23 Sep) → 848 → 828 → 773 (26 Sep) (`npi_summary`/`context_summary`). Nothing in this
   forecast uses that column; it is recorded because it would otherwise read as a collapse of
   the isolation census from 885 to 453 in one day.

### 2.3 The anchor week reconciles day by day on two independent axes

INSP SitReps N°130–N°135 (`spread_summary.json` entry 0) against the series:

| date | SitRep | cum. cases | Δcases | announced | cum. deaths | Δdeaths | community + intra-CTE | samples | lab positives |
|---|---|---|---|---|---|---|---|---|---|
| Sun 20 Sep | N°129 | 7 733 | — | — | 3 732 | — | 22 + 11 | 395 | 61 |
| Mon 21 Sep | N°130 | 7 773 | 40 | 40 ✓ | 3 759 | 27 | 14 + 13 ✓ | 384 | **40 ✓** |
| Tue 22 Sep | N°131 | 7 820 | 47 | 47 ✓ | 3 779 | 20 | 13 + 7 ✓ | 328 | **47 ✓** |
| Wed 23 Sep | N°132 | 7 890 | 70 | 70 ✓ | 3 799 | 20 | 11 + 9 ✓ | 453 | **70 ✓** |
| Thu 24 Sep | N°133 | 7 946 | 56 | 56 ✓ | 3 833 | 34 | 23 + 11 ✓ | 446 | **56 ✓** |
| Fri 25 Sep | N°134 | 7 989 | 43 | 43 ✓ | 3 852 | 19 | 10 + 9 ✓ | 474 | **43 ✓** |
| Sat 26 Sep | N°135 | 8 067 | 78 | 78 ✓ | 3 901 | 49 | 34 + 15 ✓ | 422 | **78 ✓** |
| **Mon–Sat** | | | **334** | | | **169** | **105 + 64** | **2 507** | **334** |

The script asserts both axes (`selfcheck_series`): every day's case increment equals that day's
national laboratory positive count — **all six days agree** — and the transcribed province
sample rows reproduce INSP's published national sample total on every EW39 day. (Two days need
a Sud-Ubangi item that sits outside the province laboratory rows: the Sud-Ubangi confirmation
of 22 Sep, and one Sud-Ubangi sample still being analysed on 24 Sep.)

Third axis, the previous week: **WHO External Situation Report 19, data as of 20 September
2026**, records "7 733 cumulative confirmed cases and 3 732 confirmed deaths (crude case
fatality 48.3 %) … a further **475 confirmed cases and 222 confirmed deaths** since external
situation report 18". Both figures match the series exactly. **There is no WHO/INSP
disagreement to reconcile this run.**

### 2.4 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP N°135
(reporting day 2026-09-26). Entries relied on: `npi_summary` 5 (national daily samples
analysed and positives by province); `context_summary` 17 and 19 (surveillance data quality,
points of entry), 63 and 70 (Ituri and national safe-burial / post-mortem swab), 96 and 134
(Ituri and North Kivu community engagement), 141 (community vs facility deaths), 157 (North
Kivu care outside standards-compliant structures), 209 (national alert cascade), 225 (Sud
Ubangi), 242 (contact-follow-up denominator); `spread_summary` 0 (daily SitRep narrative).

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The anchor is Saturday: EW39 is 6 of 7 days observed

The Sunday-completion convention completes the week with the **mean Sunday share of the eight
completed post-dump weeks EW31–EW38** (computed in the script, not typed in):

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | EW37 | EW38 | **mean** |
|---|---|---|---|---|---|---|---|---|---|
| cases | 0.1000 | 0.1503 | 0.1187 | 0.1243 | 0.1143 | 0.1399 | 0.1014 | 0.1284 | **0.1222** |
| deaths | 0.1852 | 0.1678 | 0.1444 | 0.1258 | 0.1444 | 0.1848 | 0.1232 | 0.1486 | **0.1530** |

EW39 completed: cases 334 / (1 − 0.1222) = **380.5**, deaths 169 / (1 − 0.1530) = **199.5**.

**The convention's best result yet.** Last week it predicted 471.1 cases and 223.3 deaths for
EW38; realised **475 and 222**, errors **−0.8 %** and **+0.6 %**. Over six uses its case errors
are −2.8 %, 0.0 %, +0.4 %, −2.0 %, +2.6 %, −0.8 % — essentially unbiased. **The completion
feeds the implied-count arithmetic only (§6); the published fractions do not depend on it**,
because horizon 0 is defined as the report covering through Sunday 27 September either way.

### 3.2 Report-date weekly increments

| week | days | Δcases | Δdeaths | documented batch event (c/d) |
|---|---|---|---|---|
| EW33 | 7 | 640 | 367 | 1 / 3 |
| EW34 | 7 | 563 | 302 | 2 / 0 |
| EW35 | 7 | 516 | 270 | 0 / 0 |
| EW36 | 7 | 586 | 276 | 0 / 0 |
| EW37 | 7 | 572 | 284 | 0 / 0 |
| EW38 | 7 | 475 | 222 | 0 / 0 |
| **EW39** | **6** | **334** | **169** | **0 / 0** |

Like-for-like Mon–Sat: cases 414 → **334 (−19.3 %)**, deaths 189 → **169 (−10.6 %)**.
Completed weeks: cases 475 → **380.5 (−19.9 %)**, deaths 222 → **199.5 (−10.1 %)**.

A second consecutive ~20 % fall on cases. **Last week the whole question was how much of the
fall was a true decline and how much was the pipeline reporting less of what occurred. §3.3
answers it in the opposite direction to last week.**

### 3.3 The laboratory expanded while positivity fell — the decisive evidence, reversed

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), six days each:

| | samples | days | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|---|
| EW38 (14–19 Sep) | 2 247 | 6 | 374.5 | 414 | 18.42 % | **5.43** |
| **EW39 (21–26 Sep)** | **2 507** | 6 | **417.8 (+11.6 %)** | 334 | **13.32 % (−5.10 pp)** | **7.51 (+38.3 %)** |
| EW37 (5 published days, for level) | 2 544 | 5 | 508.8 | 394 | 15.49 % | 6.46 |

Province-stratified:

| | EW38 samples/day | EW38 positivity | EW39 samples/day | EW39 positivity | move |
|---|---|---|---|---|---|
| **Ituri** (epicentre, 73.1 % of the day's cases on 26 Sep) | 183.3 | 23.09 % | **224.7** | **15.43 %** | **+22.6 % throughput, −7.7 pp positivity** |
| **North Kivu** | 155.2 | 13.00 % | **167.3** | **9.76 %** | +7.8 % throughput, −3.2 pp |
| **Haut-Uélé** | 24.7 | 17.6 % | **14.3** | **23.3 %** | **−42 % throughput, +5.7 pp — the one province still queueing** |

A **rising testing denominator at falling positivity** is the signature of a pipeline that is
catching up: the same underlying infections generate a *smaller* share of positives among a
*larger* tested sample. This is the exact mirror image of the EW38 evidence on which last
week's lengthening rested, and it is why `m_cases` is shortened back.

Capacity is not the constraint and never was: WHO (data of 20 Sep) records the network grown
"from two laboratories at the onset of the outbreak to **26 active laboratories** … for a
reported combined capacity of **more than 4 700 samples per day**", so utilisation is
417.8 / 4 700 ≈ **8.9 %**. WHO names the binding priorities as "improved turnaround-time data
capture, specimen management and partner reporting" — a queue in flow and result return, which
is what this model's `m` represents.

### 3.4 The alert cascade recovered at its weakest link

INSP national daily figures (`context_summary.json` entry 209; 23 Sep publishes no national
alert line, so EW39 is scored on its five published days):

| | alerts/day | validated/day | verification | referral of validated |
|---|---|---|---|---|
| EW38 (6 d, raw) | 2 317 | 562 | **83.0 %** | 34.3 % |
| EW38 de-spiked (17 Sep dropped) | 2 217 | 408 | — | 46.9 % |
| **EW39 (5 d)** | **2 169 (−2.2 %)** | **357 (−12.5 %)** | **94.2 % (+11.2 pp)** | **47.7 %** |

Verification — the step at which an alert becomes a candidate for testing — recovered by
11 pp. Referral of validated suspects is flat on the de-spiked basis. Validated suspects fell
12.5 %, roughly half the fall in confirmations, which is what a genuine incidence decline
looks like when detection effort holds.

**Against that**, three things did not improve and are the reason `m` is not shortened below
its pre-EW38 level:

* **Investigation coverage stayed below 100 %** all week: 95.1 % (22 Sep), 98.1 % (25 Sep),
  95.2 % (26 Sep), after EW38's first breach (97.7 % on 19 Sep).
* **National contact follow-up drifted down**: 84.5, 78.3, 83.4, 79.2, 77.8, **74.7 %**
  (21–26 Sep), mean 79.7 %, ending the week at its lowest. INSP's own key messages call the
  rate "fluctuating and slightly down", and the denominator moves 29 542 → 32 745 between
  consecutive days, so part of the movement is the base (`context_summary` 242).
* **Weak entry of alerts in the DHIS2 Tracker in Ituri is listed on every published day**
  of the week, together with "late handling of alerts by North Kivu's alert cells" from
  24 Sep onwards.

Point-of-entry national reporting completeness improved slightly: 88.7 %, 82.7 %, 98.0 %,
98.0 % over 22–26 Sep, mean **91.8 %** against EW38's 90.5 %; and **Sud Ubangi resumed alert
reporting on 24 Sep** after a fortnight of "not available" rows.

### 3.5 Deaths: the EW38 swab-result queue drained — and then a Saturday consolidation

| | community deaths (post-mortem swab) | intra-treatment-centre | community share |
|---|---|---|---|
| EW36 | 171 | 54 | 76.0 % |
| EW37 | 170 | 79 | 68.3 % |
| EW38 | 114 (−32.9 %) | 75 (−5.1 %) | 60.3 % |
| **EW39** | **105 (−7.9 %)** | **64 (−14.7 %)** | **62.1 %** |

Last week's diagnosis was that EW38's 32.9 % collapse in confirmed community deaths, against a
**flat** front end (Ituri death alerts +2.9 %, swab coverage 66.9 → 68.8 %), was a swab-result
queue behind a contracted laboratory. **EW39 is consistent with that queue draining**: the
community channel fell only 7.9 % while the front end again held —

* Ituri safe-burial **death alerts** 90.25/day over EW39's four published days (94, 104, 91,
  72) against 89.25/day over EW38's four (79, 75, 104, 99): **+1.1 %**.
* Ituri **swab coverage of the burial-alert denominator improved** on a like-for-like
  four-published-day basis: EW38 54/79, 61/75, 69/104, 67/99 = **251/357 = 70.3 %**; EW39
  68/94, 71/104, 66/91, 52/72 = **257/361 = 71.2 %**. (The 2026-09-22 run quoted 68.8 % for
  EW38 from a slightly different transcription of the 15 September denominator; the figures
  above are recomputed here on one consistent basis.)
* North Kivu swabbed 54/55 (22 Sep), 55/55 (23 Sep), 50/54 (25 Sep) and **39/40 (26 Sep)**.

— and the drained queue surfaced as a single day: **Saturday 26 September, 49 confirmed deaths,
34 of them community, 27 in Ituri, and Mandima health zone alone accounting for 74.1 % of
Ituri's community deaths**, on a day when **Ituri reported no safe-burial or
infection-prevention data at all** (it also reported none on 25 Sep). A day's community-death
count that the day's own burial pillar cannot account for is a **two-day consolidation**, not
a day's ascertainment. That is why `m_com` is shortened only about half way back while
`q_deaths` is raised.

The return path for intra-CTE deaths improved materially: the **Matanda treatment centre opened
at Katwa on 21 September**, raising North Kivu's standards-compliant capacity from 228 to
**308 beds**, and the share of the province's inpatients cared for **outside** standards-
compliant structures fell from 42–46 % in EW38 to **18.9 %, 25.7 %, 32.2 %, 31.2 %, 22.8 %,
32.0 %** across EW39. The national isolation census fell 893 (23 Sep) → **773** (26 Sep) and
Ituri's hospitalised 440 → **380** of 1 015 beds (37.4 %).

Failures that belong to the permanent undercount rather than to the delay, and which is why the
death-side `p_perm` diagnostic is held: **19 of Ituri's 104 death alerts unswabbed on 22 Sep
(18.3 %)**, **25 swab failures on 23 Sep** with 11 burial alerts postponed, **nine swab
failures on 24 Sep** attributed to want of inputs and teams at Mandima and to family refusals,
a body intercepted at Kasenyi (23 Sep) buried unswabbed, both bodies intercepted in Ituri
unswabbed on 24 Sep, and WHO's own 14–20 September figure that 176 of 1 359 death alerts did
not result in a safe burial (coverage 86.5 %) with **Fataki failing 53.7 %**.

### 3.6 The batch channel is dry for a tenth week — but within-week reporting got much lumpier

No entry anywhere in `context_summary.json`, `spread_summary.json`, `npi_summary.json` or
`pharma_summary.json` dated 20–27 September 2026 mentions a retrospective case, a retrospective
death, a provincial database harmonisation, a reclassification or a backlog (searched for
`retrospectiv|harmonis|harmoniz|reclassif|backlog|arriéré|rattrapage` co-occurring with a
20–27 September date: **zero hits**). The last documented batch events remain **19 Aug**
(Tshopo +1 retrospective case) and **22 Aug** (Haut-Uélé +1 after data correction); the last
**full provincial harmonisation was 22 July**, now **66 days** before the anchor against an
observed cadence of 17–19 days. The Ituri "to be allocated" treatment-centre death block, which
grew 345 → 366 → 387 → **408 (8 Sep)**, has **still not been published since 8 September** —
opacity, not resolution.

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content) — computed by the script, with 18–20 Sep as lead-in:

| | daily excesses (Mon…Sat) | bound |
|---|---|---|
| cases EW38 | 0, 0, 12, 0, 7, 0 | 19 / 414 = **0.046** |
| **cases EW39** | **0, 0, 23, 9, 0, 22** | **54 / 334 = 0.162** |
| deaths EW38 | 0, 0, 0, 2, 5, 0 | 7 / 189 = **0.037** |
| **deaths EW39** | **0, 0, 0, 14, 0, 29** | **43 / 169 = 0.254** |

Both bounds more than tripled. **They are upper bounds and are read as such**: the 23 September
case excess (+23) coincides with the week's second-highest testing volume and a genuine North
Kivu cluster (31 of its 162 samples positive, 19.1 %), so it is not obviously retrospective;
the 26 September excesses (+22 cases, +29 deaths) sit on the Mandima consolidation described in
§3.5 and are. `q_cases` is therefore raised to a range whose **mean (0.103) is well below the
bound**, and `q_deaths` to a mean of 0.150, also below its bound.

**Why the dry weeks do not mean "no backfill".** The published series is a **report-date
cumulative** that is never revised backwards: a late report for an EW39 occurrence appears
inside the *report-date increment of a later week*, never as a visible revision to EW39. `q`
captures only the *additional*, lumpy harmonisation route. The routine delay — which carries
~90 % of the mass — is invisible in this series by construction, which is why the delay
distribution must be specified from pipeline evidence and external benchmarks rather than read
off a reporting triangle.

### 3.7 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public
  onset-by-delay matrix for this outbreak, and no published onset-date (as opposed to
  report-date) curve. The delay PMF is *specified*, not *estimated*.
* **No turnaround-time series.** WHO names turnaround-time data capture as a priority but
  publishes no turnaround distribution, so the single most direct measurement of `m` is absent.
* **No onset-to-report gap.** Neither INSP nor WHO publishes the interval between symptom onset
  and confirmation for this outbreak, so §3.3's testing-intensity ratio is a *proxy* for the
  delay, not a measurement of it.
* **The 23 September national alert line is missing**, so the alert cascade is scored on five
  of six days.
* **Ituri's burial pillar published nothing on 25 and 26 September**, so the death-side front
  end is scored on four of six days in the epicentre.
* **Security and access** are described qualitatively (escorted burial teams in North Kivu on
  24 Sep, the Katula cemetery incident at Beni, community resistance at Katwa and Nyankunde)
  but never quantified, so their contribution to the delay tail cannot be separated from the
  rest.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset) week and columns by reporting delay; the delay distribution is applied to the
right-truncated most recent row (§7 refs 1–3, 7). DRC publishes report-date cumulative counts
and **no public reporting triangle**, so the delay distribution is specified *parametrically*
from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and nowcasting
benchmarks (§7), then propagated by Monte Carlo over parameter uncertainty.

**Denominator.** Fractions are **conditional on the cohort member eventually being reported as
confirmed**; never-reported cases and deaths are outside this task (see the box at the top).

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 21 Sep … 6 = Sun
27 Sep, uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW39's own report iff `j + D <= 6` (the report covering through Sun 27 Sep);
present by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only
Monte Carlo noise is over parameters: 200 000 replicates, seed 20260929.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the (few-thousandths) offset between their raw
Monte Carlo median and `u0 − Σ l`, which makes the identities exact **at published 3-dp
precision** while preserving the Monte Carlo interval widths. The shift is ≤ 0.006 everywhere.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | (diagnostic p_perm) |
|---|---|---|---|---|---|
| **DRC cases** | U(4.6, 7.8) | U(0.74, 1.16) | U(0.040, 0.165) | U(46, 66) | U(0.13, 0.36) |
| **DRC deaths — community** | U(7.9, 12.4) | U(0.92, 1.30) | U(0.075, 0.225) | U(46, 66) | U(0.11, 0.31) |
| **DRC deaths — intra-CTE** | U(6.0, 8.6) | U(0.55, 0.88) | (same) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.56, 0.72) | | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its
appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-09-22 | **2026-09-29** | basis |
|---|---|---|---|
| cases `m` | U(5.0, 8.6) | **U(4.6, 7.8)** | The EW38 laboratory contraction that justified last week's +11 % lengthening **fully reversed**: throughput +11.6 % national and +22.6 % Ituri, positivity −5.10 pp national and −7.7 pp Ituri, tests per confirmed case 5.43 → 7.51, alert verification 83.0 → 94.2 %. `m` returns to the pre-EW38 level (the 2026-09-15 run used U(4.5, 7.8)) but **not below it**, because investigation coverage stayed under 100 %, contact follow-up fell to 74.7 %, DHIS2 alert entry in Ituri was flagged weak every day and Haut-Uélé's own throughput fell 42 % at +5.7 pp positivity |
| cases `s` | U(0.72, 1.14) | **U(0.74, 1.16)** | within-week lumpiness up (running-median bound 0.046 → 0.162), epicentre burial reporting dark for two days, Haut-Uélé diverging from Ituri/North Kivu |
| cases `q` | U(0.030, 0.150) | **U(0.040, 0.165)** | tenth dry week on documented batch events, but the running-median bound tripled to 0.162; only ~half the excess is plausibly retrospective, so the prior mean (0.103) stays well below the bound |
| deaths `m_com` | U(8.4, 13.0) | **U(7.9, 12.4)** | the EW38 swab-result queue drained (community deaths −32.9 % → −7.9 %), Ituri swab coverage 68.8 → 71.2 %, death alerts +1.1 %; only about **half** of last week's lengthening is reverted because Ituri's burial completion fell to ~72 % with alerts postponed and its burial data went unpublished on 25–26 Sep |
| deaths `m_cte` | U(6.2, 9.0) | **U(6.0, 8.6)** | Matanda CTE opened at Katwa 21 Sep (North Kivu normed capacity 228 → 308 beds); inpatients outside standards-compliant structures 42–46 % → 19–32 %; national isolation census 893 → 773; Ituri occupancy 37.4 % |
| deaths `w_com` | U(0.55, 0.72) | **U(0.56, 0.72)** | observed community share 0.760 → 0.683 → 0.603 → **0.621**; WHO (14–20 Sep) 61.3 % |
| deaths `q` | U(0.06, 0.19) | **U(0.075, 0.225)** | running-median bound 0.037 → **0.254**, 29 of the 43 excess deaths falling on 26 Sep, the day Ituri's burial pillar published nothing and Mandima supplied 74.1 % of the province's community deaths; stays above `q_cases` because the one observed full harmonisation (22 Jul) moved deaths +22.8 % against cases +14.5 %, and the unallocated-death block has not been published since 8 Sep |
| `b_h` | fixed 50 | **drawn U(46, 66)** | Under the corrected denominator the >+4-week residual is driven **entirely by the delay tail** rather than by a permanent-undercount floor, so the length of the lumpy channel is load-bearing and gets its own uncertainty. The range brackets van de Kassteele et al.'s D ≈ 42 d reference (99 % complete in ~6 weeks in a **strong** European system) below and the **66 days** now elapsed since the last full provincial harmonisation above |
| `p_perm` (diagnostic only) | cases U(0.14,0.38), deaths U(0.11,0.31) | **cases U(0.13, 0.36), deaths U(0.11, 0.31)** | cases trimmed on testing intensity, verification recovery, Sud Ubangi resuming reporting and flat referral; deaths held (Ituri swab failures and Fataki's 53.7 % burial failure against North Kivu's ~98 % swab coverage and the Matanda opening) |

### 4.3 The dynamical-bias correction now points the same way as the evidence

Charniga et al. 2024 (§7 ref 4): "**when the epidemic is decreasing, patients with long delays
are overrepresented in the recent data, leading to the overestimation of delay intervals**".
EW39's report-date flow fell ~20 % again, so a naive reading of *recently observed* delays is
biased **long**. Last week that argument fought the evidence and damped the lengthening; this
week it **agrees** with the evidence, which would justify shortening `m` further than the
pre-EW38 level.

**It is deliberately not used that way**, for one reason: the same decline mechanically
inflates the tests-per-case ratio. With fewer true infections, a constant testing effort yields
more tests per confirmed case, so part of the 5.43 → 7.51 improvement is the decline itself
rather than a faster pipeline. Holding `m` at the pre-EW38 level rather than below it is the
disclosed price of that confounder.

### 4.4 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-09-22 run |
|---|---|---|---|
| DRC cases | **9.87 d** | **12.04 d** | 10.48 / 12.06 |
| DRC deaths | **15.60 d** | **17.91 d** | 15.76 / 17.29 |

The **routine** mean fell 5.8 % on cases (10.48 → 9.87 d) — that is the pipeline speeding up.
The **mixture** mean is essentially unchanged (12.06 → 12.04 d) because the lumpy channel got
heavier and longer at the same time. That is the whole story of this week in two numbers:
*routine confirmation got faster, reporting got lumpier.*

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§7 ref 5). This run's DRC-case mixture mean of
12.04 d sits ~1 % above that upper CI — a deliberate, disclosed excess for a weaker pipeline
with a 66-day-overdue harmonisation. The DRC-death mixture mean of 17.91 d sits well above it,
as it should: death ascertainment runs through swab, burial team, laboratory and consolidation.

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026) uses an
**onset-to-admission delay with prior mean ≈ 4 days** and an **onset-to-death delay with
implied mean ≈ 13 days**. Report-as-confirmed sits downstream of admission (testing, result
return, consolidation), so a routine case mean of 9.9 d and a death mean of 15.6 d are
consistent with those anchors. **No current-outbreak count is taken from that page.**

### 4.5 Sensitivity (median `u0` / `s4`, one block at a time, paired random stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.796** | **0.092** |
| cases `m` held at 2026-09-22's U(5.0, 8.6) | **0.817 (+0.021)** | 0.101 (+0.009) |
| cases `m` at 2026-09-15's U(4.5, 7.8) | 0.794 (−0.002) | 0.092 (0.000) |
| cases `s` held at U(0.72, 1.14) | 0.798 (+0.002) | 0.089 (−0.003) |
| cases `q` held at U(0.030, 0.150) | 0.793 (−0.003) | 0.087 (−0.005) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.796 (0.000) | **0.076 (−0.016)** |
| `b_h` at U(56, 66) (longer overdue) | 0.796 (0.000) | 0.098 (+0.006) |
| **baseline (DRC deaths)** | **0.875** | **0.167** |
| deaths `m_com` held at U(8.4, 13.0) | 0.880 (+0.005) | 0.173 (+0.006) |
| deaths `m_cte` held at U(6.2, 9.0) | 0.878 (+0.003) | 0.168 (+0.001) |
| deaths `q` held at U(0.06, 0.19) | 0.872 (−0.003) | **0.157 (−0.010)** |
| deaths `w_com` held at U(0.55, 0.72) | 0.875 (0.000) | 0.166 (−0.001) |
| deaths `b_h` at U(56, 66) | 0.875 (0.000) | 0.175 (+0.008) |

(Sensitivity baselines are recomputed on a 60 000-draw paired stream and so differ from the
published medians by ≤ 0.006 — Monte Carlo noise.)

Read: **`unreported_this_week` is robust to everything except `m`.** Reverting `m_cases` alone
to last week's range moves `u0` by +0.021 — the honest statement that this week's headline
change *is* the delay-shortening judgement and nothing else. The four-week residual `s4` is now
driven by the **tail** parameters `b_h` and `q` rather than by a permanent floor, which is the
expected ordering once the never-reported are excluded from the denominator.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.796** (0.729 – 0.854) | 0.414 | 0.165 | 0.076 | 0.043 | **0.098** (0.054 – 0.148) |
| **deaths** | **0.875** (0.842 – 0.906) | 0.353 | 0.190 | 0.099 | 0.063 | **0.170** (0.123 – 0.217) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **52.0 %** | 72.7 % | **87.7 %** | 0.098 |
| deaths | **40.4 %** | 62.1 % | **80.6 %** | 0.170 |

**Reading the numbers.** About **80 % of epi week 39's eventually-reported cases** and **88 %
of its eventually-reported deaths** were not in the report covering that week — the mechanical
consequence of a median routine delay of ~6 days against occurrence days spread across the
week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday case in ≤ 0). This is
**recoverable**: for cases **52 % of the gap closes within one week** and **88 % within four**,
leaving just under a tenth of the cohort arriving later than four weeks. Deaths start slower
(40.4 % in +1) and stay slower throughout (80.6 % within +4, residual 0.170), because death
ascertainment runs through the post-mortem swab → burial team → laboratory → consolidation
chain that produced the Mandima consolidation of 26 September.

The case profile is **steeply front-loaded** (0.414, 0.165, 0.076, 0.043) — a fast 1–2-week
laboratory catch-up, sharper than last week's on the comparable basis because `m` shortened.
The death profile is **flatter and longer-tailed** (0.353, 0.190, 0.099, 0.063 with a 0.170
residual), which is the two-component model doing its job: the intra-CTE share (now ~38 % of
deaths) reports fast from inside the system, while the community share drags.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`, with `R_W` the Sunday-completed EW39
report-date total (**380.5 cases, 199.5 deaths**, §3.1).

`G` is re-centred **[0.72, 0.98], central 0.84** (last run: [0.82, 1.10], central 0.94) on the
strength of two consecutive ~20 % report-date falls with a *widening* testing denominator,
tempered by WHO's shallower 21-day national comparison (−5.0 % over 31 Aug – 20 Sep) and by
North Kivu's **+72.7 %** over the same window.

| | G = 0.72 | **G = 0.84** | G = 0.98 |
|---|---|---|---|
| cases: eventually-reported EW39 cohort | 185 | **272** | 368 |
| — in EW39's own report | 38 | **55** | 75 |
| — arriving late, +1…+4 | 129 | **190** | 257 |
| — arriving later than +4 | 18 | **27** | 36 |
| deaths: eventually-reported EW39 cohort | 79 | **129** | 191 |
| — in EW39's own report | 10 | **16** | 24 |
| — arriving late, +1…+4 | 56 | **91** | 135 |
| — arriving later than +4 | 13 | **22** | 32 |
| **implied cohort CFR** | 42.9 % | **47.3 %** | 51.8 % |

The implied cohort case-fatality of **47.3 %** at the central `G` sits within 1.1 pp of the
series' crude cumulative CFR of 48.4 % (3 901 / 8 067) — an independent coherence check that
the two metrics' delay distributions and the growth assumption are mutually consistent. It was
not tuned to do that.

---

## 7. Comparison with the 2026-09-22 forecast, and what changed

No `prior_forecasts/` mount was provided; the previous run is read from the repository
(`forecasts/future_underreporting/2026-09-22_full.csv`,
`reasoning/2026-09-22_future-underreporting-full.md`). What can be checked against what has
since been observed:

1. **The denominator was wrong in that run and in every run before it** (see the box at the
   top). Corrected here; the diagnostic figures let a reader splice the series.
2. **Its central judgement — that the EW38 delay had lengthened — is not contradicted, and on
   the death side is supported.** Last week diagnosed a swab-result queue behind a contracted
   laboratory. EW39 shows exactly what a draining queue looks like: confirmed community deaths
   recovering from −32.9 % to −7.9 % against a flat front end, with the recovery concentrated
   in a single Saturday consolidation in Mandima. **What last week called a queue has now
   partly arrived.** Since the series is report-date-only, this is the closest thing to direct
   backfill evidence it can supply — and it is why `m_com` is shortened only half way back.
3. **Its case-side lengthening looks like an over-reaction.** The laboratory contraction it
   rested on lasted exactly one week and reversed by more than it fell on the ratio that
   matters (tests per confirmed case 6.46 → 5.43 → **7.51**). `m_cases` is returned to the
   pre-EW38 range.
4. **Its growth interval was too high.** It set `G ∈ [0.82, 1.10]`, central 0.94. The realised
   EW37 → EW38 completed-week ratios are **0.830 (cases)**, at the very bottom of the interval,
   and **0.782 (deaths)**, **below** it. `G` is re-centred to [0.72, 0.98], central 0.84.
5. **Its Sunday-completion convention was its best result yet**: 471.1 predicted against 475
   realised on cases (−0.8 %) and 223.3 against 222 on deaths (+0.6 %).
6. **Its two `q` trims were wrong-footed.** It cut both `q` ranges on falling running-median
   bounds; the bounds then tripled. `q` is raised on both metrics this run.
7. **Its two-component death model earns its keep again**: the two channels moved in opposite
   directions once more (community −7.9 %, intra-CTE −14.7 %) and the community share ticked
   back up 0.603 → 0.621, which a single lognormal could not represent.

**Change versus 2026-09-22, on the comparable (old, true-cohort) basis:**

| | `u0` 09-22 → 09-29 | `s4` 09-22 → 09-29 |
|---|---|---|
| cases | 0.867 → **0.846** (−0.021) | 0.332 → **0.316** (−0.016) |
| deaths | 0.908 → **0.902** (−0.006) | 0.338 → **0.342** (+0.004) |

**Completeness improved this week on cases and was roughly flat on deaths, and the improvement
sits in the routine delay rather than in the batch channel** — which got worse. The laboratory
that converts suspects into confirmed cases expanded 11.6 % at falling positivity while
verification recovered 11 pp; but reporting arrived in bursts, the epicentre's burial pillar
went dark for two days, and the harmonisation channel is now 66 days overdue.

---

## 8. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-09-29** unless noted.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   **Re-verified directly this run.** Reverse-time-hazard nowcasting on right-truncated
   triangular matrices, conditional delay probability `1 − ĝ(x) = #{X ≤ x−1} / #{X ≤ x}`
   estimating `Pr(X ≤ x−1 | X ≤ x)`, with the telescoping product
   `∏[1 − ĝ_u] ≈ Pr(X ≤ C−t | X ≤ C)` as the right-truncation adjustment. Surges are handled by
   "replacing the last data point … as the running median of the previous three data points" —
   the rule applied in §3.6.
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in wide
   format (reference time × reporting delay); right truncation means "recent events are
   systematically under-represented"; uncertainty quantified from past nowcast errors.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** Same-day values covered **50–60 %** of ultimately
   reported hospitalizations, **~85 % were reached after 14 days**, and "even after 70 days,
   there were upward corrections of more than 3 %" — the empirical shape behind this model's
   front-loaded case profile and its non-trivial >+4-week residual. "The remaining uncertainty
   was generally underestimated" and "prediction intervals were also too narrow for almost all
   methods", partly because teams chose maximum delays that "may have been too low" — the
   direct justification for the wide priors here and for drawing `b_h` rather than fixing it.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>.
   **Re-verified directly this run and load-bearing (§4.3).** "Not accounting for right
   truncation can lead to underestimating the mean delay"; and on dynamical bias, "during the
   increasing phase of an epidemic, patients with short delays are overrepresented … leading to
   underestimation of delay intervals", while "**when the epidemic is decreasing, patients with
   long delays are overrepresented in the recent data, leading to the overestimation of delay
   intervals**".
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/> ·
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Re-confirmed via
   indexed search this run** (publisher page and PubMed record both refuse automated fetch).
   **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD changing 8.5 → 6.0 days;
   right-truncation handled with survival-analysis / reverse-time hazards; nowcasts failed
   "when the reported incidence abruptly changed over time" — a caution that applies directly
   to a week containing the 26 September consolidation. **The sole external anchor for the
   level of `m`.**
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search, as in previous runs). Mean reporting delay declined
   **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in
   September 2018** — the basis for a long but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "**The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data
   point**", using "a non-parametric actuaries method that adapts survival analysis for use
   with right truncated Ebola weekly incidence data". The excluded point is precisely the
   quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. The benchmark that ~99 % of cases are
   reported within roughly six weeks (D ≈ 42 d) in a strong European surveillance system — the
   lower reference point for the drawn `b_h` range U(46, 66).
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
   Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus
    outbreak"** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to
    **6 September 2026**, last updated 9 September 2026; fetched 2026-09-29). Used **only** as
    an external sanity check on the *level* of the delay components (§4.4): an onset-to-
    admission delay with prior mean ≈ 4 days and an onset-to-death delay with implied mean
    ≈ 13 days, and its own statement that "the most recent weeks rest on fewer streams than
    earlier ones". **No current-outbreak count, case, death or date is taken from this page**,
    and its vintage is three weeks behind this run's anchor.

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
   priors are wide. The only internal check available — the dry-week evidence and the
   running-median bounds — constrains the batch channel `q`, which carries ~10 % of the mass.
2. **The central judgement of this run is not identified by the data.** The second consecutive
   ~20 % fall in reported cases is *some* mixture of a true decline and a pipeline effect, and
   the split is inferred, not measured. The sensitivity table shows that reverting `m_cases`
   alone moves `u0` from 0.796 to 0.817 — **the entire week-on-week change in the headline is
   this one judgement**. Rising throughput at falling positivity is strong evidence for the
   "true decline, faster pipeline" reading, but it is not decisive.
3. **The improvement in tests per confirmed case is partly an artefact of the decline.** With
   fewer true infections, constant testing effort yields more tests per case. This confounder
   is the explicit reason `m` is held at, rather than below, the pre-EW38 level (§4.3), and it
   is handled by judgement, not by a formal adjustment.
4. **Charniga's dynamical bias now agrees with the evidence instead of opposing it**, which
   removes the damping that moderated last week's move. If the decline is steeper than assumed,
   observed delays are biased longer still and `m` should be shorter than set here.
5. **The 26 September consolidation is assigned to the lumpy channel on inference, not
   observation.** A 49-death day with 34 community deaths, 74.1 % of Ituri's concentrated in
   Mandima, on a day when Ituri's burial pillar published nothing, is read as a two-day
   catch-up. It could instead be a genuine Mandima cluster — WHO's 14–20 September report
   already flags Fataki and Mandima as the province's safe-burial failure hotspots. If it is
   real, `q_deaths` is too high and the death profile should be more front-loaded.
6. **The >+4-week residual now rests entirely on the delay tail.** Under the corrected
   denominator there is no permanent-undercount floor holding `s4` up, so `s4` is set by `b_h`
   and `q` alone. Moving `b_h` to a van de Kassteele-like U(42, 46) takes the case `s4` from
   0.098 to 0.076; moving it to U(56, 66) takes it to 0.098. `b_h` is a judgement about a
   harmonisation that is 66 days overdue and whose timing is genuinely unknown.
7. **A report-date series cannot show backfill directly.** Late reports enter as part of a
   later week's increment, never as a revision to EW39. The ten-week dry run bounds the *lumpy*
   channel only; it is **not** evidence that the routine delay is short.
8. **The Sunday completion and the series' own gaps.** EW39 is 6 of 7 days observed; the
   national alert line is missing for 23 September; Ituri's burial data are missing for 25–26
   September; and the isolation column is mis-parsed for 23–25 September (§2.2). The completion
   affects only the implied-count context (§6), not the published fractions.
