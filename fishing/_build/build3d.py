"""3D view data for one or more river reaches (run on GitHub by .github/workflows/kype-3d.yml).
For each reach writes data/3d/<id>.json:
  pts   river points about every 80 m, in map order: [lat, lng, elevation ft, miles from start]
  hz    for each point, the skyline height (degrees x10) every 5 degrees of compass bearing, from the elevation model;
        the app compares it with the sun's position to tell sun from canyon shade (trees are not included)
  fix   elevation tiles (z/x/y) that contain corrupted pixels, repaired in the browser
  pois  named places near the river (USFS recreation sites, OpenStreetMap): campgrounds, picnic areas, tunnels, dam...
Elevation: AWS Terrain Tiles (USGS 3DEP in the US)."""
import io, json, math, os, sys, time, urllib.parse, urllib.request
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'data')
UA = {'User-Agent': 'Kype fishing map (github.com/isaiahroeber/isaiahroeber.github.io)'}
Z = 14; N = 2 ** Z
def get(url, data=None, timeout=90, tries=3):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=timeout).read()
        except Exception as e: err = e; time.sleep(4 * (i + 1))
    raise err
def px(lat, lng):
    s = math.sin(math.radians(lat))
    return (lng + 180) / 360 * N * 256, (.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * N * 256
def despike(G):
    """The public tiles have a few corrupted pixels (false towers). A pixel far above or below the ground 5 pixels away
    on all four sides is not real terrain: replace it with the average of those four. 3d.html does the same."""
    H, W = G.shape; y, x = np.mgrid[0:H, 0:W]; q = np.stack([G[y, np.maximum(x - 5, 0)], G[y, np.minimum(x + 5, W - 1)], G[np.maximum(y - 5, 0), x], G[np.minimum(y + 5, H - 1), x]])
    d = G - q; bad = (d > 45).all(0) | (d < -45).all(0); out = G.copy(); out[bad] = q.mean(0)[bad]
    return out, bad
def bad_tiles(pts):
    global Z, N
    z0, res = Z, []
    for z in (13, 14):
        Z, N = z, 2 ** z; tiles.clear(); G, ox, oy = dem(pts, 4); ys, xs = np.where(despike(G)[1])
        res += sorted({f'{z}/{(x + ox) // 256}/{(y + oy) // 256}' for x, y in zip(xs.tolist(), ys.tolist())})
    Z, N = z0, 2 ** z0; tiles.clear()
    return res
def km(a, b): return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians(a[0])))
tiles = {}
def tile(x, y):
    if (x, y) not in tiles:
        a = np.asarray(Image.open(io.BytesIO(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'))).convert('RGB')).astype(np.float32)
        tiles[(x, y)] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return tiles[(x, y)]
def dem(pts, buf_km):
    la = [p[0] for p in pts]; lo = [p[1] for p in pts]; dy = buf_km / 111.2; dx = dy / math.cos(math.radians(la[0]))
    x0, y0 = px(max(la) + dy, min(lo) - dx); x1, y1 = px(min(la) - dy, max(lo) + dx)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    print('tiles', (tx1 - tx0 + 1) * (ty1 - ty0 + 1), flush=True)
    G = np.vstack([np.hstack([tile(x, y) for x in range(tx0, tx1 + 1)]) for y in range(ty0, ty1 + 1)])
    return G, tx0 * 256, ty0 * 256
def resample(geo, step=.08):
    out = [(geo[0][0], geo[0][1], 0.)]; d = 0; nxt = step
    for a, b in zip(geo, geo[1:]):
        L = km(a, b)
        while L > 0 and d + L >= nxt:
            t = (nxt - d) / L; out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, nxt)); nxt += step
        d += L
    return out
def pois(pts, old=None):
    la = [p[0] for p in pts]; lo = [p[1] for p in pts]; b = (min(la) - .01, min(lo) - .012, max(la) + .01, max(lo) + .012)
    out = []; near = lambda ll: min(range(len(pts)), key=lambda i: km(ll, pts[i]))
    def add(n, k, ll, src):
        i = near(ll); d = km(ll, pts[i])
        key = lambda x: ''.join(c for c in x.lower() if c.isalpha())[:5]
        if d > .45 or k in ('intermediate parent group', 'scenic driving'): return
        # the same place often appears in both sources (and spelled differently): keep the first, USFS
        if k not in ('toilets', 'parking', 'tunnel', 'bridge') and any(key(o['n']) == key(n) and abs(o['i'] - i) < 12 for o in out): return
        out.append({'n': n, 'k': k, 'll': [round(ll[0], 5), round(ll[1], 5)], 'i': i, 'd': round(d * 1000), 'src': src})
    try:
        q = urllib.parse.urlencode({'where': '1=1', 'geometry': f'{b[1]},{b[0]},{b[3]},{b[2]}', 'geometryType': 'esriGeometryEnvelope', 'inSR': 4326, 'outSR': 4326, 'outFields': '*', 'returnGeometry': 'true', 'f': 'json'})
        for f in json.loads(get('https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_RecreationOpportunities_01/MapServer/0/query?' + q)).get('features', []):
            a = {k.upper(): v for k, v in f['attributes'].items()}; g = f.get('geometry') or {}
            print('usfs', a.get('RECAREANAME'), a.get('MARKERACTIVITY'), g)
            if g.get('y') and a.get('RECAREANAME'): add(a['RECAREANAME'].strip(), (a.get('MARKERACTIVITY') or 'site').lower(), (g['y'], g['x']), 'USFS')
    except Exception as e:
        print('usfs failed', e)
        if old: return old   # keep the fuller list from an earlier run
    bb = ','.join(f'{v:.5f}' for v in b)
    q = f'[out:json][timeout:80];(way["highway"]["tunnel"]({bb});nwr["tourism"]["name"]({bb});nwr["amenity"~"toilets|parking"]({bb});nwr["leisure"~"picnic|fishing|slipway"]({bb});way["waterway"="dam"]({bb});node["natural"="peak"]["name"]({bb});way["bridge"]["highway"]({bb}););out center tags;'
    for host in ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'):
        try: els = json.loads(get(host, urllib.parse.urlencode({'data': q}).encode(), tries=2))['elements']; break
        except Exception as e: print(host, 'failed', e); els = []
    for e in els:
        t = e.get('tags', {}); c = e.get('center') or e; ll = (c['lat'], c['lon'])
        k = 'tunnel' if t.get('tunnel') else 'bridge' if t.get('bridge') else 'dam' if t.get('waterway') == 'dam' else t.get('natural') or t.get('tourism') or t.get('amenity') or t.get('leisure')
        n = t.get('name') if k not in ('tunnel', 'bridge') else k.title()
        if k in ('toilets', 'parking'): n = n or k.title()
        print('osm', k, t.get('name'), ll)
        if n: add(n, k, ll, 'OSM')
    return sorted(out, key=lambda o: o['i'])
def build(w):
    P = resample(w['geo']); fix = bad_tiles(P); print('tiles with bad pixels', fix); G, ox, oy = dem(P, 7); G = despike(G)[0]; H, W = G.shape
    def elev(X, Y):
        X = np.clip(X - .5, 0, W - 2); Y = np.clip(Y - .5, 0, H - 2); xi = X.astype(int); yi = Y.astype(int); fx = X - xi; fy = Y - yi
        return (G[yi, xi] * (1 - fx) + G[yi, xi + 1] * fx) * (1 - fy) + (G[yi + 1, xi] * (1 - fx) + G[yi + 1, xi + 1] * fx) * fy
    mpp = 40075016.7 * math.cos(math.radians(P[0][0])) / (N * 256)
    dist = np.concatenate([np.arange(12, 400, 6), np.arange(400, 2000, 12), np.arange(2000, 7000, 30)]).astype(np.float64)
    xy = np.array([px(p[0], p[1]) for p in P]) - [ox, oy]
    # lowest ground within 15 m of the mapped line is the water; keep it falling downstream
    e = np.array([min(float(elev(np.array([x + dx]), np.array([y + dy]))[0]) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)) for x, y in xy])
    e = np.minimum.accumulate(e) if e[0] > e[-1] else np.minimum.accumulate(e[::-1])[::-1]
    hz = []
    for (x, y), z0 in zip(xy, e):
        row = []
        for az in range(0, 360, 5):
            r = math.radians(az); h = elev(x + math.sin(r) * dist / mpp, y - math.cos(r) * dist / mpp)
            row.append(max(0, round(float(np.degrees(np.arctan2(h - z0 - 1.5 - dist ** 2 / 12742000 * .87, dist)).max()) * 10)))
        hz.append(row)
    f = os.path.join(DATA, '3d', w['id'] + '.json'); old = json.load(open(f))['pois'] if os.path.exists(f) else None
    out = {'id': w['id'], 'name': w['name'], 'pts': [[round(p[0], 5), round(p[1], 5), round(float(z) * 3.28084), round(p[2] * .621371, 2)] for p, z in zip(P, e)], 'hz': hz, 'fix': fix, 'pois': pois(P, old)}
    os.makedirs(os.path.join(DATA, '3d'), exist_ok=True)
    json.dump(out, open(os.path.join(DATA, '3d', w['id'] + '.json'), 'w'), separators=(',', ':'))
    print(w['id'], len(P), 'pts', out['pts'][0], out['pts'][-1], 'pois', len(out['pois']), 'mean wall', np.mean(hz) / 10)
if __name__ == '__main__':
    W = {w['id']: w for w in json.load(open(os.path.join(DATA, 'waters.json')))}
    for i in sys.argv[1:]: build(W[i])
