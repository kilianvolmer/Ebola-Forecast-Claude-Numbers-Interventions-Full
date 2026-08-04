# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-08-04 · **current_week_ending** 2026-08-02 (epi week 31, Mon 27 Jul – Sun 2 Aug 2026)
**anchor_date** DRC **2026-08-02** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-08-04_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-08-04_nowcast_delay_model.py` (numpy seed 20260804)
**Prior run compared against** `forecasts/future_underreporting/2026-07-28_full.csv`,
`reasoning/2026-07-28_future-underreporting-full.md`

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly occurred
in epi week 31 (27 Jul – 2 Aug 2026), what share was missing from that week's report and what share
arrives as **late reports** in each of the following four weeks. It is **not** a four-week count
forecast, and it is **distinct from the permanent undercount** (cases/deaths never captured), which
is estimated separately in `forecasts/underreporting/`. The only bridge between the two is
`still_unreported_fraction` at horizon `+4` — the residual expected still to be missing after four
weeks, of which the permanent undercount is a subset.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: 2026-08-02`; INSP's 2 Aug report announces a first confirmed case in a further health zone (Lubero, North Kivu) "that raises the cumulative total to **51 affected health zones of 140**" across Ituri, North Kivu, Haut‑Uélé, Tshopo and South Kivu; the epidemic curve shows "sustained transmission over weeks 26 to 31" |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. Africa CDC executive situation brief **No. 71** (reporting date 27 Jul, published 28 Jul 2026) states Uganda's Ministry of Health **declared the outbreak over on 28 July 2026**; briefs No. 74/75/76 (30, 31 Jul, 1 Aug) repeat it and say the country's figures (20 confirmed cases, 2 deaths, 18 recoveries, 1 district) are "retained only as historical cumulative totals for continental reporting", with no patient in isolation and no contact under follow-up |
| France | **excluded** | Single imported case, no local transmission (ALIMA intensive-care physician returning from Bunia, notified 24 Jun 2026, discharged 4 Jul); `status: silent` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt University Hospital); explicitly *not* in WHO's country summary table |

**Change of view vs the 2026-07-28 run.** Last week Uganda was `status: silent` (day 10 of the
42-day countdown) and was included as a formally affected country. It is now `ended`. On a strict
reading of the inclusion rule ("countries with active/ongoing reported transmission") Uganda would
now be **excluded**. It is retained here (a) because the standing task scope names it, (b) because
the declaration fell *inside* EW31 (Uganda was still in countdown for the first two days of the
cohort week), and (c) so the run stays comparable with the prior one. Its EW31 true cohort is
**almost certainly zero**, so its figures are explicitly **conditional**: *if* a case or death had
truly occurred in Uganda in EW31 (i.e. a re-introduction), what share would be missing from that
week's Ugandan reporting and how fast would it fill in? Implied late counts for Uganda are ≈0.
Readers wanting an active-transmission-only answer should use the DRC rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-08-02** (73 rows). At the anchor: **3 802 confirmed cases, 1 707 confirmed
  deaths** (crude confirmed CFR 44.9 %), 727 recovered, 275 validated suspects on the day, 707
  suspects in isolation, 14 466 contacts seen in the previous 24 h.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  latest 2026-08-01) with an **INSP fallback for 2026-08-02**: SitRep **n°80**,
  <https://insp.cd/sitrep-n080-mve-b_02-08-2026/> (PDF
  `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVE_RDC_N_080_02-08-2026.pdf`); further gap
  fallbacks for 2026-07-24 (n°71), 2026-07-21 (n°68), 2026-07-14 (n°61), 2026-07-12 (n°59).
  *The `national_cumulative_suspected_deaths` column stops at 2026-07-11 and is unusable.*
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**, 66 rows,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` and `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`,
  `dashboard_updated_relative: "Updated 7 days ago"`).
* `data/processed/outdated_INSP_reports.csv` — three INSP situation reports superseded **in place**
  (n°18 of 1 Jun, n°49 of 2 Jul, and the 19 May report), i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`, `report_history`
running through **2026-08-03** (sources inside: INSP, WHO AFRO, Africa CDC).

**Data-quality notes carried over and re-verified this run.** `national_suspected_cases_under_investigation`
is *not* a suspect count — it is *contacts seen in the last 24 h*: 13 988 on 1 Aug and 14 466 on
2 Aug reproduce exactly the national contact-follow-up numerators in the context summary
(13 988 / 17 472 = 80.1 % and 14 466 / 18 276 = 79.2 %). `national_cumulative_suspected_cases` is a
**daily** validated-suspect count (321 on 27 Jul, 374 on 30 Jul, 321 on 31 Jul, 227 on 1 Aug, 275 on
2 Aug — matching the summary text verbatim). Both are used with the corrected meaning.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The single most important new fact: WHO has now **quantified** the batch channel

