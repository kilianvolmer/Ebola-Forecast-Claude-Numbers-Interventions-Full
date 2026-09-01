# Numbers forecast — 2026 Bundibugyo virus disease (BDBV) outbreak, DR Congo (+ Uganda)

**forecast_date 2026-09-01** (Tuesday, from the run context)
**Output** `forecasts/numbers/2026-09-01_full.csv` — 32 rows (16 per country)
**Script** `forecasts/numbers/2026-09-01_numbers_model.py` (seed 20260901, 400 000 Monte-Carlo draws;
prints the whole derivation, scores the five prior runs against outturn, and runs the self-check at
the end, exiting non-zero on failure)
**Prior runs** `forecasts/numbers/2026-07-28_full.csv`, `2026-08-04_full.csv`, `2026-08-11_full.csv`,
`2026-08-18_full.csv`, `2026-08-25_full.csv` and `reasoning/2026-08-25_numbers-forecast-full.md` —
used as a prior and scored against outturn in §7, **not** copied.

Basis: **reported laboratory-CONFIRMED** cumulative cases and confirmed deaths. Suspected and
probable cases are excluded throughout: INSP reports suspected cases separately, the
`national_cumulative_suspected_cases` column oscillates with no cumulative structure and stops on
2026-08-04, and `national_cumulative_suspected_deaths` stops on 2026-07-11, so neither is usable as
a level.

**Headline change against the 2026-08-25 run: the anchor week is complete and the curve has turned
down for a second consecutive week.** 640 → 563 → 516 confirmed cases per week, on rising laboratory
throughput and falling positivity. The median path now declines rather than plateaus.

---

## 1. Sources

### 1.1 Outbreak figures — all in-repo, nothing taken from the web

