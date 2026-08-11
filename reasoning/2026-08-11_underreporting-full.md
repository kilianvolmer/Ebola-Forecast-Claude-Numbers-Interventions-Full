# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date:** 2026-08-11
**Output:** `forecasts/underreporting/2026-08-11_full.csv` (12 rows = 2 countries × 2 metrics × 3 quantities)
**Type:** present-state nowcast of the *permanent* undercount (cases and deaths that will never be
captured), keyed to `anchor_date`. It is **not** a late-reporting/backfill estimate and **not** a
four-week forecast of counts, regime or spillover. There are no `+1..+4` horizons.
**Priors:** `forecasts/underreporting/2026-07-28_full.csv` and `2026-08-04_full.csv` with their
reasoning files (used as priors and explicitly compared against in §6, not copied).

---

## 1. Anchor and reported counts (all from in-repo files)

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-08-07** | **4 209** | **1 916** | `data/processed/DRC_numerical_data_daily.csv` (last row values); provenance `data/processed/DRC_numerical_data_daily_metadata.json` → INSP SitRep n°085 (`https://insp.cd/sitrep-n085-mvebdb-07-08-2026/`); `data/spread-summaries/spread_summary.json` attributes 4 209 / 1 916 to SitRep n°085 **for the reporting day of 7 August 2026**, and Africa CDC executive brief No. 82 (reporting date 7 August) gives the identical 4 209 / 1 916 / 828 recoveries |
| Uganda | **2026-08-07** | **20** | **2** | `data/spread-summaries/spread_summary.json` (Africa CDC executive brief No. 82, reporting date 7 August 2026, which retains Uganda's 20 / 2 "only as historical continental totals"); same values in `data/processed/uganda/numerical_data_uganda_numerical_values.csv` (national MoH dashboard, `dashboard_as_of_date: 2026-07-28`) |

Supporting DRC figures at the anchor: 828 recoveries; Ituri 3 636 / 1 551, North Kivu 470 / 315,
Haut-Uélé 91 / 44, Tshopo 9 / 5, South Kivu 3 / 1; 53 of 140 health zones and 246 of 3 104 health
areas across five provinces.
Supporting Uganda figures: 18 recoveries, 15 imported / 5 local cases, 0 patients in isolation,
0 contacts under follow-up, 831 contacts listed and 821 completed 21 days, 604 alerts of which
594 verified, 2 482 persons tested, 5 465 travellers screened.

**Three in-repo data corrections applied (documented in `scripts/underreporting_2026-08-11_cfr_adj.py`):**

1. The CSV row dated **2026-08-06** carries `cases=5, deaths=53, recovered=3, suspected=4`. These are
   not cumulative values; `DRC_numerical_data_daily_metadata.json → insp_gap_fallbacks` shows it is a
   failed grid parse of the INSP fallback. **Dropped.**
2. The last CSV row is dated **2026-08-08** but carries 4 209 / 1 916, which both INSP (SitRep n°085)
   and Africa CDC (brief No. 82) attribute to the **reporting day 7 August 2026**. The CSV date is the
   publication date; the *as-of* date of the counts is 7 August, so `anchor_date = 2026-08-07`.
3. Reporting days **5 and 6 August are missing** from the CSV. Their values are taken from
   `spread_summary.json`: INSP SitRep n°083 = 4 053 / 1 850 (5 Aug) and n°084 = 4 120 / 1 887 (6 Aug).
   Africa CDC brief No. 80 gives 4 053 / **1 851** for 5 August; **INSP, the national authority, is
   preferred** over the aggregator on this matching date (a one-death discrepancy).

**Crude confirmed CFR, DRC, at the anchor:** 1 916 / 4 209 = **45.52 %** (INSP states 45.5 %).

**Source reconciliation on matching dates.** INSP and Africa CDC agree on 4 209 / 1 916 (7 Aug),
4 120 / 1 887 (6 Aug) and the health-zone count of 53; they differ by one death on 5 August (INSP
1 850, Africa CDC 1 851) — INSP retained. WHO's external situation report 12 (data as of 2 August)
"reports the same national totals" and the same crude CFR of 44.9 % as INSP for that date. For
Uganda, the MoH dashboard and Africa CDC give 20 / 2 while **WHO carries 21 cases / 3 deaths
(CFR 14.3 %)** because it additionally counts **1 probable case = 1 probable death**; this is a
case-definition difference, not a count disagreement, and WHO — the more authoritative source on
classification — is followed for the probable, which is load-bearing for the Uganda death estimate (§5).

Qualitative evidence throughout comes from `data/context-summaries/context_summary.json`
(`surveillance_data_quality`, `community_behavior`, `security_access`, `health_system`,
`risk_assessment`, `population_mobility`), `data/spread-summaries/spread_summary.json`,
`data/npi-summaries/npi_summary.json` and `data/pharma-summaries/pharma_summary.json`
(underlying sources INSP, WHO AFRO, Africa CDC). **No current-outbreak figure in this document comes
from the web**; the web was used only to verify the published methods and benchmarks cited in §3.

## 2. Countries included / excluded

**Included**

* **DRC — the only country with active/ongoing transmission at the anchor.** `spread_summary.json`
  carries DRC as `status: active` with last confirmed case 2026-08-07. Two new health zones were
  reached on 5 August (**Gombari**, Haut-Uélé — a case imported from PK-51 Nia-Nia who subsequently
  died — and **Bafwasende**, Tshopo, both on the Nia-Nia axis), taking the outbreak to **53 of 140
  health zones**, which INSP calls "a geographic diffusion after several days of stability". WHO
  (2 August) judges the outbreak "continues to expand rapidly", is "now the largest Bundibugyo virus
  disease outbreak ever recorded and the second largest Ebola disease outbreak in history", and
  reports 42 of the then-51 zones with a confirmed case in the preceding 21 days.
* **Uganda — included but flagged: the episode is CLOSED.** `spread_summary.json` carries Uganda as
  `status: ended`; the MoH declared the outbreak over on **28 July 2026**, and Africa CDC briefs No. 77
  and No. 79–82 (2, 4–7 August) repeat that its 20 / 2 are retained "only as historical continental
  totals" and "are not included in DRC operational indicators". WHO external situation report 12 (data
  as of 2 August) records the full **42 days elapsed** since the last confirmed case of 21 June, the
  last patient discharged 16 July, and all contacts through 21-day follow-up.
  *Judgement call (unchanged from 2026-08-04):* under a strict reading of "active/ongoing
  transmission" Uganda would be dropped. It is retained because (a) it is not an
  imported/medevac-only country — **5 of its 20 confirmed cases were locally acquired** — and (b) the
  completeness of its now-frozen cumulative totals remains a meaningful, estimable quantity. Its six
  rows must be read as a **retrospective ascertainment estimate for a closed episode**, not as an
  active-transmission nowcast.

