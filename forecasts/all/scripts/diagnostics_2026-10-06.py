#!/usr/bin/env python3
"""
Diagnostics for the combined (all-target) DRC forecast set, run date 2026-10-06.

Everything printed here is derived from in-repository files only:
  data/processed/DRC_numerical_data_daily.csv        national cumulative confirmed cases/deaths
  data/spread-summaries/spread_summary.json          INSP sitrep chain: daily national AND provincial
                                                     confirmations, community-vs-intra-CTE death split
  data/npi-summaries/npi_summary.json                daily national/provincial laboratory throughput
                                                     and test positivity
  data/processed/uganda/*.csv                        Uganda's May-July 2026 episode in this outbreak

No current-outbreak figure is taken from the web or from memory.

Run:  python3 forecasts/all/scripts/diagnostics_2026-10-06.py
"""
import csv, json, math, os, re, datetime
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = lambda *p: os.path.join(ROOT, *p)

FORECAST_DATE = datetime.date(2026, 10, 6)
CUTOFF        = datetime.datetime(2026, 10, 6, 0, 0)

# ----------------------------------------------------------------------------- 1. the series
rows = list(csv.DictReader(open(D('data', 'processed', 'DRC_numerical_data_daily.csv'))))
C, DE = {}, {}
for r in rows:
    dt = datetime.date.fromisoformat(r['date'])
    if dt > FORECAST_DATE:            # information cutoff
        continue
    if r['national_cumulative_confirmed_cases']:
        C[dt] = int(r['national_cumulative_confirmed_cases'])
    if r['national_cumulative_confirmed_deaths']:
        DE[dt] = int(r['national_cumulative_confirmed_deaths'])

ANCHOR = max(set(C) | set(DE))
C0, D0 = C[ANCHOR], DE[ANCHOR]
print('=' * 78)
print('SHARED FRAME')
print('=' * 78)
print(f'forecast_date      {FORECAST_DATE}')
print(f'information cutoff {CUTOFF}Z')
print(f'anchor_date        {ANCHOR}  ({ANCHOR.strftime("%A")})')
print(f'anchor             cases {C0}   deaths {D0}   crude CFR {D0/C0:.5f}')

HORIZ = []
d = FORECAST_DATE + datetime.timedelta(days=1)
while len(HORIZ) < 4:
    if d.weekday() == 6:              # Sunday
        HORIZ.append(d)
    d += datetime.timedelta(days=1)
DFA = [(h - ANCHOR).days for h in HORIZ]
CWE = FORECAST_DATE - datetime.timedelta(days=(FORECAST_DATE.weekday() + 1) % 7)
print(f'horizons           {[str(h) for h in HORIZ]}')
print(f'days_from_anchor   {DFA}')
print(f'current_week_ending{CWE}  ({CWE.strftime("%A")})')
assert [str(h) for h in HORIZ] == ['2026-10-11', '2026-10-18', '2026-10-25', '2026-11-01']
assert DFA == [9, 16, 23, 30]
assert str(CWE) == '2026-10-04'
for k in range(4):
    assert CWE + datetime.timedelta(days=7 * (k + 1)) == HORIZ[k]

def fill(S):
    ds = sorted(S); out = dict(S); cur = ds[0]
    while cur <= ds[-1]:
        if cur not in out:
            lo = max(x for x in ds if x < cur); hi = min(x for x in ds if x > cur)
            out[cur] = S[lo] + (S[hi] - S[lo]) * (cur - lo).days / (hi - lo).days
        cur += datetime.timedelta(days=1)
    return out
Cf, Df = fill(C), fill(DE)
dayC = {d: Cf[d] - Cf[d - datetime.timedelta(days=1)] for d in sorted(Cf)[1:]}
dayD = {d: Df[d] - Df[d - datetime.timedelta(days=1)] for d in sorted(Df)[1:]}

# ----------------------------------------------------------------------------- 2. sitrep chain
sr = [x for x in json.load(open(D('data', 'spread-summaries', 'spread_summary.json')))
      if x['location'] == 'DRC' and x['location_level'] == 'country'][0]['spread_description']
