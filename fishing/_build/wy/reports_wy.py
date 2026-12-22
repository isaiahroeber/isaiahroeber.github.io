# First Wyoming shop reports (read 2026-12-22, our own words). Merged into data/reports.json at launch; the daily task keeps them fresh after that.
CR=("Crazy Rainbow Fly Fishing","https://crazyrainbow.net/2026/12/18/fishing-report-12-18-2026/","2026-12-18")
SP=("St. Peter's Fly Shop","https://stpetes.com/pages/grey-reef-fishing-report","2026-12-20")
WC=("WorldCast Anglers","https://worldcastanglers.com/snake-river-fishing-report-worldcast-anglers/","2026-12-21")
OS=("Orvis","https://fishingreports.orvis.com/west/wyoming/shoshone-river","2026-12-14")
OW=("Orvis","https://fishingreports.orvis.com/west/wyoming/wind-river","2026-12-08")
def e(s,t,f,v=None):
    d=dict(date=s[2],source=s[0],url=s[1],summary=t,flies=f)
    if v: d['verdict']=v
    return d
snake=e(WC,"Winter flows are set at about 280 cfs below the dam, low and clear. Fish midday, not at dawn. Nymph the slow banks, drop-offs and tailouts, swing a streamer, and watch for midge risers.",["Midges","Small nymphs","Streamers"],"fair")
ITEMS={
 'grey-reef':[e(SP,"Fishing well despite the cold at 446 cfs. Lead with a leech, worm or annelid and trail a small midge. Slow-stripped leech and crayfish streamers also move fish in the deeper pools.",["Sparkle Worm red #10","Pine Squirrel Leech rust #10","Small midges"],"good"),
              e(CR,"A solid winter bet at 456 cfs and easy to wade. Leeches and worms lead the nymph rig, with BWOs and midges behind them. Streamers are producing too.",["Leeches","Worms","BWO nymphs","Midges"],"good")],
 'miracle-mile':[e(CR,"Picked up lately, with some very large fish landed. Strip or swing streamers, or nymph worms, leeches, baetis and midges. About 525 cfs. Snow can make the road bad, and there's little cell service.",["Streamers","Worms","Leeches","Baetis nymphs","Midges"],"good")],
 'fremont-canyon':[e(CR,"Fishing well at 80 cfs. Bring more BWO and midge patterns than you'd carry on the Reef, plus small streamers, worms and leeches.",["BWO nymphs","Midges","Small streamers","Leeches"],"good")],
 'snake-dam':[snake],'snake-wilson':[snake],
 'flat-creek-refuge':[],
 'shoshone-cody':[e(OS,"Flows have dropped and fishing has been excellent. Nymphs under an indicator are the steadiest bet, streamers work too, and BWOs and midges come off from 11 to 3 on cloudy days.",["Bead Head Caddis Pupa #12-16","Prince Nymph #12-16","Black Woolly Bugger #6-12","Griffith's Gnat #16-20"],"good")],
 'wind-dubois':[e(OW,"Dry-fly fishing is slowing down for the season. Euro nymphs and streamers are the way to go, with the best window from 10 to 3.",["Prince #10","Hot Head Euro Pheasant Tail #18","Zebra Midge #16-18"],"fair")],
}
ITEMS={k:v for k,v in ITEMS.items() if v}
