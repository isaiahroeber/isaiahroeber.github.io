"""Trails for five states: USGS National Digital Trails, stitched by name, with climb and the waters each one reaches.
Writes trails/<lat>_<lng>.json (one per square degree) and trails/index.json."""
import os,sys,json,re,math,time,collections,io,glob,gzip
from concurrent.futures import ThreadPoolExecutor
import numpy as np,shapely,shapely.ops,networkx as nx
from shapely import STRtree
from pyproj import Transformer
from PIL import Image
from net import js,get
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../data/'; O=os.environ['OUT']; OUT=O+'/trails'; TMP=os.environ.get('RUNNER_TEMP','/tmp')
os.makedirs(OUT,exist_ok=True); [os.remove(f) for f in glob.glob(OUT+'/*')]
J=lambda p: json.load(open(p)); t0=time.time(); say=lambda *a: print(round(time.time()-t0),*a,flush=True)
TO=Transformer.from_crs(4326,5070,always_xy=True); FR=Transformer.from_crs(5070,4326,always_xy=True)
FT=3.28084; MI=1609.344
# ---- outlines
src=open(H+'/../../states.js').read(); P=[]
for m in re.finditer(r'poly: (\[\[\[.*?\]\]\])',src): P+=[shapely.Polygon([(b,a) for a,b in r]) for r in json.loads(m[1])]
P.append(shapely.box(-109.06,36.99,-102.04,41.01)); AREA=shapely.union_all([p.buffer(.03) for p in P]); shapely.prepare(AREA); say('outlines',len(P),AREA.bounds)
# ---- download
U='https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer/37/query'
F='objectid,name,maplabel,trailnumber,trailtype,routetype,hikerpedestrian,bicycle,packsaddle,motorcycle,ohvover50inches,ohvisorunder50inches,primarytrailmaintainer,sourceoriginator,lengthmiles'
RAW=TMP+'/trails_raw.json.gz'
def cell(c):
    a,b=c; o=[]; last=-1
    while True:
        d=js(U,dict(where=f'objectid>{last}',geometry=f'{b},{a},{b+1},{a+1}',geometryType='esriGeometryEnvelope',inSR=4326,outSR=4326,outFields=F,orderByFields='objectid',resultRecordCount=1000,geometryPrecision=6,f='json'),tries=8)
        fs=d.get('features',[]); o+=[(f['attributes'],f['geometry']['paths']) for f in fs if f.get('geometry')]
        if not fs or (len(fs)<1000 and not d.get('exceededTransferLimit')): return o
        last=max(f['attributes']['objectid'] for f in fs)
cells=[(a,b) for a in range(36,50) for b in range(-118,-101) if AREA.intersects(shapely.box(b,a,b+1,a+1))]
R={}
with ThreadPoolExecutor(4) as ex:
    for i,o in enumerate(ex.map(cell,cells)):
        for a,p in o: R[a['objectid']]=(a,p)
        if i%15==0: say('cell',i,'of',len(cells),'segments',len(R))
say('segments',len(R)); print(collections.Counter(a['trailtype'] for a,_ in R.values()),collections.Counter(a['routetype'] for a,_ in R.values()),collections.Counter(a['sourceoriginator'] for a,_ in R.values()).most_common(25))
# ---- names
SMALLW={'of','the','to','and','at','in','on','a'}
def title(s):
    s=re.sub(r'\s+',' ',s).strip(' -')
    if s.isupper() or s.islower(): s=' '.join(w.lower() if i and w.lower() in SMALLW else w if re.fullmatch(r'[IVX]{2,}|[A-Z]{1,2}\d+|CDT|CDNST|NRT|ATV|OHV|XC|BLM|NF|SF|EF|WF|MF',w) else re.sub(r"[A-Za-z]+('[A-Za-z]+)?",lambda m:m[0].capitalize(),w) for i,w in enumerate(s.split(' ')))
    s=re.sub(r'\bCr\b\.?','Creek',s); s=re.sub(r'\bLk\b\.?','Lake',s); s=re.sub(r'\bTr\b\.?$','Trail',s); s=re.sub(r'\bMtn?\b\.?','Mountain',s) if not re.match(r'Mt\b',s) else s
    return s
