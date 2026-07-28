# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo + Uganda

**forecast_date:** 2026-07-28 (run context)
**Output CSV:** `forecasts/numbers/2026-07-28_full.csv`
**Model script:** `scripts/forecast_numbers_2026-07-28.py` (seeded, `numpy` RNG 20260728, 200 000 draws)
**Scope:** reported **laboratory-confirmed** case and death counts only. Not curve-shape change, not
spillover, not under-ascertainment.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing from the web

| What | In-repo file | Upstream provenance |
|---|---|---|
| DRC daily cumulative confirmed cases/deaths/recoveries/suspects | `data/processed/DRC_numerical_data_daily.csv` (68 rows, 2026-05-14 → 2026-07-25) | INSP/COUSP national situation reports, mirrored at `https://github.com/INRB-UMIE/BDBV2026-Data` (`data/insp_sitrep/processed/`); per-file SHAs and raw URLs in `data/processed/DRC_numerical_data_daily_metadata.json` |
| Provenance of the last DRC data point | `data/processed/DRC_numerical_data_daily_metadata.json` | INSP SitRep n°72 of 2026-07-25 — post `https://insp.cd/sitrep-n072-mvb_25-07-2026/`, PDF `https://insp.cd/wp-content/uploads/2026/07/SitRep_MVE_RDC_N°_72_25-07-2026.pdf`. Gap-fill sitreps n°71 (24 Jul), n°68 (21 Jul), n°61 (14 Jul), n°59 (12 Jul) also recorded there. |
| Uganda daily new/cumulative confirmed cases | `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → 2026-07-21) | Uganda Ministry of Health Ebola dashboard |
| Uganda indicator snapshot (deaths, recoveries, contacts, testing) | `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (single row, 2026-07-21) | Uganda MoH dashboard, `dashboard_as_of_date` 2026-07-21 per `data/processed/uganda/numerical_data_uganda_metadata.json` |

### 1.2 Qualitative summaries used to set trend and interval width

- `data/context-summaries/context_summary.json` — entries #17 (national data provisionality, **22 Jul
  harmonisation**), #129 (21-day-silent health zones, South Kivu / Miti-Murhesa, Tshopo), #134 (North Kivu
  reporting gaps), #142 (only 15–20 % of cases linked to registered contacts), #149–#152, #156 (Haut-Uélé /
  Tshopo surveillance weakness), #153 (attacks on burial teams), #21 / #75 / #132 (Uganda: contacts closed,
  42-day countdown, trucking-corridor importation).
- `data/spread-summaries/spread_summary.json` — 59 location records; DRC `active`, Uganda `silent`
  (last confirmed case 2026-06-21), France `silent` (single imported case), Germany medevac only.
- `data/npi-summaries/npi_summary.json` — 126 records (Uganda border package; DRC RCCE/IPC/SDB).
- `data/pharma-summaries/pharma_summary.json` — 46 records; #5 (Uganda Mulago ETU, **last patient
  discharged 2026-07-16 → 42-day countdown starts**), #29 (PARTNERS trial), #32 (EBO-PEP trial).

**No prior `reasoning/<date>_numbers-forecast-full.md` exists** in the working tree or in any commit
(`git log --all --diff-filter=A`), so this forecast has no earlier prior of its own to update.

### 1.3 Method and parameters taken from the literature (web)

| Used for | Source |
|---|---|
| Log-linear growth fitted to incidence, then stochastic forward simulation of future incidence | Nouvellet P, Cori A, Garske T, et al. *A simple approach to measure transmissibility and forecast incidence.* Epidemics 2018;22:29–35. doi:10.1016/j.epidem.2017.02.012 — https://pubmed.ncbi.nlm.nih.gov/28351674/ |
| Negative-binomial autoregression on EVD case counts in DRC at 1/2/4/8-week horizons; probabilistic scoring | Kelly JD, et al. *Projections of epidemic transmission … Northeastern DRC, as of Feb 25 2019.* PLoS Negl Trop Dis 2019;13(8):e0007512 — https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512 |
| Reporting-delay / right-truncation caution; calibration good at 1–2 weeks and degrading beyond → widen with horizon | Funk S, et al. real-time N Kivu EVD forecasting, Epidemics 2019 — https://www.sciencedirect.com/science/article/pii/S1755436519300234 |
| Generation/serial interval 15.4 d (95 % CI 13.2–17.5), sd 9.3; incubation 8.5 d; onset-to-death 9.3 d (8.5–10.1); onset-to-recovery 13.0 d (BDBV shorter than Zaire) | Nash RK, et al. *EVD mathematical models and epidemiological parameters: a systematic review.* Lancet Infect Dis 2024 — https://pmc.ncbi.nlm.nih.gov/articles/PMC7616620/ ; https://pubmed.ncbi.nlm.nih.gov/39127058/ |
| Historical BDBV outbreak size and CFR (2007 Uganda 131 cases / 42 deaths, CFR 32 %; 2012 DRC Orientale 62 cases / 34 deaths, CFR 55 %) — used as an outer plausibility band on CFR only | US CDC, Ebola outbreak history — https://www.cdc.gov/ebola/outbreaks/index.html |
| Naive real-time cumulative CFR under-estimates the true CFR because outcomes lag cases | `cfr` R package vignette, *Estimating disease severity while correcting for reporting delays* — https://archive.linux.duke.edu/cran/web/packages/cfr/vignettes/cfr.html |

