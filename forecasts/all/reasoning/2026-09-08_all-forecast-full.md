# Combined forecast set — 2026 Bundibugyo virus disease outbreak (DR Congo; Uganda post-declaration)

**Run date `forecast_date` = 2026-09-08** (Tuesday) · **anchor 2026-09-05** · single pass, one shared frame, five CSVs

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-09-08_full.csv` | 32 (16/country) |
| Turning points | `forecasts/all/turning_points/2026-09-08_full.csv` | 80 (40/country) |
| Spillover | `forecasts/all/spread/2026-09-08_full.csv` | 88 (8×10 neighbours + 8 ANY) |
| Underreporting | `forecasts/all/underreporting/2026-09-08_full.csv` | 12 (6/country) |
| Late reporting | `forecasts/all/future_underreporting/2026-09-08_full.csv` | 36 (18/country) |

Code: `forecasts/all/scripts/diagnostics_2026-09-08.py` (evidence extraction and verification, writes nothing),
`forecasts/all/scripts/all_forecast_2026-09-08.py` (the model; seed 20260908, 200 000 draws),
`forecasts/all/scripts/validate_2026-09-08.py` (self-check; **950 assertions, all pass**).

> **Headline of this run: the two-week decline has reversed.** Organic daily confirmations went
> 91.3 → 80.1 → 73.7 → **84.0** per day. The reversal is *not* national but **compositional**: Ituri
> (61 % of incidence) is flat, and the whole of the increase is the **extension provinces**, driven by
> **North Kivu, which went 15.4 → 27.3 confirmations/day while its test positivity rose 9.3 % → 18.1 %
> on 17 % fewer samples**. A rise in notifications accompanied by a near-doubling of positivity on a
> *narrower* testing net cannot be a testing artefact; if anything it understates the true move. All
> five deliverables turn on this one read.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (through 2026-09-05) | national cumulative confirmed cases/deaths, daily — the anchor and every growth fit |
| `data/spread-summaries/spread_summary.json` (77 records; INSP sitreps n° 001–114, Africa CDC briefs) | daily national **and provincial** new confirmations, community vs intra-CTE death split, affected health zones, Uganda status |
| `data/npi-summaries/npi_summary.json` (167 records) | daily provincial laboratory throughput and positivity; points of entry/control |
| `data/context-summaries/context_summary.json` (215 records) | contact follow-up, alert flow and verification, POE completeness, bed occupancy, security, care-seeking |
| `data/pharma-summaries/pharma_summary.json` (90 records) | confirms **no BDBV vaccine or therapeutic with in-window efficacy** (§2.4) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv` | Uganda 20 cases / 2 deaths, snapshot 2026-07-28 |

**No outbreak figure in this run comes from the web or from memory.** Nothing was read from
`forecasts/<target>/` (the single-target sibling arm).

### 1.2 External sources — **method and parameters only**

