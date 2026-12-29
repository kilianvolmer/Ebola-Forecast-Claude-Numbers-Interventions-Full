# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-12-29 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-12-29T01:14Z (the shared issue time in the runtime contract);
nothing published after that instant is used
**Output CSV** `forecasts/numbers/2026-12-29_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-12-22_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-12-29_numbers_model.py`
(identical copy at `forecasts/numbers/2026-12-29_numbers_model.py`, md5
`e2e6831271bb655d84f809b55f89672d`)

```
python3 reasoning/code/2026-12-29_numbers_model.py                    # the published run
python3 reasoning/code/2026-12-29_numbers_model.py --no-write         # same, writes nothing
python3 reasoning/code/2026-12-29_numbers_model.py P_GAPTRUE=0        # any parameter overridden
python3 reasoning/code/2026-12-29_numbers_model.py --npath=60000      # fast, non-published
```

Deterministic (seed 20261229, 200 000 Monte-Carlo paths), pure standard library, no
network, runs in about 11 s. Two consecutive runs write a byte-identical CSV (md5
`fda635b169c9991bcc7cc2b7fe34381d`). The script prints its whole derivation, backtests
its own point rule over 86 rolling origins **with this run's 9/7/7/7 window structure**,
scores every prior run in `forecasts/numbers/`, runs **186 self-checks** and exits
non-zero if any fails.
**Every value in the CSV is produced by that script; no forecast number is typed in by
hand.** Every judgement call is a **named parameter in section P of the script**, with the
evidence it rests on in its comment, and this document names the same parameters.

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths` in
`data/processed/DRC_numerical_data_daily.csv`) and the increments between horizons, as
they will appear in that series. Probable and suspected cases are not part of the target;
they enter only through interval width. This forecasts **reported counts only** — not true
epidemic size, not the timing of a curve-shape change, not spillover to other countries,
and not under-ascertainment. Those are sibling deliverables.

---

## Headline

**The curve is flat, the strike that distorted last week's read is over, and — for the
first time in this deliverable — the two days immediately after the anchor are effectively
already observed.** Four things drive this run:

* **The anchor is 2026-12-25: 14 001 confirmed cases, 7 066 confirmed deaths (CFR
  50.47 %).** The series carries rows for 26 and 27 December but neither carries a
  cumulative confirmed value, so the anchor is Christmas Day, a Friday, and the +1
  bridging interval 2026-12-26 … 2027-01-03 is **nine days** carrying **1.2847 weeks** of
  day-of-week exposure. New Year's Day falls inside it.
* **The pipeline metadata says what those two blank rows contained, and that reading is
  now validated.** `DRC_numerical_data_daily_metadata.json` records the grid parser
  reading **47 cases / 34 deaths for 26 December** and **59 / 26 for 27 December** — values
  the non-decreasing rule rejected. The previous run met the identical event on
  2026-12-19, where the parser read **71 / 43**; the series has since been completed and
  its realised 2026-12-19 increments are **exactly +71 and +43**. The parser reads the
  *new* counts of the day out of a changed grid. This run conditions the first two days of
  the +1 window on 47 + 59 = **106 cases** and 34 + 26 = **60 deaths**, with probability
  `P_GAPTRUE = 0.80`. See §2.2 — **the anchor does not move**.
* **The trailing week is clean and essentially flat.** 435 confirmed cases and 266
  confirmed deaths in the seven days to the anchor, against 408 / 225 in the
  strike-contaminated week before and 490 / 286 the week before that. Every fitted case
  slope is negative for the second run running (4 wk −0.35, 5 wk −2.61, 6 wk −1.48, 8 wk
  −0.83, 10 wk −1.37, 12 wk −1.20, 14 wk −0.11 %/week), but the *median* read, −1.20 %/wk,
  is slightly **weaker** than a week ago (−1.54). What changed is not the signal's strength
  but its cleanliness. `G_CASES` goes from −0.329 to **−0.482 %/week**.
* **The laboratory evidence points the other way and caps the trend weight.** North Kivu
  new-sample positivity averaged **18.7 %** over 20–27 December against **12.5 %** over
  13–19 December and 9.8 % on 11–12 December, on a *falling* denominator: the province
  analysed 287, 230 and 208 samples on 25, 26 and 27 December. Flat counts on a sample set
  testing positive more often is reduced ascertainment, not falling transmission.

**Headline numbers.** DRC cumulative confirmed cases **14 001 → 15 848** (90 % 15 613–16 162)
and confirmed deaths **7 066 → 8 189** (90 % 8 027–8 404) by 2027-01-24. Window increments
are **539 / 432 / 430 / 429** cases (the first over 9 days, the rest over 7) and
**318 / 262 / 264 / 265** deaths — cases essentially flat with a mild downward drift,
deaths flat-to-fractionally-rising as ψ keeps drifting up, implied CFR moving from
50.47 % to 51.67 %.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, ψ, the day-of-week factors, the reporting-artefact checks, the 86-origin backtest and the scoring of every prior run |
| `data/processed/DRC_numerical_data_daily_metadata.json` | the record of what the grid parser read from **SitRep N226 of 26-12-2026** (`https://insp.cd/sitrep-n226-mve-bdbv-26-12-2026/`) and **SitRep N227 of 27-12-2026** (`https://insp.cd/sitrep-n227-mve-bdbv-27-12-2026/`): `insp_fallback` and the last two entries of `insp_gap_fallbacks` give `national_cumulative_confirmed_cases` = **47** / **59** and `national_cumulative_confirmed_deaths` = **34** / **26**, values the non-decreasing rule rejected. This is the conditioning information of §2.2 |
| `reasoning/code/2026-12-22_numbers_model.py` | the previous run's record of the **same parser event on 2026-12-19** (`P["DEC19_CASES"] = 71`, `P["DEC19_DEATHS"] = 43`). The script reads those two numbers back out of that file and asserts them against the now-completed series. This is the validation that licenses the conditioning |
| `data/context-summaries/context_summary.json` | the strikes (§3.2), the holiday/publication calendar, the laboratory positivity and throughput of §3.3, and the surveillance-completeness context of §11 |
| `data/npi-summaries/npi_summary.json` | the operational reach of the strikes (Bas-Uele infection-prevention supervisors from 23 December, still running on 27 December; the "timid" strike of the Oicha decontamination team on 27 December; the lifting of the response providers' strike on the evening of 17 December); the daily laboratory volumes of §3.3 |
| `data/pharma-summaries/pharma_summary.json` | the vaccination picture (§7). This file is a long chronological narrative whose **latest report date is 2026-12-28**, and individual statements inside it carry different dates, so only the standing, repeatedly restated items are used: Ervebo **compassionate** vaccination, supply-constrained; Ituri frontline-provider vaccination **and the Ervebo/Bundibugyo cross-immunity study suspended pending supply by the national Expanded Programme on Immunization**; Haut-Uele vaccination **stopped for budget overrun with no dose remaining** at ~95 % of its frontline-provider target; **total Ervebo stock-out in Tshopo**; Ituri's scheme at **6 283 of an 8 000 target (78.5 %)**; Bas-Uele's ultra-cold-chain units not operational and its vaccination funds not available. Used only as counts and coverage shares, and only qualitatively (§7) |
| `data/spread-summaries/spread_summary.json` | provincial context and the "confirmed deaths still to be allocated by health zone" line in Ituri (280–285 at the latest extraction), used only to size the reconciliation branch |
| `forecasts/numbers/*_full.csv` (every prior run) and `reasoning/2026-12-22_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script and scored in §10, as the task instructed.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-12-29

| Source | URL | Used for |
|---|---|---|
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026**, indicators as of **30 October 2026** — re-checked on 2026-12-29 and **still not updated** | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Scenario C (very large, sustained, high-intensity transmission with rising case numbers) judged most likely with **moderate confidence**, citing significant data gaps; several indicators consistent with Scenario B (ongoing clusters without clear decline); **no indicator consistent with rapid control**. Reported weekly cases "appear to have stabilized recently, but this may reflect reporting lags or under-detection", with growth still increasing in some areas. It publishes **no numerical projection**, so it sets no number here — it sets the near-symmetry of the regime mixture (`P_CONTROL` 0.28 against `P_EXPANSION` 0.26) and the refusal to impose a turning point |
| ECDC, "Ebola disease outbreak caused by Bundibugyo virus — Multi-country — 2026", update of **23 December 2026** (data as of 22 December, DRC figures to 21 December) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-23 | **external corroboration of the reference series.** ECDC gives DRC **13 759 confirmed cases and 6 917 confirmed deaths**, which is exactly this series' **2026-12-21** row, with a provincial breakdown (Ituri 8 761 / 4 193, Nord-Kivu 4 233 / 2 423, Haut-Uélé 615 / 255, Tshopo 121 / 38, Bas-Uélé 13 / 4, Nord Ubangi 11 / 2, Sud-Kivu 3 / 1, Sud Ubangi 2 / 1) summing to those totals. The delta against the 17 December update (13 392 / 6 710 = this series' 2026-12-15 row) is **+367 cases and +207 deaths over six days**, which is the series' own 15 → 21 December increment to the unit. ECDC repeats that DRC data are **under continuous review and harmonisation**; its **next planned update is 7 January 2027**, i.e. after the +1 horizon. The same page records **Kenya declared Ebola-free on 23 December** and **Nigeria on 7 December** — relevant to the spillover deliverable, not to DRC counts |
| ECDC updates of **17 December** and **10 December 2026** | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-17 ; https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 | the two earlier external points (13 392 / 6 710 and 12 956 / 6 445), used only for the six-day delta above and carried forward from the 2026-12-22 run's verification |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the external evidence behind the large `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases, with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon fairly evaluable. Carried forward from the verification in the 2026-08-04 … 2026-12-15 runs (a 2026-12-22 re-check returned HTTP 429); used only qualitatively |
| Bracher, Ray, Gneiting & Reich / COVID-19 Forecast Hub evaluation literature | https://pmc.ncbi.nlm.nih.gov/articles/PMC11098513 | two general findings used as method discipline: a persistence-style baseline whose median is last week's incidence is hard to beat, and interval coverage degrades sharply in phases of rapid change while over-covering in flat phases — the second is exactly what §10.4 measures here |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| UK Health Security Agency weekly influenza and COVID-19 surveillance reports (week 52 / week 1 editions) and Ireland's HPSC integrated respiratory virus bulletin (week 52) | https://www.gov.uk/government/statistics/national-flu-and-covid-19-surveillance-reports-2025-to-2026-season/national-flu-and-covid-19-surveillance-report-24-december-2025-week-52 ; https://www.hpsc.ie/a-z/respiratory/acuterespiratoryinfection/surveillance/integratedreports/IRV_bulletin_week_52_2025.html | the general finding that surveillance indicators typically **dip between Christmas and New Year** through changed testing, reporting and health-seeking behaviour, and that this is a caution on interpretation rather than a quantified adjustment. Used *only* to justify `SD_HOLIDAY` width on +1 and, qualitatively, the discounting of the two conditioned days (`GAP_INFORM`) — never a shift of a median |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to situation reports from late May/early June, more than six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number |

A 2026-12-29 search for a **December** scenario update or numerical projection for this
outbreak returned nothing newer than the 2 November CDC CFA assessment; no WHO Disease
Outbreak News for this event appeared with a date later than the ones already carried.

**No web source supplied a current-outbreak count that is used here.** Every figure in
this forecast traces to `data/processed/DRC_numerical_data_daily.csv`, to the repository's
own extracted summaries, or to the repository's own pipeline metadata. The ECDC totals
quoted above are used *only* to show that an independent external tracker reproduces the
reference series exactly.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source
mixes such material with public-health context, only the high-level population-level
finding was used — for example the *count* of samples analysed in a province and the
*share* that returned positive, never how a sample is processed; the *number* of people
vaccinated and the *share* of a target reached, never what is administered or how.

### 1.3 Where the series and the external trackers agree

ECDC's 23 December update carries 13 759 / 6 917 for DRC as of 21 December, which is this
series' 2026-12-21 row **to the unit**; its 17 December update carried 13 392 / 6 710, the
2026-12-15 row to the unit. There is **no external disagreement about the level** at this
anchor, so the deaths-only `P_HARM` branch that earlier runs carried stays at **0.000**.

What is still open is the reconciliation of the national database. INSP names, on 20, 21,
23, 24, 25, 26 and 27 December, a strong heterogeneity of the completeness, the promptness
and the **reconciliation** of the data, tables "frozen at 10 or at 19 December",
discrepancies between totals, reconciliation gaps between the laboratory syntheses and the
databases, and (in the spread extraction) **280–285 confirmed deaths in Ituri treatment
centres still to be allocated by health zone**. That last item is an *intra-provincial*
attribution problem, not an unreported national total, so it does not move the central
path; the risk is carried as a strictly positive `P_BACKLOG_WK` (§11).

---

## 2. Frame

```
forecast_date        2026-12-29   (runtime contract)
information cutoff   2026-12-29T01:14Z
country              DRC only
anchor_date          2026-12-25   (Friday) - the latest date on or before the cutoff on
                                  which the series reports either cumulative confirmed
                                  metric
anchor               14 001 cumulative confirmed cases
                      7 066 cumulative confirmed deaths      (CFR 50.47 %)
horizons             +1  2027-01-03   days_from_anchor  9    window 2026-12-26..2027-01-03  (9 days)
                     +2  2027-01-10   days_from_anchor 16    window 2027-01-04..2027-01-10  (7 days)
                     +3  2027-01-17   days_from_anchor 23    window 2027-01-11..2027-01-17  (7 days)
                     +4  2027-01-24   days_from_anchor 30    window 2027-01-18..2027-01-24  (7 days)
```

`new` at +1 is the increase from 2026-12-25 (exclusive) to 2027-01-03 (inclusive) — the
nine-day bridging interval. `new` at +2…+4 is the increase over the seven days ending on
the horizon date. `cumulative` is the reported cumulative count on the horizon date. All of
this is asserted by the script.

### 2.1 Why the anchor is 2026-12-25 and not 2026-12-27

The series carries rows dated 2026-12-26 and 2026-12-27. The 12-26 row carries only
`national_suspected_cases_in_isolation` (229); the 12-27 row carries
`national_cumulative_recovered_cases` (3 963) and `national_suspected_cases_in_isolation`
(900). **Neither carries a cumulative confirmed case or death value.** The task's rule —
the latest date on or before the cutoff on which the series reports either cumulative
confirmed metric — therefore gives **2026-12-25**, and `days_from_anchor` are 9/16/23/30.
The script asserts both rows exist and that neither is in the confirmed dictionaries.

### 2.2 The two blank rows are not empty — and the reading is now validated

This is the substantive methodological change of this run.

`data/processed/DRC_numerical_data_daily_metadata.json` records what the grid parser
actually found in the two sitreps:

| sitrep | parsed `..._confirmed_cases` | parsed `..._confirmed_deaths` | also parsed |
|---|---|---|---|
| N226, 26-12-2026 | **47** | **34** | suspects in isolation 229 |
| N227, 27-12-2026 | **59** | **26** | recovered 3 963, suspects in isolation 900 |

Both were dropped by the pipeline's non-decreasing rule, because 47 and 59 are far below a
cumulative that stands at 14 001. The 2026-12-22 run hypothesised that such values are the
**new counts of the day** read out of a changed grid, and recorded its own instance of the
event — 2026-12-19, parsed as 71 cases and 43 deaths — in its parameter block, while
*declining to use it* (`DEC19_CONDITION = 0`).

**That hypothesis has now been tested out of sample and passed exactly.** The series has
since been completed for 2026-12-19:

```
cases   13 566 (18 Dec)  ->  13 637 (19 Dec)   = +71     parser read 71
deaths   6 800 (18 Dec)  ->   6 843 (19 Dec)   = +43     parser read 43
```

The script reads 71 and 43 back out of `reasoning/code/2026-12-22_numbers_model.py` with a
regular expression and asserts them against the series' realised increments, so the
validation is reproduced on every run rather than asserted in prose.

**What this run does with it.** On a fraction `P_GAPTRUE = 0.80` of Monte-Carlo paths, the
first two days of the +1 window are **pinned** to 47 + 59 = **106 cases** and
34 + 26 = **60 deaths**; those two days carry no forecast noise at all. On the other 20 %
of paths the nine days are simulated as usual. `P_GAPTRUE` is high but not 1 for one
concrete reason: the 26 December parse *also* returned **229** suspects in isolation, far
outside the recent 846–1 143 range, so that day's grid read is demonstrably partly wrong,
whereas the 27 December parse returned a recovered count (3 963, i.e. +18 on the anchor's
3 945 over two days) and an isolation count (900) that are both coherent.

**The anchor does not move.** The published series reports no cumulative confirmed value on
either date, so `anchor_date` stays 2026-12-25 and `days_from_anchor` stay 9/16/23/30, as
the task's rule requires. The metadata enters only as a conditioning of the first two days
of the bridging window. If the reading is right, the series will show **14 107 / 7 126** on
2026-12-27 once those rows are completed — and the 2026-12-19 precedent says such rows do
get completed, within the week, at exactly the value the sitrep carried.

**How much the two days are allowed to move the rest.** `GAP_INFORM = 0.50`. On a
conditioned path the two pinned days are compared with what that path's own intensity
predicted for them, and the path is reweighted by a **discounted (power) Gaussian
likelihood** with exponent 0.50. The likelihood's own sd is 0.1550 in logs for cases and
0.1701 for deaths (a Poisson term 1/obs plus a gamma over-dispersion term scaled to a
two-day window), so even at full weight the two days are weak evidence. The discount is
there because the two days are Boxing Day and the Sunday after Christmas and the in-repo
laboratory volumes say a large part of their deficit is deferred throughput, not a lower
level (§3.3): North Kivu analysed 287, 230 and 208 samples on 25, 26 and 27 December
(−28 %) while new-sample positivity *rose* 13 % → 17 % → 21 %. Deferred counts come back; a
level change does not. `GAP_INFORM = 0` and `= 1` are both in the sensitivity table (§12)
and move the +1 median by about ±6 cases.

The importance weights are normalised within the conditioned branch so the branch keeps
exactly its 80 % share; the realised effective sample size is **188 402 of 200 000**
(asserted to exceed 70 % of N).

---

## 3. The series the forecast starts from

Anchor-aligned (Friday) weekly totals, k = 0 being the week ending at the anchor:

| k | week ending | new confirmed cases | new confirmed deaths | deaths/cases |
|---|---|---|---|---|
| 0 | 2026-12-25 | **435** | **266** | 0.6115 |
| 1 | 2026-12-18 | 408 | 225 | 0.5515 |
| 2 | 2026-12-11 | 490 | 286 | 0.5837 |
| 3 | 2026-12-04 | 414 | 264 | 0.6377 |
| 4 | 2026-11-27 | 492 | 250 | 0.5081 |
| 5 | 2026-11-20 | 446 | 243 | 0.5448 |
| 6 | 2026-11-13 | 438 | 230 | 0.5251 |
| 7 | 2026-11-06 | 464 | 244 | 0.5259 |
| 8 | 2026-10-30 | 538 | 255 | 0.4740 |
| 9 | 2026-10-23 | 461 | 267 | 0.5792 |
| 10 | 2026-10-16 | 501 | 221 | 0.4411 |
| 11 | 2026-10-09 | 472 | 235 | 0.4979 |
| 12 | 2026-10-02 | 453 | 228 | 0.5033 |

Thirteen consecutive weekly case totals inside **408–538**. The last ten daily case
increments are 53, 48, 73, 71, 72, 50, 69, 47, 71, 55; the last ten daily deaths are
31, 26, 33, 43, 36, 38, 38, 19, 47, 45.

### 3.1 Reporting-artefact checks (all printed by the script)

* **Gaps.** Three dates in the last 120 days have no row at all: 2026-10-07, 2026-10-08
  and 2026-11-02. Each gap's cumulative increment is spread evenly over the days it covers
  before any weekly aggregate is formed, so a missed sitrep does not distort a weekly
  total.
* **No downward revision, ever.** The cumulative series is non-decreasing across all 215
  rows (asserted).
* **Day of week.** Over 56 days the raw factors are Mon 0.950, Tue 1.085, Wed 1.050,
  Thu 0.982, Fri 0.948, Sat 0.958, Sun 1.026 — a ±9 % band. They are damped by
  `DOW_DAMP = 0.50` (square root) and renormalised to mean 1, giving Mon 0.975, Tue 1.042,
  Wed 1.025, Thu 0.991, Fri 0.974, Sat 0.979, Sun 1.013. Damping is deliberate: the raw
  pattern is estimated from 56 noisy days and is not stable enough to be taken at face
  value.
* **The tail is not depressed.** The two days to the anchor run 64.0/day DOW-adjusted
  against 61.4/day for the five before — a ratio of **1.043**. There is no end-of-series
  truncation signature to correct for.
* **Christmas Day itself was a normal reporting day**: 55 confirmed cases, against a
  trailing seven-day mean of 62.1 (asserted to exceed 80 % of it).

### 3.2 The strikes — and why they no longer discount the trailing week

From `context_summary.json` and `npi_summary.json` (INSP daily reporting, 17–27 December):

* the strike of the **response providers** was **lifted in the evening of 17 December**, so
  the whole of the trailing week (19–25 December) is post-strike;
* the **points of control** of Beni, Oicha and Mabalako were still on strike over bonuses
  unpaid for more than three months on 20 and 21 December — a points-of-**entry** function
  (traveller screening), not case-finding;
* a strike of the **infection-prevention supervisors of the Bas-Uele health zones** ran
  from 23 December and was still running on 27 December, and a "timid" strike of the Oicha
  decontamination team appears on 27 December. Bas-Uele carries **13 of the outbreak's
  14 001 confirmed cases**, so it cannot move the national count.

The three strike days of the previous anchor (15–17 December) ran **48.1 confirmed
cases/day DOW-adjusted against 62.1/day** across the seven post-strike days of the trailing
week — a −22.6 % gap, confirming in hindsight that the previous run was right not to read
that week as the level. **Unlike the previous run, this run does not discount the trailing
week at all.** It is 435 against the strike week's 408, and it is treated on its merits,
with 38 % of the weight in the level estimator.

### 3.3 Laboratory throughput and positivity — the countervailing evidence

Counts as quoted in the repository's own extracted summaries (INSP daily provincial
tables). Only counts and shares are used.