MON = {'May': 5, 'June': 6, 'July': 7, 'August': 8, 'September': 9, 'October': 10}
NUM = {'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10,
       'eleven':11,'twelve':12,'thirteen':13,'fourteen':14,'fifteen':15,'sixteen':16,
       'seventeen':17,'eighteen':18,'nineteen':19,'twenty':20,'no':0}
def num(s):
    if s is None: return None
    s = s.strip().replace(',', '').replace(' ', '').replace('\xa0', '')
    try: return int(s)
    except Exception: return NUM.get(s.lower())

SIT = {}
for p in re.split(r"(?=INSP's situation report N°)", sr):
    m = re.search(r"N°(\d+) for the reporting day of (\d{1,2}) (\w+) 2026", p)
    if not m or m.group(3) not in MON: continue
    date = datetime.date(2026, MON[m.group(3)], int(m.group(2)))
    if date > FORECAST_DATE: continue
    cm = re.search(r'records ([\d,]+) new confirmed cases', p)
    comm = re.search(r'including ([\w\d,]+) community deaths', p)
    ic = (re.search(r'(?:alongside|plus) ([\w\d,]+) (?:intra-CTE confirmed deaths|confirmed deaths in treatment centres)', p)
          or re.search(r'together with ([\w\d,]+) intra-CTE deaths', p)
          or re.search(r'; ([\w\d,]+) further confirmed deaths occurred in treatment centres', p))
    td = re.search(r'\(([\d,]+) confirmed deaths of the day\)|for ([\d,]+) confirmed deaths of the day|giving ([\d,]+) confirmed deaths for the day|giving ([\d,]+) confirmed deaths of the day', p)
    prov = {pm.group(1).replace('Bas Uélé', 'Bas-Uélé').replace('Sud-Ubangi', 'Sud Ubangi'): int(pm.group(2))
            for pm in re.finditer(r'(Ituri|North Kivu|Haut-Uélé|Tshopo|Bas-Uélé|Bas Uélé|South Kivu|Sud Ubangi|Sud-Ubangi) \((\d+)\)', p)}
    SIT[date] = dict(sitrep=int(m.group(1)),
                     cases=num(cm.group(1)) if cm else None,
                     comm=num(comm.group(1)) if comm else None,
                     cte=num(ic.group(1)) if ic else None,
                     deaths=num([g for g in td.groups() if g][0]) if td else None,
                     prov=prov)

# ----------------------------------------------------------------------------- 3. laboratory
lab_rec = [r for r in json.load(open(D('data', 'npi-summaries', 'npi_summary.json')))
           if r['location'] == 'national (DRC)' and 'new samples were analysed' in r['npi_description']][0]
LAB = {}
for p in re.split(r'(?=INSP reported that on |Africa CDC reported that on )', lab_rec['npi_description']):
    m = re.search(r'on (\d{1,2}) (\w+) 2026, ([\d \xa0 ]+) new samples were analysed and ([\w\d \xa0 ]+?) were positive', p)
    if not m or m.group(2) not in MON: continue
    date = datetime.date(2026, MON[m.group(2)], int(m.group(1)))
    if date > FORECAST_DATE: continue
    prov = {}
    for pv in ['Ituri', 'North Kivu', 'Haut-Uele', 'Tshopo', 'Bas-Uele']:
        pm = re.search(r'([\w \xa0 ]{1,14}?)(?:samples )?(?:received and analysed |analysed |)in ' + re.escape(pv)
                       + r' \((?:(\w+) positive|all negative|no positive|none positive|negative)', p)
        if pm: prov[pv] = (num(pm.group(1)), num(pm.group(2)) or 0)
    LAB[date] = dict(samples=num(m.group(3)), pos=num(m.group(4)), prov=prov)

# ----------------------------------------------------------------------------- 4. reconciliations
print()
print('=' * 78)
print('RECONCILIATION 1 - sitrep daily new cases vs CSV cumulative deltas')
print('=' * 78)
mis = 0; n = 0
for d0, v in sorted(SIT.items()):
    if v['cases'] is None or d0 not in dayC: continue
    n += 1
    if abs(dayC[d0] - v['cases']) > 1e-9:
        mis += 1; print(f'  MISMATCH {d0}: CSV {dayC[d0]} vs sitrep {v["cases"]}')
print(f'  checked {n} days, {mis} mismatches')

