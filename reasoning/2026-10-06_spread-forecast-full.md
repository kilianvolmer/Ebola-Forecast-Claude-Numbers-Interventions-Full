# Cross-border BDBV spillover-risk forecast - 2026-10-06

**Forecast date:** 2026-10-06 (Tuesday), from the pipeline runtime contract.  
**Information cutoff:** 2026-10-06T00:00Z.  
**Source country:** **DRC** - the *source* of spillover, never a forecast target here.

**Anchor:** **2026-10-02 - 8442 cumulative laboratory-confirmed cases and 4080 confirmed deaths** (crude CFR 48.33%), the last row of `data/processed/DRC_numerical_data_daily.csv`.

**Horizons (cumulative):** **+1 = 2026-10-11 (9 d from anchor)**, **+2 = 2026-10-18 (16 d from anchor)**, **+3 = 2026-10-25 (23 d from anchor)**, **+4 = 2026-11-01 (30 d from anchor)**.

**Output:** `forecasts/spread/2026-10-06_full.csv` - 80 rows = 9 neighbours x 2 events x 4 horizons + 8 `ANY_NEIGHBOUR` rows.

**Model script:** `reasoning/code/2026-10-06_spillover_model.py` (copy at `forecasts/spread/2026-10-06_spillover_model.py`). It reads the in-repo series at run time, writes the CSV, writes this file, and executes the full self-check against the CSV it has just written. Every number below is printed by that script.

**Headline:** `ANY_NEIGHBOUR` `imported_case` = **0.087 / 0.199 / 0.301 / 0.393** across +1...+4. The three highest-risk neighbours at +4 are **Uganda 0.182**, **Central African Republic 0.092** and **South Sudan 0.069**.


---

## 1. Sources

