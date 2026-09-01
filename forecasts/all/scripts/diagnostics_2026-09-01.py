#!/usr/bin/env python3
"""
Diagnostics for the combined 2026-09-01 Bundibugyo forecast run.

Every number below is traced to a file inside this repository:
  * data/processed/DRC_numerical_data_daily.csv            (INSP-derived daily cumulatives)
  * data/processed/DRC_numerical_data_daily_metadata.json  (provenance + fallback scrape log)
  * data/spread-summaries/spread_summary.json              (INSP sitreps n0 083-108 verbatim,
                                                            national and provincial)
  * data/npi-summaries/npi_summary.json                    (daily provincial laboratory tables)
  * data/context-summaries/context_summary.json            (surveillance-quality narrative)
  * data/processed/uganda/*.csv, *.json                    (Uganda dashboard snapshot)

No figure is taken from the web.  Web sources are used for METHOD only and are listed
in forecasts/all/reasoning/2026-09-01_all-forecast-full.md.
"""
import csv, json, math, os, datetime as dt
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = lambda *p: os.path.join(ROOT, *p)

# --------------------------------------------------------------------------------------
# 1.  DRC national cumulative confirmed cases / deaths, daily, after documented repairs
# --------------------------------------------------------------------------------------
# The raw combined CSV is built by a scraper whose column assignment fails intermittently.
# Repairs below are each arithmetically forced and each replacement value is quoted from
# an INSP situation report reproduced verbatim in data/spread-summaries/spread_summary.json.
REPAIRS = {
    # date : (cases, deaths, why)
    "2026-08-05": (4053, 1850, "CSV row absent; INSP sitrep n0083 (reporting day 5 Aug): 4,053 / 1,850"),
    "2026-08-06": (4120, 1887, "CSV row '5,53,3,4,,2' is a PDF-grid mis-parse; INSP sitrep n0084: 4,120 / 1,887"),
    "2026-08-07": (4209, 1916, "CSV row filed at 08-08 is INSP sitrep n0085 for reporting day 7 Aug: 4,209 / 1,916"),
    "2026-08-08": (4294, 1960, "INSP sitrep n0086 (reporting day 8 Aug): 4,294 / 1,960"),
    "2026-08-12": (4665, 2184, "CSV death/recovered columns transposed; sitrep n0090: 4,665 / 2,184"),
    "2026-08-13": (4727, 2214, "same transposition; sitrep n0091: 4,727 / 2,214"),
    "2026-08-14": (4843, 2272, "same transposition; sitrep n0092: 4,843 / 2,272"),
    "2026-08-16": (5021, 2378, "CSV death cell empty; INSP n0094 and WHO ext. sitrep 14 agree: 5,021 / 2,378"),
    "2026-08-18": (5208, 2476, "death value filed in the recovered column; sitrep n0096: 5,208 / 2,476"),
    "2026-08-21": (5458, 2606, "case/death columns transposed (raw '2606,,5458'); sitrep n0099"),
    "2026-08-22": (5514, 2642, "raw row carries the death total in the case column; sitrep n00100"),
    "2026-08-23": (5584, 2680, "CSV carries deaths in the case column, case value absent; sitrep n0101"),
    "2026-08-25": (5713, 2744, "CSV/mirror deaths 2755 breaks the daily-delta chain; sitrep n0103 gives 2,744 "
                               "(2,715 + 29 of the day) and 2,744 + 42 = 2,786 on 26 Aug"),
    "2026-08-27": (5863, 2824, "case value absent from CSV; sitrep n0105: 5,863 / 2,824"),
    "2026-08-29": (6041, 2911, "case value absent, deaths in the case column; sitrep n0107: 6,041 / 2,911"),
    "2026-08-30": (6100, 2950, "fallback scrape mis-columned ('39' is the day's 39 confirmed deaths, "
                               "'6100' the cumulative cases); sitrep n0108: 6,100 / 2,950, CFR 48.4%"),
}


