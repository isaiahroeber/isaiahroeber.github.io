# Idaho native status and state records (Idaho Fish and Game record pages, read 2026-12-22).
exec(open(__import__('os').path.join(HERE,'ut_fish.py')).read().split('ASOF=')[0])
NAME.update({'Westslope cutthroat':('cutthroat','Westslope cutthroat'),'Yellowstone cutthroat':('cutthroat','Yellowstone cutthroat'),'Redband trout':('rainbow','Redband (native rainbow)'),'Bull trout':('bull',''),'Steelhead':('steelhead',''),'Chinook salmon':('chinook',''),'Coho salmon':('coho',''),'White sturgeon':('whitesturgeon',''),'Brown bullhead':('bullhead',''),'Pumpkinseed':('pumpkinseed',''),'Flathead catfish':('flathead',''),'Gerrard rainbow':('rainbow','Gerrard rainbow'),'Lake whitefish':('lakewhite','')})
ASOF='2026-12-22'
WYF={}; exec(open(__import__('os').path.join(HERE,'..','wy','fish_wy.py')).read(),WYF)
SPC={
 'brown':f('Not native (from Europe); wild in the Henrys Fork, South Fork Snake and many others',(27.31,2007,'Ashton Reservoir'),(31,2026,'Bear River')),
 'rainbow':f('Native as redband trout and steelhead; hatchery rainbows are stocked statewide',(20.03,2026,'Dworshak Reservoir'),(31.25,2020,'American Falls Reservoir'),'Gerrard rainbows are a giant strain in Lake Pend Oreille. The record there is 37 lb, from 1947.'),
 'cutthroat':f('Native and Idaho\u2019s state fish: westslope in the north and center, Yellowstone in the east, Bonneville in the Bear River',(18.94,1970,'Bear Lake (Bonneville)'),(31,2020,'Snake River (Yellowstone)')),
 'snake':f('Native to the upper Snake'),'cutbow':f('Hybrid of rainbow and cutthroat; Henrys Lake is known for them',(34.74,2011,'American Falls Reservoir'),(36,2022,'Henrys Lake')),
 'brook':f('Not native (from the eastern US); 25 a day may be kept in most places',(7.06,1978,'Henrys Lake'),(22,2016,'Henrys Lake')),
 'tiger':f('Sterile hybrid of brown and brook trout, stocked',(9.13,2024,'Montpelier Reservoir'),(26,2023,'Lehman Pond')),
 'splake':f('Hybrid of lake trout and brook trout',(10.78,2006,'Ririe Reservoir')),
 'laker':f('Not native (from the Great Lakes); crowds out bull trout in northern lakes',(57.5,1971,'Priest Lake'),(44,2026,'Payette Lake')),
 'golden':f('Not native (from California); a few high lakes',(5.13,1958,'White Sands Lake'),(21.3,2020,'Pass Lake')),
 'grayling':f('Not native; stocked in some high lakes',(2.44,1992,'Nez Perce Lake'),(16.7,2026,'Fishpole Lake')),
 'kokanee':f('Landlocked sockeye salmon; native to a few northern and Sawtooth lakes and stocked elsewhere',(6.59,1975,'Priest Lake'),(22.8,2020,'Big Elk Creek'),'In Redfish and Pettit lakes, release every kokanee from August 8 through December 31. Endangered sockeye look the same.'),
 'whitefish':f('Native to most Idaho rivers',(5.9,1997,'Island Park Reservoir'),(21.5,2022,'Salmon River')),
 'walleye':f('Not native; Idaho wants you to keep them in most waters',(17.88,2011,'Oakley Reservoir'),(33.5,2026,'Salmon Falls Creek Reservoir')),
 'perch':f('Not native',(3.22,2021,'Lake Cascade'),(17,2018,'Lake Cascade')),
 'smallmouth':f('Not native',(9.72,2006,'Dworshak Reservoir'),(23.75,2022,'Dworshak Reservoir')),
 'largemouth':f('Not native',(10.94,1948,'Anderson Lake'),(25,2019,'Cave Lake')),
 'crappie':f('Not native',(3.8,2012,'Crane Creek Reservoir (white crappie)'),(17,2020,'Crane Creek Reservoir (black crappie)')),
 'bluegill':f('Not native',(3.5,1966,'C.J. Strike Reservoir'),(11.5,2016,'Cave Lake')),
 'pumpkinseed':f('Not native',(0.93,2023,'Chase Lake'),(9,2018,'Chase Lake')),
 'greensunfish':f('Not native',(0.67,2019,'Fernan Lake'),(8,2022,'Boise River')),
 'channelcat':f('Not native',(32.9,2022,'C.J. Strike Reservoir'),(37.5,2024,'Caldwell Rotary Pond')),
 'bullhead':f('Not native',(3.88,1986,'Brownlee Reservoir'),(17,2026,'Lake Cascade')),
 'pike':f('Not native; no limit in Idaho',(40.76,2023,'Hayden Lake'),(49.75,2026,'Lake Pend Oreille')),
 'tigermuskie':f('Sterile hybrid of pike and muskellunge, stocked',(44.25,2013,'Little Payette Lake'),(40,2017,'Lake Cascade')),
 'burbot':f('Native to the Kootenai River, where it nearly died out and is back',(14,1954,'Kootenai River'),(26.75,2026,'Kootenai River')),
 'carp':f('Not native'),
}
_z=lambda lake,riv,small=None:{'lake':lake,'warm':lake,'alpine':lake,'river':riv,'tail':riv,'small':small or riv}
NEWF={'burbot':dict(WYF['NEW']['burbot'],**SPC.pop('burbot')),
 'bull':dict(n='Bull trout',g=1,sp='Aug\u2013Oct, in cold headwater creeks',id='Pale yellow, orange or pink spots on an olive back, and no black on the dorsal fin. "No black, put it back."',sz=_z([16,24,32],[14,20,28],[8,14,20]),**f('Native and protected. Release every one',(32,1949,'Lake Pend Oreille'),(39,2021,'Lake Pend Oreille'),'Threatened under federal law. Keep them in the water and let them go at once.')),
 'steelhead':dict(n='Steelhead',g=2,sp='Mar\u2013May',id='A sea-run rainbow over 20 inches: bright silver with small black spots, turning pink and red the longer it is in the river.',sz=_z([24,28,34],[24,29,36]),**f('Native sea-run rainbow, threatened in the wild; hatchery fish have a clipped adipose fin',(30.13,1973,'Clearwater River'),(41,2023,'Clearwater River'),'Only in season, with a permit, and with barbless hooks. Release every fish with an unclipped adipose fin.')),
 'chinook':dict(n='Chinook salmon',g=2,sp='Aug\u2013Oct',id='Black gums and black spots on both halves of the tail. Bright from the ocean, then dark bronze.',sz=_z([14,20,28],[24,32,40],[20,28,36]),**f('Native sea-run salmon, threatened in the wild; landlocked fish are stocked in some lakes',(54,1956,'Salmon River (ocean run)'),(41.5,2016,'Salmon River (ocean run)'),'River salmon may be fished only when a season is open. Lake Chinook count as regular game fish.')),
 'coho':dict(n='Coho salmon',g=2,sp='Oct\u2013Dec',id='Silver with black spots on the back and only the top half of the tail. White gums.',sz=_z([12,15,18],[20,26,30]),**f('Sea-run coho were brought back to the Clearwater by the Nez Perce Tribe; landlocked fish are stocked in a few lakes',(11.78,2023,'Clearwater River (ocean run)'),(31,2023,'Clearwater River (ocean run)'))),
 'whitesturgeon':dict(n='White sturgeon',g=10,sp='Apr\u2013Jun',id='Gray, shark-like body with rows of bony plates and a long snout with four whiskers.',sz=_z([48,72,100],[48,72,100]),**f('Native to the Snake, lower Salmon and Kootenai. Catch and release only',None,(124,2022,'C.J. Strike Reservoir'),'Keep sturgeon in the water. In the Kootenai it is illegal to fish for them.')),
}
RECW={'pend-oreille':['Gerrard rainbow, 37 lb (1947)','bull trout, 32 lb (1949)','northern pike, 49.75 in. (2026)'],'priest-lake':['lake trout, 57 lb 8 oz (1971)','kokanee, 6 lb 9 oz (1975)'],'hayden-lake':['northern pike, 40 lb 12 oz (2023)'],'coeur-dalene':['landlocked Chinook, 42 lb (1987)'],'dworshak':['smallmouth bass, 9 lb 12 oz (2006)','rainbow trout, 20 lb (2026)'],'cascade-lake':['yellow perch, 3 lb 4 oz (2021)'],'payette-lake':['lake trout, 44 in. (2026)'],'little-payette':['tiger muskie, 44 lb 4 oz (2013)'],'american-falls':['rainbow-cutthroat hybrid, 34 lb 12 oz (2011)'],'henrys-lake':['brook trout, 7 lb 1 oz (1978)','hybrid trout, 36 in. (2022)'],'ashton-res':['brown trout, 27 lb 5 oz (2007)'],'bear-lake-id':['Bonneville cutthroat, 18 lb 15 oz (1970)'],'cj-strike':['channel catfish, 32 lb 14 oz (2022)','bluegill, 3 lb 8 oz (1966)','white sturgeon, 124 in. (2022)'],'brownlee':['flathead catfish, 58 lb 8 oz (1994)','black crappie, 3 lb 9 oz (2003)'],'oakley-res':['walleye, 17 lb 14 oz (2011)'],'salmon-falls-res':['walleye, 33.5 in. (2026)'],'montpelier-res':['tiger trout, 9 lb 2 oz (2024)'],'ririe':['splake, 10 lb 12 oz (2006)'],'island-park-res':['mountain whitefish, 5 lb 14 oz (1997)'],
 'kootenai-id':['burbot, 26.75 in. (2026)'],'clearwater-lower':['steelhead, 30 lb 2 oz (1973)'],'salmon-riggins':['Chinook salmon, 54 lb (1956), somewhere on the Salmon']}
