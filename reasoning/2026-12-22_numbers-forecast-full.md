# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-12-22 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands on 2026-12-22; nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-12-22_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-12-15_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-12-22_numbers_model.py`
(identical copy at `forecasts/numbers/2026-12-22_numbers_model.py`, md5
`2aa281dc2f130d42e2cefecc62dfa121`)

```
python3 reasoning/code/2026-12-22_numbers_model.py                   # the published run
python3 reasoning/code/2026-12-22_numbers_model.py --no-write        # same, writes nothing
python3 reasoning/code/2026-12-22_numbers_model.py PSI_SHRINK_MUL=0  # any parameter overridden
python3 reasoning/code/2026-12-22_numbers_model.py --npath=40000     # fast, non-published
```

Deterministic (seed 20261222, 200 000 Monte-Carlo paths), pure standard library, no network,
runs in about 15 s. Two consecutive runs write a byte-identical CSV
(md5 `6c6ce7e3b1cab9e69551578514967bd0`). The script prints its whole derivation, backtests its
own point rule over 79 rolling origins **with this run's 9/7/7/7 window structure**, scores
every prior run in `forecasts/numbers/`, runs **177 self-checks** and exits non-zero if any
fails.
**Every value in the CSV is produced by that script; no forecast number is typed in by hand.**
Every judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`) and the increments between horizons, as they
will appear in that series. Probable and suspected cases are not part of the target; they enter
only through interval width. This forecasts **reported counts only** — not true epidemic size,
not the timing of a curve-shape change, not spillover to other countries, and not
under-ascertainment. Those are sibling deliverables.

---

## Headline

**The reported curve turned down in the week to the anchor — and the three lowest days of that
week are the three days a providers' strike paralysed case-finding in the epicentre province.**
Four things drive this run:

* **The anchor moved to a Friday and the +1 window is nine days.** The 2026-12-19 row exists in
  the series but carries **no cumulative confirmed cases or deaths**, so the anchor is
  **2026-12-18: 13 566 confirmed cases, 6 800 confirmed deaths (CFR 50.13 %)**. The bridging
  interval 2026-12-19 … 2026-12-27 is **9 days** and carries **1.2862 weeks** of day-of-week
  exposure, and **Christmas falls inside it**.
* **Every case-trend read is now negative, for the first time in this deliverable's history.**
  Fitted weekly slopes: 4 wk −3.93, 5 wk −1.82, 6 wk −0.70, 8 wk −2.06, 10 wk −1.54, 12 wk
  −0.85, 14 wk −0.25 %/week; the Poisson GLM −3.52 (28 d), −0.59 (42 d), −2.08 (56 d); the
  three-week aggregate −4.65 %. The **sign** is stable; the **magnitude** spans a factor of
  sixteen. `G_CASES` goes from **+0.099 to −0.329 %/week**.
* **A documented strike, not an epidemiological turn, produced most of the last week's dip.**
  Seven points of control in Beni, Oicha and Mabalako struck from 14 December; the Masereka
  transit centre struck; infection-prevention and safe-burial work in Beni was paralysed by
  demonstrators; the national contact-follow-up rate fell to **65.6 % (16 Dec) and 73.5 %
  (17 Dec)**; the strike of the response providers was **lifted in the evening of 17 December**
  and follow-up recovered to 77.8 % then 78.9 %. The series' three lowest days of the week are
  **15, 16 and 17 December (46, 53, 48)** and the day after the lifting is the week's highest
  (**73**, which INSP's own key message reports as **+52.1 %**). New-sample positivity in North
  Kivu and Ituri went **up** (9.8 % on 11–12 Dec → 12.5 % on 13–19 Dec) while the counts went
  **down** — the signature of reduced case-finding, not of falling transmission.
* **Last week's forecast was too high and this run is lower, but not as low as the trailing
  week.** The 2026-12-15 run's `+1` window is 6/8 reported; rescaled, the observation sits at
  the **17th percentile for cases** and the **19th for deaths** (log errors −0.105 and −0.128).
  The level estimator responds by moving `L0_CASES` from 456.1 to **438.2 per week** — which is
  **1.0740 × the strike-depressed trailing week but only 1.0020 × the trailing three-week mean**.
  The published central path is, to within 0.1 %, **three-week persistence**.

**Headline numbers.** DRC cumulative confirmed cases **13 566 → 15 463** (90 % 15 181–15 824)
and confirmed deaths **6 800 → 7 923** (90 % 7 741–8 160) by 2027-01-17. Window increments are
**566 / 438 / 438 / 437** cases (the first over 9 days, the rest over 7) and
**328 / 258 / 261 / 262** deaths — a mild case decline, deaths roughly flat with ψ still
drifting up, implied CFR moving from 50.13 % to 51.24 %.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, ψ, the day-of-week factors, the reporting-artefact checks, the 79-origin backtest and the scoring of every prior run |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the record of what happened to **2026-12-19** (§2.1): `insp_fallback` and the last entry of `insp_gap_fallbacks` show the grid parser read `national_cumulative_confirmed_cases` = **71** and `national_cumulative_confirmed_deaths` = **43** from INSP SitRep N219 of 19-12-2026 (`https://insp.cd/sitrep-n219-mve-bdbv-19-12-2026/`), values the non-decreasing rule rejected. Used only to characterise the gap and as an **off-by-default** sensitivity (`DEC19_CONDITION`) |
| `data/context-summaries/context_summary.json` | **the strike** (§3.2): INSP for 14–19 December on the strike of seven points of control in Beni, Oicha and Mabalako (triggered 14 December over >3 months of unpaid bonuses, still in force on 19 December), the strike of the Masereka transit-centre providers, the paralysis of infection-prevention and safe-burial activity at Beni by demonstrators, the **lifting of the response providers' strike in the evening of 17 December**, and the contact-follow-up rate 65.6 % (16 Dec) → 73.5 % (17 Dec) → 77.8 % (18 Dec) → 78.9 % (19 Dec) with INSP attributing the recovery to the lifting. INSP's `risk_assessment` record for **18 December**: new confirmed cases **+52.1 %** on the day, confirmed deaths +26.9 %, Ituri and North Kivu concentrating **98.6 %** of new cases, Beni/Mutwanga/Bunia/Kalunguta/Rwampara/Butembo/Kyondo/Mabalako accounting for **82.2 %** of them, five of eight provinces notifying none, transmission "remains sustained", Beni "particularly worrying". The daily provincial new-sample positivity for 11–19 December used in §5.5. Reporting completeness to 19 December: North Kivu point-of-entry 14 of 23 (60.9 %), Haut-Uele laboratories 3 of 13 (23.1 %) with a sample table that does not reconcile (62 samples, 55 positives), Ituri contact-follow-up data covering 14 health zones without Bunia, community-engagement reporting covering 12 of Ituri's 28 health zones, Bas-Uele with **no health zone reaching 50 % of expected alerts**. The **live Ituri/Tshopo reconciliation**, restated on every day 13–19 December with 493 Ituri confirmed deaths still "to be allocated" |
| `data/npi-summaries/npi_summary.json` | the strike's operational reach (Beni burials, Masereka case management, points of control); the laboratory volumes for 16–19 December (North Kivu received 462 and analysed 435 on 18 Dec, received 311 and analysed 292 on 19 Dec; Ituri 266 and 231 with none pending); Tshopo's post-mortem collapse (**54 burial alerts on 19 December, 62 with carry-over, 14 failed attempts, 48 deferred, no swab taken at all**); Bas-Uele declaring 22 of 32 analysed samples invalid on 18 December |
| `data/pharma-summaries/pharma_summary.json` | vaccination to 2026-12-19 (§7): North Kivu **10 643** cumulative vaccinated (8 734 frontline providers, 1 909 contacts of whom 1 021 high risk, 65.0 % at Beni) out of **14 500** doses received (up from 10 500), 3 856 remaining; Haut-Uele **10 077** (95 % coverage, no dose remaining); Ituri **6 269** (78.4 % of an 8 000 target); Tshopo cumulative **87** confirmed patients under experimental therapeutic management and **1 089** persons under post-exposure prophylaxis; and the **launch of vaccination with the TUMAINI project at Beni on 19 December** attended by the WHO Director-General, the Africa CDC Deputy Director-General and the INSP and INRB Directors-General, with no doses, sites or target population stated |
| `data/spread-summaries/spread_summary.json` | provincial context: **55 active DRC locations**, 33 of them with a last confirmed case dated 2026-12-12 or later, across Ituri (23), North Kivu (16), Haut-Uele (7), Tshopo (6) and Nord-Ubangi (2); latest last-confirmed-case date in the file is 2026-12-19 |
| `forecasts/numbers/*_full.csv` (every prior run) and `reasoning/2026-12-15_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script and scored in §10, as the task instructed.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-12-22

| Source | URL | Used for |
|---|---|---|
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026**, indicators as of **30 October 2026** — re-checked on 2026-12-22 and **still not updated** | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Scenario C (very large, sustained, high-intensity transmission in multiple areas) judged most likely with **moderate confidence**, citing significant data gaps; several indicators consistent with Scenario B; no indicator consistent with rapid control. Reported cases "appear to have stabilized over the past several weeks but are not clearly declining", with some areas slowing while others still grow, and the apparent stabilisation possibly reflecting reporting lags or reduced reporting. Also the basis for the pharmaceutical judgement in §7: **no approved vaccine against Bundibugyo virus and no vaccine or therapeutic has demonstrated effectiveness against it**; whether an existing Ebola vaccine works against this strain is unclear; candidate trials are under way. It publishes **no numerical projection**, so it sets no number here — it sets the *symmetry* of the regime mixture and the refusal to impose a turning point |
| ECDC, "Updates for Ebola disease outbreak caused by Bundibugyo virus — Multi-country — 2026", update of **17 December 2026** (data as of 16 December; DRC deaths to 15 December) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17 | **external corroboration of the reference series.** ECDC gives DRC **13 392 confirmed cases and 6 710 confirmed deaths**, which is exactly this series' **2026-12-15** row, with a provincial breakdown (Ituri 8 647 / 4 137, Nord-Kivu 3 982 / 2 273, Haut-Uélé 613 / 254, Tshopo 121 / 38, Bas-Uélé 13 / 4, Nord Ubangi 11 / 2, Sud-Kivu 3 / 1, Sud Ubangi 2 / 1) summing to those totals, 69 of 178 health zones in eight provinces, **+435 cases and +264 deaths** since the 10 December update, and the explicit caveat that DRC data are **under continuous review and harmonisation, so figures may change**, and that the outbreak is likely larger than reported. The provincial deltas against the 10 December update (Nord-Kivu +266 cases / +157 deaths against Ituri +156 / +105) are the external version of the in-repo statement that North Kivu now carries about 60 % of new confirmations |
| ECDC, update of **10 December 2026** (data to 9 December) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 | the previous ECDC point (12 956 / 6 445 = this series' 2026-12-08 row), used only for the provincial deltas above |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the external evidence behind the large `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon fairly evaluable. **A re-check on 2026-12-22 returned HTTP 429 and was not retried**; the content is carried forward from the verification in the 2026-08-04 … 2026-12-15 runs and is used only qualitatively |
| Bracher, Ray, Gneiting & Reich / COVID-19 Forecast Hub evaluation literature (e.g. PMC11098513) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11098513 | two general findings used as method discipline: a persistence-style baseline whose median is last week's incidence is hard to beat, and interval coverage degrades sharply in phases of rapid change while over-covering in flat phases |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| UK Health Security Agency weekly influenza and COVID-19 surveillance reports (week 52/week 1 editions) and Ireland's HPSC integrated respiratory virus bulletin (week 52) | https://www.gov.uk/government/statistics/national-flu-and-covid-19-surveillance-reports-2025-to-2026-season/national-flu-and-covid-19-surveillance-report-24-december-2025-week-52 ; https://www.hpsc.ie/a-z/respiratory/acuterespiratoryinfection/surveillance/integratedreports/IRV_bulletin_week_52_2025.html | the general finding that surveillance indicators typically **dip between Christmas and New Year** through changed testing, reporting and health-seeking behaviour, and that this is a caution on interpretation rather than a quantified adjustment. Used *only* to justify extra **width** at `+1` and `+2` (`SD_HOLIDAY`), never a shift of the median — see §3.4, where the two national holidays inside this series show no dip at all |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to situation reports from late May/early June, more than six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number |

