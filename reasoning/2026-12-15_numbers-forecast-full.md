# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-12-15 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands on 2026-12-15; nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-12-15_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-12-08_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-12-15_numbers_model.py`
(identical copy at `forecasts/numbers/2026-12-15_numbers_model.py`)

```
python3 reasoning/code/2026-12-15_numbers_model.py                  # the published run
python3 reasoning/code/2026-12-15_numbers_model.py --no-write       # same, writes nothing
python3 reasoning/code/2026-12-15_numbers_model.py PSI_SHRINK_MUL=0 # any parameter overridden
python3 reasoning/code/2026-12-15_numbers_model.py --npath=40000    # fast, non-published
```

Deterministic (seed 20261215, 200 000 Monte-Carlo paths), pure standard library, no network,
runs in about 14 s. Two consecutive runs write a byte-identical CSV
(md5 `eb32e33ba685610d600ed0016d8aea1a`). The script prints its whole derivation, backtests its
own point rule over 74 rolling origins **with this run's 8/7/7/7 window structure**, scores
every prior run in `forecasts/numbers/`, runs **174 self-checks** and exits non-zero if any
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

**The plateau held for a seventh week and the case trend has lost its downward tilt;
deaths are still drifting up.** Anchor-aligned (Saturday) weekly confirmations now run
**452 → 440 → 497 → 445 → 456 → 453** (k = 0 … 5 back from the anchor) and weekly confirmed
deaths **266 → 276 → 246 → 242 → 245 → 220**. Four things drive this run:

* **Last week's forecast was right on both metrics.** The 2026-12-08 run's `+1` window
  (2026-12-06 … 2026-12-13) is 7/8 reported. Rescaled by the day-of-week weight of the seven
  reported days, the observation sits at the **45th percentile for cases** (519.1 against a
  median of 526) and the **55th for deaths** (305.5 against 300). The 2026-12-08 run's one
  substantive change — replacing a hand-chosen ψ shrink with an empirical-Bayes rule, which
  raised `G_PSI` from +0.551 to +1.373 %/week — is **vindicated**: the 2026-12-01 run's `+1`
  deaths row, now fully observable, landed at the **93rd percentile** (302 observed against a
  median of 242). The rule is kept unchanged and now reads **+1.609 %/week**.
* **The case trend blend has changed sign, and it barely matters.** The three-week case
  aggregate went from **−2.12 %** a week ago to **+2.58 %** now, so the one read that was
  pulling the blend down is pulling it slightly up. `G_CASES` goes from **−0.350 %/week to
  +0.099 %/week** — a sign change worth, by the slope of the sensitivity table in §12
  (≈57 cases per %/week), about **25 cases in 15 000** at `+4`. The honest description is
  unchanged: flat.
* **The last two reported days are low, and the laboratory counts say that is real.** 53 and
  52 confirmations on 11 and 12 December against a prior-five-day mean of 69.4 (raw ratio
  0.756; 0.802 after day-of-week adjustment). New-sample positivity in North Kivu and Ituri
  fell from 17.5 % (6–10 Dec) to **9.8 %** (11–12 Dec) **on the largest new-sample
  denominators of the week**. A backlog or a throughput failure raises the numerator on a
  smaller denominator; this lowered it on a larger one. **No upward bridging correction** — and
  no downward trend weight either, because the two-day tail diagnostic flips sign with the
  sample window (§3.1).
* **The standing external disagreement has closed, and a new revision risk has opened.**
  ECDC's 2026-12-10 update carries **12 956 confirmed cases and 6 445 confirmed deaths** for
  DRC as of 9 December — exactly this series' 2026-12-08 row — so the `P_HARM` branch the
  2026-12-08 run carried for the Africa CDC / ECDC "+314 Ituri deaths" track is **removed**.
  In its place, INSP reports on **every day from 6 to 12 December** that a harmonisation and
  reconciliation of the national database with the Ituri and Tshopo provincial bases is under
  way with a validation meeting still to be held, and that "the figures currently published for
  Ituri and Tshopo may still be revised". `P_BACKLOG` rises from 0.034 to **0.050** per window.

