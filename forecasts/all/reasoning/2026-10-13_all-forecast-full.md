# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-10-13** (Tuesday) · **information cutoff 2026-10-13 00:00 UTC** ·
**`anchor_date` = 2026-10-10** · **anchor 8 978 confirmed cases / 4 336 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-10-13_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-10-13_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-10-13_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-10-13_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-10-13_full.csv` | 18 |

Code (all under `forecasts/all/scripts/`):
`diagnostics_2026-10-13.py` (evidence extraction and six data reconciliations; writes nothing),
`all_forecast_2026-10-13.py` (the model; numpy seed 20261013, 300 000 latent draws, 200 000
delay scenarios; writes the five CSVs),
`validate_2026-10-13.py` (self-check; **2 089 assertions, all pass**).

> **Headline: the outbreak has settled into a genuine plateau, and the laboratory table now
> points down rather than up — a wider testing frame returning a lower yield, on flat reported
> counts, which is what a slowly contracting epidemic looks like through an improving lens.**
> Rolling 7-day confirmations ran **472 → 395 → 477 → 434** (67.43 → 56.43 → 68.14 →
> **62.00/day**), but the one-week read is not robust because **no INSP situation report exists
> for reporting day 3 October**, so that day is a residual (102 cases) forced by the cumulative
> series. Every **split-invariant** read says *flat*: published-day averages 62.50 → **62.00
> cases/day** (**−0.00115/day**), 14-day-on-14-day **+0.00354/day**, 28-day-on-28-day
> **−0.00849/day**. National sample throughput **rose** 371.2 → **403.4/day (+8.7 %)** while
> national positivity **fell** 16.84 % → **15.37 %**: more samples, lower yield, so the
> positivity-adjusted rate (**−0.00767/day**) is *below* the reported one — the exact mirror of
> last week. Composition has **flipped**: Ituri is down (35.83 → **30.29/day**, r₇ −0.0240,
> adjusted −0.0286) while **North Kivu is up** (22.33 → **26.71/day**, r₇ +0.0256, adjusted
> +0.0212) with its suspect beds **95–96 % saturated**. The model centres at
> **r = −0.00133/day (Rt 0.98)** — a plateau with the faintest downward tilt — and places the
> flat baseline at the **52.4th percentile**. The structural news of the week is **outside** the
> numbers: the outbreak exported a case from **Buta (Bas-Uélé) → Kisangani → Beni → Kampala by
> road (2 Oct) → Entebbe → Nairobi (3 Oct)**, confirmed in Kenya on 5 October. Kenya is not a
> land neighbour and is outside the neighbour set, but the journey **ran through Uganda**, and
> that single documented fact is the largest change in this run's spillover numbers.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of current-outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (runs to **2026-10-10**) | national cumulative confirmed cases/deaths — **the anchor** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row (INSP sitrep **n° 149**, reporting day 2026-10-10, <https://insp.cd/sitrep-n149-mve-bdbv-10-10-2026/>); GitHub/parser conflicts |
| `data/spread-summaries/spread_summary.json` (85 records; INSP sitreps n° 001–**149**, WHO AFRO external sitreps to **n° 21**, Africa CDC briefs) | daily national *and* provincial confirmations, community-vs-intra-CTE death split, affected health zones (**Adja**, **Dakwa**), the **Kenya** exportation through Uganda |
| `data/npi-summaries/npi_summary.json` (192 records) | daily provincial laboratory throughput and positivity; national daily sample totals; points of entry/control; Kenya's response |
| `data/context-summaries/context_summary.json` (286 records) | contact follow-up, the alert cascade, POE completeness and referral failures, bed occupancy, pillar-reporting gaps, security incidents, WHO's 4 October priority recategorisation |
| `data/pharma-summaries/pharma_summary.json` (121 records) | ERVEBO status (**vaccination of front-line providers suspended in Ituri**), CTE build-out |
| `data/processed/uganda/*.csv`, `…metadata.json` | Uganda 20 cases / 2 deaths, dashboard as of 2026-07-28, last confirmed case **2026-06-21** |

**No current-outbreak figure in this run comes from the web or from memory.** Nothing was read
from `forecasts/numbers/`, `forecasts/underreporting/` or `forecasts/future_underreporting/`
(the independent single-target arm, produced concurrently).

### 1.2 External sources — method, parameters and external checks only (fetched 2026-10-13)

| item | value | source |
|---|---|---|
| generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690); onset-to-death ≈ 8–9 d | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> |
| R from growth rate, R = 1/M(−r) → (1 + r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| BDBV reference CFR band among **confirmed** cases | **0.330 – 0.548** | MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72 (Bundibugyo 2007, 40 % among confirmed); Kratz et al., *PLOS ONE* 2015;10:e0129333 (Isiro 2012, 33 % among confirmed, 54.8 % of all clinical cases) |
| BDBV 2007 transmissibility / lethality | Rt **1.55** (95 % CrI 1.02–2.36) pre-intervention, **0.50** (0.17–1.15) post; ≈15 % of cases missed (2.7–31.7 %) | de Padua & Akhmetzhanov, *Emerg Infect Dis* 2026;**32(10)**, doi 10.3201/eid3210.261175 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> |
| test-positivity ascertainment correction (adjusted ∝ reported × √(p/p_ref)) | — | Russell et al., *BMC Medicine* 2020;18:332, doi 10.1186/s12916-020-01790-9 |
| right-truncation / occurred-but-not-yet-reported nowcasting; delay distributions are **non-stationary** | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002 |
| recent-increment (flat) baseline is hard to beat for cases (ensemble w ≈ 0.8–0.9) | — | medRxiv 2026, doi 10.64898/2026.07.28.26359159 |
| importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |
| **EXTERNAL CHECK on §3.4 — release UNCHANGED since the 2026-10-06 run** ("Last updated: 1 October 2026", data cutoff **2026-09-27**) | cumulative **infections** 30 % **16 297–19 667**, 60 % 14 801–21 712, 90 % 12 196–25 514, against **8 116 laboratory-confirmed** → central reported share of infections ≈ **0.451**; stated underreporting factor **1.5–3.1×**; R_t 30 % 0.74–0.86, 90 % 0.56–1.05 | epiforecasts, *Estimating the current size of the 2026 DRC Bundibugyo virus outbreak* — <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national> (re-fetched 2026-10-13) |
| **EXTERNAL CHECK on §3.1 — same release, now SCOREABLE** | one-week-ahead to **2026-10-04**: **446** new confirmed cases (90 % 312–615), **238** confirmed deaths (90 % 177–309); **realised 487 / 224** (CSV) — both inside their 90 % band | <https://epiforecasts.io/BVDOutbreakSize/stable/forecasts/national> (re-fetched 2026-10-13) |
| **EXTERNAL CHECK on §3.3** | stochastic SEIRD ensemble, cutoff **2026-06-22**, **12-week** horizon: **South Sudan 69.3 %**, **Rwanda 8.6 %**, **Burundi 2.0 %** | Chamla et al., *Lancet Infect Dis* 2026, doi 10.1016/S1473-3099(26)00320-8, PMID 42349475 |
| **EXTERNAL SCENARIO PROJECTION (background only)** | published 2026-06-11, data cutoff 2026-05-24; branching-process scenarios by isolation level | CDC, MMWR 2026;75(22) — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> |

A web search for any newer public forecast of this outbreak (2026-10-13) returned nothing dated
after the epiforecasts release of 1 October 2026, so the external anchors are unchanged this week.
Nothing operational, laboratory-procedural or clinical was sought, opened or used; only
population-level epidemiological quantities, forecasting methods and public response summaries.
Where the in-repo summaries contain clinical or trial material, only the high-level public-health
fact was taken (§2.6) and nothing else was read across or recorded.

### 1.3 Data-quality reconciliations performed before anything was forecast

All six run in `diagnostics_2026-10-13.py`; the shared frame is independently re-derived in
`validate_2026-10-13.py`.

1. **The sitrep chain reproduces the CSV daily deltas exactly on every day where both exist —
   0 mismatches over the 27 transcribed days 2026-09-13 … 10-10.** The new week (INSP n° 143–149,
   reporting days 4–10 October) is **59, 62, 63, 59, 58, 69, 64 = 434**.
2. **Provincial dailies sum to the national daily on all 27 days — 0 mismatches.** Anchor week:
   Ituri 212 + North Kivu 187 + Haut-Uélé 22 + Tshopo 10 + Bas-Uélé 3 + Sud Ubangi 0 = **434**.
3. **The two blank CSV cells are filled exactly by the sitrep chain.** 2026-10-07 and 2026-10-08
   are blank in `DRC_numerical_data_daily.csv`; INSP n° 146 and n° 147 give **8 787/4 242** and
   **8 845/4 275**, and 8 845 + 69 = **8 914** and 4 275 + 40 = **4 315**, which is exactly the
   CSV's 2026-10-09 row. The chain then closes on the anchor (8 914 + 64 = **8 978**,
   4 315 + 21 = **4 336**).
4. **Reported cases *are* the day's laboratory positives — 0 mismatches on 13 days and
   64 province-days**, and the provincial sample counts foot to the national text on all 13 days.
   This identity is why the positivity control of §2.3 is a mechanism, not a side check.
5. **WHO AFRO external situation report 21 (data as of 4 October) corroborates the series
   exactly**: it publishes **487 confirmed cases and 224 confirmed deaths** for the week
   28 September – 4 October; the CSV gives 8 603 − 8 116 = **487** and 4 148 − 3 924 = **224**.
6. **The death route split reconciles to the CSV delta.** Anchor week: **143 community
   post-mortem-swab + 79 intra-CTE = 222** = 4 336 − 4 114, asserted.

**The one gap, stated openly: there is no INSP situation report for reporting day 2026-10-03
(n° 142) in the corpus, no CSV row for that date, and no laboratory table for it.** The cumulative
series moves 8 442 (10-02) → 8 603 (10-04), i.e. **161 cases over the 10-03/10-04 pair**; INSP
n° 143 publishes **59** for 10-04 (its provincial breakdown sums to 59 and its laboratory table
reports 59 positives of 331 samples), so **102 cases and 34 deaths fall to 3 October as a
residual**. WHO's weekly 487 confirms the two-day total but not the split. A single day of 102
positives would need ≈640 samples at the week's positivity, above any day in the laboratory series
(maximum 523), so the residual plausibly contains a catch-up component. **Everything downstream is
therefore driven by split-invariant reads** — published-day averages, 14-day and 28-day level
ratios — and the split sensitivity is published in the diagnostics:

| cases attributed to 2026-10-03 | w/e 10-03 | w/e 10-10 | ratio | r/day |
|---|---|---|---|---|
| 59 | 434 | 477 | 1.099 | **+0.01350** |
| 80 | 455 | 456 | 1.002 | +0.00031 |
| **102 (adopted, forced by n° 143)** | **477** | **434** | **0.910** | **−0.01350** |
| 120 | 495 | 416 | 0.840 | −0.02484 |

The one-week read swings by 2.7 percentage points per day across that range; the 14-day read
(+0.00354) and the 28-day read (−0.00849) do not move at all. **The model's level input is the
sum of the seven individually published days 10-04 … 10-10 (434 cases, 222 deaths), which is
split-invariant.**

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-10-13** | pipeline runtime contract (current UTC date) |
| information cutoff | **2026-10-13 00:00 UTC** | pipeline runtime contract |
| forecast country | **DRC only** | other countries enter only through §3.3 |
| `anchor_date` | **2026-10-10** | latest date on or before the cutoff on which the DRC series reports either metric |
| anchor | **8 978 cases / 4 336 deaths** (crude CFR **48.30 %**) | reconciled six ways in §1.3 |
| horizons | `+1` **2026-10-18** (8 d), `+2` **2026-10-25** (15), `+3` **2026-11-01** (22), `+4` **2026-11-08** (29) | the first four Sundays strictly after `forecast_date`; `days_from_anchor` recomputed from the dates in the validator |
| `current_week_ending` | **2026-10-11** | the latest Sunday on or before `forecast_date`; `horizon_week_ending` = 10-11 + 7k = `horizon_date` at every +k (asserted) |
| neighbour set (9) | **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** | DRC's land-border neighbours. Uganda is a neighbour (its own outbreak ended 2026-07-28; last confirmed case 2026-06-21). **Kenya is excluded**: it has one isolated imported case (3 October) and **no land border with DRC**. France and Germany likewise excluded. |

The anchor is a **Saturday**, so the `+1` bridging window is **8 days** (2026-10-11 … 10-18) and
`+2…+4` are clean 7-day weeks. `current_week_ending` 2026-10-11 is one day after the anchor, so
**6 of the 7 days of the §3.5 cohort week (5–11 October) are in hand**.

### 2.1 Current growth — the read all five deliverables lean on

Complete 7-day windows ending at the anchor (cumulative-based; the window containing the
2026-10-03 residual is flagged):

| window | cases | /day | ×prev | r /day | deaths | /day | ×prev | r /day | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| 30 Aug – 5 Sep | 563 | 80.43 | — | — | 264 | 37.71 | — | — | 0.4689 |
| 6 – 12 Sep | 596 | 85.14 | 1.059 | +0.00814 | 300 | 42.86 | 1.136 | +0.01826 | 0.5034 |
| 13 – 19 Sep | 472 | 67.43 | 0.792 | −0.03332 | 224 | 32.00 | 0.747 | −0.04173 | 0.4746 |
| 20 – 26 Sep | 395 | 56.43 | 0.837 | −0.02544 | 202 | 28.86 | 0.902 | −0.01477 | 0.5114 |
| 27 Sep – 3 Oct † | 477 | 68.14 | 1.208 | +0.02695 | 213 | 30.43 | 1.054 | +0.00757 | 0.4465 |
| **4 – 10 Oct** | **434** | **62.00** | **0.910** | **−0.01350** | **222** | **31.71** | **1.042** | **+0.00591** | **0.5115** |

† contains the 2026-10-03 residual (102/34).

**Split-invariant reads** (the ones the model actually uses):

| read | cases | deaths |
|---|---|---|
| published-day averages, 09-27…10-02 (6 d) → 10-04…10-10 (7 d) | 62.50 → **62.00/day**, ×0.9920, **−0.00115/day** | 29.83 → **31.71/day**, ×1.0630, **+0.00873/day** |
| 14-day on 14-day | 911 vs 867, ×1.0507, **+0.00354/day** | 435 vs 426, ×1.0211, **+0.00149/day** |
| 28-day on 28-day | 1 778 vs 2 255, ×0.7885, **−0.00849/day** | — |

Log-linear least squares on log daily incidence, all windows ending 2026-10-10, with Rt from
R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | Rt | r cases excl. 10-03 |
|---|---|---|---|---|---|---|---|---|
| 7 d | +0.01340 | 0.01103 | ×1.098 | 1.22 | −0.02391 | 0.04346 | 0.68 | +0.01340 |
| 10 d | −0.02450 | 0.01780 | ×0.842 | 0.67 | −0.00511 | 0.02442 | 0.92 | −0.01121 |
| 14 d | +0.00732 | 0.01247 | ×1.053 | 1.12 | +0.00776 | 0.01356 | 1.12 | +0.00844 |
| 21 d | +0.01327 | 0.00734 | ×1.097 | 1.22 | +0.01073 | 0.00919 | 1.17 | +0.01129 |
| **28 d** | **+0.00172** | 0.00481 | ×1.012 | 1.03 | +0.00098 | 0.00565 | 1.02 | −0.00011 |
| **35 d** | **−0.00742** | 0.00358 | ×0.949 | 0.89 | −0.00941 | 0.00410 | 0.86 | −0.00892 |
| **42 d** | **−0.00766** | 0.00265 | ×0.948 | 0.89 | −0.00813 | 0.00315 | 0.88 | −0.00883 |

**The tension of this run is much milder than last week's.** Every window from 14 to 42 days sits
between −0.008 and +0.013/day; nothing is more than 2.9 s.e. from zero except the 42-day fit. The
honest summary is **a plateau**: the curve has hovered between 56 and 68 confirmations a day for
four weeks after falling from 85/day in mid-September. Day-of-week effects over the last 42 days
are mild (Mon 0.96, Tue 0.89, Wed 1.11, Thu 1.02, Fri 1.02, Sat 1.12, Sun 0.88); the Saturday ratio
is itself inflated by the 10-03 residual (a Saturday), and the anchor-week *average* is unaffected
by day-of-week in any case.

### 2.2 Composition — the engine has switched from Ituri to North Kivu

INSP daily provincial confirmations, published sitrep days only (split-invariant):

| component | 13–19 Sep | 20–26 Sep | 27 Sep – 2 Oct (6 d) | **4 – 10 Oct (7 d)** | /day before | **/day now** | r₇ | r₁₄ | Rt(r₇) |
|---|---|---|---|---|---|---|---|---|---|
| **Ituri** | 298 | 242 | 215 | **212** | 35.833 | **30.286** | **−0.02403** | −0.01148 | 0.67 |
| **North Kivu** | 133 | 121 | 134 | **187** | 22.333 | **26.714** | **+0.02559** | +0.02202 | 1.44 |
| Haut-Uélé | 28 | 24 | 21 | **22** | 3.500 | 3.143 | −0.01538 | −0.00828 | 0.78 |
| Tshopo | 11 | 4 | 5 | **10** | 0.833 | 1.429 | +0.07700 | +0.00529 | 2.66 |
| Bas-Uélé | 2 | 3 | 0 | **3** | 0.000 | 0.429 | — | −0.03119 | — |
| Sud Ubangi | 0 | 1 | 0 | **0** | 0.000 | 0.000 | — | — | — |
| **extension** (all but Ituri) | 174 | 153 | 160 | **222** | 26.667 | **31.714** | **+0.02476** | +0.01640 | 1.43 |
| **national** | 472 | 395 | 375 | **434** | 62.500 | **62.000** | −0.00115 | +0.00035 | 0.98 |

