# Cross-border BDBV spillover-risk forecast — 2026-08-11

**Forecast date:** 2026-08-11 (Tuesday)
**Source (affected) country:** **DRC only.** The task framing named "DRC + Uganda", but the
repository is unambiguous that Uganda's Ministry of Health **declared its outbreak over on
2026-07-28**, and WHO's external situation report 12 (data as of 2026-08-02) records the full
42 days elapsed since Uganda's last confirmed case of 2026-06-21. Per the standing instruction
to adjust the set if the affected set changes, Uganda stays out of the source set and remains a
**forecast target** at risk of *re*-introduction (see §2). This matches the 2026-08-04 run.
**Anchor:** **2026-08-07 — 4 209 cumulative laboratory-confirmed cases and 1 916 confirmed
deaths in DR Congo** (INSP situation report N°085 for the **reporting day of 7 August 2026**;
independently corroborated by Africa CDC executive situation brief No. 82 for the reporting
date of 7 August 2026, which gives 4 209 / 1 916 / 828 recoveries — both recorded in
`data/spread-summaries/spread_summary.json`). See the reconciliation note in §2.
**Horizons:** weekly WHO AFRO / INSP reporting week-endings, **Sunday** — verified: all twelve
`AfroWHO` report dates in `data/context-summaries/context_summary.json` (2026-05-18 …
2026-08-02) are Sundays. +1 = 2026-08-16 (9 d from anchor), +2 = 2026-08-23 (16 d),
+3 = 2026-08-30 (23 d), +4 = 2026-09-06 (30 d). Probabilities are **cumulative**.
**Output:** `forecasts/spread/2026-08-11_full.csv` (88 rows = 10 neighbours × 2 events ×
4 horizons + 8 `ANY_NEIGHBOUR` rows).
**Model script:** `forecasts/spread/2026-08-11_spillover_model.py` — reproduces the CSV and
prints every diagnostic quoted below, including the falsification checks and the full
self-check.
**Prior runs:** `forecasts/spread/2026-08-04_full.csv` and `2026-07-28_full.csv` with their
reasoning files — used as priors and compared against throughout; §7 lists every place my view
changed and why, and §0 records how the priors are tracking.

---

## 0. How the prior forecasts are tracking

| prior run | horizon | horizon date | forecast | outcome at this anchor |
|---|---|---|---|---|
| 2026-07-28 | +1 | 2026-08-02 | `ANY_NEIGHBOUR` imported 0.11 | **no importation anywhere** ✔ |
| 2026-07-28 | +2 | 2026-08-09 | `ANY_NEIGHBOUR` imported 0.21 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 | 2026-08-09 | `ANY_NEIGHBOUR` imported 0.16; Uganda 0.09 | **no importation anywhere** ✔ |

Not a single laboratory-confirmed BDBV case has been detected in **any** neighbouring country.
WHO's external situation report 12 (data as of 2026-08-02) states explicitly that **"no new
international spread was detected during the reporting period"**, and a scan of all four summary
files for every neighbour name returns no importation, suspected case or alert in any of them.
The low-probability side of the forecast has been correct three times running, which is the
expected behaviour for a rare event — it is weak evidence, but it does accumulate, and §3(d)
carries it as an explicit falsification constraint.

The prior run's **source-pressure projection also tracked well**: it projected 573 confirmed
cases for the week ending 2026-08-09; the realized/imputed figure is **≈ 570** (0.5% error).
That is why the damping construction in §3(a) is carried over unchanged.

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases/deaths; weekly incidence; growth fit; anchor | 2026-08-07 (row labelled 2026-08-08 — see §2) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP sitrep series (INRB-UMIE/BDBV2026-Data) | 2026-08-08 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 831 contacts, 5 465 travellers screened, 0 contacts under follow-up | dashboard as of 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case 2026-06-21; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, Uganda `ended`); 53 affected health zones with per-zone last-confirmed-case dates; daily provincial splits; border adjacency of affected zones; realized exportation pathways (Uganda, France, Germany) | INSP 2026-08-07 / AfricaCDC 2026-08-07 / WHO 2026-08-02 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels; WHO/Africa CDC preparedness tiering; named cross-border corridors; traveller volumes at points of entry; PoE alert handling; Bas-Uélé readiness; Niania-axis seeding | INSP 2026-08-07 / AfricaCDC 2026-08-07 / WHO 2026-08-02 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation and screening by province; Haut-Uélé axis closure and quarantine centre; Uganda PoE measures and travel restrictions; South Kivu cantonment; PoE degradation and assaults | INSP 2026-08-07 / WHO 2026-08-02 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** — Phase I candidate evaluation under way in the UK and Canada only; PARTNERS/EBO-PEP trials in Ituri; Ituri/North Kivu bed occupancy | WHO 2026-08-02 / INSP 2026-08-07 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-08-11 | negative-binomial offspring distribution for EVD: R = 0.95, dispersion **k = 0.18**, 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-08-11 | branching-process framework for P(onward transmission \| introduction); introduction-specific reproduction numbers (**travellers R = 2.9**, evacuated patients R = 0.05, **locally acquired under control R = 0.3**); dispersion sensitivity k = 0.1 / 1 / 10; immediate- vs delayed-control contrast |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | 2026-08-11 | **method**: Poisson "≥1 importation" formulation on a per-traveller rate — ~1 importation per 23 000 travellers (90% UI 13 000–54 000) leaving the North Kivu/Ituri outbreak region. Used only as an order-of-magnitude sanity bound (see §3(d)); *not* transferable to DRC's PoE counts, which are dominated by short-range circulation inside the affected provinces |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak* | https://www.evmodelers.org/publication/26fanimp/ | 2026-08-11 | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural finding that **neighbouring countries account for ~85% of estimated continental risk** |
| Network-based modelling of BDBV importation and spread in Uganda using IOM DTM flow data (medRxiv preprint) | https://www.medrxiv.org/content/10.64898/2026.06.22.26356210v2 | 2026-08-11 | structural priors on corridor heterogeneity: DTM mobility network is **sparse (density 0.11) and highly unequal (Gini 0.67, modularity 0.5)** — i.e. importation risk concentrates in a few crossings; Sobol analysis finds **biological parameters dominate mobility parameters** for outbreak size, which is why my `q_i` term is separated from the corridor term |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-08-11 | historical spillover precedent: **Nigeria 2014** (imported traveller → 20 cases, onward transmission established), **Mali 2014** (8 cases), **Senegal 2014** (1 case, no secondary cases); **Kivu 2018–2020** (~3 481 cases) → **4 imported cases into Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, DRC 2012) exported nothing |