| File | Content used | Latest usable date |
|---|---|---|
| `data/processed/DRC_numerical_data_daily.csv` | daily national cumulative confirmed cases / confirmed deaths / recoveries | 2026-08-28 clean (5 945 / 2 862); 2026-08-29/30 present but label-scrambled — see §1.3(d) |
| `data/processed/DRC_numerical_data_daily_metadata.json` | provenance of every column: the GitHub-processed per-indicator CSVs of `INRB-UMIE/BDBV2026-Data` (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`, **GitHub series latest 2026-08-28 = 5 945 / 2 862 / 1 327**, asserted in the script) plus the INSP-post fallbacks for the days the GitHub mirror had not yet published: **N°101** `https://insp.cd/sitrep-n101-mvebdb-23-08-2026/`, **N°105** `https://insp.cd/sitrep-n105-mvebdb-27-08-2026/`, **N°107** `https://insp.cd/sitrep-n107-mvebdb-29-08-2026/`, **N°108** `https://insp.cd/sitrep-n108-mvebdb-30-08-2026/` (PDF `https://insp.cd/wp-content/uploads/2026/08/SitRep_MVEBDB_108_30_08_2026.pdf`) | 2026-08-30 |
| `data/spread-summaries/spread_summary.json` | INSP SitReps **N°101–N°108** quoted verbatim (national and provincial cumulative counts, daily new confirmations, community-vs-CTE death split, affected health zones/provinces); Africa CDC executive briefs to the data of **2026-08-28**; WHO weekly external situation report 14 (data as of 2026-08-16) | report dates to **2026-08-31** |
| `data/context-summaries/context_summary.json` | laboratory throughput and positivity by province and day, contact follow-up, alerts, treatment-centre occupancy, non-payment strikes, security incidents, community refusals, WHO risk assessment | to 2026-08-31 |
| `data/npi-summaries/npi_summary.json` | alerts and verification, contact follow-up, IPC rings and decontamination, safe burials, points of entry, community engagement | to 2026-08-31 |
| `data/pharma-summaries/pharma_summary.json` | bed capacity and occupancy, PARTNERS / EBO-PEP / MEURI trials, **ERVEBO compassionate deployment (first doses actually given 26–27 August)**, BDBV vaccine pipeline | to 2026-08-31 |
| `data/*-summaries/screened_reports.json` | screening log — newest screened documents are the INSP reports of **2026-08-29 and 2026-08-30** and the Africa CDC briefs of 2026-08-25 to 2026-08-28, all screened 2026-09-01 | 2026-09-01 |
| `data/processed/uganda/numerical_data_uganda_cases.csv` | Uganda daily new / cumulative confirmed cases | 2026-07-28 (20 cumulative; last new case 2026-06-21) |
| `data/processed/uganda/numerical_data_uganda_numerical_values.csv` | Uganda snapshot: cumulative deaths 2, recoveries 18, current admissions 0, active contacts 0, 821/831 contacts completed 21-day follow-up, 3 525 persons tested, 5 465 travellers screened | 2026-07-28 |
| `data/processed/uganda/numerical_data_uganda_metadata.json` | dashboard as-of 2026-07-28, "Updated 35 days ago" | 2026-07-28 |

No current-outbreak figure was taken from the web. Where web and repository could have disagreed,
the repository governs; within the repository, INSP (the national MoH institute) governs over
Africa CDC and WHO as aggregators — see §1.4.

### 1.2 Method and parameters taken from the literature (web) — cited, re-verified this run

| Item | Value | Source (re-fetched 2026-09-01) |
|---|---|---|
| Serial interval (used as generation interval), **symptom-onset-to-death** | **15.4 d (95 % CI 13.2–17.5)**; **9.3 d (8.5–10.1)** | Nash RK et al., *Ebola virus disease mathematical models and epidemiological parameters: a systematic review*, Lancet Infect Dis 2024 — https://pubmed.ncbi.nlm.nih.gov/39127058/ ; https://www.thelancet.com/article/S1473-3099(24)00374-8/abstract (1 280 parameters, 295 models, 522 papers) |
| Model structure: semi-mechanistic SEIR with a **daily Gaussian random walk on transmission** and an over-dispersed observation model; **"Calibration of forecasts from the semi-mechanistic model were good for a maximum of one or two weeks, but deteriorated rapidly at longer forecasting horizons"** (miscalibration emerging at three weeks, poor at four) | structure + the mandate that intervals widen fast with the horizon | Funk S, Camacho A, Kucharski AJ, Lowe R, Eggo RM, Edmunds WJ, PLOS Comput Biol 2019;15(2):e1006785 — https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1006785 |
| **Damped trend**: "In practice, the damping factor is rarely less than 0.8 … we usually restrict the damping factor to a minimum of 0.8 and a maximum of 0.98" | φ = **0.85** on the weekly log-growth | Gardner ES Jr & McKenzie E, *Forecasting trends in time series*, Management Science 1985; range convention re-verified at https://ming-zhao.github.io/Business-Analytics/html/docs/time_series/exponential_smooth.html (the equivalent §8.2 of Hyndman & Athanasopoulos, https://otexts.com/fpp3/holt.html, again did not render for the fetch tool) |
| r → R with a gamma generation interval: Euler–Lotka `R = (1 + r σ²/µ)^(µ²/σ²)` | R_eff **diagnostic only** (§3.5) | Wallinga J & Lipsitch M, Proc R Soc B 2007;274(1609):599–604 — https://pmc.ncbi.nlm.nih.gov/articles/PMC1766383/ ; gamma specialisation from Park SW, Champredon D, Weitz JS, Dushoff J, *Epidemics* 2019 — https://pubmed.ncbi.nlm.nih.gov/30799184/ |
| Historical BDBV CFR sanity band **40 %–54.8 %** — Uganda 2007–08 Bundibugyo District **40 %** ("Of the 43 cases confirmed from acute-phase samples, 17 deaths occurred, for a proportion of 40%"); DRC Isiro 2012 **54.8 %** (62 cases: 36 confirmed, 21 probable, 5 suspect; 34 deaths; **50.0 %** among ETC patients) | sanity band on the CFR only — **not** used to set this outbreak's CFR, which is estimated from its own data | MacNeil A et al., Emerg Infect Dis 2010;16(12):1969–72 — https://pmc.ncbi.nlm.nih.gov/articles/PMC3294552/ ; Kratz T et al., PLOS ONE 2015;10(6):e0129333 — https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0129333 |
| **rVSV-ZEBOV (ERVEBO) cross-protection against BDBV is not established** — only cross-reactive *binding* antibodies have been shown, at ~3× lower titre than homologous | the ERVEBO doses now actually being administered in DRC (§3.6) are **not** treated as an intervention that bends the reported-case curve inside four weeks | Emerg Infect Dis 2026;32(8), *Antibodies Cross-Reactive with Bundibugyo Virus in Ferrets Vaccinated with Ebola Virus Vaccine* — https://wwwnc.cdc.gov/eid/article/32/8/26-0948_article . Independently corroborated **in-repo** by WHO (data as of 2026-08-16, `pharma_summary.json`): ERVEBO "should not be used programmatically for Bundibugyo virus disease, as available evidence is insufficient to establish meaningful cross-protection". |

### 1.3 Data repairs, all forced by the repository itself and all asserted in the script

The scraped CSV cannot be used as-is. Every repair is reconciled against
`data/spread-summaries/spread_summary.json`, which quotes the INSP situation-report numbers by
reporting day. Repairs (a)–(c) are carried over from the 2026-08-25 run; (d) is this run's.

**(a) The 2026-08-06 row is a mis-parse — dropped.** `DRC,2026-08-06,5,53,3,4,,2,` on a day when the
cumulative was above 4 000; `insp_gap_fallbacks` shows it was scraped from INSP N°084's header grid —
"5" is the count of affected provinces and "53" the count of affected health zones.

**(b) The row labelled 2026-08-08 carries the 2026-08-07 reporting day — re-dated.** Its
`4209 / 1916 / 828` are attributed by `spread_summary.json` to INSP N°085 for the reporting day of
7 August 2026. 8 August is 4 294 / 1 960 (INSP N°086 / Africa CDC No. 83).

**(c) 2026-08-12/13/14: deaths and recoveries are swapped in the scrape.** `4665, 634, 2184`,
`4727, 749, 2214`, `4843, 777, 2272` — the values 2 184 / 2 214 / 2 272 are the national confirmed
**deaths** quoted verbatim for INSP N°090/091/092.

**(d) NEW THIS RUN — the INSP-post fallbacks for 23, 27, 29 and 30 August mis-assign their labels.**
`insp_fallback` / `insp_gap_fallbacks` scraped only two indicators from each post grid and attached
the wrong names:

```
CSV / metadata as scraped                      true reading (INSP sitrep, via spread_summary.json)
2026-08-23  "cases" 2680, "recovered" 1215  ->  DEATHS 2680, recoveries 1215 (N°101); CASES 5584 absent
2026-08-27  "cases" 2824, "recovered" 1318  ->  DEATHS 2824, recoveries 1318 (N°105); CASES 5863 absent
2026-08-29  "cases" 2911, "recovered" 1366  ->  DEATHS 2911, recoveries 1366 (N°107); CASES 6041 absent
2026-08-30  "cases"   39, "recovered" 6100  ->  CASES 6100 (N°108); the "39" is the DAY'S confirmed
                                                deaths (19 community + 20 intra-CTE), not a cumulative
```

Left uncorrected, the case series would read 5 945 on 28 August and **39** on 30 August, and the
anchor would not exist. The corrected values are exactly the INSP cumulative totals quoted in
`spread_summary.json` for N°101–N°108, and they interpolate the clean GitHub mirror
(5 945 / 2 862 on 28 August, asserted) monotonically.

**(e) Gap fills, every value quoted verbatim from `spread_summary.json`:** 5 Aug **4 053 / 1 850**
(N°083), 6 Aug **4 120 / 1 887** (N°084), 7 Aug **4 209 / 1 916** (N°085), 8 Aug **4 294 / 1 960**
(N°086), 16 Aug **5 021 / 2 378** (N°094), 18 Aug **5 208 / 2 476** (N°096), 21 Aug
**5 458 / 2 606** (N°099), 22 Aug **5 514 / 2 642** (N°0100), 23 Aug **5 584 / 2 680** (N°101),
27 Aug **5 863 / 2 824** (N°105), 29 Aug **6 041 / 2 911** (N°107), 30 Aug **6 100 / 2 950** (N°108).

The reconstructed daily series is complete and strictly monotone for **2026-08-02 … 2026-08-30**:

```
reporting day  cum cases  new   cum deaths  new       source
2026-08-02        3802      -       1707      -   INSP N°080 / WHO report 12 (as of 2 Aug)
2026-08-03        3874     72       1751     44   INSP N°081
2026-08-04        3973     99       1801     50   INSP N°082
2026-08-05        4053     80       1850     49   INSP N°083 (gap fill)
2026-08-06        4120     67       1887     37   INSP N°084 (gap fill; repairs a+e)
2026-08-07        4209     89       1916     29   INSP N°085 (repair b)
2026-08-08        4294     85       1960     44   INSP N°086 / AfricaCDC No.83 (gap fill)
2026-08-09        4381     87       2011     51   INSP N°087   <- week ending, Sunday
2026-08-10        4449     68       2061     50   INSP N°088
2026-08-11        4566    117       2128     67   INSP N°089
2026-08-12        4665     99       2184     56   INSP N°090  (repair c)
2026-08-13        4727     62       2214     30   INSP N°091  (repair c)
2026-08-14        4843    116       2272     58   INSP N°092  (repair c)
2026-08-15        4945    102       2325     53   INSP N°093
2026-08-16        5021     76       2378     53   INSP N°094 / AfricaCDC No.91 / WHO 14  <- Sunday
2026-08-17        5105     84       2420     42   INSP N°095
2026-08-18        5208    103       2476     56   INSP N°096  (Viadana, Bas Uele, newly affected)
2026-08-19        5290     82       2516     40   INSP N°097  (81 new + 1 retrospective Tshopo case)
2026-08-20        5375     85       2557     41   INSP N°098
2026-08-21        5458     83       2606     49   INSP N°099  (Mutwanga, N. Kivu, newly affected)
2026-08-22        5514     56       2642     36   INSP N°0100 (55 new + 1 reconciled Haut-Uele case)
2026-08-23        5584     70       2680     38   INSP N°101   <- Sunday
2026-08-24        5656     72       2715     35   INSP N°102  (Ganga, Bas Uele, newly affected)
2026-08-25        5713     57       2744     29   INSP N°103  (see §1.4 — mirror prints 2 755)
2026-08-26        5794     81       2786     42   INSP N°104  (Biena + Manguredjipa, N. Kivu, new)
2026-08-27        5863     69       2824     38   INSP N°105
2026-08-28        5945     82       2862     38   INSP N°106
2026-08-29        6041     96       2911     49   INSP N°107
2026-08-30        6100     59       2950     39   INSP N°108   <- ANCHOR, Sunday
```

### 1.4 Source agreement at the anchor, and two reconciliations

**(i) The provincial tables sum to the national anchor.** INSP N°108's provincial cumulatives
(quoted in `spread_summary.json`) sum **exactly** to the national case anchor — asserted in the
script — and the same holds for N°101 at the start of the anchor week:

```
province      cases 23 Aug  deaths     cases 30 Aug  deaths   cum CFR 30 Aug
Ituri              4655       2088          5016      2274      45.3 %
North Kivu          728        498           836       566      67.7 %
Haut-Uele           181         84           222        97      43.7 %
Tshopo               15          7            19         8      42.1 %  (deaths quoted to 27 Aug)
South Kivu            3          1             3         1      33.3 %  (closed; last case 29 May)
Bas Uele              2          1             4         3      75.0 %
TOTAL              5584       2679          6100      2949
national           5584       2680          6100      2950
```

Provincial **deaths** sum to 2 949 against the national 2 950. As in the previous two runs this is a
stale-snapshot artifact, not a data error: Tshopo's death count is last quoted for 27 August. It is
documented, not repaired, and the national total is used.

**(ii) One genuine source disagreement, reconciled.** The GitHub mirror prints **2 755** confirmed
deaths for 2026-08-25; INSP N°103's own narrative gives **2 744**. Both sources agree on 2 715
(24 Aug) and 2 786 (26 Aug), and only 2 744 satisfies the day counts INSP itself reports:
2 715 + (11 community + 18 intra-CTE) = 2 744, and 2 744 + (35 + 7) = 2 786. The INSP chain is used;
the 11-unit gap is inside the week and does not touch the anchor. The script asserts both identities.

Note also that INSP N°103's key-messages box repeated the previous day's totals (5 656 / 2 715) while
its tables carried 5 713 / 2 744 — `spread_summary.json` flags this explicitly, and the tables are used.

---

## 2. Frame

**Affected countries.** **DRC has ongoing transmission** — last confirmed case 2026-08-30, six
affected provinces (Ituri, North Kivu, Haut-Uélé, Tshopo, South Kivu, Bas Uélé) and **60 of 151
health zones (39.7 %)**, up from 57 a week earlier: **Ganga (Bas Uélé) newly affected 24 August** and
**Biena and Manguredjipa (both North Kivu) newly affected 26 August**. 246 of 3 104 health areas.

**Uganda's outbreak was declared over by its Ministry of Health on 2026-07-28** (Africa CDC executive
brief No. 71, reporting date 2026-07-27, published 28 July); WHO report 14 (data as of 2026-08-16)
records 31 consecutive days without a confirmed case since the last patient's discharge on
2026-07-16, all identified contacts having completed follow-up with none under active monitoring.
Under a strict reading of "active/ongoing transmission" Uganda drops out. I nevertheless keep
Uganda's 16 rows, **re-framed as a re-introduction/importation forecast**, because (a) the task names
it, (b) it preserves comparability with the five prior runs and downstream consumers, and (c) WHO
keeps Uganda among the countries at "particularly high risk of importation … given geographic
proximity, established cross-border population movements and connectivity along major mobility
corridors" (16 Aug, with South Sudan and the Central African Republic). **Uganda's rows must be read
as "probability that Uganda reports newly confirmed BDBV cases at all", not as an ongoing epidemic
curve.** Excluded: the imported case in France (notified 24 June, recovered 4 July, episode recorded
as **ended** after 42 case-free days in WHO's report of 16 August) and the US humanitarian worker
medevacuated to Frankfurt (reported by WHO for the week to 12 July) — imported, no local
transmission, and Germany does not appear in WHO's country summary table.

**Reporting week-ending = Sunday — verified, not assumed.** WHO's weekly external situation reports
carry data "as of" 19 Jul, 26 Jul (report 11), 2 Aug (report 12) and 16 Aug 2026 (report 14) — all
Sundays; the script asserts `weekday() == 6` on each, on the DRC anchor date, and on every horizon
date. (No WHO weekly report 15 or 16 is in the repository; the DRC series after 16 August rests on
INSP dailies and Africa CDC briefs.)

**Anchors and horizons**

| Country | anchor_date | anchor cases | anchor deaths | +1 | +2 | +3 | +4 |
|---|---|---|---|---|---|---|---|
| DRC | **2026-08-30** | **6 100** | **2 950** | 2026-09-06 (7 d) | 2026-09-13 (14 d) | 2026-09-20 (21 d) | 2026-09-27 (28 d) |
| Uganda | **2026-08-16** | **20** | **2** | 2026-09-06 (21 d) | 2026-09-13 (28 d) | 2026-09-20 (35 d) | 2026-09-27 (42 d) |

`+0` is the anchor date, so **cumulative = anchor + running sum of the weekly-new medians, exactly**
(enforced and asserted).

**The DRC anchor is itself a Sunday week-ending** — the first time in this forecast series. Every
DRC `new` row therefore covers exactly 7 days and is directly comparable with the observed weekly
series, and **there is no right-truncation to nowcast away**: the 2026-08-25 run had to reconstruct
a six-of-seven-day week with a day-of-week index. Its nowcast of 563 cases / 302 deaths for the week
ending 23 August turned out exactly right.

**Uganda's anchor date.** The MoH dashboard has not refreshed since 2026-07-28 ("Updated 35 days
ago"). Its 20 / 2 is corroborated *unchanged* on 2026-08-08 by Africa CDC brief No. 83, whose
continental totals of **4 314 confirmed cases and 1 962 deaths** = DRC 4 294 / 1 960 plus Uganda
20 / 2 (arithmetic asserted in the script), and then affirmed by **WHO report 14 on 2026-08-16**
— the last date on which the repository explicitly states Uganda's confirmed case and death totals.
The anchor stays at 2026-08-16, as in the previous run. Africa CDC's continental health-worker
indicators for **25–28 August** still record "four in Uganda" and no Ugandan health-worker death, and
no summary in the repository reports any new Ugandan case, so the case-free run is unbroken to the
data horizon. At `forecast_date` Uganda has **72 consecutive case-free days (10.29 weeks)** since
2026-06-21. The **+1 `new` row spans 21 days** for Uganda; +2…+4 are 7 days each.

---

## 3. DRC — reading the dynamics

### 3.1 Reporting artifacts this week: fewer than usual, and none that fakes the turn

*No truncation.* The anchor week (Mon 24 – Sun 30 Aug) is fully observed. The day-of-week index
estimated on the 28 consecutive reported days 3–30 August is still uneven —
Mon 0.902, Tue 1.145, Wed 1.042, Thu 0.862, Fri 1.127, Sat 1.033, **Sun 0.889** (grand mean
82.1/day) — and 30 August, a Sunday, is a soft 59 confirmations. That depresses the anchor's last
*day* but not the anchor *week*, which is what the level is estimated on (§3.3).

*No backlog dump.* Nothing in the repository reports a national retrospective addition in the
anchor week. The one visible consolidation problem is intra-provincial: Ituri's treatment-centre
deaths "to be allocated" by health zone rose from 233 (22 Aug) to **280** (25 Aug). That is a
within-province allocation issue, not a national-total one — but it shows the consolidation
machinery is still running, which is why a 12 %/week dump mixture is retained (§3.8).

*Reported-count suppression is real and cuts the other way.* Nine bodies could not be swabbed in
Ituri on 30 August because of community resistance; **20 refusals of isolation** were listed among
Ituri's community challenges the same day; the Avakubi point of control was non-functional for
security reasons on 26–28 and 30 August and only **1 of Ituri's 11 strategic crossings (9.09 %)**
operated without interruption on every day of the week; five or six Haut-Uélé points of control
transmitted nothing (a strike of unremunerated providers through 26 August, then simply "no data"),
and Haut-Uélé's point-of-entry reporting completeness collapsed to **36 % (4 of 11)** on 30 August;
South Kivu transmitted nothing at all on 30 August. Each of these removes reported confirmations
without removing infections. This is why the lower tail is not narrow despite a declining median.

*Small retrospective additions continue:* +1 Tshopo case on 19 August by harmonisation, +1 Haut-Uélé
case on 22 August by data correction — both before the anchor week; none reported inside it.

### 3.2 Weekly reported-new series

```
week ending    cases  deaths   adj.cases  adj.deaths   ratio    psi
2026-07-19       460     248        460         248      -     0.539
2026-07-26       839     470        567         296    1.233   0.522
2026-08-02       540     270        540         270    0.952   0.500
2026-08-09       579     304        579         304    1.072   0.525
2026-08-16       640     367        640         367    1.105   0.573
2026-08-23       563     302        563         302    0.880   0.536
2026-08-30       516     270        516         270    0.917   0.523
adj = WHO report 11's 272 retrospective cases / 174 retrospective deaths (the 22 July DHIS2
      harmonisation of the Ituri and North Kivu provincial databases) removed from the week
      ending 2026-07-26 only
```

The 22 July harmonisation remains a one-off: WHO reports 12 and 14 flag no retrospective component
for the five weeks since. The adjustment is unchanged from the four previous runs. (A coding note
for anyone re-deriving this: the adjustment belongs to the week **ending 26 July**, index 1 of the
differenced series, not index 2 — the script now locates it by date and asserts the result.)

### 3.3 Where the level is now — seven reconciled reads, all advanced to the anchor date

A trailing mean is centred on the middle of its own window, so on a falling curve it overstates the
*instantaneous* rate at the anchor. Each read below is therefore advanced to 2026-08-30 at the
fitted trend of −0.038/week (§3.4):

| Construction | centre | raw cases/day | at 2026-08-30 |
|---|---|---|---|
| last 3 days, 28–30 Aug | −1.0 d | 79.00 | 78.59 |
| last 4 days, 27–30 Aug | −1.5 d | 76.50 | 75.88 |
| last 7 days, 24–30 Aug | −3.0 d | 73.71 | **72.52** |
| last 14 days, 17–30 Aug | −6.5 d | 77.07 | 74.40 |
| last 21 days, 10–30 Aug | −10.0 d | 81.86 | 77.53 |
| daily log-linear fit evaluated at 30 Aug | — | — | **69.34** |

**Central level adopted: λ₀ = 72.5 confirmed cases/day**, instantaneous at the anchor — the
trend-advanced 7-day read, sitting between it and the (steeper) regression read. The 21-day read is
inflated by the 9–16 August spike week and is used only to keep the level off the trailing week
alone. Note that λ₀ has fallen 83.0 → 72.5 since the last run, a −13 % revision of the level.

Bottom-up provincial recomposition, 23 Aug → 30 Aug (7 days; both endpoints asserted to sum exactly
to the national totals):

```
province      23 Aug -> 30 Aug   +7d   /day    prev wk /day   direction     cum CFR
Ituri           4655     5016   +361   51.57       56.86      SLOWING -9.3 %   45.3 %
North Kivu       728      836   +108   15.43       17.29      SLOWING -10.8 %  67.7 %
Haut-Uele        181      222    +41    5.86        6.00      flat             43.7 %
Tshopo            15       19     +4    0.57        0.00      rising from zero 42.1 %
South Kivu         3        3     +0    0.00        0.00      closed, 93 d silent
Bas Uele           2        4     +2    0.29        0.14      2 -> 3 zones     75.0 %
TOTAL           5584     6100   +516   73.71       80.43      SLOWING -8.3 %   48.4 %
```

**The deceleration is now broad, not just Ituri.** Last week Ituri was slowing while North Kivu was
gaining; this week both are down ~10 %, and North Kivu's share of new confirmations is flat
(20.9 % against 21.5 %). Ituri's share of the cumulative continues to erode, 83.6 % → 82.2 %.

### 3.4 Growth: a genuine two-week decline, damped

Backlog-adjusted weekly levels 567 → 540 → 579 → 640 → **563 → 516**; the last two ratios are
**0.880** and **0.917**. Three fits and their inverse-variance blend:

| Fit | Slope (per week) | SE | Weekly ratio |
|---|---|---|---|
| log-linear on the 5 weekly values, 2 Aug – 30 Aug | −0.01189 | 0.02886 | 0.9882 |
| log-linear on the 21 daily new counts, 10–30 Aug | −0.09994 | 0.05227 | 0.9049 |
| log-linear on the 28 daily new counts, 3–30 Aug | −0.04807 | 0.03204 | 0.9531 |
| **inverse-variance blend of the three** | **−0.03845** | — | **0.9623** |

Rolling 7-day totals tell the same story: **640 (10–16 Aug), 563 (17–23 Aug), 516 (24–30 Aug)**.
The weekly fit is nearly flat only because the 640 spike week sits in the middle of its five points;
the daily fits, with 21 and 28 observations, carry the information the weekly aggregate loses.

**Central path used: weekly log-growth −0.038 (ratio 0.9627), damped with φ = 0.85**
(Gardner & McKenzie; usual range 0.80–0.98) → step ratios **0.9627, 0.9682, 0.9729, 0.9769**.
Integrating λ₀ = 72.5/day over the four 7-day windows gives central increments **498, 479, 461,
445** and a central cumulative path 6 598 → 7 077 → 7 538 → 7 983.

**The blend is deliberately milder than the realised decline.** Both observed weekly ratios (0.880,
0.917) and the 21-day daily fit (0.905) imply a faster fall than the −3.8 %/week I adopt. Two
reasons for the restraint: (i) the trend sign has flipped in four of the five previous runs
(growth → decline → plateau → growth → plateau), and §7 shows the recurring failure mode is a median
that chases the latest weekly ratio; (ii) a decline that is partly *reporting* suppression (§3.1)
would not persist. The steeper fall is carried by the "control takes hold" regime in the lower tail
(§3.8), not by the median. A **flat-incidence counterfactual** (λ held at 72.5) would give 8 130
cumulative cases at +4 against my median of 8 009 — only **1.5 %** higher, and well inside the 50 %
band; the trend assumption therefore carries very little of the forecast, and almost the whole
increment comes from the observed level.

**This is the first run in the series to put a declining median on the DRC case curve.** The data
support it: two consecutive down weeks, a broad-based provincial deceleration, and the
denominator-adjusted laboratory evidence in §3.6. No hard turning point is imposed — the median
declines smoothly and the damping pulls the growth back toward zero, not through it.

### 3.5 R_eff diagnostic (not used to generate the forecast)

Wallinga–Lipsitch Euler–Lotka with the gamma specialisation (Park et al.), gamma generation interval
mean 15.4 d / sd 9.3 d (Nash et al.):

| weekly ratio | basis | R_eff |
|---|---|---|
| 1.105 | w/e 2026-08-16 | 1.24 |
| 0.880 | w/e 2026-08-23 | 0.74 |
| 0.917 | w/e 2026-08-30 | 0.82 |
| 0.988 | weekly fit | 0.97 |
| 0.905 | daily fit (21 d) | 0.80 |
| 0.953 | daily fit (28 d) | 0.90 |
| **0.963** | **central path, step 1** | **0.92** |

Two consecutive weeks with R_eff below 1 on the weekly aggregate, and every fit except the noisy
5-point weekly one now below 1. The central path's 0.92 is the honest, damped read.

### 3.6 Evidence behind the trend sign and the interval width

*Genuinely new evidence for a slowdown (moves the median down, widens the lower tail)*
- **Laboratory positivity keeps falling on stable-to-higher throughput.** Ituri: 25.4 % (16 Aug) →
  18.1, 26.7, 21.1, 18.3, 15.9 % (17–21 Aug) → **14.7 % (25 Aug, 34/231), 34.2 % (26 Aug, 52/152 —
  a low-throughput day), 14.7 % (27 Aug, 43/292), 18.4 % (28 Aug, 66/358), 17.8 % (29 Aug, 61/342),
  14.1 % (30 Aug, 44/311)**. Throughput of ~290–360 samples/day is as high as it has been. North
  Kivu is lower still: 11.9 %, 7.0 %, 6.5 %, 17.8 %, **4.0 %** on 26–30 August on 157–199
  samples/day. Positivity falling while sample volumes hold or rise is a denominator-adjusted
  signal: the fall in confirmations is **not** an artifact of testing capacity.
- **Both major provinces decelerated ~10 %** and together they are 96 % of the cumulative (§3.3).
- **Alerts fell through the week**: 2 026 (26 Aug), 2 033, 2 025, 1 830, **1 628** (30 Aug), with the
  validated-suspect share of verified alerts easing 25.7 % → 22.8 % → 24.1 % → 22.6 % → **16.7 %**.
- **Ituri's bed occupancy is flat and far from capacity** — 49.9 %–57.5 % of 965–978 beds all week —
  and its discharges are running high (34 recovered patients discharged on 29 August, the highest
  single day of the anchor week).
- **South Kivu remains closed** (last confirmed case 29 May, 93 days silent at the anchor).

*Evidence against a turn (holds the median up, widens the upper tail)*
- **Geographic diffusion accelerated, not stopped**: **three** newly affected health zones in the
  anchor week — Ganga (Bas Uélé, 24 Aug), Biena and Manguredjipa (both North Kivu, 26 Aug) — taking
  the outbreak from 57 to **60 of 151 health zones**, against one per week in each of the two
  preceding weeks. Bas Uélé went from 2 to 3 affected zones and North Kivu from 13 to 15.
- **North Kivu's treatment centres went into over-saturation and stayed there**: occupancy 87.9 %
  (23 Aug) → 94.2 → 103.9 → 105.5 → 107.3 → **128.2 % on 30 August (282 patients for 220 beds)**,
  the highest recorded; suspected-case beds exceeded all week (175 patients for 142 beds on 26 Aug),
  with suspected cases from Butembo, Masereka, Vuhovi and Kalunguta isolated in facilities that are
  not treatment centres. North Kivu admissions ran 38, 32, 53, 69, 89, 75, 75 across the week — an
  inflow that is still rising even as its *confirmations* fall.
- **WHO (16 Aug) states the outbreak "has not entered a clear declining phase"**, puts the risk of
  further geographic spread within the country at **very high**, and flags **Kisangani** (Tshopo) as
  a transport hub with potential for dissemination towards Kinshasa. Tshopo did add cases this week
  (0 → 4) after two silent weeks, in Makiso-Kisangani and Bafwasende.
- **Surveillance is degrading where the outbreak is newest.** National contact follow-up oscillated
  around the 85 % threshold — 82.3 %, 87.3 %, 84.4 %, 82.4 %, 86.3 % (26–30 Aug) — but Haut-Uélé ran
  61.0 %, 84.0 %, 78.6 %, **57.4 %**, 68.5 % and Bas Uélé never exceeded **63.3 %**; Tshopo collapsed
  to 44 % on 29 August. Haut-Uélé transmitted no surveillance data at all on 25 August.
- **Violence and refusals continue**: a Red Cross decontamination team assaulted at Avenue Nganzi
  (Isiro, 23 Aug); response teams assaulted at Isiro and Pawa (24 and 25 Aug); six passengers who
  refused screening assaulted providers at Mudzibala (23 Aug); a burial-team member killed in a road
  accident at Bambu and two others assaulted at Makabo (24 Aug); the Ngalika morgue in Beni stoned
  and a body removed (24 Aug); the Bundji cemetery road impassable all week; a body removed from the
  Pawa treatment centre and intercepted by police (30 Aug); three persons deprived of liberty escaped
  at Isiro (29 Aug).
- **Ring IPC remains erratic in Ituri**: 22.8 % (23 Aug) → 39.0 → 20.8 → 62.0 → 51.9 → … → **47 %**
  (30 Aug), with decontamination-team shortages at Fataki, Mangala and Nizi and mobility shortages
  at Komanda, Bambu, Mandima and Mangala listed on almost every day.

*The vaccine news moved from "arriving" to "being injected", but still does not bend the median*
The repository now records ERVEBO doses **actually administered**: 20 frontline workers vaccinated
at Buta (Bas Uélé) on 26 August, and the **official launch of frontline-worker vaccination in Tshopo
by the Minister of Health at HGR Makiso-Kisangani on 27 August with 122 people vaccinated**, plus
vaccine thawing, kit deliveries and SUPRO briefings in Tshopo on 28–30 August. ERVEBO is a monovalent
*Zaire ebolavirus* vaccine and **WHO's own guidance in the repository (16 Aug) says it "should not be
used programmatically for Bundibugyo virus disease, as available evidence is insufficient to establish
meaningful cross-protection"**; the independent literature shows only cross-reactive *binding*
antibodies (§1.2). The doses are few, are going to frontline workers in the **low-incidence
periphery** (Kisangani, Buta), and would in any case not change confirmed-case counts inside four
weeks. Real BDBV vaccines remain in Phase I (Oxford ChAdOx1 BDBV, 50 adults, first vaccinated
24 July, ~620 000 doses stockpiled at the Serum Institute of India; Moderna mRNA-1469 in Canada from
4 August, with further studies in Uganda pending regulatory approval). Therapeutics stay inside
trials (PARTNERS: MBP134 + remdesivir; EBO-PEP: obeldesivir; MEURI in Bas Uélé since 17 August;
Tshopo received a first batch of Ebola medicines with Enabel support on 28 August). **No
pharmaceutical intervention is modelled as changing reported counts inside four weeks**; the
deployment contributes a small amount of extra probability to the "control takes hold" regime.

### 3.7 Deaths: a data-estimated, lag-blended incident CFR

Incident ratio ψ = new confirmed deaths / new confirmed cases in the same reporting window
(backlog-adjusted): 0.522, 0.500, 0.525, **0.573, 0.536, 0.523**. Rolling reads: 7-day **0.523**
(24–30 Aug) and 0.536 (17–23 Aug); 14-day **0.530**; 21-day 0.546. **ψ has eased from its
mid-August peak to ≈0.52–0.53.**

Why deaths land largely in the *same* reporting window as the case: onset-to-death is only **9.3 d**
(Nash et al.) and a large share of confirmed deaths are **community deaths confirmed by post-mortem
swab** — 16/38 (23 Aug), 18/35 (24 Aug), 11/29 (25 Aug), 35/42 (26 Aug), 23/38 (27 Aug), 24/38
(28 Aug), 41/49 (29 Aug), 19/39 (30 Aug), i.e. 37.9 %–83.7 % of the day's confirmed deaths. For
those, confirmation and death are the same event. A residual lag remains for deaths inside
treatment centres.

ψ′ is applied to `0.65 × case-rate(current window) + 0.35 × case-rate(previous window)` and —
crucially — **estimated under the same blend**, so the forward relation is self-consistent:

```
week ending   psi (same window)   psi' (lag-blended)
2026-08-09          0.525              0.538
2026-08-16          0.573              0.593
2026-08-23          0.536              0.512
2026-08-30          0.523              0.507
```

**ψ′ = 0.520 central**, sampled LogNormal(ln 0.520, 0.080), random-walked with sd 0.048/week and a
**+0.2 %/week** drift. The drift is smaller than the prior run's +0.3 % because the province-mix
force has largely spent itself:

- *up*: **North Kivu still carries a 67.7 % cumulative CFR** against Ituri's 45.3 %, its treatment
  centres are over-saturated at 128 %, and 5 of its 8 confirmations on 30 August were deaths;
  Haut-Uélé and Bas Uélé lack standards-compliant treatment centres (Isiro, Wamba, Bas Uélé) and
  Bas Uélé has no case-management partner at all; patients abscond and refuse isolation.
- *down*: North Kivu's **share of new confirmations has stopped rising** (21.5 % → 20.9 %) and its
  own cumulative CFR is now *falling* (68.4 % → 67.7 %), as is Haut-Uélé's (46.4 % → 43.7 %); Ituri,
  82 % of the cumulative, sits at 45.3 % with occupancy near 55 % of 978 beds and high daily
  discharges; the incident ψ has come off its 0.573 peak for two straight weeks.

Anchor cumulative CFR **2 950 / 6 100 = 48.36 %**, continuing 44.1 % (26 Jul) → 44.9 % (2 Aug) →
45.6 → 46.6 → 47.0 → 47.4 → 47.5 → 47.6 → 47.9 (22 Aug) → 48.0 → **48.4 %** (30 Aug) — the slope has
halved again, to ≈0.06 pp/day. Resolved-outcome CFR is **2 950 / (2 950 + 1 383) = 68.1 %**, using
cumulative recoveries of 1 383 — 1 366 on 29 August (INSP N°107, via the metadata fallback) plus the
17 patients INSP N°108 reports discharged on 30 August after two negative tests (13 Ituri, 3 North
Kivu, 1 Tshopo) — which leaves **1 767 confirmed cases with no recorded outcome**, so the cumulative
reported CFR still has room to climb.

Implied cumulative CFR on the median path: **48.7 % → 49.0 % → 49.3 % → 49.5 %** — a decelerating
continuation of the observed 44.1 → 48.4 trajectory. It sits inside this outbreak's own realised
values (weekly ψ 0.50–0.57; provincial 33.3 %–75.0 %) and inside the historical BDBV band of
**40 %–54.8 %** re-verified in §1.2. A hard guard rail clips every simulated path to a cumulative
CFR in **[0.43, 0.57]** and forbids cumulative deaths from decreasing; the guard rail does not bind
on the median at any horizon (asserted in the self-check).

### 3.8 Simulation mechanics and uncertainty budget

`λ` advances across each window as `λ ← λ·exp(r_k·span/7)`, the window's mean daily rate being taken
at the midpoint `λ·exp(r_k·span/14)` and multiplied by `exp(u_k)`, a log-level random walk (Funk et
al.), with `r_k = r_central,k + δ + regime`. Reported cases `~ NegBin(mean, size 110)`; deaths
`~ NegBin(ψ′·(0.65·rate_k + 0.35·rate_{k−1})·span + 0.52·backlog, size 85)`.

| Component | Setting | Rationale |
|---|---|---|
| step-1 log-level uncertainty | sd **0.115** | the trend-advanced level reads span 69.3–78.6 cases/day (±6 %). Raised because scoring the five prior runs (§7) shows only **36 %** of scorable horizons inside the nominal-50 % band against **96 %** inside the nominal-90 % band — the central region has been too tight |
| per-step random-walk innovation | sd 0.130 | intervals must widen; calibration is good "for a maximum of one or two weeks" and "deteriorated rapidly at longer forecasting horizons" (Funk et al.) |
| persistent per-path weekly growth offset | sd 0.045 | the three slope SEs are 0.029, 0.052 and 0.032/week, and the trend sign has flipped in four of five previous runs |
| observation noise | NegBin size 110 (cases) / 85 (deaths) | ≈10 % CV at means of ~500 / ~265 |
| further harmonisation / consolidation dumps | p = 0.12 per 7 days, LogNormal(median 110, σ_log 0.70) extra cases, backlog CFR 0.52 | the 22 July harmonisation added 272 cases; retrospective single-case additions on 15, 19 and 22 August; **280 Ituri CTE deaths still unallocated** on 25 August |
| minority "control takes hold" regime | **p = 0.26** (was 0.20), extra −0.09/week log-growth from +2 | two consecutive down weeks; Ituri positivity 25.4 % → 14.1 % and North Kivu 11.9 % → 4.0 % on stable-to-higher throughput; alerts 2 026 → 1 628; both major provinces −10 %; record Ituri discharges |
| minority "renewed expansion / urban seeding" regime | p = 0.12, extra +0.06/week from +2 | **three** newly affected health zones in one week; North Kivu beds at 128 % with admissions still rising; Tshopo re-activating with Kisangani flagged by WHO; Haut-Uélé/Bas Uélé follow-up at 57–63 % |
| incident CFR | ψ′ ~ LogNormal(ln 0.520, 0.080), RW sd 0.048/week, drift +0.2 %/week | realised lag-blended ψ′ 0.507–0.593 over the last four weeks; rolling 7-day ψ 0.523–0.536 |
| CFR guard rail | cumulative CFR clipped to [0.43, 0.57] | historical BDBV band 40–54.8 % plus this outbreak's realised 44–48 % cumulative and 33.3–75.0 % provincial |

The dump mixture lifts the *predictive median* slightly above the central path (507 vs 498 at +1) —
intentional: a further consolidation is a real possibility the median should price in. The +1 median
of 507 sits between naive persistence (516, last week repeated) and the pure trend continuation
(497).

---

## 4. Uganda — re-introduction forecast

**Anchor 2026-08-16: 20 confirmed cases, 2 confirmed deaths** (WHO additionally counts 1 probable
case and 1 probable death, not forecast here), 18 recoveries, 0 admissions, **0 active contacts**,
**821 of 831 listed contacts** recorded on the MoH dashboard as having completed 21-day follow-up
(Africa CDC and WHO both state that all 831 completed and that none remains under active
monitoring), 3 525 persons tested, 5 465 travellers screened.
Last confirmed case **2026-06-21**; last patient discharged 2026-07-16; **outbreak declared over by
the MoH on 2026-07-28**. Every case-series row from 2026-06-22 to 2026-07-28 shows
`new_confirmed_cases = 0` (asserted in the script).

There is no ongoing transmission to project. The forecast is a hazard model for *newly reported*
confirmed cases arising from re-importation:

- **Weekly hazard of ≥1 newly confirmed case: median 0.075**, drawn LogNormal(ln 0.075, 0.50) once
  per simulation and held across the four windows (parameter, not observation, uncertainty), then
  converted to each window's length. Calibration: **0 importation-derived confirmations in the
  72 days (10.29 weeks) since Uganda's last confirmed case of 2026-06-21**, against roughly 5–8
  distinct importation events in the six weeks before it; a rule-of-three upper bound on 0 events in
  10.29 weeks is ≈**0.29/week**. The hazard is nudged *down* from the prior run's 0.080 — one more
  case-free week, and DRC's national incidence now falling for two consecutive weeks — but only
  slightly, because the border corridor is still live: **Aru (Ituri) confirmed a case on 28 August**,
  Ariwara on 17 August, and **254 000–265 000 travellers per day** passed the monitored crossings
  during the anchor week with screening refusals still recorded in Haut-Uélé. E[hazard] =
  0.085/week; 95th percentile 0.171/week.
- **Cluster size given an introduction:** 1 (50 %), 2 (20 %), 3 (13 %), 4 (7 %), 5 (4 %), 6 (3 %),
  8 (2 %), 12 (1 %) — matched to Uganda's own realised experience (20 cases from ~6 introductions,
  largest secondary cluster ~6, all extinguished within one generation); E[size] 2.23, with 60 % of
  a cluster confirmed in the introduction window and 40 % in the next (generation interval 15.4 d).