def load_series():
    rows = OrderedDict()
    with open(D("data", "processed", "DRC_numerical_data_daily.csv")) as fh:
        for r in csv.DictReader(fh):
            d = r["date"]
            try:
                c = int(r["national_cumulative_confirmed_cases"])
            except (TypeError, ValueError):
                c = None
            try:
                k = int(r["national_cumulative_confirmed_deaths"])
            except (TypeError, ValueError):
                k = None
            rows[d] = [c, k]
    for d, (c, k, _why) in REPAIRS.items():
        rows[d] = [c, k]
    rows.pop("2026-08-31", None)
    out = OrderedDict()
    for d in sorted(rows):
        c, k = rows[d]
        if c is None or k is None:
            continue
        out[d] = (c, k)
    # monotonicity check
    pc = pk = 0
    for d, (c, k) in out.items():
        assert c >= pc, (d, c, pc)
        assert k >= pk, (d, k, pk)
        pc, pk = c, k
    return out


SERIES = load_series()
ANCHOR_DATE = "2026-08-30"
ANCHOR_CASES, ANCHOR_DEATHS = SERIES[ANCHOR_DATE]

# --------------------------------------------------------------------------------------
# 2.  Daily new confirmations by province, 17-30 August, verbatim from INSP sitreps
#     n0095-n0108 as reproduced in data/spread-summaries/spread_summary.json
#     (national record + Ituri / North Kivu / Haut-Uele / Tshopo / Bas-Uele records)
# --------------------------------------------------------------------------------------
PROV = {  # date : (Ituri, North Kivu, Haut-Uele, Tshopo, Bas-Uele)   national new confirmations
    "2026-08-17": (52, 26, 6, 0, 0),
    "2026-08-18": (82, 12, 8, 0, 1),
    "2026-08-19": (56, 18, 7, 0, 0),
    "2026-08-20": (63, 17, 5, 0, 0),
    "2026-08-21": (62, 18, 3, 0, 0),
    "2026-08-22": (35, 16, 4, 0, 0),
    "2026-08-23": (48, 14, 8, 0, 0),
    "2026-08-24": (61, 7, 3, 0, 1),
    "2026-08-25": (34, 18, 5, 0, 0),
    "2026-08-26": (52, 22, 5, 2, 0),
    "2026-08-27": (43, 13, 11, 2, 0),
    "2026-08-28": (66, 12, 4, 0, 0),
    "2026-08-29": (61, 28, 7, 0, 0),
    "2026-08-30": (44, 8, 6, 0, 1),
}
# confirmed deaths of the day (community swab-confirmed, intra-CTE), INSP sitreps n0095-n0108
DEATHS_DAY = {
    "2026-08-17": (29, 13), "2026-08-18": (35, 21), "2026-08-19": (23, 17), "2026-08-20": (18, 23),
    "2026-08-21": (27, 22), "2026-08-22": (23, 13), "2026-08-23": (16, 22), "2026-08-24": (18, 17),
    "2026-08-25": (11, 18), "2026-08-26": (35, 7),  "2026-08-27": (23, 15), "2026-08-28": (24, 14),
    "2026-08-29": (41, 8),  "2026-08-30": (19, 20),
}
# Ituri / North Kivu / Haut-Uele laboratory throughput and NEW positives, INSP daily lab tables
# in data/npi-summaries/npi_summary.json (record 5) and context_summary.json (record 29).
LAB = {  # date : {province: (samples, new positives)}
    "2026-08-17": {"Ituri": (287, 52), "NK": (192, 26)},
    "2026-08-18": {"Ituri": (307, 82), "NK": (101, 12), "HU": (15, 8)},
    "2026-08-19": {"Ituri": (265, 56), "NK": (127, 18), "HU": (30, 7)},
    "2026-08-20": {"Ituri": (344, 63), "NK": (117, 17), "HU": (16, 5)},
    "2026-08-21": {"Ituri": (389, 62), "NK": (114, 18), "HU": (12, 3)},
    "2026-08-22": {"Ituri": (173, 35), "NK": (140, 16), "HU": (11, 4)},
    "2026-08-25": {"Ituri": (231, 34), "NK": (178, 18), "HU": (18, 5)},
    "2026-08-26": {"Ituri": (152, 52), "NK": (185, 22), "HU": (21, 5)},
    "2026-08-27": {"Ituri": (292, 43), "NK": (185, 13), "HU": (11, 11)},
    "2026-08-28": {"Ituri": (358, 66), "NK": (185, 12), "HU": (23, 4)},
    "2026-08-29": {"Ituri": (342, 61), "NK": (157, 28), "HU": (31, 7)},
    "2026-08-30": {"Ituri": (311, 44), "NK": (199, 8),  "HU": (17, 6)},
}
# Documented retrospective / harmonisation adjustments folded into the cumulative series.
# (date, cases removed, deaths removed, source)
RETRO = [
    ("2026-07-22", 272, 174, "WHO ext. sitrep 11 retrospective data reconciliation"),
    ("2026-07-27", 0, 11, "INSP death harmonisation"),
    ("2026-07-30", 0, 7, "INSP death harmonisation"),
    ("2026-08-02", 5, 13, "INSP harmonisation"),
    ("2026-08-04", 0, -2, "North Kivu over-count absorbed"),
    ("2026-08-15", 1, 0, "Makiso-Kisangani case omitted from sitrep n0092 added back"),
    ("2026-08-19", 1, 0, "Tshopo harmonisation, 14 -> 15 cumulative (one retrospective case)"),
    ("2026-08-22", 1, 0, "one Haut-Uele case added by data correction, not among the day's 55"),
]

