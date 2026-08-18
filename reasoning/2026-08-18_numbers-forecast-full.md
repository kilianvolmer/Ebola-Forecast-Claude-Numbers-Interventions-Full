# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date 2026-08-18** (Tuesday, from the run context)
**Output** `forecasts/numbers/2026-08-18_full.csv` — 32 rows (16 per country)
**Script** `forecasts/numbers/2026-08-18_numbers_model.py` (seed 20260818, 400 000 Monte-Carlo draws;
prints the whole derivation and runs the self-check at the end, exiting non-zero on failure)
**Prior runs** `forecasts/numbers/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`
and `reasoning/2026-08-11_numbers-forecast-full.md` — used as priors and scored against outturn in
§7, **not** copied.

Basis: **reported laboratory-CONFIRMED** cumulative cases and confirmed deaths. Suspected and
probable cases are excluded throughout: INSP reports suspected cases separately, the
`national_cumulative_suspected_cases` column oscillates (227–374) with no cumulative structure and
stops on 2026-08-04, and `national_cumulative_suspected_deaths` stops on 2026-07-11, so neither is
usable as a level.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Content used | Latest usable date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | daily national cumulative confirmed cases / confirmed deaths / recoveries | **2026-08-15** (4 945 / 2 325 / 1 040) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every column: the GitHub-processed per-indicator CSVs of `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, GitHub series latest 2026-08-11 = 4 566 / 2 128 / 918) plus the INSP-post fallbacks for 2026-08-12…15: **N°090** `https://insp.cd/sitrep-n090-mvebdb-12-08-2026/`, **N°091** `https://insp.cd/sitrep-n091-mvebdb-13-08-2026/`, **N°092** `https://insp.cd/sitrep-n092-mvebdb-14-08-2026/`, **N°093** `https://insp.cd/sitrep-n093-mvebdb-15-08-2026/` (PDF `SitRep_MVEBDB_093_15_08_2026.pdf`) | 2026-08-16 (publication of N°093) |
| `data/spread-summaries/spread_summary.json` | INSP SitReps N°084–N°093, Africa CDC executive briefs No. 80–No. 85, WHO weekly external situation reports 11–12; national and provincial cumulative counts, daily new confirmations and deaths, community-vs-CTE death split, affected health zones/provinces | report dates to **2026-08-16** |
| `data/context-summaries/context_summary.json` | surveillance/data-quality, health-worker infections, occupancy, industrial action, community behaviour, risk assessment | to 2026-08-16 |
| `data/npi-summaries/npi_summary.json` | alerts, contact follow-up, burials, decontamination/IPC rings, laboratory throughput, points of entry, security | to 2026-08-16 |
| `data/pharma-summaries/pharma_summary.json` | treatment-centre capacity and occupancy, experimental treatment, logistics | to 2026-08-16 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28 (20 cumulative; last new case 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths 2, recoveries 18, current admissions 0, active contacts 0, 821/831 contacts completed 21-day follow-up, 2 482 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 21 days ago" | 2026-07-28 |

No current-outbreak figure was taken from the web. Where web and repository could have disagreed,
the repository (INSP / WHO / Africa CDC as captured in the summaries) governs; within the
repository, INSP (national MoH institute) governs over Africa CDC as aggregator — see §1.4.

### 1.2 Method and parameters taken from the literature (web) — cited, verified this run

| Item | Value | Source (fetched/searched 2026-08-18) |
|---|---|---|
| Serial interval (used as generation interval) | **15.4 d (95 % CI 13.2–17.5)**; incubation 8.5 d (7.7–9.2); **symptom-onset-to-death 9.3 d (8.5–10.1)**; onset-to-recovery 13.0 d (10.4–15.7) | Nash RK et al., *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis 2024 — https://pubmed.ncbi.nlm.nih.gov/39127058/ ; https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract ; preprint text https://www.medrxiv.org/content/10.1101/2024.03.20.24304571v1 (1 280 parameters, 295 models, 522 papers; PROSPERO CRD42023393345) |
| Model structure: semi-mechanistic SEIR with a **daily Gaussian random walk on transmission** and a **negative-binomial** observation model; calibration "good for a maximum of one or two weeks, but deteriorated rapidly at longer forecasting horizons" | model structure + mandate for horizon-widening intervals | Funk S, Camacho A, Kucharski AJ, Lowe R, Eggo RM, Edmunds WJ, *Assessing the performance of real-time epidemic forecasts: … Ebola in the Western Area region of Sierra Leone, 2014-15*, PLOS Comput Biol 2019;15(2):e1006785, doi:10.1371/journal.pcbi.1006785 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785 |
| **Damped trend** on the fitted growth rate, damping factor φ, "rarely less than 0.8 … we usually restrict the damping factor to a minimum of 0.8 and a maximum of 0.98" | φ = **0.85** on the weekly log-growth | Gardner ES Jr & McKenzie E, *Forecasting trends in time series*, Management Science 1985 (damped-trend method); range convention as set out at https://ming-zhao.github.io/Business-Analytics/html/docs/time_series/exponential_smooth.html (the equivalent §8.2 of Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, https://otexts.com/fpp3/holt.html, did not render for the fetch tool) |
| r → R with a gamma generation interval: Euler–Lotka `R = 1/M(−r)`, gamma case `R = (1 + r σ²/µ)^(µ²/σ²)` | R_eff **diagnostic only** (§3.4) | Wallinga J & Lipsitch M, *How generation intervals shape the relationship between growth rates and reproductive numbers*, Proc R Soc B 2007;274(1609):599–604 — https://pmc.ncbi.nlm.nih.gov/articles/PMC1766383/ (gives the MGF relation and the exponential/normal/delta special cases; the gamma specialisation is stated explicitly by Park SW, Champredon D, Weitz JS, Dushoff J, *A practical generation-interval-based approach to inferring the strength of epidemics from their speed*, Epidemics 2019 — https://pubmed.ncbi.nlm.nih.gov/30799184/) |
| Historical BDBV CFR sanity band **40 %–54.8 %** — Uganda 2007–08 Bundibugyo District **40 %** (17/43 acute-phase laboratory-confirmed cases); DRC Isiro 2012 **54.8 %** (36 confirmed + 21 probable + 5 suspect cases, 34 deaths; 50.0 % among ETC patients) | sanity band on CFR only — **not** used to set this outbreak's CFR, which is estimated from its own data | MacNeil A et al., *Proportion of deaths and clinical features in Bundibugyo Ebola virus infection, Uganda*, Emerg Infect Dis 2010;16(12):1969–72, doi:10.3201/eid1612.100627 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3294552/ ; Kratz T, Roddy P, Tshomba Oloma A, Jeffs B, Pou Ciruelo D, de la Rosa O, Borchert M, *Ebola Virus Disease Outbreak in Isiro, DRC, 2012*, PLOS ONE 2015;10(6):e0129333, doi:10.1371/journal.pone.0129333 — https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333 |

### 1.3 Four data repairs, all forced by the repository itself and all asserted in the script

The scraped CSV cannot be used as-is. Every repair is reconciled against
`data/spread-summaries/spread_summary.json`, which quotes INSP SitRep numbers by reporting day.

**(a) The 2026-08-06 row is a mis-parse — dropped.** The CSV carries
`DRC,2026-08-06,5,53,3,4,,2,` — cumulative confirmed cases 5 and deaths 53 on a day when the
cumulative was above 4 000. `insp_gap_fallbacks` shows it was scraped from INSP N°084's header
grid; the "5" and "53" are the report's *five affected provinces* and *53 affected health zones*.
The true 6 August values are recovered in (d).

**(b) The row labelled 2026-08-08 carries the 2026-08-07 reporting day — re-dated.** The CSV's
value is `4209 / 1916 / 828`; `spread_summary.json` attributes exactly those to "INSP's situation
report N°085 **for the reporting day of 7 August 2026**" and to Africa CDC brief No. 82 "for the
reporting date of 7 August 2026". 8 August is 4 294 / 1 960 (INSP N°086 and Africa CDC No. 83).
The CSV label is the publication date for this row only; rows 2026-08-09 … 2026-08-11 (4 381,
4 449, 4 566) match their INSP reporting days N°087/088/089 exactly, so the offset is not systemic.

**(c) 2026-08-12/13/14: the deaths and recoveries columns are swapped in the scrape.** The CSV has
`4665, 634, 2184`, `4727, 749, 2214`, `4843, 777, 2272`. The values 2 184 / 2 214 / 2 272 are the
national confirmed **deaths** quoted verbatim in `spread_summary.json` for INSP N°090/091/092, and
they interpolate 2 128 (11 Aug) → 2 325 (15 Aug) monotonically; 634 / 749 / 777 fit neither deaths
nor recoveries (918 on 11 Aug → 1 040 on 15 Aug). The recovered column is therefore read as deaths
for those three days.

**(d) Three gap fills, every value quoted verbatim from `spread_summary.json`:**
5 Aug **4 053 / 1 850** (INSP N°083; Africa CDC No. 80 prints 1 851 — a one-unit aggregator
discrepancy, INSP used), 6 Aug **4 120 / 1 887** (INSP N°084 / Africa CDC No. 81), 8 Aug
**4 294 / 1 960** (INSP N°086 / Africa CDC No. 83).

The reconstructed daily series is then complete and monotone for **2026-08-02 … 2026-08-15**:

```
reporting day  cum cases  new   cum deaths  new       source
2026-08-02        3802      -       1707      -   INSP N°080 / WHO report 12 (as of 2 Aug)
2026-08-03        3874     72       1751     44   INSP N°081
2026-08-04        3973     99       1801     50   INSP N°082
2026-08-05        4053     80       1850     49   INSP N°083 (gap fill)
2026-08-06        4120     67       1887     37   INSP N°084 (gap fill; repairs a+d)
2026-08-07        4209     89       1916     29   INSP N°085 / AfricaCDC No.82 (repair b)
2026-08-08        4294     85       1960     44   INSP N°086 / AfricaCDC No.83 (gap fill)
2026-08-09        4381     87       2011     51   INSP N°087 / AfricaCDC No.84
2026-08-10        4449     68       2061     50   INSP N°088 / AfricaCDC No.85
2026-08-11        4566    117       2128     67   INSP N°089  (118 new reported — record day)
2026-08-12        4665     99       2184     56   INSP N°090  (100 new reported; repair c)
2026-08-13        4727     62       2214     30   INSP N°091  (repair c)
2026-08-14        4843    116       2272     58   INSP N°092  (repair c)
2026-08-15        4945    102       2325     53   INSP N°093  (101 new + 1 backfilled case)
```

### 1.4 Source agreement at the anchor — no reconciliation needed

INSP N°086–N°093 and Africa CDC briefs No. 83–No. 85 agree day by day on every overlapping date.
The INSP N°093 provincial table sums **exactly** to the national anchor (asserted in the script):

```
province      cases  deaths     province      cases  deaths
Ituri          4194    1838     Tshopo           13       6
North Kivu      596     417     South Kivu        3       1
Haut-Uélé       138      62     Bas Uélé          1       1
                                TOTAL          4945    2325
```

One reconciliation artifact is documented rather than corrected: INSP N°093 reports **101** new
confirmed cases but its cumulative rises by **102**, because a Makiso-Kisangani (Tshopo) case
registered on 14 August had been omitted from N°092's cumulative. The cumulative series is the
forecast target, so the +102 is used.

---

## 2. Frame

**Affected countries.** **DRC has ongoing, growing transmission** — last confirmed case
2026-08-15, six affected provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu and
**Bas Uélé, newly affected 12 August**), 55 of 151 health zones (36.4 %) and 246 of 3 104 health
areas. **Uganda's outbreak was declared over by its Ministry of Health on 2026-07-28**; WHO's
weekly external situation report 12 (data as of 2026-08-02) records the full 42 days elapsed since
the last confirmed case of 2026-06-21, the last patient discharged 2026-07-16, all 831 contacts
having completed 21-day follow-up and none under active monitoring. Under a strict reading of
"active/ongoing transmission" Uganda drops out. I nevertheless keep Uganda's 16 rows, **re-framed
as a re-introduction/importation forecast**, because (a) the task names it, (b) it preserves
comparability with the three prior runs and downstream consumers, and (c) WHO explicitly keeps
Uganda "at high risk of reintroduction because of the ongoing outbreak in the neighbouring
Democratic Republic of the Congo", with Africa CDC naming Mahagi, Aru and Ariwara as the
border-adjacent DRC zones sustaining the risk. **Uganda's rows must be read as "probability that
Uganda reports newly confirmed BDBV cases at all", not as an ongoing epidemic curve.** Excluded:
the medevacuated aid worker (to Europe, 12 July) — imported, recovered, no local transmission.

