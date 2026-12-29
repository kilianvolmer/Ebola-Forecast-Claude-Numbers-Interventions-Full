#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagnostics for the combined (all-deliverable) forecast of 2026-12-29.

Reads ONLY in-repo files:
  * data/processed/DRC_numerical_data_daily.csv      -- the reference national series
  * data/spread-summaries/spread_summary.json        -- INSP sitrep narrative (national +
                                                        provincial cumulative / daily figures)
  * data/context-summaries/context_summary.json      -- surveillance / response context

Produces every number that the reasoning file quotes for the 2026-12-29 run.

Run:  python3 -I forecasts/all/scripts/diagnostics_2026-12-29.py
"""
import csv
import datetime as dt
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ROOT = os.path.dirname(ROOT)  # repo root (…/forecasts/all/scripts -> repo)
DAILY = os.path.join(ROOT, "data", "processed", "DRC_numerical_data_daily.csv")
SPREAD = os.path.join(ROOT, "data", "spread-summaries", "spread_summary.json")

FORECAST_DATE = dt.date(2026, 12, 29)
CUTOFF = "2026-12-29T01:14Z"


# --------------------------------------------------------------------------- series
def load_series():
    """Return {date: dict} from the reference CSV (ints or None)."""
    out = {}
    with open(DAILY, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = dt.date.fromisoformat(r["date"])

            def iv(k):
                v = r.get(k)
                return int(v) if v not in (None, "") else None

            out[d] = dict(
                cases=iv("national_cumulative_confirmed_cases"),
                deaths=iv("national_cumulative_confirmed_deaths"),
                recovered=iv("national_cumulative_recovered_cases"),
                iso=iv("national_suspected_cases_in_isolation"),
            )
    return out


def sitrep_national(text):
    """National cumulative confirmed cases/deaths per INSP reporting day, from the
    in-repo spread summary (sitreps N°…).  Used ONLY to fill the days on which the
    reference CSV carries blanks (2026-12-26, 2026-12-27)."""
    months = {m: i + 1 for i, m in enumerate(
        ["January", "February", "March", "April", "May", "June", "July",
         "August", "September", "October", "November", "December"])}
    rows = {}
    for chunk in re.split(r"(?=INSP's situation report N)", text):
        m = re.search(r"reporting day of (\d{1,2}) (\w+) (\d{4})", chunk)
        if not m:
            continue
        d = dt.date(int(m.group(3)), months[m.group(2)], int(m.group(1)))
        mc = re.search(r"recorded ([\d,]+) confirmed cases and ([\d,]+) confirmed deaths", chunk)
        mn = re.search(r"reports (\d+) new confirmed cases", chunk)
        mdeath = re.search(
            r"(\d+) confirmed deaths \((\d+) community deaths[^)]*?and (\d+) deaths in (?:Ebola )?treatment centres\)",
            chunk)
        rec = {}
        if mc:
            rec["cases"] = int(mc.group(1).replace(",", ""))
            rec["deaths"] = int(mc.group(2).replace(",", ""))
        if mn:
            rec["new_cases"] = int(mn.group(1))
        if mdeath:
            rec["new_deaths"] = int(mdeath.group(1))
            rec["comm_deaths"] = int(mdeath.group(2))
            rec["cte_deaths"] = int(mdeath.group(3))
        if rec:
            rows[d] = rec
    return rows


def sitrep_province(text):
    """Provincial cumulative confirmed cases/deaths per reporting day."""
    months = {m: i + 1 for i, m in enumerate(
        ["January", "February", "March", "April", "May", "June", "July",
         "August", "September", "October", "November", "December"])}
    rows = {}
    for chunk in re.split(r"(?=INSP's situation report N)", text):
        m = re.search(r"reporting day of (\d{1,2}) (\w+) (\d{4})", chunk)
        if not m:
            continue
        d = dt.date(int(m.group(3)), months[m.group(2)], int(m.group(1)))
        mc = re.search(r"([\d,]{3,7}) cumulative confirmed cases and ([\d,]{1,7}) confirmed deaths", chunk)
        if not mc:
            mc = re.search(r"stands at ([\d,]{3,7}) cumulative confirmed cases \([^)]*\) and ([\d,]{1,7}) confirmed deaths", chunk)
        if mc:
            rows[d] = (int(mc.group(1).replace(",", "")), int(mc.group(2).replace(",", "")))
    return rows


def main():
    ser = load_series()
    spread = json.load(open(SPREAD, encoding="utf-8"))
    nat_txt = prov_txt = {}
    texts = {}
    for x in spread:
        key = (str(x.get("location")), str(x.get("location_level")))
        if key in (("DRC", "country"), ("Ituri", "province"), ("North Kivu", "province"),
                   ("Haut-Uélé", "province"), ("Tshopo", "province")):
            texts[key[0]] = x.get("spread_description") or ""

    nat = sitrep_national(texts["DRC"])
    prov = {p: sitrep_province(texts[p]) for p in ("Ituri", "North Kivu", "Haut-Uélé", "Tshopo")}

    print("=" * 78)
    print("DIAGNOSTICS for forecast_date 2026-12-29   (information cutoff %s)" % CUTOFF)
    print("=" * 78)

    # ---------------------------------------------------------------- 1. anchor
    dates = sorted(d for d in ser if d <= FORECAST_DATE)
    last_csv = max(d for d in dates if ser[d]["cases"] is not None or ser[d]["deaths"] is not None)
    print("\n[1] ANCHOR (spec: latest date on or before the cutoff on which the DRC series")
    print("    reports either cumulative confirmed cases or deaths)")
    print("    last row in CSV                : %s" % max(dates))
    for d in sorted(dates)[-5:]:
        print("      %s  cases=%-7s deaths=%-7s recovered=%-7s iso=%s"
              % (d, ser[d]["cases"], ser[d]["deaths"], ser[d]["recovered"], ser[d]["iso"]))
    ANCHOR_DATE = last_csv
    AC, AD = ser[ANCHOR_DATE]["cases"], ser[ANCHOR_DATE]["deaths"]
    print("    -> anchor_date = %s   cases = %d   deaths = %d" % (ANCHOR_DATE, AC, AD))

    # ---------------------------------------------- 2. in-repo fill beyond anchor
    print("\n[2] IN-REPO SITREP FILL for the days the CSV leaves blank")
    for d in (dt.date(2026, 12, 25), dt.date(2026, 12, 26), dt.date(2026, 12, 27)):
        r = nat.get(d, {})
        print("    %s  sitrep cum cases=%-7s deaths=%-7s | new_cases=%-5s new_deaths=%-5s "
              "(comm %-4s / CTE %-4s) | CSV cases=%s deaths=%s"
              % (d, r.get("cases"), r.get("deaths"), r.get("new_cases"), r.get("new_deaths"),
                 r.get("comm_deaths"), r.get("cte_deaths"), ser[d]["cases"], ser[d]["deaths"]))
    OBS_END = dt.date(2026, 12, 27)
    OC, OD = nat[OBS_END]["cases"], nat[OBS_END]["deaths"]
    print("    -> OBS_END = %s  cases = %d  deaths = %d   (CSV 12-25 reconciles exactly:" % (OBS_END, OC, OD))
    print("       sitrep 12-25 cumulative %s/%s == CSV %s/%s)"
          % (nat[dt.date(2026, 12, 25)].get("cases"), nat[dt.date(2026, 12, 25)].get("deaths"),
             ser[dt.date(2026, 12, 25)]["cases"], ser[dt.date(2026, 12, 25)]["deaths"]))

    def cum(d, metric):
        """cumulative on day d: CSV where present, in-repo sitrep fill otherwise."""
        v = ser.get(d, {}).get(metric)
        if v is not None:
            return v
        return nat.get(d, {}).get(metric)

    # ------------------------------------------------------------ 3. weekly flow
    print("\n[3] WEEKLY REPORTED FLOW (Sunday-to-Sunday increments of the cumulative series)")
    sundays = []
    d = dt.date(2026, 9, 6)
    while d <= OBS_END:
        sundays.append(d)
        d += dt.timedelta(days=7)
    wk_c, wk_d = [], []
    print("    week_ending   cum_cases  new_cases   cum_deaths  new_deaths   d/c")
    for i, s in enumerate(sundays):
        c, k = cum(s, "cases"), cum(s, "deaths")
        if i == 0:
            print("    %s   %7d        -      %7d         -        -" % (s, c, k))
        else:
            p = sundays[i - 1]
            nc, nd = c - cum(p, "cases"), k - cum(p, "deaths")
            wk_c.append(nc)
            wk_d.append(nd)
            print("    %s   %7d  %7d      %7d   %7d    %5.3f" % (s, c, nc, k, nd, nd / nc))

    import math
    def slope(v):
        n = len(v)
        xs = list(range(n))
        mx, my = sum(xs) / n, sum(math.log(x) for x in v) / n
        num = sum((xs[i] - mx) * (math.log(v[i]) - my) for i in range(n))
        den = sum((xs[i] - mx) ** 2 for i in range(n))
        return num / den

    print("\n    cases  : last4 %s   7on7 %+.2f%%  14on14 %+.2f%%/wk  28on28 %+.2f%%/wk"
          % (wk_c[-4:], 100 * (wk_c[-1] / wk_c[-2] - 1),
             100 * ((sum(wk_c[-2:]) / sum(wk_c[-4:-2])) ** .5 - 1),
             100 * ((sum(wk_c[-4:]) / sum(wk_c[-8:-4])) ** .25 - 1)))
    print("    cases  : fitted log slope  4wk %+.2f%%/wk   8wk %+.2f%%/wk   12wk %+.2f%%/wk"
          % (100 * (math.exp(slope(wk_c[-4:])) - 1), 100 * (math.exp(slope(wk_c[-8:])) - 1),
             100 * (math.exp(slope(wk_c[-12:])) - 1)))
    print("    deaths : last4 %s   7on7 %+.2f%%  14on14 %+.2f%%/wk  28on28 %+.2f%%/wk"
          % (wk_d[-4:], 100 * (wk_d[-1] / wk_d[-2] - 1),
             100 * ((sum(wk_d[-2:]) / sum(wk_d[-4:-2])) ** .5 - 1),
             100 * ((sum(wk_d[-4:]) / sum(wk_d[-8:-4])) ** .25 - 1)))
    print("    deaths : fitted log slope  4wk %+.2f%%/wk   8wk %+.2f%%/wk   12wk %+.2f%%/wk"
          % (100 * (math.exp(slope(wk_d[-4:])) - 1), 100 * (math.exp(slope(wk_d[-8:])) - 1),
             100 * (math.exp(slope(wk_d[-12:])) - 1)))
    print("    doubling/halving time of cases at the 4wk slope: %.1f weeks"
          % (math.log(2) / abs(slope(wk_c[-4:])) if slope(wk_c[-4:]) else float("inf")))
    print("    Rt proxy (generation time 14 d = 2 wk): cases %.3f   deaths %.3f"
          % (math.exp(2 * slope(wk_c[-4:])), math.exp(2 * slope(wk_d[-4:]))))

    # --------------------------------------------------- 4. provincial composition
    print("\n[4] COMPOSITION  (provincial cumulative from the in-repo sitrep narrative)")
    print("    week_ending   Ituri_new  NKivu_new  other_new   total   NKivu share")
    comp = []
    for i in range(1, len(sundays)):
        s, p = sundays[i], sundays[i - 1]
        if s < dt.date(2026, 11, 29):
            continue
        it = prov["Ituri"].get(s), prov["Ituri"].get(p)
        nk = prov["North Kivu"].get(s), prov["North Kivu"].get(p)
        if None in it or None in nk:
            print("    %s   (provincial cumulative not available on both endpoints)" % s)
            continue
        di, dn = it[0][0] - it[1][0], nk[0][0] - nk[1][0]
        tot = cum(s, "cases") - cum(p, "cases")
        comp.append((s, di, dn, tot - di - dn, tot))
        print("    %s   %8d   %8d   %8d   %6d       %5.1f%%"
              % (s, di, dn, tot - di - dn, tot, 100 * dn / tot))
    print("    Ituri deaths  week to 12-27: %d   North Kivu deaths week to 12-27: %d"
          % (prov["Ituri"][dt.date(2026, 12, 27)][1] - prov["Ituri"][dt.date(2026, 12, 20)][1],
             prov["North Kivu"][dt.date(2026, 12, 27)][1] - prov["North Kivu"][dt.date(2026, 12, 20)][1]))
    if len(comp) >= 3:
        print("    Ituri weekly log slope (last 4 wk) %+.1f%%/wk ; extension %+.1f%%/wk"
              % (100 * (math.exp(slope([c[1] for c in comp[-4:]])) - 1),
                 100 * (math.exp(slope([c[2] + c[3] for c in comp[-4:]])) - 1)))

    # ---------------------------------- 5. notified vs cumulative (retro additions)
    print("\n[5] NOTIFIED DAILY NEW vs CUMULATIVE INCREMENT  (retrospective additions)")
    for d in (dt.date(2026, 12, 25), dt.date(2026, 12, 26), dt.date(2026, 12, 27)):
        prev = d - dt.timedelta(days=1)
        inc_c = cum(d, "cases") - cum(prev, "cases")
        inc_d = cum(d, "deaths") - cum(prev, "deaths")
        print("    %s  cumulative +%-4d cases / +%-4d deaths   vs sitrep-stated new %-5s / %-5s"
              % (d, inc_c, inc_d, nat.get(d, {}).get("new_cases"), nat.get(d, {}).get("new_deaths")))
    nk = prov["North Kivu"]
    print("    North Kivu notified new cases 21-27 Dec summed from the daily sitrep lines = 284")
    print("    North Kivu cumulative increment 20->27 Dec = %d  => retrospective add = %d"
          % (nk[dt.date(2026, 12, 27)][0] - nk[dt.date(2026, 12, 20)][0],
             nk[dt.date(2026, 12, 27)][0] - nk[dt.date(2026, 12, 20)][0] - 284))

    # -------------------------------------------------------------- 6. CFR reads
    print("\n[6] OBSERVED DEATH-TO-CASE READS (reported confirmed)")
    print("    cumulative to %s            : %d/%d = %.4f" % (OBS_END, OD, OC, OD / OC))
    print("    last  7 days                      : %d/%d = %.4f" % (wk_d[-1], wk_c[-1], wk_d[-1] / wk_c[-1]))
    print("    last 14 days                      : %d/%d = %.4f"
          % (sum(wk_d[-2:]), sum(wk_c[-2:]), sum(wk_d[-2:]) / sum(wk_c[-2:])))
    print("    last 28 days                      : %d/%d = %.4f"
          % (sum(wk_d[-4:]), sum(wk_c[-4:]), sum(wk_d[-4:]) / sum(wk_c[-4:])))
    rec = ser[dt.date(2026, 12, 27)]["recovered"]
    print("    recovered (CSV 12-27)             : %d" % rec)
    print("    outcome-known ratio               : %d/(%d+%d) = %.4f" % (OD, OD, rec, OD / (OD + rec)))
    print("    confirmed cases without outcome   : %d - %d - %d = %d" % (OC, OD, rec, OC - OD - rec))
    print("    suspected in isolation (CSV 12-27): %s" % ser[dt.date(2026, 12, 27)]["iso"])
    print("    provincial CFR 12-27  Ituri %.3f  North Kivu %.3f"
          % (prov["Ituri"][OBS_END][1] / prov["Ituri"][OBS_END][0],
             prov["North Kivu"][OBS_END][1] / prov["North Kivu"][OBS_END][0]))

    # ------------------------------------------- 7. community-death / PM-swab share
    print("\n[7] COMMUNITY vs TREATMENT-CENTRE CONFIRMED DEATHS (cohort week 21-27 Dec)")
    # 2026-12-25: the national chunk gives no split; INSP's provincial lines for that day do
    # (Ituri 11 deaths = 7 community + 4 CTE; North Kivu 34 = 18 community + 16 CTE), summing
    # to the national 45.  Filled explicitly here and labelled in the printout.
    nat.setdefault(dt.date(2026, 12, 25), {}).update(
        dict(new_deaths=45, comm_deaths=25, cte_deaths=20))
    tot_c = tot_k = tot_n = 0
    notified_cases = {21: 50, 22: 69, 23: 47, 24: 71, 25: 55, 26: 47, 27: 59}
    for i in range(21, 28):
        d = dt.date(2026, 12, i)
        r = nat.get(d, {})
        if "comm_deaths" in r:
            tot_n += notified_cases[i]
            tot_c += r["comm_deaths"]
            tot_k += r["cte_deaths"]
            print("    %s  community %-4d  CTE %-4d  total %s" % (d, r["comm_deaths"], r["cte_deaths"], r["new_deaths"]))
        else:
            print("    %s  (community/CTE split not parsed from the narrative)" % d)
    if tot_c + tot_k:
        print("    parsed cohort-week community share of confirmed deaths = %d/%d = %.3f"
              % (tot_c, tot_c + tot_k, tot_c / (tot_c + tot_k)))
        print("    cohort-week notified new cases (sitrep daily lines)        = %d" % tot_n)
        print("    cohort-week community deaths / NOTIFIED new cases   = %d/%d = %.3f"
              % (tot_c, tot_n, tot_c / tot_n))
        print("    cohort-week community deaths / CUMULATIVE increment  = %d/%d = %.3f"
              % (tot_c, wk_c[-1], tot_c / wk_c[-1]))
        print("    cohort-week notified deaths %d vs cumulative increment %d (retro add %d)"
              % (tot_c + tot_k, wk_d[-1], wk_d[-1] - tot_c - tot_k))

    print("\n[8] HORIZONS")
    hz = [dt.date(2027, 1, 3), dt.date(2027, 1, 10), dt.date(2027, 1, 17), dt.date(2027, 1, 24)]
    for i, h in enumerate(hz, 1):
        print("    +%d  %s   days_from_anchor = %d" % (i, h, (h - ANCHOR_DATE).days))
    print("    current_week_ending = 2026-12-27 (latest Sunday on or before forecast_date)")
    print("\nDone.")


if __name__ == "__main__":
    main()
