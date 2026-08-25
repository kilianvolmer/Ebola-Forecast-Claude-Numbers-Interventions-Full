# Cross-border BDBV spillover-risk forecast — 2026-08-25

**Forecast date:** 2026-08-25 (Tuesday)
**Source (affected) country:** **DRC only.** The task framing named "DRC + Uganda", but the
repository is unambiguous that Uganda's Ministry of Health **declared its outbreak over on
2026-07-28**; `spread_summary.json` still carries Uganda with status `ended` and
`last_confirmed_case_date` 2026-06-21, and WHO's external situation report of **2026-08-16** — the
newest WHO report in the repo — records **31 consecutive days without a new confirmed case** since
the last patient was discharged on 2026-07-16, all contacts closed out. Per the standing
instruction to adjust the set if the affected set changes, Uganda stays out of the source set and
remains a **forecast target** at risk of *re*-introduction (§2). This matches the 2026-08-04,
2026-08-11 and 2026-08-18 runs.
**Anchor:** **2026-08-22 — 5 514 cumulative laboratory-confirmed cases and 2 642 confirmed deaths
in DR Congo** (INSP situation report N°0100 for the **reporting day of 22 August 2026**;
`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`). See §2 for the reconciliation: the row labelled
2026-08-22 in `data/processed/DRC_numerical_data_daily.csv` is defective and INSP's own figures are
used instead.
**Horizons:** weekly WHO AFRO / INSP reporting week-endings, **Sunday** — verified: every
`AfroWHO` data-as-of date in `data/context-summaries/context_summary.json` from 2026-05-24 to
2026-08-16 is a Sunday. +1 = 2026-08-30 (8 d from anchor), +2 = 2026-09-06 (15 d),
+3 = 2026-09-13 (22 d), +4 = 2026-09-20 (29 d). Probabilities are **cumulative**.
**Output:** `forecasts/spread/2026-08-25_full.csv` (88 rows = 10 neighbours × 2 events × 4
horizons + 8 `ANY_NEIGHBOUR` rows).
**Model script:** `forecasts/spread/2026-08-25_spillover_model.py` — reproduces the CSV and prints
every diagnostic quoted below, including the falsification checks and the full self-check.
**Prior runs:** `forecasts/spread/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`,
`2026-08-18_full.csv` and their reasoning files — used as priors and compared against throughout;
§7 lists every place my view changed and why, §0 records how the priors are tracking.

---

## 0. How the prior forecasts are tracking

| prior run | horizon | horizon date | forecast | outcome at this anchor |
|---|---|---|---|---|
| 2026-07-28 | +1 … +4 | 08-02 / 08-09 / 08-16 / 08-23 | `ANY_NEIGHBOUR` imported 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +3 | 08-09 / 08-16 / 08-23 | `ANY_NEIGHBOUR` imported 0.16 / 0.29 / 0.41; Uganda 0.09 / 0.17 / 0.25 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 / +2 | 08-16 / 08-23 | `ANY_NEIGHBOUR` imported 0.20 / 0.34; Uganda 0.12 / 0.20 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 | 2026-08-23 | `ANY_NEIGHBOUR` imported 0.19; Uganda 0.11 | **no importation anywhere** ✔ |

The 2026-07-28 run's four-horizon window has now closed out in full with the event not observed, as
have all of the 2026-08-04 run's horizons through +3 and the 2026-08-11 run's through +2.

Not a single laboratory-confirmed BDBV case has been detected in **any** neighbouring country. A
scan of all four summary files (`context`, `spread`, `npi`, `pharma`) for every neighbour name
returns no importation, no suspected case and no alert in any of them; the only non-DRC country
records in `spread_summary.json` remain **France** (2026-06-24, `ended`) and **Germany** (medevac,
`active`), neither a land neighbour. The low-probability side of the forecast has now been correct
five times running — expected behaviour for a rare event, individually weak evidence, but it
accumulates, and §3(d) carries it as an explicit falsification constraint.

**Where the prior run's source-pressure projection missed.** It projected **696** confirmed cases
for the week ending 2026-08-23; six of that week's seven days are observed at the anchor
(5 514 − 5 021 = **493**) and the seventh imputed at the six-day mean, giving **≈ 575** — a
**+21% over-projection**. It also imputed the week ending 2026-08-16 at 658 against a realized
**640** (+2.8%). The damping exponent is therefore brought back down from 0.70 to **0.55** (§3(a)),
and the underlying fitted growth ratio has itself collapsed from 1.083 to **1.032**.

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases; weekly incidence; growth fit; anchor | 2026-08-22 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP series (INRB-UMIE/BDBV2026-Data, clean through 2026-08-20 = 5 375) and the `insp_fallback` record that documents the defective 2026-08-22 row (`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`) | 2026-08-22 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened | dashboard as of 2026-07-28 (still the newest; metadata records "Updated 28 days ago") |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case 2026-06-21; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, Uganda `ended`); **Viadana (Bas Uélé) and Mutwanga (North Kivu) newly affected**; **Ariwara reactivated**; 57 affected health zones with per-zone last-confirmed-case dates; INSP daily provincial and health-zone splits; realized exportation pathways (Uganda, France, Germany) | INSP 2026-08-22 (published 08-23) / AfricaCDC 2026-08-16 / WHO 2026-08-16 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels and the **new CAR risk record**; WHO/Africa CDC preparedness tiering and the eight repeat readiness assessments; named cross-border corridors; traveller volumes at points of entry; the Bangui cross-border meeting; **Kasindi-Lubiriha sits in Mutwanga health zone** | INSP 2026-08-22 / AfricaCDC 2026-08-16 / WHO 2026-08-16 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation, alerts and body interceptions by province; **the continuing providers' strike**; Ituri's 1-of-11 strategic points; North Kivu screening refusals; Uganda PoE measures, border closure and travel restrictions | INSP 2026-08-22 (published 08-23) / WHO 2026-08-16 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** — Phase I only (Oxford ChAdOx1 BDBV, first participant 2026-07-24; Moderna mRNA-1469 in Canada from 2026-08-04); WHO: ERVEBO **should not** be used programmatically for BDBV; Nairobi remains a WHO logistics hub | WHO 2026-08-16 / INSP 2026-08-23 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-08-25 | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26), 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-08-25 | branching-process framework for P(onward transmission \| introduction); introduction-specific reproduction numbers (**travellers R = 2.9**, **medevac R = 0.05**, **locally acquired under control Rc = 0.3**) |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | 2026-08-25 | **method**: Poisson "≥1 importation" formulation on a per-traveller rate — ~1 importation per **23 000** travellers (90% UI 13 000–54 000) leaving the North Kivu/Ituri region; worked example P = 0.45% (90% UI 0.20–0.85%) for 100 travellers over a fortnight. Used only as an order-of-magnitude sanity bound (§3(d)) |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | 2026-08-25 | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural findings that **neighbours account for ~85% of estimated continental risk**, that the elevated-risk set is South Sudan, Rwanda, Kenya, Tanzania, Zambia, Ethiopia, Burundi, Angola, South Africa, CAR and Nigeria, and that the **three largest readiness gaps are South Sudan, Burundi and CAR** |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-08-25 | historical spillover precedent: **Nigeria 2014** (imported traveller → 20 cases / 8 deaths, onward transmission), **Mali 2014** (8 cases / 6 deaths), **Senegal 2014** (1 case, no secondary cases); **Kivu 2018–2020** (3 470 cases) → **4 imported cases into Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, n = 131; DRC 2012, n = 62) exported nothing |
| Network-based modelling of BDBV importation into Uganda using IOM DTM flow data (medRxiv preprint) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | 2026-08-18 (carried) | structural prior on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

