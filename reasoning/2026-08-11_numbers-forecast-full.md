# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date 2026-08-11** (Tuesday, from the run context)
**Output** `forecasts/numbers/2026-08-11_full.csv` — 32 rows (16 per country)
**Script** `scripts/forecast_numbers_2026-08-11.py` (seed 20260811, 400 000 Monte-Carlo draws;
prints the whole derivation and runs the self-check at the end)
**Prior runs** `forecasts/numbers/2026-07-28_full.csv`, `forecasts/numbers/2026-08-04_full.csv` and their
reasoning files — used as priors and scored against outturn in §7, **not** copied.

Basis: **reported laboratory-CONFIRMED** cumulative cases and confirmed deaths. Suspected/probable cases
are excluded throughout (INSP reports them separately, the `national_cumulative_suspected_cases` column
oscillates between 227 and 374 with no cumulative structure, and
`national_cumulative_suspected_deaths` stops on 2026-07-11, so neither is usable as a level).

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Content used | Latest usable date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | daily national cumulative confirmed cases / confirmed deaths / recoveries | **2026-08-07** (4 209 / 1 916 / 828) — see §1.3 for the date repair |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every column: the GitHub-processed per-indicator CSVs of `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`) plus the INSP-post fallbacks; INSP SitRep **N°085** `https://insp.cd/sitrep-n085-mvebdb-07-08-2026/` (PDF `SITREP_MVEBDB_085_070826_TK-2.pdf`), **N°084** `https://insp.cd/sitrep-n084-mvebdb-06-08-2026/`, **N°083** `https://insp.cd/sitrep-n083-mve-b_05-08-2026/` | 2026-08-08 (publication) |
| `data/spread-summaries/spread_summary.json` | INSP SitReps N°078–N°085, Africa CDC executive briefs No. 74–No. 82, WHO weekly external situation reports 11 and 12; national and provincial cumulative counts, daily new confirmations, affected health zones | report dates to **2026-08-08** |
| `data/context-summaries/context_summary.json` | surveillance quality, health-worker infections, harmonisation notes, epidemic-curve caveats | to 2026-08-08 |
| `data/npi-summaries/npi_summary.json` | contact follow-up, alert management, burials, laboratory throughput, security escorts | to 2026-08-08 |
| `data/pharma-summaries/pharma_summary.json` | treatment-centre capacity and occupancy, trial enrolment, vaccine status | to 2026-08-08 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28 (20 cumulative; last new case 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths 2, recoveries 18, current admissions 0, active contacts 0, 821/831 contacts having completed 21-day follow-up, 2 482 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 10 days ago" | 2026-07-28 |

### 1.2 Method and parameters taken from the literature (web) — cited, verified this run

| Item | Value | Source (checked 2026-08-11) |
|---|---|---|
| Serial interval (used as generation interval) | **15.4 d (95 % CI 13.2–17.5)**, sd 9.3 d | Nash RK et al., *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis 2024;24(12):e762–e773 — https://pubmed.ncbi.nlm.nih.gov/39127058/ , https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(24)00374-8/abstract |
| Incubation period | 8.5 d (7.7–9.2) | ibid. |
| Symptom-onset-to-death | **9.3 d (8.5–10.1)** — short, so most confirmed deaths land in the same reporting window as the confirmation | ibid. |
| Symptom-onset-to-recovery | 13.0 d (10.4–15.7) | ibid. |
| Model structure: SEIR with a **daily Gaussian random walk on log transmission**, **negative-binomial** observation; calibration "reliable for a maximum of one or two weeks ahead", deteriorating rapidly beyond — mandate for horizon-widening intervals | model structure + widening schedule | Funk S, Camacho A, Kucharski AJ, Lowe R, Eggo RM, Edmunds WJ, *Assessing the performance of real-time epidemic forecasts: Ebola in Western Area, Sierra Leone 2014-15*, PLOS Comput Biol 2019;15(2):e1006785 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785 |
| R from a growth rate with a gamma generation interval: `R = (1 + rσ²/µ)^(µ²/σ²)` | R_eff diagnostic only (§3.3) | Wallinga J, Lipsitch M, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 2007;274(1609):599–604 — https://pubmed.ncbi.nlm.nih.gov/17476782/ |
| Historical BDBV CFR **sanity band 40–55 %**: Uganda 2007–08 Bundibugyo District **40 %** (17 deaths among 43 acute-phase laboratory-confirmed cases, 56 cases confirmed in total); DRC Isiro 2012 **54.8 %** (36 confirmed + 21 probable + 5 suspect = 62 cases, 34 deaths) | sanity band on CFR only — **not** used to set this outbreak's CFR, which is estimated from its own data | MacNeil A et al., *Proportion of Deaths and Clinical Features in Bundibugyo Ebola Virus Infection, Uganda*, Emerg Infect Dis — https://pmc.ncbi.nlm.nih.gov/articles/PMC3294552/ ; Kratz T et al., *Ebola Virus Disease Outbreak in Isiro, DRC, 2012* — https://pmc.ncbi.nlm.nih.gov/articles/PMC4479598/ |

**Correction to the two prior runs.** They quoted "Uganda 2007–08 ≈ 25 % CFR" from a CDC FAQ page.
The primary literature checked this run gives **40 %** for the acute-phase laboratory-confirmed subset
(MacNeil et al.) and **54.8 %** for Isiro 2012 (Kratz et al.). This outbreak's cumulative confirmed CFR of
**45.5 %** therefore sits *inside* the historical BDBV band rather than above it, which materially
strengthens the CFR guard rail used in §3.4.

No current-outbreak figure was taken from the web. Where web and repository could have disagreed, the
repository (INSP / WHO / Africa CDC as captured in the summaries) governs.

### 1.3 Two data repairs, both documented in the script and both forced by the repository itself

**(a) The 2026-08-06 row is a mis-parse — dropped.** `DRC_numerical_data_daily.csv` carries
`DRC,2026-08-06,5,53,3,4,,2,` — i.e. cumulative confirmed cases 5 and deaths 53, on a day when the
cumulative was above 4 000. `insp_gap_fallbacks` in the metadata shows the row was scraped from INSP
N°084's grid. INSP N°084 for reporting day 6 August gives **4 120 / 1 887**; the "5" and "53" are the
report's *five provinces* and *53 affected health zones*. The row is dropped, not used.

**(b) The last row is labelled 2026-08-08 but the counts are the 2026-08-07 reporting day.**
The CSV's final row is `2026-08-08, 4209, 1916, 828`. Three independent in-repo facts date those counts
to **7 August**:

1. INSP SitRep **N°085**, whose post URL is `sitrep-n085-mvebdb-07-08-2026` and whose PDF is
   `SITREP_MVEBDB_085_070826_TK-2.pdf`, is recorded in `spread_summary.json` as "for the reporting day of
   7 August 2026 … 4 209 cumulative confirmed cases and 1 916 confirmed deaths … 89 new confirmed cases".
2. `pharma_summary.json` says verbatim, four separate times, "**INSP reported for 7 August 2026 (reported
   8 August 2026)**" — the CSV label is the publication date, not the reporting day.
