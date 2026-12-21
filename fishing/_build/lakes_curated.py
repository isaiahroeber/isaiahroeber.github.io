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

# ================================================================== STATEWIDE COVERAGE (Dec 2026)
GV, EP = "Grand Valley & Western Slope", "Eastern Plains & Southeast"
PLAINS_LEVELS = "Water levels swing a lot with irrigation and drought; in dry years plains reservoirs can drop sharply or nearly empty, so check conditions before a long drive."

# ------------------------------------------------------------------ EASTERN PLAINS & SOUTHEAST
lk(id="john-martin-res", wc="79524", name="John Martin Reservoir", region=EP, kind="reservoir", rating=3.5,
   summary="The largest reservoir on the southeastern plains, in John Martin Reservoir State Park near Hasty. A warmwater fishery for walleye, wiper, saugeye, crappie, white bass and catfish. " + PLAINS_LEVELS,
   tips=["Walleye and saugeye: jigs or crankbaits along points and the old river channel in spring and fall.",
         "Wiper and white bass: watch for surface feeding on summer evenings and throw small spoons or swimbaits.",
         "Catfish: cut bait near the inflow after rises in the river."],
   access="State park (park pass required) with boat ramps and campgrounds; Lake Hasty below the dam is stocked with trout.",
   best="April-June and September-October", shops=[])
lk(id="queens-res", wc="79699", name="Queens Reservoir", region=EP, kind="reservoir", rating=2.5,
   summary="One of the Great Plains Reservoirs near Eads, managed as a State Wildlife Area. Walleye, wiper, saugeye, crappie and catfish when it holds water. " + PLAINS_LEVELS,
   tips=["Walleye on jigs and crawler harnesses along the dam in spring.", "Crappie around flooded brush when the water is up."],
   access="State Wildlife Area (license or SWA pass required); primitive ramps and shoreline access.", best="Spring and fall", shops=[])
lk(id="nee-noshe-res", wc="79625", name="Nee Noshe Reservoir", region=EP, kind="reservoir", rating=2.5,
   summary="Great Plains Reservoir near Eads. Walleye, wiper, saugeye and catfish in good water years; it can drop very low in drought. " + PLAINS_LEVELS,
   tips=["Walleye and saugeye along the dam and points; catfish on cut bait."],
   access="State Wildlife Area; primitive access.", best="Spring and fall", shops=[])
lk(id="nee-gronda-res", wc="79613", name="Nee Gronda Reservoir", region=EP, kind="reservoir", rating=2.5,
   summary="The largest of the Great Plains Reservoirs near Eads; walleye, wiper, saugeye and catfish when water allows. " + PLAINS_LEVELS,
   tips=["Walleye and wiper in spring and fall; catfish all summer."],
   access="State Wildlife Area; primitive access.", best="Spring and fall", shops=[])
lk(id="jackson-res", wc="53037", name="Jackson Reservoir", region=EP, kind="reservoir", rating=3,
   summary="Jackson Lake State Park near Orchard: a popular plains reservoir with walleye, saugeye, wiper, crappie and catfish, and good ice fishing in cold winters." + " " + PLAINS_LEVELS,
   tips=["Walleye and saugeye on jigs and crawler harnesses in spring.", "Ice: jig for walleye and crappie when the ice is safe."],
   access="State park (park pass required) with boat ramps and campgrounds.", best="Spring, fall and safe ice", shops=[])
lk(id="north-sterling-res", wc="53328", name="North Sterling Reservoir", region=EP, kind="reservoir", rating=3,
   summary="North Sterling State Park: walleye, wiper, crappie, bass and catfish in a big irrigation reservoir north of Sterling. " + PLAINS_LEVELS,
   tips=["Walleye along the dam and rocky points in spring.", "Wiper chase shad near the surface on summer evenings."],
   access="State park (park pass required) with boat ramps and campgrounds.", best="Spring and fall", shops=[])
lk(id="prewitt-res", wc="53354", name="Prewitt Reservoir", region=EP, kind="reservoir", rating=2.5,
   summary="Plains State Wildlife Area reservoir near Merino with walleye, crappie, catfish and wiper. " + PLAINS_LEVELS,
   tips=["Walleye on jigs in spring; catfish on cut bait in summer."],
   access="State Wildlife Area; ramp and shoreline access.", best="Spring and summer", shops=[])
