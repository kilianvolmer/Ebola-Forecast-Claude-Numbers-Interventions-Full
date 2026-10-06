# Underreporting nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date:** 2026-10-06 **Information cutoff:** 2026-10-06 00:00 UTC
**Output:** `forecasts/underreporting/2026-10-06_full.csv` (6 rows = 1 country × 2 metrics × 3 quantities)
**Model script:** `reasoning/code/2026-10-06_underreporting_model.py`
(copy at `forecasts/underreporting/2026-10-06_underreporting_model.py`) — reproduces every
number below, asserts every transcribed figure against the in-repo cumulative series, and runs
the self-check.
**Estimand:** of all **true** BDBV cases (by symptom onset) and deaths (by date of death) in DRC
up to `anchor_date`, whether or not they were ever tested, the fraction **ever** reported as a
confirmed case / confirmed death — **including reports that arrive after the anchor**. Reports
still pending are *not* underreporting here. This is a present-state nowcast keyed to
`anchor_date`; it is **not** the late-reporting/backfill estimate, **not** a four-week forecast
of counts, regime or spillover, and it has no `+1..+4` horizons.
**Prior:** `forecasts/underreporting/2026-09-29_full.csv` and
`reasoning/2026-09-29_underreporting-full.md` (used as a prior and compared against in §8, not
copied). No `prior_forecasts/` mount exists in this container; the in-repo prior run is the
comparison.

---

## 1. Anchor and reported counts — all from in-repo files

| Country | anchor_date | Reported confirmed cases | Reported confirmed deaths | Source |
|---|---|---|---|---|
| DRC | **2026-10-02** | **8 442** | **4 080** | `data/processed/DRC_numerical_data_daily.csv`, row `DRC,2026-10-02,8442,4080` |

`anchor_date` is the latest date on or before the cutoff on which the DRC series reports either
cumulative confirmed cases or deaths. The series' last dated row is 2026-10-02 and both
cumulatives are present on it, so the anchor is 2026-10-02 for both metrics (asserted in the
script: `DATES[-1] == ANCHOR`).

**Crude confirmed CFR at the anchor:** 4 080 / 8 442 = **48.33 %** (INSP states 48.3 %).

Corroborated to the unit by INSP situation report **N°141** for the reporting day of 2 October
2026 (`data/spread-summaries/spread_summary.json`): *"66 new confirmed cases of Ebola virus
disease, including 22 community deaths confirmed by post-mortem swab, notified in four provinces
— North Kivu (33), Ituri (28), Haut-Uélé (3) and Tshopo (2) — alongside 16 intra-CTE confirmed
deaths (38 confirmed deaths of the day), taking the national cumulative total to 8,442 confirmed
cases and 4,080 confirmed deaths (case fatality 48.3%) with 2,213 people recovered; of 323
samples analysed, 66 were positive for Bundibugyo virus (20.4% positivity)."*

**Supporting figures at the anchor** (INSP n°141): **64 of 167 health zones (38.3 %)** and 246 of
3 104 health areas (7.9 %) across **seven** provinces — one newly affected zone this week,
**Alimbongo in North Kivu** (4 confirmed cases including 2 deaths); **Ituri 75.5 % of cumulative
confirmed cases** (76.3 % at the previous anchor) and only **42.4 %** of the day's new
confirmations; 846 patients in isolation.

**Provincial reconciliation at the anchor** (provincial entries of `spread_summary.json`):

| Province | cum. cases | cum. deaths | cum. CFR | week Δcases | week Δdeaths | incremental CFR |
|---|---|---|---|---|---|---|
| Ituri | 6 370 | 2 933 | 46.0 % | +215 | +99 | 46.0 % |
| North Kivu | 1 657 | 979 | 59.1 % | +134 | +73 | 54.5 % |
| Haut-Uélé | 352 | 146 | 41.5 % | +21 | +7 | 33.3 % |
| Tshopo | 48 | 16 | 33.3 % | +5 | 0 | — |
| Bas-Uélé | 10 | 4 | 40.0 % | 0 | 0 | — |
| South Kivu | 3 | 1 | 33.3 % | 0 | 0 | — |
| Sud Ubangi | 2 | 1 | 50.0 % | 0 | 0 | — |
| **total** | **8 442** | **4 080** | **48.3 %** | **+375** | **+179** | **47.7 %** |

Both columns reconcile **exactly** to the national cumulatives, and each provincial increment
reconciles to the previous anchor's provincial value (all asserted in the script).

**The two burden provinces swapped severity profiles for a third consecutive week**: Ituri's
incremental CFR fell 54.1 → **46.0 %** while North Kivu's rose 46.3 → **54.5 %**, and North Kivu
now supplies **40.8 %** of the week's confirmed deaths against 27.7 % last week.

### 1.1 In-repo data corrections applied

Two blank-cell repairs, both from the same INSP sitrep series, are carried as explicit
`OVERRIDES` in the script and are unchanged from the 2026-09-29 run:

* **2026-08-05** — both case and death cells blank; SitRep n°083 gives **4 053 / 1 850**.
* **2026-09-16** — cases 7 475 present, deaths blank; SitRep n°125 gives **3 605**.

**No new blank cells appear anywhere in 27 September – 2 October**; all six anchor-week rows
carry both cumulatives. Rows are absent entirely for 2026-05-15, -16, 06-12, -26, -28, 07-16,
-28 and -29; the incidence reconstruction linearly interpolates the cumulative across those gaps.
`parser_preferred_dates` in `DRC_numerical_data_daily_metadata.json` continues to resolve the two
known GitHub/INSP same-date conflicts (2026-08-08, 2026-08-25) in favour of the INSP PDF parser,
and no new preferred date or gap fallback was added this week.
`data/processed/outdated_INSP_reports.csv` records **one supersession inside the anchor week**
(moved 2026-10-05): the INSP post for report date 2026-10-01, report number 140, was replaced
(`2026-10-01_INSP_report.pdf` → `2026-10-01_n141_INSP_report.pdf`). The superseding file is the
one carried, and the counts are unaffected: the CSV's 2026-10-01 row (8 376 / 4 042) still equals
sitrep n°140 for the 1 October reporting day and the 2026-10-02 row (8 442 / 4 080) equals
sitrep n°141 for 2 October, both of which reconcile to the unit against the daily itemisation
in §2.

### 1.2 Source reconciliation

**No new WHO external situation report was published inside the cutoff.** The latest in-repo WHO
vintage is still **external situation report 19 (data as of 20 September 2026)**, so every
WHO-measured indicator in §4–§6 (community/facility death split, safe-burial coverage, 24-hour
transfer, WHO contact follow-up, alert verification) is one week **staler** than the INSP series.
That is itself a finding and is priced into the width of `s` and of the strand-2 prior.

Report 19's deltas are re-asserted against the series as the last independent corroboration:
7 733 − 7 258 = **475** cases and 3 732 − 3 510 = **222** deaths, exactly as WHO states; and WHO's
community/facility split for 14–20 September (**136 / 86**) is reproduced to the unit by INSP's
daily itemisation over the same seven days.

**Three external, web sources published at or before the cutoff reproduce the in-repo series
exactly** (counts are *not* taken from them; they are corroboration only):

1. **AP, carried by the Philadelphia Inquirer, 2 October 2026** — *"4,018 deaths among 8,300
   confirmed cases"*; the in-repo row for **2026-09-30** is 8 300 / 4 018.
   <https://www.inquirer.com/news/nation-world/ebola-virus-containment-congo-20261002.html>
   (asserted in the script). The same report states that weekly counts fell *"from around 850
   cases and 470 deaths a week in mid-July to an average of 490 cases and 230 deaths in
   September"* but that authorities note this *"may reflect insecurity and challenges in getting
   communities to cooperate"* — an on-the-record statement that part of the decline is
   ascertainment, not transmission.
