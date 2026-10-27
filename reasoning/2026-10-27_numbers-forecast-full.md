# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-10-27 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-10-27T00:00Z — nothing published on 2026-10-27 is used
**Output CSV** `forecasts/numbers/2026-10-27_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical header to `forecasts/numbers/2026-10-20_full.csv`; asserted by the script)
**Model code** `reasoning/code/2026-10-27_numbers_model.py` — deterministic (seed 20261027,
150 000 Monte-Carlo paths), pure standard library, no network. It prints the whole
derivation, scores every prior run, and exits non-zero if any self-check fails:

```
python3 reasoning/code/2026-10-27_numbers_model.py
```

Every value in the CSV is produced by that script; no forecast number is typed in by hand.
Each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Two consecutive runs
reproduce the CSV byte-for-byte (md5 `177c7683ad03be93f5c0c13dcf4b0007`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected
cases are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables.

**Headline — the plateau has tilted up, and deaths moved more than cases.** National weekly
confirmations over the four anchor-aligned (Saturday-ending) weeks to 2026-10-24 ran
**477 → 434 → 477 → 509**; weekly confirmed deaths **213 → 222 → 225 → 280**. The anchor week
is the highest case week since mid-September and the highest death week since 2026-09-12. Two
things qualify it. First, laboratory throughput rose **16 %** in the same week (3 070 → 3 563
samples) while positivity **fell** 15.54 % → 14.29 %, so part of the case rise is a denominator
effect. Second, the death rise is not a one-day artefact: daily confirmed deaths ran 41, 44,
41, 40, 30, 46, 38 across the seven days — a sustained step up from the 25–32 of 15–17 October.
Against that, the response is still losing ground geographically (Nord-Ubangi became the eighth
affected province on 16 October; Mahagi re-ignited on 21 October), the suspected-case isolation
census rose **13.7 %** on the week (911 → 1 036), and WHO's 21-day comparison to 19 October
shows **+10.4 %** cases and **+7.5 %** deaths against the previous 21 days. The central path is
therefore **modestly rising, +2.7 %/week at +1 damped to +1.5 %/week at +4**, replacing last
run's +0.7 %/week. DRC cumulative confirmed cases **9 964 → 12 244** (90 % 11 678–13 105) and
deaths **4 841 → 6 042** (90 % 5 746–6 482) by 2026-11-22.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, weekly table, growth fits, death ratio, isolation census, scoring of every prior run |
| `data/spread-summaries/spread_summary.json` (DRC country-level record, 133 808 chars) | INSP situation reports **N°140–N°163** quoted verbatim: daily **provincial** case splits and the daily **community-vs-CTE** death split (§4, §7), cumulative totals, health-zone/province counts, the WHO AFRO weekly external situation report 23 aggregate (§6); health-zone status records (all 42 recently-reporting DRC entries are `active`) |
| `data/npi-summaries/npi_summary.json` | national daily **samples analysed / positivity** 22 Sep – 24 Oct (§5); alert-pipeline volumes and the North Kivu verification backlog; response activities |
| `data/context-summaries/context_summary.json` | surveillance-quality, health-system, security, funding and community-behaviour context at and just before the anchor (§9) |
| `data/pharma-summaries/pharma_summary.json` | vaccination and therapeutics status to 2026-10-25 (§8) |
| `forecasts/numbers/*_full.csv` (13 files) and `reasoning/2026-10-20_numbers-forecast-full.md` | prior forecasts, scored in §10 |

`data/processed/uganda/*.csv` were read and are **not used**: Uganda's outbreak was declared
over on 2026-08-27 and this deliverable is DRC-only. Other countries — the Kenya cluster, the
Nigeria case — enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted. The previous run is read directly from
`forecasts/numbers/2026-10-20_full.csv` and `reasoning/2026-10-20_numbers-forecast-full.md`,
and is scored in §10.1.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-10-27

| Source | URL | Used for |
|---|---|---|
| "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation …", medRxiv preprint 2026.07.28.26359159 (fetched 2026-10-27) | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | **forecast-method evidence specific to this outbreak**: a recent-increment **baseline** was the most accurate point forecaster for confirmed cases (optimal ensemble weight ≈ 0.8–0.9 on it at every horizon); a **baseline–Bayesian ensemble** beat both components for deaths at every horizon (7-day WIS 24.8 / 20.5 / **17.9**); empirical recalibration lifted 80 % coverage for cases 60.0 % → 80.0 % at 7 d and 41.0 % → 76.9 % at 14 d, and for deaths 33.3 % → 95.6 % at 7 d; **Gompertz had the worst coverage at every horizon and for both outcomes**; the longest horizon evaluated was 21 days and **28-day forecasts were never evaluated**. This motivates (a) a baseline-anchored central path rather than a saturating curve, (b) the separate, ensemble-style treatment of deaths in §7, (c) the empirical recalibration in §10.3, and (d) the extra width at +4 |
| UK HSA, "Outbreaks under monitoring: week 42 (week ending 16 October 2026)", gov.uk (retrieved 2026-10-27; week 43 not published at the cutoff) | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-42-week-ending-16-october-2026 | **independent cross-check** of the reference series: 9 552 confirmed cases / 4 602 confirmed deaths as of 2026-10-18 — reproduces the in-repo series exactly. Week 41 (9 066 / 4 381 at 11 Oct) and week 40 (8 603 / 4 148 at 4 Oct) also reproduce it exactly |
| ECDC communicable-disease-threats items for the DRC BDBV outbreak (retrieved 2026-10-27) | https://www.ecdc.europa.eu/en/epipulse_event/2090 , https://www.ecdc.europa.eu/en/epipulse_event/2091 | qualitative cross-check only: 9 637 cases / 4 646 deaths from data to 19 Oct, and 9 704 / 4 687 published a day later — both reproduce the in-repo series at the dates the data refer to (ECDC labels items by publication date, a day after the data date); characterised as steady rather than clearly accelerating |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22) | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only: a branching-process model calibrated to deaths as of 24 May gave a 65 % chance of >20 000 cases within 3 months at 20 % isolation, falling to ≈5 % chance of ≥10 000 cases at 70 % isolation. Calibrated five months before the anchor; used **only** to place the isolation-coverage lever qualitatively, not to set any number |
| Research Square preprint, SEIDR model of the 2026 BDBV outbreak | https://www.researchsquare.com/article/rs-10980908/v1 | high-level parameter context: R₀ ≈ 1.83 (95 % CI 1.81–1.84) as of 2026-07-31 — i.e. still above 1, consistent with a non-declining central path |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → the trend damping `PHI` and the horizon-growing shock terms |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §10.3 (`CAL`) |

**No web source supplied a current-outbreak count that is used as data.** Where the UK HSA and
ECDC pages can be compared with the reference series they agree exactly (9 552 / 4 602 at
2026-10-18; 9 637 / 4 646 at 2026-10-19; 9 704 / 4 687 at 2026-10-20). **No disagreement with
the reference series was found this run.** Nothing was taken from any source about laboratory
methods, specimen handling, diagnostics, clinical treatment or any other operational protocol;
where a source mixes such material with public-health context, only the high-level
population-level finding was used.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-10-24** (a **Saturday**):

| | value |
|---|---|
| `anchor_date` | **2026-10-24** |
| `national_cumulative_confirmed_cases` | **9 964** |
| `national_cumulative_confirmed_deaths` | **4 841** |
| implied cumulative reported CFR | **48.5849 %** |

Both are asserted against the supplied runtime frame in section A of the script, which also
asserts that 2026-10-24 is the last date for **both** columns (no trailing one-sided gap). The
series now runs to within three days of `forecast_date`.

**Two days are blank in the processed CSV** (2026-10-07, 2026-10-08). They lie strictly inside
a weekly aggregate, where the weekly figure is exact because it is a difference of cumulative
values, so **no reconstruction is needed for any weekly quantity**. For the daily Poisson GLM
they are filled from INSP N°146/N°147 as quoted in `spread_summary.json` (cumulative 8 787 /
4 242 and 8 845 / 4 275); the script asserts that the fill closes exactly on the series
(8 728 + 59 = 8 787; 8 787 + 58 = 8 845; 8 845 + 69 = 8 914 = the series value at 2026-10-09).

**2026-10-03 has no sitrep in the repository.** Its increment (+102 cases / +34 deaths) is a
*residual* from the series, not a published daily count. It is kept in every weekly aggregate
(exact) and excluded from the daily GLM. Its laboratory throughput is likewise missing and is
imputed at that week's own mean of the six observed days (marked `*` in the §3 table).

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-10-24 (Saturday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-10-27: **2026-11-01, 11-08, 11-15, 11-22** |
| `days_from_anchor` | **8, 15, 22, 29** |
| `new` at `+1` | reported increase 2026-10-25 → 2026-11-01 inclusive — an **8-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

**How the 8-day bridging interval is handled.** The whole model is built on a *daily* intensity
λ(d), d = 1…29 counted from `anchor_date`, and each `new` value is the sum of λ over that
window's own day span: days 1–8 at +1, 9–15 at +2, 16–22 at +3, 23–29 at +4. Nothing in the
model multiplies a weekly number by 8/7. The consequence is visible in the output: the `+1`
median of **600** new cases is a weekly-equivalent level of 600 × 7/8 = **525**, which is the
quantity that should be compared with the anchor week's 509, and **75.0 cases/day** against the
anchor week's 72.7/day. The same applies to deaths: the `+1` median of 311 is **38.9/day**
against the anchor week's 40.0/day.

---

## 3. The series the forecast starts from

Anchor-aligned (Saturday-ending) weeks, straight from the reference series. Laboratory
throughput from `npi_summary.json`; isolation census from the reference series' own
`national_suspected_cases_in_isolation` column.

| week ending | cases | Δ% | deaths | Δ% | samples | positivity | isolation (mean) |
|---|---|---|---|---|---|---|---|
| 2026-08-22 | 569 | | 317 | | – | – | 778 |
| 2026-08-29 | 527 | −7.4 | 269 | −15.1 | – | – | 794 |
| 2026-09-05 | 563 | +6.8 | 264 | −1.9 | – | – | 813 |
| 2026-09-12 | 596 | +5.9 | 300 | +13.6 | – | – | 843 |
| 2026-09-19 | 472 | −20.8 | 224 | −25.3 | – | – | 915 |
| 2026-09-26 | 395 | −16.3 | 202 | −9.8 | 2 972* | 13.29 % | 841 |
| 2026-10-03 | 477 | +20.8 | 213 | +5.4 | 2 598* | 18.36 % | 830 |
| 2026-10-10 | 434 | −9.0 | 222 | +4.2 | 2 824 | 15.37 % | 953 |
| 2026-10-17 | 477 | +9.9 | 225 | +1.4 | 3 070 | 15.54 % | 911 |
| **2026-10-24** | **509** | **+6.7** | **280** | **+24.4** | **3 563** | **14.29 %** | **1 036** |

`*` one day of the week imputed at the week's own mean (2026-10-03, no sitrep).

### Reporting-artifact checks (all printed by the script)

* **No backlog dump in the window.** The largest single-day case increment since 2026-09-01 is
  **+102 on 2026-10-03** — and that is the no-sitrep *residual*, i.e. an accounting artefact of
  a missing publication day, not a reported daily count. The only true dump in this outbreak
  remains 2026-07-22 (+369 cases / +236 deaths in one day). Nothing of that scale has occurred
  since, so the anchor week is not inflated by catch-up.
* **The anchor week's rise is not a single day.** Daily confirmations ran 97, 85, 67, 61, 51,
  60, 88 (sum 509); daily confirmed deaths 41, 44, 41, 40, 30, 46, 38 (sum 280). Removing each
  series' own largest day still leaves 412 cases and 234 deaths over six days, i.e. **481 cases
  and 273 deaths on a seven-day basis** — for deaths, still above either preceding week.
* **The two blank days are closed, not interpolated** (see §1.3).
* **Testing is not collapsing or exploding.** INSP's published count of positive samples equals
  the day's new confirmed cases on every day where both appear, so weekly cases are
  *mechanically* throughput × positivity. That identity is exploited in §5 and checked
  numerically there (the two components' growth rates sum to the 4-week case OLS slope to five
  decimals).
* **Right-truncation** is not an issue for the target: the target is the cumulative value *as
  reported on* each horizon date, and INSP publishes a cumulative total every day.

---

## 4. Provincial composition (bottom-up growth, `G_BU`)

INSP daily provincial splits for 23 of the 24 days 2026-10-01 → 2026-10-24, rescaled so each
week closes exactly on the reference series (the raw table gives 519 for the anchor week
against the series' 509; the +10 is absorbed by the rescaling, and the script prints it).

| week ending | Ituri | North Kivu | Haut-Uélé | other | total |
|---|---|---|---|---|---|
| 2026-10-10 | 212.0 | 187.0 | 22.0 | 13.0 | 434 |
| 2026-10-17 | 279.4 | 152.7 | 28.9 | 16.0 | 477 |
| 2026-10-24 | 256.0 | 220.7 | 27.5 | 4.9 | 509 |

Each component gets its own 3-week log-linear slope, damped by `PROV_DAMP = 0.50`; components
averaging fewer than `SMALL_COMPONENT_MIN_WEEKLY = 20` cases a week are pooled into "other" and
given the national rate, so a four-case province cannot drive a national estimate.

| province | raw g/week | damped | projected week +1 |
|---|---|---|---|
| Ituri | +0.0942 | +0.0471 | 268.3 |
| North Kivu | +0.0828 | +0.0414 | 230.0 |
| Haut-Uélé | +0.1109 | +0.0554 | 29.0 |
| other (pooled) | +0.0235 | +0.0118 | 5.0 |
| **total** | | | **532.3** |

**`G_BU` = ln(532.3 / 509) = +0.04475/week (+4.58 %/week).** This is the most bullish of the
four reads; it is given the smallest weight of the three data-driven ones (`W_BU = 0.20`)
because the provincial shares oscillate week to week (North Kivu 43.0 % → 32.0 % → 43.4 % of
new confirmations) rather than trending, so a three-point per-province fit is noisy.

---

## 5. Testing denominator (`G_LAB`)

Because INSP's daily positives *are* the day's new confirmations, weekly cases decompose
exactly into throughput × positivity:

| week ending | samples | cases | positivity |
|---|---|---|---|
| 2026-10-03 | 2 598 | 477 | 18.36 % |
| 2026-10-10 | 2 824 | 434 | 15.37 % |
| 2026-10-17 | 3 070 | 477 | 15.54 % |
| 2026-10-24 | 3 563 | 509 | 14.29 % |

Log-linear over those four weeks: throughput **+0.10309/week (+10.9 %)**, positivity
**−0.07416/week (−7.2 %)**. Their sum is **+0.02893**, identical to the 4-week case OLS slope —
the identity check the script prints.

Neither component can run at that rate for another month. Throughput growth of ~11 %/week is a
capacity-expansion surge: WHO reported on 2026-10-19 (via `npi_summary.json`) that diagnostic
capacity had gone from 2 laboratories at the start to **26 active laboratories** with combined
capacity over 5 000 samples/day, and that the priority was shifting **from expansion to
consolidation**. Actual use (~509 samples/day) is a tenth of stated capacity, so the binding
constraint is alert investigation and specimen collection, not laboratory throughput — and the
alert pipeline is itself under strain (North Kivu carried **626 unverified alerts on
2026-10-23, 972 of them carried over from the previous day**, and 85 uninvestigated validated
suspects). Positivity's fall is partly mechanical: testing more widely lowers the positive
share at constant transmission.

Both are therefore mean-reverted by the **same** factor (`THRU_DAMP = POS_DAMP = 0.50`) so the
decomposition cannot smuggle in a directional prior:

**`G_LAB` = 0.50 × 0.10309 + 0.50 × (−0.07416) = +0.01446/week (+1.46 %/week).**

This is the read that says *most of the anchor week's rise was denominator, not transmission*.

---

## 6. WHO 21-day aggregate (`G_WHO`)

WHO external situation report 23 (data as of 2026-10-19), quoted in `spread_summary.json`:
**1 466** confirmed cases in 29 Sep – 19 Oct against **1 328** in 8 – 28 Sep (**+10.4 %**), and
**692** confirmed deaths against **644** (**+7.5 %**). 50 of the 66 affected health zones
reported at least one confirmed case in the most recent 21 days; incidence **increased in 31**
and decreased in 21.

ln(1466/1328) × 7/21 = **+0.03295/week (+3.35 %)** for cases;
ln(692/644) × 7/21 = **+0.02396/week (+2.43 %)** for deaths.

This is an independent, epidemiologically aggregated read over a longer window than any of the
weekly fits, and it is the least noisy — but it ends five days before the anchor and it does
not adjust for the throughput surge, so it carries `W_WHO = 0.15`.

---

## 7. Deaths

### 7.1 The lag structure is read off the data, not assumed

Confirmed deaths split into **community deaths confirmed by post-mortem swab** — which are
confirmed by the same swab that confirms the *case*, so they are contemporaneous with the case
count by construction — and **deaths of already-confirmed patients inside treatment centres**,
which follow confirmation by roughly a week. Over the last three weeks the community share is

> 459 of 728 = **0.6305** (`S_COMM`)

`CTE_SAME_WINDOW = 0.35` of the remainder is taken to fall in the same 7-day window, giving

> `PSI_LAG_W` = 0.6305 + 0.3695 × 0.35 = **0.7598**

so the case base for deaths in a window is 0.7598 × that window's cases + 0.2402 × the cases of
the window seven days earlier, computed **day by day** (which is what makes the 8-day `+1`
window work without a fudge factor).

### 7.2 ψ′ = deaths per lag-weighted case

| week ending | deaths | lagged case base | ψ′ |
|---|---|---|---|
| 2026-09-05 | 264 | 554.4 | 0.4762 |
| 2026-09-12 | 300 | 588.1 | 0.5101 |
| 2026-09-19 | 224 | 501.8 | 0.4464 |
| 2026-09-26 | 202 | 413.5 | 0.4885 |
| 2026-10-03 | 213 | 457.3 | 0.4658 |
| 2026-10-10 | 222 | 444.3 | 0.4996 |
| 2026-10-17 | 225 | 466.7 | 0.4821 |
| **2026-10-24** | **280** | **501.3** | **0.5585** |

Two estimators, blended 50/50 by `PSI_LEVEL_BLEND_TREND`:

* exponentially weighted mean over 8 weeks, half-life 3 weeks (`PSI_WEEKS`, `PSI_HALFLIFE_W`)
  → **0.5008** (pure mean reversion; treats the anchor week as a high draw);
* linear level+trend fit over the last 6 weeks, evaluated at the anchor week
  → **0.5313**, with a fitted trend of **+0.01644/week** (treats the rise as real).

> **`PSI0` = 0.50 × 0.5008 + 0.50 × 0.5313 = 0.5160**

The anchor week's own 0.5585 sits 1.3 standard deviations above the 8-week mean (sd ≈ 0.034),
so it is a high draw rather than a proven level shift — but it is the third consecutive week
above the 8-week mean and the daily step-up is sustained across all seven days, so the
level+trend estimator is given equal weight rather than being discarded.

**Forward drift.** `PSI_TREND_DAMP = 0.30` × +0.01644 = **+0.00493/week** (cap `PSI_TREND_CAP`
= 0.015). The provincial-mix term is computed separately: national ψ′ is a case-share-weighted
mix of provincial ratios (North Kivu 56.1 % on 2026-10-24 against Ituri ≈46.0 %, from INSP via
the repository summaries), and over the last three weeks that mix proxy ran
0.5038 → 0.4926 → 0.5035, i.e. a raw drift of **−0.00015/week**, damped to −0.00007. The mix
is oscillating, not drifting, so it contributes essentially nothing this run.

> **total ψ′ drift = +0.00486/week**, with total movement capped at `PSI_TOTAL_DRIFT_CAP` = 0.030
> and ψ′ itself clamped to [`PSI_FLOOR`, `PSI_CEIL`] = [0.38, 0.64] on every path.

---

## 8. Which intervention effects the evidence supports inside the window

Assessed, not assumed either way:

* **Vaccination: no measurable effect on national reported counts in 29 days.** Ervebo use in
  DRC is compassionate and front-line-worker targeted. At the anchor, cumulative vaccinated:
  **Ituri 1 613**, **Bas-Uélé 1 660 of 13 202 targeted (12.6 %)**, **North Kivu 600 of a zonal
  target of 7 105 (8.4 %)** — under 4 000 people in total, against a provincial North Kivu
  target alone of 36 070. Supply is intermittent: North Kivu exhausted its 600 doses in two days
  and stood at **zero doses in stock on 2026-10-20** with the cold-chain transport devices still
  unconfirmed; Ituri's programme was **suspended 19 October** pending research-committee
  validation and **resumed by 24 October**; Haut-Uélé's remains **at a standstill**; Bas-Uélé's
  ultra-cold-chain units are still not operational and funds are short. Cross-protection of a
  Zaire-vectored vaccine against the Bundibugyo strain is **being studied, not established**.
  → `PHARMA_EFFECT_PER_WEEK = 0.0`.
* **Therapeutics: no measurable effect on national reported counts in 29 days.** PARTNERS had
  **520 participants enrolled across five treatment centres** as of 2026-10-19; EBO-PEP,
  ORACLE-BDBV and TUMAINI are at protocol/launch stage (TUMAINI launched 2026-10-23). Trial-scale
  enrolment cannot move a national confirmed-death count of ~280/week inside the window; any
  effect it does have is inside the ψ′ uncertainty, not a separate term.
* **Non-pharmaceutical response: a live downside, carried by the control regime, not the
  central path.** Capacity is genuinely being added — new or in-progress treatment/transit
  centres at Bulongo (community resistance **lifted 22 October**), Bolebole, Bafwambaya, Buta,
  Kongakonga, Meteo, Bafwasende; free-of-charge care continuing and medicines deployed in Bunia,
  Rwampara, Komanda, Nyankunde. But it is being added into a system that on the same days
  reports a **community-engagement workers' strike in Bunia** (Ituri reporting completeness 46.4 %),
  a **transit centre suspended at Bole Bole after an incident**, a **confirmed case escaping
  isolation in Nord-Ubangi** where the province has neither a treatment centre nor an isolation
  facility, **hidden patients** found by village committees in Wamba, and persistent subsidy
  deficits in Haut-Uélé's seven most affected health zones. The evidence does **not** support
  imposing a turning point inside the window; it supports keeping one in the distribution.
  → `P_CONTROL = 0.26` at `G_CONTROL = −0.095`/week from +2.

---

## 9. Central path — the arithmetic

### 9.1 Growth blend

| read | value | %/week | weight |
|---|---|---|---|
| `G_TOP` — weekly OLS (4/5/6/7/8-week windows, inverse-variance weighted: **+0.01323**) averaged with daily Poisson GLM (28/42-day, DOW effects, dispersion 2.7–2.8: **+0.03380**) | **+0.02352** | +2.38 | 0.40 |
| `G_BU` — provincial bottom-up (§4) | +0.04475 | +4.58 | 0.20 |
| `G_LAB` — throughput × positivity, both mean-reverted (§5) | +0.01446 | +1.46 | 0.25 |
| `G_WHO` — WHO 21-day aggregate (§6) | +0.03295 | +3.35 | 0.15 |
| pharmaceutical effect (§8) | 0.00000 | 0.00 | — |

> **`G_CEN` = 0.40 × 0.02352 + 0.20 × 0.04475 + 0.25 × 0.01446 + 0.15 × 0.03295 = +0.02692/week
> (+2.73 %/week)**

The weights are a judgement call. The rationale: `G_TOP` is the series' own signal and gets the
plurality; `G_LAB` is the one read that explicitly discounts the throughput surge and gets the
next largest share because that surge is the single biggest artefact risk this run; `G_WHO` is
the least noisy but five days stale; `G_BU` is the noisiest and gets least. Note that the five
OLS windows disagree sharply (+2.93 %, +5.20 %, +2.45 %, −1.27 %, −2.22 %/week for 4, 5, 6, 7
and 8 weeks) — the September decline is still inside the longer windows. Inverse-variance
weighting resolves this to +1.33 %/week, i.e. the series alone is close to flat; it is the
GLM, the provincial read and WHO's aggregate that tilt the blend upward.

### 9.2 Level

`LEVEL_BLEND_PREV = 0.25`: a quarter of the level is taken from the previous week carried
forward at `G_CEN`, because the anchor week arrived with a 16 % throughput jump.

> **L0 = 0.75 × 509 + 0.25 × (477 × e^0.02692) = 381.75 + 122.50 = 504.3 cases/week**

### 9.3 Daily intensity and the four windows

The damped trend is applied continuously: the instantaneous weekly growth rate at day *d* is
`G_CEN × PHI^(d/7)` with `PHI = 0.85`, so the cumulative log-growth from the anchor to day *d*
is `G_CEN × (PHI^(d/7) − 1) / ln PHI`. The level constant A₀ is fixed by requiring the
back-cast over days −6…0 to reproduce L0 (A₀ = 72.88 cases/day). The instantaneous rate decays
from **+2.45 %/week** across the `+1` window to **+1.48 %/week** across the `+4` window.

| | days | λ at window end | central case total | weekly-equivalent |
|---|---|---|---|---|
| +1 | 1–8 | 74.94/day | **592.5** | 518.4 |
| +2 | 9–15 | 76.51/day | **531.0** | 531.0 |
| +3 | 16–22 | 77.86/day | **541.1** | 541.1 |
| +4 | 23–29 | 79.03/day | **549.8** | 549.8 |

### 9.4 Central deaths

Day by day, μ(d) = ψ′(d) × [0.7598 λ(d) + 0.2402 λ(d−7)], with λ(d−7) taken from the observed
weekly means where d−7 ≤ 0:

| | case total | lagged base | ψ′ | central deaths |
|---|---|---|---|---|
| +1 | 592.5 | 590.0 | 0.5195 | **306.5** |
| +2 | 531.0 | 528.2 | 0.5244 | **277.0** |
| +3 | 541.1 | 538.7 | 0.5292 | **285.1** |
| +4 | 549.8 | 547.7 | 0.5341 | **292.5** |

### 9.5 Why the published medians sit ~1–3 % above the central path

The published medians are 600 / 540 / 553 / 564 for cases and 311 / 282 / 292 / 301 for deaths,
against the central 592.5 / 531.0 / 541.1 / 549.8 and 306.5 / 277.0 / 285.1 / 292.5. The gap is
the **backlog mixture**: with probability `P_BACKLOG × span/7` a window gains
`BACKLOG_MEDIAN = 115 × exp(N(0, 0.55²))` extra cases and 0.60 of that in deaths. At +1 that is
an 11.4 % chance of an addition of roughly 1.6 predictive standard deviations, which lifts the
*median* of the mixture by ≈0.13 sd ≈ +8 cases — exactly the observed offset. Every other
stochastic term is symmetric in logs and therefore median-preserving. (Negative-binomial noise
pulls the median marginally the other way.)

---

## 10. Scoring the prior runs, and what changed because of it

### 10.1 The 2026-10-20 run against what has since been reported

The 2026-10-20 run was anchored at 2026-10-18 (9 552 / 4 602) and its `+1` horizon is
**2026-10-25**, which the series does not yet reach. Six of its seven days *are* observable
(2026-10-19 … 2026-10-24), so the script scores the observed 6-day increment against **6/7 of
each published quantile**:

| metric | observed, 6 days | prior run's pro-rata median | percentile of the observation |
|---|---|---|---|
| cases | **412** | 423.4 | **45.6** |
| deaths | **239** | 202.3 | **76.7** |

**Read: the case path was essentially right, the death path was too low.** The prior run's
case median implied **70.6 cases/day** and the series delivered **68.7/day** over those six
days — a 2.7 % overshoot, landing just below the median at the 46th percentile. Its death
median implied **33.7 deaths/day** against an observed **39.8/day** — an 18 % undershoot,
putting the observation between the 50 % and 60 % upper bounds, at roughly the 77th
percentile.

The run before it (2026-10-13, anchor 2026-10-10, `+1` = 2026-10-18, an 8-day window) is fully
scorable and was low on **both**:

| row | median | observed | percentile |
|---|---|---|---|
| cases, new, +1 | 490 | **574** | 72.5 |
| cases, cumulative, +1 | 9 468 | **9 552** | 72.5 |
| deaths, new, +1 | 239 | **266** | 67.8 |
| deaths, cumulative, +1 | 4 575 | **4 602** | 67.8 |

### 10.2 Coverage across the current method family

Restricting to the four runs issued with the current 19-quantile schema (2026-09-29 onward),
24 rows are now scorable:

| band | covered / n | empirical |
|---|---|---|
| 10 % | 1 / 24 | 4.2 % |
| 20 % | 2 / 24 | 8.3 % |
| 30 % | 8 / 24 | 33.3 % |
| 40 % | 10 / 24 | 41.7 % |
| 50 % | 14 / 24 | 58.3 % |
| 60 % | 19 / 24 | 79.2 % |
| 70 % | 24 / 24 | 100.0 % |
| 80 % | 24 / 24 | 100.0 % |
| 90 % | 24 / 24 | 100.0 % |

Median percentile of the observation: **79.2 for cases, 73.6 for deaths** (50 would be
perfectly centred). That is an unambiguous diagnosis: the recent runs' **widths have been
adequate to generous** (70–90 % bands never missed), but their **centres have been too low**.

### 10.3 What changed as a result

1. **The central path is raised, by re-estimation rather than by a fudge.** Last run's `G_CEN`
   was **+0.7 %/week**; this run's is **+2.7 %/week**. Three of the four component reads moved
   up because the data moved up (`G_TOP` +2.38 %, `G_BU` +4.58 %, `G_WHO` +3.35 %). I did
   **not** add a bias-correction term: a large part of the historical under-centring is a
   *level* error that re-anchoring removes automatically each week, and fitting a shift to 24
   strongly correlated rows would be over-fitting. What the diagnosis did change is the
   *disposition* to damp the latest week — `LEVEL_BLEND_PREV` is 0.25 here, i.e. three quarters
   of the level is the observed anchor week, and the regime mixture is tilted very slightly
   toward expansion (`P_EXPANSION` 0.28 vs `P_CONTROL` 0.26).
2. **ψ′ is raised and given a trend.** Last run worked from a ψ′ near 0.47–0.48; this run uses
   **0.5160** with a **+0.0049/week** drift, because the level+trend estimator is given equal
   weight with the mean-reverting one. That is the direct response to deaths landing at the 68th
   and 77th percentiles in the two most recent scorable comparisons.
3. **The intervals are narrowed, not widened.** The empirical 50 % coverage of 58.3 % implies a
   width factor of 0.830 and the 90 % coverage of 100 % implies 0.712; averaged, 0.771. Because
   24 rows from 4 runs are strongly correlated (worth perhaps six independent observations — the
   probability of six independent 90 % intervals all covering is 0.53, so 24/24 is weak
   evidence), only `CAL_APPLY = 0.30` of the correction is applied and the result is clamped to
   [0.90, 1.35]:
   > **CAL = 1 + 0.30 × (0.771 − 1) = 0.9313**

   `CAL` rescales each quantile's distance from the median, so it cannot disturb ordering or
   move the median.
4. **The uncertainty structure was rebuilt.** The previous generation applied a horizon-weighted
   multiplier to an already-accumulating random walk, which compounded the rate error twice and
   produced implausible tails (an earlier draft of this run gave a `+4` 90 % interval of
   63–1 766 new cases). The shocks are now: a persistent per-path rate offset, an undamped
   random walk gaining one step per window, a regime shift from +2, a per-window publication
   shock, and negative-binomial reporting noise — each scaled against something measurable (see
   §11).
5. **The calibration sample was restricted.** Scoring all 13 prior files gives 50 % coverage of
   27.7 % and 90 % coverage of 50.6 %, which would have demanded a 1.58× widening. Those numbers
   are dominated by the nine July–September runs, issued with a five-quantile schema and a
   different central model while the epidemic was accelerating. Importing their error
   distribution into today's model would be a category error, so `CAL_SAMPLE_FROM = 2026-09-29`.
   Both sets of coverage numbers are printed side by side by the script.

---

## 11. Uncertainty, and how it changes across horizons

One joint predictive distribution: **150 000 Monte-Carlo paths**, each of which draws a full
daily intensity over days 1–29, sums it over the four windows, converts to deaths through the
same day-by-day lag kernel, and accumulates. `cumulative = anchor + Σ new` holds on **every
path**, so the `new` and `cumulative` rows are marginals of one object and the dependence
between horizons is explicit, not assumed afterwards.

| term | value | what it is scaled against |
|---|---|---|
| `SD_OFFSET` | 0.045 | persistent per-path error in the weekly rate — the part that compounds |
| `SD_RW` | 0.055 | fresh step per window. The ten weekly case totals change by sd(log) = 0.137 week on week; negative-binomial reporting noise accounts for ~0.10, leaving ~0.09 of genuine rate innovation, split between these two terms |
| `P_CONTROL` / `G_CONTROL` | 0.26 / −0.095 | from +2. ±9.5 %/week sustained reproduces the series' own largest multi-week swings: −18 %/week for two weeks to 2026-09-26, +17 %/week for two weeks to 2026-08-15 |
| `P_EXPANSION` / `G_EXPANSION` | 0.28 / +0.095 | magnitudes symmetric so the mixture **widens** without moving the median; only the probabilities differ, and only slightly (mean regime effect +0.0019/week) |
| `SD_REPORT` | 0.060 | one per window: publication-calendar risk. 2026-10-03 had no sitrep; 2026-10-07/08 were blank and filled only later |
| `NB_SIZE_CASES` / `NB_SIZE_DEATHS` | 120 / 160 | gamma-Poisson reporting noise, ~0.10 weekly CV each; daily quasi-Poisson dispersion is 2.7–2.8 |
| `PSI_SPREAD` / `PSI_WALK` | 0.050 / 0.040 | sd(ψ′) across the eight weeks in §7.2 is ≈0.034 on a level of ≈0.50, a log CV of ≈0.068, which these two reproduce between them |
| `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | 0.10/week, 115, 0.55, 0.60 | the only comparable event is 2026-07-22 (+369 / +236). North Kivu's current 626-alert verification backlog and 85 uninvestigated suspects keep the risk alive |
| `CAL` | 0.9313 | §10.3 |

**How the width changes across horizons, and why.**

| horizon | new cases, 90 % band | ratio hi/lo | implied sustained rate from 509/week |
|---|---|---|---|
| +1 (8 d) | 490 – 756 (median 600) | 1.54 | — |
| +2 | 408 – 728 (median 540) | 1.78 | |
| +3 | 365 – 845 (median 553) | 2.32 | |
| +4 | 317 – 1 017 (median 564) | 3.21 | **−11.4 %/week to +16.7 %/week** |

* **+1 is the tightest** because only ~1.1 weeks of rate error has accumulated, the regime mixture
  has not yet activated, and three of the eight days have already elapsed (unreported, but their
  epidemiology is fixed). The width is deliberately close to the *naive-persistence* error of
  this series: sd(log weekly change) = 0.137 gives a ×1.25/÷1.25 band, i.e. a ratio of 1.56.
  It is **wider than a 7-day window would be**, because the window is 8 days: count noise scales
  with the window and one extra day of growth uncertainty is carried.
* **+2 widens modestly** — one more walk step plus the regime mixture switching on.
* **+3 and +4 widen sharply and asymmetrically**, because the persistent offset and the regime
  shift both compound linearly in the exponent. At +4 the 5th and 95th percentiles correspond to
  **−11.4 %/week and +16.7 %/week sustained for four weeks**, both inside — but not far inside —
  what this series has actually done. The right tail is the fatter one: that is the lognormal
  geometry plus the backlog term, not an extra assumption.
* **Deaths are proportionally a little wider than cases at every horizon** (+4: 172–530 around
  301, a ratio of 3.08, implying −11.8 %/week to +15.4 %/week against the anchor week's 280)
  because ψ′ carries its own two shock terms on top of everything the case path carries.
* **Cumulative bands are much tighter in relative terms** (cases at +4: 11 678–13 105 around
  12 244, i.e. +7.0 % / −4.6 %) because 9 964 of the cumulative total is already known. The cumulative
  quantiles are *not* the sums of the `new` quantiles: they are the marginal quantiles of the
  accumulated paths. Only at `+1` does the identity hold at every quantile, and the script
  imposes it exactly (`CC[0] = anchor + NC[0]`).

---

## 12. The forecast

Anchor 2026-10-24: **9 964** confirmed cases, **4 841** confirmed deaths.

### Median trajectory

| horizon | date | days | new cases | cum. cases | new deaths | cum. deaths |
|---|---|---|---|---|---|---|
| +1 | 2026-11-01 | 8 | **600** | **10 564** | **311** | **5 152** |
| +2 | 2026-11-08 | 15 | **540** | **11 112** | **282** | **5 440** |
| +3 | 2026-11-15 | 22 | **553** | **11 674** | **292** | **5 737** |
| +4 | 2026-11-22 | 29 | **564** | **12 244** | **301** | **6 042** |

Implied cumulative reported CFR at +4: **49.35 %** (48.58 % at the anchor) — the slow upward
creep that the ψ′ drift implies, and consistent with INSP's own 48.2 % → 48.6 % over the anchor
week.

### 90 % intervals

| | +1 | +2 | +3 | +4 |
|---|---|---|---|---|
| new cases | 490 – 756 | 408 – 728 | 365 – 845 | 317 – 1 017 |
| cum. cases | 10 454 – 10 720 | 10 913 – 11 374 | 11 325 – 12 146 | 11 678 – 13 105 |
| new deaths | 250 – 401 | 212 – 384 | 195 – 442 | 172 – 530 |
| cum. deaths | 5 091 – 5 242 | 5 329 – 5 587 | 5 551 – 5 988 | 5 746 – 6 482 |

The CSV carries all nine central intervals (10 %, 20 %, …, 90 %) for each of the 16 rows.

### Self-checks (run by the script, and independently re-verified against the written CSV)

* 16 data rows; header byte-identical to the previous run's.
* All values non-negative integers; `lo90 ≤ lo80 ≤ … ≤ median ≤ … ≤ hi80 ≤ hi90` in every row.
* `new` at +1 spans 8 days (2026-10-25 … 2026-11-01); +2…+4 span 7 days each.
* Cumulative quantiles ≥ anchor and non-decreasing across horizons at every quantile level.
* At +1, `cumulative = anchor + new` at **every** quantile (imposed exactly, and true on every
  path by construction).
* `days_from_anchor` = 8, 15, 22, 29; `country` = DRC on every row.

---

## 13. Key assumptions, and where the data are too thin

1. **The anchor week's rise is part denominator, part transmission.** This is the single most
   consequential call. If the throughput surge turns out to be the whole story, the central path
   is too high by roughly 1 %/week; if the alert backlog in North Kivu clears into
   confirmations, it is too low. `THRU_DAMP` and `POS_DAMP` are set equal (0.50) precisely so
   that this call is made *symmetrically* rather than in a chosen direction.
2. **No turning point is imposed.** The medRxiv rolling-origin evaluation found Gompertz-type
   saturating curves had the **worst** interval coverage at every horizon for this outbreak;
   R₀ was still ≈1.83 at end-July; 31 of 52 reporting health zones had rising incidence in the
   21 days to 19 October; the outbreak reached its eighth province nine days before the anchor.
   A downturn lives in the control regime (26 % of paths), not in the median.
3. **No pharmaceutical effect inside the window** (§8). This is a statement about *national
   reported counts over 29 days*, not about whether the interventions work.
4. **ψ′ is modelled on reported, confirmed quantities only.** It is a *reporting* ratio, not a
   clinical case-fatality ratio, and it moves with the community-death share and the provincial
   mix as much as with severity. Its 0.63 community share is the main reason it sits near 0.50:
   community deaths are, by construction, both a case and a death in the same report.
5. **Thin data, honestly flagged.**
   * **The provincial CFR inputs are cumulative, not incident, ratios** (`PROV_CFR`). Incident
     provincial death ratios are not recoverable from the summaries at weekly resolution. This
     only affects the *mix-drift* term, which came out at −0.00007/week — i.e. negligible this
     run — so nothing in the CSV materially depends on it.
   * **Laboratory throughput is missing for 2026-10-03** and the national total for 2026-10-16
     is reconstructed from the provincial lines (155 + 239 + 28 + 7 + 26 = 455). Both are inside
     §5's four-week fit; the effect on `G_LAB` is within rounding.
   * **The provincial daily splits over-count the anchor week by 10** (519 vs the series' 509)
     because of day-to-day revisions. They are rescaled to close on the series, so `G_BU`
     depends only on the *shares*, not the levels.
   * **The 2026-10-20 run's `+1` horizon cannot be fully scored** — 2026-10-25 is past the
     anchor. The pro-rata score in §10.1 assumes the 7th day resembles the other six; it is used
     as a diagnosis, not as data.
   * **Four weeks is beyond what has been validated for this outbreak.** The rolling-origin
     evaluation explicitly stopped at 21 days. The `+4` row is the least trustworthy in the file
     and its width says so.
6. **The three days between the anchor and `forecast_date` (2026-10-25 … 10-27) have happened
   but are unreported.** They are treated as fully uncertain. If INSP's reporting lag shortens
   or lengthens, the `+1` row absorbs it; `SD_REPORT` is the term that carries that risk.