**Reporting week-ending = Sunday — verified, not assumed.** WHO's weekly external situation reports
carry data "as of" 19 Jul, 26 Jul (report 11) and 2 Aug 2026 (report 12) — all Sundays. The four
horizon dates are the next four Sundays on or after `forecast_date` 2026-08-18 (a Tuesday); the
script asserts `weekday() == 6` and `>= forecast_date` on each.

**Anchors and horizons**

| Country | anchor_date | anchor cases | anchor deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| DRC | **2026-08-15** | **4 945** | **2 325** | 2026-08-23 (8 d) | 2026-08-30 (15 d) | 2026-09-06 (22 d) | 2026-09-13 (29 d) |
| Uganda | **2026-08-08** | **20** | **2** | 2026-08-23 (15 d) | 2026-08-30 (22 d) | 2026-09-06 (29 d) | 2026-09-13 (36 d) |

`+0` is the anchor date, so **cumulative = anchor + running sum of the weekly-new medians, exactly**
(enforced and asserted). **The +1 `new` row spans 8 days for DRC and 15 days for Uganda**; +2…+4 are
7 days each. The DRC +1 `new` figure is therefore not directly comparable with a weekly rate
(800 over 8 days = 100.0/day = 700 per 7 days).

**Uganda's anchor date.** The MoH dashboard has not refreshed since 2026-07-28 ("Updated 21 days
ago"). Its 20 / 2 is corroborated *unchanged* on 2026-08-08 by Africa CDC brief No. 83, which prints
continental cumulative totals of **4 314 confirmed cases and 1 962 deaths** = DRC 4 294 / 1 960 plus
Uganda 20 / 2 (arithmetic asserted in the script). No in-repo source reports Uganda after
2026-08-08, so the anchor is dated 2026-08-08 rather than 2026-07-28 — this credits the eleven
additional case-free days without asserting anything the repository does not contain. At the anchor
Uganda has **48 consecutive case-free days**; by `forecast_date` it has 58.