**External cross-check, not used to set any number.** Searches surfaced a Lancet Infect Dis
stochastic modelling study of this outbreak
(https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext, paywalled;
SSRN preprint 403s), its accompanying commentary
(https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00352-X/fulltext, 403) and an
Epistorm international-dissemination report
(https://epistorm.github.io/EBV2026/report_03_international.html, not machine-readable). The
search snippets report **whole-outbreak** importation probabilities ordered
Uganda ≫ South Sudan ≫ Rwanda > Burundi. My ranking agrees, and my **ratio** South Sudan /
Uganda (0.16 / 0.36 = 0.46) is close to theirs (0.47) — but their figures are for a far longer
horizon and **none of my numbers is taken from them**.

---

## 2. Frame

### The source set: Uganda is not a source

`spread_summary.json` records **Uganda's status as `ended`**, `first_case_date` 2026-05-15,
`last_confirmed_case_date` 2026-06-21. Africa CDC executive situation brief No. 71 (reporting
date 2026-07-27, published 2026-07-28) states that *"Uganda's Ministry of Health declared the
outbreak over on 28 July 2026"*; briefs No. 74–82 (reporting dates 2026-07-30 → 2026-08-07) each
repeat it and retain Uganda's 20 confirmed cases / 2 deaths / 18 recoveries **only as historical
cumulative totals for continental reporting**, with no patient in isolation and no contact under
follow-up. WHO's external situation report 12 (data as of 2026-08-02) records **42 days elapsed**
since the last confirmed case. Uganda's own dashboard
(`numerical_data_uganda_numerical_values.csv`, as of 2026-07-28) shows 0 active contacts, 0
current admissions and zero new confirmed cases on every day from 2026-06-22 onward.

`spread_summary.json` records **DRC as `active`**: **53 affected health zones of 140** across
five provinces (Ituri 28/36, North Kivu 12/34, Haut-Uélé 6/13, Tshopo 6/23, South Kivu 1/34) as
of INSP N°085 for 2026-08-07.

**Therefore `source_countries` = `DRC`** (single value, no `;`), and Uganda is a forecast target.
Any confirmed case in Uganda now constitutes a **re-introduction**.

### Anchor reconciliation

`data/processed/DRC_numerical_data_daily.csv` carries 4 209 / 1 916 on a row labelled
**2026-08-08**, and the series metadata gives `latest_date` 2026-08-08. But INSP situation report
N°085 gives those exact figures for the **reporting day of 7 August 2026**, and Africa CDC ESB
No. 82 independently gives 4 209 confirmed / 1 916 deaths / 828 recoveries for the **reporting
date of 7 August 2026**. The 2026-08-08 label is the *publication* date. Per the instruction to
prefer the more authoritative source and reconcile on matching dates, the anchor is
**2026-08-07**. (The same file is also missing the 2026-08-05 value of 4 053 and the 2026-08-06
value of 4 120, and its 2026-08-06 row contains 5/53/3 — daily-new values misparsed into
cumulative columns. The model drops non-monotone rows and takes the daily provincial splits from
the situation-report text in the summaries instead.)

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment below
is evidence-based or explicitly labelled a structural prior.*

**On Kenya.** Kenya has no land border with DRC; it entered the set as a neighbour of Uganda.
With Uganda no longer a source, a strict reading would drop it. I **retain** it, flagged as a
*second-order* neighbour, for the same two reasons as the previous run: dropping a country
between runs breaks comparability with both prior CSVs, and its exposure is real and
repo-documented (Nairobi is an active WHO logistics hub; WHO assessed Kenya's designated
isolation units and finalised SOPs *specifically for an importation event* on 2026-07-12; Kenya
completed a repeat readiness assessment reported 2026-08-02). Its probabilities sit in the lower
half of the differentiated group precisely because it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24, an ALIMA intensive-care physician who had worked
  five weeks in Bunia; recovered and discharged 2026-07-04, no secondary transmission, all five
  flight contacts completed 21-day follow-up) and **Germany** (medevac of a US humanitarian
  logistics worker infected in Bunia to Frankfurt University Hospital, 2026-07-12) appear as
  country-level records in `spread_summary.json` but are **not land-border neighbours** and are
  excluded per spec. They are used only as evidence that the responder-travel exportation pathway
  is *realized*, which informs Kenya's coefficients.
* **Ethiopia** is on WHO's Priority 2 list in the repo but borders neither DRC nor any affected
  country, and is excluded.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk to
  neighbours only; it contains no forecast for the affected country itself.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process
establishment** term — the same structure as the 2026-08-04 run, so the two are directly
comparable. Script: `forecasts/spread/2026-08-11_spillover_model.py`.

### (a) Source pressure

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in
`DRC_numerical_data_daily.csv`:

| week ending | 05-31 | 06-07 | 06-14 | 06-21 | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 216 | 229 | 258 | 240 | 256 | 320 | 339 | 460 | 839 | 540 | **≈ 570** |
| adjusted for fit | | | | | | | | | **538** | 540 | 570 |

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North Kivu
provincial databases (+369 confirmed in one day, footnoted by INSP as not reflecting 24-hour
notifications only); that day is replaced by the week's median daily count (68) for the trend fit,
giving 538. The week ending 2026-08-09 is incomplete at the anchor: realized daily confirmations
for 2026-08-03…07 are **72, 99, 80, 67, 89** (= 407 over five days, INSP N°081–085 / Africa CDC
ESB No. 78–82); the two unobserved days are imputed at the five-day mean (81), giving 570.

**The epidemic is flat-to-slightly-rising.** Weekly ratios over the last three weeks are
538/460 = 1.170, 540/538 = 1.004 and 570/540 = 1.056. A log-linear fit to the five adjusted weeks
2026-07-12 → 2026-08-09 gives a weekly growth ratio of **1.127**, damped by an exponent of 0.45 →
**1.055**. The damping exponent is carried over unchanged because it produced a 0.5% error last
week (§0); its justification is unchanged: the recent ratios are decelerating from the mid-July
surge, response capacity keeps scaling (860 CT/CTE beds installed in Ituri, 69.2% occupied on
2026-08-07), while WHO (2026-08-02) still describes the outbreak as **"in an expansion phase"**
and as **the largest BDBV outbreak ever recorded and the second largest Ebola outbreak in history
after the 2013–2016 West Africa epidemic**.

Projection: **601, 635, 670, 707** confirmed cases in weeks +1…+4. The two days between the
anchor and the +1 week (2026-08-08/09, ≈ 163 cases) are added as a partial bucket feeding the +1
hazard, since they are already spent. **Total four-week exposure = 2 776 confirmed cases**
(against 2 514 in the prior run, +10%).

### (b) Province split of the source pressure — the largest change this run

Realized daily provincial splits of new confirmations, from the situation-report text:

| reporting day | Ituri | North Kivu | Haut-Uélé | Tshopo | S. Kivu | source |
|---|---|---|---|---|---|---|
| 2026-08-04 | 85 | 10 | 4 | 0 | 0 | INSP N°082 |
| 2026-08-05 | 70 | 11 | 7 | 1 | 0 | INSP N°083 (laboratory positives) |
| 2026-08-06 | 42 | 11 | 13 | 1 | 0 | INSP N°084 |
| 2026-08-07 | 73 | 12 | 4 | 0 | 0 | INSP N°085 |
| **total** | **270 (78.5%)** | **44 (12.8%)** | **28 (8.1%)** | **2 (0.6%)** | **0** | |

Against the prior run's +1 shares (Ituri 0.700, North Kivu 0.252, Haut-Uélé 0.046, Tshopo 0.002)
this is **a reversal on two of the three axes that matter**:

* **North Kivu's surge has moderated.** Its share of new confirmations fell from **31.0%** on
  2026-08-02 to **12.8%** over 2026-08-04…07. (Its absolute level is still historically high —
  INSP records week 31 as North Kivu's highest week of the outbreak with 101 cases after 82 in
  week 30 — but it is no longer taking share.)
* **Haut-Uélé has re-accelerated sharply.** Its share rose from 1.7% (2026-08-02) to 8.1%, and its
  cumulative went **61 → 74 → 87 → 91 confirmed cases between 2026-08-02 and 2026-08-07 (+49% in
  five days)**, with **13 new confirmed cases on 2026-08-06 alone**. This directly reverses the
  deceleration on which the prior run cut South Sudan.
