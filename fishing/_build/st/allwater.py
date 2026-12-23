"""Every lake and named stream in five states: is there a fish record, and if not, what do connected waters hold?
Sources: USGS NHD (outlines and stream network), the state records already in the app, GBIF sightings, WGFD lake classes, 3DEP elevation."""
import os,sys,json,math,time,collections,urllib.request,urllib.parse,zipfile,glob,gc
from concurrent.futures import ThreadPoolExecutor
import numpy as np,shapely,pyogrio,faulthandler; faulthandler.dump_traceback_later(420,repeat=True,file=sys.stdout)
from shapely import STRtree
H=os.path.dirname(os.path.abspath(__file__)); D=H+'/../../data/'; OUT=os.environ['OUT']+'/all'; os.makedirs(OUT,exist_ok=True); TMP=os.environ.get('RUNNER_TEMP','/tmp')
UA={'User-Agent':'Kype fishing map (https://isaiahroeber.github.io/fishing/)'}
STN={'co':'Colorado','wy':'Wyoming','ut':'Utah','id':'Idaho','mt':'Montana'}; only=sys.argv[1:] or list(STN)
def js(u,data=None,tries=9):
    for i in range(tries):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=120).read())
        except Exception as e:
            if i==tries-1: raise
            time.sleep(4*(i+1) if getattr(e,'code',0)!=429 else 20+15*i)
J=lambda p: json.load(open(p))
# ---------------------------------------------------------------- what the app already knows
import re
SHORT={'Brown':'Brown trout','Rainbow':'Rainbow trout','Brook':'Brook trout','Cutthroat':'Cutthroat trout','Kokanee':'Kokanee salmon','Whitefish':'Mountain whitefish','Tiger':'Tiger trout','Lake':'Lake trout','Snake River Cutthroat':'Snake River cutthroat','Pike':'Northern pike','Smallmouth':'Smallmouth bass','Largemouth':'Largemouth bass'}
def clean(l):
    o=[]
    for s in l:
        s=SHORT.get(s,s)
        s=re.sub(r' \((rare|release|ling)\)','',s)
        if s and not s.startswith('Trout where') and s not in o: o.append(s)
    return o
KL=[];KS=[]     # lakes (lat,lng,name,species) and stream lines (coords,name,species)
for st in STN:
    p=D if st=='co' else D+st+'/'
    for l in J(p+'lakes.json'): KL.append((l['ll'],l['name'],clean(l.get('sp') or []))); 
    for s in J(p+'spots.json'):
        if s['t']=='Water Body': KL.append((s['ll'],s.get('n') or s.get('w'),clean(s.get('sp') or [])))
        elif s['t']=='Stream or River': KS.append(([s['ll'],[s['ll'][0]+1e-5,s['ll'][1]]],s.get('w') or s.get('n'),clean(s.get('sp') or [])))
    for w in J(p+'waters.json'): KS.append((w['geo'],w['river'][0] if isinstance(w['river'],list) else w['river'],clean(w.get('species') or [])))
    if st!='co':
        for x in J(p+'streams.json'):
            for f in x['g']:
                y,z=f[0],f[1]; o=[[y/1e4,z/1e4]]
                for i in range(2,len(f),2): y+=f[i]; z+=f[i+1]; o.append([y/1e4,z/1e4])
                if len(o)>1: KS.append((o,x['n'],clean(x['s'])))
print('known lakes',len(KL),'stream lines',len(KS),flush=True)
KLT=STRtree([shapely.Point(a[1],a[0]) for a,_,_ in KL]); KSI=[];_g=[]     # short pieces, so distance checks stay fast
for _k,(c,_,_) in enumerate(KS):
    for _i in range(0,max(1,len(c)-1),6): _g.append(shapely.LineString([(q[1],q[0]) for q in c[_i:_i+7]])); KSI.append(_k)
