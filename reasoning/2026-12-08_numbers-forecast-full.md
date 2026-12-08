# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-12-08 (Tuesday, from the pipeline runtime contract)
**Information cutoff** the repository as it stands on 2026-12-08; nothing published after
that is used
**Output CSV** `forecasts/numbers/2026-12-08_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-12-01_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-12-08_numbers_model.py`
(identical copy at `forecasts/numbers/2026-12-08_numbers_model.py`)

```
python3 reasoning/code/2026-12-08_numbers_model.py                 # the published run
python3 reasoning/code/2026-12-08_numbers_model.py --no-write      # same, writes nothing
python3 reasoning/code/2026-12-08_numbers_model.py PSI_SHRINK_MUL=0  # any parameter overridden
python3 reasoning/code/2026-12-08_numbers_model.py --npath=40000   # fast, non-published
```

Deterministic (seed 20261208, 200 000 Monte-Carlo paths), pure standard library, no network,
runs in about 11 s. Two consecutive runs write a byte-identical CSV
(md5 `51410afe7a2774f1ee31c88f62d1a2e7`). The script prints its whole derivation, backtests its
own point rule over 67 rolling origins **with this run's 8/7/7/7 window structure**, scores
every prior run in `forecasts/numbers/`, runs **145 self-checks** and exits non-zero if any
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

**Cases are still on the plateau; deaths are not.** Anchor-aligned (Saturday) weekly
confirmations run **440 → 497 → 445 → 456 → 453 → 503** (k = 0 … 5 back from the anchor) and
weekly confirmed deaths **276 → 246 → 242 → 245 → 220 → 262**. The death/case ratio ψ for the
week ending at the anchor is **0.627**, the highest of the 26 weekly values in this outbreak
(z = +1.9 against a mean of 0.500).

Three things drive this run:

* **The 2026-12-01 run's `+1` was right on cases and 18 % low on deaths.** Its `+1` horizon
  (2026-12-06) is 6/7 reported. Rescaled by the day-of-week weight of the six reported days,
  the observation sits at the **49th percentile for cases** (460.5 against a median of 462) and
  the **91st percentile for deaths** (293.7 against a median of 242). That is one observation,
  but it points the same way as everything else below.
* **ψ is rising, and this time the signal is robust to the window.** The fitted ψ slope is
  positive at **every** window length — +3.70 %/wk over 4 weeks, +4.30 over 5, +2.85 over 6,
  +2.02 over 8, +2.06 over 10, +1.55 over 12, +1.27 over 14 — and pooled three-week ψ rises
  monotonically over the last twelve weeks: **0.4754 → 0.5120 → 0.5149 → 0.5528**. The deaths
  Poisson GLM is positive at 28, 42 and 56 days. A fortnight ago the six-week ψ slope was
  *negative*; it is not any more. `G_PSI` goes from **+0.551 %/week to +1.373 %/week** and is
  now computed by an explicit empirical-Bayes rule rather than a hand-chosen half-shrink.
* **The `+1` window is EIGHT days, not seven,** because the anchor (2026-12-05) is a Saturday
  and the first horizon is Sunday 2026-12-13. It carries **1.1488 weeks** of day-of-week
  exposure (it contains two Sundays, the heaviest reporting day), and the `+1` row is scaled
  by that factor explicitly, not by reusing a 7-day increment.

**Headline numbers.** DRC cumulative confirmed cases **12 758 → 14 664** (90 % 14 372–15 026)
and confirmed deaths **6 332 → 7 441** (90 % 7 254–7 715) by 2027-01-03. Window increments are
**526 / 456 / 455 / 454** cases (the first over 8 days, the rest over 7) and
**300 / 262 / 265 / 267** deaths — flat cases, slowly rising deaths, implied CFR drifting from
49.63 % to 50.74 %.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, every weekly aggregate, every growth fit, ψ, the day-of-week factors, the reporting-artefact checks, the 67-origin backtest and the scoring of every prior run |
| `data/context-summaries/context_summary.json` | `surveillance_data_quality` records for DRC: the national laboratory positives/samples series quoted in §5.5, now extended to 2026-12-05 (national positivity 10.7 %, 11.6 %, 13.6 %, 8.1 %, 20.3 % on 1–5 December, on 543/567/491/631/443 samples); the collapse of the contact-tracing denominator (contacts under follow-up 39 496 → 28 319 over 1–5 December, −28 %, concentrated in Ituri, 17 568 → 6 756, −62 %); reporting completeness (South Kivu absent from the provincial alert table on every day 1–5 December; Sud-Ubangi's and Bas-Uele's contact indicators "not available" throughout; Haut-Uélé point-of-entry completeness 71 % on 5 December; Ituri case-management reporting covering 27 of 28 sites on 5 December; North Kivu ambulance data 63 % complete because five health zones did not report); the 493 unallocated Ituri confirmed deaths, last recorded on 2026-11-20 and unchanged since 2026-10-16. `risk_assessment` record for DRC, latest report date **2026-11-20**, carrying WHO's 2026-11-15 situation interpretation — still the most recent WHO read in the repository |
| `data/npi-summaries/npi_summary.json` | the daily national laboratory counts for 1–5 December used in §5.5; the national contact-follow-up rate, 81–82 % on each day from 1 to 5 December against a 95 % threshold; the national isolation census (1 244 on 1 December, 1 194 on 2 December) and the North Kivu hospitalised census falling 718 → 698 → 675 → 629 → **613** over 1–5 December while Ituri held 370 → 355 → 303 → 310 → 312; North Kivu death alerts 68, 80, 80, 88, **88 plus 86 postponed from the previous day** over 1–5 December, with 87 alerts again postponed at the end of 5 December; Ituri safe-burial completion 72 %, 80 %, 62 %, 86 %, 64 % over the same days; Tshopo's sampling collapse on 4 December (2 of 19 validated suspected cases sampled, no post-mortem swab for the death alerts notified, none of 12 safe-burial alerts acted on); Bas-Uélé's single death alert on 4 December giving rise to no safe burial and no swab; delays in paying frontline providers' September/October bonuses causing demotivation, and a provider strike at the Masereka transit centre (North Kivu) on 5 December; security incidents in Tshopo on 3 December including the arrest of two treating physicians; North Kivu IPC/WASH scorecard averages falling 56 → 49 → 42 over 2–5 December |
| `data/pharma-summaries/pharma_summary.json` | vaccination to 2026-12-05 (§7): North Kivu cumulative 6 901 (30 Nov) → 6 976 → 7 286 → **7 495** (3 Dec), of whom 6 438 frontline providers and 1 057 contacts; Haut-Uélé stalled at 6 099 of 7 011 pre-registered (87 %) with stock at zero by 5 December until 4 000 further doses reached Durba on 4 December, 80 people being vaccinated on 5 December; Ituri continuing Ervebo vaccination of frontline and contact populations at Bunia (cumulative 4 892) and Mongbwalu (683) alongside vaccine-efficacy research; Tshopo reporting a cumulative **85** confirmed patients placed under experimental therapeutic management |
| `data/spread-summaries/spread_summary.json` | provincial context: 22 locations with a last confirmed case dated 2026-12-05, across Ituri, North Kivu, Haut-Uélé and Tshopo, all `active` |
| `forecasts/numbers/*_full.csv` (every prior run) and `reasoning/2026-12-01_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` was **not** used: this deliverable is DRC-only. No
`prior_forecasts/` directory is mounted; the previous runs are read directly out of
`forecasts/numbers/` by the script and scored in §10.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-12-08

| Source | URL | Used for |
|---|---|---|
| CDC Center for Forecasting and Outbreak Analytics, "Scenario assessment: 2026 Ebola disease outbreak caused by Bundibugyo virus in the Democratic Republic of Congo", assessment dated **2 November 2026**, indicators as of **30 October 2026** — re-checked on 2026-12-08 and **still not updated** | https://www.cdc.gov/cfa-qualitative-assessments/php/data-research/eboladrc2026-scenarioassessment.html | **the main external forecast context.** Scenario C (very large, sustained, high-intensity transmission in multiple areas) judged most likely with **moderate confidence**, citing significant data gaps; no indicator is consistent with Scenario A (rapid control). The growth-rate indicator is placed under Scenario B — "not clearly declining from week to week" — and reported cases "may have stabilized … but this is uncertain", with under-detection, variation across health zones and reporting lags named as the reasons growth could still be increasing. Also the basis for the pharmaceutical judgement in §7: "No vaccines or therapeutics with demonstrated effectiveness against Bundibugyo virus are available." It publishes **no numerical projection**, so it sets no number here — it sets the *symmetry* of the regime mixture and the refusal to impose a turning point. |
| Verheyden, Mudogo & Jacquet, "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation…", medRxiv 2026.07.28.26359159, posted 2026-07-30 (**preprint, not peer reviewed**) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | the external evidence behind the large `W_BASE`: in a rolling-origin evaluation of this outbreak at 7/14/21 days, a recent-increment **baseline** gave the most accurate point forecasts for confirmed cases with optimal ensemble weight ≈0.8–0.9 at every horizon; the baseline's own intervals were "often too narrow"; a Gompertz saturating-growth model had the worst 80 % coverage and was excluded; 21 days was the longest horizon that could be fairly evaluated. Motivates (a) the large `W_BASE`, (b) no saturating curve, (c) the extra width at +4. |
| Bracher, Ray, Gneiting & Reich / COVID-19 Forecast Hub evaluation literature (e.g. PMC11098513) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11098513 | two general findings used as method discipline: a persistence-style baseline whose median is last week's incidence is hard to beat, and interval coverage degrades sharply in phases of rapid change while over-covering in flat phases. |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| UK Health Security Agency weekly influenza and COVID-19 surveillance reports (week 52/week 1 editions) and Ireland's HPSC integrated respiratory virus bulletin (week 52) — surfaced by a 2026-12-08 methodology search on holiday reporting effects | https://www.gov.uk/government/statistics/national-flu-and-covid-19-surveillance-reports-2025-to-2026-season/national-flu-and-covid-19-surveillance-report-24-december-2025-week-52 ; https://www.hpsc.ie/a-z/respiratory/acuterespiratoryinfection/surveillance/integratedreports/IRV_bulletin_week_52_2025.html | the general finding that surveillance indicators typically **dip between Christmas and New Year** through changed testing, reporting and health-seeking behaviour, and that this is a caution on interpretation rather than a quantified adjustment. Used *only* to justify extra **width** at `+4` (`SD_NEWYEAR`), never a shift of the median — see §3.1, where the two national holidays inside this series show no dip at all. |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22), 11 June 2026 | https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only; calibrated to situation reports from late May/early June, more than six months before the anchor. Used to place the isolation-coverage lever qualitatively, not to set any number. |

