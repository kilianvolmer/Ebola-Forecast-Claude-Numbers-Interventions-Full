#!/usr/bin/env python3
"""
Diagnostics for the combined 2026-08-25 forecast run.

Builds the repaired DRC daily cumulative series from the repository, computes
weekly organic increments, log-linear growth fits and Rt (Wallinga-Lipsitch
gamma-generation-interval corollary), and the two-component (Ituri /
extension) split used by the forecast script.

Every number printed traces to:
  data/processed/DRC_numerical_data_daily.csv
  data/processed/DRC_numerical_data_daily_metadata.json
  data/spread-summaries/spread_summary.json   (INSP sitrep narrative)
  data/npi-summaries/npi_summary.json         (laboratory throughput/positivity)
"""
import csv, math, datetime as dt
from collections import OrderedDict

ROOT = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
D = dt.date.fromisoformat

# ---------------------------------------------------------------- data repairs
# Values replacing / filling the raw CSV. Each traces to an in-repo INSP sitrep
# statement quoted in data/spread-summaries/spread_summary.json (DRC country
# record) or to data/processed/DRC_numerical_data_daily_metadata.json.
REPAIRS = {
    # date        (cases, deaths, reason)
    "2026-08-05": (4053, 1850, "INSP sitrep n.083 (reporting day 5 Aug); CSV row absent"),
    "2026-08-06": (4120, 1887, "INSP sitrep n.084; raw CSV row 5/53/3/4/2 is a PDF-grid mis-parse"),
    "2026-08-07": (4209, 1916, "INSP sitrep n.085 is for reporting day 7 Aug; raw CSV filed it as 08-08"),
    "2026-08-08": (4294, 1960, "INSP sitrep n.086 (reporting day 8 Aug)"),
    "2026-08-12": (4665, 2184, "CSV death/recovered columns transposed"),
    "2026-08-13": (4727, 2214, "CSV death/recovered columns transposed"),
    "2026-08-14": (4843, 2272, "CSV death/recovered columns transposed"),
    "2026-08-16": (5021, 2378, "CSV death cell empty; INSP n.094 and WHO SitRep 14 both give 2 378"),
    "2026-08-18": (5208, 2476, "CSV death value filed in the recovered column"),
    "2026-08-21": (5458, 2606, "CSV case/death columns transposed"),
    "2026-08-22": (5514, 2642, "INSP sitrep n.0100: 5 458+55+1 correction; provincial sum 4607+714+173+15+3+2=5514"),
}

def load_series():
    raw = OrderedDict()
    with open(f"{ROOT}/data/processed/DRC_numerical_data_daily.csv") as fh:
        for row in csv.DictReader(fh):
            d = row["date"]
            if not d:
                continue
            c = row["national_cumulative_confirmed_cases"]
            k = row["national_cumulative_confirmed_deaths"]
            raw[d] = (int(c) if c else None, int(k) if k else None)
    raw.pop("2026-08-06", None)          # mis-parse, replaced below
    for d, (c, k, _) in REPAIRS.items():
        raw[d] = (c, k)
    ser = OrderedDict(sorted(raw.items()))
    # sanity: monotone non-decreasing
    pc = pk = 0
    for d, (c, k) in ser.items():
        if c is not None:
            assert c >= pc, (d, c, pc); pc = c
        if k is not None:
            assert k >= pk, (d, k, pk); pk = k
    return ser

def daily_increments(ser, key):
    """Cumulative -> daily new, spreading multi-day gaps evenly."""
    idx = 0 if key == "cases" else 1
    pts = [(D(d), v[idx]) for d, v in ser.items() if v[idx] is not None]
    out = {}
    for (d0, v0), (d1, v1) in zip(pts, pts[1:]):
        n = (d1 - d0).days
        per = (v1 - v0) / n
        for i in range(1, n + 1):
            out[d0 + dt.timedelta(days=i)] = per
    return out

# ---------------------------------------------------- documented retrospective
# lumps removed to give "organic" notifications (all quoted in-repo)
RETRO_CASES = {D("2026-07-22"): 272, D("2026-08-02"): 5, D("2026-08-19"): 1, D("2026-08-22"): 1}
RETRO_DEATHS = {D("2026-07-22"): 174, D("2026-07-27"): 11, D("2026-07-30"): 7,
                D("2026-08-02"): 13, D("2026-08-04"): -2}

