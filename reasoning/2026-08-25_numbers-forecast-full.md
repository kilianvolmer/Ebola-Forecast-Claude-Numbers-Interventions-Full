# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date 2026-08-25** (Tuesday, from the run context)
**Output** `forecasts/numbers/2026-08-25_full.csv` — 32 rows (16 per country)
**Script** `forecasts/numbers/2026-08-25_numbers_model.py` (seed 20260825, 400 000 Monte-Carlo draws;
prints the whole derivation and runs the self-check at the end, exiting non-zero on failure)
**Prior runs** `forecasts/numbers/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`,
`2026-08-18_full.csv` and `reasoning/2026-08-18_numbers-forecast-full.md` — used as a prior and
scored against outturn in §7, **not** copied.

Basis: **reported laboratory-CONFIRMED** cumulative cases and confirmed deaths. Suspected and
probable cases are excluded throughout: INSP reports suspected cases separately, the
`national_cumulative_suspected_cases` column oscillates with no cumulative structure and stops on
2026-08-04, and `national_cumulative_suspected_deaths` stops on 2026-07-11, so neither is usable as
a level.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Content used | Latest usable date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | daily national cumulative confirmed cases / confirmed deaths / recoveries | 2026-08-20 clean (5 375 / 2 557); 2026-08-21/22 present but label-scrambled — see §1.3(d) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every column: the GitHub-processed per-indicator CSVs of `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, **GitHub series latest 2026-08-20 = 5 375 / 2 557 / 1 167**, asserted in the script) plus the INSP-post fallbacks for the days the GitHub mirror had not yet published: **N°094** `https://insp.cd/sitrep-n094-mvebdb-16-08-2026/`, **N°096** `https://insp.cd/sitrep-n096-mvebdb-18-08-2026/`, **N°099** `https://insp.cd/sitrep-n099-mvebdb-21-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/99.pdf`), **N°0100** `https://insp.cd/sitrep-n0100-mvebdb-22-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/100.pdf`) | 2026-08-22 |
| `data/spread-summaries/spread_summary.json` | INSP SitReps **N°093–N°0100**, Africa CDC executive brief **No. 91**, **WHO weekly external situation report 14** (data as of 2026-08-16); national and provincial cumulative counts, daily new confirmations and deaths, community-vs-CTE death split, affected health zones/provinces | report dates to **2026-08-22** |
| `data/context-summaries/context_summary.json` | surveillance/data quality, contact follow-up, laboratory positivity, treatment-centre occupancy, payment disputes and strikes, security incidents, community behaviour, WHO risk assessment | to 2026-08-22 |
| `data/npi-summaries/npi_summary.json` | alerts and verification, contact follow-up, IPC rings and decontamination, safe burials, points of entry, community engagement | to 2026-08-22 |
| `data/pharma-summaries/pharma_summary.json` | bed capacity and occupancy, PARTNERS / EBO-PEP / MEURI trials, **ERVEBO compassionate deployment**, BDBV vaccine pipeline | to 2026-08-22 |
| `data/*-summaries/screened_reports.json` | screening log — newest screened documents are the INSP reports of **2026-08-21 and 2026-08-22**, screened 2026-08-24 | 2026-08-24 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28 (20 cumulative; last new case 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths 2, recoveries 18, current admissions 0, active contacts 0, 821/831 contacts completed 21-day follow-up, 3 525 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 28 days ago" | 2026-07-28 |

No current-outbreak figure was taken from the web. Where web and repository could have disagreed,
the repository governs; within the repository, INSP (the national MoH institute) governs over
Africa CDC and WHO as aggregators — see §1.4.

### 1.2 Method and parameters taken from the literature (web) — cited, re-verified this run

| Item | Value | Source (fetched 2026-08-25) |
|---|---|---|
| Serial interval (used as generation interval), incubation, **symptom-onset-to-death**, onset-to-recovery | **15.4 d (95 % CI 13.2–17.5)**; 8.5 d (7.7–9.2); **9.3 d (8.5–10.1)**; 13.0 d (10.4–15.7) | Nash RK et al., *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis 2024 — https://pubmed.ncbi.nlm.nih.gov/39127058/ ; https://www.thelancet.com/journals/laninf/article/PIIS1473-3099(24)00374-8/abstract (1 280 parameters, 295 models, 522 papers; PROSPERO CRD42023393345) |
| Model structure: semi-mechanistic SEIR with a **daily Gaussian random walk on transmission** and an over-dispersed observation model; **"good probabilistic calibration was achievable at short time horizons of one or two weeks ahead but model predictions were increasingly unreliable at longer forecasting horizons"**, with miscalibration emerging at three weeks and substantial beyond four | structure + the mandate that intervals widen fast with the horizon | Funk S, Camacho A, Kucharski AJ, Lowe R, Eggo RM, Edmunds WJ, PLOS Comput Biol 2019;15(2):e1006785 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785 |
| **Damped trend**: "in practice, the damping factor is rarely less than 0.8 … we usually restrict the damping factor to a minimum of 0.8 and a maximum of 0.98" | φ = **0.85** on the weekly log-growth | Gardner ES Jr & McKenzie E, *Forecasting trends in time series*, Management Science 1985; range convention verified at https://ming-zhao.github.io/Business-Analytics/html/docs/time_series/exponential_smooth.html (the equivalent §8.2 of Hyndman & Athanasopoulos, https://otexts.com/fpp3/holt.html, again did not render for the fetch tool) |
| r → R with a gamma generation interval: Euler–Lotka `R = (1 + r σ²/µ)^(µ²/σ²)` | R_eff **diagnostic only** (§3.5) | Wallinga J & Lipsitch M, Proc R Soc B 2007;274(1609):599–604 — https://pmc.ncbi.nlm.nih.gov/articles/PMC1766383/ ; gamma specialisation from Park SW, Champredon D, Weitz JS, Dushoff J, *Epidemics* 2019 — https://pubmed.ncbi.nlm.nih.gov/30799184/ |
| Historical BDBV CFR sanity band **40 %–54.8 %** — Uganda 2007–08 Bundibugyo District **40 %** ("Of the 43 cases confirmed from acute-phase samples, 17 deaths occurred, for a proportion of 40%"); DRC Isiro 2012 **54.8 %** (62 cases: 36 confirmed, 21 probable, 5 suspect; 34 deaths; **50.0 %** among ETC patients) | sanity band on the CFR only — **not** used to set this outbreak's CFR, which is estimated from its own data | MacNeil A et al., Emerg Infect Dis 2010;16(12):1969–72 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3294552/ ; Kratz T et al., PLOS ONE 2015;10(6):e0129333 — https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333 |
| **rVSV-ZEBOV (ERVEBO) cross-protection against BDBV is not established** — vaccination elicits cross-reactive *binding* antibodies at ~3× lower titre than homologous (GMT 16 582 BDBV vs 56 554 EBOV in ferrets), and the authors state their data "do not definitively answer the questions regarding the ability of rVSV-EBOV to confer protection against BDBV" | the ERVEBO deployment now under way in DRC (§3.6) is **not** treated as an intervention that bends the reported-case curve inside four weeks | Emerg Infect Dis 2026;32(8), *Antibodies Cross-Reactive with Bundibugyo Virus in Ferrets Vaccinated with Ebola Virus Vaccine* — https://wwwnc.cdc.gov/eid/article/32/8/26-0948_article . Independently corroborated **in-repo** by WHO (data as of 2026-08-16, `pharma_summary.json`): "the licensed ERVEBO vaccine should not be used programmatically for Bundibugyo virus disease, as available evidence is insufficient to establish meaningful cross-protection". |

### 1.3 Data repairs, all forced by the repository itself and all asserted in the script

The scraped CSV cannot be used as-is. Every repair is reconciled against
`data/spread-summaries/spread_summary.json`, which quotes the INSP situation-report numbers by
reporting day.

**(a) The 2026-08-06 row is a mis-parse — dropped.** `DRC,2026-08-06,5,53,3,4,,2,` on a day when
the cumulative was above 4 000; `insp_gap_fallbacks` shows it was scraped from INSP N°084's header
grid — "5" is the count of affected provinces and "53" the count of affected health zones.

**(b) The row labelled 2026-08-08 carries the 2026-08-07 reporting day — re-dated.** Its
`4209 / 1916 / 828` are attributed by `spread_summary.json` to INSP N°085 "for the reporting day of
7 August 2026" (and to Africa CDC brief No. 82 for the same reporting date). 8 August is
4 294 / 1 960 (INSP N°086 / Africa CDC No. 83).

**(c) 2026-08-12/13/14: deaths and recoveries are swapped in the scrape.** `4665, 634, 2184`,
`4727, 749, 2214`, `4843, 777, 2272` — the values 2 184 / 2 214 / 2 272 are the national confirmed
**deaths** quoted verbatim for INSP N°090/091/092.

**(d) NEW THIS RUN — the INSP-post fallbacks for 16, 18, 21 and 22 August mis-assign their labels.**
`insp_fallback` / `insp_gap_fallbacks` in the metadata scraped only two indicators from each post
grid and attached the wrong names:

```
CSV / metadata as scraped                      true reading (INSP sitrep, via spread_summary.json)
2026-08-16  cases 5021, "recovered" 1061   ->  cases 5021, recoveries 1061; DEATHS 2378 (N°094) absent
2026-08-18  cases 5208, "recovered" 2476   ->  cases 5208, DEATHS 2476 (N°096); recoveries absent
2026-08-21  "cases" 2606, "recovered" 5458 ->  CASES 5458, DEATHS 2606 (N°099)
2026-08-22  "cases" 2642, "recovered" 1200 ->  DEATHS 2642, recoveries 1200 (N°0100); CASES 5514 absent
```

Left uncorrected, the case series would fall from 5 375 (20 Aug) to 2 606 (21 Aug) and the anchor
would be missing entirely. The corrected values are exactly the INSP cumulative totals quoted in
`spread_summary.json` for N°094–N°0100, and they interpolate the clean GitHub series
(5 375 / 2 557 on 20 Aug) monotonically.

**(e) Gap fills, every value quoted verbatim from `spread_summary.json`:** 5 Aug **4 053 / 1 850**
(INSP N°083; Africa CDC No. 80 prints 1 851 — a one-unit aggregator discrepancy, INSP used), 6 Aug
**4 120 / 1 887** (N°084), 7 Aug **4 209 / 1 916** (N°085), 8 Aug **4 294 / 1 960** (N°086),
16 Aug **5 021 / 2 378** (N°094), 17 Aug **5 105 / 2 420** (N°095), 18 Aug **5 208 / 2 476**
(N°096), 19 Aug **5 290 / 2 516** (N°097), 20 Aug **5 375 / 2 557** (N°098), 21 Aug
**5 458 / 2 606** (N°099), 22 Aug **5 514 / 2 642** (N°0100).

The reconstructed daily series is then complete and monotone for **2026-08-02 … 2026-08-22**:

```
reporting day  cum cases  new   cum deaths  new       source
2026-08-02        3802      -       1707      -   INSP N°080 / WHO report 12 (as of 2 Aug)
2026-08-03        3874     72       1751     44   INSP N°081
2026-08-04        3973     99       1801     50   INSP N°082
2026-08-05        4053     80       1850     49   INSP N°083 (gap fill)
2026-08-06        4120     67       1887     37   INSP N°084 (gap fill; repairs a+e)
2026-08-07        4209     89       1916     29   INSP N°085 / AfricaCDC No.82 (repair b)
2026-08-08        4294     85       1960     44   INSP N°086 / AfricaCDC No.83 (gap fill)
2026-08-09        4381     87       2011     51   INSP N°087 / AfricaCDC No.84
2026-08-10        4449     68       2061     50   INSP N°088 / AfricaCDC No.85
2026-08-11        4566    117       2128     67   INSP N°089  (118 new reported)
2026-08-12        4665     99       2184     56   INSP N°090  (100 new reported; repair c)
2026-08-13        4727     62       2214     30   INSP N°091  (repair c)
2026-08-14        4843    116       2272     58   INSP N°092  (repair c)
2026-08-15        4945    102       2325     53   INSP N°093  (101 new + 1 backfilled case)
2026-08-16        5021     76       2378     53   INSP N°094 / AfricaCDC No.91 / WHO 14 (repair d)
2026-08-17        5105     84       2420     42   INSP N°095
2026-08-18        5208    103       2476     56   INSP N°096  (repair d; Viadana, Bas Uélé, newly affected)
2026-08-19        5290     82       2516     40   INSP N°097  (81 new + 1 retrospective Tshopo case)
2026-08-20        5375     85       2557     41   INSP N°098
2026-08-21        5458     83       2606     49   INSP N°099  (repair d; Mutwanga, N. Kivu, newly affected)
2026-08-22        5514     56       2642     36   INSP N°0100 (repair d; 55 new + 1 reconciled Haut-Uélé case)
```

### 1.4 Source agreement at the anchor, and one reconciliation

INSP N°094 and Africa CDC brief No. 91 agree exactly for 16 August (5 021 / 2 378, 76 new cases
split Ituri 63, North Kivu 11, Haut-Uélé 1, Tshopo 1). The INSP N°0100 **provincial table sums
exactly to the national case anchor** (asserted in the script):

```
province      cases  deaths     province      cases  deaths
Ituri          4607    2065     Tshopo           15       7 (deaths quoted to 19 Aug)
North Kivu      714     490     South Kivu        3       1
Haut-Uélé       173      77     Bas Uélé          2       1 (quoted to 18 Aug)
                                TOTAL CASES    5514  (= national anchor, exact)
```

Provincial **deaths** sum to 2 641 against the national 2 642. The gap is a stale-snapshot
artifact, not a data error: Tshopo's death count is last quoted for 19 August and Bas Uélé's for
18 August. It is documented, not repaired, and the national total is used.

**One aggregator arithmetic inconsistency, documented and not used.** WHO weekly external situation
report 14 (data as of 2026-08-16) states "564 confirmed cases and 314 confirmed deaths were
notified in the last 7 days". Those are exactly INSP's 10–15 August flow (4 945 − 4 381 = 564;
2 325 − 2 011 = 314), i.e. six days, not seven; the true 7-day flow to 16 August on INSP's own
cumulative is 640 / 367. Because the forecast target is the *cumulative* series, I use INSP
cumulative differences throughout. WHO's 21-day comparison in the same report (1 759 cases and 941
deaths over 27 Jul – 16 Aug, **+7.4 % cases and +2.7 % deaths** on the preceding 21-day period) is
used qualitatively in §3.4 and is consistent with the INSP series.

