"""Biggest fish on record per water and species -> data/big.json (guide waters) and data/big/<st>.json (small lakes and streams).
usage: build_big.py <folder with the downloaded sources>.  Row: [inches, pounds, year, kind, 1 if only the river is known, fish measured]"""
import json,re,sys,os,gzip,math,collections
import big_records as BR
SRC=sys.argv[1]+'/'; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../data/'); ST=['CO','WY','UT','ID','MT']
load=lambda st,n: json.load(open(D+('' if st=='CO' else st.lower()+'/')+n+'.json'))
FN=[(r'^sunfish \(','sunfish'),(r'steelhead','steelhead'),(r'snake river( fine\S*)? cutt','snake'),(r'cutbow|rainbow ?x ?cutt|cutt\S* ?x ?rainbow|rainbow.{0,3}cutthroat','cutbow'),(r'cutthroat','cutthroat'),(r'redband|rainbow|gerrard|^rbt','rainbow'),(r'brown trout|german brown','brown'),(r'brook trout','brook'),(r'tiger trout','tiger'),(r'splake','splake'),
 (r'lake trout','laker'),(r'arctic char','char'),(r'golden trout','golden'),(r'kokanee','kokanee'),(r'chinook','chinook'),(r'coho','coho'),(r'bull trout','bull'),(r'grayling','grayling'),(r'lake whitefish','lakewhite'),(r'mountain whitefish|mtn whitefish','whitefish'),(r'tiger musk','tigermuskie'),(r'pike$|northern pike','pike'),(r'saug ?eye','saugeye'),(r'walleye','walleye'),
 (r'sauger','sauger'),(r'yellow perch','perch'),(r'smallmouth|s\.m\.','smallmouth'),(r'largemouth|l\.?m\.? bass','largemouth'),(r'green sunfish','greensunfish'),(r'pumpkin','pumpkinseed'),(r'redear','redear'),(r'^sunfish \(','sunfish'),(r'bluegill','bluegill'),(r'crappie','crappie'),(r'channel cat|c\. catfish','channelcat'),(r'blue catfish','bluecat'),(r'flathead cat',None),
 (r'bullhead','bullhead'),(r'common carp|^carp','carp'),(r'wiper|striped bass hy|hybrid striped','wiper'),(r'white bass','whitebass'),(r'striped bass','striper'),(r'freshwater drum','drum'),(r'burbot|^ling','burbot'),(r'white sturgeon','whitesturgeon'),(r'shovelnose','sturgeon'),(r'stonecat','stonecat'),(r'rock bass','rockbass'),(r'goldeye','goldeye'),(r'paddlefish','paddlefish')]
def fkey(n):
    n=n.lower().strip()
    if re.search(r'sunfish.*(hybrid| x )|hybrid.*sunfish|(brook|bull).*(hybrid| x )|(hybrid| x ).*(brook|bull)|sauger ?x|unidentified|unknown|sculpin|sucker|dace|shiner|chub|minnow',n): return None
    if re.search(r'(hybrid| x )',n) and 'cutt' in n and ('rainbow' in n or 'redband' in n): return 'cutbow'
    if 'westslope' in n and 'yellowstone' in n: return 'cutthroat'
    for r,k in FN:
        if re.search(r,n): return None if ('hybrid' in n or ' x ' in n) and k not in('cutbow','wiper') else k
# nothing measured in a survey gets in if it's longer than any rod-and-reel record in the region
CAP=dict(brown=40,rainbow=40,cutthroat=32,snake=31,cutbow=41,brook=26,tiger=37.5,splake=36.5,laker=49,char=27,golden=28,kokanee=28,chinook=42,coho=33,bull=39,grayling=20.5,lakewhite=27,whitefish=24,tigermuskie=58,pike=50,walleye=35,saugeye=30,sauger=28.5,perch=17,smallmouth=24,largemouth=27,greensunfish=11.5,pumpkinseed=10.75,redear=13,bluegill=13.5,crappie=19,
 channelcat=42,bluecat=43,bullhead=20.5,carp=42,wiper=34.5,whitebass=24,striper=46,drum=34,burbot=44,whitesturgeon=144,sturgeon=46,stonecat=11,rockbass=13,goldeye=18,paddlefish=80,steelhead=44)