2. **Outbreak News Today, 1 October 2026** — 8 376 cumulative confirmed cases and 4 042 deaths;
   the in-repo row for **2026-10-01** is 8 376 / 4 042 (asserted).
   <https://outbreaknewstoday.substack.com/p/ebola-epidemic-update-october-1>
3. **WHO Disease Outbreak News 2026-DON617** (data as of 7 September 2026) — 6 757 confirmed
   cases in DRC; the in-repo row for **2026-09-07** is 6 757 (asserted).
   <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON617>

Residual divergences carried as uncertainties rather than reconciled away:

1. **Contact follow-up cannot be reconciled inside INSP's own reports.** On 27 September the
   comparative sentence carries an unfilled placeholder and repeats the previous day's provincial
   numerators verbatim while the surveillance section gives 75.9 % and the key messages give a
   third, lower set; on 28 and 29 September the key messages report the *direction of change*
   inconsistently with the surveillance section of the same report; on 2 October the surveillance
   section quotes 73.1 % as both the day's and the previous day's value while the key messages
   give "73,1 vs 80,3 %" against a published 81.3 % for 1 October. The denominator moved
   30 159 → 30 751 → 32 363 → 31 092 → 32 654 in five days. (`context_summary.json` entry 242.)
2. **Alert totals do not reconcile within a report**: on 1 October the surveillance section gives
   2 402 alerts while the provincial table of the same report totals 2 441 (entry 242).
3. **Headline indicators are intermittently omitted.** The active-health-zone count was absent
   from sitreps 136 (27 Sep) and 140 (1 Oct), so Africa CDC carries forward the 56 active zones
   defined in sitrep 138; the cumulative infected-health-worker count was absent from sitrep 141
   altogether; the point-of-entry components do not reconcile with the global traveller total
   (entry 270).
4. **Pillar reporting is partial.** On 2 October the security pillar's section carries its heading
   with no activity at all, only 4 of Haut-Uélé's 7 health zones reported IPC activity, Ituri's
   community-engagement completeness covered **9 of its 28 affected health zones (32.1 %)**, and
   only 2 of 7 provincial health divisions reported safeguarding (entry 194).

Qualitative evidence comes from `data/context-summaries/context_summary.json`,
`data/spread-summaries/spread_summary.json`, `data/npi-summaries/npi_summary.json` and
`data/pharma-summaries/pharma_summary.json` (underlying sources INSP, WHO AFRO, Africa CDC).
**No current-outbreak count in this document comes from the web**; web sources are used only for
(a) the published methods and CFR benchmarks of §3 and §5, (b) the external corroborations above,
and (c) the level anchors listed with their URLs in §6.

## 2. Anchor week (INSP reporting days 27 September – 2 October 2026, sitreps n°136–141)

**This window is SIX reporting days, not seven**, because the previous anchor was 2026-09-26.
Every comparison below is therefore made **per day** or **as a ratio**, never as a raw weekly
total against a 7-day total. Every daily pair is asserted in the script against the cumulative
series, so the whole table reconciles to 8 442 / 4 080 by construction.

| Reporting day | sitrep | new cases | community deaths (post-mortem swab) | intra-CTE deaths | cum. cases | cum. deaths |
|---|---|---|---|---|---|---|
| 27 Sep | n°136 | 49 | 18 | 5 | 8 116 | 3 924 |
| 28 Sep | n°137 | 55 | 17 | 13 | 8 171 | 3 954 |
| 29 Sep | n°138 | 53 | 22 | 6 | 8 224 | 3 982 |
| 30 Sep | n°139 | 76 | 28 | 8 | 8 300 | 4 018 |
| 1 Oct | n°140 | 76 | 19 | 5 | 8 376 | 4 042 |
| 2 Oct | n°141 | 66 | 22 | 16 | 8 442 | 4 080 |
| **6 days** | | **375** | **126** | **53** | | **+179** |

* incidence **62.5 cases/day** against 56.4/day in the previous window (**+10.8 %**) and
  **29.8 deaths/day** against 28.9/day (**+3.3 %**) — the three-week decline in incidence
  **stopped and reversed** this week;
* **incremental CFR 179/375 = 47.7 %**, down from 51.1 %;
* **community share of the week's confirmed deaths 126/179 = 70.4 %** (62.9 % last week) — the
  largest single movement of the week, and adverse for death ascertainment;
* **33.6 % of the week's new confirmations were community deaths confirmed only post mortem**
  (32.2 % last week) — a third of confirmations are of people never detected alive;
* one newly affected health zone (Alimbongo, North Kivu), the first in nine days.

## 3. Method

Let `p = C_rep/C_true` (case reporting rate) and `q = D_rep/D_true` (death reporting rate).

**Identity used throughout (CFR deconvolution):**

```
CFR_true = D_true/C_true = (D_rep/q)/(C_rep/p) = CFR_obs_adj × (p/q)
  ⇒  p/q = CFR_true / CFR_obs_adj
```

An apparent CFR above the disease's expected CFR measures how much *worse* case ascertainment is
than death ascertainment — the "missed milder cases" signal. It yields only the **ratio**, so `q`
is built bottom-up from where deaths occur and how they are captured (§4), `p` is recovered from
the ratio and blended with an independent surveillance-funnel prior (§5–§6), and a final step
credits back the share of the currently-missing stock that retrospective reconciliation will still
recover (§6.1). Everything is propagated by Monte Carlo (600 000 draws, seed 20261006).

### 3.1 Delay-adjusted observed CFR

`CFR_adj(T) = D(T) / Σ_i c_i F(T − t_i)`, with `c_i` the daily incident confirmed cases from the
in-repo INSP series (cumulative linearly interpolated onto a daily grid across sitrep gaps) and
`F` the CDF of the delay from *case report* to *death report*. Because a majority of confirmed
deaths in this outbreak are community deaths confirmed by **post-mortem swab** — case and death
notified the same day — `F` is a mixture: mass `w0` at 0 days plus `1 − w0` on a Gamma with mean
6 d (sd 4 d), `w0` set to ρ, the non-CTE share of confirmed deaths (§4.1). **This is what stops
deaths that have not yet occurred, or not yet been reported, among recent cases from being read
as underreporting.**

