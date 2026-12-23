"""Idaho Fish and Game lake and stream surveys: longest and heaviest measured fish per species and water."""
import csv,io,json,gzip,os,time,collections
from id_try import sess,export,U
csv.field_size_limit(10**8); O=os.environ['OUT']+'/big'; os.makedirs(O,exist_ok=True)
best={}; lk={}; n=0; o=sess(); types=collections.Counter()
for kind,u,btn in (('lake',U+'LakeSurvey/Reports/LakeSurveyReport.aspx?eYear=','RptCSV$'),('stream',U+'streamreports/multisurvey/StreamSurveyMultipleReport.aspx?eYear=','ReportCSV$')):
    for y in range(1956,2027):
        x=b''
        for t in range(3):
            try: x,ct,cd,_,_=export(o,u+str(y),btn); break
            except Exception as e: err=e; time.sleep(4); o=sess()
        if not x or b'SurveyID' not in x[:200]: print(kind,y,'none',len(x)); continue
        c=0
        for r in csv.DictReader(io.StringIO(x.decode('utf8','ignore'))):
            c+=1
            def f(k):
                try: return float(r.get(k) or 0)
                except ValueError: return 0
            L,w=f('Length'),f('Weight')
            if kind=='lake':
                a=lk.setdefault((r.get('LLID'),r.get('LakeName')),[f('LAT'),f('_Long'),{},{}]); a[3 if r.get('FishPresent')=='Absent' else 2][y]=1 if (r.get('FishPresent') or '') in('Present','Absent') or r.get('Species') not in(None,'','None') else 0
            if L<=0: continue
            la,lo=(f('LAT'),f('_Long')) if kind=='lake' else (f('NewLat'),f('NewLong')); types[kind,r.get('LengthType')]+=1
            q=(kind,r.get('LLID'),r.get('LakeName') or r.get('Stream'),r.get('Species') or r.get('SName'),None if kind=='lake' else (round(la,2),round(lo,2)))
            b=best.setdefault(q,[0,la,lo,[]]); b[0]+=1; e=(L,y,w,r.get('LengthType'))
            if len(b[3])<6 or L>b[3][-1][0]: b[3]=sorted(set(b[3]+[e]),key=lambda z:-z[0])[:6]
        n+=c; print(kind,y,c,len(best),flush=True); time.sleep(.4)
json.dump([list(q)+v for q,v in best.items()],gzip.open(O+'/id_max.json.gz','wt')); json.dump([list(k)+v for k,v in lk.items()],open(O+'/id_lakesurveys.json','w')); print('lakes surveyed',len(lk),'only ever empty',sum(1 for v in lk.values() if v[3] and not any(v[2].values()))); print('rows',n,'maxima',len(best),types)
