# Cross-border BDBV spillover-risk forecast — 2026-09-22

**Forecast date:** 2026-09-22 (Tuesday), from the run context.

**Source (affected) country:** **DRC only** — see §2, *The source set*.

**Anchor:** **2026-09-18 — 7 614 cumulative laboratory-confirmed cases and 3 676 confirmed deaths
in DR Congo** (case fatality 48.3%), INSP situation report **N°127** for the reporting day of
18 September 2026. This is the last row of the processed numerical series.

**Horizons (cumulative):** **+1 = 2026-09-27 (9 d from anchor), +2 = 2026-10-04 (16 d),
+3 = 2026-10-11 (23 d), +4 = 2026-10-18 (30 d)** — Sunday reporting week-endings.

**Output:** `forecasts/spread/2026-09-22_full.csv` — 88 rows = 10 neighbours × 2 events × 4 horizons
+ 8 `ANY_NEIGHBOUR` rows.

**Model script:** `forecasts/spread/2026-09-22_spillover_model.py`. It reads the in-repo series at
run time, reproduces the CSV exactly, and prints every diagnostic quoted below including the
falsification checks and the full self-check, which it executes against the file it has just
written.

**Headline:** `ANY_NEIGHBOUR` `imported_case` = **0.17 / 0.28 / 0.38 / 0.47** across +1…+4, the
first fall of the series (0.17 / 0.30 / 0.41 / 0.50 last week). The three highest-risk neighbours at
+4 are **Uganda 0.26**, **South Sudan 0.09** and **Rwanda 0.06 / Central African Republic 0.06**.
Two things happened at once and they pull in opposite directions. The **epidemic turned down** —
the fitted weekly growth ratio moves 0.992 → **0.962** and four-week exposure 2 318 → **2 034
(−12%)** — which lowers every neighbour's hazard. But the outbreak also opened its **first health
zone sitting directly on an international frontier**: **Dungu**, in Haut-Uélé, declared affected on
2026-09-18 and *"bordering South Sudan"*, with INSP adding cross-border surveillance with South
Sudan to its key messages the same day. South Sudan is the only neighbour whose probability holds
flat against a 12% fall in source pressure.

---

## 0. How the prior forecasts are tracking

A horizon counts as closed when its `horizon_date` falls on or before this anchor (2026-09-18).
Values are read from the prior CSVs themselves, not from the prior reasoning files.

| prior run | horizons now closed | forecast (`ANY_NEIGHBOUR` imported) | outcome at this anchor |
|---|---|---|---|
| 2026-07-28 | +1 … +4 (08-02 → 08-23) | 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +4 (08-09 → 08-30) | 0.16 / 0.29 / 0.41 / 0.52 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 … +4 (08-16 → 09-06) | 0.20 / 0.34 / 0.46 / 0.56 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 … +4 (08-23 → 09-13) | 0.19 / 0.34 / 0.46 / 0.57 | **no importation anywhere** ✔ |
| 2026-08-25 | +1 … +3 (08-30 → 09-13) | 0.18 / 0.31 / 0.42 | **no importation anywhere** ✔ |
| 2026-09-01 | +1 … +2 (09-06, 09-13) | 0.15 / 0.28 | **no importation anywhere** ✔ |
| 2026-09-08 | +1 (09-13) | 0.17 | **no importation anywhere** ✔ |
| 2026-09-15 | none yet (+1 = 09-20, two days past this anchor) | 0.17 | five of seven days observed, **no importation** |

**Not a single laboratory-confirmed BDBV case has been detected in any neighbouring country.** A
programmatic scan of all four summary files for every neighbour name paired with importation,
confirmed-case or alert language again returns nothing: the only non-DRC country records in
`spread_summary.json` remain **Uganda** (`ended`, last confirmed case 2026-06-21), **France**
(2026-06-24, `ended`) and **Germany** (medevac, `active`); the latter two are not land neighbours.
The low-probability side of this forecast has now been correct in all eight prior runs. §3(d)
carries that record as an explicit falsification constraint.

**Where the prior run's source-pressure projection landed.** It projected **564** confirmed cases
for the week ending 2026-09-20 (its +1 window, exposure 639 including the 09-13 residual). Six of
that week's seven days are now observed and sum to **414**, completing to **472.9** (§3a) — the
prior over-projected by **−16%**, its largest error since 2026-08-11 and the first in the
over-projecting direction for three weeks. The reason is not a method failure but a genuine turn:
weekly confirmations went 586 → 572 → **472.9**, and WHO's own 21-day comparison to 2026-09-13
already showed a 6.1% national decline. The fitted growth ratio responds sharply, 0.992 → 0.962.

**The partial-week completion method.** The prior run had to estimate the week ending 2026-09-13
from six days and produced **588.9**; that week is now fully observed at **572.0**, a 2.9%
over-estimate. The same method is used again unchanged, with six of seven days observed for the
week ending 2026-09-20 (five from the CSV, the sixth — 2026-09-19 — from INSP N°128 as quoted
verbatim in `spread_summary.json`, whose 7 672 cumulative reconciles exactly with the CSV anchor of
7 614 at 58 new confirmations).

---

## 1. Sources

### In-repo (every outbreak, mobility and risk figure below traces to one of these)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; weekly incidence; day-of-week pattern; growth fit; **the anchor** | 2026-09-18 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row. **Flagged:** `insp_fallback.needed = true` for 2026-09-18 — that row comes from INSP's own report grid (N°127, `https://insp.cd/sitrep-n127-mvebdb-18-09-2026/`, `SitRep_MVEBDB_127_18_09_2026.pdf`), not from the INRB-UMIE GitHub series. It is reconciled against INSP's verbatim text below | 2026-09-18 |
| `data/processed/README_bdbv2026_mobility_data.md` | **new use this run:** the cross-border point-of-entry passenger table — mean daily DRC→Uganda passengers by DRC health zone (Ariwara/Odramacaku 448, Aru/Vurra 566, Binza/Busanza 131, Boga/Ntoroko 264, **Kamango/Busunga 1 308**, Mahagi/Goli 593, **Mutwanga/Mpondwe 1 047**), read from `data/cross-border-movements/processed/cross_border__poe_passengers__static.csv` (Imperial College MRC GIDA report, 18 May 2026). Used for the border-corridor diagnostic in §3(c). The raw mirror itself is **not** present in this checkout, so only the figures the review quotes verbatim are used | retrieved 2026-05-18; review 2026-09-17 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case **2026-06-21**; zero new cases thereafter | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `_metadata.json` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened. Dashboard frozen at 2026-07-28 ("Updated 56 days ago") | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status; **INSP N°122–N°128 quoted verbatim, including the daily provincial and health-zone splits**; **Dungu (Haut-Uélé) declared affected 2026-09-18 and bordering South Sudan**; WHO external situation report 18 (data as of 2026-09-13); Africa CDC executive brief No. 113 on the Sud Ubangi index case; per-zone last-confirmed-case dates for all 80 records | INSP 2026-09-20 / WHO 2026-09-13 |
| `data/context-summaries/context_summary.json` | **WHO's 2026-09-13 priority recategorisation "on the basis of regional cross-border risk modelling"**; **WHO's two-week invasion-risk forecast naming 20 unaffected health zones**; WHO risk levels; repeat-readiness scores; named cross-border corridors; PoE traveller volumes and reporting completeness; INSP's Fluvial Corridor call (09-13 → 09-19); Sud Ubangi's partial reporting recovery; Bas-Uélé's crossing and capacity gaps; Haut-Uélé's PK10 swab failure; North Kivu's point-of-control threats | INSP 2026-09-20 / WHO 2026-09-13 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation, traveller volumes, alert locations and handling, provincial reporting completeness; **the Ugandan mobile laboratory activated in Butembo**; Sud Ubangi's IPC/RCCE start-up; **Uganda's PoE screening, border closure, mobile labs at Bwera and Arua, holding facilities** | INSP 2026-09-20 / WHO 2026-09-13 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO's restated guidance that ERVEBO should **not** be used programmatically for BDBV; the compassionate ERVEBO campaign | INSP 2026-09-20 / WHO 2026-08-09 |
| `forecasts/spread/2026-07-28_full.csv` … `2026-09-15_full.csv` and `reasoning/*_spread-forecast-full.md` | priors, compared against throughout; §7 lists every change and why | — |

### Web (method, parameters and historical precedent only — **no current-outbreak figure is taken from the web**)