print()
print('RECONCILIATION 2 - laboratory positives == reported new confirmed cases')
mis2 = 0; n2 = 0
for d0, v in sorted(LAB.items()):
    if d0 not in dayC: continue
    n2 += 1
    if abs(dayC[d0] - v['pos']) > 1e-9:
        mis2 += 1; print(f'  MISMATCH {d0}: CSV {dayC[d0]} vs lab positives {v["pos"]}')
print(f'  checked {n2} days, {mis2} mismatches')

print()
print('RECONCILIATION 3 - death route split (community post-mortem swab + intra-CTE)')
wk = [ANCHOR - datetime.timedelta(days=i) for i in range(6, -1, -1)]
cs = sum(SIT[d0]['comm'] for d0 in wk); ct = sum(SIT[d0]['cte'] for d0 in wk)
print('  anchor week', wk[0], '->', wk[-1])
for d0 in wk:
    print(f'    {d0} cases {SIT[d0]["cases"]:3d}  community {SIT[d0]["comm"]:3d} + intra-CTE {SIT[d0]["cte"]:3d}'
          f' = {SIT[d0]["deaths"]:3d}   (CSV delta {dayD[d0]:.0f})')
    assert SIT[d0]['comm'] + SIT[d0]['cte'] == SIT[d0]['deaths']
wkD = Df[ANCHOR] - Df[ANCHOR - datetime.timedelta(days=7)]
print(f'  community {cs} + intra-CTE {ct} = {cs+ct}   CSV week delta {wkD:.0f}')
assert cs + ct == wkD
W_SAME = cs / (cs + ct)
PM_SHARE_OF_CASES = cs / (Cf[ANCHOR] - Cf[ANCHOR - datetime.timedelta(days=7)])
print(f'  community share of confirmed deaths W_SAME = {W_SAME:.5f}')
print(f'  community post-mortem deaths as share of new confirmed cases = {PM_SHARE_OF_CASES:.5f}')

print()
print('RECONCILIATION 4 - provincial confirmations sum to the national daily')
mis4 = 0; n4 = 0
for d0, v in sorted(SIT.items()):
    if not v['prov'] or v['cases'] is None: continue
    n4 += 1
    if sum(v['prov'].values()) != v['cases']:
        mis4 += 1; print(f'  MISMATCH {d0}: prov {sum(v["prov"].values())} vs national {v["cases"]}')
print(f'  checked {n4} days, {mis4} mismatches')

# ----------------------------------------------------------------------------- 5. growth
print()
print('=' * 78)
print('CURRENT GROWTH')
print('=' * 78)
print('Fri-aligned complete weeks ending on the anchor day-of-week:')
for k in range(5, -1, -1):
    e = ANCHOR - datetime.timedelta(days=7 * k); s = e - datetime.timedelta(days=7)
    nc, nd = Cf[e] - Cf[s], Df[e] - Df[s]
    print(f'  {s} -> {e}:  cases {nc:7.1f} ({nc/7:6.2f}/d)   deaths {nd:6.1f} ({nd/7:5.2f}/d)   marginal CFR {nd/nc:.4f}')

def fit(series, win):
    xs = np.array([-k for k in range(win)], float)
    ys = np.array([math.log(max(series[ANCHOR - datetime.timedelta(days=k)], 0.5)) for k in range(win)])
    sx, sy = xs.mean(), ys.mean()
    b = ((xs - sx) * (ys - sy)).sum() / ((xs - sx) ** 2).sum(); a = sy - b * sx
    res = ys - (a + b * xs); s2 = (res ** 2).sum() / (len(xs) - 2)
    return b, math.sqrt(s2 / ((xs - sx) ** 2).sum())

GI_MEAN, GI_SD = 15.3, 9.3                       # WHO Ebola Response Team, NEJM 2014
SHAPE, RATE = (GI_MEAN / GI_SD) ** 2, GI_MEAN / GI_SD ** 2
def Rt(r):                                        # Wallinga & Lipsitch 2007, R = 1/M(-r)
    v = 1 + r / RATE
    return v ** SHAPE if v > 0 else float('nan')

