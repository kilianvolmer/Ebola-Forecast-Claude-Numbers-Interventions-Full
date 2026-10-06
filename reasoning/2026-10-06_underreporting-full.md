# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-10-06 **Information cutoff:** 2026-10-06 00:00 UTC
**Output:** `forecasts/underreporting/2026-10-06_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-10-06_underreporting_model.py` — reproduces every number
below, asserts every transcribed figure against the in-repo cumulative series, and runs the
self-check.
**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC
up to `anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a
confirmed case / confirmed death — **including reports that arrive after the anchor**. Reports
still pending are *not* underreporting here. This is a present-state nowcast keyed to
`anchor_date`; it is **not** the late-reporting/backfill estimate, **not** a four-week forecast of
counts, regime or spillover, and it has no `+1..+4` horizons.
**Prior:** `forecasts/underreporting/2026-09-29_full.csv` and
`reasoning/2026-09-29_underreporting-full.md`, used as a prior and compared against in §8, not
copied. No `prior_forecasts/` mount exists in this container, so the in-repo previous run is the
comparison. Format is unchanged from the previous run (full 19-quantile header, DRC only).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-02** | **8 442** | **4 080** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-02,8442,4080,2213` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The series runs to 2026-10-02 and both cumulatives are
present on that row, so the anchor is 2026-10-02 for both metrics. The script asserts both that
`SERIES[ANCHOR] == (8442, 4080)` and that 2026-10-02 is the last dated row at or before the cutoff.

**Crude confirmed CFR at the anchor:** 4 080 / 8 442 = **48.33 %** (INSP states 48.3 %).

Corroborated to the unit by INSP situation report **N°141** for the reporting day of 2 October 2026
(`data/spread-summaries/spread_summary.json`): *"66 new confirmed cases of Ebola virus disease,
including 22 community deaths confirmed by post-mortem swab, notified in four provinces — North
Kivu (33), Ituri (28), Haut-Uélé (3) and Tshopo (2) — alongside 16 intra-CTE confirmed deaths
(38 confirmed deaths of the day), taking the national cumulative total to 8,442 confirmed cases
and 4,080 confirmed deaths (case fatality 48.3%) with 2,213 people recovered; of 323 samples
analysed, 66 were positive for Bundibugyo virus (20.4% positivity)."* The GitHub provenance block
of `DRC_numerical_data_daily_metadata.json` independently records `latest_date 2026-10-02` with
`latest_value` 8442 / 4080 / 2213 for the three cumulative series.

**Supporting figures at the anchor** (INSP n°141): **64 of 167 health zones (38.3 %)** and 246 of
3 104 health areas (7.9 %) across seven provinces — **one newly affected health zone, Alimbongo in
North Kivu (4 confirmed cases including 2 deaths)**, the first geographic extension in weeks;
**Ituri 75.5 % of cumulative confirmed cases but only 42.4 % of the day's new confirmations**, with
North Kivu out-notifying Ituri (33 v 28) for the first time in the series; 323 samples analysed
with 66 positive (20.4 %); 846 patients in isolation.

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 6 370 | 2 933 | 46.0 % |
| North Kivu | 1 657 | 979 | 59.1 % |
| Haut-Uélé | 352 | 146 | 41.5 % |
| Tshopo | 48 | 16 | 33.3 % |
| Bas-Uélé | 10 | 4 | 40.0 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud Ubangi | 2 | 1 | 50.0 % |
| **total** | **8 442** | **4 080** | **48.3 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted in the script). Bas-Uélé,
South Kivu and Sud Ubangi notified no confirmed case during the anchor week, so their cumulatives
are carried from 26 September.

### 1.1 In-repo data corrections applied

**Only one blank-cell repair remains this run**, carried as an explicit `OVERRIDES` entry:

* **2026-08-05** — both case and death cells blank in the CSV; INSP SitRep n°083 gives
  **4 053 / 1 850** (CFR 45.7 %). Unchanged from previous runs.
* **2026-09-16** — the override the 2026-09-29 run had to carry (deaths 3 605) **has been filled
  upstream** and is now in the file itself; the override is retired and the script instead
  *asserts* `SERIES["2026-09-16"] == (7475, 3605)`.

Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28 and -29; the incidence
reconstruction linearly interpolates the cumulative across those gaps (§3.1).
`data/processed/outdated_INSP_reports.csv` records one supersession inside the anchor week
(`2026-10-01_INSP_report.pdf` (n°140) → `2026-10-01_n141_INSP_report.pdf`); the superseding file
carries sitrep n°141 for the reporting day of 2 October, whose counts are the anchor row and
reconcile exactly. (INSP's file naming lags its reporting day by one, the same pattern as the
2026-09-22 n°131 supersession.)

### 1.2 Source reconciliation

**New this run: WHO Disease Outbreak News DON618 reproduces the in-repo series exactly.**

1. **Counts.** WHO DON618, published **25 September 2026**
   (<https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>), gives **7 890
   confirmed cases and 3 799 deaths, CFR 48.1 %, as of 23 September 2026**. The in-repo row for
   2026-09-23 is **7 890 / 3 799** — to the unit (asserted in the script). This also rules out any
   retrospective revision of the series up to 23 September as of 25 September, which matters for
   the backfill credit of §6.1.
2. **A second indicator from the same source matches.** DON618 states *"83.4 % of identified
   contacts were successfully monitored during the previous 24 hours"* for 23 September; INSP's own
   figure for 23 September is 26 980/32 342 = **83.4 %** (`npi_summary.json`).
3. **No new WHO weekly external situation report exists in the repository or publicly at the
   cutoff.** The latest remains **report 19, data as of 20 September 2026**. So, unlike last week,
   the WHO weekly indicators (community/facility death split, safe-burial coverage, 24-hour
   transfer, alert verification, IPC scorecard, bed counts) are **a vintage older than the anchor
   week**, and all of them are carried forward unchanged rather than updated. This is itself a
   small loss of information relative to the previous run and is priced into the widths below.
