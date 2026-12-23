import os,collections
from net import *
OUT=os.environ['OUT']; I='https://idfg.idaho.gov/ifwis/fishingplanner/api/2.0/stocking/'
def pages(q,stop):
    rows=[]; off=0
    while True:
        r=js(f'{I}?limit=500&offset={off}{q}')['rows']; rows+=r; off+=500; time.sleep(.4)
        if len(r)<500 or int(r[-1]['stocked'][-4:])<stop: return rows
a=pages('',2014); b=pages('&body=3',2004); seen=set(); out=[]
hi={x['id'] for x in b}
for x in a+b:
    k=(x['id'],x['spp'],x['stocked'],x['n'])
    if k not in seen: seen.add(k); out.append([x['id'],x['name'],x['loc'],x['trib'],x['n'],x['spp'],x['len'],x['stocked'],1 if x['id'] in hi else 0])
savegz(OUT+'/ID/stocking.json.gz',out); print('ID stocking',len(a),len(b),len(out),out[0],out[-1]); print(collections.Counter(x[5] for x in out).most_common(60))
b='https://gisportal-idfg.idaho.gov/hosting/rest/services/Hydrography/Hydrography_Public/MapServer/0'
m,f=layer(b,off=.0001,fields='OBJECTID,NAME,Variant,LLID,REGION_ID,Acres,ELEV_M,MntLake,FFW,LONG,LAT,PNAME',n=300); savegz(OUT+'/ID/lakes.json.gz',{'features':f}); print('ID lakes',len(f),f[0]['attributes'],collections.Counter(x['attributes']['MntLake'] for x in f))
