# Utah rules, reworded from the 2027 Utah Fishing Guidebook (read 2026-12-22) and the 2026 Ute Indian Tribe proclamation.
S='https://wildlife.utah.gov/guidebooks/fishing_guidebook_2027.pdf'; UTE='https://utetribe.com/wp-content/uploads/2026/03/2026FishingProclamation.pdf'
AREAS={
 'state':dict(name='Utah statewide',src=S,rules=['Trout, kokanee and grayling: 4 a day in total.','No keeping kokanee anywhere from September 10 through November 30.','Whitefish: 10 a day. Yellow perch: 50. Bluegill and green sunfish: 50 combined. Crappie: 50.','Bass: 6 a day. Walleye: 10, only 1 over 24 inches. Channel catfish: 8. Wipers: 3.','Northern pike: 20, only 1 over 36 inches. Tiger muskie: 1, and it must be over 40 inches.','Burbot must be killed, never released. Fourteen native species and roundtail chub must be let go.','Community ponds: 2 fish a day of any kind.','Most waters are open all year, day and night.','Ice holes can be up to 12 inches wide unless the water has its own rule.']),
 'res':dict(name='Ute Indian Tribe land',src=UTE,rules=['Trout: 8 a day combined, only 1 cutthroat. Kokanee: 10.','Walleye: 4. Bass: 8 combined. Bluegill and green sunfish: 10 combined. Perch: 15. Channel catfish: 24.','No limit on northern pike.','One rod per person.','Suckers, chubs and pikeminnow must be let go.','No live or frozen fish for bait, and no corn.']),
}
SRC={'main':S,'res':UTE}
def g(w,a,*r): return dict(water=w,area=a,regs=list(r))
FL='Flies and lures only.'; JUL='Closed January 1 until 6 a.m. on the second Saturday of July.'; CUTC='Release every cutthroat and any trout with cutthroat markings.'; SLOT='Release all cutthroat and tiger trout from 15 to 22 inches. You may keep up to 2 under 15 inches and 1 over 22 inches as part of your 4 trout.'
NAT='Endangered fish live here. If you catch one, let it go at once.'; KILL='Kill any burbot, pike, smallmouth or walleye you catch. There is no limit.'
GR=[g('Green River','Flaming Gorge Dam to the Colorado line, including Gorge Creek',FL,'3 trout a day: up to 2 under 15 inches and 1 over 22 inches.','Release all trout from 15 to 22 inches.',KILL,'No fishing from a motorized boat.')]
WNT=[g('Weber River','Great Salt Lake up to Echo Dam','Release every cutthroat.')]
REGS={
 'middle-provo':[g('Provo River','Jordanelle Dam to Legacy Bridge in Midway',FL,'2 trout a day, both under 15 inches.'),g('Provo River','Legacy Bridge to Deer Creek Reservoir','Statewide rules, bait allowed.')],
 'lower-provo':[g('Provo River','Deer Creek Dam to Olmstead Diversion',FL,'2 trout a day, both under 15 inches.')],
 'provo-city':[g('Provo River','I-15 to Lakeview Parkway Bridge','Release all suckers. No keeping walleye March 1 until 6 a.m. on the first Saturday of May.','Kill any northern pike.')],
 'provo-victory':[g('Provo River','Jordanelle Reservoir up to the North and South Fork junction',FL,'2 brown trout a day, both under 15 inches.','Release all rainbows, cutthroat and hybrids.')],
 'upper-provo':[g('Provo River','Below the North and South Fork junction',FL,'2 brown trout a day, both under 15 inches. Release all rainbows, cutthroat and hybrids.')],
 'weber-rockport-echo':[g('Weber River','I-80 bridge above Echo (near exit 164) to the I-80 bridge near Wanship (near exit 156)',FL,'2 trout a day.')],
 'weber-echo-morgan':WNT,'weber-morgan-gateway':WNT,
 'lost-creek':[g('Lost Creek','A quarter mile above Lost Creek Reservoir to the headwaters',FL,'Release every fish.')],
 'ogden-lower':[g('Ogden River','Pineview Dam to the first bridge, about half a mile','Closed all year.')],
 'spanish-fork-r':[g('Utah Lake tributaries','West of I-15','Release all suckers. No keeping walleye March 1 until 6 a.m. on the first Saturday of May. Kill any northern pike.')],
 'hobble-creek':[g('Utah Lake tributaries','West of I-15','Release all suckers. No keeping walleye March 1 until 6 a.m. on the first Saturday of May. Kill any northern pike.')],
 'american-fork':[g('Utah Lake tributaries','West of I-15','Release all suckers. Kill any northern pike.')],
 'logan-river':[g('Logan River','Card Canyon Bridge to Red Banks Campground, with side streams',FL,'2 trout and whitefish a day combined.'),g('Logan River','Red Banks Campground to Idaho, with side streams',JUL,'2 trout and whitefish a day combined.')],
 'blacksmith-fork':[g('Blacksmith Fork','Canyon mouth to the headwaters','Only 1 trout over 15 inches.','Up to 4 extra brown trout, for 8 trout in all.')],
 'left-hand-fork':[g('Blacksmith Fork','Canyon mouth to the headwaters','Only 1 trout over 15 inches.','Up to 4 extra brown trout, for 8 trout in all.')],
 'little-bear':[g('East Fork Little Bear','Porcupine Dam down to the second road crossing on SR-165',FL,'2 trout or salmon a day.'),g('East Fork Little Bear','Above Porcupine Reservoir','Closed August 15 until 6 a.m. on the last Saturday of September.')],
 'bear-cache':[g('Bear River','Cutler Reservoir up to Highway 218','Channel catfish: 4 a day.')],
 'south-fork-ogden':[g('South Fork Ogden','Forks above Causey Reservoir','Closed August 15 until 6 a.m. on the last Saturday of September.')],
 'sheep-creek-ut':[g('Sheep Creek','Flaming Gorge up to the forest boundary','Closed August 15 until 6 a.m. on the last Saturday of November.')],
 'west-fork-duchesne':[g('West Fork Duchesne','Wolf Creek to the headwaters',FL,'Closed May 15 until 6 a.m. on the second Saturday of July.','Only 2 of your 4 trout may be cutthroat.')],
 'ashley-creek':[g('Ashley Creek','Thornburg diversion up to the water plant at the gorge',FL,'2 trout a day.')],
 'green-a':GR,'green-b':GR,'green-c':GR,'green-ouray':[g('Green River','Flaming Gorge Dam to the Colorado River','No limit on channel catfish.',KILL,NAT)],
 'jones-hole':[g('Jones Hole Creek','',FL)],
 'duchesne-lower':[g('Duchesne River','Below the Knight Diversion','No limit on channel catfish.',KILL)],
 'strawberry-upper':[g('Strawberry River','Red Creek near the Pinnacles up to Soldier Creek Dam',FL,'No camping on state wildlife land.')],
 'currant-creek':[g('Currant Creek','Water Hollow up to the headwaters',FL)],
 'lower-fish-creek':[g('Lower Fish Creek','Railroad bridge a mile below Scofield Dam to the White River',FL)],
 'upper-fish-creek':[g('Scofield Reservoir tributaries','',JUL)],
 'huntington-right':[g('Right Fork Huntington Creek','Flood and Engineers canyons up to Electric Lake Dam','Flies only.','2 trout a day.')],
 'huntington-left':[g('Left Fork Huntington Creek','Above the campground, with side streams',FL)],
 'price-river':[g('Price River','Below Farnham Dam near Wellington','No limit on channel catfish. Kill any pike, smallmouth or walleye.')],
 'um-creek':[g('UM Creek','Above Forsyth Reservoir',FL)],
 'boulder-creek-ut':[g('East Fork Boulder Creek','West Fork junction to the headwaters','No limit on brook trout.')],
 'otter-creek-ut':[g('Otter Creek','Otter Creek Reservoir up to the Angle Diversion',JUL)],
 'east-fork-sevier-black':[g('East Fork Sevier','BLM boundary 4 miles south of Antimony up to Deer Creek',FL)],
 'mammoth-creek':[g('Mammoth Creek','Canal diversion above the hatchery up 7.5 miles through Hatch Meadow',FL,'2 trout a day, from 10 to 15 inches. Release the rest.')],
 'panguitch-creek':[g('Panguitch Lake tributaries','Not this creek below the lake',JUL)],
 'beaver-minersville':[g('Minersville outlet','The 55-foot cement channel between the dam and the spillway pond','Closed all year.')],
 'sevier-yuba':[g('Sevier River','','Northern pike: 40 a day, only 2 over 36 inches.')],
 'colorado-moab':[g('Colorado River','Colorado line to the Hite bridge','No limit on channel catfish.',KILL,NAT)],
 'santa-clara':[g('Santa Clara River','','No limit on smallmouth bass.')],
}
FG=[g('Flaming Gorge Reservoir','','4 trout or kokanee a day, up to 3 of them kokanee.','No limit on lake trout 28 inches and under. Only 1 over 28 inches.','Bass: 3 a day. Catfish: 6. Kill every burbot.','Up to six lines through the ice. Put your name on each if you use more than two.','Linwood Bay is closed at night from October 15 until 6 a.m. on the second Saturday of December.')]
LREGS={
 'strawberry-ut':[g('Strawberry Reservoir','','4 trout or kokanee a day.','Cutthroat: release all from 15 to 22 inches. You may keep up to 2 under 15 inches and 1 over 22 inches.','Keep heads and tails on until you are home.')],
 'scofield':[g('Scofield Reservoir','',SLOT,'Keep heads and tails on until you are home.')],'panguitch-lake':[g('Panguitch Lake','',SLOT,'Keep heads and tails on until you are home.')],
 'deer-creek-ut':[g('Deer Creek Reservoir','','Kill any black bullhead.')],'jordanelle':[g('Jordanelle Reservoir','','Bass: 6 a day.')],
 'utah-lake':[g('Utah Lake','','Bass: 6 a day, only 1 over 12 inches.','Kill any northern pike. Release all suckers.')],
 'lost-creek-res':[g('Lost Creek Reservoir','','4 trout or kokanee a day: up to 3 under 15 inches and 1 over 22 inches.','Release all trout from 15 to 22 inches.','Keep heads and tails on until you are home.')],
 'pineview':[g('Pineview Reservoir','','Release every tiger muskie.','Crappie: 20 a day.','No whole fish for bait. Cut bait must be 1 inch or smaller.')],
 'causey':[g('Causey Reservoir','','8 kokanee a day on top of 4 trout.','Lake trout must be over 22 inches, and only 1 a day.','Up to six lines through the ice.')],
 'willard-bay':[g('Willard Bay','','Walleye: 6 a day over 18 inches, only 1 over 24 inches.','Crappie: 10. Yellow perch: 15.')],
 'mantua':[g('Mantua Reservoir','','Bluegill: 15 a day.','Kill any walleye.')],'little-dell':[g('Little Dell Reservoir','',FL,CUTC)],
 'currant-creek-res':[g('Currant Creek Reservoir tributaries','Streams only, not the lake',FL)],
 'bear-lake':[g('Bear Lake','','2 trout a day.','Cisco: 30 a day. You may use a dip net up to 18 inches wide.','Ice holes can be 18 inches wide, or any size for dip-netting cisco.','A Utah or Idaho license covers the whole lake.','No weighted treble hooks.')],
 'porcupine':[g('Porcupine Reservoir','','12 trout and kokanee a day, up to 4 of them rainbow, cutthroat or brown trout.','Wakeless speed only.','Up to six lines through the ice.')],
 'newton':[g('Newton Reservoir','','Tiger muskie: 1 over 40 inches.','No whole fish for bait. Cut bait must be 1 inch or smaller.')],
 'cutler':[g('Cutler Reservoir','','Channel catfish: 4 a day. Crappie: 15.')],'tony-grove':[g('Tony Grove Lake','','8 trout a day from August 15 through December 31.')],
 'little-creek-res':[g('Little Creek Reservoir','','8 trout a day from August 1 through October 31.')],
 'whitney-res':[g('Whitney Reservoir tributaries','Streams only, not the lake',JUL)],'stateline-res':[g('Stateline Reservoir','','8 kokanee a day on top of 4 trout.','Lake trout must be over 22 inches, and only 1 a day.')],
 'moon-lake':[g('Moon Lake','','Only 2 of your 4 trout may be splake.')],'grandaddy-lake':[g('Grandaddy Lake tributaries','Streams only, not the lake',JUL)],
 'sheep-creek-lake':[g('Sheep Creek Lake','',FL,'2 trout a day, and only 1 may be a cutthroat, over 22 inches.','Areas near the spawning trap close in spring. Watch for signs.')],
 'lake-canyon-lake':[g('Lake Canyon Lake','',FL,'2 trout a day, and only 1 may be a cutthroat, over 22 inches.','The inlet closes in spring. Watch for signs.')],
 'flaming-gorge-ut':FG,'starvation':[g('Starvation Reservoir','','Walleye: 20 a day under 15 inches and 1 over 20 inches. Release those from 15 to 20 inches.','Bluegill, green sunfish, crappie and perch: 10 combined.')],
 'red-fleet':[g('Red Fleet Reservoir','','Bluegill, green sunfish, crappie and perch: 50 combined, up to 20 crappie.')],
 'pelican-lake':[g('Pelican Lake','','No limit on bullhead. Kill any carp.','Up to six lines through the ice.')],'big-sand-wash':[g('Big Sand Wash Reservoir','','Walleye: 20 a day. Yellow perch: 10.')],
 'brough':[g('Brough Reservoir','','Dead yellow perch are allowed as bait here.')],'calder':[g('Calder Reservoir','',FL,'1 trout a day, over 22 inches.')],
 'joes-valley':[g('Joes Valley Reservoir','','Only 1 trout over 18 inches.')],
 'huntington-res':[g('Huntington (Mammoth) Reservoir','',CUTC),g('Tributaries','',FL,JUL)],'duck-fork':[g('Duck Fork Reservoir','',FL,'2 tiger trout a day.',CUTC)],
 'gooseberry-res':[g('Gooseberry tributaries','Streams only, not the lake',JUL)],'huntington-north':[g('Huntington North Reservoir','','Bass: 6 a day, only 1 over 12 inches.')],
 'yuba':[g('Yuba Reservoir','','Limits are double the statewide limits for every fish but tiger muskie.','Tiger muskie: 1 over 40 inches.')],
 'fish-lake-ut':[g('Fish Lake','','Only 1 trout or kokanee over 24 inches.','No limit on yellow perch.','Ice holes can be 18 inches wide.')],
 'manning-meadow':[g('Manning Meadow tributaries and spillway','Streams only, not the lake',JUL)],'barney-lake':[g('Barney Lake','','No fishing from a motorized boat.')],
 'oak-creek-res':[g('Oak Creek (Upper Bowns) Reservoir','','16 brook trout a day.')],'donkey-lake':[g('Donkey Lake','','8 brook trout a day.')],
 'pacer-lake':[g('Pacer Lake','','Closed December 1 until 6 a.m. on April 1.')],'mcgath-lake':[g('McGath Lake','','Closed December 1 until 6 a.m. on April 1.')],
 'navajo-lake':[g('Navajo Lake','','Only 1 trout or grayling over 22 inches.','Tiger muskie: 1 of any size.')],
 'kolob':[g('Kolob Reservoir','','2 trout a day, under 15 or over 22 inches. Release the rest.','Flies and lures only until 6 a.m. on the third Saturday of May, and again from the second Saturday of September.')],
 'minersville':[g('Minersville Reservoir','',FL,'1 trout a day, over 22 inches.')],'newcastle':[g('Newcastle Reservoir','','Wipers: 2 a day.')],
 'gunlock':[g('Gunlock Reservoir','','Crappie: 100 a day. Largemouth: 6 of any size.','Kill any smallmouth bass.')],'quail-creek':[g('Quail Creek Reservoir','','Largemouth: 6 a day of any size.','Kill any smallmouth bass.')],
 'sand-hollow':[g('Sand Hollow Reservoir','','Largemouth: 8 a day of any size.','Kill any smallmouth bass.')],
 'lake-powell-ut':[g('Lake Powell','','No limit on striped bass or walleye.','Smallmouth: 20 a day. Largemouth: 5. Crappie: 10. Channel catfish: 25.','Dead striped bass and shad may be used for bait.')],
 'bottle-hollow':[g('Bottle Hollow','','After the fall stocking, only 1 brown trout over 18 inches a day.','The inlet is closed. No alcohol.','Closed from 30 minutes after sunset to 30 minutes before sunrise.')],
 'cedarview':[g('Cedarview Reservoir','','Keep every rainbow, brook and tiger trout. No limit on them.','Only 1 cutthroat, over 22 inches.')],
}
def c(f,t,label,text,url=S,level='closed'): return {'from':f,'to':t,'level':level,'label':label,'text':text,'url':url}
SEAS={}
for i in ('pacer-lake','mcgath-lake'): SEAS[i]=[c('12-01','03-31','Closed for winter','Closed December 1 until 6 a.m. on April 1, a new rule for 2027.')]
SEAS['west-fork-duchesne']=[c('05-15','07-09','Closed for spawning','The West Fork above Wolf Creek is closed May 15 until 6 a.m. on the second Saturday of July.')]
SEAS['sheep-creek-ut']=[c('08-15','11-27','Closed for kokanee spawning','Closed from Flaming Gorge to the forest boundary August 15 until 6 a.m. on the last Saturday of November.')]
SEAS['upper-fish-creek']=[c('01-01','07-09','Closed until July','Streams into Scofield Reservoir are closed January 1 until 6 a.m. on the second Saturday of July.')]
SEAS['logan-river']=[c('01-01','07-09','Upper river closed until July','Above Red Banks Campground the river is closed January 1 until 6 a.m. on the second Saturday of July. The rest is open.',level='limited')]
SEAS['little-bear']=[c('08-15','09-25','Closed above Porcupine','Above Porcupine Reservoir the stream is closed August 15 until 6 a.m. on the last Saturday of September.',level='limited')]
HW=lambda f,t,txt:c(f,t,'Road usually closed by snow',txt,'https://www.udottraffic.utah.gov/','limited')
for i in ('mirror-lake-ut','trial-lake','washington-lake','lost-lake-uintas','wall-lake-ut','bear-uinta'): SEAS[i]=[HW('11-20','05-25','The Mirror Lake Highway (UT-150) usually closes from about late November to late May.')]
for i in ('kolob','manning-meadow','barney-lake','duck-fork','ferron-res','millers-flat','tony-grove'): SEAS[i]=[HW('12-01','05-15','The road in usually isn\u2019t plowed in winter.')]
