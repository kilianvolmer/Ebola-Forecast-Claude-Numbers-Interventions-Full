# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-10-27** (Tuesday) · **information cutoff 2026-10-27T00:00Z** ·
**`anchor_date` = 2026-10-24** · **anchor 9 964 confirmed cases / 4 841 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-10-27_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-10-27_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-10-27_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-10-27_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-10-27_full.csv` | 18 |

Code, all under `forecasts/all/scripts/`:

* `2026-10-27_diagnostics.py` — evidence extraction and the data reconciliations; **writes nothing**.
* `2026-10-27_all_forecast.py` — the model (numpy seed `20261027`, 250 000 latent daily paths,
  400 000 underreporting draws, 120 000 delay scenarios); writes the five CSVs.
* `2026-10-27_validate.py` — the self-check; **2 437 assertions, all pass**.

Run with `/usr/bin/python3.13` (the only interpreter in this image carrying numpy, 2.5.3).

> **Headline: the plateau has broken upward on both metrics, and the deaths curve has broken
> harder than the cases curve.** On the anchor-aligned calendar the last five weeks of confirmed
> cases are **395 → 477 → 434 → 477 → 509** and of confirmed deaths **202 → 213 → 222 → 225 →
> 280**; 7-on-7 is **+6.5 %/week** for cases and **+21.9 %/week** for deaths, 14-on-14 **+4.0 %**
> and **+7.5 %**, while 28-on-28 is still slightly negative (**−1.6 %**, **−1.3 %**). WHO's own
> 21-day comparison agrees: 1 466 confirmed cases in 29 Sep–19 Oct against 1 328 in 8–28 Sep
> (**+10.4 %**) and 692 deaths against 644 (**+7.5 %**), which it calls "renewed intensification
> of transmission". The composition has moved again — North Kivu took **44.3 %** of the
> 24 October confirmations against Ituri's 50.0 %, and North Kivu's case-fatality (56.1 %) is
> above the national average. So the medians are **~572 new cases over the 8-day bridge to
> 1 November, then ~503 → 499 → 493 per week**, and **~295 then ~260 → 257 → 253 deaths** — flat
> to very slightly declining in rate, not the clean decline earlier runs kept building in. The
> two big revisions this week are to **deaths** (the previous run's death forecast was missed
> above its hi90) and to **spillover** (revised back up roughly 50 % after the Kenya cluster grew
> 1 → 9 and Nigeria confirmed its first case, both travellers having transited Uganda).

---

## 0. What changed since the 2026-10-20 run, and the score

The mounted previous run (`forecasts/all/.../2026-10-20_full.csv`, anchor 2026-10-18,
9 552 / 4 602) had one horizon inside the now-observed record: **+1 = 2026-10-25**, a 7-day
window 2026-10-19 … 2026-10-25. The series now covers **six of those seven days**
(2026-10-19 … 2026-10-24), so the score below pro-rates the observed six-day total to seven
days. That is the only fair comparison available and it is stated as such.

| metric | forecast +1 median | 90 % interval | observed 6 d | 7-day equivalent | percentile reached |
|---|---|---|---|---|---|
| new cases | 485 | 386 – 626 | 412 | **480.7** | ≈ **50th** |
| new deaths | 226 | 192 – 270 | 239 | **278.8** | **above the 95th** |

Arithmetic: `cases[2026-10-24] − cases[2026-10-18] = 9 964 − 9 552 = 412`, `412 × 7/6 = 480.7`;
`deaths 4 841 − 4 602 = 239`, `239 × 7/6 = 278.8`. (Comparing the raw six-day totals against the
distribution scaled by 6/7 gives the same verdict: 412 vs a scaled median of 415.7, and 239 vs a
scaled hi90 of 231.4.)

Scored across the last four runs:

| run | +1 cases percentile | +1 deaths percentile |
|---|---|---|
| 2026-09-29 | ≈ 95th | ≈ 80th |
| 2026-10-06 | ≈ 55th | ≈ 55th |
| 2026-10-13 | ≈ 73rd | ≈ 65th |
| **2026-10-20** | **≈ 50th** | **> 95th** |

**The case model is now well calibrated; the death model is not.** Every run has put deaths at
or above the median and this one broke the interval. Five changes follow.

1. **Deaths are re-parameterised.** `RHO0` moves 0.472 → **0.5204**, `RHO_DRIFT_MU` −0.008 →
   **−0.004**, `SIG_OBS_D` 0.058 → **0.075**, `ASC_D_SIG` 0.015 → **0.022**, and a *new* named
   parameter `RHO0_SD = 0.055` puts an explicit log-normal uncertainty on the anchor
   death-to-case ratio itself. The weekly ratio has run 0.511, 0.447, 0.512, 0.472, **0.550** —
   it is not a smooth, slowly falling quantity, and last week's model treated it as one.
2. **The latent process is simulated on a DAILY grid.** The anchor (2026-10-24) is a Saturday, so
   `+1` is an **8-day** bridging interval (2026-10-25 … 2026-11-01) and `+2..+4` are ordinary
   7-day weeks. Weekly log-growth drift is interpolated piecewise-linearly onto days and the
   horizon blocks are integrals of the daily intensity. This also makes the turning-point
   classification exact at a non-integer week offset (`lg = ln(flow_k/flow_0) ÷ (days/7)`).
3. **The anchor growth rate is raised, not shaded.** National `r0` mean **+0.0247/week**
   (Rt proxy **1.055**) against last week's +0.0178, because every short read turned up.
4. **The level is a documented three-way blend** (§2.2) rather than a single fit, because the
   two week-calendars disagree about the slope purely through alignment.
5. **Spillover is revised up by about 50 %** (§3.3). `ANY_NEIGHBOUR` imported at +4 goes
   0.198 → **0.298**. Last week's cut rested on "no cross-border export has happened in 17
   weeks". That premise is now falsified at the regional level: Kenya's cluster grew from 1 to
   **9** confirmed cases and **Nigeria confirmed its first case on 20 October** — and *both*
   index travellers transited **Uganda**, a land neighbour, in the first days of October.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case and death figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-10-24**; the anchor and every weekly total, growth read and fit in this file |
| `data/spread-summaries/spread_summary.json` | INSP situation reports **N°158–163** (reporting days 19–24 Oct): per-day province splits, community-vs-treatment-centre death splits, laboratory samples and positivity, the Kasindi body interception, Mahagi's re-ignition; the Kenya, Nigeria, Uganda, France and Germany country records; WHO external situation report 23 (data as of 19 Oct) |
| `data/context-summaries/context_summary.json` | national contact-follow-up rates by day, the alert → validation → investigation → transfer cascade, laboratory throughput and positivity by province, safe-burial and swabbing performance, point-of-entry traveller volumes and screening refusals, access and security constraints |
| `data/npi-summaries/npi_summary.json` | alert and burial tables for 21–24 Oct, decontamination, triage, transit-centre and ring-opening activity |
| `data/pharma-summaries/pharma_summary.json` | population-level deployment counts only: Ervebo frontline-provider coverage, PARTNERS (520) and EBO-PEP (307) enrolment, the TUMAINI launch, free-of-charge-care deployment |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda's May–July 2026 series in this outbreak: 20 cumulative confirmed, **15 imported / 5 local**, 2 deaths, last new case 2026-06-21, dashboard frozen at 2026-07-28 |
| `forecasts/all/.../2026-10-20_*.csv`, `forecasts/all/reasoning/2026-10-20_all-forecast-full.md` | the mounted previous run, scored in §0; its reconciled INSP N°127–157 province table supplies the three Sunday weeks before the anchor window |

### 1.2 Web (external checks, method and parameters only; **no** current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| ECDC, *Epipulse event 2091 — multi-country Bundibugyo ebolavirus outbreak*, https://www.ecdc.europa.eu/en/epipulse_event/2091 | page updated **2026-10-21** | **external check**: DRC 9 637 confirmed cases / 4 646 deaths with data through 19 Oct — **identical to the in-repo series**; Kenya 9 confirmed / 1 death as of 21 Oct; Nigeria 1 confirmed, reported 20 Oct. ECDC states the DRC outbreak "is likely larger than reported, given gaps in epidemiological information and limited contact follow-up" (supports §3.4) and cites WHO that "neighbouring countries sharing land borders with DRC are considered at high risk of further spread" (supports §3.3). |
| UKHSA, *Outbreaks under monitoring, week 41 (week ending 11 October 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026 | page updated **2026-10-15** | external check at 11 Oct: 9 066 / 4 381, identical to the series; Uganda's outbreak declared over 27 Aug 2026 (20 confirmed, 2 deaths, 15 imported + 5 secondary); WHO risk **very high in DRC, high for bordering countries, low elsewhere**; PHEIC maintained. (The week-42 and week-43 editions return HTTP 404 and were not available at the cutoff.) |
| Chamla et al., recalibrated stochastic modelling study, *Lancet Infect Dis* 2026, as summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | the published spillover prior and its calibration record: 12-week P(≥1 arriving case) South Sudan ≈ 69.3 %, Rwanda ≈ 8.6 %, Burundi ≈ 2.0 %. None occurred in the 18 weeks since; the **ranking** (South Sudan ≫ Rwanda ≫ Burundi) is retained, the **level** is not. |
| Park et al., *Estimating epidemiological delay distributions for infectious diseases* (methods review incl. the 2014–16 Sierra Leone Ebola data), https://medrxiv.org/content/10.1101/2024.01.12.24301247v1.full | 2024 | method: failing to account for **right truncation** biases the estimated mean delay downward in real-time analysis, and double censoring of primary and secondary events matters. This is why §3.5 computes the cohort fractions from an explicit onset-day × delay-CDF construction rather than from an apparent empirical delay. |
| EpiNow2 documentation, *Model definition: estimate_truncation()* and *Understanding delay distributions*, https://epiforecasts.r-universe.dev/EpiNow2/doc/delays.html | accessed 2026-10-27 | method: parametric (Gamma) delay specification and CDF-differencing with the primary event treated as occurring at a known time within the interval — the construction used in §3.5. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation interval Gamma(mean 15.3 d, sd 9.3 d), used **only** to convert growth rates into the Rt proxies quoted in this file. |

No operational biological, laboratory, clinical or protocol material was sought, opened or used
anywhere in this run. The pharma and NPI summaries were read only for population-level
deployment and activity counts (§2.4).

---

## 2. Shared frame and evidence

### 2.1 Frame (byte-identical in every CSV that carries these columns)

```
forecast_date       2026-10-27
anchor_date         2026-10-24   (latest date the DRC series reports either metric)
anchor              9 964 confirmed cases, 4 841 confirmed deaths (2 670 recovered)
horizons +1..+4     2026-11-01, 2026-11-08, 2026-11-15, 2026-11-22  (first four Sundays > 10-27)
days_from_anchor    8, 15, 22, 29                       <- +1 is an EIGHT-day bridge
block length        8, 7, 7, 7 days for the "new" counts
current_week_ending 2026-10-25   (latest Sunday on or before forecast_date) = anchor_date + 1 d
horizon_week_ending 2026-11-01, 2026-11-08, 2026-11-15, 2026-11-22   == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
                    South Sudan, Tanzania, Uganda, Zambia     (DRC's nine land neighbours)
```

Two consequences of the calendar, both handled explicitly:

* **`+1` spans 8 days, not 7.** `new` at `+1` is the increase from 2026-10-24 (exclusive) to
  2026-11-01 (inclusive). Its median is therefore ~8/7 of a weekly figure; the model integrates
  the daily intensity over the block rather than scaling a weekly number.
* **`current_week_ending` (2026-10-25) is one day past `anchor_date`.** The late-reporting cohort
  is onsets / dates of death in **2026-10-19 … 2026-10-25**, and the published series ends on
  2026-10-24, so the cohort's final day has no observed reporting at all. This does not change
  the construction — §3.5 never observes the cohort's denominator in any week — but it does mean
  the truncation is one day deeper than in a run whose anchor is itself the Sunday.

Kenya (9 confirmed), Nigeria (1 confirmed), France (1 travel-associated) and Germany (1 medical
evacuation) share **no land border** with DRC, so under the spec none is in the neighbour set.
Kenya and Nigeria nevertheless matter enormously as evidence, because both index travellers
passed through Uganda (§3.3).

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

The series has **no gaps at all** between 2026-05-14 and 2026-10-24 in the two forecast metrics
after the 2026-10-07/-08 blanks were closed by the 2026-10-09 value; the 2026-10-03 sitrep gap
(no INSP N°142 exists) remains a province-attribution gap only.

Weekly totals on the **anchor-aligned** calendar (weeks ending Saturday, the anchor's weekday):

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-08-22 | 569 | 81.3 | 317 | 45.3 | 0.557 |
| 2026-08-29 | 527 | 75.3 | 269 | 38.4 | 0.510 |
| 2026-09-05 | 563 | 80.4 | 264 | 37.7 | 0.469 |
| 2026-09-12 | 596 | 85.1 | 300 | 42.9 | 0.503 |
| 2026-09-19 | 472 | 67.4 | 224 | 32.0 | 0.475 |
| 2026-09-26 | 395 | 56.4 | 202 | 28.9 | 0.511 |
| 2026-10-03 | 477 | 68.1 | 213 | 30.4 | 0.447 |
| 2026-10-10 | 434 | 62.0 | 222 | 31.7 | 0.512 |
| 2026-10-17 | 477 | 68.1 | 225 | 32.1 | 0.472 |
| **2026-10-24** | **509** | **72.7** | **280** | **40.0** | **0.550** |

Growth reads (`r` per week on the natural-log scale):

```
 7-on- 7  cases  477 ->  509  r = +0.06493     deaths  225 ->  280  r = +0.21869
14-on-14  cases  911 ->  986  r = +0.03956     deaths  435 ->  505  r = +0.07461
28-on-28  cases 2026 -> 1897  r = -0.01645     deaths  990 ->  940  r = -0.01296
```

Log-linear fits on the same calendar:

```
4-week  cases level 494.5  slope +0.02893/wk   deaths level 264.8  slope +0.08339/wk
5-week  cases level 505.4  slope +0.05071/wk   deaths level 261.4  slope +0.07079/wk
8-week  cases level 449.9  slope -0.02241/wk   deaths level 229.3  slope -0.01191/wk
4-week  mean  cases 474.25                     deaths 235.0
```

**The two calendars disagree, and the disagreement is pure alignment.** On the Sunday calendar
the last four complete weeks are 487, 463, 486 and (7-day-equivalent) 480.7 — a four-week slope
of **+0.0009/week**, i.e. flat. On the anchor-aligned calendar the same days give 477, 434, 477,
509 — **+0.0289/week**. The difference is that 2026-10-18, a 97-case day, ends one window and
sits inside the other. Neither alignment is "right"; the level and the slope are therefore both
blended rather than taken from one of them:

```
LEVEL_FIT_C = 0.40 x 494.5 + 0.40 x 505.4 + 0.20 x 474.25 = 494.9 cases/week  (70.69/day)
LEVEL_FIT_D = 0.40 x 264.8 + 0.40 x 261.4 + 0.20 x 235.0  = 257.5 deaths/week
RHO0        = 257.5 / 494.9 = 0.5204 reported deaths per reported case
```

The 20 % weight on the plain four-week mean is the part no alignment choice can inflate. For the
growth rate, the component means `R_I_MU = +0.005` and `R_E_MU = +0.047` give a national
`r0` with mean **+0.0247/week** (5–95 % −0.0360 to +0.0847) — a shrunk version of the measured
reads (7-on-7 +0.0649, 14-on-14 +0.0396, 4-week fit +0.0289, 5-week fit +0.0507, 28-on-28
−0.0165, 8-week −0.0224, WHO's 21-on-21 +0.0330). **Rt proxy 1.055**; the relaxation target
`R_INF_MU = −0.035/week` corresponds to **Rt 0.925**. The outbreak is just above the Rt = 1 line.

**Province split.** Reporting days 19–24 October (INSP N°158–163) give Ituri 219, North Kivu 177,
Haut-Uélé 21, Tshopo 4, Nord-Ubangi 1 — a narrative total of **422** against a cumulative-series
increment of **412**. The gap is one sitrep's internal inconsistency: N°160 states 71 new cases
on 21 October while its own cumulative advances 9 704 → 9 765 = 61. *The cumulative series is
authoritative*; the narrative shares are rescaled by 412/422 = 0.9763 and then to a 7-day
equivalent. That gives the current province flow

| | Ituri | N. Kivu | Haut-Uélé | Tshopo | Nord-Ubangi | total |
|---|---|---|---|---|---|---|
| 7-day equivalent | **249.4** | **201.6** | 23.9 | 4.6 | 1.1 | 480.7 |

against the previous Sunday weeks (totals forced to the authoritative series, the extension
absorbing the 2026-10-03 residual):

| week ending | total | Ituri | extension | Ituri share |
|---|---|---|---|---|
| 2026-09-27 | 383 | 235 | 148 | 0.614 |
| 2026-10-04 | 487 | 261 | 226 | 0.536 |
| 2026-10-11 | 463 | 245 | 218 | 0.529 |
| 2026-10-18 | 486 | 266 | 220 | 0.547 |
| **2026-10-19..24 (7-d eq.)** | **480.7** | **249.4** | **231.3** | **0.519** |

Ituri: 4-week slope **−0.0054/wk**, 5-week **+0.0138**, 7-on-7 **−0.0643** → central ≈ 0, nudged
to +0.005 because **Mahagi reported its first confirmed case since July 2026 on 21 October** and
Mandima posted 15 and 20 cases on 23–24 October. Extension: 4-week **+0.0079**, 5-week **+0.1131**
(dip-driven), 7-on-7 **+0.0501** → central +0.047; North Kivu has gone **116 → 149 → 182 → 173 →
202** cases/week across the five windows and took **44.3 %** of the day's confirmations on
24 October.

**Laboratory table** (INSP N°158–163, national):

```
19-24 Oct  : 3 063 samples over 6 days = 510.5/day, 422 positive, positivity 13.78 %
12-18 Oct  : 3 147 samples over 7 days = 449.6/day, 485 positive, positivity 15.41 %
            -> throughput +13.5 %/week, positivity -10.6 % relative
```

Reported cases = samples × positivity, and the daily positives match the day's new confirmed
cases. So the reported count is *flat to slightly rising only because a widening testing frame is
offsetting a falling yield in the tested pool*. Throughput cannot keep rising at 13 %/week;
that is the whole argument for a negative `R_INF_MU`, and the value is shrunk hard (−0.035, not
−0.106) because one week of positivity is noisy and because the 28-on-28 (−0.016) and 8-week
(−0.022) reads are much milder.

**Death composition** (19–24 October): **144** community deaths confirmed by post-mortem swab vs
**96** in-treatment-centre deaths — community share **60.0 %** (0.611 last week). The
post-mortem-confirmed deaths are **35.0 %** of the window's new confirmed cases, up sharply from
**27.8 %**. That one number explains most of the jump in the reported death-to-case ratio: for
more than a third of confirmed cases the death now *is* the detection event, and each such event
adds one case **and** one death to the same day.

### 2.3 Surveillance quality (feeds §3.4 and §3.5)

* **Contact follow-up improved markedly**: 79.7 % (20 Oct) → 84.8 % → 89.1 % → 88.4 % →
  **87.1 % on 24 Oct** (32 697 of 37 552), against 76.9 % a week earlier and a 95 % threshold.
  Worst province North Kivu 82.4 %; zones with **no** contact seen on 24 Oct: Kayna (0 of 330),
  Manguredjipa (0 of 71); Komanda 67.1 %, Nia-Nia 70.0 %, Beni 71.4 %, Wamba 74.6 %.
* **Alert cascade**: 21 Oct 481 validated suspects / 469 investigated (97.5 %) / **255
  transferred (54.4 %)**; 22 Oct 451/410 (90.9 %)/261 (63.7 %); 23 Oct 549/449 (**81.8 %**)/236
  (52.6 %) with **100 suspects uninvestigated, 85 of them in North Kivu**; 24 Oct 424/375
  (88.4 %)/237 (**63.2 %**), 49 uninvestigated. Transfer is up on last week's 49.6 %;
  investigation is down from 98.7 %. North Kivu left **626 of 2 074 alerts unverified** on 23 Oct.
* **Safe burials / post-mortem swabbing**: Ituri 24 Oct 56 of 78 alerts performed (71.8 %), 56
  bodies swabbed, **22 (28.2 %) not performed**, resistance at Bambu, Mangala, Fataki, Mandima.
  North Kivu 24 Oct 53 of 61 performed and 61 bodies swabbed, but **50 burials carried over for
  want of the families' agreement**.
* **Whole provinces missing from the daily tables**: Bas-Uélé and Tshopo transmitted **no alert
  data at all** for 24 Oct; Haut-Uélé's case-management data did not reach the national report;
  North Kivu transmitted no vaccination data 21–24 Oct; Nord-Ubangi must ship samples to
  Gbadolite (12 in transit on 24 Oct).
* **Access and refusal**: Butuhe point of control closed four weeks (fatal incident 26 Sep);
  Avakubi still non-functional; screening refusals **30 %** at Pluto (Mongbwalu, 23 Oct) and
  **39 %** at Nzebi (24 Oct); the Bole Bole transit centre (Haut-Uélé) suspended after an
  incident; Nord-Ubangi's second confirmed case **absconded from isolation** at Wapinda and a
  Yakoma family refuses isolation.
* **Capacity**: North Kivu held **147 of 495 patients (29.7 %) outside treatment/transit
  centres**, suspect beds 97.9 % saturated, ambulance capacity 50 %.
* **Could not assess**: no seroprevalence survey, no capture-recapture study, no excess-mortality
  estimate, no published reconstruction of the true BDBV curve, and **no published reporting
  triangle** (onset-to-report) for this outbreak. The §3.4 distributions are wide by design and
  the §3.5 delay parameters are inferred from the published cascade, not fitted to a triangle.

### 2.4 Interventions inside the forecast window — assessed, and found too small to bend the curve

*Pharmaceutical.* Ervebo is still **compassionate vaccination of frontline providers**, not ring
vaccination of contacts, and it is an EBOV vaccine, not a Bundibugyo-matched one. North Kivu:
**600 of a 7 105 Beni sub-target (8.4 %)** by 20 Oct **with the provincial vaccine stock
exhausted (0 doses)** against a provincial target of 36 070, and no vaccination data transmitted
21–24 Oct; Bas-Uélé 1 500 of 13 202 (11.4 %) with stock exhausted since 8 Oct; Haut-Uélé's
frontline vaccination at a standstill with a subsidy deficit in its 7 most affected zones;
~8 497 vaccinated across 15 health zones in five provinces as of 4 Oct. Trials remain small:
PARTNERS **520** participants across five treatment centres, EBO-PEP **307** across two sites
(both as of 19 Oct), the TUMAINI trials launched 23 Oct. None of this reaches a population-level
effect on *national reported counts* by 22 November, so **no pharmaceutical effect is built into
the median path**; the possibility is carried inside the `control_consolidates` branch.

*Non-pharmaceutical.* Genuinely improving in places — contact follow-up 76.9 % → 87.1 %, transfer
of validated suspects 49.6 % → 63.2 %, a new transit centre at Bafwambaya (Nia-Nia) on 22 Oct,
88–100 % household and health-facility decontamination in three provinces on 24 Oct — but
offset by the gaps above. Two opposing effects on *reported* counts: better isolation lowers
transmission while more centres and 13 % more samples raise ascertainment. Treated as roughly
neutral in the median, with the spread carried by the change-point branches and the persistent
ascertainment random walk.

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-10-27_full.csv` (16 rows)

**Structure.** A two-component model (Ituri; extension = everything else) on a **daily** grid,
because the +1 block is 8 days and because the two components have different histories and
different border exposure (§3.3). For each of 250 000 paths:

```
level      I0 ~ 261.2 x lognormal(0, 0.052)/7    E0 ~ 233.6 x lognormal(0, 0.052)/7   [per DAY]
           (each component's own four-window log-linear fit, rescaled so I0+E0 = 494.9/week;
            L0_SD 0.052 = se of the 5-week fitted endpoint, resid sd 0.067 on 5 points)
drift      rI ~ N(+0.005, 0.050)/wk   rE ~ N(+0.047, 0.055)/wk     (clipped at |r| <= 0.16)
           r_w = phi*r_{w-1} + (1-phi)*r_inf + N(0, 0.035),  phi ~ U(0.55, 0.85),  w = 1..5
           r_inf ~ N(-0.035, 0.045)/wk  (clipped at |r| <= 0.10)
daily      ln lambda(d) = ln lambda_0 + G((d-0.5)/7),  G piecewise linear in the weekly drifts
change pt  P = 0.42 of a sustained additive shift starting at week ~ U(0.3, 3.5):
             control_consolidates  40 %   dI = dE = -0.055/wk
             extension_escalation  38 %   dI = +0.010, dE = +0.075/wk
             ituri_rebound         22 %   dI = +0.080, dE = +0.010/wk
ascertain. shared weekly random walk, sd 0.022/wk, inside the latent REPORTED flow;
           plus a death-specific walk, sd 0.022/wk (post-mortem swab coverage)
deaths     lambda_D(d) = rho_0 x exp(rho_drift*(d-0.5)/7 + ascD) x
                         (0.62*lambda_C(d) + 0.38*lambda_C(d-7))
           rho_0 ~ 0.5204 x lognormal(0, 0.055) ;  rho_drift ~ N(-0.004, 0.016)/wk
blocks     new_k = sum of lambda over its 8 / 7 / 7 / 7 days
observation  x lognormal(0, SIG * sqrt(7/block_len)), SIG_C = 0.100, SIG_D = 0.075
           + horizon immaturity sd [0.010, 0.030, 0.050, 0.070]
           deferral: P = 0.12 that a fraction U(0.04, 0.20) of a block's reports lands in the
                     next block (a transfer); the anchor window gets the same draw as a carry-IN
           dump:     P = 0.055 of a harmonisation backlog of U(0.10, 0.55) x the block's count
```

**Why `W_SAME = 0.62` and `RHO0 = 0.5204` are what they are.** Over 19–24 October the community
post-mortem arm ran 144/6 = 24.0 deaths/day (168/week) and the in-centre arm 96/6 = 16.0/day
(112/week). The model reproduces that split: same-day component
`0.62 × 0.5204 × 494.9 = 159.7/week`, lagged component
`0.38 × 0.5204 × ~485 = 95.9/week`, total **255.6/week** against the blended level 257.5. The
in-centre arm is the one that follows the *previous* week's case flow, which is exactly why it is
smoother than the community arm.

**Resulting medians (the written CSV).**

| horizon | date | block | new cases median [lo90, hi90] | new deaths median [lo90, hi90] | cum cases median | cum deaths median |
|---|---|---|---|---|---|---|
| +1 | 2026-11-01 | 8 d | **572** [466, 722] | **295** [242, 360] | 10 536 | 5 136 |
| +2 | 2026-11-08 | 7 d | **503** [392, 664] | **260** [206, 330] | 11 046 | 5 397 |
| +3 | 2026-11-15 | 7 d | **499** [368, 691] | **257** [194, 343] | 11 553 | 5 657 |
| +4 | 2026-11-22 | 7 d | **493** [340, 729] | **253** [178, 362] | 12 056 | 5 913 |

**Trace of the median path** (reproducible by hand; `2026-10-27_all_forecast.py` prints it). With
`phi = 0.70`, `r0 = +0.0247`, `r_inf = −0.035` the median weekly drifts are
`r1..r5 = +0.00677, −0.00576, −0.01453, −0.02067, −0.02497`. Integrating
`lambda_0 = 70.69/day` over the blocks gives latent **567.6 / 496.3 / 490.7 / 481.7**
(70.95, 70.90, 70.10, 68.81 cases/day); the written medians sit a few cases above because the
anchor-window deferral carries in at +1 and the backlog dump adds ~1.8 %/block to the mean.
Deaths follow mechanically through the lagged mixture and `rho_drift`, giving
**295 / 260 / 257 / 253**. In rate terms the forecast is **71.5 cases/day at +1 falling to
70.4/day at +4**, i.e. about **−1.5 % over four weeks** — essentially flat, deliberately, because
the short reads say up and the long reads say down.

**New vs cumulative.** Every path carries `cum_k = anchor + sum_{j<=k} new_j`, so the cumulative
quantiles are read off the same joint distribution and do **not** equal the sum of the `new`
quantiles. At +1 alone the two coincide exactly at every level:
`9 964 + 466 = 10 430` (lo90) … `9 964 + 722 = 10 686` (hi90), and `4 841 + 242 = 5 083` …
`4 841 + 360 = 5 201`. The validator asserts this at all 19 quantile levels and asserts the
cumulative quantiles are ≥ anchor and non-decreasing across horizons.

**How the interval width changes.** The 90 % width of `new cases` is 256 → 272 → 323 → 389 and of
`new deaths` 118 → 124 → 149 → 184. Because +1 covers 8 days and the rest 7, the like-for-like
comparison is per day: cases **32.0 → 38.9 → 46.1 → 55.6**, deaths **14.8 → 17.7 → 21.3 → 26.3**
— monotone on both bases (both are asserted). At +1 nearly all the width is one-block reporting
noise (`0.100 × sqrt(7/8) = 0.094`), level uncertainty (0.052) and, for deaths, the
anchor-ratio uncertainty (0.055). From +2 onward four terms accumulate: the random walk on the
drift (0.035/wk), the spread of `r_inf` (0.045), the ascertainment walks (0.022/wk each), and the
change-point branches, whose ±5.5–8 %/week shifts compound over the remaining weeks. The
immaturity term (0.010 → 0.070) prices the risk that the horizon Sunday itself has no situation
report. The distribution is right-skewed at every horizon (`hi90 − median > median − lo90`)
because backlog dumps add mass on the upside while the deferral mechanism merely returns reports
a block later.

**Backlog / truncation artifacts watched.** (i) The 21 October narrative/cumulative mismatch
(71 vs 61) — handled in §2.2 by deferring to the cumulative series; (ii) the 2026-10-03 missing
sitrep, still a province-attribution gap only; (iii) the 22 July harmonisation (+369 cases in one
reporting day) remains the empirical basis for `P_DUMP = 0.055, U(0.10, 0.55)`; (iv) Ituri's
unallocated-death classification backlog sits **inside** an already-reported total and is neither
underreporting nor late reporting.

### 3.2 Turning points — `forecasts/all/turning_points/2026-10-27_full.csv` (40 rows)

**Current dynamics, both metrics, on the new-count curves (never the cumulative).**

*Cases.* Weekly new confirmed (anchor-aligned) **395 → 477 → 434 → 477 → 509**; 7-on-7 ×1.067,
14-on-14 ×1.082 over two weeks (+3.96 %/week), 28-on-28 ×0.936 over four weeks; 5-week log-linear slope **+5.07 %/week**, 4-week
**+2.89 %**, 8-week **−2.24 %**. Doubling time on the 7-on-7 read **74 days**; halving time on the
28-on-28 read **295 days** — i.e. slow drift either way, no decisive doubling or halving. **Rt
proxy at the model's anchor rate 1.055.**

*Deaths.* Weekly new confirmed **202 → 213 → 222 → 225 → 280**; 7-on-7 ×1.244, 14-on-14 ×1.077
per week, 28-on-28 ×0.949; 5-week slope **+7.08 %/week**, 4-week **+8.34 %**, 8-week **−1.19 %**.
The death curve is structurally *smoother* than the case curve over long windows — 60 % of
confirmed deaths are post-mortem-swab confirmations moving with the **same** day's case flow and
40 % are in-centre deaths following the flow about a week earlier (the model's `W_SAME = 0.62`
mixture) — but it is *noisier* week to week than the 2026-10-20 run assumed, because the
post-mortem share of cases itself moves (27.8 % → 35.0 % in one week). Each metric's regime is
read off its own series.

**Derivation from the Numbers distribution.** Nothing is set by hand. For every one of the same
250 000 paths, the geometric-mean weekly net log change at the **endpoint** of +k is taken on
that metric's own latent **reported** flow,

```
lg = ln( flow_k / flow_0 ) / (days_from_anchor_k / 7)
```

with `flow` = `7 x lambda_C(d_k)` for cases and `7 x lambda_D(d_k)` for deaths — both of which
include the persistent ascertainment random walks, so a *sustained* reporting shift can move the
regime while a single noisy day cannot. The reference `C` is that path's **own** current regime:
`r0` for cases, and `ln(lambda_D(0)/lambda_D(-7))` for deaths (which equals `r0 + rho_drift` up
to the mixture). Classification with `TP_DELTA = 0.045` (±4.5 %/week, about ±18 % over four
weeks):

```
continued_trend : |lg - C| <= TP_DELTA                   (the current regime persists)
plateau         : otherwise and |lg| <= TP_DELTA         (net near-zero, but a change of regime)
peak_decline    : otherwise and lg < C                   (decisive net downward turn)
reacceleration  : otherwise and lg > C                   (decisive net upward turn)
```

`continued_trend` takes precedence over `plateau` inside ±`TP_DELTA` of `C`, because with
`C ≈ +0.025/week` a net-zero endpoint is close to the same event as the current regime
persisting; calling it a "substantial change" would be wrong. Path weights are summed; an
up-then-down path is classified by its **endpoint**, as the spec requires; the median is never
classified on its own.

**Written probabilities.**

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.69 | **0.31** | 0.17 | 0.09 | 0.05 |
| cases | +2 | 0.65 | **0.35** | 0.20 | 0.11 | 0.04 |
| cases | +3 | 0.60 | **0.40** | 0.22 | 0.14 | 0.04 |
| cases | +4 | 0.56 | **0.44** | 0.23 | 0.17 | 0.04 |
| deaths | +1 | 0.81 | **0.19** | 0.11 | 0.05 | 0.03 |
| deaths | +2 | 0.74 | **0.26** | 0.15 | 0.08 | 0.03 |
| deaths | +3 | 0.66 | **0.34** | 0.19 | 0.12 | 0.03 |
| deaths | +4 | 0.60 | **0.40** | 0.21 | 0.15 | 0.04 |

Reading: the most likely single outcome at every horizon is that **the current mildly-growing
regime persists** — but that probability erodes faster than last week (cases 0.69 → 0.56 against
0.69 → 0.59), because `C` is now clearly positive while `r_inf` is clearly negative, so the two
references have pulled apart and more paths end up outside the `continued_trend` band. The
substantial-change mass is weighted roughly **4:1 toward the downside** (`peak_decline` plus the
part of `plateau` reached from above), because `r_inf = −0.035` and `control_consolidates` is the
largest branch. Deaths show less change probability at short horizons purely because the 62/38
lagged mixture damps one week of case movement to `0.62 × (r_1 − r_0)`; by +4 the two metrics
converge (0.44 vs 0.40). The probabilities are point-in-time and need not be monotone —
`reacceleration` for cases runs 0.05, 0.04, 0.04, 0.04 because at +1 a single week of persistent
ascertainment gain can clear the +4.5 % bar, whereas at +2..+4 the multi-week average damps it.
`continued_trend + any_substantial_change = 1` and
`any_substantial_change = plateau + peak_decline + reacceleration` hold exactly after rounding,
by construction and by assertion.

### 3.3 Spillover — `forecasts/all/spread/2026-10-27_full.csv` (80 rows)

**The calibration, and why it moved up.** Two strands of evidence now point in opposite
directions, so the anchor hazard is an explicit, weighted mixture of two posteriors.

*(A) The zero-count record, which still argues for a low hazard.* There have been **zero
confirmed BDBV cases in any of DRC's nine land neighbours** since Uganda's last case with onset
2026-06-21; Uganda's outbreak was declared over on 27 August (20 confirmed, 2 deaths, 15 imported
+ 5 local). That is **18.0 complete weeks** (2026-06-22 … 2026-10-24), whose exposure-weighted
length — weekly DRC confirmed cases summed and divided by the anchor week — is **16.71
anchor-equivalent weeks**. A lognormal prior on the all-neighbour weekly hazard with median 0.10
and 90 % CI [0.02, 0.40] (which brackets WHO's "high" risk for bordering countries) updated by
the Poisson-zero likelihood `exp(−16.71 λ)` gives

```
posterior mean  lambda_A = 0.0601 / week
```

*(B) The export channel is demonstrably live, which argues for a higher hazard.* Inside four
weeks, **two BDBV-infectious travellers are documented to have been physically present in
Uganda**, a land neighbour:

* the **Kenya index case** — a Kenyan resident of DRC, symptomatic from about 20 September, who
  travelled Buta → Kisangani → Beni (1 Oct) → **overland to Kampala on 2 Oct** → Entebbe–Nairobi
  on 3 Oct, confirmed and died on 5 Oct. Kenya's cluster has since grown to **nine confirmed
  cases, one death**: eight secondary cases, all epidemiologically linked and already quarantined
  (four family members, four hospital staff). Of 135 contacts listed, **eight passengers
  travelled outside Kenya**.
* the **Nigeria case** — a woman who **travelled from Uganda to Nigeria on 3 October**, onset
  7 October, sought care 11 October, confirmed 20 October, with 44 close contacts listed. WHO
  notes the long onset-to-confirmation interval raises concern about undetected exposures.

Each was detected only *after* leaving the neighbour, so neither counts as an imported case
reported *in* Uganda — which is precisely the event this deliverable prices. But they bound the
rate at which infectious people are in a land neighbour. Taking **0.50 documented infectious
presences per week** in Uganda, a probability of **0.25** that such a presence yields a case
confirmed *in* that neighbour (low, because a transit traveller leaves before becoming
confirmable; a resident or care-seeking crosser would be far higher), and a **×1.10** uplift for
the other eight neighbours:

```
lambda_B = 0.50 x 0.25 x 1.10 = 0.1375 / week
LAM_ANY_TARGET = 0.60 x 0.0601 + 0.40 x 0.1375 = 0.0910 / week
```

The 60/40 weight is the judgement call: the zero-count record is longer and more direct evidence
about the exact event being priced, but it is no longer the only relevant record. Against
`LAM_ANY_TARGET = 0.0910`, `P(>=1 neighbour importation within 4 weeks) = 1 − exp(−4 × 0.0910)
= 0.306` before the frailty; the simulation returns **0.298**, the small gap being the shared
lognormal frailty pulling `ANY` below its independence value.

Three further, independent reasons the level should be higher than last week, all in-repo and all
dated inside the window: WHO external sitrep 23 reports **+10.4 % confirmed cases and +7.5 %
confirmed deaths** over 21-day windows and calls the event "increasingly challenging" with a
"widening international dimension"; **North Kivu** — whose Beni–Mutwanga–Kasindi/Mpondwe corridor
is the busiest Ugandan crossing — has grown from 116 to ~202 cases/week; and on **22 October the
body of a one-year-old, confirmed positive, was intercepted at the Foner Kasindi point of control
in a public transport vehicle coming from Mutwanga and heading for the Ugandan crossing**.

**Allocation across neighbours.** An exposure index `E_i = (Σ_p w_{i,p} · n_p) × m_i`, where
`n_p` is the province's four-week average weekly confirmed cases **plus an undetected-incidence
floor of 3.0 cases/week for every affected province** (a province reporting 0–2 cases/week still
has chains its surveillance does not see), `w` the corridor weight and `m_i` a
detection-and-connectivity multiplier. Effective province flows: **Ituri 258.4, North Kivu 190.4,
Haut-Uélé 29.1, Tshopo 11.8, Bas-Uélé 3.8, the Ubangis 3.8** cases/week.

| neighbour | corridor weights | m | E | share ∝ E^0.75 | λ/week | Ituri share s |
|---|---|---|---|---|---|---|
| Uganda | Ituri .62, N.Kivu .80, H-Uélé .25, Tshopo .05 | 1.00 | 320.3 | 0.608 | **0.0554** | 0.50 |
| South Sudan | Ituri .25, H-Uélé .65, B-Uélé .35, Tshopo .02 | 0.85 | 72.3 | 0.199 | 0.0181 | 0.76 |
| Rwanda | N.Kivu .10, Ituri .03 | 0.75 | 20.1 | 0.076 | 0.0069 | 0.29 |
| Central African Rep. | Ubangis .85, B-Uélé .60, H-Uélé .10, Tshopo .03 | 0.95 | 8.3 | 0.039 | 0.0036 | 0.00 |
| Burundi | N.Kivu .05 | 0.70 | 6.7 | 0.033 | 0.0030 | 0.00 |
| Rep. of the Congo | Ubangis .45, Tshopo .10 | 0.85 | 2.4 | 0.016 | 0.0014 | 0.00 |
| Tanzania | N.Kivu .02 | 0.60 | 2.3 | 0.015 | 0.0014 | 0.00 |
| Zambia | N.Kivu .010 | 0.55 | 1.0 | 0.008 | 0.0008 | 0.00 |
| Angola | Ituri .002, N.Kivu .002 | 0.55 | 0.5 | 0.005 | 0.0004 | 0.58 |

`EXPO_POW = 0.75` deliberately **flattens** the allocation — a raw proportional split would put
~72 % of the risk on Uganda, and the corridor weights are the least evidenced part of this model.

*Justification of the weights, this week.* **Uganda's** Ituri and North Kivu weights are raised
(0.60 → 0.62, 0.75 → 0.80) on four dated in-repo facts: the Kasindi body interception (22 Oct);
Mahagi's first confirmed case since July (21 Oct) on the Lake Albert / Uganda border; Aru and
Tchomia active through 24 Oct; and both October exports having transited Uganda. Against that,
18 weeks of zero and a formally closed Ugandan outbreak with heightened vigilance — which is why
Uganda's four-week imported probability is 0.197, not the ~0.30 a raw share would give.
**South Sudan** keeps second place for the Aru–Aba and Haut-Uélé (Dungu/Faradje/Watsa) corridors,
in line with the published study's *ranking* but far below its level; Haut-Uélé is roughly flat
(WHO: 82 → 81 cases over the two 21-day windows, deaths 35 → 38). **CAR** is held up by the
undetected floor and by Nord-Ubangi's Wapinda zone, which borders Bas-Uélé and where the second
confirmed case has **absconded from isolation**; its small raw counts would otherwise make it
near-zero. **Rwanda** has excellent detection and no active health zone within ~250 km of its
border (Goma's single case ended 25 May), so its North Kivu weight stays 0.10. **Burundi** sits
behind South Kivu, whose provincial episode is closed. **Tanzania, Zambia, Angola** have no
affected province on their side of the border.

**Link to the DRC trajectory (§3.1 / §3.2).** Each neighbour's *daily* hazard is scaled by
`[s_i · (lambda_I(d)/lambda_I(0)) + (1−s_i) · (lambda_E(d)/lambda_E(0))]^0.90`, taken from the
**same 250 000 paths**, with `s_i` the Ituri share of that neighbour's exposure. So a path on
which the extension escalates raises CAR, RoC, Burundi and Tanzania more than Uganda (their
`s_i` = 0), and an Ituri rebound raises **South Sudan** most (`s_i` = 0.76). Because the Numbers
medians are near flat, this multiplier is ≈1 at the median and matters in the tails — which is
the honest answer: this month the DRC trajectory is not what separates these neighbours;
corridor geography, the 18-week zero record and the newly demonstrated export channel are.

**Local transmission.** Modelled as a delayed thinning of the importation hazard: only hazard
that has matured **`LOCAL_LAG_D = 11` days** (incubation + onset + confirmation; Uganda May 2026:
index admitted 11 May, first secondary cases confirmed in the 48 h to 29 May) can produce a
confirmed local case, and it does so with probability `q_i`. **`q_i` is raised this week** —
Uganda 0.36 → **0.45**, South Sudan and CAR 0.45 → **0.55**, RoC and Burundi 0.35 → **0.45**,
Tanzania 0.30 → **0.40**, Zambia and Angola 0.25 → **0.35**, Rwanda 0.18 → **0.25** — because
Kenya's single importation produced **eight** confirmed secondary cases (four family, four
hospital staff), all infected before the index case was recognised, and Nigeria's case was
confirmed thirteen days after onset with 44 contacts. Even a well-prepared country that detects
an import commonly confirms at least one case infected before recognition. Because `d_1 = 8 < 11`
days, `local_transmission` is **0.000 at +1 for every neighbour** — a confirmed secondary case
within eight days of an importation that has not yet happened is not credible — and `HL <= H` is
asserted on every path, so `local <= imported` holds by construction.

**`ANY_NEIGHBOUR` dependence assumption.** Not independence. The nine hazards share a
multiplicative lognormal frailty `M` (log sd 0.55, the posterior spread on the overall hazard)
plus an independent per-neighbour factor (log sd 0.30), and `ANY = E[1 − exp(−Σ_i Λ_i)]` over the
draws. Justification: the nine hazards are driven by one DRC epidemic, one regional mobility
field and one shared set of control measures, so they move together; the frailty pushes `ANY`
**below** the independence value and toward `max_i p_i`. The bound
`max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` holds at every horizon — at +4, `0.197 ≤ 0.298 ≤ 0.342` for
imported and `0.062 ≤ 0.100 ≤ 0.105` for local. (Because the individual probabilities are
published to 3 dp, rounding nine of them down can push the written sum below an exactly computed
`ANY`; the script therefore rounds first and re-imposes the bound on the **written** values,
adjusting only the `ANY` row and by at most one unit in the last place.)

**Written probabilities (cumulative, non-decreasing).**

| neighbour | imported +1 | +2 | +3 | **+4** | local +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| Uganda | 0.061 | 0.110 | 0.155 | **0.197** | 0.000 | 0.014 | 0.038 | **0.062** |
| South Sudan | 0.020 | 0.038 | 0.055 | **0.071** | 0.000 | 0.006 | 0.015 | **0.025** |
| Rwanda | 0.008 | 0.015 | 0.022 | **0.029** | 0.000 | 0.001 | 0.003 | **0.005** |
| Central African Republic | 0.004 | 0.008 | 0.011 | **0.015** | 0.000 | 0.001 | 0.003 | **0.005** |
| Burundi | 0.003 | 0.007 | 0.010 | **0.013** | 0.000 | 0.001 | 0.002 | **0.004** |
| Republic of the Congo | 0.002 | 0.003 | 0.005 | **0.006** | 0.000 | 0.000 | 0.001 | **0.002** |
| Tanzania | 0.002 | 0.003 | 0.004 | **0.006** | 0.000 | 0.000 | 0.001 | **0.001** |
| Zambia | 0.001 | 0.002 | 0.002 | **0.003** | 0.000 | 0.000 | 0.000 | **0.001** |
| Angola | 0.000 | 0.001 | 0.001 | **0.002** | 0.000 | 0.000 | 0.000 | **0.000** |
| **ANY_NEIGHBOUR** | **0.097** | **0.172** | **0.239** | **0.298** | **0.000** | **0.023** | **0.063** | **0.100** |

**Drivers I could not assess.** Whether the **Nigeria case was infected in DRC or in Uganda** —
WHO says the itinerary is still being established, and this is the single largest unresolved
driver, because infection in Uganda would imply undetected Ugandan transmission; informal
crossing volumes (the monitored-crossing counts, 313 576 travellers on 24 Oct, cover formal
points only); each neighbour's current testing capacity and time-to-confirmation for a suspected
viral haemorrhagic fever case; whether any neighbour currently has a suspect under investigation;
whether the **eight extra-Kenyan passenger contacts** have all been traced; and the practical
effect of the Bangui and Kampala cross-border ministerial commitments. These are why the frailty
spread is kept as wide as 0.55 rather than narrowed to the Poisson-zero posterior alone.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-10-27_full.csv` (6 rows)

**One reporting-rate distribution per metric, triangulated, then three monotone transforms.**
The anchor for the triangulation is the arithmetic linking the two metrics:
`CFR_observed = CFR_true × rho_D / rho_C`, where `rho` is "ever reported as confirmed ÷ true".
The observed confirmed-case CFR is pinned by the series: cumulative **0.4858**, 28-day
deaths ÷ 28-day cases **0.4955**, and with a 7-day case lag **0.5272**. The model uses
**0.498** with a 3.0 % coefficient of variation — between the cumulative and the 28-day read,
and deliberately below the lagged read, which is inflated by this particular week.

Priors, both logit-normal:

* `CFR_true` (share of **all** true infections that die): median **0.405**, σ 0.255 → 90 % CI
  ≈ [0.30, 0.52]. Published BDBV case-fatality for confirmed cases sits in the 0.25–0.40 band;
  this outbreak's confirmed CFR is 0.486 cumulative with late presentation, ~63 % of validated
  suspects transferred to a centre, and 60 % of confirmed deaths found in the community — so a
  true CFR toward the top of the historical band is appropriate, but it must be **below** the
  observed confirmed CFR, because unreported infections are biased toward survivors.
* `rho_D` (deaths ever confirmed ÷ true deaths): median **0.645**, σ 0.470 → 90 % CI ≈
  [0.46, 0.80]. Nudged down from last week's 0.652: post-mortem swabbing is extensive and finding
  most deaths (60 % of confirmed deaths are community post-mortem confirmations, and Ituri
  notified 213 community deaths on 24 Oct alone), but **28.2 % of Ituri's safe-burial alerts went
  unperformed** on 24 Oct with resistance at four zones, **50 North Kivu burials were carried
  over** for want of family consent, Bas-Uélé and Tshopo transmitted **no alert data at all** for
  24 Oct, and two health zones saw **no contact at all**.
* `rho_C` is then **derived**: `rho_C = rho_D × CFR_true / CFR_obs`, clipped to (0.02, 1].
  Median `0.645 × 0.405 / 0.498 = 0.525`; the simulated median is **0.516** (the clip and the
  logit-normal skew pull it a little lower).

Cross-checks that were *not* used to fit but must be consistent with `rho_C ≈ 0.52`: national
positivity 13.78 % on 510 samples/day; only **63.2 %** of validated suspects transferred to a
transit or treatment centre on 24 Oct and **88.4 %** investigated, with 49 left uninvestigated;
contact follow-up 87.1 % nationally but 0 % in two zones; ECDC's published judgement that the DRC
outbreak "is likely larger than reported, given gaps in epidemiological information and limited
contact follow-up". All point to roughly half of true cases being confirmed.

**Written values.**

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.338 | **0.516** | 0.722 |
| cases | underreporting_rate | 0.278 | **0.484** | 0.662 |
| cases | underreporting_factor | 1.39 | **1.94** | 2.96 |
| deaths | reporting_rate | 0.456 | **0.645** | 0.798 |
| deaths | underreporting_rate | 0.202 | **0.355** | 0.544 |
| deaths | underreporting_factor | 1.25 | **1.55** | 2.19 |

The three quantities are monotone transforms of the one distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`, so
medians map to medians (`1 − 0.516 = 0.484`, `1/0.516 = 1.94`) and the bounds swap sides
(`underreporting_rate` lo90 `= 1 − reporting_rate` hi90 `= 1 − 0.722 = 0.278`;
`underreporting_factor` lo90 `= 1/0.722 = 1.39`). The validator checks all 19 levels for both
metrics. Against 2026-10-20 (cases 0.540, deaths 0.652) **case ascertainment is judged to have
fallen slightly** — which is exactly what the identity demands when the observed CFR rises while
death ascertainment does not: more of the detection is now happening *at death*, and the
post-mortem share of confirmed cases rising 27.8 % → 35.0 % is the direct evidence for it.

**Reports still pending are deliberately excluded here** — they are §3.5.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-10-27_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-10-25` (i.e. 2026-10-19 … 2026-10-25), restricted to those that will
**eventually** be reported as confirmed. Never-reported cases and deaths are §3.4.

**Delay model**, computed exactly per scenario from the mixture CDF (no member-level sampling),
following the right-truncation construction in the cited methods literature:

```
cases   35.0 % of the cohort  ~ Gamma(mean 10.5 d, sd 4.5)   onset -> death -> post-mortem swab
                                 (= 144 post-mortem-confirmed deaths / 412 cases, 19-24 Oct)
        65.0 %                ~ Gamma(mean  4.2 d, sd 3.0)   onset -> alert -> investigation ->
                                 transfer -> laboratory -> sitrep
deaths  60.0 % (community)    ~ Gamma(mean  2.9 d, sd 2.6)   death -> swab -> result -> sitrep
        40.0 % (in-centre)    ~ Gamma(mean  0.6 d, sd 0.8)
both    8 % administrative arm ~ Gamma(mean 14 d, sd 9)      whole-province reporting gaps:
          Bas-Uele and Tshopo transmitted NO alert data for 24 Oct; Haut-Uele's case-management
          data did not arrive; North Kivu sent no vaccination data 21-24 Oct; Nord-Ubangi ships
          samples to Gbadolite
scenario spread   mean delay x lognormal(0, 0.33) for cases / 0.35 for deaths, and with
                  probability 0.19 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven days of the cohort; a case with onset on day d has 6-d days of
          reporting time before 2026-10-25
```

The administrative arm is raised 0.07 → **0.08** because two whole provinces dropped out of the
national alert table on the anchor day.

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every one
of the 120 000 scenarios** (asserted in the script). Quantiles are then taken per quantity, so
the identities hold only approximately for the medians — for cases
`0.480 + 0.204 + 0.056 + 0.013 + 0.006 = 0.759` against a median `unreported_this_week` of
**0.761**; for deaths `0.335 + 0.044 + 0.016 + 0.007 + 0.006 = 0.408` against **0.408**. At every
quantile level `still_unreported` is non-increasing in k and ≤ `unreported_this_week`, which the
validator checks at all 19 levels.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.761** | 0.480 | 0.204 | 0.056 | 0.013 | 0.280 | 0.075 | 0.019 | **0.006** |
| deaths | **0.408** | 0.335 | 0.044 | 0.016 | 0.007 | 0.073 | 0.029 | 0.013 | **0.006** |

Reading: of the cases with onset 19–25 October that will ever be confirmed, only about **24 %**
had been reported by 25 October; roughly half arrive in the week to 1 November and another 20 %
in the week to 8 November, leaving **0.6 % still to arrive after four weeks**. Cases are more
truncated than last week (0.736 → 0.761) for two reasons, both documented: the post-mortem arm
grew from 27.8 % to 35.0 % of the cohort, and `current_week_ending` now sits one day past the
anchor so the cohort's last day has had no reporting time at all. The death cohort is far less
truncated (41 % pending at the week's end, 7 % after one more week) because an in-centre death is
reported almost immediately and a community death waits only for its swab result.

*Signals I could not assess:* INSP publishes no onset-date or date-of-death distribution, so the
delay parameters are inferred from the structure of the cascade (alert → validation →
investigation → transfer → laboratory → sitrep, whose daily completion rates *are* published)
rather than fitted to an observed reporting triangle; there is no published revision history of
the cumulative series from which to measure backfill directly; and the 21 October narrative /
cumulative mismatch is a reporting-day inconsistency rather than cohort delay, so it informs
`P_DEFER` in §3.1 and the administrative arm here, but cannot be used to estimate the main delay
distribution.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** Identical object: the same 250 000 paths, the same latent daily
intensities, the same `r0`. The regime probabilities are path weights, not a classification of
the median. Consistency check: the median case path moves from 70.95 to 68.81 cases/day over the
four block midpoints, about **−1.0 %/week** — comfortably inside ±`TP_DELTA` of its own `r0`, so the
modal regime must be `continued_trend`, and it is (0.56–0.69). And `peak_decline` for cases
(0.09 → 0.17) is roughly the mass below `lo50` at +4 translated into a *sustained-rate*
statement: `lo50 = 423` at +4 is −14.5 % on the anchor-week level of 494.9, i.e. −3.8 %/week, just inside
the −4.5 % threshold — so `peak_decline` at +4 should sit a little under 0.25 once the share of that
mass arising from one-off reporting noise rather than a rate change is removed. 0.17 is
consistent.

**Numbers ↔ underreporting.** The Numbers forecast **reported** confirmed counts. Ascertainment
enters them only as *change* over the window, through the persistent reporting-intensity random
walk `ASC_SIG = 0.022/week` (and `ASC_D_SIG = 0.022` on deaths). **The forecast assumes broadly
stable ascertainment**: the median reporting rates of 0.516 (cases) and 0.645 (deaths) are taken
to apply at the anchor and at every horizon, with no drift in the median. That is a judgement,
and it is the main way these two deliverables could be wrong together — the testing frame has in
fact grown 8 %, then 13.5 % per week for two weeks, and if that continued the reported counts
would come in above the medians while the true reporting rate improved. The random walk puts a
90 % band of roughly ±7 % on the four-week ascertainment change, which is the honest size of
that risk. The reported death-to-case relationship is kept consistent with the *different*
ascertainment of the two metrics: `RHO0 = 0.5204` is a **reported** ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.498 × 0.516 / 0.645 = 0.398` — inside the §3.4 prior
(median 0.405) by construction, because `rho_C` was derived from that identity. So the Numbers'
implied true CFR and the underreporting nowcast's are the same number.

**Late reporting ↔ underreporting.** The two partition the missing reports: §3.4 is the share
that never arrives, §3.5 the delay among those that do. Implied share of the cohort's **true**
cases and deaths reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | **+4** | §3.4 reporting_rate |
|---|---|---|---|---|---|
| cases | 0.372 | 0.478 | 0.506 | **0.513** | 0.516 |
| deaths | 0.598 | 0.626 | 0.637 | **0.641** | 0.645 |

Both converge from below on their §3.4 reporting rates and never exceed them, as they must. The
+4 shortfalls (0.003 and 0.004) are the recoverable reports still outstanding after four weeks.
The cases curve starts far lower (0.372 at +1) than the deaths curve (0.598) — the correct
signature of a cohort in which the death increasingly *is* the detection event, and the reason
the two curves have diverged slightly further than last week.

**Late reporting ↔ numbers.** Backfill arriving inside the +1…+4 windows is part of the reported
counts in §3.1, and the two are kept consistent by a steady-state argument: with a near-flat
epidemic and a stable delay distribution, the backfill flowing *into* each forecast block from
earlier onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor:
`494.9 / 0.516 ≈ 959` true onsets/week, and that cohort's eventually-confirmed part is
`959 × 0.516 = 495`. This is why §3.1 does **not** add a backfill ramp on top of the latent flow.
Two deviations from steady state are modelled explicitly and only there: `P_DEFER = 0.12` (a
block's reports slipping forward — a transfer, leaving the cumulative coherent) and
`P_DUMP = 0.055` (a harmonisation backlog, which genuinely adds). Reading the recent series in
this light: the 2026-10-10 week's dip to 434 was followed by 477 and 509, and the three weeks
together sit on the blended level — so that dip is treated as reporting, not epidemiology, which
is why the blended level (494.9) is above the four-week mean (474.3). The *death* jump to 280 is
treated differently: it is not one noisy day but six consecutive days at 30–46 deaths against a
previous-week average of 31.6, with an independently measured rise in the post-mortem share of
cases behind it, so roughly 60 % of it is carried into the forecast level (`RHO0` 0.472 → 0.520)
and the rest is left as regression to the mean inside a widened interval.

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's daily
hazard is scaled by the simulated Ituri and extension trajectories with its own Ituri share, so
the DRC trajectory in §3.1 and the regimes in §3.2 propagate directly: on `extension_escalation`
paths (North Kivu, Haut-Uélé, the Ubangis) the CAR, RoC, Burundi and Tanzania hazards rise and
Uganda's rises about half as much; on `ituri_rebound` paths South Sudan rises most. Because the
Numbers medians are near flat, those multipliers are ≈1 at the median. Consistency of the hotspot
read with §2.2: the three largest exposure terms (Ituri 258.4, North Kivu 190.4, Haut-Uélé 29.1
effective cases/week) are exactly the three provinces INSP reports with daily confirmations
throughout 19–24 October, and the province whose relative weight rose this week — North Kivu,
up 173 → 202 cases/week and 35.6 % → 41.9 % of the national total (the extension as a whole
220 → 231, 45 % → 48 %) — is the one that drives Uganda's Beni–Kasindi corridor and, through
Nord-Ubangi, CAR's.

---

## 5. Self-check

`2026-10-27_validate.py` re-reads the five written CSVs and asserts, in **2 437 checks**:

* every header matches the specification exactly, character for character;
* row counts **16 / 40 / 80 / 6 / 18**;
* the anchor in the CSVs equals the latest value in `DRC_numerical_data_daily.csv`
  (9 964 / 4 841 on 2026-10-24); every horizon is a Sunday; `days_from_anchor` equals the actual
  day difference; `current_week_ending` is the latest Sunday on or before `forecast_date`;
* `forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date` are **identical across all
  three horizon-bearing CSVs** and equal `{2026-10-27, 2026-10-24, (8,15,22,29),
  (11-01, 11-08, 11-15, 11-22)}`; `current_week_ending = 2026-10-25` throughout §3.5;
* interval ordering `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` in every quantile row of
  Numbers, Underreporting and Late reporting;
* **Numbers**: non-negative integers; cumulative ≥ anchor and non-decreasing across horizons at
  every quantile; `+1` cumulative `=` anchor `+` `+1` new at all 19 levels for both metrics; the
  90 % width of `new` strictly widens with horizon, both raw and **per day** (the like-for-like
  comparison given the 8-day +1 block);
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` for all 8 metric × horizon
  cells; probabilities in [0,1] written to exactly 2 dp;
* **Spillover**: 3 dp; non-decreasing in the horizon for all 10 rows × 2 events;
  `local_transmission ≤ imported_case` in all 80 cells; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all 4 horizons for both events;
* **Underreporting**: `underreporting_rate[i] = 1 − reporting_rate[18−i]` and
  `underreporting_factor[i] = 1/reporting_rate[18−i]` at all 19 levels for both metrics, within
  the published rounding; `reporting_rate ∈ (0,1]`;
* **Late reporting**: fractions in [0,1]; `still_unreported` non-increasing in k and
  ≤ `unreported_this_week` at every quantile level; the median identity within 0.02;
* **Cross-deliverable**: the implied share of the cohort's true cases/deaths reported by `+k` is
  increasing in k, never exceeds the §3.4 reporting rate, and closes to within 0.02 of it by +4;
  the implied `CFR_true` lies inside the BDBV plausibility band.

The model script additionally asserts, during the run, the `+1` cumulative identity, that
`HL ≤ H` for every neighbour and every path (so `local ≤ imported` before rounding), that the
block lengths are 8/7/7/7, and that the late-reporting identities hold exactly on every one of
the 120 000 scenarios.

Every current-outbreak figure in this file traces to `data/processed/DRC_numerical_data_daily.csv`
or to the in-repo summary JSONs with the INSP situation-report numbers named; every web input is
cited in §1.2 with its URL and date and is used only for method, parameters or external checking.
