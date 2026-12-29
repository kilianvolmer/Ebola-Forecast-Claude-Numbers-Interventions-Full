# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date 2026-12-29 · information cutoff 2026-12-29T01:14Z · country DRC**

| deliverable | file | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-12-29_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-12-29_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-12-29_full.csv` | 80 |
| Underreporting (nowcast) | `forecasts/all/underreporting/2026-12-29_full.csv` | 6 |
| Late reporting (backfill) | `forecasts/all/future_underreporting/2026-12-29_full.csv` | 18 |

Code (all five CSVs come out of one run of one script):

* `forecasts/all/scripts/diagnostics_2026-12-29.py` — every quantitative read quoted below
* `forecasts/all/scripts/all_forecast_2026-12-29.py` — the model and the five writers
* `forecasts/all/scripts/validate_2026-12-29.py` — the self-check (all checks passed)

**Headline.** The reported national curve has gone flat: 438 → 431 → **432** confirmed cases in
the last three weeks, 251 → 244 → **260** confirmed deaths. Underneath it the outbreak has
*changed shape* — Ituri, 63 % of the cumulative total, is collapsing at about −16 %/week, while
North Kivu is flat-to-rising and now carries **73.4 %** of the weekly flow. The central forecast
is therefore a near-plateau (−1.5 %/week) rather than the decline of the last two months, with
wide and roughly symmetric two-sided risk from +2 on.

---

## 0. What changed since the 2026-12-22 run, and the score

### 0.1 Score of the +1 horizon that has now resolved

The 2026-12-22 run was anchored at 2026-12-18 (13 566 cases / 6 800 deaths) and its `+1`
horizon was **2026-12-27**, which has passed. Observed on that date (INSP sitrep N°227, carried
in `data/spread-summaries/spread_summary.json`): **14 141 confirmed cases, 7 139 confirmed
deaths**.

| quantity | written median | written 90 % | **observed** | percentile of the written distribution |
|---|---|---|---|---|
| cases, new (9 d, 19–27 Dec) | 539 | 443–651 | **575** | **71.5** |
| cases, cumulative | 14 105 | 14 009–14 217 | **14 141** | **71.5** |
| deaths, new (9 d) | 322 | 255–420 | **339** | **63.6** |
| deaths, cumulative | 7 122 | 7 055–7 220 | **7 139** | **63.6** |

Both metrics landed inside the central 50 % interval, both slightly **above** the median. The
run's documented worry — that the week it anchored on was depressed by the 14–17 December
provider strike and that the strike-neutral two-week mean (66th percentile) was the better read
— turned out to be right, and the realised outcome sits almost exactly where that scenario was
placed. The lesson carried forward: **do not chase a single depressed or inflated week**;
anchor on a level that has survived at least two weeks.

**Turning points.** Re-classifying the realised +1 block with the 2026-12-22 run's own
definitions (`validate`-style arithmetic reproduced in §0.3):

* *cases*: weekly-equivalent 575 × 7/9 = **447.2**, `lg = ln(447.2/434.83)/(9/7) = +0.0219`,
  `|lg − C| = 0.0441 ≤ 0.045` → **continued_trend**, to which the run gave **0.39** (its
  `any_substantial_change` of 0.61 was on the wrong side, but only just — 0.0441 against a
  0.045 band edge);
* *deaths*: weekly-equivalent **263.7**, `lg = +0.0365`, `|lg − C| = 0.0558 > 0.045` and
  `|lg| ≤ 0.045` → **plateau**, to which the run gave only **0.06**. The binary call was right
  (`any_substantial_change` 0.68) but the sliver category took the outcome.

**Spillover.** No land neighbour reported a confirmed BDBV case by 2026-12-27; the written
`+1` Uganda probability was 0.016 and `ANY_NEIGHBOUR` 0.026. The non-event is consistent with
the forecast but carries almost no information at those levels.

**Late reporting.** One directly observable confirmation: on **26 December the national
cumulative rose by 81 cases and 48 deaths against a stated 47 new cases and 34 new deaths** —
a retrospective addition of **+34 cases and +14 deaths**, 33 of the cases in North Kivu
(`diagnostics_2026-12-29.py` §[5]). That is backfill of earlier-cohort reports arriving inside
the window, exactly the mechanism §3.5 models, and it is the first *measured* instance in this
series.

### 0.2 What I changed as a result

1. **The anchor week's level is used, but the extension's *growth* is not extrapolated from
   it.** Last week's 432 includes the +34 retrospective add; North Kivu's *notified* daily
   lines ran 272 / 284 / 284 over three weeks, i.e. flat. So `LVL_E` is set from the cumulative
   series (325/week) but `R_E_MU` is only **+2.2 %/week**, between the cumulative-implied
   +4.0 % and the notified-implied 0 %.
2. **Two days of the `+1` block are already observed.** `anchor_date` is 2026-12-25 (the CSV's
   last non-blank confirmed row) but INSP has published 26 and 27 December, so the `+1` block
   is 2 observed days + 7 forecast days. Those two days enter as a **fixed bridge** (+140 cases,
   +73 deaths). This is why `+1` is unusually narrow (90 % width 31.7 % of the median).
3. **The holiday layer is restructured.** Last run's `+1` and `+2` straddled Christmas *and*
   New Year, so two blocks shed. Here only block 0 (28 Dec – 3 Jan) contains a public holiday,
   so only it sheds — and it also *receives* a Christmas carry-in, because the week ending
   27 December held at 432 only on the back of a retrospective add.
4. **Changepoint weights tilt to extension escalation** (0.36 → 0.42) on the composition shift
   and the collapse of contact follow-up to 71.2 %.
5. **A Kisangani branch is added** (new evidence, §2.5).
6. **Two methodological corrections.** (a) The zero-count posterior for the all-neighbour
   hazard is now integrated on a log grid with the correct measure; this reproduces last run's
   λ_A to three figures (0.0422 against 0.0428) and continuity is preserved. (b) The
   import → local-transmission lag is now a **gamma(mean 11 d, sd 4 d)** rather than a fixed
   11 days, because a point lag puts a false hard zero on the short horizons.

### 0.3 Reproducing the score

```
cases  : wk = 575*7/9 = 447.2 ; lg = ln(447.2/434.83)/(9/7) = +0.02186 ; C = -0.02231
         |lg - C| = 0.04417 <= 0.045  -> continued_trend
deaths : wk = 339*7/9 = 263.7 ; lg = ln(263.7/251.58)/(9/7) = +0.03650 ; C = -0.01931
         |lg - C| = 0.05581  > 0.045 and |lg| = 0.0365 <= 0.045 -> plateau
