# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DRC, Uganda)

**forecast_date** 2026-07-28 · **current_week_ending** 2026-07-26 (epi week Mon 20 Jul – Sun 26 Jul 2026)
**anchor_date** DRC 2026-07-25 · Uganda 2026-07-21
**Outputs** `forecasts/future_underreporting/2026-07-28_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-07-28_nowcast_delay_model.py`

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly
occurred in epi week 30 (20–26 Jul 2026), what share was missing from that week's report and
what share arrives as late reports in each of the following four weeks. It is **not** a
four-week count forecast, and it is **distinct from the permanent undercount** (cases/deaths
never captured), which is estimated separately. The only bridge between the two is
`still_unreported_fraction` at horizon `+4` — the residual expected to remain missing after
four weeks, of which the permanent undercount is a subset.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | yes | Active transmission in 47 of 48 affected health zones across Ituri, North Kivu, Haut‑Uele, Tshopo (25 Jul); South Kivu silent (Miti‑Murhesa day 60) — `data/context-summaries/context_summary.json`, `data/spread-summaries/spread_summary.json` |
| **Uganda** | yes (flagged **silent**) | Cumulative 20 confirmed, 2 deaths; last confirmed case **21 Jun 2026**; all 831 contacts completed 21‑day follow‑up by 13 Jul; 0 contacts under follow‑up — `data/processed/uganda/numerical_data_uganda_cases.csv`, `..._numerical_values.csv`, `data/spread-summaries/spread_summary.json` (`status: silent`) |
| France | **excluded** | Single imported case (ALIMA/ICU physician returning from Bunia, notified 24 Jun 2026), no local transmission, `status: silent` |
| Germany | **excluded** | Single medevac case (US humanitarian worker from Bunia, evacuated to Frankfurt University Hospital), no local transmission, not in WHO's country summary table |

Uganda is retained per specification but its EW30 true cohort is very probably **zero**; its
figures are therefore **conditional** ("if a true case/death occurred in EW30, what share
would be missing from that week's report?"). Implied late counts for Uganda are ≈0.

---

## 2. Evidence read (all outbreak figures traced in-repo)

**Numerical series**
- `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-07-25** (cases 3 200, deaths 1 405, recovered 571).
- `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`),
  with INSP fallbacks for 2026-07-25 (SitRep n°72, `https://insp.cd/sitrep-n072-mvb_25-07-2026/`),
  2026-07-24 (n°71), 2026-07-21 (n°68), 2026-07-14 (n°61), 2026-07-12 (n°59).
- `data/processed/uganda/numerical_data_uganda_cases.csv` + `numerical_data_uganda_metadata.json`
  — dashboard `dashboard_as_of_date: 2026-07-21`, `dashboard_updated_relative: "Updated 7 days ago"`.
- `data/processed/outdated_INSP_reports.csv` — three INSP reports superseded in place
  (2026-06-01 n°18, 2026-07-02 n°49, 2026-05-19), i.e. published reports are themselves revised.

**Qualitative summaries** (`data/{context,spread,npi,pharma}-summaries/*.json`, report_history
through **2026-07-26**; screened 2026-07-27).

**Data-quality note found while reading**: the column
`national_suspected_cases_under_investigation` is not a suspect count — it reproduces
*contacts seen in the last 24 h*: 9 623/11 739 = 82.0 % on 20 Jul and 12 010/15 440 = 77.8 %
on 25 Jul, exactly the national contact-follow-up rates in the context summary. Likewise
`national_cumulative_suspected_cases` is a **daily** validated-suspect count (236 on 17 Jul,
192 on 18 Jul, 252 on 19 Jul — matching the summary text verbatim). Both were used with the
corrected meaning.

---

## 3. Truncation evidence and arithmetic (DRC)

### 3.1 The 22 July 2026 harmonisation dump — a directly measured backlog

INSP integrated the harmonised **Ituri and North Kivu provincial databases** on 22 Jul 2026 and
footnoted explicitly that the jump "results mainly from the integration of the harmonised
provincial databases and does not reflect only the notifications of the last 24 hours"
(context summary, entry "The epidemiological picture is provisional", lastrep 2026-07-26).

| | 21 Jul | 22 Jul | one-day increment |
|---|---|---|---|
| cumulative confirmed cases | 2 536 | 2 905 | **+369** |
| cumulative confirmed deaths | 1 033 | 1 269 | **+236** |

Applying the Nowcast-It backlog-dump rule (replace the spike by the *running median of the
previous three data points*): median(79, 50, 63) = **63** cases/day and median(37, 32, 34) =
**34** deaths/day. Excess attributable to the dump:

- cases  369 − 63 = **306**
- deaths 236 − 34 = **202**

Health-zone redistribution in the same event (Mongbwalu 364→482, Nizi 224→308, Mangala 61→86,
Lita 79→101, Tchomia 23→39, Nyankunde 99→114 = +280 of the +369) confirms these are
retrospective additions, not same-day notifications.

**Implied weight of the "database-harmonisation channel"** `q` = excess ÷ (excess + on-time
reports over the accrual window). The accrual window is bounded by INSP's own note (12 Jul)
that Ituri's health-zone distribution still corresponded to "the last consolidated
distribution of 10 July", and by the previous reconciliations (Africa CDC: 1 case + 25 deaths
added as backlog on 16 Jun; WHO: 77 unallocated cases + 10 deaths retrospectively reallocated,
28 Jun / 5 Jul):

