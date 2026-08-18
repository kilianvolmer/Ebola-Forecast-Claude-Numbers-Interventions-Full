# Cross-border BDBV spillover-risk forecast — 2026-08-18

**Forecast date:** 2026-08-18 (Tuesday)
**Source (affected) country:** **DRC only.** The task framing named "DRC + Uganda", but the
repository is unambiguous that Uganda's Ministry of Health **declared its outbreak over on
2026-07-28**; `spread_summary.json` carries Uganda with status `ended` and
`last_confirmed_case_date` 2026-06-21, and WHO's external situation report 12 (data as of
2026-08-02) records the full 42 days elapsed. Per the standing instruction to adjust the set if
the affected set changes, Uganda stays out of the source set and remains a **forecast target** at
risk of *re*-introduction (§2). This matches the 2026-08-04 and 2026-08-11 runs.
**Anchor:** **2026-08-15 — 4 945 cumulative laboratory-confirmed cases and 2 325 confirmed
deaths in DR Congo** (INSP situation report N°093 for the **reporting day of 15 August 2026**;
the same figures appear on the row labelled 2026-08-15 of
`data/processed/DRC_numerical_data_daily.csv`, whose metadata names the source sitrep as
`https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`). Row label and epidemiological as-of date
coincide this week, unlike the 2026-08-11 run — see §2.
**Horizons:** weekly WHO AFRO / INSP reporting week-endings, **Sunday** — verified: every
`AfroWHO` report date in `data/context-summaries/context_summary.json` (2026-05-18 … 2026-08-02)
is a Sunday. +1 = 2026-08-23 (8 d from anchor), +2 = 2026-08-30 (15 d), +3 = 2026-09-06 (22 d),
+4 = 2026-09-13 (29 d). Probabilities are **cumulative**.
**Output:** `forecasts/spread/2026-08-18_full.csv` (88 rows = 10 neighbours × 2 events × 4
horizons + 8 `ANY_NEIGHBOUR` rows).
**Model script:** `forecasts/spread/2026-08-18_spillover_model.py` — reproduces the CSV and
prints every diagnostic quoted below, including the falsification checks and the full self-check.
**Prior runs:** `forecasts/spread/2026-07-28_full.csv`, `2026-08-04_full.csv`,
`2026-08-11_full.csv` and their reasoning files — used as priors and compared against throughout;
§7 lists every place my view changed and why, and §0 records how the priors are tracking.

---

## 0. How the prior forecasts are tracking

| prior run | horizon | horizon date | forecast | outcome at this anchor |
|---|---|---|---|---|
| 2026-07-28 | +1 / +2 / +3 | 08-02 / 08-09 / 08-16 | `ANY_NEIGHBOUR` imported 0.11 / 0.21 / 0.31 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 / +2 | 08-09 / 08-16 | `ANY_NEIGHBOUR` imported 0.16 / 0.30; Uganda 0.09 / 0.17 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 | 2026-08-16 | `ANY_NEIGHBOUR` imported 0.20; Uganda 0.12 | **no importation anywhere** ✔ |

Not a single laboratory-confirmed BDBV case has been detected in **any** neighbouring country. A
scan of all four summary files (`context`, `spread`, `npi`, `pharma`) for every neighbour name
returns no importation, no suspected case and no alert in any of them; the only non-DRC country
records in `spread_summary.json` remain **France** (2026-06-24, `silent`) and **Germany**
(medevac), neither of which is a land neighbour. The low-probability side of the forecast has now
been correct four times running — expected behaviour for a rare event, weak evidence individually,
but it accumulates, and §3(d) carries it as an explicit falsification constraint.

**Where the prior run's source-pressure projection missed.** It projected 601 confirmed cases for
the week ending 2026-08-16; the realized/imputed figure is **≈ 658**, a **−8.7% under-projection**
(the 2026-08-04 run had been accurate to 0.5%). The damping exponent is therefore raised from 0.45
to 0.70 this run (§3(a)).

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases/deaths; weekly incidence; growth fit; anchor | 2026-08-15 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP sitrep series (INRB-UMIE/BDBV2026-Data; fallback `insp.cd/sitrep-n093-mvebdb-15-08-2026`) | 2026-08-15 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts listed, 821 completed 21-day follow-up, 0 active contacts, 5 465 travellers screened | dashboard as of 2026-07-28 (still the newest; metadata records "Updated 21 days ago") |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case 2026-06-21; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, Uganda `ended`); **Bas Uélé newly affected**; 55 affected health zones with per-zone last-confirmed-case dates; daily provincial splits; border-zone activity; realized exportation pathways (Uganda, France, Germany) | INSP 2026-08-15 / AfricaCDC 2026-08-10 / WHO 2026-08-02 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels; WHO/Africa CDC preparedness tiering; named cross-border corridors; traveller volumes at points of entry; PoE alert handling; Bas-Uélé readiness mission; Niania-axis seeding | INSP 2026-08-15 / AfricaCDC 2026-08-10 / WHO 2026-08-02 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation and screening by province; **the providers' strike of 2026-08-15**; Uganda PoE measures, border closure and travel restrictions; Kasenyi ETC inauguration; Haut-Uélé quarantine centre | INSP 2026-08-16 (reporting day 2026-08-15) / WHO 2026-08-02 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** — Phase I candidate evaluation under way in the UK and Canada only; PARTNERS / EBO-PEP trials in Ituri | WHO 2026-08-02 / INSP 2026-08-16 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-08-18 | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26), 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-08-18 | branching-process framework for P(onward transmission \| introduction); introduction-specific reproduction numbers (**travellers R = 2.9**, **locally acquired under control R = 0.3**); immediate- vs delayed-control contrast |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | 2026-08-18 | **method**: Poisson "≥1 importation" formulation on a per-traveller rate — ~1 importation per **23 000** travellers (90% UI 13 000–54 000) leaving the North Kivu/Ituri outbreak region; worked example P = 0.45% for 100 travellers over a fortnight. Used only as an order-of-magnitude sanity bound (§3(d)) |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | 2026-08-18 | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural findings that **neighbouring countries account for ~85% of estimated continental risk** and that the **three largest readiness gaps are South Sudan, Burundi and the Central African Republic** (used to lift Burundi's `q_i`) |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-08-18 | historical spillover precedent: **Nigeria 2014** (imported traveller → 20 cases, onward transmission), **Mali 2014** (8 cases), **Senegal 2014** (1 case, no secondary cases); **Kivu 2018–2020** (~3 481 cases) → **4 imported cases into Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, DRC 2012) exported nothing |
| Network-based modelling of BDBV importation and spread in Uganda using IOM DTM flow data (medRxiv preprint) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | 2026-08-18 | structural priors on corridor heterogeneity: the DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67)** — importation risk concentrates in a few crossings |

