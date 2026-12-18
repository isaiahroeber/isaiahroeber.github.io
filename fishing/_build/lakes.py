#!/usr/bin/env python3
"""Build lake data for the fishing map.

Outputs (site/data):
  spots.json  - all CPW Fishing Atlas points (streams + lakes) with CPW species, ice-fishing flag and lake regs
  lakes.json  - curated lakes with outlines, CPW species/regs, nearby ramps and DWR storage gauge
Usage: python3 lakes.py
"""
import json, math, os, re, sys, concurrent.futures as cf
import xml.etree.ElementTree as ET
from shapely.geometry import shape, Point, mapping
from shapely.ops import transform, unary_union
from shapely.validation import make_valid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build as B
from lakes_curated import L

FA = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas/FishingAtlas_Data/MapServer'
SPOTS = FA + '/0/query'
LAKEPOLY = FA + '/11/query'
LAKEREG = FA + '/12/query'
SPECIES = 'https://ndismaps.nrel.colostate.edu/FishingAtlas/IdentifyFishingPlacesDB.aspx?v=2.00&key='
DWR = 'https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrystation/'
OUT = B.OUT

SPECIAL = {'Kokanee': 'Kokanee salmon', 'Lake (Mackinaw)': 'Lake trout', 'Mackinaw': 'Lake trout'}

def nice_species(n):
    n = n.strip()
    if ':' not in n:
        return n
    grp, kind = [x.strip() for x in n.split(':', 1)]
    if grp.lower() == 'trout' and kind.lower().startswith('lake'):
        return 'Lake trout'
    if kind in SPECIAL:
        return SPECIAL[kind]
    if grp.lower() in ('trout', 'bass', 'pike', 'perch', 'sunfish', 'catfish', 'salmon', 'sucker', 'crappie', 'char', 'whitefish', 'grayling', 'muskie', 'walleye'):
        return f"{kind} {grp.lower()}".replace('  ', ' ')
    return f"{kind} {grp.lower()}"


FIX = {'Walleye perch': 'Walleye', 'Sauger perch': 'Sauger', 'Saugeye perch': 'Saugeye', 'Tiger Muskie pike': 'Tiger muskie',
       'Wiper bass': 'Wiper', 'White bass': 'White bass', 'Striped bass': 'Striped bass', 'Mountain Whitefish trout': 'Mountain whitefish',
       'Snake River Cutthroat trout': 'Snake River cutthroat', 'Unspecified crappie': 'Crappie', 'Unspecified trout': 'Trout',
       'Black Bullhead catfish': 'Black bullhead', 'Yellow Bullhead catfish': 'Yellow bullhead', 'Bluegill sunfish': 'Bluegill',
       'Splake trout': 'Splake', 'Cutbow trout': 'Cutbow', 'Pumpkinseed sunfish': 'Pumpkinseed', 'Redear sunfish': 'Redear sunfish'}

def species(wc):
    if not wc:
        return []
    try:
        b = B.get(SPECIES + str(wc), raw=True)
        t = b.decode('utf-8', 'ignore')
        names = re.findall(r'<linkname>(.*?)</linkname>', t)
        out = []
        for n in names:
            s = nice_species(n)
            s = FIX.get(s, s)
            if s not in out:
                out.append(s)
        return out
    except Exception as ex:
        print('species fail', wc, ex)
        return []