BAD=re.compile(r'^(unknown|unnamed.*|n/?a|none|null|no name|trail|connector|non-?system.*|social.*|user created.*|\d+(\.\d+)?|sidewalk.*|winter.*|.*\b(snowmobile|groomed|nordic|ski)\b.*)$',re.I)
yes=lambda v: str(v or '').lower().startswith('y')
G=collections.defaultdict(list); skip=collections.Counter()
for a,p in R.values():
    if (a['trailtype'] or 'Terra Trail')!='Terra Trail': skip[a['trailtype']]+=1; continue
    n=(a['name'] or a['maplabel'] or '').strip(); no=(a['trailnumber'] or '').strip()
    if re.search(r'\b(snowmobile|groomed|nordic|ski trail)\b',n,re.I): skip['winter']+=1; continue
    n='' if BAD.match(n) else title(n); k=re.sub(r'\W|trail','',n.lower())
    for q in p:
        if len(q)>1: G[k or '#'+no if (k or no) else ''].append((np.array(q,float),a,n,no))
say('names',len(G),'nameless pieces',len(G.get('',[])),dict(skip))
# ---- waters
WL=[]   # point lakes: lat,lng,radius m,name,fish,id
for st in('co','wy','ut','id','mt'):
    p=D if st=='co' else D+st+'/'
    for l in J(p+'lakes.json'):
        c=l.get('c') or l['ll']; po=[shapely.Polygon([(b,a) for a,b in r]) for r in (l.get('poly') or []) if len(r)>3]; WL.append((c,None if po else math.sqrt((l.get('acres') or 5)*4047/math.pi),l['name'],1,l['id'],po,l.get('acres') or 5))
    for s in J(p+'spots.json'):
        if s['t']=='Water Body': WL.append((s['ll'],90,s.get('n') or s.get('w'),1,0,None,0))
for f in glob.glob(D+'all/*_*.json'):
    for x in J(f)['l']:
        if x[3] or (x[5]==1) or (x[2]>=3 and x[4]>8500): WL.append(((x[0],x[1]),math.sqrt(x[2]*4047/math.pi),x[3] or '',1 if x[5]==1 else 0,0,None,x[2]))
def geo(w):
    if w[5]:
        g=shapely.make_valid(shapely.union_all([shapely.make_valid(q) for q in w[5]])); return shapely.transform(g,lambda c:np.column_stack(TO.transform(c[:,0],c[:,1])))
    return shapely.Point(*TO.transform(w[0][1],w[0][0])).buffer(w[1])
LG=np.array([geo(w) for w in WL]); LT=STRtree(LG); KS=[]; KG=[]
for st in('co','wy','ut','id','mt'):
    p=D if st=='co' else D+st+'/'
    for w in J(p+'waters.json'): KS.append((w['name'],w['id'])); KG.append([(q[1],q[0]) for q in w['geo']])
    if st!='co':
        for x in J(p+'streams.json'):
            for f in x['g']:
                y,z=f[0],f[1]; o=[(z/1e4,y/1e4)]
                for i in range(2,len(f),2): y+=f[i]; z+=f[i+1]; o.append((z/1e4,y/1e4))
                if len(o)>1: KS.append((x['n'],0)); KG.append(o)
for s in J(D+'spots.json'):      # Colorado lists fish by point, not by stream line
    if s['t']=='Stream or River': KS.append((s.get('w') or s.get('n'),0)); KG.append([(s['ll'][1],s['ll'][0]),(s['ll'][1]+1e-5,s['ll'][0])])
PT={i for i,c in enumerate(KG) if len(c)==2 and abs(c[0][0]-c[1][0])<2e-5}
SG=[];SI=[]
for i,c in enumerate(KG):
    c=np.array(c); c=np.column_stack(TO.transform(c[:,0],c[:,1]))
    for k in range(0,len(c)-1,8): SG.append(shapely.LineString(c[k:k+9])); SI.append(i)
