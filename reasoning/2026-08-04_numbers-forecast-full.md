# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date 2026-08-04** (Tuesday, from the run context)
**Output** `forecasts/numbers/2026-08-04_full.csv` — 32 rows (16 per country)
**Script** `scripts/forecast_numbers_2026-08-04.py` (seed 20260804, 400 000 Monte-Carlo draws;
prints the whole derivation and runs the self-check at the end)
**Prior run** `forecasts/numbers/2026-07-28_full.csv` / `reasoning/2026-07-28_numbers-forecast-full.md`
— used as a prior and scored against outturn in §7, **not** copied.

Basis: **reported laboratory-CONFIRMED** cumulative cases and confirmed deaths. Suspected/probable
cases are excluded throughout (they are reported separately by INSP and are volatile — the daily
`national_cumulative_suspected_cases` column oscillates between 227 and 374 with no cumulative
structure, so it is unusable as a level).

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Content used | Latest date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | daily national cumulative confirmed cases / confirmed deaths / recoveries | **2026-08-02** (3 802 / 1 707 / 727) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of each column; the 2026-08-02 row comes from the `insp_fallback` scrape of INSP SitRep **N°080** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `SitRep_MVE_RDC_N_080_02-08-2026.pdf`); the GitHub-processed per-indicator CSVs (`INRB-UMIE/BDBV2026-Data`) only run to 2026-08-01 (3 748 / 1 657) | 2026-08-02 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28 (20 cumulative; last new case 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths 2, recoveries 18, current admissions 0, active contacts under follow-up 0, contacts completed 21-day follow-up 821/831, persons tested 2 482, travellers screened 5 465 | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28 ("Tuesday, 28 July 2026") | 2026-07-28 |

### 1.2 Qualitative summaries used to reconcile the series and to set trend / interval width

`data/spread-summaries/spread_summary.json` (report dates to 2026-08-03), `data/context-summaries/context_summary.json`,
`data/npi-summaries/npi_summary.json`, `data/pharma-summaries/pharma_summary.json`. The load-bearing items:

- **DRC record** — INSP SitRep **N°080** (reporting day 2026-08-02): 58 new confirmed cases
  (Ituri 39, North Kivu 18, Haut-Uélé 1), 37 confirmed deaths, 19 recoveries in 24 h, cumulative
  **3 802 / 1 707, CFR 44.9 %**, 51 of 140 affected health zones in five provinces, Lubero (North Kivu)
  newly affected. Daily reported new confirmations 30 Jul–2 Aug: **73, 69, 74, 58**.
- **The 22 July artifact** — INSP reported *97* new cases and *62* deaths for 22 July while the
  cumulative rose by *369* cases and *236* deaths, "noting that the large increases in the cumulative
  figures resulted mainly from the integration of the harmonised Ituri and North Kivu provincial
  databases and did not reflect the notifications of the previous 24 hours alone".
- **WHO weekly external situation report 11, data as of 2026-07-26** — 839 additional confirmed cases
  and 470 additional confirmed deaths since the 19 July update, **of which 272 cases and 174 deaths
  were "identified through retrospective data reconciliation"**; the outbreak "has now exceeded the two
  previously documented Bundibugyo virus disease outbreaks and is the largest to date". This is the
  authoritative decomposition of the artifact and it is what I use (see §3.1).
- **Uganda record** — Africa CDC executive situation brief **No. 71** (reporting date 2026-07-27,
  published 2026-07-28): **Uganda's Ministry of Health declared the outbreak over on 2026-07-28**,
  "leaving the DRC as the only country with an ongoing outbreak"; briefs No. 74–76 (30, 31 Jul, 1 Aug)
  repeat that Uganda's 20 cases / 2 deaths / 18 recoveries are "retained only as historical cumulative
  totals", with no patient in isolation and no contact under follow-up, while border-adjacent DRC health
  zones (Mahagi, Aru, Ariwara) keep cross-border risk high.
- **Surveillance quality (widens intervals, no median effect):** national contact follow-up
  78.0 % → 80.1 % → **79.2 %** (31 Jul, 1 Aug, 2 Aug) of 18 276 contacts — far below the 95 % operational
  threshold; three Ituri zones hold 76.5 % of the 2 062 contacts not seen; Kambala, Logo and Damas have
  cumulative cases but **no contacts listed at all**. Haut-Uélé presented **no alert-management slide**
  on 1 and 2 Aug and its cumulative deaths were retrospectively raised 30 → 34 on 2 Aug; **Tshopo
  transmitted no deck at all for 2 August**, so the national totals for that day cover only three
  provinces. Apparent test positivity on 2 Aug: Ituri **25.2 %** (53/210), North Kivu **13.6 %** (18/132).
- **Pharmaceutical tools (why no sharp turn is available):** `pharma_summary.json` records **no BDBV
  vaccination campaign anywhere**. Candidate Bundibugyo vaccines are at **Phase I in the United Kingdom**
  (WHO, as of 2026-07-26). Therapeutics are confined to the WHO **PARTNERS** trial (MBP134 and
  remdesivir, opened 2026-07-02) and **EBO-PEP** (ALIMA, from 2026-07-13) with a **cumulative 22
  participants** to 1 Aug — no population-level effect on CFR inside a four-week horizon.
- **Response frictions:** insecurity targeting burial teams (Muchanga bridge attack; Nyankunde paralysis)
  is INSP's first-ranked challenge every day to 2 Aug; nine burial refusals persisted in Ituri on 2 Aug;
  an absconded case was recovered at Pawa (Haut-Uélé); a Kisangani religious leader is broadcasting
  denial of the outbreak; North Kivu has 5 of 30 ambulances and 0 of 20 hearses functional, 2 of 11
  treatment centres to standard, no health zone free of IPC stockouts.

### 1.3 Method and parameters taken from the literature (web) — cited, not remembered

| Item | Value | Source |
|---|---|---|
| Serial interval (used as generation interval) | **15.4 d (95 % CI 13.2–17.5)**; sd 9.3 d | Nash RK et al., *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis 2024;24(12):e762–e773, doi:10.1016/S1473-3099(24)00374-8 — https://pubmed.ncbi.nlm.nih.gov/39127058/ |
| Incubation period | 8.5 d (7.7–9.2) | ibid. |
| Symptom-onset-to-death | **9.3 d (8.5–10.1)** — short, so most confirmed deaths land in the same reporting week as the confirmation | ibid. |
| Symptom-onset-to-recovery | 13.0 d (10.4–15.7) | ibid. |
| Negative-binomial observation model; random-walk on the transmission term; "good probabilistic calibration at one or two weeks ahead, increasingly unreliable at longer horizons" | model structure + mandate for horizon-widening intervals | Funk S, Camacho A, Kucharski AJ, Lowe R, Eggo RM, Edmunds WJ, *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone 2014-15*, PLOS Comput Biol 2019;15(2):e1006785, doi:10.1371/journal.pcbi.1006785 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785 |
| Log-linear weekly-growth extrapolation of an epicurve for short-term projection | central-path construction | Nouvellet P et al. / `incidence` epicurve framework, F1000Research 2019;8:139 — https://f1000research.com/articles/8-139 |
| Wallinga–Lipsitch R from a growth rate with a gamma generation interval: R = (1 + rσ²/µ)^(µ²/σ²) | R_eff diagnostic only (§3.3) | standard result, applied with the Nash et al. GI above |
| Historical BDBV context: Uganda 2007–08 ≈ 56 confirmed / 37 deaths (CFR ≈ 25 %); DRC (Isiro) 2012 ≈ 38 confirmed / 13 deaths (CFR ≈ 34–50 %); BDBV CFR historically ~25–50 % | sanity band on CFR only — **not** used to set this outbreak's CFR, which is estimated from its own data | CDC Ebola/Bundibugyo FAQ https://www.cdc.gov/ebola/faq/index.html ; CEPI, *Bundibugyo virus — what it is and what it is not* https://cepi.net/bundibugyo-virus-what-it-and-what-it-not ; Kratz T et al., Isiro 2012, https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/ |

No current-outbreak figure was taken from the web. Where the web and the repository could have
disagreed, the repository (INSP / WHO / Africa CDC as captured in the summaries) governs.

---

## 2. Frame

**Affected countries.** DRC only has ongoing transmission (last confirmed case 2026-08-02; INSP N°080
records a newly affected health zone that day). **Uganda's outbreak was declared over by its Ministry of
Health on 2026-07-28** — a *closed*, not a contained-but-open, chain: 0 patients in isolation, 0 contacts
under follow-up, 821 of 831 contacts having completed 21-day follow-up, last confirmed case 2026-06-21.
Under a strict reading of "active/ongoing transmission" Uganda would drop out. I nevertheless keep
Uganda's 16 rows, **re-framed as a re-introduction/importation forecast**, because (a) the task names it,
(b) it preserves comparability with the 2026-07-28 run and downstream consumers, and (c) WHO explicitly
keeps Uganda "at high risk of reintroduction" given transmission along the Ariwara–Aru–Mahagi,
Bunia–Nizi–Mahagi, Bunia–Tchomia and Beni–Kasindi corridors. **Uganda's rows must be read as "probability
that Uganda reports newly confirmed BDBV cases at all", not as an ongoing epidemic curve.**
Excluded: the medevacuated aid worker (to Europe, 12 July; Frankfurt/France records in the summaries) —
imported, recovered, no local transmission, and no country of ongoing transmission is created by it.

**Reporting week-ending = Sunday — verified, not assumed.** WHO's weekly external situation reports carry
data "as of" 21 Jun, 28 Jun, 5 Jul, 12 Jul, 19 Jul, 26 Jul 2026 — all Sundays (sitrep 11 = 26 July).
`2026-08-02` (the anchor) is also a Sunday.

**Anchors and horizons**

| Country | anchor_date | anchor cases | anchor deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| DRC | **2026-08-02** | **3 802** | **1 707** | 2026-08-09 (7 d) | 2026-08-16 (14 d) | 2026-08-23 (21 d) | 2026-08-30 (28 d) |
| Uganda | **2026-07-28** | **20** | **2** | 2026-08-09 (12 d) | 2026-08-16 (19 d) | 2026-08-23 (26 d) | 2026-08-30 (33 d) |

`+0` is the anchor date, so cumulative = anchor + running sum of weekly-new, exactly, on the median path.

**Source agreement at the anchor.** No reconciliation was needed: Africa CDC briefs No. 74/75/76 give
3 605/1 587 (30 Jul), 3 674/1 621 (31 Jul) and 3 748/1 657 (1 Aug) — identical to the INSP daily CSV — and
WHO sitrep 11 gives 3 262/1 437 as of 26 Jul, also identical. The 2026-08-02 anchor rests on INSP N°080
alone (no WHO/Africa CDC publication for that day is in the repository), and the provincial table sums
exactly to it: Ituri 3 317 + North Kivu 414 + Haut-Uélé 61 + Tshopo 7 + South Kivu 3 = **3 802**;
deaths 1 382 + 285 + 34 + 5 + 1 = **1 707**. Where INSP's own tables were internally inconsistent
(49 vs 50 of 140 affected zones on 1 Aug; the Wanie-Rukula classification pending harmonisation) I used
the national cumulative row, which is what WHO and Africa CDC also carry.

---

## 3. DRC — reading the dynamics

### 3.1 The dominant reporting artifact, now resolved by WHO

Weekly (Sunday week-ending) reported new confirmed cases and deaths, from the daily cumulative series
(`2026-06-28` is the only Sunday missing from the sitrep series inside the fitting window and is linearly
interpolated between 06-27 and 06-29 → 1 304 cases / 380 deaths; WHO's own weekly value for that date,
1 307 / 377, agrees to within 3 cases):

```
week ending    cases  deaths   cases*  deaths*  ratio*   d/c*
2026-05-31       216      38      216       38       -   0.176
2026-06-07       229      53      229       53   1.060   0.231
2026-06-14       258      91      258       91   1.127   0.353
2026-06-21       240      75      240       75   0.930   0.312
2026-06-28       256     113      256      113   1.067   0.441
2026-07-05       320     141      320      141   1.250   0.441
2026-07-12       339     198      339      198   1.059   0.584
2026-07-19       460     248      460      248   1.357   0.539
2026-07-26       839     470      567      296   1.233   0.522
2026-08-02       540     270      540      270   0.952   0.500
* = backlog-adjusted: WHO sitrep 11's 272 retrospective cases and 174 retrospective
    deaths removed from the week ending 2026-07-26 (that week only)
```

Two independent confirmations that the 272/174 split is right:
1. Summing INSP's *reported* daily new confirmations for 20–26 July — 50 + 63 + **97** + 68 + 102 + 125 + 62
   (using the 97 INSP notified for 22 July, not the 369 the cumulative moved) — gives **567**, exactly
   839 − 272.
2. The following full week ran at **540**, i.e. the ongoing flow did *not* step up after the
   harmonisation. **The harmonisation was a one-off retrospective addition, not a permanent uplift in
   reporting completeness.** This is the single biggest change from the 2026-07-28 run (§7).

The 272/174 are *not* redistributed into earlier weeks: they belong to earlier onset dates, so the true
epidemic curve for June–mid-July was higher than reported, but for a forecast of *reported* counts what
matters is the flow of new reports, which the backlog-adjusted column measures.

### 3.2 Where the curve is now — three reconciled reads of the level

| # | Construction | Estimate (cases/week) |
|---|---|---|
| (a) | last full reported week, w/e 2026-08-02 | **540** |
| (b) | last four reported days, 30 Jul–2 Aug: (73+69+74+58)/4 = 68.5/d | **480** |
| (c) | bottom-up provincial recomposition (below), projected one week | **524** |

Provincial recomposition of the week ending 2026-08-02 (from `spread_summary.json`; Ituri's 26 July level
is INSP N°073's "88.9 % of the 3 262 national", North Kivu's is the residual, Haut-Uélé's 39 is its
27 July cumulative so its increment spans 6 days):

```
Ituri        2 900 -> 3 317   +417   (daily 30 Jul-2 Aug: 52, 53, 49, 39  -> declining)
North Kivu     313 ->   414   +101   (daily 15, 12, 22, 18  -> growing; Lubero newly affected 2 Aug)
Haut-Uele       39 ->    61    +22   (daily 6, 4, 3, 1  -> decelerating, but surveillance is broken)
Tshopo           7 ->     7      0   (last confirmed case 2026-07-29; no deck transmitted 2 Aug)
South Kivu       3 ->     3      0   (episode closed; last case 2026-05-29)
total                          540   == the national weekly new  (exact internal check)
```

Projecting each province one week (Ituri ×0.93, North Kivu ×1.12, Haut-Uélé flat, Tshopo ≈1) gives
388 + 113 + 22 + 1 = **524**.

### 3.3 Growth: a genuine deceleration, and how much of it to believe

Backlog-adjusted weekly ratios: 1.060, 1.127, 0.930, 1.067, 1.250, 1.059, **1.357, 1.233, 0.952**.

- geometric mean of the last 6 transitions: **1.145** (sd of log-ratios **0.132**)
- last 3 weeks (460 → 540): **1.083 / week**
- last 1 week (567 → 540): **0.952**

R_eff diagnostic (Wallinga–Lipsitch, gamma GI mean 15.4 d / sd 9.3 d, Nash et al.):

| weekly ratio | R_eff | period |
|---|---|---|
| 1.145 | **1.33** | June – mid-July |
| 1.083 | 1.19 | last 3 weeks |
| 0.952 | **0.90** | last week |
| 0.960 | 0.91 | central path used below |

So the epidemic has moved from clearly growing (R ≈ 1.3) to approximately the R = 1 threshold, with the
single most recent week just below it. With a 15.4-day generation interval, two consecutive weeks at
540/567 is roughly *one* generation of flat incidence — real information, but not yet a demonstrated
turning point.

**Central path used: 520, 499, 479, 460 cases/week — a weekly ratio of 0.960, i.e. a plateau tilting into
a mild decline.** The +1 level sits between reads (a)/(c) and (b). I do **not** impose a turning point
(no sustained decline is written in), and I do not extrapolate the 1.083–1.145 growth of the fitting
window either, because the last two weeks contradict it.

*Supporting the flat-to-mildly-declining central path*
- Ituri, 87 % of the caseload, is declining: 87 (27 Jul) → 52 → 53 → 49 → 39 new/day.
- Alert investigation within 24 h improved nationally 78.7 % → 87.2 % → **92.0 %** (31 Jul → 2 Aug); North
  Kivu more than doubled its alert flow in a day (571 → 731) while holding 99.6 % investigation.
- Contacts *seen* rose from 8 382 (13 Jul) to 14 466 (2 Aug), +73 % in 20 days — the tracing system is
  scaling even if its coverage rate is not.
- Recoveries accelerating: 597 (27 Jul) → 727 (2 Aug), including +42 in the 24 h to 1 Aug.
- Local burn-out is real where it has occurred: South Kivu 52 days silent, Tshopo static at 7 cases.

*Against any decline — held in the upper tail, not in the median*
- **North Kivu is growing** (+101 in the week, 15/12/22/18 per day) with CFR **68.8 %**, the highest in the
  country, and 209 community deaths — a signature of detection mostly at death; Lubero became its
  12th affected zone on 2 Aug. Butembo/Beni/Katwa are dense urban zones.
- Contact follow-up **stuck at ~79 %** with three Ituri zones holding 76.5 % of contacts not seen and
  Kambala/Logo/Damas holding cases with no contact list at all; Mangala at 43.7 %.
- Haut-Uélé's surveillance is not functioning (no alert slide 1–2 Aug, follow-up frozen at 66.7 % for
  three days, 1 of 13 planned laboratories operational) and **Tshopo transmitted nothing for 2 August** —
  the anchor is therefore mildly *downward*-biased and further upward harmonisation is likely.