* **Ituri is back to dominating** (78.5% of the day's confirmations; 87.1% of cumulative cases).

Shares used, continuing Haut-Uélé's rise mildly (**structural prior**):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.770 | 0.760 | 0.750 | 0.742 |
| North Kivu | 0.132 | 0.136 | 0.140 | 0.143 |
| Haut-Uélé | 0.088 | 0.094 | 0.100 | 0.105 |
| Tshopo | 0.010 | 0.010 | 0.010 | 0.010 |
| South Kivu | 0.000 | 0.000 | 0.000 | 0.000 |

### (c) The South Kivu exposure cluster, now decaying

South Kivu has recorded **no confirmed case since 2026-05-29** (Africa CDC, 2026-08-05: "no new
confirmed case for 57 days"), so a confirmed-case-only formulation would score Rwanda's and
Burundi's Bukavu-axis exposure at zero. The cluster is still live but **materially weaker than
last week**: INSP N°078–083 (2026-07-31 → 2026-08-05) report 78 contacts listed, 23 discharged,
**55 under follow-up all seen (100%), of whom 44 in cantonment**, described as *"contacts of a
confirmed death imported from Tshopo Province"*, and **17 suspected cases managed at transit
centres (Katana 8, Kadutu 5, Miti-Murhesa 4)** on 2026-08-05 — but the province has now analysed
**300 samples cumulatively for 3 positives** (all dating from May) and the five samples of
2026-08-05 were **all negative**, and the 21-day follow-up window from ~2026-07-31 expires
~2026-08-21, i.e. inside horizon +2.

Confirmed-case-equivalents entering the hazard through the South Kivu column are therefore
tapered much faster than last week: **C = [10, 4, 1, 0.5]** over +1…+4 (prior run: [25, 12, 4, 2]).
The magnitude is a **structural prior**; the existence, size, location and all-negative sample
record are in-repo facts. This is the main reason Rwanda and Burundi come *down* this run.

### (d) Importation hazard

For neighbour *i* in week *w*:

```
Lambda_i(w) = sum_p c_ip * cases_p(w)  +  c_i,SouthKivu * C(w)
P(imported_case by +k) = 1 - exp( - sum_{w<=k} Lambda_i(w) )
```

`c_ip` is a single **corridor coefficient**: detected importations into *i* per confirmed case in
DRC province *p*. It bundles corridor movement intensity × P(travelling while infectious) ×
(1 − point-of-entry interception) × P(the importation is laboratory-confirmed and reported).
Coefficients (×10⁻³, i.e. **importations per 1 000 confirmed cases**; **bold** = changed this run):

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | South Kivu |
|---|---|---|---|---|---|
| **Uganda** | **0.1800** | **0.1480** | **0.0170** | 0.0064 | 0.0159 |
| **South Sudan** | **0.0600** | 0.0033 | **0.1850** | 0.0065 | 0 |
| **Rwanda** | 0.0079 | **0.0720** | 0 | 0.0026 | 0.0922 |
| **Burundi** | 0.0045 | **0.0300** | 0 | 0.0045 | 0.1356 |
| **CAR** | 0.0084 | 0 | **0.0800** | **0.0900** | 0 |
| **Kenya** | **0.0140** | 0.0100 | **0.0040** | 0.0033 | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | **0.0140** | **0.1700** | 0.0065 |
| **Tanzania** | 0.0042 | **0.0120** | 0 | 0.0042 | 0.0504 |
| **Zambia** | 0.0037 | **0.0072** | 0 | 0.0037 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0041 |

**Calibration — Uganda's row remains the only empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC accumulated
  ~1 040 confirmed cases between Uganda's first case (2026-05-15) and its last (2026-06-21) —
  1.4 × 10⁻² importations per DRC confirmed case, reflecting an exceptional pathway (routine
  Congolese medical referral from Ituri into Hoima/Kampala plus the DRC–Uganda trucking route)
  *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **3 161** DRC confirmed cases added between 2026-06-22 and the
  anchor, Uganda recorded **zero** importations → **≤ 9.5 × 10⁻⁴ per case** by the rule of three
  (tighter than last week's 1.1 × 10⁻³, because the window is a week longer).

Uganda's coefficients are set so that the model is **not falsified** by that zero: expected 0.539
importations over the post-closure window, **P(observe zero) = 0.583**.

**Zero-history constraint.** Nine neighbours other than Uganda × 4 209 DRC confirmed cases have
produced **zero** detected importations to date. The chosen coefficients imply a total historical
expectation of **0.509** across those nine, i.e. **P(observing zero) = 0.601** — consistent with
the record, so the parameters are not falsified by it. Per-neighbour historical expectations
(printed by the script): South Sudan 0.238, Rwanda 0.062, Kenya 0.056, CAR 0.039, Burundi 0.030,
Rep. of the Congo 0.030, Tanzania 0.021, Angola 0.017, Zambia 0.017.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (~3 481 cases, ~23 months) produced
**4 imported cases into Uganda and zero into every other neighbour** — ~1.1 × 10⁻³ imported cases
per source case into the single most-connected neighbour and effectively zero elsewhere. My
forward coefficients sit in the same order of magnitude for Uganda and well below it for everyone
else, which is appropriate given that this outbreak's epicentre sits directly on the Uganda
frontier.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23 000 travellers
leaving the North Kivu/Ituri outbreak region. DRC's monitored points recorded 108 736–148 287
movements per day in early August; naively applying that rate would predict several importations
per day, which is absurd — precisely because DRC's PoE counts are dominated by short-range
circulation *inside* the affected provinces, not by people leaving the outbreak region and
crossing an international frontier. I therefore use ECDC only as a reminder that per-traveller
rates cannot be read off PoE volumes, and keep the in-repo Uganda calibration as the anchor.

### (e) Local transmission

```
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

* `q_i` = P(≥1 *detected* onward generation | importation). Branching process with
  negative-binomial offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): 0.16 at
  R = 0.3 (immediate isolation — Toth's "locally acquired under control"), 0.28 at R = 0.95,
  0.40 at R = 2.9 (Toth's traveller R). Empirical anchors: **Uganda 2026** — 15 importations
  produced one seeding event and 5 local cases (~7%, in a country with an exceptional response);
  **Uganda 2019** — 4 importations, no onward generation; **West Africa 2014** — Nigeria and Mali
  seeded onward transmission, Senegal did not.
  Assigned: CAR 0.38, South Sudan 0.32, Rep. of the Congo 0.30, Tanzania/Angola 0.26,
  Zambia/Burundi 0.25, Rwanda/Kenya 0.17, Uganda 0.14 — higher where first-case detection would
  be later. **These are structural priors.** Rwanda, Kenya and Zambia are trimmed slightly this
  run because WHO (2026-08-02) reports repeat readiness assessments expanding from three to six
  high-priority countries, **the three joiners being exactly Kenya, Rwanda and Zambia**.
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. The EVD serial interval
  is ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected
  second generation inside the window; the non-zero value at +1 allows for an importation that
  already occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design.
* **No vaccine damping.** `pharma_summary.json` records **no licensed Bundibugyo vaccine** — WHO
  (2026-08-02) reports only Phase I evaluation of candidate vaccines under way in the **United
  Kingdom and Canada**, with additional studies expected to begin in Africa. Neighbours have no
  ring-vaccination tool with which to interrupt a seeded chain, so `q_i` is not reduced below the
  branching-process range.

### (f) Reporting floor

Probabilities are floored at 0.01 so that no cell reports 0.00 for a genuinely non-zero rare
event. Most `local_transmission` cells and the four lowest `imported_case` rows sit on this floor;
the unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored
values would overstate the aggregate (1 − 0.99¹⁰ = 0.10 against a true ~0.007 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
reported per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in DRC
raises every neighbour's hazard simultaneously, so the true joint distribution is more dispersed
than the product implies. The correlation matters most between **Uganda and South Sudan** (both
now fed by northern Ituri *and* by the Aru/Ariwara reactivation) and between **Rwanda and
Burundi** (both fed by the North Kivu / South Kivu axis).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO overall risk levels** (`context_summary.json`, WHO 2026-08-02): overall public health risk
  in DRC **very high**; risk of further **national and international spread high**, "because
  transmission continues along major internal and cross-border mobility corridors linking the
  outbreak to Uganda, South Sudan and other neighbouring countries". WHO adds that "although
  Uganda and France have reported no additional cases since their previous imported events,
  sustained transmission in eastern DRC continues to pose a significant risk of cross-border
  spread". The outbreak remains a **PHEIC** (16–17 May 2026) and an Africa CDC **PHECS**
  (18 May 2026).
* **The corridors WHO names** (2026-08-02): internationally, the **Ariwara–Aru–Mahagi** corridor
  links the affected area with Uganda's West Nile region *and onward to Eastern Equatoria State in
  South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)** and **Beni–Kasindi**
  corridors provide additional cross-border routes. Internally, **Butembo–Beni–Goma**,
  **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and **Bunia–Mongbwalu–Wamba–Isiro**.
* **WHO/Africa CDC preparedness tiering** (unchanged since 2026-06-07): Priority 1A = DRC, Uganda;
  **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR, Republic of the
  Congo, Ethiopia, Kenya, Tanzania, Zambia**; Priority 3 all others. Average readiness score among
  Priority 1 and 2 countries **unchanged at 58%** (2026-06-07 → 2026-08-02), 90% of assessments
  completed, 31 of 47 Member States (66%) updated. **Repeat readiness assessments expanded from
  three to six countries** on 2026-08-02 (Kenya, Rwanda and Zambia joining Angola, South Sudan and
  Tanzania), and **regional deployments now cover South Sudan, Burundi, CAR and DRC**.
* **Point-of-entry network — degrading where it matters most.** National activation 100 of 144
  planned points (69.4%) on 2026-08-05: 100% in Ituri (60/60), North Kivu (18/18) and South Kivu
  (9/9), but only **9 of 38 in Haut-Uélé (23.7%)** and **4 of 19 in Tshopo (21.1%)**. Worse, on
  **2026-08-07 only 1 of Ituri's 18 strategic points (5.6%) operated without interruption**, amid
  stock-outs of inputs, PPE and water in Haut-Uélé and **non-payment of providers**; in North Kivu
  **providers and security personnel were assaulted at the Mukulia point of control and equipment
  was taken from the Vulindi point of control** — both on the Beni–Kasindi (Uganda) axis.
* **PoE screening has never caught a case.** WHO (2026-08-02): 253 043 travellers passed through
  operational points, 98.0% screened, four alerts, **"no confirmed case was identified through
  point-of-entry or point-of-control screening"**. Screening is a weak filter; detection happens
  downstream.
* **Uncontrolled cross-border exits are realized, not hypothetical.** On **2026-08-04** the body of
  a **Sudanese national in transit from Ombayi (Ariwara) towards Uganda for burial** was notified
  and validated at an Ituri point of passage **but not swabbed** — "a cross-border repatriation of
  a body left the country without post-mortem ascertainment". Corpse repatriation is a realized
  pathway (a corpse transported from Kampala to Bunia was intercepted at Kasenyi on 2026-05-19).
* **INSP's own diagnosis of why borders leak** (research pillar, 2026-07-27, restated daily):
  interprovincial and cross-border spread is attributed to **"uncontrolled movements of patients
  and of dead bodies, a large number of uncontrolled border crossing points, and corruption at
  intra- and inter-provincial control points"**. INSP's standing context statement through
  2026-08-05 lists **"cross-border exchanges with Uganda and South Sudan"**, population movements,
  insecurity and **artisanal mining** among the factors that continue to favour transmission.
* **Detection quality is deteriorating.** National contact follow-up fell back to **75.3%** and the
  alert-investigation rate to **71.2%** (week 31), both far from the 95% operational threshold.
  WHO (2026-08-02) concludes that "persistently high mortality, frequent community deaths, delayed
  case detection and suboptimal contact tracing continue to sustain transmission". True infectious
  prevalence therefore exceeds the confirmed count and every hazard here is biased low.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions, screening,
  quarantine requirements or transport disruptions (10 non-African, 8 African); **Rwanda and
  Uganda** are named among those restricting travellers who were in DRC/Uganda/South Sudan in the
  previous 21–30 days. WHO recorded temporary DRC–Uganda travel restrictions still in place as of
  2026-07-19. Africa CDC and WHO explicitly recommend *against* trade and travel restrictions and
  instead urge **open borders with strengthened screening**, "in particular in the border areas
  around Mahagi, Aru and Ariwara".

---

### Uganda — highest risk (imported +4 = **0.36**, local +4 = **0.04**)

**Up from 0.33.** Uganda remains, by a wide margin, the highest-risk target.

*Realized precedent, strongest in the region.* 15 of Uganda's 20 confirmed cases were imported and
5 locally acquired; the pathways are documented case by case — Congolese patients travelling to
Hoima and Kampala for care, a Ugandan driver who transported the index case, a Congolese health
worker liaising for Congolese nationals seeking care in Uganda, health workers of the private
facility that admitted case 1, and finally a **truck driver on the DRC–Uganda international route**
who developed symptoms on 15 June, entered Uganda on 19 June and was isolated only on 20 June.

*What changed this run — the far-north border cluster reactivated.* **Aru recorded a new confirmed
case on 2026-08-05** — a community death confirmed by swab, taking the zone to 6 confirmed cases
and **6 confirmed deaths (case fatality 100%)**. A 100% CFR in a zone whose only ascertainment is
post-mortem swabbing is the signature of transmission that is not being seen while people are
alive. At the prior anchor Aru had been quiet 11 days; at this anchor it is 2 days. **Tchomia**
(Lake Albert) confirmed cases on 2026-08-02 and 08-03 (45 cumulative), **Beni** on 2026-08-05
(65 cumulative, CFR 75.4%) on the Beni–Kasindi corridor, and **Mahagi** (2026-07-27) and
**Ariwara** (2026-07-20) remain active. Ituri's share of national incidence rose back to 78.5%.
Africa CDC repeats in every brief from 2026-08-04 to 2026-08-07 that **Mahagi, Aru and Ariwara**
require sustained cross-border readiness *"even though Uganda's outbreak has been declared over"*.

*And the DRC-side filter degraded.* Only **1 of Ituri's 18 strategic points of entry (5.6%)
operated without interruption on 2026-08-07**, and an unswabbed body crossed towards Uganda from
Ariwara on 2026-08-04.

*Countervailing and strong.* Uganda has the region's best detection: point-of-entry screening at
32 sites nationwide, mandatory digital Passenger Locator Forms, holding facilities for high-risk
travellers, nationwide non-trauma-death surveillance, **mobile laboratories at the Bwera and Arua
border points**, all 836 contacts closed out with none under follow-up, and WHO recording
temporary DRC–Uganda travel restrictions still in place as of 2026-07-19. The joint DRC–Uganda
90-day cross-border plan has built an 80-bed treatment centre and a laboratory at Kasenyi and is
building cross-border capacity at Aru.

*Why 0.36 and not higher.* Uganda has now gone **seven consecutive weeks (2026-06-22 → 2026-08-07)
with zero importations while DRC added 3 161 confirmed cases** — an order of magnitude below its
early-corridor leak rate, and enough to tighten the rule-of-three ceiling to 9.5 × 10⁻⁴ per case.
The rise from 0.33 is driven almost entirely by exposure (+10% cases, Ituri share +10%) and by the
Aru reactivation, not by a wholesale re-rating of the corridor: the Ituri coefficient moves only
+3%.

*Why 0.36 and not lower.* WHO states flatly (2026-08-02) that **"Uganda remains at high risk of
reintroduction because of the ongoing outbreak in the neighbouring Democratic Republic of the
Congo"**. Ending an outbreak removes the domestic chain; it does not remove the corridor. `q = 0.14`
— the lowest assigned — because Uganda's realized record is one seeding event in 15 importations,
and because it absorbed four importations in 2019 with no onward generation at all.

### South Sudan — second (imported +4 = **0.16**, local +4 = **0.04**)

**Up sharply from 0.10, and the largest revision of this run.** The prior run cut South Sudan from
0.22 to 0.10 explicitly *because Haut-Uélé was decelerating*. That premise has reversed.

*Haut-Uélé re-accelerated.* Cumulative confirmed cases went **61 (2026-08-02) → 74 (08-05) → 87
(08-06) → 91 (08-07)**, **+49% in five days**, with **13 new confirmed cases on 2026-08-06** alone
and 44 confirmed deaths (CFR 48.4%). Its share of national daily confirmations rose from **1.7% to
8.1%**. INSP records that the province still has **no standard treatment centre in any of its six
affected health zones**.

*And it stepped north-east.* **Gombari** became Haut-Uélé's sixth affected health zone on
2026-08-05 (case imported from PK-51 Niania, Ituri; the patient subsequently died), one of two new
zones reached within 24 hours which INSP calls "a geographic diffusion after several days of
stability". Gombari's **Apodo point of control is the province's busiest crossing** — 3 177
passages on 2026-07-30, 19% of the entire provincial total — and it repeatedly **fails to transmit
its morning data** (2026-08-04, 08-05).

*The border filter there barely exists, and on 2026-08-07 it visibly failed.* Haut-Uélé had
**never notified a single alert at its points of entry since the beginning of the outbreak** (as
of 2026-08-04). On **2026-08-07, nine alerts were notified in Haut-Uélé — and none of them was
validated, isolated or referred**, while the six alerts of Ituri and North Kivu all were. Activation
stands at **9–10 of 38 priority points (23.7–26.3%)**, amid stock-outs of inputs, PPE and water and
non-payment of providers. Activating the remaining points has been INSP's standing required action
since mid-July.

*Plus the Ituri channel reopened.* **Aru** reactivated on 2026-08-05, on the **Ariwara–Aru–Mahagi**
corridor that WHO describes as linking the affected area with Uganda's West Nile region **"and
onward to Eastern Equatoria State in South Sudan"**; and the body that crossed unswabbed from
Ariwara on 2026-08-04 was that of a **Sudanese national**, direct evidence of South Sudanese
community movement through that corridor.

*Countervailing, and why not back to 0.22.* The Haut-Uélé provincial incident management system
responded on 2026-08-05 with a **temporary closure of population movements on the Niania–Wamba
axis** and a **21-day quarantine centre for passengers of that axis**, and decided to activate 33
points of control and five priority points of entry. South Sudan is Priority 1B, completed a
repeat readiness assessment, ran a tabletop exercise (2026-06-13), trained >80 frontline workers
in Juba (2026-07-05), and **was added to WHO's ongoing regional deployments during the week to
2026-08-02**. Haut-Uélé's own border belt (Aba, Faradje, Dungu) is still unaffected, and eleven
weeks of zero importations stand. I therefore raise the Haut-Uélé coefficient by 41%, not by the
~75% the raw share shift would imply. Detection probability is lower than Uganda's, which lowers
the probability of the *observed* event while raising `q` (0.32) — which is why South Sudan's
`local_transmission` at +4 (0.0441) actually exceeds Uganda's (0.0423) despite a much lower
importation probability.

### Rwanda — third (imported +4 = **0.04**, local +4 = **0.01**)

**Down from 0.07**, on two evidence-based counts.

* **North Kivu stopped taking share.** Its contribution to national daily confirmations fell from
  **31.0%** (2026-08-02) to **12.8%** (2026-08-04…07). The province is still severe in absolute
  terms — week 31 was its highest week of the outbreak (101 cases), its case fatality is the
  highest in the country (67.0%), and INSP reads that gap against Ituri as very late detection —
  and **Lubero** (RN2 axis toward Goma) remains newly affected. But the compositional argument
  that drove last week's upgrade has weakened.
* **The Bukavu cluster is aging out with nothing in it.** South Kivu has now analysed 300 samples
  cumulatively for 3 positives (all from May), the five samples of 2026-08-05 were all negative,
  and the 55 contacts (44 cantoned) complete their 21-day follow-up around 2026-08-21. The cluster
  term falls from [25, 12, 4, 2] to [10, 4, 1, 0.5].

*Countervailing and strong.* Priority 1B; entry restrictions in force on travellers from
DRC/Uganda/South Sudan; **completed a repeat readiness assessment reported 2026-08-02**; high
detection capacity — so an importation would be *found*, which raises the observed-event
probability while lowering onward spread (`q` trimmed 0.18 → 0.17). Goma's own health-zone episode
remains `ended` (single case, 2026-05-25, 69 days). Rwanda nonetheless stays third: the
Butembo–Beni–Goma corridor is WHO-named, North Kivu's absolute burden is at its outbreak maximum,
and Bukavu/Rusizi crossing volumes are among the highest in the region (89 416 South Kivu traveller
movements on 2026-08-02).

### Central African Republic (imported +4 = **0.04**, local +4 = **0.01**)

**Up from 0.02** — the second-largest proportional revision this run, and the one I hold with least
confidence.

Direction of travel favours CAR: **Haut-Uélé** and **Tshopo** are the DRC provinces adjacent to
Bas-Uélé, which in turn borders CAR, and both accelerated this week (Haut-Uélé +49% in five days;
**Bafwasende** became Tshopo's sixth affected health zone on 2026-08-05, linked to the same Niania
axis). Critically, **Bas-Uélé is now generating suspected cases**: Tshopo's laboratory received and
unpacked **12 samples from suspected cases coming from Bas-Uélé on 2026-08-03**, and continued to
receive Bas-Uélé samples on 2026-08-06 — the province depends entirely on Tshopo for confirmation.

Against that: **every one of those samples is a suspected case, not a confirmation** — Bas-Uélé
remains unaffected — and the joint INSP/COUSP–WHO mission that arrived in Buta on 2026-07-26 found
a province being brought to "a minimum level of readiness **from a low base**" (40 of a target 178
hospital staff briefed). CAR is Priority 2 with WHO regional deployments ongoing. Its Haut-Uélé
coefficient is set at 43% of South Sudan's, because Haut-Uélé borders South Sudan **directly**
whereas CAR is one province (Bas-Uélé) removed. Weak surveillance gives the lowest detection
probability but the **highest `q` = 0.38**: an importation would most likely be recognised only
after onward spread — which is why CAR's `local_transmission` (0.0132 at +4) is third-highest
despite its fifth-place importation probability.

### Kenya (imported +4 = **0.03**, local +4 = **0.01**)

**Unchanged.** Second-order neighbour (no DRC land border; see §2). Exposure is (i) long-range:
Nairobi is one of WHO's four active logistics hubs for this response and the **responder-exportation
pathway is realized twice** (France 2026-06-24, Germany medevac 2026-07-12), and (ii) via Uganda's
northern-corridor road and air links. Countervailing and strong: WHO assessed Kenya's designated
isolation units and finalised SOPs **specifically for an importation event** (2026-07-12), and Kenya
**completed a repeat readiness assessment reported 2026-08-02**. Priority 2. High detection →
`q` trimmed 0.18 → 0.17.

### Republic of the Congo (imported +4 = **0.02**, local +4 = **0.01**)

**Marginally up.** Exposure is riverine/urban and requires one more geographic step: INSP flags
Kisangani (Tshopo) as raising "the risk of urban, riverine and air-borne spread", the Congo River
route runs Kisangani → Mbandaka → Kinshasa, and Brazzaville faces Kinshasa. The riverine channel is
firmer than last week: a **confirmed Ebola death occurred on a boat that had left Kisangani between
19 and 21 July**, its contact list was shared on 2026-08-04, the Avakubi point of control was
activated and Bafwasende installed, and 85 river shipowners and river-commissariat actors were
trained under the "River without Ebola" project. Against that, Tshopo has only **9 cumulative
confirmed cases / 5 deaths**, no case since 2026-08-06, only 4–6 of 19 points of control activated,
and Kinshasa remains unaffected. Priority 2. `q = 0.30`.

### Burundi (imported +4 = **0.02**, local +4 = **0.01**)

**Down from 0.03.** Priority 1B, with WHO regional deployments ongoing. Its natural basin is the
South Kivu / Uvira–Bujumbura axis, which has recorded **no confirmed case since 2026-05-29** (70
days at the anchor); the Bukavu cantonment cluster that lifted Burundi last week has produced only
negative samples and is closing out (§3(c)), which is where the reduction comes from. Secondary
exposure via the Goma / North Kivu axis persists. `q = 0.25`.

### Tanzania (imported +4 = **0.01**, local +4 = **0.01**)

**Down from 0.02.** Lake Tanganyika / Kigoma exposure runs to South Kivu and Tanganyika provinces —
South Kivu silent 70 days with a decaying cluster, Tanganyika never affected. Secondary exposure via
Uganda/Rwanda/Burundi. Priority 2; completed a repeat readiness assessment. `q = 0.26`.

### Zambia (imported +4 = **0.01**) and Angola (imported +4 = **0.01**)

Both border DRC only in the far south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda), with
no affected province adjacent and no confirmed case anywhere near. Priority 2; both completed repeat
readiness assessments (Angola 2026-07-19, Zambia 2026-08-02 — hence Zambia's `q` trimmed to 0.25).
Zambia ranks marginally above Angola on the Kasumbalesa long-haul trucking corridor (**structural
prior**); their unrounded +4 values (0.0107 and 0.0104) preserve the ordering although both round
to 0.01.

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.12 (.1150) | 0.20 (.1998) | 0.28 (.2800) | **0.36** (.3554) | 0.01 (.0024) | 0.01 (.0112) | 0.03 (.0255) | 0.04 (.0423) |
| **South Sudan** | 0.05 (.0470) | 0.08 (.0846) | 0.12 (.1231) | **0.16** (.1622) | 0.01 (.0023) | 0.01 (.0108) | 0.03 (.0256) | 0.04 (.0441) |
| **Rwanda** | 0.01 (.0128) | 0.02 (.0230) | 0.03 (.0335) | **0.04** (.0446) | 0.01 (.0003) | 0.01 (.0016) | 0.01 (.0037) | 0.01 (.0064) |
| **Central African Republic** | 0.01 (.0109) | 0.02 (.0202) | 0.03 (.0301) | **0.04** (.0407) | 0.01 (.0006) | 0.01 (.0031) | 0.01 (.0074) | 0.01 (.0132) |
| **Kenya** | 0.01 (.0096) | 0.02 (.0174) | 0.03 (.0255) | 0.03 (.0339) | 0.01 (.0002) | 0.01 (.0012) | 0.01 (.0028) | 0.01 (.0049) |
| **Republic of the Congo** | 0.01 (.0068) | 0.01 (.0123) | 0.02 (.0182) | 0.02 (.0244) | 0.01 (.0003) | 0.01 (.0015) | 0.01 (.0036) | 0.01 (.0062) |
| **Burundi** | 0.01 (.0070) | 0.01 (.0123) | 0.02 (.0175) | 0.02 (.0229) | 0.01 (.0003) | 0.01 (.0012) | 0.01 (.0028) | 0.01 (.0049) |
| **Tanzania** | 0.01 (.0042) | 0.01 (.0075) | 0.01 (.0108) | 0.01 (.0142) | 0.01 (.0002) | 0.01 (.0008) | 0.01 (.0018) | 0.01 (.0031) |
| **Zambia** | 0.01 (.0030) | 0.01 (.0055) | 0.01 (.0081) | 0.01 (.0107) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0013) | 0.01 (.0023) |
| **Angola** | 0.01 (.0029) | 0.01 (.0053) | 0.01 (.0078) | 0.01 (.0104) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0013) | 0.01 (.0023) |
| **ANY_NEIGHBOUR** | 0.20 (.2037) | 0.34 (.3401) | 0.46 (.4583) | **0.56** (.5600) | 0.01 (.0068) | 0.03 (.0320) | 0.07 (.0737) | 0.12 (.1235) |

**Comparison with the prior run** (same source country, same ten neighbours, so directly
like-for-like). `ANY_NEIGHBOUR` imported +4 rises from **0.52 → 0.56**; local +4 from
**0.11 → 0.12**. The rise is the net of a **+10% larger four-week case exposure**, a **materially
higher Haut-Uélé weight** (South Sudan 0.10 → 0.16), a **reactivated far-north Ituri border
cluster** (Uganda 0.33 → 0.36) and a **decaying South Kivu cluster with a moderating North Kivu**
(Rwanda 0.07 → 0.04, Burundi 0.03 → 0.02, Tanzania 0.02 → 0.01). Note that the +1 horizon here is
**9 days from the anchor**, not 7, which mechanically lifts the +1 column relative to the prior run.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by construction:
  `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.12 ≤ 0.20 ≤ 0.25; +2 0.20 ≤ 0.34 ≤ 0.39; +3 0.28 ≤ 0.46 ≤ 0.56;
  +4 0.36 ≤ 0.56 ≤ 0.70. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.03 ≤ 0.07 ≤ 0.14; +4 0.04 ≤ 0.12 ≤ 0.16. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches the spec
  and the 2026-08-04 file exactly; `days_from_anchor` = `horizon_date − anchor_date` in every row
  (9/16/23/30); every `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = **0.509**, P(observe zero) = **0.601**, observed zero; Uganda
  post-2026-06-21 window E = **0.539**, P(observe zero) = **0.583**, observed zero. ✔

All checks are executed inside `forecasts/spread/2026-08-11_spillover_model.py`, which re-reads
the CSV it has just written and asserts each condition.

---

## 7. What changed since the 2026-08-04 prior, and why

1. **South Sudan raised 0.10 → 0.16 — the biggest revision.** The prior run's cut was explicitly
   conditioned on Haut-Uélé decelerating (6 → 4 → 3 → 1 new cases/day, share 8.2% → 1.7%). That
   reversed: **+30 cases in five days (+49%)**, 13 in a single day, share back to 8.1%, **Gombari**
   newly affected on the province's busiest crossing, **nine unmanaged point-of-entry alerts on
   2026-08-07** (the province's first ever), activation still 23.7–26.3% with stock-outs, and **no
   standard treatment centre in any of the six affected health zones**. The Ituri channel also
   reopened: **Aru** reactivated 2026-08-05, and the unswabbed body that crossed from Ariwara on
   2026-08-04 was a **Sudanese national**.
2. **Rwanda cut 0.07 → 0.04 and Burundi 0.03 → 0.02.** North Kivu's share of new confirmations fell
   from 31.0% to 12.8%, and the Bukavu cantonment cluster that drove last week's upgrade has
   produced only negative results (300 South Kivu samples analysed cumulatively, 3 positives, all
   from May) and closes out around 2026-08-21. The cluster term falls from [25, 12, 4, 2] to
   [10, 4, 1, 0.5].
3. **Uganda raised 0.33 → 0.36**, driven by exposure (+10% cases, Ituri share 0.70 → 0.77) and by
   **Aru's reactivation with a 100% case-fatality community death**, plus the degradation of Ituri's
   strategic points of entry to 1 of 18 (5.6%) operating without interruption. The corridor
   coefficient itself moves only +3%, because a seventh consecutive week of zero importations tightens
   the rule-of-three ceiling to 9.5 × 10⁻⁴ per case.
4. **CAR raised 0.02 → 0.04.** Bas-Uélé — the DRC province that actually borders CAR — is now
   generating suspected cases (12 samples to Tshopo's laboratory on 2026-08-03, more on 08-06), and
   both provinces feeding it accelerated (Haut-Uélé +49%; Bafwasende newly affected). Held at 43% of
   South Sudan's Haut-Uélé coefficient because CAR is one province removed from the frontier.
5. **Tanzania cut 0.02 → 0.01** for the same South Kivu reason as Rwanda and Burundi.
6. **`q_i` trimmed for Rwanda, Kenya and Zambia** (0.18 → 0.17, 0.18 → 0.17, 0.26 → 0.25): WHO
   (2026-08-02) reports repeat readiness assessments expanding from three to six high-priority
   countries, and the three joiners are exactly these.
7. **Anchor convention refined.** The anchor is the epidemiological as-of date (2026-08-07, from INSP
   N°085 and Africa CDC ESB No. 82) rather than the CSV row label (2026-08-08, a publication date).
   Two days between anchor and the +1 week are carried explicitly as a partial exposure bucket.
8. **Method unchanged otherwise** — same hazard structure, same damping exponent (which produced a
   0.5% error last week), same `g_k`, same floor, same aggregation. Continuity is deliberate: the
   revisions above are driven by data, not by re-specification.

---

## 8. Leading indicators to watch

1. **A confirmed case in Haut-Uélé's border belt — Aba, Faradje or Dungu** — or continued spread past
   Gombari. This is now the single most informative event for South Sudan and would justify roughly
   doubling its hazard within a week. Watch also whether the **nine unhandled Haut-Uélé point-of-entry
   alerts** of 2026-08-07 are followed up, and whether the province's activation moves off ~25%.
2. **A confirmed case in Uganda.** Watch Ugandan alerts from the West Nile districts (Arua, Zombo,
   Nebbi, Yumbe), Ntoroko/Hoima on Lake Albert, and Kasese on the Kasindi corridor; the mobile
   laboratories at **Bwera and Arua** are where it would first be confirmed. A case there roughly
   doubles Kenya's and Rwanda's second-order hazards as well.
3. **Whether Uganda relaxes its border measures now that its outbreak is over.** Reopening official
   crossings would restore the medical-referral and trucking pathways that produced all 15 of its
   importations — the single largest upside risk in this forecast. WHO last recorded the temporary
   restrictions in place on 2026-07-19; the repo has no confirmation either way since.
4. **Whether the Aru/Ariwara/Mahagi cluster keeps confirming.** Aru's 100% case fatality (6 of 6) means
   its cases are being found only post-mortem. Two more confirmations there in a week would justify a
   further increase for both Uganda and South Sudan; three quiet weeks would reverse most of this
   run's increment.
5. **A confirmed case in Bas-Uélé** (Buta, the Aketi–Bondo axis) — the samples are already flowing to
   Tshopo's laboratory. A single positive moves CAR up materially and would also lift the Republic of
   the Congo.
6. **Whether the South Kivu cluster closes out clean around 2026-08-21.** A positive from Bagira,
   Lwiro, Katana or the Bukavu University Clinics, or a confirmed case in Bukavu, Uvira, Kadutu or
   Ibanda, would raise Rwanda and Burundi by a large factor; a clean close-out removes the remaining
   increment.
7. **North Kivu's direction.** A confirmed case south of Lubero (Kirumba, Kayna, Kanyabayonga) or in
   Goma, Nyiragongo or Karisimbi would be a step change for Rwanda. North Kivu's case fatality (67.0%)
   falling back toward Ituri's would be the reassuring counterpart, indicating detection is catching up.
8. **DRC weekly incidence and detection quality.** Two consecutive weeks below ~450 confirmed cases, or
   contact follow-up sustained above 90%, would cut every hazard proportionally; >800/week or follow-up
   below 70% would raise them. Follow-up is currently 75.3% and the alert-investigation rate 71.2%.
9. **Further degradation of the point-of-entry network** — Ituri at 1 of 18 strategic points operating
   without interruption, assaults at Mukulia, equipment taken from Vulindi, non-payment of providers,
   stock-outs in Haut-Uélé. Each raises every land neighbour's coefficient directly.
10. **Another responder exportation** after France and Germany — would argue for raising Kenya
    specifically, as the dominant regional aviation and humanitarian-logistics hub.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named in-repo
  evidence (which health zones are active and when they last confirmed a case, provincial daily
  splits, WHO's named corridors, WHO/Africa CDC priority tiers, PoE activation rates, alert handling
  and traveller volumes) and by web-sourced *structural* facts (the DTM mobility network is sparse and
  highly unequal, Gini 0.67; neighbours carry ~85% of continental importation risk), but the repository
  contains **no quantitative bilateral cross-border flow data**. This is the largest single source of
  error, and the weights and the overall scale are only jointly identified by the two Uganda
  calibration brackets.
* **South Sudan's revision may be an over-reaction to five days of data.** Haut-Uélé's +49% rests on
  2026-08-03…07; the previous week's deceleration rested on a similarly short window and reversed. I
  have damped the coefficient change (+41% against a raw share shift of ~75%) precisely for this
  reason, but the honest position is that Haut-Uélé's trajectory is not yet established, and the
  Niania–Wamba closure plus the 21-day quarantine centre could break it within the forecast window.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese medical
  referral into Kampala plus the trucking route) may be sui generis. The forecast is bracketed between
  the early rate (1.4 × 10⁻² per source case) and the post-closure rule-of-three ceiling
  (≤ 9.5 × 10⁻⁴), a factor of ~15; I sit near the lower bracket for Uganda and well below it for
  everyone else, but the choice within that range moves Uganda's +4 value between roughly 0.10 and 0.80.
* **Uganda's own number is regime-dependent.** 0.36 blends a "corridor tight" regime (screening at 32
  points, PLFs, mobile border laboratories, seven weeks of zeros) with a "corridor leaky" regime (the
  May–June pattern). If Uganda stands down its response after the end-of-outbreak declaration, the
  leaky regime dominates and 0.36 is too low; if the measures persist, it is too high.
* **The South Kivu cluster's magnitude is a prior.** Its existence, size (78 listed / 55 followed /
  44 cantoned / 17 suspected in transit centres), location and all-negative sample record are in-repo
  facts; the conversion into 10/4/1/0.5 confirmed-case-equivalents is my judgment, and it carries most
  of this run's *reduction* for Rwanda and Burundi.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. Low-capacity neighbours (CAR, South Sudan) have a lower probability of
  the *observed* event but a higher probability of an *undetected* importation seeding transmission. I
  capture this by raising `q_i`, but crudely — and it means the `imported_case` column systematically
  understates true importation for exactly the countries where a missed importation would be worst.
  Note that **PoE screening in DRC has never detected a confirmed case** (WHO, 2026-08-02) despite
  ~250 000 daily movements at 98% screening coverage.
* **Confirmed cases understate true prevalence.** North Kivu's 67.0% case fatality, Aru's 100%, frequent
  community deaths, and contact follow-up at 75.3% against a 95% threshold all imply real infectious
  prevalence well above the confirmed count, so every hazard is biased low if the ascertainment fraction
  holds. Against this, the 2026-07-22 harmonisation shows the series can also jump for purely
  administrative reasons.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin empirical
  base: one seeding event in 15 importations (Uganda 2026), zero in four (Uganda 2019), two of three
  (West Africa 2014). The `local_transmission` column therefore carries wide uncertainty and almost all
  of it sits on the 0.01 reporting floor.
* **`ANY_NEIGHBOUR` independence** is an approximation; a DRC surge correlates all ten hazards, so the
  true aggregate distribution is more dispersed than the product implies — most importantly between
  Uganda and South Sudan, which are now fed by the *same* reactivated Aru/Ariwara cluster.
* **Non-epidemiological shocks are not modelled:** armed-group escalation in Ituri/North Kivu, the
  strike risk implied by non-payment of providers, funding interruption, or a mass-displacement event
  across any frontier would each invalidate the corridor coefficients within days.
