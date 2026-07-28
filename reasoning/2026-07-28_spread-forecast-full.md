# Cross-border BDBV spillover-risk forecast — 2026-07-28

**Forecast date:** 2026-07-28 (Tuesday)
**Anchor:** 2026-07-25 — 3 200 cumulative laboratory-confirmed cases and 1 405 confirmed
deaths in DR Congo (`data/processed/DRC_numerical_data_daily.csv`, last row; corroborated by
`data/processed/DRC_numerical_data_daily_metadata.json`, INSP sitrep series). Uganda's
national dashboard is as of 2026-07-21 (20 cumulative confirmed, 15 imported, 5 local,
2 deaths, 0 contacts under follow-up). Qualitative summaries run through INSP 2026-07-26,
AfricaCDC 2026-07-21 and WHO AFRO 2026-07-19.
**Horizons:** weekly WHO AFRO reporting week-endings (Sunday — verified: the ten AfroWHO
report dates in `data/context-summaries/context_summary.json` are 2026-05-24 … 2026-07-19,
all Sundays). +1 = 2026-08-02 (8 d from anchor), +2 = 2026-08-09 (15 d),
+3 = 2026-08-16 (22 d), +4 = 2026-08-23 (29 d). Probabilities are cumulative.
**Output:** `forecasts/spread/2026-07-28_full.csv` (80 rows).
**Model script:** `forecasts/spread/2026-07-28_spillover_model.py` (reproduces the CSV).

---

## 1. Sources

### In-repo (all outbreak and risk figures)
| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases/deaths, weekly incidence, growth fit | 2026-07-25 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the INSP sitrep series (INRB-UMIE/BDBV2026-Data GitHub mirror) | 2026-07-25 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **calibration anchor**: 15 imported / 5 local confirmed cases, 831 contacts, 5 465 travellers screened | 2026-07-21 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new case 2026-06-21 | 2026-07-21 |
| `data/spread-summaries/spread_summary.json` | affected-country set, health-zone status / last-confirmed-case dates, border adjacency of affected zones, realized exportation pathways (Uganda, France, Germany) | INSP 2026-07-26 |
| `data/context-summaries/context_summary.json` | WHO regional risk levels, WHO/Africa CDC preparedness tiers, cross-border mobility, surveillance quality, insecurity | WHO 2026-07-19 / INSP 2026-07-26 |
| `data/npi-summaries/npi_summary.json` | Uganda border closure, PoE screening, travel measures by third countries, DRC–Uganda joint cross-border plan | 2026-07-26 |
| `data/pharma-summaries/pharma_summary.json` | treatment capacity; **no licensed BDBV vaccine — only PARTNERS and EBO-PEP trials in Ituri** | 2026-07-26 |

No prior `reasoning/<date>_spread-forecast-full.md` exists in the repository (directory was
empty); this is the first spread forecast in this series, so there is no prior to anchor on.

### Web (method and parameters only — no current-outbreak figures taken from the web)
| Source | URL | Used for |
|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507-8 (via PNAS/Lancet search, accessed 2026-07-28) | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | negative-binomial offspring distribution for EVD: R = 0.95 (95% CI 0.57–1.34), dispersion **k = 0.18** (95% CI 0.10–0.26) |
| CDC EID 2015;21(8) — *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control* (accessed 2026-07-28) | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | branching-process framework for P(onward transmission \| introduction); introduction-specific R values (travellers R = 2.9; locally acquired under control R = 0.3); delayed- vs immediate-control contrast |
| MDPI *Epidemiologia* 2022;3(1):7 — *Estimating Risk of Introduction of EVD from DRC to Tanzania: A Qualitative Assessment* (accessed 2026-07-28) | https://www.mdpi.com/2673-3986/3/1/7 | pathway-based risk framing: land/lake crossings carry ~2× the volume of air travel from DRC to neighbours; informal PoEs rarely screen; land route is the dominant introduction pathway |
| IOM Displacement Tracking Matrix — Uganda flow monitoring (accessed 2026-07-28) | https://dtm.iom.int/uganda | relative corridor structure: IOM monitors **15 PoEs on the Uganda–DRC border vs 6 on the Uganda–South Sudan border**, used as a structural prior for relative corridor intensity |
| PLOS Comput Biol 2024 — *Inferring country-specific import risk of diseases from the world air transportation network* (accessed 2026-07-28) | https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011775 | justification for a mobility-weighted, hazard-based import-risk formulation rather than distance alone |

