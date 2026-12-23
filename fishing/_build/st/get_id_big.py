"""Idaho Fish and Game lake and stream surveys: longest and heaviest measured fish per species and water."""
import csv,io,json,gzip,os,time,collections
from id_try import sess,export,U
csv.field_size_limit(10**8); O=os.environ['OUT']+'/big'; os.makedirs(O,exist_ok=True)
best={}; n=0; o=sess(); types=collections.Counter()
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
            if L<=0: continue
            la,lo=(f('LAT'),f('_Long')) if kind=='lake' else (f('NewLat'),f('NewLong')); types[kind,r.get('LengthType')]+=1
            q=(kind,r.get('LLID'),r.get('LakeName') or r.get('Stream'),r.get('Species') or r.get('SName'),None if kind=='lake' else (round(la,2),round(lo,2)))
            b=best.setdefault(q,[0,None,0,None,0,la,lo,None]); b[4]+=1
            if L>b[0]: b[0]=L; b[1]=y; b[7]=r.get('LengthType'); b[2]=w; b[3]=r.get('ProjectLeader') and None
        n+=c; print(kind,y,c,len(best),flush=True); time.sleep(.4)
json.dump([list(q)+v for q,v in best.items()],gzip.open(O+'/id_max.json.gz','wt')); print('rows',n,'maxima',len(best),types)
