# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-09-29** (Tuesday) · **information cutoff 2026-09-29 00:00 UTC** ·
**`anchor_date` = 2026-09-26** · **anchor 8 067 confirmed cases / 3 901 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-09-29_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-09-29_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-09-29_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-09-29_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-09-29_full.csv` | 18 |

Code (all under `forecasts/all/scripts/`):
`diagnostics_2026-09-29.py` (evidence extraction and five data reconciliations; writes nothing),
`all_forecast_2026-09-29.py` (the model; numpy seed 20260929, 300 000 latent draws, 200 000
delay scenarios; writes the five CSVs),
`validate_2026-09-29.py` (self-check; **1 212 assertions, all pass**).

> **Headline: the decline continued, and this week the laboratory table corroborates it instead of
> undermining it.** Weekly confirmations ran **596 → 472 → 395** (85.14 → 67.43 → **56.43/day**),
> a further **−16.3 %**. Unlike last week, that fall came on **more** testing, not less: national
> sample throughput rose **376.3 → 414.4/day (+10.1 %)** while national positivity **fell
> 17.92 % → 13.58 %**. Fewer confirmations on more samples at lower positivity is a real decline;
> the positivity-adjusted rate (**−0.0456/day**) is *steeper* than the reported one
> (**−0.0254/day**). The two components also converged — Ituri 42.57 → 34.57/day, the extension
> 24.86 → 21.86/day — after being 0.085/day apart last week. Against that: **26 September was a
> single high day** (78 cases, Ituri 57 at 26.9 % positivity, INSP: "most marked in **Mandima**"),
> which alone drives the 7-day fit to **+0.0378** (s.e. 0.0491) while the 17- and 21-day fits sit at
> **−0.0275 ± 0.0103** and **−0.0258 ± 0.0071**. **Sud Ubangi notified a second, *living* confirmed
> case on 22 September**, i.e. onward transmission in a province bordering CAR and the Republic of
> the Congo. All five deliverables turn on those four facts.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of current-outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (runs to **2026-09-26**) | national cumulative confirmed cases/deaths — **the anchor** |
| `data/spread-summaries/spread_summary.json` (80 records; INSP sitreps n° 001–**135**, WHO external sitreps 17–**19**, Africa CDC briefs) | daily national *and* provincial confirmations, community-vs-intra-CTE death split, affected health zones, Dungu, Sud Ubangi's second case, Uganda's closed episode |
| `data/npi-summaries/npi_summary.json` (180 records) | daily provincial laboratory throughput and positivity; national daily sample totals; points of entry/control; laboratory network |
| `data/context-summaries/context_summary.json` (265 records) | contact follow-up and its unstable denominator, the alert cascade, POE completeness, pillar-reporting gaps, WHO's 13 September readiness recategorisation, the Vulemba attack, the Dele unswabbed body, the Mambasa fire |
| `data/pharma-summaries/pharma_summary.json` (110 records) | ERVEBO status (research protocol only), CTE openings, vaccine stockouts |
| `data/processed/uganda/*.csv`, `…metadata.json` | Uganda 20 cases / 2 deaths, dashboard 2026-07-28, last confirmed case 2026-06-21 |

**No current-outbreak figure in this run comes from the web or from memory.** Nothing was read
from `forecasts/<target>/2026-09-29*` (the independent single-target arm).

### 1.2 External sources — method, parameters and external checks only (all fetched/verified 2026-09-29)

| item | value | source |
|---|---|---|
| generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690); onset-to-death ≈ 8–9 d | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> |
| R from growth rate, R = 1/M(−r) → (1 + r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| BDBV reference CFR band among **confirmed** cases | **0.330 – 0.548** | MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72 (Bundibugyo 2007: 131 cases, 56 lab-confirmed, CFR 40 % among confirmed); Kratz et al., *PLOS ONE* 2015;10:e0129333 (Isiro 2012: 62 cases, 36 lab-confirmed, CFR 33 % among confirmed, 34/62 = 54.8 % of all clinical cases) |
| BDBV 2007 transmissibility / lethality | Rt **1.55** (95 % CrI 1.02–2.36) pre-intervention, **0.50** (0.17–1.15) post; CFR 31.4 % → 25.1 %; **≈15 % of cases missed** (2.7–31.7 %) | de Padua & Akhmetzhanov, *Emerg Infect Dis* 2026;**32(10)**, doi 10.3201/eid3210.261175 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> |
| test-positivity ascertainment correction (adjusted ∝ reported × √(p/p_ref)) | — | Russell et al., *BMC Medicine* 2020;18:332, doi 10.1186/s12916-020-01790-9 |
| right-truncation / occurred-but-not-yet-reported nowcasting; delay distributions are **non-stationary** | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002 |
| recent-increment baseline is the best point forecast for cases (ensemble w ≈ 0.8–0.9 cases, 0.5–0.6 deaths); 21 d the longest routine horizon | — | medRxiv 2026, doi 10.64898/2026.07.28.26359159 (rolling-origin evaluation on this outbreak's own daily surveillance data) |
| importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |
| **EXTERNAL CHECK on §3.4 (new this run)** | data cutoff **2026-09-16**, page updated 2026-09-21: cumulative **infections 12 473** (90 % 10 106–20 113) against **7 475 laboratory-confirmed** → central reported share **0.599**; stated underreporting factor **1.4–2.7×**; latest R **1.03** (90 % 0.92–1.34) | epiforecasts, *Estimating the current size of the 2026 DRC Bundibugyo virus outbreak* — <https://epiforecasts.io/BVDOutbreakSize/stable/> |
| **EXTERNAL CHECK on §3.3 (new this run)** | stochastic SEIRD ensemble, data cutoff **2026-06-22**, **12-week** horizon: **South Sudan 69.3 %**, **Rwanda 8.6 %**, **Burundi 2.0 %**; central trajectory "around **8 210** confirmed cases by September 2026" | Chamla et al., *Lancet Infect Dis* 2026, doi 10.1016/S1473-3099(26)00320-8, PMID 42349475; press summary <https://www.eurekalert.org/news-releases/1133585> |

Nothing operational, laboratory-procedural or clinical was sought, opened or used; only
population-level epidemiological quantities, forecasting methods and public response summaries.

### 1.3 Data-quality reconciliations performed before anything was forecast

All five are executed in `diagnostics_2026-09-29.py` and re-executed as assertions in
`validate_2026-09-29.py`.

1. **The sitrep chain reproduces the CSV daily deltas exactly on all 29 checked days
   2026-08-29 … 09-26 — 0 mismatches.** The new week (INSP n° 129–135) is
   **61, 40, 47, 70, 56, 43, 78 = 395**.
2. **The death route split reconciles on all 26 days it was published.** The new week:
   22+11, 14+13, 13+7, 11+9, 23+11, 10+9, 34+15 = **127 community post-mortem swab + 75 intra-CTE
   = 202**, matching the cumulative movement exactly.
3. **Provincial dailies sum to the national daily on every one of the 29 days — 0 mismatches.**
   Provincial cumulative at the anchor: Ituri 6 155 + North Kivu 1 523 + Haut-Uélé 331 +
   Tshopo 43 + Bas-Uélé 10 + South Kivu 3 + Sud Ubangi 2 = **8 067** = the anchor, and
   6 155/8 067 = **76.30 %**, exactly the 76.3 % INSP n° 135 publishes for Ituri's share.
4. **Reported provincial confirmations are identical to the same day's laboratory positives** on
   136 of 138 province-days with both tables (the two exceptions are the 1-case Tshopo day of
   2026-09-01 and the Sud Ubangi case of 2026-09-22, whose single sample went to INRB). So
   **reported cases = samples analysed × positivity, by construction** — which is why §2.3 is the
   central mechanism, not a side observation.
5. **The national laboratory totals printed in the sitrep text match the provincial table**
   (09-22 328/47, 09-23 453/70, 09-24 446/56, 09-25 474/43, 09-26 422/78) and the positives equal
   the day's new confirmed cases.

**Anchor choice, stated explicitly.** The processed CSV has caught up and now runs to the anchor
day itself: **2026-09-26 = 8 067 / 3 901**, corroborated verbatim by INSP situation report n° 135
(reporting day 26 September, published 27 September). Unlike the 2026-09-22 run, no external
extension of the series was needed. The anchor is a Saturday; `current_week_ending` is Sunday
2026-09-27, so **6 of the 7 days of the cohort week (21–27 September) are in hand** — the same
truncation geometry as the last four runs, so §3.5 is directly comparable.

**One documented gap-fill, for the fits only.** The CSV's deaths cell for **2026-09-16** is blank.
INSP n° 125 gives 3 605 for that day; it reconciles exactly with the published route split
(18 + 10 = 28 = 3 605 − 3 577) and with the next day (3 639 − 3 605 = 34 = 16 + 18). It is filled
**only** so that the log-linear windows are contiguous; it does not touch the anchor.

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-09-29** | pipeline runtime contract (current UTC date) |
| information cutoff | **2026-09-29 00:00 UTC** | pipeline runtime contract |
| forecast country | **DRC only** | the task forecasts DRC; other countries enter only through §3.3 |
| `anchor_date` | **2026-09-26** | latest date on or before the cutoff on which the DRC series reports either metric |
| anchor | **8 067 cases / 3 901 deaths** (crude CFR **48.36 %**) | quadruple-verified in §1.3 |
| horizons | `+1` **2026-10-04** (8 d), `+2` **2026-10-11** (15), `+3` **2026-10-18** (22), `+4` **2026-10-25** (29) | the first four Sundays strictly after `forecast_date`; `days_from_anchor` recomputed from the dates in the validator |
| `current_week_ending` | **2026-09-27** | the latest Sunday on or before `forecast_date`; `horizon_week_ending` = 09-27 + 7k = `horizon_date` at every +k (asserted) |
| neighbour set (9) | **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** | DRC's land-border neighbours. Uganda is a neighbour (its own outbreak was declared over on 2026-07-28, last confirmed case 2026-06-21). **Kenya is excluded**: it shares no land border with DRC, and in earlier runs it was carried in error. France and Germany had only isolated imported/medevac cases and no border. |

### 2.1 Current growth — the read all five deliverables lean on

Weekly reported confirmed counts (week ending Sunday), with the eight documented
retrospective/batch components removed. No new harmonisation event is documented in the
20–26 September week.

| w/e | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | 09-20 | **09-27\*** |
|---|---|---|---|---|---|---|---|
| days in window | 7 | 7 | 7 | 7 | 7 | 7 | **6** |
| organic new cases | 639 | 561 | 516 | 586 | 572 | 475 | **334** |
| organic cases/day | 91.29 | 80.14 | 73.71 | 83.71 | 81.71 | 67.86 | **55.67** |
| organic new deaths | 367 | 302 | 270 | 276 | 284 | 222 | **169** |
| organic deaths/day | 52.43 | 43.14 | 38.57 | 39.43 | 40.57 | 31.71 | **28.17** |

\* The final calendar week holds only 6 of 7 days, so its **level** is not comparable even though
its rate is. The model therefore anchors on the **complete rolling week 20–26 September**:

| rolling 7 days | cases | /day | deaths | /day | marginal CFR |
|---|---|---|---|---|---|
| 06–12 Sep | 596 | 85.14 | 300 | 42.86 | 0.5034 |
| 13–19 Sep | 472 | 67.43 | 224 | 32.00 | 0.4746 |
| **20–26 Sep** | **395** | **56.43** | **202** | **28.86** | **0.5114** |

Week on week: cases **×0.8369 → r = −0.02544/day** (×0.8369/week, **Rt 0.657**, halving 27.2 d);
deaths **×0.9018 → r = −0.01477/day** (**Rt 0.790**, halving 46.9 d).

Log-linear least squares on log organic daily incidence, ending 2026-09-26; Rt from R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | ×/week | Rt |
|---|---|---|---|---|---|---|---|---|
| 7 d | **+0.0378** | 0.0491 | ×1.303 | 1.69 | +0.0362 | 0.0714 | ×1.288 | 1.66 |
| 10 d | −0.0109 | 0.0264 | ×0.926 | 0.84 | −0.0074 | 0.0370 | ×0.949 | 0.89 |
| 12 d | −0.0135 | 0.0183 | ×0.910 | 0.81 | −0.0087 | 0.0253 | ×0.941 | 0.87 |
| 14 d | −0.0174 | 0.0146 | ×0.885 | 0.76 | −0.0162 | 0.0185 | ×0.892 | 0.77 |
| **17 d** | **−0.0275** | **0.0103** | ×0.825 | 0.63 | −0.0277 | 0.0129 | ×0.824 | 0.63 |
| **21 d** | **−0.0258** | **0.0071** | ×0.835 | 0.65 | **−0.0295** | 0.0085 | ×0.813 | 0.61 |
| 28 d | −0.0165 | 0.0048 | ×0.891 | 0.77 | −0.0167 | 0.0060 | ×0.890 | 0.76 |
| 35 d | −0.0095 | 0.0035 | ×0.935 | 0.86 | −0.0112 | 0.0041 | ×0.924 | 0.84 |
| 42 d | −0.0080 | 0.0026 | ×0.946 | 0.88 | −0.0117 | 0.0029 | ×0.921 | 0.83 |

**The tension of this run in one line: the 7-day fit is +0.0378 and the 21-day fit is −0.0258.**
The 7-day fit rests on seven values that ran 61, 40, 47, 70, 56, 43, **78**; its s.e. of 0.0491 makes
it 0.77 standard errors from zero, i.e. uninformative. The 17- and 21-day fits are the tightest in
the table (2.7 and 3.6 s.e. below zero) and agree with the week-on-week ratio. The 28–42-day fits
are shallower because they still contain the late-August plateau; they set the damping target.

Day-of-week effects over the last 42 days are mild (Mon 0.99, Tue 0.93, Wed 1.11, Thu 1.01,
Fri 1.03, Sat 1.02, Sun 0.91 of the overall mean), so 26 September being a Saturday explains almost
none of its 78.

**Counterweight, and it is authoritative.** WHO external situation report **19** (data as of
2026-09-20) records **1 633 confirmed cases in 31 Aug – 20 Sep, −5.0 %** on the preceding 21 days,
with Ituri **−25.8 %**, Haut-Uélé **−18.3 %**, but **Nord-Kivu +72.7 %** and Tshopo 10 → 20;
49 of 63 affected health zones (77.8 %) reported at least one case in that window. WHO assesses
the risk of further spread as **very high within the country and high for neighbouring countries
sharing land borders, low elsewhere**. That block comparison ends on 20 September and therefore
contains only one day of the new week — it is a conservative bound on the decline, not evidence
against it.

### 2.2 Composition — the two components converged

INSP daily provincial confirmations, complete 7-day windows:

| component | 06–12 Sep | 13–19 Sep | **20–26 Sep** | r 7 d | r 14 d | ×/week (7 d) | Rt (7 d) |
|---|---|---|---|---|---|---|---|
| **Ituri** | 41.29 | 42.57 | **34.57** | **−0.0297** | −0.0127 | ×0.812 | 0.61 |
| **North Kivu** | 38.43 | 19.00 | **17.29** | **−0.0135** | −0.0571 | ×0.910 | 0.81 |
| Haut-Uélé | 4.29 | 4.00 | 3.43 | −0.0220 | −0.0159 | ×0.857 | 0.70 |
| Tshopo | 0.86 | 1.57 | **0.57** | −0.1445 | −0.0290 | ×0.364 | 0.01 |
| Bas-Uélé | 0.14 | 0.29 | **0.43** | **+0.0579** | +0.0785 | ×1.500 | 2.15 |
| Sud Ubangi | 0.14 | 0.00 | **0.14** | — | — | — | — |
| **extension** (all but Ituri) | 43.86 | 24.86 | **21.86** | **−0.0184** | −0.0497 | ×0.879 | 0.78 |
| **national** | 85.14 | 67.43 | **56.43** | **−0.0254** | −0.0270 | ×0.837 | 0.66 |

Incidence-weighted blend: **r₇ = −0.02534/day**, **r₁₄ = −0.02703/day**. Unlike the last two runs
those two numbers now almost coincide, and both agree with the 17/21-day fits. That is what makes
this week's read far better identified than the last two.

**The mean-reversion lesson, updated.** The 2026-09-08 run centred Ituri at −0.0020 and realised
−0.0290; the 2026-09-15 run centred it at −0.0240 and realised +0.0044; the 2026-09-22 run centred
it at −0.0060 and realised **−0.0297**. The extension has swung just as hard (−0.0811 realised last
run, **−0.0184** this run). The discipline therefore stands: **centre each component between its
7-day and 14-day figures rather than on the 7-day alone** — but this run the two brackets are
narrow, so the shrinkage costs little.

### 2.3 The laboratory control — this week it *supports* the decline

`npi_summary.json`, positives and samples per province per day. Window A = **13–19 Sep**,
window B = **20–26 Sep** (7 days each, both complete):

| province | A samples/d | A pos % | **B samples/d** | **B pos %** | samples × | positivity × | reported × | **adjusted ×** | **r_adj /day** |
|---|---|---|---|---|---|---|---|---|---|
| **Ituri** | 187.3 | 22.73 | **209.1** | **16.53** | ×1.117 | ×0.727 | ×0.812 | **×0.693** | **−0.0525** |
| **North Kivu** | 156.4 | 12.15 | **176.1** | **9.81** | ×1.126 | ×0.808 | ×0.910 | ×0.818 | −0.0287 |
| Haut-Uélé | 22.4 | 17.83 | 14.1 | 24.24 | ×0.631 | ×1.359 | ×0.857 | ×0.999 | −0.0001 |
| Tshopo | 6.9 | 22.92 | 6.7 | 8.51 | ×0.979 | ×0.371 | ×0.364 | ×0.222 | −0.2153 |
| Bas-Uélé | 3.3 | 8.70 | 8.3 | 5.17 | ×2.522 | ×0.595 | ×1.500 | ×1.157 | +0.0208 |
| **NATIONAL** | **376.3** | **17.92** | **414.4** | **13.58** | **×1.101** | **×0.758** | **×0.837** | **×0.727** | **−0.0456** |

(adjusted = reported × √(positivity ratio), Russell et al. 2020.)

**This is the exact reverse of the 2026-09-22 run.** Last week throughput collapsed 30 % while
positivity rose, so a third of the apparent fall was an artefact and the upside belonged in the
tail. This week throughput rose 10 % while positivity fell 4.3 points in the two provinces that
carry 92 % of incidence, so **the reported decline understates the true one**. The model
nevertheless centres at **−0.0222/day**, *above* the reported −0.0254 and far above the adjusted
−0.0456, because the deliverable forecasts **reported** counts, because the damping toward the
28–42-day fits must be respected, and because 26 September is a live warning.

**The only contrary laboratory signal is Haut-Uélé**, whose samples fell 37 % while positivity rose
to 24.2 % — the province that reaches the South Sudan border. That feeds §3.3, not §3.1.

### 2.4 Structural news — Sud Ubangi acquires a second, living case

INSP n° 131 (22 September) reports that **Sud Ubangi notified its second confirmed case, a living
case with no community death**, again from **Bulu health zone**, taking the province to 2 confirmed
cases and 1 confirmed death; INSP's key messages state that response activities must be reinforced
there "to break the transmission chain very rapidly". The province's index case was a 23-year-old
man who had travelled through South Kivu, Ituri and Tshopo by public river transport
(*baleinière*) and died at CM Miluna Gwaka. Sud Ubangi **borders the Central African Republic and
the Republic of the Congo** and sits on the Ubangi River corridor; Africa CDC flagged cross-border
surveillance along that river. **A second case that is not an imported community death is the
signal that the chain did not stop with the index case** — that is the whole of this run's CAR and
RoC uplift.

Meanwhile **Dungu** (Haut-Uélé, which INSP states borders South Sudan) has reported **no further
case since 18 September**, but INSP repeated "strengthen cross-border surveillance with South
Sudan" in its key messages on **18, 19, 20, 21, 22, 23, 24 and 25 September**, and WHO external
sitrep 19 records that Dungu "had been among the 20 previously unaffected health zones identified
as being at elevated risk in a two-week invasion-risk forecast".

### 2.5 Qualitative frame — what pushes each way

**Downward (control is improving).** The **Matanda CTE was officially opened and handed over on
21 September** in Butembo/Katwa, and the **ITAV CTE and laboratory were handed over the same day** —
North Kivu had *no bed at all* at Butembo or Katwa a week earlier. A survivor follow-up programme
opened in Bunia on 19 September and the BRAVO study launched there on 20 September. National
point-of-entry reporting completeness recovered to **88.7 % → 82.7 % → 99.0 % → 98.0 % → 98.0 %**
across 22–26 September. Eight health zones had reported no confirmed case for ≥42 days by
20 September. Recoveries reached **2 070** by 26 September and patients in isolation fell 848 → 828
→ **773**. Sample throughput is up 10 % against a laboratory network capacity above 4 700/day.

**Upward / cautionary.** **Contact follow-up fell to 74.7 % on 26 September**, the lowest of the
series (81.4 → 84.5 → 78.3 → 83.4 → 79.2 → 77.8 → 74.7), on a denominator that moved 33 520 →
31 612 → 32 745 → 32 342 → 29 542 → 30 018 → 31 034 — INSP's own key messages call the rate
"fluctuating and slightly down". **A fire at Mambasa general referral hospital (22 September) drove
six suspected cases out of the treatment centre against medical advice, back into the community
untested.** **An armed incursion at the Vulemba point of control (Kalunguta, North Kivu) killed the
provider assigned to traveller screening on 26 September.** **At the Dele point of control
(Rwampara, Ituri) on 26 September a body coming from Uganda could not be swabbed for want of
cooperation from the security team, and none of the bodies intercepted at Ituri's crossings that
day was swabbed (0 %).** Ituri's community-engagement reporting covered only 32–36 % of its health
zones and transmitted nothing at all on 25 and 26 September. Insecurity constrained safe burials in
Mandima, where Fataki recorded a 53.7 % safe-burial failure rate. Tshopo recommends the provisional
closure of the DHKis health establishment; a physician died there on 24 September.

### 2.6 No pharmaceutical brake is assumed — and that is an assessment, not an omission

`pharma_summary.json` records that **WHO's SAGE concluded on 19 August 2026 that the available
evidence remains insufficient to support programmatic use of ERVEBO against Bundibugyo virus
disease and that its efficacy against BVD in humans remains unknown**; WHO recommends its use for
BVD **only within a research protocol**. Of the 70 000 ICG-allocated doses, 20 000 sit with the
BRAVO observational effectiveness study (launched in Bunia on 20 September) and the rest with a
Phase 3 trial and frontline-worker research protocols. BDBV-specific candidates remain in Phase 1.
Coverage is in any case thin and interrupted: Tshopo at **42.3 %** of its target with a **total
ERVEBO stock-out** (0 frozen doses on 25 and 26 September), Bas-Uélé at **7.6 %** with **0 doses**,
Ituri's Bunia frontline coverage running 19–49 % daily, and **vaccination of frontline providers
not yet started in North Kivu**. **Accordingly no pharmaceutical-driven decline is built into any
of the five deliverables.** The modelled brakes are entirely non-pharmaceutical — case isolation
(two new CTEs), safe burial, contact tracing and points of control — and those are exactly what the
`control_consolidates` branch of §3.0 represents.

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, both relaxing toward a common long-run rate,
under a soft reporting ceiling:

```
r_c(t) = r_inf + (r_c0 − r_inf)·e^{−(t−1)/τ}  (+ d_c after a change point)   c ∈ {Ituri, extension}
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}
```

**The week-centring correction — the main methodological change of this run.**
`LAM_I0 = 242/7 = 34.5714` and `LAM_E0 = 153/7 = 21.8571` are the anchor **week's average** daily
confirmations. An average belongs to the week's **midpoint**, three days before the anchor day, not
to the anchor day. Integrating forward from the week average as though it were the day-0 level
over-states the starting level by `exp(3|r|) ≈ 7 %`. **The 2026-09-22 run made exactly that error
and its +1 median came in 9.4 % high** (494 over 8 days against a realised 56.43/day ≈ 451). This
run therefore back-projects each component to the anchor day with its own rate,
`λ_c(0) = LAM_c0 · exp(3·r_c)`, giving a median day-0 level of **52.88/day (×0.9372 of the week
average)**. The correction also makes the model reproduce the observed week-on-week ratio when the
fitted rate is held constant: without it, a constant −0.02544/day would give 9 224 at +4; with it,
9 152 — and the observed 472 → 395 ratio extrapolates to ≈47.2/day next week against the model's
median 48.1/day.

| parameter | value | justification |
|---|---|---|
| `r_I ~ N(−0.0230, 0.0176)` trunc [−0.060, +0.030] | midway between Ituri's 7-day (−0.0297) and 14-day (−0.0127), shaded down | the positivity correction now **supports** the decline (Ituri adjusted −0.0525); the positive truncation carries the 26 September Mandima day |
| `r_E ~ N(−0.0210, 0.0222)` trunc [−0.072, +0.036] | just below the extension's 7-day (−0.0184) | its 14-day (−0.0497) is contaminated by the one-off North Kivu collapse, which has **stopped** (19.00 → 17.29, r₇ −0.0135); Bas-Uélé and Sud Ubangi are expanding |
| `r_inf ~ N(−0.0090, 0.0126)` trunc [−0.040, +0.024] | the 28/35/42-day fits (−0.0165 / −0.0095 / −0.0080) | the long tail the outbreak has held for a month |
| `τ ~ U(10, 26)` d | | |
| `cap ~ logN(log 300, 0.32)` | raised from 250 | submission recovered to 414/day against >4 700/day of laboratory capacity |

**Incidence-weighted anchor rate**
`r = (34.5714·(−0.0230) + 21.8571·(−0.0210)) / 56.4286 = −0.02223/day = ×0.8559/week,
Rt = 0.695`, halving time **31.2 days**. It sits between the 21-day fit (−0.0258) and the 28-day fit
(−0.0165), just above the week-on-week ratio (−0.0254). For scale, the 2007 Uganda outbreak's
**post-intervention** Rt was 0.50 (EID 2026): this outbreak is declining but is **not yet a
controlled outbreak**.

A change point occurs with probability **0.54** at `t ~ U(0.5, 24) d`, in three evidence-named
branches:

| branch | p | d_Ituri | d_extension | evidence |
|---|---|---|---|---|
| **control consolidates** | 0.24 | −0.020 | −0.020 | Matanda and ITAV CTEs opened 21 Sep where there had been no bed; positivity down on more tests in both major provinces; POE completeness 98–99 %; 8 zones ≥42 days silent; isolation census 848 → 773 |
| **Ituri / Mandima rebound** | 0.18 | **+0.034** | +0.006 | 26 September: Ituri 57 confirmations at 26.9 % positivity, INSP "most marked in Mandima"; insecurity constrains safe burials in Mandima; six suspects left the Mambasa CTE untested on 22 Sep — a seeding event whose ~1–2-week lag lands inside the window |
| **extension re-escalation** | 0.12 | 0.000 | **+0.043** | Bas-Uélé rising 0.29 → 0.43/day on 2.5× the samples; Sud Ubangi's second, living case; Tshopo's total ERVEBO stock-out with demand spiking after a physician's death; the Vulemba killing of a screening provider |

Deaths per draw = `CFR · Σ_t [0.62871·λ(t) + 0.37129·λ(t−7)]`, with the split **measured** from the
anchor week (127 community post-mortem-swab + 75 intra-CTE = 202; community share **62.87 %**, up
from 61.16 % and down from 68.27 %) — community-swab deaths are confirmed the same day the case is,
so only the intra-CTE part carries the ~7-day lag. The `t ≤ 0` arm uses the **observed** pre-anchor
series (61, 40, 47, 70, 56, 43, 78), not a flat assumption. `CFR ~ N(0.492, 0.050)` truncated
[0.335, 0.655], centred on the **14-day marginal CFR 13–26 Sep = 426/867 = 0.4913**;
`CFR_DRIFT = 0`. Reporting noise: window-level negative-binomial overdispersion (k = **20** cases,
**16** deaths — widened from 24/19 because the daily series ran 40–78 inside the anchor week and the
7-day fit disagrees with the 21-day fit), a routine retrospective add-on ×1.005/×1.008 (no
documented harmonisation since 2026-08-22), a lumpy-harmonisation event (p = 0.14/0.16,
+0.6–6.0 %), and model-immaturity inflation of 1.2 / 5.0 / 9.8 / 15.0 % of log-scale SD at +1…+4.

### 3.1 Numbers — 16 rows

Median path (`new` is per window; +1 spans 8 days, the rest 7):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | **385** | 48.1 | **8 452** | **199** | 24.9 | **4 100** | 0.4851 | 0.5169 |
| +2 | 7 d | **299** | 42.7 | **8 751** | **152** | 21.7 | **4 252** | 0.4859 | 0.5084 |
| +3 | 7 d | **272** | 38.9 | **9 023** | **138** | 19.7 | **4 390** | 0.4865 | 0.5074 |
| +4 | 7 d | **252** | 36.0 | **9 275** | **127** | 18.1 | **4 517** | 0.4870 | 0.5040 |

**Arithmetic.** `cumulative = anchor + Σ new` holds **on every path** by construction
(`cum_c = C0 + cumsum(new_c)` in the code), so at `+1` **every one of the 19 cumulative quantiles
equals 8 067 + the corresponding new quantile** (asserted). At +2…+4 the cumulative quantiles are
the quantiles of the cumulative distribution and do **not** add — though here they happen to
coincide with the running sum of the medians: 8 067 + 385 = 8 452; + 299 = 8 751; + 272 = 9 023;
+ 252 = 9 275, and deaths 3 901 + 199 = 4 100; + 152 = 4 252; + 138 = 4 390; + 127 = 4 517.
Cumulative ≥ anchor and non-decreasing across horizons at every quantile (asserted).

Every cumulative CFR (0.4851–0.4870, pinned to the anchor's own 0.4836) and every marginal CFR
(0.5040–0.5169) lies inside the BDBV reference band **0.330–0.548** (asserted at all four horizons
for both), and the marginals sit between the observed 14-day (0.4913) and the anchor week's own
(0.5114).

**A falling, decelerating median.** From 56.43/day at the anchor week to **36.0/day at +4, −36 %
over four weeks**. That is steeper than last run's −25 %, and deliberately so: the laboratory table
now corroborates the decline instead of undermining it.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each baseline inside
this run's own predictive distribution):

| baseline | +4 cum cases | percentile |
|---|---|---|
| 17-day fit r = −0.0275 | 9 124 | 25.3 % |
| component blend 14-day r = −0.02703 | 9 130 | 26.2 % |
| 21-day fit r = −0.0258 | 9 147 | 28.4 % |
| week-on-week r = −0.02544 | 9 152 | 29.1 % |
| component blend 7-day r = −0.02534 | 9 153 | 29.3 % |
| **this run's anchor rate r = −0.02223 held constant** | 9 197 | 35.5 % |
| week-on-week r = −0.02544 **without** the week-centring correction | 9 224 | 39.3 % |
| 14-day fit r = −0.0174 | 9 271 | 46.1 % |
| **this run's median** | **9 275** | **46.6 %** |
| 28-day fit r = −0.0165 | 9 286 | 48.1 % |
| 35-day fit r = −0.0095 | 9 408 | 64.0 % |
| 42-day fit r = −0.0080 | 9 436 | 67.2 % |
| medRxiv ensemble, w = 0.85 on the flat baseline | 9 620 | 83.3 % |
| flat 7-increment baseline, 56.43/day (no decline at all) | 9 703 | 88.0 % |

**The single most consequential judgement of this run is the 88th percentile on the flat baseline**,
i.e. only a 12 % chance that four more weeks bring no decline at all. The medRxiv rolling-origin
evaluation on this outbreak's own data favours that baseline with w ≈ 0.85, which would put the
median at 9 620. Two facts override it: (i) that evaluation was run on data through late July 2026,
during the growth/plateau phase, where a flat baseline beats trend extrapolation precisely because
growth rates mean-revert — it is not evidence about a laboratory-corroborated three-week decline;
and (ii) the 2026-09-22 run, which placed the flat baseline at the 75th percentile, still came in
**9.4 % high**. Both of this outbreak's two most recent rounds argue for *less* weight on the flat
baseline, not more. The tension is recorded rather than hidden.

**Intervals and how they change across horizons.** The 90 % band on **cumulative** cases widens
monotonically: **313 → 475 → 694 → 999** (asserted strictly increasing), because uncertainty in the
rate compounds and the model-immaturity inflation grows 1.2 → 15.0 %. The 90 % band on **new**
cases is 313 → 294 → 342 → 419 — non-monotone in absolute terms only because `+1` is an **8-day**
window at the highest level while `+2…+4` are 7-day windows at falling levels. **Relative** to its
own median it widens monotonically: **81 % → 98 % → 126 % → 166 %** (asserted). At +1 the 90 % band
on new cases is **252–565** on a median of 385 — wide, and justified in §4.4 by the 0.689
`unreported_this_week` of §3.5 and by the 7-day-versus-21-day disagreement. All values are
non-negative integers.

**Deaths.** The flat death baseline (28.86/day) sits at the **88.7th** percentile, the 21-day death
fit (−0.0295) at the **22.0th**, and the week-on-week death rate (−0.01477) at the **51.4th** — so
the model tracks the death series' own slower decline rather than forcing it onto the case rate.
That is the right call this week because the death decline is now spread across **both** routes
(community 19.57 → 18.14/day, −7.3 %; intra-CTE 12.43 → 10.71/day, −13.8 %), unlike last week when
it sat entirely in the community-swab route and therefore rode the contracted submission system.

### 3.2 Turning points — 40 rows

**Current dynamics, both metrics.** New **cases**: 85.14 → 67.43 → 56.43/day; week-on-week
r = **−0.02544/day**, ×0.8369/week, **Rt 0.657**, halving time **27.2 days**; 17-day fit
−0.0275 ± 0.0103, 21-day −0.0258 ± 0.0071, 7-day **+0.0378 ± 0.0491** (uninformative). New
**deaths**: 42.86 → 32.00 → 28.86/day; week-on-week r = **−0.01477/day**, ×0.9018/week, **Rt 0.790**,
halving time **46.9 days**; 17-day fit −0.0277, 21-day −0.0295, 7-day +0.0362 ± 0.0714. **The death
curve is declining more slowly than the case curve week on week but at the same rate over 17–21
days** — the difference is the ~7-day lag on the 37.1 % intra-CTE component.

**Regimes are derived from the Numbers distribution, not from the median.** On each of the 300 000
latent paths the regime is classified by the **net** change of the weekly growth factor at the
**endpoint** of +k against now, `ḡ_k = (λ(t_k)/λ(0))^{7/t_k}` versus `g_now = exp(7·r_pre)`, with a
±7 % tolerance band, and the path weights are summed within each regime. Both `λ(0)` and `g_now`
are the model's own week-centred day-0 quantities, so the comparison is like-for-like. Up-then-down
scores by where it ends: a path that rises then falls back to its starting level has ḡ ≈ 1 against
`g_now` = 0.858, so it lands in **plateau**, exactly as the specification requires.

**Because `g_now` is ×0.8559/week (median 0.8578) the labels read:** `continued_trend` = the decline
continues at about **−14 %/week**; `peak_decline` = the decline becomes materially **steeper**;
`plateau` = the decline **flattens out** without turning up; `reacceleration` = the curve turns
**up**.

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 | 0.88 | 0.01 | 0.08 | 0.03 | **0.12** |
| +2 | 0.67 | 0.03 | 0.25 | 0.05 | **0.33** |
| +3 | 0.54 | 0.06 | 0.33 | 0.07 | **0.46** |
| +4 | 0.46 | 0.09 | 0.36 | 0.09 | **0.54** |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.95 | 0.01 | 0.03 | 0.01 | **0.05** | ≤ 0.12 ✓ |
| +2 | 0.81 | 0.02 | 0.14 | 0.03 | **0.19** | ≤ 0.33 ✓ |
| +3 | 0.63 | 0.04 | 0.28 | 0.05 | **0.37** | ≤ 0.46 ✓ |
| +4 | 0.53 | 0.06 | 0.34 | 0.07 | **0.47** | ≤ 0.54 ✓ |

**Each metric's regime comes from its own series.** The death regime is measured on the death flow
`μ(t) = 0.62871·λ(t) + 0.37129·λ(t−7)` against `μ(0)` built the same way, so a change point reaches
the death series **diluted by (1 − W_SAME) = 0.371** and delayed by a week. That structural lag now
does all the attenuation: the hand-set `S_LAG` discount of previous runs has been **removed**,
because applying both would double-count it. The result (deaths 0.05 vs cases 0.12 at +1, 0.47 vs
0.54 at +4) is the same ordering as before, produced mechanically instead of by assumption.

All four regimes sum to exactly 1.00 at 2 dp, `continued_trend + any_substantial_change = 1` by
construction, every value is interior (0.01 floor), and the probabilities are point-in-time so they
need not be monotone — here they rise, as regime uncertainty should.

**Why `plateau` (0.36) is the largest substantial change at +4 and `peak_decline` only 0.09.** The
damping pulls both component rates toward `r_inf ≈ −0.009`, so the single most likely departure from
"the decline continues at −14 %/week" is that it **flattens** toward a stubborn tail of 30–40
confirmations/day — which is exactly what the 28/35/42-day fits (−0.0165 / −0.0095 / −0.0080) have
been saying for a month, and what the seven health zones that have gone quiet while Bas-Uélé and
Sud Ubangi light up look like. `peak_decline` would require the curve to fall *faster* than
−14 %/week for four weeks, and only the consolidation branch produces that.

**Coherence test for a declining median.** `continued_trend + peak_decline` — the two regimes that
mean "the decline holds or deepens" — is **0.91 / 0.72 / 0.61 / 0.55** for cases and
**0.96 / 0.84 / 0.68 / 0.60** for deaths, a majority at every horizon (asserted), and
`reacceleration < continued_trend` at every horizon for both metrics (asserted).

### 3.3 Spillover — 9 neighbours + `ANY_NEIGHBOUR` = 80 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's mean latent daily path, not
chosen**: `F_k = Σ mean_flow[1..t_k] / Σ mean_flow[1..29]`. Because that path declines, the
exportation hazard is **front-loaded**: `F = 0.309 / 0.552 / 0.780 / 1.000` against
`0.276 / 0.517 / 0.759` for elapsed time alone. Two detection-speed profiles bracket it
(`F_fast = 0.366/0.622/0.829/1.000`, `F_slow = 0.281/0.522/0.764/1.000`).
`local_transmission(+k) = imported(+k) · c_i · τ_k` with **τ = 0.24 / 0.45 / 0.62 / 0.75**, the
fraction of a 15.3-day serial interval's onward-generation-and-detection time elapsed by each
horizon.

| neighbour | p(imported, +4) | prev run | c_i | profile | p(local, +4) | evidence, and the change |
|---|---|---|---|---|---|---|
| **South Sudan** | **0.142** | 0.162 | 0.38 | slow | 0.040 | **Down 12 %, keeps the top slot.** **Dungu** (Haut-Uélé) still borders South Sudan and INSP repeated "strengthen cross-border surveillance with South Sudan" in its key messages on **eight consecutive days, 18–25 September**; WHO ext. 19 flags Dungu as heightening cross-border concern. Haut-Uélé's own laboratory positivity rose to **24.2 %** on **37 % fewer** samples — weak detection cuts both ways → `F_slow`, highest `c_i`. Against: **no further Dungu case since 18 September** and Haut-Uélé incidence 4.00 → 3.43/day. |
| **Uganda** | **0.139** | 0.158 | 0.28 | const | 0.029 | **Down 12 %, mechanically.** Laplace on the realised silent period: last confirmed case 2026-06-21 → **97 days = 13.857 weeks**, `0.5/(13.857+1) = 0.033654`/week; intensity scale `56.4286 / (8 067/135) = 56.4286/59.756 = **0.94432**` — **below 1 for the first time**, current incidence has fallen under the outbreak-to-date mean. Corridor factor **×1.12** for a documented ascertainment failure: on **26 September a body coming FROM UGANDA was intercepted at the Dele point of control (Rwampara, Ituri) and could not be swabbed**, and **0 %** of the bodies intercepted at Ituri's crossings that day were swabbed. → h = **0.035594**/week. Against: 0 contacts under monitoring since July, outbreak over since 28 July, mobile laboratories at Bwera and Arua, a completed repeat readiness assessment, and Ituri's northern Uganda-facing zones quiet (Mahagi ended, Ariwara/Aungba/Boga silent, Aru last case 2026-08-28). |
| **Central African Republic** | **0.068** | 0.060 | 0.36 | slow | 0.018 | **UP 13 %, the only riser.** **Sud Ubangi's second confirmed case (22 September) was a LIVING case**, not an imported community death — onward transmission in Bulu health zone, in the province that borders CAR. WHO moved CAR to **Priority 1B** on 13 September (from Priority 2) on cross-border risk modelling. **Bas-Uélé is rising** (0.29 → 0.43/day on 2.5× the samples) with **0 doses of ERVEBO** and no frontline micro-plan in its six priority health zones. → `F_slow`. |
| **Rwanda** | **0.052** | 0.068 | 0.18 | fast | 0.007 | **Down 24 %, the largest fall.** North Kivu fell again 19.00 → 17.29/day with positivity **12.15 → 9.81 %** on **12.6 % more** samples; **Goma has reported no confirmed case since 2026-05-25**; the Matanda and ITAV treatment centres opened on 21 September in Butembo/Katwa. Rwanda has a completed repeat readiness assessment → `F_fast`, lowest `c_i` of the active corridors. Damped by the 26 September armed incursion that killed the screening provider at Vulemba. |
| **Republic of the Congo** | **0.050** | 0.045 | 0.30 | slow | 0.011 | **Up 11 %**, same Sud Ubangi second case; the province sits on the **Ubangi River** corridor and Africa CDC flags cross-border river surveillance; RoC also moved to **Priority 1B** on 13 September. Damped because Tshopo — the fluvial corridor's other arm — collapsed **1.57 → 0.57/day** with positivity 22.9 → 8.5 %. → `F_slow`. |
| **Burundi** | **0.015** | 0.019 | 0.26 | slow | 0.003 | Down 21 % with North Kivu; South Kivu's episode closed since 2026-05-29. Burundi completed its repeat readiness assessment on 6 September (the last of the ten), but its facing crossings still lack isolation → `F_slow`. |
| **Tanzania** | **0.011** | 0.014 | 0.20 | fast | 0.002 | Down 21 % with the national tide. Lake Tanganyika/Kigoma; far from active zones; readiness assessment completed; Priority 2. |
| **Zambia** | **0.005** | 0.006 | 0.22 | fast | 0.001 | Marginal. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | **0.004** | 0.005 | 0.24 | fast | 0.001 | Marginal Congo-basin neighbour, inside INSP's "Fluvial Corridor" framing. |
| **ANY_NEIGHBOUR** | **0.401** | 0.445 | — | — | **0.107** | see below |

