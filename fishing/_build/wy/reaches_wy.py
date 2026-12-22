# Curated Wyoming river stretches. wid = WGFD WaterIDs whose lines make up the stretch (geometry, species and
# ribbon class come from WGFD's Fishing Guide data at build time). nhd = USGS name for waters WGFD doesn't map
# (Yellowstone, Wind River Reservation). start/end trim the line (lat, lon).
# flow = [low, ideal_lo, ideal_hi, high] cfs, approximate wade/float ranges. gauge=None: no live gauge on the water;
# near = the closest comparable gauge, shown only as "how nearby rivers are running".
YNP,JAX,PIN,SW,WR,COD,BH,NPC,SE = ("Yellowstone","Jackson & Star Valley","Pinedale & Upper Green","Southwest Wyoming","Wind River & Lander","Cody & Bighorn Basin","Bighorns & Northeast","North Platte & Casper","Snowy Range & Southeast")
R=[]
def r(id,name,region,type,rating,pressure,gauge,flow,best,summary,tactics,access,shops,profile,**k):
    R.append(dict(id=id,name=name,region=region,type=type,rating=rating,pressure=pressure,gauge='USGS-'+gauge if gauge else None,flow=flow,best=best,summary=summary,tactics=tactics,access=access,shops=shops,profile=profile,state='WY',**{a:('USGS-'+v if a=='near' else v) for a,v in k.items()}))
BSA=["Big Sky Anglers","Blue Ribbon Flies"]; PK=["Parks' Fly Shop","Big Sky Anglers"]; JH=["WorldCast Anglers","Snake River Angler","Teton Fly Fishing"]; TR=["Two Rivers Fishing Co."]; CY=["Wyoming Wings & Waters"]; TH=["Dunoir Fishing Adventures","Wyoming Wings & Waters"]; LA=["Sweetwater Fishing Expeditions","Dunoir Fishing Adventures"]; SH=["Fly Shop of the Bighorns"]; CA=["Ugly Bug Fly Shop","Platte River Fly Shop","Crazy Rainbow Fly Fishing"]; SA=["Hack's Tackle & Outfitters"]; LR=["Four Seasons Anglers","West Laramie Fly Store"]
PARK="Yellowstone National Park. You need a park fishing permit (16 and up); a Wyoming license isn't valid here. "
FLOAT=" On private ground you may float through but not touch the bed or banks."

# ---- Yellowstone
r("firehole","Firehole River",YNP,"Geothermal meadow river",4.5,"High","06036905",[110,180,450,800],"May-June and September-October. Too warm in midsummer.",
 "Hot springs feed this river, so it fishes earlier in spring than anything around it and gets too warm in July and August. Browns and rainbows rise to steady hatches between geyser basins.",
 ["May and June: PMDs, BWOs and white miller caddis bring fish up most afternoons.","September and October: swing soft hackles and small streamers on gray days.","Skip it in midsummer. Trout crowd into cooler creek mouths and are easily killed."],
 PARK+"Grand Loop Road and Firehole Lake Drive follow much of it. Stay on boardwalks and off thermal crust.",BSA,"freestone_meadow",nhd=["Firehole River"],start=(44.4760,-110.8560),end=(44.6400,-110.8605),species=["Brown trout","Rainbow trout","Brook trout"],ynp=1)
r("madison-ynp","Madison River (Yellowstone)",YNP,"Spring-fed meadow river",4.5,"High","06037500",[200,300,700,1200],"May-June and late September-October",
 "Weedy, even current from Madison Junction to the park line. Big browns and rainbows run up out of Hebgen Lake in fall.",
 ["Fall: streamers and soft hackles swung through the deep bends for lake-run fish.","Spring: BWOs and PMDs along the weed beds.","Summer water gets warm. Check the temperature first."],
 PARK+"The West Entrance Road follows it with many pullouts.",BSA,"freestone_meadow",nhd=["Madison River"],start=(44.6408,-110.8625),end=(44.6560,-111.0950),species=["Brown trout","Rainbow trout","Mountain whitefish"],ynp=1)
r("gibbon","Gibbon River",YNP,"Meadow and canyon river",3.5,"Medium","06037100",[40,65,200,400],"June and September-October",
 "Small river that winds through Elk Park and Gibbon Meadows, drops over Gibbon Falls and joins the Firehole. Fly fishing only below the falls.",
 ["Meadows: long leaders and a low profile for undercut-bank browns.","Below the falls: fall-run fish from Hebgen hold in the deeper runs.","Hoppers and ants on August mornings if the water is cool."],
 PARK+"The Norris to Madison road follows it.",BSA,"freestone_meadow",nhd=["Gibbon River"],start=(44.7300,-110.7000),end=(44.6410,-110.8610),species=["Brown trout","Rainbow trout","Brook trout","Arctic grayling"],ynp=1)
r("yellowstone-canyon-lake","Yellowstone River: lake to Canyon",YNP,"Large lake-outlet river",4.5,"High","06186500",[400,800,3000,5500],"July 1 to August",
 "Broad, clear river below Yellowstone Lake with native cutthroat rising in plain sight. Several sections are permanently closed, including much of Hayden Valley.",
 ["Sight-fish. Watch a trout feed before you cast.","PMDs, green drakes and caddis in July; ants and small mayflies later.","All cutthroat go back."],
 PARK+"Grand Loop Road follows it. Learn the closed stretches before you wade.",PK,"freestone_big",nhd=["Yellowstone River"],start=(44.5680,-110.3800),end=(44.7120,-110.4990),species=["Yellowstone cutthroat"],ynp=1)
r("yellowstone-black-canyon","Yellowstone River: Black Canyon",YNP,"Large canyon freestone",4.5,"Low","06191500",[700,1000,3500,7000],"Late July-September",
 "Roadless canyon water between Tower and Gardiner. Hike in for cutthroat that see few anglers.",
 ["Salmonflies come through in early to mid July as the water drops.","Hoppers tight to the banks in August.","Heavy current: fish the edges and don't wade deep."],
 PARK+"Hellroaring, Blacktail and Tower trailheads. Steep hikes in bear country.",PK,"gunnison_gorge",nhd=["Yellowstone River"],start=(44.9180,-110.4000),end=(45.0270,-110.7020),species=["Yellowstone cutthroat","Rainbow trout","Brown trout","Mountain whitefish"],ynp=1)
r("lamar","Lamar River",YNP,"Meadow freestone",5,"High","06188000",[80,150,600,1500],"Mid July-September",
 "Open-valley cutthroat river with bison for company. It muddies fast after a storm and usually clears in a day or two.",
 ["Gray drakes and PMDs early, then hoppers, ants and beetles through August.","Green drakes and small mayflies on cloudy September afternoons.","Spread out. The best banks are a walk from the road."],
 PARK+"The Northeast Entrance Road follows the valley. Give bison at least 25 yards.",PK,"roaringfork",nhd=["Lamar River"],start=(44.8660,-110.1750),end=(44.9290,-110.3980),species=["Yellowstone cutthroat","Rainbow trout"],ynp=1)
r("slough-creek","Slough Creek",YNP,"Meadow stream",5,"High",None,[30,60,250,700],"Mid July-September",
 "Clear, slow meadows with big, choosy cutthroat. The upper meadows take a hike and hold more willing fish.",
 ["Long leaders, 5x-6x and exact drifts.","PMDs, gray drakes and green drakes on cloudy days; ants when nothing is hatching.","Stay back from the edge. Fish cruise the banks."],
 PARK+"Slough Creek Campground road for the lower water; the wagon trail leads to the upper meadows.",PK,"roaringfork",nhd=["Slough Creek"],start=(44.9980,-110.2760),end=(44.9260,-110.3400),near="06188000",species=["Yellowstone cutthroat","Rainbow trout"],ynp=1)