# --------------------------------------------------------------------------------------
# 3.  Weekly aggregation (reporting week ends Sunday)
# --------------------------------------------------------------------------------------
def dd(s):
    return dt.date.fromisoformat(s)


def week_end(d):
    """Sunday on or after d."""
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


def weekly_table():
    ds = sorted(SERIES)
    retro_c = {d: c for d, c, k, _ in RETRO}
    retro_k = {d: k for d, c, k, _ in RETRO}
    buckets = OrderedDict()
    for i in range(1, len(ds)):
        d0, d1 = dd(ds[i - 1]), dd(ds[i])
        dc = SERIES[ds[i]][0] - SERIES[ds[i - 1]][0]
        dk = SERIES[ds[i]][1] - SERIES[ds[i - 1]][1]
        n = (d1 - d0).days
        for j in range(n):  # spread multi-day gaps evenly
            day = d0 + dt.timedelta(days=j + 1)
            we = week_end(day)
            b = buckets.setdefault(we, [0.0, 0.0, 0.0, 0.0, 0])
            b[0] += dc / n
            b[1] += dk / n
            b[2] += dc / n - retro_c.get(day.isoformat(), 0) / n * n if False else 0.0
            b[4] += 1
    # organic = reported minus documented retrospective lumps, assigned to their own day
    for we, b in buckets.items():
        b[2] = b[0]
        b[3] = b[1]
    for d, c, k, _ in RETRO:
        we = week_end(dd(d))
        if we in buckets:
            buckets[we][2] -= c
            buckets[we][3] -= k
    return buckets


WK = weekly_table()


def fmt(x, n=1):
    return f"{x:,.{n}f}"


print("=" * 96)
print("DRC weekly reported confirmed cases / deaths (week ending Sunday), anchor", ANCHOR_DATE)
print("=" * 96)
print(f"{'w/e':<12}{'days':>5}{'rep cases':>11}{'org cases':>11}{'org/day':>9}"
      f"{'rep dth':>9}{'org dth':>9}{'org/day':>9}{'d/c':>7}")