`ANY(imported)` = **0.139 / 0.240 / 0.326 / 0.401**; `ANY(local)` = **0.015 / 0.038 / 0.072 /
0.107**.

**The dependence assumption, stated and justified.** `ANY = 1 − ∏(1 − p_i)`, i.e. **independence
across neighbours**, computed from the **published 3-dp values** so the aggregate row is exactly
reproducible from the CSV (asserted to within 0.0015). Independence is defensible here because the
nine hazards run through largely **disjoint corridors** — Uganda through the Ituri/West Nile and
Rwenzori axes, South Sudan through Haut-Uélé/Dungu, CAR and RoC through Sud Ubangi and the Ubangi
River, Rwanda and Burundi through the Kivus — and because the one genuinely **common** driver,
DRC's national intensity, is already inside every `p_i` through the shared `F` profile and the
shared national tide. Any residual positive dependence would push the true `ANY` **below** the
independent value, so this choice leans mildly high. Bounds hold at every horizon and both events
(asserted): at +4, `max p_i = 0.142 ≤ ANY = 0.401 ≤ Σ p_i = 0.486`. All values carry a 0.001 floor,
so no neighbour is published as impossible.

**Calibration against a Laplace frequency null.** The **eight never-affected** neighbours have
recorded **0 importations in 135 days = 154.3 country-weeks**, giving `0.5/155.3 = 0.003220` per
country-week. Two documented scalings: **×0.9443** for present intensity, and a frontier-exposure
factor **measured, not asserted** — the northern frontier (Haut-Uélé + Bas-Uélé) runs at 3.857/day
against its to-date mean 2.526/day = **×1.527**, the eastern frontier (North Kivu) at 17.286/day
against 11.281/day = **×1.532**. Over the 33.14 country-weeks of the four-week window:

| frontier factor | expected importations | P(any of the eight) | what it adds |
|---|---|---|---|
| ×1.53 | 0.154 | **0.143** | measured provincial intensification only |
| ×1.85 | 0.186 | **0.170** | + Sud Ubangi's arrival on the CAR/RoC frontier |
| ×2.10 | 0.212 | **0.191** | + Dungu's arrival on the South Sudan frontier |
| ×2.40 | 0.242 | **0.215** | + the documented swabbing and POE ascertainment failures |

These eight imply **0.305** (verified in code from the published 3-dp values), a margin of **+42 %**
over the most generous benchmark — the same discipline as the prior run's +45 %. The null is a pure
frequency count that cannot see three things: **a second, living confirmed case in a province that
borders two neighbour countries and had no outbreak at all 16 days ago**; **a health zone on the
South Sudan border first affected 8 days ago through a case found only at post-mortem**; and
**documented failures to swab intercepted bodies at the border itself** (Dele 26 Sep, 0 % that day;
PK10 Poko 17 Sep; Uguro 14 Sep). 118 of the null's 135 days accumulated with no transmission
adjacent to any never-affected neighbour at all.

**Comparison with the published spillover model, recorded honestly.** Chamla et al. (Lancet Infect
Dis 2026, cutoff 2026-06-22, 12-week horizon) give South Sudan **69.3 %**, Rwanda **8.6 %**,
Burundi **2.0 %**, which convert to 4-week equivalents of **0.325 / 0.030 / 0.007**. Their South
Sudan figure is **2.3× mine**, and their 12-week window has now elapsed with **zero** importations
into South Sudan — a documented over-prediction that is the main reason this run cuts South Sudan
rather than raising it on the Dungu news. Their Rwanda and Burundi figures are **below** mine,
which is expected: their cutoff predates North Kivu's rise from a minor front to 1 523 cumulative
cases. Their central trajectory, "around 8 210 confirmed cases by September 2026", is strikingly
close to the realised 8 067 at 26 September — the outbreak-size arm of that model has calibrated
well, the spillover arm has not.