KSG=np.array(_g); KST=STRtree(KSG)
norm=lambda n: re.sub(r'\W','',(n or '').lower().replace('creek','cr').replace('fork','fk').replace('north','n').replace('south','s').replace('middle','m').replace('east','e').replace('west','w').replace('river','r'))
def samename(a,b): return sorted(norm(a))==sorted(norm(b)) and norm(a)!=''
# ---------------------------------------------------------------- dated sightings (GBIF)
SCI={'Oncorhynchus mykiss':'Rainbow trout','Oncorhynchus clarkii':'Cutthroat trout','Oncorhynchus virginalis':'Cutthroat trout','Oncorhynchus lewisi':'Cutthroat trout','Oncorhynchus henshawi':'Cutthroat trout','Oncorhynchus aguabonita':'Golden trout','Oncorhynchus nerka':'Kokanee salmon','Salmo trutta':'Brown trout','Salvelinus fontinalis':'Brook trout','Salvelinus namaycush':'Lake trout','Salvelinus confluentus':'Bull trout','Thymallus arcticus':'Arctic grayling','Prosopium williamsoni':'Mountain whitefish','Coregonus clupeaformis':'Lake whitefish','Micropterus salmoides':'Largemouth bass','Micropterus nigricans':'Largemouth bass','Micropterus dolomieu':'Smallmouth bass','Lepomis macrochirus':'Bluegill','Lepomis cyanellus':'Green sunfish','Lepomis gibbosus':'Pumpkinseed','Pomoxis nigromaculatus':'Black crappie','Pomoxis annularis':'White crappie','Ictalurus punctatus':'Channel catfish','Ameiurus melas':'Black bullhead','Ameiurus nebulosus':'Brown bullhead','Sander vitreus':'Walleye','Sander canadensis':'Sauger','Perca flavescens':'Yellow perch','Esox lucius':'Northern pike','Esox masquinongy':'Tiger muskie','Lota lota':'Burbot (ling)'}
import gzip
GBF=os.environ['OUT']+'/gb.json.gz'
if os.path.exists(GBF): GB,DSN=json.load(gzip.open(GBF,'rt'))
else:
    G='https://api.gbif.org/v1/'; GB=[]; DSN={}
    def one(t):
        k,st,yr=t; o=[]; off=0
        while True:
            r=js(G+f'occurrence/search?limit=300&offset={off}&hasCoordinate=true&hasGeospatialIssue=false&country=US&familyKey={k}&stateProvince={st}&occurrenceStatus=PRESENT&year={yr}')
            for x in r['results']:
                sp=SCI.get(x.get('species')); u=x.get('coordinateUncertaintyInMeters')
                if not sp or x.get('basisOfRecord')=='FOSSIL_SPECIMEN' or not x.get('year') or (u and u>300) or x.get('informationWithheld'): continue
                o.append((x['decimalLatitude'],x['decimalLongitude'],sp,x['year'],x['datasetKey'],x['key'],u))
            off+=300
            if r['endOfRecords']: return o
    ks=[js(G+'species/match?rank=FAMILY&name='+f)['usageKey'] for f in('Salmonidae','Centrarchidae','Ictaluridae','Percidae','Esocidae','Lotidae')]
    T=[]
    for k in ks:
        for st in STN.values():
            r=js(G+f'occurrence/search?limit=0&hasCoordinate=true&hasGeospatialIssue=false&country=US&familyKey={k}&stateProvince={st}&occurrenceStatus=PRESENT&facet=year&facetLimit=250'); ys=sorted((int(x['name']),x['count']) for f in r['facets'] for x in f['counts'] if x['name'].isdigit()); a=None; n=0
            for y,c in ys:                    # group quiet years so each request is well filled
                if a is None: a=y
                n+=c
                if n>=280 or y==ys[-1][0]: T.append((k,st,f'{a},{y}')); a=None; n=0
    print('sighting requests',len(T),flush=True)
    with ThreadPoolExecutor(3) as ex: GB=[g for o in ex.map(one,T) for g in o]
    for k in {g[4] for g in GB}: DSN[k]=js(G+'dataset/'+k)['title']
    json.dump([GB,DSN],gzip.open(GBF,'wt'))
print('sightings',len(GB),{DSN[k]:v for k,v in collections.Counter(g[4] for g in GB).most_common(14)},flush=True)
cc=collections.Counter((g[0],g[1]) for g in GB); GB=[g for g in GB if len(str(g[0]).split('.')[-1])>=3]
GBT=STRtree([shapely.Point(g[1],g[0]) for g in GB])
WYS=J(H+'/wy_status.json'); WYT=STRtree([shapely.Point(a[2],a[1]) for a in WYS])
SPX=[]; 
def sx(l):
    for s in l:
        if s not in SPX: SPX.append(s)
    return [SPX.index(s) for s in l]
def seen(ix):          # newest record per species: [[species, year]...], source, link
    by={}
    for i in ix:
        g=GB[i]
        if g[2] not in by or g[3]>by[g[2]][3]: by[g[2]]=g
    b=sorted(by.values(),key=lambda g:-g[3])[:6]
    return [[sx([g[2]])[0],g[3]] for g in b],DSN[b[0][4]],b[0][5]
LAT=111320.
TILE=collections.defaultdict(lambda:{'l':[],'s':{}}); done=set(); STAT=collections.Counter(); SRC=[]
def srcix(n):
    if n not in SRC: SRC.append(n)
    return SRC.index(n)
