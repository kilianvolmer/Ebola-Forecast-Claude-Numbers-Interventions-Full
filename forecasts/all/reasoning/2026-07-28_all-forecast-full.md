# Combined forecast set — 2026 Bundibugyo virus disease outbreak (DR Congo + Uganda)

**forecast_date:** 2026-07-28 · **anchor_date:** 2026-07-25 · **current_week_ending:** 2026-07-26
**Reporting basis:** REPORTED **confirmed** cases and REPORTED **confirmed** deaths (national cumulative), per country, kept separate throughout. Suspected/probable counts are used only as surveillance-quality signals, never as the forecast target.

Produced in one pass by `forecasts/all/scripts/all_forecast_2026-07-28.py` (seed 20260728, 200 000 Monte-Carlo draws). Re-running the script reproduces every figure in the five CSVs.

---

## 1. Sources

### 1.1 In-repository outbreak data (the only source of outbreak figures)

| File | Used for | Latest record |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases/deaths, daily | 2026-07-25 → **3 200 cases / 1 405 deaths** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the DRC series | INSP SitRep n°72, 25-07-2026 (`https://insp.cd/sitrep-n072-mvb_25-07-2026/`), mirrored via `INRB-UMIE/BDBV2026-Data` |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative cases, deaths, contacts, testing, travellers | dashboard as of 2026-07-21 → **20 cases / 2 deaths**, 18 recoveries, 2 482 tested, 0 contacts under follow-up |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily case series | last new case 2026-06-21; zero every day 2026-06-22 → 2026-07-21 |
| `data/context-summaries/context_summary.json` | 160 narrative records; newest report date **2026-07-26** | growth rate, CFR trend, community-death share, contact-tracing gaps, testing/positivity, security, capacity |
| `data/spread-summaries/spread_summary.json` | 59 geography records; newest **2026-07-26** | affected-zone list, per-zone last-confirmed dates, the 22 July harmonisation, Uganda 42-day countdown, France/Germany exported cases |
| `data/npi-summaries/npi_summary.json` | 126 records; newest **2026-07-26** | contact follow-up, alerts, burials, IPC, points of entry, laboratory decentralisation |
| `data/pharma-summaries/pharma_summary.json` | 46 records; newest **2026-07-26** | treatment capacity, PARTNERS and EBO-PEP trials — **no licensed BDBV vaccine or therapeutic** |

No prior `*_all-forecast-full.md` exists in this repository — this is the first combined run, so there was no prior to update or copy.

### 1.2 External sources — **method and parameters only** (no outbreak figures taken from the web)

| Source | Used for |
|---|---|
| WHO Ebola Response Team, *NEJM* 2014;371:1481 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 | EVD serial interval / generation time 15.3 d (SD 9.3), incubation 11.4 d, ~95 % onset within 21 d → sets the lag at which an imported case can produce a *detected* onward generation, and the death-vs-case lag structure |
| MacNeil et al., *Clinical manifestations … Bundibugyo, Uganda 2007-2008* — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3532309/ | historical BDBV CFR: 2007-08 Uganda 149 cases / 42 deaths ≈ 36 %; 2012 DRC Orientale 38 lab-confirmed / 13 deaths ≈ 34 %; overall band 25-40 % → the "expected CFR" leg of the underreporting triangulation |
| RECON, *Ebola simulation part 1: early outbreak assessment* — https://www.reconlearn.org/post/simulated-evd-early.html; *Methods for short-term projections* — https://www.reconlearn.org/post/projections.html | log-linear growth-rate fit on daily incidence + negative-binomial short-term projection idiom |
| Ebola forecasting in North Kivu, *PLOS NTD* 2019 — https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512 | negative-binomial autoregressive short-term EVD projection at 1/2/4/8-week horizons; validation that skill is concentrated at 1-4 weeks |
| CDC MMWR Suppl 2014;63(3) *Estimating the future number of cases in the Ebola epidemic* — https://www.cdc.gov/mmwr/preview/mmwrhtml/su6303a1.htm | the ~2.5× underreporting correction factor (reporting rate ≈ 0.40) as the pessimistic reference point for a collapsing EVD response |
| Gignoux et al., *Use of capture-recapture to estimate underreporting of EVD, Montserrado County, Liberia* — https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/ | multi-source triangulation framing for ascertainment estimation |
| Höhle & an der Heiden, *Bayesian nowcasting … STEC O104:H4*, Biometrics 2014 — https://staff.math.su.se/hoehle/pubs/hoehle_anderheiden2014-preprint.pdf | occurred-but-not-yet-reported / right-truncation framing and the size of delay-distribution uncertainty used for the late-reporting intervals |
| Nkoy et al., *Estimating risk of introduction of EVD from DRC to Tanzania* — https://www.mdpi.com/2673-3986/3/1/7 | qualitative importation-risk framework (land border the dominant pathway; proximity × movement volume × preparedness) used to structure the neighbour hazards |

Web search was used only for the above; **all outbreak numbers trace to the repository files in §1.1.** Search results describing the *current* outbreak (news, preprints, modelling papers with 2026 case counts) were deliberately not used as data.

