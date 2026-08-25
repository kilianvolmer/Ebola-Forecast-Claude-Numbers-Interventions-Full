# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-08-25
**Output:** `forecasts/underreporting/2026-08-25_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Model script:** `forecasts/underreporting/2026-08-25_underreporting_model.py` (reproduces every number below and runs the self-check)
**Type:** present-state nowcast of the **permanent** undercount — cases and deaths that will
never be captured — keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate
and **not** a four-week forecast of counts, regime or spillover. There are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv`, `2026-08-04_full.csv`,
`2026-08-11_full.csv`, `2026-08-18_full.csv` and `reasoning/2026-08-18_underreporting-full.md`
— used as priors and explicitly compared against in §6, not copied.

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-08-22** | **5 514** | **2 642** | `data/spread-summaries/spread_summary.json` attributes 5 514 / 2 642 and case fatality 47.9 % to **INSP situation report N°0100 for the reporting day 22 August 2026**; `data/processed/DRC_numerical_data_daily.csv` carries the same reporting day with the columns shifted (see the corrections below), and `data/processed/DRC_numerical_data_daily_metadata.json` → `insp_fallback` gives the provenance (`https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/`, PDF `100.pdf`, report number 100) |
| Uganda | **2026-08-16** | **20** | **2** | Counts last explicitly restated by **Africa CDC executive situation brief No. 83** (reporting date 8 August 2026) in `spread_summary.json`, and identical in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (MoH dashboard, `dashboard_as_of_date: 2026-07-28`). **WHO's report of 16 August 2026** (`context_summary.json`) records Uganda at **31 consecutive days without a new confirmed case** since the last patient was discharged on 16 July, so the counts are unchanged at that date; Africa CDC brief No. 91 (16 August) describes DRC as the only active outbreak setting |

**Crude confirmed CFR, DRC, at the anchor:** 2 642 / 5 514 = **47.91 %** (INSP states 47.9 %).

Supporting DRC figures at the anchor (INSP SitRep N°0100 via `spread_summary.json`): 55 new
confirmed cases and 36 confirmed deaths in 24 h (**23 community deaths confirmed by post-mortem
swab, 13 inside treatment centres**); 1 200 cumulative recoveries; **six affected provinces,
57 of 151 health zones (37.7 %)** and 246 of 3 104 health areas; provincial split
**Ituri 4 607 / 2 065 (CFR 44.8 %)**, **North Kivu 714 / 490 (68.6 %)**, Haut-Uélé 173 / 77
(44.5 %), Tshopo 15 / 7 (46.7 %), South Kivu 3 / 1 (33.3 %), Bas-Uélé 2 / 1 (50.0 %) — the
provincial sums give 5 514 cases and 2 641 deaths against the national 2 642, a one-unit
rounding-level discrepancy typical of these reports. One additional confirmed case was added
to Haut-Uélé's cumulative "following data correction and reconciliation" and is not counted
among the day's 55.

Supporting Uganda figures (`numerical_data_uganda_numerical_values.csv`): 18 recoveries,
15 imported / 5 local cases, 0 admissions, 0 contacts under follow-up, 831 contacts listed of
which 821 completed 21 days, 604 alerts of which 594 verified, 3 525 persons tested,
5 465 travellers screened.

**Five in-repo data corrections applied** (implemented in `load_drc_series()` in the model
script; every replacement value is the value `spread_summary.json` attributes to the named INSP
situation report for that reporting day):

1. The CSV row dated **2026-08-06** carries `cases=5, deaths=53, recovered=3, suspected=4`.
   These are not cumulative values; the metadata JSON's `insp_gap_fallbacks` block shows a
   failed grid parse. **Dropped.**
2. The CSV row dated **2026-08-08** carries 4 209 / 1 916, which INSP SitRep n°085 and Africa
   CDC brief No. 82 both attribute to the **reporting day 7 August 2026**. It is **re-dated to
   2026-08-07**, and the reporting days 5, 6 and 8 August, absent from the CSV, are filled from
   `spread_summary.json`: n°083 = 4 053 / 1 850, n°084 = 4 120 / 1 887, n°086 = 4 294 / 1 960.
3. The rows dated **2026-08-12, -13, -14** have the confirmed-deaths and recovered columns
   **transposed**: the third column (2 184 / 2 214 / 2 272) is the death series, confirmed by
   INSP SitRep n°090, n°091 and n°092.
4. **New this run.** **2026-08-16** carries no death value at all (the grid parse captured only
   cases and recoveries — `insp_gap_fallbacks` lists `national_cumulative_confirmed_deaths`
   among its `missing_columns`); deaths = **2 378** from INSP SitRep n°094. **2026-08-18**
   carries the death value in the recovered column (2 476), confirmed as the death series by
   INSP SitRep n°096.
5. **New this run.** **2026-08-21** and **2026-08-22** are column-shifted. For 21 August the CSV
   carries 2 606 under cases and 5 458 under recoveries; INSP SitRep n°099 gives
   **5 458 cases / 2 606 deaths**. For 22 August the CSV carries 2 642 under cases and 1 200
   under recoveries, with the case value missing entirely; INSP SitRep n°0100 gives
   **5 514 cases / 2 642 deaths**, 1 200 being the recovery count. Without this correction the
   series would appear to *fall* by half over the anchor week.

**Source reconciliation on matching dates.** INSP, WHO and Africa CDC agree on the anchor-week
cumulative totals: for 16 August, **WHO external situation report 14** (data as of 16 August),
**Africa CDC brief No. 91** and **INSP SitRep n°094** all give **5 021 / 2 378 (CFR 47.4 %)**.
WHO's vintage has advanced from 2 August to **16 August**, six days behind the anchor rather
than thirteen, so the WHO-derived quantities used below (community-death share, treatment
capacity) are now much fresher. Where a discrepancy remains, **INSP, the national authority, is
retained**. For Uganda the MoH dashboard and Africa CDC give the confirmed 20 / 2 (CFR 10.0 %)
while **WHO carries 21 cases / 3 deaths (CFR 14.3 %)** because it additionally counts **1
probable case = 1 probable death**; this is a case-definition difference, not a count
disagreement, and WHO — the more authoritative source on classification — is followed for the
probable, which is load-bearing for the Uganda death estimate (§5).

