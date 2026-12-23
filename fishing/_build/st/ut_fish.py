# Utah native status and state records (Utah DWR records page, read 2026-12-22). Weights in pounds.
NAME={'Brown trout':('brown',''),'Rainbow trout':('rainbow',''),'Cutthroat trout':('cutthroat',''),'Bonneville cutthroat':('cutthroat','Bonneville cutthroat'),'Colorado River cutthroat':('cutthroat','Colorado River cutthroat'),'Cutbow':('cutbow',''),'Brook trout':('brook',''),'Tiger trout':('tiger',''),'Splake':('splake',''),'Lake trout':('laker',''),'Kokanee salmon':('kokanee',''),'Arctic grayling':('grayling',''),'Golden trout':('golden',''),'Mountain whitefish':('whitefish',''),'Walleye':('walleye',''),'Yellow perch':('perch',''),'Smallmouth bass':('smallmouth',''),'Largemouth bass':('largemouth',''),'Black crappie':('crappie',''),'White crappie':('crappie',''),'Bluegill':('bluegill',''),'Green sunfish':('greensunfish',''),'Channel catfish':('channelcat',''),'Black bullhead':('bullhead',''),'Northern pike':('pike',''),'Tiger muskie':('tigermuskie',''),'Wiper':('wiper',''),'White bass':('whitebass',''),'Striped bass':('striper',''),'Burbot (ling)':('burbot',''),'Common carp':('carp','')}
def f(nat,lb=None,inch=None,note=None):
    d=dict(nat=nat,rec={}); 
    if lb: d['rec']['lb']=list(lb)
    if inch: d['rec']['inch']=list(inch)
    if note: d['note']=note
    return d