---

## 2. Shared frame (derived once, used by all five deliverables)

| Item | Value | Justification |
|---|---|---|
| `forecast_date` | **2026-07-28** | run context |
| Affected countries | **DRC, Uganda** | DRC active (last confirmed case 2026-07-25, 47 of 48 affected health zones in active transmission). Uganda *silent but not closed*: last confirmed case 2026-06-21, last patient discharged 2026-07-16, 42-day countdown running to 2026-08-27 — a contained-but-not-closed chain, so it counts. **France and Germany excluded**: single imported/medevacked cases, recovered, no secondary transmission (France discharged 2026-07-04, all five flight contacts cleared by 2026-07-19). |
| `anchor_date` | **2026-07-25** (shared by both countries) | DRC has a same-day INSP figure. Uganda's dashboard is as of 2026-07-21 (20/2); the spread summary and Africa CDC's 21 July brief record Uganda **unchanged with no new confirmed case**, and the case series is zero every day since 21 June, so 20/2 is carried forward to 2026-07-25 without invention. Using one shared anchor keeps `anchor_date` identical across all five CSVs, as required. |
| DRC anchor | **3 200 confirmed cases / 1 405 confirmed deaths** (crude CFR 43.9 %) | `DRC_numerical_data_daily.csv`, 2026-07-25 |
| Uganda anchor | **20 confirmed cases / 2 confirmed deaths** (crude CFR 10.0 %) | Uganda snapshot CSV, carried to the shared anchor date |
| Reporting week | **ends Sunday** — verified: WHO's weekly data-as-of dates 2026-07-12, 2026-07-19, 2026-07-26 are all Sundays | |
| Horizons | `+1` 2026-08-02 (**8** d from anchor), `+2` 2026-08-09 (**15**), `+3` 2026-08-16 (**22**), `+4` 2026-08-23 (**29**) | next four week-endings on/after the forecast date. `+0` = anchor_date, so cumulative = anchor + running sum of weekly-new. The `+1` "new" increment therefore spans **8** days (26 Jul – 2 Aug); `+2..+4` span 7 days each. |
| `current_week_ending` | **2026-07-26** | most recent reporting week; the repo series stops at 2026-07-25, so this cohort is right-truncated by construction |
| Neighbour set (9) | Republic of the Congo, Central African Republic, South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya | DRC + Uganda land-border countries minus the affected set |

### 2.1 The 22 July data-harmonisation artifact (used by every deliverable)

INSP integrated the harmonised Ituri and North Kivu provincial databases on 2026-07-22: cumulative confirmed cases jumped **2 536 → 2 905 (+369)** and deaths **1 033 → 1 269 (+236)** in one day, while the genuine 24-hour notification was **97 cases / 62 deaths**. INSP footnotes explicitly that the jump "results mainly from the integration of the harmonised provincial databases and does not reflect only the notifications of the last 24 hours" (`spread_summary.json`, DRC record; `context_summary.json`, surveillance_data_quality/DRC).

**Excess = 272 cases and 174 deaths of retrospective backlog** (marginal CFR of the backlog 64 %). This is removed from the incidence series before any growth-rate fit, retained in the anchor (it is genuinely reported), and re-used as (i) the empirical size of a "consolidation lump" in the numbers upper tail, (ii) direct evidence for the recoverable-delay component of late reporting, and (iii) a warning that reported jumps are not automatically regime changes.

### 2.2 Current growth (the single number all five deliverables lean on)

Weekly reported confirmed cases (week ending Sunday, from the cumulative series; 2026-06-28 interpolated between 06-27 and 06-29):

| w/e | 06-14 | 06-21 | 06-28 | 07-05 | 07-12 | 07-19 | 20-25 Jul (6 d, harmonisation-adjusted) |
|---|---|---|---|---|---|---|---|
| new cases | 258 | 240 | 256 | 320 | 339 | 460 | 505 → **84.2/day** |
| new deaths | 91 | 75 | 112 | 142 | 198 | 248 | 264 → **44.0/day** |

Daily organic notifications 20–25 July: 50, 63, **97**, 68, 102, 125. Mean daily rate 48.4 → 65.7 → 84.2 over the last three weeks.

Log-linear fits (least squares on log daily incidence, harmonisation-adjusted):

| window | r (per day) | s.e. | weekly ratio | doubling time |
|---|---|---|---|---|
| 14 d | 0.0610 | 0.0141 | ×1.53 | 11.4 d |
| 21 d | 0.0350 | 0.0101 | ×1.28 | 19.8 d |
| **28 d** | **0.0334** | 0.0071 | **×1.26** | 20.8 d |
| 35 d | 0.0270 | 0.0050 | ×1.21 | 25.7 d |
| 42 d | 0.0260 | 0.0037 | ×1.20 | 26.7 d |

