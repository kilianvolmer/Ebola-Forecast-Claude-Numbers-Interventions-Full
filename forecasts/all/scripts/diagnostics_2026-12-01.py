#!/usr/bin/env python3.13
"""
Diagnostics for the combined DRC BDBV forecast run of 2026-12-01.
READ-ONLY: prints evidence extracted from in-repo files. Writes nothing.

Every current-outbreak number quoted in
  forecasts/all/reasoning/2026-12-01_all-forecast-full.md
is printed by this script.

Run:  /usr/local/bin/python3.13 -I forecasts/all/scripts/diagnostics_2026-12-01.py
"""
import csv, json, math, os, re, datetime as dt
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SERIES = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
CUTOFF = dt.date(2026, 12, 1)          # information cutoff = forecast_date
ANCHOR = dt.date(2026, 11, 29)         # given in the run frame; re-derived below

D = lambda s: dt.date.fromisoformat(s)


# ---------------------------------------------------------------- 1. series
def load_series():
    rows = []
    with open(SERIES, newline="") as fh:
        for r in csv.DictReader(fh):
            d = D(r["date"])
            if d > CUTOFF:
                continue
            c = r["national_cumulative_confirmed_cases"].strip()
            k = r["national_cumulative_confirmed_deaths"].strip()
            rows.append(dict(
                date=d,
                C=int(c) if c else None,
                Dd=int(k) if k else None,
                rec=int(r["national_cumulative_recovered_cases"]) if r["national_cumulative_recovered_cases"].strip() else None,
                iso=int(r["national_suspected_cases_in_isolation"]) if r["national_suspected_cases_in_isolation"].strip() else None,
            ))
    rows.sort(key=lambda x: x["date"])
    return rows


