"""Builds data/fish.json: which fish live in each featured water and how big they run.

Species lists: the curated list for each river plus every species the CPW Colorado Fishing Atlas lists
at its stream spots along that river (within 250 m), and the Atlas list for each lake.
Sizes: a general guide by species and kind of water (not survey data), plus water-specific notes
taken from CPW fishery surveys, CPW news and other cited sources, and CPW state records.
Run from the site folder: python3 ../build/fish.py
"""
import json, math, re

W = json.load(open('data/waters.json')); L = json.load(open('data/lakes.json')); S = json.load(open('data/spots.json'))

# ---------------------------------------------------------------- species reference
# sz: typical low, typical high, "big for here" (inches) by kind of water
# small = small creek or meadow stream, river = freestone river, tail = tailwater, lake = mountain reservoir/lake,
# alpine = high lake, warm = low-elevation reservoir
SP = {
 'brown': dict(n='Brown trout', g=1, nat='Not native (from Europe), wild in most rivers', sp='Oct–Nov',
   id='Golden-brown with black and red spots, often with pale halos; few or no spots on the tail.',
   sz=dict(small=[7, 12, 15], river=[10, 16, 20], tail=[12, 18, 22], lake=[12, 20, 26], alpine=[8, 14, 18], warm=[12, 18, 24]),
   rec=dict(lb=[30.50, 1988, 'Roaring Judy Ponds'], inch=[30.00, 2025, 'Dillon Reservoir'])),
 'rainbow': dict(n='Rainbow trout', g=1, nat='Not native (from the Pacific coast); wild in some rivers, stocked in many', sp='Spring (Mar–May, later up high)',
   id='Pink-red stripe down the side and small black spots all over, tail included.',
   sz=dict(small=[7, 11, 14], river=[10, 15, 20], tail=[12, 18, 24], lake=[11, 16, 22], alpine=[8, 13, 16], warm=[10, 14, 20]),
   rec=dict(lb=[19.63, 2003, 'Morrow Point Reservoir'], inch=[29.75, 2022, 'Blue River'])),
 'cutthroat': dict(n='Cutthroat trout', g=1, nat='Native: Colorado\u2019s only native trout (greenback, Colorado River and Rio Grande strains)', sp='May–Jul (by elevation)',
   id='Red-orange slash under the lower jaw; spots get heavier toward the tail.',
   sz=dict(small=[6, 10, 13], river=[9, 14, 18], tail=[10, 15, 20], lake=[10, 16, 22], alpine=[8, 13, 16], warm=[10, 14, 18]),
   rec=dict(lb=[16.00, 1964, 'Twin Lakes'], inch=[22.25, 2026, 'Ruybalid Lake'])),
 'snake': dict(n='Snake River cutthroat', g=1, nat='A cutthroat strain from Wyoming and Idaho, stocked in Colorado (not native here)', sp='Spring',
   id='A cutthroat with very fine, pepper-like black spots and the red jaw slash.',
   sz=dict(small=[8, 12, 15], river=[10, 15, 20], tail=[12, 16, 20], lake=[12, 18, 24], alpine=[9, 14, 18], warm=[12, 16, 20]),
   rec=dict(lb=[17.16, 2005, 'Blue River'])),
 'cutbow': dict(n='Cutbow', g=1, nat='Hybrid of rainbow and cutthroat; CPW stocks them in many reservoirs', sp='Spring',
   id='Looks like a rainbow with a faint red jaw slash; spotting falls between the two parents.',
   sz=dict(small=[8, 12, 15], river=[10, 16, 20], tail=[12, 18, 24], lake=[13, 19, 24], alpine=[9, 14, 18], warm=[12, 16, 20]),
   rec=dict(lb=[20.30, 2025, 'Spinney Mountain Reservoir'], inch=[28.50, 2026, 'Eleven Mile Reservoir'])),
 'brook': dict(n='Brook trout', g=1, nat='Not native (from the eastern US); a char, often overcrowded and small', sp='Sep–Oct',
   id='Wormy light markings on a dark back, red spots with blue halos, white front edges on the lower fins.',
   sz=dict(small=[5, 9, 12], river=[6, 10, 14], tail=[8, 12, 16], lake=[7, 11, 16], alpine=[6, 10, 14], warm=[8, 11, 14]),
   rec=dict(lb=[8.56, 2022, 'Waterdog Lake'], inch=[22.25, 2025, 'Long Lake'])),
 'tiger': dict(n='Tiger trout', g=1, nat='Sterile hybrid of brown and brook trout, stocked by CPW', sp='None (sterile)',
   id='Bold maze-like markings over the whole body.',
   sz=dict(small=[8, 12, 15], river=[10, 14, 18], tail=[10, 15, 20], lake=[10, 15, 20], alpine=[9, 14, 18], warm=[10, 15, 20]),
   rec=dict(lb=[10.25, 2017, 'Rowdy Lake'], inch=[24.00, 2024, 'Deep Slough Lake'])),
 'splake': dict(n='Splake', g=1, nat='Hybrid of lake trout and brook trout, stocked by CPW', sp='Fall',
   id='Pale spots on a dark body and a slightly forked tail (between a brookie\u2019s square tail and a laker\u2019s deep fork).',
   sz=dict(lake=[12, 18, 24], alpine=[10, 15, 20], warm=[12, 16, 20], river=[10, 14, 18], small=[8, 12, 15], tail=[10, 15, 20]),
   rec=dict(lb=[18.94, 1976, 'Island Lake (Grand Mesa)'], inch=[20.50, 2024, 'Carter Reservoir'])),
 'laker': dict(n='Lake trout (mackinaw)', g=1, nat='Not native (from the Great Lakes); a deep-water char', sp='Sep–Oct, on rocky shoals',
   id='Light spots on gray, deeply forked tail. Usually caught deep, except right after ice-out.',
   sz=dict(lake=[18, 28, 36], warm=[18, 26, 34], alpine=[14, 20, 26], river=[16, 24, 30], small=[14, 20, 26], tail=[16, 24, 30]),
   rec=dict(lb=[50.35, 2007, 'Blue Mesa Reservoir'], inch=[41.25, 2024, 'Blue Mesa Reservoir'])),
 'char': dict(n='Arctic char', g=1, nat='Not native; stocked by CPW in Dillon Reservoir', sp='Fall',
   id='Pale spots on a dark or silvery body; spawning males turn red-bellied.',
   sz=dict(lake=[12, 18, 24], warm=[12, 18, 24], alpine=[10, 15, 20], river=[10, 15, 20], small=[10, 15, 20], tail=[12, 18, 24]),
   rec=dict(lb=[7.48, 2023, 'Dillon Reservoir'], inch=[25.38, 2024, 'Lake Dillon'])),
 'kokanee': dict(n='Kokanee salmon', g=2, nat='Landlocked sockeye salmon, stocked by CPW', sp='Sep–Oct run up rivers; they die after spawning',
   id='Bright silver with a blue-green back in summer; in fall the spawners turn red with a hooked jaw.',
   sz=dict(lake=[10, 15, 18], warm=[10, 14, 17], alpine=[9, 13, 16], river=[12, 17, 20], small=[12, 16, 19], tail=[12, 17, 20]),
   rec=dict(lb=[6.81, 1986, 'Spinney Mountain Reservoir'], inch=[23.13, 2025, 'South Platte River']),
   note='Kokanee in rivers are fall spawners from a reservoir below. Snagging is legal only on certain waters in season (see Regs).'),
 'whitefish': dict(n='Mountain whitefish', g=3, nat='Native to western Colorado rivers', sp='Oct–Nov',
   id='Silvery with large scales, a small downturned mouth and no spots.',
   sz=dict(river=[10, 15, 18], tail=[10, 15, 18], small=[8, 12, 15], lake=[10, 14, 17], alpine=[8, 12, 15], warm=[10, 14, 17]),
   rec=dict(lb=[5.13, 1982, 'Roaring Fork River'], inch=[20.00, 2023, 'Roaring Fork River'])),
 'grayling': dict(n='Arctic grayling', g=3, nat='Not native; stocked in some high lakes', sp='May–Jun',
   id='Huge sail-like dorsal fin with colored spots; small mouth.',
   sz=dict(alpine=[10, 13, 16], lake=[10, 13, 16], small=[8, 11, 14], river=[9, 12, 15], tail=[9, 12, 15], warm=[10, 13, 16]),
   rec=dict(lb=[1.63, 2002, 'Lower Big Creek Lake'], inch=[17.25, 2025, 'Bonham Reservoir'])),
 'golden': dict(n='Golden trout', g=1, nat='Not native (from California); a few remote high lakes', sp='Jun–Jul',
   id='Gold sides, a red-orange belly band and dark oval marks along the side.',
   sz=dict(alpine=[7, 11, 14], lake=[7, 11, 14], small=[6, 9, 12], river=[6, 9, 12], tail=[7, 11, 14], warm=[7, 11, 14]),
   rec=dict(lb=[3.75, 1979, 'Kelly Lake'])),
 'pike': dict(n='Northern pike', g=4, nat='Not native; preys heavily on trout', sp='Right after ice-out (Mar–Apr)',
   id='Long and toothy, green with rows of light bean-shaped spots. Use pliers: the teeth are sharp.',
   sz=dict(lake=[20, 30, 38], warm=[20, 28, 36], river=[18, 26, 34], small=[16, 22, 28], tail=[18, 26, 34], alpine=[18, 26, 34]),
   rec=dict(lb=[30.69, 2006, 'Stagecoach Reservoir'], inch=[47.25, 2024, 'Elder Reservoir']),
   note='West of the Divide, CPW encourages anglers to keep the pike they catch, to protect native fish (check the Regs tab).'),
 'tigermuskie': dict(n='Tiger muskie', g=4, nat='Sterile hybrid of northern pike and muskellunge, stocked to eat suckers and carp', sp='None (sterile)',
   id='Like a pike but with dark bars or tiger stripes on a light body.',
   sz=dict(lake=[28, 36, 42], warm=[28, 36, 42], river=[26, 34, 40], small=[26, 34, 40], tail=[26, 34, 40], alpine=[26, 34, 40]),
   rec=dict(lb=[40.13, 1994, 'Quincy Reservoir'], inch=[42.50, 2026, 'Spinney Mountain Reservoir'])),
 'walleye': dict(n='Walleye', g=5, nat='Not native; stocked in Front Range and plains reservoirs', sp='Mar–Apr',
   id='Big glassy eyes and a white tip on the lower lobe of the tail.',
   sz=dict(warm=[14, 20, 26], lake=[14, 19, 25], river=[13, 18, 24], small=[12, 16, 20], tail=[13, 18, 24], alpine=[12, 16, 20]),
   rec=dict(lb=[18.81, 1997, 'Standley Lake'], inch=[32.63, 2026, 'Chatfield Reservoir'])),
 'saugeye': dict(n='Saugeye', g=5, nat='Hybrid of walleye and sauger, stocked by CPW', sp='Spring',
   id='Walleye shape with blotchy saddles and spotted fins.',
   sz=dict(warm=[14, 19, 25], lake=[14, 19, 25], river=[13, 18, 24], small=[12, 16, 20], tail=[13, 18, 24], alpine=[12, 16, 20]),
   rec=dict(lb=[10.88, 2001, 'John Martin Reservoir'], inch=[29.88, 2025, 'Bear Creek Reservoir'])),
 'sauger': dict(n='Sauger', g=5, nat='Not native; a few plains reservoirs', sp='Spring',
   id='Like a small walleye with a spotted dorsal fin and no white tail tip.',
   sz=dict(warm=[12, 15, 18], lake=[12, 15, 18], river=[12, 15, 18], small=[10, 13, 16], tail=[12, 15, 18], alpine=[10, 13, 16]),
   rec=dict(lb=[3.38, 2011, 'Horseshoe Reservoir'], inch=[18.00, 2025, 'Douglas Reservoir'])),
 'perch': dict(n='Yellow perch', g=6, nat='Not native; often overpopulated in trout reservoirs', sp='Spring',
   id='Yellow sides with dark vertical bars and orange lower fins.',
   sz=dict(lake=[6, 9, 12], warm=[6, 9, 12], river=[6, 8, 11], small=[5, 7, 10], tail=[6, 8, 11], alpine=[5, 8, 11]),
   rec=dict(lb=[2.56, 2007, 'Seaman Reservoir'], inch=[15.25, 2025, 'Long Pond Reservoir']),
   note='CPW encourages keeping yellow perch at several trout reservoirs, where they compete with trout.'),
 'smallmouth': dict(n='Smallmouth bass', g=7, nat='Not native; a threat to endangered native fish on the West Slope', sp='May–Jun',
   id='Bronze-brown with faint vertical bars; the jaw ends below the eye.',
   sz=dict(warm=[10, 15, 18], lake=[10, 14, 18], river=[8, 13, 17], small=[7, 11, 14], tail=[8, 13, 17], alpine=[8, 12, 15]),
   rec=dict(lb=[6.69, 2011, 'Aurora Reservoir'], inch=[22.00, 2024, 'Valco Ponds']),
   note='West of the Divide, CPW encourages anglers to keep the smallmouth they catch, to protect native fish (check the Regs tab).'),
 'largemouth': dict(n='Largemouth bass', g=7, nat='Not native; warm ponds and low reservoirs', sp='May–Jun',
   id='Green with a dark side stripe; the jaw reaches past the eye.',
   sz=dict(warm=[10, 15, 20], lake=[10, 14, 18], river=[9, 13, 17], small=[8, 12, 15], tail=[9, 13, 17], alpine=[8, 12, 15]),
   rec=dict(lb=[11.38, 1997, 'Echo Canyon Reservoir'], inch=[22.50, 2023, 'a private pond'])),
 'bluegill': dict(n='Bluegill', g=8, nat='Not native; warm ponds and reservoirs', sp='Late spring–summer',
   id='Dark ear flap, small mouth, often an orange breast.',
   sz=dict(warm=[5, 7, 9], lake=[5, 7, 9], river=[5, 7, 9], small=[4, 6, 8], tail=[5, 7, 9], alpine=[4, 6, 8]),
   rec=dict(lb=[2.59, 2019, 'Totten Reservoir'], inch=[11.50, 2025, 'Big Thompson Outfitter Lake'])),
 'greensunfish': dict(n='Green sunfish', g=8, nat='Not native', sp='Summer',
   id='Bigger mouth than a bluegill, blue-green lines on the cheek.',
   sz=dict(warm=[4, 6, 8], lake=[4, 6, 8], river=[4, 6, 8], small=[3, 5, 7], tail=[4, 6, 8], alpine=[3, 5, 7]),
   rec=dict(lb=[1.31, 2001, 'Gravel Pit (Larimer County)'], inch=[10.50, 2025, 'Lake Taviwach #1'])),
 'pumpkinseed': dict(n='Pumpkinseed', g=8, nat='Not native', sp='Summer',
   id='Orange-red spot on the ear flap and wavy blue lines on the cheek.',
   sz=dict(warm=[4, 6, 8], lake=[4, 6, 8], river=[4, 6, 8], small=[3, 5, 7], tail=[4, 6, 8], alpine=[3, 5, 7]), rec={}),
 'redear': dict(n='Redear sunfish', g=8, nat='Not native', sp='Summer',
   id='Red or orange edge on the ear flap.',
   sz=dict(warm=[6, 9, 11], lake=[6, 9, 11], river=[6, 8, 10], small=[5, 7, 9], tail=[6, 8, 10], alpine=[5, 7, 9]),
   rec=dict(lb=[1.44, 2022, 'Stalker Lake'])),
 'crappie': dict(n='Crappie', g=8, nat='Not native; plains and Front Range reservoirs', sp='Spring',
   id='Silvery and deep-bodied: black crappie are speckled, white crappie have faint vertical bars.',
   sz=dict(warm=[7, 10, 13], lake=[7, 10, 13], river=[7, 9, 12], small=[6, 8, 11], tail=[7, 9, 12], alpine=[6, 8, 11]),
   rec=dict(lb=[4.00, 1975, 'Northglenn Lake (white crappie)'], inch=[18.25, 2023, 'McKay Lake (black crappie)'])),
 'channelcat': dict(n='Channel catfish', g=9, nat='Not native in the mountains (native to the plains rivers)', sp='Early summer',
   id='Forked tail and whisker-like barbels; young ones have scattered dark spots.',
   sz=dict(warm=[14, 20, 28], lake=[14, 20, 28], river=[12, 18, 26], small=[12, 16, 22], tail=[12, 18, 26], alpine=[12, 16, 22]),
   rec=dict(lb=[43.38, 2010, 'Aurora Reservoir'], inch=[40.00, 2025, 'Pueblo Reservoir'])),
 'bluecat': dict(n='Blue catfish', g=9, nat='Not native; stocked in Lake Pueblo', sp='Early summer',
   id='Forked tail, straight-edged anal fin, no spots, blue-gray back.',
   sz=dict(warm=[18, 26, 36], lake=[18, 26, 36], river=[16, 24, 32], small=[16, 24, 32], tail=[16, 24, 32], alpine=[16, 24, 32]),
   rec=dict(lb=[33.53, 2023, 'Pueblo Reservoir'], inch=[38.75, 2025, 'Pueblo Reservoir'])),
 'bullhead': dict(n='Bullhead', g=9, nat='Not native', sp='Early summer',
   id='Small catfish with a square tail.',
   sz=dict(warm=[7, 10, 13], lake=[7, 10, 13], river=[7, 10, 13], small=[6, 9, 12], tail=[7, 10, 13], alpine=[6, 9, 12]),
   rec=dict(lb=[5.06, 1993, 'a Delta County farm pond (black bullhead)'], inch=[14.19, 2022, 'James M Robb Colorado River State Park (black bullhead)'])),
 'carp': dict(n='Common carp', g=10, nat='Not native', sp='Late spring',
   id='Big scales, bronze color and two pairs of barbels by the mouth.',
   sz=dict(warm=[16, 24, 30], lake=[16, 24, 30], river=[16, 22, 28], small=[14, 20, 26], tail=[16, 22, 28], alpine=[14, 20, 26]),
   rec=dict(lb=[35.31, 2001, 'Glenmere Park'], inch=[36.00, 2025, 'Valco Pond #2'])),
 'wiper': dict(n='Wiper', g=5, nat='Hybrid of white bass and striped bass, stocked by CPW', sp='None (stocked)',
   id='Silver with broken dark stripes along the side.',
   sz=dict(warm=[14, 20, 26], lake=[14, 20, 26], river=[14, 18, 24], small=[12, 16, 22], tail=[14, 18, 24], alpine=[12, 16, 22]),
   rec=dict(lb=[26.94, 2004, 'Pueblo Reservoir'], inch=[29.00, 2025, 'Aurora Reservoir'])),
 'whitebass': dict(n='White bass', g=5, nat='Not native; a few plains reservoirs', sp='Spring',
   id='Deep silver body with faint, unbroken stripes.',
   sz=dict(warm=[10, 13, 16], lake=[10, 13, 16], river=[10, 13, 16], small=[9, 12, 15], tail=[10, 13, 16], alpine=[9, 12, 15]),
   rec=dict(lb=[4.44, 1963, 'Blue Lake (Bent/Kiowa County)'], inch=[18.50, 2026, 'Lonetree Reservoir'])),
 'striper': dict(n='Striped bass', g=5, nat='Not native', sp='Spring',
   id='Long silver body with bold continuous dark stripes.',
   sz=dict(warm=[18, 26, 34], lake=[18, 26, 34], river=[18, 24, 30], small=[16, 22, 28], tail=[18, 24, 30], alpine=[16, 22, 28]), rec={}),
 'drum': dict(n='Freshwater drum', g=10, nat='Not native in the mountains', sp='Summer',
   id='Humped back, silvery body and a rounded tail.',
   sz=dict(warm=[12, 16, 20], lake=[12, 16, 20], river=[12, 16, 20], small=[10, 14, 18], tail=[12, 16, 20], alpine=[10, 14, 18]),
   rec=dict(lb=[17.19, 1978, 'Lonetree Reservoir'])),
 # native big-river fish of the Colorado basin (West Slope warmwater reaches)
 'pikeminnow': dict(n='Colorado pikeminnow', g=11, nat='Native and federally endangered: release it right away', sp='Jun–Jul',
   id='Long, slim, olive-silver body with a big, toothless mouth; looks like an outsized minnow.',
   sz=dict(warm=[12, 20, 30], river=[12, 20, 30], lake=[12, 20, 30], small=[8, 12, 16], tail=[12, 20, 30], alpine=[8, 12, 16]),
   note='Endangered: it is illegal to keep one. Unhook it in the water and let it go.'),
 'razorback': dict(n='Razorback sucker', g=11, nat='Native and federally endangered: release it right away', sp='Apr–Jun',
   id='Sucker mouth and a sharp, keel-like hump behind the head.',
   sz=dict(warm=[14, 20, 26], river=[14, 20, 26], lake=[14, 20, 26], small=[10, 14, 18], tail=[14, 20, 26], alpine=[10, 14, 18]),
   note='Endangered: it is illegal to keep one.'),
 'humpbackchub': dict(n='Humpback chub', g=11, nat='Native and federally threatened: release it right away', sp='May–Jun',
   id='Big hump behind the small head, small eyes and a forked tail.',
   sz=dict(warm=[8, 12, 16], river=[8, 12, 16], lake=[8, 12, 16], small=[6, 9, 12], tail=[8, 12, 16], alpine=[6, 9, 12]),
   note='Protected: it is illegal to keep one.'),
 'roundtail': dict(n='Roundtail chub', g=11, nat='Native to West Slope rivers; a species of concern', sp='May–Jul',
   id='Silver, streamlined chub with a deeply forked tail.',
   sz=dict(warm=[8, 13, 18], river=[8, 13, 18], lake=[8, 13, 18], small=[6, 9, 12], tail=[8, 13, 18], alpine=[6, 9, 12]),
   note='Check the Regs tab: CPW protects roundtail chub in many waters; release them unless the regulations say otherwise.'),
 'flannelmouth': dict(n='Flannelmouth sucker', g=11, nat='Native to West Slope rivers; a species of concern', sp='Apr–Jun',
   id='Sucker with big, fleshy lips and a long, slender body.',
   sz=dict(warm=[12, 18, 24], river=[12, 18, 24], lake=[12, 18, 24], small=[8, 12, 16], tail=[12, 18, 24], alpine=[8, 12, 16]),
   note='Native fish: please release it.'),
 'bluehead': dict(n='Bluehead sucker', g=11, nat='Native to West Slope rivers; a species of concern', sp='May–Jul',
   id='Sucker with a bluish head and a mouth built for scraping algae off rocks.',
   sz=dict(warm=[8, 12, 16], river=[8, 12, 16], lake=[8, 12, 16], small=[6, 9, 12], tail=[8, 12, 16], alpine=[6, 9, 12]),
   note='Native fish: please release it.'),
}
ALIAS = {
 'Colorado pikeminnow': 'pikeminnow', 'Razorback sucker': 'razorback', 'Humpback chub': 'humpbackchub', 'Roundtail chub': 'roundtail',
 'Flannelmouth sucker': 'flannelmouth', 'Bluehead sucker': 'bluehead', 'Northern Pike': 'pike', 'Mountain Whitefish': 'whitefish',
 'Brown': 'brown', 'Brown trout': 'brown', 'Rainbow': 'rainbow', 'Rainbow trout': 'rainbow', 'Trout': None,
 'Cutthroat': 'cutthroat', 'Cutthroat trout': 'cutthroat', 'Greenback/Colorado River cutthroat': 'cutthroat', 'Rio Grande cutthroat': 'cutthroat',
 'Snake River cutthroat': 'snake', 'Cutbow': 'cutbow', 'Brook': 'brook', 'Brook trout': 'brook', 'Tiger trout': 'tiger', 'Splake': 'splake',
 'Lake trout': 'laker', 'Kokanee (fall)': 'kokanee', 'Kokanee salmon': 'kokanee', 'Whitefish': 'whitefish', 'Mountain whitefish': 'whitefish',
 'Arctic grayling': 'grayling', 'Golden trout': 'golden', 'Northern pike': 'pike', 'Tiger muskie': 'tigermuskie', 'Walleye': 'walleye',
 'Saugeye': 'saugeye', 'Sauger': 'sauger', 'Yellow perch': 'perch', 'Smallmouth bass': 'smallmouth', 'Largemouth bass': 'largemouth',
 'Bluegill': 'bluegill', 'Green sunfish': 'greensunfish', 'Pumpkinseed': 'pumpkinseed', 'Redear sunfish': 'redear', 'Black crappie': 'crappie',
 'White crappie': 'crappie', 'Crappie': 'crappie', 'Channel catfish': 'channelcat', 'Blue catfish': 'bluecat', 'Black bullhead': 'bullhead',
 'Yellow bullhead': 'bullhead', 'Common carp': 'carp', 'Wiper': 'wiper', 'White bass': 'whitebass', 'Striped bass': 'striper', 'Freshwater drum': 'drum',
 'Arctic char': 'char',
}
# subspecies wording kept from the curated river lists
SUB = {'Greenback/Colorado River cutthroat': 'Greenback or Colorado River cutthroat (native)', 'Rio Grande cutthroat': 'Rio Grande cutthroat (native)'}