Qualitative evidence comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `health_system`, `security_access`,
`risk_assessment`, `population_mobility`, `funding_resources`),
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak figure in this document comes from the web**; the web was used only to
re-verify the published methods and benchmarks cited in §3 (all re-verified this run, see the
inline links).

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.**
  `spread_summary.json` carries DRC as `status: active` with last confirmed case 2026-08-22.
  Daily confirmations over the anchor week were 76, 84, 103, 81, 85, 83, **55** (567 in seven
  days) with 317 confirmed deaths. The outbreak reached a **57th health zone** (Mutwanga, North
  Kivu, 21 August) after a 56th (Viadana, Bas-Uélé, 18 August). WHO (16 August) judges that
  transmission "has not yet entered a clear declining phase", that this is the largest
  Bundibugyo virus disease outbreak ever recorded and the second-largest Ebola disease outbreak
  on record, and that "current interventions are not yet achieving sufficient speed, coverage
  or intensity to interrupt transmission".
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries Uganda
  as `status: ended`; the MoH declared the outbreak over on **28 July 2026**. WHO's report of
  16 August records 31 consecutive days without a new confirmed case and all contacts through
  21-day follow-up.
  *Judgement call (unchanged from 2026-08-04, -11 and -18):* under a strict reading of
  "active/ongoing transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired** — and
  (b) the completeness of its now-frozen cumulative totals remains a meaningful, estimable
  quantity. Its six rows must be read as a **retrospective ascertainment estimate for a closed
  episode**, not as an active-transmission nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician
  returning from Bunia, notified 24 June 2026), recovered, no secondary transmission;
  `status: ended`.
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in
  Bunia, treated at Frankfurt University Hospital); medevac only, no local transmission.
  `spread_summary.json` carries it as `status: active` solely because the single medevac was
  reported in the week preceding the report that recorded it, with no case date attached; WHO's
  own country summary table lists only DRC, Uganda and France.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so
  no underreporting estimate is meaningful for them.
* **South Kivu** remains inside the DRC estimate but contributes nothing: `status: ended`,
  3 cumulative cases, last confirmed case 29 May (INSP's own day-count of 68 days on 17 August
  is inconsistent with that date, which the repository retains).

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment
is than death ascertainment — the "missed milder cases" signal. It yields only the *ratio*, so
`q` is built bottom-up from where deaths occur and how they are captured, `p` is recovered from
the ratio and blended with an independent surveillance-funnel prior, and a final step credits
back the share of the currently-missing stock that retrospective reconciliation will still
recover (§3.6). Everything is propagated by Monte Carlo (600 000 draws, seed 20260825).

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
reconciled in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across
sitrep gaps) and `F` the CDF of the delay from *case report* to *death report*. Because a
majority of confirmed deaths in this outbreak are community deaths confirmed by **post-mortem
swab** — case and death notified the same day — `F` is a mixture: mass `w0` at 0 days plus
`1 − w0` on a Gamma with mean 6 d (sd 4 d), `w0` set to the non-CTE share of confirmed deaths
(§3.3).

*Method source (re-verified this run):* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP,
*Early epidemiological assessment of the virulence of emerging infectious diseases*, PLoS ONE
2009;4(8):e6852, PMID 19718434; implemented as `cfr_static()` in the epiverse-trace **cfr**
package (https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html, which
states the `u_t` denominator-correction formula and cites Nishiura 2009 as its reference).

* Crude CFR 0.4791 → **delay-adjusted CFR = 0.4991** at `w0 = 0.59, μ = 6 d`.
  Effective denominator 5 293 of 5 514 reported cases (96.0 %) — right-censoring is small
  precisely because most deaths are ascertained *at* death, and smaller than last week (95.1 %)
  because daily incidence has flattened.
