#!/usr/bin/env python3
"""Typical flows and seasons for the Colorado DWR gauges the reaches use, plus medians.json.

Writes (site/data):
  medians.json   - {gauge id: [p50 x 366]} for every USGS stats file, plus "DWR:<abbr>" keys for
                   DWR-only gauges, computed from DWR daily records (approved + provisional)
  gaugeinfo.json - {"DWR:<abbr>": {"season": [months 1-12 that usually report], "last": [date, cfs],
                   "fall": typical late-season baseflow, "years": n}}
"""
import json, os, statistics, urllib.parse, urllib.request, time, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'data')
exec(open(os.path.join(HERE, 'reaches.py')).read())
DWR = 'https://dwr.state.co.us/Rest/GET/api/v2/'


def get(url):
    for i in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'co-fishing-map-build'}), timeout=180).read())
        except Exception as e:
            if i == 3:
                print('  fail', url[:120], e); return {}
            time.sleep(3 + 4 * i)


def doy(d):
    return (dt.date(2024, d.month, d.day) - dt.date(2024, 1, 1)).days  # leap-year index 0..365


ids = set()
for r in R:
    ids.add(r['gauge'])
    e = r.get('est') or {}
    for k in ('ref', 'a', 'b'):
        if e.get(k): ids.add(e[k])
    for g in e.get('refs', []): ids.add(g)
gauges = json.load(open(os.path.join(OUT, 'gauges.json')))

medians = {}
for fn in os.listdir(os.path.join(OUT, 'stats')):
    s = json.load(open(os.path.join(OUT, 'stats', fn)))
    medians[fn[:-5]] = [(v[2] if v else None) for v in s['p']]

info = {}
today = dt.date.today()
for g in sorted(i for i in ids if i.startswith('DWR:')):
    ab = g[4:]
    meta = gauges.get(g, {})
    series = {}
    a = get(DWR + 'surfacewater/surfacewatertsday/?' + urllib.parse.urlencode({'format': 'json', 'abbrev': ab, 'min-measDate': '01/01/2006', 'pageSize': 50000}))
    for x in a.get('ResultList', []):
        if x.get('value') is not None and float(x['value']) >= 0:  # DWR uses -999 for missing
            series[x['measDate'][:10]] = float(x['value'])
    b = get(DWR + 'telemetrystations/telemetrytimeseriesday/?' + urllib.parse.urlencode({'format': 'json', 'abbrev': ab, 'parameter': 'DISCHRG', 'startDate': '01/01/2023', 'pageSize': 50000}))
    for x in b.get('ResultList', []):
        if x.get('measValue') is not None and float(x['measValue']) >= 0:
            series.setdefault(x['measDate'][:10], float(x['measValue']))
    if not series:
        print('no history', g); continue
    days = sorted(series)
    yrs = sorted({d[:4] for d in days})
    recent = [y for y in yrs if int(y) >= today.year - 8]
    # months that usually report: >=15 days of data in at least half of recent years
    season = []
    for m in range(1, 13):
        ok = sum(1 for y in recent if sum(1 for d in days if d.startswith(f'{y}-{m:02d}')) >= 15)
        if recent and ok >= len(recent) / 2:
            season.append(m)
    # late-season baseflow: mean of the last 7 readings of each year's Sep-Dec record
    falls = []
    for y in yrs:
        tail = [series[d] for d in days if d.startswith(y) and int(d[5:7]) >= 9]
        if len(tail) >= 7:
            falls.append(statistics.mean(tail[-7:]))
    last = days[-1]
    rec = {'season': season, 'last': [last, round(series[last], 1)], 'years': len(yrs)}
    if falls:
        rec['fall'] = round(statistics.median(falls), 1)
    info[g] = rec
    # DWR-only gauges: day-of-year median with a +/-7 day window, needs >= 4 years
    if not meta.get('usgs') or meta['usgs'] not in medians:
        by = [[] for _ in range(366)]
        for d, v in series.items():
            k = doy(dt.date.fromisoformat(d))
            for o in range(-7, 8):
                by[(k + o) % 366].append((d[:4], v))
        arr = []
        for lst in by:
            ys = {y for y, _ in lst}
            arr.append(round(statistics.median(v for _, v in lst), 1) if len(ys) >= 4 else None)
        if any(v is not None for v in arr):
            medians[g] = arr
    print(f"{g:12s} season {season} last {rec['last']} fall {rec.get('fall')} yrs {len(yrs)} median-Dec18 {medians.get(g, [None]*366)[351] if g in medians else '(usgs)'}")

json.dump(medians, open(os.path.join(OUT, 'medians.json'), 'w'), separators=(',', ':'))
json.dump(info, open(os.path.join(OUT, 'gaugeinfo.json'), 'w'), separators=(',', ':'))
print('medians', len(medians), 'gaugeinfo', len(info))