**External cross-check, not used to set any number:** a search result surfaced an external
2026 modelling study (Epistorm "Spread Risk Assessment #3", https://epistorm.github.io/EBV2026/report_03_international.html,
and a Lancet Infect Dis recalibrated stochastic modelling study) reporting spillover
probabilities ordered Uganda ≫ South Sudan ≫ Rwanda > Burundi. Its **ordering** agrees with
the ranking derived below; its **levels** are for a different (longer, whole-outbreak)
horizon and were deliberately not adopted — every probability in the CSV is derived from the
in-repo evidence and the model in §3.

---

## 2. Frame

**Source (affected) countries: DRC; Uganda.**
`spread_summary.json` records DRC as `active` (last confirmed case 2026-07-25, 48 affected
health zones across five provinces — Ituri, North Kivu, South Kivu, Haut-Uélé, Tshopo — of
which 47 in active transmission as of 2026-07-23) and Uganda as `silent` (last confirmed case
2026-06-21; last patient discharged 2026-07-16; 42-day countdown started, Day 5 on 2026-07-19,
therefore ~Day 12 at the forecast date and Day 38 at horizon +4). Uganda is retained as a
source country for the whole window because the countdown does not complete until
~2026-08-27, i.e. after +4 — but it contributes essentially no export pressure (0 active
contacts, 0 cases for 37 days at anchor). **DRC is effectively the sole source of hazard.**

**Neighbour set (9), as specified:** Republic of the Congo, Central African Republic,
South Sudan, Rwanda, Burundi, Tanzania, Zambia, Angola, Kenya.

**Exclusions.** France (imported case notified 2026-06-24, an ALIMA intensive-care physician
who had worked five weeks in Bunia) and Germany (medevac of a US humanitarian logistics
worker infected in Bunia, reported to 2026-07-12) both appear in `spread_summary.json` as
country-level records but are **not land-border neighbours** and are excluded per spec. They
are nonetheless used as evidence that the responder-travel exportation pathway is *realized*,
which informs the long-range weights for Kenya (regional aviation/logistics hub — the repo
records Nairobi as an active response logistics corridor) and, to a lesser extent, Tanzania.
Ethiopia appears in WHO's Priority 2 list in the repo but is not a land neighbour of either
source country and is excluded.

---

## 3. Method

A mobility-weighted **Poisson importation hazard** coupled to a **branching-process
establishment** term. Script: `forecasts/spread/2026-07-28_spillover_model.py`.

**(a) Source pressure.** Weekly new confirmed cases in DRC, Sunday-ending:
92 · 216 · 229 · 258 · 240 · 226 · 350 · 339 · 460 (weeks ending 2026-05-24 … 2026-07-19),
then 777 in the six days to 2026-07-25. A log-linear fit to the six complete weeks
2026-06-14 … 2026-07-19 gives a weekly growth ratio of **1.133**. The final partial week is
inflated by the 2026-07-22 INSP harmonisation of the Ituri and North Kivu provincial
databases (+369 confirmed in one day, explicitly footnoted by INSP as not reflecting 24-hour
notifications only — `context_summary.json` item on data quality), so the **level** is
anchored on the run-rate over 20–25 July *excluding* 22 July: **571 confirmed cases/week**.
Growth is damped (exponent 0.6 on the fitted log-growth) because laboratory decentralisation
is expanding (16 diagnostic units in Ituri/North Kivu plus INRB Kinshasa and INRB-Goma, per
WHO 2026-07-19) and response capacity is scaling. Projection: **616, 663, 715, 771** confirmed
cases in weeks +1…+4 (2 764 total).