| date | North Kivu new samples (positives / samples) | NK total samples analysed |
|---|---|---|
| 2026-12-20 | 31 / 112 = 27.7 % | — |
| 2026-12-21 | 20 / 112 = 17.9 % | — |
| 2026-12-22 | (16 % reported, no numerator given) | 321 |
| 2026-12-23 | — | 309 |
| 2026-12-24 | (19.2 % reported) | 315 |
| 2026-12-25 | 23 / 178 = 12.9 % | 287 |
| 2026-12-26 | 16 / 96 = 16.7 % | 230 |
| 2026-12-27 | 25 / 117 = 21.4 % | 208 |

Pooled new-sample positivity over 20–27 December is **115 / 615 = 18.7 %**, against
**12.5 %** over 13–19 December and **9.8 %** on 11–12 December (both computed by the
2026-12-22 run from the same tables). North Kivu carries roughly 60 % of new national
confirmations. Two consequences, pointing in opposite directions:

1. flat-to-falling confirmed counts on a sample set testing positive **more** often is the
   signature of reduced ascertainment, not of falling transmission — which argues against a
   large negative trend read, and is why the three trend weights total only 0.40;
2. the specific 26–27 December deficit that the conditioning pins coincides with the
   lowest throughput of the month, so part of it is deferred counting — which is why
   `GAP_INFORM` is 0.50 and not 1.00.

