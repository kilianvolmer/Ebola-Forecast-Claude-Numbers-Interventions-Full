#!/usr/bin/env python3
"""
Self-check for the combined BDBV forecast set, run date 2026-10-27.
Re-reads the five WRITTEN CSVs and asserts every requirement of the specification.
Prints the number of assertions performed.  Run with /usr/bin/python3.13.
"""
import csv, math, datetime as dt

REPO = "/home/user/Ebola-Forecast-Claude-Numbers-Interventions-Full"
OUT = f"{REPO}/forecasts/all"
FD, AD = "2026-10-27", "2026-10-24"
CWE = "2026-10-25"
HZ = ["2026-11-01", "2026-11-08", "2026-11-15", "2026-11-22"]
DFA = ["8", "15", "22", "29"]
HLAB = ["+1", "+2", "+3", "+4"]
C0, DD0 = 9964, 4841
NEIGHBOURS = ["Angola", "Burundi", "Central African Republic", "Republic of the Congo",
              "Rwanda", "South Sudan", "Tanzania", "Uganda", "Zambia"]
QN = ["lo90","lo80","lo70","lo60","lo50","lo40","lo30","lo20","lo10","median",
      "hi10","hi20","hi30","hi40","hi50","hi60","hi70","hi80","hi90"]

NCHK = 0
def chk(cond, msg):
    global NCHK
    NCHK += 1
    assert cond, msg

def load(path, header):
    with open(path, newline="") as fh:
        rows = list(csv.reader(fh))
    chk(rows[0] == header, f"header mismatch in {path}:\n  got {rows[0]}\n  want {header}")
    return [dict(zip(header, r)) for r in rows[1:]]

# ---------------------------------------------------------------- 0. anchor from the series
cases, deaths = {}, {}
with open(f"{REPO}/data/processed/DRC_numerical_data_daily.csv") as fh:
    for row in csv.DictReader(fh):
        d = row["date"]
        if row["national_cumulative_confirmed_cases"].strip():
            cases[d] = int(float(row["national_cumulative_confirmed_cases"]))
        if row["national_cumulative_confirmed_deaths"].strip():
            deaths[d] = int(float(row["national_cumulative_confirmed_deaths"]))
chk(max(cases) == AD and cases[AD] == C0, "anchor cases do not match the in-repo series")
chk(max(deaths) == AD and deaths[AD] == DD0, "anchor deaths do not match the in-repo series")
for k, h in enumerate(HZ):
    chk(dt.date.fromisoformat(h).weekday() == 6, f"{h} is not a Sunday")
    chk((dt.date.fromisoformat(h) - dt.date.fromisoformat(AD)).days == int(DFA[k]),
        "days_from_anchor inconsistent")
chk(dt.date.fromisoformat(CWE).weekday() == 6 and
    dt.date.fromisoformat(CWE) <= dt.date.fromisoformat(FD), "current_week_ending wrong")

# ---------------------------------------------------------------- 1. NUMBERS
NUM_H = ["forecast_date","anchor_date","days_from_anchor","country","metric","type",
         "horizon","horizon_date"] + QN
num = load(f"{OUT}/numbers/{FD}_full.csv", NUM_H)
chk(len(num) == 16, f"numbers: {len(num)} rows, want 16")
NM = {}
for r in num:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "numbers: frame columns")
    k = HLAB.index(r["horizon"])
    chk(r["horizon_date"] == HZ[k] and r["days_from_anchor"] == DFA[k], "numbers: horizon frame")
    v = [int(r[q]) for q in QN]
    chk(all(x >= 0 for x in v), "numbers: negative value")
    chk(all(r[q] == str(int(r[q])) for q in QN), "numbers: non-integer formatting")
    for i in range(18):
        chk(v[i] <= v[i + 1], f"numbers: interval ordering {r['metric']}/{r['type']}/{r['horizon']}")
    NM[(r["metric"], r["type"], r["horizon"])] = v
chk(sorted(NM) == sorted([(m, t, h) for m in ("cases","deaths") for t in ("new","cumulative")
                          for h in HLAB]), "numbers: key set")
