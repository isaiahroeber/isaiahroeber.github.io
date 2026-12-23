"""Montana FWP FishMT survey summaries: longest and heaviest fish per species, water and section."""
import urllib.request,urllib.parse,json,os,time,collections,gzip
from concurrent.futures import ThreadPoolExecutor
O=os.environ['OUT']+'/big'; os.makedirs(O,exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)','X-Requested-With':'XMLHttpRequest'}
def post(u,d):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request('https://myfwp.mt.gov/fishMT/reports/'+u,data=urllib.parse.urlencode(d,doseq=True).encode(),headers=UA),timeout=300).read())['data']
        except Exception as e: err=e; time.sleep(5*(i+1))
    print('X',u,str(d)[:120],repr(err)[:100],flush=True); return []
sec={}
for r in range(1,9):
    g=post('siGridUpdate',{'regionList':r}); print('region',r,len(g),flush=True)
    for x in g:
        if x.get('fssId') and x.get('species'): s=sec.setdefault(x['fssId'],[x['fwbId'],x['water'],x.get('fssSecname'),[]]); s[3].append(x['fchId'])
print('sections',len(sec),'waters',len({s[0] for s in sec.values()}),flush=True)
ids=list(sec); best={}; rows=0
def batch(i):
    b=ids[i:i+25]; time.sleep(.2); return post('siSpeciesSurveySum',{'fchIdList':[c for k in b for c in sec[k][3][:3]],'fssIdList':b})
t=time.time()
with ThreadPoolExecutor(3) as ex:
    for n,d in enumerate(ex.map(batch,range(0,len(ids),25))):
        rows+=len(d)
        for x in d:
            k=(x.get('llid'),x.get('waterbody'),x.get('section'),x.get('species')); o=best.setdefault(k,[0,None,0,None,0]); o[4]+=x.get('count') or 0
            if (x.get('maxLength') or 0)>o[0]: o[0]=x['maxLength']; o[1]=x.get('surveyYear')
            if (x.get('maxWeight') or 0)>o[2]: o[2]=x['maxWeight']; o[3]=x.get('surveyYear')
        if n%40==0: print(n,rows,len(best),round(time.time()-t),flush=True)
json.dump([list(k)+v for k,v in best.items()],gzip.open(O+'/mt_max.json.gz','wt')); print('rows',rows,'maxima',len(best))
# where each river section is
W={s[1] for s in sec.values()}; pos={}
R=[k for k,s in sec.items() if any(w in (s[1] or '') for w in ('River','Creek','Fork')) ]; nm=collections.Counter(sec[k][1] for k in R)
big=[k for k in R if nm[sec[k][1]]>=6]; print('river sections',len(R),'to place',len(big),flush=True)
def place(k):
    d=post('siCalcFishDtls',{'fchIdList':sec[k][3][:1],'fssIdList':[k]}); time.sleep(.1)
    return k,next(([x['latitude'],x['longitude']] for x in d if x.get('latitude')),None)
with ThreadPoolExecutor(4) as ex:
    for k,p in ex.map(place,big[:4000]):
        if p: pos[k]=p
json.dump([[sec[k][1],sec[k][2]]+p for k,p in pos.items()],open(O+'/mt_sec.json','w')); print('placed',len(pos))