| accrual window | cases on-time | q (cases) | deaths on-time | q (deaths) |
|---|---|---|---|---|
| 6 wk (11 Jun→21 Jul) | 1 847 | 0.142 | 894 | 0.184 |
| 5 wk (14 Jun→21 Jul) | 1 728 | 0.150 | 841 | 0.194 |
| 4 wk (23 Jun→21 Jul) | 1 418 | 0.178 | 742 | 0.214 |

→ q_cases ≈ **0.14–0.18**, q_deaths ≈ **0.18–0.21**. Deaths backfill through this channel
**more** than cases, consistent with INSP's standing footnote (since 25 May) that "deaths among
confirmed cases are underestimated because diagnostic confirmation is late" and with the
16 June backlog being almost entirely deaths (25 deaths vs 1 case).

### 3.2 Weekly reported increments (report date) and the truncated latest week

| epi week ending | obs days | Δ cases | Δ deaths |
|---|---|---|---|
| 2026-06-28 | 5 | +226 | +93 |
| 2026-07-05 | 7 | +350 | +161 |
| 2026-07-12 | 7 | +339 | +198 |
| 2026-07-19 | 6 | +460 | +248 |
| **2026-07-26 (EW30, to 25 Jul)** | 6 | **+777** | **+438** |
| EW30 de-dumped (−306 / −202) | 6 | +471 | +236 |
| EW30 de-dumped, 7-day equivalent | 7 | **≈550** | **≈275** |

Weekly growth of the de-dumped report-date series ≈ ×1.10–1.30 (central **G ≈ 1.20**).
The dump excess (306 cases) is **56 % of a de-dumped weekly case total** and (202 deaths)
**73 % of a de-dumped weekly death total** — the "backlog-dump size vs weekly incidence" test
is failed badly, which is the single strongest truncation signal available.

### 3.3 Onset-vs-report gap: the routine pipeline

- **Detection is heavily post-mortem.** WHO 19 Jul: 252 suspected cases validated of which
  **137 (54.4 %) community deaths**; WHO 12 Jul: 112 of 268 (41.8 %). Post-mortem detection
  implies onset→detection ≈ time to death (≈8–10 days).
- **Alert investigation lags in the epicentre.** Ituri 24-h alert-investigation rate
  53.8–81.9 % over 20–25 Jul with **up to 161 uninvestigated alerts carried over per day**;
  Haut-Uele 8.9–11.5 % with ~40 carried over per day; Tshopo 18.2–48.9 % with 18–28 carried over.
