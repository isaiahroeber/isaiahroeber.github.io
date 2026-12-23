# Montana source adapters. Runs inside build_st.py's namespace.
import time
ALP=6800; WARM=3300; STOL=.0009
J=raw; DI=[(poly(f['geometry']).buffer(0),{'W':'w','C':'c','E':'e'}[f['attributes']['DISTRICT'][0]]) for f in J('districts')['features']]
def district(lon,lat):
    p=Point(lon,lat); return min(DI,key=lambda d:d[0].distance(p))[1]
AX={'yellowstone-billings':'e','missouri-breaks':'e','marias':'e','lake-elmo':'e','two-medicine':'bf','st-mary-river':'bf','duck-lake-mt':'bf','mission-lake-bf':'bf','two-medicine-lower':'bf'}
for w in R: w['area']=AX.get(w['id']) or ('res' if w.get('res')==1 else district(w['at'][1],w['at'][0]))
for w in L: w['area']=AX.get(w['id']) or ('res' if w.get('res')==1 else w.get('area') or district(w['nhd'][2],w['nhd'][1]))
def spm(s):
    s=(s or '').lower()
    for k,v in (('westslope','Westslope cutthroat'),('yellowstone','Yellowstone cutthroat'),('rainbow x','Cutbow'),('cutthroat','Cutthroat trout'),('redband','Redband trout'),('rainbow','Rainbow trout'),('tiger trout','Tiger trout'),('tiger musk','Tiger muskie'),('splake','Splake'),('brown trout','Brown trout'),('brook','Brook trout'),('lake trout','Lake trout'),('golden trout','Golden trout'),('grayling','Arctic grayling'),('kokanee','Kokanee salmon'),('chinook','Chinook salmon'),('coho','Coho salmon'),('walleye','Walleye'),('sauger','Sauger'),('yellow perch','Yellow perch'),('smallmouth bass','Smallmouth bass'),('largemouth','Largemouth bass'),('bluegill','Bluegill'),('pumpkinseed','Pumpkinseed'),('crappie','Black crappie'),('channel cat','Channel catfish'),('burbot','Burbot (ling)'),('bull trout','Bull trout'),('lake whitefish','Lake whitefish'),('mountain whitefish','Mountain whitefish'),('northern pike','Northern pike'),('bullhead','Black bullhead'),('paddlefish','Paddlefish'),('shovelnose','Shovelnose sturgeon'),('drum','Freshwater drum'),('goldeye','Goldeye'),('white sturgeon','White sturgeon')):
        if k in s: return v
    return ''
norm=lambda s:re.sub(r'\b(lake|lakes|reservoir|res|pond|ponds|the|of|number|no|creek|lk)\b|[^a-z0-9]','',re.sub(r'\(.*?\)|/.*','',(s or '').lower()))
RK={'Abundant':0,'Common':1,'Rare':2}
# FWP lake polygons with the species found in each
LF={}
for f in J('lakefish')['features']:
    a=f['attributes']; g=f.get('geometry')
    if not g: continue
    n=a.get('WATERNAME') or a.get('NAME') or a.get('WATERBODY') or ''; q=poly(g); p=q.representative_point(); k=(norm(n),round(p.x,2),round(p.y,2))
    o=LF.setdefault(a.get('LLID') or k,{'n':n,'g':q,'s':{},'id':a.get('LLID')}); s=spm(a.get('SPECIES')); 
    if s: o['s'][s]=min(o['s'].get(s,9),RK.get(a.get('ATTRIBUTE'),1))
NF=len(LF)
for f in J('reflakes')['features']:          # outlines for lakes without a survey record
    a=f['attributes']; n=(a.get('NAME') or '').strip()
    if n and a.get('LLID') and a['LLID'] not in LF and f.get('geometry') and (a.get('ACRES') or 0)>1: LF[a['LLID']]={'n':n,'g':poly(f['geometry']),'s':{},'id':a['LLID']}