A 2026-12-08 search for a **December** scenario update or numerical projection for this outbreak
returned nothing newer than the 2 November CDC CFA assessment.

**No web source supplied a current-outbreak count.** Every figure in this forecast traces to
`data/processed/DRC_numerical_data_daily.csv` or to the repository's own extracted summaries.

Nothing was taken from any source about laboratory methods, specimen handling, diagnostic
procedures, clinical treatment, dosing or any other protocol-level detail. Where a source mixes
such material with public-health context, only the high-level population-level finding was used
— for example the *count* of samples analysed nationally, never how a sample is processed, and
the *number* of patients under therapeutic management, never what that management consists of.

### 1.3 The one standing external disagreement

Africa CDC's continental brief of 2026-11-01 and ECDC's 2026-11-05 entry both carry the
**harmonised** Ituri death track (the 2026-10-29 harmonisation raised Ituri's cumulative deaths
from 3 436 to 3 750, +314, and the national CFR by about 2.4 points). The reference series stays
on the **un-harmonised** track — CFR **49.63 %** at the anchor — and the Ituri health-zone table
has carried the same **493 unallocated confirmed deaths** on 2026-10-16, 2026-11-12 and
2026-11-20, with nothing in the 21 November – 5 December reporting to change it. It is carried
here as the explicit `P_HARM` branch (probability **0.045** over the 29-day window, median +300
deaths, log-sd 0.50), landing in exactly one window on the paths that draw it — a deaths-only,
right-tail event — **not** as a shift of the central path. It is trimmed from the 2026-12-01
run's 0.05 on a seventh clean week.

---

## 2. Frame

```
forecast_date   2026-12-08
anchor_date     2026-12-05   (latest date on or before the cutoff on which the DRC
                              series reports cumulative confirmed cases or deaths)
anchor          12 758 cumulative confirmed cases
                 6 332 cumulative confirmed deaths     (CFR 49.63 %)
country         DRC

+1  2026-12-13   days_from_anchor  8   new = 2026-12-06 .. 2026-12-13   (8 days)
+2  2026-12-20   days_from_anchor 15   new = 2026-12-14 .. 2026-12-20   (7 days)
+3  2026-12-27   days_from_anchor 22   new = 2026-12-21 .. 2026-12-27   (7 days)
+4  2027-01-03   days_from_anchor 29   new = 2026-12-28 .. 2027-01-03   (7 days)
```

**The anchor is a Saturday**, so the `+1` bridging interval is **8 days**. Three consequences,
all handled explicitly rather than by reusing a weekly increment:

1. The `+1` window carries **1.1488 weeks** of day-of-week exposure, not 1.0. The damped
   day-of-week factors sum to **8.0414** over 2026-12-06 … 2026-12-13 (asserted by the script),
   because the window contains **two Sundays** and Sunday is the heaviest reporting day
   (raw factor 1.083). The central `+1` case total is therefore the daily level times 8.0414,
   not times 7 or 8.
2. One-and-one-seventh weeks of rate error are carried, so `+1` is wider than it was in the
   2026-12-01 run (which had an exactly 7-day bridge). `TGT_SD_CASES[0]` rises from 0.102 to
   **0.108** for this reason alone.
3. In `+2`, `+3` and `+4` the day-of-week factors cancel exactly (the script asserts each of
   those three windows sums to 7.000), so no part of those rows depends on them. They are
   retained for the daily path that feeds the death-lag kernel.

Three of the eight `+1` days (6, 7 and 8 December) have already elapsed at the forecast date;
their epidemiology is fixed but unreported.

`cumulative` at each horizon = the reported cumulative count on that date. On **every simulated
path** `cumulative = anchor + Σ new`, so the `new` and `cumulative` rows are marginals of one
object. The quantiles are not additive: only at `+1` does each cumulative quantile equal
anchor + the matching `new` quantile, and the script imposes that identity exactly.

---

## 3. The series the forecast starts from

195 rows carry a confirmed-case value, 2026-05-14 → 2026-12-05. Three reporting gaps in the last
120 days — 2026-10-07 and 2026-10-08 (covered by the 2026-10-09 report) and 2026-11-02 (covered
by 2026-11-03) — are spread evenly over the days they cover so that weekly aggregates are not
distorted by a missed sitrep. Every day from 2026-11-03 to the anchor is reported individually.

Weeks below are **anchor-aligned**, so they end on Saturdays this run (they ended on Sundays in
the 2026-12-01 run; the two sets of weekly totals are therefore not directly comparable
week-by-week, which is why the headline quotes the Saturday-aligned series throughout).

| k | week ending | new cases | new deaths | ψ = deaths/cases |
|---|---|---|---|---|
| 0 | **2026-12-05** | **440** | **276** | **0.6273** |
| 1 | 2026-11-28 | 497 | 246 | 0.4950 |
| 2 | 2026-11-21 | 445 | 242 | 0.5438 |
| 3 | 2026-11-14 | 456 | 245 | 0.5373 |
| 4 | 2026-11-07 | 453 | 220 | 0.4857 |
| 5 | 2026-10-31 | 503 | 262 | 0.5209 |
| 6 | 2026-10-24 | 509 | 280 | 0.5501 |
| 7 | 2026-10-17 | 477 | 225 | 0.4717 |
| 8 | 2026-10-10 | 434 | 222 | 0.5115 |
| 9 | 2026-10-03 | 477 | 213 | 0.4465 |
| 10 | 2026-09-26 | 395 | 202 | 0.5114 |
| 11 | 2026-09-19 | 472 | 224 | 0.4746 |
| 12 | 2026-09-12 | 596 | 300 | 0.5034 |

Last 10 daily increments — cases `87 78 64 48 60 58 66 67 51 90`, deaths
`35 47 31 26 40 40 47 49 31 43`.

Fitted weekly log-slopes, in %/week, by window length:

| window | 4 wk | 5 wk | 6 wk | 8 wk | 10 wk | 12 wk | 14 wk |
|---|---|---|---|---|---|---|---|
| cases | +0.03 | +0.28 | **−1.19** | −1.24 | −0.34 | +0.31 | −0.98 |
| deaths | +3.74 | +4.58 | +1.67 | +0.78 | +1.72 | +1.86 | +0.29 |
| **ψ** | **+3.70** | **+4.30** | **+2.85** | **+2.02** | **+2.06** | **+1.55** | **+1.27** |

The case row changes sign four times; the ψ row does not change sign at all. That contrast is
the whole substance of this run.

### 3.1 Reporting-artefact checks (all printed by the script)

**The tail is NOT a late-reporting dip — if anything the opposite.** Last-2-day mean / prior-5-day
mean = **1.179** (70.5/day against 59.8/day). The script's dip threshold is 0.80; nothing here
triggers it, and no bridging correction is applied in either direction.

**The anchor day is a spike, and it is deliberately given no trend weight.** 2026-12-05 reported
**90** confirmations against a trailing mean of 62.9/day — a ratio of **1.43**, and the largest
daily count since 2026-11-17 — on a Saturday, normally the second-lightest reporting day (raw
factor 0.919). Over 179 historical origins, the **13** whose last day ran ≥1.35× the trailing
mean went on to a next-7-day total **1.135 ×** the trailing week, against **1.043 ×** for the
other 166. n = 13 is far too small to carry trend weight, and the 2026-11-24 run was misled by
exactly this class of short, noisy diagnostic (its §10.4 records the damage). **No upward
correction is applied.** The spike enters only through the trailing week that the level
estimator in §4 uses, where it is one of six weeks and carries 38 % of the weight.

