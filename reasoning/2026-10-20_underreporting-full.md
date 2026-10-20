# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-10-20 **Information cutoff:** 2026-10-20 00:00 UTC
**Output:** `forecasts/underreporting/2026-10-20_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-10-20_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series, prints the sensitivities and
runs the self-check. Deterministic (`numpy` `default_rng` seed 20261020, 600 000 draws; run with
`python3.13`, numpy only, no scipy). Re-running it rewrites a byte-identical CSV.

**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
/ confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate another agent is producing this week. The two estimands are kept disjoint by one explicit
step of this model: §8's backfill credit **β**, which takes the *current* observed gap and credits back
the share of the currently-missing stock that retrospective reconciliation will still recover
(`p = p_gap + β(1 − p_gap)`). Everything β credits back belongs to the late-reporting task; everything
left is the permanent, never-reported share reported here. This is a present-state nowcast keyed to
`anchor_date`: it is **not** a four-week forecast of counts, regime or spillover, and it has no
`+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior mounted:** `forecasts/underreporting/2026-10-13_full.csv` and
`reasoning/2026-10-13_underreporting-full.md`, used as a prior and compared against in §9, not copied.
No `prior_forecasts/` directory exists in this container, so the in-repo previous run is the
comparison. All counts below were re-read from the re-synced `data/processed/` and `data/*-summaries/`
files; nothing is carried from the figures quoted in the older reasoning files except where that is
stated and the figure is a *previous run's own published parameter* (e.g. the pooled community-death
numerator through 10 Oct, the κ reference, the φ calibration).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-18** | **9 552** | **4 602** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-18,9552,4602,2550` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The series' last row is 2026-10-18 and it carries **both**
cumulatives, so the anchor is 2026-10-18 for both metrics. The script asserts the raw CSV cells before
any repair is applied (`RAW["2026-10-18"] == ("9552","4602",...)`, `RAW["2026-10-17"] ==
("9455","4561",...)`), and asserts that no later date in the file carries either cumulative.

- crude confirmed CFR at the anchor **4 602 / 9 552 = 48.178 %** (48.30 % at the previous anchor);
- recovered 2 550; patients in isolation 937.

Corroborated to the unit by **INSP situation report n°157** for the reporting day of 18 October
(`spread_summary.json`, entry `DRC`): *"97 new confirmed cases in the DRC, reported from three
provinces — North Kivu (48), Ituri (42) and Haut-Uélé (7) — together with 41 confirmed deaths of the
day (30 community deaths confirmed by post-mortem swab and 11 deaths in Ebola treatment centres: 6 in
Ituri, 4 in North Kivu and 1 in Haut-Uélé). The country reaches 9,552 cumulative confirmed cases and
4,602 confirmed deaths (case fatality 48.2%)."*

**Supporting figures at the anchor:** **66 of 178 health zones (37.1 %)** and 246 of 3 104 health
areas (7.9 %) across **eight** provinces after **Nord-Ubangi became the eighth affected province on
16 October** through its Wapinda health zone (2 confirmed cases, 1 community death — sitrep n°155).
The health-zone denominator itself moved, 167 → 178, when Nord-Ubangi entered, so the "37.1 %" is not
comparable with the previous run's 38.9 % of 167. Ituri is down to **72.9 % of cumulative confirmed
cases** (74.1 % at the previous anchor).

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 6 960 | 3 217 | 46.2 % |
| North Kivu | 2 084 | 1 176 | 56.4 % |
| Haut-Uélé | 415 | 177 | 42.7 % |
| Tshopo | 73 | 25 | 34.2 % |
| Bas-Uélé | 13 | 4 | 30.8 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud Ubangi | 2 | 1 | 50.0 % |
| **Nord Ubangi (new)** | **2** | **1** | 50.0 % |
| **total** | **9 552** | **4 602** | **48.2 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted in the script, as is the same
reconciliation at the previous anchor). Bas-Uélé is carried from n°148 (9 October, its last
notification); South Kivu and Sud Ubangi from May and 22 September.

### 1.1 In-repo data corrections applied

Only **two blank-cell repairs** remain, and both are sourced to a named sitrep:

* **2026-10-07** — both cells blank in the CSV; INSP sitrep **n°146** gives **8 787 / 4 242**;
* **2026-10-08** — both cells blank; INSP sitrep **n°147** gives **8 845 / 4 275**.

Two repairs the previous runs had to carry are now **in the CSV itself** and are asserted as such:
**2026-08-05 = 4 053 / 1 850** (previously a blank pair) and **2026-10-03 = 8 544 / 4 114** (previously
an entirely missing reporting day that the 2026-10-13 run derived arithmetically from n°143). The
2026-10-13 run named that missing day as the single reason it did not take the full trim on β; **that
gap is now closed**, which is why §8 takes the deferred trim.

Rows are still absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the incidence
reconstruction of §3.1 interpolates the cumulative linearly across those eight days. The anchor period
itself (11–18 October) has **no gaps at all**.

### 1.2 Source reconciliation, and the one residual inconsistency

1. **Every one of the eight days of the anchor period carries an itemising sitrep** (n°150–157) and
   the daily deaths reconcile to the cumulative **exactly** on all eight (asserted day by day).
2. **One single-case inconsistency inside sitrep n°150 (11 October).** Its headline gives 9 065
   cumulative confirmed cases and its narrative and health-zone table give 9 066. The CSV carries
   9 066; the 12 October cumulative (9 144 = 9 065 + 79) is consistent with the 9 065 headline. The
   script asserts that the sum of the eight days' reported new cases (575) exceeds the cumulative
   increment (574) by **exactly one**, i.e. that this is the only discrepancy in the whole period. It
   also shows up as the one unit by which Ituri's laboratory positives (322) exceed Ituri's case
   increment (321).
3. **Laboratory reconciliation is otherwise exact.** Over the eight days the provincial positive
   counts reproduce the provincial case increments to the unit — North Kivu 201 = 201, Haut-Uélé
   36 = 36, Tshopo 14 = 14, Bas-Uélé 0 = 0 (all asserted) — and the five provincial laboratory lines
   plus Nord-Ubangi's two cases sum to the 575 reported new confirmations.
4. **No new WHO weekly vintage.** There is **no WHO AFRO external situation report 22** anywhere in
   the four summary files; report 21 (data as of 4 October) remains the latest. The anchor period
   therefore has **no independent external corroboration at all** — the first week in three with none.
   This matters in two places: ρ's WHO term is carried forward stale (§4.1), and β is trimmed only
   by 0.005 rather than further (§8). Report 21 did reproduce the in-repo series exactly at both ends
   of the week ending 4 October (487 confirmed cases and 224 confirmed deaths in the week, cumulative
   8 603 / 4 148), which still rules out retrospective revision up to that date.
5. **Earlier external corroboration stands.** WHO DON618, 25 September 2026
   (<https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>) reproduces 7 890 / 3 799
   at 23 September; CDC MMWR 75(35), 10 September 2026
   (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>) reproduces 5 458 / 2 606 at 21 August.

Residual divergences carried as uncertainties rather than reconciled away:

1. **The WHO/INSP community-death disagreement has not resolved; it has merely gone stale.** INSP's
   itemised flow is essentially flat (64.4 % → **64.7 %**) while WHO's last published weekly share was
   rising (61.3 → 64.1 → **67.0 %**). With no report 22, the direction of WHO's series cannot be
   checked. ρ's sd is **held** at 0.055 for this (§4.1).
2. **The national alert table's provincial coverage is still partial and still moving.** Six provinces
   notified alerts on 11, 13, 14 and 18 October and **five** on 12, 15, 16 and 17 October; **South
   Kivu transmitted nothing on any day**, and Sud-Ubangi was carried as "not available" on 16–18
   October. Contact-follow-up rates were published for only **four** provinces on 15 October (neither
   Ituri nor Tshopo appearing).
3. **Two self-contradictory verification figures.** 13 October: 3 080 of 3 140 alerts verified, stated
   as **93.8 %** although the two figures imply 98.1 %. 15 October: 3 421 of 3 779 stated as **92.9 %**
   although that ratio is 90.5 %. The script computes the pooled verification rate both ways and the
   reasoning uses the **conservative** (stated-percentage) reading as the lower bound.
4. **Verbatim repeats again.** Haut-Uélé's 13 October infection-prevention block repeats 12 October's
   **word for word** (identical 9 alerts / 6 burials / 7 swabs, identical scorecard values 45.0 /
   29.0 / 25.8 %, identical provider briefings 10/20/18/5), and North Kivu's 16 October
   community-engagement block repeats 11 October's word for word (identical 6 644 home visits, 185
   talks, 45 sessions, 266/650 alerts, 14/17 feedbacks). **Both repeats are excluded** from the pooled
   ratios that use them, exactly as the previous run excluded North Kivu's 6 October repeat.
5. **Haut-Uélé transmitted infection-prevention data from only 4–5 of its 7 affected health zones** on
   14, 15 and 16 October, and **Ituri's community-engagement reporting covered only 10–12 of its 28
   affected health zones (35.7–42.9 %)** throughout.
6. **Africa CDC continues to report that the national sitrep's headline indicators are internally
   inconsistent or intermittently omitted** (`context_summary.json` 270).

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC). **No
current-outbreak count in this document comes from the web**; web sources are used only for published
methods, CFR benchmarks and external ascertainment anchors, each cited with URL and date.

## 2. Anchor period (11 – 18 October 2026, sitreps n°150 – n°157)

The anchor moved **eight days** (previous anchor 2026-10-10). **All eight days carry an itemising
sitrep** — the first fully itemised eight-day window since the series began carrying gaps.

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 11 Oct | n°150 | 88 | 37 | 8 | 9 066 (headline 9 065) | 4 381 |
| 12 Oct | n°151 | 79 | 18 | 11 | 9 144 | 4 410 |
| 13 Oct | n°152 | 68 | 20 | 11 | 9 212 | 4 441 |
| 14 Oct | n°153 | 65 | 22 | 15 | 9 277 | 4 478 |
| 15 Oct | n°154 | 71 | 18 | 14 | 9 348 | 4 510 |
| 16 Oct | n°155 | 67 | 18 | 8 | 9 415 | 4 536 |
| 17 Oct | n°156 | 40 | 9 | 16 | 9 455 | 4 561 |
| 18 Oct | n°157 | 97 | 30 | 11 | 9 552 | 4 602 |
| **8 days** | | **575** (cum +574) | **172** | **94** | | **+266** |

* incidence per day rose 536/8 = 67.0 → **574/8 = 71.75 cases/day (+7.1 %)**; deaths 32.0 → **33.25/day
  (+3.9 %)**. Per-day rates are used throughout; here both windows are eight days;
* **incremental CFR 266/574 = 46.34 %** (47.76 % last period) — the crude cumulative CFR eases
  48.30 → **48.18 %**;
* **community share of the period's confirmed deaths 172/266 = 64.66 %** (64.41 % last run) —
  essentially flat, the first stable reading in four runs;
* **29.97 % of the period's new confirmations were community deaths confirmed only post mortem**
  (32.95 % last run) — still nearly a third of confirmations are of people never detected alive, but
  the best reading of the outbreak so far;
* provincial increments over the eight days: **Ituri +321 cases / +143 deaths (incremental CFR
  44.5 %)**, **North Kivu +201 / +101 (50.2 %)**, Haut-Uélé +36 / +18 (50.0 %), Tshopo +14 / +3
  (21.4 %), Nord-Ubangi +2 / +1, Bas-Uélé / South Kivu / Sud Ubangi 0. **The two burden provinces
  swapped severity profiles for the FIFTH consecutive week** (Ituri 52.4 → 44.5 %, North Kivu
  42.5 → 50.2 %), which is why neither direction is read as a severity signal;
* death weights for the period: **Ituri 53.76 %, North Kivu 37.97 %, Haut-Uélé 6.77 %, Tshopo 1.13 %,
  Nord-Ubangi 0.38 %**;
* geographic extension continued: **Nord-Ubangi/Wapinda became the eighth affected province** on
  16 October (two men in their twenties, one of them a community death), reached from neighbouring
  Bas-Uélé.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is than
death ascertainment — the "missed milder cases" signal. It yields only the **ratio**, so `q` is built
bottom-up from where deaths occur and how they are captured (§4), `p` is recovered from the ratio
(§6) and blended with an independent surveillance-funnel + external-anchor prior (§7), and a final
step credits back the share of the currently-missing stock that retrospective reconciliation will
still recover (§8). Everything is propagated by Monte Carlo.

### 3.1 Delay-adjusted observed CFR

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
repaired in-repo INSP series (cumulative linearly interpolated across the eight absent reporting days)
and `F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed
deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and death
notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean 6 d
(sd 4 d), with `w0` set to ρ, the non-CTE share of confirmed deaths (§4.1). **This is the step that
stops deaths that have not yet occurred, or not yet been reported, among recent cases from being read
as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases: a case study of an influenza pandemic*,
PLoS ONE 2009;4(8):e6852, PMID 19718434; implemented as `cfr_static()` in the epiverse-trace **cfr**
package, whose vignette states the denominator correction
`u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-10-20).
The regularised incomplete gamma function is implemented directly in the script (series + continued
fraction) because scipy is not available in this container.

* Crude CFR 4 602/9 552 = 0.48178 → **delay-adjusted CFR = 0.4904** at `w0 = 0.627, μ = 6 d`.
* Effective denominator **9 384 of 9 552 reported cases (98.24 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death.
* Sensitivity, printed by the script: **0.4853** (`w0 = 0.78, μ = 4`) to **0.4997** (`w0 = 0.48,
  μ = 9`).
* Sampled as **N(0.4904, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR continues its long, very slow decline: 48.30 % (10 Oct) → 48.32 → 48.23 →
48.21 → 48.27 → 48.25 → 48.18 → 48.24 → **48.18 % (18 Oct)**. The delay-adjusted value eases
0.4916 → **0.4904**.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 11 Oct | 37/45 = 82.2 % | `spread_summary.json` (n°150) |
| 12 Oct | 18/29 = 62.1 % | n°151 |
| 13 Oct | 20/31 = 64.5 % | n°152 |
| 14 Oct | 22/37 = 59.5 % | n°153 |
| 15 Oct | 18/32 = 56.3 % | n°154 |
| 16 Oct | 18/26 = 69.2 % | n°155 |
| 17 Oct | 9/25 = 36.0 % | n°156 |
| 18 Oct | 30/41 = 73.2 % | n°157 |
| **Pooled itemised flow 11 – 18 Oct** | **172/266 = 64.66 %** (64.41 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug – 18 Oct** | **1 746/2 699 = 64.69 %** (1 574/2 433 = 64.69 % last run, + 172/266) | arithmetic |
| **WHO, week 28 Sep – 4 Oct (STALE — no report 22)** | 150/224 = **67.0 %** | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on
2026-08-02 (asserted against the CSV):

```
(0.554 × 1 707 + 0.6469 × (4 602 − 1 707)) / 4 602 = (945.7 + 1 872.8)/4 602 = 0.6124
```

**ρ is the same documented, fixed blend the three previous runs used** (the weights were chosen so
that the rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is
data, not rule):

```
ρ = 0.65 × 0.6124 (cumulative-consistent) + 0.22 × 0.6466 (current flow) + 0.13 × 0.6696 (WHO week)
  = 0.39806 + 0.14225 + 0.08705 = 0.62736  →  0.627
