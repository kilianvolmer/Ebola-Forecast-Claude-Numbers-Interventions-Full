# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-10-06 (Tuesday) · **information cutoff** 2026-10-06 00:00 UTC
**current_week_ending** 2026-10-04 (epi week 40, Mon 28 Sep – Sun 4 Oct 2026)
**anchor_date** 2026-10-02 · **anchor** 8 442 confirmed cases / 4 080 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-10-06_full.csv` (18 rows)
**Model code** `reasoning/code/2026-10-06_nowcast_delay_model.py`
(copy at `forecasts/future_underreporting/2026-10-06_nowcast_delay_model.py`;
numpy seed 20261006, 200 000 parameter replicates, delay probabilities analytic)
**Prior run compared against** `forecasts/future_underreporting/2026-09-29_full.csv`
and `reasoning/2026-09-29_future-underreporting-full.md` (a prior, not copied).
No `prior_forecasts/` mount was provided; the previous run is read from the repository.

This estimates **recoverable reporting delay (backfill)** for epi week 40: of the DRC
cases and deaths of that week **that will eventually be reported as confirmed**, what
share is missing from the report covering that week, and what share arrives as **late
reports** in each of the following four weeks. It is **not** a four-week count
forecast, and it **excludes cases and deaths that are never reported at all** — those
belong to the separate underreporting task in `forecasts/underreporting/`.

> **Denominator.** As from the 2026-09-29 run, fractions are conditional on the
> cohort member *eventually being reported as confirmed*; the `+4` value is the share
> arriving **later than four weeks**, not the never-reported share. The script also
> prints the pre-2026-09-29 "true cohort" parameterisation as a **diagnostic**, so the
> two vintages can be spliced: on that old basis this week reads `u0` 0.862 / `s4`
> 0.348 (cases) and 0.904 / 0.352 (deaths), against 0.846 / 0.316 and 0.902 / 0.342
> last week.

**The structural news of this run is that epi week 40 reversed the decline.** Two
consecutive ~20 % falls in report-date counts (EW38 475, EW39 383) have turned into a
rebound: the Mon–Fri observed part of EW40 is **326 cases and 156 deaths against 256
and 120 for EW39's Mon–Fri (+27.3 % and +30.0 %)**, completing to **≈ 448 cases and
≈ 223 deaths (+17.0 % / +16.2 %)**. At the same time the laboratory throughput that
drove last week's *shortening* reversed: national samples analysed per day fell back
from 416.8 to **391.4 (−6.1 %)** — exactly the EW38 level — while positivity rose
12.24 % → **16.66 % (+4.42 pp)** and tests per confirmed case fell 8.17 → **6.00
(−26.5 %)**. The decisive new number is a **scissors**: validated suspected cases rose
354 → **448 per day (+26.6 %)** while samples analysed per day fell 6.1 %, so **samples
analysed per validated suspect fell 1.18 → 0.87 (−25.8 %)**. The front end is now
finding more than the confirmation pipeline is processing, and the epidemic has turned
**upward**, which biases naively-read delays short (Charniga et al. 2024). `m_cases` is
therefore **lengthened back to the EW38-informed level**; the death side, where the
EW39 swab-result queue kept draining, is held.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: `status: active`, `last_confirmed_case_date: 2026-10-02`; INSP SitRep N°141 (reporting day 2 Oct) records 66 new confirmed cases and 38 confirmed deaths, "active and sustained community transmission" in Ituri, North Kivu and Haut-Uélé, 64 of 167 health zones (38.3 %) in seven provinces |
| Uganda, France, Germany | **excluded** | Task scope is `country = DRC` only. Uganda carries `status: ended` (`last_confirmed_case_date: 2026-06-21`); other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative
  series, 2026-05-14 → **2026-10-02** (134 data rows). Last row **8 442 / 4 080**.
  The script asserts that this is the latest date carrying either cumulative column,
  i.e. **`anchor_date = 2026-10-02`**.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance. The upstream
  mirror is `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`).
  **The mirror is current to the anchor day this week** (`latest_date 2026-10-02`,
  `latest_value 8442`), where last week eleven of the preceding sixteen days had come
  from INSP fallback scrapes. The anchor day's INSP post is
  `https://insp.cd/sitrep-n141-mve-bdbv-01-10-2026/`, PDF
  `https://insp.cd/wp-content/uploads/2026/10/SitRep_MVEBDB_141_02_10_2026.pdf`
  (post slug dated 01-10, PDF and narrative both for the **reporting day 2 October**).
* `data/spread-summaries/spread_summary.json` `report_history` runs through
  `date_report 2026-10-03`, `file_name 2026-10-01_n141_INSP_report.pdf` — i.e. the
  newest report available at the cutoff carries the **reporting day Friday 2 October**.
  There is no report for 3, 4 or 5 October, so **EW40 is 5 of 7 days observed** (last
  week EW39 was 6 of 7), and the publication cadence has slipped by about a day.
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in
  place**: the publisher itself treats published reports as revisable.
* **The 2026-09-16 deaths cell has since been filled upstream** (it now carries 3 605,
  the value the 2026-09-29 run had to repair in memory from SitRep N°125). The repair
  is retained in the script as an idempotent guard and is a no-op this run.

### 2.2 The cohort week reconciles day by day on three independent axes

INSP SitReps N°137–N°141 (`spread_summary.json` entry 0) against the series:

| date | SitRep | cum. cases | Δcases | cum. deaths | Δdeaths | community + intra-CTE | samples | lab positives |
|---|---|---|---|---|---|---|---|---|
| Sun 27 Sep | N°136 | 8 116 | — | 3 924 | — | 18 + 5 | 270 | 49 |
| Mon 28 Sep | N°137 | 8 171 | 55 | 3 954 | 30 | 17 + 13 ✓ | 380 | **55 ✓** |
| Tue 29 Sep | N°138 | 8 224 | 53 | 3 982 | 28 | 22 + 6 ✓ | 328 | **53 ✓** |
| Wed 30 Sep | N°139 | 8 300 | 76 | 4 018 | 36 | 28 + 8 ✓ | 474 | **76 ✓** |
| Thu 1 Oct | N°140 | 8 376 | 76 | 4 042 | 24 | 19 + 5 ✓ | 452 | **76 ✓** |
| Fri 2 Oct | N°141 | 8 442 | 66 | 4 080 | 38 | 22 + 16 ✓ | 323 | **66 ✓** |
| **Mon–Fri** | | | **326** | | **156** | **108 + 48** | **1 957** | **326** |

