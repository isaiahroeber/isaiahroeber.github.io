# Curated Colorado lakes and reservoirs. wc = CPW Fishing Atlas WATERCODE (species, ice-fishing flag,
# elevation, regs and outline are pulled from CPW at build time). kind: reservoir | natural | alpine.
# Keep claims general; CPW data supplies species and special regulations.

SPFR, CEN, GSW, NNW = "South Platte & Front Range", "Central Mountains", "Gunnison & Southwest", "North & Northwest"
ALPINE_WINTER = "Snowbound most of the year: trails are usually snow-covered from about November into June and many approaches cross avalanche terrain."

L = []
def lk(**k): L.append(k)

# ------------------------------------------------------------------ SOUTH PLATTE & FRONT RANGE
lk(id="spinney-res", wc="82583", name="Spinney Mountain Reservoir", region=SPFR, kind="reservoir", gm=True, rating=5,
   summary="Gold Medal reservoir in South Park, famous for heavy rainbows and cutbows plus northern pike. Fishing is best in the weeks after ice-off and again in fall.",
   tips=["Ice-off (late April-May): strip leeches and small streamers along drop-offs, or hang chironomids under an indicator in 8-15 ft.",
         "Summer: callibaetis and damsels on calm mornings; wind is the norm by noon, so fish the windward bank.",
         "Pike: big streamers or spoons in the weedy bays after ice-off."],
   access="State park (park pass required). Boat ramps and shore access around the reservoir.",
   best="Late April-June and September-October", shops=["Royal Gorge Anglers", "Anglers All", "Angler's Covey"])
lk(id="elevenmile-res", wc="81771", name="Elevenmile Reservoir", region=SPFR, kind="reservoir", rating=4.5,
   summary="Big, windy South Park reservoir with trout, kokanee and pike. One of the Front Range's busiest ice-fishing lakes.",
   tips=["Ice: jig small spoons or tubes tipped with a mealworm for trout; kokanee hold deeper over the old river channel.",
         "Open water: trolling for kokanee in summer; shore anglers do well at ice-off on the coves.",
         "Pike move shallow right after ice-off."],
   access="State park (park pass required). Campgrounds and several boat ramps; open year-round for ice fishing.",
   best="Ice season and spring", shops=["Royal Gorge Anglers", "Angler's Covey"])
lk(id="antero-res", wc="79764", name="Antero Reservoir", region=SPFR, kind="reservoir", rating=4,
   summary="Shallow, fertile South Park reservoir that grows trout fast. Wind and water level drive everything here.",
   tips=["Chironomids and leeches under an indicator early in the season; scuds year-round.",
         "Ice: small jigs near bottom in 6-12 ft."],
   access="Denver Water reservoir with shore access off US 285; check posted rules for boating and seasons.",
   best="Spring and fall", shops=["Royal Gorge Anglers", "Anglers All"])
lk(id="tarryall-res", wc="80008", name="Tarryall Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="State wildlife area reservoir in a quiet valley with stocked trout and pike.",
   tips=["Pike on spoons and streamers along the weedlines in late spring.",
         "Trout on small jigs through the ice near the dam."],
   access="Tarryall Reservoir State Wildlife Area; follow SWA rules (license or SWA pass).",
   best="Spring and fall", shops=["Angler's Covey"])
lk(id="jefferson-lake", wc="79815", name="Jefferson Lake", region=SPFR, kind="natural", rating=3,
   summary="Drive-to high lake below the Continental Divide with stocked and wild trout.",
   tips=["Shore-cast small spinners or a fly-and-bubble from the dam and rocky points.",
         "Evening rises in summer: small dark dries."],
   access="Pike National Forest; Jefferson Lake Road is a seasonal forest road, so check road status before a winter trip.",
   best="July-September", shops=["Anglers All"])
lk(id="georgetown-lake", wc="56970", name="Georgetown Lake", region=SPFR, kind="reservoir", rating=3,
   summary="Easy roadside lake off I-70 with stocked rainbows and a popular winter ice-fishing scene.",
   tips=["Ice: small spoons, jigs or PowerBait near bottom.",
         "Open water: shore fishing with spinners or a fly-and-bubble."],
   access="Town of Georgetown; shore access and parking right off I-70.",
   best="Ice season and spring", shops=["Golden Fly Shop", "Front Range Anglers"])
