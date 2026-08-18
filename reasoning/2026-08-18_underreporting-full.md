# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-08-18
**Output:** `forecasts/underreporting/2026-08-18_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `forecasts/underreporting/2026-08-18_underreporting_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will never be
captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate and **not** a
four-week forecast of counts, regime or spillover. There are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv`, `2026-08-04_full.csv`,
`2026-08-11_full.csv` and `reasoning/2026-08-11_underreporting-full.md` — used as priors and
explicitly compared against in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-08-15** | **4 945** | **2 325** | `data/processed/DRC_numerical_data_daily.csv` (last row); provenance `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` for 2026-08-15, INSP SitRep n°093, `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/`, PDF `SitRep_MVEBDB_093_15_08_2026.pdf`; `data/spread-summaries/spread_summary.json` attributes 4 945 / 2 325 and case fatality 47.0 % to SitRep n°093 for the **reporting day 15 August 2026** |
| Uganda | **2026-08-08** | **20** | **2** | `data/spread-summaries/spread_summary.json` (Africa CDC executive situation brief **No. 83**, reporting date 8 August 2026, the latest in-repo mention, which retains Uganda's 20 / 2 / 18 recoveries "only as a historical continental total"); same values in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date: 2026-07-28`) |

Supporting DRC figures at the anchor (INSP SitRep n°093 via `spread_summary.json`): 1 040 recoveries;
**Ituri 4 194 / 1 838 (CFR 43.8 %)**, **North Kivu 596 / 417 (70.0 %)**, Haut-Uélé 138 / 62 (44.9 %),
Tshopo 13 / 6 (46.2 %), South Kivu 3 / 1 (33.3 %), Bas-Uélé 1 case; **six** affected provinces,
**55 of 151 health zones (36.4 %)** and 246 of 3 104 health areas; 101 new confirmed cases and
53 confirmed deaths in 24 h; Ituri 548 patients on 991 beds (55.3 %), 31 critical.
Supporting Uganda figures (`numerical_data_uganda_numerical_values.csv`): 18 recoveries, 15 imported /
5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of which 821 completed
21 days, 604 alerts of which 594 verified, 2 482 persons tested, 5 465 travellers screened.

**Crude confirmed CFR, DRC, at the anchor:** 2 325 / 4 945 = **47.02 %** (INSP states 47.0 %).

**Three in-repo data corrections applied** (implemented in `load_drc_series()` in the model script):

1. The CSV row dated **2026-08-06** carries `cases=5, deaths=53, recovered=3, suspected=4`. These are
   not cumulative values; the metadata JSON's `insp_gap_fallbacks` block shows a failed grid parse of
   the INSP fallback. **Dropped.**
2. The CSV row dated **2026-08-08** carries 4 209 / 1 916, which INSP SitRep n°085 and Africa CDC
   brief No. 82 both attribute to the **reporting day 7 August 2026** (the CSV date is the publication
   date). It is **re-dated to 2026-08-07**, and the reporting days **5, 6 and 8 August**, absent from
   the CSV, are filled from `spread_summary.json`: n°083 = 4 053 / 1 850, n°084 = 4 120 / 1 887,
   n°086 = 4 294 / 1 960.
3. The rows dated **2026-08-12, -13, -14** have the confirmed-deaths and recovered columns
   **transposed**: the third column (2 184 / 2 214 / 2 272) is the death series, confirmed as such by
   INSP SitRep n°090, n°091 and n°092 in `spread_summary.json`. The death column is taken from the
   third field for those three dates only; 2026-08-15 is already in the correct order.

**Source reconciliation on matching dates.** INSP and Africa CDC agree on the daily cumulative
totals throughout 8–15 August (n°086/No. 83 = 4 294 / 1 960; n°087/No. 84 = 4 381 / 2 011;
n°088/No. 85 = 4 449 / 2 061). Where they differed earlier (5 August: INSP 1 850 deaths vs Africa CDC
1 851) **INSP, the national authority, is retained**. WHO's latest in-repo weekly is still **external
situation report 12, data as of 2 August 2026** (3 802 / 1 707, CFR 44.9 %), which the repository
records as reporting the same national totals as INSP for that date; no WHO report 13 is in-repo, so
every WHO figure used below carries its 2 August vintage explicitly. For Uganda the MoH dashboard and
Africa CDC give the confirmed 20 / 2 (CFR 10.0 %) while **WHO carries 21 cases / 3 deaths (CFR 14.3 %)**
because it additionally counts **1 probable case = 1 probable death**; this is a case-definition
difference, not a count disagreement, and WHO — the more authoritative source on classification — is
followed for the probable, which is load-bearing for the Uganda death estimate (§5).