**Excluded**

* **France** — one imported, laboratory-confirmed case (an ALIMA intensive-care physician returning
  from Bunia, notified 24 June 2026), recovered, no secondary transmission; `status: silent`.
* **Germany** — one medically evacuated responder (a US humanitarian logistician infected in Bunia,
  treated at Frankfurt University Hospital); medevac only, no local transmission, and Germany does not
  appear in WHO's country summary table.
* Both are **single imported / medevac cases with complete ascertainment by construction**, so no
  underreporting estimate is meaningful for them.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout** (CFR deconvolution):

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is
than death ascertainment — the "missed milder cases" signal. It yields only the *ratio*, so `q` is
built bottom-up from where deaths occur and how they are captured, `p` is recovered from the ratio
and blended with an independent surveillance-funnel prior, and a final step credits back the share of
the currently-missing stock that retrospective reconciliation will still recover (§3.6). Everything is
propagated by Monte Carlo (600 000 draws).

Reproducibility (scripts under `scripts/`):

* `underreporting_2026-08-11_cfr_adj.py` — delay-adjusted CFR from the in-repo INSP series.
* `underreporting_2026-08-11_mc.py` — the Monte Carlo producing the reporting-rate quantiles.
* `underreporting_2026-08-11_write_csv.py` — writes the CSV and runs the full self-check.

