# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-08-04
**Output:** `forecasts/underreporting/2026-08-04_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Type:** present-state nowcast of the *permanent* undercount (cases and deaths that will never be
captured), keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate and **not** a
four-week forecast of counts, regime or spillover. There are no `+1..+4` horizons.
**Prior:** `forecasts/underreporting/2026-07-28_full.csv` + `reasoning/2026-07-28_underreporting-full.md`
(used as a prior and explicitly compared against in §6, not copied).

---

## 1. Anchors and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source file |
|---|---|---|---|---|
| DRC | **2026-08-02** | **3 802** | **1 707** | `data/processed/DRC_numerical_data_daily.csv` (last row); provenance `data/processed/DRC_numerical_data_daily_metadata.json` → INSP SitRep n°080, 02-08-2026 (`https://insp.cd/sitrep-n080-mve-b_02-08-2026/`) |
| Uganda | **2026-08-01** | **20** | **2** | `data/spread-summaries/spread_summary.json` (Africa CDC executive situation brief No. 76, reporting date 1 Aug 2026); identical values in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (national MoH dashboard, `dashboard_as_of_date: 2026-07-28`) |

Supporting DRC figures at the anchor (same CSV): 727 recovered, 275 cumulative suspected cases,
707 suspected cases in isolation.
Supporting Uganda figures (same CSV / metadata): 18 recoveries, 15 imported / 5 local cases,
0 current admissions, 0 active contacts under follow-up, 831 contacts listed and 821 completed
21 days, 604 total alerts of which 594 verified, 2 482 persons tested, 5 465 travellers screened.

**Data-label correction (important, in-repo):** the DRC CSV column
`national_suspected_cases_under_investigation` does **not** carry a suspect backlog. Its values
match the contact-tracing indicator exactly — 14 466 at 2026-08-02 = "14 466 of 18 276 contacts seen"
and 13 988 at 2026-08-01 = "13 988 of 17 472 contacts seen" (`context_summary.json`), i.e. it is
*contacts seen in the previous 24 hours*. It is used here as a contact-follow-up numerator, not as a
testing backlog.

**Crude confirmed CFR, DRC, at anchor:** 1 707 / 3 802 = **44.90 %** (INSP SitRep n°080 states 44.9 %).

**Source reconciliation on matching dates (authoritative sources agree).**

* 2026-07-26 — WHO external situation report 11 (data as of 26 July) "reports the same national
  totals" as INSP and gives a crude CFR of **44.1 %**; INSP for the same day gives 1 437 / 3 262 =
  **44.05 %**. Agreement.
* 2026-07-25 — Africa CDC brief No. 69 gives 3 200 / 1 405, CFR 43.9 %; identical to the INSP CSV row.
* Uganda — the national MoH dashboard (20 / 2) and Africa CDC (20 / 2, CFR 10.0 %) agree on the
  *confirmed* counts. WHO reports 21 cases / 3 deaths (CFR 14.3 %) because it additionally carries
  **1 probable case = 1 probable death**. This is not a disagreement about the confirmed count; it is
  a case-definition difference, and WHO (the more authoritative source on classification) is used for
  the probable. That probable death is a load-bearing input to the Uganda death estimate (§5).

Qualitative evidence throughout comes from `data/context-summaries/context_summary.json`
(categories `surveillance_data_quality`, `community_behavior`, `security_access`, `health_system`,
`risk_assessment`, `population_mobility`), `data/spread-summaries/spread_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json`
(underlying sources: INSP, WHO AFRO, Africa CDC). No current-outbreak figure in this document comes
from the web.

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active`, last confirmed case 2026-08-02, and INSP's
  spatial analysis for 2 August records a first confirmed case in Lubero (North Kivu), raising the
  cumulative to **51 affected health zones of 140** across Ituri, North Kivu, Haut-Uélé, Tshopo and
  South Kivu. WHO (26 July) notes 42 of the then-48 zones reported confirmed cases in the preceding
  21 days.
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` now carries Uganda
  as `status: ended`: Africa CDC executive brief No. 71 (reporting date 27 July, published 28 July)
  states that **Uganda's Ministry of Health declared the outbreak over on 28 July 2026**, and briefs
  No. 74–76 (30–31 July, 1 August) repeat that its figures are "retained only as historical
  cumulative totals". Last confirmed case 2026-06-21; last patient discharged 16 July; 42-day
  countdown opened 16 July; all listed contacts completed 21-day follow-up.
  *Judgement call:* under a strict reading of "countries with active/ongoing reported transmission",
  Uganda would now be dropped. It is retained because (a) it is not an imported/medevac-only country —
  5 of its 20 confirmed cases were **locally acquired** (the index case's driver, health workers of
  the admitting private facility, contacts), so genuine in-country transmission occurred, and (b) the
  completeness of its now-frozen cumulative totals is still a meaningful, estimable quantity. Its six
  rows must therefore be read as a **retrospective ascertainment estimate for a closed episode**, not
  as an active-transmission nowcast. This is a change from the 2026-07-28 run, when Uganda was
  `silent` and not yet declared over.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care doctor returning from
  Bunia, notified 24 June 2026), recovered, no secondary transmission; `status: silent`.
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in Bunia,
  treated in the Frankfurt high-level isolation unit); medevac only, no local transmission.
