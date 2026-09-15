# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-09-15 · **current_week_ending** 2026-09-13 (epi week 37, Mon 7 Sep – Sun 13 Sep 2026)
**anchor_date** DRC **2026-09-12** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-09-15_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-09-15_nowcast_delay_model.py` (numpy seed 20260915)
**Prior runs compared against** `forecasts/future_underreporting/2026-09-08_full.csv`,
`2026-09-01_full.csv`, `2026-08-25_full.csv` … `2026-07-28_full.csv` and
`reasoning/2026-09-08_future-underreporting-full.md` (used as a **prior, not copied**)

This estimates **recoverable reporting delay (backfill)**: of the cases and deaths that truly
occurred in epi week 37 (7–13 Sep 2026), what share was missing from that week's report, and
what share arrives as **late reports** in each of the following four weeks. It is **not** a
four-week count forecast, and it is **distinct from the permanent undercount** (cases and
deaths never captured at all), which is estimated separately in `forecasts/underreporting/`.
The only bridge between the two is `still_unreported_fraction` at horizon `+4` — the residual
expected still to be missing after four weeks, of which the permanent undercount is a subset.

**The structural news of this run is threefold.** (1) The batch/harmonisation channel is now
dry for an **eighth consecutive week** and literally empty for a **third**: INSP situation
reports N°116–N°121 record no retrospective case, no retrospective death, no provincial
harmonisation and no reclassification, and the Nowcast-It running-median upper bound on the
batch share fell on both metrics — cases 0.068 → 0.051, deaths 0.163 → 0.040. (2) The **death
ascertainment mix shifted materially**: the community (post-mortem-swab) share of confirmed
deaths fell from 76.0 % to 68.3 % while intra-treatment-centre deaths rose 46.3 % (54 → 79),
and Ituri's swab coverage of death alerts rose from 58.6 % to 66.9 %. This run therefore
replaces the single-component DRC death delay with an explicit **two-component model** — the
improvement the 2026-09-08 run named as the most valuable one available. (3) The laboratory
system kept scaling while positivity fell (539 samples/day at 15.6 % against 482/day at
17.4 %), but **alert verification deteriorated sharply** (81.7 % against WHO's 89.4 % for the
preceding week) and a **seventh province, Sud Ubangi**, entered the outbreak transmitting no
surveillance data at all. The two sides very nearly cancel; the net move is small.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` DRC record `status: active`, `last_confirmed_case_date: **2026-09-12**`; INSP SitRep N°121 (reporting day 12 Sep) records 87 new confirmed cases and 38 confirmed deaths and states the outbreak remains active; **62 of 167 affected health zones (37.1 %)** across **seven** provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé and, from 10 Sep, **Sud Ubangi**) |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. Dashboard static for **49 days** (`numerical_data_uganda_metadata.json`: `dashboard_as_of_date 2026-07-28`, `dashboard_updated_relative "Updated 49 days ago"`). Newest Uganda-specific source in the repository: **WHO External Situation Report 17, data as of 6 Sep 2026**, which "lists Uganda's outbreak status as ended, with no new confirmed case and no new confirmed death in the last seven days and cumulative totals unchanged at 20 confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death" |
| France | **excluded** | Single **imported** case, no local transmission; `spread_summary.json` `status: ended` |
| Germany | **excluded** | Single **medevac** case (logistician infected in Bunia, evacuated to Frankfurt), no local transmission, `first_case_date: null` — a medevac-only record, excluded under the task's inclusion rule |

**Uganda's rows are conditional and must not be pooled with DRC's.** On a strict reading of
the inclusion rule ("active/ongoing reported transmission") Uganda would be excluded: its
42-day countdown completed on 2 Aug, its dashboard has been static for seven weeks, and WHO
ESR 17 (data of 6 Sep) carries its status as *ended*. It is retained because the standing
task scope names it and to keep the series comparable across runs, but **its EW37 true cohort
is almost certainly zero** and its implied late counts are ≈0. Its figures answer a strictly
conditional question: *if* a case or death had truly occurred in Uganda in EW37 (a
re-introduction), what share would be missing from that week's Ugandan reporting and how fast
would it fill in? Readers wanting an active-transmission-only answer should use the DRC rows
alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-09-12** (115 lines).
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream mirror
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-09-10`, cases `7022`, deaths `3398`, recovered `1671`), plus an **INSP
  fallback scrape for 2026-09-12** (SitRep **n°121**, post
  `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`, PDF
  `https://insp.cd/wp-content/uploads/2026/09/SitRep_MVEBDB_121_12_09_2026.pdf`,
  cases `7200`, deaths `3475`) covering the two days the GitHub mirror has not yet ingested.
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` and `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`,
  `"Updated 49 days ago"`, `latest_cumulative_confirmed_cases: 20`,
  `latest_total_persons_tested: 3525`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**,
  i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`, with
`report_history` running through **2026-09-12** (INSP N°121). New material this run: the six
INSP daily reports N°116–N°121 and **WHO External Situation Report 17 (data as of
6 Sep 2026)**.

### 2.1 The anchor week reconciles day by day on three independent axes

The seven EW37 rows of `DRC_numerical_data_daily.csv` (2026-09-06 … 2026-09-12) **required no
repair**. Every day's cumulative difference equals the day's announced new confirmations and
deaths in the INSP situation reports recorded in `spread_summary.json`:

| date | SitRep | cum. cases | Δcases | announced | cum. deaths | Δdeaths | announced (community + intra-CTE) |
|---|---|---|---|---|---|---|---|
| Sun 6 Sep | N°115 | 6 686 | — | — | 3 226 | — | — |
| Mon 7 Sep | N°116 | 6 757 | 71 | 71 ✓ | 3 267 | 41 | 31 + 10 ✓ |
| Tue 8 Sep | N°117 | 6 843 | 86 | 86 ✓ | 3 310 | 43 | 19 + 24 ✓ |
| Wed 9 Sep | N°118 | 6 942 | 99 | 99 ✓ | 3 349 | 39 | 29 + 10 ✓ |
| Thu 10 Sep | N°119 | 7 022 | 80 | 80 ✓ | 3 398 | 49 | 31 + 18 ✓ |
| Fri 11 Sep | N°120 | 7 113 | 91 | 91 ✓ | 3 437 | 39 | 32 + 7 ✓ |
| Sat 12 Sep | N°121 | 7 200 | 87 | 87 ✓ | 3 475 | 38 | 28 + 10 ✓ |
| **Mon–Sat** | | | **514** | | | **249** | **170 + 79** |

Second axis: for 7–10 Sep the day's case increment equals the day's **national laboratory
positive count** in `npi_summary.json` — 481 samples/71 positives, 507/86, 496/99, 673/80
(each the sum of the per-province figures INSP publishes). Third axis: **WHO ESR 17, data as
of 6 September 2026**, independently records "6 686 cumulative confirmed cases and 3 226
confirmed deaths … 586 confirmed cases and 276 confirmed deaths more than in report 16" —
matching this series exactly on the matching date *and* over the whole of EW36
(6 686 − 6 100 = 586; 3 226 − 2 950 = 276). The WHO/MoH-over-aggregator reconciliation rule
therefore needs no application this run: the authoritative sources agree.

Carried-over repairs to **earlier** weeks (documented in prior runs, unchanged here and
outside the EW37 cohort): 2026-08-27/29 column transpositions, the 2026-08-30 scraper
mis-parse, the 2026-08-25 death value 2 744 (INSP N°103), the 2026-08-12/13/14/18/21
transpositions, 2026-08-16 deaths 2 378, and the 05–08 Aug block.

### 2.2 The anchor is Saturday: EW37 is 6 of 7 days observed

The newest INSP report carries the reporting day **Sat 12 Sep**, so the anchor sits one day
inside the week-ending. Sunday 13 Sep is completed by the series' established convention —
the mean Sunday share of the six completed post-dump weeks EW31–EW36:

| | EW31 | EW32 | EW33 | EW34 | EW35 | EW36 | mean |
|---|---|---|---|---|---|---|---|
| cases | 0.100 | 0.150 | 0.119 | 0.124 | 0.114 | 0.140 | **0.1246** |
| deaths | 0.185 | 0.168 | 0.144 | 0.126 | 0.144 | 0.185 | **0.1587** |

EW37 completed: cases 514 / (1 − 0.1246) = **587.2**, deaths 249 / (1 − 0.1587) = **296.0**.
Realised errors of this convention on cases over its four previous uses: −2.8 %, 0.0 %,
+0.4 %, −2.0 % (EW36 predicted 574, realised 586). **This completion feeds the implied-count
arithmetic only** (§5); the horizon-0 reference remains the report covering through Sun
13 Sep, as in every previous run of this series.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments — the case flow flattens, deaths accelerate

| week | days | Δcases | Δdeaths | documented batch (c/d) | batch share (c/d) |
|---|---|---|---|---|---|
| EW30 | 7 | 839 | 470 | 272 / 174 | 0.324 / 0.370 |
| EW31 | 7 | 540 | 270 | 5 / 31 | 0.009 / 0.115 |
| EW32 | 7 | 579 | 304 | 0 / 36 | 0.000 / 0.118 |
| EW33 | 7 | 640 | 367 | 1 / 3 | 0.002 / 0.008 |
| EW34 | 7 | 563 | 302 | 2 / 0 | 0.004 / 0.000 |
| EW35 | 7 | 516 | 270 | 0 / 0 | 0.000 / 0.000 |
| EW36 | 7 | 586 | 276 | 0 / 0 | 0.000 / 0.000 |
| **EW37** | **6** | **514** | **249** | **0 / 0** | **0.000 / 0.000** |

Like-for-like Mon–Sat: cases **504 → 514 (+2.0 %)**, deaths **225 → 249 (+10.7 %)**.
Completed full weeks: cases 586 → 587 (+0.2 %), deaths 276 → 296 (+7.2 %).

This matters for the delay *shape*. Under a right-truncated occurrence-date model the
report-date flow is a convolution of the true occurrence curve with the delay PMF, so a
sharply rising or falling occurrence curve biases a naive delay estimate (Charniga et al.
2024, §6 ref 8). With cases now essentially **flat** that dynamical bias is close to neutral
and no longer argues in either direction — unlike the 2026-09-08 run, where a +10.3 % turn-up
argued for lengthening. The **deaths** acceleration, by contrast, is real and is attributable
below to a composition shift rather than to a delay change.

### 3.2 The batch channel is dry for an eighth week — and now on both metrics

No entry anywhere in `context_summary.json`, `spread_summary.json` or `npi_summary.json` dated
7–12 September 2026 mentions a retrospective case, a retrospective death, a provincial
database harmonisation or a reclassification (searched programmatically for
`retrospectiv|reconciliation|harmonis` co-occurring with a 7–12 September date: **zero hits**).
EW35, EW36 and EW37 are all literally empty on both metrics.

The **Nowcast-It running-median rule** (Tariq et al. 2025: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content) gives:

| | EW36 (full week) | EW37 (6 observed days) |
|---|---|---|
| cases, daily excesses | 4, 0, 28, 8, 0, 0, 0 → **40 of 586 = 0.068** | 0, 4, 17, 0, 5, 0 → **26 of 514 = 0.051** |
| deaths, daily excesses | 18, 0, 0, 0, 7, 8, 12 → **45 of 276 = 0.163** | 0, 2, 0, 8, 0, 0 → **10 of 249 = 0.040** |

Both bounds fell; the **death** bound collapsed by a factor of four. Last run's raise of
`q_deaths` rested specifically on the 31 Aug alert surge, which INSP itself said required "a
verification of the completeness and of the **temporal scope** of the reporting". **No
comparable flag appears anywhere in EW37.** `q_cases` is therefore cut 0.04–0.17 → **0.035–0.155**
and `q_deaths` cut harder, 0.09–0.25 → **0.07–0.21**.

`q_deaths` stays above `q_cases` for two reasons that remain live. First, the **Ituri
unallocated-death block keeps growing**: 366 deaths carried as "to be allocated" on
5 Sep → **387 on 7 Sep → 408 on 8 Sep** (`context_summary.json`). These sit *inside* the
national totals — a geographic-attribution backlog, not a count backlog — so they are
deliberately **excluded** from `q`, but they demonstrate that death records move through a
slower consolidation path. Second, the one observed full harmonisation (22 Jul) moved deaths
proportionally far more than cases (+236 deaths on a base of 1 033 = +22.8 %; +369 cases on
2 536 = +14.5 %).

**Why the dry weeks do not mean "no backfill".** The published series is a **report-date
cumulative** that is never revised backwards: a late report for an EW37 occurrence appears as
part of the *report-date increment of a later week*, not as a visible revision to EW37. The
batch channel `q` captures only the *additional*, lumpy harmonisation route. The routine
lognormal delay — which carries ~90 % of the mass — is invisible in this series by
construction, which is exactly why the delay PMF must be specified from pipeline evidence and
external benchmarks rather than read off a reporting triangle (§4).

### 3.3 Onset-to-report pipeline: throughput up, verification down

Laboratory throughput and positivity (`npi_summary.json`, per-province INSP figures summed):

| | samples | days | per day | positives | positivity |
|---|---|---|---|---|---|
| EW36 (31 Aug–5 Sep) | 2 891 | 6 | 482 | 504 | **17.4 %** |
| EW37 (7–10 Sep) | 2 157 | 4 | **539 (+11.8 %)** | 336 | **15.6 %** |

(11–12 Sep carry no per-province laboratory detail in the repository.) **The testing
denominator is again growing faster than incidence** — the classic signature of a pipeline
that is catching up rather than falling behind. WHO (data of 6 Sep) records the network at
**25 active laboratories** (nine open RT-PCR, 16 RadiOne near-point-of-care), up from 22,
"providing a combined testing capacity of more than 3 180 samples per day", with new capacity
established at Lita and more planned.

Point-of-entry reporting completeness recovered to **88.9 % (104/117) on 11 Sep** and **90.6 %
(106/117) on 12 Sep**, against EW36's 86.3 % (3 Sep), 78.9 % (4 Sep) and 84.6 % (5 Sep) — mean
83.3 % over the days INSP published. The indicator tables carried **100 % of strategic points
of entry and control as functional** on 9–10 Sep against only **31.8 % on 5 Sep** (9.1 % in
Ituri). Investigation of validated suspected cases ran at **100 % on all six days** for a
third consecutive week (329, 408, 386, 429, 372, 445).

**Against this, verification deteriorated sharply.** Summing INSP's daily alert figures
(`context_summary.json` entry 209) over the six observed days: **9 600 verified of 11 744
alerts = 81.7 %**, against WHO's own weekly figure for 31 Aug–6 Sep of **12 268 of 13 730 =
89.4 %**, with a single day (8 Sep) at only **64.9 %**. And only **1 181 of 2 369** investigated
suspected cases (**49.9 %**) were transferred to a treatment or transit centre — half the
validated suspects were left in the community, where a subsequent death is ascertained only by
post-mortem swab.

Net for `m_cases`: **4.6–7.9 → 4.5–7.8 days** (central 6.25 → 6.15, −1.6 %). The move is
deliberately small because the counterweights are substantial and concentrated in the province
that now drives the epidemic (below).

### 3.4 Between-province divergence widened — hence a wider sigma

`s_cases` is widened **0.68–1.05 → 0.70–1.10**, because the provinces are diverging rather
than converging:

* **Ituri** pooled positivity fell to 173/1 223 = 14.1 %, but **North Kivu's rose to 33.1 %
  (9 Sep) and 31.6 % (10 Sep)** on flat throughput (139 and 136 samples) — a rising positivity
  at constant testing is the signature of a pipeline falling *behind*. North Kivu took
  **54.9 % of the day's new cases on 11 Sep**, grew **+47.4 %** over the 21 days to 6 Sep
  (WHO: 293 → 432 cases), notified only **53.5 % (11 Sep) then 38.6 % (12 Sep)** of its
  expected community alerts, has **not paid its CREC community-engagement actors for more than
  three months**, and its treatment centres ran at **139.0 % then 150.0 % occupancy** with
  **49 % of patients cared for outside Ebola treatment centres** and no bed at all free at
  Butembo or Katwa on 12 Sep.
* **Sud Ubangi**, the seventh province (first case 10 Sep, Bulu health zone, a 23-year-old man
  who had left South Kivu on 10 July), carries "not available" on **every** alert indicator on
  both 11 and 12 Sep and "appears in none of the report's point-of-entry, infection-prevention,
  case-management, risk-communication or logistics sections".
