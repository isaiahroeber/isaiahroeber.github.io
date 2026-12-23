"""Utah DWR fisheries technical reports: download each and keep the text, to read size ranges from."""
import os,re,json,subprocess,urllib.request,urllib.parse,html,time,zipfile,io,concurrent.futures as cf
O=os.environ['OUT']+'/utrep'; os.makedirs(O,exist_ok=True)
H={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}
def get(u,t=120):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=t).read()
        except Exception as e: err=e; time.sleep(3)
    print('fail',u,err); return b''
L={}
for p in('https://wildlife.utah.gov/fisheries-technical-reports.html','https://wildlife.utah.gov/wildlife-news/1330-utah-dwr-learns-what-killed-bald-eagles.html','https://wildlife.utah.gov/fishing-in-utah/fisheries-technical-reports.html'):
    b=get(p).decode('utf8','ignore'); n=len(L)
    for u,t in re.findall(r'<a[^>]+href="([^"]+\.(?:pdf|docx)[^"]*)"[^>]*>([\s\S]*?)</a>',b):
        if '/fish/' in u: L[urllib.parse.urljoin(p,html.unescape(u))]=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t))).strip()
    print(p,len(b),len(L)-n)
subprocess.run('pip install -q pymupdf python-docx',shell=True)
import pymupdf
def one(u):
    b=get(urllib.parse.quote(urllib.parse.unquote(u),safe=':/?&='))
    if not b: return u,''
    try:
        if '.docx' in u.lower():
            import docx
            d=docx.Document(io.BytesIO(b)); return u,'\n'.join([p.text for p in d.paragraphs]+[' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows])
        return u,'\n\f'.join(p.get_text() for p in pymupdf.open(stream=b,filetype='pdf'))
    except Exception as e: print('parse',u,e); return u,''
T={}
with cf.ThreadPoolExecutor(5) as ex:
    for u,t in ex.map(one,L): T[u]=[L[u],t]; print(len(t),u.split('/')[-1],flush=True)
json.dump(T,open(O+'/text.json','w')); print('reports',len(T))