Qualitative evidence comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `health_system`, `security_access`,
`risk_assessment`, `population_mobility`, `funding_resources`), `data/spread-summaries/spread_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json` (underlying
sources INSP, WHO AFRO, Africa CDC). **No current-outbreak figure in this document comes from the
web**; the web was used only to re-verify the published methods and benchmarks cited in §3.

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.** `spread_summary.json`
  carries DRC as `status: active` with last confirmed case 2026-08-15. The outbreak reached a **sixth
  province, Bas-Uélé** (Buta health zone, 1 case, 12 August) and a 55th health zone (Tshopo health
  zone, 13 August); daily confirmations over the anchor week were 85, 87, 68, **118 (the highest
  single day of the outbreak)**, 100, 62, 116, 101. WHO (2 August) judges it "continues to expand
  rapidly", the largest Bundibugyo virus disease outbreak ever recorded and the second largest Ebola
  disease outbreak in history, still in an expansion phase.
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries Uganda as
  `status: ended`; the MoH declared the outbreak over on **28 July 2026**, and Africa CDC briefs
  No. 74–83 (through the reporting date 8 August) repeat that its 20 / 2 are retained "only as
  historical continental totals" and "are not included in DRC operational indicators". WHO external
  situation report 12 records the full 42 days elapsed since the last confirmed case of 21 June, the
  last patient discharged 16 July, and all contacts through 21-day follow-up.
  *Judgement call (unchanged from 2026-08-04 and 2026-08-11):* under a strict reading of
  "active/ongoing transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired** — and (b) the
  completeness of its now-frozen cumulative totals remains a meaningful, estimable quantity. Its six
  rows must be read as a **retrospective ascertainment estimate for a closed episode**, not as an
  active-transmission nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician returning
  from Bunia, notified 24 June 2026), recovered, no secondary transmission; `status: silent`.
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in Bunia,
  treated at Frankfurt University Hospital); medevac only, no local transmission.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so no
  underreporting estimate is meaningful for them.
* **South Kivu** remains inside the DRC estimate but contributes nothing: 66 days without a new
  confirmed case at the anchor (last case 10 June), 3 cumulative cases.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is than
death ascertainment — the "missed milder cases" signal. It yields only the *ratio*, so `q` is built
bottom-up from where deaths occur and how they are captured, `p` is recovered from the ratio and
blended with an independent surveillance-funnel prior, and a final step credits back the share of the
currently-missing stock that retrospective reconciliation will still recover (§3.6). Everything is
propagated by Monte Carlo (600 000 draws, seed 20260818).

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
reconciled in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across
sitrep gaps) and `F` the CDF of the delay from *case report* to *death report*. Because a majority of
confirmed deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and
death notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with
mean 6 d (sd 4 d), `w0` set to the non-CTE share of confirmed deaths (§3.3).

*Method source (re-verified this run):* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP,
*Early epidemiological assessment of the virulence of emerging infectious diseases*, PLoS ONE
2009;4(8):e6852, PMID 19718434; implemented as `cfr_static()` in the epiverse-trace **cfr** package
(https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html, which states the
`u_t` denominator-correction formula and cites Nishiura 2009 as its reference).

* Crude CFR 0.4702 → **delay-adjusted CFR = 0.4947** at `w0 = 0.59, μ = 6 d`.
  Effective denominator 4 700 of 4 945 reported cases (95.1 %) — right-censoring is small precisely
  because most deaths are ascertained *at* death.
* Sensitivity: 0.4804 (`w0 = 0.75, μ = 4 d`) to 0.5193 (`w0 = 0.45, μ = 9 d`).
* Sampled as **N(0.495, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR continues its monotone climb on the in-repo series — 25.5 % (21 Jun) →
32.1 % (5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul) → 44.1 % (26 Jul) → 44.9 % (2 Aug) → 45.5 %
(7 Aug) → **47.0 % (15 Aug)** — which WHO attributes to delayed case detection, referral and access to
treatment plus the continued predominance of community deaths, i.e. WHO reads the rise as an
**ascertainment artefact**, not increased virulence.

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species 60.6 %;
Zaire 66.6 %, Sudan 48.5 %).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431.

Supporting primary BDBV benchmarks (web, cited as background, both re-verified this run):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases (36 confirmed, 21 probable, 5 suspect),
  34 deaths, **CFR ≈ 54.8 %**; among documented patients, **ETC-treated confirmed 9/18 = 50.0 %**,
  community-detected confirmed 22.2 %, community probable 93.8 %. Kratz T, Roddy P, Tshomba Oloma A,
  et al. PLoS ONE 2015;10(6):e0129333, doi:10.1371/journal.pone.0129333. The cleanest illustration of
  the mechanism modelled here: *how* a case is detected drives its apparent CFR far more than the
  virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.

The pooled 32.8 % (sampled as N(0.328, 0.0367) from its 95 % CI) is multiplied by a **severity uplift
λ ~ N(1.15, 0.12) truncated [0.85, 1.60]**, because the present setting is worse than the historical
pooled average:

* **No licensed BDBV vaccine and no proven therapeutic.** `pharma_summary.json`: WHO reports Phase I
  vaccine-candidate evaluation only, in the UK and Canada (2 August); the WHO-supported **PARTNERS**
  trial (MBP134 / remdesivir, opened 2 July) had **60 participants** and **EBO-PEP** (obeldesivir
  post-exposure prophylaxis, opened 14 July) **41** as of 5 August.
