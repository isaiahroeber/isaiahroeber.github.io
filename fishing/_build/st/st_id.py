# Idaho source adapters. Runs inside build_st.py's namespace.
ALP=7000; WARM=3000; STOL=.0008
J=raw; REG={1:'ph',2:'cw',3:'sw',4:'mv',5:'se',6:'us',7:'sa',8:'sw'}
RA={'Panhandle':'ph','Clearwater':'cw','Salmon River Country':'sa','Boise, Payette & Southwest':'sw','Wood River & Magic Valley':'mv','Henrys Fork & Teton':'us','South Fork & Upper Snake':'us','Southeast Idaho':'se'}
RX={'little-salmon':'sw','sf-salmon':'sw','big-creek-mf':'sw','salmon-riggins':'cw','sf-boise-upper':'mv','big-lost':'us','big-lost-upper':'us','jarbidge-bruneau':'mv','blackfoot-upper':'se','blackfoot-lower':'se','snake-blackfoot-af':'se','mccoy-creek':'us','anderson-ranch':'mv','little-camas':'mv','trinity-lakes':'mv','bruneau-dunes':'mv'}
for w in R+L: w.setdefault('area','res' if w.get('res')==1 else RX.get(w['id'],RA[w['region']]))
def spm(s):
    s=(s or '').lower()
    for k,v in (('westslope','Westslope cutthroat'),('yellowstone','Yellowstone cutthroat'),('henrys lake','Yellowstone cutthroat'),('bonneville cut','Bonneville cutthroat'),('bear lake cut','Bonneville cutthroat'),('lahontan','Cutthroat trout'),('rainbow x','Cutbow'),('hybrid','Cutbow'),('cutbow','Cutbow'),('cutthroat','Cutthroat trout'),('tiger trout','Tiger trout'),('tiger musk','Tiger muskie'),('splake','Splake'),('steelhead','Rainbow trout'),('rainbow','Rainbow trout'),('brown trout','Brown trout'),('brook','Brook trout'),('lake trout','Lake trout'),('golden','Golden trout'),('grayling','Arctic grayling'),('kokanee','Kokanee salmon'),('sockeye',''),('chinook','Chinook salmon'),('coho','Coho salmon'),('walleye','Walleye'),('perch','Yellow perch'),('smallmouth','Smallmouth bass'),('largemouth','Largemouth bass'),('bluegill','Bluegill'),('crappie','Black crappie'),('channel cat','Channel catfish'),('sturgeon','White sturgeon'),('burbot','Burbot (ling)')):
        if k in s: return v
    return ''
STK=collections.defaultdict(collections.Counter); LAST={}; NM={}; miss=collections.Counter()
for i,n,loc,trib,q_,s,ln,d,hi in J('stocking'):
    s_=spm(s); NM.setdefault(i,n)
    if not s_: miss[s]+=1; continue
    STK[i][s_]+=1; k=d[-4:]+'-'+d[:2]+'-'+d[3:5]
    if k>LAST.get(i,('',))[0]: LAST[i]=(k,s_)
print('stocked species not used',miss.most_common(12))
HL={}
for f in J('lakes')['features']:
    a=f['attributes']
    if f.get('geometry') and a.get('LLID'):
        g=poly(f['geometry']); 
        if a['LLID'] in HL: HL[a['LLID']][0]=unary_union([HL[a['LLID']][0],g])
        else: HL[a['LLID']]=[g,a]
IDS=list(HL); T_=STRtree([HL[i][0].representative_point() for i in IDS]); PT=T_.geometries
def region(lon,lat):
    p=Point(lon,lat); c=sorted(T_.query(p.buffer(.25)),key=lambda i:PT[i].distance(p))[:4]; r={HL[IDS[i]][1].get('REGION_ID') for i in c}
    return REG.get(r.pop(),'state') if len(r)==1 else 'state'
norm=lambda s:re.sub(r'\b(lake|lakes|reservoir|res|pond|ponds|the|of|number|no|creek)\b|[^a-z0-9]','',(s or '').lower())
MATCH={}
for l in L:
    q=l.pop('llid',None)
    if q in HL: MATCH[l['id']]=q; continue
    n,la,lo_=l['nhd']; p=Point(lo_,la); best=None
    for i,(g,a) in HL.items():
        c=g.representative_point()
        if abs(c.x-lo_)>.25 or abs(c.y-la)>.2: continue
        d=g.distance(p); same=any(norm(n) and norm(n)==norm(x) for x in (a.get('NAME'),a.get('Variant')))
        if same or d<.0008:
            if best is None or (not same,d)<best[0]: best=((not same,d),i)
    if best and (not best[0][0] or best[0][1]<.0008): MATCH[l['id']]=best[1]; print(f"  lake {l['id']:22s} -> {HL[best[1]][1].get('NAME')} {round(best[0][1]*100,1)} km {HL[best[1]][1].get('Acres')} ac {'NAME' if not best[0][0] else 'AT POINT'} stocked {len(STK.get(best[1],{}))}")
    else: print('  ? no match in state data',l['id'],n)
