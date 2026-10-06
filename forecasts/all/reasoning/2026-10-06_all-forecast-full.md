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

---

## 2. Shared frame (derived once, used by all five deliverables)

| item | value | justification |
|---|---|---|
| `forecast_date` | **2026-10-06** | pipeline runtime contract (current UTC date) |
| information cutoff | **2026-10-06 00:00 UTC** | pipeline runtime contract |
| forecast country | **DRC only** | other countries enter only through §3.3 |
| `anchor_date` | **2026-10-02** | latest date on or before the cutoff on which the DRC series reports either metric |
| anchor | **8 442 cases / 4 080 deaths** (crude CFR **48.33 %**) | quadruple-verified in §1.3 |
| horizons | `+1` **2026-10-11** (9 d), `+2` **2026-10-18** (16), `+3` **2026-10-25** (23), `+4` **2026-11-01** (30) | the first four Sundays strictly after `forecast_date`; `days_from_anchor` recomputed from the dates in the validator |
| `current_week_ending` | **2026-10-04** | the latest Sunday on or before `forecast_date`; `horizon_week_ending` = 10-04 + 7k = `horizon_date` at every +k (asserted) |
| neighbour set (9) | **Angola, Burundi, Central African Republic, Republic of the Congo, Rwanda, South Sudan, Tanzania, Uganda, Zambia** | DRC's land-border neighbours. Uganda is a neighbour (its own outbreak was declared over 2026-07-28, last confirmed case 2026-06-21). Kenya, France and Germany are excluded: no land border with DRC. |

### 2.1 Current growth — the read all five deliverables lean on

Rolling complete 7-day windows ending at the anchor (no retrospective/harmonisation component is
documented inside any of them; the eight documented ones are all on or before 2026-08-22):

| window | cases | /day | ×prev | r /day | deaths | /day | ×prev | r /day | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| 22–28 Aug | 487 | 69.57 | — | — | 256 | 36.57 | — | — | 0.5257 |
| 29 Aug – 4 Sep | 577 | 82.43 | 1.185 | +0.0242 | 272 | 38.86 | 1.062 | +0.0087 | 0.4714 |
| 5–11 Sep | 591 | 84.43 | 1.024 | +0.0034 | 303 | 43.29 | 1.114 | +0.0154 | 0.5127 |
| 12–18 Sep | 501 | 71.57 | 0.848 | −0.0236 | 239 | 34.14 | 0.789 | −0.0339 | 0.4770 |
| 19–25 Sep | 375 | 53.57 | 0.749 | −0.0414 | 176 | 25.14 | 0.736 | −0.0437 | 0.4693 |
| **26 Sep – 2 Oct** | **453** | **64.71** | **1.208** | **+0.0270** | **228** | **32.57** | **1.295** | **+0.0370** | **0.5033** |

14-day-on-14-day: cases 828 vs 1 092 = ×0.7582 → **−0.01977/day**; deaths 404 vs 542 = ×0.7454 →
**−0.02099/day**.

Log-linear least squares on log daily incidence, all windows ending 2026-10-02, with Rt from
R = 1/M(−r):

| window | r cases /day | s.e. | ×/week | **Rt** | r deaths /day | s.e. | ×/week | Rt |
|---|---|---|---|---|---|---|---|---|
| 7 d | +0.02500 | 0.03885 | ×1.191 | 1.43 | −0.01769 | 0.05533 | ×0.884 | 0.75 |
| 10 d | +0.02068 | 0.02319 | ×1.156 | 1.35 | +0.03104 | 0.03370 | ×1.243 | 1.55 |
| **12 d** | **+0.03639** | 0.01690 | ×1.290 | 1.66 | +0.03202 | 0.02374 | ×1.251 | 1.57 |
| **14 d** | **+0.02133** | 0.01350 | ×1.161 | 1.36 | +0.02147 | 0.01828 | ×1.162 | 1.36 |
| 17 d | +0.00224 | 0.01064 | ×1.016 | 1.03 | +0.00417 | 0.01352 | ×1.030 | 1.07 |
| 21 d | −0.00705 | 0.00790 | ×0.952 | 0.90 | −0.00693 | 0.00918 | ×0.953 | 0.90 |
| **28 d** | **−0.01494** | 0.00481 | ×0.901 | 0.79 | **−0.01799** | 0.00556 | ×0.882 | 0.75 |
| **35 d** | **−0.01280** | 0.00340 | ×0.914 | 0.82 | −0.01364 | 0.00415 | ×0.909 | 0.80 |
| 42 d | −0.00698 | 0.00270 | ×0.952 | 0.90 | −0.00945 | 0.00303 | ×0.936 | 0.86 |

**The tension of this run in one line: the 12- and 14-day fits are +0.036 and +0.021 while the
28- and 35-day fits are −0.015 and −0.013.** The short fits are the ones that have turned: the
outbreak declined for three weeks and then rose 20.8 % in one. The 28/35-day fits are the tightest
in the table (3.1 and 3.8 s.e. below zero) and they set the **damping target**, not the starting
rate. Day-of-week effects over the last 42 days are mild (Mon 0.96, Tue 0.86, Wed 1.15, Thu 1.03,
Fri 1.03, Sat 1.07, Sun 0.89), and the anchor is a Friday (1.03), so the anchor-week level is not a
day-of-week artefact; day-of-week-adjusted, the anchor week averages 64.4/day against the raw 64.7.

### 2.2 Composition — North Kivu is the engine, Ituri follows

INSP daily provincial confirmations, complete 7-day windows:

| component | 12–18 Sep | 19–25 Sep | **26 Sep – 2 Oct** | r₇ | r₁₄ | ×/week (7 d) | Rt (7 d) |
|---|---|---|---|---|---|---|---|
| **Ituri** | 304 | 223 | **272** | **+0.02838** | −0.00794 | ×1.220 | 1.50 |
| **North Kivu** | 156 | 118 | **151** | **+0.03523** | −0.00233 | ×1.280 | 1.63 |
| Haut-Uélé | 26 | 26 | **24** | −0.01143 | −0.00572 | ×0.923 | 0.83 |
| Tshopo | 13 | 5 | **5** | 0.00000 | −0.06825 | ×1.000 | 1.00 |
| Bas-Uélé | 2 | 2 | **1** | −0.09902 | −0.04951 | ×0.500 | 0.11 |
| Sud Ubangi | 0 | 1 | **0** | — | — | — | — |
| **extension** (all but Ituri) | 197 | 152 | **181** | **+0.02495** | −0.00605 | ×1.191 | 1.43 |
| **national** | 501 | 375 | **453** | **+0.02700** | −0.00719 | ×1.208 | 1.47 |

Incidence-weighted blends: **r₇ = +0.02701/day**, **r₁₄ = −0.00719/day**. The whole of the
extension's movement is North Kivu: Haut-Uélé, Tshopo and Bas-Uélé are flat or falling and Sud
Ubangi has notified nothing since 22 September.

**The mean-reversion discipline, kept.** The last four runs have each been pulled by the most
recent week and each has been corrected the week after. The discipline is therefore to **centre
each component between its 7-day and 14-day figures** — Ituri (+0.02838, −0.00794) → **+0.01022**;
extension (+0.02495, −0.00605) → **+0.00945** — and then shade on named evidence, not on the
7-day alone.

### 2.3 The laboratory control — this week it *amplifies* the rise

`npi_summary.json`, positives and samples per province per day. Window A = **19–25 Sep**,
window B = **26 Sep – 2 Oct** (7 complete days each):

| province | A samples/d | A pos % | **B samples/d** | **B pos %** | samples × | positivity × | reported × | **adjusted ×** | **r_adj /day** |
|---|---|---|---|---|---|---|---|---|---|
| **Ituri** | 200.4 | 15.89 % | **199.3** | **19.50 %** | ×0.994 | ×1.227 | ×1.220 | **×1.351** | **+0.04297** |
| **North Kivu** | 167.1 | 10.09 % | **148.6** | **14.52 %** | ×0.889 | ×1.440 | ×1.280 | **×1.535** | **+0.06125** |
| Haut-Uélé | 15.6 | 23.85 % | 16.7 | 20.51 % | ×1.073 | ×0.860 | ×0.923 | ×0.856 | −0.02221 |
| Tshopo | 6.3 | 11.36 % | 7.7 | 9.26 % | ×1.227 | ×0.815 | ×1.000 | ×0.903 | −0.01463 |
| Bas-Uélé | 6.4 | 4.44 % | 6.1 | 2.33 % | ×0.956 | ×0.523 | ×0.500 | ×0.362 | −0.14528 |
| **NATIONAL** | **395.9** | **13.50 %** | **378.4** | **17.10 %** | **×0.956** | **×1.267** | **×1.211** | **×1.363** | **+0.04428** |

(adjusted = reported × √(positivity ratio), Russell et al. 2020.)

**This is the exact reverse of the 2026-09-29 run.** A week ago throughput rose 10 % while
positivity fell, so the reported decline *understated* the true one. This week throughput fell
4.4 % while positivity rose 3.6 points in the two provinces that carry **93 %** of incidence, so
the reported rise **understates** the true one. The model nevertheless centres at
**+0.0087/day**, far *below* the reported +0.0270 and the adjusted +0.0443, because the
deliverable forecasts **reported** counts, because the damping toward the 28/35/42-day fits must be
respected, and because the flat baseline has been the hardest benchmark to beat on this outbreak.

