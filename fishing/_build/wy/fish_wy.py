# Species names, native status and state records for Wyoming (WGFD records page, read 2026-12-22).
REC_URL='https://wgfd.wyo.gov/fishing-boating/wyomings-record-fish'
MAP={'Brown Trout':('Brown trout','brown',''),'Rainbow Trout':('Rainbow trout','rainbow',''),'Goldbow':('Rainbow trout','rainbow',''),'Brook Trout':('Brook trout','brook',''),
 'Cutthroat Trout':('Cutthroat trout','cutthroat',''),'Yellowstone Cutthroat':('Yellowstone cutthroat','cutthroat','Yellowstone cutthroat'),'Bear River Cutthroat':('Bear River cutthroat','cutthroat','Bear River (Bonneville) cutthroat'),
 'Colorado River Cutthroat':('Colorado River cutthroat','cutthroat','Colorado River cutthroat'),'Snake River Cutthroat':('Snake River cutthroat','snake',''),'RBT X CUT Hybrid':('Cutbow','cutbow',''),
 'Lake Trout':('Lake trout','laker',''),'Splake':('Splake','splake',''),'Tiger Trout (BKT X BNT)':('Tiger trout','tiger',''),'Golden Trout':('Golden trout','golden',''),'Grayling':('Arctic grayling','grayling',''),
 'Kokanee Salmon':('Kokanee salmon','kokanee',''),'Mountain Whitefish':('Mountain whitefish','whitefish',''),'Walleye':('Walleye','walleye',''),'Sauger':('Sauger','sauger',''),'Yellow Perch':('Yellow perch','perch',''),
 'Smallmouth Bass':('Smallmouth bass','smallmouth',''),'Largemouth Bass':('Largemouth bass','largemouth',''),'Black Crappie':('Black crappie','crappie',''),'White Crappie':('White crappie','crappie',''),
 'Bluegill':('Bluegill','bluegill',''),'Green Sunfish':('Green sunfish','greensunfish',''),'GSF X BLG Hybrid':('Bluegill','bluegill',''),'Pumpkinseed':('Pumpkinseed','pumpkinseed',''),'Rock Bass':('Rock bass','rockbass',''),
 'Channel Catfish':('Channel catfish','channelcat',''),'Black Bullhead':('Black bullhead','bullhead',''),'Stonecat':('Stonecat','stonecat',''),'Burbot':('Burbot (ling)','burbot',''),'Northern Pike':('Northern pike','pike',''),
 'Tiger Muskie':('Tiger muskie','tigermuskie',''),'Shovelnose Sturgeon':('Shovelnose sturgeon','sturgeon','')}