---

## 2. Frame

**Affected countries.** **DRC has ongoing transmission** — last confirmed case 2026-08-22, six
affected provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas Uélé), **57 of 151 health
zones (37.7 %)** and 246 of 3 104 health areas. **Uganda's outbreak was declared over by its
Ministry of Health on 2026-07-28**; WHO report 14 (data as of 2026-08-16) records 31 consecutive
days without a confirmed case since the last patient's discharge on 2026-07-16, all identified
contacts having completed follow-up with none under active monitoring. Under a strict reading of
"active/ongoing transmission" Uganda drops out. I nevertheless keep Uganda's 16 rows, **re-framed as
a re-introduction/importation forecast**, because (a) the task names it, (b) it preserves
comparability with the four prior runs and downstream consumers, and (c) WHO keeps Uganda among the
countries "at particularly high risk of importation … given geographic proximity, established
cross-border population movements and connectivity along major mobility corridors" (16 Aug, with
South Sudan and the Central African Republic). **Uganda's rows must be read as "probability that
Uganda reports newly confirmed BDBV cases at all", not as an ongoing epidemic curve.** Excluded:
the medevacuated aid worker (to Europe, 12 July) — imported, recovered, no local transmission.

**Reporting week-ending = Sunday — verified, not assumed.** WHO's weekly external situation reports
carry data "as of" 19 Jul, 26 Jul (report 11), 2 Aug (report 12) and 16 Aug 2026 (report 14) — all
Sundays; the script asserts `weekday() == 6` on each, and on each horizon date.

