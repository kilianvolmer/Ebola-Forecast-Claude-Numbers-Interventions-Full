# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-11-24  **Information cutoff:** the repository as it stands on 2026-11-24
**Output:** `forecasts/underreporting/2026-11-24_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-11-24_underreporting_model.py` — reproduces every number below,
asserts every transcribed figure against the in-repo cumulative series before it is used, prints the
sensitivities and runs the self-check. Deterministic (`numpy` `default_rng` seed 20261124, 600 000
draws; run with `python3.13`, numpy only — `python3` in this container has no numpy and no scipy is
available anywhere, so the regularised incomplete gamma function is implemented in the script).
Re-running it rewrites a byte-identical CSV (md5 verified twice).

**Estimand.** Of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC up to
`anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a confirmed case
or confirmed death — **including reports that arrive after the anchor**.

**Relation to the parallel late-reporting task — explicitly non-overlapping.** Reports that merely
arrive late are *not* underreporting here; they belong to the separate late-reporting / nowcast-delay
estimate. The two estimands are kept disjoint by one explicit step: §7's backfill credit, which takes
the *current* observed gap and credits back the share of the currently-missing stock that
retrospective reconciliation will still recover. Everything credited back is **pending** (that task);
everything left is the permanent, **never-reported** share estimated here. **This run the boundary
moves further towards "permanent" for the third week running**: twenty-one reporting days have now
passed since the 29 October Ituri harmonisation (+314 deaths) without it being absorbed, WHO's external
situation report 27 is the *third consecutive* WHO vintage to publish the unharmonised total, ECDC's
updates of 16 and 17 November do the same, and INSP has not mentioned the exercise in any sitrep since
n°173 (3 November).

This is a present-state nowcast keyed to `anchor_date`. It is **not** a four-week forecast of counts,
regime or spillover; it has no `+1..+4` horizons and no `horizon` / `days_from_anchor` column.

**Prior used.** No `prior_forecasts/` directory is mounted. The in-repo previous run —
`forecasts/underreporting/2026-11-17_full.csv` (anchor 2026-11-14) and
`reasoning/2026-11-17_underreporting-full.md` — is used as a prior and compared against in §9, not
copied. Everything below was re-read from `data/processed/` and `data/*-summaries/`; nothing is carried
from older reasoning files except where that is stated and the figure is a *previous run's own
published parameter* (the pooled community-death numerator through 14 November, the φ calibration, the
previous conditioning gap kept only as a comparator, strand 2's starting level, the κ deficit, `a`).

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-11-20** | **11 762** | **5 775** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-11-20,11762,5775,3240,,,2036,` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports **either**
cumulative confirmed cases or deaths. The file's last row is 2026-11-20 and it carries **both**, so the
anchor is 2026-11-20 for both metrics. The script asserts the raw cells before any repair — every row
of the window (`RAW["2026-11-15"] … RAW["2026-11-20"]`), the previous anchor
`RAW["2026-11-14"] == ("11376","5568","3083","1681")`, the 2 August cell `RAW["2026-08-02"][1] ==
"1707"` used by ρ, the documented 6 November conflict `RAW["2026-11-06"][0] == "10878"` and the
30 October cell `RAW["2026-10-30"][1] == "5058"` that fixes the series on the **unharmonised** track —
and asserts that no later row exists and that **no row exists for 2026-11-02**.

- crude confirmed CFR at the anchor **5 775 / 11 762 = 49.099 %** (48.945 % at the previous anchor — it
  rose for a second week);
- recovered 3 240 (+157 over six days = **26.17/day**, against 20.43/day last period, **+28 %**);
- **2 747 of 11 762 confirmed cases (23.35 %) have no recorded outcome** (23.95 % last run);
- resolved-outcome CFR 5 775 / 9 015 = **64.06 %** (64.36 % last run — essentially unchanged for a
  sixth week);
- suspected cases in isolation **2 036** at the anchor against 1 681 a week earlier (the column runs
  1 681 → 1 743 → 1 743 → 1 722 → 2 079 → 2 036 through the window). It is
  reporting-completeness-driven and is used only qualitatively.

Corroborated to the unit by **INSP situation report n°190** for the reporting day of 20 November
(`spread_summary.json`, entry `DRC`): *"records 39 new confirmed cases and 23 confirmed deaths
(17 community deaths and 6 in treatment centres) in three provinces — Ituri (23), Nord-Kivu (15) and
Haut-Uélé (1) — a 9.3 % decrease on the previous day, for cumulative national totals of 11,762 confirmed
cases and 5,775 confirmed deaths (case fatality 49.1 %); of 625 samples analysed, 39 (6.2 %) were
positive for Bundibugyo virus."*

**Geography at the anchor:** **68 of 178 health zones (38.2 %)** and **248 of 3 104 health areas
(8.0 %)** across eight provinces — unchanged on every day of the window, the first full week with no
new health zone since Watsa (Haut-Uélé) entered on 11 November. Ituri is down to **68.3 % of cumulative
confirmed cases** (69.1 % at the previous anchor), again the lowest reading of the outbreak.

### 1.1 Provincial reconciliation at the anchor — exact

| Province | cum. cases | cum. deaths | window Δcases | window Δdeaths | source |
|---|---|---|---|---|---|
| Ituri | 8 028 | 3 791 | +170 | +76 | `spread_summary` entry 1, n°190 |
| Nord-Kivu | 3 055 | 1 708 | +195 | +118 | entry 8, n°190 |
| Haut-Uélé | 542 | 234 | +19 | +11 | entry 44, n°190 |
| Tshopo | 109 | 35 | +2 | +2 | entry 46, n°187 (no case 18–20 Nov) |
| Nord-Ubangi / Bas-Uélé / Sud-Kivu / Sud-Ubangi | 10 / 13 / 3 / 2 | 1 / 4 / 1 / 1 | 0 | 0 | carried, no confirmed case |
| **total** | **11 762** | **5 775** | **+386** | **+207** | **matches the national cumulative exactly** |

The script asserts both sums against the anchor cells and asserts that the provincial increments sum to
the national flow (386 and 207).

### 1.2 In-repo data corrections and source conflicts

* **2026-10-07 and 2026-10-08** — both case/death cells still blank in the CSV. Repaired from the
  itemised sitrep flows (n°146: 59 new confirmations / 37 confirmed deaths; n°147: 58 / 33) off the
  published 2026-10-06 cell, giving **8 787 / 4 242** then **8 845 / 4 275**; the script asserts that
  this lands exactly on the published 2026-10-09 cell (8 845 + 69 = 8 914, 4 275 + 40 = 4 315).
* **2026-10-30 — the series is on the UNHARMONISED track by construction, not by my choice.**
  `DRC_numerical_data_daily_metadata.json` (`github_parser_conflicts`, date 2026-10-30) records
  `national_cumulative_confirmed_deaths: github_value "5058", parser_value "5372", resolution
  "github_retained"`. The script asserts the retained cell.
* **2026-11-06, a documented 1-case source conflict** (`github_value "10878"`, `parser_value "10879"`),
  `github_retained`. Asserted and recorded.
* **No new conflicts in the window** — the metadata conflict list still ends at 2026-11-06.
* **Rows absent entirely:** 2026-05-15, -16, 06-12, -26, -28, 07-16, -28, -29 and 11-02. Nine days; the
  incidence reconstruction of §3 interpolates the cumulative linearly across them and the script
  asserts the exact list. **No day of the anchor window is missing.**

### 1.3 External corroboration (web, cited)

* **ECDC event page, update of 16 November 2026 16:00 (data to 14 November)**: *"a total of 11 376
  confirmed cases, including 5 568 related deaths"* — the CSV's 2026-11-14 row to the unit.
  <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> (retrieved
  2026-11-24).
* **ECDC, update of 17 November 2026 (data to 16 November)**: 11 504 confirmed cases including 5 630
  deaths — the CSV's 2026-11-16 row to the unit. <https://www.ecdc.europa.eu/en/epipulse_event/2144>
  (retrieved 2026-11-24).
* **WHO external situation report 27, data as of 15 November 2026** (`spread_summary.json`, entry
  `DRC`): *"a cumulative total of 11 432 confirmed cases including 5 593 confirmed deaths (crude case
  fatality ratio 48.9 %); 442 confirmed cases and 239 confirmed deaths were reported during
  epidemiological week 46 (9 – 15 November 2026)."* That reproduces the CSV's 2026-11-15 row exactly,
  with no revision, and on the **unharmonised** track (see §4.5). **There is no WHO external situation
  report 26 in the repository** — the series runs 25 → 27, which is recorded, not reconciled.
* **Africa CDC daily Bundibugyo briefing, SitRep No. 177, reporting date 17 November 2026**: 11 613
  confirmed cases and 5 678 confirmed deaths — the CSV's 2026-11-17 row to the unit.

No external source disagrees with the in-repo series this week. **Africa CDC's harmonised 51.6 % CFR of
1 November remains the only published figure that does**, and it is carried in `g` (§4.5). Web searches
on 2026-11-24 found no outbreak-specific ascertainment estimate, serosurvey or capture–recapture
completeness study newer than the August 2026 set in §6.

---

## 2. Anchor period (15 – 20 November 2026, sitreps n°185 – 190) — all six days itemised

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | samples | positives | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|---|---|
| 15 Nov | n°185 | 56 | 18 | 7 | 435 | 56 | 11 432 | 5 593 |
| 16 Nov | n°186 | 72 | 20 | 19 | 488 | 72 | 11 504 | 5 630 |
| 17 Nov | n°187 | 109 | 34 | 14 | 668 | 109 | 11 613 | 5 678 |
| 18 Nov | n°188 | 67 | 24 | 13 | 643 | 67 | 11 680 | 5 715 |
| 19 Nov | n°189 | 43 | 22 | 15 | 753 | 43 | 11 723 | 5 752 |
| 20 Nov | n°190 | 39 | 17 | 6 | 625 | 39 | 11 762 | 5 775 |
| **window (6 d)** | | **386** | **135** | **74** | **3 612** | **386** | | **207** (itemised 209) |

**Every reporting day carries a sitrep; cases reconcile exactly (386 = 11 762 − 11 376) and the
laboratory positives equal the confirmations to the unit (386 = 386) for the second week running.** The
one discrepancy is on the death side: the **itemised daily split sums to 209 against a cumulative
movement of 207**, the whole +2 arising on 16 November (n°186 itemises 20 + 19 = 39 while the cumulative
moves 5 593 → 5 630 = +37). The **provincial** increments sum to 207 exactly, so the national totals are
not in doubt; the discrepancy is recorded, not repaired, and it runs the *wrong* way for backfill (an
itemised **excess**, not a shortfall). The cumulative movement 207 is used wherever a count is needed;
the itemised 209 is used only for the community/CTE **split** (ρ), which is what it measures.

* incidence **386/6 = 64.33 cases/day** (65.14 last period, **−1.2 % — flat**); deaths **207/6 =
  34.50/day** (35.00, **−1.4 % — flat**);
* **incremental CFR 207/386 = 53.63 %** (53.73 % last period — flat) while the crude cumulative CFR
  rose 48.945 → **49.099 %**;
* **intra-CTE confirmed deaths fell 14.14 → 74/6 = 12.33/day (−13 %)**; community deaths rose
  20.86 → **22.50/day (+8 %)**; **recoveries rose 20.43 → 26.17/day (+28 %)**;
* **in-facility resolved lethality** (intra-CTE deaths ÷ (intra-CTE deaths + recoveries))
  **74/231 = 32.0 %**, against 99/242 = 40.9 % last period — a lethality signal that conditions on
  detection, so it is not contaminated by case ascertainment. **This reverses last run's rise and then
  some**, and is the main driver of λ (§5);
* **community share of the window's itemised confirmed deaths 135/209 = 64.59 %** (59.59 % last run) —
  up, i.e. relatively more deaths again occur outside a treatment centre;
* **34.97 % of the window's confirmations were community deaths confirmed only post mortem**
  (135/386, against 32.02 % last run) — the **third consecutive worsening** of the most direct
  observable of case-finding failing;
* provincial incremental CFRs: **Ituri 76/170 = 44.71 %** (49.59 % last run), **Nord-Kivu 118/195 =
  60.51 %** (68.71 %). **Both burden provinces improved**; the national incremental CFR only looks flat
  because the mix shifted towards the higher-lethality province;
* death weights over the window, used throughout §4: **Nord-Kivu 57.005 %, Ituri 36.715 %, Haut-Uélé
  5.314 %, Tshopo 0.966 %**. **Nord-Kivu is now the majority of the death weight for the first time**
  (45.7 % last run).

**WHO's 21-day comparison (external situation report 27, data as of 15 November)** frames it
independently: nationally **1 369 confirmed cases over weeks 44–46 (26 Oct – 15 Nov) against 1 468 in
weeks 41–43 (−6.7 %)**, deaths −4.6 %; Ituri 670 against 762 (−12.1 %) with deaths 355 against 402;
Nord-Kivu 580 against 590 (−1.7 %) with deaths rising 289 → 308 (+6.6 %), i.e. 43.6 % of newly reported
deaths nationally; Haut-Uélé +16.9 %; Tshopo −24.2 %. **48 of the 68 affected health zones (70.6 %)**
reported at least one case in the latest 21 days. WHO's situation interpretation for 15 November:
transmission *"broadly stable at a high level rather than declining"*, the national seven-day average
between 61 and 76 cases/day since early October *"with no downward trend over the last six weeks"*.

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
**post-mortem swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus
`1 − w0` on a Gamma with mean 6 d (sd 4 d), with `w0` set to ρ (§4.1). **This is the step that stops
deaths that have not yet occurred, or not yet been reported, among recent cases from being read as
underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases*, PLoS ONE 2009;4(8):e6852, PMID 19718434;
implemented as `cfr_static()` in the epiverse-trace **cfr** package, whose vignette states the
denominator correction `u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i`
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>, re-read 2026-11-24).

* Crude CFR 5 775/11 762 = 0.49099 → **delay-adjusted CFR = 0.49755** at `w0 = 0.6197, μ = 6 d`
  (0.49642 last run).
* Effective denominator **11 606.9 of 11 762 reported cases (98.68 %)** — right-censoring stays small
  precisely because most deaths are ascertained *at* death.
* Sensitivity printed by the script: **0.49349** (`w0 = 0.78, μ = 4`) to **0.50457** (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.49755, 0.025) truncated [0.42, 0.62]**. The upper truncation is **held** at 0.62:
  23.35 % of confirmed cases still have no recorded outcome and the resolved-outcome CFR is 64.06 %. If
  the +314 harmonisation is real the harmonised cumulative CFR is (5 775+314)/11 762 = **51.77 %**. That
  is carried in `g`, not in CFR_adj's centre.

---

## 4. Death ascertainment (bottom-up) — `q`

`q_gap = g · κ · (a + s·R)/(1 + R)`, with `R = ρ·a/((1−ρ)·s)` — the same structure as every previous run.

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 15 Nov | 18/25 = 72.0 % | `context_summary.json` entry 141 (n°185) |
| 16 Nov | 20/39 = 51.3 % | entry 141 (n°186) |
| 17 Nov | 34/48 = 70.8 % | entry 141 (n°187) |
| 18 Nov | 24/37 = 64.9 % | entry 141 (n°188) |
| 19 Nov | 22/37 = 59.5 % | entry 141 (n°189) |
| 20 Nov | 17/23 = 73.9 % | entry 141 (n°190) |
| **Pooled flow 15 – 20 Nov** | **135/209 = 64.593 %** (59.592 % last run) | arithmetic |
| **Pooled over all itemised days 3 Aug – 20 Nov** | **2 463/3 837 = 64.191 %** (2 328/3 628 = 64.168 % last run, + 135/209) | arithmetic |
| **WHO, week 46, 9 – 15 Nov (ext. sitrep 27)** | **142/239 = 59.414 %** | `context_summary.json` entry 141 |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR 75(35), as of 21 Aug | 59 % outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

WHO's external situation report 27 states: *"community deaths decreased from 149 in week 45 to 142 in
week 46 (9–15 November 2026) while deaths in treatment facilities rose from 79 to 97, so the proportion
of deaths occurring in the community fell from 65.4 % to 59.4 %, the lowest weekly share since the week
of 17–23 August 2026."*

Cumulative-consistent arithmetic at the anchor, with 1 707 the in-repo cumulative deaths on 2026-08-02
(asserted against the CSV):

```
(0.554 × 1 707 + 0.64191 × (5 775 − 1 707)) / 5 775 = (945.68 + 2 611.28)/5 775 = 0.61592
```

**ρ is the same documented, fixed blend the eight previous runs used** (the weights were chosen so the
rule reproduces the 2026-09-29 run's published 0.612 from its own inputs, so any movement is data, not
rule):

```
ρ = 0.65 × 0.61592 (cumulative-consistent) + 0.22 × 0.64593 (current flow) + 0.13 × 0.59414 (WHO week)
  = 0.40035 + 0.14211 + 0.07724 = 0.61969  →  0.620
```

→ **ρ ~ N(0.620, 0.058) truncated [0.46, 0.82]**, against 0.618 (sd 0.058) last run — **flat**.

**The sd is HELD at 0.058, but the reason has changed, and last run's reading was wrong.** The previous
run widened the sd because WHO (66.8 %, week 45 = 1–7 Nov) and INSP (59.6 %, 8–14 Nov) "disagreed by
7.2 points". They did not: WHO's **week 46 (9–15 Nov) now reads 59.4 % against INSP's 59.6 % for
8–14 Nov** — the two instruments agree to **0.2 points once the periods are aligned**. What the two
readings actually measured was a genuinely volatile weekly quantity (66.8 % → 59.4 % → 64.6 % over three
adjacent periods). The dispersion is therefore retained as **real period-to-period variation in ρ**, not
as measurement conflict. The lesson recorded last week ("a single week's agreement is not evidence of a
stable measurement") is replaced by a sharper one: **compare like periods before reading a disagreement
between two surveillance streams.**

*Independent corroboration of the sub-category.* WHO records that on 14 November **153 Nord-Kivu
patients were managed in health facilities outside dedicated treatment centres**, and that national bed
occupancy was 890/1 792 (49.7 %) at the 7 November census — 70.2 % in Nord-Kivu, 41.0 % in Ituri, 79.4 %
in Bas-Uélé. Noted, not added to the blend, to avoid double-counting deaths already inside INSP's daily
split.

### 4.2 `a` — capture inside a CTE

Near-complete: those patients are already confirmed inpatients with recorded outcomes. →
**Beta(43.23, 1.34), mean 0.970 (90 % 0.920–0.997)**, unchanged across all runs.

### 4.3 `s` — capture probability of a death in the non-CTE stream

(alert raised → burial team reaches the body → post-mortem swab taken → tested.)

The same 2 × 2 bracketing design as the previous run — one branch biased **down**, one **up**, each
averaged death-weighted and pooled-weighted:

* **branch A — swabs ÷ published burial ALERTS.** Biased **down**: an alert postponed and swabbed two
  days later counts once in the numerator and twice in the denominator, and not every alerted body is
  an Ebola-relevant death.
* **branch B — swabs ÷ bodies actually REACHED** (bodies explicitly counted where published, otherwise
  the day's completed burials). Biased **up**: it conditions on reaching the body, so refusals,
  seizures and non-interventions are excluded from the denominator.

**Repair rule (i) — alert denominator — was NOT needed this window.** Where a sitrep prints a completion
percentage, burials ÷ published alerts must reproduce it. This window it does on **every** day of both
burden provinces: Ituri 71/88 = 80.7 %, 92/122 = 75.4 %, 66/103 = 64.1 %; Nord-Kivu 55/77 = 71.4 %,
57/78 = 73.1 %, 77/95 = 81.1 %. Last run two Ituri denominators had to be reconstructed; none does now.

**Repair rule (ii) — partial swab sub-counts — is the dominant judgement of this run.** A published
swab count strictly between zero and **25 %** of the same day's burial count is treated as one pillar's
contribution rather than the day's total, and the day is dropped; **a published zero is kept** as a
genuine failure (the same practice as previous runs, which retained Tshopo's zero-swab days). On every
clean day swabs run at 75–105 % of burials. The rule drops **five province-days**: Ituri 18, 19 and
20 November (11/71 = 15.5 %, 10/49 = 20.4 %, 8/56 = 14.3 %) and Nord-Kivu 18 and 19 November
(5/72 = 6.9 %, 2/59 = 3.4 %). The separation is clean and bimodal — no borderline case.

**Unlike last run, the rule is independently falsified on every dropped day by the same sitrep's own
death itemisation**, and the script asserts each check:

| Dropped day | published swabs | community deaths confirmed by post-mortem swab, same province, same day | implied positivity |
|---|---|---|---|
| Ituri 19 Nov | 10 | **13** | **130 % — arithmetically impossible** |
| Nord-Kivu 19 Nov | 2 | **8** | **400 % — impossible** |
| Ituri 20 Nov | 8 | 7 | 87.5 % against a plausible ceiling of ~35 % |
| Ituri + Nord-Kivu 18 Nov | 11 + 5 = **16** | 24 nationally, and these two provinces carry **93.7 %** of the window's deaths | **impossible** |

On the kept days the same ratio is entirely plausible: Ituri 7/64 = 10.9 % and 8/85 = 9.4 %; Nord-Kivu
10/47 = 21.3 %, 12/53 = 22.6 %, 10/59 = 16.9 %; Haut-Uélé 1/6 = 16.7 %. Nord-Kivu's 17 November reading
is corroborated from the laboratory side: Africa CDC SitRep 177 records *"26 of the province's 79
positive samples came from deaths and post-mortem positivity reached 37 %"* against 75 swabs that day.

**A second, independent check confirms that post-mortem swabbing did not actually collapse on 18–20
November:** those three days produced **24, 22 and 17 confirmed community deaths** — the highest run of
the window after 17 November's 34, and above the 18, 20, 34 of 15–17 November on a per-day average. A
genuine collapse of swabbing would have shown as a collapse of post-mortem confirmations. It did not.
The published swab counts on those days are incomplete, not low.

| Province | days used | swabs | alerts (A) | ratio A | bodies reached (B) | ratio B |
|---|---|---|---|---|---|---|
| **Ituri** | 15, 16, 17 Nov | 218 | 313 | **69.65 %** | 286 | **76.22 %** |
| **Nord-Kivu** | 15, 16, 17, 20 Nov | 234 | 317 | **73.82 %** | 253 | **92.49 %** |
| **Haut-Uélé** | 15, 16, 17, 19, 20 Nov | 22 | 32 | **68.75 %** | 26 | **84.62 %** |
| **Tshopo** | 15, 16, 17, 19 Nov | 8 | 40 | **20.00 %** | 40 | **20.00 %** |

For Tshopo branch B is set equal to branch A and documented, as in every previous run: its failures
occur **at the body** (swab failures, mortuary handling, absent families, community refusal), so
conditioning on "body reached" does not help there. Tshopo recovered sharply from last week's collapse
(8 swabs in 40 alerts against 1 in 37), and WHO independently puts its week-46 burial completion at
**62.2 % (23/37), up from 34.7 %**.

```
death-weighted A = 0.36715×0.69649 + 0.57005×0.73817 + 0.05314×0.68750 + 0.00966×0.20000 = 0.71497
death-weighted B = 0.36715×0.76224 + 0.57005×0.92490 + 0.05314×0.84615 + 0.00966×0.20000 = 0.85399
pooled-weighted A = (218+234+22+8)/(313+317+32+40) = 482/702 = 0.68661
pooled-weighted B = 482/(286+253+26+40) = 482/605 = 0.79669
s_raw = mean of the four                                                        = 0.76307   (prev 0.70244)
```

**Independent corroboration of the level.** WHO's external situation report 27 puts national
safe-and-dignified-burial completion for week 46 at **1 226 of 1 356 requests (90.4 %)**, unchanged from
week 45, with **refusals falling 151 → 52**; by province Ituri 679/718 (94.6 %), Nord-Kivu 88.1 % (down
from 93.5 %), Haut-Uélé 35/40 (87.5 %), Tshopo 62.2 %, **Bas-Uélé 0 of 6**. That is the burial leg, not
the swab leg, but it is consistent with a pillar that is working, and it is the fourth week in which the
national figure has held near 90 %.

#### 4.4 Capture–recapture bound — **re-evaluable again this window, on one day**

Ituri publishes two partially overlapping death-capture streams (technique: Polonsky JA, Böhning D,
Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of contact tracing
during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>). Last run the bound was **not** re-evaluable
because the community-engagement pillar's published death count fell below the burial pillar's, so
Chapman at maximal nesting collapsed to `N̂ = A`. **This window it is evaluable on 17 November**, when
that pillar published *"537 community alerts (including 135 deaths)"* against the burial pillar's
103 death alerts and 69 swabs — `B = 135 > A = 103`, so the estimator is informative.

```
all-cause demographic ceiling: Ituri ≈ 5.006 M in 2026 (4 392 200 in 2020 at ~2.2 %/yr)
                               × DRC crude death rate 8.5/1 000/yr ÷ 365 = 116.6 deaths/day
N̂ = min(B, ceiling) = min(135, 116.6) = 116.6
observed coverage      = 69/103   = 0.66990
capped-bound coverage  = 69/116.6 = 0.59202
conditioning gap       = 0.07788              (the carried-forward value was 0.11707)
margin = φ × gap × Ituri death weight = 0.3419 × 0.07788 × 0.36715 = 0.00978
s = 0.76307 − 0.00978 = 0.75329
```

φ = 0.3419 is **unchanged**, still the value calibrated in the 2026-10-13/20 runs so that the rule
reproduces that run's published flat margin from its own inputs. The margin shrinks on two counts — a
smaller measured gap and a smaller Ituri death weight — and is worth only 0.01 on `s`; the script prints
the alternative with last run's carried gap (death factor 1.28, i.e. **unchanged to two decimals**), so
this is not where the week's movement comes from.

**Lower tail — the rule is changed and the change is named.** Previous runs held `s`'s absolute lower
width at a fixed number (0.198, then 0.220). This run pins the **5th percentile of `s` to the
alternative reading in which every dropped partial sub-count day is taken as a genuine total**:

```
s with all five dropped days re-included = 0.52332   →   S_P05 = 0.52332
absolute lower width = 0.75329 − 0.52332 = 0.230     (prev run's held width was 0.220)
```

The width is almost the same as last week's, but it is now *derived* rather than held: the 5 %
worst-case of `s` is exactly the world in which rule (ii) is wrong. That is the honest way to carry a
judgement that drops five of twelve province-days in the two provinces holding 93.7 % of the death
weight.

→ **`s` ~ Beta(8.241, 2.699), mean 0.753, median 0.769 (90 % 0.523–0.929)**, against 0.683
(0.462–0.870) last run.

*This remains the single most influential judgement on the death side.* The script prints the
alternatives: **no margin at all** `s` = 0.763, death factor **1.27×**; **branch A alone,
death-weighted** `s` = 0.705, **1.33×**; **branch B alone, death-weighted** `s` = 0.844, **1.19×**;
**the five dropped days re-included** `s` = 0.523, **1.63×**; **cumulative rather than window death
weights** `s` = 0.740, **1.29×**; **held at last run's 0.683**, **1.36×**. The published 1.26× sits at
the optimistic end of that range, and the reasons are named above.

### 4.5 `g` — national aggregation completeness (the 29 October Ituri harmonisation)

`g` is the share of the confirmed deaths **already known at provincial / health-zone level** that appear
in the **published national cumulative**. It is a different loss from `s` (field capture of the body)
and from `κ` (deaths never laboratory-confirmed at all). The 29 October Ituri harmonisation (+314, from
3 436 to 3 750, affecting 97 % of the province's health zones, raising the national total to 5 372)
remains the only measurement of it.

**What the new window adds — three facts, all pointing the same way, for the third week running.**

1. **Twenty-one reporting days (31 Oct – 20 Nov) have now passed with no re-absorption.** Ituri's
   published cumulative runs 3 715 → 3 751 → 3 770 → 3 783 → **3 791**, each step exactly the day's
   itemised deaths off the unharmonised base.
2. **WHO's external situation report 27 again publishes the unharmonised total** (11 432 / 5 593 as of
   15 November), the *third consecutive* WHO vintage to decline the +314; **ECDC's updates of 16 and
   17 November do the same**, and Africa CDC's own SitRep 177 of 17 November prints the unharmonised
   11 613 / 5 678 — i.e. even the aggregator that carried the harmonisation on 1 November is now back on
   the unharmonised track.
3. **INSP has not mentioned the exercise since n°173 (3 November).** A text search of all four summary
   files finds no reference to it in any sitrep n°174–190.

```
Ituri gap rate            = 314 / 3 750 = 0.08373
Ituri share of national confirmed deaths at the anchor = 3 791 / 5 775 = 0.65645   (0.66721 last run)
1 − g = harm_real × 0.08373 × (0.65645 + e × 0.34355)
```

* **`P_HARM_REAL` = 0.72 — CUT from 0.75 by a documented rule**: −0.03 per further week of continued
  silence, floored at 0.60 (a formal reconciliation covering 97 % of Ituri's health zones, acknowledged
  by INSP and carried once by Africa CDC, cannot be discounted below that). *For:* the exercise was
  formal and province-wide. *Against:* INSP reverted the next day and has now been silent for three
  weeks; WHO, ECDC and now Africa CDC itself do not carry it; the originating report's own provincial
  table gave 3 769 where its highlights gave 3 750, a 19-death internal inconsistency. The remaining
  0.28 of draws set `g = 1` exactly.
* **`e ~ Beta(2, 2)`** (mean 0.5, support [0, 1]) — how much of Ituri's gap rate applies to the 34.36 %
  of national confirmed deaths outside Ituri, which no harmonisation has reviewed.

→ **`g` median 0.9345, 90 % [0.9209, 1.000]**; at the median draw (`harm_real` = 1, `e` = 0.5)
`g` = **0.93065**. End-point sensitivities printed by the script: `g` = 1.000 (harmonisation spurious)
→ case factor **1.71×**, death factor **1.23×**; `g` = 0.9163 (Ituri's rate applied nationally) →
**1.80×** and **1.29×**.

### 4.6 `κ` — residual permanent loss

For (i) the pre-detection period (the cluster dates to 1 April 2026, health signal 5 May, notification
8 May, laboratory confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously
unnotified community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and
so excluded from the confirmed count. CDC's MMWR 75(37) (24 September 2026, *Notes from the Field: The
First 100 Days of Five Ebola Outbreaks*, <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>,
retrieved 2026-11-24) independently supports a pre-detection deficit, recording that this outbreak *"had
more cases at detection than the comparison outbreaks did, which can indicate multiple transmission
chains and wide circulation before recognition"*. This is a **fixed** deficit, so it is diluted
arithmetically by the growth of the cumulative:

```
κ = 1 − 134.64 / 5 775 = 1 − 0.02331 = 0.97669
```

→ **κ ~ N(0.977, 0.028) truncated [0.86, 1.0]** (0.976 last run). Computed, not set.

### 4.7 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ implies
a **true** ratio

```
R        = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.61969 × 0.97) / (0.38031 × 0.75329) = 0.60110 / 0.28648 = 2.09824
q_field  = κ · (a + s·R)/(1 + R) = 0.97669 × (0.97 + 0.75329 × 2.09824)/3.09824
         = 0.97669 × 2.55053/3.09824 = 0.97669 × 0.82322 = 0.80393
q_gap    = g · q_field = 0.93065 × 0.80393 = 0.74818     (MC median 0.7638)
```

→ **q_gap (current death gap) = MC median 0.764 (90 % 0.577–0.884)**, i.e. a current-gap death factor of
**1.31×**, against 0.710 / 1.41× last run. Of the five inputs, `s` **+0.071** carries essentially the
whole movement; `g` **+0.001**, κ **+0.001**, ρ **+0.002** (which shifts a little weight onto the weaker
non-CTE stream, hurting) and `a` unchanged.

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
  22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE 2015;10(6):e0129333.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples, ~25 %
  crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the pooled benchmark: 1.12 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**. A higher CFR_true means *less* of the observed 49.1 % CFR has
to be explained by missed mild cases, so a **lower λ pushes case underreporting up**.

*Downward (why λ falls by 0.02)*
* **In-facility resolved lethality fell 40.9 % → 32.0 %** (§2) — the cleanest lethality signal available,
  because it conditions on the patient having been detected and admitted. This is the *same* signal that
  drove last run's +0.02, reversed and then some.
* **Intra-CTE confirmed deaths fell 13 %/day** (14.14 → 12.33) while **recoveries rose 28 %/day**
  (20.43 → 26.17).
* **Both burden provinces' incremental CFRs fell** — Ituri 49.6 → 44.7 %, Nord-Kivu 68.7 → 60.5 %. The
  national incremental CFR is flat at 53.6 % only because the mix shifted towards Nord-Kivu.
* **WHO's week-46 reading points the same way**: community deaths fell 149 → 142 while deaths in
  treatment facilities rose 79 → 97, which WHO reads as *"more patients reached treatment facilities
  before dying"*. That raises in-facility counts without implying higher intrinsic severity.

*Upward (why the fall is only 0.02)*
* The **crude cumulative CFR rose** 48.945 → 49.099 % and the **resolved-outcome CFR is flat at 64.1 %**
  for a sixth week.
* Nord-Kivu's cumulative CFR rose 55.6 → 55.9 %, and WHO records its 21-day deaths up 6.6 % while its
  cases fell 1.7 %.
* Care quality is still degraded (strikes at Tchomia and in Bas-Uélé, Ituri treatment and transit
  centres saturated at Mambasa, Kilo, Mangala, Mandima and Biakato, 153 Nord-Kivu patients managed
  outside a dedicated centre, Bas-Uélé still without a functional treatment centre), which raises
  *observed* lethality without implying higher intrinsic severity — and that argues against reading the
  whole of the in-facility fall as a severity signal.
* **The harmonisation implies a higher confirmed CFR** (51.8 % rather than 49.1 %). That is routed
  through `g` — it is a statement about death *ascertainment*, not lethality — and deliberately not also
  pushed into λ. §10.2 carries the tension.

λ series: 1.14 → 1.12 → 1.11 → 1.10 → 1.11 → 1.10 → 1.12 → 1.11 → 1.10 → 1.12 → **1.10**. It continues
to oscillate within ±0.02 of 1.11 and should be read as stable, not trending.

→ **CFR_true = 0.328 × 1.10 = 0.36080** (sampled with the benchmark's own sd).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.36080/0.49755 = 0.72516**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be better
ascertained than deaths here.

→ **p_cfr = q_gap × p/q**, MC median **0.544** (90 % 0.373–0.739; 0.517 last run). The `p/q` ratio
itself has MC median **0.724** (90 % 0.550–0.934).

---

## 6. Case ascertainment, strand 2 — surveillance funnel + external anchors

**Beta(4.062, 3.559), mean 0.533, median 0.536 (90 % 0.247–0.807)**, the net of four named movements off
last run's 0.530:

```
strand 2 = 0.530  +0.008 (testing)  +0.010 (cascade)  −0.005 (community)  −0.010 (periphery)
         = 0.533
```

The absolute lower width is **held at 0.285**, so the 5th percentile is 0.248.

**(+0.008) Testing: half the symmetric credit — positivity better, throughput flat.**

| Indicator | Anchor period 15 – 20 Nov (6 days) | Previous week 8 – 14 Nov | Direction |
|---|---|---|---|
| **National samples analysed per day** | **602.0** (3 612 over 6 d) | 591.7 | flat, +1.7 % |
| **National test positivity** | **386/3 612 = 10.69 %** | 11.01 % | better, −0.32 pts |
| Daily positivity | 12.9, 14.8, 16.3, 10.4, 5.7, 6.2 % | 9.3–12.8 % | falls sharply across the window |

The previous run's rule applies **+0.015** when both legs are clearly favourable; throughput is flat
(+1.7 % against +28.4 % last week), so **half the credit** is applied. The absolute level still matters
more than the direction: 10.7 % positivity on ~602 samples/day against a laboratory capacity WHO puts at
**over 5 000 samples/day across 30 laboratories, 27 reporting daily** (up from 26 laboratories a week
ago, with new sites planned at Yakoma and Pawa) means the testing net is nowhere near saturating the
infection stream. Caveats recorded and not credited: the daily totals cover *"only the laboratories that
transmitted their data"*; only **3 of Haut-Uélé's 13 laboratories were functioning on 17 November**, with
Africa CDC noting the day's provincial figure is *"probably incomplete"*; Bas-Uélé's Buta laboratory ran
26 samples pending with overheating premises compromising reagent stability, no cold chain and no
internet; Tshopo ran a near stock-out of cryotubes; Nord-Ubangi's Yakoma laboratory was down on
14 November with 51 samples pending before resuming. Against that, **Ituri's 15 laboratories were all
operational (100 %) on 20 November**.

**(+0.010) The alert cascade improved on every measured leg, including the one that collapsed last week.**

| Indicator | Anchor period | Previous week | Direction |
|---|---|---|---|
| **Alert volume (INSP, pooled, 6 days)** | 24 909 = **4 151.5/day** | 3 893.6/day | better, +6.6 % |
| **Alert verification (INSP)** | **100 % on every day** | 99.87 % | better |
| **Transfer of validated suspects to a CT/CTE** | 1 253/2 430 = **51.56 %** (5 days published) | 50.43 % | better |
| **Contact follow-up (INSP, pooled, 6 days)** | 166 738/202 206 = **82.46 %** | 82.05 % | better |
| **Contact follow-up (WHO, week-on-week)** | **82.9 %** (week 46) | 79.9 % (week 45) | better |
| **IPC rings opened nationally (WHO, weekly)** | **252** (week 46) | 213 (week 45) | better |
| **Household decontamination (WHO, weekly)** | 681/874 = **77.9 %** | 530/673 = 78.8 % | flat |

Last run this adjustment netted to zero because Nord-Kivu's ring activation had halved; nationally it has
recovered. The level is still far from adequate and is recorded as such: WHO's own week-46 cascade
reading is **1 488 of 2 942 investigated suspected cases (50.6 %) isolated and transferred within
24 hours**, against 51.0 % the week before, which WHO calls *"the main weakness of the alert-management
cascade"*; contact follow-up remains below the 95 % operational threshold on every day, falling to
**79.2 % on 18 November**, with Nord-Kivu at 70.7 % that day and only 7 of 18 rings (38.9 %) opened there
on 15–16 November; WHO records that **more than 1 000 contacts have been lost to follow-up**; and only
**3 of Nord-Kivu's 34 health zones (8.8 %) know the community reporting mechanism**. The credit is for
direction, not level.

**(−0.005) The community stream worsened on the signal that is actually about this window.**

* **Post-mortem-only confirmations rose 32.02 % → 34.97 %** — a third consecutive worsening, and the most
  direct observable of case-finding failing: more than a third of the week's confirmations were of people
  never detected alive.
* **The INSP community share of confirmed deaths rose 59.59 % → 64.59 %.**
* The laboratory data quantify it: in Nord-Kivu **post-mortem positivity was 37 % on 17 November (26 of
  79 positives from deaths), 27 % on 18 November and 30 % on 20 November, against 22 %, 10.8 % and 4 %
  among samples from living patients** — *"detection continues to occur largely at or after death"*.
  Eight of Ituri's 84 new admissions on 17 November arrived in an advanced phase.
* Partly offsetting: **WHO's week-46 community share fell to 59.4 %, its lowest since mid-August**. But
  WHO's week 46 is 9–15 November — essentially the *previous* window — so it is corroboration of last
  week's reading, not news about this one. That is why the debit is small rather than zero.
* Also offsetting: resistances were actively broken (two households at Rwampara on 20 November, two
  around the Kabondo decontamination in Tshopo on 16 November, a Mangobo admission in Tshopo on
  20 November), and Tshopo launched ECUMER community safe-burial team training (22 participants,
  18–20 November, with FHI 360).

**(−0.010) The periphery is still degrading, but half as badly as last week.**

*Debits:*
* **Bas-Uélé completed 0 of 6 safe-burial requests in week 46** and still has no dedicated burial team or
  functional treatment centre (the Buta centre is under construction; suspects are isolated in ordinary
  health facilities).
* **Strikes continued to stop ascertainment outright:** on 20 November a *"grève sèche"* of the providers
  of the health centre concerned **prevented the swabbing of a dead body intercepted at the Pk25 Koteli
  control point in Bas-Uélé**; the Tchomia strike disrupted Ituri's IPC work on 15, 17, 18 and
  20 November; the Bavamazuwa 2 control point was inactive on 16 November over two months of per diem
  arrears; a providers' strike ran in Bas-Uélé on 17 November.
* **Armed violence and seizure:** a **body that had tested positive was seized from the burial team in
  the Musienene health zone on 18 November**; two bodies were buried by their families without securing
  at Musienene on 15 November and three were not swabbed for community resistance at Kalunguta and
  Vuhovi; the security situation west of Kalunguta and at Mabalako/Aloya hampered decontamination;
  WHO lists insecurity at Beni, Mabalako and Bafwasende among the constraints, and corroborates the
  8 November ADF attack at Mabalako with **44 bodies recorded** and the attempted arson of the Beni
  treatment centre.
* **Closures persisted:** Avakubi (Ituri) inactive for insecurity; **Butuhe (Nord-Kivu) closed for
  about eight weeks** since a provider was killed on 26 September; eight private ports in Tshopo closed
  on 15 November, the province's point-of-entry reporting completeness 56 % (10 of 18 sites).
* **Refusals remain large in absolute terms:** 5 943 refusals of handwashing in Ituri on 17 November
  (2 018 Nord-Kivu, 372 Haut-Uélé, 304 Tshopo), attributed to rumours denying the disease, accusing the
  response of seeking money and claiming the chlorinated water is toxic — *"the drivers are now as much
  fatigue and stigma as misinformation"*.
* **Ituri's risk-communication reporting completeness was still 29 % (8 of 28 health zones)** on
  17 November; Ituri's psychosocial coverage reached 15 of its 28 affected health zones on 20 November.

*Credits that halve the debit from −0.020:*
* **Tshopo's burial pillar recovered** — 8 swabs in 40 alerts against 1 in 37, and WHO's provincial
  burial completion 34.7 % → 62.2 %.
* **Body interception at the crossings resumed:** Ituri's points-of-entry pillar recorded its **73rd
  positive case, a body intercepted at Mudzi Bala on 18 November whose swab tested positive on
  19 November** — against 0 % of intercepted bodies swabbed on three consecutive days last week.
* **National safe-burial refusals fell 151 → 52** in week 46.
* **No new health zone entered** in the whole window, the first such week since early November.
* A new control point was activated at Bulongo (Mutwanga, Nord-Kivu) on the Beni–Kasindi axis.

**External ascertainment anchors.** Web checks on 2026-11-24 again found **no newer outbreak-specific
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
  Bunia area"*. <https://www.arabnews.com/node/2650427/world> (retrieved 2026-11-24).
* **BlueDot, 22 May and 9 June 2026** — ~359 cases (95 % CI 74–1 048) at 22 May, "approximately 3.5×" the
  confirmed count; 1 345 (735–2 255) at 9 June, "approximately twice" ⇒ **≈ 0.50**, with a
  reduced-cross-border-movement sensitivity giving 2 689 (1 471–4 512) ⇒ **≈ 0.25**.
  <https://bluedot.global/estimating-true-size-of-the-ebola-bundibugyo-virus-disease-outbreak-in-the-democratic-republic-of-congo-as-of-june-9-2026/>
  (retrieved 2026-11-24).
* **Imperial College London / WHO, 19–20 May 2026** — ~400–900 true cases by 20 May against 516 reported
  suspected cases; >1 000 not excluded. The method is explicitly a back-calculation from reported deaths
  *"assumed to be more completely captured than cases"* — the same asymmetry this forecast estimates
  directly.
  <https://www.imperial.ac.uk/news/articles/2026/imperial-researchers-estimate-scale-of-ebola-outbreak-in-drc/>
  (retrieved 2026-11-24).
* **ECDC, 17 June 2026** — one model put cumulative **infections** as of 13 June at **3.0–10.2×** reported
  cases (90 % CrI), i.e. 0.10–0.33, on a different estimand (infections include minimally symptomatic
  ones this forecast excludes, §10.9).
  <https://www.ecdc.europa.eu/sites/default/files/documents/modelling-evidence-bundibugyo-virus.pdf>

All are older than the anchor and all sit at or below this prior, so they keep the **lower tail** wide
rather than shifting the centre. Ascertainment improves as a response matures and improves last at the
periphery (Dalziel 2018), and between 22 May and 20 November the confirmed count rose roughly
hundredfold and the laboratory network reached 30 sites.

*Other external anchors for the LEVEL (all population-level, background only):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per confirmed
  case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been previously
  identified as known contacts**. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **CDC MMWR 75(37), 24 September 2026** — first-100-day comparison across five Ebola outbreaks; notes
  this outbreak had **more cases at detection** than the comparators.
  <https://www.cdc.gov/mmwr/volumes/75/wr/mm7537e1.htm>
* **Nishiura H, et al.**, New Microbes and New Infections, 7 July 2026 — for **this** outbreak, *"the
  actual incidence is substantially greater than reported count"*. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
* **Polonsky JA, et al.**, EID 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing identified 99 % of
  case-patients with any contacts but only **48–49 %** of case-patients with infected contacts.
* **Gignoux E, et al.**, EID 2015;21(12):2265–7 — Montserrado 2014 capture–recapture: reporting
  ≈ **0.26 (0.20–0.37)**. <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, et al.**, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  community burials: 0.27–0.68 in October 2014 rising to **≥ 0.83 by 30 March 2015**.
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (funnel + external prior), then capped at `p ≤ q`:

→ **p_gap (current case gap) = MC median 0.532 (90 % 0.375–0.693)**, a current-gap case factor of
**1.88×** (1.95× last run).

---

## 7. Backfill credit — from the current gap to the *permanent* undercount

The estimand is the undercount that will **never** be recovered. A case or death sitting in a provincial
database today and reconciled into the national count next week is **late-reporting backfill — the other
agent's task, not this one** — so a share of the currently-missing stock is credited back. This single
step is what makes the two estimands disjoint.

**Cases — the pre-committed cut is taken.** `β_cases ~ Beta(1.089, 23.114), mean 0.045, median 0.033
(90 % 0.003–0.128)`, **cut from mean 0.055**.

*Stock–flow calibration.* **This window again has no case-side reconciliation item at all** — cases,
laboratory positives and the provincial death increments all reconcile to the unit, and the only
itemisation discrepancy (+2 on 16 November) is an itemised *excess*, which runs the wrong way for
backfill — against a missing stock of `11 762/0.532 − 11 762 ≈ 10 350` cases, so the mechanical β is
**0** for the second consecutive week. The previous run explicitly pre-committed: *"the zero observation
is recorded as an argument for cutting it next week if it recurs."* It recurred, so β is cut. It is not
cut further because (i) the flow is demonstrably lumpy — the 22 July Ituri/Nord-Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii) end-of-outbreak
retrospective review has recovered cases before in this very outbreak (45 previously unnotified
community deaths at Mongbwalu). Sensitivity printed by the script: at last run's 0.055 the case factor
is **1.77×**; at β = 0 it is **1.85×**.

**Deaths — the structured credit is kept but its recovery rate is cut again, now by a stated rule.** The
missing death stock is split:

```
D_true          = D_pub / q_gap                        (5 775 / 0.7638 → ≈ 7 561 at the MC median)
aggregation bucket = D_pub × (1/g − 1)                 (≈ 430 deaths at the median draw)
other bucket       = D_true − D_pub − aggregation bucket   (≈ 1 513 deaths)
recovered          = r_g × aggregation bucket + β_cases × other bucket
q                  = (D_pub + recovered) / D_true
```

* **`r_g ~ Beta(2.900, 3.270), mean 0.47, median 0.47 (90 % 0.17–0.78)` — LOWERED from mean 0.55 by a
  documented decay rule**: `r_g ← max(0.85 × r_g_prev, 0.30)`, i.e. a 15 % hazard-style discount per
  further week of continued non-absorption, floored at 0.30 because end-of-outbreak retrospective
  reconciliation is a real channel in DRC Ebola responses and the exercise covered 97 % of Ituri's
  health zones. **This is the exact boundary with the late-reporting task.** Since the previous run:
  **six further reporting days passed with no re-absorption, twenty-one in all**; **WHO's external
  situation report 27, the third consecutive WHO vintage, publishes the unharmonised 5 593**; **ECDC's
  updates of 16 and 17 November do the same**; and **Africa CDC's own SitRep 177 is now back on the
  unharmonised track**. Replacing last week's bare judgement with a stated decay rule makes the pace
  reproducible rather than re-argued each week.
* **`r_other = β_cases`** — the rest of the death gap (field capture and κ) recovers only at the ordinary
  low rate.

This yields an **effective death backfill credit of median 0.108 (90 % 0.010–0.268)**, against 0.115 last
run. The script prints the end points: with **no credit at all** for the harmonised deaths (`r_g` = 0)
the death factor is **1.32×**; at last run's `r_g` = 0.55 it is **1.27×**; with **full recovery**
(`r_g` = 1) it is **1.23×**.

**Why the asymmetry is justified.** The harmonisation added **no cases** (Ituri's case count moved
7 346 → 7 380 on 30 October, exactly the day's 34 new confirmations). Its effect on the case side is
therefore purely inferential — it raises the estimated true death total and hence, at a fixed true CFR,
the estimated true case total — and there is no corresponding recoverable case stock to credit back.

---

## 8. Results

```
p_DRC  MC median 0.554      (p_gap 0.532 + β_cases credit)
q_DRC  MC median 0.793      (q_gap 0.764 + structured credit)
```

| Metric | reporting_rate median (80 % interval) | 90 % interval | underreporting_factor median (80 % / 90 %) |
|---|---|---|---|
| **cases** | **0.554** (0.433–0.675) | 0.399–0.709 | **1.81×** (1.48–2.31 / 1.41–2.51) |
| **deaths** | **0.793** (0.656–0.884) | 0.609–0.903 | **1.26×** (1.13–1.52 / 1.11–1.64) |

Equivalently `underreporting_rate` medians **0.446** (cases, 80 % 0.325–0.567) and **0.207** (deaths,
80 % 0.116–0.344).

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **21 245** (90 % 16 587–29 487) ⇒ ≈ **9 483 cases never captured**;
true deaths ≈ **7 283** (90 % 6 395–9 480) ⇒ ≈ **1 508 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is **35.1 %** (MC median, 90 % 26.0–44.1 %),
close to the benchmark 32.8 % × 1.10 = 36.1 % by construction of the identity (the small shortfall is
the asymmetric backfill credit, which adds relatively more to the death numerator than to the case one)
— while the *observed* confirmed CFR of 49.1 % is fully explained by ~45 % of cases and ~21 % of deaths
never being captured. The implied true-case total sits above the 10 000–15 000 range Africa CDC's
INRB/Imperial modelling gave on 20 August, when the confirmed count was 5 105 — i.e. this estimate is
more optimistic than that model's *rate* but consistent with its *level* having grown with the confirmed
count (5 105 → 11 762 confirmed over thirteen weeks).

**Why cases and deaths differ.** Deaths are ascertained **1.43× better than cases** (was 1.38×) because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. Over the usable days of the
anchor period Nord-Kivu swabbed 234 of the 253 bodies its teams reached (92.5 %), Ituri 218 of 286
(76.2 %) and Haut-Uélé 22 of 26 (84.6 %); WHO independently records national safe-burial completion for
week 46 at 1 226/1 356 (90.4 %) with refusals down from 151 to 52, Ituri at 94.6 %. A corpse that a
burial team reaches in a monitored health zone is usually swabbed.

A *case* is captured only if someone raises an alert, the alert is verified and validated, an
investigation happens, the person is transferred and a sample is collected and tested — and over the
anchor period **only 51.6 % of validated suspected cases were transferred** to a transit or treatment
centre, with WHO's independent week-46 reading of **50.6 % isolated within 24 hours**; contact follow-up
ran at **82.5 % against a 95 % operational threshold**, falling to 79.2 % on 18 November with Nord-Kivu
at 70.7 %; **more than 1 000 contacts have been lost to follow-up**; national test positivity was 10.7 %
on ~602 samples/day against a capacity of >5 000; Nord-Kivu opened 7 of 18 IPC rings on 15–16 November
and only 3 of its 34 health zones know the community reporting mechanism; Bas-Uélé still isolates
suspects in ordinary health facilities for want of a treatment centre; a strike stopped the swabbing of
a body intercepted at a Bas-Uélé control point on 20 November; and — most directly — **35.0 % of the
period's confirmations were of people confirmed only after they had died**, with Nord-Kivu's post-mortem
test positivity running 27–37 % against 4–22 % among the living. Mild and moderate illness is invisible
to that funnel. Independently, CDC's MMWR records that only **15–20 % of newly confirmed cases had been
previously identified as contacts**, and WHO that **70–80 % of new cases come from outside contact
lists**.

The ratio widened from 1.38× to 1.43× because this week's largest move — the rise in `s` — helps deaths
directly and cases only through the identity, so the death side gained more than the case side.

---

## 9. What changed since the 2026-11-17 prior, and why

| Item | 2026-11-17 | 2026-11-24 | Why |
|---|---|---|---|
| Anchor | 2026-11-14, 11 376 / 5 568, crude CFR 48.945 % | **2026-11-20, 11 762 / 5 775, crude CFR 49.099 %** | the series advanced six days; the crude CFR rose again |
| Window quality | all 7 days itemised; cases, deaths and laboratory positives all reconciled exactly | **all 6 days itemised; cases and laboratory positives reconcile exactly; the itemised death split exceeds the cumulative by 2 (16 Nov), while the PROVINCIAL increments reconcile exactly** | near-clean; the one discrepancy runs the wrong way for backfill |
| Data repairs | 10-07/10-08 blanks; 10-30 at 5 058; 11-02 absent | **unchanged — no new conflicts; 11-02 still absent; no window day missing** | the metadata conflict list still ends at 11-06 |
| External corroboration | WHO ext. sitrep 25; ECDC 8 Nov; Al Jazeera 11 Nov | **WHO ext. sitrep 27 reproduces the 15 Nov row; ECDC 16 Nov reproduces the 14 Nov row and ECDC 17 Nov the 16 Nov row; Africa CDC SitRep 177 reproduces the 17 Nov row** | no revision excluded, so the ordinary backfill credit stays small. **No WHO sitrep 26 exists in the repo** |
| **The 29 Oct Ituri harmonisation** | 15 days' non-absorption; WHO 25 and ECDC unharmonised | **21 days; WHO 27, ECDC (×2) AND Africa CDC itself now all unharmonised; INSP silent since 3 Nov** | `P_HARM_REAL` **0.75 → 0.72** (−0.03/week rule, floor 0.60) and `r_g` **0.55 → 0.47** (×0.85/week rule, floor 0.30) |
| Incidence | 456 over 7 d = 65.14/d; deaths 35.00/d | **386 over 6 d = 64.33/d (−1.2 %)**; deaths **34.50/d (−1.4 %)** | flat |
| Incremental CFR | 53.7 % (Ituri 49.6, N Kivu 68.7) | **53.6 %** (Ituri **44.7**, N Kivu **60.5**) | **both provinces improved; the national figure is flat only on mix** |
| Geography | 68 of 178 HZ; Watsa entered 11 Nov | **68 of 178 HZ, 248 health areas — no new health zone all window** | first such week since early November |
| **Death weights** | Ituri 49.4 %, N Kivu 45.7 % | **N Kivu 57.0 %, Ituri 36.7 %** | Nord-Kivu is the majority of the death weight for the first time |
| **ρ (non-CTE share of deaths)** | 0.618 (sd 0.058), streams "disagreeing" by 7.2 pts | **0.620 (sd 0.058)** | **last run's disagreement was an artefact of misaligned periods**: WHO's week 46 (59.4 %) matches INSP's 8–14 Nov (59.6 %) to 0.2 pts. The sd is held, now as genuine weekly volatility |
| **`s` (non-CTE death capture)** | 0.683 (0.462–0.870) | **0.753 (0.523–0.929)** | raw 0.7024 → **0.7631**. Nord-Kivu's weight rose and its capture is the best measured (A 73.8 %, B 92.5 %); Ituri's branch A 54.3 → **69.6 %**; Tshopo **2.7 → 20.0 %**; WHO's national burial completion 90.4 % with refusals 151 → 52. **No alert-denominator repair was needed this week** |
| Capture–recapture margin | not re-evaluable; gap carried at 0.1171, margin 0.0198 | **re-evaluable (B = 135 > A = 103 on 17 Nov); gap 0.0779, margin 0.0098** | the bound returned; worth only 0.01 on `s` (death factor unchanged to 2 dp at last run's gap) |
| **`s` lower tail** | held at an absolute 0.220 | **pinned to the "sub-count rule is wrong" world, 0.523 (width 0.230)** | derived rather than held, because the rule now drops 5 of 12 province-days |
| **`g`** | median 0.9334, 90 % [0.9207, 1.000] | **median 0.9345, 90 % [0.9209, 1.000]** | `P_HARM_REAL` 0.75 → 0.72 and Ituri's death share 66.72 → 65.65 % |
| κ | 0.976 | **0.977** | computed: a fixed 134.6-death deficit diluted by D 5 568 → 5 775 |
| λ (severity uplift) | 1.12 | **1.10** | **in-facility resolved lethality 40.9 → 32.0 %** (the exact signal that drove last week's rise), intra-CTE deaths −13 %/day, recoveries +28 %/day, both provinces' incremental CFRs down, WHO's facility deaths up on a falling community share |
| Delay-adjusted CFR | 0.49642 | **0.49755** | crude CFR rose; effective denominator 98.68 %. Upper truncation held at 0.62 |
| Case-funnel prior (strand 2) | 0.530 (0.244–0.806) | **0.533 (0.247–0.807)** | **+0.008** testing (positivity 11.01 → **10.69 %** but throughput flat at +1.7 %); **+0.010** cascade (alerts **+6.6 %**, verification **100 %**, transfers 50.4 → **51.6 %**, follow-up 82.05 → **82.46 %** and WHO 79.9 → **82.9 %**, rings 213 → **252**); **−0.005** community (post-mortem-only **32.0 → 35.0 %**, INSP community death share 59.6 → **64.6 %**); **−0.010** periphery (Bas-Uélé **0 of 6** burials, Haut-Uélé **3 of 13** labs, a strike stopping a swab at Pk25 Koteli, a positive body seized at Musienene — **halved** because Tshopo recovered and body interception resumed) |
| External anchors | nothing newer at 17 Nov | nothing newer at **24 Nov** (searches re-run) | they keep the lower tail wide, not the level |
| Backfill credit | β_cases 0.055 held; death effective 0.115 | **β_cases 0.045 (pre-committed cut taken); death effective 0.108** | second consecutive exactly-reconciling window; `r_g` decay |
| **cases factor** | 1.85 (90 % 1.44–2.59) | **1.81 (90 % 1.41–2.51)** | current-gap factor 1.95 → **1.88×**: `s` lifts `q_gap` and the identity carries that into `p`; λ −0.02 and the β cut push the other way |
| **deaths factor** | 1.34 (90 % 1.15–1.78) | **1.26 (90 % 1.11–1.64)** | current-gap factor 1.41 → **1.31×** on `s`, partly given back by the smaller `r_g` |
| death:case ascertainment ratio | 1.38× | **1.43×** | `s` helps deaths directly and cases only through the identity |

**How the prior compared with what was observed, and what changed as a result.** The 2026-11-17 run is
not scoreable against a realised outcome — no ascertainment survey, serosurvey or capture–recapture line
list exists for this outbreak — so it can only be checked against the mechanisms it named. Seven of its
calls can be assessed:

* It **widened ρ's sd back to 0.058** because WHO (66.8 %) and INSP (59.6 %) "now disagree by 7.2 points".
  **That reading was wrong, and this week's data shows why**: WHO's week 46 (9–15 Nov) reads 59.4 %
  against INSP's 59.6 % for 8–14 Nov — the two instruments agree to 0.2 points *for the same period*.
  The apparent disagreement was two different weeks of a volatile quantity. The sd is held, but
  re-justified as genuine weekly volatility, and the lesson is recorded explicitly in §4.1.
* It cut `r_g` to 0.55 and wrote that this *"is the exact boundary with the late-reporting task: if a
  future sitrep absorbs them, this run's cut was wrong"*. **No sitrep absorbed them**, and a third WHO
  vintage, two ECDC updates and Africa CDC's own daily brief all now print the unharmonised totals.
  The cut is taken again — but as a **stated decay rule** (×0.85/week, floor 0.30) rather than a fresh
  judgement each week, so the pace is reproducible.
* It pre-committed to **cutting β_cases if a second window reconciled exactly**. It did. The cut is
  taken: 0.055 → 0.045.
* It wrote that `s` = 0.683 rested on a re-cut instrument and that *"the level is not comparable term by
  term"*. **This week the instrument settled**: no alert-denominator repair was needed on any day of
  either burden province, and branch A rose on its own. But the sub-count rule now drops five
  province-days instead of three, so the dominant judgement moved from "which denominator" to "which
  days". The response is to **derive** `s`'s lower tail from that judgement (5th percentile = the
  all-days-included reading) rather than hold it at a fixed width.
* It said λ *"continues to oscillate within ±0.02 of 1.11 and should be read as stable, not trending"*.
  **It did**: 1.12 → 1.10, and on the same in-facility lethality signal, now pointing the other way.
  That the signal reversed within one week supports treating it as noisy and keeping λ's band narrow.
* It applied the **symmetric +0.015 testing credit** and noted the signal had oscillated for five runs.
  **This week only one of the two legs moved favourably**, so half the credit is applied — the rule now
  distinguishes "both legs" from "one leg".
* It listed **"no suspected-case denominator"** among the signals the permitted evidence cannot support.
  **Still true** — `national_cumulative_suspected_cases` remains blank in the CSV from 2026-08-09 (last
  value 1 282 on 2026-08-08) and WHO publishes no suspected-case series.

Net direction of travel: **both sides improved, and for the first time in several runs the improvement
is driven by the death-capture machinery working better rather than by a measurement artefact — but the
case-finding signal moved the other way. Nord-Kivu, now the majority of the death weight, swabbed 92 %
of the bodies its teams reached; Ituri's burial completion and swab ratios recovered; Tshopo's
post-mortem ascertainment restarted; national burial refusals fell by two thirds; the alert cascade
improved on six of seven legs; and no new health zone entered. Against that, more than a third of the
week's confirmations were of people confirmed only after death — the third consecutive worsening —
Nord-Kivu's post-mortem test positivity ran at three to nine times the positivity among living patients,
the 29 October aggregation gap moved further from "pending" towards "permanent", and strikes, seizures
of bodies and armed violence continued to remove people from ascertainment outright.**

---

## 10. Main uncertainties

1. **The partial-sub-count rule is the dominant judgement of this run and it moves the answer a long
   way.** It drops five of twelve province-days in the two provinces holding 93.7 % of the death weight.
   If those swab counts are genuine totals, `s` = 0.523 and the death factor is **1.63×**, far outside
   this run's 80 % interval — and the case factor **2.08×**. The rule is pre-declared, applied
   uniformly, and this week it is **independently falsified on every dropped day** (the published swab
   count is below, or barely equal to, the post-mortem-confirmed community deaths the same sitrep
   reports for the same province — 10 swabs against 13 deaths in Ituri on 19 Nov; 2 against 8 in
   Nord-Kivu the same day; 16 across both burden provinces against 24 nationally on 18 Nov), and
   post-mortem confirmations did not fall on those days (24, 22, 17 community deaths). That is strong but
   not conclusive: the sitreps also record real shortages of burial teams and IPC inputs on exactly those
   days, so some genuine degradation is probably mixed in with the incomplete reporting. The 5th
   percentile of `s` is pinned to the opposite reading for exactly this reason.
2. **`s` rose 0.070 in one week, the largest single-week move of any parameter in this series.** Roughly
   a third of it is the mix shift to Nord-Kivu (which the cumulative-weight sensitivity values at only
   −0.013 on `s`), and the rest is Ituri's and Tshopo's measured recovery on the clean days. The death
   factor series is now 1.32 → 1.28 → 1.34 → **1.26** over four runs; the oscillation is wider than the
   underlying machinery plausibly moves, which is itself a warning that the weekly instrument is noisy.
3. **Window death weights versus cumulative death weights.** `s` is measured on the *window's* deaths but
   applied to the *cumulative* stock, and the two weightings now differ sharply (Ituri 36.7 % of the
   window against 65.7 % of the cumulative). The script prints the cumulative-weighted alternative
   (`s` = 0.740, death factor **1.29×**); the difference is small because Ituri's and Nord-Kivu's capture
   ratios are closer than their weights, but the mismatch is real and would matter more if the two
   provinces diverged.
4. **The capture–recapture bound is back but rests on a single day**, from a pillar whose own reporting
   completeness in Ituri was 29 % (8 of 28 health zones). A proper estimate needs Ituri's line lists with
   their overlap, which the repository does not contain and which remains the single highest-value
   missing dataset here. Its effect on the published answer is small (0.01 on `s`, nothing at two decimal
   places on the death factor).
5. **`r_g` is a judgement formalised as a rule, not a measurement**, and it is the exact boundary with
   the late-reporting task. 0.47 rests on twenty-one days of non-absorption and on WHO's, ECDC's and now
   Africa CDC's non-adoption, against the fact that the 314 were published once by the originating
   agency. With `r_g` = 0 the death factor is **1.32×**; with `r_g` = 1 it is **1.23×**. If the
   late-reporting task finds the 314 pending reconciliation, `r_g` should go back up; if a future sitrep
   absorbs them, `g` and `r_g` resolve at once.
6. **λ fell on the same signal that raised it last week.** In-facility resolved lethality is used because
   it conditions on detection, but it is sensitive to the *composition* of the resolved cohort and to
   discharge policy, neither of which is observable in the repository — and a 9-point move in one week on
   a 231-outcome denominator is well inside sampling noise. At λ = 1.00 the case factor is **1.89**, at
   1.12 **1.77**, at 1.25 **1.65**. If BDBV in this setting truly kills ~50–55 % of *all* symptomatic
   cases (near Kratz's 2012 Isiro 54.8 %), `p/q → 1` and case underreporting collapses towards the death
   figure.
7. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and sits well below. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this in both directions.
8. **The two community signals contradict each other again, in the opposite direction from last week.**
   INSP's flow says the community share of deaths rose to 64.6 %; WHO says it fell to 59.4 %, its lowest
   since August. They cover adjacent, overlapping but non-identical periods, so neither falsifies the
   other; the −0.005 community debit and ρ's retained dispersion carry the conflict without resolving it.
9. **Nearly a quarter of confirmed cases have no recorded outcome.** 2 747 of 11 762 (23.35 %) are
   neither dead nor recovered, and the resolved-outcome CFR is 64.06 %. The delay adjustment corrects
   only the right-censoring of deaths. The harmonisation shows this pool really does contain unrecorded
   deaths. Carried as a wider upper truncation on CFR_adj (0.62) and through `g`, not in CFR_adj's centre.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
    infections were included, ascertainment would be materially lower: Richardson ET, et al., PLoS Negl
    Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
    Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
    total caseload. **No BDBV serosurvey exists for the present outbreak** (a web check on 24 November
    confirmed this again), so it is not assessable and is deliberately excluded from the estimand. It is
    also why ECDC's 3.0–10.2× *infection* multiplier is not comparable with the case multiplier here.
11. **The failure mode is still armed violence, seizure and strikes, not only under-resourcing.** A
    positive body seized from the burial team at Musienene; an ADF attack at Mabalako with 44 bodies
    recorded and an attempted arson of the Beni treatment centre; families burying two bodies without
    securing at Musienene; a *grève sèche* preventing the swabbing of an intercepted body at Pk25 Koteli;
    a control point closed for eight weeks after a provider was killed. Bodies removed by force are never
    swabbed, and the 44 counted at Mabalako are not in any ascertainment denominator at all.
12. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from good-but-contested
    in Nord-Kivu (92 % of reached bodies swabbed, but 7 of 18 rings opened, 153 patients managed outside
    a dedicated centre, 3 of 34 health zones knowing the reporting mechanism, post-mortem positivity
    27–37 %) to moderate in Ituri (76 % of reached bodies swabbed, burial completion 64–81 %,
    risk-communication reporting at 8 of 28 zones, Avakubi closed, Tchomia on strike); to thin in
    Haut-Uélé (3 of 13 laboratories functioning, repeated refusals at Isiro and Watsa); to recovering but
    weak in Tshopo (8 swabs in 40 alerts, 56 % point-of-entry reporting completeness, Bafwasende
    suspended) and **essentially zero in Bas-Uélé** (0 of 6 burial requests completed, no burial team, no
    treatment centre) and unmeasured in the three small provinces.
13. **Signals the permitted evidence does not let me assess.** No serosurvey (mild/asymptomatic
    fraction); no line lists and therefore no true capture–recapture; **no suspected-case denominator** —
    the CSV's column is blank from 2026-08-09 and WHO publishes no series, so "suspected cases never
    tested" **cannot be quantified at all**, the one signal the task names that the permitted evidence
    simply does not support; no age- or sex-specific ascertainment; and no direct measurement of
    care-seeking behaviour beyond the refusal, absconding, strike and attack incidents INSP records.
14. **The external anchors are the weakest-dated input and got older again.** Africa CDC / INRB /
    Imperial's 30–40 % is from August, WHO's "two to four times" from July, BlueDot and ECDC from May and
    June, and web checks on 24 November found nothing newer. A reader who treated any of them as current
    would put the case factor nearer 2.0–3.3×, at or above this forecast's 90 % upper bound. They are
    used to keep the lower tail wide, not to set the level.
15. **Fitted-prior approximation.** The Beta priors for `s`, strand 2, `β_cases` and `r_g` are pinned to
    their mean and their 5th percentile by bisection, so their achieved 95th percentiles differ slightly
    from any third target. The effect is to make the upper tails of the reporting rates marginally more
    generous than intended, i.e. the published factors' *lower* bounds (1.41 cases, 1.11 deaths) are a
    touch lower than a three-moment fit would give.
16. **A missing WHO vintage.** The repository contains WHO external situation reports 25 and 27 but not
    26, so the weekly WHO series used for ρ, burial completion, contact follow-up and the alert cascade
    has a one-week hole between 7 and 15 November. Week 45's figures are known only as comparators
    quoted inside report 27.

---

## 11. Self-check (reproduced by the model script, re-read off the written CSV)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all 6 rows —
  **pass** (maximum published reporting rate 0.903, so no row is at 1.0 and no factor at 1.00).
* Per metric the three quantities are the same distribution under the monotone transforms, for the median
  **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels — maximum absolute
  error **1.1e-16** for the rates and **5.0e-3** for the factor (the 2-dp rounding) — **pass**. The
  reporting-rate quantiles are rounded to 3 dp *first* and the other two quantities derived from those
  rounded values, so the published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90`
  (24 columns, byte-identical to `forecasts/underreporting/2026-11-17_full.csv`'s header, verified by
  the script and by `diff`); no `horizon` or `days_from_anchor` column; `country` = `DRC` on every row;
  one anchor (`2026-11-20`); rates to 3 dp and the factor to 2 dp on every value — **pass** (both
  precisions asserted in the script).
* Cases and deaths differ by 0.239 in reporting rate (0.554 vs 0.793), justified in §8 from the different
  capture mechanisms — cases pass through a seven-stage alert-to-test funnel of which only 51.6 % of
  validated suspects reach a treatment centre (WHO: 50.6 % isolated within 24 hours) and in which contact
  follow-up ran at 82.5 % against a 95 % threshold with >1 000 contacts lost, while deaths have a
  dedicated physical capture route that swabbed 76.2 % (Ituri) to 92.5 % (Nord-Kivu) of the bodies teams
  actually reached, at a national burial completion of 90.4 % — and the gap widened this week for the
  reason given in §8.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §5, §6, §7) and the cumulative
  cells are asserted against the series in the script before use; every web input carries a URL and a
  retrieval or publication date (§1.3, §3, §4.4, §4.6, §5, §6).
* The script is deterministic: two consecutive runs produce a byte-identical CSV (md5
  `04c52f9e4d66507aa59ce3eda051ee98`).
* `forecast_date` = 2026-11-24, the pipeline's current UTC date; only information published at or before
  the 2026-11-24 cutoff is used (the newest sources are INSP sitrep n°190 for the reporting day of
  20 November 2026, Africa CDC SitRep 177 of 17 November, ECDC's update of 17 November and WHO external
  situation report 27 with data as of 15 November 2026).