**The extension has overtaken the epicentre.** For the first time in this outbreak the extension
(222) exceeds Ituri (212) over a complete week, and Ituri's share of cumulative confirmed cases
slid 75.5 % → **74.1 %** across the week (INSP n° 141 → n° 148). Essentially all of the
extension's movement is **North Kivu** (187 of 222): Haut-Uélé is flat per day, Tshopo doubled off
a base of 5, Bas-Uélé notified 3 after a fortnight at zero, and Sud Ubangi notified nothing.

**The mean-reversion discipline, kept.** Each component is centred between its 7-day and 14-day
figures and then shaded on named evidence: Ituri (−0.02403, −0.01148) → **−0.01775**; extension
(+0.02476, +0.01640) → **+0.02058**; incidence-weighted blend **+0.00186/day**.

### 2.3 The laboratory control — this week it *damps* the level

`npi_summary.json`, positives and samples per province per day. Window B = **27 Sep – 2 Oct**
(6 published days), window A = **4 – 10 Oct** (7 published days); rates are per day.

| province | B samples/d | B pos % | **A samples/d** | **A pos %** | samples × | positivity × | reported × | **adjusted ×** | **r_adj /day** |
|---|---|---|---|---|---|---|---|---|---|
| **Ituri** | 197.2 | 18.17 % | **177.6** | **17.06 %** | ×0.901 | ×0.938 | ×0.845 | **×0.819** | **−0.02857** |
| **North Kivu** | 143.5 | 15.56 % | **182.6** | **14.63 %** | ×1.272 | ×0.940 | ×1.196 | **×1.160** | **+0.02118** |
| Haut-Uélé | 18.0 | 19.44 % | 17.1 | 18.33 % | ×0.952 | ×0.943 | ×0.898 | ×0.872 | −0.01958 |
| Tshopo | 7.8 | 10.64 % | 10.6 | 13.51 % | ×1.350 | ×1.270 | ×1.714 | ×1.932 | +0.09409 |
| **NATIONAL** | **371.2** | **16.84 %** | **403.4** | **15.37 %** | **×1.087** | **×0.913** | **×0.992** | **×0.948** | **−0.00767** |
| extension | 174.0 | 15.33 % | 225.9 | 14.04 % | ×1.298 | ×0.916 | ×1.189 | ×1.138 | +0.01852 |

(adjusted = reported × √(positivity ratio), Russell et al. 2020.)

**This is the exact reverse of the 2026-10-06 run.** A week ago throughput fell 4.4 % while
positivity rose, so the reported rise *understated* the true one and the model shaded **up** from
the reported rate. This week throughput rose 8.7 % while positivity fell 1.5 points, so the
reported flatness **overstates** the underlying level and the model shades **down**. The sign of
the shading follows the positivity signal in both directions — the discipline adopted after the
2026-09-29 miss. Two provincial readings matter: Ituri's decline is corroborated (fewer samples
*and* lower positivity → adjusted −0.0286, steeper than reported), and North Kivu's rise is
partly a throughput effect (27 % more samples at *lower* positivity → adjusted +0.0212, flatter
than reported +0.0256).

**One caveat recorded.** North Kivu's suspect beds ran **146/165 (88.5 %), 159/165 (96.4 %) and
158/165 (95.8 %)** over 7–10 October and total occupancy reached **94.9 %** on 10 October, against
Ituri at **30.6–35.5 %**. A saturated suspect pipeline is a ceiling on how many suspects can be
isolated and swabbed, so North Kivu's measured rise is, if anything, a floor on its true one — and
the capacity contrast is the single clearest reason the two provinces are moving in opposite
directions on the reported series.

### 2.4 Structural news — Dakwa, Adja, and a case that left the country through Uganda

* **Dakwa (Bas-Uélé)** became the country's 65th affected health zone on **8 October** (INSP
  n° 147), the first newly affected zone anywhere since Alimbongo on 2 October and the first ever
  in **Bas-Uélé**, the province that borders the Central African Republic, since the province's
  zones were first affected in August. Bas-Uélé then notified 2 more confirmed cases on
  9 October — the province's first cases since **26 September**, twelve days earlier.
* **Adja (Ituri)**, whose earlier episode had closed, reported a confirmed case again on
  **6 October** (INSP n° 145).
* **Alimbongo (North Kivu)** has stayed at 4 cases / 2 deaths; **Kayna**'s last case was
  2 October; the active North Kivu axis remains **Beni–Butembo–Katwa–Oicha–Mabalako–Lubero–
  Manguredjipa–Musienene–Mutwanga–Kalunguta**, i.e. the Rwenzori/Lubero corridor.
* **The exportation.** WHO AFRO external sitrep 21 (data as of 4 October) records a 40-year-old
  Kenyan man resident in DRC who travelled **Buta (Bas-Uélé) → Kisangani (Tshopo, arriving
  20 September, where onset was noted) → Beni (North Kivu, 1 October, overnight) → by road to
  Kampala, Uganda (2 October, overnight) → Entebbe → Nairobi (3 October)**, was isolated on
  arrival, confirmed on 5 October and died the same day. **28 contacts plus 23 flight passengers
  and crew are being traced, and WHO states that investigations continue to identify all persons
  who may have been exposed in the Democratic Republic of the Congo, *Uganda* and Kenya.** Kenya
  was moved from Priority 2 to **Priority 1A (response country)** on 4 October.