**Anchors and horizons**

| Country | anchor_date | anchor cases | anchor deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| DRC | **2026-08-22** | **5 514** | **2 642** | 2026-08-30 (8 d) | 2026-09-06 (15 d) | 2026-09-13 (22 d) | 2026-09-20 (29 d) |
| Uganda | **2026-08-16** | **20** | **2** | 2026-08-30 (14 d) | 2026-09-06 (21 d) | 2026-09-13 (28 d) | 2026-09-20 (35 d) |

`+0` is the anchor date, so **cumulative = anchor + running sum of the weekly-new medians, exactly**
(enforced and asserted). **The +1 `new` row spans 8 days for DRC and 14 days for Uganda**; +2…+4 are
7 days each. The DRC +1 `new` figure is therefore not directly comparable with a weekly rate
(680 over 8 days = 85.0/day = 595 per 7 days).

**Uganda's anchor date.** The MoH dashboard has not refreshed since 2026-07-28 ("Updated 28 days
ago"). Its 20 / 2 is corroborated *unchanged* on 2026-08-08 by Africa CDC brief No. 83, whose
continental totals of **4 314 confirmed cases and 1 962 deaths** = DRC 4 294 / 1 960 plus Uganda
20 / 2 (arithmetic asserted in the script). WHO report 14 then affirms on **2026-08-16** that Uganda
had recorded no confirmed case in the intervening period, so 20 / 2 still holds on that date and the
anchor moves from the prior run's 2026-08-08 to **2026-08-16** — crediting the extra case-free days
without asserting anything the repository does not contain. At the anchor Uganda has **56
consecutive case-free days**; by `forecast_date` it has **65**.

---

## 3. DRC — reading the dynamics

### 3.1 The reporting-day artifacts that matter this week

*Right-truncation.* The current reporting week (Mon 17 – Sun 23 Aug) has six of seven days
observed. Scaling by a flat ×7/6 would **overstate** it, because Sunday is a *low* reporting day
here. A day-of-week index estimated on the 23 consecutive reported days 31 Jul – 22 Aug gives

```
Mon 0.900  Tue 1.281  Wed 1.048  Thu 0.859  Fri 1.075  Sat 0.955  Sun 0.871   (grand mean 83.0/day)
```

so the observed 493 cases / 264 deaths over Mon–Sat scale to **563 cases / 302 deaths** for the full
week, against 575 / 308 on the naive ×7/6. The DOW-corrected value is used.

*A weak final day.* **22 August is the softest reporting day of the period**: 55 new confirmations
(56 on the cumulative, after one reconciled Haut-Uélé case), the fewest since 3 August; alerts fell
30 % to 1 164 from 1 656; Ituri analysed only **173** samples against 265–389 on 19–21 August; the
point-of-entry table covered only three provinces, Haut-Uélé reported 5 of 11 control points, and
IPC activity was blocked at Bafwasende for security reasons. Some of that day will be backfilled.
The anchor level is therefore set slightly *above* the raw 7-day mean (§3.3).

*Retrospective additions continue, small but real:* +1 Tshopo case on 19 August (cumulative 14 → 15
by harmonisation), +1 Haut-Uélé case on 22 August (data correction, appearing in Gombari), and one
Makiso-Kisangani case backfilled on 15 August. Separately, **233 Ituri treatment-centre deaths
remain "to be allocated" by health zone** on 22 August (187 → 206 → 223 → 233 over 19–22 Aug) — a
within-province allocation problem, not a national-total problem, but it shows the consolidation
machinery is still running.

### 3.2 Weekly reported-new series, with the WHO backlog adjustment carried forward

```
week ending    cases  deaths   adj.cases  adj.deaths   ratio    psi
2026-07-12       339     198        339         198      -     0.584
2026-07-19       460     248        460         248    1.357   0.539
2026-07-26       839     470        567         296    1.233   0.522
2026-08-02       540     270        540         270    0.952   0.500
2026-08-09       579     304        579         304    1.072   0.525
2026-08-16       640     367        640         367    1.105   0.573
2026-08-23*      493     264        563         302    0.880   0.535
   * 6 of 7 days observed (17-22 Aug), DOW-corrected (naive x7/6 would give 575/308)
adj = WHO report 11's 272 retrospective cases / 174 retrospective deaths (the 22 July DHIS2
      harmonisation of the Ituri and North Kivu provincial databases) removed from the week
      ending 2026-07-26 only
```

The 22 July harmonisation remains a one-off: WHO reports 12 and 14 flag no retrospective component
for the four weeks since. The adjustment is unchanged from the three previous runs.

### 3.3 Where the level is now — seven reconciled reads