* Both are single imported / medevac cases with complete ascertainment by construction, so no
  underreporting estimate is meaningful for them.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution; Nishiura et al. 2009, Russell et al. 2020):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is
than death ascertainment — the "missed milder cases" signal. It gives only the *ratio*, so `q` is
built bottom-up from where deaths occur and how they are captured, and `p` is then recovered from the
ratio and blended with an independent surveillance-funnel prior. Because the estimand is the
*permanent* undercount, a final step credits back the share of the currently-missing stock that
retrospective reconciliation will still recover (§3.6). Everything is propagated by Monte Carlo
(600 000 draws).

Reproducibility (scripts committed under `scripts/`):

* `scripts/underreporting_2026-08-04_cfr_adj.py` — delay-adjusted CFR from the in-repo INSP series.
* `scripts/underreporting_2026-08-04_mc.py` — the Monte Carlo producing the reporting-rate quantiles.
* `scripts/underreporting_2026-08-04_write_csv.py` — writes the CSV and runs the full self-check.

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across sitrep gaps)
and `F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed
deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and death are
notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean 6 d
(sd 4 d), with `w0` set to the non-CTE share of confirmed deaths (§3.3).

* Crude CFR 0.4490 → **delay-adjusted CFR = 0.4759** at `w0 = 0.59, μ = 6 d`.
  Effective denominator 3 587 of 3 802 reported cases (94.4 %) — right-censoring is small precisely
  because most deaths are ascertained *at* death.
* Sensitivity: 0.4659 (`w0 = 0.59, μ = 4 d`) to 0.5084 (`w0 = 0.45, μ = 9 d`); 0.4650 at
  `w0 = 0.75, μ = 6 d`.
* Sampled as **N(0.476, 0.026) truncated [0.40, 0.58]**. The sd (raised from 0.025 last week)
  absorbs the distortion the batch-reporting spikes impose on the incidence curve (§3.6).

Corroboration from WHO's own series: the crude confirmed CFR rose **32.1 % → 36.6 % (5→12 July) →
39.9 % (19 July) → 44.1 % (26 July)**, which WHO attributes to "persistent delays in case detection,
referral and access to treatment together with the continued predominance of community deaths" —
i.e. WHO reads the rise as an ascertainment artefact, not increased virulence.

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (BDBV was the second least lethal of the
four ebolaviruses; Zaire 66.6 %, Sudan 48.5 %).
*Source:* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease, 1976–2022: a meta-analysis of
global data.* J Infect Public Health 2024;17(1):25–34. doi:10.1016/j.jiph.2023.10.020, PMID 37992431.
(verified this run: https://pubmed.ncbi.nlm.nih.gov/37992431/)

Supporting primary BDBV benchmarks (web, verified this run):

* 2007 Uganda BDBV index outbreak — **17/43 = 40 %** among cases confirmed from acute-phase samples;
  ~25 % crude across all putative cases (the 13 convalescent-only diagnoses are survivors by
  definition). MacNeil A, et al. *Proportion of deaths and clinical features in Bundibugyo Ebola virus
  infection, Uganda.* Emerg Infect Dis 2010;16(12):1969–72. doi:10.3201/eid1612.100627
  (https://wwwnc.cdc.gov/eid/article/16/12/10-0627_article).
* 2012 Isiro (Haut-Uélé, DRC) BDBV outbreak — 62 cases (36 confirmed, 21 probable, 5 suspect) with
  34 deaths, **CFR 54.8 %**; among the 52 documented patients, ETC-treated confirmed cases 9/18
  (**50.0 %**), community-detected confirmed cases 4/18 (22.2 %), community probable cases 15/16
  (93.8 %). Kratz T, Roddy P, Oloma AT, et al. PLoS ONE 2015;10(6):e0129333.
  doi:10.1371/journal.pone.0129333 (https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/).
  This last split is the cleanest illustration of the mechanism modelled here: *how* a case is
  detected drives its apparent CFR far more than the virus does.

The pooled 32.8 % is multiplied by a **severity uplift λ ~ N(1.15, 0.12) truncated [0.85, 1.60]**,
because the present setting is worse than the historical pooled average:

* No licensed BDBV vaccine — Phase I evaluation of candidate BDBV vaccines is only under way in the
  United Kingdom (WHO, 26 July, `pharma_summary.json`); no proven therapeutic — the PARTNERS trial of
  MBP134/remdesivir began 2 July 2026 and had **22 participants under follow-up on 1 August** (19 on
  product or placebo, 3 on remdesivir).
* ~59 % of confirmed deaths still occur before or outside a treatment centre (§3.3).
* North Kivu treatment centres saturated: occupancy 143.3 % (30 July), 139.0 % (31 July),
  128.4 % (1 Aug), 131.9 % (2 Aug), with bed capacity unreported for seven consecutive cycles; only
  4 of its 11 health zones supplied with case-management inputs and **no** North Kivu health zone free
  of IPC stockouts; intra-treatment-centre mortality 35 %.
* Only **181 of Ituri's 1 170 health facilities (15 %)** have a functional triage unit.
* Counterweight (why λ is not larger): Ituri's own occupancy fell to 57.0–63.9 % as national capacity
  grew from 941 to 1 050 beds, cumulative recoveries reached 727, and Ituri's provincial CFR is
  41.7 % — close to the Isiro ETC figure of 50 % and the MacNeil acute-phase figure of 40 %.

→ **CFR_true = 0.3755 (50 % 0.338–0.415; 90 % 0.288–0.476)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.3755/0.4759 = 0.789 (90 % 0.597–1.000)**, capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture route,
so cases cannot be better ascertained than deaths here.

Provincial cross-check of the same signal (INSP, 2 August): case fatality **68.8 % in North Kivu vs
41.7 % in Ituri** — a 27-point gap INSP reads explicitly as "the mark of very late detection", with
Haut-Uélé 55.7 %, Tshopo 71.4 %, South Kivu 33.3 %, Beni 80.7 % and Butembo 78.3 %. Case
ascertainment, not virulence, is what varies.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths**

| Measurement | Value | Source |
|---|---|---|
| WHO, 7 reporting days 20–26 July | **186 / 296 = 62.8 %** community, 110 (37.2 %) in designated treatment or care centres | `context_summary.json` |
| INSP daily national split, 26 Jul → 1 Aug | 18/32 (56.3 %), 21/50 (42.0 %), 11/24 (45.8 %), 20/34 (58.8 %), 20/36 (55.6 %) → **90/176 = 51.1 %** | `context_summary.json` |
| North Kivu, cumulative at 2 Aug | **209 / 285 = 73.3 %** community | `context_summary.json` |
| Ituri daily share of its own confirmed deaths, 26 Jul → 2 Aug | 60.9 %, 51.6 %, 35 %, 60.0 %, 56.5 %, 60.9 % → mean **54.2 %** | `context_summary.json` |

Burden-weighted reconstruction (death shares: Ituri ≈ 82.6 %, North Kivu 285/1 707 = 16.7 %,
Haut-Uélé 34/1 707 = 2.0 %):
`0.542 × 0.826 + 0.733 × 0.167 + 0.85 × 0.020 = 0.448 + 0.122 + 0.017 = 0.587`.
The INSP daily itemisation is known to be incomplete (26 Jul–2 Aug itemised deaths sum to 213 against
a cumulative rise of +270, the difference being the 28–29 July gap and retrospective additions, which
skew community), so the truth sits between 51.1 % and 62.8 %.
→ **ρ ~ N(0.59, 0.05) truncated [0.45, 0.75]** (2026-07-28 prior used 0.654).

**`a` — capture probability of a death *inside* a CTE / after admission.** Near-complete: those
patients are already confirmed inpatients with recorded outcomes. → **Beta, mean 0.97
(90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches the
body → post-mortem swab taken → tested).

*Downward evidence*
* Ituri swabs per death alert: 47/78 = **60.3 %** (26 Jul), 42/96 = **43.8 %** (30 Jul, 72 new + 24
  carried), 34/71 = **47.9 %** (1 Aug), 60/99 = **60.6 %** (2 Aug) — mean ≈ 53 %; and only **13–16 of
  Ituri's 32 health zones report** safe-burial data at all (40.6–50 %).
* Safe-and-dignified burials performed per alert in Ituri: 56 % (30 Jul, 12 failed and 31 postponed),
  68 % (1 Aug), 82 % (2 Aug).
* **INSP's first-ranked challenge on every reporting day from 21 July to 2 August** is "reluctance
  towards post-mortem sampling (safe burials and swabs), community resistance and insecurity
  targeting the burial teams (attack at the Muchanga bridge, paralysis of activities at Nyankunde)",
  with the stated impact "delayed confirmation, **under-estimation of cases** and disruption of key
  activities".
* Burial refusals persist: 6 in Ituri on 26 July (Nyankunde 3, Rwampara 1, Mandima 1, Mongbwalu 1);
  **9 on 2 August** (Nia-Nia 5, Mandima 2, Bunia 1, Nyankunde 1).
* Burial-team incidents: on 29 July the team plus security escort was set upon at Kasitu (6 km from
  Beni) while interring a confirmed case and **the population handled the body**, warning shots needed;
  public-order disturbance at the Paida cemetery (26 July); an ambulance ransacked at Beni (1 Aug).
  Community resistance in Ituri registered and **never lifted** (14 instances in Bunia on 30–31 July,
  1 at Nyankunde on 1–2 Aug, INSP attributing it to late arrival of the burial teams).
* Community actors in North Kivu raised only **180 of 450 expected suspected-case alerts (40 %)**
  on 1 August.
* Haut-Uélé presented **no alert-management slide at all** on 1 and 2 August (indicators "not
  available", excluded from national totals); Tshopo transmitted **no deck at all** for 2 August;
  detection of community deaths there depends on physically reaching remote populations (an
  exploratory visit to the Nazareth pygmy encampment at Telly, Isiro, on 2 August raised a specific
  community-death alert that would otherwise not exist).
* Tshopo: a body was **forcibly removed from the Makiso-Kisangani general referral hospital morgue**
  with no documented operational follow-up; the PK 17 community continues to question the circulation
  of bodies; Kabondo contact follow-up blocked at 0 %.

*Upward evidence*
* Ituri cumulative 20 May – 1 Aug: **2 629 safe-and-dignified burials on 3 247 death alerts = 81.0 %**.
* North Kivu swabs **essentially every body it is alerted to**: 39/42 (27 Jul), 33/33 (30 Jul),
  33/33 (1 Aug), 42/42 (2 Aug) bodies swabbed and secured — a marked improvement on the volatile
  0–100 % of the previous week.
* Bodies intercepted at points of control are swabbed (1/1 = 100 % on 31 July); 100 % of Ituri's 60
  and North Kivu's 18 points of entry/control activated, 96.9–98.1 % of 195 000–246 000 daily
  travellers screened.
* Diagnostic capacity expanded: **19 laboratories and testing units** operational across five
  provinces plus INRB Kinshasa and INRB-Goma (WHO, 29 July, up from 16 on 19 July), 54 laboratory
  experts deployed (~5 per facility), 2 496 PCR kits and 14 000 RadiOne tests distributed, and the
  **North Kivu laboratory backlog fully cleared**.
* Ituri decontamination discipline is high where measured: all 53 rings opened around cases
  decontaminated on 2 August, and all 5 health facilities that hosted a confirmed case within 48 h.

→ **`s` ~ Beta, mean 0.71 (90 % 0.50–0.88)** (2026-07-28 prior 0.68, 90 % 0.45–0.87).

**`κ` — residual loss ~ N(0.955, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period (the
cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated on social media before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced **45 previously unnotified community deaths** against 57 hospital deaths) and (ii) deaths
epidemiologically linked but never laboratory-confirmed, excluded from the confirmed count (56
potential probable cases under validation on 17 June; INSP's standing footnote that suspected
community deaths remain "under in-depth investigation for possible reclassification as non-cases or
probable cases"). Nudged up from 0.95 because the fixed pre-detection deficit is now diluted by a
cumulative 19 % larger than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`,
the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.59 × 0.97) / (0.41 × 0.71) = 0.5723 / 0.2911 = 1.966
q_gap = κ · (a + s·R)/(1 + R) = 0.955 × (0.97 + 0.71×1.966)/2.966
      = 0.955 × 2.3659/2.966 = 0.955 × 0.7977 = 0.762