**One caveat recorded against the Russell adjustment.** A falling sample count with rising
positivity is also what a *contracting, more selected* testing frame looks like. The documented
field evidence is consistent with both readings: Ituri supplied **no** infection-prevention or
hygiene kit to any household, health establishment or school on 30 September, 1 October or
2 October, and INSP attributes **10 unswabbed bodies on 2 October and 27 on 1 October** to the want
of inputs and of teams at Mandima or to family refusals. Either way reported cases rose 20.8 % with
no documented backlog, harmonisation or case-definition event inside the window.

### 2.4 Structural news — Alimbongo, and a province that has overtaken the epicentre on the day

INSP n° 141 (2 October) reports **Alimbongo (North Kivu)** as the only newly affected health zone
of the day, with **4 confirmed cases including 2 confirmed deaths** (CFR 50.0 %), taking North Kivu
to **17 of its 34 zones** and the country to **64 of 167**. It is the first new health zone since
Dungu on 18 September. Africa CDC's brief n° 132 confirms it independently. On the same day North
Kivu notified **33** confirmations against Ituri's 28 — the first time in this outbreak that the
epicentre was not the day's largest contributor — at **28.4 %** positivity on only 116 samples.
North Kivu's cumulative case fatality is **59.1 %** against 48.3 % nationally and 46.0 % in Ituri,
and INSP states explicitly on each of 27 September – 2 October that the province's case fatality is
above the national average.

Two further movements matter for §3.3 rather than §3.1: **Kayna** (first case 2026-09-04, last
2026-10-02) and now **Alimbongo** are in southern Lubero, i.e. the front has moved south within
North Kivu, while **Dungu** (Haut-Uélé, on the South Sudan border) has notified **nothing since
18 September** and **Sud Ubangi** (bordering CAR and the Republic of the Congo) **nothing since
22 September**.

### 2.5 Qualitative frame — what pushes each way

**Upward (control is losing ground where incidence is rising).**
North Kivu: contact follow-up **60.2 % on 2 October** (8 793 of 14 595 — almost two in five
contacts unseen), the weakest nationally; community-alert notification **39–43 %** on 29 Sep –
1 Oct (recovering to 71.7 % on 2 Oct); only **7 of 30** identified case households decontaminated
on 2 October (23.3 %), attributed to community resistance and a lack of teams and mobility;
**15 of 25** expected rings opened (60.0 %); four infection-prevention scorecard assessments at
Butembo returning a **mean score of 42 %**; **103 of 364** hospitalised patients (28.3 %) cared for
outside standards-compliant structures; intra-CTE mortality reported at 39 %; **vaccination of
front-line providers still not started** in the province; point-of-entry reporting completeness
down to **81.0 %** on 2 October; the security pillar restoring order at the Beni morgue on
1 October where a family was trying to recover a confirmed case's body by force.
Ituri: ring opening **42.4 → 55.9 → 56.1 → 62.1 → 53.8 %** across 28 Sep – 2 Oct, the last
attributed partly to **a strike of the teams at Bunia**; no infection-prevention kit supplied at
all on 30 Sep, 1 Oct, 2 Oct; **19, 15, 27 and 10 bodies unswabbed** on 28 Sep, 29 Sep, 1 Oct and
2 Oct; infection-prevention and safe-burial activities **suspended at Nizi for insecurity** on
28 September; persisting resistances at Bambu, Rwampara, Mangala and Fataki.
Nationally: health-care-worker infections rose **258 → 270** (12 more Congolese providers) between
29 September and 1 October; only **207 of 405** investigated suspected cases (51.1 %) were
transferred to a transit or treatment centre on 2 October; alert verification collapsed to
**57.9 %** on 30 September, leaving more than a thousand alerts raised that day unverified;
**two confirmed cases who absconded from the Tshopo treatment centre remained at home at Mangobo**
on 27–29 September; Bas-Uélé recorded **20 validated suspected cases and not one transfer**, still
has neither a standards-compliant treatment centre nor an ambulance, and ran out of diesel.
Inter-provincial seeding is documented twice: travellers from **Musienene** (29 Sep) and **Beni**
(30 Sep) in North Kivu were validated as suspected cases at the Mabakese point of control in
Mambasa, Ituri, and transferred.

**Downward (capacity is being built).**
Africa CDC records **12 health zones at ≥42 days without a confirmed case and 13 between 22 and 42
days** as of 29 September. Isolation capacity expanded on five fronts: the **Meteo** treatment
centre in Tshopo extended to 30 beds, the **Bafwasende** treatment centre and the **Kongakonga**
isolation unit under construction, the **Buta** transit centre under construction, and on 2 October
the North Kivu local security council **validated the construction of the Mabalako treatment centre
at Mangina**. Alert verification and investigation were near-complete on 2 October (99.9 % and
100 %). Point-of-entry screening ran **97.0–97.9 %** on traveller volumes of 251 000–275 000 a day,
with national POE reporting completeness 93.9–98.0 %. North Kivu acted on **all 51** of its
safe-burial alerts on 2 October and swabbed 51 bodies. Ituri's own last day fell back to **28**
confirmations at 16.4 % positivity from 49 at 16.8 %, and its share of cumulative cases keeps
sliding (76.3 % → **75.5 %**). INSP describes a **lull in Tshopo** on 1 and 2 October.

### 2.6 No pharmaceutical brake is assumed — and that is an assessment, not an omission

`pharma_summary.json` records WHO SAGE's conclusion of 19 August 2026 that the evidence remains
insufficient to support programmatic use of ERVEBO against Bundibugyo virus disease, which is
recommended for BVD **only within a research protocol**. The in-window evidence is of
**interruption, not of coverage**: a **temporary ERVEBO stock-out halted vaccination and research
activities in Ituri on 30 September**, no vaccination activity at all is reported for Ituri on
1 October, and on 2 October INSP reports only that vaccination of front-line providers and the
ERVEBO/Bundibugyo cross-immunity study were *evaluated*, with **no vaccination figure given** and
the front-line target still to be redefined so that **no coverage rate can be calculated**. Tshopo
remains in rupture of frozen ERVEBO at **42.3 %** of its target; Bas-Uélé stands at **8.7 %** of
its 13 202 target with cold-chain units **not operational** and neither a validated micro-plan nor
vaccination funds available (compassionate vaccination nevertheless started at Aketi on 1 October
and Viadana on 2 October, 11 and 13 people); **vaccination of front-line providers has not started
in North Kivu**, the province that is driving the rise. Sud Ubangi has 300 doses and PEP experts
deployed in Bulu, which is one reason that province has stayed silent. **Accordingly no
pharmaceutical-driven decline is built into any of the five deliverables.** The modelled brakes are
entirely non-pharmaceutical — case isolation, safe burial, contact tracing, points of control — and
those are exactly what the `control_consolidates` branch of §3.0 represents.

---

## 3. Deliverable-by-deliverable reasoning

### 3.0 The one latent model behind §3.1 and §3.2

Two components, each on its own exponential rate, both relaxing toward a common long-run rate,
under a soft reporting ceiling:

```
r_c(t) = r_inf + (r_c0 − r_inf)·e^{−(t−1)/τ}  (+ d_c after a change point)   c ∈ {Ituri, extension}
λ(t)   = (λ_I + λ_E) / (1 + ((λ_I+λ_E)/cap)³)^{1/3}
```

`LAM_I0 = 272/7 = 38.8571` and `LAM_E0 = 181/7 = 25.8571` are the **anchor week's average** daily
confirmations (26 Sep – 2 Oct). The **week-centring correction** introduced in the 2026-09-29 run
is retained: a week average belongs to the week's midpoint, three days before the anchor day, so
each component is back-projected with its own rate, `λ_c(0) = LAM_c0 · exp(3·r_c)`. With a
*positive* rate this now **raises** the day-0 level: median **66.475/day = ×1.0272** of the week
average, which sits between the observed last five days (65.2/day) and the observed last three
days (72.67/day).

| parameter | value | justification |
|---|---|---|
| `r_I ~ N(+0.0075, 0.0185)` trunc [−0.042, +0.052] | **below** Ituri's 7d/14d midpoint (+0.01022) | the positivity correction pushes up (Ituri adjusted +0.0430), but Ituri's final day fell to 28 confirmations at 16.4 % positivity from 49 at 16.8 %, and its share of cumulative cases keeps falling |
| `r_E ~ N(+0.0105, 0.0225)` trunc [−0.048, +0.066] | **above** the extension's 7d/14d midpoint (+0.00945) | all of the extension's movement is North Kivu, whose adjusted rate is +0.0613, which added Alimbongo and whose control indicators deteriorated; capped because Haut-Uélé (−0.0114), Tshopo (flat) and Bas-Uélé (−0.099) are not rising and Sud Ubangi is silent |
| `r_inf ~ N(−0.0105, 0.0130)` trunc [−0.042, +0.022] | the 28/35/42-day fits (−0.01494 / −0.01280 / −0.00698), mean −0.0116 | the medium-term tail the outbreak has held for five weeks |
| `τ ~ U(10, 26)` d | | relaxation time |
| `cap ~ logN(log 320, 0.32)` | raised 300 → 320 | the level itself rose; throughput 378/day against a network capacity above 4 700/day, so this binds only in the far upper tail |

**Incidence-weighted anchor rate**
`r = (38.8571·(+0.0075) + 25.8571·(+0.0105)) / 64.7143 = +0.00870/day = ×1.0628/week, Rt = 1.139`.
It sits between the 17-day fit (+0.00224) and the 14-day fit (+0.02133), and above the 21-day fit
(−0.00705). For scale, the 2007 Uganda outbreak's pre-intervention Rt was 1.55 and its
post-intervention Rt 0.50: this outbreak is, on the reported series, hovering either side of 1.