- **Deaths:** Binomial(cases, 0.10) — Uganda's own realised CFR, 2/20.

Result: **median 0 new cases and 0 new deaths at every horizon**, cumulative stuck at 20 / 2; the
90 % upper bound on cumulative cases widens 22 → 23 → 24 → **25**. Cumulative probability that
Uganda reports any newly confirmed case within the four weeks ≈ **38 %**; per-window probability of
≥1 newly confirmed case 21.9 % (+1, a 21-day window), 17.9 %, 11.7 %, 11.7 %.

Three deliberate upper-bound floors, stated because they are **not** raw Monte-Carlo quantiles:
- **hi90 for weekly-new cases floored at 2** at every horizon. The raw quantile is 2 at +1/+2 and
  falls to 1 at +3/+4 purely because the +1 window is 21 days long while +2…+4 are 7 days. The
  underlying uncertainty does not shrink with the horizon, so the bound is held rather than narrowed.
- **hi90 for weekly-new deaths floored at 1.** The unfloored 95th percentile is 0, because a death
  requires both an importation and a fatal outcome (~2 %/week). Reporting 0 would read as
  "impossible", which it is not: one imported severe case would produce one death.
- **hi90 for cumulative deaths floored at 3.** The raw quantile is 2 at every horizon (a zero-width
  band pinned at the anchor); flooring at 3 states the upside rather than reporting a degenerate
  interval.