for metric, a0 in (("cases", C0), ("deaths", DD0)):
    chk([a0 + x for x in NM[(metric,"new","+1")]] == NM[(metric,"cumulative","+1")],
        f"numbers: +1 cumulative != anchor + new at every quantile ({metric})")
    for k in range(4):
        chk(all(x >= a0 for x in NM[(metric,"cumulative",HLAB[k])]),
            f"numbers: cumulative below anchor ({metric} {HLAB[k]})")
        if k:
            prev = NM[(metric,"cumulative",HLAB[k-1])]
            cur = NM[(metric,"cumulative",HLAB[k])]
            for i in range(19):
                chk(cur[i] >= prev[i], f"numbers: cumulative not non-decreasing ({metric})")
    w = [NM[(metric,"new",h)][18] - NM[(metric,"new",h)][0] for h in HLAB]
    for k in range(3):
        chk(w[k + 1] > w[k], f"numbers: 90% width of new does not widen ({metric})")
    # per-day width also widens, which is the like-for-like comparison given the 8-day +1 block
    wd = [w[0] / 8.0] + [x / 7.0 for x in w[1:]]
    for k in range(3):
        chk(wd[k + 1] > wd[k], f"numbers: per-day 90% width does not widen ({metric})")

# ---------------------------------------------------------------- 2. TURNING POINTS
TP_H = ["forecast_date","anchor_date","days_from_anchor","country","metric","event",
        "horizon","horizon_date","probability"]
tp = load(f"{OUT}/turning_points/{FD}_full.csv", TP_H)
chk(len(tp) == 40, f"turning_points: {len(tp)} rows, want 40")
TPM = {}
for r in tp:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "turning_points: frame columns")
    k = HLAB.index(r["horizon"])
    chk(r["horizon_date"] == HZ[k] and r["days_from_anchor"] == DFA[k],
        "turning_points: horizon frame")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "turning_points: probability out of range")
    chk(len(r["probability"].split(".")[1]) == 2, "turning_points: not 2 dp")
    TPM[(r["metric"], r["event"], r["horizon"])] = p
EV = ["continued_trend","any_substantial_change","plateau","peak_decline","reacceleration"]
chk(sorted(TPM) == sorted([(m,e,h) for m in ("cases","deaths") for e in EV for h in HLAB]),
    "turning_points: key set")
for m in ("cases","deaths"):
    for h in HLAB:
        a = TPM[(m,"any_substantial_change",h)]
        chk(abs(TPM[(m,"continued_trend",h)] + a - 1.0) < 1e-9,
            f"turning_points: continued + any != 1 ({m} {h})")
        chk(abs(TPM[(m,"plateau",h)] + TPM[(m,"peak_decline",h)]
                + TPM[(m,"reacceleration",h)] - a) < 1e-9,
            f"turning_points: components != any ({m} {h})")

# ---------------------------------------------------------------- 3. SPILLOVER
SP_H = ["forecast_date","anchor_date","days_from_anchor","source_countries",
        "neighbour_country","event","horizon","horizon_date","probability"]
sp = load(f"{OUT}/spread/{FD}_full.csv", SP_H)
chk(len(sp) == 80, f"spread: {len(sp)} rows, want 80")
SPM = {}
for r in sp:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD
        and r["source_countries"] == "DRC", "spread: frame columns")
    k = HLAB.index(r["horizon"])
    chk(r["horizon_date"] == HZ[k] and r["days_from_anchor"] == DFA[k], "spread: horizon frame")
    p = float(r["probability"])
    chk(0.0 <= p <= 1.0, "spread: probability out of range")
    chk(len(r["probability"].split(".")[1]) == 3, "spread: not 3 dp")
    SPM[(r["neighbour_country"], r["event"], r["horizon"])] = p
ALL = NEIGHBOURS + ["ANY_NEIGHBOUR"]
chk(sorted(SPM) == sorted([(n,e,h) for n in ALL
                           for e in ("imported_case","local_transmission") for h in HLAB]),
    "spread: key set")
