"""Colorado fishery survey summaries -> text"""
import os,subprocess,sys,json,zipfile,io
subprocess.run([sys.executable,'-m','pip','install','-q','pymupdf']); import fitz
O=os.environ['OUT']+'/cosv'; os.makedirs(O,exist_ok=True); H=os.path.dirname(os.path.abspath(__file__)); W=os.environ['RUNNER_TEMP']+'/pw'; os.makedirs(W,exist_ok=True)
subprocess.run('npm i --silent playwright-core@1.48.0',shell=True,cwd=W); subprocess.run(['node',H+'/get_cosv.js'],env={**os.environ,'NODE_PATH':W+'/node_modules'})
R={}
if os.path.exists(O+'/all.zip'):
    z=zipfile.ZipFile(O+'/all.zip')
    for n in z.namelist():
        if n.lower().endswith('.pdf'):
            d=fitz.open(stream=z.read(n),filetype='pdf')
            if os.environ.get('PICS','1'):
                import re
                for i,p in enumerate(d):
                    if re.search(r'(?i)(length|size)[ -]*(frequency|distribution|structure)|histogram|inches\)|length \(',p.get_text()): os.makedirs(O+'/pic',exist_ok=True); p.get_pixmap(dpi=95).save(O+'/pic/'+re.sub(r'[^A-Za-z0-9]+','_',n.split('/')[-1][:-4])+f'_{i+1}.jpg',jpg_quality=70)
            try: R[n]='\n'.join(p.get_text() for p in fitz.open(stream=z.read(n),filetype='pdf'))
            except Exception as e: print('bad',n,repr(e)[:60])
    os.remove(O+'/all.zip')
json.dump(R,open(O+'/text.json','w')); print('sheets',len(R),'with text',sum(len(v)>300 for v in R.values()))
for k,v in list(R.items())[:2]: print('=====',k,v[:3000])
