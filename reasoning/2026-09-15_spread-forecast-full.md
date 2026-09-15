# Cross-border BDBV spillover-risk forecast — 2026-09-15

**Forecast date:** 2026-09-15 (Tuesday), from the run context.

**Source (affected) country:** **DRC only.**

**Anchor:** **2026-09-12 — 7 200 cumulative laboratory-confirmed cases and 3 475 confirmed deaths
in DR Congo** (case fatality 48.3%), INSP situation report **N°121** for the reporting day of
12 September 2026.

**Horizons (cumulative):** **+1 = 2026-09-20 (8 d from anchor), +2 = 2026-09-27 (15 d),
+3 = 2026-10-04 (22 d), +4 = 2026-10-11 (29 d)** — Sunday reporting week-endings.

**Output:** `forecasts/spread/2026-09-15_full.csv` — 88 rows = 10 neighbours × 2 events × 4 horizons
+ 8 `ANY_NEIGHBOUR` rows.

**Model script:** `forecasts/spread/2026-09-15_spillover_model.py`. It reads the in-repo series at
run time, reproduces the CSV exactly, and prints every diagnostic quoted below including the
falsification checks and the full self-check, which it executes against the file it has just
written.

**Headline:** `ANY_NEIGHBOUR` `imported_case` = **0.17 / 0.30 / 0.41 / 0.50** across +1…+4,
unchanged from the 2026-09-08 run. The three highest-risk neighbours at +4 are **Uganda 0.31**,
**South Sudan 0.09** and **Rwanda 0.07**. The week's real news is not in the headline but in the
*composition* of the risk: the outbreak jumped to a **seventh province, Sud Ubangi**, on the
Ubangi-river frontier with the Republic of the Congo and the Central African Republic, and both of
those neighbours rise while the two long-standing eastern-corridor neighbours fall.

---

## 0. How the prior forecasts are tracking

A horizon counts as closed when its `horizon_date` falls on or before this anchor (2026-09-12).
Values are read from the prior CSVs themselves, not from the prior reasoning files.

| prior run | horizons now closed | forecast (`ANY_NEIGHBOUR` imported) | outcome at this anchor |
|---|---|---|---|
| 2026-07-28 | +1 … +4 (08-02 → 08-23) | 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +4 (08-09 → 08-30) | 0.16 / 0.29 / 0.41 / 0.52 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 … +4 (08-16 → 09-06) | 0.20 / 0.34 / 0.46 / 0.56 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 … +3 (08-23 → 09-06) | 0.19 / 0.34 / 0.46 | **no importation anywhere** ✔ |
| 2026-08-25 | +1 … +2 (08-30, 09-06) | 0.18 / 0.31 | **no importation anywhere** ✔ |
| 2026-09-01 | +1 (09-06) | 0.15 | **no importation anywhere** ✔ |
| 2026-09-08 | none yet (+1 = 09-13, one day past this anchor) | 0.17 | six of seven days observed, **no importation** |

*(The 2026-09-08 reasoning file quoted the 2026-08-25 run's +2 as 0.33; the CSV says **0.31**, and
the CSV is authoritative.)*

**Not a single laboratory-confirmed BDBV case has been detected in any neighbouring country.** A
programmatic scan of all four summary files for every neighbour name paired with importation,
confirmed-case or alert language again returns nothing: the only non-DRC country records in
`spread_summary.json` remain **Uganda** (`ended`, last confirmed case 2026-06-21), **France**
(2026-06-24, `ended`) and **Germany** (medevac, `active`); the latter two are not land neighbours.
The low-probability side of this forecast has now been correct in all seven prior runs. §3(d) carries
that record as an explicit falsification constraint rather than as rhetoric.

**Where the prior run's source-pressure projection landed.** It projected **559.0** confirmed cases
for the week ending 2026-09-13; six of that week's seven days are observed at this anchor and sum to
**514**, completing to an estimated **588.9** (§3a) — a **−5.1% under-projection**, the smallest
error of the series so far (previous errors: −10.6%, and larger over-projections before that). The
fitted weekly growth ratio moves 0.995 → **0.992** and four-week exposure **2 297 → 2 318 (+0.9%)**.
The epidemic is close to flat at a high level: WHO records the seven-day average falling from its
mid-August peak and rising again in early September.

**The partial-week completion method also validated out-of-sample.** The prior run had to estimate
the week ending 2026-09-06 from six days, and produced **573.7**. That week is now fully observed at
**586.0** — the Sunday day-of-week correction was 2.1% low. Small enough that the same method is
used again unchanged for the week ending 2026-09-13.

---

## 1. Sources

### In-repo (every outbreak, mobility and risk figure below traces to one of these)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; weekly incidence; day-of-week pattern; growth fit; **the anchor** | 2026-09-12 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row. **Flagged:** `insp_fallback.needed = true` for 2026-09-12 — the 09-11 and 09-12 rows come from INSP's own report grid (N°121, `https://insp.cd/sitrep-n121-mvebdb-12-09-2026/`, `SitRep_MVEBDB_121_12_09_2026.pdf`), not from the INRB-UMIE GitHub series, whose latest date is 2026-09-10 (7 022). Both rows are reconciled against INSP's verbatim text below | 2026-09-12 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case **2026-06-21**; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `_metadata.json` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened. Dashboard frozen at 2026-07-28 ("Updated 49 days ago") | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status; **INSP N°119–N°121 quoted verbatim, including the daily provincial splits and INSP N°121's Ituri health-zone breakdown**; **Sud Ubangi / Bulu newly affected 2026-09-10**; per-zone last-confirmed-case dates for all 79 records; realized exportation pathways (Uganda, France, Germany) | INSP 2026-09-12 / WHO 2026-09-06 |
| `data/context-summaries/context_summary.json` | WHO risk levels and Rapid Risk Assessment; WHO/Africa CDC preparedness tiering and the **ten** repeat readiness assessments; named cross-border corridors; PoE traveller volumes and reporting completeness; WHO external situation report 17 (data as of 2026-09-06); **INSP's Fluvial Corridor preparedness call (09-11, 09-12)**; **Sud Ubangi's surveillance blackout (09-11, 09-12)**; Bas-Uele's facility closure, road impassability and absconding patient; Haut-Uele's RCCE stockout and unpaid providers; North Kivu's unpaid CREC actors | INSP 2026-09-12 / WHO 2026-09-06 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation, traveller volumes, alert locations and handling, body-swabbing rates, provincial reporting completeness, the payment strike, missing isolation facilities at the South Kivu crossings; **Uganda's PoE screening, border closure, mobile labs at Bwera and Arua, holding facilities** | INSP 2026-09-13 / WHO 2026-09-06 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO's restated guidance that ERVEBO should **not** be used programmatically for BDBV; the compassionate ERVEBO campaign and the **Buta stock-out (09-05 → 09-12)** | INSP 2026-09-12 / WHO 2026-08-09 |
| `forecasts/spread/2026-07-28_full.csv` … `2026-09-08_full.csv` and `reasoning/*_spread-forecast-full.md` | priors, compared against throughout; §7 lists every change and why | — |

### Web (method, parameters and historical precedent only — **no current-outbreak figure is taken from the web**)