| Source | URL | Accessed / status | Used for |
|---|---|---|---|
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8):1402–8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | **2026-09-22, re-verified verbatim** | branching-process framework for P(onward transmission \| introduction). Introduction-specific reproduction numbers quoted verbatim: travellers **"R = 2.9 transmissions per patient"**, medically evacuated patients **"R = 0.05"**, locally acquired cases **"R = 0.3"**; delayed-control scenario **"R₀ = 3 for initial case"** with **"Rc = 0.3 for subsequent cases"** or 0.1 → `q_i` in §3(e) |
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | carried from prior runs (full text 403; parameters verified there via search index) | negative-binomial offspring distribution for EVD: **R = 0.95 (95% CI 0.57–1.34)**, dispersion **k = 0.18**, **72% of individuals generating no further cases**, from 152 transmission-chain cases in Guinea 2014 → the `1 − (k/(k+R))^k` establishment kernel |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | **2026-09-22, re-verified verbatim** | Poisson "≥1 importation" formulation on a per-traveller rate: **"approximately one importation per 23 000 travellers (90% Uncertainty Interval, UI: 13 000 – 54 000)"**, worked example **"0.45% (90% UI: 0.20%–0.85%)"** for 100 travellers 11–25 June 2026. Used only as an order-of-magnitude sanity bound (§3d) |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | **2026-09-22, re-verified verbatim** | historical spillover precedent. Kivu 2018–2020: **"3,470"** cases, **"2,287 (66%)"** deaths, **"In 2019, four cases confirmed in Uganda were attributed to cross-border movement from DRC and recorded in both countries."** → 4 importations into Uganda, **zero** into every other neighbour. The two prior BDBV outbreaks — **Uganda 2007, 131 cases, 42 deaths (32%)**; **DRC 2012, 62 cases, 34 deaths (55%)** — neither crossing a border |
| Chamla D, Belizaire MRD et al. *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo…: a recalibrated stochastic modelling study*, Lancet Infect Dis 2026 (and its SSRN preprint) | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext · https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6794410 · https://pubmed.ncbi.nlm.nih.gov/42349475/ | 2026-09-22 (full texts 403 / cookie-walled; findings retrieved via search index) | **method validation and an external ordering cross-check.** It models exactly this object: importation risk as *"a daily Poisson hazard driven by calibrated infectious prevalence, country-specific cross-border mobility, point of entry detection sensitivity … and travel-while-infectious parameters"*, on a discrete-time SEIRD ensemble recalibrated to Ituri cumulative cases at 2026-05-18 and projected to 2026-09-16. Its importation probabilities — **Uganda 94.2%, South Sudan 69.3%** (recalibrated; 79.9 / 37.5 / Rwanda 3.0 / Burundi 0.4% in the original calibration) — are used **only for their ordering** (§9). No number of mine is taken from it |
| *Can stochastic modelling predict cross-border spread of the Bundibugyo Ebola virus outbreak in Africa?* (linked comment), Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00352-X/fulltext · https://pubmed.ncbi.nlm.nih.gov/42349474/ | 2026-09-22 — **403 / cookie-walled, text not retrieved** | listed for completeness only; **nothing is taken from it** |
| WHO, *Rapid risk assessment — Ebola (Bundibugyo virus disease), DRC, Uganda and countries with land borders adjoining countries with documented BDBV detection*, v3, 06 June 2026 | https://cdn.who.int/media/docs/default-source/_sage-2026/who-rapid-risk-assessment-ebola-bundibugyo-virus-disease--democratic-republic-of-the-congo--uganda--and-countries-with-land-borders-adjoining-countries-with-documented-bdbv-detection-v3.pdf | carried from the 2026-09-08 run (text extracted and verified there) | **method only**: WHO's framework for the land-border-neighbour class and its driver (ii) — *"Insufficient laboratory capacity, coupled with limited experience in BVD surveillance … may reduce the ability of some neighbouring countries to rapidly detect and contain imported cases"* — the explicit warrant for the detection asymmetry in `q_i` (§3e). No figure is taken from it |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | carried from the 2026-09-08 run | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural finding that **neighbours account for ~85% of estimated continental risk** |
| Network-based modelling of BDBV importation into Uganda using IOM DTM flow data (medRxiv) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | carried from the 2026-08-18 run | structural prior on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

---

## 2. Frame

### The source set: DRC only — Uganda is a target, not a source

The task framing names "DRC + Uganda" as affected. **The repository is unambiguous that Uganda's
outbreak is over**, and the standing instruction is to adjust the set if the affected set changes:

* `spread_summary.json` carries Uganda at country level with status **`ended`**, `first_case_date`
  2026-05-15, `last_confirmed_case_date` **2026-06-21**; Kampala and Wakiso likewise `ended`.
* Uganda's Ministry of Health **declared the outbreak over on 2026-07-28**.
* The newest WHO external situation report in the repo — **report 18, data as of 2026-09-13** —
  reports no new case anywhere outside DRC; WHO's 2026-09-13 country recategorisation classifies
  **DRC alone as "the response country (Priority 1A)"** and Uganda as a *Priority 1B* preparedness
  country, i.e. explicitly not a source.
* The Uganda dashboard's own metadata is frozen at 2026-07-28 ("Updated 56 days ago").

So `source_countries` = **`DRC`** (a single value, no `;`) in every row, as in the eight previous
runs, and **Uganda is a forecast target**. Any confirmed case in Uganda now constitutes a
**re-introduction**, which is exactly what `imported_case` is defined to capture. This keeps the CSV
schema and the nine-run series directly comparable.

`spread_summary.json` records **DRC as `active`** and, at this anchor, **seven** affected provinces —
Ituri, North Kivu, Haut-Uélé, Tshopo, Bas-Uélé, Sud Ubangi and South Kivu (`ended`) — and **63 of
167 affected health zones (37.7%)**, up one from 62 on the addition of Dungu (INSP N°127).

### The anchor, and how it reconciles

The 2026-09-18 row is an **INSP grid fallback** (metadata `insp_fallback.needed = true`), so it is
reconciled against INSP's own verbatim text as quoted in `spread_summary.json`:

| reporting day | INSP report | new confirmed | provincial split (verbatim) | cumulative | CSV row |
|---|---|---|---|---|---|
| 2026-09-17 | N°126 | 66 | Ituri 37, North Kivu 20, Tshopo 5, Haut-Uélé 4 | 7 541 / 3 639 | 7 541 / 3 639 ✔ |
| 2026-09-18 | N°127 | 73 | Ituri 46, North Kivu 18, Haut-Uélé 6, Tshopo 3 | 7 614 / 3 676 | 7 614 / 3 676 ✔ |
| 2026-09-19 | N°128 | 58 | Ituri 38, North Kivu 14, Haut-Uélé 5, Tshopo 1 | 7 672 / 3 699 | *(beyond the CSV; used only to complete the partial week)* |

Every provincial split in §3(b) sums exactly to the national daily increment, and the week's total
(472) equals 7 672 − 7 200 exactly. Where the INSP grid and an aggregator could disagree, INSP (the
national MoH institute) is taken as authoritative; no aggregator figure is used for the anchor.

The anchor is a **Friday**, so a two-day partial bucket (Saturday 2026-09-19, observed; Sunday
2026-09-20, estimated) sits between the anchor and the +1 reporting week; §3(a) handles it
explicitly.

### Horizons

Weekly WHO AFRO / INSP reporting week-endings are **Sundays** this outbreak — verified: every
`AfroWHO` data-as-of date in `context_summary.json` from 2026-05-24 to **2026-09-13** (WHO external
situation report 18, "data as of 13 September 2026") is a Sunday. `forecast_date` 2026-09-22 is a
Tuesday, so the next four week-endings on or after it are **2026-09-27 / 10-04 / 10-11 / 10-18**, at
**9 / 16 / 23 / 30 days** from the anchor. Probabilities are **cumulative**: the chance the event is
observed by the end of the week ending `horizon_date`.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set. Every risk-relevant judgment below is
either evidence-based from the repository or explicitly labelled a structural prior.*

**On Uganda.** The task's neighbour list omits Uganda because it lists Uganda as an affected source
country. Since the repository puts Uganda's outbreak in the past (above), Uganda moves out of the
source set and into the neighbour set, exactly as in the eight previous runs. It is the single
highest-risk neighbour by a wide margin.

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour: dropping a country between runs would break comparability with eight
prior CSVs, and its exposure is real and repo-documented (Nairobi is a WHO logistics hub for this
response; WHO assessed Kenya's designated isolation units and finalised SOPs specifically for an
importation event). Its probabilities sit in the lower-middle of the differentiated group precisely
because it is second-order — and this week WHO's recategorisation confirms that reading by leaving
Kenya at **Priority 2** while promoting CAR and the Republic of the Congo to 1B.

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
term — the same structure as the eight previous runs, so the series is directly comparable, and the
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