**External cross-check, not used to set any number.** The published stochastic modelling study of
this outbreak (*Lancet Infect Dis* 2026,
https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext, paywalled;
ScienceDirect and the SSRN preprint both return 403) and the Epistorm international-dissemination
report (https://epistorm.github.io/EBV2026/report_03_international.html, not machine-readable)
were both re-attempted this run and remain inaccessible. Search snippets report **whole-outbreak**
importation probabilities from its recalibrated version ordered South Sudan 37.5% ≫ Rwanda 3.0% >
Burundi 0.4% (an earlier calibration gave Uganda 94.2%, South Sudan 69.3%). My **ordering** agrees
(Uganda ≫ South Sudan ≫ Rwanda > Burundi) and my four-week South Sudan value compounds to roughly
their whole-outbreak figure, but their Rwanda/South Sudan ratio (0.08) is well below mine (0.36) —
noted as an uncertainty in §9. **No number of mine is taken from them.**

---

## 2. Frame

### The source set: Uganda is not a source

`spread_summary.json` records **Uganda's status as `ended`**, `first_case_date` 2026-05-15,
`last_confirmed_case_date` 2026-06-21. Africa CDC executive situation briefs No. 71–85 (reporting
dates 2026-07-27 → 2026-08-10) each state that Uganda's Ministry of Health declared the outbreak
over on 28 July 2026 and retain its 20 confirmed cases / 2 deaths / 18 recoveries **only as
historical cumulative totals for continental reporting**. Uganda's own dashboard
(`numerical_data_uganda_numerical_values.csv`, as of 2026-07-28, unchanged since) shows 0 active
contacts, 0 current admissions and zero new confirmed cases on every day from 2026-06-22 onward.

`spread_summary.json` records **DRC as `active`**, and at this anchor as **six** affected
provinces — Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34 and the
newly affected **Bas Uélé 1/11** — **55 of 151 health zones** and 246 of 3 104 health areas
(INSP N°093, 2026-08-15).

**Therefore `source_countries` = `DRC`** (single value, no `;`), and Uganda is a forecast target.
Any confirmed case in Uganda now constitutes a **re-introduction**.

### Anchor

`data/processed/DRC_numerical_data_daily.csv` carries 4 945 / 2 325 on the row labelled
2026-08-15, and INSP situation report N°093 gives exactly those figures for the **reporting day of
15 August 2026** (spread_summary.json, DRC country record; the series metadata names
`https://insp.cd/sitrep-n093-mvebdb-15-08-2026/` and `SitRep_MVEBDB_093_15_08_2026.pdf`). Row
label and epidemiological as-of date coincide this week, so no reconciliation is needed — unlike
the 2026-08-11 run, where the label was a publication date one day ahead of the reporting day.

Two known defects of the file are handled by the model: the **2026-08-06 row** carries daily-new
values (5 / 53 / 3) misparsed into cumulative columns and is dropped as non-monotone; the
**2026-08-12 … 08-14 rows** have deaths and recoveries transposed. Only the cumulative *confirmed
cases* column is used, and it is monotone throughout after that single drop.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment below is
evidence-based or explicitly labelled a structural prior.*

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda. With
Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour, for the same two reasons as the previous two runs: dropping a country
between runs breaks comparability with three prior CSVs, and its exposure is real and
repo-documented (Nairobi is an active WHO logistics hub; WHO assessed Kenya's designated isolation
units and finalised SOPs *specifically for an importation event* on 2026-07-12; Kenya completed a
repeat readiness assessment reported 2026-08-02). Its probabilities sit in the lower half of the
differentiated group precisely because it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24, an ALIMA intensive-care physician who had worked
  five weeks in Bunia; recovered, no secondary transmission) and **Germany** (medevac of a
  humanitarian logistics worker infected in Bunia to Frankfurt, 2026-07-12) appear as country-level
  records in `spread_summary.json` but are **not land-border neighbours** and are excluded per
  spec. They are used only as evidence that the responder-travel exportation pathway is *realized*,
  which informs Kenya's coefficients.
* **Ethiopia** is on WHO's Priority 2 list in the repo but borders neither DRC nor any affected
  country, and is excluded.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk to
  neighbours only; it contains no forecast for the affected country itself.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process establishment**
term — the same structure as the 2026-08-04 and 2026-08-11 runs, so the runs are directly
comparable. A **sixth source province, Bas Uélé**, is added this run because INSP declared it
affected. Script: `forecasts/spread/2026-08-18_spillover_model.py`.

### (a) Source pressure

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in
`DRC_numerical_data_daily.csv`:

| week ending | 06-14 | 06-21 | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 |
|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 258 | 240 | 226 | 350 | 339 | 460 | 839 | 540 | 579 | **≈ 658** |
| adjusted for fit | | | | | | 460 | **535.5** | 540 | 579 | 658 |

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in one day, footnoted by INSP as not reflecting 24-hour
notifications only); that day is replaced by the median of the week's other six days (65.5),
giving 535.5. The week ending 2026-08-16 is incomplete at the anchor: **564** confirmations are
observed over its first six days (4 945 − 4 381), and the seventh is imputed at the six-day mean
(94), giving 658.

**The epidemic is accelerating again.** Weekly ratios over the last three weeks are
540/535.5 = 1.008, 579/540 = 1.072 and 658/579 = 1.136. A log-linear fit to the five adjusted weeks
2026-07-19 → 2026-08-16 gives a weekly growth ratio of **1.0826**, damped by an exponent of **0.70**
→ **1.0572**.

*The damping exponent is raised 0.45 → 0.70* (**structural prior**) because 0.45 under-projected
the realized week by 8.7% (§0) and because the corroborating evidence points up: INSP recorded
**118 confirmations on 2026-08-11, the highest daily count of the outbreak**; a **sixth province**
(Bas Uélé, N°090 for 2026-08-12) and a **55th health zone** (Tshopo health zone, N°091 for
2026-08-13) became affected; Ituri concentrated **88.1% of the day's new cases** on 2026-08-15; and
WHO (2026-08-02) still assesses the outbreak as expanding with "persistently high mortality and
continued spread to newly affected health zones". Against a full undamped extrapolation: response
capacity keeps scaling (the **80-bed Kasenyi Ebola treatment centre was inaugurated 2026-08-09**),
and compounding 8.3%/week over four weeks is aggressive for a series this noisy.

Projection: **696, 735, 777, 822** confirmed cases in weeks +1…+4. The single day between the
anchor and the +1 reporting week (2026-08-16, ≈ 94 cases) is added as a partial bucket feeding the
+1 hazard, since it is already spent. **Total four-week exposure = 3 124 confirmed cases**
(against 2 776 in the prior run, **+12.6%**).

### (b) Province split of the source pressure

Realized daily provincial splits of new confirmations over the eight reporting days
2026-08-08 … 2026-08-15 (INSP N°086–093; Africa CDC ESB No. 83–85):

| reporting day | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | total |
|---|---|---|---|---|---|---|
| 2026-08-08 | 68 | 10 | 7 | 0 | 0 | 85 |
| 2026-08-09 | 57 | 15 | 15 | 0 | 0 | 87 |
| 2026-08-10 | 53 | 15 | *no data* | 0 | 0 | 68 |
| 2026-08-11 | 98 | 18 | 2 | 0 | 0 | **118** |
| 2026-08-12 | 67 | 25 | 6 | 1 | **1** | 100 |
| 2026-08-13 | 41 | 16 | 4 | 1 | 0 | 62 |
| 2026-08-14 | 85 | 19 | 12 | 0 | 0 | 116 |
| 2026-08-15 | 89 | 8 | 3 | 1 | 0 | 101 |
| **total** | **558 (75.7%)** | **126 (17.1%)** | **49 (6.6%)** | **3 (0.41%)** | **1 (0.14%)** | **737** |

