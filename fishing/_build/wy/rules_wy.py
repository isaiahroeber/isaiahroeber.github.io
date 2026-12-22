# Wyoming special rules, reworded from the WGFD 2027 regulations (eregulations.com/wyoming/fishing, read 2026-12-22),
# the Yellowstone 2026 regulations booklet, Grand Teton's fishing page and the 2026 Wind River tribal regulations.
EU='https://www.eregulations.com/wyoming/fishing/'
SRC={1:EU+'area-1-regulations',2:EU+'area-2-regulations',3:EU+'area-3-regulations',4:EU+'area-4-regulations',5:EU+'area-5-regulations',
 'state':EU+'statewide-regulations','lic':EU+'licenses-fees','ynp':'https://www.nps.gov/yell/planyourvisit/fishing.htm','grte':'https://www.nps.gov/grte/planyourvisit/fish.htm','res':'https://www.windriverfishandgame.com/'}
T12='The rest of the Area rules apply.'
AREAS={
 1:{'name':'Area 1 (Snake River drainage)','src':SRC[1],'rules':['Trout in streams: 3 a day, only 1 over 16 inches and only 1 cutthroat over 12 inches.','Trout in lakes: 6 a day.','Brook trout: 16 a day. Lake trout and splake: 6 a day, only 1 over 24 inches. Whitefish: 25.','No live baitfish.']},
 2:{'name':'Area 2 (Wind, Bighorn, Shoshone and Clarks Fork drainages)','src':SRC[2],'rules':['Trout in streams: 3 a day, only 1 over 16 inches. In lakes: 6 a day.','Brook trout: 16 a day. Lake trout and splake: 6 a day, only 1 over 24 inches.','Walleye and sauger: 6 a day together, up to 3 sauger. Ling: 3. Channel catfish: 6. Bass: 10. Crappie: 15.','Live baitfish are banned on most waters.']},
 3:{'name':'Area 3 (Powder, Tongue, Belle Fourche and Cheyenne drainages)','src':SRC[3],'rules':['Trout: 6 a day from streams and lakes.','Brook trout: 16 a day. Lake trout and splake: 6 a day, only 1 over 24 inches.','Walleye: 6 a day. Bass: 6. Tiger muskie: 1, at least 36 inches.','Kill any northern pike you catch, except at Keyhole.','Live baitfish are banned on most waters.']},
 4:{'name':'Area 4 (Green, Little Snake and Bear drainages)','src':SRC[4],'rules':['Trout in streams: 3 a day, only 1 over 16 inches. In lakes: 6 a day.','Brook trout: 16 a day. Lake trout and splake: 6 a day, only 1 over 24 inches.','Ling, northern pike, walleye and yellow perch must be killed when caught.','No live baitfish.']},
 5:{'name':'Area 5 (North Platte, Sweetwater and South Platte drainages)','src':SRC[5],'rules':['Trout in streams: 3 a day, only 1 over 16 inches. In lakes: 6 a day.','Brook trout: 6 a day in lakes, 16 in streams. Lake trout and splake: 6 a day, only 1 over 24 inches.','Walleye: 6 a day. Bass: 6. Tiger muskie: 1, at least 36 inches.','Live baitfish are banned on most waters.']},
 'ynp':{'name':'Yellowstone National Park','src':SRC['ynp'],'rules':['Park fishing permit required at 16 and up: $40 for 3 days, $55 for 7 days, $75 for the season. State licenses are not valid.','Most waters open from the Saturday of Memorial Day weekend through October 31, sunrise to sunset.','Artificial flies and lures only, barbless and lead-free. No bait. No felt soles.','Release every cutthroat, grayling and mountain whitefish.']},
 'res':{'name':'Wind River Indian Reservation','src':SRC['res'],'rules':['Tribal permit plus a $20 recreation stamp. In 2026 a day permit was $35 for Wyoming residents and $40 for others.','Trout: 5 a day, only 1 of 20 inches or more. No limit on brook trout 10 inches and under.','Ling: 2 a day. Walleye: 4. Sauger: 2.','Any water not listed as open is closed to non-members. Dates are set each year, so call Tribal Fish and Game first.']}}