```

---

## 1. Sources

### 1.1 In-repo — the only source of current-outbreak case, death and cross-border figures

| file | what I took from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | the reference national series: cumulative confirmed cases, confirmed deaths, recovered, suspected in isolation, daily, to 2026-12-27 (confirmed columns **blank** on 12-26 and 12-27). **The anchor comes from here.** |
| `data/processed/DRC_numerical_data_daily_metadata.json` | column definitions and provenance of the same series |
| `data/spread-summaries/spread_summary.json` | INSP situation reports N°203 … N°227 (reporting days 3–27 December): national and provincial cumulative confirmed cases/deaths, daily new cases, daily community-vs-treatment-centre death splits, health-zone hotspot lists, province status, and the **Kisanga island** entry. Used to fill 26–27 December and for the provincial decomposition. |
| `data/context-summaries/context_summary.json` | contact follow-up rates, alert volumes and validation/investigation/transfer rates, laboratory pending counts and reporting completeness, point-of-entry coverage, traveller volumes, security incidents, funding and payment arrears — all to reporting day 27 December |
| `data/npi-summaries/npi_summary.json` | community engagement, alert handling, transfer and isolation of validated suspects, to reporting day 27–28 December |
| `data/pharma-summaries/pharma_summary.json` | vaccination programme **status and coverage only**: Ituri frontline-provider campaign **closed since 24 December** at 6 360 of 8 000 (79.5 %); Haut-Uele **stopped on a budget overrun** at 10 077 of 10 602 pre-registered (95 %), no doses remaining; North Kivu campaign **ongoing** with a cumulative 14 369 vaccinated of **14 500 doses received — 130 remaining** at 27 December |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `…_numerical_values.csv`, `…_metadata.json` | Uganda's May–July 2026 cases in this outbreak: 20 cumulative confirmed, 2 deaths, 15 imported / 5 local, **last case 2026-06-21**, dashboard frozen at 2026-07-28 |
| `data/processed/README_bdbv2026_mobility_data.md` | DRC → Uganda point-of-entry passenger volumes: 4 357/day across seven crossings; Kamango/Busunga 1 308 and Mutwanga/Mpondwe 1 047 (54 % of the corridor) sit in the Beni and Mutwanga health zones |
| `data/processed/outdated_INSP_reports.csv` | superseded sitreps, checked so none of the figures above comes from a withdrawn report |
| `forecasts/all/**/2026-12-22_full.csv`, `forecasts/all/reasoning/2026-12-22_all-forecast-full.md` | my own previous run (a prior, not a template). No `prior_forecasts/` mount exists in this working tree; the previous run is in-tree and is scored in §0. |

### 1.2 Web — external cross-checks, method and parameters only; **no** current-outbreak count is taken from here

| source | date | what it contributed |
|---|---|---|
| ECDC, *Ebola disease: multi-country outbreak 2026* — <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda> | update of **23 December 2026**, accessed 2026-12-29 | an independent check that the in-repo series is the one in circulation: "as of 22 December 2026, 13 759 confirmed cases and 6 917 related deaths, based on data up to 21 December" — **identical** to the CSV's 2026-12-21 row. Also: eight provinces; Uganda 20, Kenya 9, Nigeria 1 case; next ECDC update 7 January 2027 (i.e. no neighbour update inside this window). |
| ECDC event page of **17 December 2026** — <https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17> | accessed 2026-12-29 | second check: 13 392 / 6 710 as of 16 December (data to 15 December) = the CSV's 2026-12-15 row. ECDC states surveillance gaps and limited contact follow-up mean the outbreak "is likely larger than reported", and that there are **no licensed vaccines or specific treatments for BDBV disease** — the basis for treating the Ervebo programmes as having an uncertain and probably small effect on BDBV transmission in this window. Nigeria declared Ebola-free 7 December; **Kenya declared Ebola-free 23 December**. |
| WHO AFRO weekly external situation report series — <https://www.afro.who.int/countries/kenya/publication/bundibugyo-virus-disease-outbreak-democratic-republic-congo-kenya-nigeria-weekly-external-situation> | latest located: report 30, data as of 6 December 2026; accessed 2026-12-29 | confirms the weekly reporting cadence and the three-country scope; no figure taken |
| `cfr` R package vignette, *Estimating disease severity while correcting for reporting delays* — <https://cran.r-project.org/web/packages/cfr/vignettes/cfr.html> | accessed 2026-12-29 | method only: the Nishiura-style ascertainment estimator that infers a reporting rate from observed-vs-assumed severity. §3.4 is this identity, inverted. |
| *Nowcast-It: a practical toolbox for real-time adjustment of reporting delays in epidemic surveillance* — <https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12737790/> | accessed 2026-12-29 | method only: right-truncation / reverse-time-hazard nowcasting, and the warning that delay-adjustment fails when reported incidence changes abruptly — which is why §3.5 carries an explicit dragged-backlog scenario rather than a single delay distribution |

Nothing operational, clinical or laboratory-procedural was taken from any source; where a
source mixes such material with epidemiology, only the population-level finding (counts,
coverage percentages, reporting completeness) is used.

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date        2026-12-29
information cutoff   2026-12-29T01:14Z
country              DRC
anchor_date          2026-12-25        anchor cases 14 001   anchor deaths 7 066
horizons             +1 2027-01-03  +2 2027-01-10  +3 2027-01-17  +4 2027-01-24
days_from_anchor      9             16             23             30
block length          9 d            7 d            7 d            7 d
current_week_ending  2026-12-27   horizon_week_ending = the same four Sundays
neighbour set        Angola, Burundi, Central African Republic, Republic of the Congo,
                     Rwanda, South Sudan, Tanzania, Uganda, Zambia   (+ ANY_NEIGHBOUR)
```

**Why the anchor is 2026-12-25 and not 2026-12-27.** The spec defines `anchor_date` as the
latest date on or before the cutoff on which **the DRC series** reports either cumulative
confirmed cases or deaths. The reference CSV's last three rows are

```
2026-12-25,14001,7066,3945,,,846,
2026-12-26,,,,,,229,
2026-12-27,,,3963,,,900,
```

— 12-26 and 12-27 are blank in **both** confirmed columns (12-27 carries only recovered and
isolation), so the anchor is **2026-12-25**, `14 001 / 7 066`. The validator asserts it and
every CSV carries it.

### 2.2 The series, and the two observed days beyond the anchor

INSP *did* publish those two days. `data/spread-summaries/spread_summary.json` carries sitrep
N°226 (reporting day 26 December) and N°227 (27 December) with national cumulative totals of
**14 082 / 7 114** and **14 141 / 7 139**. These reconcile with the reference CSV exactly
wherever both exist — 12-24 `13 946 / 7 021`, 12-25 `14 001 / 7 066` — and the provincial
cumulative totals sum to the national ones on every day checked
(12-25: Ituri 8 830 + North Kivu 4 399 + Haut-Uele 618 + Tshopo 125 + 29 others = 14 001 ✓).
So the two days are treated as **observed**, not forecast, and enter the `+1` block as a fixed
bridge of **+140 cases / +73 deaths** (with a small `BRIDGE_SD = 0.010` for the risk that the
CSV harmonises to a slightly different value when it backfills). `OBS_END = 2026-12-27`,
`OBS_C = 14 141`, `OBS_D = 7 139`.

**Weekly reported flow** (Sunday-to-Sunday increments; `diagnostics` §[3]):

| week ending | cum cases | new cases | cum deaths | new deaths | d/c |
|---|---|---|---|---|---|
| 2026-11-01 | 10 532 | 472 | 5 126 | 239 | 0.506 |
| 2026-11-08 | 10 990 | 458 | 5 354 | 228 | 0.498 |
| 2026-11-15 | 11 432 | 442 | 5 593 | 239 | 0.541 |
| 2026-11-22 | 11 886 | 454 | 5 832 | 239 | 0.526 |
| 2026-11-29 | 12 366 | 480 | 6 082 | 250 | 0.521 |
| 2026-12-06 | 12 840 | 474 | 6 384 | 302 | 0.637 |
| 2026-12-13 | 13 278 | 438 | 6 635 | 251 | 0.573 |
| 2026-12-20 | 13 709 | 431 | 6 879 | 244 | 0.566 |
| **2026-12-27** | **14 141** | **432** | **7 139** | **260** | **0.602** |

Growth reads, cases: 7-on-7 **+0.23 %**, 14-on-14 **−2.72 %/wk**, 28-on-28 **−0.81 %/wk**;
fitted log slopes **−2.90 %/wk** (4 wk), **−0.78 %/wk** (8 wk), **−0.94 %/wk** (12 wk); implied
halving time at the 4-week slope **23.5 weeks**; **Rt proxy 0.943** at a 14-day generation time.
Deaths: 7-on-7 **+6.56 %**, 14-on-14 −4.53 %/wk, 28-on-28 **+2.54 %/wk**; fitted −4.66 %/wk
(4 wk), **+1.63 %/wk** (8 wk), +0.93 %/wk (12 wk); Rt proxy 0.909. The death series is, as in
every previous run, the noisier of the two about trend.

### 2.3 Composition — the fact that drives this week's forecast

Provincial weekly increments, from the in-repo sitrep narrative (`diagnostics` §[4]):

| week ending | Ituri | North Kivu | other | total | **NK share** |
|---|---|---|---|---|---|
| 2026-11-29 | 185 | 255 | 40 | 480 | 53.1 % |
| 2026-12-06 | 187 | 271 | 16 | 474 | 57.2 % |
| 2026-12-13 | 153 | 272 | 13 | 438 | 62.1 % |
| 2026-12-20 | 141 | 284 | 6 | 431 | 65.9 % |
| **2026-12-27** | **107** | **317** | **8** | **432** | **73.4 %** |

