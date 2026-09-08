# Cross-border BDBV spillover-risk forecast — 2026-09-08

**Forecast date:** 2026-09-08 (Tuesday)

**Source (affected) country:** **DRC only.** The task framing names "DRC + Uganda", but the
repository is unambiguous that Uganda's outbreak is over. `spread_summary.json` carries Uganda with
status `ended`, `first_case_date` 2026-05-15 and `last_confirmed_case_date` **2026-06-21**; Uganda's
Ministry of Health declared the outbreak over on **2026-07-28** (Africa CDC executive briefs, and
Africa CDC's brief No. 105 on the data of 31 August 2026 reiterates that "DRC is the only active
outbreak setting, Uganda's outbreak having been declared over on 28 July 2026"); the Uganda
dashboard's own metadata is frozen at 2026-07-28 ("Updated 42 days ago"). The newest WHO external
situation report in the repo — **report 15, data as of 2026-08-23**, new this week — records
**38 consecutive days without a new confirmed case** since the last patient was discharged on
2026-07-16, all contacts closed out. Per the standing instruction to adjust the set if the affected
set changes, Uganda stays out of the source set and remains a **forecast target** at risk of
*re*-introduction (§2). This matches the 2026-08-04, 08-11, 08-18, 08-25 and 09-01 runs, so
`source_countries` = `DRC` in every row.

**Anchor:** **2026-09-05 — 6 604 cumulative laboratory-confirmed cases and 3 175 confirmed deaths
in DR Congo** (case fatality 48.1%), INSP situation report **N°114** for the **reporting day of
5 September 2026**
(`https://insp.cd/sitrep-n114-mvebdb-06-09-2026/`, `SitRep_MVEBDB_114_05_09_2026.pdf`), which is
also the last row of `data/processed/DRC_numerical_data_daily.csv`. **No reconciliation was needed
this run** — unlike the 2026-09-01 run, every CSV row from 2026-08-31 to 2026-09-05 (6 186 / 6 250 /
6 342 / 6 436 / 6 522 / 6 604 confirmed; 3 007 / 3 039 / 3 072 / 3 095 / 3 134 / 3 175 deaths)
matches INSP N°109–N°114's own text as quoted verbatim in `spread_summary.json`, and the
`insp_fallback` record in `DRC_numerical_data_daily_metadata.json` for N°114 carries
`values: {}`, i.e. the grid fallback was not used. The series is monotone throughout.

The anchor is a **Saturday**, so a one-day partial bucket (Sunday 2026-09-06) sits between the
anchor and the +1 reporting week; §3(a) handles it explicitly.

**Horizons:** weekly WHO AFRO / INSP reporting week-endings, **Sunday** — verified: every `AfroWHO`
data-as-of date in `data/context-summaries/context_summary.json` from 2026-05-24 to **2026-08-23**
is a Sunday. **+1 = 2026-09-13 (8 d from anchor), +2 = 2026-09-20 (15 d), +3 = 2026-09-27 (22 d),
+4 = 2026-10-04 (29 d).** Probabilities are **cumulative** — the chance the event is observed by the
end of the week ending `horizon_date`.

**Output:** `forecasts/spread/2026-09-08_full.csv` (88 rows = 10 neighbours × 2 events × 4 horizons
+ 8 `ANY_NEIGHBOUR` rows).

**Model script:** `scripts/forecast_spread_2026-09-08.py` — reproduces the CSV and prints every
diagnostic quoted below, including the falsification checks and the full self-check, which it
executes against the file it has just written.

**Prior runs:** `forecasts/spread/2026-07-28_full.csv` … `2026-09-01_full.csv` and their reasoning
files — used as priors and compared against throughout; §7 lists every place my view changed and
why, §0 records how the priors are tracking.

---

## 0. How the prior forecasts are tracking

| prior run | horizons now closed | forecast (`ANY_NEIGHBOUR` imported) | outcome at this anchor |
|---|---|---|---|
| 2026-07-28 | +1 … +4 (08-02 → 08-23) | 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +4 (08-09 → 08-30) | 0.16 / 0.29 / 0.41 / 0.52 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 … +4 (08-16 → 09-06) | 0.20 / 0.34 / 0.46 / 0.56 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 … +3 (08-23 → 09-06) | 0.19 / 0.34 / 0.46 | **no importation anywhere** ✔ |
| 2026-08-25 | +1 … +2 (08-30, 09-06) | 0.18 / 0.33 | **no importation anywhere** ✔ |
| 2026-09-01 | +1 (09-06) | 0.15 (Uganda 0.08) | **no importation anywhere** ✔ |

The 2026-08-11 run's four-horizon window has now closed out in full with the event not observed.

**Not a single laboratory-confirmed BDBV case has been detected in any neighbouring country.** A
programmatic scan of all four summary files (`context`, `spread`, `npi`, `pharma`) for every
neighbour name paired with importation, confirmed-case, suspected-case or alert language returns
nothing new: the only non-DRC country records in `spread_summary.json` remain **Uganda**
(`ended`, last case 2026-06-21), **France** (2026-06-24, `ended`) and **Germany** (medevac,
`active`); the last two are not land neighbours. The low-probability side of this forecast has now
been correct seven times running — individually weak evidence, but it accumulates, and §3(d)
carries it as an explicit falsification constraint.

**Where the prior run's source-pressure projection missed — in the other direction this time.** It
projected **513** confirmed cases for the week ending 2026-09-06. Six of that week's seven days are
observed at this anchor and sum to **504**; completing the Sunday gives an estimated **574**
(§3(a)). That is a **−10.6% under-projection**, the first time the projection has been too low.
The fitted weekly growth ratio, which had fallen 1.083 → 1.032 → 0.988 over the three previous
runs, comes back up to **0.995**, and four-week exposure rises **2 031 → 2 297 (+13.1%)**. **The
two-week decline has stalled.**

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; weekly incidence; day-of-week pattern; growth fit; the anchor | 2026-09-05 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP series; the `insp_fallback` record for N°114 (`https://insp.cd/sitrep-n114-mvebdb-06-09-2026/`) confirming the 09-05 row was **not** a grid fallback; the 47 `github_parser_conflicts` and 16 `insp_gap_fallbacks` used to audit earlier rows | 2026-09-06 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened, 3 525 persons tested | dashboard as of 2026-07-28 (still the newest; metadata: "Updated 42 days ago") |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case **2026-06-21**; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, last confirmed case 2026-09-05; Uganda `ended`); INSP N°109–N°114 verbatim, incl. daily provincial splits; **Kayna (North Kivu) newly affected 2026-09-04**; **Lubero reactivated with confirmations on 08-31, 09-01, 09-02, 09-04 and 09-05**; **Mahagi moved from `active` to `silent`**; Wanie-Rukula (Tshopo) moved to `silent`; per-zone last-confirmed-case dates for all 72 DRC records; realized exportation pathways (Uganda, France, Germany) | INSP 2026-09-06 / AfricaCDC 2026-09-04 / WHO 2026-08-23 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels incl. the **Rapid Risk Assessment as of 2026-08-20**; WHO/Africa CDC preparedness tiering and the **nine** repeat readiness assessments (Uganda added 08-23); named cross-border corridors; PoE traveller volumes and reporting completeness; the alert-volume volatility; the Bangui cross-border meeting; the Bobagata (Ganga, Bas-Uélé) mass mourning gathering of 2026-09-01; Monga/Dingila risk-communication activity | INSP 2026-09-05 / AfricaCDC 2026-09-04 / WHO 2026-08-23 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation, alert locations and handling, body interceptions, screening refusals by province; the **payment strike** spreading through Ituri's points of control; Bas-Uélé's new PK3 Ango / PK5 Dakwa points of control; Uganda's PoE measures, PLFs, border closure and travel restrictions; the 18 countries with travel measures | INSP 2026-09-06 / WHO 2026-08-23 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** (Oxford ChAdOx1 BDBV Phase I, first participant 2026-07-24, ~620 000 doses stockpiled; Moderna mRNA-1469 Phase I in Canada); WHO's restated guidance that ERVEBO **should not** be used programmatically for BDBV; the compassionate ERVEBO campaign (**1 834 vaccinated: 1 375 in Tshopo, 459→500 in Bas-Uélé's Buta zone**, extended to high-risk contacts, **stockout at Buta on 09-05** with resupply en route from Kisangani); 16 high-risk contacts on post-exposure prophylaxis at Buta (10) and Ganga (6); North Kivu's campaign still only "in preparation" (last update 2026-08-19) | INSP 2026-09-06 / WHO 2026-08-23 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| WHO, *Rapid risk assessment — Ebola (Bundibugyo virus disease), DRC, Uganda and countries with land borders adjoining countries with documented BDBV detection*, **v3, 06 June 2026** | https://cdn.who.int/media/docs/default-source/_sage-2026/who-rapid-risk-assessment-ebola-bundibugyo-virus-disease--democratic-republic-of-the-congo--uganda--and-countries-with-land-borders-adjoining-countries-with-documented-bdbv-detection-v3.pdf | 2026-09-08 (**text extracted and re-verified verbatim this run**) | **method**: WHO's own framework for the land-border-neighbour class. Overall risk **High**, confidence **Moderate** (DRC Very High, Uganda High, rest of Africa Low, Global Low). It names exactly three drivers, quoted verbatim: (i) *"Sustained population mobility across porous borders linked to cross-border trade and mining activities, combined with operational constraints resulting from insecurity, displacement, and limited healthcare access, increase the risk of continued transmission and hinder outbreak control measures."* (ii) *"Insufficient laboratory capacity, coupled with limited experience in BVD surveillance, case management, infection prevention and control, contact tracing, and outbreak response, may reduce the ability of some neighbouring countries to rapidly detect and contain imported cases."* (iii) *"Variable levels of readiness for community engagement, community-based surveillance, social listening, rumor management and community feedback systems may limit the ability of some neighbouring countries to rapidly identify, understand and respond to community concerns following an imported case."* Driver (ii) is the explicit warrant for this model's **detection asymmetry** (§3(e)). Used for structure only — it is older than the repo evidence and no figure is taken from it. |
| Chamla D, Belizaire MRD, Fernandes Co I, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY. *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo, and its implications for preparedness: a recalibrated stochastic modelling study.* Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext · https://pubmed.ncbi.nlm.nih.gov/42349475/ · press summary https://www.eurekalert.org/news-releases/1133585 | 2026-09-08 | **method validation and external cross-check.** Full text remains inaccessible (403), but the abstract/press material describe exactly this model's object: a stochastic **SEIRD ensemble** calibrated to the confirmed-case series (anchored on 598 cumulative confirmed cases at 2026-06-08, simulation filtering with a ±30% window) with a **linked daily-hazard spillover model** in which importation risk is *"modelled as a daily Poisson hazard driven by calibrated infectious prevalence, country-specific cross-border mobility, point of entry detection sensitivity, and travel-while-infectious parameters"*. Reported **12-week** importation probabilities: **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%**. Used for structure and for the ordering cross-check in §9; **no number of mine is taken from it** (see §9 for why its South Sudan figure is already contradicted by the observed record). |
| Commentary: *Can stochastic modelling predict cross-border spread of the Bundibugyo Ebola virus outbreak in Africa?* Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00352-X/fulltext | 2026-09-08 (inaccessible, 403) | attempted; not used |
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-09-08 (re-verified) | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26), 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8):1402–8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-09-08 (re-verified) | branching-process framework for P(onward transmission \| introduction) using final-size distributions; introduction-specific reproduction numbers (**travellers R = 2.9**, **medevac R = 0.05**, **locally acquired under control Rc = 0.3**); the finding that identifying incoming patients reduces risk more than reducing transmission from identified patients |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | 2026-09-08 (re-verified) | **method**: Poisson "≥1 importation" formulation on a per-traveller rate — *"approximately one importation per 23 000 travellers (90% UI: 13 000–54 000)"* leaving the outbreak region; worked example *"0.45% (90% UI: 0.20%–0.85%)"* for 100 travellers over 11–25 June 2026. Used only as an order-of-magnitude sanity bound (§3(d)) |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | 2026-09-08 (re-verified) | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural findings that **neighbours account for ~85% of estimated continental risk**, the elevated-risk set (South Sudan, Rwanda, Kenya, Tanzania, Zambia, Ethiopia, Burundi, Angola, South Africa, CAR, Nigeria) and that these differ markedly in health-system capacity and preparedness |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-09-08 (re-verified verbatim) | historical spillover precedent: **Kivu 2018–2020** — 3 470 cases, 2 287 deaths (66%), and *"In 2019, four cases confirmed in Uganda were attributed to cross-border movement from DRC"* → **4 imported cases into Uganda and zero into every other neighbour**; **Nigeria 2014** 20 cases (onward transmission), **Mali 2014** 8 cases, **Senegal 2014** 1 case with *"no additional cases"*; the two prior BDBV outbreaks (**Uganda 2007** n = 131, 42 deaths, contained within Bundibugyo district; **DRC 2012** n = 62, 34 deaths, no cross-border spread) |
| medRxiv, *Shifting patterns of importation risk of Bundibugyo Ebola virus disease to Europe under outbreak expansion scenarios* | https://www.medrxiv.org/content/10.64898/2026.05.31.26354511v1 | 2026-09-08 | structural only: IATA origin–destination passenger flows under six expansion scenarios (including transmission reaching Juba, Kampala, Kigali, Kinshasa). Abstract only; no parameter taken |
| Network-based modelling of BDBV importation into Uganda using IOM DTM flow data (medRxiv preprint) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | 2026-08-18 (carried) | structural prior on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