- **Suspect-resolution pipeline.** Mean stock of suspected cases in isolation 17–25 Jul = 741
  against mean 284 validated suspects/day → **≈2.6 days** mean residence before
  resolution. Africa CDC 21 Jul: 738 in isolation (274 confirmed, 464 suspected), 86 exits in
  24 h including 4 escapes/absconding.
- **Laboratory.** Backlog in North Kivu fully cleared (WHO 12 and 19 Jul); 16 diagnostic
  labs/testing units operational across Ituri and North Kivu plus INRB Kinshasa/Goma, 54
  deployed lab experts, 2 496 PCR kits and 14 000 RadiOne tests; new labs at Logo (20–21 Jul),
  Haut-Uele (testing began only **21 Jul**), Kasenyi/Tchomia (23–24 Jul). But "installation of
  proximity laboratories" (Butembo, Mambasa) remains an INSP ranked challenge to 25 Jul with
  the stated impact **"long confirmation delays and undetected transmission"**, and WHO (19 Jul)
  still reports "delayed result reporting, weak data integration".
- **Ascertainment is tight, not saturating.** Ituri apparent test positivity 32.9 %→**51.3 %**
  (115/224) on 25 Jul; WHO puts it at 37.9–63.3 %, read as sustained intense transmission.
  High positivity means the denominator of testing is limiting, i.e. cases are being missed
  or found late, not over-tested.
- **Care capacity is saturated**, pushing cases into the community: national bed occupancy
  87.3 % (19 Jul), North Kivu 129.1 % (21 Jul).
- **WHO's own truncation flag** (in-repo context summary): *"WHO marks the most recent
  epidemiological week in its curve as incomplete because of reporting delays."* INSP repeats
  in every report 21–26 Jul that "recent fluctuations must be interpreted with caution because
  of notification delays and the progressive consolidation of the data."
- **Counter-signal (accelerant).** Testing scale-up and the DHIS2 rollout both speed catch-up
  *and* surface old backlog — the 22 Jul event is exactly that. Contact follow-up covers
  15 440 contacts (77.8 % seen in 24 h on 25 Jul), so contact-derived cases are found fast;
  but the follow-up rate is computed **only from health zones that reported** (8 Ituri/NK zones
  missing 24 Jul, 10 missing 25 Jul), so even the fast channel is incompletely observed.

### 3.4 Uganda: matching-date reconciliation and publication cadence

Reconciling WHO (authoritative) against the national dashboard on matching dates:

| matching date | WHO confirmed | dashboard confirmed | gap |
|---|---|---|---|
| 30 May 2026 | 11 (of 12 cases; 1 probable) | 9 | **2/11 = 18.2 %**, closed by 2 Jun (≤3 days) |
| 7 Jun 2026 | 19 (of 20; 1 probable) | 19 | 0 |
| 21 Jun 2026 | 20 (of 21; 1 probable) | 20 | 0 |