The spike is, however, *corroborated by the laboratory counts* rather than looking like a dump:
INSP reports 90 positives of **443** samples analysed on 5 December, a national positivity of
20.3 % — the highest of the fortnight — with Ituri alone at 26.9 % on 108 new samples. A backlog
dump would raise the numerator on an unchanged or larger denominator; this raised the numerator
on the *smallest* denominator of the week. That is why it is treated as noisy signal, not as an
artefact to be removed.

**Day of week.** Over the last 56 days the raw factors are Mon 1.046, Tue 1.037, Wed 1.044,
Thu 0.954, **Fri 0.917, Sat 0.919**, Sun 1.083 — damped by half (`DOW_DAMP = 0.50`) and
renormalised to mean 1 they become 1.023, 1.019, 1.022, 0.977, 0.958, 0.959, 1.041. They cancel
exactly over `+2`, `+3` and `+4` and sum to **8.0414** over the 8-day `+1` window (asserted).

**Publication calendar, and the New Year.** The `+3` horizon falls two days after Christmas and
the `+4` window (2026-12-28 … 2027-01-03) spans New Year. General surveillance experience is
that indicators dip between Christmas and New Year through changed testing, reporting and
health-seeking behaviour (UKHSA and HPSC week-52 bulletins, §1.2). **This series gives no
support for applying that here.** It contains two DRC national holidays:

* **30 June (Independence Day): 73 confirmations**, against 30 the day before and 54 the day
  after — a *rise*, not a dip;
* **1 August (Parents' Day): 74**, against 69 the day before and 54 the day after.

INSP has published a daily sitrep on every Sunday and every public holiday inside the series,
and the response is staffed by provincial teams and international partners who have worked
through every other holiday to date. There is therefore **no evidential basis for shifting the
`+4` median down**, and shifting it down on general-literature grounds would be importing an
assumption the data contradict. The risk is carried entirely as **extra width**: `SD_NEWYEAR =
0.030`, an additional per-window publication shock applied to `+4` only. §12 shows what setting
it to 0 or to 0.06 does (almost nothing to the median, a little to the tails). A separate,
unquantifiable risk is that the 2027-01-03 sitrep simply does not appear, in which case the
`+4` row has no observation to be scored against; that is an evaluation problem, not a forecast
one, and it is recorded in §13.

**Backlogs.** One comparable event in 29 weeks: 2026-07-22, **+369 cases and +236 deaths in a
single day**. That empirical rate, 0.034/week, is `P_BACKLOG = 0.034`.

**The reporting base is shrinking in ways that do not touch the case count but do touch its
reliability.** Contacts under follow-up fell from 39 496 on 1 December to 28 319 on 5 December
(−28 % in four days), almost entirely in Ituri (17 568 → 6 756, −62 %), while the published
follow-up rate held at 81–82 %. The North Kivu hospitalised census fell 718 → 613 over the same
days. South Kivu was absent from the provincial alert table on all five days; Sud-Ubangi's and
Bas-Uélé's contact indicators were "not available" throughout; Tshopo sampled 2 of 19 validated
suspected cases on 4 December and took no post-mortem swab for the death alerts notified. None
of this enters the central path — it is why `SD_REPORT` stays at 0.045 and why the regime
mixture is symmetric (§11.1).

---

## 4. The level at the anchor (`L0`)

`L0` = exponentially weighted mean of the trailing `LEVEL_NWK = 6` weekly totals, each
de-trended to the anchor with `DETREND_MUL ×` the **fitted** weekly slope, half-life
`LEVEL_HALFLIFE = 1.6` weeks (weights 1.0000, 0.6484, 0.4204, 0.2726, 0.1768, 0.1146, summing to
2.6329 — 38 % of the weight on the most recent week, 86 % on the most recent four).

`DETREND_MUL = G_CASES / G_WK_C = 0.295` is **not an extra assumption**: it is the ratio the
growth blend in §5 already implies, so the level and the projection use the *same* trend. (The
script clamps it to [0, 1]; at the published settings the clamp is inactive.)

```
cases   weeks used 440 497 445 456 453 503   fitted slope -1.187 %/wk, applied at 0.295
        L0_CASES  = 457.28 per week = 65.326 per day   (trailing week 440 = 62.86/day)
deaths  weeks used 276 246 242 245 220 262   fitted slope +1.666 %/wk, applied at 0.295
        L0_DEATHS = 256.71 per week = 36.672 per day   (trailing week 276 = 39.43/day)
        psi0 = 256.71 / 457.28 = 0.5614
```

`L0_CASES` is 3.9 % **above** the trailing week and 1.8 % below the six-week mean (465.7); the
script asserts both levels are within 10 % of their trailing week. `L0_DEATHS` is 7.0 % **below**
its trailing week.

**On ψ0 specifically**, because this is the number that moves the deaths rows: the pooled
death/case ratio is **0.5528** over the last 3 weeks, **0.5336** over 6 and 0.5140 over 12, and
the trailing week alone is 0.6273. `psi0 = 0.5614` sits **5.2 % above the six-week pooled ratio
and 10.5 % below the trailing week** — i.e. the level estimator shrinks the outlying 0.627 week
substantially, and ψ0 is *not* an independent assumption: it is the ratio of two levels
estimated the same way. The script asserts ψ0 lies between the six-week pooled ratio and the
trailing week.

**Why 6 weeks and a 1.6-week half-life.** The backtest in §5.1 sweeps the estimator over 67
rolling origins since 2026-09-01 **with this run's 8/7/7/7 windows**. Four weeks is noisier at
every horizon (mean rmse 0.152 against 0.143), ten weeks drags the September level (596) into
the current plateau (0.155), and six-to-eight weeks sits on a flat optimum (0.143 / 0.138).
Eight weeks and a 3.0-week half-life score marginally better than the published 6 / 1.6
(0.138 and 0.140 against 0.143), but the difference is not material: `LEVEL_NWK=8` moves the +4
cumulative case median by **+4** and the death median by **−3**, and moving the half-life to
1.0 or 3.0 weeks moves the +4 cumulative case median by **−8 and +6** and the death median by
**+17 and −13** (§12). The 6 / 1.6 setting is kept for continuity with the five previous runs,
so that the run-to-run comparisons in §10 are like-for-like; a reader who prefers the backtest
optimum will find the whole difference inside §12.

---

## 5. Growth reads for cases (`G_CASES`)

Four live reads plus one that is deliberately dropped; weights sum to 1.

| read | value %/week | weight | what it is |
|---|---|---|---|
| `G_BASE` persistence | +0.000 | **0.66** | §5.1 |
| `G_GLM` Poisson GLM, 42 d of daily counts, damped DOW | **−1.206** | 0.14 | §5.2 |
| `G_WK` log-linear on the 6 trailing weekly totals | **−1.187** | 0.08 | §5.3 |
| `G_3WK` 3-week aggregate vs the preceding 3 weeks | **−0.716** | 0.12 | §5.4 |
| `G_LAB` testing denominator | (read computed, not used) | **0.00** | §5.5 — dropped |

```
G_CASES = 0.66(0) + 0.14(-0.01206) + 0.08(-0.01187) + 0.12(-0.00716) + 0.00(G_LAB)
        = 0 - 0.0016884 - 0.0009496 - 0.0008592
        = -0.0034972  =  -0.3497 % / week
```

This is **0.295 of the fitted six-week slope** (−0.3497 / −1.187), and that same 0.295 is used
to de-trend the level (§4). The weights are carried over unchanged from the 2026-12-01 run; the
blend moves from −0.497 to −0.350 %/week only because the three trend reads themselves softened
(the three-week aggregate decline shrank from −4.31 % to **−2.12 %**).

### 5.1 Why persistence carries two thirds of the weight

**The slope still has no stable sign.** See the table in §3: four-week +0.03, five-week +0.28,
six-week −1.19, eight-week −1.24, ten-week −0.34, twelve-week +0.31, fourteen-week −0.98 %/wk;
and the Poisson GLM gives **+0.755 %/wk on 28 days, −1.206 % on 42, −1.376 % on 56**. When every
second window flips the sign, the honest central path is close to flat.

**The backtest agrees, with this run's exact window structure.** The script re-forecasts
8/7/7/7-day windows from every origin, using the same level estimator, and sweeps the multiplier
`gmul` applied to the fitted slope in *both* the de-trending and the projection:

```
origins from 2026-09-01 (n=67)
  cases  gmul=0.0  bias -0.045 -0.072 -0.078 -0.064   rmse 0.131 0.155 0.152 0.114  (mean 0.138)
  cases  gmul=0.3  bias -0.034 -0.056 -0.058 -0.041   rmse 0.131 0.161 0.158 0.122  (mean 0.143)
  cases  gmul=1.0  bias -0.008 -0.019 -0.011 +0.014   rmse 0.146 0.198 0.207 0.195  (mean 0.186)
origins from 2026-10-01 (n=37)
  cases  gmul=0.0  bias +0.006 +0.000 -0.014 -0.034   rmse 0.060 0.064 0.071 0.068  (mean 0.066)
  cases  gmul=0.3  bias +0.011 +0.008 -0.004 -0.022   rmse 0.075 0.093 0.101 0.092  (mean 0.090)
  cases  gmul=1.0  bias +0.024 +0.027 +0.019 +0.006   rmse 0.121 0.167 0.190 0.189  (mean 0.167)
```

A flat projection has the **lowest rmse at every horizon in both samples**, and the advantage
widens monotonically as `gmul` rises. What `gmul > 0` buys is bias: in the longer sample, which
contains September's decline, `gmul = 0` over-predicts by 4.5–7.8 log points and `gmul = 1`
is nearly unbiased. In the recent plateau the ordering reverses. **`gmul = 0.295` is where the
long-sample bias is cut by about a quarter while the recent-sample rmse penalty is still
modest** — and it is a quantity the blend produces rather than one set by hand.

Two external supports: the rolling-origin evaluation of this same outbreak put optimal ensemble
weight 0.8–0.9 on a recent-increment baseline for confirmed cases; and CDC CFA's scenario
assessment, re-checked on 2026-12-08 and unchanged since 2 November, places the growth-rate
indicator under Scenario B ("not clearly declining from week to week") and says reported cases
"may have stabilized … but this is uncertain".

### 5.2–5.3 The two estimators of the medium-term trend

`G_GLM` (−1.206 %/wk; quasi-Poisson dispersion **2.99** on 42 days of daily counts with damped
weekday terms) and `G_WK` (−1.187 %/wk on six weekly totals) are **two estimators of the same
thing** and land 0.02 points apart — closer than in any previous run. Their combined 0.22 weight
is really one read; they are kept separate so the sensitivity table can show that neither drives
the answer (dropping both and giving the weight to persistence moves the +4 cumulative case
median by **+15, i.e. +0.10 %**).

### 5.4 The three-week aggregate, computed from the series at the anchor

WHO's published read (situation interpretation for 2026-11-15, carried in the repository's
`risk_assessment` record with report date 2026-11-20 — still the latest WHO read in the
repository) was that three-week totals fell 6.7 % for cases and 4.6 % for deaths between weeks
41–43 and 44–46, with "no downward trend over the last six weeks".