`selfcheck_series()` asserts all three axes and all three pass:
(i) every day's **case increment equals that day's national laboratory positive
count** — all five days agree; (ii) every day's **death increment equals community
(post-mortem swab) + intra-treatment-centre deaths** — all five days agree;
(iii) the transcribed **province sample rows reproduce INSP's published national
sample total on every day** of 22 Sep – 2 Oct, with one documented exception (24 Sep
needs +1 for a Sud-Ubangi sample received but still being analysed).

**A visible queue at the anchor:** on 1 October a further **18 Bas-Uélé samples were
sent to the Isiro laboratory with the results pending**, so they sit outside that
day's analysed total (`context_summary` entry 161, `npi_summary` entry 5).

**No WHO cross-check is available this run.** The newest WHO external situation report
in the repo is **No. 19, data as of 20 September 2026** (7 733 / 3 732 — matching the
series exactly). Nothing covering EW39 or EW40 has been captured, so there is no
WHO/INSP reconciliation to perform.

### 2.3 Qualitative summaries used

`data/{context,spread,npi,pharma}-summaries/*.json`, `report_history` through INSP
N°141 (reporting day 2026-10-02). Entries relied on: `npi_summary` 4 (Ituri safe
burial / swabs), 5 (national daily samples analysed and positives by province), 13
(points of entry), 17, 24, 69, 70, 74, 107, 119, 143; `context_summary` 6, 7, 17
(unallocated deaths), 18 (contact follow-up), 19 (points of entry), 37, 63, 70, 74,
85 (Nizi suspension), 89, 94, 100, 101, 118 (key messages), 126, 134 (North Kivu alert
stream), 141 (community vs facility deaths), 150, 161, 162, 173, 176, 182, 186, 194,
195, 196, 209 (national alert cascade), 214, 215 (investigation → referral gap), 225,
237 (Ituri rings and burials), 242, 261; `spread_summary` 0 and 1 (daily SitRep
narrative, national and Ituri); `pharma_summary` 0, 2, 3, 66, 69, 71, 92, 93.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The anchor is a Friday: EW40 is 5 of 7 days observed

The completion convention uses the **mean Mon–Fri share of the nine completed
post-dump weeks EW31–EW39**, computed in the script, not typed in:

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | EW37 | EW38 | EW39 | **mean (sd)** |
|---|---|---|---|---|---|---|---|---|---|---|
| cases | .7630 | .7029 | .7219 | .7762 | .6996 | .7201 | .7465 | .7495 | .6684 | **.7276 (.0324)** |
| deaths | .6815 | .6875 | .7112 | .7550 | .6741 | .6667 | .7430 | .7477 | .6250 | **.6991 (.0411)** |

EW40 completed: cases 326 / 0.7276 = **448.1**; deaths 156 / 0.6991 = **223.2**.
At ±1 sd of the share this is **429 – 469 cases** and **211 – 237 deaths**.

**Leave-one-out back-test of the convention** (script output): errors +5.5, −3.8,
−0.9, +7.6, −4.3, −1.1, +2.9, +3.4, **−9.1 %** on cases and −2.8, −1.9, +2.0, +9.1,
−4.0, −5.2, +7.1, +7.9, **−11.8 %** on deaths. EW39 is the worst week because it was
exceptionally **back-loaded** (Saturday 26 Sep alone carried 78 cases, and the Sunday
share was 12.8 %). The convention is therefore a usable but noisy completion, and the
EW40 estimate carries that noise. **The published fractions do not depend on it** —
horizon 0 is defined as the report covering through Sunday 4 October either way; the
completion feeds only the implied-count arithmetic of §6.

Last week's Sunday-completion prediction for EW39 was 380.5 cases / 199.5 deaths
against **383 / 192 realised** — errors **−0.7 %** and **+3.9 %**.

### 3.2 Report-date weekly increments: the decline reversed

| week | days | Δcases | Δdeaths | documented batch event (c/d) |
|---|---|---|---|---|
| EW35 | 7 | 516 | 270 | 0 / 0 |
| EW36 | 7 | 586 | 276 | 0 / 0 |
| EW37 | 7 | 572 | 284 | 0 / 0 |
| EW38 | 7 | 475 | 222 | 0 / 0 |
| EW39 | 7 | 383 | 192 | 0 / 0 |
| **EW40** | **5** | **326** | **156** | **0 / 0** |

Like-for-like Mon–Fri: cases 256 → **326 (+27.3 %)**, deaths 120 → **156 (+30.0 %)**.
Completed weeks: cases 383 → **448.1 (+17.0 %)**, deaths 192 → **223.2 (+16.2 %)**.
Two-week geometric mean of the completed-week ratios: cases
√(0.806 × 1.170) = **0.971**, deaths √(0.865 × 1.162) = **1.003** — i.e. over a
fortnight the series is **flat**, not falling.

### 3.3 The laboratory contracted while positivity rose — and the suspects/tests scissors

Per-province INSP figures summed by the script (`npi_summary.json` entry 5), Mon–Fri
throughout so the weeks are like for like:

| | samples | /day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW38 (14–18 Sep) | 1 955 | 391.0 | 356 | 18.21 % | 5.49 |
| EW39 (21–25 Sep) | 2 084 | 416.8 | 255 | 12.24 % | **8.17** |
| **EW40 (28 Sep – 2 Oct)** | **1 957** | **391.4 (−6.1 %)** | **326** | **16.66 % (+4.42 pp)** | **6.00 (−26.5 %)** |

Province-stratified (samples/day, positivity):

| | EW39 | EW40 | move |
|---|---|---|---|
| **Ituri** (57.7 % of EW40's confirmations) | 227.2 / 13.29 % | **209.2 / 17.97 %** | −7.9 % throughput, **+4.68 pp** |
| **North Kivu** | 165.0 / 9.82 % | **150.4 / 15.43 %** | −8.8 % throughput, **+5.61 pp**; confirmations 81 → 116 (+43 %) |
| **Haut-Uélé** | 15.4 / 22.08 % | **17.4 / 19.54 %** | +13.0 % throughput, −2.54 pp (the one province that eased) |

The EW39 expansion on which last week's shortening rested therefore **lasted exactly
one week**: throughput is back at the EW38 level (391.4 against 391.0 samples/day).

**The scissors.** INSP's national alert cascade (`context_summary` entry 209; 23 and
27–29 Sep publish no national alert line, so the weeks are scored on their published
days):

