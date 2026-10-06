# Combined forecast set — 2026 Bundibugyo virus disease outbreak, DR Congo

**`forecast_date` = 2026-10-06** (Tuesday) · **information cutoff 2026-10-06 00:00 UTC** ·
**`anchor_date` = 2026-10-02** · **anchor 8 442 confirmed cases / 4 080 confirmed deaths** ·
one pass, one shared frame, five CSVs, DRC only.

| deliverable | path | rows |
|---|---|---|
| Numbers | `forecasts/all/numbers/2026-10-06_full.csv` | 16 |
| Turning points | `forecasts/all/turning_points/2026-10-06_full.csv` | 40 |
| Spillover | `forecasts/all/spread/2026-10-06_full.csv` | 80 |
| Underreporting | `forecasts/all/underreporting/2026-10-06_full.csv` | 6 |
| Late reporting | `forecasts/all/future_underreporting/2026-10-06_full.csv` | 18 |

Code (all under `forecasts/all/scripts/`):
`diagnostics_2026-10-06.py` (evidence extraction and five data reconciliations; writes nothing),
`all_forecast_2026-10-06.py` (the model; numpy seed 20261006, 300 000 latent draws, 200 000
delay scenarios; writes the five CSVs),
`validate_2026-10-06.py` (self-check; **3 731 assertions, all pass**).

> **Headline: the decline has stalled and reversed, and this week the laboratory table makes the
> reversal worse, not better.** Rolling 7-day confirmations ran **591 → 501 → 375 → 453**
> (84.43 → 71.57 → 53.57 → **64.71/day**, **+20.8 %** week on week); deaths ran
> **303 → 239 → 176 → 228** (+29.5 %). National sample throughput **fell** 395.9 → 378.4/day
> (−4.4 %) while national positivity **rose** 13.50 % → **17.10 %**. More confirmations on fewer
> samples at higher positivity is the mirror image of the 2026-09-29 run: the positivity-adjusted
> rate (**+0.0443/day**) is *steeper* than the reported one (**+0.0270/day**). **North Kivu is the
> engine**: 118 → 151 confirmations (16.86 → **21.57/day**, +28.0 %) on **11.1 % fewer** samples
> with positivity 10.09 % → **14.52 %**, and on 2 October **Alimbongo** became the country's first
> newly affected health zone in a fortnight (4 cases, 2 deaths), taking North Kivu to 17 of its 34
> zones; that day North Kivu notified **33** confirmations against Ituri's 28, its positivity was
> **28.4 %** and its contact follow-up **60.2 %**, the weakest in the country. Against that, the
> medium-term picture is still down — 14-day-on-14-day **−0.0198/day**, and the 28/35/42-day fits
> **−0.0149 / −0.0128 / −0.0070**. All five deliverables turn on that tension, and the model
> resolves it as a **near-flat regime**, not as renewed growth and not as a resumed decline.

---

## 1. Sources

### 1.1 In-repository outbreak data — the only source of current-outbreak figures

| file | used for |
|---|---|
| `data/processed/DRC_numerical_data_daily.csv` (runs to **2026-10-02**) | national cumulative confirmed cases/deaths — **the anchor** |
| `data/spread-summaries/spread_summary.json` (81 records; INSP sitreps n° 001–**141**, WHO external sitreps 11–19, Africa CDC briefs to n° 132) | daily national *and* provincial confirmations, community-vs-intra-CTE death split, affected health zones, **Alimbongo**, Dungu, Sud Ubangi, Uganda's closed episode |
| `data/npi-summaries/npi_summary.json` (182 records) | daily provincial laboratory throughput and positivity; national daily sample totals; points of entry/control; laboratory network capacity |
| `data/context-summaries/context_summary.json` (271 records) | contact follow-up and its unstable denominator, the alert cascade, POE completeness and traveller volumes, ring opening, body swabbing, pillar-reporting gaps, security incidents |
| `data/pharma-summaries/pharma_summary.json` (116 records) | ERVEBO status (research protocol only), CTE/transit-centre build-out, stock-outs |
| `data/processed/uganda/*.csv`, `…metadata.json` | Uganda 20 cases / 2 deaths, dashboard 2026-07-28, last confirmed case 2026-06-21 |