Ituri's fitted 4-week slope is **−16.1 %/week**; the extension's is **+4.0 %/week**. The flat
national line is the sum of a fast collapse and a slow rise, and the fast-collapsing part is
now only a quarter of the total. Mechanically, if both components simply continued, the
national curve would stop falling within three to four weeks and then turn up — which is why
the central drift of this forecast is only **−1.5 %/week** against last run's −2.2 %.

Two cautions on the extension's +4.0 %:

* **33 of North Kivu's 317 were a retrospective addition.** On 26 December the province's
  cumulative rose 70 while INSP's stated new cases were 37. Summing the daily notified lines
  21–27 December gives **284** — exactly the previous week's figure. On notified lines North
  Kivu has run 272 / 284 / 284: flat, not growing.
* But the *reported cumulative series* is the forecast target, and retrospective additions are
  part of it. So `LVL_E` uses the cumulative-based 325/week and `R_E_MU` is set to **+2.2 %**,
  between the two reads, with the recurrence of such additions carried separately by the dump
  term (§2.5).

Deaths follow the same composition story: the week to 27 December was Ituri **63**, North Kivu
**191**, others 6. North Kivu's cumulative case fatality is **57.3 %** against Ituri's
**47.9 %**, so as North Kivu's share rises the *national reported* death-to-case ratio rises
with it — 0.573 → 0.566 → **0.602** over the last three weeks. That is composition, not a
change in severity, and it is why `RHO_DRIFT_MU` is **positive** this run.

### 2.4 Surveillance, response and intervention assessment for this window

**Reporting is degrading over the holidays, in a measurable way.**
Contact follow-up: 80.2 % (24 Dec) → 84.5 % on a reduced perimeter (25 Dec, North Kivu absent)
→ 80.0 % (26 Dec, Haut-Uele absent) → **71.2 % (16 400 of 23 018) on 27 December**, against a
stated 95 % threshold. North Kivu fell to 65.4 %, with **Mutwanga at 30.4 %** and **Beni at
60.1 % where 1 107 contacts had never been seen**, while the province took in 1 137 new
contacts. Ituri's published 91.3 % on 27 December rests on a perimeter that **lost Bunia,
Mandima, Mambasa and Nia-Nia** — INSP's own constant-perimeter comparison is 92.3 % against
92.7 %. Haut-Uele transmitted no follow-up data at all on 26 December.
The reference CSV itself lost both 26 and 27 December; the suspected-in-isolation column
collapsed to **229** on 26 December and recovered to 900 on the 27th.

**Laboratory and transfer.** North Kivu carried 26 then 38 samples still in progress on 23–24
December before clearing 287 of 289 on the 25th; Haut-Uele has had **three of its 13
laboratories** reporting (23.1 %) all month; Tshopo managed **five of 14** post-mortem swabs on
family refusals and sampled **10 of 35** suspects (29 %), with **87 % of validated suspects not
transferred** on 21 December; Bas-Uele deferred six haemolysed samples of 20 on 25 December.
National alerts fell 5 362 → 4 150 between 24 and 25 December and the validated share fell
10.9 % → 7.0 %.

**Security and funding.** The Butsili health centre in Beni was vandalised and nurses at
Masereka threatened with weapons on 26 December; only three of North Kivu's 36 incidents were
resolved within 48 hours on the 27th. Seven North Kivu points of control (Beni, Oicha,
Mabalako) have been on strike over unpaid bonuses since 14 December with no reported return;
the province declared 16 of 23 strategic sites (69.6 %). ADF exactions have kept Rungu's 96
listed contacts out of follow-up for more than three weeks. North Kivu's vaccination providers
were paid for October–November, but psychosocial actors in 11 health zones are still waiting.

**Intervention effects within the window — assessed, not assumed.**

* *Pharmaceutical.* ECDC states there is **no licensed vaccine or specific treatment for BDBV
  disease**; the Ervebo programmes in this outbreak are frontline-provider and contact
  vaccination under compassionate/research frameworks, and their effect on BDBV transmission
  is uncertain. More to the point, programme intensity is **falling inside the window**: Ituri's
  campaign **closed on 24 December** (6 360 of 8 000, 79.5 %), Haut-Uele's **stopped on a budget
  overrun** (10 077, 95 %, no doses left), and North Kivu — the one province still vaccinating,
  598–834 people a day — has **130 of 14 500 doses remaining**. I therefore model **no
  pharmaceutical-driven acceleration of decline** in the window, and treat dose exhaustion in
  North Kivu as one of the reasons the extension-escalation changepoint branch is weighted up.
* *Non-pharmaceutical.* Contact tracing, isolation and safe burial are the real levers and they
  are measurably weaker this week than last. Against that: partner deliveries (WHO, UNICEF,
  IMA, ENABEL, RTI, FHI360) continued through the holidays; North Kivu's ambulance fleet was
  reinforced in early December; a Beni training hub with UK-MED is being accelerated; transit
  and isolation works continue at Kisangani. Net: the **control changepoint branch keeps 0.30**
  weight, but the escalation branch rises to 0.42.

### 2.5 The Kisangani (Kisanga island) signal — new this week

Sitrep N°227 for 27 December, in `data/spread-summaries/spread_summary.json`, records that
*"the confirmation of Ebola on the island of Kisanga at Kisangani, after more than 30 community
deaths, [was] announced on 26 December 2026 by the provincial Minister of Health without the
number of cases being communicated, so the extent of the transmission detected on the island is
not reflected in the province's published figures, which still record no new confirmed case
that day."* Tshopo's provincial table is unchanged at 125 cases / 41 deaths. The in-repo record
also shows community resistance on the island through December (87 % non-transfer of Tshopo's
validated suspects on 21 December, psychoeducation and a notables' meeting chaired by the
provincial Minister on 25 December).

This is simultaneously:

* an **upside risk to the reported numbers** inside the window — a cluster of at least 30
  community deaths in a provincial capital that has been confirmed but not yet entered;
  carried as the `P_KIS` branch (§3.1);
* a **late-reporting signal** — it raises `ADMIN_SHARE_C/D`, the slow administrative arm of the
  delay mixture (§3.5);
* an **underreporting signal** — thirty-plus deaths accumulating before confirmation in a city
  of over a million is the most concrete observation of death under-ascertainment in the record
  so far; it is one of the reasons `RHO_D_MED` is cut (§3.4).

The three uses are kept distinct: the branch carries the part that *will* be entered, the
delay model carries *when*, and the nowcast cut carries what the episode implies about the
detection process in general.

### 2.6 Model (`all_forecast_2026-12-29.py` §3–§4)

Two components of a daily latent **reported** intensity, day 0 = `OBS_END` = 2026-12-27, each
a geometric path whose weekly drift is an AR(1) relaxing toward `R_INF`:

```
I(0) = 107/7 * exp(N(0, L0_SD)),   E(0) = 325/7 * exp(N(0, L0_SD))      L0_SD = 0.085
r_I ~ N(-0.140, R_SD),  r_E ~ N(+0.022, R_SD)                           R_SD  = 0.052
r(t+dt) = R_INF + (r(t)-R_INF) * R_PHI^dt + N(0, RW_SD)*sqrt(dt)        R_PHI = 0.78
R_INF ~ N(-0.020, 0.042)                                                RW_SD = 0.036
changepoint P_CP = 0.46 at a uniform time in the window, branches
      [control 0.30, extension escalation 0.42, Ituri rebound 0.28]
      adding (dI, dE) = (-0.055,-0.060) / (+0.010,+0.080) / (+0.085,+0.010)
persistent ascertainment random walks  ASC_SIG 0.030/wk (cases), ASC_D_SIG 0.028/wk (deaths)
deaths: rho_eff(t) = clip(RHO0*exp(N(0,0.060)) * exp(t*rho_drift), 0.32, 0.78)
        lamD(t) = rho_eff(t) * lamC(t-5) * [lamC(0)/lamC(-5)]  * asc_D(t)
        RHO0 = 0.596 ; rho_drift ~ N(+0.005, 0.024) ; LAG_D = 5 d
```

The bracketed factor renormalises **per path** so that `lamD(0) = rho_eff(0)·lamC(0)` exactly
(asserted in the script): the lag changes the forward dynamics, not the anchor.