**External cross-check, not used to set any number.** The recalibrated stochastic modelling study of
this outbreak (*Lancet Infect Dis* 2026,
https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext), its
accompanying commentary
(https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00352-X/fulltext), the SSRN
preprint and the Epistorm international-dissemination report
(https://epistorm.github.io/EBV2026/report_03_international.html) were all re-attempted this run
and remain inaccessible (403 / image-only). Search snippets report **whole-outbreak** importation
probabilities from an earlier calibration ordered Uganda 94.2% ≫ South Sudan 69.3% > Rwanda 8.6% >
Burundi 2.0%, and from the recalibration South Sudan 37.5% ≫ Rwanda 3.0% > Burundi 0.4%. My
**ordering** agrees (Uganda ≫ South Sudan ≫ Rwanda ≈ CAR > Burundi); their Rwanda/South Sudan ratio
(0.08) is well below mine (0.39) — flagged in §9. **No number of mine is taken from them.**

---

## 2. Frame

### The source set: Uganda is not a source

`spread_summary.json` records **Uganda's status as `ended`**, `first_case_date` 2026-05-15,
`last_confirmed_case_date` 2026-06-21. WHO's report of **2026-08-16** states that Uganda had
recorded **31 consecutive days without a new confirmed case** since the discharge of its last
patient on 2026-07-16 and that all identified contacts had completed follow-up with no further
cases detected. Africa CDC's executive briefs retain Uganda's 20 confirmed cases / 2 deaths / 18
recoveries **only as historical cumulative totals for continental reporting**.

`spread_summary.json` records **DRC as `active`**, and at this anchor as **six** affected provinces —
Ituri 28/36, North Kivu **13/34**, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34 and Bas Uélé **2/11**
— **57 of 151 health zones (37.7%)** and 246 of 3 104 health areas (INSP N°0100, 2026-08-22).

**Therefore `source_countries` = `DRC`** (single value, no `;`), and Uganda is a forecast target.
Any confirmed case in Uganda now constitutes a **re-introduction**.

### Anchor, and the reconciliation it needed

The row labelled 2026-08-22 in `data/processed/DRC_numerical_data_daily.csv` reads
`national_cumulative_confirmed_cases = 2642`, which is **lower than the 5 375 recorded two days
earlier** and is in fact the confirmed-*deaths* figure. The metadata explains why: that row is an
`insp_fallback` scraped from the INSP post grid
(`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`) and it picked up the wrong cells; the
GitHub-sourced per-indicator series that feeds the file cleanly ends at **2026-08-20 = 5 375**. The
2026-08-21 row is defective in the same way (5 458 written into the recovered-cases column, 2 606
into the confirmed-cases column).

INSP's own text, quoted verbatim in `spread_summary.json`, gives **5 458 confirmed cases / 2 606
confirmed deaths** for reporting day 2026-08-21 (N°099) and **5 514 / 2 642** for reporting day
2026-08-22 (N°0100), the latter including one case added to Haut-Uélé's cumulative through data
correction and not counted among the day's 55 new confirmations. Per the standing rule — **when
sources disagree on a matching date, trust the more authoritative one and reconcile on matching
dates** — the series is reconciled to INSP for those two days. The clean GitHub series and the INSP
text agree exactly at 2026-08-20 (5 375 / 2 557), which is what makes the reconciliation safe. The
**2026-08-06 row** (daily-new values 5 / 53 / 3 misparsed into cumulative columns) is dropped as
before; after these three repairs the confirmed-case series is monotone throughout.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment below is
evidence-based or explicitly labelled a structural prior.*

**On Uganda.** The task's neighbour list omits Uganda because it lists Uganda as an affected source
country. Since the repository puts Uganda's outbreak in the past, Uganda moves out of the source set
and into the neighbour set, exactly as in the three previous runs. It is the single highest-risk
neighbour.

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour, for the same reasons as the previous three runs: dropping a country
between runs breaks comparability with four prior CSVs, and its exposure is real and
repo-documented (Nairobi is one of WHO's four active logistics hubs for this response, restated
2026-08-16; WHO assessed Kenya's designated isolation units and finalised SOPs *specifically for an
importation event* on 2026-07-12; Kenya is among the eight countries with a completed repeat
readiness assessment). Its probabilities sit in the lower half of the differentiated group precisely
because it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24, an ALIMA intensive-care physician who had worked
  five weeks in Bunia; recovered, no secondary transmission) and **Germany** (medevac of a US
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
term — the same structure as the 2026-08-04, 08-11 and 08-18 runs, so the runs are directly
comparable. Script: `forecasts/spread/2026-08-25_spillover_model.py`.

### (a) Source pressure

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in the repaired series:

| week ending | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 |
|---|---|---|---|---|---|---|---|---|
| new confirmed | 350* | 339 | 460 | 839 | 540 | 579 | **640** | **≈ 575** |
| adjusted for fit | | | 460 | **535.5** | 540 | 579 | 640 | 575.2 |

\* the 07-05 Sunday value is a two-week block in the raw file (576 over 06-22→07-05) and is split as
in previous runs; it is outside the fitting window and does not enter the projection.

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in one day, footnoted by INSP as not reflecting 24-hour
notifications only); that day is replaced by the median of the week's other six days, giving 535.5 —
the same adjustment as the three previous runs, kept for comparability. The week ending 2026-08-23
is incomplete at the anchor: **493** confirmations are observed over its first six days
(5 514 − 5 021) and the seventh is imputed at the six-day mean (82.2), giving **575.2**.

**The epidemic has stopped accelerating.** Weekly ratios over the last four weeks are
540/535.5 = 1.008, 579/540 = 1.072, 640/579 = 1.105 and **575/640 = 0.899**. A log-linear fit to the
five adjusted weeks 2026-07-26 → 2026-08-23 gives a weekly growth ratio of **1.0318** (against
1.0826 last week), damped by an exponent of **0.55** → **1.0174**.

*The damping exponent is cut 0.70 → 0.55* (**structural prior**) because 0.70 over-projected the
realized week by 21% (§0). The choice matters much less than it did: at a fitted ratio of 1.032 the
exponent moves the weekly growth only between 1.016 and 1.022. Corroborating evidence for a plateau
rather than a downturn: daily confirmations have run 76 / 84 / 103 / 81 / 85 / 83 / 55 over the
window, the last value coinciding with a collapse in samples analysed in Ituri (173 on 08-22 against
389 on 08-21) at a *higher* positivity (20.2% vs 15.9%), i.e. a testing-volume artefact rather than
a clean decline; and geographic expansion continued — a **57th health zone** (Mutwanga, N°099) and a
**56th** (Viadana, N°096) became affected inside the window.

Projection: **585, 595, 606, 616** confirmed cases in weeks +1…+4. The single day between the anchor
and the +1 reporting week (2026-08-23, ≈ 82 cases) is added as a partial bucket feeding the +1
hazard, since it is already spent. **Total four-week exposure = 2 484 confirmed cases** (against
3 124 in the prior run, **−20.5%**). This is the dominant downward force in the run and it is why
several neighbours fall despite corridor evidence that got worse.

### (b) Province split of the source pressure

Realized daily provincial splits of new confirmations over the seven reporting days
2026-08-16 … 2026-08-22 (INSP N°094–N°0100, quoted verbatim in `spread_summary.json`; Africa CDC
ESB No. 91 corroborates 2026-08-16):

| reporting day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | total |
|---|---|---|---|---|---|---|
| 2026-08-16 | 63 | 11 | 1 | 1 | 0 | 76 |
| 2026-08-17 | 52 | 26 | 6 | 0 | 0 | 84 |
| 2026-08-18 | 82 | 12 | 8 | 0 | **1** | 103 |
| 2026-08-19 | 56 | 18 | 7 | 0 | 0 | 81 |
| 2026-08-20 | 63 | 17 | 5 | 0 | 0 | 85 |
| 2026-08-21 | 62 | 18 | 3 | 0 | 0 | 83 |
| 2026-08-22 | 35 | 16 | 4 | 0 | 0 | 55 |
| **total** | **413 (72.8%)** | **118 (20.8%)** | **34 (6.0%)** | **1 (0.18%)** | **1 (0.18%)** | **567** |