for we in sorted(WK):
    if we < dt.date(2026, 6, 28):
        continue
    b = WK[we]
    if b[4] < 7 and we != sorted(WK)[-1]:
        pass
    dc, dk = b[2], b[3]
    print(f"{we.isoformat():<12}{b[4]:>5}{b[0]:>11.0f}{dc:>11.0f}{dc/b[4]:>9.1f}"
          f"{b[1]:>9.0f}{dk:>9.0f}{dk/b[4]:>9.1f}{(dk/dc if dc else 0):>7.3f}")

# --------------------------------------------------------------------------------------
# 4.  Log-linear growth fits on organic daily incidence, and Rt
# --------------------------------------------------------------------------------------
GEN_MEAN, GEN_SD = 15.3, 9.3           # WHO Ebola Response Team, NEJM 2014;371:1481
GEN_SHAPE = (GEN_MEAN / GEN_SD) ** 2   # a = (T/sd)^2


def rt_from_r(r, T=GEN_MEAN, a=GEN_SHAPE):
    """R = 1/M(-r); for gamma(a, b) with mean T = a/b this is (1 + rT/a)^a
       (Wallinga & Lipsitch, Proc R Soc B 2007, R = 1/M(-r))."""
    base = 1.0 + r * T / a
    return base ** a if base > 0 else float("nan")


def daily_organic():
    """Daily organic new confirmations / deaths, gaps spread evenly, retro lumps removed."""
    ds = sorted(SERIES)
    retro_c = {d: c for d, c, k, _ in RETRO}
    retro_k = {d: k for d, c, k, _ in RETRO}
    out = OrderedDict()
    for i in range(1, len(ds)):
        d0, d1 = dd(ds[i - 1]), dd(ds[i])
        n = (d1 - d0).days
        dc = SERIES[ds[i]][0] - SERIES[ds[i - 1]][0]
        dk = SERIES[ds[i]][1] - SERIES[ds[i - 1]][1]
        for j in range(n):
            day = d0 + dt.timedelta(days=j + 1)
            out[day] = [dc / n, dk / n]
    for d, c, k, _ in RETRO:
        day = dd(d)
        if day in out:
            out[day][0] -= c
            out[day][1] -= k
    return out


DAILY = daily_organic()


def loglin(days, idx):
    xs, ys = [], []
    end = dd(ANCHOR_DATE)
    for k in range(days):
        day = end - dt.timedelta(days=k)
        v = DAILY.get(day, [0, 0])[idx]
        if v > 0:
            xs.append(-k)
            ys.append(math.log(v))
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a0 = my - b * mx
    resid = [y - (a0 + b * x) for x, y in zip(xs, ys)]
    s2 = sum(e * e for e in resid) / (n - 2)
    se = math.sqrt(s2 / sxx)
    return b, se, n


print()
print("=" * 96)
print("Log-linear fits on organic daily incidence ending", ANCHOR_DATE,
      f"  [gamma GI mean {GEN_MEAN} d, sd {GEN_SD} d, shape {GEN_SHAPE:.4f}]")
print("=" * 96)
print(f"{'window':>8}{'r_cases':>10}{'s.e.':>8}{'x/week':>9}{'Rt':>7}"
      f"{'r_deaths':>11}{'s.e.':>8}{'x/week':>9}{'Rt':>7}")
for w in (10, 14, 17, 21, 28, 35, 42):
    rc, sc, _ = loglin(w, 0)
    rk, sk, _ = loglin(w, 1)
    print(f"{w:>8}{rc:>10.4f}{sc:>8.4f}{math.exp(7*rc):>9.3f}{rt_from_r(rc):>7.2f}"
          f"{rk:>11.4f}{sk:>8.4f}{math.exp(7*rk):>9.3f}{rt_from_r(rk):>7.2f}")

# --------------------------------------------------------------------------------------
# 5.  Composition: Ituri vs the extension provinces
# --------------------------------------------------------------------------------------
def prov_week(a, b):
    days = [d for d in PROV if a <= d <= b]
    it = sum(PROV[d][0] for d in days)
    ex = sum(sum(PROV[d][1:]) for d in days)
    return it, ex, len(days)