# ---------------------------------------------------------------- water-specific notes (all cited)
SRC = {
 'cpwsv': ('CPW Fishery Survey Summaries', 'https://cpw.state.co.us/fishing/fishery-surveys'),
 'gm': ('CPW Gold Medal policy', 'https://cpw.state.co.us/fishing'),
 'gct': ('Gunnison Country Times, reporting CPW surveys (Jan 2023)', 'https://issuu.com/alanwartesmedia/docs/gtt-2023-01-26/s/18112573'),
 'aj': ('Aspen Journalism, reporting CPW sampling', 'https://aspenjournalism.org/cpw-proposes-increase-to-fryingpan-river-fish-harvest/'),
 'ahra': ('CPW, Arkansas Headwaters fishing page', 'https://cpw.state.co.us/placestogo/parks/ArkansasHeadwatersRecreationArea/Pages/Fishing.aspx'),
 'tu': ('Colorado Trout Unlimited, Gold Medal waters', 'https://coloradogoldmedalwater.tu.org/gold-medal-waters/'),
 'cbs': ('CBS News Colorado, on CPW stocking', 'https://www.cbsnews.com/colorado/news/trout-stocked-in-winter-have-better-chance-of-survival'),
 'ne': ('CPW Northeast Region hot spots', 'https://cpw.state.co.us:443/Documents/Fishing/WhereToGo/HotSpots/NEColoradoHotSpots.pdf'),
 'gf': ('Game & Fish magazine', 'https://www.gameandfishmag.com/editorial/fishing_trout-fishing_rm_aa054504a/194579'),
 'rec': ('CPW state fish records', 'https://cpw.state.co.us/fishing/awards-and-records'),
}
NOTES = {
 'spinney-res': [
  ('CPW\u2019s 2025 net survey: most cutbows were 13\u201316 in, with a second group of 22\u201326 in fish up to about 7 lb; '
   'brown trout were few, mostly 18\u201324 in; northern pike ran from about 13 to 42 in, the biggest near 13 lb.', 'cpwsv'),
  ('CPW reports more pike and fewer young trout growing into big ones, and asks anglers to keep the pike they catch, especially small and mid-size ones.', 'cpwsv')],
 'elevenmile-res': [
  ('CPW stocks cutbows, Snake River cutthroat and kokanee here every year and asks anglers to keep all northern pike and yellow perch.', 'cpwsv'),
  ('Stocked trout go in at about 10 in and usually grow to about 14 in.', 'cbs'),
  ('CPW: some of the biggest kokanee in the state are caught here.', 'ne')],
 'fryingpan': [
  ('CPW sampling found the river about 97% brown trout and 2% rainbows, with the average brown only about 11 in. The very large, mysis-fed fish live in the first stretch below Ruedi Dam.', 'aj')],
 'taylor-hogtrough': [('In 2021 CPW measured more than 400 lb of trout per acre in the Taylor tailwater.', 'gct'),
  ('The mysis-fed rainbows in the catch-and-release water below the dam are some of the largest river trout in the country, and among the hardest to fool.', 'gf')],
 'taylor-canyon': [('In 2021 CPW measured more than 400 lb of trout per acre in the Taylor tailwater upstream.', 'gct')],
 'gunnison-almont': [('In 2021 CPW measured more than 200 lb of trout per acre near Almont, with more than 70 trout of 14 in or longer per acre.', 'gct')],
 'dream-stream': [('CPW calls the South Platte in South Park one of Colorado\u2019s best for quality-size rainbow, brown and cutthroat trout, and says the best water is between Spinney Mountain and Elevenmile reservoirs.', 'ne')],
 'cheesman-canyon': [('CPW: Cheesman Canyon holds rainbows, cutbows and browns and is famous for the size of its trout.', 'cpwsv')],
 'animas-durango': [('The Gold Medal stretch (Lightner Creek to Rivera Crossing Bridge) holds plenty of rainbows and browns of 14\u201318 in.', 'tu')],
}
for k in ['ark-leadville', 'ark-granite-bv', 'ark-browns', 'ark-salida', 'ark-bighorn']:
    NOTES[k] = [('CPW: the Arkansas trout population is about 90% wild brown trout and 10% rainbows, averaging about 2,000 fish per mile.', 'ahra')]