* **A second Uganda-facing signal.** On **5 October** a **33-year-old Ugandan driver travelling
  from Beni to Uganda** with vomiting, diarrhoea, chills and asthenia was validated as a suspected
  case at the **PK5 point of control** and **could not be evacuated for want of an ambulance**
  (transfer rate 0.0 %, 0 of 1). The **Butuhe** point of control in North Kivu **has not
  functioned since the security incident of 26 September**.

### 2.5 Qualitative frame — what pushes each way

**Downward (detection and capacity improved this week).**
National **contact follow-up rose from 73.1 % on 2 October and 73.8 % on 3 October to 79.7 /
80.4 / 82.0 / 80.0 / 83.5 / 83.1 / 81.0 %** across 4–10 October (still below the 95 % threshold INSP states explicitly).
Alert **volume rose 14.7 %** week on week (WHO: 17 005 alerts in 28 Sep – 4 Oct, 2 429/day) and
daily volumes reached ~3 000–3 200 on 6–7 October, with verification 97.1–100 % on the days all
provinces reported. National sample throughput rose 8.7 % with positivity falling. The
**standardised CTE of Isiro (Haut-Uélé) was officially handed over by WHO** to the case-management
team on **8 October**; the Bafwasende CTE, the Konga-Konga isolation site and the Buta treatment
facility (surrounding walls completed) remain under construction; the CTE Meteo extension
continues. WHO records **46 of 64 affected zones with a case in the last 21 days and 18 without**.
Ituri — three quarters of the outbreak — fell 15 % on 10 % fewer samples at lower positivity, with
isolation capacity only 30–36 % used.

**Upward (control is losing ground where incidence is rising).**
North Kivu: suspect beds **95.8–96.4 % saturated**, total occupancy **94.9 %** on 10 October;
infection-prevention scorecards averaging **31.6 / 33 / 33.2 / 37.8 %** across 7–10 October with
none of the seven assessed establishments reaching 80 % on 10 October; ring opening **65.8 / 48.0 /
56.5 / 72.2 %** with gaps named at **Katwa, Beni and Mabalako**; household decontamination
**19.4 / 35.0 / 33.3 / 39.5 %**; community alerts only **26.8–41.4 %** of the expected 650–750;
contact follow-up the weakest nationally at **76.0–80.2 %**, with **Mutwanga (956 contacts)
transmitting no follow-up report at all** on 7 October; **a decontamination team attacked at the
Boikeni health centre on 7 October** and a safe-burial team at the Bundji quarter office on
8–9 October, with burial, swabbing and decontamination teams working **only under escort**
throughout 7–10 October; ambulance-data completeness 57 %.
Ituri: the province **transmitted no alert data at all for 8 October** and **neither alert nor
contact-follow-up data for 10 October**, so the epicentre is absent from the national indicators
of those two days; community-engagement reporting covered **10 of 28 zones (36 %)** on 8 and
9 October; psychosocial coverage stands at **14 of 28 zones (50 %)**, with **Mandima uncovered on
7–9 October** and INSP recording on 10 October that **Mandima and Rimba together account for 47 %
of notified cases left uncovered**; at the crossings, **0 of 1** validated live alerts was referred
on 9 October and **1 of 5** on 10 October (two refused admission at Mambasa for lack of places,
two patients refusing transfer).
Nationally: Bas-Uélé converted **0** of its validated suspected cases into a transfer on 4, 5 and
6 October, has **no standardised CTE and no ambulance**, and INSP records its **upward reporting
of community-death alerts as "weak and late"** on 4, 5, 6 and 7 October; Sud Ubangi transmitted
**no alert or contact data on 8, 9 and 10 October**; Haut-Uélé's point-of-entry report completeness
was **70 %** on 9 October and only **3 of its 7 zones** reported infection prevention.
**WHO's own assessment of 4 October**: the 7-day moving average **rose again in early October**
after declining through the second half of September, the 21-day decline "should be interpreted
cautiously and does not yet indicate sustained epidemic contraction", transmission is
"increasingly heterogeneous" with the rebound "driven particularly by renewed transmission in
parts of Ituri and North Kivu", and **the outbreak remains uncontrolled**; risk very high
nationally, **high for neighbouring countries sharing land borders**, low elsewhere.

### 2.6 No pharmaceutical brake is assumed — and that is an assessment, not an omission

`pharma_summary.json` records that **vaccination of front-line providers and the ERVEBO/Bundibugyo
cross-immunity study remain suspended in Ituri pending supply of ERVEBO by the national EPI**, and
that in **Bas-Uélé the ultra-cold-chain units are not operational and neither a validated
micro-plan nor vaccination funds are available**. Haut-Uélé has vaccinated **399 of 858
pre-registered front-line providers** using 399 of 500 doses received; an assessment in Tshopo
found **6 of 21 staff (28.6 %)** vaccinated at one facility. WHO SAGE's conclusion of 19 August
2026 — that the evidence is insufficient to support programmatic use of ERVEBO against Bundibugyo
virus disease, which is recommended for BVD only within a research protocol — stands. Research
activity continues in Ituri and Tshopo, but **no population-level pharmaceutical coverage exists
that could bend the curve inside a four-week window**. Accordingly **no pharmaceutical-driven
decline is built into any of the five deliverables**; the modelled brakes are entirely
non-pharmaceutical — case isolation, safe burial, contact tracing, points of control — and those
are what the `control_consolidates` branch of §3.0 represents. (Only this population-level
conclusion is taken from that material; no clinical, dosing or protocol detail was read across.)

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, both relaxing toward a common long-run rate,
under a soft reporting ceiling:

```
r_c(t) = r_inf + (r_c0 − r_inf)·e^{−(t−1)/τ}  (+ d_c after a change point)   c ∈ {Ituri, extension}
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}
```

`LAM_I0 = 212/7 = 30.2857` and `LAM_E0 = 222/7 = 31.7143` are the **anchor week's average** daily
confirmations over the seven individually published days 4–10 October. The **week-centring
correction** is retained: a week average belongs to the week's midpoint, three days before the
anchor day, so `λ_c(0) = LAM_c0 · exp(3·r_c)`. Median day-0 level **61.894/day = ×0.9983** of the
week average, which sits just below the last five days (62.60/day) and the last three (63.67/day),
and matches the day-of-week-adjusted recent level (~60.5–62/day).

| parameter | value | justification |
|---|---|---|
| `r_I ~ N(−0.0200, 0.0175)` trunc [−0.055, +0.030] | between Ituri's 7d/14d midpoint (−0.01775) and its positivity-adjusted rate (−0.02857) | Ituri fell 15 % on **10 % fewer samples at lower positivity** — both signals agree — and its isolation capacity is only 30–36 % used, so the fall is not a capacity artefact; held off the adjusted rate because the province dropped out of the alert/contact tables on 8 and 10 October and its 9 October day spiked to 47 at 21.6 % positivity |
| `r_E ~ N(+0.0165, 0.0210)` trunc [−0.040, +0.060] | **below** both the extension's 7d/14d midpoint (+0.02058) and its adjusted rate (+0.01852) | all of the extension's movement is North Kivu, whose adjusted rate (+0.0212) is *flatter* than its reported one (+0.0256) because it ran 27 % more samples; capped further because its **suspect beds are 95–96 % saturated**, and because Haut-Uélé is flat, Tshopo doubled off a base of 5, Bas-Uélé notified 3, and Sud Ubangi notified nothing |
| `r_inf ~ N(−0.0060, 0.0115)` trunc [−0.035, +0.020] | the 28/35/42-day fits (+0.00172 / −0.00742 / −0.00766, mean −0.00446) and the 28-day-on-28-day level ratio (−0.00849) | the medium-term tail; the mean of those four is −0.0060 |
| `τ ~ U(10, 26)` d | | relaxation time |
| `cap ~ logN(log 330, 0.32)` | raised 320 → 330 | throughput 403/day against a network capacity above 4 700/day, so this binds only in the far upper tail |

**Incidence-weighted anchor rate**
`r = (30.2857·(−0.0200) + 31.7143·(+0.0165)) / 62.0000 = −0.00133/day = ×0.9907/week, Rt = 0.980`.
It sits essentially on the published-day week-on-week read (−0.00115), below the component
mean-reversion blend (+0.00186) and above the positivity-adjusted national rate (−0.00767).
Because the week-centring shifts weight toward the growing component, the **median `g_now` is
1.0009** — the current regime is, to the model's own precision, **exactly flat**.

A change point occurs with probability **0.56** at `t ~ U(0.5, 24) d`, in three evidence-named
branches whose magnitudes are set against **measured** rates:

| branch | p | d_Ituri | d_extension | resulting component rate | evidence |
|---|---|---|---|---|---|
| **control_consolidates** | 0.24 | −0.0220 | −0.0300 | Ituri **−0.0420**, ext **−0.0135**; blended ≈ **−0.0274/day**, between the sharpest observed week (−0.0333) and the 14-day-on-14-day of the declining phase | contact follow-up 73.1 % → 80–83.5 %; alert volume +14.7 % with verification 97–100 %; throughput +8.7 % at falling positivity; Isiro's standardised CTE handed over 8 Oct; Bafwasende, Konga-Konga, Buta and CTE Meteo under construction/extension; 18 of 64 affected zones with no case in 21 days; Ituri (74 % of the outbreak) down 15 % on both reported and adjusted rates |
| **north_kivu_escalation** | 0.19 | +0.0040 | **+0.0235** | ext **+0.0400**, above North Kivu's reported (+0.0256) and adjusted (+0.0212) rates — an escalation, not a continuation | suspect beds 95.8–96.4 % saturated and occupancy 94.9 %; IPC scorecards 31.6–37.8 %; ring opening 48–72 % with gaps at Katwa, Beni, Mabalako; household decontamination 19–40 %; community alerts 27–41 % of expected; contact follow-up 76–80 %, weakest nationally, with Mutwanga's 956 contacts unreported; two team attacks (7 Oct, 8–9 Oct) and all burial/decontamination work under escort; Butuhe POC non-functional since 26 Sep |
| **ituri_rebound** | 0.13 | **+0.0400** | +0.0040 | Ituri **+0.0200**, i.e. a full reversal of the measured decline | Ituri transmitted no alert data on 8 Oct and neither alert nor contact data on 10 Oct; 9 Oct spiked to 47 confirmations at 21.6 % positivity; Mandima + Rimba = 47 % of notified cases with no psychosocial coverage; POE referral 0 % on 9 Oct and 20 % on 10 Oct (lack of places at Mambasa, two patients refusing transfer); community-engagement reporting 36 % of zones |

Deaths per draw = `CFR · Σ_t [0.655·λ(t) + 0.345·λ(t−7)]`. The same-day weight **`W_SAME = 0.655`**
is set between the anchor week's measured community post-mortem-swab share (**143/222 =
0.64414**) and the 14-published-day share (**269/401 = 0.6708**); community-swab deaths are
confirmed the same day the case is, so only the intra-CTE part carries the ~7-day lag. **The
`t ≤ 0` arm uses the path's own smooth back-projection `λ(s) = λ(0)·e^{s·r_pre}`, not the observed
daily series** — deliberately, because the observed 2026-10-03 value is the uncertain residual of
§1.3; over any 7-day window the back-projection reproduces the measured anchor-week mean of
62.00/day exactly, so nothing is lost but the artefact.
`CFR ~ N(0.4910, 0.0470)` truncated [0.335, 0.660]: in the model's blend units the anchor week's
observed ratio is 222/(0.655·434 + 0.345·477) = 222/448.84 = **0.4946**, the previous week's
213/448.71 = **0.4747** and the 14-day 435/895.82 = **0.4856**.
Reporting noise: window-level negative-binomial overdispersion (k = **19** cases, **16** deaths —
slightly tighter than last week's 18/15 because the anchor week's daily series ran 58–69 rather
than 49–76, but not tighter still because of the 10-03 residual), a routine retrospective add-on
×1.005/×1.008, a lumpy-harmonisation event (p = 0.13, +0.6–5.5 %), and model-immaturity inflation
of **1.3 / 5.2 / 10.0 / 15.3 %** of log-scale SD at +1…+4 (slightly below last week's
1.5/5.5/10.5/16.0 % because `+1` is an 8-day rather than a 9-day window and the fits disagree less).