* **Bas-Uele** transmitted no logistics data at all on either day, its case-management data
  were **38 % complete (5/13)** on 12 Sep, and its Rubi Lisanga reference health centre has
  been closed.
* **Haut-Uele** point-of-entry completeness was **54.5 % (6/11)** on both days with five
  crossings (Dusu, Apodo, Aungba, Gossamu, Doko) offline for want of network, and its contact
  follow-up collapsed to **70.7 %** on 12 Sep, which INSP attributes explicitly to **low
  completeness**. It also analysed **236 samples on 10 Sep for 2.5 % positivity** against 3–21
  samples on the other days of the week — a batch-like laboratory episode.
* INSP's own 12 Sep report is internally inconsistent on contact follow-up (88.0 % on the
  cover and in key messages against 91.3 % in the surveillance section).

### 3.5 Deaths: the ascertainment mix moved, so the death model is restructured

INSP reports the two death-ascertainment channels separately every day. Mon–Sat:

| | community deaths (post-mortem swab) | intra-treatment-centre deaths | community share |
|---|---|---|---|
| EW36 | 171 | 54 | **76.0 %** |
| EW37 | 170 | 79 (**+46.3 %**) | **68.3 %** |

The whole of the death acceleration (+10.7 % Mon–Sat) is intra-CTE deaths — deaths of patients
*already inside the surveillance system*, whose report path is onset → admission → death →
same- or next-day CTE return. Community deaths were flat (171 → 170). Simultaneously, the
front end of the community channel improved: **Ituri's swab coverage of death alerts rose from
338/577 = 58.6 % (EW36) to 356/532 = 66.9 % (EW37)** (`npi_summary.json`, daily death alerts and
bodies swabbed), and North Kivu swabbed 59 of 61 bodies on 12 Sep.

This is a **shape** change, and modelling it with one lognormal is the approximation the
2026-09-08 run flagged as "the single most valuable model improvement available". This run
therefore splits the DRC death routine pipeline into the two channels INSP itself reports:

* **community deaths**, `D ~ Lognormal(median m_com ~ U(7.8, 12.2), σ ~ U(0.88, 1.22))` — the
  long path: onset → death at home → death alert → safe-and-dignified-burial team → swab →
  laboratory → national consolidation;
* **intra-CTE deaths**, `D ~ Lognormal(median m_cte ~ U(6.2, 8.8), σ ~ U(0.55, 0.85))` —
  faster and much tighter;
* mixture weight `w_com ~ U(0.60, 0.76)`, bracketing EW37's observed 170/249 = 0.683 and
  EW36's 0.760.

The components are calibrated so that the **mixture mean stays anchored**:
0.68 × 10.0 × exp(1.05²/2) + 0.32 × 7.5 × exp(0.70²/2) = 0.68 × 17.33 + 0.32 × 9.59 = **14.85 days**,
against the 2026-09-08 run's single-component 9.25 × exp(0.99²/2) = **15.1 days** — a 1.7 %
speed-up, consistent with the community share falling and swab coverage rising. **The
restructure is a shape change, not a level shift**, and the sensitivity table (§4) confirms it:
it moves `unreported_this_week` by −0.000 and `still_unreported_+4` by −0.012.

Counterweights kept in `p_perm_deaths` (0.11–0.32 → **0.10–0.30**, a modest cut): **14 bodies
left unswabbed at Fataki and Mandima on 10 Sep** for want of teams and inputs, **nine swab
failures on 12 Sep**, and only **two of five bodies intercepted at Ituri points of control
swabbed on 12 Sep** (three of six, 50 %, nationally).

### 3.6 Both institutions still flag the recent data as incomplete

WHO's 21-day comparison (17 Aug–6 Sep vs the preceding 21 days) shows cases −5.3 % and deaths
−9.9 %, but WHO cautions that this "masks divergent provincial trajectories and should be
interpreted cautiously given **reporting delays and retrospective data reconciliation**". That
is WHO explicitly stating that the most recent points are not final — the quantity this
forecast estimates.

`data/processed/outdated_INSP_reports.csv` records INSP situation reports superseded **in
place**: the publisher itself treats published reports as revisable.

### 3.7 Uganda: what changed since the 2026-09-08 run

* **The dashboard is now 49 days stale** (`"Updated 49 days ago"`, 42 last run), and the
  anchor (2026-07-28) is now **47 days behind the week-ending**. `pub` widened
  U(0, 24) → **U(0, 27) days**.
* **A newer Uganda-specific source entered the repository**: WHO ESR 17 (data as of
  **6 Sep 2026**) — only seven days older than the current week-ending, the freshest
  maintained-status evidence in the series. It lists Uganda's status as **ended**, with no new
  confirmed case and no new confirmed death in the last seven days, totals unchanged at 20
  confirmed cases and 2 confirmed deaths plus 1 probable case and 1 probable death (21 cases,
  3 deaths, CFR 14.3 %), while noting that "continued high transmission in neighbouring
  eastern Democratic Republic of the Congo means the risk of cross-border reintroduction
  remains". Uganda's `m` is therefore **held**: detection capability is being maintained; only
  the *publication* cadence has degraded.

---

## 4. Method and priors

**Occurrence-date nowcasting.** Rows of the reporting triangle are indexed by reference
(symptom-onset) week, columns by reporting delay; the delay PMF is applied to the
right-truncated most recent row (§6 refs 1–3, 7). DRC and Uganda publish **report-date
cumulative counts and no public reporting triangle**, so the delay PMF is specified
*parametrically* from (a) in-repo evidence on this outbreak's pipeline and its documented
retrospective revisions (§2–§3) and (b) published EVD and nowcasting delay benchmarks (§6),
then propagated by Monte Carlo over parameter uncertainty (200 000 draws, 400 replicates,
seed 20260915).