### 3.4 Underreporting — present-state nowcast, 6 rows, no horizons

**One reporting-rate distribution per metric**, a **logit-normal** on `logit(r) ~ N(µ, σ)`, carried
through the *same* 19 quantiles into `underreporting_rate = 1 − r` (bounds swapped) and
`underreporting_factor = 1/r` (bounds swapped). Medians map to medians; the transforms are exact
and asserted at all 19 levels.

| metric | µ = logit(median) | σ | median | 50 % | 90 % | factor (median, 90 %) | prev median |
|---|---|---|---|---|---|---|---|
| cases | 0.32277 | 0.449 | **0.580** | 0.505 – 0.651 | 0.398 – 0.743 | **1.72** (1.35–2.52) | 0.545 |
| deaths | 0.61030 | 0.480 | **0.648** | 0.571 – 0.718 | 0.455 – 0.802 | **1.54** (1.25–2.20) | 0.610 |

**Signals triangulated, and which way each moved.**

1. **Testing / laboratory — the dominant signal, and it REVERSED.** National throughput rose
   **376.3 → 414.4/day (+10.1 %)** while national positivity **fell 17.92 → 13.58 %**. Ituri, 61 %
   of incidence, ran **11.7 % more** samples at **0.727×** the positivity; North Kivu 12.6 % more at
   0.808×. Because reported cases *are* the day's laboratory positives (§1.3.4), that is a direct,
   mechanical **gain** in case ascertainment. → **case rate up, materially.**