```

→ **q_gap (current death gap) = 0.766 (50 % 0.701–0.819; 90 % 0.592–0.880)**.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.766 × 0.789 ≈ 0.60`
→ **0.595 (90 % 0.413–0.792)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: INSP reads North
Kivu's 27-point excess case fatality as "very late detection" and (13–14 July) as "compatible with
late detection of cases and **under-notification of less severe forms**"; WHO attributes the CFR rise
from 32.1 % to 44.1 % to detection, referral and access delays plus the predominance of community
deaths.

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.58 (90 % 0.31–0.82)** — raised from 0.55 last week, chiefly on the Ituri positivity
collapse below.

*This outbreak's funnel metrics at the anchor*

| Indicator | Value | Direction |
|---|---|---|
| National contact follow-up (vs a 95 % operational threshold) | **79.2 % on 2 Aug** (14 466 / 18 276); trend 77.8 % (25 Jul) → 78.9 % (27) → 75.3 % (30) → 80.1 % (1 Aug) → 79.2 % (2 Aug) | worse |
| Where the follow-up gap sits | Ituri 82.1 % but 3 zones hold 76.5 % of the 2 062 unseen (Mangala 904 unseen / 43.7 %, Fataki 122 / 51.8 %, Bunia 552 / 61.8 %); North Kivu 74.7 % with 152 lost and **915 never seen**; Haut-Uélé 66.7 %; Tshopo not reported | worse |
| Health zones with cumulative confirmed cases but **no contact listed at all** | **Kambala, Logo, Damas** (Ituri), 2 Aug | worse |
| Share of confirmed cases attached to a registered contact | **~15–20 % cumulatively** (INSP, 12 July; 0 of 27 new Ituri cases that day); WHO (5 July): only **32.4 %** detected through contact follow-up, ">40 % by late June", so "a substantial number of infections continued to occur outside known contact lists" | worse |
| Alerts investigated within 24 h, national | 82.7 % (26 Jul), 80.1 % (27), 84.1 % (30), 78.7 % (31), 87.2 % (1 Aug), **92.0 % (2 Aug)** — but the 1–2 Aug national totals cover only **4 and 3 of the 5 affected provinces**, so the apparent gain is partly compositional | ambiguous |
| Apparent test positivity, **Ituri** | **51.3 % (25 Jul, previous anchor) → 42.2 % (27 Jul) → 25.7 % (30) → 27.1 % (31) → 23.1 % (1 Aug) → 25.2 % (2 Aug)** — the testing net roughly doubled its reach in the epicentre, which holds 87.2 % of cumulative cases | **better** (largest single improvement of the week) |
| Apparent test positivity, **North Kivu** | 3.0–4.2 % (WHO, 26–29 Jul, backlog cleared) → 9.4 % (31 Jul) → 14.4 % (1 Aug) | worse |
| Laboratory decentralisation still missing | proximity laboratories still to be installed at Rwampara, Fataki, Bambu-mine, Boga, Mambasa and Butembo — INSP challenge with stated impact "long confirmation delays and **undetected transmission**"; Haut-Uélé had received/analysed **no sample at all** to 27 July and analysed only 8 of 17 on 31 July | worse |
| Functional triage | **181 of 1 170 Ituri health facilities (15 %)** | worse |
| Community alert generation | North Kivu community actors raised **180 of 450 expected alerts (40 %)** on 1 Aug | worse |
| Absconding / refusal of care | Ituri escapes 1 (26 Jul), 5 (27), 2 (30), 1 (31), 4 (1 Aug), 2 (2 Aug); an escapee recovered at Pawa, Haut-Uélé (2 Aug); 4 of 33 Bunia ambulance trips were refusals (30–31 Jul); a North Kivu couple categorically refused transfer and requested home sampling (30 Jul); **1 633 of 60 233 North Kivu travellers (2.7 %) refused screening** (25 % at Mususa) | worse |
| Household decontamination within 48 h, Ituri | 34.6 % (34/98, 1 Aug), 38.9 % (53/136, 2 Aug) | worse |
| DHIS2 record completeness | INSP's published analyses rest on partial tracker extracts: notification-week curve **2 931/3 360 (87.2 %)**, symptom-onset curve **2 567/3 360 (76.4 %)**, mortality pyramid **864 of 1 487 confirmed deaths (58.1 %)**; 17 Ituri cases still unallocated to any health zone (WHO, 26 Jul) | worse |
| Insecure / inaccessible zones | "Insecurity and limited access (**CODECO, ADF**)" is a standing INSP ranked challenge with the stated impact "restricted operations"; no M23-related access gap is recorded in-repo for this outbreak | worse |