---

## 3. DRC — reading the dynamics

### 3.1 Weekly reported-new series, with the WHO backlog adjustment carried forward

Weekly (Sunday week-ending) reported new confirmed cases and deaths from the reconstructed daily
cumulative series (missing sitrep days linearly interpolated; none falls inside the fitting window):

```
week ending    cases  deaths   adj.cases  adj.deaths   ratio    psi
2026-07-19       460     248        460         248      -     0.539
2026-07-26       839     470        567         296    1.233   0.522
2026-08-02       540     270        540         270    0.952   0.500
2026-08-09       579     304        579         304    1.072   0.525
2026-08-16*      564     314        658         366    1.136   0.557
   * 6 of 7 days observed (10–15 Aug), scaled x7/6
adj = WHO report 11's 272 retrospective cases / 174 retrospective deaths (the 22 July DHIS2
      harmonisation) removed from the week ending 2026-07-26 only
```

The 22 July harmonisation remains a one-off: WHO report 12 recorded 540/270 for the following week
with no retrospective component flagged, and three further clean weeks (540, 579, 658-equivalent)
have followed. The adjustment is unchanged from the 2026-08-04 and 2026-08-11 runs.

### 3.2 Where the curve is now — six reconciled reads of the level

| # | Construction | cases/day |
|---|---|---|
| (a) | last 7 reported days, 9–15 Aug | 93.00 |
| (b) | last 6 days, 10–15 Aug | 94.00 |
| (c) | last 4 days, 12–15 Aug | 94.75 |
| (d) | last 13 days, 3–15 Aug | 87.92 |
| (e) | weekly log-linear fit (§3.3) advanced to 15 Aug | 94.18 |
| (f) | daily log-linear fit (§3.3) evaluated at 15 Aug | 96.30 |

Bottom-up provincial recomposition, 7 Aug → 15 Aug (8 days; both endpoints from INSP and both
summing exactly to the national totals — asserted in the script):

```
province      07 Aug -> 15 Aug   +8d    /day   2–7 Aug /day   direction
Ituri           3636    4194    +558   69.75      63.8        accelerating
North Kivu       470     596    +126   15.75      11.2        accelerating (Katwa-driven)
Haut-Uélé         91     138     +47    5.88       6.0        flat, very noisy
Tshopo             9      13      +4    0.50       0.4        one new health zone (13 Aug)
South Kivu         3       3       0    0.00       0.0        closed, >78 days silent
Bas Uélé           0       1      +1    0.12        -         new province (12 Aug, Buta HZ)
total           4209    4945    +736   92.00      77.1
```

