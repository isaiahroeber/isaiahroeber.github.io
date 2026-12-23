"""Daily data refresh for Kype, run by GitHub Actions (.github/workflows/kype-data.yml).

Writes, next to the other data files:
  data/wx.json        past 7 days + next 4 days of weather at every water (Open-Meteo), used for the
                      weather strip and the water-temperature estimate
  data/snow.json      snowpack near every water from NRCS SNOTEL (snow water equivalent vs. median)
  data/stocking.json  CPW's weekly trout stocking report, plus this year's plants in Utah, Idaho and Montana lakes
  data/update_status.json  what worked and what failed on the last run
Each part is independent: if one source fails, its old file is kept.
Standard library only.
"""
import datetime as dt, html, json, math, os, re, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
UA = {'User-Agent': 'Kype fishing map (github.com/isaiahroeber/isaiahroeber.github.io)'}
TZ = dt.timezone(dt.timedelta(hours=-7))
today = dt.datetime.now(TZ).date()
STATES = [x for x in ('wy', 'ut', 'id', 'mt') if os.path.exists(os.path.join(DATA, x, 'waters.json'))]
status = {'run': dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), 'parts': {}}


def get(url, tries=3, timeout=60):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:  # retry transient errors
            err = e; time.sleep(3 * (i + 1))
    raise err