| parameter / method | value | source |
|---|---|---|
| Generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690) | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 |
| R from growth rate, R = 1/M(−r) → (1+r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| BDBV CFR band **40 % – 54.8 %** | 17/43 acute-phase confirmed (Bundibugyo 2007) and 34/62 (Isiro 2012) | MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72; Kratz et al., *PLOS ONE* 2015;10:e0129333 |
| Recent-seven-increment flat baseline is the **best point forecast for cases**; recalibrated Bayesian best for deaths; ensemble weight ≈ 0.8–0.9 on the baseline for cases, 0.5–0.6 for deaths; Gompertz worst-calibrated at every horizon; **21 d** the longest routine operational horizon | rolling-origin evaluation on this outbreak | Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159 |
| Occurred-but-not-yet-reported / right-truncation nowcasting; delay distributions are **non-stationary** and can "create a misleading impression of declining trends" | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002; epinowcast `baselinenowcast` |
| Importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |

### 1.3 Data-quality reconciliation performed before anything was forecast

Three independent reconciliations, all executed in `diagnostics_2026-09-08.py`:

1. **Provincial sums reproduce the national anchor exactly, for both metrics.** Ituri 5 326 + North Kivu 1 000 + Haut-Uélé 249 + Tshopo 22 + South Kivu 3 + Bas-Uélé 4 = **6 604** = the CSV cumulative at 2026-09-05. Deaths 2 398 + 659 + 105 + 9 + 1 + 3 = **3 175**. Asserted in code (`assert sum(PROV_0905.values()) == cases[ANCHOR]`).
2. **The sitrep chain reproduces the CSV daily deltas exactly for all 13 days 2026-08-24 … 09-05** — 72, 57, 81, 69, 82, 96, 59, 86, 64, 92, 94, 86, 82 — **0 mismatches, so no data repair was required this run** (unlike the 22 July retrospective reconciliation still carried in `RETRO`).
3. **The death chain reconciles by route for all six days of the cohort window**: community post-mortem swab + intra-CTE = CSV delta, every day (43+14=57, 25+7=32, 24+9=33, 17+6=23, 30+9=39, 32+9=41).

Where INSP (national MoH institute) and Africa CDC / WHO differ on a date, INSP/WHO are taken as
authoritative over the aggregator and reconciled on matching dates; in this window Africa CDC
corroborates INSP on every provincial figure used.

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-09-08** | run context |
| **Affected countries** | **DRC only** | DRC active: **61 of 151 health zones (40.4 %)**, 246 of 3 104 health areas, six provinces (Ituri 28/36, North Kivu 16/34, Haut-Uélé 6/13, Tshopo 7/23, South Kivu 1/34, Bas-Uélé 3/11); **Kayna (North Kivu) newly affected 4 September**. **Uganda is outside the affected set**: `spread_summary.json` records `status = ended`, last confirmed case **2026-06-21**, outbreak **declared over by Uganda MoH on 2026-07-28**, all 831 listed contacts completed 21-day follow-up, **0 contacts under follow-up**, and Africa CDC retains Uganda "only as a historical continental total … excluded from DRC operational indicators". The rule "a contained-but-not-closed chain still counts" does not apply — Uganda's chain is **closed**. France ended; Germany medevac-only, excluded. |
| `anchor_date` | **2026-09-05** (shared by both countries) | §1.3 |
| DRC anchor | **6 604 cases / 3 175 deaths** (crude CFR **48.08 %**) | triple-verified |
| Uganda anchor | **20 cases / 2 deaths** | Uganda snapshot 2026-07-28; **no in-repo source records any change through 2026-09-05**, so 20/2 is carried to the shared anchor without inventing anything. One shared `anchor_date` keeps the column byte-identical across all five CSVs. |
| Reporting week | **ends Sunday** — verified: 2026-08-16/23/30 and 2026-09-06 are Sundays | |
| Horizons | `+1` **2026-09-13** (8 d), `+2` **2026-09-20** (15), `+3` **2026-09-27** (22), `+4` **2026-10-04** (29) | the next four Sunday week-endings **on/after** `forecast_date`. `+0` = `anchor_date`, so the first window is 8 days and +2…+4 are clean 7-day windows. |
| `current_week_ending` | **2026-09-06** | the anchor (Saturday 09-05) is **one day short** of it → **6 of 7 days in hand**. This is the largest structural change from the 2026-09-01 run (which had 7/7) and it drives §3.5. |
| **Neighbour set (10)** | **Uganda**, South Sudan, Rwanda, Central African Republic, Republic of the Congo, Burundi, Kenya, Tanzania, Zambia, Angola | the nine land-border countries of the specified frame **plus Uganda**, which moved from the affected set to the neighbour set on 2026-07-28 and stays there. `source_countries = DRC`. Row structure matches the established schema (88 rows). |
| Reported countries | DRC **and** Uganda in numbers / turning points / underreporting / late reporting | the task asks for cross-border Uganda. Uganda's rows are a **post-declaration re-introduction watch**: its numbers forecast *is* its re-importation hazard, which is the same quantity as its spillover `imported_case` probability — one number used three times, exactly (§4.5). |

### 2.1 Current growth — the read all five deliverables lean on

Weekly reported confirmed counts (week ending Sunday), with the eight documented
retrospective/batch components removed to give "organic" notifications:

| w/e | 07-12 | 07-19 | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | **09-06\*** |
|---|---|---|---|---|---|---|---|---|---|
| reported new cases | 339 | 460 | 839 | 540 | 579 | 640 | 563 | 516 | **504** |
| organic new cases | 339 | 460 | 567 | 535 | 579 | 639 | 561 | 516 | **504** |
| **organic cases/day** | 48.4 | 65.7 | 81.0 | 76.4 | 82.7 | **91.3** | 80.1 | 73.7 | **84.0** |
| organic new deaths | 198 | 248 | 296 | 239 | 306 | 367 | 302 | 270 | **225** |
| **organic deaths/day** | 28.3 | 35.4 | 42.3 | 34.1 | 43.7 | **52.4** | 43.1 | 38.6 | **37.5** |
| organic deaths/cases | 0.584 | 0.539 | 0.522 | 0.447 | 0.528 | 0.574 | 0.538 | 0.523 | **0.446** |

\* 6 of 7 days (31 Aug – 5 Sep), so the rate is per-day and comparable; the *level* is right-truncated.
**The cohort window 31 Aug – 5 Sep contains no documented harmonisation at all** — its 504
confirmations are entirely organic, so the rise cannot be attributed to a batch.

Log-linear least squares on log organic daily incidence, Rt from R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | ×/week | Rt |
|---|---|---|---|---|---|---|---|---|
| 10 d | **+0.0171** | 0.0187 | ×1.127 | 1.28 | −0.0242 | 0.0272 | ×0.844 | 0.67 |
| 12 d | **+0.0225** | 0.0142 | ×1.171 | 1.38 | −0.0069 | 0.0207 | ×0.953 | 0.90 |
| **14 d** | **+0.0191** | 0.0104 | ×1.143 | **1.32** | −0.0032 | 0.0151 | ×0.978 | 0.95 |
| 17 d | +0.0123 | 0.0085 | ×1.090 | 1.20 | −0.0079 | 0.0105 | ×0.946 | 0.88 |
| 21 d | +0.0017 | 0.0064 | ×1.012 | 1.03 | −0.0142 | 0.0073 | ×0.906 | 0.80 |
| 28 d | −0.0049 | 0.0047 | ×0.966 | 0.93 | −0.0163 | 0.0050 | ×0.892 | 0.77 |
| 35 d | −0.0002 | 0.0035 | ×0.998 | 1.00 | −0.0078 | 0.0037 | ×0.947 | 0.89 |
| 42 d | +0.0004 | 0.0025 | ×1.003 | 1.01 | +0.0001 | 0.0030 | ×1.001 | 1.00 |

**The case fits have flipped sign from last run at every window out to 17 days**, and the 14-day
estimate (+0.0191, s.e. 0.0104) is now nearly 2 s.e. above zero. **The death fits have not** — every
window from 10 to 35 days remains negative. That divergence is the central forecasting problem of
this run, and it is *expected*, not contradictory: confirmed deaths lag confirmed cases, so a case
surge mechanically depresses the contemporaneous death/case ratio (0.523 → **0.446**) before it
raises the death count. The model handles it explicitly with a 76 %/24 % same-day/7-day-lagged
death construction (§3.1).

### 2.2 Composition — the whole of the reversal is the extension, and the laboratory data confirm it

INSP daily provincial confirmations (`spread_summary.json`):

| component | w/e 08-16 | w/e 08-23 | w/e 08-30 | **31 Aug–5 Sep** | r (6 d) | ×/week | Rt |
|---|---|---|---|---|---|---|---|
| **Ituri** | 70.9/d | 56.9/d | 51.6/d | **51.7/d** | **+0.0002** | ×1.002 | 1.00 |
| **extension** (NK + Haut-Uélé + Tshopo + Bas-Uélé) | 20.7/d | 23.3/d | 22.1/d | **32.3/d** | **+0.0612** | ×1.535 | **2.23** |
| *of which* **North Kivu** | — | 17.3/d | 15.4/d | **27.3/d** | **+0.0956** | ×1.953 | 3.22 |
| *of which* Haut-Uélé | — | 5.9/d | 5.9/d | **4.5/d** | — | — | — |
| **national** | 91.6/d | 80.2/d | 73.7/d | **84.0/d** | +0.0211 | ×1.159 | 1.36 |

Ituri: 5 016 → 5 326 (310 in 6 d). North Kivu: 836 → 1 000 (164 in 6 d: 32, 20, 25, 25, 31, 31).

**The laboratory control is decisive** (`npi_summary.json`, samples and positives per province per day):

| province | 25–30 Aug | 31 Aug – 5 Sep | verdict |
|---|---|---|---|
| Ituri | 281.0 samples/d, 17.79 % positive | 298.2 samples/d, **17.33 %** | +6 % testing, positivity flat → Ituri genuinely **plateaued** |
| **North Kivu** | 181.5 samples/d, **9.27 %** | **150.8 samples/d, 18.12 %** | **−17 % testing, positivity ×1.95 → the rise is real and probably understated** |
| Haut-Uélé | 20.2 samples/d, 31.40 % | 24.5 samples/d, **18.37 %** | +21 % testing, positivity halved → genuine easing |
| **NATIONAL** | 489.3 samples/d, 15.12 % | 481.8 samples/d, **17.40 %** | flat throughput, rising positivity → ascertainment **falling** as incidence rises |

This is the cleanest possible discrimination between a real turn and a reporting artefact, and it
runs the opposite way from a surveillance-driven inflation: more cases found per test, on fewer
tests. It is also why §3.4's *case* reporting rate falls this run.

**Provincial marginal CFR, 31 Aug – 5 Sep**: Ituri 124/310 = 0.400, **North Kivu 93/164 = 0.567**,
Haut-Uélé 8/27 = 0.296. Cumulative provincial CFR at anchor: Ituri 45.0 %, **North Kivu 65.9 %**,
Haut-Uélé 42.2 %, Tshopo 40.9 %, Bas-Uélé 75.0 %. Because North Kivu is both the growing component
*and* the highest-CFR component, the national CFR must **drift up** as its share rises — hence
`CFR_DRIFT = +0.004` per horizon in §3.1.

### 2.3 Qualitative frame — what pushes each way

**Upward.** North Kivu at 16/34 health zones with Kayna newly affected 4 Sep, and its new cases
spread across 8–10 zones per day (Butembo, Beni, Biena, Katwa, Kyondo, Masereka, Lubero, Mabalako
on 5 Sep) — a broad front, not one cluster. WHO external sitrep 15 (data to 23 Aug) already recorded
Nord-Kivu confirmed cases +32.5 % and deaths +15.1 % between the 21-day periods 13 Jul–2 Aug and
3–23 Aug, its share of new cases rising 12.9 % → 17.6 %. Contact elicitation remains structurally
broken: Africa CDC states on 31 Aug that although the published follow-up rate improved to
**88.0 %**, "contact listing and the contact-per-case ratio remain lower than expected" — about
**8 contacts listed per case against a target of 40–60**, i.e. a true contact-tracing rate of
**17.7–26.5 %** of expected. Tshopo could not open a ring around its 20th, 21st or 22nd confirmed
case (community resistance; **no usable address** for two of them). Bas-Uélé contact follow-up
**70.4 %**, **0 %** of its suspected cases investigated within 24 h, IPC assessment scores of
7.5–47 % and still no compliant treatment centre or ambulance.

**Downward.** Ituri, 61 % of incidence, has been flat or falling for four weeks on a stable and
slightly widening testing net. Haut-Uélé eased on both counts. Response capacity is being added
where the growth is: medicines and nutritional inputs to the newly affected Manguredjipa and Biena
zones (28–29 Aug), medicines to Mabalako (29 Aug) and Musienene (5 Sep), a new CTE under
construction at Mangala in Ituri (site levelling from 2 Sep), isolation sites and a high-capacity
treatment centre under construction in Tshopo.

**Reporting-artefact risk, both directions.** The alert flow is violently unstable —
1 628 → 2 445 (+50.2 %) → 1 705 (−30.3 %) → 2 610 (+53.1 %) → 1 792 (−31.3 %) → 2 144 (+19.6 %) →
1 628 (−24.1 %) — with INSP itself stating on 31 August that "this evolution requires a
verification of the completeness and of the temporal scope of the reporting", and Africa CDC calling
the 50.2 % spike a matter for **urgent data-quality verification**. Alert verification ran 84.1–99.0 %;
national POE reporting completeness **fell 86.3 % → 78.9 %** on 4 September; South Kivu transmitted
no alert data at all on 3 and 5 September; North Kivu's IPC reporting covered only **7 of 15**
health zones (46 %). This is the principal reason the intervals are wide rather than the medians moved far.

### 2.4 No pharmaceutical brake is assumed

Every one of the 9 recent `pharma_summary.json` records is logistics or supportive care — medicine
and nutritional-input deliveries, CTE construction, case-management input packing, PPE — plus a
**polio** vaccination campaign in Tshopo (2 Sep) and preventive treatment of three frontline
providers in Tshopo (4 Sep). **No licensed BDBV vaccine or therapeutic exists** (rVSV-ZEBOV/Ervebo
and the licensed mAbs are Zaire-specific and are not cross-protective against Bundibugyo virus), and
no in-repo record claims one. Accordingly **no pharmaceutical-driven decline is built into any of the
five deliverables**; the only modelled brakes are non-pharmaceutical (isolation, contact tracing,
safe burial) and the soft reporting ceiling `CAP_MED = 250/day`.

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, with the extension's rate relaxing toward a
common long-run rate (a 6-day-old surge at Rt 2.23 cannot persist for a month):

```
λ_I(t) = 51.6667 · exp(r_I t)                                          Ituri
λ_E(t) = 32.3333 · exp(∫ r_E(s) ds),  r_E(t) = r_∞ + (r_E0 − r_∞)e^{−t/τ}   extension
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}                    soft reporting ceiling
```

with `r_I ~ N(−0.0020, 0.0150)` truncated [−0.045, +0.030] (the Ituri 6-day/13-day bracket
+0.0002/−0.0074), `r_E0 ~ N(+0.0205, 0.0200)` truncated [−0.030, +0.062] (the extension bracket
+0.0612/+0.0252, shaded hard toward the 13-day figure because the 6-day figure rests on one week),
`r_∞ ~ N(+0.0040, 0.0130)`, `τ ~ U(8, 24) d`, `cap ~ logN(log 250, 0.34)`.
Incidence-weighted anchor rate **r = (51.6667·(−0.0020) + 32.3333·(+0.0205))/84 = +0.00666/day**
= **×1.048/week, Rt = 1.105** — between the 13-day component blend (+0.0037) and the 14-day fit
(+0.0191), i.e. it takes the reacceleration seriously without extrapolating one week of it.

A change point occurs with probability **0.56** at `t ~ U(0.5, 21) d`, in three branches:
**consolidation 0.24** (both rates −0.024: Ituri's plateau converts to decline and North Kivu is
absorbed, as Katwa/Beni were in July), **North Kivu escalation 0.22** (Ituri +0.008, extension
+0.032), **Ituri rebound 0.10** (Ituri +0.022, extension +0.004).

Deaths per draw = `CFR · Σ_t [0.760·λ(t) + 0.240·λ(t−7)]`, with the 0.760/0.240 split **measured**
from the cohort window (171 community post-mortem swab + 54 intra-CTE = 225; community share
**76.0 %**, up from 63.3 %) — community-swab deaths are confirmed the same day the case is, so only
the intra-CTE quarter carries the ~7-day case-to-death reporting lag. `CFR ~ N(0.466, 0.055)`
truncated [0.330, 0.660], plus `+0.004` per horizon for the rising North Kivu share (§2.2).
Reporting noise: negative-binomial overdispersion (k = 30 cases, 22 deaths), routine retrospective
add-on ×1.008/×1.015, a lumpy-harmonisation event (p = 0.16/0.19, +0.8–7.0 %), and model-immaturity
inflation of 0/3.5/7.5/12.5 % of log-scale SD at +1…+4.

### 3.1 Numbers — 16 rows/country

Median path (`new` is per weekly window; +1 spans 8 days):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | 673 | 84.1 | **7 277** | 312 | 39.0 | **3 487** | 0.4792 | 0.4636 |
| +2 | 7 d | 608 | 86.9 | **7 885** | 283 | 40.4 | **3 770** | 0.4781 | 0.4655 |
| +3 | 7 d | 624 | 89.1 | **8 509** | 293 | 41.9 | **4 063** | 0.4775 | 0.4696 |
| +4 | 7 d | 636 | 90.9 | **9 145** | 302 | 43.1 | **4 365** | 0.4773 | 0.4748 |

**Arithmetic.** Cumulative is the anchor plus the running sum of the *median* weekly-new, exactly:
6 604 + 673 = 7 277; + 608 = 7 885; + 624 = 8 509; + 636 = 9 145. Deaths: 3 175 + 312 = 3 487;
+ 283 = 3 770; + 293 = 4 063; + 302 = 4 365. Both cumulative floors are enforced at every quantile
(`cumulative ≥ anchor`). Every cumulative CFR (0.4792 → 0.4773) and every marginal CFR
(0.4636 → 0.4748) lies inside the BDBV band **0.400–0.548**, and the marginal ratio **rises**
across the window — the mechanical signature of the North Kivu share growing (§2.2) — while the
cumulative ratio drifts gently down because the surge's deaths have not yet all landed.

**A rising, decelerating median.** 84.1 → 90.9 confirmations/day, i.e. **+8 % over four weeks**, not
the +15.9 %/week the 6-day extension rate would imply. This is the damping doing its work: no
turning point is imposed (§3.2 does not support one), but the surge is not extrapolated either.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each literature
baseline within this run's own predictive distribution — the calibration check that decides whether
the median is defensible):