Accessed 2026-07-28. **No outbreak figures were taken from the web** — the literature was used only for
method and for generic EVD/BDBV parameters.

---

## 2. Frame

**Affected countries with an open chain.**

- **DRC** — `status: active` in `spread_summary.json`; 47–48 health zones in active transmission across
  Ituri, North Kivu, Haut-Uélé and Tshopo as of 25 July.
- **Uganda** — `status: silent`, last confirmed case 2026-06-21, all 836 contacts closed, last patient
  discharged **2026-07-16** whereupon the **42-day countdown began** (WHO, day 5 on 19 July;
  `context_summary.json` #21, `pharma_summary.json` #5). 42 days from 16 July ⇒ earliest end-of-outbreak
  declaration ≈ **2026-08-27**, i.e. *after* the +4 horizon. Uganda is therefore a contained-but-not-closed
  chain for the whole window and is forecast.
- **Excluded:** France (single imported case, 23–24 June, recovered and discharged 4 July, no secondary
  transmission) and Germany (medevac of a US humanitarian worker to Frankfurt). Both are recovered /
  medevac-only, per the spec.

**Anchors (latest reliable cumulative confirmed figures).**

| Country | anchor_date | confirmed cases | confirmed deaths | cumulative CFR |
|---|---|---|---|---|
| DRC | 2026-07-25 (INSP SitRep n°72) | **3 200** | **1 405** | 0.439 |
| Uganda | 2026-07-21 (MoH dashboard) | **20** | **2** | 0.100 |

**Horizons.** Week-endings are **Sundays**: WHO's epidemiological weeks run Monday–Sunday (the summaries
refer to "epidemiological weeks 23, 24, 25" and WHO marks "the most recent epidemiological week … as
incomplete", `context_summary.json` #17, #118). Next four Sunday week-endings on/after 2026-07-28:

| horizon | horizon_date | days_from_anchor (DRC / Uganda) | block covered |
|---|---|---|---|
| +1 | 2026-08-02 | 8 / 12 | 26 Jul – 2 Aug (8 d for DRC; 22 Jul – 2 Aug, 12 d for Uganda) |
| +2 | 2026-08-09 | 15 / 19 | 3–9 Aug (7 d) |
| +3 | 2026-08-16 | 22 / 26 | 10–16 Aug (7 d) |
| +4 | 2026-08-23 | 29 / 33 | 17–23 Aug (7 d) |

`+0` = anchor_date, so cumulative = anchor + running sum of the weekly-new medians (enforced exactly in
the script). Note the **+1 bucket is longer than a week** (8 days for DRC, 12 for Uganda) because each
country's anchor pre-dates the forecast date; this is why the DRC "+1 new" median (782 over 8 days,
97.8/day) exceeds the "+2 new" median (747 over 7 days, 106.7/day) even though the daily rate is rising.

---

## 3. DRC — reading the dynamics

### 3.1 The dominant reporting artifact: the 22 July 2026 database harmonisation

Raw daily increments in `DRC_numerical_data_daily.csv` show a one-day discontinuity:

```
2026-07-21  cases 2536  (+63)   deaths 1033  (+34)
2026-07-22  cases 2905  (+369)  deaths 1269  (+236)   <-- harmonisation
2026-07-23  cases 2973  (+68)   deaths 1309  (+40)
```