def weekly(inc, retro, week_ends, anchor):
    rows = []
    for we in week_ends:
        start = we - dt.timedelta(days=6)
        days = [start + dt.timedelta(days=i) for i in range(7)]
        days = [d for d in days if d <= anchor]
        tot = sum(inc.get(d, 0.0) for d in days)
        org = tot - sum(retro.get(d, 0) for d in days)
        rows.append((we, len(days), tot, org, org / len(days)))
    return rows

def loglin(pairs):
    """OLS of log(y) on t. pairs = [(t, y)]; returns (r, se, level_at_t=0)."""
    pts = [(t, math.log(y)) for t, y in pairs if y > 0]
    n = len(pts)
    mt = sum(t for t, _ in pts) / n
    my = sum(y for _, y in pts) / n
    sxx = sum((t - mt) ** 2 for t, _ in pts)
    sxy = sum((t - mt) * (y - my) for t, y in pts)
    r = sxy / sxx
    a = my - r * mt
    resid = [y - (a + r * t) for t, y in pts]
    s2 = sum(e * e for e in resid) / (n - 2) if n > 2 else 0.0
    se = math.sqrt(s2 / sxx) if sxx > 0 else float("nan")
    return r, se, math.exp(a)

GT_MEAN, GT_SD = 15.3, 9.3            # WHO Ebola Response Team, NEJM 2014
GT_SHAPE = (GT_MEAN / GT_SD) ** 2     # gamma shape a = 2.707

def rt_from_r(r):
    """Wallinga & Lipsitch 2007, gamma generation interval: R = (1 + r*T/a)^a."""
    base = 1.0 + r * GT_MEAN / GT_SHAPE
    return base ** GT_SHAPE if base > 0 else 0.0