- Apparent positivity 25.2 % (Ituri) / 13.6 % (North Kivu) — ascertainment is still incomplete, and the
  six RadiOne machines being deployed to Wamba/Boma Mangbetu/Rungu could *raise* reported counts.
- Africa CDC (13–17 Jul) and WHO: transmission "largely occurring outside known contact chains".
- **No BDBV vaccine exists to deploy** (Phase I, UK). The single intervention that bent the
  Zaire-ebolavirus curves in 2018–20 is unavailable, so control rests entirely on surveillance,
  isolation and safe burial — all documented as underperforming.
- Kisangani (≈1.6 m inhabitants, riverine/air hub) remains one importation away from an urban focus.

### 3.4 Deaths: data-estimated incident CFR, deaths lagging cases

Incident ratio ψ = new confirmed deaths / new confirmed cases in the same reporting week
(backlog-adjusted): 0.441, 0.441, 0.584, 0.539, 0.522, **0.500** — last six weeks, sd of log = **0.112**,
last three declining ~0.02/week. The one-week-lagged ratio (deaths_t / cases_{t−1}) is 0.625, 0.732,
0.643, 0.476 — noisier, which is why a mostly-contemporaneous operator is preferred.

Why deaths land largely in the *same* week as the case: onset-to-death is only **9.3 d** (Nash et al.),
and 56–60 % of confirmed deaths in Ituri and all of North Kivu's on some days are **community deaths**,
i.e. confirmed post-mortem — case confirmation and death are then simultaneous events. I therefore apply
ψ to `0.60 × cases(week t) + 0.40 × cases(week t−1)`, with `cases(week 0) = 540`.