Everything else for Uganda is a raw quantile. Integer granularity means the weekly-new bands cannot
widen with the horizon (0–2 cases, 0–1 deaths) even though the underlying uncertainty does; **the
cumulative case rows are where the widening is visible** (90 % width 2 → 3 → 4 → 5).

---

## 5. Results

### DRC — anchor 2026-08-30: 6 100 confirmed cases, 2 950 confirmed deaths

| horizon | date | days | new cases (50 % / 90 %) | cum cases (50 % / 90 %) | new deaths (50 % / 90 %) | cum deaths (50 % / 90 %) | implied CFR |
|---|---|---|---|---|---|---|---|
| +1 | 2026-09-06 | 7 | **507** (439–588 / 357–736) | **6 607** (6 539–6 688 / 6 457–6 836) | **268** (234–308 / 192–382) | **3 218** (3 184–3 258 / 3 142–3 332) | 48.7 % |
| +2 | 2026-09-13 | 14 | **487** (418–569 / 336–719) | **7 094** (6 978–7 225 / 6 836–7 454) | **259** (220–304 / 175–388) | **3 477** (3 412–3 550 / 3 335–3 678) | 49.0 % |
| +3 | 2026-09-20 | 21 | **466** (392–554 / 306–716) | **7 560** (7 395–7 746 / 7 190–8 057) | **248** (208–297 / 161–386) | **3 725** (3 631–3 832 / 3 517–4 012) | 49.3 % |
| +4 | 2026-09-27 | 28 | **449** (368–548 / 275–729) | **8 009** (7 787–8 260 / 7 510–8 676) | **239** (195–293 / 145–394) | **3 964** (3 837–4 108 / 3 684–4 351) | 49.5 % |