**(b) Importation hazard.** For neighbour *i* in week *w*:

    Lambda_i(w) = kappa_i * s_i(w) * N(w)
    P(imported_case by +k) = 1 - exp( - sum_{w<=k} Lambda_i(w) )

* `s_i(w)` — the share of national weekly incidence occurring in *i*'s **exposure basin**
  (the affected health zones that physically feed that border). Basins are read off the
  health-zone list in `spread_summary.json`; `s = 1.0` is used for the four long-range
  neighbours whose exposure is national (air / river / long-haul road) rather than adjacent.
* `kappa_i` — detected importations per basin case, i.e. movement intensity × probability of
  travelling while infectious × (1 − PoE interception) × probability the importation is
  laboratory-confirmed and reported.

**Calibration anchor (in-repo).** Uganda recorded **15 imported confirmed cases** while DRC
accumulated ~1 040 confirmed cases between Uganda's first case (2026-05-15) and its last
(2026-06-21) → `kappa_UG(early) = 15/1040 = 1.44e-2` detected importations per source
confirmed case. This is an *upper* bracket: it reflects an exceptional corridor (routine
Congolese medical referral from Ituri into Hoima/Kampala, plus the Uganda–DRC trucking route)
before Uganda closed official crossings on 2026-05-27. The complementary bracket comes from
the same series: over the 2 152 DRC confirmed cases added between 2026-06-22 and 2026-07-25,
Uganda recorded **zero** importations, implying post-closure `kappa_UG ≤ ~1.4e-3` — an order
of magnitude lower. Every neighbour's `kappa_i` is set as a fraction of `kappa_UG(early)`.

**Zero-history constraint.** Nine neighbours × 3 200 DRC confirmed cases have produced **zero**
detected importations to date. The chosen `kappa_i` imply a total historical expectation of
**0.52 importations** across the nine, i.e. P(observing zero) ≈ 0.60 — consistent with what
happened, so the parameters are not falsified by the record. The implied per-basin-case rates
and historical expectations are printed by the script:

| Neighbour | `kappa_i` | E[historical importations to 2026-07-25] |
|---|---|---|
| South Sudan | 1.79e-3 | 0.229 |
| Rwanda | 3.72e-4 | 0.101 |
| Central African Republic | 2.38e-4 | 0.023 |
| Burundi | 1.56e-4 | 0.042 |
| Kenya | 1.77e-5 | 0.057 |
| Tanzania | 7.21e-6 | 0.023 |
| Republic of the Congo | 5.91e-6 | 0.019 |
| Zambia | 4.47e-6 | 0.014 |
| Angola | 3.46e-6 | 0.011 |

**(c) Local transmission.**

    P(local_transmission by +k) = P(imported by +k) * q_i * g_k

* `q_i` = P(≥1 onward generation | importation). Branching process with negative-binomial
  offspring, `P = 1 - (k/(k+R))^k`, k = 0.18 (Althaus 2015). This gives 0.16 at R = 0.3
  (immediate isolation, CDC EID 2015 "locally acquired under control"), 0.28 at R = 0.95 and
  0.36 at R = 2 (delayed detection). The in-repo empirical anchor is Uganda: 15 importations
  produced one seeding event (the index case, hospitalised in Kampala before recognition),
  yielding 5 local cases → ~7–13 % per importation *in a country with an exceptional response*.
  Assigned: CAR 0.38, South Sudan 0.35, Republic of the Congo 0.32, Burundi/Angola 0.28,
  Tanzania/Zambia 0.25, Rwanda/Kenya 0.20 — higher where first-case detection is likely to be
  later. **These are structural priors** informed by the WHO readiness picture in the repo
  (average readiness score 58 % among Priority 1 and 2 countries, unchanged 2026-06-07 →
  2026-07-19; 30 of 47 Member States had updated readiness assessments by 2026-07-19).