`context_summary.json` (WHO weekly external situation report **11**, data as of 26 Jul 2026):

> "of the **839** additional confirmed cases and **470** additional confirmed deaths reported since
> 19 July 2026, **272 cases and 174 deaths were identified through retrospective data reconciliation
> (batch reporting)** and therefore do not necessarily represent new infections or deaths that
> occurred during the reporting period, while the shaded area of the most recent epidemiological
> week of its curve again marks the data as incomplete because of reporting delays."

The 839/470 reconcile **exactly** with the in-repo INSP daily series (2026-07-19 → 2026-07-26:
2 423→3 262 cases, 967→1 437 deaths), so WHO and INSP agree on the matching dates; WHO is the more
authoritative source for the *decomposition* and is used for it.

**Calibration of last week's method against this.** The 2026-07-28 run estimated the 22 Jul
harmonisation excess with the Nowcast-It running-median rule (replace the spike by the running
median of the previous three data points): cases 369 − median(79, 50, 63) = 369 − 63 = **306**;
deaths 236 − median(37, 32, 34) = 236 − 34 = **202**. WHO's authoritative figures are **272** and
**174** — the rule overstated the excess by **12.5 %** (cases) and **16.1 %** (deaths). The rule is
therefore a good but slightly high approximation; **WHO's figures replace it throughout this run.**

### 3.2 EW31: report-date increments, and the absence of a dump

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch | de-batched (routine) cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-06-28 | 6 | +226 | +93 | — | — | — |
| 2026-07-05 | 8 | +350 | +161 | — | — | — |
| 2026-07-12 | 7 | +339 | +198 | — | — | — |
| 2026-07-19 | 7 | +460 | +248 | — | — | — |
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | 272 / 174 (WHO) | **567** | **296** |
| **2026-08-02 (EW31)** | 7 | **+540** | **+270** | ≈5 / ≈31 (INSP, §3.3) | **535** | **239** |

Daily increments inside EW31 (27 Jul +98/+50; 27→30 Jul +245/+100 over 3 days = 81.7/33.3 per day;
31 Jul +69/+34; 1 Aug +74/+36; 2 Aug +54/+50). Applying the Nowcast-It running-median rule to each
EW31 point flags **no case dump at all** (every daily case rate falls at or below the running median
of the previous three) and a **death** excess of only ≈24 units, concentrated on 27 Jul (+5) and
2 Aug (+16).

Two consequences:

1. **The de-batched (routine) weekly flow has flattened**: 567 → 535 cases (×0.94) and 296 → 239
   deaths (×0.81). The 2026-07-28 run assumed continued growth **G ≈ 1.20**; that is now falsified
   for the report-date series and the implied-count arithmetic below uses **G ∈ [0.90, 1.15]**,
   central 1.00. (This changes the implied *counts*, not the *fractions*.)
