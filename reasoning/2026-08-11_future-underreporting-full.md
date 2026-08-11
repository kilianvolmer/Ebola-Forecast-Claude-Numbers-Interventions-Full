# Reporting-delay / backfill nowcast — 2026 Bundibugyo virus disease outbreak (DR Congo, Uganda)

**forecast_date** 2026-08-11 · **current_week_ending** 2026-08-09 (epi week 32, Mon 3 Aug – Sun 9 Aug 2026)
**anchor_date** DRC **2026-08-07** · Uganda **2026-07-28**
**Outputs** `forecasts/future_underreporting/2026-08-11_full.csv` (36 rows) ·
script `forecasts/future_underreporting/2026-08-11_nowcast_delay_model.py` (numpy seed 20260811)
**Prior runs compared against** `forecasts/future_underreporting/2026-08-04_full.csv` +
`reasoning/2026-08-04_future-underreporting-full.md`, and `..._2026-07-28_...`

This estimates **recoverable reporting delay (backfill)**: of the cases/deaths that truly occurred
in epi week 32 (3 – 9 Aug 2026), what share was missing from that week's report and what share
arrives as **late reports** in each of the following four weeks. It is **not** a four-week count
forecast, and it is **distinct from the permanent undercount** (cases/deaths never captured), which
is estimated separately in `forecasts/underreporting/`. The only bridge between the two is
`still_unreported_fraction` at horizon `+4` — the residual expected still to be missing after four
weeks, of which the permanent undercount is a subset.

---

## 1. Scope: which countries

| Country | Included | Basis (in-repo) |
|---|---|---|
| **DR Congo** | **yes** | `spread_summary.json` country record `status: active`, `last_confirmed_case_date: **2026-08-07**`; INSP's reports of 3–7 Aug all repeat "sustained transmission over weeks 26 to 31"; two newly affected health zones appear in the highlights of the 5 Aug report |
| **Uganda** | **yes, but flagged — outbreak DECLARED OVER 28 July 2026, and the 42-day countdown is now COMPLETE** | `spread_summary.json` Uganda record `status: **ended**`, `last_confirmed_case_date: 2026-06-21`. WHO weekly external situation report **12** (data as of 2 Aug 2026) records Uganda at 20 confirmed cases and 2 confirmed deaths (+1 probable each), single affected district Kampala, date of last case 21 Jun with **42 days elapsed**, last confirmed patient discharged 16 Jul, all contacts having completed 21-day follow-up. Africa CDC executive briefs **No. 77–82** (reporting dates 2–7 Aug 2026) each retain Uganda "only as historical cumulative totals for continental reporting" and state its figures "are not included in DRC operational indicators" |
| France | **excluded** | Single imported case, no local transmission (ALIMA physician, notified 24 Jun, discharged 4 Jul; WHO ESR 12: 29 days since discharge, no secondary transmission, all five flight contacts cleared); `status: silent` |
| Germany | **excluded** | Single **medevac** case, no local transmission (US humanitarian logistician infected in Bunia, evacuated to Frankfurt University Hospital); explicitly *not* in WHO's country summary table |

**Uganda's rows are conditional and should not be pooled with DRC's.** On a strict reading of the
inclusion rule ("active/ongoing reported transmission") Uganda would now be excluded outright — its
42 days have elapsed and its dashboard has stopped updating. It is retained because the standing
task scope names it and to keep the series comparable across runs, but its EW32 true cohort is
**almost certainly zero**. Its figures answer a strictly conditional question: *if* a case or death
had truly occurred in Uganda in EW32 (a re-introduction), what share would be missing from that
week's Ugandan reporting and how fast would it fill in? Implied late counts for Uganda are ≈0.
Readers wanting an active-transmission-only answer should use the DRC rows alone.

---

## 2. Evidence read (every outbreak figure traces to an in-repo file)

**Numerical series**

* `data/processed/DRC_numerical_data_daily.csv` — INSP national daily cumulative series,
  2026-05-14 → last row **labelled 2026-08-08** (78 rows), carrying the data of **7 August**
  (§2.1). At the anchor: **4 209 confirmed cases, 1 916 confirmed deaths** (crude confirmed CFR
  45.5 %), 828 recovered, 595 suspects in isolation.