---

## 2. Frame

### The source set: Uganda is not a source

`spread_summary.json` records **Uganda's status as `ended`**. **Therefore `source_countries` =
`DRC`** (single value, no `;`), and Uganda is a forecast target: any confirmed case in Uganda now
constitutes a **re-introduction**, which is exactly the event `imported_case` is defined to capture.

`spread_summary.json` records **DRC as `active`**, and at this anchor as **six** affected
provinces — Ituri **28/36**, North Kivu **16/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34 and
Bas Uélé 3/11 — **61 of 151 health zones (40.4%)** and 246 of 3 104 health areas (7.9%)
(INSP N°114, 2026-09-05). INSP's key messages for 2026-09-05 put Ituri at **80.6% of cumulative
confirmed cases and 59.8% of the day's new cases**, with **North Kivu at 37.8% of the new cases and
a high lethality**.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment below is
evidence-based or explicitly labelled a structural prior.*

**On Uganda.** The task's neighbour list omits Uganda because it lists Uganda as an affected source
country. Since the repository puts Uganda's outbreak in the past, Uganda moves out of the source set
and into the neighbour set, exactly as in the five previous runs. It is the single highest-risk
neighbour.

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour, for the same reasons as the previous five runs: dropping a country between
runs breaks comparability with six prior CSVs, and its exposure is real and repo-documented (Nairobi
is one of WHO's logistics hubs for this response; WHO assessed Kenya's designated isolation units
and finalised SOPs *specifically for an importation event* on 2026-07-12; Kenya is among the nine
countries with a completed repeat readiness assessment). Its probabilities sit in the lower half of
the differentiated group precisely because it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24 — an ALIMA intensive-care physician who had worked
  five weeks in Bunia; recovered, no secondary transmission) and **Germany** (medevac of a
  humanitarian logistics worker infected in Bunia to Frankfurt, reported 2026-07-12) appear as
  country records in `spread_summary.json` but are **not land-border neighbours** and are excluded
  per spec. They are used only as evidence that the responder-travel exportation pathway is
  *realized*, which informs Kenya's coefficients.
* **Ethiopia** is on WHO's Priority 2 list and in Fanelli et al.'s elevated-risk set, but borders
  neither DRC nor any affected country, and is excluded.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk to
  neighbours only; it contains no forecast for the affected country itself.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process establishment**
term — the same structure as the 2026-08-04, 08-11, 08-18, 08-25 and 09-01 runs, so the runs are
directly comparable, and the same object the *Lancet Infect Dis* recalibrated study describes as a
"linked daily-hazard spillover model … driven by calibrated infectious prevalence, country-specific
cross-border mobility, point of entry detection sensitivity, and travel-while-infectious
parameters" (§1). Script: `scripts/forecast_spread_2026-09-08.py`.

### (a) Source pressure — and the partial week

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences:

| week ending | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | **09-06** |
|---|---|---|---|---|---|---|---|---|
| new confirmed | 460 | 839 | 540 | 579 | 640 | 563 | 516 | **504 over 6 of 7 days** |
| adjusted / completed | 460 | **535.5** | 540 | 579 | 640 | 563 | 516 | **573.7 (est.)** |

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in one day, footnoted by INSP as not reflecting 24-hour
notifications only); that day is replaced by the median of the week's other six days, giving 535.5 —
the same adjustment as the five previous runs, kept for comparability. It sits outside the fitting
window.

**Completing the partial week.** The anchor is Saturday 2026-09-05, so six of the seven days of the
week ending 2026-09-06 are observed (86 / 64 / 92 / 94 / 86 / 82 = **504**). Sundays run low: the
five observed Sundays contributed 54, 87, 76, 70 and 59 confirmations, i.e. a mean of **0.851** times
their week's daily mean. Solving `504 = m·(7 − 0.851)` gives a daily mean of 82.0, a **full week of
573.7** and a **Sunday 09-06 of ≈ 69.7**. That estimate is used both to complete the fitting series
and as the one-day residual bucket added to horizon +1. (It is an estimate, not an observation, and
is flagged in §9.)

**The decline has stalled.** Weekly ratios: 579/540 = 1.072, 640/579 = 1.105, 563/640 = 0.880,
516/563 = 0.917, **573.7/516 = 1.112**. A log-linear fit to the six weeks 2026-08-02 → 2026-09-06
gives a weekly growth ratio of **0.9951** (against 0.9882 last week, 1.0318 the week before), damped
by an exponent of **0.55** → **0.9973**; the fitted level at the last week is **560.5**.
*Cross-check:* fitting the five complete weeks only (excluding the estimated 09-06) reproduces last
week's 0.9882, so the entire change in the fitted ratio is attributable to the new week.

*The damping exponent is held at 0.55* (**structural prior**, unchanged since 2026-08-11). With a
fitted ratio of 0.995 it changes the four-week total by under 1%. Holding it constant removes the
pattern of refitting a smoothing parameter to a single week's error.

Projection: **559.0, 557.5, 556.0, 554.5** confirmed cases in weeks +1…+4, plus the **69.7**
residual for 2026-09-06 which falls inside the +1 window. **Total four-week exposure = 2 297
confirmed cases** (against 2 031 in the prior run, **+13.1%**). This is the dominant upward force in
the run.

*Corroborating evidence that the stall is real rather than a reporting artefact:* daily
confirmations ran 86 / 64 / 92 / 94 / 86 / 82 over 08-31 → 09-05, and the four days 09-02 → 09-05
averaged **88.5/day** (a 620/week equivalent) — above my projection, so if anything the projection is
conservative (§9). Geographic expansion has resumed: **Kayna (North Kivu) became the 61st affected
health zone on 09-04**, and **Lubero**, which had been 28 days quiet at the last anchor, confirmed
on five of the six days 08-31 → 09-05. *Against it:* national alert volume is violently volatile
(1 628 → 2 445 on 08-31, +50.2%, which INSP itself flagged as *"requiring a verification of the
completeness and of the temporal scope of the reporting"*; then 1 705 → 2 610 → 1 792 → 2 144 →
1 628), so the daily epidemiological picture is noisier than usual.

### (b) Province split of the source pressure

Realized daily provincial splits of new confirmations over the six reporting days
2026-08-31 … 2026-09-05 (INSP N°109–N°114, quoted verbatim in `spread_summary.json`; Africa CDC
executive briefs corroborate 09-02 → 09-04):

| reporting day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | total |
|---|---|---|---|---|---|---|
| 2026-08-31 | 49 | 32 | 5 | 0 | 0 | 86 |
| 2026-09-01 | 39 | 20 | 4 | **1** | 0 | 64 |
| 2026-09-02 | 60 | 25 | 5 | **2** | 0 | 92 |
| 2026-09-03 | 60 | 25 | 9 | 0 | 0 | 94 |
| 2026-09-04 | 53 | 31 | 2 | 0 | 0 | 86 |
| 2026-09-05 | 49 | 31 | 2 | 0 | 0 | 82 |
| **total** | **310 (61.51%)** | **164 (32.54%)** | **27 (5.36%)** | **3 (0.60%)** | **0 (0.00%)** | **504** |

