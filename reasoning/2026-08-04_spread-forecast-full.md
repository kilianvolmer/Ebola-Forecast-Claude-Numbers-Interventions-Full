# Cross-border BDBV spillover-risk forecast — 2026-08-04

**Forecast date:** 2026-08-04 (Tuesday)
**Source (affected) country:** **DRC only.** Uganda's Ministry of Health declared its
outbreak over on 2026-07-28, so Uganda moves out of the source set and into the neighbour
set as a target at risk of *re*-introduction (see §2).
**Anchor:** **2026-08-02 — 3 802 cumulative laboratory-confirmed cases and 1 707 confirmed
deaths in DR Congo** (`data/processed/DRC_numerical_data_daily.csv`, last row; INSP situation
report N°080 for the reporting day of 2 August 2026, published 3 August, as recorded in
`data/spread-summaries/spread_summary.json`). Qualitative summaries run through INSP
2026-08-03, Africa CDC 2026-08-01 and WHO AFRO 2026-07-26.
**Horizons:** weekly WHO AFRO / INSP reporting week-endings, Sunday — verified: all eleven
`AfroWHO` report dates in `data/context-summaries/context_summary.json` (2026-05-24 …
2026-07-26) are Sundays. +1 = 2026-08-09 (7 d from anchor), +2 = 2026-08-16 (14 d),
+3 = 2026-08-23 (21 d), +4 = 2026-08-30 (28 d). Probabilities are **cumulative**.
**Output:** `forecasts/spread/2026-08-04_full.csv` (88 rows = 10 neighbours × 2 events ×
4 horizons + 8 `ANY_NEIGHBOUR` rows).
**Model script:** `forecasts/spread/2026-08-04_spillover_model.py` (reproduces the CSV and
prints every diagnostic quoted below).
**Prior run:** `forecasts/spread/2026-07-28_full.csv` /
`reasoning/2026-07-28_spread-forecast-full.md` — used as a prior and compared against
throughout; §7 lists every place my view changed and why.

---

## 1. Sources

### In-repo (every outbreak and risk figure)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases/deaths; weekly incidence series; growth fit; anchor | 2026-08-02 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP sitrep series | 2026-08-02 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 831 contacts, 5 465 travellers screened, 0 contacts under follow-up | dashboard as of 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case 2026-06-21; zero new cases 2026-06-22 → 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status (DRC `active`, Uganda `ended`); 51 affected health zones with per-zone last-confirmed-case dates; border adjacency of affected zones; realized exportation pathways (Uganda, France, Germany); South Kivu contact cluster | INSP 2026-08-03 / AfricaCDC 2026-08-01 |
| `data/context-summaries/context_summary.json` | WHO overall risk levels; WHO/Africa CDC preparedness tiering; named cross-border corridors; traveller volumes at points of entry; contact-follow-up and positivity indicators; insecurity; Bas-Uélé and Kenya readiness | WHO 2026-07-26 / AfricaCDC 2026-08-01 / INSP 2026-08-03 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation and screening coverage by province; Uganda border closure and PoE measures; third-country travel measures; South Kivu cantonment of contacts | INSP 2026-08-03 / AfricaCDC 2026-07-27 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine** — only PARTNERS and EBO-PEP trials in Ituri and a UK Phase I candidate-vaccine evaluation | 2026-08-03 |

### Web (method, parameters and historical precedent only — no current-outbreak figure taken from the web)

| Source | URL | Accessed | Used for |
|---|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | 2026-08-04 | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26), 72% of cases generating no secondary case |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control.* Emerg Infect Dis 2015;21(8) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | 2026-08-04 | branching-process framework for P(onward transmission \| introduction); introduction-specific reproduction numbers (**travellers R = 2.9**, evacuated patients R = 0.05, **locally acquired under control R = 0.3**); immediate- vs delayed-control contrast |
| Fanelli F, Parino F, Pelle MA, Wang B et al. *Importation risk and preparedness priorities across Africa in the 2026 Bundibugyo Ebola outbreak*, July 2026 | https://www.evmodelers.org/publication/26fanimp/ | 2026-08-04 | method justification for an integrated land+air, accessibility- and conflict-adjusted importation-risk framework; structural finding that **neighbouring countries account for ~85% of estimated continental risk** |
| IOM Displacement Tracking Matrix — Uganda flow monitoring | https://dtm.iom.int/uganda | 2026-08-04 | structural prior on relative corridor intensity: IOM monitors **21 points of entry in Uganda — 15 on the DRC border, 6 on the South Sudan border** |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | 2026-08-04 | historical spillover precedent: **Nigeria 2014** (imported traveller → 20 cases, 8 deaths, onward transmission established), **Mali 2014** (8 cases, 6 deaths), **Senegal 2014** (1 case, no secondary cases); **Uganda 2018–2020** — four cases attributed to cross-border movement from the DRC Kivu outbreak; the two prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) exported nothing |
| Uganda 2019 importation containment (Kivu outbreak) | https://www.afenet-journal.net/content/article/7/23/full/ | 2026-08-04 | precedent that a prepared neighbour can absorb importations without sustained in-country transmission (informs low `q` for Uganda/Rwanda/Kenya) |

**External cross-check, not used to set any number.** A search surfaced a 2026 stochastic
modelling study of this outbreak (Lancet Infect Dis, https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext,
paywalled — abstract only via search; preprint https://papers.ssrn.com/sol3/Delivery.cfm/f7269af6-e9fb-48be-9a79-585e31cdb2ae-MECA.pdf?abstractid=6794410,
403) reporting **whole-outbreak** importation probabilities ordered Uganda ≫ South Sudan ≫
Rwanda > Burundi, and an Epistorm spread-risk report
(https://epistorm.github.io/EBV2026/report_03_international.html, content not machine-
readable). Their **ordering** agrees with the ranking derived below and their whole-outbreak
levels, pro-rated to a four-week slice, are consistent with the levels I assign — but their
figures are for a different (much longer) horizon and none of my numbers is taken from them.

---

## 2. Frame

### The source set changed since the prior run