```

→ **ρ ~ N(0.627, 0.055) truncated [0.46, 0.82]**, against 0.625 last run. The sd is **held** at 0.055:
INSP's flow has now been stable for two consecutive weeks and sits on the long pooled value, which
would argue for narrowing, but WHO's term — the only independent measurement of the same quantity —
is now **a vintage old and cannot be checked**, and when it was last checkable it was moving in the
opposite direction to INSP's. Those two considerations offset.

**Independent corroboration from a third pillar, new this run.** INSP's North Kivu case-management
block measures the WHO sub-category directly: **27 of 49 deaths (55.1 %) on 14 October** and **36 of
57 (63.2 %) on 15 October** occurred in **non-dedicated health establishments** — i.e. before any
home deaths are added at all. WHO's definition of a "community death" is any death outside a
*designated* Ebola treatment facility, "including at home, in the community or in another (non-Ebola)
health facility", with approximately 30 % of them occurring in non-designated health facilities. A
55–63 % non-dedicated-facility share therefore supports ρ at or **above** the blend. It is noted, not
added to the blend, to avoid double-counting the same deaths that are already in INSP's daily split.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**,
unchanged across all runs.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches the
body → post-mortem swab taken → tested). Alert counts are as published, i.e. **including alerts
carried over from the previous day** — the same convention as the three previous runs, so the weeks
are comparable.

| Province | swab/alert, anchor period | previous week | note |
|---|---|---|---|
| **Ituri** (all 8 days) | **544/754 = 72.15 %** | 483/694 = 69.6 % | burial/alert **516/754 = 68.4 %** (was 69.5 %); explicit burial failures on 13, 15, 16, 17 and 18 Oct (32, 24, 31, 9, 21), attributed to resistance at Bambu, Nia-Nia, Tchomia, Mangala, Mandima; **8 recorded resistances to safe burial at Mandima on 11 Oct alone** |
| **Ituri, alternative denominator** | **488/607 = 80.4 %** swab / **body reached** | — | INSP began publishing a second denominator on 12 Oct ("76 of 102 bodies were swabbed"); it conditions on the body having been reached, so it is an **upper** reading and is printed as a sensitivity, not used |
| **North Kivu** (7 of 8 days) | **381/381 = 100.0 %** on new alerts, "without any sampling failure" on 11, 17 and 18 Oct | 247/247 on 5 of 7 days | burial completion against *expected deaths* **398/660 = 60.3 %** (was 249/470 = 53.0 %); backlog carried forward 45 → 41 → … → 40 bodies (was 48); **50 safe burials pending for want of the families' agreement on 14 Oct**; teams worked **under escort** at the Bundji cemetery on 11, 12, 13, 15 and 16 Oct and decontamination teams were **assaulted at Butsili and Butanuka (Beni) on 18 Oct** |
| **Haut-Uélé** (5 distinct days) | **19/27 = 70.4 %** | 15/24 = 62.5 % | 13 Oct excluded as a **verbatim repeat** of 12 Oct; 14 and 18 Oct publish no burial figures; one refusal at Isiro (11 Oct); on 16 Oct the only body not swabbed was a confirmed case who died in the ETC; response teams **refused access to the Reveil Gosene church at Isiro, where alerts had been signalled**, on 16 and 17 Oct |
| **Tshopo** (4 days) | **7/15 = 46.7 %** | 11/20 = 55.0 % | a body was **forcibly taken from the Red Cross burial team at Bafwasende on 14 Oct**; swabbing refused there on 16 and 17 Oct; on 18 Oct "the absence of the families prevented the swabbing of bodies"; three confirmed cases lost to view on 14 Oct |
| **death-weighted across provinces** | **82.35 %** observed / **80.46 %** conservative | 79.6 % / 75.3 % | weights = the period's provincial death increments (§2); Bas-Uélé and Nord-Ubangi are **unmeasured** and the weights are renormalised over the four measured provinces |
| WHO safe-burial coverage, week to 20 Sep (**still not refreshed**) | 1 176 burials after 1 359 death alerts = 86.5 % | — | now two WHO vintages stale; used only as a level check |

**The conservative branch uses the same imputation rule as the three previous runs** — *a province-day
on which the burial pillar did not itemise swabs is imputed at that province's own burial-completion
rate, the only coverage measurement the pillar gives for such a day*. This run there is **one** such
day (North Kivu, 14 October) rather than two:

```
NK mean published new-alert volume = 381/7 = 54.43/day
NK_cons = (381 + 0.6030 × 54.43) / (381 + 54.43) = 413.8/435.4 = 0.9504
death-weighted conservative = [0.5376×0.7215 + 0.3797×0.9504 + 0.0677×0.7037 + 0.0113×0.4667] / 0.9963
                            = 0.8046
