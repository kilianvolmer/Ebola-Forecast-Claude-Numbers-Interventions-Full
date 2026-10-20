# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo

**forecast_date** 2026-10-20 (Tuesday, from the pipeline runtime contract)
**Information cutoff** 2026-10-20T00:00Z — nothing published on 2026-10-20 is used
**Output CSV** `forecasts/numbers/2026-10-20_full.csv` — 16 rows, DRC only, 27-column header
(byte-identical to `forecasts/numbers/2026-10-13_full.csv`'s header)
**Model code** `reasoning/code/2026-10-20_numbers_model.py` — deterministic (seed 20261020,
150 000 Monte-Carlo paths), pure standard library, no network. It prints the whole
derivation, scores every prior run, and exits non-zero if any self-check fails:

```
python3 reasoning/code/2026-10-20_numbers_model.py
```

Every value in the CSV is produced by that script; no forecast number is typed in by hand.
Each judgement call is a **named parameter in section P of the script**, with the evidence it
rests on in its comment, and this document names the same parameters. Two consecutive runs
reproduce the CSV byte-for-byte (md5 `8adb81d6c7b37a4cc495606d7a678226`).

**What this forecast is.** Reported, laboratory-**confirmed** cumulative cases and deaths
(`national_cumulative_confirmed_cases` / `national_cumulative_confirmed_deaths`) and the
increments between horizons, as they will appear in INSP reporting. Probable and suspected
cases are excluded from the target; they enter only through interval width. This forecasts
**reported counts only** — not the true epidemic size, not the timing of a curve-shape change,
not spillover to other countries, and not under-ascertainment. Those are sibling deliverables.

**Headline — the September decline has ended; the series is on a plateau, and this run's
central path is flat rather than declining.** National weekly confirmations over the three
anchor-aligned (Sunday-ending) weeks to 2026-10-18 ran **487 → 463 → 486**; weekly confirmed
deaths **224 → 233 → 221**. Three consecutive weeks inside ±2.5 % of 479 is as flat as this
series has ever been. The testing denominator corroborates it rather than explaining it away:
sample throughput **rose 7.9 %/day** (416.6 → 449.6) while positivity **fell** 15.88 % → 15.41 %
and confirmations rose 5.0 %. Against that, the epidemic is still **spreading geographically** —
Nord-Ubangi became the **eighth** affected province on 16 October (Wapinda health zone) — and
violence against the response escalated in the window (Bafwasende 14–18 October, Beni 18
October), with **50 safe burials pending in North Kivu for want of family agreement** on 14
October. The central path is therefore **flat with a very slight upward tilt, ≈ +0.7 %/week
at +1 easing to +0.4 %/week at +4**, replacing last run's −2.3 %/week. DRC cumulative confirmed
cases **9 552 → 11 583** (90 % 10 730–13 106) and deaths **4 602 → 5 566** (90 % 5 179–6 252)
by 2026-11-15.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo

| File | Used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | **the reference for all counts.** Anchor, daily increments, weekly table, growth fits, death ratio, scoring of every prior run |
| `data/spread-summaries/spread_summary.json` (DRC country record, 125 357 chars) | INSP situation reports **N°136–N°157** quoted verbatim: daily **provincial** case splits and the daily **community-vs-CTE** death split (§3, §5), cumulative totals, health-zone/province counts, the WHO AFRO weekly sitrep 21 cross-check |
| `data/npi-summaries/npi_summary.json` | national daily **samples analysed / positives** 5–18 October (§4); response activities |
| `data/context-summaries/context_summary.json` | national positivity series; contact-follow-up rates 11–18 October; bed-occupancy, referral-refusal, security, resistance and reporting-completeness context (§8) |
| `data/pharma-summaries/pharma_summary.json` | vaccination and treatment status 11–18 October (§8) |
| `forecasts/numbers/*_full.csv` (12 files) | prior forecasts, scored in §6 |

`data/processed/uganda/*.csv` were read and are **not used**: Uganda's outbreak was declared
over on 2026-08-27 and this deliverable is DRC-only. Other countries — including the Kenya
importation — enter only through the spillover deliverable.

No `prior_forecasts/` directory is mounted. The previous run is read directly from
`forecasts/numbers/2026-10-13_full.csv` and `reasoning/2026-10-13_numbers-forecast-full.md`,
and is scored in §6.1.

### 1.2 Web sources (public, non-actionable forecast context), each checked 2026-10-20

| Source | URL | Used for |
|---|---|---|
| UK HSA, "Outbreaks under monitoring: week 41 (week ending 11 October 2026)", gov.uk, page **updated 2026-10-15** | https://www.gov.uk/government/publications/outbreaks-under-monitoring-in-2026/outbreaks-under-monitoring-week-41-week-ending-11-october-2026 | **independent cross-check** of the reference series at 2026-10-11 (9 066 confirmed cases / 4 381 confirmed deaths — reproduces the in-repo series exactly) and the **provincial cumulative split** used for the §5 mix drift: Ituri 6 695 cases / 3 099 deaths, North Kivu 1 911 / 1 092, Haut-Uélé 383 / 162; qualitative trend ("a general decrease in the number of newly reported cases" in Ituri; transmission "persisted" in North Kivu and Haut-Uélé; "incidence remains high and fluctuating nationally"); 65 health zones in 7 provinces |
| "How Predictable Was the 2026 Bundibugyo Virus Disease Outbreak? A Rolling-Origin Evaluation …", medRxiv preprint 2026.07.28.26359159 | https://www.medrxiv.org/content/10.64898/2026.07.28.26359159v1 | **forecast-method evidence specific to this outbreak**: a recent-7-increment **baseline** was the most accurate point forecaster for confirmed cases (ensemble weight ≈ 0.8–0.9 on it at every horizon); a **baseline–Bayesian ensemble** beat both components for deaths at every horizon (7-day WIS 24.8 / 20.5 / **17.9**); empirical recalibration lifted 80 % coverage for cases from 60.0 % → 80.0 % at 7 d and 41.0 % → 76.9 % at 14 d, and for deaths 33.3 % → 95.6 % at 7 d; the longest horizon studied was 21 days and **28-day forecasts were never evaluated** because no origin reached the maturity threshold |
| CDC, "Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026", MMWR 75(22) | https://cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm | high-level scenario context only: a branching-process model calibrated to deaths as of 24 May gave a 65 % chance of >20 000 cases within 3 months at 20 % isolation, falling to ~5 % chance of ≥10 000 cases at 70 % isolation. Calibrated five months before the anchor; used **only** to place the isolation-coverage lever, not to set any number |
| Research Square preprint, SEIDR model of the 2026 BDBV outbreak | https://www.researchsquare.com/article/rs-10980908/v1 | high-level parameter context: R₀ ≈ 1.83 (95 % CI 1.81–1.84) as of 2026-07-31; counts quoted as of 2026-09-06 match the in-repo series (6 686 / 3 226) |
| Funk et al., "Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone, 2014–15", PLOS Comput Biol 2019 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1006785 | good calibration achievable at 1–2 weeks, deteriorating rapidly beyond → `SD_RW`, `PHI` |
| "Recalibrating probabilistic forecasts of epidemics", PLOS Comput Biol 2022 | https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1010771 | the empirical-coverage recalibration used in §6 (`CAL50`) |

No web source supplied a current-outbreak count that is used as data. Where the UK HSA page and
the in-repo series can be compared, they agree **exactly** (9 066 / 4 381 at 2026-10-11, and the
stated weekly change of +463 cases / +233 deaths equals the in-repo weekly increment). No
disagreement with the reference series was found this run.

### 1.3 Anchor

The latest date on or before the cutoff on which `data/processed/DRC_numerical_data_daily.csv`
reports either cumulative confirmed cases or deaths is **2026-10-18** (a Sunday — the series now
runs to within two days of forecast_date, against three days last run):

| | value |
|---|---|
| `anchor_date` | **2026-10-18** |
| `national_cumulative_confirmed_cases` | **9 552** |
| `national_cumulative_confirmed_deaths` | **4 602** |
| implied cumulative reported CFR | **48.1784 %** |

Both are asserted against the runtime contract in section A of the script, and the script
asserts that 2026-10-18 is the last date for **both** columns (no trailing one-sided gap).

**Two days are blank in the processed CSV** (2026-10-07, 2026-10-08). They lie strictly inside a
weekly aggregate, where the weekly figure is exact because it is a difference of cumulative
values, so **no reconstruction is needed for any weekly quantity this run**. They are excluded
from the daily Poisson GLM, together with 2026-10-09 (whose previous-day value is missing).
For the provincial decomposition the published INSP daily splits for those two days are used
(§3) and they close exactly against the series.

**2026-10-03 has no sitrep in the repository.** Its increment (+102 cases / +34 deaths) is a
*residual* from the series, not a published daily count. It is kept in every weekly aggregate
(exact) and excluded from the daily GLM; its provincial and community-death splits are
allocated pro rata to the rest of its own week (§3, §5).

### 1.4 Source agreement at and around the anchor — all checks pass

**(a)** UK HSA week 41 (updated 2026-10-15): 9 066 / 4 381 at 11 October, +463 / +233 on the
week. The series gives 9 066 − 8 603 = **463** and 4 381 − 4 148 = **233**. Exact.
**(b)** WHO AFRO weekly external situation report 21 (data as of 4 Oct, quoted in
`spread_summary.json`): "487 confirmed cases and 224 confirmed deaths … in the week ending
4 October", cumulative 8 603 / 4 148. The series gives 8 603 − 8 116 = **487** and
4 148 − 3 924 = **224**. Exact.
**(c)** The **20** daily provincial splits from INSP N°136–N°157 each sum to their own published
national daily count (asserted), and **17 of 20** also equal the series increment exactly. The
one discrepancy is 2026-10-12 (INSP 79 vs series 78) and traces to sitrep N°150, whose summary
line gives 9 065 while its narrative and health-zone table give 9 066; the series uses 9 066.
The script prints this and the provincial vectors are rescaled to close on the series weekly
total, so **nothing in the CSV depends on which of the two is right**.
**(d)** INSP's published count of daily positive samples equals the day's new confirmed cases on
every day where both appear (§4). The case series is therefore *mechanically* throughput ×
positivity, which makes §4 a direct decomposition rather than an analogy.

---

## 2. Frame

| item | value |
|---|---|
| `country` | DRC only |
| `anchor_date` | 2026-10-18 (Sunday) |
| horizons `+1..+4` | the first four Sundays strictly after 2026-10-20: **2026-10-25, 11-01, 11-08, 11-15** |
| `days_from_anchor` | **7, 14, 21, 28** |
| `new` at `+1` | reported increase 2026-10-19 → 2026-10-25 inclusive — a **7-day bridging interval** |
| `new` at `+2..+4` | reported increase over the 7 days ending on the horizon date |
| `cumulative` | reported cumulative count on the horizon date |

**Every window is exactly seven days this run**, because the anchor fell on a Sunday. The
window weight is therefore **1.0000 at all four horizons** and — unlike the 2026-10-13 run,
whose +1 spanned 8 days and needed a day-of-week-weighted 1.1265 weekly-equivalents — **no
day-of-week re-weighting enters this forecast at all**. This also means the `+1` interval is no
wider in absolute terms than a normal week, which is part of why the `+1` bands are tighter
than last run's.

---

## 3. Reading the dynamics

### 3.1 The national weekly series (anchor-aligned, Sunday-ending)

| week ending | new cases | new deaths | deaths/cases | case ratio vs prev |
|---|---|---|---|---|
| 2026-08-23 | 563 | 302 | 0.536 | — |
| 2026-08-30 | 516 | 270 | 0.523 | 0.917 |
| 2026-09-06 | 586 | 276 | 0.471 | 1.136 |
| 2026-09-13 | 572 | 284 | 0.497 | 0.976 |
| 2026-09-20 | 475 | 222 | 0.467 | 0.830 |
| 2026-09-27 | 383 | 192 | 0.501 | 0.806 |
| 2026-10-04 | 487 | 224 | 0.460 | 1.272 |
| 2026-10-11 | 463 | 233 | 0.503 | 0.951 |
| **2026-10-18 (anchor)** | **486** | **221** | **0.455** | **1.050** |

**Level.** Trailing weekly-equivalents for cases: 7 d **486.0**, 14 d 474.5, 21 d 478.7,
28 d 454.8. For deaths: 7 d **221.0**, 14 d 227.0, 21 d 226.0, 28 d 217.5. The case series has
been *flat* for three weeks (487/463/486, a ±2.5 % band around 478.7) after a clear step down
from ~570–590 in early September through the 383 trough.

**Innovation scale.** Week-to-week log innovation sd of the weekly case series, computed under
all seven week-cut alignments using only weeks entirely after the 2026-07-22 dump (alignments
that hit the 10-07/10-08 blanks before five weeks accumulate are skipped):

```
Sun n=12 sd=0.1408   Sat 0.1416   Fri 0.1660   Tue 0.1646   Mon 0.1569
median across the alignments that qualify: 0.1569   (last run: 0.1662)
```

So the 09-27 trough (−19 %), the 10-04 rebound (+27 %) and the 10-11/10-18 wobble (−5 %, +5 %)
are all ordinary draws. **No turning point is imposed in either direction.**

**Longer comparisons.** 21-day over 21-day: 1 436 vs 1 430 = **1.0042**, i.e. **+0.14 %/week**.
14-day over 14-day: 949 vs 870 = **1.0908**, i.e. **+4.35 %/week**. Both are now ≥ 0, where a
week ago the 21-day comparison was −7.4 %/week. That reversal is the single biggest change in
this run.

### 3.2 Reporting artifacts checked before any fitting

- **Backlog.** The only documented retrospective dump in this outbreak remains the **2026-07-22
  DHIS2 harmonisation** of the Ituri and North Kivu provincial databases (+369 cases /
  +236 deaths that day). The longest window used to fit growth is 9 weekly points (first day
  used 2026-08-16) and 42 daily points (from 2026-09-06); both start **after** the dump, which
  the script asserts, so the adjustment is *proved* irrelevant rather than applied blind.
- **The two blank CSV days (10-07, 10-08) are a data-pull artifact, not a reporting
  interruption.** INSP sitreps N°146 and N°147 are both present in the qualitative summaries
  and reconcile exactly. Because they fall strictly inside a week, **every weekly figure in this
  forecast is exact without reconstruction** — a genuine simplification over last run, which had
  to reconstruct three days.
- **The 3 October residual (+102) is handled, not ignored** — kept in weekly totals (where it is
  exact), dropped from the daily GLM, pro-rated for the provincial and community-death splits.
- **Right-truncation.** INSP publishes cumulative totals daily, and both the anchor and the start
  of every fitted week are full reporting days, so no partial week is compared with a full one.
- **Testing scale-up is checked explicitly in §4** and is not driving the level.
- **A scraping artifact in a non-target column, deliberately not read as signal.**
  `national_suspected_cases_in_isolation` intermittently carries INSP's *samples analysed*
  rather than patients in isolation. It does not touch the target columns and is not used.

---

## 4. The testing check — the denominator does not explain the plateau

National sample throughput and positivity, from INSP's daily national laboratory lines
(`npi_summary.json`, with the national positivity series in `context_summary.json`). Positives
equal the day's confirmed cases (§1.4d). Both windows are complete 7-day blocks.

| window | days | samples | positive | positivity | per day |
|---|---|---|---|---|---|
| 7 d ending 2026-10-11 | 7 | 2 916 | 463 | 15.88 % | 416.6 |
| **7 d ending 2026-10-18 (anchor week)** | **7** | **3 147** | **485** | **15.41 %** | **449.6** |

> Throughput **up 7.9 %/day**, positivity **down 2.9 %**, confirmations **up 5.0 %**.
> The script asserts this sign pattern (`thr > 0 and pos < 0`).

**Reading.** The flat-to-slightly-rising confirmed-case count is being produced by *more* testing
at *slightly lower* yield. That rules out both failure modes that would distort the curve: it is
not a backlog dump (positivity would spike), and it is not a detection collapse (throughput
would fall). The most defensible reading is a genuine plateau in detected incidence with
detection effort if anything improving — which is why the central path is set flat rather than
either declining or accelerating.

Supporting denominators point the same way: diagnostic capacity is **26 active laboratories**
with combined reported capacity above **4 700 samples/day** against the ~450/day actually run as
of 4 October, so the laboratory network is not the binding constraint; and Ituri's treatment and
transit centres ran at only **34–41 % occupancy** on 13–18 October (363, 407, 393, 429 patients),
a large easing from the saturation reported earlier in the month.

**Counter-signal, priced into width rather than level.** National reporting completeness
*deteriorated* inside the window: South Kivu transmitted no alert or contact data on 13, 15 or
16 October; Sud-Ubangi's alert indicators were "not available" on 16, 17 and 18 October;
contact-follow-up rates were published for only four provinces on 15 October (neither Ituri nor
Tshopo); North Kivu transmitted no patient-movement, bed-occupancy or ambulance data on 16
October; Haut-Uélé sent no admission or bed-occupancy data for 17 October; Ituri's
community-engagement reporting covered 10 of 28 health zones (36 %) on 17–18 October; and
Ituri's vaccination data for 18 October were not transmitted. Contact follow-up itself stayed
**fluctuating at roughly 77–82 %**, well below INSP's 95 % threshold, on a denominator that
moved 35 162 → 32 744 between 17 and 18 October *while one more province reported*, so the
published national rates are not comparable day to day.

---

## 5. Provincial decomposition (bottom-up) and deaths

### 5.1 Provincial decomposition

Weekly new confirmed cases summed from the 20 daily INSP provincial splits (§1.4c). The 102
cases of 3 October have no published split and are allocated **pro rata to the shares of the
other six days of their own week**; each weekly vector is then rescaled to close **exactly** on
the series weekly total (this also absorbs the ±1 N°150 narrative/table discrepancy).

| component | w/e 10-04 | w/e 10-11 | **w/e 10-18** | 1-step log | 2-step log/wk | r̂ | **adopted** |
|---|---|---|---|---|---|---|---|
| **Ituri** | 266.9 | 245.0 | **265.5** | +0.0802 | −0.0027 | +0.0387 | **+0.0194** |
| **North Kivu** | 188.5 | 182.0 | **172.6** | −0.0528 | −0.0439 | −0.0483 | **−0.0242** |
| Haut-Uélé | 24.0 | 24.0 | **31.9** | +0.2856 | +0.1421 | +0.2139 | **+0.1069** |
| Other (Tshopo, Bas-Uélé, Nord-Ubangi) | 7.6 | 12.0 | **16.0** | +0.2856 | +0.3719 | +0.3288 | **0.0000** |
| **total** | **487** | **463** | **486** | | | | |

The adopted rate is a **rule, not a per-province judgement**, unchanged from the last two runs:

```
r̂_p       = PROV_STEP1_WEIGHT × (1-step log) + (1 − PROV_STEP1_WEIGHT) × (2-step log/wk)
adopted_p = PROV_DAMP × r̂_p                     [PROV_STEP1_WEIGHT = 0.50, PROV_DAMP = 0.50]
adopted_p = 0  if the component's mean weekly count < SMALL_COMPONENT_MIN_WEEKLY (= 20)
```

"Other" averages 11.9 cases/week and is therefore projected **flat** by the symmetric
small-component rule — a cap as well as a floor, so a +33 %/week read off 7.6 → 16 does not
propagate. It is nevertheless the **geographic-expansion channel**: Nord-Ubangi became the
**eighth** affected province on 16 October via Wapinda health zone, and the national health-zone
denominator was revised that day from 167 to 178 with 66 affected. Flat, not declining, is the
right projection for it, and the upside sits in the regime mixture.

Implied bottom-up one-step national growth, arithmetic in full:

```
265.5·e^(+0.0194) + 172.6·e^(−0.0242) + 31.9·e^(+0.1069) + 16.0·e^0
  = 270.7 + 168.5 + 35.5 + 16.0 = 490.7
g_bu = ln(490.7 / 486) = +0.0096 /week   (ratio 1.0096)
```

**The composition read reverses last run's.** Ituri's share of weekly confirmations moves
0.5292 → 0.5462 and North Kivu's 0.3931 → 0.3552: the "North Kivu overtakes Ituri" call made on
2026-10-13 (on Saturday-cut weeks) did **not** persist under the new data, even though North
Kivu did out-report Ituri on 18 October itself (48 vs 42). Haut-Uélé grew 24 → 32 (+33 %) and is
the fastest-growing component above the small-component threshold. This reversal is what makes
the death-mix drift negative in §5.3.

### 5.2 Deaths — the lag weight is derived from the data, not from literature

A community death confirmed by post-mortem swab enters the case series and the death series on
the **same day**, so it does not lag the case count at all; an intra-CTE death does. From the
INSP daily splits (3 October pro-rated at the week's observed community share):

| week ending | community deaths | total confirmed deaths | share |
|---|---|---|---|
| 2026-10-04 | 154.4 | 224 | 68.9 % |
| 2026-10-11 | 157.0 | 233 | 67.4 % |
| **2026-10-18 (anchor week)** | **135.0** | **221** | **61.1 %** |
| **2-week pooled** | **292.0** | **454** | **64.32 %** |

```
PSI_LAG_W = s + (1 − s)·CTE_SAME_WINDOW = 0.6432 + 0.3568 × 0.35 = 0.7681   [CTE_SAME_WINDOW = 0.35]
```

essentially unchanged from last run's 0.7863 (the two-week pooled community share moved 64.4 % →
64.3 %). The incident ratio ψ′ is estimated under the same blend in which it is used, which
removes the bias a naive same-window ratio carries when the case rate moves:

```
ψ′_t = deaths_t / (0.7681·cases_t + 0.2319·cases_{t−1})
```

| week ending | deaths | lag-blended denominator | ψ′ |
|---|---|---|---|
| 2026-09-20 | 222 | 497.5 | 0.4462 |
| 2026-09-27 | 192 | 404.3 | 0.4748 |
| 2026-10-04 | 224 | 462.9 | 0.4839 |
| 2026-10-11 | 233 | 468.6 | 0.4973 |
| **2026-10-18** | **221** | **480.7** | **0.4598** |

Pooled over the last 2 / 3 / 4 weeks: **0.4783 / 0.4801 / 0.4790**.
**`PSI0` = the median of the three pooled reads = 0.4790** — a rule, not a pick; the script
asserts it lies inside the envelope. Arithmetic check:

```
0.4790 × 480.7 = 230.2   vs 221 realised   → +4.2 %
```

i.e. the anchor week was a *low* death week relative to its own case count (its simple ratio,
0.455, is the lowest of the last six weeks), and `PSI0` deliberately does not chase it.

### 5.3 The provincial-mix CFR drift — now negative

Provincial cumulative CFRs at 2026-10-11 (UK HSA week 41, published 2026-10-15; the same page
reproduces the national series exactly):

```
Ituri 3 099/6 695 = 46.29 %   North Kivu 1 092/1 911 = 57.14 %
Haut-Uélé 162/383 = 42.30 %   remainder 28/77 = 36.36 %
```

Applying the §5.1 mix shift:

```
mix-weighted CFR   0.5009  →  0.4956      raw drift = ln(0.4956/0.5009) = −0.01074 /step
PSI_DRIFT = PSI_MIX_DAMP × raw, capped at PSI_MIX_CAP
          = 0.50 × (−0.01074) = −0.00537 log/step     [PSI_MIX_DAMP = 0.50, PSI_MIX_CAP = 0.020]
```

It is halved because the provincial CFRs are *cumulative* ratios used as proxies for *incident*
ones, and capped so that a violent mix swing cannot drive the death forecast on its own. The
whole drift moves ψ from 0.4790 to 0.4688 over four steps — about one CFR point. **This is a
sign reversal from the 2026-10-13 run (+0.00434), produced entirely by the data: Ituri, the
lower-CFR province, regained share from North Kivu over the two fitted weeks.**

Central death path, `death_rate_k = ψ_k · (0.7681·rate_k + 0.2319·rate_{k−1})`, with `rate_0` =
the anchor week's 486:

| step | ψ | lag-blended case rate | **weekly death rate = central new deaths** |
|---|---|---|---|
| +1 | 0.4764 | 486.4 | **231.7** |
| +2 | 0.4738 | 488.8 | **231.6** |
| +3 | 0.4713 | 491.3 | **231.6** |
| +4 | 0.4688 | 493.5 | **231.4** |

The slowly rising case rate and the slowly falling ψ almost exactly cancel, so the central death
path is **flat at ≈ 231/week** — between the anchor week's 221 and the previous week's 233, and
above the 4-week mean of 217.5. Central cumulative path and implied cumulative reported CFR:

| horizon | cases | deaths | CFR |
|---|---|---|---|
| 2026-10-25 | 10 039 | 4 834 | 48.15 % |
| 2026-11-01 | 10 528 | 5 065 | 48.11 % |
| 2026-11-08 | 11 020 | 5 297 | 48.07 % |
| 2026-11-15 | 11 514 | 5 528 | 48.01 % |

against 48.18 % at the anchor — essentially flat, and inside the operating guard rail
[43 %, 57 %], which the script asserts on the published medians and enforces **path-wise** in
the simulation.

---

## 6. How the prior runs scored, and what changed as a result

**Coverage of every DRC cumulative forecast–outturn pair that is now observable (84 pairs
across the 12 prior runs):**

| | 50 % band | 90 % band |
|---|---|---|
| all 84 pairs | 40/84 = **47.6 %** | 75/84 = **89.3 %** |
| +1 (n = 24) | 54.2 % | **100.0 %** |
| +2 (n = 22) | 45.5 % | 86.4 % |
| +3 (n = 20) | 40.0 % | 85.0 % |
| +4 (n = 18) | 50.0 % | 83.3 % |

Aggregate calibration is now good (47.6 % and 89.3 % against nominal 50 % and 90 %). The
**shape** is the remaining problem and it is unchanged in kind: the `+1` tails are too wide
(24 of 24 inside the 90 % band) while the `+3`/`+4` tails are slightly too narrow (85 %, 83 %).
Both parameters move accordingly below.

**+1 horizon of every prior run** (percentile at which the outturn landed, by linear
interpolation across whichever quantile columns that run's file carries — the runs before
2026-09-29 carry only median/50 %/90 %):

| run | cases pct | deaths pct |
|---|---|---|
| 2026-07-28 | 10.0 | 22.0 |
| 2026-08-04 | 63.9 | 65.2 |
| 2026-08-11 | 72.0 | 80.6 |
| 2026-08-18 | 12.5 | 17.2 |
| 2026-08-25 | 20.1 | 17.6 |
| 2026-09-01 | 74.4 | 55.0 |
| 2026-09-08 | 50.2 | 60.6 |
| 2026-09-15 | 7.1 | 6.2 |
| 2026-09-22 | 24.6 | 43.6 |
| 2026-09-29 | 81.2 | 73.6 |
| 2026-10-06 | 64.6 | 63.0 |
| **2026-10-13** | **72.5** | **67.8** |

Mean z-ish over the 24 scorable `+1` pairs is **−0.075**, against −0.184 a week ago: the residual
over-prediction has essentially gone, and the last four runs have all landed **above** the
median, which is a (weak) signal that the recent central paths have been slightly too low.

### 6.1 The 2026-10-13 run's +1 (2026-10-18) — the comparison this run was asked to make

| metric | median | 50 % band | 90 % band | observed | percentile |
|---|---|---|---|---|---|
| cumulative cases | 9 468 | 9 388–9 563 | 9 307–9 712 | **9 552** | **72.5th** |
| cumulative deaths | 4 575 | 4 541–4 615 | 4 507–4 683 | **4 602** | **67.8th** |

Both inside the 50 % band, both on the high side. In increment terms, the realised 8-day window
from its anchor (2026-10-10) delivered **574 cases and 266 deaths** against a central path of
483.0 and 234.4 — **+18.8 %** on cases and **+13.5 %** on deaths. The miss is entirely in the
*level/direction*, not the width: that run projected −2.3 %/week off a 434/week Saturday-cut
anchor week, and the epidemic instead held at ~480/week. Its sibling diagnostic — the "benign
testing combination" of throughput up, positivity down, confirmations down — correctly said the
fall was real, but the fall was a one-week dip, not a trend.

**What changed in this run as a result:**

| quantity | 2026-10-13 run | this run | why |
|---|---|---|---|
| anchor | 8 978 / 4 336 (2026-10-10) | **9 552 / 4 602** (2026-10-18) | +574 / +266 realised over eight days |
| week alignment | Saturday-ending | **Sunday-ending** | the anchor moved weekday; the whole weekly table is recut |
| +1 window | 8 days, weighted 1.1265 weekly-equivalents | **7 days, weight 1.0000** | no day-of-week machinery enters this run at all |
| blank CSV days | 3, all reconstructed | **2, both strictly inside a week** | every weekly figure is exact without reconstruction |
| central weekly path | 434 → 429 → 420 → 413 → 407 (−2.3 %/wk) | **486 → 487 → 489 → 492 → 494 (+0.7 %/wk)** | the decline did not continue; three weeks at 487/463/486 |
| 21d-over-21d | −7.4 %/week | **+0.14 %/week** | the single biggest change in the evidence |
| 14d-over-14d | +2.5 %/week | **+4.35 %/week** | |
| weekly OLS blend | −0.0466 | **−0.0063** | the 4- and 5-week windows turned positive |
| daily GLM pooling | unweighted mean of 4 windows (−0.0292) | **inverse-variance blend (+0.0160)** | *method change, see below* |
| `g_top` | −0.0379/wk | **+0.0048/wk** | |
| `g_bu` | −0.0058/wk | **+0.0096/wk** | |
| Ituri adopted rate | −0.080/wk | **+0.0194/wk** | 245 → 265.5; Ituri regained share |
| North Kivu adopted rate | +0.078/wk | **−0.0242/wk** | 182 → 172.6 |
| ψ lag weight | 0.7863 | **0.7681** | community share 64.4 % → 64.3 % (2-week pooled) |
| ψ′₀ | 0.4819 | **0.4790** | median of pooled 2/3/4-week reads — the same rule |
| ψ drift | **+0.00434** | **−0.00537** | sign reversal: Ituri (46.3 % CFR) regained share from North Kivu (57.1 %) |
| `SD_LEVEL1` | 0.120 | **0.105** | 7-day not 8-day window; innovation sd 0.166 → 0.157; 24/24 `+1` outturns inside the 90 % band |
| `SD_OFFSET` | 0.100 | **0.105** | the bottom-up and top-down growth reads **straddle zero** again (+0.0096 vs +0.0048 is small, but the 4-week OLS is +0.066 while the 8-week is −0.027); `+2`/`+3` 90 % coverage is 86 %/85 % |
| regime mixture | 0.27 control / 0.25 expansion | **0.25 control / 0.28 expansion** | 8th province affected (16 Oct); violence escalating (Bafwasende, Beni); 50 pending North Kivu safe burials; the decline stopped |
| `P_BACKLOG` | 0.08/week | **0.09/week** | the 50 pending North Kivu safe burials are an explicit, quantified deferred-ascertainment pool; Bafwasende investigations blocked; provincial reporting completeness worsening |
| interval calibration | CAL50 = 1.0769 (68 pairs, 44.1 %) | **CAL50 = 1.0250** (84 pairs, 47.6 %) | re-derived, half-applied |
| cum cases at 2026-11-01 | 10 329 (90 % 9 827–11 159) [its +3] | **10 552** (10 196–11 094) [+2] | +223 (+2.2 %) |
| cum cases at 2026-11-08 | 10 750 (90 % 10 044–12 017) [its +4] | **11 065** (10 479–12 031) [+3] | +315 (+2.9 %) |
| cum deaths at 2026-11-08 | 5 208 (90 % 4 873–5 801) [its +4] | **5 323** (5 056–5 756) [+3] | +115 (+2.2 %) |

**The one method change, and why it is not results-driven.** Last run pooled the four daily
Poisson-GLM windows by an unweighted mean and the four weekly OLS windows by inverse variance.
This run pools **both** families by inverse variance (the GLM standard errors are quasi-Poisson,
scaled by the fitted dispersion). The reason is visible in the fit table: the GLM dispersion rose
from 1.8–2.2 to **2.20 / 3.06 / 3.14 / 3.72**, and **three of the four GLM windows (21, 28, 35
days) now begin inside the 2026-09-27 trough week**, so they read trough-recovery as trend. The
previous run flagged exactly this hazard for its own 21-day window ("a window that begins in the
09-26 trough reads as growth. That is exactly why no single window is used") but then gave all
four equal weight. Weighting the two families the same way is the symmetric fix. The script
prints both numbers so the effect is visible: the unweighted mean would be **+0.0354**, the
inverse-variance blend is **+0.0160**, and `g_top` would have been **+0.0145** instead of
+0.0048 — i.e. the change *lowers* this run's central path, which is the opposite of what a
results-driven change would do if the aim were to chase the recent up-weeks.

---

## 7. Intervention effects inside the window — assessed, not assumed

**Pharmaceutical: no population-level effect is possible inside these four weeks, and none is
modelled.** From `pharma_summary.json` and `context_summary.json` at the cutoff:

- Vaccination is **frontline-provider and compassionate only**, not population ring vaccination.
  Ituri's suspension (from 30 September) **ended on 12 October** after 5 900 Ervebo doses arrived
  from the national programme; cumulative provincial coverage then ran 938 (12 Oct) → 1 007
  (13 Oct) → 1 033 (14 Oct) → 1 120 (15 Oct). Haut-Uélé reached 503 of 1 060 pre-registered
  providers by 15 October. A **new campaign launched in Beni (North Kivu) on 16 October**, with
  62 vaccinated on day one, 192 by 17 October and **322 by 18 October against a target of 7 105
  (4.5 %)**, constrained by a lack of vehicles, tents and transport devices. Bas-Uélé's stock
  remained exhausted at 1 500 of a 13 202 target with non-operational ultra-cold-chain units.
  A few thousand frontline providers vaccinated cannot move a national series running at ~486
  confirmed cases a week across 66 affected health zones inside four weeks.
- Investigational treatment and prophylaxis remain at trial scale: in Tshopo the cumulative
  number of **confirmed cases** who had received experimental treatment went 41 (14 Oct) → 42
  (16 Oct) → **44 (17 Oct)**, against a national death series running at ~221/week. Trials
  continue in Ituri and the Ervebo/BDBV efficacy research resumed with the vaccination.
- **Net: `PSI0` and the case path carry no pharmaceutical adjustment.** The only place these
  enter is the small upward tilt of `P_CONTROL`'s justification.

**Non-pharmaceutical: real, incremental, and already inside the realised trend.** Diagnostic
capacity stands at 26 active laboratories with >4 700 samples/day capacity; throughput rose
7.9 %/day in the anchor week; Ituri's treatment and transit centres eased to 34–41 % occupancy
and North Kivu's to ~85 % (from 95.8 % a week earlier); CTE construction continues at Buta
(Bas-Uélé); vaccines were deployed to three Tshopo health zones; facility score-card assessments
and decontamination rings continue in Haut-Uélé and Tshopo. These are capacity additions on a
weeks-to-months timescale, not step changes; they are embedded in the fitted trend and are the
main support for `P_CONTROL = 0.25`.

**Working against them, inside the window, and the support for `P_EXPANSION = 0.28`:**
**Nord-Ubangi became the eighth affected province on 16 October** (Wapinda health zone), with the
national health-zone denominator revised 167 → 178 and 66 affected; **violence against the
response escalated** — at Bafwasende (Tshopo) a body was forcibly taken from a Red Cross burial
team on 14 October and assaults and threats were still preventing the investigations around the
province's 65th–70th confirmed cases on 18 October, while in North Kivu decontamination teams
were attacked in the Butsili and Butanuka health areas of Beni and public order had to be
restored at a Beni medical centre on 18 October; **50 safe and dignified burials remained pending
in North Kivu for want of family agreement** on 14 October, a backlog far above the isolated
refusals recorded earlier in the month and a direct obstacle to post-mortem ascertainment;
response teams were refused access to a church at Isiro where alerts had been signalled (16–17
October) and the Wamba sub-coordination had to move into a resistance zone; transfers continued
to be refused at Ituri's crossings (50 % transferred on 17–18 October, 0 % on 13 October); five
refusals of transfer to the Butembo treatment centre were unresolved on 18 October; in Tshopo
the absence of families was blocking post-mortem swabs on 18 October; contact follow-up remained
fluctuating at ~77–82 %; and provincial reporting completeness deteriorated (§4).

**Net:** the control evidence is real but incremental, and the expansion evidence strengthened
this week in exactly the way that produces a fast upside (a new province, blocked investigations
in a growing periphery, and a quantified deferred-burial pool). The regime mixture is therefore
re-tilted toward expansion — `P_EXPANSION = 0.28` against `P_CONTROL = 0.25` — reversing last
run's tilt, with the expansion *magnitude* also the larger of the two
(`G_EXPANSION = +0.085` vs `G_CONTROL = −0.080`).

---

## 8. The central path

```
L0    = 486^0.88 × 463^0.12 = 483.2          [LEVEL_BLEND_PREV = 0.12]
```
checked in the script against the envelope of the 7/14/21/28-day trailing reads (454.8–486.0):
483.2 sits inside it, near the top. The blend is kept small because the medRxiv rolling-origin
evaluation of *this* outbreak found a recent-7-increment baseline the most accurate point
forecaster for confirmed cases, with optimal ensemble weight 0.8–0.9 on that baseline.

```
g_top = 0.5 × (weekly-OLS blend + daily-GLM blend) = 0.5 × (−0.0063 + 0.0160) = +0.0048 /week
g_cen = BOTTOM_UP_WEIGHT · g_bu + (1 − BOTTOM_UP_WEIGHT) · g_top
      = 0.45 · (+0.0096) + 0.55 · (+0.0048) = +0.0070 /week   (ratio 1.0070)
```

`BOTTOM_UP_WEIGHT = 0.45`, unchanged for the third run. It is barely load-bearing: the two reads
differ by only 0.005 log/week and agree in sign. It is kept below one-half because the bottom-up
gives half its weight to a single week's step in a series whose weekly log sd is 0.157, and
because one of its three weeks needs the 3 October pro-rata allocation; it is not cut further
because the decomposition closes exactly on all three national weekly totals.

**Damped trend**, `PHI = 0.85`, cumulative factors D = 1, 1.85, 2.5725, 3.1866. Because every
window is exactly one week, the central `new` equals the weekly rate at every horizon:

| step | rate = L₀·e^(g_cen·D) | window weeks | **central new cases** |
|---|---|---|---|
| +1 | 483.2 · e^(+0.0070) | 1.0000 | **486.6** |
| +2 | 483.2 · e^(+0.0130) | 1.0000 | **489.4** |
| +3 | 483.2 · e^(+0.0180) | 1.0000 | **491.9** |
| +4 | 483.2 · e^(+0.0223) | 1.0000 | **494.0** |

i.e. a weekly rate of 486 → 487 → 489 → 492 → 494, about **+0.7 %/week at +1 easing to
+0.4 %/week at +4** — a +1.6 % move in the weekly rate over the whole four-week window, which is
one tenth of a single week's innovation sd. **This is a flat forecast, not a growth forecast.**

**No turning point is imposed, and none is removed.** The 6- and 8-week OLS trends are negative
(−0.019, −0.027) and enter through `g_top`; the 4- and 5-week trends and three of four GLM
windows are positive and enter through the same blend; the 21-day-over-21-day comparison is
+0.14 %/week and the 14-day-over-14-day is +4.35 %/week, and they enter through `g_bu` and
through `SD_OFFSET`. The blend lands essentially on flat. Nothing in the evidence supports
either a collapse or a re-acceleration as the *central* case; both live in the regime mixture.

---

## 9. Simulation — one joint predictive distribution

150 000 Monte-Carlo paths, seed 20261020. On each path the log weekly case rate at step *k* is

```
log rate_k = log L₀ + g_cen·D_k + lvl + offset·D_k + regime·(D_k − 1) + Σ_{j≤k} rw_j
```

so `new` and `cumulative` at all four horizons come from **one joint distribution**, and the CSV
reports its marginal quantiles. Deaths are generated on the same path from
`ψ_k · (0.7681·rate_k + 0.2319·rate_{k−1})` with their own one-per-path level shock and random
walk, then clamped path-wise to the CFR guard rail and forced non-decreasing, and `new` deaths
are taken as the realised clamped increments — so **cumulative = anchor + Σ new holds on every
path by construction**.

| component | parameter | value | what it rests on |
|---|---|---|---|
| step-1 log-level shock | `SD_LEVEL1` | **0.105** (↓ 0.120) | three consecutive weeks in 463–487; realised weekly log-innovation sd fell 0.166 → 0.157; the `+1` window is 7 days not 8; 24 of 24 scorable `+1` outturns inside the 90 % band. Consistency check, printed: √(0.105² + 0.145²) = **0.1790** against a realised innovation sd of 0.1569 — a ratio of **1.141**, i.e. the model is slightly wider than the raw innovation scale, which is right because it also carries level and growth uncertainty |
| per-step log random walk | `SD_RW` | 0.145 | Funk et al. 2019; the medRxiv evaluation of this outbreak reported recalibrated 80 % coverage of 80.0 % at 7 d and 76.9 % at 14 d, and **never evaluated 28 days** — our +4 is 28 days from the anchor |
| persistent growth offset | `SD_OFFSET` | **0.105** (↑ 0.100) | the 4-week OLS is +0.066 and the 8-week is −0.027; bottom-up +0.0096 vs top-down +0.0048; the plateau could break either way. Horizon-resolved 90 % coverage of the prior runs (86 % at +2, 85 % at +3, 83 % at +4) argues against cutting it |
| control regime, from +2 | `P_CONTROL`, `G_CONTROL` | **0.25**, −0.080/step | throughput +7.9 %, positivity −2.9 %; Ituri bed occupancy 34–41 %, North Kivu 85 % (from 95.8 %); 26 laboratories, >4 700 samples/day capacity; vaccination resumed in Ituri and launched in Beni; 8-week OLS −2.7 %/week; UK HSA notes "a general decrease" in Ituri |
| expansion regime, from +2 | `P_EXPANSION`, `G_EXPANSION` | **0.28**, +0.085/step | Nord-Ubangi the 8th affected province (16 Oct); Haut-Uélé 24 → 32/week; "Other" 12 → 16; violence blocking investigations at Bafwasende and Beni; 50 pending North Kivu safe burials; transfers refused at Ituri crossings and Butembo; contact follow-up 77–82 % and fluctuating; reporting completeness deteriorating; 14-day over 14-day **+4.35 %/week** |
| observation noise | `NB_SIZE_CASES` / `_DEATHS` | 100 / 150 | fitted daily quasi-Poisson dispersion 2.2–3.7 implies ~8–10 % weekly CV; 100 / 150 give ~10.0 % / 10.7 % |
| ψ′ spread / walk / drift | `PSI_SPREAD`, `PSI_WALK`, `PSI_DRIFT` | 0.065 / 0.040 / **−0.00537 (computed)** | realised ψ′ spans 0.4462–0.4973 over five weeks (log sd ≈ 0.042); the model is deliberately wider because ψ′ rests on five points and the community-death share moved 6 points in one week. The drift is derived in §5.3, not chosen |
| backlog dump | `P_BACKLOG`, `BACKLOG_MEDIAN`, `BACKLOG_LOGSD`, `BACKLOG_DEATH_FRAC` | **0.09**/week, 110 cases, 0.55, 0.60 deaths per dumped case | one documented dump in ~22 weeks = 0.045 base, raised for the **50 pending North Kivu safe burials**, the blocked Bafwasende investigations, and worsening provincial reporting completeness. The dump carries deaths at 0.60 per case because the 2026-07-22 dump did (236/369 = 0.64) — retrospective case-finding here is dominated by post-mortem confirmations |
| CFR guard rail | `CFR_LO`, `CFR_HI` | 0.43, 0.57 | applied **path-wise**; cumulative deaths are also forced non-decreasing, so no path implies an impossible CFR |
| empirical recalibration | `CAL50`, `CAL_APPLY` | 1.0250, half-applied | observed 50 % coverage of 47.6 % over 84 pairs (PLOS CB 2022 recalibration) |

**Dependence between horizons.** Four components are drawn **once per path** and are what make
the cumulative bands widen faster than the `new` bands: the step-1 level shock (carried to all
four steps), the growth offset (weight `D_k`), the regime (weight `D_k − 1`, active from +2) and
the ψ level shock. Only the two random walks and the observation noise are fresh each step, and
the random walks accumulate. The result is strong positive dependence across horizons, which is
the epidemiologically honest structure: if the plateau is in fact breaking upward, it is broken
upward at *every* horizon rather than being re-drawn each week. It is also what makes the `+1`
cumulative quantiles exactly equal to anchor + the `+1` `new` quantiles while the later
cumulative quantiles are *not* the sum of the `new` quantiles.

**Where named scenarios land in the +4 cumulative-case distribution** (computed and printed by
the script):

| scenario | +4 cumulative cases | percentile |
|---|---|---|
| decisive control turn, −12 %/week sustained | 10 979 | **13.8 %** |
| `g_top` held undamped (+0.48 %/week) | 11 520 | **46.2 %** |
| flat at the anchor week (486/week) | 11 496 | **44.7 %** |
| sustained expansion +8.5 %/week | 11 945 | **69.1 %** |
| North-Kivu/periphery-led re-acceleration +15 %/week | 12 343 | **83.2 %** |

Every scenario with real support in §4–§7 sits inside the 80 % band, and the two that would
require a change of regime sit near its edges.

**Why the widths change as they do across horizons.** At +1 the uncertainty is the level, one
random-walk step and observation noise, over a window that is exactly one week — so the `+1`
bands are tighter than last run's both relatively and absolutely. From +2 the growth offset and
the regime bite with weight `D_k` and the random walk accumulates as √k, so the bands widen
steadily: the 90 % band on `new` cases runs **327–742 at +1** (−34 %/+50 % of the median),
284–861 at +2, 248–994 at +3 and **220–1 133 at +4** (−57 %/+123 %). For `cumulative` the
widening is faster still, because a path that is high at +2 is high at +3 and +4 and those errors
add: **9 879–10 294 at +1 (−1.7 %/+2.5 %)** opens to **10 730–13 106 at +4 (−7.4 %/+13.2 %)**.
The +4 band is deliberately wide: it is 28 days from the anchor, and the medRxiv rolling-origin
study of this outbreak was unable to evaluate any model at that range at all.

---

## 10. Results

`forecasts/numbers/2026-10-20_full.csv` — 16 rows. Medians and three of the nine bands:

**Cases**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (7 d) | 2026-10-25 | 327 | 417 | **494** | 584 | 742 |
| new | +2 | 2026-11-01 | 284 | 396 | **499** | 626 | 861 |
| new | +3 | 2026-11-08 | 248 | 378 | **505** | 670 | 994 |
| new | +4 | 2026-11-15 | 220 | 361 | **509** | 709 | 1 133 |
| cumulative | +1 | 2026-10-25 | 9 879 | 9 969 | **10 046** | 10 136 | 10 294 |
| cumulative | +2 | 2026-11-01 | 10 196 | 10 388 | **10 552** | 10 748 | 11 094 |
| cumulative | +3 | 2026-11-08 | 10 479 | 10 787 | **11 065** | 11 404 | 12 031 |
| cumulative | +4 | 2026-11-15 | 10 730 | 11 170 | **11 583** | 12 100 | 13 106 |

**Deaths**

| type | horizon | date | lo90 | lo50 | **median** | hi50 | hi90 |
|---|---|---|---|---|---|---|---|
| new | +1 (7 d) | 2026-10-25 | 165 | 203 | **236** | 275 | 347 |
| new | +2 | 2026-11-01 | 139 | 191 | **238** | 295 | 402 |
| new | +3 | 2026-11-08 | 120 | 181 | **240** | 315 | 463 |
| new | +4 | 2026-11-15 | 105 | 171 | **240** | 333 | 525 |
| cumulative | +1 | 2026-10-25 | 4 767 | 4 805 | **4 838** | 4 877 | 4 949 |
| cumulative | +2 | 2026-11-01 | 4 920 | 5 006 | **5 080** | 5 167 | 5 322 |
| cumulative | +3 | 2026-11-08 | 5 056 | 5 198 | **5 323** | 5 476 | 5 756 |
| cumulative | +4 | 2026-11-15 | 5 179 | 5 380 | **5 566** | 5 802 | 6 252 |

Implied cumulative reported CFR at the medians: **48.16 % / 48.14 % / 48.11 % / 48.05 %**,
against 48.18 % at the anchor — the tiny fall is the Ituri mix drift of §5.3.

The published medians sit slightly above the central deterministic path (494 vs 486.6 at +1,
509 vs 494.0 at +4) because the predictive distribution is right-skewed: the backlog mixture adds
mass only on the upside, and the regime mixture is tilted to expansion from +2
(`P_EXPANSION` 0.28 > `P_CONTROL` 0.25, `|G_EXPANSION|` > `|G_CONTROL|`). That is deliberate and
is stated here so the gap between §8 and §10 is traceable.

---

## 11. Self-check

Run by the script and verified again by an independent reader of the written file:

- header matches `forecasts/numbers/2026-10-13_full.csv` byte-for-byte; **16 rows** + header;
  `country` = `DRC` on every row;
- all values are **non-negative integers** and every row is **ascending**
  `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90`;
- `days_from_anchor` equals `horizon_date − anchor_date` on every row (7, 14, 21, 28);
- `new` covers **7 days at every horizon**, including the +1 bridging interval;
- cumulative quantiles are **≥ anchor** (9 552 / 4 602) and **non-decreasing across horizons**
  quantile by quantile;
- `+1` cumulative = anchor + `+1` new **at every one of the 19 quantiles**, for both metrics;
- median CFR inside [43 %, 57 %] at every horizon;
- two consecutive runs of the script reproduce the CSV byte-for-byte.

## 12. Where the data were too thin for a defensible forecast

- **Province-level forecasts are not published.** The bottom-up decomposition rests on three
  weekly points per province, one of which needs a pro-rata allocation. It is used only to form
  one national growth number and the death mix; the provincial rates themselves are damped by
  half and the small components are forced flat. Nothing below the national level should be read
  out of this file.
- **The community-vs-CTE death split for 2026-10-03 is not published** and is pro-rated at its
  week's observed share. It affects `PSI_LAG_W` only through the 3-week table, not the 2-week
  pool that is actually used, so no CSV value turns on it.
- **Provincial incident CFRs are not published.** §5.3 uses *cumulative* provincial CFRs as
  proxies, which is why the drift is halved and capped.
- **28 days is beyond any evaluated horizon for this outbreak.** The medRxiv rolling-origin study
  could not evaluate 28-day forecasts at all. The `+4` band is deliberately the widest and should
  be read as a scenario envelope rather than a calibrated interval.
- **Nord-Ubangi has one week of data.** Its contribution sits inside the flat "Other" component
  and in `P_EXPANSION`; it is not separately projected.
- **The health-zone denominator changed (167 → 178) on 16 October.** Health-zone counts are
  therefore not comparable across that date and are used only qualitatively.