lk(id="evergreen-lake", wc="54825", name="Evergreen Lake", region=SPFR, kind="reservoir", rating=2.5,
   summary="Small foothills town lake with stocked trout. In winter part of the lake is used for skating, so follow posted ice rules.",
   tips=["Small spinners and worms from the dam and boardwalk.", "Ice: only where the park allows it and only on safe ice."],
   access="Evergreen Park & Recreation District; shore access around the lake.",
   best="Spring and fall", shops=["Blue Quill Angler"])
lk(id="chatfield-res", wc="54306", name="Chatfield Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="Busy metro state park reservoir with walleye, bass, perch, trout and more.",
   tips=["Walleye: jigs and crankbaits along rocky points at dawn and dusk in spring.",
         "Trout in cooler months from shore near the inlets and dam."],
   access="State park (park pass required). Multiple ramps and shore access.",
   best="Spring and fall", shops=["Trouts Fly Fishing"])
lk(id="cherry-creek-res", wc="52580", name="Cherry Creek Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="Metro state park reservoir known for walleye, wipers and stocked trout.",
   tips=["Wipers chase shad in late summer: watch for surface boils and throw white swimbaits or streamers.",
         "Walleye on jigs and crawler harnesses in spring."],
   access="State park (park pass required). Boat ramps and shore access.",
   best="Spring and late summer", shops=["Trouts Fly Fishing"])
lk(id="standley-lake", wc="53532", name="Standley Lake", region=SPFR, kind="reservoir", rating=3,
   summary="Westminster water-supply reservoir with walleye, trout, bass and tiger muskie.",
   tips=["Walleye on jigs along the dam riprap in spring.", "Trout from shore in cool months."],
   access="City of Westminster regional park; separate city permits and seasons apply.",
   best="Spring and fall", shops=["Front Range Anglers"])
lk(id="horsetooth-res", wc="55168", name="Horsetooth Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="Deep foothills reservoir west of Fort Collins with walleye, smallmouth and trout.",
   tips=["Smallmouth on tubes and swimbaits along rocky shorelines in late spring.",
         "Walleye at dawn and dusk; trout deep in summer."],
   access="Larimer County Natural Resources (county permit required). Several boat ramps.",
   best="May-June and September-October", shops=["St. Peter's Fly Shop"])
lk(id="carter-lake", wc="54255", name="Carter Lake", region=SPFR, kind="reservoir", rating=3,
   summary="Foothills reservoir with walleye, trout, kokanee and smallmouth.",
   tips=["Kokanee by trolling in summer.", "Walleye along points and the dam at low light."],
   access="Larimer County Natural Resources (county permit required).",
   best="Spring and summer", shops=["St. Peter's Fly Shop"])
lk(id="lake-estes", wc="54801", name="Lake Estes", region=SPFR, kind="reservoir", rating=2.5,
   summary="Town lake in Estes Park with stocked trout and easy shore access.",
   tips=["Shore fishing near the inlet with small spinners or nymphs.", "Fish the Big Thompson tailrace below the dam for the river."],
   access="Estes Valley Recreation & Park District; paved trail around the lake.",
   best="Spring and fall", shops=["Kirks Flyshop", "Sunrise Anglers"])
lk(id="rampart-res", wc="79942", name="Rampart Reservoir", region=SPFR, kind="reservoir", rating=3.5,
   summary="Forested Pike National Forest reservoir above Colorado Springs with lake trout and rainbows.",
   tips=["Lake trout deep with tube jigs or trolled lures; rainbows cruise the shallows in spring."],
   access="Pike National Forest recreation area; Rampart Range Road is under a winter closure, so check road status before going.",
   best="May-June and fall", shops=["Angler's Covey"])

# alpine (Front Range)
lk(id="chicago-lakes", wc="54332", name="Chicago Lakes", region=SPFR, kind="alpine", rating=3,
   summary="Pair of high lakes in the Mount Evans Wilderness below Mount Blue Sky, reached by a long, steep hike from Echo Lake.",
   tips=["Small dark dries or ants on calm mornings; a small spinner covers water fast."],
   access="Trail from Echo Lake Park (about 5 miles one way). Wilderness rules apply.",
   best="July-September", shops=[])
lk(id="echo-lake-mbs", wc="54712", name="Echo Lake (Mount Blue Sky)", region=SPFR, kind="alpine", rating=2.5,
   summary="Roadside high lake on CO 103 with stocked trout; the trailhead for Chicago Lakes.",
   tips=["Shore cast with small spinners or a fly-and-bubble."],
   access="Echo Lake Park (Denver Mountain Parks) on CO 103.", best="June-September", shops=[])