At this anchor the same statistic, recomputed on the anchor-aligned series, has **shrunk further
for cases and reversed for deaths**:

```
cases   weeks ending 11-07,10-31,10-24 = 1412  ->  11-21,11-28,12-05 = 1382 :  -2.12 %
        G_3WK (cases)  = ln(0.9788)/3 = -0.00716 / week
deaths  weeks ending 11-07,10-31,10-24 =  727  ->  11-21,11-28,12-05 =  764 :  +5.09 %
        G_3WK (deaths) = ln(1.0509)/3 = +0.01655 / week
```

So on WHO's own preferred statistic the case decline is now about a third of what it was a
fortnight ago (−4.31 % → −2.12 %), and the death series has gone from −3.19 % to **+5.09 %**.
That reversal is the single most legible piece of evidence behind §6.

### 5.5 The testing denominator (`G_LAB`), and why it is dropped again

National daily positives and samples analysed, as quoted in the repository's own JSON summaries
(only the **counts** are used — nothing about how a sample is handled or processed). The series
now extends to the anchor:

| date | pos | samples | positivity | | date | pos | samples | positivity |
|---|---|---|---|---|---|---|---|---|
| 11-24 | 66 | 514 | 12.8 % | | 11-30 | 60 | 514 | 11.7 % |
| 11-25 | 68 | 369 | 18.4 % | | 12-01 | 58 | 543 | 10.7 % |
| 11-26 | 87 | 750 | 11.6 % | | 12-02 | 66 | 567 | 11.6 % |
| 11-27 | 78 | 566 | 13.8 % | | 12-03 | 67 | 491 | 13.6 % |
| 11-28 | 64 | 546 | 11.7 % | | 12-04 | 51 | 631 | 8.1 % |
| 11-29 | 48 | 419 | 11.5 % | | 12-05 | 90 | 443 | 20.3 % |

The positives equal the series' own daily confirmed-case increments on **32 of the 35 dates in
the script's table** (the exceptions are 2026-10-28, off by 3, 2026-11-06, off by 1, and
2026-11-03, a gap day). That is the check that the laboratory counts and the national confirmed
series are the same counting frame, and it is a self-check in the script.

The read itself is again not usable, and the reason is again that **its sign depends on the
block length, for a traceable reason**:

```
short blocks  332/2675 = 12.41 % (12-01..12-05) vs 471/3678 = 12.81 % (11-24..11-30)
              -> -3.7 % / week
long  blocks  803/6353 = 12.64 % (11-24..12-05) vs 544/5272 = 10.32 % (11-10..11-20)
              -> +9.4 % / week
```

The long block's **base** window contains 19 and 20 November, the two-day positivity collapse
(5.7 % and 6.2 %) that the 2026-12-01 run established was an anomaly rather than a step down.
That anomaly deflates the base and manufactures a +9 %/week rise. The short-block read, which
excludes it, is −3.7 %/week. **`W_LAB = 0.00`.** §12 shows that re-enabling it at the
2026-11-24 run's weight of 0.06 (which brings the long-block read in, capped at ±8 %/week)
moves the +4 cumulative case median by **+28, i.e. +0.19 %** — upward, this time.

What the table *does* establish is a negative that matters for §3.1: the 5 December spike came
with the **highest positivity of the fortnight on the smallest denominator**, so it is not a
throughput artefact.

### 5.6 Trend damping (`PHI = 0.85`)

Instantaneous growth at *w* weeks ahead = `G_CASES × 0.85^w`: −0.297 %/wk at week 1, −0.253 % at
2, −0.215 % at 3, **−0.183 % at 4**. Funk et al. find epidemic-forecast calibration good at 1–2
weeks and deteriorating fast beyond; CDC's assessment says no indicator suggests rapid control.
With `G_CASES` this small the damping is almost inert for cases — removing it (`PHI=0.999`)
moves the +4 cumulative case median by **−3**. It matters slightly more for deaths, because it
also damps the ψ drift: `PHI=0.999` raises the +4 cumulative death median by **+5**, `PHI=0.70`
lowers it by **−4** (§12).

### 5.7 What is *not* in the blend

A **provincial bottom-up** read is deliberately absent, as in the three previous runs. The
reporting will not carry it: South Kivu was absent from the provincial alert table on every day
from 1 to 5 December; Sud-Ubangi's and Bas-Uélé's contact indicators were "not available"
throughout; Ituri's case-management reporting covered 27 of 28 sites on 5 December and North
Kivu's ambulance data were 63 % complete because five health zones did not report. A provincial
decomposition built on that is a decomposition of the reporting, not of the epidemic.

---

## 6. Deaths — the substantive change this run

### 6.1 The lag structure is read off the data

Cross-correlation of the 7-day-smoothed logs over the last 100 days peaks at **lag 0
(r = 0.765)** and decays monotonically (0.719 at 1 day, 0.617 at 3, 0.327 at 7). That is what the
series should look like when a large share of confirmed deaths occur in the community and are
confirmed post mortem — in the first five days of December North Kivu alone recorded 68, 80, 80,
88 and 88 death alerts and INSP's own laboratory breakdowns put positivity on samples taken from
deaths two to four times higher than on new samples from living suspects — so one event enters
the case series and the death series on the same day. The kernel is front-loaded with a short
tail for deaths of patients already admitted:

```
LAG = [0.45, 0.20, 0.15, 0.10, 0.06, 0.03, 0.01]   (lags 0..6 days, mean lag 1.25 days)
```

With case intensity this flat the kernel is near-inert; its exact shape is not a material
judgement call.

### 6.2 ψ drift: measured, shrunk by an explicit rule, and averaged over window lengths

The model does **not** forecast deaths independently. It forecasts ψ(t), deaths per lag-weighted
confirmed case, anchored at ψ0 = 0.5614 (§4) and drifting at `G_PSI`.

The 2026-12-01 run estimated `G_PSI` as **half** the 10-week raw slope, and said so: "halving it
is a disciplined guess, not a measurement". This run replaces the guess with a rule. For each
window length the script computes the log-linear slope **and its standard error from the
regression's own residuals**, then applies the empirical-Bayes shrink
`s = 1 − SE²/slope²` (the posterior-mean shrink toward zero when the prior variance is estimated
as `max(0, slope² − SE²)`), clipped to [0, 1], and averages the shrunk slopes over
`PSI_WINDOWS = (6, 8, 10, 12, 14)`:

| window | raw %/wk | SE %/wk | t | EB shrink | shrunk %/wk |
|---|---|---|---|---|---|
| 6 | +2.853 | 1.979 | +1.44 | 0.519 | +1.480 |
| 8 | +2.021 | 1.251 | +1.62 | 0.617 | +1.247 |
| 10 | +2.060 | 0.836 | +2.46 | 0.835 | +1.721 |
| 12 | +1.550 | 0.611 | +2.54 | 0.845 | +1.309 |
| 14 | +1.274 | 0.462 | +2.76 | 0.868 | +1.106 |
| | | | | **mean** | **+1.3727** |

```
G_PSI    = +1.3727 % / week
G_DEATHS = G_CASES + G_PSI = -0.3497 + 1.3727 = +1.0230 % / week
```

