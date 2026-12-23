import urllib.request,urllib.parse,json,re,collections
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)','X-Requested-With':'XMLHttpRequest'}
def post(u,d,n=700):
    try: r=urllib.request.urlopen(urllib.request.Request('https://myfwp.mt.gov/fishMT/reports/'+u,data=urllib.parse.urlencode(d,doseq=True).encode(),headers=UA),timeout=300); b=r.read().decode('utf8','ignore'); print(u,str(d)[:200],len(b),b[:n]); return json.loads(b)
    except Exception as e: print('X',u,str(d)[:200],repr(e)[:150]); return {'data':[]}
for d in({'fchIdList[]':[70809325,70810909],'fssIdList[]':[12723,12723],'waterList':40827},{'fchIdList':[70809325,70810909],'fssIdList':[12723],'waterList':40827}):
    for u in('siSpeciesSurveySum','siCalcFishDtls'): post(u,d)
r=post('siGridUpdate',{'regionList':3},300)['data']; print('region 3',len(r),len({x.get('fwbId') for x in r}),collections.Counter(x.get('water') for x in r).most_common(8))
def g(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read())
from importlib import util
s=open(__file__.replace('probe9.py','get_mt2.py')).read(); h=re.search(r'https://services[^/]*/[^/]+/',s) or re.search(r'https://services[^/]*/[^/]+/',open(__file__.replace('probe9.py','get_mt.py')).read()); print('host',h and h.group(0))
if h:
    try: print([x['name'] for x in g(h.group(0)+'arcgis/rest/services?f=json')['services'] if re.search('fish|stream|refrnc|survey',x['name'],re.I)][:80])
    except Exception as e: print(repr(e)[:200])
