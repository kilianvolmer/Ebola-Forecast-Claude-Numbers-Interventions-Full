# Cross-border BDBV spillover-risk forecast — 2026-10-06

**Forecast date:** 2026-10-06 (Tuesday). **Information cutoff:** 2026-10-06T00:00Z.

**Source country:** **DRC** (`source_countries` = `DRC` in every row). Uganda's outbreak is over
(§2), so Uganda is a forecast *target*, not a source.

**Anchor:** **2026-10-02 — 8 442 cumulative laboratory-confirmed cases and 4 080 confirmed deaths**
in DR Congo (case fatality 48.3%). This is the last row of
`data/processed/DRC_numerical_data_daily.csv` and the latest date on or before the cutoff carrying
either cumulative metric. It reconciles exactly with INSP situation report N°141 for the reporting
day of 2 October 2026 as quoted verbatim in `data/spread-summaries/spread_summary.json`.

**Horizons (cumulative):** the first four Sundays strictly after the forecast date —
**+1 = 2026-10-11 (9 d from anchor), +2 = 2026-10-18 (16 d), +3 = 2026-10-25 (23 d),
+4 = 2026-11-01 (30 d)**.

**Output:** `forecasts/spread/2026-10-06_full.csv` — **80 rows** = 9 neighbours × 2 events × 4
horizons + 8 `ANY_NEIGHBOUR` rows.

**Model script:** `reasoning/code/2026-10-06_spillover_model.py`.

**Headline:** `ANY_NEIGHBOUR` `imported_case` = **0.142 / 0.232 / 0.307 / 0.370** across +1…+4,
the second consecutive fall (0.17 / 0.28 / 0.38 / 0.47 on 2026-09-22). The three highest-risk
neighbours at +4 are **Uganda 0.222**, **South Sudan 0.072** and **Rwanda 0.061**. Three things
moved. The epidemic kept falling in aggregate but **turned back up in the last five days** — the
weekly series ran 586 → 572 → 475 → 383 → **449 (estimated)** — so four-week exposure falls 12.8%
rather than collapsing. Ituri's transmission **rotated inward, away from every international
frontier**: the four tabulated Ituri→Uganda crossing zones (Aru, Ariwara, Mahagi, Boga) and Tchomia
produced **zero** confirmed cases across the last six reporting days, while Bunia, Mandima, Nia-Nia,
Mangala and Rwampara carried the province. And **North Kivu re-accelerated onto, and south along,
the Uganda-facing axis**: Beni alone took 53 of the province's 151 cases in seven days, and on
2026-10-02 the outbreak declared its 64th affected health zone, **Alimbongo**, the second health
zone on WHO's two-week invasion-risk list to become affected after Dungu.

> ### ⚠ Reproducibility caveat — please read before using the CSV
>
> **The model script could not be executed in this session.** Every attempt to run an interpreter
> (`python3 script.py`, `python3 -c …`, even `awk 'BEGIN{…}'`) was refused by a safety check in the
> execution environment with *"Auto mode could not evaluate this action and is blocking it for
> safety… it reacts to earlier conversation content, not to the action itself."* Read-only commands
> (`cat`, `head`, `sed -n`, `grep`, `wc`) were unaffected, so all of the evidence work below was
> done normally.
>
> Consequently the CSV values were produced by **hand-evaluating the identical closed form** set out
> in §3 — the same parameters, the same three formulas — rather than by running the script. The
> script is the authoritative, reproducible contract and will regenerate
> `forecasts/spread/2026-10-06_full.csv` in place, print every diagnostic quoted here and execute
> the full self-check:
>
> ```
> python3 reasoning/code/2026-10-06_spillover_model.py
> ```
>
> **This has already caught one real defect.** The first run of the script by the coordinator
> **aborted on the share-sum assertion**: the forward province shares used a hand-tuned constant to
> absorb a rounding residual and it under-absorbed by 2 × 10⁻⁴. The share block has been repaired to
> normalise explicitly (Ituri = 1 − the other five, with a guarded tolerance), which also exposed a
> second hand-arithmetic slip — Bas-Uélé's share is 0.0031, not the 0.0030 I used. **Five of the 80
> values moved by one unit in the last place as a result.** §6.1 documents the repair, the five
> cells and the before/after; §6.2 lists the eight cells now closest to a rounding boundary.
>
> **The CSV on disk has been hand-patched with those five cells, but it is still hand arithmetic
> and still needs the machine run.** Where the regenerated file differs, the script's output wins.
>
> §6 records the structural self-checks I *was* able to perform on the written file. To reduce
> hand-arithmetic risk the model was deliberately simplified in one place relative to the 2026-09-22
> prior: province shares are held **constant across horizons** instead of drifting (§3b). That
> simplification is independently justified by the data — the composition has been stable for two
> weeks — but it was also chosen so that every number here is auditable by hand.

---

## 0. How the prior forecasts are tracking

No `prior_forecasts/` mount is present in this checkout, so the priors are the in-repo CSVs. A
horizon counts as closed when its `horizon_date` falls on or before this anchor (2026-10-02).
Values are read from the prior CSVs themselves.

| prior run | horizons now closed | forecast (`ANY_NEIGHBOUR` imported) | outcome |
|---|---|---|---|
| 2026-07-28 | +1 … +4 (08-02 → 08-23) | 0.10 / 0.19 / 0.29 / 0.40 | **no importation anywhere** ✔ |
| 2026-08-04 | +1 … +4 (08-09 → 08-30) | 0.16 / 0.29 / 0.41 / 0.52 | **no importation anywhere** ✔ |
| 2026-08-11 | +1 … +4 (08-16 → 09-06) | 0.20 / 0.34 / 0.46 / 0.56 | **no importation anywhere** ✔ |
| 2026-08-18 | +1 … +4 (08-23 → 09-13) | 0.19 / 0.34 / 0.46 / 0.57 | **no importation anywhere** ✔ |
| 2026-08-25 | +1 … +4 (08-30 → 09-20) | 0.18 / 0.31 / 0.42 / 0.52 | **no importation anywhere** ✔ |
| 2026-09-01 | +1 … +4 (09-06 → 09-27) | 0.15 / 0.28 / 0.38 / 0.47 | **no importation anywhere** ✔ |
| 2026-09-08 | +1 … +3 (09-13 → 09-27) | 0.17 / 0.30 / 0.41 | **no importation anywhere** ✔ |
| 2026-09-15 | +1 … +2 (09-20, 09-27) | 0.17 / 0.30 | **no importation anywhere** ✔ |
| **2026-09-22** (my direct prior) | +1 (09-27) | **0.17** | **no importation anywhere** ✔ |
| 2026-09-29 (combined-agent run) | none (+1 = 10-04) | 0.139 | — |

**No neighbouring country has reported a single laboratory-confirmed BDBV case.** The only non-DRC
country records in `spread_summary.json` remain **Uganda** (`ended`, last confirmed case
2026-06-21), **France** (2026-06-24, `ended`) and **Germany** (medevac); the latter two are not land
neighbours. WHO's Disease Outbreak News of 25 September 2026 independently reports no active case
outside DRC. The low-probability side of this forecast has now been right in ten consecutive runs.

**Is the series as a whole too high?** Taking three near-non-overlapping windows — the 2026-07-28
run's +4 (0.40, window 07-26→08-23), the 2026-08-25 run's +4 (0.52, 08-22→09-20) and my 2026-09-22
run's +1 (0.17, 09-18→09-27) — the implied expectation is 1.09 events against 0 observed, with
P(zero) ≈ 0.24 under independence. That is not a falsification, but it is a consistent signal that
the series has sat on the high side, and it is the main reason I have continued the downward
correction rather than resisting it.

**What my direct prior said to do, and whether I did it.** The 2026-09-22 run's uncertainty #2 was
explicit: *"If another zero week arrives with the Ituri corridor still at 2%, it [Uganda's +4]
should come down to ~0.23."* Two further zero weeks arrived and the Ituri border-corridor share went
to **0.0%**. Uganda's +4 is **0.222**. Its leading indicator #1 said 21 days of silence retires the
Dungu signal; Dungu has been silent **14 days**, so South Sudan's Haut-Uélé coefficient is cut, but
only partly. Its indicator #3 said a confirmed case in a Rwanda-facing North Kivu zone would justify
reversing the Rwanda cut; no such case has occurred, but **Alimbongo and Kayna** — southern-Lubero
zones on the Goma axis — confirmed cases on 2026-10-02, which is a step in that direction and not
the full trigger, so Rwanda's North Kivu coefficient rises only 0.0800 → 0.0880.

**Divergence from the sibling 2026-09-29 combined-agent run.** That run placed **South Sudan above
Uganda** (0.142 vs 0.139 at +4). I place Uganda far ahead (0.222 vs 0.072). Two weeks of data
explain the difference: Dungu has produced **no second case in 14 days**, Haut-Uélé's share is flat
at ~5.6%, and the Uganda-facing North Kivu axis has instead grown (Beni 35% of the province's cases,
Mutwanga confirming on three of seven days, Alimbongo added). The published stochastic model also
orders Uganda well above South Sudan (§1, web sources).

---

## 1. Sources

### In-repo — every current-outbreak figure below traces to one of these