**Delay model** for one true case/death with occurrence day `j` (0 = Mon … 6 = Sun of EW37,
uniform within the week):

```
with prob p_perm             -> never reported (permanent undercount; NOT the target,
                                enters only through the >+4wk residual bridge)
with prob (1-p_perm)*(1-q)   -> routine pipeline, D ~ Lognormal(median m, sigma s) days
                                [DRC deaths: two-component mixture, §3.5]
with prob (1-p_perm)*q       -> database-harmonisation / batch channel,
                                D ~ Uniform(a_h, b_h) days
Uganda only: D += Uniform(*pub)  -> dashboard publication cadence
```

Present in EW37's report iff `j + D <= 6` (the report covering through Sun 13 Sep); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence

```
u0  = 1 - (1-p_perm) * P(j+D <= 6)
l_k = (1-p_perm) * [ P(j+D <= 6+7k) - P(j+D <= 6+7(k-1)) ]
s_k = u0 - sum_{i<=k} l_i                      (s_4 = residual after +4)
```

The coherence identities hold **exactly within every Monte Carlo draw**. Because the median of
a difference is not the difference of medians, the *published* `still_unreported` medians are
re-derived from the 3-dp-rounded medians of `u0` and `l_k`, so the identities also hold exactly
at published precision; the intervals come from the raw Monte Carlo and are widened where
necessary to bracket the re-derived median. For DRC cases this moves the published `s_4` median
from the raw 0.300 to **0.309** — a real and deliberate 0.009 reconciliation, disclosed here.

### Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | a_h, b_h | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(4.5, 7.8) | U(0.70, 1.10) | U(0.035, 0.155) | 6, 46 | U(0.13, 0.36) | — |
| DRC deaths — community | U(7.8, 12.2) | U(0.88, 1.22) | U(0.07, 0.21) | 6, 46 | U(0.10, 0.30) | — |
| DRC deaths — intra-CTE | U(6.2, 8.8) | U(0.55, 0.85) | (same) | (same) | (same) | — |
| DRC deaths — `w_com` | U(0.60, 0.76) | | | | | |
| Uganda cases | U(6.5, 17.0) | U(0.60, 1.00) | U(0.01, 0.05) | 10, 30 | U(0.05, 0.22) | U(0, 27) |
| Uganda deaths | U(8.5, 19.0) | U(0.65, 1.05) | U(0.02, 0.06) | 10, 30 | U(0.03, 0.15) | U(0, 27) |

**Level check against the EVD benchmark.** This run's DRC-case mixture mean delay is
6.15 × exp(0.90²/2) × (1 − q̄) + q̄ × 26 = 9.21 × 0.905 + 0.095 × 26 = **10.81 days**, inside
Chowell et al.'s North Kivu 2018–19 estimate of a **mean reporting delay of 11.6 days
(95 % CI 11.3–11.9)** with SD falling 8.5 → 6.0 days (§6 ref 4). The DRC-death mixture mean of
**14.85 days** sits above it, as it should: death ascertainment runs through swab, burial team
and laboratory.

### Changes from the 2026-09-08 run, and why

| parameter | 2026-09-08 | 2026-09-15 | reason |
|---|---|---|---|
| DRC cases `m` | U(4.6, 7.9) | **U(4.5, 7.8)** | throughput +11.8 %/day at *falling* positivity (17.4 % → 15.6 %); 25 active laboratories (from 22), >3 180 samples/day; PoE completeness 83.3 % → ~89.8 %; investigation 100 % for a third week. Small move because verification fell to 81.7 % and North Kivu/Sud Ubangi pull the other way |
| DRC cases `s` | U(0.68, 1.05) | **U(0.70, 1.10)** | between-province divergence widened, not narrowed (Ituri 14.1 % vs North Kivu 33.1 % positivity; Sud Ubangi silent; Bas-Uele 38 % complete; Haut-Uele 54.5 % PoE) |
| DRC cases `q` | U(0.04, 0.17) | **U(0.035, 0.155)** | 8th dry week, 3rd literally empty; running-median bound 0.068 → 0.051 |
| DRC deaths `q` | U(0.09, 0.25) | **U(0.07, 0.21)** | running-median bound 0.163 → 0.040; last run's raise rested on the 31 Aug "temporal scope" flag, which has no EW37 analogue |
| DRC deaths routine | single lognormal U(7.5,11.0)/U(0.85,1.13) | **two-component mixture** (§3.5) | community share 76.0 % → 68.3 %, intra-CTE deaths +46.3 %, Ituri swab coverage 58.6 % → 66.9 % |
| `b_h` (DRC) | 42 | **46** | 52 days have elapsed since the last full provincial harmonisation (22 Jul) against an observed 17–19-day cadence, so van de Kassteele et al.'s D = 42 can no longer be defended as a hard cap here |
| DRC cases `p_perm` | U(0.14, 0.38) | **U(0.13, 0.36)** | falling positivity at rising throughput, PoE near 90 %; offset by Sud Ubangi's silence, North Kivu's 38.6–53.5 % community-alert notification, weak DHIS2-Tracker encoding in Ituri, and only 49.9 % of investigated suspects transferred |
| DRC deaths `p_perm` | U(0.11, 0.32) | **U(0.10, 0.30)** | Ituri swab coverage 58.6 % → 66.9 %; North Kivu swabbed 59/61 bodies on 12 Sep; offset by 14 unswabbed bodies at Fataki/Mandima, nine swab failures, 50 % of intercepted bodies swabbed nationally |
| Uganda `pub` | U(0, 24) | **U(0, 27)** | dashboard static for 49 days (42 last run); anchor 47 days behind week-ending |
| Uganda `m` | unchanged | **unchanged** | WHO ESR 17 (data of 6 Sep) documents maintained detection and an ended episode |