2. **Observed-vs-expected CFR — the constraint.** Crude CFR among confirmed = 3 901/8 067 =
   **48.36 %**, against a historical confirmed-case range of **33 % (Isiro 2012) to 40 %
   (Bundibugyo 2007)** and the EID 2026 adjusted estimate of 25.1–31.4 %. The adopted pair
   0.580/0.648 implies `CFR_true = 0.4836 × 0.580/0.648 = ` **0.4328**, essentially unchanged from
   last run's 0.4308 and inside the reference band. **This is why both rates were raised by the
   same relative amount (+6.4 % and +6.2 %) rather than cases alone**: raising the case rate on its
   own would push the ratio toward 1 and the implied true CFR up to 0.446, away from the
   literature. The shared throughput recovery justifies a shared uplift, because the same
   sample-submission pipeline carries living-case swabs and post-mortem swabs.
3. **Community deaths — mixed, read as neutral.** The community post-mortem-swab share of confirmed
   deaths rose slightly, **61.2 → 62.9 %**. Community deaths fell 19.57 → 18.14/day (−7.3 %) while
   intra-CTE deaths fell 12.43 → 10.71/day (−13.8 %) — the opposite of last week, so the death
   decline is no longer concentrated in the route that depends on body interception.
4. **Contact follow-up — clearly negative.** **74.7 % on 26 September**, a series low, after 79.9 %
   on 19 September, on a denominator that moved ±3–9 % daily; INSP's own key messages call the rate
   fluctuating and slightly down. Contacts are where living cases are found early, so this bears
   directly on case ascertainment and is the main brake on the uplift.