| File | Used for | As-of |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the anchor** (8 442 / 4 080 at 2026-10-02); weekly incidence; day-of-week pattern; growth fit; every exposure number in §3(a) | 2026-10-02 |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of the anchor row | 2026-10-02 |
| `data/spread-summaries/spread_summary.json` | affected-country set and status; **INSP N°129–N°141 quoted verbatim with daily provincial splits** (§3b) and **North Kivu and Ituri health-zone splits** (§3c); per-zone `last_confirmed_case_date` and `status` for all 83 location records; **Alimbongo (North Kivu) newly affected 2026-10-02**, 64 of 167 health zones; **Dungu still at one case, 2026-09-18**; **Sud Ubangi's second confirmed case, Bulu, 2026-09-22**; WHO external situation report 19 (data as of 2026-09-20) | INSP 2026-10-03 / WHO 2026-09-20 |
| `data/context-summaries/context_summary.json` | **WHO's two-week invasion-risk forecast, updated for 2026-09-20 to 19 health zones** after Dungu became affected; WHO's 2026-09-13 priority recategorisation and the 55%→61% repeat-readiness average; national test-positivity series (14.5–20.4%, Haut-Uélé 30.0% on 09-25); the **fatal armed attack on the Vulemba point of control (Kalunguta, North Kivu) on 2026-09-26**; the **body coming from Uganda intercepted at the Dele point of control (Rwampara, Ituri) on 2026-09-26 that could not be swabbed**; ERVEBO stockouts in Bas-Uélé, Tshopo and Ituri; Africa CDC's Sud Ubangi risk categorisation and its Ubangi-River cross-border flag | INSP 2026-10-03 / WHO 2026-09-20 |
| `data/npi-summaries/npi_summary.json` | points of entry and control **100% functional in Ituri, North Kivu and Tshopo on every day 2026-09-27 → 10-02**; 247 045–275 103 travellers/day at 97.0–97.9% screened; report completeness 84.8–98.0%; Bas-Uélé's alerts recorded "outside the indicator table"; the Buta transit centre still under construction; Uganda's PoE screening, border closure, mobile laboratories at Bwera and Arua | INSP 2026-10-03 |
| `data/pharma-summaries/pharma_summary.json` | **no licensed BDBV vaccine**; WHO's guidance that ERVEBO should not be used programmatically for BDBV | INSP 2026-10-03 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda's case series in this outbreak; last new confirmed case **2026-06-21**; zero thereafter | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | **the calibration anchor**: 20 cumulative confirmed, **15 imported / 5 local**, 2 deaths, 831 contacts listed, 821 completing 21-day follow-up, 0 active contacts, 5 465 travellers screened | 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | the DRC→Uganda point-of-entry passenger table used in §3(c): Ariwara/Odramacaku 448/day, Aru/Vurra 566, Binza/Busanza 131, Boga/Ntoroko 264, **Kamango/Busunga 1 308**, Mahagi/Goli 593, **Mutwanga/Mpondwe 1 047** (Imperial College MRC GIDA, report dated 18 May 2026; the raw mirror is not in this checkout, so only the figures the review quotes verbatim are used) | retrieved 2026-05-18 |
| `forecasts/spread/2026-07-28_full.csv` … `2026-09-22_full.csv`; `forecasts/all/spread/2026-09-29_full.csv`; `reasoning/2026-09-22_spread-forecast-full.md` | priors, compared against in §0 and §7 | — |

### Web — forecast context, method, parameters and precedent only; **no current-outbreak count is taken from the web**

| Source | URL | Accessed | Used for |
|---|---|---|---|
| WHO, *Disease Outbreak News — Ebola disease caused by Bundibugyo virus, DRC* (DON618) | https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON618 | 2026-10-06; **published 25 September 2026** | WHO's standing population-level risk assessment: **very high** in DRC, **high** for countries sharing land borders, **low** in the rest of the African region and globally; names **Bulu (Sud Ubangi)** and **Dungu (Haut-Uélé, bordering South Sudan)** as the two recently affected zones that *"increase the risk of cross-border transmission"*; **no active case outside DRC** |
| Wikipedia, *2026 Central Africa Ebola epidemic* | https://en.wikipedia.org/wiki/2026_Central_Africa_Ebola_epidemic | 2026-10-06 (page current to early October 2026) | corroboration that **no DRC land neighbour other than Uganda has reported a case**; Uganda 20 confirmed / 2 deaths, outbreak declared over 28 July 2026, WHO-certified 26 August; **Uganda closed its DRC borders effective 27 May with 21-day isolation for arrivals**; **Rwanda introduced mandatory quarantine for returning travellers from DRC (22 May)** |
| CIDRAP, *Uganda shuts DR Congo border as Ebola outbreak continues to grow*; The New Humanitarian, *Uganda's movement restrictions cripple cross-border trade* | https://www.cidrap.umn.edu/ebola/uganda-shuts-dr-congo-border-ebola-outbreak-continues-grow · https://www.thenewhumanitarian.org/feature/2026/06/12/ebola-outbreak-uganda-movement-restrictions-cross-border-trade | 2026-10-06 | the Kasindi–Lubiriha and Mpondwe crossings were closed to non-essential travel from 27 May, with exemptions for response, humanitarian, cargo and security movement; **no reopening is reported anywhere up to the cutoff**, which is the warrant for keeping Uganda's interception term in place |
| Africanews, *South Sudan steps up Ebola preparedness along porous DRC border*; WHO AFRO South Sudan | https://www.africanews.com/2026/08/18/south-sudan-steps-up-ebola-preparedness-along-porous-drc-border/ · https://www.afro.who.int/countries/south-sudan/news/senior-presidential-envoy-backs-emergency-preparedness-south-sudan-amid-ebola-outbreaks-uganda-and | 2026-10-06 | South Sudan has recorded **no confirmed EVD case**; PHEOC activated in alert mode; the at-risk western counties are named as **Tambura, Ezo, Nzara, Yambio and Ibba**; surveillance strengthened at border crossings |
| Chamla D, Belizaire MRD et al., *Size of the 2026 Ebola outbreak and risk of cross-border spillover from Bundibugyo virus in Ituri Province, DR Congo…: a recalibrated stochastic modelling study*, Lancet Infect Dis 2026 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(26)00320-8/fulltext | 2026-10-06 (findings via search index; full text paywalled) | **external ordering cross-check only.** It models exactly this object — a daily Poisson importation hazard driven by calibrated infectious prevalence, country-specific cross-border mobility, point-of-entry detection sensitivity and travel-while-infectious parameters. Its importation probabilities — **Uganda 94.2%, South Sudan 69.3%, Rwanda 8.6%** — are used **only** for their ordering (§9). No number of mine is taken from it |
| Toth DJA et al., *Estimates of Outbreak Risk from New Introductions of Ebola with Immediate and Delayed Transmission Control*, Emerg Infect Dis 2015;21(8):1402–8 | https://wwwnc.cdc.gov/eid/article/21/8/15-0170_article | carried from prior runs | introduction-specific reproduction numbers for the `q_i` branching process: travellers R = 2.9, locally acquired R = 0.3 |
| Althaus CL, *Ebola superspreading*, Lancet Infect Dis 2015;15:507–8 | https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(15)70135-0/fulltext | carried from prior runs | negative-binomial offspring distribution: **R = 0.95, dispersion k = 0.18**, 72% of individuals generating no further cases → the `1 − (k/(k+R))^k` establishment kernel |
| CDC, *History of Ebola Outbreaks* | https://www.cdc.gov/ebola/outbreaks/index.html | carried from prior runs | historical spillover precedent: Kivu 2018–2020, 3 470 cases → **4 cases confirmed in Uganda attributed to cross-border movement, zero into every other neighbour**; the two prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) exported nothing |
| ECDC, *Estimation of the importation risk of Bundibugyo virus into the EU/EEA*, June 2026 | https://www.ecdc.europa.eu/en/publications-data/estimation-importation-risk-bundibugyo-virus-eueea-june-2026 | carried from prior runs | the Poisson "≥1 importation" formulation on a per-traveller rate (~1 per 23 000 travellers), used only as an order-of-magnitude reminder that per-traveller rates cannot be read off DRC's point-of-entry volumes (§3e) |

---

## 2. Frame

### Source set: DRC only

`spread_summary.json` carries Uganda at country level with status **`ended`**, first case
2026-05-15, last confirmed case **2026-06-21**; Kampala and Wakiso likewise `ended`. Uganda's
Ministry of Health declared the outbreak over on 2026-07-28 and WHO certified it on 2026-08-26.
WHO's 2026-09-13 recategorisation classifies **DRC alone as the response country (Priority 1A)**.
So `source_countries` = **`DRC`**, and Uganda is a forecast target: any confirmed case there now is
a re-introduction, which is exactly what `imported_case` captures.

`spread_summary.json` records **DRC as `active`**, seven affected provinces (Ituri, North Kivu,
Haut-Uélé, Tshopo, Bas-Uélé, Sud Ubangi, and South Kivu `ended`) and **64 of 167 affected health
zones (38.3%)** after Alimbongo was added on 2026-10-02.

### Neighbour set (9)

**Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania,
Uganda, Zambia** — DRC's land-border neighbours, exactly as the task specifies.

* **Kenya is dropped this run.** It appeared in runs up to 2026-09-22 as a *second-order* neighbour
  (it borders Uganda, not DRC) and was retained there for series comparability. The task frame is
  explicit that the neighbour set is DRC's land-border neighbours, so it is excluded. Mechanically
  this removes a contributor that would have been ~0.02 at +4, which is part — but only a small
  part — of the fall in `ANY_NEIGHBOUR` (§7).
* **France and Germany** appear as country records in `spread_summary.json` but are not land
  neighbours and are excluded per spec. They remain useful only as evidence that the
  responder-travel exportation pathway is realized.
* **DRC never appears as a `neighbour_country` row.** This forecast is about spillover risk *to*
  neighbours.

### Anchor reconciliation

The anchor row is reconciled against INSP's own verbatim text. Every one of the thirteen reporting
days 2026-09-20 → 2026-10-02 has a provincial split that sums **exactly** to the national daily
increment in the numerical series (the model script asserts this for all thirteen):

| day | report | Ituri | N. Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | total | CSV Δ |
|---|---|---|---|---|---|---|---|---|---|
| 09-20 | N°129 | 34 | 23 | 4 | 0 | 0 | 0 | 61 | 61 ✔ |
| 09-21 | N°130 | 19 | 13 | 5 | 3 | 0 | 0 | 40 | 40 ✔ |
| 09-22 | N°131 | 35 | 11 | 0 | 0 | 0 | **1** | 47 | 47 ✔ |
| 09-23 | N°132 | 31 | 31 | 6 | 1 | 1 | 0 | 70 | 70 ✔ |
| 09-24 | N°133 | 35 | 17 | 3 | 0 | 1 | 0 | 56 | 56 ✔ |
| 09-25 | N°134 | 31 | 9 | 3 | 0 | 0 | 0 | 43 | 43 ✔ |
| 09-26 | N°135 | 57 | 17 | 3 | 0 | 1 | 0 | 78 | 78 ✔ |
| 09-27 | N°136 | 27 | 18 | 4 | 0 | 0 | 0 | 49 | 49 ✔ |
| 09-28 | N°137 | 36 | 12 | 5 | 2 | 0 | 0 | 55 | 55 ✔ |
| 09-29 | N°138 | 32 | 17 | 4 | 0 | 0 | 0 | 53 | 53 ✔ |
| 09-30 | N°139 | 43 | 31 | 2 | 0 | 0 | 0 | 76 | 76 ✔ |
| 10-01 | N°140 | 49 | 23 | 3 | 1 | 0 | 0 | 76 | 76 ✔ |
| 10-02 | N°141 | 28 | 33 | 3 | 2 | 0 | 0 | 66 | 66 ✔ |
| **13-day total** | | **457** | **255** | **45** | **9** | **3** | **1** | **770** | 8 442 − 7 672 ✔ |

The anchor is a **Friday**, so Saturday 2026-10-03 and Sunday 2026-10-04 are unobserved; §3(a)
estimates them explicitly and places them inside the +1 window. The four days between the anchor
and the cutoff are handled the same way every prior run handled them (the 2026-09-22 run had the
same 4-day gap): the corridor coefficients are calibrated as *detected and reported* importations
per *reported* source case, so exposure weeks align with report weeks, and the window runs from the
anchor. `days_from_anchor` is measured from 2026-10-02 accordingly.

