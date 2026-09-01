#!/usr/bin/env python3
"""
Reader-side self-check for the 2026-09-01 combined forecast set.

It re-reads the five written CSVs from disk and imports NOTHING from the model, so a
model bug cannot hide a broken file.  Prints 'VALIDATION: all checks passed' on success.
"""
import csv, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
ALL = os.path.join(ROOT, "forecasts", "all")
FD = "2026-09-01"
AD = "2026-08-30"
CWE = "2026-08-30"
HOR = {"+1": ("2026-09-06", 7), "+2": ("2026-09-13", 14),
       "+3": ("2026-09-20", 21), "+4": ("2026-09-27", 28)}
ANCHOR = {("DRC", "cases"): 6100, ("DRC", "deaths"): 2950,
          ("Uganda", "cases"): 20, ("Uganda", "deaths"): 2}
NEIGHBOURS = ["Uganda", "South Sudan", "Rwanda", "Central African Republic",
              "Republic of the Congo", "Burundi", "Kenya", "Tanzania", "Zambia", "Angola"]

fails = []


def chk(cond, msg):
    if not cond:
        fails.append(msg)


def read(sub):
    p = os.path.join(ALL, sub, f"{FD}_full.csv")
    with open(p) as fh:
        rd = csv.DictReader(fh)
        return rd.fieldnames, list(rd)


def ordered(r, keys=("lo90", "lo50", "median", "hi50", "hi90"), cast=float):
    v = [cast(r[k]) for k in keys]
    return all(v[i] <= v[i + 1] for i in range(4)), v


# ---------------------------------------------------------------- numbers
hdr, rows = read("numbers")
chk(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "type",
            "horizon", "horizon_date", "median", "lo50", "hi50", "lo90", "hi90"],
    f"numbers header: {hdr}")
chk(len(rows) == 32, f"numbers row count {len(rows)}")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 16,
        f"numbers: {c} has {sum(1 for r in rows if r['country']==c)} rows, want 16")
newsum = {}
for r in rows:
    ok, v = ordered(r, cast=lambda x: int(x))
    chk(ok, f"numbers ordering {r['country']}/{r['metric']}/{r['type']}/{r['horizon']}: {v}")
    chk(all(x >= 0 for x in v), f"numbers negative {r}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"numbers frame {r}")
    chk(int(r["days_from_anchor"]) == HOR[r["horizon"]][1] and
        r["horizon_date"] == HOR[r["horizon"]][0], f"numbers horizon {r}")
    chk(r["metric"] in ("cases", "deaths") and r["type"] in ("new", "cumulative"),
        f"numbers enum {r}")
    if r["type"] == "new":
        newsum.setdefault((r["country"], r["metric"]), {})[r["horizon"]] = int(r["median"])
    else:
        chk(int(r["lo90"]) >= ANCHOR[(r["country"], r["metric"])],
            f"cumulative lo90 below anchor: {r}")
        chk(int(r["hi90"]) > 0, f"cumulative hi90 not positive: {r}")
for r in rows:
    if r["type"] == "cumulative":
        k = int(r["horizon"][1])
        want = ANCHOR[(r["country"], r["metric"])] + sum(
            newsum[(r["country"], r["metric"])][f"+{i}"] for i in range(1, k + 1))
        chk(int(r["median"]) == want,
            f"cumulative median != anchor + sum(new medians): {r['country']}/{r['metric']}/"
            f"{r['horizon']} got {r['median']} want {want}")
# every ~0 median must keep a positive upper bound
for r in rows:
    if int(r["median"]) == 0:
        chk(int(r["hi90"]) >= 1, f"zero median with zero hi90: {r}")
# CFR band
cumc = {r["horizon"]: int(r["median"]) for r in rows
        if r["country"] == "DRC" and r["metric"] == "cases" and r["type"] == "cumulative"}
cumd = {r["horizon"]: int(r["median"]) for r in rows
        if r["country"] == "DRC" and r["metric"] == "deaths" and r["type"] == "cumulative"}
newc = newsum[("DRC", "cases")]
newd = newsum[("DRC", "deaths")]
for h in HOR:
    cf = cumd[h] / cumc[h]
    chk(0.40 <= cf <= 0.61, f"implied cumulative CFR out of the BDBV band at {h}: {cf:.4f}")
    mg = newd[h] / newc[h]
    chk(0.36 <= mg <= 0.68, f"marginal CFR outside prior at {h}: {mg:.4f}")

# ---------------------------------------------------------------- turning points
hdr, rows = read("turning_points")
chk(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "country", "metric", "event",
            "horizon", "horizon_date", "probability"], f"tp header: {hdr}")
