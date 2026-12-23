import urllib.request,re
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
for n in(0,600,706,707,708,900,1407):
    for q in(f'page=0%2C{n}',f'page=0,{n}'):
        try: b=urllib.request.urlopen(urllib.request.Request('https://wgfd.wyo.gov/fishing-boating/fishing-challenges/master-angler?'+q,headers=UA),timeout=60).read().decode('utf8','ignore'); t=[re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',r)).strip() for r in re.findall(r'<tr[\s\S]*?</tr>',b)]; print(q,len(b),len(t),[x[-40:] for x in t[-3:]])
        except Exception as e: print(q,repr(e)[:100])
