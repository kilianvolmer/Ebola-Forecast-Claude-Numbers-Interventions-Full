# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak, DR Congo

**forecast_date** 2026-11-10 (Tuesday) · **information cutoff** 2026-11-10T00:35Z (the pipeline
refresh stamp carried by every in-repo input of this run)
**current_week_ending** 2026-11-08 (epi week 45, Mon 2 Nov – Sun 8 Nov 2026)
**anchor_date** 2026-11-07 (Saturday) · **anchor** 10 920 confirmed cases / 5 323 confirmed deaths
**country** DRC only
**Output** `forecasts/future_underreporting/2026-11-10_full.csv` (18 rows, CRLF, header
byte-identical to the 2026-11-03 file; 3 717 bytes)
**Model code** `reasoning/code/2026-11-10_nowcast_delay_model.py`
(standard library only — no numpy/scipy in this environment; 120 000 parameter replicates,
seed 20261110, delay probabilities evaluated analytically inside each replicate; runs in ~1 min)
**Prior run scored against** `forecasts/future_underreporting/2026-11-03_full.csv` and
`reasoning/2026-11-03_future-underreporting-full.md`. No `prior_forecasts/` mount exists in this
working tree; the previous profile is read from the repository and scored inside the script (§10
of its printed output, reproduced in §7 below).

This estimates **recoverable reporting delay (backfill)** for epi week 45: of the DRC cases and
deaths of that week **that will eventually be reported as confirmed**, what share was missing from
the report covering that week, and what share arrives as **late reports** in each of the following
four weeks. It is **not** a four-week count forecast, and it **excludes cases and deaths that are
never reported at all** — those belong to the separate underreporting task in
`forecasts/underreporting/`.

> **Denominator.** As since the 2026-09-29 run, the denominator is the cohort that will
> *eventually be reported*, and the `+4` value is the share arriving **after** four weeks
> (very late reports, **not** never-reported ones).

---

## 0. The week in one paragraph

**Every front-end indicator the previous run banked as improving went into reverse at once, and
the one batch this model has been watching stayed exactly where it was.** National contact
follow-up fell from a Tue–Fri mean of **85.7 % to 81.2 % (−4.58 pp)** — the largest weekly
deterioration of this run series — with a **−7.2 pp single-day collapse to 75.4 % on 6 November**,
whole health zones' contact lists unseen (Mangala 659, Vuhovi 587, Lubero 301, Kayna 141) and the
denominator itself falling 38 054 → 33 053 because Sud-Ubangi transmitted nothing. Ituri's
safe-burial completion fell **72.5 % → 58.9 %** on the same published indicator on which the prior
run had banked a +5.0 pp gain, and its post-mortem swab completion **75.6 % → 69.0 %**. Ituri's IPC
ring opening fell **79.1 % → 69.7 %**; no ring at all could be opened at Isiro. On 6 November alert
verification slipped to **92.3 %** and the alert table recorded **262 validated suspects not
investigated** while the same report's narrative claimed 100 %. The strike channel widened into a
fourth province (Magambe point of control at a standstill 1–5 Nov, five Haut-Uélé points not
reporting, a strike threat on its treatment centres), and a **security-stoppage channel opened**:
Bafwasende's response activities are **stopped**, a treatment centre at Kabondo was **invaded to
seize a body**, a further seizure was attempted at Bafwasende with a community relay's house
burned, and an ADF attack on the night of 5–6 November **emptied an observation site of high-risk
contacts** in Beni territory. Three laboratories had equipment or power failures that left samples
**outright unanalysable**, and two provinces transmitted no laboratory data at all. Against that,
only two things point the other way: laboratory throughput **expanded again** (tests per confirmed
case +5.1 %) and both metrics are now **clearly decreasing** (cases −4.7 %, deaths −8.8 % w/w), so
the dynamical-bias correction shortens. Meanwhile the **+314-death Ituri harmonisation of 29
October has still not entered the national series** — eight consecutive reporting days of a smooth
21–38/day chain at a CFR printed 48.7–48.8 % — while last week's 2026-10-30 death hole **filled
with the pre-harmonisation 5 058**.

Net: **cases' `unreported_this_week` 0.794 → 0.802 with a visibly fatter tail (`s4` 0.122 →
0.134); deaths' 0.878 → 0.883, tail 0.205 → 0.217.** The case median moved further this week than in
any run since 6 October, and it moved because **six distinct indicators pointed the same way at
once**, not because any one of them did.

---

## 1. Scope

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes — the only country forecast** | `spread_summary.json` entry 0: INSP SitRep N°177 (reporting day 7 Nov) records 41 new confirmed cases and 21 confirmed deaths across Ituri, Nord-Kivu and Haut-Uélé; the outbreak remains active in eight provinces, 67 of 178 health zones (37.6 %), 247 of 3 104 health areas |
| Uganda, Kenya, Nigeria, United Kingdom and any other | **excluded** | The task scope for this run is `country = DRC` only. Other countries enter only through the separate spillover forecast. |

---

## 2. Evidence read — every current-outbreak figure traces to an in-repo file

### 2.1 Numerical series and its provenance

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → **2026-11-07** (169 dated rows). Last row **10 920 / 5 323**, matching the runtime
  contract; the script asserts this.
* **`anchor_date` is derived, not assumed**: the latest date on or before `forecast_date` carrying
  either cumulative metric is **2026-11-07**.
* **`current_week_ending` is derived from the calendar, not assumed.** The contract rule is *the
  latest Sunday on or before `forecast_date`*. 2026-11-10 is a Tuesday; the latest Sunday on or
  before it is **2026-11-08**, which the script asserts to be a Sunday. The cohort is therefore
  the 7 days **Mon 2 Nov – Sun 8 Nov 2026 (epi week 45)**, and the week extends one day past the
  anchor, exactly as the contract anticipates ("the week may extend past `anchor_date`"). The
  previous run's `current_week_ending` was 2026-11-01, the Sunday one week earlier, so this run
  advances the cohort by exactly one week. The script also asserts that the four horizon week
  endings are **2026-11-15 / -22 / -29 and 2026-12-06**, i.e. the first four Sundays strictly after
  `forecast_date`, as the run parameters require.
* `data/processed/DRC_numerical_data_daily_metadata.json` — the GitHub mirror **was**
  re-downloaded this run (`downloaded_this_run: true`) and advanced from the previous run's
  `latest_date` 2026-10-29 to **2026-11-06** (10 878 / 5 302): an eight-day advance, the largest
  of the run series. The anchor day 2026-11-07 entered through `insp_fallback` from SitRep N°177,
  whose PDF filename is **`SitRep_MVE_RDC_N177_07-11-2026_final_corrige.pdf`** — a same-day
  in-place correction, noted but not material.
* **Pipeline holes, this week's full inventory** (all printed by the script):
  * `2026-10-07` and `2026-10-08` carry no cumulative case or death value, and still did not fill
    although the mirror advanced eight days. **Fifth consecutive week. A durable hole.**
  * `2026-10-30`'s death hole, which the previous run opened as new, **has filled** — with the
    **pre-harmonisation 5 058** (`github_parser_conflicts`: github 5 058 retained, parser 5 372
    declined). The pipeline resolved *against* the +314 (§2.2).
  * **A new and larger hole opened inside the cohort week.** `2026-11-02` has **no row at all** in
    the series, and SitRep N°172 for that reporting day is **also absent from the qualitative
    summaries**. This is the **first double blackout of the run series**: every previous hole left
    at least the narrative intact.
* `github_parser_conflicts` records two new EW45 conflicts, both on **2026-11-06**: cases github
  10 878 vs parser 10 879, and recovered 2 919 vs 2 935; github retained in both. The ±1 case
  difference on 6 Nov is offset by an equal and opposite one on 7 Nov, so the 4–7 Nov totals
  reconcile exactly (§2.3, axis 4).
* `data/processed/outdated_INSP_reports.csv` — **no new in-place supersession.** The log still ends
  at 2026-10-05 (five entries).
* `report_history` in the `spread`, `npi`, `pharma` and `context` summaries now runs through
  `date_report 2026-11-08`, `file_name 2026-11-07_INSP_report.pdf`. **The newest reporting day
  covered by the qualitative summaries is Saturday 7 November**, i.e. the anchor day.

### 2.2 The 29 October Ituri harmonisation — still parked, nine days on