```

#### 4.3 Capture–recapture bound on the burial-alert denominator, and the margin it buys

Ituri publishes two partially overlapping capture streams for deaths. Over the eight days:

* **stream A** — safe-burial pillar death alerts: **754**;
* **stream B** — community-engagement pillar death alerts: **1 011** (129 + 84 + 159 + 152 + 139 + 70
  + 186 + 92), reported from only **10–12 of the province's 28 affected health zones (35.7–42.9 %)**.

**B/A was 0.60 three runs ago, 1.00 two runs ago, 1.11 last run, and is now 1.34.** The zone coverage
of stream B is essentially unchanged from last run (35.7–39.3 % → 35.7–42.9 %), so **this rise is not
a coverage artefact** — it is a genuine widening of the non-overlap. The overlap `m` is not published,
so a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound** (technique:
Polonsky JA, Böhning D, Keita M, et al., *Novel use of capture-recapture methods to estimate
completeness of contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis
2021;27(12):3063–72, <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 544/N̂ |
|---|---|---|
| 754 (maximal nesting) | 1 011 | **53.8 %** |
| 700 | 1 089 | 50.0 % |
| 600 | 1 270 | 42.8 % |
| 500 | 1 524 | 35.7 % |
| 400 | 1 904 | 28.6 % |

Even *maximal nesting* now implies **53.8 %**, far below the observed 544/754 = 72.2 % swab/alert, and
maximal nesting is untenable when B exceeds A by a third while covering ~36–43 % of the zones. The
bound tightened materially this week (63.0 % → 53.8 %). This is a sensitivity, not an estimate: the
two pillars may apply different inclusion criteria (the community pillar alerts all-cause deaths;
the burial pillar alerts deaths triaged for a safe burial), which violates a capture–recapture
assumption, so it bounds rather than measures the conditioning bias.

**The standing margin is therefore made responsive to that bound instead of being held at a fixed
0.013.** All three previous runs subtracted a flat 0.013 from the conservative death-weighted ratio
because every one of these ratios is conditioned on an alert having been raised at all. That is
exactly what the Chapman bound quantifies, so this run converts the flat margin into a rule, with the
coefficient **calibrated so that the rule reproduces the previous run's own published margin from the
previous run's own inputs** — the same discipline already used for ρ's blend weights:

```
previous run:  Ituri conditioning gap = 0.699 − 0.630 = 0.069,  Ituri death weight 0.551
               weighted gap = 0.069 × 0.551 = 0.0380,   margin published = 0.013
               ⇒ φ = 0.013 / 0.0380 = 0.3419