Block observation layer — the `+1` block is 9 days of which the **first two are observed**, so
the layer acts on the **forward 7 days** and the bridge is added afterwards:

```
New Year displacement  P_HOL = 0.55; block 0 (28 Dec-3 Jan) sheds U(0.020,0.090) of its flow,
                       65% to +2 and 35% to +3.  NOTHING leaves the system.
Christmas carry-IN     P = 0.50, U(0.010,0.045) of a week's flow lands in block 0
deferral               P_DEFER = 0.14, U(0.04,0.20) of a block slips into the next, with a
                       matched independent carry-IN into block 0 (unbiased)
retrospective add      P_DUMP_C = 0.26 / P_DUMP_D = 0.22, uplift U(0.02,0.09)
missing publication day P_MISS = [0.08,0.12,0.06,0.05]; the block loses U(0.7,1.0) days of its
                       own daily flow to the next block
one-off block noise    lognormal, sd = SIG * sqrt(7/fwd_len);  SIG_C = 0.055, SIG_D = 0.085
Kisangani branch       P_KIS = 0.30; one block (weights [.35,.35,.20,.10]) receives
                       U(8,40) extra deaths and deaths / U(0.60,1.00) extra cases
observed bridge        +140 cases / +73 deaths x lognormal(sd 0.010) added to +1
```