r("soda-butte","Soda Butte Creek",YNP,"Small freestone",4,"High",None,[20,40,200,600],"Mid July-September",
 "Roadside cutthroat stream in the park's northeast corner. Easy to reach and heavily fished.",
 ["Drake and PMD hatches on gray afternoons.","Small foam terrestrials in August.","Fish have seen it all by late summer, so go smaller and finer."],
 PARK+"Northeast Entrance Road runs beside it.",PK,"roaringfork",nhd=["Soda Butte Creek"],start=(45.0030,-110.0020),end=(44.8660,-110.1750),near="06188000",species=["Yellowstone cutthroat"],ynp=1)
r("gardner","Gardner River",YNP,"Pocket-water freestone",3.5,"Medium","06191000",[60,90,250,600],"Year-round below Osprey Falls; best July-October",
 "Fast pocket water near Mammoth. The lower river is one of the few places in the park open all year, warmed by hot springs.",
 ["Short-line stonefly nymphs through the pockets.","Fall browns run up from the Yellowstone.","Winter: midges and small nymphs on mild afternoons."],
 PARK+"North Entrance Road and trails near Mammoth.",PK,"freestone_mid",nhd=["Gardner River"],start=(44.9330,-110.7150),end=(45.0290,-110.7010),species=["Brown trout","Rainbow trout","Yellowstone cutthroat","Brook trout","Mountain whitefish"],ynp=1,open_all_year=1)
r("lewis-river","Lewis River and channel",YNP,"Meadow and canyon river",3.5,"Medium",None,[60,100,400,900],"June and September-October",
 "Below Lewis Falls it slides through meadows, then drops into a deep canyon. The channel between Shoshone and Lewis lakes draws fall browns.",
 ["Meadow water: streamers at dawn for browns.","The channel in October is the classic trip. Bundle up.","Lake trout also show in the channel in fall."],
 PARK+"South Entrance Road below Lewis Lake. The channel is reached by trail or boat.",JH,"freestone_meadow",nhd=["Lewis River"],start=(44.2740,-110.6280),end=(44.1360,-110.6650),near="13010065",species=["Brown trout","Brook trout","Snake River cutthroat"],ynp=1)
r("bechler","Bechler River",YNP,"Backcountry meadow river",4,"Low",None,[60,100,350,900],"Mid July-September",
 "Slow, glassy river in the park's remote southwest corner, with large, spooky trout. The meadows are marshy into July.",
 ["Hoppers and drakes with long leaders.","Mosquitoes are fierce until August."],
 PARK+"Bechler Ranger Station, reached from Ashton, Idaho. Long walk in.",JH,"freestone_meadow",nhd=["Bechler River"],start=(44.2350,-110.9600),end=(44.1450,-111.0000),near="13010065",species=["Rainbow trout","Cutbow","Snake River cutthroat"],ynp=1)

# ---- Jackson
r("snake-flagg","Snake River: Flagg Ranch",JAX,"Freestone",3.5,"Low","13010065",[200,300,1000,2500],"July-October",
 "The upper Snake between Yellowstone and Jackson Lake. Shallow gravel bars, native cutthroat and browns moving up from the lake in fall.",
 ["Attractor dry-dropper in summer.","Streamers in September and October near Jackson Lake."],
 "Rockefeller Parkway and Grand Teton National Park. A Wyoming license covers both.",JH,"freestone_big",wid=["JN8S6001TN","JN8S1001TN"],start=(44.1350,-110.6650),end=(44.0250,-110.6900))
r("snake-dam","Snake River: Jackson Lake Dam to Pacific Creek",JAX,"Tailwater",4,"High","13011000",[230,300,2500,5000],"Year-round; best spring and fall",
 "Clear tailwater below the dam that stays fishable while the rest of the Snake is in runoff.",
 ["Midges, scuds and small baetis below the dam.","Oxbow Bend is slow and technical.","Lake trout sometimes wash through the dam: fish deep streamers."],
 "Grand Teton National Park. Parking at the dam, Cattleman's Bridge and Pacific Creek. Park entrance fee.",JH,"tailwater_front",wid=["JN8S1001TN"],start=(43.8570,-110.5890),end=(43.8500,-110.5180))
r("snake-moose","Snake River: Pacific Creek to Moose",JAX,"Large braided freestone",4.5,"Medium","13013650",[600,900,4500,9000],"Late July-October",
 "Braided channels under the Tetons with fine-spotted cutthroat. The channels shift every year and logjams are common.",
 ["Big foam attractors along the banks and logjams in August.","Mahoganies and BWOs in September.","Deadmans Bar to Moose is for experienced boaters only."],
 "Grand Teton National Park. Landings at Pacific Creek, Deadmans Bar and Moose; boats need a park permit.",JH,"freestone_big",wid=["JN8S1001TN"],start=(43.8500,-110.5180),end=(43.6540,-110.7150))
r("snake-wilson","Snake River: Moose to Hoback",JAX,"Large braided freestone",4.5,"High","13018750",[900,1400,6000,12000],"Late July-November; mild days in winter",
 "Leveed river through the valley past Wilson, with side channels full of cutthroat and whitefish.",
 ["Work the soft water behind logjams with a dry-dropper.","Winter: nymph the slow, deep runs at midday.","Side channels fish well once flows drop."],
 "Public access at Moose, Wilson Bridge levees and South Park. Banks between are mostly private."+FLOAT,JH,"freestone_big",wid=["JN8S1001TN"],start=(43.6540,-110.7150),end=(43.3080,-110.7350))
r("snake-canyon","Snake River Canyon",JAX,"Large canyon freestone",4,"Medium","13022500",[1200,1800,8000,15000],"August-October",
 "Whitewater canyon from Hoback Junction toward Alpine, with good cutthroat along the ledges.",
 ["Bank-side hoppers and stoneflies from the ledges.","Streamers in the deep pools in fall."],
 "Bridger-Teton National Forest along US 26/89, with ramps at Astoria, Pritchard, Elbow, West Table and Sheep Gulch.",JH,"freestone_big",wid=["JN8S1001TN","JN8S1001LN"],start=(43.3080,-110.7350),end=(43.1960,-110.8900))
r("flat-creek-refuge","Flat Creek (National Elk Refuge)",JAX,"Spring-fed meadow stream",5,"High","13018350",[40,60,250,450],"August 1-October 31 only",
 "Fly-only meadow water on the elk refuge with large, hard-to-fool cutthroat. Open three months a year.",
 ["Kneel, use a 12-foot leader and pick one fish.","Small mayflies, ants and beetles; hoppers on windy afternoons.","Opening week is crowded. September is better."],
 "National Elk Refuge, from US 89 north of Jackson. The stretch west of the closure sign never opens.",JH,"freestone_meadow",wid=["JN8S4050TN"],start=(43.5700,-110.6900),end=(43.4990,-110.7480))
r("gros-ventre","Gros Ventre River: lower",JAX,"Freestone",3.5,"Medium","13014500",[80,150,600,1500],"Mid July-October",
 "Wadeable cutthroat river from Slide Lake past Kelly. Irrigation pulls it low near the highway in late summer.",
 ["Attractor dries and hoppers through the riffles.","Check the flow in August. The lowest part can nearly dry up."],
 "Grand Teton National Park, National Forest and refuge land from Kelly downstream.",JH,"freestone_mid",wid=["JN8S4320TN"])
r("gros-ventre-upper","Gros Ventre River: upper",JAX,"Freestone meadow",4,"Low","13014300",[60,110,400,1000],"Mid July-September",
 "Red-hill country above the slide lakes, with a good road and light pressure.",
 ["Hoppers and drakes in the meadow bends.","Storms turn it red for a day."],
 "Bridger-Teton National Forest and some private ranches along Gros Ventre Road. The road closes to cars in winter.",JH,"freestone_mid",wid=["JN8S4321TN"])