`context_summary` **342** (last report 2026-11-01): the harmonisation of 29 October between the
national data-management pillar and the Ituri provincial incident-management system covered **97 %
of the province's health zones** and raised Ituri's cumulative deaths **3 436 → 3 750 (+314)**.
SitRep N°169 (30 Oct) printed national **5 372** at CFR 51.6 %; SitRep N°170 (31 Oct) printed
**5 103**. The script asserts both chains:

```
5 026 (29 Oct) + 32 (30 Oct) + 314 (harmonisation) = 5 372     <- printed, then withdrawn
5 026 (29 Oct) + 32 (30 Oct) +  45 (31 Oct)        = 5 103     <- the chain the series carries
```

**What is new this week is a negative observation, and it is the most informative single fact of
the run.** Across **eight consecutive reporting days** the national death chain reads

```
31 Oct +45 · 1 Nov +23 · 2 Nov +38 · 3 Nov +34 · 4 Nov +32 · 5 Nov +37 · 6 Nov +35 · 7 Nov +21
```

— smooth, 21–45 a day, with the national CFR printed **48.7–48.8 % every day from 3 to 7 November**
(`spread_summary` entry 0, SitReps N°173–177). There is no step anywhere. **The +314 has not
re-entered**, and no in-repo source published after 1 November mentions it again. So:

* **314 deaths = 5.9 %** of the national cumulative confirmed deaths (314 / 5 323) and **1.59× one
  whole week of national death reporting** (314 / 197) sit **outside** the published series,
  acknowledged by Africa CDC and declined by INSP, nine days after publication;
* the **overdue counter** 22 Jul → 8 Nov is now **109 days** (102 last week), and the one
  harmonisation actually observed took **99 days** to arrive and has taken a further 10 not to
  settle.

**This cuts both ways, and the model treats it that way.** It is strong evidence that a lumpy
channel exists and resolves slowly (raises `q_deaths`, lengthens `b_h`). But an exercise the
national pipeline has **declined for nine days** may end as **never-reported** rather than
late-reported — which would belong to the *other* task, not this one. That is why `q_deaths` rises
only **5.5 %** this week rather than being doubled (§4.2, §3.8).

### 2.3 The cohort week reconciles on four axes

The daily figures below come from `spread_summary.json` entry 0 (the DRC country record, daily INSP
narrative). They are embedded in the script as a table tagged by SitRep number and are then
**checked against the series**, not trusted.

| day | SitRep | new cases | new deaths | community | intra-CTE | samples |
|---|---|---|---|---|---|---|
| Mon 2 Nov | **N°172 — ABSENT** | **74 (by subtraction)** | **38 (by subtraction)** | — | — | — |
| Tue 3 Nov | N°173 | 62 | 34 | 18 | 16 | 441 |
| Wed 4 Nov | N°174 | 73 | 32 | 23 | 9 | 526 |
| Thu 5 Nov | N°175 | 62 | 37 | 22 | 15 | 454 |
| Fri 6 Nov | N°176 | 76 | 35 | 22 | 13 | 456 |
| Sat 7 Nov | N°177 | 41 | 21 | 12 | 9 | 423 |

1. **Community + intra-CTE = the day's confirmed deaths, exactly, on 5 of 5 itemised days**
   (18+16=34, 23+9=32, 22+15=37, 22+13=35, 12+9=21). Asserted.
2. **The day's laboratory positives = the day's new confirmations on 5 of 5 itemised days**
   (62/441, 73/526, 62/454, 76/456, 41/423).
3. **The missing 2 November is reconstructed, not guessed.** cum(3 Nov) = 10 668 / 5 198; the
   narrative's own new count for 3 Nov is 62 / 34; so cum(2 Nov) = 10 606 / 5 164, and against
   cum(1 Nov) = 10 532 / 5 126 the implied new count for 2 November is **74 cases / 38 deaths**.
   Asserted.
4. **Series increments vs narrative, 4–7 Nov**: 73/73, 62/62, 75 vs 76, 42 vs 41. The two ±1
   differences are the github/parser conflict of 6 November and **cancel exactly** over the four
   days (252 = 252). Asserted.

Because the series is a **cumulative** chain, the cohort week's Mon–Sat total survives the missing
row: `cum(7 Nov) − cum(1 Nov)` = **388 cases / 197 deaths**. So **6 of the 7 cohort days are
covered by the cumulative**, only the cohort Sunday (8 Nov) lies beyond the anchor, and only
2 November is un-itemised.

### 2.4 Qualitative summaries used

All four summary files were refreshed this run and carry `report_history` through reporting day
7 November. Entries cited inline below and in the script by index:
`context_summary` **18** (contact follow-up), **19** (points of entry/control), **28** (Ituri alert
cascade), **29** (laboratory network, supplies and positivity), **35 / 89 / 134** (North Kivu),
**70** (safe burials and post-mortem swabbing), **156 / 341** (Tshopo), **209** (national alert
cascade), **225 / 302** (Sud- and Nord-Ubangi), **237** (Ituri), **342** (the harmonisation),
**351** (Haut-Uélé strike), **352–364** (new this week: North Kivu continuity of care, Tshopo and
Ituri security, Isiro ring resistance, Beni ADF attack); `npi_summary` **0** (alert cascade),
**3** (contact follow-up), **69 / 70** (IPC rings and burials, Ituri and North Kivu).
`pharma_summary` was **deliberately not used**: its recent entries are dominated by clinical and
treatment-protocol content, which falls outside this task's safety boundary, and nothing in it is
needed for a reporting-delay estimate.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 The cohort week is covered 6 of 7 days, itemised 5 of 7

`anchor_date` = Sat 7 Nov, `current_week_ending` = Sun 8 Nov. The EW45 report-date increment read
off the cumulative chain is **388 cases / 197 deaths over six days (Mon–Sat)**. Every week-on-week
comparison below is **like-for-like**: Mon–Sat against Mon–Sat for the weekly totals, **Tue–Sat**
(or Tue–Fri) against the same days for anything that needs the per-day itemisation the missing
2 November denies. §8 completes the week with an explicitly drawn Sunday share. Horizon 0 is
*defined* as "reported by Sunday 8 November" either way, so the missing day changes the **evidence
quality**, not the definition.

### 3.2 Report-date weekly increments: both metrics now decreasing

| week ending | Δcases 7 d | Δdeaths 7 d | **Δcases Mon–Sat** | **Δdeaths Mon–Sat** |
|---|---|---|---|---|
| 2026-09-20 | 475 | 222 | 414 | 189 |
| 2026-09-27 | 383 | 192 | 334 | 169 |
| 2026-10-04 | 487 | 224 | 428 | 190 |
| 2026-10-11 | 463 | 233 | 375 | 188 |
| 2026-10-18 | 486 | 221 | 389 | 180 |
| 2026-10-25 | 508 | 285 | 412 | 239 |
| 2026-11-01 (EW44) | 472 | 239 | **407** | **216** |
| **2026-11-08 (EW45)** | — | — | **388** | **197** |

Like-for-like: **cases ×0.9533 (−4.7 %), deaths ×0.9120 (−8.8 %)**. This is the **first clearly
decreasing week on cases** of the run series, and the **second consecutive** on deaths.

**Dynamical-bias consequence.** Charniga et al. 2024 (§9 ref 4): "during the increasing phase of an
epidemic, patients with short delays are overrepresented in the recent data"; "when the epidemic is
decreasing, patients with long delays are overrepresented". Both metrics are now decreasing, so the
naive read of the delay is biased **long** and the correction says **shorten**. The model applies
`DYNBIAS_PER_PCT = 0.104 %` of shortening per 1 % weekly fall — the coefficient implied by the
previous run's own −1.0 % for a −9.6 % death move — capped at 1.2 %:

```
cases : -0.104 x 4.7 = -0.49 %      deaths : -0.104 x 8.8 = -0.91 %
```

**Caveat, new this run and stated in §3.8:** part of that fall in the *report-date* series may
itself **be** the lengthening of the delay rather than a fall in occurrence, in which case the
dynamical-bias correction partly cancels a signal it should not. That is why the coefficient is
small, and why §8's growth interval is kept wide.

### 3.3 The laboratory signal reverses back after one week