print()
print('log-linear least squares on log daily reported incidence, ending at the anchor:')
print('  win |   r_cases     s.e.    x/wk    Rt |   r_deaths    s.e.    x/wk    Rt')
FITS = {}
for w in [7, 10, 12, 14, 17, 21, 28, 35, 42]:
    bc, sc = fit(dayC, w); bd, sd = fit(dayD, w)
    FITS[w] = (bc, sc, bd, sd)
    print(f'  {w:3d} | {bc:+.4f}  {sc:.4f}  x{math.exp(7*bc):.3f}  {Rt(bc):.2f} | '
          f'{bd:+.4f}  {sd:.4f}  x{math.exp(7*bd):.3f}  {Rt(bd):.2f}')

w0 = Cf[ANCHOR] - Cf[ANCHOR - datetime.timedelta(days=7)]
w1 = Cf[ANCHOR - datetime.timedelta(days=7)] - Cf[ANCHOR - datetime.timedelta(days=14)]
w2 = Cf[ANCHOR - datetime.timedelta(days=14)] - Cf[ANCHOR - datetime.timedelta(days=21)]
v0 = Df[ANCHOR] - Df[ANCHOR - datetime.timedelta(days=7)]
v1 = Df[ANCHOR - datetime.timedelta(days=7)] - Df[ANCHOR - datetime.timedelta(days=14)]
v2 = Df[ANCHOR - datetime.timedelta(days=14)] - Df[ANCHOR - datetime.timedelta(days=21)]
print()
print(f'  week-on-week cases  {w1:.0f} -> {w0:.0f}  x{w0/w1:.4f}  r={math.log(w0/w1)/7:+.5f}  Rt {Rt(math.log(w0/w1)/7):.2f}')
print(f'  week-on-week deaths {v1:.0f} -> {v0:.0f}  x{v0/v1:.4f}  r={math.log(v0/v1)/7:+.5f}  Rt {Rt(math.log(v0/v1)/7):.2f}')
b2c = (w0 + w1) / (w2 + (Cf[ANCHOR-datetime.timedelta(days=21)] - Cf[ANCHOR-datetime.timedelta(days=28)]))
b2d = (v0 + v1) / (v2 + (Df[ANCHOR-datetime.timedelta(days=21)] - Df[ANCHOR-datetime.timedelta(days=28)]))
print(f'  2-week block cases  x{b2c:.4f} over 14 d -> r={math.log(b2c)/14:+.5f}/d (x{math.exp(7*math.log(b2c)/14):.4f}/wk)')
print(f'  2-week block deaths x{b2d:.4f} over 14 d -> r={math.log(b2d)/14:+.5f}/d (x{math.exp(7*math.log(b2d)/14):.4f}/wk)')

print()
print('day-of-week factors, last 42 days (mean = 1):')
import collections
tc, td_ = collections.defaultdict(list), collections.defaultdict(list)
for k in range(42):
    d0 = ANCHOR - datetime.timedelta(days=k); tc[d0.strftime('%a')].append(dayC[d0]); td_[d0.strftime('%a')].append(dayD[d0])
mc = np.mean([v for L in tc.values() for v in L]); md = np.mean([v for L in td_.values() for v in L])
print('  cases ', {k: round(float(np.mean(v)) / mc, 3) for k, v in tc.items()})
print('  deaths', {k: round(float(np.mean(v)) / md, 3) for k, v in td_.items()})
dowsum = sum(float(np.mean(tc[(ANCHOR - datetime.timedelta(days=k)).strftime('%a')])) / mc for k in range(7))
print(f'  sum of the anchor week\'s seven day-of-week factors = {dowsum:.4f} (7.0 = DOW-balanced week)')

# ----------------------------------------------------------------------------- 6. components
print()
print('=' * 78)
print('COMPOSITION - Ituri vs the extension (everything else)')
print('=' * 78)
ITURI = {}
for d0, v in SIT.items():
    if v['prov'] and 'Ituri' in v['prov']: ITURI[d0] = v['prov']['Ituri']
for d0, v in LAB.items():                        # fills 2026-09-20..09-25 where the sitrep text omits the split
    if d0 not in ITURI and v['prov'].get('Ituri') and v['prov']['Ituri'][1] is not None:
        ITURI[d0] = v['prov']['Ituri'][1]