r("buffalo-fork","Buffalo Fork",JAX,"Freestone",3.5,"Medium","13011900",[120,180,700,1800],"Late July-September",
 "Glacier-tinted river from the Teton Wilderness. It clears later than its neighbors.",
 ["Wait until late July for clear water.","Dark attractors and stonefly nymphs."],
 "National Forest at Turpin Meadow and along US 26/287, then Grand Teton National Park. Ranches in between are private.",JH,"freestone_mid",wid=["JN8S5450TN"])
r("pacific-creek","Pacific Creek",JAX,"Small freestone",3,"Low","13011500",[25,50,250,900],"Late July-September",
 "Small cutthroat creek with quick access from Moran and quieter water up the trail.",
 ["Any well-drifted attractor dry works.","Low and warm by late August in dry years."],
 "Pacific Creek Road: Grand Teton National Park, then Bridger-Teton National Forest.",JH,"freestone_mid",wid=["JN8S5795TN"])
r("hoback","Hoback River",JAX,"Freestone",4,"Medium","13019500",[120,180,650,1600],"July-October",
 "Friendly roadside cutthroat river with good dry-fly water. Often the first freestone near Jackson to clear.",
 ["PMDs, caddis and yellow sallies in July, then hoppers.","Watch for falling rock below the canyon walls."],
 "Bridger-Teton National Forest pullouts along US 189/191. Private ranches near Bondurant.",JH,"freestone_mid",wid=["JN8S3330SE","JN8S3330TN"],nhd=["Hoback River"],start=(43.2600,-110.5700),end=(43.3230,-110.7300))
r("greys-river","Greys River",JAX,"Freestone",4.5,"Medium","13023000",[180,280,900,2200],"July-October",
 "More than 40 miles of forest road beside a cutthroat river, with campgrounds the whole way. Hard to beat for a family trip.",
 ["Attractor dries from top to bottom in summer.","Upper meadows are smaller and easier to wade.","Golden stones in early July on the lower river."],
 "Bridger-Teton National Forest along Greys River Road from Alpine. Unplowed in winter.",JH,"freestone_mid",wid=["JN8S2001LN"])
r("salt-river","Salt River",JAX,"Valley river with spring creeks",4.5,"Medium","13027500",[300,420,900,1600],"July-November",
 "Blue Ribbon river through Star Valley's farms. Browns and cutthroat hold under willow banks, and Game and Fish has many walk-in easements.",
 ["Streamers under the banks for browns in October.","Hoppers from a small boat or raft in August.","Low bridges and fences: scout before you float."],
 "More than a dozen WGFD public access areas between Afton and Etna. Everything else is private."+FLOAT,JH,"freestone_meadow",wid=["JN8S1010LN"])

# ---- Pinedale
r("green-upper","Green River: lakes to the forest line",PIN,"Freestone meadow",4,"Medium","09188500",[120,200,900,2200],"July-September",
 "The young Green below Green River Lakes, with Squaretop Mountain behind it. Rainbows, browns and some brook trout.",
 ["Dry-dropper in the riffles, streamers through the bends.","Green and gray drakes in early to mid July."],
 "Bridger-Teton National Forest along the Green River Lakes road, with private inholdings.",TR,"roaringfork",wid=["PE8G1033SE","PE8G1032SE"])
r("green-warren","Green River: above Warren Bridge",PIN,"Freestone",4.5,"Medium","09188500",[120,200,900,2200],"July-October",
 "Blue Ribbon water with a string of numbered BLM and Game and Fish access sites. The best public wade fishing on the upper Green.",
 ["Yellow sallies and PMDs in July, tricos and hoppers in August.","Low and clear by fall: go slim and small.","Pick an access site with no cars and walk."],
 "Warren Bridge access area: numbered sites on a gravel road north of US 191. Rough when wet.",TR,"roaringfork",wid=["PE8G1031SE"])
r("green-daniel","Green River: Warren Bridge to the New Fork",PIN,"Large meadow river",4,"Low","09188500",[150,250,1200,3000],"July and September-October",
 "Wide bends through ranch country, best from a boat. Fewer fish than above the bridge but good-sized browns.",
 ["Salmonflies and golden stones in June on the drop.","Streamers in fall."],
 "Daniel/Forty Rod and Huston access areas; most banks are private."+FLOAT,TR,"freestone_big",wid=["PE8G1030SE"])
r("green-labarge","Green River: New Fork to Fontenelle",PIN,"Large river",3.5,"Low","09209400",[400,650,2500,6000],"March-April and September-November",
 "Big, open desert river with large browns and long floats between ramps.",
 ["Streamers on sinking lines, spring and fall.","Often off-color in early summer."],
 "BLM land and WGFD access around Big Piney and La Barge."+FLOAT,TR,"freestone_big",wid=["PE8G1020SE"])
r("new-fork-upper","New Fork River: upper",PIN,"Meadow river",4,"Medium","09196000",[60,100,400,1200],"July-October",
 "Willow-lined meadow water above Pinedale with browns, rainbows and brook trout.",
 ["Drakes in late June and July.","Tricos on calm August mornings."],
 "National Forest near New Fork Lakes, scattered BLM and state land below. Much is private."+FLOAT,TR,"roaringfork",wid=["PE8G3452SE"])
r("new-fork-lower","New Fork River: Pinedale to the Green",PIN,"Meadow river",5,"Medium","09205000",[200,300,1200,3000],"July and September-October",
 "One of the state's best brown trout floats, with undercut banks and steady hatches.",
 ["Gray drakes and golden stones in late June and July.","Hoppers in August, streamers in fall.","Get off the water when it passes 65-68°F."],
 "WGFD areas at Boulder Bridge, Remmick, Mesa Bridge and Airport."+FLOAT,TR,"roaringfork",wid=["PE8G3451SE","PE8G3450SE"])
r("pine-creek","Pine Creek (Pinedale)",PIN,"Small lake-outlet stream",3.5,"Medium",None,[25,45,250,800],"July-October",
 "Creek from Fremont Lake through the town of Pinedale, with town park access and a fair number of trout per mile.",
 ["Fish the evening caddis in town.","Small nymphs under an indicator before noon."],
 "Pinedale town parks and National Forest near Fremont Lake. Private in between.",TR,"freestone_mid",wid=["PE8G3870SE"],near="09196500")
r("wy-boulder-creek","Boulder Creek",PIN,"Lake-outlet stream",3.5,"Low","09202000",[25,50,250,700],"July-October",
 "Outlet of Boulder Lake with brook trout and rainbows below the dam.",
 ["Pocket-water nymphing below the dam.","Dam releases change quickly. Watch the gauge."],
 "BLM land below Boulder Lake, then private ranches.",TR,"freestone_mid",wid=["PE8G3630SE"])
r("east-fork-new-fork","East Fork River (Pinedale)",PIN,"Freestone meadow",3,"Low","09203500",[30,60,300,900],"July-September",
 "Clear stream off the southern Wind Rivers with brook trout high and browns low.",
 ["Attractors on the forest, hoppers in the ranch meadows."],
 "National Forest above; a WGFD access area lower down. Mostly private in the middle.",TR,"freestone_mid",wid=["PE8G3460SE"])
r("big-sandy-upper","Big Sandy River: upper",PIN,"Small freestone",3.5,"Medium",None,[15,30,150,500],"July-September",
 "Brook trout stream near the Big Sandy trailhead, the main gate to the Cirque of the Towers.",
 ["Small bushy dries in the meadow bends.","A good stop on the way out of the backcountry."],
 "National Forest and BLM land along the Big Sandy road. High clearance helps.",TR,"freestone_highcountry",wid=["GR8G2365SE"],near="09203500")