| # | Construction | cases/day |
|---|---|---|
| (a) | last 4 reported days, 19–22 Aug | 76.50 |
| (b) | last 6 days, 17–22 Aug | 82.17 |
| (c) | last 7 days, 16–22 Aug | 81.29 |
| (d) | last 14 days, 09–22 Aug | 87.14 |
| (e) | last 21 days, 02–22 Aug | 84.10 |
| (f) | daily log-linear fit (§3.4) evaluated at 22 Aug | 82.77 |
| (g) | last 7 days with 22 Aug replaced by its DOW expectation | 84.61 |

**Central level adopted: λ₀ = 83.0 confirmed cases/day** (instantaneous, on 2026-08-22) — the
regression read (f), essentially the midpoint of (b)/(c) and (g). (a) is a four-day read dominated
by the soft 22 August; (d) is inflated by the 9–15 August spike week.

Bottom-up provincial recomposition, 15 Aug → 22 Aug (7 days; both endpoints from INSP, the 15 Aug
endpoint summing exactly to 4 945 / 2 325 and the 22 Aug endpoint exactly to 5 514 cases — both
asserted in the script):

```
province      15 Aug -> 22 Aug   +7d   /day   7-15 Aug /day   direction
Ituri           4194     4607   +413   59.00       69.75      SLOWING (-15.4 %)
North Kivu       596      714   +118   16.86       15.75      rising  (+7.0 %)
Haut-Uélé        138      173    +35    5.00        5.88      slowing
Tshopo            13       15     +2    0.29        0.50      near-silent
South Kivu         3        3      0    0.00        0.00      closed, >85 days silent
Bas Uélé           1        2     +1    0.14        0.12      new province, 2 health zones
TOTAL           4945     5514   +569   81.29       92.00      slowing (-11.6 %)
```

**The national deceleration is entirely an Ituri deceleration.** Ituri's share of the cumulative has
fallen 84.8 % → 83.6 % over the week and its daily flow is down 15 %; North Kivu is up 7 % and is
the only province gaining ground.

### 3.4 Growth: the curve has flattened again — this is a plateau, not a decline

Backlog-adjusted weekly levels 460 → 567 → 540 → 579 → 640 → 563; ratios 1.233, 0.952, 1.072,
**1.105, 0.880**. Two independent fits and their inverse-variance blend:

| Fit | Slope | Weekly ratio | 95 % CI on the ratio |
|---|---|---|---|
| log-linear on the 5 weekly values 26 Jul – 23 Aug | +0.01565/week (SE 0.02128) | **1.0158** | [0.974, 1.059] |
| log-linear on the 20 daily new counts 3–22 Aug | −0.00162/day (SE 0.00786) | **0.9888** | [0.888, 1.101] |
| **inverse-variance blend of the two slopes** | **+0.01215/week** | **1.0122** | — |

**Neither fit is significantly different from 1.** The weekly fit's CI straddles 1; the daily fit's
CI is very wide (its 20 points carry a residual sd of 0.203, i.e. day-to-day swings of ±20 %, from
56 on 22 Aug to 117 on 11 Aug). The rolling 7-day totals tell the same story: **546 (02–08 Aug),
651 (09–15 Aug), 569 (16–22 Aug)** — a plateau around 80–85 cases/day with one high week in the
middle. Over the whole 21 days 1 Aug – 22 Aug the mean is 84.1/day.

**Central path used: weekly growth 1.012** (the blend, rounded), **damped with φ = 0.85**
(Gardner & McKenzie; usual range 0.80–0.98) → step ratios **1.0120, 1.0102, 1.0087, 1.0074**.
Integrating λ₀ = 83.0/day over the four windows (8, 7, 7, 7 days) gives central increments
**669, 592, 598, 603** and a central cumulative path 6 183 → 6 776 → 7 373 → 7 976.

**This reverses the 2026-08-18 run's 6.5 %/week growth read — the fourth trend-sign change in five
runs** (07-28 growth, 08-04 decline, 08-11 plateau, 08-18 growth, 08-25 plateau). That history is
itself the strongest argument for *not* chasing the latest weekly ratio: the 08-18 run's +1 median
of 5 745 for 23 August is already above the observed 5 514 of 22 August with one day to run (§7).
Accordingly the growth assumption is deliberately made a *small* part of the forecast: holding
incidence perfectly flat at λ₀ would give 7 921 cumulative cases at +4 against my median of 7 991 —
only **2.3 %** lower, and comfortably inside the 50 % band. Almost the entire increment comes from
the observed level, not from the trend. **No turning point is imposed on the median**; the turn
lives in the lower tail (§3.7).

### 3.5 R_eff diagnostic (not used to generate the forecast)

Wallinga–Lipsitch Euler–Lotka with the gamma specialisation (Park et al.), gamma generation
interval mean 15.4 d / sd 9.3 d (Nash et al.):

| weekly ratio | basis | R_eff |
|---|---|---|
| 0.952 | w/e 2026-08-02 | 0.90 |
| 1.072 | w/e 2026-08-09 | 1.16 |
| 1.105 | w/e 2026-08-16 | 1.24 |
| 0.880 | w/e 2026-08-23 (DOW-corrected nowcast) | 0.74 |
| 1.016 | weekly-fit slope | 1.03 |
| **1.012** | **central path, step 1** | **1.03** |

The week-to-week swing between R_eff 1.24 and 0.74 in consecutive weeks is not a real change in
transmissibility; it is what a plateau looks like through a noisy weekly aggregate. The fitted value
of ~1.03 is the honest read.

### 3.6 Evidence behind the trend sign and the interval width

*Genuinely new evidence for a slowdown (moves the median down, widens the lower tail)*
- **Ituri's laboratory positivity has fallen sharply on stable-to-higher throughput**: 30.9 %
  (89/288) on 15 Aug → **18.1 %** (52/287), 26.7 % (82/307), 21.1 % (56/265), **18.3 %** (63/344),
  **15.9 %** (62/389) on 17–21 Aug. Positivity falling while sample volumes rise is a
  denominator-adjusted signal: confirmations are no longer testing-limited, so the fall in
  confirmations is not an artifact of testing capacity. North Kivu's positivity is similarly flat-low
  (13.5, 11.9, 15.0, 14.5, 15.8, 11.4 %).
- **Ituri's daily flow is down 15 %** (69.75 → 59.00 cases/day) and it is 83.6 % of the outbreak.
- **The contact pool is shrinking**: contacts to follow fell 24 383 (15 Aug) → 24 332 → 22 043 →
  **19 720** (19 Aug), and the backlog of IPC rings *expected* in Ituri — driven by the
  confirmed-case flow — fell 152 (17 Aug) → 74 → 70 → 52 → 80 → 57 (22 Aug).
- **WHO's own 21-day comparison decelerated**: 1 759 cases in 27 Jul – 16 Aug, only **+7.4 %** on
  the preceding 21 days (deaths +2.7 %), against much larger step-ups earlier in the outbreak.
- **South Kivu remains closed** (last case 29 May, 68 days silent as INSP counted it on 17 Aug) and
  Tshopo has added 2 cases in 7 days.