# state records caught in these waters (CPW record tables, Dec 2026)
RECS = {
 'blue-mesa-res': ['Lake trout: 50.35 lb (2007), the state weight record, and 41.25 in (2024), the length record'],
 'spinney-res': ['Cutbow: 20.30 lb (2025), the state weight record', 'Tiger muskie: 42.5 in (2026), the length record', 'Kokanee: 6.81 lb (1986), the weight record by angling'],
 'elevenmile-res': ['Cutbow: 28.5 in (2026), the state length record'],
 'dillon-res': ['Brown trout: 30 in (2025), the state length record', 'Arctic char: 7.48 lb (2023) and 25.38 in (2024), both state records'],
 'twin-lakes': ['Native cutthroat: 16 lb (1964), the state weight record'],
 'island-lake-gm': ['Splake: 18.94 lb (1976), the state weight record (listed as Island Lake, Delta County)'],
 'carter-lake': ['Splake: 20.5 in (2024), the state length record'],
 'chatfield-res': ['Walleye: 32.63 in (2026), the state length record'],
 'standley-lake': ['Walleye: 18.81 lb (1997), the state weight record'],
 'stagecoach-res': ['Northern pike: 30.69 lb (2006), the state weight record'],
 'pueblo-res': ['Wiper: 26.94 lb (2004), the state weight record', 'Blue catfish: 33.53 lb (2023) and 38.75 in (2025), both state records', 'Channel catfish: 40 in (2025), the length record', 'White crappie: 15.75 in (2023), the length record'],
 'big-creek-lakes': ['Arctic grayling: 1.63 lb (2002), the state weight record (Lower Big Creek Lake)'],
}
for k in ['blue-silverthorne', 'blue-middle', 'blue-lower']:
    RECS[k] = ['Rainbow trout: 29.75 in (2022), the state length record, and Snake River cutthroat: 17.16 lb (2005), the weight record, both from the Blue River (CPW doesn\u2019t say which stretch)']
