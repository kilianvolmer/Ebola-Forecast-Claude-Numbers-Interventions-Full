# Combined forecast set — 2026 Bundibugyo virus disease outbreak (DR Congo; Uganda post-declaration)

**Run date `forecast_date` = 2026-09-22** (Tuesday) · **anchor 2026-09-19** · single pass, one shared frame, five CSVs

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-09-22_full.csv` | 32 (16/country) |
| Turning points | `forecasts/all/turning_points/2026-09-22_full.csv` | 80 (40/country) |
| Spillover | `forecasts/all/spread/2026-09-22_full.csv` | 88 (8 × 10 neighbours + 8 ANY) |
| Underreporting | `forecasts/all/underreporting/2026-09-22_full.csv` | 12 (6/country) |
| Late reporting | `forecasts/all/future_underreporting/2026-09-22_full.csv` | 36 (18/country) |

Code: `forecasts/all/scripts/diagnostics_2026-09-22.py` (evidence extraction and reconciliation; writes
nothing), `forecasts/all/scripts/all_forecast_2026-09-22.py` (the model; seed 20260922, 200 000 draws),
`forecasts/all/scripts/validate_2026-09-22.py` (self-check; **1 780 assertions, all pass**).

> **Headline of this run: the epidemic curve broke downward — and half of the break is a testing contraction.**
> National confirmations fell **85.14 → 67.43/day, −20.8 % week on week**, and for the first time in the
> series **every log-linear window from 7 to 42 days is negative**. The laboratory table splits that fall
> cleanly in two. **North Kivu's collapse is real**: 38.43 → 19.00/day with positivity **24.40 → 12.15 %**
> on **6.8 % more** samples. **Ituri's flatness is not stability**: 41.29 → 42.57/day produced on
> **38.7 % fewer** samples at **14.15 → 22.73 %** positivity. Nationally, sample throughput fell
> **539.2 → 376.3/day (−30.2 %)** while positivity *rose* 15.58 → 17.92 %. Structurally, a new health zone
> — **Dungu (Haut-Uélé), which borders South Sudan** — was reached on 18 September through a community
> death found only at post-mortem, and INSP added "strengthen cross-border surveillance with South Sudan"
> to its key messages. All five deliverables turn on those three facts.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (through **2026-09-18**) | national cumulative confirmed cases/deaths, daily — the verified chain |
| `data/spread-summaries/spread_summary.json` (80 records; INSP sitreps n° 001–**128**, WHO external sitreps 17 and **18**, Africa CDC briefs) | the **2026-09-19 anchor (7 672 / 3 699, INSP n° 128)**, daily national *and* provincial confirmations, community-vs-intra-CTE death split, affected health zones/provinces, **Dungu**, Sud Ubangi, Uganda status |
| `data/npi-summaries/npi_summary.json` (178 records) | daily provincial laboratory throughput and positivity; points of entry/control; traveller flows |
| `data/context-summaries/context_summary.json` (247 records) | contact follow-up and its unstable denominator, alert flow, POE completeness, pillar-reporting gaps, Dungu/South Sudan mobility |
| `data/pharma-summaries/pharma_summary.json` (105 records) | confirms **no BDBV vaccine or therapeutic with in-window efficacy** (§2.5); bed occupancy and recoveries |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda 20 cases / 2 deaths, dashboard snapshot 2026-07-28, last confirmed case 2026-06-21 |

**No outbreak figure in this run comes from the web or from memory.** Nothing was read from
`forecasts/<target>/` (the single-target sibling arm); this is the independent all-in-one pass.

### 1.2 External sources — **method and parameters only** (verified on the web, 2026-09-22)

| parameter / method | value | source |
|---|---|---|
| Generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690) | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> |
| R from growth rate, R = 1/M(−r) → (1 + r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| **BDBV reference CFR band among confirmed cases** | **0.330 – 0.548** | Bundibugyo, Uganda 2007: **131 cases, 56 laboratory-confirmed, CFR 40 % among confirmed** (MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72). Isiro, DRC 2012: **62 cases, 36 lab-confirmed, CFR 33 % among confirmed**, 34/62 = **54.8 %** of all clinical cases (Kratz et al., *PLOS ONE* 2015;10:e0129333). **Both re-verified 2026-09-22.** |
| **BDBV 2007 transmissibility and lethality — NEW this run** | Rt **1.55** (95 % CrI 1.02–2.36) pre-intervention, **0.50** (0.17–1.15) post; CFR **31.4 %** pre / **25.1 %** post; **≈15 % of cases missed** (95 % CrI 2.7–31.7 %) | *Emerg Infect Dis* 2026;**32(10)** early release, "Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda, 2007" — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article>. Used as a historical analogue: the post-intervention Rt of 0.50 is what a *controlled* BDBV outbreak looks like, and 0.741 (this run's anchor Rt) is not yet there. |
| **Test-positivity ascertainment correction — NEW this run** | adjusted incidence ∝ reported × √(positivity / positivity_ref) | Russell et al., *BMC Medicine* 2020;18:332, doi 10.1186/s12916-020-01790-9 — <https://bmcmedicine.biomedcentral.com/articles/10.1186/s12916-020-01790-9>. The only defensible way to read a 30 % collapse in sample throughput against a rising positivity (§2.3). |
| Recent-seven-increment flat baseline is the **best point forecast for cases**, ensemble weight ≈ 0.8–0.9 for cases and 0.5–0.6 for deaths; Gompertz worst-calibrated; **21 d** the longest routine operational horizon | — | Verheyden & Nzanzu Mudogo, medRxiv 2026, doi 10.64898/2026.07.28.26359159 (rolling-origin evaluation on this outbreak's own daily surveillance data) |
| Occurred-but-not-yet-reported / right-truncation nowcasting; delay distributions are **non-stationary** and can "create a misleading impression of declining trends" | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002; epinowcast `baselinenowcast`. **Directly load-bearing this week** — §2.3 is precisely the situation that paper warns about. |
| Importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |

### 1.3 Data-quality reconciliation performed before anything was forecast

Four independent reconciliations, all executed in `diagnostics_2026-09-22.py` and re-executed as
assertions in `validate_2026-09-22.py`:

1. **The sitrep chain reproduces the CSV daily deltas exactly for all 22 days 2026-08-29 … 09-19 —
   0 mismatches.** The new week's seven values are **58, 87, 59, 71, 66, 73, 58 = 472**.
2. **The death chain reconciles by route on every one of the 21 days the split was published.**
   The new week: 23+12, 26+9, 16+16, 18+10, 16+18, 25+12, 13+10 = **137 community post-mortem-swab +
   87 intra-CTE = 224**, matching the cumulative movement exactly.
3. **Provincial dailies sum to the national daily on every day — 0 mismatches.** Provincial cumulative
   at the anchor: Ituri 5 913 + North Kivu 1 402 + Haut-Uélé 307 + Tshopo 39 + Bas-Uélé 7 + South Kivu 3
   + Sud Ubangi 1 = **7 672** = the anchor. Asserted in code.
4. **New this run: reported provincial confirmations are *identical* to the same day's laboratory
   positives**, on every day where both tables exist (one 1-case Tshopo exception on 2026-09-01, outside
   the modelling window). So **reported cases = samples analysed × positivity, by construction** — which
   is why §2.3 is not a side observation but the central mechanism.

**Anchor choice, stated explicitly.** The processed CSV stops at **2026-09-18 (7 614 / 3 676)**, and
**INSP situation report n° 128 (reporting day 2026-09-19, published 20 September)** carries
**7 672 / 3 699**, quoted verbatim in `spread_summary.json`. INSP is the national MoH institute and is
therefore preferred over the not-yet-updated derived CSV; the CSV's own last six days match INSP n° 122–127
exactly, so the chain is verified before it is extended by one day. **WHO external situation report 18
(data as of 13 September) independently corroborates the chain at 7 258 / 3 510**, identical to INSP n° 122.
Anchoring on 09-19 (a Saturday) also preserves last run's truncation geometry exactly — 6 of the 7 days of
the current reporting week in hand — so §3.5 is directly comparable with the 2026-09-15 run.

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-09-22** | run context |
| **Affected countries** | **DRC only** | DRC active: **63 of 167 health zones (37.7 %)** after Dungu, 246 of 3 104 health areas, **seven provinces**. **Uganda is outside the affected set**: `spread_summary.json` carries `status = ended`, last confirmed case **2026-06-21**, outbreak declared over **2026-07-28**, all 831 listed contacts completed 21-day follow-up, **0 under follow-up**. Its chain is *closed*, not merely contained, so the "contained-but-not-closed still counts" rule does not apply. France ended; Germany medevac-only, excluded. |
| `anchor_date` | **2026-09-19** (shared by both countries) | §1.3 |
| DRC anchor | **7 672 cases / 3 699 deaths** (crude CFR **48.21 %**) | quadruple-verified |
| Uganda anchor | **20 cases / 2 deaths** | snapshot 2026-07-28; no in-repo source records any change through 2026-09-19 |
| Reporting week | **ends Sunday** — verified in code | |
| Horizons | `+1` **2026-09-27** (8 d), `+2` **2026-10-04** (15), `+3` **2026-10-11** (22), `+4` **2026-10-18** (29) | the next four Sunday week-endings **on/after** `forecast_date`; `+0` = `anchor_date` |
| `current_week_ending` | **2026-09-20** | anchor is one day short → **6 of 7 days in hand**, the same geometry as the last run |
| **Neighbour set (10)** | **Uganda**, South Sudan, Rwanda, Central African Republic, Republic of the Congo, Burundi, Kenya, Tanzania, Zambia, Angola | the nine land-border countries of the specified frame **plus Uganda**, which moved from the affected set to the neighbour set on 2026-07-28. `source_countries = DRC`. |
| Reported countries | DRC **and** Uganda in numbers / turning points / underreporting / late reporting | the task asks for cross-border Uganda. Uganda's rows are a **post-declaration re-introduction watch**; its numbers forecast *is* its re-importation hazard, the same quantity as its spillover `imported_case` probability — one number used three times (§4.5). |

### 2.1 Current growth — the read all five deliverables lean on

Weekly reported confirmed counts (week ending Sunday), with the eight documented retrospective/batch
components removed:

| w/e | 08-09 | 08-16 | 08-23 | 08-30 | 09-06 | 09-13 | **09-20\*** |
|---|---|---|---|---|---|---|---|
| days in window | 5 | 7 | 7 | 7 | 7 | 7 | **6** |
| organic new cases | 432 | 639 | 561 | 516 | 586 | 572 | **414** |
| **organic cases/day** | 86.4 | **91.3** | 80.1 | 73.7 | 83.7 | 81.7 | **69.0** |
| organic new deaths | 220 | 367 | 302 | 270 | 276 | 284 | **189** |
| **organic deaths/day** | 44.0 | **52.4** | 43.1 | 38.6 | 39.4 | 40.6 | **31.5** |
| organic deaths/cases | 0.509 | 0.574 | 0.538 | 0.523 | 0.471 | 0.497 | **0.457** |

\* 6 of 7 days: the *rate* is comparable, the *level* is right-truncated. The model anchors on the
**complete rolling week 13–19 September = 472 cases / 224 deaths = 67.43 / 32.00 per day**, which is also
the medRxiv "recent-seven-increment" baseline. The preceding complete week was **596 / 300 = 85.14 / 42.86**.

Log-linear least squares on log organic daily incidence, ending 2026-09-19; Rt from R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | ×/week | Rt |
|---|---|---|---|---|---|---|---|---|
| 7 d | −0.0085 | 0.0310 | ×0.942 | 0.87 | −0.0388 | 0.0298 | ×0.762 | 0.51 |
| 10 d | −0.0339 | 0.0167 | ×0.789 | 0.56 | −0.0515 | 0.0150 | ×0.698 | 0.39 |
| **12 d** | **−0.0364** | 0.0119 | ×0.775 | 0.54 | −0.0423 | 0.0108 | ×0.744 | 0.48 |
| **14 d** | **−0.0241** | 0.0099 | ×0.845 | **0.67** | −0.0406 | 0.0082 | ×0.753 | 0.49 |
| **17 d** | **−0.0214** | **0.0068** | ×0.861 | 0.71 | −0.0161 | 0.0106 | ×0.893 | 0.77 |
| 21 d | −0.0087 | 0.0062 | ×0.941 | 0.87 | −0.0128 | 0.0078 | ×0.914 | 0.82 |
| 28 d | −0.0018 | 0.0040 | ×0.988 | 0.97 | −0.0062 | 0.0048 | ×0.957 | 0.91 |
| 35 d | −0.0026 | 0.0029 | ×0.982 | 0.96 | −0.0088 | 0.0033 | ×0.941 | 0.87 |
| 42 d | −0.0046 | 0.0024 | ×0.968 | 0.93 | −0.0107 | 0.0026 | ×0.928 | 0.84 |

**Every window is now negative for both metrics — the first time in this series.** The tightest negative
case estimate is the 17-day fit (−0.0214, s.e. 0.0068, 3.1 s.e. below zero); the 12–14 day fits are the
steepest. The 21–42-day fits are only marginally negative, which is what bounds how far the model may
extrapolate the last week.

**Counterweight, and it is authoritative.** WHO external situation report 18 (data as of 13 September)
records **1 674 confirmed cases in 24 Aug – 13 Sep against 1 782 in the preceding 21 days, −6.1 %**, and
deaths −14.7 % — "the national decline masks a pronounced geographic redistribution": Ituri **−25.0 %**
(1 338 → 1 004), Haut-Uélé **−16.7 %** (120 → 100), **Nord-Kivu +76.1 %** (314 → 553), Tshopo 8 → 13,
Bas-Uélé 2 → 3, Sud-Ubangi 1. Forty-nine of the 62 affected health zones (79.0 %) reported at least one
case in that window; six of the seven provinces have active transmission; the outbreak is
"**uncontrolled and increasingly heterogeneous**". That block comparison **ends on 13 September and
therefore contains none of the new week** — it is the conservative bound on a decline, not evidence
against it.

### 2.2 Composition — the extension surge of the last two runs has collapsed

INSP daily provincial confirmations, complete 7-day windows:

| component | 30 Aug – 5 Sep | 6 – 12 Sep | **13 – 19 Sep** | r /day (7 d) | r /day (14 d) | ×/week | Rt |
|---|---|---|---|---|---|---|---|
| **Ituri** | 50.57 | 41.29 | **42.57** | **+0.0044** | −0.0123 | ×1.031 | 1.07 |
| **extension** | 29.86 | 43.86 | **24.86** | **−0.0811** | −0.0131 | ×0.567 | 0.19 |
| *of which* **North Kivu** | 24.57 | 38.43 | **19.00** | **−0.1006** | −0.0184 | ×0.494 | 0.10 |
| *of which* Haut-Uélé | 4.71 | 4.29 | 4.00 | −0.0099 | −0.0117 | ×0.933 | 0.86 |
| *of which* **Tshopo** | 0.43 | 0.86 | **1.57** | **+0.0866** | +0.0928 | ×1.833 | 2.94 |
| *of which* Bas-Uélé | 0.14 | 0.14 | 0.29 | — | — | — | — |
| *of which* Sud Ubangi | 0.00 | 0.14 | 0.00 | — | — | — | — |
| **national** | 80.43 | 85.14 | **67.43** | **−0.0333** | **−0.0126** | ×0.792 | 0.57 |

Incidence-weighted 7-day blend **−0.02714/day**; 14-day blend **−0.01259/day**. Those two numbers bracket
everything the model does.

**The lesson that sets the shrinkage.** Both component rates have now mean-reverted violently in two
consecutive runs. The 2026-09-08 run centred Ituri at −0.0020 and realised −0.0290; the 2026-09-15 run
then centred Ituri at −0.0240 and realised **+0.0044**. The same run centred the extension at +0.0455 and
realised **−0.0811**. **Full re-centring on the last week has been wrong twice in a row, in opposite
directions each time.** This run therefore centres each component roughly midway between its 7-day and
14-day figures rather than on the 7-day alone (§3.0).

### 2.3 The laboratory control — half the national decline is a testing contraction

`npi_summary.json`, positives and samples per province per day. Window A = 6–12 Sep (the 4 days with a
national laboratory table), window B = **13–19 Sep (all 7 days)**:

| province | A samples/d | A pos % | **B samples/d** | **B pos %** | samples ratio | positivity ratio | verdict |
|---|---|---|---|---|---|---|---|
| **Ituri** | 305.8 | 14.15 | **187.3** | **22.73** | **×0.613** | **×1.607** | flat counts on **38.7 % fewer tests** → **testing contraction**, not stability |
| **North Kivu** | 146.5 | 24.40 | **156.4** | **12.15** | **×1.068** | **×0.498** | halved counts on **more** tests at **half** the positivity → the decline is **real** |
| Haut-Uélé | 69.8\* | 6.09\* | 22.4 | 17.83 | ×0.322 | ×2.927 | \*window A is dominated by a 236-sample mass-screening day (10 Sep) |
| Tshopo | 10.2 | 4.88 | 6.9 | 22.92 | ×0.669 | ×4.698 | the "rebound in Tshopo" INSP reports on 17–18 Sep is visible in positivity too |
| **NATIONAL** | 539.2 | 15.58 | **376.3** | **17.92** | **×0.698** | ×1.150 | **throughput −30.2 %, positivity +2.34 points** |
| NATIONAL ex-Haut-Uélé | 469.5 | 16.99 | 353.9 | 17.92 | ×0.754 | ×1.055 | the same picture with the mass-screening day removed |

Applying the Russell-style correction (adjusted ∝ reported × √(p/p_ref)):

| | reported ×/week | positivity ×/week | **adjusted ×/week** | r_reported /day | **r_adjusted /day** |
|---|---|---|---|---|---|
| Ituri | ×0.984 | ×1.607 | **×1.248** | −0.0023 | **+0.0316** |
| North Kivu | ×0.531 | ×0.498 | ×0.375 | −0.0903 | −0.1401 |
| national ex-HU | ×0.795 | ×1.055 | ×0.817 | −0.0327 | **−0.0289** |

Two things follow, and they go in opposite directions.
**(a) At the national level the correction is small** (−0.0327 → −0.0289/day): Ituri's positivity rise is
largely offset by North Kivu's fall, so the *reported* national decline is only mildly overstated.
**(b) At the component level it is decisive**: Ituri's true incidence may well be *rising* while its
reported count is flat, and North Kivu's true decline may be steeper than reported. That is why the
model's Ituri rate carries a **wide positive tail and an explicit "testing recovery" branch** (§3.0)
rather than a raised median: the deliverable forecasts **reported** counts, and if Ituri's sample volume
stays depressed, reported counts stay flat whatever the true incidence does. The upside belongs in the
tail, not the centre. This is exactly the Höhle & an der Heiden warning — a non-stationary delay/
ascertainment process "creating a misleading impression of declining trends".

**Why throughput fell is not a laboratory problem.** WHO records **26 active laboratories** and a combined
capacity of **more than 4 700 samples/day** as of 13 September, with RadiOne platforms returning results
in under an hour and a Ugandan mobile laboratory activated in Butembo. The binding constraint is field
**sample submission**: Ituri's community-engagement reporting covered only **8 of 28 health zones (29 %)**
on 17 September, 11/28 on 18 and 13/28 on 19, with no numerical data on interventions around cases; alerts
are "weakly encoded in the DHIS2 Tracker"; mobility for supervision is insufficient at Rwampara and Bunia;
the Avakubi point of control is still closed by insecurity; and on 19 September only **three alerts in 24
hours** were notified across all points of entry and control nationally.

### 2.4 The seventh-province story moves north — Dungu, on the South Sudan border

INSP situation report n° 127 (18 September) declares **Dungu (Haut-Uélé)** the only newly affected health
zone of the day, with **1 confirmed case which was a community death confirmed by post-mortem swab**
(zone CFR 100 %). The report **states that the zone borders South Sudan and that cross-border surveillance
must consequently be strengthened**, and INSP repeats that in its key messages for 19 September. Haut-Uélé
rises to 7 of 13 health zones affected; the country to 63 of 167.

Three features make this the structural news of the week: the index case was **found only at death**, so
the chain was invisible; Haut-Uélé is the province with the weakest border surveillance in the country
(POE completeness **54.5 % → 63.6 % → 71.4 %** over the period, four to five crossings failing to report
for want of connectivity, a body at the PK10 Poko-road control point **forcibly recovered by the family
before swabbing** on 17 September); and Haut-Uélé's own laboratory positivity **rose to 17.83 % for the
week and 26.3 % on 19 September** on a third of the previous week's samples. **The whole of this run's
South Sudan uplift comes from this single event** (§3.3), exactly as last week's Republic-of-the-Congo
uplift came from Sud Ubangi.

Meanwhile **Sud Ubangi** reported no new confirmed case this week but **two community deaths on
18 September whose samples were sent to INRB with results awaited**; its contact follow-up denominator was
finally re-measured (41.0 % carried unchanged 13–16 Sep → 73.5 % on 17 → 100 %, 42/42, on 18) and its alert
indicators went dark again on 19 September.

### 2.5 Qualitative frame — what pushes each way

**Downward (the decline is partly real).** North Kivu's positivity halved on more tests. Seven health
zones had gone ~42 days without a case by 13 September (Adja, Kambala and Mahagi in Ituri; Goma in North
Kivu; Miti-Murhesa in South Kivu; Lubunga and Wanie-Rukula in Tshopo). POE reporting completeness
recovered to **95.6 % (16 Sep)** and **96.2 % (19 Sep)** with all strategic crossings functional.
Case-management capacity is no longer the binding constraint in the epicentre: Ituri ran **439 patients
for 1 015 beds (43.3 %)** on 19 September, cumulative recoveries reached **1 879**, and a dedicated
treatment-centre staff training site opened with its first 30 trainees.

**Upward / cautionary (the decline is partly artefact).** The 30 % throughput collapse of §2.3. Contact
follow-up **relapsed to 79.9 % on 19 September** from 87.8 % the day before, INSP attributing it to falling
reporting completeness, on a denominator that moved 29 873 → 31 902 → 30 541 → **32 958** inside four days
(the report for 16 September even describes 87.6 % as "more or less similar to the previous day (87.6 %)"
when the previous day published 87.4 %). WHO records the week 7–13 September as contact workload up
24 312 → 26 373 with average follow-up **down 86.9 → 85.6 %**. North Kivu's standardised treatment
capacity is **95.6 % occupied with 42.0 % of its patients cared for outside standard structures and no
bed at Butembo or Katwa**; Bas-Uélé still has **no CTE/CT and no ambulance** and was still searching for
never-seen contacts at the **35th day in Buta** and the 23rd in Ganga, Poko and Viadana; two patients
refused transfer to a treatment centre (Komanda and Bey, 16–19 Sep) and Ituri transferred **0 of its 1**
validated suspect on 19 September; North Kivu's Butembo-axis control points have **no security support and
their providers are threatened**; Tshopo is rebounding.

### 2.6 No pharmaceutical brake is assumed

`pharma_summary.json` records that, after reviewing additional evidence on **19 August 2026**, WHO's
**SAGE concluded that the available evidence remains insufficient to support programmatic use of ERVEBO
against Bundibugyo virus disease and that its efficacy against BVD in humans remains unknown**, WHO
recommending its use for BVD **only within a research protocol**. The 70 000 ICG-allocated doses are split
20 000 (Phase 3 trial) / 20 000 (BRAVO observational effectiveness study) / 30 000 (frontline workers under
separate research protocols with informed consent). BDBV-specific candidates (Oxford ChAdOx1, Moderna
mRNA-1469) are in **Phase 1**, with initial Oxford results only expected at end-September 2026.
Ring vaccination continues to expand geographically (Tshopo, Bas-Uélé, Haut-Uélé, Ituri, and 300 doses
acquired in Sud Ubangi on 15 September) but **none of it is BDBV-effective in-window**. Accordingly **no
pharmaceutical-driven decline is built into any of the five deliverables**; the only modelled brakes are
non-pharmaceutical.

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, **both** relaxing toward a common long-run rate (a
−0.08/day collapse cannot persist for a month any more than a +0.05/day surge could):

```
r_c(t) = r_inf + (r_c0 − r_inf)·e^{−t/τ}                for c ∈ {Ituri, extension}
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}     soft reporting ceiling
```

with `λ_I(0) = 298/7 = 42.5714`, `λ_E(0) = 174/7 = 24.8571` (sum **67.4286**, the flat baseline), and

| parameter | value | justification |
|---|---|---|
| `r_I ~ N(−0.0060, 0.0170)` trunc [−0.050, **+0.045**] | centred midway between Ituri's 7-day (+0.0044) and 14-day (−0.0123) rates, shaded down by the 17-day national fit | the **wide positive truncation carries §2.3's +0.0316/day positivity-adjusted rate**: a recovery of Ituri's sample volume is an upside on *reported* counts |
| `r_E ~ N(−0.0400, 0.0230)` trunc [−0.100, +0.030] | centred between the extension's 7-day (−0.0811) and 14-day (−0.0131) rates | North Kivu's positivity halving on more tests earns a genuinely steep centre; §2.2's mean-reversion lesson forbids taking −0.0811 at face value |
| `r_inf ~ N(−0.0040, 0.0120)` | the 28/35/42-day fits (−0.0018 / −0.0026 / −0.0046) | |
| `τ ~ U(10, 26) d` | | |
| `cap ~ logN(log 250, 0.34)` | lowered from 270 | the ceiling is field sample submission, not laboratory capacity |

Incidence-weighted anchor rate
**r = (42.5714·(−0.0060) + 24.8571·(−0.0400)) / 67.4286 = −0.01853/day = ×0.8783/week, Rt = 0.741** —
between the 21-day fit (−0.0087) and the 14-day fit (−0.0241), and *above* the 7-day component blend
(−0.02714). For scale: the 2007 Uganda outbreak's **post-intervention** Rt was 0.50 (EID 2026). This
outbreak is declining but is **not yet a controlled outbreak**.

A change point occurs with probability **0.54** at `t ~ U(0.5, 24) d`, in three branches:
**control consolidates 0.22** (Ituri −0.026, extension −0.042: the national decline becomes uniform),
**Ituri testing recovery 0.20** (Ituri **+0.032**, extension −0.008: sample volume returns and the
suppressed cases surface as reported cases), **extension re-escalation 0.12** (Ituri 0.000, extension
+0.028: Tshopo's rebound and Haut-Uélé's rising positivity generalise). The middle branch is new and is
the direct model expression of §2.3.

Deaths per draw = `CFR · Σ_t [0.6116·λ(t) + 0.3884·λ(t−7)]`, with the **0.6116/0.3884 split measured**
from the cohort week (137 community post-mortem-swab + 87 intra-CTE = 224 confirmed deaths 13–19 Sep;
community share **61.16 %, down from 68.27 % and 71.97 %**) — community-swab deaths are confirmed the same
day the case is, so only the intra-CTE part carries the ~7-day lag. The `t ≤ 0` arm uses the **observed**
pre-anchor series (58, 87, 59, 71, 66, 73, 58), not a flat assumption. `CFR ~ N(0.480, 0.052)` truncated
[0.335, 0.655], `CFR_DRIFT = 0.000`. Reporting noise: negative-binomial overdispersion (k = 24 cases,
19 deaths — **widened from 30/22** because the week's surveillance indicators swung far harder than its
counts), routine retrospective add-on ×1.005/×1.010 (no documented harmonisation since 2026-08-22), a
lumpy-harmonisation event (p = 0.15/0.18, +0.8–7.0 %), and model-immaturity inflation of
1.0 / 4.5 / 9.0 / 14.0 % of log-scale SD at +1…+4 (also widened).

### 3.1 Numbers — 16 rows/country

Median path (`new` is per weekly window; +1 spans 8 days):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 8 d | **494** | 61.8 | **8 166** | **243** | 30.4 | **3 942** | 0.4827 | 0.4919 |
| +2 | 7 d | **394** | 56.3 | **8 560** | **195** | 27.9 | **4 137** | 0.4833 | 0.4949 |
| +3 | 7 d | **370** | 52.9 | **8 930** | **181** | 25.9 | **4 318** | 0.4835 | 0.4892 |
| +4 | 7 d | **352** | 50.3 | **9 282** | **171** | 24.4 | **4 489** | 0.4836 | 0.4858 |

**Arithmetic.** Cumulative is the anchor plus the running sum of the *median* weekly-new, exactly:
7 672 + 494 = 8 166; + 394 = 8 560; + 370 = 8 930; + 352 = 9 282. Deaths: 3 699 + 243 = 3 942; + 195 =
4 137; + 181 = 4 318; + 171 = 4 489. Both cumulative floors are enforced at every quantile
(`cumulative ≥ anchor`, asserted). Every cumulative CFR (0.4827–0.4836, pinned to the anchor's own 0.4821)
and every marginal CFR (0.4858–0.4949) lies inside the BDBV reference band **0.330–0.548**, and both sit
between the observed 7-day marginal (0.4746) and 14-day marginal (0.4906).

**A falling, decelerating median.** From 67.43/day at the anchor to **50.3/day at +4, −25.4 % over four
weeks**. That is a genuine turn — the first this series has published — but it is **deliberately shallower
than the last week alone implies**: extrapolating the 7-day component blend (−0.02714/day) would give
9 026 at +4, and the raw 12-day fit 8 880. The damping (`τ`, `r_inf`) and the testing-recovery branch do
that work. No turning point is *imposed*; §3.2 supports the one that is there.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each baseline within this
run's own predictive distribution):

| baseline | +4 cum cases | percentile |
|---|---|---|
| 12-day fit r = −0.0364 | 8 880 | 6.6 % |
| component blend, 7-day r = −0.02714 | 9 026 | 15.7 % |
| 14-day fit r = −0.0241 | 9 079 | 20.3 % |
| this run's anchor rate r = −0.01853 held constant | 9 185 | 30.8 % |
| **this run's median** | **9 282** | **41.7 %** |
| component blend, 14-day r = −0.01259 | 9 310 | 44.9 % |
| 21-day fit r = −0.0087 | 9 400 | 54.6 % |
| medRxiv ensemble, w = 0.85 on the flat baseline | 9 545 | 68.5 % |
| 35-day fit r = −0.0026 | 9 556 | 69.4 % |
| 28-day fit r = −0.0018 | 9 577 | 71.2 % |
| flat 7-increment baseline, 67.43/d (medRxiv's best point forecast for cases) | 9 627 | 75.1 % |

All eleven baselines fall between the 7th and 76th percentiles, four below the median and six above. The
distribution neither dismisses the flat baseline the literature favours (75.1 %, *high* but inside) nor
extrapolates the steepest fits (6.6 %). Deaths: the flat 32.00/day death baseline lands at **69.0 %**, the
21-day death fit (−0.0128) at **37.2 %** and the 14-day death fit (−0.0406) at **3.4 %** — the model
declines to follow the death series all the way down, **because the entire death decline is in the
community-swab route** (28.33 → 19.57/day, −31 %) while the intra-CTE route barely moved (13.17 →
12.43/day, −6 %), and community swabs ride the same sample-submission system that contracted 30 %. This is
the same methodological call the 2026-09-08 run made in the opposite direction, and it was vindicated then.

**Intervals** are banded on the cumulative *increment* and widen monotonically with horizon (90 %
cumulative-case width 561 → 685 → 911 → 1 273; asserted). Measured against the median increment — which is
what is actually banded — they are **wider than last run's**: +1 = 561/494 = **113.6 %** (last run 86.3 %)
and +4 = 1 273/1 610 = **79.1 %** (last run 75.7 %). At +1 the 90 % band on new cases is **342–688**,
justified by the 0.596 `unreported_this_week` of §3.5 and the throughput collapse. All values are
non-negative integers.

**Uganda (16 rows).** Outbreak declared over; the forecast is a **re-introduction watch**. Weekly
re-importation hazard from a Laplace estimate on the realised silent period, scaled to current source
intensity: last confirmed case 2026-06-21, **90 silent days = 12.857 weeks**, so
`0.5/(12.857+1) = 0.036082`/week; DRC has averaged `7 672/128 = 59.94` confirmed/day since the first case
on 2026-05-14 against **67.43/day** now, an intensity scale of **×1.12498** → **h = 0.040592/week**.
Cumulative `P(≥1 new confirmed case) = 1 − (1−h)^{days/7}` = **0.0463 / 0.0850 / 0.1221 / 0.1577**
(last run 0.0509 / 0.0933 / 0.1338 / 0.1725, −8 %). Medians and both 50 % bounds stay at 20/2; the 95th
percentile carries **+1 case** at every horizon and **+1 further case** at +3/+4 where
`p × P(cluster ≥ 2) = p × 0.450 ≥ 0.05`. **Flagged honestly:** the strict 95th percentile for *new* cases
at +1 is 0 (p = 0.0463, just below 0.05), and for *deaths* it is 0 at +1/+2; both are floored at 1 rather
than collapsed to zero, so a rare event is not published as impossible. Cluster-size prior
{1:0.55, 2:0.22, 3:0.12, 5:0.08, 9:0.03} is the realised Uganda experience (15 imported → 5 local).

*Why Uganda's hazard falls again:* the Laplace clock advanced a week (11.86 → 12.86 weeks of silence,
−7.8 %) and the intensity scale fell slightly (1.149 → 1.125) as DRC incidence dropped below its own
rising to-date mean. The **corridor composition also weakened**: Ituri's Uganda-facing zones are now
quiet — **Mahagi ended (last case 2026-07-27), Ariwara and Aungba silent, Aru's last case 2026-08-28** —
while North Kivu's Rwenzori front (Mutwanga, last case 2026-09-17; Beni 09-19) remains active but the
province's incidence halved. No additional multiplier is invented in either direction.

### 3.2 Turning points — 40 rows/country

Regimes are classified on the **latent** path (before reporting noise), by the **net** change of the
weekly growth factor at the **endpoint** of +k against now — `ḡ_k = (λ(t_k)/λ(0))^{7/t_k}` versus
`g_now = exp(7·r_pre)`, with a ±7 % tolerance band. **Because `g_now = ×0.8783/week < 1` this run, the
regime labels read as follows:** `continued_trend` = the decline continues at about −12 %/week;
`peak_decline` = the decline becomes materially **steeper**; `plateau` = the decline **flattens out**
without turning up; `reacceleration` = the curve turns **up**. Up-then-down still scores by where it ends.

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 | 0.86 | 0.01 | 0.08 | 0.05 | **0.14** |
| +2 | 0.63 | 0.04 | 0.26 | 0.07 | **0.37** |
| +3 | 0.49 | 0.07 | 0.35 | 0.09 | **0.51** |
| +4 | 0.42 | 0.11 | 0.36 | 0.11 | **0.58** |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.86 | 0.01 | 0.12 | 0.01 | **0.14** | ≤ 0.14 ✓ |
| +2 | 0.65 | 0.03 | 0.31 | 0.01 | **0.35** | ≤ 0.37 ✓ |
| +3 | 0.52 | 0.06 | 0.38 | 0.04 | **0.48** | ≤ 0.51 ✓ |
| +4 | 0.45 | 0.10 | 0.39 | 0.06 | **0.55** | ≤ 0.58 ✓ |

Death regimes are attenuated by a maturity factor **0.65 / 0.80 / 0.89 / 0.95** and capped at 0.95 × the
case value at the same horizon, because 38.8 % of confirmed deaths carry a ~7-day lag. The death baseline
`mu_now` uses the same 0.6116/0.3884 blend, so the comparison is like-for-like. All four regimes sum to
exactly 1.00 at 2 dp; `continued_trend + any_substantial_change = 1` by construction; every value is
interior (0.01 floor); values may be non-monotone across horizons, and here they rise, as regime
uncertainty should.

**`any_substantial_change` rises sharply, 0.45 → 0.58 at +4.** Three reasons, all evidential:
(i) the regime being asked to persist is now a **−12 %/week decline**, which is intrinsically less durable
than the near-flat regime of the last two runs; (ii) the **testing-recovery branch (p = 0.20)** is a
genuinely new source of regime change with no analogue in previous runs; and (iii) the components' rates
are **0.046/day apart** with Ituri 63 % of incidence, so which one wins matters more than ever.

**Why `plateau` (0.36) is the largest substantial change at +4, and `peak_decline` only 0.11.** These are
not symmetric. The damping pulls both component rates toward `r_inf ≈ −0.004`, so the single most likely
departure from "the decline continues at −12 %/week" is that it **flattens** toward a stubborn tail of
40–55 confirmations/day — which is precisely what the 28/35/42-day fits (−0.0018/−0.0026/−0.0046) have
been saying for a month. For `peak_decline` the curve would have to fall *faster* than −12 %/week for four
weeks, and only the consolidation branch produces that. The median path sits almost exactly on the
continued_trend/plateau boundary: its endpoint growth factor is **ḡ₄ ≈ ×0.926/week** against
`g_now = ×0.878`, a ratio of 1.054 — inside the ±7 % tolerance, but only just. **That is the honest
statement of this week's uncertainty**, and it is why `continued_trend` and `plateau` between them carry
0.78 of the mass at +4.

**Coherence test for a declining median** (the mirror of last run's "continued + reaccel > 0.5"):
`continued_trend + peak_decline` = **0.91 / 0.70 / 0.58 / 0.53** at +1…+4, a majority at every horizon
(asserted), and `reacceleration < continued_trend` at every horizon (asserted).

**Uganda** (outbreak closed, so a "regime change" *is* a re-introduction): `reacceleration = 0.70·p`,
`plateau = 0.30·p`, `peak_decline` floored at 0.01, with `p` the §3.1 hazard. Cases `any` =
**0.05 / 0.10 / 0.14 / 0.17**, deaths `any` = **0.03 / 0.05 / 0.07 / 0.08** (scaled by
`P(≥1 death | importation) = 0.451`); death ≤ case at every horizon ✓.

### 3.3 Spillover — 8 rows/neighbour + 8 ANY = 88 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's mean latent daily path, not chosen**.
Because that path now **declines**, the exportation hazard is **front-loaded**:
`F = 0.299 / 0.541 / 0.773 / 1.000` against **0.276 / 0.517 / 0.759** for elapsed time alone — the exact
mirror of last run, where a rising path back-loaded it to 0.243/0.475/0.726. Two detection-speed profiles
bracket it (`F_fast = 0.356/0.611/0.822/1.000`, `F_slow = 0.271/0.511/0.757/1.000`, the same offsets used
last run). Uganda alone uses the exact constant-hazard curve of §3.1, so its spillover row and its
numbers-deliverable hazard are the *same number*. `local_transmission(+k) = imported(+k) · c_i · τ_k`
with **τ = 0.24/0.45/0.62/0.75**, the fraction of a 15.3-day serial interval's onward-generation-detection
time elapsed by each horizon.

| neighbour | p(imported,+4) | prev | c_i | profile | p(local,+4) | evidence, and change from 2026-09-15 |
|---|---|---|---|---|---|---|
| **South Sudan** | **0.162** | 0.145 | 0.38 | slow | 0.046 | **Up 12 %, and it takes the top slot for the first time.** **Dungu health zone, which INSP states borders South Sudan, was newly affected on 18 September through a community death confirmed only at post-mortem** (§2.4), and INSP added the reinforcement of cross-border surveillance with South Sudan to its key messages on 18 *and* 19 September. Haut-Uélé's POE completeness ran 54.5–71.4 % with four to five crossings offline; a body at PK10 Poko road was **forcibly recovered by the family before swabbing**; the province's laboratory positivity rose to 17.8 % for the week and 26.3 % on 19 Sep on a third of the samples. Weak detection cuts both ways → F_slow, highest `c_i`. |
| **Uganda** | **0.158** | 0.172 | 0.30 | const | 0.035 | **−8 %, mechanically** (Laplace clock +1 week, intensity ×1.149 → ×1.125). The Ituri/West Nile corridor has gone quiet — **Mahagi ended, Ariwara and Aungba silent, Aru's last case 2026-08-28** — and North Kivu's Rwenzori front stays active (Mutwanga 17 Sep, Beni 19 Sep) but on halved provincial incidence. Against: 0 contacts under monitoring, outbreak over since 28 Jul, four laboratories including two mobile at **Bwera and Arua**, and a demonstrated 5-local-from-15-imported record → `c_i = 0.30`. |
| **Rwanda** | **0.068** | 0.108 | 0.20 | fast | 0.010 | **Down 37 %, the largest fall of the ten.** North Kivu — last run's engine — halved, 38.43 → 19.00/day, with positivity 24.40 → 12.15 % on **more** samples: a real, laboratory-corroborated decline. **Goma has still reported no confirmed case for ~42 days.** Rwanda completed a repeat readiness assessment → F_fast, low `c_i`. |
| **Central African Republic** | **0.060** | 0.072 | 0.36 | slow | 0.017 | **Down 17 %** with the national intensity, but the fall is damped: **Bas-Uélé reactivated** (Viadana, 2 confirmed 15 Sep) while still having **no CTE/CT and no ambulance**, activating only 14–16 of its 41 points of control (34–39 %) with **no trained health personnel**, and still searching for never-seen contacts at the 35th day in Buta. **Sud Ubangi's two community deaths of 18 September are still awaiting INRB results.** → F_slow. |
| **Republic of the Congo** | **0.045** | 0.055 | 0.30 | slow | 0.012 | **Down 18 %.** Sud Ubangi added no confirmed case this week, but its alert indicators went dark again on 19 September, its two pending community-death samples are unresolved, and the **fluvial corridor is rebounding** — Tshopo 0.86 → 1.57/day with positivity 4.88 → 22.92 % (Makiso-Kisangani and Tshopo HZ both notified on 19 Sep). The fall is therefore smaller than the national −21 %. |
| **Burundi** | **0.019** | 0.026 | 0.26 | slow | 0.004 | **Down 27 %** with North Kivu and a closed South Kivu episode, but its facing crossings — **Kavimvira, Kalundu Port SNCC and Baraka — still have no isolation facility whatsoever** and South Kivu's POE completeness is stuck at **55.6 %**. Burundi remains the only one of the nine without a completed repeat readiness assessment → F_slow. |
| **Kenya** | **0.018** | 0.024 | 0.16 | fast | 0.002 | Down 25 %, tracking Uganda. No border with an affected province; exposure via Uganda and the Nairobi hub; isolation units assessed, SOPs finalised → lowest `c_i`. |
| **Tanzania** | **0.014** | 0.019 | 0.20 | fast | 0.002 | Down 26 %. Lake Tanganyika/Kigoma and the Uganda border; far from active zones; readiness assessment completed. |
| **Zambia** | **0.006** | 0.008 | 0.22 | fast | 0.001 | Marginal. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | **0.005** | 0.006 | 0.24 | fast | 0.001 | Marginal Congo-River-basin neighbour, inside INSP's "Fluvial Corridor" framing. |
| **ANY_NEIGHBOUR** | **0.445** | 0.491 | — | — | **0.121** | `1 − ∏(1−p_i)` computed from the published 3-dp values, so the aggregate row is exactly reproducible from the CSV. |

`ANY(imported)` = **0.156 / 0.269 / 0.364 / 0.445**; `ANY(local)` = **0.015 / 0.042 / 0.079 / 0.121**.
Bounds hold at every horizon and both events (asserted); at +4,
`max p_i = 0.162 ≤ ANY = 0.445 ≤ Σ p_i = 0.555`. All values are interior with a 0.001 floor.

**Calibration against a Laplace benchmark.** Excluding Uganda, the nine other neighbours have recorded
**0 importations in 127 days = 163.3 country-weeks**, giving a Laplace rate `0.5/164.3 = 0.003043`/country-week.
Two documented scalings: **×1.125** for present intensity (67.43 confirmed/day against the outbreak-to-date
mean 7 672/128 = **59.94**/day), and a frontier-exposure factor **measured, not asserted** — the northern
frontier (Haut-Uélé + Bas-Uélé) runs at 4.29/d against its to-date mean 2.47/d = **×1.73**, the eastern
frontier (North Kivu) at 19.00/d against its to-date mean 11.04/d = **×1.72** (down from ×3.62 last run).
Over the 37.29 country-weeks of the four-week window:

- frontier ×1.73 → expected 0.2209 → **P(any of nine) ≈ 0.198**
- frontier ×1.85 → expected 0.2362 → **P ≈ 0.210**
- frontier ×2.10 → expected 0.2681 → **P ≈ 0.235**

These nine imply **0.341** (verified in code from the published 3-dp values), a margin of **+45 %** over
the most generous benchmark. **The margin is smaller than it looks and it is deliberate.** The benchmark
is a pure-frequency null computed from *provincial* incidence ratios, and both of those ratios collapsed
this week for the same reason the case count did. It cannot see the three things that actually changed:
**a confirmed case in a health zone that directly borders a neighbour country, found only at post-mortem,
with INSP itself calling for cross-border surveillance with that country**; **Sud Ubangi's unresolved
community-death samples in a province that transmits no alert data**; and a **30 % national contraction in
sample submission**, which is exactly the condition under which an exported case leaves undetected. Note
also that the aggregate fell 0.491 → 0.445 (−9 %) while the national count fell 21 % — the difference is
the South Sudan front. Uganda's much higher realised rate is treated as **not transferable**: its
importations rode a specific Bunia → Hoima/Kampala private medical-referral corridor.

### 3.4 Underreporting — present-state nowcast, 6 rows/country

One reporting-rate distribution per country × metric, carried through the **same quantiles** into
`underreporting_rate = 1 − r` (quantiles reversed) and `underreporting_factor = 1/r`.

**Signals triangulated for DRC, and which way each moved this run:**

1. **Testing / laboratory — the dominant signal this week, and it deteriorated badly.** National sample
   throughput fell **539.2 → 376.3/day (−30.2 %)**, or −24.6 % excluding the Haut-Uélé mass-screening day,
   while national positivity **rose 15.58 → 17.92 %**. Ituri, 63 % of incidence, took **38.7 % fewer**
   samples at **1.61×** the positivity. Because reported cases *are* the day's laboratory positives
   (§1.3.4), that is a direct, mechanical loss of case ascertainment. → **case rate down, materially.**
2. **Observed-vs-expected CFR — the constraint.** Crude CFR among confirmed = 3 699/7 672 = **48.21 %**,
   against a historical confirmed-case range of **33 % (Isiro 2012) to 40 % (Bundibugyo 2007)** and the
   new EID 2026 estimate of **25.1–31.4 %** for 2007 (all ascertained cases). The adopted pair
   0.545/0.610 implies `CFR_true ≈ 0.4821 × 0.545/0.610 =` **43.1 %** — still above the historical
   confirmed-case band, but **1.0 point closer to it than last run's 44.1 %**, and the residual gap is
   defensible for an outbreak in which 61 % of confirmed deaths are community deaths, North Kivu's
   standardised beds are 95.6 % occupied with 42 % of patients cared for outside standard structures, and
   Bas-Uélé has no treatment centre at all.
3. **Community deaths — ambiguous this week, deliberately read as mixed.** The community post-mortem-swab
   share of confirmed deaths fell again, **68.3 → 61.2 %**. Read one way that is good (more deaths captured
   inside the care pathway; recoveries reached 1 879 and Ituri ran 85 admissions against 74 exits on
   19 Sep). Read the other way it is bad: **community deaths fell 28.33 → 19.57/day (−31 %) while intra-CTE
   deaths fell only 13.17 → 12.43/day (−6 %)**, and post-mortem swabbing rides the same contracted
   submission system — a body at PK10 Poko road was **forcibly recovered by the family before swabbing**
   (17 Sep) and a body at Uguro (Mahagi) **was not swabbed** (14 Sep). → **death rate down, but less than
   cases.**
4. **Contact follow-up — relapsed.** **79.9 % on 19 September** (26 319 of 32 958) after 87.8 % the day
   before, INSP attributing the fall to reporting completeness; Haut-Uélé weakest at 73.6 % and Ituri down
   to 79.2 %. WHO records average follow-up for 7–13 September **down 86.9 → 85.6 %** on a workload up
   24 312 → 26 373. The denominator itself moved ±8–15 % inside four days. → **negative.**
5. **Care-seeking and access barriers.** Two validated suspects refused transfer to a treatment centre
   (Komanda 16 Sep, Rwampara 14 Sep); Ituri transferred **0 of 1** validated suspect on 19 September;
   North Kivu has **no bed at Butembo or Katwa**; Bas-Uélé has **no CTE/CT and no ambulance** and was
   still tracing never-seen contacts at day 35; North Kivu's Butembo-axis crossings have no security
   support and their providers are threatened; Avakubi remains closed by insecurity. → **negative.**
6. **Reporting completeness — the one clear improvement.** POE completeness recovered to **95.6 %
   (16 Sep)**, 93.9 %, 92.1 % and **96.2 % (19 Sep)** with all strategic crossings functional, and
   Sud Ubangi's contact follow-up was finally re-measured (41.0 % → 100 %). Against: only **three POE
   alerts in 24 hours nationally** on 19 September; Sud Ubangi's alert indicators back to "not available";
   Ituri's community-engagement reporting at **29–46 %** of its health zones; Haut-Uélé transmitting no
   continuity-of-care data on 19 September. → **mixed, net small positive.**

**Adopted (`reporting_rate`).**

| country | metric | median | 50 % | 90 % | factor (90 %) | prev median |
|---|---|---|---|---|---|---|
| DRC | cases | **0.545** | 0.462–0.625 | 0.350–0.722 | **1.83** (1.39–2.86) | 0.580 |
| DRC | deaths | **0.610** | 0.530–0.688 | 0.420–0.780 | **1.64** (1.28–2.38) | 0.635 |
| Uganda | cases | **0.515** | 0.412–0.606 | 0.285–0.712 | **1.94** (1.40–3.51) | 0.548 |
| Uganda | deaths | **0.575** | 0.465–0.668 | 0.315–0.765 | **1.74** (1.31–3.17) | 0.598 |

Both DRC rates **fall**, reversing last week's rise: cases 0.580 → 0.545 (−6.0 % relative), deaths
0.635 → 0.610 (−3.9 %). Cases fall further than deaths because signals 1 and 4 bear directly on case
finding, while death ascertainment still has the post-mortem-swab route and an expanding CTE network.
The resulting ratio 0.545/0.610 = **0.893** (prior 0.913) *widens* the case-vs-death ascertainment gap,
which is what signal 1 requires, and pulls the implied true CFR toward the literature. Note the fall is
**far smaller than the 30 % throughput collapse** — deliberately: positivity rose, so the narrower tested
population is much more heavily selected, and a reporting rate is not proportional to test volume.
90 % widths are **wider** than last run (cases 0.372 vs 0.345; deaths 0.360 vs 0.341). **No quantile
reaches 1.0.**

**Uganda.** `reporting_rate(Uganda) ≤ reporting_rate(DRC)` is honoured at **every one of the five
quantiles** for both metrics (asserted). The substantive argument is the small-denominator blind spot:
with 20 confirmed cases a single missed 3-case chain moves ascertainment from 1.00 to 0.87; active BDBV
case-finding has been stood down for twelve weeks (0 contacts under follow-up, dashboard un-updated for
53 days); and WHO's own records carry **1 probable case and 1 probable death** alongside the 20/2
confirmed — a documented in-repo gap of exactly the kind being estimated. **Countervailing evidence,
recorded:** 3 525 persons tested for 20 confirmed cases (0.57 % positivity), all 831 listed contacts
completed follow-up, and two mobile border laboratories remain operational at Bwera and Arua.

### 3.5 Late reporting — recent-week backfill, 18 rows/country

Cohort = the week ending **2026-09-20**, of which **6 of 7 days (14–19 Sep) are in hand** — identical
truncation geometry to the last run, so the two are directly comparable.

`unreported_this_week = (permanent undercount) + (recoverable right-truncation)`, built from **one**
number per country × metric so the three quantities are coherent by construction:

```
phi_eff   = (6/7) · PHI_ONYR            share of the week's eventual cohort already in hand
recov     = (1 − phi_eff) · rho         recoverable, i.e. will backfill
perm      = 1 − rho                     permanent, i.e. will never be reported  (= §3.4)
u0        = perm + recov · s_q          s_q the delay-shape multiplier at each quantile
still_+k  = u0 − Σ_{j≤k} late_+j        with Σ_k late_+k = recov · s_q  ⇒ still_+4 = perm
```

| country | metric | `PHI_ONYR` | prev | phi_eff | recoverable | `unreported_this_week` (median) | still_+4 = permanent |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.865** | 0.895 | 0.7414 | 0.1409 | **0.596** | **0.455** |
| DRC | deaths | **0.795** | 0.815 | 0.6814 | 0.1943 | **0.584** | **0.390** |
| Uganda | cases | **0.745** | 0.760 | 0.6386 | 0.1861 | **0.671** | **0.485** |
| Uganda | deaths | **0.760** | 0.775 | 0.6514 | 0.2004 | **0.625** | **0.425** |

**Why both DRC values fall this run.** `PHI_ONYR` for **cases falls 0.895 → 0.865**: the bottleneck has
moved. The laboratory bench is fast and under-used (26 laboratories, RadiOne results in under an hour,
capacity above 4 700 samples/day against 376 actually run), but **field sample submission contracted 30 %**
and alert encoding in DHIS2 is weak, so within-week confirmation is *slower*, not faster. `PHI_ONYR` for
**deaths falls 0.815 → 0.795**: the same-day community-post-mortem-swab share of confirmed deaths dropped
again, **68.3 → 61.2 %**, so a larger share of the week's deaths rides the ~7-day intra-CTE route. The
delay shapes follow: DRC cases backfill **[0.670, 0.185, 0.093, 0.052]** of the recoverable mass at
+1…+4 (less front-loaded than last run's [0.710, 0.165, 0.080, 0.045]), DRC deaths
**[0.575, 0.220, 0.128, 0.077]** (more dragged still).

Quantiles are produced by an **antithetic pairing**: the draw with the *lowest* reporting rate also gets
the *slowest* backfill (`s_q` runs 0.28 → 2.60 as `rho` runs high → low), because the same system failures
produce both. A 0.950 ceiling is imposed on the **shared scale** `s_q`, not on `u0` alone, and `s_q` is
forced non-decreasing across the five quantiles so that the sorted quantile vectors of `u0`, `late_+k`
and `still_+k` are built from the same draw; the identity `u0 = Σ late_+k + still_+4` therefore holds at
all five quantiles of all four country-metric blocks (asserted to within 0.0025, together with the four
`still_+k` identities at each quantile).

`still_unreported` is non-increasing across +1…+4 at every quantile ✓; all fractions lie in [0, 1] ✓; the
90 % band on `unreported_this_week` spans **0.330–0.885** for DRC cases — deliberately wide.

---

## 4. Cross-deliverable coherence (the point of the combined pass)

Every item below is **asserted in `validate_2026-09-22.py`**, not merely stated.

**4.1 Numbers ↔ turning points.** The median case path **falls** 61.8 → 56.3 → 52.9 → 50.3/day.
Accordingly `continued_trend + peak_decline` — the two regimes that mean "the decline continues or
deepens" — is **0.91 / 0.70 / 0.58 / 0.53**, a majority at every horizon (asserted), and
`reacceleration < continued_trend` at every horizon (asserted). Conversely, because the median's *rate of
decline* decays under the damping (median ḡ₄ ≈ ×0.926/week against `g_now` = ×0.878/week), `plateau` is
a large 0.36 at +4 rather than negligible — the median path sits right on the continued_trend/plateau
boundary (ratio 1.054 against a 1.07 tolerance), which is the honest representation of this week's
uncertainty. The same latent draws generate both deliverables: there is one path, classified two ways.
The fall in the median (−25 % over four weeks, where last run it rose +17 %) and the rise in
`any_substantial_change` (0.45 → 0.58) are the *same fact* read twice.

**4.2 Numbers ↔ underreporting.** The underreporting 90 % width widened on both metrics (cases
0.345 → 0.372, deaths 0.341 → 0.360) and the numbers bands widened correspondingly **on the scale they
are actually banded on, the cumulative increment**: +1 = 561/494 = **113.6 %** of the median increment
against 86.3 % last run, +4 = 1 273/1 610 = **79.1 %** against 75.7 % (both asserted against floors).
The absolute +4 width is smaller than last run's (1 273 vs 2 064) only because the median increment is
41 % smaller. The CFR path matches the ascertainment gap exactly: reported cumulative CFR is pinned at
**0.4827–0.4836** across all four horizons (the anchor's own 0.4821), and
`CFR_true = 0.4821 × 0.545/0.610 = 0.4308` — the *reported* CFR overstates the *true* CFR by precisely
the case-vs-death ascertainment ratio 0.893, and both lie inside the BDBV band 0.330–0.548 (asserted for
every horizon, cumulative and marginal). The model's `W_SAME = 0.6116` and §3.5's `PHI_ONYR` for deaths
are the *same measurement* (the 137/224 community-swab share) used in two deliverables.

**4.3 Late reporting ↔ underreporting.** `still_unreported_+4` equals the permanent undercount by
construction and therefore equals `underreporting_rate` at the median to within rounding — DRC cases
**0.455 = 0.455**, DRC deaths **0.390 = 0.390**, Uganda cases **0.485 = 0.485**, Uganda deaths
**0.425 = 0.425** (asserted < 0.002 apart). `unreported_this_week` strictly exceeds it in every case
(0.596 > 0.455; 0.584 > 0.390; 0.671 > 0.485; 0.625 > 0.425), the difference being exactly the
recoverable right-truncation. **Backfill is therefore never double-counted as permanent undercount.**

**4.4 Late reporting ↔ numbers.** `unreported_this_week` for DRC cases is **0.596** — up from 0.555 — so
nearly three fifths of the cohort week's true cases are not yet in hand. The +1 numbers band is
correspondingly wide: **342–688 on a median of 494**, a 90 % width of **70 %** of the median and
**114 %** of the median cumulative increment (asserted > 50 % given u0 > 0.40). **The recent dip is read
cautiously and is the single most important judgement in this run**: the model anchors on the complete
week 13–19 September (67.43/day), not on the truncated 6-day window (69.0/day), and it deliberately
refuses to extrapolate the 7-day component blend (−0.02714/day, which would give 9 026 at +4, the 16th
percentile of the published distribution) precisely because §2.3 shows a third of the apparent fall is a
testing contraction rather than an epidemiological one.

**4.5 Spillover ↔ the rest.** Same affected set (DRC only), same anchor (2026-09-19), same hotspot read
(Ituri flat-on-fewer-tests, North Kivu genuinely collapsing, Haut-Uélé reaching the South Sudan border,
Tshopo rebounding). Four explicit links:
(i) **Uganda's `imported_case` row and its numbers-deliverable re-importation hazard are the same
number** — 0.046 / 0.085 / 0.122 / 0.158 — taken from `UG_P` directly rather than re-derived, and
asserted equal at every horizon; the Uganda numbers 95th percentile carries a second case exactly where
`p × P(cluster ≥ 2) ≥ 0.05`, also asserted.
(ii) **The spillover time profile `F` is derived from the numbers mean path**, not chosen: because §3.1's
path now *declines*, the exportation hazard is **front-loaded** (0.299/0.541/0.773 against 0.276/0.517/
0.759 for elapsed time alone) — the exact reversal of last run, where a rising path back-loaded it.
(iii) **Falling numbers near a border lower that neighbour, and a new front raises one**: North Kivu's
halving cuts **Rwanda by 37 %** and contributes to Burundi's −27 %; the national −21 % cuts CAR, the
Republic of the Congo, Kenya and Tanzania by 17–26 %; and **Dungu's arrival on the South Sudan border
lifts South Sudan by 12 % against that tide**, which is why the aggregate fell only 9 % (0.491 → 0.445)
while the case count fell 21 %.
(iv) **Underreporting feeds spillover**: the 30 % contraction in sample submission is one of the three
documented reasons the nine-neighbour aggregate is held **+45 % above** its own frequency benchmark
rather than cut to it.

**4.6 The three cross-deliverable tensions, stated rather than hidden.**
*(a) The median declines while `any_substantial_change` reaches 0.58.* Resolved in §3.2: the regime being
asked to persist is itself a −12 %/week decline, which is intrinsically fragile; the relevant coherence
test for a declining median is `continued_trend + peak_decline > 0.5`, and it passes at every horizon.
*(b) Underreporting worsens while POE completeness improves.* Resolved in §3.4 signal 6: the improvement
is in *reporting forms returned* (96.2 % of 105 POE reports) while the deterioration is in *cases found*
(30 % fewer samples, three alerts nationally in 24 hours). Completeness of an empty return is not
ascertainment.
*(c) The implied true CFR (0.431) is still above the historical confirmed-case band (0.33–0.40).*
Recorded, not resolved. It moved a point closer this run, and the residual gap is attributed to a care
context — 61 % community deaths, saturated North Kivu beds, no treatment centre in Bas-Uélé — with no
analogue in the two small, intensively investigated historical outbreaks that define the band.

---

## 5. Self-check summary

`python3 forecasts/all/scripts/validate_2026-09-22.py` → **ALL 1 780 ASSERTIONS PASS**, covering:

* the anchor re-derived from the repository — the CSV chain to 2026-09-18 (7 614/3 676), the seven INSP
  n° 122–128 dailies reconciling to 472 cases / 224 deaths, the community+CTE split reproducing every
  death delta, the provincial dailies summing to every national daily and the provincial cumulative
  summing to 7 672, the anchor being a Saturday, all four horizon dates being Sundays on/after
  `forecast_date`, and `days_from_anchor` recomputed from the dates;
* **Numbers** — exact header, 32 rows, 16/country, ascending intervals everywhere, non-negative integers,
  `cumulative ≥ anchor` at every quantile, `cumulative = anchor + Σ weekly-new medians` exactly, 90 %
  widths strictly widening with horizon, 90 % width ≥ 1.00 × (+1) and ≥ 0.70 × (+4) the median cumulative
  increment, cumulative *and* marginal CFR inside 0.330–0.548 at every horizon, the median per-day path
  strictly falling and below the anchor rate, no ~0 median with a zero upper bound;
* **Turning points** — exact header, 80 rows, 40/country, four regimes summing to 1.00,
  `continued_trend + any_substantial_change = 1`, `reacceleration + plateau + peak_decline = any`, every
  value strictly interior, 2 dp, death `any` ≤ case `any` at every horizon, and the declining-median
  coherence pair (`continued + peak_decline > 0.50`, `reacceleration < continued_trend`) at every horizon;
* **Spillover** — exact header, 88 rows, 8 per neighbour + 8 ANY, `source_countries = DRC`, the exact
  ten-country neighbour set, non-decreasing across +1…+4, `local ≤ imported`, `max p_i ≤ ANY ≤ Σ p_i`,
  `ANY = 1 − ∏(1−p_i)` reproducible from the published 3-dp values, and Uganda's row equal to the
  numbers-deliverable hazard at every horizon;
* **Underreporting** — exact header, 12 rows, 6/country, no horizon columns, ascending intervals,
  `underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate` at the
  *reversed* quantiles, no quantile at 1.0, Uganda ≤ DRC at all five quantiles for both metrics, case
  rate below death rate, implied true CFR inside the BDBV band;
* **Late reporting** — exact header, 36 rows, 18/country, `u0 = Σ late_+k + still_+4` and
  `still_+k = u0 − Σ_{j≤k} late_+j` at all five quantiles, `still_unreported` non-increasing, `still_+4`
  equal to `underreporting_rate`, `u0 >` the permanent undercount, fractions in [0,1], 3 dp;
* **Cross-deliverable** — identical `(horizon, days_from_anchor, horizon_date)` triples across
  numbers / turning points / spillover, identical `forecast_date` and `anchor_date` across all five, plus
  every coherence item of §4.1–4.5.

## 6. Headline changes versus the 2026-09-15 run

| quantity | 2026-09-15 | **2026-09-22** |
|---|---|---|
| anchor | 7 200 / 3 475 @ 09-12 | **7 672 / 3 699 @ 09-19** |
| complete-week national rate | 85.14/day | **67.43/day (−20.8 %)** |
| anchor rate r / Rt | +0.0118, Rt 1.19 | **−0.0185, Rt 0.74** |
| +4 cumulative cases (median) | 9 928 @ 10-11 | **9 282 @ 10-18** |
| +4 cumulative deaths (median) | 4 793 | **4 489** |
| +4 weekly-new cases (median) | 696 | **352** |
| median change over 4 weeks | +17 % | **−25 %** |
| DRC cases `any_substantial_change` +4 | 0.45 | **0.58** (largest regime: plateau 0.36) |
| ANY_NEIGHBOUR imported +4 | 0.491 | **0.445** |
| top neighbour | Uganda 0.172 | **South Sudan 0.162** (Uganda 0.158) |
| largest spillover mover | RoC +62 % (Sud Ubangi) | **Rwanda −37 %** (North Kivu collapse) |
| DRC case reporting rate | 0.580 | **0.545** |
| DRC death reporting rate | 0.635 | **0.610** |
| DRC cases `unreported_this_week` | 0.555 | **0.596** |

## 7. How the prior forecasts are tracking

Against the realised **7 672 cases / 3 699 deaths at 2026-09-19**. Every prior run whose horizon lands on
**2026-09-20** is scored below. The anchor is **one day short** of that target, so the strictly comparable
figure is the realised value plus one day at the current rate — **≈ 7 739 cases / ≈ 3 731 deaths** — and
both readings are given.

| issued | h | metric | median | 50 % | 90 % | vs 7 672 / 3 699 (09-19) | vs ≈7 739 / ≈3 731 (09-20) |
|---|---|---|---|---|---|---|---|
| 2026-09-15 | +1 | cases | 7 899 | 7 829–8 044 | 7 711–8 314 | **below the 90 % floor** | −2.07 %, **inside 90 %**, below 50 % |
| 2026-09-15 | +1 | deaths | 3 814 | 3 773–3 907 | 3 704–4 050 | **just below the 90 % floor** | −2.22 %, inside 90 %, below 50 % |
| 2026-09-08 | +2 | cases | 7 885 | 7 783–8 101 | 7 601–8 406 | inside 90 %, below 50 % | −1.89 %, inside 90 %, below 50 % |
| 2026-09-08 | +2 | deaths | 3 770 | 3 713–3 901 | 3 608–4 074 | inside 90 %, below 50 % | −1.05 %, **inside 50 %** |
| 2026-09-01 | +3 | cases | 7 525 | 7 436–7 841 | 7 213–8 203 | **inside 50 %** | +2.77 % low, **inside 50 %** |
| 2026-09-01 | +3 | deaths | 3 712 | 3 668–3 888 | 3 543–4 082 | **inside 50 %** | +0.51 % low, **inside 50 %** |
| 2026-08-25 | +4 | cases | 7 861 | 7 577–8 365 | 7 157–9 106 | **inside 50 %** | −1.58 %, **inside 50 %** |
| 2026-08-25 | +4 | deaths | 3 918 | 3 766–4 181 | 3 537–4 563 | inside 90 %, below 50 % | +5.01 %, inside 90 %, below 50 % |

**Four lessons, all built into this run.**

1. **The 2026-09-15 one-week-ahead forecast failed on the high side, and it failed for a structural
   reason.** Its case median overshot the day-adjusted target by 2.07 % and the un-adjusted realisation
   fell *below* its 90 % floor. The cause is visible in the components: it centred Ituri at −0.0240 and
   the extension at +0.0455; realised, **Ituri came in at +0.0044 and the extension at −0.0811** — both
   wrong, both in the opposite direction to the previous run's errors. That is the second consecutive run
   in which full re-centring on the last week was wrong, which is why **this run shrinks each component
   halfway to its 14-day rate** (§2.2, §3.0) instead of adopting the 7-day figure.
2. **The 2026-09-15 turning-point call was wrong, and honestly so.** It put **0.85** on `continued_trend`
   for DRC cases at +1 and only 0.06 on `peak_decline`. Realised, the weekly growth factor came in at
   **472/596 = ×0.792** against a then-current ×1.086 — a ratio of 0.729, far outside the ±7 % tolerance
   and below `g_now`, i.e. **`peak_decline` is what happened**. The classifier behaved correctly; the
   *distribution* was too confident. This run's `any_substantial_change` at +1 is 0.14 rather than 0.15,
   which is barely different — but at +2…+4 it is 0.37/0.51/0.58 against 0.25/0.37/0.45, and the change
   is concentrated exactly where a one-week regime break would propagate.
3. **The three- and four-week-old forecasts are the best-calibrated on the board.** The 2026-09-01 +3 and
   2026-08-25 +4 both landed inside their 50 % bands for both metrics, while the two most recent runs both
   sat low in their own bands. Longer-horizon medians built on damped, mean-reverting rates have
   outperformed shorter-horizon medians built on the latest week — a direct vindication of the damping
   structure and a direct warning against chasing the newest week, which is why this run's median sits at
   the **41.7th** percentile of its own distribution with the flat baseline at 75.1 % rather than being
   pushed down to the steep fits.
4. **The death leg keeps overshooting.** The 2026-08-25 +4 death median is +5.0 % high and the 2026-09-15
   +1 death median is +2.2 % high. Both reflect an assumed CFR near 0.49 against a realised 7-day marginal
   of 0.475. This run keeps `CFR ~ N(0.480, 0.052)` and `CFR_DRIFT = 0` — a deliberate, documented refusal
   to follow the death series all the way down, on the grounds of §3.1 (the entire death fall is in the
   community-swab route that the submission contraction attacks) — but the bias is recorded here so that
   it can be scored again next week.

**Spillover and Uganda.** No neighbour recorded an importation in the week: `spread_summary.json` still
carries only Uganda (`ended`), France (`ended`) and Germany (medevac-only) outside the DRC. The
2026-09-15 `ANY_NEIGHBOUR imported +1 = 0.158` was therefore a correct low call on a non-event; single
weeks cannot discriminate much at these rates, which is why §3.3 is calibrated against the 127-day
Laplace benchmark rather than against week-to-week outcomes.

**A limitation that cannot be scored, stated plainly.** The published DRC series is a *running cumulative
by confirmation date*, not a line list by onset date. Late-confirmed cases land on the day they are
confirmed, not the day they occurred, so §3.5's `late_report_fraction` is not directly verifiable against
this data structure. It is estimated from the right-truncation geometry (6/7 days in hand), the
laboratory-throughput and turnaround evidence and the community-vs-CTE death split, and should be read as
a statement about the cohort's *true* cases, not as a prediction of a visible revision to the published
series. This run adds a second, sharper caveat: because **reported cases are exactly the day's laboratory
positives**, a case whose sample is never submitted never enters the series at any date — so a large part
of what §3.5 calls "recoverable" would, under a sustained submission contraction, turn out to be
permanent. That is why `PHI_ONYR` fell for both metrics and why the 90 % band on `unreported_this_week`
reaches 0.885.