lk(id="jumbo-res", wc="53063", name="Jumbo Reservoir", region=EP, kind="reservoir", rating=2.5,
   summary="Jumbo (Julesburg) Reservoir State Wildlife Area in the far northeast corner: walleye, saugeye, crappie, bass and catfish." + " " + PLAINS_LEVELS,
   tips=["Walleye and saugeye in spring; catfish through summer."],
   access="State Wildlife Area; ramps and shoreline access.", best="Spring and summer", shops=[])
lk(id="trinidad-res", wc="81911", name="Trinidad Lake", region=EP, kind="reservoir", rating=3,
   summary="Trinidad Lake State Park west of Trinidad: trout, walleye, bass and catfish in a canyon reservoir on the Purgatoire.",
   tips=["Trout from shore in spring and fall; bass and walleye along rocky points in summer."],
   access="State park (park pass required) with boat ramp and campgrounds.", best="Spring and fall", shops=[])
lk(id="lathrop-martin", wc="79841", name="Martin Lake (Lathrop State Park)", region=EP, kind="reservoir", rating=2.5,
   summary="The larger lake at Lathrop State Park near Walsenburg, with stocked trout and warmwater fish and views of the Spanish Peaks.",
   tips=["Trout from shore in cool months; bass and panfish in summer."],
   access="State park (park pass required); ramp and shore access.", best="Spring and fall", shops=[])
lk(id="lathrop-horseshoe", wc="79803", name="Horseshoe Lake (Lathrop State Park)", region=EP, kind="reservoir", rating=2.5,
   summary="Smaller, quieter lake at Lathrop State Park with trout and warmwater species.",
   tips=["Shore fishing for trout in spring and fall; bass along weed edges in summer."],
   access="State park (park pass required).", best="Spring and fall", shops=[])
lk(id="monument-res-trinidad", wc="79865", name="Monument Lake (Stonewall)", region=EP, kind="reservoir", rating=2.5,
   summary="City of Trinidad mountain lake west of town on the Highway of Legends, regularly stocked with trout.",
   tips=["Shore fishing for stocked trout with bait or small spinners."],
   access="City of Trinidad park with campground; check city rules and fees.", best="May-October", shops=[])
lk(id="meredith-res", wc="79586", name="Lake Meredith", region=EP, kind="reservoir", rating=2,
   summary="Large, shallow plains reservoir near Ordway with warmwater fish. " + PLAINS_LEVELS,
   tips=["Catfish and walleye; wind makes it rough most afternoons."],
   access="State Wildlife Area / public access around the reservoir; check posted rules.", best="Spring", shops=[])
lk(id="henry-lake", wc="79473", name="Lake Henry", region=EP, kind="reservoir", rating=2,
   summary="Plains reservoir near Ordway with warmwater species. " + PLAINS_LEVELS,
   tips=["Crappie, bass and catfish when the water is up."],
   access="State Wildlife Area / public access; check posted rules.", best="Spring", shops=[])
lk(id="two-buttes-black-hole", wc="81799", name="Two Buttes (Black Hole)", region=EP, kind="reservoir", rating=2,
   summary="The Black Hole below Two Buttes Reservoir in Baca County: a small pond in the canyon that CPW stocks with trout in cool months.",
   tips=["Shore fishing for stocked trout in winter and spring."],
   access="Two Buttes State Wildlife Area.", best="Winter and spring", shops=[])
lk(id="stalker-lake", wc="56590", name="Stalker Lake", region=EP, kind="reservoir", rating=2,
   summary="Small warmwater lake near Wray with largemouth bass, catfish and panfish.",
   tips=["Bass along weed edges; bluegill and catfish from shore in summer."],
   access="Public; check posted rules.", best="Spring and fall", shops=[])

# ------------------------------------------------------------------ FRONT RANGE (Denver, Boulder, Colorado Springs, Poudre)
lk(id="boyd-lake", wc="52491", name="Boyd Lake", region=SPFR, kind="reservoir", rating=3,
   summary="Boyd Lake State Park in Loveland: walleye, white bass, bass, catfish and stocked trout in a busy recreation lake.",
   tips=["Trout from shore in spring and fall; walleye at dawn along the dam.", "Summer: white bass and smallmouth; fish early before boat traffic."],
   access="State park (park pass required) with boat ramps and swim beach.", best="Spring and fall", shops=["St. Peter's Fly Shop"])