Against the previous four windows (08-04…07: Ituri 78.5%, NK 12.8%, HU 8.1%; 08-08…15: 75.7 / 17.1 /
6.6; 08-16…22: 72.8 / 20.8 / 6.0 / 0.18 / 0.18; 08-24…30: 70.0 / 20.9 / 7.95 / 0.78 / 0.39):
**Ituri has now given up share in five successive windows** (78.5 → 75.7 → 72.8 → 70.0 → **61.5**),
**North Kivu has surged** (20.9 → **32.5%**, and INSP's own key messages put it at 36.0% of new cases
on 09-04 and **37.8%** on 09-05, i.e. still rising), **Haut-Uélé has fallen back** (7.95 → **5.36%**),
Tshopo roughly held, and **Bas Uélé recorded no confirmed case at all**.

Shares used, continuing Ituri's decline, damping North Kivu slightly below its realized level at +1
(a six-day window is noisy) and letting it drift up toward the 09-04/09-05 reading, and keeping a
small non-zero Bas Uélé term (**structural prior**; the columns are normalised in code):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.622 | 0.615 | 0.608 | 0.601 |
| North Kivu | 0.315 | 0.320 | 0.325 | 0.330 |
| Haut-Uélé | 0.055 | 0.056 | 0.057 | 0.058 |
| Tshopo | 0.0055 | 0.0055 | 0.0055 | 0.0055 |
| Bas Uélé | 0.0025 | 0.0030 | 0.0035 | 0.0040 |
| South Kivu | 0 | 0 | 0 | 0 |

**This province re-weighting, not the exposure increase, is what moves the neighbours relative to
one another this week.** North Kivu's share rising ~50% while Haut-Uélé's falls ~31% and Bas Uélé's
falls ~55% is why Rwanda and Burundi rise, South Sudan falls, and CAR falls hardest.

### (c) Two off-share exposure terms

**South Kivu — closed, still reporting-dark, cut again.** The province has recorded **no confirmed
case since 2026-05-29** (**99 days** at the anchor), both the province and Miti-Murhesa carry status
`ended` in `spread_summary.json`, and it reports no active contact. Against that, its reporting
blackout has if anything worsened: `context_summary.json` records that South Kivu **transmitted no
alert data at all on 1, 3 and 5 September 2026** and **no report whatsoever on 3 September** (all
alert indicators "not available", no patient-movement or bed-occupancy data published), its
point-of-entry reporting completeness is stuck at **55.5%**, and `npi_summary.json` records that the
**Kavimvira, Kalundu Port SNCC and Baraka points of entry still have no isolation facility** while
8 000–9 700 travellers a day pass its Uvira crossings. Absence of evidence is weak evidence here, so
the residual cluster term is cut only from [0.80, 0.25, 0.10, 0.05] to **C = [0.60, 0.20, 0.08,
0.04]** confirmed-case-equivalents per week. The magnitude is a **structural prior**; the closure,
the day-count and the reporting blackout are in-repo facts. This is the main countervailing force on
Burundi and part of the reason Rwanda's rise is smaller than its North Kivu channel alone implies.

**Bas Uélé — the multiplier is cut again, and so is the share.** The province ended the week with
**four confirmed cases in three health zones and no confirmation since 2026-08-30** (6 days): Buta
(08-12), Viadana (08-18), Ganga (08-24, a living case) and Ganga again (08-30, a post-mortem
community death). **None of the four has a stated route.** Detection, however, has improved
materially and is now visible in the data:

* WHO (23 Aug) records diagnostic capacity expanded to **22 active laboratories**, with new capacity
  **established in Buta** — the province is no longer dependent on Tshopo for confirmation.
* Bas Uélé received and tested samples on every day 08-31 → 09-05 (5, 4, 8, 5, 3 samples) and
  **every result was negative**.
* Its alerts are being generated and worked through: 4 (09-02), 3 (09-03), 6 (09-04), 5 (09-05, two
  at PK65 Sukisa in Koteli and three at the Buta airport point of control) — **all invalidated after
  investigation**.
* **Two new points of control were activated on 09-04 — PK3 Ango and PK5 Dakwa** — equipped by WHO
  with handwashing devices, thermoflash thermometers and leg guards; the PK4 point of control on the
  Kisangani road was assessed as functional 24 hours a day.
* **ERVEBO reached 500 frontline persons and incident-management staff at Buta** and the target was
  **extended to high-risk contacts**; **16 high-risk contacts are on post-exposure prophylaxis** at
  Buta (10) and Ganga (6).

Against that: Bas Uélé **transmitted no point-of-entry report at all on 09-04** and published no
completeness indicator on 09-03 or 09-05, "insufficient mobility, connectivity and water supply"
persist at its crossings, no household was decontaminated there on 09-02 → 09-05, there is **no PPL
vaccination microplan in six priority health zones (Aketi, Ango, Bili, Buta, Ganga, Viadana)**, and
the Buta ERVEBO stock hit **zero on 09-05**, suspending vaccination. A **mourning gathering for a
positive case at Bobagata village (Mabodho health area, Ganga health zone) brought more than 200
people together on 1 September 2026**.

Net: the multiplier is cut **m = 2.6 → 2.1** and the provincial share **0.0055–0.0070 → 0.0025–
0.0040**; the product falls ~55%. Both are **structural priors**.

### (d) Importation hazard

For neighbour *i* in week *w*:

```
Lambda_i(w) = sum_p c_ip * cases_p(w) + c_i,SouthKivu * C(w) + c_i,BasUele * m * cases_BasUele(w)
P(imported_case by +k) = 1 - exp( - sum_{w<=k} Lambda_i(w) )
```

`c_ip` is a single **corridor coefficient**: detected importations into *i* per confirmed case in DRC
province *p*. It bundles corridor movement intensity × P(travelling while infectious) ×
(1 − point-of-entry interception) × P(the importation is laboratory-confirmed and reported).
Coefficients (×10⁻³, i.e. **importations per 1 000 confirmed cases**; **bold** = changed this run):

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | South Kivu |
|---|---|---|---|---|---|---|
| **Uganda** | **0.1680** | **0.1890** | 0.0170 | 0.0064 | 0.0020 | 0.0150 |
| **South Sudan** | **0.0570** | 0.0033 | **0.1880** | 0.0065 | 0.0170 | 0 |
| **CAR** | 0.0084 | 0 | **0.0940** | **0.0890** | 1.0000 | 0 |
| **Rwanda** | 0.0079 | **0.0840** | 0 | 0.0026 | 0 | 0.0922 |
| **Kenya** | 0.0130 | **0.0110** | 0.0040 | 0.0035 | 0.0010 | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | 0.0140 | **0.1730** | 0.1900 | 0.0065 |
| **Burundi** | 0.0045 | 0.0190 | 0 | 0.0045 | 0 | 0.1356 |
| **Tanzania** | 0.0038 | 0.0095 | 0 | 0.0040 | 0 | 0.0504 |
| **Zambia** | 0.0037 | 0.0072 | 0 | 0.0037 | 0 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0027 | 0.0041 |

Share-weighted per-case corridor intensity (×10⁻³) — i.e. how much the *corridor* picture moved, net
of exposure:

| neighbour | this run | 2026-09-01 | change |
|---|---|---|---|
| Uganda | 0.1650 | 0.1665 | **−0.9%** |
| South Sudan | 0.0469 | 0.0586 | **−19.9%** |
| Central African Republic | 0.0134 | 0.0196 | **−31.8%** |
| Rwanda | 0.0314 | 0.0181 | **+73.2%** |
| Kenya | 0.0118 | 0.0117 | +1.1% |
| Republic of the Congo | 0.0083 | 0.0093 | −11.2% |
| Burundi | 0.0088 | 0.0072 | **+23.0%** |
| Tanzania / Zambia / Angola | 0.0054 / 0.0046 / 0.0039 | 0.0047 / 0.0041 / 0.0038 | +15.1 / +11.4 / +2.6% |

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  **1 040** confirmed cases between Uganda's first case (2026-05-15, DRC cumulative 8 on 2026-05-14)
  and its last (2026-06-21, DRC cumulative 1 048) — **1.44 × 10⁻²** importations per DRC confirmed
  case, reflecting an exceptional pathway (routine Congolese medical referral from Ituri into
  Hoima/Kampala plus the DRC–Uganda trucking route) *before* Uganda closed official crossings on
  2026-05-27.
* *Lower (post-closure).* Over the **5 556** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 5.40 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 5.94 × 10⁻⁴).

Uganda's coefficients imply a share-weighted rate of **1.65 × 10⁻⁴ per source case**, an expectation
of **0.917** importations over that post-closure window, and **P(observe zero) = 0.400** — the model
is not falsified by the zero, but the margin keeps narrowing (0.485 → 0.431 → **0.400**).

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate after 0 events in 5 556 source cases, the predictive probability of ≥1 importation over
the next 2 297 source cases is **0.159** under a Jeffreys Gamma(0.5, N) posterior and **0.292** under
a flat Gamma(1, N). My province-resolved value for Uganda at +4 is **0.315**, i.e. now **just above**
the flat-prior ceiling — where last week it sat exactly at it. The excess is deliberate and comes
entirely from information a single-rate model cannot see: North Kivu's share of national
confirmations rose ~50% in a week and the Kasindi crossing is still generating validated alerts
(§4). It is the number in this forecast I would most readily revise down (§9).

**Zero-history constraint.** Nine neighbours other than Uganda × 6 604 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.888**, i.e. **P(observing zero) = 0.412** — consistent with the record.
Per-neighbour historical expectations: South Sudan 0.310, Rwanda 0.207, CAR 0.088, Kenya 0.078,
Burundi 0.058, Republic of the Congo 0.055, Tanzania 0.036, Zambia 0.030, Angola 0.026. (This
diagnostic applies *current* shares to the whole cumulative case count and therefore overstates
Rwanda, whose southern-North-Kivu channel opened only this week; flagged in §9.)

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ imported cases per source case
into the single most-connected neighbour and effectively zero elsewhere. My forward coefficients sit
an order of magnitude below that for Uganda (1.65 × 10⁻⁴) and far below it for everyone else. The
two prior BDBV outbreaks (Uganda 2007 n = 131, contained within Bundibugyo district; DRC 2012 n = 62,
no cross-border spread) exported nothing at all, which is why the base rates here are low in
absolute terms.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers leaving
the outbreak region. DRC's monitored points recorded **252 527 movements on 2026-09-02, 255 169 on
09-03, 267 016 on 09-04 and 258 604 on 09-05** at 97.8–98.2% screening coverage; naively applying
ECDC's rate to those totals would predict ~11 importations per day, which is absurd — precisely
because DRC's PoE counts are dominated by short-range circulation *inside* the affected provinces,
not by people leaving the outbreak region and crossing an international frontier. ECDC is used only
as a reminder that per-traveller rates cannot be read off PoE volumes; the in-repo Uganda
calibration remains the anchor.

