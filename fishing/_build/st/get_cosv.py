"""Colorado fishery survey summaries: page text of every lake and stream sheet."""
import urllib.request,urllib.parse,os,re,time,html,json,subprocess,sys
subprocess.run([sys.executable,'-m','pip','install','-q','pymupdf']); import fitz
O=os.environ['OUT']+'/cosv'; os.makedirs(O,exist_ok=True); UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e: err=e; time.sleep(3)
    print('X',u,repr(err)[:90]); return b''
L={}
for u in('https://cpw.state.co.us/fishing/fishery-surveys','https://cpw.state.co.us/thingstodo/Pages/FisherySurveySummaries.aspx','https://cpw.state.co.us/fishing/fishery-survey-summaries','https://cpw.state.co.us/activities/fishing/fishery-surveys'):
    b=get(u).decode('utf8','ignore'); h=[(x,html.unescape(re.sub('<[^>]+>','',t)).strip()) for x,t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>([\s\S]*?)</a>',b)]
    print(u,len(b),'links',len(h),[x for x in h if 'urvey' in x[0]][:12],flush=True)
    for x,t in h:
        if re.search(r'\.pdf|/document/|media/',x,re.I): L[urllib.parse.urljoin(u,x)]=t
print('pdf links',len(L),list(L.items())[:6],flush=True); R={}
for u,t in list(L.items())[:500]:
    b=get(u.replace(' ','%20'))
    if b[:4]!=b'%PDF': continue
    try: R[u]=[t,'\n'.join(p.get_text() for p in fitz.open(stream=b,filetype='pdf'))]
    except Exception as e: print('bad',u,repr(e)[:60])
    time.sleep(.3)
json.dump(R,open(O+'/text.json','w')); print('sheets',len(R),'with length words',sum('ength' in v[1] or 'inch' in v[1] for v in R.values()))
for v in list(R.values())[:3]: print('=====',v[0],v[1][:2600])
