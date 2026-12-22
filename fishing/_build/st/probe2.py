import os,subprocess,traceback,collections
from net import *
OUT=os.environ['OUT']
A='https://services.arcgis.com/ZzrwjTRez6FJiOq4/ArcGIS/rest/services/'; U='https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/'; I='https://gisportal-idfg.idaho.gov/hosting/rest/services/'; J='https://services.arcgis.com/FjJI5xHF2dUPVrgK/ArcGIS/rest/services/'; M='https://fwp-gis.mt.gov/arcgis/rest/services/'
def grab(st,n,svc,where='1=1',geom=True,off=0.00005,maxn=60000):
    try: ls=[l for l in js(svc+'?f=json')['layers'] if not l.get('subLayerIds')]
    except Exception as e: print('X',svc,e); return
    for l in ls:
        b=f"{svc}/{l['id']}"
        try:
            c=js(b+'/query',dict(where=where,returnCountOnly='true',f='json')).get('count')
            if c>maxn: print('  skip',st,n,l['id'],l['name'],c); continue
            m,f=layer(b,where,geom,off); p=f"{OUT}/{st}/{n}_{l['id']}.json.gz"; savegz(p,{'name':l['name'],'geom':m.get('geometryType'),'fields':[x['name'] for x in m['fields']],'features':f}); print(st,n,l['id'],l['name'],m.get('geometryType'),len(f),os.path.getsize(p)//1024,'KB',flush=True); print('   ',str(f[0]['attributes'])[:900] if f else '')
        except Exception as e: print('X',st,n,l['id'],l['name'],str(e)[:120],flush=True)
for s in('UT','ID','MT'): os.makedirs(f'{OUT}/{s}',exist_ok=True)
grab('UT','blue',A+'Blue_Ribbon_Fisheries_VIEW/FeatureServer'); grab('UT','wia',A+'WIA_20251217/FeatureServer'); grab('UT','weber',A+'Weber_River_access_ruling/FeatureServer'); grab('UT','ramps',U+'BoatRamps/FeatureServer'); grab('UT','lakes',U+'UtahLakesNHD/FeatureServer'); grab('UT','comm','https://dwrmapserv.utah.gov/dwrarcgis/rest/services/Aquatics/Aquatics_Community_Fisheries/MapServer')
grab('UT','uintas',A+'BlueRibbon_HighUintasBoulderMtn/FeatureServer')
try:
    b=A+'UDWR_Fish_Stocking_Events_1979_2024_VIEW/FeatureServer/0'; m=js(b+'?f=json'); print('stock fields',[(f['name'],f['type'][13:]) for f in m['fields']]); print(js(b+'/query',dict(where='1=1',returnCountOnly='true',f='json'))); print(js(b+'/query',dict(where='1=1',outFields='*',resultRecordCount=3,outSR=4326,f='json'))['features'])
except Exception as e: print('X stock',e)
grab('ID','rules',I+'Fisheries/Idaho_Fishing_Seasons_and_Rules/FeatureServer'); grab('ID','access',I+'Access/IDFG_Fishing_and_Boating_Access_Sites_Public/FeatureServer'); grab('ID','dist',J+'GeneralFishDistribution/FeatureServer'); grab('ID','family',I+'Fisheries/Family_Fishing_Waters/FeatureServer'); grab('ID','yes',I+'Hosted/Access_Yes_2026_public/FeatureServer',off=0.0003)
try:
    for l in js(M+'fish/fishViewer/MapServer?f=json')['layers']: print('MT',l['id'],l['name'],l.get('parentLayerId'))
except Exception as e: print('X',e)
def pdf(n,u):
    try:
        b=get(u,tries=3); open(f'/tmp/{n}.pdf','wb').write(b); subprocess.run(['pdftotext','-layout',f'/tmp/{n}.pdf',f'{OUT}/{n}.txt'],check=True); subprocess.run(['pdftotext',f'/tmp/{n}.pdf',f'{OUT}/{n}_flow.txt'],check=True); print('pdf',n,len(b),os.path.getsize(f'{OUT}/{n}.txt'))
    except Exception as e: print('X pdf',n,u,str(e)[:100])
pdf('ut_regs','https://wildlife.utah.gov/guidebooks/fishing_guidebook_2027.pdf'); pdf('ut_regs_b','https://wildlife.utah.gov/guidebooks/fishing_guidebook.pdf'); pdf('id_regs','https://idfg.idaho.gov/sites/default/files/seasons-rules-fish-2025-2027.pdf'); pdf('mt_regs','https://fwp.mt.gov/binaries/content/assets/fwp/fish/regulations/2026-fishing-regulations-final-for-web.pdf'); pdf('mt_bull','https://fwp.mt.gov/binaries/content/assets/fwp/fish/bull-trout/2026-bull-trout-regulations.pdf')