lk(id="brainard-lake", wc="54091", name="Brainard Lake", region=SPFR, kind="alpine", rating=2.5,
   summary="Popular Indian Peaks lake, the hub for Long, Mitchell, Blue and Isabelle lakes.",
   tips=["Shore casting with small spinners; brook trout rise to small dries in the evening."],
   access="Brainard Lake Recreation Area (fee, timed entry in summer). In winter the road is closed to cars and you ski or snowshoe in from the winter trailhead.",
   best="July-September", shops=["Front Range Anglers"])
lk(id="long-lake-ip", wc="55512", name="Long Lake (Indian Peaks)", region=SPFR, kind="alpine", rating=3,
   summary="Short, easy walk from Brainard Lake with trout cruising the shallow edges.",
   tips=["Sight-fish cruisers along the edges with small nymphs or dries."],
   access="Brainard Lake Recreation Area; Long Lake trailhead.", best="July-September", shops=["Front Range Anglers"])
lk(id="mitchell-lake", wc="55726", name="Mitchell Lake", region=SPFR, kind="alpine", rating=3,
   summary="Indian Peaks lake about a mile from the Mitchell Lake trailhead.",
   tips=["Small dries and ants in summer; beadhead nymphs on cold mornings."],
   access="Brainard Lake Recreation Area; Indian Peaks Wilderness.", best="July-September", shops=["Front Range Anglers"])
lk(id="blue-lake-ip", wc="54053", name="Blue Lake (Indian Peaks)", region=SPFR, kind="alpine", rating=3,
   summary="Cold, deep cirque lake above Mitchell Lake below Mount Toll.",
   tips=["Fish the inlet and outlet; small spinners or dark nymphs."],
   access="Brainard Lake Recreation Area; Indian Peaks Wilderness.", best="Late July-September", shops=["Front Range Anglers"])
lk(id="isabelle-lake", wc="55233", name="Lake Isabelle", region=SPFR, kind="alpine", rating=2.5,
   summary="Scenic lake on the Pawnee Pass trail; very popular with hikers.",
   tips=["Best early and late in the day when the trail is quiet."],
   access="Brainard Lake Recreation Area; Indian Peaks Wilderness.", best="Late July-September", shops=["Front Range Anglers"])
lk(id="lost-lake-hessie", wc="55574", name="Lost Lake (Hessie)", region=SPFR, kind="alpine", rating=3,
   summary="Short hike above Eldora with brook trout and a busy summer trail.",
   tips=["Brookies take small attractor dries and nymphs readily."],
   access="Hessie trailhead near Eldora (about 2 miles one way). Parking is limited; a summer shuttle has run from Nederland in past years.",
   best="July-September", shops=["Front Range Anglers"])
lk(id="jasper-lake", wc="55283", name="Jasper Lake", region=SPFR, kind="alpine", rating=3,
   summary="Indian Peaks Wilderness lake beyond Lost Lake on the Devils Thumb trail.",
   tips=["Small dries and nymphs around the inlet."],
   access="Hessie trailhead; long day hike or overnight (wilderness permit rules for camping).", best="Late July-September", shops=[])
lk(id="devils-thumb-lake", wc="54623", name="Devils Thumb Lake", region=SPFR, kind="alpine", rating=3,
   summary="High lake below the Continental Divide past Jasper Lake.",
   tips=["Fish the deep drop-offs with small spinners or a sinking line."],
   access="Hessie trailhead; long hike in the Indian Peaks Wilderness.", best="August-September", shops=[])
lk(id="crater-lakes-jp", wc="54522", name="Crater Lakes (James Peak)", region=SPFR, kind="alpine", rating=3,
   summary="Cluster of small lakes below James Peak, reached from the East Portal of the Moffat Tunnel.",
   tips=["Cover several lakes; small dries and ants on calm days."],
   access="East Portal trailhead (about 3 miles); James Peak Wilderness.", best="July-September", shops=[])
lk(id="abyss-lake", wc="53669", name="Abyss Lake", region=SPFR, kind="alpine", rating=3,
   summary="Remote, very high lake between Mount Bierstadt and Mount Blue Sky.",
   tips=["Fish are wary and the season is short; dark nymphs and small spinners."],
   access="Long hike from the Burning Bear or Guanella Pass area; Mount Evans Wilderness.", best="August-September", shops=[])
lk(id="silver-dollar-lake", wc="56487", name="Silver Dollar Lake", region=SPFR, kind="alpine", rating=3,
   summary="Short hike off Guanella Pass road to a high tarn.",
   tips=["Small dries and nymphs around the shallow edges."],
   access="Off Guanella Pass Road above Georgetown; check road status in winter.", best="July-September", shops=[])