3. Arithmetic. INSP's own daily new confirmations for 3–7 August, 72 + 99 + 80 + 67 + 89 = **407**, equal
   4 209 − 3 802 exactly; the daily new confirmed deaths 44 + 50 + 49 + 37 + 29 = **209** equal
   1 916 − 1 707 exactly. There is no day left over for 8 August.

Africa CDC executive brief **No. 82** independently gives the same 4 209 / 1 916 / 828 for "the reporting
date of 7 August 2026". The row is therefore re-dated to **2026-08-07** in memory (the repository file is
not modified). The residual risk is a one-day mis-attribution, which would shorten the +1 window from
9 days to 8 and lower the +1 median by ~11 %; it is absorbed in the step-1 interval width (§3.5).

---

## 2. Frame

**Affected countries.** **DRC only has ongoing transmission.** Last confirmed case 7 August 2026; 53 of
140 health zones and 246 of 3 104 health areas affected across five provinces; two health zones newly
affected on 5 August. **Uganda's outbreak was declared over by its Ministry of Health on 2026-07-28**;
WHO's weekly external situation report 12 (data as of 2026-08-02) records the full 42 days elapsed since
the last confirmed case of 2026-06-21, the last patient discharged 2026-07-16, all 831 contacts having
completed 21-day follow-up, none under active monitoring. Under a strict reading of "active/ongoing
transmission" Uganda drops out. I nevertheless keep Uganda's 16 rows, **re-framed as a
re-introduction/importation forecast**, because (a) the task names it, (b) it preserves comparability with
the 2026-07-28 and 2026-08-04 runs and downstream consumers, and (c) WHO explicitly keeps Uganda "at high
risk of reintroduction", with Africa CDC naming Mahagi, Aru and Ariwara as the border-adjacent DRC zones
sustaining the risk (Aru reported a confirmed case on 5 August). **Uganda's rows must be read as
"probability that Uganda reports newly confirmed BDBV cases at all", not as an ongoing epidemic curve.**
Excluded: the medevacuated aid worker (to Europe, 12 July) — imported, recovered, no local transmission.

**Reporting week-ending = Sunday — verified, not assumed.** WHO's weekly external situation reports carry
data "as of" 19 Jul, 26 Jul (report 11) and 2 Aug 2026 (report 12) — all Sundays. The four horizon dates
below are the next four Sundays on or after `forecast_date` 2026-08-11 (a Tuesday); the script asserts
`weekday() == 6` on each.

**Anchors and horizons**

| Country | anchor_date | anchor cases | anchor deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| DRC | **2026-08-07** | **4 209** | **1 916** | 2026-08-16 (9 d) | 2026-08-23 (16 d) | 2026-08-30 (23 d) | 2026-09-06 (30 d) |
| Uganda | **2026-08-07** | **20** | **2** | 2026-08-16 (9 d) | 2026-08-23 (16 d) | 2026-08-30 (23 d) | 2026-09-06 (30 d) |