So in Uganda's **active** phase, publication lag cost ~18 % of the cohort at one point and
closed within ~3 days; at weekly granularity the dashboard matched WHO exactly. One probable
case (1/21 ≈ 4.8 %) has never been reclassified to confirmed — the basis for a small permanent
residual. What has changed is **detection**, not publication: 0 contacts under follow-up since
13 Jul, surveillance now passive/residual (cumulative 594 alerts verified, 2 482 persons
tested, 5 465 travellers screened, 2 105 inbound / 1 714 outbound travellers), and the
dashboard now refreshes roughly weekly (as-of 21 Jul, "Updated 7 days ago"). The documented
Ugandan misdiagnosis pathway (case 2 "treated for suspected malaria before her condition
worsened") lengthens onset→suspicion for a fresh, unlinked case.

---

## 4. Method

Standard occurrence-date nowcasting: the reporting triangle has rows = reference (occurrence)
week and columns = reporting delay, and the delay PMF is applied to the right-truncated most
recent row. Because DRC/Uganda publish report-date cumulative counts and no public reporting
triangle, the delay PMF is specified **parametrically** from §3 plus published EVD benchmarks
(§6), then propagated by Monte Carlo over parameter uncertainty (200 000 draws in 400
parameter replicates, `numpy` seed 20260728).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within the week):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation channel,  D ~ Uniform(a_h, b_h)       [days]
Uganda only: D += Uniform(0,3)   -> dashboard publication cadence
```

Reported in the current week's report iff `j + D ≤ 6` (report of Sun 26 Jul); reported by the
end of horizon week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published medians of
`still_unreported` are re-derived from the *3-dp-rounded* medians of `u0` and `l_k`, so the
identities hold exactly at the published precision as well.

### Priors (each central value justified above)

| | m (days) | s | q | harm. delay | p_perm |
|---|---|---|---|---|---|
| DRC cases | U(5.0, 9.0) | U(0.70, 1.00) | U(0.10, 0.22) | U(14, 42) | U(0.08, 0.30) |
| DRC deaths | U(7.0, 11.5) | U(0.80, 1.10) | U(0.14, 0.28) | U(14, 42) | U(0.10, 0.32) |
| Uganda cases | U(4.5, 12.0) | U(0.55, 0.95) | U(0.02, 0.07) | U(12, 35) | U(0.03, 0.14) |
| Uganda deaths | U(6.0, 13.5) | U(0.60, 1.00) | U(0.03, 0.09) | U(12, 35) | U(0.04, 0.18) |

- `m` for DRC cases centres on **7 days**, straddling the 2018–19 DRC benchmark of a 6.0-day
  median alert-to-confirmed-report (NEJM) — faster now in Ituri/North Kivu because of the 16
  decentralised labs and 15 440 contacts under follow-up, slower because ~54 % of validated
  suspects are community deaths, Ituri investigates only 54–82 % of alerts within 24 h, and
  Haut-Uele/Tshopo barely investigate at all. `s ≈ 0.85` gives mean ≈ 10 days, consistent with
  the 11.6-day mean estimated for North Kivu 2018–19.
- `q` is taken directly from the 22 Jul dump arithmetic (§3.1), widened.
- Deaths are slower and more dispersed than cases: fast for deaths of already-confirmed
  patients in ETCs, slow for community deaths awaiting post-mortem swab (swabbing of
  intercepted bodies ran 0–100 % day to day, 20–25 Jul) and probable-case reclassification.
- `p_perm` is **not** the object of this estimate — it is separately estimated — and enters
  only so that `still_unreported_+4` is a proper bridge. It is therefore given a wide,
  right-shifted prior rather than a tight one, on independent in-repo evidence that permanent
  loss for a *current-week* cohort is material: Ituri apparent test positivity 32.9–51.3 %
  (WHO 37.9–63.3 %), far above any level compatible with adequate case-finding; 54.4 % of
  validated suspects on 19 Jul detected only as community deaths, so mild/moderate cases are
  largely invisible; 4 patient escapes/absconding in 24 h with ETC occupancy 87–129 %;
  alert carry-overs never cleared in Haut-Uele (~40/day) and Tshopo (18–28/day); and the
  precedent of the Mongbwalu retrospective review, which surfaced 45 community deaths that had
  never been notified at all.

---

## 5. Results and implied counts

Medians with 90 % intervals (full quantiles in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.873** (0.807–0.929) | 0.317 | 0.141 | 0.082 | 0.055 | **0.278** (0.169–0.368) |
| DRC | deaths | **0.917** (0.871–0.951) | 0.242 | 0.148 | 0.106 | 0.077 | **0.344** (0.248–0.430) |
| Uganda | cases | **0.943** (0.868–0.983) | 0.377 | 0.248 | 0.111 | 0.054 | **0.153** (0.070–0.224) |
| Uganda | deaths | **0.959** (0.903–0.988) | 0.300 | 0.246 | 0.129 | 0.070 | **0.214** (0.093–0.293) |

Backfill speed (share **of the missing fraction** recovered): **Uganda cases fastest** — 40 %
in week +1, 66 % within two weeks, smallest residual, because there the bottleneck is
detection, not the reporting chain, and once a case is confirmed Kampala publishes quickly.
**DRC cases** 36 % in +1 and 52 % within two weeks. **DRC deaths drag most** — 26 % in +1,
43 % within two weeks, and the largest residual at +4, because death attribution needs the
case confirmed first (INSP's standing footnote), community deaths need a post-mortem swab, and
probable-case reclassification runs on a multi-week cycle.

### Implied counts (context only)

Because the published series is by **report date**, the observed weekly total mixes onset
weeks. Under exponential growth `G`, `R_W = I_W · Σ_k w_k/G^k` with `w_k` the share of the true
occurrence-week cohort reported in week *k*. With the de-dumped EW30 7-day-equivalent totals
(550 cases, 275 deaths):

| G | true EW30 cases | in-week reported | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 1.10 | 872 | 111 | 519 | 242 |
| **1.20** | **977** | **124** | **581** | **272** |
| 1.30 | 1 077 | 137 | 641 | 299 |

| G | true EW30 deaths | in-week reported | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 1.10 | 493 | 41 | 283 | 170 |
| **1.20** | **566** | **47** | **324** | **195** |
| 1.30 | 637 | 53 | 365 | 219 |

So roughly **520–640 EW30 cases and 280–365 EW30 deaths are expected to arrive as late reports
during 27 Jul – 23 Aug 2026** — mostly as ordinary daily confirmations attributed to earlier
onset, plus one or more further provincial-database harmonisations of the 22 July type. Uganda:
implied late counts ≈ 0, the cohort being almost certainly empty.

Sanity check on the reconstruction (G = 1.20): `R_EW30 = 977·0.127 + 814·0.317 + 678·0.141 +
565·0.082 + 471·0.055 ≈ 550` ✓ (identity by construction, but it confirms that the low in-week
completeness is compatible with the observed report-date totals — most of what is reported
during EW30 belongs to EW28–EW29 onsets). The implied EW30 deaths/cases ratio of 566/977 = 58 %
is high but tracks the reported series, whose de-dumped weekly ratio is already 275/550 = 50 %
against a cumulative confirmed CFR of 1 405/3 200 = 43.9 %; the excess is the signature of
post-mortem-dominated ascertainment, i.e. of the *permanent* case undercount, not of backfill.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed 2026-07-28.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 / <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reporting-triangle + reverse-time-hazard (Lawless 1994; Taylor 1986) nowcasting; empirical
   delay PMF `ĝ_x = n_{+x}/N_{+x}`; moving window `m` for non-stationary delays (best `m` = 7
   weeks for the 3 Mar 2019 DRC Ebola snapshot); **backlog dumps to be replaced by the running
   median of the previous three data points** — the rule used in §3.1. Ebola case study uses
   weekly DRC data from WHO situation reports (2018).
2. **baselinenowcast / epinowcast**, <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   (2025-08-17). Reporting-triangle baseline nowcasting, delay-PMF estimation and multiplication
   factors.
3. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics*** — <https://www.sciencedirect.com/science/article/pii/S1755436519300234>.
   **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days;
   non-parametric survival/life-table adjustment of right-truncated weekly incidence.
4. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in
   DRC, May 2018–January 2019", *Epidemics*** — <https://www.sciencedirect.com/science/article/pii/S175543651830166X>
   (abstract via <https://pubmed.ncbi.nlm.nih.gov/>). Mean reporting delay fell **81.1 %, from
   17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** —
   the basis for expecting a long, shrinking tail rather than a fixed delay.
5. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM 2019** —
   <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. **Median time from alert of onset of
   illness to official report as a confirmed case = 6.0 days (IQR 3.0–9.0)** — the anchor for
   `m`. *Caveat: full text is paywalled; this figure was obtained from the indexed abstract/
   search summary of that article and could not be verified against the PDF.*
6. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568/>. Same reverse-time
   hazard adjustment; the authors **exclude the last weekly data point** because "the
   uncertainty in the reporting delay is greatest in the most recently reported … data point" —
   i.e. exactly the quantity estimated here.
7. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases"** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (arXiv 2405.08841). Censoring, right truncation and dynamical bias must be handled jointly;
   motivates the within-week uniform occurrence day and the growth-corrected count arithmetic.
8. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg
   Infect Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. Median alert
   → investigation-team arrival 11 min (IQR 10–15); 96.6 % of alerts investigated within 2 h;
   ~92 % of alerts did not meet the suspected-case definition. Shows the alert step is *not*
   normally the binding delay when the system functions — which is why Ituri's 54–82 % 24-h
   investigation rate and 161 carried-over alerts are treated as a genuine degradation.

---

## 7. Main uncertainties

1. **Reference-date convention.** The cohort is defined by **occurrence (onset) week**, the
   standard nowcasting convention and the one WHO's epi curve uses (and flags as incomplete).
   DRC/Uganda publish **report-date** cumulative counts, so the delay PMF cannot be estimated
   from an observed reporting triangle and had to be specified parametrically. If one instead
   defined the cohort by *local notification* week (the reference implicit in the provincial
   databases), `unreported_this_week` would fall to roughly the harmonisation weight alone
   (≈0.15 cases / ≈0.20 deaths). The choice of convention is the single largest driver of the
   headline number and is stated explicitly for that reason.
2. **The 22 July dump's accrual window is not directly observed**; `q` moves from 0.14 to 0.18
   (cases) depending on whether it accrued over 6 or 4 weeks.
3. **Whether another harmonisation lands inside the +1…+4 window.** The 22 Jul integration was
   a discrete event; if Ituri/North Kivu are re-harmonised in August the +2/+3 late fractions
   will be much lumpier than the smooth PMF implies. Haut-Uele's count has already been revised
   7→14→22→16→38 between 12 and 25 Jul.
4. **Deaths vs cases split.** Deaths of already-confirmed ETC patients report within a day,
   while community deaths (54.4 % of validated suspects on 19 Jul) need a post-mortem swab
   whose compliance ranged 0–100 % day to day. The bimodality is absorbed into a wider `s`; a
   true two-component death model could shift `unreported_this_week` for deaths by ±0.04.
5. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty) and its
   anchor is 5 days older than the week end. Its interval is correspondingly wide (0.865–0.983
   for cases) and compressed only by the [0,1] ceiling.
6. **Growth rate** for the implied-count arithmetic: G = 1.10–1.30 moves the implied true EW30
   case cohort from 794 to 980. This affects the context counts only, not the fractions.
7. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains
   `p_perm` (never reported) *plus* the part of the delay tail beyond 4 weeks. Reported values
   (DRC cases 0.278, DRC deaths 0.344, Uganda cases 0.153, Uganda deaths 0.214) should be read
   as an **upper bound** on the separately estimated permanent undercount *for this week's
   cohort*. They are deliberately not comparable with an outbreak-cumulative undercount, which
   is dominated by the far worse ascertainment of April–May 2026 (six weeks of undetected
   transmission in Mongbwalu; 45 community deaths and 57 hospital deaths surfaced only by
   retrospective record review) rather than by the current, much-strengthened system.

---

## 8. Self-check

- 36 rows, **18 per country** (9 per metric: 1 × `unreported_this_week` + 4 ×
  `late_report_fraction` + 4 × `still_unreported_fraction`); header matches the specification.
- All fractions ∈ [0,1], 3 dp, no 0.000/1.000 values.
- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row.
- Per (country, metric): `unreported_this_week = Σ late_+k + still_+4` and
  `still_+k = unreported_this_week − Σ_{j≤k} late_+j` hold **exactly** at 3 dp;
  `still_unreported` non-increasing in k.
- Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6.