* Sensitivity: 0.4872 (`w0 = 0.75, μ = 4 d`) to 0.5212 (`w0 = 0.45, μ = 9 d`).
* Sampled as **N(0.499, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR continues its monotone climb on the in-repo series — 25.5 % (21 Jun) →
32.1 % (5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul) → 44.1 % (26 Jul) → 44.9 % (2 Aug) →
47.0 % (15 Aug) → 47.4 % (16 Aug) → 47.6 % (19–20 Aug) → **47.9 % (22 Aug)** — which WHO
attributes to delayed case detection, referral and access to treatment plus the continued
predominance of community deaths, i.e. WHO reads the rise as an **ascertainment artefact**, not
increased virulence. The rise decelerated this week (+0.9 points against +1.5 the week before).

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (pooled across all species 60.6 %;
Zaire 66.6 %, Sudan 48.5 %).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34,
doi:10.1016/j.jiph.2023.10.020, PMID 37992431
(https://pubmed.ncbi.nlm.nih.gov/37992431/).

Supporting primary BDBV benchmarks (web, cited as background, both re-verified this run):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 36 confirmed + 21 probable + 5 suspect = 62
  cases, 34 deaths, **CFR 54.8 %**; among documented patients, **ETC-treated confirmed
  9/18 = 50.0 %**, community-detected confirmed 22.2 %, community probable 93.8 %. Kratz T,
  Roddy P, Tshomba Oloma A, et al. PLoS ONE 2015;10(6):e0129333,
  doi:10.1371/journal.pone.0129333 (https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/ — the
  62/34/54.8 %, 9/18 = 50.0 %, 22.2 % and 93.8 % figures were read back off the full text this
  run). The cleanest illustration of the mechanism modelled here: *how* a case is detected
  drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.

The pooled 32.8 % (sampled as N(0.328, 0.0367) from its 95 % CI) is multiplied by a **severity
uplift λ ~ N(1.14, 0.12) truncated [0.85, 1.60]** — trimmed from 1.15 — because the present
setting is worse than the historical pooled average, but marginally less so than a week ago:

* **No licensed BDBV vaccine and no proven therapeutic** (`pharma_summary.json`). WHO (16 Aug):
  Oxford's Phase I ChAdOx1 BDBV trial has vaccinated its first participants (50 healthy adults,
  first vaccinated 24 July), Moderna's mRNA-1469 Phase 1 began in Canada on 4 August, and the
  PARTNERS platform trial (MBP134 / remdesivir) is enrolling across five sites; EBO-PEP
  (obeldesivir post-exposure prophylaxis) continues. None of this is available treatment at the
  anchor.
* **Compassionate ERVEBO (a *Zaire* ebolavirus vaccine, no established BDBV cross-protection)
  has begun**: 2 000 doses deployed as a priority to Makiso-Kisangani, Kabondo, Mangobo and Buta
  (19 Aug), and the first **16 520 of 50 120 Gavi-financed doses arrived at N'djili on
  21 August**. This is the main reason λ is trimmed, and only slightly — it cannot have affected
  the anchor's cumulative CFR.
* ~59 % of confirmed deaths still occur before or outside a treatment centre (§3.3).
* **Provincial lethality remains extreme where detection is late**: North Kivu 68.6 % against
  Ituri 44.8 % — a 24-point gap INSP has read throughout as "the mark of very late detection".
  Haut-Uélé's Isiro ran at 120 % occupancy for confirmed cases and Wamba at 140 % for suspected
  cases on 22 August, and its seven operational treatment centres remain "insufficiently
  equipped".
* **Care quality gaps persist and drive absconding**: 77 Ituri patients received no food support
  at all on 19 August, 43 on 20 August, 19 on 21 August and 25 on 22 August; **14 patients
  escaped from Ituri treatment centres on 21 August, 10 of them at Sota for want of food**;
  14 refusals of isolation were recorded the same day. Six Haut-Uélé points of control remain on
  strike for want of remuneration.
* Counterweight (why λ is not larger): capacity genuinely expanded — WHO's consolidated
  assessment (12 August, reported 16 August) counts **33 operational facilities with 1 184 active
  beds at 63.4 % occupancy**; **Haut-Uélé's capacity rose from 78 to 130 beds** on 18 August with
  seven operational treatment centres; a 60-bed Mongbwalu extension opened; cumulative recoveries
  reached 1 200; and Ituri's provincial CFR is stable at 44.8 %, close to the Isiro ETC figure of
  50 % and MacNeil's acute-phase 40 %.

→ **CFR_true = 0.372 (50 % 0.335–0.412; 90 % 0.286–0.473)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.746 (90 % 0.566–0.961)**, capped at 1 because a death
must first be a case and post-mortem swabbing is the principal death-capture route, so cases
cannot be better ascertained than deaths here.

Provincial and laboratory cross-checks of the same signal: case fatality **68.6 % in North Kivu
vs 44.8 % in Ituri** at the anchor, with Haut-Uélé 44.5 %, Tshopo 46.7 % and Bas-Uélé 50.0 %.
Test positivity points the same way but **improved this week**: pooled Ituri new-sample
positivity over 16–22 August was **413/2 013 = 20.5 %** (25.4 %, 18.1 %, 26.7 %, 21.1 %, 18.3 %,
15.9 %, 20.2 %) against 30.9 % on 15 August and 20.8–26.0 % the week before; nationally WHO
records 76/404 = 18.8 % on 16 August. Positivity in the *newest* foci is far higher — Haut-Uélé
53.3 % (18 Aug), 23.3 % (19 Aug), 31.2 % (20 Aug), 36.4 % (22 Aug) and Bas-Uélé 50.0 % (18 Aug) —
so ascertainment is worst exactly where the outbreak is newest.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths**

| Measurement | Value | Source |
|---|---|---|
| **WHO, six-week average (new, 16 Aug)** | ~**162 community** vs ~**98 treatment-facility** deaths per week over the previous six weeks = **62.3 %**; WHO states community deaths account for "approximately 60 %" of all confirmed deaths | `context_summary.json` |
| WHO, cumulative at 2 Aug | 55.4 % of all confirmed deaths occur outside designated treatment facilities | ″ |
| INSP national daily split, 16 Aug | 30/53 = 56.6 % | ″ (Africa CDC concurs) |
| 17 Aug | 29/42 = 69.0 % | ″ |
| 18 Aug | 35/56 = 62.5 % | ″ |
| 19 Aug | 23/40 = 57.5 % | ″ |
| 20 Aug | 18/41 = **43.9 %** | ″ |
| 21 Aug | 27/49 = 55.1 % | ″ |
| 22 Aug | 23/36 = 63.9 % | ″ |
| **Pooled anchor week 16–22 Aug** | **185/317 = 58.4 %** (against 113/194 = 58.2 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3–22 Aug** | **513/824 = 62.3 %** | arithmetic |
| North Kivu death-alert origin, 12–13 Aug | 75.5 % / 74.3 % **in health-care establishments**, not literally in the community | `context_summary.json` |

WHO's operational definition matters here: a "community death" is any death occurring outside a
*designated* Ebola treatment facility, "including at home, in the community or in another
(non-Ebola) health facility", and **approximately 30 % of them occur in non-designated health
facilities**.

Cumulative-consistent arithmetic: `(0.554 × 1 707 + 0.623 × 935) / 2 642 = (945.7 + 582.5)/2 642 =`
**0.578**, where 0.623 = 513/824 is the pooled community share of the deaths itemised on 3–5 and
9–22 August and 935 = 2 642 − 1 707 is the death increment since WHO's 2 August cut-off. The
recent *flow* measures (WHO's 62.3 % six-week average; INSP's 58.4 % for the anchor week) bracket
this from above.
→ **ρ ~ N(0.59, 0.05) truncated [0.46, 0.75]** (unchanged from 2026-08-18; 2026-08-11 prior 0.60).

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. (The 233 Ituri treatment-centre deaths "to be
allocated" by health zone on 22 August — up from 130 on 15 August — are *inside* the national
total; only their geographic attribution is pending.) → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

*Upward evidence — the signal improved this week*
* **Ituri's swab/alert ratio recovered slightly to 281/445 = 61.2 % → 63.1 %** (58/85, 56/103,
  62/82, 45/82, 60/93 over 17–21 August), and its **burial/alert ratio rose from 196/260 = 75.4 %
  to 364/445 = 81.8 %** (73, 79, 77, 63, 72 burials).
* **North Kivu still swabs essentially every body it is alerted to**: 43/44 (16 Aug), 53/54
  (18 Aug), 46/49 (19 Aug), **44/44 = 100 % (20 Aug)**, 33/34 (21 Aug) — pooled **219/225 = 97.3 %**;
  47 swabbed without failure on 17 August.
* **Haut-Uélé recovered from last week's collapse**: 2/2 (16 Aug), nine swabs (17 Aug), 5/5
  (20 Aug), **6/6 with six burials (21 Aug)**, 2 of 3+1 (22 Aug) — against 1 of 8 on 15 August with
  a body carried off at Tuluba.
* Combining the two provinces that carry essentially the whole burden, **500/670 = 74.6 %** of
  alerted bodies were swabbed on the day (74.1 % the week before).
* Bodies intercepted at points of control are still swabbed (Ariwara 21 Aug; North Kivu 22 Aug).

*Downward evidence*
* **Bas-Uélé is the weakest link**: the body of its index case was removed by relatives before any
  burial (17 Aug), and its single death alert at Likati general referral hospital produced
  **neither swab nor safe burial** because of family opposition (19 Aug) — **0 of 2**.
* **Tshopo**: 2/2 on 19 August but only 1 of 4 on 21 August, two alerts postponed.
* **Burial-pillar reporting completeness stays thin**: infection-prevention/burial reporting
  covered only **9 of Ituri's 14 reporting health zones** on 16, 17 and 18 August and **7 of North
  Kivu's 12** on 17, 19, 20 and 22 August, with five North Kivu zones (Vuhovi, Kalunguta,
  Masereka, Lubero, Goma) transmitting nothing; three Haut-Uélé zones (Boma Mangbetu, Gombari,
  Rungu) sent no IPC data on 17 August — so the good ratios above are measured on reporting zones
  only.