def okfish(k,L,w):                                       # inches, pounds: is the length believable, and the weight for that length?
    if not 0<L<=CAP.get(k,0): return None
    if w:
        K=w*453.6/((L*2.54)**3)*1e5/1000*1
        K=w*453592/((L*25.4)**3)*100   # condition factor
        lo,hi=(.35,1.15) if k in('burbot','pike','tigermuskie','sturgeon','whitesturgeon') else (.4,2.6) if k in('bluegill','sunfish','pumpkinseed','greensunfish','redear','crappie','smallmouth','largemouth','wiper','whitebass','carp','drum','rockbass','bullhead') else (.45,1.75)
        if K<lo/1: return 'heavy?' if K<lo*.3 else 'noweight'
        if K>hi: return 'bad' if K>hi*1.6 else 'noweight'
    return 'ok'
def km(a,b): return math.hypot((a[0]-b[0])*111.2,(a[1]-b[1])*111.2*math.cos(math.radians(a[0])))
def nz(n):
    n=n.lower().replace('’','').replace("'",''); n=re.sub(r'\(.*?\)','',n)
    n=re.sub(r'\bres(\b|er\w*|iv\w*|ev\w*|erv\w*)','',n); n=re.sub(r'\b(lake|lakes|no|pond|ponds|the)\b|[#.,]','',n).replace('desmet','de smet').replace('saint ','st '); return ' '.join(sorted(n.split()))
def rnz(n): return re.sub(r'\s+',' ',re.sub(r'[^a-z ]','',n.lower().replace('north fork','nf').replace('south fork','sf').replace('middle fork','mf').replace('east fork','ef').replace('west fork','wf').replace('saint','st').replace("coeur d'alene",'coeur dalene').replace('coeur d’alene','coeur dalene').replace('fk','fork').replace(' river','').replace(' r ',' ').replace(' creek','').replace(' cr ',' ').replace(' of the',''))).strip()
raw=collections.defaultdict(lambda: collections.defaultdict(list)); smallraw={s:{} for s in ST}; W={}; stat=collections.Counter()
for s in ST:
    for w in load(s,'waters'): w['st']=s; W[w['id']]=w
    for l in load(s,'lakes'): l['st']=s; l['lake']=1; W[l['id']]=l
F={s:load(s,'fish')['w'] for s in ST}; SZ=json.load(open(D+'fish.json'))['sp']; SZX={s:(load(s,'fish')['sp'] if s!='CO' else SZ) for s in ST}
def add(i,k,L,w,y,kind,wide=0,n=0): raw[i][k].append([round(L or 0,1) if kind=='s' else (L or 0),round(w or 0,1 if kind=='s' else 2),int(y or 0),kind,wide,n])
def adds(st,name,ll,k,L,w,y,kind,n=0): smallraw[st].setdefault((name,round(ll[0],2),round(ll[1],2)),{'ll':ll,'k':{}})['k'].setdefault(k,[]).append([round(L or 0,1) if kind=='s' else (L or 0),round(w or 0,1 if kind=='s' else 2),int(y or 0),kind,0,n])
riv=collections.defaultdict(list)
for w in W.values():
    if w.get('lake'): continue
    base=w['river'][0] if w['st']=='CO' else re.split(':',w['name'])[0]
    if w['st']!='CO' and re.search(r': *(north|south|middle|east|west|little)( and \w+)? fork|yankee|little north',w['name'].lower()): continue
    riv[w['st'],base].append(w['id'])