Per-day national figures from the INSP narrative, Tue–Sat on both sides (five published days each,
because the cohort week's Monday is unpublished):

| | samples | per day | positives | positivity | **tests per confirmed case** |
|---|---|---|---|---|---|
| EW44 Tue–Sat (27–31 Oct) | 2 252 | 450.4 | 323 | 14.34 % | **6.972** |
| **EW45 Tue–Sat (3–7 Nov)** | **2 300** | **460.0 (+2.1 %)** | 314 | **13.65 % (−0.69 pp)** | **7.325 (+5.1 %)** |

More tests per day, **lower** positivity, **more** tests per confirmed case: the **expansion**
signature, pointing to a **shorter** delay. The indicator's history is now EW38 long → EW39 short →
EW40 long → EW41 short → EW42 short → EW43 short → EW44 long → **EW45 short**: a **second reversal
in two weeks**, i.e. direction run length **1**.

The damping rule adopted by the previous run — `LAB_WEIGHT = min(0.8, 0.5 + 0.1 × (run_length − 1))`
— therefore gives **0.50** again. It is symmetric and was adopted precisely because this indicator
flips; it has now flipped twice in a row, so the rule is kept unchanged. Raw signal **−2.00 %**,
weighted **ADJ_CASES_LAB = −1.00 %**.

**But throughput is not the whole laboratory story, and this week the two parts disagree.**
`context_summary` 29 records, for reporting days inside the cohort week: at **Buta (Bas-Uélé)** the
four samples received on 3 November **could not be analysed at all** because the generator broke
down (the laboratory has no inverter and no diesel), and on 4 November only four of nine could be
analysed for the same reason; **Kisangani (Tshopo)** remains in pre-stockout of buffer with two
platform modules out of order and its solar supply interrupted in the evening; one of the five
machines at **Isiro (Haut-Uélé)** is out of order; the **North Kivu** laboratory lists needs for
extraction kits, PCR kits, a plate centrifuge and a router; and on 3 November **no laboratory data
at all were transmitted by Nord-Ubangi or Sud-Ubangi**. These are *stoppages*, not slow-downs, and
they are carried separately as `ADJ_CASES_LABSUPPLY = +0.80 %` (previous run +0.50 %).

### 3.4 The front-end cascade: a broad, one-sided deterioration

**Contact follow-up** (`context_summary` 18, `npi_summary` 3), Tue–Fri means on both sides:

| | Tue | Wed | Thu | Fri | mean |
|---|---|---|---|---|---|
| EW44 (27–30 Oct) | 85.4 | 87.2 | 84.5 | 85.8 | **85.73 %** |
| **EW45 (3–6 Nov)** | 83.9 | 82.7 | 82.6 | **75.4** | **81.15 %** |

**−4.58 pp**, against the previous run's **+1.18 pp**. The 6 November reading is a **−7.2 pp
single-day fall** and the lowest of the series, with **none** of Kayna's 141, Lubero's 301,
Vuhovi's 587 or Mangala's 659 contacts seen on the days they are named, and with the denominator
itself falling 38 054 → 33 053 because Sud-Ubangi transmitted nothing and Nord-Ubangi had none.
Coefficient **0.40 % per pp**, damped **×0.70** because that denominator is not comparable day to
day → **ADJ_CASES_CFU = +1.28 %**.

**Alert cascade** (`context_summary` 209, `npi_summary` 0):

| day | alerts notified | verified | validated | investigated | transferred |
|---|---|---|---|---|---|
| 31 Oct | 3 246 (5 prov) | 98.9 % | 506 | 494 (97.6 %) | 220 |
| 1 Nov | 2 758 (6 prov) | 99.9 % | 342 | 337 (98.5 %) | 197 |
| **3 Nov** | 3 898 (5 prov) | 100 % | 502 | 502 (100 %) | 227 |
| **4 Nov** | 3 972 (5 prov) | 100 % | 539 | 539 (100 %) | 280 |
| **5 Nov** | 3 885 (6 prov) | 99.9 % | 559 | 546 (97.7 %) | 280 |
| **6 Nov** | 4 176 (6 prov) | **92.3 %** | 506 | **narrative 100 % vs table 262 NOT investigated** | 493 |

The volume rose to **3 982.8 a day (+13.6 %** on WHO's 3 505 a day for 26 Oct – 1 Nov**)**, while
WHO records that the share of investigated suspects **isolated and transferred within 24 hours
slipped 54.9 % → 53.1 %**. The 6 November report is **internally inconsistent**: its narrative
claims every validated suspect investigated while its own alert table records **262 not
investigated** (149 North Kivu, 99 Ituri, 13 Haut-Uélé, 1 Sud-Ubangi). That is a backlog of the
same order as the 232-uninvestigated / 972-carry-over event of EW43 that the prior model weighted,
and it is carried as **ADJ_CASES_INVESTBACK = +0.90 %**.

**IPC ring opening** (`npi_summary` 69/70, `context_summary` 89/237/355): Ituri pooled 3–5 Nov
**62/89 = 69.7 %** against the previous run's EW44 pooled **79.1 %** — **−9.4 pp**; North Kivu
pooled 3–6 Nov **53/78 = 67.9 %**; and **no ring could be opened at Isiro at all** on 4 and 5
November because of community resistance. Coefficient **0.10 % per pp**, damped ×0.70 →
**ADJ_CASES_RING = +0.66 %**.

**Strikes** (`context_summary` 351, 19): the channel the previous run opened widened into a fourth
province. The **Magambe** point of control (Haut-Uélé) was at a standstill on 1 November and still
on 5 November; **five** Haut-Uélé points of control did not report; a **strike threat now weighs on
Haut-Uélé's treatment centres** (3 Nov); **five points of control of the Viadana health zone
(Bas-Uélé)** did not function for the providers' strike (3 Nov); Tshopo's contact follow-up ran at
46–76 % with the strike named as the cause throughout. → **ADJ_CASES_STRIKES = +1.10 %**
(previous run +1.20 %, when the channel was new).

**Security — a new named channel** (`context_summary` 349, 353, 354, 364, 19): response activities
at **Bafwasende (Tshopo) are stopped** for insecurity, so its contact data were simply unavailable
on 5 and 6 November; the **Avakubi** point of control (Ituri) is non-functional for insecurity;
**gunfire prevented any health control at Iga Barriere** (Nizi, Ituri) on 1 November; **Mambasa**
asked to hold its peripheral supplies at the health-zone office for security reasons; and an
**ADF attack on the night of 5–6 November emptied an observation site of high-risk contacts** in
Beni territory. The previous run let security enter only as incident counts. This week they are
*stoppages*, so they earn a parameter: **ADJ_CASES_SECURITY = +1.00 %**.

### 3.5 Deaths: the community channel deteriorated on exactly the indicator the prior run banked

(`context_summary` 70, 134, 342, 353, 364; `npi_summary` 70)

| | EW44 | **EW45** | change |
|---|---|---|---|
| Ituri safe-burial completion | 66/91 = **72.5 %** (31 Oct) | 53/90 = **58.9 %** (4 Nov) | **−13.6 pp** |
| Ituri post-mortem swab completion | 59/78 = **75.6 %** (31 Oct) | 49 swabbed, 22 failures = **69.0 %** (4 Nov) | **−6.6 pp** |
| North Kivu burials | 58/79, **48** postponed | 71/100, **25** postponed | mixed |
| WHO weekly completion | 1 150/1 274 = **90.3 %** (19–25 Oct) | 1 060/1 216 = **87.2 %** (26 Oct – 1 Nov) | −3.1 pp |

The previous run cut `m_com` by 0.30 % on the strength of a **+5.0 pp** improvement in Ituri burial
completion. That improvement reversed to **−13.6 pp within four days** on the same published
indicator. WHO adds that on **1 November only 117 of 203 requests (57.6 %)** were completed and
**80 carried forward**, and that North Kivu's weekly completion was the country's lowest at
**79.8 %**, attributing the outstanding requests to community resistance, delayed family consent
and the health-worker strikes in Bas-Uélé and Tshopo.

On top of that, **bodies are being removed from the system by force**: young people from Kabondo
**invaded the Meteo Ebola treatment centre to recover a confirmed case's body** (4 Nov, police
intervention required); a further seizure was attempted at **Bafwasende**, where a community
relay's house was burned and **response activities remain suspended** (5 Nov). A body seized is a
body not swabbed, and post-mortem swabbing is how a community death becomes a *confirmed* death.

**Community share of confirmed deaths**, like-for-like Tue–Sat: EW44 **107/175 = 61.1 %**,
EW45 **97/159 = 61.0 %** — **flat**, after three consecutive rises. `w_com` is re-centred very
slightly down accordingly.

**Intra-CTE channel**: the isolation census stopped easing and turned up, Tue–Sat means
**1 014.2 → 1 025.6 (+1.1 %)** against last week's −3.9 %; North Kivu's case-management data
completeness printed **71 %** again on 3 November (Oicha, Vuhovi, Mabalako and Biena missing); a
confirmed front-line worker at Bolebole remains outside a treatment centre because his family
opposes the transfer; and the Mambowa general referral hospital (Biena) has **closed its emergency
department** with **18 agents in quarantine and no measure to maintain services**.

### 3.6 The batch channel: the running-median bound, read carefully

The **Nowcast-It running-median rule** (Tariq et al. 2025, §9 ref 1: replace a spike by "the running
median of the previous three data points"; the excess is an *upper bound* on the day's batch
content), computed by the script with 30–31 Oct and 1 Nov as the lead-in:

| | daily values | excesses | bound |
|---|---|---|---|
| cases EW44 (6 d) | — | — | 0.000 |
| **cases EW45 (6 d)** | 74, 62, 73, 62, 75, 42 | 11, 0, 8, 0, 13, 0 | **32 / 388 = 0.083** |
| deaths EW44 (6 d) | — | — | 0.069 |
| **deaths EW45 (6 d)** | 38, 34, 32, 37, 35, 21 | 6, 0, 0, 3, 1, 0 | **10 / 197 = 0.051** |

Two readings matter.

* **The EW45 case "excesses" are ordinary daily wiggles** (11, 8 and 13 on a base near 65), not
  batch dumps. The bound is an upper bound, and here it is loose.
* **The naive bound is an artefact and must not be used.** If 2 November is *not* reconstructed,
  the 3 November row of the raw series reads +136 (a two-day aggregate) and the rule returns
  **83/388 = 0.214** — more than double. The script computes and prints both, and uses the
  reconstructed **0.083**. This is the single place where the missing row could have driven the
  whole forecast, and it does not.
* **As last week, the rule is blind to the real death batch**, because the +314 was withdrawn
  before it settled and so never entered the series the rule operates on (§2.2).

### 3.7 The Sunday rhythm — the regime the prior run declared has broken

| week ending | Sunday share, cases | deaths |
|---|---|---|
| 2026-09-20 | 12.8 % | 14.9 % |
| 2026-09-27 | 12.8 % | 12.0 % |
| 2026-10-04 | 12.1 % | 15.2 % |
| 2026-10-11 | 19.0 % | 19.3 % |
| 2026-10-18 | 20.0 % | 18.6 % |
| 2026-10-25 | 18.9 % | 16.1 % |
| **2026-11-01 (EW44)** | **13.8 %** | **9.6 %** |

The previous run read 19.0 / 20.0 / 18.9 % as "a regime, not a blip" and drew the Sunday share over
U(0.14, 0.22) centre 0.18. Its first out-of-sample week printed **13.8 % on cases and 9.6 % on
deaths** — below the flat expectation of 14.3 % on both. The regime broke immediately. §8 draws the
Sunday share over **U(0.11, 0.20)**, centre **0.155**.

### 3.8 What the permitted evidence does **not** let me assess

* **No reporting triangle and no published onset-date curve for this outbreak**, so the delay PMF
  is *specified*, not *estimated*. **This remains the dominant uncertainty**, and it is why §4.1's
  priors are wide and why §7's sensitivity grid matters more than the point medians.
* **No turnaround-time series.** WHO still names turnaround-time data capture as a gap, so the
  single most direct measurement of `m` is absent; §3.3 is a *proxy*.
* **No onset-to-report or death-to-report gap** is published by INSP or WHO for this outbreak.
* **Circularity risk, new this run.** Part of the −4.7 % / −8.8 % week-on-week fall in the
  **report-date** series may itself *be* the lengthening of the delay rather than a fall in
  occurrence. The dynamical-bias correction would then partly cancel a signal it should not. The
  coefficient is held small (−0.49 % / −0.91 %) and §8's growth interval kept wide for this reason.
* **The cohort week's Sunday (8 November) is not observed at all**, so the week's own completion is
  an inference — and §3.7 has just shown the Sunday-share regime to be unstable.
* **2 November is recoverable only as a two-day residual.** Its provincial composition, its
  community / intra-CTE death split and its laboratory throughput are simply absent, which is why
  every composition comparison in §3 is Tue–Sat or Tue–Fri rather than Mon–Sat.
* **Whether the +314 Ituri harmonisation ever re-enters the national cumulative is unknown.** If it
  never does, that mass is **never-reported** (the other task), not late-reported, and `q_deaths`
  is too high. No in-repo source settles it; INSP and Africa CDC have now disagreed for a full week.
* **Alert, contact and burial denominators are not comparable day to day.** Provinces drop in and
  out — Nord-Ubangi absent from the alert table on 3 Nov, back on 5 Nov, absent again on 6 Nov;
  Sud-Ubangi absent 3–5 Nov and back on 6 Nov with no contact data. Hence the 0.70 damping on the
  contact-follow-up and ring parameters.
* **Strike, security and supply effects cannot be separated** from one another; they are carried as
  three named parameters only because they are reported as three distinct causes, not because the
  evidence identifies them separately.
* **Never-reported is out of scope here, and EW45 supplies a fresh example**: the Buta samples that
  could not be analysed at all for want of power are **unclassified**, not late-classified. They
  belong to the separate underreporting task.
* **No public coherence check was fetched this run.** The run parameters forbid taking any
  current-outbreak figure from the web, so the ECDC and WHO figure pages used by earlier runs were
  deliberately not consulted. The series therefore stands unchecked against the public record this
  week; that is a stated cost of the instruction, not an oversight.

---

## 4. Method

**Occurrence-date nowcasting.** Rows of a reporting triangle are indexed by reference
(symptom-onset / date-of-death) week and columns by reporting delay; the delay distribution is
applied to the right-truncated most recent row (§9 refs 1–3, 7, 13). DRC publishes report-date
cumulative counts and **no public reporting triangle**, so the delay distribution is specified
*parametrically* from (a) the in-repo pipeline evidence of §2–§3 and (b) published EVD and
nowcasting benchmarks (§9), then propagated by Monte Carlo over parameter uncertainty.

**Delay model** for one cohort member with occurrence day `j` (0 = Mon 2 Nov … 6 = Sun 8 Nov,
uniform within the week):

```
with prob q          -> lumpy database-harmonisation / batch channel,
                        D ~ Uniform(a_h, b_h) days
with prob (1-q)      -> routine pipeline,
                        cases  : D ~ Lognormal(median m, sigma s)
                        deaths : w_com * Lognormal(m_com, s_com)
                               + (1-w_com) * Lognormal(m_cte, s_cte)
```

Present in EW45's own report iff `j + D <= 6` (the report covering through Sun 8 Nov); present by
the end of horizon week `+k` iff `j + D <= 6 + 7k`. Hence, **inside every draw**

```
u0  = 1 - P(j+D <= 6)
l_k =     P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))
s_k = u0 - sum_{i<=k} l_i = 1 - P(j+D <= 6+7k)
```

so `u0 = Σ_{k=1..4} l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` hold **exactly**, and because
`s_4 ≤ s_3 ≤ s_2 ≤ s_1 ≤ u0` pointwise, they also hold **at every quantile level**. Each
probability is evaluated analytically (`P(j+D ≤ T) = (1/7) Σ_{j=0..6} F_D(T−j)`), so the only Monte
Carlo noise is over parameters: **120 000 replicates, seed 20261110**. The script asserts both
identities and the pointwise monotonicity on **every draw**.

**Published medians.** The median of a difference is not the difference of medians, so the
`still_unreported` rows are shifted bodily by the offset between their raw Monte Carlo median and
the target built from the **rounded** published `u0` and `l_k` medians. This makes the identities
exact **in the written file** while preserving the Monte Carlo interval widths; the cross-row
ordering (`s_k ≤ s_{k−1} ≤ … ≤ u0`) is then re-imposed column by column, and ascending order within
each row re-imposed after that. The shifts this run (printed by the script) are
**cases +0.0019, +0.0077, +0.0082, +0.0077** and **deaths +0.0006, +0.0008, +0.0011, +0.0020** for
k = 1…4. The **raw** Monte Carlo medians of `still_unreported_+4` are therefore **0.1263** (cases)
and **0.2150** (deaths) against the published **0.134** and **0.217**; last run's raw values were
0.1136 and 0.2026. **On the raw medians both tails thickened — cases +0.013, deaths +0.012** — so
this run's tail move is real and not an artefact of the rounding shift.

### 4.1 Priors (uniform over the stated range, drawn once per replicate)

| block | m (days) | s | q | b_h |
|---|---|---|---|---|
| **DRC cases** | U(4.92, 8.47) | U(0.78, 1.28) | U(0.045, 0.150) | U(56, 109) |
| **DRC deaths — community** | U(8.90, 13.85) | U(0.96, 1.44) | U(0.075, 0.215) | (same) |
| **DRC deaths — intra-CTE** | U(6.62, 9.38) | U(0.56, 0.96) | (same) | (same) |
| **DRC deaths — `w_com`** | U(0.565, 0.675) | | | |

`a_h = 6` days throughout (shortest observed lag from a provincial reconciliation to its appearance
nationally).

### 4.2 Every judgement call, and what it rests on

Each row below is a **named constant** in `reasoning/code/2026-11-10_nowcast_delay_model.py`
(§4 of the script), and the script prints each contribution separately.

| parameter | 2026-11-03 | **2026-11-10** | basis |
|---|---|---|---|
| cases `m` | U(4.72, 8.12) mid 6.42 | **U(4.92, 8.47)** mid **6.69** (**+4.26 %**) | **The largest move in either direction since the 2026-10-06 run (+5.6 %), and the first in this series driven by breadth rather than by a single indicator.** Shortening (−1.49 % in total): `ADJ_CASES_LAB` **−1.00 %** (expansion signature, raw −2.0 % × `LAB_WEIGHT` 0.50 for a run length of 1, §3.3); `ADJ_CASES_DYNBIAS` **−0.49 %** (cases −4.7 % w/w, the first clearly decreasing week on this metric). Lengthening (+5.74 %): `ADJ_CASES_CFU` **+1.28 %** (contact follow-up −4.58 pp Tue–Fri, 0.40 %/pp damped ×0.70); `ADJ_CASES_STRIKES` **+1.10 %** (the strike channel widened into Haut-Uélé: Magambe at a standstill 1–5 Nov, five points of control not reporting, a strike threat on its treatment centres; five Viadana points of control in Bas-Uélé non-functional); `ADJ_CASES_SECURITY` **+1.00 %** (**new named channel**: Bafwasende's response stopped, Avakubi non-functional, gunfire stopping control at Iga Barriere, an observation site emptied by the ADF, Mambasa unable to push supplies to the periphery); `ADJ_CASES_INVESTBACK` **+0.90 %** (262 validated suspects uninvestigated on 6 Nov, verification 92.3 %, the report internally inconsistent); `ADJ_CASES_LABSUPPLY` **+0.80 %** (Buta's generator left samples outright unanalysable on two days; Kisangani pre-stockout with two modules out; one of five Isiro machines out; no laboratory data at all from Nord- or Sud-Ubangi on 3 Nov); `ADJ_CASES_RING` **+0.66 %** (Ituri ring opening −9.4 pp, 0.10 %/pp damped ×0.70). (Components are printed rounded to 2 dp and sum to +4.25 %; the unrounded net the script applies is **+4.26 %**.) |
| cases `s` | U(0.78, 1.25) | **U(0.78, 1.28)** | Upper end widened 0.03. The week's characteristic event is not a slow-down but an **absolute stoppage at a named site** — Bafwasende stopped, Avakubi non-functional, Buta's generator down, Magambe at a standstill, Isiro's rings blocked, four health zones' entire contact lists unseen. Site-level, episodic, zero-reporting events lengthen the right tail without moving the median; the median move above is already large, so the rest goes to dispersion. |
| cases `q` | U(0.040, 0.140) mid 0.090 | **U(0.045, 0.150)** mid **0.0975** | Raised 8.3 %. Up: the **2026-11-02 double blackout** (no series row *and* no narrative — the first of the run series), the 2026-10-07/08 holes surviving a **fifth** mirror advance, whole provinces dropping in and out of the alert and laboratory tables on named days, and a harmonisation route that is demonstrably live and has so far touched deaths only — a case-side exercise for the same 97 % of Ituri's health zones is the obvious next step. Held down: the national case chain again closed exactly every day, and the running-median bound of 0.083 (§3.6) is loose daily noise, not a batch. |
| deaths `m_com` | U(8.52, 13.26) mid 10.89 | **U(8.90, 13.85)** mid **11.37** (**+4.44 %**) | `ADJ_COM_BURIAL` **+2.67 %** (Ituri burial completion 72.5 % → 58.9 %, −13.6 pp on the common denominator, 0.28 %/pp damped ×0.70 — **the prior run's −0.30 % cut is wrong-footed on its own ground**); `ADJ_COM_TSHOPO` **+1.30 %** (Bafwasende's response stopped; bodies seized by force at Kabondo and attempted at Bafwasende); `ADJ_COM_SWAB` **+0.88 %** (Ituri swab completion 75.6 % → 69.0 %, 22 failures against 13); `ADJ_COM_BENI_ADF` **+0.40 %** (an observation site of high-risk contacts emptied); `ADJ_COM_HU_BU` **+0.30 %** (Haut-Uélé 9/10, but Bas-Uélé performed neither of its two burials). Against: `ADJ_COM_NK_QUEUE` **−0.20 %** (postponements 48 → 25 although the workload rose 79 → 100 alerts); `ADJ_COM_DYNBIAS` **−0.91 %**. |
| deaths `s_com` | U(0.96, 1.41) | **U(0.96, 1.44)** | Widened a further 0.03. Last week's stoppage set (Tshopo, Bas-Uélé) has grown into forcible body seizure and an outright suspension of a province's response, which is a tail event even relative to a strike. |
| deaths `m_cte` | U(6.52, 9.24) mid 7.88 | **U(6.62, 9.38)** mid **8.00** (**+1.53 %**) | `ADJ_CTE_NONREPORT` **+1.20 %** (North Kivu case-management completeness 71 % again, with Oicha, Vuhovi, Mabalako and Biena missing; a strike threat on Haut-Uélé's treatment centres; a confirmed patient kept out of a centre at Bolebole); `ADJ_CTE_TSHOPO_CTE` **+0.50 %** (the Meteo treatment centre invaded, police intervention required); `ADJ_CTE_CAPACITY` **+0.40 %** (Mambowa's emergency department closed, 18 agents in quarantine with no measure to maintain services, 11 % of staff IPC-trained); `ADJ_CTE_CENSUS` **+0.35 %** (the isolation census stopped easing and turned up +1.1 % Tue–Sat, 0.31 % per 1 %). Against `ADJ_CTE_DYNBIAS` **−0.91 %**. **Only a third of the case-side move**, because the driver here is non-reporting rather than capacity and the capacity squeeze genuinely did ease. |
| deaths `s_cte` | U(0.56, 0.94) | **U(0.56, 0.96)** | Widened 0.02, for the same reason as `s_com`, on a smaller base. |
| deaths `w_com` | U(0.57, 0.69) mid 0.630 | **U(0.565, 0.675)** mid **0.620** | Community share of confirmed deaths, like-for-like Tue–Sat: EW44 **61.1 %**, EW45 **61.0 %** — **flat** after three consecutive rises. Band re-centred slightly down; the prior run's raise was neither confirmed nor refuted. |
| deaths `q` | U(0.070, 0.205) mid 0.1375 | **U(0.075, 0.215)** mid **0.145** | Raised **5.5 %**, deliberately less than last week's 8 %. Up: the +314 batch is now **confirmed real and confirmed unabsorbed** — eight reporting days of a smooth chain with no step, 5.9 % of the national cumulative and 1.59× one week of national death reporting still parked, and INSP and Africa CDC still disagreeing; and the community channel that carries the lumpy mass deteriorated sharply. Held down **by the same fact read the other way**: an exercise the national pipeline has declined for nine days may end as **never-reported** — the separate underreporting task — rather than late-reported. The running-median death bound also eased 0.069 → 0.051. |
| `b_h` | U(56, 102) | **U(56, 109)** | Re-anchored on the observed interval, extended by one week: 22 Jul → 8 Nov = **109 days**, the 29 October batch still unsettled. Lower end unchanged, above van de Kassteele et al.'s D ≈ 42 d. Under the eventually-reported denominator the >+4-week residual is driven almost entirely by this tail, so `b_h` is drawn rather than fixed. |

### 4.3 Level check against the benchmarks (script output)

| block | routine mean delay | full mixture mean | 2026-11-03 run |
|---|---|---|---|
| DRC cases | **11.62 d** | **14.79 d** | 10.96 / 13.81 |
| DRC deaths | **18.94 d** | **22.60 d** | 18.03 / 21.40 |

Chowell et al.'s North Kivu 2018–19 estimate is a **mean reporting delay of 11.6 days (95 % CI
11.3–11.9)** with SD falling 8.5 → 6.0 days (§9 ref 5). **The comparable quantity is the routine
mean**, and this run's **11.62 d lands on that point estimate to within 0.2 %** — the closest any
run in this series has been, and it arrives there from below after a lengthening week. That is
reassuring about the *level*, and it is worth saying plainly that it is a coincidence of timing and
not a calibration: nothing in the model targets 11.6.