* **Swab failures persist in the epicentre**: 15 failures (17 Aug), 6 (18 Aug), 13 (19 Aug),
  15 (20 Aug), 16 (21 Aug), 12 (22 Aug).
* **Resistance and violence continue**: a response team **chased with machetes** during an
  attempted burial at Kilo (22 Aug); a burial vehicle stoned at Mungamba/Komanda (19 Aug); a body
  **taken from the Isiro treatment centre and exposed in the town for funeral ceremonies**, two
  Red Cross vehicles vandalised and volunteers assaulted 10 km from Isiro, and a Pawa ambulance
  attacked (20 Aug); a burial team attacked at Kasanga Tuha (19 Aug); refusals at Bambu,
  Nyankunde, Rwampara, Aru, Fataki, Mambasa, Nia-Nia, Mandima, Tchomia, Bunia, Nizi, Mongbwalu,
  Damas and Kalunguta across the week; teams assaulted at Isiro and Pawa (22 Aug).
* **No hearse in any North Kivu health zone** (17 Aug); no ambulance at all in Bas-Uélé (20 Aug);
  the road to the Bundji cemetery impassable (22 Aug).
* INSP's standing surveillance challenge remains community resistance to safe burials and
  post-mortem sampling, with the stated impact "delayed confirmation, **under-estimation of
  cases** and the continuation of transmission chains around deaths".

→ **`s` ~ Beta, mean 0.74 (90 % 0.55–0.89)** (2026-08-18 prior 0.72, 90 % 0.53–0.88). `s` sits
above the same-day swab/alert ratio because postponed swabs and burials are largely performed on
following days, but below it in the provinces that report partially or not at all.