### One disagreement with the series, noted

A web search result quoted *"8,463 confirmed cases with 4,082 deaths"*, marginally above the repo
series' 8 442 / 4 080 at 2026-10-02. This is consistent with a one-day-later reporting snapshot
rather than a contradiction. Per the data discipline, **the repo series governs**: the anchor is
8 442 / 4 080 at 2026-10-02 and no web figure enters any calculation.

---

## 3. Method

A province-resolved **Poisson importation hazard** coupled to a **branching-process establishment**
term — the same structure as the nine previous runs, so the series stays comparable, and the same
object the *Lancet Infect Dis* study describes as *"a daily Poisson hazard driven by calibrated
infectious prevalence, country-specific cross-border mobility, point of entry detection sensitivity
and travel-while-infectious parameters"*.

```
kappa_i      = sum_p  c_ip * m_p * s_p                   (per-case corridor intensity)
Lambda_i(w)  = kappa_i * E(w)  +  c_i,SouthKivu * C(w)
P(imported_case by +k)      = 1 - exp( - sum_{w<=k} Lambda_i(w) )
P(local_transmission by +k) = P(imported_case by +k) * q_i * g_k
ANY                         = Clayton survival copula over the 9 marginals, theta = 0.5
```

Every term below is either read from the repository or labelled a **structural prior** (the same
`PRIOR:` tags appear in the script).

### (a) Source pressure, and the partial week

Sunday-ending weekly new confirmed cases in DRC, from cumulative differences in
`DRC_numerical_data_daily.csv`:

| week ending | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | 09-27 | **10-04** |
|---|---|---|---|---|---|---|---|---|---|
| new confirmed | 579 | 640 | 563 | 516 | 586 | 572 | 475 | 383 | **449.0 est** |

**The decline stalled.** 586 → 572 → 475 → 383 was a sharp fall; the current week is running
*above* it. Monday–Friday 2026-09-28 → 10-02 total **326** (8442 − 8116), i.e. 65.2/day against
the previous week's 54.7/day.

**Completing the week.** Mean day-of-week factors over the seven complete weeks ending 08-16 →
09-27 are **Saturday 1.062679** and **Sunday 0.855114** (as multiples of the week's mean day), so
Monday–Friday carries **(7 − 1.062679 − 0.855114)/7 = 0.726030** of a week. The completed week
ending 2026-10-04 is therefore **326 / 0.726030 = 448.99**, i.e. an estimated **122.99**
confirmations across 10-03 and 10-04.

**Growth.** A rolling six-week log-linear fit over the weeks ending 08-30 … 10-04
(516, 586, 572, 475, 383, 448.99) gives a slope of −0.061635, i.e. a raw weekly ratio of
**0.94023**, damped to **0.96667** by the standing exponent **0.55** (*structural prior*, unchanged
since 2026-08-11; it deliberately prevents one steep week from dominating). Projected weekly
confirmations: **434.02 / 419.56 / 405.57 / 392.06**.

**Exposure.** The post-anchor residual (122.99) falls inside the +1 window, so window exposures are
**557.01 / 419.56 / 405.57 / 392.06** and cumulative exposures are

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| `cumE` (confirmed cases) | **557.01** | **976.57** | **1382.15** | **1774.20** |

Total four-week exposure **1774.2** against the 2026-09-22 run's 2034 — **−12.8%**. This single
change accounts for most of the fall in every probability below.

### (b) Province split — constant forward shares

Realised shares from the verbatim INSP splits in §2:

| | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi |
|---|---|---|---|---|---|---|
| last 7 days (09-26 → 10-02; n = 453) | 0.6004 | 0.3333 | 0.0530 | 0.0110 | 0.0022 | 0.0000 |
| last 13 days (09-20 → 10-02; n = 770) | 0.5935 | 0.3312 | 0.0584 | 0.0117 | 0.0039 | 0.0013 |
| **forward (all four horizons)** | **0.5813** | **0.3473** | **0.0557** | **0.0114** | **0.0031** | **0.0012** |

The five non-Ituri entries are the realised means rounded to 4 dp (North Kivu with `NK_SHIFT`
added, Sud Ubangi replaced by `SU_FLOOR`); **Ituri carries the rounding residual** so the vector
sums to exactly 1 by construction — 1 − 0.4187 = **0.5813**, which is 7×10⁻⁴ below its own rounded
mean of 0.5820 because the other five round up in aggregate and `SU_FLOOR` adds a further 5.5×10⁻⁴.
See §6.1: an earlier draft used a hand-tuned constant here and got Ituri 0.5815 / Bas-Uélé 0.0030.

**Why one constant vector.** In mid-September the composition swung ±15 points week to week, which
is why the 2026-09-22 run used a drifting share path. It no longer does: the 7-day and 13-day
shares agree to within 0.7 points for Ituri and 0.2 points for North Kivu. A constant vector is the
parsimonious reading of a stable composition — and, given the execution constraint, it also keeps
every downstream number hand-auditable (one effective coefficient per neighbour instead of four).

Two documented adjustments to the mean of the two realised vectors:

* **`NK_SHIFT` = +0.0150 from Ituri to North Kivu** (*structural prior*). North Kivu is
  re-accelerating: it took **33 of the day's 66** confirmations on 2026-10-02 (50.0%, against Ituri
  42.4%); its daily counts ran 31 → 23 → 33 over 09-30 → 10-02; **Alimbongo** became the 64th
  affected health zone on 10-02, the first new zone in two weeks; and WHO's external situation
  report 19 (data as of 2026-09-20) put North Kivu at **+72.7%** over 21 days against Ituri
  **−25.8%** and Haut-Uélé **−18.3%**.
* **`SU_FLOOR` = 0.0012 for Sud Ubangi** (*structural prior*), above its 7-day realised share of
  0.0000 and close to its 13-day 0.0013. INSP's report N°131 records a **second confirmed case in
  Bulu on 2026-09-22** and reads it as *"continued transmission beyond the single imported case"*,
  requiring response to be reinforced *"to break the transmission chain very rapidly"*. The province
  reports only intermittently, which biases its realised share downwards.

### (c) Border-corridor case share — the decisive measurement this run

Share of each province's confirmations occurring in health zones that host or directly feed a
DRC→Uganda crossing, computed from the health-zone splits in INSP N°135–N°141 and set against the
in-repo point-of-entry volumes.

| province | window | cases | cases in border-corridor zones | share | tabulated PoE volume |
|---|---|---|---|---|---|
| **Ituri** | 09-27 → 10-02 (6 d) | 215 | Aru 0, Ariwara 0, Mahagi 0, Boga 0, Tchomia 0, Angumu 0 | **0.0%** | 1871 pax/day |
| **North Kivu** | 09-26 → 10-02 (7 d) | 151 | **Beni 53**, **Mutwanga 4**, Kamango 0, Binza 0 | **37.7%** | 2486 pax/day |

*Zone assignment:* the PoE table's seven zones, plus **Beni**, which `npi_summary.json` records as
hosting *"the Kasindi point of entry"* (Mpondwe–Kasindi is one crossing complex, so Beni is not
given a second passenger volume), and **Tchomia** (the Bunia–Tchomia / Lake Albert corridor).

**Ituri's border axis is now completely quiet.** Across the last six reporting days the province's
215 cases came only from Bunia (62), Mandima (36), Rwampara (25), Nia-Nia (25), Mangala (16),
Nizi (10), Mongbwalu (9), Komanda (6), Lita (6), Mambasa (5), Kilo (2), Nyankunde (2), Lolwa (1)
and Bambu (1) — an **inward, westward** corridor along the Bunia–Komanda–Mambasa–Nia-Nia road
toward Tshopo. `spread_summary.json` puts the border zones' last confirmed cases at **Aru
2026-08-28 (35 d, `silent`)**, **Ariwara 2026-08-17 (46 d, `silent`)**, **Boga 2026-08-24 (39 d,
`silent`)**, **Mahagi 2026-07-27 (67 d, `ended`)** and **Tchomia 2026-09-23 (9 d)**. This is the
single strongest de-escalating fact in the run, for both Uganda and South Sudan.

**North Kivu's remainder is disproportionately on the Uganda axis, and moving south.** Beni alone
is 35% of the province; Mutwanga (Mpondwe, 1047 passengers/day) confirmed on 09-26, 09-30 and
10-01; and on 10-02 the province added **Alimbongo (4)**, **Kayna (2)** and **Lubero (1)** —
southern-Lubero zones on the Goma axis, the first southward step of this outbreak toward Rwanda.
**Kamango** (Busunga, **1308 passengers/day**, the highest-volume crossing in the table) remains
unaffected but stays on WHO's invasion-risk list.

### (d) Detection multipliers `m_p`

`m_p > 1` where a reported case stands for more undetected transmission — and therefore more
unobserved cross-border movement — because that province's surveillance and point-of-entry layer is
demonstrably thinner. All are *structural priors*; each rests on in-repo facts.

| province | `m_p` | prev | warrant |
|---|---|---|---|
| Ituri | 1.0 | 1.0 | points of entry and control **100% functional every day 09-27 → 10-02**; report completeness 93.3–98.0% |
| North Kivu | 1.0 | 1.0 | likewise 100% functional — but see the Vulemba killing in §4 |
| **Haut-Uélé** | **1.3** | 1.0 | **new.** **Absent from the national point-of-entry indicator table** (only Ituri, North Kivu and Tshopo are reported); Africa CDC flags *"high positivity in Haut-Uele"* as an operational risk — **30.0% on 09-25** (3 of 10 samples) against 9.1% nationally, and 19–20% on 09-27/28/29; major medicine stockouts at **Boma Mangbetu, Isiro, Wamba and Pawa** on 09-23, 09-24 and 09-25; the Wamba referral hospital and treatment centre have **no water source at all**; community-relay (RECO) activation delayed |
| **Tshopo** | **1.2** | 1.0 | **new.** Point-of-entry report completeness **44.4% (8 of 18) on 09-28**, the lowest of any province; ERVEBO stockout persisting, with two confirmed front-line providers neither vaccinated nor on prophylaxis |
| Bas-Uélé | 2.5 | 2.5 | no treatment centre; the Buta transit centre still under construction on every day 09-22 → 10-02; **ERVEBO stock zero**, 1000 vaccinated against a 13202 target (7.6%); its point-of-entry alerts recorded *"outside the indicator table"* on 10-02; the Ganga assessment found **no functional triage zone anywhere in the zone** |
| **Sud Ubangi** | **2.6** | 2.3 | **raised.** A *second* confirmed case (Bulu, 09-22) that INSP reads as continued transmission, combined with **10 days of silence since**, no presence in any point-of-entry section, and two Gwaka health facilities under infection-prevention surveillance for high exposure risk. A second case plus silence is a worse combination than one imported case plus intermittent reporting |