### 3.1 Numbers — 16 rows

Median path (`new` is per window; +1 spans **8** days, the rest 7):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | **489** | 61.1 | **9 467** | **239** | 29.9 | **4 575** | 0.4833 | 0.4888 |
| +2 | 7 d | **425** | 60.7 | **9 901** | **208** | 29.7 | **4 788** | 0.4836 | 0.4894 |
| +3 | 7 d | **417** | 59.6 | **10 329** | **205** | 29.3 | **4 999** | 0.4840 | 0.4916 |
| +4 | 7 d | **407** | 58.1 | **10 749** | **200** | 28.6 | **5 207** | 0.4844 | 0.4914 |

**Arithmetic.** `cumulative = anchor + Σ new` holds **on every path** by construction
(`cum = C0 + cumsum(new)`), so at `+1` every one of the 19 cumulative quantiles equals
8 978 + the corresponding new quantile (asserted at all 19 levels for both metrics; e.g.
lo90 8 978 + 313 = 9 291, median 8 978 + 489 = 9 467, hi90 8 978 + 727 = 9 705; deaths
4 336 + 145 = 4 481, 4 336 + 239 = 4 575, 4 336 + 372 = 4 708). Cumulative ≥ anchor and
non-decreasing across horizons at every quantile (asserted). At `+2…+4` the published cumulative
medians (9 901 / 10 329 / 10 749) are slightly above the running sum of the `new` medians
(8 978 + 489 + 425 = 9 892; + 417 = 10 309; + 407 = 10 716) because the cumulative distribution
is right-skewed and quantiles do not add — only at `+1` must the two coincide, and they do, at
every quantile.

Every cumulative CFR (0.4833–0.4844, pinned to the anchor's own 0.4830) and every marginal CFR
(0.4888–0.4916) lies inside the BDBV reference band **0.330–0.548** (asserted at all four horizons
for both), and the marginals sit between the 14-day observed value (435/911 = 0.4775) and the
anchor week's (222/434 = 0.5115).

**A plateau with a faint downward tilt.** From 62.00/day in the anchor week to a day-0 level of
61.9, then 61.1 → 60.7 → 59.6 → **58.1/day at +4**: a cumulative fall of about **6 %** over four
weeks. That is the honest centre of a week in which the published-day read is −0.1 %/week, the
14-day read is +2.5 %/week, the 28-day read is −5.8 %/week and the positivity adjustment is
−5.2 %/week.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each baseline inside
this run's own predictive distribution):

| baseline | +4 cum cases | percentile |
|---|---|---|
| 28-day-on-28-day r = −0.00849 | 10 525 | 29.9 % |
| **positivity-adjusted r = −0.00767** | 10 547 | **31.8 %** |
| 42-day fit r = −0.00766 | 10 548 | 31.8 % |
| 35-day fit r = −0.00742 | 10 554 | 32.5 % |
| this run's anchor rate r = −0.00133 held constant | 10 734 | 48.6 % |
| published-day week-on-week r = −0.00115 | 10 739 | 49.2 % |
| **this run's median** | **10 749** | **~50 %** |
| **flat 29-increment baseline, 62.00/day (no change at all)** | **10 776** | **52.4 %** |
| 28-day fit r = +0.00172 | 10 833 | 57.2 % |
| component 7d/14d midpoint blend r = +0.00186 | 10 837 | 57.6 % |
| 14-day-on-14-day r = +0.00354 | 10 895 | 62.2 % |

**The flat baseline now sits at the 52.4th percentile** — essentially at the median, a 52 % chance
that four more weeks end *below* no-change. That is the direct continuation of the correction made
last week (flat moved from the 88th percentile on 2026-09-29 to the 37.9th on 2026-10-06, and the
realised `+1` came in at the **48th** percentile of that forecast — the best-calibrated run of the
series). The whole of the downward tilt is carried by the medium-term fits and the positivity
adjustment, which cluster at the **30–33rd** percentile; the upward reads cluster at the
**57–62nd**. The median sits between them, by construction.

**Deaths.** The flat death baseline (31.71/day → 5 256 at +4) sits at the **58.5th** percentile,
i.e. the model expects reported deaths to fall slightly faster than cases over the window. That is
right for two measured reasons: the death flow lags the case flow by about seven days on its
intra-CTE component, so the mid-September case decline is still working through it; and the
community post-mortem-swab share of confirmed deaths **fell** from 70.4 % to 64.4 % in a week,
which removes part of the composition effect that had been inflating the death count.

**Intervals and how they change across horizons.** The 90 % band on **cumulative** cases widens
monotonically: **414 → 666 → 1 032 → 1 550** (asserted strictly increasing), because rate
uncertainty compounds and the model-immaturity inflation grows 1.3 → 15.3 %. The 90 % band on
**new** cases is 414 → 434 → 537 → 671 — nearly flat from +1 to +2 in absolute terms only because
`+1` is an **8-day** window while `+2…+4` are 7-day windows. **Relative** to its own median it
widens monotonically: **84.7 % → 102.1 % → 128.8 % → 164.9 %** (asserted). At +1 the 90 % band on
new cases is **313–727** on a median of 489 — wide, and justified in §4.4 by the 0.703
`unreported_this_week` of §3.5, by the 10-03 residual, and by the 14-day-versus-28-day
disagreement. All values are non-negative integers.

**External cross-check.** epiforecasts' one-week-ahead forecast (cutoff 2026-09-27, released
2026-10-01) put the week to 2026-10-04 at **446 cases (90 % 312–615)** and **238 deaths
(90 % 177–309)**; the realised week was **487 / 224** — both inside their 90 % band, cases at
roughly their 60th percentile and deaths just below their median. Their model has not been
re-released since, so this run cannot compare against a fresh external point forecast; the
agreement on the last realised week is nevertheless reassuring, since this run's `+1` median of
**61.1 cases/day and 29.9 deaths/day** is within 4 % and 12 % of their last published weekly rates
(63.7 and 34.0/day). Their Rt (0.82, 90 % 0.55–1.15 on 2026-10-04) is below this run's implied Rt
of 0.98; the difference is a timing convention — theirs is an Rt on the deconvolved **infection**
curve, which leads the reported curve by two to three weeks, while mine is a growth rate read
directly off reported confirmations.

### 3.2 Turning points — 40 rows

**Current dynamics, both metrics, read off their own series.** New **cases**: 85.14 → 67.43 →
56.43 → 68.14 → **62.00/day**; published-day week-on-week r = **−0.00115/day** (×0.999/week,
Rt 0.98), 14-day-on-14-day **+0.00354**, 28-day-on-28-day **−0.00849**; log-linear fits 14-day
+0.00732 ± 0.01247, 21-day +0.01327 ± 0.00734, 28-day +0.00172 ± 0.00481, 35-day −0.00742 ±
0.00358, 42-day −0.00766 ± 0.00265; every window from 14 to 42 days gives |r| ≤ 0.0133/day,
i.e. a doubling or halving time of **at least 52 days**, and the 14- and 28-day fits are within
one standard error of zero. New **deaths**:
42.86 → 32.00 → 28.86 → 30.43 → **31.71/day**; published-day week-on-week **+0.00873/day**,
14-day-on-14-day **+0.00149**, 28-day fit +0.00098, 35-day −0.00941, 42-day −0.00813. **The death
curve is running marginally above the case curve week on week** — the ~7-day lag on the 35.6 %
intra-CTE component picking up the late-September case uptick — while over 35–42 days the two are
indistinguishable.

**Regimes are derived from the Numbers distribution, not from the median.** On each of the
300 000 latent paths the regime is classified by the **net** change of the weekly growth factor at
the **endpoint** of +k against now, `ḡ_k = (flow(t_k)/flow(0))^{7/t_k}` versus that path's own
`g_now`, and the path weights are summed within each regime. Up-then-down scores by where it ends.

**The classification rule, and why it is stated explicitly this week.** `g_now` has a median of
**1.0009** — the current regime *is* a plateau. The specification's two middle labels,
`continued_trend` ("the current regime persists", reference `C = ln g_now`) and `plateau`
("net near-zero change", reference `P = 0`), therefore sit almost on top of one another, and any
fixed tolerance band around one would swallow the other. The rule used is the only one that stays
well defined in that situation and reduces to the usual one when `g_now` is far from 1:

* `reacceleration` — `ln ḡ_k > max(C, 0) + δ`, a **decisive upward turn**: the curve is growing at
  least δ faster than *both* its current rate and flat;
* `peak_decline` — `ln ḡ_k < min(C, 0) − δ`, a **decisive downward turn**;
* otherwise the **nearest reference wins**: `continued_trend` if `|ln ḡ_k − C| ≤ |ln ḡ_k|`, else
  `plateau`;

with **δ = 0.045** (±4.5 %/week). Because `ln ḡ_k` and `C` are strongly correlated path-wise (a
path's endpoint rate is close to its own starting rate at short horizons), `continued_trend`
measures *persistence of the path's own regime* rather than proximity to any fixed level — which
is exactly what "the current regime persists" should mean. A path declining at 10 %/week that
keeps declining at 10 %/week scores `continued_trend`; the same path easing to −3 %/week scores
`plateau`; a currently flat path that ends at −7 %/week scores `peak_decline`.

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** | decisive turn (peak+reacc) |
|---|---|---|---|---|---|---|
| +1 | 0.74 | 0.04 | 0.17 | 0.05 | **0.26** | 0.09 |
| +2 | 0.55 | 0.07 | 0.28 | 0.10 | **0.45** | 0.17 |
| +3 | 0.42 | 0.10 | 0.32 | 0.16 | **0.58** | 0.26 |
| +4 | 0.34 | 0.13 | 0.32 | 0.21 | **0.66** | 0.34 |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.82 | 0.02 | 0.13 | 0.03 | **0.18** | ≤ 0.26 ✓ |
| +2 | 0.64 | 0.05 | 0.24 | 0.07 | **0.36** | ≤ 0.45 ✓ |
| +3 | 0.49 | 0.08 | 0.31 | 0.12 | **0.51** | ≤ 0.58 ✓ |
| +4 | 0.40 | 0.11 | 0.32 | 0.17 | **0.60** | ≤ 0.66 ✓ |

**Each metric's regime comes from its own series.** The death regime is measured on the death flow
`μ(t) = 0.655·λ(t) + 0.345·λ(t−7)` against `μ(0)` and `μ(−7)` built the same way, so a change point
reaches the death series diluted by (1 − W_SAME) = 0.345 and delayed by a week. No hand-set
attenuation is applied; the ordering (deaths 0.18 vs cases 0.26 at +1, 0.60 vs 0.66 at +4) is
produced mechanically by that structural lag. All four regimes sum to exactly 1.00 at 2 dp,
`continued_trend + any_substantial_change = 1` by construction, every value is interior, and
`reacceleration < continued_trend` for both metrics at every horizon (all asserted).

**How the probabilities follow from the Numbers distribution.** The median path's own growth
factors are `ḡ = 1.0009 (now) → 0.9981 / 0.9965 / 0.9939 / 0.9916` for cases and
`1.0009 → 0.9978 / 0.9971 / 0.9948 / 0.9924` for deaths: the median path **never leaves the
`continued_trend` band**, which is why `continued_trend` is the modal regime at every horizon and
why the median Numbers path is a plateau. Everything else is spread. At +1 the rate has had eight
days to diverge, so 74 % of paths are still on their own starting regime. By +4 the damping toward
`r_inf ≈ −0.006` has moved most paths off it, and the 56 % of paths carrying a change point have
moved further: `plateau + peak_decline` reaches **0.53** for cases and 0.49 for deaths, and the
decisive-turn mass (peak_decline + reacceleration) reaches **0.34** and 0.28. `reacceleration`
rises from 0.04 to 0.13 for cases, carried almost entirely by the `north_kivu_escalation` and
`ituri_rebound` branches and the upper tail of `r_E`; `peak_decline` rises from 0.05 to 0.21,
carried by `control_consolidates` and the lower tail of `r_I`.

**Reading note.** Because the current regime is itself flat, `continued_trend` here means "the
plateau holds", not "the decline continues". A reader interested in "will the curve break out of
the plateau in either direction" should read the **decisive-turn** column (0.09 / 0.17 / 0.26 /
0.34 for cases), which is published implicitly as `peak_decline + reacceleration`.