| Source | URL | Accessed / status | Used for |
|---|---|---|---|
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8):1402–8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | **2026-09-15, re-verified verbatim** | branching-process framework for P(onward transmission \| introduction). Introduction-specific reproduction numbers quoted verbatim: travellers **"R = 2.9 transmissions per patient"**, medically evacuated patients **"R = 0.05"**, locally acquired cases **"R = 0.3"**; delayed-control scenario R₀ = 3 with Rc = 0.1 or 0.3 → `q_i` in §3(e) |
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-09-15 (full text 403; **parameters re-verified via search index**) | negative-binomial offspring distribution for EVD: **R = 0.95 (95% CI 0.57–1.34)**, dispersion **k = 0.18**, **72% of individuals generating no further cases**, from 152 transmission-chain cases in Guinea 2014 → the `1 − (k/(k+R))^k` establishment kernel |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | **2026-09-15, re-verified verbatim** | Poisson "≥1 importation" formulation on a per-traveller rate: **"approximately one importation per 23 000 travellers (90% UI: 13 000 – 54 000)"**, worked example **"0.45% (90% UI: 0.20%–0.85%)"** for 100 travellers 11–25 June 2026 from North Kivu and Ituri. Used only as an order-of-magnitude sanity bound (§3d) |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | **2026-09-15, re-verified verbatim** | historical spillover precedent. Kivu 2018–2020: **"3,470"** cases, **"2,287 (66%)"** deaths, **"In 2019, four cases confirmed in Uganda were attributed to cross-border movement from DRC"** → 4 importations into Uganda, **zero** into every other neighbour. 2014: Nigeria, Mali and Senegal each seeded by a single infected traveller. The two prior BDBV outbreaks — **Uganda 2007, 131 cases, 42 deaths (32%)**, confined to Bundibugyo district; **DRC 2012, 62 cases, 34 deaths (55%)** — neither crossing a border |
| Chamla D, Belizaire MRD, Fernandes Co I, Jinadu K, Mamadu I, Atagbaza AO, Janabi MY. *Risk of cross-border spillover from the 2026 Bundibugyo ebolavirus outbreak in Ituri Province, DRC* (SSRN preprint) and its recalibrated Lancet Infect Dis 2026 version | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6794410 · https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext · https://pubmed.ncbi.nlm.nih.gov/42349475/ | 2026-09-15 (full texts 403 / cookie-walled; **abstract findings retrieved via search index**) | **method validation and an external ordering cross-check.** It models exactly this object: importation risk as **"a daily Poisson hazard driven by calibrated infectious prevalence, country-specific cross-border mobility, point of entry detection sensitivity (from WHO Joint External Evaluation assessments), and travel-while-infectious parameters"**. Its 12-week importation probabilities — **Uganda 79.9%, South Sudan 37.5%, Rwanda 3.0%, Burundi 0.4%** (original calibration; the recalibrated version reports 94.2 / 69.3 / 8.6 / 2.0%) — are used **only for their ordering** (§9). No number of mine is taken from it |
| WHO, *Rapid risk assessment — Ebola (Bundibugyo virus disease), DRC, Uganda and countries with land borders adjoining countries with documented BDBV detection*, v3, 06 June 2026 | https://cdn.who.int/media/docs/default-source/_sage-2026/who-rapid-risk-assessment-ebola-bundibugyo-virus-disease--democratic-republic-of-the-congo--uganda--and-countries-with-land-borders-adjoining-countries-with-documented-bdbv-detection-v3.pdf | carried from the 2026-09-08 run (text extracted and verified there) | **method only**: WHO's own framework for the land-border-neighbour class and its three named drivers, of which driver (ii) — *"Insufficient laboratory capacity, coupled with limited experience in BVD surveillance, case management, infection prevention and control, contact tracing, and outbreak response, may reduce the ability of some neighbouring countries to rapidly detect and contain imported cases"* — is the explicit warrant for the detection asymmetry in `q_i` (§3e). It is older than the repo evidence and **no figure is taken from it** |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | carried from the 2026-09-08 run | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural finding that **neighbours account for ~85% of estimated continental risk** |
| Network-based modelling of BDBV importation into Uganda using IOM DTM flow data (medRxiv) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | carried from the 2026-08-18 run | structural prior on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

---

## 2. Frame

### The source set: DRC only — Uganda is a target, not a source

The task framing names "DRC + Uganda" as affected. **The repository is unambiguous that Uganda's
outbreak is over**, and the standing instruction is to adjust the set if the affected set changes:

* `spread_summary.json` carries Uganda at country level with status **`ended`**, `first_case_date`
  2026-05-15, `last_confirmed_case_date` **2026-06-21**; Kampala and Wakiso likewise `ended`.
* Uganda's Ministry of Health **declared the outbreak over on 2026-07-28** (Africa CDC executive
  briefs, repeated on the data of 30–31 July and 1–2 August 2026, and again as *"the outbreak having
  been declared over on 28 July 2026, its figures being excluded from DRC operational indicators"*).
* The newest WHO external situation report in the repo — **report 17, data as of 2026-09-06** —
  *"lists Uganda's outbreak status as ended, with no new confirmed case and no new confirmed death in
  the last seven days and cumulative totals unchanged at 20 confirmed cases and 2 confirmed deaths
  plus 1 probable case and 1 probable death"*.
* The Uganda dashboard's own metadata is frozen at 2026-07-28 ("Updated 49 days ago").

So `source_countries` = **`DRC`** (a single value, no `;`) in every row, as in the seven previous
runs, and **Uganda is a forecast target**. Any confirmed case in Uganda now constitutes a
**re-introduction**, which is exactly what `imported_case` is defined to capture. This keeps the CSV
schema and the eight-run series directly comparable.

`spread_summary.json` records **DRC as `active`** and, at this anchor, **seven** affected
provinces — Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé, South Kivu (`ended`) and, new this
week, **Sud Ubangi** — **62 of 167 affected health zones (37.1%)** and 246 of 3 104 health areas
(7.9%) (INSP N°121, 2026-09-12).

### The anchor, and how it reconciles

The 2026-09-12 row is an **INSP grid fallback** (metadata `insp_fallback.needed = true`), so it is
reconciled against INSP's own verbatim text as quoted in `spread_summary.json`:

| reporting day | INSP report | new confirmed | provincial split (verbatim) | cumulative | CSV row |
|---|---|---|---|---|---|
| 2026-09-11 | N°120 | 91 | North Kivu 50, Ituri 33, Haut-Uélé 6, Tshopo 1, Bas-Uélé 1 | 7 113 / 3 437 | 7 113 / 3 437 ✔ |
| 2026-09-12 | N°121 | 87 | Ituri 44, North Kivu 37, Haut-Uélé 3, Tshopo 3 | 7 200 / 3 475 | 7 200 / 3 475 ✔ |

Both rows reconcile exactly, and every provincial split in §3(b) sums exactly to the national daily
increment in the CSV. Where the INSP grid and an aggregator could disagree, INSP (the national MoH
institute) is taken as authoritative; no aggregator figure is used for the anchor.

The anchor is a **Saturday**, so a one-day partial bucket (Sunday 2026-09-13) sits between the
anchor and the +1 reporting week; §3(a) handles it explicitly.

### Horizons

Weekly WHO AFRO / INSP reporting week-endings are **Sundays** this outbreak — verified: every
`AfroWHO` data-as-of date in `context_summary.json` from 2026-05-24 to **2026-09-06** (WHO external
situation report 17, "data as of 6 September 2026") is a Sunday. `forecast_date` 2026-09-15 is a
Tuesday, so the next four week-endings on or after it are **2026-09-20 / 09-27 / 10-04 / 10-11**,
at **8 / 15 / 22 / 29 days** from the anchor. Probabilities are **cumulative**: the chance the event
is observed by the end of the week ending `horizon_date`.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set. Every risk-relevant judgment below is
either evidence-based from the repository or explicitly labelled a structural prior.*

**On Uganda.** The task's neighbour list omits Uganda because it lists Uganda as an affected source
country. Since the repository puts Uganda's outbreak in the past (above), Uganda moves out of the
source set and into the neighbour set, exactly as in the seven previous runs. It is the single
highest-risk neighbour by a wide margin.

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour: dropping a country between runs would break comparability with seven prior
CSVs, and its exposure is real and repo-documented (Nairobi is a WHO logistics hub for this
response; WHO assessed Kenya's designated isolation units and finalised SOPs specifically for an
importation event; Kenya is among the ten high-priority countries with a completed repeat readiness
assessment). Its probabilities sit in the lower-middle of the differentiated group precisely because
it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24 — an ALIMA intensive-care physician who had worked
  five weeks in Bunia; recovered, no secondary transmission) and **Germany** (medevac of a
  humanitarian logistics worker infected in Bunia to Frankfurt University Hospital, reported
  2026-07-12) appear as country records in `spread_summary.json` but are **not land-border
  neighbours** and are excluded per spec. They are used only as evidence that the responder-travel
  exportation pathway is *realized*, which informs Kenya's coefficients.