| week ending | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 339 | 460 | **535.5** | 540 | 579 | 640 | 563 | 516 | 586 | 572 | **472.9 est** |

The week ending 2026-07-26 contains INSP's 2026-07-22 harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in a single day, footnoted by INSP as not reflecting 24-hour
notifications only). That day is replaced by the median of the week's other six days — the same
adjustment as all eight previous runs, kept for comparability; it sits outside the fitting window in
any case.

**The partial week.** The anchor is a Friday, so five of the seven days of the week ending
2026-09-20 are in the CSV (09-14 … 09-18 = 356) and the sixth (09-19 = 58) comes from INSP N°128 as
quoted verbatim in `spread_summary.json`, giving **414 over six days**. Completing with the series'
own Sunday day-of-week factor (mean over the ten complete weeks: Sunday runs at **0.872** of the
week's mean day) gives **472.9**, i.e. an estimated **58.9** confirmations on Sunday 2026-09-20.

**Growth.** A rolling six-week log-linear fit over 08-16 … 09-20 gives a weekly growth ratio of
**0.9625**, damped to **0.9792** by the standing exponent 0.55 (a *structural prior*, unchanged
since the 2026-08-11 run). Projected weekly confirmations: **494.6 / 484.3 / 474.2 / 464.4**. The
post-anchor residual (09-19 observed + 09-20 estimated = **116.9**) falls inside the +1 window, so
horizon exposures are **611.5 / 484.3 / 474.2 / 464.4** and the **total four-week exposure is 2 034
confirmed cases** (2 318 last week, **−12.2%**). This single change removes roughly 0.03 from
`ANY_NEIGHBOUR` at +4 on its own.

### (b) Province split of the source pressure

Realised split over the seven reporting days since the previous anchor, taken from INSP N°122–N°128
as quoted verbatim in `spread_summary.json`. Each row sums exactly to the national daily increment,
and the week's total (472) equals 7 672 − 7 200 exactly:

| day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | total |
|---|---|---|---|---|---|---|---|
| 09-13 | 44 | 12 | 2 | 0 | 0 | 0 | 58 |
| 09-14 | 57 | 21 | 9 | 0 | 0 | 0 | 87 |
| 09-15 | 35 | 21 | 0 | 1 | 2 | 0 | 59 |
| 09-16 | 41 | 27 | 2 | 1 | 0 | 0 | 71 |
| 09-17 | 37 | 20 | 4 | 5 | 0 | 0 | 66 |
| 09-18 | 46 | 18 | 6 | 3 | 0 | 0 | 73 |
| 09-19 | 38 | 14 | 5 | 1 | 0 | 0 | 58 |
| **week** | **298 (63.1%)** | **133 (28.2%)** | **28 (5.9%)** | **11 (2.3%)** | **2 (0.4%)** | **0 (0.0%)** | **472** |

**The shares reversed.** Last week Ituri took 48.5% and North Kivu 45.1%; this week it is 63.1% and
28.2%. North Kivu's daily counts fall monotonically over the last four days (27 → 20 → 18 → 14),
which is consistent with WHO's assessment that *"transmission is shifting geographically rather than
declining uniformly"* but reverses the direction of the shift. Tshopo more than doubled its share on
a Makiso-Kisangani cluster INSP twice calls a **"rebound of transmission"**.

**Forward shares.** The +1 column sits between the realised week and the two-week mean (Ituri 55.0%,
North Kivu 37.6%) rather than at either extreme, because a single week's swing of ±15 points in
either direction has now happened twice. Ituri and North Kivu then drift slowly down and the two
provinces carrying explicit in-repo escalation language rise. Normalised:

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.5906 | 0.5865 | 0.5823 | 0.5782 |
| North Kivu | 0.3203 | 0.3168 | 0.3133 | 0.3097 |
| Haut-Uélé | 0.0581 | 0.0612 | 0.0643 | 0.0674 |
| Tshopo | 0.0260 | 0.0296 | 0.0331 | 0.0367 |
| Bas-Uélé | 0.0035 | 0.0040 | 0.0045 | 0.0050 |
| Sud Ubangi | 0.0015 | 0.0020 | 0.0025 | 0.0030 |

The Bas-Uélé and Sud Ubangi terms are **structural priors**: Bas-Uélé notified only on 09-15 and is
recorded as having had *"no confirmed case in the last 48 hours"* on 09-17 and 09-18; Sud Ubangi
notified nothing after 09-10 but has **two reported community deaths whose samples were sent to the
INRB with results still awaited** (INSP N°127, 09-18).

### (c) Border-corridor case share — new this run

The prior run justified cutting Uganda's and South Sudan's Ituri coefficients with the observation
that "the northern-Ituri border axis has gone quiet". This run replaces that judgement with a
measured quantity: the share of each province's confirmations that occurred in health zones which
**host or directly feed a DRC→Uganda crossing**, computed from the health-zone splits in INSP
N°122–N°128 and weighted against the mean daily passenger volumes in the in-repo point-of-entry
table.

| province | week's cases | cases in border-corridor zones | share | those zones' tabulated PoE volume |
|---|---|---|---|---|
| **Ituri** | 298 | Aru 0, Ariwara 0, Mahagi 0, Boga 0, **Tchomia 6** | **2.0%** | 1 871 passengers/day |
| **North Kivu** | 133 | **Beni 53**, **Mutwanga 2**, Kamango 0, Binza 0 | **41.4%** | 2 486 passengers/day |

*Zone assignment:* the PoE table's seven zones, plus two that the table does not carry but WHO and
INSP name as crossings — **Tchomia** (WHO's *Bunia–Tchomia / Lake Albert* corridor) and **Beni**
(`npi_summary.json` records *"the Kasindi point of entry in Beni"*; WHO names the *Beni–Kasindi*
corridor). Mpondwe and Kasindi are the two sides of one crossing complex, so Beni is not given a
second passenger volume.

This is the run's sharpest finding and it cuts both ways. **Ituri carries 63% of the national
caseload but only 2% of its own cases are anywhere near a Ugandan crossing**, and the four
highest-volume Ituri crossings (Aru, Ariwara, Mahagi, Boga — 1 871 passengers/day between them)
produced **zero** cases this week; `spread_summary.json` puts their last confirmed cases at **Aru
2026-08-28 (21 d)**, **Ariwara 2026-08-17 (32 d, `silent`)** and **Mahagi 2026-07-27 (53 d,
`ended`)**, and WHO's 21-day review to 09-13 names Ariwara, Mahagi, Adja, Aungba and Kambala among
the zones that reported no case at all. Conversely **North Kivu is falling but 41% of what remains
sits on the Uganda border axis** — Beni (Kasindi) and Mutwanga (Mpondwe, 1 047 passengers/day, which
confirmed a case on 09-17).

That is why Uganda's Ituri coefficient is cut again while its North Kivu coefficient is *not*.

### (d) Off-share exposure terms and detection multipliers

**South Kivu — closed, tapered.** No confirmed case since 2026-05-29 (**112 days** at the anchor);
province and Miti-Murhesa both `ended`. Against closing it out entirely: the province *"transmitted
no alert data at all for 18 September 2026"*, its point-of-entry reporting completeness is stuck at
**55.6% (five of nine)** on both 17 and 18 September, and the Kavimvira, Kalundu Port SNCC and
Baraka points of entry still have no isolation facility. In favour of tapering: the Sud Ubangi index
case's South Kivu travel history (departed 10 July) is now 70 days old, far past any incubation
period, so it no longer informs this term. Tapered from `[0.60, 0.20, 0.08, 0.04]` to
**`C = [0.50, 0.18, 0.07, 0.03]`** confirmed-case-equivalents per week. Magnitudes are a
**structural prior**; the closure, the day count and the reporting blackout are in-repo facts.

**Bas-Uélé — multiplier RAISED 2.4 → 2.5.** Its border network is the thinnest in the country: only
**14 of 41 points of control activated on 15 September (34.1%) and 16 of 41 on 16 September
(39.0%)**, *"with no trained health personnel and mobility and connectivity problems at the
crossings"*; the province still has **no treatment or transit centre and no ambulance** (INSP and
Africa CDC, 13/17/18/19 Sep), so 10–11 patients sit in isolation without standards-compliant
capacity; on 19 September the two rings opened in Viadana left every identified household and health
facility undecontaminated *"explicitly for want of WASH kits"*; and the province is absent from the
national point-of-entry table. Against: it notified two cases on 09-15, so it is not reporting-dark.
**Structural prior**; each fact is in-repo.

**Sud Ubangi — multiplier CUT 2.8 → 2.3, the run's largest single parameter change.** Last week's
2.8 rested entirely on the province transmitting *nothing*. The prior run's leading indicator #2 was
explicit: *"The first day its alert indicators appear, that number should be cut hard."* That day
came. The province transmitted alert data on **15, 17 and 18 September** (3, 15 and 50 alerts), its
contact-follow-up denominator was finally **re-measured** — the 41.0% (16 of 39) carried unchanged
from 13 to 16 September moved to **73.5% (36 of 49) on 17 September and 100% (42 of 42) on
18 September** — infection-prevention inputs, surveillance tools and a rapid intervention team were
deployed, two laboratory technicians and ten hygienists were briefed in situ, and **358 risk-
communication home visits reached 1 790 people on 18 September**. It is **not** cut further because
reporting remains intermittent (all alert indicators "not available" on 14, 16 and 19 September) and
the province still *"appears in none of the report's point-of-entry or case-management sections"*.
**Structural prior.**

### (e) Importation hazard — corridor coefficients

`c_ip` is a single **corridor coefficient**: detected importations into neighbour *i* per confirmed
case in DRC province *p*. It bundles corridor movement intensity × P(travelling while infectious) ×
(1 − point-of-entry interception) × P(the importation is laboratory-confirmed and reported).
Units ×10⁻³, i.e. importations per 1 000 confirmed cases. **Bold = changed this run.**

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | South Kivu |
|---|---|---|---|---|---|---|---|
| Uganda | **0.1520** | **0.1850** | 0.0170 | 0.0064 | 0.0020 | 0.0020 | 0.0150 |
| South Sudan | **0.0500** | 0.0033 | **0.2500** | 0.0065 | 0.0170 | 0.0030 | 0 |
| Central African Republic | 0.0084 | 0 | **0.1050** | 0.0890 | 1.0000 | 1.1000 | 0 |
| Rwanda | 0.0079 | **0.0800** | 0 | 0.0026 | 0 | 0.0015 | 0.0922 |
| Republic of the Congo | 0.0065 | 0.0065 | 0.0140 | **0.2000** | 0.1900 | 0.9500 | 0.0065 |
| Kenya | 0.0130 | 0.0110 | 0.0040 | 0.0035 | 0.0010 | 0.0010 | 0.0067 |
| Burundi | 0.0045 | **0.0180** | 0 | 0.0045 | 0 | 0.0010 | 0.1356 |
| Tanzania | 0.0038 | **0.0095** | 0 | 0.0040 | 0 | 0.0010 | 0.0504 |
| Zambia | 0.0037 | **0.0072** | 0 | 0.0037 | 0 | 0.0010 | 0.0112 |
| Angola | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0027 | 0.0060 | 0.0041 |

**Four pieces of new in-repo evidence drive every change.**

**(i) Dungu — the outbreak's first health zone directly on an international frontier.** INSP N°127
(09-18) declares a 63rd affected health zone: *"Dungu (1), the last of these in Dungu health zone,
newly affected on this day and **bordering South Sudan**"*. INSP then adds *"the reinforcement of
cross-border surveillance with South Sudan"* to its key messages on **both 09-18 and 09-19**. Every
previous South Sudanese exposure ran indirectly, through northern Ituri and onward to Eastern
Equatoria; Dungu is a direct front. **South Sudan's Haut-Uélé coefficient rises 0.2050 → 0.2500
(+22%)**, and its Ituri coefficient falls 0.0540 → 0.0500 on §3(c).

**(ii) WHO's own two-week invasion-risk forecast.** For data as of 2026-09-13, WHO identifies
*"20 currently unaffected health zones at elevated risk of transmission … in descending order of
predicted risk Rethy, Watsa, Nyarambe, Biringi, **Dungu**, Makoro, **Karisimbi**, Angumu,
**Rutshuru**, **Nyiragongo**, Niangara, Linga, **Kirotshe**, Bafwagbogbo, Alimbongo, Jiba, Poko,
**Rwanguba**, **Kamango** and **Kibirizi**"*. **Dungu was on that list and became affected five days
later**, so within this outbreak the list has demonstrated forecast skill and is treated as evidence
rather than as speculation. Three consequences:
* **Six Rwanda-facing North Kivu zones** are on it (Karisimbi, Rutshuru, Nyiragongo, Kirotshe,
  Rwanguba, Kibirizi). Last week I cut Rwanda's North Kivu coefficient 0.0840 → 0.0620 on the
  warrant that all activity sat 250–350 km north of Rwanda. WHO's model now puts six border zones at
  elevated two-week risk, so that cut is **partly reversed: 0.0620 → 0.0800**.
* **Kamango** is on it, and Kamango hosts **Busunga, the highest-volume DRC→Uganda crossing in the
  in-repo table at 1 308 passengers/day**. Uganda's North Kivu coefficient is nudged **0.1820 →
  0.1850** rather than cut, despite the province's share falling.
* **Watsa, Makoro, Niangara and Poko** sit on the Haut-Uélé / Bas-Uélé axis towards South Sudan and
  CAR. Combined with the **PK10 Poko-road failure** — a body intercepted at the PK10 point of
  control in Isiro on 17 September was *"forcibly recovered by the family before it could be
  swabbed"*, so **0% of bodies intercepted in Haut-Uélé that day were swabbed and secured, against
  100% in North Kivu** — CAR's Haut-Uélé coefficient rises **0.0940 → 0.1050**.
Burundi, Tanzania and Zambia get the same North Kivu direction at an order of magnitude less weight
(0.0160 → 0.0180, 0.0085 → 0.0095, 0.0065 → 0.0072): none of the six flagged zones fronts them.

**(iii) The border-corridor share (§3c).** Uganda's Ituri coefficient falls **0.1600 → 0.1520**.

**(iv) The fluvial axis keeps escalating — the Republic of the Congo's Tshopo coefficient rises
0.1730 → 0.2000.** Tshopo's share more than doubled on a **Makiso-Kisangani** cluster that INSP
twice calls a *"rebound of transmission"* (09-17, 09-18), with **nosocomial spread at the DHK health
establishment** (the seventh and eighth front-line providers confirmed on 09-18; an exposure-risk
assessment classed 10 of 24 staff as high risk) and a **provisional closure of DHK under
consideration**. INSP repeats its *"strengthen preparedness and response in the provinces of the
Fluvial Corridor and the surrounding zones"* key message on **every one of 09-13 to 09-19**. Africa
CDC's executive brief No. 113 records the Sud Ubangi index case as a 23-year-old man who travelled
through South Kivu, Ituri and Tshopo *"using public river transport (baleiniere)"*, categorises the
epidemiological risk as **high** on that ground, and *"flags cross-border surveillance along the
Ubangi River"*. And WHO's 2026-09-13 recategorisation, made *"on the basis of regional cross-border
risk modelling and the evolving epidemiological situation"*, moves **the Republic of the Congo and
the Central African Republic up from Priority 2 to Priority 1B**, alongside Uganda, South Sudan,
Burundi and Rwanda — an independent, authoritative corroboration of the westward rotation this
series began pricing two weeks ago.

**Share-weighted per-case corridor intensity (×10⁻³).** The *effective* figure additionally applies
the Bas-Uélé and Sud Ubangi detection multipliers that the hazard itself uses, and is the better
guide for CAR and the Republic of the Congo.

| neighbour | raw, this run | raw, 2026-09-15 | change | **effective, this run** | multiplier uplift |
|---|---|---|---|---|---|
| Uganda | 0.1502 | 0.1605 | −6.4% | 0.1502 | +0.0% |
| South Sudan | 0.0453 | 0.0389 | **+16.5%** | 0.0454 | +0.2% |
| Rwanda | 0.0304 | 0.0311 | −2.4% | 0.0304 | +0.0% |
| Central African Republic | 0.0185 | 0.0134 | **+38.3%** | **0.0259** | **+40.0%** |
| Republic of the Congo | 0.0140 | 0.0102 | **+37.6%** | **0.0169** | **+20.3%** |
| Kenya | 0.0115 | 0.0115 | +0.3% | 0.0115 | +0.1% |
| Burundi | 0.0085 | 0.0093 | −8.2% | 0.0085 | +0.0% |
| Tanzania | 0.0054 | 0.0057 | −5.4% | 0.0054 | +0.0% |
| Zambia | 0.0046 | 0.0047 | −2.4% | 0.0046 | +0.0% |
| Angola | 0.0040 | 0.0039 | +1.7% | 0.0040 | +0.7% |

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  **1 040** confirmed cases between Uganda's first case (2026-05-15) and its last (2026-06-21) —
  **1.44 × 10⁻²** importations per DRC confirmed case, an exceptional pathway (routine Congolese
  medical referral from Ituri into Hoima/Kampala plus the DRC–Uganda trucking route) *before* Uganda
  closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **6 566** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 4.57 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 4.88 × 10⁻⁴).