**Central level adopted: λ₀ = 94.5 confirmed cases/day** (instantaneous, on 2026-08-15) — between
reads (b)/(c)/(e) and (f). (d) is a 13-day mean and therefore a lagged estimate of a rising level;
it is not used as the level.

### 3.3 Growth: the plateau has ended — the curve is growing again, faster than last week

Backlog-adjusted weekly levels 460 → 567 → 540 → 579 → 658-equivalent; ratios 1.233, 0.952,
**1.072, 1.136**. Two independent fits:

| Fit | Slope | Weekly ratio | 95 % CI on the ratio | Level implied at the anchor |
|---|---|---|---|---|
| log-linear on the 5 weekly values | +0.07369/week (SE 0.02070) | **1.0765** | [1.008, 1.150] | 646 cases/week (92.2/day, centred 13 Aug) |
| log-linear on the 13 daily new counts 3–15 Aug | +0.01845/day (SE 0.01506) | **1.1379** | [0.902, 1.435] | 96.3 cases/day |

The weekly fit is significantly positive; the daily fit is not (its 13 points carry a residual sd of
0.203, i.e. day-to-day swings of ±20 %, e.g. 117 on 11 Aug and 62 on 13 Aug). I therefore take the
**weekly** fit as the growth signal and damp it.

**Central path used: weekly growth 1.065, damped with φ = 0.85** (Gardner & McKenzie; range
0.80–0.98) → **1.0650, 1.0550, 1.0466, 1.0394** across +1…+4. Damping is the standard remedy for
projecting a short-window trend indefinitely, and it is *not* a turning point: growth stays
positive throughout, and the lower tail — not the median — carries the turn. Integrating
λ₀ = 94.5/day over the four windows (8, 7, 7, 7 days) gives central increments **787, 733, 770,
803** and a central cumulative path 5 732 → 6 465 → 7 235 → 8 038.

**This reverses the 2026-08-11 run's 1 %/week downward tilt.** That run read three flat weeks as a
plateau at R ≈ 1; two further weeks of 1.072 and 1.136 have now falsified it. It is the second
sign flip in three runs (the 2026-08-04 run projected a 4 %/week decline), which is itself a reason
to keep the intervals wide (§3.6) rather than to trust any point growth estimate.

Sanity check on the size of the growth assumption: holding weekly incidence *flat* at the observed
651/week would give 7 642 cumulative cases at +4 against my median 8 068 — only 5.6 % lower. The
bulk of the increment comes from the observed level, not from the growth assumption, and the flat
path sits comfortably above my lo90 of 7 189.

### 3.4 R_eff diagnostic (not used to generate the forecast)

Wallinga–Lipsitch Euler–Lotka relation with the gamma specialisation (Park et al.), gamma
generation interval mean 15.4 d / sd 9.3 d (Nash et al.):

| weekly ratio | basis | R_eff |
|---|---|---|
| 0.952 | w/e 2026-08-02 | 0.90 |
| 1.072 | w/e 2026-08-09 | 1.16 |
| 1.136 | 6-day flow to 15 Aug, scaled | 1.31 |
| 1.076 | weekly-fit slope | 1.17 |
| **1.065** | **central path, step 1** | **1.14** |

### 3.5 Evidence behind the trend sign and the interval width

*For continued growth (in the median)*
- **Ituri, 84.8 % of the cumulative, is accelerating**: 63.8 → 69.75 cases/day, and it supplied
  88.1 % of the new cases of 15 August. **North Kivu accelerated too** (11.2 → 15.75/day, driven by
  Katwa: 13 of its 25 new cases on 12 Aug and 12 of 16 on 13 Aug).
- **Geographic diffusion resumed**: a **sixth province** (Bas Uélé, Buta health zone, 12 Aug, a
  community death confirmed post-mortem with onset 1 August) and a new health zone in Tshopo
  (13 Aug), taking the outbreak to 55 of 151 health zones.
- **Kisangani is now inside the outbreak, not adjacent to it**: Tshopo's cases sit in
  Makiso-Kisangani (military hospital, university clinics), Kabondo, Mangobo, Lubunga and Tshopo
  health zones, with IPC scorecard scores of 11.6 %–45.2 % at the implicated facilities and a
  treatment centre of **12 beds**.
- **The transmission footprint is widening**: contacts to be followed rose 20 740 (12 Aug) →
  24 383 (15 Aug); alerts rose 1 531 → 1 679 → 1 699 → **1 730/day**, of which 24.1 % validated as
  suspected cases.
- **Ascertainment is testing-limited and testing is being expanded**: Ituri's laboratory positivity
  was **30.9 % on 15 August** (89 positives of 288 samples), on throughputs of 249/284/336/288
  samples on 12–15 Aug. High positivity means confirmations track laboratory capacity, and capacity
  is rising — scale-up *raises reported counts*.
- **The response is degrading operationally**: a **strike of the decontamination workers** limited
  IPC-ring opening and site decontamination in Ituri on 13, 14 and 15 August; **non-payment of the
  point-of-entry providers in Ituri, North Kivu and Haut-Uélé caused a strike that deprived six
  Haut-Uélé control points of reporting** on 15 Aug; the police assigned to the Katwa and Kitatumba
  treatment centres remain unpaid; the Kasenyi treatment centre did not report on 12 Aug because of
  a strike.
- **Ring IPC is barely functioning**: only **21 of 171 expected rings** opened in Ituri on 15 August
  (19/143, 19/163, 23/115 on 12–14 Aug), with 13 decontamination gaps beyond 48 h; only nine IPC
  kits handed over across the day's rings; IPC reporting completeness 9 of Ituri's 14 health zones.
