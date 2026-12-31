# test tiles for the 3D view: real map and elevation tiles around two spots, plus the servers' cross-site headers
cat > /tmp/t.py <<'P'
import math,os,urllib.request,concurrent.futures as cf
O=os.environ['OUT'];UA={'User-Agent':'Kype map test','Origin':'https://isaiahroeber.github.io'}
S={'dem':('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',13),'topo':('https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{z}/{y}/{x}',15),
 'sat':('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',15),'sma':('https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_without_PriUnk/MapServer/tile/{z}/{y}/{x}',9),'otm':('https://a.tile.opentopomap.org/{z}/{x}/{y}.png',7)}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30);return r.headers,r.read()
P=[(39.085,-106.985),(38.92,-105.45)]
jobs={}
for n,(u,mz) in S.items():
    for la,lo in P:
        for z in range(6,mz+1):
            t=2**z;x=int((lo+180)/360*t);r=math.radians(la);y=int((1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*t)
            k=1 if n in('sma','otm') else 5
            for a in range(x-k,x+k+1):
                for b in range(y-k,y+k+1): jobs[(n,z,a,b)]=u.format(z=z,x=a,y=b)
seen=set();ok=bad=0
def go(k):
    try: h,d=get(jobs[k])
    except Exception as e: return k,None,repr(e)[:120]
    p=f'{O}/tiles/{k[0]}/{k[1]}';os.makedirs(p,exist_ok=True);open(f'{p}/{k[2]}_{k[3]}','wb').write(d);return k,h,len(d)
with cf.ThreadPoolExecutor(8) as ex:
    for k,h,m in ex.map(go,jobs):
        if h is None:
            bad+=1
            if bad<12: print('bad',k,m)
            continue
        ok+=1
        if k[0] not in seen: seen.add(k[0]);print(k[0],'ACAO',h.get('Access-Control-Allow-Origin'),'type',h.get('Content-Type'),'cache',h.get('Cache-Control'),'vary',h.get('Vary'),m)
print('ok',ok,'bad',bad)
P
python3 /tmp/t.py; du -sh "$OUT"