No growth read is taken from this table (`W_LAB = 0`): INSP has published no single
national positives/samples line since 5 December, so there are still no two comparable
national blocks.

### 3.4 Publication calendar

**Christmas Day is the anchor**, so it lies outside every window. **New Year's Day
(2027-01-01) falls inside the +1 window**, so the holiday width term `SD_HOLIDAY` is
applied to +1 only (asserted: `HOLW == [0]`). The two DRC national holidays inside the
series produced **no** reporting dip — 30 June (Independence Day) reported 73 cases against
30 and 54 on the days either side, and 1 August (Parents' Day) 74 against 69 and 54 — and
INSP has published a sitrep on every Sunday and public holiday in the series. There is
therefore **no evidential basis for shifting the +1 median down for the holiday**; the risk
enters as extra width only.

The one earlier in-series precedent for a **lost row** (7 and 8 October, covered by the 9
October report) cost the series nothing: 8 728 on 6 October to 8 914 on 9 October is
62.0/day across the three days against 72.0/day for the seven days before. And 2026-12-19,
the previous run's lost row, was completed within the week at exactly the value its sitrep
carried. A lost row defers counts; it does not destroy them. That is also why the two blank
rows at this anchor do not threaten the **cumulative** targets at the horizons.

---

## 4. The level at the anchor (`L0`)

`L0` is an exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with **that metric's own** projected weekly growth rate, so the
level and the projection use the same trend by construction. Half-life
`LEVEL_HALFLIFE = 1.6` weeks gives weights 1.0000, 0.6484, 0.4204, 0.2726, 0.1768, 0.1146
(sum 2.6329) — **38 % of the weight on the trailing week**.

```
cases   totals 435 408 490 414 492 446, de-trended at -0.4824 %/wk
        -> L0_CASES  = 435.39 per week = 62.198 per day
deaths  totals 266 225 286 264 250 243, de-trended at +0.7845 %/wk
        -> L0_DEATHS = 258.70 per week = 36.957 per day
        psi0 = L0_DEATHS / L0_CASES = 0.5942
```

Diagnostics the script asserts: `L0_CASES` is **1.0009 ×** the trailing week and **0.9799 ×**
the trailing three-week mean — i.e. the level estimator is, to within 2 %, three-week
persistence, not an extrapolation. `L0_DEATHS` is 0.9725 × the trailing week and 0.9988 ×
the three-week mean. ψ₀ = 0.5942 sits between the six-week pooled ratio (0.5713) and the
trailing week's (0.6115), above the three-week pooled 0.5829 — the trailing week's ψ is the
highest of the last four and the de-trending at a positive `G_DEATHS` pulls ψ₀ up towards
it.

---

## 5. Growth reads for cases (`G_CASES`)

| read | value (%/week) | weight |
|---|---|---|
| `G_BASE` persistence (growth = 0) | +0.000 | **0.60** |
| `G_GLM` 42-day quasi-Poisson GLM on daily counts with damped DOW offset (dispersion 2.92) | −1.677 | 0.16 |
| `G_WK` log-linear fit to the 6 trailing weekly totals | −1.480 | 0.10 |
| `G_3WK` 3-week aggregate 1 352 → 1 333 (−1.41 % over 3 weeks) | −0.472 | 0.14 |
| `G_LAB` testing denominator — **dropped** (§3.3) | 0.000 | 0.00 |

```
G_CASES = 0.16(-1.677) + 0.10(-1.480) + 0.14(-0.472) = -0.4824 %/week
```

(2026-12-22 run: −0.329; 2026-12-15 run: +0.099.)

**Why the trend weights go up, but only a little.** They rise from 0.14/0.08/0.12 (total
0.34) to 0.16/0.10/0.14 (total 0.40). The case for raising them: the fitted slope is
negative at **every** window length for the second run running, and this time the trailing
week is not strike-contaminated, so the negative reads are clean rather than artefactual.
The case against raising them further, all of it printed by the script:

* the reads still span a factor of **23** in magnitude (−0.11 to −2.61 %/week), so the
  *sign* is settled and the *size* is not;
* the **median** read is −1.20 %/week against −1.54 a week ago — the signal is, if
  anything, slightly weaker;
* the script's own backtest (§6) still finds a **flat** projection has the lowest rmse at
  every horizon in all three origin samples, and the advantage widens monotonically as the
  trend multiplier rises;
* the laboratory evidence (§3.3) says the flatness is partly ascertainment;
* the Poisson GLM is alignment- and window-sensitive: −1.291 at 28 days, −1.677 at 42,
  −0.786 at 56.

`PHI = 0.85` damps the trend weekly, so the instantaneous case growth runs
−0.410 %, −0.349 %, −0.296 %, −0.252 % per week at +1…+4. The damping follows Funk et al.:
trend estimates that are useful at one to two weeks deteriorate rapidly beyond.

---

## 6. Backtest of the point rule (86 rolling origins, 9/7/7/7 windows)

The script re-runs its own level-and-trend rule at every origin from 2026-09-01 (n = 86),
2026-10-01 (n = 56) and 2026-10-20 (n = 37), with the identical 9/7/7/7 window structure,
and scores log(observed/predicted). `gmul` multiplies the metric's own fitted six-week
slope in both the level de-trending and the projection, so `gmul = 0` is pure persistence
and `gmul = 1` is the full fitted slope. This run's blend is equivalent to **gmul = 0.33**
for cases and **1.27** for deaths.

Origins from 2026-09-01, mean rmse over the four horizons:

| gmul | cases | deaths |
|---|---|---|
| 0.00 | **0.124** | **0.154** |
| 0.30 | 0.129 | 0.157 |
| 0.45 | 0.134 | 0.163 |
| 0.70 | 0.148 | 0.180 |
| 1.00 | 0.169 | 0.207 |

The same ordering holds in both later samples (asserted for cases in all three). The
flat rule's bias is mildly **negative** for cases in the recent samples (−0.02 to −0.06),
i.e. a flat rule has over-predicted cases by 2–6 %; `G_CASES = −0.482 %/week` carries part
of that and the regime mixture carries the rest as width.

A sweep over the level window (cases, flat, origins from 2026-09-01) gives mean rmse
0.1236 at `LEVEL_NWK = 10, HALFLIFE = 1.6` against **0.1244** at this run's 6 / 1.6 — a
0.7 % gap, so 6 / 1.6 is kept for continuity with the seven previous runs (asserted to be
within 3 % of the optimum).

---

## 7. Which intervention effects the evidence supports inside the window

**None that would bend the reported-count curve inside four weeks, and the script applies
none.** The evidence, all in-repo except where marked:

* **Vaccination is Ervebo, compassionate, supply-limited and shrinking in reach.** From
  the pharmaceutical extraction (latest report date 2026-12-28): Haut-Uele at ~95 % of its
  frontline-provider target with **no dose remaining** and vaccination **stopped for budget
  overrun**; Tshopo in **total Ervebo stock-out**; Ituri's scheme at 6 283 of an 8 000
  target (78.5 %) with the frontline-provider campaign **and the Ervebo/Bundibugyo
  cross-immunity study suspended pending national supply**; Bas-Uele's ultra-cold-chain
  units not operational and its vaccination funds unavailable. CDC CFA (web, 2 November)
  states that there is **no approved
  vaccine against Bundibugyo virus and no vaccine or therapeutic has demonstrated
  effectiveness against it**, and that whether an existing Ebola vaccine works against this
  strain is unclear. A supply-constrained campaign of a product with no demonstrated
  effectiveness against this virus, reaching tens of thousands in an outbreak of 14 001
  confirmed cases across eight provinces, is not a basis for a measurable bend in national
  reported counts inside four weeks.
* **Non-pharmaceutical performance is flat to deteriorating, not improving.** Contact
  follow-up recovered after the 17 December lifting but to the high 70s, not above it;
  North Kivu declared 65 burial deferrals on 27 December (57 of them at Beni) against 76
  alerts; ring-decontamination cover **fell** on 27 December to 26 of 75 rings (35 %) and
  12 of 59 households (20 %), with Oicha recording a complete failure; Tshopo reports 87 %
  of validated alerts not isolated; Sud-Ubangi has only 46.6 % of its points of entry and
  control activated. Five contaminated front-line providers were recorded in North Kivu on
  26 December and high-risk exposures among care staff at Kalunguta and Beni on 27
  December.
* **CDC CFA's standing assessment names no indicator consistent with rapid control** and
  judges the very-large sustained-transmission scenario most likely.

The consequence in the model is a near-symmetric regime mixture (`P_CONTROL = 0.28`,
`P_EXPANSION = 0.26`, each a ±2.8 %/week shift switched on after the first window) rather
than a drift term, and **no imposed turning point**. The mild asymmetry — 2 points more
weight on control than on expansion — is the only concession to two runs of uniformly
negative case slopes; §12 shows that making it exactly symmetric moves the +4 cumulative
by 2 cases.

---

## 8. Deaths

Deaths are **not** forecast independently. Each path carries
ψ(t) = deaths per lag-weighted confirmed case, anchored at ψ₀ = `L0_DEATHS / L0_CASES` and
drifting at `G_PSI`.

**Lag kernel.** The cross-correlation of the 7-day-smoothed logs over the last 100 days is
0.515, 0.453, 0.356, 0.283 at lags 0, 1, 2, 3 — peaking at lag 0 and decaying monotonically
(asserted). That is what the series looks like when a large share of confirmed deaths are
community deaths confirmed post mortem, so one event enters both series on the same day.
`LAG = (0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01)`, unchanged.

**ψ drift.** The weekly ψ series (last 14): 0.611, 0.551, 0.584, 0.638, 0.508, 0.545,
0.525, 0.526, 0.474, 0.579, 0.441, 0.498, 0.503, 0.469. Pooled over consecutive three-week
blocks it rises monotonically: 0.5042 → 0.5062 → 0.5599 → **0.5829** (asserted). The drift
rate is the mean over five windows of the **empirical-Bayes-shrunk** log-linear slope, the
shrink being 1 − SE²/slope² from the regression's own residuals:

| window | raw %/wk | SE | t | EB shrink | shrunk %/wk |
|---|---|---|---|---|---|
| 6 | +2.097 | 1.953 | +1.07 | 0.133 | +0.279 |
| 8 | +2.065 | 1.034 | +2.00 | 0.749 | +1.547 |
| 10 | +1.566 | 0.884 | +1.77 | 0.681 | +1.066 |
| 12 | +2.008 | 0.681 | +2.95 | 0.885 | +1.777 |
| 14 | +1.806 | 0.504 | +3.58 | 0.922 | +1.665 |

`G_PSI = +1.2669 %/week` (2026-12-22 run: +1.3040). The rule is unchanged; only the data
moved it, and barely.

```
G_DEATHS = G_CASES + G_PSI = -0.4824 + 1.2669 = +0.7845 %/week
```

Cross-check: blending the three growth reads **directly on deaths** (GLM +0.942, 6-week
+0.618, 3-week +0.869) gives +0.3342 %/week, within 0.45 points/week of the implied
+0.7845 (asserted within 1.5). The implied route is used because it keeps cases and deaths
coherent on every path.

**Pre-anchor input to the kernel.** The seven days before the anchor feed the kernel as a
50/50 blend of the raw reported day and the DOW-shaped level (`PREANCHOR_RAW_W = 0.50`).
§12 shows this is worth at most 1 death at any horizon.

---

## 9. The central path and how the published medians follow from it

Unconditioned deterministic central path (before any shock or conditioning):

| horizon | window | days | new cases | new deaths | deaths/cases |
|---|---|---|---|---|---|
| +1 | 2026-12-26 … 2027-01-03 | 9 | 557.5 | 333.2 | 0.5977 |
| +2 | 2027-01-04 … 2027-01-10 | 7 | 432.0 | 262.1 | 0.6067 |
| +3 | 2027-01-11 … 2027-01-17 | 7 | 430.6 | 263.5 | 0.6119 |
| +4 | 2027-01-18 … 2027-01-24 | 7 | 429.4 | 264.7 | 0.6164 |

The +1 figure is not "a week and a bit": the nine days carry **1.2847 weeks** of DOW
exposure (two Saturdays and two Sundays), so the level alone gives 62.198/day × 8.993
DOW-weighted days = 559.3, which the −0.4 %/week drift across the window takes to
**557.5**.

Conditioned on the metadata reading, the +1 window becomes
**106 (observed 26–27 Dec) + 433.7 (simulated 28 Dec – 3 Jan) = 539.7** cases and
**60 + 256.1 = 316.1** deaths. The two observed days carry 106.0 cases against the 123.8
the unconditioned path expects for them (**−14.4 %**) and 60.0 deaths against 73.0
(**−17.8 %**).

Reality checks the script prints:

* the **nine days ending at the anchor** reported 556 cases and 325 deaths; the
  unconditioned central +1 path is 557.5 and 333.2 (+0.3 %, +2.5 %);
* the **21 days ending at the anchor** ran 63.48 cases and 37.00 deaths a day; nine days at
  that rate is 571.3 and 333.0, against which the central +1 path is −2.4 % and +0.1 %.

**From central path to published median.** A deterministic 0.80/0.20 mixture of the two +1
central paths is 0.80(539.7) + 0.20(557.5) = **543.3** cases. The published median is
**539**, about 0.8 % lower, for two reasons that the sensitivity table isolates: the
median of an 80/20 mixture of two lognormals is not the weighted mean of their medians
(with `GAP_INFORM = 0` the published median is 546, *above* 543.3, because the 20 % upper
branch pulls the 50th percentile up), and the `GAP_INFORM = 0.50` likelihood reweighting
then tilts conditioned paths slightly downward, costing about 6 cases at +1 and 3 cases per
week at +2…+4. The same arithmetic gives 318 deaths at +1 against a deterministic mixture
of 0.80(316.1) + 0.20(333.2) = 319.5.

### 9.1 Median trajectory (as published)

| horizon | date | days | new cases | cum cases | new deaths | cum deaths | implied CFR |
|---|---|---|---|---|---|---|---|
| anchor | 2026-12-25 | — | — | 14 001 | — | 7 066 | 50.47 % |
| +1 | 2027-01-03 | 9 | **539** | **14 540** | **318** | **7 384** | 50.78 % |
| +2 | 2027-01-10 | 7 | **432** | **14 977** | **262** | **7 650** | 51.08 % |
| +3 | 2027-01-17 | 7 | **430** | **15 413** | **264** | **7 919** | 51.38 % |
| +4 | 2027-01-24 | 7 | **429** | **15 848** | **265** | **8 189** | 51.67 % |

At +1 the cumulative median is exactly anchor + new median (14 001 + 539 = 14 540;
7 066 + 318 = 7 384), and that identity is imposed at **every** quantile, as it must be
since the +1 cumulative is a deterministic function of the +1 increment on every path. At
+2…+4 the cumulative quantiles are the marginal quantiles of the path sums, which is why
14 540 + 432 = 14 972 but the published +2 cumulative median is 14 977: medians do not add,
and the two are computed from the same 200 000 paths.

### 9.2 90 % intervals, in rates

| metric | hz | 90 % band | median | per day (lo / med / hi) | implied sustained rate against `L0` |
|---|---|---|---|---|---|
| cases | +1 | 468 – 655 | 539 | 52.0 / 59.9 / 72.8 | −13.9 % … +12.2 %/wk |
| cases | +2 | 358 – 535 | 432 | 51.1 / 61.7 / 76.4 | −8.6 % … +9.0 %/wk |
| cases | +3 | 347 – 547 | 430 | 49.6 / 61.4 / 78.1 | −6.9 % … +6.9 %/wk |
| cases | +4 | 335 – 562 | 429 | 47.9 / 61.3 / 80.3 | −6.1 % … +6.0 %/wk |
| deaths | +1 | 263 – 404 | 318 | 29.2 / 35.3 / 44.9 | −18.3 % … +15.1 %/wk |
| deaths | +2 | 204 – 342 | 262 | 29.1 / 37.4 / 48.9 | −10.4 % … +12.2 %/wk |
| deaths | +3 | 200 – 354 | 264 | 28.6 / 37.7 / 50.6 | −7.8 % … +9.5 %/wk |
| deaths | +4 | 193 – 368 | 265 | 27.6 / 37.9 / 52.6 | −6.8 % … +8.2 %/wk |

For reference the last 13 anchor-aligned weekly totals ran 408–538 for cases and 221–286
for deaths. The +4 case band (335–562 per week) comfortably contains that whole observed
range and extends below it, which is the width the regime mixture is there to supply.

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-12-22 run against what has since been reported

Its +1 horizon was 2026-12-27 over the nine-day window 19–27 December. The series reports
19–25 December (7 of 9 days); the metadata reading of §2.2 supplies the other two.

| | observed 19–25 Dec | + metadata 26–27 Dec | = 9-day window | published median | percentile | log error |
|---|---|---|---|---|---|---|
| cases | 435 | +106 | **541** | 566 | **34** | **−0.045** |
| deaths | 266 | +60 | **326** | 328 | **48** | **−0.006** |

The implied cumulative on 2026-12-27 is **14 107 / 7 126** against published +1 cumulative
medians of 14 132 and 7 128 — a 25-case and 2-death miss on a nine-day bridging window.
Both rows land inside their own 50 % bands (asserted). Scored instead by the DOW-rescaling
rule the script also applies to partially observed windows (7 of 9 days, DOW share 0.7784),
cases sit at percentile 46 and deaths at 61.

**This is the best +1 this deliverable has published**, and it is worth being precise
about *how* right the previous run was. Expressed per DOW-weighted week, the realised
nine-day window is 541 / 1.2862 = **420.6**, which sits **between** the strike-depressed
trailing week it declined to anchor on (408) and the three-week mean it did anchor on
(437.3, which over that window implies 562.5). So the previous run's central judgement —
that 408 was a strike artefact and not the level — was right in direction, and its level
estimate of 438.2/week was still about 4 % high. That is a −0.045 log error on a nine-day
window, comfortably inside its own 50 % band, and it is one of the reasons this run lets
the clean trailing week count for more (§10.5).

### 10.2 The eight rows that became fully observable this week

Windows ending 2026-12-20:

| run | metric | hz | observed | median | percentile | log error |
|---|---|---|---|---|---|---|
| 2026-11-24 | cases | +4 | 431 | 424 | 52 | +0.016 |
| 2026-12-01 | cases | +3 | 431 | 460 | 33 | −0.065 |
| 2026-12-08 | cases | +2 | 431 | 456 | 32 | −0.056 |
| 2026-12-15 | cases | +1 | 499 | 527 | 31 | −0.055 |
| 2026-11-24 | deaths | +4 | 244 | 243 | 51 | +0.004 |
| 2026-12-01 | deaths | +3 | 244 | 244 | 50 | +0.000 |
| 2026-12-08 | deaths | +2 | 244 | 262 | 32 | −0.071 |
| 2026-12-15 | deaths | +1 | 281 | 306 | 28 | −0.085 |

All eight inside the 50 % band; all eight at or below the median; the two oldest (the
2026-11-24 run's +4 rows) essentially exact. The pattern — recent runs slightly high,
older runs exact — is the fingerprint of the mid-December strike dip working its way out of
the windows.

### 10.3 Rows still only partially observable at this anchor

| run | metric | hz | days seen | observed → DOW-rescaled | median | percentile | log error |
|---|---|---|---|---|---|---|---|
| 2026-12-01 | cases | +4 | 5/7 | 292 → 408.2 | 458 | 25 | −0.115 |
| 2026-12-08 | cases | +3 | 5/7 | 292 → 408.2 | 455 | 23 | −0.109 |
| 2026-12-15 | cases | +2 | 5/7 | 292 → 408.2 | 459 | 18 | −0.117 |
| 2026-12-22 | cases | +1 | 7/9 | 435 → 558.8 | 566 | 46 | −0.013 |
| 2026-12-01 | deaths | +4 | 5/7 | 187 → 261.4 | 244 | 63 | +0.069 |
| 2026-12-08 | deaths | +3 | 5/7 | 187 → 261.4 | 265 | 47 | −0.014 |
| 2026-12-15 | deaths | +2 | 5/7 | 187 → 261.4 | 274 | 39 | −0.047 |
| 2026-12-22 | deaths | +1 | 7/9 | 266 → 341.7 | 328 | 61 | +0.041 |

The three case rows at percentile 18–25 all cover the **same** five days (21–25 December)
rescaled by a DOW share of 0.7153, so they are one observation reported three times, not
three independent misses; and the two days they are missing (26–27 December) are exactly
the days the metadata says ran below trend. They are a caution, not a correction.

### 10.4 Every fully scorable run, and the error profile

Mean percentile of the observation, by run (all fully observable `new` rows): 2026-09-29
81.1; 2026-10-06 62.5; 2026-10-13 66.4; 2026-10-20 50.3; 2026-10-27 22.4; 2026-11-03 22.0;
2026-11-10 55.0; 2026-11-17 54.9; 2026-11-24 60.1; 2026-12-01 54.6; 2026-12-08 40.8;
2026-12-15 29.1.

Realised error profile over the 76 rows published from 2026-10-06 on:

| metric | hz | n | bias | sd | rmse |
|---|---|---|---|---|---|
| cases | +1 | 11 | +0.004 | 0.077 | 0.077 |
| cases | +2 | 10 | −0.010 | 0.109 | 0.109 |
| cases | +3 | 9 | −0.017 | 0.120 | 0.122 |
| cases | +4 | 8 | −0.031 | 0.109 | 0.113 |
| deaths | +1 | 11 | +0.013 | 0.125 | 0.125 |
| deaths | +2 | 10 | +0.019 | 0.149 | 0.150 |
| deaths | +3 | 9 | +0.035 | 0.165 | 0.169 |
| deaths | +4 | 8 | +0.014 | 0.148 | 0.149 |

Pooled bias: cases **−0.012**, deaths **+0.020** — the centre is close to unbiased on both
metrics (asserted within 3 log points for cases).

Pooled band coverage over the same 76 rows:

| nominal | 10 % | 20 % | 30 % | 40 % | 50 % | 60 % | 70 % | 80 % | 90 % |
|---|---|---|---|---|---|---|---|---|---|
| covered | 19.7 % | 39.5 % | 56.6 % | 71.1 % | **78.9 %** | 85.5 % | 94.7 % | 97.4 % | 100.0 % |

**Every band over-covers, at every level.**

### 10.5 What changed as a result

1. **The metadata reading is now used, not merely recorded.** The 2026-12-19 test passed
   exactly, so `P_GAPTRUE = 0.80` replaces the previous run's `DEC19_CONDITION = 0`. This
   is the single largest change: it moves the +1 case median down by 21 and the +1 death
   median down by 18 relative to ignoring the metadata (§12), and it narrows the +1 band.
2. **The trailing week is no longer discounted.** The strike that justified the previous
   run's discount was lifted before the week began, and the realised 15–17 December dip
   (−22.6 % DOW-adjusted) is now safely behind the level window's trailing week.
3. **The trend weights rise from 0.34 to 0.40 in total.** Two consecutive runs of
   uniformly negative case slopes, now uncontaminated, against a backtest that still
   prefers flat and laboratory evidence that says the flatness is partly ascertainment.
4. **All eight interval widths are cut.** The coverage table above has over-covered at
   every nominal level for several runs running and the realised error sds are well below
   the published ones. The ordinary-branch targets fall from (0.110, 0.124, 0.140, 0.166)
   to **(0.098, 0.110, 0.124, 0.147)** for cases and from (0.136, 0.158, 0.176, 0.198) to
   **(0.126, 0.147, 0.164, 0.185)** for deaths, achieved by multiplying all four shock
   scales by a single factor **0.82** found by a sweep over the whole profile. They are
   *not* cut all the way to the realised sds — see §11.

---

## 11. Uncertainty, and how it changes across horizons

The joint predictive law is 200 000 sampled paths. Each path carries, in this order:

| term | parameter | value | what it represents |
|---|---|---|---|
| persistent log-rate offset, entering as ε₀·(t/7) | `SD_OFFSET` | 0.0185 | a level error that grows with horizon |
| random walk on the log level, one step per window | `SD_RW` | 0.0365 | genuine drift in transmission/ascertainment |
| independent publication shock, one per window | `SD_REPORT` | 0.0394 | week-to-week reporting noise |
| extra publication shock on holiday windows (+1 only) | `SD_HOLIDAY` | 0.0246 | New Year's Day inside the +1 window |
| regime shift of ±2.8 %/week after the first window | `G_REGIME`, `P_CONTROL` 0.28, `P_EXPANSION` 0.26 | | a real turn in either direction |
| persistent ψ offset and per-window ψ innovation | `PSI_SPREAD` 0.020, `PSI_WALK` 0.088 | | the death/case ratio is noisier than the counts |
| gamma–Poisson count noise on each window total | `NB_CASES` 240, `NB_DEATHS` 285 | | CV = √(1/μ + 1/NB) ≈ 8.0 % at μ = 432 |
| reconciliation/backlog dump | `P_BACKLOG_WK` 0.050 scaled by window length (0.0643 at +1), median 130 cases, lognormal sd 0.65, 0.60 deaths per case | | one comparable event in 32 weeks (2026-07-22, +369 / +236 in a day), raised for the live reconciliation gaps of §1.3 |
| external-tracker disagreement | `P_HARM` 0.000 | | closed: ECDC reproduces the series exactly |

Achieved sd(log new) of the **ordinary, unconditioned** branch against target:

| metric | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| cases achieved | 0.0991 | 0.1100 | 0.1265 | 0.1455 |
| cases target | 0.098 | 0.110 | 0.124 | 0.147 |
| deaths achieved | 0.1316 | 0.1446 | 0.1622 | 0.1850 |
| deaths target | 0.126 | 0.147 | 0.164 | 0.185 |

All eight within the asserted tolerance of 0.011. The **published** sd, over all branches
and with the importance weights, is cases 0.1121 / 0.1329 / 0.1466 / 0.1636 and deaths
0.1384 / 0.1642 / 0.1793 / 0.1999.

**How the width changes across horizons, and why.**

* **+1 is the narrowest in both relative and absolute terms** (90 % ratio 1.400 for cases)
  even though it is a nine-day window spanning New Year. Two of its nine days are pinned to
  the metadata reading on 80 % of paths and carry no forecast noise at all, so only seven
  days are genuinely forecast. That narrowing is the forecast *using the extra
  information*; it is not a calibration choice, and the script says so explicitly. The
  residual +1 width is one publication shock, one random-walk step, the holiday term and
  count noise on seven days — plus the 20 % branch in which the metadata reading is wrong,
  which is what keeps the upper tail at 655.
* **+2 widens sharply** (ratio 1.494): the conditioning is gone, a second random-walk step
  has accumulated, and the regime mixture switches on.
* **+3 and +4 widen further but more slowly** (1.576, 1.678): the random walk and the
  persistent offset keep accumulating and the regime shift keeps compounding, but the
  trend damping `PHI` stops the central path itself from running away.
* **Deaths are wider than cases at every horizon** (1.536 → 1.907): they inherit all the
  case uncertainty through the lag kernel and add the ψ terms on top. The observed weekly
  log-sd of the death/case ratio over the last 12 weekly changes is of the order of 0.13,
  so `PSI_WALK = 0.088` remains **below** the raw observed dispersion — deliberately, since
  part of that dispersion is the count noise already modelled.

**Why the bands are not cut all the way to the realised error sds.** The realised sds
(§10.4) would justify roughly another 25 % trim. They are not taken at face value for two
reasons the script prints: the 76 rows are heavily overlapping — each week's four horizons
share one anchor, and consecutive runs forecast overlapping windows, so the effective
sample is a fraction of 76 — and they all come from an unusually flat stretch, thirteen
consecutive anchor-aligned weekly case totals inside 408–538, in which a persistence
forecast cannot miss by much. The published bands therefore keep a deliberate prudence
margin of roughly 1.2–1.4 × the realised sd, and the trim is made in stages across runs
rather than in one jump.

**Dependence between horizons.** Horizons are **not** independent. ε₀, the regime draw and
the random walk are shared along a path, so a path that runs high at +2 tends to run high at
+3 and +4; only the per-window publication shock, the per-window ψ innovation and the count
noise are independent. The cumulative quantiles are the marginal quantiles of the path
sums, computed from the same 200 000 paths — which is exactly why the +4 cumulative 90 %
band (15 613–16 162, a span of 549) is **narrower** than the sum of the four `new` 90 %
spans (187 + 177 + 200 + 227 = 791) would be if the increments were simply stacked: the
quantiles of a sum are not the sum of the quantiles.

---

## 12. Sensitivity of the published medians to every judgement call

Each row re-runs the whole script with one parameter overridden, at 60 000 paths, against a
60 000-path baseline (so the comparison is like for like; the published run uses 200 000).

| variant | new cases +1 | +4 | new deaths +1 | +4 | cum cases +4 | cum deaths +4 |
|---|---|---|---|---|---|---|
| **baseline (60 k)** | **540** | **429** | **318** | **265** | **15 848** | **8 189** |
| `P_GAPTRUE=0` — ignore the metadata entirely | 561 | 431 | 336 | 267 | 15 876 | 8 211 |
| `P_GAPTRUE=1` — trust it completely | 536 | 428 | 315 | 265 | 15 841 | 8 183 |
| `GAP_INFORM=0` — pin the two days, learn nothing from them | 546 | 431 | 321 | 267 | 15 862 | 8 196 |
| `GAP_INFORM=1` — full Bayesian update | 535 | 427 | 316 | 264 | 15 836 | 8 182 |
| trend weights ×0 (pure persistence) | 544 | 438 | 321 | 270 | 15 875 | 8 204 |
| trend weights ×2 (0.32/0.20/0.28) | 535 | 420 | 316 | 260 | 15 822 | 8 173 |
| `PHI=1.0` (no trend damping) | 541 | 435 | 317 | 259 | 15 864 | 8 172 |
| `LEVEL_HALFLIFE=1.0` | 537 | 427 | 318 | 264 | 15 840 | 8 187 |
| `LEVEL_HALFLIFE=3.0` | 542 | 431 | 319 | 266 | 15 858 | 8 191 |
| `LEVEL_NWK=10` (the backtest optimum) | 541 | 430 | 318 | 265 | 15 852 | 8 188 |
| `DETREND_ON=0` | 543 | 432 | 315 | 262 | 15 860 | 8 177 |
| `PSI_SHRINK_MUL=0` (no ψ drift at all) | 540 | 429 | 311 | 251 | 15 849 | **8 146** |
| `PSI_SHRINK_MUL=2` (double the ψ drift) | 539 | 429 | 326 | 279 | 15 848 | **8 233** |
| `P_BACKLOG_WK=0` | 536 | 425 | 315 | 262 | 15 822 | 8 172 |
| `PREANCHOR_RAW_W=0` | 540 | 429 | 319 | 265 | 15 848 | 8 189 |
| `PREANCHOR_RAW_W=1` | 540 | 429 | 318 | 265 | 15 848 | 8 188 |
| regime mixture exactly symmetric (0.27/0.27) | 540 | 430 | 318 | 265 | 15 850 | 8 189 |

Reading the table:

* **The conditioning is the biggest single lever at +1 and almost irrelevant at +4.**
  Ignoring the metadata entirely raises the +1 case median by 21 and the +1 death median by
  18; trusting it completely lowers them by 4 and 3. At +4 the whole range is 3 cases.
* **The ψ drift is the biggest lever on deaths**, worth ±14 deaths a week at +4 and ±43 on
  the +4 cumulative. That is why it is estimated by an empirical-Bayes rule with a
  documented shrink rather than chosen.
* **The growth blend is worth ±9 cases a week at +4**, i.e. the entire distance between
  pure persistence and double the trend weights is less than a quarter of the +4 90 %
  half-width. The forecast is not resting on the trend read.
* **Level-window choices are worth 2–5 cases.** Using the backtest optimum
  (`LEVEL_NWK = 10`) instead of 6 moves the +4 cumulative by 4 cases.
* **The backlog branch is worth 26 cases on the +4 cumulative median** — it is a right-tail
  term that nevertheless lifts the median slightly, as it should.
* **Nothing else moves a median by more than a few counts.**

---

## 13. Where the data were too thin for a defensible forecast

* **A testing-denominator growth read.** INSP has published no single national
  positives/samples line since 5 December. Provincial tables exist but are irregular (not
  every province reports a numerator and a denominator on every day), and within a single
  week a three-day/four-day split swings the implied rate by tens of per cent. `W_LAB = 0`,
  and the positivity evidence of §3.3 is used only to **bound the trend weights and the
  `GAP_INFORM` discount**, never to set a growth rate.
* **Whether the two conditioned days will be completed in the series at all, and when.**
  The 2026-12-19 precedent says yes, within a week, at exactly the sitrep value — one
  observation. `P_GAPTRUE = 0.80` and the 20 % unconditioned branch carry that uncertainty;
  `SD_HOLIDAY` on +1 carries the risk that a *horizon* date loses its row.
* **Any quantitative vaccine or therapeutic effect.** There is no approved vaccine against
  Bundibugyo virus, no demonstrated effectiveness for any product against it, the Ituri
  cross-immunity study is suspended for supply, and Haut-Uele and Tshopo are out of doses.
  No effect is modelled and none should be inferred from these numbers.
* **The provincial composition of the national count.** North Kivu's share of new
  confirmations has been rising, and its ψ is far higher than Ituri's (ECDC's 23 December
  provincial table implies a cumulative CFR of 57.2 % in Nord-Kivu against 47.9 % in Ituri).
  A compositional shift would move national ψ without any change in either province. This
  is modelled only as ψ drift and ψ noise, not as an explicit two-province model — the
  series in `data/processed/` is national, and a provincial model would have to be built on
  the qualitative extractions, which are not a counts series.
* **Anything beyond four weeks.** Funk et al. and this deliverable's own backtest both say
  calibration degrades quickly past two weeks; the +3 and +4 bands are wide for that reason
  and should not be read as precision.

---

## 14. Self-check

* Ordering holds and all values ≥ 0 in all 16 rows (asserted row by row).
* `new` covers the 9-day bridging interval at +1 (2026-12-26 … 2027-01-03) and 7 days at
  +2…+4 (asserted).
* Cumulative quantiles are ≥ the anchor and non-decreasing across horizons; at +1,
  cumulative = anchor + new at **every** quantile (asserted for both metrics).
* 16 data rows; header byte-identical to `forecasts/numbers/2026-12-22_full.csv` (asserted).
* Every CSV value is produced by `reasoning/code/2026-12-29_numbers_model.py`; every
  current-outbreak figure traces to `data/processed/DRC_numerical_data_daily.csv` or
  `data/processed/DRC_numerical_data_daily_metadata.json`; every web input is cited in §1.2
  with its URL and date.
* 186 self-checks run, 0 failed.
