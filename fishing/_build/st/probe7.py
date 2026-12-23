import urllib.request,re
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
def g(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode('utf8','ignore')
    except Exception as e: print('X',u,repr(e)[:120]); return ''
b=g('https://myfwp.mt.gov/fishMT/waterbody/41346'); print('MT len',len(b)); 
js=re.findall(r'<script[^>]+src="([^"]+)"',b); print(js)
for m in re.finditer(r'(?:url|ajax|getJSON|\$\.get|\$\.post|fetch|\.load)\b[^\n]{0,220}',b): print('  ',m.group(0)[:240])
i=b.find('MaxLength'); print(b[max(0,i-1500):i+300])
import urllib.parse
for j in js:
    if re.search('fish|survey|water|report',j,re.I):
        t=g(urllib.parse.urljoin('https://myfwp.mt.gov/fishMT/waterbody/41346',j)); print('JS',j,len(t))
        for m in list(re.finditer(r'(?:url|ajax|getJSON|\$\.get|\$\.post)\b[^\n]{0,200}',t))[:40]: print('    ',m.group(0)[:220])
b=g('https://idfg.idaho.gov/data/fisheries/lss'); print([x for x in re.findall(r'href="([^"]+)"',b) if re.search('report|survey|ifwis|app',x,re.I)][:20])
