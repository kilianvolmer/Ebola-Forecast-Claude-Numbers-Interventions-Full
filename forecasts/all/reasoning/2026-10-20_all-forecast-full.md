# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-10-20** (Tuesday) · **information cutoff 2026-10-20T00:00Z** ·
**`anchor_date` = 2026-10-18** · **anchor 9 552 confirmed cases / 4 602 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-10-20_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-10-20_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-10-20_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-10-20_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-10-20_full.csv` | 18 |

Code, all under `forecasts/all/scripts/`:

* `2026-10-20_diagnostics.py` — evidence extraction, six data reconciliations; **writes nothing**.
* `2026-10-20_all_forecast.py` — the model (numpy seed `20261020`, 300 000 latent paths,
  120 000 delay scenarios); writes the five CSVs.
* `2026-10-20_validate.py` — self-check; **809 assertions, all pass**.

Run with `/usr/bin/python3.13` (the only interpreter in this image with numpy, 2.5.3).

> **Headline: the plateau held for a fifth week and is now the central forecast, not a pause in
> a decline.** Reported confirmed cases per week ran **475 → 383 → 487 → 463 → 486**; deaths
> **222 → 192 → 224 → 233 → 221**. Every split-invariant read agrees the series is flat:
> 7-on-7 **+0.69 %/day**, 14-on-14 **+0.62 %/day**, 28-on-28 **−0.60 %/day**, five-week
> log-linear slope **+2.36 %/week**. The composition has shifted — Ituri 266 cases (share
> 54.7 %), the extension 220, with North Kivu posting the largest single provincial day of the
> outbreak (48 of 97 on 18 October) and **Nord-Ubangi becoming the eighth affected province on
> 16 October**. The laboratory table says the same thing through a widening lens: throughput
> **416.6 → 449.6 samples/day (+7.9 %)** with positivity **15.88 % → 15.41 % (−3.0 % relative)**.
> So: medians essentially flat at **~485 → ~471 new cases/week** and **~226 → ~216 new
> deaths/week**, with a slow downward tilt; the big revision this week is to **spillover**,
> which previous runs have been pricing far too high against a 17-week record of zero
> neighbour importations.

---

## 0. What changed since the 2026-10-13 run, and the score

The previous run (`forecasts/all/.../2026-10-13_full.csv`, anchor 2026-10-10, 8 978 / 4 336) had
one horizon, **+1 = 2026-10-18**, which is now observed.

| metric | forecast +1 (8 d) median | 90 % interval | **observed** | percentile reached |
|---|---|---|---|---|
| new cases | 489 | 313 – 727 | **574** | ≈ 73rd |
| new deaths | 239 | 145 – 372 | **266** | ≈ 65th |
| cumulative cases | 9 467 | 9 291 – 9 705 | **9 552** | ≈ 73rd |
| cumulative deaths | 4 575 | 4 481 – 4 708 | **4 602** | ≈ 65th |

Observed = `cases[2026-10-18] − cases[2026-10-10] = 9 552 − 8 978 = 574` and
`4 602 − 4 336 = 266`. Both landed inside the central 50 % band but **above** the median: the
run again built in a decline that did not arrive. Scored over the last three runs
(`2026-10-20_diagnostics.py` is not needed for this; the scoring is reproduced below from the
in-repo CSVs and the series):

| run | +1 cases percentile | +1 deaths percentile |
|---|---|---|
| 2026-09-29 | ≈ 95th (median 385 vs 536) | ≈ 80th (199 vs 247) |
| 2026-10-06 | ≈ 55th (610 vs 624) | ≈ 55th (296 vs 301) |
| 2026-10-13 | ≈ 73rd (489 vs 574) | ≈ 65th (239 vs 266) |

**Three of the last four weeks under-forecast, none over-forecast.** The run that did best
(2026-10-06) was the one that centred on a flat trajectory. Four changes follow:

1. **The anchor growth rate is no longer shaded negative.** `R_I_MU = +0.025/week`,
   `R_E_MU = +0.010/week` (national `r0` mean **+0.0178/week**, Rt proxy **1.039**), taken from
   the measured component slopes rather than from a prior expectation of control. The decline
   now enters only through the relaxation target `R_INF_MU = −0.030/week` (Rt proxy 0.936) and
   through an explicit, named control branch — not through the starting rate.
2. **The level is the five-week log-linear fit, 479.1 cases/week**, not the anchor week alone
   (486) and not a four-week mean (454.8). It sits between them.
3. **Turning-point classification changed** (section 3.2): the 2026-10-13 rule assigned each
   path to the *nearest* of two references, which degenerates once the current regime is itself
   near flat. It now gives precedence to `continued_trend`.
4. **Spillover was cut roughly in half** (section 3.3). The last eleven runs issued
   `ANY_NEIGHBOUR` imported-at-+1 of 0.139–0.195 and none of those events occurred; seventeen
   complete weeks have now passed with zero confirmed BDBV cases in any land neighbour. The
   hazard is re-derived from that record by an explicit Bayesian update.

---

## 1. Sources

### 1.1 In-repo (the only source of current-outbreak case and death figures)

| file | what is taken from it |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | national cumulative confirmed cases and deaths, 2026-05-14 … **2026-10-18**; the anchor and every weekly total |
| `data/spread-summaries/spread_summary.json` | INSP situation reports N°127–157 (reporting days 18 Sep – 18 Oct): per-day province splits, community vs in-treatment-centre death splits, newly affected health zones/provinces, the Kenya and Uganda country entries |
| `data/context-summaries/context_summary.json` | national laboratory throughput and positivity by reporting day; contact-follow-up rates; alert cascade; safe-burial and swabbing performance; access and security constraints; traveller volumes at monitored crossings |
| `data/npi-summaries/npi_summary.json` | infection-prevention, community-engagement, safe-burial and treatment-centre activity to 18 Oct |
| `data/pharma-summaries/pharma_summary.json` | Ervebo frontline-worker vaccination coverage by province; status of the Bundibugyo-vaccine and therapeutic trials (counts only) |
| `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `..._metadata.json` | Uganda's May–July 2026 series: 20 cumulative confirmed, 15 imported / 5 local, last new case 2026-06-21, dashboard frozen at 2026-07-28 |
| `forecasts/all/.../2026-10-13_*.csv`, `forecasts/all/reasoning/2026-10-13_all-forecast-full.md` | the mounted previous run, scored above |

### 1.2 Web (method, parameters and external checks only; no current-outbreak counts taken from here)