**`κ` — residual loss ~ N(0.961, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period
(the cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated on social media
before the 8 May notification, laboratory confirmation only 14–15 May; a retrospective review at
Mongbwalu surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically
linked but never laboratory-confirmed and therefore excluded from the confirmed count. Nudged
from 0.960 because the fixed pre-detection deficit is now diluted by a cumulative death count
13.6 % larger than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths
`= a·T_c`, the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.59 × 0.97) / (0.41 × 0.74) = 0.5723 / 0.3034 = 1.886
q_gap = κ · (a + s·R)/(1 + R) = 0.961 × (0.97 + 0.74×1.886)/2.886
      = 0.961 × 2.3657/2.886 = 0.961 × 0.8197 = 0.788
```

→ **q_gap (current death gap) = 0.790 (50 % 0.734–0.837; 90 % 0.638–0.891)**, i.e. a current-gap
death factor of **1.27×**.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.790 × 0.746 ≈ 0.589` → MC median **0.581
(90 % 0.412–0.788)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: INSP reads North
Kivu's excess case fatality as very late detection and concluded on 3 August that "transmission
still largely escapes the early-detection system"; WHO (16 August) attributes the CFR rise to
detection, referral and access delays plus the predominance of community deaths, and concludes
that "the combination of very high mortality, substantial deaths outside designated treatment
facilities, increasing surveillance workload and uneven response capacity suggests that current
interventions are not yet achieving sufficient speed, coverage or intensity to interrupt
transmission".

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.56 (90 % 0.30–0.81)** — nudged up from 0.55. The operational funnel improved on
several measured indicators this week, but the *binding* gap — how many contacts are elicited per
case — got worse, and the network's strategic points of entry deteriorated sharply.

*This outbreak's funnel metrics over the anchor week (16–22 August 2026)*

| Indicator | Value | Direction |
|---|---|---|
| **Contact elicitation (the binding gap, newly quantified from INSP's own daily counts)** | contacts listed around Ituri's cases: 330/63, 112/52, 612/82, 543/56, 678/63, 184/62, 236/35 → **2 695 listed for 413 confirmed cases = 6.5 per case**, i.e. **11–16 % of the 40–60 target** Africa CDC uses. Africa CDC's own published estimate (12–15 Aug) is **17.7–26.5 % of the 78 000–118 000 contacts expected** for the cases of the previous three weeks, revised up from 12–18 % on 10 Aug | **much worse** |
| **IPC rings opened around confirmed cases, Ituri** | 21/97 (16 Aug), **7/152 (17 Aug, 4.6 %)**, 19/74, 19/70, 17/52, 21/80, 14/57 → pooled **118/582 = 20.3 %** against 82/592 = 13.9 % the week before; the backlog denominator fell from 171 to 57. Causes named: strike of the decontamination workers, insufficient teams (Fataki, Mangala), lack of mobility (Komanda, Bambu), stock-out of inputs (Mandima), family refusals and **addresses that could not be found** | **better, still very poor** |
| Investigation of validated suspected cases | 270/272 (99.3 %), 291/394 (**73.9 %**), 388/389 (99.7 %), 327/366 (89.3 %), 239/301 (79.4 %), 345/345 (100 %), 198/212 (93.4 %) → pooled **2 058/2 279 = 90.3 %** against 85.9 % the week before | **better** |
| National contact follow-up (threshold 85 %, target 95 %) | 82.2 %, 84.1 %, 84.0 %, 82.9 %, **85.5 %**, 84.4 %, 83.4 % — Ituri 82–93 %, Tshopo ~100 %, North Kivu 80–83 %, **Haut-Uélé 56.6–77.9 %**, **Bas-Uélé 18.6–59.5 %**. WHO: contacts under follow-up rose 21.3 % in the week to 16 Aug (16 183 → 19 630) with only 82.2 % seen | flat / below target |
| Alert verification / volume | 1 067 (16 Aug) → 1 654 → 1 840 → 1 904 → 1 588 → 1 656 → 1 164; verification 89.7 %, **74.9 % (17 Aug)**, 88.9 %, 92.0 %, 84.4 %, 89.9 %, 95.3 %. WHO records alert volume falling 25.2 % in the week to 16 Aug, after which it rebounded 78 % in two days | mixed |
| Geographic extension into unmonitored ground | **57th health zone** (Mutwanga, North Kivu, 21 Aug) after the 56th (Viadana, Bas-Uélé, 18 Aug); Haut-Uélé transmitted **no alert data at all** on 19 Aug; Tshopo's alert data marked "not available" on 16 Aug | **worse** |
| Newly affected provinces resumed reporting | Bas-Uélé began transmitting alert data again from 16 Aug (8, 3, 5, 6, 5, 2, 6 alerts) and its contact follow-up rose from 18.9 % to ~53 % | better |
| Apparent test positivity, Ituri | **413/2 013 = 20.5 %** against 30.9 % on 15 Aug; national 18.8 % (16 Aug); but Haut-Uélé 53.3 % (18 Aug) and Bas-Uélé 50.0 % | better nationally, worse at the frontier |
| Laboratory | WHO (16 Aug): "operational gaps persisted in specimen transport, the timely return of results, laboratory reporting and data integration"; procurement/replenishment of diagnostics affected by upstream supply-chain constraints | worse |
| Points of entry / control | **only 36.0 % (9 of 25) of strategic points of entry and control were functional nationally on 22 Aug** (Ituri 9.09 %, Bas-Uélé 57 %); reporting completeness on 22 Aug 45 % Haut-Uélé, 55.5 % South Kivu, 77.3 % Tshopo, 42.1 % Bas-Uélé; five to six Haut-Uélé control points on strike all week; detection yield near zero (1 alert from 303 830 travellers on 20 Aug; 3 alerts from 246 466 on 22 Aug) | **worse** |
| Absconding / refusal of care | **14 escapes from Ituri treatment centres on 21 Aug** (10 at Sota for want of food) plus 3 on 19 Aug and 2 at Bambu on 18 Aug; **14 refusals of isolation** on 21 Aug; 6 suspected cases at Rwampara refused isolation on 18 Aug; a live alert refused referral at a point of control (21 Aug) | worse |
| Late presentation | 7 of Ituri's 127 new admissions arrived at an advanced stage of disease (16 Aug) | worse |
| Record completeness | 233 Ituri treatment-centre deaths still "to be allocated" by health zone (22 Aug), up from 130 (15 Aug); INSP's epidemic curve still rests on partial DHIS2 extracts and its most recent week is flagged as potentially incomplete | worse |
| Pillar reporting | on 18 Aug the security pillar received no data from North Kivu, Ituri, Haut-Uélé or Tshopo; community-feedback reporting covered only 8 of Ituri's 28 affected health zones (19 % against 23 %); on 22 Aug eight Ituri health zones did not transmit contact-follow-up data, cutting the province's denominator from 13 629 to 6 940 | worse |
| Insecurity / access | assaults on teams at Isiro and Pawa (22 Aug), Bafwasende insecurity, machete attack at Kilo. **No M23-related access gap is recorded in-repo for this outbreak** (grep over `data/` returns no match) | worse |

*External benchmarks used to centre and widen the prior (all re-verified this run)*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an
  Ebola outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis 2021;27(12):3063
  — contact tracing identified **~99 % of case-patients with any contacts but only ~48–49 % of
  case-patients with infected contacts**; the authors conclude that "the contact follow-up
  component of contact tracing performed poorly in this setting"
  (https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article). That is exactly the split seen here,
  and Africa CDC's elicitation figure says the *listing* side is failing here too.
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease, Montserrado County,
  Liberia.* Emerg Infect Dis 2015;21(12):2265–7 — MOHSW 227 cases and ETU 99 with 25 in both ⇒
  estimated **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**
  (https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/).
* **Burial-stream back-calculation:** Dalziel BD, et al. *Unreported cases in the 2014–2016 Ebola
  epidemic.* PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  safe-and-dignified burials of which 386 (9.6 %) swabbed positive: 0.68 (0.45–0.73) Western Area
  Urban, 0.33 Bo, 0.27 Bombali in October 2014, rising to ≥0.83 in all districts by March 2015 —
  reporting improves markedly as a response matures.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.581 + 0.35·ln 0.564)` → **p_gap (current case gap) = 0.568
(50 % 0.506–0.630; 90 % 0.420–0.721)**, i.e. a current-gap case factor of **1.76×**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss.

**The batch flow has now been absent for four consecutive weeks.** WHO quantified it once (week
to 26 July: 272 of 839 case additions = 32.4 % and 174 of 470 death additions = 37.0 % from
retrospective reconciliation) and then stated (data as of 2 August) that the week's much smaller
proportional rises were due precisely to "the absence of the large retrospective data
reconciliation that had inflated the previous week's rise". Over 16–22 August the daily cumulative
increments track the reported daily new counts almost exactly:

| Reporting day | cumulative cases | Δ | reported new | cumulative deaths | Δ | reported deaths |
|---|---|---|---|---|---|---|
| 16 Aug | 5 021 | +76 | 76 | 2 378 | +53 | 53 |
| 17 Aug | 5 105 | +84 | 84 | 2 420 | +42 | 42 |
| 18 Aug | 5 208 | +103 | 103 | 2 476 | +56 | 56 |
| 19 Aug | 5 290 | +82 | 81 (+1 retrospective Tshopo case) | 2 516 | +40 | 40 |
| 20 Aug | 5 375 | +85 | 85 | 2 557 | +41 | 41 |
| 21 Aug | 5 458 | +83 | 83 | 2 606 | +49 | 49 |
| 22 Aug | 5 514 | +56 | 55 (+1 Haut-Uélé data correction) | 2 642 | +36 | 36 |

Only **two single-unit** retrospective additions are visible in the whole week (Tshopo 14 → 15 on
19 August; Haut-Uélé +1 on 22 August, appearing in Gombari's cumulative). The 233 Ituri
treatment-centre deaths awaiting allocation *by health zone* are already inside the national
total, so they are not a backfill of undercount at all.

*Stock–flow calibration.* Averaging the batch flow over five weeks (≈272, ≈0, ≈0, ≈2, ≈2 cases)
gives ≈ 55 cases/week; with a 2–3-week reconciliation lag the pending stock is ≈ 110–165, against
a missing stock of `5 514/0.568 − 5 514 ≈ 4 190` cases ⇒ a mechanical β ≈ **0.026–0.039**.

→ **β ~ Beta, mean 0.09 (median 0.074; 90 % 0.025–0.24)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. β is held **above** the mechanical
0.026–0.039 because (i) the flow is demonstrably lumpy — the 22 July Ituri/North Kivu database
integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a single day — and (ii)
end-of-outbreak retrospective review has recovered cases before in this very outbreak (45
previously unnotified community deaths at Mongbwalu). It is trimmed from 0.10 because a fourth
consecutive absent week is now four independent weeks of evidence that the large reconciliations
have stopped.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.568 + 0.074 × 0.432 = 0.600   (MC median 0.608)
q_DRC = 0.790 + 0.074 × 0.210 = 0.806   (MC median 0.809)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.608** (0.547–0.668) | 0.461–0.752 | **1.64×** (1.33–2.17) |
| deaths | **0.809** (0.757–0.853) | 0.667–0.903 | **1.24×** (1.11–1.50) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **9 070** (90 % 7 330–11 960) ⇒ ≈ **3 555 cases never captured**;
true deaths ≈ **3 265** (90 % 2 925–3 965) ⇒ ≈ **625 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 3 265/9 070 = **36.0 %** (MC median
36.5 %, 90 % 28.4–44.4 %), reproducing the benchmark 32.8 % × 1.14 = 37.4 % by construction of
the identity — while the *observed* confirmed CFR of 47.9 % is fully explained by ~39 % of cases
and ~19 % of deaths never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained **1.33× better than cases** because
the death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is running at
scale (North Kivu swabbed 219 of 225 alerted bodies over the anchor week, 100 % on 20 August;
Ituri's burial/alert ratio reached 81.8 %; Haut-Uélé swabbed 6 of 6 on 21 August). A case is
captured only if someone raises an alert, the alert is investigated, a contact is listed and
followed, and a sample is collected and tested — and over the anchor week each Ituri confirmed
case had **~6.5 contacts listed against a target of 40–60**, only **20.3 %** of Ituri's expected
IPC rings were opened, only **36 % of the country's strategic points of entry** were functional,
14 patients absconded from Ituri treatment centres in a single day and eight Ituri health zones
stopped transmitting contact data. Mild and moderate illness is invisible to that funnel; a
corpse in a monitored health zone usually is not.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it
is the same person), `z_c ~ Gamma(mean 1.35, 90 % up to 3.70)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.26, 90 % up to 0.76)` further never-ascertained deaths, truncated at
`z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 12 (data as of 2 August 2026) reports
Uganda as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable),
CFR 14.3 %**, while the MoH dashboard and Africa CDC report the confirmed 20 / 2 (CFR 10.0 %).
Taking WHO's probable at face value gives an arithmetic floor of **2/3 = 0.667 for the death
reporting rate** and a ceiling of **20/21 = 0.952 for cases**. One probable death out of three
dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of
2 242 samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 20.5 %; **594 of 604
alerts verified (98.3 %)**; all 831 listed contacts through 21-day follow-up with none under
active monitoring; complete outcome ascertainment (18 recovered + 2 died = 20); all suspected
cases reclassified after investigation, so no residual suspect backlog; four laboratories plus two
mobile laboratories; **3 525 persons tested** (up from 2 482 on the dashboard's earlier snapshot)
and 5 465 travellers screened; a 7-1-7 Early Action Review completed; and **56 days elapsed at the
anchor** (65 at `forecast_date`) since the last confirmed case of 21 June, with WHO recording 31
consecutive days without a case on 16 August and no reintroduction signal — itself evidence that
no substantial undetected chain was running when the episode closed. `z_c` is trimmed 1.40 → 1.35
and `z_d` 0.27 → 0.26 for that reason.
*Downward evidence (residual missed cases)*: 15 of the 20 confirmed cases were **imported from
DRC** through cross-border care-seeking and trucking, the last a truck driver symptomatic from
15 June who entered on 19 June and was isolated only on 20 June; informal cross-border movement
plus a documented DRC-side belief that "a cure is available in Uganda"; case 2 treated for
suspected malaria before recognition; contact-follow-up completeness reported inconsistently in
late May (Africa CDC 36 % vs WHO 93 %); stigma flagged by Africa CDC as suppressing presentation;
and WHO's continued assessment (16 August) that Uganda remains at particularly high risk of
importation along the Ariwara–Aru–Mahagi and Beni–Kasindi corridors.
*CFR signal*: the crude confirmed CFR of **2/20 = 10.0 %** sits well *below* the 32.8 % BDBV
benchmark, so — unlike DRC — the CFR signal points to good ascertainment of milder cases. With
n = 20 the exact binomial 95 % CI on 2/20 is ≈ 1.2–31.7 %, so this signal is weak and says nothing
about *death* ascertainment, which here is set by the probable death.

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) | Implied true total |
|---|---|---|---|---|
| cases | **0.915** (0.881–0.938) | 0.815–0.957 | **1.09×** (1.04–1.23) | ≈ 21.9 (20.9–24.5) |
| deaths | **0.658** (0.626–0.691) | 0.566–0.775 | **1.52×** (1.29–1.77) | ≈ 3.04 (2.6–3.5) |

