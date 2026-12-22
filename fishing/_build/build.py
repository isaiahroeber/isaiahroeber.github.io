"""Build static data for the Colorado fishing map.
Pulls: river geometry (Esri USA Rivers & Streams / NHD), public land (PAD-US + CPW properties),
CPW special regulations text, CPW fishing spots, Gold Medal lines, USGS day-of-year flow medians.
Usage: python3 build.py [--only id1,id2] [--skip-medians]
"""
import json, math, os, sys, time, re, urllib.parse, urllib.request, html
import xml.etree.ElementTree as ET
import networkx as nx
from shapely.geometry import shape, LineString, Point, MultiLineString, mapping
from shapely.ops import unary_union, transform, linemerge
from shapely.validation import make_valid
from pyproj import Transformer

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'site', 'data')
CACHE = os.path.join(HERE, 'cache')
os.makedirs(OUT, exist_ok=True); os.makedirs(CACHE, exist_ok=True)
exec(open(os.path.join(HERE, 'reaches.py')).read())

to_m = Transformer.from_crs('EPSG:4326', 'EPSG:26913', always_xy=True).transform
to_ll = Transformer.from_crs('EPSG:26913', 'EPSG:4326', always_xy=True).transform

NHD = 'https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6/query'
WB = 'https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/12/query'
RIVERS = 'https://services.arcgis.com/P3ePLMYs2RVChkJx/arcgis/rest/services/USA_Rivers_and_Streams/FeatureServer/0/query'
PADUS = 'https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/PADUS_Public_Access/FeatureServer/0/query'
CPWPROP = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/LandAccess2025/MapServer/0/query'
REGLINES = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/NonDisplay2025/MapServer/5/query'
REGTEXT = 'https://ndismaps.nrel.colostate.edu/FishingAtlas/IdentifyFishingRegsDB.aspx?v=2.00&key='
SPOTS = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/NonDisplay2025/MapServer/0/query'
GOLD = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/FishingInfo2025/MapServer/34/query'
COMAP = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/LandAccess2025/MapServer/5/query'
RAMPS = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/FishingInfo2025/MapServer/8/query'


def get(url, params=None, cache=True, tries=6, raw=False):
    if params:
        url = url + '?' + urllib.parse.urlencode(params)
    key = os.path.join(CACHE, str(abs(hash(url)) % (10 ** 12)) + '_' + re.sub(r'[^a-z0-9]', '', url.lower())[-40:])
    if cache and os.path.exists(key):
        b = open(key, 'rb').read()
    else:
        for i in range(tries):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'co-fishing-map-build'})
                b = urllib.request.urlopen(req, timeout=120).read()
                break
            except Exception as e:
                if i == tries - 1:
                    raise
                time.sleep(2 + 3 * i)
        open(key, 'wb').write(b)
    if raw:
        return b
    return json.loads(b)


def q(url, where='1=1', bbox=None, fields='*', geom=True, extra=None):
    p = {'where': where, 'outFields': fields, 'returnGeometry': 'true' if geom else 'false',
         'outSR': 4326, 'f': 'geojson'}
    if bbox:
        p.update({'geometry': ','.join(str(x) for x in bbox), 'geometryType': 'esriGeometryEnvelope',
                  'inSR': 4326, 'spatialRel': 'esriSpatialRelIntersects'})
    if extra:
        p.update(extra)
    feats, off = [], 0
    while True:
        p['resultOffset'] = off
        d = get(url, p)
        for i in range(6):            # servers sometimes answer 200 with an error inside: retry, never treat it as "nothing here"
            if 'error' not in d: break
            if i == 5: raise RuntimeError(f"{url[:80]}: {d['error']}")
            time.sleep(65 if d['error'].get('code') == 429 else 4 + 6 * i); d = get(url, p, cache=False)   # 429 = 60 requests a minute
        fs = d.get('features', [])
        feats += fs
        if not d.get('exceededTransferLimit') and not (d.get('properties') or {}).get('exceededTransferLimit'):
            break
        if not fs:
            break
        off += len(fs)
    return feats