| source | date | used for |
|---|---|---|
| UKHSA, *Outbreaks under monitoring, week 41 (week ending 11 October 2026)*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026 | page updated **2026-10-15** | **external check**: 9 066 confirmed cases / 4 381 confirmed deaths as of 11 Oct — identical to the in-repo series. Provincial cumulatives (Ituri 6 695/3 099, North Kivu 1 911/1 092, Haut-Uele 383/162); "new reported cases in Ituri have decreased", transmission persists in North Kivu and Haut-Uele. Kenya **2** confirmed cases / 1 death, the second a family member of the first with onset 13 Oct **in quarantine**; 128 contacts listed, **5 identified outside Kenya**. Uganda's outbreak **declared over 27 August 2026** (20 confirmed, 2 deaths, 15 imported + 5 secondary). WHO risk: **very high in DRC, high for countries bordering DRC, low elsewhere**; PHEIC maintained (Emergency Committee, 18 Aug 2026). |
| UKHSA, *Outbreaks under monitoring, week 39*, https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-39-week-ending-27-september-2026 | wk ending 2026-09-27 | corroborates the late-September rise in North Kivu |
| Chamla et al., recalibrated stochastic modelling study, *The Lancet Infectious Diseases* 2026, as summarised at https://www.news-medical.net/news/20260625/Rare-Ebola-strain-may-spread-beyond-Congo-study-warns.aspx | 2026-06-25 (data cut-off 2026-06-22) | published **spillover prior and its calibration failure**: 12-week probabilities of ≥1 arriving case — South Sudan ≈ 69.3 %, Rwanda ≈ 8.6 %, Burundi ≈ 2.0 %; the authors note the model treats the affected population as uniform and does not account for geographic, access or control-measure differences. None of those importations has occurred in the 17 weeks since, which is the single strongest argument for the downward revision in section 3.3 — while the *ranking* (South Sudan ≫ Rwanda ≫ Burundi) is retained. |
| WHO Ebola Response Team, *N Engl J Med* 2014;371:1481-95 | 2014 | generation-interval Gamma(mean 15.3 d, sd 9.3 d) used only to convert growth rates into the Rt proxy quoted in this file |

Nothing published on 2026-10-20 itself was used. No operational biological, laboratory,
clinical or protocol material was sought, opened or used anywhere in this run; the pharma
summary was read only for population-level deployment counts (section 2.4).

---

## 2. Shared frame and evidence

### 2.1 Frame (identical in every CSV that carries these columns)

```
forecast_date       2026-10-20
anchor_date         2026-10-18   (latest date the DRC series reports either metric)
anchor              9 552 confirmed cases, 4 602 confirmed deaths
horizons +1..+4     2026-10-25, 2026-11-01, 2026-11-08, 2026-11-15   (first four Sundays > 2026-10-20)
days_from_anchor    7, 14, 21, 28
current_week_ending 2026-10-18   (latest Sunday on or before forecast_date) == anchor_date
horizon_week_ending 2026-10-25, 2026-11-01, 2026-11-08, 2026-11-15    == horizon_date
country             DRC
neighbour set       Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda,
                    South Sudan, Tanzania, Uganda, Zambia     (DRC's nine land neighbours)
```

Because 2026-10-18 is itself a Sunday, **every horizon is an exact 7-day step** and the `+1`
"bridging" interval is an ordinary week — unlike last week's 8-day bridge. `current_week_ending`
coincides with `anchor_date`, so the late-reporting cohort is exactly the anchor week.

Kenya has 2 confirmed cases and shares no land border with DRC, so under the spec it is **not**
in the neighbour set; neither are France or Germany (one travel-associated case and one medical
evacuation). Kenya still matters as evidence, because that case travelled **Beni → Kampala by
road on 2 Oct → Entebbe → Nairobi on 3 Oct**: a live corridor straight through Uganda that
Uganda did not detect (section 3.3).

### 2.2 The reported series (all from `DRC_numerical_data_daily.csv`)

Weekly totals on the reporting-day calendar, weeks ending Sunday:

| week ending | cases | /day | deaths | /day | deaths ÷ cases |
|---|---|---|---|---|---|
| 2026-08-23 | 563 | 80.4 | 302 | 43.1 | 0.536 |
| 2026-08-30 | 516 | 73.7 | 270 | 38.6 | 0.523 |
| 2026-09-06 | 586 | 83.7 | 276 | 39.4 | 0.471 |
| 2026-09-13 | 572 | 81.7 | 284 | 40.6 | 0.497 |
| 2026-09-20 | 475 | 67.9 | 222 | 31.7 | 0.467 |
| 2026-09-27 | 383 | 54.7 | 192 | 27.4 | 0.501 |
| 2026-10-04 | 487 | 69.6 | 224 | 32.0 | 0.460 |
| 2026-10-11 | 463 | 66.1 | 233 | 33.3 | 0.503 |
| **2026-10-18** | **486** | **69.4** | **221** | **31.6** | **0.455** |

Growth reads (`r` on the natural-log scale, per day):

```
 7-on- 7  cases  463 ->  486   r = +0.00693     deaths  233 ->  221   r = -0.00755
14-on-14  cases  870 ->  949   r = +0.00621     deaths  416 ->  454   r = +0.00624
28-on-28  cases 2149 -> 1819   r = -0.00595     deaths 1052 ->  870   r = -0.00678
```

Five-week log-linear fit: cases slope **+0.02355/week**, fitted anchor-week level **479.1**,
residual sd **0.1082**; deaths slope **+0.01845/week**, level **226.1**, residual sd **0.0783**.
Eight-week slope for cases **−0.02732/week** — the plateau sits on top of an earlier step down
from ~580/week in early September, which is exactly why the 28-day and 5-week reads disagree.

**Rt proxy** from Gamma(15.3, 9.3): `r0 = +0.0178/week → Rt ≈ 1.039`;
`r_inf = −0.030/week → Rt ≈ 0.936`; the 28-on-28 rate → Rt ≈ 0.911. The outbreak is sitting on
the Rt = 1 line.

**Data-gap reconciliation.** The CSV has blanks for 2026-10-07 and 2026-10-08. The in-repo
spread summary carries INSP sitreps N°146 and N°147 for those reporting days with explicit
cumulative totals, and they close the chain exactly:
`8 728 + 59 = 8 787`, `+ 58 = 8 845`, `+ 69 = 8 914` (CSV value at 10-09); deaths
`4 205 + 37 + 33 + 40 = 4 315`. So the three-day jump is fully explained and the weekly totals
above are unaffected. The only remaining hole is reporting day **2026-10-03**, for which no
sitrep exists (there is no N°142); its 102 cases and 34 deaths are a residual forced by the
cumulative series, and for the province split only it is apportioned by the Ituri share of the
four surrounding published days (49.4 % → Ituri 50, extension 52).

**Province split** (from sitreps N°127–157; `2026-10-20_diagnostics.py` checks every single-day
increment against the cumulative series — **0 mismatches**, bar the known 9 065/9 066 narrative
discrepancy on 11 Oct):

| week ending | total | Ituri | N. Kivu | Haut-Uele | Tshopo | Bas-Uele | Ubangis | Ituri share |
|---|---|---|---|---|---|---|---|---|
| 2026-09-27 | 383 | 235 | 116 | 24 | 4 | 3 | 1 | 0.614 |
| 2026-10-04 | 487 | 261 | 149 | 19 | 6 | 0 | 0 | 0.536 |
| 2026-10-11 | 463 | 245 | 182 | 24 | 9 | 3 | 0 | 0.529 |
| **2026-10-18** | **486** | **266** | **173** | **32** | **14** | **0** | **2** | **0.547** |