this run:      Ituri conditioning gap = 0.7215 − 0.5381 = 0.1834,  Ituri death weight 0.5376
               margin = 0.3419 × 0.1834 × 0.5376 = 0.0337
s = 0.8046 − 0.0337 = 0.771
```

→ **`s` ~ Beta(12.24, 3.64), mean 0.771 (90 % 0.585–0.917)**, against 0.740 (0.560–0.885) last run.
The target 95th percentile was 0.905; a two-parameter Beta pinned to the mean and the 5th percentile
achieves 0.917, which the script prints. The 5th percentile is placed so that the **absolute** lower
tail is slightly *wider* than last run's (0.740 − 0.560 = 0.180 → 0.771 − 0.585 = 0.186), which is the
right direction given the tighter Chapman bound.

*This remains the single most influential judgement on the death side, in two parts.* Without the
responsive margin, `s` would be 0.805 and the death factor 1.20× instead of 1.22×. If Ituri's true
swab coverage were the maximal-nesting bound 0.538, `s` = 0.706 and the death factor would be **1.29×**
(both printed by the script). If North Kivu's one silent day had been as good as its seven published
days, `s` = 0.790 and the death factor 1.20×.

**`κ` — residual permanent loss.** For (i) the pre-detection period (the cluster dates to 1 April
2026, health signal 5 May, notification 8 May, laboratory confirmation 14–15 May; a retrospective
review at Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths
epidemiologically linked but never laboratory-confirmed and so excluded from the confirmed count. This
is a **fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − (1 − 0.967) × 4 080 / 4 602 = 1 − 134.6/4 602 = 1 − 0.02925 = 0.971
```

→ **κ ~ N(0.971, 0.028) truncated [0.86, 1.0]** (0.969 last run). Computed, not set.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ
implies a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.627 × 0.97) / (0.373 × 0.771) = 0.60819 / 0.28758 = 2.1148
q_gap  = κ · (a + s·R)/(1 + R)     = 0.971 × (0.97 + 0.771 × 2.1148)/3.1148
       = 0.971 × 2.6005/3.1148     = 0.971 × 0.83488 = 0.8107
```

→ **q_gap (current death gap) = 0.811 (MC median 0.811, 90 % 0.657–0.910)**, i.e. a current-gap death
factor of **1.23×**, against 0.787 / 1.27× last run. The death side improved on four of five inputs:
ρ +0.002 (adverse, tiny), `s` +0.031 (favourable, the dominant move), κ +0.002 (favourable), `a`
unchanged.

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus = 32.8 %
(95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all species
pooled 60.6 % [51.6–69.4]; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source:* Izudi J, Bajunirwe F,
*Case fatality rate for Ebola disease, 1976–2022: a meta-analysis of global data*, J Infect Public
Health 2024;17(1):25–34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as
**N(0.328, 0.0367)** from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, CFR 54.8 %; but **ETC-treated
  confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and community-detected *confirmed*
  22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333. The cleanest
  illustration of the mechanism modelled here.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.11 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**. A small trim, reversing last week's small rise. A higher
CFR_true means *less* of the observed 48.2 % CFR has to be explained by missed mild cases, so a lower
λ pushes case underreporting **up**; the trim is therefore against the direction of this week's other
movements, not with it.

*Downward (why λ is trimmed)*
* **North Kivu's out-of-standard share reversed back.** 112 of 445 hospitalised (25.2 %) on 12 Oct,
  140 of 468 (29.9 %) on 13 Oct and 123 of 453 (29.9 %) on 14 Oct — pooled **27.5 %**, against 31.1 %
  (WHO, 4 Oct). The series has now gone 28.3 → 31.1 → 27.5 % in three weeks, which is why a 0.01 step
  rather than a larger one is taken.
* **Recoveries accelerated sharply**: 2 356 → 2 550 over eight days = **24.25/day**, against 17.9/day
  last week (+36 %).
* **Vaccination of frontline providers was launched in North Kivu** on 16 October at the Beni general
  referral hospital (192 vaccinated by 17 Oct, 322 by 18 Oct of a 7 105 target), continued in Ituri
  (1 007 cumulative by 13 Oct; 5 900 Ervebo doses received 12 Oct) and stands at 399 of 858
  pre-registered in Haut-Uélé; the Partners, EBO-PEP, Oracle and TUMAINI trials continue.
* **Treatment capacity grew**: the standardised Isiro ETC was handed over on 8 October and the
  Musienene ETC began taking patients on 16 October.
* **Ituri's beds remain far from binding**: occupancy 33–40 % across 11–18 October.

*Upward (why λ stays close to 1.1 and is not trimmed further)*
* **Ituri's blood stock collapsed and was rescued only at the end of the window**: 16 bags (15 Oct),
  "risk of a stock-out in the coming days" (16 Oct), "imminent risk … with 6 bags remaining" (17 Oct),
  100 bags received from the national transfusion centre (18 Oct) with the quantity still described as
  insufficient; 44–47 critically ill patients throughout and the "low reception capacity of certain
  CTE/CT" listed every day.
* **North Kivu's ETC bed occupancy reached 89.0 % (12 Oct)** and 84.2 % (14 Oct) — the binding
  capacity constraint has moved from Ituri to North Kivu.
* **The Pawa ETC has no fence, one latrine and no cleaning equipment** (17 Oct); **Tshopo lacks
  resuscitation equipment and specialists** (11–16 Oct).
* Baseline evaluations found the Mambangu garrison hospital (serving a 4 000-household camp), the
  Nyakunde medical centre, the Carl Becker hospital centre (16 confirmed cases recorded at the
  facility, five providers quarantined), the Oicha general referral hospital and the Kyondo general
  referral hospital (25 of 205 agents trained in infection prevention, 50 exposed) **unfit** (13–16 Oct).
* **Haut-Uélé's free-care subsidy deficit persists in its seven most affected health zones** (16–17 Oct).

The provincial incremental CFRs, which swapped for a **fifth** consecutive week, are **not** used: they
are read as a detection signal, not a severity signal, in both directions.

→ **CFR_true = 0.328 × 1.10 = 0.3608** (MC median 0.361, 90 % 0.277–0.458).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.7357 (MC median 0.734, 90 % 0.557–0.948)** (0.739 last run),
capped at 1 because a death must first be a case and post-mortem swabbing is the principal
death-capture route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q = 0.8107 × 0.7357 = 0.5964** → MC median **0.587 (90 % 0.420–0.784)**.

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(4.33, 3.61), mean 0.545 (90 % 0.265–0.813)** — down from 0.555, as the net of four named
movements. The target 95th percentile was 0.785; the two-parameter Beta pinned to the mean and the
5th percentile achieves 0.813 (printed by the script).

```
strand 2 = 0.555  +0.000 (testing)  −0.015 (alert cascade)  +0.012 (community)  −0.007 (periphery)
         = 0.545
