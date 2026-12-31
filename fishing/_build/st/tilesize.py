"""How big are the map tiles an offline trip needs, and do the servers let a web page save them?"""
import math,urllib.request,concurrent.futures as cf
def t(la,lo,z): n=2**z; return int((lo+180)/360*n),int((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n)
S={'topo':'https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{z}/{y}/{x}?trip=1','sat':'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/tile/{z}/{y}/{x}?trip=1','elev':'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png?trip=1','land':'https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_without_PriUnk/MapServer/tile/{z}/{y}/{x}?trip=1'}
P=[('Maroon Bells',39.09,-106.98),('Elevenmile',38.93,-105.45),('Wind Rivers',42.95,-109.7),('Uintas',40.77,-110.75)]
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'Origin':'https://isaiahroeber.github.io','User-Agent':'Mozilla/5.0'}),timeout=40); b=r.read(); return len(b),r.headers.get('Access-Control-Allow-Origin'),r.headers.get('Content-Type')
    except Exception as e: return 0,str(e)[:60],''
for k,u in S.items():
    for z in ((10,13,14,15,16) if k in('topo','sat') else (10,12,13,14)):
        J=[]
        for _,la,lo in P:
            x,y=t(la,lo,z); J+=[u.format(z=z,x=x+i,y=y+j) for i in(-1,0,1) for j in(-1,0,1)]
        with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(g,J))
        ok=[r[0] for r in R if r[0]]; print(k,z,'avg KB',round(sum(ok)/max(1,len(ok))/1024,1),'ok',len(ok),'of',len(R),set(r[1:] for r in R))
b=g('https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/LandAccess2025/MapServer/export?bbox=-107.07,39.02,-106.89,39.16&bboxSR=4326&imageSR=3857&size=1600,1600&format=png32&transparent=true&dpi=96&layers=show:0,5&f=image'); print('land image',b)