lk(id="lon-hagler-res", wc="55562", name="Lon Hagler Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="State Wildlife Area reservoir west of Loveland, stocked with trout and holding bass and walleye.",
   tips=["Stocked trout from shore in spring and fall; bass along the rocky banks in summer."],
   access="State Wildlife Area with ramp (license or SWA pass required).", best="Spring and fall", shops=[])
lk(id="barr-lake", wc="53796", name="Barr Lake", region=SPFR, kind="reservoir", rating=2.5,
   summary="Barr Lake State Park near Brighton: a bird refuge with wiper, walleye, catfish and bass. Part of the lake is closed as a wildlife refuge.",
   tips=["Wiper and catfish; fish the open section only (the refuge side is closed)."],
   access="State park (park pass required); boating is limited. Check refuge boundaries.", best="Spring and summer", shops=[])
lk(id="aurora-res", wc="56420", name="Aurora Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="Clear city reservoir in east Aurora with trout, walleye, smallmouth and wiper.",
   tips=["Trout from shore and float tubes in spring and fall; smallmouth on the rocky points in summer."],
   access="City of Aurora park (daily fee); check city boating rules.", best="Spring and fall", shops=[])
lk(id="quincy-res", wc="57198", name="Quincy Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Small Aurora reservoir with trout and bass. Check the Regs tab for the special lure and boat rules.",
   tips=["Float tubes and small boats; flies and lures for trout in spring and fall."],
   access="City of Aurora (daily fee); seasonal.", best="Spring and fall", shops=[])
lk(id="bear-creek-lake", wc="57617", name="Bear Creek Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Bear Creek Lake Park in Lakewood, stocked with trout and holding warmwater fish.",
   tips=["Shore fishing for stocked trout in spring and fall; bass in summer."],
   access="City of Lakewood park (daily fee).", best="Spring and fall", shops=[])
lk(id="union-res", wc="53570", name="Union Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Longmont city reservoir with walleye, wiper, bass and trout.",
   tips=["Walleye in spring; trout from shore in cool months."],
   access="City of Longmont (daily fee); check boating rules.", best="Spring and fall", shops=["Laughing Grizzly Fly Shop"])
lk(id="gross-res", wc="55043", name="Gross Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Denver Water reservoir in the foothills west of Boulder with trout and kokanee. A dam enlargement project has changed access in recent years.",
   tips=["Shore fishing for trout; hand-launched craft only where allowed."],
   access="Denver Water; check current access and construction closures before going.", best="Spring and fall", shops=[])
lk(id="barker-res", wc="53772", name="Barker Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Boulder's Barker Reservoir in Nederland: shore fishing only for trout.",
   tips=["Shore fishing; spinners and bait for trout, ice fishing when safe."],
   access="City of Boulder; shore access only, no boats.", best="Spring, fall and safe ice", shops=[])
lk(id="button-rock-res", wc="54166", name="Button Rock Reservoir (Ralph Price)", region=SPFR, kind="reservoir", rating=3,
   summary="Longmont's Ralph Price Reservoir at Button Rock Preserve, reached by a walk up the road from the trailhead. Trout in clear, quiet water.",
   tips=["Walk-in shore fishing; flies and lures. Check the Regs tab for the special rules."],
   access="Button Rock Preserve (City of Longmont): walk in from the trailhead; no boats.", best="May-October", shops=["Laughing Grizzly Fly Shop"])
lk(id="joe-wright-res", wc="55322", name="Joe Wright Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="High reservoir near Cameron Pass on the Poudre Canyon road, with trout and grayling.",
   tips=["Float tubes and shore; chironomids and small streamers.", "Check the Regs tab: special regulations apply."],
   access="Roosevelt National Forest; wakeless craft only.", best="June-October", shops=["St. Peter's Fly Shop"])
lk(id="chambers-lake", wc="54281", name="Chambers Lake", region=SPFR, kind="reservoir", rating=2.5,
   summary="Upper Poudre Canyon reservoir with trout and lake trout.",
   tips=["Lake trout deep in spring; trout from shore and boats in summer."],
   access="Roosevelt National Forest; campground and ramp.", best="June-October", shops=["St. Peter's Fly Shop"])
lk(id="prospect-lake", wc="79675", name="Prospect Lake", region=SPFR, kind="reservoir", rating=2,
   summary="Colorado Springs city lake in Memorial Park, stocked with trout, plus walleye, wiper, catfish and panfish.",
   tips=["Stocked trout in cool months; catfish and wiper in summer."],
   access="City park; check city rules.", best="Spring and fall", shops=["Angler's Covey"])