def rnd(coords, n=5):
    return [[round(x, n), round(y, n)] for x, y in coords]


def bbox_of(a, b, pad=0.04):
    return [min(a[1], b[1]) - pad, min(a[0], b[0]) - pad, max(a[1], b[1]) + pad, max(a[0], b[0]) + pad]


def river_path(reach):
    s, e = reach['start'], reach['end']
    bb = bbox_of(s, e, 0.05)
    names = reach['river']
    alt = {'Lake Fork': ['Lake Fork Gunnison River'], 'North Saint Vrain Creek': ['North Saint Vrain Creek'], 'Williams Fork': ['Williams Fork', 'Williams Fork River']}
    nhd_names = []
    for n in names:
        nhd_names += [n] + alt.get(n, [])
    where_nhd = '(' + ' OR '.join("gnis_name='%s'" % n.replace("'", "''") for n in nhd_names) + ")"
    feats = []
    try:
        feats = q(NHD, where=where_nhd, bbox=bb, fields='gnis_name,ftype')
    except Exception as ex:
        print('  NHD failed', ex)
    src = 'NHD'
    if not feats:
        src = 'Esri'
        where = '(' + ' OR '.join("Name='%s'" % n.replace("'", "''") for n in names) + ") AND State='CO'"
        feats = q(RIVERS, where=where, bbox=bb, fields='Name,Feature')
    reach['_src'] = src
    lines = []
    for f in feats:
        g = shape(f['geometry'])
        art = (f.get('properties') or {}).get('ftype') in (558, '558')  # NHD ArtificialPath (through reservoirs)
        for ls in ([g] if g.geom_type == 'LineString' else list(getattr(g, 'geoms', []))):
            lines.append((ls, art))
    if not lines:
        raise RuntimeError('no river lines for ' + reach['id'])
    G = nx.Graph()
    def nk(c):
        return (round(c[0], 5), round(c[1], 5))
    allpts = []
    for ln, art in lines:
        cs = list(ln.coords)
        for i in range(len(cs) - 1):
            a, b = nk(cs[i]), nk(cs[i + 1])
            d = math.dist(to_m(*a), to_m(*b))
            G.add_edge(a, b, w=d, art=art)
        allpts += [nk(c) for c in cs]
    # connect near-touching endpoints (gaps between features)
    nodes = list(G.nodes)
    deg1 = [n for n in nodes if G.degree(n) == 1]
    for i, a in enumerate(deg1):
        am = to_m(*a)
        for b in deg1[i + 1:]:
            d = math.dist(am, to_m(*b))
            if d < 60:
                G.add_edge(a, b, w=d)
    comps = list(nx.connected_components(G))
    proj = {n: to_m(*n) for n in G.nodes}
    def nearest(pt):
        pm = to_m(pt[1], pt[0])
        best, bd = None, 1e18
        for n, m in proj.items():
            d = (m[0] - pm[0]) ** 2 + (m[1] - pm[1]) ** 2
            if d < bd:
                bd, best = d, n
        return best, math.sqrt(bd)
    a, da = nearest(s)
    b, db = nearest(e)
    try:
        path = nx.shortest_path(G, a, b, weight='w')
    except nx.NetworkXNoPath:
        # bridge components greedily
        comp_of = {n: i for i, c in enumerate(comps) for n in c}
        ca, cb = comp_of[a], comp_of[b]
        # connect closest nodes between components iteratively
        for _ in range(10):
            try:
                path = nx.shortest_path(G, a, b, weight='w'); break
            except nx.NetworkXNoPath:
                ccs = list(nx.connected_components(G))
                cA = next(c for c in ccs if a in c)
                others = [c for c in ccs if c is not cA]
                best = None
                for c in others:
                    for n1 in list(cA)[::3]:
                        m1 = to_m(*n1)
                        for n2 in list(c)[::3]:
                            d = math.dist(m1, to_m(*n2))
                            if best is None or d < best[0]:
                                best = (d, n1, n2)
                G.add_edge(best[1], best[2], w=best[0])
    # trim the ends where the routed line runs out into a lake or reservoir: fishable water starts at the dam/inlet
    try:
        wb = q(WB, where="ftype IN (390,436) AND areasqkm > 0.05", bbox=bb, fields='ftype,gnis_name')
        polys = [make_valid(shape(f['geometry'])) for f in wb]
        if polys:
            lake = unary_union(polys)
            inside = lambda c: lake.contains(Point(c))
            i0, i1 = 0, len(path) - 1
            while i0 < i1 - 1 and inside(path[i0]):
                i0 += 1
            while i1 > i0 + 1 and inside(path[i1]):
                i1 -= 1
            if (i0 or i1 < len(path) - 1) and i1 - i0 >= 2:
                reach['_trim'] = [i0, len(path) - 1 - i1]
                path = path[i0:i1 + 1]
    except Exception as ex:
        print('  waterbody trim failed', ex)
    line = LineString(path)
    lm = transform(to_m, line)
    return line, lm, da, db