### Sensitivity (median `u0` / `s4`, same seed, one block at a time)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.851** | 0.300 raw → 0.309 published |
| DRC cases `m` held at U(4.6, 7.9) | 0.855 (+0.003) | +0.001 |
| DRC cases `s` held at U(0.68, 1.05) | 0.855 (+0.004) | −0.004 |
| DRC cases `q` held at U(0.04, 0.17) | 0.854 (+0.002) | +0.002 |
| DRC cases `p_perm` held at U(0.14, 0.38) | 0.855 (+0.003) | **+0.014** |
| DRC cases `b_h` back to 42 | 0.851 (+0.000) | −0.005 |
| **baseline (DRC deaths)** | **0.902** | 0.309 raw → 0.317 published |
| DRC deaths single-component (last run's) | 0.902 (−0.000) | **+0.012** |
| DRC deaths `q` held at U(0.09, 0.25) | 0.907 (+0.004) | +0.006 |
| DRC deaths `w_com` fixed at EW36's 0.76 | 0.902 (−0.001) | +0.008 |
| Uganda cases `pub` held at U(0, 24) | 0.997 (−0.000) | **−0.048** |

Read: **`unreported_this_week` is robust** — no single parameter block moves it by more than
0.005. The four-week **residual** `s4` is the sensitive quantity, driven mainly by `p_perm`
(DRC) and by the publication cadence (Uganda). That is the expected ordering: `u0` is
dominated by the bulk of the delay distribution, `s4` by its tail and by the permanent floor.

---

## 5. Results, and how they map to the reported quantities

| country | metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.851** (0.783–0.901) | 0.323 | 0.130 | 0.056 | 0.033 | **0.309** (0.198–0.398) |
| DRC | deaths | **0.904** (0.866–0.933) | 0.286 | 0.161 | 0.085 | 0.055 | **0.317** (0.224–0.393) |
| Uganda | cases | **0.997** (0.989–0.998) | 0.049 | 0.118 | 0.162 | 0.182 | **0.486** (0.315–0.598) |
| Uganda | deaths | **0.998** (0.991–0.998) | 0.044 | 0.110 | 0.161 | 0.182 | **0.501** (0.354–0.611) |

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual @ +4 |
|---|---|---|---|---|
| DRC cases | 38.0 % | 53.2 % | 63.7 % | 0.309 |
| DRC deaths | 31.6 % | 49.4 % | 64.9 % | 0.317 |
| Uganda cases | 4.9 % | 16.8 % | 51.3 % | 0.486 |
| Uganda deaths | 4.4 % | 15.4 % | 49.8 % | 0.501 |

**Reading the DRC numbers.** About **85 % of EW37's true cases** and **90 % of its true
deaths** were not in the report covering that week. This is *not* mostly permanent loss: for
cases, **38 % of the gap closes within one week** and **64 % within four**, leaving 0.309 of
the cohort still missing at +4. Deaths start slower (31.6 % in +1) but catch up and slightly
overtake by +4 (64.9 %) — the shape effect of the two-component model: the growing intra-CTE
share reports fast, while the community share drags the first week.

The DRC case profile is **front-loaded** (0.323, 0.130, 0.056, 0.033 — a steep 1–2-week lab
catch-up). The DRC death profile is **flatter** (0.286, 0.161, 0.085, 0.055), reflecting the
swab → burial-team → laboratory → consolidation chain and the growing unallocated-death block.
Uganda's profile is **back-loaded** (0.049, 0.118, 0.161, 0.182 — rising with horizon), because
it is dominated by the *publication* cadence rather than by epidemiological delay: a static
dashboard means nothing arrives until it refreshes.

### Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes onset weeks. Under
week-on-week growth `G` of the true occurrence cohort,
`R_W = I_W * [ sum_k w_k / G^k + tail / G^5.5 ]` with `w_0 = 1 - u0`, `w_k = l_k`.
`R_W` is EW37's report-date total with the Sunday completed (587 cases, 296 deaths). `G` is
re-centred **[0.90, 1.16], central 1.02** (last run: [0.88, 1.12], central 1.00), because the
realised de-batched EW35 → EW36 case ratio was **1.136 — above last run's interval for the
fifth time in six** — while deaths came in at 1.022, inside; North Kivu is in a +47.4 %
resurgence; and WHO's own −5.3 % 21-day comparison is explicitly qualified by reporting delays.

| | G = 0.90 | G = 1.02 | G = 1.16 |
|---|---|---|---|
| DRC cases: true EW37 cohort | 645 | **803** | 968 |
| — in EW37's own report | 96 | **120** | 144 |
| — arriving late, +1…+4 | 350 | **435** | 525 |
| — still missing at +4 | 199 | **248** | 299 |
| DRC deaths: true EW37 cohort | 290 | **386** | 494 |
| — in EW37's own report | 28 | **37** | 47 |
| — arriving late, +1…+4 | 170 | **227** | 290 |
| — still missing at +4 | 92 | **122** | 157 |

Uganda's implied counts are ≈0 on a cohort that is almost certainly empty.

### Retrospective check of the 2026-09-08 forecast

* That run set `G ∈ [0.88, 1.12]`, central 1.00. The realised de-batched **EW35 → EW36 case
  ratio is 1.136 — above the interval, for the fifth time in six runs**; deaths 1.022, inside.
  `G` is re-centred upward this run and the **case-side upward bias of this series is now a
  documented, repeated pattern**, not noise.
* Its Sunday-completion convention predicted 574 cases / 266 deaths for EW36; realised
  **586 / 276** (errors −2.0 %, −3.6 %) — the convention is mildly conservative on both metrics.
* Its `q_deaths` raise, justified by the 31 Aug alert surge and INSP's "temporal scope" flag,
  is **not vindicated**: the death running-median bound collapsed from 0.163 to 0.040 and no
  retrospective death appeared. That raise is reversed this run.
* Its flagged "most valuable model improvement" — an explicit two-component death model — is
  implemented this run (§3.5).

### Change versus 2026-09-08

| | `u0` 09-08 → 09-15 | `s4` 09-08 → 09-15 | within-+4 recovery |
|---|---|---|---|
| DRC cases | 0.857 → **0.851** (−0.006) | 0.311 → **0.309** | 63.7 % → 63.7 % |
| DRC deaths | 0.904 → **0.904** (0.000) | 0.339 → **0.317** (−0.022) | 62.5 % → **64.9 %** |
| Uganda cases | 0.996 → **0.997** | 0.429 → **0.486** (+0.057) | 56.9 % → 51.3 % |
| Uganda deaths | 0.997 → **0.998** | 0.454 → **0.501** (+0.047) | 54.5 % → 49.8 % |

DRC completeness is **essentially unchanged week on week, with a marginal improvement on
cases**: an eighth dry batch week, a scaling laboratory network and recovering point-of-entry
reporting are very nearly offset by collapsing alert verification, a resurgent and stressed
North Kivu, and a seventh province reporting nothing. The material DRC change is on **deaths**,
where the level holds but the four-week residual falls 0.022 — more of the death gap is now
expected to be **recoverable** rather than permanent, because the intra-CTE share (fast, inside
the system) is growing and Ituri's swab coverage is improving. Uganda drifts further only
because its dashboard is a week staler.

---

## 6. Methodological and benchmark sources (web; **no current-outbreak figures taken from the web**)

Accessed/re-verified **2026-09-15** unless noted.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for
   Real-Time Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses*
   2025;17(12):1598, doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · preprint medRxiv 2025.08.19.25333998. **Re-verified directly this run** (final journal
   citation confirmed). Reverse-time-hazard nowcasting on right-truncated triangular matrices;
   empirical conditional delay probability `Pr̂(X = x | X ≤ x)`; truncation adjustment as a
   telescoping product. Surges handled by "replac[ing] the last data point … as the running
   median of the previous three data points" — the rule applied in §3.2. Also: outliers with
   exceptionally long delays are excluded as they distort the hazard function, and a window
   parameter `m` restricts estimation to recent stable reporting periods.
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   · preprint medRxiv 2025.08.14.25333653. **Re-verified directly this run.** Chain-ladder
   method that "uses historical reporting patterns to estimate not-yet-reported cases";
   reporting triangle in which "rows are 'reference times', e.g. symptom onset date or date of
   hospital admissions and columns are reporting delays"; right truncation is when "recent
   counts of these events are under-represented" because "cases reported with longer delays
   have yet to be observed". The authors recommend tuning the specification to context — the
   justification for the province- and channel-specific parameterisation here.
3. **Wolffram D., Abbott S., an der Heiden M., Funk S., Günther F., Hailer D. et al.,
   "Collaborative nowcasting of COVID-19 hospitalization incidences in Germany", *PLOS Comput
   Biol* 19(8):e1011394 (2023)** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   **Re-verified directly this run.** Eight nowcasting methods compared plus ensembles; "all
   methods yielded practically useful results, though some systematic biases in nowcasts
   occurred and **the remaining uncertainty was generally underestimated**" — the direct
   justification for the wide parameter priors here. Same-day values covered 50–60 % of the
   ultimately reported hospitalizations, ~85 % were reached after 14 days, and even after 70
   days there were upward corrections of more than 3 %.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** —
   <https://pubmed.ncbi.nlm.nih.gov/31080016/> ·
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Re-confirmed via
   indexed search this run** (publisher page 403s to automated fetch). **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; delay estimation "takes
   into account the inherent right-truncation of the data-generating process … employs survival
   analysis techniques and uses point estimation based on reverse-time hazards"; nowcasts failed
   "when the reported incidence abruptly changed over time". **The sole external anchor for the
   level of `m`** (§4).
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated
   fetch; cited from indexed search, as last run). Mean reporting delay declined **81.1 %, from
   17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** —
   the basis for a long but shrinking tail, i.e. a non-trivial `b_h`.
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", *NEJM*
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "median time from an alert of onset of illness to
   official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" could again **not** be
   verified directly (paywalled), so it is again **not** used to anchor `m`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "**The uncertainty in the reporting delay is greatest in the most recently reported (last
   observed) weekly incidence data point; thus, we exclude the last weekly incidence data
   point**", using "a non-parametric actuaries method that adapts survival analysis for use with
   right truncated Ebola weekly incidence data". The excluded point is precisely the quantity
   estimated here.