A change point occurs with probability **0.56** at `t ~ U(0.5, 24) d`, in three evidence-named
branches whose magnitudes are set against **measured** rates rather than chosen freely:

| branch | p | d_Ituri | d_extension | resulting component rate | evidence |
|---|---|---|---|---|---|
| **control_consolidates** | 0.22 | −0.032 | −0.032 | Ituri −0.0245, ext −0.0215 ≈ the 14d-on-14d rate (−0.0198), well short of the sharpest observed week (−0.0414) | 12 health zones ≥42 days silent and 13 at 22–42 days (29 Sep); five isolation sites under construction or extension including Mabalako/Mangina validated 2 Oct; alert verification and investigation 99.9 %/100 % on 2 Oct; POE screening 97.0–97.9 %; North Kivu acting on all 51 safe-burial alerts on 2 Oct; Ituri's last day down to 28 at 16.4 % positivity; Tshopo lull; Sud Ubangi silent since 22 Sep |
| **north_kivu_escalation** | 0.19 | +0.004 | **+0.042** | ext **+0.0525**, between North Kivu's reported 7-day (+0.0352) and its adjusted rate (+0.0613) | Alimbongo newly affected 2 Oct (4 cases, 2 deaths); North Kivu 33 confirmations against Ituri's 28 that day at 28.4 % positivity on 116 samples; contact follow-up 60.2 %; community alerts 39–43 %; household decontamination 23.3 %; front-line vaccination not started; 28.3 % of patients outside compliant structures; CFR 59.1 %; POE completeness 81.0 %; documented NK→Ituri traveller seeding on 29 and 30 Sep |
| **ituri_mandima_rebound** | 0.15 | **+0.034** | +0.006 | Ituri **+0.0415** ≈ its adjusted rate (+0.0430) | Ituri ring opening 42–62 % with a strike of the Bunia teams on 2 Oct; no IPC kit supplied on 30 Sep, 1 Oct, 2 Oct; 10–27 unswabbed bodies a day at Mandima; IPC and safe burial suspended at Nizi for insecurity; ERVEBO stock-out halting vaccination 30 Sep – 1 Oct |

Deaths per draw = `CFR · Σ_t [0.680·λ(t) + 0.320·λ(t−7)]`. The same-day weight `W_SAME = 0.680` is
set between the anchor week's measured community post-mortem-swab share (**160/228 = 0.70175**) and
the 14-day share (**266/404 = 0.65842**); community-swab deaths are confirmed the same day the case
is, so only the intra-CTE part carries the ~7-day lag. The `t ≤ 0` arm uses the **observed**
pre-anchor series (78, 49, 55, 53, 76, 76, 66), not a flat assumption.
`CFR ~ N(0.4950, 0.0500)` truncated [0.335, 0.660]: in the model's blend units the observed
14-day ratio is 404/(0.68·828 + 0.32·876) = 404/843.36 = **0.4791**, the anchor week's is
228/428.04 = **0.5327** and the previous week's 176/415.32 = **0.4237**. Reporting noise:
window-level negative-binomial overdispersion (k = **18** cases, **15** deaths — widened from 20/16
because the daily series ran 49–76 inside the new week and the 12/14-day fits disagree with the
28-day fit), a routine retrospective add-on ×1.005/×1.008, a lumpy-harmonisation event
(p = 0.14/0.16, +0.6–6.0 %), and model-immaturity inflation of 1.5 / 5.5 / 10.5 / 16.0 % of
log-scale SD at +1…+4 (raised from 1.2/5.0/9.8/15.0 % because `+1` is a 9-day window and the
regime itself is contested).

### 3.1 Numbers — 16 rows

Median path (`new` is per window; +1 spans **9** days, the rest 7):

| h | window | new cases | /day | cum cases | new deaths | /day | cum deaths | cum CFR | marginal CFR |
|---|---|---|---|---|---|---|---|---|---|
| +1 | 9 d | **610** | 67.8 | **9 052** | **296** | 32.9 | **4 376** | 0.4834 | 0.4852 |
| +2 | 7 d | **483** | 69.0 | **9 535** | **237** | 33.9 | **4 613** | 0.4838 | 0.4907 |
| +3 | 7 d | **478** | 68.3 | **10 013** | **236** | 33.7 | **4 849** | 0.4843 | 0.4937 |
| +4 | 7 d | **466** | 66.6 | **10 479** | **230** | 32.9 | **5 079** | 0.4847 | 0.4936 |

(The CSV's `cumulative` medians at +2…+4 are the medians of the cumulative **distribution** —
9 548 / 10 042 / 10 529 for cases and 4 620 / 4 864 / 5 106 for deaths — which are slightly above
the running sum of the `new` medians because the cumulative distribution is right-skewed. Only at
`+1` must the two coincide, and they do, at every quantile.)

**Arithmetic.** `cumulative = anchor + Σ new` holds **on every path** by construction
(`cum_c = C0 + cumsum(new_c)`), so at `+1` **every one of the 19 cumulative quantiles equals
8 442 + the corresponding new quantile** (asserted at all 19 levels for both metrics; e.g.
lo90 8 442 + 389 = 8 831, median 8 442 + 610 = 9 052, hi90 8 442 + 915 = 9 357). Cumulative ≥ anchor
and non-decreasing across horizons at every quantile (asserted).