* ~59 % of confirmed deaths still occur before or outside a treatment centre (§3.3).
* **In-hospital lethality at the periphery is extreme:** INSP for 14 August records **82.4 % at Pawa
  and 51 % at Isiro** (Haut-Uélé); North Kivu intra-treatment-centre mortality climbed 39 % (8–9 Aug)
  → 40 % (10 Aug) → **42 % (11 Aug)**; North Kivu IPC scorecards averaged **36.5 %** (12 Aug) and
  30–48 % over 8–10 August.
* **No standard CTE exists in any of Haut-Uélé's six affected health zones** (repeated 8–15 August);
  the Wamba transit isolation centre ran at **four times its capacity** (14 Aug); Bambu ran at 186 %
  and Nizi at 200 % occupancy for confirmed cases (13 Aug), with Bambu, Fataki, Nizi, Aru, Kilo, Logo
  and Kigonze saturated on 15 August; **four North Kivu health zones have no transit or treatment
  centre at all** (from 10 Aug).
* **Industrial action widened.** INSP attributes the collapse of ring opening and incomplete
  decontamination in Ituri to a **strike of the decontamination workers** (13, 14 and 15 August), the
  Kasenyi CTE failed to report on 12 August because of a strike, and non-payment of point-of-entry
  providers in Ituri, North Kivu and Haut-Uélé **caused a strike that deprived six Haut-Uélé points of
  control of reporting** (15 Aug).
* Counterweight (why λ is not larger): capacity genuinely expanded — the 80-bed **Kasenyi** CTE was
  inaugurated 9 August and a new **Mongbwalu** CTE on 14 August, taking Ituri to **991 beds at 55.3 %
  occupancy**; cumulative recoveries reached 1 040; and Ituri's provincial CFR is stable at 43.8 %,
  close to the Isiro ETC figure of 50 % and MacNeil's acute-phase 40 %.

→ **CFR_true = 0.376 (50 % 0.338–0.415; 90 % 0.288–0.476)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.759 (90 % 0.576–0.978)**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be
better ascertained than deaths here.

Provincial cross-check of the same signal (INSP SitRep n°093, 15 August): case fatality **70.0 % in
North Kivu vs 43.8 % in Ituri** — a 26-point gap INSP has read throughout as "the mark of very late
detection" — with Haut-Uélé 44.9 %, Tshopo 46.2 % and South Kivu 33.3 %. Test positivity points the
same way: on 15 August **Ituri 89/288 = 30.9 %** against North Kivu 8/133 = 6.0 %; nationally
21–23 % over 8–15 August (85/400, 87/405, 78/376, 118/516, 101/436). Case ascertainment, not
virulence, is what varies.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths**

| Measurement | Value | Source |
|---|---|---|
| WHO, **cumulative** at 2 Aug (latest WHO vintage in-repo) | **55.4 %** of all confirmed deaths occur outside designated treatment facilities | `context_summary.json` |
| INSP national daily split, 9 Aug | 34/51 = 66.7 % | `context_summary.json` |
| 10 Aug | 31/50 = 62.0 % | ″ |
| 11 Aug | 50/67 = 74.6 % | ″ |
| 12 Aug | 28/53 = **52.8 %** | ″ |
| 13 Aug | 14/30 = **46.7 %** | ″ |
| 14 Aug | 38/58 = 65.5 % | ″ |
| 15 Aug | 33/53 = 62.3 % (30 Ituri, 3 North Kivu) | ″ |
| Pooled 12–15 Aug | **113/194 = 58.2 %** (against 121/174 = 69.5 % at the previous anchor) | arithmetic |
| Pooled over all itemised days 3–15 Aug | 349/536 = 65.1 % | arithmetic |
| North Kivu death-alert origin, 12 Aug | **37/49 = 75.5 % in health-care establishments**, 8 community, 4 CTE | `context_summary.json` |

WHO's operational note matters here: "community deaths" means all deaths outside *designated*
treatment facilities, and **approximately 30 % of them occur in non-designated health facilities**
rather than literally in the community.

Cumulative-consistent arithmetic: `(0.554 × 1 707 + 0.647 × 618) / 2 325 = (945.7 + 399.8)/2 325 =`
**0.579**, where 0.647 = 328/507 is the pooled community share of the deaths itemised on 3, 4, 5 and
9–15 August and 618 = 2 325 − 1 707 is the death increment since WHO's 2 August cut-off. INSP's daily
itemisation is known to be incomplete and to skew community, so the truth sits a little above the
mechanical 0.579.
→ **ρ ~ N(0.59, 0.05) truncated [0.46, 0.75]** (2026-08-11 prior 0.60; 2026-08-04 prior 0.59).

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes (the 130 Ituri treatment-centre deaths "to be allocated"
by health zone on 15 August are inside the national total; only their geographic attribution is
pending). → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches the
body → post-mortem swab taken → tested).