# the two remaining gaps are filled by the national share of the neighbouring days
for k in range(0, 60):
    d0 = ANCHOR - datetime.timedelta(days=k)
    if d0 not in ITURI and d0 in dayC:
        nb = [ITURI[d0 + datetime.timedelta(days=s)] / dayC[d0 + datetime.timedelta(days=s)]
              for s in (-1, 1) if d0 + datetime.timedelta(days=s) in ITURI]
        if nb: ITURI[d0] = dayC[d0] * float(np.mean(nb))
EXT = {d0: dayC[d0] - ITURI[d0] for d0 in ITURI if d0 in dayC}
print('  Fri-aligned complete weeks (Ituri / extension, per day):')
comp = {}
for k in range(3, -1, -1):
    e = ANCHOR - datetime.timedelta(days=7 * k)
    days = [e - datetime.timedelta(days=i) for i in range(7)]
    I = sum(ITURI[x] for x in days); E = sum(EXT[x] for x in days)
    comp[k] = (I / 7, E / 7)
    print(f'    week ending {e}:  Ituri {I/7:6.2f}/d   extension {E/7:6.2f}/d   total {(I+E)/7:6.2f}/d')
for k in (2, 1):
    print(f'    ratio week(-{k-1}) / week(-{k}):  Ituri x{comp[k-1][0]/comp[k][0]:.4f}   extension x{comp[k-1][1]/comp[k][1]:.4f}')
def cfit(series, win):
    xs = np.array([-k for k in range(win)], float)
    ys = np.array([math.log(max(series[ANCHOR - datetime.timedelta(days=k)], 0.5)) for k in range(win)])
    sx, sy = xs.mean(), ys.mean()
    return ((xs - sx) * (ys - sy)).sum() / ((xs - sx) ** 2).sum()
print('  component log-linear fits ending at the anchor:')
print('    window |  Ituri r/day  |  extension r/day')
for w in [7, 14, 21, 28]:
    print(f'    {w:6d} |   {cfit(ITURI,w):+.4f}     |   {cfit(EXT,w):+.4f}')
print(f'  2-week block: Ituri x{(comp[0][0]+comp[1][0])/(comp[2][0]+comp[3][0]):.4f}/14d '
      f'-> r {math.log((comp[0][0]+comp[1][0])/(comp[2][0]+comp[3][0]))/14:+.5f}/d')
print(f'                extension x{(comp[0][1]+comp[1][1])/(comp[2][1]+comp[3][1]):.4f}/14d '
      f'-> r {math.log((comp[0][1]+comp[1][1])/(comp[2][1]+comp[3][1]))/14:+.5f}/d')

# ----------------------------------------------------------------------------- 7. laboratory control
print()
print('=' * 78)
print('LABORATORY CONTROL - throughput and positivity (Russell et al. 2020 correction)')
print('=' * 78)
labdays = sorted(LAB)
print(f'  laboratory series available {labdays[0]} .. {labdays[-1]} ({len(labdays)} days)')
A = [ANCHOR - datetime.timedelta(days=i) for i in range(6, 11)]        # 2026-09-22..09-26 is partial; use matched blocks
WB = [ANCHOR - datetime.timedelta(days=i) for i in range(0, 5)]        # 2026-09-28..10-02   (5 d)
WA = [ANCHOR - datetime.timedelta(days=i) for i in range(5, 11)]       # 2026-09-22..09-27   (6 d)
def block(days, prov=None):
    s = p = 0
    for d0 in days:
        if prov:
            if prov not in LAB[d0]['prov'] or LAB[d0]['prov'][prov][0] is None: continue
            s += LAB[d0]['prov'][prov][0]; p += LAB[d0]['prov'][prov][1]
        else:
            s += LAB[d0]['samples']; p += LAB[d0]['pos']
    return s / len(days), p / len(days), (p / s if s else float('nan'))