WHO's own log-linear fit as of 2026-07-12 gave **2.3 %/day (95 % CI 2.0-2.5 %)** (`context_summary.json`, risk_assessment/DRC). The 14-day fit is inflated by 24-25 July, which INSP warns against over-reading. **Adopted: r₀ ~ N(0.0310, 0.0095) truncated to [0.004, 0.062]** — i.e. a central weekly growth of **×1.24**, between WHO's mid-July estimate and the 28-day fit, with an interval covering both. **λ₀ (reported cases/day at the anchor) ~ lognormal(median 90, log-sd 0.13)** — between the 6-day mean (84.2), the 28-day fit's anchor value (85.7) and the 14-day fit's (101).

### 2.3 Qualitative frame — what pushes each way

**Toward continued/faster growth**
- INSP, every report 21-26 July: "sustained transmission phase with a high level of viral circulation"; epidemic curve sustained across weeks 25-30; Ituri = 88.6-89.3 % of cumulative cases. WHO 19 July: "the outbreak continues to intensify despite the ongoing scale-up".
- Geographic expansion: 48 of 140 health zones affected (47 in active transmission), five provinces. New foci in Haut-Uele (Isiro, Wamba, Pawa, Boma Mangbetu, Rungu from 23 July) and Tshopo (Kisangani — a major urban/river hub); Mahagi and Adja newly affected in Ituri; Nizi one of the fastest-growing foci.
- Transmission outside known chains: only **15-20 %** of cases linked to a registered contact (INSP); WHO 32.4 % detected through contact follow-up; 0 % of the 27 cases on 12 July were listed contacts.
- Contact follow-up **falling**: national 82.0 % (20 Jul) → 74.5 % (22 Jul) → 77.8 % (25 Jul) against a 95 % target; Ituri 72.1-75.6 %; Haut-Uele 52-65 %; >1 400 contacts unreached in Ituri in one WHO reporting period; 8-10 Ituri/North-Kivu health zones missing from the denominator on 24-25 July.
- Operational failure modes ongoing: provider strike in Bunia and Rwampara unresolved (INSP's 2nd-ranked challenge, 21-26 July); insecurity (CODECO, ADF) targeting burial teams (1st-ranked challenge); arson at Kitatumba (6 Jul) and Nia-Nia (14-15 Jul) treatment centres; 2-7 patients absconding per day in Ituri; North Kivu treatment occupancy 121-129 %.
- **No pharmaceutical brake.** Only the PARTNERS trial (MBP134 + remdesivir) and EBO-PEP (obeldesivir PEP) are running; no BDBV vaccine is deployed. Per specification and evidence, **no pharmaceutical-driven decline is assumed.**
- Enormous mobility: 155 936-180 494 travellers/day through points of entry and control on 20-25 July.

**Toward deceleration**
- Capacity scale-up: ~750 beds (12 Jul) → ~841 across 22 facilities (19 Jul) → Rwampara's 100 beds operational 25 July; 16 diagnostic laboratories operational, decentralisation ~60 % complete, North Kivu backlog cleared; new labs at Logo (20 Jul) and Kasenyi/Tchomia (23-24 Jul).
- IPC/decontamination improving sharply at the very end of the period: Ituri household decontamination within 48 h 16 % (22 Jul) → 74 % (24 Jul) → 97 % (25 Jul); IPC rings around cases 8 (21 Jul) → 53 (25 Jul); alert-investigation coverage recovering to 85.1 % nationally (25 Jul).
- Political surge: new national Incident Manager (Prof. Ahuka) in Bunia 22 July; Prime Minister to Tshopo/Ituri 23 July; 10 vehicles handed over; DRC Minister received by the President of Uganda 22 July.
- **A hard reported-case ceiling.** Ituri apparent positivity 32.9-51.3 % on 20-25 July on only ~130-224 samples/day (WHO: 37.9-63.3 %) against 3.0-12.5 % in North Kivu. Reported incidence cannot grow far beyond testing throughput; this both damps the *reported* upper tail and worsens *underreporting*.

---

## 3. Deliverable-by-deliverable reasoning

### 3.1 Numbers — `forecasts/all/numbers/2026-07-28_full.csv` (16 rows/country)

**Model.** Latent daily reported incidence λ(t) = λ₀ · exp(∫₀ᵗ r(s) ds) with r(s) = r∞ + (r₀ − r∞)·e^(−s/τ), soft-capped at testing throughput by λ = raw/(1 + (raw/cap)³)^(1/3), cap ~ lognormal(median 300/day, log-sd 0.28). Four scenarios, drawn per Monte-Carlo path:

| scenario | weight | τ (median) | r∞ | epidemiological content |
|---|---|---|---|---|
| sustained | 0.35 | 55 d | 0.0195 | present regime carries on, slow damping |
| deceleration | 0.33 | 14 d | 0.0000 | response scale-up + testing ceiling flatten growth |
| peak_decline | 0.15 | 10 d | −0.0300 | incidence turns over within the window |
| reacceleration | 0.17 | 16 d | 0.0620 | Haut-Uele / Tshopo / Mahagi / Nizi foci ignite |

Observation layer: negative binomial (k = 26 cases, 20 deaths) on the weekly latent totals, plus a **consolidation lump** with probability 0.20 per horizon week adding 3-11 % of the running cumulative (calibrated directly on the 22 July event, which added 272/3 200 ≈ 8.5 %; Haut-Uele added a further case on 25 July).

**Deaths.** deaths(+k) = CFR_marg · (1 − 0.012k) · [0.60·cases(+k) + 0.40·cases(+k−1)], with **CFR_marg ~ N(0.478, 0.060) truncated [0.32, 0.62]**. The half-week lag is short *because* 59-68 % of confirmed deaths are community deaths detected post-mortem (WHO: 400 of 673 confirmed deaths between 24 June and 19 July occurred outside treatment centres; 65.4 % in the week 13-19 July), so a large share of deaths are confirmed simultaneously with the case. Realised weekly deaths/cases: 0.44, 0.58, 0.54, 0.52. The centre is set slightly *below* the realised marginal to reflect the bed/lab/free-care expansion of the last week; the small −1.2 %/horizon drift encodes improving ascertainment of living cases.

**Central path arithmetic (DRC, medians).**
- Anchor 3 200 cases. +1 new **831** over 8 days = 727/7 d, i.e. ×1.23 on the ~590 organic cases of the week ending 26 July → cumulative **4 031**.
- +2 new **862** (+18 % on the +1 weekly rate) → cumulative **4 893**; +3 new **979** (+13 %) → **5 872**; +4 new **1 089** (+11 %) → **6 961**. Damping is visible in the decelerating weekly increments.
- Deaths: 363 / 398 / 432 / 479 → cumulative 1 768 / 2 166 / 2 598 / 3 077.
- **Implied cumulative CFR: 43.9 % (anchor) → 43.9 → 44.3 → 44.2 → 44.2 %** — a gentle continuation of the observed rise (WHO: 32.1 % on 5 Jul → 36.6 % on 12 Jul → 39.9 % on 19 Jul; INSP 43.9 % on 25 Jul), flattening because treatment capacity and lab decentralisation are catching up. Well inside the marginal-CFR band.
- Cumulative medians are set **exactly** to anchor + running sum of the weekly-new medians (the Monte-Carlo median of a sum is not the sum of medians; the correction was ≤1.1 %). Intervals remain the sampled quantiles.

**Uganda.** Weekly hazard of ≥1 new confirmed case **0.095** (an 8-day first interval gives 0.108), cluster size distribution {1:0.55, 2:0.22, 3:0.12, 5:0.08, 9:0.03}, per-case CFR 0.22. Medians are 0 new / 20 cumulative cases / 2 cumulative deaths at every horizon, but upper bounds are **not** collapsed: hi90 = 1 new case at each horizon and cumulative cases reach 21/22/23/24 at +1…+4. Cumulative P(≥1 new confirmed case) = **0.107 / 0.193 / 0.270 / 0.338**. Rationale: five weeks with zero cases and all 836 contacts cleared, against active transmission in the Uganda-border Ituri health zones Mahagi (last case 25 Jul), Tchomia (23 Jul), Logo (23 Jul), Ariwara (20 Jul), Aru (17 Jul), 150 000+ daily border movements, and WHO's own 12/19 July assessment that Uganda "remains at high risk of re-introduction". Uganda's realised importation history — index case (Hoima→Kampala, admitted 11 May), a second Bunia patient, a Congolese health worker, and a truck driver on the DRC-Uganda route (onset 15 June, isolated 20 June) — is roughly one importation event per 2-4 weeks during May-June at a much smaller DRC epidemic; the five-week gap since is attributed to intensified screening and Bwera/Arua mobile labs, so the hazard is set well below the May-June realised rate but clearly above zero.

**Artifacts explicitly handled:** the 22 July harmonisation (removed from the fit, retained in the anchor, re-injected as a tail mechanism); the missing 16 July record and five other gaps (increments spread evenly); the 6-of-7-day truncation of the week ending 26 July (feeds 3.5, and widens the +1 interval).

### 3.2 Turning points — `forecasts/all/turning_points/2026-07-28_full.csv` (40 rows/country)

Classification is done **on the latent path of the same 200 000 draws** used for §3.1 — that is the mechanism that makes the two deliverables consistent by construction, not by adjustment afterwards. Reporting noise and consolidation lumps are deliberately excluded so that reporting artifacts are not mistaken for turns.

Per draw, `ḡ_k = (λ(horizon_date)/λ(anchor))^(7/days_from_anchor)` — the average weekly growth implied by the **net endpoint change**, exactly as specified (endpoint, not the extreme touched; an up-then-down path whose endpoint is back at today's level scores as plateau). `g_now = exp(7·r₀)` is the draw's own current weekly growth.

- `peak_decline` : ḡ < 0.97 (net level below today's, i.e. the epidemic peaked and is on a sustained way down)
- `plateau` : 0.97 ≤ ḡ < 1.06 (net near-zero change)
- `reacceleration` : level up **and** ḡ > 1.04 · g_now (growing materially faster than the present regime)
- `continued_trend` : otherwise (the growth regime persists)

For deaths the same classification is applied to the lagged death intensity 0.6·λ(t) + 0.4·λ(t−7), which is smoother and lags cases — so a death-side regime change is automatically ≤ the case-side one; the constraint is also asserted explicitly in validation.

**DRC (probabilities, 2 dp):**

| horizon | continued | reaccel | plateau | peak_decline | any_change |
|---|---|---|---|---|---|
| +1 cases | 0.85 | 0.07 | 0.06 | 0.02 | **0.15** |
| +2 cases | 0.75 | 0.10 | 0.11 | 0.04 | **0.25** |
| +3 cases | 0.71 | 0.09 | 0.12 | 0.08 | **0.29** |
| +4 cases | 0.68 | 0.08 | 0.13 | 0.11 | **0.32** |
| +1 deaths | 0.94 | 0.02 | 0.02 | 0.02 | **0.06** |
| +2 deaths | 0.87 | 0.06 | 0.05 | 0.02 | **0.13** |
| +3 deaths | 0.79 | 0.08 | 0.11 | 0.02 | **0.21** |
| +4 deaths | 0.75 | 0.07 | 0.12 | 0.06 | **0.25** |

Reading: with reported incidence rising ~23 %/week, no vaccine, only 15-20 % of cases arising inside known chains, and contact follow-up *deteriorating* in Ituri, continued growth is comfortably the modal regime at every horizon. For the level on 23 August to be back at or below today's, the epidemic must peak by roughly 8-14 August — possible given the sharp late-July improvement in decontamination, IPC rings and leadership, plus the testing ceiling, but not likely: plateau 0.13 and peak_decline 0.11 at +4. Reacceleration peaks at +2 (0.10) and eases at +3/+4 (0.09, 0.08) because the testing ceiling caps *reported* incidence and most damped paths have overtaken the accelerating ones by then — non-monotone, which the point-in-time definition permits.

**Uganda** (zero baseline). `continued_trend` = silence persists; `reacceleration` = non-zero incidence at the endpoint week; `plateau` = a transient importation that has resolved by the endpoint (the spec's own "up-then-down → plateau" rule); `peak_decline` held at the 0.02 interior floor since a genuine peak-then-sustained-decline is not constructible from zero. Case-side `any_substantial_change` = 0.14 / 0.21 / 0.28 / 0.35, matching P(≥1 new confirmed case) = 0.107 / 0.193 / 0.270 / 0.338 from §3.1 up to the interior-value floors. Death-side is strictly damped (0.08 / 0.11 / 0.14 / 0.17) because a death additionally requires a fatal outcome.

### 3.3 Spillover — `forecasts/all/spread/2026-07-28_full.csv` (8 rows/neighbour + 8 ANY)

`source_countries = DRC;Uganda`. Cumulative probabilities over the four-week window, non-decreasing by construction: p_i(+k) = 1 − (1 − p_i(+4))^{F_k}, where F_k = 0.219 / 0.454 / 0.714 / 1.000 is the cumulative share of hazard exposure, weighted by interval length × projected DRC incidence in that interval (1.30, 1.40, 1.55, 1.70) — so the hazard rises through the window exactly because §3.1's median path rises. `local_transmission(+k) = imported(+k) · c_i · τ_k` with τ = 0.22 / 0.44 / 0.60 / 0.72 encoding the time an imported case needs to produce a *detected* onward generation given a ~15.3-day serial interval; c_i is the country's conditional onward-transmission factor.

| neighbour | p(imported, +4) | c_i | p(local, +4) | evidence |
|---|---|---|---|---|
| **South Sudan** | **0.170** | 0.38 | 0.047 | Directly borders the Ituri tri-border area. Aru, Ariwara and Mahagi are all in active transmission (last cases 17, 20, 25 July). WHO 12 July: Ariwara "represents a further northward expansion of the outbreak towards the borders with South Sudan and Uganda". INSP repeats in every report 21-26 July that "cross-border exchanges with Uganda and South Sudan continue to favour transmission". Haut-Uele's expansion moves further north. Weak detection (only 9 of 33 Haut-Uele points of entry operational on 17 July; alert investigation 8.9-11.5 % on 24-25 July) both raises importation risk and delays confirmation. Priority-1B WHO country; readiness assessment repeated and improved (19 July). |
| **Rwanda** | 0.085 | 0.22 | 0.014 | Borders North Kivu at Goma/Gisenyi, one of Africa's busiest crossings; Goma health zone had a case (episode ended 25 May) and Nyiragongo/Karisimbi/Rwanguba are under door-to-door surveillance. Active North Kivu transmission (Butembo, Katwa, Beni, Musienene, Kyondo, Oicha) sits 200-350 km north along a heavily used corridor. Strong national preparedness offsets the high volume. |
| **Burundi** | 0.042 | 0.26 | 0.008 | Borders South Kivu (Uvira). South Kivu transmission has **ended** (Miti-Murhesa at day 60 without a case on 25 July, contacts closed), which sharply reduces the proximate hazard; residual risk is the Bukavu-Uvira-Bujumbura corridor. WHO regional preparedness deployment ongoing (19 July). |
| **Central African Republic** | 0.038 | 0.36 | 0.010 | Not yet adjacent to an affected zone, but the Haut-Uele extension (Isiro, Wamba, Pawa, Boma Mangbetu, Rungu) moves the front north-west toward Bas-Uele/Nord-Ubangi. Weak health system → high conditional onward-transmission factor. WHO deployment ongoing. |
| **Kenya** | 0.036 | 0.18 | 0.005 | No land border with an affected province; exposure is via Uganda and the Nairobi air hub. WHO assessed designated isolation units and finalised SOPs in Kenya (12 July). Strong detection → lowest conditional factor. |
| **Republic of the Congo** | 0.028 | 0.28 | 0.006 | Riverine route: Tshopo/Kisangani is "a major transport hub connecting north-eastern DRC with other parts of the country" (WHO 12 July) and feeds the Congo River corridor to Kinshasa/Brazzaville. Tshopo had 11 consecutive days with no new confirmed case on 25 July, which lowers, but does not remove, the hazard. |
| **Tanzania** | 0.022 | 0.20 | 0.003 | Lake Tanganyika (Kigoma) and the Uganda border; far from active zones. Completed a repeat readiness assessment with significant improvement (WHO 19 July). |
| **Zambia** | 0.010 | 0.22 | 0.002 | Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | 0.008 | 0.24 | 0.001 | Borders Kongo Central/Kwango, farthest from the outbreak. Completed a repeat readiness assessment (19 July). |
| **ANY_NEIGHBOUR** | **0.370** | — | **0.091** | 1 − ∏(1 − pᵢ) |

Bounds hold at every horizon: at +4, max pᵢ = 0.170 ≤ ANY = 0.370 ≤ Σpᵢ = 0.439. ANY(imported) = 0.096 / 0.189 / 0.281 / 0.370; ANY(local) = 0.007 / 0.027 / 0.056 / 0.091.

**Calibration check.** In the ~11 weeks since confirmation the outbreak has reached Uganda (repeatedly), France and Germany, but **none** of these nine neighbours — 0 events in ~99 country-weeks. An empirical-Bayes rate under that lower intensity is ≈0.005 per country-week; scaling ~3× for the current epidemic size and the newly active border zones gives ≈0.015, i.e. ~0.54 expected events over 9 countries × 4 weeks → P(any) ≈ 0.42, bracketing the 0.370 adopted here. Uganda's much higher realised importation rate is treated as **not** transferable to the others: those importations rode a specific Bunia→Hoima/Kampala medical-referral corridor that has no South Sudanese or Rwandan analogue. Preparedness modifiers are evidence-based where the repository documents them (South Sudan tabletop exercise 13 June and repeat readiness assessment; Kenya isolation-unit assessment; Angola/Tanzania repeat assessments; regional average readiness score 58 % with 30 of 47 Member States updated) and a **structural prior** otherwise.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-07-28_full.csv` (6 rows/country)

One reporting-rate distribution per country × metric, carried through the same quantiles into `underreporting_rate = 1 − r` and `underreporting_factor = 1/r`.

**Signals triangulated for DRC:**
1. **Observed vs expected CFR.** Crude CFR among confirmed = 1 405/3 200 = **43.9 %** (marginal ~0.52 in recent weeks). Historical BDBV CFR is 25-40 % (2007 Uganda 36 %; 2012 DRC 34 % lab-confirmed). With deaths ascertained better than cases, reporting_rate(cases)/reporting_rate(deaths) ≈ CFR_true/CFR_obs. The adopted pair 0.570/0.640 implies **CFR_true ≈ 43.9 % × 0.570/0.640 = 39.1 %** — at the top of the historical band, which is exactly what six weeks of undetected transmission before confirmation, ~60 % community deaths and saturated treatment centres would produce.
2. **Community-death share and unswabbed bodies.** 59-68 % of confirmed deaths occur outside treatment centres. Swabbing of death alerts in Ituri is incomplete: 43 of 75 (22 Jul), 49 of 89 (23 Jul), 40 of 65 (25 Jul) — ~40-45 % of death alerts unswabbed, with repeated named refusals (Mandima, Aru, Bambu, Rwampara, Nyankunde, Nizi; Butembo/Oicha/Beni in North Kivu). INSP's own first-ranked challenge lists "under-estimation of cases" as the stated impact. This bounds death ascertainment below ~0.8.
3. **Contact-follow-up gaps.** Only 15-20 % of cases attach to a registered contact; WHO 32.4 % detected through follow-up; national follow-up 74-78 % vs a 95 % target; >1 400 Ituri contacts unreached; 8-10 health zones absent from the denominator on 24-25 July.
4. **Testing / lab constraint.** Ituri apparent positivity 32.9-51.3 % (WHO 37.9-63.3 %) on ~130-224 samples/day — far above any level consistent with adequate testing — against 3.0-12.5 % in North Kivu. Long confirmation delays persist at Butembo and Mambasa.
5. **Care-seeking and access barriers.** 2-7 absconding patients/day in Ituri; refusals of isolation and sampling at points of control; private facilities and traditional practitioners weakly integrated (a body released by a private facility before its positive result); insecurity (CODECO/ADF) and displacement; provider strike; North Kivu occupancy 121-129 %, Bambu transit centre 316 %.

**Adopted (reporting_rate):** DRC cases **0.570** (50 % 0.500-0.640; 90 % 0.410-0.730) → factor **1.75** (1.37-2.44); DRC deaths **0.640** (0.570-0.710; 0.470-0.800) → factor **1.56**. The lower bound sits near the CDC 2014 West Africa reference (~0.40) and the upper bound near "most cases found"; neither extreme is excluded.

**Uganda.** The specification requires reporting_rate(Uganda) ≤ reporting_rate(DRC), and it is honoured at **every** quantile: cases **0.540** (0.450-0.620; 0.300-0.720), deaths **0.600** (0.500-0.690; 0.340-0.790). The substantive argument is the small-denominator, blind-spot one: Uganda's cumulative true burden includes any unrecognised importation into the thinner-surveillance western/north-western border districts, and with only 20 confirmed cases a single missed 5-case chain moves the ascertainment fraction from 1.00 to ~0.80 and two such chains to ~0.67; five weeks of zero detections against 150 000+ daily border movements and newly active DRC border zones is itself mildly surprising. **Countervailing evidence is recorded here for transparency:** Uganda tested 2 482 people for 20 confirmed cases (0.8 % positivity), all 836 listed contacts completed 21-day follow-up, two mobile border laboratories at Bwera and Arua remained operational, and the Uganda CFR of 10 % is *far below* the BDBV historical band — all of which point to *good* ascertainment among detected clusters and would, on the CFR argument alone, put Uganda above DRC. The ordering is therefore imposed by specification, with intervals widened to ±0.21 at 90 % (vs ±0.16 for DRC) to carry that unresolved tension honestly.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-07-28_full.csv` (18 rows/country)

Cohort: the week ending **2026-07-26**. Fractions are of that week's *true* cases/deaths, so `unreported_this_week` = permanent undercount + recoverable delay, and the backfill over +1…+4 recovers only the second part.

**Construction (DRC cases).** Of the week's eventual reports, the repo series currently holds 6 of 7 days (0.857) and, within those days, notification/lab consolidation is ~0.90 complete → φ ≈ 0.77. With eventual reporting at 0.570 of truth, currently reported = 0.77 × 0.570 = 0.439 of truth → **unreported_this_week = 0.560**. Recoverable = 0.570 − 0.439 = **0.121**, spread with a fast-decaying delay shape 0.070 / 0.030 / 0.014 / 0.007. Residual: 0.490 / 0.460 / 0.446 / **0.439**, which lands on the permanent undercount 1 − 0.570 = 0.430 from above. Identity check: 0.560 − (0.070+0.030+0.014+0.007) = 0.439 ✓.

**DRC deaths.** Lower permanent undercount (1 − 0.640 = 0.360) but a *larger recoverable* share (0.144 vs 0.121), because death confirmation depends on post-mortem swab plus laboratory turnaround and on the provincial→national consolidation that produced the 22 July lump (174 of the 236 death increment that day was backlog). `unreported_this_week` 0.510 → residuals 0.425 / 0.390 / 0.374 / **0.366**.

**Uganda.** With effectively zero incidence in the cohort week, the quantity is dominated by "would a chain that started this week be recognised, and how fast?". Detection would come from a severe case presenting rather than from active case-finding on an unknown chain, so backfill is slower and flatter (0.038 / 0.028 / 0.018 / 0.010 for cases) and the intervals are far wider (90 % 0.230-0.850). Residuals reach 0.466 (cases) and 0.405 (deaths).

Delay-shape uncertainty is carried as multiplicative factors on each incremental fraction (50 %: ×0.62-1.45; 90 %: ×0.32-2.30), consistent with the large delay-distribution uncertainty documented in the nowcasting literature; residual intervals are derived so that they stay ordered and non-increasing.

---

## 4. Cross-deliverable reconciliation

| Link | Check | Outcome |
|---|---|---|
| **Numbers ↔ turning points** | Same 200 000-draw ensemble; regimes are the classification of the *same* latent paths that produce the medians and intervals. | Coherent **by construction**, not by adjustment. The rising median (weekly new 831→862→979→1 089) matches continued_trend 0.85→0.68 and peak_decline only 0.02→0.11. No turning point is imposed on the central path because §3.2 does not support one (peak_decline ≤ 0.11 at every horizon), exactly as the specification requires. |
| **Numbers ↔ turning points (deaths)** | Death regimes must change less than case regimes. | `any_substantial_change` deaths 0.06/0.13/0.21/0.25 vs cases 0.15/0.25/0.29/0.32 — strictly lower at all four horizons, arising naturally from the lagged death intensity and asserted in validation. |
| **Numbers ↔ underreporting** | Wide underreporting → wide numbers intervals; the CFR path must match the case-vs-death ascertainment gap. | Reporting-rate 90 % interval spans −28 %/+28 % around the median; the +4 cumulative-case 90 % interval spans −19 %/+29 %. The projected cumulative CFR (43.9→44.2 %) is consistent with reporting_rate(cases) 0.570 < reporting_rate(deaths) 0.640, which implies CFR_true ≈ 39.1 % — inside the marginal-CFR prior [0.32, 0.62] and at the top of the BDBV historical band. |
| **Late reporting ↔ underreporting** | `still_unreported_+4` should be same-order and typically ≥ `underreporting_rate`; no double counting. | DRC cases 0.439 ≥ 0.430; DRC deaths 0.366 ≥ 0.360; Uganda cases 0.466 ≥ 0.460; Uganda deaths 0.405 ≥ 0.400. Each residual is constructed *as* the permanent undercount plus a small unrecovered tail, so the backfill (0.094-0.144) is counted once, in §3.5 only. |
| **Late reporting ↔ numbers** | Large `unreported_this_week` → wider near-term intervals; read a recent dip cautiously. | `unreported_this_week` 0.560 is large, and the +1 new-case 90 % interval is correspondingly wide (539-1 244 around 831, −35 %/+50 %). The recent series contains a *jump* rather than a dip; it is treated as an artifact (272/174 removed from the fit) rather than as reacceleration, which is why reacceleration at +1 is only 0.07. |
| **Spillover ↔ the rest** | Same affected set, same anchors, same hotspot reads; rising numbers near a border lift that neighbour. | Affected set {DRC, Uganda} and anchor 2026-07-25 are shared. The spillover exposure weights (1.30/1.40/1.55/1.70) are the §3.1 median incidence path, so a rising case forecast mechanically raises importation hazard through the window. The border health zones driving South Sudan's 0.170 (Aru, Ariwara, Mahagi) are the same active zones behind Uganda's 0.338 re-importation probability in §3.1 and behind Uganda's `reacceleration` regime in §3.2 — one hotspot read, used three times. South Kivu's *ended* transmission is why Burundi (0.042) sits below Rwanda (0.085) despite similar corridor volumes. |
| **Uganda internal** | §3.1 P(≥1 new case) must equal §3.2 case-side `any_substantial_change`. | 0.107/0.193/0.270/0.338 vs 0.14/0.21/0.28/0.35 — equal up to the 0.02 interior floor applied to `peak_decline` and 2-dp rounding. |

---

## 5. Self-check summary

- **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on every row of every CSV.
- **Numbers**: 16 rows/country; all non-negative integers; cumulative ≥ anchor at the 5th percentile; cumulative median = anchor + Σ weekly-new medians exactly; implied CFR 43.9-44.3 % throughout; Uganda's ~0 medians retain strictly positive upper bounds.
- **Turning points**: 40 rows/country; the four regimes sum to 1.00 at 2 dp; `any_substantial_change = 1 − continued_trend` exactly; all values interior in [0.02, 0.96]; death change ≤ case change at all horizons; non-monotone reacceleration permitted and present.
- **Spillover**: 8 rows/neighbour × 9 + 8 ANY = 80 rows; non-decreasing across +1…+4; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ Σ_i p_i` at every horizon and both events; all probabilities strictly interior.
- **Underreporting**: 6 rows/country; `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` at matching quantiles (with lo/hi correctly inverted); Uganda ≤ DRC at every quantile; no reporting_rate equals 1.0.
- **Late reporting**: 18 rows/country; `unreported_this_week − Σ late_report_+k = still_unreported_+4` exactly; `still_unreported` non-increasing; all fractions in [0, 1].
- **Shared frame**: `forecast_date` = 2026-07-28, `anchor_date` = 2026-07-25, and the (`horizon`, `days_from_anchor`, `horizon_date`) triples (+1, 8, 2026-08-02), (+2, 15, 2026-08-09), (+3, 22, 2026-08-16), (+4, 29, 2026-08-23) are byte-identical across every CSV that carries them; `current_week_ending` = 2026-07-26 in the late-reporting file.
- Automated in `validate()` in the script; the run reports `VALIDATION: all checks passed`.

## 6. Principal risks to this forecast

1. **The growth read may be too low.** The 14-day fit implies 6.1 %/day (doubling in 11 days). If 24-25 July was signal rather than consolidation noise, the +4 cumulative would run toward the 90 % upper bound (~9 000 cases).
2. **The growth read may be too high.** Reported incidence is partly testing-limited; if lab throughput stalls, reported cases plateau while true transmission continues — which would show up as `plateau` in §3.2 while §3.4's underreporting worsens. The forecast would be right for the wrong reason.
3. **Further database harmonisations** (Haut-Uele added a case on 25 July; 17 Ituri cases remain unallocated to any health zone; DHIS2 and health-zone databases are known to disagree) can move the cumulative by hundreds in a single day. Modelled as a 20 %/week lump, but the size is genuinely uncertain.
4. **Uganda's 42-day countdown closes 2026-08-27**, four days after +4 — so the whole window sits inside the countdown, and a single re-importation both breaks the countdown and materially changes Uganda's numbers.
5. **South Sudan's low detection capacity** cuts both ways: it raises true importation risk while lowering the probability that an importation is *confirmed* inside the window. The 0.170 is a confirmed-case probability, not an infection probability.