Against the previous two windows (2026-08-04…07: Ituri 78.5%, NK 12.8%, HU 8.1%; 2026-08-08…15:
Ituri 75.7%, NK 17.1%, HU 6.6%): **North Kivu has now taken share in three successive windows**
(12.8% → 17.1% → 20.8%) while Ituri has given it up (78.5% → 75.7% → 72.8%). Haut-Uélé is easing
(8.1% → 6.6% → 6.0%) and its daily counts are falling (8, 7, 5, 3, 4).

Shares used, continuing North Kivu's rise mildly (**structural prior**), with small non-zero floors
for Tshopo (last confirmed 2026-08-16; WHO flags the Kisangani hub) and Bas Uélé (second zone
2026-08-18):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.725 | 0.720 | 0.716 | 0.712 |
| North Kivu | 0.210 | 0.214 | 0.218 | 0.222 |
| Haut-Uélé | 0.058 | 0.058 | 0.058 | 0.058 |
| Tshopo | 0.0035 | 0.0035 | 0.0035 | 0.0035 |
| Bas Uélé | 0.0035 | 0.0035 | 0.0035 | 0.0035 |
| South Kivu | 0 | 0 | 0 | 0 |

### (c) Two off-share exposure terms

**South Kivu — all but closed.** The province has recorded **no confirmed case since 2026-05-29**
(85 days at the anchor), reports no active contact, and the samples analysed at Miti-Murhesa on
2026-08-21 and 2026-08-22 were **all negative**. The cluster term is cut from [2, 0.5, 0.2, 0.1] to
**C = [1.0, 0.3, 0.1, 0.05]** confirmed-case-equivalents. The magnitude is a **structural prior**;
the closure and the negative sample record are in-repo facts. This is why Burundi and Rwanda do not
rise on their Kivu channels.

**Bas Uélé — the undetected-chain multiplier is cut, the share is raised.** INSP N°090 (reporting
day **2026-08-12**) declared the province affected on the Buta index — a community death confirmed
by post-mortem swab, estimated onset 2026-08-01, route unknown. INSP N°096 (reporting day
**2026-08-18**) then records the province's **second confirmed case, in the newly affected health
zone of Viadana** — a **living** case, 1 positive result among the 2 samples analysed in the
province that day, and the only newly affected health zone in the country on that reporting day. Neither confirmation has a stated route. The province still
has **no confirmatory laboratory of its own** (its samples go to the Rad-One site / Tshopo) and its
readiness is being built from a low base. Because the second zone makes part of the previously
*hypothesised* hidden transmission **visible**, the multiplier is cut **m = 4.0 → 3.0** while the
provincial share is raised **0.002 → 0.0035**; the product rises 0.008 → 0.0105 (**+31%**). Both are
**structural priors**.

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
| **Uganda** | **0.1620** | **0.2050** | 0.0170 | 0.0064 | 0.0020 | 0.0159 |
| **South Sudan** | **0.0560** | 0.0033 | **0.1750** | 0.0065 | 0.0150 | 0 |
| **Rwanda** | 0.0079 | **0.0620** | 0 | 0.0026 | 0 | 0.0922 |
| **CAR** | 0.0084 | 0 | **0.0900** | **0.0850** | **1.0000** | 0 |
| **Kenya** | 0.0130 | **0.0105** | 0.0040 | 0.0033 | 0.0010 | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | 0.0140 | **0.1650** | **0.1800** | 0.0065 |
| **Burundi** | 0.0045 | **0.0195** | 0 | 0.0045 | 0 | 0.1356 |
| **Tanzania** | 0.0038 | 0.0095 | 0 | 0.0040 | 0 | 0.0504 |
| **Zambia** | 0.0037 | 0.0072 | 0 | 0.0037 | 0 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | **0.0025** | 0.0041 |

Prior-run values for the changed cells: Uganda Ituri 0.1540 / North Kivu 0.1580; South Sudan Ituri
0.0500 / Haut-Uélé 0.1850; Rwanda North Kivu 0.0640; CAR Haut-Uélé 0.0800 / Tshopo 0.0900 /
Bas Uélé 0.7000; Kenya North Kivu 0.0100; RoC Tshopo 0.1700 / Bas Uélé 0.1500; Burundi North Kivu
0.0200; Angola Bas Uélé 0.0020.

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  **1 040** confirmed cases between Uganda's first case (2026-05-15) and its last (2026-06-21) —
  **1.44 × 10⁻²** importations per DRC confirmed case, reflecting an exceptional pathway (routine
  Congolese medical referral from Ituri into Hoima/Kampala plus the DRC–Uganda trucking route)
  *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **4 466** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 6.7 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 7.7 × 10⁻⁴).

Uganda's coefficients imply an expectation of **0.724** importations over that post-closure window,
**P(observe zero) = 0.485** — the model is not falsified by the zero, though it sits closer to the
edge than last week (0.556).

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate with a Jeffreys Gamma(0.5, N) posterior after 0 events in 4 466 source cases, the
predictive probability of ≥1 importation over the next 2 484 source cases is
1 − (4466/6950)^0.5 = **0.198**; with a flat Gamma(1, N) prior it is **0.357**. My province-resolved
value for Uganda at +4 (**0.331**) sits inside that bracket, in its upper half — which is where the
corridor evidence this week (§4) argues it belongs.

**Zero-history constraint.** Nine neighbours other than Uganda × 5 514 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.640**, i.e. **P(observing zero) = 0.527** — consistent with the record, so the
parameters are not falsified by it. Per-neighbour historical expectations (printed by the script):
South Sudan 0.291, Rwanda 0.081, Kenya 0.068, CAR 0.058, Rep. of the Congo 0.040, Burundi 0.035,
Tanzania 0.024, Zambia 0.022, Angola 0.022.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3 470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ imported cases per source case
into the single most-connected neighbour and effectively zero elsewhere. My forward coefficients sit
in the same order of magnitude for Uganda and well below it for everyone else, which is appropriate
given that this outbreak's epicentre sits on the Uganda frontier. The two prior BDBV outbreaks
(Uganda 2007 n = 131; DRC 2012 n = 62) exported nothing at all, which is why the base rates here are
low in absolute terms.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers leaving
the North Kivu/Ituri outbreak region. DRC's monitored points recorded **313 381 movements on
2026-08-19, 303 830 on 2026-08-20, 318 703 on 2026-08-21 and 246 466 on 2026-08-22**; naively
applying ECDC's rate would predict several importations per day, which is absurd — precisely because
DRC's PoE counts are dominated by short-range circulation *inside* the affected provinces, not by
people leaving the outbreak region and crossing an international frontier. ECDC is used only as a
reminder that per-traveller rates cannot be read off PoE volumes; the in-repo Uganda calibration
remains the anchor.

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
  Assigned: **CAR 0.36**, South Sudan 0.32, **Rep. of the Congo 0.29**, Burundi 0.27,
  Tanzania/Angola 0.26, Zambia 0.25, Rwanda/Kenya 0.17, Uganda 0.14 — higher where first-case
  detection would be later. **These are structural priors.** The two changes this run are **CAR
  0.38 → 0.36** and **Rep. of the Congo 0.30 → 0.29**: WHO (2026-08-16) reports that both have now
  completed a **repeat readiness assessment** — the list grew from six to eight countries (Angola,
  CAR, South Sudan, Tanzania, Kenya, Rep. of the Congo, Rwanda, Zambia). **Burundi remains the only
  neighbour with no repeat assessment recorded anywhere in the repo**, which is why its q stays at
  0.27 while CAR's falls.
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
  ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
  generation inside the window; the non-zero value at +1 allows for an importation that already
  occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design.