NAME2={v[0]:(v[1],v[2]) for v in MAP.values()}; NAME2['Burbot']=('burbot','')
def sz(**k): return k
# wording and records that replace the Colorado ones when a Wyoming water is open
SP={
 'brown':dict(nat='Not native (from Europe); wild in most Wyoming rivers',rec=dict(lb=[25.81,1982,'Flaming Gorge Reservoir'])),
 'rainbow':dict(nat='Not native (from the Pacific coast); wild in many rivers, stocked in lakes',rec=dict(lb=[23,1969,'Burnt Lake'])),
 'cutthroat':dict(nat='Native: Wyoming\u2019s only native trout, with Yellowstone, Snake River, Bear River and Colorado River strains',rec=dict(lb=[15,1959,'Native Lake'])),
 'snake':dict(nat='Native to the Snake River around Jackson; stocked elsewhere in Wyoming',rec={}),
 'cutbow':dict(nat='Hybrid of rainbow and cutthroat; common where the two mix',rec={}),
 'brook':dict(nat='Not native (from the eastern US); often overcrowded and small',rec=dict(lb=[9.69,1976,'Green River Lakes'])),
 'tiger':dict(nat='Sterile hybrid of brown and brook trout, stocked by WGFD',rec=dict(lb=[14.95,2025,'Hams Fork River'])),
 'splake':dict(nat='Hybrid of lake trout and brook trout, stocked by WGFD',rec=dict(lb=[13.60,2011,'North Crow Reservoir'])),
 'laker':dict(nat='Not native (from the Great Lakes); must be killed in Yellowstone Lake',rec=dict(lb=[50,1995,'Flaming Gorge Reservoir, tied with Jackson Lake in 1983'])),
 'golden':dict(nat='Not native (from California); high lakes in the Winds, Beartooths, Bighorns and Snowies',rec=dict(lb=[11.25,1948,'Cook Lake'])),
 'grayling':dict(nat='Native to Yellowstone\u2019s Madison drainage; stocked elsewhere',rec=dict(lb=[2.36,1983,'Meadow Lake'])),
 'kokanee':dict(nat='Landlocked sockeye salmon, stocked',rec=dict(lb=[6.31,2015,'Flaming Gorge Reservoir']),note='Kokanee in rivers are fall spawners from a reservoir. Snagging is illegal in Wyoming.'),
 'whitefish':dict(nat='Native to western Wyoming rivers',rec=dict(lb=[4.25,1977,'Snake River'])),
 'pike':dict(nat='Not native. Kill any you catch, except at Keyhole Reservoir',rec=dict(lb=[27.25,2004,'Keyhole Reservoir']),note='At Keyhole, only pike of 30 inches or more may be kept.'),
 'tigermuskie':dict(nat='Sterile hybrid of pike and muskellunge, stocked',rec=dict(lb=[29.37,1992,'Grayrocks Reservoir']),note='Must be at least 36 inches to keep.'),
 'walleye':dict(nat='Not native; stocked in larger reservoirs',rec=dict(lb=[17.42,1991,'Boysen Reservoir']),note='In the Green, Bear, North Fork Shoshone and Buffalo Bill waters, walleye are unwanted and must be killed.'),
 'sauger':dict(nat='Native to the Wind, Bighorn, Tongue and Powder rivers',rec=dict(lb=[7.5,2007,'Boysen Reservoir'])),
 'perch':dict(nat='Not native. Must be killed in the Green and Bear drainages',rec=dict(lb=[2.28,2015,'Boysen Reservoir']),note=''),
 'smallmouth':dict(nat='Not native',rec=dict(lb=[5.94,2003,'Flaming Gorge Reservoir']),note='At Flaming Gorge, release every smallmouth.'),
 'largemouth':dict(nat='Not native; warm ponds and low reservoirs',rec=dict(lb=[11.51,2018,'Kleenburn Ponds'])),
 'crappie':dict(nat='Not native; low-elevation reservoirs',rec=dict(lb=[2.46,2012,'Boysen Reservoir (black crappie)'])),
 'bluegill':dict(nat='Not native; warm ponds',rec=dict(lb=[1.92,2008,'a Niobrara County stock pond'])),
 'greensunfish':dict(nat='Native to eastern Wyoming streams',rec=dict(lb=[1.25,2018,'Bryan Stock Trail Pond'])),
 'pumpkinseed':dict(nat='Not native',rec=dict(lb=[0.62,2009,'a Sheridan County farm pond'])),
 'channelcat':dict(nat='Native to eastern and central Wyoming rivers',rec=dict(lb=[28.52,2017,'Flaming Gorge Reservoir'])),
 'bullhead':dict(nat='Native to eastern Wyoming',rec=dict(lb=[2.90,1987,'a Ten Sleep area pond'])),
 'carp':dict(nat='Not native',rec=dict(lb=[34.94,2005,'Pilot Butte Reservoir'])),
}
W=lambda a,b,c:[a,b,c]
NEW={
 'burbot':dict(n='Burbot (ling)',g=5,nat='Native to the Wind and Bighorn; illegally moved into the Green, where every one must be killed',sp='Under the ice, January\u2013March',id='Long, eel-like body, mottled brown, with one whisker under the chin.',
   sz=sz(lake=[14,22,30],warm=[14,22,30],river=[12,18,26],tail=[12,18,26],small=[10,15,20],alpine=[14,20,28]),rec=dict(lb=[19.25,1965,'Pilot Butte Reservoir'])),
 'sturgeon':dict(n='Shovelnose sturgeon',g=10,nat='Native to the Powder and Bighorn rivers',sp='May\u2013June',id='Flat, shovel-shaped snout, bony plates and a long, thin tail.',
   sz=sz(river=[20,28,36],warm=[20,28,36],lake=[20,28,36],tail=[20,28,36],small=[18,24,30],alpine=[18,24,30]),rec=dict(lb=[10.26,2014,'Bighorn Lake'])),
 'stonecat':dict(n='Stonecat',g=9,nat='Native to eastern Wyoming',sp='Early summer',id='Small, slim catfish with a squared tail. The fin spines sting.',
   sz=sz(river=[4,6,8],warm=[4,6,8],lake=[4,6,8],tail=[4,6,8],small=[4,6,8],alpine=[4,6,8]),rec=dict(lb=[0.35,2012,'North Platte River'])),
 'rockbass':dict(n='Rock bass',g=8,nat='Not native',sp='Late spring',id='Red eyes, big mouth and rows of dark spots.',
   sz=sz(river=[5,7,9],warm=[5,7,9],lake=[5,7,9],tail=[5,7,9],small=[4,6,8],alpine=[4,6,8]),rec=dict(lb=[1.76,2007,'a Sheridan County farm pond'])),
}
RECS={'flaming-gorge':['Brown trout: 25.81 lb (1982)','Lake trout: 50 lb (1995)','Kokanee: 6.31 lb (2015)','Channel catfish: 28.52 lb (2017)','Smallmouth bass: 5.94 lb (2003)'],
 'jackson-lake':['Lake trout: 50 lb (1983)'],'burnt-lake':['Rainbow trout: 23 lb (1969)'],'meadow-lake':['Arctic grayling: 2.36 lb (1983)'],'cook-lakes':['Golden trout: 11.25 lb (1948), listed as Cook Lake, Sublette County'],
 'green-river-lakes':['Brook trout: 9.69 lb (1976), listed as Green River Lakes'],'boysen-res':['Walleye: 17.42 lb (1991)','Sauger: 7.50 lb (2007)','Yellow perch: 2.28 lb (2015)','Black crappie: 2.46 lb (2012)'],
 'pilot-butte':['Burbot: 19.25 lb (1965)','Common carp: 34.94 lb (2005)'],'bighorn-lake':['Shovelnose sturgeon: 10.26 lb (2014)'],'keyhole-res':['Northern pike: 27.25 lb (2004)','Freshwater drum: 22.58 lb (2018)'],
 'kleenburn':['Largemouth bass: 11.51 lb (2018)'],'glendo-res':['White crappie: 2.45 lb (2009)'],'grayrocks':['Tiger muskie: 29.37 lb (1992)'],'upper-north-crow':['Splake: 13.60 lb (2011), listed as North Crow Reservoir']}
for i in ['hams-fork-upper','hams-fork-lower']: RECS[i]=['Tiger trout: 14.95 lb (2025), from the Hams Fork (the stretch isn\u2019t listed)']