Implied median daily rates: 72.4, 69.6, 66.6, 64.1 confirmed cases/day (from 72.5 at the anchor),
and 38.3, 37.0, 35.4, 34.1 confirmed deaths/day. Every DRC `new` row covers exactly 7 days.

### Uganda — anchor 2026-08-16: 20 confirmed cases, 2 deaths (outbreak declared over 2026-07-28)

| horizon | date | days | new cases (90 %) | cum cases (90 %) | new deaths (90 %) | cum deaths (90 %) |
|---|---|---|---|---|---|---|
| +1 | 2026-09-06 | 21 | **0** (0–2) | **20** (20–22) | **0** (0–1) | **2** (2–3) |
| +2 | 2026-09-13 | 28 | **0** (0–2) | **20** (20–23) | **0** (0–1) | **2** (2–3) |
| +3 | 2026-09-20 | 35 | **0** (0–2) | **20** (20–24) | **0** (0–1) | **2** (2–3) |
| +4 | 2026-09-27 | 42 | **0** (0–2) | **20** (20–25) | **0** (0–1) | **2** (2–3) |

### Change against the 2026-08-25 run on the three overlapping horizons

| horizon date | metric | 08-25 run median (90 %) | this run median (90 %) | Δ median |
|---|---|---|---|---|
| 2026-09-06 | cum cases | 6 794 (6 500–7 221) | **6 607** (6 457–6 836) | **−187** |
| 2026-09-13 | cum cases | 7 393 (6 932–8 085) | **7 094** (6 836–7 454) | **−299** |
| 2026-09-20 | cum cases | 7 991 (7 325–9 036) | **7 560** (7 190–8 057) | **−431** |
| 2026-09-06 | cum deaths | 3 341 (3 169–3 596) | **3 218** (3 142–3 332) | **−123** |
| 2026-09-13 | cum deaths | 3 671 (3 404–4 076) | **3 477** (3 335–3 678) | **−194** |
| 2026-09-20 | cum deaths | 4 001 (3 622–4 601) | **3 725** (3 517–4 012) | **−276** |