### (e) Local transmission

```
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

* `q_i` = P(≥1 *detected* onward generation | importation). Branching process with negative-binomial
  offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): **0.162** at R = 0.3 (immediate
  isolation — Toth's "locally acquired under control"), **0.282** at R = 0.95, **0.400** at R = 2.9
  (Toth's traveller R). Empirical anchors: **Uganda 2026** — 15 importations produced one seeding
  event and 5 local cases (~7%, in a country with an exceptional response); **Uganda 2019** — 4
  importations, no onward generation; **West Africa 2014** — Nigeria (20 cases) and Mali (8) seeded
  onward transmission, Senegal (1) did not.
  Assigned: **CAR 0.36**, South Sudan 0.32, Rep. of the Congo 0.29, Burundi 0.27, Tanzania/Angola
  0.26, Zambia 0.25, Rwanda/Kenya 0.17, Uganda 0.14 — higher where first-case detection would be
  later. **These are structural priors.** *No `q` changes this run.* WHO's list of countries with a
  completed **repeat readiness assessment** grew from eight to **nine** as of 2026-08-23, but the
  addition is **Uganda**, which already carries the lowest `q`; the other eight (Angola, CAR, South
  Sudan, Tanzania, Kenya, Republic of the Congo, Rwanda, Zambia) are unchanged, and **Burundi remains
  the only neighbour with no repeat assessment recorded anywhere in the repo**. Regional deployments
  continue in **Burundi, CAR, DRC and South Sudan**. The direction of this asymmetry is exactly what
  WHO's own rapid risk assessment prescribes (§1, driver (ii)).
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
  ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
  generation inside the window; the non-zero value at +1 allows for an importation that already
  occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design. Held unchanged despite the
  horizons sitting 8/15/22/29 rather than 7/14/21/28 days from the anchor — one extra day is
  immaterial at this resolution.
* **No vaccine damping.** `pharma_summary.json` records that the compassionate ERVEBO campaign has
  now reached **1 834 people (1 375 in Tshopo, 459 rising to 500 in Bas-Uélé's Buta zone)**, with
  **104 minor adverse events and no serious event**, and that the Bas-Uélé target was **extended to
  high-risk contacts** — a real hardening of the two hubs that matter for CAR and the Republic of the
  Congo, though Buta ran out of doses on 09-05. But WHO's guidance, restated 2026-08-23, is explicit
  that **licensed ERVEBO should not be used programmatically for BDBV** because the evidence for
  meaningful cross-protection against Bundibugyo virus is insufficient, and there is **still no
  licensed BDBV vaccine** (Oxford ChAdOx1 BDBV and Moderna mRNA-1469 are both Phase I; ~620 000
  ChAdOx1 doses stockpiled). North Kivu's compassionate campaign remains only "in preparation", last
  updated 2026-08-19. Neighbours therefore still have no validated ring-vaccination tool, so `q_i` is
  **not** reduced. The campaign enters only through the Bas Uélé multiplier cut (§3(c)).

### (f) Reporting floor

Probabilities are floored at 0.01 so that no cell reports 0.00 for a genuinely non-zero rare event.
Most `local_transmission` cells and the five lowest `imported_case` rows sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored values
would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true 0.0055 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
reported per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies and the aggregate is, if anything, slightly too high. The correlation
matters most between **Uganda and South Sudan** (both fed by northern Ituri and the Ariwara/Aru
axis) and between **Rwanda and Burundi** (both fed by the Kivu axis) — and this week's North Kivu
surge is exactly the kind of common shock that induces it.

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO's risk framing was refreshed this week, and it did not soften.** WHO external situation
  report **15, data as of 2026-08-23**, arrived in the repo. Its situation interpretation judges that
  "the outbreak continues to evolve into a more complex and geographically dispersed phase, in which
  modest reductions in some established hotspots are being offset by intensification and emergence of
  transmission elsewhere", and that "expansion of response capacity alone is not yet translating
  consistently into transmission control". Critically, `context_summary.json` records **WHO's latest
  Rapid Risk Assessment, as of 2026-08-20**, which "maintains the risk of further spread as very high
  within the Democratic Republic of the Congo and **high for neighbouring countries sharing land
  borders with it**, while remaining low elsewhere in Africa and globally". The **second IHR
  Emergency Committee (18 August 2026)** "emphasised that the outbreak remains far from controlled
  and continues to constitute a Public Health Emergency of International Concern"; it is also an
  Africa CDC **PHECS**. WHO's 2026-08-16 statement that "**Uganda, South Sudan and the Central
  African Republic remain at particularly high risk of importation**" is carried forward — report 15
  restates the Uganda component explicitly.
* **The corridors WHO names** (restated 2026-08-23): internationally, the **Ariwara–Aru–Mahagi**
  corridor links the affected area with Uganda's West Nile region *and onward to Eastern Equatoria
  State in South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)** and
  **Beni–Kasindi** corridors provide additional cross-border routes. Internally,
  **Butembo–Beni–Goma**, **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and
  **Bunia–Mongbwalu–Wamba–Isiro**. *This week's southward extension in North Kivu runs down the
  first of the internal corridors — the one that ends at Goma.*
* **WHO/Africa CDC preparedness tiering** (unchanged since 2026-06-07): Priority 1A = DRC, Uganda;
  **Priority 1B = South Sudan, Burundi, Rwanda**; Priority 2 = Angola, CAR, Republic of the Congo,
  Ethiopia, Kenya, Tanzania, Zambia. As of 2026-08-23, 31 of 47 Member States (66%) had submitted
  readiness assessments and **repeat readiness assessments cover nine high-priority countries**
  (Angola, CAR, South Sudan, Tanzania, Kenya, Republic of the Congo, Rwanda, **Uganda**, Zambia — not
  Burundi). Regional deployments continue in Burundi, CAR, DRC and South Sudan. On 14–15 August 2026
  WHO, Africa CDC and CEMAC convened a meeting in **Bangui** at which CAR, DRC, the Republic of the
  Congo, South Sudan and Uganda **identified priority risk corridors** and drafted a multi-country
  cross-border preparedness framework.
* **Point-of-entry network — very high volume, and the filter degraded further.** Movements ran
  **252 527 (09-02) → 255 169 (09-03) → 267 016 (09-04) → 258 604 (09-05)** at 97.8–98.2% screening
  coverage. Against that: **only 1 of Ituri's 11 strategic points of entry (9.1%) functioned without
  interruption on every day**, with **Avakubi non-functional for security reasons** throughout and a
  **strike for lack of payment** spreading to eight points of control on 09-02 (Nzebi, Frigo, Galay,
  Pont Ituri, Makoko 2, Mabakese, Bey, Foner Mambasa); **Haut-Uélé's PoE reporting completeness fell
  to 55.0% on 09-05**, with **five points of entry and control (Doko, Dusu, Apodo, Aungba, Gossamu)
  unable to transmit for lack of connection**; **overall national PoE reporting completeness fell
  from 86.3% to 78.9% on 09-04** with **Bas-Uélé transmitting no report at all**; and only 12–18 of
  Tshopo's 30 planned points of control were activated (40–60%).
* **Screening refusal has escalated by an order of magnitude.** `npi_summary.json` records for
  2026-09-05 **2 581 refusals of screening and 2 998 refusals of hand washing in Ituri**, plus **228
  refusals of screening in Haut-Uélé**, "motivated by rumours of poisoning of the water and of the
  thermoflash thermometers". Earlier weeks recorded refusals as single-digit percentages at
  individual points; this is a step change in the porosity of the monitored crossings and it is the
  main reason the Ituri coefficients were not cut further despite the West Nile zones going quiet.
* **Bodies and live alerts keep moving through the crossings.** 09-03: a corpse intercepted at
  **Mudzibala (Bunia)** and four of five North Kivu alerts validated and referred (**Mususa, Maboya,
  Mukulia**). 09-04: a corpse intercepted at **PK5 (Paida, Beni)** and directed to the morgue for
  swabbing. 09-05: **two corpses intercepted at Mukulia (Beni)** and a live alert validated at the
  **Foner Kasindi point of control (Mutwanga)** and referred to the Kasindi health centre. Live
  alerts were validated and referred at **Magambe (Isiro, Haut-Uélé)** on 09-02 and 09-04, and at
  **Dele (Rwampara)** on 09-02, where the suspect **refused transfer to the treatment centre**.
* **INSP's own diagnosis of why borders leak** (research pillar, restated daily): interprovincial and
  cross-border spread is attributed to **"uncontrolled movements of patients and of dead bodies, a
  large number of uncontrolled border crossing points, and corruption at intra- and inter-provincial
  control points"**, with **"cross-border exchanges with Uganda and South Sudan"**, population
  movements, insecurity and **artisanal mining** among the factors favouring transmission.
* **Detection quality: mixed, and North Kivu's is bad.** Nationally, INSP reports **100% of validated
  suspected cases investigated** on 09-02 → 09-05 and contact follow-up **above** the 85% threshold
  every day (86.5 / 88.5 / 86.0 / 85.7%) — the best sustained run of the outbreak. But North Kivu's
  case fatality is extreme and rising at zone level (**Beni 163 cases / 121 deaths, CFR 74.2%** at
  09-05), community deaths dominate its confirmations (17 of 31 on 09-05), its
  infection-prevention reporting covered only **7 of 15 health zones (46%)** on 09-05, and only
  **10 of 30 identified rings (33%)** were opened for decontamination. True infectious prevalence
  therefore exceeds the confirmed count, so every hazard here is biased low.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions, screening,
  quarantine requirements or transport disruptions (10 non-African, 8 African); **Rwanda and Uganda**
  are named among those restricting travellers who were in DRC/Uganda/South Sudan in the previous
  21–30 days. WHO confirms on 2026-08-23 that **screening and public health measures remain
  reinforced at airports, high-risk border crossings, major ports and internal transit routes in both
  DRC and Uganda**. Africa CDC and WHO explicitly recommend *against* trade and travel restrictions
  and instead urge **open borders with strengthened screening**, "in particular in the border areas
  around Mahagi, Aru and Ariwara". Roughly 60 personnel from DRC and Uganda were trained in field
  biosecurity and specimen management, with cascade training planned for other countries of the
  region.

---

### Uganda — highest risk by a wide margin (imported +4 = **0.32**, local +4 = **0.04**)

**Up from 0.29, and the increase is essentially all exposure: Uganda's per-case corridor intensity is
flat (−0.9%).** This is the cleanest attribution of any neighbour this run — the decline in DRC
incidence stalled, four-week exposure rose 13.1%, and Uganda's corridor picture is roughly where it
was.

*What got worse.* **North Kivu's share of national confirmations rose from 20.9% to 32.5%** (and to
37.8% of the day's cases on 09-05), and North Kivu is the province that carries the Beni–Kasindi
corridor. The **Foner Kasindi point of control (Mutwanga health zone) validated and referred a live
alert to the Kasindi health centre on 09-05**, continuing the pattern of validated alerts at the
Uganda crossing itself that began on 08-26; **Mutwanga reconfirmed on 08-31** (2nd case, a community
death confirmed by swab). **Beni confirmed on every reporting day of the week** (5, 5, 1, 6 on
09-02 → 09-05, cumulative 163 cases / 121 deaths, CFR 74.2% — on INSP's own reading a signature of
very late detection), **Butembo, Katwa, Kyondo, Mabalako and Masereka all confirmed on 09-05**, and
two corpses were intercepted at Mukulia (Beni) that day. Ituri's screening filter degraded sharply:
**2 581 refusals of screening and 2 998 refusals of handwashing on 09-05**, the payment strike
spreading to eight points of control, and 1 of 11 strategic points functional.

*What got better.* The **far-north West Nile channel is cooling**. **Mahagi has passed 21 days
without a confirmed case and `spread_summary.json` now records it as `silent`** (last case
2026-07-27, **40 days**), corroborated by WHO report 15 which names Mahagi among ten previously
affected health zones with no case in 3–23 August. **Aru** has recorded nothing since 08-28 (8 days),
**Ariwara** nothing since 08-17 (19 days) and **Aungba** nothing since 08-20 (16 days). Africa CDC
names exactly these three zones (Mahagi, Aru, Ariwara) as the Ituri zones sustaining cross-border
risk with Uganda, and all three are now quiet. Only **Tchomia**, on the Lake Albert crossing, remains
active (confirmations on 09-02 and 09-03, 60 cumulative). And **within** North Kivu, the week's
expansion was disproportionately at the province's *southern and western* end — Lubero, **Kayna**,
Musienene, Masereka, Biena, Manguredjipa, Vuhovi, Kalunguta — i.e. away from the Rwenzori/Kasindi
frontier.

Coefficients: Ituri **0.1720 → 0.1680 (−2.3%)** — a small net cut, the West Nile quiet period
partially offset by the refusal surge; North Kivu **0.2150 → 0.1890 (−12%)** because a materially
larger fraction of the province's cases is now non-Uganda-facing. The two cuts almost exactly offset
the share re-weighting, leaving Uganda's intensity flat.

*Countervailing and strong.* Uganda retains the region's best detection: PoE screening, mandatory
digital Passenger Locator Forms, holding facilities for high-risk travellers, nationwide non-trauma
death surveillance, **mobile laboratories at Bwera (Kasese, facing Kasindi) and Arua**, all 831–836
listed contacts closed out, entry restrictions on travellers who were in DRC/Uganda/South Sudan in
the previous 21–30 days, and — new this week — a **completed repeat readiness assessment** (added to
WHO's list on 2026-08-23). WHO confirms the border measures were still reinforced on 2026-08-23. On
the DRC side the **80-bed Kasenyi Ebola treatment centre** (inaugurated 2026-08-09) puts care at the
Lake Albert frontier, reducing the incentive to cross for it — the mechanism behind most of Uganda's
15 importations.

*Why 0.32 and not lower.* WHO's report 15 states that Uganda's risk of cross-border reintroduction
remains, and the RRA of 20 August keeps land neighbours at **High**; the Kasindi alert stream is
live; and North Kivu's volume has grown 50% in a week. *Why not higher.* Uganda has now gone
**eleven consecutive weeks (2026-06-22 → 2026-09-05) with zero importations while DRC added 5 556
confirmed cases**, tightening the rule-of-three ceiling to 5.40 × 10⁻⁴ per case; the empirical
Jeffreys/flat predictive bracket on that record is **0.159–0.292**, and 0.315 already sits above it
(§3(d)). `q = 0.14` — the lowest assigned — because Uganda's realized record is one seeding event in
15 importations, and it absorbed four importations in 2019 with no onward generation at all.

### South Sudan — second (imported +4 = **0.10**, local +4 = **0.03**)

**Down from 0.11; its corridor intensity fell the second-most of any neighbour (−19.9%), which the
exposure increase only partly offsets.**

*What improved for South Sudan.* **Haut-Uélé's share of national confirmations fell from 7.95% to
5.36%**, and the province's daily contribution collapsed to **2 cases on each of 09-04 and 09-05**
after 9 on 09-03. **The Haut-Uélé border belt (Aba, Faradje, Dungu, Watsa, Niangara) remains
completely unaffected**: every one of the province's 27 confirmations in the window was in the
interior belt — **Isiro (last case 09-05), Pawa (09-04), Wamba (09-03), Boma Mangbetu (09-03),
Rungu (09-02)** — along the Bunia–Mongbwalu–Wamba–Isiro axis running *away* from the frontier. The
affected-zone count has been **frozen at 6 of 13 since Gombari on 2026-08-05 (31 days)**, and
**Gombari itself has been quiet since 08-20 (16 days)**. On the Ituri side, the **Ariwara–Aru
corridor toward Eastern Equatoria is cooling** (Ariwara 19 days, Aru 8 days), so the Ituri
coefficient is cut **0.0610 → 0.0570 (−6.6%)**.

*What did not improve.* Haut-Uélé's international filter is in worse shape than a week ago:
reporting completeness **55.0% on 09-05** (against 64.0% on 09-02–09-04), with **five points of
entry and control — Doko, Dusu, Apodo, Aungba and Gossamu — unable to transmit for lack of
connection**, four silent on each of 09-02 and 09-03 (including **PK6 route Niangara**, on the
northern axis), and **228 refusals of screening at Magambe** driven by poisoning rumours. The
**Magambe point of control validated and referred live alerts on 09-02 and 09-04** — one of them a
traveller from Bolebole with fever, vomiting and asthenia, referred to the Mayogo transit centre.
Haut-Uélé also appeared in **none** of the national report's infection-prevention, risk-communication
or logistics sections on 09-02 → 09-04, so whole pillars cannot be monitored. The Haut-Uélé
coefficient is therefore held nearly flat at **0.1880 (−1%)** rather than cut in line with the
province's case decline: the filter deterioration offsets the case-geography improvement.

*Countervailing.* South Sudan is Priority 1B, has a completed repeat readiness assessment, has
ongoing WHO regional deployments, and joined the **Bangui priority-corridor meeting (14–15 Aug)**.
Detection probability is lower than Uganda's, which lowers the probability of the *observed* event
while raising `q` (0.32) — which is why South Sudan's `local_transmission` at +4 (0.0277) is close to
Uganda's (0.0375) despite an importation probability less than a third as large.

### Rwanda — third, and the largest mover of the run (imported +4 = **0.07**, local +4 = **0.01**)

**Up from 0.036 to 0.071 — it roughly doubles, takes third place from CAR, and its corridor intensity
rose +73.2%, the largest change in either direction this week.**

*The leading indicator the last three runs named has fired.* The 2026-09-01 reasoning file listed as
indicator #6: "*A confirmed case south of Lubero (Kirumba, Kayna, Kanyabayonga) or in Goma,
Nyiragongo or Karisimbi would be a step change for Rwanda and would invalidate two consecutive cuts
to its North Kivu coefficient.*" Both halves of that have now happened:

* **Kayna became the 61st affected health zone in the country on 2026-09-04** — INSP N°113 records it
  as the only newly affected zone of the day, 1 living confirmed case, raising North Kivu to **16 of
  34 zones (47.0%)**; **Africa CDC's Executive Situation Brief No. 109 corroborates it from a second
  source**. INSP gives **no route**. Kayna sits on the **RN2 in Lubero territory, on the
  Butembo–Lubero–Kanyabayonga–Goma axis** — one of the three internal corridors WHO names.
* **Lubero, quiet for 28 days at the last anchor, reactivated hard**: confirmations on **08-31,
  09-01, 09-02, 09-04 and 09-05**, taking it from 2 to **6 cumulative cases and 4 deaths**. WHO
  report 15 had listed Lubero among ten zones with no case in 3–23 August; those later cases fall
  outside WHO's window, so the reactivation is visible only in the national data.
* And North Kivu's overall share of national confirmations rose ~50%.

The North Kivu coefficient is therefore raised **0.0600 → 0.0840 (+40%)**, reversing two consecutive
cuts. Combined with the share re-weighting this roughly doubles Rwanda's hazard.

*Why not more than a doubling.* **Goma's own episode remains `ended`** (single case 2026-05-25,
**103 days**), and Kayna is still ~180 km up the RN2 from the Goma–Gisenyi crossing, with no stated
route for its single case. **The Bukavu axis is effectively closed**: South Kivu is **99 days**
without a confirmed case, status `ended`, no active contact — though its alert reporting has gone
dark (§3(c)), which is why the cluster term is cut only to [0.60, 0.20, 0.08, 0.04] rather than to
zero. Rwanda is Priority 1B with **entry restrictions in force on travellers from DRC/Uganda/South
Sudan**, a completed repeat readiness assessment, and high detection capacity — so an importation
would be *found*, which raises the observed-event probability while lowering onward spread
(`q = 0.17`, jointly lowest with Kenya). Nine parcels of WHO laboratory inputs were in transit for
**Goma and Bukavu** on 09-05, a preparedness signal on exactly this axis.

### Central African Republic — fourth, and the largest faller (imported +4 = **0.04**, local +4 = **0.01**)

**Down from 0.060 to 0.040 — its corridor intensity fell 31.8%, and it loses the third place it had
taken from Rwanda two runs ago.**

*Bas Uélé went quiet, and its detection improved at the same time.* The province recorded **no
confirmed case at all in the six days 08-31 → 09-05** (Ganga's post-mortem confirmation of 08-30 is
still its most recent), while **testing 3–8 samples every single day with every result negative**,
working through **18 alerts across four days and invalidating all of them**, activating **two new
points of control (PK3 Ango and PK5 Dakwa) on 09-04**, and vaccinating **500 frontline persons at
Buta** with the target extended to **high-risk contacts** (16 of whom are on post-exposure
prophylaxis at Buta and Ganga). WHO (23 Aug) confirms **new laboratory capacity established at
Buta**, so the province no longer depends on Tshopo for confirmation — the single biggest change to
the assumption underlying CAR's coefficient, and the reason the multiplier is cut **2.6 → 2.1** and
the provincial share **more than halved** (§3(c)).

*What keeps CAR from falling further.* **None of Bas Uélé's four cases has a stated route** and two
were found only after death, so the province may still be seeded below the detection threshold; it
**transmitted no point-of-entry report at all on 09-04** and no completeness indicator on 09-03 or
09-05; "insufficient mobility, connectivity and water supply" persist at its crossings; **no
household was decontaminated there on any of 09-02 → 09-05**; there is **no PPL vaccination microplan
in six priority health zones**; and the **Buta ERVEBO stock hit zero on 09-05**, suspending
vaccination pending resupply from Kisangani. A **mourning gathering for a positive case at Bobagata
village (Ganga health zone) drew more than 200 people on 2026-09-01** — precisely the kind of event
that produced this outbreak's largest clusters. And the response's own risk judgment continues to
point at the CAR frontier belt: risk-communication and safe-burial sensitisation at the **market and
university of Monga** on 09-03, advocacy to the **Dingila** education sub-division, and Ervebo
priority zones that include **Ango and Bili**. That is preparedness activity, not cases, and is used
only as a statement of where the response believes the frontier risk lies.

Coefficients: Bas Uélé **held at 1.0000** (the channel geometry is unchanged; the cut is carried by
the share and the multiplier), Haut-Uélé **0.0950 → 0.0940**, Tshopo **0.0880 → 0.0890**. The Bas
Uélé term now contributes ~39% of CAR's four-week hazard (down from ~50%), Haut-Uélé ~36% and
Ituri ~25%.

*Countervailing, and real.* WHO's naming of CAR as at "particularly high risk of importation" stands.
CAR has completed a **repeat readiness assessment**, hosted the Bangui corridor meeting on its own
soil, and has WHO regional deployments ongoing. Weak surveillance still gives CAR the lowest
detection probability but the **highest `q` = 0.36** — an importation would most likely be recognised
only after onward spread — which is why CAR's `local_transmission` at +4 (**0.0122**) still exceeds
Rwanda's (0.0102) on a lower importation probability, and why Fanelli et al. independently name CAR
among the largest continental readiness gaps. CAR is Priority 2.

### Kenya (imported +4 = **0.03**, local +4 = **0.01**)

**Up from 0.023 to 0.027**, entirely on exposure; corridor intensity +1.1%. Second-order neighbour
(no DRC land border; §2). Exposure is (i) long-range — **Nairobi is one of WHO's logistics hubs for
this response** (Kinshasa, Nairobi, Dubai, Dakar) and the **responder-exportation pathway is realized
twice** (France 2026-06-24, Germany medevac 2026-07-12) — and (ii) via Uganda's northern-corridor
road and air links, which the North Kivu surge feeds. Countervailing and strong: WHO assessed Kenya's
designated isolation units and finalised SOPs **specifically for an importation event** (2026-07-12),
and Kenya is among the nine countries with a completed repeat readiness assessment. Priority 2. Its
North Kivu coefficient is nudged **0.0107 → 0.0110**; high detection → `q = 0.17`.

### Republic of the Congo (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.0229 to 0.0207 — corridor intensity −11.2%, because the Bas Uélé cut outweighs a
firming Tshopo.** **Tshopo stayed live**: Mangobo confirmed on 09-01, **Kabondo on 09-02 (its first
since 08-12, 21 days)** and **Makiso-Kisangani on 09-02**, taking the province to 7 of 23 health
zones. WHO's report flags **Tshopo and particularly the Kisangani transport hub as of particular
concern because of its connectivity and the potential for longer-distance dissemination towards
Kinshasa**; coefficient **0.1700 → 0.1730**. Bas Uélé's coefficient is **held at 0.1900** but its
share and multiplier are cut, which is where RoC's net fall comes from. Also relevant: a confirmed
Ebola death occurred on a boat that left Kisangani in July, and river shipowners have been trained
under the "River without Ebola" project.

Tshopo's own filter *improved* markedly — **18 of 30 planned points of control activated** on 09-03
and 09-05 (against 7 of 20 two weeks ago), all 17 strategic points functional on one day, the
**IMBOLO Kisangani public-health laboratory installed**, 50 WHO thermoflash thermometers received,
and the province is the flagship of the ERVEBO campaign with **1 375 frontline workers vaccinated**.
Against: 12 of 30 points activated on 09-04 and reporting completeness 83.3%. Kinshasa remains
unaffected and the absolute counts are tiny. RoC completed a repeat readiness assessment and joined
the Bangui meeting → `q = 0.29`. Priority 2.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

**Up from 0.0146 to 0.0204** — corridor intensity +23.0%, entirely from North Kivu's share rise
(its North Kivu coefficient is **held at 0.0190**, unlike Rwanda's, because Burundi's frontier is
with South Kivu and the RN2 southward extension points at Goma, not Uvira). Priority 1B, with WHO
regional deployments ongoing. Its only DRC frontier is with **South Kivu** (the Uvira–Bujumbura
axis), and South Kivu is now **99 days without a confirmed case, status `ended`, with no active
contact** — the exposure that mattered most for Burundi has closed out, and its cluster term is cut
again. The one thing keeping its floor off the bottom is that South Kivu's **reporting has gone
dark** (no alert data at all on 09-01, 09-03 and 09-05; **no report whatsoever on 09-03**; PoE
completeness 55.5%; the **Kavimvira, Kalundu Port SNCC and Baraka points of entry still have no
isolation facility**) while 8 000–9 700 travellers a day continue through the Uvira crossings. `q` is
held at **0.27**, the highest of the non-CAR group relative to its risk tier, because **Burundi
remains the only neighbour with no repeat readiness assessment recorded anywhere in the repo** and
Fanelli et al. name Burundi among the largest continental readiness gaps.

### Tanzania (imported +4 = **0.01**), Zambia (**0.01**) and Angola (**0.01**)

**All unchanged in the reported number, all up slightly unrounded** (Tanzania 0.0095 → 0.0124,
Zambia 0.0083 → 0.0105, Angola 0.0077 → 0.0089). No new evidence bears directly on any of them; the
whole movement is the exposure increase plus their small North Kivu coefficients meeting a larger
North Kivu share. Tanzania's Lake Tanganyika / Kigoma exposure runs to South Kivu and Tanganyika
provinces — South Kivu closed out, Tanganyika never affected — with secondary exposure via
Rwanda/Burundi/Uganda; it gains most of the three because it has the largest North Kivu coefficient.
Zambia and Angola border DRC only in the far south/west (Haut-Katanga/Lualaba; Kongo
Central/Kwango/Lunda), with no affected province adjacent and no confirmed case anywhere near. All
three are Priority 2 with completed repeat readiness assessments. Zambia ranks marginally above
Angola on the Kasumbalesa long-haul trucking corridor (**structural prior**); Angola's small Bas
Uélé coefficient (0.0027) reflects the Ubangi–Congo river system reaching its Kongo Central
frontier. All three sit on the 0.01 floor and the ordering is preserved only in the unrounded
values (§5).

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.10 (.0986) | 0.18 (.1777) | 0.25 (.2497) | **0.32** (.3151) | 0.01 (.0021) | 0.01 (.0100) | 0.02 (.0227) | 0.04 (.0375) |
| **South Sudan** | 0.03 (.0291) | 0.05 (.0541) | 0.08 (.0783) | **0.10** (.1018) | 0.01 (.0014) | 0.01 (.0069) | 0.02 (.0163) | 0.03 (.0277) |
| **Rwanda** | 0.02 (.0196) | 0.04 (.0368) | 0.05 (.0539) | **0.07** (.0708) | 0.01 (.0005) | 0.01 (.0025) | 0.01 (.0060) | 0.01 (.0102) |
| **Central African Republic** | 0.01 (.0101) | 0.02 (.0196) | 0.03 (.0295) | **0.04** (.0399) | 0.01 (.0005) | 0.01 (.0028) | 0.01 (.0069) | 0.01 (.0122) |
| **Kenya** | 0.01 (.0074) | 0.01 (.0139) | 0.02 (.0203) | 0.03 (.0267) | 0.01 (.0002) | 0.01 (.0009) | 0.01 (.0022) | 0.01 (.0039) |
| **Republic of the Congo** | 0.01 (.0055) | 0.01 (.0105) | 0.02 (.0156) | 0.02 (.0207) | 0.01 (.0002) | 0.01 (.0012) | 0.01 (.0029) | 0.01 (.0051) |
| **Burundi** | 0.01 (.0056) | 0.01 (.0105) | 0.02 (.0155) | 0.02 (.0204) | 0.01 (.0002) | 0.01 (.0011) | 0.01 (.0027) | 0.01 (.0047) |
| **Tanzania** | 0.01 (.0034) | 0.01 (.0064) | 0.01 (.0094) | 0.01 (.0124) | 0.01 (.0001) | 0.01 (.0007) | 0.01 (.0016) | 0.01 (.0027) |
| **Zambia** | 0.01 (.0029) | 0.01 (.0054) | 0.01 (.0080) | 0.01 (.0105) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0013) | 0.01 (.0022) |
| **Angola** | 0.01 (.0025) | 0.01 (.0046) | 0.01 (.0068) | 0.01 (.0089) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0011) | 0.01 (.0020) |
| **ANY_NEIGHBOUR** | 0.17 (.1735) | 0.30 (.3025) | 0.41 (.4115) | **0.50** (.5037) | 0.01 (.0055) | 0.03 (.0269) | 0.06 (.0622) | 0.10 (.1037) |

**Comparison with the prior runs** (`imported_case` at +4; same source country and same ten
neighbours since 2026-08-04, so directly like-for-like):

| neighbour | 07-28 | 08-04 | 08-11 | 08-18 | 08-25 | 09-01 | **09-08** |
|---|---|---|---|---|---|---|---|
| Uganda | *(source)* | 0.33 | 0.36 | 0.36 | 0.33 | 0.29 | **0.32** |
| South Sudan | 0.22 | 0.10 | 0.16 | 0.14 | 0.12 | 0.11 | **0.10** |
| Rwanda | 0.08 | 0.07 | 0.04 | 0.05 | 0.05 | 0.04 | **0.07** |
| Central African Republic | 0.02 | 0.02 | 0.04 | 0.05 | 0.05 | 0.06 | **0.04** |
| Kenya | 0.05 | 0.03 | 0.03 | 0.04 | 0.03 | 0.02 | **0.03** |
| Republic of the Congo | 0.02 | 0.02 | 0.02 | 0.03 | 0.02 | 0.02 | **0.02** |
| Burundi | 0.03 | 0.03 | 0.02 | 0.02 | 0.02 | 0.01 | **0.02** |
| Tanzania / Zambia / Angola | 0.02 / 0.01 | 0.02 / 0.01 | 0.01 | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.40 | 0.52 | 0.56 | 0.57 | 0.52 | 0.47 | **0.50** |

`ANY_NEIGHBOUR` imported +4 rises 0.47 → **0.50**, its first increase in three runs, and local +4
0.10 → **0.10** (0.1020 → 0.1037 unrounded). The rise is arithmetic — the four-week case exposure is
13.1% larger because the two-week decline stalled — but the *composition* underneath it is what
changed the rank order: **Rwanda overtakes CAR for third place** on the Kayna/Lubero southward
extension, and CAR falls hardest as Bas Uélé goes quiet with better detection.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by construction:
  `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.10 ≤ 0.17 ≤ 0.22; +2 0.18 ≤ 0.30 ≤ 0.35; +3 0.25 ≤ 0.41 ≤ 0.50;
  +4 0.32 ≤ 0.50 ≤ 0.63. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.02 ≤ 0.06 ≤ 0.12; +4 0.04 ≤ 0.10 ≤ 0.15. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches the spec and
  the six prior files exactly; `days_from_anchor` = `horizon_date − anchor_date` in every row
  (8/15/22/29); every `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = **0.888**, P(observe zero) = **0.412**, observed zero; Uganda
  post-2026-06-21 window E = **0.917**, P(observe zero) = **0.400**, observed zero. Both margins
  continue to narrow (Uganda 0.485 → 0.431 → 0.400) but neither is anywhere near falsification. ✔

All checks are executed inside `scripts/forecast_spread_2026-09-08.py`, which re-reads the CSV it has
just written and asserts each condition.

---

## 7. What changed since the 2026-09-01 prior, and why

1. **The two-week decline stalled and reversed.** Six of seven days of the week ending 2026-09-06
   sum to **504** against a projected 513 for the whole week; completing the Sunday gives **574**, a
   **−10.6% under-projection** and the first time the projection has been too low. The fitted weekly
   growth ratio comes back from 0.988 to **0.995**; four-week exposure **2 031 → 2 297 (+13.1%)**.
   Every hazard rises proportionally, and this is the dominant force for Uganda, Kenya, Tanzania,
   Zambia and Angola.
2. **North Kivu surged; Ituri gave up share for the fifth window running.** The provincial split
   moved from 70.0 / 20.9 / 7.95 / 0.78 / 0.39 to **61.5 / 32.5 / 5.36 / 0.60 / 0.00**, with INSP's
   own key messages putting North Kivu at 36.0% of new cases on 09-04 and **37.8%** on 09-05. This
   re-weighting — not the exposure increase — is what changed the rank order.
3. **The Rwanda leading indicator fired.** **Kayna (North Kivu) became the 61st affected health zone
   on 2026-09-04** (INSP N°113; Africa CDC ESB No. 109 corroborates), and **Lubero reactivated with
   confirmations on five of six days**, going from 2 to 6 cumulative cases. Both sit on the RN2
   Butembo–Lubero–Kanyabayonga–Goma axis. Rwanda's North Kivu coefficient is raised **+40%
   (0.0600 → 0.0840)**, reversing two consecutive cuts; **Rwanda roughly doubles (0.04 → 0.07) and
   takes third place from CAR.**
4. **Bas Uélé went quiet at the same time as its detection improved, so CAR falls hardest.** No
   confirmed case 08-31 → 09-05, 3–8 samples tested every day with **every result negative**, 18
   alerts all invalidated, two new points of control (PK3 Ango, PK5 Dakwa), 500 frontline persons
   vaccinated at Buta with the target extended to high-risk contacts, and — decisively — WHO's
   confirmation that **new laboratory capacity is established at Buta**, so the province is no longer
   dependent on Tshopo for confirmation. Multiplier **2.6 → 2.1**, share **more than halved**;
   **CAR 0.06 → 0.04**.
5. **The Uganda-facing far-north Ituri belt cooled.** **Mahagi passed 21 days and is now recorded as
   `silent`** (40 days at the anchor), Ariwara is at 19 days and Aungba at 16; Aru has been quiet
   8 days. All three of Africa CDC's named Uganda-facing zones are now quiet. Uganda's Ituri
   coefficient **−2.3%**, South Sudan's **−6.6%**.
6. **Uganda's North Kivu coefficient is cut 12%** because the province's expansion this week was
   disproportionately at its southern and western end (Lubero, Kayna, Musienene, Masereka, Biena,
   Manguredjipa, Vuhovi, Kalunguta), i.e. away from the Kasindi/Rwenzori frontier. Together with (5)
   this leaves **Uganda's per-case corridor intensity flat (−0.9%)**, so its rise from 0.29 to 0.32
   is pure exposure. Offsetting evidence retained: **Mutwanga reconfirmed 08-31** and the **Foner
   Kasindi point of control validated and referred a live alert on 09-05**.
7. **Haut-Uélé's cases fell but its border filter got worse**, so South Sudan's Haut-Uélé coefficient
   is held nearly flat (−1%) rather than cut with the case decline: reporting completeness **55.0% on
   09-05** with **five points of entry unable to transmit for lack of connection**, 228 refusals of
   screening at Magambe, and the province absent from four report pillars for three consecutive days.
   The border belt (Aba, Faradje, Dungu, Watsa, Niangara) remains unaffected and the zone count is
   frozen at 6/13 for 31 days.
8. **Screening refusal escalated by an order of magnitude** — **2 581 refusals of screening and
   2 998 of handwashing in Ituri on 09-05**, attributed to rumours of poisoning of the water and the
   thermoflash thermometers, plus a payment strike spreading to eight Ituri points of control. This
   is why the Ituri coefficients were cut only marginally despite the West Nile quiet period.
9. **South Kivu reached 99 days and its cluster term is cut again** ([0.80, 0.25, 0.10, 0.05] →
   **[0.60, 0.20, 0.08, 0.04]**), but not to zero: it transmitted **no alert data at all on 09-01,
   09-03 and 09-05 and no report whatsoever on 09-03**, and Kavimvira, Kalundu Port SNCC and Baraka
   still have no isolation facility.
10. **A new WHO external situation report arrived (report 15, data as of 2026-08-23)** — the gap the
    last run flagged as its largest piece of missing evidence. It did not soften the framing: a "more
    complex and geographically dispersed phase", and **WHO's Rapid Risk Assessment as of 2026-08-20
    keeps neighbouring land-border countries at High risk**. The second IHR Emergency Committee
    (18 Aug) judged the outbreak "far from controlled".
11. **WHO's repeat-readiness list grew to nine, but the addition is Uganda**, which already carries
    the lowest `q`. **No `q_i` changes**, and Burundi remains the only neighbour with no repeat
    assessment recorded anywhere in the repo.
12. **The ERVEBO compassionate campaign scaled to 1 834 people** (1 375 Tshopo, 459→500 Buta) with
    **104 minor adverse events and no serious event**, and was extended to high-risk contacts. Because
    WHO's guidance still says ERVEBO **should not** be used programmatically for BDBV, this is **not**
    allowed to reduce any `q_i`; it enters only through the Bas Uélé multiplier cut.
13. **No anchor reconciliation was needed** — the first run since 2026-08-04 for which every CSV row
    in the working window matches INSP's own text without repair. The cost is a **one-day partial
    bucket** (the anchor is a Saturday), handled explicitly with a day-of-week factor (§3(a)).
14. **Method otherwise unchanged** — same hazard structure, same `g_k`, same floor, same aggregation,
    same damping exponent, same `q_i`. Continuity is deliberate: the revisions above are driven by
    data, not by re-specification. The script moved from `forecasts/spread/` to `scripts/` this run
    to match the repository's script convention.

---

## 8. Leading indicators to watch

1. **Whether the North Kivu southward extension continues down the RN2.** A confirmed case in
   **Kanyabayonga, Kirumba, Rutshuru, Nyiragongo, Karisimbi or Goma** is now the single most
   informative event in this forecast: it would put transmission within one health zone of the
   Goma–Gisenyi crossing and would justify at least doubling Rwanda's hazard again. Conversely, if
   Kayna produces no second case and Lubero goes quiet for three weeks, this run's +40% coefficient
   rise should be reversed. Watch also whether Kayna's case ever acquires a **stated route** — none
   of North Kivu's newly affected zones has one.
2. **Whether the Kasindi alert stream converts into a confirmed case — on either side.** A third
   confirmed case in **Mutwanga**, a case in **Kasindi-Lubiriha** itself, or a Ugandan alert from
   **Kasese/Bwera** would be decisive for Uganda. Uganda's **mobile laboratory at Bwera** faces
   Kasindi across the border and is where a re-introduction on this axis would first be confirmed.
   Four straight weeks of validated-then-closed alerts at Foner Kasindi would instead be evidence the
   filter works, and Uganda's North Kivu coefficient should come down again.
3. **Whether the Ituri West Nile belt stays quiet.** **Mahagi is now `silent` at 40 days**; if it
   reaches 42 days and Ariwara (19 d), Aungba (16 d) and Aru (8 d) also stay quiet, the Ituri channel
   to both Uganda and South Sudan should be cut hard. Renewed confirmation in **Mahagi or Ariwara**
   would reverse this run's caution immediately.
4. **A fifth Bas Uélé case, especially on the Aketi–Bondo–Bili–Monga–Ango axis toward the CAR
   frontier.** Six quiet days with negative samples is what cut CAR this week; a case in the frontier
   belt where the response has just been active (Monga, Dingila, Bili, Ango) would move CAR up
   sharply and lift the Republic of the Congo. Watch also whether the **Bobagata mourning gathering of
   09-01** produces a cluster inside its 21-day window (i.e. by ~2026-09-22), and whether the Buta
   **Ervebo stockout** is resolved.
5. **A confirmed case in Haut-Uélé's border belt — Aba, Faradje, Dungu, Watsa or Niangara** — remains
   the single most informative event for South Sudan and would justify roughly doubling its hazard
   within a week. Watch whether **Doko** and the four other disconnected points of entry regain
   connectivity and whether provincial PoE completeness recovers off 55%.
6. **Whether Uganda relaxes its border measures now that its outbreak is over and it has a completed
   repeat readiness assessment.** Reopening official crossings would restore the medical-referral and
   trucking pathways that produced all 15 of its importations — the single largest upside risk in
   this forecast. The repo's last direct confirmation of the closure is **2026-07-19**; WHO's
   2026-08-23 statement that measures remain "reinforced" is suggestive but not specific.
7. **Whether the screening-refusal surge persists.** 2 581 refusals of screening in Ituri in a single
   day is two orders of magnitude above anything previously recorded. If the poisoning rumour spreads
   to North Kivu's or Haut-Uélé's crossings, the effective interception rate at the international
   frontier falls and every coefficient here is too low.
8. **Any positive result from South Kivu**, or a confirmed case in Bukavu, Uvira, Kadutu or Ibanda,
   would raise Rwanda and Burundi by a large factor. Equally important: whether South Kivu **resumes
   transmitting any data at all** — it filed no report whatsoever on 09-03 — and whether the
   Kavimvira, Kalundu Port SNCC and Baraka points of entry acquire isolation facilities.
9. **DRC weekly incidence.** A week ending 2026-09-13 above ~600 confirmed cases would confirm that
   the 08-23/08-30 dip was a pause rather than a turn and would push every hazard up another 10%;
   below ~500 would restore the declining fit. The four days 09-02 → 09-05 averaged **88.5/day**, so
   the near-term risk is to the upside. Watch whether the **alert-volume oscillation** (1 628 ↔
   2 610 on alternating days) settles, since INSP itself has questioned the completeness and temporal
   scope of that reporting.
10. **Kisangani and the river.** A confirmed case downstream of Kisangani (Basoko, Bumba, Lisala,
    Mbandaka) would move the Republic of the Congo sharply and would also lift Angola. Tshopo has
    confirmed in three urban Kisangani zones in the last week, so this channel is live.
11. **The ERVEBO campaign's extension to North Kivu**, still only "in preparation" since 2026-08-19.
    If it reaches the Beni–Butembo–Kasindi belt that is a genuine downward driver for Uganda — but
    only if evidence of cross-protection emerges, since WHO currently says there is none.
12. **Operationalisation of the Bangui framework (14–15 Aug).** Actual joint screening on the
    Bas Uélé–CAR and Haut-Uélé–South Sudan frontiers would be a genuine downward driver for CAR and
    South Sudan within a month.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named in-repo
  evidence (which health zones are active and when they last confirmed, provincial daily splits,
  WHO's named corridors, WHO/Africa CDC priority tiers, PoE activation and completeness, alert
  *locations* and handling, traveller volumes, refusal counts) and by web-sourced *structural* facts
  (WHO's three-driver framework for the neighbour class; the DTM mobility network is sparse and highly
  unequal; neighbours carry ~85% of continental importation risk), but the repository contains **no
  quantitative bilateral cross-border flow data**. This is the largest single source of error, and
  the weights and the overall scale are only jointly identified by the two Uganda calibration
  brackets.
* **Uganda's 0.32 now sits above the purely empirical ceiling.** The flat-Gamma predictive
  probability on eleven weeks of zeros is 0.292, and my +4 is 0.315. I hold it there because the
  province-resolved model sees something a single-rate model cannot — North Kivu's share of national
  confirmations rose ~50% in one week and the Kasindi crossing is still generating validated alerts —
  but this is the number in the forecast I would most readily revise down, and one more quiet week
  with flat North Kivu volume should bring it back to ~0.28.
* **The falsification margin keeps narrowing.** P(observe zero) is now 0.400 for Uganda and 0.412 for
  the other nine, down from ~0.43/0.41 last week and ~0.49/0.53 the week before. Eleven quiet weeks
  is still entirely consistent with these parameters — neither figure is close to falsification — but
  the trend is monotone, and if the cumulative expectation passes ~2 without an importation the
  honest response is a level cut to the whole coefficient matrix rather than another round of
  corridor-by-corridor adjustment.
* **The +1 exposure rests partly on an estimate, not an observation.** The week ending 2026-09-06 is
  6/7 observed; its seventh day (Sunday 09-06 ≈ 70 cases) is imputed from a day-of-week factor
  (0.851, from five observed Sundays). If 09-06 in fact came in at 40 or at 110, the fitted ratio
  moves between roughly 0.985 and 1.005 and the four-week exposure between ~2 210 and ~2 380 (±4%).
  The imputation also enters horizon +1 directly as the residual bucket.
* **The projection may be too low.** The last four observed days averaged 88.5 confirmed cases/day, a
  620/week equivalent, against my projected 557–559/week. The log-linear fit is pulled down by the
  08-23 and 08-30 dip. If incidence is in fact running at ~88/day, every probability here is ~10%
  too low.
* **Rwanda's +40% coefficient rise rests on one new health zone and one reactivation.** Kayna has a
  single confirmed case with no stated route, and it is still ~180 km up the RN2 from the
  Goma–Gisenyi crossing; Goma's own episode has been closed for 103 days. If Kayna proves to be an
  isolated importation from Lubero that was promptly contained, Rwanda's 0.07 is too high by roughly
  a third. If instead the RN2 corridor is genuinely seeding southward, it is too low by more. Note
  also that Rwanda's historical-expectation diagnostic (0.207) applies this week's shares to the whole
  cumulative case count and therefore overstates a channel that opened only this week.
* **CAR's fall rests on six quiet days.** Six days is a short window for a province whose four cases
  arrived at intervals of 6, 6 and 6 days and two of which were found only after death. The
  detection improvement (a laboratory at Buta, negative samples every day, alerts worked through) is
  real and is the substantive reason for the cut; but the province filed **no point-of-entry report at
  all on 09-04**, so the "quiet" is partly an absence of observation. If Bas Uélé confirms again
  within two weeks, most of this run's cut should be reversed.
* **The Bas Uélé multiplier (m = 2.1) remains weakly supported.** Four cases, no route for any. If
  Buta, Viadana and Ganga are unconnected strays that were promptly contained, CAR's 0.04 is still
  too high; if the province is genuinely seeded, it is too low.
* **South Sudan's Haut-Uélé coefficient now rests on a filter failure rather than on case geography.**
  Every Haut-Uélé confirmation is still interior and the province's case count halved; I have held
  the coefficient flat on the strength of 55% reporting completeness, five disconnected points of
  entry and 228 screening refusals. If the province's PoE network recovers without a border-belt
  case, that hold should become a cut.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese medical
  referral into Kampala plus the trucking route) may be *sui generis*. The forecast is bracketed
  between the early rate (1.44 × 10⁻² per source case) and the post-closure rule-of-three ceiling
  (≤ 5.40 × 10⁻⁴), a factor of ~27; I sit near the lower bracket for Uganda and well below it for
  everyone else, but the choice within that range moves Uganda's +4 value between roughly 0.08 and
  0.87.
* **Uganda's own number is regime-dependent.** 0.32 blends a "corridor tight" regime (screening,
  PLFs, mobile border laboratories at Bwera and Arua, eleven weeks of zeros, the Kasenyi ETC open, a
  completed repeat readiness assessment) with a "corridor leaky" regime (the May–June pattern). If
  Uganda stands down its response after the end-of-outbreak declaration, the leaky regime dominates
  and 0.32 is too low; if the measures persist, it is too high.
* **My ordering disagrees with the published continental models, in known directions.** The
  recalibrated *Lancet Infect Dis* study reports 12-week importation probabilities of **Uganda 94.2%,
  South Sudan 69.3%, Rwanda 8.6%, Burundi 2.0%**. My *ordering* now agrees with all four of theirs
  (Uganda ≫ South Sudan ≫ Rwanda > Burundi), and their Rwanda/South Sudan ratio (0.124) is much
  closer to mine (0.70 at four weeks — still well above theirs) than the earlier snippet suggested.
  But their **levels are already contradicted by the observed record**: their 12-week window ran from
  ~2026-06-08 to ~2026-08-31, during which they put South Sudan at 69.3% and **zero importations
  occurred anywhere**. Converting their South Sudan figure to a four-week equivalent gives ~0.33
  against my 0.10. This is the strongest available argument that my levels are, if anything, still
  too high rather than too low. Fanelli et al. rank Rwanda, Kenya, Tanzania and Zambia *above* CAR;
  mine now agrees on Rwanda and still disagrees on Kenya, Tanzania and Zambia, because their
  framework carries air travel while mine is dominated by land corridors adjacent to active
  transmission. Flagged, not adjusted.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. WHO's own rapid risk assessment names insufficient laboratory capacity
  and limited BVD experience as a driver for the neighbour class; low-capacity neighbours (CAR, South
  Sudan) therefore have a lower probability of the *observed* event but a higher probability of an
  *undetected* importation seeding transmission. I capture this by raising `q_i`, but crudely — and it
  means the `imported_case` column systematically understates true importation for exactly the
  countries where a missed importation would be worst.
* **Confirmed cases understate true prevalence.** Beni's 74.2% zone-level case fatality, the
  dominance of community deaths in North Kivu's daily confirmations (17 of 31 on 09-05), infection-
  prevention reporting covering only 46% of North Kivu's zones, 10 of 30 decontamination rings
  opened, and the interception of unswabbed bodies at multiple crossings all imply real infectious
  prevalence well above the confirmed count, so every hazard is biased low if the ascertainment
  fraction holds. Against this, the 2026-07-22 harmonisation shows the series can also jump for
  purely administrative reasons, and the 08-31 alert spike (+50.2%) was flagged by INSP itself as
  possibly a reporting-scope artefact.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin
  empirical base: one seeding event in 15 Ugandan importations in 2026, zero in four in 2019, and the
  Nigeria/Mali/Senegal contrast in 2014. Its absolute level is the weakest-supported quantity in the
  `local_transmission` column, which is why those probabilities are reported at the floor for seven
  of the ten neighbours.
* **`ANY_NEIGHBOUR` assumes approximate independence** and is therefore slightly too high: a common
  shock (this week's North Kivu surge is exactly one) raises Uganda's, Rwanda's and Burundi's hazards
  together. The true aggregate at +4 is probably a point or two below 0.50.