```

**(+0.000) Testing: throughput up, positivity up — the two cancel.**

| Indicator | Anchor period 11 – 18 Oct | Previous week 4 – 10 Oct | Direction |
|---|---|---|---|
| **Samples analysed per day, three burden provinces** | **421.0** (3 368 over 8 d) | 377.3 | **better, +11.6 %** |
| **Test positivity, pooled three burden provinces** | **559/3 368 = 16.60 %** | 15.9 % | **worse** |
| **Case-weighted across burden provinces** | **16.95 %** | 16.0 % | **worse** |
| Test positivity, Ituri | 322/1 698 = **18.96 %** | 17.1 % | worse |
| Test positivity, North Kivu | 201/1 445 = **13.91 %** | 14.6 % | better, on a flat sample volume (180.6/d v 182.6/d) |
| Test positivity, Haut-Uélé | 36/225 = **16.00 %** | 18.3 % | better, tiny denominators |
| National samples per day / positivity | **446.2 / 16.05 %** | 403.4 / 15.4 % | throughput better, positivity worse |

The previous run credited +0.015 when throughput **and** positivity both moved favourably. Only one of
the two did so this week, so the credit is **zero**. The absolute level still matters more than the
direction: 16.6 % positivity on roughly 420 samples/day against a laboratory capacity of >4 700
samples/day means the testing net is nowhere near saturating the infection stream. Africa CDC reads
the same signal the same way, repeating for every day of the period that *"testing continues to reach
only a fraction of the infections occurring"* (`context_summary.json` 265).

The testing signal deserves its weight because it is nearly free of denominator problems: the
provincial positive counts reconcile **exactly** to the provincial case increments (asserted), and the
one unit of mismatch is traceable to sitrep n°150's internal inconsistency (§1.2).

**(−0.015) The alert cascade deteriorated on every indicator.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Alert verification (INSP, pooled)** | 25 220/25 791 = **97.79 %** (conservative reading 97.26 %) | 99.3 % | **worse** |
| **Investigation of validated suspects** | 3 907/3 988 = **97.97 %** | 100.0 % | **worse** |
| **Transfer of validated suspects to a CT/CTE** | 1 858/3 988 = **46.59 %** | 49.1 % | **worse** |
| **National contact follow-up** | 207 307/262 319 = **79.03 %** | 81.4 % | **worse** (95 % is the stated threshold) |
| **Contacts under follow-up per case notified in previous 21 d** | 32 790/1 436 = **22.8** | 24.1 | **worse**, still far under the 40–60 Africa CDC targets |
| **Ituri IPC rings opened** | 8/22 (36.4 %) on 11 Oct, 9/49 (18.4 %) on 13 Oct = **17/71 = 23.9 %** | 150/245 = 61.2 % | **much worse**, but published on only 2 of 8 days |

A **providers' strike over non-payment stopped work in the Bunia health zone on 14 October**, and
Bunia's own contact follow-up stood at **26.0 % (936 of 3 599)** on 18 October — the epicentre's
largest health zone running at a quarter of its contact coverage. The ring collapse and the Bunia
strike are named but **not separately weighted**, because the ring denominator is published on only
two of the eight days; including them would push strand 2 lower still, so −0.015 is the cautious side.

**(+0.012) The community and post-mortem streams improved.**

* **North Kivu's community-alert notification rose from 42.2 % to 64.4 %** (2 928 of 4 550 expected,
  over the seven distinct days; 16 October excluded as a verbatim repeat of 11 October). Daily values
  40.9, 66.9, 72.2, 86.3, 40.5, 57.2, 86.5 % — volatile, but the two 86 % days are far above
  anything the province recorded in the previous window (whose pooled rate was 42.2 %).
* **Post-mortem-only confirmations fell 33.0 % → 30.0 %**: a smaller share of confirmations is now of
  people who were never detected alive, which is the single most direct indicator that the living-case
  funnel is catching more of its stream.
* Ituri's community-engagement reporting completeness touched **12 of 28 health zones (42.9 %)** on
  11 October, its best reading, though it fell back to 10 of 28 (35.7 %) on 14, 17 and 18 October.

**(−0.007) The periphery degraded and extended.**

* **An eighth province was affected** — Nord-Ubangi, through Wapinda health zone (16 Oct), reached
  from Bas-Uélé, with no prior preparedness and no response structure in the sitreps.
* **Bas-Uélé's "weak reporting of community death alerts" is repeated on every single day 12–18
  October**; **18 verified patients remained in the community for want of adequate isolation
  conditions** on 13 October (15 on 12 October), none of its ten suspects was transferred; only
  **19 of 41 notification sites are functional points of control (46.3 %)**, none of its 11 points of
  entry is reinforced, the national border hygiene programme is non-operational, and the **PK12 Isiro
  control-point providers resigned after two months of unpaid wages (12 Oct) and went on strike
  (18 Oct)**.
* **Tshopo:** a body was **forcibly taken from the Red Cross burial team at Bafwasende (14 Oct)**;
  community tensions and a **refusal of swabbing** there on 16, 17 and 18 October, with assaults and
  threats **preventing the investigations around the province's 65th to 70th confirmed cases**;
  **three confirmed cases lost to view** on 14 October and a suspected case escaped the Meteo ETC.
* **Points of entry:** the **Avakubi control point (Ituri) remained non-functional for insecurity on
  every day 13–18 October**; **Butuhe (North Kivu) has been closed since 26 September — more than
  three weeks**; a **drivers' demonstration disrupted the Mudzi Bala control point (18 Oct)**;
  **four of five validated live alerts at Ituri's crossings refused transfer on 11 October** and one
  of two on each of 17 and 18 October.
* **Haut-Uélé:** the Wamba sub-coordination was moved to the **resistance zone of Bolebole-Mambati**,
  and response teams were **refused access to the Reveil Gosene church at Isiro, where alerts had been
  signalled**, on 16 and 17 October — alerts that could not be investigated at all.
* **North Kivu:** five refusals of transfer to the Butembo ETC remained unresolved on 18 October,
  public order had to be restored at the La Grace medical centre (Beni) against a suspected case's
  resistance, and decontamination teams were **assaulted at Butsili and Butanuka** the same day.

**External ascertainment anchors.** Their level adjustment (−0.025 for the Africa CDC / INRB /
Imperial estimate) is already inside the 0.555 this run starts from. They are unchanged in substance:

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40** and a count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
  (21 Aug 2026); <https://news.cgtn.com/news/2026-08-22/DR-Congo-Ebola-cases-top-5-200-Africa-CDC-warns-outbreak-far-larger-1POb7AKAJwc/p.html> (22 Aug 2026).
* **WHO (Chikwe Ihekweazu), July 2026** — the scale is *"at least two to four times the number of
  cases that we have found"*, i.e. 0.25–0.50.
* **Imperial College London / WHO, 19 May 2026** — ~400–800 true cases, >1 000 not excluded, against
  336 suspected cases.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>

**Two further outbreak-specific anchors are added this run, neither used by any previous run:**

* **BlueDot**, *Estimating the true size of the Ebola Bundibugyo virus disease outbreak in the DRC as
  of 9 June 2026* — **1 345 cases (95 % CI 735–2 255)**, "approximately twice the number of confirmed
  cases" ⇒ a reporting rate of **≈ 0.50**; a sensitivity analysis allowing for reduced cross-border
  movement after Uganda's 21 May border closure gives 2 689 (1 471–4 512) ⇒ **≈ 0.25**. Method:
  deterministic modelling on population-movement data and confirmed exported cases in Uganda.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
  (retrieved 2026-10-20).
* **ECDC**, *Overview of available modelling evidence to inform scale and potential spread*, published
  **17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2× reported
  cases (90 % CrI)**, i.e. 0.10–0.33; ECDC stresses the estimates are highly uncertain and that
  multiple epidemic trajectories remain compatible with the surveillance data.
  <https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>
  (retrieved 2026-10-20).

**Both new anchors are June vintages — four months before the anchor — and the ECDC one is on a
different estimand (infections, which include minimally symptomatic infections this forecast
deliberately excludes, §10.10). Both sit at or below this prior. They therefore widen the LOWER TAIL
rather than shift the centre:** strand 2's 5th percentile goes 0.280 → **0.265**. Ascertainment
improves as a response matures and improves last at the periphery (Dalziel 2018), and between 9 June
and 18 October the confirmed count rose roughly 14-fold and the laboratory network reached 26 sites,
so a June rate applied to October would be wrong in a knowable direction.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**, so *"most cases are occurring outside known transmission chains"*.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak, *"the
  actual incidence is substantially greater than reported count"*, and R₀ moves from 3.26 to 8.90
  depending only on whether suspected cases are counted.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified
  **99 %** of case-patients with any contacts but only **48–49 %** of case-patients with infected
  contacts. <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
* **Gignoux E, Idowu R, Bawo L, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014 capture–recapture:
  reporting ≈ **0.26 (0.20–0.37)**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 —
  reporting rates inferred from **6 491 community burials**: 0.27–0.68 in October 2014 rising to
  **≥ 0.83 by 30 March 2015**. Reporting improves as a response matures, and improves **last at the
  periphery**.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40).

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.5964 + 0.35 · ln 0.545) = 0.5779   (MC median 0.566)
```