5. **Care-seeking and access barriers — negative, with two new documented events.** **Six suspected
   cases left the Mambasa treatment centre against medical advice after the hospital fire on
   22 September and returned untested to the community.** **On 26 September none of the bodies
   intercepted at Ituri's points of control was swabbed (0 %)**, including one arriving from Uganda
   at Dele. An armed incursion killed the screening provider at Vulemba the same day. Tshopo and
   Bas-Uélé have total ERVEBO stock-outs; Wamba's hospital and treatment centre have no water
   source; Haut-Uélé has major medicine stock-outs across four health zones.
6. **Reporting completeness — clearly positive.** National POE reporting completeness ran
   **88.7 / 82.7 / 99.0 / 98.0 / 98.0 %** across 22–26 September, with Tshopo back at 100 % after
   weeks at 44.4 %. Alert verification ran 89–98 % with investigation coverage 95–98 %. Against:
   Ituri's community-engagement reporting covered 32–36 % of its health zones and **transmitted
   nothing at all on 25 and 26 September**; Haut-Uélé, Bas-Uélé, South Kivu and Sud Ubangi were
   absent from the 26 September POE table; case-management data were missing for Mabalako and
   Mutwanga.

**Signals that could NOT be assessed**, and are therefore absent from the triangulation: there is no
in-repo serosurvey, no capture–recapture between the alert and laboratory streams, no line-list of
suspected cases never tested (the published "suspected cases" columns stop on 2026-08-05 and the
isolation census is an occupancy figure, not a testing denominator), and no symptom-onset
distribution. Their absence is the main reason the 90 % band is **0.345 wide** on both metrics
rather than narrower.

**External check.** The independent epiforecasts nowcast (cutoff 2026-09-16) gives 7 475 confirmed
against 12 473 cumulative infections, a central reported share of **0.599**, with a stated
underreporting factor of **1.4–2.7×** (reporting rate 0.370–0.714). My case median 0.580 sits 3 %
below their 0.599 and my 90 % band 0.398–0.743 all but coincides with their stated range. Two
caveats are recorded: their denominator is *infections*, mine is *true cases by symptom onset*, and
infections ≥ symptomatic cases, so on a strict reading their share is a lower bound on mine; and
their cutoff predates the throughput recovery. The agreement is nevertheless the strongest external
corroboration this deliverable has had.

### 3.5 Late reporting — recent-week backfill, 18 rows

Cohort = the cases **by symptom onset** and deaths **by date of death** in the week
**2026-09-21 … 2026-09-27** *that will eventually be reported as confirmed*. Never-reported cases
and deaths are **excluded by construction** — they belong to §3.4.

**METHOD CORRECTION, and it changes the death answer substantially.** Previous runs built
`unreported_this_week` as `(permanent undercount) + (recoverable right-truncation)`, which measures
against *all* true cases rather than against the eventually-reported cohort, and set
`still_unreported_+4` equal to the permanent undercount. That does not match this deliverable's
definition. This run builds everything from an explicit **delay distribution**, whose mixture
weights are **measured in-repo**:

```
Φ_k = (1/7) Σ_{a=0}^{6} G( (a + 0.5 + 7k) / m )        a = days of the cohort week already elapsed
u0        = 1 − Φ_0            late_+k = Φ_k − Φ_{k−1}            still_+k = 1 − Φ_k
```

so `u0 = Σ late_+k + still_+4` and `still_+k = u0 − Σ_{j≤k} late_+j` hold **exactly on every
scenario** (asserted to 1e-9 in both the model and the validator).

| metric | arm | weight | mean | SD | source of the weight |
|---|---|---|---|---|---|
| cases | detected alive | 0.94 × 0.6785 = 0.6378 | 4.0 d | 3.0 d | 1 − the post-mortem share |
| cases | found only at death | 0.94 × 0.3215 = 0.3022 | 10.5 d | 4.5 d | **127 of the week's 395 new confirmed cases (32.15 %) were community deaths confirmed by post-mortem swab**, i.e. never detected alive; onset-to-death ≈ 8–9 d (NEJM 2014) plus interception and confirmation |
| deaths | intra-CTE | 0.94 × 0.3713 = 0.3490 | 0.6 d | 0.8 d | **75 of 202 (37.13 %)**; the patient is already confirmed, so the death is reported the day it occurs |
| deaths | community post-mortem swab | 0.94 × 0.6287 = 0.5910 | 2.8 d | 2.6 d | **127 of 202 (62.87 %)**; needs interception and a post-mortem swab |
| both | administrative / zone-reporting gap | **0.06** | 14 d | 9 d | on 26 September case-management data were missing for Mabalako and Mutwanga, Haut-Uélé/Bas-Uélé/South Kivu/Sud Ubangi were absent from the POE table, neither Ituri nor Haut-Uélé transmitted IPC or safe-burial data, and only 3 of Haut-Uélé's 7 health zones transmit regularly |