| | alerts/day | verified | **validated/day** | investigated within 24 h | referral of validated (mean of published days) |
|---|---|---|---|---|---|
| EW39 (5 published days) | 2 169 | 90–98 % | **354** | 96.0 % | 53.0 % (pooled 52.2 %) |
| **EW40 (3 published days)** | **2 528** | **57.9 %, 99.6 %, 99.9 %** | **448 (+26.6 %)** | **99.0 %** | **50.3 % (pooled 50.2 %)** |

Validated suspected cases per day rose **+26.6 %** while samples analysed per day fell
**6.1 %**, so **samples analysed per validated suspect fell 1.18 → 0.87 (−25.8 %)**.
That is the clearest single delay signal of the week: more suspects are entering the
pipeline than it is testing, and the difference has to queue somewhere. Testing
capacity is not the binding constraint — WHO (data of 20 Sep) records 26 active
laboratories with a reported combined capacity of **more than 4 700 samples per day**,
so utilisation is 391.4 / 4 700 ≈ **8.3 %** — the constraint is in collection,
transport and result return, which is what this model's `m` represents.

**One-day verification collapse.** On 30 September INSP reports 2 688 alerts of which
only 1 556 (**57.9 %**) were verified — the lowest share of the series — leaving
**1 132 alerts unverified in a single day**; verification then swung to 99.6 % and
99.9 %. A one-day verification backlog is a direct delay generator even when it is
cleared, and the swing is also an argument for a wider `s`.

**Against that**, three things improved and are why `m_cases` is *not* lengthened past
its EW38-informed level: investigation of validated suspects within 24 h ran at 99.0,
100, 95.8, 100, 100 % (EW39 mean 96.0 %); verification ended the week near-perfect;
and the GitHub mirror is current to the anchor day.

### 3.4 What degraded: epicentre field capacity, contacts, and reporting completeness

* **Contact follow-up** (`context_summary` 18): EW40 Mon–Fri 82.0, 78.7, 80.6, 81.3,
  **73.1 %**, mean **79.1 %** against EW39's 80.6 %, ending at the week's low with
  **North Kivu at 60.2 %** (8 793 of 14 595) — almost two in five contacts unseen in
  the province with the highest case fatality and the fastest-growing case count.
* **Insecurity and industrial action in the epicentre**: infection-prevention and
  safe-burial activities **suspended at Nizi (Ituri) on 28 September because of
  insecurity** (`context_summary` 85); ring opening in Ituri fell to 53.8 % on
  2 October, INSP attributing it to want of teams at Komanda, Mangala and Mandima and
  to a **strike of the teams at Bunia** (`context_summary` 74 / 237); safe-burial teams
  **without means of transport at Kilo, Nia-Nia, Mandima, Damas and Fataki** and **no
  infection-prevention kit supplied anywhere in Ituri** on 2 October (`npi_summary` 4,
  `context_summary` 7).
* **Reporting completeness of the SitRep itself** (`context_summary` 194): on
  2 October the **security pillar's section carries its heading with no activity at
  all**, only four of Haut-Uélé's seven health zones reported infection prevention,
  only two of seven provincial health divisions reported safeguarding, and **Ituri's
  community-engagement completeness covered nine of its 28 affected health zones
  (32.1 %)**. South Kivu transmitted **no alert data at all** for 2 October
  (`context_summary` 121); Haut-Uélé's whole alert table was **zeros on 29 September**
  (`context_summary` 150).
* **North Kivu's alert stream stayed erratic** (`context_summary` 134): 1 005 alerts on
  28 Sep, 459 on 29 Sep, 1 281 on 30 Sep, 1 080 on 1 Oct; community-alert notification
  39.8 %, 42.6 %, 39.4 % of the 650 expected, then **71.7 %** on 2 October.
* **Point-of-entry reporting completeness** 93.9 % nationally on 2 October with
  **North Kivu at 81.0 %**, its weakest, against 95.0 % on 27 September
  (`context_summary` 19).
* **Alimbongo (North Kivu) became the 64th affected health zone on 2 October with
  4 confirmed cases including 2 deaths already** — a zone that appears with a cluster
  rather than an index case is a zone that was transmitting before it was detected.

### 3.5 Deaths: the EW38/39 swab queue kept draining, and the rise is North Kivu's

| | community deaths (post-mortem swab) | intra-CTE | community share |
|---|---|---|---|
| EW38 (full week) | 114 | 75 | 60.3 % |
| EW39 (full week) | 123 | 69 | 64.1 % |
| EW39 Mon–Fri | 71 | 49 | 59.2 % |
| **EW40 Mon–Fri** | **108 (+52.1 %)** | **48 (−2.0 %)** | **69.2 %** |

Confirmed community deaths rose **52.1 %** Mon-on-Mon while the Ituri front end
**fell**: Ituri safe-burial alerts 90.2/day (four published EW39 days) → **80.2/day
(−11.1 %)** and its swab coverage of those alerts 71.2 % → **67.1 % (−4.1 pp)**, with
**27 bodies unswabbed on 1 October** attributed to want of inputs and teams at Mandima
or to family refusals (`npi_summary` 4, `context_summary` 63/237). The extra community
deaths are therefore **not Ituri's**: Ituri supplied only 5 of the 22 community deaths
of 2 October and 15 of the day's 38 confirmed deaths, while **North Kivu swabbed 94 of
96 burial alerts (97.9 %)** across its two published days (43/45 on 30 Sep, 51/51 on
2 Oct). The death-ascertainment channel is **bifurcating**: near-complete and fast in
North Kivu, degraded and slow in the Ituri epicentre. That is why `m_com` is lengthened
only at the top of its range rather than shifted.

The intra-CTE return path is roughly stable but strained in North Kivu: the province's
bed occupancy spiked to 70.3 % (28 Sep) and 72.3 % (30 Sep) before returning to 63.0 %,
about **29 % of its inpatients are still cared for outside standards-compliant
structures**, and INSP's key messages repeat the call to increase North Kivu's
treatment- and transit-centre capacity on **every day of the week**
(`pharma_summary` 3, `context_summary` 118). Ituri's occupancy held at 36.3–39.2 % of
1 015 beds with admissions up (93, 83, 90, 100, 74).