* **No vaccine damping.** `pharma_summary.json` (WHO, 2026-08-16) records **no licensed Bundibugyo
  vaccine**: Oxford's Phase I ChAdOx1 BDBV trial vaccinated its first participant on 2026-07-24 and
  Moderna's mRNA-1469 Phase I began in Canada on 2026-08-04; ~620 000 doses are stockpiled at the
  Serum Institute of India but only 4 000 investigational doses have been released for clinical
  evaluation, and WHO states explicitly that **licensed ERVEBO should not be used programmatically
  for BDBV**. Neighbours therefore have no ring-vaccination tool with which to interrupt a seeded
  chain, so `q_i` is not reduced below the branching-process range.

### (f) Reporting floor

Probabilities are floored at 0.01 so that no cell reports 0.00 for a genuinely non-zero rare event.
Most `local_transmission` cells and the three lowest `imported_case` rows sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored values
would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true ~0.006 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
reported per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies. The correlation matters most between **Uganda and South Sudan** (both fed
by northern Ituri and the Ariwara/Aru axis) and between **Rwanda and Burundi** (both fed by the Kivu
axis).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO overall risk levels** (`context_summary.json`, WHO **2026-08-16**, the newest WHO external
  situation report in the repo): the risk of further geographic spread **within** DRC remains **very
  high** and the risk of **cross-border spread remains elevated**; the detection of a case in **Buta
  (Bas-Uélé)** and of additional affected health zones in **Tshopo**, together with sustained
  transmission in the highly mobile areas of Ituri, North Kivu and Haut-Uélé, **increases the
  potential for onward spread along major transport corridors**; and — the single most important
  new sentence of the week — **"Uganda, South Sudan and the Central African Republic remain at
  particularly high risk of importation given their proximity, established cross-border population
  movements and connectivity along major mobility corridors."** CAR joins that trio for the first
  time; on 2026-08-02 WHO named only Uganda and South Sudan. The outbreak remains a **PHEIC**
  (16–17 May 2026) and an Africa CDC **PHECS** (18 May 2026).
* **The corridors WHO names** (restated 2026-08-16): internationally, the **Ariwara–Aru–Mahagi**
  corridor links the affected area with Uganda's West Nile region *and onward to Eastern Equatoria
  State in South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)** and
  **Beni–Kasindi** corridors provide additional cross-border routes. Internally,
  **Butembo–Beni–Goma**, **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and
  **Bunia–Mongbwalu–Wamba–Isiro**.
* **WHO/Africa CDC preparedness tiering** (unchanged since 2026-06-07): Priority 1A = DRC, Uganda;
  **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR, Republic of the Congo,
  Ethiopia, Kenya, Tanzania, Zambia**. As of 2026-08-16, 31 of 47 Member States (66%) have submitted
  readiness assessments, and **repeat readiness assessments now cover eight high-priority countries**
  (Angola, CAR, South Sudan, Tanzania, Kenya, **Republic of the Congo**, Rwanda, Zambia — CAR and
  RoC added this week). **Regional deployments continue in Burundi, CAR, DRC and South Sudan.** On
  **14–15 August 2026** WHO, Africa CDC and CEMAC convened a meeting in **Bangui** at which CAR,
  DRC, the Republic of the Congo, South Sudan and Uganda **identified priority risk corridors** and
  drafted a multi-country cross-border preparedness framework.
* **Point-of-entry network — high volume, degraded filter, and still struck.** Movements through
  monitored points ran **313 381 (08-19), 303 830 (08-20), 318 703 (08-21), 246 466 (08-22)** at
  96–99% screening coverage; WHO notes that the volume screened nationally **nearly doubled in the
  week to 2026-08-16 (+95.9%)**. Against that: only **1 of Ituri's 11 strategic points of entry
  (9.09%) functioned without interruption** on 08-20, 08-21 *and* 08-22; **six Haut-Uélé points of
  control (Dusu, Apodo, Aungba, PK6 Route Niangara, Gossamu, Magambe) were on strike for lack of
  remuneration** on 08-21 and five still on 08-22; **only five of eighteen North Kivu providers had
  been paid**; report completeness on 08-22 was **5 of 11 in Haut-Uélé**, 5 of 9 in South Kivu and
  17 of 22 in Tshopo; and **2 820 travellers (3%) refused screening in North Kivu** on 08-22.
* **PoE screening still barely detects.** Alerts are single digits against ~300 000 daily movements
  (10 alerts on 08-21, of which the five North Kivu ones were invalidated; 3 alerts on 08-22). WHO
  (2026-08-02) recorded that **no confirmed case has ever been identified through point-of-entry or
  point-of-control screening**. Bodies keep moving: one intercepted and swabbed at the **Sans
  Plainte point of control (Ombayi health area, Ariwara health zone)** on 08-21; one at the
  **Kasitu point of control (Bundji health area, Beni health zone)** on 08-22; and on 08-18 **two
  lifeless bodies were intercepted on the Watsa road in Aru health zone, of which only one could be
  swabbed**.
* **INSP's own diagnosis of why borders leak** (research pillar, restated daily): interprovincial
  and cross-border spread is attributed to **"uncontrolled movements of patients and of dead bodies,
  a large number of uncontrolled border crossing points, and corruption at intra- and
  inter-provincial control points"**, with **"cross-border exchanges with Uganda and South Sudan"**,
  population movements, insecurity and **artisanal mining** among the factors favouring transmission.
* **Detection quality remains poor and insecurity is biting.** North Kivu's provincial case fatality
  is **68.6%** at the anchor, far above Ituri's 44.8% — on INSP's own reading a signature of very
  late detection; community deaths dominate North Kivu's daily confirmations (11 of 16 on 08-22).
  Insecurity limited IPC ring-opening in Ituri to **19 of 74 expected rings on 08-18** and 7 of 152
  on 08-17. True infectious prevalence therefore exceeds the confirmed count and every hazard here
  is biased low.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions, screening,
  quarantine requirements or transport disruptions (10 non-African, 8 African); **Rwanda and Uganda**
  are named among those restricting travellers who were in DRC/Uganda/South Sudan in the previous
  21–30 days. Uganda's temporary closure of official crossings (announced 2026-05-27) was last
  confirmed in place on 2026-07-19; WHO confirms on 2026-08-16 that **screening and public health
  measures remain reinforced at airports, high-risk border crossings, major ports and internal
  transit routes in both DRC and Uganda**. Africa CDC and WHO explicitly recommend *against* trade
  and travel restrictions and instead urge **open borders with strengthened screening**, "in
  particular in the border areas around Mahagi, Aru and Ariwara".

---

### Uganda — highest risk by a wide margin (imported +4 = **0.33**, local +4 = **0.04**)

**Down from 0.36, but the corridor evidence moved sharply the other way; the fall is entirely the
20.5% cut in source-case exposure and a ninth consecutive zero-importation week.** Uganda's
*per-case* corridor intensity actually rose **~12%** this run (0.1447 → 0.1615 × 10⁻³ importations
per DRC confirmed case, share-weighted).

*The single most important new fact in this forecast.* **Mutwanga became North Kivu's 13th affected
health zone on 2026-08-21** (INSP N°099), with **1 new confirmed case that was a community death
confirmed by post-mortem swab** — i.e. found only after death, outside any known chain.
`context_summary.json` places **Kasindi-Lubiriha inside Mutwanga health zone** (religious leaders of
Kasindi-Lubiriha in Mutwanga Health Zone reported insufficient IPC supplies and swabs for community
death alerts on 2026-07-09). Kasindi is the DRC terminus of the **Beni–Kasindi corridor** that WHO
names as a cross-border route to Uganda. A post-mortem-only first confirmation in the border town
itself implies transmission that was not being seen at the crossing. Uganda's **North Kivu
coefficient is raised 30% (0.1580 → 0.2050)**, the largest single coefficient move of the run.