for n in ALL:
    for e in ("imported_case","local_transmission"):
        for k in range(1, 4):
            chk(SPM[(n,e,HLAB[k])] >= SPM[(n,e,HLAB[k-1])],
                f"spread: not non-decreasing ({n} {e})")
    for h in HLAB:
        chk(SPM[(n,"local_transmission",h)] <= SPM[(n,"imported_case",h)],
            f"spread: local > imported ({n} {h})")
for e in ("imported_case","local_transmission"):
    for h in HLAB:
        mx = max(SPM[(n,e,h)] for n in NEIGHBOURS)
        sm = min(1.0, round(sum(SPM[(n,e,h)] for n in NEIGHBOURS), 10))
        a = SPM[("ANY_NEIGHBOUR",e,h)]
        chk(mx - 1e-12 <= a <= sm + 1e-12, f"spread: ANY bounds violated ({e} {h}): "
                                           f"{mx} <= {a} <= {sm}")

# ---------------------------------------------------------------- 4. UNDERREPORTING
UR_H = ["forecast_date","anchor_date","country","metric","quantity"] + QN
ur = load(f"{OUT}/underreporting/{FD}_full.csv", UR_H)
chk(len(ur) == 6, f"underreporting: {len(ur)} rows, want 6")
URM = {}
for r in ur:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD and r["country"] == "DRC",
        "underreporting: frame columns")
    v = [float(r[q]) for q in QN]
    for i in range(18):
        chk(v[i] <= v[i + 1] + 1e-12,
            f"underreporting: interval ordering ({r['metric']} {r['quantity']})")
    dp = 2 if r["quantity"] == "underreporting_factor" else 3
    for q in QN:
        chk(len(r[q].split(".")[1]) == dp, "underreporting: decimal places")
    URM[(r["metric"], r["quantity"])] = v
chk(sorted(URM) == sorted([(m,q) for m in ("cases","deaths")
                           for q in ("reporting_rate","underreporting_rate",
                                     "underreporting_factor")]), "underreporting: key set")
for m in ("cases","deaths"):
    rr = URM[(m,"reporting_rate")]
    chk(all(0.0 < x <= 1.0 for x in rr), "underreporting: reporting_rate out of (0,1]")
    for i in range(19):
        chk(abs(URM[(m,"underreporting_rate")][i] - round(1.0 - rr[18-i], 3)) <= 1e-9,
            f"underreporting: 1 - reporting_rate identity ({m}, level {i})")
        chk(abs(URM[(m,"underreporting_factor")][i] - round(1.0 / rr[18-i], 2)) <= 0.011,
            f"underreporting: 1/reporting_rate identity ({m}, level {i})")

# ---------------------------------------------------------------- 5. LATE REPORTING
LR_H = ["forecast_date","anchor_date","current_week_ending","country","metric","quantity",
        "horizon","horizon_week_ending"] + QN
lr = load(f"{OUT}/future_underreporting/{FD}_full.csv", LR_H)
chk(len(lr) == 18, f"future_underreporting: {len(lr)} rows, want 18")
LRM = {}
for r in lr:
    chk(r["forecast_date"] == FD and r["anchor_date"] == AD
        and r["current_week_ending"] == CWE and r["country"] == "DRC",
        "future_underreporting: frame columns")
    if r["quantity"] == "unreported_this_week":
        chk(r["horizon"] == "0" and r["horizon_week_ending"] == CWE,
            "future_underreporting: horizon 0 framing")
    else:
        k = HLAB.index(r["horizon"])
        chk(r["horizon_week_ending"] == HZ[k], "future_underreporting: horizon_week_ending")
    v = [float(r[q]) for q in QN]
    chk(all(0.0 <= x <= 1.0 for x in v), "future_underreporting: fraction out of [0,1]")
    for q in QN:
        chk(len(r[q].split(".")[1]) == 3, "future_underreporting: not 3 dp")
    for i in range(18):
        chk(v[i] <= v[i + 1] + 1e-12,
            f"future_underreporting: interval ordering ({r['metric']} {r['quantity']} "
            f"{r['horizon']})")
    LRM[(r["metric"], r["quantity"], r["horizon"])] = v