* `g_k` = [0.15, 0.40, 0.65, 0.85] — the fraction of accumulated importation probability old
  enough to have produced *and had detected* an onward generation by +k. EVD serial interval
  is ~15 days plus a detection lag, so an importation in week +4 cannot show a detected second
  generation inside the window; the non-zero value at +1 allows for an importation that
  already occurred undetected before the anchor. This construction guarantees
  `local_transmission <= imported_case` and monotonicity by design.
* **No vaccine damping.** Unlike the 2018–20 Zaire-strain outbreak, there is no licensed
  Bundibugyo vaccine: `pharma_summary.json` records only the PARTNERS and EBO-PEP clinical
  trials in Ituri. Neighbours therefore have no ring-vaccination tool to interrupt a seeded
  chain, which is why `q_i` is not reduced below the branching-process range.

**(d) Reporting floor.** Probabilities are floored at 0.01 so no cell reports 0.00 for a
genuinely non-zero rare event. Most `local_transmission` cells sit on this floor; the
unrounded values are tabulated in §5 so the differentiation is not lost.

**(e) `ANY_NEIGHBOUR`** = `1 − ∏(1 − p_i)` over the nine neighbours, **computed from the
unrounded model probabilities** under an explicit *approximate-independence* assumption. It is
computed from unrounded rather than rounded values because most local-transmission cells sit
on the 0.01 floor, and aggregating nine floored values would overstate the aggregate
(1 − 0.99⁹ = 0.09 versus a true ~0.004 at +1). The reported aggregate still satisfies
`max_i p_i ≤ ANY ≤ Σ_i p_i` against the reported per-neighbour values at every horizon (see
§6). **Independence is an approximation and is optimistic in one direction:** a regional surge
in DRC raises every neighbour's hazard simultaneously, so the true aggregate is somewhat lower
than the independent product for the *upper* tail and the correlation matters most between
South Sudan and Rwanda/Burundi (all driven by the same national incidence).

---

## 4. Per-neighbour driver assessment

Common drivers (all from `context_summary.json` / `npi_summary.json` unless stated):

* **Direction of travel of the epidemic.** WHO (data as of 2026-07-12): the first case in
  Ariwara health zone "represents a further northward expansion of the outbreak towards the
  borders with South Sudan and Uganda, increasing the potential for cross-border spread through
  frequent population movement and trade." WHO (data as of 2026-07-19): cases in Adja plus the
  rapid rise in Nizi indicate "continued westward and northward expansion." Five new health
  zones (Pawa, Boma Mangbetu, Isiro in Haut-Uélé; Mahagi, Adja in Ituri) took DRC from 42 to 47
  affected zones in one WHO reporting week, and Rungu (Haut-Uélé) became the 48th on 2026-07-23.
* **WHO overall risk levels** (`context[49]`): national risk in DRC **very high**; risk for
  countries sharing land borders with the affected countries **high**, "because of intense
  cross-border population movement, porous borders, insecurity and the expanding geographic
  spread"; risk for other African-region countries **low**; global risk **low**. Africa CDC
  (through 2026-07-17): "overall risk remains very high in the affected provinces and high for
  cross-border spread."
* **WHO/Africa CDC preparedness tiering** (unchanged 2026-06-07 → 2026-07-19): Priority 1A =
  DRC, Uganda; **Priority 1B = South Sudan, Burundi, Rwanda**; **Priority 2 = Angola, CAR,
  Republic of the Congo, Ethiopia, Kenya, Tanzania, Zambia**; Priority 3 = all others. This is
  the single best in-repo statement of relative regional exposure and directly orders the top
  of my ranking. Regional deployments were ongoing in Burundi, CAR and DRC as of 2026-07-19;
  earlier in South Sudan and Kenya.