* **Ethiopia** is on WHO's Priority 2 list but borders neither DRC nor any affected country, and is
  excluded.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk *to
  neighbours*; it contains no forecast for the affected country itself.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process establishment**
term — the same structure as the seven previous runs, so the series is directly comparable, and the
same object the *Lancet Infect Dis* study describes as a *"daily Poisson hazard driven by calibrated
infectious prevalence, country-specific cross-border mobility, point of entry detection sensitivity,
and travel-while-infectious parameters"* (§1).

```
Lambda_i(w) = sum_p  c_ip * m_p * share_p(w) * cases(w)   +   c_i,SouthKivu * C(w)
P(imported_case by +k)      = 1 - exp( - sum_{w<=k} Lambda_i(w) )
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

### (a) Source pressure — and the partial week

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in
`DRC_numerical_data_daily.csv`:

| week ending | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 |
|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 339 | 460 | **535.5** | 540 | 579 | 640 | 563 | 516 | 586 | **588.9 est** |

The week ending 2026-07-26 contains INSP's 2026-07-22 harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in a single day, footnoted by INSP as not reflecting 24-hour
notifications only). That day is replaced by the median of the week's other six days — the same
adjustment as all seven previous runs, kept for comparability; it sits outside the fitting window in
any case.

**The partial week.** The anchor is a Saturday, so six of the seven days of the week ending
2026-09-13 are observed and sum to **514**. Completing it with the series' own Sunday day-of-week
factor (mean over the nine complete weeks: Sunday runs at **0.890** of the week's mean day) gives a
completed week of **588.9**, i.e. an estimated **74.9** confirmations on Sunday 2026-09-13. That
residual day falls inside the +1 window and is added to it.

**Growth.** A rolling six-week log-linear fit over 08-09 … 09-13 gives a weekly growth ratio of
**0.9924**, damped to **0.9958** by the standing exponent 0.55 (a *structural prior*, unchanged
since the 2026-08-11 run; holding it constant avoids refitting a smoothing parameter to one week's
error). Projected weekly confirmations: **564 / 562 / 560 / 557**. Adding the 09-13 residual to +1
gives horizon exposures of **639 / 562 / 560 / 557** and a **total four-week exposure of 2 318
confirmed cases** (2 297 last week, +0.9%).

### (b) Province split of the source pressure

Realised split over the seven reporting days since the previous anchor, taken from INSP N°115–N°121
as quoted verbatim in `spread_summary.json`. Each row sums exactly to the national daily increment
in the CSV, and the week's total (596) equals the CSV increment 7 200 − 6 604 exactly:

| day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | total |
|---|---|---|---|---|---|---|---|
| 09-06 | 39 | 39 | 4 | 0 | 0 | 0 | 82 |
| 09-07 | 41 | 27 | 3 | 0 | 0 | 0 | 71 |
| 09-08 | 55 | 27 | 2 | 2 | 0 | 0 | 86 |
| 09-09 | 47 | 46 | 6 | 0 | 0 | 0 | 99 |
| 09-10 | 30 | 43 | 6 | 0 | 0 | **1** | 80 |
| 09-11 | 33 | 50 | 6 | 1 | 1 | 0 | 91 |
| 09-12 | 44 | 37 | 3 | 3 | 0 | 0 | 87 |
| **week** | **289 (48.5%)** | **269 (45.1%)** | **30 (5.0%)** | **6 (1.0%)** | **1 (0.2%)** | **1 (0.2%)** | **596** |

These splits are independently corroborated by INSP's own percentage statements quoted in
`context_summary.json` — North Kivu at 47.6% (09-06), 38.0% (09-07), 31.4% (09-08), 46.5% (09-09)
and 53.8% (09-10) of the day's new confirmed cases; Ituri at 57.7% (09-07), 64.0% (09-08) and 47.5%
(09-09) — every one of which reproduces exactly from the table above.

**Forward shares.** North Kivu's realised share is damped slightly below its realised level at +1
(a seven-day window whose daily NK share swung 47.6 / 38.0 / 31.4 / 46.5 / 53.8 / 54.9 / 42.5% is
noisy) and allowed to drift up, continuing the trend WHO's 21-day comparison corroborates
(NK share of newly reported cases 16.7% → 25.9%; Ituri 77.1% → 66.5%; Haut-Uélé 5.7% → 6.8%,
external situation report 17). Normalised:

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.5000 | 0.4919 | 0.4837 | 0.4756 |
| North Kivu | 0.4370 | 0.4439 | 0.4507 | 0.4576 |
| Haut-Uélé | 0.0505 | 0.0510 | 0.0515 | 0.0520 |
| Tshopo | 0.0090 | 0.0092 | 0.0094 | 0.0096 |
| Bas-Uélé | 0.0020 | 0.0024 | 0.0028 | 0.0032 |
| Sud Ubangi | 0.0015 | 0.0017 | 0.0019 | 0.0021 |

The small non-zero Bas-Uélé and Sud Ubangi terms are **structural priors** (both provinces notified
in the week but neither every day).

### (c) Off-share exposure terms and detection multipliers

**South Kivu — closed, still reporting-dark, held.** No confirmed case since 2026-05-29 (**106 days**
at the anchor); province and Miti-Murhesa both `ended`. Against closing it out entirely:
`npi_summary.json` records on **2026-09-12** that the **Kavimvira, Kalundu Port SNCC and Baraka
points of entry still have no isolation facility**, and its PoE reporting completeness is stuck at
**55.5% (5 of 9)**. New this week, INSP records the Sud Ubangi index case as a man who *"had left
South Kivu Province on 10 July 2026"* — a travel history, not necessarily an infection source
(64 days exceeds the BDBV incubation period, and the case transited Kisangani), but evidence that
the South Kivu axis is not yet informative-silent. The residual cluster term is therefore **held**
at `C = [0.60, 0.20, 0.08, 0.04]` confirmed-case-equivalents per week rather than cut again.
Magnitudes are a **structural prior**; the closure, the day count and the reporting blackout are
in-repo facts. It contributes under 0.3% of Rwanda's hazard and about 9% of Burundi's.

**Bas-Uélé — multiplier RAISED 2.1 → 2.4** (reversing last week's cut). Detection there deteriorated
materially over the reporting week: the **Rubi Lisanga reference health centre has been closed for
23 days**, interrupting Buta health zone's priority activities (INSP 09-10); the **Buta ERVEBO
stock-out** that began 09-05 was still suspending vaccination of front-line personnel and detainees
on 09-11 and 09-12; roads are impassable, community-engagement actors are demotivated and INSP
records *"a weak transmission of reports from the health zones"* (09-12); a **patient absconded from
isolation on 09-12** (one of only two exits recorded that day); and **no point-of-entry report at all
was received from Bas-Uélé on 09-09 or 09-10**. Against that, Ganga still confirmed a case on 09-11
and seven patients remained in isolation on 09-12, so the province is not reporting-dark. The
multiplier is a **structural prior**; each fact above is in-repo.

**Sud Ubangi — multiplier 2.8 (NEW, and the run's largest single change).** Declared affected
2026-09-10 on a single **post-mortem community death** (a 23-year-old man in Bulu health zone,
confirmed by post-mortem swab, giving the zone a 100% case fatality). Contact listing was still only
*"under way"* on 09-11, and **all of the province's alert indicators — received, verified, validated
as suspected cases, investigated, transferred — are carried as "not available" for both 09-11 and
09-12**, so only six of the seven affected provinces contribute to the national alert picture; the
province *"appears in none of the report's point-of-entry, infection-prevention, case-management,
risk-communication or logistics sections"*. Its reporting is therefore strictly worse than
Bas-Uélé's, and its multiplier is set above Bas-Uélé's rather than beside it. **Structural prior.**

### (d) Importation hazard — corridor coefficients

`c_ip` is a single **corridor coefficient**: detected importations into neighbour *i* per confirmed
case in DRC province *p*. It bundles corridor movement intensity × P(travelling while infectious) ×
(1 − point-of-entry interception) × P(the importation is laboratory-confirmed and reported).
Units ×10⁻³, i.e. importations per 1 000 confirmed cases. **Bold = changed this run.**

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | **Sud Ubangi** | South Kivu |
|---|---|---|---|---|---|---|---|
| Uganda | **0.1600** | **0.1820** | 0.0170 | 0.0064 | 0.0020 | 0.0020 | 0.0150 |
| South Sudan | **0.0540** | 0.0033 | **0.2050** | 0.0065 | 0.0170 | 0.0030 | 0 |
| Central African Republic | 0.0084 | 0 | 0.0940 | 0.0890 | 1.0000 | **1.1000** | 0 |
| Rwanda | 0.0079 | **0.0620** | 0 | 0.0026 | 0 | 0.0015 | 0.0922 |
| Kenya | 0.0130 | 0.0110 | 0.0040 | 0.0035 | 0.0010 | 0.0010 | 0.0067 |
| Republic of the Congo | 0.0065 | 0.0065 | 0.0140 | 0.1730 | 0.1900 | **0.9500** | 0.0065 |
| Burundi | 0.0045 | **0.0160** | 0 | 0.0045 | 0 | 0.0010 | 0.1356 |
| Tanzania | 0.0038 | **0.0085** | 0 | 0.0040 | 0 | 0.0010 | 0.0504 |
| Zambia | 0.0037 | **0.0065** | 0 | 0.0037 | 0 | 0.0010 | 0.0112 |
| Angola | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0027 | 0.0060 | 0.0041 |

**Two findings drive every coefficient change.**

**(i) The northern-Ituri border axis has gone quiet.** INSP N°121 breaks Ituri's 44 confirmations of
09-12 down health zone by health zone: *"Bunia (14), Rwampara (6), Komanda (5), Nia-Nia (5),
Mongbwalu (4), Damas (3), Lita (3), Mangala (2), Mandima (1) and Tchomia (1)"* — **not one case in
Aru, Ariwara or Mahagi**, the three health zones that constitute WHO's named *Ariwara–Aru–Mahagi*
corridor to Uganda's West Nile region and onward to Eastern Equatoria, South Sudan.
`spread_summary.json` puts their last confirmed cases at **Aru 2026-08-28 (15 d)**, **Ariwara
2026-08-17 (26 d)** and **Mahagi 2026-07-27 (47 d, status `silent`)**. Ituri's residual activity has
instead rotated **west**, along the Bunia–Komanda–Mambasa–Nia-Nia–Kisangani axis. Hence the Ituri
coefficient cuts for the two border-corridor neighbours (Uganda 0.1680 → 0.1600; South Sudan
0.0570 → 0.0540) and, conversely, sustained weight on the Tshopo/fluvial channel.

**(ii) The North Kivu surge is in the far north of the province.** WHO external situation report 17
records North Kivu at *"its highest incidence since the start of the outbreak"*, past 1 000
cumulative confirmed cases, and the province took 45.1% of the week's confirmations. But every
active North Kivu health zone in `spread_summary.json` sits on the **Beni–Butembo–Lubero axis**
(Beni, Butembo, Katwa, Oicha, Kyondo, Masereka, Musienene, Kalunguta, Lubero, Vuhovi, Mabalako,
Mutwanga, Biena, Manguredjipa, Kayna) — 250–350 km from the Rwandan and Burundian borders — while
**Goma health zone has carried status `ended` since 2026-05-25 (110 days)**. Decisively, WHO's own
list of this outbreak's *cross-border* routes — *"the Ariwara-Aru-Mahagi corridor … and the
Bunia-Nizi-Mahagi, Bunia-Tchomia (Lake Albert) and Beni-Kasindi corridors"* — contains **no
DRC–Rwanda or DRC–Burundi crossing**; WHO names Butembo–Beni–Goma only as an *internal* corridor
connecting the epicentre to a major population centre. So North Kivu's share rise is **not** passed
through one-for-one to the southern-border neighbours: their NK coefficients are cut (Rwanda
0.0840 → 0.0620, Burundi 0.0190 → 0.0160, Tanzania 0.0095 → 0.0085, Zambia 0.0072 → 0.0065), which
holds Rwanda roughly flat rather than raising it. **Uganda's** NK coefficient (Beni–Kasindi, which
sits *on* the surging axis) is cut only slightly, and for a different reason: another week of zero detected importations out of a *surging* North Kivu is itself evidence the coefficient
was set a little high.

**One coefficient is raised, not cut: South Sudan's Haut-Uélé channel (0.1880 → 0.2050).**
Haut-Uélé is South Sudan's principal remaining channel now that northern Ituri is quiet, and
**Haut-Uélé's own detection degraded sharply this week**: point-of-entry reporting completeness fell
to **54.5% (6 of 11)** on 09-11 with five points (Dusu, Apodo, Aungba, Gossamu, Doko) off-network
for lack of connectivity; INSP records a **total stock-out of visibility tools and communication
materials across all of the province's affected health zones** (09-09 → 09-11); response providers
have been **unpaid for more than two months**; a **persistent refusal of enumeration at Tely (Isiro
health zone)** and a circulating rumour that *"the sick are being shut in under the tents of the
Isiro general referral hospital"* are listed among its community challenges on 09-07, 09-08 and
09-09. Worse detection in the source province means more undetected infectious movement across that
border, so the coefficient rises even though the province's case share barely moved.

**Sud Ubangi is a new column for every neighbour**, and its two large entries are **CAR 1.1000** and
**Republic of the Congo 0.9500**. Sud Ubangi fronts the **Ubangi river border with the Republic of
the Congo** along its whole western edge and contains **Zongo, directly opposite Bangui**, the CAR
capital and the principal CAR–DRC crossing. INSP's key messages of **2026-09-11 and 09-12** call for
preparedness and response to be strengthened *"in the provinces of the Fluvial Corridor"* and, on
09-12, *"in the provinces of the Fluvial Corridor and the other at-risk provinces"*, placing the
Congo/Ubangi river axis among the priority actions. Magnitudes are **structural priors**; the
province's affected status, its reporting blackout and INSP's fluvial-corridor warning are in-repo
facts.

**Share-weighted per-case corridor intensity (×10⁻³).** The raw figure is directly comparable with
the 2026-09-08 run's published value; the *effective* figure additionally applies the Bas-Uélé and
Sud Ubangi detection multipliers that the hazard itself uses, and is the better guide for CAR and
the Republic of the Congo, whose exposure runs mainly through those two provinces.

| neighbour | raw, this run | raw, 2026-09-08 | change | **effective, this run** | multiplier uplift |
|---|---|---|---|---|---|
| Uganda | 0.1605 | 0.1650 | −2.8% | 0.1605 | +0.0% |
| South Sudan | 0.0389 | 0.0469 | −17.1% | 0.0389 | +0.1% |
| Rwanda | 0.0311 | 0.0314 | −1.1% | 0.0311 | +0.0% |
| Central African Republic | 0.0134 | 0.0134 | −0.0% | **0.0192** | **+43.1%** |
| Republic of the Congo | 0.0102 | 0.0083 | +22.4% | **0.0133** | **+30.5%** |
| Kenya | 0.0115 | 0.0118 | −2.2% | 0.0115 | +0.0% |
| Burundi | 0.0093 | 0.0088 | +5.5% | 0.0093 | +0.0% |
| Tanzania | 0.0057 | 0.0054 | +4.7% | 0.0057 | +0.0% |
| Zambia | 0.0047 | 0.0046 | +2.7% | 0.0047 | +0.1% |
| Angola | 0.0039 | 0.0039 | +0.8% | 0.0040 | +0.6% |

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  **1 040** confirmed cases between Uganda's first case (2026-05-15) and its last (2026-06-21) —
  **1.44 × 10⁻²** importations per DRC confirmed case, reflecting an exceptional pathway (routine
  Congolese medical referral from Ituri into Hoima/Kampala plus the DRC–Uganda trucking route)
  *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **6 152** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 4.88 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 5.40 × 10⁻⁴).

Uganda's coefficients imply a share-weighted rate of **1.61 × 10⁻⁴ per source case**, an expectation
of **0.987** importations over that post-closure window, and **P(observe zero) = 0.373**. The model
is not falsified by the zero, but the margin keeps narrowing (0.485 → 0.431 → 0.400 → **0.373**).

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate after 0 events in 6 152 source cases, the predictive probability of ≥1 importation over
the next 2 318 source cases is **0.148** under a Jeffreys Gamma(0.5, N) posterior and **0.274** under
a flat Gamma(1, N). My province-resolved Uganda value at +4 is **0.311**, i.e. still **above** the
flat-prior ceiling. The excess comes from information a single-rate model cannot see — North Kivu at
record incidence with Kasindi still generating validated alerts — but it remains the number in this
forecast I would most readily revise down (§9).

**Zero-history constraint.** Nine neighbours other than Uganda × 7 200 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.926**, i.e. **P(observing zero) = 0.396** — consistent with the record, and
slightly *less* strained than last week (0.412 → 0.396 is the model becoming marginally more
conservative relative to the growing case count). Per-neighbour historical expectations: South Sudan
0.280, Rwanda 0.224, CAR 0.096, Kenya 0.083, Republic of the Congo 0.073, Burundi 0.067, Tanzania
0.041, Zambia 0.034, Angola 0.028. *(This diagnostic applies current shares to the whole cumulative
case count and therefore overstates Rwanda, whose North Kivu channel only became large recently.)*

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ imported cases per source case
into the single most-connected neighbour and effectively zero elsewhere. My forward coefficient for
Uganda (1.61 × 10⁻⁴) sits an order of magnitude below that, and far below it for everyone else. The
two prior BDBV outbreaks (Uganda 2007, 131 cases, confined to Bundibugyo district; DRC 2012, 62
cases) exported nothing at all, which is why the base rates here are low in absolute terms.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers leaving
the outbreak region. DRC's monitored points recorded **270 138 movements on 2026-09-09, 180 107 on
09-10, 269 580 on 09-11 and 260 928 on 09-12** at 97.7–98.2% screening coverage; naively applying
ECDC's rate to those totals would predict ~11 importations per day, which is absurd — precisely
because DRC's PoE counts are dominated by short-range circulation *inside* the affected provinces,
not by people leaving the outbreak region and crossing an international frontier. ECDC is used only
as a reminder that per-traveller rates cannot be read off PoE volumes; the in-repo Uganda
calibration remains the anchor.

### (e) Local transmission

`q_i` = P(≥1 *detected* onward generation | importation). Branching process with negative-binomial
offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): **0.162** at R = 0.3 (immediate
isolation — Toth's "locally acquired" R), **0.282** at R = 0.95 (Althaus's mean R), **0.400** at
R = 2.9 (Toth's traveller R). Empirical anchors from the repo and CDC: **Uganda 2026** — 15
importations produced one seeding event and 5 local cases; **Uganda 2019** — 4 importations, no
onward generation; **West Africa 2014** — Nigeria (20 cases) and Mali (8) seeded onward transmission,
Senegal (1) did not.

Assigned, ordered by how late a first case would plausibly be detected — which is exactly the
asymmetry WHO's rapid risk assessment driver (ii) prescribes. **All are structural priors.**

| | CAR | South Sudan | RoC | Tanzania | Angola | Burundi | Zambia | Rwanda | Kenya | Uganda |
|---|---|---|---|---|---|---|---|---|---|---|
| `q_i` | **0.35** | 0.32 | 0.29 | 0.26 | 0.26 | **0.25** | 0.25 | 0.17 | 0.17 | 0.14 |

Two changes this run, both driven by the same in-repo fact. WHO's list of high-priority countries
with a **completed repeat readiness assessment** grew from nine to **ten of eleven** as of
2026-09-06, *"Burundi being newly added to the previous nine"* — Burundi had been **the only
neighbour with no repeat assessment recorded anywhere in the repo**, which is why it carried an
elevated `q`. That gap is now closed, so **Burundi 0.27 → 0.25**. CAR is trimmed **0.36 → 0.35** on
its own accumulating preparedness record (repeat readiness assessment completed, continuing WHO
regional technical deployments, and it hosted the 14–15 August Bangui meeting at which CAR, DRC, the
Republic of the Congo, South Sudan and Uganda *"identified priority risk corridors and developed a
draft multi-country collaboration framework and operational plan for cross-border preparedness"*).
Regional technical deployments continue in **Burundi, CAR, DRC and South Sudan**.

`g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
generation inside the window; the non-zero value at +1 allows for an importation that already
occurred undetected before the anchor. **This construction guarantees `local_transmission ≤
imported_case` and monotonicity by design.** Held unchanged. **Structural prior.**