print()
print("=" * 96)
print("Composition (INSP daily provincial confirmations)")
print("=" * 96)
for lo, hi, lab in (("2026-08-17", "2026-08-23", "w/e 08-23"), ("2026-08-24", "2026-08-30", "w/e 08-30")):
    it, ex, n = prov_week(lo, hi)
    print(f"{lab}: Ituri {it:>4} ({it/n:5.1f}/d)   extension {ex:>4} ({ex/n:5.1f}/d)   "
          f"national {it+ex:>4} ({(it+ex)/n:5.1f}/d)   extension share {ex/(it+ex):.3f}")
it0, ex0, _ = prov_week("2026-08-17", "2026-08-23")
it1, ex1, _ = prov_week("2026-08-24", "2026-08-30")
print(f"   Ituri     week-on-week x{it1/it0:.3f}  -> r = {math.log(it1/it0)/7:+.4f}/day, Rt {rt_from_r(math.log(it1/it0)/7):.2f}")
print(f"   extension week-on-week x{ex1/ex0:.3f}  -> r = {math.log(ex1/ex0)/7:+.4f}/day, Rt {rt_from_r(math.log(ex1/ex0)/7):.2f}")
print(f"   national  week-on-week x{(it1+ex1)/(it0+ex0):.3f} -> r = {math.log((it1+ex1)/(it0+ex0))/7:+.4f}/day, "
      f"Rt {rt_from_r(math.log((it1+ex1)/(it0+ex0))/7):.2f}")

# 3-week Ituri / extension trends
it_w = []
ex_w = []
for lo, hi in (("2026-08-10", "2026-08-16"), ("2026-08-17", "2026-08-23"), ("2026-08-24", "2026-08-30")):
    days = [d for d in PROV if lo <= d <= hi]
    if len(days) == 7:
        it_w.append(sum(PROV[d][0] for d in days))
        ex_w.append(sum(sum(PROV[d][1:]) for d in days))
print("   (only two complete provincial weeks are reconstructible from the sitrep narrative)")

# --------------------------------------------------------------------------------------
# 6.  Laboratory read - is the fall real or a testing artifact?
# --------------------------------------------------------------------------------------
def lab_window(prov, lo, hi):
    s = p = 0
    n = 0
    for d, v in LAB.items():
        if lo <= d <= hi and prov in v:
            s += v[prov][0]
            p += v[prov][1]
            n += 1
    return s, p, n


print()
print("=" * 96)
print("Laboratory throughput and NEW-case positivity (INSP daily provincial laboratory tables)")
print("=" * 96)
for prov in ("Ituri", "NK", "HU"):
    s0, p0, n0 = lab_window(prov, "2026-08-17", "2026-08-23")
    s1, p1, n1 = lab_window(prov, "2026-08-24", "2026-08-30")
    if n0 and n1:
        print(f"{prov:<6} 17-23 Aug: {s0/n0:7.1f} samples/d, {p0/n0:6.2f} pos/d, positivity {100*p0/s0:6.2f}%  "
              f"({n0} d reported)")
        print(f"{'':<6} 24-30 Aug: {s1/n1:7.1f} samples/d, {p1/n1:6.2f} pos/d, positivity {100*p1/s1:6.2f}%  "
              f"({n1} d reported)   -> throughput x{(s1/n1)/(s0/n0):.3f}, positivity x{(p1/s1)/(p0/s0):.3f}")

# --------------------------------------------------------------------------------------
# 7.  Death/case ratios and community-death share
# --------------------------------------------------------------------------------------
print()
print("=" * 96)
print("Marginal death/case ratio and community-death share of confirmed deaths")
print("=" * 96)
for lo, hi, lab in (("2026-08-17", "2026-08-23", "w/e 08-23"), ("2026-08-24", "2026-08-30", "w/e 08-30")):
    days = [d for d in DEATHS_DAY if lo <= d <= hi]
    com = sum(DEATHS_DAY[d][0] for d in days)
    tot = sum(sum(DEATHS_DAY[d]) for d in days)
    cases = sum(sum(PROV[d]) for d in days)
    print(f"{lab}: confirmed deaths {tot:>4} (community {com:>4} = {100*com/tot:5.1f}%), "
          f"new cases {cases:>4}, marginal d/c {tot/cases:.3f}")