lk(id="quail-lake", wc="82228", name="Quail Lake", region=SPFR, kind="reservoir", rating=2,
   summary="Colorado Springs city lake stocked with trout and holding warmwater fish.",
   tips=["Shore fishing for stocked trout in cool months."],
   access="City park; check city rules.", best="Spring and fall", shops=["Angler's Covey"])
lk(id="monument-lake-ep", wc="79601", name="Monument Lake (Monument)", region=SPFR, kind="reservoir", rating=2,
   summary="Town lake in Monument stocked with trout, plus warmwater species.",
   tips=["Shore fishing for stocked trout; bass in summer."],
   access="Town of Monument; shore access.", best="Spring and fall", shops=["Angler's Covey"])
lk(id="manitou-res", wc="79839", name="Manitou Lake", region=SPFR, kind="reservoir", rating=2.5,
   summary="Small Pike National Forest lake north of Woodland Park, stocked with trout.",
   tips=["Shore fishing with bait or small spinners."],
   access="Pike National Forest day-use area (fee); no gas motors.", best="May-October", shops=["Angler's Covey"])
lk(id="rosemont-res", wc="82608", name="Rosemont Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Colorado Springs Utilities reservoir on Gold Camp Road with trout.",
   tips=["Shore fishing; check the Regs tab for special rules."],
   access="Colorado Springs Utilities; seasonal access.", best="June-October", shops=["Angler's Covey"])
lk(id="skaguay-res", wc="79992", name="Skaguay Reservoir", region=SPFR, kind="reservoir", rating=2.5,
   summary="Small State Wildlife Area reservoir near Victor with trout and pike.",
   tips=["Trout from shore; pike on spoons after ice-off."],
   access="State Wildlife Area; rough road.", best="May-October", shops=[])
lk(id="catamount-north", wc="81707", name="North Catamount Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="Pikes Peak North Slope reservoir with trout and lake trout in clear, cold water.",
   tips=["Flies and lures only; check the Regs tab. Lake trout deep in spring."],
   access="Colorado Springs Utilities North Slope Recreation Area (seasonal, fee).", best="June-September", shops=["Angler's Covey"])
lk(id="catamount-south", wc="82002", name="South Catamount Reservoir", region=SPFR, kind="reservoir", rating=3,
   summary="The other Pikes Peak North Slope reservoir, with trout.",
   tips=["Flies and lures only; check the Regs tab."],
   access="Colorado Springs Utilities North Slope Recreation Area (seasonal, fee).", best="June-September", shops=["Angler's Covey"])

# ------------------------------------------------------------------ ARKANSAS VALLEY & SAN LUIS VALLEY
lk(id="brush-hollow-res", wc="79409", name="Brush Hollow Reservoir", region=CEN, kind="reservoir", rating=2.5,
   summary="State Wildlife Area reservoir near Penrose with trout in cool months and bass, walleye and catfish.",
   tips=["Trout from shore in winter and spring; bass and catfish in summer."],
   access="State Wildlife Area with ramp.", best="Winter and spring", shops=["Royal Gorge Anglers"])
lk(id="deweese-res", wc="81769", name="DeWeese Reservoir", region=CEN, kind="reservoir", rating=3,
   summary="State Wildlife Area reservoir near Westcliffe under the Sangre de Cristos, with trout and bass.",
   tips=["Trout from shore and float tubes in spring and fall."],
   access="State Wildlife Area; ramp and campground.", best="May-June and September-October", shops=["Royal Gorge Anglers"])
lk(id="ohaver-lake", wc="79916", name="O'Haver Lake", region=CEN, kind="reservoir", rating=2.5,
   summary="Small, stocked mountain lake near Poncha Pass with a National Forest campground.",
   tips=["Shore fishing for stocked trout; no gas motors."],
   access="San Isabel National Forest campground and day use.", best="June-September", shops=[])
lk(id="north-fork-res-chaffee", wc="79891", name="North Fork Reservoir", region=CEN, kind="reservoir", rating=2.5,
   summary="Small high reservoir up the North Fork of the South Arkansas near Monarch Pass, with trout.",
   tips=["Shore and float-tube fishing for trout."],
   access="San Isabel National Forest campground; rough road.", best="July-September", shops=[])
lk(id="sanchez-res", wc="92128", name="Sanchez Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="San Luis Valley reservoir near San Luis known for big northern pike and walleye. Levels depend on irrigation.",
   tips=["Pike on big spoons and streamers after ice-off; walleye on jigs in spring."],
   access="State Wildlife Area with ramp.", best="May-June", shops=[])