# ---- Southwest
r("green-fontenelle","Green River: below Fontenelle Dam",SW,"Tailwater",4.5,"Medium","09211200",[500,700,1800,4000],"March-May and September-November",
 "Wide tailwater through Seedskadee refuge with fewer fish but very big ones. Bald eagles, moose and wind.",
 ["Streamers along the cottonwood banks for browns.","Nymph the buckets with leeches, sowbugs and midges.","Hoppers in August. Carry a layer for the wind."],
 "Bureau of Reclamation land below the dam, then Seedskadee National Wildlife Refuge. Both have ramps.",TR,"tailwater_front",wid=["GR8G1010LN","GR8G2010SR"])
r("green-green-river","Green River: Big Sandy to Flaming Gorge",SW,"Large river",3,"Low","09217000",[500,750,2200,5000],"September-November and April",
 "Desert river past the town of Green River. Big browns and rainbows move up from Flaming Gorge.",
 ["Streamers and swung flies in fall.","Kokanee pass through in fall. Check the rules first."],
 "Scott's Bottom and Expedition Island in Green River, plus BLM land.",TR,"freestone_big",wid=["GR8G1010SR"])
r("hams-fork-upper","Hams Fork: above Kemmerer",SW,"Small freestone",3,"Medium","09223000",[25,45,200,700],"July-September",
 "Forest and ranch stream feeding Viva Naughton Reservoir. Fly and lure only between the two reservoirs.",
 ["Streamers between the reservoirs for larger trout.","Dry-dropper on the forest."],
 "Bridger-Teton National Forest at Hams Fork Campground; WGFD access near the reservoirs.",["Two Rivers Fishing Co."],"freestone_mid",wid=["GR8G1296LN"])
r("hams-fork-lower","Hams Fork: below Kemmerer",SW,"Small tailwater",3,"Low","09224000",[15,30,150,400],"May-June and September-October",
 "Brown trout water through Kemmerer and Diamondville toward Opal.",
 ["Small streamers and nymphs under the willows."],
 "Limited to town parks and scattered BLM land. Ask before crossing anything else.",["Two Rivers Fishing Co."],"freestone_meadow",wid=["GR8G1293LN"])
r("smiths-fork","Smiths Fork (Bear River)",SW,"Freestone",4,"Low","10032000",[60,100,350,1000],"July-September",
 "The best place in Wyoming to catch native Bear River cutthroat, with camping and few people.",
 ["Attractor dries anywhere on the forest.","Above Hobble Creek it is flies and lures only."],
 "Bridger-Teton National Forest and BLM land north of Cokeville. Private along the lower river.",["Two Rivers Fishing Co."],"freestone_mid",wid=["PE8B1400LN","PE8B1410LN"])
r("thomas-fork","Thomas Fork",SW,"Small meadow stream",3.5,"Low",None,[10,20,80,250],"July-September",
 "Small, willow-choked stream with native Bear River cutthroat near the Idaho line.",
 ["Short casts, single dry.","Flies and lures only."],
 "National Forest and BLM on Salt Creek and Raymond Mountain; private lower down.",["Two Rivers Fishing Co."],"freestone_highcountry",wid=["PE8B1060LN"],near="10032000")
r("bear-river-evanston","Bear River (Evanston)",SW,"Meadow river",3,"Medium","10016900",[40,75,300,1000],"July and September-October",
 "Winding ranch-country river with cutthroat, browns and rainbows near Evanston.",
 ["Hoppers along cut banks in August.","Often low and warm late in summer."],
 "Bear River State Park and WGFD's Bear River access areas. Otherwise private.",["Two Rivers Fishing Co."],"freestone_meadow",wid=["GR8B1050UA","GR8B1040UA"])
r("blacks-fork","Blacks Fork",SW,"Freestone",3,"Low","09218500",[40,70,280,900],"July-September",
 "Comes off the Uinta Mountains into Bridger Valley. Trout water above Fort Bridger, slow and silty below.",
 ["Dry-dropper near the mountains; streamers lower down."],
 "WGFD Blacks Fork and Meeks Cabin areas. Much of the valley is private.",["Two Rivers Fishing Co."],"freestone_mid",wid=["GR8G1220UA"])
r("fontenelle-creek","Fontenelle Creek",SW,"Small freestone",3,"Low","09210500",[10,25,120,400],"July-September",
 "Small stream from the Wyoming Range to Fontenelle Reservoir.",
 ["Attractor dries on the forest and BLM pieces."],
 "National Forest at the top, broken BLM and private below.",["Two Rivers Fishing Co."],"freestone_mid",wid=["GR8G2700LN"])
r("labarge-creek","La Barge Creek",SW,"Small freestone",3.5,"Low",None,[15,30,120,400],"July-September",
 "Restored for native Colorado River cutthroat on the national forest.",
 ["Small dries in the headwater meadows.","Handle these fish quickly and put them back."],
 "Bridger-Teton National Forest above; private and BLM below.",TR,"freestone_highcountry",wid=["PE8G3030LN"],near="09210500")
r("little-snake","Little Snake River",SW,"Freestone",3,"Low","09255200",[40,80,500,2500],"July and September",
 "Crosses the Colorado line again and again near Baggs and Savery. Trout above, catfish below.",
 ["Nymph the riffles above Savery.","Runoff lasts into June and lows come fast in August."],
 "Mostly private. Use the scattered public pieces, and carry the right state's license.",["Hack's Tackle & Outfitters"],"freestone_mid",wid=["GR8I1015CN"])
r("savery-creek","Savery Creek",SW,"Small tailwater",3,"Low",None,[15,30,120,400],"June-September",
 "Flows from High Savery Reservoir through ranch land, managed for Colorado River cutthroat.",
 ["Small nymphs and caddis below the dam."],
 "State and BLM parcels plus a walk-in fishing area. Ranches are private.",["Hack's Tackle & Outfitters"],"freestone_mid",wid=["GR8I2280CN"],near="09255200")

# ---- Wind River & Lander
r("wind-dubois","Wind River: Dubois",WR,"Freestone",4,"Medium","06218500",[60,100,350,1200],"April and July-October",
 "Red badlands and clear water, with browns, rainbows and cutthroat close to town.",
 ["Pre-runoff streamers and stonefly nymphs in April.","Hoppers and PMDs in summer.","Good on overcast fall days."],
 "WGFD areas around Dubois, including Jakey's Fork, Painted Hills, North and South Parker, Sawmill and Dunoir.",LA,"freestone_mid",wid=["LR8W5010FT"])
r("wind-upper","Wind River: Togwotee to Dubois",WR,"Freestone",3.5,"Low","06218500",[40,70,280,1000],"July-September",
 "Forest water below Togwotee Pass with cutthroat, rainbows and brook trout.",
 ["Dry-dropper through the pockets."],
 "Shoshone National Forest pullouts along US 26/287 and WGFD easements.",LA,"freestone_mid",wid=["LR8W5012FT"])
r("east-fork-wind","East Fork Wind River and Wiggins Fork",WR,"Freestone",4,"Low",None,[70,120,450,1500],"Late July-September",
 "Remote Yellowstone cutthroat drainage in Absaroka country. Every cutthroat goes back.",
 ["Attractors and hoppers. The fish aren't fussy.","Colors up after storms.","Bear spray, always."],
 "WGFD Spence/Moriarty and Inberg/Roy habitat areas (closed in winter for elk) and Shoshone National Forest.",LA,"freestone_mid",wid=["LR8W6325FT"],near="06218500")
r("wiggins-fork","Wiggins Fork",WR,"Freestone",4,"Low",None,[50,90,350,1200],"Late July-September",
 "Gravelly cutthroat river that runs from Double Cabin to the East Fork.",
 ["Big dries along the cobble bars."],
 "Shoshone National Forest from Double Cabin Campground; WGFD land lower down.",LA,"freestone_mid",wid=["LR8W6330FT"],near="06218500")