Averaging over window lengths removes the window-picking judgement the previous run had to make
by hand; §12 shows that using the single 10-week window instead would give +1.72 %/wk and the
single 14-week window +1.11 %/wk, moving the +4 cumulative death median by **+7 and −5**.

**Three independent corroborations that the direction is right, not just the arithmetic.**

1. **Pooled three-week ψ rises monotonically over twelve weeks**: 0.4754 (weeks k = 11…9) →
   0.5120 (k = 8…6) → 0.5149 (k = 5…3) → **0.5528** (k = 2…0). The script asserts this
   monotonicity. A single outlying week cannot produce four rising blocks.
2. **The direct deaths blend agrees in sign.** Running the same three structural reads on deaths
   directly gives GLM +2.059, six-week +1.666, three-week +1.655 → blend **+0.620 %/week**,
   against the ψ route's +1.023 %/week — a gap of **0.40 points/week**, which the script asserts
   is under 1.5. Both routes are positive, which was *not* true a fortnight ago (the
   2026-12-01 run had −0.616 %/week on the direct route against +0.053 on the ψ route). The ψ
   route is preferred because it keeps cases and deaths coherent on every simulated path.
3. **The backtest shows the flat rule under-predicting deaths in exactly the recent sample.**
   Over the 37 origins since 2026-10-01, `gmul = 0` has deaths bias **+0.038 / +0.047 / +0.047 /
   +0.040** at +1…+4 — a systematic 4–5 % under-prediction — while the corresponding case biases
   are +0.006 / +0.000 / −0.014 / −0.034. The deaths rule has been running low and the case rule
   has not.

The provincial mix is consistent with it: INSP for 2026-11-20 put North Kivu's lethality at
**55.9 %**, above the national average, while North Kivu took 38.5 % of new confirmations; North
Kivu is where death alerts rose through the first five days of December (68 → 88, with 86
further alerts carried over into 5 December and 87 carried out of it), and where safe-burial and
IPC performance deteriorated (scorecard averages 56 → 49 → 42 over 2–5 December).

### 6.3 The pre-anchor input to the kernel

The kernel reaches up to six days before the anchor. This run's last two reported days are
51 cases / 31 deaths and 90 / 43 — ratios 0.61 and 0.48 against a 0.56 baseline, i.e. internally
consistent (the 2026-11-24 run faced a tail that was not, and down-weighted the raw days for
that reason). `PREANCHOR_RAW_W = 0.50` therefore gives the raw reported days half the weight.
The effect is small either way: 0.0 moves the +4 cumulative death median by **−3**, 1.0 by
**+3** (§12) — both inside simulation noise.

---

## 7. Which intervention effects the evidence supports inside the window

**Pharmaceutical — no distinct effect applied, and this is a judgement, not an omission.** CDC's
scenario assessment (re-checked 2026-12-08, unchanged since 2 November) still records "No
vaccines or therapeutics with demonstrated effectiveness against Bundibugyo virus are
available", notes that Ervebo's effectiveness against this virus is unclear and that
Bundibugyo-specific candidates are in early trials. The repository's pharma summaries to
2026-12-05 show a campaign that is accelerating in one province and stalled in another, and that
remains overwhelmingly aimed at frontline providers:

* North Kivu 6 901 (30 Nov) → 6 976 → 7 286 → **7 495** (3 Dec) vaccinated — about 600 in three
  days, the fastest stretch yet — of whom **6 438 frontline providers and 1 057 contacts**
  (438 high-risk), with only 213 doses in stock on 2 December before resupply;
* Haut-Uélé **stalled at 6 099** of 7 011 pre-registered (87 %), stock at **zero** by
  5 December, until 4 000 doses reached Durba on 4 December and vaccination resumed with
  80 people vaccinated on 5 December;
* Ituri continuing Ervebo vaccination of frontline and contact populations at Bunia
  (cumulative 4 892) and Mongbwalu (683) alongside vaccine-efficacy research;
* Tshopo reporting a cumulative **85** confirmed patients placed under experimental therapeutic
  management, with 52 recoveries and 25 deaths.

Roughly 700 additional people vaccinated in North Kivu between 29 November and 3 December
(6 800 → 7 495), the great majority of them frontline providers, one province stocked out for
several days, and a cumulative 85 patients under therapeutic management in another province, in
a country reporting about 440 confirmations and 270 confirmed deaths a week across seven
reporting provinces, cannot move a national confirmation or death count inside four weeks. Whatever effect exists is already
inside the realised trend that `G_GLM` and `G_WK` measure. Nothing supports adding a separate
step down inside the window — and nothing supports attributing the ψ rise to a *loss* of
treatment either, given how small the treated fraction is.

**Non-pharmaceutical — likewise folded into the measured trend, and the indicators point both
ways.**
*Deteriorating:* the national contact-follow-up rate stayed below the 95 % threshold on every day
from 1 to 5 December (81–82 %) **and its denominator collapsed 28 % in four days**, so the rate
rests on a shrinking base; Tshopo sampled 2 of 19 validated suspected cases on 4 December, took
no post-mortem swab for the death alerts notified, and acted on none of 12 safe-burial alerts;
Bas-Uélé's single death alert of 4 December produced neither a safe burial nor a swab, explicitly
attributed to weak community reporting; North Kivu's IPC/WASH scorecard average fell 56 → 49 →
42 over 2–5 December; frontline providers' September and October bonuses remain unpaid, with
INSP naming demotivation as a risk and a provider strike at the Masereka transit centre
disrupting ambulance reporting on 5 December; two treating physicians were arrested in Tshopo's
Lubunga health zone on 3 December amid community resistance and assaults on responders; bodies
intercepted in Ituri on 3 December were linked to presumed armed-group attacks and transferred
without immediate swabbing.
*Improving:* Ituri's safe-burial completion reached 80 % and 86 % on 2 and 4 December; Ituri's
bed occupancy stayed at 29–34 %, well short of saturation; North Kivu's hospitalised census fell
718 → 613 across the week; ring openings in North Kivu ran at 56–81 % and in Ituri reached 9 of 9
on 5 December; Haut-Uélé's vaccine stock-out was resolved within a day of the resupply arriving.

These enter the forecast as **width**, on both sides — which is precisely what
`P_CONTROL = P_EXPANSION = 0.27` encodes.

**Turning point — none imposed.** WHO's most recent published read in the repository
(2026-11-15) has transmission active in 48 of 68 affected health zones, incidence rising in 22 of
the 54 comparable zones and falling in 28. The spread summaries carry 22 locations with a last
confirmed case dated 2026-12-05, all `active`, across Ituri, North Kivu, Haut-Uélé and Tshopo.
Nothing in the 29 November – 5 December reporting changes that picture. That is a slow, uneven
drift, not a turn.

---

## 8. Central path — the arithmetic

Daily case intensity, days 1…29 from the anchor:

```
lambda_c(t) = (L0_CASES / 7) * exp( G_CASES * (PHI^(t/7) - 1) / ln(PHI) ) * DOW(weekday)
            = 65.326 * exp( -0.0034972 * (0.85^(t/7) - 1) / (-0.162519) ) * DOW
```

For the `+1` window the day-of-week factors do **not** cancel: they sum to 8.0414 over
2026-12-06 … 2026-12-13, so

```
+1 new cases  = 65.326 x 8.0414 x (mean damped growth factor 0.9979)  =  524.2
+2 new cases  = 65.326 x 7.0000 x 0.9948                              =  454.9
```

and the deaths for each window are the day-by-day convolution of that intensity with `LAG`,
multiplied by ψ(t):

| horizon | window | days | new cases | new deaths | deaths/cases |
|---|---|---|---|---|---|
| +1 | 2026-12-06 … 2026-12-13 | 8 | **524.2** | **298.6** | 0.5697 |
| +2 | 2026-12-14 … 2026-12-20 | 7 | **454.9** | **260.8** | 0.5733 |
| +3 | 2026-12-21 … 2026-12-27 | 7 | **453.8** | **262.6** | 0.5787 |
| +4 | 2026-12-28 … 2027-01-03 | 7 | **452.8** | **264.2** | 0.5834 |

Per day: cases 65.53 → 64.99 → 64.83 → 64.69; deaths 37.33 → 37.25 → 37.52 → 37.74. Cases fall
by 1.3 % in total across the four windows; deaths rise by 1.1 %, because ψ rising at
+1.37 %/week damped more than offsets cases falling at −0.35 %/week damped.

**Reality check on the `+1` deaths figure, which is the one that will look large.** The eight
days immediately before the anchor (2026-11-28 … 2026-12-05) actually reported **307** confirmed
deaths and **504** confirmed cases. The central `+1` path is **298.6 deaths and 524.2 cases** —
2.7 % below the realised eight-day death total and 4.0 % above the realised eight-day case
total. The deaths row is a *mild* projection downward from the most recent eight days, not an
extrapolation of the 0.627 week.

### 8.1 Why the published medians differ slightly from the central path