*External benchmarks used to centre and widen the prior (all verified this run)*

* Gignoux E, et al. *Use of capture–recapture to estimate underreporting of Ebola virus disease,
  Montserrado County, Liberia.* Emerg Infect Dis 2015;21(12):2265–7. doi:10.3201/eid2112.150756 —
  MOHSW 227 cases and ETU 99 cases with 25 in both ⇒ estimated **876 (95 % CI 608–1 143)**, i.e.
  reporting ≈ **0.26 (0.20–0.37)**, "at least 3-fold higher than reported": the early-epidemic worst
  case. (https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/)
* Whitesell A, et al. *Novel use of capture-recapture methods to estimate completeness of contact
  tracing during an Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis
  2021;27(12) — the closest available DRC-specific benchmark: **99 % (95 % CI 99–99) completeness at
  the contact-listing stage but only 48–49 % (95 % CI 43–55) of case-patients with infected contacts
  detected**, i.e. listing works and *follow-up* is where cases are lost. That is exactly the split
  seen here (18 276 contacts listed, 79.2 % seen).
  (https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article)
* Dalziel BD, et al. *Unreported cases in the 2014–2016 Ebola epidemic.* PLoS Negl Trop Dis
  2018;12(1):e0006161 — reporting rates inferred from **6 491 safe-and-dignified burials of which 386
  (9.6 %) swabbed positive** (the same data stream that exists here): 0.68 (CI 0.45–0.73) Western Area
  Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali on 20 Oct 2014, rising to ≥0.83 in all
  districts by 30 Mar 2015 — i.e. reporting improves markedly as a response matures.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived underreporting correction
  factor **2.5** (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.595 + 0.35·ln 0.586)` → **p_gap (current case gap) = 0.582
(50 % 0.518–0.648; 90 % 0.428–0.738)**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss. For the first time WHO quantifies that flow:

> of the **839 additional confirmed cases and 470 additional confirmed deaths** reported since
> 19 July, **272 cases (32.4 %) and 174 deaths (37.0 %)** were identified through **retrospective
> data reconciliation (batch reporting)** and therefore do not necessarily represent new infections
> or deaths that occurred during the reporting period (WHO, week to 26 July 2026).

Corroborating in-repo events: the 22 July integration of the Ituri and North Kivu provincial
databases moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in one day; harmonisations of −2 (26 Jul,
Katwa) and +11 (27 Jul) North Kivu deaths; 7 Haut-Uélé deaths integrated on 30 July; on 2 August
North Kivu's retained cumulative (414/285) diverges from a carry-forward (418/271) through
reclassifications at Katwa (+6 cases, +14 deaths) and Butembo (−1, +2), so cumulative deaths advanced
23 while only 14 occurred in 24 h, "the remaining **nine being earlier deaths attached
retrospectively**"; Wanie-Rukula (Tshopo, case confirmed 29 July) is still excluded from the
cumulative pending harmonisation, and the 1 August provincial table shows "50 of 140" health zones
against 49 in the narrative.

*Stock–flow calibration.* If the pending-reconciliation stock ≈ weekly batch flow × reconciliation
lag, then at 272 cases/week and a 2–3-week lag the pending stock is ≈ 540–820 cases, against a missing
stock of `3 802/0.582 − 3 802 ≈ 2 730` cases ⇒ β ≈ **0.20–0.30**. Taking the conservative end and
widening:

→ **β ~ Beta, mean 0.18 (90 % 0.05–0.36)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`.