*Upward evidence*
* **North Kivu still swabs essentially every body it is alerted to**: 49/49 (12 Aug), 52 of 53
  day-alerts (14 Aug), 37 of 39 (15 Aug) — pooled **98 %** on day-alerts, 85 % including carry-over.
* Ituri burial completion held up: 70/88 (12 Aug), 50/77 (13 Aug), 76/95 (14 Aug) — pooled
  **196/260 = 75.4 %**; last in-repo cumulative (5 Aug) **2 914 safe-and-dignified burials on 3 583
  death alerts = 81.3 %** since 20 May.
* Ituri swab volumes rose on 14 August: **69 bodies swabbed** (64 in households, 5 in facilities).
* Nationally on 15 August **33 community deaths were confirmed by swab** (30 Ituri, 3 North Kivu) —
  i.e. the entire community-death count of the day came through the swab route.
* Haut-Uélé swabbed all its alerted bodies on 12 (3/3) and 13 August (4/4).
* Security cover is being provided where needed: two public-order actions in North Kivu on 15 August
  escorted the burial team swabbing a community death to the Katwa morgue.

*Downward evidence — this week the signal deteriorated*
* **Ituri swab/alert ratio fell to 159/260 = 61.2 %** (50/88, 40/77, 69/95) from **215/304 = 70.7 %**
  pooled over the equivalent days of the previous week.
* **Haut-Uélé collapsed**: 7 death alerts → 4 burials (57.1 %) and 5 swabs on 14 August with **two
  bodies left in the community for want of sampling**; 8 alerts → 6 burials and **only one body
  swabbed** on 15 August, with a body **carried off by the community at Tuluba (Isiro)** that remains
  unswabbed.
* **Burial-pillar reporting completeness stayed thin**: Ituri's infection-prevention/burial reporting
  covered only **9 of its 14 reporting health zones** on 12, 14 and 15 August (10 of 29 = 34 % on
  7–8 Aug), and North Kivu 6 of 12 on 12–13 August — so the good swab/alert ratios above are measured
  on the reporting zones only.