riv['ID','Kootenai River']=['kootenai-id']; riv['WY','Hams Fork River']=['hams-fork-upper','hams-fork-lower']; riv['WY','Snake River'].append('snake-canyon')
riv['WY','North Platte River']=[i for i in W if i.startswith('np-') or i in('miracle-mile','grey-reef','fremont-canyon')]
RIVER={}                                                 # reach -> the river's name, for "anywhere on the ..."
def wide(st,name,k,L,w,y,kind):
    ids=riv.get((st,name)); assert ids,(st,name)
    one=len(ids)==1
    for i in ids:
        if one or k in [f[0] for f in F[st].get(i,{'f':[]})['f']]: add(i,k,L,w,y,kind,0 if one else 1); RIVER[i]=name
# 1. record books
for s,rows in BR.R.items():
    for r in rows:
        i,k,L,w,y=r[:5]; kind=r[5] if len(r)>5 else 'r'
        if i[0]=='=': wide(s,i[1:],k,L,w,y,kind)
        else: add(i,k,L,w,y,kind)
for s in ST: globals()['SP_'+s]=[x for x in load(s,'spots') if x['t']=='Water Body' and x.get('n')]
SP={s:globals()['SP_'+s] for s in ST}
for s,n,k,L,w,y in BR.SMALL:
    m=[x for x in SP[s] if x['n']==n or n in x['n'] and '(' in x['n']]
    if len(m)==1: adds(s,m[0]['n'],m[0]['ll'],k,L,w,y,'r')
    else: print('small record not placed:',s,n,len(m))
# 2. Wyoming Master Angler awards
GL=collections.defaultdict(list); PL=collections.defaultdict(list)
for w in W.values():
    if w['st']=='WY' and w.get('lake'): GL[nz(w['name'])].append(w['id'])
for x in SP['WY']: PL[nz(x['n'])].append(x)
FIX={'granite reservoir':'granite-res','libby lake':'lewis-libby','big horn lake':'bighorn-lake','big sandy reservoir':'big-sandy-res','lake cameawhait':'bass-lake','lake cameahwait':'bass-lake','falming gorge reservoir':'flaming-gorge','flaming george':'flaming-gorge','fontnelle reservoir':'fontenelle-res','lake desmet':'lake-desmet','lake elbow':'elbow-lake-wr','upper north north crow reservoir':'upper-north-crow','new fork lake, lower':'new-fork-lakes','new fork lake, upper':'new-fork-lakes','new fork lake':'new-fork-lakes','lower green river lake':'green-river-lakes','sulphur creek reservoir':'sulphur-creek-res','fremont canyon':'fremont-canyon','diamond reservoir':'',
 'mirror lake':'','willow lake':'','soda lake':'','snake lake':'','fish lake':'','rock lake':'','south lake':'','crystal creek':'','clear creek':'wy-clear-creek','grey reef':'grey-reef','gray reef':'grey-reef','grey reef north platt':'grey-reef','north platte grey reef':'grey-reef','miracle mile':'miracle-mile','north platte river - mm':'miracle-mile','north platte river / mir':'miracle-mile','miracle mile /north platt':'miracle-mile','miracle mile below kortes':'miracle-mile','northplatte, miracle mile':'miracle-mile','north platte below greys':'grey-reef',
 'greys river':'greys-river','salt river':'salt-river','hoback river':'hoback','gros ventre river':'=Gros Ventre River','lamar river':'lamar','slough creek':'slough-creek','flat creek':'flat-creek-refuge','pacific creek':'pacific-creek','buffalo fork river':'buffalo-fork','greybull river':'greybull-upper','greybull r, above wood river confluence':'greybull-upper','wood river':'wood-river','north tongue river':'north-tongue','tensleep creek':'tensleep-creek','nowood river':'nowood','savery creek':'savery-creek','labarge creek':'labarge-creek','smiths fork':'smiths-fork','smiths fork river':'smiths-fork','torrey creek':'torrey-creek','wiggins fork':'wiggins-fork',
 'east fork wind river':'east-fork-wind','wind river, east fk':'east-fork-wind','east fork river':'east-fork-new-fork','little popo agie river':'popo-agie-little','middle fork popo agie river':'popo-agie-middle','north fork shoshone river':'north-fork-shoshone','south fork shoshone river':'south-fork-shoshone','south fork of shoshone river':'south-fork-shoshone','powder river':'powder-river','boulder creek':'wy-boulder-creek','pine creek':'pine-creek','bear river':'bear-river-evanston','shoshone river, buffalo bill to corbett dam':'shoshone-cody','horse creek':'','deer creek':'','rock creek':'',
 'hams fork':'=Hams Fork River','hams fork river':'=Hams Fork River','new fork river':'=New Fork River','snake river':'=Snake River','green river':'=Green River','wind river':'=Wind River','wind river sec 1':'=Wind River','bighorn river':'=Bighorn River','big horn river':'=Bighorn River','shoshone river':'=Shoshone River','laramie river':'=Laramie River','tongue river':'=Tongue River','encampment river':'=Encampment River','clarks fork river':'=Clarks Fork','yellowstone river':'=Yellowstone River','north platte river':'=North Platte River','north platte':'=North Platte River','upper north platte river':'np-northgate',
 'lake pearson':'>Pearson Lake','pearson lake':'>Pearson Lake','firebox lake':'>Fire Box Lake','ranchester city pond':'','muddy guard res # 1':'muddy-guard'}