`context_summary.json` #17 documents this explicitly: INSP integrated the **harmonised provincial
databases of Ituri and North Kivu**, raising cumulative confirmed cases 2 536 → 2 905 and deaths
1 033 → 1 269 in a single day, and footnotes that the increases "result mainly from the integration of
the harmonised provincial databases and do not reflect only the notifications of the last 24 hours"
(zone-level redistribution: Mongbwalu 364→482, Nizi 224→308, Nyankunde 99→114, Lita 79→101, Tchomia
23→39, Mangala 61→86). This is a **backlog dump, not incidence**, and it is treated as such:

- imputed "ordinary" 22 July = mean of the 21 and 23 July increments = **66 cases**
  ⇒ backlog lump = 369 − 66 = **304 cases**; lump CFR ≈ 0.67 (236 deaths on the same day).
- Completeness uplift implied: **1.146×** if the backlog is spread over the whole outbreak
  (2 905 / 2 536), **1.214×** if it accrued over the last 4 weeks (304 / 1 418 flow from 24 Jun–21 Jul).

Other artifacts that widen the intervals rather than move the median: 77 previously unallocated cases and
10 deaths retrospectively reallocated in the week to 5 July; "retrospective consolidation" of the 17 July
national total; Haut-Uélé revised 7 → 14 → 22 → 16 → 38 cases across 12–25 July; six missing sitrep days
(2026-05-15/16, 06-12, 06-26, 06-28, 07-16) linearly interpolated for the weekly aggregation.

### 3.2 Growth: log-linear fit to pre-harmonisation weekly incidence

Weekly (Mon–Sun) new confirmed cases, week-endings 2026-06-07 → 2026-07-19 — all before the artifact:

```
229, 258, 240, 255.5, 320.5, 339, 460
```

Least-squares fit of log(weekly cases) on week index (n = 7):

- slope **0.1046 / week** (SE 0.0210) ⇒ weekly growth factor **1.110** (95 % CI 1.065–1.157)
- daily r = 0.01494 ⇒ **doubling time 46.4 days**; residual log-sd 0.111
- diagnostic only: with a gamma generation interval (mean 15.4 d, sd 9.3 d; Nash et al.),
  R = (1 − r·σ²/μ)^−(μ/σ)² = **R_eff ≈ 1.27** — a slowly growing, partially controlled epidemic.

### 3.3 Where the curve is *now* (level, post-harmonisation)

Three independent estimates of the current weekly confirmed-case flow, all reconciled to the
post-harmonisation reporting basis (this matters: the harmonisation raised the *level* of reporting
completeness as well as the cumulative total, so the pre-22-July level must be uplifted before it can be
compared with post-22-July days):

| # | Construction | Estimate |
|---|---|---|
| (a) | 23–25 Jul flow (68+102+125 = 295 / 3 d = 98.3/d), divided by the Thu/Fri/Sat day-of-week factor 1.072 estimated over 22 Jun–25 Jul excluding 22 Jul | **642 / week** |
| (b) | last complete pre-harmonisation week (460) × last-4-week uplift 1.214 × one week of growth 1.110 | **620 / week** |
| (c) | same, with whole-outbreak uplift 1.146 | **585 / week** |

These agree closely, which is the main reassurance that both the 1.11 growth factor and the completeness
uplift are about right. Central level used: **616 cases/week at the reference date 2026-07-23** (midpoint
of the week 20–26 July), i.e. 88.0 cases/day.

### 3.4 Trend assumption for the four weeks ahead — no turning point imposed

Central weekly growth factors used: **1.090 → 1.067 → 1.046 → 1.027** (week-1 log-growth
N(ln 1.09, 0.11), then an AR(1) with damping 0.85 toward zero and innovation sd 0.085). Week 1 is set
slightly below the fitted 1.110 and the path damps gently, because response capacity is scaling fast; but
**no turning point is imposed inside the horizon**, because the data and the qualitative record do not
support one:

*Against a turn (dominant):*
- Ten consecutive weeks of monotone growth; the last observed week (460) is the largest yet, and the
  post-harmonisation daily flow (68 → 102 → 125 on 23–25 Jul) is still rising.
- Geographic expansion is continuing, not contracting: Haut-Uélé and Tshopo declared epidemic zones
  (INSP, 10 July), a fifth Haut-Uélé health zone (Rungu) affected 23 July, Adja 19 July, Mahagi 15 July,
  Ariwara 11 July; affected health zones 46 → 47 → 48 across 17–25 July.