def has(l): return l['id'] in MATCH
for l in L: l['wid']=MATCH.get(l['id'],'')
def lake_poly(l): return HL[MATCH[l['id']]][0] if has(l) else None
def lake_sp(l):
    c=STK.get(MATCH.get(l['id'],''),collections.Counter()); s=[x for x,_ in c.most_common()]
    if {'Westslope cutthroat','Yellowstone cutthroat','Bonneville cutthroat'}&set(l['add']+s): s=[x for x in s if x!='Cutthroat trout']
    return merge(l['add'],s)
def lake_more(l): return {'sn':MATCH[l['id']]} if has(l) else {}
FAC=[]; PAA=[]
for f in J('access_0')['features']:
    a=f['attributes']
    if a['status'] not in('Active','Closed','Inactive') or a['status']!='Active': continue
    g=f['geometry']; e=[t for k,t in(('dock','Dock'),('camp','Camping'),('rest','Restroom')) if a.get(k)=='yes']; nt=(a.get('public_info_notes') or '').strip()
    FAC.append({'n':a['site_name'].strip(),'w':'','t':'Boat ramp' if a.get('ramp')=='yes' else 'Fishing access','o':'Idaho Fish and Game','nt':'. '.join([x for x in [', '.join(e)] if x]),'u':'https://idfg.idaho.gov/access','ll':[round(g['y'],5),round(g['x'],5)]})
NOW=time.time()*1000 if 'time' in globals() else 1.798e12
for f in J('yes_0')['features']:
    a=f['attributes']
    if not a.get('fishing') or a.get('active')!='Y' or (a.get('accessend') or 9e15)<NOW or not f.get('geometry'): continue
    g=poly(f['geometry']); PAA.append((g,{'name':a['name'].strip()+' (Access Yes)','mgr':'Private land open through Access Yes','acc':'OA','src':'IDFG','url':'https://idfg.idaho.gov/yes','nt':'Fishing allowed.'+(' Contact the landowner first.' if a.get('landnotify')==0 else '')+' Read the rules for this property before you go.'}))
print('access sites',len(FAC),'access yes',len(PAA))
def spots():
    out=[]; used=set(MATCH.values())
    for i,c in STK.items():
        if i in used or i not in HL: continue
        g,a=HL[i]; s=[x for x,_ in c.most_common()]
        if not s or int(LAST[i][0][:4])<2008: continue
        n=NM[i] if not re.match(r'(?i)unnamed',NM[i]) else (a.get('NAME') or ''); 
        if not n: continue
        p=g.representative_point(); el=a.get('ELEV_M') or 0
        o={'n':n.strip(),'wc':i,'t':'Water Body','ac':round(a.get('Acres') or transform(to_m,g).area/4046.86,1),'sp':s,'sy':LAST[i][0][:4],'ar':REG.get(a.get('REGION_ID'),'state'),'ll':[round(p.y,5),round(p.x,5)]}
        if 200<el<3900: o['e']=round(el*3.28084)
        out.append(o)
    return out
def streams():
    N={'Westslope cutthroat trout':'Westslope cutthroat','Bull trout':'Bull trout (release)','Redband trout':'Redband trout','Steelhead':'Steelhead','Chinook salmon':'Chinook salmon','Yellowstone cutthroat trout':'Yellowstone cutthroat','White sturgeon':'White sturgeon','Bonneville cutthroat trout':'Bonneville cutthroat','Coho salmon':'Coho salmon'}
    by={}
    for f in J('dist_0')['features']:
        a=f['attributes']; s=N.get(a['SPECIE']); n=(a.get('Name') or '').strip()
        if not s or not n or re.match(r'(?i)unnamed',n) or not f.get('geometry'): continue
        o=by.setdefault(a['LocationID'],{'n':n,'s':[],'L':{}})
        if s not in o['s']: o['s'].append(s)
        o['L'].setdefault((s,),[]).extend(f['geometry'].get('paths',[]))
    for i,o in by.items():
        ls=max(o['L'].values(),key=lambda v:sum(LineString(l).length for l in v if len(l)>1))
        seen=set(); keep=[]
        for l in ls:
            k=(tuple(l[0]),tuple(l[-1]),len(l))
            if k not in seen and len(l)>1: seen.add(k); keep.append(l)
        if sum(LineString(l).length for l in keep)*100<3: continue
        m=LineString(keep[0]).interpolate(.5,normalized=True)
        yield {'n':o['n'],'c':'cold','s':o['s'],'a':region(m.x,m.y),'ls':keep}