- **Treatment capacity is saturating locally** even as it grows: Ituri 991 beds and 55.3 % overall
  occupancy, but Bambu (186 % for confirmed), Nizi (200 %), Fataki, Aru, Kilo, Logo and Kigonze
  saturated; **North Kivu's suspected-case beds at 100 %**, with suspected cases in Butembo,
  Masereka, Vuhovi and Kalunguta isolated in facilities that are not transit centres; Haut-Uélé has
  **no standard treatment centre in any of its six affected health zones** and Wamba's transit
  centre ran at four times capacity.
- **Community resistance and insecurity persist**: repeated refusal of safe burials (Mungamba,
  Kilo, Rwampara, Nia-Nia, Tchomia, Komanda, Mambasa, Aru, Mandima), a body removed at Tuluba and
  left un-swabbed, 14 unresolved community incidents in Musienene, 17 health areas classed as
  problem zones in North Kivu, 2 187 screening refusals in North Kivu on 15 Aug (2.78 %), and
  8 absconders from Ituri's centres on 15 Aug alone (22 cumulative in North Kivu).
- **No BDBV vaccine is deployable**; therapeutics stay inside trials (20 people treated cumulatively
  in Tshopo, 11 ongoing). The intervention that bent the 2018–20 Zaire-ebolavirus curves is absent.
- **WHO's standing assessment** (report 12, data as of 2 Aug, the newest WHO report in the repo) is
  that the outbreak "continues to expand rapidly", is the largest BDBV outbreak ever recorded and
  the second largest Ebola outbreak in history, and "remains in an expansion phase despite an
  increasingly robust response".

*For the damping, and behind the 15 %-probability turn in the lower tail*
- **Contact follow-up crossed the 85 % threshold for the first time in the outbreak on 15 August**:
  84.2 % (12 Aug) → 82.6 → 83.2 → **85.3 %** (20 791 of 24 383), with **Ituri at 89.8 %** and
  Tshopo at 100 %.
- **Alert verification is high**: 90.7 %, 97.1 %, 91.2 %, 91.0 % on 12–15 Aug, with 80–95 % of
  validated suspected cases investigated and 86 % transferred to a transit or treatment centre.
- **Capacity is being added**: the new **Mongbwalu treatment centre was inaugurated on 14 August**
  (Ituri 973 → 991 beds), Nia-Nia's centre is under construction, Simisimi (Tshopo) is being built,
  Musienene's transit centre is being rehabilitated, and 250 units of blood reached Ituri.
- **North Kivu's daily confirmations fell to 8 on 15 August** (from 25 on 12 Aug), at 6.0 %
  laboratory positivity — its lowest in weeks.
- **Burn-out is real where it has occurred**: South Kivu has been silent since 29 May (78+ days) and
  no longer has any active contact.
- **Points of entry are near-fully activated** in Ituri (60/60), North Kivu (18/18) and South Kivu
  (9/9), 87.9 % overall, with 97.5 % of 298 850 travellers screened on 15 August.

### 3.6 Deaths: a data-estimated, lag-blended incident CFR

Incident ratio ψ = new confirmed deaths / new confirmed cases in the same reporting window
(backlog-adjusted): 0.539, 0.522, 0.500, 0.525, **0.557**. Short-window reads: 0.561 (last 7 days
9–15 Aug), 0.557 (last 6 days), 0.520 (last 4 days), 0.541 (last 13 days). **ψ has risen from ~0.50
to ~0.55.**

Why deaths land largely in the *same* reporting window as the case: onset-to-death is only
**9.3 d** (Nash et al.) and a majority of confirmed deaths are **community deaths confirmed by
post-mortem swab** — 52.8 % (12 Aug), 46.7 % (13 Aug), 65.5 % (14 Aug), **62.3 % (15 Aug: 33 of 53,
30 in Ituri and 3 in North Kivu)**. For those, confirmation and death are the same event; INSP's own
Ituri laboratory line for 15 August is "89 positive results (59 alive, 30 deceased)". A residual lag
remains for deaths inside treatment centres (20 of 53 on 15 Aug).

I therefore apply ψ′ to `0.65 × case-rate(current window) + 0.35 × case-rate(previous window)`, and
— crucially — **estimate ψ′ under the same blend** so the forward relation is self-consistent
(applying a same-window ψ to a lagged blend would bias deaths low in a growing epidemic):

```
week ending   psi (same window)   psi' (lag-blended)
2026-07-26          0.522              0.559
2026-08-02          0.500              0.491
2026-08-09          0.525              0.538
2026-08-16*         0.557              0.581
```

**ψ′ = 0.555 central**, sampled LogNormal(ln 0.555, 0.09), random-walked with sd 0.055/week and a
+0.4 %/week drift. The small positive drift reflects two forces that no longer offset:

- *up*: **North Kivu, at a 70.0 % cumulative CFR, is gaining share** of new confirmations
  (13.8 % → 17.1 % of the national flow) and its own incident ratio over 7–15 Aug is
  102 deaths / 126 cases = **0.81**; the community-death share of confirmed deaths is high and
  volatile (47–66 %); Haut-Uélé reports in-hospital lethality of **82.4 % at Pawa and 51 % at
  Isiro** with no standard treatment centre anywhere; seven of Ituri's 116 admissions on 15 August
  arrived in an advanced phase; ring IPC and safe burial are both under-performing.
- *down*: Ituri — 84.8 % of the cumulative and 88.1 % of the day's new cases — carries the lowest
  CFR of the actively transmitting provinces at **43.8 %**; its confirmed-bed occupancy is only
  47.5 % and a cumulative 955 patients have been cured in the province.

Anchor cumulative CFR **2 325 / 4 945 = 47.0 %**, continuing 44.1 % (26 Jul) → 44.9 % (2 Aug) →
45.5 % (7 Aug) → 45.9 → 46.3 → 46.6 → 46.8 → 46.9 → **47.0 %** (15 Aug). Resolved-outcome CFR is
2 325 / (2 325 + 1 040) = **69.1 %**, with **1 580 confirmed cases carrying no recorded outcome**, so
the cumulative reported CFR still has substantial room to climb.

