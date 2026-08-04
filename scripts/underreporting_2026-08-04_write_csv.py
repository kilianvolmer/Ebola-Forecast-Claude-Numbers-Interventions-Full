"""Write forecasts/underreporting/2026-08-04_full.csv and run the full self-check."""
import csv
import os

FORECAST_DATE = "2026-08-04"
OUT = ("/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full/"
       f"forecasts/underreporting/{FORECAST_DATE}_full.csv")
HEADER = ["forecast_date", "anchor_date", "country", "metric", "quantity",
          "median", "lo50", "hi50", "lo90", "hi90"]

# reporting-rate quantiles from scratchpad/underreporting_mc.py  (lo90, lo50, median, hi50, hi90)
RR = {
    ("DRC", "2026-08-02", "cases"):  (0.5089, 0.5983, 0.6590, 0.7173, 0.7938),
    ("DRC", "2026-08-02", "deaths"): (0.6567, 0.7536, 0.8091, 0.8549, 0.9056),
    ("Uganda", "2026-08-01", "cases"):  (0.7985, 0.8683, 0.9055, 0.9320, 0.9538),
    ("Uganda", "2026-08-01", "deaths"): (0.5511, 0.6160, 0.6515, 0.6848, 0.7694),
}

rows = []
for (country, anchor, metric), (lo90, lo50, med, hi50, hi90) in RR.items():
    # round the reporting rate FIRST, then derive the two transforms from the rounded
    # values so the three published rows are exactly coherent.
    r = {k: round(v, 3) for k, v in
         zip(("lo90", "lo50", "median", "hi50", "hi90"), (lo90, lo50, med, hi50, hi90))}
    rows.append([FORECAST_DATE, anchor, country, metric, "reporting_rate",
                 f"{r['median']:.3f}", f"{r['lo50']:.3f}", f"{r['hi50']:.3f}",
                 f"{r['lo90']:.3f}", f"{r['hi90']:.3f}"])
    # underreporting_rate = 1 - r  (monotone decreasing -> tails flip)
    rows.append([FORECAST_DATE, anchor, country, metric, "underreporting_rate",
                 f"{1-r['median']:.3f}", f"{1-r['hi50']:.3f}", f"{1-r['lo50']:.3f}",
                 f"{1-r['hi90']:.3f}", f"{1-r['lo90']:.3f}"])
    # underreporting_factor = 1/r  (monotone decreasing -> tails flip)
    rows.append([FORECAST_DATE, anchor, country, metric, "underreporting_factor",
                 f"{1/r['median']:.2f}", f"{1/r['hi50']:.2f}", f"{1/r['lo50']:.2f}",
                 f"{1/r['hi90']:.2f}", f"{1/r['lo90']:.2f}"])

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(HEADER)
    w.writerows(rows)
print(f"wrote {OUT}  ({len(rows)} data rows)")

# ============================================================= SELF-CHECK
print("\n--- SELF-CHECK -------------------------------------------------")
with open(OUT) as f:
    rd = list(csv.DictReader(f))
    hdr = list(csv.reader(open(OUT)))[0]

ok = True


def chk(cond, msg):
    global ok
    print(("  PASS  " if cond else "  FAIL  ") + msg)
    ok = ok and bool(cond)


chk(hdr == HEADER, f"header matches spec: {','.join(hdr)}")
chk(len(rd) == 12, f"row count = {len(rd)} (2 countries x 2 metrics x 3 quantities)")

countries = sorted({r["country"] for r in rd})
for c in countries:
    chk(sum(r["country"] == c for r in rd) == 6, f"{c}: 6 rows")
chk(all(r["metric"] in ("cases", "deaths") for r in rd), "metric in {cases,deaths}")
chk(all(r["quantity"] in ("reporting_rate", "underreporting_rate", "underreporting_factor")
        for r in rd), "quantity vocabulary correct")
chk(all(r["forecast_date"] == FORECAST_DATE for r in rd),
    f"forecast_date == {FORECAST_DATE} on every row")
chk(not any(k in hdr for k in ("horizon", "days_from_anchor")),
    "no horizon / days_from_anchor columns")

COLS = ["lo90", "lo50", "median", "hi50", "hi90"]
for r in rd:
    tag = f"{r['country']}/{r['metric']}/{r['quantity']}"
    v = [float(r[c]) for c in COLS]
    chk(all(v[i] <= v[i + 1] + 1e-12 for i in range(4)),
        f"{tag}: ordering lo90<=lo50<=median<=hi50<=hi90 {v}")
    if r["quantity"] == "reporting_rate":
        chk(all(0 < x <= 1 for x in v), f"{tag}: all in (0,1]")
        chk(max(v) < 1.0, f"{tag}: no value equals 1.0 (perfect ascertainment not claimed)")
    elif r["quantity"] == "underreporting_rate":
        chk(all(0 <= x < 1 for x in v), f"{tag}: all in [0,1)")
    else:
        chk(all(x >= 1 for x in v), f"{tag}: all >= 1")

# cross-quantity coherence per (country, metric)
for c in countries:
    for m in ("cases", "deaths"):
        g = {r["quantity"]: r for r in rd if r["country"] == c and r["metric"] == m}
        rr, ur, uf = g["reporting_rate"], g["underreporting_rate"], g["underreporting_factor"]
        for a, b in (("median", "median"), ("lo50", "hi50"), ("hi50", "lo50"),
                     ("lo90", "hi90"), ("hi90", "lo90")):
            x = float(rr[a])
            chk(abs((1 - x) - float(ur[b])) < 5e-4,
                f"{c}/{m}: 1-reporting_rate[{a}]={1-x:.3f} == underreporting_rate[{b}]"
                f"={float(ur[b]):.3f}")
            chk(abs((1 / x) - float(uf[b])) < 5e-3,
                f"{c}/{m}: 1/reporting_rate[{a}]={1/x:.2f} == underreporting_factor[{b}]"
                f"={float(uf[b]):.2f}")
        chk(rr["anchor_date"] == ur["anchor_date"] == uf["anchor_date"],
            f"{c}/{m}: consistent anchor_date {rr['anchor_date']}")

# metric differentiation
for c in countries:
    pc = float(next(r["median"] for r in rd
                    if r["country"] == c and r["metric"] == "cases"
                    and r["quantity"] == "reporting_rate"))
    pd_ = float(next(r["median"] for r in rd
                     if r["country"] == c and r["metric"] == "deaths"
                     and r["quantity"] == "reporting_rate"))
    chk(abs(pc - pd_) > 0.02,
        f"{c}: case ({pc:.3f}) and death ({pd_:.3f}) reporting rates differ materially")

print("\n  RESULT: " + ("ALL CHECKS PASS" if ok else "*** FAILURES PRESENT ***"))

print("\n--- factors for the report ---")
for c, a in (("DRC", "2026-08-02"), ("Uganda", "2026-08-01")):
    for m in ("cases", "deaths"):
        g = next(r for r in rd if r["country"] == c and r["metric"] == m
                 and r["quantity"] == "underreporting_factor")
        rrg = next(r for r in rd if r["country"] == c and r["metric"] == m
                   and r["quantity"] == "reporting_rate")
        print(f"  {c:<7} {m:<7} anchor {a}  factor {g['median']}x "
              f"(90% {g['lo90']}-{g['hi90']})   reporting_rate {rrg['median']} "
              f"(90% {rrg['lo90']}-{rrg['hi90']})")
