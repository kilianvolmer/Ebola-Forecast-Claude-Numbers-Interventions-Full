# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-11-17  **Information cutoff:** the repository as it stands on 2026-11-17
**Output:** `forecasts/underreporting/2026-11-17_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-11-17_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series before it is used, prints the
sensitivities and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261117, 600 000
draws; run with `python3.13`, numpy only — `python3` in this container has no numpy and no scipy is
available anywhere, so the regularised incomplete gamma function is implemented in the script).
Re-running it rewrites a byte-identical CSV.

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that
retrospective reconciliation will still recover. Everything credited back is **pending** (that task);
everything left is the permanent, **never-reported** share estimated here. **This run the boundary
moves further towards "permanent"**: fifteen reporting days have now passed since the 29 October Ituri
harmonisation (+314 deaths) without it being absorbed, and WHO's external situation report 25 is the
*second consecutive* WHO vintage to publish the unharmonised total.

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-11-10_full.csv` (anchor 2026-11-07) and
`reasoning/2026-11-10_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`; nothing is
carried from older reasoning files except where that is stated and the figure is a *previous run's own
published parameter* (the pooled community-death numerator through 7 November, the φ calibration, the
carried-forward capture–recapture gap, strand 2's starting level, the κ deficit, the `a` prior).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-11-14** | **11 376** | **5 568** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-11-14,11376,5568,3083,,,1681,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The file's last row is 2026-11-14 and it carries **both**, so the
anchor is 2026-11-14 for both metrics. The script asserts the raw cells before any repair —
`RAW["2026-11-14"] == ("11376","5568","3083","1681")`, `RAW["2026-11-13"]`, `RAW["2026-11-08"]`, the
previous anchor `RAW["2026-11-07"] == ("10920","5323","2940","1010")`, `RAW["2026-11-06"][0] ==
"10878"`, `RAW["2026-10-30"][1] == "5058"` and `RAW["2026-08-02"][1] == "1707"` — and asserts that no
later row exists and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **5 568 / 11 376 = 48.945 %** (48.745 % at the previous anchor —
  it rose again after one week's fall);
- recovered 3 083 (+143 over seven days = **20.43/day**, against 16.57/day last period, **+23 %**);
- **2 725 of 11 376 confirmed cases (23.95 %) have no recorded outcome** (24.33 % last run);
- resolved-outcome CFR 5 568 / 8 651 = **64.36 %** (64.42 % last run — unchanged for a fifth week);
- suspected cases in isolation 1 681 at the anchor; the column swings 651 → 1 681 inside the window
  and is reporting-completeness-driven, so it is used only qualitatively.

Corroborated to the unit by **INSP situation report n°184** for the reporting day of 14 November
(`spread_summary.json`, entry `DRC`): *"60 new confirmed cases and 36 confirmed deaths — 14 community
deaths confirmed by post-mortem swab and 22 deaths in treatment centres — notified in four of the
eight affected provinces: Ituri (28), Nord-Kivu (25), Haut-Uele (2) and Tshopo (5). Cumulative national
totals reach 11 376 confirmed cases and 5 568 confirmed deaths (case fatality 48.9 %)."*

**Geography at the anchor:** **68 of 178 health zones (38.2 %)** and **248 of 3 104 health areas
(8.0 %)** across eight provinces. **A new health zone entered on 11 November — Watsa (Haut-Uélé)** —
the first since early October; **Kambala (Ituri) recorded its first confirmed case since 30 June** and
Drodro (Ituri) its first since 4 September. Ituri is down to **69.1 % of cumulative confirmed cases**
(69.7 % at the previous anchor), again the lowest reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — exact

| Province | cum. cases | cum. deaths | cum. CFR | source |
|---|---|---|---|---|
| Ituri | 7 858 | 3 715 | 47.28 % | `spread_summary` entry 1, n°184 |
| Nord-Kivu | 2 860 | 1 590 | 55.59 % | entry 8, n°184 (n°184 prints 55.6 %) |
| Haut-Uélé | 523 | 223 | 42.64 % | entry 44, n°184 (prints 42.6 %) |
| Tshopo | 107 | 33 | 30.84 % | entry 46, n°184 (prints 30.8 %) |
| Nord-Ubangi | 10 | 1 | 10.00 % | entry 85, n°180 |
| Bas-Uélé | 13 | 4 | 30.77 % | carried from 9 Oct (no confirmed case since) |
| Sud-Kivu | 3 | 1 | 33.33 % | carried from May |
| Sud-Ubangi | 2 | 1 | 50.00 % | carried from 22 Sep |
| **total** | **11 376** | **5 568** | **48.95 %** | **matches the national cumulative exactly** |

Unlike previous runs, Nord-Kivu is **not** taken as a residual: its own provincial table is published on
every day of the window, and the eight provinces sum exactly to the national cumulative. (The published
Nord-Kivu series implies 2 697 / 1 478 on 7 November, against the 2 699 / 1 480 the previous run
derived as a residual — a 2-case / 2-death difference that sits wholly inside Nord-Kivu and does not
touch the national totals used here. It is recorded, not reconciled away.)

### 1.2 In-repo data corrections and source conflicts

* **2026-10-07 and 2026-10-08** — both case/death cells still blank in the CSV. Repaired from the
  itemised sitrep flows rather than from a transcribed cumulative: n°146 itemises 59 new confirmations
  and 37 confirmed deaths, n°147 itemises 58 and 33, so 8 728 + 59 = **8 787 / 4 242** and then
  **8 845 / 4 275**. The script asserts that this lands exactly on the published 2026-10-09 cell
  (8 845 + 69 = 8 914, 4 275 + 40 = 4 315).
* **2026-10-30 — the series is on the UNHARMONISED track by construction, not by my choice.**
  `DRC_numerical_data_daily_metadata.json` (`github_parser_conflicts`, date 2026-10-30) records
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372", resolution
  "github_retained"`. The script asserts the retained cell.
* **2026-11-06, a documented 1-case source conflict** (`github_value "10878"`, `parser_value "10879"`,
  plus recovered 2 919 vs 2 935), both `github_retained`. It shifts one day's incident count by ±1 and
  nothing else; it is asserted and recorded.
* **No new November conflicts** were added for the anchor window (the conflict list ends at 2026-11-06).
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02 (no sitrep
  n°172 exists). Nine days; the incidence reconstruction of §3 interpolates the cumulative linearly
  across them and the script asserts the exact list.

### 1.3 External corroboration (web, cited)

* **WHO external situation report 25, data as of 7 November 2026** (`spread_summary.json`, entry
  `DRC`): *"An additional 388 confirmed cases and 197 confirmed deaths were reported since external
  situation report 24, bringing cumulative national totals to 10 920 confirmed cases including 5 323
  confirmed deaths (crude case fatality ratio 48.7 %)."* 10 532 + 388 = 10 920 and 5 126 + 197 = 5 323
  — WHO reproduces the CSV's 1 and 7 November rows **exactly, with no revision**, and on the
  **unharmonised** track (see §4.5).
* **ECDC, 8 November 2026 update** — 10 920 confirmed cases including 5 323 deaths; matches the series.
  <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-11-03> (retrieved 2026-11-17).
* **Al Jazeera, 11 November 2026** — *"Ebola cases in DR Congo pass 11 000, with 5 387 deaths"*,
  i.e. 11 042 / 5 387, which is the CSV's **2026-11-09** row to the unit.
  <https://aljazeera.com/news/2026/11/11/ebola-cases-in-dr-congo-pass-11000-with-5387-deaths>
  (retrieved 2026-11-17).

No external source disagrees with the in-repo series this week. **Africa CDC's harmonised 51.6 % CFR
of 1 November remains the only published figure that does**, and it is carried in `g` (§4.5).

---

## 2. Anchor period (8 – 14 November 2026, sitreps n°178 – 184) — all seven days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | positives | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|---|
| 8 Nov | n°178 | 70 | 22 | 9 | 614 | 70 | 10 990 | 5 354 |
| 9 Nov | n°179 | 52 | 19 | 14 | 557 | 52 | 11 042 | 5 387 |
| 10 Nov | n°180 | 72 | 30 | 16 | 603 | 72 | 11 114 | 5 433 |
| 11 Nov | n°181 | 83 | 28 | 10 | 647 | 83 | 11 197 | 5 471 |
| 12 Nov | n°182 | 57 | 19 | 15 | 602 | 57 | 11 254 | 5 505 |
| 13 Nov | n°183 | 62 | 14 | 13 | 485 | 62 | 11 316 | 5 532 |
| 14 Nov | n°184 | 60 | 14 | 22 | 634 | 60 | 11 376 | 5 568 |
| **window (7 d)** | | **456** | **146** | **99** | **4 142** | **456** | | **245** |

**This is the cleanest window of the outbreak so far.** Every itemised flow reconciles **exactly** with
the published cumulative — 456 = 11 376 − 10 920 and 245 = 5 568 − 5 323 — **every reporting day
carries a sitrep** (no residual day), **and the laboratory positives equal the confirmations to the
unit** (456 = 456). All three identities are asserted in the script. There is **no undated
reconciliation item at all** this window (last week there were +2 Nord-Ubangi cases).

* incidence **456/7 = 65.14 cases/day** (64.71 last period, **+0.7 % — flat**); deaths
  **245/7 = 35.00/day** (31.43, **+11.4 %**);
* **incremental CFR 245/456 = 53.73 %** (48.57 % last period, **+5.2 points**) and the crude cumulative
  CFR rose 48.745 → **48.945 %**;
* **intra-CTE confirmed deaths rose 10.83 → 99/7 = 14.14/day (+31 %)**; community deaths rose
  19.50 → **20.86/day (+7 %)**; recoveries rose 16.57 → **20.43/day (+23 %)**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **99/242 = 40.9 %**, against 65/181 = 35.9 % last period — a lethality signal that conditions on
  detection, so it is not contaminated by case ascertainment. This is the main driver of λ (§5);
* **community share of the window's confirmed deaths 146/245 = 59.59 %** (64.29 % last run) — the
  **lowest reading of the outbreak's recent run**, i.e. relatively fewer deaths now occur outside a
  treatment centre;
* **32.02 % of the window's confirmations were community deaths confirmed only post mortem**
  (146/456, against 30.87 % last run) — slightly *worse*, and the two community signals therefore
  disagree in direction;
* provincial increments: **Ituri +244 cases / +121 deaths (incremental CFR 49.59 %)**, **Nord-Kivu
  +163 / +112 (68.71 %)**, Haut-Uélé +37 / +10, Tshopo +11 / +2, Nord-Ubangi +1 / 0. **The two burden
  provinces diverged again, and in the opposite direction from last week** — Ituri fell 55.0 → 49.6 %
  while Nord-Kivu rose 44.6 → 68.7 %;
* death weights over the window, used throughout §4: **Ituri 49.388 %, Nord-Kivu 45.714 %,
  Haut-Uélé 4.082 %, Tshopo 0.816 %**.

**WHO's 21-day comparison (external situation report 25, data as of 7 November)** independently frames
the shift: nationally 1 472 confirmed cases over 18 October – 7 November against 1 388 in the preceding
21 days (+5.5 %); **Ituri 696 against 763 (−8.8 %)** while **Nord-Kivu 671 against 513 (+31.0 %)**,
with Nord-Kivu's confirmed deaths rising 250 → 323 (+28.8 %); 51 of the 67 affected health zones
(76.1 %) reported at least one case in the latest 21 days.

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
external-anchor prior (§6), and a final step credits back the share of the currently-missing stock that
retrospective reconciliation will still recover (§7). Everything is propagated by Monte Carlo.

*Note on the direction of `g`.* Because `p = q_gap × CFR_true/CFR_adj` and `CFR_adj` is computed from
the **published** death count, a national aggregation loss on deaths lowers `p` as well as `q`, by the
same factor. That is correct, not a double count: if the published death count misses 7 % of the deaths
the system already knows about, then for a fixed true-CFR benchmark the implied true case total is 7 %
larger, so the published case count captures 7 % less of it.

**Delay adjustment.** `CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed
cases from the repaired in-repo INSP series (cumulative linearly interpolated across the nine absent
reporting days listed in §1.2) and `F` the CDF of the delay from *case report* to *death report*.
Because a majority of confirmed deaths in this outbreak are community deaths confirmed by
**post-mortem swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days
plus `1 − w0` on a Gamma with mean 6 d (sd 4 d), with `w0` set to ρ (§4.1). **This is the step that
stops deaths that have not yet occurred, or not yet been reported, among recent cases from being read
as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-11-17).

* Crude CFR 5 568/11 376 = 0.48945 → **delay-adjusted CFR = 0.49642** at `w0 = 0.6176, μ = 6 d`
  (0.49455 last run).
* Effective denominator **11 216.3 of 11 376 reported cases (98.60 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.49220** (`w0 = 0.78, μ = 4`) to **0.50354** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.49642, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  23.95 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.36 %. If
  the +314 harmonisation is real, the resolved-outcome CFR is (5 568+314)/(5 568+314+3 083) = **65.6 %**
  and the harmonised cumulative CFR is **51.71 %**. That is carried in `g`, not in CFR_adj's centre.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous
run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 8 Nov | 22/31 = 71.0 % | `spread_summary.json` (n°178) |
| 9 Nov | 19/33 = 57.6 % | n°179 |
| 10 Nov | 30/46 = 65.2 % | n°180 |
| 11 Nov | 28/38 = 73.7 % | n°181 |
| 12 Nov | 19/34 = 55.9 % | n°182 |
| 13 Nov | 14/27 = 51.9 % | n°183 |
| 14 Nov | 14/36 = 38.9 % | n°184 |
| **Pooled flow 8 – 14 Nov** | **146/245 = 59.592 %** (64.286 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 14 Nov** | **2 328/3 628 = 64.168 %** (2 182/3 383 = 64.499 % last run, + 146/245) | arithmetic |
| **WHO, week 1 – 7 Nov (ext. sitrep 25)** | **147/220 = 66.818 %** | `context_summary.json` entry 141 |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

WHO's external situation report 25 states: *"over the seven days of 1–7 November 2026, 220 confirmed
deaths were reported, 16.0 % fewer than the 262 of the preceding seven days, community deaths falling
from 175 to 147 and deaths in treatment facilities from 87 to 73, so that the proportion of deaths
occurring in the community was unchanged at 66.8 %."*

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.64168 × (5 568 − 1 707)) / 5 568 = (945.68 + 2 477.52)/5 568 = 0.61480
```

**ρ is the same documented, fixed blend the seven previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.61480 (cumulative-consistent) + 0.22 × 0.59592 (current flow) + 0.13 × 0.66818 (WHO week)
  = 0.39962 + 0.13110 + 0.08686 = 0.61758  →  0.618
```

→ **ρ ~ N(0.618, 0.058) truncated [0.46, 0.82]**, against 0.626 (sd 0.052) last run. **The sd is
widened back 0.052 → 0.058**, reversing last week's narrowing, for one named reason: the two
independent measurements of the same quantity now **disagree by 7.2 points** (WHO 66.8 % for 1–7 Nov
against INSP's 59.6 % for 8–14 Nov) where last week they agreed to 0.6 points, and INSP's own flow
moved −4.7 points in a single week. The weeks are adjacent, not identical, and are not reconciled.

*Independent corroboration of the sub-category.* Nord-Kivu publishes the share of its patients cared
for **outside** a CTE/CT directly: 155/535 (29.0 %) on 8 Nov, 183/540 (33.9 %) on 12 Nov, 227/554
(41.0 %) on 13 Nov and 153/482 (31.7 %) on 14 Nov — mean ≈ 33.9 %, against 31.8–33.1 % last window, so
slightly worse. Noted, not added to the blend, to avoid double-counting deaths already inside INSP's
daily split.

### 4.2 `a` — capture inside a CTE

Near-complete: those patients are already confirmed inpatients with recorded outcomes. →
**Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**, unchanged across all runs.

### 4.3 `s` — capture probability of a death in the non-CTE stream

(alert raised → burial team reaches the body → post-mortem swab taken → tested.)

**The measurement instrument had to be re-cut this window, because INSP changed its reporting style.**
Previous runs bracketed `s` with two *alert*-denominated branches (alerts as published vs alerts net of
the carry-over the sitreps name as already counted). In this window most days instead publish a
**body-reached** denominator ("59 of 68 bodies were swabbed", "55 bodies being taken care of, six not
swabbed") and almost none carries an "alerts including N postponed" clause. The 2 × 2 design is
therefore re-instrumented but keeps **exactly the same bracketing logic** — one branch biased **down**,
one biased **up** — and each is then averaged death-weighted and pooled-weighted:

* **branch A — swabs ÷ published burial ALERTS.** Biased **down**: an alert postponed and swabbed two
  days later counts once in the numerator and twice in the denominator, and not every alerted body is
  an Ebola-relevant death.
* **branch B — swabs ÷ bodies actually REACHED.** Biased **up**: it conditions on reaching the body, so
  refusals, seizures and non-interventions are excluded from the denominator.

Two repairs, applied **by rule** rather than case by case, both printed by the script:

1. **Alert denominator.** On five of the seven Ituri days, burials ÷ published alerts reproduces the
   published completion percentage exactly (64/77 = 83 %, 82/125 = 66 %, 75/102 = 74 %, 61/79 = 77 %,
   41/65 = 63 %). On 13 and 14 November it does not — 67 burials from a printed "13 alerts", and
   55/73 = 75 % against a printed 59 % — so the denominator is taken as
   `round(burials ÷ published percentage)` = **114** and **93**. The rule is validated on the five
   consistent days before it is used on the two inconsistent ones.
2. **Partial swab sub-counts.** A published swab count below **25 %** of the same day's burial count is
   treated as one pillar's contribution rather than the day's total, and the day is dropped. On every
   clean day swabs run at 80–110 % of burials. This drops **Ituri 10 Nov** (*"75 burials were carried
   out (74 %), allowing the securing and swabbing of 16 bodies"* — 16/75 = 21 %), **Nord-Kivu 9 Nov**
   (*"71 effective burials, including four bodies swabbed"* — 4/71 = 6 %) and **Nord-Kivu 11 Nov**
   (*"72 bodies being taken care of and seven swabbed"* — 7/66 = 11 %). §9 re-includes all three as a
   sensitivity, and it moves the death factor from 1.34 to **1.62**, so the rule matters and is
   declared.

Also excluded: Nord-Kivu's 8/9 November entry, which INSP labels *"on data dating from 5 November"* and
which therefore belongs to the previous window (it reads 56 swabs for 68 alerts = 82.4 %, broadly
corroborating last run's Nord-Kivu level); and Haut-Uélé's 13 November entry, whose text is **verbatim
identical** to 12 November's — a data-quality artefact, not a second observation.

| Province | days used | swabs | alerts (A) | ratio A | bodies reached (B) | ratio B | note |
|---|---|---|---|---|---|---|---|
| **Ituri** | 8, 9, 11, 12, 13, 14 Nov | 300 | 553 | **54.25 %** | 402 | **74.63 %** | same-day burial completion fell to 83, 66, 74, 77, 63, **59, 59 %**; 20 % failures or refusals on both 13 and 14 Nov; swabs/day fell 62.0 → **50.0** |
| **Nord-Kivu** | 13, 14 Nov (A); 10, 12, 13, 14 (B) | 99 / 223 | 127 | **77.95 %** | 248 | **89.92 %** | 13 Nov six bodies secured without a swab at Mabalako, Vuhovi, Manguredjipa; 14 Nov two more; 15–20 alerts postponed per day |
| **Haut-Uélé** | 8, 9, 11, 12 Nov (A); + 14 (B) | 27 / 29 | 35 | **77.14 %** | 32 | **90.63 %** | small denominators; two burials failed for community resistance at Wamba (12 Nov) and one at Isiro (14 Nov) |
| **Tshopo** | 8, 9, 11, 12, 13, 14 Nov | 1 | 37 | **2.70 %** | 37 | **2.70 %** | **total collapse**: 13 failures on 8 Nov for non-execution of the provincial decree, then 0 swabs on every subsequent day; WHO's burial completion for the province fell 96.8 % → **55.3 %** |
| **Bas-Uélé** | — | — | — | — | — | — | no burial by the dedicated teams on 12, 13 or 14 Nov; 22 swabs at Dakwa/Buta are recorded without a usable denominator. Enters only as a qualitative downgrade |

For Tshopo branch B is set equal to branch A and documented: its failures occur **at the body**
(refusals, family resistance, non-execution of the provincial decree), so conditioning on "body
reached" does not help there.

```
death-weighted A = 0.49388×0.54250 + 0.45714×0.77953 + 0.04082×0.77143 + 0.00816×0.02703 = 0.65599
death-weighted B = 0.49388×0.74627 + 0.45714×0.89919 + 0.04082×0.90625 + 0.00816×0.02703 = 0.81684
pooled-weighted A = (300+99+27+1)/(553+127+35+37) = 427/752 = 0.56782
pooled-weighted B = (300+223+29+1)/(402+248+32+37) = 553/719 = 0.76912
s_raw = mean of the four                                            = 0.70244   (prev 0.75426)
```

#### 4.4 Capture–recapture bound — **not re-evaluable this window**

Ituri publishes two partially overlapping death-capture streams, and previous runs used the Chapman
bound at maximal nesting, capped by a demographic ceiling, to put a downward margin on `s` (technique:
Polonsky JA, Böhning D, Keita M, et al., *Novel use of capture-recapture methods to estimate
completeness of contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis
2021;27(12):3063–72, <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>).

**This window the community-engagement pillar published a death count on one day only** — 9 November,
*"335 community alerts were notified, including 43 deaths"* — against the burial pillar's 125 alerts
and 78 swabs the same day. `B = 43 < A = 125`, so the Chapman estimator at maximal nesting collapses to
`N̂ = A = 125`, below the demographic ceiling (Ituri ≈ 5.00 million in 2026 at a DRC crude death rate of
8.5/1 000/yr ⇒ **116.4 all-cause deaths/day**), and the conditioning gap would come out **negative**,
i.e. the bound would *remove* the margin entirely.

**That reading is an artefact, not an improvement.** The community-engagement pillar's own reporting
completeness in Ituri was **8 of 28 health zones (29 %)** on 8 November; a small stream B measures the
pillar's reporting, not the number of distinct deaths. One day of a 29 %-complete stream is not a
usable second capture. So the **conditioning gap is carried forward unchanged from the previous run**
and `s`'s dispersion is widened instead:

```
margin = φ × gap_carried × Ituri death weight = 0.3419 × 0.11707 × 0.49388 = 0.01977
s = 0.70244 − 0.01977 = 0.68267
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs so that the rule
reproduces that run's published flat margin from its own inputs.

→ **`s` ~ Beta(8.853, 4.115), mean 0.683, median 0.692 (90 % 0.462–0.870)**, against 0.735
(0.536–0.897) last run. **The lower tail is widened from 0.198 to 0.220 in absolute terms** for two
named reasons: the capture–recapture bound could not be re-measured at all, and Nord-Kivu's branch A —
45.7 % of the death weight — rests on **two days**.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: with **no margin at all** `s` = 0.702, death factor **1.32×**; on **branch A alone,
death-weighted** `s` = 0.636, **1.41×**; on **branch B alone, death-weighted** `s` = 0.797, **1.22×**;
with the **three dropped partial sub-count days re-included** `s` = 0.566, **1.62×**; **held at last
run's 0.735**, **1.29×**. The published 1.34× sits inside that range.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that
appear in the **published national cumulative**. It is a different loss from `s` (field capture of the
body) and from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation
(+314, from 3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total
to 5 372) remains the only measurement of it.

**What the new window adds — three facts, all pointing the same way.**

1. **Fifteen reporting days (31 Oct – 14 Nov) have now passed with no re-absorption.** Ituri's
   published cumulative runs 3 594 → 3 613 → 3 628 → 3 655 → 3 667 → 3 684 → 3 697 → **3 715**, each
   step exactly the day's itemised deaths off the unharmonised base.
2. **WHO's external situation report 25 again publishes the unharmonised total** (10 920 / 5 323 as of
   7 November), the *second consecutive* WHO vintage to decline the +314. ECDC's 8 November update does
   the same.
3. **INSP has not mentioned the exercise since n°171 (1 November).** A text search of all four
   summary files finds no reference to it in any sitrep n°173–184.

An exercise that one aggregator carried once (Africa CDC, 1 November), that INSP acknowledged in prose
and then dropped, and that two external aggregators decline after sixteen days, is **both** less likely
to have been real **and** less likely ever to be published. The movement is therefore **split across
the two parameters the evidence speaks to**, rather than loaded onto one knob for a second week running:

```
Ituri gap rate            = 314 / 3 750 = 0.08373
Ituri share of national confirmed deaths at the anchor = 3 715 / 5 568 = 0.66721   (0.67518 last run)
1 − g = harm_real × 0.08373 × (0.66721 + e × 0.33279)
```

* **`P_HARM_REAL` = 0.75 — CUT from 0.80.** The probability that the +314 reflects genuinely missing
  deaths rather than a counting error. *For:* a formal reconciliation covering 97 % of Ituri's health
  zones, acknowledged by INSP, carried by Africa CDC. *Against:* INSP reverted the next day and has now
  been silent for a fortnight; WHO and ECDC do not carry it; the originating report's own provincial
  table gave 3 769 where its highlights gave 3 750, a 19-death internal inconsistency. The remaining
  0.25 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 33.28 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9334, 90 % [0.9207, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93020**. End-point sensitivities printed by the script: `g` = 1.000 (harmonisation spurious)
→ case factor **1.75×**, death factor **1.31×**; `g` = 0.9163 (Ituri's rate applied nationally) →
**1.84×** and **1.36×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed
and so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026, *Notes from the Field:
The First 100 Days of Five Ebola Outbreaks*, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>,
retrieved 2026-11-17) independently supports a pre-detection deficit, recording that this outbreak *"had
more cases at detection than the comparison outbreaks did, which can indicate multiple transmission
chains and wide circulation before recognition"*. This is a **fixed** deficit, so it is diluted
arithmetically by the growth of the cumulative:

```
κ = 1 − 134.64 / 5 568 = 1 − 0.02418 = 0.97582
```

→ **κ ~ N(0.976, 0.028) truncated [0.86, 1.0]** (0.975 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies
a **true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.61758 × 0.97) / (0.38242 × 0.68267) = 0.59906 / 0.26107 = 2.29464
q_field  = κ · (a + s·R)/(1 + R) = 0.97582 × (0.97 + 0.68267 × 2.29464)/3.29464
         = 0.97582 × 2.53649/3.29464 = 0.97582 × 0.76989 = 0.75128
q_gap    = g · q_field = 0.93020 × 0.75128 = 0.69884     (MC median 0.7099)
```

→ **q_gap (current death gap) = MC median 0.710 (90 % 0.523–0.842)**, i.e. a current-gap death factor
of **1.41×**, against 0.742 / 1.35× last run. The death side worsened on two of five inputs and
improved on two: `s` **−0.052** (dominant), `g` **+0.003** (from the cut in `P_HARM_REAL` and Ituri's
smaller share), ρ **−0.008** (which shifts weight onto the stronger CTE stream, helping), κ **+0.001**,
`a` unchanged.

---

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark.** Pooled case fatality rate for **Bundibugyo virus = 32.8 %
(95 % CI 25.8–40.2)**, meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all species pooled
60.6 %; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). *Source:* Izudi J, Bajunirwe F, *Case fatality rate
for Ebola disease, 1976–2022: a meta-analysis of global data*, J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Sampled as **N(0.328, 0.0367)**
from its 95 % CI.

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, CFR 54.8 %; but **ETC-treated
  confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and community-detected *confirmed*
  22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333. The cleanest
  illustration of the mechanism modelled here.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.10 → 1.12**, sampled as
**N(1.12, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 48.9 % CFR has
to be explained by missed mild cases, so a **higher λ pushes case underreporting down**.

*Upward (why λ rises by 0.02)*
* **In-facility resolved lethality rose 35.9 % → 40.9 %** (§2). This is the cleanest lethality signal
  available, because it conditions on the patient having been detected and admitted: it cannot be
  manufactured by missing mild cases in the community.
* **Intra-CTE confirmed deaths rose 31 %/day** (10.83 → 14.14) on a comparable census.
* **National incremental CFR rose 5.2 points** (48.57 → 53.73 %) and the crude cumulative CFR rose for
  the first time in two weeks; **Nord-Kivu's incremental CFR jumped 44.6 → 68.7 %** and its cumulative
  CFR rose 54.8 → 55.6 %, while WHO records its confirmed deaths up 28.8 % over 21 days.

*Downward (why the rise is only +0.02)*
* **Recoveries also accelerated 23 %** (16.57 → 20.43/day), so part of the intra-CTE death rise is a
  larger resolved cohort rather than higher lethality; the **resolved-outcome CFR is flat at 64.4 %**
  for a fifth week.
* **Ituri's incremental CFR fell 5.4 points** (55.0 → 49.6 %); the burden provinces diverged, so the
  detection-signal discount applies in both directions.
* Care quality degraded, which raises *observed* lethality without implying higher intrinsic severity:
  the Kasenyi treatment centre's providers struck over non-payment on 8–13 November; a third of
  Nord-Kivu's patients are cared for outside a CTE/CT; Bas-Uélé still isolates 33 suspects in ordinary
  health establishments with **no nutritional support** and no standard treatment centre; an escaped
  Rungu patient was recovered on 14 November into *"a treatment centre that does not meet the standards"*.
* **The harmonisation implies a higher confirmed CFR** (51.7 % rather than 48.9 %). That is routed
  through `g` — it is a statement about death *ascertainment*, not lethality — and deliberately not
  also pushed into λ. §10.2 carries the tension.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 → 1.10 → **1.12**. It continues to
oscillate within ±0.02 of 1.11 and should be read as stable, not trending.

→ **CFR_true = 0.328 × 1.12 = 0.36736** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36736/0.49642 = 0.74002**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be
better ascertained than deaths here.

→ **p_cfr = q_gap × p/q**, MC median **0.517** (0.533 last run).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(4.008, 3.554), mean 0.530, median 0.533 (90 % 0.244–0.806) — HELD**, as the exact net of four
named movements. The 5th percentile is held at 0.245 so that the absolute lower tail stays at last
run's width (0.285).

```
strand 2 = 0.530  +0.015 (testing)  ±0.000 (cascade)  +0.005 (community)  −0.020 (periphery)
         = 0.530
```

**(+0.015) Testing: both legs favourable for the second run running — and by the largest margin yet.**

| Indicator | Anchor period 8 – 14 Nov (7 days) | Previous week 1 – 7 Nov | Direction |
|---|---|---|---|
| **National samples analysed per day** | **591.7** (4 142 over 7 d) | 460.7 | **better, +28.4 %** |
| **National test positivity** | **456/4 142 = 11.01 %** | 13.71 % | **better, −2.70 pts** |
| Daily positivity | 11.4, 9.3, 11.9, 12.8, 9.5, 12.8, 9.5 % | 13.7–16.7 % | consistently lower |

The standard symmetric **+0.015** is applied. The absolute level still matters more than the direction:
11.0 % positivity on ~592 samples/day against a laboratory capacity WHO puts at **over 5 000
samples/day across 26 laboratories** means the testing net is nowhere near saturating the infection
stream. Caveats recorded and not credited: the 12–14 November totals cover *"only the laboratories that
transmitted their data"*; Nord-Ubangi's Yakoma laboratory was non-operational with **51 pending samples
blocked and no sample taken at all in the province on 14 November**; Tshopo's Kisangani laboratory ran
a stock-out of buffer reagent and near stock-out of generator diesel; Bas-Uélé sent no sample to Isiro
on 14 November. Against that, Ituri's 15 laboratories all functioned (100 %) on 12 November with three
further proximity laboratories planned.

**(±0.000) The alert cascade split cleanly in two: alert handling improved, ring activation collapsed.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Contact follow-up (INSP, pooled, 7 days)** | 200 644/244 543 = **82.05 %** | 81.88 % | flat |
| **Alert volume (INSP, pooled, 5 days)** | 19 468 over 5 d = **3 893.6/day** | 3 737.8/day | better, +4.2 % |
| **Alert verification (INSP, pooled)** | 19 443/19 468 = **99.87 %** | 98.26 % | better |
| **Investigation of validated suspects** | 2 439/2 443 = **99.84 %**, internally consistent | 88.6–99.3 %, contradictory | better |
| **Transfer of validated suspects to a CT/CTE** | 1 232/2 443 = **50.43 %** | ~50.7 % | flat |
| **Ituri IPC rings opened (pooled)** | 184/233 = **79.0 %** | 61.9 % | better |
| **Nord-Kivu IPC rings opened (pooled)** | 47/126 = **37.3 %** | 67.0 % | **much worse** |
| **Nord-Kivu household decontamination** | 16.7–42.9 %, *no kits* | 70.9 % (WHO week) | **much worse** |

The alert-handling legs — which bear directly on *case* ascertainment — all improved or held. Ring
opening and household decontamination, which bear mainly on *future* transmission but also on how many
contacts around a case ever get listed, collapsed in the province WHO now calls the shifting epicentre:
Nord-Kivu opened 2 of 17 rings on 10 November, 12 of 31 on 12 November, 7 of 21 on 13 November and 8 of
30 on 14 November. WHO's independent weekly reading for 1–7 November confirms the follow-up level is
genuinely low and was still falling at the end of that week — average follow-up performance
**85.3 % → 80.6 %**, on a workload of 35 673 contacts/day (+3.6 %), with daily readings of 75.4 % on
6 November and **69.8 % on 7 November, the lowest since mid-October**, Tshopo at 58.2 % and Nord-Kivu at
75.8 %. The current window's 82.05 % is a partial recovery from that trough, not a gain on the prior
level. Net: **zero**.

**(+0.005) The community stream improved on the signal that matters most, and worsened on the second.**

* **The community share of confirmed deaths fell 64.29 % → 59.59 %** — the lowest of the recent run.
  Relatively fewer deaths now occur in the stream whose capture probability `s` is 0.68 rather than 0.97.
* Against: **post-mortem-only confirmations rose 30.87 % → 32.02 %** — slightly more confirmations are
  of people never detected alive, the most direct observable of case-finding *failing*.
* Also against: **Ituri's risk-communication reporting completeness was 8 of 28 health zones (29 %)** on
  8 November, with *"demotivation of the actors on the Nizi axis"*; Nord-Kivu's community reporting
  mechanism is known in **5 of 34 health zones (14.7 %)** and Tshopo's complaints mechanism is installed
  in **7.4 %** of affected health areas; Tshopo's dominant community feedback is *"Ebola is a business",
  "Ebola does not exist", "Ebola is political"*, with a call at Bafwasende to set fire to the general
  referral hospital.
* Partly offsetting: resistances were actively broken — three in Tshopo on 12 November (a sampling, a
  transfer and a swab), three of four on 13 November, and a *"fierce resistance"* around a suspected
  case in Haut-Uélé's Tely health area on 10 November.

Because the two quantitative community signals point in opposite directions, **half the usual credit**
(+0.005 rather than +0.010) is applied.

**(−0.020) The periphery degraded further, and this time the epicentre's own death-capture went with it.**

* **Tshopo's burial pillar failed completely.** One swab in 37 published alerts across six days
  (13 failures on 8 November for *"non-execution of the provincial decree"*, then zero swabs on 9, 11,
  12, 13 and 14 November). WHO's burial completion for the province fell **96.8 % → 55.3 %**. Every one
  of those deaths escapes laboratory ascertainment permanently.
* **Body interception at the crossings collapsed to zero.** None of the four bodies intercepted at
  Ituri's points of control on 12 November was swabbed or secured (0 %); neither of the two on
  13 November; none of the three on 14 November, nor the one in Sud-Kivu. On 12 November a body being
  taken from Mongbwalu to Bunia **crossed the Mudzi Bala barrier without any control while the crowd
  threatened the providers**. On 13 and 14 November **no suspected case detected at any crossing in any
  province was transferred** to a transit or treatment centre (0 % everywhere).
* **Armed violence removed exposed people from surveillance.** On 8 November INSP reports ADF activity
  at Mabalako where **44 bodies were counted**, an attempt to set fire to the Beni Ebola treatment
  centre, and an emergency meeting on the ADF massacres at Aloya *"which caused suspects and contacts
  to be lost to follow-up"*.
* **A health zone's response stayed suspended.** Bafwasende (Tshopo) on 8 and 9 November for
  insecurity; persistent insecurity and threats against response teams at Bafwasende, Kabondo and
  Mangobo through 13 November.
* **Strikes persisted in four provinces** over unpaid salaries — Nord-Kivu three months in arrears,
  September salaries unpaid in Ituri and Haut-Uélé; the Kasenyi treatment centre's providers on strike
  8–13 November; three Ituri crossings (Base Yedi, Pont Shari, Bavamazuwa 2) on strike; Tchomia's IPC
  activities disrupted throughout.
* **Closures continued:** Avakubi (Ituri/Nia-Nia) non-functional for insecurity on 9–13 November;
  **Butuhe (Nord-Kivu) closed for about seven weeks** since the September security incident in which a
  provider was killed; state-service pressure at Haut-Uélé's PK6 let travellers through unscreened.
* **Geographic re-expansion.** A new health zone entered (**Watsa**, 11 November), Kambala re-ignited
  after 4½ months and Drodro after two months — new ground where ascertainment starts from zero.
* **Internal inconsistency re-appeared:** on 14 November Ituri's narrative reports 23 living alerts and
  14 bodies at its crossings while the indicator table records 5 and 3 for the same province and day.
* Offsetting: the four Viadana (Bas-Uélé) points of control **officially resumed on 13 November** after
  talks; Tshopo trained three mobile burial teams (46 providers); the Red Cross supplied tricycles and
  motorcycles to Haut-Uélé's burial teams.

**External ascertainment anchors.** Web checks on 2026-11-17 again found **no newer outbreak-specific
ascertainment estimate**, serosurvey or capture–recapture completeness study; the set is unchanged and
another week older. Their level adjustment (−0.025 for the Africa CDC / INRB / Imperial estimate) is
already inside the 0.530 this run starts from.

* **Africa CDC, 20–22 August 2026**, reporting modelling with the DRC's **INRB and Imperial College
  London**: *"only 30 to 40 percent of cases currently being detected"*, true cases *"could already
  exceed 10 000 and may be as high as 15 000"* against 5 105 confirmed that day — a stated detection
  fraction of **0.30–0.40**, count-implied 0.34–0.51.
  <https://www.thestar.com.my/news/world/2026/08/21/dr-congo-ebola-outbreak-may-be-3-times-larger-than-official-count-africa-cdc> (21 Aug 2026).
* **WHO (Chikwe Ihekweazu), 12 July 2026** — *"anywhere between two to four times the number of cases
  that we're finding is probably the true scale of the outbreak"*, i.e. 0.25–0.50; same report,
  *"between 70 and 80 per cent of new cases today are still coming from outside of contact lists in the
  Bunia area"*. <https://www.arabnews.com/node/2650427/world> (retrieved 2026-11-17).
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×"
  the confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
  (retrieved 2026-11-17).
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516
  reported suspected cases; >1 000 not excluded. The method is explicitly a back-calculation from
  reported deaths *"assumed to be more completely captured than cases"* — the same asymmetry this
  forecast estimates directly.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>
  (retrieved 2026-11-17).
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×**
  reported cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally
  symptomatic ones this forecast excludes, §10.9).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 14 November the confirmed count rose roughly
hundredfold and the laboratory network reached 26 sites.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**, so *"most cases are occurring outside known transmission chains"*.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **CDC MMWR 75(37), 24 September 2026** — first-100-day comparison across five Ebola outbreaks; notes
  this outbreak had **more cases at detection** than the comparators, indicating wide circulation before
  recognition, and that the 2026 figures count **confirmed cases only** while the comparators include
  probable and suspected, so cross-outbreak comparisons understate it.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak, *"the
  actual incidence is substantially greater than reported count"*; R₀ moves 3.26 → 8.90 depending only
  on whether suspected cases are counted. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified 99 % of
  case-patients with any contacts but only **48–49 %** of case-patients with infected contacts.
* **Gignoux E, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014 capture–recapture: reporting
  ≈ **0.26 (0.20–0.37)**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  community burials: 0.27–0.68 in October 2014 rising to **≥ 0.83 by 30 March 2015**.
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

→ **p_gap (current case gap) = MC median 0.512 (90 % 0.358–0.672)**, a current-gap case factor of
**1.95×** (1.91× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a
provincial database today and reconciled into the national count next week is **late-reporting
backfill — the other agent's task, not this one** — so a share of the currently-missing stock is
credited back. This single step is what makes the two estimands disjoint.

**Cases — a small, ordinary credit, held.** `β_cases ~ Beta(1.128, 19.381), mean 0.055, median 0.041
(90 % 0.004–0.154)`.

*Stock–flow calibration.* **This window has no case-side reconciliation item at all** — every itemised
flow reconciles exactly, and even the laboratory positives match the confirmations to the unit —
against a missing stock of `11 376/0.5124 − 11 376 ≈ 10 822` cases, so the mechanical β is **0**. β is
held far above that because (i) the flow is demonstrably lumpy — the 22 July Ituri/Nord-Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii)
end-of-outbreak retrospective review has recovered cases before in this very outbreak (45 previously
unnotified community deaths at Mongbwalu). The level is held, not moved, and the zero observation is
recorded as an argument for cutting it next week if it recurs.

**Deaths — the structured credit is kept but its recovery rate is cut again.** The missing death stock
is split:

```
D_true          = D_pub / q_gap                        (5 568 / 0.7099 → ≈ 7 843 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                 (≈ 397 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 878 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(2.671, 2.186), mean 0.55, median 0.56 (90 % 0.20–0.87)` — LOWERED from mean 0.65.**
  This is **the exact boundary with the late-reporting task**. Since the previous run: **eight further
  reporting days passed with no re-absorption, fifteen in all**; **WHO's external situation report 25,
  the second consecutive WHO vintage, publishes the unharmonised 5 323**; **ECDC's 8 November update
  does the same**; and **INSP has not mentioned the exercise since 1 November**. A bucket that two of
  three aggregators decline to carry after a fortnight, and that the originating agency has gone silent
  on, is less likely to be *ever* published, which moves it out of "pending" (the other task) and into
  "never reported" (this one). It is not cut further because end-of-outbreak retrospective
  reconciliation is a real channel in DRC Ebola responses and the exercise covered 97 % of Ituri's
  health zones.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the
  ordinary low rate.

This yields an **effective death backfill credit of median 0.115 (90 % 0.015–0.266)**, against 0.154
last run. The script prints the end points: with **no credit at all** for the harmonised deaths
(`r_g` = 0) the death factor is **1.40×**; at last run's `r_g` = 0.65 it is **1.34×**; with **full
recovery** (`r_g` = 1) it is **1.31×**.

**Why the asymmetry is justified.** The harmonisation added **no cases** (Ituri's case count moved
7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side is
therefore purely inferential — it raises the estimated true death total and hence, at a fixed true CFR,
the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.540      (p_gap 0.512 + β_cases credit)
q_DRC  MC median 0.747      (q_gap 0.710 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.540** (0.420–0.661) | 0.386–0.694 | **1.85×** (1.51–2.38 / 1.44–2.59) |
| **deaths** | **0.747** (0.608–0.848) | 0.563–0.870 | **1.34×** (1.18–1.64 / 1.15–1.78) |

Equivalently `underreporting_rate` medians **0.460** (cases, 80 % 0.339–0.580) and **0.253** (deaths,
80 % 0.152–0.392).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **21 070** (90 % 16 380–29 440) ⇒ ≈ **9 690 cases never captured**;
true deaths ≈ **7 460** (90 % 6 400–9 900) ⇒ ≈ **1 890 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **36.2 %** (MC median, 90 % 26.9–45.5 %),
close to the benchmark 32.8 % × 1.12 = 36.7 % by construction of the identity (the small shortfall is
the asymmetric backfill credit, which adds relatively more to the death numerator than to the case one)
— while the *observed* confirmed CFR of 48.9 % is fully explained by ~46 % of cases and ~25 % of deaths
never being captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's
INRB/Imperial modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is
more optimistic than that model's *rate* but consistent with its *level* having grown with the
confirmed count (5 105 → 11 376 confirmed over twelve weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.38× better than cases** (was 1.42×) because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the anchor period Ituri
swabbed 300 of the 402 bodies its teams actually reached (74.6 %), Nord-Kivu 223 of 248 (89.9 %) and
Haut-Uélé 29 of 32 (90.6 %); WHO independently records safe-burial completion over 30 October –
5 November at 625/679 in Ituri (92.0 %) and 460/566 in Nord-Kivu (81.3 %). A corpse that a burial team
reaches in a monitored health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 50.4 % of validated suspected cases were transferred** to a transit or treatment
centre; contact follow-up ran at **82.1 % against a 95 % operational threshold** and WHO's own weekly
reading for the preceding week was **80.6 %, falling to 69.8 % on 7 November**; national test
positivity was 11.0 % on ~592 samples/day against a capacity of >5 000; Nord-Kivu opened **37.3 % of
the IPC rings** around its confirmed cases and decontaminated 17–43 % of their households, with no
kits; Bas-Uélé isolated 33 suspects in ordinary health facilities for want of a treatment centre still
under construction; **no suspected case detected at any border crossing in any province was transferred
on 13 or 14 November**; an ADF massacre lost suspects and contacts to follow-up at Aloya; and — most
directly — **32.0 % of the period's confirmations were of people confirmed only after they had died**.
Mild and moderate illness is invisible to that funnel. Independently, CDC's MMWR records that only
**15–20 % of newly confirmed cases had been previously identified as contacts**, and WHO that
**70–80 % of new cases come from outside contact lists**.

The ratio narrowed from 1.42× to 1.38× because this week's largest move — the fall in `s` — hits deaths
directly and cases only through the identity, so the death side gave up more than the case side.

---

## 9. What changed since the 2026-11-10 prior, and why

| Item | 2026-11-10 | 2026-11-17 | Why |
|---|---|---|---|
| Anchor | 2026-11-07, 10 920 / 5 323, crude CFR 48.745 % | **2026-11-14, 11 376 / 5 568, crude CFR 48.945 %** | the series advanced seven days; the crude CFR resumed rising |
| Window quality | 6 of 7 days itemised, one residual day, one undated item | **all 7 days itemised; cases, deaths AND laboratory positives all reconcile exactly; no undated item; the eight provinces sum exactly to the national totals** | the cleanest window of the outbreak |
| Data repairs | 10-07/10-08 blanks; 10-30 filled at 5 058; 11-02 row absent | **unchanged — no new November conflicts; 11-02 still absent** | the conflict list in the metadata ends at 11-06 |
| External corroboration | WHO ext. sitrep 24 reproduced the 1 Nov row | **WHO ext. sitrep 25 reproduces the 1 and 7 Nov rows exactly (+388/+197); ECDC 8 Nov and Al Jazeera 11 Nov match the series** | no revision excluded, so the ordinary backfill credit stays small |
| **The 29 Oct Ituri harmonisation** | 8 days' non-absorption; WHO sitrep 24 unharmonised | **15 days' non-absorption; WHO sitrep 25 AND ECDC unharmonised; INSP silent since 1 Nov** | the movement is **split**: `P_HARM_REAL` **0.80 → 0.75** and `r_g` **0.65 → 0.55** |
| Incidence | 453 over 7 d = 64.71/d; deaths 31.43/d | **456 over 7 d = 65.14/d (+0.7 %)**; deaths **35.00/d (+11.4 %)** | per-day rates |
| Incremental CFR | 48.6 % (Ituri 55.0, N Kivu 44.6) | **53.7 %** (Ituri **49.6**, N Kivu **68.7**) | **they diverged in the opposite direction**; λ raised 1.10 → 1.12 |
| Geography | 67 of 178 HZ, 247 health areas | **68 of 178 HZ, 248 health areas — Watsa (Haut-Uélé) entered 11 Nov**; Kambala and Drodro re-ignited | first new health zone in weeks; counted in the periphery debit |
| **ρ (non-CTE share of deaths)** | 0.626 (sd 0.052), WHO leg refreshed and agreeing | **0.618 (sd 0.058)** | INSP's flow fell 64.29 → **59.59 %** while **WHO's new week reads 66.82 %** — they now disagree by 7.2 pts, so the sd is **widened back** |
| **`s` (non-CTE death capture)** | 0.735 (0.536–0.897) | **0.683 (0.462–0.870)** | raw 0.7543 → **0.7024**. Instrument re-cut (branch B is now body-denominated, §4.3) but **branch A is like-for-like and fell 0.6989 → 0.6560**: Ituri 65.3 → **54.3 %**, **Tshopo 30.0 → 2.7 %**; against Nord-Kivu 75.9 → 78.0 % and Haut-Uélé 68.8 → 77.1 %. Lower tail widened 0.198 → **0.220** |
| Capture–recapture margin | gap 0.1171, margin 0.0192 | **gap carried forward, margin 0.0198** | **the bound is not re-evaluable**: stream B published on one day only, from a pillar reporting 8 of 28 Ituri health zones |
| **`g` (aggregation completeness)** | median 0.9322, 90 % [0.9204, 1.000] | **median 0.9334, 90 % [0.9207, 1.000]** | `P_HARM_REAL` cut 0.80 → 0.75 and Ituri's share of national deaths fell 67.52 → 66.72 % |
| **`r_g` (recovery of the aggregation bucket)** | mean 0.65, median 0.67 (90 % 0.30–0.93) | **mean 0.55, median 0.56 (90 % 0.20–0.87)** | the harmonisation row |
| κ | 0.975 | **0.976** | computed, not set: a fixed 134.6-death deficit diluted by D 5 323 → 5 568 |
| λ (severity uplift) | 1.10 | **1.12** | **in-facility resolved lethality 35.9 → 40.9 %** (conditions on detection), intra-CTE deaths +31 %/day, national incremental CFR +5.2 pts, Nord-Kivu +24 pts. Held to +0.02 because recoveries also accelerated 23 % and the resolved-outcome CFR is flat for a fifth week |
| Delay-adjusted CFR | 0.49455 | **0.49642** | crude CFR rose; effective denominator 98.60 %. Upper truncation **held** at 0.62 |
| Case-funnel prior (strand 2) | 0.530 (0.244–0.807) | **0.530 (0.244–0.806) — held** | **+0.015** testing (throughput **+28.4 %** AND positivity 13.71 → **11.01 %**); **0.000** cascade (verification 98.3 → **99.9 %**, investigation **99.8 %**, follow-up flat, transfers flat, **but Nord-Kivu rings 67.0 → 37.3 %**); **+0.005** community (community death share 64.3 → **59.6 %** against post-mortem-only 30.9 → **32.0 %**); **−0.020** periphery (**Tshopo 1 swab in 37 alerts**, **0 % of intercepted bodies swabbed on 12–14 Nov**, **0 % crossing transfers on 13–14 Nov**, ADF massacres losing contacts, a new health zone) |
| External anchors | nothing newer at 10 Nov | nothing newer at **17 Nov** (searches re-run) | they keep the lower tail wide, not the level |
| Backfill credit | β_cases 0.055; death effective median 0.163→0.154 | **β_cases 0.055 held; death effective median 0.115** | the cut in `r_g`; β held although the window's mechanical β is **0** |
| **cases factor** | 1.81 (90 % 1.42–2.50) | **1.85 (90 % 1.44–2.59)** | current-gap factor 1.91 → **1.95×**: `s` drags `q_gap` down and the identity carries that into `p`; λ +0.02 and the held funnel offset part of it |
| **deaths factor** | 1.28 (90 % 1.12–1.60) | **1.34 (90 % 1.15–1.78)** | current-gap factor 1.35 → **1.41×** on `s`, and the smaller backfill credit gives back a quarter less |
| death:case ascertainment ratio | 1.42× | **1.38×** | `s` hurts deaths directly and cases only through the identity |

**How the prior compared with what was observed, and what changed as a result.** The 2026-11-10 run is
not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture line
list exists for this outbreak — so it can only be checked against the mechanisms it named. Six of its
calls can be assessed:

* It wrote that `r_g` *"is the exact boundary with the late-reporting task: if a future sitrep absorbs
  them, this run's cut was wrong and both `g` and `r_g` resolve at once"* (§10.1). **No sitrep absorbed
  them**, WHO declined the +314 for a second consecutive vintage and INSP has been silent for a
  fortnight. That is the branch the prior named, and it is taken on the evidence: `r_g` 0.65 → 0.55.
  The prior put *all* of the previous week's movement on `r_g`; this run **splits** it, cutting
  `P_HARM_REAL` to 0.75 as well, because prolonged silence is evidence for the "it was a counting
  error" reading too, and loading one knob twice would overstate the certainty.
* It **narrowed ρ's sd** 0.058 → 0.052 on the ground that WHO's refreshed reading agreed with INSP's
  flow to 0.6 points. **That narrowing did not survive one week**: WHO's new week reads 66.8 % against
  INSP's 59.6 %, a 7.2-point gap. The sd is widened straight back to 0.058. Lesson recorded: a single
  week's agreement between two surveillance streams is not evidence of a stable measurement.
* It applied the symmetric **+0.015 testing credit** and warned (§10.5) that the signal had oscillated
  in five consecutive runs and might be a random walk around a flat level. **This week it persisted in
  the same direction for the first time**, and by the largest margin yet (+28.4 % throughput, −2.70
  points positivity). The rule is applied again and the "random-walk" worry is partly relieved — but
  the absolute positivity level, not its direction, is still what carries the information.
* It raised **`s` to 0.735** because *"the pillar recovered in three of four measured provinces"*.
  **That recovery did not persist.** Ituri's same-day burial completion fell to 59–63 % with 20 %
  failures or refusals, its swabs/day fell 62.0 → 50.0, and Tshopo collapsed from 30 % to 2.7 %. `s`
  falls to 0.683, below the 2026-11-03 level. The prior's own §10.4 flagged that the rise rested on a
  short, incomplete window; it did.
* It said λ *"continues to oscillate within ±0.02 of 1.11 and should be read as stable, not trending"*.
  **It did**: 1.10 → 1.12, still inside the band, this time on an in-facility lethality signal that
  conditions on detection.
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true** — `national_cumulative_suspected_cases` remains blank in the CSV from 2026-08-09 (last
  value 1 282 on 2026-08-08) and WHO publishes no suspected-case series. This is the one signal the task
  names that I cannot quantify at all.

Net direction of travel: **both sides worsened, and for the first time in several runs the movement is
driven by the death-capture machinery working less well rather than by a measurement artefact. The
epicentre's burial teams reached a smaller share of alerted bodies and swabbed fewer bodies per day,
Tshopo's post-mortem ascertainment stopped altogether, body interception at the crossings fell to zero
on three consecutive days, and the 29 October aggregation gap moved further from "pending" towards
"permanent". Against that, the window's own reporting was the cleanest of the outbreak, laboratory
throughput rose 28 % at falling positivity, the alert cascade's handling improved on every measured
leg, and the community share of deaths fell to its lowest level of the recent run.**

---

## 10. Main uncertainties

1. **`s` is the dominant judgement, and this week it rests on a re-cut instrument.** INSP changed what
   it publishes, so branch B is now body-denominated rather than carry-over-netted. Branch A is
   like-for-like across the two runs and fell on its own (0.699 → 0.656 death-weighted), so the
   direction is robust, but the *level* is not comparable term by term. The script prints branch A alone
   (death factor **1.41×**), branch B alone (**1.22×**), no margin (**1.32×**), the three dropped days
   re-included (**1.62×**) and `s` held at last run's value (**1.29×**). The published 1.34× sits
   mid-range.
2. **The 25 %-of-burials sub-count rule is a judgement that moves the answer materially.** Three days'
   published swab counts (Ituri 10 Nov, Nord-Kivu 9 and 11 Nov) are 6–21 % of the same day's burials
   where every clean day runs 80–110 %. If they are genuine totals rather than one pillar's
   contribution, `s` is 0.566 and the death factor **1.62×**, outside this run's 80 % interval. The rule
   is pre-declared, applied uniformly, and its sensitivity is printed — but it cannot be verified from
   the repository.
3. **The capture–recapture bound could not be evaluated at all this window**, so the margin is carried
   forward rather than measured. A proper estimate needs Ituri's line lists with their overlap, which
   the repository does not contain and which remains the single highest-value missing dataset here.
4. **`r_g` is a judgement, not a measurement**, and it is the exact boundary with the late-reporting
   task. 0.55 rests on fifteen days of non-absorption and on WHO's and ECDC's non-adoption, against the
   fact that the 314 were published once and are carried by Africa CDC. With `r_g` = 0 the death factor
   is **1.40×**; with `r_g` = 1 it is **1.31×**. If the late-reporting task finds the 314 pending
   reconciliation, `r_g` should go back up; if a future sitrep absorbs them, this run's cut was wrong
   and `g` and `r_g` resolve at once.
5. **λ rose on a signal that is new to the rule.** In-facility resolved lethality (intra-CTE deaths ÷
   (intra-CTE deaths + recoveries)) is used here because it conditions on detection, but it is sensitive
   to the *composition* of the resolved cohort and to discharge policy, neither of which is observable
   in the repository. At λ = 1.00 the case factor is **1.95**, at 1.10 **1.84**, at 1.25 **1.71**.
   If BDBV in this setting truly kills ~50–55 % of *all* symptomatic cases (near Kratz's 2012 Isiro
   54.8 %), `p/q → 1` and case underreporting collapses towards the death figure.
6. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
7. **ρ's two independent streams now disagree by 7.2 points** and cover adjacent but different weeks.
   WHO's 1–7 November 66.8 % and INSP's 8–14 November 59.6 % cannot both describe the same underlying
   level unless it moved very fast. The widened sd carries this; it does not resolve it.
8. **The strand-2 cascade adjustment nets two large movements of opposite sign to zero.** Alert handling
   improved on four legs while Nord-Kivu's ring activation halved. If rings matter more for case
   ascertainment than the netting assumes — each unopened ring is a set of contacts never listed — the
   cascade should have been a debit and the case factor would be higher.
9. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 725 of 11 376 (23.95 %) are
   neither dead nor recovered, and the resolved-outcome CFR is 64.36 %. The delay adjustment corrects
   only the right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded
   deaths. Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV serosurvey exists for the present outbreak** (a web check on 17 November
    confirmed this again), so it is not assessable and is deliberately excluded from the estimand. It is
    also why ECDC's 3.0–10.2× *infection* multiplier is not comparable with the case multiplier here.
11. **The failure mode is now armed violence and mass casualty events, not only strikes.** An ADF
    massacre at Mabalako with 44 bodies counted and an attempt to burn the Beni treatment centre; an
    emergency meeting on the Aloya massacres which lost suspects and contacts to follow-up; a body
    forced through a control barrier under crowd threats; a health zone's response suspended; a control
    point closed for seven weeks after a provider was killed. Bodies removed by force are never swabbed,
    and the 44 counted at Mabalako are not in any ascertainment denominator at all.
12. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from
    moderate-but-deteriorating in Ituri (69.1 % of the caseload; 54 % of alerted bodies swabbed, 75 % of
    bodies reached; risk-communication reporting at 8 of 28 zones; Avakubi closed) to good-but-contested
    in Nord-Kivu (90 % of reached bodies swabbed but 37 % of rings opened, a third of patients outside a
    CTE, ADF activity in its main focus); to thin in Haut-Uélé (a new health zone, verbatim-duplicated
    reporting, resistance at Wamba and Isiro); to **essentially zero in Tshopo** (1 swab in 37 alerts, a
    strike, a response stopped for insecurity) and unmeasured in Bas-Uélé (no burials by the dedicated
    teams, no treatment centre) and the three small provinces.
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture; **no suspected-case denominator**
    — the CSV's column is blank from 2026-08-09 and WHO publishes no series, so "suspected cases never
    tested" **cannot be quantified at all**, the one signal the task names that the permitted evidence
    simply does not support; no age- or sex-specific ascertainment; and no direct measurement of
    care-seeking behaviour beyond the refusal, absconding, strike and attack incidents INSP records.
14. **The external anchors are the weakest-dated input and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from May
    and June, and web checks on 17 November found nothing newer. A reader who treated any of them as
    current would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound.
    They are used to keep the lower tail wide, not to set the level.
15. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ slightly
    from any third target. The effect is to make the upper tails of the reporting rates marginally more
    generous than intended, i.e. the published factors' *lower* bounds (1.44 cases, 1.15 deaths) are a
    touch lower than a three-moment fit would give.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.870, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, byte-identical to `forecasts/underreporting/2026-11-10_full.csv`'s header, verified by
  the script and by `diff`); no `horizon` or `days_from_anchor` column; `country` = `DRC` on every row;
  one anchor (`2026-11-14`); rates to 3 dp and the factor to 2 dp on every value — **pass** (both
  precisions asserted in the script).
* Cases and deaths differ by 0.207 in reporting rate (0.540 vs 0.747), justified in §8 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel of which only
  50.4 % of validated suspects reach a treatment centre and in which contact follow-up ran at 82.1 %
  against a 95 % threshold, while deaths have a dedicated physical capture route that swabbed 74.6 %
  (Ituri) to 90.6 % (Haut-Uélé) of the bodies teams actually reached — and the gap narrowed this week
  for the reason given in §8.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* `forecast_date` = 2026-11-17, the pipeline's current UTC date; only information published at or before
  the 2026-11-17 cutoff is used (the newest sources are INSP sitrep n°184 for the reporting day of
  14 November 2026 and WHO external situation report 25 with data as of 7 November 2026).