r("wind-reservation","Wind River: reservation",WR,"Large river",3.5,"Low","06227600",[200,350,1500,5000],"April and August-September",
 "The Wind below Dubois country, on the Wind River Indian Reservation. Trout above Diversion Dam; sauger, ling and trout below.",
 ["Streamers for browns and rainbows.","Irrigation pulls the lower river down in summer."],
 "Tribal fishing permit and recreation stamp required, not a Wyoming license. Open April 1 to September 30. Private and fenced land needs the owner's permission.",LA,"freestone_big",nhd=["Wind River"],start=(43.4300,-109.4400),end=(43.0100,-108.3850),species=["Brown trout","Rainbow trout","Mountain whitefish","Sauger","Burbot"],res=1)
r("wind-river-canyon","Wind River Canyon",WR,"Tailwater canyon",4.5,"Medium",None,[600,900,3000,6000],"Year-round; best March-May and fall",
 "Deep canyon below Boysen Dam with some of the largest rainbows and browns in the state.",
 ["Heavy nymph rigs: stoneflies, leeches, sowbugs.","Streamers from the bank on cloudy days.","Swift and boulder-filled. Wade with care."],
 "East bank only, with a tribal permit and stamp. The west bank is closed all year. Pullouts on US 20; guided floats run through a tribal outfitter.",TH,"tailwater_front",wid=["LR8W5005FT"],near="06274300",res=1)
r("popo-agie-north","North Fork Popo Agie River",WR,"Freestone",4,"Low",None,[40,80,350,1200],"July-October",
 "Blue Ribbon stream north of Lander with browns, rainbows and whitefish.",
 ["Caddis and yellow sallies in July.","Streamers under cut banks in fall."],
 "WGFD North Popo Agie access. Part of the river borders the reservation, where a tribal permit applies.",LA,"freestone_mid",wid=["LR8W5620FT"],near="06228350",res=2)
r("popo-agie-middle","Middle Fork Popo Agie River",WR,"Freestone",3.5,"Medium",None,[35,70,350,1200],"July-October",
 "Runs through Sinks Canyon, disappears into a cave and comes back up at the Rise. Good roadside pocket water near Lander.",
 ["Attractor dry-dropper through the pockets.","Don't fish from the Rise down to the canyon road bridge. That stretch is closed all year."],
 "Sinks Canyon State Park, Shoshone National Forest and Lander city parks.",LA,"freestone_mid",wid=["LR8W5506FT","LR8W5505FT"],near="06228350")
r("popo-agie-little","Little Popo Agie River",WR,"Freestone",3.5,"Low",None,[20,40,200,800],"July-October",
 "Quiet canyon and ranch stream south of Lander with plenty of browns.",
 ["Hoppers along the grass banks.","Small nymphs in the canyon pools."],
 "WGFD Little Popo Agie access areas off US 287 and National Forest above. Private elsewhere.",LA,"freestone_mid",wid=["LR8W5366FT"],near="06228350")
r("sweetwater","Sweetwater River",WR,"High-desert meadow stream",3.5,"Low","06638090",[12,25,120,400],"June and September",
 "Sagebrush stream along the Oregon Trail with browns that hide under every bend.",
 ["Hoppers and small streamers tight to the grass.","Gets low and warm in midsummer."],
 "BLM land near Sweetwater Station and South Pass, plus walk-in fishing areas. Ranch land is private.",LA,"freestone_meadow",wid=["LR8N4400FT","LR8N4350FT"])
r("torrey-creek","Torrey Creek",WR,"Lake-linked stream",3.5,"Medium",None,[30,60,250,700],"June-October",
 "Links the Torrey, Ring and Trail lakes near Dubois, with browns and rainbows between them.",
 ["Streamers near the lake inlets in fall."],
 "Whiskey Basin Wildlife Habitat Area and National Forest.",LA,"freestone_mid",wid=["LR8W6680FT"],near="06218500")

# ---- Cody & Bighorn Basin
r("north-fork-shoshone","North Fork Shoshone River",COD,"Freestone",4.5,"High","06279940",[180,280,900,2200],"July-October, and late March to April 14",
 "Roadside river between Cody and Yellowstone. Big rainbows and cutthroat run up from Buffalo Bill Reservoir in spring.",
 ["Stonefly nymphs before and after runoff.","Hoppers and dry-dropper in August.","By winter many fish have dropped back to the reservoir."],
 "Shoshone National Forest along US 14/16/20, plus WGFD areas near Wapiti. Grizzly country.",CY,"freestone_big",wid=["CY8H1490PK"])
r("south-fork-shoshone","South Fork Shoshone River",COD,"Freestone",4.5,"Low","06280300",[90,150,600,1800],"March-April and July-November",
 "Quieter than the North Fork and often the better winter bet around Cody.",
 ["Stoneflies, perdigons and small buggers in cold water.","Green drakes and yellow sallies in summer.","Irrigation nearly dries the lower end by August. Fish above Twin Creek."],
 "WGFD Houlihan/Bobcat, Andy Martin and Twin Creek areas; National Forest above. Private stretches between.",CY,"freestone_mid",wid=["CY8H1257PK","CY8H1250PK"])
r("shoshone-cody","Shoshone River: Cody",COD,"Tailwater",4.5,"Medium",None,[200,350,1300,2500],"Year-round; best March-May and fall",
 "Tailwater below Buffalo Bill Dam that runs right through Cody, with heavy browns, rainbows and cutthroat.",
 ["Midges, pheasant tails, worms and leeches under an indicator.","BWOs on mild winter and spring afternoons.","Flows drop to about 200 cfs in winter. Don't walk on redds."],
 "Belfry Bridge, Corbett Bridge, Corbett Dam and other WGFD areas.",CY,"tailwater_front",wid=["CY8H1095PK","CY8H1094PK"],near="06285100")
r("shoshone-willwood","Shoshone River: Willwood",COD,"Tailwater",4,"Low",None,[200,350,1300,2500],"Spring and fall",
 "Below Willwood Dam, with fewer anglers and good browns. Sediment releases from the dam sometimes muddy it.",
 ["Leeches and worms when it's stained.","Streamers on dark days."],
 "WGFD Willwood, Willwood Dam and Cooper Lane areas.",CY,"tailwater_front",wid=["CY8H1092PK"],near="06285100")
r("shoshone-lovell","Shoshone River: Lovell",COD,"Warming river",2.5,"Low","06285100",[250,400,1300,3000],"Spring and fall",
 "Slower water toward Bighorn Lake with browns, a few rainbows and channel catfish.",
 ["Bait or streamers in the deep bends."],
 "Penrose Dam access and Yellowtail Wildlife Habitat Area.",CY,"warm_mixed",wid=["CY8H1090BN"])
r("clarks-fork-upper","Clarks Fork: upper",COD,"High-country freestone",4.5,"Low","06207500",[180,280,1200,4000],"Mid July-September",
 "Mountain river along the Beartooth and Chief Joseph highways, above the canyon. Cutthroat, brook trout and rainbows.",
 ["Attractor dries all day in August.","Pockets hold more fish than they look."],
 "Shoshone National Forest off WY 296 and US 212.",CY,"freestone_highcountry",wid=["CY8R2024PK"])
r("clarks-fork-lower","Clarks Fork: canyon mouth to Montana",COD,"Freestone",3.5,"Low","06207500",[180,280,1200,4000],"March-April and August-October",
 "Cobble river from the canyon mouth past Clark, flies and lures only.",
 ["Streamers before runoff.","Hoppers and stonefly nymphs in late summer."],
 "A string of WGFD areas, including Clark Canyon, Bluff, Hillside, Germans Rest, Beartooth Ranch and Hatchery Bridge.",CY,"freestone_big",wid=["CY8R2020PK"])