Against the prior run's window (Ituri 78.5%, North Kivu 12.8%, Haut-Uélé 8.1%, Tshopo 0.6%):
**North Kivu has taken share back** (12.8% → 17.1%) and **Haut-Uélé has given a little back in
share while rising sharply in absolute terms** (91 → 138 cumulative confirmed cases between
2026-08-07 and 2026-08-15, **+51.6%**).

Shares used, continuing North Kivu's rise mildly (**structural prior**):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.752 | 0.748 | 0.744 | 0.740 |
| North Kivu | 0.176 | 0.180 | 0.184 | 0.188 |
| Haut-Uélé | 0.065 | 0.065 | 0.065 | 0.065 |
| Tshopo | 0.005 | 0.005 | 0.005 | 0.005 |
| Bas Uélé | 0.002 | 0.002 | 0.002 | 0.002 |
| South Kivu | 0.000 | 0.000 | 0.000 | 0.000 |

### (c) Two off-share exposure terms

**South Kivu — now closed out.** The province has recorded **no confirmed case since 2026-05-29**,
and INSP N°093 (2026-08-15) reports that it **"no longer counts any active contact"**, with 7
suspected cases still under isolation at Katana, no confirmed case in its treatment centre and no
positive result. The 2026-08-11 run carried the Bukavu cantonment cluster at
[10, 4, 1, 0.5] confirmed-case-equivalents; it is cut to **C = [2, 0.5, 0.2, 0.1]**, covering only
the suspected cases still in the pipeline. The magnitude is a **structural prior**; the closure,
the residual suspected cases and the all-negative sample record are in-repo facts. This is the
main reason Burundi does not rise this run.

**Bas Uélé — a new term, with an undetected-chain multiplier.** INSP N°090 (reporting day
2026-08-12) declares Bas Uélé the **sixth affected province**: 1 confirmed case in **Buta**, a male
in his twenties with estimated symptom onset **2026-08-01**, recorded as a **community death
confirmed by post-mortem swab**, and the report **"does not state how the disease reached the
province"**, giving no travel link and no transmission chain. No further case followed on
2026-08-13, 08-14 or 08-15. A post-mortem-only confirmation with an unknown route, in a province
with **no confirmatory laboratory of its own** (Tshopo's laboratory received 12 suspected-case
samples from Bas Uélé on 2026-08-03 and more on 2026-08-06) and readiness being built **"from a low
base"** (joint INSP/COUSP–WHO mission to Buta, 2026-07-26; 40 of a target 178 hospital staff
briefed), implies transmission that is not being seen. Bas Uélé's share-projected count therefore
enters the hazard multiplied by **m = 4.0** (**structural prior**).

### (d) Importation hazard

For neighbour *i* in week *w*:

```
Lambda_i(w) = sum_p c_ip * cases_p(w) + c_i,SouthKivu * C(w) + c_i,BasUele * m * cases_BasUele(w)
P(imported_case by +k) = 1 - exp( - sum_{w<=k} Lambda_i(w) )
```

`c_ip` is a single **corridor coefficient**: detected importations into *i* per confirmed case in
DRC province *p*. It bundles corridor movement intensity × P(travelling while infectious) ×
(1 − point-of-entry interception) × P(the importation is laboratory-confirmed and reported).
Coefficients (×10⁻³, i.e. **importations per 1 000 confirmed cases**; **bold** = changed this run):

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas Uélé | South Kivu |
|---|---|---|---|---|---|---|
| **Uganda** | **0.1540** | **0.1580** | 0.0170 | 0.0064 | **0.0020** | 0.0159 |
| **South Sudan** | **0.0500** | 0.0033 | 0.1850 | 0.0065 | **0.0150** | 0 |
| **Rwanda** | 0.0079 | **0.0640** | 0 | 0.0026 | 0 | 0.0922 |
| **CAR** | 0.0084 | 0 | 0.0800 | 0.0900 | **0.7000** | 0 |
| **Kenya** | **0.0130** | 0.0100 | 0.0040 | 0.0033 | **0.0010** | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | 0.0140 | 0.1700 | **0.1500** | 0.0065 |
| **Burundi** | 0.0045 | **0.0200** | 0 | 0.0045 | 0 | 0.1356 |
| **Tanzania** | **0.0038** | **0.0095** | 0 | **0.0040** | 0 | 0.0504 |
| **Zambia** | 0.0037 | 0.0072 | 0 | 0.0037 | 0 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | **0.0020** | 0.0041 |

Prior-run values for the changed cells, for reference: Uganda Ituri 0.1800 and North Kivu 0.1480;
South Sudan Ituri 0.0600; Rwanda North Kivu 0.0720; Kenya Ituri 0.0140; Burundi North Kivu 0.0300;
Tanzania Ituri 0.0042, North Kivu 0.0120, Tshopo 0.0042. The Bas Uélé column is new.

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  ~1 040 confirmed cases between Uganda's first case (2026-05-15) and its last (2026-06-21) —
  **1.4 × 10⁻²** importations per DRC confirmed case, reflecting an exceptional pathway (routine
  Congolese medical referral from Ituri into Hoima/Kampala plus the DRC–Uganda trucking route)
  *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **3 897** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 7.7 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 9.5 × 10⁻⁴, because the zero window is a week longer).

Uganda's coefficients are set so that the model is **not falsified** by that zero: expected 0.586
importations over the post-closure window, **P(observe zero) = 0.556**.

*A purely empirical cross-check on the same record.* Treating the post-closure regime as a single
Poisson rate with a Jeffreys Gamma(0.5, N) posterior after 0 events in 3 897 source cases, the
predictive probability of ≥1 importation over the next 3 124 cases is
1 − (3897/7021)^0.5 = **0.26**; with a flat Gamma(1, N) prior it is **0.44**. My province-resolved
value for Uganda at +4 (0.364) sits inside that bracket.

**Zero-history constraint.** Nine neighbours other than Uganda × 4 945 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.549**, i.e. **P(observing zero) = 0.578** — consistent with the record, so the
parameters are not falsified by it. Per-neighbour historical expectations (printed by the script):
South Sudan 0.237, Rwanda 0.072, Kenya 0.061, CAR 0.050, Rep. of the Congo 0.036, Burundi 0.031,
Tanzania 0.022, Zambia 0.020, Angola 0.020.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (~3 481 cases, ~23 months) produced
**4 imported cases into Uganda and zero into every other neighbour** — ~1.1 × 10⁻³ imported cases
per source case into the single most-connected neighbour and effectively zero elsewhere. My forward
coefficients sit in the same order of magnitude for Uganda and well below it for everyone else,
which is appropriate given that this outbreak's epicentre sits on the Uganda frontier.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers
leaving the North Kivu/Ituri outbreak region. DRC's monitored points recorded **267 847 movements
on 2026-08-13 and 298 850 on 2026-08-15**; naively applying that rate would predict several
importations per day, which is absurd — precisely because DRC's PoE counts are dominated by
short-range circulation *inside* the affected provinces, not by people leaving the outbreak region
and crossing an international frontier. ECDC is used only as a reminder that per-traveller rates
cannot be read off PoE volumes; the in-repo Uganda calibration remains the anchor.