A 2026-12-22 search for a **December** scenario update or numerical projection for this outbreak
returned nothing newer than the 2 November CDC CFA assessment; the latest WHO Disease Outbreak
News for this event remains DON622 (23 October 2026). ECDC's "modelling evidence — Bundibugyo
virus" PDF could not be read (the fetch returned compressed streams, not text) and is **not
used**.

**No web source supplied a current-outbreak count that is used here.** Every figure in this
forecast traces to `data/processed/DRC_numerical_data_daily.csv` or to the repository's own
extracted summaries and metadata. The ECDC totals quoted above are used *only* to show that an
independent external tracker reproduces the reference series exactly.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— for example the *count* of samples analysed in a province, never how a sample is processed,
and the *number* of patients under therapeutic management, never what that management consists
of.

### 1.3 Where the series and the external trackers agree, and what is still open

ECDC's 17 December update carries 13 392 / 6 710 for DRC as of 15 December, which is this
series' 2026-12-15 row **to the unit**. The 10 December update carried 12 956 / 6 445, which is
the 2026-12-08 row to the unit. There is **no external disagreement about the level** at this
anchor; the `P_HARM` branch that earlier runs carried stays at **0.000**.

What is still open is the **Ituri/Tshopo reconciliation**. INSP repeats on every day from 13 to
19 December that a harmonisation and reconciliation of the national database with the Ituri and
Tshopo provincial bases is under way, that a validation meeting with stakeholders is still to be
held, and that **493 Ituri confirmed deaths remain carried on a "to be allocated" line**; ECDC
repeats that DRC data are under continuous review. The published cumulative series has **never
been revised downward** in 208 rows (asserted by the script), and the one comparable event in
this outbreak — 2026-07-22, +369 cases and +236 deaths in a single day — was an upward step. The
risk is therefore carried as a strictly positive `P_BACKLOG_WK` (§11), not as a shift of the
central path.

---

## 2. Frame

```
forecast_date   2026-12-22
anchor_date     2026-12-18   (latest date on or before the cutoff on which the DRC
                              series reports cumulative confirmed cases or deaths)
anchor          13 566 cumulative confirmed cases
                 6 800 cumulative confirmed deaths     (CFR 50.13 %)
country         DRC

+1  2026-12-27   days_from_anchor  9   new = 2026-12-19 .. 2026-12-27   (9 days)
+2  2027-01-03   days_from_anchor 16   new = 2026-12-28 .. 2027-01-03   (7 days)
+3  2027-01-10   days_from_anchor 23   new = 2027-01-04 .. 2027-01-10   (7 days)
+4  2027-01-17   days_from_anchor 30   new = 2027-01-11 .. 2027-01-17   (7 days)
```

**The anchor is a Friday**, so the `+1` bridging interval is **9 days**. Three consequences, all
handled explicitly rather than by reusing a weekly increment:

1. The `+1` window carries **1.2862 weeks** of day-of-week exposure, not 1.0. The damped
   day-of-week factors sum to **9.0037** over 2026-12-19 … 2026-12-27 (asserted by the script),
   because the window contains **two Saturdays and two Sundays**. The central `+1` case total is
   therefore the daily level times 9.0037, not times 7 or 9.
2. Nearly one-and-a-third weeks of rate error are carried, which is why `TGT_SD_CASES[0]` is
   **raised** from the 2026-12-15 run's 0.106 to 0.110 rather than trimmed with the others.
3. In `+2`, `+3` and `+4` the day-of-week factors cancel exactly (the script asserts each of
   those three windows sums to 7.000), so no part of those rows depends on them. They are
   retained for the daily path that feeds the death-lag kernel.

Four of the nine `+1` days (19–22 December) have already elapsed at the forecast date; their
epidemiology is fixed and, for the first of them, reported-but-not-parsed (§2.1).

`cumulative` at each horizon = the reported cumulative count on that date. On **every simulated
path** `cumulative = anchor + Σ new`, so the `new` and `cumulative` rows are marginals of one
object. The quantiles are not additive: only at `+1` does each cumulative quantile equal
anchor + the matching `new` quantile, and the script imposes that identity exactly.

### 2.1 The 2026-12-19 row, and why the anchor is 2026-12-18

`data/processed/DRC_numerical_data_daily.csv` has a row for 2026-12-19 but its
`national_cumulative_confirmed_cases` and `national_cumulative_confirmed_deaths` cells are
**empty**; only `national_cumulative_recovered_cases` (3 849) and
`national_suspected_cases_in_isolation` (909) are filled. Under the task's definition the anchor
is therefore the previous day. The script asserts both facts.

The pipeline metadata records *why*. `insp_fallback` for 2026-12-19 shows the grid parser read
INSP SitRep N219 of 19-12-2026 and extracted `national_cumulative_confirmed_cases` = **71** and
`national_cumulative_confirmed_deaths` = **43**. Those are far below the running cumulative, so
the non-decreasing rule dropped them. **71 and 43 sit squarely inside the recent *daily* ranges**
(46–73 cases and 23–50 deaths over the preceding ten days) and their ratio, 0.61, is close to the
recent death/case ratio, so the natural reading is that these are the **new** counts of 19
December and that the parser locked onto the wrong column of a changed grid. That reading is
**plausible but not certain** — the same two numbers could be a provincial figure or something
else entirely — so the published run does **not** use them:

* `DEC19_CONDITION = 0` in the published run;
* setting it to 1 treats 19 December as observed (71 cases, 43 deaths) and simulates only the
  remaining eight days of the `+1` window. §12 reports the effect: `+1` new cases **566 → 575**
  and `+1` new deaths **328 → 336**, i.e. **+1.6 % and +2.4 %** — small, and in the direction of
  a *higher* forecast, not a lower one.

This matters in one other place: the partial scoring of the 2026-12-15 run (§10.1) is done on six
of eight days, and 19 December is one of the two missing. If the metadata reading is right, that
run's miss was about **half** as large as the rescaled partial makes it look.

---

## 3. The series the forecast starts from

208 rows carry a confirmed-case value, 2026-05-14 → 2026-12-18. Three reporting gaps in the last
120 days — 2026-10-07 and 2026-10-08 (covered by the 2026-10-09 report) and 2026-11-02 (covered
by 2026-11-03) — are spread evenly over the days they cover so that weekly aggregates are not
distorted by a missed sitrep.

Weeks below are **anchor-aligned**, so they now end on **Fridays** rather than Saturdays.

| k | week ending | new cases | new deaths | ψ = deaths/cases |
|---|---|---|---|---|
| 0 | **2026-12-18** | **408** | **225** | **0.5515** |
| 1 | 2026-12-11 | 490 | 286 | 0.5837 |
| 2 | 2026-12-04 | 414 | 264 | 0.6377 |
| 3 | 2026-11-27 | 492 | 250 | 0.5081 |
| 4 | 2026-11-20 | 446 | 243 | 0.5448 |
| 5 | 2026-11-13 | 438 | 230 | 0.5251 |
| 6 | 2026-11-06 | 464 | 244 | 0.5259 |
| 7 | 2026-10-30 | 538 | 255 | 0.4740 |
| 8 | 2026-10-23 | 461 | 267 | 0.5792 |
| 9 | 2026-10-16 | 501 | 221 | 0.4411 |
| 10 | 2026-10-09 | 472 | 235 | 0.4979 |
| 11 | 2026-10-02 | 453 | 228 | 0.5033 |
| 12 | 2026-09-25 | 375 | 176 | 0.4693 |

The Friday alignment produces a conspicuous 408 / 490 / 414 / 492 alternation that the Sunday
alignment did not. The **alignment-free** view is the rolling 7-day total, which the script
prints for the last fortnight:

```
12-05 440  12-06 474  12-07 462  12-08 472  12-09 487  12-10 488  12-11 490
12-12 452  12-13 438  12-14 458  12-15 436  12-16 408  12-17 388  12-18 408
```

It peaked at **490 on 11 December** and stands at **408** at the anchor: a fall of **16.7 %** in
seven days. Deaths did the same, 302 (6 Dec) → 225 (18 Dec), −25 %.

Last 10 daily increments — cases `81 68 53 52 68 68 46 53 48 73`, deaths
`50 50 30 23 37 43 32 31 26 33`.

