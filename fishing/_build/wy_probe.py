"""Download public Wyoming fishing-guide, gauge and snow data for Kype. Writes to $OUT."""
import json,os,urllib.request,urllib.parse,time,gzip,traceback
OUT=os.environ['OUT']
UA='Kype fishing map (https://isaiahroeber.github.io/fishing/)'
WG='https://services6.arcgis.com/cWzdqIyxbijuhPLw/ArcGIS/rest/services/'
def get(u,data=None,tries=4):
    for i in range(tries):
        try:
            d=urllib.parse.urlencode(data).encode() if data else None
            with urllib.request.urlopen(urllib.request.Request(u,data=d,headers={'User-Agent':UA}),timeout=120) as r: return r.read()
        except Exception as e:
            err=e; time.sleep(3*(i+1))
    raise err
def save(n,o):
    with gzip.open(f'{OUT}/{n}.json.gz','wt') as f: json.dump(o,f,separators=(',',':'))
def layer(svc,lid=0,geom=True,off=0.0001):
    base=f'{WG}{svc}/FeatureServer/{lid}'
    meta=json.loads(get(base+'?f=json'))
    oid=meta.get('objectIdField') or 'OBJECTID'
    out=[];start=0
    while True:
        p=dict(where='1=1',outFields='*',f='json',outSR=4326,returnGeometry=str(geom).lower(),orderByFields=oid,resultOffset=start,resultRecordCount=1000,geometryPrecision=5)
        if geom: p['maxAllowableOffset']=off
        j=json.loads(get(base+'/query',p))
        if 'error' in j: raise RuntimeError(j['error'])
        fs=j.get('features',[]); out+=fs; start+=len(fs)
        if not fs or not j.get('exceededTransferLimit'): break
    return meta,out
for svc in ['Streams_FishingGuide_PublicView','Lakes_FishingGuide_PublicView','Facilities_FishingGuide_PublicView','Blue_Ribbon_Streams','Stream_Classifications','PublicAccessAreaBoundaries','WalkInFishingBoundaries','All_River_Access_Points','PAA_Access']:
    try:
        top=json.loads(get(f'{WG}{svc}/FeatureServer?f=json'))
        for l in top.get('layers',[]):
            m,f=layer(svc,l['id'])
            save(f'{svc}_{l["id"]}',{'name':l['name'],'geom':m.get('geometryType'),'fields':[x['name'] for x in m['fields']],'features':f})
            print(svc,l['id'],l['name'],len(f),flush=True)
    except Exception: print('FAIL',svc); traceback.print_exc()
try:
    rows=[]
    for kind in ('iv','dv'):
        t=get(f'https://waterservices.usgs.gov/nwis/site/?format=rdb&stateCd=wy&parameterCd=00060&siteStatus=active&hasDataTypeCd={kind}').decode()
        open(f'{OUT}/usgs_{kind}.txt','w').write(t); print('usgs',kind,t.count('\nUSGS'))
except Exception: print('FAIL usgs'); traceback.print_exc()
try:
    j=json.loads(get('https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/stations?stationTriplets=*:WY:SNTL&activeOnly=true'))
    save('snotel',j); print('snotel',len(j))
except Exception: print('FAIL snotel'); traceback.print_exc()
try:
    h=get('https://wgfapps.wyo.gov/FishStock/FishStock').decode('utf8','replace')
    open(f'{OUT}/stock_form.html','w').write(h); print('stock form',len(h))
except Exception: print('FAIL stock'); traceback.print_exc()