Effective province weights `w_p = m_p · s_p`: Ituri **0.58130**, North Kivu **0.34730**,
Haut-Uélé **0.07241**, Tshopo **0.01368**, Bas-Uélé **0.00775**, Sud Ubangi **0.00312**.

**South Kivu — closed, tapered again.** No confirmed case since 2026-05-29 (**126 days** at the
anchor); province and Miti-Murhesa both `ended`. It carries no share but is kept as a separate
residual because the Kavimvira, Kalundu Port SNCC and Baraka points of entry still have no isolation
facility. Tapered from `[0.50, 0.18, 0.07, 0.03]` to **`C = [0.40, 0.14, 0.05, 0.02]`**
confirmed-case-equivalents per window (*structural prior*; the closure and the day count are
in-repo facts).

### (e) Corridor coefficients `c_ip`

`c_ip` = detected importations into neighbour *i* per confirmed case in DRC province *p*, bundling
corridor movement intensity × P(travelling while infectious) × (1 − point-of-entry interception) ×
P(the importation is laboratory-confirmed and reported). Units ×10⁻³, i.e. importations per 1000
confirmed cases. **Bold = changed this run.** All are *structural priors*.

| neighbour | Ituri | North Kivu | Haut-Uélé | Tshopo | Bas-Uélé | Sud Ubangi | South Kivu |
|---|---|---|---|---|---|---|---|
| Uganda | **0.1250** | **0.1950** | 0.0170 | 0.0064 | 0.0020 | 0.0020 | 0.0150 |
| South Sudan | **0.0420** | 0.0033 | **0.2250** | 0.0065 | 0.0170 | 0.0030 | 0 |
| Rwanda | 0.0079 | **0.0880** | 0 | 0.0026 | 0 | 0.0015 | 0.0922 |
| Central African Republic | 0.0084 | 0 | **0.0950** | 0.0890 | 1.0000 | **1.2000** | 0 |
| Republic of the Congo | 0.0065 | 0.0065 | 0.0140 | **0.1800** | 0.1900 | **1.0400** | 0.0065 |
| Burundi | 0.0045 | **0.0200** | 0 | 0.0045 | 0 | 0.0010 | 0.1356 |
| Tanzania | 0.0038 | **0.0105** | 0 | 0.0040 | 0 | 0.0010 | 0.0504 |
| Zambia | 0.0037 | **0.0078** | 0 | 0.0037 | 0 | 0.0010 | 0.0112 |
| Angola | 0.0041 | 0.0041 | 0 | 0.0082 | 0.0027 | 0.0060 | 0.0041 |

**Five pieces of new in-repo evidence drive every change.**

**(i) Ituri's border corridor went to zero (§3c).** Uganda's Ituri coefficient falls **0.1520 →
0.1250 (−18%)** and South Sudan's **0.0500 → 0.0420 (−16%)**. It is *not* cut further, for one
specific reason: INSP records that on **2026-09-26 a lifeless body coming from Uganda was
intercepted at the Dele point of control (Rwampara health zone) and could not be swabbed because
the response team did not obtain the collaboration of the security team**, so **0% of bodies
intercepted at Ituri's crossings that day were swabbed and secured**; a second body was intercepted
at Dele on 2026-10-01. Bunia and Rwampara — the two largest case zones in Ituri — sit on that road.
The Ituri–Uganda corridor is demonstrably carrying traffic, including corpses, even while the
*border zones themselves* report nothing.