*Reinforcing it.* **Kyondo** (Kasindi axis) confirmed on 08-21; **Mabalako** reactivated on 08-12
and confirmed again on 08-22; **Beni** confirmed through 08-22 and supplied the body intercepted and
swabbed at the **Kasitu point of control** on 08-22; North Kivu's share of national confirmations
rose for a third straight window to **20.8%** and its cumulative count from 607 to **714** in seven
days (+17.6%).

*The far-north Ituri channel came back.* **Ariwara returned from `silent` to `active`** — INSP N°095
records **1 new confirmed case on 2026-08-17**, its first since 2026-07-20, resuming the same
episode. **Aungba** — whose point of control alone carried **26 308 travellers on 2026-08-13, 60% of
Haut-Uélé's entire provincial volume that day** — confirmed on **08-14 and 08-20**. **Tchomia**, on the Lake Albert
crossing, confirmed on 08-20, 08-21 and 08-22. A body was intercepted at the **Sans Plainte point of
control in Ombayi (Ariwara)** on 08-21. Against this, **Mahagi has still recorded nothing since
2026-07-27** (26 days) and **Aru nothing since 2026-08-09** (13 days). Net: Ituri coefficient
**+5% (0.1540 → 0.1620)**, reversing part of last week's 14% cut.

*And the DRC-side filter is worse.* Only **1 of Ituri's 11 strategic points of entry functioned
without interruption on each of 08-20, 08-21 and 08-22**; 3% of North Kivu travellers refused
screening; five of eighteen North Kivu providers have been paid.

*Countervailing and strong.* Uganda retains the region's best detection: PoE screening, mandatory
digital Passenger Locator Forms, holding facilities for high-risk travellers, nationwide non-trauma
death surveillance, **mobile laboratories at Bwera (Kasese, facing Kasindi) and Arua**, all 831–836
listed contacts closed out. WHO confirms the measures were still reinforced on 2026-08-16. On the
DRC side the **80-bed Kasenyi Ebola treatment centre (inaugurated 2026-08-09)** puts care at the
Lake Albert frontier, reducing the incentive to cross for it — the mechanism behind most of Uganda's
15 importations.

*Why 0.33 and not higher.* Uganda has now gone **nine consecutive weeks (2026-06-22 → 2026-08-22)
with zero importations while DRC added 4 466 confirmed cases**, tightening the rule-of-three ceiling
to 6.7 × 10⁻⁴ per case; the empirical Jeffreys/flat bracket on that record is 0.20–0.36 and 0.331
sits in its upper half. *Why not lower.* WHO states flatly (2026-08-16) that Uganda remains at
particularly high risk of importation, and the Kasindi signal is new and adverse. `q = 0.14` — the
lowest assigned — because Uganda's realized record is one seeding event in 15 importations, and it
absorbed four importations in 2019 with no onward generation at all.

### South Sudan — second (imported +4 = **0.12**, local +4 = **0.03**)

**Down from 0.14, on exposure.**

*What improved for South Sudan — the Ituri channel reopened.* **Ariwara reconfirmed on 2026-08-17**,
restoring the **Ariwara–Aru–Mahagi corridor** that WHO describes as linking the affected area with
Uganda's West Nile region "and onward to Eastern Equatoria State in South Sudan". The body
intercepted at Ombayi (Ariwara) on 08-21 and the **two bodies on the Watsa road in Aru health zone
on 08-18, only one of which could be swabbed**, are direct evidence of uncontrolled body movement on
that axis. Ituri coefficient **+12% (0.0500 → 0.0560)**, reversing last week's 17% cut.

*What worsened for South Sudan — nothing on the Haut-Uélé frontier, and the province is easing.*
Haut-Uélé grew from 138 cumulative confirmed cases (08-15) to **173 (08-22)**, but its daily counts
are falling (8, 7, 5, 3, 4), its share is down to 6.0%, and **every single confirmation in the
window is in the interior belt — Isiro (5+8+3+2+3+4), Wamba (4+1), Boma Mangbetu (1+1), Gombari
(1 on 08-20)** — i.e. along the Bunia–Mongbwalu–Wamba–Isiro axis, running *away* from the frontier.
The province's **South Sudan border belt (Aba, Faradje, Dungu, Watsa, Niangara) remains
unaffected** and its affected-zone count has been **frozen at 6 of 13 since Gombari on 2026-08-05**.
Haut-Uélé coefficient **cut 5% (0.1850 → 0.1750)** on that geography, against the strike that took
six of its points of control offline on 08-21 (five still on 08-22) and report completeness of 5/11.

*Countervailing.* South Sudan is Priority 1B, has a completed repeat readiness assessment, WHO
regional deployments ongoing, and joined the **Bangui priority-corridor meeting (14–15 Aug)**.
Detection probability is lower than Uganda's, which lowers the probability of the *observed* event
while raising `q` (0.32) — which is why South Sudan's `local_transmission` at +4 (0.0326) is close
to Uganda's (0.0394) despite an importation probability less than half as large.

### Central African Republic — third (imported +4 = **0.05**, local +4 = **0.02**)

**Flat at 0.0533 unrounded (0.05 rounded, as last week) — but flat against a 20.5% fall in
exposure, which means a ~26% stronger per-case corridor. CAR overtakes Rwanda for third place this
run and is the only neighbour whose absolute probability did not fall.**

Two independent things happened. First, **WHO's 2026-08-16 report newly names CAR alongside Uganda
and South Sudan as "at particularly high risk of importation"** — the first time CAR has entered
that sentence, and the repo carries a **new CAR risk-assessment record** created this week to hold
it. Second, **Bas Uélé — the DRC province that borders CAR directly — acquired a second affected
health zone**: INSP N°096 records **Viadana, 2026-08-18, a *living* confirmed case**, after the Buta
index (community death, post-mortem swab, onset 2026-08-01). Two zones with **no stated route for
either case**, in a province with **no confirmatory laboratory of its own**, is no longer consistent
with a single stray introduction.

Coefficients: Bas Uélé **0.7000 → 1.0000 (+43%)**, Haut-Uélé **0.0800 → 0.0900** (Gombari
reconfirmed 08-20, northern diffusion), Tshopo **0.0900 → 0.0850** (Tshopo quiet since 08-16). The
Bas Uélé term is still damped by construction — a multiplier of 3.0 on a 0.0035 provincial share —
and contributes ~47% of CAR's four-week hazard, with Ituri (~28%) and Haut-Uélé (~24%) supplying the
rest.

*Held here and not higher* because both Bas Uélé zones sit far from the CAR frontier at
Ango/Bondo/Bili, the province has produced only two cases in three weeks, and CAR has now completed
a **repeat readiness assessment** and hosted the Bangui corridor meeting on its own soil. Weak
surveillance still gives CAR the lowest detection probability but the **highest `q` = 0.36** — an
importation would most likely be recognised only after onward spread — which is why CAR's
`local_transmission` at +4 (**0.0163**) is the **second-highest of all neighbours**, above South
Sudan's on a much smaller importation probability. Fanelli et al. independently name CAR among the
three largest readiness gaps on the continent. CAR is Priority 2 with WHO regional deployments
ongoing.

### Rwanda — fourth (imported +4 = **0.05**, local +4 = **0.01**)

**Down from 0.054 to 0.046 unrounded (0.05 rounded, unchanged).**