`+0` is the anchor date, so cumulative = anchor + running sum of the weekly-new medians, exactly.
**Note the +1 window is 9 days, +2…+4 are 7 days each** — the +1 `new` row is therefore not directly
comparable with a weekly figure (725 over 9 days = 80.6/day = 564 per 7 days).

**Uganda's anchor date.** The Uganda MoH dashboard file has not refreshed since 2026-07-28 (its metadata
says "Updated 10 days ago"). Its value 20 / 2 is corroborated *unchanged* on 2026-08-07 by Africa CDC
brief No. 82 and on 2026-08-02 by WHO report 12 (which splits Uganda into 20 confirmed + 1 probable case,
2 confirmed + 1 probable death). Because the level is verified current to 7 August, the anchor is dated
2026-08-07 — this correctly credits the ten additional case-free days rather than discarding them.

**Source agreement at the anchor.** No reconciliation was needed. INSP N°081–N°085 and Africa CDC briefs
No. 78–No. 82 agree day by day: 3 874/1 751 (3 Aug), 3 973/1 801 (4 Aug), 4 053/1 850 (5 Aug; Africa CDC
prints 1 851, a one-unit aggregator discrepancy not used anywhere), 4 120/1 887 (6 Aug), 4 209/1 916
(7 Aug). WHO report 12 gives 3 802/1 707 as of 2 August, identical to INSP. The provincial table sums
exactly to the anchor: Ituri 3 636 + North Kivu 470 + Haut-Uélé 91 + Tshopo 9 + South Kivu 3 = **4 209**;
deaths 1 551 + 315 + 44 + 5 + 1 = **1 916** (asserted in the script).

---

## 3. DRC — reading the dynamics

### 3.1 Weekly reported-new series, with the WHO backlog adjustment carried forward

Weekly (Sunday week-ending) reported new confirmed cases and deaths, from the daily cumulative series
(missing sitrep days linearly interpolated; only 2026-06-28 falls inside the fitting window):

```
week ending    cases  deaths   adj.cases  adj.deaths  ratio    psi
2026-05-31       216      38        216          38      -     0.176
2026-06-07       229      53        229          53    1.060   0.231
2026-06-14       258      91        258          91    1.127   0.353
2026-06-21       240      75        240          75    0.930   0.312
2026-06-28       256     112        256         112    1.065   0.440
2026-07-05       320     142        320         142    1.254   0.441
2026-07-12       339     198        339         198    1.058   0.584
2026-07-19       460     248        460         248    1.357   0.539
2026-07-26       839     470        567         296    1.233   0.522
2026-08-02       540     270        540         270    0.952   0.500
partial 03-07 Aug (5 d)          407         209            0.514   (81.4 and 41.8 /day)
adj = WHO report 11's 272 retrospective cases / 174 retrospective deaths removed
      from the week ending 2026-07-26 only
```

**The 22 July harmonisation is now definitively a one-off, not a level shift.** WHO's weekly report 12
(data as of 2026-08-02, in `spread_summary.json`) records "an additional 540 confirmed cases and 270
confirmed deaths" since report 11 — *exactly* the INSP daily flow for that week, with **no retrospective
component flagged**. Two clean weeks (540, then 407 in 5 days) after the adjusted 567 confirm the
adjustment. This was the load-bearing correction of the 2026-08-04 run and it holds.

### 3.2 Where the curve is now — five reconciled reads of the level

| # | Construction | cases/day | cases/week |
|---|---|---|---|
| (a) | last 7 reported days, 1–7 Aug | 76.4 | 535 |
| (b) | last 5 reported days, 3–7 Aug | 81.4 | 570 |
| (c) | last 11 days, 28 Jul–7 Aug | 77.2 | 540 |
| (d) | last full Sunday week, w/e 2026-08-02 | 77.1 | 540 |
| (e) | bottom-up provincial recomposition (below) | 81.4 | 570 |

Provincial recomposition, 2 Aug → 7 Aug (5 days; both endpoints from INSP, N°080 and N°085, and both
sum exactly to the national totals — asserted in the script):

```
province      02 Aug -> 07 Aug   +5d    /day   prior week /day   direction
Ituri           3 317    3 636   +319   63.8       59.6          accelerating slightly
North Kivu        414      470    +56   11.2       14.4          decelerating
Haut-Uele          61       91    +30    6.0        3.1          nearly doubled
Tshopo              7        9     +2    0.4        0.0          two new cases, one new zone
South Kivu          3        3      0    0.0        0.0          closed, 70+ days silent
total                            +407   81.4       77.1
```

**Central level adopted: λ₀ = 79.5 confirmed cases/day (556/week)** — between reads (a)/(d) and (b)/(e).

### 3.3 Growth: a three-week plateau, not a decline — the trend sign flips back from the prior run

Backlog-adjusted weekly levels: 460 (w/e 07-19) → 567 (07-26) → 540 (08-02) → 570-equivalent (3–7 Aug
run-rate). Ratios: 1.233, 0.952, **1.055**.

