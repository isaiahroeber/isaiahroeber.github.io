"""State record books, by water. Rows: (water ids or 'River|scope name', species key, inches, pounds, year, kind). No angler names are kept.
kind: r state record, h Colorado Heritage Master Angler list (through 2019, no year given). 0 = not published."""
R={}
R['CO']=[
('dillon-res','char',25.38,0,2024),('dillon-res','char',0,7.48,2023),('dillon-res','brown',30.0,0,2025),('pueblo-res','bluecat',38.75,0,2025),('pueblo-res','bluecat',0,33.53,2023),
('pueblo-res','bluecat',35,0,0,'h'),('pueblo-res','channelcat',40,0,2025),('pueblo-res','crappie',15.75,0,2023),('pueblo-res','wiper',0,26.94,2004),
('elevenmile-res','cutbow',28.5,0,2026),('spinney-res','cutbow',0,20.30,2025),('spinney-res','tigermuskie',42.5,0,2026),('spinney-res','kokanee',0,6.81,1986),
('=South Platte River','kokanee',23.13,0,2025),('=South Platte River','kokanee',28,0,0,'h'),('blue-mesa-res','laker',41.25,0,2024),('blue-mesa-res','laker',0,50.35,2007),('blue-mesa-res','kokanee',0,7.31,2002),
('=Roaring Fork River','whitefish',20,0,2023),('=Roaring Fork River','whitefish',21.5,0,0,'h'),('=Roaring Fork River','whitefish',0,5.13,1982),
('=Blue River','rainbow',29.75,0,2022),('=Blue River','snake',0,17.16,2005),('bear-creek-lake','saugeye',29.88,0,2025),('bear-creek-lake','saugeye',29,0,0,'h'),
('carter-lake','splake',20.5,0,2024),('chatfield-res','walleye',32.63,0,2026),('chatfield-res','channelcat',42,0,0,'h'),('chatfield-res','carp',42,0,0,'h'),
('aurora-res','wiper',29,0,2025),('aurora-res','channelcat',0,43.38,2010),('aurora-res','smallmouth',0,6.69,2011),
('=Gunnison River','brook',26,0,0,'h'),('=Gunnison River','cutbow',33.5,0,0,'h'),('=Colorado River','brown',38,0,0,'h'),('=Taylor River','snake',31,0,0,'h'),('=Taylor River','rainbow',40.25,0,0,'h'),
('jumbo-res','drum',32,0,0,'h'),('morrow-point-res','laker',46.88,0,0,'h'),('morrow-point-res','rainbow',0,19.63,2003),('navajo-res','pike',48,0,0,'h'),('standley-lake','pumpkinseed',10.75,0,0,'h'),('standley-lake','walleye',0,18.81,1997),
('horsetooth-res','splake',32,0,0,'h'),('quincy-res','tigermuskie',58,0,0,'h'),('quincy-res','tigermuskie',0,40.13,1994),
('twin-lakes','cutthroat',0,16.0,1964),('williams-fork-res','chinook',0,11.0,1989),('totten-res','bluegill',0,2.59,2019),('big-creek-lakes','grayling',0,1.63,2002),
('stagecoach-res','pike',0,30.69,2006),('stalker-lake','redear',0,1.44,2022),('john-martin-res','saugeye',0,10.88,2001),('island-lake-gm','splake',0,18.94,1976)]
R['UT']=[
('lake-powell-ut','largemouth',24.25,10.13,1974),('midview','smallmouth',22,7.38,1996),('lake-powell-ut','striper',45,48.69,1991),('utah-lake','whitebass',0,4.06,1970),('quail-creek','bluegill',12.25,2.5,2024),
('cutler','bullhead',16,3.25,1999),('lake-powell-ut','carp',0,32,1993),('utah-lake','channelcat',39.75,32.5,1978),('lake-powell-ut','crappie',18.5,3.31,2009),('pineview','tigermuskie',49,33.56,2006),
('yuba','perch',15.13,2.69,1984),('yuba','pike',45.5,26.06,2013),('flaming-gorge-ut','kokanee',25.25,6.31,2015),('flaming-gorge-ut','brown',40,33.63,1977),('strawberry-ut','cutthroat',0,26.75,1930),('lost-creek-res','cutthroat',28,10.14,2022),
('currant-creek-res','cutthroat',17,1.79,2024),('flaming-gorge-ut','laker',44.13,53.94,2020),('flaming-gorge-ut','rainbow',0,26.13,1979),('fish-lake-ut','splake',36.5,17.25,2006),('scofield','tiger',37.5,19.13,2013),
('=Provo River','walleye',31.75,15.56,1991),('deer-creek-ut','whitefish',21.5,4.75,1997),('otter-creek-res','wiper',31.5,20.76,2026),
('jordanelle','smallmouth',23.5,0,2003),('lake-powell-ut','striper',44.5,0,2019),('pelican-lake','bluegill',11.63,0,2007),('quail-creek','bullhead',17.63,0,2026),('starvation','carp',38.5,0,2018),('kens-lake','channelcat',36.75,0,2015),
('quail-creek','crappie',16.75,0,2022),('pineview','tigermuskie',53.25,0,1998),('yuba','perch',15.25,0,2000),('lake-powell-ut','pike',49.75,0,1998),('flaming-gorge-ut','kokanee',26.63,0,2004),('quail-creek','greensunfish',11.25,0,2014),
('upper-provo','brown',34,0,2015),('east-canyon-res','cutthroat',31.5,0,2011),('bear-lake','cutthroat',31,0,2021),('lost-creek','cutthroat',25.63,0,2023),('flaming-gorge-ut','laker',48,0,2019),('=Weber River','rainbow',30,0,2024),
('fish-lake-ut','splake',34,0,2020),('scofield','tiger',32,0,2023),('utah-lake','walleye',33,0,2022),('=Weber River','whitefish',24,0,2004),('huntington-north','wiper',31,0,2026)]
R['ID']=[
('brownlee','crappie',17.5,3.56,2003),('cj-strike','bluegill',0,3.5,1966),('henrys-lake','brook',23.5,7.06,1978),('ashton-res','brown',37,27.31,2007),('pend-oreille','bull',0,32,1949),('brownlee','bullhead',20.5,3.88,1986),
('cj-strike','channelcat',36.5,32.9,2022),('coeur-dalene','chinook',41.25,42,1987),('=Salmon River','chinook',0,54,1956),('cascade-lake','coho',23.5,6,1992),('=Clearwater River','coho',32.68,11.78,2023),('bear-lake-id','cutthroat',0,18.94,1970),
('henrys-lake','cutthroat',20,3.11,2026),('pend-oreille','rainbow',0,37,1947),('fernan-lake','greensunfish',9,.67,2019),('priest-lake','kokanee',24.5,6.59,1975),('priest-lake','laker',49,57.5,1971),('=Kootenai River','burbot',0,14,1954),
('hayden-lake','pike',49,40.76,2023),('dworshak','rainbow',33.5,20.03,2026),('american-falls','cutbow',41.13,34.74,2011),('dworshak','smallmouth',23.75,9.72,2006),('ririe','splake',28.5,10.78,2006),('=Clearwater River','steelhead',44,30.13,1973),
('little-payette','tigermuskie',52.5,44.25,2013),('montpelier-res','tiger',27.25,9.13,2024),('oakley-res','walleye',34.5,17.88,2011),('pend-oreille','lakewhite',26,6.5,2010),('island-park-res','whitefish',22.5,5.9,1997),('=Snake River','whitesturgeon',0,394,1956),('cascade-lake','perch',16.25,3.22,2021),
('=Snake River','carp',38,34,2021),('dworshak','smallmouth',23.75,0,2022),('=Kootenai River','burbot',26.75,0,2026),('cascade-lake','bullhead',17,0,2026),('=Coeur d’Alene River','chinook',32.5,0,2023),('=Salmon River','chinook',41.5,0,2016),
('=Clearwater River','coho',31,0,2023),('bear-lake-id','cutthroat',28.5,0,2016),('pend-oreille','cutthroat',27,0,2026),('=Snake River','cutthroat',31,0,2020),('=Boise River','greensunfish',8,0,2022),('pend-oreille','lakewhite',24.5,0,2020),('pend-oreille','pike',49.75,0,2026),
('american-falls','rainbow',31.25,0,2020),('henrys-lake','cutbow',36,0,2022),('pend-oreille','rainbow',36.5,0,2019),('=Clearwater River','steelhead',41,0,2023),('cascade-lake','tigermuskie',40,0,2017),('henrys-lake','brook',22,0,2016),('=Bear River','brown',31,0,2026),
('pend-oreille','bull',39,0,2021),('payette-lake','laker',44,0,2026),('salmon-falls-res','walleye',33.5,0,2026),('=Salmon River','whitefish',21.5,0,2022),('cj-strike','whitesturgeon',124,0,2022),('cascade-lake','perch',17,0,2018),('american-falls','carp',38,0,2022)]
R['WY']=[
('boysen-res','crappie',15.38,2.46,2012),('green-river-lakes','brook',24.5,9.69,1976),('flaming-gorge','brown',34.25,25.81,1982),('pilot-butte','burbot',44,19.25,1965),('flaming-gorge','channelcat',39,28.52,2017),('pilot-butte','carp',35.4,34.94,2005),
('keyhole-res','drum',34,22.58,2018),('cook-lakes','golden',28,11.25,1948),('flaming-gorge','kokanee',25.25,6.31,2015),('flaming-gorge','laker',48,50,1995),('jackson-lake','laker',45,50,1983),('kleenburn','largemouth',24.5,11.51,2018),
('=Snake River','whitefish',21,4.25,1977),('keyhole-res','pike',47,27.25,2004),('burnt-lake','rainbow',35.5,23,1969),('boysen-res','sauger',26.5,7.5,2007),('bighorn-lake','sturgeon',44,10.26,2014),('flaming-gorge','smallmouth',21,5.94,2003),
('grayrocks','tigermuskie',49,29.37,1992),('=Hams Fork River','tiger',31.2,14.95,2025),('boysen-res','walleye',34,17.42,1991),('glendo-res','crappie',16.25,2.45,2009),('boysen-res','perch',15.25,2.28,2015),('np-torrington','stonecat',10.1,.35,2012),('meadow-lake','grayling',19.63,2.36,1983)]
R['MT']=[
('marias','brown',37,32.42,2021),('kootenai-mt','rainbow',38.62,33.1,1997),('two-medicine-lower','brook',0,9.06,1940),('flathead-lake','laker',42.5,42.69,2004),('hauser-lake-mt','kokanee',26.8,7.85,2003),('hauser-lake-mt','whitefish',23,5.11,2007),
('flathead-lake','lakewhite',27,10.46,2006),('holter-lake','walleye',32.25,18.02,2021),('tongue-river-res','pike',0,37.5,1972),('fort-peck','smallmouth',22.4,8.40,2024),('lake-elmo','largemouth',22.5,9.58,2009),('deadmans-basin','tigermuskie',50,38.75,2012),
('missouri-fort-peck','burbot',39,17.08,1989),('castle-rock','channelcat',38.25,35.18,2019),('fort-peck','chinook',38,32.65,2024),('fort-peck','coho',25.5,4.88,1973),('ashley-lake','cutbow',35.75,30.25,1982),('fort-peck','sauger',28.2,8.81,1994),('fort-peck','saugeye',0,15.66,1995),
('tongue-river-res','crappie',17.7,3.45,2026),('=Kootenai River','whitesturgeon',75,96,1968),('missouri-breaks','paddlefish',0,142.5,1973)]
# waters that aren't full guides: (state, name of the small lake, ...)
SMALL=[('CO','Kelly Lake','golden',0,3.75,1979),('MT','Cave Lake','golden',23.5,5.43,2000),('MT','Washtub Lake','grayling',20,3.63,2003),('MT','Red Eagle Lake','cutthroat',0,16,1955),('MT','Lower Stillwater Lake','perch',14.38,2.39,2006),('MT','Bear Lake','tiger',20.6,4.04,1997),
('ID','Nez Perce Lake','grayling',18.13,2.44,1992),('ID','White Sand Lake','golden',0,5.13,1958),('ID','Pass Lake','golden',21.3,0,2020),('ID','Fishpole Lake','grayling',16.7,0,2026),('ID','Cave Lake','largemouth',25,0,2019),('ID','Cave Lake','bluegill',11.5,0,2016),('ID','Anderson Lake','largemouth',0,10.94,1948),('ID','Chase Lake','pumpkinseed',9.5,.93,2023),('ID','Caldwell Rotary Pond','channelcat',37.5,0,2024),('ID','Lehman Pond','tiger',26,0,2023),
('UT','Marsh Lake','golden',16.5,0,2020),('UT','Big Dog Lake','grayling',17.25,1.75,1998),('UT','Ledge Lake','grayling',19.5,0,2018),('UT','Solitaire Lake','cutthroat',27,0,2021)]
# Colorado survey sheets that give the biggest fish in a sentence, not a table: (water, species, inches, pounds, year)
COSV=[('lake-granby','laker',38.6,23.9,2020),('green-mountain-res','laker',38,24.5,2013),('williams-fork-res','laker',39,36,2013),('lathrop-martin','tigermuskie',44.5,21.75,2020),('lathrop-martin','walleye',28,10.34,2020),('lathrop-martin','rainbow',27.1,8.24,2020),
('meadow-creek-res','tiger',20.3,3.3,2020),('joe-wright-res','tiger',26.7,0,2021),('joe-wright-res','tigermuskie',28,0,2021),('colorado-gm-upper','rainbow',22,0,2018),('ark-pueblo','brown',26,0,2019),('ark-pueblo','rainbow',24,0,2019),
('chatfield-res','walleye',30,11.4,2025),('chatfield-res','smallmouth',17,0,2025),('chatfield-res','rainbow',20,0,2025),('cherry-creek-res','walleye',28,8.6,2025),('cherry-creek-res','largemouth',19,0,2025),('aurora-res','walleye',26,8,2025),
('bear-creek-lake','saugeye',30,0,2025),('barr-lake','walleye',26,0,2025),('horsetooth-res','smallmouth',16,0,2022),('queens-res','saugeye',24,0,2020),('north-delaney','brown',25,8,2021)]
