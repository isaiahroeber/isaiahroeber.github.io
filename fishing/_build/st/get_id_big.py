import os,subprocess,csv,glob,json,gzip,collections,sys
csv.field_size_limit(10**8); H=os.path.dirname(os.path.abspath(__file__)); W=os.environ['RUNNER_TEMP']+'/pw'; os.makedirs(W,exist_ok=True); O=os.environ['OUT']+'/big'
subprocess.run('npm i --silent playwright-core@1.48.0',shell=True,cwd=W); subprocess.run(['node',H+'/get_id_big.js'],env={**os.environ,'NODE_PATH':W+'/node_modules'})
best={}; heads=set(); n=0
for f in sorted(glob.glob(O+'/id/*.csv')):
    k=os.path.basename(f).split('_')[0]
    with open(f,encoding='utf-8-sig',errors='ignore',newline='') as h:
        for r in csv.DictReader(h):
            r={(a or '').replace(' ','').lower():(v or '').strip() for a,v in r.items() if a}; heads.add((k,tuple(r)[:60])); n+=1
            try: L=float(r.get('length') or 0)
            except ValueError: L=0
            try: w=float(r.get('weight') or 0)
            except ValueError: w=0
            if L<=0 and w<=0: continue
            nm=r.get('lakename') or r.get('stream'); la=r.get('lat') or r.get('newlat'); lo=r.get('long') or r.get('newlong')
            q=(k,r.get('llid'),nm,r.get('species'),(round(float(la),2),round(float(lo),2)) if k=='stream' and la not in(None,'','NULL') and lo not in(None,'','NULL') else None)
            o=best.setdefault(q,[0,None,0,None,0,la,lo,r.get('lengthtype')]); o[4]+=1
            if L>o[0]: o[0]=L; o[1]=r.get('year'); o[7]=r.get('lengthtype')
            if w>o[2]: o[2]=w; o[3]=r.get('year')
json.dump([list(q)+v for q,v in best.items()],gzip.open(O+'/id_max.json.gz','wt')); print('fish rows',n,'maxima',len(best)); [print(h) for h in heads]
subprocess.run(['rm','-r',O+'/id'])
