"""Build data/<st>/*.json for Kype. Usage: ST=UT RAW=folder OUT=folder python3 build_st.py
Per-state files: <st>_rivers.py, <st>_lakes.py, <st>_rules.py, <st>_fish.py and st_<st>.py (source adapters)."""
import json,gzip,os,re,sys,math,time,collections,io,base64,urllib.parse,urllib.request
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.join(H,'..')]
import build as B, networkx as nx
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from shapely.geometry import shape,LineString,Point,Polygon
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from shapely.validation import make_valid
from pyproj import Transformer
ST=os.environ['ST']; lo=ST.lower(); RAW=os.environ['RAW']; OUT=os.path.join(os.environ['OUT'],lo); os.makedirs(OUT+'/stats',exist_ok=True)
SN={'UT':'Utah','ID':'Idaho','MT':'Montana'}[ST]
P0={'UT':(39.5,-111.5),'ID':(45,-114.5),'MT':(47,-110)}[ST]
PROJ=f'+proj=tmerc +lat_0={P0[0]} +lon_0={P0[1]} +units=m +ellps=GRS80'
B.to_m=to_m=Transformer.from_crs('EPSG:4326',PROJ,always_xy=True).transform; B.to_ll=to_ll=Transformer.from_crs(PROJ,'EPSG:4326',always_xy=True).transform
def ns(f,**k):
    d={'HERE':H,'__file__':os.path.join(H,f),**k}; exec(open(os.path.join(H,f)).read(),d); return d
R=ns(lo+'_rivers.py')['R']; L=ns(lo+'_lakes.py')['L']; RU=ns(lo+'_rules.py'); F=ns(lo+'_fish.py')
only=os.environ.get('ONLY'); R=[r for r in R if not only or r['id'] in only.split(',')]
def raw(n): return json.load(gzip.open(f'{RAW}/{ST}/{n}.json.gz'))
def save(n,o):
    p=f'{OUT}/{n}.json'; json.dump(o,open(p,'w'),allow_nan=False,separators=(',',':'),ensure_ascii=False); print('  wrote',n,os.path.getsize(p)//1024,'KB',flush=True)
UA={'User-Agent':'Kype fishing map (https://isaiahroeber.github.io/fishing/)'}
def usgs(u,tries=5):
    for i in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read())
        except Exception as e:
            if i==tries-1: print('  fail',u[:110],e); return None
            time.sleep(5+10*i)
def elevs(pts):
    out=[]
    for i in range(0,len(pts),100):
        c=pts[i:i+100]; j=usgs('https://api.open-meteo.com/v1/elevation?'+urllib.parse.urlencode({'latitude':','.join(f'{p[0]:.4f}' for p in c),'longitude':','.join(f'{p[1]:.4f}' for p in c)}))
        out+=[round(x*3.28084) for x in j['elevation']] if j else [None]*len(c); time.sleep(3)
    return out
def merge(a,b): return a+[x for x in b if x not in a]
def rings(g): return [[tuple(p) for p in r] for r in g['rings'] if len(r)>3]
def poly(g): return unary_union([make_valid(Polygon(r)) for r in rings(g)])
def pgeo(g,tol,n=5):
    s=g.simplify(tol); ps=[p for p in (s.geoms if hasattr(s,'geoms') else [s]) if p.geom_type=='Polygon' and not p.is_empty]
    if not ps: return []
    big=max(p.area for p in ps); return [[[round(y,n),round(x,n)] for x,y in p.exterior.coords] for p in ps if p.area>big*.01]