Implied cumulative CFR on the median path: **48.0 % → 48.8 % → 49.4 % → 50.0 %** — a decelerating
continuation of the observed 44.1 → 47.0 trajectory (which has been running at ~0.15 pp/day and
would reach 51–52 % by 13 September on naive extrapolation). It sits inside this outbreak's own
realised values (weekly ψ 0.50–0.58; provincial 33.3 %–70.0 %) and inside the historical BDBV band
of **40 %–54.8 %** verified in §1.2. A hard guard rail clips every simulated path to a cumulative
CFR in **[0.42, 0.57]** and forbids cumulative deaths from decreasing; the guard rail does not bind
on the median at any horizon (asserted in the self-check).

### 3.7 Simulation mechanics and uncertainty budget

`λ` advances daily as `λ ← λ·exp(r_k/7)` with `r_k = r_central,k + δ + regime`, and the window total
is multiplied by `exp(u_k)`, a log-level random walk (Funk et al.). Reported cases
`~ NegBin(mean, size 100)`; deaths `~ NegBin(ψ′·(0.65·rate_k + 0.35·rate_{k−1})·span, size 80)`.

| Component | Setting | Rationale |
|---|---|---|
| step-1 log-level uncertainty | sd 0.130 | daily new counts swing 62–117 (residual sd 0.203 on the daily fit); the anchor date is unambiguous this run, so no anchor-date inflation is needed |
| per-step random-walk innovation | sd 0.130 | intervals must widen; calibration is reliable "a maximum of one or two weeks" (Funk et al.) |
| persistent per-path weekly growth offset | sd 0.040 | the weekly-fit slope has SE 0.021 (3 df, so 95 % CI [1.008, 1.150]) and the daily-fit slope SE 0.105; the trend sign has flipped twice in three runs |
| observation noise | NegBin size 100 (cases) / 80 (deaths) | ≈10–11 % CV at means of 800 / 430 |
| further harmonisation / consolidation dumps | p = 0.12 per 7 days, LogNormal(median 130, σ_log 0.70) extra cases, backlog CFR 0.55 | Haut-Uélé's cumulative was harmonised with the provincial team on 12 Aug; N°093 backfilled an omitted Makiso-Kisangani case; **130 Ituri treatment-centre deaths remain unallocated by health zone**; Tshopo and Bas Uélé repeatedly transmit no alert/IPC data |
| minority "control takes hold" regime | p = 0.15, extra −0.09/week log-growth from +2 | contact follow-up crossed 85 % on 15 Aug (Ituri 89.8 %); North Kivu's confirmations fell to 8/day at 6 % positivity; Mongbwalu CTE inaugurated |
| minority "renewed expansion / urban seeding" regime | p = 0.12, extra +0.06/week from +2 | Bas Uélé newly affected; Kisangani health zones now carrying cases with IPC scores of 12–45 % and 12 beds; strikes and unpaid providers; 21 of 171 IPC rings opened |
| incident CFR | ψ′ ~ LogNormal(ln 0.555, 0.09), RW sd 0.055/week, drift +0.4 %/week | realised lag-blended ψ′ 0.491–0.581 over the last four weeks |
| CFR guard rail | cumulative CFR clipped to [0.42, 0.57] | historical BDBV band 40–54.8 % plus this outbreak's realised 44–47 % cumulative and 0.50–0.81 provincial incident ratios |

The dump mixture lifts the *predictive median* slightly above the central path (800 vs 787 at +1) —
intentional: a further consolidation is a real possibility the median should price in.

---

## 4. Uganda — re-introduction forecast

**Anchor 2026-08-08: 20 confirmed cases, 2 confirmed deaths** (WHO additionally counts 1 probable
case and 1 probable death, not forecast here), 18 recoveries, 0 admissions, **0 active contacts**,
831 contacts having completed 21-day follow-up, 2 482 persons tested (cumulative positivity 0.81 %),
5 465 travellers screened. Last confirmed case **2026-06-21**; last patient discharged 2026-07-16;
**outbreak declared over by the MoH on 2026-07-28** with the full 42-day countdown elapsed by WHO
report 12. Every case-series row from 2026-06-22 to 2026-07-28 shows `new_confirmed_cases = 0`, and
Africa CDC's briefs through **No. 83 (reporting date 2026-08-08)** carry 20 / 2 unchanged, retaining
Uganda only as a closed-outbreak historical total for continental reporting.

There is no ongoing transmission to project. The forecast is a hazard model for *newly reported*
confirmed cases arising from re-importation:

- **Weekly hazard of ≥1 newly confirmed case: median 0.085**, drawn LogNormal(ln 0.085, 0.50) once
  per simulation and held across the four windows (parameter, not observation, uncertainty), then
  converted to each window's length. Calibration: **0 importation-derived confirmations in the
  58 days (8.29 weeks) since Uganda's last confirmed case of 2026-06-21**, against roughly 5–8
  distinct importation events in the six weeks before it. A rule-of-three upper bound on 0 events in
  8.29 weeks is ≈**0.36/week**. The hazard is nudged up
  from the prior run's 0.080 rather than down for the extra case-free week because the **source
  pressure has risen**: DRC's confirmed caseload is up 17.5 % (4 209 → 4 945) and is now *growing*
  rather than plateauing, Ituri's border zones (Aru, Mahagi, Ariwara) remain affected, Ituri records
  ~130 000 traveller movements a day at its control points, and screening refusals run at 2.5–2.8 %
  in North Kivu. E[hazard] = 0.096/week; 95th percentile 0.194/week.
