"""Build data/wy/*.json for Kype. Inputs: WGFD layers saved by wy_probe.py (folder $RAW), PAD-US, USGS.  Output: $OUT/wy"""
import json,gzip,os,re,sys,math,time,collections,urllib.parse
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..'))
import build as B, networkx as nx
from shapely.geometry import shape,LineString,MultiLineString,Point,Polygon,MultiPolygon
from shapely.ops import transform,unary_union
from shapely.validation import make_valid
from pyproj import Transformer
PROJ='+proj=tmerc +lat_0=43 +lon_0=-107.5 +units=m +ellps=GRS80'
B.to_m=to_m=Transformer.from_crs('EPSG:4326',PROJ,always_xy=True).transform
B.to_ll=to_ll=Transformer.from_crs(PROJ,'EPSG:4326',always_xy=True).transform
RAW=os.environ['RAW']; OUT=os.path.join(os.environ['OUT'],'wy'); os.makedirs(OUT+'/stats',exist_ok=True)
def ns(f):
    d={'__file__':os.path.join(H,f)}; exec(open(os.path.join(H,f)).read(),d); return d
R=ns('reaches_wy.py')['R']; L=ns('lakes_wy.py')['L']; RU=ns('rules_wy.py'); F=ns('fish_wy.py')
def raw(n): return json.load(gzip.open(f'{RAW}/{n}_0.json.gz'))['features']
def save(n,o):
    p=f'{OUT}/{n}.json'; json.dump(o,open(p,'w'),separators=(',',':'),ensure_ascii=False); print('  wrote',n,os.path.getsize(p)//1024,'KB',flush=True)
def names(s):
    out=[]
    for x in (s or '').split(','):
        m=F['MAP'].get(x.strip())
        if m and m[0] not in out: out.append(m[0])
    return out
def merge(a,b):
    o=[]
    for x in a+b:
        if x not in o: o.append(x)
    return o
def usgs(u,tries=5):
    import urllib.request
    for i in range(tries):
        try:
            return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Kype fishing map (https://isaiahroeber.github.io/fishing/)'}),timeout=120).read())
        except Exception as e:
            if i==tries-1: print('  fail',u[:110],e); return None
            time.sleep(5+10*i)
ST=raw('Streams_FishingGuide_PublicView'); LK=raw('Lakes_FishingGuide_PublicView'); FC=raw('Facilities_FishingGuide_PublicView'); AP=raw('All_River_Access_Points')
CLS=lambda s:{'B':'blue','R':'red','Y':'yellow','G':'green','O':'orange'}.get((s or '?')[0],'')
sw=collections.defaultdict(list)
for f in ST: sw[f['attributes']['WaterID']].append(f)
def slines(w): return [[tuple(p) for p in path] for f in sw[w] for path in f['geometry']['paths'] if len(path)>1]
# ---- river geometry
def path(r):
    if r.get('nhd') and not r.get('wid'):
        s,e=r['start'],r['end']; bb=B.bbox_of(s,e,0.06)
        if r['id']=='wind-reservation': fs=B.q(B.RIVERS,where="Name='Wind River' AND State='WY'",bbox=bb,fields='Name')
        else: fs=B.q(B.NHD,where='('+' OR '.join("gnis_name='%s'"%n for n in r['nhd'])+')',bbox=bb,fields='gnis_name,ftype')
        ls=[[tuple(p[:2]) for p in l.coords] for f in fs for l in ([shape(f['geometry'])] if f['geometry']['type']=='LineString' else shape(f['geometry']).geoms)]
    else: ls=[l for w in r['wid'] for l in slines(w)]
    G=nx.Graph(); K=lambda c:(round(c[0],5),round(c[1],5)); P={}
    for l in ls:
        for a,b in zip(l,l[1:]):
            a,b=K(a),K(b)
            for n in(a,b): P.setdefault(n,to_m(*n))
            if a!=b: G.add_edge(a,b,w=math.dist(P[a],P[b]))
    gaps=0
    while True:                       # join pieces: closest pair of nodes between components
        cs=sorted(nx.connected_components(G),key=len,reverse=True)
        if len(cs)<2: break
        best=None
        for c in cs[1:]:
            ends=[n for n in c if G.degree(n)==1] or list(c)
            for n in ends:
                for m in cs[0]:
                    d=math.dist(P[n],P[m])
                    if best is None or d<best[0]: best=(d,n,m)
        if best[0]>5000 and not r.get('start'):      # a stray piece (other side of a reservoir or of the state line)
            c=next(c for c in cs[1:] if best[1] in c)
            for n in c: P.pop(n)
            G.remove_nodes_from(list(c)); continue
        gaps=max(gaps,best[0]); G.add_edge(best[1],best[2],w=best[0]*3+1)
    P={n:P[n] for n in G}; near=lambda pt:min(P,key=lambda n:math.dist(P[n],to_m(pt[1],pt[0])))
    if r.get('start'):
        a,b=near(r['start']),near(r['end']); snap=[round(math.dist(P[a],to_m(r['start'][1],r['start'][0]))),round(math.dist(P[b],to_m(r['end'][1],r['end'][0])))]
    else:
        n0=next(iter(G)); d=nx.single_source_dijkstra_path_length(G,n0,weight='w'); a=max(d,key=d.get)
        d=nx.single_source_dijkstra_path_length(G,a,weight='w'); b=max(d,key=d.get); snap=[0,0]
    p=nx.shortest_path(G,a,b,weight='w'); ln=LineString(p); return ln,transform(to_m,ln),snap,round(gaps)
def poly_of(f):
    g=f['geometry']['rings']; ps=[make_valid(Polygon(x)) for x in g if len(x)>3]; return unary_union(ps)
# Land ownership read from BLM's surface-management map tiles. PAD-US leaves out big blocks of national forest here.
import io,base64,urllib.request
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
SMA='https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_without_PriUnk/MapServer'
AG={'BLM':('BLM land','Bureau of Land Management'),'USFS':('National forest','US Forest Service'),'NPS':('National park land','National Park Service'),'USFW':('National wildlife refuge','US Fish and Wildlife Service'),'USBR':('Bureau of Reclamation land','Bureau of Reclamation'),'State':('State of Wyoming land','State of Wyoming')}
def fetch(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Kype fishing map (https://isaiahroeber.github.io/fishing/)'}),timeout=60).read()
        except Exception as e:
            if getattr(e,'code',0)==404: return None
            if i==4: raise
            time.sleep(3+4*i)
PAL={}
for l in json.loads(fetch(SMA+'/legend?f=json'))['layers']:
    m=re.search(r'\((\w+)\)',l['layerName']); k=m.group(1) if m else l['layerName']
    for g in l['legend']:
        im=Image.open(io.BytesIO(base64.b64decode(g['imageData']))).convert('RGBA'); c=im.getpixel((im.width//2,im.height//2))
        if c[3]>200: PAL.setdefault(c[:3],k)
print('ownership colors',PAL,flush=True)
Z=13; TC={}; MISS=collections.Counter()
def tile(t):
    if t not in TC:
        b=fetch(f'{SMA}/tile/{Z}/{t[1]}/{t[0]}'); TC[t]=Image.open(io.BytesIO(b)).convert('RGBA') if b else None
    return TC[t]
def px(lon,lat):
    n=2**Z*256; return (lon+180)/360*n,(1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
def owner(q):
    t=tile((int(q[0]//256),int(q[1]//256)))
    if t is None: return ''
    c=t.getpixel((int(q[0]%256),int(q[1]%256)))
    if c[3]<60: return ''
    d,k=min((max(abs(c[i]-p[i]) for i in range(3)),k) for p,k in PAL.items())
    if d>14: MISS[c]+=1; return None      # a label or edge pixel: use its neighbor
    return k
def land_from_tiles(lm,segs):
    n=max(2,int(lm.length//30)); pts=[lm.interpolate(i/n,normalized=True) for i in range(n+1)]; q=[px(*to_ll(p.x,p.y)) for p in pts]
    with ThreadPoolExecutor(6) as ex: list(ex.map(tile,{(int(a//256),int(b//256)) for a,b in q}))
    own=[owner(x) for x in q]
    # the map leaves wide river beds blank: use the banks (either bank at 30 m, or both banks farther out)
    for i,o in enumerate(own):
        if o: continue
        a,b=pts[max(0,i-1)],pts[min(n,i+1)]; dx,dy=b.x-a.x,b.y-a.y; L_=math.hypot(dx,dy) or 1
        for d,both in((30,False),(60,True),(100,True)):
            s1,s2=[owner(px(*to_ll(pts[i].x+k*d*-dy/L_,pts[i].y+k*d*dx/L_))) for k in(1,-1)]
            g=[x for x in(s1,s2) if x in AG]
            if len(g)==2 or (g and not both): own[i]=g[0]; break
    for i in range(1,len(own)): own[i]=own[i-1] if own[i] is None else own[i]
    cov=unary_union([LineString([to_m(x,y) for y,x in s_['c']]) for s_ in segs if len(s_['c'])>1]).buffer(45) if segs else None
    out=[]; i=0
    ok=[o if o in AG and not (cov is not None and cov.contains(p)) else '' for o,p in zip(own,pts)]
    while i<=n:
        k=ok[i]; j=i
        while j<n and ok[j+1]==k: j+=1
        if k and (j-i)*30>=120:
            c=[to_ll(p.x,p.y) for p in pts[i:j+1]]
            out.append({'name':AG[k][0],'mgr':AG[k][1],'acc':'OA','src':'BLM','url':'','mi':round((j-i)*lm.length/n/1609.34,2),'c':B.rnd([(y,x) for x,y in c])})
        i=j+1
    return out
WG=[]
for n,nm in(('PublicAccessAreaBoundaries','PAA_Name'),('WalkInFishingBoundaries','WaterName')):
    for f in raw(n):
        if not f.get('geometry'): continue
        a=f['attributes']; WG.append((poly_of(f),{'name':(a[nm] or 'WGFD access')+(' walk-in fishing area' if n[0]=='W' else ' public access area'),'mgr':'Wyoming Game and Fish','acc':'OA','src':'WGFD','url':'https://wgfd.wyo.gov/public-access'}))
def public(bb):
    ps=[(g,m) for g,m in WG if g.intersects(Polygon([(bb[0],bb[1]),(bb[2],bb[1]),(bb[2],bb[3]),(bb[0],bb[3])]))]
    for f in B.q(B.PADUS,where="Pub_Access IN ('OA','RA') AND (Category='Fee' OR Category='Easement')",bbox=bb,fields='Unit_Nm,Pub_Access,MngNm_Desc,MngTp_Desc,Category'):
        if f.get('geometry'):
            p=f['properties']; ps.append((make_valid(shape(f['geometry'])),{'name':re.sub(r'^State Lands? \d+$','State of Wyoming land',(p.get('Unit_Nm') or '').strip()),'mgr':p.get('MngNm_Desc') or p.get('MngTp_Desc') or '','acc':p.get('Pub_Access'),'src':'PAD-US'}))
    return ps
fac=[]
for f in FC:
    a=f['attributes']; g=f['geometry']; fac.append({'n':a['FacilityName'] or a['FacilityType'],'w':a['WaterName'],'t':a['FacilityType'],'o':a['AreaType_Ownership'] or '','r':a['BoatRampType'] or '','ada':a['HandicapAccessible'] or '','ll':[round(g['y'],5),round(g['x'],5)]})
for f in AP:
    a=f['attributes']; g=f['geometry']; fac.append({'n':(a['LaunchLocation'] or '').strip(),'w':(a['StreamName'] or '').strip(),'t':'River access','o':'','r':'','ada':'','ll':[round(g['y'],5),round(g['x'],5)]})
fpt=[(x,Point(to_m(x['ll'][1],x['ll'][0]))) for x in fac]
gset=set(); waters=[]; bad=[]
for r in R:
    for k in('gauge','near'):
        if r.get(k): gset.add(r[k])
    try: ll,lm,snap,gap=path(r)
    except Exception as e: print('!!',r['id'],repr(e)); bad.append(r['id']); continue
    b=ll.bounds; bb=[b[0]-.01,b[1]-.01,b[2]+.01,b[3]+.01]
    try: segs,mi,pub=B.public_segments(ll,lm,public(bb)); segs+=land_from_tiles(lm,segs); pub=round(sum(x['mi'] for x in segs),2)
    except Exception as e: print('!! public',r['id'],repr(e)); bad.append(r['id']); continue
    a=[sw[w][0]['attributes'] for w in r.get('wid',[])]
    sp=r.get('species') or merge([x for q in a for x in names(q['CommonGameFish'])],[])
    more=[x for q in a for x in names(q['GameFishPresent'])]
    for p_ in segs:
        q_=LineString(p_['c']).simplify(.0001) if len(p_['c'])>2 else None
        if q_: p_['c']=[[round(x,5),round(y,5)] for x,y in q_.coords]
    ln={w:sum(LineString(l).length for l in slines(w)) for w in r.get('wid',[])}
    rib=CLS(sw[max(ln,key=ln.get)][0]['attributes']['StreamClass']) if ln else ''
    tot=collections.Counter()
    for w_,q in zip(r.get('wid',[]),a): tot[CLS(q['StreamClass'])]+=ln[w_]
    if tot and tot['blue']>=.25*sum(tot.values()): rib='blue'
    ribs=[c for c in('blue','red','yellow','green','orange') if tot[c]]
    area='ynp' if r.get('ynp') else 'res' if r.get('res')==1 else next((q['DrainageRegulationsNumber'] for q in a if q['DrainageRegulationsNumber']),None)
    buf=lm.buffer(500); near=[]
    for x,p in fpt:
        if x['t'] in('Comfort Station','Fish Cleaning Station','Headquarters','Road Closed') or not buf.contains(p): continue
        near.append({'n':x['n'],'w':x['w'],'ll':x['ll'],'a':x['t'],'pr':x['o'],'u':'','d':round(lm.project(p)/1609.34,2)})
    near.sort(key=lambda x:x['d']); keep=[]
    for x in near:
        o=next((k for k in keep if abs(k['d']-x['d'])<.2 and B.math.dist(to_m(k['ll'][1],k['ll'][0]),to_m(x['ll'][1],x['ll'][0]))<250),None)
        if o:
            if x['a'] not in o['a']: o['a']+=', '+x['a'].lower()
        else: keep.append(x)
    cs=list(ll.simplify(0.0001).coords); w={k:v for k,v in r.items() if k not in('start','end','nhd','species','wid')}
    w.update(river=[r['name']],species=sp,sp2=[x for x in more if x not in sp],rib=rib,ribs=ribs,gm=False,area=area,geo=B.rnd([(y,x) for x,y in cs]),mi=mi,pubmi=min(pub,mi),pub=segs,regs=RU['REGS'].get(r['id'],[]),spots=keep[:40],snap=snap)
    waters.append(w); print(f"{r['id']:26s} {mi:6.1f} mi pub {pub:6.1f} rib {rib:7s} area {area} spots {len(keep):3d} gap {gap} snap {snap} pts {len(cs)} {','.join(sp)}",flush=True)
print('unmatched pixels',sum(MISS.values()),MISS.most_common(5)); save('waters',waters)
# ---- lakes
lw=collections.defaultdict(list)
for f in LK: lw[f['attributes']['WaterID']].append(f)
def el_ft(v):
    if not v: return None
    return round(v*3.28084) if v<3600 else round(v)
def elevs(pts):
    out=[]
    for i in range(0,len(pts),100):
        c=pts[i:i+100]; j=usgs('https://api.open-meteo.com/v1/elevation?'+urllib.parse.urlencode({'latitude':','.join(f'{p[0]:.4f}' for p in c),'longitude':','.join(f'{p[1]:.4f}' for p in c)}))
        out+=[round(x*3.28084) for x in j['elevation']] if j else [None]*len(c); time.sleep(2)
    return out
def num(s):
    try: return float(str(s).replace(',','').replace(' feet',''))
    except: return None
wbcache={}
lakes=[]
for l in L:
    if l['wid']:
        fs=lw[l['wid']]; g=unary_union([poly_of(f) for f in fs]); a=fs[0]['attributes']
        sp=merge(names(a['CommonGameFish']),names(a['GameFishPresent'])); el=l.get('el') or el_ft(a['Elevation']); dep=num(a['MaxDepth']); area=a['DrainageRegulationsNumber']; priv=bool(a['PrivateLand'])
    else:
        n,la,lo=l['nhd']; fs=B.q(B.WB,where="gnis_name LIKE '%s%%'"%n.replace(' Lake','').replace("'","''") if n=='Dinwoody Lake' else "gnis_name='%s'"%n,bbox=[lo-.12,la-.1,lo+.12,la+.1],fields='gnis_name,ftype,areasqkm')
        if not fs:
            fs=[f for f in B.q(B.WB,where="gnis_name LIKE '%%%s%%'"%n.split()[0],bbox=[lo-.3,la-.25,lo+.3,la+.25],fields='gnis_name,ftype,areasqkm')]; pn=lambda f:next((v for k_,v in f['properties'].items() if k_.lower()=='gnis_name'),'')
            print('  near',l['id'],[(f['properties'],[round(v,3) for v in shape(f['geometry']).centroid.coords[0]]) for f in fs]); fs=[f for f in fs if pn(f)==n]
        if not fs: print('!! no outline',l['id']); g=Point(lo,la).buffer(.002)
        else: g=unary_union([make_valid(shape(f['geometry'])) for f in fs])
        sp=l['sp']; el=l['el']; dep=None; priv=False; area='ynp' if l.get('ynp') else 'res'
    gm=transform(to_m,g); ac=round(gm.area/4046.86); tol=.00004 if ac<100 else .0001 if ac<1500 else .0003
    s=g.simplify(tol); ps=[p for p in (s.geoms if hasattr(s,'geoms') else [s]) if p.geom_type=='Polygon']; big=max(ps,key=lambda p:p.area); rp=big.representative_point()
    ps=[p for p in ps if p.area>big.area*.01]
    ramps=[{'n':x['n'],'p':x['o'],'ll':x['ll']} for x,p in fpt if x['t']=='Boat Ramp' and gm.distance(p)<800][:10]
    acc=[]; 
    for x,p in fpt:
        if x['t'] in('Parking','Campground','Fishing Pier','Boat Dock') and gm.distance(p)<600 and not any(y['n']==x['n'] and y['a']==x['t'] for y in acc): acc.append({'n':x['n'],'a':x['t'],'ll':x['ll']})
    w={k:v for k,v in l.items() if k not in('nhd','el','sp','wid')}
    w.update(wc=l['wid'],ll=[round(rp.y,5),round(rp.x,5)],c=[round(rp.y,5),round(rp.x,5)],el=el,acres=ac,sp=sp,depth=dep,ice=l.get('ice') or ('No' if l.get('ynp') else 'Allowed' if not l.get('res') or l['id'] in('bull-lake','dinwoody-lakes','ray-lake') else 'No'),
      area=area,priv=priv,regs=RU['LREGS'].get(l['id'],[]),rg=[],ramps=ramps,acc=acc[:12],dwr=None,gm=False,poly=[[[round(y,5),round(x,5)] for x,y in p.exterior.coords] for p in ps])
    lakes.append(w)
miss=[w for w in lakes if not w['el']]
for w,e in zip(miss,elevs([w['ll'] for w in miss])): w['el']=e; w['eldem']=1
for w in lakes: print(f"{w['id']:24s} {w['el']} ft {w['acres']} ac ramps {len(w['ramps'])} {','.join(w['sp'])}")
save('lakes',lakes)
# ---- every other water with game fish, for tapping on the map
mine={l['wid'] for l in L if l['wid']}; spots=[]
for w,fs in lw.items():
    a=fs[0]['attributes']; sp=merge(names(a['CommonGameFish']),names(a['GameFishPresent']))
    if not sp or 'Farm' in (a['WaterType'] or ''): continue
    g=unary_union([poly_of(f) for f in fs]); p=g.representative_point()
    spots.append({'n':a['WaterName'],'wc':w,'t':'Water Body','k':'alpine' if 'Alpine' in (a['WaterType'] or '') else 'low','e':el_ft(a['Elevation']),'ac':round(num(a['Acres']) or 0,1),'d':num(a['MaxDepth']),'sp':sp,'ar':a['DrainageRegulationsNumber'],'pv':1 if a['PrivateLand'] else 0,'ll':[round(p.y,5),round(p.x,5)]})
m=[s for s in spots if not s['e']]
for s,e in zip(m,elevs([s['ll'] for s in m])): s['e']=e
groups=[]
for x in fac:
    if x['t'] in('Boat Ramp','Boat Dock','Fish Cleaning Station','Headquarters','Road Closed'): continue
    o=next((g for g in groups if abs(g['ll'][0]-x['ll'][0])<.0022 and abs(g['ll'][1]-x['ll'][1])<.003),None)
    if o:
        if x['t'].lower() not in o['f']: o['f'].append(x['t'].lower())
    else: groups.append({'n':x['n'],'w':x['w'],'t':'Access','o':x['o'],'f':[x['t'].lower()],'ll':x['ll']})
save('spots',spots+groups); print('lake spots',len(spots),'access',len(groups))
save('ramps',[{'n':x['n'],'p':x['w'],'m':x['o'] or 'WGFD','w':x['r'],'ll':x['ll']} for x in fac if x['t']=='Boat Ramp'])
# ---- all fish-bearing streams with ribbon class (flat ints: start then deltas, 1e-4 degrees)
used={w for r in R for w in r.get('wid',[])}-{'JN8S4050TN'}; out=[]   # featured rivers are drawn on their own (Flat Creek is only partly featured)
for w,fs in sw.items():
    a=fs[0]['attributes']; sp=merge(names(a['CommonGameFish']),names(a['GameFishPresent'])); c=CLS(a['StreamClass'])
    if w in used or not sp or a['YellowstoneNP'] or (a['WaterName'] or '').startswith(('Wind River Reservation','Yellowstone National')): continue
    gs=[]
    for l in slines(w):
        q=[(round(y*1e4),round(x*1e4)) for x,y in LineString(l).simplify(.0006).coords]; o=[*q[0]]
        for p,n in zip(q,q[1:]):
            if n!=p: o+=[n[0]-p[0],n[1]-p[1]]
        if len(o)>3: gs.append(o)
    out.append({'n':a['WaterName'],'c':c,'s':sp,'a':a['DrainageRegulationsNumber'],'p':1 if a['PrivateLand'] else 0,'r':1 if a['Reservation'] else 0,'g':gs})
save('streams',out); print('streams',len(out))
save('paa',[{'n':m['name'],'g':[[[round(y,4),round(x,4)] for x,y in p.exterior.coords] for p in ((g.simplify(.0002).geoms) if hasattr(g.simplify(.0002),'geoms') else [g.simplify(.0002)]) if p.geom_type=='Polygon']} for g,m in WG])
# ---- gauges, daily percentiles, medians
rows={}
for k in('iv','dv'):
    for ln in open(f'{RAW}/usgs_{k}.txt'):
        c=ln.rstrip('\n').split('\t')
        if c[0]=='USGS': rows['USGS-'+c[1]]=c
sites={}
allg=sorted(set(rows)|gset)
def meta(g):
    j=usgs('https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/'+g+'?f=json')
    return j
def title(s):
    s=re.sub(r'\s+',' ',s).title(); s=re.sub(r',? (Wy|Mt|Ut|Co|Ynp)\.?$','',s)
    for a,b in((' Nr ',' near '),(' Near ',' near '),(' Ab ',' above '),(' Above ',' above '),(' Bl ',' below '),(' Below ',' below '),(' At ',' at '),(' Blw ',' below '),(' Riv ',' River '),(' R ',' River '),(' Res,',' Reservoir,'),(' Cr ',' Creek '),('Sf ','South Fork '),(' C ',' Creek '),('N Platte','North Platte'),('L Wind','Little Wind'),(' To ',' to '),(' Of ',' of ')): s=s.replace(a,b)
    return s
gauges={}; medians={}; ginfo={}
PV=os.path.join(RAW,'wy'); old=lambda n:json.load(open(f'{PV}/{n}.json')) if os.path.exists(f'{PV}/{n}.json') else {}
og,om,oi,os_=old('gauges'),old('medians'),old('gaugeinfo'),old('usgs_sites')
for g in allg:
    if g in os_ and (g not in gset or g in og) and (g in om or g not in gset or not os.path.exists(f'{PV}/stats/{g}.json')):
        sites[g]=os_[g]
        if g in om: medians[g]=om[g]
        if g in oi: ginfo[g]=oi[g]
        if g in gset:
            gauges[g]=og[g]
            if os.path.exists(f'{PV}/stats/{g}.json'): __import__('shutil').copy(f'{PV}/stats/{g}.json',f'{OUT}/stats/{g}.json')
        continue
    if g in rows: c=rows[g]; nm,la,lo=c[2],float(c[4]),float(c[5]); da=None
    else:
        j=meta(g)
        if not j or 'properties' not in j: print('!! gauge missing',g); continue
        nm=j['properties']['monitoring_location_name']; lo,la=j['geometry']['coordinates'][:2]; da=j['properties'].get('drainage_area')
    sites[g]=[title(nm),round(la,5),round(lo,5),da]
    d=usgs('https://api.waterdata.usgs.gov/statistics/v0/observationNormals?'+urllib.parse.urlencode({'monitoring_location_id':g,'parameter_code':'00060','computation_type':'percentile','normal_type':'DOY','page_size':1000})); time.sleep(.6)
    arr=[None]*366; n=0
    if d and d.get('features'):
        blk=d['features'][0]['properties']['data']; v=next((b for b in blk if b.get('parent_statistic_name')=='Mean'),blk[0])['values']
        for x in v:
            pc=dict(zip(x['percentiles'],x['values'])); mo,da_=map(int,x['time_of_year'].split('-')); i=sum([31,29,31,30,31,30,31,31,30,31,30,31][:mo-1])+da_-1
            try: arr[i]=[round(float(pc[k]),1) for k in('10','25','50','75','90')]
            except Exception: pass
            n=max(n,x.get('sample_count') or 0)
    if any(arr):
        medians[g]=[a[2] if a else None for a in arr]
        mon=[m for m in range(1,13) if sum(1 for i in range(sum([31,29,31,30,31,30,31,31,30,31,30,31][:m-1]),sum([31,29,31,30,31,30,31,31,30,31,30,31][:m])) if arr[i])>=20]
        if len(mon)<12: ginfo[g]={'season':mon,'years':n}
    else: print('  no stats',g,nm)
    if g in gset:
        gauges[g]={'name':sites[g][0],'ll':sites[g][1:3],'da':da,'usgs':g,'url':'https://waterdata.usgs.gov/monitoring-location/'+g+'/'}
        if any(arr): json.dump({'p':arr,'n':n},open(f'{OUT}/stats/{g}.json','w'),separators=(',',':'))
save('gauges',gauges); save('usgs_sites',sites); save('medians',medians); save('gaugeinfo',ginfo)
print('---- flow check (median by month vs range)')
for w in waters:
    g=w['gauge']
    if g and g in medians:
        q=[]
        for m in range(12):
            i0=sum([31,29,31,30,31,30,31,31,30,31,30,31][:m]); v=[x for x in medians[g][i0:i0+30] if x is not None]; q.append(round(sum(v)/len(v)) if v else None)
        print(f"{w['id']:26s} {g} {w['flow']} | {q}")
# ---- species pages
SPK=json.load(open(os.path.join(H,'..','..','data','fish.json')))['sp']; W2={}
def kr(w):
    t=w['type'].lower(); return 'warm' if re.search('warm|prairie',t) else 'tail' if re.search('tailwater|spring creek',t) else 'small' if re.search('small|forest stream|mountain meadow|meadow stream',t) else 'river'
def kl(l): return 'alpine' if l['kind']=='alpine' else 'warm' if (l['el'] or 9000)<5200 else 'lake'
def flist(a,b=[]):
    o=[]
    for nm,main in [(x,1) for x in a]+[(x,0) for x in b]:
        k=F['NAME2'].get(nm)
        if not k: print('  ?species',nm); continue
        e=next((x for x in o if x[0]==k[0]),None)
        if e:
            if k[1] and k[1] not in e[2]: e[2]=(e[2]+' and '+k[1]) if e[2] else k[1]
        else: o.append([k[0],main,k[1]])
    return o
for w in waters: W2[w['id']]={'k':kr(w),'f':flist(w['species'],w['sp2']),'st':[],'sv':None,'n':[],'r':F['RECS'].get(w['id'],[])}
for w in lakes: W2[w['id']]={'k':kl(w),'f':flist(w['sp']),'st':[],'sv':None,'n':[],'r':F['RECS'].get(w['id'],[])}
need={x[0] for v in W2.values() for x in v['f']}; print('species not in either table',[k for k in need if k not in SPK and k not in F['NEW']]); print('no fish',[k for k,v in W2.items() if not v['f']])
save('fish',{'sp':{**{k:v for k,v in F['SP'].items()},**F['NEW']},'w':W2})
save('rules',{'areas':RU['AREAS'],'src':{str(k):v for k,v in RU['SRC'].items()}}); save('seasonal',RU['SEAS'])
print('waters',len(waters),'of',len(R),'lakes',len(lakes),'failed',bad)