riv['WY','Clarks Fork']=['clarks-fork-upper','clarks-fork-lower']; riv['WY','Tongue River']=['tongue-canyon','tongue-lower']; riv['WY','Laramie River']=['laramie-upper','laramie-plains']; riv['WY','Yellowstone River']=['yellowstone-canyon-lake','yellowstone-black-canyon']; riv['WY','Encampment River']=['encampment-lower','encampment-canyon']
unm=collections.Counter()
for sp,L,w,dt in json.load(open(SRC+'wy_ma.json')):
    k=fkey(sp); L=float(L); y=dt[-4:]; n=re.sub(r'\s+',' ',w.lower().replace("'",'').replace('’','')).strip(); f=FIX.get(n)
    if not k or L>CAP.get(k,14 if k=='sunfish' else 0): stat['wy bad '+sp+str(L)]+=1; continue
    if f=='': unm[w]+=1; continue
    if f and f[0]=='=': wide('WY',f[1:],k,L,0,y,'m'); continue
    if f and f[0]!='>': assert f in W,f; add(f,k,L,0,y,'m'); continue
    ids=GL.get(nz(w),[]) if not re.search(r'\b(creek|river)$',n) else []
    if not f and len(ids)==1: add(ids[0],k,L,0,y,'m'); continue
    p=[x for x in (PL.get(nz(f[1:]),[]) if f else PL.get(nz(w),[])) if not ids]
    if len(p)==1: adds('WY',p[0]['n'],p[0]['ll'],k,L,0,y,'m')
    else: unm[w]+=1
print('Wyoming awards not placed:',sum(unm.values()),dict(unm.most_common(25)))
# 3. Colorado survey sheets
for i,k,L,w,y in BR.COSV: add(i,k,L,w,y,'s')
for i,k,L,w,y in BR.CHART: assert i in W,i; add(i,k,L,w,y,'c')
YR={'Blue Mesa Reservoir':('blue-mesa-res',2022),'Boyd Lake':('boyd-lake',2025),'Carter Lake':('carter-lake',2025),'Clear Creek Reservoir':('clear-creek-res',2019),'Eggleston Lake':('eggleston-lake',2017),'Estes Lake 2026 Fishery Survey Summary AC':('lake-estes',2025),'Henry Lake':('henry-lake',0),'Jackson Reservoir':('jackson-res',2024),'Jumbo Reservoir':('jumbo-res',2025),'Lon Hagler':('lon-hagler-res',2024),
 'McPhee Reservoir':('mcphee-res',2021),'Meredith Reservoir':('meredith-res',0),'North Sterling Reservoir':('north-sterling-res',2025),'Prewitt Reservoir':('prewitt-res',2025),'Pueblo Reservoir':('pueblo-res',2023),'Skaguay Reservoir':('skaguay-res',2019),'Stalker Lake':('stalker-lake',2025),'Taylor Park Reservoir':('taylor-park-res',2022),'Trinidad Reservoir':('trinidad-res',2023),'Turquoise Reservoir':('turquoise-lake',2017),'Twin Lakes Reservoirs':('twin-lakes',2019),'Union Reservoir':('union-res',2025),'Vallecito Reservoir':('vallecito-res',2021),
 'Barker Reservoir':(0,0),'Big Thompson River':('big-thompson',0),
 'Boedecker Reservoir':('>Boedecker',2025),'Douglas Reservoir':('>Douglas',2025),'Lake Loveland':('>Loveland',2025),'McIntosh Lake':('>McIntosh',2025),'McCall Lake':('>McCall',2025),'Milavec Reservoir':('>Milavec',2025),'Jumbo Annex Reservoir':('>Jumbo Annex',2025),'Mt Elbert Forebay Reservoir':('>Elbert Forebay',2019),'Runyon Lake':('>Runyon',2023)}