**ψ = 0.505** central, sampled LogNormal(ln 0.505, 0.100) then random-walked with sd 0.050/week and a
+0.4 %/week drift. The drift is small and upward because two forces nearly offset:

- *down*: treatment capacity (1 050 beds, 707 in isolation on 2 Aug), free-of-charge care rolling out
  across 163 preselected facilities in Ituri, accelerating recoveries, earlier detection;
- *up*: North Kivu (CFR 68.8 %, 209 of its 285 deaths community deaths) is taking a rising share of the
  caseload — **18.7 %** of the week's new confirmations (101/540) and **31.0 %** of the day's on 2 August,
  against 12.9 % (8/62) on 26 July and 11.2 % (11/98) on 27 July — Haut-Uélé is at 55.7 % with all first
  cases found post-mortem, and INSP's standing footnote is that deaths among confirmed cases are
  under-counted because confirmation is late.

Anchor cumulative CFR **1 707 / 3 802 = 44.9 %**, up from 39.9 % (19 Jul) and 44.1 % (26 Jul).
Resolved-outcome CFR is **1 707 / (1 707 + 727) = 70.1 %**, so the cumulative reported CFR still has room
to climb; 1 368 confirmed cases have no recorded outcome yet.

Implied cumulative CFR on the median path: **45.7 % → 46.4 % → 47.0 % → 47.4 %** (90 % simulated range
43.8 %–51.8 %). That is a smooth continuation of the observed 39.9 → 44.1 → 44.9 trajectory, and it sits
inside a band supported by this outbreak's own realised values (weekly 0.44–0.58, provincial 41.7 %–68.8 %)
and above but not implausibly far from historical BDBV (25 % Uganda 2007–08; ~34–50 % Isiro 2012). A hard
guard rail clips every simulated path to a cumulative CFR in [0.40, 0.56] and forbids cumulative deaths
from decreasing.

