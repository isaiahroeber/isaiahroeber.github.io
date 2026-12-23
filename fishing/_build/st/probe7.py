import urllib.request,re,json
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
def g(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode('utf8','ignore')
    except Exception as e: print('X',u,repr(e)[:120]); return ''
t=g('https://myfwp.mt.gov/fishMT/reports/scripts/surveyInfoReport.js')+g('https://myfwp.mt.gov/fishMT/waterbody/41346')
for k in('function populateDatatableRequestParams','fchIdList','fssIdList'):
    for m in list(re.finditer(re.escape(k),t))[:5]: print('==',k,re.sub(r'\s+',' ',t[max(0,m.start()-250):m.start()+900])[:1100])
for u in('https://services3.arcgis.com/Cdxz8r11hT0MGzg1/arcgis/rest/services?f=json',):
    try: print([x['name'] for x in json.loads(g(u))['services'] if re.search('fish|stream|water|lake|strm|hydro',x['name'],re.I)])
    except Exception as e: print(repr(e)[:100])