lk(id="murray-lake", wc="55788", name="Murray Lake", region=SPFR, kind="alpine", rating=3,
   summary="Higher lake above Silver Dollar Lake near Guanella Pass.",
   tips=["Fish the outlet area and rocky drop-offs."],
   access="Same trail as Silver Dollar Lake.", best="August-September", shops=[])

# ------------------------------------------------------------------ CENTRAL MOUNTAINS
lk(id="dillon-res", wc="66274", name="Dillon Reservoir", region=CEN, kind="reservoir", rating=4,
   summary="Large Summit County reservoir with kokanee, browns, rainbows and arctic char. Ice tends to form later than on nearby lakes.",
   tips=["Ice: kokanee on small jigging spoons tipped with maggots; browns along the shallow bays.",
         "Ice-off: browns and rainbows cruise the shoreline; strip small streamers.",
         "Summer: troll for kokanee."],
   access="Denver Water reservoir managed with the Forest Service and towns; marinas in Dillon and Frisco.",
   best="Ice season and ice-off", shops=["Cutthroat Anglers", "Breckenridge Outfitters", "Golden Fly Shop"])
lk(id="green-mountain-res", wc="67036", name="Green Mountain Reservoir", region=CEN, kind="reservoir", rating=3.5,
   summary="Lower Blue reservoir with lake trout, kokanee, browns and rainbows.",
   tips=["Lake trout deep on tube jigs through the ice.", "Kokanee by trolling in summer."],
   access="White River National Forest; several access points and campgrounds off CO 9.",
   best="Ice season and spring", shops=["Cutthroat Anglers"])
lk(id="lake-granby", wc="66969", name="Lake Granby", region=CEN, kind="reservoir", rating=4,
   summary="One of Colorado's largest reservoirs, with big lake trout, kokanee, rainbows and browns. A popular ice-fishing lake.",
   tips=["Ice: lake trout on tube jigs and airplane jigs near bottom in 40-80 ft; tip with sucker meat where legal.",
         "Ice-off: lake trout come shallow for a few weeks.",
         "Summer: troll for kokanee and lake trout."],
   access="Arapaho National Recreation Area (federal pass); marinas and ramps.",
   best="Ice season and ice-off", shops=["Mo Henry's Trout Shop", "Cutthroat Anglers"])
lk(id="grand-lake", wc="66971", name="Grand Lake", region=CEN, kind="natural", rating=3.5,
   summary="Colorado's largest natural lake, deep and cold, with lake trout, browns, rainbows and kokanee.",
   tips=["Lake trout deep with jigs; browns near the inlets in fall."],
   access="Town of Grand Lake and Arapaho National Recreation Area.", best="Ice season and fall", shops=["Mo Henry's Trout Shop"])
lk(id="shadow-mountain-res", wc="69799", name="Shadow Mountain Reservoir", region=CEN, kind="reservoir", rating=3,
   summary="Shallow reservoir between Grand Lake and Lake Granby with browns, rainbows and other species.",
   tips=["Shallow, weedy water: small streamers and nymphs in spring."],
   access="Arapaho National Recreation Area.", best="Spring", shops=["Mo Henry's Trout Shop"])
lk(id="williams-fork-res", wc="70881", name="Williams Fork Reservoir", region=CEN, kind="reservoir", rating=3.5,
   summary="Grand County reservoir with pike, lake trout, kokanee and rainbows.",
   tips=["Pike shallow right after ice-off on big streamers and spoons.", "Ice: lake trout and rainbows on jigs."],
   access="Denver Water reservoir; campground and ramp on the north side.", best="Ice-off and fall", shops=["Cutthroat Anglers"])
lk(id="wolford-res", wc="70989", name="Wolford Mountain Reservoir", region=CEN, kind="reservoir", rating=3,
   summary="Reservoir north of Kremmling with stocked trout and kokanee.",
   tips=["Shore fishing near the dam and inlet in spring."],
   access="Colorado River District recreation area with campground and ramp.", best="Spring and fall", shops=["Cutthroat Anglers"])
lk(id="turquoise-lake", wc="80010", name="Turquoise Lake", region=CEN, kind="reservoir", rating=3.5,
   summary="High reservoir just west of Leadville with lake trout, rainbows and browns.",
   tips=["Ice: lake trout deep on tube jigs; rainbows shallower on small spoons."],
   access="San Isabel National Forest; campgrounds and ramps (summer).", best="Ice season and June", shops=["ArkAnglers"])