Uganda's coefficients imply a share-weighted rate of **1.50 × 10⁻⁴ per source case**, an expectation
of **0.986** importations over that post-closure window, and **P(observe zero) = 0.373**. The model
is not falsified by the zero, and the margin stopped narrowing this week (0.431 → 0.400 → 0.373 →
**0.373**).

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate after 0 events in 6 566 source cases, the predictive probability of ≥1 importation over
the next 2 034 source cases is **0.126** under a Jeffreys Gamma(0.5, N) posterior and **0.237** under
a flat Gamma(1, N). My province-resolved Uganda value at +4 is **0.261** — still above the
flat-prior ceiling, but the gap has closed from +0.037 to **+0.024**, which is the direction §9 of
the prior run said it should move.

**Zero-history constraint.** Nine neighbours other than Uganda × 7 614 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **1.083**, i.e. **P(observing zero) = 0.338** — consistent with the record but more
strained than last week (0.396 → 0.338). *This diagnostic applies current shares to the whole
cumulative case count and therefore materially overstates CAR and the Republic of the Congo, whose
Sud Ubangi and Tshopo channels only became large in the last two weeks, and Rwanda, whose North Kivu
channel is likewise recent.* Per-neighbour historical expectations: South Sudan 0.345, Rwanda 0.231,
CAR 0.141, Republic of the Congo 0.107, Kenya 0.088, Burundi 0.065, Tanzania 0.041, Zambia 0.035,
Angola 0.030.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ imported cases per source case
into the single most-connected neighbour and effectively zero elsewhere. My forward coefficient for
Uganda (1.50 × 10⁻⁴) sits an order of magnitude below that, and far below it for everyone else. The
two prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) exported nothing at all.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers leaving
the outbreak region. DRC's monitored points recorded **260 546 movements on 2026-09-14, 275 520 on
09-15, 262 535 on 09-16, 291 557 on 09-17, 281 145 on 09-18 and 265 594 on 09-19** at 96.6–98.1%
screening coverage; naively applying ECDC's rate to those totals would predict ~11 importations per
day, which is absurd — precisely because DRC's PoE counts are dominated by short-range circulation
*inside* the affected provinces, not by people leaving the outbreak region and crossing an
international frontier. ECDC is used only as a reminder that per-traveller rates cannot be read off
PoE volumes; the in-repo Uganda calibration remains the anchor.

