import urllib.request,json,urllib.parse
def head(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,method='HEAD',headers={'User-Agent':'Mozilla/5.0'}),timeout=60);print(r.status,round(int(r.headers.get('content-length') or 0)/1e6),'MB',u)
    except Exception as e: print('X',getattr(e,'code',e),u)
def js(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Kype fishing map'}),timeout=90).read())
for s in('Colorado','Wyoming','Utah','Idaho','Montana'):
    head(f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/NHD/State/Shape/NHD_H_{s}_State_Shape.zip')
    head(f'https://prd-tnm.s3.amazonaws.com/StagedProducts/Hydrography/NHD/State/GPKG/NHD_H_{s}_State_GPKG.zip')
G='https://api.gbif.org/v1/'
fam={}
for n in('Salmonidae','Centrarchidae','Ictaluridae','Percidae','Esocidae','Lotidae','Moronidae','Acipenseridae','Hiodontidae'):
    m=js(G+'species/match?rank=FAMILY&name='+n);fam[n]=m.get('usageKey');
    for s in('Colorado','Wyoming','Utah','Idaho','Montana'):
        r=js(G+f'occurrence/search?limit=0&hasCoordinate=true&country=US&familyKey={fam[n]}&stateProvince={s}'+('&facet=datasetKey&facetLimit=8' if n=='Salmonidae' else ''));print(n,s,r['count'],[(x['name'],x['count']) for f in r.get('facets',[]) for x in f['counts']])
r=js(G+f'occurrence/search?limit=3&hasCoordinate=true&familyKey={fam["Salmonidae"]}&stateProvince=Wyoming');print(json.dumps(r['results'][:3])[:3500])
for u in('https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/getSamples?f=json&returnFirstValueOnly=true&geometryType=esriGeometryMultipoint&geometry='+urllib.parse.quote(json.dumps({'points':[[-109.6,43.1],[-110.1,43.2]],'spatialReference':{'wkid':4326}})),):
    try: print(json.dumps(js(u))[:600])
    except Exception as e: print('elev',e)