lk(id="twin-lakes", wc="80036", name="Twin Lakes", region=CEN, kind="reservoir", rating=3.5,
   summary="Pair of big lakes below Mount Elbert with lake trout and rainbows.",
   tips=["Lake trout on tube jigs through the ice; trolling in summer."],
   access="San Isabel National Forest off CO 82 (open from the Leadville side in winter).", best="Ice season and spring", shops=["ArkAnglers"])
lk(id="clear-creek-res", wc="81719", name="Clear Creek Reservoir", region=CEN, kind="reservoir", rating=3,
   summary="Upper Arkansas reservoir north of Buena Vista with stocked trout and kokanee.",
   tips=["Ice: small spoons and jigs near the dam."],
   access="Chaffee County; shore access off CO 390.", best="Ice season and spring", shops=["ArkAnglers"])
lk(id="ruedi-res", wc="69535", name="Ruedi Reservoir", region=CEN, kind="reservoir", rating=3.5,
   summary="Fryingpan Valley reservoir with lake trout, kokanee, rainbows and browns. Winter drawdowns can make ice unreliable.",
   tips=["Fish the inlet arm in spring.", "Ice: check conditions carefully; water levels drop all winter."],
   access="White River National Forest; marina and ramps (summer).", best="Spring and summer", shops=["Taylor Creek Fly Shops", "Frying Pan Anglers"])
lk(id="sylvan-lake", wc="70437", name="Sylvan Lake", region=CEN, kind="reservoir", rating=3,
   summary="Small state park lake south of Eagle with stocked trout.",
   tips=["Ice: small jigs near the inlet.", "Summer: float tubes with small nymphs or dries."],
   access="State park (park pass required).", best="Ice season and summer", shops=["Vail Valley Anglers"])
lk(id="rifle-gap-res", wc="69422", name="Rifle Gap Reservoir", region=CEN, kind="reservoir", rating=2.5,
   summary="Low-elevation state park reservoir north of Rifle with trout and warmwater species.",
   tips=["Warmwater species in summer; trout in cool months."],
   access="State park (park pass required).", best="Spring and fall", shops=[])
lk(id="vega-res", wc="70691", name="Vega Reservoir", region=CEN, kind="reservoir", rating=3,
   summary="State park reservoir near Collbran with stocked trout and good ice fishing.",
   tips=["Ice: small jigs and PowerBait near bottom."],
   access="State park (park pass required).", best="Ice season and spring", shops=[])
lk(id="pueblo-res", wc="81783", name="Lake Pueblo", region=CEN, kind="reservoir", rating=4,
   summary="Big, low-elevation reservoir with walleye, smallmouth, largemouth, wipers, crappie and trout. Rarely holds safe ice.",
   tips=["Walleye on jigs and crawler harnesses in spring.", "Smallmouth on tubes along rocky points.",
         "Wipers chase shad in late summer."],
   access="Lake Pueblo State Park (park pass required).", best="Spring and fall", shops=["Royal Gorge Anglers", "Angler's Covey"])
lk(id="monarch-lake", wc="68646", name="Monarch Lake", region=CEN, kind="natural", rating=2.5,
   summary="Lake at the Indian Peaks trailhead near Granby with brook trout and stocked fish.",
   tips=["Easy shore fishing; small spinners and dries."],
   access="Arapaho National Recreation Area; trailhead at the lake.", best="June-September", shops=["Mo Henry's Trout Shop"])
lk(id="lost-man-res", wc="68076", name="Lost Man Reservoir", region=CEN, kind="alpine", rating=3,
   summary="Small high reservoir off Independence Pass.",
   tips=["Small dries and nymphs; evenings are best."],
   access="Lost Man trailhead on CO 82, which closes over Independence Pass for winter.", best="July-September", shops=["Taylor Creek Fly Shops"])
lk(id="south-colony-lakes", wc="80301", name="South Colony Lakes", region=CEN, kind="alpine", rating=3,
   summary="Sangre de Cristo lakes below Crestone Needle and Humboldt Peak.",
   tips=["Cutthroat take small dries and ants; fish the inlets."],
   access="South Colony trailhead (rough road); Sangre de Cristo Wilderness.", best="July-September", shops=[])