### (f) Local transmission

`q_i` = P(≥1 *detected* onward generation | importation). Branching process with negative-binomial
offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): **0.162** at R = 0.3 (immediate
isolation — Toth's "locally acquired" R), **0.282** at R = 0.95 (Althaus's mean R), **0.400** at
R = 2.9 (Toth's traveller R). Empirical anchors from the repo and CDC: **Uganda 2026** — 15
importations produced one seeding event and 5 local cases; **Uganda 2019** — 4 importations, no
onward generation; **West Africa 2014** — Nigeria (20 cases) and Mali (8) seeded onward transmission,
Senegal (1) did not.

Assigned, ordered by how late a first case would plausibly be detected — the asymmetry WHO's rapid
risk assessment driver (ii) prescribes. **All are structural priors.**

| | CAR | South Sudan | RoC | Tanzania | Angola | Burundi | Zambia | Rwanda | Kenya | Uganda |
|---|---|---|---|---|---|---|---|---|---|---|
| `q_i` (prev) | 0.35 | 0.32 | 0.29 | 0.26 | 0.26 | 0.25 | 0.25 | 0.17 | 0.17 | 0.14 |
| `q_i` (**this run**) | **0.34** | **0.31** | **0.28** | **0.25** | **0.25** | **0.24** | **0.24** | 0.17 | 0.17 | 0.14 |

One change, applied to six neighbours on a single measured in-repo fact. WHO reports for
**2026-09-13** that ten of the eleven high-priority countries have completed repeat readiness
assessments and that **"their average score [rose] from 55% to 61%"** — the first time this series
has had a *quantified* movement in exactly the capacity `q_i` represents, rather than a count of
countries assessed. Each of the six neighbours whose `q` sat above the well-prepared floor is
trimmed by 0.01. Rwanda, Kenya and Uganda are left unchanged: they were already at the fast-detection
end of the set, and their `q` is not what that average is measuring. Regional technical deployments
now run in **CAR, DRC and Uganda** (they no longer list Burundi or South Sudan), which is a mild
counterweight for South Sudan and is why its trim is not larger.

`g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
generation inside the window; the non-zero value at +1 allows for an importation that already
occurred undetected before the anchor. **This construction guarantees `local_transmission ≤
imported_case` and monotonicity by design.** Held unchanged. **Structural prior.**

**No vaccine damping.** `pharma_summary.json` records that WHO's guidance is explicit that licensed
**ERVEBO should not be used programmatically for BDBV** (insufficient evidence of cross-protection)
and that there is **still no licensed BDBV vaccine** (Oxford ChAdOx1 BDBV and Moderna mRNA-1469 both
Phase I). Neighbours therefore have no validated ring-vaccination tool, so `q_i` is not reduced on
pharmaceutical grounds.

### (g) Reporting floor

Probabilities are floored at **0.01** so no cell reports 0.00 for a genuinely non-zero rare event.
Most `local_transmission` cells and the three lowest `imported_case` rows sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

### (h) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored values
would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true 0.0055 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
*reported* per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies and the aggregate is, if anything, slightly too high. The correlation
matters most between **Uganda and South Sudan** (whose channels now diverge — Uganda's is North
Kivu, South Sudan's is Haut-Uélé — so this pair is *less* coupled than a month ago) and between
**CAR and the Republic of the Congo**, which share the Sud Ubangi, Bas-Uélé and Haut-Uélé channels
almost exactly and would move together on a single further confirmation in Sud Ubangi.

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO's standing risk level, restated 2026-09-13:** risk of further spread **very high** within
  DRC, **high** for neighbouring countries sharing land borders, **low** elsewhere in Africa and
  globally, *"reflecting sustained transmission, continued geographic expansion, high mortality,
  population mobility, insecurity and persistent response challenges."*
* **The outbreak is declining nationally but still expanding geographically.** WHO (13 Sep): cases
  down 6.1% and deaths down 14.7% over the most recent 21 days, but the decline *"masks a pronounced
  geographic redistribution"* — Ituri −25.0%, Haut-Uélé −16.7%, **North Kivu +76.1%**, Tshopo 8 → 13,
  Bas-Uélé 2 → 3, and a seventh province added. INSP's own key message for 09-19 reads the fact that
  five provinces each notified at least one case in the preceding seven days as evidence of *"active
  and persistent community transmission"*. This week's daily data then show North Kivu itself turning
  down, which is why §3(b) damps rather than extrapolates.
* **The alert cascade is degrading.** WHO for 7–13 September: 13 709 alerts (1 958/day, essentially
  unchanged), but **verification fell 89.4% → 82.9%** and investigation of validated suspected cases
  **100% → 95.6%**, *"indicat[ing] gaps along the alert-management cascade"*. INSP's own daily series
  swings implausibly (2 819 alerts on 09-17 with 1 329 validated suspects, then 1 852 with 360 on
  09-18, then 2 399 with 427 on 09-19), so *"the alert series cannot be read as a stable measure of
  detection effort"*. Investigation coverage fell below 100% for the first time on 09-19 (97.7%).
* **Borders stay open by design, and the interception layer is functioning nationally.** All
  strategic points of entry and control were **100% functional on 09-16 through 09-19**; **265 594
  travellers passed on 09-19 with 96.6% screened and reporting completeness 96.2% (101/105)**. WHO
  and Africa CDC continue to recommend against travel or trade restrictions.
* **But interception fails exactly where it matters.** The PK10 Poko-road body in Isiro (above);
  Haut-Uélé's strategic points at **54.0% functional on 09-14**; South Kivu at 55.6% PoE
  completeness with no alert data on 09-18; Bas-Uélé at **34–39% of its points of control
  activated** and absent from the national PoE table; **threats against the providers of North
  Kivu's points of control and "the absence of any support from security agents at the Butembo-axis
  crossings" on every one of 09-16 to 09-19**; and corpses still moving between health zones outside
  the response (bodies intercepted travelling Bunia→Kasenyi, Butembo→Mangina, and one at Uguro in
  Mahagi that *"could not be swabbed"*).
* **Regional preparedness is broad, improving and now re-tiered.** WHO's 2026-09-13 recategorisation
  *"on the basis of regional cross-border risk modelling"*: **DRC Priority 1A (response)**; **Uganda,
  CAR, South Sudan, Republic of the Congo, Burundi and Rwanda Priority 1B**; **Angola, Ethiopia,
  Tanzania, Kenya and Zambia Priority 2**. Ten of eleven high-priority countries have completed
  repeat readiness assessments, **average score 55% → 61%**; regional technical deployments continue
  in CAR, DRC and Uganda.

### Uganda — highest risk by a wide margin (imported +4 = **0.26**, local +4 = **0.03**)

*Down from 0.31 last week — the largest move of the run.*

**For.** Uganda is the only neighbour with **realized importation precedent in this outbreak** — 15
imported confirmed cases, 5 locally acquired, 2 deaths — and in the *previous* DRC outbreak too
(4 cases in 2019). The pathways are structural: routine Congolese medical referral from Ituri into
Hoima and Kampala, and the DRC–Uganda trucking route. Crucially, **41.4% of North Kivu's remaining
cases sit in zones on the Uganda border axis** — Beni (53 cases; hosts Kasindi, a WHO-named
cross-border route) and Mutwanga (2 cases on 09-17; hosts Mpondwe, 1 047 passengers/day) — and
**WHO's invasion-risk model flags Kamango**, which hosts the highest-volume crossing in the in-repo
table at 1 308 passengers/day. WHO continues to name Uganda a Priority 1B country at high risk of
re-introduction.

**Against.** Official crossings with DRC have been closed to non-essential travel since 2026-05-27;
32 points of entry screen inbound and outbound travellers with holding facilities; mobile
laboratories sit at **Bwera (Kasese)** and **Arua City**, on the two relevant border axes; 826
contacts were closed out with 100% follow-up. New this week: a **Ugandan mobile laboratory has been
activated in Butembo health zone** inside DRC (WHO, 13 Sep) — Uganda's own diagnostic capacity now
sits *on* the surging axis, which improves upstream interception. And the two quantitative drivers
both moved against Uganda: **national exposure −12%** and **North Kivu's share 45.1% → 28.2%**,
while §3(c) shows the Ituri corridor at 2.0%.

**Net.** Raw corridor intensity −6.4%, exposure −12%: **0.26** at +4, down five points. This also
closes most of the gap to the purely empirical ceiling that §9 of the prior run flagged as its
biggest worry (flat-prior 0.237 against my 0.261). `local` **0.03**: Uganda has the lowest `q`
(0.14) of any neighbour, because its detection would be fastest.

### South Sudan — second, and the only neighbour to hold flat (imported +4 = **0.09**, local +4 = **0.02**)

*Unchanged at 0.09 — which, against a 12% fall in source pressure, is a real relative rise.*

**For.** **Dungu.** The outbreak's 63rd health zone, declared affected 2026-09-18, is the first that
sits **directly on the South Sudanese border**, and INSP responded by adding cross-border
surveillance with South Sudan to its key messages on 09-18 and 09-19. Haut-Uélé's share rose 5.0% →
5.9% and its transmission is described as sustained (Pawa, Wamba, Boma Mangbetu and Isiro all
notifying). Detection there is patchy: strategic points 54.0% functional on 09-14, PoE completeness
54.5% on 09-13, the PK10 swab failure on 09-17, **threats against the response teams at Isiro**
listed again on 09-18, construction of the Isiro treatment centre still suspended, and essential
services at the Matali secondary hospital collapsed (>90% fall in new antenatal cases). WHO keeps
South Sudan among the countries at *"particularly high risk of importation"* and at Priority 1B.

**Against.** The Ariwara–Aru–Mahagi leg is quieter than ever (§3c) — Ituri contributes only 2.0% of
its cases through border zones. South Sudan has completed a repeat readiness assessment, received
regional technical deployments since July (two treatment units assessed, >80 frontline workers
trained in Juba), and sits inside the four-country coordination arrangement with DRC, Uganda and CAR.
Haut-Uélé's strategic points recovered to 100% functional on 09-16 → 09-19.

**Net.** Raw intensity **+16.5%** — the second-largest rise — exactly offsetting the exposure fall.
**0.09** at +4. `q = 0.31` (second highest, trimmed one point); `local` **0.02**.

### Rwanda — joint third (imported +4 = **0.06**, local +4 = **0.01**)

*Down from 0.07.*

**For.** **WHO's own two-week invasion-risk forecast names six Rwanda-facing North Kivu zones** —
Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi — among the 20 unaffected zones at
elevated risk. That is precisely the prior run's leading indicator #3, now triggered as a *model*
signal (not yet as a confirmed case), and it justifies partly reversing last week's coefficient cut.
Goma–Gisenyi is one of the busiest land crossings in Africa. South Kivu's Bukavu axis adds a small
residual.

**Against.** North Kivu is now **falling** (27 → 20 → 18 → 14 over 09-16 … 09-19) and its national
share halved, 45.1% → 28.2%; every *active* North Kivu zone remains on the Beni–Butembo–Lubero axis,
250–350 km north of Rwanda; **Goma health zone has carried status `ended` since 2026-05-25 (116
days)**; and WHO's list of this outbreak's **cross-border** routes still contains no DRC–Rwanda
crossing — Butembo–Beni–Goma is listed as *internal*. Rwanda has completed a repeat readiness
assessment.

**Net.** The coefficient rise (+29%) nearly cancels the share fall (−27%): raw intensity 0.0304,
−2.4%, and the fall to **0.06** at +4 is almost entirely the national exposure drop. `q = 0.17`
(low — strong detection capacity), `local` **0.01**. This is the neighbour where my number still
diverges most from the external stochastic model (§9).

### Central African Republic — joint third (marginally ahead of Rwanda unrounded), and the run's largest riser (imported +4 = **0.06**, local +4 = **0.02**)

*Up from 0.05.*

**For.** **WHO promoted CAR to Priority 1B on 2026-09-13**, on the basis of its own regional
cross-border risk modelling, having had it at Priority 2 since June. Sud Ubangi — which contains
**Zongo, directly across the Ubangi from Bangui** — remains affected, and **two further community
deaths there had samples at the INRB with results awaited** as of 09-18. Africa CDC categorises the
province's index case as **high** epidemiological risk because of his river voyage and stays in
multiple high-transmission zones, and *"flags cross-border surveillance along the Ubangi River"*.
WHO's invasion-risk forecast names **Watsa, Makoro, Niangara and Poko** on the Haut-Uélé/Bas-Uélé
axis, and Haut-Uélé's post-mortem ascertainment failed outright on the Poko road on 09-17. Bas-Uélé,
CAR's other land channel, is the weakest-covered province in the country: **34–39% of its points of
control activated, no trained personnel at the crossings, no treatment or transit centre, no
ambulance, no WASH kits**.

**Against.** CAR has completed a repeat readiness assessment, is one of only three countries still
receiving regional technical deployments, and hosted the 14–15 August Bangui corridor meeting.
Sud Ubangi's reporting has partly recovered, so its detection multiplier is cut 2.8 → 2.3, and its
absolute confirmed count is still one.

**Net.** Raw intensity **+38.3%**, effective intensity **0.0259, +40%** — the largest move of the
run, and enough to beat the exposure fall. **0.06** at +4. `q` is the highest of any neighbour at
**0.34**; `local` **0.02**.

### Republic of the Congo — fifth, and the run's largest proportional riser (imported +4 = **0.04**, local +4 = **0.01**)

*Up from 0.03.*

**For.** **WHO promoted RoC to Priority 1B on 2026-09-13**, from Priority 2. Sud Ubangi fronts the
Ubangi river border along its entire western edge, and the Congo-river system connects **Kisangani —
where Tshopo's rebound is concentrated** (Makiso-Kisangani confirmed cases on 09-15, 09-16, 09-17 ×5,
09-18 and 09-19, plus Kabondo, with nosocomial spread at the DHK establishment and a possible
provisional closure) — to Brazzaville. INSP's Fluvial Corridor call is repeated on **every single
day** 09-13 → 09-19. Africa CDC flags the Ubangi river explicitly. Tshopo's own point-of-entry
coverage is the weakest of the large provinces (18 of 30 planned points activated) and it recorded
only 18 664 travellers on 09-19 against Ituri's 137 484.

**Against.** River travel is slow relative to the incubation period, which cuts both ways. Absolute
numbers remain small (Tshopo 11 this week, Sud Ubangi 0). RoC has completed a repeat readiness
assessment and was at the Bangui meeting.

**Net.** Raw intensity **+37.6%**; effective intensity **0.0169, +20.3%**. **0.04** at +4.
`q = 0.28`; `local` **0.01**.

### Kenya (imported +4 = **0.02**, local +4 = **0.01**)

*Down from 0.03.* Second-order: no land border with DRC. Its exposure is the **responder-travel
pathway that has already fired twice** — France (24 June, ALIMA physician) and Germany (medevac to
Frankfurt) — with Nairobi a WHO logistics hub, plus Uganda transit. Countervailing: designated
isolation units assessed, SOPs finalised specifically for an importation event, repeat readiness
completed, and **WHO's 13 September recategorisation leaves Kenya at Priority 2** while promoting
four other neighbours to 1B. Raw intensity flat (+0.3%); the one-point fall is entirely the national
exposure drop. `q = 0.17`.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

Channel is South Kivu (Uvira/Kavimvira), where the Kavimvira, Kalundu Port SNCC and Baraka points of
entry still have no isolation facility, PoE completeness is 55.6% and the province **transmitted no
alert data at all for 18 September** — but where there has been **no confirmed case for 112 days**,
and where the Sud Ubangi case's South Kivu travel history is now too old to inform anything. The
North Kivu rise helps Burundi only weakly and indirectly, for the same geography reason as Rwanda.
Raw intensity −8.2%; held at **0.02** / **0.01**. `q` trimmed 0.25 → 0.24 on the readiness-score
rise.

### Tanzania (**0.01**), Zambia (**0.01**) and Angola (**0.01**)

All three sit on the reporting floor for both events at every horizon, and all three are genuinely
differentiated underneath it (unrounded +4 `imported_case`: Tanzania 0.0109, Zambia 0.0092, Angola
0.0081). Tanzania and Zambia are fed almost entirely by the dormant South Kivu / Lake Tanganyika
axis; Angola by the long fluvial route toward Kinshasa, with a small Sud Ubangi term. All three have
completed repeat readiness assessments and all three remain at **WHO Priority 2**. None has any
active transmission within several hundred kilometres of its border, and none has any importation
precedent in this or any prior BDBV outbreak.

---

## 5. Reported and unrounded probabilities

`imported_case` (unrounded → reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0878 → **0.09** | 0.1513 → **0.15** | 0.2087 → **0.21** | 0.2608 → **0.26** |
| South Sudan | 0.0274 → **0.03** | 0.0488 → **0.05** | 0.0696 → **0.07** | 0.0898 → **0.09** |
| Central African Republic | 0.0157 → **0.02** | 0.0295 → **0.03** | 0.0442 → **0.04** | 0.0598 → **0.06** |
| Rwanda | 0.0184 → **0.02** | 0.0326 → **0.03** | 0.0462 → **0.05** | 0.0592 → **0.06** |
| Republic of the Congo | 0.0103 → **0.01** | 0.0193 → **0.02** | 0.0290 → **0.03** | 0.0393 → **0.04** |
| Kenya | 0.0070 → **0.01** | 0.0125 → **0.01** | 0.0179 → **0.02** | 0.0230 → **0.02** |
| Burundi | 0.0053 → **0.01** | 0.0094 → **0.01** | 0.0133 → **0.01** | 0.0172 → **0.02** |
| Tanzania | 0.0033 → **0.01** | 0.0059 → **0.01** | 0.0084 → **0.01** | 0.0109 → **0.01** |
| Zambia | 0.0028 → **0.01** | 0.0050 → **0.01** | 0.0072 → **0.01** | 0.0092 → **0.01** |
| Angola | 0.0024 → **0.01** | 0.0044 → **0.01** | 0.0063 → **0.01** | 0.0081 → **0.01** |
| **ANY_NEIGHBOUR** | 0.1692 → **0.17** | 0.2840 → **0.28** | 0.3822 → **0.38** | 0.4664 → **0.47** |

`local_transmission` (unrounded → reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0018 → **0.01** | 0.0085 → **0.01** | 0.0190 → **0.02** | 0.0310 → **0.03** |
| South Sudan | 0.0013 → **0.01** | 0.0061 → **0.01** | 0.0140 → **0.01** | 0.0237 → **0.02** |
| Central African Republic | 0.0008 → **0.01** | 0.0040 → **0.01** | 0.0098 → **0.01** | 0.0173 → **0.02** |
| Republic of the Congo | 0.0004 → **0.01** | 0.0022 → **0.01** | 0.0053 → **0.01** | 0.0094 → **0.01** |
| Rwanda | 0.0005 → **0.01** | 0.0022 → **0.01** | 0.0051 → **0.01** | 0.0085 → **0.01** |
| Burundi | 0.0002 → **0.01** | 0.0009 → **0.01** | 0.0021 → **0.01** | 0.0035 → **0.01** |
| Kenya | 0.0002 → **0.01** | 0.0009 → **0.01** | 0.0020 → **0.01** | 0.0033 → **0.01** |
| Tanzania | 0.0001 → **0.01** | 0.0006 → **0.01** | 0.0014 → **0.01** | 0.0023 → **0.01** |
| Zambia | 0.0001 → **0.01** | 0.0005 → **0.01** | 0.0011 → **0.01** | 0.0019 → **0.01** |
| Angola | 0.0001 → **0.01** | 0.0004 → **0.01** | 0.0010 → **0.01** | 0.0017 → **0.01** |
| **ANY_NEIGHBOUR** | 0.0055 → **0.01** | 0.0259 → **0.03** | 0.0593 → **0.06** | 0.0985 → **0.10** |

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
  in §3f, and re-checked after rounding);
* **`max_i p_i ≤ ANY ≤ Σ_i p_i`** per event × horizon against the *reported* values:
  imported 0.09 ≤ 0.17 ≤ 0.22 / 0.15 ≤ 0.28 ≤ 0.33 / 0.21 ≤ 0.38 ≤ 0.46 / 0.26 ≤ 0.47 ≤ 0.58;
  local 0.01 ≤ 0.01 ≤ 0.10 / 0.01 ≤ 0.03 ≤ 0.10 / 0.02 ≤ 0.06 ≤ 0.11 / 0.03 ≤ 0.10 ≤ 0.14;
* horizon dates and `days_from_anchor` offsets consistent: (+1, 2026-09-27, 9), (+2, 2026-10-04, 16),
  (+3, 2026-10-11, 23), (+4, 2026-10-18, 30);
* the realised province split (472) reconciles exactly with the cumulative increment 7 672 − 7 200
  (asserted in the script).

---

## 7. What changed since the 2026-09-15 prior, and why

| | 2026-09-15 | 2026-09-22 | why |
|---|---|---|---|
| anchor | 2026-09-12, 7 200 confirmed | **2026-09-18, 7 614 confirmed** | six more reporting days (INSP N°122–N°127) |
| weekly growth ratio | 0.992 | **0.962** | week ending 09-20 completes at 472.9 against 572 |
| four-week exposure | 2 318 | **2 034 (−12.2%)** | the epidemic turned down |
| affected health zones | 62 | **63** | **Dungu (Haut-Uélé), declared affected 2026-09-18, borders South Sudan** |
| Ituri share (+1) | 0.500 | **0.591** | realised 63.1% (was 48.5%) |
| North Kivu share (+1) | 0.437 | **0.320** | realised 28.2% (was 45.1%); daily counts falling |
| Tshopo share (+1) | 0.009 | **0.026** | realised 2.3%; INSP calls it a "rebound of transmission" |
| Uganda imported +4 | 0.31 | **0.26** | exposure −12%, NK share halved, Ituri border-corridor share 2.0% |
| **South Sudan imported +4** | 0.09 | **0.09** | **Dungu (+22% Haut-Uélé coefficient) exactly offsets the exposure fall** |
| Rwanda imported +4 | 0.07 | **0.06** | NK coefficient partly restored on WHO's invasion-risk list, but exposure and share fall |
| **CAR imported +4** | 0.05 | **0.06** | **WHO Priority 2 → 1B; Ubangi-river flag; Poko-road axis; Bas-Uélé crossings 34–39% activated** |
| **RoC imported +4** | 0.03 | **0.04** | **WHO Priority 2 → 1B; Kisangani rebound with nosocomial spread; daily Fluvial Corridor call** |
| Kenya imported +4 | 0.03 | **0.02** | intensity flat, exposure −12%; left at WHO Priority 2 |
| Sud Ubangi multiplier | 2.8 | **2.3** | the province started transmitting alert data and re-measured its contact denominator |
| Bas-Uélé multiplier | 2.4 | **2.5** | 34–39% of points of control activated, no CTE, no ambulance, no WASH kits |
| South Kivu residual | [0.60, 0.20, 0.08, 0.04] | **[0.50, 0.18, 0.07, 0.03]** | 112 days silent; the index case's travel history is now 70 days old |
| `q` (six neighbours) | — | **−0.01 each** | WHO 13 Sep: repeat-readiness average **55% → 61%** |
| `ANY_NEIGHBOUR` imported | 0.17 / 0.30 / 0.41 / 0.50 | **0.17 / 0.28 / 0.38 / 0.47** | first fall of the series: the exposure drop outweighs the corridor rises |

**The one-line summary of the week:** the epidemic turned down and the aggregate fell with it, but
the *composition* kept rotating outward — the outbreak placed a health zone directly on the South
Sudanese border for the first time, WHO's own cross-border risk modelling promoted CAR and the
Republic of the Congo into the top preparedness tier, and North Kivu's decline left a residue that
is disproportionately concentrated on the Uganda border axis.

---

## 8. Leading indicators to watch

Ordered by how much a single observation would move this forecast.

1. **A second confirmed case in Dungu, or any case in Watsa, Makoro, Niangara or Poko.** Dungu is
   currently one case in a zone that borders South Sudan. A second would justify raising South
   Sudan's Haut-Uélé coefficient again and would be the single strongest signal in the set. Equally
   informative in reverse: 21 days with nothing further retires it.
2. **The two pending Sud Ubangi INRB results** (community deaths sampled around 09-18). A positive
   would roughly double CAR's hazard and move the Republic of the Congo with it; two negatives,
   plus continued silence, would take CAR back toward 0.04.
3. **Whether North Kivu's decline continues or the surge moves south.** A confirmed case in
   **Rutshuru, Nyiragongo, Karisimbi, Kirotshe, Rwanguba or Kibirizi** — the six Rwanda-facing zones
   on WHO's invasion-risk list — would justify reversing the rest of the Rwanda coefficient cut. A
   third consecutive week of decline would take everyone down another notch.
4. **A confirmed case in Kamango.** It hosts Busunga, the highest-volume DRC→Uganda crossing in the
   in-repo table (1 308 passengers/day), and it is on WHO's invasion-risk list. This is the single
   most consequential zone for Uganda.
5. **Any confirmation in Aru, Ariwara or Mahagi.** Their quiescence is the main reason Uganda and
   South Sudan are not higher; a single case in any of the three reverses the Ituri coefficient cuts.
6. **Whether the Kisangani (Makiso/Kabondo/DHK) cluster keeps growing**, and whether DHK is actually
   closed. Kisangani is the pivot between the eastern and fluvial axes; WHO has flagged it for
   *"longer-distance dissemination towards Kinshasa"*. It is the main driver of the RoC number.
7. **Sud Ubangi's alert reporting.** The 2.3 multiplier assumes intermittent reporting. Continuous
   daily reporting would justify cutting it toward Bas-Uélé's level; a relapse into total silence
   would justify restoring 2.8.
8. **Haut-Uélé's point-of-entry completeness and body-swabbing rate.** Completeness 54.5% and 0% of
   intercepted bodies swabbed on 09-17. Sustained recovery above ~80% would unwind part of the South
   Sudan and CAR coefficient rises.
9. **The North Kivu point-of-control security situation.** Threats against providers and *"the
   absence of any support from security agents at the Butembo-axis crossings"* were recorded on all
   four of 09-16 → 09-19. That is the detection layer standing between a surging Beni and Kasindi.
10. **Uganda's border-closure status.** The repo's last explicit confirmation that the DRC–Uganda
    travel restrictions remain in place is still **2026-07-19**. If they have lapsed, Uganda's
    coefficients are too low — this remains the largest unmonitored countervailing assumption.

---

## 9. Key uncertainties

1. **The turn may not be a turn.** The whole 12% exposure fall rests on one completed week (472.9)
   whose seventh day is estimated, following a week (572) that was itself estimated one run earlier
   and came in 2.9% below the estimate. A single week above ~600 would erase the decline and put
   `ANY_NEIGHBOUR` back near 0.50. The six-week fit deliberately damps this (0.9625 → 0.9792) but it
   is the largest single driver of every number that fell this run.
2. **Uganda's +4 still sits above the purely empirical ceiling**, 0.261 against a flat-prior
   predictive of 0.237, though the gap has closed from +0.037 to +0.024. I justify the excess by
   information a single-rate model cannot see (41% of North Kivu's cases on the Kasindi/Mpondwe
   axis, Kamango on WHO's invasion-risk list). If another zero week arrives with the Ituri corridor
   still at 2%, it should come down to ~0.23.
3. **Rwanda diverges most from the external model.** The *Lancet Infect Dis* study puts South Sudan
   an order of magnitude above Rwanda; I have them at 1.5×. My ratio reflects in-repo evidence that
   study's calibration (anchored at Ituri cumulative cases on 2026-05-18) could not have used —
   including WHO's own invasion-risk list — but it is a genuine disagreement with a published model.
   If forced to move, I would move Rwanda down rather than South Sudan up.
4. **WHO's invasion-risk list is doing a lot of work this run** and I am treating it as evidence on
   the strength of a single validated prediction (Dungu, flagged 09-13, affected 09-18). One
   confirmation is not a skill estimate. The repo gives no probabilities, no methodology and no
   track record for that list, so my use of it — raising Rwanda's, Uganda's, CAR's, Burundi's,
   Tanzania's and Zambia's North Kivu/Haut-Uélé coefficients — is a **structural prior** built on it.
5. **The Sud Ubangi and Bas-Uélé coefficients remain the least-evidenced numbers in the run.** CAR
   1.1 and RoC 0.95 per 1 000 cases are **structural priors** built on geography (Zongo–Bangui, the
   Ubangi frontage) plus INSP's and Africa CDC's river warnings. The repo contains **no mobility data
   for that border at all** — the in-repo point-of-entry table covers only DRC→Uganda crossings.
   These could be wrong by a factor of two in either direction.
6. **The border-corridor share (§3c) is a one-week measurement on small numbers.** Ituri's 2.0% rests
   on six Tchomia cases and North Kivu's 41.4% on Beni's 53; a single week's zone-level noise could
   move either materially. It is also a *case-location* measure, not a *movement* measure — an
   infected trader from Bunia can reach Mahagi in a day, and the index case in Sud Ubangi
   demonstrates that long-range movement is real. The PoE volumes themselves are static means over an
   **unstated** set of sitreps (the mobility review flags this explicitly) and predate the outbreak's
   expansion.
7. **Undetected importations may already exist.** Every probability here is for a *detected,
   laboratory-confirmed* case. WHO's driver (ii) is explicit that some neighbours may lack the
   capacity to detect one quickly, and this week's alert-cascade deterioration (verification 89.4% →
   82.9%) makes that more, not less, likely. The zero-history record constrains *detected*
   importations only.
8. **The anchor row is an INSP grid fallback**, and the 09-19 figure used to complete the partial
   week comes from the qualitative summary rather than the numerical series. Both reconcile exactly
   against INSP's verbatim text (§2), but they carry one less layer of independent verification.
9. **The zero-history diagnostic is more strained than last week** (P(zero) 0.396 → 0.338), driven
   by CAR's and RoC's 38% intensity rises. The diagnostic applies current shares to the whole
   cumulative case count and therefore overstates exactly those two, but it is a real warning that
   the westward rotation cannot keep being priced upward indefinitely without an observation.
10. **Independence in `ANY_NEIGHBOUR` is wrong in a known direction** (§3h), and **the floor hides
    real differentiation**: all twenty `local_transmission` rows and six of the twenty
    `imported_case` rows report 0.01 or sit at the floor at some horizon. §5 tabulates the unrounded
    values so the ordering is recoverable; a reader using only the CSV will see ties that the model
    does not have. The damping exponent (0.55) and `g_k` remain held constants, unvalidated against
    outcome data because the event has never been observed.
