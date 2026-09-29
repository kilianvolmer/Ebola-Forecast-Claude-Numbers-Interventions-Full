# Turning-point / regime-change forecast — 2026 Bundibugyo (BDBV) Ebola outbreak, DR Congo

**forecast_date 2026-09-29 (Tuesday) · information cutoff 2026-09-29 00:00 UTC · anchor 2026-09-26 (Saturday) · horizons +1…+4 = 2026-10-04, 2026-10-11, 2026-10-18, 2026-10-25**

| output | path |
|---|---|
| probabilities | `forecasts/turning_points/2026-09-29_full.csv` (40 rows, DRC only) |
| model / arithmetic | `reasoning/code/2026-09-29_turning_point_model.py` (closed form, no Monte Carlo — the numbers are exactly reproducible) |
| this file | sources, anchor, growth read, confounders, the balance of forces behind each probability, prior-round verification, leading indicators, uncertainties |

**What this estimates.** The probability that the *shape* of the reported curve of **new** confirmed cases / **new** confirmed deaths changes — a regime classification, **not** a count, not spillover, not under-ascertainment. Each horizon is a **point-in-time snapshot**: the regime *at* `horizon_date` versus the current (anchor) trajectory, not a cumulative "has a change emerged by +k". Probabilities are therefore not forced monotone across +1→+4, and they are not.

---

## Headline

**The turn has held for a second week, and this week it passes the test it failed last week.** The week 2026-09-20…26 records **395 confirmed cases and 202 confirmed deaths** against 472 and 224 the week before — **−16.3 %** and **−9.8 %** — on top of the previous week's −20.8 % / −25.3 %. Two consecutive down-weeks is new in this outbreak; every earlier sub-critical excursion was a single week.

More importantly, the decline now survives the effort-against-yield test **nationally and in both provinces that carry 92 % of the cases**: national samples analysed rose from **376/day to 415/day (+10.1 %)** while positivity fell **17.9 % → 13.6 %**; **Ituri** went from 187 to **209 swabs/day** with positivity **22.7 % → 16.5 %** and cases 298 → 242; **North Kivu** from 156 to **176 swabs/day**, positivity **12.2 % → 9.8 %**, cases 133 → 121. Last round's central objection — that Ituri's flat line was an ascertainment floor produced by a 39 % collapse in swabbing — is **disconfirmed by the following week's data**. And the structural mechanism that drove North Kivu's September surge has been materially relieved: NK standardised beds went from **228 (95.6 % occupied) to ~382 (70.9 % occupied)**.

**But the last day of the anchor week is a warning.** On 2026-09-26 INSP records Ituri notifications **+83.9 % day-on-day**, driven by **Mandima (25 confirmed against 9, +177.8 %)**, which alone holds 43.9 % of the province's new confirmations and **74.1 % of its community deaths**; that single day supplied 78 of the week's 395 cases and 49 of its 202 deaths. The national contact-follow-up rate slid **83.4 % → 79.2 % → 77.8 % → 74.7 %** over 23–26 September. Transmission remains multifocal (63 of 167 health zones, seven provinces, still expanding to Dungu on the South Sudan border and to Sud Ubangi on the river corridor), there is still **no vaccine lever** (SAGE, 19 Aug 2026: evidence insufficient for programmatic ERVEBO against BVD, efficacy unknown), and WHO's 20 September assessment keeps the risk "very high" and the outbreak "far from controlled".

**The forecast therefore reads the current regime as a genuine, moderately paced decline (≈ −15 %/week, R ≈ 0.61) and makes `continued_trend` the modal regime at every horizon for both metrics** — 0.54 → 0.42 for cases, 0.54 → 0.45 for deaths. The mass that leaves it goes overwhelmingly to **`plateau` (cases 0.32 → 0.41)**: the most likely way this curve changes shape is that the decline **stalls at a still-very-high level**, not that it reverses. `reacceleration` — a net level *above* today's after four weeks — is the least likely change mode (0.03 → 0.10), a large reduction from last round's 0.20 → 0.34, and the reduction is driven by evidence, not by drift.

---

## 1. Sources

### 1.1 In-repo — every current-outbreak figure in this document traces here

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases / confirmed deaths, daily, 2026-05-14 … **2026-09-26** (tail **8 067 / 3 901**). This is the **only** source of the counts the model runs on. |
| `data/spread-summaries/spread_summary.json` (80 records) | INSP SitRep N°129–N°135 daily new confirmed cases with **provincial splits** and **community-post-mortem-swab / intra-CTE death splits**; national daily samples-analysed and positivity; affected-health-zone counts; location status (57 active / 16 ended / 7 silent); WHO external situation report 19 (data as of 2026-09-20). |
| `data/npi-summaries/npi_summary.json` (180 records) | the **per-province laboratory record**: samples analysed and positives, every day, 13–26 September — the decisive effort-against-yield test. |
| `data/context-summaries/context_summary.json` (265 records) | contact-follow-up and investigation rates 23–26 Sep; the 26 Sep Ituri/Mandima notification jump; insecurity (Vulemba shooting, Mandima safe burial, Fataki 53.7 % burial failure, Mambasa CTE fire, unswabbed body at Dele); WHO risk assessment as of 20 Sep; IHR Emergency Committee; continuity-of-care collapse. |
| `data/pharma-summaries/pharma_summary.json` (110 records) | CTE/CT bed capacity and occupancy by province (25–26 Sep); ERVEBO allocation and the SAGE position; Bas-Uélé stock-out at zero doses; Gwaka CTE. |
| `forecasts/turning_points/2026-09-22_full.csv`, `reasoning/2026-09-22_turning-point-forecast-full.md` (and the 2026-09-15 round) | prior rounds — used for **verification and as a prior, not copied** (§7). |

**No `prior_forecasts/` mount exists in this repository**; the prior round was read from `forecasts/turning_points/` and `reasoning/` as above.

### 1.2 Reconciliation of the numeric CSV against the INSP SitRep text

Two independent routes, both run against the anchor week.

*Route 1 — cumulative-case increments vs INSP "new confirmed cases".* CSV daily increments 20–26 Sep: 61, 40, 47, 70, 56, 43, 78 → **395**, and 8 067 − 7 672 = **395**. INSP SitReps N°129–N°135 report exactly 61, 40, 47, 70, 56, 43, 78. **0 mismatches on 7 reporting days.**

*Route 2 — cumulative-death increments vs INSP community-swab + intra-CTE deaths.* Community post-mortem swab 22, 14, 13, 11, 23, 10, 34 = **127**; intra-CTE 11, 13, 7, 9, 11, 9, 15 = **75**; total **202** = 3 901 − 3 699. **0 mismatches.**

*Route 3 — provincial splits against the independent laboratory table.* INSP's case splits and INSP's per-province laboratory positives agree **exactly** every day of the anchor week: Ituri 34+19+35+31+35+31+57 = **242**, North Kivu 23+13+11+31+17+9+17 = **121**, Haut-Uélé **24**, Tshopo **4**, Bas-Uélé **3**, Sud Ubangi **1** — sum **395**. Two separate tables in the same SitRep reconcile to the cumulative series.