R_eff diagnostic (Wallinga–Lipsitch, gamma GI mean 15.4 d / sd 9.3 d from Nash et al.):

| weekly ratio | basis | R_eff |
|---|---|---|
| 1.233 | w/e 07-26 (adjusted) | 1.53 |
| 0.952 | w/e 08-02 | 0.90 |
| **1.055** | current 5-day flow vs w/e 08-02 | **1.12** |
| 1.074 | 3-week geometric average (460 → 570) | 1.17 |
| **0.990** | **central path used below** | **0.98** |

Three consecutive weeks at 567 / 540 / ~570 is roughly **two generation intervals of flat incidence**.
That is a genuine plateau at R ≈ 1, and it is *not* the decline the 2026-08-04 run projected: the single
0.952 week that motivated that run's 0.960/week path has been followed by a 1.055 week.

**Central path used: a plateau with a 1 %/week downward tilt (weekly ratio 0.990, R_eff ≈ 0.98).**
Integrating λ₀ = 79.5/day over the four windows (9, 7, 7, 7 days) gives central increments
**710, 546, 541, 535** and a central cumulative path 4 919 → 5 466 → 6 006 → 6 542.
**No turning point is imposed.** The tilt is 1 %/week, well inside week-to-week noise
(sd of weekly log-ratios over the fitting window = 0.126); a real turn is carried as a 15 %-probability
regime in the lower tail (§3.5), and renewed growth as a 10 %-probability regime in the upper tail.

*Supporting the mild downward tilt*
- **Contact follow-up improved sharply in the last three days of the window**: 80.1 % (1 Aug) → 79.2 →
  78.4 → 75.3 (4 Aug) → 77.7 → **83.7 % (6 Aug)** → **83.4 % (7 Aug, 14 923 of 17 896)** — still below the
  95 % operational target, but the best of the outbreak.
- **Alert investigation is high and volumes are large**: 1 141 alerts on 6 Aug with 1 070 verified within
  24 h (93.8 %); 1 318 alerts recorded and verified across four provinces on 7 Aug.
- **Recoveries accelerating**: 727 (2 Aug) → **828 (7 Aug)**, +101 in five days (20.2/day), against
  +81.4/day new confirmations.
- **Treatment capacity is no longer the binding constraint in Ituri**: 595 patients in 860 CT/CTE beds
  (69.2 %) on 7 Aug.
- **North Kivu is decelerating** — 14.4 → 11.2 cases/day — and its share of national confirmations fell
  from 18.7 % to 13.8 %.
- Local burn-out is real where it has occurred: South Kivu closed (>70 days silent); WHO names nine health
  zones with no confirmed case for more than three weeks (Gety, Kambala, Lubunga, Mangobo, Mabalako,
  Makiso-Kisangani, Miti-Murhesa, Rungu, Vuhovi).

*Against any decline — held in the upper tail, not in the median*
- **WHO's own assessment on 2 August**: the outbreak "continues to expand rapidly, with sustained
  transmission, persistently high mortality and ongoing geographic spread … it remains in an **expansion
  phase** despite an increasingly robust response", now the largest BDBV outbreak ever recorded and the
  second largest Ebola disease outbreak in history. 42 of 51 zones showed active transmission.
- **Renewed geographic diffusion on 5 August**: two new health zones in two different provinces in 24 h —
  **Gombari** (Haut-Uélé) and **Bafwasende** (Tshopo) — both on the **Niania axis**, which INSP describes
  as diffusion "after several days of stability". Bafwasende sits on the Kisangani–Beni corridor;
  Kisangani (≈1.6 m) remains one importation from an urban focus.
- **Haut-Uélé nearly doubled** its daily confirmations (3.1 → 6.0/day) and **has no standard treatment
  centre in any of its six affected health zones**.
- **Ascertainment is still incomplete and testing is expanding**: apparent positivity on 5 Aug was
  **23.6 % in Ituri** (70/297) and 8.2 % in North Kivu (11/134); proximity laboratories are being
  installed at Rwampara, Fataki, Bambu-mine, Boga and Mambasa. Scale-up *raises* reported counts.
- **Burials and community resistance**: on 7 Aug six safe and dignified burials were not carried out in
  Ituri (Aru, Mangala, Mandima), one failed at Kitatumba CTE in Butembo, and a family removed a body at
  Isiro; only 56 of 74 death alerts (76 %) received a safe burial in Ituri and household decontamination
  covered 20 of 66 case households. Ituri burial reporting completeness was 10 of 29 health zones (34 %).
- **Insecurity persists**: seven security escorts for burial/communication/IPC teams in North Kivu on
  6 Aug and six at Butembo and Oicha on 7 Aug; Africa CDC states security incidents at control points and
  resistance to burials continue to restrict safe access.
- **Nosocomial transmission continues**: 141 frontline personnel confirmed in Ituri with 43 deaths
  (30.5 %), 14 cases and 3 deaths in North Kivu, plus three health agents in Haut-Uélé.