250 000 paths. `cumulative = anchor + Σ new` on **every** path, so the cumulative quantiles are
the quantiles of the path sums.

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-12-29_full.csv` (16 rows)

| horizon | block | metric | **new median** | 90 % | **cumulative median** | 90 % |
|---|---|---|---|---|---|---|
| `+1` | 26 Dec – 3 Jan (9 d, 2 observed) | cases | **566** | 482–662 | **14 567** | 14 483–14 663 |
| `+1` | | deaths | **327** | 269–398 | **7 393** | 7 335–7 464 |
| `+2` | 4–10 Jan (7 d) | cases | **438** | 332–571 | **15 007** | 14 860–15 184 |
| `+2` | | deaths | **260** | 194–344 | **7 655** | 7 555–7 776 |
| `+3` | 11–17 Jan (7 d) | cases | **434** | 295–635 | **15 443** | 15 188–15 779 |
| `+3` | | deaths | **258** | 179–370 | **7 915** | 7 759–8 114 |
| `+4` | 18–24 Jan (7 d) | cases | **422** | 248–720 | **15 869** | 15 461–16 464 |
| `+4` | | deaths | **253** | 155–411 | **8 171** | 7 934–8 494 |

**How the `+1` median is built.** `566 = 140 (observed 26–27 Dec) + 426 (forward 7 days)`, and
`14 567 = 14 141 (observed at OBS_END) + 426`. The forward 7 days at 426 is 60.9/day against a
day-0 level of 61.7/day: the central drift over 3.5 days (−0.8 %), the New Year shed
(−0.55 × 0.055 = −3.0 % in expectation) and the missing-day term (−1.0 %), partly offset by the
Christmas carry-in (+1.4 %) and the retrospective-add term (+1.4 %). Deaths likewise:
`327 = 73 + 254`.

**The shape.** Weekly-equivalent median flow across the four blocks:
`566×7/9 = 440.3`, then **438.1**, **434.1**, **422.5** — a gentle, almost flat decline of about
−1.3 %/week, against the model's central latent path of `432 → 425.0 → 418.7 → 412.7 → 406.7`
(−1.51 %/week, `Rt` proxy 0.970). Note the `+1` weekly-equivalent is *inflated* by the two
observed days, which ran at 70/day (490/week-equivalent) because of the 26 December
retrospective addition; on notified lines alone those two days ran at 53/day.

**Scenario placements against the written `+1` (9-day) case distribution** (script §10):

| scenario | implied 9-day block | percentile |
|---|---|---|
| flat at the notified-only level (398/wk) | 538 | 29.4 |
| continue the 4-week fit (−2.90 %/wk) | 556 | 42.5 |
| flat at the last observed week (432/wk) | 572 | **54.5** |
| flat at the 2-week mean (431.5/wk) | 572 | 54.1 |
| flat at the 4-week mean (443.8/wk) | 584 | 62.9 |

Read: a flat continuation at the current reported level is almost exactly a coin flip; the
four-week fitted decline is a 42 % call; a continuation at the *notified* (adjustment-free)
level is a 29 % call. That spread is the whole uncertainty about whether the retrospective
additions recur.

**Interval width across horizons.** 90 % width as a share of the median: cases **31.7 → 54.5 →
78.5 → 111.8 %**; deaths **39.4 → 57.9 → 73.8 → 101.4 %**. Three things widen it with horizon —
the AR(1) drift innovations compound (`RW_SD` on a random walk), the ascertainment random walks
compound as `√t`, and the changepoint has more of the window to bite in. Two things make `+1`
unusually **narrow**: two of its nine days are already observed, and the shared day-0 level draw
(`L0_SD = 0.085`) dominates only at short horizon. Deaths are wider than cases at `+1` and `+2`
(39.4 against 31.7 %, 57.9 against 54.5 %) because they carry `RHO0_SD = 0.060` and
`RHO_DRIFT_SD = 0.024` on top of the case path, but **narrower at `+3` and `+4`**
(73.8 against 78.5 %, 101.4 against 111.8 %) because the extension-escalation changepoint
branch and the Kisangani branch load the *case* right tail harder than the death one. `+4` is wider than last run's `+4` at the same 30-day distance (111.8 %
against 101.6 %) and that is deliberate: a two-component system in which the larger component is
flat-to-growing and the smaller is collapsing at −16 %/week is genuinely less predictable at a
month than a single declining curve, and the Kisangani cluster is an unquantified step risk.

**Backlog / truncation artefacts explicitly carried.** (i) The 26 December **retrospective
addition** (+34 cases, +14 deaths) is *inside* the observed bridge, so it enters `+1`
deterministically; its *recurrence* is the `P_DUMP` term. (ii) The **New Year displacement**
moves reported mass between blocks without destroying it. (iii) The **Christmas carry-in** is
the mirror term, and the two roughly cancel in expectation — which is what the week ending
27 December itself did. (iv) The **missing-publication-day** term carries a block's last day
forward; it is calibrated on the fact that the reference CSV has lost two days this week.
(v) The **Kisangani branch** is a one-sided step.

**Joint distribution, not separate quantiles.** At `+1` and only at `+1` each cumulative
quantile equals `anchor + the new quantile` — asserted at all 19 levels
(`14 001 + 482 = 14 483`, `14 001 + 566 = 14 567`, `14 001 + 662 = 14 663`; deaths
`7 066 + 269 = 7 335`, `+ 327 = 7 393`, `+ 398 = 7 464`). From `+2` on they diverge: `+2` cases
median `15 007 ≠ 14 567 + 438 = 15 005`, and `hi90 15 184 < 14 663 + 571 = 15 234`, because the
paths that are high at `+1` are not uniformly the paths that are high at `+2` — the New Year
displacement makes them **anti-correlated**. Cumulative quantiles are ≥ the anchor and
non-decreasing across horizons at every level (asserted).

**Death-to-case relationship.** The implied reported ratio on the medians runs **0.578, 0.594,
0.594, 0.600** against `RHO0 = 0.596` and the 28-day observed read of 0.5955. `+1` sits below
because the observed bridge's own ratio is `73/140 = 0.521` — the 26 December retrospective add
was case-heavy. The later blocks drift up with `RHO_DRIFT_MU = +0.005/wk`, which is the North
Kivu composition effect of §2.3.

### 3.2 Turning points — `forecasts/all/turning_points/2026-12-29_full.csv` (40 rows)

**Current dynamics, both metrics (the "now" the regimes are measured against).**
*Cases:* weekly reported flow 474 → 438 → 431 → **432**; 7-on-7 **+0.23 %**, 14-on-14
**−2.72 %/wk**, 28-on-28 **−0.81 %/wk**; fitted slopes −2.90 % (4 wk), −0.78 % (8 wk),
−0.94 % (12 wk); halving time 23.5 weeks; **Rt proxy 0.943**. The curve is flat, and the
flatness is new: it has not risen week-on-week since 29 November, but it has not fallen for
three weeks either. Composition: Ituri **−16.1 %/wk**, extension **+4.0 %/wk** (0 % on notified
lines), North Kivu share 65.9 → **73.4 %**.
*Deaths:* 302 → 251 → 244 → **260**; 7-on-7 **+6.56 %**, 14-on-14 −4.53 %/wk, 28-on-28
**+2.54 %/wk**; fitted −4.66 % (4 wk) but **+1.63 %** (8 wk); Rt proxy 0.909. Deaths are the
noisier series about trend, and their 8- and 12-week fits are *positive* where the case fits are
negative — the composition effect again.

**How the probabilities follow from the Numbers distribution.** For every one of the 250 000
paths the classified object is the **weekly-equivalent reported flow in the block ending at the
horizon** — literally `new_k × 7 / block_len_k`, the same quantity whose quantiles §3.1 writes
(at `+1`, `new × 7/9`). Nothing is classified on the median. Then

```
lg_k = ln( (new_k * 7/block_len_k) / REF ) / (days_from_anchor_k / 7)       per week
REF  = LEVEL_C = 432.0 (cases)  or  RHO0*LEVEL_C = 257.47 (deaths)
C    = -0.01512 (cases, the model's own central latent rate)
C    = -0.01012 (deaths, = C_cases + RHO_DRIFT_MU)
continued_trend   |lg - C| <= 0.045
plateau           not continued_trend and |lg| <= 0.045
peak_decline      neither, and lg <  C
reacceleration    neither, and lg >= C
```

The reference is **fixed** at the model's central day-0 level and central rate rather than each
path's own draw (the convention introduced on 2026-11-10 and kept), and the **one-off reporting
layer is inside `new_k`** — the spec defines the regimes on the reported series and says
reporting artifacts can change them, so the block noise, the displacement, the carry-in, the
deferral, the missing-day term, the dump, the Kisangani branch and the two observed days are all
included.

Written probabilities:

| metric | horizon | continued | any change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.42 | 0.58 | 0.08 | 0.16 | **0.34** |
| cases | +2 | 0.45 | 0.55 | 0.08 | 0.18 | **0.29** |
| cases | +3 | 0.47 | 0.53 | 0.07 | 0.19 | **0.27** |
| cases | +4 | 0.45 | 0.55 | 0.07 | 0.23 | 0.25 |
| deaths | +1 | 0.37 | 0.63 | 0.04 | **0.31** | 0.28 |
| deaths | +2 | 0.44 | 0.56 | 0.05 | 0.22 | **0.29** |
| deaths | +3 | 0.50 | 0.50 | 0.05 | 0.20 | **0.25** |
| deaths | +4 | 0.48 | 0.52 | 0.05 | 0.23 | 0.24 |

**Reading them.**

* **The `+1` case tilt to reacceleration (0.34 against 0.16) is a reporting artifact, and is
  stated as one.** A quarter of the `+1` block is already observed, and those two days printed
  140 cases — a 490/week equivalent, 13 % above the current level — only because 34 of them were
  a *retrospective addition*. On notified lines the same two days ran at 53/day, below the
  level. The spec's regimes are defined on the reported series and reporting artifacts are
  allowed to move them, so the classification is formally correct; epidemiologically it is a
  backlog clearing, not growth. The mirror of this is the deaths `+1` tilt the other way
  (0.31 peak_decline): the bridge's death flow, 73 over two days = 255.5/week, is just *below*
  `REF_D = 257.5`, and the forward week projects ~254.
* **`peak_decline` can be read straight off the written Numbers quantiles.** At `+1` the case
  boundary is the weekly flow `432 × exp((−0.01512 − 0.045) × 9/7) = 399.9`, i.e. a 9-day block
  of **514.1**; the mass of the written `+1` `new` distribution below that is **0.155** against
  a written 0.16. The same check at `+2`, `+3`, `+4` gives case boundaries of 376.5, 354.6,
  333.9 with masses 0.180, 0.195, 0.234 against written 0.18, 0.19, 0.23; for deaths the
  boundaries are 308.4 (block), 227.0, 214.8, 203.3 with masses 0.307, 0.222, 0.203, 0.232
  against written 0.31, 0.22, 0.20, 0.23. **All sixteen agree.**
* **`plateau` is a thin sliver (0.04–0.08), and that is arithmetic, not neglect.** With
  `C = −0.01512` for cases the `continued_trend` set is `lg ∈ [−0.0601, +0.0299]`, and `plateau`
  is `{|lg| ≤ 0.045}` **minus** that — the band `(0.0299, 0.0450]`, of width **0.0151**. For
  deaths, with `C = −0.01012`, the sliver is `(0.0349, 0.045]`, width **0.0101**. The flatter
  the current regime, the less a plateau is a *change*: at `C ≈ 0` "going flat" *is* the
  continuation. This is the opposite of the 2026-12-22 run, where a steeper `C = −0.0223` made
  the plateau sliver nearly twice as wide.
* **Non-monotonicity across horizons is expected and present** (cases `peak_decline` 0.16 →
  0.18 → 0.19 → 0.23 while `reacceleration` falls 0.34 → 0.29 → 0.27 → 0.25): these are
  point-in-time regimes, and the `+1` block's two observed days do not recur at later horizons.
* **Deaths carry more `any_substantial_change` than cases at `+1`** (0.63 vs 0.58) because the
  death block is relatively wider (90 % width 39.4 % of the median against 31.7 %), so more mass
  escapes a band of fixed width.

### 3.3 Spillover — `forecasts/all/spread/2026-12-29_full.csv` (80 rows)

**The window.** The event is "reported **after the information cutoff** and by `horizon_date`",
so the hazard runs 2026-12-29 → horizon = **5, 12, 19, 26 days** (the corrected convention
introduced on 2026-12-22, not `days_from_anchor`).

**The base rate.** Uganda's last confirmed case in this outbreak was **2026-06-21**; since then
DRC has reported a further **13 093** confirmed cases to `OBS_END` (14 141 − 1 048 at 2026-06-21) and **no land neighbour has
reported a single confirmed BDBV case**. Weighting each elapsed week by that week's DRC case
flow relative to the `OBS_END` week — computed directly off the reference CSV, not typed in —
gives **30.31 anchor-week equivalents** of zero. Against a lognormal prior on the all-neighbour
weekly hazard (median 0.10, 90 % 0.02–0.40), the zero-count posterior mean is
**λ_A = 0.04221/week**.

**The export-channel strand.** Two documented infectious presences in a land neighbour in the
sixteen weeks to `OBS_END` — the Kenya index transiting Kampala on 2 October and the Nigeria
index flying out of Uganda on 3 October — give 0.125/week, trimmed to **0.095/week** (0.100 last
run) because both downstream chains are now formally closed (ECDC: Nigeria Ebola-free
7 December, **Kenya Ebola-free 23 December**) and no third presence has been documented in
twelve weeks. Multiplying by `P_PRESENCE_TO_CONFIRMED = 0.25` and an `OTHER_NEIGHBOUR_UPLIFT`
of 1.10 gives **λ_B = 0.02613/week**. Blending
`λ_ANY = 0.69·λ_A + 0.31·λ_B = **0.03722/week**`, with the weight on the zero record raised
0.68 → 0.69 for one more week of zero. (Last run: 0.03792/week — essentially unchanged.)

**Allocation across neighbours.** `E_i = multiplier_i × Σ_p w_{ip} · provincial weekly flow_p`,
using the **2-week mean** weekly confirmed cases from §2.3 plus an undetected floor
(Ituri 124.0, North Kivu 300.5, Haut-Uele 3.5, Tshopo 2.0 — each at `UNDETECTED_FLOOR = 3.0`;
South Kivu 0 + 3.0; Bas-Uele and the Ubangis at `ENDED_FLOOR = 2.0`, since Sud-Ubangi is 96 days
and Bas-Uele 79 days past their last confirmed case and Nord-Ubangi 46 days). Tshopo carries an
extra **`KISANGANI_UPLIFT = 8.0`** for the Kisanga island cluster, whose case count is not
published. Shares are `E_i^0.75`.

| neighbour | E_i | share | λ (/wk) | imported +1 → +4 | local +4 |
|---|---|---|---|---|---|
| **Uganda** | 259.1 | 0.609 | 0.02265 | 0.016 → 0.037 → 0.058 → **0.078** | 0.018 |
| **South Sudan** | 35.8 | 0.138 | 0.00514 | 0.004 → 0.009 → 0.014 → **0.018** | 0.006 |
| **Rwanda** | 26.2 | 0.109 | 0.00406 | 0.003 → 0.007 → 0.011 → **0.015** | 0.002 |
| **Burundi** | 11.4 | 0.058 | 0.00217 | 0.002 → 0.004 → 0.006 → **0.008** | 0.002 |
| **Central African Republic** | 3.9 | 0.026 | 0.00098 | 0.001 → 0.002 → 0.003 → **0.004** | 0.001 |
| **Tanzania** | 3.7 | 0.025 | 0.00094 | 0.001 → 0.002 → 0.003 → **0.003** | 0.001 |
| **Republic of the Congo** | 1.9 | 0.015 | 0.00056 | 0.000 → 0.001 → 0.002 → **0.002** | 0.001 |
| **Zambia** | 1.7 | 0.014 | 0.00052 | 0.000 → 0.001 → 0.001 → **0.002** | 0.000 |
| **Angola** | 0.5 | 0.005 | 0.00020 | 0.000 → 0.000 → 0.001 → **0.001** | 0.000 |
| **ANY_NEIGHBOUR** | — | — | — | 0.026 → 0.061 → 0.093 → **0.124** | 0.030 |

**How the DRC trajectory near each border enters.** The hazard is scaled day by day by the
*same* central trajectory as §3.1 raised to `TRAJ_POW = 0.90`, and each neighbour's exposure is
the corridor-weighted sum of the **provincial** flows that §3.1 and §3.2 decompose. So the
mechanism is explicit: Uganda's probability is flat week-on-week **not because nothing changed
but because two changes cancelled** — North Kivu's flow rose 284 → 317 while Ituri's fell
141 → 107, and the corridor weights put 0.80 on North Kivu and 0.62 on Ituri. What *did* change
is the risk profile: 54 % of the 4 357 daily DRC → Uganda passengers cross at **Kamango/Busunga
(1 308/day) and Mutwanga/Mpondwe (1 047/day)**, which sit in **Beni and Mutwanga — the two
leading hotspot health zones of the week**, with Mutwanga's contact follow-up at 30.4 % and
Beni's at 60.1 %. South Sudan's exposure falls again with Haut-Uele's flow (6.5 → 3.5 before
the floor) even though its *detection* conditions worsened (no contact data at all on
26 December, no alert raised at the crossings on the 25th with 29 % report completeness, three
of 13 laboratories, vaccination stopped on budget) — and a confirmed case **imported from Beni
died at Watsa on 27 December**, the province's second documented intra-DRC importation and a
reminder that the Haut-Uele corridor is now fed from North Kivu as well as Ituri. CAR keeps the
maximum multiplier precisely because what remains on its border is unobserved: Nord-Ubangi and
Sud-Ubangi carry no contact under follow-up at all, Bas-Uele activated **no** strategic point of
entry on 25 December, and MSF's withdrawal from Yakoma and Wapinda takes effect 31 December,
inside this window. Republic of the Congo and CAR also pick up a little from the Kisangani
uplift through the fluvial corridor weights.

**Dependence assumption for `ANY_NEIGHBOUR`.** The nine hazards share a lognormal frailty
(`FRAILTY_SD = 0.55`) capturing common drivers — the DRC trajectory, regional detection effort,
a common risk judgement — plus an independent per-neighbour frailty (`IDIO_SD = 0.30`), and all
are scaled by the same trajectory. `ANY` is `E[1 − exp(−Σ_i H_i)]`, i.e. **positive dependence**,
which keeps it at or below the independent sum. Because the CSV carries three decimals, the
Fréchet bounds `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` are **re-imposed on the rounded values**:
`+1` 0.016 ≤ 0.026 ≤ 0.027; `+2` 0.037 ≤ 0.061 ≤ 0.063; `+3` 0.058 ≤ 0.093 ≤ 0.099;
`+4` **0.078 ≤ 0.124 ≤ 0.131**.

**Local transmission** is the importation hazard convolved with a **gamma(mean 11 d, sd 4 d)**
import → first-locally-acquired-confirmation lag and multiplied by `q_local` (0.24 Rwanda …
0.52 South Sudan and CAR). That is why `ANY_NEIGHBOUR` local is **0.000 at +1** — only five days
of post-cutoff hazard against an 11-day median lag — and 0.004 / 0.016 / 0.030 thereafter;
`local ≤ imported` holds by construction and is asserted. The conditional-on-importation record
is not negligible — Uganda's May importation produced 5 local cases among 20, and Kenya's
October index produced 8 secondary cases — which is why `q_local` is 0.24–0.52 rather than near
zero.

**Drivers I could not assess:** informal crossing volumes anywhere, which the mobility file does
not cover and which are the likeliest route for an unobserved importation; neighbour-side
testing capacity and case definitions, so a neighbour's *detection* probability is assumed
rather than measured; whether the point-of-control strike in Beni/Oicha/Mabalako has ended, and
whether it let infectious travellers cross unscreened; South Sudan's and CAR's border-district
surveillance, for which the repository carries no indicator at all; whether the end-of-year
holidays change cross-border movement in either direction; and whether anything has changed in
any neighbour since **2026-11-15**, the latest report date on any non-DRC country entry in the
repository (ECDC's next update is 7 January 2027, i.e. after `+1`). The **level** of `ANY` is
the least evidence-constrained number in this set; its **ranking** is well supported.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-12-29_full.csv` (6 rows)

The nowcast is of the share of true cases (by onset) and deaths (by date of death) **up to
2026-12-25** that is **never** reported as confirmed. Reports still pending belong to §3.5.

**Construction.** One reporting-rate distribution per metric, built so that the *reported*
death-to-case ratio is explained exactly by the differential ascertainment:

```
CFR_obs = CFR_true * rho_D / rho_C      ->      rho_C = rho_D * CFR_true / CFR_obs
CFR_true ~ logit-normal(median 0.408, sigma 0.255)        90% CI ~ [0.30, 0.52]
rho_D    ~ logit-normal(median 0.645, sigma 0.450)        90% CI ~ [0.46, 0.79]
CFR_obs  ~ 0.592 * lognormal(cv 0.050)
rho_C    = rho_D * CFR_true / CFR_obs * exp(0.000) * lognormal(sigma 0.13)
```

**The `CFR_obs` read (0.592, up from 0.572).** Published cumulative `7 139/14 141 = 0.5048`;
last 7 days `260/432 = 0.6019`; last 14 days `504/863 = 0.5840`; last 28 days
`1 057/1 775 = 0.5955`; outcome-known ceiling `7 139/(7 139+3 963) = 0.6430`, with **3 039
confirmed cases still without a recorded outcome** and 900 suspected cases in isolation at
27 December. The **order of the flow reads inverted** this week — the 28-day read is now
*above* the 14-day, where for the previous three runs it was below — because North Kivu, whose
cumulative case fatality is 57.3 % against Ituri's 47.9 %, went from 65.9 % to 73.4 % of the
weekly flow. 0.592 sits just **below the 28-day read and above the 14-day**, inside the
0.584–0.602 flow band; the CV widens 0.046 → 0.050 because the band is wider and is being moved
by composition rather than noise. The validator asserts `0.5048 < CFR_OBS < 0.6430`.

**The signals behind `rho_D = 0.645`** (down 0.015 from 0.660; sigma 0.440 → 0.450). Against
death ascertainment this week:

* **Kisanga island** — Ebola confirmed at Kisangani on 26 December only *after* more than
  **30 community deaths**, with no case figure communicated and the provincial table still
  recording none (§2.5). A cluster of that size uncounted in a provincial capital is the most
  concrete observation of death under-ascertainment the record has produced.
* **National contact follow-up fell to 71.2 %** (16 400 of 23 018) on 27 December — North Kivu
  65.4 %, Mutwanga 30.4 %, Beni 60.1 % with **1 107 contacts never seen** — against 95 % stated.
* **Tshopo** carried out only **five of 14** post-mortem swabs on family refusals and sampled
  **10 of 35** suspects (29 %); 87 % of its validated suspects were not transferred on 21 Dec.
* **Haut-Uele** transmitted no follow-up data on 26 December; Rungu's 96 listed contacts have
  been displaced by armed exactions for more than three weeks; Watsa had 35–98 never seen.
* **Beni's Butsili health centre was vandalised** and Masereka's nurses threatened with weapons
  on 26 December; only three of North Kivu's 36 incidents were resolved within 48 hours.

For death ascertainment: the **community share of confirmed deaths fell 0.648 → 0.601**
(146 of 243 over the cohort week), so proportionally more counted deaths occurred inside a
treatment centre, where they are counted automatically rather than depending on a community
alert; alert verification held at 100 % every day; North Kivu analysed 287 of 289 samples on
25 December with none pending. Net **−0.015**, the same size as last week's cut and no more,
because this is a **cumulative** nowcast and one degraded week is about 3 % of the denominator.

**The case side.** The CFR identity pushes `rho_C` down because `CFR_obs` rose 3.5 % and
`rho_D` fell 2.3 %. The direct case-side evidence is mixed: the share of cases first detected
at death is essentially flat (0.367 against 0.370); contact **listing** rose (an influx of
1 137 new contacts in North Kivu, 340 at Beni); but follow-up, alert validation (10.9 % → 7.0 %
of alerts validated between 24 and 25 December) and transfer all degraded. So `RHO_C_TILT`
stays **retired at 0.000** and `RHO_C_EXTRA` widens 0.12 → **0.13** to carry the extra doubt.

**Written values.**

| metric | quantity | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|
| cases | reporting_rate | 0.273 | 0.361 | **0.433** | 0.514 | 0.648 |
| cases | underreporting_rate | 0.352 | 0.486 | **0.567** | 0.639 | 0.727 |
| cases | underreporting_factor | 1.54 | 1.95 | **2.31** | 2.77 | 3.66 |
| deaths | reporting_rate | 0.464 | 0.573 | **0.645** | 0.711 | 0.792 |
| deaths | underreporting_rate | 0.208 | 0.289 | **0.355** | 0.427 | 0.536 |
| deaths | underreporting_factor | 1.26 | 1.41 | **1.55** | 1.75 | 2.16 |

The two derived quantities are monotone transforms of the **written** 3-dp reporting rate, so a
reader can reproduce them exactly from the published row: `underreporting_rate` at `lo90` is
`1 − reporting_rate` at `hi90` (`1 − 0.648 = 0.352`), `underreporting_factor` at `hi90` is
`1/0.273 = 3.66`, and medians map to medians (`1 − 0.433 = 0.567`, `1/0.433 = 2.31`). The
validator checks all 19 levels for both metrics.

**Implied quantities.** `CFR_true = CFR_obs × rho_C / rho_D = 0.592 × 0.433 / 0.645 = 0.3974`,
inside the prior (median 0.408, 90 % CI [0.30, 0.52]) and slightly below it — the gap is the
retired tilt and the widened extra sigma, both named. Implied true cumulative totals **at the
anchor**: ≈ **32 300 cases** and ≈ **10 950 deaths** to 2026-12-25, against 14 001 / 7 066
reported (last run ≈ 29 530 / ≈ 10 305 against 13 566 / 6 800).

**Signals I could not assess:** no serosurvey; no burial-alert *denominator* (how many deaths in
affected zones generate an alert at all); no capture–recapture between the alert and laboratory
systems; no published onset-date distribution; and no revision history of the cumulative series
from which to measure ascertainment drift directly. The Kisanga island cluster is treated as
evidence about the detection *process* (hence the `rho_D` cut) and separately as a pending
*report* (hence the §3.1 branch and the §3.5 administrative arm) — deliberately not double
counted as never-reported.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-12-29_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-12-27` (**2026-12-21 … 2026-12-27**), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4. With the
in-repo sitrep fill the series now runs to 2026-12-27, so for the first time in several runs the
cohort's **last day has visible first reports**.

**Delay model**, computed exactly per scenario from the mixture CDF:

```
cases   36.5 % of the cohort ~ Gamma(mean 10.5 d, sd 4.5)  onset -> death -> post-mortem
                                confirmation  (146 community deaths / 398 notified new cases
                                over the cohort week = 0.367; 146/432 = 0.338 on the
                                cumulative increment)
        63.5 %               ~ Gamma(mean  4.2 d, sd 3.0)  onset -> alert -> validation ->
                                investigation -> transfer -> laboratory -> sitrep
deaths  60.0 % (community)   ~ Gamma(mean  2.9 d, sd 2.6)
        40.0 % (in-centre)   ~ Gamma(mean  0.6 d, sd 0.8)
both    administrative arm   ~ Gamma(mean 14 d, sd 9)      14.0 % of cases, 16.0 % of deaths
scenario spread   delay x lognormal(sigma 0.36 cases / 0.37 deaths), and with probability
                  P_DRAG = 0.33 a dragged-backlog scenario x (1 + U(0.25, 0.90))
CHRISTMAS  CERTAIN: reporting TIME over cohort days 4-8 (25-28 Dec) runs at U(0.60, 0.92)
           of normal speed.  The EXISTENCE is observed (the CSV lost 26 and 27 December,
           the isolation column collapsed to 229 on the 26th, North Kivu transmitted no
           contact data on the 25th, Haut-Uele none on the 26th, Ituri's four largest health
           zones none on the 27th); only the magnitude is assumed.
NEW YEAR   with probability P_HOL = 0.55 -- the SAME latent event as the numbers-side
           displacement -- reporting time over cohort days 10-15 (31 Dec - 5 Jan) runs at
           U(0.55, 0.90) of normal speed; after that it is normal again.
onsets     uniform over the seven cohort days; a member's primary event sits at the MIDDLE of
           its day and the observation point at the END of day T, so its available reporting
           time is eff(T+1) - eff(j+0.5) on the effective clock (the double-censoring
           correction EpiNow2 / Park et al. require).
```

**The three changes that drive the result.** (i) `COMM_SHARE_D` falls **0.630 → 0.600** and
`PM_SHARE_C` rises **0.360 → 0.365**, read directly off the sitrep community / treatment-centre
splits for 21–27 December (24/14, 26/12, 12/7, 28/15, 25/20, 14/20, 17/9 → 146 community of
243 notified deaths). (ii) The administrative arms rise **0.128 → 0.140** (cases) and
**0.150 → 0.160** (deaths), on the Kisanga island cluster confirmed with no case count, North
Kivu's 26 and 38 samples in progress on 23–24 December, Haut-Uele's three of 13 laboratories all
week, Bas-Uele's six haemolysed samples of 20, the reference CSV's own two missing days, and the
**measured** +34/+14 retrospective addition of 26 December. (iii) **The holiday compression now
sits inside the cohort's own week** (days 4–8 against days 10–21 last run), which is the main
reason `unreported_this_week` rises.

**Identities.** On every scenario `R(T)` is the share reported by the end of cohort day `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence `unreported_this_week = Σ_k late_report_+k +
still_unreported_+4` and `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j`
hold **exactly on all 120 000 scenarios** (asserted inside `cohort_fracs`). Quantiles are then
taken per quantity, so the identities hold only approximately on the medians: cases
`0.428 + 0.232 + 0.079 + 0.022 + 0.012 = 0.773` against a median `unreported_this_week` of
**0.787** (gap 0.014); deaths `0.286 + 0.074 + 0.034 + 0.016 + 0.013 = 0.423` against **0.428**
(gap 0.005). At every quantile level `still_unreported` is non-increasing in `k` and
≤ `unreported_this_week`, which the validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.787** | 0.428 | 0.232 | 0.079 | 0.022 | 0.355 | 0.113 | 0.034 | **0.012** |
| deaths | **0.428** | 0.286 | 0.074 | 0.034 | 0.016 | 0.137 | 0.063 | 0.029 | **0.013** |

Reading: of the cases with onset 21–27 December that will ever be confirmed, about **21 %** had
been reported by 27 December (24 % last run); roughly **43 %** arrive in the week to 3 January
and another **23 %** in the week to 10 January, leaving **1.2 %** still to arrive after four
weeks. A 21 % within-week share is what a mean blended delay of 7.6 days implies for onsets
spread uniformly over the week, so the number is a consequence of the delay mixture, not a free
parameter. For deaths the cohort is far less truncated (**43 %** outstanding, against 39 % last
run) because a death in a treatment centre is counted the same day — but it is **more**
truncated than last week because the Christmas compression lands inside the cohort week. The
`+2` case late-report fraction rises **0.185 → 0.232**: that is the New Year compression (cohort
days 10–15) pushing mass into the 4–10 January week, the same catch-up that §3.1 carries as the
block-0 shed.

**Signals I could not assess:** INSP publishes no onset-date or date-of-death distribution and
no reporting triangle, so the delay parameters are inferred from the *structure* of the cascade
(alert → verification → validation → investigation → transfer → laboratory → sitrep, whose daily
completion rates **are** published) rather than fitted to observed backfill; the one directly
measured backfill event (+34/+14 on 26 December) calibrates the *existence and rough size* of the
administrative arm but is a single day, not a triangle; the burial and sample backlog counts are
province-day snapshots; the magnitudes of both compressions are assumed, with only their
existence observed; and the Kisanga island cluster has **no published case count at all**, so
how much of it belongs to this cohort rather than to November/December cohorts is unknown.

---

## 4. Cross-deliverable coherence

**4.1 Numbers ↔ turning points.** The regime probabilities are computed on the *same* 250 000
paths, from the *same* quantity whose quantiles §3.1 writes: `new_k × 7/block_len_k`. Nothing is
classified on the median. The agreement is checkable from the published CSVs alone: the
`peak_decline` boundary implied by `C` and `TP_DELTA` is a number of cases, and the mass of the
written `new` distribution below it reproduces the written probability at all sixteen
metric-horizons (§3.2, to within 0.01). The `+1` asymmetry in both metrics is traced to the two
already-observed days in the block, which also fix the `+1` Numbers median.

**4.2 Numbers ↔ underreporting.** §3.1 forecasts **reported** counts, so ascertainment enters it
only through *changes* in reporting over the window, not through its level. I assume
**stable mean ascertainment** with drift: a persistent random walk of `ASC_SIG = 0.030/week`
(cases) and `0.028/week` (deaths), i.e. roughly a ±6 % band on the reported level by `+4`, plus
the separate reporting-layer terms. That is consistent with §3.4 being a *cumulative* nowcast
whose median moves only 0.459 → 0.433 (cases) and 0.660 → 0.645 (deaths) in a week. The two are
coupled through the death-to-case relationship: §3.4 says deaths are ascertained about
**1.49× better** than cases (0.645 / 0.433), and §3.1's reported ratio of 0.578–0.600 is
`CFR_true × rho_D / rho_C = 0.397 × 1.49 = 0.592`, which is exactly `CFR_OBS`. The identity is
closed, not asserted.

**4.3 Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is what
never arrives, §3.5 is the delay among what does. The implied share of the **cohort's true**
cases reported by `+k` is `reporting_rate × (1 − still_unreported_+k)`:

| metric | +1 | +2 | +3 | +4 | cumulative rate (§3.4) |
|---|---|---|---|---|---|
| cases | 0.279 | 0.384 | 0.418 | **0.428** | 0.433 |
| deaths | 0.557 | 0.604 | 0.626 | **0.637** | 0.645 |

Both rise monotonically and converge on the §3.4 cumulative reporting rate from below without
crossing it — which is the plausibility test: a four-week-old cohort should be nearly, but not
quite, as completely reported as the outbreak to date. The residual gaps (0.005 and 0.008) are
the `still_unreported_+4` tails. The validator asserts both the monotonicity and the ceiling.

**4.4 Late reporting ↔ numbers.** The backlog that §3.5 says will arrive is the same backlog
§3.1 adds to the reported blocks, and the two are kept consistent in three places. (i) The
**New Year compression** in §3.5 (cohort days 10–15, probability `P_HOL = 0.55`) is the *same
latent event*, with the *same probability*, as the block-0 shed in §3.1 — one holiday, one
parameter. (ii) §3.5 says ≈ 43 % of the 21–27 December case cohort arrives in the week to
3 January; §3.1's `+1` block is exactly that week plus the two observed days, and its forward
median of 426 against a day-0 level of 432/week is what a stable cohort with that arrival
profile produces. (iii) The dip to watch is **not** in the cumulative series — it held at 432 —
but in the *notified* lines, which fell to 398 for the week while the cumulative rose 432 on a
+34 retrospective add. §3.5 reads that pair exactly as the model implies: the notified lines dip
over the holidays, the cumulative is held up by backfill, and the backfill is the late reporting.

**4.5 Spillover ↔ the rest.** Same anchor, same `OBS_END`, same hotspot read. The spillover
hazard is scaled by the *same* central national trajectory as §3.1 (`TRAJ_POW = 0.90`) and
allocated by the *same* provincial decomposition as §2.3 and §3.2, so the two deliverables
cannot drift apart: if the extension-escalation branch of §3.1 is right, North Kivu's exposure
and therefore Uganda's and Rwanda's probabilities rise with it. Uganda's flat week-on-week
number is the arithmetic of §2.3 — North Kivu +33, Ituri −34, corridor weights 0.80 and 0.62 —
not an unchanged judgement. The Kisangani cluster that raises §3.1's right tail and §3.4's
underreporting also raises Tshopo's exposure floor, which is why Republic of the Congo and CAR
move up a notch.

**4.6 One story in one sentence.** The reported curve is flat because a collapsing Ituri and a
flat-to-rising North Kivu now almost exactly offset; the holidays are moving reported mass
around without changing that; a quarter of true cases and roughly two thirds of true deaths are
being captured; about a fifth of this week's eventual case reports are in hand; and with no
neighbour case in six months the cross-border probability stays low but is concentrated on the
Beni–Mutwanga crossings into Uganda.

---

## 5. Self-check

`python3 -I forecasts/all/scripts/validate_2026-12-29.py` → **ALL CHECKS PASSED**.

* **Headers** byte-identical to the 2026-12-22 files for all five deliverables.
* **Row counts**: 16 / 40 / 80 / 6 / 18, each with the exact expected key set.
* **Interval ordering** `lo90 ≤ … ≤ median ≤ … ≤ hi90` in all 16 + 6 + 18 interval rows.
* **Numbers**: non-negative integers; cumulative ≥ anchor and non-decreasing across horizons at
  every one of the 19 quantile levels; `+1` cumulative = anchor + `+1` new at every level.
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any = plateau + peak_decline + reacceleration` for all 8 metric-horizons, to 2 dp; regimes
  computed for new cases and new deaths separately, each from its own series, on the Numbers
  paths; non-monotone across horizons, as the spec allows.
* **Spillover**: non-decreasing in `k`; `local ≤ imported` everywhere;
  `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at every horizon and event; the nine land neighbours plus
  `ANY_NEIGHBOUR`; the documented ranking South Sudan ≥ Rwanda ≥ Burundi and Uganda first hold
  at every horizon.
* **Underreporting**: `underreporting_rate[q] = 1 − reporting_rate[mirror q]` and
  `underreporting_factor[q] = 1 / reporting_rate[mirror q]` at all 19 levels for both metrics;
  no horizon columns.
* **Late reporting**: fractions in [0, 1] to 3 dp; `still_unreported` non-increasing in `k` and
  ≤ `unreported_this_week` at every quantile level; the scenario identities asserted inside the
  generator.
* **Shared frame**: `forecast_date = 2026-12-29`, `anchor_date = 2026-12-25`,
  `days_from_anchor ∈ {9,16,23,30}` and `horizon_date ∈ {2027-01-03, -01-10, -01-17, -01-24}`
  identical in every CSV that carries them; `current_week_ending = 2026-12-27` with
  `horizon_week_ending` equal to `horizon_date` at the same `+k`.
* **Traceability**: every current-outbreak figure quoted above is reproduced by
  `diagnostics_2026-12-29.py` from `data/processed/DRC_numerical_data_daily.csv` and the in-repo
  summary JSONs; every web input carries a URL and an access date in §1.2 and contributes only
  method, a parameter, or an external cross-check — no current-outbreak count.