lk(id="smith-res", wc="92320", name="Smith Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="San Luis Valley State Wildlife Area reservoir near Blanca, stocked with trout.",
   tips=["Trout in spring and fall; ice fishing when safe."],
   access="State Wildlife Area.", best="Spring, fall and safe ice", shops=[])
lk(id="mountain-home-res", wc="91431", name="Mountain Home Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="State Wildlife Area reservoir near Fort Garland with trout and ice fishing in winter.",
   tips=["Trout from shore and through the ice."],
   access="State Wildlife Area.", best="Spring, fall and safe ice", shops=[])
lk(id="san-luis-lake", wc="92166", name="San Luis Lake", region=GSW, kind="natural", rating=2,
   summary="Lake at San Luis State Park near Great Sand Dunes. Fishing depends on water levels.",
   tips=["Check current conditions; fishing varies a lot with water level."],
   access="State park (park pass required).", best="Spring", shops=[])

# ------------------------------------------------------------------ GUNNISON, CURECANTI, SAN JUANS, FOUR CORNERS
lk(id="morrow-point-res", wc="91392", name="Morrow Point Reservoir", region=GSW, kind="reservoir", rating=3,
   summary="Narrow, deep reservoir in the upper Black Canyon below Blue Mesa, in Curecanti National Recreation Area. Hand-carried boats only, reached down the Pine Creek trail stairs.",
   tips=["Trout and kokanee; troll or cast from small boats near the inlet."],
   access="Curecanti NRA: Pine Creek trail (steep stairs) for hand-carried craft; boat tours.", best="June-September", shops=["Gunnison Gorge Anglers"])
lk(id="crystal-res", wc="94146", name="Crystal Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Smallest Curecanti reservoir, below Morrow Point, with trout. Very limited access.",
   tips=["Hand-carried boats from the Mesa Creek area; trout near the inflow."],
   access="Curecanti NRA; limited access.", best="June-September", shops=["Gunnison Gorge Anglers"])
lk(id="san-cristobal", wc="92130", name="Lake San Cristobal", region=GSW, kind="natural", rating=3.5,
   summary="Colorado's second-largest natural lake, just above Lake City, with rainbows, browns and lake trout.",
   tips=["Lake trout deep in spring and fall; trout along the shoreline and inlet in summer."],
   access="Public ramp and picnic areas (Hinsdale County / BLM).", best="June-October", shops=[])
lk(id="spring-creek-res", wc="92370", name="Spring Creek Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Small reservoir up Spring Creek northeast of Almont with trout.",
   tips=["Float tubes and shore; small flies and lures."],
   access="Gunnison National Forest.", best="June-October", shops=[])
lk(id="ward-lake", wc="92988", name="Ward Lake (Grand Mesa)", region=GV, kind="natural", rating=2.5,
   summary="Grand Mesa lake near the visitor center, with trout and good shore access.",
   tips=["Shore fishing and float tubes; ice fishing in winter."],
   access="Grand Mesa National Forest campgrounds and trails.", best="June-September and safe ice", shops=["Western Anglers"])
lk(id="eggleston-lake", wc="89777", name="Eggleston Lake (Grand Mesa)", region=GV, kind="reservoir", rating=2.5,
   summary="One of the larger Grand Mesa reservoirs, with trout.",
   tips=["Shore fishing near the dam; ice fishing in winter."],
   access="Grand Mesa National Forest.", best="June-September and safe ice", shops=["Western Anglers"])
lk(id="totten-res", wc="92659", name="Totten Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Warmwater State Wildlife Area reservoir near Cortez with bass, walleye and catfish.",
   tips=["Bass along weed edges; walleye in spring."],
   access="State Wildlife Area.", best="Spring and summer", shops=[])
lk(id="narraguinnep-res", wc="91481", name="Narraguinnep Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Montezuma County reservoir known for walleye and pike.",
   tips=["Walleye on jigs in spring; pike after ice-off."],
   access="State Wildlife Area.", best="Spring", shops=[])
lk(id="puett-res", wc="91885", name="Puett Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Reservoir near Dolores with smallmouth bass, crappie, yellow perch and northern pike.",
   tips=["Smallmouth and pike in spring and summer; perch and crappie on small jigs."],
   access="State Wildlife Area / public access; check posted rules.", best="Spring and summer", shops=[])