cur=None; N=r'(\d+(?:\.\d+)?)'
for ln in open(SRC+'cosv.txt'):
    if ln.startswith('### '): cur=YR.get(ln[4:].split(' | ')[0].strip()); continue
    if not cur or not cur[0] or '::' not in ln or ln.startswith('    ~'): continue
    n,v=ln.strip().split('::',1); v=v.lstrip('*: '); got=None
    if re.match(r'(X CUTTHROAT|/SAUG)',v): v=re.sub(r'^\D+','',v); n={'RAINBOW':'cutbow'}.get(n,n)
    if n.strip()=='STRIPED BASS': n='wiper'
    if n.strip()=='BULLHEAD': n='bullhead'
    v=re.sub(r'^\([A-Z]{3}\)|^\)','',v).strip(); q=re.match(r'^'+r'\s+'.join([N]*7)+r'(?!\d)',v)
    def tri(a,lo,hi): return lo<=a+.05 and a<=hi+.05
    m=re.match(r'^(\d+) \1 (.*)',v)
    if m and 'Hagler' in str(YR) and cur[0]=='lon-hagler-res': v=m[1]+' '+m[2]; q=re.match(r'^'+r'\s+'.join([N]*7),v) or re.match(r'^'+r'\s+'.join([N]*4)+'()()()',v)
    if q:
        z=[float(x or 0) for x in q.groups()]
        if tri(z[1],z[2],z[3]): got=(z[3],z[6] if z[5]<=z[6] else 0,int(z[0]))
    if not got:
        m=re.match(r'^'+N+r'" '+N+r'" '+N+'"',v)
        if m and tri(*map(float,m.groups())): got=(float(m[3]),0,0)
    if not got:
        m=re.match(r'^(\d+) .*?'+N+r'"? \(?'+N+r' ?[-–] ?'+N+r'\)?(?: '+N+r' \('+N+'-'+N+r'\))?',v)
        if m and tri(float(m[2]),float(m[3]),float(m[4])): got=(float(m[4]),float(m[7] or 0),int(m[1]))
    if not got: continue
    k=fkey(n); L,w,c=got
    if not k or okfish(k,L,w) not in('ok','noweight'): print('  CO skip',cur[0],n,got); continue
    if okfish(k,L,w)=='noweight': w=0
    if cur[0][0]=='>':
        m=[x for x in SP['CO'] if cur[0][1:].lower() in x['n'].lower()]
        if m: adds('CO',m[0]['n'],m[0]['ll'],k,L,w,cur[1],'s',c)
        else: stat['co small none '+cur[0]]+=1
    else: add(cur[0],k,L,w,cur[1],'s',0,c)
for k,L in(('brown',25),('laker',35),('rainbow',13),('perch',12)): add('ruedi-res',k,L,0,2021,'s')
# 4. Montana and Idaho survey databases
def reach(st,name,ll,cache={}):
    if st not in cache:
        cache[st]=[(w['id'],{rnz(x) for x in (json.loads(w['key'])[0] if isinstance(w.get('key'),str) else (w.get('key') or [[]])[0])}|{rnz(re.split(':',w['name'])[0])},w['geo']) for w in W.values() if w['st']==st and not w.get('lake')]
    r=rnz(name); b=None
    for i,ns,g in cache[st]:
        if r in ns:
            d=min(km(ll,p) for p in g)
            if d<1.6 and (not b or d<b[0]): b=(d,i)
    return b and b[1]
