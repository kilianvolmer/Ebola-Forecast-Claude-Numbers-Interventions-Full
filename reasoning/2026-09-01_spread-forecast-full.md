# Cross-border BDBV spillover-risk forecast — 2026-09-01

**Forecast date:** 2026-09-01 (Tuesday)

**Source (affected) country:** **DRC only.** The task framing names "DRC + Uganda", but the
repository is unambiguous that Uganda's Ministry of Health **declared its outbreak over on
2026-07-28** (`context_summary.json`, Africa CDC executive briefs on the data of 30–31 July and
1–2 August 2026, which retain Uganda's cumulative figures "only as historical totals for continental
reporting"). `spread_summary.json` still carries Uganda with status `ended` and
`last_confirmed_case_date` **2026-06-21**; WHO's external situation report of **2026-08-16** — still
the newest WHO report in the repo — records **31 consecutive days without a new confirmed case**
since the last patient was discharged on 2026-07-16, all contacts closed out. Per the standing
instruction to adjust the set if the affected set changes, Uganda stays out of the source set and
remains a **forecast target** at risk of *re*-introduction (§2). This matches the 2026-08-04,
08-11, 08-18 and 08-25 runs.

**Anchor:** **2026-08-30 — 6 100 cumulative laboratory-confirmed cases and 2 950 confirmed deaths
in DR Congo** (case fatality 48.4%), INSP situation report **N°108** for the **reporting day of
30 August 2026** (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`), quoted verbatim in
`spread_summary.json` and recorded as the `insp_fallback` entry in
`DRC_numerical_data_daily_metadata.json`. See §2 for the reconciliation: the row labelled 2026-08-30
in `data/processed/DRC_numerical_data_daily.csv` is column-shifted and INSP's own text is used
instead. The anchor **coincides exactly with a Sunday reporting week-ending**, so unlike the four
previous runs there is no partial bucket between the anchor and the +1 reporting week.

**Horizons:** weekly WHO AFRO / INSP reporting week-endings, **Sunday** — verified: every `AfroWHO`
data-as-of date in `data/context-summaries/context_summary.json` from 2026-05-24 to 2026-08-16 is a
Sunday, and the anchor 2026-08-30 is itself a Sunday. **+1 = 2026-09-06 (7 d from anchor),
+2 = 2026-09-13 (14 d), +3 = 2026-09-20 (21 d), +4 = 2026-09-27 (28 d).** Probabilities are
**cumulative** — the chance the event is observed by the end of the week ending `horizon_date`.

**Output:** `forecasts/spread/2026-09-01_full.csv` (88 rows = 10 neighbours × 2 events × 4 horizons
+ 8 `ANY_NEIGHBOUR` rows).

**Model script:** `forecasts/spread/2026-09-01_spillover_model.py` — reproduces the CSV and prints
every diagnostic quoted below, including the falsification checks and the full self-check.

**Prior runs:** `forecasts/spread/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`,
`2026-08-18_full.csv`, `2026-08-25_full.csv` and their reasoning files — used as priors and compared
against throughout; §7 lists every place my view changed and why, §0 records how the priors are
tracking.

---

## 0. How the prior forecasts are tracking

| prior run | horizons now closed | forecast (`ANY_NEIGHBOUR` imported) | outcome at this anchor |
|---|---|---|---|
| 2026-07-28 | +1 … +4 (08-02 → 08-23) | 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +4 (08-09 → 08-30) | 0.16 / 0.29 / 0.41 / 0.52 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 … +3 (08-16 → 08-30) | 0.20 / 0.34 / 0.46 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 … +2 (08-23, 08-30) | 0.19 / 0.34 | **no importation anywhere** ✔ |
| 2026-08-25 | +1 (08-30) | 0.18 (Uganda 0.10) | **no importation anywhere** ✔ |

The 2026-08-04 run's four-horizon window has now closed out in full with the event not observed, as
has every horizon of the 2026-07-28 run.

**Not a single laboratory-confirmed BDBV case has been detected in any neighbouring country.** A
programmatic scan of all four summary files (`context`, `spread`, `npi`, `pharma`) for every
neighbour name paired with "confirmed / imported case", "importation", "suspected case" or "alert"
returns nothing: the only non-DRC country records in `spread_summary.json` remain **Uganda**
(`ended`), **France** (2026-06-24, `ended`) and **Germany** (medevac, `active`); the last two are
not land neighbours. The low-probability side of this forecast has now been correct six times
running — expected behaviour for a rare event, individually weak evidence, but it accumulates, and
§3(d) carries it as an explicit falsification constraint that is now materially tighter.

**Where the prior run's source-pressure projection missed.** It projected **585** confirmed cases
for the week ending 2026-08-30; the realized figure is **516** — a **+13.4% over-projection**. It
had imputed the week ending 2026-08-23 at ≈575 against a realized **563** (+2.1%). The fitted
weekly growth ratio has now fallen through 1: from 1.083 (08-18 run) to 1.032 (08-25 run) to
**0.988** this run.

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases; weekly incidence; growth fit; anchor | 2026-08-30 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP series and the `insp_fallback` record documenting the defective 2026-08-30 row (`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`, `SitRep_MVEBDB_108_30_08_2026.pdf`) | 2026-08-30 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened, 3 525 persons tested | dashboard as of 2026-07-28 (still the newest; metadata records "Updated 35 days ago") |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case **2026-06-21**; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, Uganda `ended`); **Ganga (Bas Uélé), Biena and Manguredjipa (North Kivu) newly affected**; **Aru reconfirmed 2026-08-28**; 60 affected health zones with per-zone last-confirmed-case dates; INSP daily provincial and health-zone splits; realized exportation pathways (Uganda, France, Germany) | INSP 2026-08-30 / AfricaCDC 2026-08-28 / WHO 2026-08-16 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels and the CAR risk record; WHO/Africa CDC preparedness tiering and the eight repeat readiness assessments; named cross-border corridors; PoE traveller volumes, alert locations and functionality; the Bangui cross-border meeting; Bas-Uélé IPC/readiness activity in the Bondo/Bili/Monga belt | INSP 2026-08-30 / AfricaCDC 2026-08-28 / WHO 2026-08-16 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation, alerts, body interceptions and refusals by province; the **providers' strike** in Haut-Uélé; Ituri's 1-of-11 strategic points; Uganda's PoE measures, border closure and travel restrictions; the 18 countries with travel measures | INSP 2026-08-30 / WHO 2026-08-16 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** (Oxford ChAdOx1 BDBV Phase I, first participant 2026-07-24; Moderna mRNA-1469 Phase I in Canada from 2026-08-04); WHO: ERVEBO **should not** be used programmatically for BDBV; **the new compassionate ERVEBO campaign** (16 520 Gavi-financed doses landed at N'djili 2026-08-21; 20 frontline workers vaccinated at Buta 2026-08-26; 122 at Makiso-Kisangani 2026-08-27); Nairobi among WHO's logistics hubs | WHO 2026-08-16 / INSP 2026-08-31 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| WHO, *Rapid risk assessment — Ebola (Bundibugyo virus disease), DRC, Uganda and countries with land borders adjoining countries with documented BDBV detection*, **v3, 06 June 2026** | https://cdn.who.int/media/docs/default-source/_sage-2026/who-rapid-risk-assessment-ebola-bundibugyo-virus-disease--democratic-republic-of-the-congo--uganda--and-countries-with-land-borders-adjoining-countries-with-documented-bdbv-detection-v3.pdf | 2026-09-01 | **method**: WHO's own framework for assessing the land-border-neighbour class. It assigns that class an overall risk of **High** with **Moderate** confidence, and names exactly three drivers: (i) *"sustained population mobility across porous borders linked to cross-border trade and mining activities, combined with operational constraints resulting from insecurity, displacement, and limited healthcare access"*; (ii) *"insufficient laboratory capacity, coupled with limited experience in BVD surveillance … may reduce the ability of some neighbouring countries to rapidly detect and contain imported cases"*; (iii) *"variable levels of readiness for community engagement, community-based surveillance, social listening"*. Driver (ii) is the explicit warrant for this model's **detection asymmetry** (§3(e)): low-capacity neighbours get a *lower* observed-importation probability and a *higher* `q_i`. Used for structure only — it is older than the repo evidence and no figure is taken from it. |
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-09-01 (re-verified) | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26), 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-09-01 (re-verified) | branching-process framework for P(onward transmission \| introduction); introduction-specific reproduction numbers (**travellers R = 2.9**, **medevac R = 0.05**, **locally acquired under control Rc = 0.3**); finding that *identifying incoming patients reduces risk more than reducing transmission from identified patients* |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | 2026-09-01 (re-verified) | **method**: Poisson "≥1 importation" formulation on a per-traveller rate — ~1 importation per **23 000** travellers (90% UI 13 000–54 000) leaving the North Kivu/Ituri region; worked example P = 0.45% (90% UI 0.20–0.85%) for 100 travellers over a fortnight. Used only as an order-of-magnitude sanity bound (§3(d)) |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | 2026-08-25 (carried) | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural findings that **neighbours account for ~85% of estimated continental risk**, the elevated-risk set (South Sudan, Rwanda, Kenya, Tanzania, Zambia, Ethiopia, Burundi, Angola, South Africa, CAR, Nigeria) and the **three largest readiness gaps: South Sudan, Burundi, CAR** |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-08-25 (carried) | historical spillover precedent: **Nigeria 2014** (imported traveller → 20 cases, onward transmission), **Mali 2014** (8 cases), **Senegal 2014** (1 case, no secondary cases); **Kivu 2018–2020** (3 470 cases) → **4 imported cases into Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, n = 131; DRC 2012, n = 62) exported nothing |
| Network-based modelling of BDBV importation into Uganda using IOM DTM flow data (medRxiv preprint) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | 2026-08-18 (carried) | structural prior on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

**External cross-check, not used to set any number.** The recalibrated stochastic modelling study of
this outbreak (*Lancet Infect Dis* 2026,
https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext), its
commentary (…/PIIS1473-3099(26)00352-X/fulltext), the SSRN preprint
(https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6794410) and the Epistorm international
dissemination report (https://epistorm.github.io/EBV2026/report_03_international.html) were all
re-attempted this run and remain inaccessible (403 / image-only). Search snippets describe a
**SEIRD ensemble with a linked spillover model using mobility volumes, infectious prevalence and
residual undetected border-crossing assumptions** — structurally the same object as this model — and
report whole-outbreak importation probabilities of **Uganda 79.9% ≫ South Sudan 37.5% > Rwanda 3.0%
> Burundi 0.4%**. My **ordering** agrees (Uganda ≫ South Sudan ≫ CAR ≈ Rwanda > Burundi); their
Rwanda/South Sudan ratio (0.08) is well below mine (0.32) — flagged in §9. Epistorm's snippet
ranks **Rwanda, Tanzania and Kenya** highest by relative risk (≈54% of the total), which is an
air-travel-weighted view that disagrees with mine — also flagged in §9. **No number of mine is taken
from any of them.**

---

## 2. Frame

### The source set: Uganda is not a source

`spread_summary.json` records **Uganda's status as `ended`**, `first_case_date` 2026-05-15,
`last_confirmed_case_date` 2026-06-21. Uganda's MoH declared the outbreak over on **2026-07-28**
(Africa CDC, briefs on the data of 30 July – 2 August 2026), and the Uganda dashboard's own metadata
is frozen at that date. **Therefore `source_countries` = `DRC`** (single value, no `;`), and Uganda
is a forecast target: any confirmed case in Uganda now constitutes a **re-introduction**, which is
exactly the event `imported_case` is defined to capture.

`spread_summary.json` records **DRC as `active`**, and at this anchor as **six** affected
provinces — Ituri **28/36**, North Kivu **15/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34 and
Bas Uélé **3/11** — **60 of 151 health zones (39.7%)** and 246 of 3 104 health areas (INSP N°108,
2026-08-30). Provincial cumulatives at the anchor: Ituri 5 016 / 2 274 (CFR 45.3%, 82.2% of the
national total), North Kivu 836 / 566 (**CFR 67.7%, the highest**), Haut-Uélé 222 / 97, Tshopo
19 / 8, Bas Uélé 4 / 3, South Kivu 3 / 1.

### Anchor, and the reconciliation it needed

The row labelled 2026-08-30 in `data/processed/DRC_numerical_data_daily.csv` reads
`national_cumulative_confirmed_cases = 39` and `national_cumulative_recovered_cases = 6100`. The
metadata explains why: that row is an `insp_fallback` scraped from the INSP post grid
(`https://insp.cd/sitrep-n108-mvebdb-30-08-2026/`) and it picked up the wrong cells — only two
indicators were found and both were mis-assigned. The rows for 2026-08-21, 08-23, 08-27 and 08-29
are defective in the same way, and the 2026-08-06 row (daily-new values 5 / 53 / 3 written into
cumulative columns) is dropped as in every previous run.

INSP's own text, quoted verbatim in `spread_summary.json`, gives the series cleanly for every
reporting day: **5 584 (08-23, N°101), 5 656 (08-24, N°102), 5 713 (08-25, N°103), 5 794 (08-26,
N°104), 5 863 (08-27, N°105), 5 945 (08-28, N°106), 6 041 (08-29, N°107), 6 100 (08-30, N°108)**.
Per the standing rule — **when sources disagree on a matching date, trust the more authoritative one
and reconcile on matching dates** — the series is reconciled to INSP. The reconciliation is safe
because the clean rows of the CSV and the INSP text agree exactly wherever both exist (08-24 5 656,
08-25 5 713, 08-26 5 794, 08-28 5 945). After the repairs the confirmed-case series is monotone
throughout.

*One small divergence worth recording.* INSP's N°105 gives 5 863 for 08-27 while the CSV's clean
08-28 row gives 5 945 — consistent. But N°103's own key-messages box repeated the previous day's
totals (5 656 / 2 715) while its tables gave 5 713 / 2 744; `spread_summary.json` flags this and the
table values are used, as INSP's subsequent reports carry them forward.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment below is
evidence-based or explicitly labelled a structural prior.*

**On Uganda.** The task's neighbour list omits Uganda because it lists Uganda as an affected source
country. Since the repository puts Uganda's outbreak in the past, Uganda moves out of the source set
and into the neighbour set, exactly as in the four previous runs. It is the single highest-risk
neighbour.

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour, for the same reasons as the previous four runs: dropping a country between
runs breaks comparability with five prior CSVs, and its exposure is real and repo-documented
(Nairobi is one of WHO's logistics hubs for this response — Kinshasa, Nairobi, Dubai, Dakar; WHO
assessed Kenya's designated isolation units and finalised SOPs *specifically for an importation
event* on 2026-07-12; Kenya is among the eight countries with a completed repeat readiness
assessment). Its probabilities sit in the lower half of the differentiated group precisely because
it is second-order.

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
term — the same structure as the 2026-08-04, 08-11, 08-18 and 08-25 runs, so the runs are directly
comparable. Script: `forecasts/spread/2026-09-01_spillover_model.py`.

### (a) Source pressure

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in the repaired series:

| week ending | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | **08-30** |
|---|---|---|---|---|---|---|---|
| new confirmed | 460 | 839 | 540 | 579 | 640 | **563** | **516** |
| adjusted for fit | 460 | **535.5** | 540 | 579 | 640 | 563 | 516 |

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in one day, footnoted by INSP as not reflecting 24-hour
notifications only); that day is replaced by the median of the week's other six days, giving 535.5 —
the same adjustment as the four previous runs, kept for comparability. It sits outside the fitting
window.

**The epidemic has turned.** Weekly ratios over the last four weeks are 579/540 = 1.072,
640/579 = 1.105, 563/640 = **0.880** and 516/563 = **0.917** — two consecutive declines. A
log-linear fit to the five weeks 2026-08-02 → 2026-08-30 gives a weekly growth ratio of **0.9882**
(against 1.0318 last week and 1.0826 the week before), damped by an exponent of **0.55** →
**0.9935**.

*The damping exponent is held at 0.55* (**structural prior**, unchanged). The exponent shrinks the
fitted ratio toward 1 in either direction; with a fitted ratio of 0.988 it now barely matters at all
(0.988 undamped vs 0.9935 damped implies 2 004 vs 2 031 cases over four weeks, a 1.3% difference).
Holding it constant also removes the pattern the last two runs criticised — refitting the exponent
to a single week's error.

*Corroborating evidence for a real decline rather than a reporting artefact:* daily confirmations
ran 70 / 72 / 57 / 81 / 69 / 82 / 96 / 59 over 08-23 → 08-30, and the two highest days (96 on 08-29,
82 on 08-28) are late in the window — so the fall is a level shift from the 08-16 peak, not a
collapsing tail. *Against it:* geographic expansion has **not** stopped — three newly affected health
zones inside the window (**Ganga** in Bas Uélé on 08-24, **Biena** and **Manguredjipa** in North Kivu
on 08-26), taking the country from 57 to **60** affected health zones; **Aru** and **Bafwasende**
both resumed after 19 and 22 quiet days; and 08-30 is a Sunday, which runs low.

Projection: **513, 509, 506, 503** confirmed cases in weeks +1…+4. Because the anchor *is* a
week-ending, there is no already-spent partial bucket to add. **Total four-week exposure = 2 031
confirmed cases** (against 2 484 in the prior run, **−18.3%**). This is again the dominant downward
force in the run and it is why most neighbours fall despite corridor evidence that got worse.

### (b) Province split of the source pressure

Realized daily provincial splits of new confirmations over the seven reporting days
2026-08-24 … 2026-08-30 (INSP N°102–N°108, quoted verbatim in `spread_summary.json`; Africa CDC
executive briefs corroborate through 08-28):

| reporting day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | total |
|---|---|---|---|---|---|---|
| 2026-08-24 | 61 | 7 | 3 | 0 | **1** | 72 |
| 2026-08-25 | 34 | 18 | 5 | 0 | 0 | 57 |
| 2026-08-26 | 52 | 22 | 5 | **2** | 0 | 81 |
| 2026-08-27 | 43 | 13 | 11 | **2** | 0 | 69 |
| 2026-08-28 | 66 | 12 | 4 | 0 | 0 | 82 |
| 2026-08-29 | 61 | 28 | 7 | 0 | 0 | 96 |
| 2026-08-30 | 44 | 8 | 6 | 0 | **1** | 59 |
| **total** | **361 (69.96%)** | **108 (20.93%)** | **41 (7.95%)** | **4 (0.78%)** | **2 (0.39%)** | **516** |

Against the previous three windows (08-04…07: Ituri 78.5%, NK 12.8%, HU 8.1%; 08-08…15: 75.7 /
17.1 / 6.6; 08-16…22: 72.8 / 20.8 / 6.0 / 0.18 / 0.18): **Ituri has given up share in four
successive windows** (78.5 → 75.7 → 72.8 → **70.0**), **North Kivu has plateaued** at ~21% after
three straight rises, **Haut-Uélé has rebounded** (6.0 → **7.95%**), and **Tshopo (×4.3) and Bas
Uélé (×2.2) both stepped up** off tiny bases.

Shares used, continuing Ituri's decline mildly, holding North Kivu and Haut-Uélé, keeping Tshopo at
its realized level and letting Bas Uélé drift up (**structural prior**; the columns are normalised
in code):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.697 | 0.694 | 0.691 | 0.688 |
| North Kivu | 0.210 | 0.211 | 0.212 | 0.213 |
| Haut-Uélé | 0.080 | 0.081 | 0.082 | 0.083 |
| Tshopo | 0.0075 | 0.0075 | 0.0075 | 0.0075 |
| Bas Uélé | 0.0055 | 0.0060 | 0.0065 | 0.0070 |
| South Kivu | 0 | 0 | 0 | 0 |

### (c) Two off-share exposure terms

**South Kivu — closed, but reporting-dark.** The province has recorded **no confirmed case since
2026-05-29** (**93 days** at the anchor), both the province and Miti-Murhesa carry status `ended` in
`spread_summary.json`, and the province reports no active contact. Against that, its alert
reporting has gone dark: `context_summary.json` records that South Kivu **transmitted no alert data
at all for 26, 28 and 30 August** (all indicators "not available") and recorded **zero alerts on
29 August**, while 6 600–9 700 travellers per day continued to pass its Uvira crossings (Kavimvira,
Kalundu, Kivovo, Beach Maendeleo, Kasenga) and its PoE report completeness sat at 55.5%. Absence of
evidence is weak evidence here, so the residual cluster term is cut only slightly, from
[1.0, 0.3, 0.1, 0.05] to **C = [0.80, 0.25, 0.10, 0.05]** confirmed-case-equivalents per week. The
magnitude is a **structural prior**; the closure, the day-counts and the reporting blackout are
in-repo facts. This is why Burundi and Rwanda still do not rise on their Kivu channels.

**Bas Uélé — the multiplier is cut again, the share is raised again.** The province now has **four
confirmed cases in three health zones**: Buta (08-12, community death, post-mortem swab, estimated
onset 08-01), Viadana (08-18, a living case), **Ganga (08-24, a living case in the Agri-Uélé health
area, isolated at HGR Ganga)** and **Ganga again (08-30, a community death confirmed by the single
positive post-mortem swab among the province's samples)**. **None of the four has a stated route.**
Two of the four were found only after death. The province still has **no confirmatory laboratory of
its own**.

Against that, more of the hypothesised hidden transmission is becoming visible and detection is
improving: a **fourth** Bas Uélé health zone (**Koteli**) now has functioning points of control
generating alerts (PK65 Sukisa and PK25 Koteli, 08-29 and 08-30, both invalidated after
investigation); **PK15 Bale (Buta) intercepted, validated and swabbed a body on 08-28** (100% of the
day's interceptions); **ERVEBO frontline-worker vaccination began at Buta on 08-26** (20 PPL); and
IPC inputs reached the **Bili, Titule and Bondo** health zones on 08-30. The multiplier is therefore
cut **m = 3.0 → 2.6** while the provincial share is raised **0.0035 → 0.0055–0.0070**; the product
rises 0.0105 → 0.0143 at +1 (**+36%**). Both are **structural priors**.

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
| **Uganda** | **0.1720** | **0.2150** | 0.0170 | 0.0064 | 0.0020 | **0.0150** |
| **South Sudan** | **0.0610** | 0.0033 | **0.1900** | 0.0065 | **0.0170** | 0 |
| **CAR** | 0.0084 | 0 | **0.0950** | **0.0880** | 1.0000 | 0 |
| **Rwanda** | 0.0079 | **0.0600** | 0 | 0.0026 | 0 | 0.0922 |
| **Kenya** | 0.0130 | **0.0107** | 0.0040 | **0.0035** | 0.0010 | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | 0.0140 | **0.1700** | **0.1900** | 0.0065 |
| **Burundi** | 0.0045 | **0.0190** | 0 | 0.0045 | 0 | 0.1356 |
| **Tanzania** | 0.0038 | 0.0095 | 0 | 0.0040 | 0 | 0.0504 |
| **Zambia** | 0.0037 | 0.0072 | 0 | 0.0037 | 0 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | **0.0027** | 0.0041 |

Share-weighted per-case corridor intensity (×10⁻³), this run vs the 2026-08-25 run — i.e. how much
the *corridor* picture moved, net of exposure:

| neighbour | this run | prior | change |
|---|---|---|---|
| Uganda | 0.1665 | 0.1574 | **+5.8%** |
| South Sudan | 0.0587 | 0.0540 | **+8.7%** |
| Central African Republic | 0.0284 | 0.0280 | +1.5% |
| Rwanda | 0.0181 | 0.0185 | −2.3% |
| Kenya | 0.0117 | 0.0116 | +0.4% |
| Republic of the Congo | 0.0110 | 0.0108 | +1.7% |
| Burundi | 0.0072 | 0.0073 | −1.4% |
| Tanzania / Zambia / Angola | 0.0047 / 0.0041 / 0.0038 | unchanged | ±0.1% |

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  **1 040** confirmed cases between Uganda's first case (2026-05-15, DRC cumulative ≈ 8) and its last
  (2026-06-21, DRC cumulative 1 048) — **1.44 × 10⁻²** importations per DRC confirmed case,
  reflecting an exceptional pathway (routine Congolese medical referral from Ituri into Hoima/Kampala
  plus the DRC–Uganda trucking route) *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **5 052** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 5.94 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 6.7 × 10⁻⁴).

Uganda's coefficients imply a share-weighted rate of **1.66 × 10⁻⁴ per source case**, an expectation
of **0.841** importations over that post-closure window, and **P(observe zero) = 0.431** — the model
is not falsified by the zero, but it sits closer to the edge than last week (0.485).

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate after 0 events in 5 052 source cases, the predictive probability of ≥1 importation over
the next 2 031 source cases is **0.155** under a Jeffreys Gamma(0.5, N) posterior and **0.287** under
a flat Gamma(1, N). My province-resolved value for Uganda at +4 is **0.286** — sitting essentially
*at* the top of that empirical bracket, which is where WHO's standing assessment and this week's
Kasindi corridor evidence (§4) argue it belongs, and which I would not push above.

**Zero-history constraint.** Nine neighbours other than Uganda × 6 100 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.901**, i.e. **P(observing zero) = 0.406** — consistent with the record, though,
like Uganda's, tighter than last week (0.527). Per-neighbour historical expectations: South Sudan
0.358, CAR 0.173, Rwanda 0.111, Kenya 0.071, Republic of the Congo 0.067, Burundi 0.044, Tanzania
0.029, Zambia 0.025, Angola 0.023.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ imported cases per source case
into the single most-connected neighbour and effectively zero elsewhere. My forward coefficients sit
an order of magnitude below that for Uganda (1.66 × 10⁻⁴) and far below it for everyone else. The
two prior BDBV outbreaks (Uganda 2007 n = 131; DRC 2012 n = 62) exported nothing at all, which is
why the base rates here are low in absolute terms.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers leaving
the North Kivu/Ituri outbreak region. DRC's monitored points recorded **223 103 movements on
2026-08-23, 264 624 on 08-24, 323 949 on 08-25, 261 402 on 08-26, 261 780 on 08-27, 263 678 on
08-28, 264 693 on 08-29 and 254 483 on 08-30**; naively applying ECDC's rate to those totals would
predict ~10 importations per day, which is absurd — precisely because DRC's PoE counts are dominated
by short-range circulation *inside* the affected provinces, not by people leaving the outbreak region
and crossing an international frontier. ECDC is used only as a reminder that per-traveller rates
cannot be read off PoE volumes; the in-repo Uganda calibration remains the anchor.

### (e) Local transmission

```
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

* `q_i` = P(≥1 *detected* onward generation | importation). Branching process with negative-binomial
  offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): **0.162** at R = 0.3 (immediate
  isolation — Toth's "locally acquired under control"), **0.282** at R = 0.95, **0.400** at R = 2.9
  (Toth's traveller R). Empirical anchors: **Uganda 2026** — 15 importations produced one seeding
  event and 5 local cases (~7%, in a country with an exceptional response); **Uganda 2019** — 4
  importations, no onward generation; **West Africa 2014** — Nigeria and Mali seeded onward
  transmission, Senegal did not.
  Assigned: **CAR 0.36**, South Sudan 0.32, Rep. of the Congo 0.29, Burundi 0.27, Tanzania/Angola
  0.26, Zambia 0.25, Rwanda/Kenya 0.17, Uganda 0.14 — higher where first-case detection would be
  later. **These are structural priors.** *No `q` changes this run*: WHO's list of countries with a
  completed **repeat readiness assessment** is unchanged at eight (Angola, CAR, South Sudan,
  Tanzania, Kenya, Republic of the Congo, Rwanda, Zambia) because there has been no new WHO report
  since 2026-08-16. **Burundi remains the only neighbour with no repeat assessment recorded anywhere
  in the repo.** The direction of this asymmetry is exactly what WHO's own rapid risk assessment
  prescribes (§1, driver (ii)).
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
  ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
  generation inside the window; the non-zero value at +1 allows for an importation that already
  occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design.
* **No vaccine damping — but the picture changed.** `pharma_summary.json` records that DRC received
  its **first 16 520 Gavi-financed ERVEBO doses at N'djili airport on 2026-08-21** (of 50 120
  expected), launched a **compassionate frontline-worker campaign** with 2 000 doses prioritised to
  Makiso-Kisangani, Kabondo and Mangobo (Tshopo) and Buta (Bas Uélé), vaccinated **20 frontline
  workers at Buta on 08-26** and **122 at HGR Makiso-Kisangani on 08-27**, and is preparing a
  compassionate campaign in North Kivu. This is the first Ebola vaccination of this outbreak and it
  is a real hardening of two of the hubs that matter for CAR and the Republic of the Congo. But WHO's
  guidance, restated 2026-08-16, is explicit that **licensed ERVEBO should not be used
  programmatically for BDBV** because the evidence for meaningful cross-protection against
  Bundibugyo virus is insufficient, and there is **still no licensed BDBV vaccine** (Oxford ChAdOx1
  BDBV and Moderna mRNA-1469 are both Phase I). Neighbours therefore still have no validated
  ring-vaccination tool, so `q_i` is **not** reduced. The campaign is instead reflected only in the
  small cut to the Bas Uélé multiplier (§3(c)) and in the Tshopo/Bas Uélé coefficients.

### (f) Reporting floor

Probabilities are floored at 0.01 so that no cell reports 0.00 for a genuinely non-zero rare event.
Most `local_transmission` cells and the five lowest `imported_case` rows sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored values
would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true 0.005 at +1 for local transmission).
The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the reported
per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies. The correlation matters most between **Uganda and South Sudan** (both fed
by northern Ituri and the Ariwara/Aru axis) and between **Rwanda and Burundi** (both fed by the Kivu
axis).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO overall risk levels are 15 days stale.** The newest WHO external situation report in the
  repo is still **2026-08-16** — no new one arrived this week, so the risk framing is carried
  forward: the risk of further geographic spread **within** DRC remains **very high**, the risk of
  **cross-border spread remains elevated**, Tshopo and **particularly the Kisangani transport hub**
  are of particular concern for longer-distance dissemination toward Kinshasa, and **"Uganda, South
  Sudan and the Central African Republic remain at particularly high risk of importation given their
  proximity, established cross-border population movements and connectivity along major mobility
  corridors."** The outbreak remains a **PHEIC** (16–17 May 2026) and an Africa CDC **PHECS**
  (18 May 2026). *That the assessment has not been refreshed while three new health zones became
  affected is itself a mild reason for caution.*
* **The corridors WHO names** (restated 2026-08-16): internationally, the **Ariwara–Aru–Mahagi**
  corridor links the affected area with Uganda's West Nile region *and onward to Eastern Equatoria
  State in South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)** and
  **Beni–Kasindi** corridors provide additional cross-border routes. Internally,
  **Butembo–Beni–Goma**, **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and
  **Bunia–Mongbwalu–Wamba–Isiro**.
* **WHO/Africa CDC preparedness tiering** (unchanged since 2026-06-07): Priority 1A = DRC, Uganda;
  **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR, Republic of the Congo,
  Ethiopia, Kenya, Tanzania, Zambia**. As of 2026-08-16, 31 of 47 Member States (66%) had submitted
  readiness assessments and **repeat readiness assessments cover eight high-priority countries**
  (Angola, CAR, South Sudan, Tanzania, Kenya, Republic of the Congo, Rwanda, Zambia — **not
  Burundi**). **Regional deployments continue in Burundi, CAR, DRC and South Sudan.** On
  **14–15 August 2026** WHO, Africa CDC and CEMAC convened a meeting in **Bangui** at which CAR, DRC,
  the Republic of the Congo, South Sudan and Uganda **identified priority risk corridors** and
  drafted a multi-country cross-border preparedness framework.
* **Point-of-entry network — very high volume, a degraded filter, and a strike that only partly
  ended.** Movements through monitored points ran **223 103 → 323 949 → 254 483** across 08-23 to
  08-30 at 97.5–98.2% screening coverage. Against that: **only 1 of Ituri's 11 strategic points of
  entry (9.09%) functioned without interruption on every single day 08-23 → 08-30**, with **Avakubi
  non-functional for security reasons** from 08-26 onward and Pont Ituri, Mabakese and Apinaka
  silent on individual days; **Haut-Uélé's PoE reporting completeness collapsed to 36% (4 of 11) on
  08-30**, its worst of the outbreak, with **six points of control (Dusu, Apodo, PK10 route Poko,
  Gossamu, Salisa, Aungba) transmitting no data** and the **Doko point of entry not operating on
  Saturdays and Sundays**; the **providers' strike** kept five Haut-Uélé points of control shut
  through 08-26 and INSP stopped attributing the outages to it from 08-27 without them all
  reopening; **only 7 of Tshopo's 20 planned points of control (35%) were activated** all week; and
  **Bas Uélé's completeness ran 22.2% (08-24) to 60% (08-28)**.
* **PoE screening detects almost nothing — with one new exception.** Alerts run in single or low
  double digits against ~260 000 daily movements (7 on 08-23, 12 on 08-24, 5 on 08-25, 14 on 08-26,
  7 on 08-27, 11 on 08-28, 8 on 08-29, 10 on 08-30). WHO recorded on 2026-08-02 that no confirmed
  case had ever been identified through point-of-entry or point-of-control screening. **That changed
  on 2026-08-25**: `npi_summary.json` records a body intercepted at the **Base Yedi point of control
  (Komanda health zone)** *whose swab was positive* — the first positive laboratory result generated
  by the PoE network in the repo record. It is a *post-mortem* detection of a body already in
  transit, so it demonstrates that infectious material is moving through the crossings as much as it
  demonstrates that the filter works.
* **Bodies keep moving, and often unswabbed.** Two intercepted at **Zunguluka (Mambasa)** on 08-23
  could not be swabbed for security reasons; one at **Mangina (Komanda)** on 08-24 and again on
  08-25 likewise; two at **Kasitu (Beni)** on 08-25 went to the Beni morgue (33.3% of the day's
  interceptions swabbed and secured); one at **Magambe (Isiro, Haut-Uélé)** on 08-26 was **released
  by the security services before it could be swabbed (0% that day)**; one at **PK15 Bale (Buta,
  Bas Uélé)** on 08-28 *was* validated and swabbed (100%).
* **Screening refusal has turned violent.** On **2026-08-23 six passengers who had refused screening
  assaulted the providers of the Mudzibala point of control**, where no uniformed security elements
  were present; INSP names Mudzibala, Zunguluka, Chai and Pont Chari as strategic crossings without
  a permanent security presence. Refusals of screening and handwashing were listed again on 08-27.
  In North Kivu, **Wazalendo combatants had to be sensitised on 08-29** to secure three points of
  control (Mususa, Cugeki, Kyaghala).
* **INSP's own diagnosis of why borders leak** (research pillar, restated daily): interprovincial and
  cross-border spread is attributed to **"uncontrolled movements of patients and of dead bodies, a
  large number of uncontrolled border crossing points, and corruption at intra- and inter-provincial
  control points"**, with **"cross-border exchanges with Uganda and South Sudan"**, population
  movements, insecurity and **artisanal mining** among the factors favouring transmission.
* **Detection quality remains poor and insecurity is biting.** North Kivu's provincial case fatality
  is **67.7%** at the anchor against Ituri's 45.3% — on INSP's own reading a signature of very late
  detection; community deaths dominate its confirmations (13 of 28 on 08-29, 5 of 8 on 08-30). The
  road to the **Bundji cemetery (Beni)** was impassable on 08-26 through 08-30 and the security
  pillar had to escort the burial team on 08-29. Haut-Uélé's contact follow-up swung between
  **57.4% (08-29)** and 84.0% (08-27) and the province **transmitted no surveillance data at all for
  08-25**. Tshopo's follow-up **collapsed to 44% on 08-29**. True infectious prevalence therefore
  exceeds the confirmed count and every hazard here is biased low.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions, screening,
  quarantine requirements or transport disruptions (10 non-African, 8 African); **Rwanda and Uganda**
  are named among those restricting travellers who were in DRC/Uganda/South Sudan in the previous
  21–30 days. Uganda's temporary closure of official crossings (announced 2026-05-27) was last
  directly confirmed in place on 2026-07-19; WHO confirms on 2026-08-16 that **screening and public
  health measures remain reinforced at airports, high-risk border crossings, major ports and internal
  transit routes in both DRC and Uganda**. Africa CDC and WHO explicitly recommend *against* trade
  and travel restrictions and instead urge **open borders with strengthened screening**, "in
  particular in the border areas around Mahagi, Aru and Ariwara".

---

### Uganda — highest risk by a wide margin (imported +4 = **0.29**, local +4 = **0.03**)

**Down from 0.33, entirely on exposure; the corridor evidence moved the other way again.** Uganda's
*per-case* corridor intensity rose **+5.8%** this run (0.1574 → 0.1665 × 10⁻³), on top of last week's
+12%.

*The single most important new evidence: Kasindi is now generating validated suspected cases.* Last
week's forecast rested on the inference that **Mutwanga**, which became North Kivu's 13th affected
health zone on 2026-08-21 with a post-mortem-only confirmation, contains **Kasindi-Lubiriha** — the
DRC terminus of the **Beni–Kasindi corridor** WHO names as a route to Uganda. That inference is now
directly corroborated by dated alert data rather than by geography:

* **08-26**: six alerts in North Kivu, **all at the Foner Kasindi point of control (Mutwanga health
  zone)**, four validated.
* **08-27**: six alerts, **at the Foner Kasindi point of control and the Kasindi point of entry
  (Mutwanga health zone)**, four validated and referred.
* **08-28**: seven alerts in North Kivu, two validated and referred.
* **08-30**: six alerts in North Kivu, **five validated and referred**, the named sites including
  **Foner Kasindi (Mutwanga)**, Mukulia (Beni), Matombo (Oicha) and Kangote (Butembo).

Four of the week's eight reporting days put validated, referred suspected cases at the Uganda border
crossing itself. Uganda's **North Kivu coefficient is raised a further 5% (0.2050 → 0.2150)**.

*The far-north Ituri channel came back too.* **Aru reconfirmed on 2026-08-28** — INSP N°106 records
1 new confirmed case, the zone's **first since 09 August, 19 days earlier**, so its episode never
reached the 21-day silent threshold and continues (8 cumulative cases, 6 deaths). Aru is one of the
three Ituri zones Africa CDC repeatedly names as sustaining cross-border risk with Uganda (with
Mahagi and Ariwara). **Tchomia**, on the Lake Albert crossing, confirmed on **08-23, 08-27 and
08-29** (57 cumulative). Against this, **Ariwara has recorded nothing since 08-17** (13 days),
**Aungba nothing since 08-20** (10 days) and **Mahagi nothing since 2026-07-27** (34 days). Net:
Ituri coefficient **+6% (0.1620 → 0.1720)**.

*Countervailing and strong.* Uganda retains the region's best detection: PoE screening, mandatory
digital Passenger Locator Forms, holding facilities for high-risk travellers, nationwide non-trauma
death surveillance, **mobile laboratories at Bwera (Kasese, facing Kasindi) and Arua**, all 831–836
listed contacts closed out, and entry restrictions on travellers who were in DRC/Uganda/South Sudan
in the previous 21–30 days. WHO confirms the measures were still reinforced on 2026-08-16. On the
DRC side the **80-bed Kasenyi Ebola treatment centre (inaugurated 2026-08-09)** puts care at the Lake
Albert frontier, reducing the incentive to cross for it — the mechanism behind most of Uganda's 15
importations.

*Why 0.29 and not higher.* Uganda has now gone **ten consecutive weeks (2026-06-22 → 2026-08-30)
with zero importations while DRC added 5 052 confirmed cases**, tightening the rule-of-three ceiling
to 5.94 × 10⁻⁴ per case; the empirical Jeffreys/flat bracket on that record is **0.155–0.287** and
0.286 sits essentially at its ceiling. *Why not lower.* WHO states flatly (2026-08-16) that Uganda
remains at particularly high risk of importation, and the Kasindi alert cluster is new, dated and
adverse. `q = 0.14` — the lowest assigned — because Uganda's realized record is one seeding event in
15 importations, and it absorbed four importations in 2019 with no onward generation at all.

### South Sudan — second (imported +4 = **0.11**, local +4 = **0.03**)

**Down from 0.12 on exposure, but its corridor intensity rose the most of any neighbour (+8.7%).**

*What improved for South Sudan.* **Aru reconfirmed on 08-28**, restoring the **Ariwara–Aru–Mahagi**
corridor that WHO describes as linking the affected area with Uganda's West Nile region "and onward
to Eastern Equatoria State in South Sudan" — Ituri coefficient **+9% (0.0560 → 0.0610)**.
**Haut-Uélé's share rebounded from 6.0% to 7.95%** and its cumulative confirmed cases grew from 173
(08-22) to **222 (08-30)**, +28% in eight days. And **its point-of-entry filter effectively
collapsed**: reporting completeness fell to **36% (4 of 11) on 08-30**, six points of control
transmitted no data, the province **transmitted no surveillance data at all for 08-25**, contact
follow-up fell to **57.4% on 08-29**, and the **Doko point of entry — an international crossing —
does not operate on Saturdays and Sundays**, a concrete, dated hole in the international filter.
Haut-Uélé coefficient **+8.6% (0.1750 → 0.1900)**.

*What did not improve.* **The Haut-Uélé border belt (Aba, Faradje, Dungu, Watsa, Niangara) remains
unaffected.** Every one of the province's 41 confirmations in the window was in the interior belt —
**Wamba (6+4+1), Pawa (4+4+5), Isiro (1+2), Boma Mangbetu (1)** — i.e. along the
Bunia–Mongbwalu–Wamba–Isiro axis, running *away* from the frontier, and Pawa has displaced Isiro as
the leading zone. The affected-zone count has been **frozen at 6 of 13 since Gombari on 2026-08-05**
(25 days), and **Gombari itself has been quiet since 08-20**.

*Countervailing.* South Sudan is Priority 1B, has a completed repeat readiness assessment, WHO
regional deployments ongoing, and joined the **Bangui priority-corridor meeting (14–15 Aug)**.
Detection probability is lower than Uganda's, which lowers the probability of the *observed* event
while raising `q` (0.32) — which is why South Sudan's `local_transmission` at +4 (0.0306) is close to
Uganda's (0.0341) despite an importation probability less than 40% as large.

### Central African Republic — third (imported +4 = **0.06**, local +4 = **0.02**)

**Up from 0.0533 to 0.0600 — the only neighbour to rise this run, and it rises against an 18.3% fall
in exposure. CAR consolidates the third place it took from Rwanda last week.**

*Bas Uélé went from a pattern to a trend.* The province acquired a **third affected health zone,
Ganga, on 2026-08-24** (a living case in the Agri-Uélé health area, isolated at HGR Ganga, an IPC
ring opened alongside Buta and Viadana; Africa CDC ESB No. 99 corroborates), and then a **fourth
confirmed case on 2026-08-30 — Ganga again, a community death confirmed by the single positive
post-mortem swab among the province's samples**, taking it to 4 cases / 3 deaths in 3 of 11 health
zones. **None of the four cases has a stated route.** Two were found only after death. The province
still has **no confirmatory laboratory of its own**, its PoE reporting completeness ran 22.2–60%, and
on 08-30 INSP reports a **stockout of hydro-alcoholic gel, single-use gowns, handwashing devices and
reusable aprons**.

*And the response itself has moved into the CAR-frontier belt.* `context_summary.json` and
`npi_summary.json` record that the briefing of **500 providers of the Aketi, Likati, Bondo, Monga and
Bili health zones** was delayed by IPC pre-stockout on 08-23 and 08-24; radio programmes ran at Buta
and **Bondo** on 08-26; sensitisation was intensified in **Bondo** and Ganga on 08-30; and IPC inputs
were finally received in the **Bili, Titule and Bondo** health zones on 08-30. This is *preparedness*
activity, not cases — but it is the response's own judgment about where in Bas Uélé the frontier risk
lies, and it is new this week.

*Countervailing, and real.* WHO's naming of CAR as at "particularly high risk of importation" is
unchanged since 08-16 (no new WHO report). CAR has completed a **repeat readiness assessment**,
hosted the Bangui corridor meeting on its own soil, and has WHO regional deployments ongoing.
Compassionate **ERVEBO vaccination of frontline workers began at Buta on 08-26** — the first Ebola
vaccination anywhere in this outbreak — although WHO's own guidance says ERVEBO should not be used
programmatically for BDBV.

Coefficients: Bas Uélé **held at 1.0000** (the increase is carried by the provincial share, up
0.0035 → 0.0055–0.0070, against a multiplier cut 3.0 → 2.6), Haut-Uélé **0.0900 → 0.0950**, Tshopo
**0.0850 → 0.0880**. The Bas Uélé term contributes ~50% of CAR's four-week hazard, Haut-Uélé ~27%
and Ituri ~21%.

Weak surveillance still gives CAR the lowest detection probability but the **highest `q` = 0.36** —
an importation would most likely be recognised only after onward spread — which is why CAR's
`local_transmission` at +4 (**0.0184**) is now the **highest of all neighbours**, above Uganda's and
South Sudan's, on a far smaller importation probability. Fanelli et al. independently name CAR among
the three largest readiness gaps on the continent. CAR is Priority 2.

### Rwanda — fourth (imported +4 = **0.04**, local +4 = **0.01**)

**Down from 0.046 to 0.036, and it now sits clearly below CAR.**

* **North Kivu's share has plateaued** at ~21% after three straight rises, and its cumulative grew
  from 714 (08-22) to **836 (08-30)**, +17%.
* **But the expansion continues to be in the wrong half of the province for Rwanda.** The two newly
  affected zones this week — **Biena and Manguredjipa, both 08-26** — are at the province's western
  and northern end, and the week's confirmations are in **Katwa (5+4+12+1), Butembo (3+5+4+1),
  Beni (4+2+8+2), Musienene (1+3+1), Masereka, Mabalako and Vuhovi** — the northern, Uganda-facing
  Beni–Butembo–Rwenzori belt, 250–350 km up the RN2 from Goma. **Lubero**, the epidemic's
  southernmost North Kivu zone, has recorded nothing since **2026-08-02 (28 days)**, and **Goma's own
  episode remains `ended`** (single case, 2026-05-25, **97 days**). Rwanda's North Kivu coefficient
  is therefore **cut a further 3% (0.0620 → 0.0600)** even though the province's share held.
* **The Bukavu axis is effectively closed.** South Kivu is **93 days** without a confirmed case,
  status `ended`, no active contact — though its alert reporting has gone dark (§3(c)), which is why
  the cluster term is cut only to [0.80, 0.25, 0.10, 0.05] rather than to zero.

*Countervailing and strong.* Priority 1B; **entry restrictions in force on travellers from
DRC/Uganda/South Sudan**; completed repeat readiness assessment; high detection capacity — so an
importation would be *found*, which raises the observed-event probability while lowering onward
spread (`q = 0.17`).

### Kenya (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.029 to 0.023.** Second-order neighbour (no DRC land border; §2). Exposure is
(i) long-range — **Nairobi is one of WHO's logistics hubs for this response** (Kinshasa, Nairobi,
Dubai, Dakar) and the **responder-exportation pathway is realized twice** (France 2026-06-24, Germany
medevac 2026-07-12) — and (ii) via Uganda's northern-corridor road and air links, which the Kasindi
signal feeds. Countervailing and strong: WHO assessed Kenya's designated isolation units and
finalised SOPs **specifically for an importation event** (2026-07-12), and Kenya is among the eight
countries with a completed repeat readiness assessment. Priority 2. Its North Kivu and Tshopo
coefficients are nudged up 2–6%; high detection → `q = 0.17`.

### Republic of the Congo (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.023 to 0.023 (0.0229 unrounded) — essentially flat, because the riverine channel
firmed by as much as exposure fell.** **Tshopo reactivated** after being quiet since 08-16:
**Makiso-Kisangani confirmed on 08-26 and 08-27** and **Bafwasende on 08-27** (its first since 08-05,
22 days), taking the province to 19 cases in 7 of 23 health zones and lifting its share ×4.3 to
0.78%. WHO's 2026-08-16 report flags **Tshopo and particularly the Kisangani transport hub as of
particular concern because of its connectivity and the potential for longer-distance dissemination
towards Kinshasa**; coefficient **0.1650 → 0.1700**. **Bas Uélé's third health zone** adds weight to
the Uele → Ubangi → Congo river channel (coefficient **0.1800 → 0.1900**). Also relevant: a confirmed
Ebola death occurred on a boat that left Kisangani between 19 and 21 July, and river shipowners have
been trained under the "River without Ebola" project.

Against: **only 7 of Tshopo's 20 planned points of control (35%) were activated** all week and its
contact follow-up collapsed to 44% on 08-29 — but the province also became the **flagship of the
compassionate ERVEBO campaign**, with the Minister of Health officially launching frontline-worker
vaccination at HGR Makiso-Kisangani on **08-27 (122 vaccinated)** and 2 000 doses prioritised to
Makiso-Kisangani, Kabondo and Mangobo. Kinshasa remains unaffected and the absolute counts are tiny.
RoC completed a repeat readiness assessment and joined the Bangui meeting → `q = 0.29`. Priority 2.

### Burundi (imported +4 = **0.01**, local +4 = **0.01**)

**Down from 0.019 to 0.015.** Priority 1B, with WHO regional deployments ongoing. Its only DRC
frontier is with **South Kivu** (the Uvira–Bujumbura axis), and South Kivu is now **93 days without
a confirmed case, status `ended`, with no active contact** — the exposure that mattered most for
Burundi has closed out. The one thing keeping its floor off the bottom is that South Kivu's
**alert reporting has gone dark** (no data at all for 08-26, 08-28 and 08-30; zero alerts on 08-29)
while 6 600–9 700 travellers a day continue through the **Uvira crossings (Kavimvira, Kalundu,
Kivovo, Beach Maendeleo, Kasenga)**, which remain under supervision. Its North Kivu coefficient is
cut a further 3% because that province's expansion is at its far northern and western end. `q` is
held at **0.27**, the highest of the non-CAR group relative to its risk tier, because **Burundi
remains the only neighbour with no repeat readiness assessment recorded anywhere in the repo** and
Fanelli et al. name Burundi among the three largest continental readiness gaps.

### Tanzania (imported +4 = **0.01**), Zambia (**0.01**) and Angola (**0.01**)

**All unchanged in the reported number, all down slightly unrounded** (Tanzania 0.0119 → 0.0095,
Zambia 0.0105 → 0.0083, Angola 0.0096 → 0.0077). No new evidence bears on any of them this week;
the whole movement is the 18.3% exposure cut. Tanzania's Lake Tanganyika / Kigoma exposure runs to
South Kivu and Tanganyika provinces — South Kivu closed out, Tanganyika never affected — with
secondary exposure via Rwanda/Burundi/Uganda. Zambia and Angola border DRC only in the far
south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda), with no affected province adjacent and
no confirmed case anywhere near. All three are Priority 2 with completed repeat readiness
assessments. Zambia ranks marginally above Angola on the Kasumbalesa long-haul trucking corridor
(**structural prior**); Angola's small Bas Uélé coefficient (0.0025 → 0.0027) reflects the
Ubangi–Congo river system reaching its Kongo Central frontier. All three sit on the 0.01 floor and
the ordering is preserved only in the unrounded values (§5).

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.08 (.0818) | 0.16 (.1564) | 0.22 (.2244) | **0.29** (.2864) | 0.01 (.0017) | 0.01 (.0088) | 0.02 (.0204) | 0.03 (.0341) |
| **South Sudan** | 0.03 (.0296) | 0.06 (.0583) | 0.09 (.0859) | **0.11** (.1125) | 0.01 (.0014) | 0.01 (.0075) | 0.02 (.0179) | 0.03 (.0306) |
| **Central African Republic** | 0.01 (.0145) | 0.03 (.0293) | 0.04 (.0445) | **0.06** (.0600) | 0.01 (.0008) | 0.01 (.0042) | 0.01 (.0104) | 0.02 (.0184) |
| **Rwanda** | 0.01 (.0093) | 0.02 (.0185) | 0.03 (.0275) | **0.04** (.0364) | 0.01 (.0002) | 0.01 (.0013) | 0.01 (.0030) | 0.01 (.0053) |
| **Kenya** | 0.01 (.0060) | 0.01 (.0119) | 0.02 (.0177) | 0.02 (.0234) | 0.01 (.0002) | 0.01 (.0008) | 0.01 (.0020) | 0.01 (.0034) |
| **Republic of the Congo** | 0.01 (.0056) | 0.01 (.0113) | 0.02 (.0171) | 0.02 (.0229) | 0.01 (.0002) | 0.01 (.0013) | 0.01 (.0032) | 0.01 (.0056) |
| **Burundi** | 0.01 (.0038) | 0.01 (.0074) | 0.01 (.0110) | 0.01 (.0146) | 0.01 (.0002) | 0.01 (.0008) | 0.01 (.0019) | 0.01 (.0034) |
| **Tanzania** | 0.01 (.0024) | 0.01 (.0048) | 0.01 (.0072) | 0.01 (.0095) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0012) | 0.01 (.0021) |
| **Zambia** | 0.01 (.0021) | 0.01 (.0042) | 0.01 (.0063) | 0.01 (.0083) | 0.01 (.0001) | 0.01 (.0004) | 0.01 (.0010) | 0.01 (.0018) |
| **Angola** | 0.01 (.0020) | 0.01 (.0039) | 0.01 (.0058) | 0.01 (.0077) | 0.01 (.0001) | 0.01 (.0004) | 0.01 (.0010) | 0.01 (.0017) |
| **ANY_NEIGHBOUR** | 0.15 (.1490) | 0.28 (.2754) | 0.38 (.3829) | **0.47** (.4743) | 0.01 (.0050) | 0.03 (.0257) | 0.06 (.0606) | 0.10 (.1020) |

**Comparison with the prior runs** (`imported_case` at +4; same source country and same ten
neighbours since 2026-08-04, so directly like-for-like):

| neighbour | 07-28 | 08-04 | 08-11 | 08-18 | 08-25 | **09-01** |
|---|---|---|---|---|---|---|
| Uganda | *(source)* | 0.33 | 0.36 | 0.36 | 0.33 | **0.29** |
| South Sudan | 0.22 | 0.10 | 0.16 | 0.14 | 0.12 | **0.11** |
| Central African Republic | 0.02 | 0.02 | 0.04 | 0.05 | 0.05 | **0.06** |
| Rwanda | 0.08 | 0.07 | 0.04 | 0.05 | 0.05 | **0.04** |
| Kenya | 0.05 | 0.03 | 0.03 | 0.04 | 0.03 | **0.02** |
| Republic of the Congo | 0.02 | 0.02 | 0.02 | 0.03 | 0.02 | **0.02** |
| Burundi | 0.03 | 0.03 | 0.02 | 0.02 | 0.02 | **0.01** |
| Tanzania / Zambia / Angola | 0.02 / 0.01 | 0.02 / 0.01 | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.40 | 0.52 | 0.56 | 0.57 | 0.52 | **0.47** |

`ANY_NEIGHBOUR` imported +4 falls 0.52 → **0.47** and local +4 0.11 → **0.10** — the second
consecutive fall. The cause is again arithmetic rather than reassuring: weekly incidence has now
declined twice (640 → 563 → 516) and the four-week case exposure is 18.3% smaller. Underneath that,
the *corridor* picture deteriorated for the two highest-risk neighbours — Kasindi generating
validated alerts on four of eight days, Aru back after 19 days, Haut-Uélé's PoE filter at 36%
completeness, a third and fourth Bas Uélé case, Tshopo reactivated — which is why **CAR is the only
neighbour to rise** and why Uganda's and South Sudan's per-case corridor intensities rose 5.8% and
8.7% even as their probabilities fell.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by construction:
  `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.08 ≤ 0.15 ≤ 0.19; +2 0.16 ≤ 0.28 ≤ 0.33; +3 0.22 ≤ 0.38 ≤ 0.46;
  +4 0.29 ≤ 0.47 ≤ 0.58. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.02 ≤ 0.06 ≤ 0.12; +4 0.03 ≤ 0.10 ≤ 0.15. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches the spec and
  the five prior files exactly; `days_from_anchor` = `horizon_date − anchor_date` in every row
  (7/14/21/28); every `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = **0.901**, P(observe zero) = **0.406**, observed zero; Uganda
  post-2026-06-21 window E = **0.841**, P(observe zero) = **0.431**, observed zero. Both are lower
  than last week (0.527 / 0.485): the parameters are being squeezed by the accumulating zero-record
  and would need a real cut if another two quiet weeks pass. ✔

All checks are executed inside `forecasts/spread/2026-09-01_spillover_model.py`, which re-reads the
CSV it has just written and asserts each condition.

---

## 7. What changed since the 2026-08-25 prior, and why

1. **The epidemic turned.** The week ending 2026-08-30 came in at **516** against the prior run's
   projected 585, the second consecutive decline (640 → 563 → 516). The fitted weekly growth ratio
   fell through 1 for the first time, to **0.988**; the damping exponent is **held at 0.55** (it now
   changes the answer by 1.3%). Four-week exposure **2 484 → 2 031 (−18.3%)**. Every hazard falls
   proportionally, and this outweighs items 2–6 for every neighbour except CAR.
2. **Kasindi is now producing validated suspected cases, not just an inference.** The Foner Kasindi
   point of control and the Kasindi point of entry (Mutwanga health zone) generated validated,
   referred alerts on **08-26, 08-27, 08-28 and 08-30** — four of the week's eight reporting days.
   This converts last week's largest and least-supported move (a 30% coefficient rise on a single
   post-mortem confirmation) into a corroborated one. Uganda's North Kivu coefficient **+5%**.
3. **Aru reconfirmed on 2026-08-28**, its first case since 08-09, reopening the third of Africa CDC's
   named Uganda-facing Ituri zones and the Ariwara–Aru corridor toward Eastern Equatoria. Uganda's
   Ituri coefficient **+6%**, South Sudan's **+9%**. Tchomia confirmed 08-23/27/29.
4. **Haut-Uélé rebounded and its border filter collapsed.** Share 6.0% → **7.95%**, cumulative +28%
   in eight days, PoE reporting completeness down to **36% (4 of 11) on 08-30** with six points of
   control silent and the **Doko point of entry closed at weekends**. South Sudan's Haut-Uélé
   coefficient **+8.6%** — reversing last week's cut. Held back only because every confirmation
   remains in the interior Wamba–Pawa–Isiro belt and the affected-zone count is frozen at 6/13 for
   25 days.
5. **Bas Uélé acquired a third affected health zone (Ganga, 08-24, a living case) and a fourth case
   (Ganga, 08-30, a post-mortem community death).** Four cases, three zones, no stated route for any
   of them, no provincial laboratory. The multiplier is cut **3.0 → 2.6** (more of the hidden chain is
   now visible, and detection is improving: Koteli's points of control are live, PK15 Bale swabbed a
   body, ERVEBO reached Buta, IPC inputs reached Bili/Titule/Bondo) while the provincial share is
   raised **0.0035 → 0.0055–0.0070**. **CAR is the only neighbour whose probability rises**
   (0.05 → 0.06) and it consolidates third place.
6. **Tshopo reactivated** — Makiso-Kisangani 08-26 and 08-27, Bafwasende 08-27 after 22 days —
   lifting its share ×4.3. Republic of the Congo's Tshopo coefficient **+3%**, CAR's **+3.5%**.
7. **North Kivu plateaued and its two new zones are at the wrong end for Rwanda.** Biena and
   Manguredjipa (both 08-26) are western/northern; Lubero is at 28 days and Goma's episode at 97.
   Rwanda's and Burundi's North Kivu coefficients **cut a further 3%**; Rwanda falls from 0.046 to
   0.036 and now sits clearly below CAR.
8. **South Kivu reached 93 days but went reporting-dark.** No alert data at all for 08-26, 08-28 and
   08-30. The cluster term is therefore cut only [1.0, 0.3, 0.1, 0.05] → **[0.80, 0.25, 0.10, 0.05]**
   rather than to zero.
9. **The first Ebola vaccination of this outbreak began** — 16 520 Gavi-financed ERVEBO doses landed
   at N'djili on 08-21; 20 frontline workers vaccinated at Buta on 08-26; 122 at Makiso-Kisangani on
   08-27. Because WHO's guidance still says ERVEBO **should not** be used programmatically for BDBV,
   this is **not** allowed to reduce any `q_i`; it enters only through the Bas Uélé multiplier cut.
10. **The first positive laboratory result from the point-of-entry network** — a body intercepted at
    the Base Yedi point of control (Komanda) on 08-25 whose swab was positive. Recorded as evidence
    that infectious material moves through the crossings; it does not change a coefficient.
11. **No `q_i` changes**, because WHO published no new situation report this week and its list of
    eight countries with a completed repeat readiness assessment is unchanged.
12. **Anchor reconciliation was needed again** (§2): the CSV's 08-21, 08-23, 08-27, 08-29 and 08-30
    rows are column-shifted grid-fallback artefacts and are replaced by INSP N°099–N°108's own
    figures. The anchor now falls exactly on a reporting week-ending, removing the partial-bucket
    term the four previous runs carried.
13. **Method unchanged otherwise** — same hazard structure, same `g_k`, same floor, same aggregation,
    same damping exponent. Continuity is deliberate: the revisions above are driven by data, not by
    re-specification.

---

## 8. Leading indicators to watch

1. **Whether the Kasindi alert cluster converts into a confirmed case — on either side.** A second
   confirmed case in **Mutwanga**, a case in **Kasindi-Lubiriha** itself, or a Ugandan alert from
   **Kasese/Bwera** is now the single most informative event in the forecast. Uganda's **mobile
   laboratory at Bwera** faces Kasindi across the border and is where a re-introduction on this axis
   would first be confirmed. Conversely, if Foner Kasindi's validated alerts keep being investigated
   and closed for another three weeks, that is genuine evidence the filter is working and Uganda's
   North Kivu coefficient should come back down.
2. **A confirmed case in Haut-Uélé's border belt — Aba, Faradje, Dungu, Watsa or Niangara** — remains
   the single most informative event for South Sudan and would justify roughly doubling its hazard
   within a week. Watch also whether **Doko** (the weekend-closed point of entry) gets full-time
   staffing and whether the province's PoE reporting completeness recovers off 36%.
3. **A fifth Bas Uélé case, especially on the Aketi–Bondo–Bili–Monga axis toward the CAR frontier.**
   Ganga turned a pattern into a trend; a case in the frontier belt where IPC inputs have just been
   delivered would move CAR up materially and lift the Republic of the Congo. Conversely three quiet
   weeks in Bas Uélé would reverse most of CAR's increment and the multiplier with it.
4. **Whether Aru and Tchomia keep confirming, and whether Ariwara, Aungba or Mahagi come back.**
   Ariwara is at 13 days, Aungba at 10, Mahagi at 34. If Mahagi reaches 42 days while Ariwara and
   Aungba also stay quiet, the Ituri channel to both Uganda and South Sudan should be cut hard;
   renewed confirmation in Mahagi would reverse this run's caution.
5. **Whether Uganda relaxes its border measures now that its outbreak is over.** Reopening official
   crossings would restore the medical-referral and trucking pathways that produced all 15 of its
   importations — the single largest upside risk in this forecast. The repo's last direct confirmation
   of the closure is **2026-07-19**; WHO's 2026-08-16 statement that measures remain "reinforced" is
   suggestive but not specific, and it is now 15 days old.
6. **North Kivu's direction of travel.** A confirmed case south of Lubero (Kirumba, Kayna,
   Kanyabayonga) or in Goma, Nyiragongo or Karisimbi would be a step change for Rwanda and would
   invalidate two consecutive cuts to its North Kivu coefficient. North Kivu's case fatality (67.7%)
   falling back toward Ituri's (45.3%) would be the reassuring counterpart, indicating detection is
   catching up.
7. **Any positive result from South Kivu's Miti-Murhesa/Katana pipeline**, or a confirmed case in
   Bukavu, Uvira, Kadutu or Ibanda, would raise Rwanda and Burundi by a large factor. Equally
   important: whether South Kivu **resumes transmitting alert data at all** — three blank days out of
   eight is why its residual term was not cut to zero at 93 days.
8. **DRC weekly incidence and PoE integrity.** A third consecutive week below ~520 confirmed cases
   would cut every hazard proportionally and would let the fitted ratio be taken at face value;
   >600/week would show the last fortnight to have been a plateau, not a decline. Watch Ituri's
   1-of-11 strategic sites, whether **Avakubi** reopens, whether the Haut-Uélé strike genuinely ended
   (INSP stopped attributing outages to it on 08-27 without the points reopening), and the fraction of
   intercepted bodies actually swabbed (33% on 08-25, 0% on 08-26, 100% on 08-28).
9. **Kisangani and the river.** A confirmed case downstream of Kisangani (Basoko, Bumba, Lisala,
   Mbandaka) would move the Republic of the Congo sharply and would also lift Angola. Tshopo has just
   reactivated after ten quiet days, so this channel is live again.
10. **The ERVEBO compassionate campaign's extension.** North Kivu's campaign is "in preparation"
    (08-19). If it reaches the Beni–Butembo–Kasindi belt, that is a genuine downward driver for
    Uganda — but only if evidence of cross-protection emerges, since WHO currently says there is none.
11. **A new WHO external situation report.** The framing here rests on 2026-08-16 while three health
    zones have since become affected. A refreshed WHO risk statement — particularly whether CAR stays
    in the "particularly high risk" trio and whether the Republic of the Congo joins it — is the
    single largest piece of missing evidence.
12. **Operationalisation of the Bangui framework (14–15 Aug).** Actual joint screening on the
    Bas Uélé–CAR and Haut-Uélé–South Sudan frontiers would be a genuine downward driver for CAR and
    South Sudan within a month.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named in-repo
  evidence (which health zones are active and when they last confirmed, provincial daily splits,
  WHO's named corridors, WHO/Africa CDC priority tiers, PoE activation, alert *locations* and
  handling, traveller volumes) and by web-sourced *structural* facts (WHO's three-driver framework
  for the neighbour class; the DTM mobility network is sparse and highly unequal; neighbours carry
  ~85% of continental importation risk), but the repository contains **no quantitative bilateral
  cross-border flow data**. This is the largest single source of error, and the weights and the
  overall scale are only jointly identified by the two Uganda calibration brackets.
* **The falsification margin is narrowing.** P(observe zero) is now 0.431 for Uganda and 0.406 for
  the other nine — both down from ~0.5 last week. Ten quiet weeks is not yet inconsistent with these
  parameters, but two more would be, and at that point the honest response is a level cut to the
  whole coefficient matrix rather than another round of corridor-by-corridor adjustment.
* **The decline may not be real.** Two declining weeks is thin evidence, the 08-30 value is a Sunday
  (Sundays run low: 76 on 08-16, 59 on 08-30), and geographic expansion has *not* stopped — three new
  health zones inside the window. If incidence is in fact flat at ~75/day rather than falling, every
  probability here is ~8% too low.
* **The Kasindi inference is still one degree removed.** The repo places Kasindi-Lubiriha in Mutwanga
  health zone and now shows repeated validated alerts at the Foner Kasindi point of control and the
  Kasindi point of entry — but it does **not** say that any of those validated alerts was
  laboratory-confirmed, nor that the 08-21 Mutwanga case was at the crossing. Validated alerts that
  are subsequently negative are evidence of a *working* filter as much as of pressure on it. If none
  of them confirms, Uganda's 0.29 is too high by roughly a tenth.
* **The Bas Uélé multiplier (m = 2.6) remains weakly supported.** Four cases, no route for any. If
  Buta, Viadana and Ganga are unconnected strays that were promptly contained, CAR's 0.06 is too high
  by roughly a third; if the province is genuinely seeded, it is too low by more. Note also that the
  in-repo evidence for the Bondo/Bili/Monga frontier belt is *preparedness activity*, not cases — I
  use it as a statement of the response's own risk judgment, not as evidence of transmission there.
* **South Sudan's Haut-Uélé coefficient now rests on a filter failure rather than on case geography.**
  Every Haut-Uélé confirmation is still interior; I have raised the coefficient on the strength of the
  36% reporting completeness, the six silent points of control and the weekend-closed Doko crossing.
  If the province's PoE network recovers without a border-belt case, that increase should be reversed.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese medical
  referral into Kampala plus the trucking route) may be *sui generis*. The forecast is bracketed
  between the early rate (1.44 × 10⁻² per source case) and the post-closure rule-of-three ceiling
  (≤ 5.94 × 10⁻⁴), a factor of ~24; I sit near the lower bracket for Uganda and well below it for
  everyone else, but the choice within that range moves Uganda's +4 value between roughly 0.07 and
  0.85.
* **Uganda's own number is regime-dependent.** 0.29 blends a "corridor tight" regime (screening,
  PLFs, mobile border laboratories at Bwera and Arua, ten weeks of zeros, the Kasenyi ETC open) with a
  "corridor leaky" regime (the May–June pattern). If Uganda stands down its response after the
  end-of-outbreak declaration, the leaky regime dominates and 0.29 is too low; if the measures
  persist, it is too high.
* **My ordering disagrees with both published continental models, in opposite directions.** Fanelli
  et al. rank Rwanda, Kenya, Tanzania and Zambia *above* CAR; Epistorm's snippet puts **Rwanda,
  Tanzania and Kenya** highest by relative risk (~54% of the continental total). Both carry air
  travel, which favours the aviation-connected neighbours; mine is dominated by land corridors
  adjacent to active transmission, which is why CAR sits third and Kenya fifth. The recalibrated
  stochastic study reported in search snippets also puts Rwanda at ~8% of South Sudan's whole-outbreak
  importation probability against my 32% at four weeks. Flagged, not adjusted, because I cannot read
  either method in full.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. WHO's own rapid risk assessment names insufficient laboratory capacity
  and limited BVD experience as a driver for the neighbour class; low-capacity neighbours (CAR, South
  Sudan) therefore have a lower probability of the *observed* event but a higher probability of an
  *undetected* importation seeding transmission. I capture this by raising `q_i`, but crudely — and it
  means the `imported_case` column systematically understates true importation for exactly the
  countries where a missed importation would be worst.
* **Confirmed cases understate true prevalence.** North Kivu's 67.7% case fatality, the dominance of
  community deaths in its daily confirmations, the bodies that could not be swabbed at Zunguluka,
  Mangina and Magambe, an impassable cemetery road at Bundji for five straight days, Haut-Uélé's
  57.4% contact follow-up and Tshopo's 44% all imply real infectious prevalence well above the
  confirmed count, so every hazard is biased low if the ascertainment fraction holds. Against this,
  the 2026-07-22 harmonisation and the 08-19 retrospective addition show the series can also jump for
  purely administrative reasons.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin empirical
  base: one seeding event in 15 importations (Uganda 2026), zero in four (Uganda 2019), two of three
  (West Africa 2014). The `local_transmission` column therefore carries wide uncertainty and most of
  it sits on the 0.01 reporting floor. There is still **no licensed BDBV vaccine** with which a
  neighbour could ring-vaccinate around a seeded chain, and the ERVEBO doses now in DRC carry no
  established cross-protection against Bundibugyo virus.
* **`ANY_NEIGHBOUR` independence** is an approximation; a DRC surge correlates all ten hazards, so the
  true aggregate distribution is more dispersed than the product implies — most importantly between
  Uganda and South Sudan, which share the Aru/Ariwara channel.
* **One web-sourced exportation event is not in the repo and is not used.** WHO's rapid risk
  assessment v3 (06 June 2026) records a case in a Congolese national who travelled DRC → Uganda →
  United Arab Emirates → Uganda, with no secondary cases identified. `spread_summary.json` carries
  only Uganda, France and Germany as non-DRC country records. Per the data-discipline rule the repo
  is authoritative and no number here reflects that event; it is noted because it would, if
  corroborated, be a third realized long-range exportation and would argue for raising Kenya.
* **Non-epidemiological shocks are not modelled:** armed-group escalation in Ituri/North Kivu
  (Wazalendo had to be sensitised to secure three North Kivu points of control on 08-29; Avakubi has
  been closed for security since 08-26), further escalation of the providers' strike, funding
  interruption, or a mass-displacement event across any frontier would each invalidate the corridor
  coefficients within days.
