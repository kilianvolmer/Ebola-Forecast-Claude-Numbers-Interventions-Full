# Combined forecast set — 2026 Bundibugyo virus disease outbreak (DR Congo; Uganda post-declaration)

**forecast_date:** 2026-08-04 · **anchor_date:** 2026-08-02 · **current_week_ending:** 2026-08-02
**Reporting basis:** REPORTED **confirmed** cases and REPORTED **confirmed** deaths (national cumulative), per country, kept separate throughout. Suspected/probable counts are used only as surveillance-quality signals, never as the forecast target.

Produced in one pass by `forecasts/all/scripts/all_forecast_2026-08-04.py` (seed 20260804, 200 000 Monte-Carlo draws). Re-running the script reproduces every figure in the five CSVs and prints `VALIDATION: all checks passed`.

Prior run compared against: `forecasts/all/reasoning/2026-07-28_all-forecast-full.md` and the five `2026-07-28_full.csv` files. **Section 6 records every place where this run changes the view and why.**

---

## 1. Sources

### 1.1 In-repository outbreak data (the only source of outbreak figures)

| File | Used for | Latest record |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC national cumulative confirmed cases/deaths, daily | 2026-08-02 → **3 802 cases / 1 707 deaths** (727 recovered) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance | INSP SitRep **n° 080, 02-08-2026** (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`, PDF `SitRep_MVE_RDC_N_080_02-08-2026.pdf`), mirrored via `INRB-UMIE/BDBV2026-Data`; gap-fill sitreps n°071 (24 Jul), n°068 (21 Jul), n°061 (14 Jul), n°059 (12 Jul) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: 20 cases, 2 deaths, 18 recoveries, 15 imported / 5 local, 2 482 tested, 0 contacts under follow-up, 831 contacts completed | dashboard as of 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily case series | last new confirmed case **2026-06-21**; zero every day 2026-06-22 → 2026-07-28 |
| `data/context-summaries/context_summary.json` | 172 narrative records, report dates to **2026-08-03** | growth/risk assessment, CFR trend, community-death share, contact follow-up, testing/positivity, laboratory decentralisation, security, capacity, data-quality artifacts |
| `data/spread-summaries/spread_summary.json` | 64 geography records, to **2026-08-03** | per-zone status and last-confirmed dates; 51 of 140 health zones affected; **Uganda status = ended** |
| `data/npi-summaries/npi_summary.json` | 136 records, to **2026-08-03** | contact follow-up, alert management, safe burials, IPC, points of entry |
| `data/pharma-summaries/pharma_summary.json` | 52 records, to **2026-08-03** | 1 050 beds; PARTNERS (MBP134 + remdesivir) and EBO-PEP trials with **22 participants total**; **no licensed BDBV vaccine or therapeutic** |

**Data-quality note found while reading:** the column named `national_suspected_cases_under_investigation` in the DRC CSV is in fact INSP's *contacts seen in the last 24 h* (13 988 on 1 Aug, 14 466 on 2 Aug — exactly INSP's contact-follow-up numerators of 13 988/17 472 and 14 466/18 276). It is used here only as a contact-tracing indicator, never as a case count.

### 1.2 External sources — **method and parameters only** (no outbreak figure taken from the web)

| Source | Used for |
|---|---|
| WHO Ebola Response Team, *Ebola Virus Disease in West Africa — The First 9 Months*, NEJM 2014;371:1481 — https://www.nejm.org/doi/full/10.1056/NEJMoa1411100 (accessed 2026-08-04) | EVD serial interval **15.3 d (SD 9.3)**, incubation 11.4 d → generation-interval shape for the r→Rt conversion, the death-vs-case lag, and the time an imported case needs to yield a *detected* onward generation |
| Wallinga & Lipsitch, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 2007;274:599 — https://royalsocietypublishing.org/doi/10.1098/rspb.2006.3754 (accessed 2026-08-04) | R = (1 + rT/a)^a with gamma generation interval, a = (T/SD)² = **2.71** → converts each fitted growth rate into an Rt |
| Wamala et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, EID 2010;16(12) — https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article (accessed 2026-08-04) | 2007 Uganda BDBV: 56 lab-confirmed, and **17/43 = 40 %** case fatality among acute-phase-confirmed cases |
| WHO Disease Outbreak News, DRC Ebola (Bundibugyo), 18 Aug 2012 — https://www.who.int/emergencies/disease-outbreak-news/item/2012_08_18-en (accessed 2026-08-04) | 2012 DRC Province Orientale BDBV outbreak: **59 cases (38 confirmed, 21 probable), 34 deaths ≈ 58 %** |
| Kratz et al., *EVD Outbreak in Isiro, DRC, 2012*, PLoS NTD — https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/ (accessed 2026-08-04) | same outbreak: 36 confirmed with 22 deaths; overall CFR 53.8 %, **50 % among confirmed patients admitted to the ETC** |
| Kalantar-Zadeh / Wong et al., *Projections of epidemic transmission … Ebola, North-Eastern DRC, as of 25 Feb 2019*, PLOS NTD 2019 — https://journals.plos.org/plosntds/article?id=10.1371/journal.pntd.0007512 (accessed 2026-08-04) | negative-binomial short-term EVD projection idiom; validation that forecast skill is concentrated at 1–4 weeks (hence exactly four weekly horizons) |
| Höhle & an der Heiden, *Bayesian nowcasting during the STEC O104:H4 outbreak, Germany 2011*, Biometrics 2014 — https://pubmed.ncbi.nlm.nih.gov/24930473/ (accessed 2026-08-04) | occurred-but-not-yet-reported / right-truncation framing and the magnitude of delay-distribution uncertainty used for the late-reporting intervals |
| Gomes et al., *Assessing the International Spreading Risk Associated with the 2014 West African Ebola Outbreak*, PLOS Currents — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4169359/ (accessed 2026-08-04) | mobility-weighted importation-risk framework (probability of exportation × destination-specific detection), and the structural finding that land-border neighbours dominate importation risk |
| Nkoy et al., *Estimating risk of introduction of EVD from DRC to Tanzania* — https://www.mdpi.com/2673-3986/3/1/7 (accessed 2026-08-04) | qualitative importation framework: land border dominant, proximity × movement volume × preparedness |

Web search was used **only** for the above. Search results that describe the *current* outbreak (WHO DONs 2026-DON602/603, the WHO rapid risk assessment, 2026 modelling preprints, Africa CDC/news items) were deliberately **not** opened for figures and contribute nothing to any number here.

---

## 2. Shared frame (derived once, used by all five deliverables)

| Item | Value | Justification |
|---|---|---|
| `forecast_date` | **2026-08-04** | run context |
| **Affected countries** | **DRC only** | DRC active: last confirmed case 2026-08-02, 51 of 140 health zones affected across five provinces, INSP "sustained transmission phase with a high level of viral circulation" every day 30 Jul – 2 Aug. **Uganda has left the affected set:** Africa CDC's executive brief no. 71 (data 27 Jul, published 28 Jul) records that **Uganda's Ministry of Health declared the outbreak over on 2026-07-28**, repeated in briefs no. 74/75/76 (data 30, 31 Jul, 1 Aug), which retain Uganda's 20/2 only "as historical cumulative totals". The spec's rule is that *a contained-but-not-closed chain still counts* — Uganda's chain is now **closed**, so it does not. France/Germany remain excluded (single imported/medevac cases, recovered, no secondary transmission). |
| `anchor_date` | **2026-08-02** (shared by both countries) | DRC has a same-day INSP sitrep (n° 080). Uganda's dashboard is as of 2026-07-28 at 20/2 and Africa CDC's briefs for 30 Jul, 31 Jul and 1 Aug all repeat 20 confirmed cases / 2 deaths / 18 recoveries unchanged, so 20/2 is carried to 2026-08-02 without inventing anything. One shared anchor keeps `anchor_date` byte-identical across all five CSVs. |
| DRC anchor | **3 802 confirmed cases / 1 707 confirmed deaths** (crude CFR **44.9 %**) | `DRC_numerical_data_daily.csv`, 2026-08-02 |
| Uganda anchor | **20 confirmed cases / 2 confirmed deaths** (crude CFR 10.0 %) | Uganda snapshot, carried to the shared anchor date |
| Reporting week | **ends Sunday** — verified: WHO's weekly data-as-of dates 2026-07-12, 07-19, 07-26 and 08-02 are all Sundays, and the repo series reproduces WHO's week-to-26-July increments exactly (839 cases / 470 deaths) | |
| Horizons | `+1` **2026-08-09** (7 d), `+2` **2026-08-16** (14), `+3` **2026-08-23** (21), `+4` **2026-08-30** (28) | next four week-endings on/after the forecast date. `+0` = `anchor_date`, which *is* a week-ending this run, so every weekly increment spans exactly 7 days (unlike the prior run's 8-day `+1`). |
| `current_week_ending` | **2026-08-02** | most recent reporting week; identical to `anchor_date`, so the cohort week is **complete in day-count terms** and its truncation is purely occurred-but-not-yet-reported |
| **Neighbour set (10)** | **Uganda**, South Sudan, Rwanda, Burundi, Central African Republic, Republic of the Congo, Kenya, Tanzania, Zambia, Angola | the nine countries of the specified frame **plus Uganda**, which moved from the affected set to the neighbour set on 2026-07-28. Kenya is retained (it borders Uganda, which still holds the historical episode and remains the highest-risk re-introduction target). `source_countries = DRC`. |
| Reported countries | DRC **and** Uganda in numbers / turning points / underreporting / late reporting | the task asks for cross-border Uganda. Uganda's rows are now a **post-declaration re-introduction watch**: its numbers forecast *is* its re-importation hazard, which is the same quantity as its spillover `imported_case` probability — one number used twice, by construction (§5). |

### 2.1 Current growth — the single read all five deliverables lean on

Weekly reported confirmed counts (week ending Sunday), with the documented retrospective/batch component removed to give "organic" notifications:

| w/e | 06-14 | 06-21 | 06-28 | 07-05 | 07-12 | 07-19 | **07-26** | **08-02** |
|---|---|---|---|---|---|---|---|---|
| reported new cases | 258 | 240 | 256 | 320 | 339 | 460 | **839** | **540** |
| organic new cases | 258 | 240 | 256 | 320 | 339 | 460 | **567** | **535** |
| reported new deaths | 91 | 75 | 113 | 142 | 198 | 248 | **470** | **270** |
| organic new deaths | 91 | 75 | 113 | 142 | 198 | 248 | **296** | **239** |

Retrospective components removed (all documented in the repo, not assumed):
* **22 Jul** −272 cases, −174 deaths. WHO: of the 839 cases and 470 deaths added between 19 and 26 July, **272 cases and 174 deaths came from retrospective data reconciliation (batch reporting)**; INSP's genuine 24-h notification that day was 97 cases, and 369 − 272 = 97 exactly.
* **27 Jul** −11 deaths (INSP harmonisation of North Kivu deaths by health zone, +11).
* **30 Jul** −7 deaths (the seven Haut-Uele deaths "under harmonisation" integrated, taking the province to 53 cases / 28 deaths).
* **2 Aug** −5 cases, −13 deaths. North Kivu's retained cumulative (414/285) diverges from carry-forward (418/271) through Katwa (+6 cases/+14 deaths) and Butembo (−1/+2), so the national death count advanced 23 units in the province although only 14 confirmed deaths occurred in 24 h — **9 were earlier deaths attached retrospectively**; Haut-Uele's cumulative deaths were harmonised 30 → 34 (+4).

**The trajectory has turned over.** Organic weekly cases 460 → **567** → **535** (−5.6 %); organic weekly deaths 248 → 296 → 239 (−19 %). Daily organic notifications 27 Jul – 2 Aug: 98, ~82, ~82, ~82, 69, 74, 49 (the 28–30 Jul block is a 3-day gap spread evenly; no INSP sitrep for 28 or 29 July appears in the summaries).

Log-linear least squares on log organic daily incidence, with Rt from Wallinga–Lipsitch (gamma GI, mean 15.3 d, SD 9.3 d, shape 2.71):

| window | r (per day) | s.e. | weekly ratio | Rt | level at anchor |
|---|---|---|---|---|---|
| 10 d | **−0.0623** | 0.0218 | ×0.65 | 0.31 | 60.3/d |
| 14 d | −0.0048 | 0.0185 | ×0.97 | 0.93 | 73.8/d |
| 17 d | −0.0022 | 0.0124 | ×0.99 | 0.97 | 74.7/d |
| 21 d | +0.0119 | 0.0090 | ×1.09 | 1.19 | 81.2/d |
| **28 d** | **+0.0217** | 0.0066 | ×1.16 | 1.37 | 86.5/d |
| 42 d | +0.0230 | 0.0037 | ×1.18 | 1.39 | 87.5/d |

WHO's own log-linear fit on 12 July gave 2.3 %/day (95 % CI 2.0–2.5 %) — i.e. the 28–42-day windows are essentially WHO's mid-July regime, and the last two to three weeks have broken away from it.

### 2.2 Why the plateau is a *composition* story — and the model that follows

The national flattening is the sum of two provinces moving in opposite directions, and every deliverable uses this one read:

**Ituri is declining.** Ituri's share of the day's national confirmations fell 88.8 % (27 Jul) → 71.2 / 76.8 / 66.2 / **67.2 %** (30 Jul – 2 Aug); its share of the cumulative fell 88.9 → **87.2 %**. Ituri apparent positivity fell 42.2 % (27 Jul) → 25.7 / 27.1 / 23.1 / **25.2 %** while documented sample volume *rose* (206 → 241 → 238 → 290 → 210) — falling positivity on rising throughput is the signature of a real fall in incidence, not of a testing ceiling. Ituri's provincial CFR is 41.7 %, its treatment occupancy 57 %, and household decontamination/IPC-ring coverage improved sharply at the end of July.

**North Kivu is accelerating.** On 2 Aug INSP calls North Kivu "the salient fact of the day": 31.0 % of the new cases, past the 400-confirmed-case mark (414/285), a **twelfth** affected health zone of 34, alert flow **more than doubled in a day** (571 → 731), positivity rising 7.0 → 11.0 → 10.2 → 9.4 → 14.4 → **13.6 %**, treatment occupancy **131.9 %** (the most acute point of tension in the national system), only 2 of 11 CTEs and none of 36 transit centres built to standard, and a provincial CFR of **68.8 %** against Ituri's 41.7 % — a 27-point gap INSP reads as very late detection, with 209 of its 285 cumulative confirmed deaths in the community. Lubero and Vuhovi became affected on 2 Aug; Kalunguta re-emerged on 26 Jul.

**Extension provinces stay weakly observed.** Haut-Uele: 53 cases, deaths harmonised to 34 (a ~64 % CFR), **1 of 13 planned laboratories operational**, four samples analysed on 2 Aug, no alert-management slide, 30.3 % of points of entry activated. Tshopo: fifth health zone (Wanie-Rukula, 7th case confirmed 29 Jul) **still excluded from the cumulative pending harmonisation**, no deck transmitted at all for 2 Aug, 4 of 19 points of control activated. South Kivu re-entered case management for the first time on 2 Aug (22 suspected admitted at Lwiro/Bukavu/Katana) with contacts of a confirmed death imported from Tshopo.

Hence the latent model is **two-component**, λ(t) = λ_Ituri(t) + λ_extension(t), calibrated on the anchor week's organic total 535/7 = 76.4 confirmed/day split 70.4 % / 29.6 % (the mean Ituri share of the day's confirmations over 30 Jul – 2 Aug):

* λ_I(0) = **53.8/day**, r_I ~ N(−0.024, 0.020) truncated [−0.080, +0.026] (week-over-week Ituri ×0.755, tempered toward −2.4 %/day because part of the fall may be reporting: only 16 of 32 Ituri health zones reported burial data on 2 Aug, Kambala/Logo/Damas list *no* contacts although they carry cumulative cases, Mahagi/Kambala/Boga were at 0 % follow-up on 30 Jul). With probability 0.30 the Ituri decline **stalls** (reverts to zero, τ ~ U(12,26) d).
* λ_R(0) = **22.6/day**, r_R ~ N(+0.030, 0.021) truncated [−0.025, +0.085], damped toward r_∞ ~ N(0.010, 0.013) with τ ~ U(14,40) d. Calibration: the non-Ituri cumulative implied by INSP's Ituri shares went 259 (19 Jul) → 362 (26 Jul) → 487 (2 Aug), i.e. weekly new 103 → 125 = **×1.21/week** (+2.8 %/day).
* **Within-window regime change** (a real epidemic does not hold one growth rate for a month): with probability 0.62 a change point occurs at t ~ U(0.5, 26) d — *control consolidation* 0.28 (both rates drop, mean −4.2 %/day: contact follow-up recovering 75.3 → 80.1 %, 19 laboratories, 1 050 beds, Isiro CTE opened 2 Aug, burial teams scaling at Tchomia/Lita/Mangala, free-care rollout), *escalation* 0.20 (extension rate up, mean +3.9 %/day), *Ituri rebound* 0.14 (the Ituri fall was a reporting artefact); 0.38 no change.
* Soft ceiling on reported confirmations: λ = raw/(1+(raw/cap)³)^⅓ with cap ~ lognormal(median **175**/day, log-sd 0.32) — above the 150/day implied by current documented throughput because laboratory capacity is expanding (19 labs, six RadiOne machines for Wamba/Boma Mangbetu/Rungu, proximity labs planned at Rwampara, Fataki, Bambu-mine, Boga, Mambasa).

### 2.3 Qualitative frame — what pushes each way

**Toward renewed growth.** WHO, 26 July: the outbreak "continued to intensify … the sustained increase in transmission and mortality indicates that the outbreak **remains uncontrolled**", now the **largest BDBV outbreak on record**, with "current interventions … not yet sufficient". Geographic extension continues (49 → 51 health zones on 2 Aug). Contact follow-up 79.2 % against a 95 % threshold, with three Ituri zones holding 76.5 % of the 2 062 contacts not seen (Mangala 904 unseen, Bunia 552, Fataki 122), North Kivu at 74.7 % with 152 lost and 915 never seen, Haut-Uele stuck at 66.7 %. Post-mortem-sampling refusal is INSP's **first-ranked challenge** every single day, with the stated impact "delayed confirmation, **under-estimation of cases**"; Ituri swabbed 60 of 99 death alerts (2 Aug) and 34 of 71 (1 Aug). Functional triage units 181 of 1 170 (15 %); 140–142 infected frontline providers with 41–43 deaths; no health zone in North Kivu free of IPC stockouts. Point-of-entry alert yield is minimal (2–6 alerts/day nationally; 0 % of validated live alerts referred in Ituri on 2 Aug). **No pharmaceutical brake:** PARTNERS and EBO-PEP together have 22 participants; no BDBV vaccine.
**Toward deceleration.** Ituri positivity halved on rising throughput; contact follow-up recovered 75.3 → 80.1 %; alert investigation recovered to 92.0 % nationally (2 Aug); safe burials in Ituri 81 of 99 alerts (82 %) on 2 Aug and all 42 North Kivu bodies swabbed and secured; 1 050 beds with national occupancy 65–72 %; South Kivu at 52 days without a case; Isiro CTE opened.

---

## 3. Deliverable-by-deliverable reasoning

### 3.1 Numbers — `forecasts/all/numbers/2026-08-04_full.csv` (16 rows/country)

**Central path arithmetic (DRC, medians).** Weekly integrals of the two-component latent path, times a routine retrospective add-on of ×1.020 for cases (the documented, non-lump pipeline: Wanie-Rukula's case still awaiting harmonisation, Ituri re-samplings and provincial reconciliations) and ×1.05 for deaths (death harmonisations recur in almost every sitrep):

| horizon | weekly new cases | cumulative cases | weekly new deaths | cumulative deaths | implied cumulative CFR |
|---|---|---|---|---|---|
| anchor (w/e 08-02) | 540 reported / 535 organic | 3 802 | 270 / 239 | 1 707 | 44.9 % |
| +1 2026-08-09 | **536** | **4 338** | **285** | **1 992** | 45.9 % |
| +2 2026-08-16 | **528** | **4 866** | **279** | **2 271** | 46.7 % |
| +3 2026-08-23 | **532** | **5 398** | **281** | **2 552** | 47.3 % |
| +4 2026-08-30 | **546** | **5 944** | **289** | **2 841** | 47.8 % |

The shape is a shallow **U**: Ituri's decline dominates weeks 1–2, the extension provinces' growth takes over by week 4. Cumulative medians are set **exactly** to anchor + running sum of the weekly-new medians (the Monte-Carlo median of a sum is not the sum of medians; the correction was ≤ 0.9 %); interval bounds remain sampled quantiles.

**Deaths.** deaths(+k) = CFR_marg,k · [0.62·cases(+k) + 0.38·cases(+k−1)], with **CFR_marg ~ N(0.500, 0.055) truncated [0.335, 0.650]** and a drift of **+0.005 per horizon**. The centre 0.500 is the mean of the last five organic weekly death/case ratios (0.441, 0.584, 0.539, 0.522, 0.447). The upward drift is a composition effect, not a severity assumption: North Kivu (CFR 68.8 %) is taking share from Ituri (41.7 %), so with the extension share rising from ~30 % to ~40 % the blended marginal CFR moves 0.417 + share·0.243 ≈ 0.49 → 0.51. The short half-week lag is justified *because* 62.8 % of confirmed deaths in 20–26 July occurred outside designated treatment centres (WHO) — post-mortem-confirmed deaths are confirmed simultaneously with the case.
**The implied cumulative CFR path 44.9 → 45.9 → 46.7 → 47.3 → 47.8 %** is a decelerating continuation of the observed rise (WHO: 32.1 % on 5 Jul → 36.6 % on 12 Jul → 39.9 % on 19 Jul → **44.1 % on 26 Jul**; INSP 44.9 % on 2 Aug — i.e. +4 points/week observed, +0.7 points/week forecast). It stays inside the marginal-CFR band and inside the historical BDBV band (2007 Uganda 40 % among acute-confirmed; 2012 DRC 50 % among ETC-admitted confirmed, 58 % overall).

**Uncertainty.** Observation layer: negative binomial (k = 30 cases, 22 deaths) on the weekly latent totals, plus a **database-harmonisation lump** with probability 0.22/week (cases) and 0.26/week (deaths) adding 1.5–8.5 % of the running cumulative — calibrated directly on the 22 July event (272/3 200 ≈ 8.5 %) and on the four smaller death harmonisations of 27 Jul – 2 Aug. Resulting 90 % spans: weekly new cases −34 %/+53 % at +1 widening to −60 %/+99 % at +4; cumulative cases −4.1 %/+6.5 % at +1 to **−12.0 %/+19.1 %** at +4 (5 228 – 7 078).
**Benchmark placement (a deliberate calibration check).** Continuing the 28-day fit (×1.16/week) would give 6 975 cumulative cases at +4 — just inside hi90. Continuing the 21-day fit (×1.09) gives 6 450 ≈ the 78th percentile. A flat path gives 5 942 ≈ the median. Sustained ×0.85/week gives 5 247 ≈ lo90. The 10-day fit (×0.65/week, Rt = 0.31) falls below lo90 and is **excluded**: its s.e. is 0.022, it is contaminated by the 3-day reporting gap, and an Rt of 0.31 is not credible with 51 affected health zones, 20 % of contacts unseen and no vaccine.

**Uganda.** Weekly hazard of ≥1 new confirmed case **0.075**, giving cumulative P(≥1) = **0.072 / 0.142 / 0.206 / 0.268** — the identical number used for Uganda's `imported_case` row in §3.3. Cluster size {1:0.55, 2:0.22, 3:0.12, 5:0.08, 9:0.03}; per-case CFR 0.30 (a re-importation *after* the end-of-outbreak declaration is likelier to be detected late than the May–June referral-corridor cases were). Medians are 0 new / 20 cumulative cases / 2 cumulative deaths at every horizon; **upper bounds are not collapsed**: hi90 = 1 new case and cumulative cases 21/22/23/23. hi50 reaches 21 at +4 because P(≥1) = 0.268 > 0.25.
*Documented deviation:* for Uganda **deaths** the strict 95th percentile is 0 at +1/+2 (P(≥1 confirmed death) ≈ 0.02–0.04), so an all-zero row would be degenerate. Following the specification's instruction not to collapse a ~0 median's upper bound to zero, hi90 is floored at 1 new death / 3 cumulative deaths at every horizon; this is deliberately *above* the strict percentile and is flagged here rather than hidden.
**Hazard calibration.** Uganda realised 15 imported cases (5 local) over 11 May – 21 June, roughly one importation event every 1–2 weeks, at a DRC epidemic then ~5–10× smaller. It has since recorded **zero cases for six and a half weeks** while the DRC epidemic grew fivefold. That is decisive evidence that the early importations rode a specific Bunia → Hoima/Kampala private medical-referral corridor which screening, the Bwera/Arua mobile laboratories, the digital Passenger Locator Form and expanded DRC-side treatment capacity have closed. A Laplace estimate on the zero-period (0 events in 6.5 weeks → 0.5/7.5 ≈ 0.067/week), lifted slightly for the still-active Ugandan-border zones, gives the adopted 0.075/week — well below the May–June realised rate and clearly above zero, consistent with WHO's 26 July judgement that Uganda "remains at high risk of reintroduction".

**Artifacts explicitly handled:** the four documented retrospective blocks (removed from the fits, retained in the anchor, re-injected as a tail lump); the 28–29 July sitrep gap and six earlier gaps (increments spread evenly); Ituri's 18 positive re-samplings on 1 Aug and 18 on 2 Aug (repeat positives of known cases — *not* new confirmations, and INSP's own tables do not tally, so the cumulative series is trusted over the daily narrative).

### 3.2 Turning points — `forecasts/all/turning_points/2026-08-04_full.csv` (40 rows/country)

Classification is done **on the latent paths of the same 200 000 draws** that produce §3.1 — that is what makes the two coherent by construction rather than by adjustment. Reporting noise and harmonisation lumps are deliberately excluded so that reporting artifacts are not mistaken for turns.

Per draw: `g_now = exp(7·r_pre)` where r_pre is the incidence-weighted instantaneous national growth rate **at the anchor under the pre-change-point rates** — the currently observable regime (median ×0.945/week, Rt ≈ 0.86). `ḡ_k = (λ(horizon)/λ(anchor))^(7/days)` — the average weekly growth implied by the **net endpoint change**, as specified (endpoint, not the extreme touched).

* `continued_trend` : |ln(ḡ_k / g_now)| ≤ ln(**1.07**) — dynamics essentially unchanged
* otherwise, if ḡ_k > g_now (upward move): `reacceleration` if ḡ_k ≥ 1.03, else `plateau`
* otherwise (downward move): `peak_decline` if ḡ_k < 0.97, else `plateau`

This partition resolves the definitional tension created by the *current* regime already being near-flat: `plateau` is reserved for a **net near-zero change that differs from today's regime** (so an up-then-down path ending at today's level scores plateau, exactly as the spec requires), while a shallow decline that simply persists scores `continued_trend`. The 7 % band means "substantial" = a shift of ≥7 % in weekly growth (e.g. from −5.5 %/week to +1.5 %/week, or to −12 %/week).

For deaths the same classification is applied to the lagged death flow μ(t) = 0.62·λ(t) + 0.38·λ(t−7), and then a **lag attenuation** is applied: with probability 1−s_k the death series is still tracking the pre-anchor case regime and shows no change (s = 0.62/0.78/0.88/0.94, from the 15.3-day serial interval plus post-mortem confirmation delay). s is additionally capped at 0.95·A_cases/A_deaths so that a death regime change is **never** larger than the case one, and a post-rounding repair loop re-checks it.

**DRC (probabilities, 2 dp):**

| horizon | continued | reaccel | plateau | peak_decline | any_change |
|---|---|---|---|---|---|
| +1 cases | 0.86 | 0.03 | 0.07 | 0.04 | **0.14** |
| +2 cases | 0.69 | 0.08 | 0.16 | 0.07 | **0.31** |
| +3 cases | 0.56 | 0.14 | 0.20 | 0.10 | **0.44** |
| +4 cases | 0.46 | 0.20 | 0.21 | 0.13 | **0.54** |
| +1 deaths | 0.95 | 0.01 | 0.01 | 0.03 | **0.05** |
| +2 deaths | 0.86 | 0.03 | 0.06 | 0.05 | **0.14** |
| +3 deaths | 0.71 | 0.07 | 0.14 | 0.08 | **0.29** |
| +4 deaths | 0.57 | 0.13 | 0.19 | 0.11 | **0.43** |

Reading: `continued_trend` — the shallow national decline persisting — remains the **modal single regime at every horizon**, but its probability falls from 0.86 to 0.46 because the two provincial components are moving in opposite directions, so the national growth rate is almost bound to move somewhere within a month. `reacceleration` rises monotonically to 0.20 at +4, driven entirely by North Kivu (alert flow doubled, positivity rising, 68.8 % CFR, occupancy 132 %, two new health zones) plus Haut-Uele/Tshopo's near-blind surveillance. `peak_decline` rises to 0.13: for the level on 30 August to be materially below today's, the whole epidemic — not just Ituri — has to turn, which requires North Kivu to be brought under control inside four weeks with 2 of 11 CTEs to standard and 25 of 34 health zones reporting. `plateau` at 0.21 is the "net flat but no longer the same shallow decline" outcome.
**Non-monotonicity is permitted and present** on the death side of the raw ensemble (peak_decline 0.03 → 0.05 → 0.08 → 0.11 monotone, but plateau's growth rate is not); nothing is forced to be monotone because these are point-in-time regimes.

**Uganda** (zero baseline, outbreak declared over 2026-07-28). `continued_trend` = silence persists; `reacceleration` = confirmed incidence in the endpoint week (weekly hazard 0.075 plus the carry-over of an importation from the preceding week ≈ 0.10 in steady state, since a 15.3-day serial interval means a fresh chain still generates cases the following week); `plateau` = an importation already closed out by the endpoint week (the spec's own "up-then-down → plateau" rule) = P(≥1 by +k) − P(incidence in the endpoint week); `peak_decline` held at the 0.01 interior floor, since a genuine peak-then-sustained-decline is not constructible from zero. Case-side `any_substantial_change` = **0.09 / 0.15 / 0.21 / 0.27** against §3.1's P(≥1 new confirmed case) = 0.072 / 0.142 / 0.206 / 0.268 — equal up to the 0.01 floors. Death-side is strictly damped (0.04 / 0.06 / 0.09 / 0.12) because a death additionally requires a fatal outcome and its confirmation.

### 3.3 Spillover — `forecasts/all/spread/2026-08-04_full.csv` (8 rows/neighbour + 8 ANY = 88 rows)

`source_countries = DRC`. Cumulative probabilities, non-decreasing by construction: p_i(+k) = 1 − (1 − p_i(+4))^{F_k}, with two detection-speed profiles — **F_fast = 0.24/0.49/0.74/1.00** for countries whose readiness is documented in the repo (Uganda: point-of-entry screening, Bwera and Arua mobile laboratories, digital Passenger Locator Form; Kenya: designated isolation units assessed and SOPs finalised, 12 Jul; Tanzania and Angola: repeat readiness assessments completed with significant improvement, 19 Jul; Rwanda) and **F_slow = 0.19/0.44/0.71/1.00** where confirmation would be delayed. The profiles are near-linear because §3.1's median incidence path is near-flat (weekly weights 1.00, 0.99, 0.99, 1.02), so the hazard is roughly constant through the window — unlike the prior run, where a rising median tilted the hazard toward the later weeks. `local_transmission(+k) = imported(+k) · c_i · τ_k` with τ = 0.20/0.42/0.60/0.72 encoding the time an imported case needs to yield a *detected* onward generation given a 15.3-day serial interval.

| neighbour | p(imported, +4) | c_i | p(local, +4) | evidence |
|---|---|---|---|---|
| **Uganda** | **0.268** | 0.30 | 0.058 | Now a neighbour, not a source. Outbreak declared over 28 Jul; zero cases for 6.5 weeks; all 831–836 contacts completed 21-day follow-up. Against that: Africa CDC repeats in every brief 30 Jul – 1 Aug that **Mahagi, Aru and Ariwara require sustained cross-border readiness even though Uganda's outbreak has been declared over**; WHO (26 Jul) keeps Uganda "at high risk of reintroduction" citing the Ariwara–Aru–Mahagi corridor to West Nile, Bunia–Nizi–Mahagi, **Bunia–Tchomia (Lake Albert, last confirmed case 2 Aug)** and Beni–Kasindi. c_i = 0.30 because Uganda has *demonstrated* onward transmission (5 local from 15 imported) but detects fast. |
| **South Sudan** | 0.155 | 0.38 | 0.042 | Borders the Ituri tri-border area. WHO (26 Jul) names South Sudan with Uganda as "at high risk of importation because of sustained transmission along the major mobility corridors … in particular the Ariwara–Aru–Mahagi corridor … onward to Eastern Equatoria". Weak detection cuts both ways (raises importation, delays confirmation) → F_slow with the highest c_i. Priority-1B; tabletop exercise 13 Jun, two treatment units assessed, ToT for 80+ health workers, repeat readiness assessment with significant improvement (19 Jul). **Revised down from 0.170** because the northern corridor has cooled: last confirmed cases Ariwara 20 Jul, Aru 22 Jul, Mahagi 27 Jul, and the national curve is no longer accelerating. |
| **Rwanda** | 0.095 | 0.20 | 0.014 | Goma/Gisenyi, one of Africa's busiest crossings. **Revised up from 0.085** because North Kivu is now the accelerating province (Butembo, Katwa, Beni, Musienene, Kalunguta, Kyondo, Lubero, Vuhovi, Masereka, Oicha) and bodies continue to be intercepted in vehicles leaving Beni at the Kasitu/Mukulia/PK5 points of control. Strong preparedness offsets the volume → low c_i. |
| **Burundi** | 0.048 | 0.26 | 0.009 | Uvira/South Kivu corridor. **Revised up from 0.042**: South Kivu, silent for 52 days, re-entered case management on 2 Aug (22 suspected admitted at Lwiro, Bukavu and Katana) and resumed follow-up of 55 contacts of a confirmed death **imported from Tshopo**, 41 of them in cantonment. |
| **Central African Republic** | 0.042 | 0.36 | 0.011 | Haut-Uele's extension (Isiro, Wamba, Pawa, Boma Mangbetu, Rungu) moves the front toward Bas-Uele/Nord-Ubangi; a joint INSP/COUSP–WHO mission reached Buta on 26 Jul to build readiness **from a low base** (40 of a target 178 hospital staff briefed). Weak health system → high c_i. |
| **Republic of the Congo** | 0.032 | 0.28 | 0.006 | Riverine route. **Revised up from 0.028**: Tshopo declared a fifth affected health zone, **Wanie-Rukula (case confirmed 29 Jul)**, on the Kisangani river/rail axis, and Kisangani is the hub connecting north-eastern DRC to the Congo River corridor. Tshopo transmits no deck on 2 Aug and has 4 of 19 points of control activated. |
| **Kenya** | 0.032 | 0.16 | 0.004 | No border with an affected province; exposure via Uganda and the Nairobi hub. **Revised down from 0.036** because Uganda's own outbreak is over. Designated isolation units assessed and SOPs finalised (12 Jul) → lowest c_i. |
| **Tanzania** | 0.022 | 0.20 | 0.003 | Lake Tanganyika/Kigoma and the Uganda border; far from active zones; repeat readiness assessment completed with significant improvement (19 Jul). |
| **Zambia** | 0.010 | 0.22 | 0.002 | Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | 0.008 | 0.24 | 0.001 | Farthest; repeat readiness assessment completed (19 Jul). |
| **ANY_NEIGHBOUR** | **0.541** | — | **0.142** | 1 − ∏(1 − p_i) |

Bounds hold at every horizon and both events: at +4, max p_i = 0.268 ≤ ANY = 0.541 ≤ Σp_i = 0.712. ANY(imported) = 0.157 / 0.306 / 0.432 / 0.541; ANY(local) = 0.010 / 0.042 / 0.090 / 0.142. Probabilities are reported to 3 dp with a 0.001 floor so that no rare event is stated as impossible.

**Calibration check.** Excluding Uganda, the nine other neighbours have recorded **0 importations in ~11.5 weeks** (≈104 country-weeks) while the outbreak reached Uganda repeatedly, France and Germany. A Laplace rate under that lower intensity is ≈0.005/country-week; scaling ~2.5× for the present epidemic size and the newly border-adjacent provinces gives ≈0.012, i.e. ≈0.43 expected events over 9 × 4 country-weeks → P(any of the nine) ≈ 0.35, against the 0.372 that these nine imply here (1 − 0.6277). Uganda's much higher realised rate is treated as **not** transferable to the others: those importations rode a specific medical-referral corridor with no South Sudanese or Rwandan analogue. Preparedness modifiers are evidence-based where the repository documents them and flagged as a **structural prior** otherwise (Zambia, Angola, Burundi, Republic of the Congo).

### 3.4 Underreporting — `forecasts/all/underreporting/2026-08-04_full.csv` (6 rows/country)

One reporting-rate distribution per country × metric, carried through the same quantiles into `underreporting_rate = 1 − r` and `underreporting_factor = 1/r`.

**Signals triangulated for DRC:**
1. **Observed vs expected CFR — now a much weaker signal than the prior run assumed.** Crude CFR among confirmed = 1 707/3 802 = **44.9 %**. The historical BDBV band, re-checked at source, is **40 % (2007 Uganda, 17/43 acute-phase-confirmed) to 50–58 % (2012 DRC Isiro: 50 % among confirmed ETC admissions, 34/59 = 58 % overall)** — not the 25–40 % used on 28 July. 44.9 % therefore sits **inside** the historical band, so the CFR excess implies only a small case-vs-death ascertainment gap: the adopted pair 0.590/0.655 implies CFR_true ≈ 44.9 % × 0.590/0.655 = **40.4 %**, at the bottom of the band. This signal is down-weighted accordingly.
2. **Community deaths and unswabbed bodies (the strongest signal).** 62.8 % of confirmed deaths in 20–26 July occurred outside designated treatment centres (WHO), and INSP records 56.5 % (1 Aug) and 60.9 % (2 Aug) of Ituri's confirmed deaths as community deaths; North Kivu has 209 of 285 cumulative confirmed deaths in the community and 48 % of its 2 Aug suspected cases were community deaths. Ituri swabbed only **34 of 71 death alerts (48 %) on 1 Aug and 60 of 99 (61 %) on 2 Aug**, with nine named refusals persisting (Nia-Nia 5, Mandima 2, Bunia 1, Nyankunde 1). This bounds death ascertainment below ~0.82.
3. **Contact-follow-up gaps.** National 79.2 % against a 95 % threshold; 2 062 Ituri contacts unseen with 76.5 % of them in three zones (Mangala 904, Bunia 552, Fataki 122); Kambala, Logo and Damas list **no contacts at all** although they carry cumulative cases; North Kivu 152 lost to follow-up and 915 never seen; Haut-Uele 66.7 %. Historically only 15–20 % of cases attach to a registered contact.
4. **Testing / laboratory constraint — improving in Ituri, worsening elsewhere.** Ituri positivity fell to 23–27 % on rising volume (good), but North Kivu's rose to 13.6–14.4 %, Haut-Uele has 1 of 13 laboratories and analysed four samples on 2 Aug, Tshopo reported no specimen at all, and INSP keeps "installation of proximity laboratories (Rwampara, Fataki, Bambu-mine, Boga, Mambasa)" as a ranked challenge with the stated impact "long confirmation delays and undetected transmission".
5. **Care-seeking and access barriers.** North Kivu occupancy 131.9 % with 2 of 11 CTEs and none of 36 transit centres to standard; Nizi CTE 278 %; four patients escaped on 1 Aug and two on 2 Aug; free-of-charge care still not implemented (the directive prohibiting payment and the contracting remain outstanding, monthly requirement US$2.21–3.98 m); insecurity; 140–142 infected frontline providers with 41–43 deaths; a displacement camp at Konga Konga with an IPC score of 19.4 %.
6. **Reporting completeness.** Ituri 13–16 of 32 health zones reporting burial data; North Kivu 25 of 34 (73.5 %); Tshopo no deck (2 Aug); Haut-Uele no alert slide; multiple internal inconsistencies (Ituri frontline cumulative regressing 142 → 140 in breach of INSP's own non-regression rule; laboratory breakdowns that do not tally).

**Adopted (reporting_rate).** DRC cases **0.590** (50 % 0.520–0.660; 90 % 0.420–0.750) → factor **1.69** (1.33–2.38); DRC deaths **0.655** (0.585–0.725; 0.485–0.815) → factor **1.53** (1.23–2.06). Both are **revised up** from 0.570/0.640 on two grounds — the CFR evidence is weaker than assumed (signal 1) and Ituri's testing has genuinely improved — but only modestly, because the epidemic's growth has moved to the provinces with the *worst* ascertainment (signals 4–6). No quantile reaches 1.0.

**Uganda.** The specification requires reporting_rate(Uganda) ≤ reporting_rate(DRC), and it is honoured at **every** quantile: cases **0.560** (0.470–0.640; 0.330–0.740), deaths **0.620** (0.520–0.705; 0.370–0.800). The substantive argument is the small-denominator blind-spot one: with only 20 confirmed cases a single missed 3-case chain moves ascertainment from 1.00 to 0.87, and Uganda's true cumulative burden includes any unrecognised importation into the thinner-surveillance West Nile/western border districts — a risk that has *increased* since the end-of-outbreak declaration stood down active BDBV case-finding. WHO's own records already carry **1 probable case and 1 probable death** alongside the 20/2 confirmed, i.e. a documented in-repo gap between confirmed and total. **Countervailing evidence, recorded for transparency:** 2 482 people tested for 20 confirmed cases (0.8 % positivity), all 831 listed contacts completed 21-day follow-up, two mobile border laboratories operational, 18 of 20 cases recovered and a CFR of 10 % *far below* the BDBV band — all of which indicate very good ascertainment *within* the detected clusters and would, on the CFR argument alone, place Uganda above DRC. The ordering is therefore imposed by specification; the honest response is the much wider interval (±0.205 at 90 % for cases, versus ±0.165 for DRC).

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-08-04_full.csv` (18 rows/country)

Cohort: the week ending **2026-08-02**. Fractions are of that week's *true* cases/deaths, so `unreported_this_week` = permanent undercount + recoverable delay, and the backfill over +1…+4 recovers only the second part.

**A structural change from the prior run.** `current_week_ending` now **equals** `anchor_date`, so the cohort week is complete in day-count terms (7 of 7 days; the prior run had 6 of 7). The remaining truncation is purely occurred-but-not-yet-reported and is estimated at φ = **0.900** for cases and **0.860** for deaths, from the documented mechanisms: samples pending analysis (North Kivu 5 analyses under way on 2 Aug, 44 on 31 Jul; Haut-Uele 17 received / 8 analysed), provincial→national harmonisation (**Wanie-Rukula's 7th Tshopo case of 29 July is still excluded from the cumulative** — a currently unreported confirmed case, in writing; Haut-Uele deaths harmonised +7 then +4; North Kivu reclassified +6/−1 cases and +14/+2 deaths), and non-reporting units (Tshopo no deck, Haut-Uele no alert slide, North Kivu 25 of 34 zones, Ituri 16 of 32 on burials). φ is lower for deaths because death confirmation needs a post-mortem swab plus laboratory turnaround plus provincial consolidation, and death harmonisations appear in almost every sitrep.

**DRC cases.** Currently reported = φ·ρ = 0.900 × 0.590 = 0.531 of truth → **unreported_this_week = 0.469**. Recoverable = (1−φ)·ρ ≈ 0.057, spread with a fast-decaying shape **0.032 / 0.014 / 0.007 / 0.004**. Residuals 0.437 / 0.423 / 0.416 / **0.412**, landing just above the permanent undercount 1 − 0.590 = 0.410. Identity: 0.469 − (0.032+0.014+0.007+0.004) = 0.412 ✓.
**DRC deaths.** φ = 0.860, ρ = 0.655 → currently reported 0.563 → **unreported_this_week = 0.437**; recoverable 0.090 with shape **0.048 / 0.024 / 0.012 / 0.006**; residuals 0.389 / 0.365 / 0.353 / **0.347** against a permanent 0.345 ✓. The larger recoverable share for deaths is exactly what the repo shows: 31 of the 270 reported deaths in the cohort week (11.5 %) were retrospective attachments.
**Uganda.** With effectively zero incidence in the cohort week and the outbreak declared over, the quantity is conditional: *if* a chain existed this week, how much of it is visible? Detection would come from a severe case presenting or a non-trauma-death alert rather than from active follow-up of a known chain (no contacts under follow-up), so φ is lower (0.780 cases, 0.800 deaths), backfill is slower and flatter (cases 0.045/0.036/0.024/0.014), and the intervals are far wider (90 % 0.372–0.755 for `unreported_this_week`). Residuals reach 0.444 (cases) and 0.383 (deaths) against permanents of 0.440 and 0.380 ✓.

Delay-shape uncertainty is carried as multiplicative factors on each incremental fraction (50 %: ×0.62–1.45; 90 %: ×0.32–2.30), consistent with the large delay-distribution uncertainty documented in the nowcasting literature. Residual quantiles pair a high initial undercount with slow backfill and are **floored at the matching quantile of §3.4's `underreporting_rate`** — the residual can never fall below the permanent shortfall — which is why several lo90 residuals sit exactly on that floor.

---

## 4. Cross-deliverable reconciliation

| Link | Check | Outcome |
|---|---|---|
| **Numbers ↔ turning points** | Same 200 000-draw ensemble; regimes are the classification of the *same* latent paths that produce the medians and intervals. | Coherent **by construction**. The median path is **flat** (weekly new 536 → 528 → 532 → 546), and the specification's rule for a flattening median — "meaningful plateau/peak_decline" — is met: plateau 0.07 → 0.21 and peak_decline 0.04 → 0.13, both materially above the prior run's values. Because the flatness is a *composition* of a falling Ituri and a rising North Kivu, `reacceleration` is simultaneously meaningful (0.03 → 0.20). **No turning point is imposed on the central path**: peak_decline never exceeds 0.13, so the median is not bent downward. Conversely `continued_trend` stays modal (0.86 → 0.46), matching a median that neither grows nor collapses. |
| **Numbers ↔ turning points (deaths)** | Death regime change ≤ case regime change at the same horizon. | 0.05/0.14/0.29/0.43 (deaths) vs 0.14/0.31/0.44/0.54 (cases) — strictly lower at all four horizons. It arises from the lagged death flow plus an explicit lag-attenuation factor s = 0.62/0.78/0.88/0.94, is capped at 0.95·A_cases/A_deaths, and is re-checked by a repair loop *after* 2-dp rounding. |
| **Numbers ↔ underreporting** | Wider underreporting → wider numbers intervals; the CFR path must match the case-vs-death ascertainment gap. | The reporting-rate 90 % interval spans −29 %/+27 % around its median; the +4 cumulative-case 90 % interval spans −12 %/+19 %, and the +4 weekly-new interval −60 %/+99 %. The projected cumulative CFR (44.9 → 47.8 %) is consistent with reporting_rate(cases) 0.590 < reporting_rate(deaths) 0.655, implying CFR_true ≈ 40.4 % — inside the marginal-CFR prior [0.335, 0.650] and at the bottom of the re-checked BDBV historical band (40–58 %). Because the CFR-based signal is now *weak*, the ascertainment gap is narrower than the prior run's and the forecast CFR rise is correspondingly gentler (+0.7 points/week rather than the +4 points/week observed through July). |
| **Late reporting ↔ underreporting** | `still_unreported_+4` same order as, and typically ≥, `underreporting_rate`; no double counting. | DRC cases 0.412 ≥ 0.410; DRC deaths 0.347 ≥ 0.345; Uganda cases 0.444 ≥ 0.440; Uganda deaths 0.383 ≥ 0.380 — and now enforced at **every quantile and every horizon**, not just the median. Each residual is constructed *as* the permanent undercount plus a small unrecovered tail, so the backfill (0.057–0.121) is counted once, in §3.5 only. |
| **Late reporting ↔ numbers** | Large `unreported_this_week` → widen near-term intervals; read a recent dip cautiously. | `unreported_this_week` = 0.469 (cases) is large, and the +1 weekly-new 90 % interval is correspondingly wide (356–820 around 536, −34 %/+53 %). More important, the **recent dip is read cautiously in three concrete ways**: (i) the routine retrospective add-on ×1.020 on cases and ×1.05 on deaths keeps the median from tracking the raw dip; (ii) the *Ituri rebound* scenario carries 0.14 weight, explicitly encoding "the fall is a reporting artefact", and Ituri's central decline rate is held at −2.4 %/day rather than the −4.0 %/day the week-over-week ratio implies; (iii) the 22 July harmonisation is re-injected as a 0.22/week lump so that the possibility of a large upward revision is priced into the upper tail. |
| **Spillover ↔ the rest** | Same affected set, anchors and hotspot reads; rising numbers or reacceleration near a border lift that neighbour. | Affected set {DRC} and anchor 2026-08-02 are shared. Because §3.1's median incidence path is now **flat**, the spillover hazard weights are near-uniform (1.00/0.99/0.99/1.02) instead of the prior run's rising 1.30/1.40/1.55/1.70 — the flattening propagates directly into the horizon profile. The North Kivu acceleration that drives §3.2's `reacceleration` is the same read that **lifts Rwanda 0.085 → 0.095**; the cooling of the Ariwara–Aru–Mahagi corridor that helps flatten §3.1 is the same read that **lowers South Sudan 0.170 → 0.155**; Tshopo's new Wanie-Rukula zone lifts the Republic of the Congo; South Kivu's re-entry into case management lifts Burundi. One hotspot read, used four times. |
| **Uganda internal (three-way)** | §3.1 P(≥1 new confirmed case) = §3.3 Uganda `imported_case` = §3.2 case-side `any_substantial_change`. | 0.072/0.142/0.206/0.268 in §3.1 **and** §3.3 (the same array in the code) versus 0.09/0.15/0.21/0.27 in §3.2 — equal up to the 0.01 interior floor on `peak_decline` and 2-dp rounding. Uganda cannot simultaneously be a source country and a spillover target, and it is treated as a target throughout. |
| **Affected-set consistency** | Uganda's exit from the affected set must show up in every file. | `source_countries = DRC` in the spread file; Uganda appears there as a neighbour; its numbers rows have zero medians driven purely by the re-importation hazard; its turning-point regimes are defined off a zero baseline with the outbreak *closed*; and §3.4/§3.5 explicitly note that the end-of-outbreak declaration stood down active BDBV case-finding, which is *why* Uganda's φ and reporting rate stay below DRC's. |

---

## 5. Self-check summary

* **Interval ordering** `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` verified on every row of every CSV.
* **Numbers** — 32 rows, 16 per country; all non-negative integers; cumulative median = anchor + Σ weekly-new medians **exactly** for both countries and both metrics; cumulative lo90 ≥ anchor everywhere; implied cumulative CFR 0.459–0.478 (asserted inside [0.40, 0.55]); every `hi90` strictly positive, including Uganda's ~0 medians.
* **Turning points** — 80 rows, 40 per country; the four regimes sum to 1.00 at 2 dp; `any_substantial_change = reacceleration + plateau + peak_decline` and `continued_trend + any_substantial_change = 1` exactly; every probability strictly interior in [0.01, 0.96]; death change ≤ case change at all four horizons for both countries; no monotonicity imposed.
* **Spillover** — 88 rows = 8 × 10 neighbours + 8 ANY; non-decreasing across +1…+4 for both events and all eleven rows; `local ≤ imported` everywhere; `max_i p_i ≤ ANY ≤ Σ_i p_i` at every horizon and both events; all probabilities strictly interior (0.001 floor).
* **Underreporting** — 12 rows, 6 per country; `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` at matching quantiles with lo/hi correctly inverted (checked to 5e-4 / 5e-3); Uganda ≤ DRC at every quantile; no reporting_rate reaches 1.0.
* **Late reporting** — 36 rows, 18 per country; `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` to 1.5e-3 and `unreported_this_week = Σ late_report + still_unreported_+4`; `still_unreported` non-increasing; all fractions in [0, 1]; residual ≥ `underreporting_rate` at every quantile and horizon.
* **Shared frame** — the (`forecast_date`, `anchor_date`, `days_from_anchor`, `horizon`, `horizon_date`) tuples are **set-identical** across numbers, turning_points and spread: (+1, 7, 2026-08-09), (+2, 14, 2026-08-16), (+3, 21, 2026-08-23), (+4, 28, 2026-08-30), all with forecast_date 2026-08-04 and anchor_date 2026-08-02; the two nowcast files carry the same forecast_date/anchor_date, and `current_week_ending = 2026-08-02`.
* All of the above is asserted in `validate()`; the run prints `VALIDATION: all checks passed`.

---

## 6. What changed since the 2026-07-28 run, and why

| Item | 2026-07-28 | 2026-08-04 | Reason |
|---|---|---|---|
| **Prior forecast vs outcome** | +1 (2026-08-02) median **4 031** cases / **1 768** deaths, 90 % [3 739–4 444] / [1 617–2 000] | realised **3 802 / 1 707** | The prior over-shot cases by 6.0 % and deaths by 3.5 %; both realised values fell inside the 90 % band but in its lower quarter. This is the direct calibration evidence for the downward revision. |
| **Affected set** | DRC + Uganda (contained but not closed) | **DRC only**; Uganda becomes the 10th neighbour | Uganda's MoH declared the outbreak over on 2026-07-28 (Africa CDC briefs 71, 74, 75, 76). A closed chain does not count. |
| **Growth read** | r₀ ~ N(0.0310, 0.0095), ×1.24/week, Rt ≈ 1.55; single-component | two-component: Ituri −2.4 %/day (×0.85/wk), extension +3.0 %/day (×1.23/wk); national ×0.945/wk, Rt ≈ 0.86 | Organic weekly cases 567 → 535; Ituri positivity halved on rising throughput while North Kivu doubled its alert flow and passed 400 cases. The prior's single national growth rate can no longer represent both provinces. |
| **+4 cumulative cases** | 6 961 (at 2026-08-23) | **5 944** (at 2026-08-30) — and 5 398 at 2026-08-23, i.e. **−22 %** on the same date | the plateau |
| **Turning points (cases)** | any 0.15/0.25/0.29/0.32; peak_decline ≤ 0.11 | any 0.14/0.31/0.44/0.54; peak_decline to 0.13, plateau to 0.21, reacceleration to 0.20 | with the current regime already near-flat and two provinces diverging, the national growth rate is far more likely to move; `continued_trend` still modal throughout |
| **Underreporting (DRC)** | cases 0.570, deaths 0.640 | **cases 0.590, deaths 0.655** | the historical BDBV CFR band was re-checked at source and is **40–58 %**, not 25–40 %, so 44.9 % is inside it and the CFR-excess signal for case underreporting largely disappears; Ituri's testing also improved. Tempered by the epidemic moving into the worst-ascertained provinces. |
| **Late reporting** | `unreported_this_week` 0.560 (cases) with 6 of 7 days in hand | **0.469** with 7 of 7 days in hand | `current_week_ending` now equals `anchor_date`, so day-count truncation is zero and only occurred-but-not-yet-reported remains |
| **Spillover** | ANY(9) = 0.370 | ANY(10) = **0.541**; ANY(9 excl. Uganda) = 0.372 | Uganda added as a neighbour at 0.268. Within the nine: South Sudan 0.170 → 0.155 (northern corridor cooled), Rwanda 0.085 → 0.095 (North Kivu accelerating), Burundi 0.042 → 0.048 (South Kivu re-entered case management), Republic of the Congo 0.028 → 0.032 (Wanie-Rukula), CAR 0.038 → 0.042 (Haut-Uele extension), Kenya 0.036 → 0.032 (Uganda's outbreak over). |
| **Horizon geometry** | `+1` spanned 8 days (anchor 25 Jul, week-ending 2 Aug) | all four horizons span exactly 7 days | the anchor is itself a Sunday week-ending this run |

---

## 7. Principal risks to this forecast

1. **The plateau may be a reporting illusion.** Ituri's fall coincides with falling reporting completeness (16 of 32 health zones on burials; three zones listing no contacts despite cumulative cases; Bunia at 22.0 % and Nyankunde at 12.7 % follow-up on 30 Jul). If so, reported cases stay flat while transmission continues, `plateau` scores as correct for the wrong reason, and §3.4's underreporting is too optimistic. This is the single largest risk and is priced as the 0.14-weight *Ituri rebound* scenario.
2. **North Kivu may be at the start of an Ituri-shaped curve.** A 68.8 % CFR, 209 of 285 deaths in the community, 48 % of suspected cases arriving as community deaths, 132 % occupancy, 2 of 11 CTEs to standard and an alert flow that doubled in one day describe an epidemic detected far too late. If North Kivu grows at +5 %/day rather than +3 %, the +4 cumulative runs toward hi90 (~7 100).
3. **The two-week decline may be real and steeper than modelled.** The 10-day fit implies ×0.65/week (Rt 0.31). It is excluded from the 90 % band; if it is right, the +4 cumulative would fall below 5 000.
4. **Further database harmonisations** can move the cumulative by hundreds in a day (272 cases/174 deaths on 22 July alone). Modelled as a 0.22–0.26/week lump, but the size is genuinely uncertain, and Wanie-Rukula's case is *already* known to be missing from the cumulative.
5. **Uganda's declaration is only six days old.** A single confirmed re-importation would re-open the affected set, invalidate the `source_countries = DRC` framing of §3.3, and move Uganda's numbers rows off their zero medians. Its probability inside this window is 0.268.
6. **South Sudan's and Haut-Uele's weak detection cut both ways** — they raise true importation risk while lowering the probability that an importation is *confirmed* inside the window. Every spillover figure here is a **confirmed-case** probability, not an infection probability.