- **Cluster size given an introduction:** 1 (50 %), 2 (20 %), 3 (13 %), 4 (7 %), 5 (4 %), 6 (3 %),
  8 (2 %), 12 (1 %) — matched to Uganda's own realised experience (20 cases from ~6 introductions,
  largest secondary cluster ~6, all extinguished within one generation); E[size] 2.23, with 60 % of
  a cluster confirmed in the introduction window and 40 % in the next (generation interval 15.4 d).
- **Deaths:** Binomial(cases, 0.10) — Uganda's own realised CFR, 2/20.

Result: **median 0 new cases and 0 new deaths at every horizon**, cumulative stuck at 20 / 2; the
90 % upper bound on cumulative cases widens 22 → 23 → 24 → **25**. Cumulative probability that
Uganda reports any newly confirmed case within the four weeks ≈ **36 %**; per-window probability of
≥1 newly confirmed case 14.1 % (+1, a 15-day window), 17.1 %, 11.8 %, 12.0 %.

Two deliberate reporting choices, stated because they are **not** raw Monte-Carlo quantiles:
- **hi90 for weekly-new deaths is floored at 1** at every horizon. The unfloored 95th percentile is
  0, because a death requires both an importation and a fatal outcome (~2 %/week). Reporting 0 would
  read as "impossible", which it is not: one imported severe case would produce one death.
- **hi90 for cumulative deaths is floored at 3.** The raw quantile is 2 at +1/+2 (i.e. a
  zero-width band pinned at the anchor) and 3 at +3/+4; flooring at 3 throughout states the upside
  rather than reporting a degenerate interval.
Everything else for Uganda is a raw quantile. Note that integer granularity means the weekly-new
bands cannot widen with the horizon (0–2 cases, 0–1 deaths) even though the underlying uncertainty
does; **the cumulative rows are where the widening is visible** (90 % width 2 → 3 → 4 → 5 on cases).

---

## 5. Results

### DRC — anchor 2026-08-15: 4 945 confirmed cases, 2 325 confirmed deaths

| horizon | date | days | new cases (50 % / 90 %) | cum cases (90 %) | new deaths (50 % / 90 %) | cum deaths (90 %) | implied CFR |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-23 | 8 | **800** (709–904 / 597–1 094) | **5 745** (5 542–6 039) | **434** (381–497 / 314–612) | **2 759** (2 639–2 937) | 48.0 % |
| +2 | 2026-08-30 | 7 | **742** (634–869 / 507–1 098) | **6 487** (6 111–7 037) | **405** (341–480 / 267–617) | **3 164** (2 943–3 495) | 48.8 % |
| +3 | 2026-09-06 | 7 | **776** (640–940 / 484–1 240) | **7 263** (6 662–8 163) | **427** (348–523 / 259–700) | **3 591** (3 244–4 125) | 49.4 % |
| +4 | 2026-09-13 | 7 | **805** (640–1 009 / 459–1 394) | **8 068** (7 189–9 444) | **445** (350–563 / 248–789) | **4 036** (3 535–4 838) | 50.0 % |

Implied median daily rates: 100.0, 106.0, 110.9, 115.0 confirmed cases/day (from 94.5 at the
anchor), and 54.3, 57.9, 61.0, 63.6 confirmed deaths/day. The **+1 `new` row covers 8 days** — do
not read it as a weekly rate.

### Uganda — anchor 2026-08-08: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| horizon | date | days | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) |
|---|---|---|---|---|---|---|
| +1 | 2026-08-23 | 15 | **0** (0–2) | **20** (20–22) | **0** (0–1) | **2** (2–3) |
| +2 | 2026-08-30 | 7 | **0** (0–2) | **20** (20–23) | **0** (0–1) | **2** (2–3) |
| +3 | 2026-09-06 | 7 | **0** (0–2) | **20** (20–24) | **0** (0–1) | **2** (2–3) |
| +4 | 2026-09-13 | 7 | **0** (0–2) | **20** (20–25) | **0** (0–1) | **2** (2–3) |

---

## 6. Key assumptions, and where the data were too thin

1. **Four data repairs are load-bearing** (§1.3). Without (b) the anchor would be mis-dated by a
   day; without (c) the deaths series would fall from 2 128 to 634 and the CFR read would collapse;
   without (a) the case series would be non-monotone. Each is pinned to an INSP number quoted in
   `spread_summary.json`, and the provincial table sums to the anchor exactly.
2. **The three-week plateau has ended; the median grows.** Weekly ratios 1.072 then 1.136, a weekly
   log-linear slope of 1.0765/week with a 95 % CI that excludes 1, and both Ituri and North Kivu
   accelerating on a bottom-up recomposition. I damp the fitted trend (φ = 0.85) rather than
   extrapolate it, and carry a 15 %-probability turn in the lower tail. **No turning point is
   imposed on the median.**
3. **The growth assumption is deliberately a minority of the increment.** A flat-incidence
   counterfactual gives 7 642 cumulative cases at +4 against my 8 068, and sits above lo90.
4. **Deaths are modelled off cases, not independently.** If case *ascertainment* improves faster
   than case *incidence* — plausible at 30.9 % Ituri positivity with proximity laboratories being
   installed — reported cases would rise while reported deaths did not, and the implied CFR would
   fall below my band's centre. The [0.42, 0.57] guard rail keeps paths coherent but cannot rule
   the scenario out.
5. **Reported-count risk cuts both ways for the response failures.** The decontamination strike and
   the unpaid point-of-entry providers raise true transmission but can *suppress* reported
   confirmations (six Haut-Uélé control points transmitted nothing on 15 Aug; Tshopo and Bas Uélé
   repeatedly transmit no alert data). This is why the lower tail is not narrow despite a growing
   median.