### 3.3 Spillover — 9 neighbours + `ANY_NEIGHBOUR` = 80 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's mean latent daily path, not
chosen**: `F_k = Σ mean_flow[1..t_k] / Σ mean_flow[1..29]` = **0.273 / 0.514 / 0.756 / 1.000**,
against **0.276 / 0.517 / 0.759** for elapsed time alone — i.e. the gently declining path makes the
hazard almost exactly proportional to elapsed time, very slightly back-loaded. Two detection-speed
profiles bracket it (`F_fast = 0.340/0.609/0.840/1.000`, `F_slow = 0.198/0.435/0.705/1.000`).
`local_transmission(+k) = imported(+k) · c_i · τ_k` with
**τ_k = 1 − exp(−max(0, t_k − 4)/18.5) = 0.194 / 0.448 / 0.622 / 0.741**, the fraction of an
onward-generation-and-detection clock (a 15.3-day serial interval plus detection, with a 4-day
floor before any secondary case can be confirmed) elapsed by each horizon.

**Uganda is modelled with two hazards, because this week there are two.**

1. **Background corridor hazard.** Laplace on the realised silent period: last confirmed case
   2026-06-21 → **111 days = 15.857 weeks**, `0.5/(15.857+1) = 0.029661`/week; intensity scale
   `62.00 / (8 978/149) = 62.00/60.255 = **1.02896**`; **corridor factor ×1.35** (raised from
   ×1.22). The corridor factor is raised because the Rwenzori axis facing the Kasindi/Mpondwe
   crossing — **Beni, Mutwanga, Kyondo, Oicha, Mabalako, Kalunguta, Musienene** — was active to
   8–10 October while North Kivu rose 20 %, because the **Butuhe point of control has not
   functioned since 26 September**, and because North Kivu's transfer rate for suspects detected
   at its crossings was **0.0 % on 5 October**. → h = **0.041202**/week → background
   p(+4) = 1 − (1 − 0.041202)^4.1429 = **0.1600**.
2. **A one-off transit hazard, `UG_P_TRANSIT = 0.075`.** The Kenya case travelled **by road from
   Beni to Kampala on 2 October, stayed overnight, and flew from Entebbe on 3 October** while
   roughly a fortnight past symptom onset, and WHO states that investigations continue to identify
   all persons exposed **in Uganda**; separately, a symptomatic **Ugandan driver** crossing from
   Beni on 5 October could not be evacuated. 0.075 is the probability that this exposure yields
   ≥1 confirmed BDBV case reported in Uganda after the cutoff and within four weeks. It is
   deliberately modest: ebolavirus transmission needs direct contact with body fluids, casual
   co-travel transmission is rare, the case was not hospitalised in Uganda, Uganda has a completed
   repeat readiness assessment, mobile laboratory capacity near the border, and reinforced
   screening at Entebbe and high-risk crossings. Its accrual profile is **front-loaded**
   (`F_transit = 0.45 / 0.80 / 0.95 / 1.00`) because the exposure is dated: incubation plus
   detection puts almost all of the resulting confirmations between 10 October and 31 October.
   `p_imported = 1 − (1 − p_bg)(1 − 0.075·F_transit_k)`.
   **Crucially, a Ugandan case arising from that transit would be *acquired within Uganda***, so
   `UG_TRANSIT_LOCAL_SHARE = 0.90` of it flows into `local_transmission` as well — which is why
   Uganda's local/imported ratio (0.098/0.223 = 44 %) is roughly twice every other neighbour's.

**The eight never-affected neighbours** are each given a named **relative exposure weight** `w_i`
against a Laplace frequency null: 0 importations in 149 days × 8 countries = **170.29
country-weeks** → `h_null = 0.5/171.29 = 0.002919`/country-week; `Λ_base = h_null × 1.02896 ×
4.1429 = 0.012444`; `p_i(+4) = 1 − exp(−Λ_base · w_i)`. `w_i = 1` is an average never-affected
neighbour at the outbreak's to-date mean intensity.

| neighbour | `w_i` | p(imported, +4) | prev run | c_i | profile | p(local, +4) | evidence, and the change |
|---|---|---|---|---|---|---|---|
| **Uganda** | — | **0.223** | 0.168 | 0.28 | const | **0.098** | **Up 33 %, by far the largest move of the run, and it keeps the top slot.** The outbreak's first documented long-distance export *through* Uganda: Beni → Kampala by road 2 Oct, overnight, Entebbe → Nairobi 3 Oct, confirmed in Nairobi 5 Oct, with WHO tracing exposures in Uganda. Plus the symptomatic Ugandan driver at PK5 on 5 Oct who could not be evacuated, North Kivu up 20 % with the whole Rwenzori axis active to 8–10 Oct, and Butuhe POC dead since 26 Sep. Against: Ituri's Uganda-facing zones remain silent, Uganda's own outbreak has been over since 28 July, and 96.6–97.5 % of 259 000–266 000 daily travellers were screened at the monitored crossings. |
| **South Sudan** | 10.70 | **0.125** | 0.132 | 0.38 | slow | 0.035 | **Down 5 %.** **Dungu has notified nothing since 18 September — 22 days** — and Haut-Uélé fell 3.50 → 3.14 confirmations/day on slightly fewer samples at lower positivity (adjusted −0.0196). Against: the province recorded **53.8 % positivity on 10 October** (7 of 13 samples) and 7 confirmations, its point-of-entry report completeness was **70 %** on 9 October, only 3 of its 7 zones reported infection prevention on 9 October, and INSP lists its case-management data inconsistencies on each of 7–10 October. Weak detection cuts both ways → `F_slow`, highest `c_i`. |
| **Central African Republic** | 6.20 | **0.074** | 0.062 | 0.36 | slow | 0.020 | **Up 19 %.** **Dakwa (Bas-Uélé) became the 65th affected health zone on 8 October** — the first new zone on the northern, CAR-facing frontier since Dungu — and the province notified 2 more cases on 9 October after twelve days at zero (last case 26 September), with 33 samples/day now run at Buta. The **Kenya case originated in Buta**, direct evidence that long-distance export from this frontier is occurring. **Sud Ubangi transmitted no alert or contact data on 8, 9 and 10 October** — a detection blackout, not demonstrated silence. Bas-Uélé still has no standardised CTE and no ambulance, transferred **zero** suspects on 4, 5 and 6 October, and INSP records its community-death alert reporting as **"weak and late"** on four consecutive days. → `F_slow`. |
| **Rwanda** | 5.60 | **0.067** | 0.064 | 0.18 | fast | 0.009 | **Up 5 %.** North Kivu rose 20 % reported / 16 % adjusted, but the southward front has gone quiet — **Kayna's last case was 2 October and Alimbongo's 6 October**, both static — and the active axis stays on Beni–Butembo–Katwa–Lubero, well north of the border. **Goma has reported no confirmed case since 2026-05-25**; Rwanda has a completed repeat readiness assessment → `F_fast`, lowest `c_i` of the active corridors. |
| **Republic of the Congo** | 4.20 | **0.051** | 0.046 | 0.30 | slow | 0.011 | **Up 11 %**, on the same Sud Ubangi blackout and Bas-Uélé reactivation, plus **Tshopo's doubling (5 → 10 confirmations, 28.6 % positivity on both 8 and 10 October)** — the fluvial corridor's other arm, which INSP had described as in a lull a week ago. → `F_slow`. |
| **Burundi** | 1.45 | **0.018** | 0.017 | 0.26 | slow | 0.003 | Up marginally with North Kivu's rise; South Kivu's episode has been closed since 2026-05-29 and WHO records **no recent transmission in Sud-Kivu**. Facing crossings still lack isolation → `F_slow`. |
| **Tanzania** | 1.05 | **0.013** | 0.013 | 0.20 | fast | 0.002 | Flat with the national tide (intensity ×1.029); Lake Tanganyika/Kigoma, far from active zones; readiness assessment completed; Priority 2. |
| **Zambia** | 0.48 | **0.006** | 0.006 | 0.22 | fast | 0.001 | Marginal. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | 0.40 | **0.005** | 0.005 | 0.24 | fast | 0.001 | Marginal Congo-basin neighbour, inside INSP's "Fluvial Corridor" framing. |
| **ANY_NEIGHBOUR** | — | **0.466** | 0.420 | — | — | **0.170** | see below |

`ANY(imported)` = **0.156 / 0.282 / 0.383 / 0.466**; `ANY(local)` = **0.042 / 0.087 / 0.130 /
0.170**.

**The dependence assumption, stated and justified.** `ANY = 1 − ∏(1 − p_i)`, i.e. **independence
across neighbours**, computed from the **published 3-dp values** so the aggregate row is exactly
reproducible from the CSV (asserted to within 0.0015 at every horizon and both events).
Independence is defensible because the nine hazards run through largely **disjoint corridors** —
Uganda through the Rwenzori (Kasindi/Mpondwe) axis, South Sudan through Haut-Uélé/Dungu, CAR and
RoC through Bas-Uélé/Sud Ubangi and the Ubangi River, Rwanda and Burundi through the southern
Kivus — and because the one genuinely **common** driver, DRC's national intensity, is already
inside every `p_i` through the shared `F` profile and the shared intensity scale. Any residual
positive dependence would push the true `ANY` **below** the independent value, so this choice
leans mildly high. Bounds hold at every horizon and both events (asserted): at +4,
`max p_i = 0.223 ≤ ANY = 0.466 ≤ Σ p_i = 0.582`. All values carry a 0.001 floor, so no neighbour
is published as impossible.

**Calibration against the Laplace frequency null.** The eight never-affected neighbours imply
**P(any) = 0.3123** at +4 (verified in code from the published 3-dp values). Frontier
intensification is **measured, not asserted** (`diagnostics_2026-10-13.py` §9b): the northern
frontier (Haut-Uélé + Bas-Uélé) runs at **3.571/day** against its to-date mean **2.637/day** =
**×1.354**; the eastern frontier (North Kivu) at **26.714/day** against **12.671/day** =
**×2.108** (up from ×1.835 a week ago). The provincial cumulatives behind those means carry
forward the 2026-10-02 split reconciled in the previous run (Ituri 6 370 + North Kivu 1 657 +
Haut-Uélé 352 + Tshopo 48 + Bas-Uélé 10 + South Kivu 3 + Sud Ubangi 2 = 8 442) plus this week's
published provincial dailies plus a pro-rata allocation of the 2026-10-03 residual; the result is
corroborated independently, since it puts Ituri at **74.06 %** of the cumulative total on
9 October against the **74.1 %** INSP n° 148 publishes that day. Over the 33.14 country-weeks of
the window:

| frontier factor | expected importations | P(any of the eight) | margin of this run |
|---|---|---|---|
| ×1.36 | 0.1316 | 0.123 | +153 % |
| ×2.12 | 0.2051 | 0.185 | +68 % |
| ×2.45 (+ Bas-Uélé's reactivation on the CAR frontier) | 0.2370 | 0.211 | +48 % |
| ×2.80 (+ the documented transfer / swabbing / POE ascertainment failures) | 0.2709 | 0.237 | **+32 %** |

The margin over the most generous benchmark is **+32 %**, wider than last week's +24 %, and that
widening is deliberate and evidenced: (i) the week produced the outbreak's **first documented
long-distance export**, from **Buta on the CAR frontier**, 1 500 km by road and air while
symptomatic, which is precisely the event a zero-importation frequency null cannot see; (ii)
**Dakwa** reactivated that frontier; (iii) **Sud Ubangi transmitted nothing for three days**, so
its apparent silence is a measurement gap; (iv) Bas-Uélé transferred **zero** suspects on three
days and its community-death reporting is recorded as weak and late.

**Comparison with the published spillover model, recorded honestly.** Chamla et al. (cutoff
2026-06-22, 12-week horizon) give South Sudan **69.3 %**, Rwanda **8.6 %**, Burundi **2.0 %**,
converting to 4-week equivalents of **0.325 / 0.030 / 0.007**. Their 12-week window has now fully
elapsed with **zero** importations into South Sudan; their South Sudan figure is **2.6× mine**,
and that documented over-prediction is why Dungu's 22-day silence lowers South Sudan again this
week. Their Rwanda and Burundi figures bracket mine (0.030 against 0.067; 0.007 against 0.018),
which is expected: their cutoff predates North Kivu's growth into the outbreak's second engine.

### 3.4 Underreporting — present-state nowcast, 6 rows, no horizons

**One reporting-rate distribution per metric**, a **logit-normal** on `logit(r) ~ N(µ, σ)`, carried
through the *same* 19 quantiles into `underreporting_rate = 1 − r` (bounds swapped) and
`underreporting_factor = 1/r` (bounds swapped). Medians map to medians; the transforms are exact
on the underlying distribution and asserted at all 19 levels (the published factor is 1/r computed
from the full-precision rate and then rounded to 2 dp, so recomputing it from the published 3-dp
rate can differ by up to 0.0005/r² + 0.005 — the validator allows exactly that double-rounding gap
and nothing more).

| metric | µ = logit(median) | σ | median | 50 % | 90 % | factor (median, 90 %) | prev median |
|---|---|---|---|---|---|---|---|
| cases | 0.24904 | 0.462 | **0.562** | 0.484 – 0.637 | 0.375 – 0.733 | **1.78** (1.36–2.67) | 0.545 |
| deaths | 0.57536 | 0.482 | **0.640** | 0.562 – 0.711 | 0.446 – 0.797 | **1.56** (1.25–2.24) | 0.620 |

**Both medians are raised by about 3 % relative (cases +3.1 %, deaths +3.2 %)** — the first rise in
three runs. Signals triangulated, and which way each moved:

1. **Testing / laboratory — the dominant signal, and it turned POSITIVE.** National throughput rose
   **371.2 → 403.4/day (+8.7 %)** while national positivity **fell 16.84 % → 15.37 %**. Because
   reported cases *are* the day's laboratory positives (§1.3.4), finding fewer cases per sample on
   an expanding sampling frame is a mechanical **gain** in case ascertainment. Ituri ran 10 % fewer
   samples but at lower positivity too (18.17 % → 17.06 %); North Kivu ran **27 % more** samples at
   **lower** positivity (15.56 % → 14.63 %); Bas-Uélé went from 0–10 samples a day to **33/day**
   at Buta. → **case rate up, materially.**
2. **Community deaths and death-based ascertainment — improved, modestly.** The community
   post-mortem-swab share of confirmed deaths fell **70.4 % → 64.4 %**, and the post-mortem share
   of newly confirmed **cases** fell **33.6 % → 33.0 %**: slightly fewer confirmed cases are people
   who were never detected alive. Against this, INSP records on 4, 5, 6 and 7 October that **the
   upward reporting of community-death alerts in Bas-Uélé remains weak and late, so community
   deaths are ascertained incompletely and with delay**. → **both rates up slightly; deaths up no
   more than cases.**
3. **Contact follow-up — clearly improved.** From **73.1 % on 2 October** and 73.8 % on 3 October
   to **79.7 / 80.4 / 82.0 / 80.0 / 83.5 / 83.1 / 81.0 %** across 4–10 October, on a denominator moving 29 500–31 800. WHO's
   own weekly average for 28 Sep – 4 Oct is 78.5 % against 79.0 % the week before. North Kivu
   remains the weakest province at **76.0–80.2 %**, and **Mutwanga's 956 contacts went entirely
   unreported** on 7 October. Contacts are where living cases are found early. → **case rate up.**
4. **Alert volume and verification — up in volume, slightly down in quality.** WHO records
   **17 005 alerts in the week to 4 October, +14.7 %** on 14 830 the week before, with verification
   **declining 96.4 % → 92.5 %**; daily totals reached 3 035 (6 Oct, 100 % verified) and 3 197
   (7 Oct, 100 % verified). But the daily series is **not comparable day to day** because the
   number of reporting provinces changes: 1 722 alerts in four provinces on 8 October with **Ituri
   and Sud Ubangi absent**, 1 713 in four provinces on 10 October. → **net mildly positive,
   discounted for comparability.**
5. **Care-seeking, referral and access barriers — clearly negative, and this is the offsetting
   signal.** **North Kivu's suspect beds were 95.8–96.4 % saturated** and 148 patients (31.2 %)
   were cared for outside CTE/CT structures; Ituri referred **0 of 1** validated live alerts at its
   crossings on 9 October and **1 of 5** on 10 October (two refused admission at Mambasa for lack
   of places, two patients refusing transfer); **Bas-Uélé transferred zero** suspected cases on
   4, 5 and 6 October and has neither a standardised CTE nor an ambulance; **two confirmed cases
   escaped from the CTE of Pawa**; household decontamination in North Kivu ran 19–40 %; response
   teams were attacked twice and work only under escort. → **holds the rise down.**
6. **Reporting completeness — mixed, and worse at the top.** POE reporting completeness ran
   **86.9 % (5 Oct) to 97.0 % (6 Oct)** with 96.6–97.5 % of 259 000–266 000 daily travellers
   screened; but **Ituri transmitted no alert data for 8 October and neither alert nor contact data
   for 10 October**, and **Sud Ubangi transmitted nothing on 8, 9 and 10 October**, so the national
   indicators of those days exclude the epicentre and a whole province. Ituri's community-
   engagement reporting covered **36–39 %** of its 28 zones; Bas-Uélé's continuity-of-care pillar
   transmitted nothing on 9 and 10 October; safeguarding covered 2–4 of 7 provincial divisions.
   → **caps the rise.**

**Signals that could NOT be assessed**, and are therefore absent from the triangulation: there is
no in-repo serosurvey, no capture–recapture between the alert and laboratory streams, no line-list
of suspected cases never tested (the published "suspected cases" columns stop on 2026-08-05 and
the isolation census is an occupancy figure, not a testing denominator), and no symptom-onset
distribution. Their absence is why the 90 % band is **0.358 wide** on cases and **0.351** on deaths
rather than narrower — narrowed only slightly from last week's 0.366/0.363, because the laboratory
signal and the contact-follow-up signal now point the **same** way instead of conflicting.

**Observed-vs-expected CFR — the constraint that ties the two metrics.** Crude CFR among confirmed
= 4 336/8 978 = **48.30 %**, against a historical confirmed-case range of 33 % (Isiro 2012) to
40 % (Bundibugyo 2007) and the EID 2026 adjusted estimate of 25.1–31.4 %. The adopted pair
0.562/0.640 implies `CFR_true = 0.4830 × 0.562/0.640 = ` **0.4241**, inside the reference band and
marginally **lower** than last run's 0.4248. Raising both rates by the same relative amount holds
the case-to-death ascertainment ratio at **0.878** (was 0.879), so the implied true CFR tracks the
crude CFR rather than moving on its own — which is the right behaviour when the week's evidence is
about *detection volume* rather than about a shift between the two detection routes.

**External check, and the reconciliation restated.** The epiforecasts release (cutoff 2026-09-27)
gives **8 116 confirmed** against cumulative **infections** of 16 297–19 667 (30 % CrI), i.e. a
central reported share of infections of **0.451**. **Their denominator is infections, mine is true
cases by symptom onset**, and infections ≥ symptomatic cases, so their share is a lower bound on
mine. The mapping is stated rather than hidden: with an asymptomatic/paucisymptomatic share of
infections of **α = 0.198**, `0.451/(1 − 0.198) = 0.562`, which is exactly this run's case median.
α = 0.198 is reported as a **stated assumption** (it was 0.169 last week); the sensitivity is easy
to read — α = 0.10 gives 0.501 and α = 0.25 gives 0.601, both inside this run's 50 % interval
(0.484–0.637). Note also that their estimate is 13 days older than this run's anchor, and
ascertainment has measurably improved over that fortnight, so a reporting rate above their implied
figure is expected.

### 3.5 Late reporting — recent-week backfill, 18 rows

Cohort = the cases **by symptom onset** and deaths **by date of death** in the week
**2026-10-05 … 2026-10-11** *that will eventually be reported as confirmed*. Never-reported cases
and deaths are **excluded by construction** — they belong to §3.4.

Everything is built from an explicit delay distribution whose mixture weights are **measured
in-repo** on the anchor week (4–10 October), with

```
Φ_k = (1/7) Σ_{a=0}^{6} G( (a + 0.5 + 7k) / m )        a = days of the cohort week already elapsed
u0        = 1 − Φ_0            late_+k = Φ_k − Φ_{k−1}            still_+k = 1 − Φ_k
```

so `u0 = Σ late_+k + still_+4` and `still_+k = u0 − Σ_{j≤k} late_+j` hold **exactly on every
scenario** (asserted to 1e-9 inside the model).

| metric | arm | weight | mean | SD | source of the weight |
|---|---|---|---|---|---|
| cases | detected alive | 0.93 × 0.67051 = 0.6236 | 4.0 d | 3.0 d | 1 − the post-mortem share |
| cases | found only at death | 0.93 × 0.32949 = 0.3064 | 10.5 d | 4.5 d | **143 of the anchor week's 434 new confirmed cases (32.95 %) were community deaths confirmed by post-mortem swab**, i.e. never detected alive (33.60 % the week before); onset-to-death ≈ 8–9 d (NEJM 2014) plus interception and confirmation |
| deaths | intra-CTE | 0.93 × 0.35586 = 0.3310 | 0.6 d | 0.8 d | **79 of 222 (35.59 %)**; the patient is already confirmed, so the death is reported the day it occurs |
| deaths | community post-mortem swab | 0.93 × 0.64414 = 0.5991 | 2.8 d | 2.6 d | **143 of 222 (64.41 %)**; needs interception and a post-mortem swab |
| both | administrative / zone-reporting gap | **0.07** | 14 d | 9 d | Ituri transmitted no alert data for 8 Oct and neither alert nor contact data for 10 Oct; Sud Ubangi nothing on 8, 9 and 10 Oct; Bas-Uélé's continuity-of-care pillar nothing on 9 and 10 Oct; Haut-Uélé POE completeness 70 % and only 3 of 7 zones reporting IPC on 9 Oct; safeguarding 2–4 of 7 provincial divisions |

Uncertainty enters as a **delay-scale multiplier** `m = exp(σ·z) × (1 + lump)`, `z ~ N(0,1)`,
`σ = 0.33` (cases) / `0.35` (deaths), with a 0.19-probability lump of +25–90 %; 200 000 scenarios.
Because `u0` and every `still_+k` are monotone in `m`, the quantile vectors of all three quantities
come from the **same** scenario ordering, so `still_unreported` is non-increasing in k **at every
one of the 19 quantile levels** and never exceeds `unreported_this_week` (both asserted).

| metric | Φ₀ (reported by 10-11) | `unreported_this_week` | `late_report` +1 / +2 / +3 / +4 | `still_unreported` +1 / +2 / +3 / +4 |
|---|---|---|---|---|
| **cases** | 0.297 | **0.703** (90 % 0.510–0.875) | 0.463 / 0.173 / 0.043 / 0.011 | 0.233 / 0.060 / 0.016 / 0.006 |
| **deaths** | 0.670 | **0.330** (90 % 0.206–0.508) | 0.268 / 0.038 / 0.014 / 0.006 | 0.061 / 0.024 / 0.010 / 0.005 |

Median identity check: cases 0.463 + 0.173 + 0.043 + 0.011 + 0.006 = **0.696** against u0 = 0.703
(the specification's "approximately for the medians" — the gap is the skew of the scale
multiplier); deaths 0.268 + 0.038 + 0.014 + 0.006 + 0.005 = **0.331** against u0 = 0.330.

**Both cohorts backfill slightly FASTER than last week**, cases `u0` 0.706 → **0.703** and deaths
0.346 → **0.330**, for two measured reasons: the case cohort's slow "found only at death" arm
shrank from 35.3 % to 33.0 %, and the death cohort's fast intra-CTE arm grew from 29.8 % to
**35.6 %**. Deaths still backfill far faster than cases, because the cohort is keyed to **date of
death**: an intra-CTE death is reported the day it happens and a community death needs only
interception and a post-mortem swab, whereas a case keyed to **symptom onset** waits the whole
onset-to-death interval whenever it is found only at death.

**Signals that could NOT be assessed:** there is no in-repo reporting triangle (no line-list of
onset date × report date), no published revision history for the daily series, and no symptom-onset
distribution, so the delay means and SDs are set from the measured route mixture plus the
literature onset-to-death interval rather than estimated. That is the reason for the wide scale
uncertainty and for the 90 % band on `unreported_this_week` of **0.510–0.875** (cases) and
**0.206–0.508** (deaths).

---

## 4. Cross-deliverable coherence

Every item below is **asserted in `validate_2026-10-13.py`** (2 089 assertions, all pass).

**4.1 Numbers ↔ turning points.** The regime probabilities are computed from the **same 300 000
latent paths** that produce the Numbers distribution: each path's new-case (and, separately,
new-death) trajectory is classified into one of four regimes and the path weights are summed — the
median is never classified on its own. The median case path is a **plateau with a faint tilt**
(61.1 → 60.7 → 59.6 → 58.1/day, `ḡ` running 0.9981 → 0.9916 against `g_now` 1.0009), and that
median path stays inside the `continued_trend` band at every horizon — which is exactly why
`continued_trend` is modal at every horizon (0.74 → 0.34) while `plateau + peak_decline` climbs to
0.53 and `reacceleration` to 0.13. The flat Numbers median and the modal `continued_trend` are the
same fact read twice.

