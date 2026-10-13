# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-10-13 **Information cutoff:** 2026-10-13 00:00 UTC
**Output:** `forecasts/underreporting/2026-10-13_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-10-13_underreporting_model.py` — reproduces every number
below, asserts every transcribed figure against the in-repo cumulative series, and runs the
self-check. Deterministic (`numpy` default_rng seed 20261013, 600 000 draws).
**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC
up to `anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a
confirmed case / confirmed death — **including reports that arrive after the anchor**. Reports
still pending are *not* underreporting here. This is a present-state nowcast keyed to
`anchor_date`; it is **not** the late-reporting/backfill estimate, **not** a four-week forecast of
counts, regime or spillover, and it has no `+1..+4` horizons.
**Prior:** `forecasts/underreporting/2026-10-06_full.csv` and
`reasoning/2026-10-06_underreporting-full.md`, used as a prior and compared against in §8, not
copied. No `prior_forecasts/` mount exists in this container, so the in-repo previous run is the
comparison. Format unchanged (full 19-quantile header, DRC only).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-10** | **8 978** | **4 336** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-10,8978,4336,2356` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The CSV's last two rows with counts are 2026-10-09
(8 914 / 4 315) and **2026-10-10 (8 978 / 4 336)**; 2026-10-11 and -12 carry no row at all. Both
cumulatives are present on 2026-10-10, so the anchor is 2026-10-10 for both metrics. The script
asserts the raw CSV cells (`_raw["2026-10-10"] == ("8978","4336")`) before any repair is applied.