### In-repo (every current-outbreak figure traces to one of these)

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | DRC cumulative confirmed cases and deaths; daily and weekly incidence; the growth fit; **the anchor** | 2026-10-02 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda case series; last new confirmed case **2026-06-21**, zero thereafter | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` + `_metadata.json` | **calibration anchor**: 15 imported / 5 local confirmed cases, 20 cumulative, 2 deaths, 0 active contacts, 5 465 travellers screened; dashboard frozen at 2026-07-28 | 2026-07-28 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status; per-province and per-health-zone last-confirmed-case dates; INSP N deg 135-141 quoted verbatim; **Alimbongo (North Kivu) declared affected 2026-10-02**; Dungu (Haut-Uele) and its South Sudan border; Sud Ubangi's second case | INSP 2026-10-03 |
| `data/context-summaries/context_summary.json` | WHO risk levels and country priority tiers; repeat-readiness scores; named cross-border corridors; PoE traveller volumes | WHO ext. 19, data as of 2026-09-20 |
| `data/npi-summaries/npi_summary.json` | point-of-entry activation and screening; provincial reporting completeness; Uganda's PoE screening, border closure and mobile laboratories at Bwera and Arua | INSP 2026-10-03 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO SAGE (2026-08-19) holds the evidence insufficient for programmatic ERVEBO use against BDBV | 2026-10-03 |
| `data/processed/README_bdbv2026_mobility_data.md` | the DRC->Uganda point-of-entry passenger table: Ariwara/Odramacaku 448/day, Aru/Vurra 566, Binza/Busanza 131, Boga/Ntoroko 264, **Kamango/Busunga 1 308**, Mahagi/Goli 593, **Mutwanga/Mpondwe 1 047** (Imperial College MRC GIDA, retrieved 2026-05-18) | static |
| `forecasts/all/spread/2026-09-29_full.csv` + `forecasts/all/reasoning/2026-09-29_all-forecast-full.md`; `forecasts/spread/2026-09-22_full.csv` + `reasoning/2026-09-22_spread-forecast-full.md` | priors, compared against in section 7 | - |

### Web (method, parameters and historical precedent only - no current-outbreak figure is taken from the web)

| Source | URL | Used for |
|---|---|---|
| Althaus CL. *Ebola superspreading.* Lancet Infect Dis 2015;15:507-8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | negative-binomial offspring distribution for EVD, dispersion **k = 0.18**, R = 0.95 -> the `1 - (k/(k+R))^k` establishment kernel behind `q_i` |
| Toth DJA et al. *Estimates of Outbreak Risk from New Introductions of Ebola...* Emerg Infect Dis 2015;21(8):1402-8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | introduction-specific reproduction numbers (travellers R = 2.9, locally acquired R = 0.3) bracketing `q_i` |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | historical spillover precedent: Kivu 2018-2020 (3 470 cases) produced **4 imported cases into Uganda and zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) crossed no border |
| Chamla D, Belizaire MRD et al., *...risk of cross-border spillover from Bundibugyo virus...*, Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext | external ordering cross-check only (Uganda 94.2%, South Sudan 69.3%, Rwanda 3.0%, Burundi 0.4%). **Its 12-week window has now elapsed with zero importations into South Sudan** - a documented over-prediction, used as a caution |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | order-of-magnitude sanity bound on per-traveller importation rates |

All web sources were used for method, parameters or historical precedent only. No operational biological, laboratory, clinical or protocol material was sought, opened or used; the forecast needs none.


---

## 2. Frame

### Neighbour set (9)

**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** - DRC's land-border neighbours.

* **Uganda is a target, not a source.** `spread_summary.json` carries Uganda at country level with status `ended`, first case 2026-05-15, **last confirmed case 2026-06-21**; its Ministry of Health declared the outbreak over on 2026-07-28 and the national dashboard is frozen at that date. Any confirmed case in Uganda now is a **re-introduction**, which is exactly what `imported_case` captures.
* **Kenya is excluded.** It has no land border with DRC. It was carried in error in the runs up to 2026-09-22 and dropped from 2026-09-29; this run keeps it out, so the CSV has 80 rows rather than 88.
* **France and Germany are excluded**: isolated imported / medevac cases, no border with DRC. They are used only as evidence that the responder-travel exportation pathway is realised.
* **DRC never appears as a `neighbour_country`.**

### The anchor

`anchor_date` = **2026-10-02**, the latest date on or before the cutoff on which the DRC series reports either cumulative confirmed cases or deaths: **8442 confirmed cases / 4080 confirmed deaths**. Verified in code against the runtime contract.

### Horizons

The first four Sundays strictly after `forecast_date` 2026-10-06 (a Tuesday), derived in code rather than typed: **2026-10-11** (+1, 9 d), **2026-10-18** (+2, 16 d), **2026-10-25** (+3, 23 d), **2026-11-01** (+4, 30 d). Sunday is the WHO AFRO / INSP reporting week-ending throughout this outbreak.

Probabilities are **cumulative**: the chance the event is observed at least once **after the information cutoff** and by `horizon_date`, including in countries that have had cases before. The exposure window therefore runs from the cutoff, not from the anchor: +1 = 5 days, +2 = 12 days, +3 = 19 days, +4 = 26 days.


---

## 3. What has changed since the last run

The most recent prior for this task is **2026-09-29** (`forecasts/all/spread/2026-09-29_full.csv`, same 9-neighbour / 80-row specification); the last run in this directory is 2026-09-22, which still carried Kenya. Both are compared in section 7.

**No neighbour has reported a BDBV case.** A scan of `spread_summary.json` returns country records only for **Uganda** (`ended`, last confirmed case 2026-06-21), **France** (`ended`) and **Germany** (medevac, `active`); the latter two are not land neighbours. The low-probability side of this forecast has now been correct in every prior run.

Four in-repo developments drive this run:

1. **The national decline has stalled.** Sunday-ending weekly confirmations ran 572 -> 475 -> 383, but the last five observed days (2026-09-28..10-02: 55, 53, 76, 76, 66) average **65.2/day** against the preceding full week's **54.7/day**. The rolling 7 days to the anchor total **453 (64.71/day)** against **375 (53.57/day)** for the preceding seven - a **20.8% rise**. The 2026-09-29 run projected continued decline; that is no longer the central read.
2. **Alimbongo (North Kivu) became the 64th affected health zone on 2026-10-02** with 4 confirmed cases, 2 of them community deaths confirmed by post-mortem swab (INSP N deg 141; Africa CDC sitrep No. 132 independently confirms). North Kivu moves to 17 of 34 health zones affected, with community transmission described as active and sustained. Alimbongo was on WHO's two-week invasion-risk list - the second validated prediction from that list after Dungu, which is why it is treated as evidence rather than speculation.
3. **Dungu has gone quiet.** The Haut-Uele health zone that borders South Sudan, affected 2026-09-18, has reported **no further case in the 14 days to the anchor**. Haut-Uele's own daily confirmations over 2026-09-26..10-02 run 3, 4, 5, 4, 2, 3, 3 = **24 cases, 3.43/day**, flat to slightly down. This is the single largest downward revision of the run.
4. **Sud Ubangi has gone quiet too.** Its second case - a *living* case in Bulu health zone, the signal that the chain had not stopped with the imported index case - was confirmed 2026-09-22, and **no third case has followed in 10 days**. WHO ext. 19 records 100% contact follow-up in the province.


---

## 4. Method, and every judgment call in it

```
Lambda_i(t) = sum_p  c_ip * m_p * share_p(t) * cases(t)  +  c_i,SouthKivu * C(t)
P(imported_case by +k)      = 1 - exp( - sum_{cutoff < t <= horizon_k} Lambda_i(t) )
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
```
This guarantees both coherence constraints **by construction**: the cumulative intensity is non-decreasing in k, and `q_i * g_k <= 1` forces `local_transmission <= imported_case`.

### (a) Source pressure - `cases(t)`

| week ending | 2026-09-13 | 2026-09-20 | 2026-09-27 |
|---|---|---|---|
| new confirmed | 572 | 475 | 383 |

Two log-linear fits on log daily incidence, then a blend and a shrinkage - a **named judgment call**, because the two windows disagree in sign at this anchor:

* `r(14 d)` = **+0.02133/day** (the recent rebound)
* `r(28 d)` = **-0.01494/day** (the late-September decline)
* blended at `FIT_BLEND_SHORT = 0.50` -> **+0.00319/day**, damped by `DAMPING = 0.55` -> **r_used = +0.00176/day** (x1.0124 per week)

Taking the 14-day fit alone would extrapolate a five-day rebound for a month; taking the 28-day fit alone would ignore it. The blend is deliberately agnostic and the damping exponent 0.55 is a **structural prior** held unchanged since the 2026-08-11 run. Projected exposure between the cutoff and each horizon: **+1 = 328** confirmed cases, **+2 = 791** confirmed cases, **+3 = 1260** confirmed cases, **+4 = 1735** confirmed cases.

### (b) Province split - `share_p(t)`

| province | Ituri | North Kivu | Haut-Uele | Tshopo | Bas-Uele | Sud Ubangi |
|---|---|---|---|---|---|---|
| base share | 0.600 | 0.320 | 0.053 | 0.015 | 0.009 | 0.003 |
| drift/week | -0.0060 | -0.0020 | +0.0040 | +0.0020 | +0.0015 | +0.0005 |

**Haut-Uele's 0.053 is measured** (24 confirmations over 2026-09-26..10-02 against the national 453 in the same window, from INSP N deg 135-141 as quoted verbatim in `spread_summary.json`). Sud Ubangi's 0.003 reflects a province that has notified nothing since 2026-09-22. **Limitation, stated plainly:** the exact Ituri / North Kivu / Tshopo / Bas-Uele split for 2026-09-26..10-02 could not be extracted at this run, so those four are carried from the last measured weekly split (2026-09-20..26: Ituri 61.3%, North Kivu 30.6%, Tshopo 1.0%, Bas-Uele 0.8%) and renormalised against the measured Haut-Uele share. A +/-5 point error in the Ituri/North Kivu split moves Uganda's +4 probability by roughly +/-0.01 and changes no ordering.

### (c) Detection multipliers - `m_p`

| province | Ituri | North Kivu | Haut-Uele | Tshopo | Bas-Uele | Sud Ubangi |
|---|---|---|---|---|---|---|
| m_p | 1.0 | 1.0 | 1.0 | 1.0 | 2.5 | 2.2 |

**Bas-Uele 2.5**: the thinnest border network in the country (34-39% of its points of control activated, no trained personnel at the crossings, no treatment or transit centre, no ambulance, absent from the national point-of-entry table), and the only province whose incidence is rising. **Sud Ubangi 2.2**, cut from 2.3 because reporting has partly recovered and WHO ext. 19 records 100% contact follow-up there. Both are **structural priors**; each underlying fact is in-repo.

### (d) Corridor coefficients - `c_ip`

Units 1e-3 detected importations into neighbour *i* per confirmed case in DRC province *p*. Each bundles corridor movement intensity x P(travelling while infectious) x (1 - point-of-entry interception) x P(the importation is confirmed and reported).

| neighbour | Ituri | North Kivu | Haut-Uele | Tshopo | Bas-Uele | Sud Ubangi | South Kivu |
|---|---|---|---|---|---|---|---|
| Uganda | 0.1150 | 0.1500 | 0.0170 | 0.0064 | 0.0020 | 0.0020 | 0.0150 |
| Central African Republic | 0.0084 | 0.0000 | 0.1050 | 0.0890 | 1.0000 | 1.1000 | 0.0000 |
| South Sudan | 0.0450 | 0.0033 | 0.2100 | 0.0065 | 0.0170 | 0.0030 | 0.0000 |
| Rwanda | 0.0079 | 0.0700 | 0.0000 | 0.0026 | 0.0000 | 0.0015 | 0.0922 |
| Republic of the Congo | 0.0065 | 0.0065 | 0.0140 | 0.2000 | 0.1900 | 0.9500 | 0.0065 |
| Burundi | 0.0045 | 0.0180 | 0.0000 | 0.0045 | 0.0000 | 0.0010 | 0.1356 |
| Tanzania | 0.0038 | 0.0095 | 0.0000 | 0.0040 | 0.0000 | 0.0010 | 0.0504 |
| Zambia | 0.0037 | 0.0072 | 0.0000 | 0.0037 | 0.0000 | 0.0010 | 0.0112 |
| Angola | 0.0041 | 0.0041 | 0.0000 | 0.0082 | 0.0027 | 0.0060 | 0.0041 |

### (e) Establishment and detection timing - `q_i`, `g_k`

`q_i` = P(>=1 *detected* onward generation | importation), from the negative-binomial branching process with k = 0.18 (Althaus 2015), ordered by how late a first case would plausibly be detected in each country - the detection asymmetry WHO's rapid risk assessment prescribes. All **structural priors**.

| Uganda | Central African Republic | South Sudan | Rwanda | Republic of the Congo | Burundi | Tanzania | Zambia | Angola |
|---|---|---|---|---|---|---|---|---|
| 0.14 | 0.34 | 0.31 | 0.17 | 0.28 | 0.24 | 0.25 | 0.24 | 0.25 |

`g_k` = **[0.15, 0.4, 0.65, 0.85]** - the fraction of accumulated importation probability old enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is ~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second generation inside the window; the non-zero value at +1 allows for an importation that already occurred, undetected, before the cutoff. Held unchanged.

**No pharmaceutical brake.** `pharma_summary.json` records WHO SAGE's conclusion (2026-08-19) that the evidence remains insufficient for programmatic ERVEBO use against BDBV, and that no licensed BDBV vaccine exists. Neighbours therefore have no validated ring-vaccination tool and `q_i` is not reduced on pharmaceutical grounds.

### (f) South Kivu residual

South Kivu is `ended` (last confirmed case 2026-05-29 = 126 days at the anchor), but Kavimvira, Kalundu Port SNCC and Baraka still have no isolation facility. Carried as a decaying confirmed-case-equivalent per horizon week, **[0.4, 0.14, 0.05, 0.02]**, tapered again this run. Structural prior; it is what keeps Burundi, Tanzania and Zambia off the floor.

### (g) `ANY_NEIGHBOUR` and the dependence assumption

`ANY = 1 - prod_i (1 - p_i)` over the nine neighbours, computed from the **unrounded** model probabilities under an explicit **independence** assumption, then floored and rounded. Unrounded values are used because several cells sit near the floor and aggregating floored values would overstate the aggregate.

Independence is defensible here because the nine hazards run through largely **disjoint corridors** - Uganda through the Rwenzori (Kasindi/Mpondwe/Busunga) and West Nile axes, South Sudan through Haut-Uele and Dungu, CAR and the Republic of the Congo through Bas-Uele, Sud Ubangi and the Ubangi River, Rwanda and Burundi through the Kivus, and Tanzania, Zambia and Angola through the dormant South Kivu / Lake Tanganyika and fluvial routes - and because the one genuinely common driver, DRC's national intensity, is already inside every `p_i` through the shared projected `cases(t)`. **It is nevertheless wrong in a known direction:** any residual positive correlation would push the true aggregate *below* the independent value, so this choice leans mildly high. The pairs that matter most are CAR with the Republic of the Congo (they share the Sud Ubangi and Bas-Uele channels almost exactly and would move together on a single further Sud Ubangi confirmation) and Rwanda with Burundi.

The required bound `max_i p_i <= ANY <= min(1, sum_i p_i)` is asserted in code against the **reported** values at every event x horizon; all eight assertions pass.


---

## 5. Per-neighbour assessment

### Drivers common to all neighbours

* **WHO's standing risk level** (external situation report 19, data as of 2026-09-20 - the latest in the repo): risk of further spread **very high** within DRC, **high** for neighbouring countries sharing land borders, low elsewhere. No report 20 is in the repo, so the regional risk level is unchanged since the last run.
* **WHO's priority tiering** (2026-09-13, on its own regional cross-border risk modelling): DRC Priority 1A; **Uganda, CAR, South Sudan, Republic of the Congo, Burundi and Rwanda Priority 1B**; Angola, Tanzania and Zambia Priority 2. Ten of eleven high-priority countries have completed repeat readiness assessments, average score **55% -> 61%**.
* **Borders stay open by design** and WHO and Africa CDC continue to recommend against travel or trade restrictions; the interception layer functions nationally (point-of-entry reporting completeness recovered to 98-99% in late September) **but fails exactly where it matters** - a body arriving **from Uganda** could not be swabbed at the Dele point of control (Rwampara, Ituri) on 2026-09-26, and none of the bodies intercepted at Ituri's crossings that day was swabbed; an armed incursion killed the traveller-screening provider at Vulemba (North Kivu) the same day.
* **The outbreak is still expanding geographically** - 64 of 167 health zones affected across seven provinces, the newest on the anchor date itself.

### Uganda - imported +4 = **0.182**, local +4 = **0.022**

**For.** The only neighbour with **realized importation precedent in this outbreak** - 15 imported confirmed cases, 5 locally acquired, 2 deaths - and in the previous DRC outbreak too (4 cases in 2019). The pathways are structural and documented: routine Congolese medical referral from Ituri into Hoima and Kampala, and the DRC-Uganda trucking route. The in-repo point-of-entry table puts **Kamango/Busunga at 1 308 passengers/day** and **Mutwanga/Mpondwe at 1 047**, both on the North Kivu axis where transmission is active and sustained and where Alimbongo has just been added. A body arriving **from Uganda** could not be swabbed at Dele on 2026-09-26 - the corridor is demonstrably two-way and ascertainment on it is demonstrably failing.

**Against.** Official crossings have been closed to non-essential travel since 2026-05-27; 32 points of entry screen inbound and outbound travellers; mobile laboratories sit at **Bwera (Kasese)** and **Arua City**, on the two relevant axes; 826 contacts were closed out with 100% follow-up and the outbreak was declared over on 2026-07-28. Ituri's Uganda-facing zones are quiet - Mahagi `ended`, Ariwara `silent`, Aru's last case 2026-08-28. And **103 days have passed with zero importations** across several thousand DRC source cases.

**Net.** Highest of the set, but placed exactly at the flat-prior empirical ceiling rather than above it; the Ituri coefficient is cut 0.1520 -> 0.1150 and North Kivu 0.1850 -> 0.1500. `q = 0.14`, the lowest of any neighbour, because Uganda's detection would be fastest - it has done it before, in this outbreak.

### Central African Republic - imported +4 = **0.092**, local +4 = **0.027**

**For.** **Bas-Uele carries most of this number.** It is the weakest-covered province in the country - 34-39% of its points of control activated, no trained personnel at the crossings, no treatment or transit centre, no ambulance, absent from the national point-of-entry table, zero ERVEBO doses - and it is the **only province whose incidence is rising**. Sud Ubangi, which contains Zongo directly across the Ubangi from Bangui, confirmed a *living* second case on 2026-09-22, and Africa CDC explicitly flags cross-border surveillance along the Ubangi River. WHO moved CAR to **Priority 1B** on 2026-09-13 on its own cross-border risk modelling.

**Against.** No third Sud Ubangi case in 10 days, and WHO ext. 19 records 100% contact follow-up there, so the Sud Ubangi detection multiplier is cut 2.3 -> 2.2. CAR has completed a repeat readiness assessment, is one of only three countries still receiving regional technical deployments, and hosted the Bangui corridor meeting.

**Net.** Essentially flat against the 2026-09-29 run: the Sud Ubangi quietening is offset by Bas-Uele's rise. `q` is the **highest of any neighbour at 0.34** - a first case there would plausibly be found late, which is exactly what the establishment term is for.

### South Sudan - imported +4 = **0.069**, local +4 = **0.018**

**For.** **Dungu**, affected 2026-09-18, is the first health zone in this outbreak sitting directly on the South Sudanese frontier, and INSP added cross-border surveillance with South Sudan to its key messages for eight consecutive days. Haut-Uele's transmission continues (Pawa, Wamba, Boma Mangbetu, Isiro and now Rungu all notifying), its laboratory throughput is thin, and detection on that axis has failed visibly (the PK10 Poko-road body recovered unswabbed). Bas-Uele is its other land channel and has effectively no border network.

**Against, and decisively this run.** **Dungu has reported no further case in 14 days.** Haut-Uele's own daily confirmations are flat at 3.43/day and its share of the national total is a measured 5.3%. The Ariwara-Aru-Mahagi leg into Eastern Equatoria is quieter than ever. South Sudan has completed a repeat readiness assessment and sits inside the four-country coordination arrangement with DRC, Uganda and CAR. And the one published model that priced this corridor high - Chamla et al. at 69.3% over 12 weeks - has had its window elapse with **zero** importations.

**Net.** The largest single cut of the run, reversing the 2026-09-29 rise: a one-case signal that does not repeat within two incubation periods is weak evidence. `q = 0.31`, second highest.

### Rwanda - imported +4 = **0.045**, local +4 = **0.007**

**For.** Goma-Gisenyi is one of the busiest land crossings in Africa, North Kivu is re-expanding, and six Rwanda-facing North Kivu zones (Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi) sit on WHO's two-week invasion-risk list - a list that has now correctly anticipated two affected zones (Dungu, Alimbongo).

**Against.** **Goma health zone has reported no confirmed case since 2026-05-25.** Every active North Kivu zone remains on the Beni-Butembo-Lubero axis, 250-350 km north of Rwanda, and the newest of them, Alimbongo, is on that same northern axis - the expansion is moving away from Rwanda, not toward it. WHO's list of this outbreak's cross-border routes still contains no DRC-Rwanda crossing. Rwanda has completed a repeat readiness assessment and the Matanda and ITAV treatment centres opened in Butembo/Katwa on 2026-09-21.

**Net.** North Kivu coefficient trimmed 0.0800 -> 0.0700. `q = 0.17` (strong detection capacity), so its local-transmission row is low relative to its importation row.

### Republic of the Congo - imported +4 = **0.044**, local +4 = **0.010**

**For.** WHO moved RoC to **Priority 1B** on 2026-09-13. Sud Ubangi fronts the Ubangi River along its western edge and the Congo river system connects Kisangani to Brazzaville; INSP repeated its Fluvial Corridor key message daily through late September, and Africa CDC flags the Ubangi explicitly. Tshopo's point-of-entry coverage is the weakest of the large provinces.

**Against.** Tshopo collapsed to ~0.57/day with positivity down to 8.5%, and Sud Ubangi has been silent for 10 days. River travel is slow relative to the incubation period, which cuts both ways. RoC has completed a repeat readiness assessment.

**Net.** Down slightly from the 2026-09-29 run on the Sud Ubangi quietening. `q = 0.28`.

### Burundi - imported +4 = **0.015**, local +4 = **0.003**

Channel is South Kivu (Uvira/Kavimvira), where Kavimvira, Kalundu Port SNCC and Baraka still have no isolation facility - but where there has been **no confirmed case for 126 days**. The North Kivu re-expansion helps Burundi only weakly and indirectly, for the same geography reason as Rwanda: Alimbongo is far to the north. Burundi completed its repeat readiness assessment on 2026-09-06, the last of the ten. `q = 0.24`. Its number is carried almost entirely by the decaying South Kivu residual.

### Tanzania - imported +4 = **0.009**, local +4 = **0.002**

Fed almost entirely by the dormant South Kivu / Lake Tanganyika (Kigoma) axis, closed for 126 days. No active transmission within several hundred kilometres of its border, no importation precedent in this or any prior BDBV outbreak, repeat readiness assessment completed, WHO Priority 2. `q = 0.25` - low detection urgency rather than low capacity.

### Zambia - imported +4 = **0.008**, local +4 = **0.002**

Borders Haut-Katanga and Tanganyika, roughly 1 500 km from the epicentre, with no affected province anywhere near it. Repeat readiness assessment completed; WHO Priority 2. Marginal, and genuinely differentiated from Angola only beneath the rounding - see section 6.

### Angola - imported +4 = **0.007**, local +4 = **0.001**

The most distant neighbour from all active transmission, reachable only by the long fluvial route toward Kinshasa, with a small Sud Ubangi term. Inside INSP's Fluvial Corridor framing, which is why it is not simply zero. Repeat readiness assessment completed; WHO Priority 2.


---

## 6. Reported and unrounded probabilities

`imported_case` (unrounded -> reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0377 -> **0.038** | 0.0882 -> **0.088** | 0.1363 -> **0.136** | 0.1820 -> **0.182** |
| Central African Republic | 0.0153 -> **0.015** | 0.0388 -> **0.039** | 0.0643 -> **0.064** | 0.0919 -> **0.092** |
| South Sudan | 0.0131 -> **0.013** | 0.0316 -> **0.032** | 0.0503 -> **0.050** | 0.0692 -> **0.069** |
| Rwanda | 0.0088 -> **0.009** | 0.0211 -> **0.021** | 0.0333 -> **0.033** | 0.0454 -> **0.045** |
| Republic of the Congo | 0.0073 -> **0.007** | 0.0184 -> **0.018** | 0.0305 -> **0.031** | 0.0436 -> **0.044** |
| Burundi | 0.0028 -> **0.003** | 0.0067 -> **0.007** | 0.0106 -> **0.011** | 0.0146 -> **0.015** |
| Tanzania | 0.0018 -> **0.002** | 0.0042 -> **0.004** | 0.0067 -> **0.007** | 0.0092 -> **0.009** |
| Zambia | 0.0015 -> **0.001** | 0.0036 -> **0.004** | 0.0057 -> **0.006** | 0.0078 -> **0.008** |
| Angola | 0.0013 -> **0.001** | 0.0032 -> **0.003** | 0.0050 -> **0.005** | 0.0069 -> **0.007** |
| **ANY_NEIGHBOUR** | 0.0867 -> **0.087** | 0.1989 -> **0.199** | 0.3007 -> **0.301** | 0.3927 -> **0.393** |

`local_transmission` (unrounded -> reported):

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.0008 -> **0.001** | 0.0049 -> **0.005** | 0.0124 -> **0.012** | 0.0217 -> **0.022** |
| Central African Republic | 0.0008 -> **0.001** | 0.0053 -> **0.005** | 0.0142 -> **0.014** | 0.0266 -> **0.027** |
| South Sudan | 0.0006 -> **0.001** | 0.0039 -> **0.004** | 0.0101 -> **0.010** | 0.0182 -> **0.018** |
| Rwanda | 0.0002 -> **0.001** | 0.0014 -> **0.001** | 0.0037 -> **0.004** | 0.0066 -> **0.007** |
| Republic of the Congo | 0.0003 -> **0.001** | 0.0021 -> **0.002** | 0.0056 -> **0.006** | 0.0104 -> **0.010** |
| Burundi | 0.0001 -> **0.001** | 0.0006 -> **0.001** | 0.0017 -> **0.002** | 0.0030 -> **0.003** |
| Tanzania | 0.0001 -> **0.001** | 0.0004 -> **0.001** | 0.0011 -> **0.001** | 0.0020 -> **0.002** |
| Zambia | 0.0001 -> **0.001** | 0.0003 -> **0.001** | 0.0009 -> **0.001** | 0.0016 -> **0.002** |
| Angola | 0.0000 -> **0.001** | 0.0003 -> **0.001** | 0.0008 -> **0.001** | 0.0015 -> **0.001** |
| **ANY_NEIGHBOUR** | 0.0030 -> **0.003** | 0.0192 -> **0.019** | 0.0494 -> **0.049** | 0.0881 -> **0.088** |

### Calibration against the realised zero record

Uganda's row is the only empirical anchor in the set. Since Uganda's last confirmed case (2026-06-21) DRC has accumulated **7394** confirmed cases with **zero** importations into Uganda. Treating that as a single Poisson rate, the predictive probability of >=1 importation over the next **1735** source cases is **0.100** under a Jeffreys Gamma(0.5, N) posterior and **0.190** under a flat Gamma(1, N). The model's Uganda +4 is **0.182** - deliberately placed at the flat-prior value rather than above it. The 2026-09-22 run sat above that ceiling and flagged it as its largest worry; this run resolves that by cutting Uganda's Ituri coefficient 0.1520 -> 0.1150 and its North Kivu coefficient 0.1850 -> 0.1500.

The eight never-affected neighbours have produced zero detected importations across the whole outbreak. The chosen coefficients imply the historical expectations printed by the script in diagnostic block [7]; the diagnostic applies *current* province shares to the *whole* cumulative case count and therefore materially overstates CAR, the Republic of the Congo and Rwanda, whose Sud Ubangi, Bas-Uele and North Kivu channels only became large in September.

**Historical cross-check (web).** The 2018-2020 Kivu outbreak (3 470 cases) produced 4 imported cases into Uganda and zero into every other neighbour - about 1.2e-3 imported cases per source case into the single most-connected neighbour, and effectively zero elsewhere. The forward Uganda intensity here is an order of magnitude below that; every other neighbour is far below it. The two prior BDBV outbreaks exported nothing at all.


---

## 7. How the priors compare with what was observed, and what changed

| | 2026-09-22 | 2026-09-29 | **2026-10-06** | why |
|---|---|---|---|---|
| anchor | 7 614 (09-18) | 8 067 (09-26) | **8442 (10-02)** | six more reporting days |
| neighbour set | 10 (incl. Kenya) | 9 | **9** | Kenya has no land border with DRC |
| ANY imported +4 | 0.47 | 0.401 | **0.393** | Dungu and Sud Ubangi both quiet; partly offset by the national rebound |
| Uganda imported +4 | 0.26 | 0.139 | **0.182** | placed exactly at the flat-prior empirical ceiling |
| South Sudan imported +4 | 0.09 | 0.142 | **0.069** | **the largest change of the run** - no Dungu case in 14 days |
| CAR imported +4 | 0.06 | 0.068 | **0.092** | Sud Ubangi quiet for 10 days, but Bas-Uele is still rising with no border network |
| Rwanda imported +4 | 0.06 | 0.052 | **0.045** | North Kivu re-expanding, but away from Rwanda (Alimbongo is on the Lubero axis) |
| RoC imported +4 | 0.04 | 0.050 | **0.044** | Sud Ubangi quiet; Tshopo still weak |

**Every closed horizon of every prior run has resolved the same way: no importation anywhere.** That record is now 10 runs long and is the single strongest piece of evidence in this forecast. It is why this run places Uganda at, rather than above, the purely empirical ceiling, and why the Dungu-driven South Sudan rise of the 2026-09-29 run is reversed rather than merely trimmed once the signal failed to repeat.

**The one substantive ordering change:** the 2026-09-29 run put South Sudan marginally ahead of Uganda (0.142 vs 0.139) on the Dungu signal. With Dungu silent for 14 days, this run restores **Uganda clearly first**, which is also the ordering of the 2026-09-22 run, of the only realised importation precedent in this outbreak (15 imported cases) and of the previous DRC outbreak (4 in 2019), and of the external Chamla et al. model.


---

## 8. Leading indicators to watch

Ordered by how much a single observation would move this forecast.

1. **A second confirmed case in Dungu, or any case in Aba, Doruma, Watsa, Makoro, Niangara or Poko.** Dungu is still one case in a zone bordering South Sudan. A second would reverse this run's largest cut outright. Equally informative in reverse: 21 days with nothing retires it.
2. **A third confirmed case in Sud Ubangi (Bulu or elsewhere).** The province borders both CAR and the Republic of the Congo and sits on the Ubangi River opposite Bangui. A third case would roughly double CAR's hazard and move RoC with it.
3. **Whether the five-day national rebound continues.** The exposure term rests on a blend that treats the rebound as half-real. A full week above ~70/day would raise every number; a return to the low 50s would lower them all.
4. **Whether North Kivu's expansion turns south.** Alimbongo is on the Lubero axis, away from Rwanda. A confirmed case in Rutshuru, Nyiragongo, Karisimbi, Kirotshe, Rwanguba or Kibirizi - the Rwanda-facing zones on WHO's invasion-risk list - would reverse Rwanda's cut.
5. **A confirmed case in Kamango.** It hosts Busunga, the highest-volume DRC->Uganda crossing in the in-repo table at 1 308 passengers/day. The single most consequential zone for Uganda.
6. **Any confirmation in Aru, Ariwara or Mahagi.** Their quiescence (Mahagi `ended`, Ariwara `silent`, Aru last case 2026-08-28) is the main reason Uganda's Ituri coefficient was cut.
7. **Bas-Uele's point-of-control activation rate.** 34-39% activated, with no treatment centre and no ambulance, is what carries most of CAR's hazard. Sustained recovery would cut it.
8. **Uganda's border-closure status.** The repo's last explicit confirmation that the DRC-Uganda restrictions remain in place is 2026-07-19. If they have lapsed, Uganda's coefficients are too low. This remains the largest unmonitored countervailing assumption.
9. **Body-swabbing and point-of-entry ascertainment at the Ituri and North Kivu crossings.** The Dele failure (a body arriving from Uganda, 2026-09-26, 0% swabbed that day) and the Vulemba killing are the detection layer failing at the border itself.


---

## 9. Key uncertainties

1. **The growth read is genuinely ambiguous at this anchor** - the 14-day fit is +0.02133/day and the 28-day fit is -0.01494/day, opposite in sign. The 50/50 blend and the 0.55 damping are judgment calls, not measurements, and they are the largest single driver of the level of every number here.
2. **The Ituri / North Kivu province split was not re-measured this run** (section 4b). It is carried from 2026-09-20..26 and renormalised against a measured Haut-Uele share. This is the weakest input of the run.
3. **The Sud Ubangi and Bas-Uele corridor coefficients remain the least-evidenced numbers.** CAR 1.1 and RoC 0.95 per 1 000 cases are structural priors built on geography (Zongo-Bangui, the Ubangi frontage) plus INSP's and Africa CDC's river warnings. **The repo contains no mobility data for that border at all** - the in-repo point-of-entry table covers only DRC->Uganda crossings. These could be wrong by a factor of two either way.
4. **Drivers I could not assess.** No in-repo data on: displacement flows across any border (the North Kivu conflict is a known driver and is not quantified anywhere available here); informal crossing volumes away from official points of entry; artisanal mining movement specifically; the current status of Uganda's May 2026 border closure; and any neighbour's internal surveillance sensitivity beyond WHO's priority tier and readiness score.
5. **Undetected importations may already exist.** Every probability here is for a *detected, laboratory-confirmed* case. WHO is explicit that some neighbours may lack the capacity to detect one quickly. The zero-history record constrains *detected* importations only.
6. **Independence in `ANY_NEIGHBOUR` is wrong in a known direction** (section 4g), and the 0.001 floor plus 3-dp rounding hides real differentiation at the bottom of the table; section 6 tabulates the unrounded values so the ordering is recoverable.
7. **`g_k`, the damping exponent and `q_i` have never been validated against outcome data**, because the event they describe has never been observed in this outbreak.
8. **The external published model disagrees.** Chamla et al. put South Sudan an order of magnitude above Rwanda and give it 69.3% over 12 weeks; that window has elapsed with zero importations. I weight the realised record over the published model, but it is a genuine disagreement.