def main():
    # ---------------------------------------------------------------- CPW points
    pts = B.q(SPOTS, where='SHOW=1', fields='WATERCODE,DOW_NAME,FA_NAME,PROP_NAME,ELEV_FT,ACCESS_EASE,FISH_PRESSURE,STOCKED,OPP_FAMILY,OPP_RUSTIC,OPP_ICE,BOATING,LOC_TYPE,COUNTYNAME,PROP_URL,SURVEY_URL,Quality,GoldMedal,HANDI_PIER')
    print('cpw points', len(pts))
    wcs = sorted({(f['properties'].get('WATERCODE') or '').strip() for f in pts} - {''})
    with cf.ThreadPoolExecutor(6) as ex:
        sp = dict(zip(wcs, ex.map(species, wcs)))
    print('species lists', sum(1 for v in sp.values() if v), 'of', len(wcs))
    # lake special regulations by WATERCODE
    lr = B.q(LAKEREG, fields='LOC_ID,WATERCODE', geom=False)
    by_wc = {}
    for f in lr:
        p = f['properties'] if 'properties' in f else f['attributes']
        by_wc.setdefault((p.get('WATERCODE') or '').strip(), set()).add(p['LOC_ID'])
    regtab, regidx = [], {}
    def regs_for(wc):
        out = []
        for loc in sorted(by_wc.get(wc, [])):
            if loc not in regidx:
                r = B.reg_text(loc)
                if not r or not r['regs']:
                    regidx[loc] = None
                    continue
                regidx[loc] = len(regtab); regtab.append(r)
            if regidx[loc] is not None:
                out.append(regidx[loc])
        return out
    spots = []
    for f in pts:
        p = f['properties']; c = f['geometry']['coordinates']; wc = (p.get('WATERCODE') or '').strip()
        s = {'n': p.get('FA_NAME') or p.get('DOW_NAME'), 'w': p.get('DOW_NAME'), 'p': p.get('PROP_NAME'),
             'e': p.get('ELEV_FT'), 'a': (p.get('ACCESS_EASE') or '').strip(), 'pr': (p.get('FISH_PRESSURE') or '').strip(),
             's': p.get('STOCKED'), 'fam': p.get('OPP_FAMILY') == 'Yes', 'rus': p.get('OPP_RUSTIC') == 'Yes',
             'b': p.get('BOATING'), 't': p.get('LOC_TYPE'), 'co': p.get('COUNTYNAME'), 'u': p.get('PROP_URL') or '',
             'sv': p.get('SURVEY_URL') or '', 'q': p.get('Quality'), 'gm': p.get('GoldMedal'), 'ada': p.get('HANDI_PIER'),
             'ice': (p.get('OPP_ICE') or '').strip(), 'wc': wc, 'sp': sp.get(wc, []),
             'll': [round(c[1], 5), round(c[0], 5)]}
        if p.get('LOC_TYPE') == 'Water Body':
            rg = regs_for(wc)
            if rg:
                s['rg'] = rg
        if s['n'] == '[Purposely Left Blank]':
            s['n'] = s['w']
        spots.append(s)
    json.dump(spots, open(os.path.join(OUT, 'spots.json'), 'w'), separators=(',', ':'))
    json.dump(regtab, open(os.path.join(OUT, 'lakeregs.json'), 'w'), separators=(',', ':'))
    print('spots', len(spots), 'lake reg sets', len(regtab))

    # ---------------------------------------------------------------- DWR storage stations
    dw = B.get(DWR, {'format': 'json', 'parameter': 'STORAGE', 'pageSize': 50000,
                     'fields': 'abbrev,stationName,latitude,longitude,parameter,stationType,measValue,measDateTime'})
    stor = [s for s in dw.get('ResultList', []) if s.get('parameter') == 'STORAGE' and s.get('latitude')]
    print('dwr storage stations', len(stor))
    ramps = json.load(open(os.path.join(OUT, 'ramps.json')))

    # ---------------------------------------------------------------- curated lakes
    out = []
    by_code = {}
    for s in spots:
        if s['t'] == 'Water Body' and s['wc']:
            by_code.setdefault(s['wc'], []).append(s)
    STOP = {'lake', 'lakes', 'reservoir', 'res', 'the', 'of', 'mtn', 'mountain', 'upper', 'lower', 'north', 'south', 'east', 'west', 'big', 'little'}
    def words(n):
        return {w for w in re.findall(r'[a-z]+', (n or '').lower()) if w not in STOP}
    for lk in L:
        pts_ = by_code.get(lk['wc'])
        if not pts_:
            print('!! no CPW point for', lk['id'], lk['wc']); continue
        p0 = pts_[0]
        lat, lon = p0['ll']
        # outline: CPW all-lakes polygons near the point; prefer a name match, then containment, then nearest
        feats = B.q(LAKEPOLY, fields='Search_Name', extra={'geometry': f'{lon},{lat}', 'geometryType': 'esriGeometryPoint', 'inSR': 4326,
                                                          'spatialRel': 'esriSpatialRelIntersects', 'distance': 2500, 'units': 'esriSRUnit_Meter',
                                                          'maxAllowableOffset': 0.00008})
        pt = Point(lon, lat)
        best, bscore = None, -1e9
        nw = words(lk['name'])
        for f in feats:
            try:
                g = make_valid(shape(f['geometry']))
            except Exception:
                continue
            sn = f['properties'].get('Search_Name')
            sc = 0
            ov = len(nw & words(sn))
            sc += 50 * ov
            if g.contains(pt):
                sc += 30
            d = transform(B.to_m, g).distance(transform(B.to_m, pt))
            sc -= d / 50.0
            if sc > bscore:
                best, bscore, bname = g, sc, sn
        poly, acres = None, None
        if best is not None and (bscore > -20 or len(nw & words(bname)) > 0):
            gm = transform(B.to_m, best)
            acres = round(gm.area / 4046.86)
            tol = 0.00004 if acres < 100 else 0.0001 if acres < 1500 else 0.0002
            best = best.simplify(tol, preserve_topology=True)
            geoms = list(best.geoms) if hasattr(best, 'geoms') else [best]
            rings = []
            for g in geoms:
                if g.geom_type != 'Polygon':
                    continue
                rings.append([[round(c[1], 5), round(c[0], 5)] for c in g.exterior.coords])
            poly = rings
            rp = best.representative_point()
            # keep the CPW point as the access marker but put the label inside the lake
            center = [round(rp.y, 5), round(rp.x, 5)]
        else:
            center = [lat, lon]
            print('   (no outline)', lk['id'], bname if best is not None else '', round(bscore, 1))
        # ramps within 1.5 km of the lake
        gmeter = transform(B.to_m, best) if poly else transform(B.to_m, pt).buffer(400)
        near_r = []
        for r in ramps:
            d = gmeter.distance(transform(B.to_m, Point(r['ll'][1], r['ll'][0])))
            if d < 1500:
                near_r.append({'n': r['n'], 'p': r['p'], 'll': r['ll']})
        # DWR storage gauge: within 5 km and sharing a name word
        dwr = None
        for s in stor:
            d = gmeter.distance(transform(B.to_m, Point(s['longitude'], s['latitude'])))
            if d < 5000 and (words(s['stationName']) & nw):
                if dwr is None or d < dwr[1]:
                    dwr = (s['abbrev'], d, s['stationName'])
        rec = {k: v for k, v in lk.items()}
        rec.update({'ll': [lat, lon], 'c': center, 'el': p0['e'], 'acres': acres, 'sp': p0['sp'], 'ice': p0['ice'],
                    'b': p0['b'], 'a': p0['a'], 'pr': p0['pr'], 'st': p0['s'], 'p': p0['p'], 'u': p0['u'],
                    'rg': sorted({i for s in pts_ for i in s.get('rg', [])}), 'ramps': near_r[:8],
                    'dwr': dwr[0] if dwr else None, 'dwrName': dwr[2].title() if dwr else None, 'poly': poly,
                    'gm': bool(lk.get('gm'))})
        out.append(rec)
        print(f"{lk['id']:22s} el {p0['e']}  acres {acres}  sp {len(p0['sp'])}  ice {p0['ice']:7s} regs {len(rec['rg'])} ramps {len(near_r)} dwr {rec['dwr']}  outline {bname if poly else '-'}")
    json.dump(out, open(os.path.join(OUT, 'lakes.json'), 'w'), separators=(',', ':'))
    print('lakes', len(out))


if __name__ == '__main__':
    main()
