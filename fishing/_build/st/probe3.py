import os,re,html
from net import *
OUT=os.environ['OUT']; os.makedirs(OUT+'/UT',exist_ok=True); A='https://services.arcgis.com/ZzrwjTRez6FJiOq4/ArcGIS/rest/services/'; U='https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/'
for b in(U,A):
    print([s['name'] for s in js(b+'?f=json')['services'] if re.search(r'dwq|assess|benef|cold|class.?3|303|integrated',s['name'],re.I)])
for u in(U+'UtahStreamsNHD/FeatureServer/0',):
    m=js(u+'?f=json'); print([f['name'] for f in m['fields']],js(u+'/query',dict(where="GNIS_Name IS NOT NULL AND GNIS_Name<>'' AND FCode=46006",returnCountOnly='true',f='json')))
print([(l['id'],l['name']) for l in js('https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer?f=json')['layers']])
for l in(29,30,31,32,33,34,35):
    m=js(f'https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer/{l}?f=json'); print(l,m['name'],[f['name'] for f in m.get('fields') or []][:60])
try:
    m,f=layer(A+'UDWR_Fish_Stocking_Events_1979_2024_VIEW/FeatureServer/0',off=.0001); savegz(f'{OUT}/UT/stocked_0.json.gz',{'features':f}); print('stocked polys',len(f))
except Exception as e: print('X',e)
rows=[]
for y in range(2019,2027):
    try:
        h=get(f'https://dwrapps.utah.gov/fishstocking/FishAjax?y={y}&sort=watername&sortorder=ASC&sortspecific=&whichSpecific=').decode('utf8','replace')
        r=[[html.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',t,re.S)] for t in re.findall(r'<tr[^>]*>(.*?)</tr>',h,re.S)]; r=[x for x in r if len(x)>=6]; rows+=r; print(y,len(h),len(r),r[:2])
    except Exception as e: print('X stock',y,e)
if not rows:
    h=get('https://dwrapps.utah.gov/fishstocking/Fish').decode('utf8','replace'); open(OUT+'/ut_stock.html','w').write(h); print(len(h),re.findall(r'(?:src|href|url)\s*[=:]\s*["\']([^"\']+)',h)[:40]); print(h[:200])
savegz(f'{OUT}/UT/stocking.json.gz',rows)

# coldwater game fish streams: named perennial streams inside water-quality units with beneficial use 3A
from shapely.geometry import Polygon,LineString
from shapely.strtree import STRtree
m,au=layer(U+'DWQAssessmentUnits/FeatureServer/0',off=.0003); print('AU',len(au),[f['name'] for f in m['fields']],au[0]['attributes'])
savegz(f'{OUT}/UT/au_attr.json.gz',[a['attributes'] for a in au])
use=next((f['name'] for f in m['fields'] if 'use' in f['name'].lower() or 'class' in f['name'].lower()),None); print('use field',use)
P=[(Polygon(r).buffer(0),a['attributes']) for a in au for r in a['geometry']['rings'] if len(r)>3 and '3A' in str(a['attributes'].get(use) or a['attributes'])]
t=STRtree([p for p,_ in P]); print('3A polys',len(P))
m,s=layer(U+'UtahStreamsNHD/FeatureServer/0',"GNIS_Name IS NOT NULL AND GNIS_Name<>'' AND FCode IN (46006,55800) AND InUtah=1",fields='OBJECTID,GNIS_ID,GNIS_Name,LengthKM,FCode',off=.0002,n=2000); print('streams',len(s))
keep=[]
for f in s:
    for l in (f.get('geometry') or {}).get('paths',[]):
        if len(l)<2: continue
        q=LineString(l).interpolate(.5,normalized=True); h=[i for i in t.query(q) if P[i][0].contains(q)]
        if h: keep.append({'n':f['attributes']['GNIS_Name'],'id':f['attributes']['GNIS_ID'],'l':l})
print('cold',len(keep)); savegz(f'{OUT}/UT/cold.json.gz',keep)