Ituri 7-on-7 **×1.086**, extension 7-on-7 **×1.009** — both components flat-to-slightly-up. The
previous run's picture (Ituri falling at −2.4 %/day, extension rising at +2.5 %/day) has
equalised. Haut-Uele (19 → 24 → 32) and Tshopo (6 → 9 → 14) are small but rising, and
**Nord-Ubangi's Wapinda health zone became the eighth affected province on 16 October** with
2 cases, one of them a community death — a province detected through a death, which is what
late detection of a new focus looks like.

**Laboratory table** (context summary, national):

```
anchor week   2026-10-12..18 : 3 147 samples (449.6/day), 485 positive, positivity 15.41 %
previous week 2026-10-05..11 : 2 916 samples (416.6/day), 463 positive, positivity 15.88 %
two weeks before (2026-10-13 run)                        : ~403.4/day,              15.37 %→16.84 % band
```

Laboratory positives equal the day's new confirmed cases on **21 of 23 checked days**. So the
+4.8 % rise in weekly positives comes from **+7.9 % more samples at 3.0 % lower yield**: the
reported count is flat because a widening testing frame is offsetting a slowly falling
prevalence in the tested pool. Throughput cannot keep rising at 8 %/week; that is the evidence
behind `R_INF_MU = −0.030/week`.

**Death composition** (anchor week): 135 community deaths confirmed by post-mortem swab vs 86
in-treatment-centre deaths — community share **61.1 %** (14-day 64.3 %, 28-day 65.3 %). The
post-mortem-confirmed deaths are **27.8 % of the week's new confirmed cases**: for more than a
quarter of cases, the death *is* the detection event.

### 2.3 Surveillance quality (feeds 3.4 and 3.5)

* National contact follow-up **79.1 % (16 Oct) → 80.0 % (17 Oct) → 76.9 % (18 Oct)** against a
  95 % threshold; Ituri 69.9 %, and inside it **Bunia 26.0 % (936 of 3 599)**; Manguredjipa
  0.0 % (0 of 215), Nia-Nia 57.1 %. The contact denominator moved 35 162 → 32 744 in one day
  across one *more* province, so the published national rates are not comparable day to day.
* Alert cascade, 18 Oct: 3 244 alerts, 3 241 verified (99.9 %), 474 validated as suspects
  (14.6 %), 468 investigated (98.7 %), but only **232 transferred** to a transit or treatment
  centre (49.6 %).
* Safe and dignified burials, Ituri: 17 Oct 74 of 89 (83.1 %), 65 of 79 bodies swabbed
  (82.3 %); 18 Oct 44 of 76 (57.9 %), 51 of 67 swabbed (76.1 %). Bas-Uele's "weak upward
  reporting of community-death alerts" is listed again on 17 and 18 Oct.
* Access: swabbing refusals and threats to rapid-intervention teams at **Bafwasende** (16–18
  Oct) blocking investigation of Tshopo's 65th–70th cases; access to the Reveil Gosene church
  at Isiro refused (16–17 Oct); **Butuhe** point of control closed since 26 Sep; **Avakubi**
  non-functional; decontamination teams assaulted in Beni on 18 Oct.
* Ituri's health-zone table carried **493 confirmed deaths "to be allocated"** on 16 Oct
  (223/233 in late August). This is a *classification* backlog inside an already-reported
  total — neither underreporting nor late reporting, and it does not enter 3.4 or 3.5.
* **Could not assess:** no seroprevalence survey, no capture-recapture study, no excess-mortality
  estimate, and no published reconstruction of the true BDBV epidemic curve for this outbreak.
  The reporting-rate distribution in 3.4 is therefore wide by design.

### 2.4 Interventions inside the forecast window — assessed, and found too small to bend the curve

*Pharmaceutical.* Ervebo is being given **compassionately to frontline providers**, not as ring
vaccination of contacts, and it is an EBOV vaccine, not a Bundibugyo-matched one. Coverage
against provincial targets as of 18 Oct: Bas-Uele **1 500 of 13 202 (11.4 %)**; North Kivu
**322 of 7 105 in Beni (4.5 %)** against a provincial target of 36 070; Ituri cumulative 1 260;
Haut-Uele 589; ~8 497 across 15 health zones in five provinces as of 4 Oct. A **clinical trial
of a vaccine against Bundibugyo virus, reserved for new contacts of confirmed cases**, was only
being introduced locally on 18 Oct (57 Rwampara health-zone staff and community representatives
briefed). Therapeutic and post-exposure numbers remain in the tens-to-hundreds (Tshopo: 45
confirmed cases on experimental treatment, 481 people on post-exposure prophylaxis). None of
this reaches a population-level effect on national reported counts by 15 November, so **no
pharmaceutical effect is built into the median path**. The possibility is instead carried
inside the `control_consolidates` branch.

*Non-pharmaceutical.* Intense and still improving in places — the Musienene treatment centre
(North Kivu) began admitting patients on **16 Oct**, the standards-compliant Isiro centre was
handed over on **8 Oct**, seven emergency rapid-response teams began training at Mabalako on
16 Oct — but with persistent gaps (above). Two offsetting effects on *reported* counts: better
isolation lowers transmission, more centres and more samples raise ascertainment. Net effect
treated as approximately neutral in the median, with the spread carried by the change-point
branches and by the persistent ascertainment random walk (`ASC_SIG`).

---

## 3. The five deliverables

### 3.1 Numbers — `forecasts/all/numbers/2026-10-20_full.csv` (16 rows)

**Structure.** A two-component weekly model (Ituri; extension = everything else), because the
components have different histories and because the extension is what drives border exposure in
3.3. For each of 300 000 paths:

```
level       I0 ~ 251.6 · lognormal(0, 0.045)      E0 ~ 227.4 · lognormal(0, 0.045)
            (each component's own four-week log-linear fit, rescaled so I0+E0 = 479.1, the
             five-week national fit; L0_SD 0.045 from 5 weekly points at residual sd 0.108)
drift       rI ~ N(+0.025, 0.050)/week   rE ~ N(+0.010, 0.055)/week   (clipped at |r| <= 0.16)
            r_{k} = phi·r_{k-1} + (1-phi)·r_inf + N(0, 0.035),  phi ~ U(0.55, 0.85)
            r_inf ~ N(-0.030, 0.040)/week  (clipped at |r| <= 0.10)
change pt   P = 0.40 of a sustained additive shift starting at week ~ U(0.3, 3.5):
              control_consolidates  45 %   dI = dE = -0.055/week
              extension_escalation  33 %   dI = +0.010, dE = +0.075/week
              ituri_rebound         22 %   dI = +0.080, dE = +0.010/week
ascertainment  a_k = a_{k-1} + N(0, 0.020) applied to the latent REPORTED flow (shared),
               plus N(0, 0.015)/week on deaths only (post-mortem swab coverage)
deaths      deaths_k = rho0 · exp(rho_drift·k + a^D_k) · (0.63·cases_k + 0.37·cases_{k-1})
            rho0 = 226.1/479.1 = 0.4719 ;  rho_drift ~ N(-0.008, 0.012)/week
observation cases  × lognormal(0, 0.105) ;  deaths × lognormal(0, 0.058)  [given the case flow]
            + horizon immaturity sd [0.010, 0.030, 0.050, 0.070]
            deferral: P = 0.12 that a fraction U(0.04, 0.20) of a week's reports lands in the
                      next week (a transfer, so the cumulative stays coherent); the anchor week
                      gets the same draw as a carry-IN to +1
            dump:     P = 0.055 of a harmonisation backlog of U(0.10, 0.55) × the week's count
```