*Evidence against a turn (holds the median up, widens the upper tail)*
- **Geographic diffusion has not stopped**: **Viadana (Bas Uélé) newly affected 18 August** and
  **Mutwanga (North Kivu) newly affected 21 August**, taking the outbreak from 55 to **57 of 151
  health zones**. WHO (16 Aug) states the outbreak "has not entered a clear declining phase", that
  the risk of further geographic spread within the country is **very high** and the cross-border risk
  elevated, and flags **Kisangani** (Tshopo) as a transport hub with potential for dissemination
  towards Kinshasa.
- **North Kivu is accelerating and saturating**: 16.86 cases/day (up from 15.75), Katwa and Beni
  driving; **treatment-centre occupancy 87.9 % → 99.5 % → 95.1 %** on 17–19 Aug against 206 beds,
  suspected-case beds at 103.5 %; suspected cases from Butembo, Masereka, Vuhovi and Kalunguta still
  isolated on 21–22 August in facilities that are not transit centres; no hearse in any health zone.
- **Ring IPC has effectively collapsed in Ituri**: 7 of 152 expected rings opened on 17 August
  (4.6 %, decontamination-workers' strike), then 19/74, 19/70, 17/52, 21/80 and **14 of 57 (24.6 %)**
  on 22 August, with only 24 of 51 households decontaminated.
- **The response is being degraded by non-payment**: six Haut-Uélé point-of-control sites (Dusu,
  Apodo, Aungba, PK6 Route Niangara, Gossamu, Magambe) on strike from 17 to 21 August and five still
  on 22 August; North Kivu's point-of-entry providers unpaid (5 of 18 paid on 19 Aug); the risk
  communication actors of North Kivu and Tshopo unpaid for three months; North Kivu's logistics
  providers' June bonus unpaid; Nia-Nia's community relays demotivated for want of payment on
  22 August.
- **Violence against responders intensified**: a safe-burial vehicle stoned at Mungamba (Komanda,
  19 Aug); a burial team attacked at Kasanga Tuha (Beni, 19 Aug) leaving several injured and one
  probable death; teams driven off with machetes at Rwampara (21 Aug) and Kilo (22 Aug); two Red
  Cross vehicles vandalised near Isiro and an ambulance attacked at Pawa (20 Aug), with further
  assaults at Isiro and Pawa on 22 August; IPC blocked at Bafwasende for security reasons (22 Aug).
- **Patients are leaving care**: 14 patients absconded from Ituri's treatment centres on 21 August
  (10 at Sota for want of food) alongside 14 refusals of isolation; 25 patients were still receiving
  no food support on 22 August. Screening refusals in North Kivu ran at 2 383 (2.73 %) on 17–18 Aug
  and **2 820 (3 %)** on 22 Aug, against traveller volumes of 247 670 – 313 381 per day.
- **Haut-Uélé and Bas Uélé remain surveillance-weak**: Haut-Uélé's contact follow-up 64.3 % → 59.1 %
  → 56.6 %, no alert data transmitted at all on 19 August, confirmed-case beds at Isiro 120 % and
  Wamba 140 % of capacity on 22 August; Bas Uélé's follow-up 18.6 % → 59.5 % → 51.3 % → 53.4 %, with
  the first case's household still blocked by family resistance on 22 August and no ambulance in the
  province.
- **National contact follow-up slipped back below the 85 % threshold** (84.1 %, 84.0 %, 82.9 % on
  17–19 Aug) before recovering to 85.5 % on 20 August.

*The vaccine news is not a reason to bend the median*
The repository records the **launch of a compassionate ERVEBO vaccination process on 19 August**
(2 000 doses in-country, deployed as a priority to Makiso-Kisangani, Kabondo and Mangobo in Tshopo
and Buta in Bas Uélé), preparation of a compassionate campaign in North Kivu, and the arrival at
N'djili airport on **21 August of 16 520 Gavi-financed ERVEBO doses of 50 120 expected**. ERVEBO is a
monovalent *Zaire ebolavirus* vaccine, and **WHO's own guidance in the repository (16 Aug) states it
"should not be used programmatically for Bundibugyo virus disease, as available evidence is
insufficient to establish meaningful cross-protection"**; the independent literature agrees that only
cross-reactive *binding* antibodies have been shown (§1.2). The doses are also small relative to the
epidemic and are going to the *low-incidence* periphery (Kisangani, Buta), not to the Ituri
epicentre. Actual BDBV vaccines remain in Phase I (Oxford ChAdOx1 BDBV, first participant vaccinated
24 July, 50 adults, ~620 000 doses stockpiled at the Serum Institute of India; Moderna mRNA-1469 in
Canada from 4 August). Therapeutics stay inside trials (PARTNERS: MBP134 + remdesivir; EBO-PEP:
obeldesivir; MEURI started in Bas Uélé on 17 August). **No pharmaceutical intervention is modelled as
changing reported counts inside four weeks**; the ERVEBO deployment contributes a small amount of
extra probability to the "control takes hold" regime from +2 onwards.

### 3.7 Deaths: a data-estimated, lag-blended incident CFR

Incident ratio ψ = new confirmed deaths / new confirmed cases in the same reporting window
(backlog-adjusted): 0.539, 0.522, 0.500, 0.525, **0.573, 0.535**. Rolling 7-day reads are
remarkably stable: **0.555 (02–08 Aug), 0.561 (09–15 Aug), 0.557 (16–22 Aug)**; the 21-day read is
0.558 and the 14-day read 0.559. **ψ has settled at ≈0.55–0.56.**

Why deaths land largely in the *same* reporting window as the case: onset-to-death is only **9.3 d**
(Nash et al.) and a large share of confirmed deaths are **community deaths confirmed by post-mortem
swab** — 30/53 (16 Aug), 29/42 (17 Aug), 35/56 (18 Aug), 23/40 (19 Aug), 18/41 (20 Aug), 27/49
(21 Aug), 23/36 (22 Aug), i.e. 43.9 %–69.0 % of the day's confirmed deaths. For those, confirmation
and death are the same event. A residual lag remains for deaths inside treatment centres.

ψ′ is therefore applied to `0.65 × case-rate(current window) + 0.35 × case-rate(previous window)`,
and — crucially — **estimated under the same blend**, so the forward relation is self-consistent:

```
week ending   psi (same window)   psi' (lag-blended)
2026-08-02          0.500              0.491
2026-08-09          0.525              0.538
2026-08-16          0.573              0.593
2026-08-23          0.535              0.511
```

**ψ′ = 0.545 central**, sampled LogNormal(ln 0.545, 0.085), random-walked with sd 0.050/week and a
**+0.3 %/week** drift. The drift is smaller than the prior run's +0.4 % because the two forces have
come closer to balance:

- *up*: **North Kivu, at a 68.6 % cumulative CFR, keeps gaining share** of new confirmations
  (16.86 of 81.3 cases/day = 20.7 %, against 13.8 % in early August), and 11 of its 16 confirmations
  on 22 August were deaths; its treatment centres are effectively full; Haut-Uélé's centres are over
  capacity at Isiro (120 %) and Wamba (140 %); ring IPC and safe burial both under-perform; patients
  abscond for want of food.
- *down*: Ituri — 83.6 % of the cumulative and the province whose flow is falling — carries the
  lowest CFR of the actively transmitting provinces at **44.8 %**; the community-death share of
  confirmed deaths has come off its peak (62.3 % on 15 Aug → 43.9 % on 20 Aug); Haut-Uélé's capacity
  rose from 78 to 130 beds on 18 August; Ituri's occupancy is only 46–57 % of ~965–996 beds.

Anchor cumulative CFR **2 642 / 5 514 = 47.9 %**, continuing 44.1 % (26 Jul) → 44.9 % (2 Aug) →
45.6 → 46.6 → 47.0 (15 Aug) → 47.4 → 47.5 → 47.6 → **47.9 %** (22 Aug) — and note the *slope* has
halved, from ≈0.12 pp/day in early August to ≈0.06 pp/day over the last week. Resolved-outcome CFR
is 2 642 / (2 642 + 1 200) = **68.8 %**, with **1 672 confirmed cases carrying no recorded outcome**,
so the cumulative reported CFR still has room to climb.

Implied cumulative CFR on the median path: **48.6 % → 49.2 % → 49.7 % → 50.1 %** — a decelerating
continuation of the observed 44.1 → 47.9 trajectory. It sits inside this outbreak's own realised
values (weekly ψ 0.50–0.57; provincial 33.3 %–68.6 %) and inside the historical BDBV band of
**40 %–54.8 %** verified in §1.2. A hard guard rail clips every simulated path to a cumulative CFR
in **[0.43, 0.57]** and forbids cumulative deaths from decreasing; the guard rail does not bind on
the median at any horizon (asserted in the self-check).

### 3.8 Simulation mechanics and uncertainty budget

`λ` advances across each window as `λ ← λ·exp(r_k·span/7)` with
`r_k = r_central,k + δ + regime`, and the window's mean daily rate is multiplied by `exp(u_k)`, a
log-level random walk (Funk et al.). Reported cases `~ NegBin(mean, size 110)`; deaths
`~ NegBin(ψ′·(0.65·rate_k + 0.35·rate_{k−1})·span, size 85)`.

| Component | Setting | Rationale |
|---|---|---|
| step-1 log-level uncertainty | sd 0.115 | the seven level reads span 76.5–87.1 cases/day (±7 %), and the anchor's last day is soft; the anchor *date* is unambiguous |
| per-step random-walk innovation | sd 0.130 | intervals must widen; calibration is reliable "one or two weeks ahead" and "increasingly unreliable at longer forecasting horizons" (Funk et al.) |
| persistent per-path weekly growth offset | sd 0.045 | weekly-fit slope SE 0.021, daily-fit weekly-equivalent SE 0.055, and the trend sign has now flipped four times in five runs |
| observation noise | NegBin size 110 (cases) / 85 (deaths) | ≈10 % CV at means of 670 / 365 |
| further harmonisation / consolidation dumps | p = 0.12 per 7 days, LogNormal(median 120, σ_log 0.70) extra cases, backlog CFR 0.55 | the 22 July harmonisation added 272 cases; retrospective single-case additions on 15, 19 and 22 August; **233 Ituri CTE deaths still unallocated**; the soft 22 August will be partly backfilled |
| minority "control takes hold" regime | **p = 0.20** (was 0.15), extra −0.09/week log-growth from +2 | Ituri positivity 30.9 % → 15.9–20.2 % on rising throughput; Ituri's flow −15 %; contacts to follow 24 383 → 19 720; WHO's 21-day growth down to +7.4 %; compassionate ERVEBO and MEURI now deploying, however weak the expected effect |
| minority "renewed expansion / urban seeding" regime | p = 0.11, extra +0.06/week from +2 | two newly affected health zones in the last week (Viadana, Mutwanga); North Kivu accelerating with beds at 95–100 %; Kisangani flagged by WHO as a dissemination hub; IPC rings at 24.6 %; strikes, unpaid providers, machete attacks on teams |
| incident CFR | ψ′ ~ LogNormal(ln 0.545, 0.085), RW sd 0.050/week, drift +0.3 %/week | realised lag-blended ψ′ 0.491–0.593 over the last four weeks; rolling 7-day ψ 0.555–0.561 |
| CFR guard rail | cumulative CFR clipped to [0.43, 0.57] | historical BDBV band 40–54.8 % plus this outbreak's realised 44–48 % cumulative and 33.3–68.6 % provincial |

The dump mixture lifts the *predictive median* slightly above the central path (680 vs 669 at +1) —
intentional: a further consolidation, and backfill of the soft 22 August, are real possibilities the
median should price in.

---

## 4. Uganda — re-introduction forecast

**Anchor 2026-08-16: 20 confirmed cases, 2 confirmed deaths** (WHO additionally counts 1 probable
case and 1 probable death, not forecast here), 18 recoveries, 0 admissions, **0 active contacts**,
831 contacts having completed 21-day follow-up, 3 525 persons tested, 5 465 travellers screened.
Last confirmed case **2026-06-21**; last patient discharged 2026-07-16; **outbreak declared over by
the MoH on 2026-07-28**. WHO report 14 records 31 consecutive days without a confirmed case as of
16 August with all contacts' follow-up complete. Every case-series row from 2026-06-22 to
2026-07-28 shows `new_confirmed_cases = 0`.

There is no ongoing transmission to project. The forecast is a hazard model for *newly reported*
confirmed cases arising from re-importation:

- **Weekly hazard of ≥1 newly confirmed case: median 0.080**, drawn LogNormal(ln 0.080, 0.50) once
  per simulation and held across the four windows (parameter, not observation, uncertainty), then
  converted to each window's length. Calibration: **0 importation-derived confirmations in the
  65 days (9.29 weeks) since Uganda's last confirmed case of 2026-06-21**, against roughly 5–8
  distinct importation events in the six weeks before it; a rule-of-three upper bound on 0 events in
  9.29 weeks is ≈**0.32/week**. The hazard is nudged *down* from the prior run's 0.085 — one more
  case-free week, DRC's caseload no longer growing, and **Mahagi silent since 27 July (26 days at
  the anchor)** — but only slightly, because **Ariwara was still confirming cases on 17 August**,
  Aru on 9 August, and traveller volumes through the monitored crossings rose to 247 670 – 313 381
  per day on 17–20 August with 2.7–3 % screening refusals in North Kivu. WHO (16 Aug) keeps Uganda
  among the countries at "particularly high risk of importation". E[hazard] = 0.091/week;
  95th percentile 0.182/week.