### 3.5 Simulation mechanics and uncertainty budget

`λ_t = CENTRAL[t] · exp(u_t)`, `u_1 = 0.150·z`, `u_t = u_{t−1} + 0.135·z` (a log-level random walk, so
intervals widen with the horizon per Funk et al.); reported cases
`N_t ~ NegBin(mean λ_t, size 100)`; deaths `~ NegBin(ψ_t·(0.6 N_t + 0.4 N_{t−1}), size 80)`.

| Component | Setting | Rationale |
|---|---|---|
| step-1 log-level uncertainty | sd 0.150 | empirical sd of weekly log-ratios = 0.132, inflated for regime uncertainty |
| per-step random-walk innovation | sd 0.135 | intervals must widen; calibration degrades past 2 weeks (Funk et al.) |
| observation noise | NegBin size 100 (cases) / 80 (deaths) | ≈11 % CV at a mean of 520 |
| further harmonisation dumps | p = 0.15/week, LogNormal(median 140, σ_log 0.65) cases, backlog CFR 0.60 | Haut-Uélé and Tshopo data explicitly "under harmonisation"; Haut-Uélé deaths raised 30→34 on 2 Aug; precedent of +272/+174 |
| minority "control takes hold" regime | p = 0.15, extra −0.11/week log-growth from +2 | keeps a genuine turning point inside the 90 % band without moving the median |
| incident CFR | LogNormal(ln 0.505, 0.100) + 0.050/week walk, +0.4 %/week drift | observed ψ 0.500–0.539, sd(log) 0.112 |
| CFR guard rail | cumulative CFR clipped to [0.40, 0.56] | keeps deaths consistent with an in-band CFR |