chk(len(rows) == 80, f"tp row count {len(rows)}")
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 40, f"tp {c} row count")
tp = {}
for r in rows:
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"tp probability not interior: {r}")
    chk(len(r["probability"].split(".")[1]) == 2, f"tp not 2 dp: {r}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"tp frame {r}")
    chk(int(r["days_from_anchor"]) == HOR[r["horizon"]][1] and
        r["horizon_date"] == HOR[r["horizon"]][0], f"tp horizon {r}")
    tp[(r["country"], r["metric"], r["horizon"], r["event"])] = p
for c in ("DRC", "Uganda"):
    for m in ("cases", "deaths"):
        for h in HOR:
            g = lambda e: tp[(c, m, h, e)]
            s = g("continued_trend") + g("reacceleration") + g("plateau") + g("peak_decline")
            chk(abs(s - 1.0) < 1e-9, f"tp regimes do not sum to 1: {c}/{m}/{h} = {s}")
            a = g("reacceleration") + g("plateau") + g("peak_decline")
            chk(abs(a - g("any_substantial_change")) < 1e-9,
                f"any != reac+plat+peak: {c}/{m}/{h}")
            chk(abs(g("continued_trend") + g("any_substantial_change") - 1.0) < 1e-9,
                f"cont + any != 1: {c}/{m}/{h}")
for c in ("DRC", "Uganda"):
    for h in HOR:
        chk(tp[(c, "deaths", h, "any_substantial_change")] <=
            tp[(c, "cases", h, "any_substantial_change")] + 1e-9,
            f"death change > case change: {c}/{h}")

# ---------------------------------------------------------------- spillover
hdr, rows = read("spread")
chk(hdr == ["forecast_date", "anchor_date", "days_from_anchor", "source_countries",
            "neighbour_country", "event", "horizon", "horizon_date", "probability"],
    f"spread header: {hdr}")
chk(len(rows) == 88, f"spread row count {len(rows)}")
sp = {}
for r in rows:
    p = float(r["probability"])
    chk(0.0 < p < 1.0, f"spread probability not interior: {r}")
    chk(len(r["probability"].split(".")[1]) == 3, f"spread not 3 dp: {r}")
    chk(r["source_countries"] == "DRC", f"spread source_countries {r}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"spread frame {r}")
    chk(int(r["days_from_anchor"]) == HOR[r["horizon"]][1] and
        r["horizon_date"] == HOR[r["horizon"]][0], f"spread horizon {r}")
    sp[(r["neighbour_country"], r["event"], r["horizon"])] = p
for n in NEIGHBOURS + ["ANY_NEIGHBOUR"]:
    chk(sum(1 for r in rows if r["neighbour_country"] == n) == 8, f"spread {n} row count")
    for ev in ("imported_case", "local_transmission"):
        vals = [sp[(n, ev, f"+{k}")] for k in range(1, 5)]
        chk(all(vals[i] <= vals[i + 1] + 1e-12 for i in range(3)),
            f"spread not non-decreasing: {n}/{ev} {vals}")
    for k in range(1, 5):
        chk(sp[(n, "local_transmission", f"+{k}")] <= sp[(n, "imported_case", f"+{k}")] + 1e-12,
            f"local > imported: {n}/+{k}")
for ev in ("imported_case", "local_transmission"):
    for k in range(1, 5):
        ps = [sp[(n, ev, f"+{k}")] for n in NEIGHBOURS]
        anyp = sp[("ANY_NEIGHBOUR", ev, f"+{k}")]
        chk(max(ps) <= anyp + 1e-12, f"ANY < max p_i: {ev}/+{k}")
        chk(anyp <= sum(ps) + 1e-12, f"ANY > sum p_i: {ev}/+{k}")
        prod = 1.0
        for p in ps:
            prod *= (1.0 - p)
        chk(abs((1.0 - prod) - anyp) < 1.5e-3,
            f"ANY != 1-prod(1-p_i): {ev}/+{k} got {anyp} want {1-prod:.4f}")

# ---------------------------------------------------------------- underreporting
hdr, rows = read("underreporting")
chk(hdr == ["forecast_date", "anchor_date", "country", "metric", "quantity",
            "median", "lo50", "hi50", "lo90", "hi90"], f"ur header: {hdr}")
chk(len(rows) == 12, f"ur row count {len(rows)}")
ur = {}
for r in rows:
    ok, v = ordered(r)
    chk(ok, f"ur ordering {r['country']}/{r['metric']}/{r['quantity']}: {v}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD, f"ur frame {r}")
    chk("horizon" not in r, "ur must carry no horizon column")
    nd = 2 if r["quantity"] == "underreporting_factor" else 3
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(len(r[k].split(".")[1]) == nd, f"ur decimals {r['quantity']} {k}={r[k]}")
    ur[(r["country"], r["metric"], r["quantity"])] = dict(
        (k, float(r[k])) for k in ("median", "lo50", "hi50", "lo90", "hi90"))
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 6, f"ur {c} row count")
    for m in ("cases", "deaths"):
        rr = ur[(c, m, "reporting_rate")]
        uu = ur[(c, m, "underreporting_rate")]
        ff = ur[(c, m, "underreporting_factor")]
        chk(0.0 < rr["hi90"] < 1.0, f"reporting_rate reaches 1.0: {c}/{m}")
        chk(abs(uu["median"] - (1 - rr["median"])) < 5e-4, f"ur rate transform {c}/{m}")
        chk(abs(uu["lo50"] - (1 - rr["hi50"])) < 5e-4, f"ur lo50 transform {c}/{m}")
        chk(abs(uu["hi50"] - (1 - rr["lo50"])) < 5e-4, f"ur hi50 transform {c}/{m}")
        chk(abs(uu["lo90"] - (1 - rr["hi90"])) < 5e-4, f"ur lo90 transform {c}/{m}")
        chk(abs(uu["hi90"] - (1 - rr["lo90"])) < 5e-4, f"ur hi90 transform {c}/{m}")
        chk(abs(ff["median"] - 1 / rr["median"]) < 5e-3, f"ur factor {c}/{m}")
        chk(abs(ff["lo50"] - 1 / rr["hi50"]) < 5e-3, f"ur factor lo50 {c}/{m}")
        chk(abs(ff["hi50"] - 1 / rr["lo50"]) < 5e-3, f"ur factor hi50 {c}/{m}")
        chk(abs(ff["lo90"] - 1 / rr["hi90"]) < 5e-3, f"ur factor lo90 {c}/{m}")
        chk(abs(ff["hi90"] - 1 / rr["lo90"]) < 5e-3, f"ur factor hi90 {c}/{m}")
for m in ("cases", "deaths"):
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(ur[("Uganda", m, "reporting_rate")][k] <= ur[("DRC", m, "reporting_rate")][k] + 1e-9,
            f"Uganda reporting_rate > DRC at {m}/{k}")

# ---------------------------------------------------------------- late reporting
hdr, rows = read("future_underreporting")
chk(hdr == ["forecast_date", "anchor_date", "current_week_ending", "country", "metric",
            "quantity", "horizon", "horizon_week_ending", "median", "lo50", "hi50",
            "lo90", "hi90"], f"lr header: {hdr}")
chk(len(rows) == 36, f"lr row count {len(rows)}")
lr = {}
for r in rows:
    ok, v = ordered(r)
    chk(ok, f"lr ordering {r['country']}/{r['metric']}/{r['quantity']}/{r['horizon']}: {v}")
    chk(all(0.0 <= x <= 1.0 for x in v), f"lr fraction out of [0,1]: {r}")
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and
        r["current_week_ending"] == CWE, f"lr frame {r}")
    for k in ("median", "lo50", "hi50", "lo90", "hi90"):
        chk(len(r[k].split(".")[1]) == 3, f"lr decimals {r} {k}")
    lr[(r["country"], r["metric"], r["quantity"], r["horizon"])] = dict(
        (k, float(r[k])) for k in ("median", "lo50", "hi50", "lo90", "hi90"))
for c in ("DRC", "Uganda"):
    chk(sum(1 for r in rows if r["country"] == c) == 18, f"lr {c} row count")
    for m in ("cases", "deaths"):
        u0 = lr[(c, m, "unreported_this_week", "0")]["median"]
        late = [lr[(c, m, "late_report_fraction", f"+{k}")]["median"] for k in range(1, 5)]
        still = [lr[(c, m, "still_unreported_fraction", f"+{k}")]["median"] for k in range(1, 5)]
        chk(abs(u0 - (sum(late) + still[3])) < 1.5e-3,
            f"lr identity u0 = sum(late) + still_+4 fails: {c}/{m} "
            f"{u0} vs {sum(late)+still[3]:.4f}")
        for k in range(4):
            want = u0 - sum(late[:k + 1])
            chk(abs(still[k] - want) < 1.5e-3,
                f"lr still_+{k+1} != u0 - cumulative late: {c}/{m} {still[k]} vs {want:.4f}")
        # the two coherence identities must hold at EVERY quantile, not only the median
        for lab in ("median", "lo50", "hi50", "lo90", "hi90"):
            s = [lr[(c, m, "still_unreported_fraction", f"+{k}")][lab] for k in range(1, 5)]
            la = [lr[(c, m, "late_report_fraction", f"+{k}")][lab] for k in range(1, 5)]
            uu = lr[(c, m, "unreported_this_week", "0")][lab]
            chk(all(s[i] >= s[i + 1] - 1e-9 for i in range(3)),
                f"still_unreported not non-increasing at {lab}: {c}/{m} {s}")
            chk(abs(uu - (sum(la) + s[3])) < 1.5e-3,
                f"identity u0 = sum(late)+still_+4 fails at {lab}: {c}/{m} "
                f"{uu} vs {sum(la)+s[3]:.4f}")
            for k in range(4):
                chk(abs(s[k] - (uu - sum(la[:k + 1]))) < 1.5e-3,
                    f"still_+{k+1} != u0 - cum(late) at {lab}: {c}/{m}")
            chk(s[0] <= uu + 1e-9,
                f"still_unreported_+1 > unreported_this_week at {lab}: {c}/{m}")
            perm = ur[(c, m, "underreporting_rate")][lab]
            chk(s[3] >= perm - 1.5e-3,
                f"still_unreported_+4 < underreporting_rate at {lab}: {c}/{m} "
                f"{s[3]} < {perm}")
            chk(uu >= perm - 1.5e-3,
                f"unreported_this_week < underreporting_rate at {lab}: {c}/{m}")
            chk(uu < 1.0 and s[3] < 1.0, f"fraction reaches 1.0 at {lab}: {c}/{m}")
        chk(lr[(c, m, "unreported_this_week", "0")]["hi90"] -
            lr[(c, m, "unreported_this_week", "0")]["lo90"] > 0.10,
            f"lr interval too narrow: {c}/{m}")

# ---------------------------------------------------------------- shared frame identity
tuples = {}
for sub, hk in (("numbers", "horizon_date"), ("turning_points", "horizon_date"),
                ("spread", "horizon_date")):
    _h, rr = read(sub)
    tuples[sub] = {(r["forecast_date"], r["anchor_date"], r["days_from_anchor"],
                    r["horizon"], r[hk]) for r in rr}
chk(tuples["numbers"] == tuples["turning_points"] == tuples["spread"],
    "shared-frame tuples differ across numbers / turning_points / spread")
chk(tuples["numbers"] == {(FD, AD, "7", "+1", "2026-09-06"), (FD, AD, "14", "+2", "2026-09-13"),
                          (FD, AD, "21", "+3", "2026-09-20"), (FD, AD, "28", "+4", "2026-09-27")},
    f"unexpected shared-frame tuples: {sorted(tuples['numbers'])}")

if fails:
    print("VALIDATION FAILED:")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("VALIDATION: all checks passed")