- **Cluster size given an introduction:** 1 (50 %), 2 (20 %), 3 (13 %), 4 (7 %), 5 (4 %), 6 (3 %),
  8 (2 %), 12 (1 %) — matched to Uganda's own realised experience (20 cases from ~6 introductions,
  largest secondary cluster ~6, all extinguished within one generation); E[size] 2.23, with 60 % of
  a cluster confirmed in the introduction window and 40 % in the next (generation interval 15.4 d).
- **Deaths:** Binomial(cases, 0.10) — Uganda's own realised CFR, 2/20.

Result: **median 0 new cases and 0 new deaths at every horizon**, cumulative stuck at 20 / 2; the
90 % upper bound on cumulative cases widens 22 → 23 → 24 → **25**. Cumulative probability that
Uganda reports any newly confirmed case within the four weeks ≈ **35 %**; per-window probability of
≥1 newly confirmed case 13.6 % (+1, a 14-day window), 17.5 %, 12.7 %, 12.8 %.

Two deliberate reporting choices, stated because they are **not** raw Monte-Carlo quantiles:
- **hi90 for weekly-new deaths is floored at 1** at every horizon. The unfloored 95th percentile is
  0, because a death requires both an importation and a fatal outcome (~2 %/week). Reporting 0 would
  read as "impossible", which it is not: one imported severe case would produce one death.