| window | central | published median | difference |
|---|---|---|---|
| +1 cases | 524.2 | 526 | +0.3 % |
| +2 cases | 454.9 | 456 | +0.2 % |
| +3 cases | 453.8 | 455 | +0.3 % |
| +4 cases | 452.8 | 454 | +0.3 % |
| +1 deaths | 298.6 | 300 | +0.5 % |
| +2…+4 deaths | 260.8 / 262.6 / 264.2 | 262 / 265 / 267 | +0.5 / +0.9 / +1.1 % |

Two causes, both structural rather than assumptions:

1. **Jensen on the persistent offset.** Each path carries a rate offset `ε₀·(t/7)` with
   `ε₀ ~ N(0, 0.026²)`. Summing `exp(ε₀·t/7)` over the days of a window is convex in *t*, so the
   window total of every path — positive and negative `ε₀` alike — sits slightly above the
   midpoint approximation.
2. **The backlog branch** adds `130·exp(N(0, 0.65²))` cases (and 0.60 of that in deaths) with
   probability 0.034 per window, and the deaths rows also carry the `P_HARM` branch. Rare, large,
   strictly positive additions push the 50th percentile up by a few tenths of a percent, more for
   deaths. Setting `P_BACKLOG = 0` lowers the +4 cumulative case median by **16**.

---

## 9. The forecast

### 9.1 Median trajectory

| horizon | date | days | new cases | cum cases | new deaths | cum deaths | implied CFR |
|---|---|---|---|---|---|---|---|
| anchor | 2026-12-05 | — | — | **12 758** | — | **6 332** | 49.63 % |
| +1 | 2026-12-13 | 8 | **526** | **13 284** | **300** | **6 632** | 49.92 % |
| +2 | 2026-12-20 | 7 | **456** | **13 743** | **262** | **6 898** | 50.19 % |
| +3 | 2026-12-27 | 7 | **455** | **14 203** | **265** | **7 168** | 50.47 % |
| +4 | 2027-01-03 | 7 | **454** | **14 664** | **267** | **7 441** | 50.74 % |

At `+1` the identity `cumulative = anchor + new` holds exactly at every quantile and is imposed
by the script (12 758 + 526 = 13 284; 6 332 + 300 = 6 632). At `+2…+4` the cumulative medians sit
slightly above `anchor + Σ (new medians)`: for cases **14 664 against 12 758 + 526 + 456 + 455 +
454 = 14 649**, and for deaths **7 441 against 6 332 + 300 + 262 + 265 + 267 = 7 426** — +15 in
each case. Quantiles do not add; the cumulative rows are marginal quantiles of the accumulated
paths, and the right-skewed branches push the median of a sum slightly above the sum of
medians.

The implied CFR crosses 50 % during the window. That is a property of the un-harmonised
reference series, not a new epidemiological claim; Africa CDC's and ECDC's harmonised track has
been above it since late October (§1.3).

### 9.2 90 % intervals, in rates

| horizon | new cases 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (8 d) | 441 – 632 | 55.1 / 65.8 / 79.0 | 1.43 | −14.9 … +16.6 |
| +2 | 371 – 567 | 53.0 / 65.1 / 81.0 | 1.53 | −9.8 … +10.0 |
| +3 | 357 – 588 | 51.0 / 65.0 / 84.0 | 1.65 | −7.9 … +8.0 |
| +4 | 339 – 615 | 48.4 / 64.9 / 87.9 | 1.81 | −7.2 … +7.2 |

| horizon | new deaths 90 % | per day lo / med / hi | ratio hi/lo | sustained %/wk at lo90 … hi90 |
|---|---|---|---|---|
| +1 (8 d) | 239 – 387 | 29.9 / 37.5 / 48.4 | 1.62 | −17.9 … +24.2 |
| +2 | 202 – 350 | 28.9 / 37.4 / 50.0 | 1.73 | −11.2 … +14.5 |
| +3 | 196 – 365 | 28.0 / 37.9 / 52.1 | 1.86 | −8.6 … +11.2 |
| +4 | 188 – 386 | 26.9 / 38.1 / 55.1 | 2.05 | −7.5 … +9.8 |

Cumulative 90 % bands are far tighter in relative terms because 12 758 / 6 332 is already known:
cases at +4 **14 372 – 15 026** around 14 664 (−2.0 % / +2.5 %) and deaths **7 254 – 7 715**
around 7 441 (−2.5 % / +3.7 %).

Read as sustained rates, the +4 interval spans **−7.2 %/week to +7.2 %/week** for cases. Over the
last 13 weeks the anchor-aligned weekly total has ranged 395–596 around a mean of 473; a
sustained ±7 %/week for four weeks lands at 339 and 615, i.e. just outside that observed range on
both sides. For deaths the `lo90` of 188 at +4 is **below every one of the last 13 weekly death
totals** (the minimum is 202) and the `hi90` of 386 is **above every one of them** (the maximum
is 300). That is the intended width: wide enough to contain a swing this series has not yet made,
tight enough not to be vacuous.

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-12-01 run against what has since been reported

That run was anchored at **2026-11-29 (12 366 / 6 082)** and its `+1` horizon is 2026-12-06,
which the series does **not** reach: the series stops at 2026-12-05, so **six of the seven days**
of that window are reported (2026-11-30 Mon … 2026-12-05 Sat). The script rescales the
observation by the day-of-week weight of the six reported days — Mon+Tue+Wed+Thu+Fri+Sat under
this run's damped factors (1.023 + 1.019 + 1.022 + 0.977 + 0.958 + 0.959) = 5.958 of 7.000, a
share of **0.8512**; the 2026-12-01 run's own factors give 5.957, i.e. the same share — and compares it with the
published quantiles. This is approximate and labelled as such in the code; a straight 6/7
pro-rata would give almost the same answer (457.3 and 291.7).

| metric | observed, 6 of 7 days | rescaled to 7 days | 2026-12-01 median | 90 % band | percentile | log error |
|---|---|---|---|---|---|---|
| cases | **392** | 460.5 | 462 | 388 – 559 | **49** | **−0.003** |
| deaths | **250** | 293.7 | 242 | 195 – 309 | **91** | **+0.194** |

**Read: the case centre was almost exactly right; the death centre was 18 % low (242 against
a rescaled 293.7, a log error of +0.194) and the observation landed near the top of the 90 %
band.** The 2026-12-01 run set `G_PSI` to half the
10-week slope (+0.551 %/week) and described the halving as "a disciplined guess, not a
measurement", flagging it as "the single parameter most worth a reader's attention". It was. The
response in this run is **not** to chase the one observation, but to replace the guess with a
rule and let the rule say what it says:

* `G_PSI` is now the **mean of empirical-Bayes-shrunk slopes across five window lengths**
  (§6.2), which gives +1.373 %/week — 2.5× the previous value, but arrived at without choosing a
  window or a shrink by hand;
* ψ0 comes, as before, from the ratio of two levels estimated the same way, which shrinks the
  outlying 0.627 week to **0.5614** — 10.5 % below it;
* the deaths fan is widened 8–12 % at every horizon (§10.3), because the ψ level now rests on a
  week that is the most extreme in the series.

Note also what did **not** change: the `W_LAB = 0` decision and the refusal to let the tail
diagnostic carry trend weight both held up. The 19–20 November positivity collapse that the
2026-11-24 run read as a yield signal has been followed by positivity of 10.7–20.3 %.

### 10.2 Every fully scorable run

52 `new` rows issued on the current 19-quantile schema are fully observable at this anchor (the
2026-12-01 rows are not, and are scored separately above).

| run | n | mean percentile | mean log error |
|---|---|---|---|
| 2026-09-29 | 8 | 81.1 | +0.356 |
| 2026-10-06 | 8 | 62.5 | +0.127 |
| 2026-10-13 | 8 | 66.4 | +0.151 |
| 2026-10-20 | 8 | 50.3 | −0.016 |
| 2026-10-27 | 8 | 22.4 | −0.174 |
| 2026-11-03 | 8 | 22.0 | −0.170 |
| 2026-11-10 | 6 | 50.8 | +0.010 |
| 2026-11-17 | 4 | 49.0 | +0.002 |
| 2026-11-24 | 2 | 55.6 | +0.021 |

The method family was systematically too low through late September, crossed centre on 10-20,
overshot on 10-27 and 11-03 as the curve appeared to roll over, and has been centred for four
runs. Pooled bias over the 52 rows is **−0.016 for cases and −0.005 for deaths**. **The case
centre is in the right place and this run does not re-cut it.**

### 10.3 The width

Realised error profile, runs from 2026-10-06 on (unchanged from the 2026-12-01 run, because no
further rows became fully observable this week):

| metric | hz | n | bias | sd | rmse |
|---|---|---|---|---|---|
| cases | +1 | 8 | +0.011 | 0.088 | 0.088 |
| cases | +2 | 7 | −0.011 | 0.122 | 0.123 |
| cases | +3 | 6 | −0.024 | 0.143 | 0.146 |
| cases | +4 | 5 | −0.054 | 0.129 | 0.140 |
| deaths | +1 | 8 | −0.001 | 0.121 | 0.121 |
| deaths | +2 | 7 | +0.003 | 0.157 | 0.157 |
| deaths | +3 | 6 | +0.007 | 0.182 | 0.182 |
| deaths | +4 | 5 | −0.038 | 0.147 | 0.151 |