**No vaccine damping.** `pharma_summary.json` records that WHO's guidance is explicit that licensed
**ERVEBO should not be used programmatically for BDBV** (insufficient evidence of cross-protection),
that there is **still no licensed BDBV vaccine** (Oxford ChAdOx1 BDBV and Moderna mRNA-1469 both
Phase I), and that the compassionate ERVEBO campaign in DRC ran **out of stock at Buta from 09-05
through at least 09-12**. Neighbours therefore have no validated ring-vaccination tool, so `q_i` is
not reduced on pharmaceutical grounds.

### (f) Reporting floor

Probabilities are floored at **0.01** so no cell reports 0.00 for a genuinely non-zero rare event.
Most `local_transmission` cells and the three lowest `imported_case` rows sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored values
would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true 0.0055 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
*reported* per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies and the aggregate is, if anything, slightly too high. The correlation
matters most between **Uganda and South Sudan** (both fed by northern Ituri and the Haut-Uélé axis)
and — newly this run — between **CAR and the Republic of the Congo**, which now share the Sud Ubangi
and Bas-Uélé channels almost exactly. A single further confirmation in Sud Ubangi would move both
together.

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO's standing risk level, restated 2026-09-06:** risk of further spread **very high** within
  DRC and **high** for neighbouring countries sharing land borders, **low** elsewhere in Africa and
  globally, *"reflecting sustained transmission, continued geographic expansion, high mortality,
  population mobility, insecurity and persistent response challenges."*