The **mixture** mean of 14.79 d sits ~24 % above the CI's upper bound; that entire excess is the
lumpy channel, now pinned to a harmonisation route **observed to run 99 days and to have taken a
further 10 not to settle**, in an outbreak more than twice the size of the 2018–19 one.

An independent external cross-check, at a different vintage and for a different quantity:
epiforecasts.io's public nowcast of this outbreak (data to 6 Sep 2026, last updated 9 Sep 2026;
**re-fetched 2026-11-10 and unchanged**) uses an **onset-to-report Gamma with implied mean ≈ 4
days** and an **onset-to-death delay (two convolved Gammas) with implied mean ≈ 13 days**, from a
Bayesian reanalysis of the 2012 Isiro line list. Report-as-confirmed sits downstream of admission
(testing, result return, consolidation), so a routine case mean of 11.6 d and a death mean of
18.9 d are consistent with those anchors. **No current-outbreak count is taken from that page.**

---

## 5. Results

All figures are fractions **of the cohort that will eventually be reported as confirmed**.

| metric | `unreported_this_week` (90 % PI) | late +1 | +2 | +3 | +4 | `still_unreported_+4` (90 % PI) |
|---|---|---|---|---|---|---|
| **cases** | **0.802** (0.737 – 0.861) | 0.385 | 0.160 | 0.078 | 0.045 | **0.134** (0.079 – 0.195) |
| **deaths** | **0.883** (0.851 – 0.913) | 0.326 | 0.183 | 0.097 | 0.060 | **0.217** (0.162 – 0.270) |