Every cumulative CFR (0.4834–0.4847, pinned to the anchor's own 0.4833) and every marginal CFR
(0.4852–0.4937) lies inside the BDBV reference band **0.330–0.548** (asserted at all four horizons
for both), and the marginals sit between the observed 14-day value (0.4879) and the anchor week's
(0.5033).

**A flat, very slightly easing median.** From 64.71/day in the anchor week to a day-0 level of
66.5, then 67.8 → 69.0 → 68.3 → **66.6/day at +4**: the initial positive rate and the damping
toward `r_inf ≈ −0.0105` almost exactly offset each other, so the median is **a plateau at about
470–490 reported confirmations a week**, not renewed growth and not a resumed decline. That is the
honest centre of a week in which the 12/14-day fits say +0.02 to +0.04 and the 28/35-day fits say
−0.013 to −0.015.

**Benchmark placement of the +4 cumulative case distribution** (percentile of each baseline inside
this run's own predictive distribution):

| baseline | +4 cum cases | percentile |
|---|---|---|
| 14-day-on-14-day r = −0.01977 | 9 946 | 10.1 % |
| 28-day fit r = −0.01494 | 10 049 | 15.3 % |
| 35-day fit r = −0.01280 | 10 098 | 18.2 % |
| component blend 14-day r = −0.00719 | 10 236 | 27.3 % |
| 21-day fit r = −0.00705 | 10 239 | 27.5 % |
| 42-day fit r = −0.00698 | 10 241 | 27.7 % |
| **medRxiv ensemble, w = 0.85 on the flat baseline** | **10 362** | **36.3 %** |
| **flat 7-increment baseline, 64.71/day (no change at all)** | **10 383** | **37.9 %** |
| 17-day fit r = +0.00224 | 10 505 | 46.6 % |
| **this run's median** | **10 529** | **~50 %** |
| this run's anchor rate r = +0.00870 held constant | 10 721 | 61.2 % |
| 14-day fit r = +0.02133 | 11 235 | 84.4 % |
| week-on-week / component blend 7-day r = +0.02700 | 11 514 | 91.0 % |
| positivity-adjusted r = +0.04428 | 12 608 | 99.1 % |

**The single most consequential judgement of this run is that the flat baseline sits at the 37.9th
percentile** — i.e. a 62 % chance that four more weeks end *above* no-change. Last run the flat
baseline was at the 88th percentile and the realised +1 came in at the **87th** percentile of the
forecast: the model was far too confident of a decline. Placing the flat baseline just below the
median this week is the direct correction, and it also keeps the median within 1.4 % of the
medRxiv-favoured ensemble value (10 362 against 10 529) while the laboratory signal is carried in
the **upper** half (the week-on-week rate at the 91st percentile, not at the centre).

**Deaths.** The flat death baseline (32.57/day) sits at the **42.5th** percentile, the 21-day death
fit (−0.00693) at the **30.8th**, the 28-day death fit (−0.01799) at the **14.0th** and the
week-on-week death rate (+0.03698) at the **97.8th**. The death median therefore tracks just above
no-change, which is right because the death rise of the last week (+29.5 %) is partly the
*composition* effect of §3.4 — 70.2 % of confirmed deaths are now community post-mortem swabs,
against 60.2 % the week before — rather than a pure incidence effect.

**Intervals and how they change across horizons.** The 90 % band on **cumulative** cases widens
monotonically: **526 → 826 → 1 283 → 1 944** (asserted strictly increasing), because uncertainty in
the rate compounds and the model-immaturity inflation grows 1.5 → 16.0 %. The 90 % band on **new**
cases is 526 → 523 → 671 → 869 — flat from +1 to +2 in absolute terms only because `+1` is a
**9-day** window while `+2…+4` are 7-day windows. **Relative** to its own median it widens
monotonically: **86.2 % → 108.3 % → 140.4 % → 186.5 %** (asserted). At +1 the 90 % band on new
cases is **389–915** on a median of 610 — wide, and justified in §4.4 by the 0.706
`unreported_this_week` of §3.5 and by the 12/14-day-versus-28-day disagreement. All values are
non-negative integers.

**External cross-check on the level.** epiforecasts' own one-week-ahead forecast (cutoff
2026-09-27, released 2026-10-01) put the week to 2026-10-04 at **446 cases (90 % 312–615)** and
**238 deaths (90 % 177–309)** — i.e. **63.7 cases/day and 34.0 deaths/day**. This run's `+1` median
is **67.8 cases/day and 32.9 deaths/day** over 2026-10-03 … 10-11. The two are within 6 % on cases
and 3 % on deaths, which is reassuring given that the two models share no code and only one data
source. Their *Rt* (0.82, 90 % 0.55–1.15 on 2026-10-04) is nominally below my implied Rt of 1.14;
the difference is a timing convention — theirs is an Rt on the deconvolved **infection** curve,
which leads the reported curve by about two to three weeks and is therefore still dominated by the
declining mid-September period, while mine is a growth rate read directly off reported
confirmations. The two are consistent precisely because their own point forecast for reported cases
is flat.

### 3.2 Turning points — 40 rows

**Current dynamics, both metrics, read off their own series.** New **cases**: 84.43 → 71.57 →
53.57 → **64.71/day**; week-on-week r = **+0.02700/day**, ×1.208/week, **Rt 1.47**, doubling time
25.7 days; 12-day fit +0.03639 ± 0.01690, 14-day +0.02133 ± 0.01350, 17-day +0.00224 ± 0.01064,
21-day −0.00705 ± 0.00790, 28-day **−0.01494 ± 0.00481**; 14-day-on-14-day −0.01977. New
**deaths**: 43.29 → 34.14 → 25.14 → **32.57/day**; week-on-week r = **+0.03698/day**, ×1.295/week,
**Rt 1.67**; 14-day fit +0.02147 ± 0.01828, 21-day −0.00693, 28-day **−0.01799 ± 0.00556**;
14-day-on-14-day −0.02099. **The death curve rose slightly faster than the case curve week on week
and falls at essentially the same rate over 28 days** — the difference is the ~7-day lag on the
32 % intra-CTE component plus the composition shift toward community post-mortem swabs.

**Regimes are derived from the Numbers distribution, not from the median.** On each of the 300 000
latent paths the regime is classified by the **net** change of the weekly growth factor at the
**endpoint** of +k against now, `ḡ_k = (λ(t_k)/λ(0))^{7/t_k}` versus `g_now = exp(7·r_pre)`, and
the path weights are summed within each regime. Both `λ(0)` and `g_now` are the model's own
week-centred day-0 quantities, so the comparison is like-for-like. Up-then-down scores by where it
ends.

**Method change this run: the tolerance band narrows from ±7 % to ±5 %.** `g_now` has a median of
**1.0623**, i.e. the current regime is itself only about **+6 %/week**. A ±7 % band around 1.0623
runs from 0.993 to 1.136 and therefore **contains ḡ = 1.00**, so a genuine plateau would have been
scored as `continued_trend`. At ±5 % the band is [1.011, 1.115] and the four labels read:

* `continued_trend` — the mild rise of about **+6 %/week** persists;
* `plateau` — the growth **stops** (ḡ between 0.97 and 1.011) without the curve turning materially down;
* `peak_decline` — the curve turns **down** by at least 3 %/week (ḡ ≤ 0.97);
* `reacceleration` — the rise becomes materially **steeper** (ḡ > 1.115).

**DRC cases**

| h | continued_trend | reacceleration | plateau | peak_decline | **any_substantial_change** |
|---|---|---|---|---|---|
| +1 | 0.69 | 0.06 | 0.19 | 0.06 | **0.31** |
| +2 | 0.47 | 0.09 | 0.30 | 0.14 | **0.53** |
| +3 | 0.37 | 0.11 | 0.30 | 0.22 | **0.63** |
| +4 | 0.32 | 0.13 | 0.27 | 0.28 | **0.68** |

**DRC deaths**

| h | continued_trend | reacceleration | plateau | peak_decline | **any** | ≤ cases |
|---|---|---|---|---|---|---|
| +1 | 0.81 | 0.04 | 0.11 | 0.04 | **0.19** | ≤ 0.31 ✓ |
| +2 | 0.58 | 0.07 | 0.26 | 0.09 | **0.42** | ≤ 0.53 ✓ |
| +3 | 0.44 | 0.09 | 0.30 | 0.17 | **0.56** | ≤ 0.63 ✓ |
| +4 | 0.35 | 0.12 | 0.29 | 0.24 | **0.65** | ≤ 0.68 ✓ |

**Each metric's regime comes from its own series.** The death regime is measured on the death flow
`μ(t) = 0.680·λ(t) + 0.320·λ(t−7)` against `μ(0)` built the same way, so a change point reaches the
death series diluted by (1 − W_SAME) = 0.320 and delayed by a week. No hand-set attenuation is
applied; the ordering (deaths 0.19 vs cases 0.31 at +1, 0.65 vs 0.68 at +4) is produced
mechanically by that structural lag. All four regimes sum to exactly 1.00 at 2 dp,
`continued_trend + any_substantial_change = 1` by construction, and every value is interior.

**Why `any_substantial_change` is much higher than last week (0.68 vs 0.54 at +4).** A regime of
**+6 %/week** is intrinsically less durable than a regime of −14 %/week: it is close to the
boundary, the damping pulls every path toward `r_inf ≈ −0.0105` (= −7 %/week), and the
consolidation branch pulls 22 % of paths further down. By +4 the median path itself has
`ḡ_4 = 0.994` against `g_now = 1.063` — i.e. **the median path is itself a plateau**, which is why
`continued_trend` falls to 0.32 and `plateau + peak_decline` reaches **0.55** for cases and 0.53 for
deaths. `reacceleration` rises from 0.06 to 0.13 for cases, carried almost entirely by the
`north_kivu_escalation` and `ituri_mandima_rebound` branches and by the upper tail of `r_E`.

For the record, the **median-parameter path classifies itself**: with no change point and the
median `r_I = +0.0075`, `r_E = +0.0105`, `r_inf = −0.0105`, `τ = 18`, the day-0 level is 66.43/day
and `λ` runs 69.51 → 69.23 → 67.43 → **64.69/day** at the four horizon days, giving
`ḡ = 1.0359 / 1.0183 / 1.0046 / **0.9938**` against `g_now = 1.0628`, i.e.
**continued_trend, continued_trend, plateau, plateau**. That is the backbone the 300 000-path
distribution is spread around, and it is why `continued_trend` is the modal regime at +1 and +2 and
`plateau + peak_decline` is modal at +3 and +4.

**Coherence test for a flat median.** `plateau + peak_decline` — the two regimes that mean "the
rise stops" — is **0.25 / 0.44 / 0.52 / 0.55** for cases and **0.15 / 0.35 / 0.47 / 0.53** for
deaths, i.e. it overtakes `continued_trend` between +2 and +3, exactly where the median path's own
growth factor crosses below the tolerance band. `reacceleration < continued_trend` at every horizon
for both metrics (asserted).

### 3.3 Spillover — 9 neighbours + `ANY_NEIGHBOUR` = 80 rows

`source_countries = DRC`. Cumulative and non-decreasing by construction:
`p_i(+k) = 1 − (1 − p_i(+4))^{F_k}`, with **F derived from §3.1's mean latent daily path, not
chosen**: `F_k = Σ mean_flow[1..t_k] / Σ mean_flow[1..30]`. Because that path is now **flat rather
than declining**, the exportation hazard is essentially proportional to elapsed time:
`F = 0.289 / 0.522 / 0.759 / 1.000` against `0.300 / 0.533 / 0.767` for elapsed time alone (last
run, with a declining path, F was front-loaded at 0.309/0.552/0.780). Two detection-speed profiles
bracket it (`F_fast = 0.341/0.585/0.802/1.000`, `F_slow = 0.256/0.485/0.737/1.000`).
`local_transmission(+k) = imported(+k) · c_i · τ_k` with **τ = 0.26 / 0.47 / 0.63 / 0.76**, the
fraction of a 15.3-day serial interval's onward-generation-and-detection time elapsed by each
horizon (slightly longer than last run's 0.24/0.45/0.62/0.75 because the windows are 9/16/23/30
days rather than 8/15/22/29).

| neighbour | p(imported, +4) | prev run | c_i | profile | p(local, +4) | evidence, and the change |
|---|---|---|---|---|---|---|
| **Uganda** | **0.168** | 0.139 | 0.28 | const | 0.036 | **Up 21 %, and it takes the top slot.** Laplace on the realised silent period: last confirmed case 2026-06-21 → **103 days = 14.714 weeks**, `0.5/(14.714+1) = 0.031818`/week; intensity scale `64.7143 / (8 442/141) = 64.7143/59.872 = **1.08087**` — **back above 1** after falling below it last week. Corridor factor **×1.22** (raised from ×1.12): North Kivu's Rwenzori axis — **Beni, Mutwanga, Kyondo, Oicha, Mabalako** — faces the Kasindi/Mpondwe crossing and **every one of those zones was active to 1–2 October** while the province rose 28 %; North Kivu's point-of-entry reporting completeness fell to **81.0 %** on 2 October, the weakest nationally; a validated **live** suspected case **refused transfer** at the Mankoko 2 point of control (Mambasa) on 2 October. → h = **0.041957**/week. Against: Ituri's Uganda-facing zones are all silent (Aru 28 Aug, Aungba 20 Aug, Ariwara 17 Aug, Boga 24 Aug, Mahagi ended 27 Jul), Uganda's outbreak has been over since 28 July with a completed repeat readiness assessment and mobile laboratories at Bwera and Arua, and 97.0–97.9 % of 251 000–275 000 daily travellers were screened at the monitored crossings every day of the week. |
| **South Sudan** | **0.132** | 0.142 | 0.38 | slow | 0.038 | **Down 7 %, and it loses the top slot.** **Dungu has notified no case since 18 September — 14 days** — and Haut-Uélé itself fell 26 → 24 confirmations with positivity 23.85 % → 20.51 % on *more* samples (adjusted −0.0222). Against: INSP repeated "pursue cross-border surveillance with South Sudan" in its key messages on **every one of 27 September – 2 October**, Haut-Uélé's alert table was recorded as **all zeros on 29 September** although the province notified four confirmed cases that day, only 4 of its 7 health zones report infection prevention, and the population of the Gbonzunzu health area (Pawa) is recorded as hostile. Weak detection cuts both ways → `F_slow`, highest `c_i`. |
| **Rwanda** | **0.064** | 0.052 | 0.18 | fast | 0.009 | **Up 23 %, the largest proportional rise.** North Kivu reversed (118 → 151, positivity 10.09 % → 14.52 % on 11 % **fewer** samples) and the front moved **south within the province**: **Kayna** (active since 4 September, last case 2 October) and now **Alimbongo** (2 October) are in southern Lubero, the step before the Rutshuru/Goma axis. Damped because **Goma has reported no confirmed case since 2026-05-25**, Rwanda has a completed repeat readiness assessment, and the active North Kivu zones remain concentrated on the Beni–Butembo–Lubero axis well north of the border → `F_fast`, lowest `c_i` of the active corridors. |
| **Central African Republic** | **0.062** | 0.068 | 0.36 | slow | 0.017 | **Down 9 %.** **Sud Ubangi has notified no confirmed case since 22 September — 10 days** — and now has **300 ERVEBO doses and PEP experts deployed in Bulu**. Its reporting is thin but no longer absent: 53–57 alerts a day, and on 2 October its **first referral of the series**. Bas-Uélé is down to one confirmation in the week. Against: Sud Ubangi's contact denominator collapsed from 98 to 39–44 and the province still appears in **none** of the point-of-entry, infection-prevention, case-management or vaccination sections; Bas-Uélé recorded **20 validated suspected cases and not one transfer** on 2 October, has neither a compliant treatment centre nor an ambulance, ran out of diesel, and records strong resistance to post-mortem swabbing at Bomea (Buta). WHO's Priority 1B categorisation of 13 September stands. → `F_slow`. |
| **Republic of the Congo** | **0.046** | 0.050 | 0.30 | slow | 0.010 | **Down 8 %**, same Sud Ubangi silence; the province sits on the **Ubangi River** corridor and INSP repeated the Fluvial Corridor preparedness message on every day of the week. Further damped because **Tshopo is in a documented lull** (5 confirmations, INSP: "a lull compared with the previous 72 hours") — the fluvial corridor's other arm. → `F_slow`. |
| **Burundi** | **0.017** | 0.015 | 0.26 | slow | 0.003 | Up 13 % with North Kivu's reversal and the southward movement into Lubero; South Kivu's episode has been closed since 2026-05-29 and the province **transmitted no alert data at all on 2 October**, which is a detection gap rather than reassurance. Facing crossings still lack isolation → `F_slow`. |
| **Tanzania** | **0.013** | 0.011 | 0.20 | fast | 0.002 | Up with the national tide (intensity ×1.081) and the 30-day window; Lake Tanganyika/Kigoma, far from active zones; readiness assessment completed; Priority 2. |
| **Zambia** | **0.006** | 0.005 | 0.22 | fast | 0.001 | Marginal. Borders Haut-Katanga/Tanganyika, ~1 500 km from the epicentre. |
| **Angola** | **0.005** | 0.004 | 0.24 | fast | 0.001 | Marginal Congo-basin neighbour, inside INSP's "Fluvial Corridor" framing. |
| **ANY_NEIGHBOUR** | **0.420** | 0.401 | — | — | **0.112** | see below |

`ANY(imported)` = **0.146 / 0.247 / 0.339 / 0.420**; `ANY(local)` = **0.016 / 0.038 / 0.073 /
0.112**.

**The dependence assumption, stated and justified.** `ANY = 1 − ∏(1 − p_i)`, i.e. **independence
across neighbours**, computed from the **published 3-dp values** so the aggregate row is exactly
reproducible from the CSV (asserted to within 0.0015 at every horizon and both events).
Independence is defensible here because the nine hazards run through largely **disjoint
corridors** — Uganda through the Rwenzori (Kasindi/Mpondwe) and West Nile axes, South Sudan through
Haut-Uélé/Dungu, CAR and RoC through Sud Ubangi and the Ubangi River, Rwanda and Burundi through
the southern Kivus — and because the one genuinely **common** driver, DRC's national intensity, is
already inside every `p_i` through the shared `F` profile and the shared national tide. Any
residual positive dependence would push the true `ANY` **below** the independent value, so this
choice leans mildly high. Bounds hold at every horizon and both events (asserted): at +4,
`max p_i = 0.168 ≤ ANY = 0.420 ≤ Σ p_i = 0.513`. All values carry a 0.001 floor, so no neighbour is
published as impossible.

**Calibration against a Laplace frequency null.** The **eight never-affected** neighbours have
recorded **0 importations in 141 days = 161.1 country-weeks**, giving `0.5/162.1 = 0.003084` per
country-week. Two documented scalings: **×1.0809** for present intensity, and a frontier-exposure
factor **measured, not asserted** — the northern frontier (Haut-Uélé + Bas-Uélé) runs at 3.571/day
against its to-date mean 362/141 = 2.567/day = **×1.391**, the eastern frontier (North Kivu) at
21.571/day against 1 657/141 = 11.752/day = **×1.835**. Over the 34.29 country-weeks of the
four-week window:

| frontier factor | expected importations | P(any of the eight) | what it adds |
|---|---|---|---|
| ×1.39 | 0.1588 | **0.147** | measured northern-frontier intensification only |
| ×1.84 | 0.2103 | **0.190** | measured eastern-frontier (North Kivu) intensification |
| ×2.15 | 0.2457 | **0.218** | + Sud Ubangi's arrival on the CAR/RoC frontier |
| ×2.45 | 0.2800 | **0.244** | + the documented swabbing / POE / referral ascertainment failures |

These eight imply **0.302** (verified in code from the published 3-dp values), a margin of
**+23.8 %** over the most generous benchmark — **tighter than last run's +42 %**, deliberately so,
because the two structural events that justified the wider margin a week ago (Sud Ubangi's second
living case, Dungu's arrival) have both since gone quiet for 10 and 14 days respectively, while the
new structural event (Alimbongo) is on the **eastern** frontier and is already carried inside the
measured ×1.835 factor.

**Comparison with the published spillover model, recorded honestly.** Chamla et al. (cutoff
2026-06-22, 12-week horizon) give South Sudan **69.3 %**, Rwanda **8.6 %**, Burundi **2.0 %**,
converting to 4-week equivalents of **0.325 / 0.030 / 0.007**. Their 12-week window has now fully
elapsed with **zero** importations into South Sudan; their South Sudan figure is **2.5× mine** and
that documented over-prediction is why Dungu's arrival did not raise South Sudan and its silence
now lowers it. Their Rwanda and Burundi figures bracket mine (0.030 against my 0.064; 0.007 against
my 0.017), which is expected: their cutoff predates North Kivu's growth from a minor front to
1 657 cumulative cases.

### 3.4 Underreporting — present-state nowcast, 6 rows, no horizons

**One reporting-rate distribution per metric**, a **logit-normal** on `logit(r) ~ N(µ, σ)`, carried
through the *same* 19 quantiles into `underreporting_rate = 1 − r` (bounds swapped) and
`underreporting_factor = 1/r` (bounds swapped). Medians map to medians; the transforms are exact on
the underlying distribution and asserted at all 19 levels (the published factor is 1/r computed
from the full-precision rate and then rounded to 2 dp, so recomputing it from the published 3-dp
rate can differ by up to 0.0005/r² + 0.005 — the validator allows exactly that double-rounding gap
and nothing more).

| metric | µ = logit(median) | σ | median | 50 % | 90 % | factor (median, 90 %) | prev median |
|---|---|---|---|---|---|---|---|
| cases | 0.18053 | 0.470 | **0.545** | 0.466 – 0.622 | 0.356 – 0.722 | **1.83** (1.39–2.81) | 0.580 |
| deaths | 0.48954 | 0.490 | **0.620** | 0.540 – 0.694 | 0.422 – 0.785 | **1.61** (1.27–2.37) | 0.648 |

**Both medians are cut (cases −6.0 %, deaths −4.3 %).** Signals triangulated, and which way each
moved:

1. **Testing / laboratory — the dominant signal, and it REVERSED back to negative.** National
   throughput fell **395.9 → 378.4/day (−4.4 %)** while national positivity rose
   **13.50 % → 17.10 %**. Ituri (60 % of incidence) ran essentially the same number of samples
   (200.4 → 199.3) at **1.227×** the positivity; North Kivu ran **11.1 % fewer** samples at
   **1.440×** the positivity. Because reported cases *are* the day's laboratory positives
   (§1.3.4), finding more cases per sample on a static-to-shrinking sampling frame is a mechanical
   **loss** of case ascertainment. → **case rate down, materially.**
2. **Community deaths and death-based ascertainment — clearly negative, and this is the new
   signal.** The community post-mortem-swab share of confirmed deaths rose **60.2 % → 70.2 %**, and
   the post-mortem share of newly confirmed **cases** rose **28.3 % → 35.3 %**: **more than a third
   of newly confirmed cases are now people who were never detected alive.** Independently, INSP
   records that **122 of 425 (28.7 %)**, **128 of 514 (24.9 %)** and **115 of 405 (28.4 %)** of the
   suspected cases validated nationally on 30 September, 1 October and 2 October were validated
   **among the dead**. → **case rate down; death rate down less, because death-based
   ascertainment is precisely what still works.**
3. **Observed-vs-expected CFR — the constraint that ties the two metrics.** Crude CFR among
   confirmed = 4 080/8 442 = **48.33 %**, against a historical confirmed-case range of 33 % (Isiro
   2012) to 40 % (Bundibugyo 2007) and the EID 2026 adjusted estimate of 25.1–31.4 %. The adopted
   pair 0.545/0.620 implies `CFR_true = 0.4833 × 0.545/0.620 = ` **0.4248**, inside the reference
   band and **lower** than last run's 0.4328 — the right direction, because cutting the case rate
   by more than the death rate narrows the gap between reported and true CFR.
4. **Contact follow-up — clearly negative.** **73.1 % on 2 October** (23 876 of 32 654), with
   **North Kivu at 60.2 %** — almost two in five contacts unseen in the province with the highest
   case fatality — on a denominator that moved 30 159 → 30 751 → 32 363 → 31 092 → 32 654 in five
   days, and with published comparators that **do not reconcile** with the published series on
   27, 28, 29 September and 2 October. Contacts are where living cases are found early.
5. **Care-seeking, referral and access barriers — negative, with several documented events.** Only
   **207 of 405** investigated suspected cases (51.1 %) were transferred to a transit or treatment
   centre on 2 October. Ituri supplied **no** infection-prevention or hygiene kit on 30 September,
   1 October or 2 October and left **27 bodies unswabbed on 1 October and 10 on 2 October**; ring
   opening fell to **53.8 %** on 2 October partly because of **a strike of the teams at Bunia**;
   infection prevention and safe burial were **suspended at Nizi for insecurity** on 28 September.
   North Kivu decontaminated **7 of 30** identified case households. Bas-Uélé validated **20**
   suspected cases and transferred **none**, holding 16 suspects in non-compliant transit centres.
   **Two confirmed cases who absconded from the Tshopo treatment centre remained at home** at
   Mangobo. A validated live suspected case **refused transfer** at a Mambasa point of control on
   2 October.
6. **Reporting completeness — mixed, slightly positive on the formal indicators.** POE reporting
   completeness ran 95.0 / 84.8 / 97.0 / 97.0 / 98.0 / 93.9 % across 27 September – 2 October with
   97.0–97.9 % of travellers screened; alert verification and investigation were 99.9 % and 100 %
   on 2 October. Against: alert verification **collapsed to 57.9 % on 30 September**, the lowest of
   the series, leaving more than a thousand alerts unverified; Haut-Uélé's entire alert table was
   **zero on 29 September** although it notified four confirmed cases; **South Kivu transmitted no
   alert data at all on 2 October**; Ituri's community-engagement reporting covered **9 of its 28**
   affected health zones; the security pillar's section on 2 October carried its heading with **no
   activity reported at all**.

**Signals that could NOT be assessed**, and are therefore absent from the triangulation: there is
no in-repo serosurvey, no capture–recapture between the alert and laboratory streams, no line-list
of suspected cases never tested (the published "suspected cases" columns stop on 2026-08-05 and the
isolation census is an occupancy figure, not a testing denominator), and no symptom-onset
distribution. Their absence is why the 90 % band is **0.366 wide** on cases and **0.363** on deaths
rather than narrower.

**External check, and an explicit reconciliation this time.** The independent epiforecasts release
of 2026-10-01 (cutoff 2026-09-27) gives **8 116 confirmed** against cumulative **infections** of
16 297–19 667 (30 % CrI), i.e. a central reported share of infections of **0.451** (90 % band
0.318–0.665), with a stated underreporting factor of **1.5–3.1×**. That is a large downward
revision from their previous release (cutoff 2026-09-16: 7 475 against 12 473 = 0.599) and is the
fourth reason this run cuts both medians. **Their denominator is infections, mine is true cases by
symptom onset**, and infections ≥ symptomatic cases, so their share is a lower bound on mine. The
mapping is stated rather than hidden: with an asymptomatic/paucisymptomatic share of infections of
**α = 0.169**, `0.451/(1 − 0.169) = 0.543`, against this run's case median of **0.545**. α = 0.169
is the value that makes the two agree; it is reported as a **stated assumption**, and the
sensitivity is easy to read — α = 0.10 would give 0.501 and α = 0.25 would give 0.601, both inside
this run's 50 % interval (0.466–0.622). The previous run compared 0.580 against 0.599 without
making this mapping and so understated the agreement; this run makes it explicit.

### 3.5 Late reporting — recent-week backfill, 18 rows

Cohort = the cases **by symptom onset** and deaths **by date of death** in the week
**2026-09-28 … 2026-10-04** *that will eventually be reported as confirmed*. Never-reported cases
and deaths are **excluded by construction** — they belong to §3.4.

Everything is built from an explicit delay distribution whose mixture weights are **measured
in-repo** on the anchor week (26 September – 2 October), with

```
Φ_k = (1/7) Σ_{a=0}^{6} G( (a + 0.5 + 7k) / m )        a = days of the cohort week already elapsed
u0        = 1 − Φ_0            late_+k = Φ_k − Φ_{k−1}            still_+k = 1 − Φ_k
```

so `u0 = Σ late_+k + still_+4` and `still_+k = u0 − Σ_{j≤k} late_+j` hold **exactly on every
scenario** (asserted to 1e-9 in the model).

| metric | arm | weight | mean | SD | source of the weight |
|---|---|---|---|---|---|
| cases | detected alive | 0.93 × 0.64680 = 0.6015 | 4.0 d | 3.0 d | 1 − the post-mortem share |
| cases | found only at death | 0.93 × 0.35320 = 0.3285 | 10.5 d | 4.5 d | **160 of the anchor week's 453 new confirmed cases (35.32 %) were community deaths confirmed by post-mortem swab**, i.e. never detected alive (28.27 % the week before); onset-to-death ≈ 8–9 d (NEJM 2014) plus interception and confirmation |
| deaths | intra-CTE | 0.93 × 0.29825 = 0.2774 | 0.6 d | 0.8 d | **68 of 228 (29.83 %)**; the patient is already confirmed, so the death is reported the day it occurs |
| deaths | community post-mortem swab | 0.93 × 0.70175 = 0.6526 | 2.8 d | 2.6 d | **160 of 228 (70.18 %)**; needs interception and a post-mortem swab |
| both | administrative / zone-reporting gap | **0.07** (raised from 0.06) | 14 d | 9 d | on 2 October the security pillar reported no activity at all, only 4 of Haut-Uélé's 7 health zones reported infection prevention, Ituri's community-engagement reporting covered 9 of its 28 affected zones, only 2 of the 7 provincial health divisions reported safeguarding, South Kivu transmitted no alert data, and on 30 September alert verification fell to 57.9 % leaving >1 000 alerts unverified |

Uncertainty enters as a **delay-scale multiplier** `m = exp(σ·z) × (1 + lump)`, `z ~ N(0,1)`,
`σ = 0.33` (cases) / `0.35` (deaths) — both widened slightly from 0.32/0.34 because of the
30 September verification collapse and the unreconcilable contact-follow-up comparators, which are
direct evidence of the non-stationarity Höhle & an der Heiden warn about — with a 0.19-probability
lump of +25–90 %; 200 000 scenarios. Because `u0` and every `still_+k` are monotone in `m`, the
quantile vectors of all three quantities come from the **same** scenario ordering, so
`still_unreported` is non-increasing in k **at every one of the 19 quantile levels** and never
exceeds `unreported_this_week` (both asserted).

| metric | Φ₀ (reported by 10-04) | `unreported_this_week` | `late_report` +1 / +2 / +3 / +4 | `still_unreported` +1 / +2 / +3 / +4 |
|---|---|---|---|---|
| **cases** | 0.294 | **0.706** (90 % 0.519–0.857) | 0.449 / 0.186 / 0.049 / 0.011 | 0.252 / 0.065 / 0.016 / 0.005 |
| **deaths** | 0.654 | **0.346** (90 % 0.216–0.514) | 0.281 / 0.040 / 0.014 / 0.006 | 0.064 / 0.025 / 0.011 / 0.005 |

Median identity check: cases 0.449 + 0.186 + 0.049 + 0.011 + 0.005 = **0.700** against u0 = 0.706
(the specification's "approximately for the medians" — the gap is the skew of the scale
multiplier); deaths 0.281 + 0.040 + 0.014 + 0.006 + 0.005 = **0.346** against u0 = 0.346.

**Both cohorts backfill slightly more slowly than last week**, cases `u0` 0.689 → **0.706** and
deaths 0.317 → **0.346**, for two measured reasons: the case cohort's "found only at death" arm
grew from 32.2 % to 35.3 %, and the death cohort's slower community post-mortem arm grew from
62.9 % to 70.2 %. Deaths still backfill far faster than cases, because the cohort is keyed to
**date of death**: an intra-CTE death is reported the day it happens and a community death needs
only interception and a post-mortem swab, whereas a case keyed to **symptom onset** waits the whole
onset-to-death interval whenever it is found only at death.

**Signals that could NOT be assessed:** there is no in-repo reporting triangle (no line-list of
onset date × report date), no published revision history for the daily series, and no symptom-onset
distribution, so the delay means and SDs are set from the measured route mixture plus the
literature onset-to-death interval rather than estimated. That is the reason for the wide scale
uncertainty and for the 90 % band on `unreported_this_week` of **0.519–0.857** (cases) and
**0.216–0.514** (deaths).

---

## 4. Cross-deliverable coherence

Every item below is **asserted in `validate_2026-10-06.py`** (3 731 assertions, all pass).

**4.1 Numbers ↔ turning points.** The regime probabilities are computed from the **same 300 000
latent paths** that produce the Numbers distribution: each path's new-case (and, separately,
new-death) trajectory is classified into one of four regimes and the path weights are summed — the
median is never classified on its own. The median case path is **flat** (67.8 → 69.0 → 68.3 →
66.6/day), so `continued_trend` starts at 0.69 but decays to 0.32 by +4, and `plateau +
peak_decline` (0.25 / 0.44 / 0.52 / 0.55 for cases) overtakes it between +2 and +3 — exactly where
the median path's own `ḡ_k` falls out of the ±5 % tolerance band around `g_now = 1.062`. The flat
median and `any_substantial_change` rising to 0.68 are the same fact read twice: a **+6 %/week**
regime is close to the boundary and is therefore intrinsically fragile, far more so than last
week's −14 %/week regime (whose `any` reached only 0.54).

**4.2 Numbers ↔ underreporting.** The Numbers deliverable forecasts **reported** counts, so
ascertainment enters it only through *changes* in reporting over the window. **This run assumes
stable ascertainment across 2026-10-03 … 2026-11-01**, with the caveat that it has just
deteriorated: throughput fell 4.4 % while positivity rose 3.6 points, and the post-mortem share of
confirmed cases rose from 28.3 % to 35.3 %. Stability is nevertheless the right central assumption
because the binding constraint is field **sample submission**, not laboratory capacity (378/day
against >4 700/day), because POE completeness is at 93.9–98 %, and because nothing in-repo signals a
change of case definition or testing strategy inside the window. If ascertainment instead continued
to deteriorate, reported counts would **under**state true incidence and the reported series could
fall while transmission rose — that possibility is carried in the `control_consolidates` branch's
share of the **lower** tail, and the converse (an ascertainment recovery that mechanically lifts
reported counts) in the two escalation branches. The reported death-to-case relationship is kept
consistent with the different ascertainment of the two metrics: reported cumulative CFR is pinned
at **0.4834–0.4847** across all four horizons (the anchor's own 0.4833), and
`CFR_true = 0.4833 × 0.545/0.620 = 0.4248` — the *reported* CFR overstates the *true* CFR by
precisely the case-vs-death ascertainment ratio **0.879**, and both lie inside the BDBV band
0.330–0.548 (asserted for every horizon, cumulative and marginal). The model's `W_SAME = 0.680` and
§3.5's death delay mixture are built from the **same measurement** (160/228 and 266/404) used in
three deliverables.

**4.3 Late reporting ↔ underreporting.** The two partition the missing reports cleanly: §3.4 covers
reports that **never** arrive, §3.5 the **delay** among reports that do. `still_unreported_+4` is
the share of the cohort arriving **after** four weeks (cases 0.005, deaths 0.005) and is therefore
far below the never-reported share (cases **0.455**, deaths **0.380**) — a different quantity, and
asserted to be strictly smaller. The required cross-check, **implied share of the cohort's TRUE
cases reported by +k = `reporting_rate × (1 − still_unreported_+k)`** (assuming the cohort's
ascertainment matches §3.4):

| +k | cases | deaths |
|---|---|---|
| +1 | 0.545 × (1 − 0.252) = **0.408** | 0.620 × (1 − 0.064) = **0.580** |
| +2 | **0.509** | **0.605** |
| +3 | **0.536** | **0.613** |
| +4 | **0.542** | **0.617** |
| ceiling (ever reported) | 0.545 | 0.620 |

Both series rise monotonically and approach but never exceed their ever-reported ceilings
(asserted) — exactly what a partition requires. **Backfill is therefore never double-counted as
permanent undercount.** The numbers are plausible: four weeks after the cohort week, between 54 %
and 62 % of the week's true cases and deaths are on the books, the rest permanently missing.

**4.4 Late reporting ↔ numbers.** The two are made consistent **in volume**, not just in spirit.
The cohort week (28 Sep – 4 Oct) will eventually report roughly **470** cases at the current level;
`u0 = 0.706` leaves **≈332** of them still to arrive after 4 October, of which `late_+1 = 0.449` →
**≈211** arrive in the week to 2026-10-11. The Numbers `+1` window (3–11 October, 9 days) has a
median of **610** new reported cases, so that single cohort's backfill is **35 %** of it; the rest
is the early reporting of the 5–11 October onset cohort plus the thinner tails of earlier cohorts.
Those magnitudes are mutually consistent in a steady-delay system, which is the check this
reconciliation demands.

**The recent rise is read in that light, and the reading is explicit: it is NOT a backfill
artefact.** The DRC daily series is a **report-date** series — INSP publishes each day's
confirmations that day, and the chain reconciles exactly against the CSV on all 35 checked days
(§1.3.1) and against the laboratory table on all 98 province-days (§1.3.4) — so it is complete as
published and carries no right-truncation. The right-truncation of §3.5 lives entirely in the
*onset-date* view. The high days of 30 September and 1 October (76 and 76) and the lower day of
2 October (66) are therefore either real or day-to-day noise; the day-of-week table (ratios
0.86–1.15) says they are mostly noise, and 30 September was a Wednesday (the 1.15 day). That is
precisely why the model anchors on the **complete week 26 September – 2 October** (64.71/day)
rather than on the last three days (72.67/day), and why the widened negative-binomial dispersion
(k = 18) rather than a trend shift carries the within-week swing. The `+1` band of **389–915** on a
median of 610 — a 90 % width of **86 %** of the median — is the honest price of a
`unreported_this_week` of 0.706 and a 12/14-day fit that disagrees with the 28-day fit.

**4.5 Spillover ↔ the rest.** Same anchor (2026-10-02), same hotspot read, same qualitative frame.
Four explicit links:
(i) **The time profile `F` is derived from §3.1's mean latent path**, not chosen. Because that path
is now **flat** rather than declining, `F = 0.289/0.522/0.759` is almost exactly elapsed time
(0.300/0.533/0.767) — last week's front-loading has disappeared, and that is a direct consequence
of §3.1's change of shape.
(ii) **Rising numbers near a border raise that neighbour.** North Kivu's reversal (118 → 151
confirmations, positivity 10.09 % → 14.52 % on 11 % fewer samples), the activity of the entire
Rwenzori axis to 1–2 October and the southward movement into Lubero (Kayna, Alimbongo) are the
single reason **Uganda rises 21 %** (to the top slot) and **Rwanda 23 %** (the largest proportional
rise), with Burundi +13 % and Tanzania/Zambia/Angola up with the national tide (intensity ×1.081).
(iii) **Falling numbers near a border lower one.** Haut-Uélé's 26 → 24 confirmations with falling
positivity and **Dungu's 14-day silence** cut **South Sudan 7 %** despite six consecutive days of
INSP cross-border messaging; **Sud Ubangi's 10-day silence**, its 300 ERVEBO doses and deployed PEP
experts, and Tshopo's documented lull cut **CAR 9 %** and **RoC 8 %**. Sud Ubangi enters §3.1 as
0.00 confirmations/day, so its effect on the Numbers deliverable is nil while its effect on
spillover is decisive; that asymmetry is the point of running the five together.
(iv) **Underreporting feeds spillover.** The §3.4 signals — 51.1 % of investigated suspects not
transferred, North Kivu's POE completeness at 81.0 %, Bas-Uélé's 20 validated suspects and zero
transfers, 10–27 unswabbed bodies a day in Ituri — are why the eight-neighbour aggregate is held
**+23.8 %** above its own frequency benchmark rather than cut to it. Equally, the fact that the two
structural events of last week have gone quiet is why that margin is +24 % this week rather than
the +42 % of last week.

**4.6 The three tensions, stated rather than hidden.**
*(a) The 12/14-day fits are +0.036/+0.021 while the model centres at +0.0087.* Resolved in §2.1 and
§2.2 by the mean-reversion discipline: each component is centred between its 7-day and 14-day
figure and then shaded on named evidence. The disagreement is priced into `NB_K_C = 18`, the two
escalation branches (p = 0.34 combined) and the 0.13 reacceleration probability at +4 — not into
the centre. If this is wrong, it is wrong in the direction of being too low, as last week's was.
*(b) The flat baseline sits at the 37.9th percentile although the medRxiv evaluation favours it
with w ≈ 0.85.* Recorded in §3.1. The model is 1.4 % above the medRxiv-weighted ensemble value at
+4, which is as close as a mechanistic model can reasonably sit to a pure baseline while still
carrying a positive current rate. This is the judgement most likely to be wrong and the one to
revisit first next week.
*(c) The implied true CFR (0.4248) is still above the historical confirmed-case sub-band
(0.33–0.40).* Recorded, improved, not resolved. It is inside the full reference band 0.330–0.548
and **lower** than last run's 0.4328. The residual gap is attributed to a care context — 70 % of
confirmed deaths now found in the community, North Kivu holding 28 % of its patients outside
standards-compliant structures with intra-CTE mortality at 39 % and a provincial case fatality of
59.1 %, Bas-Uélé without a compliant treatment centre at all — that has no analogue in the two
small, intensively investigated historical outbreaks defining the band.

---

## 5. What happened to the 2026-09-29 forecast, and what changed because of it

The prior run's `+1` window was 2026-09-26 (exclusive) → 2026-10-04, 8 days. Six of those eight
days are now in hand (27 September – 2 October); the realised 6-day totals are extrapolated to
8 days at the realised rate for comparison.

| prior +1 (window 2026-09-26 … 10-04, 8 days) | lo90 | median | hi90 | observed | percentile |
|---|---|---|---|---|---|
| new cases | 252 | **385** | 565 | **375 over 6 days → ≈500 over 8** | **≈87th** |
| new deaths | 122 | **199** | 307 | **179 over 6 days → ≈239 over 8** | **≈75th** |
| cumulative cases @ 10-04 | 8 319 | **8 452** | 8 632 | **8 442 @ 10-02 → ≈8 567 @ 10-04** | between hi70 and hi80 |
| cumulative deaths @ 10-04 | 4 023 | **4 100** | 4 208 | **4 080 @ 10-02 → ≈4 140 @ 10-04** | ≈hi50 |

**Verdict.** Both outcomes stayed inside the 90 % bands, but **the prior run's decline was wrong in
direction**: it forecast 48.1 cases/day and the week realised 64.7/day. Cases came in at about the
**87th** percentile and deaths at about the **75th**. The regime the prior run gave the highest
probability (`continued_trend` = a continuing decline, 0.88 at +1) is **not** what happened; on this
run's own definitions the week that followed was a **reacceleration**. The prior spillover forecast
held: no neighbour recorded an importation, against a prior `ANY(imported, +1)` of 0.139.

**Five changes made as a direct result.**

1. **The centre moved from −0.0222/day to +0.0087/day**, and the flat baseline moved from the
   **88th** percentile to the **37.9th**. The prior run's own stated worry — that it had put the
   flat baseline too far into the tail while the medRxiv rolling-origin evaluation favours it with
   w ≈ 0.85 — was exactly the failure mode that materialised, twice running now (the 2026-09-22 run
   came in 9.4 % high with the flat baseline at the 75th percentile; the 2026-09-29 run came in
   ~30 % low with it at the 88th). The discipline adopted is to keep the flat baseline **near the
   median** unless the laboratory table contradicts it, which this week it does not — it points the
   other way.
2. **The laboratory control is now allowed to set the direction of the shading, not just the
   width.** Last week it corroborated a decline and the model still centred above the adjusted
   rate; this week it corroborates a rise and the model centres well below it. The asymmetry is
   deliberate — reported counts are what is forecast — but the *sign* of the shading now follows
   the positivity signal in both directions.
3. **The branch structure was rebuilt around North Kivu.** `extension_reescalation` (generic,
   p = 0.12) became **`north_kivu_escalation`** (p = 0.19) with its magnitude pinned between North
   Kivu's reported and positivity-adjusted rates, because the province, not Bas-Uélé or Sud Ubangi,
   is what moved.
4. **The turning-point tolerance narrowed from ±7 % to ±5 %**, because `g_now` is itself only
   +6 %/week and the wider band would have scored a genuine plateau as "the current regime
   persists".
5. **Underreporting was cut on four independent signals** (§3.4) and, for the first time, the
   epiforecasts comparison was made **commensurable** by stating the asymptomatic share that maps
   infections onto cases by symptom onset, instead of comparing two different denominators.

One thing was deliberately **not** changed: the week-centring correction of §3.0, which is a
structural de-biasing and is now working in the opposite direction (with a positive rate it
*raises* rather than lowers the day-0 level).

**And one honest correction to the diagnosis.** It is tempting to blame the 2026-09-29 miss on a
departure from the mean-reversion discipline, but the arithmetic does not support that: the strict
7d/14d midpoints for that run were Ituri −0.02120 and extension −0.03405, blending to
**−0.02618**, which is *more* negative than the −0.02222 the run actually used. The discipline, by
itself, would have made that forecast **worse**. The real error was upstream of the shading: the
run treated a one-week positivity signal as decisive evidence about **direction** and therefore
kept the flat baseline at the 88th percentile. The correction adopted here is accordingly about
**where the flat baseline sits in the distribution** (item 1), not about the component-averaging
rule.

---

## 6. Self-check summary

`python3 forecasts/all/scripts/validate_2026-10-06.py` → **ALL 3 731 ASSERTIONS PASS**, covering:

* **the shared frame re-derived from the repository** — the anchor as the latest date the CSV
  reports either metric (2026-10-02 = 8 442/4 080), the anchor-week increments (453/228) and the
  previous week's (375/176), the four horizon dates as the first four Sundays strictly after
  `forecast_date`, `days_from_anchor` recomputed from those dates (9/16/23/30),
  `current_week_ending` as the latest Sunday on or before `forecast_date` (2026-10-04), and
  `horizon_week_ending = current_week_ending + 7k = horizon_date` at every +k;
* **Numbers** — exact header (19 quantile columns), 16 rows, `country = DRC`, ascending intervals on
  every row, non-negative integers, `cumulative ≥ anchor`, cumulative non-decreasing across
  horizons at every quantile, **`+1` cumulative = anchor + `+1` new at every one of the 19
  quantiles** for both metrics, cumulative 90 % widths strictly widening (526 → 826 → 1 283 →
  1 944), relative new-case 90 % widths strictly widening (86.2 → 108.3 → 140.4 → 186.5 %), and
  cumulative **and** marginal CFR inside 0.330–0.548 at every horizon;
* **Turning points** — exact header, 40 rows, four regimes summing to 1.00,
  `continued_trend + any_substantial_change = 1`, `any = plateau + peak_decline + reacceleration`,
  every value strictly interior, exactly 2 dp, death `any` ≤ case `any` at every horizon, and
  `reacceleration < continued_trend` for **both** metrics at every horizon;
* **Spillover** — exact header, 80 rows, `source_countries = DRC`, the exact nine-country neighbour
  set plus `ANY_NEIGHBOUR`, non-decreasing across +1…+4 for both events, `local ≤ imported` for
  every country including `ANY_NEIGHBOUR`, `max p_i ≤ ANY ≤ min(1, Σ p_i)`, `ANY = 1 − ∏(1−p_i)`
  reproducible from the published 3-dp values to within 0.0015, and exactly 3 dp;
* **Underreporting** — exact header, 6 rows, **no horizon or days_from_anchor columns**, ascending
  intervals, `underreporting_rate = 1 − reporting_rate` and `underreporting_factor =
  1/reporting_rate` at the **reversed** quantile positions (all 19, both metrics; the factor within
  the admissible double-rounding gap 0.0005/r² + 0.005), no quantile at 0 or 1, case rate below
  death rate, implied true CFR inside the BDBV band, 3 dp for rates and 2 dp for the factor;
* **Late reporting** — exact header, 18 rows, `horizon = 0` for `unreported_this_week` with
  `horizon_week_ending = current_week_ending`, fractions in [0,1] at 3 dp, ascending intervals,
  `still_unreported` non-increasing in k **at every one of the 19 quantile levels**,
  `still_+1 ≤ unreported_this_week` at every quantile, the median identity
  `u0 = Σ late_+k + still_+4` within 0.02 (cases 0.700 vs 0.706; deaths 0.346 vs 0.346 — the exact
  identities hold to 1e-9 on every scenario, asserted inside the model), every implied share
  `reporting_rate × (1 − still_+k)` rising in k and bounded by the ever-reported rate, and
  `still_+4` strictly below the never-reported share for both metrics;
* **cross-deliverable** — identical `forecast_date` (2026-10-06) and `anchor_date` (2026-10-02)
  across all five CSVs, identical `(horizon, days_from_anchor, horizon_date)` triples
  `(+1, 9, 2026-10-11) (+2, 16, 2026-10-18) (+3, 23, 2026-10-25) (+4, 30, 2026-11-01)` across
  numbers / turning points / spillover, and late-reporting horizon weeks matching the horizon dates.

**One finding reported rather than silently fixed.** The published `underreporting_factor` is
`1/r` computed from the full-precision reporting rate and then rounded to 2 dp, while the published
`reporting_rate` is the same rate rounded to 3 dp. A reader recomputing `1/0.396` gets 2.53 where
the CSV publishes 2.52. This is double rounding, not an inconsistency in the transform: both
columns are exact monotone transforms of the same logit-normal distribution, evaluated at the same
19 percentiles, and the gap is bounded by `0.0005/r² + 0.005` (at most 0.009 at the lo90 end,
0.006 at the hi90 end). The validator asserts that bound explicitly rather than a magic tolerance.
No value was changed.

## 7. Headline changes versus the 2026-09-29 run

| quantity | 2026-09-29 | **2026-10-06** |
|---|---|---|
| anchor | 8 067 / 3 901 @ 09-26 | **8 442 / 4 080 @ 10-02** |
| complete-week national rate | 56.43/day (−16.3 %) | **64.71/day (+20.8 %)** |
| national sample throughput | 414.4/day (+10.1 %) | **378.4/day (−4.4 %)** |
| national positivity | 13.58 % (falling) | **17.10 % (rising)** |
| positivity-adjusted rate | −0.0456/day | **+0.0443/day** |
| modelled anchor rate | −0.02222/day (Rt 0.70) | **+0.00870/day (Rt 1.14)** |
| flat baseline's percentile | 88.0 % | **37.9 %** |
| +4 cumulative cases, median | 9 275 @ 2026-10-25 | **10 529 @ 2026-11-01** |
| verdict on the trend | laboratory-corroborated decline | **laboratory-corroborated stall and reversal; modelled as a plateau** |
| case reporting rate (median) | 0.580 | **0.545** |
| death reporting rate (median) | 0.648 | **0.620** |
| `ANY_NEIGHBOUR` imported, +4 | 0.401 | **0.420** |
| top spillover neighbour | South Sudan 0.142 | **Uganda 0.168** |