### 3.1 Delay-adjusted observed CFR, DRC

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative counts linearly interpolated onto a daily grid across sitrep gaps) and
`F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed deaths
in this outbreak are community deaths confirmed by **post-mortem swab** — case and death notified the
same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean 6 d (sd 4 d), with
`w0` set to the non-CTE share of confirmed deaths (§3.3).
*Method source (verified this run):* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP,
*Early epidemiological assessment of the virulence of emerging infectious diseases*, PLoS ONE
2009;4(8):e6852, PMID 19718434 (https://pubmed.ncbi.nlm.nih.gov/19718434/); implemented as
`cfr_static()` in the epiverse-trace **cfr** package
(https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html).

* Crude CFR 0.4552 → **delay-adjusted CFR = 0.4788** at `w0 = 0.60, μ = 6 d`.
  Effective denominator 4 002 of 4 209 reported cases (95.1 %) — right-censoring is small precisely
  because most deaths are ascertained *at* death.
* Sensitivity: 0.4652 (`w0 = 0.75, μ = 4 d`) to 0.5054 (`w0 = 0.45, μ = 9 d`).
* Sampled as **N(0.479, 0.025) truncated [0.40, 0.58]**.

The crude confirmed CFR continues its monotone climb on the in-repo series — 25.5 % (21 Jun) → 32.1 %
(5 Jul) → 36.6 % (12 Jul) → 39.9 % (19 Jul) → 44.1 % (26 Jul) → 44.9 % (2 Aug) → **45.5 % (7 Aug)** —
which WHO attributes to delayed case detection, referral and access to treatment plus the continued
predominance of community deaths, i.e. WHO reads the rise as an **ascertainment artefact**, not
increased virulence.

### 3.2 Expected ("true") CFR benchmark — **labelled benchmark**

**Benchmark:** pooled case fatality rate for **Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (Zaire 66.6 %, Sudan 48.5 %).
*Source (re-verified this run):* Izudi J, Bajunirwe F. *Case fatality rate for Ebola disease,
1976–2022: a meta-analysis of global data.* J Infect Public Health 2024;17(1):25–34.
doi:10.1016/j.jiph.2023.10.020, PMID 37992431 (https://pubmed.ncbi.nlm.nih.gov/37992431/).

Supporting primary BDBV benchmarks (web, cited as background):

* 2007 Uganda BDBV index outbreak — **17/43 = 40 %** among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al. Emerg Infect Dis 2010;16(12):1969–72,
  doi:10.3201/eid1612.100627.
* 2012 Isiro (Haut-Uélé, DRC) BDBV outbreak — 62 cases, 34 deaths, **CFR 54.8 %**; among documented
  patients, ETC-treated confirmed 9/18 (**50.0 %**), community-detected confirmed 4/18 (22.2 %),
  community probable 15/16 (93.8 %). Kratz T, Roddy P, Oloma AT, et al. PLoS ONE 2015;10(6):e0129333,
  doi:10.1371/journal.pone.0129333. The cleanest illustration of the mechanism modelled here: *how* a
  case is detected drives its apparent CFR far more than the virus does.

The pooled 32.8 % is multiplied by a **severity uplift λ ~ N(1.15, 0.12) truncated [0.85, 1.60]**,
because the present setting is worse than the historical pooled average:

* **No licensed BDBV vaccine and no proven therapeutic.** `pharma_summary.json` at the anchor: the
  WHO-supported **PARTNERS** trial (MBP134 / remdesivir, opened 2 July) has **60 participants**
  (40 CTE CME, 20 CTE Elikya) as of 5 August and **EBO-PEP** (obeldesivir post-exposure prophylaxis,
  opened 14 July) has **41** (33 / 8); INSP lists "repeated community expectations about the
  availability of a vaccine" among the persistent community challenges on 7 August, and no vaccination
  data at all are reported for Ituri.
* ~60 % of confirmed deaths still occur before or outside a treatment centre (§3.3).
* North Kivu **intra-treatment-centre mortality rose to 39 %** on 6 and 7 August (247 cumulative
  CTE/CT admissions, 200 confirmed) from 35–36 % the previous week; its IPC scorecards read 25.8 %
  (Beni), 32.3 % (Butembo) and 29 % (Katwa).
* **No standard CTE exists in any of Haut-Uélé's six affected health zones** (INSP and Africa CDC,
  7 August); Nizi, ISTM and Bambu ran "up to 233 % saturation for confirmed cases" (4 August) and
  Rwampara/ISTM/Nizi were saturated again on 7 August.
* **New:** "non-payment and demotivation of providers" is INSP's **second-ranked challenge** from
  5 August — a hygienists' strike at the CTE CME of Bunia with only a "timid resumption" of work,
  unpaid North Kivu providers including the police guarding health facilities, an announced strike of
  the psychosocial pillar at Beni — with the stated impact of "interrupting or slowing admissions to
  the treatment centres".
* Counterweight (why λ is not larger): capacity has genuinely eased in the epicentre. Ituri stood at
  595 patients on 860 beds (**69.2 %**) on 7 August with 840 installed (412 confirmed / 428 suspected)
  after the **120-bed Rwankole CTE** was inaugurated on 4 August; national capacity was 1 050 beds
  across 33 facilities at 67.3 % occupancy (WHO, 2 August); cumulative recoveries reached 828; and
  Ituri's provincial CFR is 42.7 % — close to the Isiro ETC figure of 50 % and MacNeil's acute-phase
  40 %. Free-of-charge care runs in four priority Ituri zones.

→ **CFR_true = 0.375 (50 % 0.338–0.415; 90 % 0.288–0.476)**, i.e. the CFR expected if *every*
symptomatic BDBV case in this setting were counted.

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.784 (90 % 0.594–1.000)**, capped at 1 because a death must
first be a case and post-mortem swabbing is the principal death-capture route, so cases cannot be
better ascertained than deaths here.

Provincial cross-check of the same signal (INSP SitRep n°085 / Africa CDC brief No. 82, 7 August):
case fatality **67.0 % in North Kivu vs 42.7 % in Ituri** — a 24-point gap INSP reads explicitly as
"the mark of very late detection" — with Haut-Uélé 48.4 %, Tshopo 55.6 % and South Kivu 33.3 %. At
health-zone level (SitRep n°083, 5 August) the same gradient runs from Beni 49/65 = **75.4 %** and
Komanda 29/39 = 74.4 % down to Bunia, the best-served zone, at 297/967 = **30.7 %**. Case
ascertainment, not virulence, is what varies.

### 3.3 Death ascertainment, DRC (bottom-up)

**ρ — non-CTE (community / ordinary-facility) share of *reported* confirmed deaths**

| Measurement | Value | Source |
|---|---|---|
| WHO, **cumulative** at 2 Aug | **55.4 %** of all confirmed deaths occur outside designated treatment facilities | `context_summary.json` |
| INSP national daily split, 3 Aug | 30/44 = **68.2 %** (INSP's own analysis section gives 28/44 = 63.6 %) | `context_summary.json` |
| INSP national daily split, 4 Aug | 37/52 = **71.2 %** (Ituri 35/47 = 74.5 %) | `context_summary.json` |
| INSP national daily split, 5 Aug | 33/49 = **67.3 %** (Ituri 27/38 = 71.1 %) | `context_summary.json` |
| INSP national daily split, 7 Aug | 21 community + 8 in treatment centres of 29 = **72.4 %** | `spread_summary.json` |
| North Kivu, cumulative at 2 Aug | **209 / 285 = 73.3 %** community | `context_summary.json` |

Cumulative-consistent arithmetic: `(0.554 × 1 707 + 0.695 × 209) / 1 916 = (945.7 + 145.3)/1 916 =`
**0.569**, where 0.695 = 121/174 is the pooled community share of the deaths itemised on 3, 4, 5 and
7 August. The INSP daily itemisation is known to be incomplete and to skew community (its 6 August
edition announces 15 new confirmed deaths on the cover and 42 in the key messages, against an actual
cumulative rise of +37), so the truth sits a little above the mechanical 0.569.
→ **ρ ~ N(0.60, 0.05) truncated [0.47, 0.76]** (2026-08-04 prior 0.59; 2026-07-28 prior 0.654).

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches the
body → post-mortem swab taken → tested).

*Upward evidence — this is the week's clearest improvement*
* **Ituri post-mortem swabs per death alert: 55/78 (70.5 %) on 3 Aug, 63/83 (75.9 %) on 4 Aug,
  53/69 (76.8 %) on 5 Aug, 44/74 (59.5 %) on 7 Aug — pooled 215/304 = 70.7 %**, against ~53 % pooled
  over the equivalent days of the previous week.
* Ituri cumulative since 20 May: **2 914 safe-and-dignified burials on 3 583 death alerts = 81.3 %**
  (was 2 629/3 247 = 81.0 %); 60 burials of 69 alerts on 5 August.
* North Kivu continues to swab **essentially every body it is alerted to**: 33/33 (5 Aug), 43 swabbed
  with 46 burials (6 Aug), 44 sampled with 42 burials (7 Aug).
* Tshopo: **8 of its 9 community deaths (89 %)** received a safe and dignified burial (5 Aug).
* Risk communication actively recovers refusals: seven burials accepted at Mangala, Rwampara, Komanda
  and Nia-Nia on 5 August after negotiation; a safe burial was carried out for the Gombari case.
* Diagnostic reach continues to widen: a solar system commissioned for the Isiro laboratory,
  RadiOne machines dispatched to Wamba, Boma-Mangbetu and Rungu, Tshopo biologists and Red Cross
  members briefed on swabbing and sample transport.

*Downward evidence*
* **Burial-pillar reporting completeness collapsed**: Ituri reported IPC/burial data from only
  **10 of its 29 health zones (34 %)** on 7 August (13/32 = 40.6 % on 3 Aug, 15/32 = 46.8 % on 4 Aug),
  and North Kivu from **5 of its 11** — so the good swab/alert ratios above are measured on the
  reporting zones only.
* **INSP's first-ranked challenge on every reporting day** remains "community resistance to safe and
  dignified burials and to post-mortem sampling, and insecurity targeting the teams", with the stated
  impact "delayed confirmation, **under-estimation of cases** and the continuation of transmission
  chains around deaths".
* Failures continue: burials failed at Bambu, Nyankunde, Rwampara and Tchomia (Ituri) and Kalunguta
  (North Kivu) on 6 August; **six burials were not carried out in Ituri (Aru, Mangala, Mandima) on
  7 August**, one failed at the Kitatumba CTE in Butembo, and **a body was taken away by the family at
  Isiro** (Haut-Uélé), where INSP also records outright denial of the disease.
* Insecurity: seven security escorts were required for the burial, communication and IPC teams on
  6 August and six at Butembo and Oicha on 7 August; the security component of the first-ranked
  challenge now cites "assaults on teams in the burial zones of North Kivu and the non-accessibility
  of the **Bundji cemetery**"; Africa CDC (7 August) states that security incidents and resistance to
  safe burials "continue to restrict safe access".
* Community alert generation is the binding constraint in North Kivu: community actors raised
  **278 of 450 expected suspected-case alerts (61.7 %) on 2 August and only 165 (36.6 %) on 3 August**.
* Provinces that simply do not report: **Tshopo transmitted no infection-prevention, burial or
  laboratory data at all for 7 August**; Haut-Uélé presented no alert table for 5 August and no
  case-management data; detection of community deaths there depends on physically reaching remote
  populations.
* The strike/demotivation cluster (§3.2) reaches the burial and psychosocial pillars too.

→ **`s` ~ Beta, mean 0.74 (90 % 0.55–0.89)** (2026-08-04 prior 0.71, 90 % 0.50–0.88).

**`κ` — residual loss ~ N(0.958, 0.028) truncated [0.86, 1.0]**, for (i) the pre-detection period (the
cluster dates to 1 April 2026, ~50 unexplained clustered deaths circulated on social media before the
8 May notification, laboratory confirmation only 14–15 May; a retrospective review at Mongbwalu
surfaced 45 previously unnotified community deaths) and (ii) deaths epidemiologically linked but never
laboratory-confirmed and therefore excluded from the confirmed count. Nudged from 0.955 because the
fixed pre-detection deficit is now diluted by a cumulative 10.7 % larger than at the previous anchor.

**Arithmetic (medians).** Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`,
the observed split ρ implies a true ratio