`still_unreported` medians: cases **0.417 / 0.257 / 0.179 / 0.134**; deaths **0.557 / 0.374 /
0.277 / 0.217**.

**How to read it.** About **80 % of EW45's eventually-reported cases** and **88 % of its
eventually-reported deaths** were missing from the report covering the week ending 8 November.
Cases backfill fast: **48 %** of the missing case mass arrives in week +1 alone and **83 %** within
four weeks, leaving **13.4 %** of the cohort arriving later than +4. Deaths backfill markedly more
slowly: **37 %** of the missing death mass arrives in +1 and **75 %** within four weeks, leaving
**21.7 %** of the cohort arriving later than +4 — a tail **62 % fatter** than the case one, and the
direct expression of the harmonisation channel of §2.2.

**Identity check on the published medians** (exact by construction, §4):
cases 0.385 + 0.160 + 0.078 + 0.045 + 0.134 = **0.802** = `u0`;
deaths 0.326 + 0.183 + 0.097 + 0.060 + 0.217 = **0.883** = `u0`.
And `s_k = u0 − Σ_{j≤k} l_j` holds row by row: e.g. cases 0.802 − 0.385 = 0.417 ✓,
0.417 − 0.160 = 0.257 ✓, 0.257 − 0.078 = 0.179 ✓, 0.179 − 0.045 = 0.134 ✓.