The same arithmetic applied to deaths (174/week × 2–3 weeks ≈ 350–520 against a missing stock of
≈ 520) would give an implausible β_d near 1. The resolution is visible in the INSP text quoted above:
part of the death backfill is deaths of **already-counted cases** being attached retrospectively —
outcome ascertainment, not recovered undercount. β_d is therefore set equal to β_c by judgement
rather than read off the 174 (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.582 + 0.18 × 0.418 = 0.657   (MC median 0.659)
q_DRC = 0.766 + 0.18 × 0.234 = 0.808   (MC median 0.809)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.659** (0.598–0.717) | 0.509–0.794 | **1.52×** (1.26–1.96) |
| deaths | **0.809** (0.754–0.855) | 0.657–0.906 | **1.24×** (1.10–1.52) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **5 770** (90 % 4 790–7 470) ⇒ ≈ **1 970 cases never captured**;
true deaths ≈ **2 110** (90 % 1 885–2 600) ⇒ ≈ **400 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 2 110/5 770 = **36.6 %**
(MC 37.2 %, 90 % 29.2–44.9 %), reproducing the benchmark 32.8 % × 1.15 = 37.7 % by construction of
the identity — while the *observed* confirmed CFR of 44.9 % is fully explained by 34 % of cases and
19 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained ~1.23× better than cases because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is running at scale
(2 629 burials on 3 247 alerts cumulatively in Ituri; ~100 % of North Kivu's alerted bodies swabbed).
A case is captured only if someone raises an alert, the alert is investigated within 24 h, and a
sample is collected and tested. Mild and moderate illness in a population where only 15 % of
facilities can triage, 2.7 % of travellers refuse screening, patients abscond daily and community
actors raise 40 % of expected alerts is invisible to that funnel; a corpse in a monitored health zone
usually is not.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it is
the same person), `z_c ~ Gamma(mean 1.60, 90 % 0.18–4.21)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.30, 90 % 0.02–0.85)` further never-ascertained deaths, truncated at `z_d ≤ z_c`.

**The load-bearing fact:** WHO reports Uganda as **21 cases (20 confirmed + 1 probable) including
3 deaths (2 confirmed + 1 probable), CFR 14.3 %**, while the national MoH dashboard and Africa CDC
report the confirmed counts 20 / 2 (CFR 10.0 %). Taking WHO's probable at face value gives an
arithmetic floor of **2/3 = 0.667 for the death reporting rate and a ceiling of 20/21 = 0.952 for
cases**. A single probable death out of three therefore dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of 2 242
samples, 13 July) — the mirror image of Ituri's 25–51 %; **594 of 604 alerts verified (98.3 %)**;
Africa CDC reports **all 831 listed contacts as having completed 21-day follow-up** with none under
active monitoring (the MoH dashboard records 821 of 831 completed and 0 active — a minor
discrepancy, both indicating a closed contact list); complete outcome ascertainment (18 recovered +
2 died = 20); **all suspected cases reclassified after investigation**, so no residual suspect
backlog; four laboratories activated (7 June) plus two mobile laboratories at Bwera and Arua;
2 482 persons tested and 5 465 travellers screened; a 7-1-7 Early Action Review completed; the 42-day
countdown ran from 16 July with **no new transmission signal** and the MoH declared the outbreak over
on 28 July 2026.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from DRC**
through cross-border care-seeking and trucking, the last being a truck driver who became symptomatic
15 June, entered on 19 June and was isolated only on 20 June; informal cross-border movement plus a
documented DRC-side belief that "a cure is available in Uganda" driving unmonitored crossings; case 2
treated for suspected malaria before recognition; contact-follow-up completeness reported
inconsistently in late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing
presentation; and Africa CDC's continued warning that the affected DRC zones on the border (Mahagi,
Aru, Ariwara) sustain importation risk.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike the DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and it says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.905** (0.868–0.932) | 0.798–0.954 | **1.10×** (1.05–1.25) | ≈ 22 (21–25) |
| deaths | **0.651** (0.616–0.685) | 0.551–0.769 | **1.54×** (1.30–1.81) | ≈ 3.1 (2.6–3.6) |