2. **The batch channel is quiet and therefore loaded.** EW31's report contains essentially no batch
   reports for cases (0.9 % of the week's total) against 32.4 % in EW30. The Ituri and North Kivu
   provincial databases were harmonised on 22 Jul; divergence has been re-accumulating for ~1.5
   weeks and the first small corrections have already appeared (§3.3). The next full harmonisation
   is due inside the +1…+3 window on the observed cadence (16 Jun → ~5 Jul → 22 Jul ≈ every 2–2.5
   weeks), which is why the harmonisation-channel delay is centred there.

### 3.3 Retrospective revisions observed *inside* EW31 (the batch channel, in miniature)

All from `context_summary.json` (INSP daily reports, 26 Jul – 2 Aug 2026):

* **26 Jul** — North Kivu death harmonisation: **−2** deaths (Katwa). *(EW30)*
* **27 Jul** — "a further harmonisation of the number of deaths by health zone in North Kivu …
  **adding 11 deaths** to the province's cumulative total".
* **30 Jul** — "the **seven Haut-Uele deaths** reported as under harmonisation in the previous report
  were integrated into the cumulative totals, taking the province to 53 confirmed cases and 28
  deaths"; Tshopo's fifth affected health zone (Wanie-Rukula, case confirmed 29 Jul) **left out of
  the cumulative counts pending harmonisation**.
* **2 Aug** — North Kivu's "retained provincial cumulative (414 confirmed cases and 285 deaths)
  diverges from a simple carry-forward (418 cases and 271 deaths) because of retrospective
  reclassifications … mainly at Katwa (**+6 cases and +14 deaths**) and Butembo (**−1 case and +2
  deaths**), so the cumulative death count advanced by 23 units although only 14 confirmed deaths
  were recorded in the 24 hours … **the remaining nine being earlier deaths attached
  retrospectively**"; **Haut-Uélé's retrospective harmonisation raised its cumulative deaths from 30
  to 34**.

Documented EW31 retrospective additions: **cases ≈ +5**, **deaths ≈ +11 + 7 + 9 + 4 = +31** (the
independent running-median estimate of ≈24 deaths brackets this). Deaths therefore backfill through
this channel **far more** than cases — 11.5 % of EW31's reported deaths against 0.9 % of its cases —
exactly as INSP's standing footnote since 25 May predicts ("deaths among confirmed cases are
underestimated because diagnostic confirmation is late").

### 3.4 The batch-channel weight `q` (share of a cohort that arrives only by harmonisation)

Accrual-window method, using WHO's 272 / 174 as the excess and the in-repo cumulative series for
the on-time flow up to 21 Jul:

| accrual window → 21 Jul | on-time cases | q_cases | on-time deaths | q_deaths |
|---|---|---|---|---|
| from 10 Jul (1.6 wk) | 663 | 0.291 | 361 | 0.325 |
| from 5 Jul (2.3 wk) | 912 | 0.230 | 512 | 0.254 |
| from 23 Jun (4.0 wk) | 1 418 | 0.161 | 742 | 0.190 |
| from 14 Jun (5.3 wk) | 1 728 | 0.136 | 841 | 0.171 |

Direct "share of a week's reports that are batch" estimates:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = **0.009** | 31/270 = **0.115** |
| EW30+EW31 pooled | 277/1 379 = **0.201** | 203/740 = **0.274** |
| EW28–EW31 pooled (4 wk, 6 Jul – 2 Aug) | 277/2 178 = **0.127** | 203/1 186 = **0.171** |

The pooled 2-week figure is biased **up** (it contains the whole dump but only two weeks of
denominator); the 4-week figure and the 4–5-week accrual windows are biased **down** (the 22 Jul
dump did not accrue over 4–5 weeks, because a partial reconciliation had already occurred around
5 Jul). Taking the middle of that bracket and widening:

**`q_cases ~ U(0.12, 0.26)`** (central 0.19) and **`q_deaths ~ U(0.16, 0.32)`** (central 0.24).
This is an **upward revision** from the prior run (0.10–0.22 and 0.14–0.28), justified by WHO's
authoritative quantification and by the evidence that the harmonisation cadence is ~2–2.5 weeks
rather than 4–6 weeks.

### 3.5 Onset-vs-report gap: the routine pipeline in EW31

**Faster than in EW30 (accelerants):**

* **Laboratory pending stock all but cleared.** North Kivu analyses still under way: 26 (30 Jul) →
  44 (31 Jul) → **4** (1 Aug) → **5** (2 Aug). South Kivu: "**94 % of its samples being analysed
  within a day of collection**" (2 Aug). Haut-Uélé cleared its own backlog on 1 Aug ("received nine
  samples but **analysed 19 including backlog**").
* **Testing scale-up with falling positivity** — Ituri samples documented in the collection network
  186 (26 Jul) → 206 (27 Jul) → 241 (30 Jul) → 238 (31 Jul) → **290** (1 Aug) → 210 (2 Aug), while
  apparent positivity fell to 28.4 → 42.2 → 25.7 → 27.1 → **23.1** → 25.2 %, against **32.9–51.3 %**
  in EW30 (WHO: 37.9–63.3 %). Positivity down ~40 % on ~25 % more samples = a genuinely widening net.
* **19 diagnostic laboratories and testing units** operational across the five provinces plus INRB
  Kinshasa and INRB-Goma (WHO, 26/29 Jul) against 16 on 19 Jul; 54 deployed laboratory experts;
  6 RadiOne machines received for Wamba, Boma Mangbetu, Rungu (2 Aug).
* **24-h alert investigation recovering** — national 82.7 % (26 Jul), 80.1 % (27 Jul), 84.1 % (30 Jul),
  78.7 % (31 Jul), **87.2 %** (1 Aug), **92.0 %** (2 Aug), the best in weeks; Haut-Uélé went from
  **0.0 %** on 26 Jul to 100 % on 27, 30 and 31 Jul.
* **Suspect-resolution time shortened.** Mean stock of suspects in isolation over EW31 =
  (733+748+760+690+707)/5 = 727.6 against mean 303.6 validated suspects/day → **2.40 days** mean
  residence before resolution, against 2.61 days in EW30.
* Contact follow-up rose in Ituri to 83.4 % (1 Aug) and 82.1 % (2 Aug) from 75.6 % on 26 Jul.

**Slower (drags):**

* **Post-mortem detection increased.** Community deaths as a share of validated suspects: 33.6 %
  (108/321, 27 Jul), 25.1 % (94/374, 30 Jul), 40.8 % (131/321, 31 Jul), 33.9 % (77/227, 1 Aug),
  **44.7 % (123/275, 2 Aug — the highest since mid-July)**. For that third-to-half of ascertained
  events, onset→detection ≈ onset→death (≈7–10 days), which is the dominant term in the routine delay.
* **Proximity laboratories still missing** at Rwampara, Fataki, Bambu-mine, Boga and Mambasa — an
  INSP ranked challenge in every EW31 report with the stated impact "**long confirmation delays and
  undetected transmission**"; only **1 of Haut-Uélé's 13** planned laboratories is operational (Isiro).
* **Whole provinces blank on individual days.** Haut-Uélé "presented no alert-management slide" on
  1 and 2 Aug, so "the national alert total covers only four provinces" and then "only three";
  **Tshopo transmitted no deck at all for 2 August** and reported nothing on 31 Jul; South Kivu
  transmitted no provincial report for 30 Jul. North Kivu's alert reporting covered only **25 of its
  34 health zones (73.5 %)** on 2 Aug.
* **Ituri still the weakest investigator** — 66.6 % (27 Jul), 70.0 % (30 Jul), 76.8 % (31 Jul),
  86.1 % (1 Aug), 81.5 % (2 Aug), the last "recalculated against the 84 % announced by the province,
  on a provincial table whose internal sums do not balance (a 9-alert discrepancy)". INSP itself
  notes "the recovery of the investigation rate rests on a **reduced alert volume**".
* **Contact tracing far below the 95 % threshold** — 79.2 % nationally on 2 Aug, with **Kambala, Logo
  and Damas health zones having no contact listed at all although they count cumulative cases**, and
  North Kivu recording 152 contacts lost to follow-up and 915 never seen.
* **Onset dates are structurally missing.** INSP's published analyses for 27 Jul "still rest on
  partial extracts of the DHIS2 tracker: its notification-week epidemic curve covers **2 931 of the
  3 360** confirmed cases, its **symptom-onset curve 2 567** cases … and its **mortality pyramid 864
  of the confirmed deaths**" — i.e. only **76.4 %** of confirmed cases have a usable onset date and
  only **58.1 %** of confirmed deaths appear in the mortality analysis. An event with no onset date
  cannot enter its onset week until the date is filled in.
* An **escaped case was recovered at Pawa** (2 Aug); Haut-Uélé's patient movement does not balance
  (45 expected against 31 reported, nine suspects discharged without justification at Boma Mangbetu).

**Both institutions flag the current week as incomplete.** INSP repeats in every EW31 report that
"the fluctuations of an epidemic curve showing sustained transmission over weeks 26 to 31 must be
interpreted with caution because of notification delays and the progressive consolidation of the
data", with "the most recent week of its symptom-onset curve … shaded as potentially incomplete";
WHO shades the most recent epidemiological week of its curve as incomplete because of reporting delays.

### 3.6 Uganda: what changed, and matching-date reconciliation

Reconciling WHO (authoritative) against the national dashboard on matching dates, from the summaries
and `numerical_data_uganda_cases.csv`:

| matching date | WHO confirmed | dashboard confirmed | gap |
|---|---|---|---|
| 30 May 2026 | 11 (of 12 cases; 1 probable) | 9 | **2/11 = 18.2 %**, closed by 2 Jun (≤3 days) |
| 7 Jun 2026 | 19 (of 20; 1 probable) | 19 | 0 |
| 21 Jun 2026 | 20 (of 21; 1 probable) | 20 | 0 |
| 26 Jul 2026 (WHO ESR 11) | 20 confirmed, 2 confirmed deaths (+1 probable each) | 20, 2 | 0 |

So in Uganda's **active** phase publication lag cost ~18 % of the cohort at one point and closed
within ~3 days; at weekly granularity the dashboard matched WHO exactly. One probable case
(1/21 ≈ 4.8 %) has never been reclassified — a small permanent residual, not backfill.

What has changed is **detection and publication cadence**, not accuracy:

* Outbreak **declared over 28 July 2026**; response demobilised — 0 contacts under follow-up since
  13 Jul (all 831 completed 21 days), 0 patients in isolation, 0 current admissions, figures
  "retained only as historical cumulative totals".
* Surveillance is now passive/residual: cumulative 604 alerts of which 594 verified, 2 482 persons
  tested (cumulative positivity 0.81 %), 5 465 travellers screened, 2 105 inbound / 1 714 outbound.
* Diagnostics remain good: four operational laboratories including mobile labs at Bwera (Kasese) and
  Arua City, backed by CERSL Wandegeya and UVRI Entebbe, on an integrated national sample-transport
  network with **turnaround under 24 h**.
* **Publication has slowed to weekly and is demonstrably carried forward**: the snapshot rows for
  2026-07-21 and 2026-07-28 in `numerical_data_uganda_numerical_values.csv` are **identical in every
  one of the 15 fields**, and the metadata says `dashboard_as_of_date: 2026-07-28`,
  "Updated 7 days ago". The Ugandan anchor is thus **5 days before** the week end.
* The documented misdiagnosis pathway (case 2 "was treated for suspected malaria before travelling
  to Uganda for further care") lengthens onset→suspicion for a fresh, unlinked re-introduction, and
  WHO/Africa CDC both keep Uganda at high risk of reintroduction along the Ariwara–Aru–Mahagi,
  Bunia–Nizi–Mahagi, Bunia–Tchomia and Beni–Kasindi corridors.

Net: a re-introduction occurring in EW31 would be **detected more slowly** than during the active
phase and **published later**, but once confirmed there is no DRC-style harmonisation channel.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference (symptom-onset)
week and columns = reporting delay, and the delay PMF is applied to the right-truncated most recent
row (§6, refs 1–2). Because DRC and Uganda publish **report-date cumulative counts** and no public
reporting triangle, the delay PMF is specified **parametrically** from §3 plus published EVD
benchmarks (§6, refs 3–5, 7–8) and propagated by Monte Carlo over parameter uncertainty
(200 000 draws in 400 parameter replicates; `numpy` seed 20260804).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW31):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 7)  -> dashboard publication cadence (now weekly)
```

Present in EW31's report iff `j + D ≤ 6` (the report of Sun 2 Aug); present by the end of horizon
week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published `still_unreported`
medians are re-derived from the *3-dp-rounded* medians of `u0` and `l_k` so that they hold exactly
at the published precision too.

### Priors

| | m (days) | s | q | harm. delay (days) | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(4.5, 8.0) | U(0.65, 0.95) | U(0.12, 0.26) | U(10, 38) | U(0.15, 0.42) | — |
| DRC deaths | U(6.5, 11.0) | U(0.75, 1.05) | U(0.16, 0.32) | U(10, 38) | U(0.09, 0.30) | — |
| Uganda cases | U(5.0, 13.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 7) |
| Uganda deaths | U(7.0, 15.5) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 7) |

**Changes from the 2026-07-28 run, and why**

| parameter | 2026-07-28 | 2026-08-04 | reason |
|---|---|---|---|
| DRC cases `m` | U(5.0, 9.0) | **U(4.5, 8.0)** | lab pending stock ≈0 at week end, 19 labs, positivity down 40 % on 25 % more samples, suspect residence 2.61→2.40 d, 24-h alert investigation up to 92 % |
| DRC deaths `m` | U(7.0, 11.5) | **U(6.5, 11.0)** | same accelerants, but partly offset by the community-death share rising to 44.7 % |
| DRC `q` | 0.10–0.22 / 0.14–0.28 | **0.12–0.26 / 0.16–0.32** | WHO's authoritative 272/174; harmonisation cadence ~2–2.5 wk, not 4–6 wk; EW31's continuing retrospective death attachments |
| harm. delay | U(14, 42) | **U(10, 38)** | observed cadence 16 Jun → ~5 Jul → 22 Jul, and small corrections now landing weekly (26/27 Jul, 30 Jul, 2 Aug) |
| DRC cases `p_perm` | U(0.08, 0.30) | **U(0.15, 0.42)** | aligned with the companion permanent-undercount run (DRC cases 0.451, 90 % 0.289–0.611), shifted down for the better current system |
| DRC deaths `p_perm` | U(0.10, 0.32) | **U(0.09, 0.30)** | **ordering corrected**: the companion run has deaths ascertained *better* than cases (0.273 vs 0.451); last week's priors had it backwards |
| Uganda `m`, `pub`, `p_perm` | m U(4.5,12)/U(6,13.5); pub U(0,3) | **m U(5.0,13.0)/U(7.0,15.5); pub U(0,7)**; `p_perm` up | outbreak declared over 28 Jul, response demobilised, dashboard now weekly and demonstrably carried forward 21→28 Jul |
| growth `G` (implied counts only) | 1.10–1.30, central 1.20 | **0.90–1.15, central 1.00** | de-batched routine flow 567→535 cases (×0.94), 296→239 deaths (×0.81) |

**Anchoring of `m`.** With m = 6.25 and s = 0.80 the DRC case delay has mean 6.25·e^{0.32} = **8.6
days**; with m = 8.75, s = 0.90 the death delay has mean **13.1 days**. These straddle the North
Kivu 2018–19 benchmark **mean 11.6 days (95 % CI 11.3–11.9)** (ref 3): cases faster than 2018–19
because this response has 19 decentralised laboratories and 18 276 contacts listed, deaths slower
because attribution requires the case to be confirmed first and community deaths need a post-mortem
swab. The *shape* — a long, shrinking tail rather than a fixed delay — follows ref 4 (mean delay
fell 81.1 %, from 17.4 weeks to 3.3 weeks, over the first five months of the 2018–19 epidemic);
this outbreak is ~12 weeks old. Ref 8 shows the **alert** step is not normally binding when the
system works (median alert→team arrival 11 min, 96.6 % of alerts investigated within 2 h), which is
why Ituri's 66–86 % 24-h investigation rate and the blank Haut-Uélé/Tshopo days are treated as
genuine degradation rather than background.
*Not used this run:* the 6.0-day median alert→confirmed-report figure the prior run took from an
indexed abstract of ref 5 could **not** be verified against the article this run (paywalled), so it
was dropped as an anchor rather than repeated.

**`p_perm` is not the object of this estimate.** It enters only so that `still_unreported_+4` is a
proper bridge, and is given a wide, right-shifted prior on independent in-repo evidence that
permanent loss for a *current-week* cohort is material: Ituri apparent positivity still 23–27 %
(WHO 37.9–63.3 %); 44.7 % of validated suspects on 2 Aug detected only as community deaths; three
Ituri health zones with cumulative cases and **no contact listed at all**; 915 North Kivu contacts
never seen; an escaped case recovered at Pawa; and the precedent of the Mongbwalu retrospective
review, which surfaced community deaths never notified at all.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.883** (0.816–0.927) | 0.290 | 0.131 | 0.066 | 0.048 | **0.348** (0.219–0.448) |
| DRC | deaths | **0.911** (0.862–0.946) | 0.257 | 0.171 | 0.108 | 0.079 | **0.296** (0.196–0.381) |
| Uganda | cases | **0.979** (0.944–0.995) | 0.247 | 0.281 | 0.142 | 0.071 | **0.238** (0.113–0.326) |
| Uganda | deaths | **0.983** (0.958–0.995) | 0.211 | 0.275 | 0.165 | 0.092 | **0.240** (0.114–0.324) |

Horizon week-endings: +1 = 2026-08-09, +2 = 2026-08-16, +3 = 2026-08-23, +4 = 2026-08-30.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | 32.8 % | 47.7 % | 60.6 % | 0.348 |
| DRC deaths | 28.2 % | 47.0 % | 67.5 % | 0.296 |
| Uganda cases | 25.2 % | 54.0 % | 75.7 % | 0.238 |
| Uganda deaths | 21.5 % | 49.4 % | 75.6 % | 0.240 |

* **DRC cases** recover fastest in the first week (the routine lab pipeline is now short) but leave
  the **largest residual**, because the missing tail is dominated by cases that are never confirmed
  at all — mild and moderate illness in a system where a third to a half of ascertained events are
  found only at death.
* **DRC deaths** drag in +1 and +2 (death attribution needs the case confirmed first, community
  deaths need a post-mortem swab, and retrospective attachment runs on the harmonisation cycle) but
  end up **more complete** at +4 than cases. That ordering is new this run and is now consistent
  with the companion permanent-undercount estimate (deaths 0.273 vs cases 0.451).
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2` exceeds
  `late_+1`: a re-introduction with onset mid-EW31 would be confirmed around day 9–14 and then wait
  for the next weekly dashboard refresh, landing in week +2 more often than in +1.

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset weeks. Under
exponential growth `G` of the true occurrence cohort, `R_W = I_W · Σ_k w_k/G^k` with `w_0 = 1−u0`,
`w_k = l_k` and a `>+4`-week tail `(1−p_perm) − Σ_{k≤4} w_k` placed at an effective lag of 5.5 weeks.
The steady-state weekly *report-date* total is taken as the mean de-batched routine flow of EW30 and
EW31 divided by `(1−q)`: cases (567+535)/2 = 551 → 551/0.81 = **680**/week; deaths (296+239)/2 = 268
→ 268/0.76 = **353**/week. (Cross-check: the observed EW30+EW31 average is (839+540)/2 = **690**
cases and (470+270)/2 = **370** deaths — within 1.5 % and 4.6 % respectively.)