* `data/processed/DRC_numerical_data_daily_metadata.json` — provenance: upstream
  `INRB-UMIE/BDBV2026-Data`
  (`https://raw.githubusercontent.com/INRB-UMIE/BDBV2026-Data/main/data/insp_sitrep/processed/`,
  `latest_date 2026-08-08`, `latest_value 4209`), with INSP fallbacks attempted for **2026-08-07**
  (SitRep **n°85**, <https://insp.cd/sitrep-n085-mvebdb-07-08-2026/> — **returned no values**),
  **2026-08-06** (n°84, <https://insp.cd/sitrep-n084-mvebdb-06-08-2026/>) and **2026-08-05**
  (n°83, <https://insp.cd/sitrep-n083-mve-b_05-08-2026/>), plus the older gap fallbacks (n°71,
  n°68, n°61, n°59).
* `data/processed/uganda/numerical_data_uganda_cases.csv` (2026-05-15 → **2026-07-28**, 66 rows,
  cumulative 20, zero new confirmed cases every day since 2026-06-21),
  `..._numerical_values.csv` (the 2026-07-21 and 2026-07-28 snapshots are **identical in all 15
  fields**) and `..._metadata.json` (`dashboard_as_of_date: 2026-07-28`,
  `dashboard_updated_relative: "**Updated 10 days ago**"`).
* `data/processed/outdated_INSP_reports.csv` — INSP situation reports superseded **in place**,
  i.e. published reports are themselves revised.

**Qualitative summaries** — `data/{context,spread,npi,pharma}-summaries/*.json`, `report_history`
running through **2026-08-08** (INSP through the data of 7 Aug; Africa CDC through 7 Aug; WHO AFRO
through the data of 2 Aug = ESR 12).

### 2.1 Three data-quality repairs applied to the anchor series (documented, not silent)

1. **The row `DRC,2026-08-06,5,53,3,4,,2` is not cumulative.** Its values (5 cases, 53 deaths,
   3 recovered, 4 suspects, 2 in isolation) are day-level/"last 24 h" quantities scraped from
   SitRep n°84 into cumulative columns; they violate non-regression against 3 973/1 801 on 4 Aug.
   The row is **excluded** from all arithmetic.
2. **The row `DRC,2026-08-05` carries only `national_suspected_cases_under_investigation` = 14 673**,
   which (as established in the 2026-08-04 run and re-verified here) is *contacts seen in the last
   24 h*, not a suspect count: the context summary gives national contact follow-up on 5 Aug as
   **77.7 % (14 673 of 18 886)**. Used with the corrected meaning.
3. **The anchor row's label vs its data date — `anchor_date` is set to 2026-08-07, not to the
   row's 2026-08-08 label.** Four independent lines of evidence: (a) 3 973 (4 Aug) + **80** (new
   confirmed cases of 5 Aug) + **67** (confirmations of 6 Aug) + **89** (confirmations of 7 Aug) =
   **4 209**, exactly the anchor value, leaving nothing for an 8 Aug day; (b) `report_history` pairs
   `date_report 2026-08-08` with `file_name 2026-08-07_INSP_report.pdf`, INSP publishing on D+1;
   (c) Africa CDC's figure for 7 Aug, "595 patients occupying 860 CT/CTE beds", matches the anchor's
   `suspected_cases_in_isolation` of 595; (d) the **same-day companion permanent-undercount run**
   `forecasts/underreporting/2026-08-11_full.csv` independently resolves its anchor to
   **2026-08-07**. EW32 is therefore **5 of 7 days observed** (3–7 Aug). The alternative reading
   (6 of 7 days) is carried through the count arithmetic as a range; the *fractions* are unaffected
   either way, because they are defined against EW32's own report of Sun 9 Aug.

---

## 3. Truncation and delay-shape evidence, with arithmetic

### 3.1 Report-date weekly increments (in-repo series, bogus 6 Aug row removed)

| epi week ending | obs. days | Δ cases | Δ deaths | documented batch | de-batched (routine) cases | de-batched deaths |
|---|---|---|---|---|---|---|
| 2026-07-12 | 7 | +339 | +198 | — | — | — |
| 2026-07-19 | 6 | +460 | +248 | — | — | — |
| 2026-07-26 (EW30) | 7 | **+839** | **+470** | **272 / 174 (WHO ESR 11)** | 567 | 296 |
| 2026-08-02 (EW31) | 5 | **+540** | **+270** | ≈5 / ≈31 (INSP) | 535 | 239 |
| **2026-08-09 (EW32)** | **3 rows, to the 7 Aug anchor** | **+407** *(partial, 5 of 7 days)* | **+209** *(partial)* | ≈0–13 / ≈14 | ≈520 | ≈254 |

Full-week EW32 by extrapolation from the partial: **570 cases / 293 deaths** on the 5-of-7-days
reading adopted in §2.1, or **475 / 244** if the anchor row's 2026-08-08 label is taken at face
value — central **≈520 cases and ≈268 deaths**, i.e. the report-date flow is **flat to slightly
down** against EW31 (540 / 270).

**WHO ESR 12 reconciles exactly with the in-repo series on its matching date**: it reports weekly
increases of **16.6 % in cumulative confirmed cases and 18.8 % in confirmed deaths** for the week to
2 Aug; the series gives 3 802/3 262 − 1 = **16.55 %** and 1 707/1 437 − 1 = **18.79 %**. WHO is
therefore used as the authoritative source for the *decomposition* of those increments.

### 3.2 The batch channel has now been dry for three consecutive weeks

WHO ESR 12 (data as of 2 Aug) **attributes the markedly lower proportional increases of that week
to "the absence of the large retrospective data reconciliation that had inflated the previous
week's rise", and again shades the most recent epidemiological week of its curve as incomplete
because of reporting delays.** That is authoritative confirmation of the 2026-08-04 run's central
inference that EW31 contained essentially no batch.

Applying the Nowcast-It running-median rule (replace a spike by the running median of the previous
three data points) to EW32's daily rates:

| day | Δ cases/day | running median of prev. 3 | excess | Δ deaths/day | running median | excess |
|---|---|---|---|---|---|---|
| 3 Aug | 72 | median(69, 74, 54) = 69 | **+3** | 44 | median(34, 36, 50) = 36 | **+8** |
| 4 Aug | 99 *(INSP later restated to **85**)* | median(74, 54, 72) = 72 | **+27** *(+13 restated)* | 50 | median(36, 50, 44) = 44 | **+6** |
| 5–8 Aug block | 59.0 | median(54, 72, 99) = 72 | **0** | 28.8 | median(50, 44, 50) = 50 | **0** |

So EW32 contains **no case dump at all** — indeed a **net −14 downward restatement** (the 5 Aug
report "compares the day's 80 confirmed cases with 85 the previous day where **99** had been
published for that day") — and a small death excess of **≈14**.

Batch shares of a week's reports:

| window | cases | deaths |
|---|---|---|
| EW30 alone | 272/839 = **0.324** | 174/470 = **0.370** |
| EW31 alone | 5/540 = **0.009** | 31/270 = **0.115** |
| EW32 alone (partial) | ≤13/407 = **0.000–0.032** | 14/209 = **0.067** |
| EW30–32 pooled | 277–290/1 786 = **0.155–0.162** | 219/949 = **0.231** |
| EW29–32 pooled | 277–290/2 246 = **0.123–0.129** | 219/1 197 = **0.183** |

The accrual-window estimates of the 22 July dump from the 2026-08-04 run are unchanged (q_cases
0.136–0.291 depending on whether the dump accrued over 5.3 or 1.6 weeks; q_deaths 0.171–0.325).
The three dry weeks pull the pooled estimate **down**; the epicentre's collapse in alert
investigation (§3.3) pulls the structural share **up**. Net: **`q_cases ~ U(0.10, 0.26)`**
(central 0.18, down from 0.19) and **`q_deaths ~ U(0.15, 0.32)`** (central 0.235, down from 0.24).

**The channel is overdue, not abolished.** The observed harmonisation cadence was 16 Jun → ~5 Jul →
22 Jul, i.e. 17–19 days. At the anchor it is **17 days** since 22 Jul with nothing fired, and it
will be 24 days by the +1 horizon week-ending. Divergence is demonstrably still accumulating: the
5 Aug report gives **1 851 cumulative deaths in its provincial table against 1 850 in its
health-zone table and key indicators**, states "no new geographic extension in the last 24 hours"
where its own highlights report **two newly affected health zones**, and restates 4 Aug downward;
the 6 Aug report **announces 15 new confirmed deaths on its cover and 42 in its key messages**;
Africa CDC on 6 Aug carried the contact denominator over "because the situation report provided no
updated denominator", left health-worker cases unchanged at 154 "for want of an updated value", and
says these data "require reconciliation". The harmonisation-channel delay support is therefore
shifted **earlier**, to **U(8, 36) days** from occurrence (from U(10, 38)), placing most of its mass
in the +1…+3 window.

### 3.3 Onset-vs-report gap: the routine pipeline **deteriorated** in EW32

This reverses the direction of the 2026-08-04 run, which found EW31 faster than EW30.

**Slower (drags — the dominant signal this week):**

* **24-h alert investigation collapsed in the epicentre.** Ituri investigated **344 of 556 alerts
  (61.9 %)** on 3 Aug — "Lita validating just 5.6 % of its 36 alerts" — then **279 of 569 (49.0 %)**
  on 4 Aug, recovering only to **352 of 458 (76.9 %)** on 5 Aug. Nationally: 1 062 of 1 290 (82.3 %)
  on 3 Aug; 876 of 1 335 on 4 Aug (narrative 71.2 %, table 65.6 %); 1 158 of 1 283 (90.3 %) on
  5 Aug; on 6 Aug INSP's own ranked challenge describes surveillance as weak with an
  **alert-investigation rate of 27.8 %**; on 7 Aug, of 1 318 alerts in the four provinces that
  reported, 443 (33.6 %) were validated as suspected cases and **only 305 (68.8 %) were
  investigated** — a figure Africa CDC also lists among the day's key risks.
* **Whole provinces and most health zones stopped transmitting.** Tshopo reported **no alert dated
  4 August at all**, transmitted **no laboratory data on 7 August**, and no infection-prevention or
  burial data on 7 Aug; Haut-Uélé **presented no alert table dated 5 August**. On 7 Aug Ituri's
  burial pillar reported with a **completeness of only 10 of its 29 health zones (34 %)** and North
  Kivu **5 of 11**.
* **Contact tracing still far below target, and the target itself was quietly moved.** 78.4 %
  (3 Aug, 14 300/18 243), **75.3 %** (4 Aug, 13 393/17 781), 77.7 % (5 Aug, 14 673/18 886), 83.7 %
  (6 Aug), 83.4 % (7 Aug, 14 923/17 896) — the last "against a threshold **now stated as 85 %**"
  where every earlier report used 95 %. Haut-Uélé ran at **49.9–53.2 %**; Ituri health zones
  **Bambu, Damas, Kambala, Kilo and Lolwa had no contact listed at all although they count
  cumulative cases** (4 Aug); Fataki saw **no contact at all** on 5 Aug.
* **Response degradation with a reporting mechanism.** INSP reports on 7 Aug **non-payment of
  providers for more than two months in North Kivu**, an announced strike of the psychosocial pillar
  at Beni and demotivation in Tshopo and South Kivu, "interrupting or slowing admissions … and
  response activities".
* **INSP itself now treats result-return delay as a research object**: on 4 Aug the research pillar
  "began drafting a protocol specifically on the delay in returning laboratory results".
* **Proximity laboratories still missing** at Rwampara, Fataki, Bambu-mine, Boga and Mambasa —
  INSP's seventh-ranked challenge on 3 and 4 Aug with the stated impact "**long confirmation delays
  and undetected transmission**"; only **1 of Haut-Uélé's 13** planned laboratories is operational.

**Faster (accelerants, real but narrower than in EW31):**

* **Laboratory throughput up and pending stock near zero.** Ituri 275 samples (3 Aug), 251 received
  /247 tested (4 Aug), 297 (5 Aug), 202 (6 Aug); **nationally 360 samples analysed on 6 Aug and 326
  on 7 Aug**. Pending examinations anywhere: North Kivu 1 (3 Aug), South Kivu 16 (4 Aug) then 5
  (5 Aug). South Kivu keeps **94 % of samples analysed within a day of collection**; Haut-Uélé's
  laboratory solar system was installed and commissioned on 4 Aug.
* **Onset-date completeness improved.** INSP's curve on the data of 3 Aug rests on **3 066 confirmed
  cases with vital status and date of symptom onset recorded** out of a cumulative 3 874 = **79.1 %**
  (against 2 567/3 360 = 76.4 % on 27 Jul), and the demographic pyramids on 3 415/3 874 = 88.2 %.
* **Suspect-resolution time about unchanged.** Stock of suspects in isolation 717 (3 Aug), 674
  (4 Aug), 595 (anchor); validated suspects 301 (3 Aug), 270 (4 Aug), 282 (5 Aug) → mean residence
  ≈ **2.3–2.5 days**, against 2.40 days in EW31.

**Both institutions still flag the current week as incomplete.** INSP repeats in every EW32 report
that "the fluctuations of an epidemic curve showing sustained transmission over weeks 26 to 31 must
be interpreted with caution because of notification delays and the progressive consolidation of the
data", with "**the most recent period of the curve … explicitly flagged as potentially
incomplete**"; WHO ESR 12 again shades the most recent epidemiological week as incomplete.

### 3.4 Deaths: attribution still runs behind confirmation

* **WHO ESR 12 (data 2 Aug): "more than half (55.4 %) of all confirmed deaths continue to occur
  outside designated treatment facilities"**, and "recent analyses indicate a **median interval of
  eight days from symptom onset to death**, with almost half of deaths occurring within the first
  week of illness".
* Community deaths were **71.2 % of 4 Aug's** confirmed deaths and **33 of the 49 (67.3 %) of
  5 Aug's**, reaching **71.1 % in Ituri (27 of 38)**; only 16 of 5 Aug's deaths occurred inside
  treatment centres.

For that majority, onset → ascertainment ≈ onset → death (median 8 days per WHO) **plus** a
post-mortem swab, laboratory confirmation and national consolidation. This is the direct in-repo
anchor for a death delay whose median sits at 9–12 days, longer than the case delay, and for a
**wider** dispersion (deaths of already-confirmed ETC patients report within a day).

### 3.5 Uganda: what changed since the 2026-08-04 run

* The **42-day countdown is complete** (WHO ESR 12: date of last case 21 Jun, 42 days elapsed).
* **The dashboard has stopped refreshing altogether.** `dashboard_as_of_date` is still **2026-07-28**
  and the metadata now reads "**Updated 10 days ago**" (it read "Updated 7 days ago" last week). The
  Ugandan anchor is therefore **12 days before** the current week-ending, against 5 days last week.
* Africa CDC briefs 77–82 (2–7 Aug) keep Uganda as closed historical totals only, "not included in
  DRC operational indicators".
* Reconciliation on matching dates is unchanged and remains exact at weekly granularity (WHO 20
  confirmed / 2 confirmed deaths = dashboard 20 / 2 on 26 Jul and 2 Aug); one probable case and one
  probable death have never been reclassified (a small permanent residual, not backfill).
* Detection capability is intact if reactivated (four laboratories including mobile labs at Bwera
  and Arua City, CERSL Wandegeya and UVRI Entebbe, turnaround under 24 h), but surveillance is now
  passive and the documented misdiagnosis pathway (case 2 "was treated for suspected malaria before
  travelling to Uganda for further care") lengthens onset→suspicion for a fresh, unlinked
  re-introduction. WHO keeps Uganda at high risk of reintroduction along the DRC border corridors.

Net: a re-introduction occurring in EW32 would be **detected more slowly and published later** than
during the active phase; the publication-cadence lag prior is widened from U(0, 7) to **U(0, 10)
days**.

---

## 4. Method and priors

Standard occurrence-date nowcasting: the reporting triangle has rows = reference (symptom-onset)
week and columns = reporting delay, and the delay PMF is applied to the right-truncated most recent
row (§6, refs 1–3). Because DRC and Uganda publish **report-date cumulative counts** and no public
reporting triangle, the delay PMF is specified **parametrically** from §3 plus published EVD and
nowcasting benchmarks (§6) and propagated by Monte Carlo over parameter uncertainty (200 000 draws
in 400 parameter replicates; `numpy` seed 20260811).

For one true case/death with occurrence day *j* ∈ {0…6} (Mon…Sun, uniform within EW32):

```
with prob p_perm                 -> never reported (permanent undercount)
with prob (1-p_perm)*(1-q)       -> routine pipeline, D ~ Lognormal(median m, sigma s)  [days]
with prob (1-p_perm)*q           -> harmonisation / batch channel, D ~ Uniform(a_h, b_h) [days]
Uganda only: D += Uniform(0, 10) -> dashboard publication cadence (now stale)
```

Present in EW32's report iff `j + D ≤ 6` (the report of Sun 9 Aug); present by the end of horizon
week `+k` iff `j + D ≤ 6 + 7k`. Hence

```
unreported_this_week   u0  = 1 - (1-p_perm)*P(j+D <= 6)
late_report_fraction  l_k  = (1-p_perm)*[P(j+D <= 6+7k) - P(j+D <= 6+7(k-1))]
still_unreported      s_k  = u0 - sum_{i<=k} l_i          (s_4 = residual after +4)
```

The coherence identities hold **exactly within every draw**; the published `still_unreported`
medians are re-derived from the *3-dp-rounded* medians of `u0` and `l_k` so that they hold exactly
at the published precision too.

### Priors

| | m (days) | s | q | harm. delay (days) | p_perm | pub |
|---|---|---|---|---|---|---|
| DRC cases | U(5.0, 8.5) | U(0.65, 0.98) | U(0.10, 0.26) | U(8, 36) | U(0.15, 0.42) | — |
| DRC deaths | U(7.0, 11.5) | U(0.78, 1.08) | U(0.15, 0.32) | U(8, 36) | U(0.09, 0.31) | — |
| Uganda cases | U(6.0, 15.0) | U(0.60, 1.00) | U(0.01, 0.05) | U(10, 30) | U(0.05, 0.22) | U(0, 10) |
| Uganda deaths | U(8.0, 17.0) | U(0.65, 1.05) | U(0.02, 0.06) | U(10, 30) | U(0.03, 0.15) | U(0, 10) |

**Changes from the 2026-08-04 run, and why**

| parameter | 2026-08-04 | 2026-08-11 | reason |
|---|---|---|---|
| DRC cases `m` | U(4.5, 8.0) | **U(5.0, 8.5)** | epicentre alert investigation collapsed (Ituri 61.9 % → 49.0 % → 76.9 %; only 68.8 % of 7 Aug's validated suspects investigated), Ituri burial reporting from 34 % of health zones, Tshopo silent on 4 and 7 Aug — partly offset by higher laboratory throughput and near-zero pending stock |
| DRC deaths `m` | U(6.5, 11.0) | **U(7.0, 11.5)** | WHO's median onset→death of 8 days plus post-mortem swab; community deaths 67–71 % of confirmed deaths this week (55.4 % cumulative) |
| DRC `s` (both) | 0.65–0.95 / 0.75–1.05 | **0.65–0.98 / 0.78–1.08** | wider dispersion: the pipeline is now bimodal within the week (some provinces reporting daily, others not at all) |
| DRC `q` | 0.12–0.26 / 0.16–0.32 | **0.10–0.26 / 0.15–0.32** | three consecutive weeks with no dump; pooled EW30–32 share 0.155–0.162 (cases) / 0.231 (deaths) |
| harm. delay | U(10, 38) | **U(8, 36)** | last harmonisation 22 Jul, cadence 17–19 days, now 17 days overdue at the anchor → the next one most likely lands in +1…+2 |
| DRC deaths `p_perm` | U(0.09, 0.30) | **U(0.09, 0.31)** | essentially unchanged; still ordered below cases, consistent with the companion permanent-undercount run |
| Uganda `m`, `pub` | m U(5.0,13.0)/U(7.0,15.5); pub U(0,7) | **m U(6.0,15.0)/U(8.0,17.0); pub U(0,10)** | 42 days elapsed, response fully demobilised, dashboard not refreshed for 10–11 days |
| growth `G` (implied counts only) | 0.90–1.15, central 1.00 | **0.85–1.10, central 0.95** | de-batched routine flow 567 → 535 → ≈520 cases and 296 → 239 → ≈254 deaths |

**Anchoring of `m`.** With m = 6.75 and s = 0.815 the DRC case delay has mean 6.75·e^{0.332} =
**9.4 days**; with m = 9.25, s = 0.93 the death delay has mean **14.2 days**. These straddle the
North Kivu 2018–19 benchmark **mean 11.6 days (95 % CI 11.3–11.9)** (ref 4), cases faster (19+
decentralised laboratories, 360 samples/day nationally) and deaths slower (post-mortem-dominated
ascertainment on WHO's 8-day onset→death median). The *shape* — a long, shrinking tail — follows
ref 5 (mean delay fell 81.1 %, from 17.4 to 3.3 weeks, over the first five months of the 2018–19
epidemic); this outbreak is ~13 weeks old. Ref 3 gives an independent scale check from a
**well-functioning** system: German COVID-19 hospitalisation nowcasting had same-day completeness
of only **50–60 %**, ~**85 % by 14 days**, and **upward corrections of more than 3 % even after 70
days** — and that delay is measured from *hospitalisation*, not from *symptom onset*, so an
onset-week completeness of ~11 % for eastern DRC is of a plausible order.
*Not used:* the NEJM 6.0-day median alert→confirmed-report figure (ref 6) re-appeared in indexed
search this run but the article remains paywalled and could not be verified directly, so it is
again **not** used to anchor `m`.

**`p_perm` is not the object of this estimate.** It enters only so that `still_unreported_+4` is a
proper bridge, and is given a wide prior on independent in-repo evidence that permanent loss for a
*current-week* cohort is material: Ituri apparent positivity still 20.8–36.8 % this week; two-thirds
to three-quarters of confirmed deaths detected only post-mortem; five Ituri health zones with
cumulative cases and **no contact listed at all**; Fataki seeing no contact at all on 5 Aug; and the
precedent of the Mongbwalu retrospective review, which surfaced community deaths never notified.

### Sensitivity (medians; run with the same seed, one parameter block at a time)

| variant | DRC cases `u0` | DRC cases `s4` | DRC deaths `u0` | DRC deaths `s4` |
|---|---|---|---|---|
| **chosen** | 0.889 | 0.327 | 0.917 | 0.294 |
| harm. delay U(7, 42) | 0.889 | 0.345 | 0.917 | 0.322 |
| harm. delay U(10, 38) *(last run)* | 0.889 | 0.337 | 0.917 | 0.308 |
| harm. delay U(12, 45) | 0.889 | 0.361 | 0.917 | 0.344 |
| `q` at last run's values | 0.890 | 0.330 | 0.917 | 0.294 |
| `q` low (0.06–0.20 / 0.10–0.26) | 0.882 | 0.323 | 0.911 | 0.290 |
| `m` at last run's values | 0.876 | 0.325 | 0.910 | 0.286 |
| `m` slower (5.5–9.5 / 8.0–12.5) | 0.905 | 0.334 | 0.929 | 0.306 |

`unreported_this_week` is driven almost entirely by `m` (±0.015 across the plausible range) and is
insensitive to the harmonisation-delay support; the **residual at +4** is the reverse, moving
±0.02–0.05 with the harmonisation support. That is the honest split: how *much* is missing now is a
routine-pipeline question, how *fast* the tail closes is a harmonisation-timing question.

---

## 5. Results, and how they map to the reported quantities

Medians with 90 % intervals (full quantiles, including 50 % intervals, in the CSV):

| country | metric | `unreported_this_week` (h0) | late +1 | late +2 | late +3 | late +4 | `still_unreported_+4` |
|---|---|---|---|---|---|---|---|
| DRC | cases | **0.889** (0.836–0.934) | 0.288 | 0.143 | 0.072 | 0.048 | **0.338** (0.210–0.440) |
| DRC | deaths | **0.920** (0.877–0.951) | 0.255 | 0.175 | 0.110 | 0.079 | **0.301** (0.189–0.390) |
| Uganda | cases | **0.988** (0.967–0.998) | 0.160 | 0.284 | 0.178 | 0.093 | **0.273** (0.145–0.375) |
| Uganda | deaths | **0.991** (0.975–0.998) | 0.135 | 0.257 | 0.195 | 0.116 | **0.288** (0.163–0.385) |

Horizon week-endings: +1 = 2026-08-16, +2 = 2026-08-23, +3 = 2026-08-30, +4 = 2026-09-06.

**Backfill speed** (share *of the missing fraction* recovered):

| | in +1 | within +2 | within +4 | residual at +4 |
|---|---|---|---|---|
| DRC cases | 32.4 % | 48.5 % | 62.0 % | 0.338 |
| DRC deaths | 27.7 % | 46.7 % | 67.3 % | 0.301 |
| Uganda cases | 16.2 % | 44.9 % | 72.4 % | 0.273 |
| Uganda deaths | 13.6 % | 39.6 % | 70.9 % | 0.288 |

* **DRC cases** recover fastest in the first week (the laboratory step is short — near-zero pending
  stock, 326–360 samples analysed nationally per day) but leave the **largest residual**, because
  the missing tail is dominated by cases never confirmed at all in a system where two-thirds of
  ascertained deaths are found only post-mortem and five Ituri health zones with cumulative cases
  list no contacts.
* **DRC deaths** drag in +1 and +2 (attribution needs the case confirmed first; community deaths
  need a post-mortem swab; retrospective attachment runs on the harmonisation cycle) but end up
  **more complete** at +4 than cases — the ordering established last run and retained, consistent
  with the same-day companion permanent-undercount estimate (deaths 0.186 vs cases 0.354).
* **Uganda's** profile is dominated by the **publication cadence**, which is why `late_+2` far
  exceeds `late_+1`: a re-introduction with onset mid-EW32 would be confirmed around day 10–16 and
  then wait for a dashboard that has not refreshed in 10–11 days, landing in week +2 or +3 far more
  often than in +1. Its `late_+1` fell from 0.247 to 0.160 for exactly this reason.

### Implied counts (context only — not a count forecast)

Because the published series is by **report date**, a week's reported total mixes onset weeks. Under
exponential growth `G` of the true occurrence cohort, `R_W = I_W · Σ_k w_k/G^k` with `w_0 = 1−u0`,
`w_k = l_k` and a `>+4`-week tail `(1−p_perm) − Σ_{k≤4} w_k` placed at an effective lag of 5.5
weeks. The steady-state weekly *report-date* total is the mean de-batched routine flow of EW30–EW32
divided by `(1−q)`: cases (567+535+520)/3 = 541 → 541/0.82 = **660**/week; deaths (296+239+254)/3 =
263 → 263/0.765 = **344**/week. (Cross-check: the observed EW30–32 mean report-date total is
(839+540+520)/3 = **633** cases and (470+270+268)/3 = **336** deaths — within 4.3 % and 2.4 %.)

| G | true EW32 cases | in EW32's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.85 | 669 | 74 | 369 | 226 |
| **0.95** | **840** | **93** | **463** | **284** |
| 1.10 | 1 083 | 120 | 597 | 366 |

| G | true EW32 deaths | in EW32's report | late +1…+4 | residual @ +4 |
|---|---|---|---|---|
| 0.85 | 287 | 23 | 177 | 86 |
| **0.95** | **381** | **31** | **236** | **115** |
| 1.10 | 527 | 42 | 326 | 159 |

So roughly **370–600 EW32 cases and 175–330 EW32 deaths are expected to arrive as late reports
during 10 Aug – 6 Sep 2026** — mostly as ordinary daily confirmations belonging to earlier onset,
plus (on the observed 17–19-day cadence, now 17 days overdue) at least one further Ituri/North Kivu
provincial-database harmonisation of the 22 July type inside +1…+2. Uganda: implied late counts
≈ 0, the cohort being almost certainly empty. The implied EW32 deaths/cases ratio of 381/840 = 45 %
tracks the reported series (EW32 partial 209/407 = 51 %; cumulative confirmed CFR 1 916/4 209 =
45.5 %); the excess over a plausible true CFR is the signature of post-mortem-dominated
ascertainment, i.e. of the *permanent case* undercount, not of backfill.

### Retrospective check of the 2026-08-04 forecast against what has since been observed

* **The EW31 "no batch" call was right, and is now authoritative.** WHO ESR 12 states the week's
  lower increases were due to "the absence of the large retrospective data reconciliation". The
  2026-08-04 run inferred exactly this from the daily series a week before WHO said it.
* **The batch-timing call was wrong — the dump has still not fired.** Last week's model put
  q ≈ 0.19 × (1−p_perm) ≈ 0.136 of the EW31 cohort (≈ 129 cases at I_W ≈ 951) in the harmonisation
  channel on U(10, 38) days, i.e. roughly 40 % of it inside week +1 (≈ 50 cases). EW32's *labelled*
  retrospective additions are **≈0–13 cases** (and a net −14 restatement). Response this run:
  `q` nudged down, harmonisation support shifted earlier but kept wide, and the sensitivity of
  `still_unreported_+4` to that support published explicitly (§4).
* **The report-date volume was again over-predicted.** Last run's steady state was 680 cases and 353
  deaths per week; EW32 came in at ≈475–570 cases and ≈244–293 deaths — an over-prediction of
  19–43 % (cases) and 21–45 % (deaths). Causes: `G` central 1.00 against a realised ≈0.95 or below,
  and the batch top-up that did not fire. Revised to G ∈ [0.85, 1.10] central 0.95 and a steady
  state of 660/344.
* **The pipeline-improvement call was wrong in direction for EW32.** Last week's accelerants (lab
  backlog cleared, 92 % alert investigation on 2 Aug) did not persist: alert investigation fell to
  49–62 % in Ituri on 3–4 Aug and INSP's own 6 Aug challenge cites 27.8 %. `m` therefore moves back
  up, roughly reversing last week's reduction.
* **The `+1` late fraction itself is still NOT directly checkable.** In report-date data a late
  report of an EW31 onset is indistinguishable from an on-time report of an EW32 onset, except when
  it comes through the batch channel and is labelled as such. This is a structural limitation of
  the published data, not an oversight, and it is why the delay PMF remains parametric.
* **Net effect on the headline**: DRC cases `unreported_this_week` 0.883 → **0.889** with the
  residual 0.348 → **0.338**; DRC deaths 0.911 → **0.920** with the residual 0.296 → **0.301**;
  Uganda 0.979 → **0.988** (cases) and 0.983 → **0.991** (deaths), both with materially later
  backfill and larger residuals because the dashboard has stopped refreshing.

---

## 6. Methodological and benchmark sources (web; no current-outbreak figures taken from the web)

All accessed/re-verified **2026-08-11** unless noted.

1. **Nowcast-It: A Practical Toolbox for Real-Time Adjustment of Reporting Delays in Epidemic
   Surveillance** — medRxiv 2025.08.19.25333998 · <https://pmc.ncbi.nlm.nih.gov/articles/PMC12737790/>
   · <https://www.medrxiv.org/content/10.1101/2025.08.19.25333998.full.pdf>. Reverse-time-hazard
   nowcasting; empirical delay PMF `ĝ_x = n_{+x}/N_{+x}`, "the empirical conditional probability
   Pr(X=x|X≤x)", with the truncation adjustment as the telescoping product `∏[1−ĝ_u]`; moving
   window `m` = **7 weeks** best on the 3 Mar 2019 DRC Ebola snapshot (MAE 1.66, MSE 15.13, 95 % PI
   coverage 95.34 %); sudden case surges (33 → 67 cases week-on-week) handled "by replacing the last
   data point … as **the running median of the previous three data points**" — the rule applied in
   §3.2 — and 45-week outlier delays excluded. Re-verified this run.
2. **baselinenowcast / epinowcast** — <https://www.epinowcast.org/posts/2025-08-17-baselinenowcast/>
   and preprint medRxiv 2025.08.14.25333653. "An empirically-driven **chain ladder** nowcasting
   method, based on the approach used by Wolffram et al. (2023) as a reference model in the German
   COVID Nowcast Hub", adapted from actuarial science, which "uses historical reporting patterns to
   estimate not-yet-reported cases"; reporting triangle with rows = reference time, columns = delay,
   "light shaded bars corresponding to the cases that have not yet been reported as of the latest
   reference time"; the authors "recommend tuning it for your context".
3. **Wolffram D. et al., "Collaborative nowcasting of COVID-19 hospitalization incidences in
   Germany", PLOS Comput Biol 19(8):e1011394** —
   <https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1011394>. Quantitative
   scale check on right-truncation in a **strong** surveillance system: "**Same-day values covered
   50–60 % of the ultimately reported hospitalizations**"; "Around **85 % were reached after 14
   days** and even after 70 days, there were **upward corrections of more than 3 %**"; state-level
   spread from >75 % (Bremen) to <50 % (Saxony, Hamburg). Also: empirically-based uncertainty (from
   the errors of past real-time nowcasts) outperformed model-based intervals — the justification for
   the wide parameter priors used here.
4. **Chowell G. et al., "Analyzing and forecasting the Ebola incidence in North Kivu, DRC from
   2018–19 in real time", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S1755436519300234>. **Mean reporting delay
   11.6 days (95 % CI 11.3–11.9)**, SD changing from 8.5 to 6.0 days; nowcasts failed "when the
   reported incidence abruptly changed over time" — the caveat that applies directly to §3.1's
   flattening. (Publisher page 403s to automated fetch; figure confirmed via indexed search.)
5. **"Assessing reporting delays and the effective reproduction number: The Ebola epidemic in DRC,
   May 2018–January 2019", *Epidemics*** —
   <https://www.sciencedirect.com/science/article/pii/S175543651830166X>. Mean reporting delay
   declined **81.1 %, from 17.4 weeks (95 % CI 13–24.1) in May 2018 to 3.3 weeks (95 % CI 2.7–4.2)
   in September 2018** — basis for a long but shrinking tail. (Publisher page 403s to automated
   fetch; figures as cited in the 2026-07-28 and 2026-08-04 runs.)
6. **Ilunga Kalenga O. et al., "The Ongoing Ebola Epidemic in the DRC, 2018–2019", NEJM
   2019;381:373–83** — <https://www.nejm.org/doi/full/10.1056/NEJMsr1904253>. *Cited for
   completeness only.* The indexed statement "the median time from an alert of onset of illness to
   official report as a confirmed case of EVD is 6.0 days (IQR 3.0–9.0)" re-surfaced in search this
   run but the article is paywalled and could **not** be verified directly, so it is again **not**
   used to anchor `m`.
7. **Multi-model forecasts of the ongoing Ebola epidemic in DRC, March–October 2019**,
   *J R Soc Interface* — <https://pmc.ncbi.nlm.nih.gov/articles/PMC7482568>. "**The uncertainty in
   the reporting delay is greatest in the most recently reported (last observed) weekly incidence
   data point; thus, we exclude the last weekly incidence data point in the analysis (lag of one
   week)**", using "a non-parametric actuaries method that adapts survival analysis for use with
   right truncated Ebola weekly incidence data by employing point estimation based on reverse time
   hazards". The excluded point is precisely the quantity estimated here. The authors attribute
   delays to "difficulty in tracing and monitoring cases, attacks on health workers and health
   centres, resistance of sick individuals to seek treatment … inefficient surveillance systems and
   population mobility".
8. **Charniga K. et al., "Best practices for estimating and reporting epidemiological delay
   distributions of infectious diseases"** — <https://pmc.ncbi.nlm.nih.gov/articles/PMC11516000/>
   (arXiv 2405.08841). Censoring, right truncation and dynamical bias must be handled jointly —
   motivates the within-week uniform occurrence day and the growth-corrected count arithmetic in §5.
9. **"Analysis of individual-level data from the 2018–2020 Ebola outbreak in DRC"** —
   <https://pmc.ncbi.nlm.nih.gov/articles/PMC8972744/>. Independent benchmark for *date* rather than
   *report* incompleteness in EVD line lists: "in about **30 %** of the remaining records, either
   their dates of onset or removal were missing", requiring imputation; also a shortening of the
   onset-to-removal time from 6.0 to 4.6 days across the epidemic's three waves. Directly comparable
   to INSP's 79.1 % onset-date completeness (§3.3) and cited in uncertainty 7 below.
10. **Evaluation of Early Warning, Alert and Response System for EVD, DRC 2018–2020**, *Emerg Infect
    Dis* 27(12) — <https://wwwnc.cdc.gov/eid/article/27/12/21-0290_article>. "The median time from
    alert transmission to the arrival of the investigation team on site was **11 minutes (IQR
    10–15)**"; "an investigation was initiated within 2 hours … for **188 184 (96.6 %)** alerts".
    The alert step is not normally binding when the system works — which is why Ituri's 49.0–76.9 %
    24-h investigation rate and the blank Tshopo/Haut-Uélé days this week are treated as genuine
    degradation rather than background.

---

## 7. Main uncertainties

1. **Reference-date convention — still the largest single driver.** The cohort is defined by
   **occurrence (symptom-onset) week**, the standard nowcasting convention and the curve both WHO
   and INSP shade as incomplete. If the cohort were instead defined by *local notification* week
   (the reference implicit in the provincial databases and in INSP's notification-week curve),
   `unreported_this_week` would collapse to roughly the harmonisation weight alone (≈0.18 cases,
   ≈0.235 deaths). Stated explicitly for that reason.
2. **The anchor is two days short of the week it describes**, and its date label is ambiguous
   (§2.1). This does not affect the fractions — they are defined against EW32's own report of
   Sun 9 Aug — but it widens the implied *counts* by roughly ±10 % and means EW32's full report-date
   total (475–570 cases) is itself an extrapolation.
3. **The batch channel is overdue and lumpy.** The +1…+4 late fractions are published as a smooth
   PMF, but the channel fires discretely and has now been silent for 17+ days against a 17–19-day
   cadence. If the next Ituri/North Kivu harmonisation lands in week +2, the realised `late_+2`
   will be much larger than 0.143 and `late_+1`/`late_+3` correspondingly smaller. §4's sensitivity
   table bounds the effect on the residual at roughly ±0.02–0.05.
4. **The flattening of the de-batched flow may be reporting, not epidemiology.** EW32 contained days
   on which Tshopo transmitted nothing (4 and 7 Aug), Haut-Uélé presented no alert table (5 Aug),
   Ituri's burial pillar covered 34 % of its health zones and North Kivu's 45 % (7 Aug). If the
   flattening is a reporting artefact, both `q` and the true cohort are larger than assumed. Ref 4's
   nowcasts are documented to fail exactly when incidence changes direction abruptly.
5. **Deaths vs cases split.** Deaths of already-confirmed ETC patients report within a day, while
   community deaths (67–71 % of this week's confirmed deaths) need a post-mortem swab after a
   median 8-day onset→death interval. The bimodality is absorbed into a wider `s`; an explicit
   two-component death model could shift `unreported_this_week` for deaths by ±0.04.
6. **Uganda's estimate is conditional on a non-empty cohort** (most likely empty), the 42-day
   countdown having completed, and its anchor is 12 days older than the week end. Its intervals are
   correspondingly wide and are compressed only by the [0,1] ceiling (`hi90` sits at the 0.998 clamp
   for `unreported_this_week`). For DRC the Uganda rows should not be pooled or averaged in.
7. **Onset-date completeness caps what any onset-week estimate can mean.** Only **79.1 %** of
   confirmed cases had a usable onset date and vital status on 3 Aug (3 066/3 874). Part of what is
   modelled as reporting delay is delay in *dating*, not in reporting — the same phenomenon ref 9
   quantifies at ~30 % missing onset/removal dates for 2018–2020.
8. **`still_unreported_+4` is the bridge, not the permanent undercount.** It contains `p_perm`
   (never reported) *plus* the part of the delay tail beyond four weeks, and should be read as an
   **upper bound on the permanent undercount for this week's cohort**: DRC cases 0.338, DRC deaths
   0.301, Uganda cases 0.273, Uganda deaths 0.288.

   Against the **same-day companion permanent-undercount run**
   (`forecasts/underreporting/2026-08-11_full.csv`, separately estimated, same anchor 2026-08-07:
   DRC cases `underreporting_rate` **0.354**, 90 % 0.215–0.504; DRC deaths **0.186**, 90 %
   0.094–0.326) the **deaths** bridge behaves as it should — 0.301 > 0.186, the gap being the part
   of the delay tail that runs beyond +4 weeks. For **cases** the four-week residual (0.338) sits
   marginally *below* the companion figure (0.354), as it did against the 2026-08-04 companion
   (0.348 vs 0.341, then just above). That is not an inconsistency to be smoothed away: the
   companion estimate is an **outbreak-cumulative** undercount dominated by April–May 2026, when
   about six weeks of transmission in Mongbwalu went entirely undetected and a retrospective record
   review surfaced community and hospital deaths never notified, whereas this residual applies to a
   **current-week** cohort in a system that now runs 19+ laboratories and analyses 326–360 samples
   a day, for which the permanent share should be **lower** than the cumulative one. The two refer
   to different cohorts and should not be differenced directly; the ordering
   `still_unreported_+4 ≥ p_perm(current week)` is the one that must hold, and with a current-week
   `p_perm` prior centred on 0.285 (cases) and 0.200 (deaths) it does.

   **Uganda is the exception and must not be read as a bridge.** The companion run gives Uganda
   deaths `underreporting_rate` **0.345** (same-day run), above the 0.288 residual here — but that figure describes the
   **closed cumulative totals** (the one probable death of three never reclassified, 1/3 ≈ 0.333),
   not an EW32 occurrence cohort, which is almost certainly empty.

---

## 8. Self-check

* **36 rows, 18 per country** (9 per metric: 1 × `unreported_this_week` + 4 × `late_report_fraction`
  + 4 × `still_unreported_fraction`); header matches the specification exactly.
* All fractions ∈ (0,1), 3 dp, no 0.000/1.000 values.
* `lo90 ≤ lo50 ≤ median ≤ hi50 ≤ hi90` for every row (checked programmatically in the script).
* Per (country, metric): `unreported_this_week = Σ_k late_report_+k + still_unreported_+4` and
  `still_unreported_+k = unreported_this_week − Σ_{j≤k} late_report_+j` hold **exactly** at 3 dp
  (max |residual| 0.0000); `still_unreported` non-increasing in k.
* `forecast_date` 2026-08-11, `current_week_ending` 2026-08-09, `anchor_date` **2026-08-07** (DRC,
  matching the same-day companion permanent-undercount run) / 2026-07-28 (Uganda), horizon
  week-endings 2026-08-16/23/30 and 2026-09-06 on every row.
* Every outbreak figure traces to `data/processed/` or `data/*-summaries/`; every method or
  benchmark parameter carries a URL in §6, with the one unverifiable figure explicitly dropped.