- **Reporting is still incomplete on the downside**: Tshopo transmitted no IPC, burial or laboratory data
  on 7 Aug; Haut-Uélé's points of entry were in stockout of inputs, PPE and water.
- **No BDBV vaccine exists to deploy.** WHO (as of 2 Aug): Phase I evaluation of candidate Bundibugyo
  vaccines is under way **in the United Kingdom and Canada**, with African studies only "expected to
  begin". Therapeutics are confined to trials — PARTNERS **60 participants** and EBO-PEP **41** as of
  5 August, against a caseload above 4 200. The single intervention that bent the Zaire-ebolavirus curves
  in 2018–20 is unavailable; control rests entirely on surveillance, isolation and safe burial.

### 3.4 Deaths: data-estimated incident CFR, deaths lagging cases only slightly

Incident ratio ψ = new confirmed deaths / new confirmed cases in the same reporting window
(backlog-adjusted): 0.440, 0.441, 0.584, 0.539, 0.522, 0.500, **0.514** (3–7 Aug). Last six values mean
**0.517**; sd of log over the fitting window 0.11.

Why deaths land largely in the *same* window as the case: onset-to-death is only **9.3 d** (Nash et al.),
and a large majority of confirmed deaths are **community deaths confirmed by post-mortem swab** — 66.7 %
(3 Aug, 30/44), **71.2 %** (4 Aug, 37/52), 67.3 % (5 Aug, 33/49), **72.4 %** (7 Aug, 21/29). For those,
confirmation and death are the same event. I therefore apply ψ to
`0.60 × case-rate(current window) + 0.40 × case-rate(previous window)`, with the previous-window rate set
to the observed **76.2 cases/day** over 29 Jul – 7 Aug.

**ψ = 0.510 central**, sampled LogNormal(ln 0.510, 0.095), then random-walked with sd 0.055/week and a
+0.3 %/week drift. The drift is deliberately near zero because two forces now almost exactly offset:

- *down*: North Kivu, the highest-CFR province (**67.0 %**), is **losing** share of new confirmations
  (18.7 % → 13.8 %) as it decelerates; treatment capacity in Ituri is no longer saturated overall
  (69.2 % occupancy); recoveries are running at 20/day; and Ituri — 78.4 % of new confirmations — carries
  the lowest CFR of the actively transmitting provinces at **42.7 %** (South Kivu's 33.3 % is a closed
  three-case episode).
- *up*: Haut-Uélé is **gaining** share (4.1 % → 7.4 %) at a 48.4 % CFR with **no standard CTE** in any
  affected zone; the community-death share of confirmed deaths is rising (66.7 % → 72.4 %); INSP's
  standing footnote is that deaths among confirmed cases are under-counted because confirmation is late.

Anchor cumulative CFR **1 916 / 4 209 = 45.5 %**, continuing 44.1 % (26 Jul) → 44.9 % (2 Aug).
Resolved-outcome CFR is **1 916 / (1 916 + 828) = 69.8 %**, so the cumulative reported CFR still has room
to climb; 1 465 confirmed cases have no recorded outcome.

Implied cumulative CFR on the median path: **46.3 % → 46.9 % → 47.5 % → 48.0 %**. That is a smooth
continuation of the observed 44.1 → 44.9 → 45.5 trajectory; it sits inside this outbreak's own realised
values (weekly ψ 0.44–0.58; provincial 33.3 %–67.0 %) and inside the historical BDBV band of
**40 %–54.8 %** verified in §1.2. A hard guard rail clips every simulated path to a cumulative CFR in
**[0.41, 0.56]** and forbids cumulative deaths from decreasing.

### 3.5 Simulation mechanics and uncertainty budget

`λ_t = CENTRAL[t] · exp(u_t)`, `u_1 = 0.140·z`, `u_t = u_{t−1} + 0.160·z` (a log-level random walk on the
transmission term, per Funk et al.); reported cases `N_t ~ NegBin(mean λ_t, size 100)`; deaths
`~ NegBin(ψ_t·(0.6·rate_t + 0.4·rate_{t−1})·span_t, size 80)`.

| Component | Setting | Rationale |
|---|---|---|
| step-1 log-level uncertainty | sd 0.140 | empirical sd of weekly log-ratios = 0.126, inflated for the 9-day window and the ±1-day anchor-date risk of §1.3(b) |
| per-step random-walk innovation | sd 0.160 | intervals must widen; calibration is reliable "a maximum of one or two weeks ahead" (Funk et al.); the ratio has swung 0.95→1.36 within four weeks. Also keeps the *absolute* weekly-new band widening despite the 9-day first window |
| observation noise | NegBin size 100 (cases) / 80 (deaths) | ≈10 % CV at a mean of 550 |
| further harmonisation dumps | p = 0.12/week (scaled by window length), LogNormal(median 120, σ_log 0.65) cases, backlog CFR 0.55 | lower than the prior run's 0.15/140 because WHO report 12 flagged **no** retrospective component; but Haut-Uélé's cumulative moved 74 → 87 in a single day (6 Aug) and Tshopo transmitted nothing on 7 Aug, so consolidation risk is not zero |
| minority "control takes hold" regime | p = 0.15, extra −0.10/week log-growth from +2 | keeps a genuine turning point inside the 90 % band without moving the median; contact follow-up jumped to 83 % in the last two days |
| minority "renewed expansion" regime | p = 0.10, extra +0.07/week log-growth from +2 | WHO's own 2 August assessment is "expansion phase"; two new health zones on the Niania axis; Kisangani risk |
| incident CFR | LogNormal(ln 0.510, 0.095) + 0.055/week walk, +0.3 %/week drift | observed ψ 0.500–0.539 over the last four windows |
| CFR guard rail | cumulative CFR clipped to [0.41, 0.56] | historical BDBV band 40–54.8 % plus this outbreak's realised 44–46 % |

