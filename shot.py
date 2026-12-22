import sys; sys.path.insert(0,'fishing/_build')
import json, numpy as np, math
from scipy.ndimage import median_filter
import build3d as b
W=[w for w in json.load(open('fishing/data/waters.json')) if w['id']=='elevenmile-canyon'][0]
P=b.resample(W['geo'])
for z in (14,13,12,11):
    b.Z=z; b.N=2**z; b.tiles.clear(); G,ox,oy=b.dem(P,3 if z>12 else 1)
    m=median_filter(G,31 if z==14 else 15 if z==13 else 9); D=G-m; print('z',z,G.shape,G.min(),G.max(),'n>70',int((abs(D)>70).sum()))
    ys,xs=np.where(abs(D)>70)
    seen=[]
    for y,x in sorted(zip(ys,xs),key=lambda t:-abs(D[t])):
        if any(abs(y-a)<25 and abs(x-c)<25 for a,c in seen): continue
        seen.append((y,x)); X=(x+ox+.5)/256/b.N; Y=(y+oy+.5)/256/b.N
        print(' ',round(math.degrees(math.atan(math.sinh(math.pi*(1-2*Y)))),5),round(X*360-180,5),'val',float(G[y,x]),'med',float(m[y,x]),'tilepx',(x+ox)//256,(y+oy)//256,(x+ox)%256,(y+oy)%256)
        if len(seen)==1: print(np.round(G[y-6:y+7,x-6:x+7]).astype(int))
        if len(seen)>7: break