lk(id="lake-of-the-clouds", wc="80743", name="Lakes of the Clouds", region=CEN, kind="alpine", rating=3,
   summary="Three high lakes in the Sangre de Cristo Wilderness.",
   tips=["Fish all three; small flies and spinners."],
   access="Trailhead in the Wet Mountain Valley near Westcliffe; long, steep climb.", best="July-September", shops=[])
lk(id="venable-lakes", wc="81391", name="Venable Lakes", region=CEN, kind="alpine", rating=3,
   summary="High lakes on the Venable-Comanche loop in the Sangres.",
   tips=["Small dries on calm mornings."],
   access="Venable-Comanche trailhead near Westcliffe.", best="July-September", shops=[])
lk(id="comanche-lake", wc="80313", name="Comanche Lake", region=CEN, kind="alpine", rating=3,
   summary="Sangre de Cristo lake on the Comanche trail.",
   tips=["Fish the deeper drop-offs."],
   access="Venable-Comanche trailhead near Westcliffe.", best="July-September", shops=[])

# ------------------------------------------------------------------ GUNNISON & SOUTHWEST
lk(id="blue-mesa-res", wc="88749", name="Blue Mesa Reservoir", region=GSW, kind="reservoir", rating=4,
   summary="Colorado's largest body of water, with big lake trout, kokanee, rainbows and browns. Ice fishing is popular when the lake freezes, but changing water levels cause pressure ridges.",
   tips=["Ice: lake trout on tube jigs in deep water; rainbows on small spoons near shore.",
         "Spring: rainbows cruise the shorelines after ice-off.",
         "Summer: troll for kokanee and lake trout."],
   access="Curecanti National Recreation Area; Iola, Elk Creek and Lake Fork areas.", best="Ice season and spring", shops=["Willowfly Anglers", "Gunnison River Guides"])
lk(id="taylor-park-res", wc="92510", name="Taylor Park Reservoir", region=GSW, kind="reservoir", rating=4,
   summary="High reservoir above Taylor Canyon with lake trout, pike, rainbows and kokanee. CPW rates its ice fishing highly.",
   tips=["Ice: lake trout deep on tube jigs; rainbows on small spoons.", "Pike in the shallows after ice-off."],
   access="Gunnison National Forest; marina and ramps (summer).", best="Ice season and spring", shops=["Willowfly Anglers", "Dragonfly Anglers"])
lk(id="crawford-res", wc="89284", name="Crawford Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="State park reservoir near Crawford with perch, pike and trout.",
   tips=["Perch on small jigs through the ice."],
   access="State park (park pass required).", best="Ice season and spring", shops=[])
lk(id="ridgway-res", wc="96695", name="Ridgway Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="State park reservoir with trout, kokanee and smallmouth; the Pa-Co-Chu-Puk tailwater is right below the dam.",
   tips=["Smallmouth along rocky banks in summer.", "Trout from shore in spring and fall."],
   access="State park (park pass required).", best="Spring and fall", shops=["RIGS Fly Shop"])
lk(id="vallecito-res", wc="92902", name="Vallecito Reservoir", region=GSW, kind="reservoir", rating=3.5,
   summary="Reservoir northeast of Durango known for big pike, browns and kokanee.",
   tips=["Pike on big streamers and spoons in the weedy north end after ice-off."],
   access="San Juan National Forest; marinas and ramps.", best="Spring and fall", shops=["Duranglers"])
lk(id="mcphee-res", wc="94273", name="McPhee Reservoir", region=GSW, kind="reservoir", rating=3.5,
   summary="Large reservoir near Dolores with smallmouth, walleye, kokanee and trout.",
   tips=["Smallmouth on tubes along rocky points from late spring."],
   access="San Juan National Forest; McPhee and House Creek ramps.", best="Late spring-fall", shops=["Duranglers"])
lk(id="navajo-res", wc="91518", name="Navajo Reservoir (Colorado end)", region=GSW, kind="reservoir", rating=3.5,
   summary="Big reservoir on the New Mexico line with smallmouth, pike, catfish, kokanee and crappie.",
   tips=["Smallmouth and crappie in spring; pike in the upper arms."],
   access="Navajo State Park (park pass required).", best="Spring and fall", shops=["Duranglers"])
lk(id="road-canyon-res", wc="92003", name="Road Canyon Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Small reservoir above Creede on the Rio Grande Reservoir road.",
   tips=["Ice: small jigs; spring: shore fishing with spinners."],
   access="Rio Grande National Forest; the county plows the road to the reservoir in winter.", best="Ice season and spring", shops=["Rio Grande Angler"])