def load_public(bb):
    polys = []
    for f in q(PADUS, where="Pub_Access IN ('OA','RA') AND (Category='Fee' OR Category='Easement')", bbox=bb,
               fields='Unit_Nm,Pub_Access,MngNm_Desc,MngTp_Desc,Category'):
        if not f.get('geometry'):
            continue
        p = f['properties']
        polys.append((make_valid(shape(f['geometry'])), {
            'name': (p.get('Unit_Nm') or '').strip(), 'mgr': p.get('MngNm_Desc') or p.get('MngTp_Desc') or '',
            'acc': p.get('Pub_Access'), 'src': 'PAD-US'}))
    for f in q(COMAP, bbox=bb, fields='NAME,MANAGER_DETAIL,MGMT_DESCRIPTION,PUBLIC_ACCESS,PROTECTION_MECHANISM'):
        if not f.get('geometry'):
            continue
        p = f['properties']
        pa = (p.get('PUBLIC_ACCESS') or '').strip()
        if pa not in ('Yes',) and 'estrict' not in pa:
            continue
        if not any(k in (p.get('PROTECTION_MECHANISM') or 'Fee') for k in ('Fee', 'Lease', 'Access')):
            continue
        nm = (p.get('NAME') or '').strip() or (p.get('MANAGER_DETAIL') or '')
        polys.append((make_valid(shape(f['geometry'])), {
            'name': nm, 'mgr': (p.get('MANAGER_DETAIL') or '') + (' - ' + p['MGMT_DESCRIPTION'] if p.get('MGMT_DESCRIPTION') else ''),
            'acc': 'OA' if pa == 'Yes' else 'RA', 'src': 'COMaP'}))
    for f in q(CPWPROP, bbox=bb, fields='PropName,PropType,CPW_URL'):
        if not f.get('geometry'):
            continue
        p = f['properties']
        polys.append((make_valid(shape(f['geometry'])), {
            'name': (p.get('PropName') or '').strip(), 'mgr': 'Colorado Parks and Wildlife (' + (p.get('PropType') or '') + ')',
            'acc': 'OA', 'src': 'CPW', 'url': p.get('CPW_URL') or ''}))
    return polys