for k in ['roaring-fork-upper', 'roaring-fork-basalt', 'roaring-fork-glenwood']:
    RECS[k] = ['Mountain whitefish: 5.13 lb (1982) and 20 in (2023), both state records, from the Roaring Fork River (CPW doesn\u2019t say which stretch)']

# ---------------------------------------------------------------- joins
def segd(p, a, b):
    k = 111320 * math.cos(math.radians(p[0]))
    ax, ay, bx, by = (a[1]-p[1])*k, (a[0]-p[0])*110540, (b[1]-p[1])*k, (b[0]-p[0])*110540
    dx, dy = bx-ax, by-ay; l2 = dx*dx+dy*dy
    t = max(0, min(1, -(ax*dx+ay*dy)/l2)) if l2 else 0
    return math.hypot(ax+t*dx, ay+t*dy)
def survey_name(u):
    f = u.rsplit('/', 1)[-1].replace('.pdf', '')
    return re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Za-z])(?=[A-Z][a-z])', ' ', f).replace(' At ', ' at ').replace(' The ', ' the ').replace(' Below ', ' below ').replace('below', 'below')
SVFIX = {'Animas River Durango': 'Animas River, Durango', 'Colorado River State Bridge Dotsero': 'Colorado River from Kremmling to Dotsero',
         'Colorado Rivernear Parshall': 'Colorado River at Parshall', 'Gunnison Riverat Gunnison': 'Gunnison River at Gunnison',
         'Mc Phee Reservoir': 'McPhee Reservoir', 'Taylor Riverbelow Taylor Park Res': 'Taylor River below Taylor Park Reservoir',
         'East Delaney Buttes Lake': 'East Delaney Butte Lake', 'North Delaney Buttes Lake': 'North Delaney Butte Lake', 'South Delaney Buttes Lake': 'South Delaney Butte Lake',
         'San Juan River Pagosa Springs': 'San Juan River, Pagosa Springs'}