SG=np.array(SG); ST=STRtree(SG); say('lakes',len(WL),'stream pieces',len(SG))
# ---- stitch
T=[]   # trails: dict(name,no,uses,lines(list of xy arrays in m),main)
def stitch(rows):
    seg=[np.column_stack(TO.transform(r[0][:,0],r[0][:,1])) for r in rows]; seen=set(); keep=[]
    for i,s in enumerate(seg):
        L=float(np.hypot(*np.diff(s,axis=0).T).sum())
        if L<3: continue
        k=(tuple(np.round((s[0]+s[-1])/20)),round(L/15)); 
        if k in seen: continue
        seen.add(k); keep.append(i)
    if not keep: return
    ends=np.array([e for i in keep for e in(seg[i][0],seg[i][-1])]); tr=STRtree(shapely.points(ends)); q=tr.query(shapely.points(ends),predicate='dwithin',distance=45)
    g=nx.Graph(); g.add_nodes_from(range(len(ends))); g.add_edges_from((int(a),int(b)) for a,b in zip(*q) if a<b); node={}
    for c,cc in enumerate(nx.connected_components(g)):
        for n in cc: node[n]=c
    M=nx.MultiGraph()
    for j,i in enumerate(keep): M.add_edge(node[2*j],node[2*j+1],i=i,w=float(np.hypot(*np.diff(seg[i],axis=0).T).sum()))
    for cc in nx.connected_components(M):
        sub=M.subgraph(cc); ids=[d['i'] for *_,d in sub.edges(data=True)]; tot=sum(d['w'] for *_,d in sub.edges(data=True)); loop=False
        if all(d==2 for _,d in sub.degree()) and sub.number_of_edges()<400:
            loop=True; path=[(u,v,k) for u,v,k in nx.eulerian_circuit(sub,keys=True)]
        else:
            s=next(iter(cc)); d=nx.single_source_dijkstra_path_length(sub,s,weight='w'); a=max(d,key=d.get); dd,pp=nx.single_source_dijkstra(sub,a,weight='w'); b=max(dd,key=dd.get); pp=pp[b]
            path=[(u,v,min(sub[u][v],key=lambda k:sub[u][v][k]['w'])) for u,v in zip(pp,pp[1:])]
            if not path: path=[(s,s,k) for k in list(sub[s][s])[:1]] if sub.has_edge(s,s) else []
        if not path: continue
        out=[]; used=set()
        for u,v,k in path:
            i=sub[u][v][k]['i']; used.add(i); s=seg[i]
            if out and np.hypot(*(s[0]-out[-1][-1]))>np.hypot(*(s[-1]-out[-1][-1])): s=s[::-1]
            elif not out and len(path)>1:
                n=seg[sub[path[1][0]][path[1][1]][path[1][2]]['i']]; e=[n[0],n[-1]]
                if min(np.hypot(*(s[0]-x)) for x in e)<min(np.hypot(*(s[-1]-x)) for x in e): s=s[::-1]
            out.append(s)
        yield np.concatenate(out),[seg[i] for i in ids if i not in used],tot,loop,ids
for k,rows in G.items():
    if k=='':
        for r in rows: T.append((np.column_stack(TO.transform(r[0][:,0],r[0][:,1])),[],None,False,[r]))
        continue
    for main,rest,tot,loop,ids in stitch(rows): T.append((main,rest,tot,loop,[rows[i] for i in ids]))
