import urllib.request,urllib.parse,json
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)','X-Requested-With':'XMLHttpRequest'}
def post(u,d):
    try: r=urllib.request.urlopen(urllib.request.Request('https://myfwp.mt.gov/fishMT/reports/'+u,data=urllib.parse.urlencode(d,doseq=True).encode(),headers=UA),timeout=90); b=r.read().decode('utf8','ignore'); print(u,d,r.headers.get('content-type'),len(b),b[:1500]); return b
    except Exception as e: print('X',u,d,repr(e)[:150])
import sys
IDS=[40827, 40702]
for i in IDS[:2]: post('siGridUpdate',{'waterList':i}); post('siSpeciesSurveySum',{'waterList':i}); post('siSpeciesSum',{'waterList':i})
post('siSpeciesSurveySum',{'waterList':IDS})