**Why cases and deaths differ (Uganda) — and why the ordering is the *opposite* of DRC.** In DRC
the missing burden is mild cases that never presented, so cases are worse ascertained. In Uganda
the mild-case funnel was short and sensitive (urban Kampala metro, 0.89 % positivity, closed
contact lists, all suspects adjudicated), so only ~1–2 cases out of 22 are plausibly missing. The
death gap is not a surveillance gap at all but a **laboratory-confirmation gap on a single known
death**: WHO's probable death is a documented, epidemiologically linked fatality that never
obtained a positive laboratory result and is therefore excluded from the confirmed count of 2.
With a denominator of three, that one classification decision produces a 1.5× factor. The death
interval must be read as "the probable death counts, or it doesn't", not as a fine-grained
percentage.

## 6. What changed since the 2026-08-18 prior, and why

| Item | 2026-08-18 | 2026-08-25 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-15, 4 945 / 2 325, CFR 47.0 % | **2026-08-22, 5 514 / 2 642, CFR 47.9 %** | INSP SitRep N°0100 (via `spread_summary.json`); the CSV needed two new column-shift corrections (§1.4–1.5) |
| Uganda anchor | 2026-08-08 | **2026-08-16** | WHO's report of 16 August records 31 consecutive days without a new confirmed case, so the frozen 20 / 2 hold at that date; counts themselves last restated by Africa CDC No. 83 |
| WHO vintage | external sitrep 12, data as of 2 Aug | **external sitrep 14, data as of 16 Aug** | six days behind the anchor instead of thirteen |
| Delay-adjusted CFR | 0.495 | **0.499** | crude CFR rose 47.0 → 47.9 %; censoring correction smaller (effective denominator 96.0 % vs 95.1 %) as incidence flattened |
| λ (severity uplift) | 1.15 | **1.14** | Haut-Uélé capacity 78 → 130 beds with seven operational CTEs; 1 184 national beds at 63.4 %; first 16 520 Gavi ERVEBO doses arrived 21 Aug for compassionate use (no established BDBV cross-protection) |
| ρ (non-CTE share of reported deaths) | 0.59 | **0.59** (unchanged) | anchor-week flow 185/317 = 58.4 % ≈ last week's 58.2 %; cumulative-consistent arithmetic 0.578; WHO's new six-week average 162/260 = 62.3 % brackets it from above |
| `s` (non-CTE death capture) | 0.72 (0.53–0.88) | **0.74** (0.55–0.89) | Ituri swab/alert 61.2 → **63.1 %** and burial/alert 75.4 → **81.8 %**; North Kivu 219/225 = 97.3 %; **Haut-Uélé recovered** (6/6 on 21 Aug after 1/8 on 15 Aug) — partly offset by Bas-Uélé 0/2 and thin pillar reporting |
| Case-funnel prior (strand 2) | 0.55 (0.29–0.80) | **0.56** (0.30–0.81) | validated-suspect investigation 85.9 → **90.3 %**, IPC ring opening 13.9 → **20.3 %**, Ituri positivity 30.9 → **20.5 %**, Bas-Uélé resumed alert reporting — against contact elicitation of **6.5 per case** and strategic point-of-entry functionality of **36 %** |
| κ | 0.960 | 0.961 | fixed pre-detection deficit diluted by a 13.6 % larger cumulative |
| **Backfill credit β** | 0.10 (0.03–0.26) | **0.09 (0.025–0.24)** | batch reconciliation now absent **four** weeks running; only two single-unit corrections over 16–22 Aug |
| **DRC cases factor** | 1.64 (1.33–2.17) | **1.64 (1.33–2.17)** | current-gap factor essentially flat, 1.78 → **1.76**; the small funnel and `s` gains are offset by the higher CFR_adj and the smaller β |
| **DRC deaths factor** | 1.25 (1.12–1.54) | **1.24 (1.11–1.50)** | current-gap factor 1.29 → **1.27** on the stronger `s`, partly offset by the smaller β |
| **Uganda cases factor** | 1.10 (1.05–1.23) | **1.09 (1.04–1.23)** | no new Uganda counts; the lengthening closure (56 days past the last case at the anchor) trims `z_c` |
| **Uganda deaths factor** | 1.52 (1.29–1.78) | **1.52 (1.29–1.77)** | unchanged mechanism: WHO's probable death against a denominator of three |