Corroborated to the unit by **INSP situation report n°149** for the reporting day of 10 October
(`spread_summary.json`, entry `DRC`): *"64 new confirmed cases nationally, notified in four
provinces — Ituri (30), North Kivu (25), Haut-Uélé (7) and Tshopo (2) — with 21 confirmed deaths
of the day (13 community deaths and 8 deaths in Ebola treatment centres). The country reaches
8,978 cumulative confirmed cases and 4,336 confirmed deaths (case fatality 48.3%)."* The
`insp_fallback` block of `DRC_numerical_data_daily_metadata.json` independently records
`date 2026-10-10` with 8 978 / 4 336 / 2 356 from sitrep n°149
(<https://insp.cd/sitrep-n149-mve-bdbv-10-10-2026/>).

**Supporting figures at the anchor** (sitrep n°149 and n°148): **65 of 167 health zones (38.9 %)**
and 246 of 3 104 health areas (7.9 %) across seven provinces, after **Dakwa (Bas-Uélé) became the
65th affected health zone on 8 October**; Ituri down to **74.1 % of cumulative confirmed cases**
(75.5 % at the previous anchor); 945 patients in isolation.

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR |
|---|---|---|---|
| Ituri | 6 639 | 3 074 | 46.3 % |
| North Kivu | 1 883 | 1 075 | 57.1 % |
| Haut-Uélé | 379 | 159 | 42.0 % |
| Tshopo | 59 | 22 | 37.3 % |
| Bas-Uélé | 13 | 4 | 30.8 % |
| South Kivu | 3 | 1 | 33.3 % |
| Sud Ubangi | 2 | 1 | 50.0 % |
| **total** | **8 978** | **4 336** | **48.3 %** |

Both columns reconcile **exactly** to the national cumulatives (asserted). Bas-Uélé is carried
from n°148 (9 October, its last notification); South Kivu and Sud Ubangi from 22–26 September.

### 1.1 In-repo data corrections applied

Three **blank-cell repairs** and one **derived row**, all carried as explicit, documented entries
in the script:

* **2026-08-05** — both cells blank; INSP SitRep n°083 gives **4 053 / 1 850**. Unchanged from
  previous runs.
* **2026-10-07** — both cells blank in the CSV; INSP sitrep **n°146** (`spread_summary.json`)
  gives **8 787 / 4 242** (59 new cases, 26 community + 11 CTE deaths).
* **2026-10-08** — both cells blank; INSP sitrep **n°147** gives **8 845 / 4 275** (58 new cases,
  14 community + 19 CTE deaths).
* **2026-10-03 — a missing *reporting day*, not a blank cell.** No sitrep n°142 exists anywhere
  in the repository (searched across all four summary files and
  `outdated_INSP_reports.csv`); the series jumps from n°141 (reporting day 2 Oct, 8 442 / 4 080)
  to n°143 (reporting day 4 Oct, 8 603 / 4 148). n°143 states **59** new confirmed cases and
  23 + 11 = **34** confirmed deaths *for 4 October*, so the 3 October cumulative is forced
  arithmetically: **8 603 − 59 = 8 544** cases and **4 148 − 34 = 4 114** deaths, i.e.
  **102 cases and 34 deaths on 3 October**. The script carries that as a `DERIVED` row (used only
  so the daily incidence grid of §3 is right) and asserts `"2026-10-03" not in _raw`.

  *Is the 102 a batch?* 102 is 52 % above the 67/day period mean. Two checks argue it is a
  missing report, not a reconciliation: (i) the **province-by-province residual has the ordinary
  daily mix** — Ituri 57, North Kivu 39, Haut-Uélé 5, Tshopo 1, all non-negative (asserted), where
  a database integration would show a lopsided provincial signature as the 22 July one did; and
  (ii) WHO AFRO's weekly total for the week ending 4 October reconciles exactly with the in-repo
  increments (§1.2). It is nevertheless the one place this run cannot *certify* a batch-free week,
  which is why β is only trimmed slightly rather than cut (§6.1).

Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 10-03; the
incidence reconstruction linearly interpolates the cumulative across the first eight and uses the
derived row for 10-03. `data/processed/outdated_INSP_reports.csv` records **no new supersession**
since 2026-10-05 (`2026-10-01_INSP_report.pdf` n°140 → `2026-10-01_n141_INSP_report.pdf`), which
was already handled by the previous run.

### 1.2 Source reconciliation

**New this run: WHO AFRO weekly external situation report 21 (data as of 4 October 2026) — the
first new WHO weekly vintage in two runs — reproduces the in-repo series exactly at both ends of
its week.**

1. **Counts.** Report 21 gives **487 confirmed cases and 224 confirmed deaths in the week ending
   4 October, cumulative 8 603 / 4 148, CFR 48.2 %**. The in-repo row for 2026-10-04 is
   **8 603 / 4 148**, and 8 603 − `SERIES["2026-09-27"]`(8 116) = **487**,
   4 148 − 3 924 = **224**. All three are asserted in the script. This rules out any
   retrospective revision of the series up to 4 October as of the report's publication.
2. **Independent corroboration of the anchor week's qualitative picture.** Report 21 lists 46 of
   the 64 then-affected health zones as having reported a confirmed case in the last 21 days, and
   independently names Alimbongo (North Kivu) as the newest zone — matching INSP n°141.
3. **A full set of refreshed WHO weekly indicators** replaces the stale report-19 vintage the
   previous run had to carry forward: alert verification, investigation, isolation/transfer,
   contact follow-up, the community-death share and the bed/occupancy picture (§4.1, §5, §6).
   WHO's **safe-burial coverage** was *not* refreshed in report 21, so that one indicator remains
   at its 20 September vintage (1 176 burials after 1 359 alerts = 86.5 %) and is used only as a
   level check, not as a current measurement.
4. **Earlier external corroboration still stands.** WHO DON618, 25 September 2026
   (<https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618>), reproduces
   7 890 / 3 799 at 23 September; CDC MMWR 75(35), 10 September 2026
   (<https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>), reproduces 5 458 / 2 606 at
   21 August. Both match the in-repo CSV exactly.

Residual divergences carried as uncertainties rather than reconciled away:

1. **The two contemporaneous community-death measurements now disagree in direction.** INSP's
   itemised daily flow **fell** 70.4 % → **64.4 %**, while WHO's weekly share **rose** 61.3 %
   (14–20 Sep) → 64.1 % (21–27 Sep) → **67.0 %** (28 Sep – 4 Oct). The definitions differ (WHO
   counts deaths in *non-designated health facilities* as community deaths, ~30 % of the total;
   INSP's "intra-CTE" category is narrower), so WHO's should be the higher of the two — but the
   *directions* diverge. §4.1 holds ρ's sd at 0.055 for this.
2. **The national alert table's provincial coverage collapsed on several days.** Six provinces
   notified alerts on 5–7 October, five on 9 October and **four on 8 and 10 October**; on
   **10 October Ituri — the epicentre — transmitted neither alerts nor contact-follow-up data**.
   Part of this week's apparent improvement in alert verification is therefore a shrinking
   denominator, and §6 prices that in.
3. **A self-contradictory verification figure.** The 10 October report says *"all 1 713 alerts
   were verified (97.6 %)"*. The script uses the stated **percentage** (1 672 verified), the
   conservative reading.
4. **North Kivu's burial pillar publishes a changed denominator.** From 8 October INSP reports
   NK's "expected deaths" as new alerts *plus* a carried-over backlog (51 → 37 → 48 bodies), and
   burial completion against that denominator is only 53.0 %, while *swabbing* "recorded no
   failure at all". §4.2 separates the two.
5. **A verbatim repeat.** North Kivu's 6 October community-engagement block repeats 4 October's
   figures exactly (home visits, talks, alerts, feedbacks all identical); only the three distinct
   days enter the pooled community-alert ratio.
6. **Africa CDC continues to report that the national sitrep's own headline indicators are
   internally inconsistent or intermittently omitted** (`context_summary.json` 270): the active
   health-zone count was absent from n°136 and n°140 and had to be carried forward, the
   point-of-entry traveller components did not reconcile with the global total on 27 September,
   and the cumulative infected-health-worker count was not reported at all in n°141.

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak count in this document comes from the web**; web sources are used only for
(a) the published methods and CFR benchmark of §3 and §5, and (b) the external ascertainment
anchors of §6 — each cited with URL and date.

## 2. Anchor period (3 – 10 October 2026, sitreps n°143 – n°149)

The anchor moved **eight days** (previous anchor 2026-10-02). Seven of the eight carry an
itemising sitrep; 3 October does not (§1.1). Every daily pair is asserted against the cumulative
series, so the table reconciles to 8 978 / 4 336 by construction.

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 3 Oct | **none** | *102 (derived)* | — | — | *8 544* | *4 114* |
| 4 Oct | n°143 | 59 | 23 | 11 | 8 603 | 4 148 |
| 5 Oct | n°144 | 62 | 20 | 10 | 8 665 | 4 178 |
| 6 Oct | n°145 | 63 | 17 | 10 | 8 728 | 4 205 |
| 7 Oct | n°146 | 59 | 26 | 11 | 8 787 | 4 242 |
| 8 Oct | n°147 | 58 | 14 | 19 | 8 845 | 4 275 |
| 9 Oct | n°148 | 69 | 30 | 10 | 8 914 | 4 315 |
| 10 Oct | n°149 | 64 | 13 | 8 | 8 978 | 4 336 |
| **8 days** | | **536** | **143** (of 7 itemised days) | **79** | | **+256** |

* incidence rose per day: 375/6 = 62.5 → 536/8 = **67.0 cases/day (+7.2 %)**; deaths
  179/6 = 29.8 → 256/8 = **32.0/day (+7.3 %)**. Per-day rates are used throughout because the
  windows differ in length (8 d v 6 d);
* **incremental CFR 256/536 = 47.8 %** over the whole period (51.2 % over the seven itemised
  days alone, the difference being 3 October's 102 cases against 34 deaths);
* **community share of the itemised period's confirmed deaths 143/222 = 64.4 %** (70.4 % last
  run) — the single largest favourable movement on the death side, *partly offset* by WHO's
  weekly share moving the other way (§1.2, §4.1);
* **33.0 % of the itemised period's new confirmations were community deaths confirmed only post
  mortem** (33.6 % last run) — still a third of confirmations are of people never detected alive;
* provincial increments over the eight days: **Ituri +269 cases / +141 deaths (incremental CFR
  52.4 %)**, **North Kivu +226 / +96 (42.5 %)**, Haut-Uélé +27 / +13 (48.1 %), Tshopo +11 / +6
  (54.5 %), Bas-Uélé +3 / 0. **The two burden provinces swapped severity profiles for the fourth
  consecutive week** (Ituri 46.0 → 52.4 %, North Kivu 54.5 → 42.5 %), which is why neither
  direction is read as a severity signal;
* **Ituri's share of the period's confirmed deaths 55.1 %** (was 55.3 %), North Kivu's **37.5 %**
  (was 40.8 %);
* **Dakwa (Bas-Uélé) became the 65th affected health zone** on 8 October, Adja (Ituri) reactivated
  on 6 October after its episode had closed, and WHO report 21 cites the first case in Dungu
  (Haut-Uélé) as further geographic expansion.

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
the ratio and blended with an independent surveillance-funnel + external-anchor prior (§5–§6), and
a final step credits back the share of the currently-missing stock that retrospective
reconciliation will still recover (§6.1). Everything is propagated by Monte Carlo.

### 3.1 Delay-adjusted observed CFR

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative linearly interpolated across sitrep gaps, with 3 October supplied
as the derived row so the 8 442 → 8 603 step is split 102/59 as n°143 forces) and `F` the CDF of
the delay from *case report* to *death report*. Because a majority of confirmed deaths in this
outbreak are community deaths confirmed by **post-mortem swab** — case and death notified the same
day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean 6 d (sd 4 d), `w0`
set to ρ, the non-CTE share of confirmed deaths (§4.1). **This is what stops deaths that have not
yet occurred, or not yet been reported, among recent cases from being read as underreporting.**

*Method source (re-read off source 2026-10-13):* Nishiura H, Klinkenberg D, Roberts M,
Heesterbeek JAP, *Early epidemiological assessment of the virulence of emerging infectious
diseases: a case study of an influenza pandemic*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>).