- **hi90 for cumulative deaths is floored at 3.** The raw quantile is 2 at every horizon (a
  zero-width band pinned at the anchor); flooring at 3 states the upside rather than reporting a
  degenerate interval.

Everything else for Uganda is a raw quantile. Integer granularity means the weekly-new bands cannot
widen with the horizon (0–2 cases, 0–1 deaths) even though the underlying uncertainty does; **the
cumulative case rows are where the widening is visible** (90 % width 2 → 3 → 4 → 5).

---

## 5. Results

### DRC — anchor 2026-08-22: 5 514 confirmed cases, 2 642 confirmed deaths

| horizon | date | days | new cases (50 % / 90 %) | cum cases (90 %) | new deaths (50 % / 90 %) | cum deaths (90 %) | implied CFR |
|---|---|---|---|---|---|---|---|
| +1 | 2026-08-30 | 8 | **680** (608–762 / 518–914) | **6 194** (6 032–6 428) | **371** (328–421 / 274–511) | **3 013** (2 916–3 153) | 48.6 % |
| +2 | 2026-09-06 | 7 | **600** (515–699 / 414–879) | **6 794** (6 500–7 221) | **328** (280–385 / 223–489) | **3 341** (3 169–3 596) | 49.2 % |
| +3 | 2026-09-13 | 7 | **599** (495–726 / 375–957) | **7 393** (6 932–8 085) | **330** (271–401 / 204–533) | **3 671** (3 404–4 076) | 49.7 % |
| +4 | 2026-09-20 | 7 | **598** (474–752 / 339–1 042) | **7 991** (7 325–9 036) | **330** (261–417 / 185–580) | **4 001** (3 622–4 601) | 50.1 % |

Implied median daily rates: 85.0, 85.7, 85.6, 85.4 confirmed cases/day (from 83.0 at the anchor),
and 46.4, 46.9, 47.1, 47.1 confirmed deaths/day. The **+1 `new` row covers 8 days** — do not read
it as a weekly rate.

### Uganda — anchor 2026-08-16: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| horizon | date | days | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) |
|---|---|---|---|---|---|---|
| +1 | 2026-08-30 | 14 | **0** (0–2) | **20** (20–22) | **0** (0–1) | **2** (2–3) |
| +2 | 2026-09-06 | 7 | **0** (0–2) | **20** (20–23) | **0** (0–1) | **2** (2–3) |
| +3 | 2026-09-13 | 7 | **0** (0–2) | **20** (20–24) | **0** (0–1) | **2** (2–3) |
| +4 | 2026-09-20 | 7 | **0** (0–2) | **20** (20–25) | **0** (0–1) | **2** (2–3) |

### Change against the 2026-08-18 run on the three overlapping horizons

| horizon date | metric | 08-18 run median (90 %) | this run median (90 %) | Δ median |
|---|---|---|---|---|
| 2026-08-30 | cum cases | 6 487 (6 111–7 037) | **6 194** (6 032–6 428) | **−293** |
| 2026-09-06 | cum cases | 7 263 (6 662–8 163) | **6 794** (6 500–7 221) | **−469** |
| 2026-09-13 | cum cases | 8 068 (7 189–9 444) | **7 393** (6 932–8 085) | **−675** |
| 2026-08-30 | cum deaths | 3 164 (2 943–3 495) | **3 013** (2 916–3 153) | **−151** |
| 2026-09-06 | cum deaths | 3 591 (3 244–4 125) | **3 341** (3 169–3 596) | **−250** |
| 2026-09-13 | cum deaths | 4 036 (3 535–4 838) | **3 671** (3 404–4 076) | **−365** |

The revision is driven almost entirely by the *level* (λ₀ 94.5 → 83.0 cases/day), not by the growth
assumption: the prior run's λ₀ was estimated on the 9–15 August spike week, which the following week
did not sustain.

---

## 6. Key assumptions, and where the data were too thin

1. **The label-scramble repair (§1.3 d) is load-bearing.** Without it the case series falls from
   5 375 to 2 606 on 21 August and there is no 22 August case count at all. Every replacement value
   is an INSP situation-report figure quoted in `spread_summary.json`, and the corrected series
   interpolates the clean GitHub mirror (5 375 / 2 557 on 20 August, asserted) monotonically.
2. **The current week is nowcast, not observed.** Six of seven days are in hand and the correction
   is a day-of-week index estimated on 23 days with only 3–4 observations per weekday. If Sunday is
   in truth an *average* day rather than a low one, the week ending 23 August is 575 rather than 563
   and the fitted growth is a little higher; that possibility is inside the interval, not the median.
3. **The plateau read is a plateau, not a decline.** Both slope estimates straddle 1 and the central
   path grows at 1.2 %/week before damping. A flat-incidence counterfactual sits only 2.3 % below my
   +4 median and inside the 50 % band, so the trend assumption carries very little of the forecast.
   **No turning point is imposed on the median**; a 20 %-probability "control takes hold" regime
   carries the turn in the lower tail.
4. **Deaths are modelled off cases, not independently.** If case *ascertainment* changes faster than
   case *incidence* — plausible while Ituri's positivity is falling and proximity laboratories are
   being installed — reported cases and reported deaths would move apart and the implied CFR would
   drift outside my band's centre. The [0.43, 0.57] guard rail keeps paths coherent but cannot rule
   the scenario out.
5. **Reported-count risk cuts both ways for the response failures.** Strikes, unpaid providers and
   attacks on teams raise true transmission but can *suppress* reported confirmations (five or six
   Haut-Uélé control points transmitted nothing for six consecutive days; Haut-Uélé sent no alert
   data at all on 19 August; Ituri analysed only 173 samples on 22 August). This is why the lower
   tail is not narrow despite a flat median, and why the median is set slightly above the raw 7-day
   mean.