*Method source:* Nishiura H, Klinkenberg D, Roberts M, Heesterbeek JAP, *Early epidemiological
assessment of the virulence of emerging infectious diseases: a case study of an influenza
pandemic*, PLoS ONE 2009;4(8):e6852, PMID 19718434; implemented as `cfr_static()` in the
epiverse-trace **cfr** package, whose vignette states the denominator correction
`u_t = Σ_{i≤t} Σ_j c_{i−j} f_j / Σ_i c_i` and cites Nishiura 2009
(<https://epiverse-trace.github.io/cfr/articles/estimate_static_severity.html>).

* Crude CFR 0.4833 → **delay-adjusted CFR = 0.4919** at `w0 = 0.642, μ = 6 d`.
* Effective denominator **8 294 of 8 442 reported cases (98.3 %)** — right-censoring is small
  precisely because most deaths are ascertained *at* death, and smaller than last week (98.1 %)
  because `w0` is larger.
* Sensitivity: 0.4867 (`w0 = 0.80, μ = 4`) to 0.5014 (`w0 = 0.48, μ = 9`).
* Sampled as **N(0.4919, 0.025) truncated [0.42, 0.60]**.

The crude confirmed CFR remains on its plateau: 48.36 % (26 Sep) → 48.35 → 48.39 → 48.42 → 48.41
→ 48.26 → **48.33 % (2 Oct)**. The delay-adjusted value falls 0.4928 → **0.4919** because `w0`
rose with ρ, not because the outbreak got less lethal.

## 4. Death ascertainment (bottom-up) — `q`

### 4.1 ρ — non-CTE share of *reported* confirmed deaths

| Measurement | Value | Source |
|---|---|---|
| INSP daily community/total, 27 Sep | 18/23 = 78.3 % | `spread_summary.json` (n°136) |
| 28 Sep | 17/30 = 56.7 % | n°137 |
| 29 Sep | 22/28 = 78.6 % | n°138 |
| 30 Sep | 28/36 = 77.8 % | n°139 |
| 1 Oct | 19/24 = 79.2 % | n°140 |
| 2 Oct | 22/38 = 57.9 % | n°141 |
| **Pooled anchor week 27 Sep – 2 Oct** | **126/179 = 70.4 %** (62.9 % at the previous anchor) | arithmetic |
| **Pooled over all itemised days 3 Aug – 2 Oct** | **1 431/2 211 = 64.7 %** | arithmetic |
| WHO, week 14–20 Sep (report 19, **not refreshed**) | 136/222 = **61.3 %**; peak **75.0 %** in 31 Aug – 6 Sep | `context_summary.json` (entry 141) |
| WHO cumulative at 2 Aug | 55.4 % of all confirmed deaths outside designated treatment facilities | `context_summary.json` |
| CDC MMWR, as of 21 Aug | **59 %** outside an Ebola treatment unit | MMWR 75(35), 10 Sep 2026 |

**ρ describes the composition of the whole stock of 4 080 reported deaths**, so the
cumulative-consistent value is the natural centre:

```
RHO_CUM_CONSISTENT = (0.554 × 1 707 + 0.6473 × (4 080 − 1 707)) / 4 080
                   = (945.68 + 1 536.0) / 4 080 = 0.608
```

where 0.6473 = 1 431/2 211 is the pooled community share of every death INSP itemised between
3 August and 2 October, and 0.554 is WHO's cumulative share outside designated treatment
facilities at 2 August (the point at which 1 707 deaths had accrued).

It is then tilted towards the current flow, because the stream the response faces **now** is the
one that governs marginal capture:

```
W_RHO_FLOW = 0.35                       # named parameter in the script
RHO_MEAN   = 0.35 × 0.7039 + 0.65 × 0.6082 = 0.2464 + 0.3953 = 0.642
```

`W_RHO_FLOW = 0.35` reproduces the tilt the previous run applied by hand (cumulative-consistent
0.604, flow 0.629, published 0.612 ⇒ an implied weight of 0.32); it is now an explicit parameter
rather than a judgement typed into a constant. The week's daily values ranged **56.7 – 79.2 %** on
six days, so the flow is noisy and is deliberately **not** taken at face value.

→ **ρ ~ N(0.642, 0.05) truncated [0.48, 0.82]** (0.612 last week). **The three-week decline in
the community-death share has fully reversed**: the flow ran 76.0 → 68.3 → 61.2 → 62.9 →
**70.4 %**. More of the death stream is arriving through the channel that depends on a burial
team reaching a body, and less through the channel where capture is near-certain. The WHO
definition matters: a "community death" is any death outside a *designated* Ebola treatment
facility, "including at home, in the community or in another (non-Ebola) health facility", and
approximately 30 % of them occur in non-designated health facilities.

### 4.2 `a`, `s`, `κ`

**`a` — capture probability of a death *inside* a CTE.** Near-complete: those patients are already
confirmed inpatients with recorded outcomes. → **Beta, mean 0.97 (90 % 0.92–0.997)**, unchanged.

**`s` — capture probability of a death in the non-CTE stream** (alert raised → burial team reaches
the body → post-mortem swab taken → tested).

| Province | swab/alert, anchor week | previous week | note |
|---|---|---|---|
| **Ituri** (all 6 days — the 25/26 Sep blackout closed) | **328/488 = 67.2 %** | 69.8 % | burial/alert **72.7 % → 338/488 = 69.3 %**; explicit swab failures 19, 19, 15, —, 27, 10, at Mandima for lack of inputs and teams and elsewhere for family refusal; resistance persisting at Bambu, Rwampara, Mangala and Fataki; burial teams without transport at Kilo, Nia-Nia, Mandima, Damas and Fataki |
| **North Kivu** (3 days with a published pair: 29, 30 Sep, 2 Oct) | **139/143 = 97.2 %** | 98.4 % | 27, 28 Sep and 1 Oct give burials but no swab/alert pair; security escorts still required for burials and one morgue public-order restoration at Beni (1 Oct) |
| **Haut-Uélé** (5 days) | **21/29 = 72.4 %** | 100 % (2 days) | two refusals at Boma Mangbetu (29 Sep), one at Isiro/Tuluba (2 Oct); only 4 of 7 health zones reporting |
| **Bas-Uélé** (4 days with a denominator) | **8/12 = 66.7 %** | 75 % | **no safe burial carried out on any day of the week**; "strong resistance to swabbing" at Buta (Bomea, 1 Oct; Triangle, 2 Oct); one failure at Koteli |
| **Tshopo** | 4 of 6 bodies admitted to the morgues swabbed (1 Oct) | — | one day only |
| **death-weighted across provinces** | **79.6 %** | 78.9 % | weights = the week's provincial death increments (Ituri 55.3 %, NK 40.8 %, HU 3.9 %) — it rises **only** because the death weight moved towards the well-performing North Kivu |
| **pooled Ituri + North Kivu** | **467/631 = 74.0 %** | 81.4 % | **down 7.4 pp** |
| WHO, week to 20 Sep (not refreshed) | 1 176 safe burials after 1 359 death alerts = 86.5 %; Fataki failure rate 53.7 %, Mandima 4.3 % | — | one week stale |

→ **`s` ~ Beta, mean 0.765 (90 % 0.590–0.895)** (0.775 last week). A small trim: the epicentre's
own ratio fell, Haut-Uélé's fell from 100 % to 72.4 %, Bas-Uélé's fell and carried out no safe
burial at all, and the two-province pooled ratio fell 7.4 pp — against which the only improvement,
the death-weighted aggregate, is **mechanical** (it rises because North Kivu's share of deaths
rose, not because any province improved). `s` is held **below every observed aggregate** because
every ratio is conditioned on an alert having been raised at all (§4.3).

#### 4.3 Capture–recapture bound on the burial-alert denominator — materially tighter this week

Ituri offers two partially overlapping capture streams for deaths, now published on **all six**
days of the anchor week:

* **stream A** — safe-burial pillar death alerts: **488** (87 + 82 + 82 + 76 + 92 + 69);
* **stream B** — community-engagement pillar death alerts: **489** (78 + 94 + 67 + 85 + 59 + 106),
  reported from only **8–9 of the province's 28 affected health zones (28.6–32.1 % completeness)**.

**Last week stream B was 0.60 × stream A; this week it is 1.00 × stream A while covering a third
of the zones.** That is direct evidence that the burial pillar's own alert denominator is
incomplete. The overlap `m` is not published, so a Chapman estimator
`N̂ = (A+1)(B+1)/(m+1) − 1` can only be evaluated as a **bound** (technique: Polonsky JA,
Böhning D, Keita M, et al., *Novel use of capture-recapture methods to estimate completeness of
contact tracing during an Ebola outbreak, DRC, 2018–2020*, Emerg Infect Dis 2021;27(12):3063–72,
<https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>):

| assumed overlap `m` | N̂ deaths signalled | swab coverage 328/N̂ |
|---|---|---|
| 488 (A fully nested in B — the best case possible) | 489 | **67.1 %** |
| 450 | 530 | 61.9 % |
| 400 | 597 | 55.0 % |
| 350 | 682 | 48.1 % |
| 300 | 795 | 41.3 % |

Full nesting is the *most favourable* assumption and it only just reproduces the observed
67.2 % swab/alert ratio; any genuine non-overlap — which 29–32 % zone coverage guarantees — pushes
true capture below it. This is a sensitivity, not an estimate, and it is why the 5th percentile of
`s` is held at 0.590. A proper capture–recapture estimate needs the two line lists with their
overlap, which the repository does not contain and which remains the single highest-value missing
dataset here.

**`κ` — residual permanent loss ~ N(0.967, 0.028) truncated [0.86, 1.0]**, for (i) the
pre-detection period (the cluster dates to 1 April 2026, notification 8 May, laboratory
confirmation 14–15 May; a retrospective review at Mongbwalu surfaced 45 previously unnotified
community deaths) and (ii) deaths epidemiologically linked but never laboratory-confirmed and so
excluded from the confirmed count. Nudged 0.966 → 0.967 because that fixed deficit is now diluted
by a cumulative death count 4.6 % larger than at the previous anchor.

### 4.4 Arithmetic (medians)

Since reported non-CTE deaths `= s·T_n` and reported CTE deaths `= a·T_c`, the observed split ρ
implies a **true** ratio

```
R      = T_n/T_c = ρ·a / ((1−ρ)·s) = (0.642 × 0.97) / (0.358 × 0.765) = 0.62274 / 0.27387 = 2.274
q_gap  = κ · (a + s·R)/(1 + R)     = 0.967 × (0.97 + 0.765 × 2.274)/3.274
       = 0.967 × 2.7097/3.274      = 0.967 × 0.82764 = 0.800
```

→ **q_gap (current death gap) = 0.801 (MC median; 90 % 0.661–0.897)**, i.e. a current-gap death
factor of **1.25×**, against 0.812 / 1.23× last week. The whole of the deterioration is the rise
in ρ: more of the death stream now flows through the channel captured at `s = 0.765` rather than
the one captured at `a = 0.97`.

## 5. Case ascertainment, strand 1 — CFR deconvolution

**Expected ("true") CFR benchmark — two benchmarks are now blended, where previous runs used one.**

* **B1 — pooled reported-case CFR for Bundibugyo virus = 32.8 % (95 % CI 25.8–40.2)**,
  meta-analysis of 42 Ebola outbreaks, 16 countries, 1976–2022 (all species pooled 60.6 %
  [51.6–69.4]; Zaire 66.6 %; Sudan 48.5 %; Taï Forest 0 %). Izudi J, Bajunirwe F, *Case fatality
  rate for Ebola disease, 1976–2022: a meta-analysis of global data*, J Infect Public Health
  2024;17(1):25–34, doi:10.1016/j.jiph.2023.10.020, PMID 37992431
  (<https://www.sciencedirect.com/science/article/pii/S1876034123003581>). Computed over
  historically **reported** cases, so it is itself conditioned on ascertainment. SD 0.0367 from
  its 95 % CI.
* **B2 — NEW THIS RUN: ascertainment-ADJUSTED BDBV CFR, Uganda 2007 = 31.4 %
  (95 % CrI 21.8–42.8) pre-intervention**, 25.1 % (16.3–34.6) post-intervention, from a Bayesian
  reconstruction that assumed complete death reporting and allowed for missed non-fatal cases
  (**≈15 % of cases missed**; effective reproduction number 1.55 falling to 0.50 after control
  measures). *Estimated Transmissibility and Case Fatality Rate of Bundibugyo Virus, Uganda,
  2007*, Emerg Infect Dis 2026;32(10), early release **published 16 September 2026**,
  <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> (read 2026-10-06). This is
  conceptually **exactly** the `CFR_true` wanted here — a CFR among *all* cases, not among
  reported ones — and it is BDBV-specific, so it is given real weight. SD 0.0536 from its CrI.

```
w1 = 1/0.0367² = 742.5 ;  w2 = 1/0.0536² = 348.1
CFR_BENCH_MEAN = (0.328 × 742.5 + 0.314 × 348.1) / 1090.6 = 0.3235
CFR_BENCH_SD   = 0.035      # NOT shrunk to the precision-weighted 0.0303: the two
                            # benchmarks are not independent draws on the same quantity
```

Supporting primary BDBV benchmarks (web, background only):

* **2012 Isiro (Haut-Uélé, DRC) BDBV outbreak** — 62 cases, 34 deaths, **CFR 54.8 %**; but
  **ETC-treated confirmed 9/18 = 50.0 %** against community *probable* 93.8 % and
  community-detected *confirmed* 22.2 %. Kratz T, Roddy P, Tshomba Oloma A, et al., PLoS ONE
  2015;10(6):e0129333. The cleanest illustration of the mechanism modelled here: *how* a case is
  detected drives its apparent CFR far more than the virus does.
* 2007 Uganda BDBV index outbreak — 17/43 = 40 % among cases confirmed from acute-phase samples,
  ~25 % crude across all putative cases. MacNeil A, et al., Emerg Infect Dis 2010;16(12):1969–72.

**λ — severity uplift of this outbreak over the BDBV benchmark: 1.11 → 1.10**, sampled as
**N(1.10, 0.12) truncated [0.85, 1.60]**.

*Downward (why λ fell again)*
* **Ituri's incremental CFR fell 54.1 → 46.0 %** over the anchor week.
* **North Kivu's out-of-network share continued to fall**: 261 of 364 hospitalised patients were
  in standards-compliant structures on 2 October (**28.3 % outside**, against 32.0 % at the
  previous anchor), at 63.0 % occupancy.
* **Ituri's beds remain non-binding**: 378 patients, **37.2 % occupancy** on 2 October.
* **Transfer of validated suspects to a CT/CTE improved 49.5 → 52.5 %.**
* **Capacity continued to be built**: the Meteo CTE (Tshopo) extended to 30 beds, the Bafwasende
  CTE and the Kongakonga isolation unit under construction, the Buta transit centre continuing,
  and the local security council validated construction of the Mabalako CTE at Mangina.
* **Vaccination widened at the periphery**: Bas-Uélé reached 1 147 people vaccinated (8.7 % of
  its 13 202 provincial target), with compassionate vaccination started at Aketi (1 Oct) and
  Viadana (2 Oct).

*Upward (why λ is still above 1)*
* **An ERVEBO stock-out halted vaccination *and* the vaccine-efficacy research in the epicentre
  on 30 September**, after 86 people had been vaccinated that day (cumulative 817); the 1 October
  sitrep carries **no vaccination activity for Ituri at all** (`context_summary.json` entry 269).
* **North Kivu's incremental CFR rose 46.3 → 54.5 %** and its cumulative CFR is still the
  country's highest at **59.1 %**.
* **IPC scores stay poor**: North Kivu's mean scorecard 36.6 % (29 Sep) and 42 % at Butembo
  (2 Oct); only **2 of 15** Haut-Uélé facilities at or above 80 %.
* **North Kivu household decontamination ran at 14–42 %** across the week with **no kits issued**
  to any decontaminated household.
* **Pawa and Wamba (Haut-Uélé) still have no standards-compliant CTE**; **Bas-Uélé still has
  neither a compliant CTE nor an ambulance**, its 16 suspected patients held in four
  non-compliant transit centres (Poko 8, Bondo 5, Limba 2, Koteli 1), with 25 kg of chlorine and
  diesel out of stock.
* **Operations interrupted, not merely degraded**: IPC activities suspended at Nizi for
  insecurity (28 Sep); ring opening at Bunia blocked by **a strike of the teams** (2 Oct);
  frontline workers protesting unpaid August and September wages under the slogan
  **"No money, no data!"**; **an Ebola treatment centre burned by soldiers, displacing 19 000
  people** (AP, 2 October 2026); at least 50 health workers dead.

Note that the fall in the **incremental** CFR (51.1 → 47.7 %) is deliberately **not** read as a
fall in λ: it is a composition shift between provinces (Ituri down, North Kivu up) occurring while
the post-mortem-only share of confirmations *rose* (32.2 → 33.6 %), which is the missed-cases
signal and belongs in `CFR_obs_adj`, not in the disease's true severity.

→ **CFR_true = 0.355 (90 % 0.274–0.450)**, i.e. the CFR expected if *every* symptomatic BDBV case
in this setting were counted (0.363 last week; the fall is the new B2 benchmark plus the λ trim).

→ **p/q = min(CFR_true / CFR_adj, 1) = 0.722 (90 % 0.551–0.929)** (0.737 last week), capped at 1
because a death must first be a case and post-mortem swabbing is the principal death-capture
route, so cases cannot be better ascertained than deaths here.

→ **p_cfr = q_gap × p/q ≈ 0.801 × 0.722** → MC median **0.580**.

## 6. Case ascertainment, strand 2 — surveillance funnel + literature prior

**Beta, mean 0.570 (90 % 0.30–0.80)** — trimmed from 0.580. **Last week's single big win
reversed**: the testing net narrowed while positivity rose.

| Indicator | Anchor week 27 Sep – 2 Oct | Previous week | Direction |
|---|---|---|---|
| **Test positivity, Ituri** | 215/1 183 = **18.2 %** | 16.5 % | **worse** |
| **Test positivity, North Kivu** | 134/861 = **15.6 %** (28.4 % on the anchor day) | 9.8 % | **much worse** |
| Test positivity, Haut-Uélé | 21/108 = **19.4 %** | 24.2 % | better, on a tiny base |
| **Three-province pooled** | **370/2 152 = 17.2 %** | 13.8 % | **much worse** |
| **Case-weighted across burden provinces** | **17.3 %** | 14.6 % | **much worse** |
| **Samples analysed per day** | **358.7** | 399.4 | **−10.2 %: the net narrowed** |
| **Alert verification (INSP)** | 12 730/13 987 = **91.0 %** | 96.5 % | **worse** — 1 132 of 2 688 alerts left unverified on 30 Sep (57.9 %, the lowest of the series), then 99.6 % and 99.9 % on the next two days |
| Investigation of validated suspects (INSP) | 2 359/2 381 = **99.1 %** | 96.9 % | better |
| **Transfer of validated suspects to CT/CTE** | 1 249/2 381 = **52.5 %** | 47.9 → 49.5 % | better, still only half |
| **National contact follow-up** | 124 165/157 019 = **79.1 %** pooled over the five days with numerators; **73.1 % on the anchor day** | 80.0 % | **worse**, and far below the 95 % threshold INSP itself cites |
| Contact-denominator instability | 30 159 → 30 751 → 32 363 → 31 092 → 32 654 in five days; comparators irreconcilable on 27, 28, 29 Sep and 2 Oct | same caveat | caveat on every ratio above |
| **Contacts under follow-up per case notified in the previous 21 days** | 32 654/1 329 = **24.6** | 21.2 | better, but partly **mechanical** (the 21-day case count fell 1 463 → 1 329); still half the 40–60 Africa CDC target |
| **IPC rings opened around confirmed cases, Ituri** | 118/213 = **55.4 %** (62.2, 42.4, 55.9, 56.1, 62.1, 53.8 %) | 44.3 % | **better**, but still INSP's first-named Ituri challenge, with named gaps at Komanda, Mangala and Mandima and a team strike at Bunia on 2 Oct |
| IPC rings, North Kivu | 108/146 = **74.0 %** | 76.3 % | slightly worse |
| **Community-alert notification, North Kivu** | 1 258/2 600 = **48.4 %** (39.8, 42.6, 39.4, 71.7 %) on four days | 42.5 % | better, but on the new 650-alert expectation and missing two days |
| **Post-mortem-only confirmations** | **126/375 = 33.6 %** | 32.2 % | **worse** |
| Points of entry / control | 243 800–273 200 travellers/day, 97 %+ screened; **one single alert nationally on 27 September**; eight on 2 Oct; reporting completeness 84.8–98.0 %; a validated live suspect **refused transfer at Mankoko 2 (Mambasa)** on 2 Oct | same | completeness fine, **yield still ~zero** |
| **Absconding / refusal of care** | the two confirmed cases absconded from the Mangobo CTE (Tshopo) were **still at home on 27, 28 and 29 September**, Africa CDC carrying them among its risks to watch; one transfer refusal at Mankoko 2; four cases of reluctance under negotiation at Butembo | same | **unchanged and unresolved** |
| **Reporting completeness of the pillars** | Ituri's community-engagement pillar covered **8–9 of 28 health zones (28.6–32.1 %)** every day; only 4 of Haut-Uélé's 7 zones reported IPC; the security pillar's section on 2 Oct carries its heading with **no activity at all**; the active-health-zone count absent from sitreps 136 and 140; infected-health-worker count absent from sitrep 141 | worse | **worse** |
| Laboratory capacity | 26 active laboratories; national throughput ~360/day this week | same | capacity is not the constraint; **whom the system reaches, and how many samples it chooses to take, is** |

*External anchors for the LEVEL of this prior (all population-level, cited as background):*

* **CDC MMWR 75(35), 10 September 2026** — *"an average of 10.6 contacts were identified per
  confirmed case"* against a target of ≥ 20, and **only 15–20 % of newly confirmed cases had been
  previously identified as known contacts**, so *"most cases are occurring outside known
  transmission chains"*. <https://www.cdc.gov/mmwr/volumes/75/wr/mm7535e1.htm>
* **Fujiwara S, Nishiura H**, *R0 of Bundibugyo virus disease and the critical issue of case
  ascertainment in the Democratic Republic of the Congo*, New Microbes New Infect, published
  7 July 2026 — R0 **3.26 (95 % CI 3.01–3.52)** on suspected + confirmed cases against
  **8.90 (7.17–10.87)** on confirmed cases alone, the gap being an ascertainment artefact of
  expanding testing rather than transmissibility; suspected cases dominated confirmed ones
  throughout the first month, and the suspected-case series was **withdrawn** in June 2026 when
  reporting organisations stopped updating it. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13380055/>
  This is the external statement of why the "suspected cases never tested" signal cannot be
  quantified here at all (§9.12).
* **Polonsky JA, et al.**, Emerg Infect Dis 2021;27(12):3063–72 (DRC 2018–2020) — contact tracing
  identified **792/(792+8) = 99 %** of case-patients with any contacts but only
  **207/(207+227) = 48–49 %** of case-patients with infected contacts.
  <https://wwwnc.cdc.gov/eid/article/27/12/20-4958_article>
* **Gignoux E, Idowu R, Bawo L, et al.**, *Use of capture–recapture to estimate underreporting of
  Ebola virus disease*, Emerg Infect Dis 2015;21(12):2265–7 — Montserrado 2014: MOHSW 227 and ETU
  99 with 25 in both ⇒ **876 (95 % CI 608–1 143)**, reporting ≈ **0.26 (0.20–0.37)**.
  <https://pmc.ncbi.nlm.nih.gov/articles/PMC4672419/>
* **Dalziel BD, Scarpino SV, Hébert-Dufresne L, et al.**, *Unreported cases in the 2014–2016 Ebola
  epidemic*, PLoS Negl Trop Dis 2018;12(1):e0006161 — reporting rates inferred from **6 491
  community burials**: 0.68 Western Area Urban, 0.55 Western Area Rural, 0.33 Bo, 0.27 Bombali in
  October 2014, rising to **≥ 0.83 in all districts by 30 March 2015**. Reporting improves as a
  response matures, and improves **last at the periphery** — exactly this week's gradient.
* **Meltzer MI, et al.**, MMWR Suppl 2014;63(3):1–14 — bed-occupancy-derived correction factor
  **2.5** (reporting 0.40) for Liberia/Sierra Leone.

**Combination.** Weighted geometric mean, weight **0.65** on strand 1 (outbreak-specific,
data-driven) and **0.35** on strand 2 (external prior), then capped at `p ≤ q`:

```
p_gap = exp(0.65 · ln 0.580 + 0.35 · ln 0.570) ≈ 0.577   (MC median 0.566)
```

→ **p_gap (current case gap) = 0.566 (90 % 0.425–0.715)**, a current-gap case factor of **1.77×**
(1.72× last week).

### 6.1 From the current gap to the *permanent* undercount — backfill credit

The estimand is the undercount that will **never** be recovered. A case sitting in a provincial
database today and reconciled into the national count next week is late-reporting backfill, not a
permanent miss, so a share **β** of the currently-missing stock is credited back:
`p = p_gap + β(1 − p_gap)`, `q = q_gap + β(1 − q_gap)`.

**The batch flow has now been absent for ten consecutive weeks.** Over the six reporting days of
the anchor week every daily cumulative increment equals the day's reported new confirmations
exactly (the §2 table; asserted to the unit in the script). No WHO external situation report was
published inside the cutoff, so report 19's exact deltas remain the last independent
corroboration. The last quantified batch remains the week to 26 July (272 of 839 case additions =
32.4 %, 174 of 470 death additions = 37.0 %).

*Stock–flow calibration.* Averaging the batch flow over eleven weeks (≈272, ≈0, ≈0, ≈2, ≈2, ≈0,
≈0, ≈0, ≈0, ≈0, ≈0 cases) gives ≈ 25 cases/week; with a 2–3-week reconciliation lag the pending
stock is ≈ 50–75, against a missing stock of `8 442/0.577 − 8 442 ≈ 6 200` cases ⇒ a mechanical
β ≈ **0.008–0.012**.

→ **β ~ Beta, mean 0.062 (MC median 0.047; 90 % 0.005–0.170)** (0.066 last week). β is held well
**above** the mechanical value because (i) the flow is demonstrably lumpy — the 22 July
Ituri/North Kivu database integration moved cases 2 536 → 2 905 and deaths 1 033 → 1 269 in a
single day — and (ii) end-of-outbreak retrospective review has recovered cases before in this very
outbreak (45 previously unnotified community deaths at Mongbwalu). It is trimmed for a tenth
independent week of evidence.

β for deaths is again set **equal** to β for cases by judgement rather than read off WHO's
retrospective death additions, because INSP shows part of the death backfill is deaths of
**already-counted cases** attached retrospectively — outcome ascertainment, not recovered
undercount (uncertainty §9.4).

## 7. Results

```
p_DRC = p_gap + β(1 − p_gap)   → MC median 0.594
q_DRC = q_gap + β(1 − q_gap)   → MC median 0.813
```

| Metric | reporting_rate median (50 % interval) | 90 % interval | underreporting_factor median (90 %) |
|---|---|---|---|
| **cases** | **0.594** (0.536–0.652) | 0.453–0.736 | **1.68×** (1.36–2.21) |
| **deaths** | **0.813** (0.764–0.855) | 0.680–0.904 | **1.23×** (1.11–1.47) |

**Implied corrected totals (context only — the CSV reports rates and factors):**
true cases ≈ **14 220** (90 % 11 470–18 630) ⇒ ≈ **5 780 cases never captured**;
true deaths ≈ **5 020** (90 % 4 520–6 000) ⇒ ≈ **940 deaths never captured**.

**Internal coherence check:** the implied corrected CFR is 5 016/14 219 = **35.3 %** (MC median
35.8 %, 90 % 27.8–43.7 %), reproducing the benchmark 0.3235 × 1.10 = 35.6 % by construction of the
identity — while the *observed* confirmed CFR of 48.3 % is fully explained by ~41 % of cases and
~19 % of deaths never being captured.

**β sensitivity (printed by the script):** with β = 0 the factors are **1.77× (cases)** and
**1.25× (deaths)**; with β at its 95th percentile (0.170) they are **1.56×** and **1.20×**.

**Why cases and deaths differ.** Deaths are ascertained **1.37× better than cases** because the
death pathway has a dedicated *physical* capture mechanism — safe-and-dignified burial with a
post-mortem swab — that operates even when the person never sought care. In the anchor week North
Kivu swabbed 139 of 143 alerted bodies on the days it reported a pair, Haut-Uélé 21 of 29 and
Ituri 328 of 488. A *case* is captured only if someone raises an alert, the alert is verified and
validated, an investigation happens, the person is transferred and a sample is collected and
tested — and over the anchor week only **52.5 %** of validated suspects were transferred to a
CT/CTE at all, **9.0 % of alerts were never verified** (57.9 % unverified on 30 September alone),
contact follow-up ran at **79.1 %** and fell to **73.1 %** on the anchor day on a denominator that
moved 8 % in five days, Ituri opened only **55.4 %** of the IPC rings it expected and its
community-engagement pillar reported from **32 %** of its zones, screening at the crossings
produced **one alert nationally on 27 September from ~250 000 screened travellers**, two confirmed
cases remained absconded at Mangobo, a validated live suspect refused transfer at Mankoko 2, and —
most directly — **33.6 % of the week's confirmations were of people confirmed only after they had
died**. Mild and moderate illness is invisible to that funnel; a corpse in a monitored health zone
usually is not. Independently, CDC's MMWR records that only **15–20 % of newly confirmed cases had
been previously identified as contacts**, and Fujiwara & Nishiura show the confirmed-case-only R0
(8.90) is nearly three times the suspected-plus-confirmed one (3.26) purely through ascertainment.

**Narrowing the gap slightly.** The case/death ratio is 1.37× this week against 1.35× last week —
the two metrics moved *together* in the adverse direction rather than diverging, because the
dominant movement (ρ 62.9 → 70.4 %) hurts the death side while the testing-net narrowing hurts the
case side.

## 8. What changed since the 2026-09-29 prior, and why

| Item | 2026-09-29 | 2026-10-06 | Why |
|---|---|---|---|
| Anchor | 2026-09-26, 8 067 / 3 901, CFR 48.4 % | **2026-10-02, 8 442 / 4 080, CFR 48.3 %** | the series' last dated row; **six** reporting days since the previous anchor, so all comparisons are per-day or ratios |
| WHO vintage | ext. sitrep 19, data as of 20 Sep | **unchanged — no report 20 inside the cutoff** | every WHO-measured indicator is a week stale; priced into the widths |
| External corroboration | CDC MMWR 75(35) reproduces 5 458 / 2 606 at 21 Aug | **AP (2 Oct) reproduces 8 300 / 4 018; Outbreak News Today (1 Oct) reproduces 8 376 / 4 042; WHO DON617 reproduces 6 757 at 7 Sep** | three further independent reproductions of the series, all asserted in the script |
| Incidence | 395 cases / 202 deaths over 7 days (56.4 / 28.9 per day) | **375 / 179 over 6 days (62.5 / 29.8 per day)** | **the decline reversed: +10.8 % cases/day, +3.3 % deaths/day** |
| Incremental CFR | 51.1 % (Ituri 54.1 %, NK 46.3 %) | **47.7 % (Ituri 46.0 %, NK 54.5 %)** | the burden provinces swapped severity profiles again; read as composition, not severity |
| Post-mortem-only confirmations | 29.0 → 32.2 % | **33.6 %** | a third of confirmations are of people never detected alive |
| ρ (non-CTE share of deaths) | 0.612 | **0.642**, from an explicit `W_RHO_FLOW = 0.35` blend of the flow (0.704) and the cumulative-consistent value (0.608) | the three-week decline **fully reversed**: flow 61.2 → 62.9 → **70.4 %** |
| `s` (non-CTE death capture) | 0.775 (0.605–0.900) | **0.765 (0.590–0.895)** | Ituri 69.8 → **67.2 %** (burial/alert 72.7 → 69.3 %), Haut-Uélé 100 → **72.4 %**, Bas-Uélé 75 → **66.7 %** with **no safe burial all week**, two-province pooled 81.4 → **74.0 %**; the only improvement (death-weighted 78.9 → 79.6 %) is mechanical |
| Capture–recapture bound | stream B = 0.60 × stream A; best case 70.2 % | **stream B = 1.00 × stream A from 29–32 % of zones; best case 67.1 %, and 41–55 % under modest non-overlap** | materially tighter — the burial pillar's own alert denominator is demonstrably incomplete |
| CFR benchmark | Izudi pooled 32.8 % alone | **blend of Izudi 32.8 % and the NEW ascertainment-adjusted BDBV estimate 31.4 % (EID 32(10), 16 Sep 2026) → 0.3235** | a BDBV-specific CFR among *all* cases, not reported ones, is conceptually the right benchmark and is now available |
| λ (severity uplift) | 1.11 | **1.10** | Ituri incremental CFR 54.1 → 46.0 %, NK out-of-network 32.0 → 28.3 %, transfer 49.5 → 52.5 %, capacity still being built — against an **ERVEBO stock-out that halted vaccination and research in the epicentre on 30 Sep**, NK incremental CFR up to 54.5 %, IPC scores 36.6–42 %, a team strike at Bunia, unpaid-wage protests and **a treatment centre burned by soldiers** |
| Delay-adjusted CFR | 0.4928 | **0.4919** | higher `w0` (= ρ); effective denominator 98.3 % vs 98.1 % |
| Case-funnel prior (strand 2) | 0.580 (0.31–0.81) | **0.570 (0.30–0.80)** | the testing net **narrowed** — pooled positivity 13.8 → **17.2 %**, case-weighted 14.6 → **17.3 %**, NK 9.8 → **15.6 %**, on **10 % fewer samples per day**; verification 96.5 → **91.0 %**; follow-up 80.0 → **79.1 %** (73.1 % at the anchor) — against rings 44.3 → **55.4 %**, transfer 49.5 → **52.5 %**, investigation 96.9 → **99.1 %**, contacts/case 21.2 → **24.6** |
| Backfill credit β | 0.066 (0.006–0.178) | **0.062 (0.005–0.170)** | a **tenth** consecutive absent week, asserted day by day |
| **cases factor** | 1.64 (1.33–2.13) | **1.68 (1.36–2.21)** | current-gap factor 1.72 → **1.77×**: narrower testing net, lower CFR_true benchmark |
| **deaths factor** | 1.21 (1.10–1.43) | **1.23 (1.11–1.47)** | current-gap factor 1.23 → **1.25×**: the whole move is ρ 0.612 → 0.642 |

**How the prior compared with what was observed, and what changed as a result.** The 2026-09-29
run is not scoreable against a realised outcome — no ascertainment survey, serosurvey or
capture–recapture line-list exists for this outbreak — so it can only be checked against the
mechanisms it named. Its record this week:

* **It predicted the backfill channel would stay shut, and it did** — a tenth absent week, with
  every one of six daily increments equal to the day's reported new confirmations. β trimmed
  accordingly. *Held.*
* **It credited the widening testing net and nudged strand 2 up for it. That reversed within one
  week**: pooled positivity went 13.8 → 17.2 % on 10 % fewer samples per day, and North Kivu's
  positivity more than half-again (9.8 → 15.6 %, 28.4 % on the anchor day). The +0.005 of last
  week was given back with interest (0.580 → 0.570). *Did not hold — and the reversal is the
  single largest case-side movement of this run.*
* **It read the stalled community-death share as a signal to trim ρ only marginally. The stall
  became a reversal** (62.9 → 70.4 %), so ρ was raised 0.030 rather than trimmed. The previous
  run's caution about reading a three-week trend as structural is vindicated in direction but was
  still too optimistic in level. *Partly held.*
* **It flagged the epicentre's burial-pillar blackout on 25–26 September as the largest new
  measurement gap.** That gap **closed** — Ituri reported all six days — and what the full series
  shows is worse than the five measured days had suggested: 67.2 % rather than 69.8 %. Holding `s`
  below the observed aggregates was the right call and is kept. *Held, and the resolution went the
  predicted way.*
* It did **not** anticipate the community-engagement pillar's death-alert stream overtaking the
  burial pillar's from a third of Ituri's zones. That is now the tightest constraint on `s` and is
  why its 5th percentile moved 0.605 → 0.590.

Net direction of travel: **both sides got worse this week, for different reasons** — the death
side because the stream migrated back out of treatment centres, the case side because the testing
net narrowed while positivity rose. Incidence stopped falling at the same time, which is
consistent with either more transmission or more detection of the same transmission; the rise in
positivity *alongside* the rise in incidence argues it is not extra detection.

## 9. Main uncertainties

1. **λ remains the single most influential assumption.** If BDBV in this setting truly kills
   ~50–55 % of *all* symptomatic cases (near Kratz's 2012 Isiro 54.8 %), `p/q → 1` and case
   underreporting collapses towards the death figure (~1.23×). If the true CFR is at or below the
   blended 32.4 %, case underreporting rises above 1.9×. This drives the 90 % interval of
   1.36–2.21.
2. **The CFR benchmark is partly circular, and the new evidence makes the left tail heavier.**
   Izudi & Bajunirwe's pooled 32.8 % is computed over historically *reported* cases, themselves
   under-ascertained, so it probably overstates the CFR among all true symptomatic infections. The
   new EID 2026 reconstruction gives 31.4 % pre-intervention but **25.1 % post-intervention**; if
   the DRC 2026 response is closer to a post-intervention state than assumed, CFR_true would be
   ~0.276 (0.251 × 1.10), `p/q` would fall to ~0.56 and the case factor would rise towards 2.2×.
   MacNeil's ~25 % crude across all putative 2007 Uganda cases points the same way. The wide λ
   range (0.85–1.60 ⇒ CFR_true 0.275–0.518) carries this in both directions.
3. **β remains the weakest link and moves the headline directly.** Set β = 0 and the factors are
   **1.77 (cases) and 1.25 (deaths)**; set β at its 95th percentile (0.170) and they are
   **1.56 and 1.20**. It is calibrated from eleven WHO/INSP weeks — one with a large
   reconciliation, ten with none — and an assumed 2–3-week lag the repository does not measure.
4. **β for deaths is a judgement, not a measurement.** WHO's retrospectively reconciled deaths
   cannot be used directly because INSP shows part of that flow is deaths of already-counted cases
   attached retrospectively (outcome ascertainment, not recovered undercount).
5. **ρ moved 3 points on six noisy days.** The daily community share ranged 56.7–79.2 % across the
   week, and the two lowest days (28 Sep, 2 Oct) are the two with the largest intra-CTE counts.
   `W_RHO_FLOW = 0.35` is a judgement: at `W_RHO_FLOW = 0` (pure cumulative-consistent, ρ = 0.608)
   the death factor would be ~1.22×, and at `W_RHO_FLOW = 1` (pure flow, ρ = 0.704) ~1.29×. The
   published 1.23× sits near the lower end of that span deliberately, because ρ must describe the
   whole stock of 4 080 deaths and not just the last six days.
6. **`s` is not directly measured**, and §4.3 shows the observed ratios are conditioned on an alert
   having been raised at all. The Chapman bound now puts true Ituri swab coverage anywhere from
   67.1 % (full nesting — the most favourable case arithmetically available) down to ~41 % under
   modest non-overlap, which is why the 5th percentile of `s` is held at 0.590 despite provincial
   ratios of 67–97 %. **North Kivu published a swab/alert pair on only three of six days**, and its
   97.2 % carries 40.8 % of the death weight; if its three unmeasured days were as poor as Ituri's,
   the death-weighted aggregate would fall from 79.6 % to ~73 % and the death factor would be
   nearer 1.29×.
7. **The failure mode on the burial side is refusal as much as logistics.** Bas-Uélé carried out
   **no safe burial on any day of the week** and reports "strong resistance to swabbing" at two
   Buta health areas; Haut-Uélé lost swabs to refusal at Boma Mangbetu and Isiro; Ituri lists
   resistance at Bambu, Rwampara, Mangala and Fataki and burial teams without transport at five
   zones. Logistical failures are fixable; refusal is not, and it is now spread across the
   periphery rather than concentrated.
8. **Every contact and alert denominator is explicitly unreliable.** The contact base moved
   30 159 → 32 654 in five days; INSP's own comparators fail to reconcile on four of six days and
   on 28–29 September even the *direction* of change is reported inconsistently within a single
   report; the 1 October alert total differs by 39 between two sections of the same report.
9. **One day drives the verification figure.** Alert verification reads 91.0 % for the week only
   because 1 132 of 2 688 alerts went unverified on 30 September; the surrounding days run
   96.9–99.9 %. Whether that day is a genuine collapse or a reporting artefact is not resolvable
   from the repository, and it is the main reason strand 2 was trimmed 0.010 rather than more.
10. **Definition of a "case".** "True cases" means *symptomatic* BDBV disease. If minimally
    symptomatic infections were included, ascertainment would be materially lower: Richardson ET,
    et al., *Minimally symptomatic infection in an Ebola "hotspot": a cross-sectional serosurvey*,
    PLoS Negl Trop Dis 2016;10(11):e0005087 found 14/187 (7.5 %) seropositive among exposed people
    in Sukudu, Sierra Leone, 12 of the 14 denying symptoms, representing 25 % (95 % CI 14–40 %) of
    that village's total caseload. **No BDBV serosurvey exists for the present outbreak**, so this
    is not assessable from the permitted evidence and is deliberately excluded from the estimand.
11. **Geographic heterogeneity is averaged away.** Ascertainment plausibly ranges from moderate in
    Ituri (75.5 % of the caseload; positivity 18.2 %, swab/alert 67.2 %, rings 55.4 %, community
    pillar reporting from 32 % of its zones, a team strike at Bunia); to good but deteriorating in
    North Kivu (swab/alert 97.2 % on three measured days, but positivity 9.8 → 15.6 %, rings
    74.0 %, household decontamination 14–42 % with no kits, and a newly affected health zone); to
    thin in Haut-Uélé (4 of 7 zones reporting IPC, swab/alert down to 72.4 %, no compliant CTE at
    Pawa or Wamba); to essentially unmeasured in Bas-Uélé (no CTE, no ambulance, no safe burial all
    week), Tshopo (two absconded confirmed cases) and Sud Ubangi. The single national number is a
    burden-weighted average dominated by Ituri.
12. **Signals the permitted evidence does not let me assess.** No serosurvey or seroprevalence
    study (mild/asymptomatic fraction); no line lists and therefore no true capture–recapture, only
    the bound of §4.3; **no suspected-case denominator since June 2026** — WHO stopped updating
    suspected cases and Africa CDC revised the cumulative downwards, a withdrawal independently
    described by Fujiwara & Nishiura, and the CSV's `national_cumulative_suspected_cases` column is
    blank from 2026-08-09 (last value 1 282 on 2026-08-08) — so "suspected cases never tested"
    cannot be quantified; no age-specific case ascertainment; and no direct measurement of
    care-seeking behaviour beyond the refusal and absconding incidents INSP happens to record.
    WHO's qualitative list of the barriers behind community deaths (missed diagnosis at peripheral
    facilities, self-medication, traditional healers, refusal of referral, no prior health-care
    contact) is explicitly stated to have **relative contributions that cannot yet be quantified**.
13. **The response is being interrupted, not merely degraded.** Unpaid August and September wages
    with a "No money, no data!" protest, a strike of the IPC teams at Bunia on 2 October, an ERVEBO
    stock-out in the epicentre, and a treatment centre burned by soldiers displacing 19 000 people.
    The parameters price in only the observed effect to date.

## 10. Self-check (reproduced by the model script)

* `reporting_rate ∈ (0,1]`, `underreporting_rate ∈ [0,1)`, `underreporting_factor ≥ 1` on all
  6 rows — **pass** (maximum published reporting rate 0.904, so no row is at 1.0).
* Per metric the three quantities are the same distribution under the monotone transforms, for the
  median **and every bound**: `underreporting_rate[loX] = 1 − reporting_rate[hiX]` and
  `underreporting_factor[hiX] = 1 / reporting_rate[loX]`, checked at all 19 levels to within
  rounding (5e-4 for rates, 5e-3 for the factor) — **pass**. The reporting-rate quantiles are
  rounded to 3 dp *first* and the other two quantities derived from those rounded values, so the
  published rows are coherent at the published precision.
* Ordering `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on every row — **pass**.
* **6 rows**; header exactly
  `forecast_date,anchor_date,country,metric,quantity,lo90,…,median,…,hi90` (24 columns), asserted
  against the literal specification string inside the script; no `horizon` or `days_from_anchor`
  column; `country` = `DRC` on every row; one anchor (`2026-10-02`) on every row — **pass**.
* Cases and deaths differ by 0.219 in reporting rate (0.594 vs 0.813), justified in §7 from the
  different capture mechanisms — cases pass through a seven-stage alert-to-test funnel, deaths have
  a dedicated physical capture route.
* Every current-outbreak figure traces to an in-repo file (§1, §2, §4, §6) and is asserted against
  the cumulative series inside the script, including the three external reproductions of
  2026-09-07, 2026-09-30 and 2026-10-01; every web input is a published method, benchmark or
  external corroboration cited with its URL (§1.2, §3.1, §4.3, §5, §6).