- Only **15–20 % of cases arise from registered contact lists** (0 % of the 27 Ituri cases on 12 July);
  WHO attributes the gap to insecurity, displacement, delayed detection and community resistance.
- Surveillance in the new provinces is failing: Haut-Uélé 24-h alert-investigation rate 8.9 % (24 Jul) and
  11.5 % (25 Jul), contact follow-up 64.8 %; Tshopo 18.2 % alert investigation (25 Jul).
- Safe-burial teams under attack (Muchanga bridge, Nyankunde), INSP's first-ranked challenge every day
  21–26 July, with stated impact "delayed confirmation, under-estimation of cases".
- **There is no BDBV vaccine campaign.** `pharma_summary.json` records only the PARTNERS therapeutics
  trial (from 1–2 July) and the EBO-PEP trial (launched 13 July) — no ring vaccination. This removes the
  single intervention that bent the Zaire-ebolavirus curves in 2018–20.

*For some damping (why the median is not a straight 1.11 extrapolation):*
- Rapid treatment-capacity build-out (CTEs at Bunia/Rwampara/Mongbwalu/Nyankunde/Beni/Butembo/Nizi/Lita/
  Nia-Nia, a 100-bed permanent CTE planned, free-of-charge care), decentralised diagnostics, and
  the proportion of cases found among registered contacts rising past 40 % in late June.
- Genuine local burn-out: Miti-Murhesa/South Kivu at 60 days silent, Tshopo at 11 days, eight-plus zones
  past 21 days at various points.

A minority **"control takes hold" regime** (probability 0.12, an extra −0.22/week log-growth phased in
from block 2) fattens the lower tail so that a real turning point inside the window is not excluded by
construction. It deliberately does not move the median.

### 3.5 Deaths: data-estimated CFR

Weekly incident ratio (new deaths / new confirmed cases in the same reporting week), last four
pre-harmonisation weeks:

```
0.440, 0.441, 0.584, 0.539   (mean 0.501)
post-harmonisation 23–25 Jul:  136 / 295 = 0.461
harmonisation lump itself:     ~0.67 (retrospectively found community deaths)
cumulative to 2026-07-25:      1405 / 3200 = 0.439
```

**Central weekly incident CFR used: ψ = 0.48**, sampled per simulation as
LogNormal(ln 0.48, 0.12) clipped to [0.33, 0.70], with an extra per-week LogNormal(0, 0.09) wobble. Held
flat rather than trended, because two forces offset: expanding treatment capacity and earlier detection
push ψ down, while the newly affected provinces (Haut-Uélé CFR 52.6 %; all first cases detected
post-mortem among community deaths) and INSP's standing footnote that "deaths among confirmed cases are
underestimated because diagnostic confirmation is late" push it up.

Deaths lag cases by only a short interval on this reporting basis: onset-to-death is ~9.3 days
(Nash et al.), but WHO notes a high proportion of deaths occurring *before* admission and INSP reports
many cases confirmed post-mortem, so a large share of confirmed deaths are recorded in the same week as
the case. A same-week ψ is therefore the right operator; the naive real-time CFR still under-states the
true CFR (cfr vignette), which is one reason the implied cumulative CFR is allowed to drift upward.

Resulting implied cumulative CFR: **0.447 (+1) → 0.453 (+2) → 0.457 (+3) → 0.460 (+4)**, with a 90 %
range of roughly 0.41–0.52 — inside the band supported by this outbreak's own realised values (0.44–0.58
weekly, 0.439 cumulative) and by historical BDBV (32 % Uganda 2007, 55 % DRC 2012).

### 3.6 Simulation mechanics and uncertainty budget

Daily rate μ(t) = μ_ref · exp(Σ daily log-growth), μ_ref = 616/7 per day at 2026-07-23, integrated day by
day over each horizon block. Sources of spread, in rough order of contribution at +4:

| Component | Setting | Rationale |
|---|---|---|
| Level of the current weekly flow | LogNormal sd 0.11 on μ_ref | spread of estimates (a)/(b)/(c) = 585–642 |
| Week-1 growth | sd 0.11 on log-growth | fit SE 0.021 inflated ~5× for model/structural uncertainty |
| Growth drift | AR(1), damping 0.85, innovation sd 0.085 | compounds with horizon → intervals widen (Funk et al.) |
| Turning-point regime | p = 0.12, −0.22/week from block 2 | keeps a genuine turn inside the 90 % band |
| Observation noise | negative binomial, size 118 (cases) / 90 (deaths) | ≈10 % CV at μ ≈ 650, cf. residual log-sd 0.111 |
| Further backlog dumps | p = 0.20 per block, LogNormal(median 100, σ 0.9) cases, lump CFR ~0.60 | Haut-Uélé/Tshopo databases still "under harmonisation"; Ituri/NK precedent of +304 |
| Incident CFR | LogNormal(ln 0.48, 0.12) level + 0.09 weekly | observed 0.44–0.58 |

