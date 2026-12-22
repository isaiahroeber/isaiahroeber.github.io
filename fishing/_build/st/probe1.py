import os,re,subprocess,traceback
from net import *
OUT=os.environ['OUT']
KEY=re.compile(r'fish|trout|aquat|stream|lake|river|water|access|wia|blue|angl|boat|easement|steelhead|salmon|chinook|stock',re.I)
def folder(base):
    try: j=js(base+'?f=json',tries=2,to=60)
    except Exception as e: print('X',base,e); return
    sv=[s for s in j.get('services',[])]
    print('\n==',base,len(sv),'folders',j.get('folders')); 
    for s in sv:
        if KEY.search(s['name']): print('  ',s['name'],s['type'])
    return j
def desc(u):
    try:
        j=js(u+'?f=json',tries=2,to=60); print('\n#',u)
        for l in j.get('layers',[]):
            if l.get('subLayerIds'): print('  [',l['id'],l['name'],']'); continue
            try:
                m=js(f"{u}/{l['id']}?f=json",tries=2,to=60); 
                try: c=js(f"{u}/{l['id']}/query",dict(where='1=1',returnCountOnly='true',f='json'),tries=1,to=60).get('count')
                except Exception as e: c='?'+str(e)[:50]
                print('  ',l['id'],l['name'],m.get('geometryType'),c,[f['name'] for f in m.get('fields') or []][:45])
                a=js(f"{u}/{l['id']}/query",dict(where='1=1',outFields='*',returnGeometry='false',resultRecordCount=2,f='json'),tries=1,to=60).get('features',[])
                if a: print('       e.g.',str(a[0]['attributes'])[:600])
            except Exception as e: print('  ',l['id'],l['name'],'X',str(e)[:80])
    except Exception as e: print('X',u,str(e)[:100])
for b in ['https://dwrmapserv.utah.gov/dwrarcgis/rest/services','https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services','https://services.arcgis.com/ZzrwjTRez6FJiOq4/ArcGIS/rest/services','https://gisportal-idfg.idaho.gov/hosting/rest/services','https://services.arcgis.com/FjJI5xHF2dUPVrgK/ArcGIS/rest/services','https://gis.idfg.idaho.gov/server/rest/services','https://fwp-gis.mt.gov/arcgis/rest/services']:
    j=folder(b)
    for f in (j or {}).get('folders',[]): folder(b+'/'+f)
for u in ['https://gis.idfg.idaho.gov/server/rest/services/Fisheries/MapServer','https://fwp-gis.mt.gov/arcgis/rest/services/fish/fishViewer/MapServer','https://fwp-gis.mt.gov/arcgis/rest/services/fish/fishDistribution/MapServer','https://fwp-gis.mt.gov/arcgis/rest/services/fwplnd/fwpLands/MapServer','https://gis.dnrc.mt.gov/arcgis/rest/services/WRD/PIC_Fish_Distribution_Stream/MapServer','https://dwrmapserv.utah.gov/dwrarcgis/rest/services/Aquatics/Aquatics_Community_Fisheries/MapServer','https://gisportal-idfg.idaho.gov/hosting/rest/services/Access/IDFG_Fishing_and_Boating_Access_Sites_Public/FeatureServer','https://services.arcgis.com/ZzrwjTRez6FJiOq4/ArcGIS/rest/services/Weber_River_access_ruling/FeatureServer']: desc(u)
for st in('UT','ID','MT'):
    os.makedirs(f'{OUT}/{st}',exist_ok=True)
    for k in('iv','dv'):
        try:
            t=get(f'https://waterservices.usgs.gov/nwis/site/?format=rdb&stateCd={st.lower()}&parameterCd=00060&siteStatus=active&hasDataTypeCd={k}').decode(); open(f'{OUT}/{st}/usgs_{k}.txt','w').write(t); print(st,'usgs',k,t.count('\nUSGS'))
        except Exception as e: print('X usgs',st,k,e)
    try: j=js(f'https://wcc.sc.egov.usda.gov/awdbRestApi/services/v1/stations?stationTriplets=*:{st}:SNTL&activeOnly=true'); savegz(f'{OUT}/{st}/snotel.json.gz',j); print(st,'snotel',len(j))
    except Exception as e: print('X snotel',e)
try:
    j=js('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/0/query',dict(where="STUSAB IN ('CO','WY','UT','ID','MT')",outFields='STUSAB,NAME',outSR=4326,f='json',maxAllowableOffset=0.0002,geometryPrecision=5)); savegz(f'{OUT}/states.json.gz',j); print('states',[(f['attributes'],sum(map(len,f['geometry']['rings']))) for f in j['features']])
except Exception as e: print('X states',e)
def pdf(n,u):
    try:
        b=get(u,tries=2); open(f'/tmp/{n}.pdf','wb').write(b); subprocess.run(['pdftotext','-layout',f'/tmp/{n}.pdf',f'{OUT}/{n}.txt'],check=True); print('pdf',n,len(b),os.path.getsize(f'{OUT}/{n}.txt'))
    except Exception as e: print('X pdf',n,u,str(e)[:100])
pdf('ut_regs','https://wildlife.utah.gov/guidebooks/fishing_guidebook_2026.pdf')
import urllib.parse
for n,u in [('id_rules','https://idfg.idaho.gov/rules/fish'),('id_rules2','https://idfg.idaho.gov/fish/rules'),('mt_regs','https://fwp.mt.gov/fish/regulations'),('ut_gb','https://wildlife.utah.gov/guidebooks'),('ut_br','https://wildlife.utah.gov/blueribbon'),('ut_brl','https://wildlife.utah.gov/blue-ribbon-fisheries.html')]:
    try:
        h=get(u,tries=2).decode('utf8','replace'); open(f'{OUT}/{n}.html','w').write(h); ls=sorted({urllib.parse.urljoin(u,x) for x in re.findall(r'href="([^"]+)"',h)}); print('\npage',n,len(h)); print('\n'.join(x for x in ls if re.search(r'pdf|fish|regul',x,re.I))[:3500])
    except Exception as e: print('X page',u,str(e)[:100])