print()
print(f"ANCHOR  {ANCHOR_DATE}:  {ANCHOR_CASES:,} confirmed cases / {ANCHOR_DEATHS:,} confirmed deaths, "
      f"crude CFR {100*ANCHOR_DEATHS/ANCHOR_CASES:.2f}%")
print("Provincial cross-check at the anchor (INSP sitrep n0108, provincial records):")
prov_cum = {"Ituri": (5016, 2274), "North Kivu": (836, 566), "Haut-Uele": (222, 97),
            "Tshopo": (19, 8), "South Kivu": (3, 1), "Bas-Uele": (4, 3)}
print("   cases  sum =", sum(v[0] for v in prov_cum.values()),
      " deaths sum =", sum(v[1] for v in prov_cum.values()),
      " (one nationally-held unallocated death)")

# --------------------------------------------------------------------------------------
# 8.  Horizons
# --------------------------------------------------------------------------------------
FORECAST_DATE = "2026-09-01"
h = []
w = week_end(dd(FORECAST_DATE))
while len(h) < 4:
    h.append(w)
    w = w + dt.timedelta(days=7)
print()
print("Horizons (Sunday week-endings on/after forecast_date", FORECAST_DATE + "):")
for i, d in enumerate(h, 1):
    print(f"   +{i}  {d.isoformat()}  days_from_anchor = {(d - dd(ANCHOR_DATE)).days}"
          f"  ({d.strftime('%A')})")
print("current_week_ending =", week_end(dd(ANCHOR_DATE)).isoformat(),
      "(the anchor IS a Sunday week-ending: all 7 calendar days of the cohort week are in hand)")

# --------------------------------------------------------------------------------------
# 9.  Uganda
# --------------------------------------------------------------------------------------
with open(D("data", "processed", "uganda", "numerical_data_uganda_numerical_values.csv")) as fh:
    ug = list(csv.DictReader(fh))[-1]
print()
print("Uganda dashboard snapshot as of", ug["date"], ":",
      ug["cumulative_confirmed_cases"], "confirmed cases,", ug["cumulative_deaths"], "deaths,",
      ug["recoveries"], "recoveries,", ug["active_contacts_under_follow_up"], "contacts under follow-up,",
      ug["total_persons_tested"], "persons tested")
with open(D("data", "processed", "uganda", "numerical_data_uganda_cases.csv")) as fh:
    urows = [r for r in csv.DictReader(fh)]
last_pos = [r["date"] for r in urows if int(r["new_confirmed_cases"]) > 0][-1]
print("Uganda last day with a new confirmed case:", last_pos,
      "| silent days to anchor:", (dd(ANCHOR_DATE) - dd(last_pos)).days,
      f"= {(dd(ANCHOR_DATE) - dd(last_pos)).days/7:.1f} weeks")

# Uganda re-importation hazard, Laplace on the silent period scaled by present source intensity
silent_days = (dd(ANCHOR_DATE) - dd(last_pos)).days
lap = 0.5 / (silent_days / 7 + 1)
mean_since = (ANCHOR_CASES - 1048) / silent_days      # DRC cumulative 1,048 on 2026-06-21
now_rate = sum(sum(PROV[d]) for d in PROV if d >= "2026-08-24") / 7
print(f"Uganda hazard: Laplace {lap:.4f}/wk on {silent_days} silent days; "
      f"DRC now {now_rate:.1f}/d vs mean over the silent period {mean_since:.1f}/d "
      f"-> scaled {lap*now_rate/mean_since:.4f}/wk")