**Change versus 2026-11-03:**

| | `u0` | `s4` | `s4` (raw MC median) |
|---|---|---|---|
| cases | 0.794 → **0.802** (+0.008) | 0.122 → **0.134** (+0.012) | 0.1136 → 0.1263 (+0.013) |
| deaths | 0.878 → **0.883** (+0.005) | 0.205 → **0.217** (+0.012) | 0.2026 → 0.2150 (+0.012) |

---

## 6. Implied counts (context only — **not** a count forecast)

The published series is by **report date**, so a week's reported total mixes occurrence weeks.
Under week-on-week growth `G` of the eventually-reported occurrence cohort,
`R_W = I_W · [ (1−u0) + Σ_k l_k / G^k + s_4 / G^5.5 ]`. **EW45 is covered 6 of 7 days**, so `R_W`
must first be completed.

**Sunday-share completion.** Drawn over **U(0.11, 0.20)**, centre **0.155** (§3.7), down from the
prior run's U(0.14, 0.22) centre 0.18, which over-completed EW44 by +5.1 % on cases and +10.0 % on
deaths.

| | Mon–Sat observed | completed week (centre) | range |
|---|---|---|---|
| cases | 388 | **459** | 436 – 485 |
| deaths | 197 | **233** | 221 – 246 |

`G` is centred **0.94 on [0.80, 1.08]** (last run: 0.98 on [0.82, 1.22]). References: the realised
EW44 → EW45 Mon–Sat report-date ratios **0.953** (cases) and **0.912** (deaths) — both **inside**
the prior interval and both **below its centre**, for the second consecutive week.

| | G = 0.80 | **G = 0.94** | G = 1.08 |
|---|---|---|---|
| cases: eventually-reported EW45 cohort | 279 | **407** | 525 |
| — in EW45's own report | 55 | **81** | 104 |
| — arriving late, +1…+4 | 186 | **272** | 351 |
| — arriving later than +4 | 37 | **55** | 70 |
| deaths: eventually-reported EW45 cohort | 124 | **199** | 278 |
| — in EW45's own report | 14 | **23** | 33 |
| — arriving late, +1…+4 | 82 | **133** | 185 |
| — arriving later than +4 | 27 | **43** | 60 |
| **implied cohort CFR** | 44.4 % | **49.0 %** | 52.9 % |

**Reading the implied CFR.** At the central `G` it is **49.0 %**, against the series' crude
cumulative **48.7 %** (5 323 / 10 920) and EW45's own report-date ratio of **50.8 %**
(197 / 388). The gap to the crude CFR is **0.3 points**, against 3.7 points last week and 10.9 the
week before — **the best-behaved this diagnostic has been in the run series**, and a direct
consequence of two consecutive non-growing weeks, which is the regime in which a constant-`G`
identity is actually appropriate. **None of this feeds the published fractions.**

---

## 7. Comparison with the 2026-11-03 forecast, and what changed

No `prior_forecasts/` mount exists in this working tree; the previous profile was read from
`forecasts/future_underreporting/2026-11-03_full.csv` and
`reasoning/2026-11-03_future-underreporting-full.md`, and is scored inside the script (§9 of its
printed output). Published then: cases `u0` 0.794 / `s4` 0.122; deaths `u0` 0.878 / `s4` 0.205.

**What can and cannot be scored.** The published series is a report-date cumulative, so
occurrence-date backfill for EW44 is invisible in it **by construction**: a late EW44 report appears
inside a *later* reporting week's increment, never as a revision to EW44. No EW44 value in the
refreshed series was revised — 2026-10-31 still reads 10 467 / 5 103, exactly as the prior run
anchored it. What *is* scorable is (a) the completion rule, (b) the growth interval, (c) each
judgement call against the next week's evidence, and (d) the pipeline diagnoses. On each:

1. **Its completion rule failed in its first out-of-sample week, and the failure was systematic.**
   It drew the Sunday share over U(0.14, 0.22) centre 0.18 and completed EW44 at **496 cases /
   263 deaths**. EW44's Sunday is now observed: **65 cases / 23 deaths**, giving a realised week of
   **472 / 239** and Sunday shares of **13.8 % / 9.6 %** — both *below* the flat expectation of
   14.3 %. **Over-completed by +5.1 % on cases and +10.0 % on deaths.** Its declared "settled
   catch-up regime" lasted exactly as long as it took to be tested.
   → the Sunday prior is cut to **U(0.11, 0.20) centre 0.155**, i.e. back below flat, and the
   lesson is recorded: a three-week run in a weekday-share indicator is not a regime.
2. **Its growth interval held, but its centre is drifting high.** It centred 0.98 on [0.82, 1.22];
   realised **0.953 / 0.912** — **both inside**, both below centre, for the second consecutive
   week. → centre **0.94** on **[0.80, 1.08]**.