* **North Kivu keeps taking share** (17.1% → 20.8%) and grew 17.6% in cumulative cases in seven days.
* **But the whole of that growth is in the wrong half of the province for Rwanda.** The window's
  confirmations are in **Katwa (6+7+11+8), Butembo (3+5+4+1), Beni (6+3+1+6), Musienene (3+2),
  Kyondo, Mabalako and Mutwanga** — the northern, Uganda-facing Beni–Butembo–Rwenzori belt, 250–350
  km up the RN2 from Goma. **Lubero**, the epidemic's southernmost North Kivu zone, has recorded
  nothing since **2026-08-02** (20 days), and **Goma's own episode remains `ended`** (single case,
  2026-05-25, 89 days). Rwanda's North Kivu coefficient is therefore **cut 3% (0.0640 → 0.0620)**
  even as North Kivu's share rises: the two newly affected zones this week are both at the province's
  far northern end.
* **The Bukavu axis is effectively closed.** South Kivu is 85 days without a confirmed case, reports
  no active contact, and its Miti-Murhesa samples on 08-21 and 08-22 were negative. The cluster term
  falls to [1.0, 0.3, 0.1, 0.05].

*Countervailing and strong.* Priority 1B; entry restrictions in force on travellers from
DRC/Uganda/South Sudan; completed repeat readiness assessment; high detection capacity — so an
importation would be *found*, which raises the observed-event probability while lowering onward
spread (`q = 0.17`).

### Kenya (imported +4 = **0.03**, local +4 = **0.01**)

**Down from 0.036 to 0.029.** Second-order neighbour (no DRC land border; §2). Exposure is
(i) long-range: **Nairobi remains one of WHO's four active logistics hubs** for this response
(restated 2026-08-16) and the **responder-exportation pathway is realized twice** (France
2026-06-24, Germany medevac 2026-07-12), and (ii) via Uganda's northern-corridor road and air links,
which the Kasindi signal feeds. Countervailing and strong: WHO assessed Kenya's designated isolation
units and finalised SOPs **specifically for an importation event** (2026-07-12), and Kenya is among
the eight countries with a completed repeat readiness assessment. Priority 2. Its North Kivu
coefficient is raised 5%; high detection → `q = 0.17`.

### Republic of the Congo (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.028 to 0.023 — the fall is exposure; the riverine channel itself firmed slightly.**
**Bas Uélé's second health zone** adds weight to the Uele → Ubangi → Congo river channel
(coefficient **0.1500 → 0.1800**). **Tshopo** has been quiet since **2026-08-16** (six days) but
WHO's 2026-08-16 report flags **Tshopo and particularly the Kisangani transport hub as of particular
concern because of its connectivity and the potential for longer-distance dissemination towards
Kinshasa**, so its coefficient is trimmed only 3% (0.1700 → 0.1650). Also relevant: a confirmed
Ebola death occurred on a boat that left Kisangani between 19 and 21 July, and 85 river shipowners
and river-commissariat actors have been trained under the "River without Ebola" project. Against:
Tshopo's PoE reporting completeness was 17 of 22 on 08-22, Kinshasa remains unaffected, and the
absolute case counts are tiny (15 cumulative in Tshopo). RoC completed a **repeat readiness
assessment** this week and joined the Bangui meeting → `q` cut 0.30 → **0.29**. Priority 2.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.022 to 0.019.** Priority 1B, with WHO regional deployments ongoing. Its only DRC
frontier is with **South Kivu** (the Uvira–Bujumbura axis), and South Kivu is now **85 days without
a confirmed case, with no active contact and all-negative samples on 08-21 and 08-22** — the
exposure that mattered most for Burundi has closed out. Its North Kivu coefficient is cut a further
3% because that province's expansion is at its far northern end. `q` is held at **0.27**, the
highest of the non-CAR group relative to its risk tier, because **Burundi is the only neighbour with
no repeat readiness assessment recorded anywhere in the repo** (the 2026-08-16 list of eight omits
it) and Fanelli et al. name Burundi among the three largest continental readiness gaps.

### Tanzania (imported +4 = **0.01**), Zambia (**0.01**) and Angola (**0.01**)

**All unchanged in the reported number, all down slightly unrounded** (Tanzania 0.0144 → 0.0119,
Zambia 0.0127 → 0.0105, Angola 0.0120 → 0.0096). Tanzania's Lake Tanganyika / Kigoma exposure runs
to South Kivu and Tanganyika provinces — South Kivu closed out, Tanganyika never affected — with
secondary exposure via Rwanda/Burundi/Uganda. Zambia and Angola border DRC only in the far
south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda), with no affected province adjacent
and no confirmed case anywhere near. All three are Priority 2 with completed repeat readiness
assessments. Zambia ranks marginally above Angola on the Kasumbalesa long-haul trucking corridor
(**structural prior**); Angola's small Bas Uélé coefficient (0.0020 → 0.0025) reflects the
Ubangi–Congo river system reaching its Kongo Central frontier. All three sit on the 0.01 floor and
the ordering is preserved only in the unrounded values (§5).

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.10 (.1022) | 0.18 (.1846) | 0.26 (.2607) | **0.33** (.3310) | 0.01 (.0021) | 0.01 (.0103) | 0.02 (.0237) | 0.04 (.0394) |
| **South Sudan** | 0.03 (.0339) | 0.06 (.0630) | 0.09 (.0916) | **0.12** (.1197) | 0.01 (.0016) | 0.01 (.0081) | 0.02 (.0191) | 0.03 (.0326) |
| **Central African Republic** | 0.01 (.0146) | 0.03 (.0275) | 0.04 (.0404) | **0.05** (.0533) | 0.01 (.0008) | 0.01 (.0040) | 0.01 (.0095) | 0.02 (.0163) |
| **Rwanda** | 0.01 (.0125) | 0.02 (.0237) | 0.03 (.0350) | **0.05** (.0464) | 0.01 (.0003) | 0.01 (.0016) | 0.01 (.0039) | 0.01 (.0067) |
| **Kenya** | 0.01 (.0079) | 0.01 (.0149) | 0.02 (.0219) | 0.03 (.0291) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0024) | 0.01 (.0042) |
| **Republic of the Congo** | 0.01 (.0062) | 0.01 (.0118) | 0.02 (.0173) | 0.02 (.0230) | 0.01 (.0003) | 0.01 (.0014) | 0.01 (.0033) | 0.01 (.0057) |
| **Burundi** | 0.01 (.0050) | 0.01 (.0095) | 0.01 (.0140) | 0.02 (.0186) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0025) | 0.01 (.0043) |
| **Tanzania** | 0.01 (.0032) | 0.01 (.0061) | 0.01 (.0090) | 0.01 (.0119) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0015) | 0.01 (.0026) |
| **Zambia** | 0.01 (.0028) | 0.01 (.0053) | 0.01 (.0079) | 0.01 (.0105) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0013) | 0.01 (.0022) |
| **Angola** | 0.01 (.0026) | 0.01 (.0049) | 0.01 (.0072) | 0.01 (.0096) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0012) | 0.01 (.0021) |
| **ANY_NEIGHBOUR** | 0.18 (.1792) | 0.31 (.3118) | 0.42 (.4248) | **0.52** (.5207) | 0.01 (.0059) | 0.03 (.0287) | 0.07 (.0665) | 0.11 (.1110) |

**Comparison with the prior runs** (`imported_case` at +4; same source country and same ten
neighbours since 2026-08-04, so directly like-for-like):