```
R = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.60 × 0.97) / (0.40 × 0.74) = 0.5820 / 0.2960 = 1.966
q_gap = κ · (a + s·R)/(1 + R) = 0.958 × (0.97 + 0.74×1.966)/2.966
      = 0.958 × 2.4248/2.966 = 0.958 × 0.8175 = 0.783
```

→ **q_gap (current death gap) = 0.785 (50 % 0.729–0.833; 90 % 0.632–0.889)**.

### 3.4 Case ascertainment, DRC — strand 1 (CFR deconvolution)

`p_cfr = q_gap × min(CFR_true/CFR_adj, 1) = 0.785 × 0.784 ≈ 0.615`
→ **0.608 (90 % 0.433–0.802)**.

This is the outbreak's own signal and is endorsed in-repo by both authorities: INSP reads North Kivu's
24-point excess case fatality as "very late detection" and concludes on 3 August that "transmission
still largely escapes the early-detection system"; WHO attributes the CFR rise to detection, referral
and access delays plus the predominance of community deaths.

### 3.5 Case ascertainment, DRC — strand 2 (surveillance funnel + literature prior)

**Beta, mean 0.58 (90 % 0.31–0.82)** — held at last week's value: the funnel improved on contact
follow-up and deteriorated on alert investigation and geographic reach, and the two roughly cancel.

