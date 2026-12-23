"""Utah DWR fisheries technical reports: download each and keep the text, to read size ranges from."""
import os,re,json,subprocess,urllib.request,urllib.parse,html,time,zipfile,io,concurrent.futures as cf
O=os.environ['OUT']+'/utrep'; os.makedirs(O,exist_ok=True)
H={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36'}
def get(u,t=120):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=t).read()
        except Exception as e: err=e; time.sleep(3)
    print('fail',u,err); return b''
T0="""Yankee Meadow Trend Net Survey 2021|Willard Bay Fishery Report 2023*|Wide Hollow Trend Net Survey 2021|Upper Enterprise Trend Net Survey 2021|Upper Enterprise Trend Net Survey 2019|Scofield Reservoir Gilnet Survey Spring 2024|Rockport Reservoir 2022 Monitoring Report|Rex Res Trend Net Survey 2019|Redmond Trend Net Survey 2020|Piute Reservoir Trend Net Survey 2020|Piute Reservoir Trend Net Survey 2019|Pineview Reservoir Fishery Report 2023*|Pineview Reservoir 2022 Montoring Report|Panguitch Lake 2022 Trend Net Survey|Otter Creek 2022 Trend Net Survey|Otter Creek 2021 Trend Net Survey|Otter Creek 2020 Trend Net Survey|Otter Creek 2019 Trend Net Survey|Newcastle Trend Net Survey 2020|Navajo Trend Net Survey 2020|Morrell Pond 2022 Trend Netting|Moon Lake Creel Survey Final|Mill Meadow Reservoir 2022 Trend Net Survey|Mill Meadow Reservoir 2020 Trend Net Survey|Meeks Lake 2022 Trend Netting|Mantua Reservoir Fishery Report 2023*|Manning Spawn Netting Report 2021|Manning Spawn Netting Report 2020|Manning Spawn Netting Report 2019|Lost Creek Reservoir Fishery Report 2023*|Lost Creek Reservoir 2022 Monitoring Report|Koosharem Trend Net Survey 2021|Koosharem Trend Net Survey 2020|Kolob Reservoir Fish Population Monitoring 2010-24|Hyrum Reservoir Fishery Report 2023*|Forsyth Reservoir 2022 Trend Net Survey|Forsyth 2020 Trend Net Survey|Floating Island Lake 2022 Trend Net Survey|East Canyon Reservoir Fishery Report 2023*|Dmad Trend Net Survey 2020|Causey Reservoir Fishery Report 2023*|Box Creek Reservoirs Trend Net Survey 2021|Blacksmith Fork Monitoring Report 2021|Bear Lake Fishery Report 2023*|Barney Lake Trend Net Survey 2020|2023 Red Fleet Monitoring Report*|2021 Lake Powell Fisheries|2018 Green River Creel Report, Final"""
L={t.strip('*'):t for t in T0.split('|')}
def quick(u):
    try: return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u,safe=':/'),headers=H),timeout=90).read()
    except Exception: return b''
def find(t):
    x='.docx' if t.endswith('*') else '.pdf'; a=t.strip('*').lower(); b=re.sub(r'[ ,]+','_',a)
    for n in(b,re.sub(r'_(20\d\d)$',r' \1',b),a,b.replace('_','-'),b.replace('_reservoir',''),b.replace(',','')):
        for d in('fish','fishing'):
            u=f'https://wildlife.utah.gov/pdf/{d}/technical-reports/{n}{x}'; r=quick(u)
            if r[:4] in(b'%PDF',b'PK\x03\x04'): return u,r
    return '',b''
subprocess.run('pip install -q pymupdf python-docx',shell=True)
import pymupdf
def one(u):
    u,b=find(L[u])
    if not b: return u,''
    try:
        if '.docx' in u.lower():
            import docx
            d=docx.Document(io.BytesIO(b)); return u,'\n'.join([p.text for p in d.paragraphs]+[' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows])
        return u,'\n\f'.join(p.get_text() for p in pymupdf.open(stream=b,filetype='pdf'))
    except Exception as e: print('parse',u,e); return u,''
T={}
with cf.ThreadPoolExecutor(5) as ex:
    for k,(u,t) in zip(L,ex.map(one,L)): T[k]=[u,t]; print(len(t),k,'|',u.split('/')[-1],flush=True)
json.dump(T,open(O+'/text.json','w')); print('reports',len(T))