| neighbour | 07-28 | 08-04 | 08-11 | 08-18 | **08-25** |
|---|---|---|---|---|---|
| Uganda | *(source)* | 0.33 | 0.36 | 0.36 | **0.33** |
| South Sudan | 0.22 | 0.10 | 0.16 | 0.14 | **0.12** |
| Central African Republic | 0.02 | 0.02 | 0.04 | 0.05 | **0.05** |
| Rwanda | 0.08 | 0.07 | 0.04 | 0.05 | **0.05** |
| Kenya | 0.05 | 0.03 | 0.03 | 0.04 | **0.03** |
| Republic of the Congo | 0.02 | 0.02 | 0.02 | 0.03 | **0.02** |
| Burundi | 0.03 | 0.03 | 0.02 | 0.02 | **0.02** |
| Tanzania | 0.02 | 0.02 | 0.01 | 0.01 | **0.01** |
| Zambia / Angola | 0.01 | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.40 | 0.52 | 0.56 | 0.57 | **0.52** |

`ANY_NEIGHBOUR` imported +4 falls 0.57 → **0.52** and local +4 0.13 → **0.11**. This is the first
run in which the aggregate has fallen, and the cause is arithmetic rather than reassuring: the
epidemic's weekly incidence stopped growing (640 → ≈ 575) and the four-week case exposure is 20.5%
smaller. Underneath that, the *corridor* picture deteriorated — a first case in the Kasindi border
health zone, Ariwara back, a second Bas Uélé zone, WHO adding CAR to its highest-risk trio, traveller
volumes nearly doubling and Ituri's strategic points of entry at 1-of-11 — which is why the ordering
shifted (**CAR overtakes Rwanda for third**) even as the levels fell.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by construction:
  `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.10 ≤ 0.18 ≤ 0.21; +2 0.18 ≤ 0.31 ≤ 0.35; +3 0.26 ≤ 0.42 ≤ 0.50;
  +4 0.33 ≤ 0.52 ≤ 0.65. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.02 ≤ 0.07 ≤ 0.12; +4 0.04 ≤ 0.11 ≤ 0.16. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches the spec and
  the four prior files exactly; `days_from_anchor` = `horizon_date − anchor_date` in every row
  (8/15/22/29); every `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = **0.640**, P(observe zero) = **0.527**, observed zero; Uganda
  post-2026-06-21 window E = **0.724**, P(observe zero) = **0.485**, observed zero. ✔

All checks are executed inside `forecasts/spread/2026-08-25_spillover_model.py`, which re-reads the
CSV it has just written and asserts each condition.

---

## 7. What changed since the 2026-08-18 prior, and why

1. **Mutwanga — the Kasindi border health zone — became affected (INSP N°099, 2026-08-21), with a
   community death confirmed post-mortem.** The repo places **Kasindi-Lubiriha inside Mutwanga
   health zone**, and WHO names **Beni–Kasindi** as a cross-border corridor to Uganda. Uganda's
   North Kivu coefficient **+30%** — the largest coefficient move of the run.
2. **Ariwara returned from `silent` to `active`** (1 confirmed case on 2026-08-17, first since
   07-20), reopening the Ariwara–Aru–Mahagi channel. Uganda's Ituri coefficient **+5%**, South
   Sudan's **+12%**, reversing part of last week's cuts. Aungba (Mahagi axis) confirmed 08-14 and
   08-20; Tchomia confirmed 08-20/21/22.
3. **Bas Uélé acquired a second affected health zone, Viadana (2026-08-18), with a *living* case.**
   Two confirmations, neither with a stated route, in a province with no confirmatory laboratory.
   The undetected-chain multiplier is cut **4.0 → 3.0** (part of the hidden chain is now visible)
   while the provincial share is raised **0.002 → 0.0035**; CAR's Bas Uélé coefficient **+43%**,
   RoC's **+20%**, Angola's **+25%**.
4. **WHO (2026-08-16) newly names the Central African Republic** alongside Uganda and South Sudan as
   at **"particularly high risk of importation"** — the first time CAR enters that sentence.
   Combined with (3), **CAR overtakes Rwanda for third place**.
5. **Source pressure fell.** The week ending 2026-08-23 came in at ≈ 575 against the prior run's
   projected 696; the fitted weekly growth ratio collapsed 1.083 → **1.032** and the damping
   exponent is cut **0.70 → 0.55**, giving 585/595/606/616 for weeks +1…+4 and a four-week exposure
   of **2 484** (−20.5%). Every hazard falls proportionally; this outweighs (1)–(4) at the top of
   the table.
6. **North Kivu took share for a third straight window** (12.8% → 17.1% → **20.8%**) — but every
   newly affected zone is at its far *northern*, Uganda-facing end (Mutwanga, Kyondo, Mabalako),
   while **Lubero has been quiet since 2026-08-02** and Goma's episode is still `ended` (89 days).
   Rwanda's and Burundi's North Kivu coefficients are therefore **cut 3%** even as the province's
   share rises.
7. **South Kivu closed out further** — 85 days, no active contacts, all-negative Miti-Murhesa
   samples on 08-21 and 08-22. Cluster term [2, 0.5, 0.2, 0.1] → **[1.0, 0.3, 0.1, 0.05]**.
8. **Haut-Uélé held back.** +25% cumulative cases in seven days but falling daily counts, share down
   to 6.0%, affected-zone count frozen at 6/13 since 08-05 and **every** confirmation in the
   interior Isiro–Wamba–Boma Mangbetu–Gombari belt. South Sudan's Haut-Uélé coefficient **−5%**.
9. **`q_i` cut for CAR (0.38 → 0.36) and the Republic of the Congo (0.30 → 0.29)** — WHO's
   2026-08-16 list of countries with a completed **repeat readiness assessment** grew from six to
   eight, adding exactly those two. **Burundi's stays at 0.27**: it remains the only neighbour with
   no repeat assessment anywhere in the repo.
10. **Anchor reconciliation was needed this week** (§2): the CSV's 2026-08-21 and 2026-08-22 rows are
    column-shifted grid-fallback artefacts and are replaced by INSP N°099 and N°0100's own figures.
11. **Method unchanged otherwise** — same hazard structure, same `g_k`, same floor, same aggregation.
    Continuity is deliberate: the revisions above are driven by data, not by re-specification.

---

## 8. Leading indicators to watch

1. **A second confirmed case in Mutwanga, or any case in Kasindi-Lubiriha itself, or a Ugandan alert
   from Kasese/Bwera.** This is now the single most informative event in the forecast. Uganda's
   **mobile laboratory at Bwera** faces Kasindi across the border and is where a re-introduction on
   this axis would first be confirmed. One more Mutwanga case would justify raising Uganda's North
   Kivu coefficient again by a similar step; three quiet weeks would reverse this run's increase.
2. **A confirmed case in Haut-Uélé's border belt — Aba, Faradje, Dungu, Watsa or Niangara.** Still
   the single most informative event for South Sudan and would justify roughly doubling its hazard
   within a week. Watch also whether the **providers' strike** spreads and whether Haut-Uélé's
   reporting completeness moves off 5-of-11.
3. **A third confirmed case in Bas Uélé, especially on the Aketi–Bondo–Ango axis toward the CAR
   frontier.** Viadana turned a stray confirmation into a pattern; a case in the northern belt would
   move CAR up materially and lift the Republic of the Congo. Conversely three quiet weeks in Bas
   Uélé would reverse most of CAR's increment and the multiplier with it.
4. **Whether Ariwara, Aungba and Tchomia keep confirming, and whether Mahagi or Aru come back.**
   Mahagi is at 26 days and Aru at 13. If Mahagi reaches 42 days while Aru and Ariwara also stop,
   the Ituri channel to both Uganda and South Sudan should be cut hard; renewed confirmation in
   Mahagi would reverse this run's caution.
5. **Whether Uganda relaxes its border measures now that its outbreak is over.** Reopening official
   crossings would restore the medical-referral and trucking pathways that produced all 15 of its
   importations — the single largest upside risk in this forecast. The repo's last direct
   confirmation of the closure is **2026-07-19**; WHO's 2026-08-16 statement that measures remain
   "reinforced" is suggestive but not specific.