The revision is driven by both terms this time: the *level* (λ₀ 83.0 → 72.5 cases/day, −13 %) and,
for the first time, the *trend* (weekly ratio 1.012 → 0.963). The 90 % bands are also narrower at
comparable horizons than the prior run's (cumulative cases: 396 → 379 at the first step, 721 → 618
at the second), which is what a complete, untruncated anchor week buys.

---

## 6. Key assumptions, and where the data were too thin

1. **The label-scramble repair (§1.3 d) is load-bearing.** Without it there is no 30 August case
   count at all — the CSV reads 39. Every replacement value is an INSP situation-report figure
   quoted in `spread_summary.json`, the corrected series interpolates the clean GitHub mirror
   (5 945 / 2 862 on 28 August, asserted) monotonically, and INSP's own provincial tables sum
   exactly to the repaired national totals on both 23 and 30 August.
2. **The anchor week is observed, not nowcast.** This removes the single largest source of error in
   the last four runs. It does not remove day-of-week structure inside the week, but the level is
   estimated on the week, not on its last day.
3. **The decline read is a decline, but a damped one.** Both realised weekly ratios and the daily
   fits imply a steeper fall than the −3.8 %/week I adopt. I deliberately under-shoot the observed
   decline because the trend sign has flipped in four of five previous runs and because part of the
   fall may be reporting suppression (§3.1). A flat-incidence counterfactual sits only **1.5 %**
   above my +4 median, so the trend assumption carries very little of the forecast; the steeper
   decline lives in a 26 %-probability regime in the lower tail.