Pooled band coverage over those 52 rows is unchanged: nominal 30 % covered 57.7 %, 50 % covered
76.9 %, 80 % covered 98.1 %, 90 % covered 100 %. **These rows were all issued before the
2026-12-01 narrowing**, so they measure the *old* fan, not the current one; the narrowing has not
yet been tested by a single scorable row. This run therefore **does not narrow further**. It
makes two targeted changes:

| metric | hz | realised sd | 2026-12-01 target | **this run's target** | **achieved (ordinary)** | achieved (total) |
|---|---|---|---|---|---|---|
| cases | +1 | 0.088 | 0.102 | **0.108** | 0.1026 | 0.1153 |
| cases | +2 | 0.122 | 0.125 | **0.125** | 0.1217 | 0.1349 |
| cases | +3 | 0.143 | 0.145 | **0.145** | 0.1448 | 0.1562 |
| cases | +4 | 0.129 | 0.168 | **0.172** | 0.1744 | 0.1836 |
| deaths | +1 | 0.121 | 0.122 | **0.135** | 0.1348 | 0.1667 |
| deaths | +2 | 0.157 | 0.148 | **0.160** | 0.1533 | 0.1870 |
| deaths | +3 | 0.182 | 0.168 | **0.182** | 0.1759 | 0.2046 |
| deaths | +4 | 0.147 | 0.190 | **0.205** | 0.2057 | 0.2296 |

* **cases +1: 0.102 → 0.108**, purely because the window is 8 days rather than 7;
* **deaths: +8 to +12 % at every horizon**, because the ψ level that anchors the death path now
  rests on the single most extreme weekly ψ in the series, and because the one new observation
  landed at the 91st percentile. The deaths targets now sit at or just above the realised deaths
  sd at +1…+3 and well above it at +4 (where n = 5 and the realised cell sits implausibly below
  +3). `PSI_WALK` rises 0.070 → **0.090** and `PSI_SPREAD` 0.018 → **0.020** to hit them.

The script asserts achieved-vs-target within **0.014** at all eight cells; the largest miss is
0.0067. The targets are for the **ordinary branch** (no backlog, no harmonisation) because the
realised sample contains neither event; the discrete branches then sit on top, which is why the
published total sd exceeds the target.

### 10.4 What changed as a result

1. **`G_PSI` is now a rule, not a guess**: the empirical-Bayes shrink of the measured slope,
   averaged over five window lengths. +0.551 → **+1.373 %/week** (§6.2).
2. **`G_CASES` −0.497 → −0.350 %/week**, entirely because the three trend reads softened (the
   three-week case aggregate went from −4.31 % to −2.12 %); the weights are unchanged.
3. **The `+1` window is scaled by its own day-of-week exposure (8.0414/7 = 1.1488 weeks)**
   rather than by a 7-day increment, and `TGT_SD_CASES[0]` is lifted accordingly.
4. **A New Year width term (`SD_NEWYEAR = 0.030`) is added to `+4` only**, after checking that
   the two national holidays inside the series produced no dip (§3.1). No median shift.
5. **The deaths fan is widened 8–12 % at every horizon** and the case fan is left as the
   2026-12-01 run set it, except for the 8-day adjustment at +1 (§10.3).
6. **`P_HARM` 0.05 → 0.045, `P_BACKLOG` 0.035 → 0.034** on a seventh / twenty-ninth clean week.
7. **`DETREND_MUL` is clamped to [0, 1]**, which does nothing at the published settings but
   stops the ratio `G_CASES / G_WK_C` exploding in the sensitivity runs where the six-week case
   slope is near zero.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **200 000 Monte-Carlo paths**, each drawing a full daily
intensity over days 1–29, summing it over the four windows (8/7/7/7 days), converting to deaths
through the same day-by-day lag kernel and accumulating. `cumulative = anchor + Σ new` holds on
**every path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not imposed afterwards.

**Dependence structure**

* a **persistent per-path rate offset** (`SD_OFFSET = 0.026`) entering the log-rate as
  `ε₀ · t/7` — the component that compounds across all four horizons and makes them strongly
  positively correlated;
* an **undamped random walk** on the log level, one fresh step per window (`SD_RW = 0.047`) —
  correlation decaying with horizon distance;
* a **regime shift** drawn once per path and switched on from day 9 (the day after the 8-day
  bridging window ends), entering as `g_regime · (t − 8)/7` — a common factor across +2…+4 only,
  and a source of fanning at +3/+4;
* a **per-window publication shock** (`SD_REPORT = 0.045`), plus **`SD_NEWYEAR = 0.030` on +4
  only**, and **gamma-Poisson reporting noise** (`NB_CASES = 245`, `NB_DEATHS = 293`) —
  independent across windows;
* **ψ shocks**: one persistent per path (`PSI_SPREAD = 0.020`) plus a fresh step per window
  (`PSI_WALK = 0.090`), so deaths inherit all of the case-path dependence and add their own;
* the **backlog** event, drawn independently per window so it can recur, and the
  **harmonisation** event, drawn once per path and landing in exactly one window — the latter
  creates mild negative dependence between the `new deaths` rows and positive, absorbing
  dependence between the `cumulative deaths` rows.

**Where the magnitudes come from**

| term | value | scaled against |
|---|---|---|
| `NB_CASES` 245 | weekly CV 7.9 % at μ=457 | the quasi-Poisson dispersion of the daily GLM is 2.99, implying a weekly CV of √(2.99/457) = 8.1 %; the week-on-week log change of the weekly case totals has sd 0.098 over the last ten changes, i.e. 0.069 per week if the rate were constant |
| `NB_DEATHS` 293 | weekly CV 8.6 % at μ=257 | the deaths week-on-week log change has sd 0.102, i.e. 0.072 per week — deaths are lumpier than cases relative to their mean, which is why they get their own value |
| `SD_REPORT` 0.045 | one per window | the publication calendar in §3.1 |
| `SD_NEWYEAR` 0.030 | +4 only | the general holiday-reporting finding in §1.2, applied as width because the in-series holiday evidence contradicts a shift |
| `SD_OFFSET` 0.026, `SD_RW` 0.047 | — | chosen jointly so that the simulated ordinary-branch sd lands on the §10.3 targets at +1 and +4; the offset dominates at +3/+4, the walk at +1/+2 |
| `P_CONTROL` / `P_EXPANSION` / `G_REGIME` | 0.27 / 0.27 / 0.028 | symmetric because the evidence pulls both ways (§7); ±2.8 %/week sustained for three weeks is a swing this series has made more than once |
| `PSI_SPREAD` / `PSI_WALK` | 0.020 / 0.090 | the weekly log-sd of the death/case ratio over 12 weeks is **0.114**; `PSI_WALK` sits below it, as it should once the level and drift are modelled, and is also what the deaths width targets demand |
| `P_BACKLOG`, `BACKLOG_MED`, `BACKLOG_LSD`, `BACKLOG_DFRAC` | 0.034/wk, 130, 0.65, 0.60 | one event in 29 weeks; the branch's 95th percentile, 378 cases, sits **at** the 2026-07-22 precedent of +369, and that event carried 236/369 = 0.64 deaths per case |
| `P_HARM`, `HARM_MED`, `HARM_LSD` | 0.045 over 29 d, 300, 0.50 | §1.3 |

### 11.1 Why the regime mixture is symmetric

**Down:** the three-week case aggregate is still falling (−2.1 %); Ituri's bed occupancy is
29–34 %; North Kivu's hospitalised census fell 718 → 613 across the week; Ituri's safe-burial
completion reached 86 % on 4 December; Haut-Uélé's vaccine stock-out was resolved within a day.
**Up:** CDC's assessment judges Scenario C most likely with *no* indicator matching rapid
control; the contact-tracing denominator collapsed 28 % in four days; Tshopo sampled 2 of 19
validated suspects on one day and took no post-mortem swabs; Bas-Uélé acted on neither its death
alert nor its swab; North Kivu's IPC scorecards fell 56 → 49 → 42; frontline bonuses are two
months late and a transit-centre strike disrupted reporting; two physicians were arrested amid
community resistance in Tshopo; the anchor day was the largest daily confirmation count in 18
days on the highest positivity of the fortnight.
Neither side is strong enough to tilt the median, so `P_CONTROL = P_EXPANSION = 0.27` and the
mixture **widens without moving the median**.

### 11.2 How the width changes across horizons, and why

* **+1 is the tightest** (ratio 1.43 for cases) even though it is an 8-day window, because only
  one window of rate error has accumulated, the regime mixture has not activated, and three of
  the eight days have already elapsed. It is nevertheless wider than the 2026-12-01 run's 7-day
  +1 would have been on the same parameters — that is what the 0.102 → 0.108 target change buys.
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen faster**, because the persistent offset and the regime shift both compound
  linearly in the exponent; **+4 widens a little more still** because of `SD_NEWYEAR`.
* **The right tail is fatter than the left** at every horizon (+4 cases: median − lo90 = 115,
  hi90 − median = 161). That is lognormal geometry plus the backlog term, not an extra
  assumption.