**Headline numbers.** DRC cumulative confirmed cases **13 210 → 15 134** (90 % 14 844–15 504)
and confirmed deaths **6 598 → 7 749** (90 % 7 559–7 993) by 2027-01-10. Window increments are
**527 / 459 / 460 / 460** cases (the first over 8 days, the rest over 7) and
**306 / 274 / 277 / 280** deaths — flat cases, slowly rising deaths, implied CFR drifting from
49.95 % to 51.20 %.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, ψ, the day-of-week factors, the reporting-artefact checks, the 74-origin backtest and the scoring of every prior run |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` record for the DRC national database: INSP reports on **each of 6, 7, 8, 9, 10, 11 and 12 December** that harmonisation and reconciliation of the national MVE-17 base with the Ituri and Tshopo provincial bases is under way, with a validation meeting with stakeholders still to be held, **493 Ituri confirmed deaths still carried on a "to be allocated" line**, and that "the figures currently published for Ituri and Tshopo may still be revised" (§1.3, `P_BACKLOG`). The daily provincial laboratory counts for 6–12 December used in §5.5. Reporting completeness: South Kivu absent from the national alert table on 6, 7 and 8 December; Sud-Ubangi's, Bas-Uele's and Nord-Ubangi's contact indicators "not available" on most days; Haut-Uele point-of-entry completeness collapsing to **29.4 % (5 of 17 points)** on 12 December; only **23 of Ituri's 36 health zones** reporting to the surveillance pillar on 12 December; the national claim of 100 % alert verification on 12 December inconsistent with Ituri's own 96.4 %. Contacts under follow-up back up to **31 420 (11 Dec) and 31 353 (12 Dec)** after the early-December collapse, at a follow-up rate of 82.8 % then 82.0 %, below the 95 % threshold, with Haut-Uele at 73.9–75.4 % and North Kivu at 78.5–78.8 %. The `risk_assessment` record for DRC with latest report date **2026-12-09**, carrying both WHO's 2026-11-15 situation interpretation and INSP's daily key messages for 6–9 December |
| `data/npi-summaries/npi_summary.json` | the provincial laboratory counts for 6–12 December quoted in §5.5 (positives and samples by sample type, North Kivu, Ituri, Haut-Uele, Tshopo, Bas-Uele, Nord-Ubangi); Tshopo's analysis backlog (46 samples collected over 7–11 December for one valid result) and its burial deficit (17 community burial alerts on 11 December for one swab and no complete burial; 12 alerts on 12 December for three swabs and none completed); Bas-Uele carrying 36 samples in transit between health-zone offices and the laboratory; North Kivu case-management census |
| `data/pharma-summaries/pharma_summary.json` | vaccination to 2026-12-11 (§7): North Kivu cumulative 7 731 (8 Dec) → **8 019** (9 Dec) persons vaccinated, of whom 6 897 frontline providers and 1 122 contacts, with stock falling 2 768 → 2 480 → 2 134 → **1 621** doses over 8–11 December; Haut-Uele resuming after its stock-out and rising 6 099 → **6 559** (9 Dec, 87.8 % coverage, 3 541 doses remaining); Tshopo at **16 663** vaccinated; Tshopo's cumulative **86** confirmed patients under experimental therapeutic management (3 on MBP134, 83 on remdesivir) and 914 post-exposure treatments; North Kivu bed occupancy **76 %** on 8 December (652 patients) against Ituri's 30 % |
| `data/spread-summaries/spread_summary.json` | provincial context: **55 active DRC locations**, 29 of them with a last confirmed case dated 2026-12-10 or later, across Ituri (23), North Kivu (16), Haut-Uele (7), Tshopo (6) and Nord-Ubangi (2) |
| `forecasts/numbers/*_full.csv` (every prior run) and `reasoning/2026-12-08_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script and scored in §10.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-12-15

| Source | URL | Used for |
|---|---|---|
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026**, indicators as of **30 October 2026** — re-checked on 2026-12-15 and **still not updated** | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Scenario C (very large, sustained, high-intensity transmission in multiple areas) judged most likely with **moderate confidence**, citing data gaps; several indicators consistent with Scenario B; **no** indicator consistent with Scenario A (rapid control). Reported cases "may have levelled off in recent weeks, but this may not reflect the true trend", with under-detection, reporting lags and variation across health zones named as the reasons. Also the basis for the pharmaceutical judgement in §7: no vaccine or therapeutic has demonstrated effectiveness against Bundibugyo virus; DRC received 70 000 Ervebo doses whose effectiveness against this virus is unclear, most allocated to frontline workers, some supporting a Phase 3 trial. It publishes **no numerical projection**, so it sets no number here — it sets the *symmetry* of the regime mixture and the refusal to impose a turning point. |
| ECDC, "Updates for Ebola disease outbreak caused by Bundibugyo virus — Multi-country — 2026", update of **10 December 2026** (data as of 9 December) | https://www.ecdc.europa.eu/en/public-health-events/2026-eip-00026/2026-12-10 | **the closure of the standing external disagreement** (§1.3). ECDC gives DRC **12 956 confirmed cases and 6 445 confirmed deaths**, which is exactly this series' 2026-12-08 row, and a provincial breakdown (Ituri 8 491 / 4 032, Nord-Kivu 3 716 / 2 116, Haut-Uele 601 / 252, Tshopo 120 / 38, Bas-Uele 13 / 4, Nord-Ubangi 10 / 1, Sud-Kivu 3 / 1, Sud-Ubangi 2 / 1) that sums to those national totals. 69 of 178 health zones in eight provinces affected; 472 further confirmed cases and 283 deaths since its 3 December update; "community transmission is ongoing"; and explicitly that **DRC data are still under review and harmonisation, so figures may change**. |
| Al Jazeera, "DR Congo Ebola cases top 13,000 as insecurity plagues affected areas", 11 December 2026 | https://www.aljazeera.com/news/2026/12/11/dr-congo-ebola-cases-top-13000-as-insecurity-plagues-affected-areas | public qualitative context on the response and access, plus a second external corroboration of the reference series: Ministry of Health data of 11 December give **13 037 confirmed cases and 6 495 deaths**, exactly this series' 2026-12-09 row. Reports four affected provinces at 42 days without a case and "signs that new infections are being brought under control" in some areas, against cases "rising quickly in North Kivu, which now accounts for more than half of new cases", and fighting in Ituri cutting seven health zones off from humanitarian aid for about two weeks, leaving roughly 1 000 contacts unmonitored and testing and safe burials suspended there. Used for the symmetry argument in §11.1 and for the under-ascertainment caveat in §13 — **not** for any count. |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the external evidence behind the large `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon that could be fairly evaluated. Motivates (a) the large `W_BASE`, (b) no saturating curve, (c) the extra width at +4. |
| Bracher, Ray, Gneiting & Reich / COVID-19 Forecast Hub evaluation literature (e.g. PMC11098513) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11098513 | two general findings used as method discipline: a persistence-style baseline whose median is last week's incidence is hard to beat, and interval coverage degrades sharply in phases of rapid change while over-covering in flat phases. |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| UK Health Security Agency weekly influenza and COVID-19 surveillance reports (week 52/week 1 editions) and Ireland's HPSC integrated respiratory virus bulletin (week 52) | https://www.gov.uk/government/statistics/national-flu-and-covid-19-surveillance-reports-2025-to-2026-season/national-flu-and-covid-19-surveillance-report-24-december-2025-week-52 ; https://www.hpsc.ie/a-z/respiratory/acuterespiratoryinfection/surveillance/integratedreports/IRV_bulletin_week_52_2025.html | the general finding that surveillance indicators typically **dip between Christmas and New Year** through changed testing, reporting and health-seeking behaviour, and that this is a caution on interpretation rather than a quantified adjustment. Used *only* to justify extra **width** at `+2` and `+3` (`SD_HOLIDAY`), never a shift of the median — see §3.1, where the two national holidays inside this series show no dip at all. |
| WHO Disease Outbreak News (DON622, published 23 October 2026, data as of 20 October) | https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON622 | checked for a newer WHO situation interpretation than the 2026-11-15 one already in the repository; none found. "Sustained, high-level transmission continues in the Democratic Republic of the Congo." |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to situation reports from late May/early June, more than six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number. |

A 2026-12-15 search for a **December** scenario update or numerical projection for this outbreak
returned nothing newer than the 2 November CDC CFA assessment.

**No web source supplied a current-outbreak count that is used here.** Every figure in this
forecast traces to `data/processed/DRC_numerical_data_daily.csv` or to the repository's own
extracted summaries. The ECDC and Al Jazeera totals quoted above are used *only* to show that
two independent external trackers now reproduce the reference series exactly.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— for example the *count* of samples analysed in a province, never how a sample is processed,
and the *number* of patients under therapeutic management, never what that management consists
of.

### 1.3 The standing external disagreement has closed; a new revision risk has opened

The 2026-12-08 run carried a deaths-only `P_HARM` branch (probability 0.045, median +300
deaths) for the **harmonised Ituri death track**: Africa CDC's 2026-11-01 brief and ECDC's
2026-11-05 entry both carried roughly +314 Ituri deaths that the reference series did not.
**That gap no longer exists.** ECDC's 2026-12-10 update gives DRC 12 956 cases and 6 445 deaths
as of 9 December, which is this series' 2026-12-08 row to the unit, and its provincial
breakdown sums to exactly those totals; the Al Jazeera report of 11 December gives 13 037 /
6 495, which is this series' 2026-12-09 row to the unit. `P_HARM` is therefore set to **0.000**
and the branch is removed from the simulation.

What replaces it is a *different*, in-repo risk. INSP's own reporting on **each of 6–12
December** states that harmonisation and reconciliation of the national MVE-17 database with
the Ituri and Tshopo provincial bases is under way, that a validation meeting with stakeholders
is still to be held, that 493 Ituri confirmed deaths are still carried on a "to be allocated"
line, and that "the figures currently published for Ituri and Tshopo may still be revised";
ECDC repeats the same caution. The published cumulative series has **never been revised
downward** (asserted by the script over all 202 rows), and the one comparable event in this
outbreak — 2026-07-22, +369 cases and +236 deaths in a single day — was an upward step. The
risk is therefore carried as a raised `P_BACKLOG` (§11), not as a shift of the central path.

---

## 2. Frame

```
forecast_date   2026-12-15
anchor_date     2026-12-12   (latest date on or before the cutoff on which the DRC
                              series reports cumulative confirmed cases or deaths)
anchor          13 210 cumulative confirmed cases
                 6 598 cumulative confirmed deaths     (CFR 49.95 %)
country         DRC

+1  2026-12-20   days_from_anchor  8   new = 2026-12-13 .. 2026-12-20   (8 days)
+2  2026-12-27   days_from_anchor 15   new = 2026-12-21 .. 2026-12-27   (7 days)
+3  2027-01-03   days_from_anchor 22   new = 2026-12-28 .. 2027-01-03   (7 days)
+4  2027-01-10   days_from_anchor 29   new = 2027-01-04 .. 2027-01-10   (7 days)
```

**The anchor is a Saturday**, so the `+1` bridging interval is **8 days**, as it was in the
2026-12-08 run. Three consequences, all handled explicitly rather than by reusing a weekly
increment:

1. The `+1` window carries **1.1485 weeks** of day-of-week exposure, not 1.0. The damped
   day-of-week factors sum to **8.0395** over 2026-12-13 … 2026-12-20 (asserted by the script),
   because the window contains **two Sundays** and Sunday is the heaviest reporting day
   (raw factor 1.079). The central `+1` case total is therefore the daily level times 8.0395,
   not times 7 or 8.
2. One-and-one-seventh weeks of rate error are carried, which is why `TGT_SD_CASES[0]` stays
   above the realised `+1` error sd (§10.3).
3. In `+2`, `+3` and `+4` the day-of-week factors cancel exactly (the script asserts each of
   those three windows sums to 7.000), so no part of those rows depends on them. They are
   retained for the daily path that feeds the death-lag kernel.

Two of the eight `+1` days (13 and 14 December) have already elapsed at the forecast date;
their epidemiology is fixed but unreported.

`cumulative` at each horizon = the reported cumulative count on that date. On **every simulated
path** `cumulative = anchor + Σ new`, so the `new` and `cumulative` rows are marginals of one
object. The quantiles are not additive: only at `+1` does each cumulative quantile equal
anchor + the matching `new` quantile, and the script imposes that identity exactly.

---

## 3. The series the forecast starts from

202 rows carry a confirmed-case value, 2026-05-14 → 2026-12-12. Three reporting gaps in the last
120 days — 2026-10-07 and 2026-10-08 (covered by the 2026-10-09 report) and 2026-11-02 (covered
by 2026-11-03) — are spread evenly over the days they cover so that weekly aggregates are not
distorted by a missed sitrep. Every day from 2026-11-03 to the anchor is reported individually.

Weeks below are **anchor-aligned**, so they end on Saturdays, as in the 2026-12-08 run — the
two sets of weekly totals are therefore directly comparable week by week with that run's.

| k | week ending | new cases | new deaths | ψ = deaths/cases |
|---|---|---|---|---|
| 0 | **2026-12-12** | **452** | **266** | **0.5885** |
| 1 | 2026-12-05 | 440 | 276 | 0.6273 |
| 2 | 2026-11-28 | 497 | 246 | 0.4950 |
| 3 | 2026-11-21 | 445 | 242 | 0.5438 |
| 4 | 2026-11-14 | 456 | 245 | 0.5373 |
| 5 | 2026-11-07 | 453 | 220 | 0.4857 |
| 6 | 2026-10-31 | 503 | 262 | 0.5209 |
| 7 | 2026-10-24 | 509 | 280 | 0.5501 |
| 8 | 2026-10-17 | 477 | 225 | 0.4717 |
| 9 | 2026-10-10 | 434 | 222 | 0.5115 |
| 10 | 2026-10-03 | 477 | 213 | 0.4465 |
| 11 | 2026-09-26 | 395 | 202 | 0.5114 |
| 12 | 2026-09-19 | 472 | 224 | 0.4746 |

Last 10 daily increments — cases `67 51 90 82 48 68 81 68 53 52`, deaths
`49 31 43 52 32 29 50 50 30 23`.

Fitted weekly log-slopes, in %/week, by window length:

| window | 4 wk | 5 wk | 6 wk | 8 wk | 10 wk | 12 wk | 14 wk |
|---|---|---|---|---|---|---|---|
| cases | −0.75 | −0.29 | **−0.02** | −1.48 | −0.41 | +0.32 | −0.59 |
| deaths | +3.99 | +2.96 | +3.78 | +0.27 | +1.38 | +2.05 | +0.83 |
| **ψ** | **+4.74** | **+3.25** | **+3.80** | **+1.75** | **+1.79** | **+1.73** | **+1.42** |

The case row changes sign; the deaths row and the ψ row do not change sign at **any** window
length (both asserted by the script). That contrast is the whole substance of this run, as it
was of the last.

### 3.1 Reporting-artefact checks (all printed by the script)

**The tail is low, and the laboratory data say it is real.** Last-2-day mean / prior-5-day
mean = **0.756** (52.5/day against 69.4/day) — below the 0.80 threshold the previous runs used.
But the last two days are **Friday and Saturday, the two lightest reporting days** (damped
factors 0.947 and 0.974), and the day-of-week-adjusted ratio is **0.802**, not 0.756. The
deaths tail ratio is 0.622 raw.

Two things follow, and they point in opposite directions, which is why nothing is done:

* **It is not under-reporting that will be caught up.** North Kivu and Ituri new-sample
  positivity (living suspects only; §5.5) ran 18.7, 18.8, 16.7, 16.1, 18.6 % on 6–10 December
  and **10.9 %, 8.8 %** on 11–12 December, on new-sample denominators of **285 and 296** against
  a 6–10 December mean of 232 — i.e. the **largest** denominators of the week. A backlog or a
  throughput failure raises or holds the numerator on a *smaller* denominator; this lowered the
  numerator on a *larger* one. So **no upward bridging correction** is applied, and the trailing
  week of 452 is not treated as depressed.
* **It is not a usable trend signal either.** The script re-runs the diagnostic historically,
  with the same 8-day bridging window and the same day-of-week exposure correction, splitting
  origins on a day-of-week-adjusted two-day tail ratio below 0.85:

  ```
  origins from 2026-08-15   low tail n=26 mean 0.9582   other n=86 mean 0.9971   (-3.9%)
  origins from 2026-09-01   low tail n=22 mean 0.9611   other n=73 mean 1.0023   (-4.1%)
  origins from 2026-10-01   low tail n=16 mean 1.0091   other n=49 mean 1.0001   (+0.9%)
  ```

  The sign of the effect **flips** with the sample window (asserted by the script), so the
  two-day tail carries no usable information and **no downward correction** is applied either.
  This is deliberately the same discipline the 2026-11-24 run failed when it let a short, noisy
  diagnostic move its central path.

**Day of week.** Over the last 56 days the raw factors are Mon 0.997, Tue 1.044, Wed 1.081,
Thu 0.954, **Fri 0.897, Sat 0.947**, Sun 1.079 — damped by half (`DOW_DAMP = 0.50`) and
renormalised to mean 1 they become 0.999, 1.022, 1.040, 0.977, 0.947, 0.974, 1.039. They cancel
exactly over `+2`, `+3` and `+4` and sum to **8.0395** over the 8-day `+1` window (asserted).

**Publication calendar: the holidays have moved from `+4` to `+2` and `+3`.** Christmas
(2026-12-25) now falls inside the `+2` window (2026-12-21 … 2026-12-27) and New Year
(2027-01-01) inside the `+3` window (2026-12-28 … 2027-01-03); `+4` (2027-01-04 … 2027-01-10)
is an ordinary week. General surveillance experience is that indicators dip across these weeks
(UKHSA and HPSC week-52 bulletins, §1.2). **This series gives no support for applying that
here.** It contains two DRC national holidays:

* **30 June (Independence Day): 73 confirmations**, against 30 the day before and 54 the day
  after — a *rise*, not a dip;
* **1 August (Parents' Day): 74**, against 69 the day before and 54 the day after.

INSP has published a daily sitrep on every Sunday and every public holiday inside the series,
and the response is staffed by provincial teams and international partners who have worked
through every other holiday to date. There is therefore **no evidential basis for shifting the
`+2` or `+3` median down**. The risk is carried entirely as **extra width**: `SD_HOLIDAY =
0.030`, an additional per-window publication shock applied to `+2` and `+3` only. §12 shows
what setting it to 0 or to 0.06 does (nothing to the median, a little to the tails).

**Backlogs and revisions.** One comparable event in 30 weeks: 2026-07-22, **+369 cases and
+236 deaths in a single day**, an empirical rate of 0.033/week. `P_BACKLOG` is set **above**
that base rate, at **0.050**, because of the live Ituri/Tshopo reconciliation (§1.3). The
cumulative series has never been revised downward in 202 rows (asserted), so the branch is
strictly positive.

**The reporting base is thin in ways that do not touch the case count but do touch its
reliability.** On 12 December only **23 of Ituri's 36 health zones** reported to the surveillance
pillar; Haut-Uele's point-of-entry completeness collapsed to **29.4 % (5 of 17 points)**;
Sud-Ubangi's, Bas-Uele's and Nord-Ubangi's contact indicators were again "not available";
INSP claimed 100 % alert verification nationally while Ituri reported 96.4 % for the same day;
Tshopo collected 46 samples over 7–11 December for **one** analysed with a valid result, and
recorded 17 community burial alerts on 11 December for one swab and no completed burial. None
of this enters the central path — it is why `SD_REPORT` stays at 0.047 and why the regime
mixture is symmetric (§11.1).

---

## 4. The level at the anchor (`L0`)

`L0` = exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with **that metric's own projected weekly growth rate**, half-life
`LEVEL_HALFLIFE = 1.6` weeks (weights 1.0000, 0.6484, 0.4204, 0.2726, 0.1768, 0.1146, summing to
2.6329 — 38 % of the weight on the most recent week, 86 % on the most recent four).

**This replaces the 2026-12-08 run's `DETREND_MUL = G_CASES / G_WK_C`, and it had to.** That
ratio is undefined at this anchor: the six-week fitted case slope is **−0.022 %/week**, so the
ratio is −4.52 and its clamp to [0, 1] would bind arbitrarily. De-trending each metric by its
own *projected* growth is the same principle — level and projection use one trend — stated in a
form that is well defined for any slope, and it removes a free parameter rather than adding one.
`DETREND_ON = 0` turns de-trending off entirely and is shown in §12.

```
cases   weeks used 452 440 497 445 456 453   de-trended at G_CASES  = +0.0994 %/wk
        L0_CASES  = 456.07 per week = 65.152 per day   (trailing week 452 = 64.57/day)
deaths  weeks used 266 276 246 242 245 220   de-trended at G_DEATHS = +1.7087 %/wk
        L0_DEATHS = 265.02 per week = 37.860 per day   (trailing week 266 = 38.00/day)
        psi0 = 265.02 / 456.07 = 0.5811
```

`L0_CASES` is 0.9 % **above** the trailing week; `L0_DEATHS` is 0.4 % **below** its trailing
week. The script asserts both levels are within 10 % of their trailing week.

**On ψ0 specifically**, because this is the number that moves the deaths rows: the pooled
death/case ratio is **0.5673** over the last 3 weeks, **0.5450** over 6 and 0.5235 over 12, and
the trailing week alone is 0.5885. `psi0 = 0.5811` sits **6.6 % above the six-week pooled ratio
and 1.3 % below the trailing week**. The script asserts ψ0 lies between the six-week pooled
ratio and the trailing week. ψ0 is *not* an independent assumption: it is the ratio of two
levels estimated the same way, and the whole of the gap between it and the six-week pooled
ratio is the de-trending, which §12 bounds (`DETREND_ON=0` gives ψ0 = 0.5685 and moves the +4
cumulative death median by **−26**).

**Why 6 weeks and a 1.6-week half-life.** The backtest in §5.1 sweeps the estimator over 74
rolling origins since 2026-09-01 **with this run's 8/7/7/7 windows**. For cases, 4, 6, 8 and 10
weeks all land between mean rmse 0.1318 and 0.1346 — a flat optimum, with 6 weeks / 1.6 weeks
at **0.1327** and the nominal best (10 / 1.6) at 0.1318, a difference of 0.7 %. The setting is
kept for continuity with the six previous runs so that the run-to-run comparisons in §10 are
like-for-like; §12 shows `LEVEL_NWK = 4` and `8` move the +4 cumulative case median by **−3 and
+2** and the death median by **+5 and +2**, and the half-life by **−6/+5** and **+8/−10**.

---

## 5. Growth reads for cases (`G_CASES`)

Four live reads plus one that is deliberately dropped; weights sum to 1, **unchanged from the
2026-12-08 and 2026-12-01 runs**.

| read | value %/week | weight | what it is |
|---|---|---|---|
| `G_BASE` persistence | +0.000 | **0.66** | §5.1 |
| `G_GLM` Poisson GLM, 42 d of daily counts, damped DOW | **−0.007** | 0.14 | §5.2 |
| `G_WK` log-linear on the 6 trailing weekly totals | **−0.022** | 0.08 | §5.3 |
| `G_3WK` 3-week aggregate vs the preceding 3 weeks | **+0.851** | 0.12 | §5.4 |
| `G_LAB` testing denominator | (not computable this run) | **0.00** | §5.5 — dropped |

```
G_CASES = 0.66(0) + 0.14(-0.00007) + 0.08(-0.00022) + 0.12(+0.00851) + 0.00(G_LAB)
        = 0 - 0.0000098 - 0.0000176 + 0.0010212
        = +0.0009938  =  +0.0994 % / week
```

**The blend has changed sign since the 2026-12-08 run (−0.350 %/week), and almost nothing else
has.** The two slope estimators have gone from −1.21 and −1.19 to −0.01 and −0.02 %/week, and
the three-week aggregate from −2.12 % to **+2.58 %**. Because the weights are unchanged, the
whole of the move is in the reads. §12 shows that forcing the blend back to pure persistence
(`W_GLM=W_WK=W_3WK=0`) moves the +4 cumulative case median by **−5 in 15 134** — i.e. the sign
change is, numerically, nothing.

### 5.1 Why persistence carries two thirds of the weight

**The slope still has no stable sign.** See the table in §3: four-week −0.75, five-week −0.29,
six-week −0.02, eight-week −1.48, ten-week −0.41, twelve-week +0.32, fourteen-week −0.59 %/wk;
and the Poisson GLM gives **−0.500 %/wk on 28 days, −0.007 % on 42, −1.612 % on 56**. The
three-week aggregate is positive. When every second window flips the sign, the honest central
path is flat.

**The backtest agrees, with this run's exact window structure.** The script re-forecasts
8/7/7/7-day windows from every origin, using the same level estimator, and sweeps the multiplier
`gmul` applied to the fitted slope in *both* the de-trending and the projection:

```
origins from 2026-09-01 (n=74)
  cases  gmul=0.00  bias -0.043 -0.069 -0.074 -0.057   rmse 0.126 0.150 0.146 0.109  (mean 0.133)
  cases  gmul=0.45  bias -0.027 -0.046 -0.045 -0.023   rmse 0.127 0.160 0.158 0.127  (mean 0.143)
  cases  gmul=1.00  bias -0.007 -0.018 -0.010 +0.017   rmse 0.140 0.189 0.197 0.187  (mean 0.179)
origins from 2026-10-01 (n=44)
  cases  gmul=0.00  bias +0.002 -0.007 -0.018 -0.027   rmse 0.059 0.068 0.070 0.063  (mean 0.065)
  cases  gmul=0.45  bias +0.010 +0.006 -0.003 -0.009   rmse 0.080 0.103 0.111 0.103  (mean 0.099)
  cases  gmul=1.00  bias +0.021 +0.021 +0.016 +0.013   rmse 0.113 0.155 0.175 0.176  (mean 0.155)
```

A flat projection has the **lowest rmse at every horizon in both samples**, and the advantage
widens monotonically as `gmul` rises. In the recent sample a flat rule is also nearly unbiased
(+0.002 to −0.027). `G_CASES = +0.099 %/week` is, to the precision that matters, that flat rule.

Two external supports: the rolling-origin evaluation of this same outbreak put optimal ensemble
weight 0.8–0.9 on a recent-increment baseline for confirmed cases; and CDC CFA's scenario
assessment, re-checked on 2026-12-15 and unchanged since 2 November, says reported cases "may
have levelled off in recent weeks, but this may not reflect the true trend".

### 5.2–5.3 The two estimators of the medium-term trend

`G_GLM` (−0.007 %/wk; quasi-Poisson dispersion **2.76** on 42 days of daily counts with damped
weekday terms) and `G_WK` (−0.022 %/wk on six weekly totals) are **two estimators of the same
thing** and land 0.015 points apart — closer than in any previous run. Their combined 0.22
weight is really one read; they are kept separate so the sensitivity table can show that neither
drives the answer (dropping both and giving the weight to persistence moves the +4 cumulative
case median by **+1**).

### 5.4 The three-week aggregate, computed from the series at the anchor

WHO's published read (situation interpretation for 2026-11-15, carried in the repository's
`risk_assessment` record) was that three-week totals fell 6.7 % for cases and 4.6 % for deaths
between weeks 41–43 and 44–46, with "no downward trend over the last six weeks".

At this anchor the same statistic, recomputed on the anchor-aligned series, has **turned
positive for cases and risen further for deaths**:

```
cases   weeks ending 11-14,11-07,10-31 = 1354  ->  11-28,12-05,12-12 = 1389 :  +2.58 %
        G_3WK (cases)  = ln(1.0258)/3 = +0.00851 / week
deaths  weeks ending 11-14,11-07,10-31 =  707  ->  11-28,12-05,12-12 =  788 :  +11.46 %
        G_3WK (deaths) = ln(1.1146)/3 = +0.03616 / week
```

So on WHO's own preferred statistic the case decline has gone from −6.7 % (WHO, mid-November) to
−4.31 % (2026-12-01 run) to −2.12 % (2026-12-08 run) to **+2.58 %** now, and the death series
from −4.6 % to **+11.46 %**. That progression is the single most legible piece of evidence
behind both §5 and §6.

### 5.5 The testing denominator (`G_LAB`), and why it is dropped again

Through 5 December INSP published a single **national** line of positives and samples analysed.
From 6 December it publishes only **provincial splits by sample type**. The two are not the same
aggregate, so the two comparable blocks the previous runs used do not exist this week. Only the
counts are used — nothing about how a sample is handled or processed.

The national line to 5 December reproduces the series' own daily confirmed increments on
**12 of 12 dates** (a self-check in the script), which is the evidence that the laboratory
counts and the national confirmed series are the same counting frame.

For 6–12 December the script tabulates **North Kivu + Ituri, new samples from living suspects
only**, which is the cleanest denominator INSP publishes:

| date | positives | new samples | positivity | | series increment |
|---|---|---|---|---|---|
| 12-06 | 45 | 241 | 18.7 % | | 82 |
| 12-07 | 29 | 154 | 18.8 % | | 48 |
| 12-08 | 55 | 330 | 16.7 % | | 68 |
| 12-09 | 45 | 280 | 16.1 % | | 81 |
| 12-10 | 29 | 156 | 18.6 % | | 68 |
| 12-11 | 31 | 285 | **10.9 %** | | 53 |
| 12-12 | 26 | 296 | **8.8 %** | | 52 |

This table is used for exactly one thing — establishing that the low counts of 11 and 12
December are real rather than an artefact (§3.1) — and for **no** growth read. A 4-day versus
3-day split inside the week gives an absurd −79 %/week, which is what a seven-point series with
this much day-to-day swing produces. **`W_LAB = 0.00`.**

### 5.6 Trend damping (`PHI = 0.85`)

Instantaneous growth at *w* weeks ahead = `G_CASES × 0.85^w`: +0.084 %/wk at week 1, +0.072 % at
2, +0.061 % at 3, **+0.052 % at 4**. Funk et al. find epidemic-forecast calibration good at 1–2
weeks and deteriorating fast beyond; CDC's assessment says no indicator suggests rapid control.
With `G_CASES` this small the damping is inert for cases — removing it (`PHI=0.999`) moves the
+4 cumulative case median by **+1**. It matters more for deaths, because it also damps the ψ
drift: `PHI=0.999` raises the +4 cumulative death median by **+8**, `PHI=0.70` lowers it by
**−7** (§12).

### 5.7 What is *not* in the blend

A **provincial bottom-up** read is deliberately absent, as in the four previous runs. The
reporting will not carry it: on 12 December only 23 of Ituri's 36 health zones reported to the
surveillance pillar, Haut-Uele's point-of-entry completeness was 29.4 %, and Sud-Ubangi's,
Bas-Uele's and Nord-Ubangi's contact indicators were "not available". A provincial decomposition
built on that is a decomposition of the reporting, not of the epidemic.

---

## 6. Deaths

### 6.1 The lag structure is read off the data

Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks at **lag 0
(r = 0.683)** and decays monotonically (0.626 at 1 day, 0.558 at 2, 0.476 at 3, 0.130 at 7).
That is what the series should look like when a large share of confirmed deaths occur in the
community and are confirmed post mortem — INSP's own provincial breakdowns for this week put
positivity on samples taken from deaths above that on new samples from living suspects in North
Kivu on five of seven days (23.1 % against 6.7 % on 12 December) — so one event enters the case
series and the death series on the same day. The kernel is front-loaded with a short tail for
deaths of patients already admitted:

```
LAG = [0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01]   (lags 0..6 days, mean lag 1.25 days)
```

With case intensity this flat the kernel is near-inert; its exact shape is not a material
judgement call.

### 6.2 ψ drift: the same empirical-Bayes rule, one week of new data

The model does **not** forecast deaths independently. It forecasts ψ(t), deaths per lag-weighted
confirmed case, anchored at ψ0 = 0.5811 (§4) and drifting at `G_PSI`. For each window length the
script computes the log-linear slope of weekly ψ **and its standard error from the regression's
own residuals**, applies the empirical-Bayes shrink `s = 1 − SE²/slope²` clipped to [0, 1], and
averages the shrunk slopes over `PSI_WINDOWS = (6, 8, 10, 12, 14)`:

| window | raw %/wk | SE %/wk | t | EB shrink | shrunk %/wk |
|---|---|---|---|---|---|
| 6 | +3.802 | 1.817 | +2.09 | 0.772 | +2.934 |
| 8 | +1.751 | 1.219 | +1.44 | 0.516 | +0.903 |
| 10 | +1.794 | 0.802 | +2.24 | 0.800 | +1.435 |
| 12 | +1.729 | 0.616 | +2.81 | 0.873 | +1.509 |
| 14 | +1.421 | 0.469 | +3.03 | 0.891 | +1.266 |
| | | | | **mean** | **+1.6094** |

```
G_PSI    = +1.6094 % / week      (was +1.3727 in the 2026-12-08 run)
G_DEATHS = G_CASES + G_PSI = +0.0994 + 1.6094 = +1.7087 % / week
```

**The rule is unchanged; only the data moved.** The rise from +1.373 to +1.609 comes almost
entirely from the six-week window, whose raw slope went from +2.853 to +3.802 %/wk as the week
ending 2026-12-12 (ψ = 0.5885) replaced the week ending 2026-10-31 (ψ = 0.5209) in the window.
§12 shows that using the single 10-week window instead would give +1.435 %/wk and the single
14-week window +1.266 %/wk, moving the +4 cumulative death median by **−6 and −12**.

**Three independent corroborations that the direction is right, not just the arithmetic.**

1. **Pooled three-week ψ rises monotonically over twelve weeks**: 0.4877 (weeks k = 11…9) →
   0.5151 (k = 8…6) → 0.5222 (k = 5…3) → **0.5673** (k = 2…0). The script asserts this
   monotonicity. A single outlying week cannot produce four rising blocks — and the outlying
   week (ψ = 0.627) has now been followed by 0.5885, which is still the *second* highest of the
   27 weekly values.
2. **The direct deaths blend agrees in sign and the fitted deaths slope is positive at every
   window length.** The same three structural reads on deaths give GLM +3.874, six-week +3.780,
   three-week +3.616 → blend **+1.279 %/week**, against the ψ route's +1.709 %/week — a gap of
   0.43 points/week, which the script asserts is under 1.5. The ψ route is preferred because it
   keeps cases and deaths coherent on every simulated path.
3. **The backtest shows the flat rule under-predicting deaths in exactly the recent sample.**
   Over the 44 origins since 2026-10-01, `gmul = 0` has deaths bias **+0.034 / +0.036 / +0.055 /
   +0.061** at +1…+4 — a systematic 3–6 % under-prediction, asserted by the script — while the
   corresponding case biases are +0.002 / −0.007 / −0.018 / −0.027.

The provincial mix is consistent with it: INSP for 6 December put North Kivu's lethality at
**56.9 %** against a national 49.7 %, while North Kivu took **59.8 %** of the day's new
confirmations; North Kivu's bed occupancy reached 76 % on 8 December with 652 patients; and
Tshopo recorded 17 community burial alerts on 11 December for one swab and no completed burial.

### 6.3 The pre-anchor input to the kernel

The kernel reaches up to six days before the anchor. This run's last two reported days are
53 cases / 30 deaths and 52 / 23 — ratios 0.57 and 0.44 against a ψ0 of 0.58, i.e. the second is
low but neither is extreme. `PREANCHOR_RAW_W = 0.50` therefore gives the raw reported days half
the weight, as in the two previous runs. The effect is small either way: 0.0 moves the +4
cumulative death median by **+2**, 1.0 by **−2** (§12) — both inside simulation noise.

---

## 7. Which intervention effects the evidence supports inside the window

**Pharmaceutical — no distinct effect applied, and this is a judgement, not an omission.** CDC's
scenario assessment (re-checked 2026-12-15, unchanged since 2 November) still records that no
vaccine or therapeutic has demonstrated effectiveness against Bundibugyo virus, that Ervebo's
effectiveness against this virus is unclear, that most of DRC's 70 000 doses are allocated to
frontline workers, and that Bundibugyo-specific candidates are in early trials. The repository's
pharma summaries to 2026-12-11 show a campaign that is accelerating but still overwhelmingly
aimed at frontline providers:

* North Kivu **7 731 (8 Dec) → 8 019 (9 Dec)** persons vaccinated — 232 then 288 in a day, the
  fastest stretch yet — of whom **6 897 frontline providers and 1 122 contacts** (517 high
  risk), with stock falling 2 768 → 2 480 → 2 134 → **1 621** doses over 8–11 December, part of
  it reserved for the BRAVO study;
* Haut-Uele resumed after its early-December stock-out and rose 6 099 → **6 559** by 9 December
  (87.8 % of 7 471 pre-registered, 3 541 of 10 100 doses remaining);
* Tshopo at **16 663** vaccinated (111 % of its planned target) with 76 contacts vaccinated, and
  a cumulative **86** confirmed patients under experimental therapeutic management, plus 914
  post-exposure treatments.

Roughly 520 additional people vaccinated in North Kivu in two days, the great majority of them
frontline providers, and a cumulative 86 patients under therapeutic management in one province,
in a country reporting about 450 confirmations and 270 confirmed deaths a week across eight
affected provinces, cannot move a national confirmation or death count inside four weeks.
Whatever effect exists is already inside the realised trend that `G_GLM` and `G_WK` measure.
Nothing supports adding a separate step down inside the window — and nothing supports
attributing the ψ rise to a *loss* of treatment either, given how small the treated fraction is.

**Non-pharmaceutical — likewise folded into the measured trend, and the indicators point both
ways.**
*Improving:* contacts under follow-up recovered from the early-December collapse to **31 420
(11 Dec) and 31 353 (12 Dec)**; **19 health zones have reached at least 42 days without a new
confirmed case** and five more are between 22 and 42 days; Bas-Uele (62 days), Sud-Ubangi (79)
and Nord-Ubangi (30) have passed the incubation period with no contact under follow-up and no
secondary case; five of the eight affected provinces notified no new case on either 11 or 12
December; Haut-Uele's vaccine stock-out was resolved and 460 people vaccinated in four days;
Tshopo's Lubunga isolation site was finished and the Kabondo transit-centre works started;
new-sample positivity fell at the end of the week on rising throughput.
*Deteriorating:* the national contact-follow-up rate is still 80–83 % against a 95 % threshold,
with Haut-Uele at 73.9–75.4 % and North Kivu at 78.5–78.8 %; on 12 December only 23 of Ituri's
36 health zones reported to the surveillance pillar and Haut-Uele's point-of-entry completeness
collapsed to 29.4 %; Tshopo collected 46 samples over 7–11 December for one valid result and
completed no burial on either 11 or 12 December against 17 and 12 community alerts; 272
frontline professionals are now cumulatively infected; INSP names aggressions against response
actors, a health-personnel strike and delayed payment of community relays among the standing
challenges on both 11 and 12 December; security constraints limit community relays' access in
Haut-Uele's Pawa and Boma Mangbetu zones, where only 5 % of alerts come from the community.

These enter the forecast as **width**, on both sides — which is precisely what
`P_CONTROL = P_EXPANSION = 0.27` encodes.

**Turning point — none imposed.** The spread summaries carry **55 active DRC locations**, 29 of
them with a last confirmed case on 2026-12-10 or later, across Ituri, North Kivu, Haut-Uele,
Tshopo and Nord-Ubangi. INSP states on both 11 and 12 December that transmission "remains
sustained in Ituri and North Kivu" and that the silent zones do not by themselves establish that
transmission has been interrupted. CDC CFA still judges Scenario C most likely with no indicator
matching rapid control. That is a slow, uneven drift, not a turn.

---

## 8. Central path — the arithmetic

Daily case intensity, days 1…29 from the anchor:

```
lambda_c(t) = (L0_CASES / 7) * exp( G_CASES * (PHI^(t/7) - 1) / ln(PHI) ) * DOW(weekday)
            = 65.152 * exp( +0.0009938 * (0.85^(t/7) - 1) / (-0.162519) ) * DOW
```

For the `+1` window the day-of-week factors do **not** cancel: they sum to 8.0395 over
2026-12-13 … 2026-12-20, so

```
+1 new cases  = 65.152 x 8.0395 x (mean damped growth factor 1.0007)  =  524.1
+2 new cases  = 65.152 x 7.0000 x 1.0016                              =  456.7
```

and the deaths for each window are the day-by-day convolution of that intensity with `LAG`,
multiplied by ψ(t):

| horizon | window | days | new cases | new deaths | deaths/cases |
|---|---|---|---|---|---|
| +1 | 2026-12-13 … 2026-12-20 | 8 | **524.1** | **304.1** | 0.5801 |
| +2 | 2026-12-21 … 2026-12-27 | 7 | **456.7** | **271.8** | 0.5951 |
| +3 | 2026-12-28 … 2027-01-03 | 7 | **457.1** | **275.1** | 0.6019 |
| +4 | 2027-01-04 … 2027-01-10 | 7 | **457.3** | **277.9** | 0.6077 |

Per day: cases 65.51 → 65.25 → 65.29 → 65.33; deaths 38.01 → 38.83 → 39.30 → 39.70. Cases are
flat to within 0.4 % across the four windows; deaths rise 4.4 %, because ψ rising at
+1.61 %/week damped dominates a case rate that is not moving.

**Reality check on the `+1` figures, which are the ones that will look large.** The eight days
immediately before the anchor (2026-12-05 … 2026-12-12) actually reported **542 confirmed cases
and 309 confirmed deaths**. The central `+1` path is **524.1 cases and 304.1 deaths** — **3.3 %
and 1.6 % below** the realised eight-day totals. The script asserts that the central `+1` window
is below the realised eight days ending at the anchor on **both** metrics: this is a mild
projection downward, not an extrapolation of a good week.

### 8.1 Why the published medians differ slightly from the central path

| window | central | published median | difference |
|---|---|---|---|
| +1 cases | 524.1 | 527 | +0.6 % |
| +2 cases | 456.7 | 459 | +0.5 % |
| +3 cases | 457.1 | 460 | +0.6 % |
| +4 cases | 457.3 | 460 | +0.6 % |
| +1 deaths | 304.1 | 306 | +0.6 % |
| +2…+4 deaths | 271.8 / 275.1 / 277.9 | 274 / 277 / 280 | +0.8 / +0.7 / +0.8 % |

Two causes, both structural rather than assumptions:

1. **Jensen on the persistent offset.** Each path carries a rate offset `ε₀·(t/7)` with
   `ε₀ ~ N(0, 0.0235²)`. Summing `exp(ε₀·t/7)` over the days of a window is convex in *t*, so the
   window total of every path — positive and negative `ε₀` alike — sits slightly above the
   midpoint approximation.
2. **The reconciliation/backlog branch** adds `130·exp(N(0, 0.65²))` cases (and
   `0.60·that·exp(N(0, 0.30²))` in deaths) with probability 0.050 per window. Rare, large,
   strictly positive additions push the 50th percentile up by a few tenths of a percent. Setting
   `P_BACKLOG = 0` lowers the +4 cumulative case median by **26** and the death median by
   **16** (§12).

---

## 9. The forecast

### 9.1 Median trajectory

| horizon | date | days | new cases | cum cases | new deaths | cum deaths | implied CFR |
|---|---|---|---|---|---|---|---|
| anchor | 2026-12-12 | — | — | **13 210** | — | **6 598** | 49.95 % |
| +1 | 2026-12-20 | 8 | **527** | **13 737** | **306** | **6 904** | 50.26 % |
| +2 | 2026-12-27 | 7 | **459** | **14 200** | **274** | **7 181** | 50.57 % |
| +3 | 2027-01-03 | 7 | **460** | **14 666** | **277** | **7 463** | 50.89 % |
| +4 | 2027-01-10 | 7 | **460** | **15 134** | **280** | **7 749** | 51.20 % |

At `+1` the identity `cumulative = anchor + new` holds exactly at every quantile and is imposed
by the script (13 210 + 527 = 13 737; 6 598 + 306 = 6 904). At `+2…+4` the cumulative medians sit
slightly above `anchor + Σ (new medians)`: for cases **15 134 against 13 210 + 527 + 459 + 460 +
460 = 15 116** (+18), and for deaths **7 749 against 6 598 + 306 + 274 + 277 + 280 = 7 735**
(+14). Quantiles do not add; the cumulative rows are marginal quantiles of the accumulated
paths, and the right-skewed branch pushes the median of a sum slightly above the sum of medians.

The implied CFR passes 50 % at `+1` and reaches 51.20 % at `+4`. That is a property of the
reference series' own arithmetic (6 598/13 210 = 49.95 % at the anchor, and ψ running at 0.58–0.61
inside the window), not a new epidemiological claim — and it is now the *same* track that ECDC
and the Ministry of Health figures carry (§1.3).

**Against last week's forecast.** The 2026-12-08 run put cumulative cases on 2026-12-20 at a
median of **13 743** (90 % 13 607–13 917) and deaths at **6 898** (90 % 6 803–7 040). This run,
with one more week of data, puts them at **13 737** (90 % 13 651–13 851) and **6 904** (90 %
6 840–6 991) — the medians 6 and 6 apart, the bands narrower because one of the two weeks is now
observed. That stability is the main reason this run changes so little.

### 9.2 90 % intervals, in rates

| horizon | new cases 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (8 d) | 441 – 641 | 55.1 / 65.9 / 80.1 | 1.45 | −14.6 … +18.1 |
| +2 | 371 – 581 | 53.0 / 65.6 / 83.0 | 1.57 | −9.6 … +11.3 |
| +3 | 359 – 600 | 51.3 / 65.7 / 85.7 | 1.67 | −7.6 … +8.7 |
| +4 | 347 – 621 | 49.6 / 65.7 / 88.7 | 1.79 | −6.6 … +7.5 |

| horizon | new deaths 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (8 d) | 242 – 393 | 30.2 / 38.2 / 49.1 | 1.62 | −19.6 … +22.8 |
| +2 | 210 – 363 | 30.0 / 39.1 / 51.9 | 1.73 | −10.9 … +14.7 |
| +3 | 206 – 379 | 29.4 / 39.6 / 54.1 | 1.84 | −8.0 … +11.4 |
| +4 | 200 – 399 | 28.6 / 40.0 / 57.0 | 2.00 | −6.8 … +9.9 |

Cumulative 90 % bands are far tighter in relative terms because 13 210 / 6 598 is already known:
cases at +4 **14 844 – 15 504** around 15 134 (−1.9 % / +2.4 %) and deaths **7 559 – 7 993**
around 7 749 (−2.5 % / +3.1 %).

Read as sustained rates, the +4 interval spans **−6.6 %/week to +7.5 %/week** for cases. Over the
last 13 weeks the anchor-aligned weekly total has ranged **395–509** around a mean of 462; the
+4 `lo90` of 347 is below every one of those weeks and the `hi90` of 621 above every one of them.
For deaths the range over the same 13 weeks is **202–280**, and the +4 interval 200–399 again
contains it with room on both sides. That is the intended width: wide enough to contain a swing
this series has not yet made, tight enough not to be vacuous.

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-12-08 run against what has since been reported

That run was anchored at **2026-12-05 (12 758 / 6 332)** and its `+1` horizon is 2026-12-13,
which the series does **not** reach: the series stops at 2026-12-12, so **seven of the eight
days** of that window are reported (2026-12-06 Sun … 2026-12-12 Sat). The script rescales the
observation by the day-of-week weight of the seven reported days — a full Sunday-to-Saturday
week, 7.000 of the window's 8.0395, a share of **0.8707** — and compares it with the published
quantiles. This is approximate and labelled as such in the code.

| metric | observed, 7 of 8 days | rescaled to 8 days | 2026-12-08 median | 90 % band | percentile | log error |
|---|---|---|---|---|---|---|
| cases | **452** | 519.1 | 526 | 441 – 632 | **45** | **−0.013** |
| deaths | **266** | 305.5 | 300 | 239 – 387 | **55** | **+0.018** |

**Read: both centres were right, to about one per cent.** The script asserts both log errors are
under 0.05 in absolute value.

### 10.2 The eight rows that became fully observable this week

The window 2026-11-30 … 2026-12-06 closed. It reported **474 confirmed cases and 302 confirmed
deaths**, and **eight** published rows — one per metric from each of four runs — forecast exactly
that window:

| run | hz | metric | observed | median | 90 % band | percentile | log error |
|---|---|---|---|---|---|---|---|
| 2026-11-10 | +4 | cases | 474 | 452 | 289 – 723 | 57 | +0.048 |
| 2026-11-17 | +3 | cases | 474 | 458 | 325 – 663 | 56 | +0.034 |
| 2026-11-24 | +2 | cases | 474 | 433 | 327 – 584 | 70 | +0.090 |
| 2026-12-01 | +1 | cases | 474 | 462 | 388 – 559 | 59 | +0.026 |
| 2026-11-10 | +4 | deaths | 302 | 237 | 151 – 405 | **79** | **+0.242** |
| 2026-11-17 | +3 | deaths | 302 | 238 | 168 – 358 | **85** | **+0.238** |
| 2026-11-24 | +2 | deaths | 302 | 243 | 181 – 340 | **87** | **+0.217** |
| 2026-12-01 | +1 | deaths | 302 | 242 | 195 – 309 | **93** | **+0.221** |

**This is the decisive result of the week, and it is unusually clean.** Every one of the four
cases rows was within 9 % of the observation; **every one of the four deaths rows was 22–24 %
low**, at the 79th to 93rd percentile, and all four were issued *before* the 2026-12-08 ψ fix.
Both patterns are asserted by the script.

The 2026-12-08 run read exactly this from a 6/7-day partial observation of the 2026-12-01 row,
and responded by replacing a hand-chosen ψ shrink with an empirical-Bayes rule, raising `G_PSI`
from +0.551 to +1.373 %/week. The now-complete observations say the diagnosis was right, the
direction was right, and — given that the deaths miss was still 22 % at the *shortest* horizon —
the magnitude was, if anything, conservative. The 2026-12-08 run's own deaths `+1` then landed
at the 55th percentile (§10.1). **The rule is kept exactly as it was**, and this run simply
reports what it now says (+1.609 %/week).

### 10.3 Every fully scorable run

**68** `new` rows issued on the current 19-quantile schema are fully observable at this anchor
(the 2026-12-08 rows are not, and are scored separately above); 60 of them come from runs on or
after 2026-10-06, which is the subset used for the error profile and the coverage figures below.

| run | n | mean percentile | mean log error |
|---|---|---|---|
| 2026-09-29 | 8 | 81.1 | +0.356 |
| 2026-10-06 | 8 | 62.5 | +0.127 |
| 2026-10-13 | 8 | 66.4 | +0.151 |
| 2026-10-20 | 8 | 50.3 | −0.016 |
| 2026-10-27 | 8 | 22.4 | −0.174 |
| 2026-11-03 | 8 | 22.0 | −0.170 |
| 2026-11-10 | 8 | 55.0 | +0.044 |
| 2026-11-17 | 6 | 56.2 | +0.047 |
| 2026-11-24 | 4 | 67.0 | +0.087 |
| 2026-12-01 | 2 | 76.2 | +0.124 |

The method family was systematically too low through late September, crossed centre on 10-20,
overshot on 10-27 and 11-03 as the curve appeared to roll over, and has been close to centre
since, with the recent runs drifting *high* on the observation — i.e. the forecasts were running
*low* — entirely because of the deaths rows. Pooled bias over the 60 rows is **−0.007 for cases
and +0.026 for deaths** (asserted for cases: within 2 log points of zero). **The case centre is
in the right place and this run does not re-cut it; the deaths centre has been fixed and is left
where the 2026-12-08 run put it.**

### 10.4 The width

Realised error profile, runs from 2026-10-06 on, now with **eight** more rows than a week ago
(n = 60 against 52) — the eight of §10.2:

| metric | hz | n | bias | sd | rmse |
|---|---|---|---|---|---|
| cases | +1 | 9 | +0.012 | 0.083 | 0.084 |
| cases | +2 | 8 | +0.001 | 0.119 | 0.119 |
| cases | +3 | 7 | −0.016 | 0.134 | 0.135 |
| cases | +4 | 6 | −0.037 | 0.124 | 0.129 |
| deaths | +1 | 9 | +0.024 | 0.134 | 0.136 |
| deaths | +2 | 8 | +0.030 | 0.163 | 0.166 |
| deaths | +3 | 7 | +0.040 | 0.187 | 0.191 |
| deaths | +4 | 6 | +0.009 | 0.170 | 0.170 |

Pooled band coverage over those 60 rows: nominal 30 % covered **55.0 %**, 50 % covered
**73.3 %**, 80 % covered **96.7 %**, 90 % covered **100 %**. The fans have been generous at
every nominal level. Most of these rows were issued before the 2026-12-01 narrowing, and only
two rows issued since it have become scorable, so this run **trims by about 2 % and no more**:

| metric | hz | realised sd | 2026-12-08 target | **this run's target** | **achieved (ordinary)** | achieved (total) |
|---|---|---|---|---|---|---|
| cases | +1 | 0.083 | 0.108 | **0.106** | 0.1030 | 0.1215 |
| cases | +2 | 0.119 | 0.125 | **0.123** | 0.1249 | 0.1433 |
| cases | +3 | 0.134 | 0.145 | **0.142** | 0.1454 | 0.1614 |
| cases | +4 | 0.124 | 0.172 | **0.169** | 0.1665 | 0.1803 |
| deaths | +1 | 0.134 | 0.135 | **0.132** | 0.1370 | 0.1534 |
| deaths | +2 | 0.163 | 0.160 | **0.157** | 0.1553 | 0.1716 |
| deaths | +3 | 0.187 | 0.182 | **0.178** | 0.1760 | 0.1904 |
| deaths | +4 | 0.170 | 0.205 | **0.201** | 0.2001 | 0.2123 |

Every target sits at or above the realised sd except deaths `+4`, where the realised cell (n = 6)
sits implausibly *below* deaths `+3`. The script asserts achieved-vs-target within **0.011** at
all eight cells; the largest miss is **+0.0050** (deaths `+1`). The targets are for the **ordinary
branch** (no reconciliation event) because the realised sample contains no such event; the
discrete branch then sits on top, which is why the published total sd exceeds the target.

`SD_OFFSET` goes 0.026 → **0.0235**, `SD_REPORT` 0.045 → **0.047**, `PSI_WALK` 0.090 →
**0.092**, and `SD_NEWYEAR = 0.030` on `+4` becomes `SD_HOLIDAY = 0.030` on `+2` **and** `+3`
(§3.1).

### 10.5 What changed as a result

1. **`DETREND_MUL` is replaced by `DETREND_ON`** (§4): the level is de-trended by each metric's
   own projected growth rather than by the ratio `G_CASES / G_WK_C`, which is undefined when the
   six-week case slope is −0.02 %/week. This is the only structural change.
2. **`P_HARM` 0.045 → 0.000**: the Africa CDC / ECDC harmonised-Ituri disagreement has closed
   (§1.3), verified against ECDC's 2026-12-10 update.
3. **`P_BACKLOG` 0.034 → 0.050**, with a new `BACKLOG_DSD = 0.30` so the death share of such an
   event varies: INSP reports a live Ituri/Tshopo reconciliation on every day 6–12 December and
   says the published figures may be revised (§1.3).
4. **The holiday width term moves from `+4` to `+2` and `+3`** and is renamed `SD_HOLIDAY`,
   because Christmas and New Year now fall in those windows.
5. **`G_CASES` −0.350 → +0.099 %/week**, entirely because the three-week case aggregate went
   from −2.12 % to +2.58 %; the weights are unchanged, and §12 shows the sign change is worth
   about 20 cases in 15 000 at `+4`.
6. **`G_PSI` +1.373 → +1.609 %/week**, from the unchanged empirical-Bayes rule on one more week
   of data.
7. **The fan is trimmed about 2 % at every cell** (§10.4) and the `+1` identity, ordering and
   monotonicity assertions are unchanged.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **200 000 Monte-Carlo paths**, each drawing a full daily
intensity over days 1–29, summing it over the four windows (8/7/7/7 days), converting to deaths
through the same day-by-day lag kernel and accumulating. `cumulative = anchor + Σ new` holds on
**every path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards.

**Dependence structure**

* a **persistent per-path rate offset** (`SD_OFFSET = 0.0235`) entering the log-rate as
  `ε₀ · t/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW = 0.047`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from day 9 (the day after the 8-day
  bridging window ends), entering as `g_regime · (t − 8)/7` — a common factor across +2…+4 only,
  and a source of fanning at +3/+4;
* a **per-window publication shock** (`SD_REPORT = 0.047`), plus **`SD_HOLIDAY = 0.030` on `+2`
  and `+3`**, and **gamma-Poisson reporting noise** (`NB_CASES = 245`, `NB_DEATHS = 293`) —
  independent across windows;
* **ψ shocks**: one persistent per path (`PSI_SPREAD = 0.020`) plus a fresh step per window
  (`PSI_WALK = 0.092`), so deaths inherit all of the case-path dependence and add their own;
* the **reconciliation/backlog** event, drawn independently per window so it can recur, adding
  `130·exp(N(0, 0.65²))` cases and `0.60·that·exp(N(0, 0.30²))` deaths.

**Where the magnitudes come from**

| term | value | scaled against |
|---|---|---|
| `NB_CASES` 245 | weekly CV 7.9 % at μ=456 | the quasi-Poisson dispersion of the daily GLM is 2.76, implying a weekly CV of √(2.76/456) = 7.8 %; the week-on-week log change of the weekly case totals has sd 0.083 over the last ten changes, i.e. 0.058 per week if the rate were constant |
| `NB_DEATHS` 293 | weekly CV 8.6 % at μ=265 | the deaths week-on-week log change has sd 0.109, i.e. 0.077 per week — deaths are lumpier than cases relative to their mean, which is why they get their own value |
| `SD_REPORT` 0.047 | one per window | the publication calendar and the completeness gaps in §3.1 |
| `SD_HOLIDAY` 0.030 | `+2` and `+3` only | the general holiday-reporting finding in §1.2, applied as width because the in-series holiday evidence contradicts a shift |
| `SD_OFFSET` 0.0235, `SD_RW` 0.047 | — | chosen jointly so that the simulated ordinary-branch sd lands on the §10.4 targets at +1 and +4; the offset dominates at +3/+4, the walk at +1/+2 |
| `P_CONTROL` / `P_EXPANSION` / `G_REGIME` | 0.27 / 0.27 / 0.028 | symmetric because the evidence pulls both ways (§7, §11.1); ±2.8 %/week sustained for three weeks is a swing this series has made more than once |
| `PSI_SPREAD` / `PSI_WALK` | 0.020 / 0.092 | the weekly log-sd of the death/case ratio over 12 weeks is **0.094**; `PSI_WALK` sits just below it, as it should once the level and drift are modelled, and is also what the deaths width targets demand |
| `P_BACKLOG`, `BACKLOG_MED`, `BACKLOG_LSD`, `BACKLOG_DFRAC`, `BACKLOG_DSD` | 0.050/window, 130, 0.65, 0.60, 0.30 | base rate one event in 30 weeks = 0.033/week, raised by half for the live reconciliation (§1.3); the branch's 95th percentile, 378 cases, sits **at** the 2026-07-22 precedent of +369, which carried 236/369 = 0.64 deaths per case |

### 11.1 Why the regime mixture is symmetric

**Down:** 19 health zones have passed 42 days without a case and five more are between 22 and
42; five of the eight affected provinces notified nothing on both 11 and 12 December; Bas-Uele,
Sud-Ubangi and Nord-Ubangi have no contacts under follow-up and no secondary cases; new-sample
positivity in the two epicentre provinces fell to 10.9 % and 8.8 % on the largest denominators of
the week; contacts under follow-up recovered to 31 400; Ituri's bed occupancy is 30 %.
**Up:** CDC's assessment judges Scenario C most likely with *no* indicator matching rapid
control; the three-week case aggregate has turned positive (+2.58 %); North Kivu is taking
roughly 60 % of new confirmations at a lethality of 56.9 % with bed occupancy at 76 %; the
contact-follow-up rate is still 80–83 % against a 95 % threshold; only 23 of Ituri's 36 health
zones reported to the surveillance pillar on 12 December and Haut-Uele's border reporting
collapsed to 29.4 %; 272 frontline professionals are cumulatively infected; aggressions against
responders, a health-personnel strike and delayed payments are named as standing conditions; and
the Ituri access cut-off reported externally for early December (§1.2) is the kind of event
whose *resolution* produces a catch-up rather than a decline.
Neither side is strong enough to tilt the median, so `P_CONTROL = P_EXPANSION = 0.27` and the
mixture **widens without moving the median**.

### 11.2 How the width changes across horizons, and why

* **+1 is the tightest** (ratio 1.45 for cases) even though it is an 8-day window, because only
  one window of rate error has accumulated, the regime mixture has not activated, and two of the
  eight days have already elapsed.
* **+2 widens** — one more walk step, the regime mixture switching on, and `SD_HOLIDAY` for
  Christmas.
* **+3 widens further** — the persistent offset and the regime shift both compound linearly in
  the exponent, plus `SD_HOLIDAY` for New Year.
* **+4 widens more still** despite having no holiday term, because the offset and regime
  components dominate by then.
* **The right tail is fatter than the left** at every horizon (+4 cases: median − lo90 = 113,
  hi90 − median = 161). That is lognormal geometry plus the reconciliation term, not an extra
  assumption.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 2.00 against 1.79)
  because ψ carries its own two shock terms, because the realised deaths error has been 37–61 %
  larger than the case error at the same horizon, and because the reconciliation branch's death
  share is itself random.
* **Cumulative bands are much tighter in relative terms** (cases at +4: −1.9 % / +2.4 %) because
  13 210 of the total is already known. Cumulative quantiles are *not* sums of the `new`
  quantiles: they are marginal quantiles of the accumulated paths. Only at `+1` does the identity
  hold at every quantile, and the script imposes it exactly.

---

## 12. Sensitivity of the published medians to every judgement call

Effect on the **+4 cumulative median** (120 000 paths for every row including the baseline, so
differences below about **±10 are simulation noise**; the baseline row at 120 000 paths is
15 134 / 7 749, identical to the published 200 000-path values). Re-run the script with the
stated override to reproduce each line.

| change | `G_CASES` %/wk | `G_PSI` %/wk | +4 cum cases | +4 cum deaths |
|---|---|---|---|---|
| **published run (200 000 paths)** | **+0.099** | **+1.609** | **15 134** | **7 749** |
| baseline at 120 000 paths | +0.099 | +1.609 | 15 134 | 7 749 |
| `W_GLM=0 W_WK=0 W_3WK=0` — pure persistence | 0.000 | +1.609 | −5 | −4 |
| `W_GLM=0 W_WK=0` — drop both slope estimators | +0.102 | +1.609 | +1 | 0 |
| `W_3WK=0` — drop the three-week aggregate | −0.003 | +1.609 | −6 | −4 |
| `W_GLM=0.42 W_WK=0.24 W_3WK=0.36` — triple the trend weights | +0.298 | +1.609 | +12 | +6 |
| `W_LAB=0.06` — re-enable the dropped testing read (`G_LAB` is not computable this week and is set to 0, so this only shifts weight off persistence onto a zero read) | +0.099 | +1.609 | 0 | 0 |
| `PHI=0.999` — no trend damping | +0.099 | +1.609 | +1 | +8 |
| `PHI=0.70` — harder damping | +0.099 | +1.609 | 0 | −7 |
| **`DETREND_ON=0`** — no level de-trending (ψ0 0.5811 → 0.5685) | +0.099 | +1.609 | −2 | **−26 (−0.34 %)** |
| `LEVEL_NWK=4` — four-week level window | +0.041 | +1.609 | −3 | +5 |
| `LEVEL_NWK=8` — eight-week level window | −0.018 | +1.609 | +2 | +2 |
| `LEVEL_HALFLIFE=1.0` — shorter level memory | +0.099 | +1.609 | −6 | +8 |
| `LEVEL_HALFLIFE=3.0` — longer level memory | +0.099 | +1.609 | +5 | −10 |
| **`PSI_SHRINK_MUL=0`** — no ψ drift at all | +0.099 | +0.000 | 0 | **−56 (−0.72 %)** |
| **`PSI_SHRINK_MUL=1.5`** — ψ drift 1.5× | +0.099 | +2.414 | 0 | **+29 (+0.37 %)** |
| `PSI_WINDOWS=10` — a single ten-week window | +0.099 | +1.435 | 0 | −6 |
| `PSI_WINDOWS=14` — the longest single window | +0.099 | +1.266 | 0 | −12 |
| `PREANCHOR_RAW_W=0.0` — kernel fed the smoothed level only | +0.099 | +1.609 | 0 | +2 |
| `PREANCHOR_RAW_W=1.0` — kernel fed the raw reported days only | +0.099 | +1.609 | 0 | −2 |
| **`P_BACKLOG=0.0`** — no reconciliation branch | +0.099 | +1.609 | **−26 (−0.17 %)** | **−16 (−0.21 %)** |
| `P_BACKLOG=0.034` — the pure base rate, as in the 2026-12-08 run | +0.099 | +1.609 | −8 | −5 |
| `P_HARM=0.045` — restore the 2026-12-08 harmonisation branch | +0.099 | +1.609 | −1 | +7 |
| `SD_HOLIDAY=0.0` — no holiday widening | +0.099 | +1.609 | 0 | 0 |
| `SD_HOLIDAY=0.06` — double the holiday widening | +0.099 | +1.609 | +1 | +1 |
| `G_REGIME=0.0` — no regime mixture | +0.099 | +1.609 | 0 | 0 |

**The central path is robust.** No single judgement call moves the +4 cumulative case median by
as much as **0.2 %**. For deaths the three that matter are all explicitly measured rather than
chosen: the ψ drift itself (−0.72 % if it is removed entirely, +0.37 % if multiplied by 1.5), the
level de-trending (−0.34 % if switched off), and the reconciliation branch (−0.21 % if removed).
The holiday term and the regime mixture move the median by nothing at all, as intended: they are
width, not level.

Width parameters are listed separately in section P of the script: `G_REGIME` → 0 removes the
regime mixture, `P_BACKLOG` → 0 the reconciliation branch, `SD_HOLIDAY` → 0 the holiday
widening, and `SD_OFFSET`, `SD_RW`, `SD_REPORT`, `PSI_SPREAD`, `PSI_WALK` scale the fan and are
pinned by the achieved-vs-target table in §10.4.

---

## 13. Where the data were too thin for a defensible forecast

* **The sign of the case trend.** This remains the central irreducible uncertainty, and this
  week it got *more* ambiguous, not less: the six-week fitted slope is now −0.02 %/week, the
  42-day GLM −0.01 %/week, and the three-week aggregate +2.58 %. CDC CFA's assessment says
  reported cases "may have levelled off in recent weeks, but this may not reflect the true
  trend". The forecast resolves this by weighting persistence at 0.66 and letting the remaining
  0.34 carry a blend that happens to be +0.1 %/week. A reader who believes the plateau is about
  to break in either direction will find the relevant quantile in the +3/+4 rows rather than in
  the median.
* **The last two days.** 53 and 52 confirmations on 11 and 12 December, with new-sample
  positivity in the two epicentre provinces at 10.9 % and 8.8 % on the largest denominators of
  the week. Two days is not a trend, and the historical two-day-tail diagnostic flips sign with
  the sample window (§3.1), so nothing is done with it. If those two days are the start of a
  genuine decline rather than noise, this forecast's medians are high, and the `lo70`–`lo90`
  columns are where that case lives.
* **Whether the ψ rise is epidemiology or ascertainment.** ψ has risen from a pooled 0.4877
  (weeks 11–9) to 0.5673 (weeks 2–0), and the forecast projects it onward at +1.61 %/week. The
  repository cannot say *why*. Two readings are both consistent with everything in it: deaths are
  genuinely taking a larger share of confirmations as North Kivu — lethality 56.9 % against a
  national 49.7 % — takes roughly 60 % of new confirmations; or *case* ascertainment among the
  living is falling while post-mortem ascertainment holds, which INSP's own positivity splits
  (North Kivu on 12 December: 23.1 % on samples from deaths against 6.7 % on new samples from the
  living) would support. The two have the same implication for the *reported* numbers this
  deliverable forecasts, but opposite implications for the true epidemic. Resolving that is the
  under-ascertainment deliverable's job, not this one's.
* **The testing denominator.** Dropped entirely again (§5.5), and this week for a new reason:
  INSP stopped publishing a single national positives/samples line after 5 December, so the two
  comparable blocks the previous runs used no longer exist. A positivity series restricted to new
  samples from living suspects, published nationally, would be the single most valuable addition
  to this forecast; the provincial fragments now published are the closest thing to it.
* **The provincial split.** On 12 December only 23 of Ituri's 36 health zones reported to the
  surveillance pillar, Haut-Uele's point-of-entry completeness was 29.4 %, and three provinces'
  contact indicators were "not available". A bottom-up provincial forecast is not defensible on
  this reporting and is not attempted (§5.7).
* **The reconciliation.** Whether, when and in which direction the reference series takes the
  Ituri/Tshopo reconciliation is a reporting decision, not an epidemiological quantity. It is a
  5 % per-window branch — a base rate of one event in 30 weeks, raised by half because INSP says
  on seven consecutive days that the figures may be revised. The branch is strictly positive
  because the series has never been revised downward in 202 rows; that is a precedent, not a
  guarantee.
* **The holidays.** The `+2` window spans Christmas and the `+3` window New Year. General
  surveillance experience says such weeks dip; the two national holidays inside *this* series
  show no dip and INSP has published daily throughout. The forecast therefore adds width and no
  shift, which is the honest answer rather than the confident one. A separate risk that cannot be
  forecast at all: if no sitrep is published for 2026-12-27 or 2027-01-03, those rows have no
  observation to be scored against.
* **Access blind spots.** External reporting for early December describes fighting in Ituri
  cutting seven health zones off from humanitarian aid for about two weeks, with roughly 1 000
  contacts unmonitored and testing and safe burials suspended there; the repository records
  unsampled bodies in Mandima, population flight from Rungu, and a refusal of access at a
  military camp in Isiro. Counts that are not collected do not appear in this series at the time
  they occur; whether they appear later, and when, is exactly what the reconciliation branch and
  `P_EXPANSION` are for, and neither is measured.
* **Anything beyond 28 days.** The external rolling-origin evaluation of this outbreak stopped
  at 21 days and judged 28-day forecasts untestable. The `+4` row here reaches **29** days and is
  published because the contract asks for it, with the widest band of the four.