**Why cases and deaths differ (Uganda) — and why the ordering is the *opposite* of DRC.** In DRC the
missing burden is mild cases that never presented, so cases are worse ascertained. In Uganda the
mild-case funnel was short and sensitive (urban Kampala metro, 0.89 % positivity, closed contact
lists, all suspects adjudicated), so only ~1–2 cases out of 22 are plausibly missing. The death gap
is not a surveillance gap at all but a **laboratory-confirmation gap on a single known death**: WHO's
probable death is a documented, epidemiologically linked fatality that never obtained a positive
laboratory result and is therefore excluded from the confirmed count of 2. With a denominator of
three, that one classification decision produces a 1.5× factor. This is why the death interval is
wide relative to the cases interval and must be read as "the probable death counts, or it doesn't",
not as a fine-grained percentage.

## 6. What changed since the 2026-07-28 prior, and why

| Item | 2026-07-28 | 2026-08-04 | Why |
|---|---|---|---|
| DRC anchor | 2026-07-25, 3 200 / 1 405, CFR 43.9 % | 2026-08-02, 3 802 / 1 707, CFR 44.9 % | refreshed INSP series (SitRep n°080) |
| Uganda status | `silent`, formally affected, not declared over | **`ended`** — MoH declared the outbreak over **28 July 2026** | Africa CDC briefs No. 71, 74–76 |
| DRC delay-adjusted CFR | 0.478 | 0.476 | crude CFR rose (43.9→44.9 %) but the lower community-death share `w0` increases right-censoring, offsetting it |
| ρ (non-CTE share of reported deaths) | 0.654 | **0.59** | WHO 62.8 % for the week to 26 July and INSP daily 51.1 % for 26 Jul–1 Aug: more deaths now occur inside CTEs as capacity grew 941→1 050 beds and Ituri occupancy fell to 57 % |
| `s` (non-CTE death capture) | 0.68 (0.45–0.87) | **0.71** (0.50–0.88) | North Kivu now swabs ~100 % of alerted bodies (was 0–100 % and volatile); 19 laboratories vs 16; Ituri cumulative 81 % of alerts receiving a safe burial |
| Case-funnel prior (strand 2) | 0.55 (0.28–0.80) | **0.58** (0.31–0.82) | Ituri apparent positivity halved, 51.3 % → 23–27 %; NK backlog cleared; offset by NK positivity rising 4 %→14 %, 15 % triage coverage and three case-bearing zones with no contact list |
| κ | 0.95 | 0.955 | fixed pre-detection deficit diluted by a 19 % larger cumulative |
| **Backfill credit β** | *not applied* (flagged as uncertainty #3) | **0.18 (0.05–0.36)** | WHO quantified retrospective reconciliation for the first time: 272/839 cases and 174/470 deaths in the week to 26 July. Since the estimand is the *permanent* undercount, this recoverable stock must be credited back |
| **DRC cases factor** | 1.82 (1.41–2.57) | **1.52 (1.26–1.96)** | ≈ ⅔ of the move is the new backfill credit, ≈ ⅓ genuine ascertainment improvement — *without* β the current-gap factor is **1.72** |
| **DRC deaths factor** | 1.38 (1.16–1.91) | **1.24 (1.10–1.52)** | same; without β the current-gap factor is **1.31** |
| **Uganda cases factor** | 1.13 (1.01–1.56) | **1.10 (1.05–1.25)** | episode closed and adjudicated: narrower, marginally better |
| **Uganda deaths factor** | 1.04 (1.00–1.22) | **1.54 (1.30–1.81)** | **correction of my prior view, not new data.** WHO has reported 1 probable death alongside the 2 confirmed since 30 May; the previous run treated outcome ascertainment as complete ("18 recovered + 2 died = 20") and never netted that probable death into the denominator. 2/3 = 0.667 is the arithmetic consequence |

Direction of travel for DRC: the *current* gap narrowed only modestly (cases 1.82 → 1.72, deaths
1.38 → 1.31); the larger headline move is a reframing onto the permanent-undercount estimand now that
the backfill flow is measurable.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this setting
   truly kills ~45–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of 54.8 %), then
   `p/q → 1` and case underreporting collapses toward the death figure (~1.25×). If the true CFR is
   at or below the pooled 32.8 %, case underreporting rises above 1.8×. This drives the 90 % interval
   of 1.26–1.96.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, which were themselves under-ascertained, so it probably overstates
   the CFR among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007
   Uganda cases (versus 40 % among acute-phase confirmed) is the closest all-case BDBV comparator and
   is well below 32.8 %. Understating CFR_true understates case underreporting; the wide λ range
   (0.85–1.60 ⇒ CFR_true 0.28–0.53) is what carries this in both directions.