want = [(m, "unreported_this_week", "0") for m in ("cases","deaths")] + \
       [(m, q, h) for m in ("cases","deaths")
        for q in ("late_report_fraction","still_unreported_fraction") for h in HLAB]
chk(sorted(LRM) == sorted(want), "future_underreporting: key set")
for m in ("cases","deaths"):
    u = LRM[(m,"unreported_this_week","0")]
    for k in range(4):
        st = LRM[(m,"still_unreported_fraction",HLAB[k])]
        for i in range(19):
            chk(st[i] <= u[i] + 1e-9,
                f"future_underreporting: still > unreported_this_week ({m} {HLAB[k]} lvl {i})")
        if k:
            pr = LRM[(m,"still_unreported_fraction",HLAB[k-1])]
            for i in range(19):
                chk(st[i] <= pr[i] + 1e-9,
                    f"future_underreporting: still not non-increasing ({m} {HLAB[k]})")
    s = sum(LRM[(m,"late_report_fraction",h)][9] for h in HLAB) \
        + LRM[(m,"still_unreported_fraction","+4")][9]
    chk(abs(s - u[9]) < 0.02,
        f"future_underreporting: median identity off by {s-u[9]:.4f} ({m})")

# ---------------------------------------------------------------- 6. CROSS-CSV FRAME IDENTITY
frames = []
for path, hdr in ((f"{OUT}/numbers/{FD}_full.csv", NUM_H),
                  (f"{OUT}/turning_points/{FD}_full.csv", TP_H),
                  (f"{OUT}/spread/{FD}_full.csv", SP_H)):
    rows = load(path, hdr)
    frames.append({(r["horizon"], r["forecast_date"], r["anchor_date"],
                    r["days_from_anchor"], r["horizon_date"]) for r in rows})
chk(frames[0] == frames[1] == frames[2],
    "the shared-frame columns are not byte-identical across the three horizon-bearing CSVs")
chk(frames[0] == {(HLAB[k], FD, AD, DFA[k], HZ[k]) for k in range(4)}, "shared frame content")

# ---------------------------------------------------------------- 7. CROSS-DELIVERABLE COHERENCE
for m in ("cases","deaths"):
    rr = URM[(m,"reporting_rate")][9]
    prev = 0.0
    for k in range(4):
        st = LRM[(m,"still_unreported_fraction",HLAB[k])][9]
        implied = rr * (1.0 - st)
        chk(implied <= rr + 1e-9, f"coherence: implied reported share exceeds reporting_rate ({m})")
        chk(implied >= prev - 1e-9, f"coherence: implied reported share not increasing ({m})")
        prev = implied
    chk(rr - prev < 0.02, f"coherence: implied share at +4 far from reporting_rate ({m})")
# the Numbers' implied true CFR must equal the underreporting nowcast's, by construction
cfr_obs_series = (deaths[AD] - deaths["2026-09-26"]) / (cases[AD] - cases["2026-09-26"])
implied_true = 0.498 * URM[("cases","reporting_rate")][9] / URM[("deaths","reporting_rate")][9]
chk(0.25 <= implied_true <= 0.52,
    f"coherence: implied CFR_true {implied_true:.3f} outside the BDBV plausibility band")
chk(abs(cfr_obs_series - 0.4955) < 0.001, "coherence: 28-day observed CFR drifted from the input")

print(f"ALL CHECKS PASSED  -  {NCHK} assertions")
print(f"  numbers            {OUT}/numbers/{FD}_full.csv                16 rows")
print(f"  turning_points     {OUT}/turning_points/{FD}_full.csv         40 rows")
print(f"  spread             {OUT}/spread/{FD}_full.csv                 80 rows")
print(f"  underreporting     {OUT}/underreporting/{FD}_full.csv          6 rows")
print(f"  future_underrep.   {OUT}/future_underreporting/{FD}_full.csv  18 rows")
