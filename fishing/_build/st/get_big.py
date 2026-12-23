"""Raw pages of public record books and award lists."""
import urllib.request,os,re,time,html,gzip
O=os.environ['OUT']+'/big'; os.makedirs(O,exist_ok=True)
UA={'User-Agent':'Mozilla/5.0 (Kype fishing map; https://isaiahroeber.github.io/fishing/)'}
def get(u,tries=3):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
        except Exception as e: err=e; time.sleep(3*(i+1))
    print('X',u,repr(err)[:120],flush=True); return b''
P={'co_heritage':'https://cpw.state.co.us/activities/fishing/fishing-awards-and-records/master-angler-awards-program/heritage-master-angler','co_master':'https://cpw.state.co.us/activities/fishing/fishing-awards-and-records/master-angler-awards-program','co_length':'https://cpw.state.co.us/fishing/awards-and-records/length','co_weight':'https://cpw.state.co.us/fishing/awards-and-records/weight','co_all':'https://cpw.state.co.us/activities/fishing/fishing-awards-and-records',
'ut_cr':'https://wildlife.utah.gov/fishing/records/catch-and-release','ut_ck':'https://wildlife.utah.gov/fishing/records/catch-and-keep','ut_rec':'https://wildlife.utah.gov/fishing/records','ut_old':'https://wildlife.utah.gov/record-fish.html',
'id_cw':'https://idfg.idaho.gov/fish/record/certified-weight','id_cr':'https://idfg.idaho.gov/fish/record/catch-release','id_recs':'https://idfg.idaho.gov/fish/records','id_rec':'https://idfg.idaho.gov/fish/record',
'mt_pdf':'https://fwp.mt.gov/binaries/content/assets/fwp/fish/misc/for-web-mt-fish-records.pdf','mt_rec':'https://fwp.mt.gov/fish/anglingData/records','wy_rec':'https://wgfd.wyo.gov/fishing-boating/fishing-challenges/state-record-fish','wy_ma':'https://wgfd.wyo.gov/fishing-boating/fishing-challenges/master-angler'}
for k,u in P.items():
    b=get(u); open(f'{O}/{k}.{"pdf" if b[:4]==b"%PDF" else "html"}','wb').write(b); t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<(script|style)[\s\S]*?</\1>|<[^>]+>',' ',b.decode('utf8','ignore')))) if b[:4]!=b'%PDF' else 'PDF'
    print(k,len(b),len(re.findall('<tr',b.decode('utf8','ignore'))),'rows;',t[-900:-500] if len(t)>900 else t,flush=True)
    for h in sorted(set(re.findall(r'href="([^"]*(?:record|master|award)[^"]*)"',b.decode('utf8','ignore'),re.I)))[:25]: print('    ',h)
# Wyoming award list, all pages
rows=[]; n=0; empty=0
while n<700:
    b=get(P['wy_ma']+f'?page=0%2C{n}').decode('utf8','ignore'); tb=[re.findall(r'<t[dh][^>]*>([\s\S]*?)</t[dh]>',r) for r in re.findall(r'<tr[\s\S]*?</tr>',b)]
    r=[[html.unescape(re.sub(r'<[^>]+>','',c)).strip() for c in x] for x in tb if len(x)==6]; r=[x[2:] for x in r if x[3][:1].isdigit()]
    if n<2: print('wy page',n,r[:3],len(r),re.findall(r'page=[^"&]*',b)[-3:],flush=True)
    if not r: break
    if rows and r==rows[-len(r):]: break
    rows+=r; n+=1; time.sleep(.6)
import json; json.dump(rows,open(O+'/wy_ma.json','w')); print('wyoming award fish',len(rows),'pages',n)
