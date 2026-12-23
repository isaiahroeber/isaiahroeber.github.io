# Idaho rules, reworded from the 2025-2027 Idaho Fishing Seasons and Rules booklet (3rd edition, read 2026-12-22) and the 2026 Shoshone-Bannock permit list.
S='https://idfg.idaho.gov/sites/default/files/seasons-rules-fish-2025-2027.pdf'; SB='https://www.sbtribes.com/fish-wildlife/'; SHEL='https://idfg.idaho.gov/fish/steelhead/rules'
BULL='Bull trout: release every one.'; OPEN='Open all year unless this page says otherwise.'; STUR='Sturgeon: catch and release only. Keep them in the water. Barbless hook, sliding weight and lighter line to the weight.'; TM='Tiger muskie: 2, none under 40 inches.'; BK='Brook trout: 25 a day.'; WF='Whitefish: 25 a day.'; POS='You may hold up to 3 days\u2019 limit.'
OCEAN='No fishing for salmon or steelhead unless that season is open. You need a salmon or steelhead permit.'
AREAS={
 'state':dict(name='Idaho statewide',src=S,rules=['Limits change by region. These are the usual ones.','Most waters are open all year.','Trout: 6 a day in most of Idaho, but 2 in Clearwater Region rivers and streams.','Release cutthroat where you aren\u2019t sure. Many Idaho rivers don\u2019t let you keep them.',BULL,BK,STUR,OCEAN]),
 'ph':dict(name='Panhandle Region',src=S,rules=[OPEN,'Trout: 6 a day.',BK,BULL,'Kokanee: 15. Landlocked Chinook: 2, none under 24 inches. Burbot: 6. Whitefish: 25.','Bass: 6 combined. No limit on pike or walleye.',TM,'No fishing for sturgeon in the Kootenai River.',POS]),
 'cw':dict(name='Clearwater Region',src=S,rules=[OPEN,'Trout: 2 a day in rivers and streams, 6 in lakes.',BK,BULL,'Kokanee: 25. Whitefish: 25.','Bass: no limit in rivers and streams, 6 in lakes. No limit on walleye.',TM,STUR,OCEAN,POS]),
 'sw':dict(name='Southwest Region',src=S,rules=[OPEN,'Trout: 6 a day.',BK,BULL,'Kokanee: 6. Whitefish: 25.','Bass: 6 combined, none under 12 inches. No limit on walleye.',TM,STUR,POS]),
 'mv':dict(name='Magic Valley Region',src=S,rules=[OPEN,'Trout: 6 a day. In rivers and streams only 2 of them may be cutthroat.',BK,BULL,'Kokanee: 6. Walleye: 6. Whitefish: 25.','Bass: 6 combined, none under 12 inches.',TM,STUR,POS]),
 'se':dict(name='Southeast Region',src=S,rules=[OPEN,'Trout: 6 a day. In rivers and streams only 2 of them may be cutthroat.',BK,'Kokanee: 6. Whitefish: 25.','Bass: 6 combined, none under 14 inches.',TM,STUR,POS]),
 'us':dict(name='Upper Snake Region',src=S,rules=[OPEN,'Trout: 6 a day.',BK,BULL,'Kokanee: 15. Whitefish: 25. No limit on walleye.',TM,STUR,POS]),
 'sa':dict(name='Salmon Region',src=S,rules=[OPEN,'Trout: 6 a day.',BK,BULL,'Kokanee: 25. Whitefish: 25.',TM,STUR,OCEAN,POS]),
 'res':dict(name='Fort Hall Reservation (Shoshone-Bannock Tribes)',src=SB,rules=['You need a tribal permit. An Idaho license doesn\u2019t cover this water.','In 2026 permits cost $50 for a day, $70 for two days, $100 for a week and $250 for the season.','The 2026 season ran April 27 through October 31. Ask the tribes about 2027 dates before you go.','Ask for the tribal rules when you buy the permit. Limits and open waters differ from Idaho\u2019s.']),
}
SRC={'main':S,'res':SB}
def g(w,a,*r): return dict(water=w,area=a,regs=list(r))
NOB='No bait. Barbless hooks.'; CR='Release every trout.'; NC='6 trout a day. Release every cutthroat.'; N2='2 trout a day. Release every cutthroat.'; RED='6 trout a day. Release any with a red or orange slash under the jaw.'; MD='the Friday before Memorial Day'; ONE='One barbless hook per fly or lure. No bait.'
CLIP='6 trout a day, but only ones with a clipped adipose fin. Release every cutthroat.'
def sh(s,x='2 steelhead a day'): return g('Steelhead season',s,x+', clipped adipose fin only.','Release every wild steelhead (unclipped fin).','Barbless hooks. Steelhead permit required.')
STC='Spring season: January 1 through April 30, 2027'
CWS=g('Steelhead season',STC,'Catch and release only this season in the Clearwater basin.','Barbless hooks. Steelhead permit required.')
MF=[g('Middle Fork Salmon and all side streams','',CR,NOB,'No limit on bass.')]
SRT=g('Salmon River','',CLIP); SAS=sh(STC)
HFT='6 trout a day from Memorial Day weekend through November 30. Release every cutthroat.'; HFW='December 1 through '+MD+': release every trout except brook trout.'
SFK=[g('South Fork Snake','','Release every cutthroat.','Brown trout: 2 a day.','No limit on rainbows or hybrids. Idaho wants you to keep them.')]
SFT=g('South Fork side creeks (Burns, Palisades, Pine, Rainey)','','Closed June 1 through June 30.','Release every cutthroat.','No limit on rainbows or hybrids.')
TET=[g('Teton River','','Release every cutthroat.','No limit on rainbows or hybrids.')]
WD='Closed April 1 through '+MD+'.'; WR='December 1 through March 31: release every trout.'
WTR='December 1 through '+MD+': release every trout.'
MFR=[WTR,'Rest of the year: 6 trout a day. Release every cutthroat.']
REGS={
 'st-joe-upper':[g('St. Joe River','North Fork St. Joe (Avery) upstream',RED,NOB)],'st-joe-lower':[g('St. Joe River','Coeur d\u2019Alene Lake up to the North Fork',RED)],
 'nf-cda':[g('North Fork Coeur d\u2019Alene','Yellow Dog Creek upstream',RED,NOB),g('North Fork Coeur d\u2019Alene','Below Yellow Dog Creek',RED,'Bait allowed.')],
 'little-nf-cda':[g('Little North Fork','Laverne Creek upstream',RED,NOB),g('Little North Fork','Below Laverne Creek',RED,'Bait allowed.')],
 'cda-main':[g('Coeur d\u2019Alene River','Mouth to the forks',RED)],
 'kootenai-id':[g('Kootenai River','','2 trout a day. No rainbow or cutthroat under 16 inches.','It is illegal to fish for sturgeon here.'),g('Deep Creek and its side streams','','Release every rainbow December 1 through '+MD+'.')],
 'moyie':[g('Moyie River','','2 trout a day.')],
 'clark-fork-id':[g('Clark Fork River','',NC,'Release every rainbow December 1 through '+MD+'.','No limit on lake trout.')],
 'lightning-creek':[g('Clark Fork side streams and Pack River','',NC,'December 1 through '+MD+': release every rainbow, and no bait.','Closed within 100 yards of Grouse Creek Falls.')],
 'spokane-id':[g('Coeur d\u2019Alene Lake and its side streams','',NC)],
 'kelly-creek':[g('Kelly Creek and side streams','',CR,NOB)],'little-nf-clearwater':[g('Little North Fork Clearwater','','2 trout a day.')],
 'nf-clearwater':[g('North Fork Clearwater','Above Dworshak\u2019s flat water','2 trout a day from Memorial Day weekend through November 30. No cutthroat under 14 inches. No bait.','December 1 through '+MD+': release every trout. Maggots are the only bait allowed.','Barbless hooks.')],
 'nf-clearwater-ahsahka':[g('North Fork Clearwater','Mouth to Dworshak Dam',CLIP,'No boats or wading between the marked line above the mouth and the Ahsahka bridge.','No fishing from the hatchery bank.'),CWS],
 'clearwater-lower':[g('Clearwater River','Mouth to the Orofino bridge',CLIP,'No fishing within the markers at the tribal hatchery ladder near Cherry Lane.'),CWS],
 'clearwater-upper':[g('Clearwater River','Orofino bridge to the South and Middle Forks',CLIP,'No motors September 1 through April 30.'),CWS],
 'mf-clearwater':[g('Middle Fork Clearwater','','2 trout a day, none under 14 inches, from Memorial Day weekend through November 30.',WTR,'No motors September 1 through April 30.'),CWS],
 'sf-clearwater':[g('South Fork Clearwater','','Release every cutthroat.','One-point barbless hooks when fishing for steelhead or salmon.'),CWS],
 'lochsa':[g('Lochsa River','Mouth to the Wilderness Gateway bridge','2 trout a day, none under 14 inches, from Memorial Day weekend through November 30. No bait.','December 1 through '+MD+': release every trout. Maggots are the only bait allowed.','Barbless hooks.'),g('Lochsa River','Wilderness Gateway bridge upstream',CR,NOB)],
 'selway':[g('Selway River','Mouth to the Selway Falls cable car','2 trout a day, none under 14 inches, from Memorial Day weekend through November 30. No bait.','December 1 through '+MD+': release every trout. Maggots are the only bait allowed.','Barbless hooks.'),g('Selway River','Cable car to the Selway Falls bridge at Meadow Creek','Closed to fishing.')],
 'crooked-fork':[g('Crooked Fork','Mouth to Brushy Fork',CR,NOB)],
 'snake-hells-canyon':[sh('Spring season below Hells Canyon Dam: through April 30, 2027')],
 'salmon-stanley':[SRT,SAS],'salmon-challis':[SRT,SAS],'salmon-canyon':[SRT,SAS],'salmon-riggins':[SRT,SAS],
 'middle-fork-salmon':MF,'big-creek-mf':MF,'sf-salmon':[g('South Fork Salmon and side streams','',CR,NOB,'No limit on bass.')],
 'east-fork-salmon':[g('East Fork Salmon','',*MFR)],'yankee-fork':[g('Yankee Fork and West Fork','',*MFR),g('Dredge ponds','','Closed December 1 through '+MD+'.')],
 'lemhi':[g('Lemhi River','',*MFR)],'pahsimeroi':[g('Pahsimeroi River','',*MFR)],
 'panther-creek':[g('Salmon River side streams','Above the Middle Fork',WTR,'Rest of the year: 6 trout a day.')],'valley-creek':[g('Salmon River side streams','Above the Middle Fork',WTR,'Rest of the year: 6 trout a day.')],
 'little-salmon':[g('Little Salmon River','','No limit on bass.'),SAS],
 'sf-boise-tailwater':[g('South Fork Boise','Neal Bridge to Anderson Ranch Dam','Closed April 1 through '+MD+'.','Memorial Day weekend through November 30: 2 trout a day, none under 20 inches.',WR,ONE)],
 'sf-boise-upper':[g('South Fork Boise','Beaver Creek to Big Smoky Creek','2 trout a day, none under 14 inches.',ONE)],
 'mf-boise':[g('Middle Fork Boise','North Fork to Atlanta Dam','2 trout a day, none under 14 inches.',NOB)],
 'boise-city':[g('Boise River','Between the East and West Parkcenter bridges','2 trout a day, none under 14 inches.')],
 'owyhee-id':[g('Owyhee River and side streams','','Bass: 6 a day, any size.')],'jarbidge-bruneau':[g('Jarbidge River and side streams','','2 trout a day.')],
 'sf-payette':[g('South Fork Payette and side streams','','2 trout a day.')],
 'nf-payette':[g('North Fork Payette','Smylie Bridge to Payette Lake','Release every trout December 1 through '+MD+'.'),g('North Fork Payette','Above Payette Lake','Release every kokanee.')],
 'deadwood':[g('South Fork Payette side streams and Deadwood Reservoir side streams','','2 trout a day.')],
 'silver-creek-preserve':[g('Silver Creek','Highway 20 bridge west of Picabo up to Grove and Stalker creeks','Closed December 1 through '+MD+'.','Fly fishing only. Release every trout. One barbless hook per fly.','No boats or rafts. Float tubes are allowed.'),g('Kilpatrick Pond','','Same rules, but open Memorial Day weekend through March 31.')],
 'silver-creek-lower':[g('Silver Creek','Mouth up to the Highway 20 bridge west of Picabo','Open all year.','2 trout a day, none from 12 to 16 inches.','No motors.')],
 'big-wood-upper':[g('Big Wood River','Highway 75 bridge near milepost 122.2 to the bridge near 136.2',WD,'Open Memorial Day weekend through March 31. Release every trout.',ONE),g('Big Wood River','Above the milepost 136.2 bridge',WD,WR,'Rest of the year: 6 trout a day.')],
 'big-wood-lower':[g('Big Wood River','Glendale Road up to the Highway 75 bridge near milepost 122.2',WD,WR,'Rest of the year: 2 trout a day, none from 12 to 16 inches.'),g('Big Wood River','Hot Springs Landing to Glendale Road',WD,WR,'Rest of the year: 6 trout a day.')],
 'big-wood-magic':[g('Big Wood River','Richfield Canal Diversion to Magic Dam',WD,'6 trout a day the rest of the year.','No limit on bass.')],
 'little-wood':[g('Little Wood River','Taylor "Bear Tracks" Williams area near Highway 93','Fly fishing only. Release every trout. Barbless hooks.'),g('Little Wood River','Baugh Creek upstream','2 trout a day.')],
 'sf-boise-trail-creek':[g('Big Wood side streams','Above Magic Reservoir',WD,WR,'Rest of the year: 6 trout a day.')],
 'big-lost':[g('Big Lost River and side streams','','December 1 through '+MD+': release every trout except brook trout.','Release every whitefish, all year.')],'big-lost-upper':[g('Big Lost River and side streams','','December 1 through '+MD+': release every trout except brook trout.','Release every whitefish, all year.')],
 'snake-hagerman':[g('Snake River','Lower Salmon Falls Dam to Upper Salmon Falls Dam','Release every bass January 1 through June 30.','July 1 through December 31: 2 bass a day, none from 12 to 16 inches.')],
 'billingsley':[g('Billingsley Creek','Tupper Grade to Vader Grade','Closed December 1 through '+MD+'.','Fly fishing only. 6 trout a day.')],
 'box-canyon-hf':[g('Henrys Fork','Upper Harriman boundary to Island Park Dam','Release every trout except brook trout.',NOB)],
 'harriman-ranch':[g('Henrys Fork','Harriman State Park','Closed December 1 through June 14.','June 15 through November 30: fly fishing only, barbless hooks, release every trout.'),g('Golden Lake, Silver Lake and Thurmon Creek','','Closed to fishing.')],
 'hf-pinehaven-riverside':[g('Henrys Fork','Riverside Campground boundary to Harriman','Release every trout except brook trout.',NOB)],
 'hf-warm-river-ashton':[g('Henrys Fork','Highway 20 bridge to Riverside Campground',N2)],
 'hf-ashton-stanthony':[g('Henrys Fork','Vernon Bridge to Ashton Dam',HFW,'Rest of the year: 2 trout a day. Release every cutthroat.'),g('Henrys Fork','Below Vernon Bridge',N2)],'hf-lower':[g('Henrys Fork','South Fork confluence to Vernon Bridge',N2)],
 'henrys-lake-outlet':[g('Henrys Lake Outlet','',HFW,'Rest of the year: 6 trout a day, only 2 of them cutthroat and those over 16 inches.'),g('Henrys Fork','McCrea Bridge to Henrys Lake Outlet',HFW,'Rest of the year: 6 trout a day.'),g('Henrys Fork','Henrys Lake Outlet to Big Springs','Closed to fishing.')],
 'buffalo-river-id':[g('Henrys Fork side streams','',HFW,HFT)],'robinson-creek':[g('Henrys Fork side streams','',HFW,HFT)],
 'warm-river':[g('Warm River','',HFW,HFT),g('Warm River','Highway 47 bridge down about 350 yards to the next bridge','Closed to fishing.')],
 'fall-river-id':[g('Fall River and side streams','',N2)],'teton-upper':TET,'teton-canyon':TET,
 'bitch-creek':[g('Teton side creeks','','Closed June 1 through June 30.','Release every cutthroat.','No limit on rainbows or hybrids.')],
 'south-fork-upper':SFK,'south-fork-canyon':SFK,'south-fork-lower':SFK,'palisades-creek':[SFT],
 'snake-idaho-falls':[g('Snake River','Gem Lake Dam to Osgood Diversion','6 trout a day, only 2 of them cutthroat.'),g('Snake River','Osgood Diversion to the forks',N2)],
 'snake-blackfoot-af':[g('Snake River','American Falls Reservoir to Gem Lake Dam','6 trout a day, only 2 of them cutthroat.')],
 'little-lost':[g('Little Lost River and side streams','','2 trout a day.')],'camas-kilgore':[g('Beaver Creek and side streams','',NC)],
 'blackfoot-upper':[g('Blackfoot River','Above Blackfoot Reservoir, with side streams','Closed May 1 through June 30.',NC,'No bait.')],'blackfoot-lower':[g('Blackfoot River','Snake River to Blackfoot Dam',NC)],
 'portneuf-upper':[g('Portneuf River','Lava Hot Springs to Chesterfield Reservoir','December 1 through '+MD+': release every trout. No bait. Barbless hooks.','Rest of the year: 6 trout a day. Release every cutthroat.')],
 'bear-river-oneida':[g('Bear River','Utah line to Oneida Narrows Dam',N2,'Bass: 6 a day, any size.')],'bear-river-soda':[g('Bear River','Oneida Narrows Reservoir to Wyoming',NC)],'cub-river':[g('Bear River side streams','',NC)],
 'mccoy-creek':[g('McCoy Creek and side streams','',NC,'Release every kokanee.')],
}
CDA=g('Coeur d\u2019Alene Lake, the chain lakes and side streams','',NC,'Lake Creek is closed.'); E=lambda n:[g(n,'','Electric motors only.')]
HELL=g('Hells Canyon Reservoir','','Bass: 6 a day, any size.')
LREGS={
 'pend-oreille':[g('Lake Pend Oreille','','Release every cutthroat.','Rainbow trout: 2 a day, only 1 over 20 inches.','No limit on lake trout or pike. Idaho wants you to keep them.','Bass: 6 a day, only 2 largemouth, none of those under 16 inches.','No limit on the number of rods from a boat.','Granite, Gold and several other side creeks are closed.')],
 'coeur-dalene':[CDA],'chain-lakes-cda':[CDA,g('Anderson Lake','','Bass: 6 a day, only 2 largemouth, none of those under 16 inches.')],
 'hayden-lake':[g('Hayden Lake','','Bass: 6 a day, only 2 largemouth, none of those under 20 inches.','Crappie: 6 a day, none under 10 inches.')],
 'robinson-lake-id':E('Robinson Lake'),'round-lake-id':E('Round Lake'),'jewel-lake':E('Jewel Lake'),'mirror-lake-id':E('Mirror Lake'),'brush-lake':E('Brush Lake'),
 'roman-nose':[g('Roman Nose Lake #3','','Electric motors only.')],'glidden-lakes':[g('Lower Glidden Lake','','Electric motors only.')],
 'dworshak':[g('Dworshak Reservoir','','6 trout a day, only 2 of them cutthroat and those over 14 inches.')],
 'deer-creek-id':[g('Deer Creek Reservoir','','6 trout a day, only 2 of them tiger trout and those over 20 inches.')],'deyo':[g('Deyo Reservoir','','Bass: 2 a day, none under 16 inches.')],
 'mann-lake':[g('Mann Lake','','Electric motors only.','Bass: 2 a day, none under 16 inches.')],'moose-creek-res':E('Moose Creek Reservoir'),
 'brundage-res':[g('Brundage Reservoir and side streams','','2 trout a day, none over 14 inches.','No bait.')],'little-payette':[g('Little Payette Lake','','Bass: 2 a day, none under 20 inches.','Kokanee: 25 a day.')],
 'louie-lake':[g('Louie Lake','','2 trout a day, none under 20 inches.',NOB)],'brownlee':[],'oxbow':[g('Oxbow Reservoir','','Bass: 2 a day, none from 12 to 16 inches.')],'hells-canyon-res':[HELL],
 'lake-lowell':[g('Lake Lowell','','Release every bass January 1 through June 30.','July 1 through December 31: 2 bass a day, none from 12 to 16 inches.')],
 'cj-strike':[g('C.J. Strike Reservoir','','Bass: 6 a day, any size, only 1 over 16 inches.')],'ben-ross':[g('Ben Ross Reservoir','','Bass: 2 a day, none from 12 to 16 inches.')],
 'sage-hen':[g('Side streams','Not the lake','Closed December 1 through June 15.')],'deadwood-res':[g('Side streams','Not the lake','2 trout a day. Kokanee: 6 a day.')],
 'anderson-ranch':[g('Anderson Ranch Reservoir','','Kokanee: 15 a day.')],'magic-res':[g('Magic Reservoir','','No limit on bass.')],'baker-lake':[g('Baker Lake','','2 trout a day.')],
 'trinity-lakes':[g('Trinity Lakes','','No motors.')],'sublett':[g('Sublett Reservoir','','Closed December 1 through '+MD+'.','6 trout a day in season.')],
 'walcott':[g('Lake Walcott','Gifford Springs up to Eagle Rock','Bass: 2 a day, any size.','6 trout a day, only 2 of them cutthroat.')],
 'bruneau-dunes':[g('Bruneau Dunes','','Electric motors only.','Bass: 2 a day, none under 20 inches.')],
 'hagerman-wma':[g('Hagerman Wildlife Area ponds','','No motors.','Closed November 1 through the last day of February.')],
 'american-falls':[g('American Falls Reservoir','','Bass: 2 a day, any size.')],
 'bear-lake-id':[g('Bear Lake','','2 trout a day. Whitefish: 10. Cisco: 30.','Dip nets for cisco January 1 through February 15, up to 18 inches wide.','Closed within 300 yards of the St. Charles Creek mouth April 16 through June 30.','One line through the ice, or two with a two-pole permit.','An Idaho or Utah license covers the whole lake.')],
 'blackfoot-res':[g('Blackfoot Reservoir','',NC,'No limit on bass.')],'daniels':[g('Daniels Reservoir','','2 trout a day, none under 20 inches.',NOB,'One line through the ice.')],
 'deep-creek-res':[g('Deep Creek Reservoir','','6 trout a day, only 2 of them cutthroat.','No limit on bass.')],'glendale':[g('Glendale Reservoir','','Bass: 2 a day, none under 16 inches.')],
 'montpelier-res':[g('Montpelier Reservoir','','Electric motors only.','No limit on bass.')],'oneida':[g('Oneida Narrows Reservoir','','Walleye: 6 a day.','Bass: 6 a day, any size.')],
 'chesterfield':[g('Chesterfield Reservoir','','2 trout a day.')],'condie':[g('Condie Reservoir','','Bass: 2 a day, none under 20 inches.')],
 'henrys-lake':[g('Henrys Lake','','2 trout a day from Memorial Day weekend through February 14. Brook trout count toward the 2.','You must stop fishing once you keep your second trout.','February 15 through '+MD+': release every trout, brook trout included.','Closed inside the markers at Staley Springs and within 100 yards of Hatchery Creek.')],
 'horseshoe-lake-id':[g('Horseshoe Lake','','No motors.','2 trout a day.')],'mud-lake-id':[g('Mud Lake','West of the McKenzie Point markers','No boats or float tubes March 1 through July 15.')],
 'palisades-res-id':[g('Side streams','Not the lake','6 trout a day. Release every cutthroat.')],'ririe':[g('Ririe Reservoir','','No limit on walleye. Idaho wants you to keep them.')],
 'long-lake-id':[g('Long Lake','','2 trout a day, none under 20 inches.')],
 'redfish':[g('Redfish Lake','','Kokanee: release every one August 8 through December 31. Endangered sockeye spawn here.')],'pettit':[g('Pettit Lake','','Kokanee: release every one August 8 through December 31. Endangered sockeye use this lake.')],
 'stanley-lake':[g('Stanley Lake','','6 trout a day, only 2 of them lake trout.')],'williams-lake':[g('Lake Creek','Above the lake','Closed December 1 through June 30.')],
 'jimmy-smith':[g('Jimmy Smith Lake','','25 trout a day.')],'herd-lake':[g('Herd Lake','','25 trout a day.')],'wallace-lake':[g('Wallace Lake','','2 trout a day.')],
}
LREGS={k:v for k,v in LREGS.items() if v}
def c(f,t,label,text,url=S,level='closed'): return {'from':f,'to':t,'level':level,'label':label,'text':text,'url':url}
ME='05-28'; M_='the Friday before Memorial Day'
SEAS={
 'sf-boise-tailwater':[c('04-01',ME,'Closed for spawning','Closed April 1 through '+M_+' from Neal Bridge to Anderson Ranch Dam.'),c('12-01','03-31','Release every trout','Catch and release only December 1 through March 31.',level='limited')],
 'silver-creek-preserve':[c('12-01',ME,'Closed for winter','Closed December 1 through '+M_+'. Only Kilpatrick Pond stays open through March 31.')],
 'big-wood-upper':[c('04-01',ME,'Closed for spawning','Closed April 1 through '+M_+'.')],'big-wood-lower':[c('04-01',ME,'Closed for spawning','Closed April 1 through '+M_+'.')],'big-wood-magic':[c('04-01',ME,'Closed for spawning','Closed April 1 through '+M_+' above the Richfield Canal Diversion.')],
 'sf-boise-trail-creek':[c('04-01',ME,'Closed for spawning','Closed April 1 through '+M_+'.')],
 'harriman-ranch':[c('12-01','06-14','Closed until June 15','The Ranch is closed December 1 through June 14.')],
 'billingsley':[c('12-01',ME,'Fly water closed','From Tupper Grade to Vader Grade the creek is closed December 1 through '+M_+'.',level='limited')],
 'palisades-creek':[c('06-01','06-30','Closed for cutthroat spawning','Closed June 1 through June 30.')],'bitch-creek':[c('06-01','06-30','Closed for cutthroat spawning','Closed June 1 through June 30.')],
 'blackfoot-upper':[c('05-01','06-30','Closed for cutthroat spawning','Closed May 1 through June 30.')],
 'sublett':[c('12-01',ME,'Closed for winter','Closed December 1 through '+M_+'.')],'hagerman-wma':[c('11-01','02-28','Closed for waterfowl','Closed November 1 through the last day of February.')],
 'fort-hall-bottoms':[c('11-01','04-26','Closed to visitors','The 2026 permit season ran April 27 through October 31. Ask the tribes for 2027 dates.',SB)],
 'henrys-lake':[c('02-15',ME,'Release every trout','Catch and release only February 15 through '+M_+'.',level='limited')],
}
_sn=lambda f,t,txt:c(f,t,'Road usually closed by snow',txt,'https://511.idaho.gov/','limited')
for _i in ('brundage-res','trinity-lakes','sage-hen','deadwood-res','moose-creek-res','jimmy-smith','wallace-lake','roman-nose','horseshoe-lake-id'): SEAS[_i]=[_sn('11-20','05-31','The road in usually isn\u2019t plowed in winter.')]