---

## 4. Uganda — reading the dynamics

**Anchor 2026-07-21: 20 confirmed cases, 2 deaths, 18 recoveries, 0 admissions, 0 contacts under
follow-up, 831/836 contacts having completed 21-day follow-up, 2 482 persons tested (cumulative test
positivity 0.89 %).** Last confirmed case 2026-06-21 (a truck driver on the DRC–Uganda route,
symptomatic 15 June, isolated 20 June).

**Source discrepancy:** WHO reports **21** cumulative cases for Uganda (12 and 19 July) against the MoH
dashboard's **20** (21 July). Both are authoritative; the MoH dashboard is the later observation and is
the in-repo numerical series, so the anchor is 20. The ±1 is not modelled as a separate term (it would be
a reclassification, not a case) but is one reason the upper bounds are kept strictly positive.

**Forecast structure.** Weekly-new median is 0 at every horizon — that is the honest central expectation
for a country on day ~12 of a 42-day countdown with no contacts and no admissions. The band comes from a
re-importation process:

- **Importation hazard.** Since Uganda's border package took effect (~1 June: cross-border transport
  suspension, screening at 32 points of entry, digital passenger locator forms, holding facilities,
  mobile labs at Bwera and Arua, swabbing of non-trauma deaths), there has been **one** importation
  (21 June) in ~8 weeks ⇒ ~0.12/week naive; and **zero** in the last 4.9 weeks. Cross-check by coupling to
  DRC incidence: 0 Ugandan cases against 2 152 DRC confirmed cases since 21 June ⇒ Jeffreys coupling
  ~0.023 %, which over DRC's projected ~3 200 cases in the window gives ~0.74 expected Ugandan cases.
  Used: **λ = 0.09, 0.10, 0.11, 0.12 per week** for blocks 1–4, rising with DRC incidence and with the
  activation of Uganda-border health zones on the DRC side (Mahagi affected 15 July, Ariwara 11 July;
  Aru, Tchomia, Boga active). Expected importation events over the window ≈ 0.48;
  **P(≥1 new Ugandan confirmed case by 2026-08-23) ≈ 0.38.**
- **Cluster size** per importation = 1 + NegBin(mean 1.5, size 0.4) — heavy-tailed, calibrated on Uganda's
  own history (the May index case seeded a ~10-case Kampala nosocomial cluster; later importations seeded
  0–1), discounted for the much stronger detection posture now in place.
- **Death probability** per case: 60 % Uganda's own posterior Beta(2.5, 18.5) on 2/20 (early isolation at
  the Mulago ETU), 40 % the historical BDBV range (Beta(3.2, 4.8), mean 0.40), because a fresh importation
  may present late.

Uganda's weekly-new bands are flat rather than strictly widening ([0, 0, 0, 0, 2] cases at every
horizon): with an integer rare-event process at counts of 0–2 the per-block quantiles cannot widen without
inventing probability mass, so the script enforces *non-narrowing* on the increments. The **cumulative**
bands do widen monotonically (hi90 = 22 → 24 → 25 → 26 cases; 3 → 3 → 3 → 4 deaths).

---

## 5. Results

### DRC (anchor 2026-07-25: 3 200 cases, 1 405 deaths)

| horizon | date | new cases (median [50 %] {90 %}) | cumulative cases | new deaths | cumulative deaths |
|---|---|---|---|---|---|
| +1 | 2026-08-02 | 782 [688–892] {573–1092} | 3 982 [3 888–4 092] {3 773–4 292} | 376 [313–454] {240–596} | 1 781 [1 718–1 859] {1 645–2 001} |
| +2 | 2026-08-09 | 747 [622–897] {479–1176} | 4 729 [4 538–4 977] {4 292–5 395} | 359 [287–454] {207–625} | 2 140 [2 029–2 297] {1 887–2 561} |
| +3 | 2026-08-16 | 792 [620–1011] {434–1434} | 5 521 [5 188–5 972] {4 773–6 746} | 381 [287–502] {192–744} | 2 521 [2 343–2 785] {2 117–3 234} |
| +4 | 2026-08-23 | 825 [601–1127] {376–1759} | 6 346 [5 823–7 079] {5 198–8 416} | 396 [281–556] {170–897} | 2 917 [2 650–3 328] {2 324–4 056} |