* **Countervailing measures.** 18 countries maintain travel advisories/entry restrictions/
  screening (10 non-African, 8 African) as of 2026-07-17; Rwanda and Uganda are named among
  countries restricting travellers who were in DRC/Uganda/South Sudan in the previous 21–30
  days. Africa CDC and WHO explicitly recommend *against* travel/trade restrictions and instead
  urge open borders with screening — in particular "in the border areas around Mahagi, Aru and
  Ariwara." On the DRC side, PoE/point-of-control screening covered 32 of 38 planned points
  (84.6 %) by 2026-06-07, and a DRC–Uganda 90-day cross-border plan (launched 2026-06-24) has
  built an 80-bed treatment centre at Kasenyi and a mobile laboratory (evaluated 2026-07-19),
  with a laboratory installed at Kasenyi/Tchomia on 2026-07-23.
* **Aggravating factors.** Contact follow-up 77.8 % nationally on 2026-07-25 (Ituri 75.6 %,
  Haut-Uélé 64.8 %) against a 95 % target, with 15 440 contacts under follow-up; Ituri test
  positivity 51.3 % on 2026-07-25 (WHO reads 37.9–63.3 % as "sustained intense transmission")
  — i.e. substantial undetected transmission, so true exportable prevalence exceeds confirmed
  counts. Insecurity: attacks on burial teams (Muchanga bridge, Nyankunde), the Nia-Nia
  treatment centre burned, and **point-of-control infrastructure itself attacked** (Miala PoC
  burned 2026-06-29; Avakubi PoC vandalised; five PoE staff sequestered 2026-06-15) — border
  surveillance is degradable. Uganda's border closure is explicitly flagged by WHO as pushing
  movement to **informal crossings**.

### South Sudan — highest risk (imported +4 = **0.22**)
Proximity: the outbreak is now *on* the relevant border. Aru health zone is described in
`spread_summary.json` as "on the border with Uganda and South Sudan (points of entry Ofoo,
Odhumoni, Ombayi, Sans Plainte, Vis-à-vis and Kengezi-Base)" and returned to active status
with a new case on 2026-07-17 after six silent weeks. Ariwara (first case 2026-07-11, 7
confirmed, last case 2026-07-20) and Mahagi (last case 2026-07-25) and Adja (11 confirmed,
last case 2026-07-25) and Logo (last case 2026-07-23) are all active. Haut-Uélé — which abuts
South Sudan — went from first case 2026-06-25 to **38 confirmed cases, 20 deaths (CFR 52.6 %)
across 5 of 13 health zones by 2026-07-25**, with Isiro alone at 12 cases / 7 deaths; INSP's
required action is "activating the 23 priority points of entry and control of Haut-Uélé."
Days since last case in the basin: 0–5. Corridors: INSP repeats in every report that Ituri has
a "long and porous border with Uganda and South Sudan" and calls for cross-border coordination
with both. Countervailing: South Sudan is Priority 1B, ran a readiness tabletop exercise on
2026-06-13, trained >80 frontline workers in Juba (2026-07-05) and was one of three
high-priority countries completing a *repeat* readiness assessment with significant
improvement (2026-07-19). Downweighting: the corridor is materially thinner than the Ugandan
one (IOM monitors 15 Uganda–DRC PoEs vs 6 Uganda–South Sudan PoEs — structural prior), the
main pull for northern Ituri is Arua in Uganda rather than South Sudan, and South Sudan's
detection probability is lower than Uganda's, which lowers the probability of the *observed*
event. Net: `kappa` set at 12.4 % of the early-Uganda rate on a basin rising from 4.0 % to
6.0 % of national incidence.

### Rwanda — second (imported +4 = **0.08**)
Basin = North Kivu (~8 % of national cases; Ituri holds 88.6–89.3 %). Active North Kivu zones
(Beni, Butembo, Katwa, Kyondo, Musienene, Oicha — several with cases on 2026-07-24/25) sit
250–350 km north of Goma on the RN2 trade axis; the Goma health zone's own case is dated
2026-05-25 and its episode is `ended`, and South Kivu has been silent 60 days
(Miti-Murhesa, last case 2026-05-26). Corridor: Goma–Rubavu is a very high-volume crossing
(structural prior), and the repo records a *realized* long-distance transit pattern — a
traveller from Bukavu **via Kigali and Uganda** detected at the Ofoo PoE on 2026-05-19.
Countervailing: Rwanda is Priority 1B, has imposed entry restrictions on travellers from
DRC/Uganda/South Sudan, and has high detection capacity (so an importation would be found,
which raises the observed-event probability while lowering onward spread — hence a low
`q = 0.20`). North Kivu's markedly higher CFR is read by WHO as delayed detection, implying
undetected chains closer to Goma than the confirmed map shows — this is the main upside risk.

