# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-11-03  **Information cutoff:** 2026-11-03 01:05 UTC
**Output:** `forecasts/underreporting/2026-11-03_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-11-03_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series before it is used, prints the
sensitivities and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261103, 600 000
draws; run with `python3.13`, numpy only, no scipy — `python3` in this container has no numpy).
Re-running it rewrites a byte-identical CSV.

**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
/ confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that
retrospective reconciliation will still recover. Everything credited back belongs to the
late-reporting task; everything left is the permanent, never-reported share reported here. **This
week that step carries real weight for the first time**, because the window produced a large,
quantified, already-published pending item (the 29 October Ituri data-harmonisation, +314 deaths).
This is a present-state nowcast keyed to `anchor_date`: it is **not** a four-week forecast of counts,
regime or spillover, it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used:** `forecasts/underreporting/2026-10-27_full.csv` and
`reasoning/2026-10-27_underreporting-full.md`, used as a prior and compared against in §9, not copied.
No `prior_forecasts/` directory exists in this container, so the in-repo previous run is the
comparison. All counts below were re-read from `data/processed/` and `data/*-summaries/`; nothing is
carried from the older reasoning files except where that is stated and the figure is a *previous run's
own published parameter* (e.g. the pooled community-death numerator through 24 October, the φ
calibration, strand 2's starting level, the κ deficit).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-31** | **10 467** | **5 103** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-31,10467,5103,2824,,,980,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The series' last row is 2026-10-31 and it carries **both**
cumulatives, so the anchor is 2026-10-31 for both metrics. (The deaths column is blank on 2026-10-30,
which is why the anchor is not affected by that gap: 2026-10-31 is later and complete.) The script
asserts the raw CSV cells before any repair is applied — `RAW["2026-10-31"] ==
("10467","5103","2824","980")`, `RAW["2026-10-30"] == ("10414","","2803","1002")`,
`RAW["2026-10-29"] == ("10351","5026","2788","1101")` and the previous anchor
`RAW["2026-10-24"] == ("9964","4841","2670","1008")` — and asserts that no later date exists in the
file.

- crude confirmed CFR at the anchor **5 103 / 10 467 = 48.753 %** (48.585 % at the previous anchor —
  the slow rise continues for a second week);
- recovered 2 824 (+154 over seven days = 22.0/day, against 20.0/day last period);
- **2 540 of 10 467 confirmed cases (24.27 %) have no recorded outcome**; the resolved-outcome CFR is
  5 103 / 7 927 = **64.37 %** (64.4 % last run — unchanged for a third week);
- suspected cases in isolation 980.

Corroborated to the unit by **INSP situation report n°170** for the reporting day of 31 October
(`spread_summary.json`, entry `DRC`, asserted verbatim by the script): *"53 new confirmed cases … in
three provinces — Ituri (32), Nord-Kivu (18) and Haut-Uélé (3) — together with 45 confirmed deaths
(26 community deaths confirmed by post-mortem swab … and 19 deaths of confirmed cases in treatment
centres …); 53 of 421 samples analysed were positive … Cumulative national totals reach 10 467
confirmed cases and 5 103 confirmed deaths (case fatality 48.8 %)."*

**Supporting figures at the anchor:** **67 of 178 health zones (37.6 %)** and 246 of 3 104 health
areas (7.9 %) across **eight** provinces. One new health zone entered during the window — **Yakoma
(Nord-Ubangi)**, which appeared in the cumulative table on 28 October with 3 confirmed cases and no
date. Ituri is down to **70.8 % of cumulative confirmed cases** (72.0 % at the previous anchor), again
the lowest reading of the outbreak.

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 7 412 | 3 483 | 47.0 % |
| Nord-Kivu | 2 479 | 1 382 | 55.7 % |
| Haut-Uélé | 460 | 204 | 44.3 % |
| Tshopo | 92 | 27 | 29.3 % |
| Bas-Uélé | 13 | 4 | 30.8 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud-Ubangi | 2 | 1 | 50.0 % |
| Nord-Ubangi | 6 | 1 | 16.7 % |
| **total** | **10 467** | **5 103** | **48.8 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted in the script). Tshopo is
carried from 29 October (no new case 30–31 Oct); Bas-Uélé from 9 October; South Kivu from May;
Sud-Ubangi from 22 September.

### 1.1 In-repo data corrections applied

* **2026-10-07** — both cells blank; INSP sitrep **n°146** gives **8 787 / 4 242** (quoted verbatim in
  `spread_summary.json`). Asserted blank in the raw CSV before being filled.
* **2026-10-08** — both cells blank; INSP sitrep **n°147** gives **8 845 / 4 275**. Same assertion.
* **2026-10-30 (deaths) — the gap flagged in the runtime contract.** INSP sitrep **n°169** does give a
  cumulative death figure for that day, **5 372**, but it is on a *different track*: it incorporates
  the 29 October Ituri data-harmonisation (+314, §1.2). INSP's own next report (n°170, 31 October)
  reverts to the unharmonised track — 5 026 (29 Oct) + 32 (30 Oct) + 45 (31 Oct) = **5 103** — and the
  provincial table at 31 October reconciles to 5 103 exactly. The blank cell is therefore repaired on
  the **unharmonised** track as **10 414 / 5 058** (= 5 026 + 32), and the +314 is carried explicitly
  as a model parameter (`g`, §4.5) and a backfill credit (`r_g`, §7) rather than being smuggled into
  the series. The script asserts the repaired value.

Rows are still absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the incidence
reconstruction of §3 interpolates the cumulative linearly across those eight days (the script prints
the list and asserts that none falls on or after 25 October). **The anchor window itself (25–31
October) has no gaps at all** — all seven days carry an itemising sitrep (n°164–170).

### 1.2 The one substantive new event: the 29 October Ituri data-harmonisation

This is the most important new piece of evidence since the previous run, and it is the reason the
death side moves.

`context_summary.json` entry 342 (`surveillance_data_quality`, Ituri Province, 2026-10-29, sources
INSP and Africa CDC): *"A retrospective data-harmonisation exercise has rewritten the mortality series
of the epicentre: INSP reports that the exercise carried out on 29 October 2026 between the national
data-management pillar and the provincial incident-management system of Ituri **affects the data
reported for 97 % of the province's health zones and raised the province's cumulative deaths from
3 436 to 3 750**, bringing the national cumulative death total to 5 372, so the province's series and
the indicators derived from it are not comparable with those published in earlier situation reports.
**Africa CDC carries the revision into its continental brief of 1 November 2026**, reporting that the
harmonisation of 29 October 2026 raised Ituri's cumulative deaths from 3 436 to 3 750 and the national
case fatality rate to 51.6 %."*

Four facts about it that drive how it is used:

1. **It is deaths-only.** Ituri's *case* count moved 7 346 → 7 380 on 30 October, which is exactly the
   day's 34 new confirmations. No case was added. So the 314 are deaths of people already inside the
   confirmed-case count whose death had not reached the national cumulative — an outcome- and
   aggregation-ascertainment loss, not a newly discovered epidemic.
2. **It is large.** 314 / 3 750 = **8.37 %** of Ituri's harmonised cumulative deaths; Ituri holds
   **68.25 %** of national confirmed deaths at the anchor.
3. **It was withdrawn the next day.** Sitrep n°170 (31 Oct) reverts to 5 103, and the provincial table
   reconciles to that figure. ECDC's vintage published 30 October (data to 28/29 October) carries
   4 992, not the harmonised track.
4. **But it is externally carried.** Africa CDC's continental brief of 1 November 2026 reproduces the
   revision. So the figure is not a one-report typographical artefact.

It is therefore modelled as (i) a measured **national aggregation loss** `g` on the published death
count (§4.5) and (ii) a large, mostly **recoverable** item through `r_g` (§7). Those two moves partly
offset for deaths and do not offset at all for cases, which is the main reason the case/death gap
widens this run.

### 1.3 Source reconciliation

1. **The itemised death flow reconciles EXACTLY.** Over the seven days the sitreps itemise
   175 community deaths + 87 intra-CTE deaths = **262**, and the cumulative moves 4 841 → 5 103 =
   **+262**. The script asserts this. (Last week carried a +1 death residual.)
2. **The case flow is 3 short, and the 3 are identified.** The sitreps itemise 500 new confirmations;
   the cumulative moves +503. The difference is **Nord-Ubangi's cumulative rising 3 → 6 on 28 October
   with no new case in the 24-hour columns and no date given**, Yakoma health zone appearing for the
   first time with 3 confirmed cases. That is a retrospective case backfill item, and the script
   asserts the residual is exactly 3. The **10 Nord-Kivu cases of 21 October** that last week's run
   flagged as unreconciled have still not entered the cumulative.
3. **External corroboration is exact and recent.** ECDC's event page *"Updates for Ebola disease
   outbreak caused by Bundibugyo virus — Multi-country — 2026"*
   (<https://www.ecdc.europa.eu/en/public-health-events/2026-EIP-00026>, retrieved 2026-11-03)
   publishes **10 141 / 4 928** (update of 28 Oct), **10 193 / 4 960** (29 Oct) and **10 274 / 4 992**
   (30 Oct) — exactly the CSV's 2026-10-26, -27 and -28 rows. Earlier vintages in the same table
   (9 552/4 602, 9 455/4 561, 9 277/4 478, 9 212/4 441, 9 144/4 410) likewise reproduce CSV rows to
   the unit. *Those web figures are quoted only as corroboration; every count used in this forecast is
   the in-repo one.* **Retrospective revision of the national series is therefore excluded up to
   28 October**, which is why the ordinary (non-harmonisation) part of the backfill credit stays small.
4. **A web check on 2026-11-03 found no WHO external situation report 24** and no newer
   outbreak-specific ascertainment estimate (§6).

Residual divergences carried as uncertainties rather than reconciled away:

1. **WHO still publishes no community/treatment-facility death split.** ρ's WHO term is now **three
   vintages stale** (§4.1).
2. **Burial-alert denominators mix new and carried-over alerts, and this week the carry-over is
   large and explicitly named** (Ituri "including 23 / 12 / 10 postponed"; Nord-Kivu 28 Oct "71 alerts
   (36 postponed from the previous day)"; Nord-Kivu postponements 37 → 40 → 40 → 42 → 48 across the
   window). This is handled by an explicit two-branch denominator design (§4.3) rather than ignored.
3. **Provincial coverage of the pillar tables keeps moving.** Ituri transmitted no alert or burial
   data at all on 25 October; Haut-Uélé transmitted none on 26 October and reported from only 4 of its
   7 affected health zones on every other day (5 of 7 on 31 Oct); Tshopo published no burial data on
   30 October and no alert denominator on 31 October; Bas-Uélé's point-of-control reporting
   completeness ran 45.5–64 %, South Kivu's 55.6 %.
4. **Nord-Kivu's community pillar repeated 364/650 verbatim on 26 and 27 October**, the same
   verbatim-repeat data-quality flag earlier runs recorded.
5. **Ituri's community-engagement/psychosocial pillar reported "only 15 of the 28 affected health
   zones (53.6 %) were covered" on all seven days**, an identical figure repeated seven times, which
   is a level reading rather than a daily measurement.

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/spread-summaries/spread_summary.json`;
`data/pharma-summaries/pharma_summary.json` was read and contained nothing bearing on ascertainment
this window.

---

## 2. Anchor period (25 – 31 October 2026, sitreps n°164 – n°170)

The anchor moved **seven days** (previous anchor 2026-10-24). **All seven days carry an itemising
sitrep.**

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|
| 25 Oct | n°164 | 96 | 40 | 6 | 479 | 10 060 | 4 887 |
| 26 Oct | n°165 | 81 | 28 | 13 | 383 | 10 141 | 4 928 |
| 27 Oct | n°166 | 52 | 20 | 12 | 474 | 10 193 | 4 960 |
| 28 Oct | n°167 | 78 | 18 | 14 | 488 | 10 274 | 4 992 |
| 29 Oct | n°168 | 77 | 20 | 14 | 430 | 10 351 | 5 026 |
| 30 Oct | n°169 | 63 | 23 | 9 | 439 | 10 414 | (5 058 / 5 372) |
| 31 Oct | n°170 | 53 | 26 | 19 | 421 | 10 467 | 5 103 |
| **7 days** | | **500** (cum +503) | **175** | **87** | **3 114** | | **+262** |

* incidence per day rose 412/6 = 68.67 → **503/7 = 71.86 cases/day (+4.6 %)**; deaths fell 39.83 →
  **37.43/day (−6.0 %)**. Per-day rates are used throughout, because the windows differ in length;
* **incremental CFR 262/503 = 52.09 %** (58.01 % last period) — the crude cumulative CFR still rises,
  48.59 → **48.75 %**;
* **intra-CTE confirmed deaths fell 96/6 = 16.00/day to 87/7 = 12.43/day (−22 %)** on a hospitalised
  census that was roughly flat (982 → 1 123 → 936 → 1 052 → 1 025 → 1 002 → **980** patients in
  isolation or in treatment centres, against ≈ 1 029–1 130 last week). Community deaths rose 24.0 →
  **25.0/day**;
* **community share of the period's confirmed deaths 175/262 = 66.79 %** (60.00 % last run) —
  *worse*, i.e. relatively more deaths now occur outside a treatment centre, where capture is weaker;
* **34.79 % of the period's new confirmations were community deaths confirmed only post mortem**
  (175/503, against 34.95 % last run) — essentially flat;
* provincial increments over the seven days: **Ituri +233 cases / +128 deaths (incremental CFR
  54.9 %)**, **Nord-Kivu +228 / +120 (52.6 %)**, Haut-Uélé +24 / +14 (58.3 %), Tshopo +15 / 0,
  Nord-Ubangi +3 / 0. **The two burden provinces swapped again** (Ituri 63.0 → 54.9 %, Nord-Kivu
  51.5 → 52.6 %), which removes last run's stated reason for raising λ;
* death weights for the period, used throughout §4: **Ituri 48.86 %, Nord-Kivu 45.80 %, Haut-Uélé
  5.34 %, Tshopo 0.00 %**;
* **Tshopo and Bas-Uélé reported zero confirmed deaths while their burial pillars collapsed** — Tshopo
  swabbed 3 of 37 alerted bodies across four days (0 of 6 on 28 Oct, 0 burials of 11 alerts on 29
  Oct), Bas-Uélé carried out no safe burial on 27, 29, 30 or 31 October. Death-weighting therefore
  gives them *zero weight precisely because they ascertain nothing*, which is the endogeneity §4.3
  corrects for.

---

## 3. Method and the delay-adjusted observed CFR

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate), both
defined against the **published** cumulative counts.

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

The identity is exact and assumption-free. An apparent CFR above the disease's expected CFR measures
how much *worse* case ascertainment is than death ascertainment — the "missed milder cases" signal. It
yields only the **ratio**, so `q` is built bottom-up from where deaths occur and how they are captured
(§4), `p` is recovered from the ratio (§5) and blended with an independent surveillance-funnel +
external-anchor prior (§6), and a final step credits back the share of the currently-missing stock
that retrospective reconciliation will still recover (§7). Everything is propagated by Monte Carlo.

*Note on the direction of `g`.* Because `p = q_gap × CFR_true/CFR_adj` and `CFR_adj` is computed from
the **published** death count, a national aggregation loss on deaths lowers `p` as well as `q`, by the
same factor. That is correct, not a double count: if the published death count misses 7 % of the
deaths the system already knows, then for a fixed true CFR benchmark the implied true case total is
7 % larger, so the published case count captures 7 % less of it. The algebra is identical whether one
works with published or locally-known deaths (shown in the script's construction of `q_gap`).

**Delay adjustment.** `CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed
cases from the repaired in-repo INSP series (cumulative linearly interpolated across the eight absent
reporting days) and `F` the CDF of the delay from *case report* to *death report*. Because a majority
of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and
death notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d), `w0` set to ρ (§4.1). **This is the step that stops deaths that have not yet occurred,
or not yet been reported, among recent cases from being read as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-11-03).
The regularised incomplete gamma function is implemented directly in the script (series + continued
fraction) because scipy is not available in this container.

* Crude CFR 5 103/10 467 = 0.48753 → **delay-adjusted CFR = 0.49534** at `w0 = 0.634, μ = 6 d`
  (0.4943 last run).
* Effective denominator **10 302 of 10 467 reported cases (98.42 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death.
* Sensitivity, printed by the script: **0.49068** (`w0 = 0.78, μ = 4`) to **0.50429** (`w0 = 0.48,
  μ = 9`).
* Sampled as **N(0.49534, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62
  (widened last run): 24.27 % of confirmed cases still have no recorded outcome and the
  resolved-outcome CFR is 64.37 %, essentially unchanged. The harmonisation sharpens this: if the
  +314 is real, the resolved-outcome CFR is (5 103+314)/(5 103+314+2 824) = **65.7 %** and the
  harmonised cumulative CFR is 51.75 %. That is carried in `g`, not in the centre of `CFR_adj`.

---

## 4. Death ascertainment (bottom-up) — `q`

Structure this run: `q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)`. The new factor is
`g` (§4.5); everything else keeps the form the previous five runs used.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 25 Oct | 40/46 = 87.0 % | `spread_summary.json` (n°164) |
| 26 Oct | 28/41 = 68.3 % | n°165 |
| 27 Oct | 20/32 = 62.5 % | n°166 |
| 28 Oct | 18/32 = 56.3 % | n°167 |
| 29 Oct | 20/34 = 58.8 % | n°168 |
| 30 Oct | 23/32 = 71.9 % | n°169 |
| 31 Oct | 26/45 = 57.8 % | n°170 |
| **Pooled itemised flow 25 – 31 Oct** | **175/262 = 66.79 %** (60.00 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 31 Oct** | **2 065/3 201 = 64.51 %** (1 890/2 939 = 64.31 % last run, + 175/262) | arithmetic |
| **WHO, week 28 Sep – 4 Oct (STALE ×3)** | 150/224 = **66.96 %** | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.64511 × (5 103 − 1 707)) / 5 103 = (945.68 + 2 190.78)/5 103 = 0.61463
```

**ρ is the same documented, fixed blend the five previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.61463 (cumulative-consistent) + 0.22 × 0.66794 (current flow) + 0.13 × 0.66964 (WHO week)
  = 0.39951 + 0.14695 + 0.08705 = 0.63351  →  0.634
```

→ **ρ ~ N(0.634, 0.058) truncated [0.46, 0.82]**, against 0.617 last run. The sd is **widened**
0.055 → 0.058: INSP's flow moved **6.8 points** in one week (60.00 → 66.79 %), its largest single-week
move of the outbreak, and WHO's term — the only independent measurement of the same quantity — is now
three vintages stale and cannot be checked at all.

*Independent corroboration of the sub-category.* Nord-Kivu's case-management block publishes the share
of patients cared for outside a CTE/CT directly: **163/536 (30.4 %)** on 26 Oct, 160/523 (30.6 %),
154/508 (30.3 %), 188/546 (34.4 %), 145/506 (28.7 %) and **143/501 (28.5 %)** on 31 Oct, against
29.7 % on 24 October. Flat. It is noted, not added to the blend, to avoid double-counting deaths
already inside INSP's daily split.

### 4.2 `a` — capture inside a CTE

Near-complete: those patients are already confirmed inpatients with recorded outcomes. →
**Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**, unchanged across all runs.

### 4.3 `s` — capture probability of a death in the non-CTE stream

(alert raised → burial team reaches the body → post-mortem swab taken → tested.)

**The measurement design changes this run, for two reasons the data force.**

*Reason 1 — the denominator.* Previous runs used "alerts exactly as published, including carry-over".
This window the carry-over is both large and **explicitly named**: Ituri publishes "44 of 72 alerts,
**including 23 postponed**" (27 Oct), "66 of 93, **including 12 postponed**" (28 Oct) and "66 of 91,
**including 10 postponed**" (31 Oct); Nord-Kivu publishes "66 of 71 alerts **(36 postponed from the
previous day)**" (28 Oct). A body alerted on one day, postponed, and swabbed two days later counts
once in the numerator and twice in the denominator, so the published ratio is biased **down**. Two
branches are therefore computed and averaged:

* **branch A** — alerts exactly as published (prior runs' convention, biased down);
* **branch B** — alerts net of the carry-over the sitreps *name* as already counted
  (Ituri −45, Nord-Kivu −36; biased up, because undocumented carry-over remains).

*Reason 2 — the weighting.* Death-weighting is **endogenous**: a province that swabs nothing reports
no confirmed deaths and therefore receives zero weight. This window that is not hypothetical — Tshopo
swabbed 3 of 37 alerted bodies and reported **0** confirmed deaths, and Bas-Uélé carried out no safe
burial on four of seven days and reported **0** confirmed deaths. Both therefore get zero death
weight. An alert-weighted reading keeps them in.

| Province | swabs | alerts (A) | ratio A | alerts (B) | ratio B | prev week | note |
|---|---|---|---|---|---|---|---|
| **Ituri** (6 of 7 days; silent 25 Oct) | 311 | 491 | **63.34 %** | 446 | **69.73 %** | 66.82 % | burial completion 329/491 = **67.0 %** (was 66.3 %); 13 swab failures recorded on each of 29, 30, 31 Oct (16.7 % on 31 Oct); resistance to safe burial at Bambu, Mangala and Mandima (26 Oct) |
| **Ituri, body-reached denominator** | 115 | 147 | **78.23 %** | — | — | 77.14 % | published on 30–31 Oct only ("56 of 69", "59 of 78"); an **upper** reading, printed not used |
| **Nord-Kivu** (6 of 7 days) | 336 | 445 | **75.51 %** | 409 | **82.15 %** | 94.76 % | burial completion 328/445 = 73.7 %; postponements **37 → 40 → 40 → 42 → 48** (38 of the last at Beni); 100 % swab coverage on 29 Oct (47/47) and 30 Oct (51/51), 50.9 % on 26 Oct (55/108); three swab failures at Lubero and Mutwanga |
| **Haut-Uélé** (6 of 7 days; silent 26 Oct) | 26 | 29 | **89.66 %** | 29 | **89.66 %** | 80.00 % | only 4 of its 7 health zones transmitted on every day but 31 Oct (5 of 7); a family resistance prevented a burial at Isiro (31 Oct) |
| **Tshopo** (4 days with a denominator) | 3 | 37 | **8.11 %** | 37 | **8.11 %** | 16.67 % | **collapse**: 0 of 6 swabbed on 28 Oct "because the recommendations of the provincial decree were not implemented"; 11 alerts and no burial on 29 Oct; health-personnel strike and assaults on teams all week; 5 burials and 1 swab on 31 Oct (no alert denominator, excluded) |
| **Bas-Uélé** | — | — | — | — | — | — | no safe burial on 27, 29, 30, 31 Oct; 1–2 bodies swabbed at Ganga/Poko; providers' strike at Buta, Ganga and Viadana. No usable denominator; enters only as a qualitative downgrade |

```
death-weighted  A = 0.4886×0.63340 + 0.4580×0.75506 + 0.0534×0.89655 + 0×0.08108 = 0.70318
death-weighted  B = 0.4886×0.69731 + 0.4580×0.82152 + 0.0534×0.89655 + 0×0.08108 = 0.76484
alert-weighted  A = (311+336+26+3)/(491+445+29+37) = 676/1002 = 0.67465
alert-weighted  B = 676/921                                   = 0.73398
s_raw = mean of the four                                      = 0.71917   (prev run's 0.7704)
```

#### 4.4 Capture–recapture bound, demographic ceiling, and the margin

Ituri publishes two partially overlapping capture streams for deaths. On the four window days on
which **both** pillars publish death alerts (27, 28, 30, 31 October):

* **stream A** — safe-burial-pillar death alerts: 72 + 93 + 83 + 91 = **339**;
* **stream B** — community-engagement-pillar death alerts: 73 + 152 + 155 + 118 = **498**, reported
  from the pillar that covers only part of the province;
* swabs on the same four days: 58 + 58 + 56 + 59 = **231**.

**B/A was 0.60, 1.00, 1.11, 1.34, 1.83 in the five previous runs and is 1.47 now.** The overlap is not
published, so a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound** at
maximal nesting (`m = A` ⇒ `N̂ = B`) (technique: Polonsky JA, Böhning D, Keita M, et al., *Novel use of
capture-recapture methods to estimate completeness of contact tracing during an Ebola outbreak, DRC,
2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The **demographic plausibility ceiling**
introduced last run is kept unchanged: Ituri's population is about **5.00 million in 2026**
(4 392 200 in 2020, <https://en.wikipedia.org/wiki/Ituri_Province>, retrieved 2026-11-03, grown at
~2.2 %/yr) and DR Congo's crude death rate about **8.5 per 1 000 per year** (World Bank 2023,
<https://www.macrotrends.net/global-metrics/countries/cod/democratic-republic-of-congo/death-rate>,
retrieved 2026-11-03), giving 116.5 all-cause deaths per day province-wide and **466.2 over the four
days**. Stream B (498) still exceeds the whole province's all-cause mortality, so it cannot be a clean
capture of distinct deaths and is capped:

```
N̂ = min(498 Chapman, 466.2 all-cause) = 466.2
capped bound coverage = 231 / 466.2 = 0.49549      (uncapped would be 231/498 = 0.46386)
observed coverage     = 231 / 339   = 0.68142
conditioning gap      = 0.68142 − 0.49549 = 0.18592        (0.16710 last run)
margin = φ × gap × Ituri death weight = 0.3419 × 0.18592 × 0.48855 = 0.03106
s = 0.71917 − 0.03106 = 0.68811
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs so that the rule
reproduces that run's published flat margin from its own inputs.

→ **`s` ~ Beta(11.05, 5.01), mean 0.688 (90 % 0.490–0.858)**, against 0.737 (0.542–0.896) last run.
The target 95th percentile was 0.845; a two-parameter Beta pinned to the mean and the 5th percentile
achieves 0.858, which the script prints. The absolute lower tail widens again
(0.737 − 0.542 = 0.195 → 0.688 − 0.490 = 0.198) because the two denominator branches now differ by
6 points, where last week they differed by 0.1 point.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: with **no margin at all** `s` = 0.719, death factor **1.29×**; with the **uncapped**
Chapman bound `s` = 0.683, **1.34×**; on **branch A alone, death-weighted** (strictly the previous
runs' convention) `s` = 0.703, **1.31×**; on **branch B alone, death-weighted** `s` = 0.765,
**1.24×**. The published 1.32× sits inside that range.

### 4.5 `g` — national aggregation completeness (NEW this run)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that
appear in the **published national cumulative**. It is a different loss from `s` (field capture of
the body) and from `κ` (deaths never laboratory-confirmed at all), and until this week there was no
measurement of it. The 29 October Ituri harmonisation is that measurement.

```
Ituri gap rate            = 314 / 3 750 = 0.08373
Ituri share of national confirmed deaths at the anchor = 3 483 / 5 103 = 0.68254
1 − g = harm_real × 0.08373 × (0.68254 + e × 0.31746)
```

Two named judgement calls, both sampled:

* **`P_HARM_REAL` = 0.80** — the probability that the +314 reflects genuinely missing deaths rather
  than a counting error. *For:* the exercise is described as a formal reconciliation between the
  national data-management pillar and the provincial incident-management system covering 97 % of
  Ituri's health zones, and **Africa CDC carried it into its continental brief of 1 November 2026**.
  *Against:* INSP's own n°170 reverted the next day, and ECDC's 30 October vintage does not carry it.
  0.80 is the weight given to the "real" branch; the remaining 0.20 of draws set `g = 1` exactly.
* **`e` ~ Beta(2, 2)** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the
  31.75 % of national confirmed deaths outside Ituri, which no harmonisation has reviewed. Mean 0.5
  splits the difference between "the loss is an Ituri artefact" (`e` = 0) and "every province leaks at
  the same rate" (`e` = 1). Nord-Kivu carries 27 % of deaths and left 626 of 2 074 alerts unverified
  on one day last window; Tshopo and Bas-Uélé are on strike; but Ituri is by far the largest
  reconciliation surface, which is presumably why it was reviewed first.

→ **`g` median 0.9318, 90 % [0.9203, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5),
`g` = **0.9296**. The script prints the end-point sensitivities: `g` = 1.000 (harmonisation spurious)
→ death factor 1.32×, case factor 1.78×; `g` = 0.9163 (Ituri's rate applied nationally) → 1.33× and
1.88×.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed
and so excluded from the confirmed count. This is a **fixed** deficit, so it is diluted arithmetically
by the growth of the cumulative:

```
κ = 1 − 134.64 / 5 103 = 1 − 0.02638 = 0.97362
```

→ **κ ~ N(0.974, 0.028) truncated [0.86, 1.0]** (0.972 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies
a **true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.63351 × 0.97) / (0.36649 × 0.68811) = 0.61450 / 0.25217 = 2.43672
q_field  = κ · (a + s·R)/(1 + R) = 0.97362 × (0.97 + 0.68811 × 2.43672)/3.43672
         = 0.97362 × 2.64680/3.43672 = 0.97362 × 0.77013 = 0.74982
q_gap    = g · q_field = 0.92956 × 0.74982 = 0.69700     (MC median 0.7056)
```

→ **q_gap (current death gap) = MC median 0.706 (90 % 0.539–0.828)**, i.e. a current-gap death factor
of **1.42×**, against 0.789 / 1.27× last run. The death side worsened on three of five inputs: `g`
−0.070 (new, the dominant move), `s` −0.049, ρ +0.017 (which shifts weight onto the weaker non-CTE
stream), κ +0.002 (favourable), `a` unchanged.

---

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus = 32.8 %
(95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all species
pooled 60.6 %; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source:* Izudi J, Bajunirwe F, *Case
fatality rate for Ebola disease, 1976–2022: a meta-analysis of global data*, J Infect Public Health
2024;17(1):25–34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as
**N(0.328, 0.0367)** from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, CFR 54.8 %; but **ETC-treated
  confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and community-detected *confirmed*
  22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333. The cleanest
  illustration of the mechanism modelled here.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.12 → 1.11**, sampled as
**N(1.11, 0.12) truncated [0.85, 1.60]**. A small fall, reversing last week's small rise. A higher
CFR_true means *less* of the observed 48.8 % CFR has to be explained by missed mild cases, so a lower
λ pushes case underreporting **up**.

*Downward (why λ is trimmed)*
* **The two burden provinces swapped again.** Last run raised λ specifically because "both burden
  provinces rose together for the first time in six weeks", which removed the detection-signal
  discount. They did not stay together: Ituri's incremental CFR fell 63.0 → **54.9 %** while
  Nord-Kivu's rose 51.5 → **52.6 %**. The stated reason for last week's rise has evaporated.
* **Intra-CTE confirmed deaths fell 16.00 → 12.43/day (−22 %)** on a flat hospitalised census
  (≈ 1 000 nationally throughout), i.e. in-centre mortality *fell*.
* **Recoveries accelerated** 20.0 → **22.0/day (+10 %)**; the incremental CFR fell 58.0 → 52.1 %.
* **Ituri's bed occupancy stayed low** (34–41 % on every day), and a new transit capacity continued to
  come on line.

*Upward (why the fall is only −0.01)*
* **Three simultaneous strikes degrade care**: health personnel in Tshopo on every day 27–31 October
  (with "aggressions and threats against the response teams"), response providers at Buta, Ganga and
  Viadana in Bas-Uélé from 29 October, and Pawa's infection-prevention supervisors refusing to work
  for unpaid salaries (Haut-Uélé, 27 Oct). Ituri's Kasenyi treatment centre did not report on 30
  October because of a providers' strike.
* **Nord-Kivu's referral facilities evaluate badly**: CH Tinge (Kalunguta) 8 of 24 providers IPC-trained,
  no compliant triage, no emergency service, stockout of vital essential medicines, insufficient blood
  products (26 Oct); CH Rapha and CH Maman Muponyaji (Oicha) 5/24 and 5/25 trained, no running water,
  no oxygen, no blood products (27 Oct); CH Maboya and Matanda 3 of 27 trained with no absenteeism
  contingency plan (28–29 Oct); Anuarite health centre with no triage and stockouts of ORS, zinc,
  post-exposure kits and nutritional inputs (30 Oct); Mukuna and Matanda again on 31 Oct. Treatment
  centre occupancy stayed at **86–90 %** all week and **28.5–34.4 %** of Nord-Kivu's patients were
  cared for outside a CTE/CT.
* **Bas-Uélé still has no functional treatment centre**, with 38–124 suspected cases isolated in
  ordinary health facilities and the standard CTE at Buta still under construction; **Sud-Ubangi has
  no IPC-trained personnel at all** (25 Oct); a treatment-centre building was **burned at Bafwasende
  (Tshopo)** on 30 October.
* **The harmonisation implies a higher confirmed CFR** (51.75 % rather than 48.75 %). That is carried
  through `g` in the identity — it is a statement about death *ascertainment*, not about lethality —
  and is deliberately not also pushed into λ. §10.2 carries the tension.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → **1.11**. It continues to oscillate within
±0.02 of 1.11 and should be read as stable, not trending.

→ **CFR_true = 0.328 × 1.11 = 0.36408** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36408/0.49534 = 0.73501 (MC median 0.733, 90 % 0.556–0.946)**
(0.7431 last run), capped at 1 because a death must first be a case and post-mortem swabbing is the
principal death-capture route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q = 0.706 × 0.735 → MC median 0.510 (90 % 0.352–0.697)** (0.576 last run).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(3.96, 3.58), mean 0.525 (90 % 0.240–0.803)** — down from 0.550, as the net of four named
movements. The target 95th percentile was 0.770; the two-parameter Beta pinned to the mean and the
5th percentile achieves 0.803 (printed by the script). The 5th percentile is set at 0.240 so that the
absolute lower tail is held at last run's width (0.550 − 0.265 = 0.285 → 0.525 − 0.240 = 0.285).

```
strand 2 = 0.550  −0.015 (testing)  +0.010 (alert cascade)  −0.005 (community)  −0.015 (periphery)
         = 0.525
```

**(−0.015) Testing: throughput AND positivity both moved unfavourably — the exact mirror of last
week's double favourable move, and so the mirror credit.**

| Indicator | Anchor period 25 – 31 Oct | Previous week 19 – 24 Oct | Direction |
|---|---|---|---|
| **National samples analysed per day** | **444.9** (3 114 over 7 d) | 510.5 | **worse, −12.9 %** |
| **National test positivity** | **500/3 114 = 16.06 %** | 13.78 % | **worse** |
| Samples/day, three burden provinces | **429.1** (3 004 over 7 d) | 495.3 | worse, −13.4 % |
| Test positivity, three burden provinces | **485/3 004 = 16.14 %** | 14.03 % | worse |
| Test positivity, Ituri | 233/1 550 = **15.03 %** | 14.69 % | worse |
| Test positivity, Nord-Kivu | 228/1 344 = **16.96 %** | 12.90 % | worse |
| Test positivity, Haut-Uélé | 24/110 = **21.82 %** | 19.27 % | worse, tiny denominators |

Last run restored the standard +0.015 credit because both legs moved favourably for the first time in
five weeks and said explicitly that it was "not enlarged beyond the standard credit because the
laboratory signal has now failed to persist four weeks in a row". It did not persist a fifth: both
legs reversed. The symmetric **−0.015** is applied. The absolute level still matters more than the
direction: 16.1 % positivity on ~445 samples/day against a laboratory capacity WHO puts at **over
5 000 samples/day across 26 laboratories** (report 23, 19 Oct) means the testing net is nowhere near
saturating the infection stream. A **pre-stockout of Ebola buffer reagent** was reported in Tshopo on
29 October.

The testing signal deserves its weight because it is nearly free of denominator problems: the
provincial positive counts reconcile to the provincial case increments day by day.

**(+0.010) The alert cascade improved, chiefly on verification.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Alert verification (INSP, pooled, 6 days)** | 21 454/21 774 = **98.53 %** | 92.31 % | **much better** (100 % on four of six days) |
| **Contact follow-up (INSP, pooled)** | 205 652/240 979 = **85.34 %** | 84.61 % | better (95 % is the stated threshold) |
| **Alert volume** | 23 613 over 7 d = **3 373.3/day** | 3 223.9 → 3 407.5/day | flat (−1.0 %; **+6.5 %** excluding 25 Oct, on which Ituri transmitted nothing) |
| **Investigation of validated suspects** | 3 183/3 457 = **92.07 %** | 92.57 % | flat (**94.79 %** excluding 25 Oct) |
| **Transfer of validated suspects to a CT/CTE** | 1 707/3 457 = **49.38 %** | 49.74 % | flat |
| **Nord-Kivu IPC rings opened** | 142/199 = **71.4 %** (24/60, 33/37, 24/25, 16/24, 23/27, 22/26) | 59/101 = 58.4 % | better |
| **Ituri household decontamination** (3 days published) | 155/179 = **86.6 %** (53/66, 28/39, 74/74) | 86.3 % | flat |

Against that: Ituri's own alert and burial data **did not reach the national table at all on 25
October**, and Nord-Kivu left 100 of 107 uninvestigated suspects on that day and 86 of 99 on 30
October. Verification is the clearest single improvement and the net credit is the standard
**+0.010**.

**(−0.005) The community and post-mortem streams were close to a wash, with the death-location signal
going the wrong way.**

* **The community share of confirmed deaths rose 60.00 % → 66.79 %** — relatively more deaths now
  occur outside a treatment centre, i.e. in the stream whose capture probability `s` is 0.69 rather
  than 0.97.
* **Post-mortem-only confirmations 34.95 % → 34.79 %** — flat. Still more than a third of
  confirmations are of people never detected alive.
* **Nord-Kivu's community-alert notification rose 61.5 % → 65.95 %** (2 572 of 650 × 6 expected; daily
  56.0, 56.0, 60.0, 81.8, 63.4, 78.5 %) — better, but 26 and 27 October repeat 364/650 verbatim.
* **Ituri's community-engagement pillar published death alerts on only four of seven days** (315/73,
  455/152, 399/155, 295/118), and its psychosocial coverage stuck at **15 of 28 affected health zones
  (53.6 %)**, the identical figure on all seven days.
* **Only 15 of Ituri's 36 health zones (41.7 %) know the reporting mechanism** (27 Oct, unchanged),
  and in **Nord-Kivu only 3–6 of 34 (8.8–17.6 %)** do — a new and very low reading.

**(−0.015) The periphery degraded, and the new failure mode is industrial action and violence.**

* **Health-worker and provider strikes in three provinces.** Tshopo's health personnel struck on every
  day from 27 to 31 October, INSP attributing to the strike *"together with the aggressions and
  threats against the response teams"* a contact-follow-up rate of **44.5 %, 69.0 %, 68.6 %, 73.2 %
  and 73.0 %**, the lowest in the country every day; Bas-Uélé's response providers struck at Buta,
  Ganga and Viadana from 29 October, stopping rings and burials and cutting point-of-control reporting
  completeness to 64 %; Pawa's IPC supervisors in Haut-Uélé refused to work for unpaid salaries.
* **Violence against the response infrastructure.** A hut and its hand-washing device were **burned at
  the Maboya point of control** (Kalunguta, Nord-Kivu) overnight 29–30 October; **a building of the
  Bafwasende Ebola treatment centre was burned** (Tshopo, 30 Oct); Butuhe (Nord-Kivu) has been closed
  since 26 September — **five weeks** — and Avakubi (Ituri) remained non-functional for insecurity
  throughout; threats persisted against providers on the Butembo axis.
* **A community refusing surveillance outright.** The community of **Bolebole (Pawa and Wamba, Haut-
  Uélé) refuses the activation of the points of control on both banks of the river and threatens the
  teams** (28 Oct), repeated 29 Oct; an ambulance is lacking on the same axis.
* **Confirmed cases at large.** **Two confirmed cases absconded at Bafwasende (Tshopo) on 26 October
  and were still absconded on 31 October** — recorded on every one of the six subsequent days; a
  confirmed case absconded from isolation at the HGR Wapinda (Nord-Ubangi, 25 Oct); two patients were
  discharged against medical advice at Mabalako (31 Oct).
* **Transfers from points of control stayed low**: 0/2 (25 Oct, no ambulance), 3/7 (26 Oct, two
  refusals and two without an ambulance), 2/5 (27 Oct), 1/3 (28 Oct), 1/4 (30 Oct, three travellers
  refused transfer at Bela), 4/4 (31 Oct).
* **Bodies escaping ascertainment at the border**: on 31 October **"none of the four bodies
  intercepted was swabbed or secured"**; a body repatriated from Burundi was notified at Kavimvira
  (South Kivu) on 28 October **without any swab being taken**.
* **Screening refusal broadened geographically while falling in intensity.** Ituri 4 028 (2.6 %) and
  4 716 (2.8 %) travellers refused screening on 25–26 October, against the 29.8 % and 39.1 % recorded
  at two individual Ituri control points last week; **Sud-Ubangi 335 of 2 237 (15 %) refused, 23.4 %
  at Akula**, giving the country's lowest screening coverage (85 %); **Nord-Kivu 1 826 travellers
  (1.98 %) refused handwashing** and Tshopo 0.9 % refused screening — the first refusals recorded in
  those two provinces. Nationally 97–98 % were screened.
* **Geographic expansion resumed**: Yakoma (Nord-Ubangi) entered the cumulative table on 28 October
  with 3 cases and no date, taking the national count 66 → 67 health zones.
* Offsetting: no ninth province; Haut-Uélé's burial pillar improved; a new ambulance dedicated to the
  points of entry arrived in Nord-Kivu.

**External ascertainment anchors.** A web check on 2026-11-03 found **no newer outbreak-specific
ascertainment estimate**; the set is unchanged and another week older. Their level adjustment
(−0.025 for the Africa CDC / INRB / Imperial estimate) is already inside the 0.550 this run starts
from.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
  (21 Aug 2026); <https://news.cgtn.com/news/2026-08-22/DR-Congo-Ebola-cases-top-5-200-Africa-CDC-warns-outbreak-far-larger-1POb7AKAJwc/p.html> (22 Aug 2026).
* **WHO (Chikwe Ihekweazu), July 2026** — *"at least two to four times the number of cases that we
  have found"*, i.e. 0.25–0.50.
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×"
  the confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516
  reported suspected cases; >1 000 not excluded.
  <https://www.imperial.ac.uk/media/imperial-college/medicine/mrc-gida/Report-ebola-update-20-05-2026.pdf>
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×**
  reported cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally
  symptomatic ones this forecast excludes, §10.10).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 31 October the confirmed count rose roughly
hundredfold and the laboratory network reached 26 sites.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**, so *"most cases are occurring outside known transmission chains"*.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak, *"the
  actual incidence is substantially greater than reported count"*; R₀ moves 3.26 → 8.90 depending only
  on whether suspected cases are counted. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified 99 %
  of case-patients with any contacts but only **48–49 %** of case-patients with infected contacts.
* **Gignoux E, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014 capture–recapture: reporting
  ≈ **0.26 (0.20–0.37)**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  community burials: 0.27–0.68 in October 2014 rising to **≥ 0.83 by 30 March 2015**.
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.5100 + 0.35 · ln 0.525) = 0.5152   (MC median 0.5078)
```

→ **p_gap (current case gap) = MC median 0.508 (90 % 0.358–0.664)**, a current-gap case factor of
**1.97×** (1.74× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a
provincial database today and reconciled into the national count next week is **late-reporting
backfill — the other agent's task, not this one** — so a share of the currently-missing stock is
credited back. This single step is what makes the two estimands disjoint. **This run the credit is
split by metric for the first time, because the evidence is now metric-specific.**

**Cases — a small, ordinary credit.** `β_cases ~ Beta(1.13, 19.47), mean 0.055, median 0.041
(90 % 0.004–0.153)`, up from the 0.050 the previous run applied to both metrics.

*Stock–flow calibration.* The window's only case-side reconciliation items are the **3 Nord-Ubangi
cases** added to the cumulative on 28 October with no date, and the **10 Nord-Kivu cases of 21
October** that have still not entered the cumulative — about 13 cases against a missing stock of
`10 467/0.5078 − 10 467 ≈ 10 145` cases ⇒ a mechanical `β ≈ 0.001`. β is held far above that because
(i) the flow is demonstrably lumpy — the 22 July Ituri/Nord-Kivu database integration moved cases
2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii) end-of-outbreak retrospective review
has recovered cases before in this very outbreak (45 previously unnotified community deaths at
Mongbwalu). The 0.005 rise over last run reflects the channel reopening after fourteen quiet weeks.

**Deaths — a structured, much larger credit, because the window produced a quantified, already-
published pending item.** Rather than a single β, the missing death stock is split:

```
D_true          = D_pub / q_gap                       (5 103 / 0.7056 → ≈ 7 232 at the median)
aggregation bucket = D_pub × (1/g − 1)                (≈ 387 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 742 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(5.42, 1.35), mean 0.80, median 0.83 (90 % 0.52–0.98)`** — the share of the aggregation
  bucket that reconciliation will eventually publish. It is high because those deaths **were already
  published once** (INSP n°169) and **carried by Africa CDC's brief of 1 November 2026**; it is not
  1.0 because INSP reverted the next day, ECDC's 30 October vintage does not carry the revision, and
  only Ituri has been reviewed.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the
  ordinary low rate.

This yields an **effective death backfill credit of median 0.163 (90 % 0.019–0.317)**, against the
0.037 median the previous run applied — the entire increase traceable to the harmonisation. The
script prints the end points: with **no credit at all for the harmonised deaths** (`r_g` = 0) the
death factor is **1.41×**; with **full recovery** (`r_g` = 1) it is **1.32×**.

**Why the asymmetry is justified.** The harmonisation added **no cases**. Its effect on the case side
is therefore purely inferential — it raises the estimated true death total and hence, at a fixed true
CFR, the estimated true case total — and there is no corresponding recoverable case stock to credit
back. So the same event worsens the case estimate permanently while worsening the death estimate only
temporarily. That is the main reason the death:case ascertainment ratio widens this run.

---

## 8. Results

```
p_DRC  MC median 0.536      (p_gap 0.508 + β_cases credit)
q_DRC  MC median 0.755      (q_gap 0.706 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.536** (0.419–0.654) | 0.387–0.686 | **1.87×** (1.53–2.39 / 1.46–2.58) |
| **deaths** | **0.755** (0.629–0.849) | 0.589–0.870 | **1.32×** (1.18–1.59 / 1.15–1.70) |

Equivalently `underreporting_rate` medians **0.464** (cases, 80 % 0.346–0.581) and **0.245** (deaths,
80 % 0.151–0.371).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **19 540** (90 % 15 250–27 050) ⇒ ≈ **9 080 cases never captured**;
true deaths ≈ **6 760** (90 % 5 870–8 670) ⇒ ≈ **1 660 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **35.3 %** (MC median, 90 % 26.2–44.3 %),
close to the benchmark 32.8 % × 1.11 = 36.4 % by construction of the identity (the small shortfall is
the asymmetric backfill credit, which adds relatively more to the death numerator than to the case
one) — while the *observed* confirmed CFR of 48.8 % is fully explained by ~46 % of cases and ~25 % of
deaths never being captured. The implied true-case total sits above the 10 000–15 000 range Africa
CDC's INRB/Imperial modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this
estimate is more optimistic than that model's *rate* but consistent with its *level* having grown with
the confirmed count (5 105 → 10 467 confirmed over ten weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.41× better than cases** (was 1.37×)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial
with a post-mortem swab — that operates even when the person never sought care. Over the anchor period
Nord-Kivu swabbed every one of the bodies it alerted on 29 and 30 October (47/47 and 51/51) and 336 of
445 published alerts overall; Ituri swabbed 311 of 491 published alerts, and 115 of the 147 bodies
(78.2 %) it reported actually reaching on the two days that publish that denominator; Haut-Uélé 26 of
29. A corpse in a monitored health zone is usually
swabbed. A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period only **49.4 %** of validated suspects were transferred to a CT/CTE at all, contact
follow-up ran at **85.3 %** against a 95 % threshold with Tshopo at 44.5–73.0 % under a strike, the
national test positivity was **16.1 %** on ~445 samples/day against a capacity of >5 000, Bas-Uélé
isolated 38–124 suspects in ordinary health facilities for want of a treatment centre, two confirmed
cases were absconded for six consecutive days, a community refused point-of-control activation
outright, and — most directly — **34.8 % of the period's confirmations were of people confirmed only
after they had died**. Mild and moderate illness is invisible to that funnel. Independently, CDC's
MMWR records that only **15–20 % of newly confirmed cases had been previously identified as contacts**.

The ratio widened 1.37 → 1.41× almost entirely because of the harmonisation's asymmetry (§7): the same
event is a *recoverable* loss on the death side and an *irrecoverable* inference on the case side.

---

## 9. What changed since the 2026-10-27 prior, and why

| Item | 2026-10-27 | 2026-11-03 | Why |
|---|---|---|---|
| Anchor | 2026-10-24, 9 964 / 4 841, crude CFR 48.59 % | **2026-10-31, 10 467 / 5 103, crude CFR 48.75 %** | the series advanced seven days; the same two blank cells (10-07, 10-08) remain, plus the new 10-30 deaths gap, repaired on the **unharmonised** track (§1.1) |
| Data completeness of the window | 6 of 6 days itemised; a 10-case / 1-death Nord-Kivu gap | **7 of 7 days itemised**; **deaths reconcile EXACTLY** (262 = 262); cases +3, identified as Nord-Ubangi's undated Yakoma entry | the only residual is named and tiny |
| External corroboration | WHO ext. report 23 and ECDC, exact to 20 Oct | **ECDC's event page reproduces 10 141/4 928, 10 193/4 960 and 10 274/4 992** (updates of 28–30 Oct) — exactly the CSV's 26–28 Oct rows. **No WHO report 24** | revision excluded to 28 Oct, so the *ordinary* backfill credit stays small |
| **The 29 Oct Ituri data-harmonisation** | — | **NEW: +314 deaths, 97 % of Ituri's health zones, carried by Africa CDC on 1 Nov, withdrawn by INSP on 31 Oct** | the substantive new evidence of the run; becomes `g` (§4.5) and `r_g` (§7) |
| Incidence | 412 over 6 d = 68.67/d; deaths 39.83/d | **503 over 7 d = 71.86/d (+4.6 %)**; deaths **37.43/d (−6.0 %)** | per-day rates |
| Incremental CFR | 58.0 % (Ituri 63.0, N Kivu 51.5 — both rose) | **52.1 %** (Ituri **54.9**, N Kivu **52.6**) | **they swapped again**, removing the stated reason for last week's λ rise |
| Geography | 66 of 178 HZ, 8 provinces | **67 of 178 HZ, 8 provinces** — Yakoma (Nord-Ubangi) new | expansion resumed |
| **ρ (non-CTE share of deaths)** | 0.617 | **0.634** | INSP's flow rose 60.00 → **66.79 %**, its largest single-week move of the outbreak, pulling the pooled value 64.31 → 64.51 % and the cumulative-consistent term 0.6117 → 0.6146; WHO's term carried forward **stale ×3**. Same fixed blend (0.65/0.22/0.13), so the move is data, not rule; sd **widened** 0.055 → 0.058 |
| **`s` (non-CTE death capture)** | 0.737 (0.542–0.896) | **0.689 (0.490–0.858)** | raw 0.7704 → **0.7192**: Ituri 66.8 → **63.3 %** (A) / **69.7 %** (B), Nord-Kivu 94.8 → **75.5 %** (A) / **82.2 %** (B) with postponements 37 → 48, **Tshopo 16.7 → 8.1 %** under a health-worker strike, **Bas-Uélé's burials stopped** by a providers' strike. For: Haut-Uélé 80.0 → **89.7 %** |
| **Measurement design for `s`** | one observed and one conservative branch, death-weighted | **2 × 2: published vs carry-over-netted denominators × death- vs alert-weighting, averaged** | the sitreps now *name* the carried-over alerts (Ituri 45, Nord-Kivu 36), and death-weighting gave **zero weight to the two provinces whose burial pillars collapsed** precisely because they ascertained no deaths |
| Margin rule | responsive, φ × gap × weight, N̂ capped at the demographic ceiling = 0.0330 | **same rule, same φ, same cap** = 0.03106 | B/A fell 1.83 → **1.47** but stream B (498 over 4 days) still exceeds Ituri's whole all-cause mortality (466), so the cap still binds |
| **`g` (national aggregation completeness)** | not modelled (implicitly 1) | **median 0.932, 90 % [0.920, 1.000]** | **new**: the harmonisation is the first measurement of deaths known locally but absent from the published national cumulative |
| κ | 0.972 | **0.974** | computed, not set: a fixed deficit of 134.6 deaths diluted by D 4 841 → 5 103 |
| λ (severity uplift) | 1.12 | **1.11** | the burden provinces **swapped back**, intra-CTE deaths **−22 %/day** on a flat census, recoveries **+10 %**, incremental CFR 58.0 → 52.1 %. Held to −0.01 because strikes in three provinces and Nord-Kivu's failing referral facilities push the other way |
| Delay-adjusted CFR | 0.4943 | **0.49534** | the crude CFR rose and `w0` (= ρ) rose; effective denominator 98.42 %. Upper truncation **held** at 0.62 |
| Case-funnel prior (strand 2) | 0.550 (0.265–0.821 fitted) | **0.525 (0.240–0.803 fitted)** | **−0.015** testing (throughput −12.9 % **and** positivity 13.78 → 16.06 %, the exact mirror of last week); **+0.010** cascade (verification 92.3 → **98.5 %**, follow-up 84.6 → 85.3 %, rings 58.4 → 71.4 %); **−0.005** community (community share of deaths 60.0 → **66.8 %**, against NK alert notification 61.5 → 66.0 %); **−0.015** periphery (**strikes in Tshopo, Bas-Uélé and Pawa**, a control point and a treatment-centre building **burned**, Bolebole refusing control points, two confirmed cases absconded for six days, four intercepted bodies unswabbed on 31 Oct) |
| External anchors | Africa CDC/WHO/BlueDot/ECDC/Imperial | unchanged; a web check on 3 Nov found **no newer estimate** and **no WHO report 24** | they keep the lower tail wide, not the level |
| Backfill credit | single β = 0.050 for both metrics | **split: β_cases 0.055 (median 0.041); deaths structured, effective median 0.163** | the harmonisation is a *deaths-only*, already-published, externally-carried pending item; nothing comparable exists on the case side |
| **cases factor** | 1.72 (90 % 1.36–2.34) | **1.87 (90 % 1.46–2.58)** | current-gap factor 1.74 → **1.97×**: `g` and `s` drag `q_gap` down and the CFR identity carries that straight into `p`; strand 2 −0.025 adds the rest; λ −0.01 adds a little more |
| **deaths factor** | 1.25 (90 % 1.11–1.56) | **1.32 (90 % 1.15–1.70)** | current-gap factor 1.27 → **1.42×** on `g` and `s`, of which the structured backfill credit gives back about two thirds of the `g` part |
| death:case ascertainment ratio | 1.37× | **1.41×** | the harmonisation is recoverable for deaths and irrecoverable for cases |

**How the prior compared with what was observed, and what changed as a result.** The 2026-10-27 run
is not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture
line list exists for this outbreak — so it can only be checked against the mechanisms it named. Six of
its calls can be assessed:

* It restored the **+0.015 testing credit** because both legs moved favourably "for the first time in
  five weeks", while warning that "the laboratory signal has now failed to persist four weeks in a
  row". **It did not persist a fifth week**: throughput fell 12.9 % and positivity rose 2.3 points.
  The symmetric −0.015 is applied, and the asymmetry warning is now recorded in both directions.
* It raised λ to 1.12 specifically because **"both burden provinces' incremental CFRs rose together
  for the first time in six weeks"**, removing the swap discount. **They swapped again** (Ituri
  63.0 → 54.9 %, Nord-Kivu 51.5 → 52.6 %), and intra-CTE deaths fell 22 % on a flat census. λ returns
  to 1.11.
* It cut `s` to 0.737 on a weakening burial pillar and said that was "the first fall in `s` in three
  runs". **The pillar weakened again**, in three of the four measured provinces, and Bas-Uélé's
  stopped altogether under a strike. `s` falls to 0.689.
* It set **β = 0.050 for both metrics by judgement**, noting under uncertainty §10.4 that "β for
  deaths is a judgement, not a measurement" and under §10.5 that "if the parallel late-reporting task
  finds a materially larger pending stock than the ≈42–63 cases assumed here, β is too small". **That
  uncertainty materialised on the death side, exactly**: a 314-death pending stock appeared, five
  times larger than the whole assumed pending stock, and it is deaths-only. β is therefore split by
  metric and the death credit is rebuilt from the measured bucket.
* It noted that **"nearly a quarter of confirmed cases have no recorded outcome"** and that the
  resolved-outcome CFR of 64.4 % might mean "CFR_adj is too low", carrying this as a widened upper
  truncation rather than in the centre. **The harmonisation is precisely that mechanism surfacing**:
  314 deaths of already-counted cases, raising the harmonised national CFR to 51.6 %. Rather than
  moving CFR_adj's centre, the finding is modelled where it belongs — as a death-ascertainment loss
  `g` — because it is a recording failure, not a lethality signal.
* It said the capped capture–recapture bound and the margin rule were "the single most influential
  judgement on the death side" and listed the weighting as averaged away (§10.11). **The weighting
  problem became material** when Tshopo and Bas-Uélé reported zero deaths while swabbing almost
  nothing; the 2 × 2 design of §4.3 is the response.

Net direction of travel: **both sides worsened, and for the first time the biggest single driver is a
measurement rather than a trend — the epicentre's own data-harmonisation showed the published death
series was missing about 8 % of the deaths its health zones already knew about. That loss is largely
recoverable for deaths (so the death factor moves only 1.25 → 1.32×) and not recoverable at all for
cases (so the case factor moves 1.72 → 1.87×). Underneath it, the burial pillar weakened in three of
four measured provinces, industrial action stopped surveillance outright in three provinces, and the
laboratory signal reversed.**

---

## 10. Main uncertainties

1. **`g` and the harmonisation are the dominant new uncertainty, and the evidence is contradictory.**
   INSP published +314 on 30 October, withdrew it on 31 October, and Africa CDC carried it on 1
   November while ECDC's 30 October vintage did not. `P_HARM_REAL` = 0.80 and the extension
   `e ~ Beta(2,2)` are judgements, not measurements. The script prints the end points: if the
   harmonisation is spurious (`g` = 1) the factors are **1.78 (cases) and 1.32 (deaths)**; if Ituri's
   gap rate holds nationally (`g` = 0.916) they are **1.88 and 1.33**. The *case* side is far more
   sensitive to `g` than the death side, because the death side gets most of it back through `r_g`.
   **If next week's sitreps re-absorb the 314 into the national cumulative, this run's `g` was right
   and its `r_g` was right; if they never mention it again, `g` should fall back towards 1.**
2. **λ remains the single most influential assumption on the case side.** The script prints the
   sensitivity: at λ = 1.00 the case factor is **1.98**, at 1.11 it is **1.87**, at 1.25 it is
   **1.73**. If BDBV in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's
   2012 Isiro 54.8 %), `p/q → 1` and case underreporting collapses towards the death figure. There is
   a live tension here: the harmonisation implies a confirmed CFR of 51.8 %, which a reader could take
   as evidence for a higher λ. This forecast deliberately routes it through `g` instead, on the ground
   that it is a recording failure among already-confirmed cases, not a lethality measurement. Taking
   it as λ evidence instead would move the case factor down, towards 1.75.
3. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases
   is the closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
4. **`s`'s measurement design changed, and the two denominator branches now disagree by 6 points.**
   Branch A (published alerts) double-counts carried-over bodies and is biased down; branch B removes
   only the carry-over the sitreps happen to name and is biased up. Nord-Kivu is the extreme case:
   75.5 % on A, 82.2 % on B, and 100 % on the two days (29 and 30 Oct) when alerts and bodies
   coincided. The script prints branch A alone (death factor **1.31×**) and branch B alone (**1.24×**)
   as well as the no-margin (**1.29×**) and uncapped-bound (**1.34×**) alternatives. The published
   1.32× sits at the pessimistic end of that range because of the credit asymmetry, not because of
   `s`.
5. **The alert-weighting correction is itself a judgement.** Weighting by reported deaths gives
   Tshopo and Bas-Uélé zero weight precisely because they ascertain nothing — clearly wrong — but
   weighting by burial alerts over-weights provinces that generate many alerts per death. Averaging
   the two is a compromise with no external calibration.
6. **`r_g` is a judgement, not a measurement.** 0.80 rests on the single fact that the 314 were
   published once and carried by one external source. With `r_g` = 0 the death factor is **1.41×**;
   with `r_g` = 1 it is **1.32×**. **This parameter is the exact boundary with the late-reporting
   task: if that task finds the 314 are pending reconciliation, `r_g` should be near 1; if it finds
   they were an error, `g` should be 1 and both move.**
7. **The backfill split by metric is new.** Previous runs set β equal for both metrics by judgement.
   The split is justified by the harmonisation being deaths-only, but it means the two metrics are no
   longer symmetric in how the late-reporting boundary is drawn, and the case-side β remains a
   judgement held ~40× above its mechanical value.
8. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 540 of 10 467 (24.27 %) are
   neither dead nor recovered in the series, and the resolved-outcome CFR is 64.37 %. The delay
   adjustment corrects only the right-censoring of deaths. The harmonisation shows this pool really
   does contain unrecorded deaths. This is carried as a wider upper truncation on CFR_adj (0.62) and
   through `g`, not in CFR_adj's centre.
9. **The two Ituri death-alert streams almost certainly do not satisfy the capture–recapture
   assumptions.** The community pillar alerts all-cause deaths from part of the province at a rate
   (498 over four days) that still exceeds the whole province's all-cause mortality (466). A proper
   estimate needs the two line lists with their overlap, which the repository does not contain and
   which remains the single highest-value missing dataset here.
10. **The failure mode this week is industrial action and violence as much as logistics.** Health
    personnel on strike in Tshopo for five consecutive days with assaults on teams; response providers
    on strike at Buta, Ganga and Viadana; Pawa's IPC supervisors refusing to work unpaid; the Maboya
    control point and a Bafwasende treatment-centre building burned; Bolebole's community refusing
    control points and threatening teams; two confirmed cases absconded for six days; four intercepted
    bodies unswabbed on 31 October; Butuhe closed for five weeks and Avakubi non-functional. Strikes
    end; the surveillance they interrupt is lost permanently.
11. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
    symptomatic infections were included, ascertainment would be materially lower: Richardson ET, et
    al., PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed
    people in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %)
    of that village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this
    is not assessable and is deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2×
    *infection* multiplier is not comparable with the case multiplier reported here.
12. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (70.8 % of the caseload; swab/alert 63–78 % depending on denominator, psychosocial coverage
    stuck at 15 of 28 zones, only 15 of 36 zones knowing the reporting mechanism, Avakubi closed) to
    good-but-contested in Nord-Kivu (100 % swab coverage on two days but a 48-body postponement
    backlog, 86–90 % treatment-centre occupancy, 28–34 % of patients cared for outside a CTE, only
    3–6 of 34 zones knowing the reporting mechanism, a control point burned); to thin in Haut-Uélé
    (4 of 7 zones reporting, a community refusing control points outright); to essentially unmeasured
    in Bas-Uélé (no burials for four days, no treatment centre), Tshopo (3 of 37 bodies swabbed, a
    strike, a burned treatment-centre building, two absconded confirmed cases) and the three provinces
    absent from most tables (South Kivu, Sud-Ubangi and Nord-Ubangi).
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture, only the bound of §4.4; **no
    suspected-case denominator** — WHO ceased updating suspected cases in June 2026 and the CSV's
    `national_cumulative_suspected_cases` column is blank from 2026-08-09 (last value 1 282 on
    2026-08-08), so "suspected cases never tested" **cannot be quantified at all**, the one signal the
    task names that the permitted evidence simply does not support; no refreshed WHO community-death
    share (three vintages stale, and no WHO external situation report 24 exists at the cutoff); no
    age- or sex-specific ascertainment; and no direct measurement of care-seeking behaviour beyond the
    refusal, absconding, strike and attack incidents INSP happens to record.
14. **The external anchors remain the weakest-dated input, and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from May
    and June, and a web check on 3 November found nothing newer. A reader who treated any of them as
    current would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound.
    They are used to keep the lower tail wide, not to set the level.
15. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned
    to their mean and their 5th percentile, so their achieved 95th percentiles (0.858, 0.803, 0.153,
    0.976) differ from the targets (0.845, 0.770, 0.150, 0.970) where a two-parameter Beta cannot
    satisfy all three. The script prints target and achieved side by side. The effect is to make the
    upper tails of the reporting rates marginally more generous than intended, i.e. the published
    factors' *lower* bounds (1.46 cases, 1.15 deaths) are a touch lower than the stated targets would
    give.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows
  — **pass** (maximum published reporting rate 0.870, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error 1.1e-16 for the rates and 4.9e-3 for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns, byte-identical
  to `forecasts/underreporting/2026-10-27_full.csv`'s header); no `horizon` or `days_from_anchor`
  column; `country` = `DRC` on every row; one anchor (`2026-10-31`); rates to 3 dp and the factor to
  2 dp on every value — **pass** (both precisions asserted).
* Cases and deaths differ by 0.219 in reporting rate (0.536 vs 0.755), justified in §8 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel that transfers
  only 49.4 % of validated suspects, deaths have a dedicated physical capture route — and the gap
  widened this week for the specific reason given in §7 (the harmonisation is a recoverable loss for
  deaths and an irrecoverable inference for cases).
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and is asserted
  against the national cumulative series in the script before use; every web input carries a URL and
  a retrieval or publication date (§3, §4.4, §5, §6, and the script's header block).
* `forecast_date` = 2026-11-03, the pipeline's current UTC date; only information published at or
  before 2026-11-03 01:05 UTC is used (the newest source is Africa CDC's brief of 1 November 2026 and
  ECDC's event page as retrieved on 3 November 2026).
