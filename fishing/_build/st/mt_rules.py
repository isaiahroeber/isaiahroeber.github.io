# Montana rules, reworded from the 2026 Montana Fishing Regulations (good March 1, 2026 through February 28, 2027) and the changes the
# commission adopted October 14, 2026 for 2027-2028. Read 2026-12-22.
S='https://fwp.mt.gov/binaries/content/assets/fwp/fish/regulations/2026-fishing-regulations-final-for-web.pdf'; CS='https://cskt.org/wp-content/uploads/2026/03/2026-2027_NonMembers_Pdf.pdf'; BF='https://fwp.mt.gov/aboutfwp/tribal-partnerships'; GN='https://www.nps.gov/glac/planyourvisit/fishing.htm'
BU_='Release every bull trout. It is illegal to fish for them except on a few waters with a special card.'; PS='Pallid sturgeon are endangered. Release them at once.'
AREAS={
 'w':dict(name='Western District',src=S,rules=['Rivers and streams are open from the third Saturday in May through November 30. Lakes are open all year.','Trout in rivers: 3 a day, only 1 over 14 inches.','Trout in lakes: 5 a day, only 1 over 22 inches.','Cutthroat: 3 a day. In rivers none may be over 12 inches.',BU_,'Brook trout: 20. Lake trout: 20. Kokanee: 20. Whitefish: 20.','Northern pike: 15. Smallmouth: 15. Yellow perch and crappie: no limit.','Largemouth: 5 a day, only 1 over 12 inches. From the third Saturday in May through June 30: 1 a day, over 22 inches.','Kill, keep and report any walleye, except in the Clark Fork below Thompson Falls Dam.','No live fish for bait. One line in rivers, two in lakes.']),
 'c':dict(name='Central District',src=S,rules=['Open all year unless this page says otherwise.','Trout in rivers: 3 a day, only 1 over 18 inches and only 1 cutthroat. Release every river grayling.','Trout in lakes: 5 a day.','Brook trout: 20. Lake trout: 3. Kokanee and Chinook: 10. Whitefish: 20.','Walleye and sauger: 5, only 2 sauger. Bass: 5. Ling: 5. Northern pike: 10. Channel catfish: 10. Crappie: 15.','Tiger muskie: 1, over 40 inches.',PS,'Live bait fish are allowed only on listed waters. One line in rivers, two in lakes.']),
 'e':dict(name='Eastern District',src=S,rules=['Open all year unless this page says otherwise.','Trout: 5 a day. Brook trout: 10. Lake trout: 3.','Walleye and sauger: 5. Northern pike: 10. Channel catfish: 10. Ling: 5. Crappie: 15. Salmon: 5.','Tiger muskie: 1, over 40 inches.','Paddlefish: 1 a season, with a tag.','Shovelnose sturgeon: 5, none over 40 inches.',PS,'Six lines in rivers, two in lakes.']),
 'res':dict(name='Flathead Reservation (CSKT)',src=CS,rules=['You need a tribal permit. A Montana license alone doesn\u2019t count.','Rules run March 1 through February 28. Read the tribes\u2019 booklet for limits on this water.','Trout fishing on the Jocko and lower Flathead is flies and lures only.','Some areas are closed to non-members, including the South Fork Jocko Primitive Area.','Release every bull trout.']),
 'bf':dict(name='Blackfeet Reservation',src=BF,rules=['You need a Blackfeet Nation fishing permit. A Montana license doesn\u2019t count.','Ask for this year\u2019s rules, dates and closed waters when you buy it. Call Blackfeet Fish and Wildlife at 406-338-7207.','Creeks that feed the lakes are closed to protect spawning fish.','Release every bull trout.']),
 'gnp':dict(name='Glacier National Park',src=GN,rules=['Park rules apply. You don\u2019t need a state license inside the park.','Pick up the park\u2019s fishing rules at a ranger station. Seasons, closed waters and limits are different from the state\u2019s.','Release every bull trout.','Boats need an inspection before launching.']),
}
SRC={'main':S,'res':CS}
def g(w,a,*r): return dict(water=w,area=a,regs=list(r))
ZC='Release every cutthroat.'; ALO='Lures and flies only. No bait.'; EXT='December 1 to the third Saturday in May: release every trout. Lures, flies and maggots only.'; GEN='Third Saturday in May through November 30'; NB='No fishing from a boat.'; N27='From March 1, 2027: '
T14='3 trout a day, only 1 rainbow over 14 inches. Any size brown trout.'; KID='Kids 14 and under may keep 1.'; PNO='No limit on northern pike.'
SING='Single-point hooks only. No double or treble hooks.'
SM27=N27+'no possession limit on smallmouth bass or lake trout.'
BHR=[g('Bitterroot River','Woodside north boundary to Florence Bridge','Release every trout. '+ALO,EXT)]
YSC=g('Yellowstone River','Park boundary to Pine Creek Bridge',ZC); YSM=g('Yellowstone River','Park boundary to Springdale Bridge','Kill, keep and report any smallmouth bass within 24 hours.')
MIS=g('Missouri River','Holter Dam to Black Eagle Dam','3 trout a day, only 1 over 18 inches and only 1 brown trout.','Walleye: 10 a day.',PNO)
REGS={
 'kootenai-mt':[g('Kootenai River','Libby Dam to the Highway 37 bridge near Fisher River','Open June 1 through the end of February.','1 rainbow a day, at least 28 inches.',SING),g('Kootenai River','Highway 37 bridge to Idaho','Open all year.','4 rainbows a day: 3 under 13 inches and 1 over 18 inches.','Closed near the mouth of Quartz Creek June 1 through September 30.'),g('Kootenai River','Libby Dam to Kootenai Falls','Kill, keep and report any brown trout within 24 hours.')],
 'kootenai-troy':[g('Kootenai River','Highway 37 bridge to Idaho','Open all year.','4 rainbows a day: 3 under 13 inches and 1 over 18 inches.','Kokanee snagging is allowed September 15 through November 30 from the falls to just below the swinging bridge.')],
 'flathead-main':[g('Flathead River','North and Middle Forks to Flathead Lake','Open all year.',ZC,'Rainbow trout: 5 a day.',SING,'December 1 to the third Saturday in May: unscented lures and maggots only.',N27+'kill, keep and report every brown trout in the Flathead drainage.')],
 'nf-flathead':[g('North Fork Flathead','',ZC,'Rainbow trout: 5 a day.','Single-point hooks only.',EXT,'Closed near the mouth of Big Creek June 1 through September 30.')],
 'mf-flathead':[g('Middle Fork Flathead','Below the wilderness',ZC,'Rainbow trout: 5 a day.',EXT,'Closed near the mouth of Bear Creek June 1 through September 30.'),g('Middle Fork Flathead','Whole river',SING)],
 'sf-flathead':[g('South Fork Flathead','Headwaters to the Crossover ramp','Cutthroat: 3 a day, none over 12 inches.',SING,'Bull trout: catch and release only, July 1 through July 31, with the Hungry Horse/South Fork card.','Closed below the mouths of Gordon and Little Salmon creeks June 15 through September 30.'),g('South Fork Flathead','Meadow Creek Bridge to Spotted Bear footbridge',ZC),g('South Fork Flathead','Changes for 2027','From March 1, 2027 no bait is allowed between the Crossover ramp and Peters Creek, and the bull trout catch-and-release season starts the third Saturday in May.')],
 'sf-flathead-below':[g('South Fork Flathead','Hungry Horse Dam to the mouth',ZC,'Rainbow trout: 5 a day.',SING,EXT)],
 'swan-river':[g('Swan River','','Release every cutthroat and rainbow.','Closed near the mouths of Woodward and Lion creeks June 1 through September 30.'),g('Swan River','Piper Creek Bridge to Swan Lake',ALO,SING)],
 'stillwater-flathead':[g('Stillwater River','Sunday Creek to the Flathead River','Open all year.')],'whitefish-river':[g('Whitefish River','Whitefish Lake to the Stillwater','Open all year.')],
 'bull-river':[g('Bull River','',ZC)],
 'thompson-river':[g('West Fork Thompson and side streams','',ALO,ZC)],
 'clark-fork-missoula':[g('Clark Fork','Perkins Lane Bridge to the Flathead River',ZC,'3 trout a day, only 1 over 14 inches.',PNO,EXT,'Lures and flies only within 100 yards of the main creek mouths.')],
 'clark-fork-paradise':[g('Clark Fork','Flathead River to Thompson Falls Dam','Open all year.',ZC),g('Clark Fork','Above the Flathead River',ZC,'3 trout a day, only 1 over 14 inches.',EXT)],
 'rattlesnake':[g('Rattlesnake Creek','',ZC,T14,ALO),g('Rattlesnake Creek','Beeskove Creek to the old dam site','Closed to fishing.')],
 'fish-creek-mt':[g('Fish Creek','',ALO),g('Fish Creek','Below the South and West Forks',ZC,T14)],'st-regis-river':[g('St. Regis River','',ZC,T14)],
 'bitterroot-upper':[g('Bitterroot River','Forks to Woodside',ZC,'3 rainbow or brown trout a day, only 1 over 14 inches.',EXT)],
 'bitterroot-middle':BHR+[g('Bitterroot River','Above Woodside',ZC,'3 rainbow or brown trout a day, only 1 over 14 inches.')],
 'bitterroot-lower':[g('Bitterroot River','Florence Bridge to the mouth',ZC,'3 rainbow or brown trout a day, only 1 over 14 inches.','Kill, keep and report any smallmouth bass within 24 hours.',EXT)],
 'west-fork-bitterroot':[g('West Fork Bitterroot','Below Painted Rocks Dam','Release every cutthroat and rainbow. Brown trout: 3 a day.',EXT,'No floating from the dam to Applebury on Fridays, July 1 through September 15. Outfitters have more closed days.')],
 'east-fork-bitterroot':[g('East Fork Bitterroot','Below Star Falls','Release every cutthroat and rainbow. Brown trout: 3 a day.',EXT)],
 'rock-creek-mt':[g('Rock Creek','','Brown trout: 3 a day. Release every rainbow and cutthroat.',ALO+' Kids 14 and under may use bait in the general season.','No fishing from a boat July 1 through November 30.',EXT)],
 'clark-fork-upper':[g('Clark Fork','Above Perkins Lane Bridge','Open all year. Release every trout. '+ALO,NB),g('Clark Fork','Perkins Lane Bridge to the Flathead River',ZC,'3 trout a day, only 1 over 14 inches.',EXT)],
 'little-blackfoot':[g('Little Blackfoot','',ZC,EXT)],'flint-creek':[g('Flint Creek','Below Georgetown Lake',EXT)],
 'warm-springs-creek-mt':[g('Warm Springs Creek','Myers Dam to the wildlife area','December 1 to the third Saturday in May: release every trout, lures and flies only.','Closed for 50 yards below Myers Dam July 1 through September 30.')],
 'silver-bow':[g('Silver Bow Creek','',ALO,ZC)],'clearwater-river-mt':[g('Clearwater River','Above Salmon Lake',ZC,PNO,'Closed for 100 yards below the Rainy Lake barrier.'),g('Clearwater River','Salmon Lake to the mouth','Open all year.',ZC,T14)],
 'big-hole-upper':[g('Big Hole River','Headwaters to Dickie Bridge','Open all year.','5 trout a day, any size.','Release every grayling.')],
 'big-hole-canyon':[g('Big Hole River','Dickie Bridge to Brownes Bridge','Open April 1 through September 30.','Release every trout and grayling. '+ALO),g('Float rules','','Nonresidents can\u2019t float fish Jerry Creek to Divide on Saturdays or Divide to Melrose on Sundays, third Saturday in May through Labor Day.','No more than 2 launches a day at each access site.')],
 'big-hole-lower':[g('Big Hole River','Brownes Bridge to the mouth','Open April 1 through September 30.','Release every trout and grayling.',N27+'you may keep 1 trout a day, under 18 inches.'),g('Float rules','','Outfitters have closed days. No more than 2 launches a day at each access site.')],
 'wise-river':[g('Wise River','','2 trout a day. Release every grayling.')],
 'beaverhead-upper':[g('Beaverhead River','Clark Canyon Dam to Pipe Organ Bridge','Open the third Saturday in May through September 30.','Release every rainbow.'),g('Beaverhead River','Clark Canyon Dam to High Bridge','Release every brown trout. Lures and flies with single hooks only.'),g('Beaverhead River','High Bridge to Barretts','5 brown trout a day, all under 18 inches.'),g('Float rules','','Nonresidents can\u2019t float fish High Bridge to Henneberry on Saturdays or Henneberry to Pipe Organ on Sundays, third Saturday in May through Labor Day.')],
 'beaverhead-lower':[g('Beaverhead River','Barretts Diversion to the mouth','Open April 1 through September 30.','Release every rainbow and brown trout.',N27+'open all year, and 5 brown trout a day under 18 inches.')],
 'red-rock-river':[g('Red Rock River','Lima Dam to Clark Canyon Reservoir','Open the third Saturday in May through November 30.')],
 'ruby-lower':[g('Ruby River','Ruby Dam to Alder Bridge','Open April 1 through September 30.','Release every rainbow and brown trout.'),g('Ruby River','Alder Bridge to the mouth','1 brown trout a day, under 18 inches. Release every rainbow.'),g('Ruby River','Just below the dam','Closed.')],
 'ruby-upper':[g('Ruby River','Above the reservoir','All 3 trout may be cutthroat.'),g('Ruby River','Sweetwater Creek to the reservoir','Open the third Saturday in May through November 30.')],
 'jefferson':[g('Jefferson River','','3 trout a day, only 1 over 18 inches and only 1 rainbow.',PNO,'Closed near the mouths of Hells Canyon and Willow Springs creeks in April and from September 30 through November 30.')],
 'boulder-jefferson':[g('Boulder River','Mouth to Boulder Cut-Off Road','Open January 1 through September 30.')],
 'madison-hebgen-upper':[g('Madison River','Park boundary to Hebgen Lake','Release every rainbow. '+KID)],
 'madison-between':[],
 'madison-upper':[g('Madison River','Quake Lake to Lyons Bridge','Release every trout. '+KID,ALO,NB)],
 'madison-middle':[g('Madison River','Lyons Bridge to Varney Bridge','Release every trout. '+KID,ALO),g('Madison River','Varney Bridge to Ennis Bridge','Release every rainbow. '+KID,'Lures and flies only, with single barbless hooks.',N27+'release every trout here, and the Hyde Creek and Morgan Gulch side channels are closed.')],
 'madison-channels':[g('Madison River','Ennis Bridge to Ennis Lake','Release every rainbow. '+KID,'Lures and flies only, with single barbless hooks.',NB)],
 'madison-beartrap':[g('Madison River','Below Ennis Dam',PNO)],'madison-lower':[g('Madison River','Below Ennis Dam',PNO)],
 'gallatin-upper':[g('Gallatin River','Park boundary to the East Gallatin',NB,PNO),g('Gallatin River','Porcupine Creek Road to the West Fork','Open the third Saturday in May through November 30.')],
 'gallatin-canyon':[g('Gallatin River','Park boundary to the East Gallatin',NB,PNO)],'gallatin-lower':[g('Gallatin River','Above the East Gallatin',NB),g('Gallatin River','Whole river',PNO)],
 'east-gallatin':[g('East Gallatin River','',PNO)],'hyalite-creek':[g('Hyalite Creek','Below the reservoir','All 3 trout may be cutthroat.'),g('Hyalite Creek','Above the reservoir','Open July 15 through November 30.')],
 'sf-madison':[g('South Fork Madison','','Open the third Saturday in May through November 30.')],
 'yellowstone-gardiner':[YSC,YSM],'yellowstone-paradise':[YSC,YSM],'yellowstone-livingston':[YSM,g('Yellowstone River','Below Springdale Bridge','Smallmouth bass: 10 a day.')],'yellowstone-columbus':[g('Yellowstone River','Below Springdale Bridge','Smallmouth bass: 10 a day.')],
 'yellowstone-billings':[g('Yellowstone River','Billings to the Bighorn River','5 trout a day, only 1 over 18 inches.','Walleye and sauger: 5, only 2 sauger. Smallmouth: 10.'),g('Yellowstone River','Bighorn River to Forsyth','Walleye and sauger: 5, only 2 sauger.')],
 'yellowstone-intake':[g('Paddlefish','Yellow tag area','Keep days are Tuesday, Wednesday, Friday and Saturday, May 15 through June 15, 6 a.m. to 9 p.m. The season can close with 24 hours\u2019 notice.','Report a kept fish the same day.'),g('Yellowstone River','','Smallmouth bass: 10 a day.')],
 'shields':[g('Shields River','','Kill, keep and report any smallmouth bass within 24 hours.')],
 'clarks-fork-mt':[g('Clarks Fork Yellowstone','Below Bridger','Two lines allowed all year.')],
 'bighorn-upper':[g('Bighorn River','600 feet below Afterbay Dam to the Bighorn access site',ALO),g('Bighorn River','Whole river','A Montana license covers the river inside the Crow Reservation. You don\u2019t need a tribal permit, but stay off tribal land.')],
 'bighorn-lower-mt':[g('Bighorn River','Whole river','A Montana license covers the river inside the Crow Reservation. You don\u2019t need a tribal permit, but stay off tribal land.'),g('Bighorn River','Below the Bighorn access site','Live bait fish are allowed.')],
 'missouri-headwaters':[g('Missouri River','Toston Dam to Canyon Ferry','Release every brown trout. '+KID,'Walleye: 10 a day, only 1 over 15 inches.',PNO),g('Missouri River','Above Toston Dam',PNO)],
 'missouri-hauser':[g('Missouri River','Hauser Dam to American Bar Gulch','Release every brown trout.','Walleye: 5 a day, only 1 over 25 inches.',PNO)],
 'missouri-holter':[MIS],'missouri-canyon':[MIS],'missouri-great-falls':[MIS,g('Missouri River','Changes for 2027',N27+'two lines are allowed from Cascade Bridge to Black Eagle Dam.')],
 'missouri-breaks':[g('Missouri River','Fort Benton to Fort Peck','Walleye and sauger: 5, only 2 sauger.'),g('Paddlefish','White tag area','Tags come from a drawing. Apply by April 1. Season May 1 through June 15.')],
 'missouri-fort-peck':[g('Missouri River','Fort Peck Dam to the Milk River','2 trout a day.','Two lines on open water.','The posted water near Duck Island is closed to fishing and wading March 1 through July 31.')],
 'smith-river-mt':[g('Smith River','Camp Baker to Eden Bridge','3 trout a day under 13 inches, plus 1 over 22 inches.',ALO+' Kids 14 and under may use bait.','You need a permit to float. The drawing is in February.'),g('Side creeks (Sheep, Rock, Tenderfoot, Hound)','','Open the third Saturday in May through November 30.')],
 'dearborn':[g('Dearborn River','','Open the third Saturday in May through November 30.')],'little-prickly-pear':[g('Little Prickly Pear Creek','Mouth to Big Sheep Creek','Open the third Saturday in May through Labor Day.')],
 'nf-sf-sun':[g('North and South Forks Sun River','Above Gibson Reservoir','3 trout a day, only 1 over 12 inches. In the North Fork all may be cutthroat.')],
 'teton-river-mt':[g('North Fork Teton in the forest, and the South Fork','',ZC)],
 'marias':[g('Marias River','','5 trout a day, only 1 over 18 inches.','Walleye and sauger: 5, only 2 sauger.')],
 'tongue-river-mt':[g('Tongue River','Twelve Mile Dam access site','Two lines allowed.')],
}
for _i in('clark-fork-alberton','clark-fork-turah','clark-fork-drummond'): REGS[_i]=REGS['clark-fork-missoula']
BLK=g('Blackfoot River and side streams','',ZC,T14,'Lures and flies only within 100 yards of the mouths of Belmont, Copper, Gold and Monture creeks and the North Fork.')
BLM=g('Blackfoot River','Main river, December 1 to the third Saturday in May','Release every trout. Lures, flies and maggots only. The side streams are closed.')
BLB=g('Blackfoot River','Landers Fork to the Clark Fork','Release every brook trout. Most are really bull trout.')
for _i in('blackfoot-lower-mt','blackfoot-middle-mt','blackfoot-upper-mt'): REGS[_i]=[BLK,BLM,BLB]
REGS['nf-blackfoot']=[g('North Fork Blackfoot','',ZC,T14),g('North Fork Blackfoot','North Fork Falls to Highway 200','Lures and flies with single barbless hooks only.')]; REGS['monture-creek']=[g('Monture Creek','',ZC,T14,ALO)]
REGS={k:v for k,v in REGS.items() if v}
CFR=g('Clark Fork reservoirs','Thompson Falls Dam to Idaho','5 trout a day, but release every cutthroat.','Bass: 5 a day. June 15 through July 15: 1 a day, over 22 inches.','No limit on walleye.','Two lines allowed.')
KP='Kokanee: 10 a day.'
_mo=lambda n,*x:g(n,'','Release every brown trout. '+KID,*x,PNO,'Six lines through the ice.')
AB=g('Absaroka-Beartooth Wilderness lakes','','10 trout a day.')
LREGS={
 'flathead-lake':[g('Flathead Lake','North half',ZC,'Lake trout: 100 a day, only 1 over 36 inches. Release all from 30 to 36 inches.','No limit on perch, but only 10 over 10 inches.',N27+'no limit on pike, smallmouth or rainbows, and kill, keep and report every brown trout.'),g('Flathead Lake','South half (Flathead Reservation)','Tribal permit required. A separate south-half license is sold.')],
 'koocanusa':[g('Lake Koocanusa','','Kokanee: 50 a day.','Bull trout: catch and release only, with a Lake Koocanusa catch card.')],
 'hungry-horse':[g('Hungry Horse Reservoir','','Bull trout: 1 a year from the third Saturday in May through August 15, with the special card. Release them the rest of the year.',N27+'the kept bull trout must be 28 inches or longer, and the season is July 1 through September 1.')],
 'ashley-lake':[g('Ashley Lake','','Salmon: 35 a day.','Side streams are closed.')],'little-bitterroot-lake':[g('Little Bitterroot Lake','',N27+'kokanee drops from 20 to 10 a day.')],
 'lake-mary-ronan':[g('Lake Mary Ronan','',KP)],'mcgregor-lake':[g('McGregor Lake','','Crayfish: 20 a day.')],'thompson-lakes':[g('Lower and Middle Thompson lakes','','Salmon: 10 a day.'),g('Horseshoe Lake','','Tiger muskie: 1 a day, over 40 inches. No spearing.')],
 'tally-lake':[g('Tally Lake','','Lake trout: 1 a day, over 42 inches.')],'noxon-rapids':[CFR],'cabinet-gorge':[CFR],'big-salmon-lake':[g('Big Salmon Lake','','Closed within 300 yards of the inlet.')],
 'holland-lake':[g('Holland Creek','Lake to the falls','Closed.')],
 'seeley-lake':[g('Seeley Lake','',KP,'No limit on bass or pike.','Kokanee snagging is allowed October 15 through December 31, 20 a day.')],'salmon-lake':[g('Salmon Lake','',KP,PNO)],
 'placid-lake':[g('Placid Lake','',KP,'Release every largemouth.','Kill, keep and report any pike or smallmouth within 24 hours.')],'lake-alva':[g('Lake Alva and Lake Inez','',KP,PNO)],
 'georgetown-lake-mt':[g('Georgetown Lake','','Open the third Saturday in May through March 31.','The south and east shore, including Stuart Mill Bay, opens July 1.','5 trout a day, only 1 brook trout and it must be over 16 inches.','No limit on kokanee.')],
 'echo-lake-anaconda':[g('Echo Lake','','5 trout a day including brook trout, only 1 over 14 inches.')],'silver-lake-mt':[g('Silver Lake','','Closed near the mouth of Storm Lake Creek July 1 through September 30.')],
 'clark-canyon':[g('Clark Canyon Reservoir','','3 trout a day.','Ling: 3 a day, over 23 inches.')],'elk-lake-mt':[g('Elk Lake','','Release every lake trout and grayling.','Narrows Creek is closed.')],
 'hidden-lake-mt':[g('Hidden Lake','','Open June 15 through November 30.')],'twin-lakes-bighole':[g('Twin Lakes','','Release every lake trout. 3 trout a day.')],
 'miner-lake':[g('Lower Miner Lake','Changes for 2027',N27+'release every grayling, and 1 ling a day.')],'pintler-lake':[g('Pintler Lake','Changes for 2027',N27+'release every grayling.')],
 'wade-lake':[g('Wade Lake','','The spawning channel is closed as posted.')],'axolotl-lakes':[g('Axolotl Lakes','','Release every grayling.')],
 'harrison-lake-mt':[g('Willow Creek arm','As posted','Open the third Saturday in May through the end of February.')],'hyalite-reservoir':[g('Hyalite Reservoir','','Release every grayling.')],
 'bighorn-lake-mt':[g('Bighorn Lake','','Walleye and sauger: 6 a day, only 3 sauger. Bass: 10. Catfish: 6. Ling: 3.','Two lines on open water, six through the ice.')],
 'canyon-ferry':[_mo('Canyon Ferry','Walleye: 10 a day, only 1 over 15 inches. Perch: 10.'),g('Magpie Bay','','Closed March 1 through June 14 as posted.')],
 'hauser-lake-mt':[_mo('Hauser Lake','5 trout and kokanee a day combined. Walleye: 10, only 1 over 15 inches.','Perch: 10 a day, but April through June only 1, over 14 inches.')],
 'holter-lake':[_mo('Holter Lake','5 rainbows and kokanee a day combined. Walleye: 5, only 1 over 25 inches. Perch: 25.')],
 'helena-regulating':[g('Helena Valley Regulating Reservoir','','Electric motors only. No vehicles or fires on the ice. Remove shelters every day.','Kokanee snagging: September 1 through October 31, 35 a day.')],
 'spring-meadow':[g('Spring Meadow Lake','','Bass: 3 a day, none over 10 inches.')],
 'newlan-creek':[g('Newlan Creek Reservoir','','Kokanee snagging: October 1 through December 31, 35 a day.','Ling: 3 a day, only 1 over 30 inches.')],'lake-sutherlin':[g('Lake Sutherlin','','Kokanee snagging: October 1 through December 31, 35 a day.','Ling: 3 a day, only 1 over 30 inches.')],
 'deadmans-basin':[g('Deadmans Basin','','10 trout a day.','Kokanee snagging: October 1 through December 31, 35 a day.','Remove ice shelters every day.')],
 'crystal-lake-mt':[g('Crystal Lake','','No limit on trout September 1 through February 28.')],'east-fork-lewistown':[g('East Fork Reservoir','','Six lines through the ice.')],
 'gibson-reservoir':[g('Gibson Reservoir','','Release every grayling.')],'willow-creek-augusta':[g('Willow Creek Reservoir','','5 trout a day, only 1 over 20 inches.')],
 'pishkun':[g('Pishkun Reservoir','','Six lines through the ice.','Kokanee snagging: September 1 through December 31, 35 a day.')],'bynum':[g('Bynum Reservoir','','Six lines through the ice.')],
 'lake-frances':[g('Lake Frances','','Six lines through the ice.','Closed around the water supply outlet.')],'tiber-reservoir':[g('Tiber Reservoir','','Six lines through the ice.','Kill or release cisco and whitefish at once. You can\u2019t keep them alive.')],
 'beaten-path-lakes':[AB],'glacier-lake-mt':[AB],'hellroaring-plateau':[AB],'aero-lakes':[AB],'goose-lake-mt':[AB],'lake-plateau':[AB],'pine-creek-lake':[AB],'mystic-lake-mt':[AB],
 'fort-peck':[g('Fort Peck Reservoir','','Walleye and sauger: 5 a day, only 2 sauger.','Chinook snagging: October 1 through November 30.','Lake trout and Chinook may be speared through the ice December 1 through March 31.',N27+'more lines are allowed on open water.')],
 'fort-peck-dredge-cuts':[g('Fort Peck Dredge Cuts','','2 trout a day.','Paddlefish: bow only, July 1 through August 31, with a blue tag.','No snagging.')],
 'tongue-river-res':[g('Tongue River Reservoir','','Crappie: 5 a day. Smallmouth: 10. Walleye and sauger: 5, only 1 sauger.')],'lake-elmo':[g('Lake Elmo','','No bow fishing.')],
 'spotted-eagle':[g('Spotted Eagle Lake','','5 fish a day of any kind.')],'castle-rock':[],
}
LREGS={k:v for k,v in LREGS.items() if v}
def c(f,t,label,text,url=S,level='closed'): return {'from':f,'to':t,'level':level,'label':label,'text':text,'url':url}
SP3='05-14'; TS='the third Saturday in May (May 15 in 2027)'
SEAS={}
for _i in('yaak','fisher-river','tobacco-river','thompson-river','bull-river','fish-creek-mt','rattlesnake','st-regis-river','monture-creek','nf-blackfoot','silver-bow','swan-river'): SEAS[_i]=[c('12-01',SP3,'Closed for the season','Western Montana streams are closed December 1 until '+TS+'.')]
for _i in('nf-flathead','mf-flathead','sf-flathead-below','clark-fork-missoula','clark-fork-alberton','clark-fork-turah','clark-fork-drummond','clark-fork-upper','bitterroot-upper','bitterroot-middle','bitterroot-lower','west-fork-bitterroot','east-fork-bitterroot','blackfoot-lower-mt','blackfoot-middle-mt','blackfoot-upper-mt','rock-creek-mt','little-blackfoot','flint-creek','warm-springs-creek-mt'): SEAS[_i]=[c('12-01',SP3,'Release every trout','Open in winter for catch-and-release trout fishing with lures, flies and maggots, December 1 until '+TS+'.',level='limited')]
SEAS['sf-flathead']=[c('12-01',SP3,'Closed for the season','Closed December 1 until '+TS+'.')]
SEAS['clearwater-river-mt']=[c('12-01',SP3,'Closed between the lakes','The river between the lakes is closed December 1 until '+TS+'. Below Salmon Lake it stays open.',level='limited')]
SEAS['kootenai-mt']=[c('03-01','05-31','Closed near the dam','Closed March 1 through May 31 from Libby Dam to the Highway 37 bridge. Open below there.',level='limited')]
for _i in('big-hole-canyon','big-hole-lower'): SEAS[_i]=[c('10-01','03-31','Closed for spawning','Closed October 1 through March 31 from Dickie Bridge to the mouth.')]
SEAS['beaverhead-upper']=[c('10-01',SP3,'Closed above Pipe Organ Bridge','Clark Canyon Dam to Pipe Organ Bridge is closed October 1 until '+TS+'. Below there to Barretts stays open.',level='limited')]
SEAS['beaverhead-lower']=[c('10-01','02-28','Closed for spawning','Closed October 1 through March 31 under the 2026 rules. The 2027 rules, which start March 1, take this closure away.')]
SEAS['ruby-lower']=[c('10-01','03-31','Closed near the dam','Ruby Dam to Alder Bridge is closed October 1 through March 31. Below there stays open.',level='limited')]
SEAS['ruby-upper']=[c('12-01',SP3,'Lower part closed','Sweetwater Creek to the reservoir is closed December 1 until '+TS+'.',level='limited')]
SEAS['boulder-jefferson']=[c('10-01','12-31','Lower river closed','The mouth to Boulder Cut-Off Road is closed October 1 through December 31.',level='limited')]
for _i in('red-rock-river','sf-madison','dearborn'): SEAS[_i]=[c('12-01',SP3,'Closed for the season','Closed December 1 until '+TS+'.')]
SEAS['little-prickly-pear']=[c('09-07',SP3,'Closed for spawning','Closed after Labor Day until '+TS+'.')]
SEAS['gallatin-upper']=[c('12-01',SP3,'Closed near Porcupine Creek','Porcupine Creek Road to the West Fork is closed December 1 until '+TS+'.',level='limited')]
SEAS['georgetown-lake-mt']=[c('04-01',SP3,'Closed for spawning','Closed April 1 until '+TS+'. The south and east shore opens July 1.')]
SEAS['hidden-lake-mt']=[c('12-01','06-14','Closed for the season','Closed December 1 through June 14.')]
SEAS['missouri-fort-peck']=[c('03-01','07-31','Part closed for spawning','The posted water near Duck Island is closed to fishing and wading.',level='limited')]
_sn=lambda f,t,txt:c(f,t,'Road usually closed by snow',txt,'https://www.mdt.mt.gov/travinfo/','limited')
for _i in('elk-lake-mt','twin-lakes-bighole','miner-lake','pintler-lake','axolotl-lakes','fairy-lake','goose-lake-mt','hellroaring-plateau','wood-lake','spar-lake'): SEAS[_i]=[_sn('11-15','06-10','The road in usually isn\u2019t plowed in winter.')]
SEAS['wise-river']=[_sn('12-01','05-15','The Pioneer Mountains byway isn\u2019t plowed through in winter.')]