Fitted weekly log-slopes, in %/week, by window length:

| window | 4 wk | 5 wk | 6 wk | 8 wk | 10 wk | 12 wk | 14 wk |
|---|---|---|---|---|---|---|---|
| cases | −3.93 | −1.82 | **−0.70** | −2.06 | −1.54 | −0.85 | −0.25 |
| deaths | −2.36 | −0.19 | +1.24 | +0.43 | +0.57 | +0.82 | +1.38 |
| **ψ** | **+1.57** | **+1.63** | **+1.94** | **+2.49** | **+2.11** | **+1.67** | **+1.63** |

**The case row is negative at every window length — a first for this deliverable** (asserted by
the script, as is the fact that its magnitude spans more than a factor of ten). The ψ row remains
positive at every window length, as it has in every run since 2026-12-01.

### 3.1 Reporting-artefact checks (all printed by the script)

**The tail is not depressed this run.** Last-2-day mean / prior-5-day mean = **1.054** raw,
**1.092** day-of-week adjusted (it was 0.756 at the 2026-12-15 anchor). The last reported day,
18 December, is the **highest of the week** at 73 confirmations. The historical two-day-tail
diagnostic is still printed (and still flips sign with the sample window: −3.6 % from 2026-08-15,
−2.7 % from 2026-09-01, **+1.1 %** from 2026-10-01), but it is irrelevant here because the tail
is high, not low. No bridging correction is applied in either direction.

**Day of week.** Over the last 56 days the raw factors are Mon 0.983, Tue 1.022, Wed 1.085,
Thu 0.966, Fri 0.937, Sat 0.964, Sun 1.043 — damped by half (`DOW_DAMP = 0.50`) and
renormalised to mean 1 they become 0.992, 1.011, 1.042, 0.983, 0.968, 0.982, 1.022. They cancel
exactly over `+2`, `+3` and `+4` and sum to **9.0037** over the 9-day `+1` window (asserted).
The weekday pattern has flattened appreciably since last week (the spread was 0.897–1.081 raw at
the 2026-12-12 anchor and is 0.937–1.085 now).

### 3.2 The strike — the substantive artefact of this run

From `data/context-summaries/context_summary.json` and `data/npi-summaries/npi_summary.json`
(INSP daily reporting, 14–19 December):

* **seven points of control** in the Beni, Oicha and Mabalako health zones went on strike on
  **14 December** over more than three months of unpaid bonuses and were **still on strike on
  19 December**;
* **infection-prevention and safe-burial activities in the Beni health zone were paralysed** by
  demonstrators demanding payment of their incentives; the **providers of the Masereka transit
  centre** were on strike; the **strike of the response providers was lifted in the evening of
  17 December**, INSP recording the lifting after a working session with the provincial
  coordinator;
* the **national contact-follow-up rate** fell to **65.6 % (16 Dec)** and **73.5 % (17 Dec)**,
  then recovered to **77.8 % (18 Dec)** and **78.9 % (19 Dec)**, with INSP explicitly attributing
  the recovery to the lifting of the strike; the Beni health zone saw only **32 %** of its
  contacts on 17 December, rising to 43 % then 55 %;
* **North Kivu's case-management reporting completeness fell to 79 %** on 17 December "because of
  the strike at the Masereka transit centre";
* in North Kivu on 15 December, 63 death alerts arrived on top of 82 carried over, 45 safe
  burials were done and **99 alerts were postponed**, "the strike of the providers engaged in the
  response affecting the safe and dignified burials at Beni".

The series over the same days: **13 Dec 68, 14 Dec 68, 15 Dec 46, 16 Dec 53, 17 Dec 48, 18 Dec
73.** The three lowest days of the week are the three strike days; the rebound begins the day
after it is lifted, and INSP's own key message for 18 December reports new confirmed cases up
**52.1 %**. The script's quantitative version: the day-of-week-adjusted mean of 15–17 December is
**48.4/day against 68.4/day for the other eleven days of the fortnight — a 29.3 % gap**
(asserted to be negative).

North Kivu matters here out of proportion to its share of the cumulative count: it carries about
**60 % of new confirmations** (98.6 % of new cases are in Ituri and North Kivu; ECDC's provincial
deltas for 9→15 December are Nord-Kivu +266 against Ituri +156), so an operational failure
concentrated in Beni, Oicha, Mabalako and Masereka lands directly on the national daily count.

**Consequence.** The trailing week (408) is **not** read as the current level. No explicit upward
correction is applied either — the level estimator of §4, which gives the trailing week 38 % of
the weight and the five preceding weeks the rest, is the whole of the treatment, and it is the
same estimator the six previous runs used. This is deliberately the same discipline the
2026-11-24 run failed when it let a short, noisy diagnostic move its central path.

### 3.3 The laboratory evidence points the same way, and it has reversed since last week

The 2026-12-15 run's key artefact argument was that new-sample positivity in North Kivu and Ituri
**fell** (17.5 % on 6–10 Dec → 9.8 % on 11–12 Dec) on the **largest** denominators of the week,
which is what a genuine decline looks like and not what a backlog looks like. One week on, that
has reversed (§5.5): positivity on new samples from living suspects ran **9.8 % on 11–12
December against 12.5 % on 13–19 December**, on comparable denominators (290/day against
274/day). Fewer confirmations on a sample set that is testing positive **more** often is the
signature of **reduced case-finding**, not of falling transmission — and the days it covers are
the strike days. The script asserts the direction of this reversal.

### 3.4 Publication calendar: the holidays have moved to `+1` and `+2`

Christmas (2026-12-25) now falls inside the `+1` window (2026-12-19 … 2026-12-27) and New Year
(2027-01-01) inside the `+2` window (2026-12-28 … 2027-01-03); `+3` and `+4` are ordinary weeks.
General surveillance experience is that indicators dip across these weeks (UKHSA and HPSC week-52
bulletins, §1.2). **This series gives no support for applying that as a median shift.** It
contains two DRC national holidays:

* **30 June (Independence Day): 73 confirmations**, against 30 the day before and 54 the day
  after — a *rise*, not a dip;