Uncertainty enters as a **delay-scale multiplier** `m = exp(σ·z) × (1 + lump)`, `z ~ N(0,1)`,
`σ = 0.32` (cases) / `0.34` (deaths), with a 0.18-probability lump of +25–90 % representing the
non-stationarity Höhle & an der Heiden warn about; 200 000 scenarios. Because `u0` and every
`still_+k` are monotone in `m`, the quantile vectors of all three quantities come from the **same**
scenario ordering, so `still_unreported` is non-increasing in k **at every one of the 19 quantile
levels** and never exceeds `unreported_this_week` (both asserted).

| metric | Φ₀ (reported by 09-27) | `unreported_this_week` | `late_report` +1 / +2 / +3 / +4 | `still_unreported` +1 / +2 / +3 / +4 |
|---|---|---|---|---|
| **cases** | 0.311 | **0.689** | 0.452 / 0.174 / 0.044 / 0.010 | 0.232 / 0.058 / 0.014 / 0.004 |
| **deaths** | 0.684 | **0.317** | 0.261 / 0.035 / 0.012 / 0.005 | 0.055 / 0.021 / 0.009 / 0.004 |

Median identity check: cases 0.452 + 0.174 + 0.044 + 0.010 + 0.004 = 0.684 against u0 = 0.689
(the spec's "approximately for the medians"); deaths 0.261 + 0.035 + 0.012 + 0.005 + 0.004 = 0.317
against u0 = 0.317.

**Why deaths now backfill far faster than cases — a reversal of the previous runs' ordering.**
Keyed to **date of death**, the delay is short for both routes: an intra-CTE death is reported the
day it happens, and a community death needs only interception and a post-mortem swab. Keyed to
**symptom onset**, the case delay is long, because a third of confirmed cases are *never detected
alive* and their onset precedes their confirmation by the whole onset-to-death interval. Previous
runs made deaths slower than cases by invoking the ~7-day *case-to-death* lag — which is the right
quantity for the Numbers convolution (§3.0 uses it as `W_SAME`) and the **wrong** quantity for a
cohort keyed to date of death. The in-repo evidence supports the correction: reconciliation 2 shows
the daily death route split reproduces the cumulative movement **exactly on all 26 published days**,
with no visible upward revision — a series with a long death-reporting tail would not do that.

**Signals that could NOT be assessed:** there is no in-repo reporting triangle (no line-list of
onset date × report date), no published revision history for the daily series, and no
symptom-onset distribution, so the delay means and SDs are set from the measured route mixture plus
the literature onset-to-death interval rather than estimated. That is the reason for the wide
scale uncertainty (`m` spans 0.59–1.70 at 90 % before the lump) and for the 90 % band on
`unreported_this_week` of **0.507–0.845** (cases) and **0.198–0.474** (deaths).

---

## 4. Cross-deliverable coherence

Every item below is **asserted in `validate_2026-09-29.py`** (1 212 assertions, all pass).

**4.1 Numbers ↔ turning points.** The regime probabilities are computed from the **same 300 000
latent paths** that produce the Numbers distribution: each path's new-case (and, separately, new-
death) trajectory is classified into one of four regimes and the path weights are summed — the
median is never classified on its own. The median case path **falls** 48.1 → 42.7 → 38.9 →
36.0/day, so `continued_trend + peak_decline` is **0.91 / 0.72 / 0.61 / 0.55** for cases and
**0.96 / 0.84 / 0.68 / 0.60** for deaths, a majority at every horizon, and
`reacceleration < continued_trend` everywhere. Conversely, because the median's *rate of decline*
decays under the damping toward `r_inf ≈ −0.009`, `plateau` reaches 0.36 at +4 rather than being
negligible. The −36 % fall in the median and the rise of `any_substantial_change` to 0.54 are the
same fact read twice: a −14 %/week regime is intrinsically less durable than a flat one.