4. **Earlier external corroboration still stands.** CDC MMWR 75(35), 10 September 2026
   (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>), reproduces 5 458 / 2 606 at
   21 August 2026 and Ituri at 84 % of reported cases, matching the in-repo CSV row for
   2026-08-21 exactly.

Residual divergences carried as uncertainties rather than reconciled away:

1. **Alert verification is measured differently by the two authorities, and INSP's own series is
   now unstable.** INSP's six-province figure over the anchor week is 12 730/13 987 = **91.0 %**,
   but that pools a day at 57.9 % (30 September, the lowest of the whole series) with five days at
   96.9–99.9 %. WHO's last measurement is 84.8 % for 14–20 September on a national weekly
   denominator. Only the *level* and the *instability* are used.
2. **Contact follow-up cannot be reconciled within INSP's own reports.**
   `context_summary.json` entry 242 documents that on 27 September the comparative sentence carries
   an unfilled placeholder and repeats the previous day's provincial table verbatim; that on 28 and
   29 September the key messages and the surveillance section disagree *even on the direction of
   change*; and that on 2 October the surveillance section quotes 73.1 % as both the day's value
   and the previous day's while the key messages give "73,1 vs 80,3 %" against a published 81.3 %.
   Only the five days carrying numerator and denominator enter the pooled ratio.
3. **The epicentre's burial pillar came back; North Kivu's went patchy.** Ituri transmitted
   safe-burial data on **all six** anchor-week days (last week it transmitted none on 25–26
   September). North Kivu published alerts *and* swabs on **only three** of six days, and the one
   day it published alerts without swabs (28 September) was a visibly bad day (38 safe burials from
   56 alerts). The measurement blind spot has moved province, not closed, and §4.2 prices it.
4. **An Ituri allocation gap is now explicit.** INSP n°141 reports **493 of Ituri's confirmed
   deaths still to be allocated by health zone** — a sub-provincial reconciliation backlog that does
   not affect the provincial or national totals used here but does limit any zone-level analysis.

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak count in this document comes from the web**; web sources are used only for
(a) the published methods and CFR benchmark of §3–§5, (b) the external level anchors of §6, and
(c) the external corroborations of §1.2 — each cited with URL and date.

## 2. Anchor week (INSP reporting days 27 September – 2 October 2026, sitreps n°136–141)

The anchor moved **6 days**, not 7, because the previous run's anchor was 2026-09-26. Every daily
pair is asserted in the script against the cumulative series, so the whole table reconciles to
8 442 / 4 080 by construction.

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 27 Sep | n°136 | 49 | 18 | 5 | 8 116 | 3 924 |
| 28 Sep | n°137 | 55 | 17 | 13 | 8 171 | 3 954 |
| 29 Sep | n°138 | 53 | 22 | 6 | 8 224 | 3 982 |
| 30 Sep | n°139 | 76 | 28 | 8 | 8 300 | 4 018 |
| 1 Oct | n°140 | 76 | 19 | 5 | 8 376 | 4 042 |
| 2 Oct | n°141 | 66 | 22 | 16 | 8 442 | 4 080 |
| **6 days** | | **375** | **126** | **53** | | **+179** |

* incidence **rose per day**: 395/7 = 56.4 → 375/6 = **62.5 cases/day (+10.9 %)**; deaths
  202/7 = 28.9 → 179/6 = **29.8/day (+3.2 %)**. Comparing raw weekly totals (395 → 375) would be
  an artefact of the 6-day window, so per-day rates are used throughout;
* **incremental CFR 179/375 = 47.7 %**, down from 51.1 %;
* **community share of the period's confirmed deaths 126/179 = 70.4 %** (62.9 % last run) — the
  single largest adverse movement on the death side;
* **33.6 % of the period's new confirmations were community deaths confirmed only post mortem**
  (32.2 % last run) — a third of confirmations are of people never detected alive;
* provincial increments: **Ituri +215 cases / +99 deaths (incremental CFR 46.0 %)**, **North Kivu
  +134 / +73 (54.5 %)**, Haut-Uélé +21 / +7 (33.3 %), Tshopo +5 / 0, all others 0. **The two
  burden provinces swapped severity profiles for the third consecutive week** (Ituri 54.1 →
  46.0 %, North Kivu 46.3 → 54.5 %), which is why neither direction is read as a severity signal;
* **North Kivu's share of the period's confirmed deaths rose 27.7 % → 40.8 %** while Ituri's fell
  64.9 % → 55.3 %. That re-weighting matters in §4.2, because North Kivu is the province with the
  best-measured — and least completely measured — post-mortem capture;
* **a new health zone was affected** (Alimbongo, North Kivu, 2 October) after several weeks with
  none; North Kivu now counts 17 of 34 health zones affected (50.0 %).

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is
than death ascertainment — the "missed milder cases" signal. It yields only the **ratio**, so `q`
is built bottom-up from where deaths occur and how they are captured (§4), `p` is recovered from
the ratio and blended with an independent surveillance-funnel prior (§5–§6), and a final step
credits back the share of the currently-missing stock that retrospective reconciliation will still
recover (§6.1). Everything is propagated by Monte Carlo (600 000 draws, seed 20261006).