LK=list(LF.values()); LT=STRtree([o['g'] for o in LK]); print('FWP lakes with fish',NF,'all named',len(LK))
# stocking records are points
PTS=[]
for f in J('stock')['features']:
    a,g=f['attributes'],f.get('geometry'); s=spm(a['SPECIES'])
    if not g or not s or not isinstance(g.get('x'),(int,float)) or not a['PLANTDATE']: continue
    y=time.gmtime(max(0,a['PLANTDATE']/1000)).tm_year
    if y>=1980: PTS.append((g['x'],g['y'],a['WATERBODY'] or '',s,y))
SP_=collections.defaultdict(lambda:[collections.Counter(),0,'',None])
for x,y,n,s,yr in PTS:
    o=SP_[(norm(n),round(x,2),round(y,2))]; o[0][s]+=1 if yr>=2000 else .2; o[1]=max(o[1],yr); o[2]=n; o[3]=(x,y)
SL=list(SP_.values()); ST_=STRtree([Point(o[3]) for o in SL]); print('stocked places',len(SL))
M={}
for l in L:
    n,la,lo_=l['nhd']; p=Point(lo_,la); best=None
    for i in LT.query(p.buffer(.12)):
        o=LK[i]; d=o['g'].distance(p); same=norm(n)==norm(o['n']) and norm(n)!=''
        if same or d<.0012:
            sc=(not same,round(d,2),-len(o['s']),d)
            if best is None or sc<best[0]: best=(sc,i)
    if best: M[l['id']]=best[1]; o=LK[best[1]]; print(f"  lake {l['id']:24s} -> {o['n']} {round(best[0][3]*100,1)} km {'NAME' if not best[0][0] else 'AT POINT'} {sorted(o['s'],key=o['s'].get)[:6]}")
    else: print('  ? no match in state data',l['id'],n)
def has(l): return l['id'] in M
for l in L: l['wid']='mt'+str(M[l['id']]) if l['id'] in M else ''
SN={}
def lake_poly(l): return LK[M[l['id']]]['g'] if has(l) else None
def near_stock(g,r=.004):
    c=collections.Counter(); yr=0
    for i in ST_.query(g.buffer(r)):
        o=SL[i]
        if o[1]>=2008: c+=o[0]; yr=max(yr,o[1])
    return c,yr
def lake_sp(l):
    s=[]
    if has(l):
        o=LK[M[l['id']]]; s=[x for x in sorted(o['s'],key=o['s'].get) if o['s'][x]<2]
        s=merge(s,[x for x,n in near_stock(o['g'])[0].most_common() if n>=1])
    a=merge(l['add'],s)
    if {'Westslope cutthroat','Yellowstone cutthroat'}&set(a): a=[x for x in a if x!='Cutthroat trout']
    return [x for x in a if not(l['id']=='duck-lake-mt' and x=='Bull trout')][:14]
def lake_more(l): return {'sn':LK[M[l['id']]]['id']} if has(l) and LK[M[l['id']]]['id'] else {}
FAC=[]; PAA=[]
for f in J('fas')['features']:
    a=f['attributes']; b=a.get('BOAT_FAC') or ''; e=[x for x in ('Camping' if a.get('CAMPING') not in(None,'No') else '','Dock' if 'Dock' in b else '') if x]
    FAC.append({'n':a['NAME'].strip()+' FAS','w':'','t':'Boat ramp' if 'Ramp' in b else 'Fishing access','o':'Montana Fish, Wildlife & Parks','nt':', '.join(e),'u':a.get('WEB_PAGE') or '','ll':[round(a['LATITUDE'],5),round(a['LONGITUDE'],5)]})
for f in J('other')['features']:
    a,g=f['attributes'],f['geometry']; FAC.append({'n':a['SITE_NAME'].strip(),'w':a.get('WATERBODY') or '','t':'Fishing access','o':a.get('OWNER') or '','ll':[round(g['y'],5),round(g['x'],5)]})
for f in J('blmrec')['features']:
    a,g=f['attributes'],f.get('geometry')
    if g and (a.get('LAUNCH') or a.get('FISHING')): FAC.append({'n':(a['DESCRIPTIO'] or 'BLM site').title(),'w':'','t':'Boat ramp' if a.get('LAUNCH') else 'Fishing access','o':'Bureau of Land Management','ll':[round(g['y'],5),round(g['x'],5)]})