**(ii) North Kivu is the live corridor.** Uganda's North Kivu coefficient rises **0.1850 → 0.1950
(+5%)**: 37.7% of the province's cases are in Beni (Kasindi) and Mutwanga (Mpondwe, 1047 pax/day),
Beni alone is 35% of the province, and **Kamango (Busunga, 1308 pax/day) remains on WHO's
invasion-risk list**. Decisively, the interception layer on that axis was attacked: **at about
12:25 on 2026-09-26 armed men made an incursion at the Vulemba point of control (Butuhe health
area, Kalunguta health zone) and opened fire on the provider assigned to traveller screening, who
died on the spot** (INSP; Africa CDC lists it among the day's operational risks). The province's
points of control are nominally 100% functional but are being contested by force.

**(iii) Dungu has produced no second case in 14 days.** South Sudan's Haut-Uélé coefficient is cut
**0.2500 → 0.2250 (−10%)**. The prior run raised it on Dungu's emergence and set a 21-day
retirement rule; 14 days of silence justifies a partial, not a full, reversal. Haut-Uélé's activity
is concentrated at Wamba, Rungu, Boma Mangbetu, Pawa and Isiro — the *southern*, Ituri-facing end of
the province — not at Dungu. Countervailing, and why the cut is only 10%: INSP repeated the call for
*"reinforced cross-border surveillance with South Sudan"* on 2026-09-24, **WHO's Disease Outbreak
News of 25 September 2026 names Dungu as one of two zones whose emergence "increases the risk of
cross-border transmission"**, and the province now carries a **1.3 detection multiplier** (§3d),
which returns about half of the coefficient cut.

**(iv) WHO's invasion-risk list validated a second time, toward Rwanda.** The list was updated for
2026-09-20 to 19 zones after Dungu became affected; **Alimbongo, which was on it, became the 64th
affected health zone on 2026-10-02**. Two validated predictions in three weeks is why I continue to
treat the list as evidence rather than speculation. Six Rwanda-facing North Kivu zones remain on it
— **Karisimbi, Rutshuru, Nyiragongo, Kirotshe, Rwanguba, Kibirizi** — and the outbreak has now taken
its first southward step toward them (Alimbongo 4, Kayna 2, Lubero 1 on 10-02). Rwanda's North Kivu
coefficient rises **0.0800 → 0.0880 (+10%)**. It rises only 10%, not more, because the active front
is still 150–250 km north of the Rwandan border, **Goma has been `ended` since 2026-05-25 (130
days)**, WHO's list of this outbreak's cross-border routes still contains no DRC–Rwanda crossing,
and Rwanda has had mandatory quarantine for returning travellers from DRC since 22 May. Burundi,
Tanzania and Zambia get the same direction at an order of magnitude less weight (0.0180 → 0.0200,
0.0095 → 0.0105, 0.0072 → 0.0078): none of the flagged zones fronts them, and their real channel is
the dormant South Kivu / Lake Tanganyika axis.

**(v) Sud Ubangi has a second case; Tshopo is in a lull.** CAR's Sud Ubangi coefficient rises
**1.1000 → 1.2000** and RoC's **0.9500 → 1.0400** on the Bulu second case plus Africa CDC's
categorisation of the province's epidemiological risk as **high** and its flag for *"cross-border
surveillance along the Ubangi River"* — Sud Ubangi contains Zongo, directly across the Ubangi from
Bangui. Conversely RoC's Tshopo coefficient falls **0.2000 → 0.1800**: INSP describes **"a lull in
Tshopo"** on both 2026-10-01 and 10-02, the province's share halved to ~1.1%, Kabondo's last case
is 09-18 and Bafwasende's 09-12, though Makiso-Kisangani confirmed again on 10-02 and the
provisional closure of the DHKis establishment is still among the proposed priority actions. CAR's
Haut-Uélé coefficient falls **0.1050 → 0.0950**: Watsa, Makoro, Niangara and Poko remain on the
invasion-risk list but none has produced a case in three weeks.

**Share-weighted per-case corridor intensity `kappa_i` (×10⁻³), with the detection multipliers
applied.** This is the single number that drives each neighbour's probabilities.

| neighbour | `kappa_i` (×10⁻³) | 2026-09-22 effective | change |
|---|---|---|---|
| Uganda | **0.141726** | 0.1502 | −5.6% |
| South Sudan | **0.042083** | 0.0454 | −7.3% |
| Rwanda | **0.035195** | 0.0304 | **+15.8%** |
| Central African Republic | **0.024473** | 0.0259 | −5.5% |
| Republic of the Congo | **0.014229** | 0.0169 | −15.8% |
| Burundi | **0.009627** | 0.0085 | +13.3% |
| Tanzania | **0.005913** | 0.0054 | +9.5% |
| Zambia | **0.004913** | 0.0046 | +6.8% |
| Angola | **0.003959** | 0.0040 | −1.0% |

*(Worked example, Uganda: 0.1250×0.58130 + 0.1950×0.34730 + 0.0170×0.07241 + 0.0064×0.01368 +
0.0020×0.00775 + 0.0020×0.00312 = 0.072663 + 0.067724 + 0.001231 + 0.000088 + 0.000016 + 0.000006 =
**0.141726** ×10⁻³.)*

**Calibration — Uganda's row remains the only empirical anchor.**

* *Upper bracket (early corridor).* Uganda recorded **15 imported confirmed cases** while DRC
  accumulated **1040** confirmed cases between Uganda's first case (2026-05-15) and its last
  (2026-06-21) — **1.44 × 10⁻²** importations per DRC confirmed case, through an exceptional
  pathway (routine Congolese medical referral from Ituri into Hoima/Kampala, plus the DRC–Uganda
  trucking route) *before* Uganda closed official crossings on 2026-05-27.
* *Lower bracket (post-closure).* Over the **7394** DRC confirmed cases added between 2026-06-22
  and the anchor (8442 − 1048), Uganda recorded **zero** importations → **≤ 4.06 × 10⁻⁴ per case**
  by the rule of three.

My Uganda rate of **1.417 × 10⁻⁴ per case** implies an expectation of **1.048** importations over
that post-closure window, so **P(observe zero) = 0.351** — consistent with the record (0.373 last
run).

*Purely empirical cross-check.* Treating the post-closure regime as a single Poisson rate after 0
events in 7394 source cases, the predictive probability of ≥1 importation over the next 1774.2
source cases is **0.102** under a Jeffreys Gamma(0.5, N) posterior and **0.194** under a flat
Gamma(1, N). My province-resolved Uganda +4 is **0.222** — still above the flat-prior ceiling, by
**+0.029** (the prior run's gap was +0.024; it widened because the zero-history denominator grew
faster than my rate fell). The excess is justified by information a single-rate model cannot see —
38% of North Kivu's cases on the Kasindi/Mpondwe axis, Kamango on the invasion-risk list, the armed
attack on the Vulemba screening post — but it is a real tension and is uncertainty #2 in §9.

**Zero-history constraint.** The eight non-Uganda neighbours × 8442 DRC confirmed cases have
produced **zero** detected importations. My coefficients imply a total historical expectation of
**1.183**, i.e. **P(observing zero) = 0.306** — consistent with the record but more strained than
last run (0.338). *This diagnostic applies current shares to the whole cumulative case count and
therefore materially overstates CAR, RoC and Rwanda, whose Sud Ubangi, Tshopo and North Kivu
channels only became large in the last few weeks.* Per-neighbour historical expectations:
South Sudan 0.355, Rwanda 0.297, CAR 0.207, RoC 0.120, Burundi 0.081, Tanzania 0.050, Zambia 0.041,
Angola 0.033.

**Historical cross-check (web).** The 2018–2020 Kivu outbreak (3470 cases) produced **4 imported
cases into Uganda and zero into every other neighbour** — ~1.2 × 10⁻³ per source case into the
single most-connected neighbour, and effectively zero elsewhere. My forward Uganda coefficient
(1.42 × 10⁻⁴) sits an order of magnitude below that, and far below it for everyone else. The two
prior BDBV outbreaks (Uganda 2007, 131 cases; DRC 2012, 62 cases) exported nothing at all.

**Order-of-magnitude bound (web).** ECDC's method gives ~1 importation per 23000 travellers leaving
the outbreak region. DRC's monitored points recorded **247045–275103 movements per day** over
2026-09-27 → 10-02 at 97.0–97.9% screening coverage; naively applying ECDC's rate would predict ~11
importations per day, which is absurd — precisely because those counts are dominated by short-range
circulation *inside* the affected provinces, not by people leaving the outbreak region and crossing
an international frontier. ECDC is used only as a reminder that per-traveller rates cannot be read
off point-of-entry volumes; the in-repo Uganda calibration remains the anchor.

### (f) Local transmission

`q_i` = P(≥1 *detected* onward generation | importation), from a branching process with a
negative-binomial offspring distribution, `P = 1 − (k/(k+R))^k`, **k = 0.18** (Althaus 2015):
**0.162** at R = 0.3 (immediate isolation — Toth's locally-acquired R), **0.282** at R = 0.95
(Althaus's mean R), **0.400** at R = 2.9 (Toth's traveller R). Empirical anchors from the repo and
CDC: **Uganda 2026** — 15 importations produced one seeding event and 5 local cases; **Uganda 2019**
— 4 importations, no onward generation; **West Africa 2014** — Nigeria (20 cases) and Mali (8)
seeded onward transmission, Senegal (1) did not.

Assigned by how late a first case would plausibly be detected — the asymmetry WHO's rapid risk
assessment driver (ii) prescribes. All are *structural priors*, **held unchanged from 2026-09-22**:
no new regional readiness measurement has been published since WHO's 2026-09-13 repeat-readiness
average of 55% → 61%, and the priority tiering (DRC 1A; Uganda, CAR, South Sudan, RoC, Burundi,
Rwanda 1B; Angola, Tanzania, Zambia 2) is likewise unchanged.

| | CAR | South Sudan | RoC | Tanzania | Angola | Burundi | Zambia | Rwanda | Uganda |
|---|---|---|---|---|---|---|---|---|---|
| `q_i` | 0.34 | 0.31 | 0.28 | 0.25 | 0.25 | 0.24 | 0.24 | 0.17 | 0.14 |

`g_k` = **[0.15, 0.40, 0.65, 0.85]** — the fraction of accumulated importation probability old
enough to have produced *and had detected* an onward generation by +k. The EVD serial interval is
~15 days plus a detection lag, so an importation arriving in week +4 cannot show a detected second
generation inside the window; the non-zero value at +1 allows for an importation that already
occurred undetected before the anchor. **This construction guarantees `local_transmission ≤
imported_case` and monotonicity by design.** Held unchanged. *Structural prior.*

**No vaccine damping.** `pharma_summary.json` records that there is **still no licensed BDBV
vaccine** and that WHO's guidance is explicit that **ERVEBO should not be used programmatically for
BDBV**. Neighbours therefore have no validated ring-vaccination tool, so `q_i` is not reduced on
pharmaceutical grounds. (ERVEBO stockouts inside DRC — Bas-Uélé, Tshopo and Ituri — are evidence
about DRC's response, not about neighbours' establishment risk, and are used only in §3d.)

### (g) Reporting floor

Probabilities are floored at **0.001** so no cell reports 0.000 for a genuinely non-zero rare event.
**This is a change from the 0.01 floor used in every prior run.** The CSV carries three decimals, so
a 0.01 floor needlessly collapsed more than twenty genuinely differentiated cells onto a single
value; at 0.001 only nine `local_transmission` cells sit on the floor, and §5 tabulates the
unrounded values for all of them. Readers comparing with the 2026-09-22 CSV should note that part
of the apparent fall in the small-neighbour rows is this change, not a change of view.

### (h) `ANY_NEIGHBOUR` and the dependence assumption

The aggregate is computed under **positive dependence**, not independence. All nine hazards are
driven by the same source-pressure process `E(w)` and the same national detection cascade; a
regional surge or a regional reporting failure moves every neighbour together. Independence
therefore *overstates* P(at least one), because it treats nine correlated near-misses as nine
independent chances.

I use a **Clayton survival copula** with **θ = 0.5**, which preserves the per-neighbour marginals
exactly:

```
1 - ANY  =  ( sum_i (1 - p_i)^(-theta)  -  (n - 1) ) ^ (-1/theta)
```

θ = 0 reproduces independence exactly; θ = 0.5 corresponds to a gamma common shock of variance 0.5
on the shared hazard — i.e. the realized regional regime could plausibly be ~30% or ~170% of the
central projection. That is a *modest* assumption given that the observed weekly series has swung
586 → 475 → 383 → 449 inside a month. **θ = 0.5 is a structural prior**, the one genuinely new
modelling choice this run.

What it costs: at +4, independence would give `ANY` **0.391** for `imported_case` and **0.080** for
`local_transmission`; the Clayton aggregate gives **0.370** and **0.077**. The correlation matters
most between **Uganda and South Sudan** (whose channels have now fully diverged — Uganda's is North
Kivu, South Sudan's is Haut-Uélé — so this pair is *less* coupled than a month ago) and between
**CAR and the Republic of the Congo**, which share the Sud Ubangi, Bas-Uélé and Haut-Uélé channels
almost exactly and would move together on a single further confirmation in Bulu.

The aggregate is computed from the **unrounded** marginals; using rounded ones would overstate it
because of the floor. It still satisfies `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` against the *reported*
values at every event × horizon (§6).

---

## 4. Per-neighbour driver assessment

### Drivers common to all neighbours

* **WHO's standing risk level, restated in the Disease Outbreak News of 25 September 2026:** risk of
  further spread **very high** within DRC, **high** for countries sharing land borders, **low** in
  the rest of the African region and globally. WHO names **Bulu (Sud Ubangi)** and **Dungu
  (Haut-Uélé, bordering South Sudan)** as the two recently affected zones that increase the risk of
  cross-border transmission, and calls for *"coordinated outbreak control, strengthened cross-border
  collaboration, and sustained surveillance and preparedness to prevent further regional spread."*
* **The outbreak is declining in aggregate but the decline has stalled, and it is still
  redistributing.** WHO ESR 19 (data as of 2026-09-20): 1633 confirmed cases in the most recent 21
  days, **−5.0%**, with Ituri **−25.8%** and Haut-Uélé **−18.3%** offset by North Kivu **+72.7%**
  and Tshopo 10 → 20; 49 of 63 affected health zones (77.8%) reported at least one new case in that
  period. The weekly series since then has gone 383 → ~449.
* **Ascertainment is thin and the picture understates transmission.** National sample positivity ran
  **9.1% (09-25), 18.5% (09-26), 18.1% (09-27), 14.5% (09-28), 16.2% (09-29), 16.0% (09-30), 16.8%
  (10-01), 20.4% (10-02)**; Africa CDC lists high positivity as an operational risk. Roughly one
  sample in six tested nationally — and one in four in Ituri on some days — returns positive, which
  means testing is reaching only a fraction of infections. Every probability here is for a
  *detected, laboratory-confirmed* case, so this cuts toward undetected movement.
* **Borders stay open by design, and the national interception layer is functioning.** Strategic
  points of entry and control were **100% functional in Ituri, North Kivu and Tshopo on every day
  2026-09-27 → 10-02**; **247045 to 275103 travellers per day** were recorded at **97.0–97.9%
  screened**, 96.9–97.9% hand-washing and 98.1–99.0% sensitised; report completeness ran 84.8–98.0%.
  WHO and Africa CDC continue to recommend against travel or trade restrictions.
* **But interception fails exactly where it matters, and is now being attacked.** The **fatal armed
  attack on the Vulemba point of control (Kalunguta, North Kivu) on 2026-09-26**, which killed the
  provider assigned to traveller screening; the **body from Uganda at Dele (Rwampara, Ituri) that
  could not be swabbed on 2026-09-26** for want of security cooperation (0% of Ituri's intercepted
  bodies swabbed that day); the **Avakubi point of control in Ituri non-functional because of
  insecurity**; Tshopo's PoE report completeness at **44.4% on 09-28**; and Haut-Uélé, Bas-Uélé,
  South Kivu and Sud Ubangi absent from the national indicator table altogether.
* **Regional preparedness is broad and unchanged since 2026-09-13.** WHO's recategorisation *"on the
  basis of regional cross-border risk modelling and the evolving epidemiological situation"*: **DRC
  Priority 1A (response)**; **Uganda, CAR, South Sudan, Republic of the Congo, Burundi and Rwanda
  Priority 1B**; **Angola, Ethiopia, Tanzania, Kenya and Zambia Priority 2**. Ten of the eleven
  high-priority countries have completed repeat readiness assessments, **average score 55% → 61%**;
  regional technical deployments continue in CAR, DRC and Uganda. No newer readiness measurement
  exists in the repo, which is why `q_i` is unchanged (§3f).
* **No neighbour has reported a case.** Confirmed in-repo and independently by WHO's 25 September
  Disease Outbreak News.

### Uganda — highest risk by a wide margin (imported +4 = **0.222**, local +4 = **0.026**)

*Down from 0.26, following through on the prior run's own stated rule.*

**For.** Uganda is the only neighbour with **realized importation precedent in this outbreak** — 15
imported confirmed cases, 5 locally acquired, 2 deaths — and in the previous DRC outbreak too (4
cases in 2019). The structural pathways are routine Congolese medical referral from Ituri into
Hoima and Kampala, and the DRC–Uganda trucking route. **37.7% of North Kivu's cases sit in zones on
the Uganda border axis** — Beni (53 cases, 35% of the province; hosts Kasindi) and Mutwanga (4
cases; hosts Mpondwe, 1047 pax/day) — and **Kamango**, which hosts Busunga, the highest-volume
crossing in the in-repo table at **1308 pax/day**, is still on WHO's invasion-risk list, whose other
hits have now twice come true. The **Vulemba killing** removed a screening provider from that exact
axis. And the Dele interceptions show that the Bunia–Uganda road carries traffic including corpses
in both directions.

**Against.** Official crossings have been closed to non-essential travel since 2026-05-27 and **no
reopening is reported up to the cutoff**; 32 points of entry screen inbound and outbound travellers
with holding facilities; mobile laboratories sit at **Bwera (Kasese)** and **Arua City**, on the two
relevant border axes; a Ugandan mobile laboratory operates inside DRC at Butembo; 826 contacts were
closed out with 100% follow-up; Uganda is Priority 1B with a completed repeat readiness assessment
and continuing regional technical deployment. Quantitatively, **Ituri's border-corridor share is
0.0%** and **national exposure is −12.8%**.

**Net.** `kappa` −5.6%, exposure −12.8% → **0.222** at +4. This lands below the ~0.23 that my prior
run said Uganda should fall to under exactly these conditions. `local` **0.026**: Uganda has the
lowest `q` (0.14) of any neighbour, because its detection would be fastest.

### South Sudan — second (imported +4 = **0.072**, local +4 = **0.019**)

*Down from 0.09; the fall is mostly exposure, partly Dungu's silence.*

**For.** **Dungu**, the first affected health zone sitting directly on the South Sudanese border,
remains affected, and WHO's Disease Outbreak News of 25 September names it as a cross-border
concern; INSP repeated the call for reinforced cross-border surveillance with South Sudan on
2026-09-24. Haut-Uélé's transmission is sustained (Wamba, Rungu, Boma Mangbetu, Pawa, Isiro all
notifying through 10-02) and its detection is the weakest of the actively transmitting provinces:
**absent from the national PoE indicator table**, the **highest provincial test positivity in the
country** (30.0% on 09-25), four-zone medicine stockouts, no water at the Wamba treatment centre,
delayed community-relay activation. South Sudan's own western border counties — **Tambura, Ezo,
Nzara, Yambio, Ibba** — face this axis across a porous frontier, and WHO keeps South Sudan at
Priority 1B.

**Against.** **Dungu has produced no second case in 14 days** and still stands at one confirmed case
(2026-09-18). The northern Ituri leg that used to feed Eastern Equatoria is quieter than ever: Aru
35 days silent, Ariwara 46, Mahagi 67. South Sudan has completed a repeat readiness assessment, has
its **PHEOC activated in alert mode**, has strengthened surveillance at border crossings, and sits
inside the four-country coordination arrangement with DRC, Uganda and CAR.

**Net.** `kappa` −7.3%, exposure −12.8% → **0.072** at +4. `q = 0.31` (second highest); `local`
**0.019**.

### Rwanda — third, and the only neighbour whose corridor intensity rose materially (imported +4 = **0.061**, local +4 = **0.009**)

*Essentially flat at 0.061 against a 12.8% exposure fall — a real relative rise, and the largest
`kappa` move of the run at +15.8%.*

**For.** On 2026-10-02 the outbreak took its **first southward step in North Kivu**: **Alimbongo
(4 cases, newly affected), Kayna (2) and Lubero (1)** are southern-Lubero zones on the Goma axis.
**Alimbongo was on WHO's two-week invasion-risk list** — the list's *second* validated prediction
after Dungu — and **six Rwanda-facing zones remain on it** (Karisimbi, Rutshuru, Nyiragongo,
Kirotshe, Rwanguba, Kibirizi). Goma–Gisenyi is one of the busiest land crossings in Africa. South
Kivu's Bukavu axis adds a small, decaying residual.

**Against.** The active front is still **150–250 km north of the Rwandan border**; **Goma health
zone has been `ended` since 2026-05-25 (130 days)**; WHO's list of this outbreak's cross-border
routes still contains **no DRC–Rwanda crossing**; Rwanda has imposed mandatory quarantine on
returning travellers from DRC since 22 May, is Priority 1B and has completed a repeat readiness
assessment; and its detection would be among the fastest in the set (`q = 0.17`).

**Net.** **0.061** at +4. This is the neighbour where I diverge most from the published stochastic
model, which puts South Sudan an order of magnitude above Rwanda while I have them at 1.2×. See
uncertainty #3.

### Central African Republic — fourth (imported +4 = **0.042**, local +4 = **0.012**)

*Down from 0.06, despite its Sud Ubangi coefficient rising.*

**For.** **Sud Ubangi notified a second confirmed case in Bulu on 2026-09-22**, which INSP reads as
*continued transmission beyond the single imported case*; the province contains **Zongo, directly
across the Ubangi from Bangui**; Africa CDC categorises the provincial event's epidemiological risk
as **high** and flags *"cross-border surveillance along the Ubangi River"*; WHO's 25 September
Disease Outbreak News names Bulu as one of the two cross-border concerns. CAR's other land channel,
**Bas-Uélé**, is the weakest-covered province in the country — no treatment centre, the Buta transit
centre still under construction, ERVEBO stock zero, no functional triage zone anywhere in Ganga,
alerts handled outside the national indicator table. WHO has CAR at Priority 1B and it is one of
only three countries still receiving regional technical deployments.

**Against.** Sud Ubangi has been **silent for 10 days** since 09-22, and Bas-Uélé for 6 days since
09-26; both are absolutely small (2 and 3 cases respectively in the period). Sud Ubangi's realised
13-day share is 0.0013. Watsa, Makoro, Niangara and Poko on the Haut-Uélé/Bas-Uélé axis remain on
the invasion-risk list but have produced nothing in three weeks. MSF coordination has been initiated
at Bulu and post-exposure-prophylaxis experts deployed.

**Net.** The Sud Ubangi coefficient rise (+9%) and the 2.6 multiplier are more than cancelled by the
collapse of Sud Ubangi's realised share (0.0030 → 0.0012 forward) and the exposure fall: `kappa`
−6.5% → **0.042** at +4. `q` is the highest of any neighbour at **0.34**, so `local` is **0.012** —
the second-highest local-transmission probability in the set despite CAR being only fourth on
importation.

### Republic of the Congo — fifth (imported +4 = **0.025**, local +4 = **0.006**)

*Down from 0.04 — the largest proportional fall of the run.*

**For.** WHO has RoC at Priority 1B. Sud Ubangi fronts the Ubangi river border along its whole
western edge and now has two confirmed cases; the Congo-river system connects **Kisangani** — where
Makiso-Kisangani confirmed again on 10-02 — to Brazzaville; and the index case that seeded Sud
Ubangi did so by **public river transport (baleinière)** through South Kivu, Ituri and Tshopo, which
is direct evidence that the fluvial corridor moves infection over long distances.

**Against.** INSP explicitly describes **"a lull in Tshopo"** on both 2026-10-01 and 10-02; the
province's share halved to ~1.1%; Kabondo's last case is 09-18 and Bafwasende's 09-12. River travel
is slow relative to the incubation period, which cuts both ways. RoC has completed a repeat
readiness assessment and attended the Bangui corridor meeting.

**Net.** `kappa` −16.1%, the largest fall in the set, plus exposure −12.8% → **0.025** at +4.
`q = 0.28`; `local` **0.006**.

### Burundi (imported +4 = **0.017**, local +4 = **0.003**)

Its real channel is South Kivu (Uvira/Kavimvira), where the Kavimvira, Kalundu Port SNCC and Baraka
points of entry still have no isolation facility — but where there has been **no confirmed case for
126 days** and the province is `ended`. The North Kivu southward step helps Burundi only weakly and
indirectly, for the same geography reason as Rwanda. `kappa` +13.3% on the North Kivu coefficient,
but from a very low base and against a 12.8% exposure fall. Priority 1B, repeat readiness completed.
`q` 0.24.

### Tanzania (+4 = **0.010**), Zambia (**0.009**) and Angola (**0.007**)

All three are fed almost entirely by the dormant South Kivu / Lake Tanganyika axis (Tanzania,
Zambia) or the long fluvial route toward Kinshasa with a small Sud Ubangi term (Angola). **None has
any active transmission within several hundred kilometres of its border**, and none has any
importation precedent in this or any prior BDBV outbreak. All three have completed repeat readiness
assessments and all three remain at **WHO Priority 2**. Zambia is noted in external reporting as
having strong transport and trading linkages with DRC through its major border posts, which is why
it is not placed below Angola. At three decimals these three are now genuinely differentiated rather
than tied on a floor, which they were in every prior run.

---

## 5. Reported and unrounded probabilities — every CSV value traced

`Lambda_i(+k)` = `kappa_i` × `cumE(k)` + `c_i,SouthKivu` × `cumC(k)`, with
`cumE` = [557.01, 976.57, 1382.15, 1774.20] and `cumC` = [0.40, 0.54, 0.59, 0.61].

*Worked example — Uganda +4:*
`Lambda` = 1.417263×10⁻⁴ × 1774.20 + 1.50×10⁻⁵ × 0.61 = 0.251451 + 0.000009 = **0.251460**;
`p` = 1 − e^(−0.251460) = **0.222336** → reported **0.222**;
`local` = 0.222336 × 0.14 × 0.85 = **0.026458** → reported **0.026**.

All values below are **post-normalisation-repair** (§6.1).

### `imported_case` (unrounded → reported)

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.075913 → **0.076** | 0.129262 → **0.129** | 0.177902 → **0.178** | 0.222336 → **0.222** |
| South Sudan | 0.023168 → **0.023** | 0.040264 → **0.040** | 0.056506 → **0.057** | 0.071945 → **0.072** |
| Rwanda | 0.019449 → **0.019** | 0.033835 → **0.034** | 0.047532 → **0.048** | 0.060586 → **0.061** |
| Central African Republic | 0.013540 → **0.014** | 0.023617 → **0.024** | 0.033260 → **0.033** | 0.042492 → **0.042** |
| Republic of the Congo | 0.007897 → **0.008** | 0.013803 → **0.014** | 0.019479 → **0.019** | 0.024934 → **0.025** |
| Burundi | 0.005402 → **0.005** | 0.009429 → **0.009** | 0.013296 → **0.013** | 0.017016 → **0.017** |
| Tanzania | 0.003309 → **0.003** | 0.005785 → **0.006** | 0.008169 → **0.008** | 0.010467 → **0.010** |
| Zambia | 0.002738 → **0.003** | 0.004793 → **0.005** | 0.006775 → **0.007** | 0.008686 → **0.009** |
| Angola | 0.002204 → **0.002** | 0.003861 → **0.004** | 0.005460 → **0.005** | 0.007002 → **0.007** |
| **ANY_NEIGHBOUR** | 0.141994 → **0.142** | 0.231569 → **0.232** | 0.306682 → **0.307** | 0.370312 → **0.370** |

### `local_transmission` (unrounded → reported; `q_i · g_k` applied to the row above)

| neighbour | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| Uganda | 0.001594 → **0.002** | 0.007239 → **0.007** | 0.016189 → **0.016** | 0.026458 → **0.026** |
| South Sudan | 0.001077 → **0.001** | 0.004993 → **0.005** | 0.011386 → **0.011** | 0.018957 → **0.019** |
| Central African Republic | 0.000691 → **0.001** ᶠ | 0.003212 → **0.003** | 0.007350 → **0.007** | 0.012280 → **0.012** |
| Rwanda | 0.000496 → **0.001** ᶠ | 0.002301 → **0.002** | 0.005252 → **0.005** | 0.008755 → **0.009** |
| Republic of the Congo | 0.000332 → **0.001** ᶠ | 0.001546 → **0.002** | 0.003545 → **0.004** | 0.005934 → **0.006** |
| Burundi | 0.000194 → **0.001** ᶠ | 0.000905 → **0.001** ᶠ | 0.002074 → **0.002** | 0.003471 → **0.003** |
| Tanzania | 0.000124 → **0.001** ᶠ | 0.000579 → **0.001** ᶠ | 0.001328 → **0.001** | 0.002224 → **0.002** |
| Zambia | 0.000099 → **0.001** ᶠ | 0.000460 → **0.001** ᶠ | 0.001057 → **0.001** | 0.001772 → **0.002** |
| Angola | 0.000083 → **0.001** ᶠ | 0.000386 → **0.001** ᶠ | 0.000887 → **0.001** ᶠ | 0.001488 → **0.001** |
| **ANY_NEIGHBOUR** | 0.004676 → **0.005** | 0.021345 → **0.021** | 0.047665 → **0.048** | 0.077531 → **0.078** |

ᶠ = on the 0.001 reporting floor (§3g). Nine of the 36 `local_transmission` cells and none of the
36 `imported_case` cells are floored.

---

## 6. Self-check

Structural checks performed directly against the written CSV (the script re-runs all of these plus
the numeric ones automatically):

* **header matches the required schema exactly**, field for field;
* **80 rows** = 9 neighbours × 2 events × 4 horizons + 8 `ANY_NEIGHBOUR` rows; verified
  **8 rows per `neighbour_country`** for all ten names;
* `source_countries` = `DRC` on all 80 rows; **DRC never appears as a `neighbour_country`**;
* all probabilities in [0, 1] and all **strictly interior** — no 0.000 and no 1.000 anywhere;
* **non-decreasing across +1 → +4** for every neighbour × event (verify from the §5 tables: every
  row is strictly increasing except floored `local_transmission` cells, which are constant);
* **`local_transmission` ≤ `imported_case`** at every neighbour × horizon — guaranteed by
  construction in §3(f) since `q_i · g_k` ≤ 0.34 × 0.85 = 0.289 < 1, and re-checked after rounding:
  the tightest pair is Angola +1 (0.001 ≤ 0.002);
* **`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)`** per event × horizon against the **reported** values:

| event | horizon | max_i | ANY | Σ_i | ok |
|---|---|---|---|---|---|
| imported_case | +1 | 0.076 | **0.142** | 0.153 | ✔ |
| imported_case | +2 | 0.129 | **0.232** | 0.265 | ✔ |
| imported_case | +3 | 0.178 | **0.307** | 0.368 | ✔ |
| imported_case | +4 | 0.222 | **0.370** | 0.465 | ✔ |
| local_transmission | +1 | 0.002 | **0.005** | 0.010 | ✔ |
| local_transmission | +2 | 0.007 | **0.021** | 0.023 | ✔ |
| local_transmission | +3 | 0.016 | **0.048** | 0.048 | ✔ (equality at the upper bound) |
| local_transmission | +4 | 0.026 | **0.078** | 0.080 | ✔ |

* horizon dates and `days_from_anchor` consistent on every row: (+1, 2026-10-11, 9),
  (+2, 2026-10-18, 16), (+3, 2026-10-25, 23), (+4, 2026-11-01, 30); `anchor_date` 2026-10-02 and
  `forecast_date` 2026-10-06 on all 80 rows;
* the realised province split (770 over 13 days) reconciles **exactly** with the cumulative
  increment 8442 − 7672 (the script asserts this day by day for all thirteen days).

### 6.1 Normalisation repair, and what it changed

**The first version of this forecast was not machine-verified.** The model script could not be
executed in the authoring session (see the caveat at the top), so the CSV was hand-evaluated. When
the coordinator ran the script outside that environment it **aborted on the share-sum assertion**
before reaching the write step, so nothing had been regenerated or checked.

**The bug.** The forward province shares were built by rounding each realised mean to 4 dp and then
subtracting a hand-tuned constant from Ituri to make the six sum to 1:

```python
"Ituri": round(_base["Ituri"] - NK_SHIFT, 4) - 0.0005,     # magic constant
```

That constant under-absorbed the rounding residual by 2 × 10⁻⁴, giving a vector summing to 1.0002.
It is now replaced by an explicit normalisation: the five non-Ituri entries are rounded as before,
**Ituri is set to `1 − sum(the other five)`**, and two assertions guard it — the sum identity, and a
check that the residual Ituri absorbs stays within `SHARE_RESIDUAL_TOL = 2 × 10⁻³` of its intended
rounded mean, so a genuine re-specification cannot be silently swallowed. The script now prints the
residual.

**What the repair implies, against what the hand arithmetic assumed.**

| | hand-computed | buggy script | **repaired** |
|---|---|---|---|
| Ituri share | 0.5814 | 0.5815 | **0.5813** |
| Bas-Uélé share | 0.0030 | 0.0031 | **0.0031** |
| sum | 1.0000 | 1.0002 ✗ | **1.0000 by construction** |

So the hand arithmetic was wrong in **two** places, not one: it used Ituri 0.5814 (the repair gives
0.5813, −1 × 10⁻⁴) and, more consequentially, **Bas-Uélé 0.0030 where `round(0.0030518, 4)` is
0.0031** (+1 × 10⁻⁴). The Bas-Uélé slip matters out of proportion to its size because Bas-Uélé
carries a 2.5 detection multiplier and the largest corridor coefficients in the table (CAR 1.0000,
RoC 0.1900), so its effective weight rises 0.00750 → 0.00775 and CAR's `kappa` rises 1.03%.

**Five of the 80 published values moved at 3 dp**, all upward, none by more than one unit in the
last place:

| cell | before | after | unrounded after |
|---|---|---|---|
| Central African Republic, `imported_case`, +1 | 0.013 | **0.014** | 0.013540 |
| Central African Republic, `imported_case`, +2 | 0.023 | **0.024** | 0.023617 |
| `ANY_NEIGHBOUR`, `imported_case`, +2 | 0.231 | **0.232** | 0.231569 |
| `ANY_NEIGHBOUR`, `imported_case`, +3 | 0.306 | **0.307** | 0.306682 |
| `ANY_NEIGHBOUR`, `local_transmission`, +4 | 0.077 | **0.078** | 0.077531 |

The other 75 values are unchanged at 3 dp. Nothing about the substantive forecast moves: CAR stays
fourth, the `ANY_NEIGHBOUR` `imported_case` headline reads **0.142 / 0.232 / 0.307 / 0.370** instead
of 0.142 / 0.231 / 0.306 / 0.370, and every coherence property still holds (§6). §3(b), §3(d),
§3(e) and §5 have been updated to the repaired values.

**Status of the CSV.** `forecasts/spread/2026-10-06_full.csv` has been hand-patched with those five
cells so the file on disk is the best current estimate, but it is **still hand arithmetic**. The
script's regenerated output supersedes it wherever the two differ.

### 6.2 Cells closest to a rounding boundary

These are the cells that would move by 0.001 first if the machine run disagrees with my arithmetic,
each with its distance from the nearest 3-decimal boundary (post-repair values).

| cell | unrounded | boundary | margin | would become |
|---|---|---|---|---|
| South Sudan, `imported_case`, +3 | 0.056506 | 0.0565 | **5.6 × 10⁻⁶** | 0.056 |
| Central African Republic, `imported_case`, +4 | 0.042492 | 0.0425 | **8.4 × 10⁻⁶** | 0.043 |
| Angola, `local_transmission`, +4 | 0.001488 | 0.0015 | **1.2 × 10⁻⁵** | 0.002 |
| `ANY_NEIGHBOUR`, `local_transmission`, +4 | 0.077531 | 0.0775 | **3.1 × 10⁻⁵** | 0.077 |
| Rwanda, `imported_case`, +3 | 0.047532 | 0.0475 | **3.2 × 10⁻⁵** | 0.047 |
| Tanzania, `imported_case`, +4 | 0.010467 | 0.0105 | **3.3 × 10⁻⁵** | 0.011 |
| Angola, `imported_case`, +3 | 0.005460 | 0.0055 | **4.0 × 10⁻⁵** | 0.006 |
| `ANY_NEIGHBOUR`, `imported_case`, +2 | 0.231569 | 0.2315 | **6.9 × 10⁻⁵** | 0.231 |

CAR +4 is new to this list: the repair pushed it from 0.042068 to 0.042492, i.e. from comfortably
inside 0.042 to 8 × 10⁻⁶ below the 0.043 boundary. My working precision on these quantities is
~10⁻⁸ (the multiplications are short exact decimals and the exponentials were evaluated by series to
five or six terms), so each should be stable — but the first three are within a part in 10⁵ of
flipping, and none of them changes any ordering, any coherence property or any conclusion.

---

## 7. What changed since the 2026-09-22 prior, and why

| | 2026-09-22 | 2026-10-06 | why |
|---|---|---|---|
| anchor | 2026-09-18, 7614 confirmed | **2026-10-02, 8442 confirmed** | fourteen more reporting days (INSP N°128–N°141) |
| weekly series | …572 / 475 est | **…475 / 383 / 449 est** | the sharp fall stalled and partially reversed |
| weekly growth ratio | 0.962 raw / 0.979 damped | **0.940 raw / 0.967 damped** | the 383 trough pulls the six-week fit down |
| four-week exposure | 2034 | **1774.2 (−12.8%)** | second consecutive fall |
| affected health zones | 63 | **64** | **Alimbongo (North Kivu), 2026-10-02 — 2nd validated hit of WHO's invasion-risk list** |
| neighbour set | 10 (incl. Kenya) | **9** | the task frame is DRC's land-border neighbours; Kenya borders Uganda, not DRC |
| reporting floor | 0.01 | **0.001** | three-decimal output; the old floor hid real differentiation |
| `ANY` dependence | independence | **Clayton copula, θ = 0.5** | all nine hazards share one source-pressure process; independence overstates P(≥1) |
| Ituri share (forward) | 0.591 | **0.5814** | realised 60.0% / 59.4%, minus the North Kivu shift |
| North Kivu share (forward) | 0.320 | **0.3473** | realised 33.3% / 33.1%, plus re-acceleration |
| Ituri border-corridor share | 2.0% | **0.0%** | **zero cases in Aru, Ariwara, Mahagi, Boga, Tchomia over six days** |
| North Kivu border-corridor share | 41.4% | **37.7%** | Beni 53 of 151, Mutwanga 4 |
| Haut-Uélé multiplier | 1.0 | **1.3** | absent from the PoE table; 30.0% test positivity; 4-zone stockouts; no water at Wamba |
| Tshopo multiplier | 1.0 | **1.2** | PoE report completeness 44.4% on 09-28 |
| Sud Ubangi multiplier | 2.3 | **2.6** | second confirmed case, then 10 days of silence and no PoE presence |
| South Kivu residual | [0.50, 0.18, 0.07, 0.03] | **[0.40, 0.14, 0.05, 0.02]** | 126 days silent |
| **Uganda imported +4** | 0.26 | **0.222** | Ituri corridor 2.0% → 0.0%, exposure −12.8%; follows the prior's own ~0.23 rule |
| **South Sudan imported +4** | 0.09 | **0.072** | **Dungu silent 14 days** (coefficient −10%), offset by the new 1.3 Haut-Uélé multiplier |
| **Rwanda imported +4** | 0.06 | **0.061** | **flat against a 12.8% exposure fall**: Alimbongo/Kayna/Lubero, six Rwanda-facing zones still on WHO's list |
| **CAR imported +4** | 0.06 | **0.042** | Sud Ubangi coefficient +9% and multiplier 2.6, but its realised share collapsed to 0.0012 |
| **RoC imported +4** | 0.04 | **0.025** | **"a lull in Tshopo"** (coefficient −10%), Tshopo's share halved |
| Burundi / Tanzania / Zambia / Angola +4 | 0.02 / 0.01 / 0.01 / 0.01 | **0.017 / 0.010 / 0.009 / 0.007** | now differentiated rather than floored |
| Kenya imported +4 | 0.02 | **dropped** | not a land neighbour of DRC |
| `ANY_NEIGHBOUR` imported | 0.17 / 0.28 / 0.38 / 0.47 | **0.142 / 0.232 / 0.307 / 0.370** | second consecutive fall; ≈0.02 of the +4 fall is dropping Kenya and ≈0.02 is the dependence assumption, the rest is exposure |

**Decomposition of the `ANY_NEIGHBOUR` +4 fall, 0.47 → 0.370.** Roughly: −0.02 from removing Kenya
from the set, −0.02 from replacing independence with the Clayton aggregate, and −0.06 from the
12.8% exposure fall net of the corridor-coefficient changes (which were close to neutral in
aggregate: Rwanda, Burundi, Tanzania and Zambia up; Uganda, South Sudan, CAR, RoC and Angola down).

**The one-line summary of the fortnight:** the epidemic's decline stalled, but its *geography*
turned decisively away from the eastern frontiers — Ituri's border zones went completely silent and
Dungu produced no second case — while North Kivu re-accelerated onto the Uganda crossing axis and,
for the first time, took a step south toward Rwanda.

---

## 8. Leading indicators to watch

Ordered by how much a single observation would move this forecast.

1. **A confirmed case in Rutshuru, Nyiragongo, Karisimbi, Kirotshe, Rwanguba or Kibirizi** — the six
   Rwanda-facing zones still on WHO's invasion-risk list, a list that has now been right twice
   (Dungu, Alimbongo). Any one of them would justify taking Rwanda's North Kivu coefficient back
   toward and past its pre-cut level and would make Rwanda the clear number two. Equally
   informative in reverse: if Alimbongo and Kayna stay isolated for 21 days, Rwanda comes back down.
2. **A confirmed case in Kamango.** It hosts Busunga, the highest-volume DRC→Uganda crossing in the
   in-repo table (1308 pax/day), and is on WHO's list. This is the single most consequential zone
   for Uganda.
3. **Any confirmation in Aru, Ariwara, Mahagi, Boga or Tchomia.** Their total quiescence is the main
   reason Uganda and South Sudan fell this run; one case in any of them reverses the Ituri
   coefficient cuts for both.
4. **A second confirmed case in Dungu, or any case in Watsa, Makoro, Niangara or Poko.** Dungu is
   now 14 days silent; at 21 days the South Sudan Haut-Uélé coefficient should be cut again, and a
   second case should restore it to 0.25 or above.
5. **Whether Bulu (Sud Ubangi) produces a third case.** Two cases and 10 days of silence is the
   current state. A third would roughly double CAR's hazard and move RoC with it; 21 days of silence
   would take CAR back toward 0.03.
6. **Whether North Kivu's re-acceleration holds.** Beni's 13 cases on 09-30 and 9 on 10-02, with the
   province at 50% of the national day on 10-02, is the main upside risk in the whole forecast. Two
   more weeks above ~150 cases/week in North Kivu would push Uganda back above 0.25.
7. **Whether the Tshopo lull persists.** INSP called it on 10-01 and 10-02. A resumption at
   Makiso-Kisangani, or actual closure of the DHKis establishment, is the main driver of the RoC
   number.
8. **Security at North Kivu's points of control.** A screening provider was shot dead at Vulemba on
   2026-09-26. If screening coverage on the Butembo–Beni axis degrades measurably from its current
   97%+, Uganda's interception term is too generous.
9. **Haut-Uélé's test positivity and point-of-entry presence.** 30.0% positivity on 09-25 and total
   absence from the national indicator table are what the new 1.3 multiplier encodes. Entry into the
   indicator table, or positivity sustained below ~10%, would unwind it.
10. **Uganda's border-closure status.** The repo's last explicit confirmation is 2026-07-19 and web
    reporting shows no reopening up to the cutoff, but this remains the largest unmonitored
    countervailing assumption in the model. If the Kasindi–Lubiriha and Mpondwe crossings have
    quietly reopened to general traffic, Uganda's coefficients are materially too low.

---

## 9. Key uncertainties

1. **The model script was not executed by me** (see the caveat at the top), so the CSV is
   hand-evaluated from the identical closed form. **This has already produced one defect and two
   arithmetic slips**: the share block failed to normalise (fixed, §6.1), and I used Ituri 0.5814 /
   Bas-Uélé 0.0030 where the stated construction gives 0.5813 / 0.0031 — which moved five of the 80
   published values by one unit in the last place. §6.2 names the eight cells nearest a rounding
   boundary, three of them within a part in 10⁵. This is the single largest *process* risk in the
   run, it is why the method was simplified to constant province shares, and it is only fully
   retired once the regenerated CSV and its self-check output are in hand.
2. **Uganda's +4 still sits above the purely empirical ceiling** — 0.222 against a flat-prior
   predictive of 0.194, a gap of +0.029 that *widened* from +0.024 despite the fall, because the
   zero-history denominator grew faster than my rate fell. I justify the excess by information a
   single-rate model cannot see (38% of North Kivu's cases on the Kasindi/Mpondwe axis, Kamango on
   the invasion-risk list, the Vulemba killing, the Dele body interceptions). If another two zero
   weeks arrive with Ituri's border corridor still at 0%, Uganda should come down to ~0.19.
3. **Rwanda diverges most from the external model.** The *Lancet Infect Dis* study puts South Sudan
   an order of magnitude above Rwanda (69.3% vs 8.6%); I have them at 1.2×. My ratio reflects
   in-repo evidence that study's calibration (anchored on Ituri cumulative cases at 2026-05-18)
   could not have used — WHO's invasion-risk list, and the 10-02 southward step. But it is a genuine
   disagreement with a published model, and if forced to move I would move Rwanda down rather than
   South Sudan up.
4. **The turn may have turned again.** The whole exposure path rests on one estimated week (449.0)
   whose last two days are modelled from day-of-week factors, following a trough week (383) that may
   itself have been a reporting artefact. A week above ~550 would erase the decline and put
   `ANY_NEIGHBOUR` back near 0.45; a week below ~380 would take it under 0.32. The six-week fit and
   the 0.55 damping exponent deliberately blunt this, but it is the largest single driver of every
   number here.
5. **WHO's invasion-risk list is doing a lot of work** and I treat it as evidence on the strength of
   two validated predictions (Dungu 09-13 → affected 09-18; Alimbongo 09-20 → affected 10-02). Two
   hits is not a skill estimate. The repo gives no probabilities, no methodology and no track record
   for the list, so my use of it — raising Rwanda's, Uganda's, Burundi's, Tanzania's and Zambia's
   North Kivu coefficients — is a **structural prior** built on it.
6. **The Sud Ubangi and Bas-Uélé coefficients remain the least-evidenced numbers in the run.** CAR
   1.2 and RoC 1.04 per 1000 cases are structural priors built on geography (Zongo–Bangui, the
   Ubangi frontage) plus INSP's and Africa CDC's river warnings. **The repo contains no mobility
   data for that border at all** — the in-repo point-of-entry table covers only DRC→Uganda
   crossings. These could be wrong by a factor of two in either direction, and with a Sud Ubangi
   share of 0.0012 and a multiplier of 2.6 they are highly leveraged on a single case.
7. **The border-corridor share (§3c) is a short-window measurement on small numbers**, and it is a
   *case-location* measure, not a *movement* measure. Ituri's 0.0% rests on six reporting days; an
   infected trader can reach Mahagi from Bunia in a day, and the Sud Ubangi index case proves that
   long-range movement is real. The point-of-entry volumes themselves are static means over an
   **unstated** set of sitreps (the in-repo mobility review flags this explicitly) and predate the
   outbreak's expansion.
8. **Undetected importations may already exist.** Every probability here is for a *detected,
   laboratory-confirmed* case. National test positivity of 14.5–20.4% means ascertainment is
   incomplete inside DRC, and WHO's rapid risk assessment driver (ii) is explicit that some
   neighbours may lack the capacity to detect an imported case quickly. The zero-history record
   constrains *detected* importations only.
9. **The zero-history diagnostic is more strained than last run** (P(zero) 0.338 → 0.306). It
   applies current shares to the whole cumulative case count and therefore overstates CAR, RoC and
   Rwanda, whose channels are recent — but it is a real warning that the model cannot keep adding
   corridor intensity indefinitely without an observation.
10. **Drivers I could not assess.** The repo contains no mobility data for any border except
    DRC→Uganda, so the Angola, Zambia, Tanzania, Burundi, CAR and RoC corridors rest on geography
    and qualitative warnings alone. I have no current data on any neighbour's *internal*
    surveillance performance (only WHO's single 61% average readiness score), no displacement or
    refugee-flow data post-dating January 2026, no data on informal crossing volumes anywhere, and
    no information on whether Rwanda's May quarantine requirement or Uganda's May border closure
    are still being enforced in practice. The `q_i` values and the `g_k` vector remain unvalidated
    against outcome data, because the event has never been observed.

---

## 10. Reproduction

```bash
cd /home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full
python3 reasoning/code/2026-10-06_spillover_model.py
```

The script reads `data/processed/DRC_numerical_data_daily.csv` at run time, derives the anchor, the
day-of-week completion, the growth fit, the realised province shares and every probability above,
asserts that all thirteen INSP provincial splits reconcile with the series, rewrites
`forecasts/spread/2026-10-06_full.csv`, and then runs the §6 self-check against the file it has just
written. It prints every diagnostic quoted in this document, including the Uganda calibration
bracket, the zero-history constraint and the independence-vs-Clayton comparison.