* **Deaths are proportionally wider than cases at every horizon** (+4 ratio 2.05 against 1.81)
  because ψ carries its own two shock terms, because the realised deaths error has been 14–38 %
  larger than the case error at the same horizon, because the ψ level rests on an extreme week,
  *and* because the death rows carry the harmonisation branch.
* **Cumulative bands are much tighter in relative terms** (cases at +4: −2.0 % / +2.5 %) because
  12 758 of the total is already known. Cumulative quantiles are *not* sums of the `new`
  quantiles: they are marginal quantiles of the accumulated paths. Only at `+1` does the identity
  hold at every quantile, and the script imposes it exactly.

---

## 12. Sensitivity of the published medians to every judgement call

Effect on the **+4 cumulative median** (120 000 paths for every row including the baseline, so
differences below about **±10 are simulation noise**; the baseline row at 120 000 paths is
14 663 / 7 441 against the published 200 000-path values 14 664 / 7 441). Re-run the script with
the stated override to reproduce each line.

| change | `G_CASES` %/wk | `G_PSI` %/wk | +4 cum cases | +4 cum deaths |
|---|---|---|---|---|
| **published run (200 000 paths)** | **−0.350** | **+1.373** | **14 664** | **7 441** |
| baseline at 120 000 paths | −0.350 | +1.373 | 14 663 | 7 441 |
| `W_GLM=0 W_WK=0 W_3WK=0` — pure persistence | 0.000 | +1.373 | +20 (+0.14 %) | −1 |
| `W_GLM=0 W_WK=0` — drop both series-slope estimators | −0.086 | +1.373 | +15 (+0.10 %) | −1 |
| `W_GLM=0.42 W_WK=0.24 W_3WK=0.36` — triple the trend weights | −1.049 | +1.373 | **−41 (−0.28 %)** | +3 |
| `W_LAB=0.06` — reinstate the dropped testing read at the 2026-11-24 weight | +0.130 | +1.373 | **+28 (+0.19 %)** | −2 |
| `PHI=0.999` — no trend damping | −0.350 | +1.373 | −3 | +5 |
| `PHI=0.70` — harder damping | −0.350 | +1.373 | +2 | −4 |
| `LEVEL_NWK=4` — four-week level window | −0.252 | +1.373 | +5 | +5 |
| `LEVEL_NWK=8` — eight-week level window | −0.354 | +1.373 | +4 | −3 |
| `LEVEL_HALFLIFE=1.0` — shorter level memory | −0.350 | +1.373 | −8 | **+17 (+0.23 %)** |
| `LEVEL_HALFLIFE=3.0` — longer level memory | −0.350 | +1.373 | +6 | **−13 (−0.17 %)** |
| **`PSI_SHRINK_MUL=0`** — no ψ drift at all | −0.350 | +0.000 | 0 | **−26 (−0.35 %)** |
| **`PSI_SHRINK_MUL=1.5`** — ψ drift 1.5× | −0.350 | +2.059 | 0 | **+13 (+0.17 %)** |
| `PSI_WINDOWS=10` — the single window the 2026-12-01 run used | −0.350 | +1.721 | 0 | +7 |
| `PSI_WINDOWS=14` — the longest single window | −0.350 | +1.106 | 0 | −5 |
| `PREANCHOR_RAW_W=0.0` — kernel fed the smoothed level only | −0.350 | +1.373 | 0 | −3 |
| `PREANCHOR_RAW_W=1.0` — kernel fed the raw reported days only | −0.350 | +1.373 | 0 | +3 |
| `P_HARM=0.0` — no harmonisation branch | −0.350 | +1.373 | 0 | −6 |
| `P_BACKLOG=0.0` — no backlog branch | −0.350 | +1.373 | −16 (−0.11 %) | −10 |
| `SD_NEWYEAR=0.0` — no New Year widening | −0.350 | +1.373 | −1 | 0 |
| `SD_NEWYEAR=0.06` — double the New Year widening | −0.350 | +1.373 | 0 | 0 |
| `G_REGIME=0.0` — no regime mixture | −0.350 | +1.373 | −1 | 0 |

**The central path is robust.** No single judgement call moves the +4 cumulative case median by
as much as **0.3 %** or the death median by as much as **0.4 %**. The largest movers are, for
cases, the two that are deliberately disciplined — the trend weight (−0.28 %) and the dropped
testing read (+0.19 %), which this run would push in *opposite* directions — and, for deaths,
the ψ drift itself (−0.35 % if it is removed entirely) and the level memory (±0.2 %). The New
Year term and the regime mixture move the median by nothing at all, as intended: they are width,
not level.

`LEVEL_NWK=4` is the one override that fails a self-check, and the failure is informative: with
a four-week window the fitted case slope is +0.03 %/wk, so the ratio `G_CASES / G_WK_C` is
meaningless and the script's clamp to [0, 1] takes over. At the published `LEVEL_NWK = 6` the
clamp is inactive.

Width parameters are listed separately in section P of the script: `G_REGIME` → 0 removes the
regime mixture, `P_HARM` → 0 the harmonisation branch, `P_BACKLOG` → 0 the backlog branch,
`SD_NEWYEAR` → 0 the New Year widening, and `SD_OFFSET`, `SD_RW`, `SD_REPORT`, `PSI_SPREAD`,
`PSI_WALK` scale the fan and are pinned by the achieved-vs-target table in §10.3.

---

## 13. Where the data were too thin for a defensible forecast

* **The sign of the case trend.** This remains the central irreducible uncertainty. Four-, five-
  and twelve-week slopes are positive; six-, eight-, ten- and fourteen-week slopes negative; the
  28-day GLM is positive and the 42- and 56-day negative. CDC CFA's assessment places the
  growth-rate indicator under its "not clearly declining from week to week" level and says
  reported cases "may have stabilized … but this is uncertain". The forecast resolves this by
  weighting persistence at 0.66 and letting the remaining 0.34 carry a −0.7 to −1.2 %/week
  signal, damped. A reader who believes the plateau is about to break in either direction will
  find the relevant quantile in the +3/+4 rows rather than in the median.
* **Whether the ψ rise is epidemiology or ascertainment.** ψ has risen from a pooled 0.4754
  (weeks 11–9) to 0.5528 (weeks 2–0), and the forecast projects it onward at +1.37 %/week. The
  repository cannot say *why*. Two readings are both consistent with everything in it: deaths
  are genuinely taking a larger share of confirmations as North Kivu — lethality 55.9 % on
  2026-11-20, against a national 49.6 % — gains share; or *case* ascertainment among the living
  is falling while post-mortem ascertainment holds, which INSP's own positivity splits (deaths
  and re-samples testing positive two to four times as often as new samples from the living)
  would support. The two have the same implication for the *reported* numbers this deliverable
  forecasts, but opposite implications for the true epidemic. Resolving that is the
  under-ascertainment deliverable's job, not this one's.
* **The 0.627 week.** It is the most extreme weekly ψ in the series, it arrives in the week that
  sets 38 % of the level, and only one further week of data will say whether it was a step or a
  spike. The level estimator shrinks it to 0.5614 and §12 bounds the consequences; `L0_DEATHS`
  is 7.0 % below its own trailing week, which is a deliberate refusal to chase it.
* **The testing denominator.** Dropped entirely again (§5.5). The national sample count swings
  from 443 to 631 a day inside one week and mixes new suspects, control re-samples and
  post-mortem samples in proportions that are reported only sporadically and only for some
  provinces. A positivity series restricted to new samples from living suspects would be the
  single most valuable addition to this forecast; it does not exist in the repository, although
  INSP now reports the split narratively for two provinces on some days.
* **The provincial split.** South Kivu was absent from the provincial alert table on every day
  from 1 to 5 December; Sud-Ubangi's and Bas-Uélé's contact indicators were "not available"
  throughout; North Kivu's ambulance data were 63 % complete on 5 December. A bottom-up
  provincial forecast is not defensible on this reporting and is not attempted (§5.7).
* **The contact-tracing collapse.** Contacts under follow-up fell 28 % in four days, 62 % in
  Ituri. Whether that is a denominator clean-up, a cohort of rings ageing out, or a loss of
  tracking is not stated anywhere in the repository, and the three have very different forward
  implications. It enters only through `P_EXPANSION`.
* **The New Year.** The `+4` window spans it. General surveillance experience says such weeks
  dip; the two national holidays inside *this* series show no dip and INSP has published daily
  throughout. The forecast therefore adds width and no shift, which is the honest answer rather
  than the confident one. A separate risk that cannot be forecast at all: if no sitrep is
  published for 2027-01-03, the `+4` row has nothing to be scored against.
* **The harmonisation.** Whether and when the reference series adopts the +314-death Ituri track
  is a reporting decision, not an epidemiological quantity. It is a 4.5 % branch — a guess
  disciplined by seven clean weeks, not a measurement.
* **Anything beyond 28 days.** The external rolling-origin evaluation of this outbreak stopped
  at 21 days and judged 28-day forecasts untestable. The `+4` row here reaches **29** days, one
  day further than any previous run in this series, and is published because the contract asks
  for it, with the widest band of the four.