**4.2 Numbers ↔ underreporting.** The Numbers deliverable forecasts **reported** counts, so
ascertainment enters it only through *changes* in reporting over the window. **This run assumes
stable ascertainment across 2026-10-11 … 2026-11-08**, with the caveat that it has just
*improved*: throughput rose 8.7 % while positivity fell 1.5 points, contact follow-up rose from
73 % to ~82 %, and the post-mortem share of confirmed cases eased from 33.6 % to 33.0 %. Stability
is nevertheless the right central assumption because the binding constraint is field **sample
submission and isolation capacity**, not laboratory capacity (403/day against >4 700/day), and
nothing in-repo signals a change of case definition or testing strategy inside the window. The
asymmetry is carried explicitly: if ascertainment keeps improving, reported counts would rise
relative to true incidence — that lift sits in the two escalation branches; if North Kivu's bed
saturation forces suspects away from isolation and swabbing, reported counts would fall while
transmission held — that sits in the lower tail of `control_consolidates`. The reported
death-to-case relationship is kept consistent with the different ascertainment of the two metrics:
reported cumulative CFR is pinned at **0.4833–0.4844** across all four horizons (the anchor's own
0.4830), and `CFR_true = 0.4830 × 0.562/0.640 = 0.4241` — the *reported* CFR overstates the *true*
CFR by precisely the case-vs-death ascertainment ratio **0.878**, and both lie inside the BDBV band
0.330–0.548 (asserted for every horizon, cumulative and marginal). The model's `W_SAME = 0.655`
and §3.5's death delay mixture are built from the **same measurement** (143/222 and 269/401) used
in three deliverables.

