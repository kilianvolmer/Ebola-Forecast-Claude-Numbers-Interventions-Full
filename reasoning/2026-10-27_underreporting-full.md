# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-10-27  **Information cutoff:** 2026-10-27 00:00 UTC
**Output:** `forecasts/underreporting/2026-10-27_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-10-27_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series, prints the sensitivities and
runs the self-check. Deterministic (`numpy` `default_rng` seed 20261027, 600 000 draws; run with
`python3.13`, numpy only, no scipy — `python3` in this container has no numpy). Re-running it rewrites
a byte-identical CSV.

**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
/ confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step of this model: §7's backfill credit
**β**, which takes the *current* observed gap and credits back the share of the currently-missing
stock that retrospective reconciliation will still recover (`p = p_gap + β(1 − p_gap)`). Everything β
credits back belongs to the late-reporting task; everything left is the permanent, never-reported
share reported here. This is a present-state nowcast keyed to `anchor_date`: it is **not** a four-week
forecast of counts, regime or spillover, it has no `+1..+4` horizons and no `horizon` /
`days_from_anchor` column.

**Prior mounted:** `forecasts/underreporting/2026-10-20_full.csv` and
`reasoning/2026-10-20_underreporting-full.md`, used as a prior and compared against in §9, not copied.
No `prior_forecasts/` directory exists in this container, so the in-repo previous run is the
comparison. All counts below were re-read from `data/processed/` and `data/*-summaries/`; nothing is
carried from the older reasoning files except where that is stated and the figure is a *previous run's
own published parameter* (e.g. the pooled community-death numerator through 18 Oct, the κ reference,
the φ calibration, strand 2's starting level).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-24** | **9 964** | **4 841** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-24,9964,4841,2670,,,1008,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The series' last row is 2026-10-24 and it carries **both**
cumulatives, so the anchor is 2026-10-24 for both metrics. The script asserts the raw CSV cells before
any repair is applied (`RAW["2026-10-24"] == ("9964","4841","2670","1008")`, `RAW["2026-10-23"] ==
("9876","4803",…)`, and the previous anchor `RAW["2026-10-18"] == ("9552","4602",…)`), and asserts
that no later date in the file carries either cumulative.

- crude confirmed CFR at the anchor **4 841 / 9 964 = 48.585 %** (48.178 % at the previous anchor —
  the long slow decline of the crude CFR has **reversed** this week);
- recovered 2 670 (+120 over six days = 20.0/day, against 24.25/day last period);
- suspected cases in isolation 1 008.

Corroborated to the unit by **INSP situation report n°163** for the reporting day of 24 October
(`spread_summary.json`, entry `DRC`): *"88 new confirmed cases in three provinces — Ituri (44),
Nord-Kivu (39) and Haut-Uélé (5) — with 26 community deaths confirmed by post-mortem swab (14 in
Nord-Kivu, 11 in Ituri and 1 in Haut-Uélé) and 12 deaths of confirmed cases in treatment centres (6 in
Ituri and 6 in Nord-Kivu), for 38 confirmed deaths on the day. Of 512 samples analysed, 88 (17.2 %)
were positive … Cumulative national totals reach 9 964 confirmed cases and 4 841 confirmed deaths."*

**Supporting figures at the anchor:** **66 of 178 health zones (37.1 %)** and 246 of 3 104 health
areas (7.9 %) across **eight** provinces — unchanged for a second week; no ninth province and no new
health zone during the window. Ituri is down to **72.0 % of cumulative confirmed cases** (72.9 % at the
previous anchor), the lowest reading of the outbreak.

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 7 179 | 3 355 | 46.7 % |
| Nord-Kivu | 2 251 | 1 262 | 56.1 % |
| Haut-Uélé | 436 | 190 | 43.6 % |
| Tshopo | 77 | 27 | 35.1 % |
| Bas-Uélé | 13 | 4 | 30.8 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud-Ubangi | 2 | 1 | 50.0 % |
| Nord-Ubangi | 3 | 1 | 33.3 % |
| **total** | **9 964** | **4 841** | **48.6 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted in the script, as is the same
reconciliation at the previous anchor). Bas-Uélé is carried from n°148 (9 October); South Kivu from
May, Sud-Ubangi from 22 September; Nord-Ubangi moved 2 → 3 cases on 19 October.

### 1.1 In-repo data corrections applied

Only **two blank-cell repairs** remain, both outside the anchor window and both sourced to a named
sitrep, and both are asserted to be blank in the raw CSV before being filled:

* **2026-10-07** — both cells blank; INSP sitrep **n°146** gives **8 787 / 4 242** (quoted verbatim in
  `spread_summary.json`);
* **2026-10-08** — both cells blank; INSP sitrep **n°147** gives **8 845 / 4 275**.

Rows are still absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the incidence
reconstruction of §3 interpolates the cumulative linearly across those eight days (the script prints
the list and asserts that none falls on or after 19 October). **The anchor period itself (19–24
October) has no gaps at all** — all six days carry an itemising sitrep (n°158–163).

### 1.2 Source reconciliation, and the one residual inconsistency

1. **Five of the six days reconcile EXACTLY**, day by day, for both cases and deaths (asserted
   individually in the script).
2. **One localised inconsistency, on 21 October (sitrep n°160).** Its provincial lines give 71 new
   confirmed cases (Ituri 40 + Nord-Kivu 27 + Haut-Uélé 4) and 41 confirmed deaths of the day
   (23 community + 18 CTE), but the national cumulative moves only 9 704 → 9 765 (+61) and
   4 687 → 4 727 (+40). **Both shortfalls sit in Nord-Kivu**, whose provincial cumulative moves
   2 146 → 2 163 (+17) against the 27 cases its own line reports. The script asserts that this is the
   *only* day on which the daily itemisation and the cumulative disagree, and that the whole-window
   residual is exactly +10 cases and +1 death. The same 10 cases appear as the only gap between the
   provincial laboratory positives and the provincial case increments.
3. **Laboratory reconciliation is otherwise exact.** Over the six days the provincial positive counts
   reproduce the provincial case increments to the unit — Ituri 219 = 219, Haut-Uélé 21 = 21, Tshopo
   4 = 4 (all asserted) — and the four provincial laboratory lines plus Nord-Ubangi's single case of
   19 October sum to the 422 reported new confirmations.
4. **External corroboration RETURNED this week, and it is exact.** **WHO AFRO external situation
   report 23, data as of 19 October 2026** (`spread_summary.json`, DRC and provincial entries),
   reproduces the in-repo series to the unit: **9 637 confirmed cases and 4 646 confirmed deaths**,
   which is exactly the CSV's `2026-10-19` row. Its *"an additional 572 confirmed cases and 265
   confirmed deaths were reported since external situation report 22"* implies 9 065 / 4 381 at the
   previous vintage: the deaths match the CSV's 2026-10-11 cell exactly, and the cases match sitrep
   n°150's **headline** 9 065 rather than its narrative 9 066 — which retrospectively resolves last
   run's single-unit ambiguity. A second, independent vintage, **ECDC's communicable-disease threats
   bulletin with data to 20 October 2026** (<https://www.ecdc.europa.eu/en/epipulse_event/2090>,
   retrieved 2026-10-27), gives 9 704 / 4 687, again the CSV's 2026-10-20 row exactly. *Those two web
   figures are quoted only as corroboration; every count used in this forecast is the in-repo one.*
   Report 21 (4 October) had already reproduced 8 603 / 4 148, DON618 7 890 / 3 799 at 23 September
   (<https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>) and CDC MMWR 75(35)
   5 458 / 2 606 at 21 August (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>). **Retrospective
   revision of the national series is therefore ruled out up to 20 October**, which is the main reason
   β is trimmed again (§7).

Residual divergences carried as uncertainties rather than reconciled away:

1. **WHO still publishes no community/treatment-facility death split.** Report 23 reproduces the
   counts but carries no weekly community-death share, and report 22 is referenced by report 23
   without being extracted, so ρ's WHO term is now **two vintages stale** (§4.1).
2. **WHO's and INSP's safe-burial readings disagree sharply.** Report 23 says national safe-and-
   dignified-burial requests averaged *"approximately 180 per day in October compared with 140 in
   September"* and that the proportion completed rose *"from approximately 81 % in early October to
   95 % by 19 October (three-day moving average)"*. INSP's own provincial pillars for the same window
   give Ituri 340 of 513 alerts buried (66.3 %) and Nord-Kivu 226 of 443 expected deaths (51.0 %). The
   alert **volumes** agree (INSP's four reporting provinces sum to ≈ 158/day), the **completion rates**
   do not. This forecast uses INSP's, which are the itemised, province-level figures; WHO's is noted
   as a level check that would, if taken, raise `s` materially (§10.3).
3. **Verification and investigation denominators are partly unpublished.** Only three of the six days
   give an explicit verified count (19 Oct 3 184/3 184; 20 Oct 3 643 classified of 3 856, 213 left
   unclassified in Nord-Ubangi and Sud-Ubangi; 23 Oct 3 427/4 068, with Nord-Kivu leaving 626 of
   2 074 unverified including 972 carried over). The pooled rate is computed over those three days
   only, and the script asserts the sums.
4. **Provincial coverage of the alert table keeps moving.** Six provinces transmitted on 19 October,
   seven on 20 October, five on 21–23 October and **four** on 24 October (Bas-Uélé, Sud-Ubangi and
   Tshopo all absent). Contact-follow-up tables covered seven provinces on 19 October, six on 20–21
   and five on 22–23.
5. **Haut-Uélé transmitted infection-prevention data from only 4 of its 7 affected health zones** on
   every day it reported, and **Ituri's community-engagement reporting covered 10–13 of its 28
   affected health zones (35.7–46.4 %)**, with a strike of the risk-communication actors in Bunia.
6. **Nord-Kivu's own health-zone count contradicted itself**: the provincial table gave 16 of 34 on
   21–22 October and 17 of 34 on 23–24 October while the narrative kept saying 17 and the national
   total stayed at 66 (sitreps n°160–162). Bas-Uélé's affected-zone count was likewise revised 3 → 4
   between n°162 and n°163.

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC). **No
current-outbreak count in this document comes from the web**; web sources are used only for published
methods, CFR benchmarks, external ascertainment anchors, two demographic background statistics (§4.3)
and the two corroborating vintages named above, each cited with URL and date.

## 2. Anchor period (19 – 24 October 2026, sitreps n°158 – n°163)

The anchor moved **six days** (previous anchor 2026-10-18). **All six days carry an itemising sitrep.**

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|
| 19 Oct | n°158 | 85 | 29 | 15 | 514 | 9 637 | 4 646 |
| 20 Oct | n°159 | 67 | 23 | 18 | 462 | 9 704 | 4 687 |
| 21 Oct | n°160 | 71 (cum +61) | 23 | 18 | 580 | 9 765 | 4 727 |
| 22 Oct | n°161 | 51 | 12 | 18 | 545 | 9 816 | 4 757 |
| 23 Oct | n°162 | 60 | 31 | 15 | 450 | 9 876 | 4 803 |
| 24 Oct | n°163 | 88 | 26 | 12 | 512 | 9 964 | 4 841 |
| **6 days** | | **422** (cum +412) | **144** | **96** | **3 063** | | **+239** |

* incidence per day eased 574/8 = 71.75 → **412/6 = 68.67 cases/day (−4.3 %)**; deaths **rose** 33.25 →
  **39.83/day (+19.8 %)**. Per-day rates are used throughout, because the windows differ in length;
* **incremental CFR 239/412 = 58.01 %** (46.34 % last period) — the crude cumulative CFR rises
  48.18 → **48.59 %**, the first sustained rise of the outbreak;
* **intra-CTE confirmed deaths rose from 94/8 = 11.75/day to 96/6 = 16.00/day (+36 %)**, far faster
  than the hospitalised census (≈ 930 → 1 029–1 130). Community deaths rose only 21.5 → 24.0/day;
* **community share of the period's confirmed deaths 144/240 = 60.00 %** (64.66 % last run) —
  *better*, i.e. relatively more deaths now occur inside a treatment centre;
* **34.95 % of the period's new confirmations were community deaths confirmed only post mortem**
  (144/412, against 29.97 % last run) — *worse*. The two move in opposite directions because the case
  denominator fell while deaths rose; both are reported and both are used, in §4.1 and §6 respectively;
* provincial increments over the six days: **Ituri +219 cases / +138 deaths (incremental CFR 63.0 %)**,
  **Nord-Kivu +167 / +86 (51.5 %)**, Haut-Uélé +21 / +13 (61.9 %), Tshopo +4 / +2, Nord-Ubangi +1 / 0.
  **For the first time in six weeks the two burden provinces did NOT swap**: both rose;
* death weights for the period, used throughout §4: **Ituri 57.74 %, Nord-Kivu 35.98 %, Haut-Uélé
  5.44 %, Tshopo 0.84 %**. All four are measured, so no renormalisation is needed this run;
* WHO report 23's independent 21-day comparison: **1 466 confirmed cases in 29 Sep – 19 Oct against
  1 328 in 8 – 28 Sep (+10.4 %)** and **692 confirmed deaths against 644 (+7.5 %)**; 50 of the 66
  affected health zones (75.8 %) reported at least one new confirmed case in the latest 21 days,
  incidence rising in 31 and falling in 21.

## 3. Method and the delay-adjusted observed CFR

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is than
death ascertainment — the "missed milder cases" signal. It yields only the **ratio**, so `q` is built
bottom-up from where deaths occur and how they are captured (§4), `p` is recovered from the ratio (§5)
and blended with an independent surveillance-funnel + external-anchor prior (§6), and a final step
credits back the share of the currently-missing stock that retrospective reconciliation will still
recover (§7). Everything is propagated by Monte Carlo.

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
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-10-27).
The regularised incomplete gamma function is implemented directly in the script (series + continued
fraction) because scipy is not available in this container.

* Crude CFR 4 841/9 964 = 0.48585 → **delay-adjusted CFR = 0.4943** at `w0 = 0.617, μ = 6 d`
  (0.4904 last run).
* Effective denominator **9 793 of 9 964 reported cases (98.28 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death.
* Sensitivity, printed by the script: **0.4892** (`w0 = 0.78, μ = 4`) to **0.5030** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.4943, 0.025) truncated [0.42, 0.62]**. The upper truncation is widened from 0.60
  to 0.62 this run for a reason that is new and quantified: **2 453 of 9 964 confirmed cases (24.6 %)
  have no recorded outcome** (9 964 − 4 841 deaths − 2 670 recoveries), and the **resolved-outcome CFR
  is 4 841/7 511 = 64.4 %**, essentially unchanged from 64.3 % at the previous anchor. The delay
  adjustment corrects only the right-censoring of *deaths*; it cannot see that recoveries are
  ascertained more slowly still. If the eventual confirmed CFR settles materially above 0.49, case
  ascertainment is worse than published here, so the extra room is put on the side that widens the
  case *lower* tail.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 19 Oct | 29/44 = 65.9 % | `spread_summary.json` (n°158) |
| 20 Oct | 23/41 = 56.1 % | n°159 |
| 21 Oct | 23/41 = 56.1 % | n°160 |
| 22 Oct | 12/30 = 40.0 % | n°161 |
| 23 Oct | 31/46 = 67.4 % | n°162 |
| 24 Oct | 26/38 = 68.4 % | n°163 |
| **Pooled itemised flow 19 – 24 Oct** | **144/240 = 60.00 %** (64.66 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 24 Oct** | **1 890/2 939 = 64.31 %** (1 746/2 699 = 64.69 % last run, + 144/240) | arithmetic |
| **WHO, week 28 Sep – 4 Oct (STALE ×2)** | 150/224 = **67.0 %** | `context_summary.json` |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.6431 × (4 841 − 1 707)) / 4 841 = (945.7 + 2 015.4)/4 841 = 0.6117
```

**ρ is the same documented, fixed blend the four previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.6117 (cumulative-consistent) + 0.22 × 0.6000 (current flow) + 0.13 × 0.6696 (WHO week)
  = 0.39758 + 0.13200 + 0.08705 = 0.61663  →  0.617
```

→ **ρ ~ N(0.617, 0.055) truncated [0.46, 0.82]**, against 0.627 last run. The sd is **held** at 0.055:
INSP's flow moved 4.7 points in one week, its largest single-week move in a month, which argues for
width; and WHO's term — the only independent measurement of the same quantity — is now two vintages
stale and cannot be checked at all, which argues for width as well.

*Independent corroboration of the sub-category.* Nord-Kivu's case-management block last week measured
WHO's "non-dedicated health establishment" share directly at 55.1 % (14 Oct) and 63.2 % (15 Oct),
before any home deaths are added; this week it publishes the equivalent as **147 of 495 patients
(29.7 %) cared for outside a CTE/CT** on 24 October, 138/477 (28.9 %) on 22 October and 107/447
(23.9 %) on 23 October. It is noted, not added to the blend, to avoid double-counting deaths already
inside INSP's daily split.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**,
unchanged across all runs.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches the
body → post-mortem swab taken → tested). Alert counts are as published, i.e. **including alerts carried
over from the previous day** — the same convention as the four previous runs, so the weeks are
comparable.

| Province | swab/alert, anchor period | previous week | note |
|---|---|---|---|
| **Ituri** (5 of 6 days) | **292/437 = 66.82 %** | 544/754 = 72.15 % | burial completion **340/513 = 66.28 %** (was 68.4 %); 22 Oct publishes burials but no swab figure; explicit burial failures on 19, 20, 21 and 24 Oct (21, 22, 23, 22) with resistance recorded at Bambu, Mangala, Fataki and Mandima (24 Oct) |
| **Ituri, alternative denominator** | **189/245 = 77.14 %** swab / **body reached** (19–21 Oct) | 488/607 = 80.4 % | conditions on the body having been reached, so it is an **upper** reading; printed as a sensitivity, not used |
| **Nord-Kivu** (ALL 6 days) | **362/382 = 94.76 %** on new alerts | 381/381 = 100.0 % on 7 of 8 days | burial completion against *expected deaths* **226/443 = 51.02 %** on the four days the carry-over is published (was 398/660 = 60.3 %); the backlog **grew** 40 → 44 → 57 → 45 → … → **50 "for lack of agreement of the families"** (24 Oct); one body unswabbed at Vuhovi (19 Oct) and one at Musienene (20 Oct) for community/family resistance; burials escorted at Bundji, Masiani and Musienene on five of six days |
| **Haut-Uélé** (3 days with both figures) | **16/20 = 80.00 %** | 19/27 = 70.4 % | 20 Oct publishes no burial data; 21 Oct gives 2 burials/1 swab with no alert denominator (one refusal at Wamba); 22 Oct gives 6 alerts/3 burials with no swab figure (two refused at Boma Mangbetu and Legu); 19 Oct: **two families refused both the burial and the swab at Isiro** |
| **Tshopo** (3 days) | **3/18 = 16.67 %** | 7/15 = 46.67 % | **collapse**: on 19 Oct five of six burials were impossible "in the absence of the families"; on 20 Oct nine bodies could not be swabbed and **the body of the 71st confirmed case was recovered by the family before the safe burial**; on 21 Oct no burial at all (six deferrals) and four bodies unswabbed |
| **death-weighted across provinces** | **77.17 %** observed / **77.04 %** conservative | 82.35 % / 80.46 % | weights = the period's provincial death increments (§2); all four measured provinces carry the whole death weight, so no renormalisation |
| WHO safe-burial completion, report 23 | ~95 % by 19 Oct (3-day MA), ~180 requests/day | 86.5 % (week to 20 Sep) | a **disagreement**, not a confirmation — see §1.2 and §10.3; used only as a level check |

**The conservative branch uses the same imputation rule as the four previous runs** — *a province-day
on which the burial pillar did not itemise swabs is imputed at that province's own burial-completion
rate, the only coverage measurement the pillar gives for such a day*. This run there are two such days
that publish an alert denominator (and Nord-Kivu has none, a first):

```
Ituri    22 Oct: 76 alerts imputed at 0.6628 → 50.4 swabs;  (292 + 50.4)/513 = 0.6674
Haut-Uélé 22 Oct: 6 alerts imputed at 19/26 = 0.7308 → 4.38 swabs; (16 + 4.38)/26 = 0.7840
death-weighted conservative = 0.5774×0.6674 + 0.3598×0.9476 + 0.0544×0.7840 + 0.0084×0.1667 = 0.7704
```

#### 4.3 Capture–recapture bound, the demographic ceiling (new this run), and the margin

Ituri publishes two partially overlapping capture streams for deaths. Over the five days on which the
burial pillar itemises swabs (19, 20, 21, 23, 24 October):

* **stream A** — safe-burial-pillar death alerts: **437**;
* **stream B** — community-engagement-pillar death alerts: **801** (139 + 186 + 135 + 128 + 213),
  reported from only **10–13 of the province's 28 affected health zones (35.7–46.4 %)**.

**B/A was 0.60 four runs ago, 1.00 three ago, 1.11 two ago, 1.34 last run, and is now 1.83.** The
overlap `m` is not published, so a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated
as a **bound** (technique: Polonsky JA, Böhning D, Keita M, et al., *Novel use of capture-recapture
methods to estimate completeness of contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg
Infect Dis 2021;27(12):3063–72, <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 292/N̂ |
|---|---|---|
| 437 (maximal nesting) | 801 | **36.5 %** |
| 400 | 875 | 33.4 % |
| 350 | 1 000 | 29.2 % |
| 300 | 1 166 | 25.0 % |
| 250 | 1 399 | 20.9 % |

**The one substantive change of method this run: a demographic plausibility ceiling on N̂.** Last run
noted that the bound "bounds rather than measures". It has now broken. Stream B signals 801 deaths
over five days from roughly 36–46 % of Ituri's affected health zones. Ituri's population is about
**5.0 million in 2026** (4 392 200 in 2020, <https://en.wikipedia.org/wiki/Ituri_Province>, retrieved
2026-10-27, grown at ~2.2 %/yr), and DR Congo's crude death rate is about **8.5 per 1 000 per year**
(World Bank 2023,
<https://www.macrotrends.net/global-metrics/countries/cod/democratic-republic-of-congo/death-rate>,
retrieved 2026-10-27). That is **116.6 all-cause deaths per day province-wide, 583 over the five
days** — so stream B exceeds the *entire province's* all-cause mortality by 37 % while covering less
than half its affected zones. Stream B therefore cannot be a clean capture of distinct deaths; it must
contain duplicate, repeat and non-death notifications, which inflates the apparent non-overlap and
makes the raw bound too pessimistic. N̂ is capped at the demographic ceiling (which is itself generous:
the burial pillar's catchment is the 28 affected health zones, not the whole province):

```
N̂ = min(801 Chapman, 583 all-cause)  = 583
capped bound coverage = 292 / 583 = 0.5011     (uncapped would be 0.3645)
conditioning gap      = 0.6682 − 0.5011 = 0.1671        (0.1834 last run)
```

The responsive-margin rule introduced last run is otherwise **unchanged**, with the same φ calibrated
so that it reproduces the 2026-10-13 run's published flat margin (0.013) from *that* run's own inputs
(gap 0.699 − 0.630 = 0.069 at an Ituri death weight of 0.551 ⇒ weighted gap 0.0380; 0.013/0.0380 =
0.3419):

```
φ = 0.3419 (unchanged)
margin = 0.3419 × 0.1671 × 0.5774 = 0.0330          (0.0337 last run)
s = 0.7704 − 0.0330 = 0.737
```

→ **`s` ~ Beta(11.36, 4.05), mean 0.737 (90 % 0.542–0.896)**, against 0.771 (0.585–0.917) last run.
The target 95th percentile was 0.880; a two-parameter Beta pinned to the mean and the 5th percentile
achieves 0.896, which the script prints. The 5th percentile is placed so that the **absolute** lower
tail is wider than last run's (0.771 − 0.585 = 0.186 → 0.737 − 0.542 = 0.195), because the ceiling is
new and the bound it replaces moved a long way.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: at the **old flat 0.013 margin** `s` = 0.757 and the death factor **1.23×**; with **no
margin at all** `s` = 0.770 and **1.22×**; with the **uncapped** Chapman bound `s` = 0.710 and
**1.29×**; if Ituri's true swab coverage were the capped bound itself (0.501), `s` = 0.674 and
**1.33×**. The published 1.25× sits just above the middle of that range.

**`κ` — residual permanent loss.** For (i) the pre-detection period (the cluster dates to 1 April
2026, health signal 5 May, notification 8 May, laboratory confirmation 14–15 May; a retrospective
review at Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths
epidemiologically linked but never laboratory-confirmed and so excluded from the confirmed count. This
is a **fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − (1 − 0.967) × 4 080 / 4 841 = 1 − 134.6/4 841 = 1 − 0.02781 = 0.972
```

→ **κ ~ N(0.972, 0.028) truncated [0.86, 1.0]** (0.971 last run). Computed, not set.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies
a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.617 × 0.97) / (0.383 × 0.737) = 0.59849 / 0.28227 = 2.1203
q_gap  = κ · (a + s·R)/(1 + R)     = 0.972 × (0.97 + 0.737 × 2.1203)/3.1203
       = 0.972 × 2.5327/3.1203     = 0.972 × 0.81167 = 0.7889
```

→ **q_gap (current death gap) = 0.789 (MC median 0.789, 90 % 0.624–0.897)**, i.e. a current-gap death
factor of **1.27×**, against 0.811 / 1.23× last run. The death side worsened on three of five inputs:
`s` −0.034 (the dominant move), ρ −0.010 (favourable, small), κ +0.001 (favourable), `a` unchanged.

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

**λ — severity uplift of this outbreak over the pooled benchmark: 1.10 → 1.12**, sampled as
**N(1.12, 0.12) truncated [0.85, 1.60]**. A small rise. A higher CFR_true means *less* of the observed
48.6 % CFR has to be explained by missed mild cases, so a higher λ pushes case underreporting **down**.

*Upward (why λ is raised)*
* **In-treatment-centre mortality rose sharply**: intra-CTE confirmed deaths 11.75 → **16.00/day
  (+36 %)** on a hospitalised census that rose only ~8 % (≈ 930 → 1 029 on 19 Oct per WHO report 23,
  1 130 on 22 Oct per INSP).
* **The incremental CFR rose in both burden provinces at once for the first time in six weeks** —
  Ituri 44.5 → **63.0 %**, Nord-Kivu 50.2 → **51.5 %** — instead of swapping. The five previous
  swaps were the stated reason for discounting these numbers; that reason does not apply this week.
* **Nord-Kivu's care is at its capacity ceiling**: beds for suspected cases **97.9 % occupied
  (188/192)** on 24 October and 91.7 % on 23 October, overall occupancy 82.7–84.9 %, **147 of 495
  patients (29.7 %) cared for outside a CTE/CT**, ambulance response capacity **50 % (14 of 28 runs)**
  and no ambulance in six health zones (Lubero, Masereka, Biena, Manguredjipa, Vuhovi, Mabalako).
* **Ituri's blood supply "remained insufficient" on every day of the window**; 11–20 Mandima patients
  went unfed; the Biakato Mayi transit CTE lacked drinking water and at Biakato Mines **bodies were
  decontaminated in the same room as living patients** (23 Oct); reception capacity stayed low at Aru,
  Mambasa, Kilo, Lolwa, Mandima and Biakato.
* **Nord-Ubangi has neither a CTE nor an isolation structure** (24 Oct); Bas-Uélé's standardised CTE
  is still under construction, with suspects isolated in ordinary health facilities (118 on 23 Oct);
  Tshopo's CTE Meteo admitted one of its own nurses as a confirmed case (23 Oct).
* **Recoveries decelerated** 24.25 → **20.0/day (−17.5 %)**.

*Downward (why the rise is only +0.02)*
* **Transfer of validated suspects improved 46.6 → 49.7 %** and **contact follow-up 79.0 → 84.6 %**,
  both of which should bring patients in *earlier*, lowering the true CFR.
* **Ituri's bed occupancy stayed at 38–49 %** throughout; a new transit centre opened at Bafwambaya
  (Nia-Nia, 22 Oct) and 100 bags of blood had arrived on 18 October.
* Frontline-provider vaccination continued to expand, and the multi-partner clinical training
  programme continued (WHO, 19 Oct).
* A one-week CFR rise immediately after an eight-day case surge (574 cases) is **partly the lagged
  mortality of that cohort**, a timing effect the delay adjustment of §3 already handles rather than
  a virulence signal. This is the main reason the move is +0.02 and not larger.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → **1.12**. It oscillates within ±0.02 of 1.11 and
should be read as stable, not trending.

→ **CFR_true = 0.328 × 1.12 = 0.3674** (MC median 0.367, 90 % 0.282–0.465).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.7431 (MC median 0.741, 90 % 0.562–0.956)** (0.7357 last run),
capped at 1 because a death must first be a case and post-mortem swabbing is the principal
death-capture route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q = 0.7889 × 0.7431 = 0.5863** → MC median **0.576 (90 % 0.407–0.773)**.

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(4.23, 3.46), mean 0.550 (90 % 0.265–0.821)** — up from 0.545, as the net of four named
movements. The target 95th percentile was 0.790; the two-parameter Beta pinned to the mean and the
5th percentile achieves 0.821 (printed by the script).

```
strand 2 = 0.545  +0.015 (testing)  +0.010 (alert cascade)  −0.010 (community)  −0.010 (periphery)
         = 0.550
```

**(+0.015) Testing: throughput AND positivity both moved favourably — the first clean double move in
five weeks.**

| Indicator | Anchor period 19 – 24 Oct | Previous week 11 – 18 Oct | Direction |
|---|---|---|---|
| **Samples analysed per day, three burden provinces** | **495.3** (2 972 over 6 d) | 421.0 | **better, +17.7 %** |
| **Test positivity, pooled three burden provinces** | **417/2 972 = 14.03 %** | 16.60 % | **better** |
| Test positivity, Ituri | 219/1 491 = **14.69 %** | 18.96 % | better |
| Test positivity, Nord-Kivu | 177/1 372 = **12.90 %** | 13.91 % | better |
| Test positivity, Haut-Uélé | 21/109 = **19.27 %** | 16.00 % | worse, tiny denominators |
| **National samples per day / positivity** | **510.5 / 13.78 %** | 446.2 / 16.05 % | **both better** |

The previous run credited nothing because only one of the two legs moved favourably. This week both
did, so the standard **+0.015** credit is restored. It is **not** enlarged beyond the standard credit
because the laboratory signal has now failed to persist four weeks in a row. The absolute level still
matters more than the direction: 14.0 % positivity on roughly 495 samples/day against a laboratory
capacity WHO now puts at **over 5 000 samples/day across 26 laboratories** (report 23, 19 Oct; the
newest at Biakato in Mandima) means the testing net is nowhere near saturating the infection stream.
Africa CDC reads the same signal the same way, repeating for the days of the period that *"testing
continues to reach only a fraction of the infections occurring"* (`context_summary.json` 265).

The testing signal deserves its weight because it is nearly free of denominator problems: the
provincial positive counts reconcile **exactly** to the provincial case increments (asserted), apart
from the ten cases of n°160 (§1.2).

**(+0.010) The alert cascade improved on the finding-and-following end and deteriorated on a backlog.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Alert volume** | 20 445 over 6 d = **3 407.5/day** | 3 223.9/day | **better, +5.7 %** (WHO independently records +26.1 % to 3 327/day for 12–18 Oct) |
| **Contact follow-up (INSP, pooled)** | 167 036/197 428 = **84.61 %** | 79.03 % | **much better** (95 % is the stated threshold) |
| **Transfer of validated suspects to a CT/CTE** | 1 554/3 124 = **49.74 %** | 46.59 % | **better** |
| **Contacts under follow-up per case notified in previous 21 d** | 32 904.7/1 420 = **23.2** | 22.8 | better, still far under the 40–60 Africa CDC targets |
| **Investigation of validated suspects** | 2 892/3 124 = **92.57 %** | 97.97 % | **worse** |
| **Alert verification (INSP, pooled, 3 days)** | 10 254/11 108 = **92.31 %** | 97.79 % | **worse** |
| **Nord-Kivu IPC rings opened** | 59/101 = **58.4 %** (16/28, 29/51, 14/22) | — | published for the first time in weeks |
| **Ituri household decontamination** | 170/197 = **86.3 %** (47/50, 32/43, 47/54, 44/50) | 250/317 = 78.9 % (WHO, 12–19 Oct) | better |

The epicentre's contact tracing is the clearest single improvement: Ituri's provincial follow-up went
69.9 % (18 Oct) to 92.8 %, 87.0 %, 86.2 %, 93.8 % and 92.2 % across 20–24 October, and Bunia's own
rate — 26.0 % at the previous anchor — had recovered to 38.8 % by 19 October and is no longer listed
among the critical zones. Against that, the verification and investigation falls are concentrated on
one day: Nord-Kivu left **626 of 2 074 alerts unverified on 23 October, 972 of them carried over**,
and 85 of the 100 uninvestigated validated suspects that day were Nord-Kivu's. A backlog under a
rising alert volume is a different failure from a narrowing net, which is why the net credit is a
small **+0.010** rather than larger. Critical zone-level follow-up gaps persisted throughout
(Kayna 0/330 and Manguredjipa 0/71 on 24 Oct, Lita 32.5 %, Bambu 28.0 %, Kalunguta 54.7 %,
Nia-Nia 54–70 %).

**(−0.010) The community and post-mortem streams went the wrong way.**

* **Post-mortem-only confirmations rose 29.97 % → 34.95 %** (144 of 412): more than a third of
  confirmations are again of people never detected alive. This is the previous runs' named "single
  most direct indicator that the living-case funnel is catching more of its stream", and it
  deteriorated by 5 points.
* **Nord-Kivu's community-alert notification fell 64.4 % → 61.5 %** (2 400 of 650 × 6 expected; daily
  29.4, 58.9, 67.7, 76.3, 68.5, 68.5 %) — no verbatim repeats this week, unlike the two previous runs.
* Ituri's community-engagement reporting still covers only **10–13 of its 28 affected health zones
  (35.7–46.4 %)**, with a **strike of the risk-communication actors in the Bunia health zone**, and
  only **15 of Ituri's 36 health zones (41.7 %) know the reporting mechanism** (17 and 24 Oct).
* Partly offsetting, the community share of confirmed deaths fell 64.66 % → 60.00 %, i.e. relatively
  more deaths now happen inside a treatment centre. Both readings are reported; the net is −0.010.

**(−0.010) The periphery degraded, with a large new signal.**

* **Travellers are now refusing screening at scale**: **969 of 3 247 (29.8 %) refused screening at the
  Pluto control point (Mongbwalu, Ituri) on 23 October**, and **921 of 2 354 (39.1 %) at Nzebi on
  24 October**. Nothing of this magnitude appears in any previous window.
* **Confirmed cases absconded from isolation in two provinces**: from the Wapinda general referral
  hospital in Nord-Ubangi (24 Oct) and from the Boma Mangbetu CTE in Haut-Uélé (23 Oct). The family of
  a suspected case at Yakoma refused his isolation.
* **Tshopo:** four confirmed cases still refused hospitalisation (three at Bafwasende) on 23 October;
  families prevented swabbing on 19–21 October; **the body of the 71st confirmed case was recovered by
  the family before the safe burial** (20 Oct).
* **Haut-Uélé:** **five confirmed cases of the Bolebole axis remained in the community**, preventing
  the decontamination of their households (23 Oct); IPC supervisors were not activated in four of its
  health zones; two families refused both burial and swab at Isiro (19 Oct).
* **Bas-Uélé:** **none of its 23–26 validated suspected cases was transferred to a transit or
  treatment centre on any day** of the window; its standardised CTE is still under construction; it
  transmitted no alert data at all on 24 October; 13 of its point-of-control alerts that day were all
  invalidated after verification.
* **Points of entry:** the **Avakubi control point (Ituri) remained non-functional for insecurity**
  throughout; **Butuhe (Nord-Kivu) has been closed since 26 September — four weeks**; South Kivu's
  points of entry still have no isolation facility and its reporting completeness stayed at 55.6 %.
* **A confirmed-positive one-year-old's body was intercepted at the Foner Kasindi control point in a
  public transport vehicle coming from Mutwanga** and heading toward the Ugandan border (22 Oct) —
  documented movement of a confirmed case out of an affected zone.
* Offsetting: **no ninth province was affected** and no new health zone entered during the window, the
  first such week in some time.

**External ascertainment anchors.** Their level adjustment (−0.025 for the Africa CDC / INRB /
Imperial estimate) is already inside the 0.545 this run starts from. A web check on 2026-10-27 found
**no newer outbreak-specific ascertainment estimate**; the set is unchanged and another week older:

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
  (21 Aug 2026); <https://news.cgtn.com/news/2026-08-22/DR-Congo-Ebola-cases-top-5-200-Africa-CDC-warns-outbreak-far-larger-1POb7AKAJwc/p.html> (22 Aug 2026).
* **WHO (Chikwe Ihekweazu), July 2026** — *"at least two to four times the number of cases that we
  have found"*, i.e. 0.25–0.50.
* **BlueDot, as of 9 June 2026** — 1 345 cases (95 % CI 735–2 255), "approximately twice the number of
  confirmed cases" ⇒ **≈ 0.50**; a reduced-cross-border-movement sensitivity gives 2 689
  (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×**
  reported cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally
  symptomatic ones this forecast excludes, §10.10).
  <https://www.ecdc.europa.eu/en/publications-data/overview-available-modelling-evidence-inform-scale-and-potential-spread>
* **Imperial College London / WHO, 19 May 2026** — ~400–800 true cases, >1 000 not excluded, against
  336 suspected cases.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
(5th percentile held at 0.265 while the centre rose 0.005, i.e. the absolute lower tail widens
0.280 → 0.285) rather than shifting the centre. Ascertainment improves as a response matures and
improves last at the periphery (Dalziel 2018), and between 9 June and 24 October the confirmed count
rose roughly fifteen-fold and the laboratory network reached 26 sites.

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
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.5863 + 0.35 · ln 0.550) = 0.5733   (MC median 0.560)
```

→ **p_gap (current case gap) = 0.573 (MC median 0.560, 90 % 0.403–0.720)**, a current-gap case factor
of **1.74×** (1.73× last run).

## 7. β — from the current gap to the *permanent* undercount (backfill credit)

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the
other agent's task, not this one** — so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. This single step is what makes the two
estimands disjoint.

**The batch flow has now been absent for thirteen weeks, and the week's external corroboration is the
best in three runs.** WHO external situation report 23 reproduces the in-repo series exactly at
19 October and, through its "since report 22" increment, at 11 October as well; ECDC independently
reproduces it at 20 October. Retrospective revision of the national series is therefore excluded up to
20 October. The last quantified batch remains the week to 26 July (272 of 839 case additions = 32.4 %,
174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over thirteen weeks (≈272, 0, 0, 2, 2, 0, 0, 0, 0,
0, 0, 0, 0 cases) gives ≈ 21 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 42–63, against a missing stock of `9 964/0.5733 − 9 964 ≈ 7 415` cases ⇒ a mechanical
**β ≈ 0.006–0.009**.

→ **β ~ Beta(1.19, 22.58), mean 0.050 (median 0.037; 90 % 0.004–0.138)** (0.055 last run). β is held
well **above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/Nord-Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single
day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very outbreak
(45 previously unnotified community deaths at Mongbwalu). **The trim is only −0.005, not larger,
because this window carries its own live unreconciled item: the 10 cases and 1 death that Nord-Kivu
reported on 21 October and that never entered the cumulative (§1.2).** That is exactly a pending
reconciliation, and it is the first such item in several weeks.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered undercount
(uncertainty §10.4).

## 8. Results

```
p_DRC = 0.5733 + 0.037 × 0.4267 = 0.5891   (MC median 0.583)
q_DRC = 0.7889 + 0.037 × 0.2111 = 0.7967   (MC median 0.800)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.583** (0.462–0.703) | 0.428–0.736 | **1.72×** (1.42–2.16 / 1.36–2.34) |
| **deaths** | **0.800** (0.681–0.884) | 0.642–0.903 | **1.25×** (1.13–1.47 / 1.11–1.56) |

Equivalently `underreporting_rate` medians **0.417** (cases, 80 % 0.297–0.538) and **0.200** (deaths,
80 % 0.116–0.319).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **17 100** (90 % 13 540–23 270) ⇒ ≈ **7 140 cases never captured**;
true deaths ≈ **6 050** (90 % 5 360–7 550) ⇒ ≈ **1 210 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **36.0 %** (MC median, 90 % 27.1–44.8 %),
reproducing the benchmark 32.8 % × 1.12 = 36.7 % by construction of the identity — while the
*observed* confirmed CFR of 48.6 % is fully explained by ~42 % of cases and ~20 % of deaths never being
captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's INRB/Imperial
modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is more
optimistic than that model's *rate* but consistent with its *level* having grown with the confirmed
count (5 105 → 9 964 confirmed over nine weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.37× better than cases** (was 1.39×)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial
with a post-mortem swab — that operates even when the person never sought care. Over the anchor period
Nord-Kivu swabbed 362 of the 382 bodies it alerted on all six days it reported; Ituri swabbed 292 of
437 alerted bodies (77.1 % of the 245 bodies it actually reached); Haut-Uélé 16 of 20. A corpse in a
monitored health zone is usually swabbed. A *case* is captured only if someone raises an alert, the
alert is verified and validated, an investigation happens, the person is transferred and a sample is
collected and tested — and over the anchor period only **49.7 %** of validated suspects were
transferred to a CT/CTE at all, contact follow-up ran at **84.6 %** against a 95 % threshold with
whole health zones at zero (Kayna 0/330, Manguredjipa 0/71), the pooled test positivity of the three
burden provinces was **14.0 %** on ~495 samples/day against a capacity of >5 000, Bas-Uélé transferred
none of its 23–26 validated suspects on any day, nearly a third of travellers refused screening at one
Ituri control point and nearly two fifths at another, and — most directly — **35.0 % of the period's
confirmations were of people confirmed only after they had died**. Mild and moderate illness is
invisible to that funnel. Independently, CDC's MMWR records that only **15–20 % of newly confirmed
cases had been previously identified as contacts**.

The ratio narrowed slightly, 1.39 → 1.37×, because this week's movements were the mirror image of last
week's: the burial pillar weakened in three of four provinces while the alert-to-test cascade and the
laboratory both improved.

## 9. What changed since the 2026-10-20 prior, and why

| Item | 2026-10-20 | 2026-10-27 | Why |
|---|---|---|---|
| Anchor | 2026-10-18, 9 552 / 4 602, crude CFR 48.18 % | **2026-10-24, 9 964 / 4 841, crude CFR 48.59 %** | the series advanced six days; the same two blank cells (10-07, 10-08) remain and are repaired from n°146/n°147 |
| Data completeness of the window | 8 of 8 days itemised; one single-unit inconsistency | **6 of 6 days itemised**; 5 of 6 reconcile exactly; one localised **10-case / 1-death** gap in Nord-Kivu on 21 Oct | the inconsistency is larger than last week's but precisely localised |
| External corroboration | **none** — no WHO report 22 in the repository | **two independent vintages**: WHO ext. report 23 reproduces 9 637/4 646 at 19 Oct exactly, and its "since report 22" increment implies 9 065/4 381 at 11 Oct; ECDC reproduces 9 704/4 687 at 20 Oct | revision is excluded to 20 Oct; this is why β is trimmed |
| Incidence | 574 over 8 d = 71.75/d; deaths 33.25/d | **412 over 6 d = 68.67/d (−4.3 %)**; deaths **39.83/d (+19.8 %)** | per-day rates |
| Incremental CFR | 46.3 % (Ituri 44.5, N Kivu 50.2 — the 5th swap) | **58.0 %** (Ituri **63.0**, N Kivu **51.5**) | **both burden provinces rose together for the first time in six weeks**, so the "swap ⇒ detection signal" discount no longer applies; this is the main reason λ rises |
| Geography | 66 of 178 HZ, 8 provinces, Nord-Ubangi new | **66 of 178 HZ, 8 provinces — unchanged** | no new province or health zone in the window |
| **ρ (non-CTE share of deaths)** | 0.627 | **0.617** | INSP's flow fell 64.66 → **60.00 %**, its largest single-week move in a month, pulling the long pooled value 64.69 → 64.31 % and the cumulative-consistent term 0.6124 → 0.6117; WHO's term carried forward **stale ×2** at 67.0 % (report 23 publishes no split). Same fixed blend (0.65/0.22/0.13), so the move is data, not rule; sd **held** at 0.055 |
| **`s` (non-CTE death capture)** | 0.771 (0.585–0.917) | **0.737 (0.542–0.896)** | raw conservative ratio 0.8046 → **0.7704**: Ituri 72.2 → **66.8 %** (and 80.4 → 77.1 % on the body-reached denominator), Nord-Kivu 100.0 → **94.8 %** with the unburied backlog growing 40 → 50 and burial completion against expected deaths 60.3 → **51.0 %**, Tshopo 46.7 → **16.7 %**. For: Haut-Uélé 70.4 → **80.0 %**, and Nord-Kivu published on **all six** days |
| **Margin rule** | responsive, φ × gap × weight = 0.0337 | **same rule, same φ, but N̂ capped at a demographic ceiling** → 0.0330 | **the substantive change of method this run.** B/A rose 1.34 → **1.83**, and stream B (801 deaths over 5 days from ~36–46 % of Ituri's affected zones) now **exceeds the whole province's all-cause mortality (583) by 37 %**, so it cannot be a clean capture of distinct deaths. Capping N̂ at the all-cause ceiling takes the bound coverage from 0.365 to **0.501** and keeps the margin stable instead of doubling it |
| κ | 0.971 | **0.972** | computed, not set: a fixed deficit of 134.6 deaths diluted by D 4 602 → 4 841 |
| λ (severity uplift) | 1.10 | **1.12** | intra-CTE deaths/day **+36 %**; both burden provinces' incremental CFRs rose together; Nord-Kivu's suspect beds **97.9 % saturated** and ambulance response 50 %; Ituri's blood insufficient every day, Biakato Mines decontaminating bodies beside living patients; Nord-Ubangi with no CTE at all; recoveries **−17.5 %**. Held to +0.02 because the rise partly reflects the lagged mortality of the 11–18 Oct case surge |
| Delay-adjusted CFR | 0.4916 → 0.4904 | **0.4943** | the crude CFR rose and `w0` (= ρ) fell; effective denominator 98.28 %. **Upper truncation widened 0.60 → 0.62** because 24.6 % of confirmed cases have no recorded outcome and the resolved-outcome CFR is 64.4 % |
| Case-funnel prior (strand 2) | 0.545 (0.265–0.813 fitted) | **0.550 (0.265–0.821 fitted)** | **+0.015** testing (throughput +17.7 % **and** positivity 16.60 → 14.03 %, both legs favourable for the first time in five weeks); **+0.010** cascade (contact follow-up 79.0 → **84.6 %** with Ituri 69.9 → 86–94 % and Bunia off the critical list, transfers 46.6 → **49.7 %**, alert volume +5.7 %, against verification and investigation each −5.5 pts on one Nord-Kivu backlog day); **−0.010** community (post-mortem-only confirmations 30.0 → **35.0 %**, NK community alerts 64.4 → 61.5 %); **−0.010** periphery (**29.8 % and 39.1 % of travellers refusing screening** at two Ituri control points, abscondments from isolation in Nord-Ubangi and Haut-Uélé, Tshopo's families seizing a confirmed case's body, Bas-Uélé transferring none of its suspects) |
| External anchors | Africa CDC/WHO/BlueDot/ECDC | unchanged; a web check on 27 Oct found **no newer estimate** | all are older than the anchor; they keep the lower tail wide (5th pct held at 0.265 while the centre rose) |
| Backfill credit β | 0.055 (0.004–0.153) | **0.050 (0.004–0.138)** | a thirteenth absent week **and** two independent external vintages reproducing the series exactly, which is what the previous run said it lacked — but only −0.005 because the window carries its own live unreconciled item (10 cases / 1 death, Nord-Kivu, 21 Oct) |
| **cases factor** | 1.69 (90 % 1.35–2.29) | **1.72 (90 % 1.36–2.34)** | current-gap factor 1.73 → **1.74×**: the worse death side and the higher CFR_adj push the CFR strand down, the higher λ and better funnel push back, and the net is a touch worse; the lower β adds the rest |
| **deaths factor** | 1.22 (90 % 1.09–1.48) | **1.25 (90 % 1.11–1.56)** | current-gap factor 1.23 → **1.27×**: `s` −0.034 is the dominant move, ρ −0.010 and κ +0.001 help slightly; the interval widens on `s`'s wider absolute tail |
| death:case ascertainment ratio | 1.39× | **1.37×** | the burial pillar weakened while the alert-to-test cascade and the laboratory improved — the mirror image of last week |

**How the prior compared with what was observed, and what changed as a result.** The 2026-10-20 run is
not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture
line list exists for this outbreak — so it can only be checked against the mechanisms it named. Six of
its calls can be assessed:

* It set the testing credit to **zero** because "only one of the two" legs moved favourably, and noted
  the laboratory signal had been "half-right four times in a row". **This week both legs moved
  favourably**, by more than in any previous window (throughput +17.7 %, positivity −2.6 points). The
  standard +0.015 credit is restored but deliberately not enlarged, because the same persistence
  problem applies in the other direction.
* It raised `s` to 0.771 on Ituri improving to 72.2 % and Nord-Kivu publishing on 7 of 8 days.
  **Ituri gave most of that back (66.8 %) and Nord-Kivu slipped to 94.8 %**, while its burial backlog
  grew from 40 to 50 bodies "for lack of agreement of the families". `s` is cut to 0.737 — the first
  fall in `s` in three runs.
* It named the responsive margin as "the one substantive change of method", with φ calibrated on one
  data point and linear in a conditioning gap that is "itself a bound rather than a measurement", and
  listed the capture–recapture assumptions as uncertainty §10.6. **That uncertainty materialised**:
  B/A rose again to 1.83, and the demographic check shows stream B now exceeds the province's whole
  all-cause mortality, so the rule's input had become unphysical. The rule and φ are kept; its input
  is capped. Without the cap `s` would be 0.710 and the death factor 1.29× instead of 1.25×.
* It predicted the backfill channel would stay shut and trimmed β by only 0.005 "because no WHO
  weekly vintage corroborates it". **The channel stayed shut and the corroboration arrived** — two
  independent vintages, both exact. β is trimmed again, again by 0.005, this time because the window
  produced its own small pending item instead.
* It trimmed λ to 1.10 on Nord-Kivu's out-of-standard share reversing to 27.5 % and recoveries
  accelerating. **Both reversed back**: the out-of-standard share held at 27.6 % while suspect beds
  saturated at 97.9 %, and recoveries decelerated 17.5 %. λ returns to 1.12.
* It discounted the provincial incremental CFRs as a detection signal because they had swapped for
  five consecutive weeks. **They did not swap this week — both rose** — which removes the stated
  reason for the discount and is the principal evidence behind the λ rise.

Net direction of travel: **the death side worsened materially on a measurably weaker burial pillar;
the case side was close to flat, the gain from a better laboratory and much better contact tracing
being spent on a worse delay-adjusted CFR, a worse post-mortem-only share and a periphery where
refusal is now measured in thousands of travellers.**

## 10. Main uncertainties

1. **λ remains the single most influential assumption on the case side.** The script prints the
   sensitivity: at λ = 1.00 the case factor is **1.82**, at 1.12 it is **1.72**, at 1.25 it is
   **1.59**. If BDBV in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's
   2012 Isiro 54.8 %), `p/q → 1` and case underreporting collapses towards the death figure. This
   week's evidence moved in that direction, which is why λ rose; another week of simultaneous
   provincial CFR rises would justify a larger move.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases
   is the closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
3. **The demographic ceiling of §4.3 is new, and the burial evidence is internally contradictory.**
   The ceiling rests on two background statistics (Ituri's population and DRC's crude death rate) that
   are themselves uncertain by perhaps ±20 %, and it is applied to the whole province when the burial
   pillar's catchment is only the 28 affected health zones — a generous choice that makes the margin
   smaller. Separately, WHO's report 23 puts national safe-burial completion at ~95 % by 19 October
   while INSP's own provincial pillars give 51–66 %; taking WHO's reading would push `s` well above
   0.80 and the death factor below 1.20×. The published 1.25× sits between the alternatives the script
   prints (1.22× with no margin, 1.33× if Ituri's true coverage were the capped bound itself).
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths cannot
   be used directly because INSP shows part of that flow is deaths of already-counted cases attached
   retrospectively.
5. **β moves the headline directly, and is the exact boundary with the late-reporting task.** Set
   β = 0 and the factors are **1.74 (cases) and 1.27 (deaths)**; at β's 95th percentile (0.138) they
   are **1.58 and 1.22** (both printed by the script). It is calibrated from fourteen WHO/INSP weeks —
   one with a large reconciliation, thirteen without — and an assumed 2–3-week lag the repository does
   not measure. **If the parallel late-reporting task finds a materially larger pending stock than the
   ≈42–63 cases assumed here, β is too small and this forecast overstates permanent underreporting.**
   The 10 cases and 1 death that Nord-Kivu reported on 21 October and that never entered the cumulative
   are exactly such a pending item, and the only one this window produced.
6. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 453 of 9 964 (24.6 %) are
   neither dead nor recovered in the series, and the resolved-outcome CFR is 64.4 %. The delay
   adjustment corrects only the right-censoring of deaths, so CFR_adj = 0.4943 may be too low; if the
   eventual confirmed CFR settles nearer 0.55–0.60, case ascertainment is materially worse than
   published here. This is carried as a wider upper truncation on CFR_adj (0.62), not in the centre.
7. **The two Ituri death-alert streams almost certainly do not satisfy the capture–recapture
   assumptions**, and this run demonstrates it rather than assuming it. The community pillar alerts
   all-cause deaths from ~36–46 % of the province's health zones at a rate that exceeds the whole
   province's mortality; the burial pillar alerts deaths triaged for a safe burial province-wide. A
   proper estimate needs the two line lists with their overlap, which the repository does not contain
   and which remains the single highest-value missing dataset here.
8. **The failure mode is refusal and violence as much as logistics, and refusal is now measured in
   thousands.** 969 of 3 247 travellers refused screening at Pluto and 921 of 2 354 at Nzebi;
   50 safe burials were pending in Nord-Kivu for want of families' agreement; Tshopo's families
   prevented swabbing on three days and took back the body of the 71st confirmed case; two families
   refused burial and swab at Isiro; confirmed cases absconded from isolation in Nord-Ubangi and
   Haut-Uélé and four refused hospitalisation in Tshopo; five confirmed cases of the Bolebole axis
   stayed in the community; resistance to safe burial persisted at Bambu, Mangala, Fataki and Mandima;
   burials were escorted at Bundji, Masiani and Musienene on five of six days. Logistical failures are
   fixable; refusal at this scale is not.
9. **Every contact and alert denominator is explicitly unreliable.** The national contact base moved
   31 725 → 30 130 → 33 736 → 28 067 → 36 218 → 37 552 across province sets that changed every day
   (seven provinces on 19 Oct, four on 24 Oct); only three of six days publish a verified-alert count;
   Nord-Kivu's own affected-health-zone count contradicted its narrative on four days; Bas-Uélé's was
   revised 3 → 4 between consecutive reports.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
    symptomatic infections were included, ascertainment would be materially lower: Richardson ET, et
    al., PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed
    people in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %)
    of that village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this
    is not assessable and is deliberately excluded from the estimand. It is also why ECDC's 3.0–10.2×
    *infection* multiplier is not comparable with the case multiplier reported here.
11. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (72.0 % of the caseload; swab/alert 66.8 %, community pillar reporting from ~36–46 % of its
    zones, Avakubi closed, a risk-communication strike in Bunia, 30–39 % screening refusal at two
    control points, but contact follow-up recovered to 86–94 %); to good-but-contested in Nord-Kivu
    (94.8 % of alerted bodies swabbed, but a growing 50-body backlog, burial completion against
    expected deaths at 51.0 %, 626 alerts left unverified on one day, saturated suspect beds); to thin
    in Haut-Uélé (4 of 7 zones reporting, swab/alert 80 % on three days, a CTE abscondment, five
    confirmed cases left in the community at Bolebole); to essentially unmeasured in Bas-Uélé (no
    transfers at all, no CTE, no data on 24 Oct), Tshopo (swabbing refused, a body seized, four
    confirmed cases refusing hospitalisation) and the three provinces absent from the tables (South
    Kivu, Sud-Ubangi and Nord-Ubangi, the last of which has no CTE or isolation structure at all).
12. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture, only the bound of §4.3; **no
    suspected-case denominator** — WHO ceased updating suspected cases in June 2026 and the CSV's
    `national_cumulative_suspected_cases` column is blank from 2026-08-09 (last value 1 282 on
    2026-08-08), so "suspected cases never tested" **cannot be quantified at all**, the one signal the
    task names that the permitted evidence simply does not support; no refreshed WHO community-death
    share (two vintages stale); no age- or sex-specific ascertainment; and no direct measurement of
    care-seeking behaviour beyond the refusal, absconding and attack incidents INSP happens to record.
13. **The external anchors remain the weakest-dated input, and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from June,
    and a web check on 27 October found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.0×, outside this forecast's 90 % interval on the high side.
    They are used to keep the lower tail wide, not to set the level.
14. **Fitted-prior approximation.** The Beta priors for `s`, strand 2 and β are pinned to their mean
    and their 5th percentile, so their achieved 95th percentiles (0.896, 0.821, 0.138) differ from the
    targets (0.880, 0.790, 0.140) where a two-parameter Beta cannot satisfy all three. The script
    prints target and achieved side by side. The effect is to make the upper tails of the reporting
    rates marginally more generous than intended, i.e. the published factors' *lower* bounds (1.36
    cases, 1.11 deaths) are a touch lower than the stated targets would give.

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows
  — **pass** (maximum published reporting rate 0.903, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error 1.1e-16 for the rates and 4.7e-3 for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns, byte-identical
  to `forecasts/underreporting/2026-10-20_full.csv`'s header); no `horizon` or `days_from_anchor`
  column; `country` = `DRC` on every row; one anchor (`2026-10-24`); rates to 3 dp and the factor to
  2 dp on every value — **pass** (both precisions asserted).
* Cases and deaths differ by 0.217 in reporting rate (0.583 vs 0.800), justified in §8 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel that transfers
  only 49.7 % of validated suspects, deaths have a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and is asserted
  against the cumulative series inside the script — including the raw anchor cells, the daily
  case/death reconciliation over all six itemised days with the 21 October discrepancy localised to
  Nord-Kivu, the provincial cumulative reconciliation at both anchors, the provincial laboratory
  positives against the provincial case increments, the national sample and positive totals, the
  2026-08-02 death count used in ρ, and the 2026-10-03 cumulative used for the 21-day contact
  denominator. Every web input is a published method, benchmark, external estimate or demographic
  background statistic cited with its URL and date (§3, §4.3, §5, §6), and the two corroborating
  vintages quoted in §1.2 are used only as corroboration of in-repo cells.
* The estimand is kept **disjoint from the parallel late-reporting task** by the explicit β step of
  §7; nothing in this file estimates how long a report takes to arrive.
* Re-running the script rewrites a byte-identical CSV (verified).