The 15 % dump probability lifts the *predictive median* of weekly new cases slightly above the central
path (534 vs 520 at +1, 459 vs 460 at +4) — that is intentional and correct: a further backlog dump is a
real possibility that the median should price in.

---

## 4. Uganda — re-introduction forecast

**Anchor 2026-07-28: 20 confirmed cases, 2 deaths, 18 recoveries, 0 admissions, 0 active contacts,
821/831 contacts having completed 21-day follow-up, 2 482 persons tested (cumulative positivity 0.81 %),
5 465 travellers screened.** Last confirmed case **2026-06-21** (a truck driver on the DRC–Uganda route,
symptomatic 15 June, entered Uganda 19 June, isolated 20 June). **Outbreak declared over by the MoH on
2026-07-28.** Every case-series row from 2026-06-22 to 2026-07-28 shows `new_confirmed_cases = 0`
(37 consecutive reported days).

There is therefore **no ongoing transmission to project**. The forecast is a hazard model for *newly
reported* confirmed cases arising from re-importation:

- **Weekly hazard of ≥1 newly confirmed case: median 0.08**, itself uncertain — drawn
  LogNormal(ln 0.08, 0.50) per simulation and held across the four weeks (parameter, not observation,
  uncertainty). Calibration of that hazard: **0 importation-derived confirmations in the 6 weeks
  22 Jun–2 Aug**, against roughly 5–8 distinct importation events in the 6 weeks before (index case via
  Hoima/Kampala, a woman from Bunia, Congolese nationals travelling for care, the driver of the index
  case, health workers of the admitting facility, the June truck driver). A rule-of-three upper bound on
  0/6 weeks is ≈0.5/week; the realised recent rate is 0. 0.08 sits nearer the observed zero than the
  bound, because border screening is now operating (5 465 travellers screened) — but it is not zero,
  because Mahagi, Aru and Ariwara are actively transmitting on the corridor.