r("sunlight-creek","Sunlight Creek",COD,"Mountain meadow stream",4,"Medium",None,[40,70,300,900],"Late July-September",
 "Cutthroat and brook trout in Sunlight Basin.",
 ["Small attractors and hoppers.","Bears use the creek bottom. Make noise."],
 "Sunlight Wildlife Habitat Area and Shoshone National Forest.",CY,"freestone_highcountry",wid=["CY8R2500PK","CY8R2480PK"],near="06207500")
r("crandall-creek","Crandall Creek",COD,"Mountain freestone",3.5,"Low",None,[40,70,300,900],"Late July-September",
 "Yellowstone cutthroat stream off the Absarokas.",["Walk up the trail and fish dries back down."],
 "Shoshone National Forest off WY 296.",CY,"freestone_highcountry",wid=["CY8R3375PK"],near="06207500")
r("greybull-upper","Greybull River: upper",COD,"Freestone",4,"Low",None,[70,120,450,1500],"Late July-September",
 "A stronghold for native Yellowstone cutthroat above Meeteetse.",
 ["Hoppers and attractors in the braided flats."],
 "Shoshone National Forest above; large private ranches below.",CY,"freestone_highcountry",wid=["CY8H2425PK"],near="06280300")
r("wood-river","Wood River",COD,"Freestone",3.5,"Low",None,[40,70,250,800],"Late July-September",
 "Cutthroat stream past the old Kirwin road southwest of Meeteetse.",["Dry-dropper through the pockets."],
 "Shoshone National Forest near Brown Mountain and Wood River campgrounds.",CY,"freestone_highcountry",wid=["CY8H2420PK"],near="06280300")
r("bighorn-thermopolis","Bighorn River: Thermopolis",COD,"Tailwater",5,"High",None,[600,900,2800,5500],"Year-round; best March-May and October-November",
 "Wide tailwater from the Wedding of the Waters down past Thermopolis. Lots of thick-bodied browns and rainbows, and it rarely freezes.",
 ["Sowbugs, midges and small baetis all winter.","Tricos and PMDs in summer.","Weeds get thick by August."],
 "WGFD Wedding of the Waters and Hot Springs State Park ramps. Easy floats; many private banks."+FLOAT,TH,"tailwater_front",wid=["CY8H1005HS"],near="06274300")
r("bighorn-worland","Bighorn River: Black Mountain to Worland",COD,"Cooling to warmwater river",3,"Low",None,[600,900,2800,5500],"Spring and fall",
 "The trout water fades into warmwater. Fewer fish, larger average size and almost nobody around.",
 ["Streamers for browns; bait for ling and catfish after dark."],
 "WGFD sites including Longwell, Skelton, Sorensen, McCarthy and Wakely.",TH,"warm_mixed",wid=["CY8H1003HS","CY8H1003WE"],near="06274300")
r("bighorn-lower","Bighorn River: Worland to Bighorn Lake",COD,"Warmwater river",2.5,"Low","06274300",[600,900,2800,6000],"May-September",
 "Slow, wide and often muddy. Channel catfish, sauger, ling and a rare native sturgeon.",
 ["Cut bait on the bottom of outside bends for catfish.","Jigs for sauger in spring and fall."],
 "Walk-in fishing areas, Yellowtail Wildlife Habitat Area and town ramps.",TH,"warm_river",wid=["CY8H1001WE","CY8H1001BN"])
r("tensleep-creek","Tensleep Creek",COD,"Canyon freestone",4,"Medium",None,[30,60,220,700],"July-October",
 "Tumbles down Tensleep Canyon off the west side of the Bighorns, with rainbows above and browns below.",
 ["Pocket-hop with a dry-dropper.","Fish the evening caddis near the hatchery."],
 "Bighorn National Forest off US 16. Private below the canyon.",SH,"freestone_mid",wid=["CY8H3380WE","CY8H3370WE"],near="06278300")
r("paintrock-creek","Paintrock Creek",COD,"Canyon freestone",4,"Low",None,[30,60,250,800],"July-October",
 "Hike-in canyon near Hyattville with colorful walls and strong trout numbers.",
 ["Stonefly nymphs and hoppers.","Hot by midday in July. Start early."],
 "BLM and state land by trail in the canyon, open part of the year across private ground. Check signs. Private below.",SH,"freestone_mid",wid=["CY8H3090BN","CY8H3080BN"],near="06278300")
r("medicine-lodge","Medicine Lodge Creek",COD,"Small freestone",3.5,"Medium",None,[12,25,90,300],"June-October",
 "Shaded brown trout creek beside an archaeological site, with an easy campground.",
 ["Short casts under the box elders with ants and beetles."],
 "Medicine Lodge Archaeological Site and state habitat area.",SH,"freestone_mid",wid=["CY8H3120BN"],near="06278300")
r("shell-creek","Shell Creek",COD,"Freestone",4,"Medium","06278300",[20,40,150,500],"July-October",
 "Drops off the Bighorns past Shell Falls. Pocket water in the canyon and browns in the farm country.",
 ["Attractor dries in the canyon.","The gauge sits high in the drainage, so the lower creek runs larger in summer and lower when irrigation starts."],
 "Bighorn National Forest along US 14. Below the canyon is mostly private.",SH,"freestone_mid",wid=["CY8H2045BN"])
r("nowood","Nowood River",COD,"Slow prairie river",2.5,"Low",None,[40,70,300,1200],"May-June and September",
 "Muddy ranch river with browns in the upper end and catfish below.",["Bait for catfish; streamers above Ten Sleep when it clears."],
 "Nearly all private. Use the Mills and walk-in fishing areas, or ask.",SH,"warm_mixed",wid=["CY8H3040WE","CY8H3040BN"],near="06274300")

# ---- Bighorns & Northeast
r("north-tongue","North Tongue River",BH,"Mountain meadow stream",4.5,"High",None,[20,35,140,500],"Late June-September",
 "Easy-walking meadow stream on top of the Bighorns, with cutthroat, rainbows and brook trout. Watch for moose.",
 ["Hoppers, ants and yellow sallies.","Above Burgess Road every trout goes back, flies and lures only.","Stay low. There's no cover."],
 "Bighorn National Forest along US 14A and forest roads.",SH,"freestone_highcountry",wid=["SN8T3030SN"],near="06318500")
r("south-tongue","South Tongue River",BH,"Mountain freestone",4,"Medium",None,[25,45,180,600],"July-September",
 "Pocket water and pools through the timber near Prune Creek, with more trout per mile than most streams up here.",
 ["Attractor dry-dropper.","Fish away from the campgrounds."],
 "Bighorn National Forest off US 14.",SH,"freestone_highcountry",wid=["SN8T2600SN"],near="06318500")
r("tongue-canyon","Tongue River Canyon",BH,"Canyon freestone",4.5,"Medium",None,[60,100,350,1200],"April and July-October",
 "Steep limestone canyon near Dayton with rainbows and browns. A trail follows the river.",
 ["Heavy stonefly nymphs in the plunge pools.","Hoppers from late July.","Rattlesnakes on the lower trail."],
 "WGFD Tongue River Canyon access and Bighorn National Forest.",SH,"freestone_mid",wid=["SN8T1104SN","SN8T1102SN"],near="06318500")
r("tongue-lower","Tongue River: Ranchester to Montana",BH,"Warmwater river",2.5,"Low",None,[80,140,500,1800],"May-September",
 "Smallmouth, sauger and channel catfish in slow prairie bends.",["Tubes and crayfish patterns around rock.","Bait at dusk for catfish."],
 "Connor Battlefield, Kleenburn and Acme areas. Otherwise private.",SH,"warm_river",wid=["SN8T1100SN"],near="06317000")
r("little-bighorn","Little Bighorn River",BH,"Mountain freestone",4,"Low",None,[40,70,250,800],"July-September",
 "Remote canyon stream at the north end of the Bighorns, with rainbows, cutthroat and brook trout.",
 ["Dry-dropper all day. Few fish have seen a fly."],
 "Bighorn National Forest by steep trail. The canyon mouth crosses private land.",SH,"freestone_highcountry",wid=["SN8E4010SN","SN8E4015SN"],near="06318500")