### 3.1 Delay-adjusted observed CFR

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative linearly interpolated onto a daily grid across sitrep gaps) and
`F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed
deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and death
notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d), `w0` set to ρ, the non-CTE share of confirmed deaths (§4.1). **This is what stops
deaths that have not yet occurred, or not yet been reported, among recent cases from being read as
underreporting.**

*Method source (re-read off source 2026-10-06):* Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, *Early epidemiological assessment of the virulence of emerging infectious
diseases: a case study of an influenza pandemic*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>).

* Crude CFR 0.4833 → **delay-adjusted CFR = 0.4922** at `w0 = 0.630, μ = 6 d`.
* Effective denominator **8 290 of 8 442 reported cases (98.2 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and marginally smaller than last week
  (98.1 %) because `w0` is higher.
* Sensitivity: 0.4870 (`w0 = 0.78, μ = 4`) to 0.5014 (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.4922, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR remains on its long plateau: 48.36 % (26 Sep) → 48.35 → 48.39 → 48.42 →
48.41 → 48.26 → **48.33 % (2 Oct)**. The delay-adjusted value eases 0.4928 → **0.4922** because
`w0` rose with ρ, partly offset by the rise in recent incidence.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 27 Sep | 18/23 = 78.3 % | `spread_summary.json` (n°136) |
| 28 Sep | 17/30 = 56.7 % | n°137 |
| 29 Sep | 22/28 = 78.6 % | n°138 |
| 30 Sep | 28/36 = 77.8 % | n°139 |
| 1 Oct | 19/24 = 79.2 % | n°140 |
| 2 Oct | 22/38 = 57.9 % | n°141 |
| **Pooled anchor week 27 Sep – 2 Oct** | **126/179 = 70.4 %** (62.9 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug – 2 Oct** | **1 431/2 211 = 64.7 %** (1 305/2 032 = 64.2 % last run, + 126/179) | arithmetic |
| **WHO, week 14–20 Sep (vintage unchanged)** | 136/222 = **61.3 %**; peak **75.0 %** in 31 Aug – 6 Sep | `context_summary.json` (entry 141) |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on
2026-08-02:

```
(0.554 × 1 707 + 0.647 × (4 080 − 1 707)) / 4 080 = (945.7 + 1 535.3)/4 080 = 0.608
```

**ρ is a documented, fixed blend of the three measurements** rather than a free hand-set number:

```
ρ = 0.65 × 0.608 (cumulative-consistent) + 0.22 × 0.704 (current flow) + 0.13 × 0.613 (WHO week)
  = 0.3952 + 0.1549 + 0.0797 = 0.630
```

The cumulative-consistent term carries most of the weight because the estimand is cumulative to
the anchor and a 6-day flow of 179 deaths is only 4.4 % of the cumulative. The weights were chosen
so that **the same rule reproduces the previous run's ρ from its own inputs**
(0.65 × 0.604 + 0.22 × 0.629 + 0.13 × 0.613 = 0.611 against the 0.612 it published), so the move
0.612 → **0.630** is entirely driven by new data, not by a change of rule.

→ **ρ ~ N(0.630, 0.055) truncated [0.46, 0.82]**. The sd is widened 0.050 → 0.055 for the size of
the move in the flow: **the three-week decline has reversed sharply**, 0.760 → 0.683 → 0.612 →
0.629 → **0.704**. The WHO definition matters and biases INSP's split downward if anything: a
"community death" is any death outside a *designated* Ebola treatment facility, "including at home,
in the community or in another (non-Ebola) health facility", and approximately 30 % of them occur
in non-designated health facilities, which INSP's narrower "intra-CTE" category would not capture.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**, unchanged.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

| Province | swab/alert, anchor week | previous week | note |
|---|---|---|---|
| **Ituri** (all 6 days) | **328/488 = 67.2 %** | 69.8 % (5 days) | burial/alert **338/488 = 69.3 %** (was 72.7 %); 90 explicit swab failures over the five days that itemise them (19, 19, 15, —, 27, 10), at Mandima for lack of inputs and of teams and elsewhere for family refusal; resistance at Bambu, Rwampara, Mangala and Fataki; teams without transport at Kilo, Nia-Nia, Mandima, Damas and Fataki; **IPC and safe-burial activities suspended at Nizi for insecurity on 28 September** |
| **North Kivu** (3 of 6 days) | **139/143 = 97.2 %** | 98.4 % (6 days) | but on **28 September it completed only 38 safe burials from 56 alerts (67.9 %) and published no swab count at all**, and 27 September and 1 October carry no alert denominator. Conservative variant imputing 28 September's swab/alert at its own burial/alert: **177/199 = 88.9 %** |
| **Haut-Uélé** (5 days) | **21/29 = 72.4 %** | 7/7 = 100 % (2 days) | two failures at Boma Mangbetu and one at Isiro (Tuluba) for community resistance; the population of Gbonzunzu (Pawa) remains hostile; only 4 of 7 health zones report |
| **Bas-Uélé** (4 days) | **8/12 = 66.7 %** | 6/8 = 75 % | failures at Poko, Koteli and in the Triangle health area of Buta; strong resistance to swabbing in Bomea (Buta); no safe burial carried out at all on several days |
| **death-weighted across provinces** | **79.6 %** observed / **76.3 %** conservative | 78.9 % | weights = the period's provincial death increments (Ituri 55.3 %, NK 40.8 %, HU 3.9 %) |
| **pooled Ituri + North Kivu** | **467/631 = 74.0 %** | 81.4 % | the fall is real: Ituri's full week is worse than its partial week, and NK contributes only three days |
| WHO, week to 20 Sep (unchanged vintage) | 1 176 safe burials after 1 359 death alerts = 86.5 %; Fataki failure rate 53.7 %, Mandima 4.3 % | — | no newer WHO measurement exists at the cutoff |

**`s` is anchored arithmetically**, not hand-set:

```
s = death-weighted swab/alert with the conservative North Kivu imputation − margin
  = 0.763 − 0.013 = 0.750