*This outbreak's funnel metrics over the anchor week*

| Indicator | Value | Direction |
|---|---|---|
| National contact follow-up (operational threshold 95 %, restated as 85 % on 7 Aug) | 75.3 % (4 Aug, 13 393/17 781) → 77.7 % (5 Aug, 14 673/18 886) → 83.7 % (6 Aug) → **83.4 % (7 Aug, 14 923/17 896)**, against 79.2 % at the previous anchor | **better** |
| Where the follow-up gap sits | Haut-Uélé **50.1 %** (Boma Mangbetu 25.0 %), North Kivu 77.1 % (Beni 64 %, Katwa 73 %), Ituri 88.8 % but with Bunia at 44.8 % and Mangala at 51.2 % holding 66 % of the province's 2 439 unseen contacts; Fataki saw **no contact at all** on 5 Aug | worse |
| Health zones with cumulative cases but **no contact listed at all** | **Bambu, Damas, Kambala, Kilo, Lolwa** (Ituri, 4 Aug) — five zones, against three a week earlier | worse |
| Alert investigation within 24 h | 82.3 % (3 Aug), 71.2 %/65.6 % (4 Aug — narrative and table disagree), 90.3 % (5 Aug), 93.8 % (6 Aug) **but INSP's own challenge that day states an alert-investigation rate of 27.8 %**; on **7 Aug only 305 of 443 validated suspected cases (68.8 %) were investigated**, INSP describing surveillance performance as *weak* | worse |
| Alert investigation **in the epicentre** | Ituri 61.9 % (3 Aug), **49.0 %** (4 Aug), 76.9 % (5 Aug) against North Kivu's 97.7–98.6 % | worse |
| Apparent test positivity, **Ituri** | 23.3 % (3 Aug) → **36.8 %** (4 Aug) → ~23.6 % (5 Aug) → 20.8 % (6 Aug, 42/202); national 27.3 % (7 Aug, 89/326) | flat / ambiguous |
| Laboratory decentralisation still missing | proximity laboratories still to be installed at Rwampara, Fataki, Bambu-mine, Boga and Mambasa — INSP's seventh-ranked challenge with the stated impact "long confirmation delays and **undetected transmission**"; Tshopo returned no laboratory result at all on several days and none for 7 Aug | worse |
| Points of entry / control | 72.7 % of planned sites activated (4 Aug), Africa CDC 69.4 % (5 Aug); Tshopo 21.1 → 31.6 %, Haut-Uélé 23.7 → 26.3 %; on 7 Aug only **1 of Ituri's 18 strategic sites (5.6 %)** operated without interruption; yield near zero — Haut-Uélé has **never notified a single alert** at its points of entry, and none of its nine alerts on 7 Aug was validated, isolated or referred | worse |
| Geographic extension | **51 → 53 health zones** on 5 Aug (Gombari, Bafwasende), i.e. into the two provinces with the weakest surveillance; WHO notes Isiro and Wamba show the outbreak "becoming increasingly established" in Haut-Uélé | worse |
| Community alert generation, North Kivu | 278/450 (61.7 %) on 2 Aug, **165/450 (36.6 %)** on 3 Aug | worse |
| Absconding / refusal of care | improving: 2 escapes (2 Aug), 1 at the Tshopo CTE (5 Aug); ambulance-transfer refusals 2 of 44 trips (4 Aug) and 1 of 51 (5 Aug); but 8 high-risk contacts at Kongakonga (Tshopo) refused experimental treatment and demanded family-based care | better |
| Household decontamination within 48 h, Ituri | 67 % (55/82, 4 Aug) — a real gain on 34.6–38.9 % last week — but only **20 of 66 case households (30 %) on 7 Aug** | mixed |
| Record completeness | INSP's epidemic curve rests on **3 066 confirmed cases with vital status and symptom-onset date** and its pyramids on 3 415 with age and sex, against a cumulative of 3 973 at that edition (77 % / 86 %); the most recent period is explicitly flagged as potentially incomplete | worse |
| Insecurity / access | "Insecurity and limited access (CODECO, ADF)" remains a standing ranked challenge; armed-group presence limited humanitarian access in North Kivu on 6–7 Aug. **No M23-related access gap is recorded in-repo for this outbreak** | worse |

*External benchmarks used to centre and widen the prior (all verified this run)*

* **Capture–recapture, closest DRC-specific benchmark:** Polonsky JA, Böhning D, Keita M, et al.
  *Novel use of capture-recapture methods to estimate completeness of contact tracing during an Ebola
  outbreak, Democratic Republic of the Congo, 2018–2020.* Emerg Infect Dis 2021;27(12) — contact
  tracing identified **99 % of case-patients with any contacts but only 48 % (95 % CI 43–55) of
  case-patients with infected contacts**, i.e. listing works and *follow-up* is where cases are lost.
  That is exactly the split seen here (17 896 contacts listed, 83.4 % seen, five case-bearing zones
  with no list at all). (https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article)