| G | true EW31 cases | in EW31's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.90 | 776 | 91 | 415 | 270 |
| **1.00** | **951** | **111** | **509** | **331** |
| 1.15 | 1 197 | 140 | 640 | 417 |

| G | true EW31 deaths | in EW31's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.90 | 341 | 30 | 210 | 101 |
| **1.00** | **438** | **39** | **269** | **130** |
| 1.15 | 583 | 52 | 359 | 173 |

So roughly **420–640 EW31 cases and 210–360 EW31 deaths are expected to arrive as late reports
during 3 Aug – 30 Aug 2026** — mostly as ordinary daily confirmations belonging to earlier onset,
plus at least one further Ituri/North Kivu provincial-database harmonisation of the 22 July type
(due on the observed cadence inside +1…+3). Uganda: implied late counts ≈ 0, the cohort being almost
certainly empty. The implied EW31 deaths/cases ratio of 438/951 = 46 % is high but tracks the
reported series (EW31 raw 270/540 = 50 %; cumulative confirmed CFR 1 707/3 802 = 44.9 %); the excess
is the signature of post-mortem-dominated ascertainment, i.e. of the *permanent* case undercount,
not of backfill.

### Retrospective check of the 2026-07-28 forecast

The prior run's own EW30 predictions can now be partially audited.