**Why the drift parameters are what they are.**
`R_I_MU = +0.025` sits between Ituri's three reads (4-week slope +0.0309, 3-week +0.0095,
7-on-7 +0.0822). `R_E_MU = +0.010` sits between the extension's (+0.1153 dip-driven, −0.0131
over three weeks, +0.0092 7-on-7). The resulting national `r0` has mean **+0.0178/week**
(5–95 % −0.043 to +0.079), which is a shrunk version of the measured five-week slope
(+0.0236/week) — shrunk because ~8 %/week of sample-throughput growth is in the measured number.
`R_INF_MU = −0.030/week` is the positivity trend (−3.0 % relative per week), corroborated by
the 28-on-28 level ratio (−0.0417/week) and the 8-week slope (−0.0273/week).

The change-point branches are near-neutral in expectation
(`0.40 × [0.45(−0.055) + 0.33(+0.0409) + 0.22(+0.0468)] = −0.0004/week`) but supply the tails
that a smooth AR process cannot: the September step down, the 2026-09-21..27 dip, and North
Kivu's rise from 116 to ~180 cases/week are all step changes this series has actually shown.
`extension_escalation` is named for North Kivu's 48-case day on 18 Oct, Haut-Uele's 19 → 32 and
the new Nord-Ubangi focus; `ituri_rebound` for Bunia's 26 % contact follow-up.

**Resulting medians (the written CSV).**

| horizon | date | new cases median [lo90, hi90] | new deaths median [lo90, hi90] | cum cases median | cum deaths median |
|---|---|---|---|---|---|
| +1 | 2026-10-25 | **485** [386, 626] | **226** [192, 270] | 10 037 | 4 828 |
| +2 | 2026-11-01 | **483** [370, 646] | **224** [182, 277] | 10 527 | 5 054 |
| +3 | 2026-11-08 | **478** [345, 675] | **221** [169, 290] | 11 013 | 5 276 |
| +4 | 2026-11-15 | **471** [317, 711] | **216** [154, 305] | 11 493 | 5 493 |

Trace of the median case path: the median national drift evolves
`r1 = 0.70(0.0178) + 0.30(−0.030) = +0.0035`, then `−0.0066`, `−0.0136`, `−0.0185`; cumulated
that is `×1.0035, 0.9969, 0.9834, 0.9654` on a level of 479.1, i.e. **481, 478, 471, 463**
latent. The written medians sit a few cases above that because the anchor-week deferral carries
in at +1 and because the backlog dump adds ~1.8 %/week to the mean (and a little to the median).
Deaths follow mechanically: `0.4719 × e^{−0.008k} × (0.63·L_k + 0.37·L_{k−1})` gives
**225, 222, 218, 213** latent, again a few above after the observation layer.

So the forecast is a **1 % decline in week 1 widening to about 3 % by week 4** — flatter than
the 28-day read and flatter than any of the last four runs, deliberately.

**New vs cumulative.** Every path carries `cum_k = anchor + Σ_{j≤k} new_j`, so the cumulative
quantiles are read off the same joint distribution and do **not** equal the sum of the `new`
quantiles. At +1 alone the two coincide exactly: `9 552 + 386 = 9 938` (lo90) …
`9 552 + 626 = 10 178` (hi90), and `4 602 + 192 = 4 794` … `4 602 + 270 = 4 872`. The validator
asserts this at all 19 quantile levels, and asserts that the cumulative quantiles are ≥ anchor
and non-decreasing across horizons.

**How the interval width changes.** The 90 % width of `new cases` is 240 → 276 → 330 → 394 and
of `new deaths` 78 → 95 → 121 → 151. At +1 almost all of the width is one-week reporting noise
(`SIG_OBS_C = 0.105`) plus level uncertainty (0.045); from +2 onward three terms accumulate —
the random walk on the drift (0.035/week), the spread of the relaxation target `r_inf`
(0.040), and the change-point branches, whose ±5.5–8 %/week shifts compound over the remaining
weeks. The horizon-immaturity term (0.010 → 0.070) adds the risk that the horizon Sunday itself
has no situation report and has to be interpolated, as 2026-10-03, -07 and -08 were. The
distribution is right-skewed at every horizon (hi90 − median > median − lo90) because backlog
dumps add mass on the upside while the downside is bounded by the deferral mechanism returning
the reports a week later.

**Backlog / truncation artifacts watched.** (i) the 2026-10-03 missing sitrep and the
2026-10-07/-08 blanks, all reconciled in §2.2; (ii) the 22 July harmonisation (+369 cases in
one reporting day) is the empirical basis for `P_DUMP = 0.055, U(0.10, 0.55)`; (iii) Ituri's
493 unallocated deaths are inside the reported total and are not a pending report.

### 3.2 Turning points — `forecasts/all/turning_points/2026-10-20_full.csv` (40 rows)

**Current dynamics, both metrics, on the new-count curves (never the cumulative).**
*Cases*: weekly new confirmed 475 → 383 → 487 → 463 → 486; 7-on-7 ×1.050, 14-on-14 ×1.091,
28-on-28 ×0.846; five-week log-linear slope **+2.36 %/week**; implied doubling time on the
7-on-7 read 100 days, halving time on the 28-on-28 read 117 days — i.e. **no meaningful
doubling or halving in either direction**. Rt proxy at the model's anchor rate **1.039**.
*Deaths*: weekly new confirmed 222 → 192 → 224 → 233 → 221; 7-on-7 ×0.949, 14-on-14 ×1.091,
28-on-28 ×0.827; five-week slope **+1.85 %/week**. The death curve is structurally smoother
than the case curve because 61 % of confirmed deaths are post-mortem-swab confirmations that
move with the *same* week's case flow and 39 % are in-centre deaths that follow the *previous*
week's — the model's `W_SAME = 0.63` mixture. Each metric's regime is read off its own series.

**Derivation from the Numbers distribution.** Nothing is set by hand. For every one of the same
300 000 paths, the geometric-mean weekly net log change at the endpoint of +k is taken on that
metric's own latent **reported** flow,

```
lg = ln( flow_k / flow_0 ) / k
```

with `flow` = `LAT` (cases) or `LATD` (deaths), both of which include the persistent
ascertainment random walk — so a *sustained* reporting shift can move the regime, while a single
noisy week cannot. The reference `C` is that path's **own** current regime: `r0` for cases, and
`ln(LATD_0 / LATD_{−1}) = r0 + rho_drift` for deaths. Classification, with
`TP_DELTA = 0.045` (±4.5 %/week — about ±17 % over four weeks):

```
continued_trend : |lg - C| <= TP_DELTA                   (the current regime persists)
plateau         : otherwise and |lg| <= TP_DELTA         (net near-zero, but a change of regime)
reacceleration  : otherwise and lg > C                   (decisive net upward turn)
peak_decline    : otherwise and lg < C                   (decisive net downward turn)
```

The path weights in each class are summed; the median is never classified on its own. An
up-then-down path is classified by its endpoint, as the spec requires.