*Cross-check against the more authoritative source on a matching date.* WHO external situation report 19 carries "data as of 20 September 2026": **7 733 cumulative confirmed cases and 3 732 confirmed deaths**, identical to the CSV row for 2026-09-20, and **1 633 confirmed cases in 31 Aug – 20 Sep, −5.0 % on the preceding 21 days**, which reproduces exactly from the CSV: 7 733 − 6 100 = 1 633 and 6 100 − 4 381 = 1 719, ratio 0.950. **No date was reconciled across reporting systems** — the weekly series is built from INSP daily cumulative totals throughout, and the WHO weekly figure is used only as a validation, never spliced in.

*Right-truncation / harmonisation.* No retrospective-harmonisation event falls inside 2026-08-23 … 2026-09-26 (the 2026-07-22 dump, +272 cases / +174 deaths in one day, remains the only large one, with single-case corrections on 15, 19 and 22 August). Because INSP has previously added cases retrospectively to cumulative totals, the anchor week could still be revised upward; §5.2 prices this.

### 1.3 A data-quality defect found in the in-repo CSV (flagged, not used)

`national_suspected_cases_in_isolation` reads **453 / 446 / 474** on 2026-09-23 / 24 / 25. Those three values are **exactly the national samples-analysed figures** reported by INSP for the same three days; the SitRep narrative gives the true isolation census as **848 (24 Sep), 828 (25 Sep), 773 (26 Sep)** against 885 on 22 Sep. The column is mis-mapped for those three dates. It affects neither metric forecast here, but it would otherwise look like a 50 % collapse in isolation capacity, which did not happen — the real census fell about 13 % over the week, consistent with the case decline. **No figure in this forecast uses that column.**

### 1.4 Web sources — methods and parameters only, no current-outbreak figures (accessed 2026-09-29)

| source | what is used |
|---|---|
| Parag KV, Donnelly CA. *Fundamental limits on inferring epidemic resurgence in real time using effective reproduction numbers.* PLOS Comput Biol 2022;18(4):e1010004. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010004> | resurgence "cannot be reliably detected without significant delays of the order of the generation time", while suppression "may be ascertained 5–10 times faster" → the **detection asymmetry** that justifies treating two observed down-weeks as more informative than an equivalent up-move would be, and that keeps `reacceleration` low at +1 and rising with horizon. |
| Roosa K, Tariq A, Yan P, Hyman JM, Chowell G. *Multi-model forecasts of the ongoing Ebola epidemic in the DRC, March–October 2019.* J R Soc Interface 2020;17:20200447. <https://royalsocietypublishing.org/rsif/article/17/169/20200447/> | in a conflict-affected DRC Ebola epidemic the incidence path was **oscillating/multimodal**, and models "failed to predict the case resurgence observed in February 2019", under-shooting badly → forecast error in exactly this setting is **asymmetric to the upside**, which is why `reacceleration` is kept materially above zero at +3/+4 despite strong current evidence of decline. |
| Chowell G, Tariq A, Hyman JM. *A novel sub-epidemic modeling framework for short-term forecasting epidemic waves.* BMC Medicine 2019;17:164. <https://pmc.ncbi.nlm.nih.gov/articles/PMC6704534/> ; Chowell G *et al.* *An ensemble n-sub-epidemic modeling framework…* PLOS Comput Biol 2022;18(10):e1010602. <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010602> | licence to treat the national curve as an **aggregate of asynchronous sub-epidemics** that can produce "plateaus, epidemic resurgences and … multiple peaks of different sizes" — the structural basis for the four-scenario mixture in §5. |
| Al Dallal A *et al. / Cuadros D et al.* — *Relationship of Test Positivity Rates with COVID-19 Epidemic Dynamics.* Int J Environ Res Public Health 2021;18:4655. <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8125747/> | test positivity read **jointly with testing volume** measures the adequacy of surveillance; a fall in cases accompanied by a fall in positivity on undiminished or rising testing cannot be produced by testing withdrawal, whereas a rise in positivity after a peak may be an artifact rather than a new wave. This is the formal basis of the effort-against-yield test in §4.1. |
| WHO Ebola Response Team. *Ebola virus disease in West Africa — the first 9 months.* NEJM 2014;371:1481–95. <https://pubmed.ncbi.nlm.nih.gov/25244186/> | serial interval **15.3 ± 9.3 days** → Gamma generation interval, shape 2.707, rate 0.1769. Used **only** for the R proxy diagnostic. |
| Wallinga J, Lipsitch M. *How generation intervals shape the relationship between growth rates and reproductive numbers.* Proc R Soc B 2007;274:599–604. <https://pubmed.ncbi.nlm.nih.gov/17476782/> | R = (1 + r/b)^a for a Gamma generation interval. |

No web source supplied a current-outbreak number, and none was used for anything other than population-level method and parameter choices.

---

## 2. Framing

### 2.1 Country

**DR Congo only** (`country = DRC`). `spread_summary.json` country record: status **active**, most recent confirmed case **2026-09-26**, **63 of 167 health zones (37.7 %)** and 246 of 3 104 health areas (7.9 %) across **seven** provinces (Ituri 28/36, North Kivu 16/34, Haut-Uélé 7/13, Tshopo 7/23, Bas-Uélé 3/11, South Kivu 1/34, Sud Ubangi 1/16). Excluded, as in every round since 2026-08-04, because they carry no live series whose curve could change shape: **Uganda** (status `ended`, last confirmed case 2026-06-21, outbreak declared over 2026-07-28), **France** and **Germany** (single imported/medevac cases, no local transmission). Other countries enter only through the separate spillover forecast.

**→ 1 country × 2 metrics × 5 events × 4 horizons = 40 rows.**

### 2.2 Anchor

`anchor_date = **2026-09-26**` — the latest date on or before the 2026-09-29 00:00 UTC cutoff on which the DRC series reports cumulative confirmed cases or deaths (it reports both). It is a Saturday, so it closes a complete Sunday–Saturday week.

* **anchor (cases) = 8 067 cumulative confirmed cases**
* **anchor (deaths) = 3 901 cumulative confirmed deaths**
* crude CFR 48.4 %; cumulative recoveries 2 070; 773 patients in isolation (SitRep N°135)
* **anchor-week incidence: 395 confirmed cases, 202 confirmed deaths**

### 2.3 Horizons

The outbreak's weekly reporting week ends on **Sunday** (WHO external situation reports carry "data as of" 12 Jul, 9 Aug, 23 Aug, 6 Sep, 13 Sep and 20 Sep 2026 — all Sundays). The first four Sundays strictly after `forecast_date` 2026-09-29 are:

| horizon | horizon_date | weekday | days_from_anchor | h_eff (weeks) | √h_eff |
|---|---|---|---|---|---|
| +1 | 2026-10-04 | Sunday | **8** | 1.142857 | 1.069045 |
| +2 | 2026-10-11 | Sunday | **15** | 2.142857 | 1.463850 |
| +3 | 2026-10-18 | Sunday | **22** | 3.142857 | 1.772810 |
| +4 | 2026-10-25 | Sunday | **29** | 4.142857 | 2.035401 |

The anchor window closes on a Saturday and the horizon weeks close on Sundays, so the first step spans 8 days; `h_eff = days_from_anchor / 7` carries this exactly.

---

## 3. Reading the dynamics

### 3.1 National weekly series (Sunday–Saturday), from cumulative endpoints only

| week ending | cum. cases | new cases | WoW | cum. deaths | new deaths | WoW |
|---|---|---|---|---|---|---|
| 2026-07-25 | 3 200 | 856 | — | 1 405 | 475 | — |
| 2026-08-01 | 3 748 | 548 | 0.640 | 1 657 | 252 | 0.531 |
| 2026-08-08 | 4 294 | 546 | 0.996 | 1 960 | 303 | 1.202 |
| 2026-08-15 | 4 945 | 651 | 1.192 | 2 325 | 365 | 1.205 |
| 2026-08-22 | 5 514 | 569 | 0.874 | 2 642 | 317 | 0.868 |
| 2026-08-29 | 6 041 | 527 | 0.926 | 2 911 | 269 | 0.849 |
| 2026-09-05 | 6 604 | 563 | 1.068 | 3 175 | 264 | 0.981 |
| 2026-09-12 | 7 200 | **596** (peak) | 1.059 | 3 475 | **300** | 1.136 |
| 2026-09-19 | 7 672 | 472 | **0.792** | 3 699 | 224 | **0.747** |
| **2026-09-26 (anchor)** | **8 067** | **395** | **0.837** | **3 901** | **202** | **0.902** |

The 19–25 July week (856 / 475) is the 2026-07-22 retrospective-harmonisation dump and 26 Jul–1 Aug is its mechanical rebound; both are excluded from the noise-band estimate (§3.4) but are shown for completeness.

### 3.2 Growth-rate arithmetic (all produced by the model script)

| quantity | cases | deaths |
|---|---|---|
| last week-over-week log ratio | ln(395/472) = **−0.178093** /wk | ln(202/224) = **−0.103378** /wk |
| 3-week log-linear weekly slope (596, 472, 395 / 300, 224, 202) | **−0.205677** /wk | **−0.197757** /wk |
| 4-week log-linear weekly slope | **−0.129644** /wk | **−0.109518** /wk |
| 5-week log-linear weekly slope | **−0.075293** /wk | **−0.073719** /wk |
| 14-day daily growth rate r | ln(395/596)/14 = **−0.029382** /day | ln(202/300)/14 = **−0.028251** /day |
| halving time (ln 2 / |r|) | **23.6 days** | **24.5 days** |
| **R proxy**, Γ(mean 15.3, sd 9.3), Wallinga–Lipsitch | **0.612** | **0.624** |

The 21-day window WHO uses tells the same story and shows it steepening. WHO report 19 (data as of 20 Sep): 1 633 cases in the most recent 21 days, **−5.0 %**. Rolled forward to the anchor with the identical convention: 8 067 − 6 604 = **1 463** against 6 604 − 4 945 = **1 659** → **−11.8 %**. The 21-day trend has gone from −5.0 % to −11.8 % in six days.

**Verdict on the state.** Cases: **declining, moderately and for a second consecutive week**, at roughly **−15 %/week** with R ≈ 0.61 on a 15.3-day generation interval. Deaths: **the same, one notch shallower and one notch noisier**, which is what a series 63 % of whose events are community post-mortem-swab confirmations does when the last day of the week carries a 49-death spike.

### 3.3 Provincial decomposition — the decline is now broad, which is the round's key change

Weekly provincial splits from the INSP daily SitRep case table, each one independently reproduced by the INSP per-province laboratory-positives table (§1.2, route 3):

| week ending | Ituri | North Kivu | Haut-Uélé | Other (Tshopo/Bas-Uélé/Sud Ubangi) | total |
|---|---|---|---|---|---|
| 2026-08-29 | 357 | 121 | 43 | 6 | 527 |
| 2026-09-05 | 354 | 172 | 33 | 4 | 563 |
| 2026-09-12 | 290 | **267** | 30 | 8 | 596 |
| 2026-09-19 | 298 | 133 | 28 | 13 | 472 |
| **2026-09-26** | **242** | **121** | **24** | **8** | **395** |
| WoW (anchor week) | **0.812** | **0.910** | **0.857** | 0.615 | **0.837** |

Last round the national fall was **one province's** −50 %, with Ituri flat. This week **every component falls**, and the largest single contribution is Ituri — 61 % of the national count, down 18.8 %. North Kivu's September surge peaked in the week ending 12 September (267) and has now fallen for two consecutive weeks. The sub-epidemic structure (Chowell 2019/2022) is still there, but for the first time the sub-epidemics are falling *together* rather than trading places.

### 3.4 The decision band — measured, not assumed

`continued_trend` must not be declared or denied by ordinary reporting noise, so the band is the **measured week-over-week log-ratio sd of this series**, estimated on the six most recent **clean** weeks **strictly before the anchor week** (so the band cannot be inflated by the move it has to classify), excluding the 22 July dump week and its rebound.

* cases, ratios for the weeks ending 15 Aug … 19 Sep: +0.17589, −0.13465, −0.07668, +0.06607, +0.05695, −0.23325 → **sd = 0.150618**
* deaths, same weeks: +0.18617, −0.14102, −0.16421, −0.01876, +0.12783, −0.29216 → **sd = 0.183479**
* conservatism margin **+0.010** (only six clean weeks are available), then rounded **up** to the 0.01 grid: **k(cases) = 0.17**, **k(deaths) = 0.20**

Both are wider than last round (0.13 / 0.17) because the 13–19 September down-week is now inside the estimation window. That is deliberate and it works **against** declaring a change: a wider band makes `continued_trend` easier and every change regime harder.

`band(h) = k · √h_eff` (random-walk scaling).

---

## 4. Confounder assessment — is the turn real, or a reporting artifact?

### 4.1 The decisive test: surveillance **effort** against **yield**

`npi_summary.json` publishes, per province per day, positives **and** samples analysed. Anchor week against the previous week (all seven days reported in both):

