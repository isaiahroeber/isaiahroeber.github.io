import os,re,collections
from net import *
OUT=os.environ['OUT']
def t(name,f):
    try: r=f(); print('OK',name,r if r is not None else '')
    except Exception as e: print('X',name,repr(e)[:300])
def item(i):
    j=js(f'https://www.arcgis.com/sharing/rest/content/items/{i}?f=json'); return {k:j.get(k) for k in('title','url','owner','type')}
t('item',lambda:item('7766b318d33d4d9086b6054a0209b248'))
def find():
    for q in('Montana Fish Distribution Streams','owner:mtfwp fish distribution','owner:mtfwp AND fish','Montana MFISH fish distribution','Montana blue ribbon trout streams'):
        r=js('https://www.arcgis.com/sharing/rest/search?'+urllib.parse.urlencode({'q':q,'num':40,'f':'json'})); print('Q',q,r['total'])
        for x in r['results']: print('  ',x['title'],'|',x['type'],'|',x['owner'],'|',x.get('url'))
t('search',find)
def mapper():
    h=get('https://myfwp.mt.gov/fishMT/js/fishMapper.js').decode('utf8','replace'); open(OUT+'/mt_mapper.js','w').write(h); print(len(h),sorted(set(re.findall(r'https?://[^"\'\s]+|/arcgis/[^"\'\s]+',h))))
t('mapper',mapper)
def wb():
    h=open(OUT+'/mt_wb.html').read()
    for m in re.finditer(r'getSpeciesInformationAction',h): print(h[max(0,m.start()-600):m.start()+700]); break
    for q in('?waterbodyId=42978','?fwbId=42978','?id=42978'):
        try: print(q,get('https://myfwp.mt.gov/fishMT/getSpeciesInformationAction'+q,tries=1)[:600])
        except Exception as e: print('X',q,repr(e)[:100])
t('wb',wb)
F='https://fwp-gis.mt.gov/arcgis/rest/services/fish/fishViewer/MapServer'
def soc():
    for l in js(F+'/layers?f=json')['layers']:
        if 21<=l['id']<=36 or l['id'] in(59,60): print(l['id'],l['name'],l.get('geometryType'),[x['name'] for x in l.get('fields') or []])
    for l in(23,26,29,32,35):
        try:
            m,f=layer(f'{F}/{l}',off=.0003); print(l,m['name'],len(f),f[0]['attributes']); savegz(f'{OUT}/MT/soc{l}.json.gz',{'features':f})
        except Exception as e: print('X',l,repr(e)[:200])
t('soc',soc)
t('mt lands',lambda:[(l['id'],l['name']) for l in js('https://fwp-gis.mt.gov/arcgis/rest/services/fwplnd/fwpLands/MapServer?f=json')['layers']])