* **The outbreak is still uncontrolled and now geographically heterogeneous.** WHO (06 Sep): the
  national seven-day average fell from its mid-August peak then rose again in early September; Ituri
  declined 18.3% between consecutive 21-day periods but with renewed transmission in several health
  zones; North Kivu at record incidence; Haut-Uélé sustained; Tshopo and Bas-Uélé low but
  intermittent; *"transmission is shifting geographically rather than declining uniformly."*
* **A widening footprint stretching the response.** WHO (06 Sep): the affected provinces now cover
  ~630 000 km², which *"increases the risk that emerging transmission may not be detected or
  contained rapidly."* And the detection-to-containment gap is wide: of 2 480 validated suspected
  cases investigated in the week to 06 Sep (100%), only **1 319 (53.2%) were isolated and
  transferred** to a treatment centre.
* **Borders stay open by design.** Africa CDC and WHO *"do not recommend restrictions on travel or
  trade"* and advise *"open borders with strengthened screening, contact follow-up and referral at
  points of entry and control — in particular in the border areas around Mahagi, Aru and Ariwara."*
  The interception system is real: **260 928 travellers passed DRC's points of entry and control on
  09-12 with 97.9% screened**, all strategic points functional, reporting completeness 90.6%.
* **But interception is leaky where it matters.** On 09-12, of five bodies intercepted at Ituri
  points of control (three at Kasenyi/Tchomia, two in Mahagi health zone), **three passed without
  any swab documentation — only 40% of bodies swabbed or secured in the province, 50% nationally**.
  Insecurity still prevents commissioning the Avakubi point of control; a payment strike has run
  through Ituri's points of control (Nzebi, Galay, Base Yedi and others) all week; only **18 of
  Tshopo's 30 planned points of control** are activated; South Kivu's completeness is 55.5% and
  Haut-Uélé's 54.5%; **Bas-Uélé filed no point-of-entry report at all on 09-09 or 09-10**.