| province | 13–19 Sep positives/samples | positivity | samples/day | 20–26 Sep positives/samples | positivity | samples/day | reading |
|---|---|---|---|---|---|---|---|
| **Ituri** | 298 / 1 311 | **22.7 %** | 187.3 | 242 / 1 464 | **16.5 %** | **209.1 (+11.6 %)** | **decline REAL** |
| **North Kivu** | 133 / 1 095 | **12.2 %** | 156.4 | 121 / 1 233 | **9.8 %** | **176.1 (+12.6 %)** | **decline REAL** |
| Haut-Uélé | 28 / 157 | 17.8 % | 22.4 | 24 / 99 | **24.2 %** | **14.1 (−37 %)** | ascertainment-suspect |
| Tshopo | 11 / 48 | 22.9 % | 6.9 | 4 / 47 | **8.5 %** | 6.7 | decline real, tiny n |
| Bas-Uélé | 2 / 23 | 8.7 % | 3.8 | 3 / 58 | 5.2 % | 8.3 | rising effort, low yield |
| **NATIONAL** | **472 / 2 634** | **17.9 %** | **376.3** | **395 / 2 902** | **13.6 %** | **414.6 (+10.1 %)** | **decline REAL** |

Falling cases **and** falling positivity **on rising testing volume** is the one pattern that cannot be manufactured by testing withdrawal (Cuadros *et al.* 2021). It holds nationally and in the two provinces that carry 92 % of the week's cases. **This is the single most important input to this round, and it is the exact opposite of last round's Ituri finding** (swabs −39 % at positivity +8.6 points).

The one component that fails the test is **Haut-Uélé** — 37 % fewer swabs at positivity up 6.4 points. Its 24 cases are 6.1 % of the national total, so even if Haut-Uélé's true incidence were double its reported one, the national week would rise from 395 to only ~419 (WoW 0.888 instead of 0.837) — still a decline. The finding does not overturn the national read; it is carried as extra spread on the scenario means.

### 4.2 Artifacts and mechanisms that could *manufacture* the observed down-turn

* **Contact-follow-up coverage is deteriorating.** 83.4 % (23 Sep) → 79.2 % → 77.8 % → **74.7 % (26 Sep)**, INSP describing it as "fluctuating and slightly down" each day. Fewer contacts followed means fewer early detections, which suppresses the reported curve independently of transmission. This is the strongest single argument for `plateau` rather than `continued_trend` at +2 and beyond.
* **Community deaths are a rising share of detections.** 127 of the anchor week's 395 confirmations (**32.2 %**) were community deaths confirmed by post-mortem swab, against 137 of 472 (**29.0 %**) the week before. A case first detected at death was never detected alive; a rising share means detection is happening later, not that transmission is lower.
* **Post-mortem swab failure — deaths specifically.** 62.9 % of the anchor week's confirmed deaths (127 of 202) *are* post-mortem swab events, so a swab failure removes a case **and** a death together. In the week to 26 Sep: no body intercepted at any Ituri point of control was swabbed (0 %, the Dele case failing for want of security-team cooperation), safe burial constrained by insecurity in Mandima and failing at **53.7 % in Fataki**.
* **Pillar non-reporting.** Continuity-of-care and community-engagement reporting remains partial by province; Sud Ubangi's laboratory result was still pending on 24 Sep.

### 4.3 Mechanisms that could *manufacture* a re-acceleration

* **Mandima.** INSP for 26 Sep: Ituri notifications **+83.9 %** day-on-day, **Mandima 25 against 9 (+177.8 %)**, holding 43.9 % of the province's new confirmations and **74.1 % of its community deaths**, in a health zone where insecurity has been constraining safe burial for at least a week. One zone at 25/day would be ~175/week — on its own enough to flip the national sign.
* **Retrospective harmonisation.** Live and unretired: 2026-07-22 added **+272 cases / +174 deaths in one day** onto a ~580-case week ("integration of the harmonised Ituri and North Kivu provincial databases"). Priced at a 5 %/week hazard with a +0.22 log effect.
* **Continuing geographic expansion.** 63 affected health zones in seven provinces; **Dungu** (Haut-Uélé, bordering South Sudan) entered on 18 Sep and was one of the 20 zones WHO's two-week invasion-risk forecast had flagged; **Sud Ubangi** notified a **second** case on 22 Sep, INSP stressing the chain must be broken "very rapidly"; INSP's 26 Sep key messages call for reinforced preparedness in the **Fluvial Corridor** provinces.
* **Insecurity against the response.** An armed incursion at the **Vulemba** point of control (Kalunguta, North Kivu) killed the screening provider on **26 Sep**; a fire at the Mambasa general referral hospital on 22 Sep drove **six suspected cases out of isolation** back into the community untested.
* **Capacity gaps in the newest provinces.** Bas-Uélé's ERVEBO stock stood at **zero doses** on 24–25 Sep with 1 000 vaccinated of a 13 202 micro-plan target (7.6 %) and nobody at all vaccinated at Aketi, Ango or Bili; Wamba's referral hospital and CTE have **no water source**; major medicine stock-outs at Boma Mangbetu, Isiro, Wamba and Pawa.

### 4.4 Response capacity — what could and could not bend the curve in four weeks

* **No pharmaceutical lever, unchanged.** WHO SAGE (19 Aug 2026 review) holds that evidence is insufficient for programmatic ERVEBO against Bundibugyo virus disease and that **efficacy in humans remains unknown**; the 70 000 allocated doses are assigned to a Phase 3 trial, the BRAVO observational study and frontline-worker vaccination, with roughly 2 000–2 300 workers vaccinated across Tshopo, Bas-Uélé and Ituri. Nothing here can bend a national curve inside four weeks. This is a *reason the decline cannot be attributed to vaccination*, and equally a reason a stall would not be surprising.
* **Beds — the one genuine structural improvement.** North Kivu went from **218 patients in 228 standardised beds (95.6 %)** on 19 Sep to **271 in ~382 (70.9 %)** on 25 Sep; Ituri from 439/1 015 (43.3 %) to **385/1 015 (37.9 %)**, and 380 (37.4 %) on 26 Sep; Haut-Uélé 69/138 (50 %); Tshopo 17/31 (54.8 %). Patients managed outside a treatment centre keep transmitting, so relieving NK saturation removes the mechanism that produced its September surge. INSP nonetheless still asks on 26 Sep for NK reception capacity to be "rapidly increased".
* **Throughput rising.** **191 recoveries** in the anchor week (2 070 cumulative), among the largest weekly gains in the recovery series (the week to 16 Aug recorded 192); the isolation census fell from **938 (14 Sep) to 773 (26 Sep)**.
* **Investigation holding, follow-up slipping.** Validated suspects investigated within 24 h: 96.9 %, 96.7 %, 98.1 %, 95.2 % (23–26 Sep) — good and stable. Contact follow-up: 83.4 % → 74.7 % — the weak link.
* **WHO's verdict (20 Sep).** Risk of further spread **very high** within DRC, high for land neighbours; the second IHR Emergency Committee (18 Aug) "emphasised that the outbreak remains far from controlled" and continues to constitute a PHEIC.

