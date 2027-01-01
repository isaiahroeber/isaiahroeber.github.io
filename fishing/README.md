# Cutbank: Colorado fishing map

A mobile-first map of Colorado trout streams and lakes. It runs entirely in the browser and works offline once saved.

## What it does
- **Live flows** from the USGS Water Data API (`api.waterdata.usgs.gov`) and Colorado DWR telemetry (`dwr.state.co.us`), refreshed every 15 minutes, plus USGS water temperature where a gauge reports it.
- **Flow estimates** for reaches whose gauge is offline, iced or seasonal. Depending on the reach, the estimate uses an index gauge (scaled by the two gauges' long-term medians for the date), the sum of upstream gauges, the difference between two gauges, or a fixed fraction of a nearby gauge. Estimated values are marked with `*`.
- **% of normal** and typical range for the date, from USGS day-of-year percentiles.
- **Stream quality ratings** (1-5) for 57 curated reaches, with Gold Medal / CPW Quality Water status.
- **Public vs. private access**: each reach is intersected with CPW State Wildlife Areas, COMaP v10 public land and PAD-US. Public stretches are drawn solid, private or unknown dashed. Tap the map (zoomed in) to check ownership at any point.
- **Road access**: zoomed in, roads are colored by ownership. Public roads come from CDOT's statewide road inventory (state highways plus the county and city roads counties certify as open to the public, `ADMINCLASS` 1/2, with `GOVLEVEL` 26 marking private roads), the USFS Motor Vehicle Use Map (with seasonal open dates) and BLM's public routes. Other roads come from the USGS National Map (Census TIGER and Forest Service roads) and OpenStreetMap (`access=private`, gates); a line that retraces an official road is hidden. Tapping a road shows its record, who owns the land there and what that means for getting to the water. All of this is queried live in the browser and cached by the service worker.
- **Ways in**: each river's Access tab lists spots where an open public road reaches public land along the river's public stretches, with the straight-line walk; the road point and the halfway point are checked for public land. Results are cached on the device for 3 weeks.
- **Species**: each river and lake has a Species tab: every species CPW lists there, typical and big sizes for that kind of water, how to tell them apart, native or not, spawning season, Colorado records, and water-specific notes from CPW surveys (built by `_build/fish.py` into `data/fish.json`).
- **CPW special regulations**: CPW's official text for each reach, plus live CPW drought or voluntary closures.
- **Flies and tactics**: hatch calendars by water type, what's hatching this month, fly patterns with sizes, and tactics adjusted for today's flow, temperature and season.
- **Fly-shop reports**: a daily scheduled Claude task summarizes the latest public shop reports into `data/reports.json`. Each report can carry a verdict (good / fair / poor / avoid / closed). A recent poor, avoid or closed verdict overrides the flow-based rating, so a creek with an OK flow but a shop saying "skip it" shows as skip it.
- **Seasonal access**: `data/seasonal.json` lists dated road and area closures (East Portal Road, Chukar Road, Spinney Mountain SP, Independence Pass, etc.). Date-bounded closures in CPW regulation text are detected automatically.
- **Lakes**: 82 curated lakes and reservoirs (major reservoirs, Gold Medal lakes and popular alpine lakes) with CPW outlines, species, ice-fishing flag and special regulations, nearby boat ramps, Colorado DWR reservoir storage, a typical ice season by elevation (bigger lakes freeze later) and fly / spin / ice tactics by species and season. All 889 CPW lake points also show species, ice-fishing flag and regulations in their popups.
- **Maps**: USGS Topo, USGS Imagery+Topo, Esri satellite and OpenTopoMap base layers, with links out to Google Earth, Google Maps directions and CalTopo.
- **Offline**: a service worker caches the app and data. "Save this area" stores USGS topo tiles for the current view.

## Data refresh
- `data/reports.json`: updated daily by the scheduled task.
- `data/waters.json`, `spots.json`, `goldmedal.json`, `ramps.json`, `stats/`, `medians.json`: rebuilt by `_build/build.py` and `_build/stats.py` (run yearly, or after CPW's April 1 regulation change).
- `data/medians.json`, `gaugeinfo.json`: rebuilt by `_build/gauge_extra.py` (typical flows and seasons for Colorado DWR gauges, used when a gauge is iced or off for winter).
- `data/lakes.json`, `lakeregs.json` and the species in `spots.json`: rebuilt by `_build/lakes.py` (run after `build.py`). Lake text lives in `_build/lakes_curated.py`; tactics in `data/laketactics.json`.
- To add or edit a reach, change `_build/reaches.py` and re-run `python3 _build/build.py --only=<id>`.

## Sources
USGS Water Data for the Nation · Colorado Division of Water Resources (HydroBase/telemetry) · Colorado Parks & Wildlife Colorado Fishing Atlas (fishing points, State Wildlife Areas, special regulations, Gold Medal waters) · COMaP v10 (CSU) · USGS PAD-US 4 · Esri USA Rivers & Streams (NHD) · National Weather Service · local fly-shop reports (linked).

Ratings, ideal flow ranges and hatch timing are a guide's judgment, not official CPW values. Always confirm regulations and posted boundaries on the water.
- Icon and welcome art: the owner's own brown trout drawing (`_build/trout_drawing.png`), recolored cream and navy on a blue contour background by `_build/kype_art.py` into `icons/kype-*.png`, `kype-fish.png` and `kype-preview.png`.
- **Colors**: navy blue to match the icon. The previous green look is saved on the `green-look` branch.
- **Name and link preview**: the app is called Cutbank (page title, home-screen name, manifest). `kype-preview.png` is the image shown when the link is shared, made by `_build/share_image.py`.

- **Daily data job** (`.github/workflows/kype-data.yml` running `_build/update_data.py`, twice a day): writes `data/wx.json` (Open-Meteo weather, past week + 4 days, used for the weather strip and the water-temperature estimate), `data/snow.json` (NRCS SNOTEL snowpack near each water) and `data/stocking.json` (CPW stocking report). `data/update_status.json` shows what worked on the last run.
- **Water temperature**: gauge reading when there is one; otherwise an estimate (freestones from the last five days of air temperature, tailwaters from a seasonal dam-release curve), always marked "est.". Estimates never flip a rating to "too warm".
- **Runoff**: spring high water on freestones is labeled "Runoff", and each river shows nearby snowpack with a season-appropriate outlook.

- **Statewide coverage** (Dec 2026): 91 rivers and 146 lakes across six regions, including warmwater rivers (lower Colorado, lower Gunnison, Yampa, White, plains South Platte and Arkansas) and plains reservoirs. Warmwater rivers use the `warm_river`, `warm_mixed` and `plains_river` profiles in `data/hatches.json` (a bite calendar instead of hatches).
- **Rebuilding map data**: edit `fishing/_build/BUILD_REQUEST` (first line `only=<reach ids>` or `only=all`) and push. `.github/workflows/kype-build.yml` runs the build scripts on GitHub (river lines, public land, CPW regulations, gauge statistics, lakes, fish) and commits the results; `data/build_log.txt` has the log.

- **3D view** (`3d.html?w=<reach id>`): MapLibre GL (vendored in `lib/`) with real terrain, a flyover, and sun/shade along the river for any date and time. Data per reach is `data/3d/<id>.json`, built on GitHub by `.github/workflows/kype-3d.yml`. To add a reach, put its id in `_build/BUILD3D_REQUEST`, push, then add the id to `HAS3D` in `app.js`.