### Kenya — third (imported +4 = **0.05**)
No land border with DRC; exposure is (i) via Uganda, currently silent with zero contacts under
follow-up, and (ii) long-range: Nairobi is named in the repo as an active response logistics
corridor ("logistics corridors from Kinshasa, Nairobi and Dakar remained operational"), and the
**responder-exportation pathway is realized twice** (France 2026-06-24, Germany medevac). Basin
= national incidence at a very small `kappa` (1.77e-5). Countervailing and strong: WHO reported
on 2026-07-12 that Kenya's designated isolation units and preparedness facilities were assessed
and SOPs finalised specifically for an importation event; regional deployments were ongoing in
Kenya through 2026-06-21. Priority 2. Detection probability high → `q = 0.20`.

### Burundi (imported +4 = **0.03**)
Priority 1B on WHO's list, which is why it ranks above CAR/Tanzania despite an inactive
adjacent basin: its natural basin (South Kivu / Uvira–Bujumbura) has recorded **no case since
2026-05-26**, 60 days at anchor. Residual exposure is via the Goma/North Kivu axis (the repo
records Goma-campus students of Lumière University of Bujumbura being sensitised, evidencing
student mobility). Regional WHO deployments to Burundi were ongoing as of 2026-07-19.

### Central African Republic (imported +4 = **0.02**)
Direction of travel favours CAR over the remaining neighbours: Haut-Uélé (Wamba, Isiro, Pawa,
Boma Mangbetu, Rungu) and Tshopo are the DRC provinces adjacent to Bas-Uélé, which in turn
borders CAR, and INSP states that "the recent appearance of new foci in Haut-Uélé confirms a
progressive extension of the affected zones." But no case is yet within ~400–500 km of the CAR
border and Bas-Uélé is unaffected. Priority 2, with regional deployments ongoing as of
2026-07-19. Weak surveillance → lowest detection probability but **highest** `q = 0.38`: an
importation would most likely be recognised only after onward spread.

### Tanzania (imported +4 = **0.02**)
Lake Tanganyika / Kigoma exposure runs to South Kivu and Tanganyika provinces — South Kivu
silent 60 days, Tanganyika never affected. Secondary exposure via Uganda/Rwanda/Burundi.
Priority 2; one of three high-priority countries completing a repeat readiness assessment with
significant improvement (WHO 2026-07-19). Land/lake pathways carry ~2× air volume from DRC to
neighbours (MDPI 2022, method source), which keeps this above Zambia/Angola.

### Republic of the Congo (imported +4 = **0.02**)
Exposure is riverine/urban and requires one more geographic step. INSP (2026-07-12) flags
Kisangani (~1.6 million people, Tshopo) as raising "the risk of urban, riverine and air-borne
spread," and WHO notes Tshopo's role as "a major transport hub connecting north-eastern DRC
with other parts of the country." The Congo River route runs Kisangani → Mbandaka → Kinshasa,
and Brazzaville faces Kinshasa. Tshopo currently has 4 confirmed cases (all imported from
Nia-Nia) and had gone 11 days without a new confirmed case at anchor; Kinshasa is unaffected
(one suspected case investigated, travelled from Butembo). Priority 2.

### Zambia (imported +4 = **0.01**) and Angola (imported +4 = **0.01**)
Both border DRC only in the far south/west (Haut-Katanga/Lualaba; Kongo Central/Kwango/Lunda),
>1 500 km from any affected health zone, with no affected province adjacent. Priority 2. Angola
completed a repeat readiness assessment with significant improvement (WHO 2026-07-19). Zambia
ranks marginally above Angola on the Kasumbalesa long-haul trucking corridor (structural
prior). Their unrounded +4 values (0.0123 and 0.0095) preserve the ordering even though both
round to 0.01.