Direction of travel for DRC: **ascertainment stabilised this week**, halting the previous week's
deterioration. The current-gap factors moved from 1.78 → **1.76** (cases) and 1.29 → **1.27**
(deaths). The proximate causes are all in-repo and mutually consistent: the burial/swab stream
strengthened in Ituri and recovered in Haut-Uélé, validated-suspect investigation and IPC ring
opening improved, and Ituri's test positivity fell by ten points — while contact elicitation
(6.5 of 40–60 per case), strategic point-of-entry functionality (36 %), absconding for want of
food and the spread into two more health zones all pull the other way. The published (permanent)
factors are unchanged for cases and slightly better for deaths, because the gains were partly
offset by the smaller backfill credit. Both the current-gap and the published views are stated so
a reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this
   setting truly kills ~50–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of
   54.8 %), then `p/q → 1` and case underreporting collapses toward the death figure (~1.25×). If
   the true CFR is at or below the pooled 32.8 %, case underreporting rises above 1.9×. This
   drives the 90 % interval of 1.33–2.17.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda
   cases is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true
   understates case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.52) carries this
   in both directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set
   β = 0 and the DRC factors are **1.76 (cases) and 1.27 (deaths)**; set β at its 95th percentile
   (0.24) and they are ~1.49 and ~1.20. It is calibrated from five WHO/INSP weeks — one with a
   large reconciliation, four with none — and an assumed 2–3-week lag the repository does not
   measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment).