_sn = survey_name
survey_name = lambda u: SVFIX.get(_sn(u), _sn(u))
STOCK = {'Catchable trout': 'catchable trout (about 10 in)', 'Sub-catchables': 'small fingerling trout', 'Warmwater': 'warmwater fish'}
def stock_txt(vals):
    out = []
    for v in vals:
        for part in re.split(r',\s*|\s+and\s+', v or ''):
            if part in STOCK and STOCK[part] not in out: out.append(STOCK[part])
    return out

streams = [s for s in S if s['t'] == 'Stream or River']
lw = {s['wc']: s for s in S if s.get('wc')}
def kind_river(w):
    t = w['type'].lower()
    if re.search(r'warmwater|plains|urban|desert', t): return 'warm'
    if re.search(r'small|meadow stream|national park', t): return 'small'
    if re.search(r'tailwater|mysis', t): return 'tail'
    return 'river'
def kind_lake(l):
    if l['kind'] == 'alpine': return 'alpine'
    return 'warm' if (l.get('el') or 9000) < 6500 else 'lake'

OUT = {}
for w in W:
    g = w['geo']; la = [p[0] for p in g]; lo = [p[1] for p in g]
    bb = (min(la)-.01, min(lo)-.013, max(la)+.01, max(lo)+.013)
    near = []
    for s in streams:
        p = s['ll']
        if not (bb[0] <= p[0] <= bb[2] and bb[1] <= p[1] <= bb[3]): continue
        if min(segd(p, g[i-1], g[i]) for i in range(1, len(g))) <= 250: near.append(s)
    fish, seen = [], set()
    for nm in w['species']:
        k = ALIAS.get(nm)
        if k and k not in seen: seen.add(k); fish.append([k, 1, SUB.get(nm, '')])
    for s in near:
        for nm in s.get('sp') or []:
            k = ALIAS.get(nm)
            if k and k not in seen: seen.add(k); fish.append([k, 0, ''])
    sv = next((survey_name(s['sv']) for s in near if s.get('sv')), None)
    OUT[w['id']] = dict(k=kind_river(w), f=fish, st=stock_txt([s.get('s') for s in near]), sv=sv,
                        n=[[t, s] for t, s in NOTES.get(w['id'], [])], r=RECS.get(w['id'], []))