def main():
    rows = load_series()
    have = [r for r in rows if r["C"] is not None or r["Dd"] is not None]
    anchor_row = have[-1]
    print("=" * 78)
    print("1. ANCHOR  (latest date <= cutoff with either metric reported)")
    print("=" * 78)
    print(f"  cutoff           {CUTOFF}")
    print(f"  anchor_date      {anchor_row['date']}   ({anchor_row['date'].strftime('%A')})")
    print(f"  anchor cases     {anchor_row['C']}")
    print(f"  anchor deaths    {anchor_row['Dd']}")
    print(f"  recovered        {anchor_row['rec']}")
    print(f"  suspects in iso  {anchor_row['iso']}")
    assert anchor_row["date"] == ANCHOR, anchor_row["date"]
    AC, AD = anchor_row["C"], anchor_row["Dd"]
    print(f"  outcome-unknown confirmed cases = {AC} - {AD} - {anchor_row['rec']} = "
          f"{AC - AD - anchor_row['rec']}")
    print(f"  published cumulative CFR = {AD}/{AC} = {AD/AC:.4f}")

    # daily increments on reporting days
    inc = []
    prev = None
    for r in rows:
        if r["C"] is None:
            continue
        if prev is not None:
            nd = (r["date"] - prev["date"]).days
            inc.append(dict(date=r["date"], days=nd,
                            dC=r["C"] - prev["C"], dD=r["Dd"] - prev["Dd"]))
        prev = r

    print()
    print("=" * 78)
    print("2. DAILY REPORTED INCREMENTS, last 25 reporting days")
    print("=" * 78)
    print("  date        dow  gap  dCases  dDeaths   d/c")
    for e in inc[-25:]:
        print(f"  {e['date']}  {e['date'].strftime('%a')}   {e['days']}   "
              f"{e['dC']:5d}   {e['dD']:5d}   {e['dD']/max(e['dC'],1):.3f}")
    gaps = [e for e in inc if e["days"] > 1]
    print(f"  reporting-day gaps in the last 60 days: "
          f"{[(str(e['date']), e['days']) for e in gaps if (ANCHOR - e['date']).days <= 60]}")

    # daily map (spread multi-day increments evenly for weekly sums)
    daily = {}
    for e in inc:
        for j in range(e["days"]):
            d = e["date"] - dt.timedelta(days=e["days"] - 1 - j)
            daily[d] = (e["dC"] / e["days"], e["dD"] / e["days"])

    def block(end, n):
        c = sum(daily.get(end - dt.timedelta(days=i), (0, 0))[0] for i in range(n))
        k = sum(daily.get(end - dt.timedelta(days=i), (0, 0))[1] for i in range(n))
        return c, k

    print()
    print("=" * 78)
    print("3. WEEKLY TOTALS, weeks ending Sunday (= the anchor's weekday)")
    print("=" * 78)
    print("  week ending   cases   /day   deaths   /day   d/c")
    weeks = []
    for i in range(11, -1, -1):
        end = ANCHOR - dt.timedelta(days=7 * i)
        c, k = block(end, 7)
        weeks.append((end, c, k))
        print(f"  {end}   {c:6.1f}  {c/7:5.1f}   {k:6.1f}  {k/7:5.1f}   {k/max(c,1):.3f}")

    print()
    print("  trailing windows of daily flow, ending at the anchor:")
    for n in (2, 3, 5, 7, 10, 14, 21, 28):
        c, k = block(ANCHOR, n)
        print(f"    last {n:2d} days  cases {c:7.1f} ({c/n:5.2f}/day = {c/n*7:6.1f}/wk)   "
              f"deaths {k:6.1f} ({k/n:5.2f}/day = {k/n*7:6.1f}/wk)")

    print()
    print("=" * 78)
    print("4. GROWTH READS  (r per week, natural log)")
    print("=" * 78)
    reads_C, reads_D = [], []

    def ratio_read(tag, n, mult=1):
        a_c, a_d = block(ANCHOR, n)
        b_c, b_d = block(ANCHOR - dt.timedelta(days=n), n)
        rc = math.log(a_c / b_c) / (n / 7)
        rd = math.log(a_d / b_d) / (n / 7)
        print(f"  {tag:14s} cases {b_c:7.1f} -> {a_c:7.1f}  r = {rc:+.5f}    "
              f"deaths {b_d:6.1f} -> {a_d:6.1f}  r = {rd:+.5f}")
        return rc, rd

    for tag, n in (("7-on-7", 7), ("14-on-14", 14), ("28-on-28", 28)):
        rc, rd = ratio_read(tag, n)
        reads_C.append(rc); reads_D.append(rd)

    # log-linear fits on weekly totals
    def fit_weeks(nw):
        ys_c, ys_d = [], []
        for i in range(nw - 1, -1, -1):
            c, k = block(ANCHOR - dt.timedelta(days=7 * i), 7)
            ys_c.append(math.log(max(c, 1))); ys_d.append(math.log(max(k, 1)))
        xs = list(range(nw))
        mx = sum(xs) / nw
        def slope(ys):
            my = sum(ys) / nw
            return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        def endpoint(ys, s):
            my = sum(ys) / nw
            return math.exp(my + s * (nw - 1 - mx))
        sc, sd = slope(ys_c), slope(ys_d)
        return sc, sd, endpoint(ys_c, sc), endpoint(ys_d, sd), math.exp(sum(ys_c) / nw), math.exp(sum(ys_d) / nw)

    print()
    fits = {}
    for nw in (4, 5, 6, 8):
        sc, sd, ec, ed, gc, gd = fit_weeks(nw)
        fits[nw] = (sc, sd, ec, ed, gc, gd)
        print(f"  weekly log-linear fit {nw}wk  cases slope {sc:+.5f} endpoint {ec:7.1f} geomean {gc:7.1f}   "
              f"deaths slope {sd:+.5f} endpoint {ed:6.1f} geomean {gd:6.1f}")
        reads_C.append(sc); reads_D.append(sd)

    # log-linear fits on the published reporting-day increments (per-day rates)
    print()
    for nd in (14, 17, 21, 28):
        pts = [e for e in inc if 0 <= (ANCHOR - e["date"]).days < nd]
        xs = [-(ANCHOR - e["date"]).days for e in pts]
        yc = [math.log(max(e["dC"] / e["days"], 0.5)) for e in pts]
        yd = [math.log(max(e["dD"] / e["days"], 0.5)) for e in pts]
        n = len(xs); mx = sum(xs) / n
        den = sum((x - mx) ** 2 for x in xs)
        sc = sum((x - mx) * (y - sum(yc) / n) for x, y in zip(xs, yc)) / den * 7
        sd = sum((x - mx) * (y - sum(yd) / n) for x, y in zip(xs, yd)) / den * 7
        print(f"  daily log-linear fit last {nd:2d} increments (n={n})  cases {sc:+.5f}/wk   deaths {sd:+.5f}/wk")
        reads_C.append(sc); reads_D.append(sd)

    print()
    print(f"  cases  MODEL read set ({len(reads_C)} reads): " + ", ".join(f"{x:+.5f}" for x in reads_C))
    print(f"  cases  simple mean  = {sum(reads_C)/len(reads_C):+.5f}/wk")
    print(f"  deaths MODEL read set ({len(reads_D)} reads): " + ", ".join(f"{x:+.5f}" for x in reads_D))
    print(f"  deaths simple mean  = {sum(reads_D)/len(reads_D):+.5f}/wk")

    # dispersion
    lr_c, lr_d = [], []
    for i in range(1, 12):
        a_c, a_d = block(ANCHOR - dt.timedelta(days=7 * (i - 1)), 7)
        b_c, b_d = block(ANCHOR - dt.timedelta(days=7 * i), 7)
        lr_c.append(math.log(a_c / b_c)); lr_d.append(math.log(a_d / b_d))
    def sd(v):
        m = sum(v) / len(v)
        return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))
    print()
    print(f"  week-on-week log-ratio sd over the last 11 weeks: cases {sd(lr_c):.4f}  deaths {sd(lr_d):.4f}")

    # residual sd about the 8-week fit
    for nw in (8,):
        sc, sd_, ec, ed, gc, gd = fits[nw]
        res_c, res_d = [], []
        xs = list(range(nw)); mx = sum(xs) / nw
        ys_c, ys_d = [], []
        for i in range(nw - 1, -1, -1):
            c, k = block(ANCHOR - dt.timedelta(days=7 * i), 7)
            ys_c.append(math.log(c)); ys_d.append(math.log(k))
        myc, myd = sum(ys_c) / nw, sum(ys_d) / nw
        for x, y in zip(xs, ys_c):
            res_c.append(y - (myc + sc * (x - mx)))
        for x, y in zip(xs, ys_d):
            res_d.append(y - (myd + sd_ * (x - mx)))
        print(f"  residual sd about the 8-week log-linear fit: cases {sd(res_c):.4f}  deaths {sd(res_d):.4f}")

    # day-of-week
    print()
    print("  day-of-week ratios (increment/day vs trailing 7-day mean), since 2026-09-01:")
    dow = defaultdict(list)
    for e in inc:
        if e["days"] != 1 or e["date"] < dt.date(2026, 9, 1):
            continue
        base, _ = block(e["date"], 7)
        if base > 0:
            dow[e["date"].strftime("%a")].append(e["dC"] / (base / 7))
    for k in ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"):
        v = dow.get(k, [])
        if v:
            print(f"    {k}  n={len(v):2d}  mean ratio {sum(v)/len(v):.3f}")

    # ------------------------------------------------------------ 5. level blend
    print()
    print("=" * 78)
    print("5. LEVEL BLEND INPUTS")
    print("=" * 78)
    w7c, w7d = block(ANCHOR, 7)
    w14c, w14d = block(ANCHOR, 14)
    print(f"  last-week        cases {w7c:7.2f}/wk   deaths {w7d:6.2f}/wk")
    print(f"  last-2-week mean cases {w14c/2:7.2f}/wk   deaths {w14d/2:6.2f}/wk")
    for nw in (4, 5):
        sc, sd_, ec, ed, gc, gd = fits[nw]
        print(f"  fit{nw} endpoint     cases {ec:7.2f}/wk   deaths {ed:6.2f}/wk")
    sc, sd_, ec, ed, gc, gd = fits[4]
    print(f"  4wk mean         cases {gc:7.2f}/wk   deaths {gd:6.2f}/wk  (geometric)")
    m4c = sum(block(ANCHOR - dt.timedelta(days=7 * i), 7)[0] for i in range(4)) / 4
    m4d = sum(block(ANCHOR - dt.timedelta(days=7 * i), 7)[1] for i in range(4)) / 4
    print(f"  4wk arith mean   cases {m4c:7.2f}/wk   deaths {m4d:6.2f}/wk")
    # EWMA of last 10 daily increments, half-life 3 days
    hl = 3.0
    num_c = den_w = num_d = 0.0
    for i in range(10):
        d = ANCHOR - dt.timedelta(days=i)
        w = 0.5 ** (i / hl)
        c, k = daily.get(d, (0, 0))
        num_c += w * c; num_d += w * k; den_w += w
    print(f"  EWMA(hl=3d) of the last 10 daily increments x7:  cases {num_c/den_w*7:7.2f}/wk   "
          f"deaths {num_d/den_w*7:6.2f}/wk")
    l3c, l3d = block(ANCHOR, 3)
    print(f"  last 3 days x7/3  cases {l3c/3*7:7.2f}/wk   deaths {l3d/3*7:6.2f}/wk")
    # robust estimators on the last 7 single-day increments
    seven = [e for e in inc if e["days"] == 1 and (ANCHOR - e["date"]).days < 7]
    vc = sorted(e["dC"] for e in seven); vd = sorted(e["dD"] for e in seven)
    print(f"  last 7 single-day case increments {vc}  median {vc[len(vc)//2]}/day = {vc[len(vc)//2]*7}/wk"
          f"   20%-trimmed mean {sum(vc[1:-1])/len(vc[1:-1]):.2f}/day = {sum(vc[1:-1])/len(vc[1:-1])*7:.1f}/wk")
    print(f"  last 7 single-day death increments {vd}  median {vd[len(vd)//2]}/day = {vd[len(vd)//2]*7}/wk"
          f"   20%-trimmed mean {sum(vd[1:-1])/len(vd[1:-1]):.2f}/day = {sum(vd[1:-1])/len(vd[1:-1])*7:.1f}/wk")

    # rho reads
    print()
    print("  reported deaths per reported case:")
    for n in (7, 14, 28):
        c, k = block(ANCHOR, n)
        print(f"    last {n:2d} days  {k:7.1f}/{c:7.1f} = {k/c:.4f}")
    print(f"    cumulative    {AD}/{AC} = {AD/AC:.4f}")
    print(f"    outcome-known {AD}/({AD}+{anchor_row['rec']}) = {AD/(AD+anchor_row['rec']):.4f}")

    # ------------------------------------------------------------ 6. provinces
    print()
    print("=" * 78)
    print("6. PROVINCE SPLITS from data/spread-summaries/spread_summary.json (INSP sitreps)")
    print("=" * 78)
    spread = json.load(open(os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")))
    months = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
              "July": 7, "August": 8, "September": 9, "October": 10, "November": 11,
              "December": 12}
    HEAD = re.compile(r"situation report N\u00b0(\d+) for the reporting day of (\d+) (\w+) 2026")

    def _desc(pred):
        for e in spread:
            if pred(e):
                return e.get("spread_description", "")
        return ""

    nat_txt = _desc(lambda e: e.get("location") == "DRC" and e.get("location_level") == "country")

    sit = {}
    ms = list(HEAD.finditer(nat_txt))
    for i, m in enumerate(ms):
        seg = nat_txt[m.end(): ms[i + 1].start() if i + 1 < len(ms) else len(nat_txt)][:1400]
        mon = m.group(3)
        if mon not in months:
            continue
        date = dt.date(2026, months[mon], int(m.group(2)))
        mc = re.search(r"records ([\d,\s]+?) new confirmed cases and ([\d,\s]+?) confirmed deaths", seg)
        if not mc:
            continue
        num = lambda s: int(s.replace(",", "").replace(" ", ""))
        # two published formats: "(34 community deaths and 14 in treatment centres)" and
        # "- 20 community deaths confirmed by post-mortem swab and 19 deaths in treatment centres -"
        mcom = re.search(r"(\d+) community deaths?[^.()]*? and (\d+) (?:deaths )?in treatment "
                         r"centres?", seg)
        # the province list terminates either with " - a 51.4% increase" / ", for cumulative"
        # (sitreps from N°187 on) or with ". Cumulative national totals" (N°185-186)
        mp = re.search(r"provinces?\s*[-:]\s*(.*?)(?=\s+-\s+a\s|,? for cumulative|\.\s+Cumulative"
                       r"|\.\s+The country)", seg, re.S)
        prov = {}
        if mp:
            for pm in re.finditer(r"([A-Za-z\u00e9\u00c9'\-]+(?: [A-Za-z\u00e9\u00c9'\-]+)*)\s*\((\d+)\)",
                                  mp.group(1)):
                nm = re.sub(r"^and ", "", pm.group(1).strip())
                prov[nm] = int(pm.group(2))
        msam = re.search(r"of ([\d,\s]+?) samples analysed, ([\d,\s]+?) \(([\d.]+)%\)", seg)
        sit[date] = dict(n=int(m.group(1)), C=num(mc.group(1)), D=num(mc.group(2)),
                         comm=int(mcom.group(1)) if mcom else None,
                         tc=int(mcom.group(2)) if mcom else None, prov=prov,
                         sam=(num(msam.group(1)), num(msam.group(2)), float(msam.group(3)))
                         if msam else None)

    def prov_cum(name):
        """cumulative confirmed cases / deaths by reporting day, from a province entry"""
        txt = _desc(lambda e: e.get("location_level") == "province" and e.get("province") == name)
        out, mm = {}, list(HEAD.finditer(txt))
        for i, m in enumerate(mm):
            seg = txt[m.end(): mm[i + 1].start() if i + 1 < len(mm) else len(txt)][:2000]
            mon = m.group(3)
            if mon not in months:
                continue
            mc = re.search(r"bringing it to ([\d,\s]+?) cumulative confirmed cases and "
                           r"([\d,\s]+?) confirmed deaths", seg)
            if mc:
                num = lambda s: int(s.replace(",", "").replace(" ", ""))
                out[dt.date(2026, months[mon], int(m.group(2)))] = (num(mc.group(1)),
                                                                    num(mc.group(2)))
        return out

    IT, NK = prov_cum("Ituri"), prov_cum("North Kivu")
    print(f"  Ituri cumulative series from the province entry: {len(IT)} reporting days, "
          f"{min(IT)} .. {max(IT)}  (latest {IT[max(IT)]})")
    print(f"  North Kivu cumulative series: {len(NK)} reporting days, {min(NK)} .. {max(NK)}  "
          f"(latest {NK[max(NK)]})")

    def prov_daily(cum):
        out = {}
        ks = sorted(cum)
        for a, b in zip(ks, ks[1:]):
            if (b - a).days == 1:
                out[b] = cum[b][0] - cum[a][0]
        return out

    it_d, nk_d = prov_daily(IT), prov_daily(NK)
    # fill the first days of each from the national per-day province splits
    for d, s in sit.items():
        g = lambda *names: next((s["prov"][n] for n in names if n in s["prov"]), 0)
        it_d.setdefault(d, g("Ituri"))
        nk_d.setdefault(d, g("Nord-Kivu", "North Kivu"))

    print()
    print("  date        sitrep  cases  deaths  comm   TC   Ituri  N.Kivu  H-Uele  Tshopo"
          "  samples  pos%")
    for d in sorted(sit):
        if (ANCHOR - d).days > 15 or d > ANCHOR:
            continue
        s = sit[d]
        g = lambda *names: next((s["prov"][n] for n in names if n in s["prov"]), 0)
        sm = s["sam"] or (None, None, None)
        print(f"  {d}  N\u00b0{s['n']}   {s['C']:5d}   {s['D']:5d}  "
              f"{(s['comm'] if s['comm'] is not None else -1):4d} "
              f"{(s['tc'] if s['tc'] is not None else -1):4d}   "
              f"{g('Ituri'):5d}  {g('Nord-Kivu', 'North Kivu'):5d}  "
              f"{g('Haut-Uele', 'Haut-U\u00e9l\u00e9'):5d}  {g('Tshopo'):5d}   "
              f"{(str(sm[0]) if sm[0] else '-'):>6s}  {(f'{sm[2]:.1f}' if sm[2] else '-'):>5s}")

    print()
    print("  weekly province totals (Sunday weeks), from the province cumulative series:")
    print("  week ending   Ituri  N.Kivu  H-Uele  Tshopo  extension  national  Ituri share  days")
    comp = []
    for i in range(1, -1, -1):
        end = ANCHOR - dt.timedelta(days=7 * i)
        it = nk = hu = ts = 0
        days = 0
        for j in range(7):
            d = end - dt.timedelta(days=j)
            if d in sit:
                s = sit[d]
                g = lambda *names: next((s["prov"][n] for n in names if n in s["prov"]), 0)
                hu += g("Haut-Uele", "Haut-U\u00e9l\u00e9")
                ts += g("Tshopo")
                days += 1
            it += it_d.get(d, 0)
            nk += nk_d.get(d, 0)
        nat, _ = block(end, 7)
        comp.append((end, it, nat - it, nat))
        print(f"  {end}  {it:6d}  {nk:6d}  {hu:6d}  {ts:6d}  {nat - it:9.0f}  {nat:8.0f}"
              f"   {it / max(nat, 1):.3f}        {days}")
        print(f"               check Ituri+NK+HU+Tshopo = {it + nk + hu + ts} "
              f"against the national {nat:.0f}")
    (_, I_prev, E_prev, _), (_, I_last, E_last, _) = comp[0], comp[1]
    print(f"\n  Ituri      7-on-7 read ln({I_last}/{I_prev}) = {math.log(I_last / I_prev):+.5f}/wk")
    print(f"  extension  7-on-7 read ln({E_last:.0f}/{E_prev:.0f}) = "
          f"{math.log(E_last / E_prev):+.5f}/wk")
    print(f"  component levels (mean of the last week and the two-week mean): "
          f"Ituri {0.5 * I_last + 0.5 * (I_last + I_prev) / 2:.1f}  "
          f"extension {0.5 * E_last + 0.5 * (E_last + E_prev) / 2:.1f}")

    # community death share over the cohort week
    print()
    cohort = [d for d in sit if 0 <= (ANCHOR - d).days < 7 and sit[d]["comm"] is not None]
    cc = sum(sit[d]["comm"] for d in cohort)
    ct = sum(sit[d]["tc"] for d in cohort)
    print(f"  cohort week {ANCHOR - dt.timedelta(days=6)} .. {ANCHOR}: {len(cohort)} sitrep days, "
          f"community deaths {cc}, treatment-centre deaths {ct}, share {cc / (cc + ct):.4f}")
    prev7 = [d for d in sit if 7 <= (ANCHOR - d).days < 14 and sit[d]["comm"] is not None]
    pc = sum(sit[d]["comm"] for d in prev7)
    pt = sum(sit[d]["tc"] for d in prev7)
    print(f"  previous week: {len(prev7)} sitrep days, community {pc}, centre {pt}, "
          f"share {pc / (pc + pt):.4f}")
    cohC = sum(sit[d]["C"] for d in cohort)
    print(f"  cohort-week parsed totals: {cohC} cases, {cc + ct} deaths "
          f"(national series {block(ANCHOR, 7)[0]:.0f} / {block(ANCHOR, 7)[1]:.0f})")
    print(f"  post-mortem-confirmed deaths / cases in the cohort week = {cc}/{cohC} = "
          f"{cc / cohC:.4f}")

    print()
    print("  laboratory volume and positivity by Sunday week (parsed sitrep days):")
    for i in range(3, -1, -1):
        end = ANCHOR - dt.timedelta(days=7 * i)
        n = p_ = days = 0
        for j in range(7):
            d = end - dt.timedelta(days=j)
            if d in sit and sit[d]["sam"]:
                n += sit[d]["sam"][0]
                p_ += sit[d]["sam"][1]
                days += 1
        if days:
            print(f"    week to {end}  {days} days  {n:6d} samples ({n / days:6.1f}/day)  "
                  f"{p_:4d} positive  {p_ / n * 100:5.2f}%")

    # ------------------------------------------------------------ 7. scoring
    print()
    print("=" * 78)
    print("7. SCORING THE PREVIOUS RUNS' +1 (and +2) AGAINST WHAT IS NOW OBSERVED")
    print("=" * 78)
    QL = [5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95]
    COLS = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
            "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

    def pct_of(vals, x):
        if x <= vals[0]:
            return 5.0 * x / max(vals[0], 1e-9)
        if x >= vals[-1]:
            return 95.0 + 5.0 * min(1.0, (x - vals[-1]) / max(vals[-1] * 0.25, 1e-9))
        for i in range(len(vals) - 1):
            if vals[i] <= x <= vals[i + 1]:
                if vals[i + 1] == vals[i]:
                    return QL[i]
                return QL[i] + (QL[i + 1] - QL[i]) * (x - vals[i]) / (vals[i + 1] - vals[i])
        return float("nan")

    cum = {r["date"]: (r["C"], r["Dd"]) for r in rows if r["C"] is not None}
    for run in ("2026-11-24", "2026-11-17", "2026-11-10"):
        path = os.path.join(ROOT, "forecasts", "all", "numbers", f"{run}_full.csv")
        if not os.path.exists(path):
            continue
        with open(path, newline="") as fh:
            fr = list(csv.DictReader(fh))
        a_date = D(fr[0]["anchor_date"])
        print(f"\n  run {run}   anchor {a_date}  "
              f"(anchor cases {cum[a_date][0]}, deaths {cum[a_date][1]})")
        for hz in ("+1", "+2"):
            for metric in ("cases", "deaths"):
                r = next((x for x in fr if x["horizon"] == hz and x["metric"] == metric
                          and x["type"] == "new"), None)
                if r is None:
                    continue
                h_date = D(r["horizon_date"])
                vals = [float(r[c]) for c in COLS]
                idx = 0 if metric == "cases" else 1
                if h_date in cum:
                    obs = cum[h_date][idx] - cum[a_date][idx]
                    print(f"    {hz} {metric:6s} block {a_date}..{h_date} "
                          f"({(h_date-a_date).days}d)  median {vals[9]:6.0f}  "
                          f"90% [{vals[0]:.0f}, {vals[-1]:.0f}]  observed {obs:5d}  "
                          f"percentile {pct_of(vals, obs):5.1f}")
                else:
                    # partial
                    avail = [d for d in cum if a_date < d <= h_date]
                    if not avail:
                        continue
                    last = max(avail)
                    part = cum[last][idx] - cum[a_date][idx]
                    full = part * (h_date - a_date).days / (last - a_date).days
                    print(f"    {hz} {metric:6s} PARTIAL {(last-a_date).days} of "
                          f"{(h_date-a_date).days} days: {part} observed, flat-extrapolated "
                          f"{full:6.1f}  median {vals[9]:6.0f}  percentile {pct_of(vals, full):5.1f}")

    # ------------------------------------------------------------ 8. uganda / neighbours
    print()
    print("=" * 78)
    print("8. UGANDA (in-repo) AND NEIGHBOUR RECORD")
    print("=" * 78)
    up = os.path.join(ROOT, "data", "processed", "uganda", "numerical_data_uganda_cases.csv")
    with open(up, newline="") as fh:
        ug = list(csv.DictReader(fh))
    last_new = max((D(r["date"]) for r in ug if int(r["new_confirmed_cases"]) > 0))
    print(f"  Uganda cumulative confirmed {ug[-1]['cumulative_confirmed_cases']}, "
          f"series ends {ug[-1]['date']}, last new case {last_new}")
    um = json.load(open(os.path.join(ROOT, "data", "processed", "uganda",
                                     "numerical_data_uganda_metadata.json")))
    print(f"  Uganda dashboard frozen at {um['dashboard_as_of_date']} "
          f"({um['dashboard_updated_relative']})")
    with open(os.path.join(ROOT, "data", "processed", "uganda",
                           "numerical_data_uganda_numerical_values.csv"), newline="") as fh:
        uv = list(csv.DictReader(fh))
    print(f"  Uganda snapshot {uv[-1]['date']}: imported {uv[-1]['imported_cases']}, "
          f"local {uv[-1]['local_cases']}, deaths {uv[-1]['cumulative_deaths']}, "
          f"travellers screened {uv[-1]['travellers_screened']}")
    days_zero = (ANCHOR - last_new).days
    since_c = cum[ANCHOR][0] - cum[min((d for d in cum if d >= last_new))][0]
    print(f"  days since the last confirmed case in ANY land neighbour: {days_zero} "
          f"({days_zero/7:.1f} weeks); DRC has reported {since_c} further confirmed cases since")

    print("\n  non-DRC country entries in spread_summary.json:")
    for e in spread:
        if e.get("country") and e.get("country") != "DRC" and e.get("location_level") == "country":
            rh = [r.get("date_report") for r in (e.get("report_history") or []) if r.get("date_report")]
            print(f"    {e.get('country'):18s} status {str(e.get('status')):10s} "
                  f"first {e.get('first_case_date')}  last_conf {e.get('last_confirmed_case_date')}  "
                  f"reports {len(rh)}  latest {max(rh) if rh else '-'}")

    print()
    print("=" * 78)
    print("DONE")
    print("=" * 78)


if __name__ == "__main__":
    main()
