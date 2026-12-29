# Utah source adapters. Runs inside build_st.py's namespace.
ALP=9500; WARM=5000; STOL=.0008
J=raw
SPM={'RAINBOW':'Rainbow trout','CUTTHROAT':'Cutthroat trout','TIGER TROUT':'Tiger trout','BROOK TROUT':'Brook trout','CHANNEL CATFISH':'Channel catfish','WIPER':'Wiper','BROWN TROUT':'Brown trout','KOKANEE':'Kokanee salmon','GRAYLING ARCTIC':'Arctic grayling','WALLEYE':'Walleye','MUSKIE TIGER':'Tiger muskie','SPLAKE':'Splake','SUNFISH BLUEGILL':'Bluegill','LAKE TROUT':'Lake trout','BASS LARGEMOUTH':'Largemouth bass','CRAPPIE BLACK':'Black crappie','CRAPPIE WHITE':'White crappie','CUTBOW CTBL*RTWV':'Cutbow','BASS WHITE':'White bass','PERCH YELLOW':'Yellow perch','BASS SMALLMOUTH':'Smallmouth bass','SUNFISH GREEN':'Green sunfish'}
ROWS=J('stocking'); STK=collections.defaultdict(lambda:collections.Counter()); LAST={}
for n,c_,s,q,l_,d in ROWS:
    if s in SPM:
        STK[n][SPM[s]]+=1; k=d[-4:]+'-'+d[:2]+'-'+d[3:5]
        if k>LAST.get(n,('',))[0]: LAST[n]=(k,SPM[s])
LP=collections.defaultdict(list); LN={}
for f in J('stocked_0')['features']:
    a=f['attributes']
    if f.get('geometry'): LP[a['DWR_WaterID']].append(poly(f['geometry'])); LN.setdefault(a['DWR_WaterID'],a['WaterName'])
RAMP=J('ramps_0')['features']; WIA=J('wia_3')['features']
FAC=[]; PAA=[]
for f in RAMP:
    a,g=f['attributes'],f['geometry']; FAC.append({'n':(a['Name'] or a['Water_body']).strip(),'w':a['Water_body'] or '','t':'Boat ramp','o':{'State':'State','Federal':'Federal'}.get(a['OWNER'],a['OWNER'] or ''),'ll':[round(g['y'],5),round(g['x'],5)]})
RVR=re.compile(r"((?:(?:[A-Z][\w']+|of|the) ){1,4}(?:River|Creek|Reservoir|Pond|Bear))"); seen=collections.Counter()
for f in WIA:
    a=f['attributes']; pur=(a.get('PrimaryPurpose') or '').lower()
    if 'ish' not in pur or 'discontinued' in (a.get('Name') or '').lower() or not f.get('geometry'): continue
    d=re.sub(r'\s+',' ',a.get('Description') or ''); ms=[re.sub(r'^(?:This|The|A|An|To|From|Fishing|Fishing WIA|Access|Section|of|the)\s+','',m.strip()) for m in RVR.findall(d)]
    ms=[re.sub(r'^(?:of|the)\s+','',m) for m in ms if not re.match(r'^(Public|WIA)',m)]; w_=ms[0] if ms else ''
    if w_=='Little Bear': w_='Little Bear River'
    g=poly(f['geometry']); g=g if g.is_valid else make_valid(g); p=g.representative_point(); seen[w_]+=1
    nt=' '.join(x.strip() for x in((a.get('SeasonalClosure') or ''),(a.get('SpecialRestrict') or '')) if x and x.strip() and x.strip().lower()!='none')[:220]
    nm=f'{w_} walk-in access' if w_ else 'Walk-in fishing access'; url='https://wildlife.utah.gov/walkinaccess'
    FAC.append({'n':nm,'w':w_,'t':'Walk-in fishing access','o':'Private land leased by Utah DWR','nt':nt,'u':url,'ll':[round(p.y,5),round(p.x,5)]})
    PAA.append((g,{'name':nm,'mgr':'Private land leased by Utah DWR','acc':'OA','src':'Utah DWR','url':url,'nt':(nt+' ' if nt else '')+'Foot access only. Read the signs for this year\u2019s rules.'}))
print('walk-in fishing areas',len(PAA),dict(seen))
wid=lambda l:l.get('wid2') or l['wid']
def has(l): return wid(l) in LP and not l.get('nhd')
def lake_poly(l): return unary_union(LP[wid(l)]) if has(l) else None
def lake_sp(l):
    if l.get('only'): return l['add']
    s=[x for x,c_ in STK.get(LN.get(wid(l),''),collections.Counter()).most_common() if c_>=1] if has(l) else []
    return merge(s,l['add'])
def lake_more(l): return {'sn':LN[wid(l)]} if has(l) else {}
def nice(n):
    n=re.sub(r'\s+(?:[A-Z]{1,3}-?\d+|NBS|GT|BT|BOULDER BT|L-?\d+)$','',n.strip()); n=re.sub(r'^(.*?),\s*(.*)$',r'\2 \1',n) if ',' in n else n
    t=[{'L':'Lake','RES':'Reservoir','RESERVOI':'Reservoir','CR':'Creek','CYN':'Canyon','MT':'Mountain','FK':'Fork','SP':'Spring','SPS':'Springs','PD':'Pond','PDS':'Ponds','P':'Pond','NO':'No.','LK':'Lake','LKS':'Lakes','R':'River','E':'East','W':'West','N':'North','S':'South','U':'Upper'}.get(w,w.title() if not re.match(r'^[IVX]+$',w) else w) for w in n.split()]
    return ' '.join(t).replace("'S","'s")
# added by hand: ways in to a named river that no agency layer lists
FAC+=[{"n": "Powerhouse Lane trailhead", "w": "Mill Creek", "t": "Trailhead, small lot", "o": "BLM land", "nt": "Park only in the lot. The main creek is the right fork; the left fork is the busy waterfall trail.", "u": "https://www.blm.gov/programs/national-conservation-lands/utah/mill-creek-canyon-wsa", "ll": [38.5619, -109.5169], "id": "mill-creek-moab"}, {"n": "Flat Pass road", "w": "Mill Creek", "t": "Park and walk", "o": "About 1.2 miles to the creek on a steep dirt road", "nt": "Starts by the Ken's Lake campground. Rough jeep trail past the creek.", "ll": [38.4766, -109.4221], "id": "mill-creek-moab"}]

def spots():
    out=[]
    for i,ps in LP.items():
        n=LN[i]; s=STK.get(n)
        if not s: continue
        g=unary_union(ps); p=g.representative_point(); ac=transform(to_m,g).area/4046.86
        if ac>9000: continue
        out.append({'n':nice(n),'wc':i,'t':'Water Body','ac':round(ac,1),'sp':[x for x,_ in s.most_common()],'sy':LAST[n][0][:4],'ar':'state','ll':[round(p.y,5),round(p.x,5)]})
    return out
def streams():
    by=collections.defaultdict(list); nm={}
    for r in J('cold'): by[r['id']].append([tuple(p) for p in r['l']]); nm[r['id']]=r['n']
    from shapely.ops import linemerge
    for i,ls in by.items():
        km=sum(LineString(l).length for l in ls)*100
        if km<3: continue
        m=linemerge(ls); yield {'n':nm[i],'c':'cold','s':['Trout where flows and habitat allow (state coldwater class)'],'a':'state','ls':[list(x.coords) for x in (m.geoms if hasattr(m,'geoms') else [m])]}