6. **North Kivu's direction of travel.** A confirmed case south of Lubero (Kirumba, Kayna,
   Kanyabayonga) or in Goma, Nyiragongo or Karisimbi would be a step change for Rwanda and would
   invalidate this run's cut to its North Kivu coefficient. North Kivu's case fatality (68.6%)
   falling back toward Ituri's (44.8%) would be the reassuring counterpart, indicating detection is
   catching up.
7. **Any positive result from South Kivu's Miti-Murhesa/Katana pipeline**, or a confirmed case in
   Bukavu, Uvira, Kadutu or Ibanda, would raise Rwanda and Burundi by a large factor; continued
   negatives close the file for good at 42 days past 2026-05-29 (already long passed — the province
   is de facto over).
8. **DRC weekly incidence and PoE integrity.** Two consecutive weeks below ~500 confirmed cases
   would cut every hazard proportionally; >750/week would raise them and would show the 08-22 dip
   to have been a testing artefact. Watch the providers' strike, Ituri's 1-of-11 strategic sites, the
   3% screening-refusal rate in North Kivu, and the fraction of intercepted bodies actually swabbed
   (1 of 2 on the Watsa road on 08-18).
9. **Kisangani and the river.** A confirmed case downstream of Kisangani (Basoko, Bumba, Lisala,
   Mbandaka) would move the Republic of the Congo sharply and would also lift Angola. Tshopo has
   been quiet since 08-16; a fortnight more would let its coefficient be cut properly.
10. **Another responder exportation** after France and Germany — would argue for raising Kenya
    specifically, as the dominant regional aviation and humanitarian-logistics hub (Nairobi).
11. **Operationalisation of the Bangui framework (14–15 Aug).** If the CAR/DRC/RoC/South Sudan/Uganda
    corridor plan produces actual joint screening on the Bas Uélé–CAR and Haut-Uélé–South Sudan
    frontiers, that is a genuine downward driver for CAR and South Sudan within a month.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named in-repo
  evidence (which health zones are active and when they last confirmed, provincial daily splits,
  WHO's named corridors, WHO/Africa CDC priority tiers, PoE activation and alert handling, traveller
  volumes) and by web-sourced *structural* facts (the DTM mobility network is sparse and highly
  unequal; neighbours carry ~85% of continental importation risk), but the repository contains **no
  quantitative bilateral cross-border flow data**. This is the largest single source of error, and
  the weights and the overall scale are only jointly identified by the two Uganda calibration
  brackets.
* **The Mutwanga inference is one degree removed.** The repo states that Kasindi-Lubiriha lies in
  Mutwanga health zone (a 2026-07-09 record about religious leaders and IPC supplies) and that WHO
  names Beni–Kasindi as a cross-border corridor; it does **not** state that the 2026-08-21 Mutwanga
  case was at or near the crossing. A 30% coefficient rise on a single post-mortem confirmation is
  the least-supported large move in this run. If Mutwanga produces nothing further, Uganda's 0.33 is
  too high by roughly a tenth.
* **The plateau may be an artefact.** The week ending 2026-08-23 rests on six observed days plus one
  imputed, and its lowest day (55 on 08-22) coincides with Ituri analysing 173 samples against 389
  the day before, at *higher* positivity. If incidence is in fact flat at ~90/day rather than
  falling, every probability here is ~10% too low. Against that, Sundays run low (76 on 08-16), so
  imputing 82 for 08-23 may itself be generous.
* **The damping exponent is fitted to one week's error, again.** It went 0.45 → 0.70 last week on an
  under-projection and 0.70 → 0.55 this week on an over-projection. With a fitted ratio of 1.032 the
  choice barely matters now (1.016 vs 1.022 weekly), but the pattern is a warning that the "true"
  growth rate is not identified from five noisy points.
* **The Bas Uélé multiplier (m = 3) remains weakly supported.** Two cases, no route for either. If
  Buta and Viadana are unconnected strays that were promptly contained, CAR's 0.05 is too high by
  roughly a third; if Bas Uélé is genuinely seeded, it is too low by more.
* **South Sudan's cut may be premature.** Haut-Uélé's case count still grew 25% in seven days; I have
  cut its coefficient on the argument that the growth is interior rather than frontier-bound. That
  argument fails the moment a border-belt zone confirms — the province's affected-zone count went
  from four to six inside a fortnight in late July, so its frontier is not far in epidemiological
  time.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese medical
  referral into Kampala plus the trucking route) may be *sui generis*. The forecast is bracketed
  between the early rate (1.44 × 10⁻² per source case) and the post-closure rule-of-three ceiling
  (≤ 6.7 × 10⁻⁴), a factor of ~21; I sit near the lower bracket for Uganda and well below it for
  everyone else, but the choice within that range moves Uganda's +4 value between roughly 0.08 and
  0.85.
* **Uganda's own number is regime-dependent.** 0.33 blends a "corridor tight" regime (screening,
  PLFs, mobile border laboratories at Bwera and Arua, nine weeks of zeros, the Kasenyi ETC open)
  with a "corridor leaky" regime (the May–June pattern). If Uganda stands down its response after the
  end-of-outbreak declaration, the leaky regime dominates and 0.33 is too low; if the measures
  persist, it is too high.
* **My ordering disagrees with the published continental model.** Fanelli et al. rank Rwanda, Kenya,
  Tanzania and Zambia *above* CAR in their elevated-risk set; I now place CAR third, above Rwanda,
  on the Bas Uélé evidence and WHO's 2026-08-16 naming. Their framework carries air travel, which
  favours the aviation-connected neighbours; mine is dominated by land corridors adjacent to active
  transmission. The recalibrated stochastic study reported in search snippets also puts Rwanda at
  ~8% of South Sudan's whole-outbreak importation probability against my 39% at four weeks. Flagged,
  not adjusted, because I cannot read either method.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. Low-capacity neighbours (CAR, South Sudan) have a lower probability of
  the *observed* event but a higher probability of an *undetected* importation seeding transmission.
  I capture this by raising `q_i`, but crudely — and it means the `imported_case` column
  systematically understates true importation for exactly the countries where a missed importation
  would be worst. Note that **PoE screening in DRC has never detected a confirmed case** despite
  250 000–320 000 daily movements at 96–99% screening coverage.
* **Confirmed cases understate true prevalence.** North Kivu's 68.6% case fatality, the dominance of
  community deaths in its daily confirmations (11 of 16 on 08-22), the bodies moving unswabbed on the
  Watsa road, and insecurity limiting IPC rings to 19 of 74 expected on 08-18 all imply real
  infectious prevalence well above the confirmed count, so every hazard is biased low if the
  ascertainment fraction holds. Against this, the 2026-07-22 harmonisation and the 08-19 and 08-22
  retrospective additions show the series can also jump for purely administrative reasons.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin
  empirical base: one seeding event in 15 importations (Uganda 2026), zero in four (Uganda 2019), two
  of three (West Africa 2014). The `local_transmission` column therefore carries wide uncertainty and
  most of it sits on the 0.01 reporting floor. There is still **no licensed BDBV vaccine** with which
  a neighbour could ring-vaccinate around a seeded chain.
* **`ANY_NEIGHBOUR` independence** is an approximation; a DRC surge correlates all ten hazards, so the
  true aggregate distribution is more dispersed than the product implies — most importantly between
  Uganda and South Sudan, which share the Aru/Ariwara channel.
* **Non-epidemiological shocks are not modelled:** armed-group escalation in Ituri/North Kivu, further
  escalation of the **already-realized providers' strike** (now in its second week and spread to North
  Kivu payrolls), funding interruption, or a mass-displacement event across any frontier would each
  invalidate the corridor coefficients within days.