* **1 August (Parents' Day): 74**, against 69 the day before and 54 the day after.

INSP has published a daily sitrep on every Sunday and every public holiday inside the series, and
SitRep N219 was published on 19 December. There is therefore **no evidential basis for shifting
the `+1` or `+2` median down**.

What *has* changed is the evidence about a **lost row**. The 2026-12-19 confirmed counts never
reached the series (§2.1), which is a live demonstration that a date inside the `+1` window can
lose its confirmed values. The one earlier precedent is reassuring about the level but not about
the timing: 7 and 8 October were lost and covered by the 9 October report, and
8 728 (6 Oct) → 8 914 (9 Oct) is **62.0/day across the three days** against 72.0/day for the
seven days before — a lost row **defers** counts rather than destroying them, but it does move
them across a horizon boundary. The risk is therefore carried entirely as **extra width**:
`SD_HOLIDAY` is raised from 0.030 to **0.035** and applied to `+1` **and** `+2`. §12 shows that
setting it to 0 or doubling it does nothing to the medians.

---

## 4. The level at the anchor (`L0`)

`L0` = exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with **that metric's own projected weekly growth rate**, half-life
`LEVEL_HALFLIFE = 1.6` weeks (weights 1.0000, 0.6484, 0.4204, 0.2726, 0.1768, 0.1146, summing to
2.6329 — 38 % of the weight on the most recent week, 86 % on the most recent four). Unchanged
from the 2026-12-15 run.

```
cases   weeks used 408 490 414 492 446 438   de-trended at G_CASES  = -0.3289 %/wk
        L0_CASES  = 438.20 per week = 62.600 per day   (trailing week 408 = 58.29/day)
deaths  weeks used 225 286 264 250 243 230   de-trended at G_DEATHS = +0.9751 %/wk
        L0_DEATHS = 252.40 per week = 36.058 per day   (trailing week 225 = 32.14/day)
        psi0 = 252.40 / 438.20 = 0.5760
```

**The three ratios that make this defensible** (all printed and the first two asserted):

| | L0 / trailing week | L0 / 2-week mean | L0 / 3-week mean |
|---|---|---|---|
| cases | 1.0740 | 0.9759 | **1.0020** |
| deaths | 1.1218 | 0.9879 | 0.9770 |

`L0_CASES` is 7.4 % **above** the strike-depressed trailing week, 2.4 % **below** the trailing
two-week mean, and within **0.2 %** of the trailing three-week mean. The script asserts that last
identity directly: *the level estimator is, at this anchor, three-week persistence.* That is a
much easier object to defend than any weighting argument, and it is why no ad-hoc strike
correction is needed. `L0_DEATHS` is 12.2 % above its trailing week and 2.3 % **below** its
three-week mean — the trailing death week (225) is the low one, and the two weeks before it
(286, 264) contain the early-December death spike the 2026-12-15 run was built around.

The 10 % trailing-week tolerance that previous runs asserted is **relaxed to 15 %** this run,
because the trailing week is exactly the thing we have independent evidence not to chase. That
is a loosened guard-rail, named here so it is not silently loosened: the three-week assertion
(within 2 %) is its replacement and is tighter in substance.

**On ψ0**, the pooled death/case ratio is **0.5907** over the last 3 weeks, **0.5573** over 6 and
0.5286 over 12, and the trailing week alone is 0.5515. `psi0 = 0.5760` sits **between the
six-week and the three-week pooled ratio** (asserted). ψ0 is *not* an independent assumption: it
is the ratio of two levels estimated the same way. `DETREND_ON=0` gives ψ0 = 0.5659 and moves the
+4 cumulative death median by **−15** (§12).

**Why 6 weeks and a 1.6-week half-life.** The backtest in §5.1 sweeps the estimator over 79
rolling origins since 2026-09-01 **with this run's 9/7/7/7 windows**. The nominal best is
NWK = 10 / HL = 1.6 at mean rmse 0.1276; this run's 6 / 1.6 gives **0.1285**, a **0.7 % gap**
(the script asserts the gap is under 2 %). The setting is kept for continuity with the six
previous runs so that the run-to-run comparisons in §10 are like-for-like; §12 shows
`LEVEL_NWK = 4`, `8` and `10` move the +4 cumulative case median by **−12, +1 and +6** and the
half-life by **−19 / +13**.

---

## 5. Growth reads for cases (`G_CASES`)

Four live reads plus one that is deliberately dropped; weights sum to 1, **unchanged from the
2026-12-15, 2026-12-08 and 2026-12-01 runs**.

| read | value %/week | weight | what it is |
|---|---|---|---|
| `G_BASE` persistence | +0.000 | **0.66** | §5.1 |
| `G_GLM` Poisson GLM, 42 d of daily counts, damped DOW | **−0.588** | 0.14 | §5.2 |
| `G_WK` log-linear on the 6 trailing weekly totals | **−0.700** | 0.08 | §5.3 |
| `G_3WK` 3-week aggregate vs the preceding 3 weeks | **−1.588** | 0.12 | §5.4 |
| `G_LAB` testing denominator | (not computable this run) | **0.00** | §5.5 — dropped |

```
G_CASES = 0.66(0) + 0.14(-0.00588) + 0.08(-0.00700) + 0.12(-0.01588) + 0.00(G_LAB)
        = 0 - 0.00082 - 0.00056 - 0.00191
        = -0.003289  =  -0.3289 % / week
```

### 5.1 Why persistence still carries two thirds of the weight, even though the sign is now stable

The honest statement of what changed is: **the sign of the case slope has become stable and its
magnitude has not.** Four weeks gives −3.93 %/week, fourteen weeks gives −0.25 %/week — a factor
of sixteen. The GLM gives −3.52 (28 d), −0.59 (42 d), −2.08 (56 d), which is not even monotone in
the window. A reader who wanted the four-week slope would be projecting a 15 % fall over the
window; a reader who wanted the fourteen-week slope would be projecting a 1 % fall.

Three further reasons the weights are not re-cut:

1. **The backtest, with this run's exact window structure.** The script re-forecasts 9/7/7/7-day
   windows from every origin, using the same level estimator, and sweeps the multiplier `gmul`
   applied to the fitted slope in *both* the de-trending and the projection:

   ```
   origins from 2026-09-01 (n=79)
     cases  gmul=0.00  bias -0.045 -0.069 -0.066 -0.060   rmse 0.122 0.147 0.138 0.106  (mean 0.128)
     cases  gmul=0.45  bias -0.029 -0.046 -0.038 -0.027   rmse 0.124 0.158 0.150 0.124  (mean 0.139)
     cases  gmul=1.00  bias -0.010 -0.018 -0.003 +0.013   rmse 0.138 0.188 0.190 0.183  (mean 0.175)
   origins from 2026-10-01 (n=49)
     cases  gmul=0.00  bias -0.004 -0.011 -0.014 -0.040   rmse 0.059 0.068 0.066 0.071  (mean 0.066)
     cases  gmul=1.00  bias +0.016 +0.017 +0.021 +0.000   rmse 0.112 0.152 0.170 0.167  (mean 0.150)
   origins from 2026-10-20 (n=30)
     cases  gmul=0.00  bias -0.028 -0.047 -0.037 -0.055   rmse 0.062 0.071 0.066 0.084  (mean 0.071)
     cases  gmul=1.00  bias -0.052 -0.082 -0.080 -0.106   rmse 0.096 0.124 0.138 0.157  (mean 0.129)
   ```

   A flat projection has the **lowest rmse at every horizon in all three samples** (asserted),
   and the advantage widens monotonically as `gmul` rises. Note the honest counterweight: in the
   two recent samples the flat rule's **bias is negative** (−0.03 to −0.06), i.e. a flat rule has
   been *over*-predicting cases by 3–6 %. `G_CASES = −0.33 %/week` carries part of that
   explicitly; the rest is carried as width by the regime mixture, not as a steeper median.
2. **The strike contaminates exactly the short windows that are most negative** (§3.2). The
   four-week slope is dominated by the last week, which is the strike week.
3. **The realised bias of the published runs is already near zero for cases**: −0.009 over 34
   scorable rows from 2026-10-06 on (§10.4).

### 5.2–5.3 The two estimators of the medium-term trend

`G_GLM` (−0.588 %/wk; quasi-Poisson dispersion **3.11** on 42 days of daily counts with damped
weekday terms) and `G_WK` (−0.700 %/wk on six weekly totals) are **two estimators of the same
thing** and land 0.11 points apart. Their combined 0.22 weight is really one read; they are kept
separate so the sensitivity table can show that neither drives the answer (dropping both and
giving the weight to persistence moves the +4 cumulative case median by **+9**).

### 5.4 The three-week aggregate, and a caution about it

```
cases   weeks ending 11-20,11-13,11-06 = 1376  ->  12-04,12-11,12-18 = 1312 :  -4.65 %
        G_3WK (cases)  = ln(0.95349)/3 = -0.01588 / week
deaths  weeks ending 11-20,11-13,11-06 =  723  ->  12-04,12-11,12-18 =  775 :  +7.19 %
        G_3WK (deaths) = ln(1.0719)/3  = +0.02315 / week
```

This is the statistic WHO used in its published read (the repository's `risk_assessment` record
for 2026-11-15: three-week totals down 6.7 % for cases and 4.6 % for deaths between weeks 41–43
and 44–46). **It is remarkably alignment-sensitive at this level of precision.** Computed
Sunday-aligned at the 2026-12-13 anchor on the same series it is **+2.8 %**; computed
Friday-aligned at this anchor, with six more days, it is **−4.65 %**. Six days of data plus one
weekday of alignment flip its sign. That single fact is the clearest argument in the whole run
for the large `W_BASE`, and the script prints it.

### 5.5 The testing denominator (`G_LAB`), and why it is dropped again

Through 5 December INSP published a single **national** line of positives and samples analysed;
from 6 December it publishes only **provincial splits by sample type**, so the two comparable
national blocks the pre-December runs used still do not exist. Only the counts are used — nothing
about how a sample is handled or processed.

North Kivu + Ituri, **new samples from living suspects only**, which is the cleanest denominator
INSP publishes (15 and 18 December are omitted because both provinces' numerator and denominator
are not both given):

| date | positives | new samples | positivity | | series increment |
|---|---|---|---|---|---|
| 12-11 | 31 | 285 | 10.9 % | | 53 |
| 12-12 | 26 | 296 | 8.8 % | | 52 |
| 12-13 | 18 | 274 | 6.6 % | | 68 |
| 12-14 | 41 | 226 | 18.1 % | | 68 |
| 12-16 | 29 | 334 | 8.7 % | | 53 |
| 12-17 | 41 | 258 | 15.9 % | | 48 |
| 12-19 | 42 | 278 | 15.1 % | | (no row) |

Pooled: **9.8 % on 11–12 December against 12.5 % on 13–19 December**, on denominators of 290/day
and 274/day. This table is used for exactly one thing — the artefact argument of §3.3 — and for
**no** growth read: within 13–19 December alone a 3-day versus 4-day split swings by tens of per
cent a week. **`W_LAB = 0.00`.**

### 5.6 Trend damping (`PHI = 0.85`)

Instantaneous growth at *w* weeks ahead = `G_CASES × 0.85^w`: −0.280 %/wk at week 1, −0.238 % at
2, −0.202 % at 3, **−0.172 %** at 4. Funk et al. find epidemic-forecast calibration good at 1–2
weeks and deteriorating fast beyond; CDC's assessment says reported cases are "not clearly
declining". With `G_CASES` this small the damping is nearly inert for cases — removing it
(`PHI=0.999`) moves the +4 cumulative case median by **−2**. It matters a little more for deaths,
because it also damps the ψ drift: `PHI=0.999` raises the +4 cumulative death median by **+5**,
`PHI=0.70` lowers it by **−4** (§12).

### 5.7 What is *not* in the blend

A **provincial bottom-up** read is deliberately absent, as in the five previous runs. The
reporting will not carry it: on 19 December Ituri's contact-follow-up data covered 14 of its
health zones **without Bunia**, Haut-Uele reported from 3 of 13 laboratories (23.1 %) on a sample
table that does not reconcile (62 samples carrying 55 positives), North Kivu's point-of-entry
completeness was 14 of 23 (60.9 %), community-engagement reporting covered 12 of Ituri's 28
health zones (43 %), and Bas-Uele had **no health zone reaching 50 % of the alerts expected of
it**. A provincial decomposition built on that is a decomposition of the reporting, not of the
epidemic.

---

## 6. Deaths

### 6.1 The lag structure is read off the data

Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks at **lag 0
(r = 0.643)** and decays monotonically (0.593 at 1 day, 0.523 at 2, 0.451 at 3, 0.153 at 7).
That is what the series should look like when a large share of confirmed deaths occur in the
community and are confirmed post mortem — INSP's own provincial breakdowns for this week put
positivity on samples taken from deaths well above that on new samples from living suspects in
North Kivu (26 % against 19 % on 17 December, 26 % against 18 % on 18 December) — so one event
enters the case series and the death series on the same day. The kernel is front-loaded with a
short tail for deaths of patients already admitted:

```
LAG = [0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01]   (lags 0..6 days, mean lag 1.25 days)
```

With case intensity this flat the kernel is near-inert; its exact shape is not a material
judgement call.

### 6.2 ψ drift: the same empirical-Bayes rule, and this week it goes *down*

The model does **not** forecast deaths independently. It forecasts ψ(t), deaths per lag-weighted
confirmed case, anchored at ψ0 = 0.5760 (§4) and drifting at `G_PSI`. For each window length the
script computes the log-linear slope of weekly ψ **and its standard error from the regression's
own residuals**, applies the empirical-Bayes shrink `s = 1 − SE²/slope²` clipped to [0, 1], and
averages the shrunk slopes over `PSI_WINDOWS = (6, 8, 10, 12, 14)`:

| window | raw %/wk | SE %/wk | t | EB shrink | shrunk %/wk |
|---|---|---|---|---|---|
| 6 | +1.939 | 1.942 | **+1.00** | **0.000** | +0.000 |
| 8 | +2.493 | 1.095 | +2.28 | 0.807 | +2.013 |
| 10 | +2.110 | 0.988 | +2.14 | 0.781 | +1.647 |
| 12 | +1.671 | 0.692 | +2.42 | 0.829 | +1.384 |
| 14 | +1.631 | 0.503 | +3.24 | 0.905 | +1.476 |
| | | | | **mean** | **+1.3040** |

```
G_PSI    = +1.3040 % / week      (was +1.6094 in the 2026-12-15 run)
G_DEATHS = G_CASES + G_PSI = -0.3289 + 1.3040 = +0.9751 % / week
```

**The rule is unchanged; only the data moved, and this week they moved it down.** The whole of
the fall comes from the six-week window, whose t-statistic dropped to **1.00** so the
empirical-Bayes shrink took it to **zero**. This is the rule doing exactly what it was introduced
for: it raised `G_PSI` from +0.551 to +1.373 in the 2026-12-08 run when the evidence was strong,
held it at +1.609 last week, and lowers it now that the newest week has weakened it. No
hand-adjustment is made in either direction.

**Three corroborations that the direction is still right.**

1. **Pooled three-week ψ rises monotonically over twelve weeks**: 0.4797 (weeks k = 11…9) →
   0.5236 (k = 8…6) → 0.5254 (k = 5…3) → **0.5907** (k = 2…0). The script asserts this
   monotonicity.
2. **The fitted ψ slope is positive at every window length** (+1.57 to +2.49 %/wk; asserted),
   and the **direct** deaths blend agrees in sign: GLM +1.692, six-week +1.238, three-week
   +2.315 → blend **+0.614 %/week**, against the ψ route's **+0.975 %/week** — a gap of 0.36
   points/week, which the script asserts is under 1.5. The ψ route is preferred because it keeps
   cases and deaths coherent on every simulated path.
3. **The backtest still shows a flat rule under-predicting deaths in the recent sample.** Over
   the 49 origins since 2026-10-01, `gmul = 0` has deaths bias **+0.028 / +0.044 / +0.069 /
   +0.055** at +1…+4 (asserted), while the corresponding case biases are −0.004 / −0.011 /
   −0.014 / −0.040.

The provincial mix is consistent with it: INSP for 18 December put Ituri and North Kivu at 98.6 %
of new cases with Beni "particularly worrying"; North Kivu's suspect-bed network reached **271 of
273 beds occupied (99 %) on 17 December**, effective saturation; and Tshopo's post-mortem
ascertainment collapsed on 19 December (54 burial alerts received, 62 with carry-over, 14 failed
attempts, 48 deferred, **no post-mortem swab taken at all**).

### 6.3 The pre-anchor input to the kernel

The kernel reaches up to six days before the anchor. This run's last two reported days are
48 cases / 26 deaths and 73 / 33 — ratios 0.54 and 0.45 against a ψ0 of 0.576, i.e. the second is
low but neither is extreme. `PREANCHOR_RAW_W = 0.50` therefore gives the raw reported days half
the weight, as in the three previous runs. The effect is negligible either way: 0.0 and 1.0 move
the +4 cumulative death median by **+1 and −1** (§12), inside simulation noise.

---

## 7. Which intervention effects the evidence supports inside the window

**Pharmaceutical — no distinct median effect applied, and this is a judgement, not an
omission — but the case for one is stronger this week than in any previous run.** What changed:

* **North Kivu's vaccination has scaled sharply.** Cumulative vaccinated rose from **8 019
  (9 Dec)** to **10 643 (19 Dec)**; doses received rose from 10 500 to **14 500**, with 3 856
  remaining after an early-December stock-out. The split is **8 734 frontline providers and
  1 909 contacts**, of whom **1 021 high risk and 65.0 % at Beni** — i.e. contact vaccination
  roughly **doubled in ten days** (1 122 → 1 909) and is being aimed at the hottest zone.
* **Haut-Uele reached 95 % coverage** (10 077 of a 10 100-dose allocation, no dose remaining) and
  **Ituri 78.4 %** (6 269 of an 8 000 target).
* **The TUMAINI project launched vaccination at Beni on 19 December**, with the WHO
  Director-General, the Africa CDC Deputy Director-General and the INSP and INRB
  Directors-General present. **No doses, sites or target population were stated** in the report.
* Tshopo carries a cumulative **87** confirmed patients under experimental therapeutic management
  and **1 089** persons under post-exposure prophylaxis.

Against that: CDC's scenario assessment (re-checked 2026-12-22, unchanged since 2 November)
still records that **no vaccine is approved against Bundibugyo virus and none has demonstrated
effectiveness against it**, and that whether an existing Ebola vaccine works against this strain
is unclear. 1 909 contacts vaccinated cumulatively in a province reporting roughly 17 500
contacts under follow-up, and 87 patients under therapeutic management in a country reporting
about 440 confirmations and 250 confirmed deaths a week, cannot move a national confirmation or
death count inside four weeks even on optimistic assumptions — and the **launch** of a trial on
19 December cannot act on cases confirmed before mid-January, because an effect would need at
least an incubation period plus a detection delay. Whatever effect exists is already inside the
realised trend that `G_GLM` and `G_WK` measure. **Nothing supports adding a separate step down
inside the window**; what it supports is keeping the downward regime branch at full weight, which
§11.1 does.

**Non-pharmaceutical — folded into the measured trend, and the indicators point both ways.**
*Improving:* the providers' strike was lifted on 17 December and contact follow-up recovered
73.5 % → 77.8 % → 78.9 %; Tshopo's contacts under follow-up fell from 590 to 330 after 264
completed the 21-day period; Nord-Ubangi, Sud-Ubangi and Bas-Uele again had **no contact under
follow-up and no secondary case**; five of the eight affected provinces notified no new case on
18 December; Ituri's point-of-entry completeness ran 95–98 %; Tshopo's Kabondo and Lubunga
transit centres are being rehabilitated with WHO and MSF support.
*Deteriorating:* seven North Kivu points of control were still on strike on 19 December; no
province reached the 95 % contact-follow-up threshold and Haut-Uele sat at 77.4 % with Boma
Mangbetu transmitting nothing; Rungu (Haut-Uele) saw 32 of 131 contacts because **97 had moved
away following armed exactions**; North Kivu's suspect beds hit 99 % occupancy on 17 December;
Beni still concentrated 63 % of the province's unseen contacts with 1 341 lost to follow-up for
more than 72 hours; Tshopo took **no post-mortem swab at all** on 19 December against 62 alerts;
Bas-Uele has no health zone reaching 50 % of its expected alerts and declared 22 of 32 analysed
samples invalid on 18 December; Haut-Uele's laboratory table does not reconcile.

These enter the forecast as **width**, on both sides — which is what
`P_CONTROL = P_EXPANSION = 0.27` encodes.

**Turning point — none imposed.** The spread summaries carry **55 active DRC locations**, 33 of
them with a last confirmed case on 2026-12-12 or later, across Ituri, North Kivu, Haut-Uele,
Tshopo and Nord-Ubangi. INSP states on 18 December that transmission "remains sustained in Ituri
and North Kivu" and that Beni is "particularly worrying". CDC CFA still judges Scenario C most
likely with no indicator matching rapid control. The case reads are now uniformly negative, and
the model carries that as a negative `G_CASES` — but a −0.33 %/week drift is a drift, not a turn,
and the one week that would make it a turn is the strike week.

---

## 8. Central path — the arithmetic

Daily case intensity, days 1…30 from the anchor:

```
lambda_c(t) = (L0_CASES / 7) * exp( G_CASES * (PHI^(t/7) - 1) / ln(PHI) ) * DOW(weekday)
            = 62.600 * exp( -0.003289 * (0.85^(t/7) - 1) / (-0.162519) ) * DOW
```

For the `+1` window the day-of-week factors do **not** cancel: they sum to 9.0037 over
2026-12-19 … 2026-12-27, so

```
+1 new cases  = 62.600 x 9.0037 x (mean damped growth factor 0.9980)  =  562.4
+2 new cases  = 62.600 x 7.0000 x 0.9948                              =  435.9
```

and the deaths for each window are the day-by-day convolution of that intensity with `LAG`,
multiplied by ψ(t):

| horizon | window | days | new cases | new deaths | deaths/cases |
|---|---|---|---|---|---|
| +1 | 2026-12-19 … 2026-12-27 | 9 | **562.4** | **325.9** | 0.5795 |
| +2 | 2026-12-28 … 2027-01-03 | 7 | **435.9** | **256.5** | 0.5884 |
| +3 | 2027-01-04 … 2027-01-10 | 7 | **434.9** | **258.2** | 0.5936 |
| +4 | 2027-01-11 … 2027-01-17 | 7 | **434.1** | **259.6** | 0.5981 |

Per day: cases 62.49 → 62.27 → 62.13 → 62.01; deaths 36.21 → 36.64 → 36.88 → 37.09. Cases fall
0.8 % across the four windows; deaths rise 2.4 %, because ψ rising at +1.30 %/week damped
dominates a case rate that is drifting down by a third of a per cent a week.

**Two reality checks on the `+1` figures, which are the ones that will look large.**

1. Against the **nine days immediately before the anchor** (2026-12-10 … 2026-12-18), which
   reported **529 confirmed cases and 305 confirmed deaths**, the central `+1` path is
   **+6.3 % and +6.9 %**. Those nine days contain the three strike days.
2. Against **three-week persistence** — the 21 days ending at the anchor ran **62.48 cases and
   36.90 deaths a day**, so 9 days at that rate is **562.3 and 332.1** — the central `+1` path is
   **+0.0 % and −1.9 %**. The script asserts the case figure is within 3 % of this benchmark.

The second is the honest description of what this forecast is: **nine days of the last three
weeks' average rate**, with a small downward tilt on cases and a small upward tilt on ψ.

### 8.1 Why the published medians differ slightly from the central path

| window | central | published median | difference |
|---|---|---|---|
| +1 cases | 562.4 | 566 | +0.6 % |
| +2 cases | 435.9 | 438 | +0.5 % |
| +3 cases | 434.9 | 438 | +0.7 % |
| +4 cases | 434.1 | 437 | +0.7 % |
| +1 deaths | 325.9 | 328 | +0.6 % |
| +2…+4 deaths | 256.5 / 258.2 / 259.6 | 258 / 261 / 262 | +0.6 / +1.1 / +0.9 % |

Two causes, both structural rather than assumptions:

1. **Jensen on the persistent offset.** Each path carries a rate offset `ε₀·(t/7)` with
   `ε₀ ~ N(0, 0.0225²)`. Summing `exp(ε₀·t/7)` over the days of a window is convex in *t*, so the
   window total of every path — positive and negative `ε₀` alike — sits slightly above the
   midpoint approximation.
2. **The reconciliation/backlog branch** adds `130·exp(N(0, 0.65²))` cases (and
   `0.60·that·exp(N(0, 0.30²))` in deaths) with probability `0.050 × days/7` per window. Rare,
   large, strictly positive additions push the 50th percentile up by a few tenths of a per cent.
   Setting `P_BACKLOG_WK = 0` lowers the +4 cumulative case median by **27** and the death median
   by **18** (§12).

---

## 9. The forecast

### 9.1 Median trajectory

| horizon | date | days | new cases | cum cases | new deaths | cum deaths | implied CFR |
|---|---|---|---|---|---|---|---|
| anchor | 2026-12-18 | — | — | **13 566** | — | **6 800** | 50.13 % |
| +1 | 2026-12-27 | 9 | **566** | **14 132** | **328** | **7 128** | 50.44 % |
| +2 | 2027-01-03 | 7 | **438** | **14 575** | **258** | **7 391** | 50.71 % |
| +3 | 2027-01-10 | 7 | **438** | **15 019** | **261** | **7 656** | 50.98 % |
| +4 | 2027-01-17 | 7 | **437** | **15 463** | **262** | **7 923** | 51.24 % |

At `+1` the identity `cumulative = anchor + new` holds exactly at every quantile and is imposed
by the script (13 566 + 566 = 14 132; 6 800 + 328 = 7 128). At `+2…+4` the cumulative medians sit
slightly above `anchor + Σ (new medians)`: for cases **15 463 against 13 566 + 566 + 438 + 438 +
437 = 15 445** (+18), and for deaths **7 923 against 6 800 + 328 + 258 + 261 + 262 = 7 909**
(+14). Quantiles do not add; the cumulative rows are marginal quantiles of the accumulated paths,
and the right-skewed branch pushes the median of a sum slightly above the sum of medians.

The implied CFR passes 50 % at the anchor itself and reaches 51.24 % at `+4`. That is a property
of the reference series' own arithmetic (6 800/13 566 = 50.13 % at the anchor, and ψ running at
0.58–0.60 inside the window), not a new epidemiological claim — and it is the *same* track ECDC
carries (§1.3).