**The one methodological change from 2026-10-13, and why.** Last week's rule assigned each path
to whichever of the two references (`C` and an exact plateau at 0) it was *nearer*. That rule
degenerates when `C` is itself close to 0: the `continued_trend`/`plateau` boundary collapses to
`C/2`, and a plateau that simply continues gets scored as a "substantial change", which is
plainly wrong. With `C` now at **+0.018/week**, the degeneracy is live, so `continued_trend`
takes precedence over `plateau` inside ±`TP_DELTA` of `C`. `plateau` retains the real band of
net-near-zero outcomes that are nevertheless a departure from that path's current regime —
which is non-empty here because `C` varies across paths with sd ≈ 0.038.

**Written probabilities.**

| metric | horizon | continued_trend | any_substantial_change | plateau | peak_decline | reacceleration |
|---|---|---|---|---|---|---|
| cases | +1 | 0.69 | **0.31** | 0.15 | 0.10 | 0.06 |
| cases | +2 | 0.67 | **0.33** | 0.18 | 0.11 | 0.04 |
| cases | +3 | 0.62 | **0.38** | 0.20 | 0.14 | 0.04 |
| cases | +4 | 0.59 | **0.41** | 0.20 | 0.16 | 0.05 |
| deaths | +1 | 0.84 | **0.16** | 0.09 | 0.05 | 0.02 |
| deaths | +2 | 0.77 | **0.23** | 0.13 | 0.08 | 0.02 |
| deaths | +3 | 0.69 | **0.31** | 0.16 | 0.12 | 0.03 |
| deaths | +4 | 0.64 | **0.36** | 0.18 | 0.15 | 0.03 |

Reading: the most likely single outcome at every horizon is that **the current flat regime
persists**; the substantial-change mass is weighted ~3:1 toward the downside
(`peak_decline` + the part of `plateau` reached from above) because `r_inf` is negative and the
`control_consolidates` branch is the largest. Deaths show less change probability at short
horizons purely because the 63/37 lagged mixture damps one week of case movement to
`0.63 × (r_1 − r_0)`; by +4 the two metrics converge (0.41 vs 0.36). The probabilities are
point-in-time and need not be monotone — `reacceleration` for cases goes 0.06, 0.04, 0.04, 0.05,
because at +1 a single week of persistent ascertainment gain can clear the +4.5 % bar whereas at
+2/+3 the four-week average damps it, before the escalation branch re-supplies it at +4.
`continued_trend + any_substantial_change = 1` and
`any_substantial_change = plateau + peak_decline + reacceleration` exactly after rounding, by
construction and by assertion.

### 3.3 Spillover — `forecasts/all/spread/2026-10-20_full.csv` (80 rows)

**The calibration that drives this week's revision.** The only land-neighbour importations of
this outbreak are Uganda's, all with onset on or before **2026-06-21**; Uganda's outbreak was
declared over on 27 August. That leaves **17 complete weeks (2026-06-22 … 2026-10-18) with zero
confirmed BDBV cases in any of DRC's nine land neighbours**, over a period whose
exposure-weighted length (summing weekly DRC cases ÷ the anchor week) is **17.50 anchor-
equivalent weeks**. Meanwhile the last eleven runs of this forecast (2026-08-04 … 2026-10-13)
issued `ANY_NEIGHBOUR` imported-at-+1 between 0.139 and 0.195, implying ~0.15/week; under that
hazard the probability of the observed 17-week run of zeros is `0.85^17 ≈ 0.06`. The published
modelling prior fared worse still: South Sudan at 69.3 % over 12 weeks from late June did not
happen.

