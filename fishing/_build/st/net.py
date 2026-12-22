import json,os,time,gzip,urllib.request,urllib.parse
UA='Kype fishing map (https://isaiahroeber.github.io/fishing/)'
def get(u,data=None,tries=4,to=120):
    for i in range(tries):
        try:
            d=urllib.parse.urlencode(data).encode() if data else None
            with urllib.request.urlopen(urllib.request.Request(u,data=d,headers={'User-Agent':UA}),timeout=to) as r: return r.read()
        except Exception as e:
            err=e
            if getattr(e,'code',0) in(403,404): break
            time.sleep(3*(i+1))
    raise err
def js(u,data=None,**k):
    j=json.loads(get(u,data,**k))
    if isinstance(j,dict) and 'error' in j: raise RuntimeError(j['error'])
    return j
def layer(base,where='1=1',geom=True,off=0.00005,fields='*',n=1000):
    m=js(base+'?f=json'); oid=m.get('objectIdField') or next((f['name'] for f in m['fields'] if f['type']=='esriFieldTypeOID'),'OBJECTID'); out=[]; last=-1; n=min(n,m.get('maxRecordCount') or n)
    while True:                       # page by object id: works on servers without paging
        p=dict(where=f'({where}) AND {oid}>{last}',outFields=fields,f='json',outSR=4326,returnGeometry=str(geom).lower(),orderByFields=oid,resultRecordCount=n,geometryPrecision=5)
        if geom: p['maxAllowableOffset']=off
        fs=js(base+'/query',p).get('features',[]); out+=fs
        if not fs: break
        last=max(f['attributes'][oid] for f in fs)
    return m,out
def savegz(p,o):
    with gzip.open(p,'wt') as f: json.dump(o,f,separators=(',',':'))