- **Cluster size given an introduction:** 1 (50 %), 2 (20 %), 3 (13 %), 4 (7 %), 5 (4 %), 6 (3 %), 8 (2 %),
  12 (1 %) — matched to Uganda's own realised experience (20 cases from ~6 introductions, largest
  secondary cluster ~6, all extinguished within one generation), with 60 % of a cluster confirmed in the
  introduction week and 40 % the week after (generation interval 15.4 d).
- **Deaths:** Binomial(cases, 0.10), Uganda's own realised CFR (2/20).

Result: median 0 new cases and 0 new deaths at every horizon, cumulative stuck at 20/2; the 90 % upper
bound on cumulative cases widens 21 → 22 → 23 → **24**. Cumulative probability of Uganda reporting any
newly confirmed case within the four weeks ≈ **31 %** (E[hazard] 0.091/week, 95th percentile 0.182/week).

Two deliberate reporting choices, stated because they are not raw Monte-Carlo quantiles:
- **hi90 for weekly-new cases is 1 at every horizon.** With P(0 in a week) ≈ 0.92 the true 95th percentile
  *is* 1, but integer granularity means this band cannot widen with the horizon even though the
  underlying uncertainty does. The cumulative band is where the widening is visible.
- **hi90 for deaths is floored at 1 (new) and 3 (cumulative).** The unfloored 95th percentile is 0/2,
  because a death requires both an importation and a fatal outcome (≈1.3 %/week). Reporting 0 would read
  as "impossible", which it is not: one imported severe case would produce one death. The floor is an
  explicit statement of upside, not a calibrated quantile.

---

## 5. Results

### DRC — anchor 2026-08-02: 3 802 confirmed cases, 1 707 confirmed deaths