---

## 5. Reported and unrounded probabilities

Reported (2 dp, as written to the CSV), with unrounded model values in brackets.

| Neighbour | imported +1 | +2 | +3 | +4 | local +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|
| South Sudan | 0.04 (.0431) | 0.09 (.0946) | 0.15 (.1543) | **0.22** (.2214) | 0.01 (.0023) | 0.01 (.0132) | 0.04 (.0351) | 0.07 (.0659) |
| Rwanda | 0.02 (.0193) | 0.04 (.0393) | 0.06 (.0599) | **0.08** (.0812) | 0.01 (.0006) | 0.01 (.0031) | 0.01 (.0078) | 0.01 (.0138) |
| Kenya | 0.01 (.0109) | 0.02 (.0224) | 0.03 (.0348) | **0.05** (.0479) | 0.01 (.0003) | 0.01 (.0018) | 0.01 (.0045) | 0.01 (.0081) |
| Burundi | 0.01 (.0081) | 0.02 (.0166) | 0.03 (.0255) | 0.03 (.0348) | 0.01 (.0003) | 0.01 (.0019) | 0.01 (.0046) | 0.01 (.0083) |
| Central African Republic | 0.01 (.0044) | 0.01 (.0099) | 0.02 (.0166) | 0.02 (.0247) | 0.01 (.0002) | 0.01 (.0015) | 0.01 (.0041) | 0.01 (.0080) |
| Tanzania | 0.01 (.0044) | 0.01 (.0092) | 0.01 (.0143) | 0.02 (.0197) | 0.01 (.0002) | 0.01 (.0009) | 0.01 (.0023) | 0.01 (.0042) |
| Republic of the Congo | 0.01 (.0036) | 0.01 (.0075) | 0.01 (.0117) | 0.02 (.0162) | 0.01 (.0002) | 0.01 (.0010) | 0.01 (.0024) | 0.01 (.0044) |
| Zambia | 0.01 (.0027) | 0.01 (.0057) | 0.01 (.0089) | 0.01 (.0123) | 0.01 (.0001) | 0.01 (.0006) | 0.01 (.0014) | 0.01 (.0026) |
| Angola | 0.01 (.0021) | 0.01 (.0044) | 0.01 (.0069) | 0.01 (.0095) | 0.01 (.0001) | 0.01 (.0005) | 0.01 (.0013) | 0.01 (.0023) |
| **ANY_NEIGHBOUR** | 0.10 (.0951) | 0.19 (.1941) | 0.29 (.2948) | **0.40** (.3951) | 0.01 (.0043) | 0.02 (.0243) | 0.06 (.0623) | 0.11 (.1131) |

---

## 6. Self-check

* All probabilities ∈ [0, 1]; no cell is 0.00 or 1.00. ✔
* Non-decreasing across +1 → +4 for every neighbour × event and for the aggregate. ✔
* `local_transmission ≤ imported_case` at every neighbour × horizon (guaranteed by
  construction: `q_i · g_k < 1`). ✔
* `max_i p_i ≤ ANY ≤ Σ_i p_i` at every event × horizon (against the reported values):
  imported +1 0.04 ≤ 0.10 ≤ 0.13; +2 0.09 ≤ 0.19 ≤ 0.22; +3 0.15 ≤ 0.29 ≤ 0.33;
  +4 0.22 ≤ 0.40 ≤ 0.46. local +1 0.01 ≤ 0.01 ≤ 0.09; +2 0.01 ≤ 0.02 ≤ 0.09;
  +3 0.04 ≤ 0.06 ≤ 0.12; +4 0.07 ≤ 0.11 ≤ 0.15. ✔
* 8 rows per neighbour × 9 neighbours + 8 aggregate rows = **80 rows**; header matches spec. ✔
* Affected countries appear only in `source_countries`, never as `neighbour_country`. ✔