Bayesian update with a lognormal prior on the all-neighbour weekly hazard (median 0.10, 90 % CI
[0.02, 0.40] — which brackets WHO's "high" risk assessment for bordering countries) and a
Poisson-zero likelihood `exp(−17.5 λ)`:

```
posterior mean  lambda_any = 0.0558 / week      posterior median 0.046 / week
P(>=1 neighbour importation within 4 weeks) = 0.191
```

`LAM_ANY_TARGET = 0.058` is set at the posterior mean, and the simulation reproduces
`ANY = 0.198` at +4 — agreement to 0.007 with the independent calculation above. The posterior
log sd (0.55) is carried as `LAM_SIG`, a **shared frailty** across all nine neighbours.

**Allocation across neighbours.** An exposure index per neighbour,
`E_i = (Σ_p w_{i,p} · n_p) × m_i`, where `n_p` is the province's four-week average weekly
confirmed cases **plus an undetected-incidence floor of 3.0 cases/week for every affected
province** (a province reporting 0–2 cases/week — Bas-Uele, the Ubangis — still has live chains
its surveillance does not see; without this, Nord-Ubangi's 2 cases would make CAR's risk
effectively zero), `w` the proximity/corridor weight and `m_i` a detection-and-connectivity
multiplier. Effective province flows: Ituri 254.8, North Kivu 168.4, Haut-Uele 29.4, Tshopo
11.8, Bas-Uele 4.6, Ubangis 3.8 cases/week.

| neighbour | corridor weights | m | E | share ∝ E^0.75 | λ/week |
|---|---|---|---|---|---|
| Uganda | Ituri .60, N.Kivu .75, H-Uele .25, Tshopo .05 | 1.00 | 287.1 | 0.594 | 0.0345 |
| South Sudan | Ituri .25, H-Uele .65, B-Uele .35, Tshopo .02 | 0.85 | 72.0 | 0.211 | 0.0122 |
| Rwanda | N.Kivu .10, Ituri .03 | 0.75 | 18.4 | 0.076 | 0.0044 |
| Central African Rep. | Ubangis .85, B-Uele .60, H-Uele .10, Tshopo .03 | 0.95 | 8.8 | 0.044 | 0.0025 |
| Burundi | N.Kivu .05 | 0.70 | 5.9 | 0.032 | 0.0019 |
| Rep. of the Congo | Ubangis .45, Tshopo .10 | 0.85 | 2.5 | 0.017 | 0.0010 |
| Tanzania | N.Kivu .02 | 0.60 | 2.0 | 0.014 | 0.0008 |
| Zambia | N.Kivu .010 | 0.55 | 0.9 | 0.008 | 0.0005 |
| Angola | Ituri .002, N.Kivu .002 | 0.55 | 0.5 | 0.005 | 0.0003 |

`EXPO_POW = 0.75` deliberately **flattens** the allocation: a raw proportional split would put
72 % of the risk on Uganda, and the corridor weights are the least evidenced part of this model.

*Justification of the weights.* **Uganda** carries by far the largest exposed flow — Ituri's
Aru (a confirmed case on 18 Oct), Ariwara, Mahagi, Tchomia and the Bunia hub, plus North Kivu's
Beni–Mutwanga–Kasindi/Mpondwe trade corridor, all active; ~140 000 travellers/day are screened
at Ituri's monitored crossings and ~90 000/day at North Kivu's. Live, dated Uganda-direction
events in the in-repo record: a 33-year-old Ugandan driver travelling Beni → Uganda validated as
a suspected case at the PK5 point of control on 5 Oct and **not evacuated for want of an
ambulance**; bodies arriving from Uganda intercepted at Tchomia (5 Oct) and at Sans Plainte,
Ariwara (13 Oct); and the Kenya case's **road transit through Kampala on 2 Oct**, with 5 of the
128 Kenyan contacts traced outside Kenya. Against that: 17 weeks of zero, Uganda's outbreak
formally closed with heightened vigilance, and the fact that the Kampala transit produced no
Ugandan case. **South Sudan** gets the second weight for the Aru–Aba and Haut-Uele
(Dungu/Faradje/Watsa) corridors, in line with the published study's ranking but at a fraction of
its level. **CAR** is raised relative to its reported counts by the undetected floor, because
Nord-Ubangi became affected on 16 Oct through a zone bordering Bas-Uele and Bas-Uele's
Ango/Bondo axis reaches the CAR border; this is the only neighbour whose *relative* position
improved this week. **Rwanda** has excellent detection but no active health zone within ~250 km
of its border (Goma's single case ended on 25 May), so its North Kivu weight is only 0.10.
**Burundi** sits behind South Kivu, whose provincial outbreak is "ended" and which transmitted
no alert or contact data on 13, 15, 16, 17 or 18 Oct; two bodies repatriated from Burundi were
intercepted unswabbed at Kavimvira on 13 Oct, which is why its weight is not zero.
**Tanzania, Zambia, Angola** have no affected province on their side of the border.

**Link to the DRC trajectory (3.1 / 3.2).** Each neighbour's hazard in week k is scaled by
`[s_i · (Ituri_k/Ituri_0) + (1−s_i) · (extension_k/extension_0)]^0.90`, taken from the *same*
300 000 paths, with `s_i` the Ituri share of that neighbour's exposure (Uganda 0.53,
South Sudan 0.75, Rwanda 0.31, CAR 0.00, Burundi 0.00, RoC 0.00). So a path on which the
extension escalates raises CAR, RoC, Burundi and Tanzania more than Uganda, and an Ituri rebound
raises South Sudan most. Because the Numbers medians are flat, this multiplier is ≈1 at the
median and matters only in the tails — which is the honest answer: the DRC trajectory is not
what separates these neighbours this month; corridor geography and the 17-week record are.

**Local transmission.** `P(≥1 confirmed locally acquired case)` is modelled as a delayed
thinning of the importation hazard: only importation hazard that has matured for
`LOCAL_LAG_W = 1.6 weeks` (incubation + onset + confirmation — Uganda's index case was admitted
on 11 May and its first secondary cases were confirmed in the 48 h to 29 May) can produce a
confirmed local case, and it does so with probability `q_i`: Uganda 0.36 (its own record is 15
imported → 5 secondary, but preparedness is now far higher), South Sudan 0.45, CAR 0.45,
RoC 0.35, Burundi 0.35, Tanzania 0.30, Zambia 0.25, Angola 0.25, **Rwanda 0.18** (strong
surveillance). This makes `local ≤ imported` true by construction at every horizon, and makes
local probabilities 0.000 at +1 everywhere — a confirmed secondary case within seven days of an
importation that has not yet happened is not credible.

**`ANY_NEIGHBOUR` dependence assumption.** Not independence. The nine hazards share a
multiplicative lognormal frailty `M` (log sd 0.55, the posterior spread on the overall hazard)
plus an independent per-neighbour factor (log sd 0.30), and `ANY` is computed as
`E[1 − Π_i exp(−Λ_i)]` over the draws. Justification: the nine hazards are driven by one DRC
epidemic, one regional mobility field and one shared set of control measures, so they move
together; the frailty pushes `ANY` below the independence value and toward `max_i p_i`. The
bound `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` holds at every horizon — at +4,
`0.125 ≤ 0.198 ≤ 0.216`. (Because the individual probabilities are published to 3 dp, rounding
nine of them down can push the written sum below an exactly computed `ANY`; the script therefore
rounds first and then re-imposes the bound on the **written** values, adjusting only the `ANY`
row and by at most one unit in the last place.)

**Written probabilities (cumulative, non-decreasing).**

| neighbour | imported +1 | +2 | +3 | **+4** | local +1 | +2 | +3 | **+4** |
|---|---|---|---|---|---|---|---|---|
| Uganda | 0.034 | 0.066 | 0.096 | **0.125** | 0.000 | 0.005 | 0.017 | **0.029** |
| South Sudan | 0.012 | 0.024 | 0.036 | **0.047** | 0.000 | 0.002 | 0.008 | **0.013** |
| Rwanda | 0.004 | 0.009 | 0.013 | **0.017** | 0.000 | 0.000 | 0.001 | **0.002** |
| Central African Republic | 0.003 | 0.005 | 0.007 | **0.010** | 0.000 | 0.000 | 0.002 | **0.003** |
| Burundi | 0.002 | 0.004 | 0.006 | **0.007** | 0.000 | 0.000 | 0.001 | **0.002** |
| Republic of the Congo | 0.001 | 0.002 | 0.003 | **0.004** | 0.000 | 0.000 | 0.000 | **0.001** |
| Tanzania | 0.001 | 0.002 | 0.002 | **0.003** | 0.000 | 0.000 | 0.000 | **0.001** |
| Zambia | 0.000 | 0.001 | 0.001 | **0.002** | 0.000 | 0.000 | 0.000 | **0.000** |
| Angola | 0.000 | 0.001 | 0.001 | **0.001** | 0.000 | 0.000 | 0.000 | **0.000** |
| **ANY_NEIGHBOUR** | **0.056** | **0.107** | **0.155** | **0.198** | **0.000** | **0.007** | **0.029** | **0.049** |

**Drivers I could not assess.** Informal crossing volumes (the published study flags its own
estimates as uncertain and the monitored-crossing counts cover formal points only); each
neighbour's current testing capacity and time-to-confirmation for a suspected viral haemorrhagic
fever case; whether any neighbour currently has a suspected case under investigation; whether
Uganda's tracing of the 5 extra-Kenyan contacts is complete; the effect of the Bangui and Kampala
cross-border ministerial commitments on actual detection. These are the main reasons the
frailty spread is kept as wide as 0.55 rather than narrowed to the Poisson-zero posterior alone.

### 3.4 Underreporting — `forecasts/all/underreporting/2026-10-20_full.csv` (6 rows)

**One reporting-rate distribution per metric, triangulated, then three monotone transforms.**

The anchor for the triangulation is the arithmetic that links the two metrics:
`CFR_observed = CFR_true × rho_D / rho_C`, where `rho` is "ever reported as confirmed ÷ true".
The observed confirmed-case CFR is pinned by the series: cumulative **0.4818**, 28-day
deaths ÷ 28-day cases **0.4783**, and with a 7-day case lag **0.4812** — the model uses 0.4812
with a 2.5 % coefficient of variation.

Priors, both logit-normal:

* `CFR_true` (share of **all** true infections that die): median **0.405**, σ 0.255 → 90 % CI
  ≈ [0.30, 0.52]. Published BDBV case-fatality for confirmed cases sits in the 0.25–0.40 band;
  this outbreak's confirmed CFR is 0.482 with late presentation, ~50 % of validated suspects not
  transferred to a centre, and (at the anchor week) 61 % of confirmed deaths found in the
  community, so a true CFR toward the top of the historical band is appropriate — but it must be
  **below** the observed confirmed CFR, because unreported infections are biased toward
  survivors.
* `rho_D` (deaths ever confirmed ÷ true deaths): median **0.652**, σ 0.470 → 90 % CI
  ≈ [0.46, 0.80]. Post-mortem swabbing is extensive and is finding most of the deaths
  (61–65 % of confirmed deaths are community post-mortem confirmations), but 24 % of bodies
  reaching a safe-burial alert in Ituri on 18 Oct were not swabbed, 21 of 76 safe burials
  failed, Bas-Uele's community-death alerting is "weak", and teams were refused access at
  Isiro and Bafwasende.
* `rho_C` is then **derived**: `rho_C = rho_D × CFR_true / CFR_obs`, clipped to (0.02, 1].
  Median `0.652 × 0.405 / 0.4812 = 0.549`; the simulated median is **0.540** (the clip and the
  logit-normal skew pull it a little lower).

Cross-checks that were *not* used to fit but must be consistent with `rho_C ≈ 0.54`: national
positivity is 15.4 % on 450 samples/day with INSP repeating that "testing continues to reach
only a fraction of the infections occurring"; only 49.6 % of validated suspects were transferred
to a transit or treatment centre; contact follow-up is 76.9 % nationally and 26.0 % in Bunia.
All point to roughly half of true cases being confirmed, which is what the derived distribution
says.

**Written values.**

| metric | quantity | lo90 | median | hi90 |
|---|---|---|---|---|
| cases | reporting_rate | 0.355 | **0.540** | 0.752 |
| cases | underreporting_rate | 0.248 | **0.460** | 0.645 |
| cases | underreporting_factor | 1.33 | **1.85** | 2.82 |
| deaths | reporting_rate | 0.464 | **0.652** | 0.803 |
| deaths | underreporting_rate | 0.197 | **0.348** | 0.536 |
| deaths | underreporting_factor | 1.25 | **1.53** | 2.16 |

The three quantities are monotone transforms of the one distribution:
`underreporting_rate = 1 − reporting_rate` and `underreporting_factor = 1/reporting_rate`, so
medians map to medians (`1 − 0.540 = 0.460`, `1/0.540 = 1.85`) and the bounds swap sides
(`underreporting_rate` lo90 `= 1 − reporting_rate` hi90 `= 1 − 0.752 = 0.248`;
`underreporting_factor` lo90 `= 1/0.752 = 1.33`). The validator checks all 19 levels for both
metrics. Essentially unchanged from 2026-10-13 (cases 0.562 → 0.540, deaths 0.640 → 0.652):
the ~8 % expansion of the testing frame is offset by the deterioration in contact follow-up
(80.0 % → 76.9 %, Bunia 27.7 % → 26.0 %) and in Ituri's burial swabbing (82.3 % → 76.1 %).

**Reports still pending are deliberately excluded here** — they are 3.5.

### 3.5 Late reporting — `forecasts/all/future_underreporting/2026-10-20_full.csv` (18 rows)

**Cohort:** cases by symptom onset, and deaths by date of death, in the seven days ending
`current_week_ending = 2026-10-18` (which this week *is* the anchor week), restricted to those
that will **eventually** be reported as confirmed. Never-reported cases and deaths are 3.4.

**Delay model**, computed exactly per scenario from the mixture CDF (no member-level sampling):

```
cases   27.8 % of the cohort  ~ Gamma(mean 10.5 d, sd 4.5)   onset -> death -> post-mortem swab
                                 (= the anchor week's 135 post-mortem-confirmed deaths / 486 cases)
        72.2 %                ~ Gamma(mean  4.2 d, sd 3.0)   onset -> alert -> investigation ->
                                 transfer -> laboratory -> sitrep
deaths  61.1 % (community)    ~ Gamma(mean  2.9 d, sd 2.6)   death -> swab -> result -> sitrep
        38.9 % (in-centre)    ~ Gamma(mean  0.6 d, sd 0.8)
both    7 % administrative arm ~ Gamma(mean 14 d, sd 9)      zone/pillar reporting gaps:
          Sud-Ubangi's alert indicators "not available" on 16, 17 and 18 Oct; only 4 of
          Haut-Uele's 7 affected zones transmitting infection-prevention data; Ituri's
          vaccination data not transmitted on 18 Oct; Bafwasende not reporting for four days
scenario spread   mean delay x lognormal(0, 0.33) for cases / 0.35 for deaths,
                  and with probability 0.19 a dragged-backlog scenario x (1 + U(0.25, 0.90))
onsets    uniform over the seven days of the cohort; a case with onset on day d has 6-d days
          of reporting time before 2026-10-18
```

**Identities.** On every scenario `R(T)` is the share reported by day index `T`, so
`unreported_this_week = 1 − R(6)`, `late_report_+k = R(6+7k) − R(6+7(k−1))` and
`still_unreported_+k = 1 − R(6+7k)`. Hence
`unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
`still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly on every
scenario** (asserted in the script). Quantiles are then taken per quantity, so the identities
hold only approximately for the medians — for cases
`0.488 + 0.180 + 0.046 + 0.011 + 0.005 = 0.730` against a median
`unreported_this_week` of 0.736; for deaths `0.338 + 0.042 + 0.014 + 0.007 + 0.005 = 0.406`
against 0.406. At every quantile level `still_unreported` is non-increasing in k and
≤ `unreported_this_week`, which the validator checks.

**Written medians.**

| metric | unreported_this_week | late +1 | +2 | +3 | +4 | still +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|---|---|
| cases | **0.736** | 0.488 | 0.180 | 0.046 | 0.011 | 0.243 | 0.063 | 0.016 | **0.005** |
| deaths | **0.406** | 0.338 | 0.042 | 0.014 | 0.007 | 0.068 | 0.026 | 0.012 | **0.005** |

Reading: of the cases with onset in 12–18 October that will ever be confirmed, only about a
quarter had been reported by 18 October; roughly half arrive in the week to 25 October and
another 18 % in the week to 1 November, leaving **0.5 % still to arrive after four weeks**. The
death cohort is far less truncated (41 % pending at the week's end, 7 % after one more week)
because a death in a treatment centre is reported almost immediately and a community death only
waits for its swab result. The deaths figure is higher than last week's 0.330 mainly because the
cohort week now ends on the anchor date itself rather than three days before it.

*Signals I could not assess:* INSP publishes no onset-date or date-of-death distribution, so the
delay parameters are inferred from the structure of the cascade (alert → investigation →
transfer → laboratory → sitrep, all of whose daily completion rates *are* published) rather than
fitted to an observed reporting triangle; there is no published revision history of the
cumulative series from which to measure backfill directly; and the 2026-10-03/-07/-08 gaps are
reporting-day gaps rather than cohort delay, so they inform `P_DEFER` in 3.1 and the
administrative arm here, but cannot be used to estimate the main delay distribution.

---

## 4. Cross-deliverable coherence

**Numbers ↔ turning points.** Identical object: the same 300 000 paths, the same latent flows,
the same `r0`. The regime probabilities are path weights, not a classification of the median.
Consistency check: the median case path falls ~3 % over four weeks, which is inside
±`TP_DELTA` × 4 of its own `r0`, so the modal regime must be `continued_trend` — it is, at
0.59–0.69. And `peak_decline` (0.10 → 0.16 for cases) is roughly the probability mass below
`lo50` at +4 translated into a sustained-rate statement: `lo50 = 401` at +4 is −17 % on the
anchor week, i.e. −4.5 %/week, exactly the `peak_decline` threshold — so `peak_decline` at +4
should be near 0.25 minus the share of that mass arising from one-off reporting noise rather
than a rate change. 0.16 is consistent.

**Numbers ↔ underreporting.** Numbers forecast **reported** confirmed counts. Ascertainment
enters them only as *change* over the window, through the persistent reporting-intensity random
walk `ASC_SIG = 0.020/week` (and `ASC_D_SIG = 0.015` on deaths). **The forecast assumes broadly
stable ascertainment**: median reporting rates of 0.540 (cases) and 0.652 (deaths) are taken to
apply at the anchor and at every horizon, with no drift in the median. That is a judgement, and
it is the main way these two deliverables could both be wrong together — the testing frame has
in fact grown ~8 %/week for three weeks, and if that continued the reported counts would come in
above the medians while the true reporting rate improved. The random walk puts a 90 % band of
roughly ±6.5 % on the four-week ascertainment change, which is the honest size of that risk.
The reported death-to-case relationship is kept consistent with the *different* ascertainment of
the two metrics: `rho0 = 0.4719` is a **reported** ratio, and
`CFR_true = CFR_obs × rho_C / rho_D = 0.4812 × 0.540/0.652 = 0.399` — within the 3.4 prior
(median 0.405) by construction, because `rho_C` was derived from that identity. So the Numbers'
implied true CFR and the underreporting nowcast's are the same number.

**Late reporting ↔ underreporting.** The two partition the missing reports: 3.4 is the share
that never arrives, 3.5 the delay among those that do. Implied share of the cohort's **true**
cases reported by `+k`, `reporting_rate × (1 − still_unreported_+k)`:

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases | 0.409 | 0.506 | 0.532 | **0.538** |
| deaths | 0.608 | 0.635 | 0.645 | **0.649** |

Both converge from below on their 3.4 reporting rates (0.540 and 0.652) and never exceed them,
as they must. The +4 shortfalls (0.002 and 0.003) are the recoverable reports still outstanding
after four weeks. The cases curve is far flatter at the start (0.409 at +1) than the deaths
curve (0.608) — the correct signature of a cohort whose detection often *is* the death.

**Late reporting ↔ numbers.** The backfill arriving in the +1…+4 windows is part of the
reported counts in 3.1, and the two are kept consistent by the steady-state argument: with a
flat epidemic and a stable delay distribution, the backfill flowing *into* each forecast week
from earlier onset weeks equals the backfill flowing *out* of it, so
`reported weekly count ≈ true weekly onsets × reporting_rate`. At the anchor:
`486 / 0.540 ≈ 900` true onsets/week, and the anchor week's eventually-confirmed cohort is
`900 × 0.540 = 486`. This is why 3.1 does **not** add a backfill ramp on top of the latent
flow. Two deviations from steady state are modelled explicitly and only there: `P_DEFER = 0.12`
(a week's reports slipping forward, which is a transfer and leaves the cumulative coherent) and
`P_DUMP = 0.055` (a harmonisation backlog, which genuinely adds). Reading the recent series in
this light: **the 2026-09-21..27 dip to 383 was not a fall in incidence** — the following week
recovered to 487 and the two weeks together (870) sit on the trend. The model therefore treats
that week as reporting, not epidemiology, which is why the five-week fitted level (479) is above
the four-week mean (455).

**Spillover ↔ the rest.** Same anchor, same hotspot read, same paths. Each neighbour's hazard
is scaled week by week by the simulated Ituri and extension trajectories with its own Ituri
share, so the DRC trajectory in 3.1 and the regimes in 3.2 propagate directly: on
`extension_escalation` paths (North Kivu, Haut-Uele, the Ubangis) the CAR, RoC, Burundi and
Tanzania hazards rise and Uganda's rises about half as much; on `ituri_rebound` paths South
Sudan rises most. Because the Numbers medians are flat, those multipliers are ≈1 at the median,
and the cross-neighbour ordering is set by corridor geography plus the 17-week zero record
rather than by the trajectory. Consistency of the hotspot read with 2.2: the three largest
exposure terms (Ituri 254.8, North Kivu 168.4, Haut-Uele 29.4 effective cases/week) are exactly
the three provinces INSP describes as having "active community transmission", and the two whose
*relative* weight rose this week — Haut-Uele (19 → 24 → 32) and the Ubangis (Nord-Ubangi newly
affected 16 Oct) — are the ones that move South Sudan and CAR up.

---

## 5. Self-check

`2026-10-20_validate.py` re-reads the five written CSVs and asserts, in **809 checks**:

* every header matches the spec exactly, character for character;
* row counts 16 / 40 / 80 / 6 / 18;
* `forecast_date`, `anchor_date`, `days_from_anchor`, `horizon_date` are **identical across all
  three horizon-bearing CSVs** and equal to `{2026-10-20, 2026-10-18, (7,14,21,28),
  (10-25, 11-01, 11-08, 11-15)}`; `current_week_ending = 2026-10-18` throughout 3.5;
* interval ordering `lo90 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` in every quantile row of
  Numbers, Underreporting and Late reporting;
* **Numbers**: non-negative integers; cumulative ≥ anchor and non-decreasing across horizons at
  every quantile; `+1` cumulative `=` anchor `+` `+1` new at all 19 levels for both metrics;
  the 90 % width of `new` strictly widens with horizon for both metrics;
* **Turning points**: `continued_trend + any_substantial_change = 1` and
  `any_substantial_change = plateau + peak_decline + reacceleration` for all 8 metric×horizon
  cells; probabilities in [0,1] written to exactly 2 dp;
* **Spillover**: 3 dp; non-decreasing in the horizon for all 10 rows × 2 events;
  `local_transmission ≤ imported_case` in all 80 cells; `max_i p_i ≤ ANY ≤ min(1, Σ_i p_i)` at
  all 4 horizons for both events;
* **Underreporting**: `underreporting_rate[i] = 1 − reporting_rate[18−i]` and
  `underreporting_factor[i] = 1/reporting_rate[18−i]` at all 19 levels for both metrics, within
  the published rounding;
* **Late reporting**: fractions in [0,1]; `still_unreported` non-increasing in k and
  ≤ `unreported_this_week` at every quantile level; the median identity within 0.02.

The model script additionally asserts, during the run, the `+1` cumulative identity, that
`HL ≤ H` for every neighbour and path (so `local ≤ imported` before rounding), and that the
late-reporting identities hold exactly on every one of the 120 000 scenarios.

Every current-outbreak figure in this file traces to `data/processed/DRC_numerical_data_daily.csv`
or to the in-repo summary JSONs, with the sitrep numbers named; every web input is cited in §1.2
with its URL and date and is used only for method, parameters or external checking.