| horizon | date | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) | implied CFR |
|---|---|---|---|---|---|---|
| +1 | 2026-08-09 | **534** (386–776) | **4 336** (4 188–4 578) | **276** (193–417) | **1 983** (1 900–2 124) | 45.7 % |
| +2 | 2026-08-16 | **507** (337–784) | **4 843** (4 570–5 274) | **265** (168–430) | **2 248** (2 092–2 503) | 46.4 % |
| +3 | 2026-08-23 | **482** (296–790) | **5 325** (4 916–5 967) | **253** (149–433) | **2 501** (2 270–2 878) | 47.0 % |
| +4 | 2026-08-30 | **459** (260–793) | **5 784** (5 227–6 662) | **241** (132–437) | **2 742** (2 433–3 254) | 47.4 % |

### Uganda — anchor 2026-07-28: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| horizon | date | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) |
|---|---|---|---|---|---|
| +1 | 2026-08-09 | **0** (0–1) | **20** (20–21) | **0** (0–1) | **2** (2–3) |
| +2 | 2026-08-16 | **0** (0–1) | **20** (20–22) | **0** (0–1) | **2** (2–3) |
| +3 | 2026-08-23 | **0** (0–1) | **20** (20–23) | **0** (0–1) | **2** (2–3) |
| +4 | 2026-08-30 | **0** (0–1) | **20** (20–24) | **0** (0–1) | **2** (2–3) |

---

## 6. Key assumptions, and where the data were too thin

1. **The 22 July harmonisation was a one-off, not a level shift.** Load-bearing, and now supported by two
   post-harmonisation weeks (567, 540) plus WHO's explicit 272/174 decomposition. If it *were* a level
   shift I would be under-forecasting by ~15 %; the dump mixture in the upper tail covers that case.
2. **The anchor is mildly downward-biased.** Tshopo transmitted no deck for 2 August and Haut-Uélé no
   alert slide; Wanie-Rukula's case sat outside the cumulative totals for days pending harmonisation.
   Handled as upside (p = 0.15/week dump), not by adjusting the anchor — the anchor must remain the
   figure actually reported.
3. **Two flat weeks are one generation, not a turning point.** The median declines only 4 %/week; a real
   turn is represented by a 15 %-probability regime in the lower tail rather than being written into the
   median. Symmetrically, renewed growth to ~790 cases/week by 30 August sits at the 95th percentile.
4. **Deaths are modelled off cases, not independently.** If case *ascertainment* improves faster than case
   *incidence* falls (very plausible given 25 % positivity in Ituri), reported cases rise while reported
   deaths do not, and the implied CFR would fall below my band's centre. The [0.40, 0.56] guard rail keeps
   this from producing incoherent paths but cannot rule the scenario out.
5. **Confirmed-only basis understates the true burden.** Suspected cases run at 227–374 per report and
   `national_cumulative_suspected_deaths` stops at 2026-07-11 (91), so probable deaths cannot be tracked
   at all. Nothing here is a forecast of true infections.
6. **Data too thin for a defensible separate forecast — reported as part of the DRC national total only:**
   - **Tshopo** (7 cases, 5 deaths, last case 29 July, no deck for 2 August, provincial surveillance and
     laboratory data diverging with a 3 August harmonisation deadline) — a provincial forecast would be
     noise. Its urban risk (Kisangani, 1.6 m) is real but unquantifiable from this data.
   - **Haut-Uélé** (61 cases, 34 deaths, cumulative revised 7 → 14 → 22 → 16 → 38 → 53 → 57 → 60 → 61 and
     deaths 30 → 34 by retrospective harmonisation; 1 of 13 laboratories operational) — its numbers are
     a reporting artifact as much as an epidemiological signal.
   - **South Kivu** (3 cases, closed; INSP's own day-count for the silent interval is internally
     inconsistent, 52 vs 51 vs 53 vs 65 days).
   - **Under-ascertainment multipliers** are deliberately *not* applied. This forecast is of reported
     counts, and a separate repository forecast covers under-reporting.
7. **Uganda's hazard is weakly identified** (0 events in the recent 6 weeks). The lognormal on the hazard
   is an honest statement of that; the resulting bands are correspondingly modest but non-degenerate.
8. **Missing sitrep days** (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29) were handled by
   linear interpolation of the cumulative for the weekly aggregation, and only 2026-06-28 falls inside
   the fitting window used for the growth read.