for n,mgr,t in(('fasb','Montana Fish, Wildlife & Parks','Fishing access site'),('lnd5','Montana State Parks','State park'),('lnd8','Montana Fish, Wildlife & Parks','Wildlife management area')):
    for f in J(n)['features']:
        if f.get('geometry'):
            a=f['attributes']; nm=(a.get('NAME') or t).strip(); PAA.append((poly(f['geometry']),{'name':nm+(' FAS' if n=='fasb' else ''),'mgr':mgr,'acc':'OA','src':'Montana FWP','url':a.get('WEB_PAGE') or '','nt':'Many wildlife areas close December 1 to May 15.' if n=='lnd8' else ''}))
print('access sites',len(FAC),'areas',len(PAA))
def spots():
    out=[]; used=set(M.values()); done=[]
    for i,o in enumerate(LK):
        if i in used: continue
        s=[x for x in sorted(o['s'],key=o['s'].get)]; c,yr=near_stock(o['g'],.002); s=merge(s,[x for x,n in c.most_common() if n>=1 and (o['s'] or yr>=2010)])
        if not s or not o['n']: continue
        p=o['g'].representative_point(); r={'n':o['n'].strip(),'wc':'mt%.3f,%.3f'%(p.x,p.y),'t':'Water Body','ac':round(transform(to_m,o['g']).area/4046.86,1),'sp':s[:9],'ar':district(p.x,p.y),'ll':[round(p.y,5),round(p.x,5)]}
        if yr: r['sy']=str(yr)
        out.append(r); done.append(p)
    T=STRtree([o['g'] for o in LK])
    for c,yr,n,xy in SL:
        if yr<2010 or not n or not re.search(r'(?i)lake|reservoir|pond|\blk\b',n): continue
        p=Point(xy)
        if len(T.query(p.buffer(.004)))and any(LK[i]['g'].distance(p)<.004 for i in T.query(p.buffer(.004))): continue
        out.append({'n':n.strip(),'wc':'mt%.3f,%.3f'%xy,'t':'Water Body','sp':[x for x,_ in c.most_common()][:6],'sy':str(yr),'ar':district(*xy),'ll':[round(xy[1],5),round(xy[0],5)]})
    return out
def streams():
    nm=collections.defaultdict(list)
    for f in J('abund')['features']:
        a=f['attributes']; q=spm(a.get('SPECIES')); n=(a.get('WATERNAME') or '').strip()
        if not q or not n or not f.get('geometry'): continue
        nm[n].append((q,RK.get(a.get('ATTRIBUTE'),1),[l for l in f['geometry']['paths'] if len(l)>1]))
    by={}
    for n,fs in nm.items():                 # the same name is used all over the state: join only pieces that touch
        cl=[]
        for q,rk,ls in fs:
            if not ls: continue
            g=unary_union([LineString(l) for l in ls]); hit=[c for c in cl if c['g'].distance(g)<.01]
            c={'n':n,'s':{},'L':{},'g':g}
            for h in hit:
                cl.remove(h); c['g']=unary_union([c['g'],h['g']])
                for x,v in h['s'].items(): c['s'][x]=min(c['s'].get(x,9),v)
                for x,v in h['L'].items(): c['L'].setdefault(x,[]).extend(v)
            c['s'][q]=min(c['s'].get(q,9),rk); c['L'].setdefault(q,[]).extend(ls); cl.append(c)
        for i,c in enumerate(cl): by[n,i]=c
    for k,o in by.items():
        g=[s for s in o['s'] if not(s in('Bull trout',) and len(o['s'])>1)]; best=max(o['L'].values(),key=lambda v:sum(LineString(l).length for l in v if len(l)>1)); keep=[l for l in best if len(l)>1]
        if sum(LineString(l).length for l in keep)*100<4: continue
        m=LineString(max(keep,key=len)).interpolate(.5,normalized=True); s=sorted(o['s'],key=o['s'].get)
        cold=any(re.search('trout|cutthroat|grayling|whitefish',x) for x in s); yield {'n':o['n'],'c':'cold' if cold else 'orange','s':[x+(' (release)' if x=='Bull trout' else '')+(' (rare)' if o['s'][x]==2 else '') for x in s][:8],'a':district(m.x,m.y),'ls':keep}