print(f'  window A = {WA[-1]} .. {WA[0]} (6 d);  window B = {WB[-1]} .. {WB[0]} (5 d)')
print('  province      | A samples/d  A pos%  | B samples/d  B pos%  | samples x  positivity x  reported x  adjusted x   r_adj/d')
rows_out = []
for pv in [None, 'Ituri', 'North Kivu', 'Haut-Uele']:
    sa, pa, ra = block(WA, pv); sb, pb, rb = block(WB, pv)
    if sa == 0 or sb == 0: continue
    sx, px, rx = sb / sa, rb / ra, pb / pa
    adj = rx * math.sqrt(px)
    dt_mid = (sum((d0 - ANCHOR).days for d0 in WB) / len(WB)) - (sum((d0 - ANCHOR).days for d0 in WA) / len(WA))
    print(f'  {str(pv or "NATIONAL"):13s} | {sa:10.1f} {100*ra:7.2f}  | {sb:10.1f} {100*rb:7.2f}  |'
          f'  x{sx:.3f}     x{px:.3f}      x{rx:.3f}     x{adj:.3f}   {math.log(adj)/dt_mid:+.4f}')
# complete 7-day window ending at the anchor, vs the 7 days before it (partial laboratory coverage)
s7 = sum(LAB[ANCHOR - datetime.timedelta(days=i)]['samples'] for i in range(7))
p7 = sum(LAB[ANCHOR - datetime.timedelta(days=i)]['pos'] for i in range(7))
print(f'  complete 7 d ending {ANCHOR}: {s7/7:.1f} samples/d, {100*p7/s7:.2f}% positivity, {p7/7:.2f} positives/d')
print('  (the 2026-09-29 run measured 2026-09-20..26 at 414.4 samples/d and 13.58% positivity)')

# ----------------------------------------------------------------------------- 8. ancillary
print()
print('=' * 78)
print('ANCILLARY IN-REPO SIGNALS USED BY 3.3 / 3.4 / 3.5')
print('=' * 78)
ug = list(csv.DictReader(open(D('data', 'processed', 'uganda', 'numerical_data_uganda_cases.csv'))))
last_ug = max(datetime.date.fromisoformat(r['date']) for r in ug if int(r['new_confirmed_cases']) > 0)
print(f'  Uganda: cumulative {ug[-1]["cumulative_confirmed_cases"]} confirmed, last confirmed case {last_ug}, '
      f'silent {(FORECAST_DATE-last_ug).days} days = {(FORECAST_DATE-last_ug).days/7:.3f} weeks')
days_outbreak = (ANCHOR - datetime.date(2026, 5, 14)).days
print(f'  DRC outbreak-to-date mean {C0/days_outbreak:.2f} cases/day over {days_outbreak} days; '
      f'anchor-week rate {w0/7:.2f}/day -> intensity scale x{(w0/7)/(C0/days_outbreak):.4f}')
spread = json.load(open(D('data', 'spread-summaries', 'spread_summary.json')))
for loc in ['North Kivu', 'Haut-Uélé', 'Bas Uélé', 'Sud Ubangi', 'Tshopo', 'Ituri']:
    for r in spread:
        if r['location'] == loc and r['location_level'] == 'province':
            print(f'  province {loc:12s} last confirmed case {r["last_confirmed_case_date"]}  status {r["status"]}')
for loc in ['Dungu', 'Alimbongo', 'Kayna']:
    for r in spread:
        if r['location'] == loc and r['location_level'] == 'health_zone':
            print(f'  health zone {loc:10s} first {r["first_case_date"]}  last {r["last_confirmed_case_date"]}')
NK_cum, HU_cum, BU_cum = 1657, 352, 10           # INSP n°141, reporting day 2026-10-02 (in-repo text)
print(f'  North Kivu cumulative {NK_cum}; to-date mean {NK_cum/days_outbreak:.3f}/d; anchor week '
      f'{sum(SIT[x]["prov"].get("North Kivu",0) for x in wk)/7:.3f}/d -> frontier factor '
      f'x{(sum(SIT[x]["prov"].get("North Kivu",0) for x in wk)/7)/(NK_cum/days_outbreak):.3f}')
north = sum(SIT[x]['prov'].get('Haut-Uélé', 0) + SIT[x]['prov'].get('Bas-Uélé', 0) for x in wk) / 7
print(f'  northern frontier (Haut-Uélé + Bas-Uélé) anchor week {north:.3f}/d; to-date mean '
      f'{(HU_cum+BU_cum)/days_outbreak:.3f}/d -> frontier factor x{north/((HU_cum+BU_cum)/days_outbreak):.3f}')

print()
print('DONE')