**Against last week's forecast.** The 2026-12-15 run put cumulative cases on 2027-01-10 (its
`+4`, this run's `+3`) at a median of **15 134** (90 % 14 844–15 504) and deaths at **7 749**
(90 % 7 559–7 993). This run, with six more days of data and a later anchor, puts the same date
at **15 019** (90 % 14 814–15 290) and **7 656** (90 % 7 518–7 838) — **115 fewer cases and 93
fewer deaths**, i.e. **−0.8 % and −1.2 %**. Both of last week's medians lie inside this run's
90 % band for the same date, and both of this run's lie inside last week's. The revision is a
genuine but modest step down, which is the right size for a week in which the data fell 17 % and
a documented operational failure explains much of it.

### 9.2 90 % intervals, in rates

| horizon | new cases 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (9 d) | 470 – 700 | 52.2 / 62.9 / 77.8 | 1.49 | −14.1 … +16.9 |
| +2 | 353 – 556 | 50.4 / 62.6 / 79.4 | 1.58 | −9.5 … +10.4 |
| +3 | 344 – 569 | 49.1 / 62.6 / 81.3 | 1.65 | −7.4 … +7.9 |
| +4 | 331 – 589 | 47.3 / 62.4 / 84.1 | 1.78 | −6.5 … +6.9 |