| baseline | +4 cum cases | percentile |
|---|---|---|
| flat 7-increment baseline, 80.43/d (medRxiv's best point forecast for cases) | 8 936 | 28.2 % |
| 28-day fit r = −0.0049 | 8 875 | 24.1 % |
| flat 6-day organic, 84.0/d | 9 040 | 35.7 % |
| medRxiv ensemble, w = 0.85 on the baseline | 9 075 | 38.2 % |
| 21-day fit r = +0.0017 | 9 101 | 40.1 % |
| 13-day component blend r = +0.0037 | 9 175 | 45.7 % |
| **this run's median** | **9 145** | **43.4 %** |
| 14-day fit r = +0.0191 | 9 859 | 84.8 % |

Six of the seven baselines fall between the 24th and 46th percentiles, straddling the median: the
distribution neither dismisses the flat baseline the literature favours nor extrapolates the 14-day
fit. Deaths: the flat 37.71/day death baseline lands at **31.4 %**, the 21-day death fit (−0.0142) at
7.9 % — the death series is the one this run deliberately declines to follow down, because §2.1
attributes its softness to the case-to-death lag rather than to a genuine turn.

**Intervals** are banded on the cumulative *increment* and widen monotonically with horizon
(90 % cumulative-case width 580 → 805 → 1 197 → 1 844). At +1 the 90 % band on new cases is
483–910, **63 % of the median** — deliberately wide for a one-week-ahead figure, and justified by
the 0.568 `unreported_this_week` of §3.5 and by the alert-flow instability of §2.3. All values are
non-negative integers.

**Uganda (16 rows).** Outbreak declared over; the forecast is a **re-introduction watch**. Weekly
re-importation hazard from a Laplace estimate on the realised silent period, scaled to current
source intensity: last confirmed case 2026-06-21, **76 silent days = 10.9 weeks**, so
`0.5/(10.9+1) = 0.04217`/week; DRC averaged 73.11 confirmed/day over that period against 84.0 now,
an intensity scale of **1.149** → **h = 0.04845/week**. Cumulative
`P(≥1 new confirmed case) = 1 − (1−h)^{days/7}` = **0.0552 / 0.1010 / 0.1445 / 0.1860**. Medians and
both 50 % bounds therefore stay at 20/2; the 95th percentile carries **+1 case** at every horizon
(p ≥ 0.05) and **+1 further case** at +3/+4 where `p × P(cluster ≥ 2) = p × 0.450 ≥ 0.05`.
**Flagged honestly:** the strict 95th percentile for *deaths* is 0 at every horizon
(`p × P(≥1 death | importation) = p × 0.451 < 0.05`); it is floored at 1 rather than collapsed to
zero, so that a rare event is not published as impossible. Cluster-size prior
{1:0.55, 2:0.22, 3:0.12, 5:0.08, 9:0.03} is the realised Uganda experience (15 imported → 5 local,
one 2-case and one 3-case household chain) with a small tail for a missed chain.

### 3.2 Turning points — 40 rows/country

Regimes are classified on the **latent** path (before reporting noise, so that a harmonisation batch
cannot be misread as a turn), by the **net** change of the weekly growth factor at the **endpoint**
of +k against now — `ḡ_k = (λ(t_k)/λ(0))^{7/t_k}` versus `g_now = exp(7·r_pre)`, with a ±7 %
tolerance band (`|log(ḡ/g_now)| ≤ log 1.07` → `continued_trend`). Up-then-down therefore scores as
`plateau` or `peak_decline` by where it *ends*, never by the extreme touched.

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 | 0.84 | 0.03 | 0.06 | 0.07 | **0.16** |
| +2 | 0.79 | 0.05 | 0.07 | 0.09 | **0.21** |
| +3 | 0.69 | 0.08 | 0.10 | 0.13 | **0.31** |
| +4 | 0.62 | 0.11 | 0.11 | 0.16 | **0.38** |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.88 | 0.01 | 0.07 | 0.04 | **0.12** | ≤ 0.16 ✓ |
| +2 | 0.84 | 0.03 | 0.07 | 0.06 | **0.16** | ≤ 0.21 ✓ |
| +3 | 0.75 | 0.05 | 0.10 | 0.10 | **0.25** | ≤ 0.31 ✓ |
| +4 | 0.66 | 0.08 | 0.12 | 0.14 | **0.34** | ≤ 0.38 ✓ |

Death regimes are attenuated by a maturity factor **0.65 / 0.80 / 0.89 / 0.95** and capped at
0.95 × the case value at the same horizon, because 24 % of confirmed deaths carry a ~7-day lag, so a
regime change visible in cases is only partly visible in deaths by the same week-ending. All four
regimes sum to exactly 1.00 at 2 dp; `continued_trend + any_substantial_change = 1` by construction;
every value is interior (a 0.01 floor, so no regime is declared impossible).

**Why `peak_decline` (0.16) exceeds `reacceleration` (0.11) at +4 even though the median grows.**
These are not the same statement. The median grows because the *central* path keeps the current
positive rate while damping; but the *downside* is more probable than the upside because Ituri
carries 61 % of incidence and has been flat-to-falling for four weeks, and because the consolidation
branch (p = 0.24) reproduces exactly what happened to Katwa and Beni in July. The upside needs North
Kivu's 6-day rate to persist. Crucially, `continued_trend + reacceleration = 0.73` at +4 — nearly
three-quarters of the mass on "growth continues or accelerates" — which is what a growing median
requires (§4.1). Values are non-monotone-permitted; here they rise with horizon, as regime
uncertainty should.

**Uganda** (outbreak closed, so a "regime change" is a re-introduction): `reacceleration = 0.70·p`,
`plateau = 0.30·p` with `p` the §3.1 hazard, `peak_decline` floored at 0.01. Cases `any` =
**0.07 / 0.11 / 0.15 / 0.20**, deaths `any` = **0.04 / 0.05 / 0.08 / 0.10** (scaled by
`P(≥1 death | importation) = 0.451`), death ≤ case at every horizon ✓.

### 3.3 Spillover — 8 rows/neighbour + 8 ANY = 88 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's median path, not chosen**: because
that path now *rises* at +0.00666/day the exportation hazard is back-loaded, so
`∫₀^t e^{0.00666s}ds / ∫₀²⁹ e^{0.00666s}ds` = **0.257 / 0.493 / 0.741 / 1.000** (elapsed time alone
would give 0.276/0.517/0.759). Two detection-speed profiles bracket it: **F_fast =
0.300/0.545/0.775/1.000** where readiness is documented in-repo, **F_slow = 0.215/0.445/0.710/1.000**
where confirmation would be delayed. `local_transmission(+k) = imported(+k) · c_i · τ_k` with
**τ = 0.24/0.45/0.62/0.75**, the fraction of a 15.3-day serial interval's onward-generation-detection
time elapsed by each horizon.

| neighbour | p(imported,+4) | c_i | profile | p(local,+4) | evidence, and change from 2026-09-01 |
|---|---|---|---|---|---|
| **Uganda** | **0.186** | 0.30 | **const** | 0.042 | **Up from 0.173.** Mechanical: the Laplace hazard falls with the lengthening silent period (10.9 wk) but the intensity scale rises (73.11 → 84.0/day), net +7.5 %. The North Kivu surge adds the **Beni–Kasindi–Mpondwe corridor**, the highest-volume DRC–Uganda crossing, immediately adjacent to Beni/Butembo where the growth is; Ituri's Mahagi/Aru/Ariwara corridors persist (Africa CDC repeats the sustained-readiness warning). Against: 0 contacts under monitoring, outbreak over since 28 Jul, four laboratories incl. two mobile at Bwera and Arua with <24 h turnaround → `c_i = 0.30` (demonstrated onward transmission, 5 local from 15 imported, but fast detection). |
| **South Sudan** | **0.146** | 0.38 | slow | 0.042 | **Flat (0.146).** Its driver *eased* — Haut-Uélé 5.9 → **4.5**/d with positivity 31.4 % → **18.4 %** on 21 % more testing — but that is offset by national intensity and by continuing ascertainment loss on the frontier: a body **released by security before swabbing** at the Magambe point of control (Isiro), a validated live suspected case **refusing transfer** there, and Haut-Uélé absent from INSP's IPC/risk-communication/logistics sections on 3–4 Sep. Weak detection cuts both ways → F_slow, highest `c_i`. |
| **Rwanda** | **0.098** | 0.20 | fast | 0.015 | **Up from 0.078, +26 % — the largest increase of the ten.** North Kivu *is* this run's engine: 15.4 → 27.3/d, positivity 9.3 % → 18.1 % on 17 % **less** testing, 16/34 zones affected, **Kayna newly affected 4 Sep** (Lubero territory, on the Goma–Butembo axis). Goma borders Rwanda directly. Against: Goma's own health-zone episode is `ended` (last case 25 May) and Rwanda completed a repeat readiness assessment → F_fast, low `c_i`. |
| **Central African Republic** | **0.064** | 0.36 | slow | 0.017 | **Down marginally from 0.065.** Bas-Uélé static at 4 cases / 3 deaths with no new zone — but it remains the weakest province on every indicator: contact follow-up **70.4 %**, **0 %** of suspected cases investigated within 24 h, no POE report transmitted at all on 4 Sep, no compliant treatment centre or ambulance, and IPC assessment scores of **7.5 %, 14 %, 21.3 %, 30.2 %, 39.5 %, 40 %, 47 %**. CAR completed a repeat readiness assessment and the Bangui corridor meeting, but a framework does not yet change detection speed → F_slow. |
| **Republic of the Congo** | **0.034** | 0.28 | fast | 0.007 | **Up marginally from 0.033.** Tshopo slowed to 0.5/d (3 cases in 6 d, none on 3–5 Sep) but **could not open rings around its 20th, 21st or 22nd confirmed case** — community resistance, and **no usable address** for two — so its case-finding around the Kisangani transport hub is compromised. Readiness assessment completed → F_fast. |
| **Burundi** | **0.026** | 0.26 | slow | 0.005 | **Up marginally from 0.025.** South Kivu's episode is closed (1/34 zones, 3 cases, last 29 May), but it transmitted **no alert data at all** on 3 and 5 Sep, and its Kavimvira, Kalundu Port SNCC and Baraka points of entry have **no isolation facility whatsoever**, with POE reporting completeness stuck at **55.5 %** (5 of 9) — these are precisely the Burundi/Tanzania-facing crossings. Burundi is the only one of the nine without a completed repeat readiness assessment → F_slow. |
| **Kenya** | **0.025** | 0.16 | fast | 0.003 | Up from 0.023, tracking Uganda's hazard. No border with an affected province; exposure via Uganda and the Nairobi hub; isolation units assessed, SOPs finalised, readiness assessment completed → lowest `c_i`. |
| **Tanzania** | **0.019** | 0.20 | fast | 0.003 | Up from 0.018. Lake Tanganyika/Kigoma and the Uganda border; far from active zones; readiness assessment completed with significant improvement. |
| **Zambia** | **0.007** | 0.22 | fast | 0.001 | Flat. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | **0.006** | 0.24 | fast | 0.001 | Flat. Farthest neighbour. |
| **ANY_NEIGHBOUR** | **0.479** | — | — | **0.129** | `1 − ∏(1−p_i)` computed from the published 3-dp values, so the aggregate row is exactly reproducible from the CSV. |

`ANY(imported)` = **0.155 / 0.278 / 0.385 / 0.479**; `ANY(local)` = **0.015 / 0.042 / 0.083 / 0.129**.
Bounds hold at every horizon and both events; at +4, `max p_i = 0.186 ≤ ANY = 0.479 ≤ Σp_i = 0.611`.
All values are interior with a 0.001 floor.

**Calibration against a Laplace benchmark.** Excluding Uganda, the nine other neighbours have
recorded **0 importations in 116 days = 149.1 country-weeks**, giving a Laplace rate
`0.5/150.1 = 0.003330`/country-week. Two documented scalings: **×1.450** for present intensity
(84.0 confirmed/day against the outbreak-to-date mean 6 604/114 = **57.93**/day), and a
frontier-exposure factor **measured, not asserted**. The northern frontier (Haut-Uélé + Bas-Uélé)
now runs at 4.50/d against its to-date mean of 2.22/d = **×2.03**; but this run must also price the
**eastern** frontier, which the previous runs did not need to — North Kivu now runs at 27.3/d against
its to-date mean 1 000/115 = 8.70/d = **×3.14**. Blending across the nine (Rwanda, and more weakly
Burundi/Tanzania/Kenya, front the east) gives ≈ ×2.35. So:

- frontier ×2.03: rate 0.00980/country-week → 0.3527 expected over 36 country-weeks → **P(any of nine) ≈ 0.297**
- frontier ×2.35: rate 0.01135/country-week → 0.4085 expected → **P(any of nine) ≈ 0.335**

These nine imply **0.360** (verified from the published 3-dp values), a margin of **+7 %** over the
eastern-frontier benchmark and +21 % over the northern-only one. The residual margin is held
deliberately for the three surveillance failures recorded *inside* the cohort week that no benchmark
can see: Tshopo's three un-opened rings, South Kivu's two days of zero alert transmission with no
isolation capacity at its Burundi-facing crossings, and the fall in national POE completeness to
78.9 %. Uganda's much higher realised rate is treated as **not transferable**: its importations rode
a specific Bunia → Hoima/Kampala private medical-referral corridor with no South Sudanese or Rwandan
analogue.

### 3.4 Underreporting — present-state nowcast, 6 rows/country

One reporting-rate distribution per country × metric, carried through the **same quantiles** into
`underreporting_rate = 1 − r` (quantiles reversed) and `underreporting_factor = 1/r`.

**Signals triangulated for DRC, and which way each moved this run:**

1. **Observed-vs-expected CFR — unchanged, weak, and consistent.** Crude CFR among confirmed =
   3 175/6 604 = **48.08 %** (48.36 % at the last anchor), inside the re-verified BDBV band
   40 %–54.8 % but in its upper half. The adopted pair 0.570/0.615 implies
   `CFR_true ≈ 0.4808 × 0.570/0.615 =` **44.6 %**, mid-band — the same figure the last run reached,
   so the *relative* case-vs-death gap is stable even though both levels fell.
2. **Community deaths — the strongest signal, and it deteriorated sharply.** Community deaths
   confirmed by post-mortem swab were **171 of the 225 confirmed deaths of 31 Aug – 5 Sep
   (76.0 %)**, up from **63.3 %** the week before and 56.6 % the week before that. Three-quarters of
   confirmed deaths are now found only at death, outside the care pathway — which by construction
   means more deaths are being missed entirely — and bodies keep escaping ascertainment (the
   Magambe point of control released the one body it intercepted **before it could be swabbed**,
   0 % swabbed that day, repeated in the reports of 27, 28, 29 and 30 August). → **death rate down.**
3. **Testing / laboratory — deteriorated where the epidemic is growing.** National positivity rose
   **15.12 % → 17.40 %** on flat throughput (489.3 → 481.8 samples/day); **North Kivu's net
   narrowed 17 % while its positivity nearly doubled, 9.27 % → 18.12 %**. Positivity of 17–18 % is
   far above any level consistent with saturated case-finding. Ituri held (298.2 samples/d,
   17.33 %) and Haut-Uélé improved (positivity halved), but those cover the flat components, not
   the growing one. → **case rate down.**
4. **Contact follow-up — published rate improved, true coverage did not.** The national follow-up
   rate reached **88.0 %** on 31 August, but Africa CDC states in the same brief that contact
   listing and the contact-per-case ratio "remain lower than expected": ~**8 contacts listed per
   case against a target of 40–60**, i.e. a true contact-tracing rate of **17.7–26.5 %** of
   expected. Bas-Uélé **70.4 %** with **0 %** of suspected cases investigated within 24 h.
5. **Care-seeking and access barriers.** Tshopo could not open a ring around three of its 22
   confirmed cases (resistance; no address) — a documented, quantified case-finding hole. Bas-Uélé
   still has no compliant treatment or transit centre and no ambulance, a non-functional waste zone
   and a PPE stockout at Buta. South Kivu's Kavimvira, Kalundu Port SNCC and Baraka points of entry
   have no isolation facility at all.
6. **Reporting completeness.** National POE completeness **fell 86.3 % → 78.9 %** (4 Sep); alert
   verification 84.1–99.0 % and highly volatile; South Kivu transmitted no alert data on 3 and
   5 Sep; Bas-Uélé published no POE indicator at all on 4–5 Sep; North Kivu's IPC reporting covered
   7 of 15 zones.

**Adopted (`reporting_rate`).**

| country | metric | median | 50 % | 90 % | factor (90 %) |
|---|---|---|---|---|---|
| DRC | cases | **0.570** | 0.495–0.643 | 0.392–0.735 | **1.75** (1.36–2.55) |
| DRC | deaths | **0.615** | 0.540–0.688 | 0.436–0.780 | **1.63** (1.28–2.29) |
| Uganda | cases | **0.540** | 0.437–0.628 | 0.308–0.728 | **1.85** (1.37–3.25) |
| Uganda | deaths | **0.580** | 0.477–0.672 | 0.330–0.768 | **1.72** (1.30–3.03) |

Both DRC rates fall from 2026-09-01 (cases 0.590 → **0.570**, deaths 0.640 → **0.615**), the first
time both have fallen together, because for the first time both mechanisms deteriorated at once:
the case-finding net narrowed exactly where the epidemic is growing (signal 3), and the share of
deaths found only post-mortem jumped 12.7 points (signal 2). The ratio 0.570/0.615 = **0.927**
(prior 0.922) leaves the ascertainment gap essentially unchanged, which is what a stable implied
`CFR_true` of 44.6 % requires. Intervals are **wider** than the last run (90 % case width 0.343 vs
0.335) on the alert-flow instability of §2.3. **No quantile reaches 1.0.**

**Uganda.** `reporting_rate(Uganda) ≤ reporting_rate(DRC)` is honoured at **every one of the five
quantiles** for both metrics. The substantive argument is the small-denominator blind spot: with 20
confirmed cases a single missed 3-case chain moves ascertainment from 1.00 to 0.87; active BDBV
case-finding has been stood down for ten weeks (0 contacts under follow-up); and WHO's own records
carry **1 probable case and 1 probable death** alongside the 20/2 confirmed — a documented in-repo
gap. **Countervailing evidence, recorded for transparency:** 3 525 persons tested for 20 confirmed
cases (0.57 % positivity), all 831 listed contacts completed follow-up, two mobile border
laboratories with <24 h turnaround, nationwide non-trauma-death surveillance, 18 of 20 recovered,
and a CFR of 10 % far *below* the BDBV band. On the CFR argument alone Uganda would sit *above* DRC;
the ordering is therefore imposed by specification, and the honest response is the much wider
interval (±0.21 at 90 % for cases against DRC's ±0.17).

### 3.5 Late reporting — recent-week backfill, 18 rows/country

Cohort: the week ending **2026-09-06**. Fractions are of that week's *true* cases/deaths, so
`unreported_this_week` = permanent undercount + recoverable delay, and the backfill over +1…+4
recovers only the second part.

`φ = (day-count completeness) × (occurred-but-not-yet-reported completeness)`. **The day-count
factor is 6/7 = 0.857 this run**, against 7/7 = 1.000 last run: the anchor (Saturday 09-05) is one
day short of the Sunday week-ending. This single structural fact raises DRC cases'
`unreported_this_week` from 0.470 to **0.568** with no change in reporting behaviour, and it is the
dominant term in the deliverable.

`φ_ONYR` is set to **0.885** for cases (from 0.898) and **0.820** for deaths (from 0.845). Cases:
POE completeness fell to 78.9 %, alert verification to 84.1 %, the alert flow swung ±50 % on
consecutive days with INSP itself demanding verification of "the temporal scope of the reporting",
South Kivu transmitted nothing on 3 and 5 Sep, and Bas-Uélé no POE report at all. Deaths: the
**community-death share rose to 76.0 %** and post-mortem swab is the slowest confirmation route,
with bodies additionally lost at points of control.

| country | metric | φ | ρ | reported now = φ·ρ | **u0** | recoverable (1−φ)·ρ | shape (+1…+4) | still +4 | permanent 1−ρ |
|---|---|---|---|---|---|---|---|---|---|
| DRC | cases | 0.7586 | 0.570 | 0.4324 | **0.568** | 0.1376 | 0.0956 / 0.0234 / 0.0117 / 0.0069 | **0.430** | 0.430 ✓ |
| DRC | deaths | 0.7029 | 0.615 | 0.4323 | **0.568** | 0.1827 | 0.1111 / 0.0376 / 0.0208 / 0.0132 | **0.385** | 0.385 ✓ |
| Uganda | cases | 0.6514 | 0.540 | 0.3518 | **0.648** | 0.1882 | 0.1069 / 0.0437 / 0.0233 / 0.0143 | **0.460** | 0.460 ✓ |
| Uganda | deaths | 0.6643 | 0.580 | 0.3853 | **0.615** | 0.1947 | 0.1110 / 0.0446 / 0.0247 / 0.0144 | **0.420** | 0.420 ✓ |

**Arithmetic, DRC cases:** φ = 0.857 × 0.885 = 0.7586; reported now = 0.7586 × 0.570 = 0.4324 →
`unreported_this_week = 1 − 0.4324 = 0.568`. Recoverable = (1 − 0.7586) × 0.570 = **0.1376**.
Identity: 0.568 − 0.1376 = **0.430** = 1 − 0.570 ✓.

**Shape derivation (not chosen).** Of the total shortfall 1 − φ = 0.2414, the missing calendar day
contributes 0.143 (= 1 − 6/7) and genuine ONYR delay 0.0985. The missing day is **certain** to land
in the +1 window, so `shape₁ = 0.143/0.2414 + (0.0985/0.2414)×0.25 ≈ 0.695`; the remainder decays
geometrically → **0.695 / 0.170 / 0.085 / 0.050**. For deaths the missing day is a smaller share of
a larger shortfall (0.143/0.2971 = 0.481), so the front load is lighter and the tail heavier →
**0.608 / 0.206 / 0.114 / 0.072**, which is also what the repo shows: post-mortem swab backlogs and
death harmonisations appear in almost every sitrep.

**Uganda** — conditional on a chain existing in the cohort week at all: detection would come from a
severe case presenting or a non-trauma-death alert, not from active follow-up of a known chain, so
`φ_ONYR` is much lower (0.760 cases, 0.775 deaths), backfill is slower and flatter, and intervals
are far wider.

**Quantile construction, and a defect fixed this run.** Delay-shape uncertainty is a multiplier
`m_q ∈ {0.28, 0.58, 1.00, 1.55, 2.60}` at the five quantiles, **antithetically paired** with §3.4's
reporting-rate quantiles (a slow backfill is paired with a low reporting rate). Everything is built
from one combined scale `s_q = m_q · ρ_q/ρ_med`:

```
u0(q)      = perm(q) + recov·s_q
late_k(q)  = shape_k·s_q
still_k(q) = perm(q) + s_q·(recov − Σ_{j≤k} shape_j)
```

so `unreported_this_week = Σ late_report + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly at all five
quantiles**, and `still_unreported_+4 = underreporting_rate` at every quantile by construction.
**Defect found and fixed by `validate_2026-09-08.py` during this run:** the 0.940 ceiling had been
applied to `unreported_this_week` alone, which broke the summation identity at Uganda's 95th
percentile (u0 truncated to 0.940 while its components still summed to 0.971). The ceiling is now
imposed on the **shared scale** — `s_q ≤ (0.940 − perm_q)/recov` — so all three quantities remain
built from one number and the identities hold exactly; Uganda's case `hi90` sits at 0.940 by
design, with `0.141+0.058+0.031+0.019 + 0.692 = 0.941` against `u0 = 0.940` — a 0.001 residual that
is purely the 3-dp publication rounding of five separately rounded terms (the identity is exact
before rounding, and the validator's tolerance is 0.002).

---

## 4. Cross-deliverable reconciliation

Each item below is a constraint that was *checked and, where necessary, enforced*, not an
observation made after the fact. All are asserted in `validate_2026-09-08.py`.

**4.1 Numbers ↔ turning points.** The DRC median case rate **rises** (84.1 → 90.9/day), so
`continued_trend` must dominate and `peak_decline` must stay minor. It does: `continued_trend` is
0.84 → 0.62 and never below 0.50, `peak_decline` never above 0.16, and
`continued_trend + reacceleration = 0.87 / 0.84 / 0.77 / 0.73` — three-quarters of the mass on
"growth persists or accelerates" even at +4. Both are asserted (`continued_trend ≥ 0.50`,
`peak_decline ≤ 0.25` at every horizon while the median grows). Conversely, **no turning point is
imposed on the numbers**, because §3.2 does not support one: with `any_substantial_change` only 0.16
at +1, forcing a peak into the +1 median would contradict the regime probabilities. The rising
`plateau + peak_decline` mass (0.13 → 0.27) is instead expressed as the widening *lower* half of the
numbers band — the +4 `lo90` of 8 461 sits below even the 28-day-fit baseline of 8 875.

**4.2 Numbers ↔ underreporting.** Underreporting widened this run (90 % case reporting-rate width
0.335 → 0.343) and both point rates fell, so the numbers intervals widen correspondingly: the +1
90 % band on new cases is 63 % of the median, and the +4 cumulative 90 % width is 1 844 against the
prior run's 1 418 on a comparable horizon. **The CFR path matches the case-vs-death ascertainment
gap:** §3.4's ratio 0.570/0.615 = 0.927 implies `CFR_true = 44.6 %`, and §3.1's marginal CFR runs
0.4636 → 0.4748 — above 44.6 % because reported cases are ascertained slightly *worse* than reported
deaths, which is exactly the direction the ratio < 1 requires. The rising marginal CFR and §3.2's
rising death-regime probabilities share one cause (North Kivu's 65.9 % CFR gaining share), so all
three deliverables move together rather than independently.

**4.3 Late reporting ↔ underreporting.** `still_unreported_+4` equals `underreporting_rate`
**exactly, at every quantile, for every country × metric** (DRC 0.430/0.385; Uganda 0.460/0.420) —
by construction, since the recoverable delay is fully paid out by +4 and only the permanent
undercount remains. So backfill is **never double-counted** as permanent undercount: the two
deliverables partition `unreported_this_week` (0.568 = 0.138 recoverable + 0.430 permanent for DRC
cases) rather than overlapping. The requirement `still_+4 ≥ underreporting_rate` holds with equality,
and the same-order-of-magnitude requirement trivially.

**4.4 Late reporting ↔ numbers.** `unreported_this_week` is **large** this run (0.568, up from
0.470) purely because of the 6/7 day-count. Two consequences were carried into §3.1. First, the
near-term intervals are widened (a 0 % / 3.5 % / 7.5 % / 12.5 % model-immaturity inflation plus a
16–19 % chance of a lumpy harmonisation of +0.8–7.0 %). Second — and this is the direction that
matters this run — **right-truncation means the observed 84.0 confirmations/day for 31 Aug – 5 Sep is
itself an under-estimate of that window's eventual total**, so the reacceleration read of §2.1 is
if anything conservative. The usual warning (Höhle & an der Heiden: delays "can create a misleading
impression of declining trends") applies in reverse here: there is no recent dip to read cautiously,
but the recent *rise* is understated rather than overstated, which is why the model's `RETRO_C`/
`RETRO_D` add-ons (×1.008 / ×1.015) are applied on top of the observed rate rather than the rate
being discounted.

**4.5 Spillover ↔ the rest.** Same affected set (DRC), same anchor (2026-09-05), same hotspot read.
Three explicit links: (i) the horizon profile F is *derived* from §3.1's median growth rate
(+0.00666/day → 0.257/0.493/0.741/1.000), so if the numbers path changes the spillover geometry
changes with it; (ii) the neighbour whose adjacent province is reaccelerating gets the largest
increase — **Rwanda +26 %**, the only large move, because North Kivu is the reacceleration engine of
§2.2, while South Sudan is flat because Haut-Uélé eased on both incidence and positivity; (iii)
**Uganda's `imported_case` row is numerically identical to its numbers-deliverable re-importation
hazard**, not merely consistent with it. Using the constant-hazard profile `F = days/29` gives
`1 − (1 − p₄)^{d/29} = 1 − (1 − h)^{(29/7)(d/29)} = 1 − (1 − h)^{d/7}`, so the spillover curve
**0.055 / 0.101 / 0.145 / 0.186** reproduces the §3.1 hazard 0.0552 / 0.1010 / 0.1445 / 0.1860
exactly, and §3.2's Uganda `any_substantial_change` (0.07/0.11/0.15/0.20) is `1.00×p` rounded to
2 dp. One number, used in three deliverables — the coherence that a combined pass buys and that
independent runs cannot enforce.

---

## 5. Self-check summary

`validate_2026-09-08.py`: **950 assertions, 0 failures.**

| deliverable | rows | checks that passed |
|---|---|---|
| Numbers | 16/country ✓ | ascending `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; `cumulative = anchor + Σ median weekly-new` exactly, both metrics, both countries; every cumulative quantile ≥ anchor; all values non-negative integers; DRC cumulative and marginal CFR inside 0.400–0.548 at all four horizons; 90 % cumulative width monotonically widening; no 0-median row has a 0 `hi90` |
| Turning points | 40/country ✓ | four regimes sum to exactly 1.00 at all 16 country×metric×horizon cells; `any_substantial_change = plateau + peak_decline + reacceleration`; `continued_trend + any = 1`; death `any` ≤ case `any` at every horizon (0.12/0.16/0.25/0.34 ≤ 0.16/0.21/0.31/0.38); all 80 probabilities interior and 2 dp |
| Spillover | 8/neighbour + 8 ANY = 88 ✓ | non-decreasing across +1…+4 for all 11 series × 2 events; `local ≤ imported` in all 88 pairs; `ANY = 1 − ∏(1−p_i)` to within 0.0015 and `max ≤ ANY ≤ Σ` at all 8 aggregate cells; all interior |
| Underreporting | 6/country ✓ | ascending on all 12 rows; `underreporting_rate = 1 − reporting_rate` and `factor = 1/reporting_rate` verified at all five **matched** (reversed) quantiles; `0 < rate < 1` everywhere; **Uganda ≤ DRC at every quantile, both metrics**; implied `CFR_true` in band |
| Late reporting | 18/country ✓ | ascending on all 36 rows; `u0 = Σ late + still_+4` and `still_+k = u0 − Σ_{j≤k} late_j` at **all five quantiles**; `still` non-increasing at all five quantiles; all fractions in [0,1]; `still_+4 ≥ underreporting_rate` |
| Shared frame | — | `forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date` byte-identical across every CSV that carries them; `current_week_ending = 2026-09-06` throughout; all five headers exactly as specified |

Every figure traces to an in-repo file (§1.1) or to a cited method/parameter source (§1.2).

---

## 6. How the prior forecasts are tracking

Against the realised **6 604 cases / 3 175 deaths at 2026-09-05** (one day short of the 09-06 target):

| issued | h | metric | median | 50 % | 90 % | realised at 09-05 |
|---|---|---|---|---|---|---|
| 2026-09-01 | +1 | cases | 6 600 | 6 543–6 700 | 6 459–6 911 | **6 604** — median error **+0.06 %** |
| 2026-09-01 | +1 | deaths | 3 222 | 3 183–3 290 | 3 128–3 400 | **3 175** — inside the 50 % band |
| 2026-08-25 | +2 | cases | 6 739 | 6 609–6 945 | 6 425–7 252 | 6 604 — inside 90 %, above the 50 % floor |
| 2026-08-25 | +2 | deaths | 3 309 | 3 227–3 428 | 3 112–3 603 | 3 175 — inside 90 % |
| 2026-08-18 | +3 | cases | 7 300 | 7 025–7 720 | 6 629–8 357 | 6 604 — **below the 90 % floor** |
| 2026-08-11 | +4 | cases | 6 876 | 6 519–7 441 | 6 014–8 343 | 6 604 — inside 50 % |

The 2026-09-01 one-week-ahead case median was essentially exact (+0.06 % with a day still to run),
and its death median was 1.5 % high. The systematic lesson from the 08-18 and 08-25 runs — that
3–4-week-ahead medians issued during the mid-August surge were too high — is why this run damps the
extension surge toward `r_∞` rather than extrapolating +0.0612/day, and why the +4 median sits at
only +8 % above the current daily rate.

**What changed since 2026-09-01.** (i) The decline reversed: the case fits flipped sign out to
17 days and the median path went from falling to rising. (ii) The reversal was localised to North
Kivu and **survived a laboratory control**, which is what converted it from a suspected artefact
into a forecast input. (iii) `current_week_ending` moved off the anchor (6/7 days rather than 7/7),
raising `unreported_this_week` by ~0.10. (iv) Both DRC reporting rates fell for the first time
together. (v) Rwanda's importation probability rose 26 %, the only large spillover move.

## 7. Principal risks to this forecast

1. **The North Kivu surge is six days old.** If the 164 confirmations of 31 Aug – 5 Sep include a
   Katwa/Butembo laboratory catch-up not documented as a harmonisation, the extension rate is
   overstated and the truth is nearer the 28-day fit (−0.0049/day, the 24th percentile of the +4
   distribution). The `consolidation` branch (p = 0.24) and the wide lower tail price this.
2. **The death series may be about to catch up violently.** Deaths have been flat at 37.5–38.6/day
   for three weeks while cases rose 14 %; if the 24 % lagged fraction is really larger, or if North
   Kivu's 0.567 marginal CFR dominates sooner, the +4 death median of 4 365 is low. The 90 % upper
   bound of 4 988 covers a ~0.55 marginal CFR throughout.
3. **Alert-flow instability could be masking either direction.** With daily alert volumes swinging
   ±50 % and INSP itself calling for verification of reporting completeness *and temporal scope*,
   the 84.0/day anchor rate carries more measurement error than any fit's standard error implies.
4. **Uganda's dashboard is six weeks stale** (2026-07-28). Its 20/2 anchor is carried forward
   because no in-repo source records any change; a re-importation already under way would not yet
   appear.
5. **The spillover benchmark is structurally weak.** Zero realised importations across nine
   neighbours means the Laplace denominator grows every quiet week regardless of hazard, so the
   +7 % to +21 % margin held over it is a judgement, documented as such, not a measurement.
