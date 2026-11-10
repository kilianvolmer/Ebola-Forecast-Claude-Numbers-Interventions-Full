# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-11-10  **Information cutoff:** 2026-11-10 00:35 UTC
**Output:** `forecasts/underreporting/2026-11-10_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-11-10_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series before it is used, prints the
sensitivities and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261110, 600 000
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
run the boundary moves in the opposite direction from last week**: eight further reporting days
passed without the 29 October Ituri harmonisation (+314 deaths) being absorbed into the published
cumulative, and WHO's new external situation report 24 publishes the unharmonised total, so less of
that bucket is treated as pending and more as permanent (`r_g` 0.80 → 0.65).
This is a present-state nowcast keyed to `anchor_date`: it is **not** a four-week forecast of counts,
regime or spillover, it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used:** `forecasts/underreporting/2026-11-03_full.csv` (anchor 2026-10-31) and
`reasoning/2026-11-03_underreporting-full.md`, used as a prior and compared against in §9, not copied.
No `prior_forecasts/` directory exists in this container, so the in-repo previous run is the
comparison. All counts below were re-read from `data/processed/` and `data/*-summaries/`; nothing is
carried from the older reasoning files except where that is stated and the figure is a *previous run's
own published parameter* (the pooled community-death numerator through 31 October, the φ calibration,
strand 2's starting level, the κ deficit, the `a` prior).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-11-07** | **10 920** | **5 323** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-11-07,10920,5323,2940,,,1010,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The series' last row is 2026-11-07 and it carries **both**
cumulatives, so the anchor is 2026-11-07 for both metrics. The script asserts the raw CSV cells before
any repair — `RAW["2026-11-07"] == ("10920","5323","2940","1010")`,
`RAW["2026-11-06"] == ("10878","5302","2919","1016")`,
`RAW["2026-11-01"] == ("10532","5126","2834","961")`, the previous anchor
`RAW["2026-10-31"] == ("10467","5103","2824","980")` and `RAW["2026-08-02"][1] == "1707"` — and asserts
that no later date exists in the file and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **5 323 / 10 920 = 48.745 %** (48.753 % at the previous anchor —
  **the first fall of the outbreak's recent run**, after two weeks of slow rise);
- recovered 2 940 (+116 over seven days = **16.6/day**, against 22.0/day last period);
- **2 657 of 10 920 confirmed cases (24.33 %) have no recorded outcome**; the resolved-outcome CFR is
  5 323 / 8 263 = **64.42 %** (64.37 % last run — unchanged for a fourth week);
- suspected cases in isolation 1 010 (980 at the previous anchor).

Corroborated to the unit by **INSP situation report n°177** for the reporting day of 7 November
(`spread_summary.json`, entry `DRC`): *"41 new confirmed cases … in three provinces — Ituri (24),
North Kivu (12) and Haut-Uélé (5) — a 42.3 % decrease on the previous day, together with 21 confirmed
deaths (12 community deaths confirmed by post-mortem swab and 9 deaths in treatment centres); 41 of
423 samples analysed were positive … Cumulative national totals reach 10 920 confirmed cases and
5 323 confirmed deaths (case fatality 48.7 %)."*

**Supporting figures at the anchor:** **67 of 178 health zones (37.6 %)** and **247 of 3 104 health
areas (8.0 %)** across eight provinces — no new health zone entered during the window (the health-area
count rose by one on 3 November). Ituri is down to **69.7 % of cumulative confirmed cases** (70.8 % at
the previous anchor), again the lowest reading of the outbreak; WHO's situation report 24 states
explicitly that *"the epicentre is shifting towards North Kivu"*.

**Provincial reconciliation at the anchor.** Ituri, Haut-Uélé, Tshopo and Nord-Ubangi are read
directly from `spread_summary.json`; Bas-Uélé, Sud-Kivu and Sud-Ubangi are carried (no new case or
death in the window); **Nord-Kivu is taken as the national residual and then validated independently**
against INSP n°177's published Nord-Kivu case fatality.

| Province | cum. cases | cum. deaths | cum. CFR | check |
|---|---|---|---|---|
| Ituri | 7 614 | 3 594 | 47.20 % | n°177 prints 47.2 % and "69.7 % of cumulative cases" — both reproduced |
| Nord-Kivu | **2 699** | **1 480** | **54.84 %** | residual; n°177 prints **54.8 %** — asserted in the script |
| Haut-Uélé | 486 | 213 | 43.83 % | n°176 prints 481/211 at 6 Nov; +5/+2 on 7 Nov |
| Tshopo | 94 | 29 | 30.85 % | 92/27 at 31 Oct, +1 case 4 Nov (a community death), +1 case 5 Nov, +1 CTE death 3 Nov |
| Nord-Ubangi | 9 | 1 | 11.11 % | n°176 prints 9/1 |
| Bas-Uélé | 13 | 4 | 30.77 % | carried from 9 Oct |
| Sud-Kivu | 3 | 1 | 33.33 % | carried from May |
| Sud-Ubangi | 2 | 1 | 50.00 % | carried from 22 Sep |
| **total** | **10 920** | **5 323** | **48.75 %** | reconciles exactly by construction |

### 1.1 In-repo data corrections applied

* **2026-10-30 (deaths) — the repair the previous run had to make is now in the file.** The cell was
  blank last week; the refreshed CSV carries **5 058**, i.e. exactly the unharmonised track
  (5 026 + 32) that the previous run reconstructed. `DRC_numerical_data_daily_metadata.json`
  (`github_parser_conflicts`, date 2026-10-30) records the conflict verbatim —
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372",
  resolution "github_retained"` — so **the series is on the unharmonised track by construction, not by
  my choice.** The script asserts this.
* **2026-10-07 and 2026-10-08** — both cells still blank. Repaired from the itemised sitrep flows
  rather than from a transcribed cumulative: n°146 itemises 59 new confirmations and 37 confirmed
  deaths, n°147 itemises 58 and 33, so 8 728 + 59 = **8 787 / 4 242** and then **8 845 / 4 275**. The
  script asserts that this lands on the published 2026-10-09 cell (8 845 + 69 = 8 914,
  4 275 + 40 = 4 315).
* **2026-11-06, a documented 1-case source conflict.** The metadata records
  `national_cumulative_confirmed_cases: github_value "10878", parser_value "10879",
  resolution "github_retained"` (and recovered 2 919 vs 2 935). INSP n°176's narrative gives
  10 879; the series retains 10 878. The anchor itself is unaffected (10 878 + 41 ≠ 10 920 but
  10 879 + 41 = 10 920, so the discrepancy sits wholly in the 6 November cell). It shifts one day's
  incident count by ±1 and nothing else; it is asserted and recorded, not reconciled away.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and — new this run —
  **2026-11-02** (no sitrep n°172 exists). The incidence reconstruction of §3 interpolates the
  cumulative linearly across those nine days; the script prints the list.

### 1.2 Source reconciliation

1. **Both itemised flows reconcile EXACTLY once the single missing reporting day takes its residual.**
   Over 1–7 November the sitreps itemise **379** new confirmations on six days and the cumulative
   moves +453, leaving **74** for 2 November; they itemise **182** confirmed deaths and the cumulative
   moves +220, leaving **38**. 10 467 + 65 = 10 532 and 5 103 + 23 = 5 126 fix 1 November exactly, and
   10 532 → 10 668 / 5 126 → 5 198 over 2–3 November fixes the residual. The script asserts
   `(GAP_CASES, GAP_DEATHS) == (74, 38)`. **There is no unexplained case or death this window** — last
   week carried a +3 case residual.
2. **One retrospective case backfill item, small and named.** INSP n°174 (4 November) shows **no new
   confirmed case in Nord-Ubangi in the 24-hour columns but raises the province's cumulative from 6 to
   8** (Wapinda 3 → 5), undated. That is +2 cases entering the national cumulative without a
   notification day. (The 3 Yakoma cases that appeared the same way on 28 October are now settled; the
   10 Nord-Kivu cases of 21 October that two earlier runs flagged have still not entered.)
3. **External corroboration is exact and, this week, from WHO itself.** **WHO's weekly external
   situation report 24, with data as of 1 November 2026**, reports *"cumulative total … 10 532
   confirmed cases including 5 126 confirmed deaths (case fatality 48.7 %)"* — **exactly the CSV's
   2026-11-01 row** — together with 67 affected health zones across eight provinces and 45 of them
   (67.2 %) reporting a case in 12 October – 1 November. *That WHO figure is quoted only as
   corroboration; every count used in this forecast is the in-repo one.* Two consequences:
   **(a)** retrospective revision of the national series is excluded up to 1 November, so the
   *ordinary* backfill credit stays small; **(b)** WHO, the independent weekly aggregator, is on the
   **unharmonised** track, which is new evidence about `r_g` (§4.5, §7).
4. **A web check on 2026-11-10 found no newer outbreak-specific ascertainment estimate**, no
   serosurvey and no capture–recapture completeness study for this outbreak. The external anchor set
   of §6 is unchanged and one week older.

Residual divergences carried as uncertainties rather than reconciled away:

1. **Three different Ituri death-alert counts for the same day.** On 3 November the burial pillar
   publishes **115** death alerts, the community-engagement pillar **191** deaths among its 402
   community alerts, and the national alert table **102** alerts "among the dead" for Ituri. On
   1 November: **73 / 79 / 54**. The three streams are not reconciled anywhere in the reports. §4.3
   uses the burial pillar as stream A and the community-engagement pillar as stream B, exactly as the
   previous runs did, and §4.4 treats their ratio as a bound, not an estimate.
2. **Burial-alert denominators still mix new and carried-over alerts, and the carry-over is again
   explicitly named** (Ituri "including 11 / 6 / 16 / 15 postponed"; Nord-Kivu "including 22 / 25
   postponed"). Handled by the two-branch denominator design of §4.3.
3. **The 6 November alert table contradicts its own narrative.** INSP's narrative says all 506
   validated suspected cases were investigated (100 %); the alert table of the same report records
   **262 suspected cases not investigated** (149 Nord-Kivu, 99 Ituri, 13 Haut-Uélé, 1 Sud-Ubangi).
   §6 prints both readings.
4. **The contact-follow-up denominator moves between days.** It falls from 38 054 across six provinces
   (5 Nov) to 33 053 across five (6 Nov) as Sud-Ubangi stops transmitting and Nord-Ubangi drops to no
   contact at all, so the published 7.2-point fall is partly non-comparable. §6 uses the pooled ratio
   and also quotes the within-province falls, which are real.
5. **Provincial coverage of the pillar tables keeps moving.** Only 11 of Ituri's 28 affected health
   zones (39.3 %) reported community-engagement activity on 5 November; only 4 of Haut-Uélé's 7 health
   zones transmitted infection-prevention data; Nord-Ubangi vanished from the alert table on 1 and
   6 November; Sud-Ubangi transmitted neither alert nor case-management data on 5 November; Ituri's
   psychosocial coverage is **15 of 28 health zones (53.6 %) on every single day**, an identical figure
   repeated, which is a level reading rather than a daily measurement.
6. **No burial-pillar figures at all for 6–7 November** in the refreshed summaries, so `s` is measured
   on four Ituri days, three Nord-Kivu days, three Haut-Uélé days and three Tshopo days.

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/spread-summaries/spread_summary.json`;
`data/pharma-summaries/pharma_summary.json` was read and contained nothing bearing on ascertainment
this window (its Bas-Uélé entries record the Buta CTE still under construction at 50 % of works, which
enters §6 as periphery context, not as a pharmaceutical item).

---

## 2. Anchor period (1 – 7 November 2026, sitreps n°171, [172 absent], 173 – 177)

The anchor moved **seven days** (previous anchor 2026-10-31). **Six of seven days carry an itemising
sitrep**; 2 November has none and is reconstructed as the exact residual (§1.2).

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|
| 1 Nov | n°171 | 65 | 20 | 3 | 464 | 10 532 | 5 126 |
| 2 Nov | — | *(74)* | — | — | — | — | — |
| 3 Nov | n°173 | 62 | 18 | 16 | 441 | 10 668 | 5 198 |
| 4 Nov | n°174 | 73 | 23 | 9 | 526 | 10 741 | 5 230 |
| 5 Nov | n°175 | 62 | 22 | 15 | 454 | 10 803 | 5 267 |
| 6 Nov | n°176 | 76 | 22 | 13 | 456 | 10 878 | 5 302 |
| 7 Nov | n°177 | 41 | 12 | 9 | 423 | 10 920 | 5 323 |
| **itemised (6 d)** | | **379** | **117** | **65** | **2 764** | | **182** |
| **window (7 d)** | | **453** | | | | | **220** |

* incidence per day fell 503/7 = 71.86 → **453/7 = 64.71 cases/day (−10.0 %)**; deaths fell 37.43 →
  **31.43/day (−16.0 %)**. Per-day rates are used throughout;
* **incremental CFR 220/453 = 48.57 %** (52.09 % last period) — and the crude cumulative CFR *fell*
  for the first time in weeks, 48.753 → **48.745 %**;
* **intra-CTE confirmed deaths fell 12.43 → 65/6 = 10.83/day (−13 %)**; community deaths fell
  25.0 → **19.5/day (−22 %)**. The hospitalised census was roughly flat (961 patients nationally at
  1 November per WHO, against 1 029 on 19 October; 1 010 suspected cases in isolation in the CSV at
  the anchor against 980 at the previous anchor);
* **community share of the period's confirmed deaths 117/182 = 64.29 %** (66.79 % last run) — *better*,
  i.e. relatively fewer deaths now occur outside a treatment centre;
* **30.87 % of the period's itemised confirmations were community deaths confirmed only post mortem**
  (117/379, against 34.79 % last run) — a clear improvement, and the lowest reading in several runs;
* provincial increments over the seven days: **Ituri +202 cases / +111 deaths (incremental CFR
  54.95 %)**, **Nord-Kivu +220 / +98 (44.55 %)**, Haut-Uélé +26 / +9, Tshopo +2 / +2,
  Nord-Ubangi +3 / 0. **The two burden provinces diverged again** — Ituri flat (54.9 → 55.0 %) while
  Nord-Kivu fell 52.6 → 44.6 %;
* death weights over the six itemised days, used throughout §4: **Ituri 48.07 %, Nord-Kivu 45.86 %,
  Haut-Uélé 4.97 %, Tshopo 1.11 %** (Tshopo is no longer zero-weighted; it reported 2 confirmed
  deaths).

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
7 % larger, so the published case count captures 7 % less of it.

**Delay adjustment.** `CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed
cases from the repaired in-repo INSP series (cumulative linearly interpolated across the nine absent
reporting days) and `F` the CDF of the delay from *case report* to *death report*. Because a majority
of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and
death notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d), `w0` set to ρ (§4.1). **This is the step that stops deaths that have not yet occurred,
or not yet been reported, among recent cases from being read as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-11-10).
The regularised incomplete gamma function is implemented directly in the script (series + continued
fraction) because scipy is not available in this container.

* Crude CFR 5 323/10 920 = 0.48745 → **delay-adjusted CFR = 0.49455** at `w0 = 0.626, μ = 6 d`
  (0.49534 last run).
* Effective denominator **10 763.3 of 10 920 reported cases (98.57 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and it shrank further as incidence eased.
* Sensitivity, printed by the script: **0.49026** (`w0 = 0.78, μ = 4`) to **0.50236** (`w0 = 0.48,
  μ = 9`).
* Sampled as **N(0.49455, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  24.33 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.42 %,
  essentially unchanged for a fourth week. If the +314 harmonisation is real, the resolved-outcome CFR
  is (5 323+314)/(5 323+314+2 940) = **65.7 %** and the harmonised cumulative CFR is **51.62 %**. That
  is carried in `g`, not in the centre of `CFR_adj`.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as last run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 1 Nov | 20/23 = 87.0 % | `spread_summary.json` (n°171) |
| 3 Nov | 18/34 = 52.9 % | n°173 |
| 4 Nov | 23/32 = 71.9 % | n°174 |
| 5 Nov | 22/37 = 59.5 % | n°175 |
| 6 Nov | 22/35 = 62.9 % | n°176 |
| 7 Nov | 12/21 = 57.1 % | n°177 |
| **Pooled itemised flow 1 – 7 Nov** | **117/182 = 64.286 %** (66.794 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 7 Nov** | **2 182/3 383 = 64.499 %** (2 065/3 201 = 64.511 % last run, + 117/182) | arithmetic |
| **WHO, week 26 Sep… → REFRESHED: week 26 Oct – 1 Nov** | **155/239 = 64.854 %** | `context_summary.json`, WHO ext. sitrep 24 |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

**The WHO leg is no longer stale.** WHO's external situation report 24 states: *"weekly confirmed
deaths fell 16.4 % from 286 during 19–25 October 2026 to 239 during 26 October – 1 November, community
deaths falling from 184 to 155 (−15.8 %) and deaths in treatment facilities from 102 to 84 (−17.6 %),
so the share of deaths occurring in the community was essentially unchanged at 64.9 % against 64.3 %
the previous week"*. That replaces a term that had gone three vintages stale, and it **agrees with
INSP's own flow to within 0.6 points** (64.85 % vs 64.29 %).

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.64499 × (5 323 − 1 707)) / 5 323 = (945.68 + 2 332.29)/5 323 = 0.61581
```

**ρ is the same documented, fixed blend the six previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.61581 (cumulative-consistent) + 0.22 × 0.64286 (current flow) + 0.13 × 0.64854 (WHO week)
  = 0.40028 + 0.14143 + 0.08431 = 0.62602  →  0.626
```

→ **ρ ~ N(0.626, 0.052) truncated [0.46, 0.82]**, against 0.634 (sd 0.058) last run. The sd is
**narrowed** 0.058 → 0.052 for two named reasons: INSP's flow moved only −2.5 points this week against
+6.8 last week, and the independent WHO measurement of the same quantity is current again and agrees.

*Independent corroboration of the sub-category.* Nord-Kivu's case-management block publishes the share
of patients cared for outside a CTE/CT directly: **179/541 (33.1 %)** at 1 November (WHO) and
**184/578 (31.8 %)** on 6 November (INSP), against 28.5–34.4 % last window. Flat. It is noted, not
added to the blend, to avoid double-counting deaths already inside INSP's daily split.

### 4.2 `a` — capture inside a CTE

Near-complete: those patients are already confirmed inpatients with recorded outcomes. →
**Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**, unchanged across all runs.

### 4.3 `s` — capture probability of a death in the non-CTE stream

(alert raised → burial team reaches the body → post-mortem swab taken → tested.) The **2 × 2
measurement design introduced last run is kept unchanged**: published-alert vs carry-over-netted
denominators × death- vs alert-weighting, averaged.

* **branch A** — alerts exactly as published (earlier runs' convention; a body alerted, postponed and
  swabbed two days later counts once in the numerator and twice in the denominator, so A is biased
  **down**);
* **branch B** — alerts net of the carry-over the sitreps *name* as already counted (biased **up**,
  because undocumented carry-over remains).

| Province | days with a denominator | swabs | alerts (A) | ratio A | alerts (B) | ratio B | prev week | note |
|---|---|---|---|---|---|---|---|---|
| **Ituri** | 1, 3, 4, 5 Nov | 248 | 380 | **65.26 %** | 332 | **74.70 %** | 63.34 / 69.73 % | burial completion 254/380 = **66.8 %**; 11, 22 and 16 swab *failures* recorded on 1, 4 and 5 Nov; on 5 Nov the body-reached denominator is published ("75 of 84 swabbed" = 89.3 %); resistance lifted at Lopa (Nizi) on 4 Nov after 123 people were sensitised |
| **Nord-Kivu** | 1, 3, 4 Nov | 192 | 253 | **75.89 %** | 206 | **93.20 %** | 75.51 / 82.15 % | 70 of 72 bodies swabbed on 1 Nov; named postponements 22 and 25; 5 Nov publishes 64 burials and 61 swabs with **no alert denominator** (excluded) |
| **Haut-Uélé** | 1, 4, 5 Nov | 11 | 16 | **68.75 %** | 16 | **68.75 %** | 89.66 % | tiny denominators; only 4 of 7 health zones transmit; no ring could be opened at Isiro for community resistance |
| **Tshopo** | 3, 4, 5 Nov | 3 | 10 | **30.00 %** | 10 | **30.00 %** | 8.11 % | 3 Nov **"seven bodies were not swabbed for want of application of the provincial decree"** → 0/7; 4 Nov 2/2; 5 Nov 1/1. WHO separately reports Tshopo's *burial completion* at 96.8 %, the country's highest — bodies are buried, but not sampled |
| **Bas-Uélé** | — | — | — | — | — | — | — | providers' strike: 3 swabs and **no complete safe burial** on 3 Nov, 2 swabs and **two burials not realised** on 4 Nov. No usable denominator; enters only as a qualitative downgrade |

```
death-weighted  A = 0.48066×0.65263 + 0.45856×0.75889 + 0.04972×0.68750 + 0.01105×0.30000 = 0.69920
death-weighted  B = 0.48066×0.74699 + 0.45856×0.93204 + 0.04972×0.68750 + 0.01105×0.30000 = 0.82395
alert-weighted  A = (248+192+11+3)/(380+253+16+10) = 454/659 = 0.68892
alert-weighted  B = 454/(659−95) = 454/564             = 0.80496
s_raw = mean of the four                               = 0.75426   (prev run's 0.71917)
```

#### 4.4 Capture–recapture bound, demographic ceiling, and the margin

Ituri publishes two partially overlapping capture streams for deaths. On the **three** window days on
which **both** pillars publish death alerts (1, 3, 5 November):

* **stream A** — safe-burial-pillar death alerts: 73 + 115 + 102 = **290**;
* **stream B** — community-engagement-pillar deaths among community alerts: 79 + 191 + 209 = **479**,
  reported from a pillar that covered only 11 of 28 affected health zones on 5 November;
* swabs on the same three days: 49 + 75 + 75 = **199**.

**B/A was 0.60, 1.00, 1.11, 1.34, 1.83, 1.47 in the six previous runs and is 1.65 now.** The overlap is
not published, so a Chapman estimator `N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound**
at maximal nesting (`m = A` ⇒ `N̂ = B`) (technique: Polonsky JA, Böhning D, Keita M, et al., *Novel use
of capture-recapture methods to estimate completeness of contact tracing during an Ebola outbreak,
DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). The **demographic plausibility ceiling** is
kept unchanged: Ituri's population is about **5.00 million in 2026** (4 392 200 in 2020,
<https://en.wikipedia.org/wiki/Ituri_Province>, retrieved 2026-11-03, grown at ~2.2 %/yr) and DR
Congo's crude death rate about **8.5 per 1 000 per year** (World Bank 2023,
<https://www.macrotrends.net/global-metrics/countries/cod/democratic-republic-of-congo/death-rate>,
retrieved 2026-11-03), giving 116.6 all-cause deaths per day province-wide and **349.7 over the three
days**. Stream B (479) again exceeds the whole province's all-cause mortality, so it cannot be a clean
capture of distinct deaths and is capped:

```
N̂ = min(479 Chapman, 349.7 all-cause) = 349.7
capped bound coverage = 199 / 349.7 = 0.56914      (uncapped would be 199/479 = 0.41545)
observed coverage     = 199 / 290   = 0.68621
conditioning gap      = 0.68621 − 0.56914 = 0.11707        (0.18592 last run)
margin = φ × gap × Ituri death weight = 0.3419 × 0.11707 × 0.48066 = 0.01924
s = 0.75426 − 0.01924 = 0.73502
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs so that the rule
reproduces that run's published flat margin from its own inputs.

**Why the gap narrowed.** The ceiling is fixed per day, so the capped coverage is driven by *swabs per
day in Ituri*, which rose from 311/6 = 51.8/day last window to **248/4 = 62.0/day** (and 199/3 = 66.3
on the three capture–recapture days). That is a genuine improvement in the absolute level of death
capture relative to the province's total mortality, not an artefact of the shorter measurement window.

→ **`s` ~ Beta(10.950, 3.947), mean 0.735, median 0.746 (90 % 0.536–0.897)**, against 0.688
(0.490–0.858) last run. The target 5th percentile was 0.537, holding the absolute lower tail at last
run's width (0.688 − 0.490 = 0.198 → 0.735 − 0.536 = 0.199).

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: with **no margin at all** `s` = 0.754, death factor **1.26×**; with the **uncapped**
Chapman bound `s` = 0.710, **1.31×**; on **branch A alone, death-weighted** (the earliest runs'
convention) `s` = 0.680, **1.35×**; on **branch B alone, death-weighted** `s` = 0.805, **1.21×**. The
published 1.28× sits inside that range.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that
appear in the **published national cumulative**. It is a different loss from `s` (field capture of the
body) and from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation
(+314, from 3 436 to 3 750, affecting 97 % of the province's health zones) remains the only
measurement of it.

**What the new window adds.** Three facts, pulling in opposite directions:

1. **INSP re-acknowledges the exercise in n°171 (1 November)** — *"A harmonisation exercise on
   non-reconciled data carried out on 29 October 2026 between the data-management pillar, the incident
   management system and the Ituri provincial division led to adjustments of the figures reported for
   the province"* — **while publishing Ituri's cumulative on the unharmonised track** (3 483 + 9 =
   3 492). The narrative says the data were adjusted; the table does not carry the adjustment.
2. **Eight further reporting days (31 Oct – 7 Nov) pass with no re-absorption.** Ituri runs
   3 492 → 3 532 → 3 541 → 3 565 → 3 584 → **3 594**, each step the day's itemised deaths.
3. **WHO's external situation report 24 (data as of 1 November) publishes 5 126, the unharmonised
   total.** Africa CDC's continental brief of 1 November carried the harmonised 51.6 % CFR. The two
   external aggregators now disagree with each other.

Fact 1 and fact 2 together *support* `g < 1` — the gap has not been closed and INSP says there is one
— while fact 3 weakens the case that the specific +314 will enter the official series. So `g`'s
parameters are **held** and the movement is placed on `r_g` (§7), which is exactly the parameter the
new evidence speaks to.

```
Ituri gap rate            = 314 / 3 750 = 0.08373
Ituri share of national confirmed deaths at the anchor = 3 594 / 5 323 = 0.67518   (0.68254 last run)
1 − g = harm_real × 0.08373 × (0.67518 + e × 0.32482)
```

* **`P_HARM_REAL` = 0.80 — held.** The probability that the +314 reflects genuinely missing deaths
  rather than a counting error. *For:* a formal reconciliation covering 97 % of Ituri's health zones,
  re-acknowledged by INSP on 1 November, carried by Africa CDC. *Against:* INSP reverted the next day
  and has not returned to it; WHO does not carry it; the report's own provincial table gave 3 769
  where its highlights gave 3 750, a 19-death internal inconsistency. The two new facts offset.
  The remaining 0.20 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the
  32.48 % of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9322, 90 % [0.9204, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5),
`g` = **0.92987**. End-point sensitivities printed by the script: `g` = 1.000 (harmonisation spurious)
→ case factor **1.72×**, death factor **1.25×**; `g` = 0.9163 (Ituri's rate applied nationally) →
**1.81×** and **1.29×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed
and so excluded from the confirmed count. This is a **fixed** deficit, so it is diluted arithmetically
by the growth of the cumulative:

```
κ = 1 − 134.64 / 5 323 = 1 − 0.02529 = 0.97471
```

→ **κ ~ N(0.975, 0.028) truncated [0.86, 1.0]** (0.974 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies
a **true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.62602 × 0.97) / (0.37398 × 0.73502) = 0.60724 / 0.27488 = 2.20889
q_field  = κ · (a + s·R)/(1 + R) = 0.97471 × (0.97 + 0.73502 × 2.20889)/3.20889
         = 0.97471 × 2.59358/3.20889 = 0.97471 × 0.80825 = 0.78778
q_gap    = g · q_field = 0.92987 × 0.78778 = 0.73253     (MC median 0.7417)
```

→ **q_gap (current death gap) = MC median 0.742 (90 % 0.580–0.856)**, i.e. a current-gap death factor
of **1.35×**, against 0.706 / 1.42× last run. The death side improved on three of five inputs:
`s` **+0.047** (the dominant move), ρ **−0.008** (which shifts weight onto the stronger CTE stream),
κ +0.001, `g` +0.000 (held), `a` unchanged.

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

**λ — severity uplift of this outbreak over the pooled benchmark: 1.11 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 48.7 % CFR has
to be explained by missed mild cases, so a lower λ pushes case underreporting **up**.

*Downward (why λ is trimmed by 0.01)*
* **Nord-Kivu's incremental CFR fell 8 points, 52.6 → 44.6 %**, while Ituri's was flat (54.9 → 55.0 %).
  The burden provinces diverged, so the detection-signal discount applies.
* **National incremental CFR fell 52.1 → 48.6 %** and the crude cumulative CFR *fell* for the first
  time in weeks.
* **Intra-CTE confirmed deaths fell again**, 12.43 → 10.83/day, on a roughly flat census (961 patients
  nationally at 1 Nov against 1 029 on 19 Oct); **Ituri's bed occupancy stayed at 34 %** and national
  bed occupancy was 918/1 828 = 50.2 %.

*Upward (why the fall is only −0.01)*
* **Recoveries decelerated sharply**, 22.0 → **16.6/day (−25 %)**, which pushes the resolved-outcome
  CFR the other way; 24.33 % of confirmed cases still have no recorded outcome.
* **Strikes and insecurity continue to degrade care**: Tshopo's health-personnel strike persisted;
  Bas-Uélé's providers struck at Buta, Ganga and Viadana, and its **standard CTE at Buta is still under
  construction (50 % of works) with 36–51 suspected cases isolated in ordinary health facilities with
  no nutritional support**; Haut-Uélé's Magambe point of control was at a standstill for the strike and
  Ituri's Kasenyi treatment centre did not report for the same reason on 1, 3 and 5 November.
* **Nord-Kivu's centres ran at 85.4–90.8 % occupancy with 31.8–33.1 % of its patients cared for
  outside a CTE/CT** — WHO names "one in three patients being managed outside dedicated treatment
  centres" as a driver of the province's deterioration.
* **The harmonisation implies a higher confirmed CFR** (51.62 % rather than 48.75 %). That is carried
  through `g` in the identity — it is a statement about death *ascertainment*, not about lethality —
  and is deliberately not also pushed into λ. §10.2 carries the tension.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 → **1.10**. It continues to oscillate
within ±0.02 of 1.11 and should be read as stable, not trending.

→ **CFR_true = 0.328 × 1.10 = 0.36080** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36080/0.49455 = 0.72955**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be
better ascertained than deaths here.

→ **p_cfr = q_gap × p/q**, MC median **0.533** (0.510 last run).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(4.008, 3.554), mean 0.530, median 0.533 (90 % 0.244–0.807)** — up from 0.525, as the net of four
named movements. The 5th percentile is set at 0.245 so that the absolute lower tail is held at last
run's width (0.525 − 0.240 = 0.285 → 0.530 − 0.245 = 0.285).

```
strand 2 = 0.525  +0.015 (testing)  −0.005 (cascade)  +0.010 (community)  −0.015 (periphery)
         = 0.530
```

**(+0.015) Testing: throughput AND positivity both moved favourably — the mirror of last week.**

| Indicator | Anchor period 1 – 7 Nov (6 itemised days) | Previous week 25 – 31 Oct | Direction |
|---|---|---|---|
| **National samples analysed per day** | **460.7** (2 764 over 6 d) | 444.9 | **better, +3.5 %** |
| **National test positivity** | **379/2 764 = 13.71 %** | 16.06 % | **better, −2.35 pts** |
| Test positivity, Ituri | 11.4 % (3 Nov), 12.2 % (4), 15.1 % (5), 14.3 % (6) | 15.03 % | better |
| Test positivity, Nord-Kivu | 14.5 % (4 Nov), 13.8 % (5), **4.7 %** (6) | 16.96 % | better |
| Test positivity, Haut-Uélé | 16.7 %, 25.0 %, 5.6 %, 13.8 % | 21.82 % | mixed, tiny denominators |

Last run applied the symmetric **−0.015** because both legs reversed, noting that the laboratory signal
had failed to persist in either direction. It reversed back. The standard **+0.015** is applied, by the
same symmetric rule, and the oscillation is recorded in §10.5 rather than used to damp the credit.
The absolute level still matters more than the direction: 13.7 % positivity on ~461 samples/day
against a laboratory capacity WHO puts at **over 5 000 samples/day across 26 laboratories** means the
testing net is nowhere near saturating the infection stream — and Bas-Uélé's Buta laboratory could not
analyse its samples on 3 and 4 November because of **a generator breakdown**.

**(−0.005) The alert cascade was mixed, with contact follow-up the clear loser.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Contact follow-up (INSP, pooled, 5 days)** | 150 874/184 264 = **81.88 %** | 85.34 % | **worse, −3.5 pts** |
| **Alert volume (INSP, pooled, 5 days)** | 18 689 over 5 d = **3 737.8/day** | 3 373.3/day | **better, +10.8 %** |
| **Alert verification (INSP, pooled)** | 18 363/18 689 = **98.26 %** | 98.53 % | flat (92.3 % on 6 Nov alone) |
| **Investigation of validated suspects** | 99.26 % on the narratives; **88.56 %** using the 6 Nov alert table | 92.07 % | contradictory (§1.2 n°3) |
| **Transfer of validated suspects to a CT/CTE** | 1 477/2 448 = 60.33 %; **50.67 % excluding the anomalous 6 Nov** | 49.38 % | flat to better |
| **Nord-Kivu IPC rings opened** | 67/100 = **67.0 %** | 71.4 % | worse |
| **Ituri rings opened** | 78/126 = **61.9 %** | — | low; 16/37 on 1 Nov, 22/22 on 4 Nov |
| **Ituri household decontamination** | 125/160 = **78.1 %** | 86.6 % | worse |

Contact follow-up fell **within provinces as well as in the aggregate** — Ituri 90.8 → 80.2 %,
Nord-Kivu 79.0 → 73.4 %, Haut-Uélé 87.2 → 76.6 %, Tshopo to 46.1–52.0 % — so the denominator shift of
6 November (§1.2 n°4) does not explain it away. WHO's independent weekly reading for 26 October –
1 November is kinder (average follow-up performance 84.3 → 85.4 %, on a workload up 18.4 % to 36 750
contacts/day) and is why the net is only −0.005 rather than larger. WHO also reports
**1 793 of 3 378 investigated suspects (53.1 %) isolated and transferred within 24 hours**, against
54.9 % the previous week and 48.0 % in mid-October, and judges that this *"remains the main weakness
of the alert-management cascade"*.

**(+0.010) The community and post-mortem streams improved on the two signals that matter most here.**

* **The community share of confirmed deaths fell 66.79 % → 64.29 %** — relatively fewer deaths now
  occur outside a treatment centre, i.e. in the stream whose capture probability `s` is 0.74 rather
  than 0.97. WHO's independent reading moves the same way (64.9 % against 64.3 % the week before).
* **Post-mortem-only confirmations fell 34.79 % → 30.87 %** — the lowest in several runs. Fewer
  confirmations are now of people never detected alive, which is the single most direct observable of
  case-finding working.
* **Nord-Kivu's community-alert notification rose 65.95 % → 89.88 %** (441/650, 567/650, 747/650,
  582/650) — the verbatim-repeat data-quality flag of earlier windows did not recur.
* Against that: **only 11 of Ituri's 28 affected health zones (39.3 %) reported community-engagement
  activity on 5 November**; Ituri's psychosocial coverage is stuck at **15 of 28 (53.6 %)** on every
  day of the window; and Nord-Kivu's community participation collapsed to **346 of 4 750 people
  (7.3 %)** on 5 November from 55.5 % the day before.

**(−0.015) The periphery degraded further, and the failure mode is now armed violence, not only strikes.**

* **A health zone's response has stopped outright.** **Bafwasende (Tshopo) response activities were
  suspended for insecurity on 5 and 6 November**, the house of a community health relay was burned
  down, and the zone's contact-follow-up data are unavailable, leaving Tshopo with the country's
  lowest follow-up rate (46.1 % on 5 Nov, 52.0 % on 6 Nov).
* **A treatment centre was invaded to seize a body.** On 4 November young people from Kabondo *"invaded
  the Meteo Ebola treatment centre to recover by force the body of a confirmed case who had died
  there"*, requiring national police intervention; a further attempt to seize a body followed at
  Bafwasende on 5 November, and work to lift resistance at the **Rekapi II morgue** was still under way
  on 5 November.
* **An armed attack emptied an observation site of high-risk contacts.** During the night of 5–6
  November an **ADF attack in the Baswagha-Madiwe grouping (Beni territory, Nord-Kivu)** caused the
  flight of several patients under observation, *"including the high-risk Ebola contacts"* — exposed
  and possibly infected people leaving follow-up in the province's main transmission focus.
* **Strikes persist in three provinces.** Tshopo's health personnel and public-establishment agents;
  Bas-Uélé's providers at Buta, Ganga and Viadana (no complete safe burial on 3 November, point-of-
  control completeness down to 45–59 %); Haut-Uélé's Magambe point of control at a standstill; Ituri's
  Kasenyi treatment centre not reporting and Mangala's activities disrupted.
* **Bodies escaping ascertainment.** **No body was intercepted anywhere in the country on 1 November**;
  2 of 3 intercepted bodies swabbed or secured on 3 November and **1 of 2 on 4 November**; a body
  repatriated from Bujumbura through Kavimvira (Sud-Kivu) was notified **without any sampling** on
  3 November; **seven bodies unswabbed in Tshopo on 3 November**.
* **Gunfire closed a control point.** Unidentified individuals firing shots *"prevented any health
  control at the Iga Barrière point of control (Nizi)"* on 1 November; **Avakubi (Ituri) remains
  non-functional for insecurity** and **Butuhe (Nord-Kivu) has been closed since 26 September — six
  weeks**.
* **Point-of-entry reporting completeness averaged 83.2 %** over the window (79.5, 86.4, 81.8, 84.1,
  84.1 %), with Bas-Uélé at 45–59 % and Sud-Kivu at 50–56 %; **Nord-Ubangi disappeared from the
  national alert table on 1 and 6 November** and Sud-Ubangi transmitted neither alert nor
  case-management data on 5 November.
* **Two confirmed cases absconded at Bafwasende remained unfound** on 4 and 5 November (ten days and
  counting); Tshopo's 84th confirmed case had been **refusing hospitalisation for eight days**; a
  confirmed frontline worker's family at Bolebole opposed his transfer to the Isiro treatment centre.
* Offsetting: **transfers from points of control improved to 12 of 15 validated live alerts (80 %)**
  against 11 of 25 (44 %) last window; no ninth province; no new health zone entered the cumulative.

**External ascertainment anchors.** A web check on 2026-11-10 found **no newer outbreak-specific
ascertainment estimate**, serosurvey or capture–recapture completeness study; the set is unchanged and
another week older. Their level adjustment (−0.025 for the Africa CDC / INRB / Imperial estimate) is
already inside the 0.525 this run starts from.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc>
  (21 Aug 2026).
* **WHO (Chikwe Ihekweazu), July 2026** — *"at least two to four times the number of cases that we
  have found"*, i.e. 0.25–0.50.
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×"
  the confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
  (retrieved 2026-11-10).
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516
  reported suspected cases; >1 000 not excluded. The method is explicitly a back-calculation from
  reported deaths *"assumed to be more completely captured than cases"* — the same asymmetry this
  forecast estimates directly.
  <https://www.imperial.ac.uk/media/imperial-college/medicine/mrc-gida/Report-ebola-update-20-05-2026.pdf>
  (retrieved 2026-11-10).
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×**
  reported cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally
  symptomatic ones this forecast excludes, §10.9).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 7 November the confirmed count rose roughly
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

→ **p_gap (current case gap) = MC median 0.525 (90 % 0.372–0.681)**, a current-gap case factor of
**1.91×** (1.97× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a
provincial database today and reconciled into the national count next week is **late-reporting
backfill — the other agent's task, not this one** — so a share of the currently-missing stock is
credited back. This single step is what makes the two estimands disjoint. The split by metric
introduced last run is kept, because the evidence remains metric-specific.

**Cases — a small, ordinary credit, unchanged.** `β_cases ~ Beta(1.128, 19.381), mean 0.055, median
0.041 (90 % 0.004–0.153)`.

*Stock–flow calibration.* The window's only case-side reconciliation item is the **+2 Nord-Ubangi cases
added undated on 4 November** (Wapinda 3 → 5), against a missing stock of
`10 920/0.5248 − 10 920 ≈ 9 889` cases ⇒ a mechanical `β ≈ 0.0002`. β is held far above that because
(i) the flow is demonstrably lumpy — the 22 July Ituri/Nord-Kivu database integration moved cases
2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii) end-of-outbreak retrospective review
has recovered cases before in this very outbreak (45 previously unnotified community deaths at
Mongbwalu). The channel stayed open this week (+2 after +3 last week) at the same tiny scale, so the
level is held, not moved.

**Deaths — the structured credit is kept but its recovery rate is cut.** The missing death stock is
split:

```
D_true          = D_pub / q_gap                       (5 323 / 0.7417 → ≈ 7 177 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                (≈ 402 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 452 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(3.338, 1.797), mean 0.65, median 0.67 (90 % 0.30–0.93)` — LOWERED from mean 0.80.**
  This is the one parameter the new evidence speaks to directly, and it is **the exact boundary with
  the late-reporting task**. Last run set 0.80 on the ground that the 314 *"were already published
  once"* and were *"carried by Africa CDC's brief of 1 November 2026"*. Since then: **eight further
  reporting days passed with no re-absorption** into either the provincial or the national cumulative;
  **WHO's external situation report 24, the authoritative weekly aggregator, publishes the
  unharmonised 5 126**; and INSP's own n°171 acknowledges the exercise in prose while publishing the
  unadjusted table. A bucket that two of three aggregators decline to carry after eight days is less
  likely to be *ever* published, which moves it out of "pending" (the other task) and into "never
  reported" (this one). It is not cut further because end-of-outbreak retrospective reconciliation is
  a real channel in DRC Ebola responses and the exercise covered 97 % of Ituri's health zones.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the
  ordinary low rate.

This yields an **effective death backfill credit of median 0.154 (90 % 0.019–0.320)**, against 0.163
last run. The script prints the end points: with **no credit at all for the harmonised deaths**
(`r_g` = 0) the death factor is **1.34×**; with **full recovery** (`r_g` = 1) it is **1.25×**.

**Why the asymmetry is justified.** The harmonisation added **no cases** (Ituri's case count moved
7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side is
therefore purely inferential — it raises the estimated true death total and hence, at a fixed true CFR,
the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.552      (p_gap 0.525 + β_cases credit)
q_DRC  MC median 0.784      (q_gap 0.742 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.552** (0.433–0.670) | 0.400–0.703 | **1.81×** (1.49–2.31 / 1.42–2.50) |
| **deaths** | **0.784** (0.663–0.870) | 0.624–0.889 | **1.28×** (1.15–1.51 / 1.12–1.60) |

Equivalently `underreporting_rate` medians **0.448** (cases, 80 % 0.330–0.567) and **0.216** (deaths,
80 % 0.130–0.337).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **19 795** (90 % 15 540–27 270) ⇒ ≈ **8 875 cases never captured**;
true deaths ≈ **6 793** (90 % 5 990–8 530) ⇒ ≈ **1 470 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **34.9 %** (MC median, 90 % 26.0–43.7 %),
close to the benchmark 32.8 % × 1.10 = 36.1 % by construction of the identity (the small shortfall is
the asymmetric backfill credit, which adds relatively more to the death numerator than to the case
one) — while the *observed* confirmed CFR of 48.7 % is fully explained by ~45 % of cases and ~22 % of
deaths never being captured. The implied true-case total sits above the 10 000–15 000 range Africa
CDC's INRB/Imperial modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this
estimate is more optimistic than that model's *rate* but consistent with its *level* having grown with
the confirmed count (5 105 → 10 920 confirmed over eleven weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.42× better than cases** (was 1.41×)
because the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial
with a post-mortem swab — that operates even when the person never sought care. Over the anchor period
Nord-Kivu swabbed 70 of the 72 bodies it alerted on 1 November and 192 of 253 published alerts overall;
Ituri swabbed 248 of 380 published alerts and **75 of the 84 bodies (89.3 %) it reported actually
reaching** on the one day that publishes that denominator; Haut-Uélé 11 of 16. WHO independently
records national safe-burial completion at **1 060 of 1 216 requests (87.2 %)** over 26 October –
1 November, on a request volume that rose from 151/day in September to 187/day in October. A corpse in
a monitored health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **contact follow-up ran at 81.9 % against a 95 % threshold** and fell within every
burden province; WHO records only **53.1 % of investigated suspects isolated and transferred within 24
hours**, calling it *"the main weakness of the alert-management cascade"*; national test positivity was
13.7 % on ~461 samples/day against a capacity of >5 000; Bas-Uélé isolated 36–51 suspects in ordinary
health facilities for want of a treatment centre still under construction; two confirmed cases were
absconded for ten days; a confirmed case refused hospitalisation for eight days; an armed attack
emptied a high-risk-contact observation site; and — most directly — **30.9 % of the period's
confirmations were of people confirmed only after they had died**. Mild and moderate illness is
invisible to that funnel. Independently, CDC's MMWR records that only **15–20 % of newly confirmed
cases had been previously identified as contacts**.

The ratio is essentially unchanged at 1.42× because this week's two largest moves pull the same way:
`s` improved (helping deaths directly and cases only through the identity) while `r_g` fell (hurting
deaths only), and the funnel improved slightly (helping cases only).

---

## 9. What changed since the 2026-11-03 prior, and why

| Item | 2026-11-03 | 2026-11-10 | Why |
|---|---|---|---|
| Anchor | 2026-10-31, 10 467 / 5 103, crude CFR 48.753 % | **2026-11-07, 10 920 / 5 323, crude CFR 48.745 %** | the series advanced seven days; **the crude CFR fell for the first time in weeks** |
| Data repairs | 10-07, 10-08 blanks + a 10-30 deaths gap repaired by hand | **10-30 is now filled in the CSV at 5 058** — exactly the unharmonised value the prior reconstructed; only 10-07/10-08 remain, now derived from the itemised flows | the data build adopted the unharmonised track, and the **metadata records it explicitly** (`github 5058 vs parser 5372 → github_retained`) |
| New data-quality item | — | **2026-11-02 has no sitrep and no CSV row**; **2026-11-06 carries a 1-case source conflict** (github 10 878 vs parser 10 879) | both asserted in the script; the missing day takes the exact cumulative residual |
| Window reconciliation | deaths exact; cases +3 (Yakoma, undated) | **both flows reconcile EXACTLY** once 2 Nov takes its residual (74 cases, 38 deaths); one undated item, **+2 Nord-Ubangi cases on 4 Nov** | the cleanest window of the recent runs |
| External corroboration | ECDC event page to 28 Oct; **no WHO report 24** | **WHO external situation report 24 exists** and reproduces the CSV's 1 Nov row exactly (10 532 / 5 126) | revision excluded to 1 November, so the ordinary backfill credit stays small |
| **The 29 Oct Ituri harmonisation** | new; +314 deaths, published once, withdrawn, carried by Africa CDC | **eight further days with no re-absorption; WHO publishes the unharmonised 5 126; INSP re-acknowledges the exercise in prose in n°171 while publishing the unadjusted table** | `g` **held**, `r_g` **cut 0.80 → 0.65** — the bucket moves from "pending" to "probably permanent" |
| Incidence | 503 over 7 d = 71.86/d; deaths 37.43/d | **453 over 7 d = 64.71/d (−10.0 %)**; deaths **31.43/d (−16.0 %)** | per-day rates |
| Incremental CFR | 52.1 % (Ituri 54.9, N Kivu 52.6) | **48.6 %** (Ituri **55.0**, N Kivu **44.6**) | **they diverged again**; λ trimmed 1.11 → 1.10 |
| Geography | 67 of 178 HZ, 8 provinces, 246 health areas | **67 of 178 HZ, 8 provinces, 247 health areas** | no new health zone; WHO names Nord-Kivu as the shifting epicentre |
| **ρ (non-CTE share of deaths)** | 0.634 (sd 0.058), **WHO leg stale ×3** | **0.626 (sd 0.052)**, **WHO leg REFRESHED** | INSP's flow fell 66.79 → **64.29 %**; **WHO sitrep 24 gives 155/239 = 64.85 %** for 26 Oct – 1 Nov, replacing the stale 66.96 % and agreeing with INSP to 0.6 pts. sd narrowed on both grounds |
| **`s` (non-CTE death capture)** | 0.688 (0.490–0.858) | **0.735 (0.536–0.897)** | raw 0.7192 → **0.7543**: Ituri 63.3 → **65.3 %** (A) / 69.7 → **74.7 %** (B), Nord-Kivu 75.5 → **75.9 %** (A) / 82.2 → **93.2 %** (B), **Tshopo 8.1 → 30.0 %**. Against: Haut-Uélé 89.7 → 68.8 % (tiny n), Bas-Uélé still stopped |
| Capture–recapture margin | gap 0.1859, margin 0.0311 | **gap 0.1171, margin 0.0192** | **Ituri's swabs/day rose 51.8 → 62.0**, so the capped-bound coverage rose 0.496 → 0.569 against an unchanged demographic ceiling. Same rule, same φ, same cap (B/A 1.47 → **1.65**, still above the ceiling) |
| **`g` (aggregation completeness)** | median 0.932, 90 % [0.920, 1.000] | **median 0.932, 90 % [0.920, 1.000] — held** | same single measurement; Ituri's share of national deaths fell 68.25 → 67.52 %, which offsets nothing material |
| **`r_g` (recovery of the aggregation bucket)** | mean 0.80, median 0.83 (90 % 0.52–0.98) | **mean 0.65, median 0.67 (90 % 0.30–0.93)** | **the single most consequential change this run** — see the harmonisation row |
| κ | 0.974 | **0.975** | computed, not set: a fixed 134.6-death deficit diluted by D 5 103 → 5 323 |
| λ (severity uplift) | 1.11 | **1.10** | Nord-Kivu's incremental CFR **−8 pts**, national incremental CFR −3.5 pts, intra-CTE deaths −13 %/day, crude CFR *fell*. Held to −0.01 because recoveries decelerated 25 % and strikes/insecurity still degrade care |
| Delay-adjusted CFR | 0.49534 | **0.49455** | crude CFR fell and `w0` (= ρ) fell; effective denominator 98.57 %. Upper truncation **held** at 0.62 |
| Case-funnel prior (strand 2) | 0.525 (0.240–0.803 fitted) | **0.530 (0.244–0.807 fitted)** | **+0.015** testing (throughput +3.5 % **and** positivity 16.06 → 13.71 %, the exact mirror of last week); **−0.005** cascade (**contact follow-up 85.3 → 81.9 %** against alert volume +10.8 % and transfers 49.4 → 50.7 %); **+0.010** community (community death share 66.8 → **64.3 %**, post-mortem-only 34.8 → **30.9 %**, NK community alerts 66.0 → **89.9 %**); **−0.015** periphery (**Bafwasende's response stopped for insecurity**, a **treatment centre invaded to seize a body**, an **ADF attack emptied a high-risk-contact observation site**, strikes persisting in three provinces) |
| External anchors | unchanged; nothing newer at 3 Nov | unchanged; a web check on **10 Nov** again found **nothing newer** | they keep the lower tail wide, not the level |
| Backfill credit | β_cases 0.055; death effective median 0.163 | **β_cases 0.055 held; death effective median 0.154** | the cut in `r_g` |
| **cases factor** | 1.87 (90 % 1.46–2.58) | **1.81 (90 % 1.42–2.50)** | current-gap factor 1.97 → **1.91×**: `s` lifts `q_gap` and the CFR identity carries that into `p`; strand 2 +0.005 adds a little; λ −0.01 offsets a little |
| **deaths factor** | 1.32 (90 % 1.15–1.70) | **1.28 (90 % 1.12–1.60)** | current-gap factor 1.42 → **1.35×** on `s` and ρ, of which the smaller backfill credit (`r_g` 0.80 → 0.65) gives back about a third less |
| death:case ascertainment ratio | 1.41× | **1.42×** | `s` helps deaths directly and cases only through the identity; `r_g` hurts deaths only; the funnel helps cases only |

**How the prior compared with what was observed, and what changed as a result.** The 2026-11-03 run
is not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture
line list exists for this outbreak — so it can only be checked against the mechanisms it named. Six of
its calls can be assessed, and five of them resolved:

* It wrote that **"if next week's sitreps re-absorb the 314 into the national cumulative, this run's
  `g` was right and its `r_g` was right; if they never mention it again, `g` should fall back towards
  1"** (§10.1). **Neither branch occurred cleanly.** INSP *did* mention it again — n°171 explicitly
  re-acknowledges the 29 October harmonisation — but did **not** re-absorb it, and WHO's new report 24
  publishes the unharmonised total. The acknowledgment supports `g < 1`, so `g` is held; the
  non-absorption plus WHO's non-adoption is evidence against recovery, so `r_g` is cut 0.80 → 0.65.
  That is the explicit branch the prior asked for, taken on the evidence rather than by default.
* It flagged that **"ρ's WHO term is now three vintages stale and cannot be checked at all"** (§10 and
  §4.1), and widened ρ's sd for that reason. **WHO external situation report 24 resolved it**, giving
  155/239 = 64.85 % for 26 October – 1 November, within 0.6 points of INSP's own flow. The sd is
  narrowed back, 0.058 → 0.052.
* It applied the symmetric **−0.015 testing debit** and warned that the laboratory signal "has now
  failed to persist" in either direction. **It reversed again**: throughput +3.5 % and positivity
  −2.35 points. The symmetric **+0.015** is applied, and the oscillation is now carried as an explicit
  uncertainty (§10.5) rather than as a reason to damp the rule.
* It cut `s` to 0.688 on a burial pillar that "weakened in three of four measured provinces". **The
  pillar recovered in three of four** — Ituri on both branches, Nord-Kivu on branch B, Tshopo from 8 %
  to 30 % — and Ituri's swabs per day rose 20 %. `s` rises to 0.735.
* It said **λ "continues to oscillate within ±0.02 of 1.11 and should be read as stable"**. It did:
  1.11 → 1.10, on a genuine divergence of the two burden provinces.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot
  support. **Still true** — the CSV's `national_cumulative_suspected_cases` column remains blank from
  2026-08-09 (last value 1 282 on 2026-08-08) and WHO still publishes no suspected-case series. This
  is the one signal the task names that I cannot quantify at all.

Net direction of travel: **both sides improved modestly, and for the first time in several runs the
movement is driven by the death-capture machinery working better rather than by a measurement
artefact. Ituri and Nord-Kivu swabbed more bodies per published alert and more bodies per day, the
community share of deaths and the post-mortem-only share of confirmations both fell, and WHO's
refreshed independent reading of the death location agrees with INSP's. Against that, the epicentre's
29 October aggregation gap has still not closed, so more of it is now booked as permanent loss rather
than pending reconciliation; contact follow-up fell in every burden province; and the periphery's
failure mode has escalated from industrial action to armed interference with the response itself.**

---

## 10. Main uncertainties

1. **`r_g` is now the dominant judgement on the death side, and it is a judgement, not a measurement.**
   0.65 rests on eight days of non-absorption and on WHO's non-adoption, against the fact that the 314
   were published once and are carried by Africa CDC. With `r_g` = 0 the death factor is **1.34×**;
   with `r_g` = 1 it is **1.25×**. **This parameter is the exact boundary with the late-reporting
   task: if that task finds the 314 pending reconciliation, `r_g` should go back up; if a future sitrep
   absorbs them, this run's cut was wrong and both `g` and `r_g` resolve at once.**
2. **λ remains the single most influential assumption on the case side.** The script prints the
   sensitivity: at λ = 1.00 the case factor is **1.89**, at 1.10 it is **1.81**, at 1.25 it is
   **1.66**. If BDBV in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's 2012
   Isiro 54.8 %), `p/q → 1` and case underreporting collapses towards the death figure. There is a
   live tension: the harmonisation implies a confirmed CFR of 51.6 %, which a reader could take as
   evidence for a higher λ. This forecast deliberately routes it through `g` instead, on the ground
   that it is a recording failure among already-confirmed cases, not a lethality measurement.
3. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases
   is the closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
4. **`s` moved up on a shorter and less complete measurement window.** Burial-pillar data exist for
   four Ituri days, three Nord-Kivu days (5 November publishes swabs with no denominator), three
   Haut-Uélé days and three Tshopo days, and **none at all for 6–7 November**. Nord-Kivu's branch B
   (93.2 %) is the single most favourable input and is the branch known to be biased up; its branch A
   is 75.9 %. The script prints branch A alone (death factor **1.35×**) and branch B alone (**1.21×**),
   the no-margin case (**1.26×**) and the uncapped bound (**1.31×**). The published 1.28× sits mid-range.
5. **The testing signal has now oscillated in five consecutive runs** (+, −, +, −, +) and the
   symmetric ±0.015 rule mechanically follows it. If the underlying quantity is a random walk around a
   flat level, the rule adds noise to strand 2 without adding information. It is kept because it is
   symmetric and pre-committed, but it should be read as the least informative of the four components.
6. **The contact-follow-up fall is partly a denominator artefact.** The national pool fell from 38 054
   across six provinces to 33 053 across five on 6 November. The within-province falls (Ituri
   90.8 → 80.2, Nord-Kivu 79.0 → 73.4) are real, but WHO's independent weekly reading for 26 October –
   1 November shows follow-up *improving* 84.3 → 85.4 % on a workload up 18.4 %. The two readings cover
   overlapping but different weeks and are not reconciled.
7. **The 6 November report contradicts itself on investigation coverage** (narrative 100 %, table 262
   uninvestigated) and on transfers (493 of 506 = 97.4 %, against ~50 % on every other day). Both
   readings are printed; the cascade adjustment uses the conservative one.
8. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 657 of 10 920 (24.33 %) are
   neither dead nor recovered in the series, and the resolved-outcome CFR is 64.42 %. The delay
   adjustment corrects only the right-censoring of deaths. **Recoveries decelerated 25 % this week**
   (22.0 → 16.6/day) while deaths fell 16 %, so the unresolved pool is growing. The harmonisation shows
   this pool really does contain unrecorded deaths. Carried as a wider upper truncation on CFR_adj
   (0.62) and through `g`, not in CFR_adj's centre.
9. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
   infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
   Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
   Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
   total caseload. **No BDBV serosurvey exists for the present outbreak** (a web check on 10 November
   confirmed this again), so it is not assessable and is deliberately excluded from the estimand. It is
   also why ECDC's 3.0–10.2× *infection* multiplier is not comparable with the case multiplier here.
10. **The three Ituri death-alert streams almost certainly do not satisfy the capture–recapture
    assumptions**, and this week there are three of them, not two: burial pillar 73/115/102,
    community-engagement pillar 79/191/209, national alert table 54/102/—. Stream B (479 over three
    days) still exceeds the whole province's all-cause mortality (350). A proper estimate needs the
    line lists with their overlap, which the repository does not contain and which remains the single
    highest-value missing dataset here.
11. **The failure mode this week is armed interference with the response, not only logistics or
    strikes.** A health zone's response suspended outright for insecurity; a treatment centre invaded
    to seize a body and a second seizure attempted; an ADF attack emptying a site holding high-risk
    contacts; a control point closed by gunfire; two confirmed cases absconded for ten days; a morgue
    whose bodies are not yet accessible. Strikes end; the surveillance they interrupt is lost
    permanently, and bodies removed by force are never swabbed.
12. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate-and-
    improving in Ituri (69.7 % of the caseload; swab/alert 65–75 % depending on denominator, 89 % on
    the body-reached denominator, but psychosocial coverage stuck at 15 of 28 zones and only 11 of 28
    reporting community engagement, Avakubi closed) to good-but-contested in Nord-Kivu (70 of 72 bodies
    swabbed on 1 November but 47 named postponements, 85–91 % treatment-centre occupancy, a third of
    patients cared for outside a CTE, an observation site emptied by an armed attack); to thin in
    Haut-Uélé (4 of 7 zones reporting, Isiro refusing rings); to essentially unmeasured in Bas-Uélé (no
    complete burial under a strike, no treatment centre, a broken laboratory generator), Tshopo (3 of
    10 bodies swabbed, a strike, a response stopped for insecurity, a treatment centre invaded) and the
    three provinces absent from most tables (Sud-Kivu, Sud-Ubangi and Nord-Ubangi, the last of which
    vanished from the alert table twice this week).
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture, only the bound of §4.4; **no
    suspected-case denominator** — WHO ceased updating suspected cases in June 2026 and the CSV's
    `national_cumulative_suspected_cases` column is blank from 2026-08-09 (last value 1 282 on
    2026-08-08), so "suspected cases never tested" **cannot be quantified at all**, the one signal the
    task names that the permitted evidence simply does not support; no age- or sex-specific
    ascertainment; and no direct measurement of care-seeking behaviour beyond the refusal, absconding,
    strike and attack incidents INSP happens to record.
14. **The external anchors remain the weakest-dated input, and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from May
    and June, and a web check on 10 November found nothing newer. A reader who treated any of them as
    current would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound.
    They are used to keep the lower tail wide, not to set the level.
15. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned
    to their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ
    slightly from any third target. The effect is to make the upper tails of the reporting rates
    marginally more generous than intended, i.e. the published factors' *lower* bounds (1.42 cases,
    1.12 deaths) are a touch lower than a three-moment fit would give.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows
  — **pass** (maximum published reporting rate 0.889, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **5.6e-17** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns, byte-identical
  to `forecasts/underreporting/2026-11-03_full.csv`'s header, verified by `diff`); no `horizon` or
  `days_from_anchor` column; `country` = `DRC` on every row; one anchor (`2026-11-07`); rates to 3 dp
  and the factor to 2 dp on every value — **pass** (both precisions asserted in the script).
* Cases and deaths differ by 0.232 in reporting rate (0.552 vs 0.784), justified in §8 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel of which WHO
  says only 53.1 % of investigated suspects are isolated within 24 hours and in which contact
  follow-up ran at 81.9 %, while deaths have a dedicated physical capture route whose national
  completion WHO puts at 87.2 % — and the gap held this week for the reasons given in §8.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and is asserted
  against the national cumulative series in the script before use; every web input carries a URL and
  a retrieval or publication date (§3, §4.4, §5, §6, and the script's header block).
* `forecast_date` = 2026-11-10, the pipeline's current UTC date; only information published at or
  before 2026-11-10 00:35 UTC is used (the newest source is WHO's external situation report 24, with
  data as of 1 November 2026, and INSP sitrep n°177 for the reporting day of 7 November 2026).