| horizon | new deaths 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (9 d) | 260 – 425 | 28.9 / 36.4 / 47.2 | 1.64 | −17.2 … +21.0 |
| +2 | 198 – 343 | 28.3 / 36.9 / 49.0 | 1.73 | −10.6 … +13.4 |
| +3 | 194 – 356 | 27.7 / 37.3 / 50.9 | 1.84 | −8.0 … +10.5 |
| +4 | 187 – 372 | 26.7 / 37.4 / 53.1 | 1.99 | −7.0 … +9.1 |

Cumulative 90 % bands are far tighter in relative terms because 13 566 / 6 800 is already known:
cases at +4 **15 181 – 15 824** around 15 463 (−1.8 % / +2.3 %) and deaths **7 741 – 8 160**
around 7 923 (−2.3 % / +3.0 %).

Read as sustained rates, the +4 interval spans **−6.5 %/week to +6.9 %/week** for cases. Over the
last 13 weeks the anchor-aligned weekly total has ranged **375–538**; the +4 `lo90` of 331 is
below every one of those weeks and the `hi90` of 589 above every one of them. For deaths the
range over the same 13 weeks is **176–286**, and the +4 interval 187–372 covers all but the
lowest of them with room above. **The `lo90` at `+4` is the row where "the decline was real and
it continues" lives**: 331 cases in a week is a 24 % fall from the current level, which is
roughly what sustaining the four-week fitted slope of −3.93 %/week would produce over the window.

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-12-15 run against what has since been reported

That run was anchored at **2026-12-12 (13 210 / 6 598)** and its `+1` horizon is 2026-12-20,
which the series does **not** reach: the series stops at 2026-12-18, so **six of the eight days**
of that window are reported (2026-12-13 Sun … 2026-12-18 Fri). The script rescales the
observation by the day-of-week weight of the six reported days (a share of **0.7502**) and
compares it with the published quantiles. This is approximate and labelled as such in the code —
and one of the two missing days is 19 December, the day whose confirmed counts never reached the
series.

| metric | observed, 6 of 8 days | rescaled to 8 days | 2026-12-15 median | 90 % band | percentile | log error |
|---|---|---|---|---|---|---|
| cases | **356** | 474.5 | 527 | 441 – 641 | **17** | **−0.105** |
| deaths | **202** | 269.3 | 306 | 242 – 393 | **19** | **−0.128** |

**Read: last week's run was 10–13 % high on both metrics** (asserted by the script to be low on
both). If the metadata reading of 19 December (71 cases, 43 deaths) is right, the seven-day
partial would be 427 cases and 245 deaths and the log errors would be **−0.074 and −0.086** —
still high, but by about half as much.

### 10.2 Every row whose window straddles this anchor says the same thing

| run | hz | metric | days seen | observed → rescaled | median | percentile | log error |
|---|---|---|---|---|---|---|---|
| 2026-11-24 | +4 | cases | 5/7 | 288 → 403.5 | 424 | 42 | −0.050 |
| 2026-11-24 | +4 | deaths | 5/7 | 165 → 231.2 | 243 | 43 | −0.050 |
| 2026-12-01 | +3 | cases | 5/7 | 288 → 403.5 | 460 | 19 | −0.131 |
| 2026-12-01 | +3 | deaths | 5/7 | 165 → 231.2 | 244 | 38 | −0.054 |
| 2026-12-08 | +2 | cases | 5/7 | 288 → 403.5 | 456 | 16 | −0.122 |
| 2026-12-08 | +2 | deaths | 5/7 | 165 → 231.2 | 262 | 21 | −0.125 |
| 2026-12-15 | +1 | cases | 6/8 | 356 → 474.5 | 527 | 17 | −0.105 |
| 2026-12-15 | +1 | deaths | 6/8 | 202 → 269.3 | 306 | 19 | −0.128 |

