import os,re,html,collections
from net import *
OUT=os.environ['OUT']
for s in('ID','MT'): os.makedirs(f'{OUT}/{s}',exist_ok=True)
def t(name,f):
    try: r=f(); print('OK',name,r if r is not None else '')
    except Exception as e: print('X',name,repr(e)[:300])
I='https://idfg.idaho.gov/ifwis/fishingplanner/api/2.0/'
def idstock():
    for q in('?limit=500','?rows=500','?count=500','?offset=25','?page=2','?limit=500&offset=500','?body=3','?length=500&start=0'):
        try:
            j=js(I+'stocking/'+q,tries=2); print(q,j.get('total'),len(j['rows']),j['rows'][0]['stocked'],j['rows'][0]['name'],j['rows'][-1]['stocked'])
        except Exception as e: print('X',q,repr(e)[:150])
    h=get('https://idfg.idaho.gov/ifwis/fishingplanner/stocking').decode('utf8','replace'); print([s for s in re.findall(r'<script[^>]*src="([^"]+)',h)][:30])
    for s in re.findall(r'<script[^>]*>(.*?)</script>',h,re.S):
        if 'api' in s or 'ajax' in s.lower(): print('SCRIPT',s[:2500])
t('id stocking',idstock)
def idapi():
    for q in('water/','waters/','filter/','filter/?rfw=1','water/1161050445603','presence/','species/',''):
        try: b=get(I+q,tries=1); print(q,len(b),b[:300])
        except Exception as e: print('X',q,repr(e)[:120])
    h=get('https://idfg.idaho.gov/ifwis/fishingplanner/filter').decode('utf8','replace')
    for s in re.findall(r'<script[^>]*>(.*?)</script>',h,re.S):
        if 'api' in s or 'ajax' in s.lower(): print('FSCRIPT',s[:2500])
t('id api',idapi)
def idhyd():
    b='https://gisportal-idfg.idaho.gov/hosting/rest/services/Hydrography/Hydrography_Public/MapServer'
    print([(l['id'],l['name'],l.get('geometryType')) for l in js(b+'?f=json')['layers']])
    for l in js(b+'?f=json')['layers']:
        try: m=js(f"{b}/{l['id']}?f=json"); print(l['id'],m['name'],[f['name'] for f in m.get('fields') or []],js(f"{b}/{l['id']}/query",dict(where='1=1',returnCountOnly='true',f='json')))
        except Exception as e: print('X',l['id'],repr(e)[:150])
t('id hydro',idhyd)
F='https://fwp-gis.mt.gov/arcgis/rest/services/'
t('mt folders',lambda:[s['name'] for s in js(F+'?f=json').get('services',[])]+js(F+'?f=json').get('folders',[])+[s['name'] for s in js(F+'fish?f=json').get('services',[])])
for b in(F+'fish/fishDistribution/MapServer',F+'fish/fishDistribution/FeatureServer','https://gis.dnrc.mt.gov/arcgis/rest/services/WRD?','https://gis.dnrc.mt.gov/arcgis/rest/services/WRD/PIC_Fish_Distribution_Stream/MapServer'):
    t(b,lambda:str(js(b+('f=json' if b.endswith('?') else '?f=json')))[:1800])
def mtstr():
    m,f=layer('https://gis.dnrc.mt.gov/arcgis/rest/services/WRD/PIC_Fish_Distribution_Stream/MapServer/0',off=.0002); print([x['name'] for x in m['fields']]); savegz(f'{OUT}/MT/dist.json.gz',{'features':f}); print(len(f),f[0]['attributes'],collections.Counter(x['attributes'].get('SPECIES') for x in f).most_common(80))
t('mt streams',mtstr)
def mtplants():
    P='https://myfwp.mt.gov/fishMT/plants/plantsearchgrid'
    j=js(P); print(j['recordsTotal'],len(j['data']),j['data'][0]); savegz(f'{OUT}/MT/plants_now.json.gz',j['data'])
    h=get('https://myfwp.mt.gov/fishMT/plants/plantreport').decode('utf8','replace')
    for s in re.findall(r'<script[^>]*>(.*?)</script>',h,re.S):
        if 'plantsearchgrid' in s: i=s.find('plantsearchgrid'); print('SCRIPT',s[max(0,i-1500):i+2000])
    print(re.findall(r'<(?:select|input)[^>]*name="([^"]+)"',h)); print(re.findall(r'src="([^"]+\.js[^"]*)',h))
    for q in('?year=2024','?plantYear=2024','?startYear=2020&endYear=2026','?start=0&length=5'):
        try: j=js(P+q,tries=1); print(q,j['recordsTotal'],len(j['data']),j['data'][0]['hpDatePlanted'],j['data'][-1]['hpDatePlanted'])
        except Exception as e: print('X',q,repr(e)[:150])
t('mt plants',mtplants)
def mtlay():
    b=F+'fish/fishViewer/MapServer'
    for l,n in((1,'closures'),(22,'soc_lakes'),(38,'stock'),(67,'districts'),(71,'fas'),(72,'fasb'),(48,'other'),(45,'blmrec'),(47,'fsrec'),(61,'wsr')):
        try:
            m,f=layer(f'{b}/{l}',off=.0002); print(l,m['name'],len(f),[x['name'] for x in m['fields']],str(f[0]['attributes'])[:700] if f else ''); savegz(f'{OUT}/MT/{n}.json.gz',{'features':f})
        except Exception as e: print('X',l,repr(e)[:200])
    b=F+'fwplnd/fwpLands/MapServer'
    for l in(5,8):
        try: m,f=layer(f'{b}/{l}',off=.0003); print(l,m['name'],len(f)); savegz(f'{OUT}/MT/lnd{l}.json.gz',{'features':f})
        except Exception as e: print('X',l,repr(e)[:200])
t('mt layers',mtlay)
def mtwb():
    h=get('https://myfwp.mt.gov/fishMT/waterbody/42978').decode('utf8','replace'); open(OUT+'/mt_wb.html','w').write(h); print(len(h)); print(set(re.findall(r'["\'](/?fishMT/[^"\']+)',h)))
    h=get('https://myfwp.mt.gov/fishMT/explore').decode('utf8','replace'); print(set(re.findall(r'["\'](/?(?:fishMT|arcgis)/[^"\']+)',h)))
t('mt waterbody',mtwb)