say('stitched',len(T))
# ---- keep what an angler could use
C=[]
for main,rest,tot,loop,rr in T:
    L=float(np.hypot(*np.diff(main,axis=0).T).sum()); tot=tot or L
    if L<60: continue
    ml=shapely.simplify(shapely.LineString(main),7); al=[ml]+[shapely.simplify(shapely.LineString(r),7) for r in rest]; whole=shapely.multilinestrings(al) if len(al)>1 else ml
    c=ml.centroid; lo,la=FR.transform(c.x,c.y)
    if not AREA.contains(shapely.Point(lo,la)): continue
    W=[]; seenw=[]
    hit=LT.query(whole,predicate='dwithin',distance=130)
    for j in sorted(hit,key=lambda j:(WL[j][4]==0,-WL[j][3],WL[j][2]=='')):
        w=WL[j]; g=LG[j]; pc=shapely.Point(*TO.transform(w[0][1],w[0][0]))
        if any(pc.distance(s)<max(120,r) for s,r in seenw): continue
        seenw.append((pc,math.sqrt(max(w[6],2)*4047/math.pi)))
        at=None if loop or ml.distance(g)>130 else ml.project(shapely.ops.nearest_points(ml,g)[0])/MI
        W.append([w[2],w[3],at,round(w[0][0],4),round(w[0][1],4),w[4]])
    sm=collections.defaultdict(float)
    for j in ST.query(whole,predicate='dwithin',distance=250):
        pt=SI[j] in PT
        if not pt and whole.distance(SG[j])>90: continue
        x=200 if pt else whole.intersection(SG[j].buffer(90,quad_segs=2)).length
        sm[SI[j]]+=x
    byn={}
    for i,x in sm.items():
        n,wid=KS[i]; o=byn.setdefault(n,[0,0]); o[0]+=x; o[1]=o[1] or wid
    R2=sorted(([title(n),min(round(x/MI,1),round(tot/MI,1)),wid] for n,(x,wid) in byn.items() if x>150),key=lambda r:-r[1])[:6]
    r0=rr[0]; name=collections.Counter(r[2] for r in rr).most_common(1)[0][0]; no=collections.Counter(r[3] for r in rr).most_common(1)[0][0]
    if not name and not no and not (W and L>150) and not (R2 and L>800): continue
    if not W and not R2 and L<800: continue
    A=[r[1] for r in rr]; f=lambda k:sum(yes(a[k]) for a in A)*2>len(A); no_=lambda k: sum(str(a[k] or '').lower().startswith('n') for a in A)*2>len(A)
    use=('h' if not no_('hikerpedestrian') else '')+('b' if f('bicycle') else '')+('s' if f('packsaddle') else '')+('m' if f('motorcycle') or f('ohvisorunder50inches') or f('ohvover50inches') else '')
    if 'h' not in use and 'm' not in use: continue
    C.append(dict(n=name,no=no if no!=name else '',ml=ml,al=al,L=L,tot=tot,loop=loop,W=W,S=R2,use=use,who=collections.Counter(a['primarytrailmaintainer'] or a['sourceoriginator'] or '' for a in A).most_common(1)[0][0]))