lk(id="platoro-res", wc="91758", name="Platoro Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="High, remote reservoir at the head of the Conejos with trout and kokanee.",
   tips=["Trolling for kokanee in summer; shore fishing near the inlet."],
   access="Rio Grande National Forest via FR 250, which is impassable in winter.", best="July-September", shops=[])
lk(id="big-meadows-res", wc="88597", name="Big Meadows Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Reservoir just off US 160 on the east side of Wolf Creek Pass with trout.",
   tips=["Small spinners and flies from shore."],
   access="Rio Grande National Forest; campground.", best="June-September", shops=[])
lk(id="beaver-creek-res", wc="88511", name="Beaver Creek Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Reservoir south of South Fork with trout and kokanee.",
   tips=["Ice: kokanee and trout on small jigs."],
   access="Rio Grande National Forest; the county plows the road to the reservoir in winter.", best="Ice season and spring", shops=[])
lk(id="lemon-res", wc="90934", name="Lemon Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Reservoir on the Florida River northeast of Durango with stocked trout.",
   tips=["Shore fishing near the dam."], access="San Juan National Forest.", best="Spring and fall", shops=["Duranglers"])
lk(id="jackson-gulch-res", wc="90720", name="Jackson Gulch Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Mancos State Park reservoir with stocked trout and perch.",
   tips=["Ice: small jigs; summer: float tubes."], access="Mancos State Park (park pass required).", best="Ice season and spring", shops=[])
lk(id="groundhog-res", wc="90275", name="Groundhog Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Remote reservoir north of Dolores with trout.",
   tips=["Shore fishing near the inlet."], access="Dirt road access from Dolores; snowbound in winter.", best="June-September", shops=[])
lk(id="miramonte-res", wc="91289", name="Miramonte Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Reservoir near Norwood with trout and other species.",
   tips=["Trout from shore in spring."], access="Miramonte Reservoir State Wildlife Area.", best="Spring and fall", shops=[])
lk(id="trout-lake", wc="92712", name="Trout Lake", region=GSW, kind="natural", rating=3,
   summary="Scenic lake below Lizard Head Pass south of Telluride.",
   tips=["Small spinners and flies from shore."], access="Off CO 145; mixed public and private shoreline.", best="June-September", shops=[])
lk(id="haviland-lake", wc="90364", name="Haviland Lake", region=GSW, kind="natural", rating=2.5,
   summary="Small lake north of Durango with stocked trout.",
   tips=["Easy shore fishing."], access="San Juan National Forest campground off US 550.", best="Spring and fall", shops=["Duranglers"])
lk(id="paonia-res", wc="91657", name="Paonia Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="State park reservoir with pike; heavy drawdowns in late summer.",
   tips=["Pike in spring when the reservoir is full."], access="Paonia State Park (park pass required).", best="Spring", shops=[])
lk(id="island-lake-gm", wc="90693", name="Island Lake (Grand Mesa)", region=GSW, kind="natural", rating=3,
   summary="One of the largest Grand Mesa lakes, with trout and good ice fishing.",
   tips=["Ice: small jigs and spoons.", "Summer: float tubes with leeches and nymphs."],
   access="Grand Mesa National Forest off CO 65.", best="Ice season and summer", shops=[])
lk(id="molas-lake", wc="91316", name="Molas Lake", region=GSW, kind="alpine", rating=3,
   summary="Drive-to high lake on Molas Pass above Silverton.",
   tips=["Shore fishing with small spinners and dries."], access="Off US 550 on Molas Pass.", best="June-September", shops=["Duranglers"])
lk(id="andrews-lake", wc="88369", name="Andrews Lake", region=GSW, kind="alpine", rating=2.5,
   summary="Small drive-to lake near Molas Pass.",
   tips=["Easy shore fishing for stocked fish."], access="Off US 550 near Molas Pass.", best="June-September", shops=["Duranglers"])
lk(id="navajo-lake-sj", wc="91506", name="Navajo Lake (San Miguel Mtns)", region=GSW, kind="alpine", rating=3,
   summary="High basin lake below the El Diente-Wilson ridge in the Lizard Head Wilderness.",
   tips=["Small dries and nymphs."], access="Navajo Lake trail off FR 535 (about 5 miles).", best="July-September", shops=[])
lk(id="emerald-lake-wem", wc="89866", name="Emerald Lake (Weminuche)", region=GSW, kind="alpine", rating=3.5,
   summary="Large, deep natural lake in the Weminuche Wilderness, reached by a long hike.",
   tips=["Fish the inlet and outlet; a sinking line helps on the deep shelves."], access="Weminuche Wilderness; multi-day trip from the Pine River side.", best="July-September", shops=["Duranglers"])