def save(name, obj):
    tmp = os.path.join(DATA, name + '.tmp')
    with open(tmp, 'w') as f: json.dump(obj, f, separators=(',', ':'))
    os.replace(tmp, os.path.join(DATA, name))


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def points():
    pts = {}
    for d in [DATA] + [os.path.join(DATA, x) for x in STATES]:          # Colorado, then the others
        if not os.path.exists(os.path.join(d, 'waters.json')): continue
        for w in json.load(open(os.path.join(d, 'waters.json'))):
            g = w['geo']; pts[w['id']] = g[len(g) // 2]
        for l in json.load(open(os.path.join(d, 'lakes.json'))):
            p = l.get('c') or l.get('ll')
            if p: pts[l['id']] = p
    return pts


def weather(pts):
    ids = list(pts); out = {}; dates = None
    for i in range(0, len(ids), 80):
        chunk = ids[i:i + 80]
        q = urllib.parse.urlencode({
            'latitude': ','.join(f'{pts[k][0]:.4f}' for k in chunk), 'longitude': ','.join(f'{pts[k][1]:.4f}' for k in chunk),
            'daily': 'temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,snowfall_sum,wind_speed_10m_max,wind_gusts_10m_max,weather_code',
            'past_days': 7, 'forecast_days': 4, 'timezone': 'America/Denver',
            'temperature_unit': 'fahrenheit', 'wind_speed_unit': 'mph', 'precipitation_unit': 'inch'})
        res = json.loads(get('https://api.open-meteo.com/v1/forecast?' + q))
        if isinstance(res, dict): res = [res]
        for k, r in zip(chunk, res):
            d = r['daily']; dates = d['time']
            out[k] = {'el': round(r.get('elevation') or 0), 'tx': d['temperature_2m_max'], 'tn': d['temperature_2m_min'],
                      'pp': d['precipitation_probability_max'], 'pr': d['precipitation_sum'], 'sn': d['snowfall_sum'],
                      'ws': d['wind_speed_10m_max'], 'wg': d['wind_gusts_10m_max'], 'wc': d['weather_code']}
        time.sleep(9)          # Open-Meteo allows 600 places a minute
    save('wx.json', {'updated': status['run'], 'dates': dates, 'w': out})
    return len(out)


def snow(pts):
    base = 'https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/'
    st = json.loads(get(base + 'stations?' + urllib.parse.urlencode({'stationTriplets': '*:CO:SNTL,*:WY:SNTL,*:MT:SNTL,*:ID:SNTL,*:UT:SNTL', 'activeOnly': 'true', 'returnForecastPointMetadata': 'false', 'returnReservoirMetadata': 'false', 'returnStationElements': 'false'})))
    meta = {s['stationTriplet']: s for s in st if s.get('latitude') and s.get('longitude')}
    trip = list(meta)
    vals = {}
    for i in range(0, len(trip), 60):
        q = urllib.parse.urlencode({'stationTriplets': ','.join(trip[i:i + 60]), 'elements': 'WTEQ', 'duration': 'DAILY',
                                    'beginDate': str(today - dt.timedelta(days=8)), 'endDate': str(today), 'centralTendencyType': 'MEDIAN'})
        for s in json.loads(get(base + 'data?' + q)):
            for el in s.get('data', []):
                v = [x for x in el.get('values', []) if x.get('value') is not None]
                if not v: continue
                tc = el.get('timingCentralTendencies') or {}
                vals[s['stationTriplet']] = {'v': v[-1]['value'], 'm': v[-1].get('median'), 'd': v[-1]['date'],
                                             'v7': v[0]['value'], 'peak': tc.get('medianPeak'), 'melt': tc.get('medianMeltout')}
        time.sleep(1)
    out = {}
    for k, p in pts.items():
        near = sorted(((km(p, (meta[t]['latitude'], meta[t]['longitude'])), t) for t in vals), key=lambda x: x[0])[:3]
        near = [(d, t) for d, t in near if d < 70]
        if not near: continue
        wts = [1 / max(d, 5) for d, _ in near]
        sv = sum(w * vals[t]['v'] for w, (d, t) in zip(wts, near)) / sum(wts)
        ms = [(w, vals[t]['m']) for w, (d, t) in zip(wts, near) if vals[t]['m']]
        sm = sum(w * m for w, m in ms) / sum(w for w, _ in ms) if ms else None
        s7 = sum(w * vals[t]['v7'] for w, (d, t) in zip(wts, near)) / sum(wts)
        pk = [vals[t]['peak'] for _, t in near if vals[t]['peak']]
        mo = [vals[t]['melt'] for _, t in near if vals[t]['melt']]
        out[k] = {'swe': round(sv, 1), 'med': round(sm, 1) if sm is not None else None,
                  'pct': round(100 * sv / sm) if sm else None, 'd7': round(sv - s7, 1),
                  'peak': pk[0] if pk else None, 'melt': mo[0] if mo else None,
                  'st': [meta[t].get('name', t) for _, t in near], 'km': round(near[0][0])}
    save('snow.json', {'updated': status['run'], 'date': str(today), 'w': out})
    return len(out)


def stocking():
    page = get('https://cpw.state.co.us/fish-stocking-report')
    items = []
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>', page, re.S | re.I):
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S | re.I)
        if len(cells) < 3: continue
        # each cell repeats its column name in a hidden span for small screens: drop it
        cells = [re.sub(r'<span aria-hidden="true">.*?</span>', ' ', c, flags=re.S) for c in cells]
        txt = [html.unescape(re.sub(r'<[^>]+>', ' ', c)).strip() for c in cells]
        txt = [re.sub(r'\s+', ' ', t) for t in txt]
        m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{4})', txt[2]) or re.match(r'(\d{4})-(\d{2})-(\d{2})', txt[2])
        if not m or not txt[0] or txt[0].lower().startswith('body of water'): continue
        if len(m.group(1)) == 4: d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        else: d = dt.date(int(m.group(3)), int(m.group(1)), int(m.group(2)))
        link = re.search(r'href="([^"]+)"', cells[3] if len(cells) > 3 else '')
        items.append({'name': txt[0], 'region': txt[1].lower(), 'date': str(d), 'link': html.unescape(link.group(1)) if link else None})
    if not items:
        i = page.find('Body of Water')
        raise RuntimeError(f'no rows found in the CPW stocking table (page {len(page)} chars; near header: ' + re.sub(r'\s+', ' ', page[max(0, i - 200):i + 1500] if i >= 0 else page[:1500]) + ')')
    old = oldstock()
    save('stocking.json', {**old, 'updated': status['run'], 'source': 'https://cpw.state.co.us/fish-stocking-report', 'items': items})
    return len(items)


def oldstock():
    try: return json.load(open(os.path.join(DATA, 'stocking.json')))
    except Exception: return {}