**Ituri's attribution backlog re-surfaced and has grown.** The block of confirmed
deaths "still to be allocated by health zone" was last published on 8 September at 408;
SitRep N°141 publishes it again on **2 October at 493** (`spread_summary` entry 1) —
**+85 over 24 days**, about 22 % of the province's confirmed deaths in that period.
This is a within-province attribution backlog rather than a national-count backlog, but
it is direct evidence that death consolidation runs behind.

### 3.6 The batch channel is dry for an eleventh week — lumpiness fell on deaths

No entry anywhere in `context_summary.json`, `spread_summary.json`, `npi_summary.json`
or `pharma_summary.json` dated 27 September – 4 October 2026 mentions a retrospective
case, a retrospective death, a provincial database harmonisation of **case or death
counts**, a reclassification or a backlog (searched for
`retrospectiv|harmonis|harmoniz|reclassif|backlog|arriér|rattrapage` co-occurring with
a date in that window: the only hits are **vaccination**-data harmonisations in Ituri
on 26–27 September, which do not touch case or death counts). The last documented
case/death batch events remain **19 Aug** (Tshopo +1 retrospective case) and **22 Aug**
(Haut-Uélé +1 after data correction); the last **full provincial harmonisation was
22 July**, now **72 days** before the anchor against an observed cadence of 17–19 days.

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the
running median of the previous three data points"; the excess is an *upper bound* on
the day's batch content) — computed by the script, with 25–27 Sep as lead-in:

| | daily excesses | bound |
|---|---|---|
| cases EW39 (Mon–Sat) | 0, 0, 23, 9, 0, 22 | 54 / 334 = **0.162** |
| **cases EW40 (Mon–Fri)** | **6, 0, 23, 21, 0** | **50 / 326 = 0.153** |
| deaths EW39 (Mon–Sat) | 0, 0, 0, 14, 0, 29 | 43 / 169 = **0.254** |
| **deaths EW40 (Mon–Fri)** | **7, 0, 8, 0, 10** | **25 / 156 = 0.160** |

The case bound is essentially unchanged; the **death bound fell by more than a third**,
which is what the end of a one-off consolidation (the 26 September Mandima day) looks
like. `q_cases` is therefore held and `q_deaths` trimmed, both to prior means well
below their bounds (0.100 vs 0.153; 0.123 vs 0.160).

**Why the dry weeks do not mean "no backfill".** The published series is a
**report-date cumulative** that is never revised backwards: a late report for an EW40
occurrence appears inside the *report-date increment of a later week*, never as a
visible revision to EW40. `q` captures only the *additional*, lumpy harmonisation
route. The routine delay — which carries ~90 % of the mass — is invisible in this
series by construction, which is why the delay distribution must be specified from
pipeline evidence and external benchmarks rather than read off a reporting triangle.

### 3.7 What the permitted evidence does **not** let me assess

* **No reporting triangle, so no measured delay distribution.** There is no public
  onset-by-delay matrix for this outbreak and no published onset-date curve. The delay
  PMF is *specified*, not *estimated*. This is the dominant uncertainty.
* **No turnaround-time series.** WHO names turnaround-time data capture as a priority
  but publishes no turnaround distribution.
* **No onset-to-report gap.** Neither INSP nor WHO publishes the interval between
  symptom onset and confirmation, so §3.3's testing-intensity ratios and the
  suspects/tests scissors are *proxies* for the delay, not measurements of it.
* **Two days of the cohort week are unobserved** (Sat 3 and Sun 4 October) and three
  days of national alert data are missing (23, 27–29 Sep), so EW39 and EW40 alert
  cascades are compared on five and three published days respectively.
* **Ituri's community-engagement and Haut-Uélé's infection-prevention reporting cover
  only about a third and four sevenths of their units**, and the security pillar
  published nothing at all on 2 October, so the field-capacity degradation is measured
  on a partial denominator.
* **Security and access are described qualitatively** (Nizi suspension, Bunia strike,
  escorted burials at Beni/Katwa, the forced attempt on a body at the Beni morgue) and
  never quantified, so their contribution to the delay tail cannot be separated out.
* **No WHO external situation report covering EW39 or EW40** is in the repo, so there
  is no independent weekly reconciliation this run.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset) week and columns by reporting delay; the delay distribution is applied
to the right-truncated most recent row (§8 refs 1–3, 7). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is
specified *parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b)
published EVD and nowcasting benchmarks (§8), then propagated by Monte Carlo over
parameter uncertainty.

**Denominator.** Fractions are **conditional on the cohort member eventually being
reported as confirmed**; never-reported cases and deaths are outside this task.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 28 Sep … 6 =
Sun 4 Oct, uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW40's own report iff `j + D <= 6` (the report covering through Sun 4 Oct);
present by the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every
draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and
because `s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile
level**. Each probability is evaluated analytically
(`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only Monte Carlo noise is over
parameters: 200 000 replicates, seed 20261006.

**Published medians.** The median of a difference is not the difference of medians, so
the `still_unreported` rows are shifted bodily by the (few-thousandths) offset between
their raw Monte Carlo median and `u0 − Σ l`, which makes the identities exact **at
published 3-dp precision** while preserving the Monte Carlo interval widths. The shifts
this run are +0.0018, +0.0065, +0.0071, +0.0068 (cases) and −0.0001, +0.0006, +0.0011,
+0.0014 (deaths); the raw Monte Carlo medians of the case `still` rows are therefore
0.408, 0.234, 0.152, **0.105** against the published 0.410, 0.240, 0.159, **0.112**.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h | (diagnostic p_perm) |
|---|---|---|---|---|---|
| **DRC cases** | U(5.0, 8.4) | U(0.76, 1.18) | U(0.040, 0.160) | U(48, 72) | U(0.15, 0.39) |
| **DRC deaths — community** | U(8.0, 12.6) | U(0.90, 1.28) | U(0.060, 0.185) | U(48, 72) | U(0.12, 0.33) |
| **DRC deaths — intra-CTE** | U(6.0, 8.8) | U(0.55, 0.88) | (same) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.58, 0.74) | | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to
its appearance nationally).

### 4.2 Every judgement call, and what it rests on