def flush(o,a): 
    pass
for st in only:
    t0=time.time(); z=f'{TMP}/{st}.zip'
    if not os.path.exists(z): urllib.request.urlretrieve(f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/NHD/State/GPKG/NHD_H_{STN[st]}_State_GPKG.zip',z)
    with zipfile.ZipFile(z) as f: n=[x for x in f.namelist() if x.endswith('.gpkg')][0]; f.extract(n,TMP)
    os.remove(z); P=TMP+'/'+n; LY={a.lower():a for a,_ in pyogrio.list_layers(P)}; print(STN[st],list(LY)[:20],round(time.time()-t0),flush=True)
    def rd(layer,cols,where):
        C={c.lower():c for c in pyogrio.read_info(P,layer=LY[layer])['fields']}
        m,_,g,v=pyogrio.raw.read(P,layer=LY[layer],columns=[C[c] for c in cols],where=where,force_2d=True); names=[x.lower() for x in m['fields']]
        return {n:x for n,x in zip(names,v)},shapely.from_wkb(g)
    W,WG=rd('nhdwaterbody',['permanent_identifier','gnis_name','areasqkm','ftype','fcode'],'ftype IN (390,436)')
    F,FG=rd('nhdflowline',['permanent_identifier','gnis_id','gnis_name','ftype','fcode','wbarea_permanent_identifier','lengthkm'],'ftype IN (460,558,334,336)')
    FG=np.array([shapely.get_geometry(g,0) if shapely.get_type_id(g)==5 else g for g in FG]); nF=len(FG)
    falls=[]
    for ly in('nhdpoint','nhdline'):
        try: falls+=list(shapely.centroid(rd(ly,['permanent_identifier'],'ftype=487')[1]))
        except Exception as e: print('  falls',ly,repr(e)[:100])
    FT=STRtree(falls) if falls else None
    print('  waterbodies',len(WG),'flowlines',nF,'falls',len(falls),round(time.time()-t0),flush=True)
    a=shapely.get_coordinates(shapely.get_point(FG,0)); b=shapely.get_coordinates(shapely.get_point(FG,-1))
    key=lambda c:(np.round(c[:,0]*1e6).astype(np.int64)+400000000)*1000000000+np.round(c[:,1]*1e6).astype(np.int64)
    u,inv=np.unique(np.concatenate([key(a),key(b)]),return_inverse=True); A,B=inv[:nF],inv[nF:]
    outs=collections.defaultdict(list); ins=collections.defaultdict(list)
    for i in range(nF): outs[A[i]].append(i); ins[B[i]].append(i)
    Wid={k:i for i,k in enumerate(W['permanent_identifier'])}; wbl=collections.defaultdict(list); fwb=np.full(nF,-1)
    for i,k in enumerate(F['wbarea_permanent_identifier']):
        j=Wid.get(k)
        if j is not None: wbl[j].append(i); fwb[i]=j
    # which outlines already have fish on record
    WT=STRtree(WG); fishL={}
    q=WT.query(np.array(KLT.geometries),predicate='dwithin',distance=.0015); best={}
    for i,j in zip(*q):
        d=(WG[j].distance(KLT.geometries[i]),-(W['areasqkm'][j] or 0))
        if i not in best or d<best[i][0]: best[i]=(d,j)
    for i,(d,j) in best.items():
        n,s=KL[i][1],KL[i][2]; o=fishL.setdefault(j,[n,[]]); o[1]+=[x for x in s if x not in o[1]]
    # stream pieces with fish on record
    mid=shapely.line_interpolate_point(FG,.5,normalized=True); fishS={}
    q=KST.query(mid,predicate='dwithin',distance=.0012)
    print('  near pairs',len(q[0]),round(time.time()-t0),flush=True); dd=shapely.distance(mid[q[0]],KSG[q[1]])
    for i,j,d in zip(q[0],q[1],dd):
        j=KSI[j]; nm=F['gnis_name'][i]; same=nm and samename(nm,KS[j][1])
        if same or d<.0004:
            if fwb[i]>=0 and not same: continue
            if nm and not same and d>.00015: continue
            o=fishS.setdefault(i,[KS[j][1],[]]); o[1]+=[x for x in KS[j][2] if x not in o[1]]
    # single points (Colorado's atlas) sit a little off the line: match them to the same-named stream nearby
    pk=[k for k,(c,_,_) in enumerate(KS) if len(c)==2 and abs(c[0][0]-c[1][0])<2e-5]; q=STRtree(FG).query([shapely.Point(KS[k][0][0][1],KS[k][0][0][0]) for k in pk],predicate='dwithin',distance=.008)
    for i,j in zip(*q):
        nm=F['gnis_name'][j]
        if nm and samename(nm,KS[pk[i]][1]):
            o=fishS.setdefault(j,[nm,[]]); o[1]+=[x for x in KS[pk[i]][2] if x not in o[1]]
    print('  lakes with fish',len(fishL),'stream pieces with fish',len(fishS),round(time.time()-t0),flush=True)
    # sightings on lakes and streams
    seenL=collections.defaultdict(list); gp=np.array(GBT.geometries); q=WT.query(gp,predicate='dwithin',distance=.0006)
    used=set()
    for i,j in zip(*q): seenL[j].append(i); used.add(i)
    seenS=collections.defaultdict(list); FTR=STRtree(FG); q=FTR.query(gp,predicate='dwithin',distance=.0008); bs={}
    for i,j in zip(*q):
        if i in used: continue
        d=FG[j].distance(gp[i])
        if i not in bs or d<bs[i][0]: bs[i]=(d,j)
    for i,(d,j) in bs.items(): seenS[j].append(i)
    for j,ix in seenL.items():
        if j not in fishL: fishL[j]=[W['gnis_name'][j] or '',[SPX[a] for a,_ in seen(ix)[0]]]
    wys={}; q=WT.query(np.array(WYT.geometries),predicate='dwithin',distance=.001); bw={}
    for i,j in zip(*q):
        d=WG[j].distance(WYT.geometries[i])
        if i not in bw or d<bw[i][0]: bw[i]=(d,j)
    for i,(d,j) in bw.items(): wys[j]=WYS[i][0]
    L_=F['lengthkm']
    def trace(starts,down,skip=None,mx=8.):
        """walk the network from a set of nodes to the closest piece of water with fish on record"""
        import heapq
        hp=[(0.,int(n),()) for n in starts]; vis=set()
        while hp:
            d,n,path=heapq.heappop(hp)
            if n in vis: continue
            vis.add(n)
            if len(vis)>4000: return None
            for i in (outs if down else ins)[n]:
                w=fwb[i]
                if skip is not None and w==skip: continue
                if w>=0 and w in fishL and fishL[w][1]: return d,('l',w),path
                if i in fishS and fishS[i][1]: return d,('s',i),path
                nd=d+float(L_[i] or 0)
                if nd<=mx: heapq.heappush(hp,(nd,int(B[i] if down else A[i]),path+(i,) if len(path)<400 else path))
        return None
    def hint(r,down):
        d,(k,i),path=r
        nm,sp=(fishL if k=='l' else fishS)[i]; nm=nm or (F['gnis_name'][i] if k=='s' else '') or ('a lake' if k=='l' else 'a stream')
        wf=0
        if FT is not None and path: wf=int(any(len(FT.query(FG[x],predicate='dwithin',distance=.0004)) for x in path))
        pt=shapely.get_coordinates(WG[i].representative_point())[0] if k=='l' else shapely.get_coordinates(shapely.get_point(FG[i],0 if down else -1))[0]
        return [int(down),nm,sx(sp[:6]),round(d*.6214,1),wf],pt
    kn=[]; fc=W['fcode']; ar=W['areasqkm']; cen=shapely.point_on_surface(WG)
    for j in range(len(WG)):
        ac=(ar[j] or 0)*247.1; nm=W['gnis_name'][j]
        if W['permanent_identifier'][j] in done: continue
        if j in fishL and j not in seenL: done.add(W['permanent_identifier'][j]); continue
        if not nm and (ac<1 or fc[j]==39001 or fc[j]==39005 or fc[j]==39006) and j not in seenL and j not in wys: continue
        done.add(W['permanent_identifier'][j]); s=0; ex=None
        if j in seenL and j in fishL and not any(best.get(i,(0,-1))[1]==j for i in []):
            if any(v[1]==j for v in ()): pass
        c=shapely.get_coordinates(cen[j])[0]; rec=[round(c[1],4),round(c[0],4),round(ac,1),nm or 0]
        kn.append((j,rec))
    app={j for _,j in best.values()} if best else set(); app={v[1] for v in best.values()}
    res=[]; pts=[]
    for j,rec in kn:
        if j in app: continue
        s=1 if j in seenL else 2 if wys.get(j)=='u' else 3 if wys.get(j)=='n' else 0; ex=0; hs=[]
        if s==1: sp,sn,k=seen(seenL[j]); ex=[sp,srcix(sn),k]
        nodes=set(); 
        for i in wbl.get(j,[]): nodes.add(A[i]); nodes.add(B[i])
        if s!=1 and nodes:
            for dn in(False,True):
                r=trace(nodes,dn,skip=j)
                if r: h,p=hint(r,dn); hs.append((h,p))
        c=rec[1],rec[0]; res.append((rec,s,ex,[h for h,_ in hs],1 if nodes else 0)); i0=len(pts); pts.append(c)
        for h,p in hs: pts.append((float(p[0]),float(p[1])))
        STAT[st,s,bool(rec[3]),bool(hs)]+=1
    print('  lakes to add',len(res),'elevations',len(pts),round(time.time()-t0),flush=True)
    E=[None]*len(pts)
    import io; from PIL import Image          # Mapzen/AWS open terrain tiles (USGS 3DEP inside the US)
    T=collections.defaultdict(list); n=2**12*256
    for q,(x,y) in enumerate(pts):
        px=(x+180)/360*n; py=(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*n; T[int(px//256),int(py//256)].append((q,int(px%256),int(py%256)))
    def samp(t):
        for k in range(5):
            try:
                im=Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{t[0]}/{t[1]}.png',timeout=40).read())).convert('RGB')
                for q,a_,b_ in T[t]: r,g,b2=im.getpixel((a_,b_)); E[q]=round((r*256+g+b2/256-32768)*3.28084)
                return
            except Exception as e: err=e; time.sleep(2*k+1)
        print('  elev',t,repr(err)[:80],flush=True)
    with ThreadPoolExecutor(32) as ex_: list(ex_.map(samp,list(T)))
    print('  elevations ok',sum(e is not None for e in E),round(time.time()-t0),flush=True)
    i=0
    for rec,s,ex,hs,net in res:
        e=E[i]; i+=1
        for h in hs:
            e2=E[i]; i+=1; h.append(e-e2 if e is not None and e2 is not None else None)
        la,lo=rec[0],rec[1]; TILE[math.floor(la),math.floor(lo)]['l'].append(rec+[e or 0,s,ex,hs,net])
    # named streams with nothing on record
    byn=collections.defaultdict(list)
    for i in range(nF):
        g=F['gnis_id'][i]
        if g and F['gnis_name'][i]: byn[g].append(i)
    ns=0
    for g,ix in byn.items():
        nm=F['gnis_name'][ix[0]]; fx=[i for i in ix if i in fishS]
        rec=[nm,0,0,0]
        if fx and (any(samename(nm,fishS[i][0]) for i in fx) or sum(L_[i] or 0 for i in fx)>.25*sum(L_[i] or 0 for i in ix)): rec[1]=9; rec[2]=sx(fishS[max(fx,key=lambda i:L_[i] or 0)][1][:8])     # on record
        else:
            sg=[y for i in ix for y in seenS.get(i,[])]
            if sg: sp,sn,k=seen(sg); rec[1]=1; rec[2]=[sp,srcix(sn),k]
            nb={B[i] for i in ix}-{A[i] for i in ix}
            r=trace(nb,True,mx=5) if nb else None
            if r: rec[3]=hint(r,True)[0]
        ts={(math.floor(y),math.floor(x)) for i in ix for x,y in shapely.get_coordinates(FG[i])[::max(1,len(shapely.get_coordinates(FG[i]))-1)]}
        for t in ts: 
            o=TILE[t]['s'].get(g)
            if not o or (o[1]==0 and rec[1]): TILE[t]['s'][g]=rec
        ns+=1; STAT[st,'stream',rec[1],bool(rec[3])]+=1
    print('  streams',ns,round(time.time()-t0),flush=True)
    del W,WG,F,FG,FTR,WT; gc.collect(); os.remove(P)
for t,o in TILE.items(): json.dump(o,open(f'{OUT}/{t[0]}_{t[1]}.json','w'),separators=(',',':'),ensure_ascii=False)
NM=sorted([a[3],a[0],a[1],a[5]] for o in TILE.values() for a in o['l'] if a[3])
json.dump(NM,open(OUT+'/names.json','w'),separators=(',',':'),ensure_ascii=False)
json.dump({'sp':SPX,'src':SRC,'tiles':sorted(f'{a}_{b}' for a,b in TILE)},open(OUT+'/index.json','w'),separators=(',',':'),ensure_ascii=False)
for k,v in sorted(STAT.items(),key=str): print(k,v)
sz=[os.path.getsize(f) for f in glob.glob(OUT+'/*.json')]; print('files',len(sz),'total MB',round(sum(sz)/1e6,1),'biggest KB',max(sz)//1000)