**No current-outbreak figure in this run comes from the web or from memory.** Nothing was read
from `forecasts/<target>/2026-10-06*` (the independent single-target arm, produced concurrently).

### 1.2 External sources — method, parameters and external checks only (all fetched 2026-10-06)

| item | value | source |
|---|---|---|
| generation interval, gamma | mean **15.3 d**, SD **9.3 d** (shape 2.7066, rate 0.17690); onset-to-death ≈ 8–9 d | WHO Ebola Response Team, *NEJM* 2014;371:1481–95, doi 10.1056/NEJMoa1411100 — <https://www.nejm.org/doi/full/10.1056/NEJMoa1411100> |
| R from growth rate, R = 1/M(−r) → (1 + r/b)^a | — | Wallinga & Lipsitch, *Proc R Soc B* 2007;274:599–604, doi 10.1098/rspb.2006.3754 |
| BDBV reference CFR band among **confirmed** cases | **0.330 – 0.548** | MacNeil et al., *Emerg Infect Dis* 2010;16:1969–72 (Bundibugyo 2007, 40 % among confirmed); Kratz et al., *PLOS ONE* 2015;10:e0129333 (Isiro 2012, 33 % among confirmed, 54.8 % of all clinical cases) |
| BDBV 2007 transmissibility / lethality | Rt **1.55** (95 % CrI 1.02–2.36) pre-intervention, **0.50** (0.17–1.15) post; **≈15 % of cases missed** (2.7–31.7 %) | de Padua & Akhmetzhanov, *Emerg Infect Dis* 2026;**32(10)**, doi 10.3201/eid3210.261175 — <https://wwwnc.cdc.gov/eid/article/32/10/26-1175_article> |
| test-positivity ascertainment correction (adjusted ∝ reported × √(p/p_ref)) | — | Russell et al., *BMC Medicine* 2020;18:332, doi 10.1186/s12916-020-01790-9 |
| right-truncation / occurred-but-not-yet-reported nowcasting; delay distributions are **non-stationary** | — | Höhle & an der Heiden, *Biometrics* 2014;70:993–1002 |
| recent-increment (flat) baseline is the best point forecast for cases (ensemble w ≈ 0.8–0.9) | — | medRxiv 2026, doi 10.64898/2026.07.28.26359159 |
| importation risk = P(exportation) × destination detection capacity | — | Gomes et al., *PLOS Currents Outbreaks* 2014, doi 10.1371/currents.outbreaks.cd818f63d40e24aef769dda7df9e0da5 |
| **EXTERNAL CHECK on §3.4 and §3.1 — release dated 2026-10-01, data cutoff 2026-09-27** | cumulative **infections** 30 % **16 297–19 667**, 60 % 14 801–21 712, 90 % 12 196–25 514, against **8 116 laboratory-confirmed** → central reported share of infections ≈ **0.451**; stated underreporting factor **1.5–3.1×**; latest **R_t 30 % 0.74–0.86**, 90 % 0.56–1.05; R₀ 30 % 1.81–2.04 | epiforecasts, *Estimating the current size of the 2026 DRC Bundibugyo virus outbreak* — <https://epiforecasts.io/BVDOutbreakSize/stable/estimates/national> |
| **EXTERNAL CHECK on §3.1 — same release** | one-week-ahead to **2026-10-04**: **446** new confirmed cases (90 % 312–615), **238** confirmed deaths (90 % 177–309), 667 infections (90 % 328–1 235); **Rt 0.82** (90 % 0.55–1.15) on 2026-10-04 | <https://epiforecasts.io/BVDOutbreakSize/stable/forecasts/national> |
| **EXTERNAL SCENARIO PROJECTION (background only)** | published 2026-06-11, data cutoff 2026-05-24; branching-process scenarios by isolation level (20 / 50 / 70 / 95 %) over a 3-month horizon | CDC, *Modeled Scenario Projections for the Ebola Disease Outbreak Caused by Bundibugyo Virus, 2026*, MMWR 2026;75(22) — <https://www.cdc.gov/mmwr/volumes/75/wr/mm7522e1.htm> |
| **EXTERNAL CHECK on §3.3** | stochastic SEIRD ensemble, cutoff **2026-06-22**, **12-week** horizon: **South Sudan 69.3 %**, **Rwanda 8.6 %**, **Burundi 2.0 %** | Chamla et al., *Lancet Infect Dis* 2026, doi 10.1016/S1473-3099(26)00320-8, PMID 42349475 |