| parameter | 2026-09-29 | **2026-10-06** | basis |
|---|---|---|---|
| cases `m` | U(4.6, 7.8) | **U(5.0, 8.4)** | The EW39 laboratory expansion that justified last week's shortening **lasted one week**: throughput 416.8 → 391.4/day, back at the EW38 level, positivity +4.42 pp, tests per confirmed case 8.17 → 6.00. The decisive addition is the **scissors**: validated suspects +26.6 %/day against samples −6.1 %/day, so samples per validated suspect fell 1.18 → 0.87. The epidemic has turned **upward** (+17 % completed-week), which biases naively-read delays short (Charniga et al.). Epicentre field capacity degraded (Nizi suspended for insecurity 28 Sep; Bunia team strike 2 Oct; no IPC kits; burial teams without transport in five health zones). **Returned to just under the EW38-informed range U(5.0, 8.6)** used on 2026-09-22, *not* beyond it, because verification and investigation ended the week at ~100 % and the data mirror is current |
| cases `s` | U(0.74, 1.16) | **U(0.76, 1.18)** | Only a modest widening — the within-week lumpiness bound did **not** rise (0.162 → 0.153). It is widened at all because between-province heterogeneity did: North Kivu drew level with Ituri (33 vs 28 confirmations on 2 Oct), Bas-Uélé's samples queue at an out-of-province laboratory, Tshopo is in a "lull", and national alert verification swung 57.9 % → 99.9 % in one day. **The lengthening of this run is carried by `m`, not by dispersion** |
| cases `q` | U(0.040, 0.165) | **U(0.040, 0.160)** | Eleventh dry week on documented case/death batch events; running-median bound 0.162 → 0.153, so the range is nudged down with it. Prior mean 0.100 stays well below the bound. Held up rather than cut further because the full provincial harmonisation is now **72 days** overdue |
| deaths `m_com` | U(7.9, 12.4) | **U(8.0, 12.6)** | Two opposing forces, netting to a slight lengthening of the top. Draining: confirmed community deaths +52.1 % against a *falling* Ituri front end, North Kivu swabbing 94 of 96 burial alerts (97.9 %), the death lumpiness bound down 0.254 → 0.160. Degrading: Ituri's swab coverage 71.2 → 67.1 % with 27 bodies unswabbed on 1 Oct, burial teams without transport at Kilo, Nia-Nia, Mandima, Damas and Fataki, and the province's unallocated-death block **408 (8 Sep) → 493 (2 Oct)** |
| deaths `s_com` | U(0.92, 1.30) | **U(0.90, 1.28)** | Trimmed with the death-side running-median bound (0.254 → 0.160): the 26 September Mandima consolidation was a one-off and did not repeat |
| deaths `m_cte` | U(6.0, 8.6) | **U(6.0, 8.8)** | Intra-CTE deaths flat (49 → 48), but North Kivu's occupancy spiked to 70.3 % / 72.3 %, ~29 % of its inpatients are still outside standards-compliant structures, and INSP repeated the call to increase its CTE/CT capacity on every day of the week. Top of the range widened only |
| deaths `w_com` | U(0.56, 0.72) | **U(0.58, 0.74)** | Observed community share 0.603 (EW38) → 0.641 (EW39 full week) → **0.692** (EW40 Mon–Fri); WHO (14–20 Sep) 61.3 % |
| deaths `q` | U(0.075, 0.225) | **U(0.060, 0.185)** | Running-median bound fell 0.254 → **0.160**; prior mean 0.123 sits below it. Still above `q_cases` because the one observed full harmonisation (22 Jul) moved deaths +22.8 % against cases +14.5 %, and Ituri's unallocated-death block is still growing |
| `b_h` | U(46, 66) | **U(48, 72)** | The lower end still brackets van de Kassteele et al.'s D ≈ 42 d reference (≈99 % complete in ~6 weeks in a *strong* European system); the upper end tracks the **72 days** now elapsed since the last full provincial harmonisation |
| `p_perm` (diagnostic only) | cases U(0.13, 0.36), deaths U(0.11, 0.31) | **cases U(0.15, 0.39), deaths U(0.12, 0.33)** | Raised on both metrics: tests per confirmed case −26.5 %, contact follow-up ending at 73.1 % with North Kivu at 60.2 %, Ituri community-engagement completeness 32.1 %, South Kivu transmitting no alert data, and Africa CDC naming five health zones where its teams can no longer strengthen surveillance (§8 ref 11). **Not part of the published fractions** |
| `G` (implied counts only) | [0.72, 0.98], central 0.84 | **[0.88, 1.30], central 1.06** | Last run's interval was contradicted: the realised completed-week ratios are **1.170** (cases) and **1.162** (deaths), above its whole support. Re-centred between the last step (1.17) and the two-week geometric mean (0.97), and widened because the EW40 completion rests on 5 of 7 days |

### 4.3 The dynamical-bias correction now points the other way

Charniga et al. 2024 (§8 ref 4): "**during the increasing phase of an epidemic, patients
with short delays are overrepresented … leading to underestimation of delay
intervals**", while "when the epidemic is decreasing, patients with long delays are
overrepresented … leading to the overestimation of delay intervals".

For the last two runs the series was falling and the correction argued for *shortening*.
EW40's report-date flow rose ~17 %, so the sign **flips**: a naive read of recently
observed delays is now biased **short**, which supports the lengthening of `m_cases`.

**The confounder is disclosed and cuts the other way from last week's.** Last week the
decline mechanically inflated tests per confirmed case; this week the *rise*
mechanically deflates it — with more true infections, constant testing effort yields
fewer tests per confirmed case. Part of the 8.17 → 6.00 fall is therefore the epidemic,
not the pipeline. That is precisely why `m_cases` is returned to the EW38-informed level
and **not** pushed beyond it, and why the scissors (validated suspects per day, which is
a *count of effort* rather than a ratio to cases) is given more weight than the ratio.

### 4.4 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-09-29 run |
|---|---|---|---|
| DRC cases | **10.88 d** | **13.09 d** | 9.87 / 12.04 |
| DRC deaths | **15.75 d** | **17.86 d** | 15.60 / 17.91 |

