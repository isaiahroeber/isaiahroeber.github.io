import urllib.request,re
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
def g(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read().decode('utf8','ignore')
    except Exception as e: print('X',u,repr(e)[:120]); return ''
b=g('https://myfwp.mt.gov/fishMT/waterbody/41346')
for k in('siGridUpdate','siSpeciesSurveySum','siCalcFishDtls'):
    i=b.find('/fishMT/reports/'+k); print('=====',k,re.sub(r'\s+',' ',b[max(0,i-500):i+1300]))
t=g('https://myfwp.mt.gov/fishMT/reports/scripts/surveyInfoReport.js'); print('=====JS',re.sub(r'\s+',' ',t)[:7000])
b=g('https://idfg.idaho.gov/data/fisheries/lss'); i=b.find('Report Builder'); print('=====ID',b[max(0,i-900):i+700])