`spread_summary.json` records **Uganda as `ended`**: Africa CDC executive situation brief
No. 71 (reporting date 2026-07-27, published 2026-07-28) states that *"Uganda's Ministry of
Health declared the outbreak over on 28 July 2026"*, and briefs No. 74, 75 and 76 (reporting
dates 30 and 31 July and 1 August 2026) each repeat it and retain Uganda's 20 confirmed
cases / 2 deaths / 18 recoveries **only as historical cumulative totals**, with no patient in
isolation and no contact under follow-up. Uganda's last confirmed case remains 2026-06-21;
any later confirmed case there is a *re-introduction*.

`spread_summary.json` records **DRC as `active`**: 51 affected health zones of 140 across
five provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu) as of INSP N°080 for
2026-08-02, with Lubero (North Kivu) newly affected that day.

**Therefore `source_countries` = `DRC`** (single value, no `;`). Per the standing instruction
to adjust the neighbour set if the affected set changes, Uganda is now a **forecast target**.

### Neighbour set (10)

DRC's nine land-border neighbours — **Uganda, South Sudan, Rwanda, Burundi, Central African
Republic, Republic of the Congo, Tanzania, Zambia, Angola** — plus **Kenya**, retained.

*Static border geography is used only to enumerate the set; every risk-relevant judgment
below is evidence-based or explicitly labelled a structural prior.*