The **routine case mean rose 10.2 %** (9.87 → 10.88 d) — that is the pipeline
congesting. The death side is essentially unchanged (15.60 → 15.75 d routine; the
mixture mean actually falls slightly, 17.91 → 17.86 d, because `q_deaths` was trimmed).

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days
(95 % CI 11.3–11.9)** with SD falling 8.5 → 6.0 days (§8 ref 5). **This run's DRC-case
mixture mean of 13.09 d sits ~10 % above that upper CI** — a larger excess than the
~1 % of the last run, and a deliberate, disclosed one: a response with a 72-day-overdue
harmonisation, a one-day loss of 1 132 unverified alerts, a striking epicentre team and
0.87 samples analysed per validated suspect is not the 2018–19 North Kivu pipeline. The
DRC-death mixture mean of 17.86 d sits well above it, as it should: death ascertainment
runs through swab, burial team, laboratory and consolidation.

An independent external cross-check, at a different vintage and for a different
quantity: epiforecasts.io's public nowcast of this outbreak (§8 ref 10) uses an
**onset-to-report delay with prior mean ≈ 4 days** and an **onset-to-death delay with
implied mean ≈ 13 days**. Report-as-confirmed sits downstream of first report
(collection, testing, result return, consolidation), so a routine case mean of 10.9 d
and a death mean of 15.8 d are consistent with those anchors. **That page is unchanged
since the last run — still data as of 6 September 2026, last updated 9 September — so
it is now a month behind this anchor, and no current-outbreak count is taken from it.**

### 4.5 Sensitivity (median `u0` / `s4`, one block at a time, paired random stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.810** | **0.105** |
| cases `m` held at 2026-09-29's U(4.6, 7.8) | **0.793 (−0.017)** | 0.098 (−0.008) |
| cases `m` at 2026-09-22's U(5.0, 8.6) | 0.813 (+0.003) | 0.107 (+0.002) |
| cases `s` held at U(0.74, 1.16) | 0.813 (+0.002) | 0.102 (−0.003) |
| cases `s` widened to U(0.78, 1.22) | 0.807 (−0.004) | 0.110 (+0.005) |
| cases `q` held at U(0.040, 0.165) | 0.811 (+0.001) | 0.106 (+0.001) |
| `b_h` at U(42, 48) (van de Kassteele-like) | 0.810 (0.000) | **0.087 (−0.018)** |
| `b_h` at U(62, 80) (longer overdue) | 0.810 (0.000) | 0.114 (+0.009) |
| **baseline (DRC deaths)** | **0.875** | **0.163** |
| deaths `m_com` held at U(7.9, 12.4) | 0.874 (−0.001) | 0.161 (−0.002) |
| deaths `m_cte` held at U(6.0, 8.6) | 0.875 (−0.001) | 0.162 (−0.000) |
| deaths `q` held at U(0.075, 0.225) | 0.879 (+0.004) | **0.174 (+0.012)** |
| deaths `w_com` held at U(0.56, 0.72) | 0.875 (−0.000) | 0.160 (−0.002) |
| deaths `b_h` at U(62, 80) | 0.875 (0.000) | 0.173 (+0.011) |

(Sensitivity baselines are recomputed on a 60 000-draw paired stream and so differ from
the published medians by ≤ 0.007 — Monte Carlo noise plus the median-coherence shift of
§4.)

Read: **`unreported_this_week` on cases is robust to everything except `m`.** Reverting
`m_cases` alone to last week's range moves `u0` by −0.017 against a published
week-on-week move of +0.015 — i.e. **this week's headline change *is* the
delay-lengthening judgement and essentially nothing else.** The four-week residual `s4`
is driven by the **tail** parameters `b_h` and `q`, which is the expected ordering once
the never-reported are excluded from the denominator.

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as
confirmed** (18 rows in `forecasts/future_underreporting/2026-10-06_full.csv`).

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.811** (0.747 – 0.866) | 0.401 | 0.170 | 0.081 | 0.047 | **0.112** (0.064 – 0.165) |
| **deaths** | **0.875** (0.842 – 0.907) | 0.358 | 0.193 | 0.099 | 0.061 | **0.164** (0.117 – 0.211) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual after +4 |
|---|---|---|---|---|
| cases | **49.4 %** | 70.3 % | **86.1 %** | 0.112 |
| deaths | **40.9 %** | 62.9 % | **81.1 %** | 0.164 |

**Reading the numbers.** About **81 % of epi week 40's eventually-reported cases** and
**88 % of its eventually-reported deaths** will not be in the report covering that week
— the mechanical consequence of a median routine delay of ~6.7 days against occurrence
days spread across the week (a Monday case must clear the pipeline in ≤ 6 days; a Sunday
case in ≤ 0). This is **recoverable**: for cases **49 % of the gap closes within one
week** and **86 % within four**, leaving just over a tenth of the cohort arriving later
than four weeks. Deaths start slower (40.9 % in +1) and stay slower throughout (81.1 %
within +4, residual 0.164), because death ascertainment runs through the post-mortem
swab → burial team → laboratory → consolidation chain, which in the epicentre is
currently short of teams, transport and supplies.