* **Regional preparedness is broad but uneven.** 31 of 47 WHO African Region Member States (66%)
  have submitted readiness assessments; ten of the eleven high-priority countries have completed a
  **repeat** assessment (Angola, Burundi, CAR, South Sudan, Tanzania, Kenya, Republic of the Congo,
  Rwanda, Uganda, Zambia); regional technical deployments continue in Burundi, CAR, DRC and South
  Sudan; cross-border preparedness is being strengthened *"through enhanced coordination among the
  Democratic Republic of the Congo, Uganda, the Central African Republic and South Sudan."*

### Uganda — highest risk by a wide margin (imported +4 = **0.31**, local +4 = **0.04**)

*Down from 0.32 last week.*

**For.** Uganda is the only neighbour with **realized importation precedent in this outbreak** — 15
imported confirmed cases, 5 locally acquired, 2 deaths — and the precedent in the *previous* DRC
outbreak too (4 cases in 2019). The pathways are structural, not accidental: routine Congolese
medical referral from Ituri into Hoima and Kampala, and the DRC–Uganda trucking route, whose last
case was *"a truck driver operating along the Democratic Republic of the Congo–Uganda international
route who developed symptoms on 15 June 2026, entered Uganda on 19 June 2026 and was isolated on
20 June 2026."* North Kivu — whose Beni–Kasindi corridor WHO names as a cross-border route — is at
its **highest incidence since the outbreak began** and took 45.1% of the week's confirmations, and
the Kasindi point of entry / Foner Kasindi point of control have repeatedly generated validated live
alerts and intercepted bodies through late August and September. Lake Albert (Bunia–Tchomia)
remains a named route and Tchomia confirmed a case on 09-12. WHO continues to name Uganda among the
countries at *"particularly high risk of importation."*

**Against.** Official crossings with DRC have been closed to non-essential travel since 2026-05-27;
32 points of entry screen inbound and outbound travellers with holding facilities for high-risk
travellers; **mobile laboratories sit at Bwera (Kasese) and Arua City**, on the two relevant border
axes, with sub-24-hour turnaround; 826 contacts were closed out with 100% follow-up; nationwide
non-trauma-death swabbing continues. And the **Ariwara–Aru–Mahagi corridor is quiet** — no case in
any of the three zones in INSP N°121's Ituri breakdown, Mahagi `silent` at 47 days.

**Net.** Uganda's raw corridor intensity falls 2.8%, entirely from the northern-Ituri quiescence and
a small Beni–Kasindi trim, while exposure is flat. Twelve straight weeks of zero importations against
6 152 source cases now bound the post-closure rate at ≤ 4.88 × 10⁻⁴ per case. I take Uganda down one
point to **0.31** at +4 — a deliberate, small move: the corridor is quieter than a month ago but the
surging province is the one that feeds Kasindi. `local` stays **0.04**: Uganda has the lowest `q`
(0.14) of any neighbour, because its detection would be fastest — mobile labs on the border, an
80+ bed treatment unit, a rehearsed contact-tracing system.

### South Sudan — second (imported +4 = **0.09**, local +4 = **0.02**)

*Down from 0.10 last week.*

**For.** WHO names South Sudan, with Uganda and CAR, among the countries at *"particularly high risk
of importation given their proximity, established cross-border population movements and connectivity
along major mobility corridors."* Its channel is now overwhelmingly **Haut-Uélé**, where transmission
is sustained (30 confirmations this week; Pawa 09-11, Isiro 09-11, Wamba 09-10, Boma Mangbetu 09-12)
and where detection has visibly degraded: PoE completeness **54.5%**, five points off-network, a
**total stock-out of communication materials in every affected health zone**, providers unpaid for
over two months, enumeration refused at Tely, and a hospital rumour circulating in Isiro. That is the
combination — active transmission plus failing surveillance — most likely to let an infectious
traveller cross undetected. The Ariwara–Aru corridor also runs onward to Eastern Equatoria.

**Against.** The northern-Ituri leg of that corridor is quiet (above). South Sudan has completed a
repeat readiness assessment, has received regional technical deployments since July (two treatment
units assessed, >80 frontline workers in a master training-of-trainers in Juba), and is inside the
four-country cross-border coordination arrangement with DRC, Uganda and CAR.

**Net.** The Ituri share drop outweighs the Haut-Uélé coefficient rise: raw intensity falls 17.1% to
0.0389. **0.09** at +4. `q = 0.32` — second highest — because first-case detection in Eastern
Equatoria would plausibly be late; `local` **0.02**.

### Rwanda — third, essentially flat (imported +4 = **0.07**, local +4 = **0.01**)

*Unchanged from 0.07 last week.*

**For.** North Kivu at record incidence with a 45.1% share; WHO names **Butembo–Beni–Goma** as a
corridor connecting the epicentre to a major population centre, and Goma–Gisenyi is one of the
busiest land crossings in Africa. South Kivu's Bukavu axis adds a small residual.

**Against, and decisively.** Every active North Kivu zone is on the Beni–Butembo–Lubero axis,
250–350 km north of Rwanda; **Goma health zone has been `ended` for 110 days**; and WHO's own list
of this outbreak's **cross-border** routes contains no DRC–Rwanda crossing at all — Butembo–Beni–Goma
is listed as *internal*. Rwanda has completed a repeat readiness assessment.

**Net.** The share rise (+45% for North Kivu) and the coefficient cut (−26%) nearly cancel: raw
intensity 0.0311, −1.1%. **0.07** at +4, held. `q = 0.17` (low — strong detection capacity), `local`
**0.01**. This is the neighbour where my number diverges most from the external stochastic model
(§9).

### Central African Republic — fourth, and the run's largest riser (imported +4 = **0.05**, local +4 = **0.01**)

*Up from 0.04 last week — the only `imported_case` value to rise.*

**For.** The outbreak reached **Sud Ubangi** on 2026-09-10, and Sud Ubangi contains **Zongo,
directly across the Ubangi from Bangui** — the principal CAR–DRC crossing and the CAR capital. The
province is **not transmitting any surveillance data**: every alert indicator "not available" on both
09-11 and 09-12, contact listing still under way, absent from every operational section of the
report. The index case was a post-mortem community death, i.e. detected only after death. Bas-Uélé,
CAR's other land channel, deteriorated in parallel (23-day facility closure, ERVEBO stock-out,
impassable roads, an absconding patient, no PoE report on two days). WHO names CAR among the three
countries at particularly high risk of importation. The Haut-Uélé and Tshopo channels add further
weight.

**Against.** CAR has completed a repeat readiness assessment, receives continuing WHO regional
deployments, and hosted the Bangui corridor meeting. Sud Ubangi's absolute case count is one.

**Net.** Raw intensity is flat at 0.0134 but the **effective** (multiplier-inclusive) intensity is
**0.0192, +43%** — the largest move of the run. **0.05** at +4. `q` is the highest of any neighbour
at **0.35** (trimmed from 0.36): CAR combines the weakest health system in the set with a capital
city sitting on the crossing, so a first case would plausibly be detected late; `local` **0.01**
(the unrounded value, 0.0144, is the highest non-Uganda/non-South-Sudan local value).

### Republic of the Congo — fifth, and the run's largest proportional riser (imported +4 = **0.03**, local +4 = **0.01**)

*Up from 0.02 last week.*

