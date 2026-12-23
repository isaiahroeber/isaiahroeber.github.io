import re,glob,urllib.request
u=set()
for f in glob.glob('*_rules.py')+['states_src.js','add_reports.py']: u|=set(re.findall(r"https?://[^\\s'\"<>)]+",open(f).read()))
for x in sorted(u):
    if x.endswith('/') and 'worldcast' in x and x.count('/')==3: continue
    try:
        with urllib.request.urlopen(urllib.request.Request(x,headers={'User-Agent':'Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/126 Mobile Safari/537.36'}),timeout=40) as r: print('link',r.status,x)
    except Exception as e: print('LINK BAD',getattr(e,'code',repr(e)[:60]),x)