The case profile is **front-loaded but less steeply than last week** (0.401, 0.170,
0.081, 0.047 against 0.414, 0.165, 0.076, 0.043), with a heavier residual (0.112 against
0.098) — a 1–2-week laboratory catch-up that is a little slower and a tail that is a
little longer, which is what the congestion evidence of §3.3 implies. The death profile
is **flatter and longer-tailed** (0.358, 0.193, 0.099, 0.061 with a 0.164 residual), the
two-component model doing its job: the intra-CTE share (~31 % of deaths this week)
reports fast from inside the system, while the community share — now 69 % — drags.

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence
weeks. Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`, with `R_W` the Sunday-completed
EW40 report-date total (**448.1 cases, 223.2 deaths**, §3.1).

| | G = 0.88 | **G = 1.06** | G = 1.30 |
|---|---|---|---|
| cases: eventually-reported EW40 cohort | 348 | **495** | 661 |
| — in EW40's own report | 66 | **94** | 125 |
| — arriving late, +1…+4 | 243 | **346** | 462 |
| — arriving later than +4 | 39 | **55** | 74 |
| deaths: eventually-reported EW40 cohort | 164 | **252** | 361 |
| — in EW40's own report | 20 | **31** | 45 |
| — arriving late, +1…+4 | 117 | **179** | 256 |
| — arriving later than +4 | 27 | **41** | 59 |
| **implied cohort CFR** | 47.2 % | **51.0 %** | 54.5 % |

The implied cohort case-fatality of **51.0 %** at the central `G` sits 2.7 pp above the
series' crude cumulative CFR of **48.3 %** (4 080 / 8 442) — a looser coherence check
than last week's 1.1 pp, and in the direction one expects when the death delay is longer
than the case delay and the cohort is growing. At the low `G` the two agree to 1.1 pp.
Neither was tuned.

---

## 7. Comparison with the 2026-09-29 forecast, and what changed

What can be checked against what has since been observed (the series is report-date
only, so an occurrence cohort can never be seen filling in directly):

1. **Its Sunday-completion convention was accurate again**: 380.5 predicted against
   **383 realised** on cases (−0.7 %) and 199.5 against **192** on deaths (+3.9 %). The
   convention is retained, re-fitted to a Mon–Fri anchor.
2. **Its central judgement — that the EW39 delay had *shortened* — now looks like an
   over-reaction to one week of laboratory expansion**, the mirror image of the
   criticism it itself made of the 2026-09-22 run. The expansion reversed in a single
   week (throughput 416.8 → 391.4/day, back to the EW38 level) and the suspects/tests
   scissors opened. `m_cases` is returned to the EW38-informed level, which is the
   **entire** week-on-week change in the case headline (§4.5). *Lesson applied:* the
   evidence base is one week of a volatile indicator, so the move is deliberately back
   to a level already used, not past it.
3. **Its growth interval was wrong-footed, for the second week running and in the
   opposite direction.** It set `G ∈ [0.72, 0.98]`, central 0.84, after the previous run
   had been too high. The realised completed-week ratios are **1.170 (cases)** and
   **1.162 (deaths)** — above its entire support. `G` is re-centred to [0.88, 1.30],
   central 1.06, and **widened**: two consecutive misses in opposite directions are
   evidence that this quantity is not predictable at this horizon, not that the centre
   needs another nudge.
4. **Its death-side diagnosis was right and has been confirmed.** It read EW39's
   community-death recovery as a swab-result queue draining and shortened `m_com` only
   half way back. EW40 shows the drainage continuing (community deaths +52.1 % against a
   *falling* Ituri burial front end) **and** shows where it is coming from — North Kivu,
   which swabs 97.9 % of its burial alerts — while Ituri degrades. The two-component
   death model is retained and `m_com` barely moves.
5. **Its `q_deaths` increase was wrong-footed.** It raised `q_deaths` to U(0.075, 0.225)
   on a running-median bound that had tripled to 0.254; the bound then fell to 0.160,
   confirming that the 26 September Mandima day was a one-off consolidation.
   `q_deaths` is trimmed to U(0.060, 0.185).
6. **Its `q_cases` increase was roughly right**: the case bound stayed high (0.162 →
   0.153). `q_cases` is held.
7. **Its data-quality repair is now obsolete** — the upstream mirror has filled the
   2026-09-16 deaths cell with the value the run had derived (3 605). The repair is kept
   as an idempotent guard.

**Change versus 2026-09-29, on both bases:**

| | published `u0` | published `s4` | diagnostic (old true-cohort) `u0` / `s4` |
|---|---|---|---|
| cases | 0.796 → **0.811** (+0.015) | 0.098 → **0.112** (+0.014) | 0.846 → **0.862** / 0.316 → **0.348** |
| deaths | 0.875 → **0.875** (0.000) | 0.170 → **0.164** (−0.006) | 0.902 → **0.904** / 0.342 → **0.352** |

**Completeness deteriorated this week on cases and was flat on deaths, and the
deterioration sits in the routine delay rather than in the batch channel** — which, on
deaths, actually improved. The confirmation pipeline is now processing fewer samples per
validated suspect than at any point in the three weeks compared here, while the epidemic
has turned upward and the epicentre's field teams are short of staff, transport and
supplies.

---

## 8. Methodological, benchmark and qualitative-context sources (web)

**No current-outbreak count is taken from the web.** Accessed / re-verified
**2026-10-06** unless noted; all are published at or before the 2026-10-06T00:00Z
cutoff.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>. Reverse-time-hazard nowcasting
   on right-truncated triangular matrices; surges handled by "replacing the last data
   point … as the running median of the previous three data points" — the rule applied
   in §3.6. (Carried forward from the 2026-09-29 run, where it was verified directly.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in
   epidemiological data", *Wellcome Open Research* 2026;10:614,
   doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in
   wide format; right truncation means "recent events are systematically
   under-represented".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization
   incidences in Germany", *PLOS Comput Biol* 19(8):e1011394 (2023),
   doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   Same-day values covered **50–60 %** of ultimately reported hospitalizations, **~85 %
   were reached after 14 days**, and "even after 70 days, there were upward corrections
   of more than 3 %" — the empirical shape behind this model's front-loaded case profile
   and its non-trivial >+4-week residual. Its finding that prediction intervals "were
   also too narrow for almost all methods", partly because chosen maximum delays "may
   have been too low", is the direct justification for the wide priors here and for
   drawing `b_h` rather than fixing it.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological
   delay distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520
   (2024), doi:10.1371/journal.pcbi.1012520** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>. **Load-bearing (§4.3):**
   "during the increasing phase of an epidemic, patients with short delays are
   overrepresented … leading to underestimation of delay intervals", and conversely for
   a decreasing epidemic.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu,
   DRC from 2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/>. **Mean reporting delay 11.6 days (95 %
   CI 11.3–11.9)**, SD changing 8.5 → 6.0 days; nowcasts failed "when the reported
   incidence abruptly changed over time" — a caution that applies directly to a week in
   which the report-date flow turned up 17 %. **The sole external anchor for the level
   of `m`.** (Publisher page and PubMed record refuse automated fetch; cited from
   indexed search, as in previous runs.)
6. **"Assessing reporting delays and the effective reproduction number: The Ebola
   epidemic in DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to
   automated fetch; cited from indexed search). Mean reporting delay declined **81.1 %,
   from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in
   September 2018** — the basis for a long but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>. "**The uncertainty in the
   reporting delay is greatest in the most recently reported (last observed) weekly
   incidence data point; thus, we exclude the last weekly incidence data point**" — the
   quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New
   Symptomatic Cases During Infectious Disease Outbreaks Using Constrained P-spline
   Smoothing", *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. ~99 % of cases reported within
   roughly six weeks (D ≈ 42 d) in a strong European surveillance system — the lower
   reference point for the drawn `b_h` range.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak
   in Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
   occurrence-date nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus
    outbreak"** — <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (fetched
    2026-10-06; page data still current only to **6 September 2026**, last updated
    9 September 2026 — **unchanged since the last run and now a month behind this
    anchor**). Used **only** as an external sanity check on the *level* of the delay
    components (§4.4): an onset-to-report delay with prior mean ≈ 4 days (from a
    Bayesian reanalysis of the 2012 Isiro outbreak) and an onset-to-death delay with
    implied mean ≈ 13 days, plus its own statement that "the most recent weeks rest on
    fewer streams than earlier ones". **No current-outbreak count, case, death or date
    is taken from this page.**
11. **Health Policy Watch, "Conflict May Explain Drop In Ebola Cases, As Amnesty
    Documents M23 'Abuses' In DRC", published 1 October 2026** —
    <https://healthpolicy-watch.news/conflict-may-explain-drop-in-ebola-cases-as-amnesty-documents-m23-abuses-in-drc/>
    (fetched 2026-10-06). **Public qualitative response/access context only.** Africa
    CDC's emergencies head is quoted that "community resistance" in **Katwa, Beni,
    Butembo (North Kivu), Nizi and Nia-Nia (Ituri)** is hampering surveillance and that
    the fall in reported cases may reflect reduced surveillance capacity rather than
    control; ongoing AFC/M23 fighting in North Kivu; a politician promoting Ebola
    prevention killed at Butembo on 29 September; an armed attack on a health checkpoint
    at Beni on 28 September. This corroborates — and is corroborated by — the in-repo
    record of the Nizi suspension (28 Sep), the escorted burials at Beni and Katwa and
    the forced attempt on a body at the Beni morgue (1 Oct).
12. **CIDRAP, "DR Congo Ebola cases grow, deaths top 4,000 as officials struggle to
    ascertain numbers, trends"** —
    <https://www.cidrap.umn.edu/ebola/dr-congo-ebola-cases-grow-deaths-top-4000-officials-struggle-ascertain-numbers-trends>
    (fetched 2026-10-06; refers to data of 29–30 September 2026). **Qualitative context
    only.** Its statement that national contact follow-up "reached 78.7 % but represents
    only 23 % of expected contact volume" reconciles with the in-repo 78.7 % for
    29 September and adds the *expected-volume* denominator, which INSP does not
    publish nationally. **Disagreement with the in-repo series, recorded:** it quotes
    "**278 confirmed infections in the week ending late September**" alongside "**192
    weekly deaths**". The deaths figure matches the in-repo EW39 report-date increment
    exactly (3 924 − 3 732 = 192), but **the case figure does not**: the in-repo EW39
    report-date increment is **383**, and 278 is instead the five-day span 8 224 − 7 946
    (25–29 September). The two external weekly figures cannot be reconciled on a single
    window. **The in-repo series is the reference and nothing from these pages enters
    any count used here.**
13. **CDC MMWR, "Notes from the Field: Characteristics and Monitoring of the 2026
    Outbreak of Ebola Disease Caused by Bundibugyo Virus — DRC, August 2026"** —
    <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm> (fetched 2026-10-06; covers
    31 July – 21 August 2026). **Surveillance-performance context only**, used to
    confirm that indicator staleness in the national situation reports is a documented,
    recurring feature (it records response indicators "last reported August 5, 2026" and
    contact-tracing percentages "last reported July 12, 2026"), which is the behaviour
    the `q` channel and the wide `b_h` are meant to absorb. No count is taken from it.

Every DRC count, date, laboratory throughput, alert, point-of-entry, swab, burial, bed
and occupancy figure in §2, §3 and §6 comes from `data/processed/` and
`data/*-summaries/` as cited inline. Laboratory figures are used only as
**population-level surveillance throughput** (samples analysed, positives, positivity);
no laboratory, sampling, diagnostic, clinical or treatment method enters this forecast,
and portions of the sources carrying such material were not used.

---

## 9. Main uncertainties

1. **No public reporting triangle.** DRC publishes report-date cumulative counts, not
   onset-by-delay matrices. The delay distribution is *specified* from pipeline evidence
   and external benchmarks, not *estimated*. This is the dominant uncertainty and the
   reason the priors are wide. The only internal check available — the dry-week evidence
   and the running-median bounds — constrains the batch channel `q`, which carries ~10 %
   of the mass.
2. **The central judgement of this run is not identified by the data.** The +27 %
   like-for-like rise in reported cases is *some* mixture of a true resurgence and a
   release of earlier-week work, and the split is inferred, not measured. The
   sensitivity table shows that reverting `m_cases` alone moves `u0` from 0.811 to
   0.793 — **the entire week-on-week change in the headline is this one judgement.**
   The suspects/tests scissors is strong evidence for a congesting pipeline, but it is
   not decisive.
3. **The indicators that drive `m` are week-to-week volatile.** Throughput moved
   −26 %, +7 %, −6 % and tests per confirmed case 5.49, 8.17, 6.00 over three Mon–Fri
   windows, and the delay judgement has now moved down and back up within a fortnight.
   The honest reading is that the week-to-week component of `m` is close to noise and
   the level is set by the structural evidence (overdue harmonisation, ~50 % referral of
   investigated suspects, degraded epicentre field capacity), which has not improved.
4. **The deterioration in tests per confirmed case is partly an artefact of the rise.**
   With more true infections, constant testing effort yields fewer tests per confirmed
   case. This confounder is the explicit reason `m` is returned to, rather than pushed
   beyond, the EW38-informed level (§4.3), and it is handled by judgement, not by a
   formal adjustment.
5. **The cohort week is only 5/7 observed and the publication cadence slipped.** EW40's
   completion rests on a convention whose worst back-test error (−9.1 % / −11.8 %) was
   on the immediately preceding week. The published fractions do not depend on it, but
   the implied counts of §6 and the characterisation of the week do.
6. **Geographic bifurcation is averaged away.** The delay model is national, but North
   Kivu (fast burial swabbing, collapsing contact follow-up, insecurity, the fastest
   case growth) and Ituri (degraded burial logistics, a striking Bunia team, a growing
   unallocated-death block) are now pulling in different directions. A two-province
   model is not supportable from the published data, so the national mixture carries
   that heterogeneity only inside `s` and `s_com`.