5. **The contact-elicitation figure is a coverage statement, not a case-ascertainment
   measurement.** The 6.5 contacts per Ituri case (and Africa CDC's 17.7–26.5 % of expected)
   bounds how much of the contact population is under observation; Polonsky 2021 shows that
   missing contacts is where cases are lost, but the translation from contact coverage to a case
   reporting rate is not linear — most cases in this outbreak are detected through community
   alerts and post-mortem swabs, not through contact lists. It is therefore used to *shift and
   widen* strand 2, not to set it.
6. **`s` is not directly measured**, and its inputs remain thin: the 63.1 % Ituri swab/alert ratio
   is computed over the 9 of 14 reporting health zones, North Kivu's 97.3 % over 7 of 12, and
   Bas-Uélé contributes only two observations (both failures). A true capture–recapture estimate
   would need two overlapping line lists — safe-burial records versus the DHIS2 confirmed list —
   which the repository does not contain and which remains the single highest-value missing
   dataset here.
7. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
   symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
   et al. *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.*
   PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
   in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
   that village's total caseload. No BDBV serosurvey exists for the present outbreak.
8. **Geographic heterogeneity is averaged away**, and the extension to a 56th and 57th health zone
   makes this worse. Ascertainment plausibly ranges from relatively good in Ituri (CFR 44.8 %,
   83.6 % of the caseload, positivity 20.5 %) to poor in North Kivu (68.6 %) and essentially
   unmeasured in Haut-Uélé (contact follow-up 56.6–77.9 %, Isiro 120 % and Wamba 140 % occupancy,
   points of control on strike), Tshopo (alert data "not available" on 16 Aug) and **Bas-Uélé
   (contact follow-up 18.6–59.5 %, no ambulance, both of its death alerts unswabbed)**. The single
   national number is a burden-weighted average dominated by Ituri.
9. **The strike/demotivation and food-supply cluster is visibly degrading indicators** — named as
   a cause of the ring-opening shortfall, of six Haut-Uélé points of control losing reporting, and
   directly of 10 of the 14 escapes from Ituri treatment centres on 21 August. If it persists it
   will degrade both funnels further; the parameters above price in only its observed effect to
   date.
10. **Compassionate ERVEBO is an unquantified wildcard.** ERVEBO is licensed against *Zaire*
    ebolavirus; its cross-protection against Bundibugyo virus is not established. If it works, both
    the true CFR and the true case count fall going forward; if it does not, nothing changes. It
    cannot affect the cumulative counts at this anchor, and λ is trimmed by only 0.01 for it.
11. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read
    as "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained
    percentages. Uganda's anchor also rests on an *absence* of new counts (WHO's 31-day statement)
    rather than a fresh restatement of 20 / 2.
12. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `forecasts/underreporting/2026-08-25_underreporting_model.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.957, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped,
to within rounding (tolerances 0.0015 and 0.006), for all four (country, metric) pairs;
`lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 12 rows; 6 rows per country; one consistent
`anchor_date` per country (DRC 2026-08-22, Uganda 2026-08-16); case and death reporting rates
differ materially in both countries and in opposite directions; DRC and Uganda differ materially
on both metrics; header matches the specification exactly and carries no `horizon` /
`days_from_anchor` column.