def pick(k,top):                                          # best believable fish out of the largest six
    top=[t for t in top if t[0]>0]
    for j,(L,y,w) in enumerate(top):
        o=okfish(k,L,w)
        if o in('ok','noweight') and not(j+1<len(top) and L>(1.2 if L>15 else 1.45)*top[j+1][0] and not w): return L,(w if o=='ok' else 0),y
    return None
LAKE={(w['st'],w.get('sn')):w['id'] for w in W.values() if w.get('lake') and w.get('sn')}
def spotat(st,wc,name,ll):
    m=[x for x in SP[st] if wc and str(x.get('wc'))==str(wc)] or ([x for x in SP[st] if nz(x['n'])==nz(name) and km(ll,x['ll'])<3.5] if ll and ll[0] else [])
    return m[0] if m else None
def place(st,lakeish,llid,name,ll,k,L,w,y,n,tot=None):
    i=LAKE.get((st,str(llid)))
    if i: add(i,k,L,w,y,'s',0,n); return 'guide lake'
    if lakeish:
        s=spotat(st,llid,name,ll)
        if s: adds(st,s['n'],s['ll'],k,L,w,y,'s',n); return 'small lake'
        g=[w2 for w2 in W.values() if w2['st']==st and w2.get('lake') and nz(w2['name'])==nz(name) and km(ll,w2['ll'])<4] if ll and ll[0] else []
        if g: add(g[0]['id'],k,L,w,y,'s',0,n); return 'guide lake'
        return 'lake not placed'
    if not ll or not ll[0]: return 'no place'
    i=reach(st,name,ll)
    if i: add(i,k,L,w,y,'s',0,n); return 'guide river'
    adds(st,name,ll,k,L,w,y,'s',n); return 'stream'
if os.path.exists(SRC+'mt_max.json.gz'):
    sec={(a,b):(c,d) for f in('mt_sec.json','mt_loc.json') if os.path.exists(SRC+f) for a,b,c,d in json.load(open(SRC+f))}
    MTN=collections.defaultdict(list); MTR={}; LL=collections.defaultdict(collections.Counter); ckey=lambda n:(rnz(n),'creek' in n.lower() or ' cr' in n.lower())
    for w in W.values():
        if w['st']=='MT' and not w.get('lake'):
            for x in json.loads(w['key'])[0]: MTN[ckey(x)].append(w['id'])
    for r in json.load(gzip.open(SRC+'mt_max.json.gz')): LL[ckey(r[1] or '')][str(r[0])]+=r[4] if re.fullmatch(r'\d{13}',str(r[0])) else 0
    GR={rnz(x) for w in W.values() if w['st']=='MT' and not w.get('lake') for x in json.loads(w['key'])[0]}
    for r in json.load(gzip.open(SRC+'mt_max.json.gz')):
        llid,wb,sc,sp,n,top=r[:6]; k=fkey(sp or ''); real=wb
        if wb in('DePuy Spring Creek','Armstrong Spring Creek','Nelson Spring Cr') and k:
            t=pick(k,[(a/25.4,int(y) if str(y).isdigit() else 0,0) for a,y in top])
            if t: add('armstrong-depuy',k,t[0],0,t[2],'s',0,n)
            continue
        if not k: continue
        t=pick(k,[(a/25.4,int(y) if str(y).isdigit() else 0,0) for a,y in top])
        if not t: stat['MT rejected']+=1; continue
        ll=sec.get((wb,sc)); lakeish=bool(re.search(r'lake|reservoir|pond|afterbay|dredge',wb.lower())) and not re.search(r'(creek|river)$',wb.lower())
        if not ll and re.fullmatch(r'\d{13}',str(llid)) and (lakeish or rnz(wb) not in GR): ll=(int(llid[7:])/1e4 if int(llid[7:])>99999 else 0,-int(llid[:7])/1e4)   # the state's water number is its longitude and latitude
        if not ll and not lakeish:                        # no spot given for this survey: say it's from the river, not the reach
            q=ckey(wb); ids=MTR.get((q,str(llid)))
            if ids is None:
                m=(int(llid[7:])/1e4,-int(llid[:7])/1e4) if re.fullmatch(r'\d{13}',str(llid)) else None; g=MTN.get(q,[]); ids=[]
                if g and len(LL[q])==1: ids=g
                elif g and m:
                    near=[(min(km(m,p) for p in W[i]['geo'][::2]),i) for i in g]; d,i0=min(near)
                    rival=max(LL[q],key=lambda l:LL[q][l] if min(km((int(l[7:])/1e4,-int(l[:7])/1e4),p) for p in W[i0]['geo'][::2])<30 else -1)
                    if d<30 and rival==str(llid): ids=[i for i in g if W[i]['name'].split(':')[0]==W[i0]['name'].split(':')[0]]
                MTR[q,str(llid)]=ids
            for i in ids:
                if k in [f[0] for f in F['MT'].get(i,{'f':[]})['f']]: add(i,k,t[0],0,t[2],'s',1,n); RIVER[i]='Judith River' if i=='judith-river' else wb
            stat['MT river-wide' if ids else 'MT other stream of that name']+=1; continue
        stat['MT '+place('MT',lakeish,llid,wb,ll,k,t[0],0,t[2],n)]+=1