r("big-goose","Big Goose Creek",BH,"Freestone",3,"Low",None,[20,40,160,600],"July-September",
 "Falls out of the Bighorns toward Sheridan. Good canyon water, short public access.",["Pocket-water nymphing."],
 "National Forest above the canyon; city pathways in Sheridan. Private between.",SH,"freestone_mid",wid=["SN8T1155SN","SN8T1150SN"],near="06318500")
r("wy-clear-creek","Clear Creek (Buffalo)",BH,"Freestone",3.5,"Medium","06318500",[20,40,150,600],"May and July-October",
 "Runs through downtown Buffalo with a walking path the whole way.",["Caddis in the evening from the town path.","Small nymphs in winter."],
 "Clear Creek Trail in Buffalo and National Forest up US 16.",SH,"freestone_mid",wid=["SN8P4266JN","SN8P4260JN"])
r("piney-creek","Piney Creek",BH,"Freestone",3,"Low",None,[20,40,150,600],"July-October",
 "Brown trout stream near Story and Kearny.",["Hoppers in the ranch meadows with permission."],
 "Mostly private; a walk-in fishing area and the Story hatchery area are the ways in.",SH,"freestone_mid",wid=["SN8P4350JN","SN8P4345SN"],near="06318500")
r("middle-fork-powder","Middle Fork Powder River",BH,"Canyon freestone",5,"Low","06309200",[12,22,80,300],"June-October",
 "Hole-in-the-Wall country. Blue Ribbon canyon water with wild browns and rainbows, and a hard climb out.",
 ["Dry-dropper with small stonefly nymphs.","Bring water and go with a partner. The canyon is steep."],
 "BLM's Middle Fork area and Ed O. Taylor habitat area west of Kaycee. High clearance roads, impassable when wet.",SH,"freestone_mid",wid=["SN8P6490JN","SN8P6485JN"])
r("north-fork-powder","North Fork Powder River",BH,"Canyon freestone",4,"Low",None,[8,15,60,250],"June-October",
 "Small, productive canyon stream below Dullknife Reservoir.",["Short-line nymphs through the pools."],
 "Steep hike from BLM and state land off Hazelton Road. Private in places.",SH,"freestone_mid",wid=["SN8P6400JN","SN8P6395JN"],near="06309200")
r("powder-river","Powder River",BH,"Prairie river",1.5,"Low","06317000",[60,120,600,3000],"May-June",
 "Shallow, silty prairie river with channel catfish and native sturgeon. More of a curiosity than a destination.",["Cut bait in the few deep holes after a rise."],
 "Bridges and scattered BLM land. Nearly all private.",SH,"plains_river",wid=["SN8P4208JN"])
r("sand-creek","Sand Creek (Black Hills)",BH,"Spring creek",5,"Medium",None,[10,15,40,80],"Year-round",
 "Limestone spring creek at Ranch A with thousands of small wild browns per mile. It stays near 50°F all year.",
 ["Tiny dries and scuds on light tippet.","Creep up on every pool.","A great winter option in the northeast."],
 "Ranch A state land and Black Hills National Forest south of Beulah. Flies and lures only through Ranch A.",SH,"tailwater_front",wid=["SN8F2488CK","SN8F2487CK"],spring=1)
r("sand-creek-lower","Sand Creek: below Ranch A",BH,"Spring creek",3.5,"Low",None,[10,15,45,90],"Year-round",
 "Lower Sand Creek toward Beulah and the South Dakota line. Good browns, little public water.",["Scuds and small nymphs."],
 "WGFD Sand Creek access near Beulah. Private otherwise.",SH,"tailwater_front",wid=["SN8F2485CK"],spring=1)
r("belle-fourche","Belle Fourche River: below Keyhole",BH,"Warmwater river",2.5,"Low","06426500",[10,25,250,1500],"May-September",
 "Catfish and smallmouth below Keyhole Dam, past Devils Tower.",["Bait on the bottom at dusk.","Jigs and crankbaits below the dam."],
 "Keyhole State Park, Devils Tower National Monument and road crossings. Mostly private. The gauge is above the reservoir.",SH,"warm_river",wid=["SN8F2005CK"])

# ---- North Platte
r("np-northgate","North Platte: state line to Bennett Peak",SE,"Freestone canyon",4.5,"Medium","06620000",[130,220,900,2500],"July-September",
 "Leaves Colorado through Northgate Canyon and Sixmile Gap. Wilderness water with wild browns and rainbows.",
 ["Golden stones and salmonflies as runoff drops.","Hoppers and tricos in August.","Northgate rapids are Class III-IV at high water."],
 "Medicine Bow National Forest at Sixmile Gap, Pickaroon and Pike Pole; BLM at Bennett Peak.",SA,"north_platte",wid=["LE8N1024CN"],start=(41.0000,-106.3500),end=(41.2650,-106.5700))
r("np-saratoga","North Platte: Bennett Peak to Saratoga",SE,"Large freestone",4.5,"Medium","06630000",[250,450,1800,5000],"July and September-October",
 "Blue Ribbon float water through ranch country to Saratoga. Flies and lures only, no motors.",
 ["PMDs, caddis and golden stones in July.","Too warm for afternoon fishing in hot summers. Quit by noon.","The gauge is far downstream and includes the Encampment, so expect less water here."],
 "BLM at Bennett Peak and Corral Creek, WGFD Treasure Island, and Saratoga."+FLOAT,SA,"north_platte",wid=["LE8N1024CN"],start=(41.2650,-106.5700),end=(41.4550,-106.8030))
r("np-pick-bridge","North Platte: Saratoga to Fort Steele",SE,"Large freestone",4,"Low","06630000",[250,450,1800,5000],"July and September-October",
 "Wider and slower below Saratoga, with fewer boats and big browns.",
 ["Streamers in fall.","Tricos on late summer mornings."],
 "WGFD Foote, Pick Bridge, Sanger and Fort Steele areas."+FLOAT,SA,"north_platte",wid=["LE8N1022CN","LE8N1021CN"])
r("miracle-mile","Miracle Mile",NPC,"Tailwater",5,"High",None,[400,500,2000,4000],"October-December and March-May",
 "Five miles below Kortes Dam with large browns, rainbows and cutbows. Lake-run fish from Pathfinder join them in spring and fall.",
 ["Leeches, worms and stonefly nymphs; streamers stripped or swung.","Midges and baetis in winter.","Releases can jump in minutes. Don't get cut off."],
 "Public land on both sides with primitive camping. Long gravel roads that drift shut in winter.",CA,"tailwater_platte",wid=["CR8N1017CN"])
r("fremont-canyon","Fremont Canyon and Cardwell",NPC,"Tailwater",4.5,"Medium",None,[70,75,400,1500],"Year-round",
 "Short tailwater below Pathfinder Dam with some of the biggest trout on the Platte.",
 ["Small BWO and midge patterns on long leaders.","Bring many sizes. These fish get picky.","Winter flow is usually about 75-80 cfs."],
 "Cardwell and the canyon access off County Road 408 (Bureau of Reclamation).",CA,"tailwater_platte",wid=["CR8N1016NA"])
r("grey-reef","Grey Reef",NPC,"Tailwater",5,"Very high","06642000",[400,450,2500,4500],"March-May and September-November; good all winter",
 "Wyoming's best-known tailwater, with thousands of trout per mile from Gray Reef Dam down toward Casper.",
 ["Leeches, worms and eggs in spring, tricos and PMDs in summer.","Midges and baetis in the slow tailouts all winter.","Flushing flows run for several days in late March. Check dates before you go."],
 "WGFD, BLM and Reclamation sites at Gray Reef, Lusby, Government Bridge and Pete's Draw. Many private banks."+FLOAT,CA,"tailwater_platte",wid=["CR8N1015NA","CR8N1014NA"])
