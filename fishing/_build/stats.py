"""Fetch USGS day-of-year flow percentiles for every gauge the curated reaches use,
and write gauge metadata (site names, coordinates, drainage areas). Output:
  site/data/stats/<USGS-id>.json  -> {"p":[[p10,p25,p50,p75,p90] x 366], "n": years}
  site/data/gauges.json           -> {id: {name, ll, da, usgs}}
"""
import json, os, time, urllib.request, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'data')
os.makedirs(os.path.join(OUT, 'stats'), exist_ok=True)
exec(open(os.path.join(HERE, 'reaches.py')).read())

def get(url):
    for i in range(4):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'co-fishing-map-build'}), timeout=180).read())
        except Exception as e:
            if i == 3:
                print('  fail', url[:120], e); return None
            time.sleep(3 + 4 * i)

ids = set()
for r in R:
    ids.add(r['gauge'])
    e = r.get('est') or {}
    for k in ('ref', 'a', 'b'):
        if e.get(k): ids.add(e[k])
    for g in e.get('refs', []): ids.add(g)

dwr = {s['abbrev']: s for s in json.load(open(os.path.join(HERE, 'dwr_stations.json')))['ResultList']}
usgs_meta = {f['id']: f for f in json.load(open(os.path.join(HERE, 'usgs_sites.json')))['features']}
gauges = {}
for g in sorted(ids):
    if g.startswith('DWR:'):
        s = dwr.get(g[4:])
        if not s:
            print('missing dwr', g); continue
        u = ('USGS-' + s['usgsStationId']) if s.get('usgsStationId') and s['usgsStationId'].isdigit() and len(s['usgsStationId']) >= 8 else None
        gauges[g] = {'name': s['stationName'].title(), 'll': [s['latitude'], s['longitude']], 'da': s.get('drainArea'), 'usgs': u,
                     'url': s.get('moreInformation')}
    else:
        m = usgs_meta.get(g)
        if not m:
            print('missing usgs', g); continue
        p = m['properties']; c = m['geometry']['coordinates']
        gauges[g] = {'name': p['monitoring_location_name'].title().replace(', Co.', '').replace(', Co', ''), 'll': [round(c[1], 5), round(c[0], 5)],
                     'da': p.get('drainage_area'), 'usgs': g,
                     'url': 'https://waterdata.usgs.gov/monitoring-location/' + g + '/'}
json.dump(gauges, open(os.path.join(OUT, 'gauges.json'), 'w'), separators=(',', ':'))
print('gauges', len(gauges))

done = 0
for g, meta in gauges.items():
    u = meta.get('usgs')
    if not u:
        continue
    fn = os.path.join(OUT, 'stats', u + '.json')
    if os.path.exists(fn):
        done += 1; continue
    d = get('https://api.waterdata.usgs.gov/statistics/v0/observationNormals?' + urllib.parse.urlencode({
        'monitoring_location_id': u, 'parameter_code': '00060', 'computation_type': 'percentile', 'normal_type': 'DOY', 'page_size': 1000}))
    if not d or not d.get('features'):
        print('  no stats', u); continue
    data = d['features'][0]['properties']['data']
    vals = None
    for blk in data:
        if blk.get('parent_statistic_name') == 'Mean' or vals is None:
            vals = blk['values']
    arr = [None] * 366; n = 0
    def doy(s):
        mo, da = map(int, s.split('-'))
        return sum([31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][:mo - 1]) + da - 1
    for v in vals:
        pc = dict(zip(v['percentiles'], v['values']))
        try:
            arr[doy(v['time_of_year'])] = [round(float(pc[k]), 1) for k in ('10', '25', '50', '75', '90')]
        except Exception:
            pass
        n = max(n, v.get('sample_count') or 0)
    json.dump({'p': arr, 'n': n}, open(fn, 'w'), separators=(',', ':'))
    done += 1
    print('  stats', u, n, 'yrs')
print('stats files', done)