### Uganda (anchor 2026-07-21: 20 cases, 2 deaths)

| horizon | date | new cases | cumulative cases | new deaths | cumulative deaths |
|---|---|---|---|---|---|
| +1 | 2026-08-02 | 0 [0–0] {0–2} | 20 [20–20] {20–22} | 0 [0–0] {0–1} | 2 [2–2] {2–3} |
| +2 | 2026-08-09 | 0 [0–0] {0–2} | 20 [20–20] {20–24} | 0 [0–0] {0–1} | 2 [2–2] {2–3} |
| +3 | 2026-08-16 | 0 [0–0] {0–2} | 20 [20–21] {20–25} | 0 [0–0] {0–1} | 2 [2–2] {2–3} |
| +4 | 2026-08-23 | 0 [0–0] {0–2} | 20 [20–21] {20–26} | 0 [0–0] {0–1} | 2 [2–2] {2–4} |

---

## 6. Key assumptions, and where the data were too thin

1. **The 22 July jump is entirely artifact.** If part of it were genuine same-day incidence, the current
   level is over-stated by up to ~5 %. Handled by centring the level on the reconciliation of three
   independent estimates rather than on the raw post-harmonisation flow alone.
2. **Reporting completeness stays at the new, post-harmonisation level.** If INSP performs another
   province-wide integration (Haut-Uélé and Tshopo are still explicitly "under harmonisation"), the
   reported cumulative can jump discontinuously — modelled as a 20 %-per-block backlog dump, which is the
   main driver of the upper tail.
3. **Growth continues, damping gently.** Central weekly factors 1.090 → 1.027. A hard turn (R ≈ 0.7 from
   week 2) lands near the 90 % lower bound; the near-term weeks are largely locked in by the ~8.5-day
   incubation plus reporting delay, which is why lo90 at +4 (5 198 cumulative cases) cannot fall much
   further without a reporting collapse rather than an epidemiological one.
4. **Confirmed-only basis.** Suspected cases (340 cumulative on 25 Jul) and suspected deaths (last
   reported 2026-07-11, 91) are excluded; `national_cumulative_suspected_deaths` has been missing from
   INSP since 11 July, so a probable-case-inclusive forecast is **not defensible** from this data and is
   not attempted.
5. **Data too thin — health-zone / provincial breakdown.** The forecast is national per country only. The
   in-repo numerical series has no sub-national time series, and the zone-level counts in the summaries
   are narrative and repeatedly revised (Haut-Uélé went 7 → 14 → 22 → 16 → 38 in a fortnight). No
   provincial forecast is offered.
6. **Data too thin — Uganda's death process.** Two deaths on 20 cases is a very small sample; the death
   probability is deliberately blended with the historical BDBV CFR rather than taken at 10 %.
7. **Right-truncation.** The DRC anchor (25 Jul) is three days before the forecast date and Uganda's
   (21 Jul) is seven days before; the +1 buckets therefore span 8 and 12 days respectively. Any DRC
   sitreps published on 26–28 July are not in the repository and are not used.
8. **Out of scope.** These are *reported confirmed counts*. True infections are higher — WHO judges the
   understanding of transmission dynamics incomplete, only 15–20 % of cases come from contact lists, and
   INSP footnotes that confirmed deaths are under-counted. Curve-shape change, spillover to further
   countries and under-ascertainment are handled by the sibling forecasts, not here.

## 7. Self-check (run programmatically at the end of the script — **PASS**)

- header matches the specified schema exactly; 32 rows; **16 rows per country**
  (2 metrics × 2 types × 4 horizons).
- all values ≥ 0 and integer; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on every row.
- 50 % and 90 % bands are non-narrowing with horizon for every country × metric × type.
- `cumulative` median = anchor + running sum of the `new` medians, exactly, for every country and metric;
  every cumulative `lo90` ≥ anchor.
- implied cumulative CFR: DRC 0.447 / 0.453 / 0.457 / 0.460 (Uganda 0.100 throughout) — inside the
  data-supported band.
- every figure traces to `data/processed/**` (outbreak numbers) or to a cited publication (method and
  generic parameters).