```

The 0.013 margin is **the same margin the previous run applied** (it published 0.775 against a
death-weighted 0.789), and it exists because every one of these ratios is conditioned on an alert
having been raised at all (§4.3). The conservative variant is used rather than the observed 0.796
because the three days North Kivu did publish were its three best days, and the one day it
published an alert denominator without swabs was visibly bad.

→ **`s` ~ Beta, mean 0.750 (90 % 0.575–0.885)**, against 0.775 (0.605–0.900) last run. The 5th
percentile is pulled down from 0.605 to 0.575 because the capture–recapture bound has become
materially more adverse (§4.3).

#### 4.3 Capture–recapture bound on the burial-alert denominator

Ituri publishes two partially overlapping capture streams for deaths, and **this run both streams
publish on all six anchor-week days**:

* **stream A** — safe-burial pillar death alerts: **488** (87 + 82 + 82 + 76 + 92 + 69);
* **stream B** — community-engagement pillar death alerts: **489** (78 + 94 + 67 + 85 + 59 + 106),
  reported from only **8–9 of the province's 28 affected health zones (28.6–32.1 % completeness)**.

**Last run, B/A was 202/339 = 0.60 on four days. It is now 1.00.** A community stream reporting
from under a third of the province's affected health zones now signals **as many deaths as the
province-wide burial pillar**. The overlap `m` is not published, so a Chapman estimator
`N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound** (technique: Polonsky JA,
Böhning D, Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of
contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 328/N̂ |
|---|---|---|
| 488 (maximal nesting) | 489 | **67.1 %** |
| 440 | 542 | 60.5 % |
| 390 | 612 | 53.6 % |
| 340 | 702 | 46.7 % |
| 290 | 822 | 39.9 % |

Even the *maximal-nesting* case now reproduces only the observed 67.2 % swab/alert ratio, and
maximal nesting is far less tenable than last week because B is now as large as A while covering a
third of the zones. Any genuine non-overlap pushes true capture below 67 %. This is a sensitivity,
not an estimate, and it is why `s` sits at 0.750 rather than at the 0.79–0.80 the death-weighted
provincial ratios would support, and why its 5th percentile is held at 0.575. A proper
capture–recapture estimate needs the two line lists with their overlap, which the repository does
not contain and which remains the single highest-value missing dataset here.

**`κ` — residual permanent loss.** For (i) the pre-detection period (the cluster dates to 1 April
2026, health signal 5 May, notification 8 May, laboratory confirmation 14–15 May; a retrospective
review at Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths
epidemiologically linked but never laboratory-confirmed and so excluded from the confirmed count.
This is a **fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − (1 − 0.966) × 3 901 / 4 080 = 1 − 0.0325 = 0.967
```

→ **κ ~ N(0.967, 0.028) truncated [0.86, 1.0]**.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ
implies a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.630 × 0.97) / (0.370 × 0.750) = 0.6111 / 0.2775 = 2.202
q_gap  = κ · (a + s·R)/(1 + R)     = 0.967 × (0.97 + 0.750 × 2.202)/3.202
       = 0.967 × 2.6217/3.2022     = 0.967 × 0.8187 = 0.792
```

→ **q_gap (current death gap) = 0.792 (MC median 0.792, 90 % 0.650–0.890)**, i.e. a current-gap
death factor of **1.26×**, against 0.812 / 1.23× last run. **The death side deteriorated because ρ
rose and `s` fell**; κ moved the other way but only by 0.001.

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus =
32.8 % (95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all
species pooled 60.6 % [51.6–69.4]; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source:*
Izudi J, Bajunirwe F, *Case fatality rate for Ebola disease, 1976–2022: a meta-analysis of global
data*, J Infect Public Health 2024;17(1):25–34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as
**N(0.328, 0.0367)** from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, **CFR 54.8 %**; but
  **ETC-treated confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and
  community-detected *confirmed* 22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE
  2015;10(6):e0129333. The cleanest illustration of the mechanism modelled here: *how* a case is
  detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.11 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**.

*Downward (why λ was trimmed again)*
* **North Kivu's out-of-network share fell again.** Africa CDC (`pharma_summary.json`) reports
  **261 of 364 hospitalised patients in standards-compliant ("normed") structures on 2 October =
  71.7 %**, so **28.3 % outside**, against 32.0 % on 26 September; normed-bed occupancy steady at
  63.0 %.
* **Ituri's beds remain far from binding**: 378 patients at **37.2 % occupancy** on 2 October.
* **Recoveries accelerated**: cumulative 2 070 → **2 213 (+143 over six days)**, with 31 declared
  recovered on 2 October alone (14 North Kivu, 9 Ituri, 8 Haut-Uélé).
* **Vaccination extended** to Aketi (1 October) and Viadana (2 October) in Bas-Uélé; Ituri reached
  731 frontline workers vaccinated by 29 September.

*Upward (why λ is still above 1)*
* No licensed BDBV vaccine and no proven therapeutic at scale; all ERVEBO use stays inside research
  and compassionate protocols.
* **An ERVEBO stock-out temporarily halted vaccination in ITURI on 30 September** — the epicentre,
  not just the periphery. Bas-Uélé's ultra-cold-chain units are non-operational, with no validated
  micro-plan and no vaccination funds; Ituri's own frontline target "remains to be redefined".
* **North Kivu's household decontamination around confirmed cases collapsed to 25.3 %** (38 of 150
  over the six days: 6/21, 7/27, 3/21, 5/27, 10/24, 7/30), with IPC kits provided to 0 households
  on every reported day, attributed to community resistance and lack of teams and mobility.
* **Operations were interrupted, not merely degraded**: IPC and safe-burial activities suspended at
  **Nizi for insecurity (28 September)**; **a strike of the IPC teams at Bunia (2 October)**
  listed as a reason rings could not be opened; mobility failures for psychosocial agents at Wamba
  and Boma Mangbetu.
* **Africa CDC repeated on every day of the anchor week its call for increased CTE/CT capacity in
  North Kivu**, which held **21 patients in critical condition at the Beni CTE** on 1 and 2 October.

Note that the **fall** in the incremental CFR (51.1 → 47.7 %) is deliberately **not** read as a
fall in λ. The previous run refused to read a *rise* in the incremental CFR as a rise in severity,
because it is driven by the post-mortem-only share of confirmations — a detection signal that
belongs in `CFR_obs_adj`. The same refusal is applied symmetrically here, so λ moves only on the
case-management evidence above.

→ **CFR_true = 0.360 (MC median 0.360, 90 % 0.277–0.458)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.731 (90 % 0.556–0.945)** (0.737 last run), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture route,
so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q ≈ 0.792 × 0.731 = 0.579** → MC median **0.572 (90 % 0.413–0.763)**.

## 6. Case ascertainment, strand 2 — surveillance funnel + literature prior

**Beta, mean 0.565 (90 % 0.30–0.80)** — trimmed from 0.580. **The testing net narrowed sharply
while transmission did not**, which is the most direct available measure of how far the
case-detection net reaches; the post-detection cascade partly improved.

| Indicator | Anchor week 27 Sep – 2 Oct | Previous week 20–26 Sep | Direction |
|---|---|---|---|
| **Samples analysed, three burden provinces** | **2 152** | 2 796 | **much worse — −23.0 %** |
| **Test positivity, pooled three provinces** | **370/2 152 = 17.2 %** | 13.8 % | **much worse** |
| **Case-weighted across burden provinces** | **17.3 %** | 14.6 % | **much worse** |
| Test positivity, Ituri | **215/1 183 = 18.2 %** | 16.5 % on 1 464 samples | worse, on 19 % fewer samples |
| Test positivity, North Kivu | **134/861 = 15.6 %** | 9.8 % on 1 233 samples | **much worse**, on 30 % fewer samples |
| Test positivity, Haut-Uélé | 21/108 = **19.4 %** | 24.2 % on 99 | slightly better, tiny denominators |
| **Confirmations per day** | **62.5** | 56.4 | the system confirmed **more** cases from **fewer** tests |
| **Post-mortem-only confirmations** | **126/375 = 33.6 %** | 29.0 → 32.2 % | **worse** |
| **Alert verification (INSP, 6 provinces)** | 12 730/13 987 = **91.0 %**, including **1 556/2 688 = 57.9 % on 30 September**, the lowest of the series | 96.5 % | **worse and unstable** |
| Investigation of validated suspects (INSP) | 2 359/2 381 = **99.1 %** | 96.9 % | better |
| **Transfer of validated suspects to CT/CTE (INSP)** | 1 249/2 381 = **52.5 %** | 47.9 → 49.5 % | better, still barely above half |
| Isolation/transfer within 24 h (WHO) | no new measurement at the cutoff (last: 35.0 % for 14–20 Sep, which WHO called "a critical weakness in the alert-management cascade") | 35.0 % | **unmeasured this week** |
| **National contact follow-up** | 124 165/157 019 = **79.1 %** over the five days with counts (82.0, 78.7, 80.6, 81.3, **73.1 %**), **North Kivu at 60.2 % on 2 October** | 80.0 % | **worse at the margin, and its own reports do not reconcile** |
| **Contacts under follow-up per case notified in the previous 21 days** | 32 654/1 329 = **24.6** | 21.2 | better, but **partly mechanical** — the 21-day case count fell 1 463 → 1 329 while the contact base was roughly flat; still well under the 40–60 Africa CDC targets |
| Contact-denominator instability | base moved 30 159 → 30 751 → 32 363 → 31 092 → 32 654 in five days; `context_summary.json` 242 documents comparators that contradict the surveillance sections on 27, 28, 29 September and 2 October | same caveat | caveat on every ratio above |
| **IPC rings opened around confirmed cases, Ituri** | 118/213 = **55.4 %** (62.2, 42.4, 55.9, 56.1, 62.1, 53.8 %) | 44.3 % | **better**, though INSP still calls ring opening insufficient, naming lack of teams at Komanda, Mangala and Mandima and the Bunia strike |
| IPC rings, North Kivu | 77/107 = **72.0 %** (4 of 6 days reported) | 76.3 % | slightly worse |
| North Kivu household decontamination | 38/150 = **25.3 %**, IPC kits 0 on every day | — | **much worse** |
| **Community-alert notification, North Kivu** | 1 258/2 600 = **48.4 %** (39.8, 42.6, 39.4, 71.7 %; 27–28 Sep not published) | 42.5 % | better |
| **Ituri community-engagement reporting completeness** | **8–9 of 28 affected health zones (28.6–32.1 %)** on every day | 9–10 of 28 | unchanged blind spot |
| Points of entry / control | national reporting completeness 84.8–98.0 %, but the indicator table covers **only Ituri, North Kivu and Tshopo** on every day — Haut-Uélé, Bas-Uélé, South Kivu and Sud Ubangi appear in it not at all | same | completeness fine where measured, **coverage partial** |
| **Absconding / refusal of care** | **two confirmed cases remained absconded at Mangobo (Tshopo) on 27, 28 and 29 September**, Africa CDC carrying them among its risks to watch; **a validated live suspected case refused transfer at the Mankoko 2 control point (Mambasa) on 2 October**, so only 6 of Ituri's 7 validated point-of-entry alerts were transferred | worse | **worse** |
| Geographic extension | **a new health zone affected, Alimbongo (North Kivu), on 2 October** after weeks with none | none | **worse** |
| Laboratory capacity | 26 active laboratories, >4 700 samples/day capacity against ~370/day actually analysed | same | **capacity is emphatically not the constraint; throughput fell anyway** |

The testing signal deserves its weight because it is nearly free of denominator problems: the
provincial positive counts reconcile **exactly** to the provincial case increments (Ituri 215,
North Kivu 134, Haut-Uélé 21, Tshopo 5, summing to the national 375), and the provincial sample
counts plus Bas-Uélé's 28 reconcile exactly to the national 2 227 — both asserted in the script.
Africa CDC reads the same signal the same way, listing high laboratory positivity among its
operational risks on the ground that *"testing is reaching only a fraction of the infections
occurring and … the epidemiological picture understates transmission"*
(`context_summary.json` entry 265).

*External anchors for the LEVEL of this prior (all population-level, cited as background):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per
  confirmed case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been
  previously identified as known contacts**, so *"most cases are occurring outside known
  transmission chains"*. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Nishiura H, et al.**, *R0 of Bundibugyo virus disease and the critical issue of case
  ascertainment in the Democratic Republic of the Congo*, New Microbes and New Infections,
  published 7 July 2026 — for **this** outbreak, an incidence-estimation analysis of exported cases
  implies *"the actual incidence is substantially greater than reported count"*, and R₀ moves from
  3.26 to 8.90 depending only on whether suspected cases are counted, i.e. ascertainment dominates
  the epidemiological picture. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, Emerg Infect Dis 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing
  identified **792/(792+8) = 99 %** of case-patients with any contacts but only
  **207/(207+227) = 48–49 %** of case-patients with infected contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
* **Gignoux E, Idowu R, Bawo L, et al.**, *Use of capture–recapture to estimate underreporting of
  Ebola virus disease*, Emerg Infect Dis 2015;21(12):2265–7 — Montserrado 2014: MOHSW 227 and ETU
  99 with 25 in both ⇒ **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.**, *Unreported cases in the 2014–2016 Ebola
  epidemic*, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from **6 491
  community burials**: 0.68 Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali in
  October 2014, rising to **≥ 0.83 in all districts by 30 March 2015**. Reporting improves as a
  response matures, and improves **last at the periphery**.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor
  **2.5** (reporting 0.40) for Liberia/Sierra Leone.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific,
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.572 + 0.35 · ln 0.570) ≈ 0.571   (MC median 0.565)
```

→ **p_gap (current case gap) = 0.565 (90 % 0.422–0.715)**, a current-gap case factor of **1.77×**
(1.72× last run).

### 6.1 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss, so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`.

**The batch flow has now been absent for ten consecutive weeks.** Over the six reporting days of
the anchor week the daily cumulative increments track the reported daily new counts exactly (the §2
table; asserted in the script). No WHO weekly report exists for the period, so the previous run's
"WHO delta" check cannot be repeated; instead, **WHO DON618 (25 September 2026) reproduces the
in-repo series at 23 September to the unit (7 890 / 3 799)**, which rules out any retrospective
revision of the series up to that date as of 25 September. The last quantified batch remains the
week to 26 July (272 of 839 case additions = 32.4 %, 174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over eleven weeks (≈272, 0, 0, 2, 2, 0, 0, 0, 0,
0, 0 cases) gives ≈ 25 cases/week; with a 2–3-week reconciliation lag the pending stock is ≈ 50–75,
against a missing stock of `8 442/0.58 − 8 442 ≈ 6 100` cases ⇒ a mechanical β ≈ **0.008–0.012**.

→ **β ~ Beta, mean 0.063 (median 0.048; 90 % 0.005–0.174)** (0.066 last run). β is held well
**above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/North Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a
single day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed for a tenth
independent week of evidence.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered
undercount (uncertainty §9.4).

## 7. Results

```
p_DRC = 0.565 + 0.048 × 0.435 = 0.586   (MC median 0.593)
q_DRC = 0.792 + 0.048 × 0.208 = 0.802   (MC median 0.805)
```

| Metric | reporting_rate median (50 % interval) | 90 % interval | underreporting_factor median (90 %) |
|---|---|---|---|
| **cases** | **0.593** (0.534–0.652) | 0.451–0.737 | **1.69×** (1.36–2.22) |
| **deaths** | **0.805** (0.755–0.848) | 0.670–0.898 | **1.24×** (1.11–1.49) |

Equivalently `underreporting_rate` medians **0.407** (cases) and **0.195** (deaths).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **14 240** (90 % 11 450–18 720) ⇒ ≈ **5 790 cases never captured**;
true deaths ≈ **5 070** (90 % 4 540–6 090) ⇒ ≈ **990 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 5 070/14 240 = **35.6 %** (MC median
36.1 %, 90 % 28.0–44.1 %), reproducing the benchmark 32.8 % × 1.10 = 36.1 % by construction of the
identity — while the *observed* confirmed CFR of 48.3 % is fully explained by ~41 % of cases and
~20 % of deaths never being captured.

**Why cases and deaths differ.** Deaths are ascertained **1.36× better than cases** because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the anchor week
North Kivu swabbed 139 of 143 alerted bodies on the days it reported, Haut-Uélé 21 of 29 and Ituri
328 of 488; a corpse in a monitored health zone is usually swabbed. A *case* is captured only if
someone raises an alert, the alert is verified and validated, an investigation happens, the person
is transferred and a sample is collected and tested — and over the anchor week only **52.5 %** of
validated suspects were transferred to a CT/CTE at all, alert verification fell to **91.0 %** with
one day at 57.9 %, contact follow-up ran at **79.1 %** and ended at 73.1 % with North Kivu at
60.2 %, the testing net in the three burden provinces **shrank 23 %** while positivity rose from
13.8 % to **17.2 %**, two confirmed cases remained absconded at Mangobo, a validated live alert
refused transfer at a Mambasa control point, and — most directly — **33.6 % of the period's
confirmations were of people confirmed only after they had died**. Mild and moderate illness is
invisible to that funnel. Independently, CDC's MMWR records that only **15–20 % of newly confirmed
cases had been previously identified as contacts**, i.e. most cases arise outside the chains the
response can see.

The death-to-case ascertainment ratio is essentially unchanged (1.35× → **1.36×**): this week's
adverse movements hit both sides at once — ρ and `s` on the death side, the testing net on the case
side — so both rates fell together rather than the gap between them opening or closing.

## 8. What changed since the 2026-09-29 prior, and why

| Item | 2026-09-29 | 2026-10-06 | Why |
|---|---|---|---|
| Anchor | 2026-09-26, 8 067 / 3 901, CFR 48.4 % | **2026-10-02, 8 442 / 4 080, CFR 48.3 %** | the series advanced six days; the 2026-09-16 override is retired because the upstream file now carries 3 605 |
| External corroboration | CDC MMWR 75(35) at 21 Aug | **WHO DON618, 25 Sep 2026, reproduces 7 890 / 3 799 at 23 Sep and INSP's 83.4 % contact follow-up for the same day** | a second WHO product, outside the weekly series, validates the series inside the previous week |
| WHO weekly vintage | ext. sitrep 19, data as of 20 Sep (new that week) | **still ext. sitrep 19** — no report 20 exists in-repo or publicly at the cutoff | WHO's weekly indicators are now a vintage older than the anchor week; all are carried unchanged, which is itself a small loss of information |
| Incidence | 472 → 395 cases/week (56.4/day) | **375 cases over 6 days = 62.5/day (+10.9 %)**; deaths 28.9 → 29.8/day | the 6-day window makes raw weekly totals misleading; per-day rates are used |
| Incremental CFR | 51.1 % | **47.7 %** (Ituri 46.0 %, North Kivu 54.5 %) | burden provinces swapped severity profiles for a third week; read as a detection signal, not a severity signal, in **both** directions |
| **ρ (non-CTE share of deaths)** | 0.612 | **0.630** | the three-week decline **reversed**: flow 62.9 → **70.4 %**; pooled itemised 64.2 → 64.7 %; cumulative-consistent 0.604 → 0.608. ρ is now a documented fixed blend (0.65/0.22/0.13) that reproduces last run's 0.612 from last run's inputs, so the move is data, not rule |
| **`s` (non-CTE death capture)** | 0.775 (0.605–0.900) | **0.750 (0.575–0.885)** | Ituri's pillar came back online and the full six days read **67.2 %** (worse than the partial 69.8 %); North Kivu published swabs on only 3 of 6 days and hid a 67.9 % burial day; two-province pooled 81.4 → **74.0 %**; Haut-Uélé 100 % (2 days) → 72.4 % (5 days). `s` is now set arithmetically as conservative death-weighted (0.763) − the previous run's own 0.013 margin |
| Capture–recapture bound | B/A = 0.60 on 4 days; maximal nesting ⇒ 70.2 % | **B/A = 1.00 on all 6 days; maximal nesting ⇒ 67.1 %** | Ituri's community stream, from ~32 % of health zones, now signals as many deaths as the province-wide burial pillar — the bound is materially more adverse, which is why `s`'s 5th percentile fell 0.605 → 0.575 |
| κ | 0.965 → 0.966 | **0.967** | computed, not set: fixed deficit diluted by D 3 901 → 4 080 |
| λ (severity uplift) | 1.11 | **1.10** | North Kivu out-of-normed share 32.0 → 28.3 %, Ituri 37.2 % occupancy, +143 recoveries, vaccination extended to Aketi and Viadana — against an **ERVEBO stock-out halting Ituri vaccination on 30 Sep**, North Kivu household decontamination at 25.3 %, Nizi suspended for insecurity, a Bunia IPC strike, and Africa CDC's daily call for more CTE/CT capacity in North Kivu |
| Delay-adjusted CFR | 0.4928 | **0.4922** | higher `w0` (= ρ) with a slightly larger censored tail; effective denominator 98.2 % |
| Case-funnel prior (strand 2) | 0.580 (0.31–0.81) | **0.565 (0.30–0.80)** | the testing net **narrowed 23 %** while pooled positivity rose 13.8 → **17.2 %** and case-weighted 14.6 → **17.3 %**; verification 96.5 → 91.0 %; follow-up 80.0 → 79.1 %; post-mortem-only 32.2 → 33.6 %; a new health zone affected; absconding persists — against transfer 49.5 → **52.5 %**, investigation 96.9 → 99.1 %, Ituri rings 44.3 → **55.4 %**, NK community alerts 42.5 → **48.4 %** |
| Backfill credit β | 0.066 (0.006–0.178) | **0.063 (0.005–0.174)** | a **tenth** consecutive absent week, corroborated inside the previous week by DON618 |
| **cases factor** | 1.64 (1.33–2.13) | **1.69 (1.36–2.22)** | current-gap factor 1.72 → **1.77×**: the testing-width deterioration, plus a lower q_gap feeding strand 1 |
| **deaths factor** | 1.21 (1.10–1.43) | **1.24 (1.11–1.49)** | current-gap factor 1.23 → **1.26×**: ρ up 0.018 and `s` down 0.025 |

**How the prior compared with what was observed, and what changed as a result.** The 2026-09-29
run is not scoreable against a realised outcome — no ascertainment survey, serosurvey or
capture–recapture line-list exists for this outbreak — so it can only be checked against the
mechanisms it named. Four of its calls can be assessed, and two of them went the wrong way:

* It predicted the backfill channel would stay shut, and it did: a tenth absent week, now
  corroborated inside the preceding week by WHO DON618. **β trimmed accordingly.**
* It read the falling community-death share as having "stalled" and trimmed ρ only marginally
  rather than taking the larger cut the week before. **That caution was correct in direction and
  too small in size** — the share then jumped to 70.4 %. ρ is therefore raised 0.018 and, more
  importantly, the ad-hoc "trim towards the cumulative-consistent value" step has been **replaced
  by an explicit, reproducible weighted blend** that reproduces last run's own number from last
  run's own inputs.
* It credited the testing net for widening ("Ituri tested 12 % more samples at 16.5 % positivity")
  and nudged strand 2 up by 0.005. **That reversed completely within one week**: samples in the
  three burden provinces fell 23 % and pooled positivity rose by a quarter. Strand 2 is cut by
  0.015 — three times the previous increment — because the reversal was larger than the gain and
  because a one-week improvement has now twice failed to persist.
* It flagged the epicentre's burial-pillar blackout as "the largest measurement gap in the death
  estimate" and held `s` below every observed aggregate for it. **The blackout closed, and the
  newly visible days were worse than the days that had been visible** (Ituri 69.8 % on 5 days →
  67.2 % on 6). The previous run's caution was vindicated; `s` is cut anyway, because the gap has
  simply moved to North Kivu, whose death weight rose from 27.7 % to 40.8 % at the same time.

Net direction of travel: **after three weeks in which the death side improved and the case side
stood still, both deteriorated this week.** The case gap is now driven by detection width (fewer
tests, higher positivity) on top of the post-detection failures that already held it up; the death
gap by a renewed migration of deaths out of treatment centres and by a capture–recapture bound that
no longer supports the observed swab/alert ratios.

## 9. Main uncertainties

1. **λ remains the single most influential assumption.** If BDBV in this setting truly kills
   ~50–55 % of *all* symptomatic cases (near Kratz's 2012 Isiro 54.8 %), `p/q → 1` and case
   underreporting collapses towards the death figure (~1.24×). If the true CFR is at or below the
   pooled 32.8 %, case underreporting rises above 1.9×. This drives the 90 % interval of
   1.36–2.22.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and sits well below. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **β remains the weakest link and moves the headline directly.** Set β = 0 and the factors are
   **1.77 (cases) and 1.26 (deaths)**; set β at its 95th percentile (0.174) and they are
   **1.56 and 1.21** (printed by the script). It is calibrated from eleven WHO/INSP weeks — one
   with a large reconciliation, ten with none — and an assumed 2–3-week lag the repository does not
   measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment, not recovered undercount).
5. **The measurement blind spot moved rather than closed.** Ituri's burial pillar resumed, but
   North Kivu published swab counts on only three of six days — and its death weight rose from
   27.7 % to 40.8 % in the same week. If North Kivu's three unpublished days were as bad as its
   28 September burial coverage (67.9 %), the death-weighted ratio is 76.3 % and `s` = 0.750 as
   published; if they were as good as its three published days, `s` would support ~0.783 and the
   death factor would be nearer 1.22×.
6. **`s` is not directly measured**, and §4.3 shows the observed ratios are conditioned on an alert
   having been raised at all. Ituri's community pillar reported from 28.6–32.1 % of its health
   zones; bodies in unreported zones appear in no denominator. The Chapman bound now puts true swab
   coverage anywhere from 67.1 % (maximal nesting) down to ~40 % (large non-overlap), which is why
   the 5th percentile of `s` is held at 0.575 despite provincial ratios of 67–97 %.
7. **The failure mode on the burial side is violence and refusal as much as logistics.** IPC and
   safe-burial activities were suspended at Nizi for insecurity; resistance persisted at Bambu,
   Rwampara, Mangala and Fataki in Ituri, at Boma Mangbetu and Isiro in Haut-Uélé, at Bomea (Buta)
   in Bas-Uélé and at Katwa in North Kivu; burial teams lacked transport at Kilo, Nia-Nia, Mandima,
   Damas and Fataki. Logistical failures are fixable; violent refusal is not.
8. **Every contact and alert denominator is explicitly unreliable.** The national contact base
   moved 30 159 → 30 751 → 32 363 → 31 092 → 32 654 in five days, and `context_summary.json` 242
   documents published comparators contradicting the surveillance sections of the same reports on
   27, 28, 29 September and 2 October — on 28–29 September even the *direction* of change is
   reported inconsistently. The daily alert total swung +44.6 %, −24.8 %, +36.4 %, −10.6 %, +3.8 %
   across the week, and alert verification swung 99.9 % → 57.9 % → 99.6 % within three days.
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al., *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey*,
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this
   is not assessable from the permitted evidence and is deliberately excluded from the estimand.
10. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (75.5 % of the caseload; positivity worsened to 18.2 %, swab/alert 67.2 %, rings 55.4 %,
    community pillar reporting from under a third of its zones, 493 deaths unallocated by health
    zone); to good but increasingly stressed in North Kivu (swab/alert 97.2 % on the days measured,
    but positivity 9.8 → 15.6 %, household decontamination 25.3 %, contact follow-up 60.2 % on
    2 October, a new health zone affected, and Africa CDC calling daily for more capacity); to thin
    in Haut-Uélé (4 of 7 health zones reporting, swab/alert 72.4 %); to essentially unmeasured in
    Bas-Uélé, Tshopo (two absconded confirmed cases) and Sud Ubangi (absent from the
    point-of-entry, IPC and risk-communication tables entirely). The single national number is a
    burden-weighted average still dominated by Ituri, but less so each week.
11. **The funding/strike cluster continues to interrupt operations, not merely degrade them.** A
    strike of the IPC teams at Bunia on 2 October is listed by INSP as a reason rings could not be
    opened; Bas-Uélé has no validated vaccination micro-plan and no vaccination funds; psychosocial
    agents at Wamba and Boma Mangbetu lack motorcycles. The parameters price in only the observed
    effect to date.
12. **Signals the permitted evidence does not let me assess.** No serosurvey or seroprevalence
    study (mild/asymptomatic fraction); no line lists and therefore no true capture–recapture, only
    the bound of §4.3; **no suspected-case denominator** — WHO ceased updating suspected cases in
    June 2026 and Africa CDC revised the cumulative downwards (Nishiura et al., NMNI, 7 July 2026),
    and the CSV's `national_cumulative_suspected_cases` column is blank from 2026-08-09 (its last
    value is 1 282 on 2026-08-08, after an incoherent run of 270 → 282 → 22 → 1 318 → 1 282 over
    4–8 August; the upstream GitHub file named in the metadata stops at 270 on 2026-08-04), so
    "suspected cases never tested" cannot be quantified at all — the one signal the task names that
    the permitted evidence simply does not support; no WHO weekly report for the anchor week, so
    WHO's 24-hour transfer rate, IPC
    scorecard, safe-burial coverage and 21-day age distribution are all one vintage stale; no
    age-specific case ascertainment; and no direct measurement of care-seeking behaviour beyond the
    refusal and absconding incidents INSP happens to record.

## 10. Self-check (reproduced by the model script, and independently re-run against the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all
  6 rows — **pass** (maximum published reporting rate 0.898, so no row is at 1.0).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels to within
  rounding (5e-4 for rates, 5e-3 for the factor) — **pass**. The reporting-rate quantiles are
  rounded to 3 dp *first* and the other two quantities derived from those rounded values, so the
  published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor
  (`2026-10-02`); rates to 3 dp and the factor to 2 dp on every value — **pass**.
* Cases and deaths differ by 0.212 in reporting rate (0.593 vs 0.805), justified in §7 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel whose width
  shrank 23 % this week, deaths have a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §6) and is asserted against
  the cumulative series inside the script — including the daily case/death reconciliation, the
  provincial cumulative and incremental reconciliation, the provincial laboratory positives against
  the provincial case increments, the national sample total, and the DON618 row at 2026-09-23.
  Every web input is a published method, benchmark or external corroboration cited with its URL
  and date (§1.2, §3.1, §5, §6).