Nothing operational, laboratory-procedural or clinical was sought, opened or used; only
population-level epidemiological quantities, forecasting methods and public response summaries.

### 1.3 Data-quality reconciliations performed before anything was forecast

All five run in `diagnostics_2026-10-06.py`; the shared frame is independently re-derived in
`validate_2026-10-06.py`.

1. **The sitrep chain reproduces the CSV daily deltas exactly on all 35 checked days
   2026-08-29 … 10-02 — 0 mismatches.** The new week (INSP n° 136–141, reporting days 27 Sep –
   2 Oct) is **49, 55, 53, 76, 76, 66 = 375**, which with 26 September's 78 gives the rolling
   anchor week **453**.
2. **The death route split reconciles on all 34 days it was published.** The new six days:
   18+5, 17+13, 22+6, 28+8, 19+5, 22+16 = **126 community post-mortem swab + 53 intra-CTE = 179**,
   matching 4 080 − 3 901 exactly. Over the rolling anchor week (26 Sep – 2 Oct): **160 + 68 = 228**.
3. **Provincial dailies sum to the national daily on every one of the 35 days — 0 mismatches.**
   Provincial cumulative at the anchor: Ituri 6 370 + North Kivu 1 657 + Haut-Uélé 352 +
   Tshopo 48 + Bas-Uélé 10 + South Kivu 3 + Sud Ubangi 2 = **8 442** = the anchor, and
   6 370/8 442 = **75.46 %**, exactly the 75.5 % INSP n° 141 publishes for Ituri's share.
4. **Reported provincial confirmations are identical to the same day's laboratory positives on all
   98 province-days checked — 0 mismatches.** So **reported cases = samples analysed × positivity,
   by construction** — which is why §2.3 is the central mechanism of this run, not a side check.
5. **The national laboratory totals printed in the sitrep text match the provincial table** on all
   11 days with both (09-22 … 10-02), and the positives equal the day's new confirmed cases. The
   only two cells that do not foot are 09-22 (table 46 vs text 47) and 09-24 (table 445 vs text
   446), both already noted in the 2026-09-29 run as single-sample Sud Ubangi/INRB referrals.

**Anchor choice, stated explicitly.** The processed CSV runs to **2026-10-02 = 8 442 / 4 080**,
corroborated verbatim by INSP situation report n° 141 (reporting day 2 October, published
3 October). The anchor is a **Friday**; `current_week_ending` is Sunday **2026-10-04**, so **5 of
the 7 days of the cohort week (28 September – 4 October) are in hand**, one fewer than in the last
five runs. That changes nothing in §3.5, whose Φ₀ averages over the seven *onset* days of the
cohort week rather than over the days in hand, but it does make the `+1` bridging window **9 days**
rather than 8.

**No gap-fill was needed this run.** The 2026-09-16 deaths cell, which the 2026-09-29 run had to
fill from INSP n° 125 (3 605), has since been filled upstream with exactly that value — asserted in
the diagnostics. The only remaining blank row is 2026-08-05 (both metrics), 58 days before the
anchor and outside every fit window used here.