r("np-casper","North Platte: Casper",NPC,"Tailwater",4,"Medium","06642000",[400,450,2500,4500],"Year-round",
 "The river through town, rebuilt over the last decade, with good trout and a paved trail beside it.",
 ["Same bugs as Grey Reef with far fewer boats.","Streamers around the rebuilt riffles."],
 "Robertson Road, Paradise Valley, Morad Park, Wyoming Boulevard and the Platte River Trails.",CA,"tailwater_platte",wid=["CR8N1013NA","CR8N1012NA"])
r("np-glenrock","North Platte: Glenrock",NPC,"Lower tailwater",3.5,"Low","06642000",[400,500,2500,5000],"Fall through spring",
 "The downstream end of the trout water, with fewer but larger browns and rainbows.",["Streamers and big nymphs along the cut banks."],
 "WGFD Rochelle, Big Muddy and Rabbit Hill areas.",CA,"tailwater_platte",wid=["CR8N1012CE"])
r("np-douglas","North Platte: Douglas to Glendo",NPC,"Warmwater river",2.5,"Low","06652000",[400,600,2800,6000],"April-June and fall",
 "Walleye run up from Glendo in spring. Channel catfish hold through summer.",
 ["Jigs and minnow plugs in April.","Bait in the deep bends after dark in summer."],
 "WGFD South Douglas, Bixby, Sechrist and Powder Horn areas, and Douglas city parks.",CA,"warm_river",wid=["CR8N1010CE"])
r("np-guernsey","North Platte: Glendo to Guernsey",NPC,"Tailwater canyon",3.5,"Low",None,[25,200,3500,7000],"October-March and early summer",
 "Canyon water below Glendo Dam with trout, walleye and catfish. Flows swing from a trickle in winter to thousands of cfs in summer.",
 ["Winter pools hold stacked-up trout.","Summer: drift or anchor bait for walleye and catfish."],
 "Glendo State Park, WGFD Wendover and Guernsey areas."+FLOAT,CA,"warm_mixed",wid=["CR8N1008PE"],near="06652000")
r("np-torrington","North Platte: Torrington",SE,"Warmwater river",2,"Low","06657000",[50,150,1500,5000],"Spring and fall",
 "Shallow, sandy river to Nebraska with channel catfish and a few stocked trout.",["Bait in the deeper bends."],
 "Rawhide Wildlife Habitat Area and Torrington. Otherwise private.",["Four Seasons Anglers"],"plains_river",wid=["CR8N1005GN"])
r("deer-creek","Deer Creek (Glenrock)",NPC,"Canyon freestone",4,"Low","06646000",[8,15,70,300],"May-June and September-October",
 "Blue and Red Ribbon stream from the Laramie Range with wild browns and rainbows.",["Small nymphs and hoppers in the canyon pools."],
 "WGFD Deer Creek Canyon area and scattered BLM land. Private elsewhere; bring a map.",CA,"freestone_mid",wid=["CR8N4660CE","CR8N4665CE"])
r("laprele-creek","La Prele Creek",NPC,"Small freestone",3,"Low",None,[8,15,60,250],"May-October",
 "Rainbow stream near Ayres Natural Bridge west of Douglas.",["Ants and small nymphs under the shade."],
 "Ayres Natural Bridge Park (seasonal) and National Forest above. Mostly private.",CA,"freestone_mid",wid=["CR8N3060CE"],near="06646000")

# ---- Snowy Range & SE
r("encampment-lower","Encampment River: Riverside to the Platte",SE,"Freestone",4.5,"Medium","06625000",[60,120,500,2000],"July and September-October",
 "Blue Ribbon browns and rainbows in clear, fast water. Flies and lures only.",
 ["Caddis, PMDs and golden stones in July.","Quit by noon in hot spells; Game and Fish asks for it most summers."],
 "WGFD Baggot Rocks area and a few BLM pieces."+FLOAT,SA,"north_platte",wid=["LE8N6620CN"])
r("encampment-canyon","Encampment River: canyon",SE,"Wilderness freestone",4,"Low","06623800",[40,80,350,1500],"July-September",
 "Trail-access canyon through the Encampment River Wilderness.",
 ["High-stick pocket water with stoneflies.","Rattlesnakes and ticks low down in early summer."],
 "Medicine Bow National Forest and BLM trail from the campground south of Encampment.",SA,"freestone_mid",wid=["LE8N6630CN"])
r("laramie-upper","Laramie River: upper",SE,"Meadow freestone",4,"Medium",None,[50,90,350,1500],"July-October",
 "Blue Ribbon browns from the Colorado line past Jelm and Woods Landing.",
 ["Hoppers along the willow bends.","Streamers in October."],
 "WGFD easements and state land near Jelm and Woods Landing.",LR,"freestone_meadow",wid=["LE8N1215AY"],near="06660000")
r("laramie-plains","Laramie River: plains",SE,"Meadow river",3,"Low","06660000",[20,40,250,1000],"Spring and fall",
 "Slow bends across the Laramie Plains with solid browns in low numbers.",["Streamers on windy, cloudy days."],
 "WGFD Monolith Ranch access and the Laramie greenbelt. Private elsewhere.",LR,"freestone_meadow",wid=["LE8N1211AY"])
r("little-laramie","Little Laramie River",SE,"Meadow freestone",4,"Low",None,[20,45,200,900],"July-October",
 "Snowy Range stream near Centennial with many browns.",["Small dries and hoppers to undercut banks."],
 "WGFD easements near Centennial and National Forest on the forks. Private below.",LR,"freestone_meadow",wid=["LE8N1620AY"],near="06632400")
r("douglas-creek","Douglas Creek",SE,"Forest stream",4,"Medium",None,[8,15,70,300],"June-October",
 "Below Rob Roy Reservoir, through the Platte River Wilderness, with browns, brook trout and rainbows.",
 ["Caddis and attractor dries.","Dam releases keep it cool in summer."],
 "Medicine Bow National Forest roads and trail.",LR,"freestone_highcountry",wid=["LE8N7680AY"],near="06632400")
r("medicine-bow-river","Medicine Bow River",SE,"Freestone",3,"Low","06630465",[15,30,150,600],"July-September",
 "Off the north end of the Snowies toward Elk Mountain. Brook trout high, browns low.",["Attractors on the forest."],
 "Medicine Bow National Forest near Bow River Campground. Private below.",LR,"freestone_mid",wid=["LE8N5380CN","LE8N5390CN"])
r("rock-creek","Rock Creek (Arlington)",SE,"Mountain freestone",3.5,"Low","06632400",[12,25,120,700],"July-September",
 "Canyon trail stream with brook trout and rainbows.",["Hike past the first mile and fish dries."],
 "Medicine Bow National Forest trail from Arlington, off I-80.",LR,"freestone_highcountry",wid=["LE8N5785CN"])
r("middle-crow","Middle Crow Creek",SE,"Small forest stream",3,"Medium",None,[3,6,25,100],"May-October",
 "Brook trout and browns in the beaver ponds between Cheyenne and Laramie.",["Short rod, small dry, quiet feet."],
 "Medicine Bow National Forest at Vedauwoo and Curt Gowdy State Park.",LR,"freestone_highcountry",wid=["LE8O8640LE"],near="06660000")
r("north-laramie","North Laramie River",SE,"Canyon freestone",3.5,"Low",None,[8,15,70,300],"May-October",
 "Out-of-the-way Laramie Range stream with browns, rainbows and brook trout.",["Hoppers, and nymphs in the granite pools.","Rattlesnakes in the canyon."],
 "North Laramie River Trail (Albany County land) and National Forest. Broken private land.",LR,"freestone_mid",wid=["LE8N1311AY"],near="06646000")