### (e) Local transmission

```
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

* `q_i` = P(≥1 *detected* onward generation | importation). Branching process with negative-binomial
  offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): 0.16 at R = 0.3 (immediate
  isolation — Toth's "locally acquired under control"), 0.28 at R = 0.95, 0.40 at R = 2.9 (Toth's
  traveller R). Empirical anchors: **Uganda 2026** — 15 importations produced one seeding event and
  5 local cases (~7%, in a country with an exceptional response); **Uganda 2019** — 4 importations,
  no onward generation; **West Africa 2014** — Nigeria and Mali seeded onward transmission, Senegal
  did not.
  Assigned: CAR 0.38, South Sudan 0.32, Rep. of the Congo 0.30, **Burundi 0.27**, Tanzania/Angola
  0.26, Zambia 0.25, Rwanda/Kenya 0.17, Uganda 0.14 — higher where first-case detection would be
  later. **These are structural priors.** The only change this run is **Burundi 0.25 → 0.27**: the
  continental importation-risk framework (Fanelli et al.) names **South Sudan, Burundi and CAR as
  the three largest readiness gaps**, and unlike Rwanda, Kenya, Zambia, Angola, Tanzania and South
  Sudan, Burundi has **no repeat readiness assessment** recorded anywhere in the repo.
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
  ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
  generation inside the window; the non-zero value at +1 allows for an importation that already
  occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design.
* **No vaccine damping.** `pharma_summary.json` records **no licensed Bundibugyo vaccine** — WHO
  (2026-08-02) reports only Phase I evaluation of candidate vaccines in the **United Kingdom and
  Canada**. Neighbours have no ring-vaccination tool with which to interrupt a seeded chain, so
  `q_i` is not reduced below the branching-process range.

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
by northern Ituri and by the Aru/Ariwara axis) and between **Rwanda and Burundi** (both fed by the
Kivu axis).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO overall risk levels** (`context_summary.json`, WHO 2026-08-02 — still the newest WHO
  external situation report in the repo): overall public health risk in DRC **very high**; risk of
  further **national and international spread high**, "because transmission continues along major
  internal and cross-border mobility corridors linking the outbreak to Uganda, South Sudan and other
  neighbouring countries", and "although Uganda and France have reported no additional cases since
  their previous imported events, sustained transmission in eastern Democratic Republic of the Congo
  continues to pose a significant risk of cross-border spread". Countries sharing land borders with
  the affected countries are assessed at **high** risk, other African countries and the world at
  **low**. The outbreak remains a **PHEIC** (16–17 May 2026) and an Africa CDC **PHECS**
  (18 May 2026).
* **The corridors WHO names** (2026-08-02): internationally, the **Ariwara–Aru–Mahagi** corridor
  links the affected area with Uganda's West Nile region *and onward to Eastern Equatoria State in
  South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)** and **Beni–Kasindi**
  corridors provide additional cross-border routes. Internally, **Butembo–Beni–Goma**,
  **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and **Bunia–Mongbwalu–Wamba–Isiro**.
* **WHO/Africa CDC preparedness tiering** (unchanged since 2026-06-07): Priority 1A = DRC, Uganda;
  **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR, Republic of the Congo,
  Ethiopia, Kenya, Tanzania, Zambia**. Average readiness score among Priority 1 and 2 countries
  **unchanged at 58%** since 2026-06-07, 90% of assessments completed, 31 of 47 Member States (66%)
  updated. **Repeat readiness assessments cover six countries** (Angola, South Sudan, Tanzania,
  Kenya, Rwanda, Zambia); **regional deployments cover South Sudan, Burundi, CAR and DRC**.
* **Point-of-entry network — degrading, and now struck.** On **2026-08-15**, 94 of 107 points were
  activated or reinforced (87.9%): 100% in Ituri (60/60), North Kivu (18/18) and South Kivu (9/9),
  but only **7 of 20 in Tshopo (35.0%)**, and on 2026-08-14 only **10 of 38 in Haut-Uélé (26.3%)**.
  Worse, **non-payment of providers in Ituri, North Kivu and Haut-Uélé caused a strike that deprived
  six Haut-Uélé points of control of reporting** on 2026-08-15, and **only 1 of Ituri's 11 strategic
  sites operated without interruption** on both 2026-08-14 and 2026-08-15. North Kivu recorded
  **2 187 refusals of screening (2.78%)** on 2026-08-15, mostly at Matombo, Mukulya and Makeke.
* **PoE screening still barely detects.** WHO (2026-08-02): 253 043 travellers passed through
  operational points, 98.0% screened, four alerts, **"no confirmed case was identified through
  point-of-entry or point-of-control screening"**. On 2026-08-15, of **four bodies intercepted in
  Ituri only three were swabbed (75%)** — one body left without post-mortem ascertainment, the same
  failure mode as the **Sudanese national in transit from Ombayi (Ariwara) towards Uganda for
  burial on 2026-08-04**, notified and validated but not swabbed.
* **INSP's own diagnosis of why borders leak** (research pillar, restated daily): interprovincial
  and cross-border spread is attributed to **"uncontrolled movements of patients and of dead bodies,
  a large number of uncontrolled border crossing points, and corruption at intra- and
  inter-provincial control points"**; INSP's standing context statement lists **"cross-border
  exchanges with Uganda and South Sudan"**, population movements, insecurity and **artisanal
  mining** among the factors that continue to favour transmission.
* **Detection quality remains poor.** North Kivu's provincial case fatality is **70.0%** at the
  anchor — the highest of the affected provinces and, on INSP's own reading, a signature of very
  late detection; community deaths dominate the daily confirmations (38 of 58 on 2026-08-14, 33 of
  33 on 2026-08-15). True infectious prevalence therefore exceeds the confirmed count and every
  hazard here is biased low.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions, screening,
  quarantine requirements or transport disruptions (10 non-African, 8 African); **Rwanda and
  Uganda** are named among those restricting travellers who were in DRC/Uganda/South Sudan in the
  previous 21–30 days. WHO last recorded temporary DRC–Uganda travel restrictions in place on
  2026-07-19. Africa CDC and WHO explicitly recommend *against* trade and travel restrictions and
  instead urge **open borders with strengthened screening**, "in particular in the border areas
  around Mahagi, Aru and Ariwara".

---

### Uganda — highest risk (imported +4 = **0.36**, local +4 = **0.04**)

**Unchanged at 0.36**, but the composition of that number has shifted.

*Realized precedent, strongest in the region.* 15 of Uganda's 20 confirmed cases were imported and
5 locally acquired; the pathways are documented case by case — Congolese patients travelling to
Hoima and Kampala for care, a Ugandan driver who transported the index case, a Congolese health
worker liaising for Congolese nationals seeking care in Uganda, health workers of the private
facility that admitted case 1, and a **truck driver on the DRC–Uganda international route**.

*What weakened this run — the far-north corridor went quiet.* **Ariwara is now `silent`**: INSP
N°091 (2026-08-13) records **24 days elapsed** since its last confirmed case of 2026-07-20, past the
21-day threshold. **Mahagi** has recorded no confirmation since 2026-07-27 (19 days at the anchor).
These are two of the three zones Africa CDC names in every brief as requiring sustained cross-border
readiness, and they are the specific channel that generated Uganda's medical-referral importations.

*What is still live.* **Aru** reconfirmed on **2026-08-09** (7 cumulative confirmed cases, 6 deaths,
case fatality 85.7% — still essentially post-mortem ascertainment). **Tchomia** on the Lake Albert
crossing confirmed on **2026-08-13** (49 cases, 25 deaths). **Beni**, at the head of the
Beni–Kasindi corridor, confirmed on **2026-08-15** (91 cases, 68 deaths, case fatality **74.7%**)
and supplied **20 of North Kivu's 39 death alerts (51.3%)** that day. North Kivu's share of national
confirmations rose from 12.8% to 17.1%, which is why Uganda's North Kivu coefficient goes up while
its Ituri coefficient goes down.

*And the DRC-side filter degraded further.* Only **1 of Ituri's 11 strategic points of entry**
operated without interruption on 2026-08-14 and 2026-08-15; providers are unpaid and on strike; one
of four intercepted bodies went unswabbed on 2026-08-15.

*Countervailing and strong.* Uganda retains the region's best detection: PoE screening at 32 sites,
mandatory digital Passenger Locator Forms, holding facilities for high-risk travellers, nationwide
non-trauma-death surveillance, **mobile laboratories at Bwera and Arua**, all 831 listed contacts
closed out with none under follow-up. On the DRC side the joint 90-day cross-border plan delivered
the **80-bed Kasenyi Ebola treatment centre, inaugurated 2026-08-09** — care available at the
frontier reduces the incentive to cross for it, the mechanism behind most of Uganda's 15
importations.

*Why 0.36 and not higher.* Uganda has now gone **eight consecutive weeks (2026-06-22 → 2026-08-15)
with zero importations while DRC added 3 897 confirmed cases**, tightening the rule-of-three ceiling
to 7.7 × 10⁻⁴ per case. The Ituri coefficient is cut 14% (0.1800 → 0.1540) on that shrinkage plus the
Ariwara/Mahagi quiescence, offsetting the +12.6% exposure growth almost exactly.

*Why 0.36 and not lower.* WHO states flatly (2026-08-02) that Uganda remains at high risk of
reintroduction because of the ongoing outbreak in DRC. Ending an outbreak removes the domestic
chain; it does not remove the corridor. `q = 0.14` — the lowest assigned — because Uganda's realized
record is one seeding event in 15 importations, and it absorbed four importations in 2019 with no
onward generation at all.

### South Sudan — second (imported +4 = **0.14**, local +4 = **0.04**)

**Down from 0.16.**

*Haut-Uélé's absolute burden is still climbing fast* — 91 cumulative confirmed cases on 2026-08-07 →
**138 on 2026-08-15 (+51.6% in eight days)**, 62 confirmed deaths (case fatality 44.9%), with 15 new
cases on 2026-08-09 and 12 on 2026-08-14. Its point-of-entry network is the weakest in the country:
**10 of 38 priority points activated (26.3%)** on 2026-08-14 for lack of training, supervision and
logistic and financial support; **no alert was notified at any Haut-Uélé point of entry** that day;
and on 2026-08-15 the **providers' strike deprived six of its points of control of reporting**. The
province still has **no standard treatment centre in any of its six affected health zones**.
Traveller volumes there are large and lumpy — 43 743 movements on 2026-08-13, of which the
**Aungba point of control alone concentrated 26 308 (60%)**.

*But the transmission is moving the wrong way for South Sudan.* Every one of Haut-Uélé's
confirmations in this window is in the **interior belt — Wamba (14 on 08-09, 12 on 08-14), Isiro
(4 on 08-12, 2 on 08-13, 3 on 08-15), Pawa and Boma Mangbetu** — i.e. along the
Bunia–Mongbwalu–Wamba–Isiro axis, running *away* from the frontier. The province's **South Sudan
border belt (Aba, Faradje, Dungu, Watsa, Niangara) remains unaffected**, its affected-zone count has
been **frozen at 6 of 13 since Gombari on 2026-08-05**, and **Gombari itself has recorded no further
case**. The Haut-Uélé coefficient is therefore **held at 0.1850**, not raised with the case count.

*And the Ituri channel to Eastern Equatoria narrowed.* The **Ariwara–Aru–Mahagi** corridor that WHO
describes as linking the affected area with Uganda's West Nile region "and onward to Eastern
Equatoria State in South Sudan" now has **Ariwara silent (24 days)** and **Mahagi quiet since
2026-07-27**, with only Aru still confirming. The Ituri coefficient is cut 17% (0.0600 → 0.0500).

*Countervailing.* South Sudan is Priority 1B, completed a repeat readiness assessment, ran a
tabletop exercise (2026-06-13), trained >80 frontline workers in Juba (2026-07-05), and has WHO
regional deployments ongoing. Haut-Uélé's provincial incident management system maintains the
**Niania–Wamba movement closure and 21-day quarantine centre** decided on 2026-08-05. Detection
probability is lower than Uganda's, which lowers the probability of the *observed* event while
raising `q` (0.32) — which is why South Sudan's `local_transmission` at +4 (0.0394) is within a
hair of Uganda's (0.0433) despite a much lower importation probability.

### Rwanda — joint third (imported +4 = **0.05**, local +4 = **0.01**)

**Up from 0.04.**

* **North Kivu took share back.** Its contribution to national daily confirmations rose from
  **12.8%** (2026-08-04…07) to **17.1%** (2026-08-08…15); the province went from 480 cumulative
  confirmed cases on 2026-08-08 to **596 on 2026-08-15**, keeping the country's **highest case
  fatality at 70.0%**, which INSP reads against Ituri's as evidence of very late detection.
* **But the surge is in the wrong half of the province for Rwanda.** The confirmations are in
  **Katwa (13 on 08-12, 12 on 08-13, 5 on 08-15), Butembo, Beni and Musienene** — the northern,
  Uganda-facing belt, 250–350 km up the RN2 from Goma. **Lubero**, the epidemic's southernmost North
  Kivu zone, has recorded nothing since **2026-08-02**, and **Goma's own episode remains `ended`**
  (single case, 2026-05-25, 82 days). Rwanda's North Kivu coefficient is therefore **cut 11%**
  (0.0720 → 0.0640) even as North Kivu's exposure rises ~50%.
* **The Bukavu axis is gone.** South Kivu is 78 days without a confirmed case and reports **no
  active contact at all** (2026-08-15). The cluster term falls to [2, 0.5, 0.2, 0.1].

*Countervailing and strong.* Priority 1B; entry restrictions in force on travellers from
DRC/Uganda/South Sudan; completed a repeat readiness assessment (2026-08-02); high detection
capacity — so an importation would be *found*, which raises the observed-event probability while
lowering onward spread (`q = 0.17`). The net is a small rise driven by exposure, not by a re-rating
of the corridor.

### Central African Republic — joint third (imported +4 = **0.05**, local +4 = **0.02**)

**Up from 0.04, and the structurally most important change this run.** My 2026-08-11 leading
indicator #5 — *"a confirmed case in Bas-Uélé (Buta, the Aketi–Bondo axis)"* — **has been
realized**.

INSP N°090 (reporting day 2026-08-12) declares **Bas Uélé the sixth affected province**: one
confirmed case in **Buta**, a male in his twenties, onset 2026-08-01, a **community death confirmed
by post-mortem swab**, with the report stating explicitly that it **does not know how the disease
reached the province** — no travel link, no chain, not described as imported or locally acquired.
Bas Uélé is the DRC province that **borders CAR directly**. It has **no confirmatory laboratory**
(its samples go to Tshopo) and readiness built "from a low base".

*Held to +0.01, not more, for three reasons.* Buta sits in the centre of the province, several
hundred kilometres from the CAR frontier at Ango/Bondo/Bili; **no further Bas Uélé case was recorded
on 2026-08-13, 08-14 or 08-15**; and one post-mortem confirmation is thin evidence. The Bas Uélé
term is damped by construction — an undetected-chain multiplier of 4 on a 0.002 provincial share,
so it contributes ~32% of CAR's four-week hazard, with Ituri (36%) and Haut-Uélé (30%) supplying
the rest.

Weak surveillance gives CAR the lowest detection probability but the **highest `q` = 0.38** — an
importation would most likely be recognised only after onward spread — which is why CAR's
`local_transmission` at +4 (0.0172) is **third-highest of all neighbours** despite a joint-third
importation probability. Fanelli et al. independently name CAR among the three largest readiness
gaps on the continent. CAR is Priority 2 with WHO regional deployments ongoing.

### Kenya (imported +4 = **0.04**, local +4 = **0.01**)

**Up from 0.03, on exposure alone.** Second-order neighbour (no DRC land border; §2). Exposure is
(i) long-range: Nairobi is one of WHO's four active logistics hubs for this response and the
**responder-exportation pathway is realized twice** (France 2026-06-24, Germany medevac
2026-07-12), and (ii) via Uganda's northern-corridor road and air links. Countervailing and strong:
WHO assessed Kenya's designated isolation units and finalised SOPs **specifically for an importation
event** (2026-07-12), and Kenya completed a repeat readiness assessment (2026-08-02). Priority 2.
Its Ituri coefficient is trimmed 7% (0.0140 → 0.0130) to keep it below the first-order neighbours;
high detection → `q = 0.17`.

### Republic of the Congo (imported +4 = **0.03**, local +4 = **0.01**)

**Up from 0.02.** The riverine channel firmed on two counts. **Tshopo** added a **seventh affected
health zone (Tshopo health zone, INSP N°091 for 2026-08-13)** and reconfirmed in
**Makiso-Kisangani on 2026-08-14**, taking the province to 13 confirmed cases and 6 deaths; INSP
flags Kisangani as raising "the risk of urban, riverine and air-borne spread", the Congo River route
runs Kisangani → Mbandaka → Kinshasa, and Brazzaville faces Kinshasa. A **confirmed Ebola death
occurred on a boat that had left Kisangani between 19 and 21 July**, and 85 river shipowners and
river-commissariat actors have been trained under the "River without Ebola" project. **Bas Uélé**
adds a second river channel — the Uele drains to the Ubangi and thence to the Congo — carrying a
0.1500 × 10⁻³ coefficient. Against that: Tshopo's PoE network is the country's weakest at **7 of 20
activated (35.0%)** with reporting completeness 57.1%, Kinshasa remains unaffected, and the absolute
case counts are tiny. Priority 2. `q = 0.30`.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

**Unchanged.** Priority 1B, with WHO regional deployments ongoing. Its only DRC frontier is with
**South Kivu** (the Uvira–Bujumbura axis), and South Kivu is now **78 days without a confirmed case
with no active contact at all** — the exposure that mattered most for Burundi has closed out. Its
North Kivu coefficient is cut 33% (0.0300 → 0.0200) because that province's surge is at its far
northern end, four provinces' width from Bujumbura by land. `q` is raised **0.25 → 0.27** because
Fanelli et al. name Burundi among the three largest continental readiness gaps and the repo records
**no repeat readiness assessment** for it. Net: flat at 0.02.

### Tanzania (imported +4 = **0.01**, local +4 = **0.01**)

**Unchanged.** Lake Tanganyika / Kigoma exposure runs to South Kivu and Tanganyika provinces —
South Kivu closed out, Tanganyika never affected. Secondary exposure via Rwanda/Burundi/Uganda.
Its Ituri, North Kivu and Tshopo coefficients are trimmed slightly for the South Kivu closure, so
the +12.6% exposure growth does not push it across the 0.015 rounding boundary. Priority 2;
completed a repeat readiness assessment. `q = 0.26`.

### Zambia (imported +4 = **0.01**) and Angola (imported +4 = **0.01**)

Both border DRC only in the far south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda), with
no affected province adjacent and no confirmed case anywhere near. Priority 2; both completed
repeat readiness assessments (Angola 2026-07-19, Zambia 2026-08-02). Zambia ranks marginally above
Angola on the Kasumbalesa long-haul trucking corridor (**structural prior**); their unrounded +4
values (0.0127 and 0.0120) preserve the ordering although both round to 0.01. Angola gains a small
Bas Uélé coefficient because Bas Uélé feeds the Ubangi–Congo river system that reaches Angola's
Kongo Central frontier.

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.11 (.1080) | 0.20 (.1981) | 0.28 (.2835) | **0.36** (.3639) | 0.01 (.0023) | 0.01 (.0111) | 0.03 (.0258) | 0.04 (.0433) |
| **South Sudan** | 0.04 (.0390) | 0.07 (.0738) | 0.11 (.1091) | **0.14** (.1448) | 0.01 (.0019) | 0.01 (.0094) | 0.02 (.0227) | 0.04 (.0394) |
| **Rwanda** | 0.01 (.0137) | 0.03 (.0263) | 0.04 (.0396) | **0.05** (.0536) | 0.01 (.0003) | 0.01 (.0018) | 0.01 (.0044) | 0.01 (.0077) |
| **Central African Republic** | 0.01 (.0138) | 0.03 (.0264) | 0.04 (.0396) | **0.05** (.0533) | 0.01 (.0008) | 0.01 (.0040) | 0.01 (.0098) | 0.02 (.0172) |
| **Kenya** | 0.01 (.0093) | 0.02 (.0179) | 0.03 (.0268) | 0.04 (.0362) | 0.01 (.0002) | 0.01 (.0012) | 0.01 (.0030) | 0.01 (.0052) |
| **Republic of the Congo** | 0.01 (.0071) | 0.01 (.0136) | 0.02 (.0205) | 0.03 (.0277) | 0.01 (.0003) | 0.01 (.0016) | 0.01 (.0040) | 0.01 (.0071) |
| **Burundi** | 0.01 (.0057) | 0.01 (.0109) | 0.02 (.0163) | 0.02 (.0221) | 0.01 (.0002) | 0.01 (.0012) | 0.01 (.0029) | 0.01 (.0051) |
| **Tanzania** | 0.01 (.0037) | 0.01 (.0071) | 0.01 (.0106) | 0.01 (.0144) | 0.01 (.0001) | 0.01 (.0007) | 0.01 (.0018) | 0.01 (.0032) |
| **Zambia** | 0.01 (.0032) | 0.01 (.0062) | 0.01 (.0094) | 0.01 (.0127) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0015) | 0.01 (.0027) |
| **Angola** | 0.01 (.0031) | 0.01 (.0059) | 0.01 (.0089) | 0.01 (.0120) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0015) | 0.01 (.0027) |
| **ANY_NEIGHBOUR** | 0.19 (.1926) | 0.34 (.3382) | 0.46 (.4637) | **0.57** (.5706) | 0.01 (.0064) | 0.03 (.0319) | 0.08 (.0750) | 0.13 (.1268) |

**Comparison with the prior runs** (`imported_case` at +4; same source country and same ten
neighbours since 2026-08-04, so directly like-for-like):

| neighbour | 07-28 | 08-04 | 08-11 | **08-18** |
|---|---|---|---|---|
| Uganda | *(source)* | 0.33 | 0.36 | **0.36** |
| South Sudan | 0.22 | 0.10 | 0.16 | **0.14** |
| Rwanda | 0.08 | 0.07 | 0.04 | **0.05** |
| Central African Republic | 0.02 | 0.02 | 0.04 | **0.05** |
| Kenya | 0.05 | 0.03 | 0.03 | **0.04** |
| Republic of the Congo | 0.02 | 0.02 | 0.02 | **0.03** |
| Burundi | 0.03 | 0.03 | 0.02 | **0.02** |
| Tanzania | 0.02 | 0.02 | 0.01 | **0.01** |
| Zambia / Angola | 0.01 | 0.01 | 0.01 | **0.01** |
| **ANY_NEIGHBOUR** | 0.40 | 0.52 | 0.56 | **0.57** |

`ANY_NEIGHBOUR` imported +4 rises only 0.56 → **0.57** and local +4 0.12 → **0.13**. The +12.6%
larger four-week case exposure is very nearly cancelled at the top of the table by an eighth zero
week for Uganda and by the far-north Ituri corridor going quiet; the movement this run is
**horizontal**, spreading risk from the Uganda/South Sudan pair toward the western and southern
neighbours (CAR, Republic of the Congo, Kenya, Rwanda) as the outbreak's geographic centre of
gravity broadens.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by construction:
  `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.11 ≤ 0.19 ≤ 0.23; +2 0.20 ≤ 0.34 ≤ 0.40; +3 0.28 ≤ 0.46 ≤ 0.57;
  +4 0.36 ≤ 0.57 ≤ 0.72. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.03 ≤ 0.08 ≤ 0.13; +4 0.04 ≤ 0.13 ≤ 0.17. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches the spec and
  the three prior files exactly; `days_from_anchor` = `horizon_date − anchor_date` in every row
  (8/15/22/29); every `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = **0.549**, P(observe zero) = **0.578**, observed zero; Uganda
  post-2026-06-21 window E = **0.586**, P(observe zero) = **0.556**, observed zero. ✔

All checks are executed inside `forecasts/spread/2026-08-18_spillover_model.py`, which re-reads the
CSV it has just written and asserts each condition.

---

## 7. What changed since the 2026-08-11 prior, and why

1. **Bas Uélé became the sixth affected province (INSP N°090, reporting day 2026-08-12)** — the DRC
   province that borders CAR. A sixth source column with an undetected-chain multiplier (m = 4) is
   added, and **CAR rises 0.04 → 0.05**. Damped hard because the single Buta case is a post-mortem
   confirmation with no known route, sits far from the CAR frontier, and has had no successor in
   three days.
2. **South Sudan cut 0.16 → 0.14.** Haut-Uélé's absolute burden rose 51.6% in eight days, but every
   confirmation is in the interior Wamba–Isiro–Pawa–Boma Mangbetu belt; the **South Sudan border
   belt (Aba, Faradje, Dungu) is still unaffected**, the affected-zone count is frozen at 6/13 since
   2026-08-05 and Gombari has not reconfirmed. Meanwhile **Ariwara turned `silent` (24 days)** and
   **Mahagi has been quiet since 2026-07-27**, narrowing the Ariwara–Aru–Mahagi channel onward to
   Eastern Equatoria. Haut-Uélé coefficient held; Ituri coefficient cut 17%.
3. **Uganda held at 0.36.** Exposure +12.6% and North Kivu's share up (Beni–Kasindi live, Beni
   supplying 51.3% of the province's death alerts) offset by an **eighth consecutive zero-importation
   week** (rule-of-three ceiling 9.5 → 7.7 × 10⁻⁴ per case), Ariwara/Mahagi quiescence and the
   inauguration of the **80-bed Kasenyi ETC (2026-08-09)** on the DRC side of the Lake Albert
   crossing. Ituri coefficient −14%, North Kivu coefficient +7%.
4. **Rwanda raised 0.04 → 0.05, Burundi held at 0.02.** North Kivu's share rose 12.8% → 17.1%, but
   the surge is in Katwa/Butembo/Beni — the northern, Uganda-facing belt — while **Lubero has been
   quiet since 2026-08-02** and Goma's episode is still `ended` (82 days). Both countries' North Kivu
   coefficients are cut (Rwanda −11%, Burundi −33%) to reflect that geography, and the **South Kivu
   cluster is closed out** (78 days, **no active contacts** as of 2026-08-15), collapsing the cluster
   term from [10, 4, 1, 0.5] to [2, 0.5, 0.2, 0.1].
5. **Republic of the Congo raised 0.02 → 0.03.** Tshopo added a seventh health zone (2026-08-13) and
   reconfirmed in Makiso-Kisangani (2026-08-14), and Bas Uélé adds a second river channel into the
   Ubangi–Congo system.
6. **Kenya raised 0.03 → 0.04** on exposure alone, with its Ituri coefficient trimmed 7% to hold it
   below the first-order neighbours.
7. **Damping exponent raised 0.45 → 0.70** because the prior run under-projected the realized week by
   8.7% and the last three weekly ratios (1.008, 1.072, 1.136) are accelerating.
8. **`q_i` raised for Burundi only** (0.25 → 0.27): Fanelli et al. name South Sudan, Burundi and CAR
   as the three largest continental readiness gaps, and the repo records no repeat readiness
   assessment for Burundi.
9. **Anchor convention.** No reconciliation was needed this week: INSP N°093's reporting day
   (2026-08-15) and the CSV row label coincide.
10. **Method unchanged otherwise** — same hazard structure, same `g_k`, same floor, same aggregation.
    Continuity is deliberate: the revisions above are driven by data, not by re-specification.

---

## 8. Leading indicators to watch

1. **A confirmed case in Haut-Uélé's border belt — Aba, Faradje, Dungu, Watsa or Niangara.** This is
   still the single most informative event for South Sudan and would justify roughly doubling its
   hazard within a week. Watch also whether the **providers' strike** spreads and whether Haut-Uélé's
   PoE activation moves off ~26%.
2. **A second confirmed case in Bas Uélé, especially on the Aketi–Bondo–Ango axis.** One more Buta
   case would confirm a chain rather than a stray introduction; a case in the northern belt would
   move CAR up materially and lift the Republic of the Congo. Conversely three quiet weeks in Bas
   Uélé would reverse most of CAR's increment.
3. **A confirmed case in Uganda.** Watch Ugandan alerts from the West Nile districts (Arua, Zombo,
   Nebbi, Yumbe), Ntoroko/Hoima on Lake Albert, and Kasese on the Kasindi corridor; the mobile
   laboratories at **Bwera and Arua** are where it would first be confirmed. A case there roughly
   doubles Kenya's and Rwanda's second-order hazards as well.
4. **Whether Aru, Tchomia and Mahagi keep confirming.** Aru's case fatality (6 of 7) means its cases
   are still found mainly post-mortem. If Ariwara and Mahagi reach 42 days silent while Aru also
   stops, Uganda's and South Sudan's Ituri channel should be cut hard; renewed confirmation in
   Mahagi or Ariwara would reverse this run's cut.
5. **Whether Uganda relaxes its border measures now that its outbreak is over.** Reopening official
   crossings would restore the medical-referral and trucking pathways that produced all 15 of its
   importations — the single largest upside risk in this forecast. WHO last recorded the temporary
   restrictions in place on 2026-07-19; the repo has no confirmation either way since.
6. **North Kivu's direction of travel.** A confirmed case south of Lubero (Kirumba, Kayna,
   Kanyabayonga) or in Goma, Nyiragongo or Karisimbi would be a step change for Rwanda and would
   invalidate this run's cut to its North Kivu coefficient. North Kivu's case fatality (70.0%) falling
   back toward Ituri's would be the reassuring counterpart, indicating detection is catching up.
7. **Any positive result from South Kivu's Katana isolation ward** (7 suspected cases at the anchor),
   or a confirmed case in Bukavu, Uvira, Kadutu or Ibanda, would raise Rwanda and Burundi by a large
   factor; continued negatives close the file.
8. **DRC weekly incidence and PoE integrity.** Two consecutive weeks below ~550 confirmed cases would
   cut every hazard proportionally; >800/week would raise them. Watch the providers' strike, Ituri's
   1-of-11 strategic sites, the 2.78% screening-refusal rate in North Kivu, and the fraction of
   intercepted bodies actually swabbed (3 of 4 on 2026-08-15).
9. **Kisangani and the river.** A confirmed case downstream of Kisangani (Basoko, Bumba, Lisala,
   Mbandaka) would move the Republic of the Congo sharply and would also lift Angola.
10. **Another responder exportation** after France and Germany — would argue for raising Kenya
    specifically, as the dominant regional aviation and humanitarian-logistics hub.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named in-repo
  evidence (which health zones are active and when they last confirmed a case, provincial daily
  splits, WHO's named corridors, WHO/Africa CDC priority tiers, PoE activation rates, alert handling
  and traveller volumes) and by web-sourced *structural* facts (the DTM mobility network is sparse
  and highly unequal; neighbours carry ~85% of continental importation risk), but the repository
  contains **no quantitative bilateral cross-border flow data**. This is the largest single source of
  error, and the weights and the overall scale are only jointly identified by the two Uganda
  calibration brackets.
* **The Bas Uélé multiplier (m = 4) is the least-supported new parameter in this run.** It rests on a
  single post-mortem confirmation with no established route in a province with no laboratory. If Buta
  turns out to be an isolated importation from Haut-Uélé that was promptly contained, CAR's 0.05 is
  too high by roughly a third; if Bas Uélé is in fact seeded, it is too low by more.
* **South Sudan's cut may be premature.** Haut-Uélé's case count grew 51.6% in eight days; I have held
  its coefficient flat on the argument that the growth is interior rather than frontier-bound. That
  argument fails the moment a border-belt zone confirms — the province's six affected zones went from
  four to six inside a fortnight in late July, so its frontier is not far in epidemiological time.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese medical
  referral into Kampala plus the trucking route) may be *sui generis*. The forecast is bracketed
  between the early rate (1.4 × 10⁻² per source case) and the post-closure rule-of-three ceiling
  (≤ 7.7 × 10⁻⁴), a factor of ~18; I sit near the lower bracket for Uganda and well below it for
  everyone else, but the choice within that range moves Uganda's +4 value between roughly 0.09 and
  0.85.
* **Uganda's own number is regime-dependent.** 0.36 blends a "corridor tight" regime (screening at 32
  points, PLFs, mobile border laboratories, eight weeks of zeros, the Kasenyi ETC now open) with a
  "corridor leaky" regime (the May–June pattern). If Uganda stands down its response after the
  end-of-outbreak declaration, the leaky regime dominates and 0.36 is too low; if the measures
  persist, it is too high.
* **My Rwanda/South Sudan ratio is higher than the published model's.** The recalibrated stochastic
  study reported in search snippets puts Rwanda at ~8% of South Sudan's whole-outbreak importation
  probability; mine is 36% at four weeks. My South Sudan value compounds to roughly their figure, so
  the disagreement is concentrated in Rwanda, where my North Kivu term may still be too generous
  given that the surge sits 250–350 km from the Rwandan frontier. Flagged, not adjusted further,
  because I cannot read their method.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. Low-capacity neighbours (CAR, South Sudan) have a lower probability of
  the *observed* event but a higher probability of an *undetected* importation seeding transmission.
  I capture this by raising `q_i`, but crudely — and it means the `imported_case` column
  systematically understates true importation for exactly the countries where a missed importation
  would be worst. Note that **PoE screening in DRC has never detected a confirmed case** (WHO,
  2026-08-02) despite ~250 000–300 000 daily movements at ~98% screening coverage.
* **Confirmed cases understate true prevalence.** North Kivu's 70.0% case fatality, Aru's 85.7%, the
  dominance of community deaths in the daily confirmations (33 of 33 on 2026-08-15) all imply real
  infectious prevalence well above the confirmed count, so every hazard is biased low if the
  ascertainment fraction holds. Against this, the 2026-07-22 harmonisation and the 2026-08-15
  footnote correcting an omitted Makiso-Kisangani case show the series can also jump for purely
  administrative reasons.
* **The damping exponent is fitted to one week's error.** Raising it 0.45 → 0.70 corrects an 8.7%
  under-projection, but the weekly series has been noisy enough (1.008 then 1.136) that the "true"
  growth rate is not identified from five points. A flat four weeks would make every number here
  ~10% too high.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin
  empirical base: one seeding event in 15 importations (Uganda 2026), zero in four (Uganda 2019),
  two of three (West Africa 2014). The `local_transmission` column therefore carries wide
  uncertainty and most of it sits on the 0.01 reporting floor.
* **`ANY_NEIGHBOUR` independence** is an approximation; a DRC surge correlates all ten hazards, so
  the true aggregate distribution is more dispersed than the product implies — most importantly
  between Uganda and South Sudan, which share the Aru/Ariwara channel.
* **Non-epidemiological shocks are not modelled:** armed-group escalation in Ituri/North Kivu, the
  escalation of the **already-realized providers' strike**, funding interruption, or a
  mass-displacement event across any frontier would each invalidate the corridor coefficients within
  days.