for l in L:
    fish, seen = [], set()
    for nm in l.get('sp') or []:
        k = ALIAS.get(nm)
        if k and k not in seen: seen.add(k); fish.append([k, 1, ''])
    if l['id'] == 'dillon-res' and 'char' not in seen: fish.append(['char', 1, ''])
    fish.sort(key=lambda f: (SP[f[0]]['g'], ['brown', 'rainbow', 'cutbow', 'cutthroat', 'snake', 'brook', 'laker', 'splake', 'tiger', 'char', 'golden'].index(f[0]) if f[0] in ['brown', 'rainbow', 'cutbow', 'cutthroat', 'snake', 'brook', 'laker', 'splake', 'tiger', 'char', 'golden'] else 99))
    s = lw.get(l['wc'])
    OUT[l['id']] = dict(k=kind_lake(l), f=fish, st=stock_txt([l.get('st')]), sv=survey_name(s['sv']) if s and s.get('sv') else None,
                        n=[[t, s2] for t, s2 in NOTES.get(l['id'], [])], r=RECS.get(l['id'], []))

ref = {k: {kk: vv for kk, vv in v.items()} for k, v in SP.items()}
json.dump({'v': 1, 'asof': 'Dec 2026', 'sp': ref, 'src': SRC, 'w': OUT}, open('data/fish.json', 'w'), separators=(',', ':'), ensure_ascii=False)
miss = sorted({nm for w in W for nm in w['species'] if nm not in ALIAS} | {nm for l in L for nm in l.get('sp') or [] if nm not in ALIAS})
print('waters', len(OUT), 'missing aliases', miss)
print('no species:', [k for k, v in OUT.items() if not v['f']])
print('surveys:', sum(1 for v in OUT.values() if v['sv']))
import os; print(os.path.getsize('data/fish.json'), 'bytes')