FLY='Artificial flies and lures only.'; NOGAS='No gas or other internal combustion motors.'; HP15='Motors over 15 horsepower are not allowed.'; NOPWC='No personal watercraft.'
CUTW='Release all cutthroat from November 1 through March 31.'
def g(w,a,*r): return {'water':w,'area':a,'regs':list(r)}
NFA=g('North Platte River','Colorado line to the Saratoga Inn Bridge',FLY,'No motorized boats.')
WALL=g('North Platte drainage','Colorado line to Dave Johnston Power Plant Dam','Walleye: 12 a day, no more than 6 over 14 inches.')
TROPHY=['One trout a day, and it must be at least 20 inches. Release the rest.','Flies and lures only, with single-point barbless hooks.','No pegged beads or other pegged attractors.']
REGS={
 'snake-flagg':[g('Snake River','Yellowstone boundary to Jackson Lake',CUTW)],
 'snake-dam':[g('Snake River','First 150 feet below Jackson Lake Dam to 1,000 feet','6 trout a day, up to 3 cutthroat, only 1 cutthroat over 12 inches.'),g('Snake River','1,000 feet below the dam to Wilson Bridge',FLY,CUTW)],
 'snake-moose':[g('Snake River','1,000 feet below Jackson Lake Dam to Wilson Bridge',FLY,CUTW),g('Snake River','Moran to Moose (Grand Teton National Park)','Closed to fishing December 15 through March 31.')],
 'snake-wilson':[g('Snake River','Upstream of Wilson Bridge',FLY,CUTW),g('Snake River','Below Wilson Bridge',CUTW,'Motors are limited to one of 115 horsepower or less, South Park Bridge to West Table, from the day after Labor Day through March 31.')],
 'snake-canyon':[g('Snake River','Wilson Bridge to Palisades Reservoir',CUTW)],
 'flat-creek-refuge':[g('Flat Creek','McBride Bridge to the closure sign','Closed to fishing November 1 through July 31.','Artificial flies only, daylight hours only.','Release cutthroat under 20 inches. Only 1 cutthroat may be kept.'),g('Flat Creek','Closure sign to the west refuge boundary','Closed all year.')],
 'gros-ventre':[g('Gros Ventre River','National Elk Refuge east boundary to the US 26/89/191 bridge','Closed to fishing December 1 through March 31.')],
 'buffalo-fork':[g('Buffalo Fork','East park boundary to the Snake River (Grand Teton)','Closed to fishing December 15 through March 31.')],
 'greys-river':[g('Greys River','Corral Creek to Murphy Creek Bridge',FLY)],
 'salt-river':[g('Salt River drainage','Above the Upper Narrows Bridge (WY 238)','Release all trout from November 1 through December 31; flies and lures only in that period.'),g('Salt River','A quarter mile below the WY 238 bridge to the Diversion (Murray) access',FLY)],
 'green-warren':[], 'green-daniel':[g('Green River','Warren Bridge to Swain\u2019s (Wood\u2019s) Bridge',FLY)],
 'new-fork-upper':[g('New Fork River','Above New Fork Lakes','Closed to fishing September 1 through April 30.')],
 'new-fork-lower':[g('New Fork River','Mesa Road Bridge to the East Fork',FLY)],
 'green-fontenelle':[g('Green River','Fontenelle Dam to the cable crossing at Weeping Rocks, about 1 mile','Closed to fishing October 1 through December 31.'),g('Green River','County Road 8 Bridge to the Big Sandy River',FLY,'One trout a day, and it must be at least 20 inches.')],
 'hams-fork-upper':[g('Hams Fork','Viva Naughton Reservoir to Kemmerer City Reservoir',FLY)],
 'smiths-fork':[g('Bear River drainage streams','All','6 trout a day, up to 3 cutthroat, only 1 cutthroat over 16 inches.'),g('Smiths Fork drainage','Above and including Hobble Creek',FLY)],
 'thomas-fork':[g('Thomas Fork (Salt Creek) drainage','Above the Idaho line',FLY),g('Bear River drainage streams','All','6 trout a day, up to 3 cutthroat, only 1 cutthroat over 16 inches.')],
 'bear-river-evanston':[g('Bear River drainage streams','All','6 trout a day, up to 3 cutthroat, only 1 cutthroat over 16 inches.')],
 'east-fork-wind':[g('East Fork Wind River drainage','Including Bear Creek and Wiggins Fork',FLY,'Release all cutthroat.')],
 'wiggins-fork':[g('East Fork Wind River drainage','Including Bear Creek and Wiggins Fork',FLY,'Release all cutthroat.')],
 'popo-agie-middle':[g('Middle Fork Popo Agie','The Rise to the Sinks Canyon Road bridge','Closed all year.')],
 'wind-river-canyon':[g('Wind River Canyon','West bank','Closed all year. Fish only from the east bank, with a tribal permit.')],
 'wind-reservation':[g('Wind River','Reservation, outside the canyon','Open to permit holders April 1 through September 30.')],
 'north-fork-shoshone':[g('North Fork Shoshone','Newton Creek to Gibbs Bridge, including Newton Creek','Closed to fishing April 15 through June 30.'),g('North Fork Shoshone drainage','Above Gibbs Bridge','2 trout a day.','Kill any walleye you catch.')],
 'south-fork-shoshone':[],
 'clarks-fork-lower':[g('Clarks Fork','Montana line to the Shoshone National Forest boundary at the canyon mouth',FLY)],
 'shell-creek':[g('Shell Creek drainage','Streams','6 trout a day.')],
 'north-tongue':[g('North Tongue drainage','Above Forest Road 15 (Burgess Road)',FLY,'Release all trout.')],
 'middle-fork-powder':[g('Middle Fork Powder River','Bachaus Creek to Bar C Road','3 trout a day, only 1 over 16 inches.')],
 'sand-creek':[g('Sand Creek','National forest boundary through Ranch A',FLY)],
 'np-northgate':[NFA,WALL],'np-saratoga':[NFA,WALL],'np-pick-bridge':[WALL],
 'miracle-mile':[g('North Platte River','Kortes Dam to Pathfinder Reservoir','Single-point barbless hooks only.'),g('North Platte River','Kortes Dam to the Seminoe Road bridge','No boats of any kind.'),WALL],
 'fremont-canyon':[g('North Platte River','0.8 mile below Pathfinder Dam to Alcova Reservoir',*TROPHY),WALL],
 'grey-reef':[g('North Platte River','Gray Reef Dam to the WY 220 bridge',*TROPHY),g('North Platte River','Between the posted cable crossings, starting about 700 yards below Gray Reef Dam','Closed to fishing April 1 through May 15.'),g('North Platte River','Ledge Creek to S Gulch, about 1.2 miles','Closed to fishing April 1 through May 15.'),WALL],
 'np-casper':[WALL],
 'np-glenrock':[g('North Platte River','Dave Johnston access area to the power plant','No boats of any kind.'),WALL],
 'np-douglas':[g('North Platte River','WY 319 bridge near Orin to Glendo Reservoir','Walleye must be at least 15 inches.')],
 'np-guernsey':[g('North Platte River','Glendo Dam to the power plant','No motorized boats.')],
 'encampment-lower':[g('Encampment River','WY 230 at Riverside to the North Platte',FLY)],
 # Yellowstone
 'firehole':[g('Firehole River','Whole river','Open May 1 through October 31. Fly fishing only.','Release all rainbows and browns. Up to 5 brook trout may be kept.'),g('Firehole River','Half a mile above Old Faithful to the Biscuit Basin bridge, and 200 yards either side of the Midway footbridge','Closed all year.')],
 'madison-ynp':[g('Madison River','Madison Junction to the state line','Open May 1 through October 31. Fly fishing only.','Release all rainbows, browns and whitefish. Up to 5 brook trout may be kept.'),g('Madison River','250 yards up from Seven Mile Bridge','Closed all year.')],
 'gibbon':[g('Gibbon River','Below the Norris Campground bridge','Open May 1 through October 31.'),g('Gibbon River','Below Gibbon Falls','Fly fishing only. Release all rainbows and browns.')],
 'yellowstone-canyon-lake':[g('Yellowstone River','Lake outlet to the falls','Opens July 1.'),g('Yellowstone River','A quarter mile above to 1 mile below Fishing Bridge; 100 yards either side of LeHardys Rapids; Sulphur Cauldron to Alum Creek; and below Chittenden Bridge through the Grand Canyon','Closed all year.')],
 'yellowstone-black-canyon':[g('Yellowstone River','Lower Falls to above Knowles Falls','Rainbow, brook and hybrid trout must be killed. Release all cutthroat.')],
 'lamar':[g('Lamar drainage','Including Slough and Soda Butte creeks','Rainbow, brook and clearly hybrid trout must be killed. Release all cutthroat.')],
 'slough-creek':[g('Lamar drainage','Including Slough and Soda Butte creeks','Rainbow, brook and clearly hybrid trout must be killed. Release all cutthroat.')],
 'soda-butte':[g('Lamar drainage','Including Slough and Soda Butte creeks','Rainbow, brook and clearly hybrid trout must be killed. Release all cutthroat.')],
 'gardner':[g('Gardner River','Osprey Falls to the Yellowstone','Open all year.')],
 'lewis-river':[g('Lewis River','Above Lewis Falls, including the lakes','Keep up to 5 brook, brown or lake trout combined, only 1 of them a brown.')],
}
for k_ in ['nowood','paintrock-creek','medicine-lodge','tensleep-creek']: REGS[k_]=[g('Nowood River drainage','Streams, including Paintrock and Tensleep creeks','6 trout a day.')]
for k_ in ['shoshone-cody','shoshone-willwood','shoshone-lovell']: REGS[k_]=[g('Shoshone River drainage','Buffalo Bill Dam to Bighorn Lake','6 trout a day, only 1 over 16 inches.')]
GT=g('Grand Teton lakes','','6 trout a day, up to 3 cutthroat, only 1 cutthroat over 12 inches.')
FLAM=g('Flaming Gorge Reservoir','','4 trout a day, up to 3 of them kokanee.','No limit on lake trout 28 inches and under. Only 1 over 28 inches.','Release kokanee from September 10 through November 30.','Release all smallmouth bass. No gaffs.')
LEW=[g('Lewis and Shoshone lakes','','Keep up to 5 brook, brown or lake trout combined, only 1 of them a brown.')]
LREGS={
 'yellowstone-lake':[g('Yellowstone Lake','','Every lake trout must be killed. Release all cutthroat.'),g('Yellowstone Lake','Within 100 yards of a stream mouth','Opens July 15.'),g('Yellowstone Lake','West Thumb to Little Thumb Creek, and the Bridge Bay and Grant Village marinas','Closed all year.')],
 'lewis-lake':LEW,'shoshone-lake-ynp':LEW,'heart-lake':[g('Heart Lake','','Opens July 1. Release all cutthroat.')],'grebe-lake':[g('Grebe Lake','','Release all grayling and cutthroat.')],
 'jackson-lake':[GT],'jenny-lake':[GT,g('Jenny Lake','','Motors over 10 horsepower are not allowed.')],'leigh-lake':[GT],'phelps-lake':[GT],'two-ocean-lake':[GT],
 'soda-lake-gv':[g('Soda Lake (Gros Ventre)','',FLY,'One trout a day, and it must be at least 20 inches.')],
 'halfmoon-lake':[g('Halfmoon Lake','','Lake trout: 2 a day, only 1 over 24 inches.')],'burnt-lake':[g('Burnt Lake','','Closed to fishing December 1 through April 30.')],'meadow-lake':[g('Meadow Lake','','Closed to fishing December 1 through April 30.')],
 'soda-lake-pinedale':[g('Soda Lake','North of Pinedale','One trout or brook trout a day.',NOPWC,'No gas motors May 1 through May 31.')],'new-fork-lakes':[g('New Fork Lakes','',NOPWC)],'green-river-lakes':[g('Green River Lakes','',NOPWC)],'middle-piney':[g('Middle Piney Lake','',NOGAS)],
 'north-piney':[g('North Piney Lake','Including tributaries upstream','Closed to fishing June 1 through July 15.',FLY,'1 cutthroat a day.')],
 'flaming-gorge':[FLAM],'viva-naughton':[g('Viva Naughton Reservoir','','6 trout a day, only 1 over 20 inches.','No fishing from the dam.')],'kemmerer-res':[g('Kemmerer City Reservoir','',FLY,'3 trout a day, only 1 over 16 inches.','No motorized boats.')],
 'jim-bridger-pond':[g('Jim Bridger Pond','','Ice fishing is prohibited.','No boats inside the pumphouse booms.',HP15)],'lake-alice':[g('Lake Alice','',FLY,'6 trout a day, only 2 cutthroat over 12 inches.',NOGAS)],'high-savery':[g('High Savery Reservoir','','6 trout a day, only 1 over 20 inches.')],
 'bass-lake':[g('Lake Cameahwait (Bass Lake)','','Largemouth: 2 a day, only 1 over 15 inches. Release all bass from 10 to 15 inches.')],'ocean-lake':[g('Ocean Lake','Within half a mile of the aeration system','Off limits to everyone from December 15 through March 10.')],
 'torrey-lake':[g('Torrey Lake','',NOPWC)],'ring-lake':[g('Ring Lake','',NOPWC)],'trail-lake':[g('Trail Lake','',NOPWC)],'wind-river-lake':[g('Wind River Lake','',NOGAS)],'louis-lake':[g('Louis Lake','',NOPWC)],'fiddlers-lake':[g('Fiddlers Lake','',NOGAS)],'frye-lake':[g('Frye Lake','',NOPWC)],'worthen-meadows':[g('Worthen Meadows Reservoir','',NOPWC)],
 'dinwoody-lakes':[g('Dinwoody Creek','Between the upper and lower lakes','Closed to fishing April 1 through May 15.')],
 'buffalo-bill':[g('Buffalo Bill Reservoir','West of a line between Rattlesnake and Sheep creeks, up to Gibbs Bridge','Closed to fishing April 1 through July 14.'),g('Buffalo Bill Reservoir','','6 trout a day, no more than 2 of them cutthroat, rainbow or hybrids.','Kill any walleye you catch.')],
 'east-newton':[g('East Newton Lake','','Release all trout and brook trout.',FLY,HP15)],'west-newton':[g('West Newton Lake','',HP15)],'beck-lake':[g('Beck Lake','',NOGAS)],'luce-res':[g('Luce Reservoir','','Release all trout.',FLY)],
 'bighorn-lake':[g('Bighorn Lake','Below the US 14A causeway','Trout: 5 a day. Bass: 10. Ling: 3. Channel catfish: 6. Walleye and sauger: 6, up to 3 sauger. Sturgeon: 2.')],'deaver-res':[g('Deaver Reservoir','','Walleye: 3 a day.',HP15)],'renner-res':[g('Renner Reservoir','','Largemouth: 6 a day, only 1 over 12 inches.',HP15)],'west-tensleep':[g('West Ten Sleep Lake','','No motorized boats.')],
 'healy-res':[g('Healy Reservoir','',HP15)],'muddy-guard':[g('Muddy Guard Reservoir No. 1','',FLY,'One trout a day, and it must be at least 20 inches.',HP15)],'tie-hack':[g('Tie Hack Reservoir','',NOGAS)],'sibley-lake':[g('Sibley Lake','',NOGAS)],'park-reservoir':[g('Park Reservoir','',HP15)],
 'keyhole-res':[g('Keyhole Reservoir','Keyhole State Park','Northern pike: 3 a day, each at least 30 inches.')],'cook-lake-bh':[g('Cook Lake','',NOGAS)],'gillette-lake':[g('Gillette Fishing Lake','',NOGAS)],'kleenburn':[g('Kleenburn Ponds','',NOGAS)],
 'seminoe-res':[WALL],'pathfinder-res':[WALL],'alcova-res':[WALL],'glendo-res':[g('Glendo Reservoir','','Walleye must be at least 15 inches.')],
 'grayrocks':[g('Grayrocks Reservoir','','Bass: 3 a day, only 1 over 12 inches.','The spillway area is closed all year.')],
 'diamond-lake':[g('Diamond Lake','','3 trout a day, only 1 over 20 inches.')],'upper-north-crow':[g('Upper North Crow Reservoir','',NOGAS)],'crystal-res-wy':[g('Crystal Reservoir','',HP15)],
 'absarraca':[g('Lake Absarraca','','Bass must be at least 15 inches.',NOGAS)],'hawk-springs':[g('Hawk Springs Reservoir','','No boats December 1 through February 15.')],'packers-lake':[g('Packers Lake','','Bass must be at least 15 inches.',HP15)],
 'turpin-res':[g('Turpin Reservoir','',HP15)],
}
for k_ in ['lake-marie','mirror-lake-sr','lewis-libby','brooklyn-lake','lookout-lake','gap-lakes','dipper-lake']: LREGS[k_]=[g('Medicine Bow National Forest lakes','',NOGAS)]
# ---- season calendar: whole-water closures and big access limits
def c(f,t,label,text,url,level='closed'): return {'from':f,'to':t,'level':level,'label':label,'text':text,'url':url}
YS=lambda f,t,txt:c(f,t,'Park season closed',txt,SRC['ynp'])
GEN='Most Yellowstone waters are open from the Saturday of Memorial Day weekend through October 31. The exact opening day changes each year.'
SEAS={}
for i in ['slough-creek','soda-butte','lamar','lewis-river','bechler','yellowstone-black-canyon','yellowstone-lake','lewis-lake','shoshone-lake-ynp','grebe-lake']: SEAS[i]=[YS('11-01','05-28',GEN)]
for i in ['firehole','madison-ynp','gibbon']: SEAS[i]=[YS('11-01','04-30','The Firehole, Madison and lower Gibbon are open May 1 through October 31.')]
SEAS['yellowstone-canyon-lake']=[YS('11-01','06-30','This stretch is open July 1 through October 31.')]
SEAS['heart-lake']=[YS('11-01','06-30','Heart Lake is open July 1 through October 31.')]
SEAS['flat-creek-refuge']=[c('11-01','07-31','Closed until August 1','Flat Creek on the National Elk Refuge is open only August 1 through October 31.',SRC[1])]
SEAS['snake-moose']=[c('12-15','03-31','Closed for winter','Grand Teton National Park closes the Snake from Moran to Moose from December 15 through March 31.',SRC['grte'])]
SEAS['burnt-lake']=[c('12-01','04-30','Closed for winter','Burnt Lake is closed to fishing December 1 through April 30.',SRC[4])]
SEAS['meadow-lake']=[c('12-01','04-30','Closed for winter','Meadow Lake is closed to fishing December 1 through April 30.',SRC[4])]
SEAS['north-piney']=[c('06-01','07-15','Closed for spawning','North Piney Lake is closed to fishing June 1 through July 15.',SRC[4])]
TR_=lambda f,t,txt:c(f,t,'Closed to non-members now',txt+' Dates are set each year by the tribes.',SRC['res'])
SEAS['wind-reservation']=[TR_('10-01','03-31','Open to permit holders April 1 through September 30.')]
SEAS['washakie-res']=[TR_('10-01','03-31','Open to permit holders April 1 through September 30.')]
SEAS['moccasin-lake']=[TR_('10-01','05-31','Open to permit holders June 1 through September 30.')]
for i in ['bull-lake','dinwoody-lakes']: SEAS[i]=[TR_('10-01','12-31','Open to permit holders January 1 through September 30.')]
WH='https://wgfd.wyo.gov/public-access'
for i in ['east-fork-wind']: SEAS[i]=[c('12-01','05-15','State habitat areas closed for winter','The Spence/Moriarty and Inberg/Roy habitat areas close in winter and spring to protect elk. Check WGFD for this year\u2019s dates.',WH,'limited')]
SEAS['soda-lake-pinedale']=[c('11-16','04-30','Habitat area usually closed','Soda Lake habitat area closes in winter and spring to protect elk. Check WGFD for this year\u2019s opening date.',WH,'limited')]
HWY=lambda f,t,txt:c(f,t,'Road usually closed by snow',txt,'https://www.wyoroad.info/','limited')
for i in ['lake-marie','mirror-lake-sr','lewis-libby','brooklyn-lake','lookout-lake','gap-lakes']: SEAS[i]=[HWY('11-15','05-25','WY 130 over the Snowy Range usually closes from about mid November to Memorial Day.')]
for i in ['beartooth-lake','island-lake-bt','lily-lake-bt','deep-lake-bt','granite-lake-bt']: SEAS[i]=[HWY('10-15','05-25','US 212, the Beartooth Highway, usually closes from about mid October to late May.')]
SEAS['clarks-fork-upper']=[HWY('11-15','05-01','Parts of US 212 along the upper river aren\u2019t plowed in winter.')]