3. **Its reading of the 2026-10-30 death hole was right, and its predicted resolution happened.**
   The hole filled with the **pre-harmonisation 5 058**: the pipeline declined the parser's 5 372
   and retained the github chain, exactly as the prior run said it would if the harmonisation did
   not settle.
4. **Its `q_deaths` raise was vindicated in direction and is raised again, but by less.** The +314
   batch has not re-entered the national cumulative in eight reporting days; INSP and Africa CDC
   have now disagreed for a week. That confirms both that the channel is real and that it is slow.
   → `q_deaths` to **0.145**, `b_h` to U(56, **109**). The raise is **5.5 %, smaller than last
   week's 8 %**, because the longer INSP declines the exercise the more of that mass may be
   **never-reported** rather than late-reported — and never-reported is the other task's.
5. **Its laboratory damping rule paid for itself a second time.** `LAB_WEIGHT = min(0.8, 0.5 +
   0.1 × (run_length − 1))` gave 0.50 for EW44's reversal; EW45 reversed straight back within one
   week. A rule that had instead extrapolated EW44's contraction would have pushed `m_cases` the
   wrong way this week. **Kept unchanged.**
6. **Its `m_cases` near-wash was wrong-footed — but for an instructive reason.** It banked three
   improving front-end signals (the cleared alert backlog, rising ring opening, rising contact
   follow-up). **All three reversed within one week**, and the strike channel it had just opened
   widened into a fourth province. → `m_cases` **+4.26 %**, the largest move in either direction
   since the 2026-10-06 run's +5.6 %. **What changed in the method is that this move is not allowed
   to rest on one indicator**: it is the sum of six separately named, separately damped signals, and the
   sensitivity grid (§8) shows that reverting the whole of `m_cases` to last week's band moves the
   headline by only −0.009.
7. **Its `m_com` cut was wrong-footed on its own ground.** It cut 0.30 % on a +5.0 pp improvement
   in Ituri burial completion. That indicator printed **−13.6 pp** four days later, and post-mortem
   swab completion fell with it. → `m_com` **+4.44 %**, and `s_com` widened again.
8. **Its `w_com` raise is neither confirmed nor refuted.** The like-for-like community share is
   **flat at 61.0 %** after three consecutive rises. → band re-centred slightly down to
   U(0.565, 0.675).
9. **Its blank-cell diagnosis holds and extends in the worst way.** 2026-10-07/08 are still blank
   after a **fifth** mirror advance — and this one was an eight-day jump, 2026-10-29 → 2026-11-06,
   so the hole is now unambiguously durable rather than merely lagging. And a **new, larger hole
   opened inside the cohort week**: **2026-11-02 / SitRep N°172 is absent from the series *and*
   from the qualitative summaries**, the first double blackout of the run series. This is what
   drives the `q_cases` raise, and the script's reconstruction of that day (§2.3, axis 3) is what
   keeps it from contaminating the running-median bound (§3.6).

**Methodological change of this run.** Security is promoted from narrative colour to a **named
parameter** (`ADJ_CASES_SECURITY`), on the test the previous runs applied to strikes: an incident
counts when it is reported as *stopping* a reporting activity at a named site, not when it is
merely an incident. Four such stoppages are named inside the cohort week.

**Why both headlines rose, and why the tails rose more.** The front-end news was bad on six axes
and good on two, so the medians lengthen; but the characteristic EW45 event is an **absolute
stoppage at a named site** rather than a slow-down, which is a dispersion phenomenon — hence `s`,
`s_com` and `s_cte` all widen and `s4` moves (+0.012 on both metrics) by more than `u0`
(+0.008 / +0.005). The death tail rises for the additional and independent reason that the
harmonisation batch was observed **not** to settle.

---

## 8. Sensitivity (median `u0` / `s4`, one block at a time, paired 40 000-draw stream)

| variation | `u0` | `s4` |
|---|---|---|
| **baseline (DRC cases)** | **0.802** | **0.127** |
| cases `m` held at 2026-11-03's U(4.72, 8.12) | 0.793 (−0.009) | 0.122 (−0.005) |
| cases `m` lengthened a further +3 % | 0.809 (+0.006) | 0.130 (+0.003) |
| cases `s` held at U(0.78, 1.25) | 0.804 (+0.002) | 0.124 (−0.002) |
| cases `q` held at U(0.040, 0.140) | 0.801 (−0.002) | 0.122 (−0.005) |
| `b_h` held at U(56, 102) | 0.802 (+0.000) | 0.125 (−0.001) |
| `b_h` at U(42, 46) (van de Kassteele-like) | 0.802 (+0.000) | **0.095 (−0.032)** |
| **baseline (DRC deaths)** | **0.883** | **0.215** |
| deaths `m_com` held at U(8.52, 13.26) | 0.879 (−0.004) | 0.210 (−0.005) |
| deaths `m_cte` held at U(6.52, 9.24) | 0.882 (−0.001) | 0.214 (−0.001) |
| deaths `s_com` held at U(0.96, 1.41) | 0.884 (+0.001) | 0.213 (−0.002) |
| deaths `w_com` held at U(0.57, 0.69) | 0.883 (−0.000) | 0.216 (+0.001) |
| deaths `q` held at U(0.070, 0.205) | 0.882 (−0.001) | 0.211 (−0.004) |
| deaths `b_h` held at U(56, 102) | 0.883 (+0.000) | 0.213 (−0.002) |

(Sensitivity baselines are recomputed on a 40 000-draw paired stream and so differ from the
published medians by ≤ 0.007 — Monte Carlo noise plus the median-coherence shift of §4.)

Read: **the case headline is still largely inert to the `m` judgement.** Reverting the whole of this
run's +4.26 % lengthening moves `u0` by only **−0.009** and `s4` by −0.005, and a further +3 %
lengthening would move `u0` by +0.006. So even the largest median move of the run series is worth
less than one percentage point of the headline — which is the right reassurance to have when six
indicators move at once and some of them will reverse. **The case tail, by contrast, is split
evenly between `m` and `q`** (−0.005 each), and the `b_h at U(42,46)` row again shows that
horizon 0 is robust to the tail assumption while the +4 residual is not (−0.032, a quarter of the
value). **On the death side the `s4` move is again mostly the lumpy channel**: `q_deaths` accounts
for +0.004, `b_h` for +0.002 and `s_com` for +0.002, while `m_com` accounts for +0.005 of a
+0.012 total and `m_cte` for essentially none. **The harmonisation batch remains the single most
load-bearing judgement in the death row, and the one with the least evidence behind it.**

---

## 9. Methodological and benchmark sources (web; **no current-outbreak figure taken from the web**)

Accessed / re-verified **2026-11-10** unless noted. All are population-level statistical or
epidemiological sources; none contains or contributes operational biological or clinical method,
and none was consulted for any.

1. **Tariq A., Yan P., Bleichrodt A., Chowell G., "Nowcast-It: A Practical Toolbox for Real-Time
   Adjustment of Reporting Delays in Epidemic Surveillance", *Viruses* 2025;17(12):1598,
   doi:10.3390/v17121598** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>.
   Reverse-time-hazard nowcasting on right-truncated triangles; surges handled by "replacing the
   last data point … as the running median of the previous three data points" — the rule applied in
   §3.6. The toolbox has no automatic spike-detection rule; the adjustment is a user judgement.
   (Verified directly in the 2026-10-27 run; carried forward unchanged.)
2. **Johnson K.E. et al., "Baseline nowcasting methods for handling delays in epidemiological
   data", *Wellcome Open Research* 2026;10:614, doi:10.12688/wellcomeopenres.25027.2** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC13005074/> · project page
   <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>. Reporting triangle in wide
   format; reporting delays "create downward bias in the latest data". The framing behind horizon 0.
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", *PLOS Comput Biol* 19(8):e1011394 (2023), doi:10.1371/journal.pcbi.1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>.
   "Same-day values covered 50–60 % of the ultimately reported hospitalizations"; "around 85 % were
   reached after 14 days"; "even after 70 days, there were upward corrections of more than 3 %";
   the "values of around 40 days as chosen by most teams may have been too low". The empirical shape
   behind the front-loaded case profile, the non-trivial >+4-week residual and the drawn `b_h`.
4. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases", *PLoS Comput Biol* 20(10):e1012520 (2024),
   doi:10.1371/journal.pcbi.1012520** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (preprint <https://arxiv.org/pdf/2405.08841>). Load-bearing in §3.2: "during the increasing
   phase of an epidemic, patients with short delays are overrepresented in the recent data"; "when
   the epidemic is decreasing, patients with long delays are overrepresented in the recent data".
   EW45 is the first week of this run series in which **both** metrics are decreasing.
5. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics* 27:123–131** — <https://pubmed.ncbi.nlm.nih.gov/31080016/>.
   (Publisher page and PubMed record refuse automated fetch; cited from the indexed record as in
   previous runs.) **Mean reporting delay 11.6 days (95 % CI 11.3–11.9)**, SD 8.5 → 6.0 days;
   nowcasts failed "when the reported incidence abruptly changed over time". **The sole external
   anchor for the level of `m`** (§4.3), and the caution behind this run's wide `s`.
6. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X> (403s to automated fetch;
   cited from indexed search). Mean reporting delay declined **81.1 %, from 17.4 weeks (95 % CI
   13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2) in September 2018** — the basis for a long
   but shrinking tail, i.e. a non-trivial `b_h`.
7. **"Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019",
   *J R Soc Interface* 17(169):20200447** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>.
   "The uncertainty in the reporting delay is greatest in the most recently reported (last observed)
   weekly incidence data point; thus, we exclude the last weekly incidence data point." The excluded
   point is precisely the quantity estimated here.
8. **van de Kassteele J., Eilers P.H.C., Wallinga J., "Nowcasting the Number of New Symptomatic
   Cases During Infectious Disease Outbreaks Using Constrained P-spline Smoothing",
   *Epidemiology* 30(5):737–745 (2019)** — <https://www.researchgate.net/publication/333799937>.
   ~99 % of cases reported within roughly six weeks (D ≈ 42 d) in a strong European surveillance
   system — the lower reference point for the drawn `b_h` range U(56, 109) and the `b_h at U(42,46)`
   sensitivity row.
9. **Höhle M., an der Heiden M., "Bayesian nowcasting during the STEC O104:H4 outbreak in Germany,
   2011", *Biometrics* 70(4):993–1002 (2014)**. The hierarchical Bayesian occurrence-date
   nowcasting framework this model follows in structure.
10. **epiforecasts.io, "Estimating the current size of the 2026 DRC Bundibugyo virus outbreak"** —
    <https://epiforecasts.io/BVDOutbreakSize/v1/analysis> (page data current to **6 September
    2026**, last updated 9 September 2026; **re-fetched 2026-11-10 and unchanged**). Used **only**
    as an external sanity check on the *level* of the delay components (§4.3): onset-to-report Gamma
    with implied mean ≈ 4 days and onset-to-death (two convolved Gammas) with implied mean ≈ 13
    days, from a Bayesian reanalysis of the 2012 Isiro line list. **No current-outbreak count, case,
    death or date is taken from this page**, and its vintage is nine weeks behind this run's anchor.
11. **WHO, Disease Outbreak News, "Ebola disease caused by Bundibugyo virus — Democratic Republic of
    the Congo and Uganda" (2026-DON614, published 1 August 2026, corrigendum 3 August 2026)** —
    <https://www.who.int/emergencies/disease-outbreak-news/item/2026-DON614> (cited from the
    2026-11-03 run's verified fetch; not re-fetched this run because the run parameters forbid
    taking current-outbreak figures from the web and nothing beyond the mechanism statement is
    needed). Directly relevant to `q_deaths`: "the large number of reported cases on 22 July
    represents the completion of a data reconciliation exercise", with the matching death spike
    "including deaths that occurred earlier in the outbreak, rather than newly recorded deaths"; and
    a health zone "awaiting data harmonisation at the health province level". This is the
    **mechanism** the 29 October Ituri exercise instantiates, stated by WHO for the July event.
    **Used only as a mechanism statement; no current-outbreak figure is taken from it.**
12. **`baselinenowcast` package vignette, "Getting Started with baselinenowcast" (CRAN)** —
    <https://cran.r-project.org/web/packages/baselinenowcast/vignettes/baselinenowcast.html>
    (fetched **2026-11-10**; **new to this run's reference list**). Methodological only: the
    reporting triangle has "rows … reference dates and columns … reporting delays"; the delay
    distribution is "the proportion of the final number of cases reported on a particular delay";
    and, load-bearing for §3.8's circularity caveat, right-truncated counts "will typically show a
    decline in the number of reported observations in the most recent time points", the most recent
    points being where "the highest proportion of the data has yet to be observed". That is exactly
    the shape EW45 printed, and it is the reason this run does not read the −4.7 % / −8.8 % fall as
    unambiguous evidence about occurrence.
13. **ECDC, "Ebola disease outbreak in the Democratic Republic of the Congo and Uganda"** —
    <https://www.ecdc.europa.eu/en/ebola-outbreak-democratic-republic-congo-and-uganda>.
    **Deliberately NOT fetched this run.** Previous runs used it as a public coherence check on the
    in-repo series; this run's parameters forbid fetching current-outbreak figures from the web, so
    the check was skipped and its absence is recorded as a limitation in §3.8.

Two bounded web searches were run on **2026-11-10**: `Bundibugyo Ebola DRC 2026 nowcast reporting
delay backfill estimate current outbreak size forecast` returned nothing newer than ref 10 (the
most recent public estimates it surfaced are from May–June 2026 and are superseded), and
`nowcasting reporting delay distribution right truncation epidemic surveillance method 2025 2026
reporting triangle` surfaced ref 12. **No current-outbreak figure from any search result is used.**

**Safety boundary.** Only population-level surveillance quantities are used anywhere above: counts,
coverage shares, completeness percentages, queue lengths, consumable- and equipment-availability
statements at the facility-network level, and throughput proxies. No laboratory, clinical,
sample-handling, treatment or other operational protocol detail from any source — in-repo or web —
is used, reproduced or relied on, and none is present in the model code. `pharma_summary.json` was
read far enough to establish that its recent content is treatment-protocol material and was then
**excluded from this analysis entirely** (§2.4).

---

## 10. Reproduction and self-check

```
python3 reasoning/code/2026-11-10_nowcast_delay_model.py
```

(standard library only; ~1 min) prints the full derivation — the series provenance and the derived
anchor and cohort week, the pipeline holes, the four-axis reconciliation including the
reconstruction of 2 November, the weekly-increment / laboratory / cascade / death-channel /
running-median / Sunday-share tables, the explicit list of what the evidence cannot assess, every
prior with its named per-signal contribution, the Monte Carlo identities, the level check, the
sensitivity grid, the implied counts with the CFR diagnostic, and the prior-run scoring — and writes
the 18-row CSV.

Checks performed by the script and all passing:

* **derivation, not assumption**: `anchor_date`, `current_week_ending`, the cohort days and the
  four horizon week endings are all computed from the series and the calendar; the script asserts
  `anchor 2026-11-07 = 10 920 / 5 323` against the runtime contract, that `current_week_ending` is
  a Sunday, and that the horizons are 2026-11-15 / -22 / -29 and 2026-12-06;
* **four-axis reconciliation**: community + intra-CTE deaths equal the day's confirmed deaths
  exactly on 5 of 5 itemised cohort days; laboratory positives equal new confirmations on 5 of 5;
  the missing 2 November reconstructs to exactly 74 / 38 (asserted); the series/narrative ±1
  differences of 6 and 7 November cancel exactly over 4–7 November (asserted);
* **harmonisation arithmetic** `5 026 + 32 + 314 = 5 372` and `5 026 + 32 + 45 = 5 103` asserted,
  and the eight-day post-harmonisation death chain printed to show the batch never re-entered;
* every fraction ∈ [0, 1], written to exactly 3 decimal places;
* `lo90 ≤ lo80 ≤ … ≤ lo10 ≤ median ≤ hi10 ≤ … ≤ hi90` on all 18 rows;
* `still_unreported` non-increasing in k and ≤ `unreported_this_week` **at every quantile level**,
  both pointwise in the draws and in the written file;
* the identities `u0 = Σ l_k + s_4` and `s_k = u0 − Σ_{j≤k} l_j` exactly on every sample path, and
  to 3 dp for the published medians (cases 0.802, deaths 0.883);
* 18 data rows, header **byte-identical** to `2026-11-03_full.csv` (including CRLF line endings),
  19 CRLF-terminated lines in total, 3 717 bytes;
* `horizon_week_ending` equals `current_week_ending + 7k` on every row;
* file re-read from disk after writing and re-validated.
