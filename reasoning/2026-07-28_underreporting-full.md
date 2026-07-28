# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-07-28
**Output:** `forecasts/underreporting/2026-07-28_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Type:** present-state nowcast of the *permanent* undercount (cases and deaths that will never be
captured), keyed to `anchor_date`. This is **not** a late-reporting/backfill estimate and **not** a
four-week forecast of counts.

---

## 1. Anchors and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source file |
|---|---|---|---|---|
| DRC | 2026-07-25 | **3 200** | **1 405** | `data/processed/DRC_numerical_data_daily.csv` (last row); provenance `data/processed/DRC_numerical_data_daily_metadata.json` → INSP SitRep n°72, 25-07-2026 |
| Uganda | 2026-07-21 | **20** | **2** | `data/processed/uganda/numerical_data_uganda_numerical_values.csv`; `data/processed/uganda/numerical_data_uganda_metadata.json` (`dashboard_as_of_date: 2026-07-21`) |

Supporting DRC figures at the anchor (same CSV): 571 recovered, 340 cumulative suspected cases,
773 suspected cases in isolation, 12 010 suspected cases under investigation.
Supporting Uganda figures at the anchor (same CSV): 18 recoveries, 15 imported / 5 local cases,
0 current admissions, 0 active contacts under follow-up, 831 contacts listed, 821 completed 21 days,
604 total alerts of which 594 verified, 2 482 persons tested, 5 465 travellers screened.

**Crude confirmed CFR, DRC, at anchor:** 1 405 / 3 200 = **43.9 %**.
Reconciliation check on a matching date: INSP 2026-07-19 gives 967/2 423 = **39.9 %**, exactly the
crude CFR WHO reports for 19 July in `data/context-summaries/context_summary.json`
("the crude case fatality ratio among confirmed cases rose from 32.1 % to 36.6 % between 5 and
12 July 2026 and from 36.6 % to 39.9 % between 12 and 19 July"). WHO and INSP therefore agree on
matching dates; the INSP daily series is used as the anchor because it is the more recent.

**Uganda crude confirmed CFR at anchor:** 2 / 20 = 10.0 %.

Qualitative evidence throughout comes from `data/context-summaries/context_summary.json`
(categories `surveillance_data_quality`, `community_behavior`, `security_access`, `health_system`,
`risk_assessment`), `data/spread-summaries/spread_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json`
(sources inside those files: INSP, WHO AFRO, Africa CDC).

No prior `reasoning/*_underreporting-full.md` exists in this repository — this is the first run.

## 2. Countries included / excluded

**Included**

* **DRC** — `spread_summary.json` carries DRC as `status: active`, last confirmed case 2026-07-25,
  47–48 affected health zones with 46–47 still in active transmission (INSP, 19–25 July).
* **Uganda** — included per scope. Not a single imported case: 20 confirmed of which **5 locally
  acquired** (driver of the index case, health workers of the admitting private facility, contacts),
  so genuine in-country transmission occurred. It is now `status: silent`: last confirmed case
  2026-06-21, last patient discharged 16 July, **42-day countdown started 16 July (Day 5 on 19 July)**,
  all 836 contacts completed 21-day follow-up. The outbreak is *not yet declared over*, so Uganda
  remains a formally affected country; its underreporting estimate is therefore an estimate of the
  completeness of the **closed cumulative totals**, not of ongoing transmission.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care doctor returning
  from Bunia, notified 24 June 2026), recovered and discharged 4 July, no secondary transmission;
  `spread_summary.json` `status: silent`.
* **Germany** — one medically evacuated responder (US humanitarian logistician infected in Bunia,
  treated in a high-level isolation unit in Frankfurt); imported/medevac only, no local transmission.
* Both are single imported/medevac cases with complete ascertainment by construction, so no
  underreporting estimate is meaningful for them.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution; Nishiura et al. 2009, Russell et al. 2020):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR therefore measures how much *worse* case
ascertainment is than death ascertainment — exactly the "missed milder cases" signal. It gives the
*ratio*, so an independent anchor is needed for `q`; `q` is built bottom-up from where deaths occur
and how they are captured. Both were propagated by Monte Carlo (400 000 draws,
`scratchpad/underreporting_mc.py`); the delay adjustment is in `scratchpad/cfr_adj.py`.

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (linearly interpolated onto a daily grid over the sitrep gaps) and `F` the CDF of
the delay from *case report* to *death report*. Because ~65 % of confirmed deaths in this outbreak
are community deaths confirmed by **post-mortem swab** — case and death are notified on the same day
— the delay is modelled as a mixture: mass `w0 = 0.654` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d).

* Crude CFR 0.439 → **delay-adjusted CFR = 0.478** (sensitivity: 0.454 at `w0=0.80, μ=4 d`;
  0.521 at `w0=0.50, μ=9 d`). Sampled as N(0.478, 0.025) truncated to [0.40, 0.58], the wider sd
  absorbing the distortion from the 22 July database harmonisation.
* Right-censoring is small precisely because most deaths are ascertained *at* death, so the crude and
  adjusted CFRs are close (0.439 vs 0.478).

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022.
*Source:* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease, 1976–2022: a meta-analysis of
global data.* J Infect Public Health 2024;17(1):25–34. doi:10.1016/j.jiph.2023.10.020, PMID 37992431.

Supporting primary benchmarks (web, cited):

* 2007 Uganda BDBV index outbreak: **40 %** among laboratory-confirmed acute-phase cases (17/43),
  ~25 % across all putative + confirmed cases — MacNeil A, et al. *Proportion of deaths and clinical
  features in Bundibugyo Ebola virus infection, Uganda.* Emerg Infect Dis 2010;16(12):1969–72.
  doi:10.3201/eid1612.100627.
* 2012 Isiro (Haut-Uele, DRC) BDBV outbreak: **54.8 %** (34 deaths / 36 confirmed + 21 probable +
  5 suspect) — Kratz T, Roddy P, Oloma AT, et al. PLoS ONE 2015;10(6):e0129333.
  doi:10.1371/journal.pone.0129333.

The pooled 32.8 % is multiplied by a **severity uplift λ ~ N(1.15, 0.12)** truncated to [0.85, 1.60]
because the present setting is worse than the historical pooled average: no licensed BDBV vaccine and
no proven therapeutic (the PARTNERS trial of MBP134/remdesivir only launched 2 July 2026 —
`pharma_summary.json`); 65.4 % of deaths occurring before/outside treatment centres; treatment-centre
occupancy 125–138 % in North Kivu; IPC scorecards of 5–70 %. This gives
**CFR_true = 0.375 (90 % 0.286–0.476)**, i.e. the CFR one would expect if *every* symptomatic BDBV
case in this setting were counted.

**Implied ratio p/q = CFR_true/CFR_adj = 0.785 (90 % 0.59–1.00)**, capped at 1 (cases cannot be better
ascertained than deaths here, since a death must first be a case and post-mortem swabbing is the main
death-capture route).

### 3.3 Death ascertainment, DRC (bottom-up)

Reported confirmed deaths split by place of death (in-repo, WHO/INSP):

* WHO, week 13–19 July 2026: **community deaths = 65.4 %** of reported deaths, 34.6 % inside
  designated treatment centres. (Cumulatively 24 June–19 July: 400/673 = 59.4 % outside CTEs;
  5 July: 397/430 = 92.3 % community or pre-admission; daily INSP values 50–83 %.)
  → `ρ ~ N(0.654, 0.05)` truncated [0.50, 0.80].
* `a` = capture probability of a death **inside a CTE / after admission** — near-complete because
  those patients are already confirmed inpatients: Beta with mean **0.97** (90 % 0.92–0.995).
* `s` = capture probability of a death in the **non-CTE stream** (community + ordinary health
  facilities), i.e. the probability an alert is raised, a burial team reaches the body and a
  post-mortem swab is taken and tested. Beta with mean **0.68** (90 % 0.45–0.87). Evidence for the
  central value and the spread:
  * *Downward:* safe-burial pillar alert reporting rate only **40 % (11 of 25)** in Ituri on 15 July;
    swabbing of intercepted bodies **0 %** on 14, 15, 19 and 20 July, 20 % on 17 July, 0 % in Ituri on
    24 July; bodies released for burial without swab at Dele, Nyori, Mudzibala; families refusing
    swabs (3 bodies at Butembo 13 July, 2 at Oicha/Beni 14 July); burial teams attacked, INSP's
    **first-ranked challenge** from 18 to 26 July being "insecurity targeting the burial teams
    (attack at the Muchanga bridge, paralysis of activities at Nyankunde)" with the stated impact
    "delayed confirmation, **under-estimation of cases**"; late/undermanned burial teams so
    communities handle bodies themselves; a body moved clandestinely by motorbike from PK 51 to
    Kisangani; a private facility in Beni releasing a body before the positive result arrived;
    Haut-Uele 24-hour alert investigation of **8.9 % (4/45)** on 24 July and 11.5 % (6/52) on 25 July;
    Ituri 24-hour alert investigation 53.8–81.9 % in the week to 25 July with up to 161 alerts carried
    over.
  * *Upward:* the safe-and-dignified-burial system is at scale (85–115 community deaths validated
    per day, 26.7–36.2 % of the 274–340 suspects validated daily, 20–25 July), 80 of 96 planned
    points of entry and control activated (83.3 % on 24 July, 84.2 % on 25 July), 16 diagnostic
    laboratories and testing units operational across Ituri and North Kivu plus INRB Kinshasa and
    INRB-Goma (WHO, 19 July), and swabbing of intercepted bodies at 100 % on 22, 23 and 25 July.
* `κ ~ N(0.95, 0.03)` truncated [0.84, 1.0] — residual loss for (i) the **pre-detection period**
  (cluster dating to 1 April, ~50 unexplained clustered deaths circulating before the 8 May
  notification, confirmation only on 14–15 May; a retrospective review at Mongbwalu surfaced **45
  previously unnotified community deaths** against 57 hospital deaths) and (ii) epidemiologically
  linked deaths classified **probable** and never lab-confirmed, which are excluded from the confirmed
  count (56 potential probable cases under validation on 17 June; INSP's standing footnote that
  "suspected deaths occurring in the community are under in-depth investigation for possible
  reclassification as non-cases or probable cases"; INSP's footnote from 25 May that "deaths among
  confirmed cases are underestimated because diagnostic confirmation is late").

Arithmetic (medians): true non-CTE : CTE death ratio `R = ρa / (s(1−ρ)) = 0.654×0.97 / (0.68×0.346)
= 2.70`; `q = κ (a + sR)/(1+R) = 0.95 × (0.97 + 0.68×2.70)/3.70 = 0.95 × 0.758 = 0.72`.

→ **q_DRC = 0.727 (50 % 0.650–0.792; 90 % 0.524–0.865)**.

### 3.4 Case ascertainment, DRC (two strands, combined)

**Strand 1 — CFR deconvolution:** `p_cfr = q × min(CFR_true/CFR_adj, 1) = 0.561 (90 % 0.372–0.767)`.
This strand is the outbreak's own signal and is directly endorsed in-repo: INSP states on 13 and
14 July 2026 that North Kivu's "particularly high provincial lethality … remains compatible with late
detection of cases and **under-notification of less severe forms**", and WHO attributes the rise in
crude CFR from 32.1 % to 39.9 % between 5 and 19 July "to delayed case detection, late presentation
for care and the persistently high proportion of deaths occurring in the community rather than to
increased disease severity". Provincial contrast supports it: North Kivu CFR 64.1 % vs Ituri
38.1–41.8 % on 25 July, WHO explicitly listing "differences in surveillance sensitivity and case
ascertainment between the affected provinces" among the explanations.

**Strand 2 — surveillance-funnel / literature prior:** Beta with mean **0.55** (90 % 0.28–0.80).
Centred and widened using published Ebola ascertainment studies:
* Gignoux E, et al. *Use of capture–recapture to estimate underreporting of Ebola virus disease,
  Montserrado County, Liberia.* Emerg Infect Dis 2015;21(12):2265–7. doi:10.3201/eid2112.150756 —
  227 reported vs 876 estimated cases (95 % CI 608–1 143) ⇒ reporting ≈ 0.26, factor ≈ 3.9
  (early-epidemic worst case).
* Dalziel BD, et al. *Unreported cases in the 2014–2016 Ebola epidemic.* PLoS Negl Trop Dis
  2018;12(1):e0006161 — district reporting rates 0.27–0.68 early, ≥0.83 in all districts by
  March 2015 (estimated from safe-and-dignified-burial swab positivity, the same data stream that
  exists here).
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived underreporting correction
  factor **2.5** (reporting 0.40) for Liberia/Sierra Leone.
And on this outbreak's own funnel metrics: national 24-hour alert investigation 79.5–87.4 % in the
week to 25 July (Ituri 53.8–81.9 %, Haut-Uele 8.9–11.5 %, Tshopo 18.2–48.9 %); contact follow-up
**77.8 % nationally on 25 July** against a 95 % target (Ituri 75.6 %, Haut-Uele 64.8 %) and computed
only from the health zones that reported (ten missing on 25 July); **only 15–20 % of confirmed cases
are attached to a registered contact** (INSP 12 July, Africa CDC 14 July; WHO 5 July: 32.4 %
cumulatively detected through contact follow-up, so "a substantial number of infections continued to
occur outside known contact lists"); apparent test positivity in Ituri **51.3 % (115/224) on 25 July**
(32.9–37.2 % on 20–24 July) versus 5.2–12.5 % in North Kivu — a positivity that high means the testing
net is reaching only the obviously ill; care-seeking avoidance (patients kept in home isolation,
traditional remedies, self-medication, "at the hospital patients do not recover"); abscondments;
isolation/treatment centres burned at Rwampara (21 May), Mongbwalu (23 May, after which 18 suspected
patients left the centre) and Nia-Nia (14–15 July), plus an arson attempt at Kitatumba (6 July);
CODECO/ADF-restricted zones; and continuous count harmonisation (22 July: cases 2 536 →
2 905 and deaths 1 033 → 1 269 in one day from integrating the Ituri and North Kivu provincial
databases — evidence that a large stock of real cases sits outside the national count until
reconciled).

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific, data-driven)
and **0.35** on strand 2 (external prior), then capped at `p ≤ q`.

→ **p_DRC = 0.549 (50 % 0.482–0.616; 90 % 0.389–0.711)**.

### 3.5 Uganda

Signals, all in-repo:

* *Upward (good ascertainment):* cumulative test positivity **0.89 % (20 confirmed / 2 242 samples)**
  on 7 and 11 July (1.2 % across 1 787 samples on 5 July) — a broad, sensitive testing net, the
  mirror image of Ituri's 51 %; **594 of 604 alerts verified (98.3 %)**; all **836** contacts
  identified since the outbreak began completed 21 days of follow-up with none outstanding and 10 of
  826 contacts becoming confirmed cases; complete outcome ascertainment (18 recovered + 2 died = 20);
  four laboratories plus mobile laboratories at Bwera and Arua with <24 h turnaround; 2 482 persons
  tested, 5 465 travellers screened, 31 of 37 targeted points of entry activated; all suspected cases
  reclassified after investigation (WHO), so no residual suspect backlog; a 7-1-7 Early Action Review
  completed. The crude CFR of **10 % (2/20)** sits *below* the 32.8 % BDBV benchmark — the CFR signal
  points to good, not poor, ascertainment of milder cases (small-number caveat: exact 95 % CI on 2/20
  is wide).
* *Downward (residual missed cases):* early misdiagnosis as malaria in case 2 delaying recognition;
  contact-follow-up completeness reported inconsistently in late May (Africa CDC 36 % vs WHO 93 %);
  informal cross-border movement and a documented belief in DRC that "a cure is available in Uganda"
  driving unmonitored crossings; the last case was a truck driver who entered on 19 June and was
  isolated only on 20 June; stigma flagged by Africa CDC as suppressing presentation.

Given 20 reported cases, the arithmetic is coarse: true totals of 21 / 23 / 25 / 31 correspond to
reporting rates of 0.95 / 0.87 / 0.80 / 0.65. Cases were sampled as Beta with mean 0.860
(90 % 0.62–0.982). Deaths were derived from cases by `q = 1 − (1 − p)·φ` with
`φ ~ Beta(mean 0.42, 90 % 0.12–0.80)`: a death is missed only ~40 % as often as a case, because a
missed *fatal* case in urban Kampala/Wakiso would have had to escape a system that verified 98 % of
its alerts and closed every contact list, whereas a missed *mild* case need only never present.

→ **p_UGA = 0.887 (90 % 0.643–0.986)**, **q_UGA = 0.960 (90 % 0.822–0.996)**.

## 4. Results and implied corrected totals (context only — the CSV reports rates/factors)

| Country | Metric | Reported | reporting_rate (90 %) | underreporting_factor (90 %) | Implied true total (90 %) |
|---|---|---|---|---|---|
| DRC | cases | 3 200 | 0.549 (0.389–0.711) | **1.82** (1.41–2.57) | ≈ 5 830 (4 500–8 220) |
| DRC | deaths | 1 405 | 0.727 (0.524–0.865) | **1.38** (1.16–1.91) | ≈ 1 930 (1 620–2 680) |
| Uganda | cases | 20 | 0.887 (0.643–0.986) | **1.13** (1.01–1.56) | ≈ 23 (20–31) |
| Uganda | deaths | 2 | 0.960 (0.822–0.996) | **1.04** (1.00–1.22) | ≈ 2 (2–2.4) |

**Internal coherence check:** the implied corrected DRC CFR is
1 930 / 5 830 = **34.1 % (90 % 25.3–43.0 %)**, i.e. the estimate reproduces the BDBV benchmark CFR of
32.8 % (95 % CI 25.8–40.2) by construction of the identity, while the *observed* confirmed CFR of
43.9 % is fully explained by 45 % of cases and 27 % of deaths never being captured.
Missed burden implied for DRC: ≈ 2 630 cases and ≈ 530 deaths.

Why cases and deaths differ, per country:

* **DRC:** deaths are ascertained ~1.3× better than cases because the death pathway has a dedicated,
  physical capture mechanism — safe-and-dignified burial with a post-mortem swab — that operates even
  when the person never sought care, whereas a case is captured only if someone raises an alert, the
  alert is investigated within 24 h and a sample is collected and tested. Mild and moderate illness
  in a population that avoids facilities, uses traditional remedies and absconds is invisible to that
  funnel; a corpse in a monitored health zone usually is not.
* **Uganda:** the same ordering but far compressed, because the funnel is short (urban, few cases,
  0.89 % positivity, closed contact lists) and the residual gap is dominated by mild cross-border
  importations that never presented, which by definition would not have died.

## 5. Main uncertainties

1. **The severity uplift λ is the single most influential assumption.** If BDBV in this setting truly
   kills 45 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of 54.8 %), then
   `p/q → 1` and case underreporting collapses toward the death figure (~1.4×). If the true CFR is at
   the pooled 32.8 % or below, case underreporting rises above 2×. This is why the 90 % interval on
   DRC cases spans 1.41–2.57.
2. **Definition of a "case".** "True cases" here means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be lower still: Richardson ET, et al.
   *Minimally symptomatic infection in an Ebola 'hotspot': a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people,
   85.7 % of them reporting no symptoms, representing 25 % (95 % CI 14–40 %) of that village's total
   caseload. Truly asymptomatic infection appears rare among household contacts (2.6 % seroprevalence
   — Glynn JR, et al. Lancet Infect Dis 2017), so this is a bounded, not unbounded, extension.
3. **Denominator instability from harmonisation.** The 22 July integration of the Ituri and North Kivu
   provincial databases moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in one day. Part of what
   this model calls "permanent undercount" is in fact reconcilable backlog that later harmonisations
   will absorb — which is late-reporting backfill, a different quantity. The estimate is therefore an
   *upper* view of the permanent gap to the extent that DHIS2 reconciliation keeps recovering cases.
4. **Death capture rate `s` is not directly measured.** It is inferred from burial-pillar alert
   reporting (40 % in Ituri on 15 July), body-swabbing rates at points of control (0–100 %, highly
   volatile) and refusal/insecurity events. A capture-recapture estimate would require two overlapping
   line lists (e.g. burial records vs the confirmed-case DHIS2 list), which the repository does not
   contain.
5. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from ~0.8 in Bunia
   (96.9 % contact follow-up on 12 July) to <0.3 in Haut-Uele and Nia-Nia/PK 51 (alert investigation
   8.9–11.5 %, all first cases detected post-mortem, no bed or patient-movement data reported). The
   single national number is a burden-weighted average dominated by Ituri.
6. **Uganda's small numbers.** With 20 cases and 2 deaths the reporting rate can only move in coarse
   steps; the intervals should be read as "0–11 missed cases" and "0–1 missed deaths" rather than as
   fine-grained percentages.
7. **Interval width.** Widths were set to reflect genuine ascertainment uncertainty, not sampling
   error; no reporting rate is reported as 1.0.

## 6. Reproducibility

* `scratchpad/cfr_adj.py` — delay-adjusted CFR from `data/processed/DRC_numerical_data_daily.csv`.
* `scratchpad/underreporting_mc.py` — 400 000-draw Monte Carlo producing the reporting-rate quantiles.
* `scratchpad/write_underreporting_csv.py` — writes the CSV and runs the self-check
  (range, ordering, cross-quantity coherence, 6 rows/country, header).

Self-check result: **ALL PASS** — `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds (tails flipped);
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90`; 6 rows per country; header matches the specification.