def public_segments(line_ll, line_m, polys):
    total = line_m.length
    segs = []
    covered = []
    # prefer CPW, then federal, then other
    def pri(meta):
        return {'CPW': 0, 'COMaP': 1}.get(meta['src'], 2)
    for poly, meta in sorted(polys, key=lambda pm: pri(pm[1])):
        pm = transform(to_m, poly).buffer(25)  # 25 m tolerance: river centerline vs. boundary along bank
        inter = line_m.intersection(pm)
        for c in covered:
            inter = inter.difference(c)
        if inter.is_empty:
            continue
        L = inter.length
        if L < 80:
            continue
        covered.append(pm)
        parts = [inter] if inter.geom_type == 'LineString' else list(getattr(inter, 'geoms', []))
        for part in parts:
            if part.geom_type != 'LineString' or part.length < 60:
                continue
            ll = transform(to_ll, part)
            segs.append({'name': meta['name'] or meta['mgr'], 'mgr': meta['mgr'], 'acc': meta['acc'], 'src': meta['src'],
                         'url': meta.get('url', ''), 'mi': round(part.length / 1609.34, 2),
                         'c': rnd([(y, x) for x, y in ll.coords][::max(1, len(ll.coords) // 120)] + [(ll.coords[-1][1], ll.coords[-1][0])])})
    pub = sum(s['mi'] for s in segs)
    return segs, round(total / 1609.34, 2), round(pub, 2)


REGCACHE = {}
def reg_text(loc):
    if loc in REGCACHE:
        return REGCACHE[loc]
    b = get(REGTEXT + str(loc), raw=True)
    try:
        t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'ignore')
        t = t.replace('encoding="UTF-16"', '')
        root = ET.fromstring(t)
        rows = root.findall('LOCATION_NO_OVERLAP')
        out = {'water': '', 'area': '', 'regs': []}
        for rw in sorted(rows, key=lambda x: x.findtext('REG_ORDER') or ''):
            out['water'] = rw.findtext('Water') or out['water']
            out['area'] = rw.findtext('Specific_Area') or out['area']
            d = (rw.findtext('REG_DESC') or '').strip()
            if d and d not in out['regs']:
                out['regs'].append(d)
    except Exception as ex:
        out = None
    REGCACHE[loc] = out
    return out


def reach_regs(line_m, bb, names):
    found = {}
    for f in q(REGLINES, bbox=bb, fields='LOC_ID'):
        if not f.get('geometry'):
            continue
        g = transform(to_m, shape(f['geometry']))
        ov = g.intersection(line_m.buffer(320)).length
        if ov < 150:
            continue
        loc = f['properties']['LOC_ID']
        found[loc] = found.get(loc, 0) + ov
    out = []
    GENERIC = {'river', 'creek', 'the', 'of', 'r', 'la', 'cache', 'saint', 'st'}
    DIR = {'north', 'south', 'middle', 'east', 'west', 'fork', 'lake'}
    def words(n):
        return set(w for w in re.sub(r'[^a-z ]', ' ', n.lower()).split() if w not in GENERIC)
    def match(reach_name, reg_name):
        a, b = words(reach_name), words(re.sub(r'\((north|south) and (north|south)\)', 'north south both', reg_name, flags=re.I))
        if 'both' in b:
            b -= {'north', 'south', 'both'}
        key = a - DIR
        if not (key & b) and not (a and a <= b):
            return False
        return not ((b - a) & DIR)   # reg names a fork/branch the reach doesn't
    for loc, ov in sorted(found.items(), key=lambda kv: -kv[1]):
        t = reg_text(loc)
        if t and t['regs'] and any(match(n, t['water']) for n in names):
            t = dict(t); t['loc'] = loc; t['mi'] = round(ov / 1609.34, 1)
            out.append(t)
    return out


def main():
    only = None
    for a in sys.argv:
        if a.startswith('--only='):
            only = set(a.split('=')[1].split(','))
    # statewide CPW fishing spots
    spots = []
    for f in q(SPOTS, where='SHOW=1', fields='DOW_NAME,FA_NAME,PROP_NAME,ELEV_FT,ACCESS_EASE,FISH_PRESSURE,STOCKED,OPP_FAMILY,OPP_RUSTIC,BOATING,LOC_TYPE,COUNTYNAME,PROP_URL,SURVEY_URL,Quality,GoldMedal,HANDI_PIER'):
        p = f['properties']; c = f['geometry']['coordinates']
        spots.append({'n': p.get('FA_NAME') or p.get('DOW_NAME'), 'w': p.get('DOW_NAME'), 'p': p.get('PROP_NAME'),
                      'e': p.get('ELEV_FT'), 'a': (p.get('ACCESS_EASE') or '').strip(), 'pr': (p.get('FISH_PRESSURE') or '').strip(),
                      's': p.get('STOCKED'), 'fam': p.get('OPP_FAMILY') == 'Yes', 'rus': p.get('OPP_RUSTIC') == 'Yes',
                      'b': p.get('BOATING'), 't': p.get('LOC_TYPE'), 'co': p.get('COUNTYNAME'), 'u': p.get('PROP_URL') or '',
                      'sv': p.get('SURVEY_URL') or '', 'q': p.get('Quality'), 'gm': p.get('GoldMedal'), 'ada': p.get('HANDI_PIER'),
                      'll': [round(c[1], 5), round(c[0], 5)]})
    # lakes.py rewrites spots.json with CPW species and lake regs; only write the plain version on a full build
    if not only:
        json.dump(spots, open(os.path.join(OUT, 'spots.json'), 'w'), separators=(',', ':'))
    print('spots', len(spots), '(not written: --only build)' if only else '')
    # boat ramps
    ramps = []
    for f in q(RAMPS, fields='FeatureName,Property,Manager,Water_Type,Notes,SHOW'):
        p = f['properties']; c = f['geometry']['coordinates']
        ramps.append({'n': p.get('FeatureName'), 'p': p.get('Property'), 'm': p.get('Manager'), 'w': p.get('Water_Type'), 'll': [round(c[1], 5), round(c[0], 5)]})
    json.dump(ramps, open(os.path.join(OUT, 'ramps.json'), 'w'), separators=(',', ':'))
    print('ramps', len(ramps))
    # gold medal
    gold = []
    for f in q(GOLD, fields='WATERNAME,Gold_Medal_Stretch', extra={'maxAllowableOffset': 0.0003}):
        g = shape(f['geometry'])
        ls = [g] if g.geom_type == 'LineString' else list(g.geoms)
        for l in ls:
            gold.append({'n': f['properties'].get('WATERNAME'), 's': f['properties'].get('Gold_Medal_Stretch'),
                         'c': rnd([(y, x) for x, y in l.coords], 4)})
    json.dump(gold, open(os.path.join(OUT, 'goldmedal.json'), 'w'), separators=(',', ':'))
    print('gold lines', len(gold))

    spot_pts = [(s, transform(to_m, Point(s['ll'][1], s['ll'][0]))) for s in spots]
    out = []
    prev = {}
    pth = os.path.join(OUT, 'waters.json')
    if only and os.path.exists(pth):
        prev = {w['id']: w for w in json.load(open(pth))}
    for reach in R:
        if only and reach['id'] not in only:
            if reach['id'] in prev:
                out.append(prev[reach['id']])
            continue
        t0 = time.time()
        line, lm, da, db = river_path(reach)
        bb = list(line.bounds)
        bb = [bb[0] - 0.01, bb[1] - 0.01, bb[2] + 0.01, bb[3] + 0.01]
        polys = load_public(bb)
        segs, total_mi, pub_mi = public_segments(line, lm, polys)
        regs = reach_regs(lm, bb, reach['river'])
        near = []
        buf = lm.buffer(1200)
        for s, pm in spot_pts:
            if buf.contains(pm):
                near.append({'n': s['p'] or s['n'], 'w': s['w'], 'll': s['ll'], 'a': s['a'], 'pr': s['pr'], 'u': s['u'], 'd': round(lm.project(pm) / 1609.34, 2)})
        near.sort(key=lambda x: x['d'])
        coords = list(line.coords)
        step = max(1, len(coords) // 1500)
        geo = rnd([(y, x) for x, y in coords[::step]] + [(coords[-1][1], coords[-1][0])])
        w = {k: v for k, v in reach.items() if k not in ('start', 'end', '_src')}
        w.update({'geo': geo, 'mi': total_mi, 'pubmi': pub_mi, 'pub': segs, 'regs': regs, 'spots': near,
                  'snap': [round(da), round(db)]})
        out.append(w)
        print(f"{reach['id']:24s} {reach.get('_src','?'):4s} {total_mi:6.1f} mi  public {pub_mi:5.1f}  regs {len(regs)}  spots {len(near)}  snap {da:.0f}/{db:.0f} m  {time.time()-t0:.0f}s", flush=True)
    order = {r['id']: i for i, r in enumerate(R)}
    out.sort(key=lambda w: order.get(w['id'], 999))
    json.dump(out, open(pth, 'w'), separators=(',', ':'))
    print('waters', len(out))


if __name__ == '__main__':
    main()