ctx=dict(raw=raw,RAW=RAW,poly=poly,to_m=to_m,to_ll=to_ll,merge=merge,usgs=usgs,elevs=elevs,shape=shape,Point=Point,Polygon=Polygon,LineString=LineString,unary_union=unary_union,transform=transform,STRtree=STRtree,make_valid=make_valid,B=B,F=F,L=L,R=R,json=json,re=re,collections=collections,math=math,pgeo=pgeo)
X=ns('st_'+lo+'.py',**ctx)
# ---- river lines
esc=lambda n:n.replace("'","''")
def nhd(names,bb,extra=''):
    if names==['*']: fs=B.q(B.NHD,where='ftype IN (460,558)',bbox=bb,fields='gnis_name,ftype')
    else: fs=B.q(B.NHD,where='('+' OR '.join("gnis_name='%s'"%esc(n) for n in names)+')'+extra,bbox=bb,fields='gnis_name,ftype')
    return [[tuple(p[:2]) for p in l.coords] for f in fs for l in ([shape(f['geometry'])] if f['geometry']['type']=='LineString' else shape(f['geometry']).geoms)]
def river(r):
    a,b=r['a'],r['b']; la,lo_,rad=r['at']; bb=[lo_-rad*1.3,la-rad,lo_+rad*1.3,la+rad]
    for e in (a,b):
        if isinstance(e,tuple): bb=[min(bb[0],e[1]-.05),min(bb[1],e[0]-.05),max(bb[2],e[1]+.05),max(bb[3],e[0]+.05)]
    ls=nhd(r['nhd'],bb)
    if not ls: raise RuntimeError('no NHD lines '+str(r['nhd']))
    G=nx.DiGraph(); K=lambda c:(round(c[0],5),round(c[1],5)); P={}
    for l in ls:
        for u,v in zip(l,l[1:]):
            u,v=K(u),K(v)
            for n in(u,v): P.setdefault(n,to_m(*n))
            if u!=v: G.add_edge(u,v)
    U=nx.Graph(); U.add_nodes_from(P); U.add_weighted_edges_from([(u,v,math.dist(P[u],P[v])) for u,v in G.edges],weight='w')
    c0=to_m(lo_,la); gaps=0
    comps=sorted(nx.connected_components(U),key=len,reverse=True)
    if not isinstance(a,tuple) and not isinstance(b,tuple):      # whole stream: keep the piece nearest the center and what touches it
        best=min(comps,key=lambda c:min(math.dist(P[n],c0) for n in c)-len(c)*20); keep=set(best)
    else: keep=None
    while True:
        cs=sorted(nx.connected_components(U),key=len,reverse=True)
        if keep: cs.sort(key=lambda c:0 if keep&c else 1)
        if len(cs)<2: break
        base=list(cs[0]); T=STRtree([Point(P[n]) for n in base]); best=None
        for c in cs[1:]:
            for n in [n for n in c if U.degree(n)<=1] or list(c)[:50]:
                i=T.nearest(Point(P[n])); d=math.dist(P[n],P[base[i]])
                if best is None or d<best[0]: best=(d,n,base[i])
        if best[0]>9000 or (keep and best[0]>2500):
            for c in cs[1:]: U.remove_nodes_from(list(c))
            break
        U.add_edge(best[1],best[2],w=best[0]*3+1,gap=best[0])
    P={n:P[n] for n in U}; near=lambda m:min(P,key=lambda n:math.dist(P[n],m)); snap=[0,0]
    ends=[n for n in U if U.degree(n)==1] or list(U)
    heads=[n for n in ends if G.out_degree(n)>=1 and G.in_degree(n)==0]; mouths=[n for n in ends if G.in_degree(n)>=1 and G.out_degree(n)==0]
    def pick(e,other,i):
        if isinstance(e,tuple): m=to_m(e[1],e[0]); n=near(m); snap[i]=round(math.dist(P[n],m)); return n
        if e.startswith('x:'):
            o=nhd([e[2:]],bb); T=STRtree([Point(to_m(*p)) for l in o for p in l]); g=T.geometries; return min(P,key=lambda n:Point(P[n]).distance(g[T.nearest(Point(P[n]))]))
        cand=(heads if e=='head' else mouths) or ends; ref=other if other else max(ends,key=lambda n:0)
        d=nx.single_source_dijkstra_path_length(U,ref,weight='w'); return max((n for n in cand if n in d),key=d.get)
    if a in('head','mouth') and b in('head','mouth'):
        m0=min(mouths or ends,key=lambda n:min(math.dist(P[n],P[x]) for x in heads) if False else 0) if False else None
        d0=nx.single_source_dijkstra_path_length(U,(mouths or ends)[0],weight='w'); hs=[n for n in (heads or ends) if n in d0]; h=max(hs,key=d0.get)
        d1=nx.single_source_dijkstra_path_length(U,h,weight='w'); m=max((n for n in (mouths or ends) if n in d1),key=d1.get); A,Z=(h,m) if a=='head' else (m,h)
    elif a in('head','mouth'): Z=pick(b,None,1); A=pick(a,Z,0)
    else: A=pick(a,None,0); Z=pick(b,A,1)
    p=nx.shortest_path(U,A,Z,weight='w'); g2=[(u,v) for u,v in zip(p,p[1:]) if U[u][v].get('gap',0)>250]
    if g2:                              # fill holes in the named line with whatever stream USGS drew there
        for u,v in g2:
            U.remove_edge(u,v); fb=[min(u[0],v[0])-.015,min(u[1],v[1])-.015,max(u[0],v[0])+.015,max(u[1],v[1])+.015]
            for l in nhd(['*'],fb):
                for x,y in zip(l,l[1:]):
                    x,y=K(x),K(y); P.setdefault(x,to_m(*x)); P.setdefault(y,to_m(*y))
                    if x!=y and not U.has_edge(x,y): U.add_edge(x,y,w=math.dist(P[x],P[y])*2)
            if not nx.has_path(U,u,v): U.add_edge(u,v,w=math.dist(P[u],P[v])*3+1,gap=math.dist(P[u],P[v]))
        p=nx.shortest_path(U,A,Z,weight='w')
    gaps=max([U[u][v].get('gap',0) for u,v in zip(p,p[1:])] or [0])
    # fishable water starts at the dam or inlet: trim ends that run out into a lake
    try:
        W=[make_valid(shape(f['geometry'])) for f in B.q(B.WB,where="ftype IN (390,436) AND areasqkm > 0.05",bbox=[min(q[0] for q in p)-.01,min(q[1] for q in p)-.01,max(q[0] for q in p)+.01,max(q[1] for q in p)+.01],fields='ftype')]
        if W:
            lake=unary_union(W); i,j=0,len(p)-1
            while i<j-2 and lake.contains(Point(p[i])): i+=1
            while j>i+2 and lake.contains(Point(p[j])): j-=1
            p=p[i:j+1]
    except Exception as e: print('  trim',e)
    ln=LineString(p); return ln,transform(to_m,ln),snap,round(gaps)
