# Montana native status and state records (Montana FWP record list revised June 2026, read 2026-12-22).
_I={'HERE':HERE}; exec(open(__import__('os').path.join(HERE,'id_fish.py')).read(),_I)
NAME=dict(_I['NAME']); f=_I['f']; _z=_I['_z']; ASOF='2026-12-22'
NAME.update({'Lake whitefish':('lakewhite',''),'Sauger':('sauger',''),'Freshwater drum':('drum',''),'Shovelnose sturgeon':('sturgeon',''),'Paddlefish':('paddlefish',''),'Goldeye':('goldeye',''),'Rock bass':('rockbass','')})
WYF=_I['WYF']
SPC={
 'brown':f('Not native (from Europe); wild in most of Montana\u2019s big rivers',(32.42,2021,'Marias River'),(37,2021,'Marias River')),
 'rainbow':f('Not native east of the mountains; redband rainbows are native to the Kootenai',(33.1,1997,'Kootenai River'),(38.62,1997,'Kootenai River')),
 'cutthroat':f('Native and Montana\u2019s state fish: westslope in the west and upper Missouri, Yellowstone in the Yellowstone drainage',(16,1955,'Red Eagle Lake')),
 'snake':f('Not native here'),'cutbow':f('Hybrid of rainbow and cutthroat',(30.25,1982,'Ashley Lake'),(35.75,1982,'Ashley Lake')),
 'brook':f('Not native (from the eastern US)',(9.06,1940,'Lower Two Medicine Lake')),
 'tiger':f('Hybrid of brown and brook trout',(4.04,1997,'Bear Lake'),(20.6,1997,'Bear Lake')),
 'splake':f('Hybrid of lake trout and brook trout'),
 'laker':f('Native to a few lakes, including Twin and Elk; introduced and crowding out bull trout elsewhere',(42.69,2004,'Flathead Lake'),(42.5,2004,'Flathead Lake')),
 'golden':f('Not native (from California); a few high lakes',(5.43,2000,'Cave Lake'),(23.5,2000,'Cave Lake')),
 'grayling':f('Native to the upper Missouri. The Big Hole holds the last native river grayling in the lower 48',(3.63,2003,'Washtub Lake'),(20,2003,'Washtub Lake'),'Release every grayling caught in a river, and in lakes where this page says so.'),
 'kokanee':f('Landlocked sockeye salmon, stocked',(7.85,2003,'Hauser Lake'),(26.8,2003,'Hauser Lake')),
 'whitefish':f('Native to most cold rivers',(5.11,2007,'Hauser Lake'),(23,2007,'Hauser Lake')),
 'walleye':f('Not native to most of Montana. Illegal in the west, where you must kill and report them',(18.02,2021,'Holter Lake'),(32.25,2021,'Holter Lake')),
 'sauger':f('Native to the lower Missouri and Yellowstone',(8.8,1994,'Fort Peck Reservoir'),(28.2,1994,'Fort Peck Reservoir')),
 'perch':f('Not native',(2.39,2006,'Lower Stillwater Lake'),(14.38,2006,'Lower Stillwater Lake')),
 'smallmouth':f('Not native',(8.4,2024,'Fort Peck Reservoir'),(22.4,2024,'Fort Peck Reservoir')),
 'largemouth':f('Not native',(9.58,2009,'Lake Elmo'),(22.5,2009,'Lake Elmo')),
 'crappie':f('Not native',(3.68,1996,'Tongue River (white crappie)'),(18.5,1996,'Tongue River (white crappie)')),
 'bluegill':f('Not native',(2.64,1983,'Peterson\u2019s Stock Dam'),(11,1983,'Peterson\u2019s Stock Dam')),
 'pumpkinseed':f('Not native',(1.23,2026,'Echo Lake'),(10.04,2026,'Echo Lake')),
 'greensunfish':f('Not native',(0.56,1991,'Castle Rock Lake'),(8.6,1991,'Castle Rock Lake')),
 'channelcat':f('Native to the lower Missouri and Yellowstone',(35.18,2019,'Colstrip Surge Pond'),(38.25,2019,'Colstrip Surge Pond')),
 'bullhead':f('Not native',(2.6,2009,'Smiley Slough'),(14.37,2009,'Smiley Slough')),
 'pike':f('Native only in the Saskatchewan drainage near Glacier; introduced elsewhere',(37.5,1972,'Tongue River Reservoir')),
 'tigermuskie':f('Sterile hybrid of pike and muskellunge, stocked',(38.75,2012,'Deadmans Basin Reservoir'),(50,2012,'Deadmans Basin Reservoir')),
 'drum':f('Native to the lower Missouri and Yellowstone',(21.59,2003,'Fort Peck Reservoir'),(29.5,2003,'Fort Peck Reservoir')),
 'whitebass':f('Not native',(2.8,2007,'Missouri River'),(17,2007,'Missouri River')),
 'carp':f('Not native',(40.2,1998,'Nelson Reservoir'),(38,1998,'Nelson Reservoir')),
}
_N=_I['NEWF']
NEWF={'burbot':dict(_N['burbot'],**f('Native to the Missouri, Yellowstone and Kootenai drainages',(17.08,1989,'Missouri River'),(39,1989,'Missouri River'))),
 'bull':dict(_N['bull'],**f('Native and protected. Release every one except where a special card allows it',(25.63,1916,'unknown water'),(37,1916,'unknown water'),'Threatened under federal law. You may fish for them only in Hungry Horse Reservoir, Lake Koocanusa and part of the South Fork Flathead, with a card.')),
 'chinook':dict(_N['chinook'],**f('Not native; stocked in Fort Peck',(32.65,2024,'Fort Peck Reservoir'),(38,2024,'Fort Peck Reservoir'))),
 'coho':dict(_N['coho'],**f('Not native',(4.88,1973,'Fort Peck Reservoir'),(25.5,1973,'Fort Peck Reservoir'))),
 'whitesturgeon':dict(_N['whitesturgeon'],**f('Native to the Kootenai below the falls and endangered. Closed to fishing',(96,1968,'Kootenai River'),(75,1968,'Kootenai River'),'Release any you hook by accident at once.')),
 'lakewhite':dict(n='Lake whitefish',g=2,sp='Oct\u2013Dec',id='Silver and deep-sided with a small, underslung mouth. Bigger than mountain whitefish.',sz=_z([14,18,23],[14,18,22]),**f('Not native to most of Montana; huge schools in Flathead Lake',(10.46,2006,'Flathead Lake'),(27,2006,'Flathead Lake'))),
 'paddlefish':dict(n='Paddlefish',g=10,sp='May\u2013Jun',id='Long paddle-shaped snout, no scales and a huge mouth. Eats plankton, so it is snagged, not baited.',sz=_z([36,48,60],[36,48,60]),**f('Native to the Missouri and Yellowstone',(142.5,1973,'Missouri River'),(77,1973,'Missouri River'),'One a season, with a tag you buy or draw first.')),
 'goldeye':dict(n='Goldeye',g=9,sp='May\u2013Jun',id='Flat, silver, herring-like fish with a big gold eye. Rises to flies on prairie rivers.',sz=_z([10,13,16],[10,13,16]),**f('Native to prairie rivers',(3.18,2000,'Nelson Reservoir'))),
 'sturgeon':dict(WYF['NEW']['sturgeon'],**f('Native to the lower Missouri and Yellowstone',(14.13,2010,'Missouri River'),(39.75,2010,'Missouri River'),'Release any over 40 inches. Pallid sturgeon are endangered, look alike and are paler. If unsure, let it go.')),
}
RECW={'marias':['brown trout, 32 lb 7 oz (2021)'],'kootenai-mt':['rainbow trout, 33 lb 2 oz (1997)'],'flathead-lake':['lake trout, 42 lb 11 oz (2004)','lake whitefish, 10 lb 7 oz (2006)'],'ashley-lake':['rainbow-cutthroat hybrid, 30 lb 4 oz (1982)'],'two-medicine-lower':['brook trout, 9 lb 1 oz (1940)'],'hauser-lake-mt':['kokanee, 7 lb 14 oz (2003)','mountain whitefish, 5 lb 2 oz (2007)'],'holter-lake':['walleye, 18 lb (2021)'],'fort-peck':['Chinook salmon, 32 lb 10 oz (2024)','smallmouth bass, 8 lb 6 oz (2024)','sauger, 8 lb 13 oz (1994)','freshwater drum, 21 lb 9 oz (2003)'],'lake-elmo':['largemouth bass, 9 lb 9 oz (2009)'],'tongue-river-res':['northern pike, 37 lb 8 oz (1972)','black crappie, 3 lb 7 oz (2026)'],'deadmans-basin':['tiger muskie, 38 lb 12 oz (2012)'],'nelson-reservoir':['common carp, 40 lb 3 oz (1998)'],'echo-lake-mt':['pumpkinseed, 1 lb 4 oz (2026)']}