6. **Confirmed-only basis understates the true burden.** Suspected cases have no cumulative
   structure and suspected deaths stop at 2026-07-11 (91), so probable mortality cannot be tracked.
   Nothing here is a forecast of true infections; a separate repository product covers
   under-reporting, and no ascertainment multiplier is applied.
7. **Data too thin for a defensible separate forecast — carried only inside the DRC national
   total:**
   - **Bas Uélé** (1 case, 1 death, 100 % CFR, Buta health zone, 12 Aug, no stated route of
     introduction, no alert data transmitted the following day) — a provincial forecast would be
     pure noise, but it is the clearest single signal of continuing diffusion.
   - **Tshopo** (13 cases, 6 deaths, cumulative rising by 2 on a day with 1 new case, a 12-bed
     treatment centre, no alert or point-of-entry data transmitted, IPC scores 11.6–45.2 %) — its
     numbers are as much a reporting artifact as an epidemiological signal, yet it carries the
     outbreak's largest urban risk (Kisangani, ≈1.6 m).
   - **Haut-Uélé** (138 cases, 62 deaths; daily new 6, 4, 12, 3; cumulative "harmonised with the
     provincial management team" on 12 Aug; alert detection collapsed to 7 alerts on 15 Aug;
     contact follow-up 61.8 % with four health zones not reporting; no standard treatment centre)
     — unforecastable separately, and its in-hospital lethality of 82.4 % (Pawa) sits behind the
     upward CFR drift.
   - **South Kivu** (3 cases, closed; INSP's own silent-interval day-count, "66 days since
     10 June", remains internally inconsistent with its explicitly dated last case of 29 May).
8. **Uganda's hazard is weakly identified** (0 events in the recent 8 weeks). The lognormal on the
   hazard is an honest statement of that; the resulting bands are modest but non-degenerate, and two
   upper bounds are explicit floors rather than quantiles (§4).
9. **Missing sitrep days** (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29) were handled by
   linear interpolation of the cumulative for the weekly aggregation; **none falls inside the
   fitting window 2026-07-12 – 2026-08-15**, and 08-05/08-06/08-08 are recovered exactly from
   `spread_summary.json`, so nothing is lost at the anchor.
10. **Data-quality note, again not used:** `national_suspected_cases_under_investigation`
    (13 988 / 14 300 / 13 393 / 14 673 in early August) reproduces the *contacts seen* figures in
    `npi_summary.json` for those days. The column is mislabelled and is not a suspected-case count;
    it is excluded everywhere.
11. **What this forecast is not.** It forecasts reported confirmed *counts* only — not curve-shape
    change, not cross-border spillover, and not under-ascertainment.

---

## 7. Scoring the three prior runs against outturn

All comparisons use only dates present in the repository (the series ends 2026-08-15, so the
2026-08-16 horizons cannot be scored exactly; the 15 August observation is quoted instead and is a
lower bound on the 16 August outturn).

| Run | horizon | date | predicted cum cases (50 % / 90 %) | observed | verdict |
|---|---|---|---|---|---|
| 2026-07-28 | +2 | 2026-08-09 | 4 729 (4 538–4 977 / 4 292–5 395) | **4 381** | below lo50, inside 90 % — **too high** |
| 2026-07-28 | +3 | 2026-08-16 | 5 521 (5 188–5 972 / 4 773–6 746) | 4 945 on 15 Aug | below lo50 — **too high** |
| 2026-08-04 | +1 | 2026-08-09 | 4 336 (4 269–4 417 / 4 188–4 578) | **4 381** | inside 50 % — **good** |
| 2026-08-04 | +2 | 2026-08-16 | 4 843 (4 727–5 008 / 4 570–5 274) | 4 945 on 15 Aug | inside 50 %, in its upper half — **good, drifting low** |
| 2026-08-11 | +1 | 2026-08-16 | 4 934 (4 849–5 033 / 4 743–5 207) | 4 945 on 15 Aug | already above the median with a day to run — **slightly low** |

Deaths behaved the same way: the 2026-08-04 run's +1 (1 983, 50 % 1 945–2 029) bracketed the
observed 2 011 on 9 August, and its +2 (2 248, 50 % 2 181–2 344) sits below the 2 325 observed on
15 August. **Every scored horizon landed inside the 90 % band**, so the widths look approximately
right; the *direction* of error flipped from too-high (07-28, projecting growth) to too-low (08-04
and 08-11, projecting decline/plateau). That history is the reason this run damps rather than
extrapolates its growth estimate, and keeps the persistent growth-offset term in the uncertainty
budget (§3.7).

---

## 8. Self-check (all executed in the script, which exits non-zero on failure)

- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers. **PASS**
- 50 % and 90 % widths non-decreasing with the horizon for every country × metric × type.
  **PASS** — DRC cases new 90 % width 497 → 591 → 756 → 935; cumulative 497 → 926 → 1 501 → 2 255;
  deaths new 298 → 350 → 441 → 541; cumulative 298 → 552 → 881 → 1 303. Uganda's weekly-new bands
  are flat at integer granularity (documented in §4); its cumulative case width widens 2 → 3 → 4 → 5.
- `cumulative median = anchor + cumsum(new medians)` exactly, for both metrics and both countries;
  `cumulative ≥ anchor` on every bound. **PASS**
- Implied cumulative CFR on the DRC median path 48.0 %, 48.8 %, 49.4 %, 50.0 % — inside the
  [42 %, 57 %] guard rail and inside the historical BDBV band of 40 %–54.8 %. **PASS**
- 16 rows per country, 32 total; header identical to the specification. **PASS**
- Anchor arithmetic: INSP N°093 provincial cases and deaths each sum exactly to 4 945 / 2 325;
  Africa CDC No. 83's continental totals 4 314 / 1 962 equal DRC 4 294 / 1 960 plus Uganda 20 / 2;
  every horizon date is a Sunday on or after `forecast_date`. **PASS**
