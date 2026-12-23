"""Where each Montana survey section on a guide river sits."""
import re,os,json,time
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'get_mt_big.py')).read(); exec(s[:s.index('ids=list(sec)')])
want=set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'mt_rivers.json')))); big=[k for k,v in sec.items() if v[1] in want]; print('to place',len(big),flush=True)
def place(k):
    d=post('siCalcFishDtls',{'fchIdList':sec[k][3][:1],'fssIdList':[k]}); time.sleep(.1)
    return k,next(([x['latitude'],x['longitude']] for x in d if x.get('latitude')),None)
pos=[]
with ThreadPoolExecutor(4) as ex:
    for i,(k,p) in enumerate(ex.map(place,big)):
        if p: pos.append([sec[k][1],sec[k][2]]+p)
        if i%200==0: print(i,len(pos),flush=True)
json.dump(pos,open(O+'/mt_loc.json','w')); print('placed',len(pos))