**On Kenya.** Kenya has no land border with DRC; it entered the previous run's set solely as
a neighbour of Uganda. With Uganda no longer a source, a strict reading would drop it. I
**retain** it, explicitly flagged as a *second-order* neighbour, because (i) dropping a
country between runs would break comparability with `forecasts/spread/2026-07-28_full.csv`,
and (ii) its exposure is real and repo-documented — Nairobi is recorded as an active response
logistics corridor ("logistics corridors from Kinshasa, Nairobi and Dakar remained
operational"), WHO assessed Kenya's designated isolation units and finalised SOPs
*specifically for an importation event* (2026-07-12), and the responder-exportation pathway
is realized twice (France, Germany). Its probabilities are the lowest of the differentiated
group precisely because it is second-order.

### Exclusions

* **France** (imported case notified 2026-06-24, an ALIMA intensive-care physician who had
  worked five weeks in Bunia) and **Germany** (medevac of a US humanitarian logistics worker
  infected in Bunia) appear as country-level records in `spread_summary.json` but are **not
  land-border neighbours** and are excluded per spec. They are used only as evidence that the
  responder-travel exportation pathway is *realized*, which informs Kenya's coefficients.
* **Ethiopia** is on WHO's Priority 2 list in the repo but borders neither DRC nor (now) any
  affected country, and is excluded.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk to
  neighbours only; it contains no forecast for the affected country itself.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process
establishment** term. Script: `forecasts/spread/2026-08-04_spillover_model.py`.

### (a) Source pressure

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in
`DRC_numerical_data_daily.csv`:

| week ending | 05-24 | 05-31 | 06-07 | 06-14 | 06-21 | 06-28 | 07-05 | 07-12 | 07-19 | 07-26 | 08-02 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 92 | 216 | 229 | 258 | 240 | 226 | 350 | 339 | 460 | 839 | **540** |
| adjusted | | | | | | | | | | **538** | **540** |

The week ending 2026-07-26 contains the 2026-07-22 INSP harmonisation of the Ituri and North
Kivu provincial databases (+369 confirmed and +236 deaths in a single day, footnoted by INSP
as not reflecting 24-hour notifications only); that day is replaced by the week's median
daily count (68) for the trend fit, giving 538.

**The epidemic has flattened.** Weekly ratios over the last three weeks are 460/339 = 1.36,
538/460 = 1.17 and 540/538 = 1.00. A log-linear fit to the five adjusted weeks
2026-07-05 → 2026-08-02 gives a weekly growth ratio of **1.142**; this is damped by an
exponent of 0.45 → **1.062** used, because (i) the most recent week is flat, (ii) INSP's own
read is "sustained transmission with a high level of viral circulation" over weeks 26–31 —
not acceleration — and (iii) response capacity keeps scaling. Projection, anchored on the
realized 540: **573, 609, 646, 686** confirmed cases in weeks +1…+4 (2 514 total).

*This is a downward revision.* The prior run projected 616 for the week ending 2026-08-02;
the realized value was 540, i.e. it over-projected by 14%. Anchoring on the realized level
and halving the growth exponent corrects that.

### (b) Province split of the source pressure

The **composition** of DRC incidence has shifted materially in the last week and this is the
single most important new fact for differentiating neighbours. Ituri's share of the day's new
confirmations, per INSP N°077–080: 71.2% (30 Jul), 76.8% (31 Jul), 66.2% (1 Aug), 67.2%
(2 Aug) — down from 88.8% on 27 July. North Kivu's share: 20.5%, 17.4%, 29.7%, **31.0%**;
INSP calls North Kivu the "salient fact of the day" on 2 August (province passes 400
confirmed cases, twelfth affected health zone of 34, case fatality **68.8%** against Ituri's
41.7% — a 27-point gap INSP reads as *very late detection*, with 48% of the day's suspected
cases being community deaths). Haut-Uélé: 8.2%, 5.8%, 4.1%, 1.7%. Tshopo has had no new
confirmed case since 2026-07-29; South Kivu none since 2026-05-29.

Shares used, with a mild continuation of North Kivu's rise (structural prior):

| province | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Ituri | 0.700 | 0.687 | 0.673 | 0.660 |
| North Kivu | 0.252 | 0.268 | 0.285 | 0.300 |
| Haut-Uélé | 0.046 | 0.043 | 0.040 | 0.038 |
| Tshopo | 0.002 | 0.002 | 0.002 | 0.002 |
| South Kivu | 0.000 | 0.000 | 0.000 | 0.000 |

### (c) The live South Kivu exposure cluster

South Kivu has recorded **no confirmed case since 2026-05-29** (episode `ended`), so a
confirmed-case-only formulation would score Rwanda's and Burundi's Bukavu-axis exposure as
zero. That would be wrong: INSP N°078–080 (31 July – 2 August 2026) report **78 contacts
listed in South Kivu, 23 discharged, 55 under follow-up all seen (100%), 41 of them held in
cantonment**, described as *"contacts of a confirmed death imported from Tshopo Province"*,
plus **20 suspected cases isolated at Lwiro, the Bukavu University Clinics and Katana** on
2 August, with every sample negative to date (3 positives of 296 analysed cumulatively). All
nine of South Kivu's planned points of entry are activated and recorded 83 848 travellers on
31 July / 1 August and **89 416 on 2 August**, all screened. Africa CDC added South Kivu to
the provinces requiring continued preparedness in its brief on the data of 1 August.

I represent this as **confirmed-case-equivalents** entering the hazard through the South Kivu
column: **C = [25, 12, 4, 2]** over +1…+4, tapering because 21-day follow-up from ~31 July
expires ~21 August. The magnitude is a **structural prior**; the existence, size and location
of the cluster are in-repo facts.

### (d) Importation hazard

For neighbour *i* in week *w*:

```
Lambda_i(w) = sum_p c_ip * cases_p(w)  +  c_i,SouthKivu * C(w)
P(imported_case by +k) = 1 - exp( - sum_{w<=k} Lambda_i(w) )
```

`c_ip` is a single **corridor coefficient**: detected importations into *i* per confirmed case
in DRC province *p*. It bundles movement intensity along that corridor × P(travelling while
infectious) × (1 − point-of-entry interception) × P(the importation is laboratory-confirmed
and reported). Coefficients (×10⁻³, i.e. **importations per 1 000 confirmed cases**):

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | South Kivu |
|---|---|---|---|---|---|
| **Uganda** | **0.1748** | **0.1430** | 0.0159 | 0.0064 | 0.0159 |
| **South Sudan** | 0.0524 | 0.0033 | **0.1309** | 0.0065 | 0 |
| **Rwanda** | 0.0079 | 0.0790 | 0 | 0.0026 | **0.0922** |
| **Burundi** | 0.0045 | 0.0316 | 0 | 0.0045 | **0.1356** |
| **CAR** | 0.0084 | 0 | 0.1009 | 0.0841 | 0 |
| **Kenya** | 0.0134 | 0.0100 | 0.0033 | 0.0033 | 0.0067 |
| **Rep. of the Congo** | 0.0065 | 0.0065 | 0.0131 | **0.1632** | 0.0065 |
| **Tanzania** | 0.0042 | 0.0126 | 0 | 0.0042 | 0.0504 |
| **Zambia** | 0.0037 | 0.0075 | 0 | 0.0037 | 0.0112 |
| **Angola** | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0041 |

**Calibration — Uganda's row is the empirical anchor.** Two brackets from the repo:

* *Upper (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC
  accumulated ~1 040 confirmed cases between Uganda's first case (2026-05-15) and its last
  (2026-06-21) — 1.4 × 10⁻² importations per DRC confirmed case. This reflects an exceptional
  pathway (routine Congolese medical referral from Ituri into Hoima/Kampala, plus the
  DRC–Uganda trucking route), *before* Uganda closed official crossings on 2026-05-27.
* *Lower (post-closure).* Over the **2 754** DRC confirmed cases added between 2026-06-22 and
  2026-08-02, Uganda recorded **zero** importations → ≤ 1.1 × 10⁻³ per case by the rule of
  three; point estimate an order of magnitude below the early rate.

Uganda's coefficients are set so that (i) the model is **not falsified** by that zero —
expected 0.47 importations over the post-closure window, P(observe zero) = **0.63** — and
(ii) Uganda's four-week cumulative re-importation probability lands at 0.33 (§4). North
Kivu's coefficient is set at 0.82 × Ituri's: the Beni–Kasindi crossing is short and busy, but
Ituri contains the Bunia referral hub and four WHO-named DRC–Uganda corridors.

**Zero-history constraint.** Nine neighbours other than Uganda × 3 802 DRC confirmed cases
have produced **zero** detected importations to date. The chosen coefficients imply a total
historical expectation of **0.438** across those nine, i.e. P(observing zero) = **0.645** —
fully consistent with the record, so the parameters are not falsified by it. Per-neighbour
historical expectations (printed by the script): South Sudan 0.183, Rwanda 0.061, Kenya
0.049, CAR 0.035, Burundi 0.032, Rep. of the Congo 0.026, Tanzania 0.021, Zambia 0.016,
Angola 0.015.

Historical cross-check (web): the 2018–2020 Kivu outbreak (≈3 481 cases, ~23 months) produced
**4 imported cases into Uganda and zero into every other neighbour** — ~1.1 × 10⁻³ imported
cases per source case into the single most-connected neighbour and effectively zero elsewhere.
My forward coefficients sit in the same order of magnitude for Uganda and well below it for
everyone else, which is appropriate given that this outbreak's epicentre sits directly on the
Uganda frontier.

### (e) Local transmission

```
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```

* `q_i` = P(≥1 *detected* onward generation | importation). Branching process with
  negative-binomial offspring, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015): 0.16 at
  R = 0.3 (immediate isolation — Toth's "locally acquired under control"), 0.28 at R = 0.95,
  0.36 at R = 2, 0.40 at R = 2.9 (Toth's traveller R). Empirical anchors: **Uganda 2026** —
  15 importations produced one seeding event and 5 local cases (~7%, in a country with an
  exceptional response); **Uganda 2019** — 4 importations, no onward generation;
  **West Africa 2014** — Nigeria and Mali seeded onward transmission, Senegal did not.
  Assigned: CAR 0.38, South Sudan 0.32, Rep. of the Congo 0.30, Tanzania/Zambia/Angola 0.26,
  Burundi 0.25, Rwanda/Kenya 0.18, Uganda 0.14 — higher where first-case detection would be
  later. **These are structural priors**, informed by the in-repo readiness picture (average
  readiness score 58% among Priority 1 and 2 countries, unchanged 2026-06-07 → 2026-07-19).
* `g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability
  old enough to have produced *and had detected* an onward generation by +k. The EVD serial
  interval is ~15 days plus a detection lag, so an importation arriving in week +4 cannot show
  a detected second generation inside the window; the non-zero value at +1 allows for an
  importation that already occurred undetected before the anchor. This construction guarantees
  `local_transmission ≤ imported_case` and monotonicity by design.
* **No vaccine damping.** `pharma_summary.json` records **no licensed Bundibugyo vaccine** —
  only the PARTNERS and EBO-PEP trials in Ituri and a UK Phase I candidate-vaccine evaluation.
  Neighbours have no ring-vaccination tool with which to interrupt a seeded chain, so `q_i` is
  not reduced below the branching-process range.

### (f) Reporting floor

Probabilities are floored at 0.01 so that no cell reports 0.00 for a genuinely non-zero rare
event. Most `local_transmission` cells and the two lowest `imported_case` rows sit on this
floor; the unrounded values are tabulated in §5 so the differentiation is not lost.

### (g) `ANY_NEIGHBOUR`

`ANY = 1 − ∏_i (1 − p_i)` over the ten neighbours, computed from the **unrounded** model
probabilities under an explicit **approximate-independence** assumption. Unrounded rather than
rounded values are used because many cells sit on the 0.01 floor and aggregating ten floored
values would overstate the aggregate (1 − 0.99¹⁰ = 0.10 versus a true ~0.005 at +1 for local
transmission). The reported aggregate still satisfies `max_i p_i ≤ ANY ≤ Σ_i p_i` against the
reported per-neighbour values at every event × horizon (§6).

**Independence is an approximation and is wrong in a known direction:** a regional surge in
DRC raises every neighbour's hazard simultaneously, so the true joint distribution is more
dispersed than the product implies, and the correlation matters most between Uganda and South
Sudan (both fed by northern Ituri) and between Rwanda and Burundi (both fed by the
North Kivu / South Kivu axis).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO overall risk levels** (`context_summary.json`, WHO 2026-07-26): national risk in DRC
  **very high**; risk for countries sharing land borders with the affected countries **high**
  ("intense cross-border population movement, porous borders, insecurity and the expanding
  geographic spread"); other African-region countries **low**; global **low**. WHO judges the
  outbreak is **"uncontrolled"** and now the largest BDBV outbreak ever documented, with
  "sustained increase in transmission and mortality" and "many transmission chains … detected
  too late to prevent onward spread". Africa CDC (through 2026-08-01): risk very high in the
  affected provinces and **high for cross-border spread**.
* **The corridors WHO names** (2026-07-26): internationally, the **Ariwara–Aru–Mahagi**
  corridor links the affected area with Uganda's West Nile region *and onward to Eastern
  Equatoria State in South Sudan*; the **Bunia–Nizi–Mahagi**, **Bunia–Tchomia (Lake Albert)**
  and **Beni–Kasindi** corridors provide additional cross-border routes. Internally,
  **Butembo–Beni–Goma**, **Bunia–Komanda–Mambasa–Nia-Nia–Kisangani** and
  **Bunia–Mongbwalu–Wamba–Isiro**.
* **WHO/Africa CDC preparedness tiering** (unchanged 2026-06-07 → 2026-07-19): Priority 1A =
  DRC, Uganda; **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR,
  Republic of the Congo, Ethiopia, Kenya, Tanzania, Zambia**; Priority 3 all others. This is
  the best single in-repo statement of relative regional exposure and it orders the top of my
  ranking. Regional deployments were ongoing in Burundi, CAR and DRC as of 2026-07-19;
  earlier in South Sudan and Kenya. Angola, South Sudan and Tanzania completed *repeat*
  readiness assessments with significant improvement (2026-07-19).
* **Movement intensity.** DRC's monitored points of entry and control recorded **253 043
  movements on 2026-08-02** (Ituri 98 289, South Kivu 89 416, North Kivu 65 338), 98.0%
  screened; 266 159 on 1 August and 246 243 on 31 July. Activation is uneven: 100% of points
  in Ituri (60/60), North Kivu (18/18) and South Kivu (9/9), but only **30.3% in Haut-Uélé
  (10 of 33)** and **21.1% in Tshopo (4 of 19)** — and "activating the 23 priority points of
  entry and control of Haut-Uélé" has been INSP's standing required action every day since
  mid-July.
* **Countervailing measures.** 18 countries maintain advisories, entry restrictions,
  screening, quarantine requirements or transport disruptions (10 non-African, 8 African) as
  of 2026-07-17; Rwanda and Uganda are named among those restricting travellers who were in
  DRC/Uganda/South Sudan in the previous 21–30 days. Africa CDC and WHO explicitly recommend
  *against* travel and trade restrictions and instead urge open borders with strengthened
  screening — "in particular in the border areas around Mahagi, Aru and Ariwara".
* **Aggravating factors.** Contact follow-up 79.2% nationally on 2026-08-02 (75.3% on 30 July,
  78.0% on 31 July, 80.1% on 1 August) against a 95% operational threshold, with several
  health zones at 0% (Mahagi, Kambala, Boga on 30 July). Ituri case fatality 41.7% versus
  North Kivu 68.8% — WHO and INSP both read the gap as delayed detection, i.e. substantial
  undetected transmission, so true exportable prevalence exceeds the confirmed count. INSP's
  own research pillar (2026-07-27) attributes interprovincial and cross-border spread to
  **"uncontrolled movements of patients and of dead bodies, a large number of uncontrolled
  border crossing points, and corruption at intra- and inter-provincial control points"** —
  a direct statement that border surveillance leaks. Points of control are physically
  degradable (Miala burned, Avakubi vandalised, PoE staff sequestered, recorded in the repo).
* **Bodies in motion.** PoE teams intercepted and swabbed dead bodies on 25, 27 and 31 July
  and 1 and 2 August 2026, including a body travelling **Kasindi → Beni** (the Uganda
  corridor) on 1 August. Cross-border corpse repatriation is a realized pathway (a corpse
  transported from Kampala to Bunia was intercepted at Kasenyi on 19 May).

---

### Uganda — highest risk (imported +4 = **0.33**, local +4 = **0.04**)

**New to the neighbour set this run**, and by a wide margin the highest-risk target.

*Realized precedent, strongest in the region.* 15 of Uganda's 20 confirmed cases were
imported and 5 were locally acquired (`numerical_data_uganda_numerical_values.csv`); the
pathways are documented case by case in `spread_summary.json` — Congolese patients travelling
to Hoima and Kampala for care, a Ugandan driver who transported the index case, a Congolese
health worker liaising for Congolese nationals seeking care in Uganda, health workers of the
private facility that admitted case 1, and finally a **truck driver on the DRC–Uganda
international route** who developed symptoms on 15 June, entered Uganda on 19 June and was
isolated only on 20 June.

*Proximity of active transmission.* Four DRC health zones on or near the Ugandan border are
active: **Tchomia** (Lake Albert; 2 new confirmed cases on 2026-08-02, 43 cumulative, days
since last case = 0), **Mahagi** (last case 2026-07-27, 6 d), **Aru** (2026-07-22, 11 d),
**Ariwara** (2026-07-20, 13 d), with **Adja** (2026-07-26) and **Logo** (2026-07-24) just
behind them; on the North Kivu side **Beni** (3 new cases 2026-08-02) sits on the
Beni–Kasindi corridor. Bunia itself — the epicentre and the origin of the realized referral
pathway — reported new cases on 2026-08-02.

*Countervailing and strong.* Uganda has the region's best detection: 21 of 28 targeted points
of entry screening, 5 465 travellers screened per reporting cycle, **mobile laboratories at
the Bwera and Arua border points** operational through 11 July, digital Passenger Locator
Forms, nationwide non-trauma-death swabbing, all 831–836 contacts closed out with no
remaining follow-up, and official crossings with DRC **closed** since 2026-05-27 (still in
place as of 2026-07-19). A DRC–Uganda 90-day cross-border plan has built an 80-bed treatment
centre at Kasenyi and a diagnostic laboratory installed and inaugurated there on
23–24 July 2026.

*Why 0.33 and not higher.* Uganda has now gone **six consecutive weeks (2026-06-22 →
2026-08-02) with zero importations while DRC added 2 754 confirmed cases** — an order of
magnitude below its early-corridor leak rate. The far-north border cluster
(Aru/Ariwara/Mahagi/Adja/Logo) has been quiet 6–13 days at the anchor, and the epidemic's
centre of gravity has moved *west and south* (Nia-Nia, Haut-Uélé, Tshopo, and North Kivu down
to Lubero) rather than toward Uganda.

*Why 0.33 and not lower.* WHO states flatly (2026-07-12, 07-19, 07-26) that **"Uganda remains
at high risk of reintroduction because of the ongoing outbreak in the neighbouring Democratic
Republic of the Congo"** and names four active cross-border corridors; Africa CDC repeats in
every brief through 2026-08-01 that **Mahagi, Aru and Ariwara "require sustained cross-border
readiness even though Uganda's outbreak has been declared over"**. The border closure pushes
movement to **informal crossings** (WHO's own reading), IOM monitors 15 PoEs on this border
(the densest in the region), and DRC's weekly incidence is now ~2.3× what it was when
Uganda's importations occurred. Ending an outbreak removes the domestic chain; it does not
remove the corridor.

`q = 0.14` — the lowest assigned — because Uganda's realized record is one seeding event in
15 importations, and because Uganda absorbed four importations in 2019 with no onward
generation at all.

### South Sudan — second (imported +4 = **0.10**, local +4 = **0.03**)

*Exposure.* **Haut-Uélé**, which abuts South Sudan, remains active: 61 cumulative confirmed
cases and 34 confirmed deaths (case fatality 55.7%) across 5 of 13 health zones as of
2026-08-02, with Isiro confirming the province's single new case that day (19 cumulative,
11 deaths) and Wamba and Pawa on 1 August. Northern Ituri feeds the West Nile corridor that
WHO describes as running *onward to Eastern Equatoria State*. WHO states (2026-07-26) that
**"both Uganda and South Sudan remain at high risk of importation because of sustained
transmission along the major mobility corridors."**

*Porosity.* Only **10 of Haut-Uélé's 33 points are activated (30.3%)**, and activating the 23
priority points has been INSP's standing required action for three weeks; the Apodo point of
control at Gombari alone carried 3 177 crossings on 30 July, 19% of the provincial total.
INSP repeats daily that "cross-border exchanges with Uganda and South Sudan … continue to
favour transmission."

*Why lower than the prior run's 0.22.* Three reasons, all evidence-based: (i) **Haut-Uélé is
decelerating** — new confirmed cases per day fell 6 → 4 → 3 → 1 across 30 July – 2 August,
and its share of national incidence from 8.2% to 1.7%; (ii) the Ituri zones that actually
touch South Sudan have gone quiet (Aru 11 d, Ariwara 13 d, Logo 9 d at the anchor) and **no
confirmed case is yet within ~200 km of the South Sudan border** — Haut-Uélé's own border
zones (Aba, Faradje, Dungu) are unaffected; (iii) the prior run's +1 horizon (2026-08-02)
passed with no importation anywhere, so the zero-history record now stands at 3 802 cases.
Countervailing: Priority 1B, tabletop readiness exercise 2026-06-13, >80 frontline workers
trained in Juba (2026-07-05), and one of three high-priority countries completing a repeat
readiness assessment with significant improvement. Detection probability is lower than
Uganda's, which lowers the probability of the *observed* event while raising `q` (0.32).

### Rwanda — third (imported +4 = **0.07**, local +4 = **0.01**)

**Upgraded from 0.08 → 0.07 in level but materially upgraded in share of regional risk**, and
this is the biggest driver change of the run.

*North Kivu is accelerating and detecting late.* The province passed **400 confirmed cases**
on 1 August and reached **414 cases / 285 deaths, case fatality 68.8%** on 2 August — the
highest in the country, 27 points above Ituri, which INSP reads explicitly as **very late
detection** (209 community deaths cumulatively; 48% of the day's suspected cases were
community deaths; intra-treatment-centre mortality 35%). It now carries **31.0% of the day's
new cases**, up from ~11% of cumulative cases. Late detection means undetected chains, and
undetected chains travel.

*The map is moving south, toward Goma.* **Lubero** became North Kivu's twelfth affected health
zone with its first confirmed case (a death) on **2026-08-02**, and **Vuhovi** recorded a
re-introduction the same day (52 days after its closed episode); **Kalunguta** was re-affected
on 26 July and has confirmed cases on 31 July and 2 August. Lubero sits on the RN2 axis that
WHO names as the **Butembo–Beni–Goma** internal corridor — i.e. the road to the Rwandan
border. Goma's own health-zone episode remains `ended` (single case 2026-05-25).

*And a live exposure cluster sits on the Rwandan border.* The South Kivu cluster described in
§3(c) — 55 contacts under follow-up, **41 in cantonment**, 20 suspected cases isolated at
Lwiro, the Bukavu University Clinics and Katana — is in the Bukavu agglomeration, immediately
across the Ruzizi from Rusizi/Rubavu. All nine South Kivu points of entry are activated and
recorded 89 416 travellers on 2 August. The prior run characterised South Kivu as simply
"silent 60 days"; that is no longer the whole picture.

*Countervailing and strong.* Priority 1B; entry restrictions in force on travellers from
DRC/Uganda/South Sudan; high detection capacity (so an importation would be *found*, which
raises the observed-event probability while lowering onward spread — hence `q = 0.18`). The
affected North Kivu zones are still 200–350 km north of Goma and every South Kivu sample has
been negative.

### Burundi (imported +4 = **0.03**, local +4 = **0.01**)

Priority 1B, with regional WHO deployments ongoing as of 2026-07-19. Its natural basin is the
South Kivu / Uvira–Bujumbura axis, which has recorded **no confirmed case since 2026-05-29**
(65 days at the anchor) — but the cantonment cluster in the Bukavu area is the same corridor's
head, which is why Burundi's South Kivu coefficient is the highest in that column and why it
rises from the prior run's 0.03. Secondary exposure via the Goma/North Kivu axis (the repo
records Goma-campus students of the Lumière University of Bujumbura being sensitised, evidence
of student mobility). `q = 0.25`.

### Kenya (imported +4 = **0.03**, local +4 = **0.01**)

Second-order neighbour (no DRC land border; see §2). Exposure is (i) long-range: Nairobi is
recorded as an active response logistics corridor and the **responder-exportation pathway is
realized twice** (France 2026-06-24, Germany medevac reported to 2026-07-12), and (ii) via
Uganda's northern-corridor road and air links. Slightly *down* from the prior run's 0.05
because the Uganda channel is now weaker — Uganda's outbreak is over, with zero contacts
under follow-up — while the DRC responder-rotation channel is unchanged. Countervailing and
strong: WHO assessed Kenya's designated isolation units and finalised SOPs and operational
guidelines **specifically for an importation event** (2026-07-12); regional deployments ran
through 2026-06-21. Priority 2. High detection → `q = 0.18`.

### Central African Republic (imported +4 = **0.02**, local +4 = **0.01**)

Direction of travel favours CAR over the remaining neighbours: **Haut-Uélé** (Wamba, Isiro,
Pawa, Boma Mangbetu, Rungu) and **Tshopo** are the DRC provinces adjacent to Bas-Uélé, which
in turn borders CAR. The repo records a joint INSP/COUSP–WHO mission arriving in **Buta
(Bas-Uélé) on 2026-07-26** to bring the province "to a minimum level of readiness **from a low
base**", with a consignment of IPC materials and medicines delivered. But Bas-Uélé remains
unaffected, no case is within ~400–500 km of the CAR border, and Haut-Uélé is decelerating.
Priority 2 with regional deployments ongoing. Weak surveillance → the lowest detection
probability but the **highest `q = 0.38`**: an importation would most likely be recognised
only after onward spread.

### Republic of the Congo (imported +4 = **0.02**, local +4 = **0.01**)

Exposure is riverine/urban and requires one more geographic step: INSP flags Kisangani
(~1.6 m inhabitants, Tshopo) as raising "the risk of urban, riverine and air-borne spread",
and WHO notes Tshopo's role as "a major transport hub connecting north-eastern DRC with other
parts of the country"; the Congo River route runs Kisangani → Mbandaka → Kinshasa, and
Brazzaville faces Kinshasa. Hence the highest Tshopo coefficient of any neighbour. Against
that, **Tshopo has had no new confirmed case since 2026-07-29** (7 cumulative cases,
5 deaths), only 4 of its 19 points of control are activated, and Kinshasa remains unaffected.
Priority 2. `q = 0.30`.

### Tanzania (imported +4 = **0.02**, local +4 = **0.01**)

Lake Tanganyika / Kigoma exposure runs to South Kivu and Tanganyika provinces — South Kivu
silent 65 days but now carrying the cantonment cluster (hence the third-highest South Kivu
coefficient), Tanganyika never affected. Secondary exposure via Uganda/Rwanda/Burundi.
Priority 2; one of three high-priority countries completing a repeat readiness assessment with
significant improvement. `q = 0.26`.

### Zambia (imported +4 = **0.01**) and Angola (imported +4 = **0.01**)

Both border DRC only in the far south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda),
>1 500 km from any affected health zone, with no affected province adjacent. Priority 2;
Angola completed a repeat readiness assessment with significant improvement. Zambia ranks
marginally above Angola on the Kasumbalesa long-haul trucking corridor (**structural prior**);
their unrounded +4 values (0.0120 and 0.0100) preserve the ordering although both round to
0.01.

---

## 5. Reported and unrounded probabilities

Reported to 2 dp as written to the CSV, unrounded model values in brackets.

| Neighbour | imp +1 | +2 | +3 | +4 | loc +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| **Uganda** | 0.09 (.0876) | 0.17 (.1719) | 0.25 (.2528) | **0.33** (.3300) | 0.01 (.0018) | 0.01 (.0096) | 0.02 (.0230) | 0.04 (.0393) |
| **South Sudan** | 0.02 (.0247) | 0.05 (.0496) | 0.07 (.0747) | **0.10** (.1001) | 0.01 (.0012) | 0.01 (.0063) | 0.02 (.0155) | 0.03 (.0272) |
| **Rwanda** | 0.02 (.0167) | 0.03 (.0336) | 0.05 (.0512) | **0.07** (.0700) | 0.01 (.0005) | 0.01 (.0024) | 0.01 (.0060) | 0.01 (.0107) |
| **Burundi** | 0.01 (.0097) | 0.02 (.0183) | 0.03 (.0264) | 0.03 (.0350) | 0.01 (.0004) | 0.01 (.0018) | 0.01 (.0043) | 0.01 (.0074) |
| **Kenya** | 0.01 (.0071) | 0.01 (.0144) | 0.02 (.0220) | 0.03 (.0300) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0026) | 0.01 (.0046) |
| **Central African Republic** | 0.01 (.0061) | 0.01 (.0123) | 0.02 (.0186) | 0.02 (.0250) | 0.01 (.0003) | 0.01 (.0019) | 0.01 (.0046) | 0.01 (.0081) |
| **Tanzania** | 0.01 (.0048) | 0.01 (.0091) | 0.01 (.0135) | 0.02 (.0180) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0023) | 0.01 (.0040) |
| **Republic of the Congo** | 0.01 (.0042) | 0.01 (.0086) | 0.01 (.0132) | 0.02 (.0179) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0026) | 0.01 (.0046) |
| **Zambia** | 0.01 (.0028) | 0.01 (.0057) | 0.01 (.0088) | 0.01 (.0120) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0015) | 0.01 (.0026) |
| **Angola** | 0.01 (.0023) | 0.01 (.0048) | 0.01 (.0073) | 0.01 (.0100) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0012) | 0.01 (.0022) |
| **ANY_NEIGHBOUR** | 0.16 (.1569) | 0.29 (.2935) | 0.41 (.4128) | **0.52** (.5173) | 0.01 (.0049) | 0.03 (.0259) | 0.06 (.0620) | 0.11 (.1060) |

**Like-for-like comparison with the prior run.** `ANY_NEIGHBOUR` rises from 0.40 to 0.52 at
+4 for `imported_case`, but that is **entirely** the reframing: Uganda has moved from the
source set into the neighbour set. Recomputing the aggregate over the *same nine countries*
the prior run covered gives **0.08 / 0.15 / 0.21 / 0.28** for `imported_case` and
**0.003 / 0.017 / 0.040 / 0.069** for `local_transmission` — i.e. the regional risk excluding
Uganda has come **down** from 0.40 to 0.28 at +4, driven by the cooling of the far-north
border cluster, the flattening of DRC incidence, the deceleration of Haut-Uélé, and eleven
weeks of accumulated zero-importation evidence.

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for both aggregates. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by
  construction: `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon, against the reported values:
  imported +1 0.09 ≤ 0.16 ≤ 0.20; +2 0.17 ≤ 0.29 ≤ 0.33; +3 0.25 ≤ 0.41 ≤ 0.48;
  +4 0.33 ≤ 0.52 ≤ 0.64. local +1 0.01 ≤ 0.01 ≤ 0.10; +2 0.01 ≤ 0.03 ≤ 0.10;
  +3 0.02 ≤ 0.06 ≤ 0.12; +4 0.04 ≤ 0.11 ≤ 0.15. ✔
* 8 rows per neighbour × 10 neighbours + 8 aggregate rows = **88 rows**; header matches spec
  exactly; `days_from_anchor` equals `horizon_date − anchor_date` in every row; every
  `horizon_date` is a Sunday; every probability has exactly 2 dp. ✔
* `source_countries` = `DRC` in every row; **DRC never appears as a `neighbour_country`**. ✔
* Model not falsified by the observed record: nine non-Uganda neighbours,
  E[importations to anchor] = 0.438, P(observe zero) = 0.645, observed zero; Uganda
  post-closure window E = 0.465, P(0) = 0.628, observed zero. ✔

Verification was run twice — once inside `forecasts/spread/2026-08-04_spillover_model.py`
and once by an independent script that re-parsed the written CSV.

---

## 7. What changed since the 2026-07-28 prior, and why

1. **Uganda moved from source to neighbour.** Uganda's MoH declared the outbreak over on
   2026-07-28 (Africa CDC ESB No. 71, repeated in 74–76). `source_countries` is now `DRC`
   alone. Uganda enters as the **highest-risk neighbour** (imported +4 = 0.33) — the largest
   single change in the forecast. Kenya was retained rather than dropped, flagged as a
   second-order neighbour, for run-to-run comparability (§2).
2. **Source-pressure level revised down.** The prior run projected 616 confirmed cases for
   the week ending 2026-08-02; the realized figure is 540. I re-anchor on the realized level
   and halve the growth damping exponent (0.6 → 0.45), so the fitted 1.142 weekly ratio
   becomes 1.062 rather than 1.083 — projection 573/609/646/686 instead of 616/663/715/771.
3. **South Sudan reduced (0.22 → 0.10).** Haut-Uélé decelerated sharply (6 → 4 → 3 → 1 new
   cases/day over 30 July – 2 August; provincial share 8.2% → 1.7%), the Ituri zones that
   actually touch South Sudan went quiet (Aru 11 d, Ariwara 13 d, Logo 9 d at the anchor), no
   case is within ~200 km of the border, and the prior run's +1 horizon passed with no
   importation. The prior run's calibration also leaned on the *early* Uganda corridor rate
   (1.4 × 10⁻²), which the six-week post-closure zero has now decisively bracketed downward;
   this run calibrates against both brackets and against the historical Kivu rate.
4. **Rwanda's drivers strengthened.** North Kivu now carries 31.0% of new cases with a 68.8%
   case fatality that INSP reads as very late detection; **Lubero** (RN2 axis toward Goma)
   became newly affected on 2026-08-02 and **Vuhovi** recorded a re-introduction the same day;
   and a **live 41-person cantonment cluster with 20 isolated suspected cases sits in the
   Bukavu agglomeration on the Rwandan border**, which the prior run — treating South Kivu as
   simply "silent 60 days" — did not capture. Its level is 0.07 versus the prior 0.08 because
   the overall source pressure came down, but its *share* of non-Uganda regional risk rose
   from 17% to 22% of the summed nine-country risk, and its risk **relative to South Sudan
   nearly doubled**, from 0.37× to 0.70×.
5. **Burundi raised (0.03 → 0.03 reported, 0.0348 → 0.0350 unrounded, and up in share)** for
   the same South Kivu cluster reason; Tanzania likewise gains a South Kivu channel.
6. **Kenya reduced (0.05 → 0.03)** because its Uganda channel weakened when Uganda's outbreak
   ended with zero contacts under follow-up.
7. **Methodological change:** the prior run's `kappa_i × s_i` (single national basin share)
   is replaced by an explicit **province-resolved corridor-coefficient matrix** plus a
   separate cluster term. This makes the compositional shift from Ituri to North Kivu — and
   the Bukavu cluster — visible in the arithmetic rather than buried in a single basin share,
   and it removes the previous formulation's awkward implication that some neighbours leak
   more per case than Uganda.

---

## 8. Leading indicators to watch

1. **A confirmed case in Uganda.** The single most informative event. Watch Ugandan alerts
   from the West Nile districts (Arua, Zombo, Nebbi, Yumbe), Ntoroko/Hoima on Lake Albert, and
   Kasese on the Kasindi corridor; the mobile laboratories at **Bwera and Arua** are where it
   would first be confirmed. A case there roughly doubles Kenya's and Rwanda's second-order
   hazards as well.
2. **Whether Uganda relaxes its border closure now that its outbreak is over.** Reopening
   official crossings would restore the medical-referral and trucking pathways that produced
   all 15 of its importations — the single largest upside risk in this forecast.
3. **A confirmed case in a DRC health zone immediately on the South Sudan frontier** — Aba,
   Faradje or Dungu (Haut-Uélé) or the northern Aru-territory zones — or **activation of
   Haut-Uélé's 23 priority points of entry**. Either would justify roughly doubling South
   Sudan's hazard within a week; the first would justify more.
4. **Any positive sample from the South Kivu cluster** (Bagira, Lwiro, Katana, Bukavu
   University Clinics) or a confirmed case in **Bukavu, Uvira, Kadutu or Ibanda**. That would
   raise Rwanda and Burundi by a large factor, because Ruzizi/Rusizi and Uvira–Bujumbura
   crossing volumes are very high. Conversely, the cluster completing 21-day follow-up around
   21 August with no positive would remove most of the increment I have added this run.
5. **North Kivu's southward march.** A confirmed case in Lubero-adjacent zones further south
   (Kirumba, Kayna, Kanyabayonga) or in **Goma, Nyiragongo or Karisimbi** would be a step
   change for Rwanda. North Kivu's case fatality falling back toward Ituri's would be the
   reassuring counterpart, indicating detection is catching up.
6. **A case in Bas-Uélé** (Buta and the Aketi–Bondo axis) or a Tshopo health zone on the river
   west of Kisangani — moves CAR and Republic of the Congo up materially.
7. **DRC weekly incidence and detection quality.** Two consecutive weeks below ~400 confirmed
   cases, or contact follow-up sustained above 90%, would cut every hazard proportionally;
   >800/week or follow-up back below 75% would raise them.
8. **Degradation of the point-of-entry network** — further burnings or vandalism of points of
   control, staff detentions, or strike action by unpaid responders, all recorded in the repo —
   raises every land neighbour's coefficient directly. INSP's own finding of "corruption at
   intra- and inter-provincial control points" is the mechanism to watch.
9. **Another responder exportation** after France and Germany — would argue for raising Kenya
   specifically, as the dominant regional aviation and humanitarian-logistics hub.

---

## 9. Key uncertainties

* **The corridor coefficients `c_ip` are structural priors.** They are informed by named
  in-repo evidence (which health zones are active and when they last confirmed a case, WHO's
  named corridors, WHO/Africa CDC priority tiers, PoE activation rates and traveller volumes)
  and by one web-sourced structural fact (IOM monitors 15 Uganda–DRC versus 6 Uganda–South
  Sudan points of entry), but the repository contains **no quantitative bilateral cross-border
  flow data**. This is the largest single source of error, and the weights and the overall
  scale are only jointly identified by the two Uganda calibration brackets.
* **The calibration rests on one country's record.** Uganda's importation channel (Congolese
  medical referral into Kampala plus the trucking route) may be sui generis. The forecast is
  bracketed between the early rate (1.4 × 10⁻² per source case) and the post-closure rule-of-
  three ceiling (≤ 1.1 × 10⁻³), a factor of ~13; I sit near the lower bracket for Uganda and
  well below it for everyone else, but the choice within that range moves Uganda's +4 value
  between roughly 0.10 and 0.75.
* **Uganda's own number is regime-dependent.** 0.33 is a blend of a "corridor tight" regime
  (border closed, peak surveillance, six weeks of zeros) and a "corridor leaky" regime (the
  May–June pattern). If Uganda reopens crossings or stands down its response after the
  end-of-outbreak declaration, the leaky regime dominates and 0.33 is too low; if the closure
  and the mobile border laboratories persist, it is too high.
* **The South Kivu cluster's magnitude is a prior.** Its existence, size (78 listed /
  55 followed / 41 cantoned / 20 suspected isolated), location and all-negative sample record
  are in-repo facts; the conversion into 25/12/4/2 confirmed-case-equivalents is my judgment
  and is what carries most of Rwanda's and Burundi's increment this run.
* **Detection asymmetry cuts both ways.** `imported_case` is defined as a *detected,
  laboratory-confirmed* case. Low-capacity neighbours (CAR, South Sudan) have a lower
  probability of the *observed* event but a higher probability of an *undetected* importation
  seeding transmission. I capture this by raising `q_i`, but crudely — and it means the
  `imported_case` column systematically understates true importation for exactly the countries
  where a missed importation would be worst.
* **Confirmed cases understate true prevalence.** North Kivu's 68.8% case fatality, 209
  community deaths, 48% of the day's suspected cases being community deaths, and contact
  follow-up at 79.2% against a 95% threshold all imply real infectious prevalence well above
  the confirmed count, so every hazard is biased low if the ascertainment fraction holds.
  Against this, the 2026-07-22 harmonisation shows the series can also jump for purely
  administrative reasons.
* **`q_i` is a structural prior** grounded in branching-process theory (k = 0.18) and a thin
  empirical base: one seeding event in 15 importations (Uganda 2026), zero in four
  (Uganda 2019), two of three (West Africa 2014). The `local_transmission` column therefore
  carries wide uncertainty and almost all of it sits on the 0.01 reporting floor.
* **`ANY_NEIGHBOUR` independence** is an approximation; a DRC surge correlates all ten
  hazards, so the true aggregate distribution is more dispersed than the product implies.
* **Non-epidemiological shocks are not modelled:** armed-group escalation in Ituri/North Kivu
  displacing populations across the Uganda or South Sudan borders, funding shortfalls, or the
  threatened strike by unpaid frontline responders could each raise export pressure abruptly.
* **Provincial share drift is a prior.** North Kivu's continued rise from 25% to 30% of
  weekly incidence is extrapolated from four reporting days. If Ituri reasserts its ~88%
  share, Rwanda and Burundi are overstated and Uganda understated; if North Kivu overtakes
  Ituri, the reverse.