* **Capture–recapture, early-epidemic worst case:** Gignoux E, Idowu R, Bawo L, et al. *Use of
  capture–recapture to estimate underreporting of Ebola virus disease, Montserrado County, Liberia.*
  Emerg Infect Dis 2015;21(12):2265–7 — MOHSW 227 cases and ETU 99 with 25 in both ⇒ estimated
  **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**, "at least 3-fold higher than
  reported". (https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/)
* **Burial-stream back-calculation:** Dalziel BD, et al. *Unreported cases in the 2014–2016 Ebola
  epidemic.* PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from 6 491
  safe-and-dignified burials of which 386 (9.6 %) swabbed positive: 0.68 (0.45–0.73) Western Area
  Urban, 0.33 Bo, 0.27 Bombali in October 2014, rising to ≥0.83 in all districts by March 2015 —
  i.e. reporting improves markedly as a response matures.
* Meltzer MI, et al. MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor **2.5**
  (reporting 0.40) for Liberia/Sierra Leone.

**Combination:** weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific and
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:
`exp(0.65·ln 0.608 + 0.35·ln 0.586)` → **p_gap (current case gap) = 0.592
(50 % 0.528–0.656; 90 % 0.439–0.745)**.

### 3.6 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss. Last week WHO quantified that flow for the first time (week to 26 July: **272 of 839
case additions = 32.4 %** and **174 of 470 death additions = 37.0 %** came from retrospective data
reconciliation), and β was set to 0.18.

**The key new fact this week is that the flow did not repeat.** WHO (data as of 2 August) attributes
the week's much smaller proportional rises — **16.6 % in cumulative confirmed cases and 18.8 % in
confirmed deaths** — precisely to "the absence of the large retrospective data reconciliation that had
inflated the previous week's rise". What remains in-repo for 3–7 August is only small harmonisation
traffic: North Kivu's provincial total exceeding the sum of its health zones by two deaths, absorbed
on 4 August; Haut-Uélé's cumulative deaths raised 30 → 34 on 2 August; Wanie-Rukula (Tshopo, case
confirmed 29 July) finally integrated on 1 August; Katwa/Butembo reclassifications on 2 August; and
Africa CDC's standing note (6 August) that health-worker and frontline-personnel figures "require
reconciliation".

*Stock–flow calibration.* Averaging the batch flow over the two weeks gives ≈ 140 cases/week; with a
2–3-week reconciliation lag the pending stock is ≈ 280–420 cases, against a missing stock of
`4 209/0.592 − 4 209 ≈ 2 900` cases ⇒ β ≈ **0.10–0.15**.