def main():
    ser = load_series()
    anchor = D("2026-08-22")
    print("=== repaired tail of the DRC daily cumulative series ===")
    for d, v in list(ser.items())[-14:]:
        print(f"  {d}  cases={v[0]}  deaths={v[1]}")
    ac, ak = ser["2026-08-22"]
    print(f"\nANCHOR 2026-08-22: cases={ac} deaths={ak} crude CFR={ak/ac:.4%}")

    ic = daily_increments(ser, "cases")
    ik = daily_increments(ser, "deaths")

    week_ends = [D("2026-07-05"), D("2026-07-12"), D("2026-07-19"), D("2026-07-26"),
                 D("2026-08-02"), D("2026-08-09"), D("2026-08-16"), D("2026-08-23")]
    wc = weekly(ic, RETRO_CASES, week_ends, anchor)
    wk = weekly(ik, RETRO_DEATHS, week_ends, anchor)

    print("\n=== weekly reported / organic confirmed counts (week ends Sunday) ===")
    print(f"{'w/e':<12}{'d':>3}{'cases':>8}{'organic':>9}{'per-day':>9}"
          f"{'deaths':>8}{'organic':>9}{'per-day':>9}{'d/c':>7}")
    for (we, n, tc, oc, pc), (_, _, tk, ok, pk) in zip(wc, wk):
        print(f"{we.isoformat():<12}{n:>3}{tc:>8.0f}{oc:>9.0f}{pc:>9.1f}"
              f"{tk:>8.0f}{ok:>9.0f}{pk:>9.1f}{ok/oc:>7.3f}")

    print("\n=== log-linear fits on organic daily incidence (t = days before anchor) ===")
    print(f"{'window':>8}{'r/day':>10}{'se':>9}{'x/week':>9}{'Rt':>7}"
          f"{'  |  ':>5}{'r_deaths':>10}{'x/week':>9}{'Rt':>7}")
    for w in (10, 14, 17, 21, 28, 35, 42):
        pc, pk = [], []
        for i in range(w):
            d = anchor - dt.timedelta(days=i)
            vc = ic.get(d, 0.0) - RETRO_CASES.get(d, 0)
            vk = ik.get(d, 0.0) - RETRO_DEATHS.get(d, 0)
            if vc > 0: pc.append((-i, vc))
            if vk > 0: pk.append((-i, vk))
        rc, sec, _ = loglin(pc)
        rk, _, _ = loglin(pk)
        print(f"{w:>8}{rc:>10.4f}{sec:>9.4f}{math.exp(7*rc):>9.3f}{rt_from_r(rc):>7.2f}"
              f"{'  |  ':>5}{rk:>10.4f}{math.exp(7*rk):>9.3f}{rt_from_r(rk):>7.2f}")

    # ------------------------------------------------ provincial (two-component)
    # INSP daily provincial confirmations, spread_summary.json DRC country record
    ituri = {"2026-08-10": 53, "2026-08-11": 98, "2026-08-12": 67, "2026-08-13": 41,
             "2026-08-14": 85, "2026-08-15": 89, "2026-08-16": 63, "2026-08-17": 52,
             "2026-08-18": 82, "2026-08-19": 56, "2026-08-20": 63, "2026-08-21": 62,
             "2026-08-22": 35}
    ext = {"2026-08-10": 15, "2026-08-11": 20, "2026-08-12": 33, "2026-08-13": 21,
           "2026-08-14": 31, "2026-08-15": 12, "2026-08-16": 13, "2026-08-17": 32,
           "2026-08-18": 21, "2026-08-19": 25, "2026-08-20": 22, "2026-08-21": 21,
           "2026-08-22": 20}
    w1 = [f"2026-08-{d:02d}" for d in range(10, 17)]   # w/e 16 Aug, 7 days
    w2 = [f"2026-08-{d:02d}" for d in range(17, 23)]   # w/e 23 Aug, 6 days observed
    print("\n=== two-component split (INSP provincial daily confirmations) ===")
    for lab, dd in (("Ituri", ituri), ("extension", ext)):
        a = sum(dd[d] for d in w1) / 7
        b = sum(dd[d] for d in w2) / 6
        r1 = math.log(b / a) / 7
        print(f"  {lab:<10} w/e 08-16 {a:6.1f}/d   w/e 08-23 {b:6.1f}/d   "
              f"1-week r={r1:+.4f}/d  (x{math.exp(7*r1):.3f}/wk)")
    a_i = sum(ituri[d] for d in w2) / 6
    a_e = sum(ext[d] for d in w2) / 6
    print(f"  anchor-week split: Ituri {a_i:.1f}/d + extension {a_e:.1f}/d = {a_i+a_e:.1f}/d "
          f"(extension share {a_e/(a_i+a_e):.1%})")

    # ------------------------------------------------------- laboratory signals
    # npi_summary.json, national (DRC) laboratory record
    lab_it = {"2026-08-12": (249, 67), "2026-08-13": (284, 41), "2026-08-14": (336, 85),
              "2026-08-15": (288, 89), "2026-08-16": (248, 63), "2026-08-17": (287, 52),
              "2026-08-18": (307, 82), "2026-08-19": (265, 56), "2026-08-20": (344, 63),
              "2026-08-21": (389, 62), "2026-08-22": (173, 35)}
    lab_nk = {"2026-08-15": (133, 8), "2026-08-16": (144, 11), "2026-08-17": (192, 26),
              "2026-08-18": (101, 12), "2026-08-19": (127, 18), "2026-08-20": (117, 17),
              "2026-08-21": (114, 18), "2026-08-22": (140, 16)}
    print("\n=== laboratory throughput vs new-case positivity ===")
    for lab, dd, pa, pb in (("Ituri", lab_it, [f"2026-08-{d:02d}" for d in range(12, 17)],
                             [f"2026-08-{d:02d}" for d in range(17, 23)]),
                            ("North Kivu", lab_nk, ["2026-08-15", "2026-08-16"],
                             [f"2026-08-{d:02d}" for d in range(17, 23)])):
        for nm, per in (("earlier", pa), ("anchor wk", pb)):
            s = sum(dd[d][0] for d in per); p = sum(dd[d][1] for d in per)
            print(f"  {lab:<11}{nm:<10} {s/len(per):6.1f} samples/d   "
                  f"{p/len(per):5.1f} new confirmations/d   positivity {p/s:6.2%}")

if __name__ == "__main__":
    main()