* **Two provinces transmit no burial or alert data at all**: Tshopo was non-reporting on 13, 14 and
  15 August, and the newly affected **Bas-Uélé has never transmitted a single alert indicator** since
  it was affected on 12 August ("the province's epidemiological picture cannot be monitored from the
  outset of its involvement").
* Refusals and obstruction continue: burial-team refusals at Rwampara, Nia-Nia, Tchomia, Komanda,
  Mambasa, Aru and Mandima (13 Aug), four instances of resistance at Mangiva/Nia-Nia and youths
  barricading burial and decontamination activities at Pilipili/Mongbwalu (12 Aug), a family linked to
  a community death leaving for an unknown destination (12 Aug), refusal of the body bag at Kazebere
  (14 Aug), two failures from community resistance at Beni and Kalunguta (15 Aug), refusals in the
  N'sele and Tuluba health areas of Haut-Uélé (15 Aug), and refusal of sampling in Tshopo at Rekapi
  and PK 6 (12 Aug).
* Insecurity and assaults: insecurity at Komanda blocking rings (14 Aug), the head nurse of Apodo
  (Gombari) **assaulted** (15 Aug), growing insecurity at Baego in Bafwasende (15 Aug), 17 health
  areas still classified as problem zones in North Kivu (15 Aug), and a stockout of protective suits
  plus insecurity blocking **10 burials at Mangala** on 10 and 11 August.
* INSP's standing surveillance challenge remains community resistance to safe burials and post-mortem
  sampling, with the stated impact "delayed confirmation, **under-estimation of cases** and the
  continuation of transmission chains around deaths".

→ **`s` ~ Beta, mean 0.72 (90 % 0.53–0.88)** (2026-08-11 prior 0.74, 90 % 0.55–0.89). `s` sits above
the same-day swab/alert ratio because postponed swabs and burials are largely performed on following
days — the cumulative Ituri burial/alert ratio is 81.3 % — but below it in the two provinces that do
not report at all.

**`κ` — residual loss ~ N(0.960, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period (the
cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated on social media before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically linked but never
laboratory-confirmed and therefore excluded from the confirmed count. Nudged from 0.958 because the
fixed pre-detection deficit is now diluted by a cumulative 17.5 % larger than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`,
the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.59 × 0.97) / (0.41 × 0.72) = 0.5723 / 0.2952 = 1.938
q_gap = κ · (a + s·R)/(1 + R) = 0.960 × (0.97 + 0.72×1.938)/2.938
      = 0.960 × 2.3654/2.938 = 0.960 × 0.8051 = 0.773
```

→ **q_gap (current death gap) = 0.775 (50 % 0.716–0.824; 90 % 0.617–0.882)**, i.e. a current-gap
death factor of **1.29×**.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.775 × 0.759 ≈ 0.588` → MC median **0.580
(90 % 0.410–0.786)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: INSP reads North Kivu's
26-point excess case fatality as very late detection and concluded on 3 August that "transmission
still largely escapes the early-detection system"; WHO attributes the CFR rise to detection, referral
and access delays plus the predominance of community deaths.

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.55 (90 % 0.29–0.80)** — cut from 0.58 last week. The funnel's *headline* indicators
improved, but the week produced two new **quantified** measures showing that those headlines overstate
coverage, and the outbreak spread into a sixth province that reports nothing.

*This outbreak's funnel metrics over the anchor week*

| Indicator | Value | Direction |
|---|---|---|
| **Contact identification (new, decisive)** | Africa CDC, 10 Aug: the 82.7 % follow-up rate "reflects only the proportion of the 16 862 currently listed contacts being followed and not the completeness of contact identification", which it expects to be **78 000–118 000 contacts for the 1 958 cases of the previous three weeks**; each confirmed case has **about 8 contacts listed against a target of 40–60**, so "the actual contact-tracing rate is in the range of **12 to 18 %** of the expected" | **much worse** |
| **IPC rings opened around confirmed cases, Ituri (new)** | 19 of 143 (12 Aug), 19 of 163 (13 Aug), 23 of 115 (14 Aug), **21 of 171 (15 Aug)** — pooled **82/592 = 13.9 %**; INSP attributes the shortfall to the decontamination workers' strike, insecurity at Komanda, refusals at Kilo, insufficient teams (Bambu-mine, Mangala) and inputs (Mandima), and **addresses that could not be found** | **much worse** |
| National contact follow-up (threshold 85 %, target 95 %) | 84.6 % (8 Aug) → 86.7 % (9 Aug) → 82.7 % (10 Aug) → 82.4 % (11 Aug) → 84.2 % (12 Aug) → 82.6 % (13 Aug) → 83.2 % (14 Aug) → **85.3 % (15 Aug, 20 791/24 383)**; Ituri 89.8 %, Tshopo 100 %, North Kivu 79.0 %, **Haut-Uélé 61.8 %** with four zones not reporting | better (headline) |
| Investigation of validated suspected cases | 87.2 % (12 Aug), 94.5 % (13 Aug), 82.9 % (14 Aug), 80.5 % (15 Aug) — pooled **1 238/1 441 = 85.9 %**, against **68.8 % on 7 August** | **better** |
| Alert verification / volume | 1 531 → 1 679 → 1 699 → **1 730** alerts/day, ~91 % verified, but only **four of six provinces reporting** on 14–15 August | mixed |
| Geographic extension into unmonitored ground | **sixth province Bas-Uélé** (12 Aug) with every alert indicator "not available"; 55th health zone (Tshopo HZ, 13 Aug); Tshopo non-reporting 13–15 Aug | **worse** |
| Apparent test positivity, Ituri | **30.9 % on 15 Aug (89/288)** against 20.8–26.0 % in the previous week; national 21–23 % | worse |
| Laboratory decentralisation | only 1 of Haut-Uélé's 13 planned laboratories operational (Isiro); proximity laboratories still missing at Rwampara, Fataki, Bambu-mine, Boga and Mambasa — INSP's ranked challenge with the stated impact "long confirmation delays and **undetected transmission**" | worse |
| Points of entry / control | 87.9 % activation overall (94/107) on 15 Aug but **only 1 of Ituri's 11 strategic sites (9.1 %) functions without interruption**, Tshopo 7/20 at 51–57 % completeness, Haut-Uélé 10/38 (26.3 %) and a strike depriving six of its sites of reporting; detection yield near zero (9 alerts from 158 613–267 847 travellers screened per day); Haut-Uélé has **never notified a single alert** at its points of entry | worse |
| Refusals of screening | rising sharply: **2 139 (2.64 %) in North Kivu on 13 Aug, 2 035 (2.46 %) on 14 Aug, 2 187 (2.78 %) on 15 Aug**; 465 (1 %) in Haut-Uélé on 13 Aug; INSP attributes them to denial of the disease, fear of the handwashing water and **fear of being interned in a treatment centre** | worse |
| Absconding | **8 patients escaped from Ituri care structures among 116 exits on 15 Aug**; one at Masereka (North Kivu), cumulative 22 escapes there | worse |
| Late presentation | **7 of Ituri's 116 new admissions arrived in an advanced phase of illness** (15 Aug) | worse |
| Silent health zones re-activated | Damas and Kambala "relaunched for the regular transmission of their data" (14 Aug) | better |
| Record completeness | 130 Ituri treatment-centre deaths still "to be allocated" by health zone (15 Aug); INSP's most recent epidemic-curve week explicitly flagged as potentially incomplete | worse |
| Psychosocial reach | weak coverage in only **4 of the 14 Ituri health zones that notified cases** (15 Aug) | worse |
| Insecurity / access | assaults on staff (Apodo), growing insecurity at Baego (Bafwasende), 17 problem health areas in North Kivu. **No M23-related access gap is recorded in-repo for this outbreak** (grep over `data/` returns no match) | worse |

*External benchmarks used to centre and widen the prior (all re-verified this run)*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an Ebola
  outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis 2021;27(12) — contact
  tracing identified **~99 % of case-patients with any contacts but only ~49 % (95 % CI 43–55) of
  case-patients with infected contacts**, improving from 24 % (wave 1) to 48 % (wave 2); the authors
  conclude that "the contact follow-up component of contact tracing performed poorly in this setting".
  That is exactly the split seen here, and Africa CDC's 12–18 % elicitation figure says the *listing*
  side is failing here too. (https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article)
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease, Montserrado County, Liberia.*
  Emerg Infect Dis 2015;21(12):2265–7 — MOHSW 227 cases and ETU 99 with 25 in both ⇒ estimated
  **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**, "at least 3-fold higher than
  reported". (https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/)
* **Burial-stream back-calculation:** Dalziel BD, et al. *Unreported cases in the 2014–2016 Ebola
  epidemic.* PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  safe-and-dignified burials of which 386 (9.6 %) swabbed positive: 0.68 (0.45–0.73) Western Area
  Urban, 0.33 Bo, 0.27 Bombali in October 2014, rising to ≥0.83 in all districts by March 2015 —
  reporting improves markedly as a response matures.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.580 + 0.35·ln 0.553)` → **p_gap (current case gap) = 0.563
(50 % 0.501–0.626; 90 % 0.414–0.717)**, i.e. a current-gap case factor of **1.78×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for three consecutive weeks.** WHO quantified it once (week to
26 July: 272 of 839 case additions = 32.4 % and 174 of 470 death additions = 37.0 % from
retrospective reconciliation) and then stated (data as of 2 August) that the week's much smaller
proportional rises — 16.6 % in cases and 18.8 % in deaths — were due precisely to "the absence of the
large retrospective data reconciliation that had inflated the previous week's rise". Over 8–15 August
only **unit-level** corrections are visible in-repo:

* one Makiso-Kisangani (Tshopo) case registered on 14 August had been **omitted** from SitRep n°092
  and is added on 15 August (national cumulative rises by 102 while 101 new cases are reported);
* Mangobo rises from 1 to 2 cumulative cases with no entry in the day's new-case column;
* Haut-Uélé's cumulative was **harmonised with the provincial management team** on 12 August
  (deaths 51 → 55 against a single reported community death);
* 130 Ituri treatment-centre deaths await allocation **by health zone** — already inside the national
  total, so not a backfill of undercount at all.

Otherwise the daily cumulative increments track the reported daily new cases and deaths almost exactly
(cases +85, +87, +68, +117, +99, +62, +116, +102 against reported new cases of 85, 87, 68, 118, 100,
62, 116, 101; deaths +44, +51, +50, +67, +56, +30, +58, +53) — residuals of one or two units, not
batches.

*Stock–flow calibration.* Averaging the batch flow over four weeks (≈272, ≈0, ≈0, ≈2 cases) gives
≈ 70 cases/week; with a 2–3-week reconciliation lag the pending stock is ≈ 140–210 cases, against a
missing stock of `4 945/0.563 − 4 945 ≈ 3 840` cases ⇒ a mechanical β ≈ **0.04–0.05**.

→ **β ~ Beta, mean 0.10 (median 0.083; 90 % 0.03–0.26)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical 0.04–0.05
because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database integration moved
cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii) end-of-outbreak retrospective
review has recovered cases before in this very outbreak (45 previously unnotified community deaths at
Mongbwalu). The upper tail is kept generous for the same reasons.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.563 + 0.083 × 0.437 = 0.599   (MC median 0.608)
q_DRC = 0.775 + 0.083 × 0.225 = 0.794   (MC median 0.798)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.608** (0.547–0.669) | 0.460–0.753 | **1.64×** (1.33–2.17) |
| deaths | **0.798** (0.744–0.844) | 0.651–0.896 | **1.25×** (1.12–1.54) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **8 130** (90 % 6 570–10 750) ⇒ ≈ **3 185 cases never captured**;
true deaths ≈ **2 915** (90 % 2 595–3 570) ⇒ ≈ **590 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 2 915/8 130 = **35.9 %** (MC median 36.4 %,
90 % 28.3–44.1 %), reproducing the benchmark 32.8 % × 1.15 = 37.7 % by construction of the identity —
while the *observed* confirmed CFR of 47.0 % is fully explained by ~39 % of cases and ~20 % of deaths
never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.31× better than cases** because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is running at scale
(North Kivu swabs ~98 % of the bodies it is alerted to on the day; all 33 of the national community
deaths of 15 August were confirmed by swab; Ituri's cumulative burial/alert ratio is 81.3 %). A case
is captured only if someone raises an alert, the alert is investigated, a contact is listed and
followed, and a sample is collected and tested — and on the anchor week each confirmed case had
**~8 contacts listed against a target of 40–60** (Africa CDC putting true contact-tracing coverage at
**12–18 %** of expected), only **13.9 %** of Ituri's expected IPC rings were opened, Ituri's test
positivity ran at **30.9 %**, and two of the six affected provinces transmitted no alert data at all.
Mild and moderate illness is invisible to that funnel; a corpse in a monitored health zone usually is
not.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it is
the same person), `z_c ~ Gamma(mean 1.40, 90 % up to 3.80)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.27, 90 % up to 0.78)` further never-ascertained deaths, truncated at `z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 12 (data as of 2 August 2026) reports Uganda
as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable), CFR 14.3 %**,
while the MoH dashboard and Africa CDC (brief No. 83, 8 August) report the confirmed 20 / 2
(CFR 10.0 %). Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for the
death reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of three
dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of 2 242
samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 30.9 %; **594 of 604 alerts
verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under active
monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected cases
reclassified after investigation, so no residual suspect backlog; four laboratories plus two mobile
laboratories; 2 482 persons tested and 5 465 travellers screened; a 7-1-7 Early Action Review
completed; and **48 days elapsed at the anchor** (58 at `forecast_date`) since the last confirmed case
of 21 June, well past the 42-day threshold, with no reintroduction signal — itself evidence that no
substantial undetected chain was running when the episode closed. `z_c` is trimmed 1.45 → 1.40 for
that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from DRC**
through cross-border care-seeking and trucking, the last a truck driver symptomatic from 15 June who
entered on 19 June and was isolated only on 20 June; informal cross-border movement plus a documented
DRC-side belief that "a cure is available in Uganda"; case 2 treated for suspected malaria before
recognition; contact-follow-up completeness reported inconsistently in late May (Africa CDC 36 % vs
WHO 93 %); stigma flagged by Africa CDC as suppressing presentation; and Africa CDC's continued
warning that the DRC border zones (Mahagi, Aru, Ariwara) sustain importation risk.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With n = 20
the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing about
*death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.913** (0.879–0.937) | 0.812–0.957 | **1.10×** (1.05–1.23) | ≈ 21.9 (20.9–24.6) |
| deaths | **0.657** (0.624–0.690) | 0.562–0.772 | **1.52×** (1.29–1.78) | ≈ 3.05 (2.6–3.6) |

**Why cases and deaths differ (Uganda) — and why the ordering is the *opposite* of DRC.** In DRC the
missing burden is mild cases that never presented, so cases are worse ascertained. In Uganda the
mild-case funnel was short and sensitive (urban Kampala metro, 0.89 % positivity, closed contact
lists, all suspects adjudicated), so only ~1–2 cases out of 22 are plausibly missing. The death gap is
not a surveillance gap at all but a **laboratory-confirmation gap on a single known death**: WHO's
probable death is a documented, epidemiologically linked fatality that never obtained a positive
laboratory result and is therefore excluded from the confirmed count of 2. With a denominator of
three, that one classification decision produces a 1.5× factor. The death interval must be read as
"the probable death counts, or it doesn't", not as a fine-grained percentage.

## 6. What changed since the 2026-08-11 prior, and why

| Item | 2026-08-11 | 2026-08-18 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-07, 4 209 / 1 916, CFR 45.5 % | **2026-08-15, 4 945 / 2 325, CFR 47.0 %** | INSP SitRep n°093 |
| Uganda anchor | 2026-08-07 | **2026-08-08** | Africa CDC brief No. 83 restates the frozen 20 / 2 at that date (latest in-repo) |
| Delay-adjusted CFR | 0.479 | **0.495** | crude CFR rose 45.5 → 47.0 % |
| ρ (non-CTE share of reported deaths) | 0.60 | **0.59** | recent flow fell to 113/194 = 58.2 % (12–15 Aug) from 69.5 %; North Kivu's death alerts now arise 75.5 % in health-care facilities |
| `s` (non-CTE death capture) | 0.74 (0.55–0.89) | **0.72** (0.53–0.88) | Ituri swab/alert fell 70.7 % → **61.2 %**; Haut-Uélé collapsed (1 of 8 bodies swabbed on 15 Aug, a body carried off at Tuluba); Tshopo and Bas-Uélé transmit nothing — partly offset by North Kivu's ~98 % day-alert swabbing |
| Case-funnel prior (strand 2) | 0.58 (0.31–0.82) | **0.55** (0.29–0.80) | Africa CDC's new quantification that true contact-tracing coverage is **12–18 %** of expected (≈8 contacts/case vs 40–60) and Ituri IPC ring opening at **13.9 %** outweigh the genuine gains in follow-up (85.3 %) and validated-suspect investigation (85.9 %) |
| κ | 0.958 | 0.960 | fixed pre-detection deficit diluted by a 17.5 % larger cumulative |
| **Backfill credit β** | 0.13 (0.04–0.30) | **0.10 (0.03–0.26)** | the batch reconciliation flow has now been absent three weeks running; only unit-level corrections are visible for 8–15 Aug |
| **DRC cases factor** | 1.55 (1.27–2.02) | **1.64 (1.33–2.17)** | current-gap factor worsened 1.69 → **1.78** (higher CFR_adj + lower funnel prior) and the smaller β adds to it |
| **DRC deaths factor** | 1.23 (1.10–1.48) | **1.25 (1.12–1.54)** | current-gap factor 1.27 → **1.29** on the weaker `s`, partly offset by the lower ρ |
| **Uganda cases factor** | 1.10 (1.05–1.24) | **1.10 (1.05–1.23)** | no new Uganda data; the lengthening closure (48 days past the last case at the anchor) marginally trims the upper tail |
| **Uganda deaths factor** | 1.53 (1.29–1.79) | **1.52 (1.29–1.78)** | unchanged mechanism: WHO's probable death against a denominator of three |

Direction of travel for DRC: **ascertainment deteriorated this week**, reversing last week's small
improvement. The current-gap factors rose from 1.69 → 1.78 (cases) and 1.27 → 1.29 (deaths). The
proximate causes are all in-repo and mutually consistent: the crude CFR climbed another 1.5 points to
47.0 %, the epicentre's test positivity rose to 30.9 %, the burial/swab stream weakened in Ituri and
collapsed in Haut-Uélé, and the response is physically reaching only ~14 % of case rings and eliciting
~8 of 40–60 expected contacts per case while the outbreak spread into a sixth province that reports
nothing at all. Both the current-gap and the published (permanent-undercount) views are stated so a
reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this setting
   truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of 54.8 %), then
   `p/q → 1` and case underreporting collapses toward the death figure (~1.26×). If the true CFR is at
   or below the pooled 32.8 %, case underreporting rises above 1.9×. This drives the 90 % interval of
   1.33–2.17.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR among
   all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases is the
   closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true understates case
   underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.53) carries this in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set β = 0
   and the DRC factors are **1.78 (cases) and 1.29 (deaths)**; set β at its 95th percentile (0.26) and
   they are ~1.48 and ~1.20. It is calibrated from four WHO/INSP weeks — one with a large
   reconciliation, three with none — and an assumed 2–3-week lag the repository does not measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths cannot
   be used directly because INSP shows part of that flow is deaths of already-counted cases attached
   retrospectively (outcome ascertainment).
5. **The Africa CDC contact-elicitation figure (12–18 % of expected) is a coverage statement, not a
   case-ascertainment measurement.** It bounds how much of the contact population is under
   observation, and Polonsky 2021 shows that missing contacts is where cases are lost, but the
   translation from 12–18 % contact coverage to a case reporting rate is not linear — most cases in
   this outbreak are detected through community alerts and post-mortem swabs, not through contact
   lists. It is therefore used to *shift and widen* strand 2, not to set it.
6. **`s` is not directly measured**, and its inputs remain thin: the 61.2 % Ituri swab/alert ratio is
   computed over the 9 of 14 reporting health zones, North Kivu's ~98 % over 6 of 12, and Tshopo and
   Bas-Uélé contribute nothing at all. A true capture–recapture estimate would need two overlapping
   line lists — safe-burial records versus the DHIS2 confirmed list — which the repository does not
   contain and which remains the single highest-value missing dataset here.
7. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
   infections were included, ascertainment would be materially lower: Richardson ET, et al.
   *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.* PLoS Negl
   Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
   Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
   total caseload. No BDBV serosurvey exists for the present outbreak.
8. **Geographic heterogeneity is averaged away**, and the extension to Bas-Uélé and a seventh Tshopo
   health zone makes this worse. Ascertainment plausibly ranges from relatively good in Ituri (CFR
   43.8 %, 84.8 % of the caseload, contact follow-up 89.8 %) to poor in North Kivu (70.0 %, intra-CTE
   mortality 42 %) and essentially unmeasured in Haut-Uélé (follow-up 61.8 %, no standard CTE in any
   affected zone, in-hospital lethality 82.4 % at Pawa, never a single point-of-entry alert), Tshopo
   (non-reporting 13–15 August) and **Bas-Uélé (no alert indicator ever transmitted)**. The single
   national number is a burden-weighted average dominated by Ituri.
9. **The strike/demotivation cluster is now visibly degrading the indicators** — it is named as a cause
   of the ring-opening collapse, of incomplete decontamination, of a CTE failing to report and of six
   Haut-Uélé points of control losing reporting. If it persists it will degrade both funnels further
   and the parameters above price in only its observed effect to date.
10. **WHO's vintage.** The only WHO weekly in-repo is still report 12 (data as of 2 August), so the
    cumulative community-death share (55.4 %) that anchors ρ is 13 days older than the anchor. The
    daily INSP itemisation used to extrapolate it is incomplete and skews community.
11. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read as
    "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained percentages.
12. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `forecasts/underreporting/2026-08-18_underreporting_model.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.957, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped, to
within rounding (tolerances 0.0015 and 0.006), for all four (country, metric) pairs;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; 6 rows per country; one consistent `anchor_date`
per country (DRC 2026-08-15, Uganda 2026-08-08); case and death reporting rates differ materially in
both countries and in opposite directions; DRC and Uganda differ materially on both metrics; header
matches the specification exactly and carries no `horizon` / `days_from_anchor` column.