* Crude CFR 4 336/8 978 = 0.48295 → **delay-adjusted CFR = 0.4916** at `w0 = 0.625, μ = 6 d`.
* Effective denominator **8 820 of 8 978 reported cases (98.2 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death.
* Sensitivity: 0.4864 (`w0 = 0.78, μ = 4`) to 0.5010 (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.4916, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR remains on its long plateau: 48.33 % (2 Oct) → 48.22 (4 Oct) → 48.22 →
48.18 → 48.28 → 48.33 → 48.41 → **48.30 % (10 Oct)**. The delay-adjusted value eases
0.4922 → **0.4916** because `w0` fell marginally with ρ.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 4 Oct | 23/34 = 67.6 % | `spread_summary.json` (n°143) |
| 5 Oct | 20/30 = 66.7 % | n°144 |
| 6 Oct | 17/27 = 63.0 % | n°145 |
| 7 Oct | 26/37 = 70.3 % | n°146 |
| 8 Oct | 14/33 = 42.4 % | n°147 |
| 9 Oct | 30/40 = 75.0 % | n°148 |
| 10 Oct | 13/21 = 61.9 % | n°149 |
| **Pooled itemised flow 4 – 10 Oct** | **143/222 = 64.4 %** (70.4 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug – 10 Oct** | **1 574/2 433 = 64.7 %** (1 431/2 211 = 64.7 % last run, + 143/222) | arithmetic |
| **WHO, week 28 Sep – 4 Oct (NEW vintage)** | 150/224 = **67.0 %**; WHO's own series 61.3 → 64.1 → **67.0 %** | `context_summary.json` (entry 141) |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

The 34 deaths of the unreported 3 October are **not** itemised and are therefore excluded from the
flow and pooled ratios (but are in the cumulative denominator below).

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on
2026-08-02 (asserted):

```
(0.554 × 1 707 + 0.6469 × (4 336 − 1 707)) / 4 336 = (945.7 + 1 701.2)/4 336 = 0.6104
```

**ρ is the same documented, fixed blend of the three measurements the previous run used** (the
weights were chosen so that the rule reproduces the 2026-09-29 run's published 0.612 from its own
inputs, so any movement is data, not rule):

```
ρ = 0.65 × 0.6104 (cumulative-consistent) + 0.22 × 0.6441 (current flow) + 0.13 × 0.6696 (WHO week)
  = 0.39679 + 0.14171 + 0.08705 = 0.6256  →  0.625  (rounded to 3 dp in the script: 0.625)
```

→ **ρ ~ N(0.625, 0.055) truncated [0.46, 0.82]**, against 0.630 last run. The sd is **held** at
0.055: the two contemporaneous measurements now point in *opposite* directions (INSP's flow fell
0.060, WHO's weekly share rose 0.057) and straddle the blend by ±0.02–0.045, so the volatility
that justified widening last week has not resolved. WHO's definition biases INSP's split downward
if anything: a "community death" is any death outside a *designated* Ebola treatment facility,
"including at home, in the community or in another (non-Ebola) health facility", and
approximately 30 % of them occur in non-designated health facilities, which INSP's narrower
"intra-CTE" category would not capture.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**, unchanged.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested). Alert counts are as published, i.e. **including
alerts carried over from the previous day** — the same convention as the previous run, whose Ituri
figures were also published that way (verified sentence by sentence), so the two weeks are
comparable.

| Province | swab/alert, anchor period | previous week | note |
|---|---|---|---|
| **Ituri** (all 7 days) | **483/694 = 69.6 %** | 67.2 % (6 days) | burial/alert **482/694 = 69.5 %** (was 69.3 %); 22, 32, 26 and 23 explicit burial failures on 7–10 Oct, attributed to refusals at Bambu, Mambasa, Mangala, Fataki, Mandima, Komanda, Nyankunde, Mongbwalu and Nia-Nia; 26 and 23 recorded instances of resistance to safe burial on 9 and 10 Oct |
| **North Kivu** (5 of 7 days) | **247/247 = 100.0 %** on new alerts — swabbing *"recorded no failure at all"* | 97.2 % (3 days) | but **no burial-pillar figures at all on 6 or 7 October**, and the province is accumulating an unburied backlog (51 bodies carried to 9 Oct, 37 to 10 Oct, **48 to 11 Oct**) with burial completion of only **249/470 = 53.0 %** of expected deaths; its burial and decontamination teams worked **only under escort throughout 7–10 October** after assaults at the Boikeni health centre and the Bundji quarter office |
| **Haut-Uélé** (5 days) | **15/24 = 62.5 %** | 72.4 % | two refusals of safe burial in the N'Sele health area (Isiro) on 9 Oct; on 8 Oct two of the four bodies had *"already been sampled at the transit centre"*, so crediting them gives **17/24 = 70.8 %** (printed as a sensitivity); only 3–4 of 7 health zones transmit IPC data |
| **Tshopo** (4 days) | **11/20 = 55.0 %** | — | five bodies could not be swabbed on each of 4 and 5 October |
| **death-weighted across provinces** | **80.3 %** observed / **75.3 %** conservative | 79.6 % / 76.3 % | weights = the period's provincial death increments (Ituri 55.1 %, NK 37.5 %, HU 5.1 %, Tshopo 2.3 %) |
| WHO, week to 20 Sep (**not refreshed** in report 21) | 1 176 safe burials after 1 359 death alerts = 86.5 % | — | the one WHO indicator still at the old vintage |

**`s` is anchored arithmetically under the same rule the two previous runs used** — *a province-day
on which the burial pillar did not itemise swabs is imputed at that province's own
burial-completion rate, the only coverage measurement the pillar gives for such a day*:

```
North Kivu, 2 silent days imputed at its burial completion 249/470 = 0.530,
  with the day's alert volume at its mean published new-alert volume 247/5 = 49.4/day:
  NK_cons = (247 + 0.530 × 98.8) / (247 + 98.8) = 299.3/345.8 = 0.866
death-weighted conservative = 0.551×0.696 + 0.375×0.866 + 0.051×0.625 + 0.023×0.550 = 0.753
s = 0.753 − 0.013 (standing margin) = 0.740
```

The 0.013 margin is **the same margin the two previous runs applied**, and it exists because every
one of these ratios is conditioned on an alert having been raised at all (§4.3).

→ **`s` ~ Beta, mean 0.740 (90 % 0.560–0.885)**, against 0.750 (0.575–0.885) last run. The 5th
percentile is pulled 0.575 → 0.560 because the capture–recapture bound tightened further (§4.3);
it is not pulled further because stream B's zone coverage *improved*, so part of B's growth is
wider reporting of the same deaths (more overlap) rather than more deaths missed.

*This NK imputation is the single most influential judgement on the death side.* If the two silent
days were as good as the five published ones, `s` = 0.790 and the death factor is **1.20×** instead
of 1.25× (printed by the script). The conservative branch is kept because NK is simultaneously
accumulating an unburied backlog, working only under escort, and notifying only **42.2 %** of the
community alerts it expects (§6).

#### 4.3 Capture–recapture bound on the burial-alert denominator

Ituri publishes two partially overlapping capture streams for deaths. On the six itemised days on
which both published (5 October carries no community-pillar figure):

* **stream A** — safe-burial pillar death alerts: **598** (94 + 100 + 106 + 99 + 91 + 108);
* **stream B** — community-engagement pillar death alerts: **663** (142 + 72 + 96 + 135 + 127 + 91),
  reported from only **10–11 of the province's 28 affected health zones (35.7–39.3 %)**.

**B/A was 0.60 two runs ago, 1.00 last run, and is now 1.11.** The overlap `m` is not published, so
a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound** (technique:
Polonsky JA, Böhning D, Keita M, et al., *Novel use of capture-recapture methods to estimate
completeness of contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis
2021;27(12):3063–72, <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 418/N̂ |
|---|---|---|
| 598 (maximal nesting) | 663 | **63.0 %** |
| 550 | 721 | 58.0 % |
| 500 | 793 | 52.7 % |
| 450 | 881 | 47.5 % |
| 400 | 991 | 42.2 % |

Even *maximal nesting* now implies **63.0 %**, below the observed 418/598 = 69.9 % swab/alert on
those days, and maximal nesting is untenable when B exceeds A while covering ~37 % of the zones.
This is a sensitivity, not an estimate; it is why `s` sits at 0.740 rather than at the 0.80 the
death-weighted observed ratio would support, and why its 5th percentile is held at 0.560. A proper
capture–recapture estimate needs the two line lists with their overlap, which the repository does
not contain and which remains the single highest-value missing dataset here.

**`κ` — residual permanent loss.** For (i) the pre-detection period (the cluster dates to 1 April
2026, health signal 5 May, notification 8 May, laboratory confirmation 14–15 May; a retrospective
review at Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths
epidemiologically linked but never laboratory-confirmed and so excluded from the confirmed count.
This is a **fixed** deficit, so it is diluted arithmetically by the growth of the cumulative:

```
κ = 1 − (1 − 0.967) × 4 080 / 4 336 = 1 − 0.03105 = 0.969
```

→ **κ ~ N(0.969, 0.028) truncated [0.86, 1.0]**.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ
implies a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.625 × 0.97) / (0.375 × 0.740) = 0.60625 / 0.27750 = 2.185
q_gap  = κ · (a + s·R)/(1 + R)     = 0.969 × (0.97 + 0.740 × 2.185)/3.185
       = 0.969 × 2.5868/3.1848     = 0.969 × 0.8122 = 0.787
```

→ **q_gap (current death gap) = 0.787 (MC median 0.787, 90 % 0.638–0.889)**, i.e. a current-gap
death factor of **1.27×**, against 0.792 / 1.26× last run. **The death side is essentially flat:**
ρ eased 0.005 in the favourable direction, `s` eased 0.010 in the adverse one, κ rose 0.002.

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
  2015;10(6):e0129333. The cleanest illustration of the mechanism modelled here.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.10 → 1.11**, sampled as
**N(1.11, 0.12) truncated [0.85, 1.60]**. This is the **first upward move** after four consecutive
trims (1.14 → 1.12 → 1.11 → 1.10). A higher CFR_true means *less* of the observed 48.3 % CFR has
to be explained by missed mild cases, so it pushes case underreporting **down**.

*Upward (why λ is raised)*
* **North Kivu's out-of-standard share reversed.** WHO report 21 (4 Oct): 382 hospitalised
  patients of whom 263 in standardised structures (63.0 % occupancy), i.e. **≈ 31 % (119/382)
  managed outside standardised structures**, against 28.3 % on 2 October.
* **Referral was refused for want of capacity, not only for want of will**: on 9 October a
  validated live alert at the Mabakese control point could not be referred to the Mambasa
  treatment centre *for lack of places*, and on 10 October two more could not; WHO lists limited
  capacity in the Ituri structures serving Mambasa, Kilo, Mangala, Mandima and Lolwa.
* **Bas-Uélé still has no standardised treatment centre and no ambulance**, its **ERVEBO stock was
  exhausted again from 8 October** (coverage stalled at 1 500 of 13 202 = 11.4 %), and its
  provincial health division **ran out of diesel** on 7 October.
* **Tshopo**: 12 of 29 ambulance staff (41.4 %) demotivated for a full week; no delivery kit, no
  delivery bed, no ultrasound scanner; insufficient beds at the Makiso-Kisangani experimental
  treatment centre.
* **Nutritional-support gaps** documented by both WHO (4 Oct) and INSP (6 Oct).
* **Recoveries slowed**: 2 213 → 2 356 over eight days = 17.9/day, against 23.8/day last week.
* Community feedback in Haut-Uélé is dominated by a **perception that patients are neglected at
  the Pawa treatment centre**, and none of the 13 feedback items received was resolved on either
  8 or 9 October.

*Downward (why λ remains close to 1.1 and not higher)*
* **Ituri's beds remain far from binding**: 372 patients at **36.7 % occupancy** (WHO, 4 Oct);
  Haut-Uélé 50.7 %, Tshopo 64.5 %.
* **Vaccination extended** to Makiso-Kisangani and Mangobo (Tshopo, 5 Oct) and launched in the
  Mayogo health area of Haut-Uélé (8 Oct, 399 of 858 pre-registered vaccinated by 10 Oct);
  **8 497 people vaccinated across 15 health zones in five provinces as of 4 October**.
* 26 active laboratories with decentralised testing now including Buta (Bas-Uélé).

The provincial incremental CFRs, which swapped for a fourth consecutive week, are **not** used:
they are read as a detection signal, not a severity signal, in both directions.

→ **CFR_true = 0.363 (MC median 0.363, 90 % 0.279–0.462)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.739 (90 % 0.560–0.953)** (0.731 last run), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q ≈ 0.787 × 0.739 = 0.582** → MC median **0.574 (90 % 0.410–0.766)**.

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta, mean 0.555 (90 % 0.280–0.790)** — down from 0.565, as the *net* of two movements of
opposite sign.

**(+0.015) The testing net widened again and the alert cascade recovered — the exact signal that
drove last week's cut reversed.**

| Indicator | Anchor period 4 – 10 Oct | Previous week 27 Sep – 2 Oct | Direction |
|---|---|---|---|
| **Samples analysed per day, three burden provinces** | **377.3** (2 641 over 7 d) | 358.7 (2 152 over 6 d) | **better, +5.2 %** |
| **Test positivity, pooled three provinces** | **421/2 641 = 15.9 %** | 17.2 % | **better** |
| **Case-weighted across burden provinces** | **16.0 %** | 17.3 % | **better** |
| Test positivity, Ituri | 212/1 243 = **17.1 %** | 18.2 % | better |
| Test positivity, North Kivu | 187/1 278 = **14.6 %** | 15.6 % | better, on 27 % more samples per day (182.6/d v 143.5/d) |
| Test positivity, Haut-Uélé | 22/120 = 18.3 % | 19.4 % | better, tiny denominators |
| National samples per day / positivity | **403.4 / 15.4 %** | 371.2 / 16.8 % | **better on both** |
| **Alert verification (INSP)** | 17 769/17 900 = **99.3 %** | 91.0 % | better **but on a shrinking denominator** (see below) |
| **Alert verification (WHO weekly)** | **92.5 %** (15 738/17 005, 28 Sep – 4 Oct) | 84.8 % (14–20 Sep) | **better** |
| Investigation of validated suspects (INSP / WHO) | **100.0 %** / 99.2 % | 99.1 % / 99.5 % | better |
| **Isolation + transfer (WHO weekly)** | **52.4 %** | 35.0 % (14–20 Sep) → 51.2 % (21–27 Sep) | **much better — the 35 % was an outlier** |
| **National contact follow-up (INSP)** | 165 415/203 193 = **81.4 %** | 79.1 % | better |
| Contact follow-up (WHO weekly average) | 78.5 % on 30 906 daily contacts | 79.0 % | flat |
| **IPC rings opened, Ituri** | 150/245 = **61.2 %** | 55.4 % | better |
| **Ituri community-engagement reporting completeness** | **10–11 of 28 affected health zones (35.7–39.3 %)** | 8–9 of 28 (28.6–32.1 %) | better, still a blind spot |
| North Kivu household decontamination | 42/142 = **29.6 %**, kits still 0 | 25.3 % | better, still very poor |
| **Post-mortem-only confirmations** | **143/434 = 33.0 %** | 33.6 % | marginally better |
| Contacts under follow-up per case notified in previous 21 d | 31 476/1 306 = **24.1** | 24.6 | flat, still far under the 40–60 Africa CDC targets |

*Also worse, which is why the funnel credit is only +0.015:*

* **Transfer of validated suspects to a CT/CTE fell 52.5 % → 49.1 %** (1 379 of 2 807).
* **The national alert table's provincial coverage collapsed**: six provinces on 5–7 Oct, five on
  9 Oct, **four on 8 and 10 Oct**, and on **10 October Ituri transmitted neither alerts nor
  contact data**. Part of the verification gain is therefore a shrinking denominator.
* **A whole reporting day is missing** (3 October, §1.1).
* **Points of entry degraded**: the **Avakubi and Zunguluka control points (Ituri) are
  non-functional for insecurity** (Zunguluka since an ADF/NALU attack at 15:00 on 3 October, both
  still closed on 9–10 October); **Butuhe (North Kivu) non-functional since 26 September**;
  Tshopo's point-of-entry reporting completeness **collapsed to 44.4 % on Sunday 5 October**
  because ten private river ports of Makiso-Kisangani do not operate on Sundays.
* **Bas-Uélé**: only **19 of 41 notification sites are functional control points (46.3 %)**, **0
  of 11 points of entry reinforced**, the national border hygiene programme non-operational,
  community-death alerting "weak and late", and on 7 October the security pillar opened
  discussions with the intelligence and migration services about **contacts hidden in the
  community**.
* **Refusal and absconding persist**: on 7 October a validated alert at Biakato Mai could only be
  swabbed on site because transfer was refused; on 10 October only **20.0 % (1 of 5)** of Ituri's
  validated point-of-entry alerts were transferred (two refused, two had nowhere to go); at
  Kabondo (Tshopo) a person who **had escaped from Ebola care** died in the community and the team
  tracing the contacts around that death **was attacked**, while the surveillance focal point of
  the same health zone was wounded in the head with machete blows during an investigation.
* **Geographic extension continued** (Dakwa 65th zone, Adja reactivated, first case in Dungu).
* **A documented missed case.** WHO report 21: the Kenya case — a 40-year-old resident of DRC —
  had **symptom onset in Kisangani on 20 September**, travelled to Beni (1 Oct), Kampala (2 Oct)
  and Nairobi (3 Oct), and was detected only on arrival in Kenya. Thirteen days symptomatic
  across three DRC provinces and two borders without being captured by DRC surveillance.

**(−0.025) An outbreak-specific external ascertainment estimate, not used by any previous run,
sits well below this prior.**

* **Africa CDC, 20 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, with true cases that
  *"could already exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day —
  i.e. a **stated detection fraction of 0.30–0.40** and a **count-implied 0.34–0.51**.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
  (21 Aug 2026), corroborated by Bloomberg Government, 28 Aug 2026
  (<https://news.bgov.com/health-law-and-business/ebola-outbreak-may-be-triple-official-count-africa-cdc-says>).
* **WHO (Chikwe Ihekweazu), July 2026** — the scale of the outbreak is *"at least two to four
  times the number of cases that we have found"*, i.e. 0.25–0.50.
* **Imperial College London / WHO, 19 May 2026** — two independent methods (inference from cases
  exported to Uganda; back-calculation from deaths using onset-to-death and historical CFRs — the
  same family of methods used in §3 and §5) put the true total at ~400–800 cases, >1 000 not
  excluded, against 336 suspected cases.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>

These are older vintages and ascertainment improves as a response matures (Dalziel 2018), which is
why the adjustment is **−0.025 and not larger**; but all three are specific to *this* outbreak and
all three sit below the funnel prior, so the prior's level is pulled down and its lower tail
widened (5th percentile 0.300 → 0.280).

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per
  confirmed case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been
  previously identified as known contacts**, so *"most cases are occurring outside known
  transmission chains"*. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak,
  *"the actual incidence is substantially greater than reported count"*, and R₀ moves from 3.26 to
  8.90 depending only on whether suspected cases are counted.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified
  **99 %** of case-patients with any contacts but only **48–49 %** of case-patients with infected
  contacts. <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
* **Gignoux E, Idowu R, Bawo L, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014
  capture–recapture: reporting ≈ **0.26 (0.20–0.37)**.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 —
  reporting rates inferred from **6 491 community burials**: 0.27–0.68 in October 2014 rising to
  **≥ 0.83 by 30 March 2015**. Reporting improves as a response matures, and improves **last at
  the periphery**.
  <https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0006161>
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor
  **2.5** (reporting 0.40).

Africa CDC reads the laboratory signal the same way this model does, listing high positivity among
its operational risks on the ground that *"testing is reaching only a fraction of the infections
occurring and … the epidemiological picture understates transmission"*
(`context_summary.json` entry 265, repeated for 7–10 October).

The testing signal deserves its weight because it is nearly free of denominator problems: the
provincial positive counts reconcile **exactly** to the provincial case increments over the seven
itemised days (Ituri 212, North Kivu 187, Haut-Uélé 22, Tshopo 10, Bas-Uélé 3, summing to 434 —
asserted), and the provincial sample counts sum exactly to the national 2 824 (asserted).

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific,
data-driven) and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.574 + 0.35 · ln 0.559) ≈ 0.569   (MC median 0.561)
```

→ **p_gap (current case gap) = 0.561 (90 % 0.415–0.714)**, a current-gap case factor of **1.78×**
(1.77× last run).

### 6.1 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss, so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`.

**The batch flow has now been absent for eleven weeks.** Over the seven itemised days the daily
cumulative increments track the reported daily new counts exactly (the §2 table; asserted). WHO
AFRO weekly external situation report 21 reproduces the in-repo series at **both** ends of the week
ending 4 October (487/224 for the week, 8 603/4 148 cumulative — all three asserted), ruling out
retrospective revision to that date. The last quantified batch remains the week to 26 July (272 of
839 case additions = 32.4 %, 174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over twelve weeks (≈272, 0, 0, 2, 2, 0, 0, 0,
0, 0, 0, 0 cases) gives ≈ 23 cases/week; with a 2–3-week reconciliation lag the pending stock is
≈ 45–70, against a missing stock of `8 978/0.59 − 8 978 ≈ 6 240` cases ⇒ a mechanical
β ≈ **0.007–0.011**.

→ **β ~ Beta, mean 0.060 (median 0.045; 90 % 0.004–0.167)** (0.063 last run). β is held well
**above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/North Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a
single day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed only slightly,
rather than by the full step an eleventh clean week would justify, because the **missing 3 October
sitrep leaves a 102-case single-day step this run cannot itemise or definitively rule out as a
partial reconciliation**.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered
undercount (uncertainty §9.4).

## 7. Results

```
p_DRC = 0.561 + 0.045 × 0.439 = 0.581   (MC median 0.588)
q_DRC = 0.787 + 0.045 × 0.213 = 0.797   (MC median 0.800)
```

| Metric | reporting_rate median (50 % interval) | 90 % interval | underreporting_factor median (90 %) |
|---|---|---|---|
| **cases** | **0.588** (0.528–0.649) | 0.444–0.735 | **1.70×** (1.36–2.25) |
| **deaths** | **0.800** (0.747–0.845) | 0.658–0.897 | **1.25×** (1.11–1.52) |

Equivalently `underreporting_rate` medians **0.412** (cases) and **0.200** (deaths).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **15 260** (90 % 12 220–20 240) ⇒ ≈ **6 280 cases never captured**;
true deaths ≈ **5 420** (90 % 4 835–6 595) ⇒ ≈ **1 085 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 5 420/15 260 = **35.5 %** (MC median
36.0 %, 90 % 27.8–44.3 %), reproducing the benchmark 32.8 % × 1.11 = 36.4 % by construction of the
identity — while the *observed* confirmed CFR of 48.3 % is fully explained by ~41 % of cases and
~20 % of deaths never being captured. For context, the implied true-case total sits at the top of
the 10 000–15 000 range Africa CDC's INRB/Imperial modelling gave on 20 August, when the confirmed
count was 5 105 — i.e. this estimate is more optimistic than that model's *rate* but consistent
with its *level* having grown with the confirmed count.

**Why cases and deaths differ.** Deaths are ascertained **1.36× better than cases** because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the anchor period
North Kivu swabbed every one of the 247 bodies it alerted on the days it reported, Ituri 483 of
694 and Haut-Uélé 15 of 24; a corpse in a monitored health zone is usually swabbed. A *case* is
captured only if someone raises an alert, the alert is verified and validated, an investigation
happens, the person is transferred and a sample is collected and tested — and over the anchor
period only **49.1 %** of validated suspects were transferred to a CT/CTE at all, contact
follow-up ran at **81.4 %** against a 95 % threshold, the pooled test positivity of the three
burden provinces was still **15.9 %** on a capacity of >4 700 samples/day against ~400 actually
used, two Ituri control points were closed for insecurity, Bas-Uélé had 19 of 41 functional
notification sites and contacts suspected of being hidden, a person who had escaped from Ebola
care died in the community at Kabondo, and — most directly — **33.0 % of the period's
confirmations were of people confirmed only after they had died**. Mild and moderate illness is
invisible to that funnel. Independently, CDC's MMWR records that only **15–20 % of newly confirmed
cases had been previously identified as contacts**, and WHO's own report 21 documents a case that
was symptomatic in DRC for thirteen days, crossed three provinces and two borders, and was
detected only in Nairobi.

The death-to-case ascertainment ratio is unchanged at **1.36×**: this week's movements hit both
sides roughly equally.

## 8. What changed since the 2026-10-06 prior, and why

| Item | 2026-10-06 | 2026-10-13 | Why |
|---|---|---|---|
| Anchor | 2026-10-02, 8 442 / 4 080, CFR 48.3 % | **2026-10-10, 8 978 / 4 336, CFR 48.3 %** | the series advanced eight days; three blank cells repaired (08-05, 10-07, 10-08) and one **missing reporting day** (10-03) derived arithmetically |
| WHO weekly vintage | ext. sitrep 19 (20 Sep) — **stale**, all indicators carried forward | **ext. sitrep 21, data as of 4 Oct** | the information loss the previous run flagged is repaired; verification, investigation, isolation/transfer, follow-up, community-death share and bed data are all refreshed (safe-burial coverage alone is not) |
| External corroboration | DON618 at 23 Sep | **report 21 reproduces 487/224 for the week to 4 Oct and 8 603/4 148 cumulative, to the unit** | strongest batch-free evidence yet, and it covers the anchor period's first days |
| Incidence | 375 cases over 6 d = 62.5/d | **536 over 8 d = 67.0/d (+7.2 %)**; deaths 29.8 → 32.0/d | per-day rates used because the windows differ in length |
| Incremental CFR | 47.7 % | **47.8 %** (Ituri 52.4 %, North Kivu 42.5 %) | the burden provinces swapped **again**, a fourth week; read as a detection signal, not severity, in both directions |
| **ρ (non-CTE share of deaths)** | 0.630 | **0.625** | INSP's flow fell 70.4 → **64.4 %** but WHO's weekly share **rose** 61.3 → **67.0 %**; cumulative-consistent 0.608 → 0.610. Same fixed blend (0.65/0.22/0.13), so the move is data, not rule; sd held at 0.055 because the two current measurements now disagree in direction |
| **`s` (non-CTE death capture)** | 0.750 (0.575–0.885) | **0.740 (0.560–0.885)** | Ituri improved 67.2 → **69.6 %** on a full seven days, but Haut-Uélé fell 72.4 → **62.5 %**, Tshopo entered at 55.0 %, and North Kivu again published on only 5 of 7 days while accumulating a 48-body unburied backlog at 53.0 % burial completion. Same imputation rule as the two previous runs |
| Capture–recapture bound | B/A = 1.00; maximal nesting ⇒ 67.1 % | **B/A = 1.11; maximal nesting ⇒ 63.0 %** | Ituri's community stream, from ~37 % of health zones, now signals **more** deaths than the province-wide burial pillar; `s`'s 5th percentile 0.575 → 0.560 |
| κ | 0.967 | **0.969** | computed, not set: fixed deficit diluted by D 4 080 → 4 336 |
| λ (severity uplift) | 1.10 | **1.11** — first rise in four runs | NK out-of-standard share **reversed** 28.3 → 31.1 %; referral refused at Mambasa for lack of places on 9 and 10 Oct; Bas-Uélé ERVEBO stock-out and fuel rupture; Tshopo ambulance and equipment gaps; recoveries slowed 23.8 → 17.9/day — against Ituri at 36.7 % occupancy and vaccination extended to Tshopo and Haut-Uélé |
| Delay-adjusted CFR | 0.4922 | **0.4916** | lower `w0` (= ρ); effective denominator 98.2 % |
| Case-funnel prior (strand 2) | 0.565 (0.30–0.80) | **0.555 (0.28–0.79)** | **+0.015** because the testing net widened (377/day at 15.9 % positivity v 359/day at 17.2 %), verification, investigation, follow-up, rings and WHO's isolation/transfer all improved; **−0.025** because the Africa CDC / INRB / Imperial estimate of **30–40 % of cases detected** (20 Aug) and WHO's "two to four times" (Jul) — outbreak-specific anchors no previous run used — sit below this prior |
| Backfill credit β | 0.063 (0.005–0.174) | **0.060 (0.004–0.167)** | an eleventh absent week, corroborated by WHO report 21 — but trimmed only slightly because the missing 3 October sitrep leaves a 102-case step that cannot be itemised |
| **cases factor** | 1.69 (1.36–2.22) | **1.70 (1.36–2.25)** | current-gap factor 1.77 → **1.78×**: the funnel gain and higher λ almost exactly offset the new external anchor and the lower β |
| **deaths factor** | 1.24 (1.11–1.49) | **1.25 (1.11–1.52)** | current-gap factor 1.26 → **1.27×**: ρ down 0.005, `s` down 0.010, κ up 0.002; the interval widens on the tighter Chapman bound |

**How the prior compared with what was observed, and what changed as a result.** The 2026-10-06
run is not scoreable against a realised outcome — no ascertainment survey, serosurvey or
capture–recapture line list exists for this outbreak — so it can only be checked against the
mechanisms it named. Five of its calls can be assessed:

* It cut strand 2 by 0.015 on a 23 % collapse in testing throughput with positivity rising to
  17.2 %, calling that "the dominant movement of the week". **That reversed within one week**:
  throughput per day rose 5.2 % and pooled positivity fell to 15.9 %. The same +0.015 is restored
  — but the episode is now the *third* time a one-week laboratory movement has failed to persist,
  which is why no larger credit is taken.
* It treated WHO's 35.0 % isolation-and-transfer rate (14–20 Sep) as a stale but usable level.
  **WHO report 21 shows 35.0 % was an outlier**: the metric was 51.2 % in the following week and
  52.4 % in the anchor week. The previous run's caution in carrying it forward was right, and the
  refreshed value is a genuine improvement, now reflected in strand 2.
* It predicted the backfill channel would stay shut, and WHO report 21 confirms it to the unit for
  the week ending 4 October. **β trimmed — but less than planned**, because the missing 3 October
  sitrep leaves one unverifiable 102-case step.
* It held `s` below every observed aggregate because North Kivu's measurement gap had merely
  *moved*, not closed. **The gap neither closed nor moved: NK again published on a minority of
  days**, and this time a 48-body unburied backlog appeared behind it. `s` is cut a further 0.010.
* It trimmed λ for a fourth consecutive run on North Kivu's falling out-of-standard share.
  **That reversed** (28.3 → 31.1 %), together with explicit refusals of referral for lack of
  places. λ is raised for the first time.

**The one substantive change of method this run** is the addition of the outbreak-specific
external ascertainment anchors (Africa CDC / INRB / Imperial, 30–40 % detected, 20 Aug 2026; WHO,
"two to four times", Jul 2026) to strand 2's level. No previous run used them. They are
materially below this model's estimate and they pull it down by 0.025 on a 0.35 weight, i.e. by
about 1.5 % of the case reporting rate. They are not given more weight because they are seven to
twelve weeks older than the anchor, the response has roughly doubled its confirmed count and its
laboratory network since, and Africa CDC's own spokesperson stressed that "models also have their
caveats in terms of uncertainty".

Net direction of travel: **the case side improved on detection width and the alert cascade but
lost that gain to a newly incorporated external anchor; the death side was flat with a wider
lower tail.** Both headline factors moved by 0.01.

## 9. Main uncertainties

1. **λ remains the single most influential assumption.** The script prints the sensitivity: at
   λ = 1.00 the case factor is **1.80**, at 1.11 it is **1.70**, at 1.25 it is **1.58**. If BDBV
   in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's 2012 Isiro
   54.8 %), `p/q → 1` and case underreporting collapses towards the death figure.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and sits well below. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **β moves the headline directly.** Set β = 0 and the factors are **1.78 (cases) and 1.27
   (deaths)**; at β's 95th percentile (0.167) they are **1.58 and 1.22** (printed by the script).
   It is calibrated from twelve WHO/INSP weeks — one with a large reconciliation, eleven without —
   and an assumed 2–3-week lag the repository does not measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively.
5. **North Kivu's two silent burial-pillar days are the largest single lever on the death side.**
   If they were as good as its five published days (all 100 % swab/alert, "no failure at all"),
   `s` = 0.790 and the death factor is **1.20×** rather than 1.25×. The conservative branch is
   taken because NK simultaneously carries a 48-body unburied backlog, works only under escort
   after two assaults, and notifies only 42.2 % of the community alerts it expects.
6. **`s` is not directly measured**, and §4.3 shows the observed ratios are conditioned on an
   alert having been raised at all. The Chapman bound now puts true Ituri swab coverage anywhere
   from 63.0 % (maximal nesting) down to ~42 % (large non-overlap), which is why the 5th
   percentile of `s` is held at 0.560 despite provincial ratios of 62–100 %.
7. **The missing 3 October sitrep** is an unresolved data gap: 102 cases and 34 deaths enter the
   cumulative with no itemisation, no laboratory denominator, no community/CTE split and no
   burial-pillar figures. The provincial residual looks like an ordinary day, and WHO's weekly
   total reconciles, but the possibility of a small reconciliation inside it cannot be excluded;
   it is the reason β is trimmed only slightly.
8. **The failure mode is violence and refusal as much as logistics.** Zunguluka (Ituri) closed
   after an ADF/NALU attack and Avakubi remains closed; a surveillance focal point at Kabondo was
   wounded with machete blows and a contact-tracing team attacked; a decontamination team was
   assaulted at the Boikeni health centre and a burial team at the Bundji quarter office; access
   to Dakwa requires an armed escort; refusals of safe burial were recorded at Bambu, Mambasa,
   Mangala, Fataki, Mandima, Komanda, Nyankunde, Mongbwalu, Nia-Nia and N'Sele. Logistical
   failures are fixable; violent refusal is not.
9. **Every contact and alert denominator is explicitly unreliable.** The national contact base
   moved 30 973 → 29 535 → 31 832 → 30 891 → 29 140 → 31 476 → 19 346 in seven days, the last
   because Ituri did not report; the alert table covered between four and six provinces; North
   Kivu's 6 October community-engagement block repeats 4 October's verbatim; Haut-Uélé's 9 October
   block repeats 8 October's verbatim and the summary says so.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
    symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
    et al., PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed
    people in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI
    14–40 %) of that village's total caseload. **No BDBV serosurvey exists for the present
    outbreak**, so this is not assessable and is deliberately excluded from the estimand.
11. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (74.1 % of the caseload; swab/alert 69.6 %, rings 61.2 %, community pillar reporting from
    ~37 % of its zones, two control points closed for insecurity, no alert or contact data at all
    on 10 October); to good-but-stressed in North Kivu (swabbing without failure on the days
    measured, but a 48-body burial backlog, 42.2 % community-alert notification, 29.6 % household
    decontamination and teams working under escort); to thin in Haut-Uélé (3–4 of 7 zones
    reporting IPC data, swab/alert 62.5 %, a 180 km gap between Wamba and Bolebole preventing any
    ring); to essentially unmeasured in Bas-Uélé (46.3 % of notification sites functional, no
    reinforced point of entry, no fuel, contacts suspected of being hidden), Tshopo (a Sunday
    river-port blind spot, a person escaped from care) and Sud Ubangi (absent from the tables).
12. **The external anchors are the weakest-dated input.** The Africa CDC / INRB / Imperial 30–40 %
    and WHO's "two to four times" date from August and July respectively, before the confirmed
    count had doubled and before the laboratory network reached 26 sites. They are applied at
    −0.025 on a 0.35 weight; a reader who treated them as current would put the case factor nearer
    2.0–2.5×, which is outside this forecast's 90 % interval on the high side.
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture, only the bound of §4.3;
    **no suspected-case denominator** — WHO ceased updating suspected cases in June 2026 and the
    CSV's `national_cumulative_suspected_cases` column is blank from 2026-08-09 (its last value is
    1 282 on 2026-08-08, and the upstream GitHub file named in the metadata stops at 270 on
    2026-08-04), so "suspected cases never tested" cannot be quantified at all — the one signal
    the task names that the permitted evidence simply does not support; no refreshed WHO
    safe-burial coverage; no age-specific case ascertainment; and no direct measurement of
    care-seeking behaviour beyond the refusal, absconding and attack incidents INSP happens to
    record.

## 10. Self-check (reproduced by the model script, and independently re-run against the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all
  6 rows — **pass** (maximum published reporting rate 0.897, so no row is at 1.0).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum
  absolute error 5.6e-17 for the rates and 5.0e-3 for the factor (the 2-dp rounding) — **pass**.
  The reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived
  from those rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns); no
  `horizon` or `days_from_anchor` column; `country` = `DRC` on every row; one anchor
  (`2026-10-10`); rates to 3 dp and the factor to 2 dp on every value — **pass**.
* Cases and deaths differ by 0.212 in reporting rate (0.588 vs 0.800), justified in §7 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel that still
  transfers only 49.1 % of validated suspects, deaths have a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6) and is asserted
  against the cumulative series inside the script — including the raw anchor cells, the daily
  case/death reconciliation over the seven itemised days, the derived 3 October row and its
  non-negative provincial residual, the provincial cumulative and incremental reconciliation, the
  provincial laboratory positives against the provincial case increments, the national sample
  total, the 2026-08-02 death count used in ρ, and WHO report 21's weekly and cumulative figures
  at 2026-10-04. Every web input is a published method, benchmark or external estimate cited with
  its URL and date (§3.1, §5, §6).