# ---- ownership from BLM's surface-management tiles
SMA='https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_without_PriUnk/MapServer'
AG={'BLM':('BLM land','Bureau of Land Management'),'USFS':('National forest','US Forest Service'),'NPS':('National park land','National Park Service'),'USFW':('National wildlife refuge','US Fish and Wildlife Service'),'USBR':('Bureau of Reclamation land','Bureau of Reclamation'),'State':(f'State of {SN} land',f'State of {SN}')}
def fetch(u):
    for i in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e:
            if getattr(e,'code',0)==404: return None
            if i==5: raise
            time.sleep(3+5*i)
PAL={}
for l in json.loads(fetch(SMA+'/legend?f=json'))['layers']:
    m=re.search(r'\((\w+)\)',l['layerName']); k=m.group(1) if m else l['layerName']
    for g in l['legend']:
        im=Image.open(io.BytesIO(base64.b64decode(g['imageData']))).convert('RGBA'); c=im.getpixel((im.width//2,im.height//2))
        if c[3]>200: PAL.setdefault(c[:3],k)
Z=13; TC={}; TR=collections.Counter()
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
    return None if d>14 else k
def land_from_tiles(lm,segs):
    n=max(2,int(lm.length//30)); pts=[lm.interpolate(i/n,normalized=True) for i in range(n+1)]; q=[px(*to_ll(p.x,p.y)) for p in pts]
    with ThreadPoolExecutor(6) as ex: list(ex.map(tile,{(int(a//256),int(b//256)) for a,b in q}))
    own=[owner(x) for x in q]
    for i,o in enumerate(own):
        if o: continue
        a,b=pts[max(0,i-1)],pts[min(n,i+1)]; dx,dy=b.x-a.x,b.y-a.y; L_=math.hypot(dx,dy) or 1
        for d,both in((30,False),(60,True),(100,True)):
            s1,s2=[owner(px(*to_ll(pts[i].x+k*d*-dy/L_,pts[i].y+k*d*dx/L_))) for k in(1,-1)]; g=[x for x in(s1,s2) if x in AG]
            if len(g)==2 or (g and not both): own[i]=g[0]; break
    for i in range(1,len(own)): own[i]=own[i-1] if own[i] is None else own[i]
    trib=sum(1 for o in own if o and re.search('BIA|Trib|Indian',str(o)))/len(own)
    cov=unary_union([LineString([to_m(x,y) for y,x in s_['c']]) for s_ in segs if len(s_['c'])>1]).buffer(45) if segs else None
    out=[]; i=0; ok=[o if o in AG and not (cov is not None and cov.contains(p)) else '' for o,p in zip(own,pts)]
    while i<=n:
        k=ok[i]; j=i
        while j<n and ok[j+1]==k: j+=1
        if k and (j-i)*30>=120: out.append({'name':AG[k][0],'mgr':AG[k][1],'acc':'OA','src':'BLM','url':'','mi':round((j-i)*lm.length/n/1609.34,2),'c':B.rnd([(y,x) for x,y in [to_ll(p.x,p.y) for p in pts[i:j+1]]])})
        i=j+1
    return out,trib
WG=X['PAA']           # state access areas: [(polygon, meta)]
def public(bb):
    box=Polygon([(bb[0],bb[1]),(bb[2],bb[1]),(bb[2],bb[3]),(bb[0],bb[3])]); ps=[(g,m) for g,m in WG if g.intersects(box)]
    for f in B.q(B.PADUS,where="Pub_Access IN ('OA','RA') AND (Category='Fee' OR Category='Easement')",bbox=bb,fields='Unit_Nm,Pub_Access,MngNm_Desc,MngTp_Desc,Category'):
        if f.get('geometry'):
            p=f['properties']; ps.append((make_valid(shape(f['geometry'])),{'name':(p.get('Unit_Nm') or '').strip(),'mgr':p.get('MngNm_Desc') or p.get('MngTp_Desc') or '','acc':p.get('Pub_Access'),'src':'PAD-US'}))
    return ps
FAC=X['FAC']; fpt=[(x,Point(to_m(x['ll'][1],x['ll'][0]))) for x in FAC]
prev=json.load(open(f'{RAW}/{lo}/waters.json')) if os.path.exists(f'{RAW}/{lo}/waters.json') else []; PV={w['id']:w for w in prev}
KEY=lambda r:json.dumps([r['nhd'],r['at'],r['a'],r['b']]+([r['corr']] if r.get('corr') else [])); waters=[]; bad=[]; gset=set()
for r in R:
    for k in('gauge','near'):
        if r.get(k): gset.add(r[k])
    o=PV.get(r['id']); w={k:v for k,v in r.items() if k not in('a','b','at','nhd','corr')}
    if o and o.get('key')==KEY(r) and not os.environ.get('FRESH'): w.update({k:o[k] for k in('geo','mi','pubmi','pub','spots','snap','key','trib')})
    else:
        try:
            ll,lm,snap,gap=river(r); b=ll.bounds; bb=[b[0]-.01,b[1]-.01,b[2]+.01,b[3]+.01]
            segs,mi,pub=B.public_segments(ll,lm,public(bb)); more,trib=land_from_tiles(lm,segs); segs+=more; pub=round(sum(x['mi'] for x in segs),2)
        except Exception as e: print('!!',r['id'],repr(e)[:200],flush=True); bad.append(r['id']); continue
        for s in segs:
            if re.search(r'Institutional Trust|SITLA|Trust Lands? Admin|Endowment|School Trust|State Trust|Department Of Lands',s['name'],re.I): s['name']='State trust land'
            s['name']=re.sub(r'\s+\d{2,5}$','',re.sub(r'^Utah State Department of Wildlife.*','Utah DWR land',s['name']))
            if len(s['c'])>2: s['c']=[[round(x,5),round(y,5)] for x,y in LineString(s['c']).simplify(.0001).coords]
        buf=lm.buffer(400); near=[]
        for x,p in fpt:
            if buf.contains(p) or x.get('id')==r['id']: near.append({'n':x['n'],'w':x['w'],'ll':x['ll'],'a':x['t'],'pr':x['o'],'u':x.get('u',''),'d':round(lm.project(p)/1609.34,2)})
        near.sort(key=lambda x:x['d']); keep=[]
        for x in near:
            q=next((k for k in keep if x['n']==k['n'] or math.dist(to_m(k['ll'][1],k['ll'][0]),to_m(x['ll'][1],x['ll'][0]))<200),None)
            if q:
                if x['a'].lower() not in q['a'].lower(): q['a']+=', '+x['a'].lower()
            else: keep.append(x)
        
        if r.get('corr'):
            n_,m_,u_=r['corr']; segs=[{'name':n_,'mgr':m_,'acc':'OA','src':'curated','url':u_,'mi':mi,'c':[[round(y,5),round(x,5)] for x,y in ll.simplify(.0001).coords]}]; pub=mi
        cs=list(ll.simplify(.0001).coords); w.update(geo=B.rnd([(y,x) for x,y in cs]),mi=mi,pubmi=min(pub,mi),pub=segs,spots=keep[:40],snap=snap+[gap],key=KEY(r),trib=round(trib,2))
    w.update(river=[r['name']],sp2=[],rib=r.get('rib',''),ribs=[],gm=False,state=ST,area=r.get('area') or ('res' if r.get('res')==1 else 'state'),regs=RU['REGS'].get(r['id'],[]))
    waters.append(w); print(f"{r['id']:28s} {w['mi']:6.1f} mi pub {w['pubmi']:6.1f} trib {w['trib']} spots {len(w['spots']):3d} snap/gap {w['snap']} pts {len(w['geo'])}",flush=True)
save('waters',waters)
# ---- lakes
lakes=[]
for l in L:
    try:
        g=X['lake_poly'](l); 
        if g is None:
            n,la,lo_=l['nhd']; fs=[]
            for rad in(.03,.12):
                fs=[f for f in B.q(B.WB,where="gnis_name='%s'"%esc(n),bbox=[lo_-rad,la-rad,lo_+rad,la+rad],fields='gnis_name,ftype,areasqkm')]
                if fs: break
            if not fs:
                c=[(shape(f['geometry']),f['properties']) for f in B.q(B.WB,where="ftype IN (390,436)",bbox=[lo_-.012,la-.009,lo_+.012,la+.009],fields='gnis_name,ftype,areasqkm')]
                print('  ?',l['id'],'near:',[(p.get('gnis_name') or p.get('GNIS_NAME'),round(g_.area*1e4,2),[round(v,4) for v in g_.centroid.coords[0]]) for g_,p in c][:8])
                c=[g_ for g_,p in c if g_.distance(Point(lo_,la))<.0025]; g=max(c,key=lambda x:x.area) if c else None
            else: g=min([make_valid(shape(f['geometry'])) for f in fs],key=lambda x:x.distance(Point(lo_,la)))
        if g is None: print('!! no outline',l['id']); g=Point(l['nhd'][2],l['nhd'][1]).buffer(.0015); l['noout']=1
        gm=transform(to_m,g); ac=round(gm.area/4046.86); big=max([p for p in (g.geoms if hasattr(g,'geoms') else [g])],key=lambda p:p.area); rp=big.representative_point(); ll=[round(rp.y,5),round(rp.x,5)]
        ramps=[{'n':x['n'],'p':x['o'],'ll':x['ll']} for x,p in fpt if 'ramp' in x['t'].lower() and gm.distance(p)<800][:10]
        acc=[{'n':x['n'],'a':x['t'],'ll':x['ll']} for x,p in fpt if 'ramp' not in x['t'].lower() and gm.distance(p)<600][:12]
        w={k:v for k,v in l.items() if k not in('nhd','add','only','wid','wid2','noout')}
        w.update(wc=l.get('wid2') or (l['wid'] if X['has'](l) else l['id']),ll=ll,c=ll,el=l.get('el'),acres=ac if not l.get('noout') else None,sp=X['lake_sp'](l),depth=l.get('depth'),ice=l.get('ice') or 'Allowed',area=l.get('area') or ('res' if l.get('res') else 'state'),priv=False,regs=RU['LREGS'].get(l['id'],[]),rg=[],ramps=ramps,acc=acc,dwr=None,gm=False,rib=l.get('rib',''),state=ST,poly=pgeo(g,.00004 if ac<100 else .0001 if ac<1500 else .0004),**X['lake_more'](l))
        lakes.append(w)
    except Exception as e: print('!! lake',l['id'],repr(e)[:200]); bad.append(l['id'])
oel={w['id']:w['el'] for w in (json.load(open(f'{RAW}/{lo}/lakes.json')) if os.path.exists(f'{RAW}/{lo}/lakes.json') else [])}
for w in lakes: w['el']=w['el'] or oel.get(w['id'])
miss=[w for w in lakes if not w['el']]
for w,e in zip(miss,elevs([w['ll'] for w in miss])): w['el']=e
for w in lakes: print(f"{w['id']:22s} {w['el']} ft {w['acres']} ac {w['ll']} ramps {len(w['ramps'])} {','.join(w['sp'])}")
save('lakes',lakes)
sp=X['spots'](); print('lake spots',len(sp),'access',len(FAC))
osp={s['wc']:s['e'] for s in (json.load(open(f'{RAW}/{lo}/spots.json')) if os.path.exists(f'{RAW}/{lo}/spots.json') else []) if s.get('wc') and s.get('e')}
for s in sp: s['e']=s.get('e') or osp.get(s['wc'])
m=[s for s in sp if not s['e']]
for s,e in zip(m,elevs([s['ll'] for s in m])): s['e']=e
for s in sp: s['k']='alpine' if (s['e'] or 0)>X['ALP'] else 'low'
groups=[]
for x in FAC:
    o=next((g for g in groups if g['n']==x['n'] and abs(g['ll'][0]-x['ll'][0])<.02 or abs(g['ll'][0]-x['ll'][0])<.0015 and abs(g['ll'][1]-x['ll'][1])<.002),None)
    if o:
        if x['t'].lower() not in o['f']: o['f'].append(x['t'].lower())
    else: groups.append({k:v for k,v in {'n':x['n'],'w':x['w'],'t':'Access','o':x['o'],'f':[x['t'].lower()],'nt':x.get('nt'),'u':x.get('u'),'ll':x['ll']}.items() if v})
save('spots',sp+groups); save('ramps',[{'n':x['n'],'p':x['w'],'m':x['o'],'w':'','ll':x['ll']} for x in FAC if 'ramp' in x['t'].lower()])
save('paa',[dict({k:v for k,v in {'n':m['name'],'m':m['mgr'],'nt':m.get('nt'),'u':m.get('url')}.items() if v},g=pgeo(g,.0002,4)) for g,m in WG])
# ---- other fishing streams, minus the featured ones
ft=unary_union([LineString([to_m(x,y) for y,x in w['geo']]).buffer(70) for w in waters if len(w['geo'])>1]) if waters else Point(0,0)
from shapely.prepared import prep
FT=prep(ft); out=[]
for s in X['streams']():
    gs=[]
    for l in s['ls']:
        if len(l)<2: continue
        a=LineString(l); mid=Point(to_m(*a.interpolate(.5,normalized=True).coords[0]))
        if FT.contains(mid): continue
        q=[(round(y*1e4),round(x*1e4)) for x,y in a.simplify(X.get('STOL',.0008)).coords]; o=[*q[0]]
        for p,n in zip(q,q[1:]):
            if n!=p: o+=[n[0]-p[0],n[1]-p[1]]
        if len(o)>3: gs.append(o)
    if gs: out.append({k:v for k,v in {**s,'g':gs}.items() if k!='ls' and v not in(None,'',0)})
for o in out: o.setdefault('s',[]); o.setdefault('c','')
save('streams',out); print('streams',len(out))
# ---- gauges
rows={}
for k in('iv','dv'):
    for ln in open(f'{RAW}/{ST}/usgs_{k}.txt'):
        c=ln.rstrip('\n').split('\t')
        if c[0]=='USGS': rows['USGS-'+c[1]]=c
def title(s):
    s=re.sub(r'\s+',' ',s).title(); s=re.sub(r',? (Wy|Wyo|Mt|Ut|Utah|Id|Idaho|Co|Mont|Montana)\.?$','',s); s=re.sub(r' @ ',' at ',s)
    for a,b in((' Nr ',' near '),(' Near ',' near '),(' Ab ',' above '),(' Abv ',' above '),(' Above ',' above '),(' Bl ',' below '),(' Below ',' below '),(' At ',' at '),(' Blw ',' below '),(' Riv ',' River '),(' R ',' River '),(' Res,',' Reservoir,'),(' Res ',' Reservoir '),(' Cr ',' Creek '),(' Crk ',' Creek '),(' Fk ',' Fork '),('Sf ','South Fork '),('Nf ','North Fork '),('Mf ','Middle Fork '),('Ef ','East Fork '),(' C ',' Creek '),(' To ',' to '),(' Of ',' of ')): s=s.replace(a,b)
    return s
NN=lambda s:re.sub(r'\bNaN\b','null',s)
old=lambda n:json.loads(NN(open(f'{RAW}/{lo}/{n}.json').read())) if os.path.exists(f'{RAW}/{lo}/{n}.json') else {}
og,om,oi,os_=old('gauges'),old('medians'),old('gaugeinfo'),old('usgs_sites'); sites={}; gauges={}; medians={}; ginfo={}; DM=[31,29,31,30,31,30,31,31,30,31,30,31]
for g in sorted(set(rows)|gset):
    sf=f'{RAW}/{lo}/stats/{g}.json'
    if g in os_ and (g not in gset or g in og):
        sites[g]=[title(rows[g][2])]+os_[g][1:] if g in rows else os_[g]
        if g in om: medians[g]=om[g]
        if g in oi: ginfo[g]=oi[g]
        if g in gset:
            gauges[g]=dict(og[g],name=sites[g][0])
            if os.path.exists(sf): open(f'{OUT}/stats/{g}.json','w').write(re.sub(r'\[[^\[\]]*null[^\[\]]*\]','null',NN(open(sf).read())))
        continue
    if g in rows: c=rows[g]; nm,la,lo_=c[2],float(c[4]),float(c[5])
    else:
        j=usgs('https://api.waterdata.usgs.gov/ogcapi/v0/collections/monitoring-locations/items/'+g+'?f=json')
        if not j or 'properties' not in j: print('!! gauge missing',g); continue
        nm=j['properties']['monitoring_location_name']; lo_,la=j['geometry']['coordinates'][:2]
    sites[g]=[title(nm),round(la,5),round(lo_,5),None]
    d=usgs('https://api.waterdata.usgs.gov/statistics/v0/observationNormals?'+urllib.parse.urlencode({'monitoring_location_id':g,'parameter_code':'00060','computation_type':'percentile','normal_type':'DOY','page_size':1000})); time.sleep(.6)
    arr=[None]*366; n=0
    if d and d.get('features'):
        blk=d['features'][0]['properties']['data']; v=next((b for b in blk if b.get('parent_statistic_name')=='Mean'),blk[0])['values']
        for x in v:
            pc=dict(zip(x['percentiles'],x['values'])); mo,da=map(int,x['time_of_year'].split('-')); i=sum(DM[:mo-1])+da-1
            try: a_=[round(float(pc[k]),1) for k in('10','25','50','75','90')]; arr[i]=a_ if all(z==z for z in a_) else None
            except Exception: pass
            n=max(n,x.get('sample_count') or 0)
    if any(arr):
        medians[g]=[a[2] if a else None for a in arr]; mon=[m for m in range(1,13) if sum(1 for i in range(sum(DM[:m-1]),sum(DM[:m])) if arr[i])>=20]
        if len(mon)<12: ginfo[g]={'season':mon,'years':n}
    if g in gset:
        gauges[g]={'name':sites[g][0],'ll':sites[g][1:3],'da':None,'usgs':g,'url':'https://waterdata.usgs.gov/monitoring-location/'+g+'/'}
        if any(arr): json.dump({'p':arr,'n':n},open(f'{OUT}/stats/{g}.json','w'),separators=(',',':'))
        else: print('  no stats',g,nm)
save('gauges',gauges); save('usgs_sites',sites); save('medians',medians); save('gaugeinfo',ginfo)
print('---- flow check (median by month vs range)')
for w in waters:
    g=w['gauge']
    if g and g in medians: print(f"{w['id']:26s} {g[5:]} {w['flow']} | {[ (lambda v: round(sum(v)/len(v)) if v else None)([x for x in medians[g][sum(DM[:m]):sum(DM[:m])+30] if x is not None]) for m in range(12)]}")
# ---- species pages
SPK=json.load(open(os.path.join(H,'..','..','data','fish.json')))['sp']; W2={}
def kr(w):
    t=w['type'].lower(); return 'warm' if re.search('warm|prairie',t) else 'tail' if re.search('tailwater|spring creek',t) else 'small' if re.search('small|forest stream|mountain meadow|meadow stream',t) else 'river'
def kl(l): return 'alpine' if l['kind']=='alpine' else 'warm' if (l['el'] or 9000)<X['WARM'] else 'lake'
def flist(a):
    o=[]
    for nm in a:
        k=F['NAME'].get(nm)
        if not k: print('  ?species',nm); continue
        e=next((x for x in o if x[0]==k[0]),None)
        if e:
            if k[1] and k[1] not in e[2]: e[2]=(e[2]+' and '+k[1]) if e[2] else k[1]
        else: o.append([k[0],1,k[1]])
    return o
for w in waters: W2[w['id']]={'k':kr(w),'f':flist(w['species']),'st':[],'sv':None,'n':F.get('NOTES',{}).get(w['id'],[]),'r':F['RECW'].get(w['id'],[])}
for w in lakes: W2[w['id']]={'k':kl(w),'f':flist(w['sp']),'st':[],'sv':None,'n':F.get('NOTES',{}).get(w['id'],[]),'r':F['RECW'].get(w['id'],[])}
need={x[0] for v in W2.values() for x in v['f']}; print('species not in either table',[k for k in need if k not in SPK and k not in F['NEWF']]); print('no fish',[k for k,v in W2.items() if not v['f']])
print('sizes missing',sorted({(x[0],v['k']) for v in W2.values() for x in v['f'] if v['k'] not in (SPK.get(x[0]) or F['NEWF'].get(x[0]) or {'sz':{}})['sz']}))
save('fish',{'sp':{**F['SPC'],**F['NEWF']},'w':W2,'asof':F['ASOF']}); save('rules',{'areas':RU['AREAS'],'src':RU['SRC']}); save('seasonal',RU['SEAS'])
print('waters',len(waters),'of',len(R),'lakes',len(lakes),'of',len(L),'failed',bad)