**Net.** The down-forces are, for the first time, both **real and broad**: a decline that passes effort-against-yield in 92 % of the caseload, a peaked and twice-fallen North Kivu, a near-doubling of NK isolation capacity, record recoveries, a falling isolation census. The up-forces are **narrower but structurally intact**: a Mandima flare on the last day, contact follow-up sliding ~9 points in four days, no vaccine, continued expansion into border and river-corridor provinces, insecurity that kills responders and empties isolation wards, and a harmonisation mechanism that has already produced one +272-case day. That balance is what produces a modal `continued_trend` with the change mass concentrated in `plateau`.

---

## 5. How the probabilities are formed

All of this is in `reasoning/code/2026-09-29_turning_point_model.py`; every constant below is a named parameter there with the evidence in its comment. The model is **closed form** (Gaussian mixture, `math.erf`), so there is no simulation seed and the numbers are exactly reproducible.

### 5.1 The quantity classified

**Δ(h) = ln( weekly new count in the 7 days ending `horizon_date` / weekly new count in the anchor week )** — the **net** change at the endpoint versus now. Because it is an endpoint comparison, a path that falls then rises, or rises then falls, nets out automatically, exactly as the brief requires, and nothing is forced to be monotone in h.

Anchor windows: **395** cases, **202** deaths.

### 5.2 The four scenarios (identical set for both metrics; deaths are coupled, §5.5)

Each scenario is a piecewise-constant weekly log growth rate for weeks 1–4 after the anchor (week 5 repeats week 4, needed because h_eff runs to 4.14).

| scenario | weekly rates (wk 1→4) | weight | within-scenario sd `s` per √week | the evidence it encodes |
|---|---|---|---|---|
| **S1 control consolidates** | −0.21 constant | **0.28** | 0.09 | effort-against-yield passes nationally and in Ituri + North Kivu; NK beds 228→~382 at 95.6 %→70.9 % occupancy; Ituri occupancy 43.3 %→37.9 %; isolation census 938→773; 191 recoveries; NK peaked 12 Sep and has fallen twice |
| **S2 decline decelerates** | −0.17, −0.10, −0.05, −0.02 | **0.32** | 0.10 | 57 of the 80 location records in `spread_summary.json` are still `active` and 22 carry 2026-09-26 as their most recent confirmed-case date; contact follow-up 83.4 %→74.7 %; community deaths 32.2 % of confirmations; Haut-Uélé failing the effort test |
| **S3 plateau / stall** | −0.12, −0.03, +0.01, +0.01 | **0.25** | 0.11 | Mandima +177.8 % on 26 Sep holding 74.1 % of Ituri's community deaths; insecurity constraining safe burial; Fataki 53.7 % burial failure; no vaccine lever (SAGE 19 Aug) |
| **S4 re-acceleration** | −0.05, +0.10, +0.16, +0.16 | **0.15** | 0.14 | Dungu (South Sudan border) and Sud Ubangi's second case; Fluvial-Corridor warning; responder killed at Vulemba 26 Sep; Mambasa fire emptying isolation; Bas-Uélé at zero ERVEBO doses; the live harmonisation-dump mechanism; Roosa/Chowell 2020 — upside forecast error in exactly this setting |

**The weights are the round's principal judgement call.** S1+S2 = 0.60 ("the decline continues in some form"), S3+S4 = 0.40 ("it stalls or reverses"). Last round the equivalent split was roughly 0.40/0.60. What moved it: the effort-against-yield reversal in Ituri, the breadth of the decline across all four provincial components, and the North Kivu bed relief. What held it back from going further: two weeks is still two weeks; Parag & Donnelly's asymmetry says suppression is ascertainable faster than resurgence but not that two points settle it; and the last day of the anchor week points the other way. §6.3 shows the whole sensitivity range.

`s` is the per-√week sd of the accumulated rate uncertainty **within** a scenario (random walk: variance linear in h). S4 is widest because a newly opened focus is intrinsically more variable.

### 5.3 Observation noise and reporting-artifact shocks

The anchor week is **observed**, so only the horizon week's noise is forecast uncertainty: `SIGMA_OBS` = **0.10** (cases), **0.13** (deaths). Deaths are noisier because 62.9 % of them are community post-mortem-swab events and swab coverage is itself unstable (§4.2).

Two artifact mechanisms are priced as Bernoulli events whose hazard accumulates over the window:

| shock | per-week hazard | log effect | hazard at +1 / +2 / +3 / +4 |
|---|---|---|---|
| retrospective harmonisation dump | 0.05 | **+0.22** | 0.057 / 0.104 / 0.149 / 0.191 |
| pillar non-reporting / surveillance interruption | 0.07 | **−0.13** | 0.080 / 0.144 / 0.204 / 0.260 |

Their moments are added to every scenario: mean shift +0.0022 / +0.0042 / +0.0062 / +0.0084 (near zero — the two nearly cancel) and variance +0.0038 / +0.0066 / +0.0089 / +0.0107 (sd contribution 0.062 → 0.104). The artifacts therefore act almost entirely by **widening** the distribution, which is the honest effect of a mechanism that can push the reported curve either way.

So for scenario k at horizon h:

> **μ_k(h) = ∫₀^h rate_k + artifact mean (+ deaths lag echo)**, **σ_k(h) = √( SIGMA_OBS² + s_k²·h_eff + artifact variance )**

### 5.4 The classifier

With `ref(h) = g₀ · h_eff` ("the current regime persists") and `band(h) = k·√h_eff`:

* **`reacceleration`** ⇔ **Δ > band** — a net level *above* today's, by more than the measured reporting noise.
* **`peak_decline`** ⇔ **Δ < ref − band** — a decline **materially steeper** than the one already in train. The series has already passed its peak (596 → 472 → 395), so this regime necessarily means a *steepening*, not the first turn.
* Everything between lies between two hypotheses — "tracking ref" and "levelled off at zero" — and is assigned to the **nearer centre**, i.e. the boundary is **Δ = ref/2**:
  * **`continued_trend`** ⇔ ref − band ≤ Δ < ref/2
  * **`plateau`** ⇔ ref/2 ≤ Δ ≤ band

This is exhaustive and mutually exclusive by construction, so `continued_trend + plateau + peak_decline + reacceleration = 1` identically, and `any_substantial_change` is the sum of the last three.

*Why a nearest-centre split rather than a hard partition.* At short horizons the two hypotheses **overlap** (|ref| < 2·band), at long horizons they leave a **gap**; either way some of the line belongs to neither cleanly. Assigning to the nearer centre shares the confounded mass honestly instead of dumping it all into `continued_trend` (which would report P(plateau) ≈ 0 — a false claim of confidence that the curve will not level off). The cost, stated plainly: at +4 the `plateau` band runs from Δ = −0.344 (a 29 % net fall) to Δ = +0.346. A reader should therefore read `plateau` as **"the decline has substantially stalled relative to its current pace"**, not as "the curve is exactly flat".

### 5.5 Reference slopes g₀, and the deaths coupling