4. **Deaths are modelled off cases, not independently.** If case *ascertainment* changes faster than
   case *incidence* — plausible while positivity is falling and bodies are going unswabbed for want
   of community consent — reported cases and reported deaths would move apart and the implied CFR
   would drift outside my band's centre. The [0.43, 0.57] guard rail keeps paths coherent but cannot
   rule the scenario out.
5. **Reported-count risk cuts both ways for the response failures.** Strikes, unpaid providers,
   assaults on teams and refusals raise true transmission but can *suppress* reported confirmations
   (nine unswabbed bodies in Ituri on 30 August; Haut-Uélé point-of-entry completeness at 36 %;
   South Kivu silent on 30 August; 1 of Ituri's 11 strategic crossings functioning). This is why the
   lower tail is not narrow despite a declining median, and why the median is set above the pure
   trend continuation.
6. **No pharmaceutical intervention is modelled as bending the curve inside four weeks**, even
   though ERVEBO doses are now actually being administered (Buta 26 Aug, Kisangani 27 Aug). WHO's own
   guidance in the repository says ERVEBO should not be used programmatically for BDBV; the doses are
   few and are going to frontline workers in the low-incidence periphery. Real BDBV vaccines are in
   Phase I; therapeutics remain in trials.
7. **Confirmed-only basis understates the true burden.** Suspected cases have no cumulative
   structure and suspected deaths stop at 2026-07-11, so probable mortality cannot be tracked.
   Nothing here forecasts true infections; a separate repository product covers under-reporting, and
   no ascertainment multiplier is applied.
8. **Data too thin for a defensible separate forecast — carried only inside the DRC national total:**
   - **Bas Uélé** (4 cases, 3 deaths, 3 of 11 health zones after Ganga on 24 August; contact
     follow-up 56–63 %, the weakest in the country; no standards-compliant treatment centre and no
     case-management partner; a stockout of gel, gowns, handwashing devices and aprons on
     30 August) — a provincial forecast would be pure noise, but it is a clear signal of continuing
     diffusion, and its 75 % cumulative CFR on 4 cases is not interpretable.
   - **Tshopo** (19 cases, 8 deaths, 7 of 23 health zones; re-activating after two silent weeks; the
     Makiso-Kisangani incinerator still broken; IPC scores 11.6–48.4 %; only 7 of 20 points of
     control activated; contact follow-up swinging 100 % → 44 % → 100 %) — its numbers are as much a
     reporting artifact as an epidemiological signal, yet WHO names it the outbreak's largest
     onward-dissemination risk.
   - **Haut-Uélé** (222 cases, 97 deaths; contact follow-up 57–69 %; no surveillance data at all on
     25 August; point-of-entry completeness 36 % on 30 August; no standards-compliant treatment
     centre at Isiro or Wamba; three escapes from Isiro) — unforecastable separately, and its
     apparent flat 5.9 cases/day may simply be its reporting ceiling.
   - **South Kivu** (3 cases, closed; last confirmed case 29 May, 93 days silent at the anchor;
     transmitted no data at all on 30 August; still hospitalising 15–26 suspected cases).
9. **Uganda's hazard is weakly identified** (0 events in 10.3 weeks). The lognormal on the hazard is
   an honest statement of that; the bands are modest but non-degenerate, and three upper bounds are
   explicit floors rather than quantiles (§4). Uganda's anchor is 16 days older than DRC's, because
   that is the last date on which the repository states its totals.
10. **Missing sitrep days** (2026-05-15/16, 06-12, 06-26, 06-28, 07-16, 07-28, 07-29) were handled by
    linear interpolation of the cumulative for the weekly aggregation. **None falls inside the
    fitting window 2026-08-02 – 2026-08-30**, which is complete and consecutive, so nothing is
    interpolated into the level or growth estimates.
11. **Data-quality note, again not used:** `national_suspected_cases_under_investigation`
    (13 393–14 673 in early August) reproduces the *contacts seen* figures in `npi_summary.json` for
    those days. The column is mislabelled and is not a suspected-case count; it is excluded
    everywhere. It has not updated since 2026-08-05 in any case.
12. **What this forecast is not.** It forecasts reported confirmed *counts* only — not curve-shape
    change, not cross-border spillover, and not under-ascertainment.

---

## 7. Scoring the five prior runs against outturn

Every horizon date up to 2026-08-30 is now observed, so all five prior runs can be scored on DRC
cumulative cases and deaths (28 scorable horizons; the script reproduces this table).

| Run | horizon | date | predicted cum (50 % / 90 %) | observed | verdict |
|---|---|---|---|---|---|
| 2026-07-28 | +1…+4 | 08-02 … 08-23 | cases 3 982 / 4 729 / 5 521 / 6 346 | 3 802 / 4 381 / 5 021 / 5 584 | all inside 90 %, all below lo50 — **too high** |
| 2026-08-04 | +1 | 2026-08-09 | 4 336 (4 269–4 417 / 4 188–4 578) | **4 381** | inside 50 % |
| 2026-08-04 | +2…+3 | 08-16, 08-23 | 4 843 / 5 325 | 5 021 / 5 584 | inside 90 %, above hi50 — **too low** |
| 2026-08-04 | +4 | 2026-08-30 | 5 784 (5 556–6 137 / 5 227–6 662) | **6 100** | inside 50 % |
| 2026-08-11 | +1…+3 | 08-16 … 08-30 | 4 934 / 5 487 / 6 031 | 5 021 / 5 584 / 6 100 | **all three inside 50 %** — the best run |
| 2026-08-18 | +1 | 2026-08-23 | 5 745 (5 654–5 849 / 5 542–6 039) | **5 584** | inside 90 %, below lo50 — **too high** |
| 2026-08-18 | +2 | 2026-08-30 | 6 487 (6 326–6 698 / **6 111**–7 037) | **6 100** | **OUTSIDE the 90 % band — too high** |
| 2026-08-25 | +1 | 2026-08-30 | 6 194 (6 122–6 276 / 6 032–6 428) | **6 100** | inside 90 %, below lo50 — **too high** |
| 2026-08-25 | +1 | 2026-08-30 | deaths 3 013 (2 970–3 063 / 2 916–3 153) | **2 950** | inside 90 %, below lo50 — **too high** |

**Aggregate: 10 of 28 inside the nominal-50 % band (36 %) and 27 of 28 inside the nominal-90 % band
(96 %).** Two conclusions, both acted on this run:

1. **The tails are ample; the centre has been too tight.** 96 % against a nominal 90 %, but 36 %
   against a nominal 50 %. The step-1 log-level sd is raised from the prior run's setting to 0.115
   (§3.8), widening the 50 % band without touching the 90 % band much.
2. **The recurring failure is median bias, not width.** Errors alternate in sign run-to-run — too
   high (07-28), too low (08-04), good (08-11), too high (08-18, 08-25) — which is the signature of
   chasing the latest weekly ratio. The single 90 % miss (08-18 at +2) came from a level estimated
   on the 9–16 August spike week combined with a +6.5 %/week growth read. This run therefore pools
   three slope estimates by inverse variance, damps the result, estimates the level on a complete
   week and advances every trailing read to the anchor date, and deliberately adopts a milder
   decline than the data alone would justify.

The 2026-08-25 run's day-of-week nowcast for the incomplete week ending 23 August — 563 cases and
302 deaths — turned out to be **exactly** right (observed 563 / 302), which is why the same
day-of-week machinery is retained as a diagnostic even though it is not needed this week.

---

## 8. Self-check (all executed in the script, which exits non-zero on failure)

- `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` on all 32 rows; all values non-negative integers. **PASS**
- 50 % and 90 % widths non-decreasing with the horizon for every country × metric × type.
  **PASS** — DRC cases new 90 % width 379 → 383 → 410 → 454; cumulative 379 → 618 → 867 → 1 166;
  deaths new 190 → 213 → 225 → 249; cumulative 190 → 343 → 495 → 667. Uganda's weekly-new bands are
  flat at integer granularity (documented in §4); its cumulative case width widens 2 → 3 → 4 → 5.
- `cumulative median = anchor + cumsum(new medians)` exactly, for both metrics and both countries;
  every cumulative bound ≥ anchor. **PASS**
- Implied cumulative CFR on the DRC median path 48.7 %, 49.0 %, 49.3 %, 49.5 % — inside the
  [43 %, 57 %] guard rail, inside the historical BDBV band of 40 %–54.8 %, monotone, and continuing
  the observed climb from 48.4 %. **PASS**
  *(The guard rail binds per simulated path, not on corner combinations of separately reported
  marginals: pairing the lo90 death bound with the hi90 case bound at +4 gives 3 684 / 8 676 =
  42.5 %, and the opposite corner 4 351 / 7 510 = 57.9 %. No single simulated path takes either
  value; the corners are an artifact of reading two marginal quantiles jointly, and are noted rather
  than repaired because repairing them would misstate the marginals.)*
- 16 rows per country, 32 total; header identical to the specification. **PASS**
- Anchor arithmetic, all asserted: INSP N°108's provincial cases sum exactly to 6 100 and N°101's to
  5 584; N°108's provincial deaths sum to 2 949 against the national 2 950 (stale Tshopo snapshot —
  documented, not repaired); the GitHub mirror's own latest values (2026-08-28 = 5 945 / 2 862) are
  reproduced by the repaired series, as are 20 further clean mirror values; the 2026-08-25 death
  disagreement is reconciled by two independent identities; Africa CDC No. 83's continental totals
  4 314 / 1 962 equal DRC 4 294 / 1 960 plus Uganda 20 / 2; the DRC anchor date and every horizon
  date is a Sunday on or after `forecast_date`; the reconstructed daily series is strictly monotone
  in both metrics over 2026-08-02 … 2026-08-30. **PASS**