9. **Data-quality note not used in the forecast:** the column
   `national_suspected_cases_under_investigation` in `DRC_numerical_data_daily.csv` carries 13 988
   (1 Aug) and 14 466 (2 Aug), which are exactly the *contacts seen* figures in `npi_summary.json` for
   those days. The column is mislabelled and is not a suspected-case count; it was not used.

---

## 7. What changed since the 2026-07-28 run, and why

**Scoring the prior +1 (horizon 2026-08-02) against outturn:**

| series | prior median | prior 50 % | prior 90 % | actual | verdict |
|---|---|---|---|---|---|
| DRC cases cumulative | 3 982 | 3 888–4 092 | 3 773–4 292 | **3 802** | inside 90 %, below 50 % |
| DRC deaths cumulative | 1 781 | 1 718–1 859 | 1 645–2 001 | **1 707** | inside 90 %, below 50 % |
| DRC cases new (8 d) | 782 | 688–892 | 573–1 092 | **602** | inside 90 %, below 50 % |
| DRC deaths new (8 d) | 376 | 313–454 | 240–596 | **302** | inside 90 %, below 50 % |
| Uganda (all 4) | 0 / 20 / 0 / 2 | — | — | 0 / 20 / 0 / 2 | inside 50 % |

The prior run was **calibrated but biased high on DRC by ~25–30 %**: all four DRC series landed between
the 5th and 25th percentiles. Three substantive updates:

1. **Dropped the "completeness uplift".** The prior treated the 22 July harmonisation as a permanent
   ×1.146–1.214 step-up in reporting completeness and therefore put the current level at **616
   cases/week** at 2026-07-23. Two subsequent weeks at 567 and 540 — plus WHO sitrep 11's explicit
   statement that 272 of 839 cases were retrospective reconciliation — show the uplift did not happen.
   This alone accounts for most of the over-prediction. My level for +1 is **520**, against the prior's
   implied ~700–780.
2. **Reversed the sign of the trend.** The prior extrapolated 1.090 → 1.067 → 1.046 → 1.027 weekly growth
   with "ten consecutive weeks of monotone growth" and "no turning point imposed". Since then the ratio
   has printed **0.952** and Ituri's daily confirmations have fallen 87 → 39. I now carry **0.960/week**
   (R_eff ≈ 0.91 against the prior's implied ≈1.27). I still do not impose a turning point — the median
   is a plateau tilting down, not a decline — but the direction of the tilt has flipped.
3. **Uganda re-framed from "silent, countdown running" to "declared over on 2026-07-28".** The rows are
   now explicitly a re-introduction forecast; the cumulative upper bound tightens slightly
   (26 → 24 at +4) because the within-country chain is closed (0 contacts, 0 admissions, follow-up
   complete) while the DRC border-corridor hazard persists.

Also refined: the incident-CFR operator now uses an explicit 0.6/0.4 same-week/lagged weighting justified
by the 9.3-day onset-to-death interval and the community-death share, with ψ lowered 0.48 → 0.505 on the
newer weekly data (the prior's 0.48 sat below the four most recent realised values of 0.539/0.522/0.500);
and interval widening per step was increased (0.085 → 0.135 innovation sd) after a week in which the
week-over-week ratio moved by 28 percentage points.

---

## 8. Self-check (run programmatically at the end of the script — **PASS**)

| Check | Result |
|---|---|
| header matches the specified 13 columns | PASS |
| `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows | PASS |
| all values ≥ 0 and integer | PASS |
| 50 % and 90 % widths non-decreasing in horizon | PASS (DRC cases new 90 %: 390→447→494→533; cum: 390→704→1 051→1 435. Uganda new-cases 90 % width is constant at 1 by integer granularity — see §4) |
| cumulative ≥ anchor on every quantile | PASS |
| cumulative median = anchor + running sum of weekly-new medians | PASS (DRC cases 3 802+534=4 336, +507=4 843, +482=5 325, +459=5 784; deaths 1 707+276=1 983, +265=2 248, +253=2 501, +241=2 742) |
| implied cumulative CFR in a data-supported band | PASS (DRC 45.7–47.4 % against an anchor of 44.9 % and realised weekly ψ of 0.50–0.58; Uganda 10.0 %) |
| 16 rows per country, no duplicate country×metric×type×horizon | PASS |
| horizon_date is a Sunday on/after forecast_date; days_from_anchor = horizon_date − anchor_date | PASS |
| every figure traces to an in-repo file or a cited URL | PASS |

**Scope.** This forecasts **reported confirmed counts only**. It is not a forecast of curve-shape change
(turning point), of geographic spillover to new provinces or countries, or of under-ascertainment — those
are separate repository products.