lk(id="summit-res-montezuma", wc="92445", name="Summit Reservoir", region=GSW, kind="reservoir", rating=2.5,
   summary="Montezuma County reservoir near Dolores with bass, catfish, crappie and trout.",
   tips=["Trout in cool months; bass and crappie in late spring and summer."],
   access="State Wildlife Area.", best="Spring", shops=[])

# ------------------------------------------------------------------ GRAND VALLEY, WESTERN SLOPE & NORTHWEST
lk(id="highline-lake", wc="67315", name="Highline Lake", region=GV, kind="reservoir", rating=2.5,
   summary="Highline Lake State Park near Loma: bass, crappie, catfish and stocked trout in the cool months.",
   tips=["Trout in winter and spring; bass and crappie in summer."],
   access="State park (park pass required) with ramp and campground.", best="Spring and fall", shops=["Western Anglers"])
lk(id="mack-mesa-lake", wc="68153", name="Mack Mesa Lake", region=GV, kind="reservoir", rating=2.5,
   summary="Small lake next to Highline Lake, stocked with trout and kept quiet for anglers.",
   tips=["Shore and small-craft fishing for stocked trout in cool months."],
   access="Highline Lake State Park (park pass required).", best="Fall through spring", shops=["Western Anglers"])
lk(id="juniata-res", wc="72049", name="Juniata Reservoir", region=GV, kind="reservoir", rating=2.5,
   summary="Grand Junction city reservoir at the base of Grand Mesa with stocked trout, plus bass and walleye.",
   tips=["Trout from shore in spring and fall; check the Regs tab for special rules."],
   access="City of Grand Junction; seasonal, walk-in.", best="Spring and fall", shops=["Western Anglers"])
lk(id="harvey-gap-res", wc="67226", name="Harvey Gap Reservoir", region=GV, kind="reservoir", rating=2.5,
   summary="Harvey Gap State Park near Silt with trout, bass and pike.",
   tips=["Trout in spring and fall; pike and bass in summer."],
   access="State park (park pass required); small-boat limits.", best="Spring and fall", shops=["Roaring Fork Anglers"])
lk(id="sweitzer-lake", wc="89501", name="Sweitzer Lake", region=GV, kind="reservoir", rating=2,
   summary="Sweitzer Lake State Park in Delta. CPW lists mainly carp and green sunfish here; it is more of a paddling and birding lake than a fishing destination.",
   tips=["Carp on the flats in summer."],
   access="State park (park pass required).", best="Summer", shops=["Gunnison Gorge Anglers"])
lk(id="kenney-res", wc="73003", name="Kenney Reservoir", region=NNW, kind="reservoir", rating=2.5,
   summary="White River reservoir near Rangely with catfish, crappie, carp and stocked trout.",
   tips=["Catfish and crappie in summer; stocked trout in cool months."],
   access="Town of Rangely / public ramp and campground.", best="Spring and summer", shops=[])
lk(id="rio-blanco-lake", wc="69458", name="Rio Blanco Lake", region=NNW, kind="reservoir", rating=2,
   summary="State Wildlife Area reservoir on the White River west of Meeker with warmwater fish.",
   tips=["Bass, crappie and tiger muskie in spring and summer."],
   access="State Wildlife Area.", best="Spring and summer", shops=["Meeker Sporting Goods"])
lk(id="yamcolo-res", wc="72241", name="Yamcolo Reservoir", region=NNW, kind="reservoir", rating=2.5,
   summary="Flat Tops reservoir south of Yampa with trout.",
   tips=["Shore fishing near the dam; float tubes."],
   access="Routt National Forest; dirt road.", best="June-September", shops=["Steamboat Flyfisher"])
lk(id="cowdrey-lake", wc="54508", name="Cowdrey Lake", region=NNW, kind="reservoir", rating=3,
   summary="North Park State Wildlife Area lake near Cowdrey with big trout.",
   tips=["Chironomids and leeches under an indicator; ice fishing when safe."],
   access="State Wildlife Area.", best="May-June, September-October and safe ice", shops=["North Park Anglers"])
lk(id="meadow-creek-res", wc="71326", name="Meadow Creek Reservoir", region=CEN, kind="reservoir", rating=2.5,
   summary="High reservoir above Tabernash in the Indian Peaks foothills with trout.",
   tips=["Shore and float tubes; small flies and lures."],
   access="Arapaho National Forest; rough road, campground.", best="July-September", shops=[])