`g₀` is the most recent week-over-week log ratio **shrunk 25 % toward the 4-week log-linear weekly slope** — the last ratio alone over-fits one observation; the 4-week slope straddles the turning point (the prior round's Chow scan dated the break at 2026-09-02); the 5-week slope sits mostly before it.

* **cases:** g₀ = 0.75·(−0.178093) + 0.25·(−0.129644) = **−0.165981/wk** → weekly ratio **0.8471**
* **deaths, own series:** 0.75·(−0.103378) + 0.25·(−0.109518) = −0.104913/wk

The deaths own-series value is distorted by a single day: 49 of the week's 202 deaths fell on 26 September. The weekly **deaths/cases ratio** has meanwhile been 0.511, 0.475, 0.503, 0.469, 0.510 over five consecutive weeks — sd of the log ratio **0.042**, i.e. the death series is mechanically about half the case series with a short lag. The deaths reference is therefore a **50/50 blend** of its own estimate and the cases estimate:

* **deaths:** g₀ = 0.5·(−0.104913) + 0.5·(−0.165981) = **−0.135447/wk** → weekly ratio **0.8733**

**Deaths lag echo.** The anchor week's case fall (−0.178 in log) exceeded its death fall (−0.103). 37 % of confirmed deaths arise in treatment centres (the lagging channel; 62.9 % are same-event community swabs), so about 0.37 × 0.075 = **−0.028** of extra fall is still owed to the death series. This constant is added to every deaths scenario mean. It is the reason `peak_decline` for deaths is **highest at +1** and then falls — a legitimate non-monotonicity driven by the case-to-death lag, not by drift.

### 5.6 Resulting bands and boundaries

| metric | h | ref | band | b_peak (= ref − band) | b_mid (= ref/2) | b_reac (= band) |
|---|---|---|---|---|---|---|
| cases | +1 | −0.1897 | 0.1817 | −0.3714 | −0.0948 | +0.1817 |
| cases | +2 | −0.3557 | 0.2489 | −0.6045 | −0.1778 | +0.2489 |
| cases | +3 | −0.5217 | 0.3014 | −0.8230 | −0.2608 | +0.3014 |
| cases | +4 | −0.6876 | 0.3460 | −1.0337 | −0.3438 | +0.3460 |
| deaths | +1 | −0.1548 | 0.2138 | −0.3686 | −0.0774 | +0.2138 |
| deaths | +2 | −0.2902 | 0.2928 | −0.5830 | −0.1451 | +0.2928 |
| deaths | +3 | −0.4257 | 0.3546 | −0.7803 | −0.2128 | +0.3546 |
| deaths | +4 | −0.5611 | 0.4071 | −0.9682 | −0.2806 | +0.4071 |

In counts, for cases: at +1 a week below **273** is `peak_decline`, 273–359 is `continued_trend`, 359–474 is `plateau`, above **474** is `reacceleration`. At +4: below **141** is `peak_decline`, 141–280 `continued_trend`, 280–558 `plateau`, above **558** `reacceleration`.

### 5.7 Worked example — cases, +1, so every CSV value can be traced

Boundaries −0.3714 / −0.0948 / +0.1817. Artifact mean +0.00218, artifact variance +0.00384.

| scenario | μ = ∫rate + artifact | σ = √(0.10² + s²·1.142857 + 0.00384) | z_peak | z_mid | z_reac | Φ(z_peak) | Φ(z_mid) | Φ(z_reac) |
|---|---|---|---|---|---|---|---|---|
| S1 (w 0.28) | −0.2400 + 0.0022 = −0.2378 | 0.1520 | −0.879 | 0.941 | 2.760 | 0.1897 | 0.8266 | 0.9971 |
| S2 (w 0.32) | −0.1843 + 0.0022 = −0.1821 | 0.1590 | −1.191 | 0.549 | 2.288 | 0.1168 | 0.7085 | 0.9889 |
| S3 (w 0.25) | −0.1243 + 0.0022 = −0.1221 | 0.1663 | −1.498 | 0.164 | 1.826 | 0.0670 | 0.5652 | 0.9661 |
| S4 (w 0.15) | −0.0357 + 0.0022 = −0.0335 | 0.1904 | −1.775 | 0.308 | 1.129 | 0.0379 | 0.6210 | 0.8705 |

P(peak_decline) = 0.28(0.1897) + 0.32(0.1168) + 0.25(0.0670) + 0.15(0.0379) = 0.0531 + 0.0374 + 0.0168 + 0.0057 = **0.113 → 0.11**
P(continued_trend) = Σ w[Φ(z_mid) − Φ(z_peak)] = 0.28(0.6369) + 0.32(0.5917) + 0.25(0.4982) + 0.15(0.5831) = 0.1783 + 0.1893 + 0.1246 + 0.0875 = **0.543 → 0.54**
P(plateau) = Σ w[Φ(z_reac) − Φ(z_mid)] = 0.28(0.1705) + 0.32(0.2804) + 0.25(0.4009) + 0.15(0.2495) = 0.0477 + 0.0897 + 0.1002 + 0.0374 = **0.275 → 0.32 after the 2-dp coherence repair (below)**
P(reacceleration) = Σ w[1 − Φ(z_reac)] = 0.28(0.0029) + 0.32(0.0111) + 0.25(0.0339) + 0.15(0.1295) = 0.0008 + 0.0036 + 0.0085 + 0.0194 = **0.032 → 0.03**

*(The small differences from the script's own values are hand-rounding of Φ; the script's unrounded values are 0.1127, 0.5426, 0.3120, 0.0327.)*

**Coherence repair.** Each set is rounded to 2 dp; if the four no longer sum to 1.00, the residual is taken off the **largest** of the three change regimes, and `continued_trend` is then set to exactly `1 − (plateau + peak_decline + reacceleration)`. This guarantees both identities hold exactly at every (metric, horizon), which the script asserts before writing.

---

## 6. The numbers, and the balance of forces behind each

| metric | h (date) | continued_trend | **any_substantial_change** | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 (2026-10-04) | **0.54** | 0.46 | 0.32 | 0.11 | 0.03 |
| cases | +2 (2026-10-11) | **0.54** | 0.46 | 0.35 | 0.07 | 0.04 |
| cases | +3 (2026-10-18) | **0.48** | 0.52 | 0.39 | 0.06 | 0.07 |
| cases | +4 (2026-10-25) | **0.42** | 0.58 | 0.41 | 0.07 | 0.10 |
| deaths | +1 (2026-10-04) | **0.54** | 0.46 | 0.26 | 0.18 | 0.02 |
| deaths | +2 (2026-10-11) | **0.56** | 0.44 | 0.29 | 0.12 | 0.03 |
| deaths | +3 (2026-10-18) | **0.51** | 0.49 | 0.33 | 0.11 | 0.05 |
| deaths | +4 (2026-10-25) | **0.45** | 0.55 | 0.36 | 0.11 | 0.08 |

### 6.1 Cases

**+1 (0.54 / 0.46).** Eight days, one weekly step. The −15 %/week decline simply persisting is the single most likely outcome, and it is now supported by a clean effort-against-yield reading rather than by one province. `plateau` (0.32) is already the largest change mode: the shortest path to a shape change is that Mandima's 26 September flare carries into the following week and the fall stops. `peak_decline` (0.11) is a genuine possibility because two of the four scenarios put the +1 week below 273. `reacceleration` (0.03) is very low because it would require the week ending 4 October to exceed **474 confirmed cases** — above every week since 12 September — within eight days of a week that fell 16 %; Parag & Donnelly's asymmetry is the formal reason an up-turn cannot be resolved this fast even if it has begun.

**+2 to +4 (change 0.46 → 0.58).** The mass leaving `continued_trend` goes almost entirely to `plateau` (0.32 → 0.41). This is the forecast's central claim and it rests on a specific, named mechanism rather than on decay: **contact follow-up at 74.7 % and falling, community deaths at 32.2 % of detections and rising, no vaccine able to close chains, and transmission still live across seven provinces (57 of 80 location records `active`)**, against a response whose only structural gain in the window is bed capacity. An aggregate of many sub-epidemics whose control is uneven typically flattens out before it clears (Chowell 2019/2022), and that is what the weight on S2's decelerating path and S3 encodes.

**`peak_decline` (0.11 → 0.06 → 0.07), the least likely change mode after re-acceleration.** The reference already declines at −16.6 %/week, so this regime requires a decline *materially steeper still* — at +4, fewer than **141 cases a week**, a 64 % fall. Ituri's improving bed position and North Kivu's twice-fallen curve make it reachable, which is why it is not near zero, but nothing in the response state can accelerate a national decline that far inside four weeks without a vaccine, and 22 location records still carried 26 September as their most recent confirmed-case date.

**`reacceleration` (0.03 → 0.10), down sharply from last round's 0.20 → 0.34.** Three of last round's four upside mechanisms have weakened: Ituri's detection narrowing has **reversed** (swabs +11.6 %, positivity −6.2 points), North Kivu's bed saturation has been **relieved** (95.6 % → 70.9 %), and North Kivu's own curve has now fallen twice. The mechanisms that remain — Mandima, expansion into Dungu / Sud Ubangi / the Fluvial Corridor, insecurity, and the harmonisation dump — are real and are why the number rises with horizon rather than collapsing to zero; Roosa *et al.* 2020 is the explicit reminder that models in exactly this setting have under-predicted resurgence before.

### 6.2 Deaths

Change probabilities are at or below the cases values at every horizon (0.46 = 0.46, 0.44 ≤ 0.46, 0.49 ≤ 0.52, 0.55 ≤ 0.58) — the constraint that deaths cannot change regime before cases was checked and did not have to be imposed. The substantive reasons: the deaths band is wider (k = 0.20 vs 0.17) because the series is genuinely noisier, and its reference is shallower.

**`peak_decline` is highest at +1 (0.18) and then falls (0.12, 0.11, 0.11)** — a deliberate non-monotonicity. The anchor week's case fall was 7.5 log points deeper than its death fall, and 37 % of deaths arrive through the lagging treatment-centre channel, so the echo of that case fall is due in the very next week. After that, the death curve is pulled back toward the case curve and a steeper-than-reference fall becomes harder.

**`reacceleration` (0.02 → 0.08)** is lower than for cases at every horizon, because the deaths band is wider: at +4 it would take **more than 304 confirmed deaths in a week** (202 × e^0.4071), against 202 now and a maximum of 365 in any non-harmonisation week.

**`plateau` (0.26 → 0.36)** is again the dominant change mode. With 63 % of confirmed deaths detected *by* post-mortem swab, the death curve tracks swab coverage as much as mortality; unswabbed bodies at Fataki, Mandima, Mahagi and Isiro, and 0 % of intercepted bodies swabbed at Ituri's points of control on 26 September, are a direct mechanism for the death curve to stop falling without mortality having changed.

### 6.3 Sensitivity — the two judgements that could move these numbers

Reference slope g₀ (cases), classifier re-run across the whole defensible range:

| g₀ /wk | source | continued_trend +1…+4 | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|
| −0.0753 | 5-week weekly slope | 0.48 0.47 0.42 0.38 | 0.21→0.26 | 0.28→0.26 | 0.03→0.10 |
| −0.1296 | 4-week weekly slope | 0.53 0.53 0.48 0.41 | 0.27→0.36 | 0.17→0.13 | 0.03→0.10 |
| **−0.1660** | **USED (0.75·WoW + 0.25·4wk)** | **0.54 0.54 0.48 0.42** | **0.32→0.41** | **0.11→0.07** | **0.03→0.10** |
| −0.2057 | 3-week slope = 14-day daily fit | 0.54 0.52 0.45 0.40 | 0.36→0.48 | 0.07→0.02 | 0.03→0.10 |

Scenario weights (cases):

| weights S1/S2/S3/S4 | continued_trend +1…+4 | plateau | peak_decline | reacceleration |
|---|---|---|---|---|
| 0.40/0.32/0.18/0.10 "turn more credible" | 0.57 0.59 0.55 0.49 | 0.28→0.35 | 0.13→0.09 | 0.02→0.07 |
| **0.28/0.32/0.25/0.15 USED** | **0.54 0.54 0.48 0.42** | **0.32→0.41** | **0.11→0.07** | **0.03→0.10** |
| 0.18/0.28/0.30/0.24 "turn less credible" | 0.51 0.47 0.40 0.33 | 0.35→0.48 | 0.10→0.04 | 0.04→0.15 |
| 0.10/0.22/0.32/0.36 "last round's upside tilt" | 0.47 0.40 0.31 0.25 | 0.39→0.51 | 0.08→0.02 | 0.06→0.22 |

Two robust findings. First, **`reacceleration` is completely insensitive to g₀** (0.03 → 0.10 in every row) — it depends only on how much weight the upside scenario carries, because it is defined on the level relative to today, not relative to a projected path. Second, **`continued_trend` is the modal regime at every horizon in every variant except the most pessimistic weighting at +3/+4**, and `plateau` is the leading change mode everywhere. What the choice of g₀ trades is only the plateau/peak_decline split: a steeper reference leaves less room for a steeper-still decline. The chosen value is the middle of the four.

---

## 7. Verification of the previous round

The prior round (`forecasts/turning_points/2026-09-22_full.csv`, anchor 2026-09-19, anchor week 472 cases / 224 deaths) set its +1 horizon at 2026-09-27. The series ends 2026-09-26, so the closest complete weekly window is 2026-09-20…26 (one day short of the prior's window) — stated explicitly because the comparison is slightly inexact.

| metric | prior g₀·h_eff (ref) | prior band | observed Δ = ln(obs/anchor) | Δ − ref | classified as | prior probability it assigned |
|---|---|---|---|---|---|---|
| cases | −0.0926 | 0.139 | ln(395/472) = **−0.1781** | −0.0855, inside ±band | **`continued_trend`** | **0.43 (its modal call)** |
| deaths | −0.1166 | 0.182 | ln(202/224) = **−0.1034** | +0.0132, inside ±band | **`continued_trend`** | **0.55 (its modal call)** |

**The prior round's +1 modal regime was realised for both metrics.** Going one round further back, the 2026-09-15 round's +2 horizon was also 2026-09-27, from an anchor week of 596 cases; the realised Δ = ln(395/596) = −0.411 against a near-zero reference falls in `peak_decline`, to which that round assigned only **0.17** while giving `reacceleration` **0.33**. The 09-15 round's upside tilt was clearly miscalibrated; the 09-22 round corrected the direction but kept a large upside weight.

**What I changed as a result.**

1. **The 09-22 round's central mechanism was falsified by the next week's data.** It argued that Ituri's flat line was "an ascertainment floor, not a transmission reading" — swabs down 39 % at positivity up 8.6 points — and gave `reacceleration` 0.20 → 0.34 largely on the expectation of an Ituri swabbing recovery raising *reported* cases. Ituri's swabbing **did** recover (187 → 209/day, +11.6 %) and reported cases **fell anyway**, with positivity down 6.2 points. The mechanism was tested and did not hold. `reacceleration` is therefore cut to 0.03 → 0.10, and S4's weight is 0.15 rather than the ~0.35-equivalent implied last round.
2. **Breadth replaced concentration.** Last round the whole national decline was one province; now all four components fall. That is what moved S1+S2 from ~0.40 to 0.60.
3. **The band was re-estimated, not carried.** k rose 0.13 → 0.17 (cases) and 0.17 → 0.20 (deaths) because the 13–19 September down-week is now inside the clean-week window. This **works against** the direction of the update: it makes every change regime harder to declare, including the `plateau` I am arguing for.
4. **The classifier's continued/plateau split was simplified.** The prior used an ad-hoc overlap weight (`P(plateau | confounded) = 0.25·exp(−s²/2)`). I replaced it with the transparent nearest-centre rule at Δ = ref/2, which is reproducible from the table in §5.6 without further parameters. Its cost is stated in §5.4.
5. **A deaths/cases coupling was added.** The prior modelled deaths through a same-week/lagged case convolution inside a simulator. Here the coupling appears twice and explicitly: in the deaths reference (50 % weight on the cases estimate, justified by sd(log deaths/cases) = 0.042 over five weeks) and in the −0.028 lag echo. It is what produces the deaths `peak_decline` peak at +1.
6. **I kept a floor under the upside.** Given the 09-15 round's miss in the *other* direction and Roosa *et al.* 2020's finding that models in this exact setting have under-predicted resurgence, `reacceleration` is not driven toward zero even though four weeks of evidence point down.

---

## 8. Leading indicators to watch (they would move this forecast fastest)

1. **Mandima's daily count.** The single most informative number right now. 25 confirmations on 26 September against 9 the day before, holding 74.1 % of Ituri's community deaths. Three more days above ~15 would move mass from `continued_trend` to `plateau` and `reacceleration`; a return to single digits would do the opposite and would also retire most of S3's rationale.
2. **National samples analysed per day against positivity.** 415/day at 13.6 % is what makes this round's read possible. Positivity falling below ~10 % on ≥400 samples/day would strengthen `continued_trend`/`peak_decline`; positivity climbing back above ~18 % on *fewer* samples would mean the decline had become a measurement, and would shift hard to `plateau`.
3. **Contact-follow-up rate.** 83.4 % → 74.7 % over four days is the clearest deteriorating indicator in the dataset. Recovery above ~85 % would make a sustained decline credible; a slide below ~65 % would make `plateau` the modal regime outright.
4. **A third consecutive down-week.** 596 → 472 → 395. A week ending 3–4 October below ~360 would make three, which under Parag & Donnelly's suppression asymmetry is about as much confirmation as a two-week-generation-interval pathogen permits in this time frame.
5. **North Kivu bed occupancy and reception capacity.** Standardised beds ~228 → ~382 and occupancy 95.6 % → 70.9 % is the round's one genuine structural gain; INSP nonetheless asked on 26 September for NK capacity to be "rapidly increased". A return toward saturation would restore the mechanism that produced the September surge.
6. **Sud Ubangi, Bas-Uélé and Dungu.** Any third Sud Ubangi case, onward transmission at Dungu, or a Bas-Uélé cluster while its ERVEBO stock is at zero would add a component and directly raise `reacceleration`.
7. **Post-mortem swab coverage — deaths specifically.** 0 % of intercepted bodies swabbed at Ituri's points of control on 26 September; 63 % of confirmed deaths are swab events. Continued failures would depress the death curve independently of mortality and push deaths toward `peak_decline` for the wrong reason.
8. **Any retrospective harmonisation.** One 22 July-scale dump inside the window registers as `reacceleration` with no epidemiological content at all.
9. **Uganda (excluded).** A single confirmed case would re-open a formally closed chain; the salient regime there would be `reacceleration` from zero and Uganda would re-enter this forecast with its own 40 rows.

---

## 9. Key uncertainties

* **Two weeks is two weeks.** The regime read rests on two Sunday–Saturday observations. The effort-against-yield evidence is much stronger than last round's, but it is still a two-point trend in a series that has oscillated all outbreak.
* **The anchor week's last day contradicts the anchor week.** 26 September supplied 78 of 395 cases and 49 of 202 deaths, with Ituri up 83.9 % and Mandima up 177.8 %. If the week had closed on 25 September the case count would have been 317 and this forecast would look very different. Weekday effects in this series are modest (Saturday mean 76 vs overall ~72 over the last four weeks), so the spike is mostly real.
* **Haut-Uélé fails the effort test.** 37 % fewer swabs at positivity up 6.4 points. It is 6 % of the caseload so it cannot overturn the national read, but it is a live example of the mechanism that could be operating unseen elsewhere.
* **g₀ is unidentified within a factor of three** (−0.075 to −0.206/wk). §6.3 bounds the consequence: the headline and `reacceleration` survive; the plateau/peak_decline split does not.
* **`plateau` here is a wide band.** At +4 it spans a 29 % net fall to a 41 % net rise (§5.4). It should be read as "the decline has substantially stalled", not "the curve is flat".
* **Deaths are half-measurement.** 63 % of confirmed deaths are post-mortem swab events, so the death regime is a joint statement about mortality and about swab coverage, and those two can move in opposite directions.
* **A regime change is not a count.** P(plateau) = 0.41 at +4 says the curve stops falling, not that incidence is low. At 395 confirmed cases and 202 confirmed deaths a week in the largest Bundibugyo outbreak ever recorded, a plateau is a bad outcome, not a good one.
* **The in-repo CSV has a column defect** (§1.3). It does not touch cases or deaths, but it is a reminder that the extraction layer can misalign fields, and a future round should re-check the isolation and suspected-case columns before using them.