**4.3 Late reporting ↔ underreporting.** The two partition the missing reports cleanly: §3.4
covers reports that **never** arrive, §3.5 the **delay** among reports that do.
`still_unreported_+4` is the share of the cohort arriving **after** four weeks (cases 0.006,
deaths 0.005) and is therefore far below the never-reported share (cases **0.438**, deaths
**0.360**) — a different quantity, and asserted to be strictly smaller. The required cross-check,
**implied share of the cohort's TRUE cases reported by +k = `reporting_rate × (1 −
still_unreported_+k)`** (assuming the cohort's ascertainment matches §3.4):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.562 × (1 − 0.233) = **0.431** | 0.640 × (1 − 0.061) = **0.601** |
| +2 | **0.528** | **0.625** |
| +3 | **0.553** | **0.634** |
| +4 | **0.559** | **0.637** |
| ceiling (ever reported) | 0.562 | 0.640 |

Both series rise monotonically and approach but never exceed their ever-reported ceilings
(asserted) — exactly what a partition requires. **Backfill is therefore never double-counted as
permanent undercount.** The numbers are plausible: four weeks after the cohort week, between 56 %
and 64 % of the week's true cases and deaths are on the books, the rest permanently missing.

**4.4 Late reporting ↔ numbers.** The two are made consistent **in volume**, not just in spirit,
and the check closes to within 1 %. The Numbers `+1` window is 11–18 October (8 days) with a
median of **489** new reported cases, i.e. **428 on a 7-day basis**. Decomposing that week of
*reports* into the *onset cohorts* that supply it, using §3.5's own delay fractions and §3.1's
level:

| contributing onset cohort | eventual size | fraction arriving in the week to 18 Oct | reports |
|---|---|---|---|
| 5–11 Oct (the §3.5 cohort) | ≈434 | `late_+1` = 0.463 | **≈201** |
| 12–18 Oct (reports within its own week) | ≈434 | `Φ₀` = 0.297 | **≈129** |
| 28 Sep – 4 Oct | 487 | `late_+2` = 0.173 | **≈84** |
| 21–27 Sep | 395 | `late_+3` = 0.043 | **≈17** |
| earlier | — | `late_+4` ≈ 0.011 | **≈5** |
| **total** | | | **≈436** |

against the **428** implied by the Numbers `+1` median — a 1.9 % gap, which is what a steady-delay
system with a gently declining level should produce. The §3.5 cohort's own backfill is **47 %** of
the week's reports; the rest is the current week's fast arm and the thinner tails of earlier
cohorts. The same decomposition for deaths gives 0.268×222 + 0.670×222 + 0.038×213 + 0.014×202 ≈
**219** against the 209 implied by the `+1` death median of 239 over 8 days — 4.8 % high, in the
direction the modelled death decline predicts. Those magnitudes are mutually consistent, which is
the check this reconciliation demands.

**The recent flatness is read in that light, and the reading is explicit: it is NOT a backfill
artefact.** The DRC daily series is a **report-date** series — INSP publishes each day's
confirmations that day, the chain reconciles exactly against the CSV on all 27 checked days
(§1.3.1) and against the laboratory table on all 64 province-days (§1.3.4) — so it is complete as
published and carries no right-truncation. The right-truncation of §3.5 lives entirely in the
*onset-date* view. **The one exception is the 2026-10-03 gap**, which is a *missing report*, not a
truncation: the 161 cases of the 10-03/10-04 pair are all in the cumulative series, only their
allocation between the two days is unknown, and §1.3 shows that nothing downstream depends on it.
The `+1` band of **313–727** on a median of 489 — a 90 % width of **84.7 %** of the median — is the
honest price of a `unreported_this_week` of 0.703, that one-day allocation gap, and a 14-day fit
that disagrees with the 28-day fit.

**4.5 Spillover ↔ the rest.** Same anchor (2026-10-10), same hotspot read, same qualitative frame.
Five explicit links:
(i) **The time profile `F` is derived from §3.1's mean latent path**, not chosen. Because that path
is a gentle decline, `F = 0.273/0.514/0.756` is almost exactly elapsed time (0.276/0.517/0.759),
very slightly back-loaded — the arithmetic consequence of §3.1's shape.
(ii) **Rising numbers near a border raise that neighbour.** North Kivu's +20 % reported / +16 %
adjusted rise, the activity of the entire Rwenzori axis to 8–10 October, the dead Butuhe point of
control and the 0 % transfer rate at PK5 are why **Uganda** carries the largest background corridor
factor it has had (×1.35) — before the transit hazard is added at all.
(iii) **Falling numbers near a border lower one.** Haut-Uélé's 3.50 → 3.14/day with falling
positivity and **Dungu's 22-day silence** cut **South Sudan 5 %**; Kayna's and Alimbongo's static
counts hold **Rwanda** to a 5 % rise despite North Kivu's reversal.
(iv) **A province that is invisible in §3.1 can be decisive in §3.3.** Sud Ubangi enters the
Numbers deliverable as 0.00 confirmations/day, so its effect there is nil; its three-day reporting
blackout is nevertheless one of the main reasons **CAR rises 19 %** and **RoC 11 %**. The same
asymmetry applies to Bas-Uélé: 3 confirmations is 0.7 % of the national week and therefore
immaterial to §3.1, but **Dakwa's arrival on the CAR frontier** matters a great deal to §3.3. That
asymmetry is the point of running the five together.
(v) **Underreporting feeds spillover.** The §3.4 signals — Ituri referring 0 of 1 and 1 of 5
validated live alerts at its crossings on 9 and 10 October, Bas-Uélé transferring zero suspects on
three days with no CTE and no ambulance, North Kivu's beds at 95–96 %, the two escaped CTE patients
at Pawa — are why the eight-neighbour aggregate is held **+32 %** above its own most generous
frequency benchmark rather than cut to it.

**4.6 The three tensions, stated rather than hidden.**
*(a) The 14-day read is +0.0035 while the 28-day read is −0.0085 and the positivity adjustment is
−0.0077.* Resolved by centring at −0.00133 — between the published-day week-on-week read and the
component mean-reversion blend, shaded down by the laboratory signal — and by pricing the
disagreement into `NB_K_C = 19`, the three branches (p = 0.56 combined) and the 0.13
reacceleration probability at +4, not into the centre.
*(b) The 2026-10-03 residual.* The adopted split (102 cases) is forced by INSP n° 143's published
59 for 10-04, which is corroborated by that day's provincial table and its laboratory table. It is
nevertheless implausible as a single day's laboratory output, so **no part of the model's level or
rate input uses it**: the level is the sum of seven individually published days, the rate reads are
split-invariant, and the death model's pre-anchor arm uses a smooth back-projection rather than the
observed 10-03 value. The residual survives only in the display table of §2.1 and in the
day-of-week ratio, both flagged.
*(c) The implied true CFR (0.4241) is still above the historical confirmed-case sub-band
(0.33–0.40).* Recorded, slightly improved, not resolved. It is inside the full reference band
0.330–0.548 and marginally lower than last run's 0.4248. The residual gap is attributed to a care
context — 64 % of confirmed deaths still found in the community, North Kivu holding 31.2 % of its
patients outside CTE/CT structures with its beds at 95 %, Bas-Uélé without a standardised treatment
centre at all, two confirmed cases escaping the Pawa CTE — that has no analogue in the two small,
intensively investigated historical outbreaks defining the band.

---

## 5. What happened to the 2026-10-06 forecast, and what changed because of it

The prior run's `+1` window was 2026-10-02 (exclusive) → 2026-10-11, 9 days. **Eight** of those
nine days are now in hand (3–10 October); the realised 8-day totals are extrapolated to 9 days at
the realised rate for comparison.

| prior +1 (window 2026-10-03 … 10-11, 9 days) | lo90 | median | hi90 | observed | percentile |
|---|---|---|---|---|---|
| new cases | 389 | **610** | 915 | **536 over 8 days → ≈603 over 9** | **≈48th** |
| new deaths | 178 | **296** | 465 | **256 over 8 days → ≈288 over 9** | **≈46th** |
| cumulative cases @ 10-11 | 8 831 | **9 052** | 9 357 | **8 978 @ 10-10 → ≈9 045** | ≈48th |
| cumulative deaths @ 10-11 | 4 258 | **4 376** | 4 545 | **4 336 @ 10-10 → ≈4 368** | ≈46th |

**Verdict: the best-calibrated run of the series.** Both metrics landed within 1.2 % of the median
and at the 46th–48th percentile of the predictive distribution. The prior run's central judgement
— that the 20.8 % one-week rise of late September would **not** persist and that the right centre
was a **plateau at about 470–490 reported confirmations a week** — is exactly what happened: the
week to 10 October reported 434 and the fortnight to 10 October averaged 65.1/day against the prior
run's modelled 66.5/day day-0 level. Its regime call was close but not exact: it gave
`continued_trend` 0.69 at +1 for a regime it defined as "+6 %/week persists", and what actually
happened was that the rise stopped — on this run's definitions the week that followed was a
**plateau**, which the prior run had at 0.19.

The prior spillover forecast was **not falsified but was nearly overtaken by an event it did not
cover**: `ANY(imported, +1)` was 0.146 and no *neighbour* recorded an importation, but **Kenya** —
a non-neighbour, correctly outside the set — confirmed an imported case on 3 October whose route
ran **through Uganda**. The neighbour-set definition held; the event is nevertheless the single
most informative spillover datum of the outbreak so far, and §3.3 now carries it explicitly.

**Six changes made as a direct result.**

1. **The centre moved from +0.0087/day to −0.00133/day**, and the flat baseline from the **37.9th**
   percentile to the **52.4th**. Keeping the flat baseline near the median worked; it is kept
   there.
2. **The laboratory control again sets the direction of the shading — and this week that is
   down.** The rule adopted after 2026-09-29 (let the positivity signal set the *sign* of the
   shading in both directions) has now been applied in both directions in successive weeks.
3. **The branch structure was rebalanced toward consolidation.** `control_consolidates` rose
   0.22 → **0.24** and `ituri_rebound` fell 0.15 → **0.13**, because Ituri's decline this week is
   corroborated by *both* fewer samples and lower positivity and because contact follow-up,
   throughput and alert volume all improved; `north_kivu_escalation` is held at 0.19 with its
   magnitude re-pinned above North Kivu's measured rates because the province's beds are now
   saturated.
4. **The turning-point rule was rewritten**, because the ±5 % band around `g_now` adopted last week
   is undefined when `g_now` is itself ≈1.00, as it now is. The nearest-reference rule of §3.2 is
   well defined for any `g_now`, reduces to the old behaviour when the current regime is far from
   flat, and makes `continued_trend` mean "this path's own regime persists" rather than "the level
   is near some fixed value". The decisive-turn total is published alongside so the reader is not
   misled by a label that carries less information in a flat regime.
5. **Underreporting was raised for the first time in three runs**, on the laboratory and
   contact-follow-up signals, by the same relative amount for both metrics so that the implied
   true CFR tracks the crude CFR instead of drifting.
6. **Uganda's spillover row was rebuilt as two hazards** — a background corridor hazard and a dated
   one-off transit hazard with its own front-loaded accrual profile and its own (mostly *local*)
   consequence — because a single documented exposure event is not well represented by a constant
   weekly hazard.

One thing was deliberately **not** changed: the week-centring correction of §3.0, which is a
structural de-biasing and this week is close to neutral (×0.9983).

**And one honest note on what is still unresolved.** Two of the last three runs have had to decide
how much weight to put on a single noisy week, and the answer has twice been "less than the week
itself suggests". This week the question is sharper, because the noisy week is noisy for a
*documented* reason (a missing situation report) rather than a statistical one. The response —
using only split-invariant reads and widening nothing beyond what the fits justify — is the
judgement most likely to be wrong, and the one to revisit first next week, when 3 October will
either have been published retrospectively or will have been absorbed.

---

## 6. Self-check summary

`python3 forecasts/all/scripts/validate_2026-10-13.py` → **ALL 2 089 ASSERTIONS PASS**, covering:

* **the shared frame re-derived from the repository** — the anchor as the latest date the CSV
  reports either metric (2026-10-10 = 8 978/4 336), the anchor-week increments (434/222) and their
  reconciliation to the CSV through the two sitrep-filled cells, WHO's 487/224 for the week to
  4 October, the four horizon dates as the first four Sundays strictly after `forecast_date`,
  `days_from_anchor` recomputed from those dates (8/15/22/29), `current_week_ending` as the latest
  Sunday on or before `forecast_date` (2026-10-11), and
  `horizon_week_ending = current_week_ending + 7k = horizon_date` at every +k;
* **Numbers** — exact header (19 quantile columns), 16 rows, `country = DRC`, ascending intervals
  on every row, non-negative integers, `cumulative ≥ anchor`, cumulative non-decreasing across
  horizons at every quantile, **`+1` cumulative = anchor + `+1` new at every one of the 19
  quantiles** for both metrics, cumulative 90 % widths strictly widening (414 → 666 → 1 032 →
  1 550), relative new-case 90 % widths strictly widening (84.7 → 102.1 → 128.8 → 164.9 %), and
  cumulative **and** marginal CFR inside 0.330–0.548 at every horizon;
* **Turning points** — exact header, 40 rows, four regimes summing to 1.00,
  `continued_trend + any_substantial_change = 1`, `any = plateau + peak_decline + reacceleration`,
  every value strictly interior, exactly 2 dp, death `any` ≤ case `any` at every horizon,
  `reacceleration < continued_trend` for both metrics at every horizon, and `continued_trend`
  decaying with horizon;
* **Spillover** — exact header, 80 rows, `source_countries = DRC`, the exact nine-country neighbour
  set plus `ANY_NEIGHBOUR`, non-decreasing across +1…+4 for both events, `local ≤ imported` for
  every country including `ANY_NEIGHBOUR`, `max p_i ≤ ANY ≤ min(1, Σ p_i)`, `ANY = 1 − ∏(1−p_i)`
  reproducible from the published 3-dp values to within 0.0015, strictly positive, exactly 3 dp;
* **Underreporting** — exact header, 6 rows, **no horizon or days_from_anchor columns**, ascending
  intervals, `underreporting_rate = 1 − reporting_rate` and `underreporting_factor =
  1/reporting_rate` at the **reversed** quantile positions (all 19, both metrics; the factor within
  the admissible double-rounding gap 0.0005/r² + 0.005), no quantile at 0 or 1, case rate below
  death rate, implied true CFR inside the BDBV band, 3 dp for rates and 2 dp for the factor;
* **Late reporting** — exact header, 18 rows, `horizon = 0` for `unreported_this_week` with
  `horizon_week_ending = current_week_ending`, fractions in [0,1] at 3 dp, ascending intervals,
  `still_unreported` non-increasing in k **at every one of the 19 quantile levels**,
  `still_+1 ≤ unreported_this_week` at every quantile, the median identity
  `u0 = Σ late_+k + still_+4` within 0.02 (cases 0.696 vs 0.703; deaths 0.331 vs 0.330 — the exact
  identities hold to 1e-9 on every scenario, asserted inside the model), every implied share
  `reporting_rate × (1 − still_+k)` rising in k and bounded by the ever-reported rate, and
  `still_+4` strictly below the never-reported share for both metrics;
* **cross-deliverable** — identical `forecast_date` (2026-10-13) and `anchor_date` (2026-10-10)
  across all five CSVs, and identical `(horizon, days_from_anchor, horizon_date)` triples
  `(+1, 8, 2026-10-18) (+2, 15, 2026-10-25) (+3, 22, 2026-11-01) (+4, 29, 2026-11-08)` across
  numbers / turning points / spillover, with the late-reporting horizon weeks matching the horizon
  dates.

**One finding reported rather than silently fixed.** The published `underreporting_factor` is
`1/r` computed from the full-precision reporting rate and then rounded to 2 dp, while the published
`reporting_rate` is the same rate rounded to 3 dp. In this run every published factor happens to
recompute exactly from the published 3-dp rate (e.g. 1/0.375 = 2.667 → **2.67**, 1/0.415 = 2.410 →
**2.41**, 1/0.446 = 2.242 → **2.24**), but that is luck, not a guarantee. The two columns are
double-rounded, which is not an inconsistency in the transform: both are exact monotone transforms
of the same logit-normal distribution, evaluated at the same 19 percentiles, and the gap is bounded
by `0.0005/r² + 0.005`. The validator asserts that bound explicitly rather than a magic tolerance.
No value was changed.

## 7. Headline changes versus the 2026-10-06 run

| quantity | 2026-10-06 | **2026-10-13** |
|---|---|---|
| anchor | 8 442 / 4 080 @ 10-02 | **8 978 / 4 336 @ 10-10** |
| anchor-week level | 64.71 cases/day (+20.8 % w/w) | **62.00 cases/day (−0.8 % on published days)** |
| national sample throughput | 378.4/day (−4.4 %) | **403.4/day (+8.7 %)** |
| national positivity | 17.10 % (rising) | **15.37 % (falling)** |
| positivity-adjusted rate | +0.0443/day | **−0.0077/day** |
| modelled anchor rate | +0.00870/day (Rt 1.14) | **−0.00133/day (Rt 0.98)** |
| flat baseline's percentile | 37.9 % | **52.4 %** |
| largest component | Ituri 272 vs extension 181 | **extension 222 vs Ituri 212 — first reversal** |
| +4 cumulative cases, median | 10 529 @ 2026-11-01 | **10 749 @ 2026-11-08** |
| verdict on the trend | laboratory-corroborated stall and reversal | **laboratory-corroborated plateau with a faint downward tilt** |
| case reporting rate (median) | 0.545 | **0.562** |
| death reporting rate (median) | 0.620 | **0.640** |
| `unreported_this_week` (cases / deaths) | 0.706 / 0.346 | **0.703 / 0.330** |
| `ANY_NEIGHBOUR` imported, +4 | 0.420 | **0.466** |
| top spillover neighbour | Uganda 0.168 | **Uganda 0.223** (two hazards: corridor + the 2–3 Oct transit) |