6. **No pharmaceutical intervention is modelled as bending the curve inside four weeks.** ERVEBO is
   a Zaire-ebolavirus vaccine that WHO's own guidance says should not be used programmatically for
   BDBV; the 2 000 compassionate doses and the 16 520 that arrived on 21 August are going to the
   low-incidence periphery. Real BDBV vaccines are in Phase I. Therapeutics remain in trials.
7. **Confirmed-only basis understates the true burden.** Suspected cases have no cumulative
   structure and suspected deaths stop at 2026-07-11, so probable mortality cannot be tracked.
   Nothing here forecasts true infections; a separate repository product covers under-reporting, and
   no ascertainment multiplier is applied.
8. **Data too thin for a defensible separate forecast — carried only inside the DRC national
   total:**
   - **Bas Uélé** (2 cases, 1 death, 2 of 11 health zones after Viadana on 18 August; contact
     follow-up 51–60 %; a provisional tent at Buta with no water connection and no ambulance; the
     index household's decontamination still blocked by family resistance on 22 August) — a
     provincial forecast would be pure noise, but it is the clearest single signal of continuing
     diffusion.
   - **Tshopo** (15 cases, 7 deaths, +1 by retrospective harmonisation on 19 August, 12–14 beds, IPC
     scorecard scores of 11.6–12.9 % at implicated Kisangani facilities, 22 of 200 required
     motorcycles, no safe blood, IPC blocked at Bafwasende for security) — its numbers are as much a
     reporting artifact as an epidemiological signal, yet WHO names it the outbreak's largest
     onward-dissemination risk.
   - **Haut-Uélé** (173 cases, 77 deaths; +1 by reconciliation on 22 August; contact follow-up
     collapsing to 56.6 %; no alert data at all on 19 August; six control points on strike; beds at
     Isiro 120 % and Wamba 140 % of capacity) — unforecastable separately.
   - **South Kivu** (3 cases, closed; last confirmed case 29 May, i.e. 85 days silent at the
     anchor, although INSP's own day-count printed "68 days" on 17 August — an internal
     inconsistency carried over from earlier runs; the province still reports alerts and
     hospitalises suspected cases).
9. **Uganda's hazard is weakly identified** (0 events in 9.3 weeks). The lognormal on the hazard is
   an honest statement of that; the bands are modest but non-degenerate, and two upper bounds are
   explicit floors rather than quantiles (§4).
10. **Missing sitrep days** (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29) were handled
    by linear interpolation of the cumulative for the weekly aggregation. **None falls inside the
    fitting window 2026-07-19 – 2026-08-22**, and the day-of-week index uses only consecutive
    reported pairs, so nothing is interpolated into the level or growth estimates.
11. **Data-quality note, again not used:** `national_suspected_cases_under_investigation`
    (13 393–14 673 in early August) reproduces the *contacts seen* figures in `npi_summary.json` for
    those days. The column is mislabelled and is not a suspected-case count; it is excluded
    everywhere.
12. **What this forecast is not.** It forecasts reported confirmed *counts* only — not curve-shape
    change, not cross-border spillover, and not under-ascertainment.

---

## 7. Scoring the four prior runs against outturn

All comparisons use only dates present in the repository (the series ends 2026-08-22, so the
2026-08-23 horizons cannot be scored exactly; the 22 August observation is quoted instead and is a
lower bound on the 23 August outturn — adding the Sunday day-of-week expectation of ≈72 cases /
≈40 deaths gives an estimate of ≈5 586 / ≈2 682 for 23 August).

| Run | horizon | date | predicted cum cases (50 % / 90 %) | observed | verdict |
|---|---|---|---|---|---|
| 2026-07-28 | +2 | 2026-08-09 | 4 729 (4 538–4 977 / 4 292–5 395) | **4 381** | below lo50, inside 90 % — **too high** |
| 2026-07-28 | +3 | 2026-08-16 | 5 521 (5 188–5 972 / 4 773–6 746) | **5 021** | below lo50, inside 90 % — **too high** |
| 2026-08-04 | +1 | 2026-08-09 | 4 336 (4 269–4 417 / 4 188–4 578) | **4 381** | inside 50 % — **good** |
| 2026-08-04 | +2 | 2026-08-16 | 4 843 (4 727–5 008 / 4 570–5 274) | **5 021** | inside 50 %, upper half — **good, drifting low** |
| 2026-08-11 | +1 | 2026-08-16 | 4 934 (4 849–5 033 / 4 743–5 207) | **5 021** | inside 50 % — **good** |
| 2026-08-18 | +1 | 2026-08-23 | 5 745 (5 654–5 849 / 5 542–6 039) | 5 514 on 22 Aug (≈5 586 est.) | below lo50, just inside lo90 — **too high** |

Deaths behaved the same way (2026-08-11 +1: 2 284, 50 % 2 235–2 344, against 2 378 observed —
slightly low; 2026-08-18 +1: 2 759, 50 % 2 706–2 822, against ≈2 682 estimated for 23 August —
too high). **Every scored horizon landed inside the 90 % band**, so the widths look approximately
right; the *direction* of error keeps alternating — too high (07-28), too low (08-04, 08-11), too
high (08-18) — which is the signature of chasing the latest weekly ratio on a noisy plateau. This
run therefore blends the weekly and daily slope estimates by inverse variance, damps the result, and
leans the level on a regression fit rather than on a short trailing mean.

---

## 8. Self-check (all executed in the script, which exits non-zero on failure)

- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers. **PASS**
- 50 % and 90 % widths non-decreasing with the horizon for every country × metric × type.
  **PASS** — DRC cases new 90 % width 396 → 465 → 582 → 703; cumulative 396 → 721 → 1 153 → 1 711;
  deaths new 237 → 266 → 329 → 395; cumulative 237 → 427 → 672 → 979. Uganda's weekly-new bands are
  flat at integer granularity (documented in §4); its cumulative case width widens 2 → 3 → 4 → 5.
- `cumulative median = anchor + cumsum(new medians)` exactly, for both metrics and both countries;
  `cumulative ≥ anchor` on every bound. **PASS**
- Implied cumulative CFR on the DRC median path 48.6 %, 49.2 %, 49.7 %, 50.1 % — inside the
  [43 %, 57 %] guard rail, inside the historical BDBV band of 40 %–54.8 %, and continuing the
  observed upward path from 47.9 %. **PASS**
- 16 rows per country, 32 total; header identical to the specification. **PASS**
- Anchor arithmetic: INSP N°0100's provincial cases sum exactly to 5 514 (its provincial deaths sum
  to 2 641, one short, from stale Tshopo/Bas Uélé snapshots — documented in §1.4); INSP N°093's
  provincial cases and deaths sum exactly to 4 945 / 2 325; the GitHub mirror's own latest values
  (2026-08-20 = 5 375 / 2 557) are reproduced by the repaired series; Africa CDC No. 83's continental
  totals 4 314 / 1 962 equal DRC 4 294 / 1 960 plus Uganda 20 / 2; every horizon date is a Sunday on
  or after `forecast_date`; the reconstructed daily series is monotone in both metrics. **PASS**