def nice(s):
    s = re.sub(r'\s*-\s*(Triploid|Diploid|Sterile|Unspecified|Fall).*$', '', (s or 'Trout').strip()).lower()
    m = re.match(r'(\w+) trout\s*-\s*([\w ]+)$', s)
    if m: s = f'{m.group(2)} {m.group(1)}'
    s = {'cutthroat': 'cutthroat trout', 'rainbow': 'rainbow trout', 'tiger': 'tiger trout', 'tiger muskellunge': 'tiger muskie', 'tiger muskie (northern x muskie)': 'tiger muskie', 'henrys lake cutthroat': 'Henrys Lake cutthroat', 'rainbow x cutthroat trout': 'cutbow', 'cutbow - cutthroat x rainbow trout': 'cutbow', 'splake': 'splake', 'grayling arctic': 'arctic grayling', 'muskie tiger': 'tiger muskie', 'bass largemouth': 'largemouth bass', 'bass smallmouth': 'smallmouth bass', 'crappie black': 'black crappie', 'sunfish bluegill': 'bluegill', 'perch yellow': 'yellow perch', 'cutbow ctbl*rtwv': 'cutbow'}.get(s, s)
    return s[:1].upper() + s[1:]


def rows_ut():
    out = []
    for y in {today.year, (today - dt.timedelta(days=120)).year}:
        page = get(f'https://dwrapps.utah.gov/fishstocking/FishAjax?y={y}&sort=watername&sortorder=ASC&sortspecific=&whichSpecific=')
        for t in re.findall(r'<tr[^>]*>(.*?)</tr>', page, re.S):
            c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', t, re.S)]
            m = len(c) >= 6 and re.match(r'(\d\d)/(\d\d)/(\d{4})', c[5])
            if m: out.append((c[0], f'{m.group(3)}-{m.group(1)}-{m.group(2)}', nice(c[2]), c[4]))
    return out


def rows_id():
    out = []; off = 0; stop = str(today - dt.timedelta(days=400))
    while off < 12000:
        r = json.loads(get(f'https://idfg.idaho.gov/ifwis/fishingplanner/api/2.0/stocking/?limit=500&offset={off}'))['rows']; off += 500
        for x in r:
            m, d, y = x['stocked'].split('/'); n = re.search(r'\((\d+)-(\d+) inches\)', x['len'] or ''); n1 = re.search(r'\((\d+)\+ inches\)', x['len'] or '')
            out.append((x['id'], f'{y}-{m}-{d}', nice(x['spp']), str((int(n.group(1)) + int(n.group(2))) / 2) if n else n1.group(1) + '+' if n1 else ''))
        if len(r) < 500 or out[-1][1] < stop: break
        time.sleep(.5)
    return out


def rows_mt():
    out = []
    for x in json.loads(get('https://myfwp.mt.gov/fishMT/plants/plantsearchgrid', timeout=120))['data']:
        try: d = dt.datetime.strptime(x['hpDatePlanted'], '%b %d, %Y').date()
        except Exception: continue
        out.append((x['fwbLlid'], str(d), nice(x['fslName']), x.get('hpFishSize') or ''))
    return out


def stocked(st, rows):
    lakes = json.load(open(os.path.join(DATA, st, 'lakes.json'))); by = {}; k = {}
    for r in rows: k.setdefault(r[0], []).append(r)
    for l in lakes:
        if not l.get('sn') or l['sn'] not in k: continue
        seen = set(); it = []
        for _, d, sp, ln in sorted(k[l['sn']], key=lambda r: r[1], reverse=True):
            if (d, sp) in seen: continue
            seen.add((d, sp)); it.append({'date': d, 'sp': sp, 'len': ln})
        by[l['id']] = it[:6]
    if not by: raise RuntimeError(f'no lakes matched out of {len(rows)} rows')
    o = oldstock(); o.setdefault('by', {})[st.upper()] = by; save('stocking.json', o)
    return len(by)


if __name__ == '__main__':
    pts = points()
    for name, fn in [('weather', lambda: weather(pts)), ('snow', lambda: snow(pts)), ('stocking', stocking)] + [('stocking_' + x, lambda x=x: stocked(x, {'ut': rows_ut, 'id': rows_id, 'mt': rows_mt}[x]())) for x in STATES if x != 'wy']:
        try:
            status['parts'][name] = {'ok': True, 'n': fn()}
        except Exception as e:
            status['parts'][name] = {'ok': False, 'error': f'{type(e).__name__}: {e}'[:2500]}
        print(name, status['parts'][name], flush=True)
    save('update_status.json', status)