**4.2 Numbers ↔ underreporting.** The Numbers deliverable forecasts **reported** counts, so
ascertainment enters it only through *changes* in reporting over the window. **This run assumes
stable ascertainment across 2026-09-27 … 2026-10-25.** The assumption is defensible because the
binding constraint (field sample submission) has just eased — throughput is 414/day against a
laboratory network capacity above 4 700/day — POE completeness is at 98–99 %, and nothing in-repo
signals a change of case definition or testing strategy inside the window. If ascertainment instead
continued to improve, reported counts would rise relative to true incidence; that possibility is
carried in the **upper tail** (the `ituri_mandima_rebound` branch and the 15 % model-immaturity
inflation at +4), not in the centre. The reported death-to-case relationship is kept consistent
with the different ascertainment of the two metrics: reported cumulative CFR is pinned at
**0.4851–0.4870** across all four horizons (the anchor's own 0.4836), and
`CFR_true = 0.4836 × 0.580/0.648 = 0.4328` — the *reported* CFR overstates the *true* CFR by
precisely the case-vs-death ascertainment ratio **0.895**, and both lie inside the BDBV band
0.330–0.548 (asserted for every horizon, cumulative and marginal). The model's `W_SAME = 0.62871`
and §3.5's death delay mixture are the **same measurement** (127/202) used in two deliverables.

**4.3 Late reporting ↔ underreporting.** The two partition the missing reports cleanly: §3.4 covers
reports that **never** arrive, §3.5 the **delay** among reports that do. Under the corrected §3.5
definition, `still_unreported_+4` is the share of the cohort arriving **after** four weeks
(cases 0.004, deaths 0.004) and is therefore **far below** the never-reported share
(cases 0.420, deaths 0.352) — a different quantity, and asserted to be strictly smaller. The
required cross-check, **implied share of the cohort's TRUE cases reported by +k =
`reporting_rate × (1 − still_unreported_+k)`** (assuming the cohort's ascertainment matches §3.4):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.580 × (1 − 0.232) = **0.446** | 0.648 × (1 − 0.055) = **0.612** |
| +2 | **0.547** | **0.634** |
| +3 | **0.572** | **0.642** |
| +4 | **0.577** | **0.645** |
| ceiling (ever reported) | 0.580 | 0.648 |

Both series rise monotonically and approach but never exceed their ever-reported ceilings
(asserted) — exactly what a partition requires. **Backfill is therefore never double-counted as
permanent undercount.**

**4.4 Late reporting ↔ numbers.** The two are made consistent **in volume**, not just in spirit. The
cohort week's eventually-reported cases number about **395** at the current level; `u0 = 0.689`
leaves **≈272** of them still to arrive after 27 September, of which `late_+1 = 0.452` → **≈179**
arrive in the week to 2026-10-04. The Numbers +1 window (09-27 … 10-04, 8 days) has a median of
**385** new reported cases, so that backfill is **46 %** of it — the remainder being the early
reports of the 28 September–4 October onset cohort and the tails of earlier cohorts. Those
magnitudes are mutually consistent in a steady-delay system, which is the check this
reconciliation demands.

**The recent dip is read in that light, and the reading is explicit: it is NOT a truncation
artefact.** The DRC daily series is a **report-date** series — INSP publishes each day's
confirmations that day and the chain reconciles exactly against the CSV on all 29 checked days
(§1.3.1) — so it is complete as published and carries no right-truncation. The right-truncation of
§3.5 lives entirely in the *onset-date* view. The low days of 21 and 25 September (40 and 43) and
the high day of 26 September (78) are therefore either real or day-to-day noise, and the day-of-week
table (ratios 0.91–1.11) says they are mostly noise. That is precisely why the model anchors on the
**complete week 20–26 September** (56.43/day) rather than on any sub-window, and why the widened
negative-binomial dispersion (k = 20) rather than a trend shift carries the within-week swing. The
+1 band of **252–565** on a median of 385 — a 90 % width of **81 %** of the median — is the honest
price of a `unreported_this_week` of 0.689 and a 7-day fit that disagrees with the 21-day fit.

**4.5 Spillover ↔ the rest.** Same anchor (2026-09-26), same hotspot read, same qualitative frame.
Four explicit links:
(i) **The time profile `F` is derived from §3.1's mean latent path**, not chosen: because that path
declines, the exportation hazard is front-loaded (0.309/0.552/0.780 against 0.276/0.517/0.759 for
elapsed time alone).
(ii) **Falling numbers near a border lower that neighbour.** North Kivu's continued fall (19.00 →
17.29/day, positivity 12.15 → 9.81 % on more samples) plus the opening of the Matanda and ITAV
treatment centres cuts **Rwanda by 24 %** and **Burundi by 21 %**; the national −16 % cuts Tanzania,
Zambia and Angola by ~20 %; Haut-Uélé's 4.00 → 3.43/day plus the absence of a further Dungu case
cuts **South Sudan by 12 %** despite eight consecutive days of INSP cross-border messaging.
(iii) **A new front raises one.** Sud Ubangi's second, *living* case is the single reason **CAR
rises 13 %** — the only riser of the nine — and RoC 11 %. The province enters §3.1 as only 0.14
confirmations/day, so its effect on the Numbers deliverable is negligible while its effect on
spillover is decisive; that asymmetry is the point of running the two together.
(iv) **Underreporting feeds spillover.** The documented ascertainment failures of §3.4 signal 5 —
0 % of bodies swabbed at Ituri's crossings on 26 September, six suspects leaving the Mambasa CTE
untested, Haut-Uélé's samples down 37 % at 24.2 % positivity — are one of the three reasons the
eight-neighbour aggregate is held **+42 % above** its own frequency benchmark rather than cut to it.
Equally, the *improvement* in POE completeness to 98–99 % is why that margin is +42 % this week
rather than the +45 % of last week.

**4.6 The three tensions, stated rather than hidden.**
*(a) The 7-day fit is +0.0378 while the model centres at −0.0222.* Resolved in §2.1: the 7-day fit
has an s.e. of 0.0491 and rests on one high day; the 17- and 21-day fits are 2.7 and 3.6 s.e. below
zero and agree with the week-on-week ratio and with both component blends. The disagreement is
priced into `NB_K_C = 20`, the `ituri_mandima_rebound` branch (p = 0.18) and the 0.09 reacceleration
probability at +4 — not into the centre.
*(b) The flat baseline sits at the 88th percentile although the medRxiv evaluation favours it with
w ≈ 0.85.* Recorded in §3.1. That evaluation covered the growth/plateau phase, and the last run —
which weighted the flat baseline more heavily — came in 9.4 % high. This is the judgement most
likely to be wrong, and it is the one to revisit first next week.
*(c) The implied true CFR (0.4328) is still above the historical confirmed-case sub-band
(0.33–0.40).* Recorded, not resolved. It is inside the full reference band 0.330–0.548 and
unchanged from last run. The residual gap is attributed to a care context — 63 % of confirmed
deaths found in the community, Bas-Uélé and Sud Ubangi without established treatment capacity,
Wamba's treatment centre without a water source — that has no analogue in the two small,
intensively investigated historical outbreaks defining the band.

---

## 5. What happened to the 2026-09-22 forecast, and what changed because of it

| prior +1 (window 2026-09-20 … 09-27, 8 days) | lo90 | median | hi90 | observed |
|---|---|---|---|---|
| new cases | 342 | **494** | 688 | **395 over 7 of the 8 days** (56.43/day → ≈451 over 8) |
| cumulative cases @ 09-27 | 8 020 | **8 166** | 8 581 | **8 067 @ 09-26** (≈8 123 @ 09-27 at the week's rate) |
| new deaths | 156 | **243** | 364 | **202 over 7 days** (28.86/day → ≈231 over 8) |
| cumulative deaths @ 09-27 | 3 859 | **3 942** | 4 164 | **3 901 @ 09-26** (≈3 930 @ 09-27) |

**Verdict.** Every outcome fell comfortably inside the 90 % bands, and deaths were almost exactly on
the median (231 against 243, −5 %). **Cases came in 9.4 % below the median.** The direction of the
prior run's call — a genuine decline — was right, and the regime it assigned the highest probability
(`continued_trend`, 0.86 at +1) is what happened. Its spillover forecast also held: no neighbour
recorded an importation, against a prior `ANY(imported, +1)` of 0.156.

**Three changes made as a direct result.**

1. **The week-centring correction (§3.0).** The 9.4 % case miss is almost exactly the `exp(3|r|)`
   bias of treating a week average as a day-0 level. Correcting it is the single largest change in
   this run and it removes a systematic, repeatable error rather than a one-off.
2. **The late-reporting deliverable was rebuilt from an explicit delay distribution (§3.5)**, with
   the cohort denominator corrected to the *eventually-reported* cohort and the death cohort keyed
   to *date of death*. The previous construction conflated the never-reported share with the delay
   and used the case-to-death lag in place of the death-to-report delay.
3. **The hand-set `S_LAG` attenuation of the death regimes was removed (§3.2)**, because the
   `W_SAME` blend already carries the lag structurally; keeping both double-counted it.

Two things were deliberately **not** changed: the mean-reversion discipline of centring each
component between its 7-day and 14-day rates (§2.2), which has now been vindicated three runs
running; and the +42 % margin of the spillover aggregate over its own frequency benchmark (§3.3),
which is held at the prior run's level rather than widened on the Sud Ubangi news, because the one
published external spillover model has demonstrably over-predicted.

---

## 6. Self-check summary

`python3 forecasts/all/scripts/validate_2026-09-29.py` → **ALL 1 212 ASSERTIONS PASS**, covering:

* **the shared frame re-derived from the repository** — the anchor as the latest date the CSV
  reports either metric (2026-09-26 = 8 067/3 901), the anchor week's increments (395/202) and the
  previous week's (472), the four horizon dates as the first four Sundays strictly after
  `forecast_date`, `days_from_anchor` recomputed from those dates, `current_week_ending` as the
  latest Sunday on or before `forecast_date`, and `horizon_week_ending = current_week_ending + 7k
  = horizon_date` at every +k;
* **Numbers** — exact header (19 quantile columns), 16 rows, `country = DRC`, ascending intervals on
  every row, non-negative integers, `cumulative ≥ anchor`, cumulative non-decreasing across
  horizons at every quantile, **`+1` cumulative = anchor + `+1` new at every one of the 19
  quantiles**, cumulative 90 % widths strictly widening, relative new-case 90 % widths strictly
  widening, cumulative **and** marginal CFR inside 0.330–0.548 at every horizon, and the median
  per-day path strictly falling and below the anchor-week rate;
* **Turning points** — exact header, 40 rows, four regimes summing to 1.00,
  `continued_trend + any_substantial_change = 1`, `any = plateau + peak_decline + reacceleration`,
  every value strictly interior, exactly 2 dp, death `any` ≤ case `any` at every horizon, and the
  declining-median coherence pair (`continued + peak_decline > 0.50`,
  `reacceleration < continued_trend`) for **both** metrics at every horizon;
* **Spillover** — exact header, 80 rows, `source_countries = DRC`, the exact nine-country neighbour
  set plus `ANY_NEIGHBOUR`, non-decreasing across +1…+4 for both events, `local ≤ imported`,
  `max p_i ≤ ANY ≤ min(1, Σ p_i)`, `ANY = 1 − ∏(1−p_i)` reproducible from the published 3-dp values
  to within 0.0015, and exactly 3 dp;
* **Underreporting** — exact header, 6 rows, **no horizon or days_from_anchor columns**, ascending
  intervals, `underreporting_rate = 1 − reporting_rate` and `underreporting_factor =
  1/reporting_rate` at the **reversed** quantile positions (all 19, both metrics), no quantile at
  1.0, case rate below death rate, implied true CFR inside the BDBV band, 3 dp for rates and 2 dp
  for the factor;
* **Late reporting** — exact header, 18 rows, `horizon = 0` for `unreported_this_week` with
  `horizon_week_ending = current_week_ending`, fractions in [0,1] at 3 dp, ascending intervals,
  `still_unreported` non-increasing in k **at every one of the 19 quantile levels**,
  `still_+1 ≤ unreported_this_week` at every quantile, the median identity
  `u0 = Σ late_+k + still_+4` within 0.02, the **exact** scenario identities re-derived
  independently in the validator to 1e-9, and every implied share
  `reporting_rate × (1 − still_+k)` bounded by the ever-reported rate;
* **cross-deliverable** — identical `forecast_date` and `anchor_date` across all five CSVs,
  identical `(horizon, days_from_anchor, horizon_date)` triples across numbers / turning points /
  spillover, late-reporting horizon weeks matching the horizon dates, and `still_+4` strictly below
  the never-reported share for both metrics.

## 7. Headline changes versus the 2026-09-22 run

| quantity | 2026-09-22 | **2026-09-29** |
|---|---|---|
| anchor | 7 672 / 3 699 @ 09-19 (from INSP) | **8 067 / 3 901 @ 09-26 (from the CSV)** |
| complete-week national rate | 67.43/day | **56.43/day (−16.3 %)** |
| national sample throughput | 376.3/day (−30.2 %) | **414.4/day (+10.1 %)** |
| national positivity | 17.92 % (rising) | **13.58 % (falling)** |
| verdict on the decline | half artefact | **laboratory-corroborated** |
| anchor rate r / Rt | −0.0185 / 0.74 | **−0.0222 / 0.695** |
| +4 cumulative cases (median) | 9 282 @ 10-18 | **9 275 @ 10-25** |
| +4 cumulative deaths (median) | 4 489 | **4 517** |
| +4 weekly-new cases (median) | 352 | **252** |
| median change over 4 weeks | −25 % | **−36 %** |
| cases `any_substantial_change` +4 | 0.58 (plateau 0.36) | **0.54 (plateau 0.36)** |
| `ANY_NEIGHBOUR` imported +4 | 0.491 → 0.445 (10 neighbours incl. Kenya) | **0.401 (9 land neighbours; Kenya removed)** |
| top neighbour | South Sudan 0.162 | **South Sudan 0.142** (Uganda 0.139) |
| largest spillover mover | Rwanda −37 % | **CAR +13 % (the only riser)**; Rwanda −24 % |
| case reporting rate | 0.545 | **0.580** |
| death reporting rate | 0.610 | **0.648** |
| `unreported_this_week` cases / deaths | 0.596 / 0.584 | **0.689 / 0.317** (definition corrected) |