if os.path.exists(SRC+'id_max.json.gz'):
    for kind,llid,wb,sp,_,n,la,lo,top in json.load(gzip.open(SRC+'id_max.json.gz')):
        k=fkey(sp or ''); 
        if not k or not wb: continue
        t=pick(k,[(L/25.4,y,w/453.592) for L,y,w,_ in top])
        if not t: stat['ID rejected']+=1; continue
        if k=='steelhead' and t[0]<18: continue
        if k=='rainbow' and kind=='stream' and la>44 and lo<-113 and t[0]>20:   # sea-run fish logged as rainbows
            t=pick(k,[(L/25.4,y,w/453.592) for L,y,w,_ in top if L/25.4<=20])
            if not t: continue
        stat['ID '+place('ID',kind=='lake',llid,wb,(la,lo),k,t[0],t[1],t[2],n)]+=1
for i,k,mm,g,y,n in BR.UT_SV:
    if i[0]!='>': assert i in W,i; add(i,k,mm/25.4,g/453.592,y,'s',0,n); continue
    m=[x for x in SP['UT'] if i[1:].lower() in x['n'].lower()]
    if len(m)==1: adds('UT',m[0]['n'],m[0]['ll'],k,mm/25.4,g/453.592,y,'s',n)
    else: stat['UT small none '+i+str(len(m))]+=1
print(stat)
# choose: the longest, and the heaviest when that's a different fish
def choose(rows,typ):
    out=[]
    for wd in(0,1):
        v=[r for r in rows if r[4]==wd]
        if not v: continue
        if wd and out and max(r[0] for r in v)<=out[0][0]: continue
        n=sum(r[5] for r in v if r[3]=='s'); s=[r for r in v if r[3] in 'sc']; o=[r for r in v if r[3] not in 'sc']
        if s and typ and max(r[0] for r in s)<typ and not o: continue       # a survey that only turned up small ones says nothing
        v=[r for r in v if not(r[3]=='s' and typ and r[0]<typ)]
        if not v: continue
        a=max(v,key=lambda r:(r[0],r[1],r[2])); h=max(v,key=lambda r:(r[1],r[0]))
        pickd=[a] if a[0] else [h] if h[1] else []
        if a[0] and h is not a and h[1]>(a[1] or 0)*(1.3 if h[3] in 'sc' else 1.03) and not(h[3] in 'sc' and a[3] in 'sc' and not a[1]) and not(a[0] and not a[1] and h[0] and a[0]>h[0]*1.12): pickd.append(h)
        for r in pickd:
            r=list(r); r[5]=n if r[3]=='s' else 0; out.append(r)
    for r in out:
        while r and not r[-1] and len(r)>4: r.pop()
        for j in(0,1): r[j]=int(r[j]) if r[j]==int(r[j]) else r[j]
    return out