→ **β ~ Beta, mean 0.13 (90 % 0.04–0.30)**, applied to both metrics as
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`. The upper tail is kept generous because the
flow is demonstrably lumpy: a pending stock may be accumulating invisibly and be released in a future
batch, exactly as on 22 July (when the Ituri/North Kivu database integration moved cases 2 536 → 2 905
and deaths 1 033 → 1 269 in a single day).

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's 174,
because INSP shows part of the death backfill is deaths of **already-counted cases** attached
retrospectively — outcome ascertainment, not recovered undercount (uncertainty §7.4).

## 4. Results, DRC

```
p_DRC = 0.592 + 0.13 × 0.408 = 0.645   (MC median 0.646)
q_DRC = 0.785 + 0.13 × 0.215 = 0.813   (MC median 0.814)
```

| Metric | reporting_rate (50 %) | (90 %) | underreporting_factor (90 %) |
|---|---|---|---|
| cases | **0.646** (0.585–0.706) | 0.496–0.785 | **1.55×** (1.27–2.02) |
| deaths | **0.814** (0.763–0.857) | 0.674–0.906 | **1.23×** (1.10–1.48) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **6 510** (90 % 5 360–8 480) ⇒ ≈ **2 300 cases never captured**;
true deaths ≈ **2 355** (90 % 2 115–2 840) ⇒ ≈ **440 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 2 355/6 510 = **36.2 %** (MC median 36.6 %,
90 % 28.5–44.5 %), reproducing the benchmark 32.8 % × 1.15 = 37.7 % by construction of the identity —
while the *observed* confirmed CFR of 45.5 % is fully explained by 35 % of cases and 19 % of deaths
never being captured.

**Why cases and deaths differ (DRC).** Deaths are ascertained ~1.26× better than cases because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care, and it is running at scale
(2 914 burials on 3 583 alerts cumulatively in Ituri; ~100 % of North Kivu's alerted bodies swabbed;
89 % of Tshopo's community deaths). A case is captured only if someone raises an alert, the alert is
investigated within 24 h, and a sample is collected and tested — and on 7 August only 68.8 % of
validated suspected cases nationally were investigated, with Ituri as low as 49.0 % on 4 August, five
case-bearing zones carrying no contact list at all, and North Kivu's community actors raising 37–62 %
of the alerts expected of them. Mild and moderate illness is invisible to that funnel; a corpse in a
monitored health zone usually is not.

## 5. Results, Uganda (closed episode)

Modelled directly on the counts, because n = 20 cases and 2 deaths make any rate model spurious:

```
C_true = 20 + w_prob + z_c ,   p = 20 / C_true
D_true =  2 + w_prob + z_d ,   q =  2 / D_true
```
where `w_prob ~ Beta(mean 0.82, 90 % 0.42–0.99)` is the weight that **WHO's single probable case /
probable death is a genuine BDBV case-and-death** (the same draw enters both numerators because it is
the same person), `z_c ~ Gamma(mean 1.45, 90 % 0.14–3.90)` further never-ascertained cases, and
`z_d ~ Gamma(mean 0.28, 90 % 0.02–0.80)` further never-ascertained deaths, truncated at `z_d ≤ z_c`.

**The load-bearing fact:** WHO external situation report 12 (data as of 2 August 2026) reports Uganda
as **21 cases (20 confirmed + 1 probable) including 3 deaths (2 confirmed + 1 probable), CFR 14.3 %**,
while the MoH dashboard and Africa CDC report the confirmed 20 / 2 (CFR 10.0 %). Taking WHO's probable
at face value gives an arithmetic floor of **2/3 = 0.667 for the death reporting rate** and a ceiling
of **20/21 = 0.952 for cases**. One probable death out of three dominates the Uganda death estimate.

*Upward evidence (good ascertainment)*: cumulative test positivity **0.89 %** (20 confirmed of 2 242
samples tested, Africa CDC, 13 July) — the mirror image of Ituri's 21–37 %; **594 of 604 alerts verified (98.3 %)**; all 831 listed
contacts through 21-day follow-up with none under active monitoring; complete outcome ascertainment
(18 recovered + 2 died = 20); all suspected cases reclassified after investigation, so no residual
suspect backlog; four laboratories plus two mobile laboratories; 2 482 persons tested and 5 465
travellers screened; a 7-1-7 Early Action Review completed; and — new this week — the **full 42-day
countdown has now elapsed** (WHO, 2 August) with no reintroduction signal, which is itself evidence
that no substantial undetected chain was running when the episode closed. `z_c` is trimmed 1.60 → 1.45
for exactly that reason.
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
| cases | **0.911** (0.876–0.936) | 0.809–0.956 | **1.10×** (1.05–1.24) | ≈ 22 (21–25) |
| deaths | **0.655** (0.621–0.688) | 0.559–0.773 | **1.53×** (1.29–1.79) | ≈ 3.1 (2.6–3.6) |

**Why cases and deaths differ (Uganda) — and why the ordering is the *opposite* of DRC.** In DRC the
missing burden is mild cases that never presented, so cases are worse ascertained. In Uganda the
mild-case funnel was short and sensitive (urban Kampala metro, 0.89 % positivity, closed contact
lists, all suspects adjudicated), so only ~1–2 cases out of 22 are plausibly missing. The death gap is
not a surveillance gap at all but a **laboratory-confirmation gap on a single known death**: WHO's
probable death is a documented, epidemiologically linked fatality that never obtained a positive
laboratory result and is therefore excluded from the confirmed count of 2. With a denominator of
three, that one classification decision produces a 1.5× factor. The death interval must be read as
"the probable death counts, or it doesn't", not as a fine-grained percentage.

## 6. What changed since the 2026-08-04 prior, and why

| Item | 2026-08-04 | 2026-08-11 | Why |
|---|---|---|---|
| DRC anchor | 2026-08-02, 3 802 / 1 707, CFR 44.9 % | **2026-08-07, 4 209 / 1 916, CFR 45.5 %** | INSP SitRep n°085 + Africa CDC brief No. 82 |
| Uganda anchor | 2026-08-01 | **2026-08-07** | Africa CDC brief No. 82 restates the frozen 20 / 2 at that date |
| Delay-adjusted CFR | 0.476 | **0.479** | crude CFR rose 44.9 → 45.5 %, partly offset by the higher same-day mass `w0` |
| ρ (non-CTE share of reported deaths) | 0.59 | **0.60** | WHO's cumulative 55.4 % (2 Aug) combined with a distinctly community-heavy recent flow (121/174 = 69.5 % over 3–7 Aug) |
| `s` (non-CTE death capture) | 0.71 (0.50–0.88) | **0.74** (0.55–0.89) | Ituri swab/alert ratio jumped from ~53 % to **70.7 %** pooled; North Kivu still ~100 %; Tshopo 89 % — tempered by burial-pillar reporting falling to 34 % of Ituri zones |
| Case-funnel prior (strand 2) | 0.58 (0.31–0.82) | **0.58** (unchanged) | contact follow-up 79.2 → 83.4 % **cancels** the epicentre's alert-investigation collapse (Ituri 49 %), extension into Haut-Uélé/Tshopo, and five case-bearing zones without contact lists |
| κ | 0.955 | 0.958 | fixed pre-detection deficit diluted by a 10.7 % larger cumulative |
| **Backfill credit β** | 0.18 (0.05–0.36) | **0.13 (0.04–0.30)** | **WHO states the large retrospective reconciliation of the previous week did not recur**; only small harmonisations are visible for 3–7 Aug, so less of the missing stock is expected to be recovered |
| **DRC cases factor** | 1.52 (1.26–1.96) | **1.55 (1.27–2.02)** | the *current* gap improved (1.72 → **1.69**), but the smaller backfill credit more than offsets it — the published factor rises slightly while ascertainment itself got marginally better |
| **DRC deaths factor** | 1.24 (1.10–1.52) | **1.23 (1.10–1.48)** | genuine improvement in `s` (current-gap factor 1.31 → **1.27**) partly offset by the smaller β |
| **Uganda cases factor** | 1.10 (1.05–1.25) | **1.10 (1.05–1.24)** | no new Uganda data; 42-day closure marginally trims the upper tail |
| **Uganda deaths factor** | 1.54 (1.30–1.81) | **1.53 (1.29–1.79)** | unchanged mechanism: WHO's probable death against a denominator of three |

Direction of travel for DRC: **ascertainment itself is improving slowly** — the current-gap factors
fell from 1.72 → 1.69 (cases) and 1.31 → 1.27 (deaths), driven almost entirely by the burial/swab
stream and by contact follow-up. The published (permanent-undercount) factors move the other way
because a smaller share of the missing stock now looks recoverable through batch reconciliation. Both
views are stated so a reader can substitute.

## 7. Main uncertainties

1. **The severity uplift λ is still the single most influential assumption.** If BDBV in this setting
   truly kills ~45–55 % of *all* symptomatic cases (near the Kratz 2012 Isiro figure of 54.8 %), then
   `p/q → 1` and case underreporting collapses toward the death figure (~1.25×). If the true CFR is at
   or below the pooled 32.8 %, case underreporting rises above 1.8×. This drives the 90 % interval of
   1.27–2.02.
2. **The CFR benchmark is partly circular.** Izudi & Bajunirwe's pooled 32.8 % is computed over
   historically *reported* cases, themselves under-ascertained, so it probably overstates the CFR
   among all true symptomatic infections. MacNeil's ~25 % crude across all putative 2007 Uganda cases
   is the closest all-case BDBV comparator and is well below 32.8 %. Understating CFR_true understates
   case underreporting; the wide λ range (0.85–1.60 ⇒ CFR_true 0.28–0.53) carries this in both
   directions.
3. **The backfill credit β remains the weakest link and it moves the headline directly.** Set β = 0
   and the DRC factors are **1.69 (cases) and 1.27 (deaths)**; set β at its 95th percentile (0.30) and
   they are ~1.40 and ~1.18. It is calibrated from two WHO weeks — one with a large reconciliation,
   one with none — and an assumed 2–3-week lag the repository does not measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths cannot
   be used directly because INSP shows part of that flow is deaths of already-counted cases being
   attached retrospectively (outcome ascertainment). β_d is therefore set equal to β_c.
5. **`s` is not directly measured**, and this week its inputs are *thinner* even as their values
   improved: the 70.7 % Ituri swab/alert ratio is computed over the 34–47 % of health zones that
   reported burial data at all, and North Kivu's ~100 % over 5 of 11 zones. A true capture–recapture
   estimate would need two overlapping line lists — safe-burial records versus the DHIS2 confirmed
   list — which the repository does not contain and which remains the single highest-value missing
   dataset here.
6. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally symptomatic
   infections were included, ascertainment would be materially lower: Richardson ET, et al.
   *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey.* PLoS Negl
   Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people in Sukudu,
   Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of that village's
   total caseload. No BDBV serosurvey exists for the present outbreak.
7. **Geographic heterogeneity is averaged away**, and the spread to Gombari and Bafwasende makes this
   worse. Ascertainment plausibly ranges from relatively good in Bunia (CFR 30.7 %) and Ituri generally
   (42.7 %, 86 % of the caseload) to poor in North Kivu (67.0 %, 73 % of its deaths in the community,
   intra-CTE mortality 39 %) and essentially unmeasured in Haut-Uélé (contact follow-up 50.1 %, no
   standard CTE in any affected zone, never a single point-of-entry alert) and Tshopo (no alert,
   laboratory or burial data at all for 7 August). The single national number is a burden-weighted
   average dominated by Ituri.
8. **The strike/demotivation cluster is new and not yet visible in the indicators.** Non-payment of
   providers is now INSP's second-ranked challenge and explicitly "interrupts or slows admissions"; if
   it persists it will degrade both funnels within a week or two, and none of the parameters above yet
   prices in a sustained industrial action.
9. **Uganda's small numbers.** With 20 cases and 2 confirmed deaths, the intervals should be read as
   "0–5 missed cases" and "the probable death counts, or it doesn't", not as fine-grained percentages.
10. **Interval widths** reflect genuine ascertainment uncertainty, not sampling error. No reporting
    rate is reported as 1.0.

## 8. Self-check result

Run by `scripts/underreporting_2026-08-11_write_csv.py`: **ALL CHECKS PASS** —
`reporting_rate ∈ (0,1]` (max 0.956, never 1.0), `underreporting_rate ∈ [0,1)`,
`underreporting_factor ≥ 1` on every row; `underreporting_rate = 1 − reporting_rate` and
`underreporting_factor = 1/reporting_rate` for the median and both bounds with the tails flipped, to
within rounding, for all four (country, metric) pairs; `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all
12 rows; 6 rows per country; consistent `anchor_date` (2026-08-07) within each country; case and death
reporting rates differ materially in both countries and in opposite directions; DRC and Uganda differ
materially on both metrics; header matches the specification exactly and carries no `horizon` /
`days_from_anchor` column.