→ **p_gap (current case gap) = 0.578 (MC median 0.566, 90 % 0.410–0.725)**, a current-gap case factor
of **1.73×** (1.78× last run).

## 7. β — from the current gap to the *permanent* undercount (backfill credit)

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the
other agent's task, not this one** — so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. This single step is what makes the two
estimands disjoint.

**The batch flow has now been absent for twelve weeks, and this is the cleanest week yet.** All eight
days carry an itemising sitrep; the daily death counts reconcile to the cumulative **exactly** on all
eight; the daily case counts reconcile to within the single case of n°150's internal inconsistency;
the provincial cumulatives reconcile **exactly** to the national at the anchor; and the provincial
laboratory positives reproduce the provincial case increments. The last quantified batch remains the
week to 26 July (272 of 839 case additions = 32.4 %, 174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over twelve weeks (≈272, 0, 0, 2, 2, 0, 0, 0, 0, 0,
0, 0 cases) gives ≈ 23 cases/week; with a 2–3-week reconciliation lag the pending stock is ≈ 45–70,
against a missing stock of `9 552/0.578 − 9 552 ≈ 6 977` cases ⇒ a mechanical **β ≈ 0.006–0.010**.

→ **β ~ Beta(1.13, 19.47), mean 0.055 (median 0.041; 90 % 0.004–0.153)** (0.060 last run). β is held
well **above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/North Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single
day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very outbreak
(45 previously unnotified community deaths at Mongbwalu). **The previous run deferred part of its trim
because of the missing 3 October sitrep; that gap is now filled in the CSV and the anchor window is
fully itemised, so the deferred trim is taken.** It is only −0.005 rather than larger because **no new
WHO weekly vintage was published this run**, so the week has no independent external corroboration.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered undercount
(uncertainty §10.4).

## 8. Results

```
p_DRC = 0.5779 + 0.041 × 0.4221 = 0.5952   (MC median 0.590)
q_DRC = 0.8107 + 0.041 × 0.1893 = 0.8185   (MC median 0.822)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.590** (0.470–0.710) | 0.436–0.743 | **1.69×** (1.41–2.13 / 1.35–2.29) |
| **deaths** | **0.822** (0.712–0.899) | 0.674–0.915 | **1.22×** (1.11–1.40 / 1.09–1.48) |

Equivalently `underreporting_rate` medians **0.410** (cases, 80 % 0.290–0.530) and **0.178** (deaths,
80 % 0.101–0.288).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **16 180** (90 % 12 850–21 890) ⇒ ≈ **6 630 cases never captured**;
true deaths ≈ **5 600** (90 % 5 030–6 830) ⇒ ≈ **1 000 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 5 598/16 184 = **34.6 %** (MC median 35.2 %,
90 % 26.5–43.7 %), reproducing the benchmark 32.8 % × 1.10 = 36.1 % by construction of the identity —
while the *observed* confirmed CFR of 48.2 % is fully explained by ~41 % of cases and ~18 % of deaths
never being captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's
INRB/Imperial modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is
more optimistic than that model's *rate* but consistent with its *level* having grown with the
confirmed count (5 105 → 9 552 confirmed over eight weeks).

**Why cases and deaths differ, and why the gap widened slightly.** Deaths are ascertained **1.39×
better than cases** (was 1.36×) because the death pathway has a dedicated *physical* capture mechanism
— safe-and-dignified burial with a post-mortem swab — that operates even when the person never sought
care. Over the anchor period North Kivu swabbed every one of the 381 bodies it alerted on the seven
days it reported, "without any sampling failure" on three of them; Ituri swabbed 544 of 754 alerted
bodies (80.4 % of the 607 bodies it actually reached); Haut-Uélé 19 of 27. A corpse in a monitored
health zone is usually swabbed. A *case* is captured only if someone raises an alert, the alert is
verified and validated, an investigation happens, the person is transferred and a sample is collected
and tested — and over the anchor period only **46.6 %** of validated suspects were transferred to a
CT/CTE at all, contact follow-up ran at **79.0 %** against a 95 % threshold (Bunia at 26.0 %), the
pooled test positivity of the three burden provinces was **16.6 %** on ~420 samples/day against a
capacity of >4 700, Ituri opened 17 of 71 expected infection-prevention rings on the two days it
published, the Avakubi and Butuhe control points were closed for insecurity, Bas-Uélé left 18 verified
patients in the community for want of isolation, assaults at Bafwasende prevented the investigations
around six confirmed cases outright, and — most directly — **30.0 % of the period's confirmations were
of people confirmed only after they had died**. Mild and moderate illness is invisible to that funnel.
Independently, CDC's MMWR records that only **15–20 % of newly confirmed cases had been previously
identified as contacts**.

The ratio widened 1.36 → 1.39× because this week's movements were asymmetric: the burial pillar
improved in three of four provinces while the alert-to-test cascade fell on every indicator.

## 9. What changed since the 2026-10-13 prior, and why

| Item | 2026-10-13 | 2026-10-20 | Why |
|---|---|---|---|
| Anchor | 2026-10-10, 8 978 / 4 336, crude CFR 48.30 % | **2026-10-18, 9 552 / 4 602, crude CFR 48.18 %** | the series advanced eight days; **only two blank cells remain** (10-07, 10-08), and the 08-05 pair and the 10-03 reporting day the previous runs had to supply are now **carried in the CSV itself** |
| Data completeness of the window | 7 of 8 days itemised; one missing sitrep (3 Oct) carrying a 102-case step | **8 of 8 days itemised (n°150–157)**; deaths reconcile exactly, cases to within one | the previous run's single deferred trim is now justified |
| External corroboration | WHO ext. sitrep 21 (4 Oct) reproduced the series to the unit at both ends of its week | **no WHO report 22 anywhere in the repository** | the anchor period has no independent external check at all; ρ's WHO term goes stale and β is trimmed only 0.005 |
| Incidence | 536 over 8 d = 67.0/d | **574 over 8 d = 71.75/d (+7.1 %)**; deaths 32.0 → 33.25/d | per-day rates |
| Incremental CFR | 47.8 % | **46.3 %** (Ituri 44.5 %, North Kivu 50.2 %) | the burden provinces swapped **again**, a fifth week; read as a detection signal, not severity, in both directions |
| Geography | 65 of 167 HZ, 7 provinces | **66 of 178 HZ, 8 provinces** (Nord-Ubangi/Wapinda, 16 Oct) | the HZ denominator itself moved, so the percentages are not comparable |
| **ρ (non-CTE share of deaths)** | 0.625 | **0.627** | INSP's flow is flat (64.41 → **64.66 %**) and now sits on the long pooled value 64.69 %; cumulative-consistent 0.6104 → 0.6124; WHO's term carried forward **stale** at 67.0 %. Same fixed blend (0.65/0.22/0.13), so the move is data, not rule; sd **held** at 0.055 because WHO's independent measurement can no longer be checked |
| **`s` (non-CTE death capture)** | 0.740 (0.560–0.885) | **0.771 (0.585–0.917)** | Ituri 69.6 → **72.2 %** on a larger denominator (754 v 694 alerts), with a new body-level reading of **80.4 %**; Haut-Uélé 62.5 → **70.4 %**; North Kivu published on **7 of 8 days** (was 5 of 7) and its burial completion rose 53.0 → **60.3 %** with the unburied backlog 48 → 40. Against: Tshopo 55.0 → **46.7 %** |
| **Margin rule** | flat 0.013, as in the two previous runs | **responsive: φ × (Ituri conditioning gap) × (Ituri death weight) = 0.0337**, with φ = 0.3419 calibrated to reproduce last run's 0.013 from last run's inputs | the flat margin existed *because* of the conditioning bias the Chapman bound measures; with the bound moving sharply, a flat margin is no longer coherent. **This is the one substantive change of method this run.** |
| Capture–recapture bound | B/A = 1.11; maximal nesting ⇒ 63.0 % | **B/A = 1.34; maximal nesting ⇒ 53.8 %** | Ituri's community stream, from the *same* ~36–43 % of health zones, now signals a third more deaths than the province-wide burial pillar, so the rise is not a coverage artefact; `s`'s absolute lower tail is widened 0.180 → 0.186 |
| κ | 0.967 → 0.969 | **0.971** | computed, not set: a fixed deficit of 134.6 deaths diluted by D 4 336 → 4 602 |
| λ (severity uplift) | 1.11 (first rise in four runs) | **1.10** | North Kivu's out-of-standard share reversed **back** 31.1 → 27.5 %; recoveries accelerated 17.9 → **24.25/day**; frontline-provider vaccination **launched in North Kivu** and expanded in Ituri (1 007) and Haut-Uélé; Isiro and Musienene ETCs opened — against Ituri's blood stock falling to 6 bags, North Kivu's ETC occupancy at 89.0 %, and five referral facilities found unfit |
| Delay-adjusted CFR | 0.4916 | **0.4904** | the crude CFR eased and `w0` (= ρ) rose slightly; effective denominator 98.24 % |
| Case-funnel prior (strand 2) | 0.555 (0.280–0.790) | **0.545 (0.265–0.813 fitted)** | **0.000** testing (throughput +11.6 % but positivity 15.9 → 16.6 %, so the two cancel); **−0.015** cascade (verification, investigation, transfer, follow-up, contacts/case **all five** down, plus Ituri's ring collapse and the Bunia strike); **+0.012** community (NK community alerts 42.2 → 64.4 %, post-mortem-only confirmations 33.0 → 30.0 %); **−0.007** periphery (8th province, Bas-Uélé's daily "weak community-death alerting", Bafwasende assaults, Avakubi/Butuhe closures, PK12 Isiro strike) |
| External anchors | Africa CDC/INRB/Imperial 30–40 %, WHO 2–4× added to the LEVEL (−0.025) | unchanged level; **BlueDot (9 Jun, ≈0.50 / ≈0.25) and ECDC (17 Jun, infections 3.0–10.2×) added** | both are June vintages and the ECDC one is on a different estimand, so they widen the **lower tail** (0.280 → 0.265) rather than move the centre |
| Backfill credit β | 0.060 (0.004–0.167) | **0.055 (0.004–0.153)** | a twelfth absent week **and** the first fully itemised eight-day window — the previous run's deferred trim is taken — but only −0.005 because no WHO weekly vintage corroborates it |
| **cases factor** | 1.70 (90 % 1.36–2.25) | **1.69 (90 % 1.35–2.29)** | current-gap factor 1.78 → **1.73×**: the better death side and lower λ pull the CFR strand up, the cascade deterioration pulls strand 2 down, and the two nearly cancel; the interval widens on the wider strand-2 lower tail |
| **deaths factor** | 1.25 (90 % 1.11–1.52) | **1.22 (90 % 1.09–1.48)** | current-gap factor 1.27 → **1.23×**: `s` +0.031 is the dominant move, κ +0.002 helps, ρ +0.002 hurts marginally; the interval narrows because the point moved toward 1 faster than the tail widened |
| death:case ascertainment ratio | 1.36× | **1.39×** | the burial pillar improved while the alert-to-test cascade fell |

**How the prior compared with what was observed, and what changed as a result.** The 2026-10-13 run is
not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture
line list exists for this outbreak — so it can only be checked against the mechanisms it named. Six of
its calls can be assessed:

* It restored a +0.015 testing credit on throughput rising 5.2 % **and** positivity falling to 15.9 %,
  while noting that "no larger credit is taken" because a one-week laboratory movement had failed to
  persist three times already. **Half of it did not persist again**: throughput kept rising (+11.6 %)
  but positivity turned back up to 16.6 %. The credit is therefore set to **zero**, not reversed —
  the fourth time in a row the laboratory signal has been half-right.
* It predicted the backfill channel would stay shut and deferred part of its β trim solely because of
  the missing 3 October sitrep. **The channel stayed shut and the 3 October gap is now filled in the
  CSV**, with a fully itemised eight-day window behind it. **β is trimmed as planned** — but only
  0.005, because the WHO weekly corroboration the previous run leaned on did not arrive.
* It held `s` at 0.740, below every observed aggregate, because North Kivu's measurement gap had
  merely *moved*, not closed. **It narrowed this week**: North Kivu published on 7 of 8 days instead
  of 5 of 7, its burial completion rose 53.0 → 60.3 % and its backlog fell 48 → 40. `s` is raised.
* It raised λ to 1.11 on North Kivu's out-of-standard share reversing upward to 31.1 %. **That
  reversed again** (27.5 %), and recoveries accelerated 36 %. λ is trimmed back to 1.10. The λ series
  is now 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 — it is oscillating within ±0.01 and should be read
  as stable near 1.10, not as trending.
* It flagged the capture–recapture bound as the reason `s` sat below the observed ratios, and widened
  `s`'s lower tail on B/A rising to 1.11. **B/A rose again, to 1.34, from the same zone coverage.**
  The flat margin the previous runs applied is no longer coherent with a bound that moves this much,
  which is why the margin is made responsive this run.
* It warned that the Africa CDC / WHO external anchors were "the weakest-dated input". **Two further
  outbreak-specific anchors surfaced this run, and both are older still** (June). That confirms the
  diagnosis rather than resolving it: the anchors are used to widen the lower tail, not to set the
  level.

**The one substantive change of method this run** is the responsive margin of §4.3 — replacing the
flat 0.013 with `φ × (Ituri conditioning gap) × (Ituri death weight)`, φ calibrated on the previous
run's own published margin. On this week's inputs it subtracts 0.0337 instead of 0.013, i.e. it
removes about two thirds of the `s` improvement the raw ratios would have delivered (0.805 → 0.771).

Net direction of travel: **the death side improved materially on a measurably better burial pillar;
the case side was flat, the gain from the better death side and the lower λ being spent on a
cascade that deteriorated on every indicator.**

## 10. Main uncertainties

1. **λ remains the single most influential assumption on the case side.** The script prints the
   sensitivity: at λ = 1.00 the case factor is **1.78**, at 1.10 it is **1.69**, at 1.25 it is
   **1.55**. If BDBV in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's
   2012 Isiro 54.8 %), `p/q → 1` and case underreporting collapses towards the death figure.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases
   is the closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
3. **β moves the headline directly.** Set β = 0 and the factors are **1.73 (cases) and 1.23 (deaths)**;
   at β's 95th percentile (0.153) they are **1.56 and 1.19** (printed by the script). It is calibrated
   from thirteen WHO/INSP weeks — one with a large reconciliation, twelve without — and an assumed
   2–3-week lag the repository does not measure. **This is also the exact boundary with the parallel
   late-reporting task**: if that task finds a materially larger pending stock than the ≈45–70 cases
   assumed here, β is too small and this forecast overstates permanent underreporting.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths cannot
   be used directly because INSP shows part of that flow is deaths of already-counted cases attached
   retrospectively.
5. **The responsive margin of §4.3 is new and its coefficient φ is calibrated, not estimated.** It is
   pinned to one data point — the previous run's own published margin — and it is linear in a
   conditioning gap that is itself a bound rather than a measurement. If φ were held at the old flat
   0.013, `s` = 0.792 and the death factor would be **1.20×**; if Ituri's true swab coverage were the
   maximal-nesting bound 0.538, `s` = 0.706 and the death factor **1.29×**. The published 1.22 sits
   between those, nearer the optimistic end.
6. **The two Ituri death-alert streams may not satisfy the capture–recapture assumptions.** The
   community pillar alerts all-cause deaths from ~36–43 % of the province's health zones; the burial
   pillar alerts deaths triaged for a safe burial province-wide. Different inclusion criteria would
   inflate the apparent non-overlap and make the bound too pessimistic. A proper estimate needs the
   two line lists with their overlap, which the repository does not contain and which remains the
   single highest-value missing dataset here.
7. **No WHO weekly vintage covers the anchor period.** Report 21 (data as of 4 October) is the latest
   anywhere in the repository, so verification, isolation/transfer, the community-death share and
   safe-burial coverage are all measured this week from INSP alone, and no external source confirms
   the week's counts. The previous two runs each had one.
8. **The failure mode is violence and refusal as much as logistics.** A body was forcibly taken from a
   burial team at Bafwasende; assaults there prevented the investigations around six confirmed cases
   outright; decontamination teams were assaulted at Butsili and Butanuka (Beni); North Kivu's teams
   worked under escort on five of eight days; 50 safe burials were pending in North Kivu for want of
   families' agreement; response teams were refused access to a church at Isiro where alerts had been
   signalled; the Avakubi and Butuhe control points stayed closed for insecurity; Ituri recorded
   resistance to safe burial at Bambu, Nia-Nia, Tchomia, Mangala and Mandima. Logistical failures are
   fixable; violent refusal is not.
9. **Every contact and alert denominator is explicitly unreliable.** The national contact base moved
   27 043 → 32 811 → 32 864 → 33 264 → 35 306 → 33 125 → 35 162 → 32 744 across province sets that
   changed every day; the alert table covered five or six of eight provinces with South Kivu absent
   throughout; Haut-Uélé's 13 October and North Kivu's 16 October blocks are verbatim repeats of
   earlier days; two verification percentages contradict their own numerators.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
    symptomatic infections were included, ascertainment would be materially lower: Richardson ET, et
    al., PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
    in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that
    village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this is not
    assessable and is deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2×
    *infection* multiplier is not comparable with the case multiplier reported here.
11. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (72.9 % of the caseload; swab/alert 72.2 %, rings 23.9 % on the days published, community
    pillar reporting from ~36–43 % of its zones, Avakubi closed, a providers' strike in Bunia and
    Bunia's contact follow-up at 26.0 %); to good-but-contested in North Kivu (swabbing without
    failure on the days measured, burial completion up to 60.3 %, but a 40-body backlog, teams under
    escort and assaulted, five unresolved transfer refusals); to thin in Haut-Uélé (4–5 of 7 zones
    reporting infection-prevention data, swab/alert 70.4 %, a sub-coordination relocated into a
    resistance zone, access refused to a congregation where alerts had been signalled); to essentially
    unmeasured in Bas-Uélé (46.3 % of notification sites functional, no reinforced point of entry,
    control-point staff on strike, "weak reporting of community death alerts" every day), Tshopo
    (swabbing refused and bodies seized at Bafwasende, three confirmed cases lost to view) and the
    three provinces absent from the tables (South Kivu, Sud Ubangi and the brand-new Nord-Ubangi).
12. **The external anchors remain the weakest-dated input, and got older.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, and the two added this
    run (BlueDot, ECDC) from June. A reader who treated any of them as current would put the case
    factor nearer 2.0–3.0×, outside this forecast's 90 % interval on the high side. They are used to
    widen the lower tail, not to set the level.
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture, only the bound of §4.3; **no
    suspected-case denominator** — WHO ceased updating suspected cases in June 2026 and the CSV's
    `national_cumulative_suspected_cases` column is blank from 2026-08-09 (last value 1 282 on
    2026-08-08), so "suspected cases never tested" **cannot be quantified at all** — the one signal
    the task names that the permitted evidence simply does not support; no refreshed WHO safe-burial
    coverage (now two vintages stale); no age- or sex-specific ascertainment; and no direct
    measurement of care-seeking behaviour beyond the refusal, absconding and attack incidents INSP
    happens to record.
14. **Fitted-prior approximation.** The Beta priors for `s`, strand 2 and β are pinned to their mean
    and their 5th percentile, so their achieved 95th percentiles (0.917, 0.813, 0.153) differ slightly
    from the targets (0.905, 0.785, 0.153) where a two-parameter Beta cannot satisfy all three. The
    script prints target and achieved side by side. The effect is to make the upper tails of the
    reporting rates marginally more generous than intended, i.e. the published factors' *lower* bounds
    (1.35 cases, 1.09 deaths) are a touch lower than the stated targets would give.

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows
  — **pass** (maximum published reporting rate 0.915, so no row is at 1.0 and no factor is at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error 1.1e-16 for the rates and 5.0e-3 for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns, byte-identical
  to `forecasts/underreporting/2026-10-13_full.csv`'s header); no `horizon` or `days_from_anchor`
  column; `country` = `DRC` on every row; one anchor (`2026-10-18`); rates to 3 dp and the factor to
  2 dp on every value — **pass**.
* Cases and deaths differ by 0.232 in reporting rate (0.590 vs 0.822), justified in §8 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel that transfers
  only 46.6 % of validated suspects, deaths have a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and is asserted
  against the cumulative series inside the script — including the raw anchor cells, the daily
  case/death reconciliation over all eight itemised days, the single-unit n°150 inconsistency, the
  provincial cumulative and incremental reconciliation at both anchors, the provincial laboratory
  positives against the provincial case increments, the national sample and positive totals, and the
  2026-08-02 death count used in ρ. Every web input is a published method, benchmark or external
  estimate cited with its URL and date (§3.1, §5, §6).
* The estimand is kept **disjoint from the parallel late-reporting task** by the explicit β step of
  §7; nothing in this file estimates how long a report takes to arrive.
* Re-running the script rewrites a byte-identical CSV (verified).