The dump mixture lifts the *predictive median* of the weekly-new path slightly above the central path
(725 vs 710 at +1, 536 vs 535 at +4) — intentional and correct: a further consolidation is a real
possibility the median should price in.

---

## 4. Uganda — re-introduction forecast

**Anchor 2026-08-07: 20 confirmed cases, 2 confirmed deaths** (plus 1 probable case and 1 probable death
in WHO's split, not forecast here), 18 recoveries, 0 admissions, **0 active contacts under follow-up**,
821 of 831 listed contacts recorded as having completed 21-day follow-up on the MoH dashboard (WHO and
Africa CDC state all 831 completed), 2 482 persons tested (cumulative positivity 0.81 %), 5 465 travellers
screened. Last confirmed case **2026-06-21**; last patient discharged 2026-07-16; **outbreak declared over
by the MoH on 2026-07-28**, with the full 42-day countdown elapsed by WHO report 12. Every case-series row
from 2026-06-22 to 2026-07-28 shows `new_confirmed_cases = 0`, and Africa CDC briefs No. 74–No. 82 carry
20 / 2 unchanged through 7 August — **47 consecutive case-free days at the anchor.**

There is no ongoing transmission to project. The forecast is a hazard model for *newly reported* confirmed
cases arising from re-importation:

- **Weekly hazard of ≥1 newly confirmed case: median 0.08**, drawn LogNormal(ln 0.08, 0.50) per simulation
  and held across the four weeks (parameter, not observation, uncertainty), then converted to each
  window's length. Calibration: **0 importation-derived confirmations in the 7 weeks 22 Jun – 7 Aug**,
  against roughly 5–8 distinct importation events in the 6 weeks before. A rule-of-three upper bound on
  0/7 weeks is ≈0.43/week; the realised recent rate is 0. The hazard is held at 0.08 rather than lowered
  for the two extra case-free weeks because the source pressure has *risen*: DRC's caseload is up 11 %
  since the last run, Ituri's border zone **Aru** confirmed a case on 5 August, and Mahagi/Ariwara remain
  affected. E[hazard] = 0.091/week, 95th percentile 0.182/week.
- **Cluster size given an introduction:** 1 (50 %), 2 (20 %), 3 (13 %), 4 (7 %), 5 (4 %), 6 (3 %), 8 (2 %),
  12 (1 %) — matched to Uganda's own realised experience (20 cases from ~6 introductions, largest secondary
  cluster ~6, all extinguished within one generation), with 60 % of a cluster confirmed in the
  introduction window and 40 % in the next (generation interval 15.4 d).
- **Deaths:** Binomial(cases, 0.10), Uganda's own realised CFR (2/20).

Result: median 0 new cases and 0 new deaths at every horizon, cumulative stuck at 20 / 2; the 90 % upper
bound on cumulative cases widens 21 → 22 → 23 → **24**. Cumulative probability of Uganda reporting any
newly confirmed case within the four weeks ≈ **32 %**.

Two deliberate reporting choices, stated because they are not raw Monte-Carlo quantiles:
- **hi90 for weekly-new cases is 1 at every horizon.** With P(0 in a window) ≈ 0.90 the true 95th
  percentile *is* 1, but integer granularity means this band cannot widen with the horizon even though the
  underlying uncertainty does. The cumulative band is where the widening is visible.
- **hi90 for deaths is floored at 1 (new) and 3 (cumulative).** The unfloored 95th percentile is 0 / 2,
  because a death requires both an importation and a fatal outcome (≈1.2 %/week). Reporting 0 would read
  as "impossible", which it is not: one imported severe case would produce one death. The floor is an
  explicit statement of upside, not a calibrated quantile.

---

## 5. Results

### DRC — anchor 2026-08-07: 4 209 confirmed cases, 1 916 confirmed deaths

| horizon | date | days | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) | implied CFR |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-16 | 9 | **725** (534–998) | **4 934** (4 743–5 207) | **368** (261–550) | **2 284** (2 177–2 466) | 46.3 % |
| +2 | 2026-08-23 | 7 | **553** (366–843) | **5 487** (5 167–5 955) | **292** (186–475) | **2 576** (2 390–2 888) | 46.9 % |
| +3 | 2026-08-30 | 7 | **544** (327–900) | **6 031** (5 552–6 756) | **288** (167–505) | **2 864** (2 591–3 324) | 47.5 % |
| +4 | 2026-09-06 | 7 | **536** (293–956) | **6 567** (5 903–7 615) | **285** (151–535) | **3 149** (2 777–3 784) | 48.0 % |