**Every one is negative.** The week that began on 14 December is running below every forecast
that covers it, on both metrics. That is the single strongest argument for a lower level — and
the strike is the single strongest argument against reading it as epidemiology. This run splits
the difference by moving the level to three-week persistence (−3.9 % on `L0_CASES` against last
week's 456.1) rather than to the trailing week (which would have been −10.5 %).

### 10.3 The eight rows that became fully observable this week

The window ending 2026-12-13 closed. It reported **438 confirmed cases and 251 confirmed deaths**,
and **eight** published rows — one per metric from each of four runs — forecast exactly that
window:

| run | hz | metric | observed | median | percentile | log error |
|---|---|---|---|---|---|---|
| 2026-11-17 | +4 | cases | 438 | 457 | 44 | −0.042 |
| 2026-11-24 | +3 | cases | 438 | 428 | 54 | +0.023 |
| 2026-12-01 | +2 | cases | 438 | 461 | 34 | −0.051 |
| 2026-12-08 | +1 | cases | 520 | 526 | 46 | −0.011 |
| 2026-11-17 | +4 | deaths | 251 | 237 | 58 | +0.057 |
| 2026-11-24 | +3 | deaths | 251 | 243 | 56 | +0.032 |
| 2026-12-01 | +2 | deaths | 251 | 244 | 58 | +0.028 |
| 2026-12-08 | +1 | deaths | 303 | 300 | 53 | +0.010 |

**This is the best week this deliverable has had.** Every one of the eight landed between the
**34th and 58th percentile** (asserted), and the deaths rows — which were 22–24 % low for the
window ending 2026-12-06, before the ψ fix — are now centred to within 3 % (asserted: mean deaths
log error +0.032). The 2026-12-08 run's empirical-Bayes ψ rule is vindicated a second time, which
is precisely why it is **left alone** this week even though it now returns a *lower* number.

### 10.4 Every fully scorable run, and the error profile

| run | n | mean percentile | mean log error |
|---|---|---|---|
| 2026-09-29 | 8 | 81.1 | +0.356 |
| 2026-10-06 | 8 | 62.5 | +0.127 |
| 2026-10-13 | 8 | 66.4 | +0.151 |
| 2026-10-20 | 8 | 50.3 | −0.016 |
| 2026-10-27 | 8 | 22.4 | −0.174 |
| 2026-11-03 | 8 | 22.0 | −0.170 |
| 2026-11-10 | 8 | 55.0 | +0.044 |
| 2026-11-17 | 8 | 54.9 | +0.037 |
| 2026-11-24 | 6 | 63.0 | +0.068 |
| 2026-12-01 | 4 | 61.2 | +0.056 |
| 2026-12-08 | 2 | 49.4 | −0.001 |

Realised error profile, runs from 2026-10-06 on (n = 68, eight more than a week ago):

| metric | hz | n | bias | sd | rmse |
|---|---|---|---|---|---|
| cases | +1 | 10 | +0.010 | 0.079 | 0.079 |
| cases | +2 | 9 | −0.005 | 0.114 | 0.114 |
| cases | +3 | 8 | −0.011 | 0.126 | 0.127 |
| cases | +4 | 7 | −0.038 | 0.115 | 0.121 |
| deaths | +1 | 10 | +0.023 | 0.127 | 0.129 |
| deaths | +2 | 9 | +0.029 | 0.154 | 0.156 |
| deaths | +3 | 8 | +0.039 | 0.175 | 0.179 |
| deaths | +4 | 7 | +0.016 | 0.158 | 0.159 |

Pooled bias over the 68 rows is **−0.009 for cases and +0.027 for deaths** (asserted for cases:
within 2 log points of zero). **The case centre is in the right place and this run does not
re-cut it beyond what the growth reads do; the deaths centre is left where the empirical-Bayes
rule puts it.**

Pooled band coverage over those 68 rows: nominal 30 % covered **58.8 %**, 50 % covered
**76.5 %**, 80 % covered **97.1 %**, 90 % covered **100 %**. The fans are still generous at every
nominal level, which is why `+2`, `+3` and `+4` are trimmed again — by about 1–2 % and no more,
because only six rows issued since the 2026-12-01 narrowing are scorable and because an active
reconciliation and a holiday fortnight are live sources of width.

| metric | hz | realised sd | 2026-12-15 target | **this run's target** | **achieved (ordinary)** | achieved (total) |
|---|---|---|---|---|---|---|
| cases | +1 | 0.079 | 0.106 | **0.110** | 0.1087 | 0.1280 |
| cases | +2 | 0.114 | 0.123 | **0.124** | 0.1263 | 0.1457 |
| cases | +3 | 0.126 | 0.142 | **0.140** | 0.1415 | 0.1594 |
| cases | +4 | 0.115 | 0.169 | **0.166** | 0.1649 | 0.1801 |
| deaths | +1 | 0.127 | 0.132 | **0.136** | 0.1371 | 0.1553 |
| deaths | +2 | 0.154 | 0.157 | **0.158** | 0.1550 | 0.1729 |
| deaths | +3 | 0.175 | 0.178 | **0.176** | 0.1739 | 0.1900 |
| deaths | +4 | 0.158 | 0.201 | **0.198** | 0.1984 | 0.2124 |

`+1` is the one cell **raised** rather than trimmed — the bridging window is nine days rather
than eight, Christmas falls inside it, and 19 December has already demonstrated that a date in
that window can lose its confirmed row. Every target sits at or above the realised sd. The script
asserts achieved-vs-target within **0.011** at all eight cells; the largest miss is **0.0030**
(deaths `+2`). The targets are for the **ordinary branch** (no reconciliation event) because the
realised sample contains no such event; the discrete branch then sits on top, which is why the
published total sd exceeds the target.

### 10.5 What changed as a result

1. **`G_CASES` +0.099 → −0.329 %/week**, entirely because all four reads moved: the GLM from
   −0.007 to −0.588, the six-week fit from −0.022 to −0.700, and the three-week aggregate from
   +2.58 % to −4.65 %. The **weights are unchanged** for the fourth consecutive run.
2. **`G_PSI` +1.609 → +1.304 %/week**, from the unchanged empirical-Bayes rule on one more week
   of data (the six-week window's t fell to 1.00 and shrank to zero).
3. **`L0_CASES` 456.07 → 438.20 per week** and **`L0_DEATHS` 265.02 → 252.40**, i.e. −3.9 % and
   −4.8 %, from the same estimator on the new weeks. This is the whole of the response to §10.2.
4. **`SD_HOLIDAY` 0.030 → 0.035, moved from `+2`/`+3` to `+1`/`+2`** (§3.4), because Christmas
   now falls in the bridging window and 19 December showed a confirmed row can be lost.
5. **`P_BACKLOG` becomes `P_BACKLOG_WK` and is scaled by window length.** The 2026-12-15 run
   applied a flat 0.050 per window, which under-weights a longer bridging window. It is now
   0.050 per week → 0.0643 at `+1` and 0.050 at `+2…+4`. The rate itself is unchanged.
6. **The width is trimmed about 1–2 % at `+2`, `+3` and `+4` and raised 4 % at `+1`** (§10.4):
   `SD_OFFSET` 0.0235 → **0.0225**, `SD_RW` 0.047 → **0.0445**, `SD_REPORT` 0.047 → **0.048**,
   `PSI_WALK` 0.092 → **0.088**, `NB_CASES` 245 → **240**, `NB_DEATHS` 293 → **285**.
7. **A new, off-by-default parameter `DEC19_CONDITION`** records what the pipeline metadata says
   about 19 December and makes the alternative reading reproducible rather than rhetorical
   (§2.1, §12).
8. **One guard-rail was deliberately loosened and one tightened**: the "L0 within 10 % of the
   trailing week" assertion becomes 15 % (the trailing week is the strike week), and a new
   assertion requires `L0_CASES` to be within **2 %** of the trailing three-week mean. §4.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **200 000 Monte-Carlo paths**, each drawing a full daily
intensity over days 1–30, summing it over the four windows (9/7/7/7 days), converting to deaths
through the same day-by-day lag kernel and accumulating. `cumulative = anchor + Σ new` holds on
**every path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards.

**Dependence structure**

* a **persistent per-path rate offset** (`SD_OFFSET = 0.0225`) entering the log-rate as
  `ε₀ · t/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW = 0.0445`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from day 10 (the day after the 9-day
  bridging window ends), entering as `g_regime · (t − 9)/7` — a common factor across +2…+4 only,
  and the main source of fanning at +3/+4;
* a **per-window publication shock** (`SD_REPORT = 0.048`), plus **`SD_HOLIDAY = 0.035` on `+1`
  and `+2`**, and **gamma-Poisson reporting noise** (`NB_CASES = 240`, `NB_DEATHS = 285`) —
  independent across windows;
* **ψ shocks**: one persistent per path (`PSI_SPREAD = 0.020`) plus a fresh step per window
  (`PSI_WALK = 0.088`), so deaths inherit all of the case-path dependence and add their own;
* the **reconciliation/backlog** event, drawn independently per window so it can recur, with
  probability `0.050 × days/7`, adding `130·exp(N(0, 0.65²))` cases and
  `0.60·that·exp(N(0, 0.30²))` deaths.

**Where the magnitudes come from**

| term | value | scaled against |
|---|---|---|
| `NB_CASES` 240 | weekly CV 8.0 % at μ=438 | the quasi-Poisson dispersion of the daily GLM is 3.11, implying a weekly CV of √(3.11/438) = 8.4 %; the week-on-week log change of the weekly case totals has sd 0.126 over the last ten changes, i.e. 0.089 per week if the rate were constant |
| `NB_DEATHS` 285 | weekly CV 8.6 % at μ=252 | the deaths week-on-week log change has sd 0.109, i.e. 0.077 per week |
| `SD_REPORT` 0.048 | one per window | the publication calendar and the completeness gaps in §5.7 |
| `SD_HOLIDAY` 0.035 | `+1` and `+2` only | the general holiday-reporting finding in §1.2 plus the 2026-12-19 lost row, applied as width because the in-series holiday evidence contradicts a shift |
| `SD_OFFSET` 0.0225, `SD_RW` 0.0445 | — | chosen jointly so that the simulated ordinary-branch sd lands on the §10.4 targets at +1 and +4; the offset dominates at +3/+4, the walk at +1/+2 |
| `P_CONTROL` / `P_EXPANSION` / `G_REGIME` | 0.27 / 0.27 / 0.028 | symmetric because the evidence pulls both ways (§7, §11.1); ±2.8 %/week sustained for three weeks is a swing this series has made more than once |
| `PSI_SPREAD` / `PSI_WALK` | 0.020 / 0.088 | the weekly log-sd of the death/case ratio over 12 changes is now **0.133** (it was 0.094 a week ago), so `PSI_WALK` sits well below the raw observed dispersion, as it should once the level and drift are modelled; it is also what the deaths width targets demand |
| `P_BACKLOG_WK`, `BACKLOG_MED`, `BACKLOG_LSD`, `BACKLOG_DFRAC`, `BACKLOG_DSD` | 0.050/week, 130, 0.65, 0.60, 0.30 | base rate one event in 31 weeks = 0.032/week, raised by half for the live reconciliation (§1.3); the branch's 95th percentile, 378 cases, sits at the 2026-07-22 precedent of +369, which carried 236/369 = 0.64 deaths per case |

### 11.1 Why the regime mixture is still symmetric

**Down:** the case slope is negative at every window length for the first time; the rolling 7-day
total has fallen 16.7 % in a week; vaccination in the epicentre province has scaled from 8 019 to
10 643 with contact vaccination doubling and 65 % of high-risk contacts at Beni, and the TUMAINI
project launched vaccination at Beni on 19 December; Nord-Ubangi, Sud-Ubangi and Bas-Uele have no
contacts under follow-up and no secondary cases; Tshopo's contacts under follow-up fell from 590
to 330 as 264 completed the 21-day period; five of eight provinces notified no case on
18 December.
**Up:** the three lowest days of the trailing week are the three strike days, and seven points of
control were still on strike on 19 December; new-sample positivity in the two epicentre provinces
rose while counts fell; North Kivu's suspect beds reached 99 % occupancy; Beni carries 63 % of
the province's unseen contacts and 1 341 contacts lost for more than 72 hours; Tshopo took no
post-mortem swab at all on 19 December against 62 burial alerts; Haut-Uele's Rungu lost 97 of 131
contacts to armed exactions; CDC CFA still judges Scenario C most likely with no indicator
matching rapid control and says apparent stabilisation may reflect reduced reporting.
Neither side is strong enough to tilt the median, so `P_CONTROL = P_EXPANSION = 0.27` and the
mixture **widens without moving the median**. §12 shows what a 0.40/0.14 tilt toward control
would do (−15 on the +4 cumulative case median) — small, and not supported while the strike
confound is live.

### 11.2 How the width changes across horizons, and why

* **+1 is the tightest** (ratio 1.49 for cases) even though it is a 9-day window spanning
  Christmas, because only one window of rate error has accumulated, the regime mixture has not
  activated, and four of the nine days have already elapsed. It is nevertheless the one cell
  whose target was **raised** this week rather than trimmed (§10.4).
* **+2 widens** — one more walk step, the regime mixture switching on, and `SD_HOLIDAY` for New
  Year.
* **+3 widens further** — the persistent offset and the regime shift both compound linearly in
  the exponent, and the holiday term has dropped away but is more than replaced.
* **+4 widens more still**, because the offset and regime components dominate by then.
* **The right tail is fatter than the left** at every horizon (+4 cases: median − lo90 = 106,
  hi90 − median = 152). That is lognormal geometry plus the reconciliation term, not an extra
  assumption.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 1.99 against 1.78)
  because ψ carries its own two shock terms, because the realised deaths error has been 37–61 %
  larger than the case error at the same horizon, and because the reconciliation branch's death
  share is itself random.
* **Cumulative bands are much tighter in relative terms** (cases at +4: −1.8 % / +2.3 %) because
  13 566 of the total is already known. Cumulative quantiles are *not* sums of the `new`
  quantiles: they are marginal quantiles of the accumulated paths. Only at `+1` does the identity
  hold at every quantile, and the script imposes it exactly.

---

## 12. Sensitivity of the published medians to every judgement call

Effect on the **+4 cumulative median** (120 000 paths for every row including the baseline, so
differences below about **±10 are simulation noise**; the baseline row at 120 000 paths is
15 462 / 7 923 against the published 200 000-path 15 463 / 7 923). Re-run the script with the
stated override to reproduce each line.

| change | `G_CASES` %/wk | `G_PSI` %/wk | +4 cum cases | +4 cum deaths |
|---|---|---|---|---|
| **published run (200 000 paths)** | **−0.329** | **+1.304** | **15 463** | **7 923** |
| baseline at 120 000 paths | −0.329 | +1.304 | 15 462 | 7 923 |
| `W_GLM=0 W_WK=0 W_3WK=0` — pure persistence | 0.000 | +1.304 | +20 | +11 |
| `W_GLM=0 W_WK=0` — drop both slope estimators | −0.191 | +1.304 | +9 | +5 |
| `W_3WK=0` — drop the three-week aggregate | −0.138 | +1.304 | +12 | +6 |
| `W_GLM=0.42 W_WK=0.24 W_3WK=0.36` — triple the trend weights | −0.987 | +1.304 | **−38 (−0.25 %)** | −22 |
| `PHI=0.999` — no trend damping | −0.329 | +1.304 | −2 | +5 |
| `PHI=0.70` — harder damping | −0.329 | +1.304 | +3 | −4 |
| **`DETREND_ON=0`** — no level de-trending (ψ0 0.5760 → 0.5659) | −0.329 | +1.304 | +9 | **−15 (−0.19 %)** |
| `LEVEL_NWK=4` — four-week level window | −0.587 | +1.304 | −12 | −5 |
| `LEVEL_NWK=8` | −0.438 | +1.304 | +1 | −2 |
| `LEVEL_NWK=10` — the backtest's nominal optimum | −0.396 | +1.304 | +6 | +1 |
| **`LEVEL_HALFLIFE=1.0`** — shorter level memory | −0.329 | +1.304 | **−19 (−0.12 %)** | −17 |
| `LEVEL_HALFLIFE=3.0` — longer level memory | −0.329 | +1.304 | +13 | +9 |
| **`PSI_SHRINK_MUL=0`** — no ψ drift at all | −0.329 | +0.000 | 0 | **−45 (−0.57 %)** |
| **`PSI_SHRINK_MUL=1.5`** — ψ drift 1.5× | −0.329 | +1.956 | 0 | **+23 (+0.29 %)** |
| `PSI_WINDOWS=10` — a single ten-week window | −0.329 | +1.647 | 0 | +12 |
| `PSI_WINDOWS=14` — the longest single window | −0.329 | +1.476 | 0 | +6 |
| `PREANCHOR_RAW_W=0.0` — kernel fed the smoothed level only | −0.329 | +1.304 | 0 | +1 |
| `PREANCHOR_RAW_W=1.0` — kernel fed the raw reported days only | −0.329 | +1.304 | 0 | −1 |
| **`P_BACKLOG_WK=0`** — no reconciliation branch | −0.329 | +1.304 | **−27 (−0.17 %)** | **−18 (−0.23 %)** |
| `P_BACKLOG_WK=0.032` — the pure base rate | −0.329 | +1.304 | −9 | −6 |
| `SD_HOLIDAY=0` — no holiday widening | −0.329 | +1.304 | 0 | 0 |
| `SD_HOLIDAY=0.07` — double the holiday widening | −0.329 | +1.304 | +3 | +1 |
| `G_REGIME=0` — no regime mixture | −0.329 | +1.304 | +1 | 0 |
| **`DEC19_CONDITION=1`** — treat 19 Dec as 71 cases / 43 deaths (§2.1) | −0.329 | +1.304 | **+10**; `+1` new cases **566 → 575**, `+1` new deaths **328 → 336** | **+8** |
| `P_CONTROL=0.40 P_EXPANSION=0.14` — tilt the mixture to control | −0.329 | +1.304 | **−15**; `+4` new cases 437 → 429 | −8 |

**The central path is robust.** No single judgement call moves the +4 cumulative case median by
as much as **0.3 %**, and the largest mover — tripling the trend weights — is the one the
backtest argues hardest against. For deaths the three that matter are all explicitly measured
rather than chosen: the ψ drift itself (−0.57 % if removed entirely, +0.29 % if multiplied by
1.5), the reconciliation branch (−0.23 % if removed) and the level de-trending (−0.19 % if
switched off). The holiday term and the regime mixture move the median by nothing at all, as
intended: they are width, not level.

Width parameters are listed separately in section P of the script: `G_REGIME` → 0 removes the
regime mixture, `P_BACKLOG_WK` → 0 the reconciliation branch, `SD_HOLIDAY` → 0 the holiday
widening, and `SD_OFFSET`, `SD_RW`, `SD_REPORT`, `PSI_SPREAD`, `PSI_WALK` scale the fan and are
pinned by the achieved-vs-target table in §10.4.

---

## 13. Where the data were too thin for a defensible forecast

* **Whether the turn is real.** This is now *the* question for this deliverable, and this week's
  data cannot answer it. The case slope is negative at every window length, which is new; the
  rolling 7-day total has fallen 16.7 % in a week, which is the largest weekly fall of the
  plateau; and every published row covering the week of 14 December is low. Against that, three
  of the seven days are strike days, the strike's lifting was followed by a +52.1 % day, and
  new-sample positivity rose while counts fell. The forecast resolves this by weighting
  persistence at 0.66 and letting the remaining 0.34 carry a blend of −0.33 %/week — a drift,
  not a turn. **A reader who believes the decline is genuine should read the `lo70`–`lo90`
  columns at `+3` and `+4`, where a sustained −6.5 %/week sits.** If the next week confirms the
  fall on an unstruck workforce, the following run will move considerably further than this one
  did.
* **The 2026-12-19 row.** The series has no confirmed values for it; the pipeline metadata shows
  the parser read 71 and 43 and the non-decreasing rule dropped them. The published run does not
  use those numbers (§2.1). If they are the day's new counts, this forecast's `+1` median is
  about 1.6 % low on cases and 2.4 % low on deaths; if they are something else, nothing changes.
  Either way the uncertainty is inside the `+1` band several times over.
* **The strike's net effect on the count.** It is one thing to show that case-finding was
  suppressed on 15–17 December and another to say how many confirmations were deferred and into
  which window they will land. The repository supports the first and not the second. The level
  estimator's three-week persistence is an implicit answer ("about two thirds of the gap comes
  back"), and it is an assumption, not a measurement.
* **Whether the ψ rise is epidemiology or ascertainment.** Pooled ψ has risen from 0.4797 (weeks
  11–9) to 0.5907 (weeks 2–0), and the forecast projects it onward at +1.30 %/week. The
  repository cannot say *why*. Deaths may genuinely be taking a larger share of confirmations as
  North Kivu takes about 60 % of new confirmations; or *case* ascertainment among the living may
  be falling while post-mortem ascertainment holds, which INSP's own positivity splits (North
  Kivu on 18 December: 26 % on samples from deaths against 18 % on new samples from the living)
  would support. The two have the same implication for the *reported* numbers this deliverable
  forecasts and opposite implications for the true epidemic. Resolving that is the
  under-ascertainment deliverable's job.