**For.** Sud Ubangi fronts the **Ubangi river border with the Republic of the Congo along its entire
western edge**, and the Congo-river fluvial system connects Kisangani (Tshopo, which confirmed cases
on 09-08, 09-11 and 09-12 in Mangobo, Bafwasende and Makiso-Kisangani) to Brazzaville. **INSP itself
now names the risk**: its key messages of 09-11 and 09-12 call for preparedness and response to be
strengthened *"in the provinces of the Fluvial Corridor"* — an in-repo, national-authority
statement that this axis is the one to watch. Tshopo's own point-of-entry coverage is the weakest in
the country at **18 of 30 planned points activated**. RoC has completed a repeat readiness
assessment and was at the Bangui meeting.

**Against.** River travel is slow relative to the incubation period, which cuts both ways — it gives
more time for symptoms to appear en route, but also more time undetected outside any surveillance
system. Absolute case numbers in Tshopo (6 this week) and Sud Ubangi (1) are small.

**Net.** Raw intensity +22.4%; **effective intensity 0.0133, +30.5%**. **0.03** at +4. `q = 0.29`;
`local` **0.01**.

### Kenya (imported +4 = **0.03**, local +4 = **0.01**)

Second-order: no land border with DRC. Its exposure is the **responder-travel pathway that has
already fired twice** — France (24 June, ALIMA physician) and Germany (medevac to Frankfurt) — with
Nairobi a WHO logistics hub and a natural transit point for the response workforce, plus Uganda
transit. Countervailing: designated isolation units assessed, SOPs finalised specifically for an
importation event, repeat readiness assessment completed, and Kenya would almost certainly detect an
arriving case quickly (`q = 0.17`). Unchanged at **0.03** / **0.01**; raw intensity −2.2%.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

Channel is South Kivu (Uvira/Kavimvira), where **the Kavimvira, Kalundu Port SNCC and Baraka points
of entry still have no isolation facility** as of 09-12 and reporting completeness is 55.5% — but
where there has been **no confirmed case for 106 days**. The North Kivu surge helps Burundi only
weakly and indirectly, for the same geography reason as Rwanda. Raw intensity +5.5%. Held at
**0.02** / **0.01**. `q` cut **0.27 → 0.25** because WHO's 06 Sep report adds Burundi to the
repeat-readiness list, closing the one preparedness gap that had singled it out.

### Tanzania (**0.01**), Zambia (**0.01**) and Angola (**0.01**)

All three sit on the reporting floor for both events at every horizon, and all three are genuinely
differentiated underneath it (unrounded +4 `imported_case`: Tanzania 0.0132, Zambia 0.0110, Angola
0.0091). Tanzania and Zambia are fed almost entirely by the dormant South Kivu / Lake Tanganyika
axis; Angola by the long fluvial route toward Kinshasa, with a small new Sud Ubangi term. All three
have completed repeat readiness assessments. None has any active transmission within several hundred
kilometres of its border, and none has any importation precedent in this or any prior BDBV outbreak.
Their North Kivu coefficients are trimmed for the same "surge is in the far north" reason as
Rwanda's and Burundi's.

---

## 5. Reported and unrounded probabilities

