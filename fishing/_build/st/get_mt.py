import os,collections
from net import *
OUT=os.environ['OUT']; os.makedirs(OUT+'/MT',exist_ok=True); B='https://services3.arcgis.com/Cdxz8r11hT0MGzg1/arcgis/rest/services/'
for s in js(B+'?f=json')['services']: print(s['name'],s['type'])
for n,k in (('Montana_Fish_Distribution_(Abundance)_-_Streams_View','abund'),('Montana_Fish_Distribution_(Presence)_-_Streams_View_Layer','pres')):
    try:
        b=B+urllib.parse.quote(n)+'/FeatureServer'; l=js(b+'?f=json')['layers']; print(n,[(x['id'],x['name']) for x in l]); m=js(f"{b}/{l[0]['id']}?f=json"); print([x['name'] for x in m['fields']],js(f"{b}/{l[0]['id']}/query",dict(where='1=1',returnCountOnly='true',f='json')))
        if k=='abund':
            m,f=layer(f"{b}/{l[0]['id']}",off=.0004,n=2000); print(len(f),f[0]['attributes']); 
            for c in f[0]['attributes']:
                v=collections.Counter(str(x['attributes'][c]) for x in f)
                if len(v)<120: print(c,v.most_common(60))
            savegz(f'{OUT}/MT/abund.json.gz',{'features':f})
    except Exception as e: print('X',n,repr(e)[:300])
for u,k in (('https://services1.arcgis.com/754BERmVIq3RqSf8/arcgis/rest/services/Montana_Blue_Ribbon_Streams/FeatureServer','blue'),('https://services1.arcgis.com/754BERmVIq3RqSf8/arcgis/rest/services/MT_Red_Ribbon_Streams/FeatureServer','red')):
    try:
        l=js(u+'?f=json')['layers'][0]['id']; m,f=layer(f'{u}/{l}',off=.0005); print(k,len(f),f[0]['attributes']); savegz(f'{OUT}/MT/{k}.json.gz',{'features':f})
    except Exception as e: print('X',k,repr(e)[:200])
import subprocess
A='https://fwp.mt.gov/binaries/content/assets/fwp/commission/2026/oct-14/fish/regs/'
for n in('2027-2028-fishing-regulation-proposals-commission.pdf',):
    try: open('/tmp/a.pdf','wb').write(get(A+n)); subprocess.run(['pdftotext','/tmp/a.pdf',OUT+'/mt_2027_flow.txt']); print(n,os.path.getsize(OUT+'/mt_2027_flow.txt'))
    except Exception as e: print('X',n,repr(e)[:200])