3. **The backfill credit β is the weakest link and it moves the headline directly.** Set β = 0 and the
   DRC factors are 1.72 (cases) and 1.31 (deaths); set β = 0.36 (its 95th percentile) and they are
   ~1.37 and ~1.18. It is calibrated from a single WHO week and a 2–3-week assumed reconciliation lag
   that the repository does not measure. Both views are reported above so a reader can substitute.
4. **β for deaths is a judgement, not a measurement.** WHO's 174 retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   being attached retrospectively (outcome ascertainment). β_d is therefore set equal to β_c.
5. **`s` is not directly measured.** It is inferred from burial-pillar swab/alert ratios (44–61 % in
   Ituri, ~100 % in North Kivu), refusals (9 on 2 August) and insecurity events. A true
   capture–recapture estimate would need two overlapping line lists — e.g. safe-burial records versus
   the DHIS2 confirmed-case list — which the repository does not contain, and which is the single
   highest-value missing dataset here.
6. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET, et al.
   *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.* PLoS Negl
   Trop Dis 2016;10(11):e0005087 found **14/187 (7.5 %) seropositive** among exposed people in Sukudu,
   Sierra Leone, 12 of the 14 denying any symptoms, representing **25 % (95 % CI 14–40 %)** of that
   village's total caseload (verified this run). No BDBV serosurvey exists for the present outbreak.
7. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from relatively good
   in Bunia and Ituri generally (CFR 41.7 %, positivity 25 %, 87.2 % of the caseload) to poor in North
   Kivu (CFR 68.8 %, 73.3 % of its deaths in the community, positivity rising to 14 %, treatment
   centres at 132 % and bed capacity unreported for seven cycles) and to essentially unmeasured in
   Haut-Uélé and Tshopo (no alert-management data at all on 1–2 August; Tshopo transmitted no deck for
   2 August). The single national number is a burden-weighted average dominated by Ituri.
8. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read as
   "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained percentages.
9. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
   rate is reported as 1.0.

## 8. Self-check result

Run by `scripts/underreporting_2026-08-04_write_csv.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.954, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped, to
within rounding, for all four (country, metric) pairs; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all
12 rows; 6 rows per country; consistent `anchor_date` within each country; case and death reporting
rates differ materially in both countries; header matches the specification exactly and carries no
`horizon` / `days_from_anchor` column.
