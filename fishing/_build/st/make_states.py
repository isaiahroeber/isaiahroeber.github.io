"""Write ../../states.js: states_src.js with simplified outlines. Usage: make_states.py states.json.gz UT [ID MT]"""
import json,gzip,sys,re
from shapely.geometry import Polygon
from shapely.ops import unary_union
F=json.load(gzip.open(sys.argv[1]))['features']; s=open('states_src.js').read(); LIVE=['WY']+sys.argv[2:]
for k in('UT','ID','MT'):
    if k not in LIVE: s=re.sub(r'\n'+k+r': \{\n.*?\n\},(?=\n)','',s,flags=re.S)
for f in F:
    k=f['attributes']['STUSAB']
    if f"'@{k}'" not in s: continue
    g=max((Polygon(r) for r in f['geometry']['rings']),key=lambda p:p.area).simplify(.0015)
    s=s.replace(f"'@{k}'",json.dumps([[[round(y,4),round(x,4)] for x,y in g.exterior.coords]],separators=(',',':'))); print(k,len(g.exterior.coords))
assert '@' not in re.sub(r'https?://\S+','',s) or "'@" not in s
open('../../states.js','w').write(s)