say('kept',len(C),'reach a lake',sum(1 for c in C if c['W']),'reach a stream',sum(1 for c in C if c['S']))
# ---- elevation
Z=12; N=2**Z*256
def px(xy):
    lo,la=FR.transform(xy[:,0],xy[:,1]); x=(lo+180)/360*N; y=(1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*N; return x,y
for c in C:
    k=int(min(4000,max(8,c['L']/25))); d=np.linspace(0,c['ml'].length,k); c['pts']=shapely.get_coordinates(shapely.line_interpolate_point(c['ml'],d)); c['px']=px(c['pts'])
need={(int(x)//256,int(y)//256) for c in C for x,y in zip(*c['px'])}; need|={(a+1,b) for a,b in need}|{(a,b+1) for a,b in need}; say('elevation tiles',len(need))
def tile(t):
    try:
        a=np.asarray(Image.open(io.BytesIO(get(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{t[0]}/{t[1]}.png'))).convert('RGB'),float); return t,np.round((a[...,0]*256+a[...,1]+a[...,2]/256-32768)*4).astype(np.int16)
    except Exception as e: return t,None
DEM={}
with ThreadPoolExecutor(32) as ex:
    for i,(t,a) in enumerate(ex.map(tile,sorted(need))):
        DEM[t]=a
        if i%4000==0: say('  tiles',i)
say('missing tiles',sum(a is None for a in DEM.values()))
def elev(x,y):
    x=x-.5;y=y-.5;ix=np.floor(x).astype(int);iy=np.floor(y).astype(int);fx=x-ix;fy=y-iy;z=np.zeros(len(x))
    def at(i,j):
        o=np.empty(len(i))
        for n,(a,b) in enumerate(zip(i,j)):
            t=DEM.get((a//256,b//256)); o[n]=np.nan if t is None else t[b%256,a%256]/4
        return o
    return at(ix,iy)*(1-fx)*(1-fy)+at(ix+1,iy)*fx*(1-fy)+at(ix,iy+1)*(1-fx)*fy+at(ix+1,iy+1)*fx*fy
def climb(z,t=6):     # count a rise only once it passes 6 m, so map noise doesn't add up
    up=dn=0; ref=hi=lo=z[0]; d=0
    for v in z[1:]:
        if d>=0:
            if v>hi: hi=v
            elif hi-v>t:
                if d==1: up+=hi-ref
                elif hi-ref>t: up+=hi-ref
                ref=hi; lo=v; d=-1; continue
        if d<=0:
            if v<lo: lo=v
            elif v-lo>t: dn+=ref-lo; ref=lo; hi=v; d=1
    if d==1: up+=hi-ref
    elif d==0: up+=max(0,z[-1]-z[0]); dn+=max(0,z[0]-z[-1])
    else: dn+=ref-lo
    return up,dn
def enc(l):
    c=shapely.get_coordinates(l); lo,la=FR.transform(c[:,0],c[:,1]); a=np.round(np.column_stack([la,lo])*1e5).astype(int); d=np.vstack([a[:1],np.diff(a,axis=0)]); return d.ravel().tolist()
CELL=collections.defaultdict(list); st=collections.Counter()
for i,c in enumerate(C):
    z=elev(*c['px']); ok=~np.isnan(z); e=None
    if ok.mean()>.95 and len(z)>4:
        z=np.interp(np.arange(len(z)),np.flatnonzero(ok),z[ok]); w=min(5,len(z)//2*2-1); z=np.convolve(np.pad(z,w//2,mode='edge'),np.ones(w)/w,'valid')
        flip=not c['loop'] and z[-1]<z[0]
        if flip:
            z=z[::-1]; c['ml']=shapely.reverse(c['ml'])
            for x in c['W']: x[2]=None if x[2] is None else c['L']/MI-x[2]
        up,dn=climb(z); m=int(min(40,max(6,c['L']/160))); pr=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(z)),z)*FT; e=[int(round(up*FT,-1)),int(round(dn*FT,-1)),int(round(z.min()*FT)),int(round(z.max()*FT)),[int(round(v/10)) for v in pr]]
    W=[[x[0],x[1],-1 if x[2] is None else round(x[2],1),x[3],x[4]]+([x[5]] if x[5] else []) for x in sorted(c['W'],key=lambda x:(x[2] is None,x[2] or 0))][:25]
    r=[i,c['n'],c['no'],c['use'],c['who'],round(c['L']/MI,2),round(c['tot']/MI,2) if c['tot']>c['L']*1.05 else 0,1 if c['loop'] else 0,e or 0,W,c['S'],[enc(c['ml'])]+[enc(shapely.simplify(l,10)) for l in c['al'][1:]]]
    st['miles']+=c['L']/MI; pts=np.vstack([shapely.get_coordinates(l) for l in c['al']]); lo,la=FR.transform(pts[:,0],pts[:,1])
    for k in {(math.floor(a),math.floor(b)) for a,b in zip(la,lo)}: CELL[k].append(r)
nm=[]; SP=dict(zip(re.findall(r'^([A-Z]{2}): \{',src,re.M),P)); ids=set()
for (a,b),l in CELL.items():
    for r in l:
        if r[0] in ids or not r[1] or not(r[9] or r[10] or r[5]>=1): continue
        ids.add(r[0]); y,x=r[11][0][0]/1e5,r[11][0][1]/1e5; nm.append([r[0],r[1],f'{a}_{b}',round(r[5],1),next((k for k,g in SP.items() if g.contains(shapely.Point(x,y))),'CO')])
nm.sort(key=lambda x:(x[1],-x[3])); json.dump(nm,open(OUT+'/names.json','w'),separators=(',',':'),ensure_ascii=False); say('search names',len(nm),collections.Counter(x[4] for x in nm))
for (a,b),l in CELL.items(): json.dump(l,open(f'{OUT}/{a}_{b}.json','w'),separators=(',',':'),ensure_ascii=False)
json.dump({'v':time.strftime('%Y-%m'),'tiles':sorted(f'{a}_{b}' for a,b in CELL)},open(OUT+'/index.json','w'),separators=(',',':'))
sz=sorted(((os.path.getsize(f),os.path.basename(f)) for f in glob.glob(OUT+'/*')),reverse=True); say('done',dict(st),'files',len(sz),'MB',round(sum(s for s,_ in sz)/1e6,1),'biggest',sz[:6])
for q in('cathedral','bluelakes','icelake','ptarmigan','maroonsnowmass','scenicmaroonlake'):
    for r in [r for l in CELL.values() for r in l if q==re.sub(r'\W|trail','',r[1].lower())][:3]: print(q,json.dumps(r[:11])[:700])
