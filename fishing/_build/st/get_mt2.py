import os,collections
from net import *
OUT=os.environ['OUT']; B='https://services3.arcgis.com/Cdxz8r11hT0MGzg1/arcgis/rest/services/'
for n,k,off in (('Montana_Fish_Distribution_(Abundance)_-_Lakes_View','lakefish',.0001),('REFRNC_LAKES','reflakes',.0001)):
    b=B+urllib.parse.quote(n)+'/FeatureServer'; l=js(b+'?f=json')['layers']; print(n,[(x['id'],x['name']) for x in l])
    m,f=layer(f"{b}/{l[0]['id']}",off=off,n=1000); print(len(f),f[0]['attributes'])
    for c in f[0]['attributes']:
        v=collections.Counter(str(x['attributes'][c]) for x in f)
        if len(v)<90: print(c,v.most_common(50))
    savegz(f'{OUT}/MT/{k}.json.gz',{'features':f}); print(os.path.getsize(f'{OUT}/MT/{k}.json.gz'))
