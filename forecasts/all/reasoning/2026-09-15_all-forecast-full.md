# Combined forecast set — 2026 Bundibugyo virus disease outbreak (DR Congo; Uganda post-declaration)

**Run date `forecast_date` = 2026-09-15** (Tuesday) · **anchor 2026-09-12** · single pass, one shared frame, five CSVs

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-09-15_full.csv` | 32 (16/country) |
| Turning points | `forecasts/all/turning_points/2026-09-15_full.csv` | 80 (40/country) |
| Spillover | `forecasts/all/spread/2026-09-15_full.csv` | 88 (8 × 10 neighbours + 8 ANY) |
| Underreporting | `forecasts/all/underreporting/2026-09-15_full.csv` | 12 (6/country) |
| Late reporting | `forecasts/all/future_underreporting/2026-09-15_full.csv` | 36 (18/country) |

Code: `forecasts/all/scripts/diagnostics_2026-09-15.py` (evidence extraction and reconciliation, writes nothing),
`forecasts/all/scripts/all_forecast_2026-09-15.py` (the model; seed 20260915, 200 000 draws),
`forecasts/all/scripts/validate_2026-09-15.py` (self-check; **1 378 assertions, all pass**).

> **Headline of this run: the hand-over is complete, and the outbreak has opened a third front.**
> For the first time the **extension** (North Kivu + Haut-Uélé + Tshopo + Bas-Uélé + Sud Ubangi)
> is the *larger* component — **43.86 confirmations/day against Ituri's 41.29** — after a second
> consecutive week of growth (extension 29.9 → 43.9/day, r = **+0.0549**/day) against a
> **deepening Ituri decline** (50.6 → 41.3/day, r = **−0.0290**/day). Nationally that nets to
> near-flat-with-drift (84.0 → 85.1/day). Two things are genuinely new: **North Kivu's positivity
> blew out to 24.4 % on 3 % fewer samples** while every *national* surveillance indicator improved,
> and on **10 September the outbreak reached a seventh province, Sud Ubangi** (Bulu health zone),
> across the river corridor that fronts the Republic of the Congo and CAR. All five deliverables
> turn on those three facts.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (through 2026-09-12) | national cumulative confirmed cases/deaths, daily — the anchor and every growth fit |
| `data/spread-summaries/spread_summary.json` (79 records; INSP sitreps n° 001–121, WHO external sitrep 17, Africa CDC briefs) | daily national **and provincial** new confirmations, community-vs-intra-CTE death split, affected health zones/provinces, Sud Ubangi introduction, Uganda status |
| `data/npi-summaries/npi_summary.json` (174 records) | daily provincial laboratory throughput and positivity; points of entry/control; traveller flows |
| `data/context-summaries/context_summary.json` (231 records) | contact follow-up, alert flow and verification, POE completeness, post-mortem swab failures, security, care-seeking |
| `data/pharma-summaries/pharma_summary.json` (103 records) | confirms **no BDBV vaccine or therapeutic with in-window efficacy** (§2.4) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda 20 cases / 2 deaths, dashboard snapshot 2026-07-28, last confirmed case 2026-06-21 |

**No outbreak figure in this run comes from the web or from memory.** Nothing was read from
`forecasts/<target>/` (the single-target sibling arm); this is the independent all-in-one pass.

### 1.2 External sources — **method and parameters only** (re-verified on the web, 2026-09-15)

| parameter / method | value | source |
|---|---|---|
| Generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690) | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> ("estimated mean ± SD serial interval 15.3 ± 9.3 days … the same as the estimated mean generation time"). **Re-verified 2026-09-15.** |
| R from growth rate, R = 1/M(−r) → (1 + r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| **BDBV reference CFR band, revised this run** | **0.330 – 0.548** | Bundibugyo, Uganda 2007: 131 cases, **56 laboratory-confirmed, CFR 40 % among confirmed** (MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72). Isiro, DRC 2012: 62 cases, 36–38 lab-confirmed, **CFR 33–34 % among confirmed**, 34/62 = **54.8 %** of all clinical cases (Kratz et al., *PLOS ONE* 2015;10:e0129333) — <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4479598/>. **The 2026-09-08 run used 0.400–0.548; the re-verified confirmed-case floor is 0.330, which materially constrains §3.4 (see there).** |
| Recent-seven-increment flat baseline is the **best point forecast for cases**; ensemble weight ≈ 0.8–0.9 on the baseline for cases, 0.5–0.6 for deaths; Gompertz worst-calibrated at every horizon; **21 d** the longest routine operational horizon | — | Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159 (rolling-origin evaluation on this outbreak's own daily surveillance data) |
| Occurred-but-not-yet-reported / right-truncation nowcasting; delay distributions are **non-stationary** and can "create a misleading impression of declining trends" | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002; epinowcast `baselinenowcast` |
| Importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |

### 1.3 Data-quality reconciliation performed before anything was forecast

Three independent reconciliations, all executed in `diagnostics_2026-09-15.py`:

1. **Provincial sums reproduce the national anchor exactly, for both metrics, across all seven
   provinces.** Ituri 5 615 + North Kivu 1 269 + Haut-Uélé 279 + Tshopo 28 + Bas-Uélé 5 +
   South Kivu 3 + **Sud Ubangi 1** = **7 200** = the CSV cumulative at 2026-09-12. Deaths
   2 559 + 786 + 115 + 10 + 3 + 1 + **1** = **3 475**. Asserted in code.
2. **The sitrep chain reproduces the CSV daily deltas exactly for all 20 days 2026-08-24 … 09-12**
   — **0 mismatches**; no data repair was required. The new week's seven values are
   82, 71, 86, 99, 80, 91, 87.
3. **The death chain reconciles by route on every day the split was published** (15 days) —
   community post-mortem swab + intra-CTE = CSV delta exactly (e.g. 09-12: 28 + 10 = 38).

Where INSP (national MoH institute) and Africa CDC / WHO differ on a date, INSP/WHO are taken as
authoritative over the aggregator and reconciled on matching dates. In this window WHO's external
situation report 17 (data as of 6 September) corroborates the INSP chain at 6 686 / 3 226.
One internal inconsistency is carried forward honestly rather than resolved: the INSP report of
**12 September gives two different national contact-follow-up figures — 88.0 % on its cover and in
its key messages against 91.3 % in its surveillance section** — and this is one of the reasons
§3.4's intervals stay wide.

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-09-15** | run context |
| **Affected countries** | **DRC only** | DRC active: **62 of 167 health zones (37.1 %)**, 246 of 3 104 health areas, **seven provinces** — Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas-Uélé and, from 10 September, **Sud Ubangi**. **Uganda is outside the affected set**: `spread_summary.json` records `status = ended`, last confirmed case **2026-06-21**, outbreak declared over by Uganda MoH **2026-07-28**, all 831 listed contacts completed 21-day follow-up, **0 contacts under follow-up**; WHO external sitrep 17 (data to 6 Sep) lists Uganda's status as **ended** with totals unchanged. The rule "a contained-but-not-closed chain still counts" does not apply — Uganda's chain is **closed**. France ended; Germany medevac-only, excluded. |
| `anchor_date` | **2026-09-12** (shared by both countries) | §1.3; also the last date of the DRC daily series |
| DRC anchor | **7 200 cases / 3 475 deaths** (crude CFR **48.26 %**) | triple-verified |
| Uganda anchor | **20 cases / 2 deaths** | Uganda snapshot 2026-07-28; **no in-repo source records any change through 2026-09-12** (WHO ext. sitrep 17 confirms "no new confirmed case and no new confirmed death in the last seven days"), so 20/2 is carried to the shared anchor without inventing anything. One shared `anchor_date` keeps the column byte-identical across all five CSVs. |
| Reporting week | **ends Sunday** — verified in code: 2026-08-16/23/30, 09-06 and 09-13 are all Sundays | |
| Horizons | `+1` **2026-09-20** (8 d), `+2` **2026-09-27** (15), `+3` **2026-10-04** (22), `+4` **2026-10-11** (29) | the next four Sunday week-endings **on/after** `forecast_date`. `+0` = `anchor_date`, so the first window is 8 days and +2…+4 are clean 7-day windows. |
| `current_week_ending` | **2026-09-13** | the anchor (Saturday 09-12) is **one day short** of it → **6 of 7 days in hand**; identical truncation geometry to the last run, so §3.5 is directly comparable. |
| **Neighbour set (10)** | **Uganda**, South Sudan, Rwanda, Central African Republic, Republic of the Congo, Burundi, Kenya, Tanzania, Zambia, Angola | the nine land-border countries of the specified frame **plus Uganda**, which moved from the affected set to the neighbour set on 2026-07-28 and stays there. `source_countries = DRC`. |
| Reported countries | DRC **and** Uganda in numbers / turning points / underreporting / late reporting | the task asks for cross-border Uganda. Uganda's rows are a **post-declaration re-introduction watch**: its numbers forecast *is* its re-importation hazard, which is the same quantity as its spillover `imported_case` probability — one number used three times, exactly (§4.5). |

### 2.1 Current growth — the read all five deliverables lean on

Weekly reported confirmed counts (week ending Sunday), with the eight documented
retrospective/batch components removed to give "organic" notifications:

| w/e | 07-26 | 08-02 | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | **09-13\*** |
|---|---|---|---|---|---|---|---|---|
| days in window | 7 | 4 | 5 | 7 | 7 | 7 | 7 | **6** |
| organic new cases | 567 | 290 | 432 | 639 | 561 | 516 | 586 | **514** |
| **organic cases/day** | 81.0 | 72.5 | 86.4 | **91.3** | 80.1 | 73.7 | 83.7 | **85.7** |
| organic new deaths | 296 | 146 | 220 | 367 | 302 | 270 | 276 | **249** |
| **organic deaths/day** | 42.3 | 36.5 | 44.0 | **52.4** | 43.1 | 38.6 | 39.4 | **41.5** |
| organic deaths/cases | 0.522 | 0.503 | 0.509 | 0.574 | 0.538 | 0.523 | 0.471 | **0.484** |

\* 6 of 7 days (7–12 Sep): the *rate* is comparable, the *level* is right-truncated.
The model instead anchors on the **complete rolling week 6–12 September = 596 cases / 300 deaths =
85.14 / 42.86 per day**, which is also the medRxiv "recent-seven-increment" baseline.

Log-linear least squares on log organic daily incidence, ending 2026-09-12; Rt from R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | ×/week | Rt |
|---|---|---|---|---|---|---|---|---|
| 7 d | +0.0215 | 0.0194 | ×1.162 | 1.36 | −0.0304 | 0.0200 | ×0.808 | 0.60 |
| 10 d | +0.0020 | 0.0108 | ×1.014 | 1.03 | +0.0282 | 0.0230 | ×1.218 | 1.49 |
| 12 d | +0.0100 | 0.0102 | ×1.072 | 1.16 | +0.0301 | 0.0157 | ×1.235 | 1.53 |
| **14 d** | **+0.0158** | 0.0090 | ×1.117 | **1.26** | +0.0088 | 0.0149 | ×1.063 | 1.14 |
| 17 d | +0.0099 | 0.0069 | ×1.071 | 1.16 | +0.0031 | 0.0105 | ×1.022 | 1.05 |
| **21 d** | **+0.0127** | **0.0050** | ×1.093 | **1.21** | +0.0065 | 0.0072 | ×1.046 | 1.10 |
| 28 d | +0.0045 | 0.0037 | ×1.032 | 1.07 | −0.0035 | 0.0046 | ×0.976 | 0.95 |
| 35 d | −0.0010 | 0.0031 | ×0.993 | 0.98 | −0.0083 | 0.0036 | ×0.944 | 0.88 |

Two changes from the last run matter. **(a) The 21-day case fit is now the tightest positive
estimate on the board (+0.0127, s.e. 0.0050, 2.5 s.e. above zero)** — last run the positive signal
sat only in the noisy 10–14-day windows. **(b) The death fits have flipped positive at 10–21 days**
(+0.0282/+0.0301/+0.0088/+0.0031/+0.0065) where last run every window from 10 to 35 days was
negative. That is exactly what the previous run predicted would happen: the softness in confirmed
deaths was the case-to-death reporting lag, not a turn, and the lagged deaths have now landed. The
death/case ratio recovered 0.471 → 0.484 and the 7-day marginal CFR is **300/596 = 0.5034**.

**Counterweight, and it is authoritative.** WHO external situation report 17 (data as of
6 September) reports **1 665 confirmed cases during 17 Aug – 6 Sep against 1 759 in the preceding
21 days, −5.3 %** — "a modest decline that masks a redistribution of transmission away from Ituri
(1 356 → 1 108) towards North Kivu (293 → **432**, +47.4 %) and Haut-Uélé (100 → 114)". Nine health
zones, **including Mahagi in Ituri and Goma in North Kivu**, reported no confirmed case in that
21-day window. WHO assesses the risk of further spread as **very high nationally and high for
land-border neighbours**, and the event remains a PHEIC.

So the honest read is: **a national plateau at ~85 confirmations/day with a mild upward drift, a
21-day block comparison that is slightly negative, and a compositional hand-over that is the real
story.** The model takes the drift seriously without extrapolating the extension's rate.

### 2.2 Composition — the extension overtakes Ituri, and the laboratory data discriminate

INSP daily provincial confirmations (`spread_summary.json`), full 7-day windows:

| component | 30 Aug – 5 Sep | **6 – 12 Sep** | r /day | ×/week | Rt |
|---|---|---|---|---|---|
| **Ituri** | 50.57/d (354) | **41.29/d (289)** | **−0.0290** | ×0.816 | 0.62 |
| **extension** | 29.86/d (209) | **43.86/d (307)** | **+0.0549** | ×1.469 | 2.08 |
| *of which* **North Kivu** | 24.57/d (172) | **38.43/d (269)** | +0.0640 | ×1.564 | 2.30 |
| *of which* Haut-Uélé | 4.71/d (33) | 4.29/d (30) | −0.0136 | ×0.909 | 0.81 |
| *of which* Tshopo | 0.43/d (3) | 0.86/d (6) | — | — | — |
| *of which* Bas-Uélé / Sud Ubangi | 0.14 / 0 | 0.14 / **0.14** | — | — | — |
| **national** | 80.43/d (563) | **85.14/d (596)** | +0.0082 | ×1.059 | 1.13 |

On the 6-day windows the diagnostics use for continuity with the last run, Ituri runs
51.67 → 41.67/d (r = −0.0307) and the extension 32.33 → 44.00/d (r = +0.0440). The 14-day
extension rate is **+0.0490**/day. Three consistent estimates of the same thing: **+0.044 to
+0.055**, two weeks long. **That is the single largest change from the 2026-09-08 run, where the
surge was six days old and had to be discounted hard.**

**The laboratory control** (`npi_summary.json`, samples and positives per province per day):

| province | 31 Aug – 5 Sep | 7 – 10 Sep | verdict |
|---|---|---|---|
| Ituri | 298.2 samples/d, 17.33 % positive | **305.8 samples/d, 14.15 %** | +2.5 % testing, positivity **down 3.2 pts** → the Ituri decline is **genuine and if anything understated** |
| **North Kivu** | 150.8 samples/d, 18.12 % | **146.5 samples/d, 24.40 %** | **−2.9 % testing, positivity ×1.35 (19.7 → 33.1 → 31.6 % on 8/9/10 Sep)** → the rise is **real and understated** |
| Haut-Uélé | 24.5 samples/d, 18.37 % | 69.8 samples/d, 6.09 %\* | \*dominated by a 236-sample mass-screening day on 10 Sep; its 7–9 Sep positivity is 11/43 = **25.6 %** |
| Tshopo | 4.0 samples/d, 8.33 % | 10.2 samples/d, 4.88 % | more testing, lower positivity |
| **NATIONAL** | 481.8 samples/d, 17.40 % | **539.2 samples/d, 15.58 %** | **+11.9 % throughput, positivity down 1.8 pts → national ascertainment IMPROVING** |

This is the cleanest discrimination available between a real turn and a reporting artefact, and it
runs in **opposite directions in the two components**: Ituri finds fewer cases per test on more
tests (a real decline); North Kivu finds far more cases per test on fewer tests (a real rise, with
ascertainment falling exactly where incidence is climbing). Both facts are used, in opposite
directions, in §3.4.

**Provincial marginal CFR, 6–12 Sep**: **Ituri 161/289 = 0.557**, **North Kivu 127/269 = 0.472**,
Haut-Uélé 10/30 = 0.333, Tshopo 1/6 = 0.167. Cumulative provincial CFR at anchor: Ituri 45.6 %,
North Kivu 61.9 %, Haut-Uélé 41.2 %, Tshopo 35.7 %, Bas-Uélé 60.0 %, Sud Ubangi 100 % (1/1).
**The ordering has reversed since last run** — North Kivu's marginal CFR is now *below* Ituri's,
because North Kivu is beginning to find living cases rather than only community deaths. That is why
`CFR_DRIFT` is set to **0.000** this run (it was +0.004/horizon), and the Ituri figure of 0.557 is
read as the lagged deaths of its own larger recent cohort, not as a rising lethality.

### 2.3 The seventh province — the structural news of the week

INSP situation report n° 119 (10 September) declares **Sud Ubangi** newly affected through **Bulu
health zone**: a 23-year-old man who **left South Kivu Province on 10 July 2026**, recorded as a
**community death confirmed by post-mortem swab**, the single sample analysed in the province
returning positive. Report n° 120 adds that a room of the **REKAPI polyclinic in Kabondo health
zone (Tshopo)** was decontaminated after his passage — so the chain ran **South Kivu → Kisangani →
Bulu**, a two-month, ~1 200 km river/road transit that was invisible to surveillance throughout.
Sud Ubangi borders the **Republic of the Congo** and **Central African Republic** across the Ubangi.

Two aggravating facts: **Sud Ubangi transmits no surveillance data at all** — every alert indicator
(received, verified, validated, investigated, transferred) is carried as *not available* on 11 and
12 September, and the province appears in none of the POE, IPC, case-management,
risk-communication or logistics sections — and the **listing of contacts around its first case was
still under way on 11 September**. INSP's own key messages for 11 and 12 September call for
preparedness and response to be strengthened "in the provinces of the **Fluvial Corridor** and the
other at-risk provinces". **The whole of this run's Republic-of-the-Congo and CAR spillover uplift
comes from this single event** (§3.3).

### 2.4 Qualitative frame — what pushes each way

**Upward.** North Kivu at 16/34 health zones, with **Mutwanga** (Beni territory, on the Rwenzori
front toward Uganda's Kasese/Bundibugyo districts) notifying on 9, 11 and 12 September and now at
5 cumulative cases; Biena at 10 cases and 4 deaths; Manguredjipa, Kayna and Lubero all active;
North Kivu accounted for **53.8 % (10 Sep) and 54.9 % (11 Sep)** of the day's national
confirmations. Community-engagement (CREC) actors in North Kivu **have not been paid for more than
three months and are demotivated** — in the province that is now the epidemic's engine. Haut-Uélé
response providers **unpaid for more than two months**, with a **total stockout of visibility tools
and communication materials in all its health zones** (9–11 Sep). Bas-Uélé: **impassable roads**,
CREC demotivation, no transport, weak report transmission, case-management data completeness
**38 % (5 of 13)** on 12 September, and a **patient absconded from isolation** that day. Ituri:
a **strike over non-payment** closed the Nzebi, Galay and Base Yedi points of control (11 Sep),
and the **Avakubi crossing remains blocked by insecurity**. Post-mortem ascertainment failed on
12 September — of five bodies intercepted at Ituri points of control **three passed without any
swab document**, so only **40 % (2 of 5) in Ituri and 50 % (3 of 6) nationally** were swabbed.

**Downward.** Ituri — still 48.5 % of incidence — has fallen for five weeks and its testing net is
widening while its positivity falls. National laboratory throughput is up 11.9 % with 19
operational laboratories, RadiOne platforms returning results in under an hour, and **WHO's
Emergency Use Listing of the first molecular diagnostic specific to Bundibugyo virus**. National
POE reporting completeness **recovered 78.9 % (4 Sep) → 88.9 % (11 Sep) → 90.6 % (12 Sep)**. Alert
verification recovered to **91.1 %** on 12 September after collapsing to 64.9 % on 8 September.
National contact follow-up is **87.5 % (11 Sep)** and 88.0–91.3 % (12 Sep), with Bas-Uélé improving
70.4 % → 77.3 % → 83.4 %. Capacity is being added where the growth is: a feasibility study for a
standards-compliant CTE at HGR Oicha (North Kivu), CTE construction at Bafwasende and Meteo and
CTMI rehabilitation in Tshopo, 11 tonnes of medicines to Lubunga.

**Reporting-artefact risk, both directions.** The alert flow remains violently unstable —
1 508 → 2 140 (+41.9 %) → 1 941 → 2 254 → 1 923 → 1 978 — with verification swinging 64.9 % to
91.1 % inside five days; alerts were reported by **only five of the seven affected provinces** on
10 September; Haut-Uélé's POE completeness is **54.5 %** with five crossings failing to report on
12 September for want of network; South Kivu remains at **55.5 %** with **no isolation facility
whatsoever** at Kavimvira, Kalundu Port SNCC and Baraka; and the 12 September report contradicts
itself on the national follow-up rate. **This is the principal reason the intervals are wide rather
than the medians moved far.**

### 2.5 No pharmaceutical brake is assumed

`pharma_summary.json` records ERVEBO vaccination of front-line personnel and contacts in Bas-Uélé
and Tshopo (with a **stock rupture at Buta** suspending it from 5 September), an INRB team arriving
in Haut-Uélé for "prophylactic and specific treatment", and post-exposure prophylaxis of three
high-risk contacts in Tshopo. **None of this is BDBV-effective in-window.** The same file records
that as of 9 August 2026 WHO's Vaccine Technical Advisory Group had **prioritized ERVEBO for
inclusion as an arm in the *planned* Phase II/III BVD vaccine trials, protocol in final stages**,
and that a vaccine-effectiveness evaluation "to assess **whether** previous Ebola vaccination
provides protection against Bundibugyo virus disease" was still **under final protocol review**.
rVSV-ZEBOV and the licensed mAbs are *Zaire*-specific. Accordingly **no pharmaceutical-driven
decline is built into any of the five deliverables**; the only modelled brakes are
non-pharmaceutical (isolation, contact tracing, safe burial) and the soft reporting ceiling.

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, with the extension's rate relaxing toward a
common long-run rate (a surge at Rt ≈ 2 cannot persist unabated for a month):

```
λ_I(t) = 41.2857 · exp(r_I t)                                          Ituri
λ_E(t) = 43.8571 · exp(∫ r_E(s) ds),  r_E(t) = r_∞ + (r_E0 − r_∞)e^{−t/τ}   extension
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}                    soft reporting ceiling
```

with `r_I ~ N(−0.0240, 0.0150)` truncated [−0.055, +0.020] (the Ituri bracket −0.0345 / −0.0290 /
−0.0159 on 6-, 7- and 14-day windows), `r_E0 ~ N(+0.0455, 0.0180)` truncated [−0.020, +0.075]
(the extension bracket +0.0440 / +0.0490 / +0.0549, centred *below* the 14-day figure because part
of the rise is North Kivu's detection catching up), `r_∞ ~ N(+0.0035, 0.0130)` (the 28- and
35-day national fits are ≈ 0), `τ ~ U(10, 28) d` (slower relaxation than last run: the surge has
now proven two weeks of persistence), `cap ~ logN(log 270, 0.34)` (raised from 250 because
throughput rose 11.9 %).

Incidence-weighted anchor rate
**r = (41.2857·(−0.0240) + 43.8571·(+0.0455)) / 85.1429 = +0.01180/day = ×1.0861/week, Rt = 1.191**
— between the 28-day fit (+0.0045) and the 21-day fit (+0.0127), and *below* the 14-day fit
(+0.0158).

A change point occurs with probability **0.58** at `t ~ U(0.5, 21) d`, in three branches:
**consolidation 0.28** (Ituri −0.026, extension −0.030: North Kivu is absorbed as Katwa and Beni
were in July and Ituri's decline deepens), **North Kivu escalation 0.19** (Ituri +0.008, extension
+0.026), **Ituri rebound 0.11** (Ituri +0.026, extension +0.004). Consolidation is weighted up from
0.24 and escalation down from 0.22 versus last run — the escalation is now largely *inside* the
baseline `r_E0` (0.0455 against 0.0205), so leaving the branch weight unchanged would double-count
it, while WHO's −5.3 % 21-day block comparison and the national surveillance recovery earn the
consolidation branch more mass.

Deaths per draw = `CFR · Σ_t [0.683·λ(t) + 0.317·λ(t−7)]`, with the **0.683/0.317 split measured**
from the cohort window (170 community post-mortem-swab + 79 intra-CTE = 249 confirmed deaths
7–12 Sep; community share **68.3 %, down from 76.0 %**) — community-swab deaths are confirmed the
same day the case is, so only the intra-CTE third carries the ~7-day case-to-death reporting lag.
The `t ≤ 0` arm of that convolution uses the **observed** pre-anchor series (82, 71, 86, 99, 80, 91,
87), not a flat assumption. `CFR ~ N(0.492, 0.052)` truncated [0.340, 0.660], `CFR_DRIFT = 0.000`
(§2.2). Reporting noise: negative-binomial overdispersion (k = 30 cases, 22 deaths), routine
retrospective add-on ×1.005/×1.010 (lowered: **no documented harmonisation since 2026-08-22**), a
lumpy-harmonisation event (p = 0.15/0.18, +0.8–7.0 %), and model-immaturity inflation of
0 / 3.5 / 7.5 / 12.5 % of log-scale SD at +1…+4.

### 3.1 Numbers — 16 rows/country

Median path (`new` is per weekly window; +1 spans 8 days):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | **699** | 87.4 | **7 899** | **339** | 42.4 | **3 814** | 0.4828 | 0.4850 |
| +2 | 7 d | **653** | 93.3 | **8 552** | **314** | 44.9 | **4 128** | 0.4827 | 0.4809 |
| +3 | 7 d | **680** | 97.1 | **9 232** | **328** | 46.9 | **4 456** | 0.4827 | 0.4824 |
| +4 | 7 d | **696** | 99.4 | **9 928** | **337** | 48.1 | **4 793** | 0.4828 | 0.4842 |

**Arithmetic.** Cumulative is the anchor plus the running sum of the *median* weekly-new, exactly:
7 200 + 699 = 7 899; + 653 = 8 552; + 680 = 9 232; + 696 = 9 928. Deaths: 3 475 + 339 = 3 814;
+ 314 = 4 128; + 328 = 4 456; + 337 = 4 793. Both cumulative floors are enforced at every quantile
(`cumulative ≥ anchor`, asserted). Every cumulative CFR (0.4827–0.4828, i.e. pinned to the anchor's
own 0.4826) and every marginal CFR (0.4809–0.4850) lies inside the revised BDBV reference band
**0.330–0.548**, and both are consistent with the observed 7-day marginal of 0.5034 and 14-day
marginal of 0.487.

**A rising, decelerating median.** From the anchor's 85.1/day to **99.4 confirmations/day at +4,
**+16.7 % over four weeks** —
more than the +8 % of the 2026-09-08 run, because the extension's growth is now two weeks old,
corroborated by a 35 % jump in its positivity, and the larger of the two components. It is far less
than the +47 % the extension's own rate would give undamped: the damping (`τ`, `r_∞`) and the
consolidation branch do that work. **No turning point is imposed** — §3.2 does not support one.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each baseline within
this run's own predictive distribution — the calibration check that decides whether the median is
defensible):

| baseline | +4 cum cases | percentile |
|---|---|---|
| 35-day fit r = −0.0010 | 9 634 | 24.9 % |
| flat 7-increment baseline, 85.14/d (medRxiv's best point forecast for cases) | 9 669 | 27.0 % |
| medRxiv ensemble, w = 0.85 on the baseline | 9 769 | 33.2 % |
| 28-day fit r = +0.0045 | 9 837 | 37.6 % |
| **this run's median** | **9 928** | **43.6 %** |
| 6-day component blend r = +0.00766 | 9 965 | 46.0 % |
| this run's anchor rate r = +0.0118 held constant | 10 144 | 57.6 % |
| 21-day fit r = +0.0127 | 10 185 | 60.2 % |
| 14-day fit r = +0.0158 | 10 332 | 68.6 % |

Every one of the eight literature/statistical baselines falls between the 25th and 69th
percentiles, four below the median and four above: the distribution neither dismisses the flat
baseline the literature favours (27.0 %) nor extrapolates the 14-day fit (68.6 %). Deaths: the flat
42.86/day death baseline lands at **34.6 %** and the 21-day death fit (+0.0065) at **49.0 %** — the
death series is now followed, not resisted, because §2.1 shows its lagged cohort has landed.

**Intervals** are banded on the cumulative *increment* and widen monotonically with horizon
(90 % cumulative-case width 603 → 848 → 1 313 → 2 064; asserted). At +1 the 90 % band on new cases
is **503–943, 63 % of the median** — deliberately wide for a one-week-ahead figure, and justified
by the 0.555 `unreported_this_week` of §3.5 and the alert-flow instability of §2.4. All values are
non-negative integers.

**Uganda (16 rows).** Outbreak declared over; the forecast is a **re-introduction watch**. Weekly
re-importation hazard from a Laplace estimate on the realised silent period, scaled to current
source intensity: last confirmed case 2026-06-21, **83 silent days = 11.857 weeks**, so
`0.5/(11.857+1) = 0.038889`/week; DRC added 6 152 confirmed cases over those 83 days =
**74.12/day** against **85.14/day** now, an intensity scale of **1.14871** →
**h = 0.044672/week**. Cumulative `P(≥1 new confirmed case) = 1 − (1−h)^{days/7}` =
**0.0509 / 0.0933 / 0.1338 / 0.1725**. Medians and both 50 % bounds stay at 20/2; the 95th
percentile carries **+1 case** at every horizon (p ≥ 0.05) and **+1 further case** at +3/+4 where
`p × P(cluster ≥ 2) = p × 0.450 ≥ 0.05`. **Flagged honestly:** the strict 95th percentile for
*deaths* is 0 at every horizon (`p × P(≥1 death | importation) = p × 0.451 < 0.05`); it is floored
at 1 rather than collapsed to zero, so a rare event is not published as impossible. Cluster-size
prior {1:0.55, 2:0.22, 3:0.12, 5:0.08, 9:0.03} is the realised Uganda experience (15 imported → 5
local, one 2-case and one 3-case chain) with a small tail for a missed chain.

*Why Uganda's hazard falls slightly (0.04845 → 0.04467/week) even though the DRC epidemic is at its
highest level:* the Laplace clock advanced a week (10.86 → 11.86 weeks of silence, −7.8 %) while
the intensity scale is essentially unchanged (1.149 → 1.149). The **corridor composition rotated**
— Ituri's Uganda-facing zones went quiet (WHO records **Mahagi** among the nine zones with no case
in 17 Aug – 6 Sep) while **Mutwanga**, on the Rwenzori front adjacent to the Kasindi–Mpondwe axis,
became repeatedly active — and that rotation is the reason the fall is *only* mechanical and no
further discount is applied. No additional multiplier is invented in either direction.

### 3.2 Turning points — 40 rows/country

Regimes are classified on the **latent** path (before reporting noise, so a harmonisation batch
cannot be misread as a turn), by the **net** change of the weekly growth factor at the **endpoint**
of +k against now — `ḡ_k = (λ(t_k)/λ(0))^{7/t_k}` versus `g_now = exp(7·r_pre)`, with a ±7 %
tolerance band (`|log(ḡ/g_now)| ≤ log 1.07` → `continued_trend`). Up-then-down therefore scores as
`plateau` or `peak_decline` by where it *ends*, never by the extreme touched.

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 | 0.85 | 0.03 | 0.06 | 0.06 | **0.15** |
| +2 | 0.75 | 0.06 | 0.10 | 0.09 | **0.25** |
| +3 | 0.63 | 0.09 | 0.14 | 0.14 | **0.37** |
| +4 | 0.55 | 0.10 | 0.16 | 0.19 | **0.45** |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.88 | 0.01 | 0.08 | 0.03 | **0.12** | ≤ 0.15 ✓ |
| +2 | 0.82 | 0.03 | 0.10 | 0.05 | **0.18** | ≤ 0.25 ✓ |
| +3 | 0.70 | 0.06 | 0.14 | 0.10 | **0.30** | ≤ 0.37 ✓ |
| +4 | 0.61 | 0.08 | 0.16 | 0.15 | **0.39** | ≤ 0.45 ✓ |

Death regimes are attenuated by a maturity factor **0.65 / 0.80 / 0.89 / 0.95** and capped at
0.95 × the case value at the same horizon, because 31.7 % of confirmed deaths carry a ~7-day lag,
so a regime change visible in cases is only partly visible in deaths by the same week-ending. The
death baseline `mu_now` is itself the same 0.683/0.317 blend, so the comparison is like-for-like.
All four regimes sum to exactly 1.00 at 2 dp; `continued_trend + any_substantial_change = 1` by
construction; every value is interior (0.01 floor — no regime declared impossible). Values are
non-monotone-permitted; here they rise with horizon, as regime uncertainty should.

**`any_substantial_change` rises from 0.38 to 0.45 at +4 versus the 2026-09-08 run.** The reason is
structural, not a change of opinion: with the two components now of almost equal size and their
rates diverging by **0.08/day**, the national curve is far more sensitive to which one wins. Either
North Kivu keeps its rate (the national curve turns sharply up) or it is absorbed as Katwa and Beni
were (the national curve follows Ituri down). A four-week horizon is long enough for either to
resolve.

**Why `peak_decline` (0.19) exceeds `reacceleration` (0.10) at +4 even though the median grows.**
These are not the same statement. `continued_trend` already *contains* the growth: `g_now` is
×1.086/week, so "the current regime persists" means "growth continues at about 8.6 %/week". The
median path grows in *level* (85.1 → 99.4/day) while its *growth rate* decays under the damping,
which is why the mass on plateau/peak_decline is meaningful. The downside is the more probable
substantial change because Ituri still carries 48.5 % of incidence and has fallen for five weeks on
a widening testing net, because WHO's 21-day block comparison is −5.3 %, and because the
consolidation branch (p = 0.28) reproduces exactly what happened to Katwa and Beni in July.
Crucially, **`continued_trend + reacceleration = 0.65` at +4** — about two-thirds of the mass on
"growth continues or accelerates" — which is what a growing median requires, and which
`validate_2026-09-15.py` asserts at every horizon.

**Uganda** (outbreak closed, so a "regime change" *is* a re-introduction): `reacceleration = 0.70·p`,
`plateau = 0.30·p` with `p` the §3.1 hazard, `peak_decline` floored at 0.01. Cases `any` =
**0.07 / 0.11 / 0.14 / 0.18**, deaths `any` = **0.04 / 0.05 / 0.07 / 0.08** (scaled by
`P(≥1 death | importation) = 0.451`); death ≤ case at every horizon ✓.

### 3.3 Spillover — 8 rows/neighbour + 8 ANY = 88 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's median path, not chosen**: because
that path rises at +0.0118/day the exportation hazard is back-loaded, so
`∫₀^t e^{0.0118s}ds / ∫₀²⁹ e^{0.0118s}ds` = **0.243 / 0.475 / 0.726 / 1.000** (elapsed time alone
would give 0.276/0.517/0.759). Two detection-speed profiles bracket it: **F_fast =
0.300/0.545/0.775/1.000** where readiness is documented in-repo, **F_slow =
0.215/0.445/0.710/1.000** where confirmation would be delayed. Uganda alone uses the exact
constant-hazard curve of §3.1, so its spillover row and its numbers-deliverable hazard are the
*same number*, not two roundings of it. `local_transmission(+k) = imported(+k) · c_i · τ_k` with
**τ = 0.24/0.45/0.62/0.75**, the fraction of a 15.3-day serial interval's onward-generation-
detection time elapsed by each horizon.

| neighbour | p(imported,+4) | prev | c_i | profile | p(local,+4) | evidence, and change from 2026-09-08 |
|---|---|---|---|---|---|---|
| **Uganda** | **0.172** | 0.186 | 0.30 | const | 0.039 | **−7 %, purely the Laplace clock** (§3.1). Corridor rotated from Ituri's West Nile axis (Mahagi silent for 21 days) to the **Beni–Kasindi–Mpondwe** axis, where **Mutwanga** notified on 9, 11 and 12 Sep; that rotation is why no further discount is taken. Against: 0 contacts under monitoring, outbreak over since 28 Jul, four laboratories including two mobile at **Bwera and Arua**, and a demonstrated 5-local-from-15-imported record with fast detection → `c_i = 0.30`. |
| **South Sudan** | **0.145** | 0.146 | 0.38 | slow | 0.041 | **Flat.** Haut-Uélé eased marginally (4.71 → 4.29/d) but its **POE completeness is 54.5 %** with five crossings (Dusu, Apodo, Aungba, Gossamu, Doko) failing to report on 12 Sep for want of network; its providers are **unpaid for two months** and its risk-communication materials are in **total stockout in every health zone**; its 7–9 Sep laboratory positivity was **25.6 %**. Weak detection cuts both ways → F_slow, highest `c_i`. |
| **Rwanda** | **0.108** | 0.098 | 0.20 | fast | 0.016 | **Up 10 %.** North Kivu is this run's engine: 24.6 → 38.4/d, positivity 18.1 → 24.4 % on fewer samples, **+47.4 % in WHO's 21-day block comparison**, 16/34 zones, the Butembo–Beni–Lubero–Kayna axis active on the Goma road. Goma borders Rwanda directly. Against: **Goma itself reported no confirmed case during 17 Aug – 6 Sep** (WHO) and Rwanda completed a repeat readiness assessment → F_fast, low `c_i`. |
| **Central African Republic** | **0.072** | 0.064 | 0.36 | slow | 0.019 | **Up 13 %.** Bas-Uélé reactivated — **Ganga notified a confirmed case on 11 Sep after more than 10 days** — while the province has **impassable roads**, no logistics data transmitted on 11 or 12 Sep, **38 % case-management completeness**, a **patient who absconded from isolation** on 12 Sep, and demotivated unpaid CREC actors. **Plus the Sud Ubangi introduction** (§2.3), whose province fronts CAR across the Ubangi. → F_slow. |
| **Republic of the Congo** | **0.055** | 0.034 | 0.30 | **slow** (was fast) | 0.012 | **Up 62 % — the largest change of the ten, and it is entirely §2.3.** The outbreak reached **Sud Ubangi** on 10 Sep through **Bulu**, on the Ubangi/Congo river axis that directly fronts the Republic of the Congo, via a chain that ran **South Kivu → Kisangani → Bulu** undetected for two months. Sud Ubangi transmits **no alert data at all**, its contact listing was still under way on 11 Sep, and INSP's key messages of 11 and 12 Sep call explicitly for strengthened preparedness **in the Fluvial Corridor provinces**. The profile is downgraded fast → slow: river-corridor detection is not fast, and the source province is dark. |
| **Burundi** | **0.026** | 0.026 | 0.26 | slow | 0.005 | **Flat.** South Kivu's episode is closed (WHO: no recent transmission; Miti-Murhesa among the nine zones with no 21-day case), but its **Kavimvira, Kalundu Port SNCC and Baraka points of entry still have no isolation facility whatsoever** (repeated 11 and 12 Sep) with POE completeness stuck at **55.5 % (5 of 9)** — precisely the Burundi/Tanzania-facing crossings. Burundi remains the only one of the nine without a completed repeat readiness assessment → F_slow. |
| **Kenya** | **0.024** | 0.025 | 0.16 | fast | 0.003 | **Down 4 %, tracking Uganda's hazard.** No border with an affected province; exposure via Uganda and the Nairobi hub; isolation units assessed, SOPs finalised, readiness assessment completed → lowest `c_i`. |
| **Tanzania** | **0.019** | 0.019 | 0.20 | fast | 0.003 | **Flat.** Lake Tanganyika/Kigoma and the Uganda border; far from active zones; readiness assessment completed with significant improvement. |
| **Zambia** | **0.008** | 0.007 | 0.22 | fast | 0.001 | Marginal. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | **0.006** | 0.006 | 0.24 | fast | 0.001 | Flat, but note it is a Congo-River-basin neighbour and now inside INSP's own "Fluvial Corridor and other at-risk provinces" framing. |
| **ANY_NEIGHBOUR** | **0.491** | 0.479 | — | — | **0.132** | `1 − ∏(1−p_i)` computed from the published 3-dp values, so the aggregate row is exactly reproducible from the CSV. |

`ANY(imported)` = **0.158 / 0.281 / 0.394 / 0.491**; `ANY(local)` = **0.016 / 0.042 / 0.086 / 0.132**.
Bounds hold at every horizon and both events (asserted); at +4,
`max p_i = 0.172 ≤ ANY = 0.491 ≤ Σp_i = 0.635`. All values are interior with a 0.001 floor.

**Calibration against a Laplace benchmark.** Excluding Uganda, the nine other neighbours have
recorded **0 importations in 120 days = 154.3 country-weeks**, giving a Laplace rate
`0.5/155.3 = 0.003220`/country-week. Two documented scalings: **×1.431** for present intensity
(85.14 confirmed/day against the outbreak-to-date mean 7 200/121 = **59.50**/day), and a
frontier-exposure factor **measured, not asserted**: the northern frontier (Haut-Uélé + Bas-Uélé)
runs at 4.50/d against its to-date mean 2.37/d = **×1.90**; the eastern frontier (North Kivu) runs
at 38.33/d against its to-date mean 1 269/120 = 10.57/d = **×3.62** (up from ×3.14); and a
**northwest frontier has opened for the first time** (Sud Ubangi, 0 → 1 confirmed case), which no
ratio can price because its denominator was zero. Blending across the nine gives ≈ **×2.50**. So:

- frontier ×2.03: rate 0.009354/country-week → 0.3489 expected over 37.3 country-weeks → **P(any of nine) ≈ 0.295**
- frontier ×2.50: rate 0.011520/country-week → 0.4297 expected → **P(any of nine) ≈ 0.349**

These nine imply **0.385** (verified in code from the published 3-dp values), a margin of **+10 %**
over the eastern-frontier benchmark and +31 % over the northern-only one. The residual margin is
held deliberately for the three surveillance failures recorded *inside* the cohort week that no
frequency benchmark can see: **Sud Ubangi's complete absence from the national alert, POE, IPC,
case-management and logistics tables while carrying confirmed transmission**; Bas-Uélé's missing
logistics reporting and 38 % case-management completeness; and the failure to swab three of five
bodies intercepted at Ituri points of control on 12 September. Uganda's much higher realised rate is
treated as **not transferable**: its importations rode a specific Bunia → Hoima/Kampala private
medical-referral corridor with no South Sudanese, Rwandan or Congolese analogue.

### 3.4 Underreporting — present-state nowcast, 6 rows/country

One reporting-rate distribution per country × metric, carried through the **same quantiles** into
`underreporting_rate = 1 − r` (quantiles reversed) and `underreporting_factor = 1/r`.

**Signals triangulated for DRC, and which way each moved this run:**

1. **Observed-vs-expected CFR — the signal that *constrains* the whole table this run.** Crude CFR
   among confirmed = 3 475/7 200 = **48.26 %**. The re-verified BDBV reference band (§1.2) puts the
   confirmed-case CFR of the two historical outbreaks at **33 % (Isiro 2012) to 40 % (Bundibugyo
   2007)**, with 54.8 % only for *all clinical* cases at Isiro. The outbreak's observed 48.3 % sits
   **above the historical confirmed-case range** — which is itself evidence that mild and
   moderate cases are being missed. The adopted pair 0.580/0.635 implies
   `CFR_true ≈ 0.4826 × 0.580/0.635 =` **44.1 %**, inside the band's upper half. **This is why the
   case reporting rate is lifted only to 0.580 rather than to the ~0.61 the surveillance signals
   below would otherwise justify** — a larger lift would push the implied true CFR toward 0.47 and
   further from anything the literature has recorded for BDBV. It is the single largest
   methodological change from the 2026-09-08 run, which used a 0.40 floor.
2. **Community deaths — improved, materially.** Community deaths confirmed by post-mortem swab
   were **170 of the 249 confirmed deaths of 7–12 Sep (68.3 %)**, down from **76.0 %** the week
   before. More deaths are being captured inside the care pathway rather than only at death, which
   by construction means fewer are being missed entirely. → **death rate up.** Countervailing, and
   recorded: on 12 September only **40 % (2 of 5)** of bodies intercepted at Ituri points of
   control and **50 % (3 of 6)** nationally were swabbed or secured.
3. **Testing / laboratory — improved nationally, deteriorated in the growth pole.** National
   throughput rose **481.8 → 539.2 samples/day (+11.9 %)** and national positivity fell
   **17.40 → 15.58 %**; Ituri's positivity fell 17.33 → 14.15 % on more tests. But **North Kivu's
   positivity rose 18.12 → 24.40 % (19.7 → 33.1 → 31.6 % on 8/9/10 Sep) on 2.9 % fewer samples** —
   ascertainment is falling exactly where incidence is climbing, and North Kivu is now 45 % of
   national incidence. Net: → **case rate up, but only modestly.**
4. **Contact follow-up — improved.** National follow-up **87.5 % on 11 Sep** (23 416 of 26 763) and
   88.0–91.3 % on 12 Sep, with Bas-Uélé rising 70.4 → 77.3 → 83.4 %. The structural gap persists
   (contact-per-case ratio far below the 40–60 target), and Haut-Uélé **collapsed to 70.7 %** on
   12 September "caused by low completeness".
5. **Care-seeking and access barriers.** A patient **absconded from isolation** in Bas-Uélé on
   12 Sep; **impassable roads** there; **no isolation facility** at South Kivu's Kavimvira,
   Kalundu Port SNCC and Baraka crossings; the **Avakubi crossing blocked by insecurity** and three
   Ituri points of control closed by a **pay strike**; and the Sud Ubangi index case moved
   undetected from South Kivu through Kisangani to Bulu **over two months**.
6. **Reporting completeness — improved.** National POE completeness **recovered 78.9 % → 88.9 % →
   90.6 %**; alert verification recovered to **91.1 %**. Against: Sud Ubangi transmits **nothing**;
   Haut-Uélé POE at 54.5 %; South Kivu at 55.5 %; alerts from only five of seven provinces on
   10 Sep; and the 12 September report **contradicts itself** on the national follow-up rate.

**Adopted (`reporting_rate`).**

| country | metric | median | 50 % | 90 % | factor (90 %) | prev median |
|---|---|---|---|---|---|---|
| DRC | cases | **0.580** | 0.505–0.653 | 0.400–0.745 | **1.72** (1.34–2.50) | 0.570 |
| DRC | deaths | **0.635** | 0.560–0.708 | 0.455–0.796 | **1.57** (1.26–2.20) | 0.615 |
| Uganda | cases | **0.548** | 0.445–0.635 | 0.314–0.735 | **1.82** (1.36–3.18) | 0.540 |
| Uganda | deaths | **0.598** | 0.492–0.688 | 0.342–0.784 | **1.67** (1.28–2.92) | 0.580 |

Both DRC rates **rise** for the first time since the series began (cases 0.570 → 0.580, deaths
0.615 → 0.635), reversing last week's fall, because the national mechanisms that deteriorated then
have all recovered: throughput up 11.9 %, national positivity down 1.8 points, POE completeness up
11.7 points, alert verification up, and the post-mortem share of confirmed deaths down 7.7 points.
Deaths rise more than cases (+0.020 against +0.010) because signal 2 is the strongest of the six
and moved furthest; the resulting ratio 0.580/0.635 = **0.913** (prior 0.927) *widens* the
case-vs-death ascertainment gap slightly, which is exactly what signal 3's North Kivu blow-out
requires. Intervals are **wider** than last run on the case side (90 % width 0.345 vs 0.343) on the
alert-flow instability and the CFR-band tension of signal 1. **No quantile reaches 1.0.**

**Uganda.** `reporting_rate(Uganda) ≤ reporting_rate(DRC)` is honoured at **every one of the five
quantiles** for both metrics (asserted). The substantive argument is the small-denominator blind
spot: with 20 confirmed cases a single missed 3-case chain moves ascertainment from 1.00 to 0.87;
active BDBV case-finding has been stood down for eleven weeks (0 contacts under follow-up, dashboard
un-updated for 49 days); and WHO's own records carry **1 probable case and 1 probable death**
alongside the 20/2 confirmed — a documented in-repo gap of exactly the kind being estimated.
**Countervailing evidence, recorded for transparency:** 3 525 persons tested for 20 confirmed cases
(0.57 % positivity), all 831 listed contacts completed follow-up, and two mobile border laboratories
remain operational at Bwera and Arua with sub-24-hour turnaround.

### 3.5 Late reporting — recent-week backfill, 18 rows/country

Cohort = the week ending **2026-09-13**, of which **6 of 7 days (7–12 Sep) are in hand** — the same
truncation geometry as the last run, so the two are directly comparable.

`unreported_this_week = (permanent undercount) + (recoverable right-truncation)`, built from **one**
number per country × metric so the three quantities are coherent by construction:

```
phi_eff   = (6/7) · PHI_ONYR            share of the week's eventual cohort already in hand
recov     = (1 − phi_eff) · rho         recoverable, i.e. will backfill
perm      = 1 − rho                     permanent, i.e. will never be reported  (= §3.4)
u0        = perm + recov · s_q          s_q the delay-shape multiplier at each quantile
still_+k  = u0 − Σ_{j≤k} late_+j        with Σ_k late_+k = recov · s_q  ⇒ still_+4 = perm
```

| country | metric | `PHI_ONYR` | phi_eff | recoverable | `unreported_this_week` (median) | still_+4 = permanent |
|---|---|---|---|---|---|---|
| DRC | cases | 0.895 | 0.7671 | 0.1351 | **0.555** | **0.420** |
| DRC | deaths | 0.815 | 0.6986 | 0.1914 | **0.556** | **0.365** |
| Uganda | cases | 0.760 | 0.6514 | 0.1910 | **0.643** | **0.452** |
| Uganda | deaths | 0.775 | 0.6643 | 0.2008 | **0.603** | **0.402** |

**Why the two DRC metrics diverge this run.** `PHI_ONYR` for **cases rises 0.885 → 0.895**:
laboratory throughput is up 11.9 %, 19 laboratories are operational with sub-hour RadiOne
platforms, and alert verification recovered to 91.1 %, so within-week case confirmation is faster.
`PHI_ONYR` for **deaths falls 0.820 → 0.815**: the same-day community-post-mortem-swab share of
confirmed deaths dropped **76.0 → 68.3 %**, so a larger third of the week's deaths now rides the
~7-day intra-CTE route. The delay shape follows: DRC cases backfill **[0.710, 0.165, 0.080, 0.045]**
of the recoverable mass at +1…+4 (more front-loaded than last run), DRC deaths
**[0.595, 0.210, 0.117, 0.078]** (more dragged). The net effect is that the two `unreported_this_week`
medians converge (0.555 vs 0.556) from different directions — cases because more is permanent,
deaths because more is still in the pipe.

Quantiles are produced by an **antithetic pairing**: the draw with the *lowest* reporting rate also
gets the *slowest* backfill (`s_q` runs 0.28 → 2.60 as `rho` runs high → low), because the same
system failures produce both. A 0.940 ceiling is imposed on the **shared scale** `s_q`, not on `u0`
alone, so the identity `u0 = Σ late_+k + still_+4` holds at all five quantiles of all four
country-metric blocks (asserted to within 0.0025, together with the four `still_+k` identities at
each quantile).

`still_unreported` is non-increasing across +1…+4 at every quantile ✓; all fractions lie in [0, 1] ✓;
the 90 % band on `unreported_this_week` spans 0.304–0.842 for DRC cases — deliberately wide.

---

## 4. Cross-deliverable coherence (the point of the combined pass)

Every item below is **asserted in `validate_2026-09-15.py`**, not merely stated.

**4.1 Numbers ↔ turning points.** The median case path rises 87.4 → 99.4/day. Accordingly
`continued_trend + reacceleration` is **0.88 / 0.81 / 0.72 / 0.65** at +1…+4 — a clear majority at
every horizon on "growth continues or accelerates" (asserted > 0.50), and the median per-day path is
asserted monotone rising and above the anchor rate at +4. Conversely, because the median's *growth
rate* decays under the damping (median ḡ₄ = **×1.050**/week against median g_now = **×1.083**/week), `plateau + peak_decline`
is a meaningful 0.35 at +4 rather than negligible. The same latent draws generate both deliverables,
so the two cannot drift apart: there is one path, classified two ways. The rise in
`any_substantial_change` (0.38 → 0.45) and the rise in the median (+8 % → +17 % over four weeks) are
the *same fact* — two nearly equal components with rates 0.08/day apart — read once as a central
path and once as regime uncertainty.

**4.2 Numbers ↔ underreporting.** The underreporting 90 % width widened slightly on the case side
(0.343 → 0.345) and the numbers 90 % bands widened correspondingly (+4 cumulative-case width
1 844 → 2 064, +12 %). The CFR path matches the ascertainment gap exactly: reported cumulative CFR
is pinned at **0.4827–0.4828** across all four horizons (the anchor's own 0.4826), and
`CFR_true = 0.4826 × 0.580/0.635 = 0.4408` — the *reported* CFR overstates the *true* CFR by
precisely the case-vs-death ascertainment ratio 0.913, and both lie inside the revised BDBV band
0.330–0.548 (asserted for every horizon, cumulative and marginal). The model's `W_SAME = 0.683`
and §3.5's `PHI_ONYR` for deaths are the *same measurement* (the 170/249 community-swab share) used
in two deliverables.

**4.3 Late reporting ↔ underreporting.** `still_unreported_+4` equals the permanent undercount by
construction and therefore equals `underreporting_rate` at the median to within rounding — DRC cases
**0.420 = 0.420**, DRC deaths **0.365 = 0.365**, Uganda cases **0.452 = 0.452**, Uganda deaths
**0.402 = 0.402** (asserted < 0.002 apart). `unreported_this_week` strictly exceeds it in every
case (0.555 > 0.420; 0.556 > 0.365; 0.643 > 0.452; 0.603 > 0.402), the difference being exactly the
recoverable right-truncation. **Backfill is therefore never double-counted as permanent undercount**,
and the permanent component is never smuggled into the recoverable one.

**4.4 Late reporting ↔ numbers.** `unreported_this_week` for DRC cases is **0.555** — more than half
the cohort week's true cases are not yet in hand. The +1 numbers band is correspondingly wide:
503–943 on a median of 699, a 90 % width **63 % of the median** (asserted > 50 % given u0 > 0.40).
The reported drop in the last six days (514 over 6 days) is read *cautiously* and not as a decline —
the model anchors on the complete week 6–12 Sep (85.14/day), not on the truncated one, and the fact
that the 6-day rate (85.67/day) is slightly *above* the 7-day rate confirms the truncation is not
yet biting hard.

**4.5 Spillover ↔ the rest.** Same affected set (DRC only), same anchor (2026-09-12), same hotspot
read (Ituri declining, North Kivu accelerating, Sud Ubangi new). Three explicit links:
(i) **Uganda's `imported_case` row and its numbers-deliverable re-importation hazard are the same
number** — 0.051 / 0.093 / 0.134 / 0.172 — taken from `UG_P` directly rather than re-derived, and
asserted equal at every horizon; the Uganda numbers 95th percentile carries a case exactly where
that probability reaches 0.05, also asserted. (ii) **The spillover time profile `F` is derived from
the numbers median path**, not chosen: the +0.0118/day drift back-loads the exportation hazard to
0.243/0.475/0.726/1.000 against 0.276/0.517/0.759 for elapsed time alone — so if §3.1's median
were flat, §3.3's early horizons would automatically be higher. (iii) **Rising numbers and
reacceleration near a border lift that neighbour**: North Kivu's +47 % lifts Rwanda (+10 %) and
sustains Uganda; the Sud Ubangi introduction lifts the Republic of the Congo (+62 %) and CAR (+13 %);
Haut-Uélé's easing holds South Sudan flat; and Ituri's decline is why Uganda does *not* rise despite
being the realised-precedent neighbour.

**4.6 The two cross-deliverable tensions, stated rather than hidden.**
*(a) `peak_decline` (0.19) > `reacceleration` (0.10) at +4 while the median grows.* Resolved in
§3.2: `continued_trend` already carries the growth, so the two-thirds on continued+reaccel is the
relevant coherence test, and it passes at every horizon. *(b) Underreporting improves while the
growth pole's ascertainment deteriorates.* Resolved in §3.4 signal 3: the improvement is national
(throughput, positivity, POE, verification) and the deterioration is local to North Kivu; the net
lift is deliberately small (+0.010 on cases) and is further capped by the revised BDBV CFR band,
which is also why the case rate rises less than the death rate.

---

## 5. Self-check summary

`python3 forecasts/all/scripts/validate_2026-09-15.py` → **ALL 1 378 ASSERTIONS PASS**, covering:

* the anchor re-derived from `data/processed/DRC_numerical_data_daily.csv` (7 200 / 3 475 at
  2026-09-12, the last date of the series, a Saturday), all four horizon dates being Sundays on or
  after `forecast_date`, and `days_from_anchor` recomputed from the dates;
* **Numbers** — exact header, 32 rows, 16/country, ascending intervals everywhere, non-negative
  integers, `cumulative ≥ anchor` at every quantile, `cumulative = anchor + Σ weekly-new medians`
  exactly, 90 % widths strictly widening with horizon, cumulative *and* marginal CFR inside
  0.330–0.548 at every horizon, no ~0 median with a zero upper bound;
* **Turning points** — exact header, 80 rows, 40/country, four regimes summing to 1.00,
  `continued_trend + any_substantial_change = 1`, `reacceleration + plateau + peak_decline = any`,
  every value strictly interior, 2 dp, death `any` ≤ case `any` at every horizon;
* **Spillover** — exact header, 88 rows, 8 per neighbour + 8 ANY, `source_countries = DRC`,
  non-decreasing across +1…+4, `local ≤ imported`, `max p_i ≤ ANY ≤ Σ p_i`, `ANY = 1 − ∏(1−p_i)`
  reproducible from the published 3-dp values;
* **Underreporting** — exact header, 12 rows, 6/country, no horizon columns, ascending intervals,
  `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` at the
  *reversed* quantiles, no quantile at 1.0, Uganda ≤ DRC at all five quantiles for both metrics,
  implied true CFR inside the BDBV band;
* **Late reporting** — exact header, 36 rows, 18/country, `u0 = Σ late_+k + still_+4` and
  `still_+k = u0 − Σ_{j≤k} late_+j` at all five quantiles, `still_unreported` non-increasing,
  fractions in [0,1], 3 dp;
* **Cross-deliverable** — identical `(horizon, days_from_anchor, horizon_date)` triples across
  numbers / turning points / spillover, identical `forecast_date` and `anchor_date` across all five,
  plus every coherence item of §4.1–4.5.

## 6. Headline changes versus the 2026-09-08 run

| quantity | 2026-09-08 | **2026-09-15** |
|---|---|---|
| anchor | 6 604 / 3 175 @ 09-05 | **7 200 / 3 475 @ 09-12** |
| +4 cumulative cases (median) | 9 145 @ 10-04 | **9 928 @ 10-11** |
| +4 cumulative deaths (median) | 4 365 | **4 793** |
| +4 weekly-new cases (median) | 636 | **696** |
| median growth over 4 weeks | +8 % | **+17 %** |
| DRC cases `any_substantial_change` +4 | 0.38 | **0.45** |
| ANY_NEIGHBOUR imported +4 | 0.479 | **0.491** |
| largest spillover mover | Rwanda +26 % | **Republic of the Congo +62 %** (Sud Ubangi) |
| DRC case reporting rate | 0.570 | **0.580** |
| DRC death reporting rate | 0.615 | **0.635** |
| DRC cases `unreported_this_week` | 0.568 | **0.555** |

## 7. How the prior forecasts are tracking

Against the realised **7 200 cases / 3 475 deaths at 2026-09-12**. Every prior run whose horizon
lands on **2026-09-13** is scored below. The anchor is **one day short** of that target, so the
strictly comparable figure is the realised value plus one day at the current rate —
**≈ 7 285 cases / 3 518 deaths** — and both readings are given.

| issued | h | metric | median | 50 % | 90 % | vs 7 200 / 3 475 (09-12) | vs ≈7 285 / ≈3 518 (09-13) |
|---|---|---|---|---|---|---|---|
| 2026-09-08 | +1 | cases | 7 277 | 7 210–7 421 | 7 096–7 676 | +1.07 %, inside 90 % | **−0.11 %, inside 50 %** |
| 2026-09-08 | +1 | deaths | 3 487 | 3 449–3 577 | 3 384–3 710 | +0.35 %, inside 50 % | **−0.88 %, inside 50 %** |
| 2026-09-01 | +2 | cases | 7 074 | 7 003–7 273 | 6 859–7 543 | −1.75 %, inside 50 % | −2.90 %, inside 90 % |
| 2026-09-01 | +2 | deaths | 3 473 | 3 431–3 593 | 3 343–3 738 | −0.06 %, inside 50 % | −1.28 %, inside 50 % |
| 2026-08-25 | +3 | cases | 7 300 | 7 111–7 630 | 6 820–8 102 | +1.39 %, inside 50 % | +0.21 %, inside 50 % |
| 2026-08-25 | +3 | deaths | 3 614 | 3 504–3 793 | 3 339–4 046 | +4.00 %, inside 90 % | +2.73 %, inside 50 % |
| 2026-08-18 | +4 | cases | 8 143 | 7 717–8 803 | 7 114–9 849 | +13.10 %, inside 90 % | +11.78 %, inside 90 % |
| 2026-08-18 | +4 | deaths | 4 063 | 3 835–4 412 | 3 512–4 962 | +16.92 %, **below the 90 % floor** | +15.49 %, just inside 90 % |

**Four lessons, all of which are already built into this run.**

1. **One-week-ahead accuracy is now good, and it was good for the wrong reason.** The 2026-09-08
   case median missed the day-adjusted target by **0.11 %** — but its two *components* were both
   badly centred and cancelled. It assumed Ituri flat (`r_I` centred at −0.0020) and the extension
   growing at +0.0205/day; realised, **Ituri fell at −0.0290** and **the extension grew at
   +0.0549**. The national total was right because the errors were equal and opposite. This run
   therefore re-centres **both** components on their realised seven-day rates rather than carrying
   the previous centres forward, which is why `r_I` moves −0.0020 → −0.0240 and `r_E0` moves
   +0.0205 → +0.0455.
2. **The +4 horizon issued during the mid-August surge was too high, and the death leg worst.**
   The 2026-08-18 +4 death median overshot by 15–17 % and its lower 90 % bound only just contains
   the outcome. That is the systematic error this model damps: the extension's rate relaxes toward
   `r_∞` and a `consolidation` branch carries 0.28 of the mass. It is also why the +4 median here
   (9 928) sits at only the **43.6th percentile** of its own distribution with the flat baseline at
   27.0 % — the distribution is deliberately right-skewed rather than centred high.
3. **The 2026-09-08 turning-point call was correct.** It put 0.84 on `continued_trend` for DRC cases
   at +1. Realised, the weekly growth factor came in at ×1.014 against a then-current ×1.048, a
   ratio of 0.968 — inside the ±7 % tolerance, so `continued_trend` is what happened. The regime
   classifier is behaving as designed.
4. **The 2026-09-08 death-lag diagnosis was vindicated.** That run declined to follow the falling
   death series down, attributing its softness to the case-to-death reporting lag rather than a
   turn (its 21-day death fit was −0.0142/day and it deliberately placed that baseline at the 7.9th
   percentile). One week later the death fits have **flipped positive at 10, 12, 14, 17 and 21
   days** and the marginal CFR recovered 0.471 → 0.503. The +4 death median was 4 365 for 10-04;
   this run's is 4 793 for 10-11, an implied ~48/day against the realised 42.9/day — a deliberate,
   now-evidenced continuation of that call.

**Spillover and Uganda.** No neighbour recorded an importation in the week: `spread_summary.json`
still carries only Uganda (`ended`), France (`ended`) and Germany (medevac-only) outside the DRC,
and WHO external sitrep 17 confirms Uganda unchanged at 20/2 with status `ended`. The 2026-09-08
`ANY_NEIGHBOUR imported +1 = 0.155` was therefore a correct low call on a non-event; single weeks
cannot discriminate much at these rates, which is why §3.3 is calibrated against the 120-day
Laplace benchmark rather than against week-to-week outcomes.

**A limitation that cannot be scored, stated plainly.** The published DRC series is a *running
cumulative by confirmation date*, not a line list by onset date, and the cohort week ending
2026-09-06 closed at exactly 504 + 82 = **586** — i.e. **no retrospective revision of that window
was observed at all**. Late-confirmed cases land on the day they are confirmed, not the day they
occurred, so §3.5's `late_report_fraction` is not directly verifiable against this data structure.
It is estimated from the right-truncation geometry (6/7 days in hand), the laboratory turnaround
evidence and the community-vs-CTE death split, and should be read as a statement about the cohort's
*true* cases, not as a prediction of a visible revision to the published series.

**What changed since 2026-09-08.** (i) The extension overtook Ituri and is now 51.5 % of national
incidence, with a second consecutive week of +0.044 to +0.055/day growth that survived a laboratory
control (North Kivu positivity 18.1 → 24.4 % on fewer samples). (ii) Ituri's decline **deepened**
from flat to −0.029/day on a widening testing net. (iii) A **seventh province, Sud Ubangi**, was
reached on 10 September across the river corridor — the single structural change of the week, and
the whole source of the Republic-of-the-Congo (+62 %) and CAR (+13 %) spillover uplift. (iv) The
death series caught up: fits flipped positive at 10–21 days, exactly as the last run predicted.
(v) National surveillance recovered on every indicator (throughput +11.9 %, positivity −1.8 pts,
POE completeness 78.9 → 90.6 %, verification to 91.1 %, community-death share 76.0 → 68.3 %), so
both DRC reporting rates **rise** for the first time in the series. (vi) The BDBV reference CFR
band was re-verified and is **lower** than the one used last week (0.330–0.548 against 0.400–0.548),
which caps how far the case reporting rate may be lifted.

## 8. Principal risks to this forecast

1. **The extension's rate may be a detection artefact after all — or may be understated.** Two
   weeks of +0.044 to +0.055/day in North Kivu is no longer dismissible as one week's noise, and
   the positivity blow-out (18.1 → 24.4 % on 2.9 % fewer samples) argues it is real and
   *under*-counted. But North Kivu's laboratory net is the narrowest of the three large provinces
   and its CREC actors are **unpaid for three months**; a burst of catch-up confirmations from
   Butembo/Beni not documented as a harmonisation would overstate `r_E0`. The `consolidation`
   branch (p = 0.28), the relaxation toward `r_∞` and the deep lower tail (+4 cumulative 5th
   percentile 9 143, below the flat baseline) price this. The 28-day fit sits at the 37.6th
   percentile and the 35-day fit at the 24.9th, so the distribution still takes a genuine national
   plateau seriously.
2. **WHO's own 21-day block comparison points the other way (−5.3 %).** The most authoritative
   single statement in the repository this week says national incidence *fell* between the two most
   recent 21-day periods. This run's rising median rests on the 7-, 14- and 21-day within-window
   fits and on the component structure, not on that block comparison; if the block comparison is
   the better summary, the +4 median of 9 928 is roughly 3 % high and the truth is nearer the flat
   baseline (9 669, the 27.0th percentile). This is the principal reason `peak_decline` (0.19)
   exceeds `reacceleration` (0.10) at +4.
3. **The Ituri decline may not be the good news it looks like.** Ituri's falling positivity on a
   widening net is the strongest evidence for a genuine decline anywhere in the data — but on
   12 September **three of five bodies intercepted at its points of control passed without any swab
   document** (40 % swabbed in Ituri, 50 % nationally), three of its points of control were closed
   by a **pay strike**, and the Avakubi crossing remains blocked by insecurity. If community deaths
   are escaping ascertainment faster than the case net is widening, part of the measured decline is
   a measurement loss. §3.4's case reporting rate is lifted only +0.010 partly for this reason.
4. **Sud Ubangi is invisible, and its index case moved for two months undetected.** The province
   transmits **no alert data at all**, appears in no POE, IPC, case-management, risk-communication
   or logistics table, and its contact listing was still under way on 11 September. A chain running
   **South Kivu → Kisangani → Bulu** over sixty days is direct evidence that the surveillance system
   can miss a long-range transfer entirely. The Republic-of-the-Congo and CAR probabilities are
   raised for exactly this, and the +10 % margin held over the Laplace benchmark is held for it —
   but if a second river-corridor introduction is already in train, those probabilities are low,
   not high. Neither direction is measurable this week.
5. **The death leg could still overshoot or undershoot.** The lagged-death construction rests on a
   **measured** 68.3/31.7 same-day/lagged split, but that split moved 7.7 points in one week
   (76.0 → 68.3) and Ituri's marginal CFR of 0.557 against North Kivu's 0.472 is the reverse of
   last week's ordering. If the community-swab share reverts toward 0.76 while North Kivu's lagged
   deaths land, the +4 death median of 4 793 is low; the 90 % upper bound of 5 469 accommodates a
   marginal CFR near 0.55 throughout, and the lower bound of 4 407 a sustained 0.43.
6. **Alert-flow instability still exceeds any fit's standard error.** Daily alert volumes swung
   1 508 → 2 140 → 1 941 → 2 254 → 1 923 → 1 978 with verification between 64.9 % and 91.1 % inside
   five days, alerts came from only five of seven provinces on 10 September, and the INSP report of
   **12 September contradicts itself** on the national contact-follow-up rate (88.0 % vs 91.3 %).
   The 85.14/day anchor rate therefore carries more measurement error than the 21-day fit's s.e. of
   0.0050 implies, which is why the intervals are wide rather than the medians far from baseline.
7. **Uganda's dashboard is seven weeks stale** (last updated 2026-07-28, "49 days ago"). Its 20/2
   anchor is carried forward because no in-repo source records any change and WHO ext. sitrep 17
   confirms no new case to 6 September; but a re-importation already under way would not yet appear,
   and the Laplace hazard mechanically *falls* with every quiet week regardless of the true risk.
   The corridor has rotated from the quiet Ituri/West Nile axis to the active Beni–Mutwanga–Kasindi
   axis, and that rotation is priced only by declining to discount further — not by an added
   multiplier, which would have been invented rather than measured.
8. **The revised CFR band is a judgement about which comparator applies.** The re-verified
   confirmed-case CFR of the two historical BDBV outbreaks is 33–40 %, well below this outbreak's
   observed 48.3 %. This run reads the excess as case under-ascertainment plus genuinely worse care
   capacity at this scale, and lands the implied true CFR at 44.1 %. If instead the true CFR really
   is near the historical 37 %, the DRC case reporting rate should be nearer 0.49 than 0.580, every
   underreporting factor rises by ~18 %, and the numbers intervals should be wider still. The 90 %
   lower bound of 0.400 on the case rate is set deep for precisely this reason.