`imported_case` (unrounded → reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0975 → **0.10** | 0.1753 → **0.18** | 0.2461 → **0.25** | 0.3105 → **0.31** |
| South Sudan | 0.0246 → **0.02** | 0.0455 → **0.05** | 0.0658 → **0.07** | 0.0854 → **0.09** |
| Rwanda | 0.0197 → **0.02** | 0.0369 → **0.04** | 0.0539 → **0.05** | 0.0707 → **0.07** |
| Central African Republic | 0.0122 → **0.01** | 0.0236 → **0.02** | 0.0357 → **0.04** | 0.0485 → **0.05** |
| Republic of the Congo | 0.0084 → **0.01** | 0.0162 → **0.02** | 0.0243 → **0.02** | 0.0327 → **0.03** |
| Kenya | 0.0074 → **0.01** | 0.0138 → **0.01** | 0.0201 → **0.02** | 0.0263 → **0.03** |
| Burundi | 0.0060 → **0.01** | 0.0112 → **0.01** | 0.0165 → **0.02** | 0.0217 → **0.02** |
| Tanzania | 0.0036 → **0.01** | 0.0068 → **0.01** | 0.0100 → **0.01** | 0.0132 → **0.01** |
| Zambia | 0.0030 → **0.01** | 0.0057 → **0.01** | 0.0083 → **0.01** | 0.0110 → **0.01** |
| Angola | 0.0025 → **0.01** | 0.0047 → **0.01** | 0.0069 → **0.01** | 0.0091 → **0.01** |
| **ANY_NEIGHBOUR** | 0.1736 → **0.17** | 0.3021 → **0.30** | 0.4110 → **0.41** | 0.5031 → **0.50** |

`local_transmission` (unrounded → reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0020 → **0.01** | 0.0098 → **0.01** | 0.0224 → **0.02** | 0.0370 → **0.04** |
| South Sudan | 0.0012 → **0.01** | 0.0058 → **0.01** | 0.0137 → **0.01** | 0.0232 → **0.02** |
| Central African Republic | 0.0006 → **0.01** | 0.0033 → **0.01** | 0.0081 → **0.01** | 0.0144 → **0.01** |
| Rwanda | 0.0005 → **0.01** | 0.0025 → **0.01** | 0.0060 → **0.01** | 0.0102 → **0.01** |
| Republic of the Congo | 0.0004 → **0.01** | 0.0019 → **0.01** | 0.0046 → **0.01** | 0.0081 → **0.01** |
| Burundi | 0.0002 → **0.01** | 0.0011 → **0.01** | 0.0027 → **0.01** | 0.0046 → **0.01** |
| Kenya | 0.0002 → **0.01** | 0.0009 → **0.01** | 0.0022 → **0.01** | 0.0038 → **0.01** |
| Tanzania | 0.0001 → **0.01** | 0.0007 → **0.01** | 0.0017 → **0.01** | 0.0029 → **0.01** |
| Zambia | 0.0001 → **0.01** | 0.0006 → **0.01** | 0.0014 → **0.01** | 0.0023 → **0.01** |
| Angola | 0.0001 → **0.01** | 0.0005 → **0.01** | 0.0012 → **0.01** | 0.0020 → **0.01** |
| **ANY_NEIGHBOUR** | 0.0055 → **0.01** | 0.0269 → **0.03** | 0.0623 → **0.06** | 0.1039 → **0.10** |

---

## 6. Self-check

Executed by the model script against the CSV it has just written — all pass:

* header matches the required schema exactly;
* **88 rows** = 10 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows; **8 rows per
  neighbour** and 8 aggregate rows;
* DRC never appears as a `neighbour_country`;
* all probabilities in [0, 1], and all **strictly interior** — no 0.00 and no 1.00 anywhere;
* **non-decreasing across +1 → +4** for every neighbour × event;
* **`local_transmission ≤ imported_case`** at every neighbour × horizon (guaranteed by construction
  in §3e, and re-checked after rounding);
* **`max_i p_i ≤ ANY ≤ Σ_i p_i`** per event × horizon against the *reported* values:
  imported 0.10 ≤ 0.17 ≤ 0.21 / 0.18 ≤ 0.30 ≤ 0.36 / 0.25 ≤ 0.41 ≤ 0.50 / 0.31 ≤ 0.50 ≤ 0.63;
  local 0.01 ≤ 0.01 ≤ 0.10 / 0.01 ≤ 0.03 ≤ 0.10 / 0.02 ≤ 0.06 ≤ 0.11 / 0.04 ≤ 0.10 ≤ 0.14;
* horizon dates and `days_from_anchor` offsets consistent: (+1, 2026-09-20, 8), (+2, 2026-09-27, 15),
  (+3, 2026-10-04, 22), (+4, 2026-10-11, 29).

---

## 7. What changed since the 2026-09-08 prior, and why

| | 2026-09-08 | 2026-09-15 | why |
|---|---|---|---|
| anchor | 2026-09-05, 6 604 confirmed | **2026-09-12, 7 200 confirmed** | one more reporting week (596 confirmations) |
| four-week exposure | 2 297 | **2 318** (+0.9%) | growth ratio 0.995 → 0.992; epidemic close to flat at a high level |
| affected provinces | 6 | **7** | **Sud Ubangi (Bulu health zone) declared affected 2026-09-10** |
| Ituri share (+1) | ~0.60 | **0.50** | realised 48.5%; WHO 21-day share 77.1% → 66.5% |
| North Kivu share (+1) | ~0.30 | **0.437** | realised 45.1%; record provincial incidence |
| Uganda imported +4 | 0.32 | **0.31** | Ariwara–Aru–Mahagi quiet; eighth zero week narrows the rate bound |
| South Sudan imported +4 | 0.10 | **0.09** | Ituri share drop outweighs the Haut-Uélé coefficient rise |
| Rwanda imported +4 | 0.07 | **0.07** | NK share rise cancelled by the "surge is 300 km north" cut |
| **CAR imported +4** | 0.04 | **0.05** | **Sud Ubangi (Zongo–Bangui) + Bas-Uélé deterioration** |
| **RoC imported +4** | 0.02 | **0.03** | **Sud Ubangi/Ubangi-river frontage + INSP's Fluvial Corridor call** |
| Burundi `q` | 0.27 | **0.25** | WHO 06 Sep adds Burundi to the repeat-readiness list |
| CAR `q` | 0.36 | **0.35** | repeat readiness, regional deployments, Bangui corridor meeting |
| Bas-Uélé multiplier | 2.1 | **2.4** | 23-day facility closure, ERVEBO stock-out, absconding patient, no PoE reports |
| Sud Ubangi multiplier | — | **2.8 (new)** | zero surveillance data on 09-11 and 09-12; contact listing incomplete |
| `ANY_NEIGHBOUR` imported | 0.17 / 0.30 / 0.41 / 0.50 | **0.17 / 0.30 / 0.41 / 0.50** | falls and rises offset almost exactly |

**The one-line summary of the week:** the headline aggregate did not move, but the risk **rotated
west**. A month ago essentially all of the spillover hazard ran east through Ituri into Uganda and
South Sudan. This week the eastern border corridor went quiet while the outbreak opened a seventh
province on the Ubangi river, and CAR and the Republic of the Congo were the only two neighbours to
rise.

---

## 8. Leading indicators to watch

Ordered by how much a single observation would move this forecast.

1. **A second confirmed case in Sud Ubangi**, and above all one in **Zongo** or anywhere on the
   Ubangi frontage. A single Zongo case would roughly double CAR's hazard and would move the
   Republic of the Congo with it. Equally informative in the other direction: 21 days with no second
   case would retire the province and take CAR back to ~0.04.
2. **Sud Ubangi filing any surveillance data at all.** The multiplier of 2.8 rests entirely on the
   province reporting nothing. The first day its alert indicators appear, that number should be cut
   hard.
3. **Whether North Kivu's surge moves south.** Every active zone is currently north of Kayna. A
   confirmed case in **Rutshuru, Nyiragongo or Goma** would be the single most important signal for
   Rwanda, and would justify reversing the entire North Kivu coefficient cut for Rwanda and Burundi.
4. **Any confirmation in Aru, Ariwara or Mahagi.** Their quiescence is what took Uganda and South
   Sudan down this run; a single case in any of the three reverses it.
5. **Haut-Uélé's point-of-entry reporting completeness.** It has fallen to 54.5%. Sustained recovery
   above ~80% would justify unwinding the South Sudan coefficient rise; further decline, or the
   province going dark as Bas-Uélé did, would justify raising it again.
6. **Bas-Uélé's operational indicators** — Rubi Lisanga reopening, ERVEBO resupply at Buta, PoE
   reports resuming. Each would cut the 2.4 multiplier.
7. **Tshopo's point-of-control activation (18/30)** and any Kisangani-hub case. Kisangani is the
   pivot between the eastern and fluvial axes; WHO has flagged it specifically for *"longer-distance
   dissemination towards Kinshasa."*
8. **The DRC payment strikes** (Ituri points of control, Haut-Uélé providers unpaid >2 months, North
   Kivu CREC actors unpaid >3 months). These degrade exactly the detection layer whose failure is
   what turns internal transmission into an undetected border crossing.
9. **Uganda's border-closure status.** The repo's last explicit confirmation that the DRC–Uganda
   travel restrictions remain in place is **2026-07-19**. If they have lapsed, Uganda's coefficients
   are too low — this is the largest unmonitored countervailing assumption in the forecast.
10. **The national trend.** Two consecutive weeks above ~650 confirmations would raise exposure
    enough to move `ANY_NEIGHBOUR` by ~0.05 on its own.

---

## 9. Key uncertainties

1. **Uganda's +4 sits above the purely empirical ceiling.** The single-rate flat-prior predictive
   value is 0.274 against my 0.311. I justify the excess by information a single-rate model cannot
   see (record North Kivu incidence feeding Kasindi), but this is the number most likely to be too
   high. If another zero week arrives with the Ariwara-Aru-Mahagi corridor still quiet, it should
   come down to ~0.28.
2. **Rwanda diverges most from the external model.** The *Lancet Infect Dis* stochastic study puts
   South Sudan 8–12× above Rwanda; I have them at 1.3×. My ratio reflects in-repo evidence that
   study's calibration (anchored at 598 cumulative cases in early June, before North Kivu grew)
   could not have used. But the divergence is large and it is a genuine disagreement with a
   published model, not a rounding artefact. If forced to move, I would move Rwanda down rather than
   South Sudan up.
3. **The Sud Ubangi coefficients are the least-evidenced numbers in the run.** CAR 1.1 and RoC 0.95
   per 1 000 cases are **structural priors** built on the province's geography (Zongo–Bangui, the
   Ubangi frontage) plus INSP's Fluvial Corridor warning. The repo contains **no mobility data for
   that border at all** — no traveller counts, no point-of-entry records, nothing. The province is
   also absent from every operational section of INSP's reports, so there is no way to check the
   interception term. These could be wrong by a factor of two in either direction.
4. **The province is one case.** Sud Ubangi's entire contribution rests on a single post-mortem
   community death whose stated travel history (left South Kivu on 10 July, transited Kisangani) is
   **64 days before confirmation** — far longer than the BDBV incubation period. The case may
   therefore represent a longer, unobserved local chain, or a source elsewhere entirely. Both
   possibilities argue for the high multiplier; neither is established.
5. **Undetected importations may already exist.** Every probability here is for a *detected,
   laboratory-confirmed* case. WHO's driver (ii) is explicit that some neighbours may lack the
   capacity to detect one quickly. The zero-history record constrains *detected* importations only.
6. **The anchor row is an INSP grid fallback.** The 09-11 and 09-12 CSV rows did not come from the
   INRB-UMIE GitHub series (latest 2026-09-10). They reconcile exactly against INSP's verbatim text
   (§2), so I am confident in them, but they carry one less layer of independent verification than
   usual.
7. **Independence in `ANY_NEIGHBOUR` is wrong in a known direction** (§3g) — a regional surge
   correlates the risks, so the aggregate is if anything slightly too high. The CAR/RoC pair is now
   the most tightly coupled in the set.
8. **The damping exponent (0.55) and `g_k` are held constants.** Both are structural priors carried
   unchanged since 2026-08-11 to avoid refitting smoothing parameters to a single week's error. They
   have not been validated against outcome data because the event has never been observed.
9. **Kenya's inclusion is a judgment call** (§2). Under a strict reading of the neighbour definition
   it would be dropped now that Uganda is not a source. It is retained for series comparability and
   flagged as second-order.
10. **The floor hides real differentiation.** Ten of the twenty `local_transmission` rows and six of
    the twenty `imported_case` rows report 0.01. §5 tabulates the unrounded values so the ordering
    is recoverable; a reader using only the CSV will see ties that the model does not have.