# ------------------------------------------------------------------ NORTH & NORTHWEST
lk(id="north-delaney", wc="54609", name="North Delaney Butte Lake", region=NNW, kind="reservoir", gm=True, rating=5,
   summary="Gold Medal North Park lake famous for big brown trout. Wind and cold are part of the deal.",
   tips=["Ice-off: leeches and chironomids along drop-offs; browns cruise the shallows at dawn.",
         "Fall: big streamers for pre-spawn browns.",
         "Ice: small jigs near the drop-offs."],
   access="Delaney Buttes Lakes State Wildlife Area (SWA rules).", best="Ice-off and fall", shops=["North Park Anglers", "St. Peter's Fly Shop"])
lk(id="south-delaney", wc="54611", name="South Delaney Butte Lake", region=NNW, kind="reservoir", rating=3.5,
   summary="Delaney Buttes lake with trout and a popular ice-fishing scene.",
   tips=["Ice: small jigs and spoons."], access="Delaney Buttes Lakes State Wildlife Area.", best="Ice season and spring", shops=["North Park Anglers"])
lk(id="east-delaney", wc="54596", name="East Delaney Butte Lake", region=NNW, kind="reservoir", rating=3.5,
   summary="Smallest of the Delaney Buttes lakes, with trout.",
   tips=["Chironomids and leeches under an indicator."], access="Delaney Buttes Lakes State Wildlife Area.", best="Spring and fall", shops=["North Park Anglers"])
lk(id="lake-john", wc="55411", name="Lake John", region=NNW, kind="reservoir", rating=4,
   summary="North Park lake known for fast-growing rainbows and cutbows and very popular ice fishing.",
   tips=["Ice: small jigs tipped with mealworms near bottom in 6-12 ft.", "Ice-off: leeches and chironomids."],
   access="Lake John State Wildlife Area; resort and ramps on the west shore.", best="Ice season and ice-off", shops=["North Park Anglers"])
lk(id="steamboat-lake", wc="70223", name="Steamboat Lake", region=NNW, kind="reservoir", gm=True, rating=4,
   summary="Gold Medal state park lake north of Steamboat Springs with rainbows and cutbows; good ice fishing.",
   tips=["Ice: small jigs and spoons near the inlets.", "Summer: callibaetis and damsels for fly anglers in float tubes."],
   access="Steamboat Lake State Park (park pass required).", best="Ice season and June-July", shops=["Steamboat Flyfisher"])
lk(id="pearl-lake", wc="69092", name="Pearl Lake", region=NNW, kind="reservoir", rating=3.5,
   summary="Quiet state park lake near Steamboat Lake with special regulations.",
   tips=["Float tubes with small nymphs and leeches."], access="Pearl Lake State Park (park pass required).", best="June-September", shops=["Steamboat Flyfisher"])
lk(id="stagecoach-res", wc="73902", name="Stagecoach Reservoir", region=NNW, kind="reservoir", rating=3.5,
   summary="State park reservoir south of Steamboat with trout and pike; good ice fishing.",
   tips=["Ice: rainbows on small jigs; pike on tip-ups where legal."], access="Stagecoach State Park (park pass required).", best="Ice season and spring", shops=["Steamboat Flyfisher"])
lk(id="elkhead-res", wc="66438", name="Elkhead Reservoir", region=NNW, kind="reservoir", rating=3,
   summary="State park reservoir near Craig with pike, smallmouth and crappie.",
   tips=["Smallmouth on tubes in summer; pike in spring."], access="Elkhead Reservoir State Park (park pass required).", best="Late spring-summer", shops=[])
lk(id="trappers-lake", wc="70552", name="Trappers Lake", region=NNW, kind="natural", rating=4,
   summary="Remote Flat Tops lake with wild cutthroat trout; CPW has collected eggs here for its stocking program.",
   tips=["Small dries and nymphs along the shoreline; respect the posted inlet and outlet closures."],
   access="White River National Forest at the end of Trappers Lake Road; snowbound in winter.", best="July-September", shops=[])
lk(id="big-creek-lakes", wc="53974", name="Big Creek Lakes", region=NNW, kind="natural", rating=3,
   summary="North Park lakes near the Wyoming line.",
   tips=["Shore and float-tube fishing for trout."], access="Routt National Forest; long dirt-road drive.", best="June-September", shops=["North Park Anglers"])