8. **Charniga K., Park S.W., Akhmetzhanov A.R. et al., "Best practices for estimating and
   reporting epidemiological delay distributions of infectious diseases", *PLoS Comput Biol*
   20(10):e1012520 (2024), doi:10.1371/journal.pcbi.1012520** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>. Right truncation and dynamical
   (growth-phase) bias in delay estimation — the basis for the §3.1 treatment of the flat case
   flow as delay-neutral this week.
9. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** —
   <https://www.researchgate.net/publication/333799937>. The benchmark that 99 % of cases are
   reported within roughly six weeks in a strong European surveillance system — the reference
   point for `b_h`, and explicitly relaxed to 46 days here (§4) because DRC's harmonisation
   cadence is 52 days overdue.
10. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in
    Germany, 2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian
    occurrence-date nowcasting framework this model follows in structure.

No current-outbreak figure is taken from any of these. All DRC and Uganda counts, dates,
laboratory throughput, alert, point-of-entry, swab and occupancy figures come from
`data/processed/` and `data/*-summaries/` as cited inline in §2–§3.

---

## 7. Main uncertainties

1. **No public reporting triangle.** DRC and Uganda publish report-date cumulative counts, not
   onset-by-delay matrices. The delay PMF is therefore *specified* from pipeline evidence and
   external benchmarks, not *estimated* from data. This is the dominant uncertainty and the
   reason the priors are wide. The one internal check available — the dry-week evidence and the
   running-median bounds — constrains only the batch channel `q`, which carries ~10 % of the mass.