The +1 `new` row covers **9 days** (80.6 cases/day, i.e. 564 per 7 days) — do not read it as a weekly rate.

### Uganda — anchor 2026-08-07: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| horizon | date | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) |
|---|---|---|---|---|---|
| +1 | 2026-08-16 | **0** (0–1) | **20** (20–21) | **0** (0–1) | **2** (2–3) |
| +2 | 2026-08-23 | **0** (0–1) | **20** (20–22) | **0** (0–1) | **2** (2–3) |
| +3 | 2026-08-30 | **0** (0–1) | **20** (20–23) | **0** (0–1) | **2** (2–3) |
| +4 | 2026-09-06 | **0** (0–1) | **20** (20–24) | **0** (0–1) | **2** (2–3) |

---

## 6. Key assumptions, and where the data were too thin

1. **The anchor is 2026-08-07, not the CSV's 2026-08-08 label.** Load-bearing for the +1 window length
   (9 vs 8 days) and hence for ~11 % of the +1 increment. Justified by three independent in-repo facts
   (§1.3b), including an exact arithmetic identity. Residual risk absorbed in the step-1 interval width.
2. **A three-week plateau is a plateau, not a decline.** The median tilts down only 1 %/week; a real turn
   is a 15 %-probability regime in the lower tail (≈300 cases/week by 6 September at the 5th percentile),
   and renewed growth to ~960 cases/week sits at the 95th percentile. This reverses the 2026-08-04 run's
   4 %/week decline, which one week of 0.952 had motivated and one week of 1.055 has now contradicted.
3. **The 22 July harmonisation was a one-off.** Now supported by three post-harmonisation windows
   (567, 540, 407-in-5-days) *and* by WHO report 12 recording 540/270 with no retrospective component.
4. **Deaths are modelled off cases, not independently.** If case *ascertainment* improves faster than case
   *incidence* falls — plausible at 23.6 % positivity in Ituri with five new proximity laboratories being
   installed — reported cases rise while reported deaths do not, and the implied CFR would fall below my
   band's centre. The [0.41, 0.56] guard rail keeps this from producing incoherent paths but cannot rule
   the scenario out.
5. **Confirmed-only basis understates the true burden.** Suspected cases run at 227–374 per report with no
   cumulative structure and `national_cumulative_suspected_deaths` stops at 2026-07-11 (91), so probable
   deaths cannot be tracked at all. Nothing here is a forecast of true infections.
6. **Data too thin for a defensible separate forecast — carried only inside the DRC national total:**
   - **Tshopo** (9 cases, 5 deaths, one new zone Bafwasende on 5 Aug, no IPC/burial/laboratory data
     transmitted on 7 Aug) — a provincial forecast would be noise. Its urban risk (Kisangani, ≈1.6 m, on
     the same Niania/Bafwasende axis) is real but unquantifiable from this data.
   - **Haut-Uélé** (91 cases, 44 deaths, cumulative moving 61 → 63 → 67 → 74 → 87 → 91 with a 13-case
     single-day jump, no standard CTE anywhere, points of entry in stockout) — its numbers are a reporting
     artifact as much as an epidemiological signal.
   - **South Kivu** (3 cases, closed; INSP's own day-count for the silent interval is internally
     inconsistent, 56 vs 57 days against an explicit last case of 29 May).
   - **Under-ascertainment multipliers** are deliberately *not* applied. This is a forecast of reported
     counts; a separate repository product covers under-reporting.
7. **Uganda's hazard is weakly identified** (0 events in the recent 7 weeks). The lognormal on the hazard
   is an honest statement of that; the resulting bands are modest but non-degenerate.
8. **Missing sitrep days** (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29, 08-05, 08-06) were
   handled by linear interpolation of the cumulative for the weekly aggregation; only 2026-06-28 falls
   inside the fitting window used for the growth read, and the 08-05/08-06 values are recovered exactly
   from the narrative (4 053 / 1 850 and 4 120 / 1 887) so nothing is lost at the anchor.
9. **Data-quality note, again not used:** the column `national_suspected_cases_under_investigation`
   carries 13 988 (1 Aug), 14 300 (3 Aug), 13 393 (4 Aug), 14 673 (5 Aug) — exactly the *contacts seen*
   figures in `npi_summary.json` for those days. The column is mislabelled and is not a suspected-case
   count.
10. **Africa CDC's 1 851 confirmed deaths for 5 August** (against INSP's 1 850) is the only source
    disagreement found. INSP, the national institute, governs; the value is not used in any anchor.

---

## 7. What changed since the 2026-08-04 run, and how the priors are tracking

**Scoring the 2026-08-04 run's +1 (horizon 2026-08-09).** Outturn is available for 5 of that window's
7 days (3–7 August), so the comparison is made on the realised run-rate and on the pro-rated interval:

| series | prior median | prior 50 % | prior 90 % | realised (5 of 7 d) | verdict |
|---|---|---|---|---|---|
| DRC cases new, w/e 08-09 | 534 | 467–615 | 386–776 | 407 obs. = **570/week** | inside 50 %, above the median |
| DRC deaths new, w/e 08-09 | 276 | 238–322 | 193–417 | 209 obs. = **293/week** | inside 50 %, above the median |
| DRC cases cumulative 08-09 | 4 336 | 4 269–4 417 | 4 188–4 578 | 4 209 at 08-07, ≈4 370 implied | inside 50 % |
| DRC deaths cumulative 08-09 | 1 983 | 1 945–2 029 | 1 900–2 124 | 1 916 at 08-07, ≈2 000 implied | inside 50 % |
| Uganda (all 4) | 0 / 20 / 0 / 2 | — | — | 0 / 20 / 0 / 2 | inside 50 % |

The 2026-08-04 run was **well calibrated at +1** — all four DRC series are landing inside the 50 %
interval, slightly above the median, after the 2026-07-28 run had been biased ~25–30 % high. (The
2026-07-28 run's +2 for 2026-08-09, median 4 729, is running well below its 25th percentile of 4 538 —
still inside its 90 % band. The correction made on 4 August was the right one.)

**Three substantive updates this run:**

1. **The trend tilt is nearly neutralised: 0.960 → 0.990 per week (R_eff 0.91 → 0.98).** The 4 %/week
   decline was inferred from a single 0.952 week; the following window printed **1.055**, Ituri
   re-accelerated (59.6 → 63.8 cases/day), Haut-Uélé nearly doubled, and WHO's 2 August assessment is that
   the outbreak "continues to expand rapidly … remains in an expansion phase". The level also moves up:
   λ₀ = 79.5 cases/day against the prior run's implied ~74/day at the same point. Net effect on the
   overlapping horizon 2026-08-30: **6 031** cumulative cases against the prior run's 5 784 (inside the
   prior 90 % band of 5 227–6 662, above its median).
2. **The anchor date is repaired** (§1.3b), the 2026-08-06 mis-parse is dropped (§1.3a), and the
   historical-BDBV CFR band is corrected from "25–50 %" to a source-verified **40–54.8 %** (§1.2), which
   moves the guard rail floor from 0.40 to 0.41 and makes the 45.5 % anchor CFR an unremarkable value for
   this virus rather than an outlier.
3. **Interval widening increased and the mixture rebalanced.** Per-step innovation 0.135 → 0.160 (a week
   in which the ratio moved 10 points in the opposite direction from the projected tilt); the harmonisation
   dump probability cut 0.15 → 0.12 and its median 140 → 120 (WHO report 12 flagged no retrospective
   component); and a new **10 % "renewed expansion" regime** added to the upper tail to represent WHO's own
   expansion-phase assessment and the 5 August Niania-axis diffusion. ψ raised 0.505 → 0.510 with a
   near-zero drift, because the North Kivu (67 % CFR) and Haut-Uélé (48 % CFR, no CTE) share shifts now
   push in opposite directions.

Uganda is unchanged in substance; its anchor date moves 2026-07-28 → 2026-08-07 because Africa CDC brief
No. 82 verifies the 20 / 2 level on that date, and its case-free run is now 47 days.

---

## 8. Self-check (run programmatically at the end of the script — **PASS**)

| Check | Result |
|---|---|
| header matches the specified 13 columns | PASS |
| 32 rows, 16 per country, no duplicate country×metric×type×horizon | PASS |
| `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows | PASS |
| all values ≥ 0 and integer | PASS |
| `horizon_date` is a Sunday on/after `forecast_date`; `days_from_anchor = horizon_date − anchor_date` | PASS (9, 16, 23, 30) |
| cumulative ≥ anchor on every quantile | PASS |
| cumulative median = anchor + running sum of weekly-new medians | PASS (cases 4 209+725=4 934, +553=5 487, +544=6 031, +536=6 567; deaths 1 916+368=2 284, +292=2 576, +288=2 864, +285=3 149) |
| 50 % and 90 % widths non-decreasing in horizon — **all 8 series, `new` as well as `cumulative`** | PASS (DRC cases new 90 %: 464→477→573→663; cum: 464→788→1 204→1 712; deaths new 90 %: 289→289→338→384) |
| implied cumulative CFR in a data-supported band | PASS (DRC 46.3–48.0 % against an anchor of 45.5 %, realised weekly ψ 0.50–0.58, provincial 33–67 %, historical BDBV 40–54.8 %; Uganda 10.0 %) |
| provincial tables sum exactly to the national anchor | PASS (asserted in the script for both 2026-08-02 and 2026-08-07) |
| every figure traces to an in-repo file or a cited URL | PASS |

**Scope.** This forecasts **reported confirmed counts only**. It is not a forecast of curve-shape change
(turning point), of geographic spillover to new provinces or countries, or of under-ascertainment — those
are separate repository products.