out={}
for i,sp in raw.items():
    w=W[i]; kd=F[w['st']].get(i,{}).get('k'); o={}
    for k,rows in sp.items():
        z=((SZX[w['st']].get(k) or {}).get('sz') or (SZ.get(k) or {}).get('sz') or {}).get(kd); inl=k in [f[0] for f in F[w['st']].get(i,{'f':[]})['f']]
        if not inl and all(r[3]=='s' and r[5]<3 for r in rows): continue
        c=choose(rows,z and z[0])
        if c: o[k]=c
    if o: out[i]=dict(sorted(o.items(),key=lambda x:-max(r[0] for r in x[1])))
srcs={'CO':[["CPW state records and Master Angler lists","https://cpw.state.co.us/fishing/awards-and-records"],["CPW fishery survey summaries","https://cpw.widencollective.com/portals/2xfhhjnf/FisherySurveySummaries"]],
 'WY':[["Wyoming state records","https://wgfd.wyo.gov/fishing-boating/wyomings-record-fish"],["Master Angler awards since 2019","https://wgfd.wyo.gov/fishing-boating/fishing-challenges/master-angler"]],
 'UT':[["Utah state records","https://wildlife.utah.gov/fishing/records"],["Utah net survey reports, such as this one","https://wildlife.utah.gov/pdf/fish/technical-reports/otter_creek_2019_trend_net_survey.pdf"]],
 'ID':[["Idaho state records","https://idfg.idaho.gov/fish/record"],["Idaho Fish and Game lake and stream surveys","https://idfg.idaho.gov/ifwis/fishingplanner/"]],
 'MT':[["Montana state records","https://fwp.mt.gov/fish/anglingData/records"],["Montana FWP fish surveys (FishMT)","https://myfwp.mt.gov/fishMT/explore"]]}
json.dump({'src':srcs,'river':{i:n for i,n in RIVER.items() if any(r[4:] and r[4] for v in out.get(i,{}).values() for r in v)},'w':out},open(D+'big.json','w'),separators=(',',':'),ensure_ascii=False)
os.makedirs(D+'big',exist_ok=True)
for s in ST:
    m=collections.defaultdict(list)
    for (n,_,_),v in smallraw[s].items():
        ks=[]
        for k,rows in v['k'].items():
            if not any(r[3]!='s' for r in rows) and max(r[0] for r in rows)<4: continue
            c=choose(rows,0)
            if c: ks.append([k,c[0]])
        if ks: m[n].append([round(v['ll'][0],3),round(v['ll'][1],3),sorted(ks,key=lambda x:-x[1][0])])
    # join a stream's survey spots that sit within about a mile of each other
    if s in('MT','ID'):
        for n,v in m.items():
            z=[]
            for a in v:
                b=next((b for b in z if km(a,b)<1.6),None)
                if not b: z.append(a); continue
                d={k:x for k,x in b[2]}
                for k,x in a[2]:
                    if k not in d or x[0]>d[k][0]: 
                        d[k]=x
                b[2]=sorted(([k,x] for k,x in d.items()),key=lambda x:-x[1][0])
            m[n]=z
    json.dump(m,open(D+f'big/{s.lower()}.json','w'),separators=(',',':'),ensure_ascii=False); print(s,'small waters',len(m),os.path.getsize(D+f'big/{s.lower()}.json')//1024,'KB')
for s in ST:
    ids=[i for i in W if W[i]['st']==s]; lst=[(i,f[0]) for i in ids for f in F[s].get(i,{'f':[]})['f']]
    print(s,'waters',len(ids),'with any',sum(1 for i in ids if i in out),'species cards',len(lst),'with a biggest',sum(1 for i,k in lst if k in out.get(i,{})))
print('big.json',os.path.getsize(D+'big.json')//1024,'KB')