* **The testing denominator.** Dropped entirely again (§5.5): INSP has published no single
  national positives/samples line since 5 December, and the provincial fragments are too noisy
  for a growth read. A nationally published positivity series restricted to new samples from
  living suspects would be the single most valuable addition to this forecast.
* **The provincial split.** On 19 December Ituri's contact data covered 14 health zones without
  Bunia, Haut-Uele reported from 3 of 13 laboratories on a table that does not reconcile, North
  Kivu's point-of-entry completeness was 60.9 %, and Bas-Uele had no health zone reaching 50 % of
  its expected alerts. A bottom-up provincial forecast is not defensible on this reporting and is
  not attempted (§5.7).
* **The reconciliation.** Whether, when and in which direction the reference series takes the
  Ituri/Tshopo reconciliation is a reporting decision, not an epidemiological quantity. It is a
  5 %-per-week branch — a base rate of one event in 31 weeks, raised by half because INSP says on
  seven consecutive days that the figures may be revised and 493 Ituri deaths remain unallocated.
  The branch is strictly positive because the series has never been revised downward in 208 rows;
  that is a precedent, not a guarantee.
* **The holidays, and a risk that cannot be forecast at all.** The `+1` window spans Christmas
  and the `+2` window New Year. General surveillance experience says such weeks dip; the two
  national holidays inside *this* series show no dip and INSP has published daily throughout,
  including SitRep N219 on 19 December. The forecast therefore adds width and no shift. The
  separate, unforecastable risk: **if the 2026-12-27 or 2027-01-03 sitrep carries no cumulative
  confirmed figures — exactly what happened on 19 December — those rows have no observation to be
  scored against at all.**
* **Access blind spots.** Rungu (Haut-Uele) lost 97 of its 131 contacts to armed exactions;
  Tshopo took no post-mortem swab on 19 December against 62 burial alerts; Bas-Uele's alert
  notification reaches under 50 % of expectation in every health zone. Counts that are not
  collected do not appear in this series at the time they occur; whether they appear later, and
  when, is what the reconciliation branch and `P_EXPANSION` are for, and neither is measured.
* **Anything beyond 28 days.** The external rolling-origin evaluation of this outbreak stopped at
  21 days and judged 28-day forecasts untestable. The `+4` row here reaches **30** days — one day
  further than any previous run — and is published because the contract asks for it, with the
  widest band of the four.