---

## 7. Leading indicators to watch

1. **A confirmed case in a DRC health zone immediately on the South Sudan frontier** — Aba,
   Faradje or Dungu (Haut-Uélé) or the northern Aru-territory zones. This would justify roughly
   doubling the South Sudan hazard within a week.
2. **Alerts or suspected cases notified from South Sudan's Yei/Morobo/Kaya corridor or from
   Western Equatoria**, and any activation of the 23 Haut-Uélé priority points of entry.
3. **A case in Bas-Uélé or in a Tshopo health zone on the river axis west of Kisangani** —
   moves CAR and Republic of the Congo up materially.
4. **Any confirmed case in Goma, Nyiragongo, Karisimbi, Bukavu or Uvira** — would raise Rwanda
   and Burundi by a large factor because border volumes there are very high; conversely each
   further silent week in South Kivu lowers Burundi.
5. **Uganda's 42-day countdown** (Day ~12 at forecast date, completion ~2026-08-27). Failure —
   a new Ugandan case — would re-open the Uganda→Kenya/Tanzania/Rwanda second-order channel and
   would also signal that informal crossings are leaking.
6. **DRC weekly incidence and Ituri test positivity.** Positivity fell below ~30 % or weekly
   confirmed cases below ~350 for two consecutive weeks would cut all hazards proportionally;
   the reverse (>900/week) would raise them.
7. **Degradation of the point-of-entry network** (further burnings/vandalism of points of
   control, staff detentions, strike action by unpaid responders — all recorded in the repo)
   directly raises `kappa` for every land neighbour.
8. **Another responder exportation** after France and Germany — would argue for raising Kenya
   specifically, as the dominant regional aviation and humanitarian-logistics hub.

## 8. Key uncertainties

* **The corridor weights `kappa_i` and basin shares `s_i` are structural priors.** They are
  informed by named in-repo evidence (which health zones are active, WHO priority tiers, PoE
  descriptions, mobility statements) and by one web-sourced structural fact (IOM monitors 15
  Uganda–DRC vs 6 Uganda–South Sudan points of entry), but the repository contains no
  quantitative bilateral cross-border flow data. This is the largest single source of error.
* **The single calibration anchor is Uganda**, whose importation channel (Congolese medical
  referral into Kampala) may be sui generis and not transferable. The forecast is bracketed
  between `kappa_UG(early)` = 1.44e-2 and post-closure `kappa_UG` ≤ 1.4e-3; all neighbours sit
  well below both.
* **Detection asymmetry cuts both ways.** The `imported_case` event is defined as a
  *laboratory-confirmed detected* case. Low-capacity neighbours (CAR, South Sudan) have a lower
  probability of the observed event but a higher probability of an *undetected* importation
  seeding transmission — captured by raising `q_i`, but crudely.
* **Confirmed cases understate true prevalence.** Ituri positivity of 51.3 % on 2026-07-25 and
  contact follow-up at 75.6 % imply real infectious prevalence well above the confirmed count,
  so all hazards are biased low if the ascertainment fraction stays constant. Against this, the
  2026-07-22 harmonisation shows the series can also jump for purely administrative reasons.
* **Independence in `ANY_NEIGHBOUR`** is an approximation; a surge in DRC correlates all nine
  hazards, so the aggregate distribution is more dispersed than the product implies.
* **`q_i` (onward-transmission given importation) is a structural prior** grounded in
  branching-process theory (k = 0.18) and one realized data point (Uganda: 1 seeding event in
  15 importations). With such a thin empirical base the local-transmission column carries wide
  uncertainty; almost all of it sits on the 0.01 reporting floor.
* **Non-epidemiological shocks not modelled:** armed-group escalation in Ituri/North Kivu
  displacing populations across the Uganda/South Sudan borders, funding shortfalls, or the
  threatened strike by unpaid frontline responders (WHO, 2026-07-05) could each raise export
  pressure abruptly and are not represented in the hazard.