ASOF='2026-12-22'
SPC={
 'brown':f('Not native (from Europe); wild in most Utah rivers',(33.63,1977,'Flaming Gorge Reservoir'),(34,2015,'Upper Provo River')),
 'rainbow':f('Not native (from the Pacific coast); Utah stocks more of these than any other trout',(26.13,1979,'Flaming Gorge Reservoir'),(30,2024,'Weber River')),
 'cutthroat':f('Native: Bonneville, Bear River, Colorado River and Yellowstone strains each belong to different parts of Utah',(26.75,1930,'Strawberry Reservoir'),(31.5,2011,'East Canyon Reservoir')),
 'snake':f('Not native to most of Utah'),'cutbow':f('Hybrid of rainbow and cutthroat'),
 'brook':f('Not native (from the eastern US); common on Boulder Mountain and in the Uintas',(7.5,1971,'Boulder Mountain'),(23,1997,'Boulder Mountain')),
 'tiger':f('Sterile hybrid of brown and brook trout, stocked across Utah',(19.13,2013,'Scofield Reservoir'),(32,2023,'Scofield Reservoir')),
 'splake':f('Hybrid of lake trout and brook trout, stocked',(17.25,2006,'Fish Lake'),(34,2020,'Fish Lake')),
 'laker':f('Not native (from the Great Lakes)',(53.94,2020,'Flaming Gorge Reservoir'),(48,2019,'Flaming Gorge Reservoir')),
 'golden':f('Not native (from California); a few high Uinta lakes',(1.18,2019,'Marsh Lake'),(16.5,2020,'Marsh Lake')),
 'grayling':f('Not native; stocked in some high Uinta lakes',(1.75,1998,'Big Dog Lake'),(19.5,2018,'Ledge Lake')),
 'kokanee':f('Landlocked sockeye salmon, stocked',(6.31,2015,'Flaming Gorge Reservoir'),(26.63,2004,'Flaming Gorge Reservoir'),'No keeping kokanee in Utah from September 10 through November 30.'),
 'whitefish':f('Native to northern Utah rivers',(4.75,1997,'Deer Creek Reservoir'),(24,2004,'Weber River')),
 'walleye':f('Not native; stocked in larger reservoirs',(15.56,1991,'Provo River'),(33,2022,'Utah Lake')),
 'perch':f('Not native',(2.69,1984,'Yuba Reservoir'),(15.25,2000,'Yuba Reservoir')),
 'smallmouth':f('Not native',(7.38,1996,'Midview Reservoir'),(23.5,2003,'Jordanelle Reservoir')),
 'largemouth':f('Not native',(10.13,1974,'Lake Powell'),(27,1998,'Quail Creek Reservoir')),
 'crappie':f('Not native',(3.31,2009,'Lake Powell (black crappie)'),(16.75,2022,'Quail Creek Reservoir (black crappie)')),
 'bluegill':f('Not native',(2.5,2024,'Quail Creek Reservoir'),(11.63,2007,'Pelican Lake')),
 'greensunfish':f('Not native',(0.97,2003,'Glassman Pond'),(11.25,2014,'Quail Creek Reservoir')),
 'channelcat':f('Not native',(32.5,1978,'Utah Lake'),(36.75,2015,'Kens Lake')),
 'bullhead':f('Not native',(3.25,1999,'Cutler Reservoir'),(17.63,2026,'Quail Creek Reservoir')),
 'pike':f('Not native; must be killed in Utah Lake and the Colorado and Green rivers',(26.06,2013,'Yuba Reservoir'),(49.75,1998,'Lake Powell')),
 'tigermuskie':f('Sterile hybrid of pike and muskellunge, stocked',(33.56,2006,'Pineview Reservoir'),(53.25,1998,'Pineview Reservoir')),
 'wiper':f('Sterile hybrid of white bass and striped bass, stocked',(20.76,2026,'Otter Creek Reservoir'),(31,2026,'Huntington North Reservoir')),
 'whitebass':f('Not native',(4.06,1970,'Utah Lake'),(19,2005,'Salem Pond')),
 'striper':f('Not native (from the Atlantic coast)',(48.69,1991,'Lake Powell'),(44.5,2019,'Lake Powell')),
 'burbot':f('Not native here, and spreading. Kill every one you catch'),
 'carp':f('Not native',(32,1993,'Lake Powell'),(38.5,2018,'Starvation Reservoir')),
}
import re as _re
WYF={}; exec(open(__import__('os').path.join(HERE,'..','wy','fish_wy.py')).read(),WYF)
NEWF={'burbot':dict(WYF['NEW']['burbot'],**SPC.pop('burbot'))}
RECS={}
for _k,_v in SPC.items():
    pass
RECW={'flaming-gorge-ut':['lake trout, 53 lb 15 oz (2020)','brown trout, 33 lb 10 oz (1977)','rainbow trout, 26 lb 2 oz (1979)','kokanee, 6 lb 5 oz (2015)'],'strawberry-ut':['cutthroat, 26 lb 12 oz (1930)'],'scofield':['tiger trout, 19 lb 2 oz (2013)'],'fish-lake-ut':['splake, 17 lb 4 oz (2006)'],'lost-creek-res':['Bonneville cutthroat, 10 lb 2 oz (2022)'],'currant-creek-res':['Colorado River cutthroat, 1 lb 13 oz (2024)'],'pineview':['tiger muskie, 33 lb 9 oz (2006)'],'yuba':['northern pike, 26 lb 1 oz (2013)','yellow perch, 2 lb 11 oz (1984)'],'otter-creek-res':['wiper, 20 lb 12 oz (2026)'],'utah-lake':['channel catfish, 32 lb 8 oz (1978)','white bass, 4 lb 1 oz (1970)'],'lake-powell-ut':['striped bass, 48 lb 11 oz (1991)','largemouth bass, 10 lb 2 oz (1974)','black crappie, 3 lb 5 oz (2009)'],'quail-creek':['bluegill, 2 lb 8 oz (2024)'],'midview':['smallmouth bass, 7 lb 6 oz (1996)'],'deer-creek-ut':['mountain whitefish, 4 lb 12 oz (1997)']}