2. **A report-date series cannot show backfill directly.** Late reports enter as part of a later
   week's increment, never as a revision to EW37. The 8-week dry run therefore bounds the *lumpy*
   channel only; it is **not** evidence that the routine delay is short.
3. **The Sunday completion.** EW37 is 6 of 7 days observed. The completion convention has erred
   −2.8 % … +0.4 % on cases historically, and it affects only the implied-count context (§5), not
   the published fractions.
4. **`p_perm` is not identified by this model.** It is a prior, drawn from the companion
   permanent-underreporting analysis' evidence base, and it sets the floor under `s4`. The
   sensitivity table shows it is the single largest driver of `s4` for DRC cases (±0.014).
5. **The two-component death model is newly introduced** and its component medians are
   calibrated to hold the mixture mean, not estimated independently. `w_com` is observed
   (170/249) but the *component delays* are not; the sensitivity check (fixing `w_com` at EW36's
   0.76, and reverting to the single component) shows the effect is confined to `s4` (≤0.012).
6. **North Kivu is diverging from the national picture.** Rising positivity on flat throughput,
   53.5 % → 38.6 % community-alert notification, unpaid CREC actors and 139–150 % bed occupancy
   are all signals of a *lengthening* local delay inside a nationally *shortening* one. A
   national-average delay PMF understates the spread; this is absorbed into a wider `s`, but a
   province-stratified nowcast would be the honest next step.
7. **Sud Ubangi is a true blind spot.** The seventh province transmits no alert, point-of-entry,
   IPC, case-management, RCCE or logistics data at all. Its contribution to EW37 is one case, so
   the effect on the national fractions is negligible *this* week — but it is exactly the kind of
   silence that precedes a harmonisation dump.
8. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty). Its dashboard
   has been static for 49 days and its status is *ended*. Its rows must not be pooled or averaged
   with DRC's, and its `still_unreported_+4` must **not** be read as a bridge to a permanent
   undercount (see §8).
9. **The case-side `G` bias.** The realised growth ratio has exceeded this series' interval in
   five of six runs. `G` has been re-centred, but the implied counts in §5 should be read as
   likely *conservative* on the case side.

---

## 8. Relation to the permanent undercount (the bridge, stated precisely)

`still_unreported_fraction` at `+4` — **DRC cases 0.309, DRC deaths 0.317** — is the share of
the **EW37 occurrence cohort** expected still to be missing four weeks after that week ended.
The permanent undercount is a **subset** of it: the part that never arrives at all. The
remainder arrives after +4 weeks (the harmonisation channel's long tail, `b_h` up to 46 days).

These are **not** the same quantity as the companion run
`forecasts/underreporting/2026-09-15_full.csv` (same anchor, 2026-09-12), which reports DRC
cases `underreporting_rate` **0.393** (90 % PI 0.248–0.539) and DRC deaths **0.192**
(0.099–0.331). Those are **outbreak-cumulative** quantities over the whole epidemic to the
anchor date; the figures here are **single-week-cohort** quantities. They must not be
differenced, averaged or ranked against each other. That the cumulative case undercount
(0.393) exceeds this week's four-week residual (0.309) is consistent — the cumulative figure
carries the much worse early-outbreak months — and that the cumulative death undercount
(0.192) is *below* this week's death residual (0.317) is also consistent, since the recent
death cohort has had far less time to consolidate than the outbreak average: the *level* of
the residual is a timing statement about a seven-day-old cohort, not an ascertainment
statement about the outbreak.

**Uganda is the exception and must not be read as a bridge at all.** Its `+4` residuals (0.486
cases, 0.501 deaths) are dominated by a 49-day publication gap on an outbreak that is over, not
by ascertainment failure. The companion run's Uganda figures (cases `underreporting_rate`
0.082, deaths 0.339, anchor 2026-09-06) describe the **closed cumulative totals** of a finished
episode and are unrelated to the conditional re-introduction question answered here.

---

## 9. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 ×
  `late_report_fraction` + 4 × `still_unreported_fraction`); header matches the specification
  and the 2026-09-08 file exactly (verified by string comparison).
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row — checked inside the script **and** again
  by an independent reader of the written CSV.
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold to **≤1.1e-16**;
  `still_unreported` non-increasing in k for all four blocks.
* `horizon` is `0` for and only for `unreported_this_week`, `+1`…`+4` for the other two.
* `forecast_date` 2026-09-15, `current_week_ending` 2026-09-13, `anchor_date` **2026-09-12**
  (DRC) / 2026-07-28 (Uganda); horizon week-endings 2026-09-20 / 09-27 / 10-04 / 10-11 on every
  row (checked programmatically).
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure (ref 6) explicitly
  dropped rather than used.
* Script self-check output: `problems: 0`.