* **Batch excess (directly checkable): over-estimated.** Running-median rule 306 cases / 202 deaths
  vs WHO's 272 / 174 — high by 12.5 % / 16.1 %. Fixed by adopting WHO's figures.
* **Growth (directly checkable): over-estimated.** G = 1.20 assumed; the de-batched routine flow
  came in at ×0.94 (cases) and ×0.81 (deaths). Revised to 0.90–1.15.
* **Total EW31 report-date volume implied by last week's model+growth**: `1 172(0.127) + 977(0.317)
  + 814(0.141) + 678(0.082) + 565(0.055) ≈ 660` cases, plus a `>+4` tail of ≈40 (prior residual mass
  0.088 applied to the EW26-and-earlier cohorts) → **≈700**. Observed:
  **540** — an over-prediction of ~29 %, essentially all of it attributable to the growth
  assumption, not to the delay PMF. This run's steady-state figure of 680/week against an observed
  two-week average of 690 is within 1.5 %.
* **The `+1` late fraction itself is NOT directly checkable.** In report-date data a late report of
  an EW30 onset is indistinguishable from an on-time report of an EW31 onset, except when it comes
  through the batch channel and is labelled as such. This is a structural limitation, not an
  oversight, and it is the reason the delay PMF remains parametric.
* **Prior internal inconsistency corrected**: the prior priors made deaths *more* permanently missed
  than cases, contradicting the companion permanent-undercount run. Reversed this week.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.873 → **0.883** and the residual
  0.278 → **0.348** (bigger, slower batch channel and a higher `p_perm`); DRC deaths 0.917 → **0.911**
  with the residual 0.344 → **0.296** (faster laboratories, better-ordered `p_perm`).

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed **2026-08-04** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998v1.full>. Reporting-triangle +
   reverse-time-hazard nowcasting; empirical delay PMF `ĝ_x = n_{+x}/N_{+x}` ("the empirical
   conditional probability Pr(X=x|X≤x)"); stationarity assumed only "during the different smaller
   reporting periods, such as during the last 6–8 weeks", with a moving window `m` = **7 weeks**
   best for the 3 Mar 2019 DRC Ebola snapshot; **backlog dumps replaced by "the running median of
   the previous three data points"** — the rule applied in §3.1–3.2. Data "fills the upper
   triangular array of the matrix due to right-truncation".
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   (published 2025-08-17). Reporting triangle with rows = reference time, columns = delay;
   chain-ladder multiplication factors estimated from historical reporting patterns and applied to
   incomplete recent reference dates.
3. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; time-dependent reporting
   delay; nowcasting mostly covered future observations but failed "when the reported incidence
   abruptly changed over time" — the caveat that applies directly to §3.2's flattening.
4. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2)
   in September 2018** — basis for a long but shrinking tail.
5. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM 2019;381:373–83**
   — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for completeness only.* The
   6.0-day median alert-of-onset → confirmed-report figure used by the prior run **could not be
   verified this run** (paywalled; not present in indexed search results), so it was **not** used to
   anchor `m`.
6. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/>. Same reverse-time
   hazard adjustment; the authors **exclude the last weekly data point** because the reporting-delay
   uncertainty is greatest there — i.e. precisely the quantity estimated here.
7. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases"** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (arXiv 2405.08841); see also **"Estimating epidemiological delay distributions for infectious
   diseases"**, <https://www.medrxiv.org/content/10.1101/2024.01.12.24301247v1.full>. Censoring,
   right truncation and dynamical bias must be handled jointly — motivates the within-week uniform
   occurrence day and the growth-corrected count arithmetic in §5.
8. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg Infect
   Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. "The median time from
   alert transmission to the arrival of the investigation team on site was **11 minutes (IQR 10–15)**";
   "an investigation was initiated within 2 hours from the time of alert for **188 184 (96.6 %)**
   alerts"; of 194 768 alerts only **30 728 (15.8 %)** were validated as suspected cases, because
   "there was a time lag of days between symptom onset, on which the alert launch was based, and the
   symptoms that were actually present in these patients during investigation".

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both WHO and
   INSP shade as incomplete. If the cohort were instead defined by *local notification* week (the
   reference implicit in the provincial databases and in INSP's notification-week curve),
   `unreported_this_week` would collapse to roughly the harmonisation weight alone (≈0.19 cases,
   ≈0.24 deaths). Stated explicitly for that reason.
2. **`q`'s accrual window is not directly observed.** `q_cases` moves from 0.136 to 0.291 depending
   on whether the 22 July dump accrued over 5.3 or 1.6 weeks; the prior spans that bracket but its
   centre is a judgement.
3. **Lumpiness of the batch channel.** The +1…+4 late fractions are published as a smooth PMF, but
   the channel fires discretely. If the next Ituri/North Kivu harmonisation lands in week +2, the
   realised `late_+2` will be much larger than 0.131 and `late_+1`/`late_+3` correspondingly smaller.
   Haut-Uélé's count has already been revised 7→14→22→16→38→53 and its deaths 10→28→30→34.
4. **The flattening of the de-batched flow may itself be an artefact.** EW31 contained days on which
   whole provinces did not report (Tshopo none on 31 Jul and 2 Aug; Haut-Uélé no alert slide on 1–2
   Aug; South Kivu none on 30 Jul) and INSP notes its improved investigation rate "rests on a reduced
   alert volume". If the flattening is reporting rather than epidemiology, both `q` and the true
   cohort are larger than assumed. Ref 3's nowcasts are documented to fail exactly when incidence
   changes direction abruptly.
5. **Deaths vs cases split.** Deaths of already-confirmed ETC patients report within a day, while
   community deaths (44.7 % of validated suspects on 2 Aug) need a post-mortem swab. The bimodality
   is absorbed into a wider `s`; an explicit two-component death model could shift
   `unreported_this_week` for deaths by ±0.04.
6. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the outbreak
   having been declared over on 28 July 2026, and its anchor is 5 days older than the week end. Its
   intervals are correspondingly wide and are compressed only by the [0,1] ceiling. For DRC cases
   and deaths the Uganda rows should not be pooled or averaged in.
7. **Onset-date completeness caps what any onset-week estimate can mean.** Only 76.4 % of confirmed
   cases had a usable onset date on 27 Jul (2 567/3 360) and only 58.1 % of confirmed deaths appear
   in the mortality analysis (864/1 487). Part of what is modelled as reporting delay is delay in
   *dating*, not in reporting.
8. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains `p_perm`
   (never reported) *plus* the part of the delay tail beyond four weeks, and should be read as an
   **upper bound on the permanent undercount for this week's cohort**: DRC cases 0.348, DRC deaths
   0.296, Uganda cases 0.238, Uganda deaths 0.240.

   Against the **same-day companion permanent-undercount run** (`forecasts/underreporting/2026-08-04_full.csv`,
   separately estimated, anchor 2026-08-02: DRC cases `underreporting_rate` **0.341**, DRC deaths
   **0.191**) the bridge behaves as it should — the four-week residual exceeds the permanent
   undercount for both DRC metrics (0.348 > 0.341; 0.296 > 0.191), the gap being the part of the
   delay tail that runs beyond +4 weeks. Note that the *prior* week's companion run
   (`forecasts/underreporting/2026-07-28_full.csv`: DRC cases 0.451, deaths 0.273) was higher,
   because an outbreak-cumulative undercount is dominated by April–May 2026, when about six weeks of
   transmission in Mongbwalu went entirely undetected and a retrospective record review surfaced
   community and hospital deaths that had never been notified.

   **Uganda is the exception and must not be read as a bridge.** The companion run gives Uganda
   deaths `underreporting_rate` 0.349, above the 0.240 residual here — but that figure is a statement
   about the **closed cumulative totals** (the one probable death of three never reclassified to
   confirmed, 1/3 ≈ 0.333), not about an EW31 occurrence cohort, which is almost certainly empty. The
   two quantities are not interchangeable for Uganda in either direction.

---

## 8. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 × `late_report_fraction`
  + 4 × `still_unreported_fraction`); header matches the specification exactly.
* All fractions ∈ [0,1], 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row.
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly** at 3 dp
  (max |residual| 0.0000); `still_unreported` non-increasing in k.
* `forecast_date` 2026-08-04, `current_week_ending` 2026-08-02, `anchor_date` 2026-08-02 (DRC) /
  2026-07-28 (Uganda), horizon week-endings 2026-08-09/16/23/30 on every row.
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
