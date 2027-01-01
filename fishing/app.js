/* Cutbank. Colorado, Wyoming and neighbors: live flows, access, regs & flies.
   Data: USGS Water Data API, Colorado DWR HydroBase REST, CPW Colorado Fishing Atlas (COMaP, SWAs, regs),
   PAD-US, NWS forecasts. Static data in /data is rebuilt by build/build.py. */
/* HOW TO READ THIS FILE
   The order things happen when Cutbank opens (see "boot" at the very bottom):
     loadStatic()  -> load rivers, lakes and fish from data/
     loadLive()    -> get live flows
     computeAll()  -> work out a condition and score for every water
     drawWaters()  -> draw them on the map
     renderPanel() -> fill in the list or the page you're on
   Search for "/* ----" to jump from section to section.
   $('#name') finds the piece of the page with that id. */
(() => {
  'use strict';
  const $ = (s, el = document) => el.querySelector(s);
  // Makes text safe to put in the page, so a stray < can't break anything.
  const esc = s =>
    String(s ?? '').replace(
      /[&<>"']/g,
      c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
    );
  // Saves small things on the phone (favorites, settings, spots) so they're there next time.
  const LS = {
    get(k, d) {
      try {
        const v = localStorage.getItem('cofish.' + k);
        return v ? JSON.parse(v) : d;
      } catch {
        return d;
      }
    },
    set(k, v) {
      try {
        localStorage.setItem('cofish.' + k, JSON.stringify(v));
      } catch {}
    },
  };
  const LIVE_BBOX = [-117.3, 36.95, -102.0, 49.05];
  // four colors: good, okay, poor or closed, no info. Ice is a snowflake, not a color of its own
  const TONE = {
    prime: 'g',
    good: 'g',
    open: 'a',
    cold: 'a',
    lowok: 'a',
    high: 'a',
    ice: 'a',
    poor: 'r',
    avoid: 'r',
    unsafe: 'r',
    low: 'r',
    blown: 'r',
    hot: 'r',
    closed: 'r',
    snow: 'n',
    noice: 'n',
    unk: 'n',
  };
  const COLORS = Object.fromEntries(
    Object.entries(TONE).map(([k, t]) => [k, { g: '#1f9d55', a: '#d99a00', r: '#cf3e4f', n: '#858e98' }[t]]),
  );
  const FLAKE =
    '<path d="M12 5.500v13M6.400 8.750l11.200 6.500M17.600 8.750l-11.200 6.500M9.900 6.300 12 8.200l2.100-1.900M9.900 17.700 12 15.800l2.100 1.900" stroke-width="1.700"/>';
  const SYMP = {
    good: '<path d="m7 12.300 3.500 3.500 6.700-7"/>',
    a: '<path d="M7.200 12h9.600"/>',
    r: '<path d="m8 8 8 8M16 8l-8 8"/>',
    n: '<path d="M9.300 9.400a2.800 2.800 0 1 1 4.200 2.500c-1 .6-1.500 1.100-1.500 2.100M12 17.300v.1"/>',
  };
  // a filled check needs a shop report; good flow on its own gets a hollow one
  const symOf = (code, cold) => {
    const t = TONE[code] || 'n',
      ring = code === 'prime',
      ice = cold || ['ice', 'cold', 'snow', 'noice'].includes(code);
    return `<svg class="sym t-${t}${ring ? ' ring' : ''}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="${ring ? 9.4 : 10.5}"/><g>${ice ? FLAKE : t === 'g' ? SYMP.good : SYMP[t]}</g></svg>`;
  };
  const sym = w =>
    symOf(w.c.code, w.c.code === 'unsafe' || (w.gauge && w.c.code === 'unk' && /ice/i.test(w.c.label)));
  const LEVEL = ['', 'Light', 'Good', 'Peak'];
  const LEVELC = ['#eee', '#cfe6d6', '#7cc596', '#1f9d55'];
  // ---- states: wording, sources and rules that differ. Everything about a state other than Colorado lives in states.js
  const SC = window.KYPE_STATES;
  const LIVE_ST = Object.keys(SC); // states with data files: data/<code>/*.json
  const inPoly = (p, rs) => {
    let k = false;
    for (const r of rs)
      for (let i = 0, j = r.length - 1; i < r.length; j = i++)
        if (
          r[i][0] > p[0] !== r[j][0] > p[0] &&
          p[1] < ((r[j][1] - r[i][1]) * (p[0] - r[i][0])) / (r[j][0] - r[i][0]) + r[i][1]
        )
          k = !k;
    return k;
  };
  const inBox = (p, b) => p[0] >= b[0][0] && p[0] <= b[1][0] && p[1] >= b[0][1] && p[1] <= b[1][1];
  const COBOX = [
    [36.9925, -109.0603],
    [41.0007, -102.0409],
  ];
  const stAt = p => LIVE_ST.find(k => inBox(p, SC[k].b) && inPoly(p, SC[k].poly)) || 'CO';
  const boxHit = (a, b) => a[0][0] < b[1][0] && a[1][0] > b[0][0] && a[0][1] < b[1][1] && a[1][1] > b[0][1];
  const stSeen = () => {
    const b = map.getBounds(),
      v = [
        [b.getSouth(), b.getWest()],
        [b.getNorth(), b.getEast()],
      ];
    return ['CO', ...LIVE_ST].filter(k => boxHit(v, k === 'CO' ? COBOX : SC[k].b));
  };
  const stOf = w => (w && w.state) || 'CO';
  const isX = w => stOf(w) !== 'CO'; // a water outside Colorado
  const cfg = w => SC[stOf(w)];
  const stName = w => (isX(w) ? cfg(w).n : 'Colorado');
  const STATES = {
    all: {
      n: 'All',
      b: [
        [36.99, Math.min(-109.06, ...LIVE_ST.map(k => SC[k].b[0][1]))],
        [Math.max(41, ...LIVE_ST.map(k => SC[k].b[1][0])), -102.05],
      ],
    },
    CO: {
      n: 'Colorado',
      b: [
        [36.99, -109.06],
        [41.0, -102.05],
      ],
    },
    ...Object.fromEntries(LIVE_ST.map(k => [k, { n: SC[k].n, b: SC[k].b }])),
  };
  const RIBBON = {
    blue: ['Blue Ribbon', '600 lb or more of trout per mile'],
    red: ['Red Ribbon', '300 to 599 lb of trout per mile'],
    yellow: ['Yellow Ribbon', '50 to 299 lb of trout per mile'],
    green: ['Green Ribbon', 'under 50 lb of trout per mile'],
    orange: ['Orange Ribbon', 'cool or warmwater game fish'],
  };
  const topBadge = (w, short) =>
    w.gm
      ? `<span class="gm">${short ? 'GOLD' : 'GOLD MEDAL'}</span>`
      : w.rib === 'blue'
        ? `<span class="gm bl">${short ? 'BLUE' : ((isX(w) && cfg(w).ribName) || 'Blue Ribbon').toUpperCase()}</span>`
        : '';
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  // S is the app's memory: every water, the live flows, which tab is open, which water is picked.
  // Most functions read from S or change it, then redraw.
  const S = {
    waters: [],
    byId: {},
    gauges: {},
    usgsSites: {},
    medians: {},
    hatches: null,
    reports: { items: {} },
    gold: [],
    spots: null,
    ramps: null,
    live: {},
    temps: {},
    liveAt: 0,
    offline: false,
    me: null,
    filter: 'all',
    reg: '',
    mode: 'today',
    sort: 'best',
    sel: null,
    tab: 'flies',
    fav: new Set(LS.get('fav', [])),
    closures: [],
    stats: {},
    series: {},
    wx: {},
    st: LS.get('state', 'all'),
    fishBy: {},
    rulesBy: {},
    lakes: [],
    all: [],
    seasonal: {},
    lakeRegs: [],
    lt: null,
    storage: {},
    lakeByWc: {},
  };
  const now = () => new Date();
  const doy = (d = now()) => {
    const m = d.getMonth(),
      D = d.getDate();
    return [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335][m] + D - 1;
  };
  const ago = t => {
    if (!t) return '';
    const m = Math.round((Date.now() - t) / 60000);
    if (m < 1) return 'just now';
    if (m < 60) return m + ' min ago';
    const h = Math.round(m / 60);
    if (h < 48) return h + ' h ago';
    return Math.round(h / 24) + ' days ago';
  };
  const fmtQ = q =>
    q == null ? '—' : q >= 100 ? Math.round(q).toLocaleString() : q >= 10 ? q.toFixed(0) : q.toFixed(1);
  // Distance in km between two [lat, lng] points.
  const km = (a, b) => {
    const R = 6371,
      t = Math.PI / 180,
      dLa = (b[0] - a[0]) * t,
      dLo = (b[1] - a[1]) * t;
    const x = Math.sin(dLa / 2) ** 2 + Math.cos(a[0] * t) * Math.cos(b[0] * t) * Math.sin(dLo / 2) ** 2;
    return 2 * R * Math.asin(Math.sqrt(x));
  };
  const toast = (msg, ms = 2600) => {
    const t = $('#toast');
    t.textContent = msg;
    t.style.display = 'block';
    clearTimeout(toast.h);
    toast.h = setTimeout(() => (t.style.display = 'none'), ms);
  };
  // Downloads a JSON file and gives up after 20 seconds.
  const fetchJSON = async (url, opt = {}) => {
    const ctl = new AbortController();
    const to = setTimeout(() => ctl.abort(), opt.timeout || 20000);
    try {
      const r = await fetch(url, { signal: ctl.signal, headers: opt.headers });
      if (!r.ok) throw new Error(r.status);
      if (fetchJSON.keep) fetchJSON.keep(url, r.clone()); // a trip being saved keeps a copy
      return await r.json();
    } finally {
      clearTimeout(to);
    }
  };
  const usgsKey = () => LS.get('usgsKey', '');
  const usgsUrl = u =>
    usgsKey() ? u + (u.includes('?') ? '&' : '?') + 'api_key=' + encodeURIComponent(usgsKey()) : u;

  /* ------------------------------------------------------------------ map */
  const map = L.map('map', {
    zoomControl: false,
    preferCanvas: true,
    minZoom: 5,
    maxZoom: 18,
    worldCopyJump: false,
  });
  window.__map = map; // handy for debugging from the console
  map.createPane('land').style.zIndex = 350; // public land shading, under roads
  map.createPane('roads').style.zIndex = 390; // road access lines, under the featured rivers
  if (!STATES[S.st]) S.st = 'all';
  const midPad = () =>
    S.mode === 'explore' && !S.sel && !S.trail
      ? 130
      : innerHeight * (S.mode === 'today' && !S.sel ? 0.45 : 0.43) + 64; // how much of the map the list covers
  const fitState = () =>
    map.fitBounds(
      STATES[S.st].b,
      innerWidth >= 900
        ? { paddingTopLeft: [LS.get('side0') ? 10 : 420, 90], paddingBottomRight: [10, 10] }
        : { paddingTopLeft: [5, 110], paddingBottomRight: [5, midPad()] },
    );
  fitState();
  // + and - zoom on the part of the map you can see, not the part hidden behind the list
  const seenMid = () => {
    const s = map.getSize(),
      r = $('#panel').getBoundingClientRect();
    return innerWidth >= 900
      ? L.point((Math.max(0, r.right) + s.x) / 2, s.y / 2)
      : L.point(s.x / 2, (110 + Math.max(200, Math.min(s.y, r.top))) / 2);
  };
  const ZoomSeen = L.Control.Zoom.extend({
    _zoomIn(e) {
      if (!this._disabled && map.getZoom() < map.getMaxZoom())
        map.setZoomAround(seenMid(), map.getZoom() + (e.shiftKey ? 3 : 1));
    },
    _zoomOut(e) {
      if (!this._disabled && map.getZoom() > map.getMinZoom())
        map.setZoomAround(seenMid(), map.getZoom() - (e.shiftKey ? 3 : 1));
    },
  });
  new ZoomSeen({ position: 'bottomright' }).addTo(map);
  L.control.scale({ imperial: true, metric: false, position: 'bottomright' }).addTo(map);
  const USGS = 'https://basemap.nationalmap.gov/arcgis/rest/services/';
  const BASES = {
    topo: {
      name: 'Topo',
      offline: true,
      layer: L.tileLayer(USGS + 'USGSTopo/MapServer/tile/{z}/{y}/{x}', {
        maxNativeZoom: 16,
        maxZoom: 18,
        attribution: 'USGS The National Map',
      }),
    },
    sat: {
      name: 'Satellite',
      layer: L.tileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        { maxNativeZoom: 19, maxZoom: 19, attribution: 'Esri, Maxar, Earthstar Geographics' },
      ),
    },
    otm: {
      name: 'Topo (bold lines)',
      layer: L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {
        subdomains: 'abc',
        maxNativeZoom: 17,
        maxZoom: 18,
        attribution: '© OpenStreetMap contributors, SRTM | OpenTopoMap (CC-BY-SA)',
      }),
    },
  };
  let baseKey = LS.get('base', 'topo');
  if (baseKey === 'imgtopo') baseKey = 'sat';
  /* that combined map was removed */ if (!BASES[baseKey]) baseKey = 'topo';
  BASES[baseKey].layer.addTo(map);

  // ArcGIS dynamic export as an image overlay (no extra library)
  function dynLayer(url, layers, opacity) {
    const ov = L.imageOverlay('data:image/gif;base64,R0lGODlhAQABAAAAACw=', map.getBounds(), {
      opacity,
      interactive: false,
      zIndex: 3,
      pane: 'land',
    });
    let on = false;
    const upd = () => {
      if (!on) return;
      const b = map.getBounds(),
        sz = map.getSize();
      const p1 = L.CRS.EPSG3857.project(b.getSouthWest()),
        p2 = L.CRS.EPSG3857.project(b.getNorthEast());
      const src = `${url}/export?bbox=${p1.x},${p1.y},${p2.x},${p2.y}&bboxSR=3857&imageSR=3857&size=${sz.x},${sz.y}&format=png32&transparent=true&dpi=96&layers=show:${layers}&f=image`;
      const img = new Image();
      img.onload = () => {
        ov.setUrl(src);
        ov.setBounds(b);
      };
      img.onerror = () => {
        if (ov.options.saved && S.trips.length) showSavedLand(); // no signal: use the picture saved with the trip
      };
      img.src = src;
    };
    map.on('moveend', upd);
    return {
      layer: ov,
      add() {
        on = true;
        ov.addTo(map);
        upd();
      },
      remove() {
        on = false;
        map.removeLayer(ov);
      },
    };
  }
  const NDIS = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/';
  const publicLand = dynLayer(NDIS + 'LandAccess2025/MapServer', '0,5', 0.42);
  publicLand.layer.options.saved = true;
  const cpwRegs = dynLayer(NDIS + 'FishingInfo2025/MapServer', '9,33', 0.9);
  // outside Colorado: BLM's surface-ownership tiles, cut out over Colorado, which has its own layer
  const SMA =
    'https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_Cached_without_PriUnk/MapServer/tile/';
  const SmaLand = L.GridLayer.extend({
    createTile(c, done) {
      const t = L.DomUtil.create('canvas', 'leaflet-tile'),
        z = this.getTileSize();
      t.width = z.x;
      t.height = z.y;
      const o = c.scaleBy(z),
        a = map.project([COBOX[1][0], COBOX[0][1]], c.z).subtract(o),
        b = map.project([COBOX[0][0], COBOX[1][1]], c.z).subtract(o);
      const img = new Image();
      img.onerror = () =>
        overzoom('land', c)
          .then(o => o && t.getContext('2d').drawImage(o, 0, 0, z.x, z.y))
          .catch(() => {})
          .finally(() => done(null, t));
      img.onload = () => {
        const g = t.getContext('2d');
        g.drawImage(img, 0, 0, z.x, z.y);
        if (b.x > 0 && a.x < z.x && b.y > 0 && a.y < z.y) g.clearRect(a.x, a.y, b.x - a.x, b.y - a.y);
        done(null, t);
      };
      img.src = `${SMA}${c.z}/${c.y}/${c.x}`;
      return t;
    },
  });
  const smaLand = new SmaLand({
    bounds: STATES.all.b,
    opacity: 0.38,
    pane: 'land',
    maxNativeZoom: 16,
    maxZoom: 18,
    attribution: 'BLM surface ownership',
  });
  const layerPaa = L.layerGroup(),
    paaP = {};
  function loadPaa(k) {
    return (
      paaP[k] ||
      (paaP[k] = fetchJSON(`data/${k.toLowerCase()}/paa.json`).then(
        a =>
          a.forEach(x =>
            small(
              layerPaa,
              L.polygon(x.g, {
                pane: 'land',
                color: '#15803d',
                weight: 1.5,
                fillColor: '#22a558',
                fillOpacity: 0.3,
                interactive: false,
              }),
              null,
              x.g,
            ),
          ),
        () => {
          paaP[k] = null;
        },
      ))
    );
  }
  const hydro = L.tileLayer(USGS + 'USGSHydroCached/MapServer/tile/{z}/{y}/{x}', {
    maxNativeZoom: 16,
    maxZoom: 18,
    opacity: 0.85,
    zIndex: 4,
  });

  const layerWaters = L.layerGroup().addTo(map);
  const layerGold = L.layerGroup();
  const layerGauges = L.layerGroup();
  const layerSpots = L.layerGroup();
  const layerRamps = L.layerGroup();
  const layerStreams = L.layerGroup();
  const layerRest = L.layerGroup(); // every other lake: no record, seen, maybe or listed as unsuitable
  const layerBare = L.layerGroup(); // the ones with nothing on record
  const layerClosures = L.layerGroup().addTo(map);
  const layerTrails = L.layerGroup(),
    layerTrailSel = L.layerGroup().addTo(map),
    layerPins = L.layerGroup();
  const OVER = {
    waters: {
      name: 'Featured rivers & lakes (colored by conditions)',
      on: true,
      add: () => layerWaters.addTo(map),
      rem: () => map.removeLayer(layerWaters),
    },
    public: {
      name: 'Public land and state access areas',
      on: true,
      add: () => {
        publicLand.add();
        landShown.addTo(map);
        smaLand.addTo(map);
        layerPaa.addTo(map);
        zoomLayers();
      },
      rem: () => {
        publicLand.remove();
        map.removeLayer(landShown);
        map.removeLayer(smaLand);
        map.removeLayer(layerPaa);
      },
    },
    roads: {
      name: 'Road access: public vs private roads (zoom in)',
      on: true,
      add: () => refreshRoads(),
      rem: () => {
        map.removeLayer(layerRoads);
        map.removeLayer(layerGates);
        legendRoads();
      },
    },
    gauges: {
      name: 'All live stream gauges (cfs)',
      on: true,
      add: () => {
        drawGauges();
        zoomLayers();
      },
      rem: () => map.removeLayer(layerGauges),
    },
    spots: {
      name: 'More lakes and access points (zoom in)',
      on: true,
      add: () => zoomLayers(),
      rem: () => map.removeLayer(layerSpots),
    },
    streams: {
      name: 'More fishing streams outside Colorado (zoom in)',
      on: true,
      add: () => zoomLayers(),
      rem: () => map.removeLayer(layerStreams),
    },
    rest: {
      name: 'Every other lake, with or without fish records (zoom in)',
      on: true,
      add: () => zoomLayers(),
      rem: () => {
        map.removeLayer(layerRest);
        map.removeLayer(layerBare);
      },
    },
    trails: {
      name: 'Hiking trails (zoom in)',
      on: true,
      add: () => zoomLayers(),
      rem: () => map.removeLayer(layerTrails),
    },
    pins: {
      name: 'My spots',
      on: true,
      add: () => layerPins.addTo(map),
      rem: () => map.removeLayer(layerPins),
    },
    gold: {
      name: 'Gold Medal water (Colorado)',
      on: false,
      add: () => layerGold.addTo(map),
      rem: () => map.removeLayer(layerGold),
    },
    regs: {
      name: 'Special regulation stretches (Colorado)',
      on: false,
      add: () => cpwRegs.add(),
      rem: () => cpwRegs.remove(),
    },
    hydro: {
      name: 'All streams & lakes (USGS hydrography)',
      on: false,
      add: () => hydro.addTo(map),
      rem: () => map.removeLayer(hydro),
    },
    ramps: {
      name: 'Boat ramps',
      on: false,
      add: async () => {
        await loadRamps();
        layerRamps.addTo(map);
      },
      rem: () => map.removeLayer(layerRamps),
    },
  };
  // Decides what shows at each zoom level. z is the zoom: about 7 is a whole state, 15 is one bend in a river.
  function zoomLayers() {
    cullSmall();
    const z = map.getZoom();
    const seen = stSeen(),
      out = seen.filter(k => k !== 'CO');
    if (layOn('spots') && z >= 11) {
      layerSpots.addTo(map);
      if (seen.includes('CO')) loadSpots();
      out.forEach(loadSpotsX);
    } else map.removeLayer(layerSpots);
    if (layOn('streams') && z >= 10) {
      layerStreams.addTo(map);
      out.forEach(loadStreams);
    } else map.removeLayer(layerStreams);
    if (layOn('rest') && z >= 12) {
      layerRest.addTo(map);
      loadRest();
    } else map.removeLayer(layerRest);
    if (layOn('rest') && z >= 13) layerBare.addTo(map);
    else map.removeLayer(layerBare); // lakes with no fish on record come last
    if (layOn('trails') && z >= 12) {
      layerTrails.addTo(map);
      loadTrails();
    } else map.removeLayer(layerTrails);
    if (layOn('public') && z >= 8) out.forEach(loadPaa);
    map.getPane('land').style.display = z < 8 ? 'none' : ''; // far out it's just the rivers
    if (layOn('gauges') && z >= 12) layerGauges.addTo(map);
    else map.removeLayer(layerGauges);
  }
  map.on('moveend', () => zoomLayers());
  // 0 far out: rivers only, 1 a region: small lake dots, 2 close: full pins and river markers
  const zTier = () => {
    const z = map.getZoom();
    return z < 6 ? -1 : z < 8 ? 0 : z < 10 ? 1 : 2;
  };
  let tier = null;
  // redraw when the zoom needs a different look or level of detail, or when you've moved past what's drawn
  let drawn = null;
  map.on('moveend', () => {
    if (!S.all.length || !drawn) return;
    const t = zTier() !== tier;
    if (!t && drawn.d === detail() && holds(drawn, viewBox(0))) return;
    drawWaters();
    if (t) layerClosures.eachLayer(g => g.setStyle && g.setStyle(closureLook));
  });
  // lakes stay hidden far out unless you've picked something that's about particular lakes
  const lakesFar = () =>
    S.mode === 'today' ||
    !!S.reg ||
    !['all', 'rivers', 'gm', 'tail'].includes(S.filter) ||
    !!(S.ff.sp || S.ff.min || S.ff.g);
  const overState = Object.assign(
    Object.fromEntries(Object.entries(OVER).map(([k, v]) => [k, v.on])),
    LS.get('over', {}),
  );

  // Today keeps the map to waters worth fishing; the land, road and access layers belong to Explore (or a water's Access tab)
  const deep = () => S.mode === 'explore' || (S.sel && S.tab === 'access');
  const layOn = k => overState[k] && deep(),
    layNow = {};
  function applyLayers() {
    for (const k of Object.keys(OVER)) {
      if (k === 'waters') continue;
      const on = !!layOn(k);
      if (on === !!layNow[k]) continue;
      layNow[k] = on;
      (on ? OVER[k].add : OVER[k].rem)();
    }
    zoomLayers();
    sync3d();
    $('#layers').classList.toggle('lite', S.mode === 'today');
  }

  function drawTheme() {
    const t = LS.get('theme', 'auto');
    $('#themeSeg').innerHTML = [
      ['light', 'Light'],
      ['dark', 'Dark'],
      ['auto', 'Match my phone'],
    ]
      .map(([k, l]) => `<button data-t="${k}" aria-pressed="${t === k}">${l}</button>`)
      .join('');
    $('#themeSeg').onclick = e => {
      const b = e.target.closest('button');
      if (!b) return;
      LS.set('theme', b.dataset.t);
      setTheme();
      drawTheme();
      sync3d();
    };
  }
  function buildLayerMenu() {
    drawTheme();
    $('#baseList').innerHTML = Object.entries(BASES)
      .map(
        ([k, b]) =>
          `<label><input type="radio" name="base" value="${k}" ${k === baseKey ? 'checked' : ''}> ${esc(b.name)}</label>`,
      )
      .join('');
    $('#overList').innerHTML = Object.entries(OVER)
      .map(
        ([k, o]) =>
          `<label><input type="checkbox" value="${k}" ${overState[k] ? 'checked' : ''}> ${esc(o.name)}</label>`,
      )
      .join('');
    $('#baseList').onchange = e => {
      map.removeLayer(BASES[baseKey].layer);
      baseKey = e.target.value;
      if (!is3d()) BASES[baseKey].layer.addTo(map);
      LS.set('base', baseKey);
      layerStreams.eachLayer(l => l.setStyle && l.setStyle(streamLook(l.kc)));
      for (const T of TRAILS.values()) if (T.line) T.line.setStyle(trLook());
      if (S.all.length) drawWaters();
    };
    $('#overList').onchange = e => {
      setTimeout(() => sync3d(), 0);
      const k = e.target.value;
      overState[k] = e.target.checked;
      LS.set('over', overState);
      if (k === 'waters') (overState[k] ? OVER[k].add : OVER[k].rem)();
      else applyLayers();
    };
  }
  $('#btnLayers').onclick = () => {
    const o = $('#layers').classList.toggle('open');
    $('#btnLayers').setAttribute('aria-expanded', o);
  };
  map.on('click', () => $('#layers').classList.remove('open'));

  /* ------------------------------------------------------------------ 3d view */
  // the terrain view (view3d.js) and its engine load only when someone taps 3D, so the flat map stays light
  let v3 = null,
    v3load = null;
  const is3d = () => !!(v3 && v3.isOn()),
    sync3d = () => {
      if (is3d()) v3.refresh();
    };
  const addFile = (tag, at) =>
    new Promise((ok, no) => {
      const e = Object.assign(document.createElement(tag), at);
      e.onload = ok;
      e.onerror = () => {
        e.remove();
        no(Error('load'));
      };
      document.head.append(e);
    });
  const load3d = () =>
    v3load ||
    (v3load = Promise.all([
      window.maplibregl ? 0 : addFile('script', { src: 'lib/maplibre-gl.js' }),
      addFile('link', { rel: 'stylesheet', href: 'lib/maplibre-gl.css' }),
    ])
      .then(() => addFile('script', { src: 'view3d.js' }))
      .then(() => {
        v3 = window.kype3d({
          S,
          L,
          map,
          $,
          overState,
          layOn,
          openWater,
          foldList: () => foldList(),
          filtered,
          SMALL,
          layerPaa,
          layerRoads,
          layerTrails,
          trLines,
          trLook,
          openTrail,
          closeTrail: () => S.trail && closeTrail(true),
          pinCard,
          pinBtn,
          PINSVG,
          layerPins,
          SMA,
          base: () => baseKey,
        });
      })
      .catch(e => {
        v3load = null;
        throw e;
      }));
  async function set3d(want) {
    const b = $('#btn3d');
    if (want && !is3d()) {
      b.setAttribute('aria-busy', 'true');
      try {
        await load3d();
        const at = map.containerPointToLatLng(seenMid());
        if (innerWidth < 900) setPanel('min');
        await new Promise(r => setTimeout(r, 230));
        v3.open(at);
        map.removeLayer(BASES[baseKey].layer);
        if (!LS.get('seen3d')) {
          LS.set('seen3d', 1);
          toast(
            matchMedia('(pointer:coarse)').matches
              ? 'Slide two fingers up or down to tilt. Twist to turn.'
              : 'Hold the right mouse button and drag to tilt and turn.',
            6000,
          );
        }
      } catch (e) {
        console.warn(e);
        toast(
          v3
            ? "This phone or browser can't draw 3D maps."
            : "Couldn't load 3D. Check your signal and try again.",
          4000,
        );
      }
      b.removeAttribute('aria-busy');
    } else if (!want && is3d()) {
      v3.close();
      BASES[baseKey].layer.addTo(map);
    }
    const y = is3d();
    document.documentElement.classList.toggle('in3d', y);
    b.setAttribute('aria-pressed', y);
    b.textContent = y ? '2D' : '3D';
    b.setAttribute('aria-label', y ? 'Back to the flat map' : 'See this area in 3D');
  }
  if ($('#btn3d')) $('#btn3d').onclick = () => set3d(!is3d()); // a page saved before v60 has no 3D button
  if ($('#btnNorth')) $('#btnNorth').onclick = () => is3d() && v3.north();

  /* ------------------------------------------------------------------ data loading */
  // Step 1 at startup: load Cutbank's own data files.
  async function loadStatic() {
    const [
      waters,
      gauges,
      usgsSites,
      medians,
      hatches,
      reports,
      gold,
      lakes,
      seasonal,
      lakeRegs,
      lt,
      ginfo,
      fish,
      wxd,
      snow,
      stock,
      big,
    ] = await Promise.all(
      [
        'waters',
        'gauges',
        'usgs_sites',
        'medians',
        'hatches',
        'reports',
        'goldmedal',
        'lakes',
        'seasonal',
        'lakeregs',
        'laketactics',
        'gaugeinfo',
        'fish',
        'wx',
        'snow',
        'stocking',
        'big',
      ].map(n => fetchJSON(`data/${n}.json`, { timeout: 30000 }).catch(() => null)),
    );
    S.waters = waters || [];
    S.gauges = gauges || {};
    S.usgsSites = usgsSites || {};
    S.medians = medians || {};
    S.hatches = hatches;
    S.reports = reports || { items: {} };
    S.gold = gold || [];
    S.seasonal = seasonal || {};
    S.lakeRegs = lakeRegs || [];
    S.lt = lt;
    S.ginfo = ginfo || {};
    S.fish = fish;
    S.wxd = wxd;
    S.snow = snow;
    S.stock = stock;
    S.big = big;
    S.waters.forEach(w => {
      S.byId[w.id] = w;
      w.mid = w.geo[Math.floor(w.geo.length / 2)];
    });
    S.lakes = (lakes || []).map(prepLake);
    S.all = S.waters.concat(S.lakes);
  }
  // each other state's files load beside Colorado's and are merged into the same lists
  async function fetchSt(st) {
    const k = [
      'waters',
      'lakes',
      'gauges',
      'usgs_sites',
      'medians',
      'gaugeinfo',
      'seasonal',
      'fish',
      'rules',
    ];
    const v = await Promise.all(
      k.map(n => fetchJSON(`data/${st.toLowerCase()}/${n}.json`, { timeout: 40000 }).catch(() => null)),
    );
    return Object.fromEntries(k.map((n, i) => [n, v[i]]));
  }
  function mergeSt(st, d) {
    if (!d || !d.waters || S.fishBy[st]) return;
    Object.assign(S.gauges, d.gauges);
    Object.assign(S.usgsSites, d.usgs_sites);
    Object.assign(S.medians, d.medians);
    Object.assign(S.ginfo, d.gaugeinfo);
    Object.assign(S.seasonal, d.seasonal);
    S.fishBy[st] = d.fish || { sp: {}, w: {} };
    S.rulesBy[st] = d.rules;
    for (const w of d.waters) {
      w.state = st;
      S.byId[w.id] = w;
      w.mid = w.geo[Math.floor(w.geo.length / 2)];
      S.waters.push(w);
    }
    for (const l of d.lakes || []) {
      l.state = st;
      S.lakes.push(prepLake(l));
    }
    S.all = S.waters.concat(S.lakes);
  }
  function prepLake(l) {
    l.isLake = true;
    l.center = l.c;
    delete l.c;
    l.mid = l.center || l.ll;
    l.geo = l.poly && l.poly.length ? l.poly.flat() : [l.ll];
    l.river = [l.name];
    l.type = KIND[l.kind] || 'Lake';
    S.byId[l.id] = l;
    if (l.wc) S.lakeByWc[(isX(l) ? l.state : '') + l.wc] = l.id;
    return l;
  }
  const boxOf = a => {
    let s = 90,
      n = -90,
      w = 180,
      e = -180;
    const go = x => {
      if (typeof x[0] === 'number') {
        if (x[0] < s) s = x[0];
        if (x[0] > n) n = x[0];
        if (x[1] < w) w = x[1];
        if (x[1] > e) e = x[1];
      } else x.forEach(go);
    };
    go(a);
    return [s, w, n, e];
  };
  const viewBox = pad => {
    const b = map.getBounds().pad(pad);
    return [b.getSouth(), b.getWest(), b.getNorth(), b.getEast()];
  };
  const hits = (a, b) => a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1],
    holds = (a, b) => a[0] <= b[0] && a[1] <= b[1] && a[2] >= b[2] && a[3] >= b[3];
  const detail = () => {
    const z = map.getZoom();
    return z < 6 ? 6 : z < 8 ? 8 : z < 10 ? 10 : z < 12 ? 12 : 15;
  };
  const thinned = new WeakMap();
  function thin(pts, ring) {
    // same line with fewer points: anything smaller than about half a pixel is dropped
    if (pts.length < 5) return pts;
    const d = detail();
    let m = thinned.get(pts);
    if (!m) thinned.set(pts, (m = {}));
    if (m[d]) return m[d];
    const k = Math.cos((pts[0][0] * Math.PI) / 180),
      o = L.LineUtil.simplify(
        pts.map(p => {
          const q = L.point(p[1] * k, p[0]);
          q.p = p;
          return q;
        }),
        (0.55 * 360) / (256 * 2 ** d),
      ).map(q => q.p);
    return (m[d] = ring && o.length < 4 ? pts : o);
  }
  const SMALL = []; // every small lake, stream and dot, so the fish filter can hide the ones that don't match
  let smallBox = null; // the area whose small stuff is on the map right now
  const smallOn = o => !o.fish || !fishOn() || fishHit(o.fish());
  const showSmall = o => {
    const want = o.on && !!smallBox && hits(o.box, smallBox);
    if (want === o.in) return;
    o.in = want;
    if (!want) return void o.grp.removeLayer(o.l);
    o.grp.addLayer(o.l);
    if (o.line && map.hasLayer(o.l)) o.l.bringToBack();
  };
  const small = (grp, l, fish, pts, line) => {
    const o = { grp, l, fish, line, in: false, box: boxOf(pts) };
    o.on = smallOn(o);
    SMALL.push(o);
    showSmall(o);
  };
  function cullSmall() {
    if (map.getZoom() < 8 || (smallBox && holds(smallBox, viewBox(0)) && smallBox.z === map.getZoom()))
      return;
    smallBox = viewBox(0.5);
    smallBox.z = map.getZoom();
    SMALL.forEach(showSmall);
  }
  function filterSmall() {
    for (const o of SMALL) {
      o.on = smallOn(o);
      showSmall(o);
    }
  }
  const spotKind = s =>
    s.t === 'Stream or River' ? 'river' : s.k === 'alpine' || (!s.st && s.e >= 10300) ? 'alpine' : 'lake';
  const addSpot = (s, r, fill, pop) => {
    const l = L.circleMarker(s.ll, {
      radius: r,
      color: '#0f4c81',
      weight: 2,
      fillColor: fill,
      fillOpacity: 1,
      bubblingMouseEvents: false,
    }).bindPopup(() => pop(s));
    small(
      layerSpots,
      l,
      s.t === 'Access' ? null : () => smallFish(s.sp || [], s.st || 'CO', spotKind(s)),
      s.ll,
    );
  };
  let spotsCo = null;
  const spotsX = {},
    streamsP = {};
  function loadSpots() {
    return (
      spotsCo ||
      (spotsCo = fetchJSON('data/spots.json').then(
        a => {
          S.spots = (S.spots || []).concat(a);
          a.forEach(s => addSpot(s, 5, s.t === 'Water Body' ? '#a9d8f2' : '#fff', spotPopup));
        },
        () => {
          spotsCo = null;
        },
      ))
    );
  }
  function loadSpotsX(st) {
    return (
      spotsX[st] ||
      (spotsX[st] = fetchJSON(`data/${st.toLowerCase()}/spots.json`).then(
        a => {
          a.forEach(s => {
            s.st = st;
            s.w = s.w || s.n;
          });
          S.spots = (S.spots || []).concat(a);
          a.forEach(s => {
            if (s.t !== 'Access' && S.lakeByWc[st + s.wc]) return;
            addSpot(s, s.t === 'Access' ? 5 : 4.5, s.t === 'Access' ? '#fff' : '#a9d8f2', xSpotPopup);
          });
        },
        () => {
          spotsX[st] = null;
        },
      ))
    );
  }
  /* ---- every water: data/all/<lat>_<lng>.json, one file per square degree (built by _build/st/allwater.py)
   lake: [lat, lng, acres, name, ft, status, seen, hints, connected]; status 0 no record, 1 seen, 2 listed as unsuitable
   hint: [1 downstream | 0 upstream, water, species, miles, waterfall mapped, feet this lake sits above it]
   stream by GNIS id: [name, status (9 on record), species or seen, hint] */
  let restIx = null;
  const restP = {},
    restT = {};
  const restIndex = () =>
    restIx ||
    (restIx = fetchJSON('data/all/index.json').then(
      x => {
        x.has = new Set(x.tiles);
        S.rix = x;
        return x;
      },
      () => {
        restIx = null;
        return null;
      },
    ));
  const restTile = async k => {
    const ix = await restIndex();
    if (!ix || !ix.has.has(k)) return null;
    return (
      restP[k] ||
      (restP[k] = fetchJSON(`data/all/${k}.json`, { timeout: 40000 }).then(
        t => {
          restT[k] = t;
          return t;
        },
        () => {
          restP[k] = null;
          return null;
        },
      ))
    );
  };
  const grade = h => (h[5] == null || !h[3] ? null : h[5] / (h[3] * 5280));
  const canClimb = h => h[0] === 1 && !h[4] && grade(h) != null && grade(h) < 0.08;
  const maybeFish = hs => (hs || []).some(h => h[2].length && (h[0] === 0 || canClimb(h)));
  const RLOOK = {
    seen: { color: '#0f4c81', weight: 1.5, fillColor: '#a9d8f2', fillOpacity: 0.9 },
    maybe: { color: '#2b7bbb', weight: 2, fillColor: '#fff', fillOpacity: 0.95 },
    none: { color: '#7d8791', weight: 1.5, fillColor: '#fff', fillOpacity: 0.85 },
    no: { color: '#4b535c', weight: 1.5, fillColor: '#7d8791', fillOpacity: 0.95 },
  };
  const restKind = a => (a[5] === 1 ? 'seen' : a[5] === 2 ? 'no' : maybeFish(a[7]) ? 'maybe' : 'none');
  const spN = i => S.rix.sp[i];
  async function loadRest() {
    const b = map.getBounds();
    for (let i = Math.floor(b.getSouth()); i <= Math.floor(b.getNorth()); i++)
      for (let j = Math.floor(b.getWest()); j <= Math.floor(b.getEast()); j++) {
        const k = i + '_' + j;
        if (restT[k]) continue;
        const t = await restTile(k);
        if (!t || t.drawn) continue;
        t.drawn = 1;
        for (const a of t.l) {
          const l = L.circleMarker([a[0], a[1]], {
            radius: a[3] ? 4.5 : 3.5,
            bubblingMouseEvents: false,
            ...RLOOK[restKind(a)],
          }).bindPopup(() => restPopup(a), { maxWidth: 290, autoPanPaddingTopLeft: [10, 194] });
          small(
            ['none', 'no'].includes(restKind(a)) ? layerBare : layerRest,
            l,
            () =>
              a[5] === 1
                ? smallFish(
                    a[6][0].map(x => spN(x[0])),
                    stAt([a[0], a[1]]),
                    a[4] > 9000 ? 'alpine' : 'lake',
                  )
                : [],
            a,
          );
        }
      }
  }
  const agName = st => (st === 'CO' ? 'Colorado Parks and Wildlife' : SC[st].agl);
  const lcFish = n =>
    n.replace(/^(?!Arctic|Snake|Yellowstone|Colorado|Bear|Bonneville)./, c => c.toLowerCase());
  const spList = ix => {
    const a = ix.map(i => lcFish(spN(i)));
    return a.length > 4
      ? a.slice(0, 4).join(', ') + ' and more'
      : a.length > 1
        ? a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]
        : a[0] || '';
  };
  const miTxt = m => (m < 0.15 ? 'a few hundred feet' : m + ' mi');
  const seenHtml = x =>
    `<div style="margin-top:6px">${x[0].map(([i, y]) => `<b style="display:inline">${esc(spN(i))}</b> (${y})`).join(', ')}</div><small>Someone recorded ${x[0].length > 1 ? 'these' : 'it'} here in the year${x[0].length > 1 ? 's' : ''} shown${x[0].every(([, y]) => y < 2000) ? ". That's old, so they may be gone" : ''}. <a href="https://www.gbif.org/occurrence/${x[2]}" target="_blank" rel="noopener">See the record</a> (${esc(S.rix.src[x[1]])}, through GBIF)</small>`;
  function hintHtml(h, what) {
    const nm = h[1].startsWith('a ') ? h[1] : esc(h[1]),
      has = h[2].length ? `, which has ${esc(spList(h[2]))}` : ', which has fish on record';
    if (h[0] === 0)
      return `<li>Water flows in from <b style="display:inline">${nm}</b>${h[3] ? ` (${miTxt(h[3])} upstream)` : ''}${has}. Fish often wash down.</li>`;
    const g = grade(h),
      up = h[5] > 0 ? `The stream climbs ${h[5].toLocaleString()} ft to get here, ` : '';
    return `<li>${what === 'stream' ? 'It runs into' : 'Its outlet reaches'} <b style="display:inline">${nm}</b>${h[3] ? ` (${miTxt(h[3])} away)` : ''}${has}. ${h[4] ? "A waterfall is mapped between them, so fish probably can't swim up." : what === 'stream' ? 'Fish may move up from there unless something blocks them.' : g == null ? "We can't tell if fish can swim up." : g < 0.08 ? 'The climb is gentle enough that fish may swim up.' : up + 'which is probably too steep for fish.'}</li>`;
  }
  function nearestFish(p, max = 8) {
    let b = null,
      bd = max;
    const L1 = 0.09;
    for (const s of S.spots || [])
      if (s.t !== 'Access' && s.sp && s.sp.length && Math.abs(s.ll[0] - p[0]) < L1) {
        const d = km(p, s.ll);
        if (d < bd) {
          bd = d;
          b = [s.n || s.w, s.sp];
        }
      }
    for (const w of S.lakes) {
      const d = km(p, w.mid);
      if (d < bd) {
        bd = d;
        b = [w.name, w.sp || []];
      }
    }
    return b && [b[0], b[1].slice(0, 4).map(n => n.replace(/ \((rare|release)\)/g, '')), bd * 0.6214];
  }
  const nearLine = p => {
    const n = nearestFish(p);
    return n
      ? `<li>Closest fish on record: <b style="display:inline">${esc(n[0])}</b>, ${n[2] < 0.1 ? 'right next to it' : n[2].toFixed(1) + ' mi away'} (${esc(n[1].map(lcFish).join(', '))}).</li>`
      : '';
  };
  const poss = n => n + (n.endsWith('s') ? "'" : "'s");
  const noRec = st =>
    st === 'CO'
      ? "Colorado Parks and Wildlife's Fishing Atlas doesn't list it. That doesn't prove it's empty."
      : `${poss(agName(st))} public fish lists don't include it. That doesn't prove it's empty.`;
  function restHead(k, st) {
    return {
      seen: 'Fish have been seen here',
      maybe: 'No fish record, but there may be some',
      none: 'No fish records',
      no: `${st === 'WY' ? 'Wyoming Game and Fish' : agName(st)} lists this as unsuitable for fish`,
    }[k];
  }
  function restPopup(a) {
    const p = [a[0], a[1]],
      st = stAt(p),
      k = restKind(a),
      lis =
        (a[5] === 0
          ? (a[7] || []).map(h => hintHtml(h)).join('') +
            (a[8] ? '' : '<li>USGS maps no stream in or out, so any fish would have been stocked.</li>')
          : '') + (k === 'seen' || k === 'no' ? '' : nearLine(p));
    return `<div class="lp"><b>${esc(a[3] || 'Unnamed lake')}</b><small>${[a[4] ? a[4].toLocaleString() + ' ft' : '', (a[2] >= 10 ? Math.round(a[2]).toLocaleString() : a[2]) + ' acres'].filter(Boolean).join(' · ')}</small>
  <div class="rhead" style="margin-top:6px"><i style="background:${k === 'seen' ? '#5fb0e0' : k === 'maybe' ? '#2b7bbb' : '#7d8791'}"></i>${restHead(k, st)}</div>
  ${k === 'seen' ? seenHtml(a[6]) : k === 'no' ? "<small>That usually means it's too shallow or freezes out in winter.</small>" : `<small>${noRec(st)}</small>`}
  ${lis ? `<ul class="tight" style="margin:6px 0">${lis}</ul>` : ''}${k !== 'seen' && k !== 'no' && a[2] < 4 && a[4] > 9000 ? '<small>Small, high lakes can freeze out in winter.</small>' : ''}
  ${trailSlot(p)}<div class="links">${navLinks(p)}</div>${pinBtn(p)} ${offBtn('p', p + ',' + (a[3] || 'My trip'), 'lnk')}<small>Lakes and stream connections: USGS.</small></div>`;
  }
  // what water is under a tap: the nearest mapped stream or small lake
  const NHDQ = 'https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/';
  async function waterAt(ll) {
    const c = map.latLngToContainerPoint(ll),
      a = map.containerPointToLatLng(c.add([-14, 14])),
      b = map.containerPointToLatLng(c.add([14, -14]));
    const q = (l, f, w) =>
      fetchJSON(
        `${NHDQ}${l}/query?geometry=${a.lng},${a.lat},${b.lng},${b.lat}&geometryType=esriGeometryEnvelope&inSR=4326&outSR=4326&spatialRel=esriSpatialRelIntersects&outFields=${f}&where=${encodeURIComponent(w)}&returnGeometry=true&geometryPrecision=5&f=json`,
        { timeout: 9000 },
      ).then(d => d.features || []);
    const [ls, ws] = await Promise.all([
      q(6, 'gnis_id,gnis_name,ftype', 'ftype IN (460,558)').catch(() => null),
      q(12, 'gnis_name,areasqkm,ftype', 'ftype IN (390,436)').catch(() => []),
    ]);
    const p = [ll.lat, ll.lng],
      lk = ws.find(
        f =>
          f.geometry &&
          inPoly(
            p,
            f.geometry.rings.map(r => r.map(x => [x[1], x[0]])),
          ),
      );
    if (lk) return { lake: lk.attributes, d: 0, p };
    if (!ls) return { fail: 1, p };
    let best = null;
    for (const f of ls)
      for (const l of (f.geometry || {}).paths || []) {
        const d = lineDist(
          p,
          l.map(x => [x[1], x[0]]),
        );
        const dd = typeof d === 'number' ? d : d && d.d;
        if (dd != null && (!best || dd < best.d)) best = { s: f.attributes, d: dd, p };
      }
    return best;
  }
  async function waterHtml(w) {
    if (!w) return '';
    const p = w.p,
      st = stAt(p),
      k = Math.floor(p[0]) + '_' + Math.floor(p[1]),
      t = await restTile(k);
    if (!S.rix) return '';
    if (w.fail)
      return '<small>The stream map didn\'t answer, so tap again to check for fish here.</small><div class="rsep"></div>';
    loadSpots();
    const box = (c, h, x) =>
      `<div class="rhead"><i style="background:${c}"></i>${h}</div>${x}<div class="rsep"></div>`;
    if (w.lake) {
      let a = null,
        bd = 0.4;
      for (const x of t ? t.l : [])
        if (Math.abs(x[0] - p[0]) < 0.02) {
          const d = km(p, x),
            ac = w.lake.areasqkm * 247.1;
          if (
            d < Math.max(bd, Math.sqrt(w.lake.areasqkm) * 1.5) &&
            Math.abs(x[2] - ac) < Math.max(0.3, ac * 0.05)
          ) {
            bd = d;
            a = x;
          }
        }
      if (a)
        return restPopup(a).replace(/<div class="links">[\s\S]*$/, '') + '</div><div class="rsep"></div>';
      const s = (S.spots || []).find(
        x =>
          x.t !== 'Access' && km(p, x.ll) < Math.max(0.15, Math.sqrt(w.lake.areasqkm)) && x.sp && x.sp.length,
      );
      if (s)
        return box('#5fb0e0', 'Fish on record: ' + esc(s.n || s.w), `<small>${esc(s.sp.join(', '))}</small>`);
      return box(
        '#7d8791',
        `${esc(w.lake.gnis_name || 'Small unnamed pond')}: no fish records`,
        `<small>${noRec(st)}</small><ul class="tight">${nearLine(p)}</ul>`,
      );
    }
    const g = w.s.gnis_id,
      r = g && t && t.s[g],
      nm = w.s.gnis_name;
    if (!nm)
      return box(
        '#7d8791',
        'Unnamed stream: no fish records',
        `<small>Nobody publishes fish lists for unnamed streams. If it runs all year and connects to a stream with fish, small trout may use it.</small><ul class="tight">${nearLine(p)}</ul>`,
      );
    if (r && r[1] === 9)
      return box(
        '#5fb0e0',
        esc(nm) + ': fish on record',
        `<small>${r[2].length ? esc(r[2].map(spN).join(', ')) : "The state classes it as cold water that can hold trout, but doesn't list which kinds."}</small>`,
      );
    if (r && r[1] === 1) return box('#5fb0e0', esc(nm) + ': fish have been seen here', seenHtml(r[2]));
    return box(
      r && r[3] ? '#2b7bbb' : '#7d8791',
      `${esc(nm)}: ${r && r[3] && r[3][2].length && !r[3][4] ? 'no fish record, but there may be some' : 'no fish records'}`,
      `<small>${st === 'CO' ? "Colorado doesn't publish a fish list for every stream, so a blank here says very little." : noRec(st)}</small><ul class="tight">${r && r[3] ? hintHtml(r[3], 'stream') : ''}${nearLine(p)}</ul>`,
    );
  }
  const RIBW = {
    blue: ['#16407a', 4],
    red: ['#1f5f9e', 3.2],
    yellow: ['#3b82b8', 2.6],
    green: ['#6fa9d2', 1.9],
    orange: ['#7a8f4a', 2.2],
  };
  const streamLook = c => {
    const [k, w] = RIBW[c] || ['#8aa4b8', 1.6];
    return isSat() ? { color: '#bfe3ff', weight: 0.8, opacity: 0.45 } : { color: k, weight: w, opacity: 0.8 };
  };
  function loadStreams(st) {
    return (
      streamsP[st] ||
      (streamsP[st] = fetchJSON(`data/${st.toLowerCase()}/streams.json`).then(
        a => {
          for (const x of a) {
            const ls = x.g.map(f => {
              let y = f[0],
                z = f[1];
              const o = [[y / 1e4, z / 1e4]];
              for (let i = 2; i < f.length; i += 2) {
                y += f[i];
                z += f[i + 1];
                o.push([y / 1e4, z / 1e4]);
              }
              return o;
            });
            x.st = st;
            const l = L.polyline(ls, {
              ...streamLook(x.c),
              smoothFactor: 1.5,
              bubblingMouseEvents: false,
            }).on('click', e => {
              L.DomEvent.stopPropagation(e);
              streamPopup(x, e.latlng);
            });
            l.kc = x.c;
            small(layerStreams, l, () => smallFish(x.s, st, x.c === 'orange' ? 'warm' : 'small'), ls, 1);
          }
        },
        () => {
          streamsP[st] = null;
        },
      ))
    );
  }
  const areaRules = (a, st) => {
    const r = S.rulesBy[st];
    return (r && r.areas[a]) || null;
  };
  const tribeNote = (st, r) =>
    `<small class="rnote"><b style="display:inline">Reservation water:</b> ${esc(r === 1 || r === true ? 'tribal permit required.' : r)}</small>`;
  function streamPopup(x, ll) {
    const r = RIBBON[x.c],
      a = areaRules(x.a, x.st),
      C = SC[x.st];
    L.popup({ maxWidth: 290, autoPanPaddingTopLeft: [10, 194] })
      .setLatLng(ll)
      .setContent(
        `<div class="lp"><b>${esc(x.n)}</b>${r ? `<small>${esc(r[0])}: ${esc(r[1])}</small>` : ''}
    <div style="margin-top:6px"><small>${esc(C.fishLabel)}: ${esc(x.s.join(', '))}</small></div>${bigSlot(x.st, x.n, ll)}
    ${x.r ? tribeNote(x.st, x.r) : x.p ? '<small class="rnote"><b style="display:inline">Part of this stream crosses private land.</b> Check the land before you fish.</small>' : ''}
    <p class="advice">${esc(C.shortAccess)}</p>
    ${a ? `<div class="links"><a href="${esc(a.src)}" target="_blank" rel="noopener">${esc(C.areaLink(x.a, a))}</a></div>` : ''}<div class="links">${navLinks([+ll.lat.toFixed(5), +ll.lng.toFixed(5)])}</div><small>Source: ${esc(C.streamSrc)}</small></div>`,
      )
      .openOn(map);
  }
  function xSpotPopup(s) {
    const C = SC[s.st];
    if (s.t === 'Access')
      return `<div class="lp"><b>${esc(s.n)}</b><small>${esc(s.w && s.w !== s.n ? s.w : '')}${s.o ? ' · ' + esc(s.o) : ''}</small><div style="margin-top:6px">${esc(s.f.map((x, i) => (i ? x : x[0].toUpperCase() + x.slice(1))).join(', '))}</div>${s.nt ? `<small class="rnote">${esc(s.nt)}</small>` : ''}<div class="links">${navLinks(s.ll)}${s.u && /^https?:/.test(s.u) ? `<a href="${esc(s.u)}" target="_blank" rel="noopener">Site info</a>` : ''}</div><small>Source: ${esc(C.spotSrc)}</small></div>`;
    const a = areaRules(s.ar, s.st);
    return `<div class="lp"><b>${esc(s.n)}</b><small>${[s.e ? s.e.toLocaleString() + ' ft' : '', s.ac ? (s.ac >= 10 ? Math.round(s.ac).toLocaleString() : s.ac) + ' acres' : '', s.d ? 'up to ' + s.d + ' ft deep' : ''].filter(Boolean).join(' · ')}</small>
  <div style="margin-top:6px"><small>${esc(C.fishLabel)}: ${esc(s.sp.join(', '))}</small></div>${bigSlot(s.st, s.n, s.ll, 1)}
  ${s.sy ? `<small>Last stocked: ${esc(s.sy)}</small>` : ''}${s.r ? tribeNote(s.st, s.r) : ''}
  ${s.e ? `<small>Typical ice: ${esc(ICEWIN[band(s.e + iceUp(C, s.ll))])}</small>` : ''}${s.pv ? '<small class="rnote"><b style="display:inline">Bordered by some private land.</b> Check access first.</small>' : ''}
  <div class="links">${a ? `<a href="${esc(a.src)}" target="_blank" rel="noopener">${esc(C.areaLink(s.ar, a))}</a>` : ''}${navLinks(s.ll)}</div>${trailSlot(s.ll)}${pinBtn(s.ll)} ${offBtn('p', s.ll + ',' + (s.n || 'My trip'), 'lnk')}<small>Source: ${esc(C.lakeSrc)}</small></div>`;
  }
  async function loadRamps() {
    if (S.ramps) return;
    S.ramps = (
      await Promise.all(
        ['data/ramps.json', ...LIVE_ST.map(k => `data/${k.toLowerCase()}/ramps.json`)].map(u =>
          fetchJSON(u).catch(() => []),
        ),
      )
    ).flat();
    for (const r of S.ramps)
      layerRamps.addLayer(
        L.circleMarker(r.ll, {
          radius: 6,
          color: '#5b3a8c',
          weight: 2,
          fillColor: '#d9c8f0',
          fillOpacity: 1,
          bubblingMouseEvents: false,
        }).bindPopup(
          `<div class="lp"><b>Boat ramp: ${esc(r.n || r.p)}</b><small>${esc([r.p, r.m, r.w].filter(Boolean).join(' · '))}</small><div class="links">${navLinks(r.ll)}</div></div>`,
        ),
      );
  }
  function spotPopup(s) {
    return `<div class="lp"><b>${esc(s.p || s.n)}</b><small>${esc(s.w || '')} · ${esc(s.co || '')} County · ${s.e ? s.e.toLocaleString() + ' ft' : ''}</small>
  <div style="margin-top:6px">Access: <b style="display:inline">${esc(s.a || '—')}</b> · Pressure: <b style="display:inline">${esc(s.pr || '—')}</b></div>
  ${s.s && s.s !== 'No' ? `<div>Stocked: ${esc(s.s)}</div>` : ''}${s.gm === 'Yes' ? '<div><span class="gm">GOLD MEDAL</span></div>' : ''}
  ${s.sp && s.sp.length ? `<div><small>Fish (CPW): ${esc(s.sp.join(', '))}</small></div>` : ''}${s.fx ? `<div><small>${esc(s.fx)}</small></div>` : ''}${bigSlot('CO', s.n, s.ll, 1)}
  ${s.t === 'Water Body' ? `<div><small>Ice fishing (CPW): ${esc(s.ice || 'not listed')}${s.e ? ' · typical ice ' + esc(ICEWIN[band(s.e)]) : ''}</small></div>` : ''}
  ${
    s.rg && s.rg.length
      ? `<details><summary>Special regulations (CPW)</summary><ul class="tight">${s.rg
          .flatMap(i => (S.lakeRegs[i] || {}).regs || [])
          .map(x => `<li>${esc(x)}</li>`)
          .join('')}</ul></details>`
      : ''
  }
  ${S.lakeByWc[s.wc] ? `<div class="links"><a href="#w=${S.lakeByWc[s.wc]}">Open lake guide</a></div>` : ''}
  <div class="links">${navLinks(s.ll)}${s.u && /^https:/.test(s.u) ? `<a href="${esc(s.u)}" target="_blank" rel="noopener">Property info</a>` : ''}${s.sv && /^https?:/.test(s.sv) ? `<a href="${esc(s.sv)}" target="_blank" rel="noopener">CPW survey</a>` : ''}</div>
  ${s.t === 'Water Body' ? trailSlot(s.ll) : ''}${pinBtn(s.ll)} ${offBtn('p', s.ll + ',' + (s.n || 'My trip'), 'lnk')}<small>Source: CPW Colorado Fishing Atlas</small></div>`;
  }
  const navLinks = (ll, z = 15) =>
    `<a href="https://www.google.com/maps/dir/?api=1&destination=${ll[0]},${ll[1]}" target="_blank" rel="noopener">Directions</a>` +
    `<a href="https://earth.google.com/web/@${ll[0]},${ll[1]},2200a,2500d,35y,0h,45t,0r" target="_blank" rel="noopener">Google Earth</a>` +
    `<a href="https://caltopo.com/map.html#ll=${ll[0]},${ll[1]}&z=${z}&b=mbt" target="_blank" rel="noopener">CalTopo</a>`;

  /* ------------------------------------------------------------------ live flows */
  // Step 2: get live flows from USGS and Colorado DWR. Runs again every 15 minutes.
  async function loadLive() {
    const st = $('#status');
    st.textContent = 'Updating flows…';
    const bb = LIVE_BBOX.join(',');
    const usgs = fetchJSON(
      usgsUrl(
        `https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/items?f=json&bbox=${bb}&parameter_code=00060,00010&limit=10000&skipGeometry=true&properties=monitoring_location_id,parameter_code,value,time,qualifier`,
      ),
      { timeout: 25000 },
    );
    const dwr = fetchJSON(
      'https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrystation/?format=json&parameter=DISCHRG&pageSize=50000&fields=abbrev,stationName,latitude,longitude,measValue,measDateTime,stationType,usgsStationId,parameter',
      { timeout: 25000 },
    );
    const [u, d] = await Promise.allSettled([usgs, dwr]);
    let ok = 0;
    const live = {},
      temps = {},
      dwrMeta = {};
    if (u.status === 'fulfilled') {
      ok++;
      for (const f of u.value.features || []) {
        // a site can carry several time series (old discontinued ones too): keep only the newest reading
        const p = f.properties,
          id = p.monitoring_location_id;
        const t = Date.parse(p.time),
          v = p.value == null ? null : parseFloat(p.value);
        if (p.parameter_code === '00060') {
          if (live[id] && live[id].t >= t) continue;
          live[id] = { q: v, t, qual: (p.qualifier || []).join(', '), src: 'USGS' };
        } else if (p.parameter_code === '00010') {
          if (temps[id] && temps[id].t >= t) continue;
          temps[id] = v == null ? { c: null, t } : { c: v, f: (v * 9) / 5 + 32, t };
        }
      }
    }
    if (d.status === 'fulfilled') {
      ok++;
      for (const s of d.value.ResultList || []) {
        // the API also returns reservoir STORAGE (acre-feet) and secondary sensors: keep primary discharge at stream gages only
        if (s.stationType !== 'Stream Gage' || s.parameter !== 'DISCHRG') continue;
        const id = 'DWR:' + s.abbrev;
        dwrMeta[id] = s;
        if (s.measValue == null) continue;
        // DWR times are local (Mountain) with offset
        live[id] = { q: s.measValue, t: Date.parse(s.measDateTime), qual: '', src: 'DWR' };
      }
    }
    if (ok) {
      S.live = live;
      S.temps = temps;
      S.dwrMeta = dwrMeta;
      S.liveAt = Date.now();
      S.offline = false;
      LS.set('live', { at: S.liveAt, live, temps, dwrMeta });
      st.classList.remove('off');
      st.textContent = `Live flows · ${ago(S.liveAt)}`;
    } else {
      const c = LS.get('live', null);
      if (c) {
        S.live = c.live;
        S.temps = c.temps;
        S.dwrMeta = c.dwrMeta || {};
        S.liveAt = c.at;
      }
      S.offline = true;
      st.classList.add('off');
      st.textContent = c ? `Offline · flows from ${ago(c.at)}` : 'Offline · no flow data yet';
    }
    computeAll();
    drawWaters();
    if (overState.gauges) drawGauges();
    renderPanel(true);
  }
  const fresh = g => !!g && g.q != null && g.q >= 0 && Date.now() - g.t < 36 * 3600e3;
  const medianFor = (gid, d = doy()) => {
    if (!gid) return null;
    const meta = S.gauges[gid];
    const u = (meta && meta.usgs) || (gid.startsWith('USGS-') ? gid : null);
    const arr = (u && S.medians[u]) || S.medians[gid];
    return arr ? arr[d] : null;
  };
  const MON3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const fmtDate = t => {
    const d = new Date(t);
    return `${MON3[d.getMonth()]} ${d.getDate()}${d.getFullYear() !== now().getFullYear() ? ', ' + d.getFullYear() : ''}`;
  };
  // why a gauge has no usable live number right now: {kind, short, long}
  function gaugeWhy(gid) {
    if (!gid) return null;
    const g = S.live[gid],
      qual = (g && g.qual) || '',
      m = now().getMonth() + 1,
      info = S.ginfo[gid] || {},
      dm = S.dwrMeta && S.dwrMeta[gid];
    const name = gName(gid);
    if (
      g &&
      !/ICE|SEASONAL|BACKWATER|DISCONTINUED/i.test(qual) &&
      Date.now() - g.t < 36 * 3600e3 &&
      g.q != null &&
      g.q >= 0
    )
      return null;
    const lastT =
      g && g.t
        ? g.t
        : info.last
          ? Date.parse(info.last[0] + 'T12:00:00-07:00')
          : dm && dm.measDateTime
            ? Date.parse(dm.measDateTime)
            : null;
    const lastQ = g && g.q != null && g.q >= 0 ? g.q : info.last ? info.last[1] : null;
    const lastTxt = lastT && lastQ != null ? ` Last reading: ${fmtQ(lastQ)} cfs on ${fmtDate(lastT)}.` : '';
    const season = info.season && info.season.length && info.season.length < 12 ? info.season : null;
    const back = season ? MON3[season[0] - 1] : 'spring';
    if (lastT && Date.now() - lastT > 400 * 864e5)
      return {
        kind: 'retired',
        short: 'Gauge retired',
        long: `${name} stopped reporting in ${new Date(lastT).getFullYear()}, so this water is always estimated from nearby gauges.`,
      };
    if (/SEASONAL/i.test(qual) || (season && !season.includes(m)))
      return {
        kind: 'seasonal',
        short: 'Gauge off for winter',
        long: `${name} only runs part of the year${season ? ` (about ${MON3[season[0] - 1]}–${MON3[season[season.length - 1] - 1]})` : ''} and is off now; it should be back around ${back}.${lastTxt}`,
      };
    if (/ICE|BACKWATER/i.test(qual))
      return {
        kind: 'ice',
        short: 'Gauge iced',
        long: `${name} is flagged ice-affected by USGS, so it isn't reporting a number. That means ice at the gauge, and usually shelf ice along the river too.`,
      };
    if (dm && dm.measValue == null && dm.measDateTime && Date.now() - Date.parse(dm.measDateTime) < 3 * 864e5)
      return {
        kind: 'ice',
        short: [11, 12, 1, 2, 3].includes(m) ? 'Gauge iced' : 'Gauge not reporting',
        long: `${name} is online but not reporting flow${[11, 12, 1, 2, 3].includes(m) ? ', which in winter almost always means ice at the gauge' : ''}.${lastTxt}`,
      };
    return { kind: 'offline', short: 'Gauge offline', long: `${name} hasn't reported recently.${lastTxt}` };
  }

  // waters with no gauge of their own: how the closest comparable gauge is running (never shown as this water's flow)
  function nearInfo(w) {
    if (!w.near) return null;
    const g = S.live[w.near],
      m = medianFor(w.near);
    if (!fresh(g) || /ICE|SEASONAL|DISCONTINUED/i.test(g.qual || '')) return { id: w.near };
    return { id: w.near, q: g.q, p: m ? g.q / m : null };
  }
  function noGaugeCondition(w) {
    const mo = now().getMonth(),
      n = nearInfo(w),
      p = n && n.p,
      C = (code, label) => ({ code, label, color: COLORS[code] });
    if (w.spring) return C('open', 'Spring-fed: steady flow');
    if (/tailwater/i.test(w.type)) return C('unk', 'No live gauge');
    if ([11, 0, 1].includes(mo))
      return Object.assign(
        C(
          'cold',
          /^(warm_river|plains_river)$/.test(w.profile) ? 'Cold water: slow bite' : 'Cold: check for ice',
        ),
        { warm: /^(warm_river|plains_river)$/.test(w.profile) },
      );
    if (p == null) return C('unk', 'No gauge here');
    if ([4, 5].includes(mo) && p >= 0.7) return C('high', 'Runoff likely');
    return p >= 1.8
      ? C('high', 'Nearby rivers high')
      : p < 0.55
        ? C('lowok', 'Nearby rivers low')
        : C('open', 'Nearby flows normal');
  }
  function flowFor(w) {
    if (!w.gauge) return null;
    const g = S.live[w.gauge];
    const qual = (g && g.qual) || '';
    if (fresh(g) && !/ICE|SEASONAL|DISCONTINUED/i.test(qual))
      return { q: g.q, t: g.t, est: false, gauge: w.gauge, qual };
    const e = w.est;
    const base = { est: true, gauge: w.gauge, qual };
    if (e) {
      // a reading older than 36 h (up to 7 days) still beats no estimate; it is flagged in the text
      const ok = g2 => g2 && g2.q != null && g2.q >= 0 && !/ICE|SEASONAL|BACKWATER/i.test(g2.qual || '');
      const L1 = id => {
        const r = S.live[id];
        return ok(r) && (fresh(r) || Date.now() - r.t < 7 * 864e5) ? r : null;
      };
      const old = rs => {
        const t = Math.min(...rs.filter(Boolean).map(r => r.t));
        return Date.now() - t > 36 * 3600e3
          ? ` (uses a reading from ${Math.round((Date.now() - t) / 864e5)} days ago)`
          : '';
      };
      if (e.m === 'index') {
        const r = L1(e.ref),
          mP = medianFor(w.gauge),
          mR = medianFor(e.ref);
        if (r && mP && mR)
          return {
            ...base,
            q: (r.q * mP) / mR,
            t: r.t,
            how: `Estimated from ${gName(e.ref)} (${fmtQ(r.q)} cfs) using the two gauges' long-term medians for today${old([r])}.`,
            ref: e.ref,
          };
      } else if (e.m === 'sum') {
        const rs = e.refs.map(L1);
        if (rs.every(Boolean))
          return {
            ...base,
            q: rs.reduce((a, r) => a + r.q, 0),
            t: Math.min(...rs.map(r => r.t)),
            how: 'Estimated by adding gauges: ' + e.refs.map(gName).join(' + ') + old(rs) + '.',
            ref: e.refs[0],
          };
        // some gauges iced or off: use their typical flow for today in place of the missing reading
        const meds = e.refs.map((id, i) => (rs[i] ? null : medianFor(id)));
        if (rs.some(Boolean) && rs.every((r, i) => r || meds[i] != null))
          return {
            ...base,
            q: rs.reduce((a, r, i) => a + (r ? r.q : meds[i]), 0),
            t: Math.min(...rs.filter(Boolean).map(r => r.t)),
            partial: true,
            ref: e.refs.find((id, i) => rs[i]),
            how:
              'Estimated by adding ' +
              e.refs
                .map((id, i) =>
                  rs[i]
                    ? `${gName(id)} (live ${fmtQ(rs[i].q)} cfs)`
                    : `${gName(id)} (typical ${fmtQ(meds[i])} cfs for today; gauge not reporting)`,
                )
                .join(' + ') +
              old(rs) +
              '.',
          };
      } else if (e.m === 'diff') {
        const a = L1(e.a),
          b = L1(e.b);
        if (a && b)
          return {
            ...base,
            q: Math.max(0, a.q - b.q),
            t: Math.min(a.t, b.t),
            how: `Estimated as ${gName(e.a)} minus ${gName(e.b)}${old([a, b])}.`,
            ref: e.a,
          };
      } else if (e.m === 'scale') {
        const r = L1(e.ref);
        if (r)
          return {
            ...base,
            q: r.q * e.k,
            t: r.t,
            how: `Estimated as ${Math.round(e.k * 100)}% of ${gName(e.ref)} (${fmtQ(r.q)} cfs)${old([r])}.`,
            ref: e.ref,
          };
      }
    }
    if (
      g &&
      g.q != null &&
      g.q >= 0 &&
      !/ICE|SEASONAL|DISCONTINUED/i.test(qual) &&
      Date.now() - g.t < 30 * 864e5
    )
      return { q: g.q, t: g.t, est: false, stale: !fresh(g), gauge: w.gauge, qual };
    // last resort: seasonal median at the primary gauge
    const info = S.ginfo[w.gauge];
    // a real reading from the last three weeks beats a long-term typical value
    if (info && info.last) {
      const lt = Date.parse(info.last[0] + 'T12:00:00-07:00');
      if (Date.now() - lt < 21 * 864e5 && Date.now() - lt > 36 * 3600e3)
        return {
          ...base,
          q: info.last[1],
          t: null,
          typical: true,
          winterEst: true,
          how: `Rough estimate: the gauge's last reading (${fmtQ(info.last[1])} cfs on ${fmtDate(lt)}) before it stopped reporting.`,
        };
    }
    const m = medianFor(w.gauge);
    if (m != null)
      return {
        ...base,
        q: m,
        t: null,
        how: `Showing the long-term median for today's date: typical, not current.`,
        typical: true,
      };
    // gauge off for the season with no winter record: the last reading before it shut off is the best guide to baseflow
    if (info && info.last) {
      const lt = Date.parse(info.last[0] + 'T12:00:00-07:00');
      if (Date.now() - lt < 200 * 864e5)
        return {
          ...base,
          q: info.last[1],
          t: null,
          typical: true,
          winterEst: true,
          how: `Rough estimate: the last reading before the gauge shut off (${fmtQ(info.last[1])} cfs on ${fmtDate(lt)}). Winter baseflow is usually at or a little below late-fall flow, and ice can hold some water back.`,
        };
      if (info.fall != null)
        return {
          ...base,
          q: info.fall,
          t: null,
          typical: true,
          winterEst: true,
          how: `Rough estimate from this gauge's typical late-season flow (${fmtQ(info.fall)} cfs).`,
        };
    }
    return null;
  }
  const gName = id =>
    (S.gauges[id] && S.gauges[id].name) ||
    (S.usgsSites[id] && S.usgsSites[id][0]) ||
    (S.dwrMeta && S.dwrMeta[id] && S.dwrMeta[id].stationName) ||
    id;
  const tempFor = w => {
    const ids = [w.gauge, S.gauges[w.gauge] && S.gauges[w.gauge].usgs].filter(Boolean);
    for (const id of ids) {
      const t = S.temps[id];
      if (t && t.c != null && Date.now() - t.t < 36 * 3600e3) return t;
    }
    return tempEst(w);
  };

  function flowCondition(w, f, temp) {
    if (closureFor(w)) return { code: 'closed', label: 'Closure / advisory', color: COLORS.closed };
    if (!w.gauge) return noGaugeCondition(w);
    if (!f || f.typical) {
      const why = gaugeWhy(w.gauge);
      return {
        code: 'unk',
        label: why ? why.short : f ? 'Typical (no live data)' : 'No flow data',
        color: COLORS.unk,
      };
    }
    if (/ICE/i.test(f.qual || '') && !f.est)
      return { code: 'ice', label: 'Ice-affected gauge', color: COLORS.ice };
    const [lo, ilo, ihi, hi] = w.flow,
      q = f.q;
    let c;
    const med = medianFor(w.gauge);
    if (q < ilo) {
      // seasonal context: winter base flows are naturally below summer "ideal" ranges
      // no typical value for winter (seasonal gauge): don't call normal winter baseflow "very low"
      if (
        q < lo &&
        !(med && q >= 0.4 * med) &&
        !(med == null && [10, 11, 0, 1, 2].includes(now().getMonth()))
      )
        c = { code: 'low', label: 'Very low' };
      else {
        const mon = MONTHS[now().getMonth()],
          r = med ? q / med : 0;
        c = {
          code: 'lowok',
          label: r >= 1.25 ? `Above normal for ${mon}` : r >= 0.85 ? `Typical ${mon} flow` : 'Low & clear',
        };
      }
    } else if (q <= ihi) c = { code: 'prime', label: 'Prime flows' };
    else if (q < hi) c = { code: 'high', label: 'High: fish edges' };
    else c = { code: 'blown', label: 'Blown out / unsafe' };
    const mo = now().getMonth(),
      tail = /tailwater/i.test(w.type);
    if (!tail && [3, 4, 5, 6].includes(mo) && (c.code === 'high' || c.code === 'blown'))
      c.label = c.code === 'high' ? 'Runoff: high, fish edges' : 'Runoff: blown out';
    // Dec-Feb: freestones run cold with shelf ice; fishable on warm afternoons but not "fishing well"
    const warmR = /^(warm_river|plains_river)$/.test(w.profile);
    if (['prime', 'lowok'].includes(c.code) && [11, 0, 1].includes(mo) && !tail)
      c = {
        code: 'cold',
        label: warmR
          ? 'Cold water: slow bite'
          : c.code === 'prime'
            ? 'Fishable (cold, check ice)'
            : 'Low & cold (check ice)',
        warm: warmR,
      };
    if (temp && !temp.est && temp.f >= 70 && !/^(warm_river|plains_river)$/.test(w.profile))
      c = { code: 'hot', label: 'Too warm for trout' };
    c.color = COLORS[c.code];
    return c;
  }
  // Turns a river's flow, water temperature and shop reports into one word: prime, good, low, blown...
  // That word (w.c.code) picks the color on the map.
  function condition(w, f, temp) {
    const c = flowCondition(w, f, temp);
    if (c.code === 'closed') {
      w.alerts = seasonalFor(w);
      w.rv = repVerdict(w.id);
      return c;
    }
    return applyOverrides(w, c);
  }
  // Starting points for each condition. These are judgment calls, so change them if you disagree.
  const BASESCORE = {
    good: 86,
    poor: 25,
    avoid: 5,
    prime: 80,
    cold: 48,
    lowok: 62,
    high: 52,
    low: 30,
    blown: 8,
    hot: 5,
    ice: 35,
    unk: 40,
    open: 58,
    closed: 0,
  };
  // A river's score, 0 to 100: condition + hatches + quality, then adjusted for heat, season and data quality.
  // Months start at 0 here, so 11, 0, 1 means December, January, February.
  function score(w) {
    const m = now().getMonth();
    const bugs = hatchList(w)
      .map(b => b.m[m])
      .sort((a, b) => b - a)
      .slice(0, 3);
    let s = BASESCORE[w.c.code] + bugs.reduce((a, b) => a + b, 0) * 1.5 + w.rating * 2;
    if (w.temp && w.temp.f >= 66) s -= 10;
    // season: tailwaters carry winter and runoff; freestones shine summer-fall
    const tail = /tailwater/i.test(w.type);
    if ([11, 0, 1].includes(m)) s += tail ? 10 : -10;
    if ([4, 5].includes(m)) s += tail ? 10 : -4;
    if (w.f && w.f.est) s -= 3;
    if (!w.gauge && w.c.code !== 'good') s -= 8;
    if ((w.alerts || []).some(a => a.level === 'limited')) s -= 10;
    return Math.max(0, Math.min(100, Math.round(s)));
  }
  // Works out the condition, score and distance for every water. w is one water.
  function computeAll() {
    for (const w of S.waters) {
      w.f = flowFor(w);
      w.temp = tempFor(w);
      w.c = condition(w, w.f, w.temp);
      w.score = score(w);
      w.dist = S.me ? km(S.me, nearestPt(w, S.me)) : null;
    }
    for (const w of S.lakes) {
      w.c = lakeCondition(w);
      w.score = lakeScore(w);
      w.dist = S.me ? km(S.me, nearestPt(w, S.me)) : null;
    }
  }
  const nearestPt = (w, p) => {
    let best = w.geo[0],
      bd = 1e9;
    for (let i = 0; i < w.geo.length; i += 4) {
      const d = km(p, w.geo[i]);
      if (d < bd) {
        bd = d;
        best = w.geo[i];
      }
    }
    return best;
  };

  /* ------------------------------------------------------------------ hatches */
  function hatchList(w) {
    const H = S.hatches;
    if (!H) return [];
    const prof = H.profiles[w.profile] || H.profiles.freestone_mid;
    const ov = H.overrides[w.id] || {};
    return prof
      .map(k => ({ k, bug: H.bugs[k], m: ov[k] || H.bugs[k].m }))
      .filter(b => b.bug && b.m.some(v => v > 0));
  }

  /* ------------------------------------------------------------------ drawing */
  const lineOf = w => thin(w.geo);
  // each water gets its own layer group so selecting one only redraws that one, not the whole map
  const waterGroups = {};
  // on satellite views the lines get out of the way so the real water shows
  const isSat = () => baseKey === 'sat';
  function waterGroup(w) {
    const g = L.layerGroup(),
      col = w.c.color,
      sel = S.sel === w.id,
      sat = isSat(),
      t = zTier();
    if (w.isLake) {
      if (t < 1 && !sel && !lakesFar()) return g;
      const open = e => {
        L.DomEvent.stopPropagation(e);
        if (S.sel === w.id && map.getZoom() >= 11) tapCheck(e.latlng);
        else openWater(w.id);
      };
      if (w.poly && (t > 0 || sel)) {
        const pg = L.polygon(
          w.poly.map(x => thin(x, 1)),
          {
            color: w.gm ? '#c9971c' : col,
            weight: sat ? 1 : sel ? 4 : w.gm ? 3 : 2,
            opacity: sat ? 0.7 : 0.95,
            fillColor: col,
            fillOpacity: sat ? 0.001 : sel ? 0.38 : 0.22,
            bubblingMouseEvents: false,
          },
        );
        pg.on('click', open);
        pg.bindTooltip(`${esc(w.name)} · ${esc(w.c.label)}`, { sticky: true });
        g.addLayer(pg);
      }
      if (t < 2 && !sel) {
        const d = L.circleMarker(w.center || w.ll, {
          radius: t < 1 ? 2.5 : 3.5,
          color: '#fff',
          weight: 1,
          fillColor: col,
          fillOpacity: 1,
          interactive: false,
        });
        g.addLayer(d);
        const h = L.circleMarker(w.center || w.ll, {
          radius: 11,
          stroke: false,
          fillColor: '#000',
          fillOpacity: 0.001,
          bubblingMouseEvents: false,
        }); // thumb-sized tap area
        h.on('click', open);
        h.bindTooltip(esc(w.name), { direction: 'top' });
        g.addLayer(h);
        return g;
      }
      const mk = L.marker(w.center || w.ll, {
        icon: L.divIcon({
          className: 'lkPin' + (sel ? ' sel' : ''),
          html: `<i style="background:${col}"></i>`,
          iconSize: [18, 18],
          iconAnchor: [9, 9],
        }),
        keyboard: false,
      });
      mk.on('click', open);
      mk.bindTooltip(esc(w.name), { direction: 'top', offset: [0, -8] });
      g.addLayer(mk);
      return g;
    }
    const line = lineOf(w),
      sf = 1.6,
      open = e => {
        L.DomEvent.stopPropagation(e);
        if (S.sel === w.id && map.getZoom() >= 11) tapCheck(e.latlng);
        else openWater(w.id);
      };
    if (t < 1 && !sel) {
      // one clean line, with a thin white edge so it reads against the map
      const good = col === COLORS.prime,
        wt = good ? (t < 0 ? 3.5 : 4.5) : t < 0 ? 1.6 : 2.6,
        sm = 0.6; // the ones fishing well stand out, the rest sit back
      if (!sat && (good || t === 0))
        g.addLayer(
          L.polyline(line, {
            color: '#fff',
            weight: wt + 2,
            opacity: 0.85,
            interactive: false,
            smoothFactor: sm,
          }),
        );
      g.addLayer(
        L.polyline(line, {
          color: col,
          weight: wt,
          opacity: good ? 1 : 0.8,
          interactive: false,
          smoothFactor: sm,
        }),
      );
      const h = L.polyline(line, {
        color: '#000',
        weight: 16,
        opacity: 0.001,
        bubblingMouseEvents: false,
        smoothFactor: 3,
      });
      h.on('click', open);
      h.bindTooltip(esc(w.name), { sticky: true });
      g.addLayer(h);
      return g;
    }
    if (!sat && (w.gm || w.rib === 'blue'))
      g.addLayer(
        L.polyline(line, {
          color: w.gm ? '#c9971c' : '#2b6cb0',
          weight: sel ? 13 : 10,
          opacity: w.gm ? 0.55 : 0.38,
          interactive: false,
          smoothFactor: sf,
        }),
      );
    // whole reach (unknown / private) dashed, public stretches solid
    if (sat)
      g.addLayer(
        L.polyline(line, {
          color: col,
          weight: 1,
          opacity: sel ? 0.9 : 0.55,
          interactive: false,
          smoothFactor: sf,
        }),
      );
    else
      g.addLayer(
        L.polyline(line, {
          color: col,
          weight: sel ? 5 : 3.5,
          opacity: 0.9,
          dashArray: '5 7',
          interactive: false,
          smoothFactor: sf,
        }),
      );
    if (!sat)
      for (const p of w.pub)
        g.addLayer(
          L.polyline(thin(p.c), {
            color: col,
            weight: sel ? 8 : 6,
            opacity: 1,
            interactive: false,
            smoothFactor: sf,
          }),
        );
    const hit = L.polyline(line, {
      color: '#000',
      weight: 22,
      opacity: 0.001,
      bubblingMouseEvents: false,
      smoothFactor: 3,
    });
    hit.on('click', open);
    hit.bindTooltip(`${esc(w.name)} · ${w.f ? fmtQ(w.f.q) + ' cfs' : w.gauge ? 'no data' : w.c.label}`, {
      sticky: true,
    });
    g.addLayer(hit);
    if (t < 2 && !sel) return g;
    const mk = L.circleMarker(w.mid, {
      radius: sel ? 9 : 6,
      color: '#fff',
      weight: 2,
      fillColor: col,
      fillOpacity: 1,
      bubblingMouseEvents: false,
    });
    mk.on('click', e => {
      L.DomEvent.stopPropagation(e);
      openWater(w.id);
    });
    mk.bindTooltip(esc(w.name), { direction: 'top' });
    g.addLayer(mk);
    return g;
  }
  function drawWaters() {
    $('#map').classList.toggle('sat', isSat());
    layerWaters.clearLayers();
    layerGold.clearLayers();
    for (const g of S.gold)
      layerGold.addLayer(
        L.polyline(g.c, {
          color: '#c9971c',
          weight: 7,
          opacity: 0.55,
          interactive: false,
          smoothFactor: 1.6,
        }),
      );
    const ids = new Set(filtered().map(w => w.id));
    if (S.sel) ids.add(S.sel);
    // lakes first so river lines draw on top
    const top = w => (w.c.color === COLORS.prime ? 1 : 0); // fishing-well rivers go on last so nothing covers them
    // zoomed out, small lake dots sit on top so a tap on one gets the lake
    const box = (drawn = map.getZoom() < 8 ? [-90, -180, 90, 180] : viewBox(0.6));
    drawn.d = detail();
    const rv = S.waters.slice().sort((a, b) => top(a) - top(b));
    for (const w of zTier() < 2 ? rv.concat(S.lakes) : S.lakes.concat(rv)) {
      if (
        !ids.has(w.id) ||
        (w.id !== S.sel && !hits(w.box || (w.box = boxOf(w.isLake ? [w.geo, w.center || w.ll] : w.geo)), box))
      ) {
        delete waterGroups[w.id];
        continue;
      }
      layerWaters.addLayer((waterGroups[w.id] = waterGroup(w)));
    }
    tier = zTier();
    sync3d();
    // closures, gauges and small dots stay on top, so a tap on one isn't taken by the river under it
    if (tier === 2) {
      for (const o of SMALL)
        if (o.in && !o.line && o.grp !== layerPaa && map.hasLayer(o.l)) o.l.bringToFront();
      if (map.hasLayer(layerGauges)) layerGauges.eachLayer(l => l.bringToFront());
    }
    layerClosures.eachLayer(g => g.bringToFront && g.bringToFront());
  }
  // redraw just the waters whose selection state changed
  function redrawWater(id) {
    const w = S.byId[id],
      old = waterGroups[id];
    sync3d();
    if (!w || !old) return;
    layerWaters.removeLayer(old);
    layerWaters.addLayer((waterGroups[id] = waterGroup(w)));
  }
  let gaugeDrawn = false;
  function drawGauges() {
    layerGauges.clearLayers();
    const add = (id, ll, name) => {
      const g = S.live[id];
      if (!fresh(g)) return;
      const med = medianFor(id);
      const pct = med ? g.q / med : null;
      const col =
        pct == null
          ? '#2f6f9f'
          : pct < 0.5
            ? '#cf3e4f'
            : pct < 0.8
              ? '#d99a00'
              : pct <= 1.5
                ? '#1f9d55'
                : '#2f6f9f';
      const m = L.circleMarker(ll, {
        radius: 4.5,
        color: '#fff',
        weight: 1.5,
        fillColor: col,
        fillOpacity: 0.95,
        bubblingMouseEvents: false,
      });
      m._lbl = `${fmtQ(g.q)} cfs`;
      m.bindTooltip(m._lbl, { direction: 'right', className: 'gaugeLbl', offset: [4, 0] });
      m.bindPopup(() => gaugePopup(id, name, g, med));
      layerGauges.addLayer(m);
    };
    for (const [id, v] of Object.entries(S.usgsSites)) add(id, [v[1], v[2]], v[0]);
    const seen = new Set(Object.keys(S.usgsSites).map(k => k.slice(5)));
    for (const [id, s] of Object.entries(S.dwrMeta || {})) {
      if (s.stationType !== 'Stream Gage' || (s.usgsStationId && seen.has(s.usgsStationId))) continue;
      add(id, [s.latitude, s.longitude], s.stationName);
    }
    gaugeDrawn = true;
    gaugeLabels();
  }
  // permanent cfs labels only for gauges on screen (hundreds of off-screen labels made panning and zooming stutter)
  function gaugeLabels() {
    if (!overState.gauges || !gaugeDrawn) return;
    const on = map.getZoom() >= 12,
      b = map.getBounds().pad(0.15);
    let n = 0;
    layerGauges.eachLayer(l => {
      const want = on && n < 80 && b.contains(l.getLatLng()),
        t = l.getTooltip(),
        is = !!(t && t.options.permanent);
      if (want) n++;
      if (want !== is) {
        l.unbindTooltip();
        l.bindTooltip(l._lbl, { permanent: want, direction: 'right', className: 'gaugeLbl', offset: [4, 0] });
      }
    });
  }
  map.on('moveend', gaugeLabels);
  function gaugePopup(id, name, g, med) {
    const url = id.startsWith('USGS-')
      ? `https://waterdata.usgs.gov/monitoring-location/${id}/`
      : `https://dwr.state.co.us/Tools/Stations/${id.slice(4)}`;
    const t = S.temps[id] && S.temps[id].c != null ? S.temps[id] : null;
    return `<div class="lp"><b>${esc(name)}</b><div style="font-size:18px;font-weight:800">${fmtQ(g.q)} cfs</div>
  ${med ? `<small>${Math.round((g.q / med) * 100)}% of the median for today (${fmtQ(med)} cfs)</small><br>` : ''}${t ? `<small>Water ${t.f.toFixed(0)}°F</small><br>` : ''}
  <small>${esc(g.src)} · ${ago(g.t)}${g.qual ? ' · ' + esc(g.qual) : ''}</small><div class="links"><a href="${url}" target="_blank" rel="noopener">Gauge page</a></div></div>`;
  }

  /* ------------------------------------------------------------------ closures (CPW drought/voluntary) */
  // closures stay on the map at every zoom, but small when you're far out
  const closureLook = f => {
    const t = zTier();
    return /Point/.test(f.geometry ? f.geometry.type : f.type)
      ? {
          radius: t < 1 ? 3.5 : t < 2 ? 5 : 9,
          color: '#fff',
          weight: t < 1 ? 1 : 2,
          fillColor: '#cf3e4f',
          fillOpacity: 1,
          opacity: 1,
        }
      : { color: '#cf3e4f', weight: t < 1 ? 2.5 : t < 2 ? 4 : 7, opacity: 0.9 };
  };
  async function loadClosures() {
    const base =
      'https://services5.arcgis.com/ttNGmDvKQA7oeDQ3/arcgis/rest/services/Drought_Related_Fishing_Regulations/FeatureServer/';
    const res = await Promise.allSettled(
      [1, 2].map(l =>
        fetchJSON(base + l + '/query?where=1%3D1&outFields=*&outSR=4326&f=geojson', { timeout: 15000 }),
      ),
    );
    S.closures = [];
    // CPW keeps ended closures in the layer, with "Dates" like "7/29/26 - 10/7/26" or "10/2/25 - current": keep only active ones
    const pd = s => {
      const m = String(s || '')
        .trim()
        .match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/);
      if (!m) return null;
      const y = +m[3] < 100 ? 2000 + +m[3] : +m[3];
      return new Date(y, +m[1] - 1, +m[2], 23, 59);
    };
    const active = p => {
      const parts = String(p.Dates || '').split('-');
      if (parts.length < 2) return !!p.Water;
      const st = pd(parts[0]),
        en = parts.slice(1).join('-').trim();
      if (st && st > now()) return false;
      if (/current|present|ongoing/i.test(en)) return true;
      const e = pd(en);
      return e ? e >= now() : false;
    };
    res.forEach((r, i) => {
      if (r.status !== 'fulfilled') return;
      for (const f of r.value.features || []) {
        if (!f.geometry || !f.properties || !f.properties.Water || !active(f.properties)) continue;
        S.closures.push({
          kind: (f.properties.Type || '') + ' closure',
          props: f.properties,
          geo: f.geometry,
        });
      }
    });
    layerClosures.clearLayers();
    for (const c of S.closures) {
      const gj = L.geoJSON(c.geo, {
        style: closureLook,
        pointToLayer: (f, ll) => L.circleMarker(ll, { bubblingMouseEvents: false }),
        bubblingMouseEvents: false,
      });
      gj.bindPopup(closureHtml(c));
      layerClosures.addLayer(gj);
    }
    if (S.closures.length) {
      computeAll();
      drawWaters();
      renderPanel(true);
    }
  }
  function closureHtml(c) {
    const p = c.props,
      link = /^https:/.test(p.URL || '') ? p.URL : null;
    return `<b>${esc(c.kind.trim())}: ${esc(p.Water)}</b>${p.Location ? `<div>${esc(p.Location)}</div>` : ''}${p.Reason ? `<div>${esc(p.Reason)}</div>` : ''}${p.Dates ? `<div><small>${esc(p.Dates)}</small></div>` : ''}${link ? `<div class="links"><a href="${esc(link)}" target="_blank" rel="noopener">CPW notice</a></div>` : ''}`;
  }
  function closureFor(w) {
    if (!S.closures.length || isX(w)) return null;
    for (const c of S.closures) {
      const pts = [];
      const walk = a => (typeof a[0] === 'number' ? pts.push([a[1], a[0]]) : a.forEach(walk));
      walk(c.geo.coordinates);
      const nm = String(c.props.Water || '')
        .toLowerCase()
        .replace(/river|creek/g, '')
        .trim();
      if (nm && !w.river.some(r => r.toLowerCase().includes(nm.split(' ')[0]))) continue;
      for (let i = 0; i < pts.length; i += Math.max(1, Math.floor(pts.length / 60)))
        for (let j = 0; j < w.geo.length; j += 4) if (km(pts[i], w.geo[j]) < 0.4) return c;
    }
    return null;
  }

  /* ------------------------------------------------------------------ road access: public vs private roads */
  // Public roads come from official records: CDOT's statewide inventory (state highways plus every county and city road the
  // counties certify as open to the public), the Forest Service Motor Vehicle Use Map and BLM's public routes. Other roads
  // on the map come from USGS/Census and OpenStreetMap: some are marked private there, the rest simply have no public record.
  const RSRC = {
    cdot: 'https://dtdapps.codot.gov/server/rest/services/Webapps/open_data_sde/MapServer/',
    mvum: 'https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_MVUM_01/MapServer/1',
    blm: 'https://gis.blm.gov/arcgis/rest/services/transportation/BLM_Natl_GTLF_Public_Display/MapServer/',
    wydot:
      'https://services3.arcgis.com/HVjI8GKrRtjcQ4Ry/ArcGIS/rest/services/WyDOT_Highways_OpenData/FeatureServer/0',
    tnm: 'https://carto.nationalmap.gov/arcgis/rest/services/transportation/MapServer/',
    osm: [
      'https://overpass-api.de/api/interpreter',
      'https://maps.mail.ru/osm/tools/overpass/api/interpreter',
    ],
  };
  const RCAT = {
    pub: { c: '#15803d', l: 'Public road' },
    lim: { c: '#d97706', l: 'Public road, closed or limited now' },
    fsx: { c: '#d97706', l: 'Closed to public vehicles' },
    pvt: { c: '#dc2626', l: 'Private road' },
    perm: { c: '#7c3aed', l: 'Private road, owner allows use' },
    unk: { c: '#44403c', l: 'No public road record' },
  };
  const AUTH = new Set(['cdot', 'wydot', 'mvum', 'blm']);
  const ROADZ = 13,
    OSMZ = 14,
    RCELL = 0.06;
  const RD = {
    cells: new Map(),
    osmCells: new Map(),
    feats: new Map(),
    gates: new Map(),
    fail: {},
    osmDown: 0,
    ver: 0,
    busy: 0,
  };
  const CDOTF = 'OBJECTID,ROUTENAME,ADMINCLASS,GOVLEVEL,SURFNAME,FIPSCOUNTY,FORESTROUTE';
  const MVUMF =
    'objectid,id,name,symbol,passengervehicle_datesopen,highclearancevehicle_datesopen,operationalmaintlevel';
  const MVUMW = "symbol IN ('1','2','3','4','11','12')";
  const BLMF = 'OBJECTID,ROUTE_PRMRY_NM,PLAN_SEASON_RSTRCT_CODE,OBSRVE_SRFCE_TYPE';
  const TNMF =
    'objectid,name,mtfcc_code,interstate,us_route,state_route,county_route,federal_lands_route,source_originator';

  // small geometry helpers (meters, good enough at Colorado latitudes)
  const M_LAT = 110540,
    mLon = lat => 111320 * Math.cos((lat * Math.PI) / 180);
  const mDist = (a, b) => Math.hypot((a[0] - b[0]) * M_LAT, (a[1] - b[1]) * mLon(a[0]));
  function segDist(p, a, b) {
    const kx = mLon(p[0]),
      ax = (a[1] - p[1]) * kx,
      ay = (a[0] - p[0]) * M_LAT,
      bx = (b[1] - p[1]) * kx,
      by = (b[0] - p[0]) * M_LAT;
    const dx = bx - ax,
      dy = by - ay,
      l2 = dx * dx + dy * dy;
    const t = l2 ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / l2)) : 0;
    const x = ax + t * dx,
      y = ay + t * dy;
    return { d: Math.hypot(x, y), q: [p[0] + y / M_LAT, p[1] + x / kx] };
  }
  function lineDist(p, line) {
    if (line.length === 1) return { d: mDist(p, line[0]), q: line[0] };
    let best = { d: Infinity, q: null };
    for (let i = 1; i < line.length; i++) {
      const r = segDist(p, line[i - 1], line[i]);
      if (r.d < best.d) best = r;
    }
    return best;
  }
  function densify(line, step) {
    const out = [line[0]];
    for (let i = 1; i < line.length; i++) {
      const a = line[i - 1],
        b = line[i],
        n = Math.max(1, Math.ceil(mDist(a, b) / step));
      for (let k = 1; k <= n; k++) out.push([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n]);
    }
    return out;
  }
  function simplifyLine(pts, tol) {
    if (pts.length < 3) return pts;
    const keep = new Uint8Array(pts.length);
    keep[0] = keep[pts.length - 1] = 1;
    const perp = (p, a, b) => {
      const dx = b[1] - a[1],
        dy = b[0] - a[0],
        l = Math.hypot(dx, dy);
      return l ? Math.abs(dx * (a[0] - p[0]) - (a[1] - p[1]) * dy) / l : Math.hypot(p[0] - a[0], p[1] - a[1]);
    };
    const st = [[0, pts.length - 1]];
    while (st.length) {
      const [a, b] = st.pop();
      let md = 0,
        mi = -1;
      for (let i = a + 1; i < b; i++) {
        const d = perp(pts[i], pts[a], pts[b]);
        if (d > md) {
          md = d;
          mi = i;
        }
      }
      if (md > tol) {
        keep[mi] = 1;
        st.push([a, mi], [mi, b]);
      }
    }
    return pts.filter((_, i) => keep[i]);
  }
  const bbOf = lines => {
    let s = 90,
      w = 180,
      n = -90,
      e = -180;
    for (const l of lines)
      for (const [y, x] of l) {
        if (y < s) s = y;
        if (y > n) n = y;
        if (x < w) w = x;
        if (x > e) e = x;
      }
    return [s, w, n, e];
  };
  const bbHit = (bb, b) =>
    !(bb[2] < b.getSouth() || bb[0] > b.getNorth() || bb[3] < b.getWest() || bb[1] > b.getEast());
  const tcase = s =>
    String(s || '')
      .toLowerCase()
      .replace(/(^|[\s\-/(])([a-z])/g, (m, a, c) => a + c.toUpperCase());
  const pathsOf = g => ((g && g.paths) || []).map(p => p.map(([x, y]) => [y, x])).filter(p => p.length > 1);
  const fmtMD = s => {
    const [m, d] = s.split('-');
    return MON3[+m - 1] + ' ' + +d;
  };
  const fmtDistUS = m =>
    m < 400 ? Math.max(10, Math.round((m * 3.281) / 10) * 10) + ' ft' : (m / 1609).toFixed(1) + ' mi';
  function limiter(n) {
    let active = 0;
    const q = [];
    const next = () => {
      if (active >= n || !q.length) return;
      active++;
      const [fn, res, rej] = q.shift();
      fn()
        .then(res, rej)
        .finally(() => {
          active--;
          next();
        });
    };
    return fn =>
      new Promise((res, rej) => {
        q.push([fn, res, rej]);
        next();
      });
  }
  const rq = limiter(6),
    rqOsm = limiter(2),
    rqLand = limiter(4);

  // ---- turning each source's attributes into one road record
  const GOV = {
    1: 'state highway',
    2: 'county road',
    3: 'town road',
    4: 'city street',
    11: 'state park or wildlife area road',
    12: 'local park road',
    21: 'state agency road',
    25: 'local agency road',
    26: 'private road',
    27: 'railroad',
    31: 'toll road',
    32: 'toll road',
    40: 'public agency road',
    50: 'tribal road',
    60: 'federal road',
    62: 'tribal road',
    63: 'wildlife refuge road',
    64: 'Forest Service road',
    66: 'National Park road',
    68: 'BLM road',
    69: 'Bureau of Reclamation road',
    70: 'Army Corps road',
  };
  function cdotRoad(a, lyr) {
    const ac = parseInt(a.ADMINCLASS) || 0,
      gl = parseInt(a.GOVLEVEL) || 0;
    if (ac === 4) return null; // proposed, not built
    const rn = String(a.ROUTENAME || '').trim(),
      co = tcase(a.FIPSCOUNTY);
    let name = !rn
      ? 'Unnamed road'
      : /^\d/.test(rn) && gl !== 4 && rn.length <= 8
        ? `${co ? co + ' County ' : 'County '}Road ${rn}`
        : tcase(rn);
    if (a.FORESTROUTE && !/forest/i.test(name)) name += ` (Forest Road ${String(a.FORESTROUTE).trim()})`;
    const surf = String(a.SURFNAME || '')
      .replace(/^\d+\s*/, '')
      .toLowerCase();
    let cat = 'pub',
      note = '';
    if ([1, 2, 6].includes(ac)) {
      cat = 'pub';
      note = ac === 6 ? 'Toll road.' : 'The county certifies this road as open to the public.';
    } else if (gl === 26 || gl === 27) {
      cat = 'pvt';
      note =
        gl === 27
          ? 'Railroad property: stay off the tracks and right-of-way.'
          : 'Listed as a private road in the county road inventory.';
    } else if (gl === 50 || gl === 62) {
      cat = 'lim';
      note = 'Tribal road: tribal permits and rules apply.';
    } else if (gl === 64 || gl === 68) {
      cat = 'fsx';
      note =
        gl === 64
          ? 'Forest Service road that is not on the Motor Vehicle Use Map, so it is closed to public vehicles. On National Forest land you can usually still walk it.'
          : "BLM road that is not on BLM's public route list: it may be closed to vehicles. On BLM land you can usually still walk it.";
    } else
      note =
        ac === 9
          ? 'Public, but not maintained: it may be rough, impassable or closed in winter.'
          : "Open to the public under the managing agency's posted rules.";
    return {
      src: 'cdot',
      id: `cdot:${lyr}:${a.OBJECTID}`,
      cat,
      name,
      sub: (GOV[gl] || 'public road') + (surf && surf !== 'unknown' ? ', ' + surf : ''),
      note,
      how: 'CDOT statewide road inventory',
    };
  }
  function cdotHwy(a) {
    const r = String(a.ROUTE || '')
        .replace(/^0+/, '')
        .replace(/[A-Z]$/, ''),
      s = String(a.ROUTESIGN || '');
    const name = (/U\.?S/i.test(s) ? 'US ' : /^I/i.test(s) ? 'I-' : 'CO ') + r;
    return {
      src: 'cdot',
      id: 'cdot:7:' + a.OBJECTID,
      cat: 'pub',
      name,
      sub: 'state highway',
      note: "Park only where it's legal to pull off. The highway right-of-way is narrow and the land past it is often private.",
      how: 'CDOT statewide road inventory',
    };
  }
  const MAINT = {
    1: 'closed to vehicles (stored)',
    2: 'high-clearance vehicles',
    3: 'passenger cars OK',
    4: 'passenger cars OK',
    5: 'paved or high standard',
  };
  const dateRanges = s =>
    [...String(s || '').matchAll(/(\d{2})\/(\d{2})\s*-\s*(\d{2})\/(\d{2})/g)].map(m => [
      m[1] + '-' + m[2],
      m[3] + '-' + m[4],
    ]);
  function mvumRoad(a) {
    const sym = parseInt(a.symbol) || 0,
      seasonal = [2, 4, 12].includes(sym);
    const rr = dateRanges(a.passengervehicle_datesopen || a.highclearancevehicle_datesopen);
    const openNow = !seasonal || !rr.length || rr.some(([f, t]) => inRange(f, t));
    const span = rr.map(([f, t]) => `${fmtMD(f)} to ${fmtMD(t)}`).join(' and ');
    const ml = parseInt(a.operationalmaintlevel) || 0;
    const note = seasonal
      ? openNow
        ? `Seasonal road, open to vehicles ${span}.`
        : `Closed to motor vehicles right now (open ${span}). You can still walk it on National Forest land.`
      : 'Open to the public year-round, though snow can block it in winter.';
    return {
      src: 'mvum',
      id: 'mvum:' + a.objectid,
      cat: openNow ? 'pub' : 'lim',
      name: `Forest Road ${a.id}${a.name ? ' · ' + tcase(a.name) : ''}`,
      sub:
        'Forest Service road' +
        (MAINT[ml] ? ', ' + MAINT[ml] : '') +
        ([3, 4].includes(sym) ? ', street-legal vehicles only' : ''),
      note,
      how: 'USFS Motor Vehicle Use Map',
    };
  }
  function blmRoad(a, lyr) {
    const seas = /^Y/i.test(a.PLAN_SEASON_RSTRCT_CODE || '');
    return {
      src: 'blm',
      id: `blm:${lyr}:${a.OBJECTID}`,
      cat: lyr === 1 || seas ? 'lim' : 'pub',
      name: a.ROUTE_PRMRY_NM ? 'BLM ' + tcase(a.ROUTE_PRMRY_NM) : 'BLM route',
      sub:
        'BLM road' +
        (a.OBSRVE_SRFCE_TYPE ? ', ' + String(a.OBSRVE_SRFCE_TYPE).toLowerCase() + ' surface' : ''),
      note:
        lyr === 1
          ? 'Limited public use: it may need a permit or be closed part of the year. Check with the BLM field office.'
          : seas
            ? "Has a seasonal closure on record (the dates aren't in the data; many BLM roads close in winter for wildlife). Check posted signs."
            : 'Open to public vehicles.',
      how: 'BLM transportation data',
    };
  }
  function wyHwy(a) {
    return {
      src: 'wydot',
      st: 'WY',
      id: 'wydot:' + a.OBJECTID,
      cat: 'pub',
      name: a.LABEL || a.ROUTE || 'State highway',
      sub: 'state highway',
      note: "Park only where it's legal to pull off. The right-of-way is narrow and the land past it is often private.",
      how: 'WYDOT highway data',
    };
  }
  // states without a statewide list of public county roads: go by roads that USGS names or numbers as county roads
  const CTYRD = /\b(county (road|rd|hwy)|co(unty)? r(oa)?d|cr[ -]?\d)/i;
  function tnmRoad(a, lyr, st) {
    const wy = st !== 'CO',
      sn = wy ? SC[st].n : 'Colorado';
    if (wy && st !== 'WY') {
      const h = a.interstate
        ? 'I-' + a.interstate
        : a.us_route
          ? 'US ' + a.us_route
          : a.state_route
            ? (SC[st].hwy || st) + ' ' + a.state_route
            : '';
      if (h)
        return {
          src: 'tnm',
          id: `tnm:${lyr}:${a.objectid}`,
          cat: 'pub',
          name: h,
          sub: 'highway',
          note: "Park only where it's legal to pull off. The right-of-way is narrow and the land past it is often private.",
          how: 'USGS National Map roads',
        };
    }
    if (wy && (a.county_route || CTYRD.test(a.name || '')))
      return {
        src: 'tnm',
        id: `tnm:${lyr}:${a.objectid}`,
        cat: 'pub',
        name: a.name ? tcase(a.name) : 'County Road ' + a.county_route,
        sub: 'county road',
        note: `USGS lists this as a county road. There\'s no statewide ${sn} county road record here to confirm it, so posted signs win.`,
        how: 'USGS National Map roads',
      };
    const fs = /forest service/i.test(a.source_originator || '');
    const name = a.name
      ? tcase(a.name)
      : a.county_route
        ? 'County Road ' + a.county_route
        : a.federal_lands_route
          ? 'Forest Road ' + a.federal_lands_route
          : fs
            ? 'Forest Service road'
            : 'Unnamed road';
    if (wy && /\b(st|street|ave|avenue|blvd|boulevard)( [nsew]{1,2})?$/i.test(a.name || ''))
      return {
        src: 'tnm',
        id: `tnm:${lyr}:${a.objectid}`,
        cat: 'pub',
        name,
        sub: 'town street',
        note: 'Named as a town street, which is normally public. Follow posted parking rules.',
        how: 'USGS National Map roads',
      };
    let cat = 'unk',
      note = wy
        ? "Not a highway, Forest Service or BLM public road on record. It could still be a county road, because this map has no statewide county list here. Look for a sign, and treat it as private if there isn't one."
        : "Not in any county, state, Forest Service or BLM public road record. Treat it as private unless it's signed as a public road.";
    if (a.mtfcc_code === 'S1740') {
      cat = 'pvt';
      note =
        'The Census Bureau classifies this as a private service road (ranch, logging or utility access).';
    } else if (fs) {
      cat = 'fsx';
      note =
        "Forest Service road that is not on the Motor Vehicle Use Map, so it is closed to public vehicles. On National Forest land you can usually still walk it; where it crosses private land, you can't.";
    }
    return {
      src: 'tnm',
      id: `tnm:${lyr}:${a.objectid}`,
      cat,
      name,
      sub: lyr === 35 ? '4WD road' : 'road',
      note,
      how: 'USGS National Map roads (Census and Forest Service)',
    };
  }
  function osmWay(el) {
    const t = el.tags || {},
      acc = t.access || '',
      mv = t.motor_vehicle || t.motorcar || '';
    let cat, note;
    if (/^(private|no|customers|agricultural|forestry|delivery)$/.test(acc) || mv === 'private') {
      cat = 'pvt';
      note = 'Marked private in OpenStreetMap (usually from a gate or a "private road" sign).';
    } else if (acc === 'permissive') {
      cat = 'perm';
      note =
        'OpenStreetMap says the owner allows public use. That permission can be withdrawn; obey any signs.';
    } else if (acc === 'destination' || mv === 'no' || mv === 'destination') {
      cat = 'lim';
      note = mv === 'no' ? 'Closed to motor vehicles (OpenStreetMap).' : 'Local access only (OpenStreetMap).';
    } else return null;
    const name =
      t.name ||
      t.ref ||
      { track: 'Two-track', service: 'Service road', residential: 'Residential road', path: 'Path' }[
        t.highway
      ] ||
      'Road';
    return {
      src: 'osm',
      id: 'osm:' + el.id,
      cat,
      name,
      sub: 'OpenStreetMap ' + (t.highway || 'road'),
      note,
      how: 'OpenStreetMap contributors',
      lines: [el.geometry.map(g => [g.lat, g.lon])],
    };
  }

  // ---- loading, in fixed grid cells so panning reuses what's loaded (and the service worker can keep it offline)
  function esriQ(url, bb, fields, where = '1=1') {
    return fetchJSON(
      `${url}/query?where=${encodeURIComponent(where)}&geometry=${bb[1]},${bb[0]},${bb[3]},${bb[2]}&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=${fields}&returnGeometry=true&outSR=4326&geometryPrecision=5&maxAllowableOffset=0.00002&f=json`,
      { timeout: 25000 },
    ).then(d => {
      if (d.error) throw new Error(d.error.message || 'query error');
      return d.features || [];
    });
  }
  const ROADQ = [
    ['cdot', bb => esriQ(RSRC.cdot + '7', bb, 'OBJECTID,ROUTE,ROUTESIGN'), cdotHwy],
    ['cdot', bb => esriQ(RSRC.cdot + '17', bb, CDOTF), a => cdotRoad(a, 17)],
    ['cdot', bb => esriQ(RSRC.cdot + '14', bb, CDOTF), a => cdotRoad(a, 14)],
    ['mvum', bb => esriQ(RSRC.mvum, bb, MVUMF, MVUMW), mvumRoad],
    ['blm', bb => esriQ(RSRC.blm + '0', bb, BLMF), a => blmRoad(a, 0)],
    ['wydot', bb => esriQ(RSRC.wydot, bb, 'OBJECTID,ROUTE,LABEL'), wyHwy],
    ['tnm', bb => esriQ(RSRC.tnm + '32', bb, TNMF), (a, st) => tnmRoad(a, 32, st)],
    ['tnm', bb => esriQ(RSRC.tnm + '35', bb, TNMF), (a, st) => tnmRoad(a, 35, st)],
    ...[29, 30, 31].map(l => [
      'tnm',
      (bb, st) =>
        st === 'CO' || (st === 'WY' && l < 31) ? Promise.resolve([]) : esriQ(RSRC.tnm + l, bb, TNMF),
      (a, st) => tnmRoad(a, l, st),
    ]),
  ];
  // state road records stop at the border
  const roadSrcOk = (src, bb) =>
    src === 'cdot' || src === 'wydot'
      ? boxHit(
          [
            [bb[0], bb[1]],
            [bb[2], bb[3]],
          ],
          src === 'cdot' ? COBOX : SC.WY.b,
        )
      : true;
  function addRoad(r, geom) {
    if (!r || RD.feats.has(r.id)) return;
    const lines = r.lines || pathsOf(geom);
    if (!lines.length) return;
    r.lines = lines;
    r.bb = bbOf(lines);
    RD.feats.set(r.id, r);
  }
  const cellsIn = (s, w, n, e) => {
    const out = [];
    for (let i = Math.floor(s / RCELL); i <= Math.floor(n / RCELL); i++)
      for (let j = Math.floor(w / RCELL); j <= Math.floor(e / RCELL); j++) out.push([i, j]);
    return out;
  };
  function loadRoadCell([i, j]) {
    const k = i + ':' + j;
    if (RD.cells.has(k)) return RD.cells.get(k);
    const bb = [i * RCELL, j * RCELL, (i + 1) * RCELL, (j + 1) * RCELL];
    const st = stAt([bb[0] + RCELL / 2, bb[1] + RCELL / 2]);
    const p = Promise.allSettled(
      ROADQ.filter(r => roadSrcOk(r[0], bb)).map(([src, q, cls]) =>
        rq(() => q(bb, st)).then(
          fs => {
            RD.fail[src] = false;
            for (const f of fs) addRoad(cls(f.attributes, st), f.geometry);
          },
          e => {
            RD.fail[src] = true;
            throw e;
          },
        ),
      ),
    ).then(rs => {
      RD.ver++;
      if (rs.every(r => r.status === 'rejected')) RD.cells.delete(k);
    });
    RD.cells.set(k, p);
    return p;
  }
  async function overpass(q) {
    for (const u of RSRC.osm) {
      try {
        const d = await fetchJSON(u + '?data=' + encodeURIComponent(q), { timeout: 15000 });
        if (d && d.elements) return d;
      } catch (e) {}
    }
    throw new Error('overpass unavailable');
  }
  function loadOsmCell([i, j]) {
    const k = i + ':' + j;
    if (RD.osmCells.has(k)) return RD.osmCells.get(k);
    if (Date.now() < RD.osmDown) return Promise.resolve();
    const b = `(${(i * RCELL).toFixed(4)},${(j * RCELL).toFixed(4)},${((i + 1) * RCELL).toFixed(4)},${((j + 1) * RCELL).toFixed(4)})`;
    const q = `[out:json][timeout:20];(way["highway"]["access"~"^(private|no|permissive|destination|customers|agricultural|forestry|delivery)$"]${b};way["highway"]["motor_vehicle"~"^(private|no|destination)$"]${b};node["barrier"~"^(gate|lift_gate|swing_gate)$"]${b};);out tags geom qt;`;
    const p = rqOsm(() => overpass(q)).then(
      d => {
        RD.fail.osm = false;
        for (const el of d.elements) {
          if (el.type === 'way' && el.geometry) addRoad(osmWay(el));
          else if (el.type === 'node') RD.gates.set(el.id, { ll: [el.lat, el.lon], t: el.tags || {} });
        }
        RD.ver++;
      },
      () => {
        RD.fail.osm = true;
        RD.osmCells.delete(k);
        RD.osmDown = Date.now() + 5 * 60e3;
      },
    );
    RD.osmCells.set(k, p);
    return p;
  }

  // ---- drawing: official public records on top; a USGS/OSM line that just retraces an official road is hidden
  const roadRenderer = L.canvas({ pane: 'roads', padding: 0.3 });
  const layerRoads = L.layerGroup(),
    layerGates = L.layerGroup();
  const IDXC = [4e-4, 5e-4];
  function buildIdx(feats) {
    const idx = new Map();
    for (const f of feats)
      for (const l of f.lines)
        for (const p of densify(l, 20)) {
          const k = Math.floor(p[0] / IDXC[0]) + ',' + Math.floor(p[1] / IDXC[1]);
          let a = idx.get(k);
          if (!a) idx.set(k, (a = []));
          a.push(p);
        }
    return idx;
  }
  function nearIdx(idx, p, tol) {
    const i0 = Math.floor(p[0] / IDXC[0]),
      j0 = Math.floor(p[1] / IDXC[1]);
    for (let di = -1; di <= 1; di++)
      for (let dj = -1; dj <= 1; dj++) {
        const a = idx.get(i0 + di + ',' + (j0 + dj));
        if (a) for (const q of a) if (mDist(p, q) <= tol) return true;
      }
    return false;
  }
  function matchFrac(f, idx, tol = 30) {
    let n = 0,
      m = 0;
    for (const l of f.lines)
      for (const p of densify(l, 40)) {
        n++;
        if (nearIdx(idx, p, tol)) m++;
      }
    return n ? m / n : 0;
  }
  const isAuth = f => AUTH.has(f.src) && f.cat !== 'fsx';
  const roadsOn = () => layOn('roads') && map.getZoom() >= ROADZ;
  const ROADSTYLE = {
    pub: [3.6, null],
    lim: [3.6, null],
    fsx: [3, '7 6'],
    pvt: [3, '7 6'],
    perm: [3, '7 6'],
    unk: [3.4, '0.1 6.5'],
  };
  const RORDER = { unk: 0, perm: 1, pvt: 2, fsx: 3, lim: 4, pub: 5 };
  function visibleRoads(b) {
    const z = map.getZoom(),
      vis = [...RD.feats.values()].filter(f => bbHit(f.bb, b));
    const aIdx = buildIdx(vis.filter(isAuth)),
      oIdx = buildIdx(vis.filter(f => f.src === 'osm'));
    return vis.filter(f => {
      if (isAuth(f)) return true;
      if (matchFrac(f, aIdx) >= 0.6) return false; // the official record for the same road wins
      if (f.src === 'tnm' && matchFrac(f, oIdx) >= 0.6) return false; // OSM says more (private/permissive) about this one
      return f.cat !== 'unk' || z >= 14;
    });
  }
  function drawRoads() {
    layerRoads.clearLayers();
    layerGates.clearLayers();
    if (!roadsOn()) {
      map.removeLayer(layerRoads);
      map.removeLayer(layerGates);
      legendRoads();
      return;
    }
    layerRoads.addTo(map);
    const z = map.getZoom(),
      k = z >= 15 ? 1.25 : 1;
    const show = visibleRoads(map.getBounds().pad(0.2)).sort((a, b) => RORDER[a.cat] - RORDER[b.cat]);
    for (const f of show) {
      const [w, dash] = ROADSTYLE[f.cat] || ROADSTYLE.unk,
        col = RCAT[f.cat].c;
      for (const l of f.lines) {
        if (f.cat !== 'unk')
          layerRoads.addLayer(
            L.polyline(l, {
              renderer: roadRenderer,
              color: '#fff',
              weight: w * k + 3.5,
              opacity: 0.85,
              interactive: false,
            }),
          );
        layerRoads.addLayer(
          L.polyline(l, {
            renderer: roadRenderer,
            color: col,
            weight: w * k,
            opacity: f.cat === 'unk' ? 0.85 : 0.95,
            dashArray: dash,
            lineCap: f.cat === 'unk' ? 'round' : dash ? 'butt' : 'round',
            interactive: false,
          }),
        );
      }
    }
    if (z >= OSMZ) {
      const b = map.getBounds().pad(0.1);
      for (const g of RD.gates.values()) {
        if (!b.contains(g.ll)) continue;
        const shut = /^(private|no)$/.test(g.t.access || '') || g.t.locked === 'yes';
        layerGates.addLayer(
          L.marker(g.ll, {
            icon: L.divIcon({ className: 'gateIco' + (shut ? ' shut' : ''), iconSize: [14, 14] }),
            keyboard: false,
            title: 'Gate',
          }).bindPopup(
            `<div class="lp"><b>Gate${shut ? ': private or locked' : ''}</b><small>${esc([g.t.access && 'access: ' + g.t.access, g.t.locked === 'yes' && 'locked', g.t.name].filter(Boolean).join(' · ') || 'No access details recorded')}</small><small>From OpenStreetMap. Gates on public roads can be seasonal closures; a gate marked private means stop unless you have permission.</small></div>`,
          ),
        );
      }
      layerGates.addTo(map);
    } else map.removeLayer(layerGates);
    sync3d();
    legendRoads();
  }
  let roadDrawT = 0;
  const scheduleRoadDraw = () => {
    clearTimeout(roadDrawT);
    roadDrawT = setTimeout(drawRoads, 120);
  };
  function legendRoads() {
    const el = $('#roadLegend');
    if (!el) return;
    if (!layOn('roads')) {
      el.style.display = 'none';
      return;
    }
    if (map.getZoom() < ROADZ) {
      el.style.display = 'none';
      return;
    }
    el.style.display = 'block';
    el.onclick = () => {
      S.keyOpen = !S.keyOpen;
      legendRoads();
    };
    if (!S.keyOpen) {
      el.innerHTML = `<button class="keyBtn" aria-expanded="false"><i class="rl" style="background:${RCAT.pub.c}"></i><i class="rl" style="background:${RCAT.lim.c}"></i><i class="rl" style="background:${RCAT.pvt.c}"></i> Road colors</button>`;
      return;
    }
    const down = ['cdot', 'wydot', 'mvum', 'blm'].filter(s => RD.fail[s]);
    el.innerHTML = `<span><i class="rl" style="background:${RCAT.pub.c}"></i>Public road</span><span><i class="rl" style="background:${RCAT.lim.c}"></i>Closed now / limited</span><span><i class="rl dash" style="color:${RCAT.pvt.c}"></i>Private</span><span><i class="rl dot" style="color:${RCAT.unk.c}"></i>No public record</span>${RD.busy ? '<span class="rl-hint">loading roads…</span>' : ''}${down.length ? `<span class="rl-hint" style="color:#b42318">Some road records didn't load (${down.map(s => ({ cdot: 'county/state', wydot: 'state highway', mvum: 'Forest Service', blm: 'BLM' })[s]).join(', ')})</span>` : ''}`;
  }
  let roadMoveT = 0;
  async function refreshRoads() {
    if (!roadsOn()) {
      drawRoads();
      return;
    }
    const c = map.getCenter(),
      b = map.getBounds();
    if (RD.feats.size > 25000) {
      const keep = b.pad(1);
      for (const [k, f] of RD.feats) if (!bbHit(f.bb, keep)) RD.feats.delete(k);
      RD.cells.clear();
      RD.osmCells.clear();
    }
    let cells = cellsIn(b.getSouth(), b.getWest(), b.getNorth(), b.getEast());
    // big screens: load the 16 cells nearest the center first; the rest load as you pan
    cells = cells
      .sort(
        (p, q) =>
          Math.hypot((p[0] + 0.5) * RCELL - c.lat, (p[1] + 0.5) * RCELL - c.lng) -
          Math.hypot((q[0] + 0.5) * RCELL - c.lat, (q[1] + 0.5) * RCELL - c.lng),
      )
      .slice(0, 16);
    const jobs = cells.map(loadRoadCell);
    if (map.getZoom() >= OSMZ) cells.forEach(x => jobs.push(loadOsmCell(x)));
    drawRoads();
    RD.busy++;
    legendRoads();
    jobs.forEach(p => p.then(scheduleRoadDraw, scheduleRoadDraw));
    await Promise.allSettled(jobs);
    RD.busy--;
    drawRoads();
  }
  map.on('moveend', () => {
    clearTimeout(roadMoveT);
    roadMoveT = setTimeout(refreshRoads, 250);
  });

  // ---- what's at a tapped spot: the nearest road (if any) and who owns the land
  async function roadAt(p) {
    const z = map.getZoom(),
      mpp = (40075016.686 * Math.cos((p[0] * Math.PI) / 180)) / 2 ** (z + 8),
      tol = Math.min(120, Math.max(15, 16 * mpp));
    const dl = tol / M_LAT,
      dg = tol / mLon(p[0]);
    const cells = cellsIn(p[0] - dl, p[1] - dg, p[0] + dl, p[1] + dg);
    const jobs = cells.map(loadRoadCell).concat(z >= 12 ? cells.map(loadOsmCell) : []);
    await Promise.race([Promise.allSettled(jobs), new Promise(r => setTimeout(r, 14000))]);
    const cand = [];
    for (const f of RD.feats.values()) {
      if (p[0] < f.bb[0] - dl || p[0] > f.bb[2] + dl || p[1] < f.bb[1] - dg || p[1] > f.bb[3] + dg) continue;
      let d = Infinity;
      for (const l of f.lines) d = Math.min(d, lineDist(p, l).d);
      if (d <= tol) cand.push({ f, d });
    }
    const failed = ['cdot', 'wydot', 'mvum', 'blm'].filter(s => RD.fail[s]);
    if (!cand.length) return { none: true, tol, failed };
    cand.sort((a, b) => a.d - b.d);
    let pick = cand[0];
    // a USGS or OSM line drawn over an official road is the same road: report the official record
    if (!isAuth(pick.f)) {
      const a = cand.find(c => isAuth(c.f));
      if (a && a.d - pick.d < 25) pick = a;
    }
    if (pick.f.src === 'tnm') {
      const o = cand.find(c => c.f.src === 'osm');
      if (o && o.d - pick.d < 25) pick = o;
    }
    const conflict =
      isAuth(pick.f) &&
      pick.f.cat === 'pub' &&
      cand.some(c => c.f.src === 'osm' && c.f.cat === 'pvt' && Math.abs(c.d - pick.d) < 25);
    return { f: pick.f, d: pick.d, conflict, failed };
  }
  const PADQ =
    'https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/PADUS_Public_Access/FeatureServer/0';
  const SMAQ = 'https://gis.blm.gov/arcgis/rest/services/lands/BLM_Natl_SMA_LimitedScale/MapServer/1';
  const WGQ = 'https://services6.arcgis.com/cWzdqIyxbijuhPLw/ArcGIS/rest/services/';
  const AGENCY = {
    BLM: 'Bureau of Land Management',
    USFS: 'US Forest Service',
    NPS: 'National Park Service',
    FWS: 'US Fish and Wildlife Service',
    BOR: 'Bureau of Reclamation',
    LG: 'Local government',
    BIA: 'Tribal or Bureau of Indian Affairs land',
    DOD: 'Department of Defense',
  };
  const ptQ = (url, p, fields) =>
    fetchJSON(
      `${url}/query?geometry=${p[1]},${p[0]}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=${fields}&returnGeometry=false&f=json`,
      { timeout: 12000 },
    )
      .then(d => {
        if (d.error) throw new Error('query');
        return (d.features || []).map(f => f.attributes);
      })
      .catch(() => null);
  const NADA = Promise.resolve([]);
  async function landAtX(p, st) {
    const C = SC[st],
      wyo = st === 'WY';
    const [paa, wif, sma, pad] = await Promise.all([
      wyo
        ? ptQ(WGQ + 'PublicAccessAreaBoundaries/FeatureServer/0', p, 'PAA_Name')
        : loadPaaPts(st).then(a => a.filter(x => inPoly(p, x.g)).map(x => ({ x }))),
      wyo ? ptQ(WGQ + 'WalkInFishingBoundaries/FeatureServer/0', p, 'WaterName,Type') : NADA,
      ptQ(SMAQ, p, 'ADMIN_AGENCY_CODE,ADMIN_UNIT_NAME'),
      ptQ(PADQ, p, 'Unit_Nm,MngNm_Desc,Pub_Access,Category'),
    ]);
    const items = [];
    for (const a of paa || [])
      items.push(
        wyo
          ? {
              name: a.PAA_Name,
              sub: 'WGFD public access area',
              note: 'Open to anglers under the posted rules.',
              url: 'https://wgfd.wyo.gov/public-access',
              pub: true,
            }
          : {
              name: a.x.n,
              sub: a.x.m || C.ag + ' access',
              note: a.x.nt || 'Open to anglers under the posted rules.',
              url: a.x.u || '',
              pub: true,
            },
      );
    for (const a of wif || [])
      items.push({
        name: (a.WaterName || 'Walk-in fishing') + ' walk-in fishing area',
        sub: 'Private land leased by WGFD for fishing',
        note: 'Foot access for fishing in season. Read the signs for dates and limits.',
        url: 'https://wgfd.wyo.gov/public-access',
        pub: true,
      });
    let tribal = false;
    for (const a of sma || []) {
      const c = a.ADMIN_AGENCY_CODE,
        n = c === 'ST' ? 'State of ' + C.n : AGENCY[c];
      if (!n || c === 'DOD') continue;
      if (c === 'BIA') {
        const t = C.tribe(p);
        tribal = true;
        items.push({ name: 'Reservation land', sub: t.n || n, note: t.note, url: t.url || '', pub: false });
        continue;
      }
      items.push({
        name:
          { USFS: 'National forest', NPS: 'National park land', FWS: 'National wildlife refuge' }[c] ||
          n + ' land',
        sub: n,
        note: c === 'ST' ? C.trust : c === 'NPS' ? 'Park rules, seasons and permits apply.' : '',
        pub: true,
      });
    }
    for (const a of pad || [])
      if (!items.some(x => x.pub) && !tribal && a.Pub_Access !== 'UK')
        items.push({
          name: a.Unit_Nm,
          sub: [
            a.MngNm_Desc,
            { OA: 'open access', RA: 'restricted access', XA: 'closed to the public' }[a.Pub_Access],
          ]
            .filter(Boolean)
            .join(' · '),
          pub: a.Pub_Access === 'OA',
        });
    return {
      items,
      offline: [wyo ? paa : null, wyo ? wif : null, sma, pad].every(x => x === null),
      partial: sma === null,
    };
  }
  const paaPts = {};
  const loadPaaPts = st =>
    paaPts[st] ||
    (paaPts[st] = fetchJSON(`data/${st.toLowerCase()}/paa.json`).catch(() => {
      paaPts[st] = null;
      return [];
    }));
  async function landAt(p) {
    const st = stAt(p);
    if (st !== 'CO') return landAtX(p, st);
    const pt = `${p[1]},${p[0]}`;
    const q = (url, fields) =>
      fetchJSON(
        `${url}/query?geometry=${pt}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=${fields}&returnGeometry=false&f=json`,
        { timeout: 12000 },
      )
        .then(d => d.features || [])
        .catch(() => null);
    const [comap, cpw] = await Promise.all([
      q(NDIS + 'LandAccess2025/MapServer/5', 'NAME,MANAGER_DETAIL,MGMT_DESCRIPTION,PUBLIC_ACCESS'),
      q(NDIS + 'LandAccess2025/MapServer/0', 'PropName,PropType,CPW_URL'),
    ]);
    const items = [];
    for (const f of cpw || []) {
      const a = f.attributes,
        t = a.PropType || '';
      const note =
        t === 'STL'
          ? 'State Trust Land leased by CPW: closed to the public Mar 1 to Aug 31 unless the property is posted otherwise (some are open year-round for fishing). Check the rules.'
          : t === 'SFU'
            ? 'State fish hatchery property: follow posted rules; parts may be closed to fishing.'
            : '';
      items.push({
        name: a.PropName,
        sub:
          'CPW ' +
          ({ STL: 'State Trust Land', SWA: 'State Wildlife Area', SP: 'State Park', SFU: 'State Fish Unit' }[
            t
          ] || t),
        url: /^https:/.test(a.CPW_URL || '') ? a.CPW_URL : '',
        note,
        pub: t !== 'STL' || inRange('09-01', '02-29'),
      });
    }
    for (const f of comap || []) {
      const a = f.attributes;
      items.push({
        name: a.NAME || a.MANAGER_DETAIL,
        sub: [a.MANAGER_DETAIL, a.MGMT_DESCRIPTION].filter(Boolean).join(' · '),
        note: a.PUBLIC_ACCESS === 'Seasonal' ? 'Public access is seasonal here.' : '',
        pub: true,
      });
    }
    let offline = comap === null && cpw === null;
    if (offline) {
      const pad = await fetchJSON(
        `https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/PADUS_Public_Access/FeatureServer/0/query?geometry=${pt}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=Unit_Nm,MngNm_Desc,Pub_Access,Category&returnGeometry=false&f=json`,
      )
        .then(d => d.features || [])
        .catch(() => null);
      if (pad !== null) {
        offline = false;
        for (const f of pad) {
          const a = f.attributes;
          items.push({
            name: a.Unit_Nm,
            sub: [
              a.MngNm_Desc,
              {
                OA: 'open access',
                RA: 'restricted access',
                XA: 'closed to the public',
                UK: 'access unknown',
              }[a.Pub_Access],
            ]
              .filter(Boolean)
              .join(' · '),
            pub: a.Pub_Access === 'OA',
          });
        }
      }
    }
    return { items, offline };
  }
  function tapAdvice(road, land, st) {
    const pubLand = land.items.some(x => x.pub),
      cat = road && road.f ? road.f.cat : null;
    if (cat === 'pvt')
      return pubLand
        ? "Marked as a private road, but the land here is public. Don't drive it without permission; you can still walk the public land beside it. Watch for where the public land ends."
        : "Private road: don't drive or walk it without the owner's permission, even if the gate is open.";
    if (cat === 'perm')
      return 'The owner allows use for now. Stay on the road, respect closures and leave gates as you find them.';
    if (cat === 'unk')
      return pubLand
        ? "This track isn't a public road on record, but it's on public land, so you can usually walk it. Don't drive past closure signs or gates."
        : "This road isn't on any public road record and the land around it is private. Treat it as private unless it's signed as a public road.";
    if (cat === 'fsx' || cat === 'lim')
      return pubLand
        ? "Don't drive past the closure, but you can walk in from here on public land."
        : "Closed or limited road on private land: don't use it without permission.";
    if (cat === 'pub' && !pubLand && st !== 'CO' && SC[st].bridge) return SC[st].bridge;
    if (cat === 'pub')
      return pubLand
        ? "Public road through public land: park where it's legal and walk to the water."
        : "The road is public but the land beside it is private. Stay on the road; don't cross fences or walk the bank. At a bridge only the road right-of-way is public, and its edges aren't marked, so don't wade up or downstream from it.";
    return pubLand
      ? 'Public land: you can walk and fish here, as long as this public land reaches the water.'
      : st !== 'CO'
        ? 'Treat as private. ' + SC[st].access
        : "Treat as private. In Colorado the landowner owns the streambed: don't wade, anchor or stand on it without permission.";
  }
  function tapHtml(p, road, land) {
    let h = '<div class="lp">';
    if (road && road.f) {
      const f = road.f,
        c = RCAT[f.cat];
      h += `<div class="rhead"><i style="background:${c.c}"></i>${esc(c.l)}</div><b>${esc(f.name)}</b><small>${esc(f.sub)}</small>${f.note ? `<small class="rnote">${esc(f.note)}</small>` : ''}`;
      if (road.conflict)
        h +=
          '<small class="rnote">OpenStreetMap marks part of this as private, but the official record lists it as public. Posted signs win.</small>';
      h += `<small class="srcl">Road record: ${esc(f.how)}</small>`;
    } else if (road && road.none)
      h += `<small>No road on record within ${Math.round((road.tol * 3.281) / 10) * 10} ft of this spot.${road.failed.length ? " (Some road records didn't load.)" : ''}</small>`;
    h += '<div class="rsep"></div>';
    if (land.offline)
      h +=
        "<small>Couldn't reach the land-ownership services (offline?). Turn on the public-land layer while you have signal.</small>";
    else if (land.items.length) {
      const open = land.items.some(x => x.pub);
      h +=
        `<div class="rhead"><i style="background:${open ? '#2e8b57' : '#d97706'}"></i>${open ? 'Public land here' : land.items.some(x => x.name === 'Reservation land') ? 'Reservation land: permit needed' : 'Public land, but closed to the public right now'}</div>` +
        land.items
          .map(
            x =>
              `<div><b style="display:inline">${esc(x.name)}</b><small>${esc(x.sub)}${x.url ? ` · <a href="${esc(x.url)}" target="_blank" rel="noopener">rules</a>` : ''}</small>${x.note ? `<small class="rnote">${esc(x.note)}</small>` : ''}</div>`,
          )
          .join('');
    } else
      h +=
        '<div class="rhead"><i style="background:#dc2626"></i>No public land on record here</div>' +
        (land.partial
          ? "<small>The federal land record didn't load, so this may be incomplete.</small>"
          : '');
    if (!land.offline) h += `<p class="advice">${esc(tapAdvice(road, land, stAt(p)))}</p>`;
    return (
      h +
      `<div class="links">${navLinks(p)}</div>${pinBtn(p)}<small>Road records: ${stAt(p) === 'CO' ? 'CDOT, ' : SC[stAt(p)].dot}USFS, BLM, USGS, OpenStreetMap. Land: ${stAt(p) === 'CO' ? 'COMaP, CPW' : SC[stAt(p)].ag + ', BLM'}, PAD-US. Both can lag or be off at the edges; posted signs win.</small></div>`
    );
  }

  // ---- "Ways in": where an open public road reaches public land along a water's public stretches
  const WIV = 4,
    WI = {};
  const identLandX = (p, st) =>
    rqLand(async () => {
      const l = await landAtX(p, st);
      if (l.offline || (l.partial && !l.items.length)) throw new Error('offline');
      return l.items.filter(x => x.pub).map(x => x.name);
    });
  const identLand = p =>
    stAt(p) !== 'CO'
      ? identLandX(p, stAt(p))
      : rqLand(() =>
          fetchJSON(
            `${NDIS}LandAccess2025/MapServer/identify?geometry=${p[1]},${p[0]}&geometryType=esriGeometryPoint&sr=4326&layers=all:0,5&tolerance=3&mapExtent=${p[1] - 0.01},${p[0] - 0.01},${p[1] + 0.01},${p[0] + 0.01}&imageDisplay=400,400,96&returnGeometry=false&f=json`,
            { timeout: 15000 },
          ).then(d =>
            (d.results || [])
              .filter(
                x =>
                  x.layerId !== 0 ||
                  (x.attributes.PropType || x.attributes['Property Type']) !== 'STL' ||
                  inRange('09-01', '02-29'),
              )
              .map(x => x.attributes.PropName || x.attributes.NAME || x.value)
              .filter(Boolean),
          ),
        );
  async function waysIn(w) {
    const st = w.pub.filter(s => s.c && s.c.length > 1).map(s => ({ s, line: s.c, bb: bbOf([s.c]) }));
    if (!st.length) return [];
    const geom = JSON.stringify({
      paths: st.map(x => simplifyLine(x.line, 0.0002).map(([y, x2]) => [x2, y])),
      spatialReference: { wkid: 4326 },
    });
    const post = (url, fields, where = '1=1') =>
      fetch(url + '/query', {
        method: 'POST',
        body: new URLSearchParams({
          where,
          geometry: geom,
          geometryType: 'esriGeometryPolyline',
          inSR: '4326',
          distance: '700',
          units: 'esriSRUnit_Meter',
          spatialRel: 'esriSpatialRelIntersects',
          outFields: fields,
          returnGeometry: 'true',
          outSR: '4326',
          geometryPrecision: '5',
          maxAllowableOffset: '0.00002',
          f: 'json',
        }),
      })
        .then(r => r.json())
        .then(d => {
          if (d.error) throw new Error(d.error.message);
          return d.features || [];
        });
    const once = post,
      retry = (...a) => once(...a).catch(() => new Promise(r => setTimeout(r, 1500)).then(() => once(...a)));
    const wyTnm = l => [
      RSRC.tnm + l,
      TNMF,
      a => {
        const r = tnmRoad(a, l, stOf(w));
        return r.cat === 'pub' ? r : null;
      },
      "interstate IS NOT NULL OR us_route IS NOT NULL OR state_route IS NOT NULL OR county_route IS NOT NULL OR UPPER(name) LIKE '%COUNTY%' OR UPPER(name) LIKE 'CO %' OR UPPER(name) LIKE 'CR %'",
    ];
    const Q = isX(w)
      ? [
          ...(stOf(w) === 'WY' ? [[RSRC.wydot, 'OBJECTID,ROUTE,LABEL', wyHwy]] : [wyTnm(29), wyTnm(30)]),
          [RSRC.mvum, MVUMF, mvumRoad, MVUMW],
          [RSRC.blm + '0', BLMF, a => blmRoad(a, 0)],
          wyTnm(32),
          wyTnm(31),
        ]
      : [
          [RSRC.cdot + '7', 'OBJECTID,ROUTE,ROUTESIGN', cdotHwy],
          [RSRC.cdot + '17', CDOTF, a => cdotRoad(a, 17)],
          [RSRC.cdot + '14', CDOTF, a => cdotRoad(a, 14)],
          [RSRC.mvum, MVUMF, mvumRoad, MVUMW],
          [RSRC.blm + '0', BLMF, a => blmRoad(a, 0)],
        ];
    const rs = await Promise.allSettled(
      Q.map(([u, f, cls, wh]) =>
        retry(u, f, wh).then(fs =>
          fs
            .map(x => {
              const r = cls(x.attributes);
              if (r) r.lines = pathsOf(x.geometry);
              return r;
            })
            .filter(r => r && r.lines.length && (r.cat === 'pub' || r.cat === 'lim')),
        ),
      ),
    );
    const roads = rs.flatMap(r => (r.status === 'fulfilled' ? r.value : []));
    // a road source that failed can't be read as "no road here"
    if (rs.every(r => r.status === 'rejected') || (!roads.length && rs.some(r => r.status === 'rejected')))
      throw new Error('offline');
    const pad = 0.0085,
      cands = [];
    for (const r of roads)
      for (const l of r.lines) {
        const pts = densify(l, 30);
        for (const x of st) {
          // a few spread-out spots per road and stretch, so a spot that turns out to be on private ground has a fallback
          const near = [];
          for (const p of pts) {
            if (
              p[0] < x.bb[0] - pad ||
              p[0] > x.bb[2] + pad ||
              p[1] < x.bb[1] - pad * 1.3 ||
              p[1] > x.bb[3] + pad * 1.3
            )
              continue;
            const q = lineDist(p, x.line);
            if (q.d <= 700) near.push({ d: q.d, at: p, to: q.q });
          }
          near.sort((m, n) => m.d - n.d);
          const keep = [];
          for (const n of near) {
            if (keep.some(k => mDist(k.at, n.at) < 150)) continue;
            keep.push(n);
            if (keep.length >= 6) break;
          }
          for (const n of keep) cands.push({ r, x, ...n });
        }
      }
    // open roads and short walks first; one spot per road every mile or so
    cands.sort((a, b) => a.d + (a.r.cat === 'lim' ? 150 : 0) - (b.d + (b.r.cat === 'lim' ? 150 : 0)));
    const clash = (c, list) =>
      list.some(o => mDist(o.at, c.at) < 350 || (o.r.name === c.r.name && mDist(o.at, c.at) < 1500));
    // the road point and the ground between it and the water have to be public, or it isn't a legal way in
    const check = async c => {
      try {
        const mid = [(c.at[0] + c.to[0]) / 2, (c.at[1] + c.to[1]) / 2];
        const [a, m] = await Promise.all([identLand(c.at), identLand(mid)]);
        // right beside the water, public ground halfway is enough (public-land lines often stop short of the road right-of-way)
        const ok =
          a.length > 0
            ? c.d <= 45 || m.length > 0 || ['PAD-US', 'BLM'].includes(c.x.s.src)
            : c.d <= 45 && m.length > 0;
        return { ...c, land: a[0] || m[0] || c.x.s.name, ok };
      } catch (e) {
        return { ...c, land: c.x.s.name, ok: null };
      }
    };
    const checked = [],
      done = new Set(),
      bad = [];
    while (checked.length < 8 && done.size < 32) {
      const batch = [];
      for (const c of cands) {
        if (batch.length >= 6) break;
        if (done.has(c) || clash(c, checked) || clash(c, batch) || bad.some(o => mDist(o.at, c.at) < 100))
          continue;
        batch.push(c);
      }
      if (!batch.length) break;
      batch.forEach(c => done.add(c));
      for (const c of await Promise.all(batch.map(check))) {
        if (c.ok === false) bad.push(c);
        else if (!clash(c, checked)) checked.push(c);
      }
    }
    return checked
      .filter(c => c.ok !== false)
      .sort((a, b) => (a.r.cat === 'pub' ? 0 : 1) - (b.r.cat === 'pub' ? 0 : 1) || a.d - b.d)
      .slice(0, 8)
      .map(c => ({
        name: c.r.name,
        sub: c.r.sub,
        cat: c.r.cat,
        note: c.r.note,
        how: c.r.how,
        d: Math.round(c.d),
        at: c.at.map(v => +v.toFixed(5)),
        to: c.to.map(v => +v.toFixed(5)),
        land: c.land,
        stretch: c.x.s.name,
        unverified: c.ok === null,
      }));
  }
  const walkTxt = x =>
    x.d <= 45
      ? `The road runs right along public water (${x.stretch}).`
      : `About ${fmtDistUS(x.d)} walk across ${x.land} to public water (${x.stretch}).`;
  function waysHtml(w, items) {
    if (!w.pub.length)
      return '<p class="sub">There is no mapped public land along this water, so no public walk-in from a road is on record. Look for access points below or ask a local shop.</p>';
    if (!items.length)
      return '<div class="card">No open public road reaches the public land along this water in the road records (within about 0.4 mi). Access may be by trail, by boat, through an access point listed below, or the public land may be cut off by private land.</div>';
    // one card row per road, with each spot where it reaches public water
    const groups = [];
    items.forEach((x, i) => {
      let g = groups.find(g => g.name === x.name && g.cat === x.cat);
      if (!g) groups.push((g = { name: x.name, cat: x.cat, note: x.note, spots: [] }));
      g.spots.push([x, i]);
    });
    return `<div class="card">${groups
      .map(
        g => `<div class="wayRoad"><b>${esc(g.name)}</b> <span class="rtag" style="background:${RCAT[g.cat].c}">${g.cat === 'pub' ? 'Open' : 'Closed or limited now'}</span>${g.cat !== 'pub' ? `<br><small class="sub">${esc(g.note)}</small>` : ''}
    ${g.spots.map(([x, i], k) => `<div class="seg"><span><small class="sub">${g.spots.length > 1 ? `<b>Spot ${k + 1}:</b> ` : ''}${esc(walkTxt(x))}${x.unverified ? ' Land in between not verified.' : ''}</small></span><button class="btn" data-way="${i}">Show</button></div><div class="links" style="margin:-2px 0 8px">${navLinks(x.at)}</div>`).join('')}</div>`,
      )
      .join('')}</div>
  <p class="src">Open public roads: ${isX(w) ? (stOf(w) === 'WY' ? 'WYDOT highways' : 'highways') + ', county roads named by USGS' : 'CDOT state &amp; county road inventory'}, USFS Motor Vehicle Use Map and BLM. The walk is a straight line from the road to the nearest public water, checked for public land at the road and halfway; look at the green shading in between and expect steep banks in canyons.</p>`;
  }
  const layerWay = L.layerGroup().addTo(map);
  function showWay(x) {
    layerWay.clearLayers();
    layerWay.addLayer(
      L.polyline([x.at, x.to], {
        color: '#111',
        weight: 3,
        dashArray: '2 7',
        lineCap: 'round',
        interactive: false,
      }),
    );
    layerWay.addLayer(
      L.circleMarker(x.at, {
        radius: 9,
        color: '#fff',
        weight: 3,
        fillColor: RCAT[x.cat].c,
        fillOpacity: 1,
      }).bindTooltip(esc(x.name), { permanent: true, direction: 'top', offset: [0, -8] }),
    );
    layerWay.addLayer(
      L.circleMarker(x.to, {
        radius: 6,
        color: '#fff',
        weight: 2,
        fillColor: '#1d6fa5',
        fillOpacity: 1,
        interactive: false,
      }),
    );
    map.fitBounds(L.latLngBounds([x.at, x.to]).pad(1.2), {
      maxZoom: 16,
      paddingTopLeft: innerWidth >= 900 ? [430, 80] : [10, 120],
      paddingBottomRight: innerWidth >= 900 ? [20, 20] : [10, 90],
    });
    if (innerWidth < 900) setPanel('min');
  }
  function fillWaysIn(w) {
    const box = $('#waysIn');
    if (!box || !w) return;
    const bind = (b, items) =>
      b.querySelectorAll('[data-way]').forEach(btn => (btn.onclick = () => showWay(items[+btn.dataset.way])));
    const show = items => {
      const b = $('#waysIn');
      if (b && S.sel === w.id) {
        b.innerHTML = waysHtml(w, items);
        bind(b, items);
      }
    };
    const c = LS.get('wi.' + w.id, null);
    if (c && c.v === WIV && Date.now() - c.t < 21 * 864e5) return show(c.items);
    if (!w.pub.length) return show([]);
    box.innerHTML = '<p class="sub">Checking which public roads reach the public water…</p>';
    (
      WI[w.id] ||
      (WI[w.id] = waysIn(w).then(items => {
        LS.set('wi.' + w.id, { v: WIV, t: Date.now(), items });
        return items;
      }))
    ).then(show, () => {
      delete WI[w.id];
      const b = $('#waysIn');
      if (b && S.sel === w.id)
        b.innerHTML =
          '<p class="sub">Couldn\'t reach the road records right now (offline?). Open this tab again when you have signal.</p>';
    });
  }

  /* ------------------------------------------------------------------ road + land check on map tap */
  map.on('click', e => tapCheck(e.latlng));
  // tapping the open water's own line checks that spot too (the first tap on a water opens it)
  async function tapCheck(ll) {
    if (!deep()) return;
    const tr = trailAt(ll);
    if (tr) return openTrail(tr, false);
    if (S.trail) closeTrail(true);
    if (map.getZoom() < 11) {
      if (map.getZoom() >= 8) toast('Zoom in further, then tap a road or a spot to check who owns it');
      return;
    }
    const p = [ll.lat, ll.lng];
    const pop = L.popup({ maxWidth: 290, autoPanPaddingTopLeft: [10, 194] })
      .setLatLng(ll)
      .setContent('<small>Checking the road and the land here…</small>')
      .openOn(map);
    let wh = '',
      rl = null;
    const put = () => {
      if (map.hasLayer(pop) && (wh || rl))
        pop.setContent(`${wh}${rl || '<small>Checking the road and the land here…</small>'}`);
    };
    await Promise.all([
      waterAt(ll)
        .then(waterHtml)
        .then(h => {
          wh = h ? `<div class="lp">${h}</div>` : '';
          put();
        })
        .catch(() => {}),
      Promise.all([roadAt(p).catch(() => null), landAt(p)]).then(([road, land]) => {
        rl = tapHtml(p, road, land);
        put();
      }),
    ]);
  }

  /* ------------------------------------------------------------------ filters, list */
  // waters with a 3D view (data/3d/<id>.json, built by _build/build3d.py)
  const HAS3D = new Set(['elevenmile-canyon']);
  const REGIONS = [
    'South Platte & Front Range',
    'Central Mountains',
    'Gunnison & Southwest',
    'Grand Valley & Western Slope',
    'North & Northwest',
    'Eastern Plains & Southeast',
  ];
  const CHIPS = [
    ['all', 'All waters'],
    ['now', 'Fishing well now'],
    ['fav', 'Saved'],
    ['rivers', 'Rivers'],
    ['lakes', 'Lakes'],
    ['stock', 'Recently stocked'],
    ['alpine', 'Alpine lakes'],
    ['gm', 'Gold Medal & Blue Ribbon'],
    ['tail', 'Tailwaters'],
  ];
  const regionsNow = () => (S.st === 'CO' ? REGIONS : S.st === 'all' ? [] : SC[S.st].regions);
  // what to show for the state picked
  const chipsNow = () =>
    CHIPS.filter(
      ([k]) =>
        !(k === 'stock' && S.st !== 'all' && S.st !== 'CO' && !SC[S.st].stocked) &&
        !(k === 'gm' && S.st !== 'all' && S.st !== 'CO' && !SC[S.st].gmChip),
    ).map(([k, l]) => [
      k,
      k === 'gm' ? (S.st === 'CO' ? 'Gold Medal' : S.st === 'all' ? l : SC[S.st].gmChip) : l,
    ]);
  function setState(st, fit = true) {
    S.st = st;
    LS.set('state', st);
    if (!chipsNow().some(c => c[0] === S.filter)) S.filter = 'all';
    if (!regionsNow().includes(S.reg)) S.reg = '';
    S.showN = 80;
    closeTrail();
    S.sel = null;
    history.replaceState(null, '', location.pathname);
    closeFish();
    buildChips();
    drawWaters();
    renderPanel();
    setPanel(S.mode === 'explore' && innerWidth < 900 ? 'min' : 'mid');
    applyLayers();
    if (fit) S.mode === 'today' && S.me ? fitToday() : fitState();
  }
  const isNow = w =>
    w.isLake
      ? w.c.code === 'good' ||
        (w.c.code === 'open' && ['spring', 'fall'].includes(w.season) && w.rating >= 4 && w.score >= 70)
      : ['prime', 'lowok', 'good'].includes(w.c.code) && w.score >= 65;
  /* ---- fish filter: a group, one species and a size, on top of whatever other filter is on */
  const FGROUP = {
    trout: [
      'Trout, salmon & char',
      'brown rainbow cutthroat snake cutbow brook tiger splake laker char kokanee golden bull steelhead chinook coho grayling trout',
    ],
    bass: [
      'Bass & panfish',
      'largemouth smallmouth rockbass whitebass wiper striper bluegill greensunfish pumpkinseed redear crappie',
    ],
    cat: ['Catfish', 'channelcat bluecat bullhead stonecat'],
    pike: ['Walleye, perch & pike', 'walleye saugeye sauger perch pike tigermuskie'],
  };
  const FSET = Object.fromEntries(Object.entries(FGROUP).map(([k, v]) => [k, new Set(v[1].split(' '))]));
  // common names on agency lists -> species keys
  const FNAME = [
    [/steelhead/, 'steelhead'],
    [/snake river cutt/, 'snake'],
    [/cutthroat/, 'cutthroat'],
    [/cutbow/, 'cutbow'],
    [/redband|rainbow/, 'rainbow'],
    [/brown trout/, 'brown'],
    [/brook trout/, 'brook'],
    [/tiger trout/, 'tiger'],
    [/splake/, 'splake'],
    [/lake trout/, 'laker'],
    [/arctic char/, 'char'],
    [/golden trout/, 'golden'],
    [/kokanee/, 'kokanee'],
    [/chinook/, 'chinook'],
    [/coho/, 'coho'],
    [/bull trout/, 'bull'],
    [/grayling/, 'grayling'],
    [/lake whitefish/, 'lakewhite'],
    [/whitefish/, 'whitefish'],
    [/tiger musk/, 'tigermuskie'],
    [/pike$|northern pike/, 'pike'],
    [/walleye/, 'walleye'],
    [/saugeye/, 'saugeye'],
    [/sauger/, 'sauger'],
    [/perch/, 'perch'],
    [/smallmouth/, 'smallmouth'],
    [/largemouth/, 'largemouth'],
    [/green sunfish/, 'greensunfish'],
    [/pumpkin/, 'pumpkinseed'],
    [/redear/, 'redear'],
    [/bluegill/, 'bluegill'],
    [/crappie/, 'crappie'],
    [/channel cat/, 'channelcat'],
    [/blue cat/, 'bluecat'],
    [/bullhead/, 'bullhead'],
    [/carp/, 'carp'],
    [/wiper/, 'wiper'],
    [/white bass/, 'whitebass'],
    [/striped bass/, 'striper'],
    [/drum/, 'drum'],
    [/burbot|ling/, 'burbot'],
    [/white sturgeon/, 'whitesturgeon'],
    [/sturgeon/, 'sturgeon'],
    [/stonecat/, 'stonecat'],
    [/rock bass/, 'rockbass'],
    [/goldeye/, 'goldeye'],
    [/paddlefish/, 'paddlefish'],
    [/^trout/, 'trout'],
  ];
  const fkMemo = {},
    fkey = n => fkMemo[n] ?? (fkMemo[n] = (FNAME.find(([r]) => r.test(n.toLowerCase())) || [0, ''])[1]);
  const bigOf = (book, k, kind) => {
    const z = book && book.sp[k] && book.sp[k].sz;
    const v = z && (z[kind] || z.lake || z.river);
    return v ? v[2] : 0;
  };
  const smallFish = (names, st, kind) => {
    const book = fishBook({ state: st === 'CO' ? undefined : st });
    return names.map(n => {
      const k = fkey(n);
      return { k, n: n.replace(/ \((rare|release)\)/g, ''), big: bigOf(book, k, kind) };
    });
  };
  function fishOf(w) {
    if (w._fo) return w._fo;
    const F = fishBook(w),
      d = F && F.w && F.w[w.id];
    const o = d
      ? d.f.map(([k, m, sub]) => ({ k, n: sub || (F.sp[k] || {}).n || k, big: bigOf(F, k, d.k) }))
      : smallFish(
          (w.isLake ? w.sp : w.species) || [],
          stOf(w),
          w.isLake ? (w.kind === 'alpine' ? 'alpine' : 'lake') : 'river',
        );
    if (F) w._fo = o;
    return o;
  }
  S.ff = { g: '', sp: '', min: 0 };
  const fishOn = () => !!(S.ff.g || S.ff.sp || S.ff.min);
  const fishMatch = x => {
    const f = S.ff;
    if (!x.k) return false;
    if (f.g && !FSET[f.g].has(x.k)) return false;
    if (f.sp) {
      const [k, n] = f.sp.split('|');
      if (n ? x.n !== n : !(x.k === k || (k === 'cutthroat' && x.k === 'snake'))) return false;
    }
    return !f.min || x.big >= f.min;
  };
  const fishHit = l => l.some(fishMatch);
  const fishText = () => {
    const f = S.ff;
    return [f.sp ? spLabel(f.sp) : f.g ? FGROUP[f.g][0] : 'Any fish', f.min ? f.min + ' in or bigger' : '']
      .filter(Boolean)
      .join(', ');
  };
  const SUBS = [
    'Westslope cutthroat',
    'Yellowstone cutthroat',
    'Snake River cutthroat',
    'Colorado River cutthroat',
    'Bear River cutthroat',
    'Bonneville cutthroat',
  ];
  const spLabel = v => {
    const [k, n] = v.split('|');
    return n || (k === 'cutthroat' ? 'Cutthroat trout' : allSp()[k] || k);
  };
  function allSp() {
    const o = {};
    for (const F of [S.fish, ...Object.values(S.fishBy)])
      for (const [k, v] of Object.entries((F && F.sp) || {})) if (v.n && !o[k]) o[k] = v.n;
    return o;
  }
  function setFish(f) {
    Object.assign(S.ff, f);
    S.showN = 80;
    S.sel = null;
    buildChips();
    filterSmall();
    drawWaters();
    renderPanel();
    drawFishSheet();
  }
  function drawFishSheet() {
    const el = $('#fishSheet');
    if (!el.classList.contains('open')) return;
    const names = allSp(),
      used = new Set(S.all.flatMap(w => fishOf(w).map(x => x.k))),
      f = S.ff,
      ks = Object.keys(names)
        .filter(k => used.has(k) && k !== 'snake')
        .sort((a, b) => names[a].localeCompare(names[b]));
    const opt = k =>
      `<option value="${k}" ${f.sp === k ? 'selected' : ''}>${esc(k === 'cutthroat' ? 'Cutthroat trout (any kind)' : names[k])}</option>` +
      (k === 'cutthroat'
        ? SUBS.map(n => {
            const v = (n[0] === 'S' ? 'snake' : 'cutthroat') + '|' + n;
            return `<option value="${v}" ${f.sp === v ? 'selected' : ''}>\u00a0\u00a0${n}</option>`;
          }).join('')
        : '');
    const grp = Object.entries(FGROUP).map(([g, [l]]) => [l, ks.filter(k => FSET[g].has(k))]),
      rest = ks.filter(k => !Object.values(FSET).some(x => x.has(k)));
    const regs = regionsNow();
    el.innerHTML = `<h3>Show</h3><div class="fbtns">${chipsNow()
      .map(([k, l]) => `<button data-k="${k}" aria-pressed="${S.filter === k}">${esc(l)}</button>`)
      .join('')}</div>
  ${regs.length ? `<h3>Area</h3><select id="fReg" aria-label="Area"><option value="">All of ${esc(STATES[S.st].n)}</option>${regs.map(x => `<option ${S.reg === x ? 'selected' : ''}>${esc(x)}</option>`).join('')}</select>` : ''}
  <h3>Kind of fish</h3><div class="fbtns">${[['', 'Any'], ...Object.entries(FGROUP).map(([k, v]) => [k, v[0]])].map(([k, l]) => `<button data-fg="${k}" aria-pressed="${f.g === k && !(f.sp && !k)}">${esc(l)}</button>`).join('')}</div>
  <h3>Species</h3><select id="fSp" aria-label="Species"><option value="">Any species</option>${[...grp, ['Other fish', rest]].map(([l, a]) => `<optgroup label="${esc(l)}">${a.map(opt).join('')}</optgroup>`).join('')}</select>
  <h3>Can grow to at least</h3><div class="fbtns">${[0, 12, 16, 18, 20, 24, 30, 40].map(n => `<button data-fm="${n}" aria-pressed="${f.min === n}">${n ? n + ' in' : 'Any size'}</button>`).join('')}</div>
  <p class="note">Size is what counts as a big one in that type of water. It's a guide, not a survey of each lake or river.</p>
  <div class="row fdone"><button class="btn primary" id="fShow">${filtered().length ? `Show ${filtered().length.toLocaleString()} waters` : 'No matches'}</button>${filterCount() ? '<button class="btn" id="fClear">Clear all</button>' : ''}</div>`;
    el.onclick = e => {
      const b = e.target.closest('button');
      if (!b) return;
      if (b.dataset.fg != null) setFish({ g: b.dataset.fg, sp: '' });
      else if (b.dataset.fm) setFish({ min: +b.dataset.fm });
      else if (b.dataset.k) {
        S.filter = b.dataset.k;
        setFish({});
      } else if (b.id === 'fClear') clearFilters();
      else if (b.id === 'fShow') {
        closeFish();
        setPanel('mid');
      }
    };
    if ($('#fReg'))
      $('#fReg').onchange = e => {
        S.reg = e.target.value;
        setFish({});
      };
    $('#fSp').onchange = e => setFish({ sp: e.target.value, g: '' });
  }
  const closeFish = () => {
    $('#fishSheet').classList.remove('open');
    const c = $('#fishChip');
    if (c) c.setAttribute('aria-expanded', 'false');
  };
  map.on('click', closeFish);
  function filtered() {
    if (S.mode === 'today') return todayPool();
    const f = S.filter;
    return S.all
      .filter(w => !S.reg || w.region === S.reg)
      .filter(w => !fishOn() || fishHit(fishOf(w)))
      .filter(w => S.st === 'all' || S.st === stOf(w))
      .filter(
        w =>
          f === 'all' ||
          (f === 'now' && isNow(w)) ||
          (f === 'gm' && (w.gm || w.rib === 'blue')) ||
          (f === 'tail' && !w.isLake && /tailwater/i.test(w.type)) ||
          (f === 'fav' && S.fav.has(w.id)) ||
          (f === 'rivers' && !w.isLake) ||
          (f === 'lakes' && w.isLake) ||
          (f === 'stock' && stockRecent(w)) ||
          (f === 'alpine' && w.isLake && w.kind === 'alpine'),
      );
  }
  const filterCount = () => (S.filter !== 'all') + !!S.reg + !!(S.ff.sp || S.ff.g) + !!S.ff.min;
  const clearFilters = () => {
    S.filter = 'all';
    S.reg = '';
    setFish({ g: '', sp: '', min: 0 });
  };
  function buildChips() {
    const n = filterCount(),
      chip = (k, l) =>
        `<button class="chip on" data-off="${k}" aria-label="Remove filter: ${esc(l)}">${esc(l)} <span aria-hidden="true">×</span></button>`;
    $('#chips').innerHTML =
      (S.stOpen
        ? `<div class="stseg" role="group" aria-label="State">${Object.entries(STATES)
            .map(
              ([k, v]) =>
                `<button data-st="${k}" aria-label="${v.n}" aria-pressed="${S.st === k}">${k === 'all' ? 'All' : k}</button>`,
            )
            .join('')}</div>`
        : `<button class="chip" id="stChip" aria-expanded="false" aria-label="Change state, now ${esc(STATES[S.st].n)}">${S.st === 'all' ? 'All states' : esc(STATES[S.st].n)} <span aria-hidden="true">▾</span></button>`) +
      (S.mode === 'today' || S.stOpen
        ? ''
        : `<button class="chip" id="fishChip" aria-expanded="${$('#fishSheet').classList.contains('open')}">Filters${n ? ` (${n})` : ''}</button>` +
          (S.filter !== 'all' ? chip('f', chipsNow().find(c => c[0] === S.filter)[1]) : '') +
          (S.reg ? chip('r', S.reg) : '') +
          (S.ff.sp || S.ff.g || S.ff.min ? chip('s', fishText()) : ''));
    $('#chips').onclick = e => {
      const g = e.target.closest('[data-st]');
      if (g) {
        S.stOpen = false;
        if (g.dataset.st === S.st) return buildChips();
        return setState(g.dataset.st);
      }
      const b = e.target.closest('.chip');
      if (!b) return;
      if (b.id === 'stChip') {
        S.stOpen = true;
        return buildChips();
      }
      if (b.id === 'fishChip') {
        $('#layers').classList.remove('open');
        $('#fishSheet').classList.toggle('open');
        return drawFishSheet();
      }
      if (b.dataset.off === 'f') S.filter = 'all';
      if (b.dataset.off === 'r') S.reg = '';
      setFish(b.dataset.off === 's' ? { g: '', sp: '', min: 0 } : {});
    };
  }
  function sorted(list) {
    const by = {
      best: (a, b) => b.score - a.score,
      near: (a, b) => (a.dist ?? 1e9) - (b.dist ?? 1e9),
      rating: (a, b) => b.rating - a.rating || b.score - a.score,
      name: (a, b) => a.name.localeCompare(b.name),
    }[S.sort];
    return list.slice().sort(by);
  }
  function stars(r) {
    const f = Math.floor(r),
      h = r - f >= 0.5;
    return '★'.repeat(f) + (h ? '½' : '');
  }
  /* ---- Today: what's worth fishing right now, and why */
  const shopGood = w => w.c.code === 'good' && w.rv,
    flowGood = w => w.c.code !== 'good' && isNow(w) && w.c.code !== 'lowok';
  const todayHit = w => shopGood(w) || flowGood(w),
    inSt = w => S.st === 'all' || S.st === stOf(w);
  const todayPool = () => S.all.filter(w => (inSt(w) && todayHit(w)) || (S.fav.has(w.id) && inSt(w)));
  const md = s => {
    const m = /^\d{4}-(\d\d)-(\d\d)/.exec(s || '');
    return m ? `${MON3[+m[1] - 1]} ${+m[2]}` : s || '';
  };
  const shopName = rv => rv.r.source.replace(/\s*\(via [^)]*\)|:.*$/g, '');
  const miles = w => (w.dist != null ? Math.round(w.dist * 0.621) : null);
  // one line on why it's listed: a dated shop report first, the flow second, and say so when it's only the flow
  function whyLine(w) {
    const rv = w.rv;
    if (rv && rv.v === 'good' && w.c.code === 'good')
      return `${shopName(rv)}, ${md(rv.r.date)}: fishing well`;
    const shop = rv ? `${shopName(rv)}, ${md(rv.r.date)}: ${VLABEL[rv.v]}` : '';
    if (w.c.code === 'prime') return `Flow is in the ideal range. ${shop || 'No recent shop report'}`;
    return shop ? `${w.c.label}. ${shop}` : w.c.label;
  }
  function tRow(w) {
    const f = w.f,
      q =
        !w.isLake && f && f.q != null
          ? `${f.typical ? '~' : ''}${fmtQ(f.q)}${f.est && !f.typical ? '*' : ''}<small>cfs</small>`
          : '';
    return `<button class="wrow t" data-id="${w.id}">${sym(w)}<span><b>${esc(w.name)}</b><span class="why">${esc(whyLine(w))}</span><small>${esc(stOf(w))} · ${esc(w.region)}${miles(w) != null ? ` · ${miles(w)} mi away` : ''}</small></span><span class="q">${q}</span></button>`;
  }
  // Picks what goes on the Today page and in what order.
  function todayLists() {
    const all = S.all.filter(inSt),
      mine = all.filter(w => S.fav.has(w.id)).sort((a, b) => b.score - a.score),
      hit = all.filter(w => todayHit(w) && !S.fav.has(w.id));
    // shop reports count most, then how good the water is; a long drive or an old report counts against it
    const val = w => w.score + (shopGood(w) ? 40 - w.rv.age * 0.5 : 0) - (miles(w) || 0) * 0.3,
      by = (a, b) => val(b) - val(a);
    const near = S.me ? hit.filter(w => miles(w) <= 150) : hit,
      riv = w => (w.isLake ? w.id : stOf(w) + w.name.split(/[:(]| (?:at|below|above|near) /)[0].trim()),
      seen = new Set(),
      best = (near.length ? near : hit)
        .slice()
        .sort(by)
        .filter(w => !seen.has(riv(w)) && seen.add(riv(w)))
        .slice(0, 3), // one stretch per river, so it's three real choices
      rest = hit.filter(w => !best.includes(w)).sort(by);
    return {
      mine,
      best,
      near: S.me && near.length > 0,
      shop: rest.filter(shopGood),
      flow: rest.filter(flowGood),
    };
  }
  // Turns those lists into the HTML you see on Today.
  function renderToday() {
    const T = todayLists(),
      d = now(),
      place = S.st === 'all' ? '' : ` in ${STATES[S.st].n}`;
    const more = (k, l) => {
      const n = (S.more || {})[k] || 8;
      return (
        l.slice(0, n).map(tRow).join('') +
        (l.length > n
          ? `<button class="btn wide" data-more="${k}">Show ${Math.min(20, l.length - n)} more</button>`
          : '')
      );
    };
    return `<div class="listHead"><h2>Fishing well today</h2>${S.me ? '' : '<button class="btn" id="nearMe">Near me</button>'}</div>
  <div class="sub">${['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][d.getDay()]}, ${MONTHS[d.getMonth()]} ${d.getDate()} · flows ${S.offline ? 'saved ' : ''}${ago(S.liveAt)}</div>
  ${T.mine.length ? `<h3 class="tH">Your waters</h3>${T.mine.map(tRow).join('')}` : ''}
  ${T.best.length ? `<h3 class="tH">${T.near ? 'Best bets near you' : 'Best bets' + esc(place)}</h3>${T.best.map(tRow).join('')}` : `<p class="tNone">Nothing stands out${esc(place)} right now. Try another state, or look through everything on Explore.</p>`}
  ${T.mine.length ? '' : '<p class="sub tTip">Tap the ☆ on any water to keep it at the top of this list.</p>'}
  ${T.shop.length ? `<h3 class="tH">More with good shop reports</h3>${more('shop', T.shop)}` : ''}
  ${T.flow.length ? `<h3 class="tH">Good conditions, but no good report yet</h3><p class="sub">Going by flow and season only. Call a shop before a long drive.</p>${more('flow', T.flow)}` : ''}
  <p class="src" style="margin-top:14px">* estimated flow · ~ typical for today, not live. Shop reports are summarized once a day and count more than flow. Miles are straight-line. Flows: USGS and Colorado DWR.</p>`;
  }
  function fitToday() {
    const T = todayLists(),
      pts = T.best.concat(T.near ? T.mine.filter(w => miles(w) <= 150) : T.mine).map(w => w.mid);
    if (S.me) pts.push(S.me);
    if (pts.length < 2) return fitState();
    map.fitBounds(L.latLngBounds(pts).pad(0.15), {
      maxZoom: 9,
      paddingTopLeft: innerWidth >= 900 ? [430, 90] : [20, 120],
      paddingBottomRight: innerWidth >= 900 ? [20, 20] : [20, midPad()],
    });
  }
  const homeTab = () => (S.mode === 'today' ? 'flies' : 'access');
  function setMode(m, fit = true) {
    const same = S.mode === m,
      tr = S.trail;
    closeTrail();
    closeFish();
    $('#layers').classList.remove('open');
    if (same && tr) return renderPanel();
    if (same && S.sel) {
      const b = $('#back');
      if (b) b.click();
      return;
    }
    if (same) {
      setPanel(panelState === 'mid' ? 'full' : 'mid');
      $('#body').scrollTop = 0;
      return;
    }
    S.mode = m;
    S.showN = 80;
    if (S.sel) S.tab = homeTab();
    document
      .querySelectorAll('#modes button')
      .forEach(b => b.setAttribute('aria-current', b.dataset.mode === m ? 'page' : 'false'));
    map.closePopup();
    buildChips();
    drawWaters();
    renderPanel();
    setPanel(m === 'explore' && !S.sel && innerWidth < 900 ? 'min' : 'mid');
    applyLayers();
    if (fit && !S.sel && m === 'today') S.me ? fitToday() : fitState();
    if (fit && !S.sel && m === 'explore' && map.getZoom() < 8) fitState(); // still looking at the whole state: center it in the bigger map
  }
  document.querySelectorAll('#modes button').forEach(b => (b.onclick = () => setMode(b.dataset.mode)));
  // The list on Explore.
  function renderList() {
    if (S.mode === 'today') return renderToday();
    const list = sorted(filtered()),
      shown = list.slice(0, S.showN || 80);
    const label = (chipsNow().find(c => c[0] === S.filter) || [])[1];
    return `<div class="listHead"><h2>${esc(label !== 'All waters' ? label : S.reg || (S.st === 'all' ? 'All rivers & lakes' : STATES[S.st].n + ' rivers & lakes'))}</h2>
    <select id="sortSel" aria-label="Sort">${[
      ['best', 'Best right now'],
      ['near', 'Nearest'],
      ['rating', 'Top rated'],
      ['name', 'A–Z'],
    ]
      .map(([k, l]) => `<option value="${k}" ${S.sort === k ? 'selected' : ''}>${l}</option>`)
      .join('')}</select></div>
  ${pinsHtml()}${tripsHtml()}
  ${fishOn() ? `<div class="ffbar"><span>${esc(fishText())}</span><button id="ffClear">Clear</button></div><p class="sub">Small lakes and streams on the map are filtered too. Zoom in to see them.</p>` : ''}
  <div class="sub">${list.length} ${['lakes', 'alpine', 'stock'].includes(S.filter) ? 'lakes' : 'waters'} · flows ${S.offline ? 'saved ' : ''}${ago(S.liveAt)} · ${MONTHS[now().getMonth()]} hatches</div>
  <details class="key"><summary>What the colors mean</summary><div class="legend">${[
    ['good', 'Fishing well: a shop says so'],
    ['prime', 'Good flow, no good report yet'],
    ['lowok', 'Okay: low, high or typical'],
    ['cold', 'Cold or ice: check first'],
    ['closed', 'Poor, unsafe or closed'],
    ['unk', 'No live info'],
  ]
    .map(([k, l]) => `<span>${symOf(k)}${l}</span>`)
    .join(
      '',
    )}<span>Rivers: solid = public, dashed = private/unknown</span><span><i class="dot" style="background:#a9d8f2;border:2px solid #0f4c81"></i>Small lake, fish on record</span><span><i class="dot" style="background:#fff;border:2px solid #2b7bbb"></i>May have fish</span><span><i class="dot" style="background:#fff;border:2px solid #7d8791"></i>No record</span></div><p class="sub">Lakes show up as you zoom in.</p></details>
  ${
    shown
      .map(
        w => `<button class="wrow" data-id="${w.id}">${sym(w)}
    <span><b>${esc(w.name)}${topBadge(w, 1)}${w.isLake ? `<span class="lkb">${w.kind === 'alpine' ? 'ALPINE' : 'LAKE'}</span>` : ''}</b><small>${S.st === 'all' ? stOf(w) + ' · ' : ''}${esc(w.region)} · <span class="stars">${stars(w.rating)}</span>${w.dist != null ? ' · ' + Math.round(w.dist * 0.621) + ' mi' : ''}</small></span>
    <span class="q">${w.isLake ? `<span class="qs">${w.el ? w.el.toLocaleString() + ' ft' : 'lake'}</span>` : w.f ? (w.f.typical ? '~' + fmtQ(w.f.q) : fmtQ(w.f.q) + (w.f.est ? '*' : '')) : '—'}<small class="tx-${TONE[w.c.code]}">${esc(w.c.label)}</small></span></button>`,
      )
      .join('') || '<p class="sub">No waters match this filter right now.</p>'
  }
  ${list.length > shown.length ? `<button class="btn" id="moreBtn" style="width:100%;margin-top:12px">Show ${Math.min(80, list.length - shown.length)} more of ${list.length - shown.length}</button>` : ''}
  ${S.filter === 'stock' ? stockOthers() : ''}
  <p class="src" style="margin-top:14px">Rivers: * estimated flow · ~ typical for today (gauge offline or iced). Lakes: ice status is the typical season for the lake's elevation unless a dated report says otherwise. Flows: USGS Water Data${['CO', 'all'].includes(S.st) ? ' &amp; Colorado DWR' : ''} (live). Access and regulations: ${esc(S.st === 'CO' ? 'CPW, COMaP, PAD-US' : S.st === 'all' ? "each state's fish and wildlife agency, BLM, PAD-US, the National Park Service and the tribes" : SC[S.st].listSrc)}. Fly reports: local shops, summarized daily. Always confirm regulations and posted boundaries on the water.</p>`;
  }

  /* ------------------------------------------------------------------ detail */
  // Opens a river or lake's page and moves the map to it.
  async function openWater(id, fly = true) {
    const w = S.byId[id];
    if (!w) return;
    closeTrail();
    setSide(true);
    if (S.sel !== id) {
      layerWay.clearLayers();
      S.tab = homeTab();
    }
    const prev = S.sel;
    S.sel = id;
    if (!waterGroups[id]) drawWaters();
    if (prev && prev !== id) redrawWater(prev);
    redrawWater(id);
    renderPanel();
    setPanel('mid');
    if (w.isLake && !isX(w) && !spotsCo)
      loadSpots().then(() => {
        if (S.sel === w.id) renderPanel(true);
      });
    if (fly)
      map.fitBounds(L.latLngBounds(w.geo).pad(w.isLake && w.geo.length < 3 ? 0 : 0.25), {
        maxZoom: w.isLake ? 14 : 18,
        paddingTopLeft: innerWidth >= 900 ? [430, 80] : [10, 120],
        paddingBottomRight: innerWidth >= 900 ? [20, 20] : [10, midPad()],
      });
    history.replaceState(null, '', '#w=' + id);
    applyLayers();
    loadDetailData(w);
  }
  async function loadDetailData(w) {
    if (w.isLake) {
      const jobs = [];
      if (w.dwr && !S.storage[w.id])
        jobs.push(
          fetchStorage(w.dwr)
            .then(s => (S.storage[w.id] = s))
            .catch(() => (S.storage[w.id] = [])),
        );
      if (!S.wx[w.id])
        jobs.push(
          fetchWx(w)
            .then(x => (S.wx[w.id] = x))
            .catch(() => (S.wx[w.id] = null)),
        );
      await Promise.all(jobs);
      if (S.sel === w.id) renderPanel(true);
      return;
    }
    const gid = w.f && w.f.est && w.f.ref && !fresh(S.live[w.gauge]) ? w.f.ref : w.gauge;
    const meta = S.gauges[w.gauge];
    const u = meta && meta.usgs;
    const jobs = [];
    if (!S.series[gid])
      jobs.push(
        fetchSeries(gid)
          .then(s => (S.series[gid] = s))
          .catch(() => (S.series[gid] = [])),
      );
    if (u && !S.stats[u])
      jobs.push(
        fetchJSON(`data/stats/${u}.json`)
          .then(s => (S.stats[u] = s))
          .catch(() => (S.stats[u] = null)),
      );
    if (!S.wx[w.id])
      jobs.push(
        fetchWx(w)
          .then(x => (S.wx[w.id] = x))
          .catch(() => (S.wx[w.id] = null)),
      );
    await Promise.all(jobs);
    if (S.sel === w.id) renderPanel(true);
  }
  async function fetchSeries(id) {
    if (id.startsWith('USGS-')) {
      const d = await fetchJSON(
        usgsUrl(
          `https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=${id}&parameter_code=00060&time=P7D&skipGeometry=true&properties=time,value&limit=3000`,
        ),
      );
      return (d.features || [])
        .map(f => [Date.parse(f.properties.time), parseFloat(f.properties.value)])
        .filter(p => !isNaN(p[1]))
        .sort((a, b) => a[0] - b[0]);
    }
    const s = new Date(Date.now() - 7 * 864e5),
      ds = `${s.getMonth() + 1}%2F${s.getDate()}%2F${s.getFullYear()}`;
    const d = await fetchJSON(
      `https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrytimeserieshour/?format=json&abbrev=${id.slice(4)}&parameter=DISCHRG&startDate=${ds}&fields=measDate,measValue&pageSize=5000`,
    );
    return (d.ResultList || [])
      .filter(r => r.measValue != null)
      .map(r => [Date.parse(r.measDate + '-07:00'), r.measValue]);
  }
  /* ------------------------------------------------------------------ weather, water temperature, snowpack, stocking */
  const WMO = c =>
    c == null
      ? ''
      : c === 0
        ? 'Clear'
        : c <= 2
          ? 'Partly cloudy'
          : c === 3
            ? 'Cloudy'
            : c <= 48
              ? 'Fog'
              : c <= 57
                ? 'Drizzle'
                : c <= 67
                  ? 'Rain'
                  : c <= 77
                    ? 'Snow'
                    : c <= 82
                      ? 'Showers'
                      : c <= 86
                        ? 'Snow showers'
                        : 'Thunderstorms';
  const ymd = (d = now()) =>
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  // fresh forecast for one water (Open-Meteo); the twice-daily file is the fallback
  async function fetchWx(w) {
    const q = new URLSearchParams({
      latitude: w.mid[0].toFixed(4),
      longitude: w.mid[1].toFixed(4),
      forecast_days: 4,
      timezone: 'America/Denver',
      temperature_unit: 'fahrenheit',
      wind_speed_unit: 'mph',
      daily:
        'temperature_2m_max,temperature_2m_min,precipitation_probability_max,wind_speed_10m_max,wind_gusts_10m_max,weather_code',
      current: 'temperature_2m,wind_speed_10m,wind_gusts_10m,weather_code',
    });
    const r = await fetchJSON('https://api.open-meteo.com/v1/forecast?' + q, { timeout: 12000 });
    const d = r.daily,
      c = r.current || {};
    return {
      dates: d.time,
      tx: d.temperature_2m_max,
      tn: d.temperature_2m_min,
      pp: d.precipitation_probability_max,
      ws: d.wind_speed_10m_max,
      wg: d.wind_gusts_10m_max,
      wc: d.weather_code,
      cur:
        c.temperature_2m != null
          ? { t: c.temperature_2m, ws: c.wind_speed_10m, wg: c.wind_gusts_10m, wc: c.weather_code }
          : null,
      live: true,
    };
  }
  function wxFor(w) {
    if (S.wx[w.id]) return S.wx[w.id];
    const x = S.wxd && S.wxd.w && S.wxd.w[w.id];
    if (!x) return null;
    return {
      dates: S.wxd.dates,
      tx: x.tx,
      tn: x.tn,
      pp: x.pp,
      ws: x.ws,
      wg: x.wg,
      wc: x.wc,
      cur: null,
      live: false,
      at: S.wxd.updated,
    };
  }
  function wxHtml(w) {
    const x = wxFor(w),
      t = ymd();
    const link = `<a href="https://forecast.weather.gov/MapClick.php?lat=${w.mid[0]}&lon=${w.mid[1]}" target="_blank" rel="noopener">NWS forecast</a>`;
    if (!x) return `<p class="src">${link}</p>`;
    const days = x.dates
      .map((d, i) => ({ d, i }))
      .filter(o => o.d >= t)
      .slice(0, 4);
    if (!days.length) return `<p class="src">${link}</p>`;
    const wd = d =>
      d === t
        ? 'Today'
        : ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'][new Date(d + 'T12:00:00').getDay()];
    const r = v => (v == null ? '–' : Math.round(v));
    const cards = days
      .map(
        ({ d, i }, k) =>
          `<div><b>${wd(d)}</b>${r(x.tx[i])}° / ${r(x.tn[i])}°<br>${esc(WMO(x.wc[i]))}<br>Wind ${r(x.ws[i])} mph${x.wg[i] >= 25 ? `, gusts ${r(x.wg[i])}` : ''}${x.pp[i] >= 20 ? `<br>${x.pp[i]}% chance of ${x.tx[i] <= 36 ? 'snow' : 'rain'}` : ''}${k === 0 && x.cur ? `<br><i>Now ${r(x.cur.t)}°, wind ${r(x.cur.ws)} mph</i>` : ''}</div>`,
      )
      .join('');
    const windy = days.slice(0, 2).find(({ i }) => x.wg[i] >= 35);
    const warn = windy
      ? `<p class="wxWarn">Windy ${wd(windy.d) === 'Today' ? 'today' : wd(windy.d)}: gusts to ${r(x.wg[windy.i])} mph. Casting gets hard; look for canyon stretches out of the wind${w.isLake ? ', and boats should stay off big water' : ''}.</p>`
      : '';
    return `<div class="wxHead">Weather here</div><div class="wx">${cards}</div>${warn}<p class="src">Forecast: Open-Meteo${x.live ? '' : `, updated ${ago(Date.parse(x.at))}`} · ${link}</p>`;
  }
  // water temperature estimate when no gauge measures it
  function tempEst(w) {
    if (w.isLake) return null;
    if (/tailwater/i.test(w.type)) {
      const f = 44 + 6 * Math.cos((2 * Math.PI * (doy() - 235)) / 365); // coldest ~Feb, warmest ~late Aug
      return {
        f,
        est: true,
        how: 'Estimated: bottom-release dams keep tailwaters cold and steady, about 38–40°F in winter and 48–52°F in late summer. No gauge measures water temperature here.',
      };
    }
    const x = S.wxd && S.wxd.w && S.wxd.w[w.id];
    if (!x) return null;
    const i = S.wxd.dates.indexOf(ymd());
    if (i < 0) return null;
    const means = [];
    for (let k = Math.max(0, i - 4); k <= i; k++)
      if (x.tx[k] != null && x.tn[k] != null) means.push((x.tx[k] + x.tn[k]) / 2);
    if (means.length < 3) return null;
    const taF = means.reduce((a, b) => a + b, 0) / means.length,
      ta = ((taF - 32) * 5) / 9;
    // logistic air-to-stream relation (Mohseni et al.) tuned for Colorado mountain streams
    const top = /^(warm|plains)/.test(w.profile) ? 27 : 21; // low, slow warmwater rivers heat up far more than mountain streams
    let tc = 0.5 + (top - 0.5) / (1 + Math.exp(0.2 * (12 - ta)));
    if ([4, 5].includes(now().getMonth())) tc -= 2; // snowmelt keeps runoff colder than the air suggests
    tc = Math.max(0.3, tc);
    return {
      f: (tc * 9) / 5 + 32,
      est: true,
      how: `Estimated from the last five days of air temperature here (average ${Math.round(taF)}°F). No gauge measures water temperature on this stretch, so treat it as a rough guide.`,
    };
  }
  // snowpack and runoff outlook
  const snowFor = w => (S.snow && S.snow.w && S.snow.w[w.id]) || null;
  function runoffHtml(w) {
    const s = snowFor(w),
      m = now().getMonth(),
      tail = /tailwater/i.test(w.type);
    if (!s || ([7, 8, 9].includes(m) && s.swe < 0.5)) return '';
    const md = o => (o ? `${MON3[o.month - 1]} ${o.day}` : null),
      pk = md(s.peak),
      mo = md(s.melt),
      pct = s.pct;
    const size =
      pct == null
        ? ''
        : pct >= 120
          ? 'above normal'
          : pct >= 90
            ? 'about normal'
            : pct >= 70
              ? 'below normal'
              : 'well below normal';
    let t;
    if ([3, 4, 5, 6].includes(m)) {
      if (s.swe < 0.3)
        t =
          'The snow at the nearby stations has melted out, so runoff is winding down. Flows should keep dropping and clearing.';
      else if (s.d7 <= -0.3)
        t = `Snow is melting: ${Math.abs(s.d7)} in. of snow water gone in the last week, ${s.swe} in. left. ${tail ? 'The reservoir catches most of it, so this tailwater stays clear, but dam releases can rise.' : `Expect high, off-color water until most of it is gone, usually around ${mo}.`}`;
      else
        t = `The snow hasn't started melting much yet${pk ? ` (it usually peaks around ${pk})` : ''}. ${tail ? 'This tailwater stays fishable through runoff.' : 'Fish it now, before runoff starts.'}`;
    } else {
      t = tail
        ? `Snowpack is ${size} so far. Runoff can push dam releases up in May and June, but this tailwater usually stays fishable.`
        : `Snowpack is ${size} so far. Freestones like this usually rise in late April or May and run high until the snow is mostly gone${mo ? ` (around ${mo} at the nearby stations)` : ''}.${pct >= 120 ? ' A big snow year usually means a longer, higher runoff.' : pct != null && pct < 70 ? ' A thin snowpack usually means a short runoff and low, warm water by late summer.' : ''}`;
    }
    return `<div class="snow"><b>Snowpack nearby: ${s.swe} in. of snow water${pct != null ? `, ${pct}% of normal for today` : ''}</b><p>${esc(t)}</p><p class="src">NRCS SNOTEL: ${esc(s.st.join(', '))} (closest ${Math.round(s.km * 0.621)} mi away)${S.snow.date ? ` · ${fmtDate(Date.parse(S.snow.date + 'T12:00:00'))}` : ''}</p></div>`;
  }
  // CPW stocking report
  const stockKey = s =>
    s
      .toLowerCase()
      .replace(/\(.*?\)/g, '')
      .replace(/\b(reservoir|reservoirs|lakes?|state park|ponds?|res)\b/g, '')
      .replace(/[^a-z]/g, '');
  const stockFor = w => {
    if (!S.stock || !w.isLake) return [];
    if (isX(w)) return ((S.stock.by || {})[stOf(w)] || {})[w.id] || [];
    const k = stockKey(w.name);
    return k.length > 2 ? S.stock.items.filter(i => stockKey(i.name) === k) : [];
  };
  const stockRecent = w => stockFor(w).some(i => Date.now() - Date.parse(i.date + 'T12:00:00') < 45 * 864e5);
  function stockHtml(w) {
    if (isX(w)) {
      const it = stockFor(w),
        l = cfg(w).stock(w);
      if (!l) return '';
      return it.length
        ? `<div class="stock"><b>Stocked by ${esc(cfg(w).ag)}: ${esc(
            it
              .slice(0, 3)
              .map(
                i =>
                  `${fmtDate(Date.parse(i.date + 'T12:00:00'))} (${i.sp}${i.len ? ', about ' + Math.round(parseFloat(i.len)) + (String(i.len).endsWith('+') ? '+' : '') + ' in.' : ''})`,
              )
              .join('; '),
          )}</b><p class="src">${l}</p></div>`
        : `<p class="src">${l}</p>`;
    }
    const it = stockFor(w);
    if (!it.length) return '';
    const dates = [...new Set(it.map(i => i.date))]
      .sort()
      .reverse()
      .map(d => fmtDate(Date.parse(d + 'T12:00:00')));
    const link = it.find(i => i.link);
    return `<div class="stock"><b>Stocked by CPW: ${esc(dates.join(', '))}</b><p>Catchable-size trout, about 10 in. Fresh stockers bite well for a week or two: try PowerBait, small spinners or a woolly bugger near the stocking area.</p><p class="src"><a href="${esc(S.stock.source)}" target="_blank" rel="noopener">CPW stocking report</a>${link ? ` · <a href="${esc(link.link)}" target="_blank" rel="noopener">CPW Fishing Atlas</a>` : ''}</p></div>`;
  }
  function stockOthers() {
    if (!S.stock) return '';
    const mine = new Set(S.lakes.flatMap(l => stockFor(l)).map(i => i.name + i.date));
    const rest = S.stock.items.filter(i => !mine.has(i.name + i.date));
    if (!rest.length) return '';
    return `<h3 style="margin:18px 0 6px">Other waters on CPW's report</h3><ul class="stockList">${rest.map(i => `<li><b>${esc(i.name)}</b> <span class="sub">${esc(i.region)} · ${fmtDate(Date.parse(i.date + 'T12:00:00'))}</span>${i.link ? ` · <a href="${esc(i.link)}" target="_blank" rel="noopener">map</a>` : ''}</li>`).join('')}</ul>
    <p class="src">From the <a href="${esc(S.stock.source)}" target="_blank" rel="noopener">CPW stocking report</a>, updated Fridays during the season. Dates are when CPW added the water to the report.</p>`;
  }
  function trend(series) {
    if (!series || series.length < 4) return null;
    const last = series[series.length - 1],
      t0 = last[0] - 24 * 3600e3;
    let prev = series[0];
    for (const p of series) if (p[0] <= t0) prev = p;
    const ch = (last[1] - prev[1]) / Math.max(1, prev[1]);
    return {
      ch,
      label: ch > 0.15 ? 'Rising' : ch < -0.15 ? 'Dropping' : 'Steady',
      arrow: ch > 0.15 ? '↑' : ch < -0.15 ? '↓' : '→',
    };
  }
  function sparkSVG(series, w) {
    if (!series || series.length < 2) return '<p class="sub">7-day history unavailable.</p>';
    const W = 600,
      H = 90,
      xs = series.map(p => p[0]),
      ys = series.map(p => p[1]);
    const [, ilo, ihi] = w.flow;
    const ymax = Math.max(...ys, ihi * 1.05),
      ymin = Math.min(0, ...ys);
    const X = t => ((t - xs[0]) / (xs[xs.length - 1] - xs[0] || 1)) * W,
      Y = v => H - 4 - ((v - ymin) / (ymax - ymin || 1)) * (H - 14);
    const pts = series.map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ');
    const days = [];
    for (let t = new Date(xs[0]).setHours(24, 0, 0, 0); t < xs[xs.length - 1]; t += 864e5) days.push(t);
    return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Flow over the last 7 days">
    <rect x="0" y="${Y(ihi)}" width="${W}" height="${Math.max(0, Y(ilo) - Y(ihi))}" fill="#1f9d55" opacity=".12"/>
    ${days.map(t => `<line x1="${X(t)}" x2="${X(t)}" y1="0" y2="${H}" stroke="#999" stroke-opacity=".25" stroke-width="1"/>`).join('')}
    <polyline points="${pts}" fill="none" stroke="#1d6fa5" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>
    <div class="scaleLbl"><span>7 days ago</span><span>green band = ideal ${fmtQ(ilo)}–${fmtQ(ihi)} cfs</span><span>now</span></div>`;
  }
  function scaleBar(w) {
    const [lo, ilo, ihi, hi] = w.flow;
    const q = w.f && w.f.q;
    // piecewise positions: 0..lo -> 0..12%, lo..ilo -> 12..30, ilo..ihi -> 30..70, ihi..hi -> 70..88, >hi -> 88..100
    const pos = v =>
      v <= lo
        ? (v / lo) * 12
        : v <= ilo
          ? 12 + ((v - lo) / (ilo - lo)) * 18
          : v <= ihi
            ? 30 + ((v - ilo) / (ihi - ilo)) * 40
            : v <= hi
              ? 70 + ((v - ihi) / (hi - ihi)) * 18
              : Math.min(99, 88 + ((v - hi) / hi) * 12);
    const med = w.f && !w.f.typical ? medianFor(w.gauge) : null;
    return `<div class="scale">${med ? `<b class="med" style="left:${pos(med).toFixed(1)}%" title="Normal for today"></b>` : ''}${q != null ? `<i style="left:${pos(q).toFixed(1)}%"></i>` : ''}</div><div class="scaleLbl"><span>${fmtQ(lo)}</span><span>${fmtQ(ilo)}</span><span>${fmtQ(ihi)}</span><span>${fmtQ(hi)} cfs</span></div>${med ? '<div class="medLbl">▼ normal for today</div>' : ''}`;
  }
  // what the flow bar alone says (segment the marker sits in), independent of reports, season and temperature
  function flowBand(w) {
    const q = w.f && w.f.q;
    if (q == null || !w.flow) return null;
    const [lo, ilo, ihi, hi] = w.flow;
    if (q < lo) return { word: 'very low', color: COLORS.low };
    if (q < ilo) return { word: 'a bit below the ideal range', color: COLORS.lowok };
    if (q <= ihi) return { word: 'in the ideal range', color: COLORS.prime };
    if (q < hi) return { word: 'above the ideal range', color: COLORS.high };
    return { word: 'blown out', color: COLORS.blown };
  }
  // when the overall rating and the flow bar disagree, say why in plain words
  function flowNote(w) {
    const b = flowBand(w),
      c = w.c,
      f = w.f;
    if (!b || b.color === c.color) return '';
    const rv = w.rv,
      q = fmtQ(f.q);
    const dt = s => {
      const m = /^\d{4}-(\d\d)-(\d\d)/.exec(s || '');
      return m ? `${MONTHS[+m[1] - 1]} ${+m[2]}` : s;
    };
    const src = rv
      ? `a ${dt(rv.r.date)} report from ${rv.r.source.replace(/\s*\(via [^)]*\)|:.*$/g, '')}`
      : '';
    const med = medianFor(w.gauge),
      pct = med && !f.typical ? Math.round((f.q / med) * 100) : null;
    const today = `${MONTHS[now().getMonth()]} ${now().getDate()}`;
    let t;
    if (f.winterEst || f.typical || c.code === 'unk')
      t = `The gauge isn't reporting right now, so ${q} cfs is an estimate and the bar is only a rough guide.`;
    else if (c.code === 'closed')
      t =
        rv && rv.v === 'closed'
          ? `The flow is ${b.word}, but ${src} says it is closed.`
          : `The flow is ${b.word}, but this water is closed right now (see the notice above).`;
    else if (['poor', 'avoid'].includes(c.code) && rv)
      t = `The flow is ${b.word}, but ${src} ${rv.v === 'avoid' ? 'asks anglers to skip it for now' : 'says it is fishing poorly'}. Shop reports count more than flow, so it is rated ${rv.v === 'avoid' ? '"skip it"' : 'poor'}.`;
    else if (c.code === 'good' && rv)
      t = `The flow is ${b.word}, but ${src} says it is fishing well anyway. Shop reports count more than flow.`;
    else if (c.code === 'hot')
      t = `The flow is ${b.word}, but the water is ${w.temp ? w.temp.f.toFixed(0) + '°F' : 'warm'}, too warm to fish for trout.`;
    else if (c.code === 'cold' && b.color === COLORS.prime)
      t = `The flow is in the ideal range, but in winter freestone rivers run near freezing with shelf ice, so it is rated cold. Fish midday and watch for ice.`;
    else
      t = `The bar's colors are the ideal range for the main season, when rivers run higher. In winter most rivers sit below it${pct ? `, and ${q} cfs is ${pct >= 80 && pct <= 125 ? 'about normal' : pct < 80 ? 'lower than normal' : 'higher than normal'} for ${today} (${pct}% of normal, marked on the bar)` : ''}. So it is rated "${c.label}"${pct && pct < 80 ? '' : ' for the season instead of low'}.`;
    return `<p class="flowNote" style="border-color:${c.color}">${esc(t)}</p>`;
  }
  function tips(w) {
    const t = [],
      c = w.c.code,
      m = now().getMonth(),
      tf = w.temp && w.temp.f;
    if (/^(warm_river|plains_river)$/.test(w.profile)) {
      if (c === 'blown' || c === 'high')
        t.push(
          'High water: fish the soft edges and backwaters. Catfish often feed well as a rise starts; wading is unsafe when it is big and muddy.',
        );
      if ([10, 11, 0, 1].includes(m))
        t.push(
          'Winter: warmwater fish are sluggish. Fish slow, deep holes on the warmest afternoons; catfish and carp still feed now and then.',
        );
      if ([2, 3, 4].includes(m))
        t.push(
          'Spring: smallmouth, catfish and carp move shallow as the water warms past about 50°F. Sunny banks warm first.',
        );
      if ([5, 6, 7].includes(m))
        t.push(
          'Summer: smallmouth on crayfish patterns along rocks in the morning; catfish best at dusk and after dark.',
        );
      if ([8, 9].includes(m))
        t.push('Fall: smallmouth feed heavily before winter. Slow down and fish deeper as the water cools.');
      const tr = trend(S.series[w.gauge]);
      if (tr && tr.ch > 0.3)
        t.push('Flows jumped in the last 24 h: catfish often feed on the rise; expect muddy water.');
      return t;
    }
    if (c === 'blown') {
      t.push(
        'Above the safe wading range. Stay off the water or fish only soft edges from the bank. Tailwaters are the best bet during runoff.',
      );
    }
    if (c === 'high')
      t.push(
        'Higher than ideal: fish soft edges, inside bends and seams behind structure. Go heavier (stonefly + worm or streamer) on 3x-4x.',
      );
    if (c === 'low' || c === 'lowok')
      t.push(
        'Low, clear water: lengthen leaders (10-12 ft), drop to 6x-7x, downsize flies, approach from downstream and keep a low profile.',
      );
    if (c === 'hot' || (tf && tf >= 66 && w.profile !== 'plains_river'))
      t.push(
        `Water is ${tf ? (w.temp.est ? 'probably about ' : '') + tf.toFixed(0) + '°F' : 'warm'}: fish dawn to late morning, land fish fast, keep them wet. Stop fishing trout at 70°F.`,
      );
    if ((tf && tf < 40) || [11, 0, 1].includes(m))
      t.push(
        'Cold water: fish 10 am–3 pm when it warms, slow and deep in walking-speed runs. Midges rule; watch for rising fish in slick water mid-day.',
      );
    if ([2, 3].includes(m))
      t.push(
        'Pre-runoff: cloudy afternoons bring BWOs; rainbows spawn. Fish eggs and nymphs below gravel redds, never on them.',
      );
    if ([4, 5].includes(m) && !/tailwater/i.test(w.type))
      t.push(
        "Runoff season on freestones: if it's high and brown, head to a tailwater. As it drops and clears it can fish great.",
      );
    if ([6, 7].includes(m))
      t.push('Summer: dry-dropper rigs and terrestrials. Fish early and late on hot days.');
    if ([8, 9].includes(m))
      t.push(
        'Fall: BWOs on gray days and aggressive pre-spawn browns. Swing streamers on overcast days; avoid spawning redds.',
      );
    if (w.profile === 'warm_mixed')
      t.push(
        [5, 6, 7, 8].includes(m)
          ? 'Warmwater season here: trout move to the coolest water and the upper end, while smallmouth, carp and catfish take over downstream.'
          : 'Cool months: this is mostly trout water now; warmwater fish come on as it warms in late spring.',
      );
    const tr = trend(S.series[w.gauge]);
    if (tr && tr.ch > 0.3)
      t.push(
        'Flows jumped in the last 24 h: expect dirtier water. Worms and streamers along the edges can shine.',
      );
    return t;
  }
  function alternatives(w) {
    return S.waters
      .filter(o => o.id !== w.id && stOf(o) === stOf(w) && ['prime', 'good'].includes(o.c.code))
      .map(o => ({ o, d: km(w.mid, o.mid) }))
      .sort((a, b) => a.d - b.d)
      .slice(0, 3);
  }
  function gStatus(w) {
    if (!w.gauge) return '';
    const f = w.f;
    if (f && !f.est && !f.typical && !f.stale) return '';
    const why = gaugeWhy(w.gauge);
    const m = now().getMonth(),
      tail = /tailwater/i.test(w.type);
    const icy =
      w.gauge && !tail && [10, 11, 0, 1, 2].includes(m) && why && ['ice', 'seasonal'].includes(why.kind);
    return (
      (why ? `<p class="src"><b style="display:inline">Gauge status:</b> ${esc(why.long)}</p>` : '') +
      (icy
        ? `<p class="src"><b style="display:inline">Ice outlook:</b> in winter this water is often partly or mostly iced over. Open water is mostly in riffles, spring-fed runs and below dams. Check the latest report on the Flies tab before you drive.</p>`
        : '')
    );
  }
  function nearHtml(w) {
    const n = nearInfo(w),
      rng = `<p class="src">Good range when a shop or dam operator gives a flow: about ${fmtQ(w.flow[1])}–${fmtQ(w.flow[2])} cfs.</p>`;
    if (w.spring)
      return '<p class="sub">Springs feed this creek, so it runs at about the same level all year.</p>';
    if (!n)
      return `<p class="sub">No public gauge measures this stretch. Check the shop report on the Flies tab for the current release.</p>${rng}`;
    const u = (S.gauges[n.id] || {}).url || '#',
      a = `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(gName(n.id))}</a>`;
    const same = w.id === 'wind-river-canyon' || gName(n.id).startsWith(w.name.split(/[:(]/)[0].trim());
    return `<p class="sub">No gauge measures this stretch. The closest comparable gauge is ${a}${n.q != null ? `, running ${fmtQ(n.q)} cfs${n.p ? `, <b style="display:inline">${Math.round(n.p * 100)}% of normal</b> for today` : ''}` : ", which isn't reporting right now"}. That gauge is on ${same ? 'another part of this river' : 'a different river'}, so use it only as a hint.</p>${rng}`;
  }
  function renderDetail() {
    const w = S.byId[S.sel];
    if (!w) return renderList();
    if (w.isLake) return renderLake(w);
    const f = w.f,
      c = w.c,
      meta = S.gauges[w.gauge] || {},
      u = meta.usgs,
      st = u && S.stats[u];
    const d = doy(),
      pc = st && st.p && st.p[d];
    const med = pc ? pc[2] : medianFor(w.gauge);
    const series = S.series[f && f.est && f.ref && !fresh(S.live[w.gauge]) ? f.ref : w.gauge];
    const tr = trend(series);
    const closure = closureFor(w);
    let pctTxt = '';
    if (f && med && !f.typical) {
      const p = f.q / med;
      pctTxt =
        `${Math.round(p * 100)}% of normal for ${MONTHS[now().getMonth()]} ${now().getDate()}` +
        (pc ? ` (typical range ${fmtQ(pc[1])}–${fmtQ(pc[3])} cfs, ${st.n} yrs)` : '');
    }
    const rv = w.rv,
      al = w.alerts || [];
    const verdict =
      (!w.gauge &&
        {
          open: w.spring
            ? 'Steady and fishable all year. Small flies, light tippet, slow feet.'
            : 'Rivers nearby are running about normal, so this one probably is too.',
          high: 'Rivers nearby are high. Expect fast, off-color water here.',
          lowok: 'Rivers nearby are low. Fish early, go small and watch the water temperature.',
          unk: /tailwater/i.test(w.type)
            ? 'No live flow here. Ask a shop before you drive.'
            : 'No live flow here or nearby.',
        }[c.code]) ||
      {
        good: c.lowFlow
          ? 'A recent shop report says it is fishing well even though the gauge reads low (winter gauges are often ice-affected).'
          : 'A recent shop report says it is fishing well.',
        poor: `A recent shop report rates it poor right now. ${rv ? rv.r.summary : ''}`,
        avoid: `A recent shop report asks anglers to skip it for now. ${rv ? rv.r.summary : ''}`,
        prime: 'Flows are in the sweet spot. Go fish.',
        lowok: 'Fishable, but low and clear. Stealth and small flies.',
        cold: c.warm
          ? 'Winter on a warmwater river: fish are slow. Catfish and carp feed a little on the warmest afternoons in deep, slow holes; most anglers wait for spring.'
          : 'Winter freestone: fish the warmest hours (11 am to 3 pm) in slow, deep runs, and watch for shelf ice and slush. A tailwater will usually fish better until spring.',
        high: 'High but fishable from the edges if you wade carefully.',
        low: 'Very low water: tough fishing and stressed fish. Consider another river.',
        blown: 'Too high to wade safely. Try a tailwater (see below).',
        hot: 'Too warm: give the trout a break, or fish at dawn on a colder river.',
        ice: 'Gauge is iced up: flows are uncertain; expect shelf ice and slush.',
        unk:
          f && f.winterEst
            ? 'No live reading. The number shown is a rough estimate, not a measurement.'
            : f && f.typical
              ? 'No live reading, so the number shown is the typical flow for this date, not a measurement.'
              : 'No live reading and no good estimate. Check a shop report (Flies tab).',
        closed: closure
          ? 'There is a CPW closure or advisory on this water.'
          : (al.find(a => a.level === 'closed') || {}).text || (rv ? rv.r.summary : 'Closed.'),
      }[c.code];
    const today = S.mode === 'today',
      fold = foldOf;
    const top = `<div class="big">${w.gauge ? `<span class="cfs">${f ? fmtQ(f.q) : '—'}</span><span class="sub">cfs${f && f.winterEst ? ' (rough estimate, not live)' : f && f.typical ? ' (typical for today, not live)' : f && f.est ? ' (estimated)' : ''}</span>` : '<span class="cfs nog">No gauge</span>'}
      <span class="pill p-${TONE[c.code]}">${esc(c.label)}</span></div>
    <p class="verdict">${esc(c.code === 'good' && rv ? whyLine(w) + (c.lowFlow ? ', even though the gauge reads low. Winter gauges are often off because of ice' : '') + '.' : verdict)}</p>
    ${rv && c.code !== 'good' ? `<p class="src">${repLine(rv)}</p>` : ''}
    ${w.gauge ? `${w.f && w.flow ? '<div class="scaleCap">Flow only</div>' : ''}${scaleBar(w)}` : ''}
    ${c.code === 'unk' ? '' : flowNote(w)}`;
    const more = `<div class="facts"><div><b>${w.temp ? (w.temp.est ? '~' : '') + w.temp.f.toFixed(0) + '°F' : '—'}</b><small>water temp${w.temp && w.temp.est ? ' (est.)' : ''}</small></div><div><b>${f && f.t ? ago(f.t) : '—'}</b><small>last reading</small></div><div><b>${tr && f && !f.typical ? `${tr.arrow} ${tr.label}` : '—'}</b><small>last 24 hours</small></div></div>
    ${w.gauge ? '' : nearHtml(w)}
    ${pctTxt ? `<div class="sub" style="margin-top:6px">${esc(pctTxt)}</div>` : ''}
    ${f && !f.typical ? sparkSVG(series, w) : ''}
    ${f && f.how ? `<p class="src">${esc(f.how)}</p>` : ''}
    ${w.temp && w.temp.est ? `<p class="src">${esc(w.temp.how)}</p>` : ''}
    ${gStatus(w)}
    ${w.gauge ? `<p class="src">Gauge: <a href="${esc(meta.url || '#')}" target="_blank" rel="noopener">${esc(gName(w.gauge))}</a>${f && f.qual ? ' · ' + esc(f.qual) : ''}${f && f.stale ? ' · reading is old' : ''}</p>` : ''}
    ${runoffHtml(w)}`;
    const cond = `${top}${today ? topFlies(w) + goRow(w) : ''}${fold('flow', 'Flow and water temperature', '', more)}${fold('wx', 'Weather', wxShort(w), wxHtml(w))}`;
    const see3d = HAS3D.has(w.id)
      ? `<a class="btn3d" href="3d.html?w=${w.id}"><b>See it in 3D</b><span>Fly the canyon and check sun and shade</span></a>`
      : '';
    return `<div class="hd"><div class="dHead"><button class="iconBtn" id="back" aria-label="Back to list"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <h2>${esc(w.name)}</h2><button class="iconBtn" id="favBtn" aria-pressed="${S.fav.has(w.id)}" aria-label="${S.fav.has(w.id) ? 'Remove from saved' : 'Save this water'}">${S.fav.has(w.id) ? '★' : '☆'}</button></div>
  <div class="meta">${esc(w.region)} · ${esc(w.type)}${topBadge(w) ? ' · ' + topBadge(w) : ''}<br><span class="stars">${stars(w.rating)}</span> ${w.rating}/5 quality · pressure ${esc(w.pressure.toLowerCase())}${today ? '' : ` · ${w.mi} mi mapped`}</div></div>
  ${closure ? `<div class="alert">${closureHtml(closure)}</div>` : ''}
  ${alertsHtml(al)}
  ${today ? `<div class="hero">${cond}</div>${see3d}` : `${see3d}<div class="hero slim">${fold('cond', "How's it fishing?", condShort(w), cond)}${goRow(w)}</div>`}
  ${tabBar(w)}`;
  }
  // folded sections: closed until tapped, and they stay open when the page refreshes itself
  const foldOf = (k, t, short, html) =>
    `<details class="fold" data-f="${k}"${(S.open || {})[S.sel + k] ? ' open' : ''}><summary><span>${esc(t)}</span><small>${short}</small></summary><div>${html}</div></details>`;
  const condShort = w => `${sym(w)}${esc(w.c.label)}`;
  function wxShort(w) {
    const x = wxFor(w),
      i = x ? x.dates.indexOf(ymd()) : -1;
    return i < 0
      ? ''
      : `Today ${Math.round(x.tx[i])}° / ${Math.round(x.tn[i])}°, ${esc((WMO(x.wc[i]) || '').toLowerCase())}`;
  }
  // a few flies to start with: the newest shop report's picks, or what's usual this month
  function topFlies(w) {
    const r = ((S.reports.items || {})[w.id] || [])
      .filter(x => x.flies && x.flies.length && repAge(x) != null && repAge(x) <= 45)
      .sort((a, b) => b.date.localeCompare(a.date))[0];
    let l, src;
    if (r) {
      l = r.flies.slice(0, 4);
      src = `${shopName({ r })}, ${md(r.date)}`;
    } else if (!w.isLake) {
      const m = now().getMonth(),
        H = hatchList(w)
          .filter(b => b.m[m] >= 1)
          .sort((a, b) => b.m[m] - a.m[m])
          .slice(0, 4);
      l = H.map(b => b.bug.flies[0])
        .filter(Boolean)
        .map(x => x[0] + (x[1] ? ` ${/^\d/.test(x[1]) && !/in$/.test(x[1]) ? '#' : ''}${x[1]}` : ''));
      src = `usual for ${MONTHS[m]}`;
    }
    return l && l.length
      ? `<div class="tf"><b>Start with</b> <span class="sub">${esc(src)}</span><div class="flies">${[...new Set(l)].map(x => `<span class="fly">${esc(x)}</span>`).join('')}</div></div>`
      : '';
  }
  // directions go to a listed access point or public stretch, never just the middle of the river
  function wayTo(w) {
    if (w.isLake) return [w.ll, 'the lake'];
    const sp = (w.spots || []).find(x => x.ll);
    if (sp) return [sp.ll, sp.n];
    const pb = (w.pub || [])
      .slice()
      .sort((a, b) => b.mi - a.mi)
      .find(x => x.acc !== 'RA' && x.c.length);
    return pb ? [pb.c[pb.c.length >> 1], pb.name] : null;
  }
  const shareIcon =
    '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3.500M7.500 7.500 12 3l4.500 4.500M7 11H5v10h14V11h-2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  // what a buddy gets: the water, how it's fishing and who says so, the flow if it's a real reading, and a link
  function shareText(w) {
    const f = w.f,
      q =
        !w.isLake && f && f.q != null && !f.typical && !f.stale
          ? ` ${f.est ? 'About ' : 'Flow: '}${fmtQ(f.q)} cfs.`
          : '';
    return `${w.name}, ${stOf(w)}. ${whyLine(w).replace(/[.]?$/, '.')}${q}`;
  }
  async function shareWater(w) {
    const url = location.origin + location.pathname + '#w=' + w.id,
      text = shareText(w);
    if (navigator.share) {
      try {
        await navigator.share({ title: w.name + ' on Cutbank', text, url });
        return;
      } catch (e) {
        if (e.name === 'AbortError') return;
      }
    }
    try {
      await navigator.clipboard.writeText(text + '\n' + url);
      toast('Copied. Paste it in a text.');
    } catch (e) {
      toast("Couldn't copy the link");
    }
  }
  function goRow(w) {
    const g = wayTo(w);
    return `<div class="goRow">${g ? `<a class="btn primary" href="https://www.google.com/maps/dir/?api=1&destination=${g[0][0]},${g[0][1]}" target="_blank" rel="noopener">Directions</a>` : ''}${S.mode === 'today' ? '<button class="btn" data-tabgo="access">Access</button>' : ''}<button class="btn shr${S.mode === 'today' ? ' ic' : ''}" id="shareBtn" aria-label="Share this water">${shareIcon}${S.mode === 'today' ? '' : 'Share'}</button></div>${offBtn('w', w.id)}${g && !w.isLake ? `<p class="src">Directions go to ${esc(g[1])}.</p>` : ''}`;
  }
  // the same five tabs for every water, with the ones that fit the page you came from first
  function tabBar(w) {
    const n = {
      flies: w.isLake ? 'Tactics' : 'Flies',
      fish: 'Species',
      access: 'Access',
      regs: 'Regs',
      about: 'About',
    };
    const o =
      S.mode === 'today'
        ? ['flies', 'access', 'fish', 'regs', 'about']
        : ['access', 'fish', 'regs', 'flies', 'about'];
    return `<div class="tabs" role="tablist">${o.map(k => `<button class="tab" role="tab" data-tab="${k}" aria-selected="${S.tab === k}">${n[k]}</button>`).join('')}</div>
  <div id="tabBody">${tabFor(S.tab, w)}</div>`;
  }
  function tabFlies(w) {
    const m = now().getMonth(),
      H = hatchList(w);
    let nowB = H.filter(b => b.m[m] >= 2).sort((a, b) => b.m[m] - a.m[m]);
    if (!nowB.length) nowB = H.filter(b => b.m[m] >= 1);
    const reps = (S.reports.items || {})[w.id] || [];
    const t = tips(w);
    const alt = ['blown', 'low', 'hot', 'ice', 'poor', 'avoid', 'closed'].includes(w.c.code)
      ? alternatives(w)
      : [];
    const flyRow = fl =>
      `<span class="fly">${esc(fl[0])}${fl[1] ? ` <em>${/^\d/.test(fl[1]) && !/in$/.test(fl[1]) ? '#' : ''}${esc(fl[1])}</em>` : ''}</span>`;
    return `<div class="sec">
  ${reps.length ? `<h3>${reps.every(r => r.source === 'Angler report') ? 'Latest report' : 'Latest shop report'}</h3>${reps.map(r => `<div class="card"><b>${esc(r.source)}</b> <span class="src">· ${esc(r.date)}</span><p style="margin:6px 0">${esc(r.summary)}</p>${r.flies && r.flies.length ? `<div class="flies">${r.flies.map(x => `<span class="fly">${esc(x)}</span>`).join('')}</div>` : ''}${/^https:/.test(r.url) ? `<div class="links"><a href="${esc(r.url)}" target="_blank" rel="noopener">Read full report</a></div>` : ''}</div>`).join('')}<p class="src">Reports summarized ${ago(Date.parse(S.reports.updated))}. Updated daily.</p>` : `<div class="card"><b>No recent shop report for this exact water.</b><p class="sub" style="margin:4px 0">Check: ${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' ' + w.river[0] + ' fishing report')}" target="_blank" rel="noopener">${esc(s)}</a>`).join(', ')}</p></div>`}
  ${anglerHtml(w)}
  <h3>Tactics for today's conditions</h3><ul class="tight">${t.map(x => `<li>${esc(x)}</li>`).join('')}${w.tactics.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
  ${alt.length ? `<div class="warn"><b>Fishing well nearby:</b> ${alt.map(a => `<a href="#w=${a.o.id}" data-go="${a.o.id}">${esc(a.o.name)}</a> (${Math.round(a.d * 0.621)} mi)`).join(' · ')}</div>` : ''}
  <h3>${/^(warm|plains)/.test(w.profile) ? "What's biting" : "What's hatching"} in ${MONTHS[m]}</h3>
  ${nowB.length ? '' : '<p class="sub">A slow month here: nothing bites reliably. See the calendar below for when it picks up.</p>'}
  ${nowB
    .map(
      b => `<div class="card"><div class="bug"><b>${esc(b.bug.name)}</b><span class="lvl" style="background:${LEVELC[b.m[m]]};color:${b.m[m] >= 3 ? '#fff' : '#1c3d63'}">${LEVEL[b.m[m]]}</span></div>
    <p class="sub" style="margin:4px 0">${esc(b.bug.tip)}</p><div class="flies">${b.bug.flies.map(flyRow).join('')}</div></div>`,
    )
    .join('')}
  <h3>${/^(warm|plains)/.test(w.profile) ? 'Bite calendar' : 'Hatch calendar'}</h3>
  <div class="cal"><span></span>${MONTHS.map((x, i) => `<span class="h" style="${i === m ? 'font-weight:800;color:inherit' : ''}">${x[0]}</span>`).join('')}
  ${H.map(b => `<span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(b.bug.name.split(' (')[0])}</span>${b.m.map((v, i) => `<span class="c ${i === m ? 'now' : ''}" style="background:${LEVELC[v]}" title="${MONTHS[i]}: ${LEVEL[v] || 'none'}"></span>`).join('')}`).join('')}</div>
  <p class="src">${/^(warm|plains)/.test(w.profile) ? 'Timing is typical for this kind of water and shifts with water temperature and flows.' : 'Hatch timing is typical for this type of water and shifts with elevation, weather and snowpack.'}</p></div>`;
  }
  const roadKey = () =>
    `<div class="card roadKey"><b>Checking a road yourself:</b> zoom in on the map. Roads are colored by who owns them: <span class="rk" style="background:${RCAT.pub.c}"></span>public, <span class="rk" style="background:${RCAT.lim.c}"></span>public but closed now or limited, <span class="rk dash" style="color:${RCAT.pvt.c}"></span>private, <span class="rk dot" style="color:${RCAT.unk.c}"></span>no public record (treat as private unless a sign says otherwise). Tap any road to see its record and who owns the land beside it. A public road doesn't make the land beside it public.</div>`;
  function tabAccess(w) {
    const pct = w.mi ? Math.min(100, Math.round((w.pubmi / w.mi) * 100)) : 0;
    const short = m => {
      const [a, b] = String(m || '').split(' - ');
      return (
        (a || '').replace(/\/.*$/, '').replace(/ - .*$/, '') + (b && !/General/.test(b) ? ' · ' + b : '')
      );
    };
    const groups = {};
    for (const p of w.pub) {
      const k = p.name + '|' + p.src;
      const g =
        groups[k] ||
        (groups[k] = {
          name: p.name,
          mgr: short(p.mgr),
          acc: p.acc,
          url: p.url,
          mi: 0,
          n: 0,
          pts: [],
          c: p.c,
        });
      g.mi += p.mi;
      g.n++;
      g.pts.push(p.c[0], p.c[p.c.length - 1]);
      if (p.mi > (g.big || 0)) {
        g.big = p.mi;
        g.c = p.c;
      }
    }
    const segs = Object.values(groups).sort((a, b) => b.mi - a.mi);
    const mid = s => s.c[Math.floor(s.c.length / 2)];
    return `<div class="sec"><h3>Public vs. private</h3>
  <div class="pubbar" role="img" aria-label="${pct}% of mapped river runs through public land"><span style="width:${pct}%"></span></div>
  <div class="sub"><b style="color:var(--pub)">${w.pubmi} mi public</b> of ${w.mi} mi mapped (${pct}%). Green on the map = public stretches; dashed = private or unknown.</div>
  <div class="card">${esc(w.access)}</div>
  <h3>Public stretches</h3>
  ${segs.length ? `<div class="card">${segs.map(s => `<div class="seg"><span><b>${esc(s.name)}</b><br><small class="sub">${esc(s.mgr)} · ${s.mi.toFixed(1)} mi${s.n > 1 ? ' in ' + s.n + ' pieces' : ''}${s.acc === 'RA' ? ' · restricted access' : ''}${/STL/.test(s.mgr) ? ' · State Trust Land: closed Mar 1–Aug 31 unless posted otherwise' : ''}</small></span><button class="btn" data-zoom='${esc(JSON.stringify(s.pts))}'>Show</button></div><div class="links" style="margin:-2px 0 8px">${navLinks(mid(s))}${s.url && /^https:/.test(s.url) ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${isX(w) ? 'Site info' : 'CPW rules'}</a>` : ''}</div>`).join('')}</div>` : '<p class="sub">No mapped public land along this stretch. Access may exist via easements, town parks or leases; check the notes above and posted signs.</p>'}
  <div id="trailsHere"></div>
  <h3>Ways in from public roads</h3>
  <div id="waysIn"><p class="sub">Checking which public roads reach the public water…</p></div>
  ${roadKey()}
  ${w.spots.length ? `<h3>${isX(w) ? 'Access points and launches' : 'CPW access points'}</h3><div class="card">${w.spots.map(s => `<div class="seg"><span><b>${esc(s.n)}</b><br><small class="sub">${isX(w) ? esc([s.a, s.pr].filter(Boolean).join(' · ')) : `Access ${esc(s.a || '?')} · pressure ${esc(s.pr || '?')}`}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(s.ll)}${s.u && /^https:/.test(s.u) ? `<a href="${esc(s.u)}" target="_blank" rel="noopener">Info</a>` : ''}</div>`).join('')}</div>` : ''}
  ${xPermit(w)}${isX(w) ? `<div class="warn"><b>${esc(stName(w))} stream access:</b> ${esc(w.accessNote || cfg(w).access)} Public-land lines are approximate. Obey posted boundaries and check a land map on the water.</div>` : ''}
  <div class="warn"${isX(w) ? ' hidden' : ''}><b>Colorado stream access:</b> private landowners own the streambed. Floating through without touching the bed or banks is generally tolerated, but you may not wade, anchor, stand on or fish from a private streambed or bank without permission. Public-land lines are approximate. Obey posted boundaries and check onX/CalTopo or CPW maps on the water.</div>
  <p class="src">Tap any road or spot on the map to check the road's record and who owns the land there (${isX(w) ? cfg(w).dot + 'USFS, BLM, USGS, OpenStreetMap; ' + cfg(w).ag + ', BLM, PAD-US' : 'CDOT, USFS, BLM, USGS, OpenStreetMap; COMaP, CPW, PAD-US'}).</p></div>`;
  }
  const xPermit = w => {
    const t = isX(w) && cfg(w).permit(w);
    return t ? `<div class="warn"><b>${esc(t[0])}:</b> ${esc(t[1])}</div>` : '';
  };
  // rules outside Colorado, reworded: special stretches first, then the general limits
  function xRegs(w) {
    const C = cfg(w),
      a = areaRules(w.area, stOf(w)),
      R = S.rulesBy[stOf(w)] || { src: {} };
    return `<div class="sec">${xPermit(w)}<h3>Special rules here</h3>
  ${w.regs.length ? w.regs.map(r => `<div class="card"><b>${esc(r.water)}</b>${r.area ? `<p class="sub" style="margin:2px 0 6px">${esc(r.area)}</p>` : ''}<ul class="tight">${r.regs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('') : '<div class="card">No special rules are listed for this water. The general rules below apply.</div>'}
  ${
    a
      ? `<h3>General rules: ${esc(a.name)}</h3><ul class="tight">${a.rules.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
  <p class="src">${esc(a.ed || C.edition(w))} Reworded to be short, so read the <a href="${esc(a.src)}" target="_blank" rel="noopener">official rules</a> before you keep a fish.</p>`
      : ''
  }
  <h3>Good to know</h3><ul class="tight">${C.tips(w, R.src)
    .map(x => `<li>${x}</li>`)
    .join('')}</ul></div>`;
  }
  function tabRegs(w) {
    if (isX(w)) return xRegs(w);
    return `<div class="sec"><h3>CPW special regulations</h3>
  ${w.regs.length ? w.regs.map(r => `<div class="card"><b>${esc(r.water)}</b><p class="sub" style="margin:2px 0 6px">${esc(r.area)}</p><ul class="tight">${r.regs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('') : '<div class="card">No special-regulation stretch is mapped on this reach. <b>Statewide regulations apply</b> (bag/possession limits, license required).</div>'}
  <p class="src">Regulation text is CPW's official wording, pulled from the Colorado Fishing Atlas and refreshed with each data update. Regulations change every April 1, so always verify in the current <a href="https://cpw.state.co.us/fishing" target="_blank" rel="noopener">CPW fishing brochure</a>.</p>
  <h3>Good to know</h3><ul class="tight"><li>Colorado fishing license required for anglers 16+.</li><li>Clean, drain and dry waders and boats: aquatic nuisance species (whirling disease, New Zealand mudsnails) are spread on gear.</li><li>CPW may issue voluntary or mandatory closures in hot, low water; these appear in red on the map when active.</li></ul></div>`;
  }
  function tabAbout(w) {
    const rep = (S.reports.items || {})[w.id];
    return `<div class="sec"><p>${esc(w.summary)}</p>
  <div class="card"><b>Best time:</b> ${esc(w.best)}<br><b>Species:</b> ${esc(w.species.join(', '))}<br><b>Ideal flows:</b> ${fmtQ(w.flow[1])}–${fmtQ(w.flow[2])} cfs (wading gets hard above ~${fmtQ(w.flow[3])})</div>
  ${stOf(w) === 'WY' && w.ribs && w.ribs.length ? `<h3>Ribbon class</h3><ul class="tight">${w.ribs.map(c => `<li><b>${esc(RIBBON[c][0])}</b>: ${esc(RIBBON[c][1])}</li>`).join('')}</ul><p class="src">Wyoming Game and Fish rates streams by pounds of trout per mile. ${w.ribs.length > 1 ? 'Different parts of this stretch have different ratings.' : ''}</p>` : ''}
  <h3>Quality rating: ${w.rating}/5</h3><p class="sub">${isX(w) ? esc(`Our opinion, based on fish size and numbers, access and pressure. It isn't a grade from ${cfg(w).agl}.`) : "Our rating blends CPW status (Gold Medal / Quality Water), trout density and size reported by CPW surveys and shops, how much public water there is, and pressure. It's a guide's opinion, not a CPW grade."}</p>
  <h3>Local fly shops</h3><div class="links">${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' fly shop ' + stName(w))}" target="_blank" rel="noopener">${esc(s)}</a>`).join('')}</div>
  <h3>Open this spot in</h3><div class="links">${navLinks(w.mid, 14)}<a href="https://www.onxmaps.com/hunt/app" target="_blank" rel="noopener">onX</a></div>
  <p class="src" style="margin-top:14px">${isX(w) ? esc(cfg(w).aboutRiver) : 'Map line: Esri USA Rivers &amp; Streams (NHD). Public land: CPW properties, COMaP v10, PAD-US 4.'}${w.gauge ? ` Flows: ${esc(gName(w.gauge))}.` : ''} ${rep ? 'Reports: ' + esc(rep.map(r => r.source).join(', ')) + '.' : ''}</p></div>`;
  }

  /* ------------------------------------------------------------------ seasonal alerts, shop-report verdicts */
  const KIND = { reservoir: 'Reservoir', natural: 'Natural lake', alpine: 'Alpine lake' };
  const MON = {
    january: 1,
    february: 2,
    march: 3,
    april: 4,
    may: 5,
    june: 6,
    july: 7,
    august: 8,
    september: 9,
    october: 10,
    november: 11,
    december: 12,
  };
  const mmdd = d => (d.getMonth() + 1) * 100 + d.getDate();
  const inRange = (from, to, d = now()) => {
    const f = +from.replace('-', ''),
      t = +to.replace('-', ''),
      x = mmdd(d);
    return f <= t ? x >= f && x <= t : x >= f || x <= t;
  };
  const VRANK = { closed: 5, avoid: 4, poor: 3, fair: 2, good: 1 };
  const VLABEL = {
    closed: 'closed',
    avoid: 'skip it for now',
    poor: 'poor',
    fair: 'fair',
    good: 'fishing well',
  };
  const repAge = r =>
    /^\d{4}-\d{2}-\d{2}$/.test(r.date) ? (Date.now() - Date.parse(r.date + 'T12:00:00-07:00')) / 864e5 : null;
  function repVerdict(id) {
    // newest dated report with a verdict, within 30 days (45 in winter, when shops post less often);
    // a recent "avoid"/"closed" outweighs a newer fair/poor report unless the newer one says it is fishing well
    const win = [11, 0, 1].includes(now().getMonth()) ? 45 : 30;
    const ok = ((S.reports.items || {})[id] || [])
      .filter(r => r.verdict && VRANK[r.verdict] && repAge(r) != null && repAge(r) <= win)
      .sort((a, b) => b.date.localeCompare(a.date));
    if (!ok.length) return null;
    let r = ok[0];
    const strong = ok.find(x => VRANK[x.verdict] >= 4);
    if (strong && r.verdict !== 'good' && VRANK[strong.verdict] > VRANK[r.verdict]) r = strong;
    return { v: r.verdict, r, age: Math.round(repAge(r)) };
  }
  const repLine = rv =>
    `Shop report: <b style="display:inline">${esc(VLABEL[rv.v])}</b> (${esc(rv.r.source)}, ${esc(md(rv.r.date))}${rv.r.rating ? ', rated ' + esc(rv.r.rating) : ''}${rv.age > 14 ? ', ' + rv.age + ' days old' : ''})${rv.r.ice ? ' · Ice: ' + esc(rv.r.ice) : ''}`;
  function seasonalFor(w) {
    const out = (S.seasonal[w.id] || []).filter(s => inRange(s.from, s.to)).map(s => Object.assign({}, s));
    // CPW regulation text with a date-bounded fishing closure (usually for part of the water)
    if (out.some(a => a.level === 'closed')) return out;
    const regs = isX(w)
      ? w.regs || []
      : w.isLake
        ? (w.rg || []).map(i => S.lakeRegs[i]).filter(Boolean)
        : w.regs || [];
    const M = 'January|February|March|April|May|June|July|August|September|October|November|December';
    const re = new RegExp(
      `(?:fishing is prohibited|closed to (?:all )?fishing)[^.]*?(${M})\\s+(\\d{1,2})\\s+(?:through|to|until)\\s+(${M})\\s+(\\d{1,2})`,
      'i',
    );
    for (const r of regs)
      for (const t of r.regs || []) {
        const m = t.match(re);
        if (!m) continue;
        const f = String(MON[m[1].toLowerCase()]).padStart(2, '0') + '-' + m[2].padStart(2, '0'),
          to = String(MON[m[3].toLowerCase()]).padStart(2, '0') + '-' + m[4].padStart(2, '0');
        if (inRange(f, to))
          out.push({
            level: 'limited',
            label: 'Seasonal closure on part of this water',
            text: `${r.water}${r.area ? ' (' + r.area + ')' : ''}: ${t}`,
          });
      }
    return out;
  }
  function applyOverrides(w, c) {
    const al = (w.alerts = seasonalFor(w));
    const rv = (w.rv = repVerdict(w.id));
    const hard = al.find(a => a.level === 'closed');
    if (hard) return { code: 'closed', label: hard.label, color: COLORS.closed };
    if (rv) {
      if (rv.v === 'closed')
        return { code: 'closed', label: 'Closed (per shop report)', color: COLORS.closed };
      if (rv.v === 'avoid') return { code: 'avoid', label: 'Shop says skip it', color: COLORS.avoid };
      if (rv.v === 'poor') return { code: 'poor', label: 'Poor (shop report)', color: COLORS.poor };
      if (rv.v === 'good' && !['blown', 'hot', 'unsafe', 'snow', 'noice'].includes(c.code))
        return {
          code: 'good',
          label:
            c.code === 'low'
              ? 'Low, but fishing well (shop)'
              : w.isLake
                ? 'Fishing well (report)'
                : 'Fishing well (shop report)',
          color: COLORS.good,
          lowFlow: c.code === 'low',
        };
    }
    return c;
  }
  const alertsHtml = al =>
    al
      .map(
        a =>
          `<div class="alert${a.level === 'info' ? ' info' : ''}"><b>${esc(a.label)}</b><div>${esc(a.text)}</div>${a.url && /^https:/.test(a.url) ? `<div class="links"><a href="${esc(a.url)}" target="_blank" rel="noopener">Source</a></div>` : ''}</div>`,
      )
      .join('');

  /* ------------------------------------------------------------------ lakes */
  // typical seasons by elevation band (Jan..Dec); "ice" = usually iced over, "freeze"/"thaw" = unreliable ice
  const BANDS = {
    b0: [
      'winter',
      'winter',
      'spring',
      'spring',
      'spring',
      'summer',
      'summer',
      'summer',
      'fall',
      'fall',
      'fall',
      'winter',
    ],
    b1: [
      'ice',
      'ice',
      'thaw',
      'spring',
      'spring',
      'summer',
      'summer',
      'summer',
      'fall',
      'fall',
      'fall',
      'freeze',
    ],
    b2: [
      'ice',
      'ice',
      'ice',
      'thaw',
      'spring',
      'spring',
      'summer',
      'summer',
      'fall',
      'fall',
      'freeze',
      'ice',
    ],
    b3: ['ice', 'ice', 'ice', 'ice', 'thaw', 'spring', 'summer', 'summer', 'fall', 'fall', 'freeze', 'ice'],
    b4: ['ice', 'ice', 'ice', 'ice', 'ice', 'thaw', 'summer', 'summer', 'fall', 'freeze', 'ice', 'ice'],
  };
  // farther north, lakes freeze like Colorado lakes some thousands of feet higher (C.ice, in feet)
  const iceUp = (C, p) => (typeof C.ice === 'function' ? C.ice(p) : C.ice);
  const bandOf = w => band(w.el ? w.el + (isX(w) ? (w.iceAdd ?? iceUp(cfg(w), w.ll)) : 0) : 0);
  const band = el =>
    !el ? 'b2' : el < 6000 ? 'b0' : el < 7500 ? 'b1' : el < 9000 ? 'b2' : el < 10500 ? 'b3' : 'b4';
  const ICEWIN = {
    b0: 'rarely safe (low elevation)',
    b1: 'about late Dec–Feb',
    b2: 'about Dec–Mar',
    b3: 'about Dec–Apr',
    b4: 'about Nov–May, often into June',
  };
  const SEASONNAME = {
    ice: 'Ice season',
    freeze: 'Freeze-up',
    thaw: 'Ice-off',
    spring: 'Spring',
    summer: 'Summer',
    fall: 'Fall',
    winter: 'Winter (open)',
  };
  const DRIVE_UP = new Set(['echo-lake-mbs', 'molas-lake', 'andrews-lake']);
  const lakeRegText = w =>
    isX(w)
      ? (w.regs || []).flatMap(r => r.regs).join(' ')
      : (w.rg || []).flatMap(i => (S.lakeRegs[i] || {}).regs || []).join(' ');
  // The same idea as condition(), but for lakes: ice season, reports and closures.
  function lakeCondition(w) {
    let season = BANDS[bandOf(w)][now().getMonth()];
    // big reservoirs hold heat and freeze weeks later than small lakes at the same elevation
    if (season === 'ice' && (w.acres || 0) >= 2000 && now().getMonth() === BANDS[bandOf(w)].indexOf('ice', 9))
      season = 'freeze';
    w.season = season;
    const noIce = (w.noIce = w.ice === 'No' || /ice fishing is prohibited/i.test(lakeRegText(w)));
    w.noIceWhy = /ice fishing is prohibited/i.test(lakeRegText(w)) ? 'regs' : w.ice === 'No' ? 'cpw' : '';
    let c;
    if (w.kind === 'alpine' && !w.drive && !DRIVE_UP.has(w.id) && ['ice', 'freeze', 'thaw'].includes(season))
      c = { code: 'snow', label: 'Snowbound (typical)' };
    else if (season === 'ice')
      c = noIce
        ? { code: 'noice', label: 'Iced over · no ice fishing' }
        : {
            code: 'ice',
            label: /Limited|Unsure/.test(w.ice) ? 'Ice season · unreliable ice' : 'Ice season · check ice',
          };
    else if (season === 'freeze') c = { code: 'unsafe', label: 'Ice forming · unsafe' };
    else if (season === 'thaw') c = { code: 'unsafe', label: 'Ice-off · unsafe ice' };
    else if (season === 'winter') c = { code: 'open', label: 'Open water · winter' };
    else c = { code: 'open', label: 'Open water · ' + season };
    // someone saw open water in the last week: say so instead of the usual guess (the ice warning stays)
    const seen = (w.seenOpen =
      ['ice', 'freeze', 'thaw'].includes(season) && c.code !== 'snow'
        ? ((S.reports.items || {})[w.id] || []).find(
            r =>
              r.source === 'Angler report' &&
              /^open water/i.test(r.summary) &&
              repAge(r) != null &&
              repAge(r) <= 7,
          )
        : null);
    if (seen) c = { code: 'open', label: 'Open water, seen ' + md(seen.date) };
    c.color = COLORS[c.code];
    return applyOverrides(w, c);
  }
  const LBASE = {
    good: 85,
    open: 60,
    ice: 50,
    noice: 22,
    unsafe: 18,
    snow: 12,
    poor: 25,
    avoid: 5,
    closed: 0,
  };
  function lakeScore(w) {
    let s = (LBASE[w.c.code] ?? 40) + w.rating * 2;
    if (w.c.code === 'open' && ['spring', 'fall'].includes(w.season)) s += 10;
    if ((w.alerts || []).some(a => a.level === 'limited')) s -= 10;
    return Math.max(0, Math.min(100, Math.round(s)));
  }
  async function fetchStorage(abbrev) {
    const s = new Date(Date.now() - 35 * 864e5),
      ds = `${s.getMonth() + 1}%2F${s.getDate()}%2F${s.getFullYear()}`;
    const d = await fetchJSON(
      `https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrytimeseriesday/?format=json&abbrev=${encodeURIComponent(abbrev)}&parameter=STORAGE&startDate=${ds}&fields=measDate,measValue&pageSize=500`,
    );
    return (d.ResultList || [])
      .filter(r => r.measValue != null)
      .map(r => [Date.parse(r.measDate.slice(0, 10) + 'T12:00:00-07:00'), r.measValue])
      .sort((a, b) => a[0] - b[0]);
  }
  function storageHtml(w) {
    if (!w.dwr) return '';
    const st = S.storage[w.id];
    const link = `<a href="https://dwr.state.co.us/Tools/Stations/${esc(w.dwr)}" target="_blank" rel="noopener">DWR station</a>`;
    if (!st) return `<p class="src">Loading reservoir storage… · ${link}</p>`;
    if (st.length < 2) return `<p class="src">Reservoir storage: no recent reading · ${link}</p>`;
    const last = st[st.length - 1],
      wk = st.find(p => p[0] >= last[0] - 7 * 864e5) || st[0],
      mo = st[0];
    const ch = (a, b) => {
      const d = a - b;
      return (d >= 0 ? '+' : '−') + Math.abs(Math.round(d)).toLocaleString();
    };
    const W = 600,
      H = 60,
      xs = st.map(p => p[0]),
      ys = st.map(p => p[1]),
      y0 = Math.min(...ys),
      y1 = Math.max(...ys);
    const X = t => ((t - xs[0]) / (xs[xs.length - 1] - xs[0] || 1)) * W,
      Y = v => H - 4 - ((v - y0) / (y1 - y0 || 1)) * (H - 10);
    return `<div class="sub" style="margin-top:8px"><b style="display:inline">${Math.round(last[1]).toLocaleString()} acre-ft</b> in storage · ${ch(last[1], wk[1])} in 7 days · ${ch(last[1], mo[1])} in ${Math.round((last[0] - mo[0]) / 864e5)} days</div>
  <svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Reservoir storage, last month"><polyline points="${st.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' ')}" fill="none" stroke="#178f8f" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>
  <p class="src">Storage: ${esc(w.dwrName || w.dwr)} (Colorado DWR, ${ago(last[0])}). Falling storage means shrinking shorelines, and on ice it can mean cracks and pressure ridges. ${link}</p>`;
  }
  function lakeVerdict(w) {
    const c = w.c,
      rv = w.rv;
    if (c.code === 'closed')
      return (w.alerts.find(a => a.level === 'closed') || {}).text || (rv ? rv.r.summary : 'Closed.');
    if (c.code === 'good') return 'A recent report says it is fishing well.';
    if (c.code === 'poor' || c.code === 'avoid')
      return 'A recent report rates it poorly. ' + (rv ? rv.r.summary : '');
    if (c.code === 'snow')
      return 'High lake: usually frozen and snowbound now. Getting there means skis or snowshoes, often across avalanche terrain. Plan for July–September.';
    if (c.code === 'noice' && isX(w))
      return w.noIceWhy === 'regs'
        ? "Usually iced over now, and ice fishing isn't allowed here."
        : w.area === 'ynp'
          ? "Usually iced over now. Yellowstone's lakes are closed to fishing in winter."
          : w.res
            ? "Usually iced over now, and it isn't one of the reservation lakes open to ice fishing."
            : 'Usually iced over now, and the lake is closed in winter.';
    if (c.code === 'noice')
      return w.noIceWhy === 'regs'
        ? 'Usually iced over now, and CPW regulations prohibit ice fishing here.'
        : 'Usually iced over now, and CPW does not list it for ice fishing (it may be closed, unsafe or hard to reach in winter).';
    if (c.code === 'ice')
      return 'Usually iced over now. Nothing here measures ice: thickness changes daily and varies across the lake, so check a dated report and drill test holes as you go.';
    if (c.code === 'unsafe')
      return w.season === 'freeze'
        ? 'Ice is usually forming now and is not reliable. Stay off until it is clearly solid; shore fishing in open water near inlets can still work.'
        : 'Ice is usually breaking up now. Stay off it; ice-off fishing from shore starts as soon as the edges open.';
    if (w.seenOpen)
      return `An angler saw open water here on ${md(w.seenOpen.date)}. It can skim over again on a cold night, so check before you drive. Fish from shore and stay off any ice.`;
    if (w.season === 'winter')
      return 'Low lake that rarely holds safe ice: cold, open water. Slow, deep presentations.';
    return (
      {
        spring:
          'Open water. The weeks after ice-off are prime on most lakes, with fish cruising the shallows.',
        summer: 'Open water. Fish early and late; go deeper at midday.',
        fall: 'Open water. Fish move shallow and feed as the water cools.',
      }[w.season] || ''
    );
  }
  function renderLake(w) {
    const c = w.c,
      rv = w.rv,
      al = w.alerts || [],
      b = bandOf(w);
    const iceSeason = ['ice', 'freeze', 'thaw'].includes(w.season);
    const today = S.mode === 'today';
    const top = `<div class="big"><span class="pill p-${TONE[c.code]}">${esc(c.label)}</span></div>
    <p class="verdict">${esc(c.code === 'good' && rv ? whyLine(w) + (rv.r.ice ? '. Ice: ' + rv.r.ice : '') : lakeVerdict(w))}</p>
    ${rv && c.code !== 'good' ? `<p class="src">${repLine(rv)}</p>` : ''}`;
    const ice = `${iceSeason && !w.noIce && w.kind !== 'alpine' ? `<div class="warn"><b>Ice safety:</b> 2 in. or less, stay off · 4 in. of good, clear ice for one person on foot · 6 in. for a snowmobile or ATV. Ice varies across a lake: drill test holes as you go and stay away from inlets, outlets, springs and pressure ridges. <a href="https://cpw.state.co.us/icefishingsafety" target="_blank" rel="noopener">CPW ice safety</a></div>` : ''}`;
    const more = `<div class="facts two"><div><b>${esc(SEASONNAME[w.season] || '')}</b><small>typical season now</small></div><div><b>${esc(w.noIceWhy === 'regs' ? 'Prohibited' : w.ice || '—')}</b><small>ice fishing${isX(w) ? '' : ' (CPW)'}</small></div></div>
    <p class="src">Typical ice season at ${w.el ? w.el.toLocaleString() + ' ft' : 'this elevation'}: ${esc(ICEWIN[b])}. This is a typical window for the elevation, not a live ice report.</p>
    ${storageHtml(w)}
    ${stockHtml(w)}`;
    const cond = `${top}${today ? topFlies(w) + goRow(w) : ''}${foldOf('flow', 'Ice, water level and stocking', '', more)}${foldOf('wx', 'Weather', wxShort(w), wxHtml(w))}`;
    return `<div class="hd"><div class="dHead"><button class="iconBtn" id="back" aria-label="Back to list"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <h2>${esc(w.name)}</h2><button class="iconBtn" id="favBtn" aria-pressed="${S.fav.has(w.id)}" aria-label="${S.fav.has(w.id) ? 'Remove from saved' : 'Save this water'}">${S.fav.has(w.id) ? '★' : '☆'}</button></div>
  <div class="meta">${esc(w.region)} · ${esc(w.type)}${topBadge(w) ? ' · ' + topBadge(w) : ''}<br><span class="stars">${stars(w.rating)}</span> ${w.rating}/5 quality · ${w.el ? w.el.toLocaleString() + ' ft' : ''}${w.acres ? ' · ' + w.acres.toLocaleString() + ' acres' : ''}</div></div>
  ${alertsHtml(al)}
  ${today ? `<div class="hero">${cond}</div>` : `<div class="hero slim">${foldOf('cond', "How's it fishing?", condShort(w), cond)}${goRow(w)}</div>`}
  ${ice}
  ${tabBar(w)}`;
  }
  function lakeTactics(w) {
    const T = S.lt,
      reps = (S.reports.items || {})[w.id] || [];
    let key = { freeze: 'fall', thaw: 'spring' }[w.season] || w.season,
      note = '';
    if (w.c.code === 'snow') {
      key = 'summer';
      note = 'When it thaws (typically July–September):';
    } else if (key === 'ice' && w.noIce) {
      key = 'spring';
      note = 'No ice fishing here. After ice-off:';
    }
    const groups = T ? T.order.filter(g => T.groups[g].species.some(s => (w.sp || []).includes(s))) : [];
    const sec = (title, arr) =>
      arr && arr.length
        ? `<p style="margin:8px 0 2px"><b>${title}</b></p><ul class="tight">${arr.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`
        : '';
    const shops = (w.shops && w.shops.length ? w.shops : ['local fly shop'])
      .map(
        s =>
          `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' ' + w.name + ' fishing report')}" target="_blank" rel="noopener">${esc(s)}</a>`,
      )
      .join(', ');
    return `<div class="sec">
  ${reps.length ? `<h3>Latest report</h3>${reps.map(r => `<div class="card"><b>${esc(r.source)}</b> <span class="src">· ${esc(r.date)}${r.verdict ? ' · ' + esc(VLABEL[r.verdict]) : ''}</span>${r.ice ? `<p style="margin:6px 0 0"><b style="display:inline">Ice:</b> ${esc(r.ice)}</p>` : ''}<p style="margin:6px 0">${esc(r.summary)}</p>${r.flies && r.flies.length ? `<div class="flies">${r.flies.map(x => `<span class="fly">${esc(x)}</span>`).join('')}</div>` : ''}${/^https:/.test(r.url) ? `<div class="links"><a href="${esc(r.url)}" target="_blank" rel="noopener">Read full report</a></div>` : ''}</div>`).join('')}` : `<div class="card"><b>No recent report for this lake.</b><p class="sub" style="margin:4px 0">Search: ${shops}</p></div>`}
  ${anglerHtml(w)}
  <h3>Tactics now: ${esc(SEASONNAME[w.season] || '')}</h3>${note ? `<p class="sub">${esc(note)}</p>` : ''}
  ${
    groups
      .slice(0, 5)
      .map(g => {
        const e = T.groups[g][key] || {};
        const body =
          (key === 'ice' ? sec('Ice', e.ice) : '') + sec('Fly', e.fly) + sec('Spin & bait', e.spin);
        return body ? `<div class="card"><b>${esc(T.groups[g].name)}</b>${body}</div>` : '';
      })
      .join('') || '<p class="sub">No species-specific tactics for this season.</p>'
  }
  ${w.tips && w.tips.length ? `<h3>On this lake</h3><ul class="tight">${w.tips.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
  <p class="src">Tactics are general for the species ${isX(w) ? 'listed' : 'CPW lists'} here and the typical season at this elevation. Bait, second rods and snagging are legal only where the regulations allow them.</p></div>`;
  }
  function lakeAccess(w) {
    if (isX(w))
      return `<div class="sec">${xPermit(w)}<h3>Getting there</h3><div class="card">${esc(w.access)}</div><div class="links">${navLinks(w.ll)}</div><div id="trailsHere"></div>
  ${w.priv ? '<div class="warn"><b>Some private shoreline:</b> stay on the public side and use the listed access.</div>' : ''}
  ${w.ramps && w.ramps.length ? `<h3>Boat ramps</h3><div class="card">${w.ramps.map(r => `<div class="seg"><span><b>${esc(r.n)}</b>${r.p ? `<br><small class="sub">${esc(r.p)}</small>` : ''}</span></div><div class="links" style="margin:-2px 0 8px">${navLinks(r.ll)}</div>`).join('')}</div>` : ''}
  ${w.acc && w.acc.length ? `<h3>Parking, camping and piers</h3><div class="card">${w.acc.map(r => `<div class="seg"><span><b>${esc(r.n)}</b><br><small class="sub">${esc(r.a)}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(r.ll)}</div>`).join('')}</div>` : ''}
  ${w.kind === 'alpine' ? '<div class="warn"><b>High lakes:</b> expect afternoon lightning in summer, snow on the trails into July and avalanche terrain in winter. ' + (cfg(w).griz(w) ? 'This is grizzly country, so carry bear spray.' : '') + '</div>' : ''}
  ${roadKey()}<p class="src">Ramps and facilities: ${esc(cfg(w).rampSrc)}.</p></div>`;
    const pts = (S.spots || []).filter(s => s.wc && s.wc === w.wc);
    return `<div class="sec"><h3>Getting there</h3><div class="card">${esc(w.access)}${w.p ? `<br><small class="sub">CPW property: ${esc(w.p)}${w.u && /^https:/.test(w.u) ? ` · <a href="${esc(w.u)}" target="_blank" rel="noopener">rules &amp; info</a>` : ''}</small>` : ''}</div>
  <div class="links">${navLinks(w.ll)}</div><div id="trailsHere"></div>
  ${w.ramps && w.ramps.length ? `<h3>Boat ramps</h3><div class="card">${w.ramps.map(r => `<div class="seg"><span><b>${esc(r.n || r.p)}</b><br><small class="sub">${esc(r.p || '')}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(r.ll)}</div>`).join('')}</div>` : ''}
  ${pts.length ? `<h3>CPW access points</h3><div class="card">${pts.map(s => `<div class="seg"><span><b>${esc(s.p || s.n)}</b><br><small class="sub">Access ${esc(s.a || '?')} · pressure ${esc(s.pr || '?')} · boating ${esc(s.b || '?')}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(s.ll)}</div>`).join('')}</div>` : ''}
  <div class="card"><b>From CPW:</b> boating ${esc(w.b || '?')} · access ${esc((w.a || '?').toLowerCase())} · pressure ${esc((w.pr || '?').toLowerCase())}${w.st && w.st !== 'No' ? ' · stocked (' + esc(w.st.toLowerCase()) + ')' : ''}</div>
  ${w.kind === 'alpine' ? '<div class="warn"><b>High lakes:</b> afternoon lightning is common in summer, snow lingers on trails into July, and winter approaches cross avalanche terrain. Wilderness rules apply in many basins.</div>' : ''}
  ${roadKey()}
  <p class="src">State parks need a park pass; State Wildlife Areas need a license or SWA pass. Some water-supply reservoirs have their own permits and seasons.</p></div>`;
  }
  function lakeRegsTab(w) {
    if (isX(w)) return xRegs(w);
    const regs = (w.rg || []).map(i => S.lakeRegs[i]).filter(Boolean);
    return `<div class="sec"><h3>CPW special regulations</h3>
  ${regs.length ? regs.map(r => `<div class="card"><b>${esc(r.water)}</b>${r.area ? `<p class="sub" style="margin:2px 0 6px">${esc(r.area)}</p>` : ''}<ul class="tight">${r.regs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('') : '<div class="card">No special regulations are mapped for this lake. <b>Statewide regulations apply</b> (bag/possession limits, license required).</div>'}
  <p class="src">CPW's official wording from the Colorado Fishing Atlas, refreshed with each data update. Regulations change every April 1: check the current <a href="https://cpw.state.co.us/fishing" target="_blank" rel="noopener">CPW fishing brochure</a>.</p>
  <h3>Good to know</h3><ul class="tight"><li>License required for anglers 16+; a second-rod stamp lets you fish two lines where allowed.</li><li>Boats must be inspected for aquatic nuisance species at most reservoirs.</li><li>Ice shelters and vehicles on the ice may have their own rules at state parks.</li></ul></div>`;
  }
  function lakeAbout(w) {
    return `<div class="sec"><p>${esc(w.summary)}</p>
  <div class="card"><b>Best time:</b> ${esc(w.best)}<br><b>Fish${isX(w) ? '' : ' (CPW)'}:</b> ${esc((w.sp || []).join(', ') || 'not listed')}<br><b>Elevation:</b> ${w.el ? w.el.toLocaleString() + ' ft' : '—'}${w.acres ? ' · <b>Size:</b> about ' + w.acres.toLocaleString() + ' acres' : ''}${w.depth ? ' · <b>Deepest:</b> about ' + w.depth + ' ft' : ''}</div>
  <h3>Quality rating: ${w.rating}/5</h3><p class="sub">Our opinion, based on fish size and numbers, access and pressure. It isn't an official grade.</p>
  ${w.shops && w.shops.length ? `<h3>Local shops</h3><div class="links">${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' ' + stName(w))}" target="_blank" rel="noopener">${esc(s)}</a>`).join('')}</div>` : ''}
  <h3>Open this spot in</h3><div class="links">${navLinks(w.mid, 14)}</div>
  <p class="src" style="margin-top:14px">${isX(w) ? esc(cfg(w).aboutLake) : 'Outline, species, ice-fishing flag and regulations: CPW Colorado Fishing Atlas. Storage: Colorado DWR.'} Typical ice seasons are estimates by elevation.</p></div>`;
  }
  /* ------------------------------------------------------------------ species & sizes */
  const FISHKIND = {
    small: 'a small stream',
    river: 'a river this size',
    tail: 'a tailwater',
    lake: 'a mountain lake or reservoir',
    alpine: 'a high alpine lake',
    warm: 'a low-elevation reservoir',
  };
  const fmtNum = v => String(Math.round(v * 100) / 100);
  // other states share the species cards but have their own native status, notes and records
  // the biggest one on record from a water: [inches, pounds, year, kind of record, 1 if it only says which river, fish measured]
  const BIGKIND = {
    r: 'state record',
    m: 'Wyoming Master Angler award',
    h: 'Colorado Master Angler list, before 2020',
    s: 'state survey',
    c: 'read off a state survey chart',
  };
  const bigSize = x =>
    (x[3] === 'c' ? 'about ' : '') +
    [x[0] ? fmtNum(x[0]) + ' in' : '', x[1] ? fmtNum(x[1]) + ' lb' : ''].filter(Boolean).join(', ');
  const bigOne = x =>
    `<b>${bigSize(x)}</b> <span class="sub">(${[x[2] || '', x[3] === 's' && x[5] ? `state surveys of ${x[5].toLocaleString()} fish` : BIGKIND[x[3]]].filter(Boolean).join(', ')})</span>`;
  function bigLine(rows, river) {
    if (!rows || !rows.length) return '<div class="fbig sub">No record of the biggest one here yet.</div>';
    const own = rows.filter(x => !x[4]),
      wide = rows.filter(x => x[4]),
      svy = own.length && own.every(x => x[3] === 's' || x[3] === 'c');
    return `<div class="fbig">${own.length ? `<div>${svy ? 'Biggest in state surveys here' : 'Biggest on record here'}: ${own.map(bigOne).join(' and ')}</div>` : ''}${wide.length ? `<div>Biggest from anywhere on the ${esc(river || 'river')}: ${wide.map(bigOne).join(' and ')}</div>` : ''}</div>`;
  }
  // small lakes and streams: one file per state, only loaded when a dot or stream is tapped
  const bigP = {};
  const bigSmall = st =>
    bigP[st] ||
    (bigP[st] = fetchJSON(`data/big/${st.toLowerCase()}.json`).catch(() => {
      delete bigP[st];
      return {};
    }));
  let bigN = 0;
  function bigSlot(st, name, ll, lake) {
    const id = 'bs' + ++bigN,
      la = ll.lat || ll[0],
      lo = ll.lng || ll[1],
      cap = lake ? 0.03 : 0.15;
    bigSmall(st).then(B => {
      const at = (B[name] || [])
          .map(x => [Math.hypot(x[0] - la, (x[1] - lo) * 0.7), x])
          .filter(x => x[0] < cap)
          .sort((a, b) => a[0] - b[0])
          .slice(0, lake ? 1 : 99),
        el = document.getElementById(id);
      if (!at.length || !el) return;
      const nm = Object.assign({ sunfish: 'Sunfish' }, allSp()),
        top = {};
      for (const [, x] of at) for (const [k, v] of x[2]) if (!top[k] || v[0] > top[k][0]) top[k] = v;
      el.innerHTML = `<div class="bigs"><b>${lake ? 'Biggest on record here' : 'Biggest on record on this stream, within about 10 miles'}</b>${Object.entries(
        top,
      )
        .sort((a, b) => b[1][0] - a[1][0])
        .map(([k, x]) => `<div>${esc(nm[k] || k)}: ${bigOne(x)}</div>`)
        .join('')}</div>`;
      const p = map._popup;
      if (p && p.isOpen()) {
        p._updateLayout();
        p._updatePosition();
        p._adjustPan();
      }
    });
    return `<div id="${id}"></div>`;
  }
  const fishBooks = {};
  function fishBook(w) {
    if (!isX(w)) return S.fish;
    const st = stOf(w),
      X = S.fishBy[st];
    if (!S.fish || !X) return null;
    if (!fishBooks[st]) {
      const sp = {};
      for (const k of new Set([...Object.keys(S.fish.sp), ...Object.keys(X.sp)])) {
        const base = S.fish.sp[k],
          o = X.sp[k] || {};
        sp[k] = Object.assign({}, base, base && !X.sp[k] ? { rec: {} } : {}, base ? { note: '' } : {}, o);
      }
      fishBooks[st] = { sp, src: {}, asof: X.asof || S.fish.asof, w: X.w };
    }
    return fishBooks[st];
  }
  function tabFish(w) {
    const F = fishBook(w),
      d = F && F.w && F.w[w.id],
      wy = isX(w);
    if (!d || !d.f.length)
      return `<div class="sec"><p class="sub">${F ? 'No fish list for this water yet.' : "The fish list didn't load. Check your connection and open this tab again."}</p></div>`;
    const B = S.big && (S.big.w[w.id] || {}),
      extra = B ? Object.keys(B).filter(k => !d.f.some(f => f[0] === k)) : [];
    const cite = k =>
      F.src[k]
        ? ` <a class="cite" href="${esc(F.src[k][1])}" target="_blank" rel="noopener">${esc(F.src[k][0])}</a>`
        : '';
    const scale = Math.max(20, ...d.f.map(([k]) => (F.sp[k].sz[d.k] || [0, 0, 0])[2])) * 1.1;
    const pct = v => ((v / scale) * 100).toFixed(1) + '%';
    const card = ([k, main, sub]) => {
      const s = F.sp[k],
        z = s.sz[d.k],
        r = s.rec || {};
      const same = r.lb && r.inch && r.lb[1] === r.inch[1] && r.lb[2] === r.inch[2];
      const rec = same
        ? `${fmtNum(r.inch[0])} in, ${fmtNum(r.lb[0])} lb (${r.lb[1]}, ${esc(r.lb[2])})`
        : [
            r.lb ? `${fmtNum(r.lb[0])} lb (${r.lb[1]}, ${esc(r.lb[2])})` : '',
            r.inch ? `${fmtNum(r.inch[0])} in, caught and released (${r.inch[1]}, ${esc(r.inch[2])})` : '',
          ]
            .filter(Boolean)
            .join(' · ');
      return `<div class="card fish"><div><b>${esc(sub || s.n)}</b>${main ? '' : wy ? ' <span class="sub">· also found here</span>' : ' <span class="sub">· also listed by CPW</span>'}</div>
      ${
        z
          ? `<div class="fbar" aria-hidden="true"><i style="left:${pct(z[0])};width:${pct(z[1] - z[0])}"></i><u style="left:${pct(z[2])}"></u></div>
      <div class="fsz"><b>${z[0]}–${z[1]} in</b> is typical · <b>${z[2]} in+</b> is a big one here</div>`
          : ''
      }
      ${B ? bigLine(B[k], S.big.river && S.big.river[w.id]) : ''}
      <div class="sub">${esc(s.id)}</div>
      <div class="fmeta"><span>${esc(s.nat)}</span><span>Spawns: ${esc(s.sp)}</span></div>
      ${s.note ? `<div class="fmeta">${esc(s.note)}</div>` : ''}
      ${rec ? `<div class="frec">${esc(stName(w))} record: ${rec}</div>` : ''}</div>`;
    };
    const items = [
      w.gm
        ? `<li><b>Gold Medal water.</b> CPW only gives this status where its surveys keep finding at least 60 lb of trout per acre and an average of 12 or more trout of 14 in or longer per acre.${cite('gm')}</li>`
        : '',
      ...d.n.map(([t, k]) => `<li>${esc(t)}${cite(k)}</li>`),
      wy && w.rib === 'blue'
        ? `<li><b>${esc(cfg(w).ribName || 'Blue Ribbon')} water.</b> ${esc(cfg(w).ribNote)}</li>`
        : '',
      d.r.length ? `<li><b>State records from here:</b> ${d.r.map(esc).join('; ')}.${cite('rec')}</li>` : '',
      d.st.length ? `<li>CPW stocks ${esc(d.st.join(' and '))} here.</li>` : '',
    ]
      .filter(Boolean)
      .join('');
    return `<div class="sec">
  ${items ? `<h3>On this water</h3><ul class="tight">${items}</ul>` : ''}
  <h3>What lives here</h3>
  <p class="sub">Each bar shows what's typical for ${FISHKIND[d.k]}, and the tick mark shows what counts as a big one. They're a general guide${d.n.length || d.r.length || w.gm ? ', and the notes above are about this water' : ''}.</p>
  ${d.f.map(card).join('')}
  ${extra.length ? `<h3>Also on record here</h3><p class="sub">Not on the usual fish list for this water, but they've been caught or netted here.</p><div class="card fish">${extra.map(k => `<div class="xbig"><b>${esc((F.sp[k] && F.sp[k].n) || allSp()[k] || (k === 'sunfish' ? 'Sunfish (type not given)' : k))}</b>${bigLine(B[k], S.big.river && S.big.river[w.id])}</div>`).join('')}</div>` : ''}
  ${B ? `<p class="src">Biggest fish: ${S.big.src[stOf(w) || 'CO'].map(([n, u]) => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a>`).join(', ')}. Plenty of bigger fish get caught and never reported.</p>` : ''}
  ${d.sv ? `<div class="card">CPW has a fish survey for this water with measured lengths. Look for <b>${esc(d.sv)}</b> in <a href="https://cpw.widencollective.com/portals/2xfhhjnf/FisherySurveySummaries" target="_blank" rel="noopener">CPW Fishery Survey Summaries</a>.</div>` : ''}
  ${wy ? `<p class="src">Species: ${esc(w.area === 'ynp' ? 'National Park Service' : w.area === 'res' ? 'tribal and state sources' : cfg(w).fishSrc)}. Records: <a href="${esc(cfg(w).recUrl)}" target="_blank" rel="noopener">${esc(cfg(w).ag)} state records</a> (${esc(F.asof)}).</p>` : ''}
  <p class="src"${wy ? ' hidden' : ''}>Species: ${w.isLake ? 'CPW Colorado Fishing Atlas' : 'our river guide plus every species the CPW Colorado Fishing Atlas lists along this reach'}. Records: <a href="https://cpw.state.co.us/fishing/awards-and-records" target="_blank" rel="noopener">CPW state record tables</a> (${esc(F.asof)}); length records are fish measured and released.</p></div>`;
  }
  function tabFor(k, w) {
    if (w.isLake)
      return (
        { flies: lakeTactics, fish: tabFish, access: lakeAccess, regs: lakeRegsTab, about: lakeAbout }[k] ||
        lakeTactics
      )(w);
    return (
      { flies: tabFlies, fish: tabFish, access: tabAccess, regs: tabRegs, about: tabAbout }[k] || tabFlies
    )(w);
  }

  /* ------------------------------------------------------------------ panel */
  let panelState = 'mid';
  const foldList = () => {
    if (innerWidth < 900 && panelState === 'mid') setPanel('min');
    if (S.stOpen) {
      S.stOpen = false;
      buildChips();
    }
  };
  map.on('dragstart', foldList);
  // Slides the panel: 'min' is folded, 'mid' is half, 'full' is all the way up.
  function setPanel(s) {
    panelState = s;
    if (is3d()) setTimeout(() => v3.repad(), 260);
    const p = $('#panel');
    p.classList.toggle('full', s === 'full');
    p.classList.toggle('min', s === 'min');
  }
  // Computers only: hide the sidebar so the map gets the whole window. Opening a river, lake or trail brings it back.
  function setSide(open) {
    document.documentElement.classList.toggle('side0', !open);
    $('#panel').inert = $('#modes').inert = !open && innerWidth >= 900;
    const b = $('#sideBtn');
    b.setAttribute('aria-expanded', open);
    b.setAttribute('aria-label', open ? 'Hide the sidebar' : 'Show the sidebar');
    b.title = b.getAttribute('aria-label');
    if (is3d()) setTimeout(() => v3.repad(), 260);
  }
  document.head.append(
    Object.assign(document.createElement('style'), {
      textContent: `#sideBtn{display:none}
@media(min-width:900px){
#sideBtn{display:grid;place-items:center;position:fixed;z-index:24;left:420px;top:50%;width:26px;height:64px;margin-top:-32px;padding:0;border:0;border-radius:0 12px 12px 0;background:var(--card);color:var(--ink);box-shadow:3px 0 10px rgba(0,0,0,.18);cursor:pointer}
#sideBtn svg{transition:transform .28s ease}html.side0 #sideBtn svg{transform:rotate(180deg)}
#panel,#modes,#sideBtn,#top,#chips,#roadLegend{transition:transform .28s ease,left .28s ease}
html.side0 #panel#panel,html.side0 #modes{transform:translateX(-440px)}
html.side0 #sideBtn{left:0}html.side0 #top{left:10px}html.side0 #chips{left:0}html.side0 #roadLegend#roadLegend,html.side0 #fishSheet{left:10px}}`,
    }),
  );
  $('#panel').insertAdjacentHTML(
    'afterend',
    '<button id="sideBtn" aria-controls="panel"><svg width="14" height="22" viewBox="0 0 14 22" aria-hidden="true"><path d="M10 4 4 11l6 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>',
  );
  $('#sideBtn').onclick = () => {
    const open = document.documentElement.classList.contains('side0');
    LS.set('side0', !open);
    setSide(open);
  };
  setSide(!LS.get('side0'));
  addEventListener('resize', () => setSide(!document.documentElement.classList.contains('side0')));
  // Redraws the panel at the bottom: a trail, a water, or the list, whichever is open.
  function renderPanel(keepScroll) {
    const body = $('#body'),
      y = body.scrollTop;
    $('#panel').classList.toggle('det', !!(S.sel || S.trail));
    $('#panel').classList.toggle('today', S.mode === 'today' && !S.sel && !S.trail);
    body.innerHTML = S.trail ? renderTrail(S.trail) : S.sel ? renderDetail() : renderList();
    if (keepScroll) body.scrollTop = y;
    else body.scrollTop = 0;
    S.trail ? bindTrail(S.trail) : bindPanel();
  }
  function bindPanel() {
    const body = $('#body');
    const ffc = $('#ffClear');
    if (ffc) ffc.onclick = () => setFish({ g: '', sp: '', min: 0 });
    const sel = $('#sortSel');
    if (sel)
      sel.onchange = e => {
        S.sort = e.target.value;
        if (S.sort === 'near' && !S.me) locate();
        renderPanel();
      };
    body.querySelectorAll('.wrow[data-id]').forEach(b => (b.onclick = () => openWater(b.dataset.id)));
    body
      .querySelectorAll('[data-pingo]')
      .forEach(b => (b.onclick = () => goPin(S.pins.find(p => p.id === +b.dataset.pingo))));
    const more = $('#moreBtn');
    if (more)
      more.onclick = () => {
        S.showN = (S.showN || 80) + 80;
        renderPanel(true);
      };
    body.querySelectorAll('[data-more]').forEach(
      b =>
        (b.onclick = () => {
          S.more = S.more || {};
          S.more[b.dataset.more] = (S.more[b.dataset.more] || 8) + 20;
          renderPanel(true);
        }),
    );
    const nm = $('#nearMe');
    if (nm) nm.onclick = () => locate();
    body.querySelectorAll('.fold').forEach(
      d =>
        (d.ontoggle = () => {
          S.open = S.open || {};
          S.open[S.sel + d.dataset.f] = d.open;
        }),
    );
    body.querySelectorAll('[data-tabgo]').forEach(
      b =>
        (b.onclick = () => {
          const t = body.querySelector(`.tab[data-tab=${b.dataset.tabgo}]`);
          t.click();
          setPanel('full');
          setTimeout(() => t.scrollIntoView({ block: 'start', behavior: 'smooth' }), 60);
        }),
    );
    const back = $('#back');
    if (back)
      back.onclick = () => {
        layerWay.clearLayers();
        history.replaceState(null, '', location.pathname);
        const prev = S.sel;
        S.sel = null;
        if (S.mode === 'today') drawWaters();
        else redrawWater(prev);
        renderPanel();
        applyLayers();
      };
    const sh = $('#shareBtn');
    if (sh) sh.onclick = () => shareWater(S.byId[S.sel]);
    const fav = $('#favBtn');
    if (fav)
      fav.onclick = () => {
        S.fav.has(S.sel) ? S.fav.delete(S.sel) : S.fav.add(S.sel);
        LS.set('fav', [...S.fav]);
        renderPanel(true);
      };
    body.querySelectorAll('.tab').forEach(
      t =>
        (t.onclick = () => {
          S.tab = t.dataset.tab;
          $('#tabBody').innerHTML = tabFor(S.tab, S.byId[S.sel]);
          body.querySelectorAll('.tab').forEach(x => x.setAttribute('aria-selected', x === t));
          bindPanelInner();
          applyLayers();
        }),
    );
    bindPanelInner();
  }
  function bindPanelInner() {
    $('#body')
      .querySelectorAll('[data-go]')
      .forEach(
        a =>
          (a.onclick = e => {
            e.preventDefault();
            openWater(a.dataset.go);
          }),
      );
    $('#body')
      .querySelectorAll('[data-zoom]')
      .forEach(
        b =>
          (b.onclick = () => {
            map.fitBounds(L.latLngBounds(JSON.parse(b.dataset.zoom)).pad(0.3));
            if (innerWidth < 900) setPanel('min');
          }),
      );
    if ($('#waysIn')) fillWaysIn(S.byId[S.sel]);
    if ($('#trailsHere')) fillTrails();
    $('#body')
      .querySelectorAll('[data-post]')
      .forEach(b => (b.onclick = () => postSheet(S.byId[b.dataset.post])));
  }
  // drag handle for the bottom sheet
  (() => {
    const g = $('#grab');
    let y0 = null,
      moved = false;
    g.addEventListener('pointerdown', e => {
      y0 = e.clientY;
      moved = false;
      g.setPointerCapture(e.pointerId);
    });
    g.addEventListener('pointermove', e => {
      if (y0 != null && Math.abs(e.clientY - y0) > 8) moved = true;
    });
    g.addEventListener('pointerup', e => {
      if (y0 == null) return;
      const dy = e.clientY - y0;
      y0 = null;
      if (!moved) {
        setPanel(panelState === 'full' ? 'mid' : panelState === 'mid' ? 'full' : 'mid');
        return;
      }
      if (dy < -40) setPanel(panelState === 'min' ? 'mid' : 'full');
      else if (dy > 40) setPanel(panelState === 'full' ? 'mid' : 'min');
    });
  })();

  /* ------------------------------------------------------------------ search */
  // "20 inch browns", "golden trout", "bass 18 in"
  const SLANG = {
    grayling: 'grayling',
    brookies: 'brook',
    browns: 'brown',
    bows: 'rainbow',
    rainbows: 'rainbow',
    cutts: 'cutthroat',
    cutties: 'cutthroat',
    cutthroats: 'cutthroat',
    lakers: 'laker',
    mackinaw: 'laker',
    macks: 'laker',
    goldens: 'golden',
    smallies: 'smallmouth',
    largies: 'largemouth',
    muskie: 'tigermuskie',
    musky: 'tigermuskie',
    ling: 'burbot',
    kings: 'chinook',
    'king salmon': 'chinook',
    'silver salmon': 'coho',
    'brown trout': 'brown',
    'rainbow trout': 'rainbow',
    whitefish: 'whitefish',
    crappies: 'crappie',
    perch: 'perch',
    pike: 'pike',
    walleyes: 'walleye',
    catfish: 'g:cat',
    cats: 'g:cat',
    bass: 'g:bass',
    panfish: 'g:bass',
    trout: 'g:trout',
    salmon: 'g:trout',
    char: 'g:trout',
  };
  function parseFish(q) {
    q = q.replace(/greyling/g, 'grayling');
    const m =
        q.match(/\b(\d{1,2})\s*(\+|"|”|in\b|inch(es)?\b|inchers?\b)/) ||
        q.match(/^(\d{2})\s+\D|\D\s(\d{2})$/),
      min = m ? +(m[1] || m[2]) : 0;
    const r = q
      .replace(/\d+\s*(\+|"|”|in\b|inch(es)?\b|inchers?\b)?/g, ' ')
      .replace(/\b(with|over|big|bigger|than|and|up|or|fish|waters?|for|a|the)\b/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
    let f = null;
    const names = allSp();
    if (!r) f = m && /[a-z"”+]/.test(q) ? {} : null;
    else if (SLANG[r]) f = SLANG[r].startsWith('g:') ? { g: SLANG[r].slice(2) } : { sp: SLANG[r] };
    else {
      const sub = SUBS.find(n => n.toLowerCase().startsWith(r) && r.length > 5);
      const k = Object.keys(names).find(k => {
        const n = names[k].toLowerCase();
        return n === r || n + 's' === r || (r.length > 3 && n.startsWith(r));
      });
      if (sub && !(k && names[k].toLowerCase() === r))
        f = { sp: (sub[0] === 'S' ? 'snake' : 'cutthroat') + '|' + sub };
      else if (k) f = { sp: k };
    }
    if (!f) return null;
    const old = S.ff;
    S.ff = { g: '', sp: '', min, ...f };
    const o = { f: S.ff, t: fishText(), n: filtered().length };
    S.ff = old;
    return o.n ? o : null;
  }
  function searchIdx(q) {
    q = q.toLowerCase().trim();
    if (q.length < 2) return [];
    const out = [],
      pf = parseFish(q);
    if (pf) out.push({ k: 'f', f: pf.f, t: pf.t, s: pf.n + ' waters. Tap to filter the map' });
    for (const w of S.all)
      if (
        (
          w.name +
          ' ' +
          w.river.join(' ') +
          ' ' +
          w.region +
          (w.isLake ? ' lake reservoir ' + (w.sp || []).join(' ') : '')
        )
          .toLowerCase()
          .includes(q)
      )
        out.push({
          k: 'w',
          id: w.id,
          t: w.name,
          s: (w.isLake ? (w.kind === 'alpine' ? 'Alpine lake · ' : 'Lake · ') : '') + w.region,
        });
    for (const [id, v] of Object.entries(S.usgsSites))
      if (v[0].toLowerCase().includes(q))
        out.push({ k: 'g', id, t: v[0], s: 'USGS gauge', ll: [v[1], v[2]] });
    for (const s of S.spots || [])
      if (((s.p || '') + ' ' + (s.w || '')).toLowerCase().includes(q))
        out.push({
          k: 's',
          t: s.p || s.n,
          s: s.st
            ? s.t === 'Access'
              ? (s.w || '') + ` · ${SC[s.st].n} access`
              : `${SC[s.st].n} lake`
            : (s.w || '') + ' · CPW access',
          ll: s.ll,
        });
    if (S.trNames && !pf) {
      let n = 0;
      for (const x of S.trNames)
        if (x[1].toLowerCase().includes(q)) {
          out.push({
            k: 't',
            i: x[0],
            c: x[2],
            t: trName({ n: x[1] }),
            s: `Trail, ${x[3]} mi, ${STATES[x[4]].n}`,
          });
          if (++n > 5) break;
        }
    }
    for (const p of S.pins)
      if ((p.n + ' ' + p.note).toLowerCase().includes(q)) out.unshift({ k: 'p', p, t: p.n, s: 'My spot' });
    if (S.restNames && !pf)
      for (const x of S.restNames)
        if (x[0].toLowerCase().includes(q)) {
          out.push({
            k: 's',
            t: x[0],
            s:
              STATES[stAt([x[1], x[2]])].n +
              ' lake, ' +
              ['no fish records', 'fish seen here', 'listed as unsuitable'][x[3]],
            ll: [x[1], x[2]],
          });
          if (out.length > 60) break;
        }
    return out.slice(0, 25);
  }
  $('#search').addEventListener('input', async e => {
    loadSpots();
    LIVE_ST.forEach(loadSpotsX);
    if (!S.restNames && !loadRest.nm) {
      loadRest.nm = 1;
      fetchJSON('data/all/names.json')
        .then(x => {
          S.restNames = x;
          const q = $('#search');
          if (q.value) q.dispatchEvent(new Event('input'));
        })
        .catch(() => {
          loadRest.nm = 0;
        });
      fetchJSON('data/trails/names.json')
        .then(x => {
          S.trNames = x;
          const q = $('#search');
          if (q.value) q.dispatchEvent(new Event('input'));
        })
        .catch(() => {});
    }
    const r = searchIdx(e.target.value),
      box = $('#results');
    box.innerHTML = r
      .map((x, i) => `<button data-i="${i}"><b>${esc(x.t)}</b><small>${esc(x.s)}</small></button>`)
      .join('');
    box.style.display = r.length ? 'block' : 'none';
    box.onclick = ev => {
      const b = ev.target.closest('button');
      if (!b) return;
      const x = r[+b.dataset.i];
      box.style.display = 'none';
      $('#search').value = '';
      if (x.k === 'f') {
        setMode('explore', false);
        history.replaceState(null, '', location.pathname);
        setFish(x.f);
        return setPanel('mid');
      }
      if (x.k === 'p') {
        setMode('explore', false);
        return goPin(x.p);
      }
      if (x.k === 't') {
        setMode('explore', false);
        S.sel = null;
        trTile(x.c).then(() => {
          const T = TRAILS.get(x.i);
          if (T) openTrail(T);
        });
        return;
      }
      if (x.k === 'w') openWater(x.id);
      else {
        setMode('explore', false);
        map.setView(x.ll, 14);
        if (innerWidth < 900) setPanel('min');
      }
    };
  });
  $('#search').addEventListener('blur', () => setTimeout(() => ($('#results').style.display = 'none'), 200));

  /* ------------------------------------------------------------------ hiking trails */
  /* data/trails/<lat>_<lng>.json, one file per square degree (built by _build/st/trails.py)
   trail: [id, name, number, uses, who runs it, miles one way, miles with branches, loop, [climb, drop, low, high, heights in tens of feet], lakes, streams, lines]
   lake: [name, fish on record, mile (-1 unknown), lat, lng, water id]; miles count from the low end, where the first line starts */
  let trIx = null;
  const trP = {},
    TRAILS = new Map();
  const trIndex = () =>
    trIx ||
    (trIx = fetchJSON('data/trails/index.json').then(
      x => new Set(x.tiles),
      () => {
        trIx = null;
        return null;
      },
    ));
  const trTile = async k => {
    const ix = await trIndex();
    if (!ix || !ix.has(k)) return [];
    return (
      trP[k] ||
      (trP[k] = fetchJSON(`data/trails/${k}.json`, { timeout: 40000 }).then(
        a =>
          a.map(r => {
            let T = TRAILS.get(r[0]);
            if (!T) {
              T = {
                i: r[0],
                n: r[1],
                no: r[2],
                use: r[3],
                who: r[4],
                mi: r[5],
                tot: r[6],
                loop: r[7],
                e: r[8],
                W: r[9],
                S: r[10],
                raw: r[11],
              };
              TRAILS.set(T.i, T);
            }
            return T;
          }),
        () => {
          trP[k] = null;
          return [];
        },
      ))
    );
  };
  const trLines = T =>
    T.g ||
    (T.g = T.raw.map(f => {
      let y = 0,
        x = 0;
      const o = [];
      for (let i = 0; i < f.length; i += 2) {
        y += f[i];
        x += f[i + 1];
        o.push([y / 1e5, x / 1e5]);
      }
      return o;
    }));
  const trName = T =>
    !T.n
      ? T.no
        ? 'Trail ' + T.no
        : 'Unnamed trail'
      : /trail|path|loop|route|road|cutoff|greenway|walk|track/i.test(T.n)
        ? T.n
        : T.n + ' Trail';
  const TRWHO = { FS: 'Forest Service', USFS: 'Forest Service', NPS: 'National Park Service', BLM: 'BLM' };
  const trLook = () =>
    isSat()
      ? { color: '#ffd592', weight: 2, dashArray: '5 5', opacity: 0.95 }
      : { color: '#7b3f12', weight: 2, dashArray: '5 5', opacity: 0.85 };
  const kFt = v => Math.round(v).toLocaleString();
  async function loadTrails() {
    const b = map.getBounds();
    for (let i = Math.floor(b.getSouth()); i <= Math.floor(b.getNorth()); i++)
      for (let j = Math.floor(b.getWest()); j <= Math.floor(b.getEast()); j++) {
        const l = await trTile(i + '_' + j);
        if (l.drawn) continue;
        l.drawn = 1;
        let n = 0;
        for (const T of l) {
          if (T.line) continue;
          const g = trLines(T);
          T.line = L.polyline(g, { ...trLook(), interactive: false, smoothFactor: 1.2 });
          T.line.tr = T;
          small(layerTrails, T.line, null, g, 1);
          if (++n % 250 === 0) await new Promise(r => setTimeout(r));
        }
        if (is3d()) v3.smalls();
      }
  }
  // the trail under a tap, if one is within a fingertip
  function trailAt(ll) {
    if (!map.hasLayer(layerTrails)) return null;
    const q = map.latLngToLayerPoint(ll),
      c = [ll.lat, ll.lng],
      pad = 0.004;
    let best = null,
      bd = 11;
    for (const T of TRAILS.values()) {
      if (!T.line) continue;
      const o = T.box || (T.box = boxOf(T.g));
      if (c[0] < o[0] - pad || c[0] > o[2] + pad || c[1] < o[1] - pad || c[1] > o[3] + pad) continue;
      for (const l of T.g)
        for (let i = 1; i < l.length; i++) {
          if (Math.abs(l[i][0] - c[0]) > 0.03 && Math.abs(l[i - 1][0] - c[0]) > 0.03) continue;
          const d = L.LineUtil.pointToSegmentDistance(
            q,
            map.latLngToLayerPoint(l[i - 1]),
            map.latLngToLayerPoint(l[i]),
          );
          if (d < bd) {
            bd = d;
            best = T;
          }
        }
    }
    return best;
  }
  function drawTrailSel() {
    layerTrailSel.clearLayers();
    const T = S.trail;
    if (!T) return;
    const g = trLines(T);
    layerTrailSel
      .addLayer(L.polyline(g, { color: '#fff', weight: 8, opacity: 0.9, interactive: false }))
      .addLayer(L.polyline(g, { color: '#c2410c', weight: 4, opacity: 1, interactive: false }));
    if (!T.loop)
      layerTrailSel.addLayer(
        L.circleMarker(g[0][0], {
          radius: 6,
          color: '#fff',
          weight: 2,
          fillColor: '#c2410c',
          fillOpacity: 1,
          interactive: false,
        }),
      );
  }
  function openTrail(T, fit = true) {
    setSide(true);
    map.closePopup();
    S.trail = T;
    drawTrailSel();
    renderPanel();
    setPanel('mid');
    if (is3d()) v3.smalls();
    if (fit)
      map.fitBounds(L.latLngBounds(trLines(T).flat()).pad(0.12), {
        maxZoom: 15,
        paddingTopLeft: innerWidth >= 900 ? [430, 80] : [10, 120],
        paddingBottomRight: innerWidth >= 900 ? [20, 20] : [10, midPad()],
      });
  }
  function closeTrail(draw) {
    if (!S.trail) return;
    S.trail = null;
    layerTrailSel.clearLayers();
    if (is3d()) v3.smalls();
    if (draw) renderPanel();
  }
  // Hiking time: 30 minutes a mile plus 30 minutes per 1,000 ft of climb.
  const trTime = T => {
    const m = T.mi * 30 + (T.e ? T.e[0] * 0.03 : 0),
      r = Math.max(5, m < 60 ? Math.round(m / 5) * 5 : Math.round(m / 15) * 15);
    return r < 60 ? r + ' min' : r % 60 ? `${Math.floor(r / 60)} h ${r % 60} min` : r / 60 + ' h';
  };
  const miFmt = m => (m < 10 ? m.toFixed(1) : String(Math.round(m)));
  function trChart(T) {
    if (!T.e || T.e[4].length < 3) return '';
    const h = T.e[4].map(v => v * 10),
      lo = Math.min(...h),
      hi = Math.max(...h, lo + 200),
      W = 340,
      H = 92,
      x = i => 4 + (i / (h.length - 1)) * (W - 8),
      y = v => 12 + (1 - (v - lo) / (hi - lo)) * (H - 20),
      at = f => {
        const p = f * (h.length - 1),
          i = Math.min(h.length - 2, Math.floor(p));
        return h[i] + (h[i + 1] - h[i]) * (p - i);
      };
    const pts = h.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    const dots = T.W.filter(w => w[2] >= 0)
      .slice(0, 12)
      .map(w => {
        const f = Math.min(1, w[2] / T.mi);
        return `<circle cx="${(4 + f * (W - 8)).toFixed(1)}" cy="${y(at(f)).toFixed(1)}" r="5" fill="${w[1] ? '#2b7bbb' : '#fff'}" stroke="${w[1] ? '#fff' : '#7d8791'}" stroke-width="2"/>`;
      })
      .join('');
    return `<svg viewBox="0 0 ${W} ${H}" class="trCh" role="img" aria-label="Elevation from ${kFt(T.e[2])} to ${kFt(T.e[3])} feet"><path d="M4,${H - 4} L${pts.replace(/ /g, ' L')} L${W - 4},${H - 4}Z" fill="#c2410c" opacity=".16"/><polyline points="${pts}" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-linejoin="round"/>${dots}</svg>
  <div class="scaleLbl"><span>${T.loop ? 'Start' : 'Low end'}, ${kFt(h[0])} ft</span><span>${miFmt(T.mi)} mi, ${kFt(h[h.length - 1])} ft</span></div>${dots ? '<p class="src" style="margin:2px 0 0">Blue dots are lakes with fish on record.</p>' : ''}`;
  }
  const trFacts = T =>
    `${miFmt(T.mi)} mi${T.loop ? ' loop' : ' one way'}${T.e ? (T.e[0] < 50 ? ', mostly flat' : `, climbs ${kFt(T.e[0])} ft`) : ''}`;
  function renderTrail(T) {
    const g = trLines(T),
      start = g[0][0],
      m = now().getMonth(),
      hi = T.e ? T.e[3] : 0,
      W = T.W.slice().sort((a, b) => b[1] - a[1]),
      moto = T.use.includes('m');
    const snow =
      hi > 7500 && (m >= 10 || m <= 4)
        ? 'Expect snow on this trail now. Check the avalanche forecast before you go.'
        : hi > 10500 && (m === 5 || m === 6)
          ? 'Snow can last into July up here.'
          : '';
    return `<div class="hd"><div class="dHead"><button class="iconBtn" id="trBack" aria-label="Back"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button><h2>${esc(trName(T))}</h2></div>
  <div class="meta">Trail${T.no && T.n ? ' ' + esc(T.no) : ''}${TRWHO[T.who] ? ' · ' + TRWHO[T.who] : ''}</div></div>
  <div class="facts" style="margin-top:0"><div><b>${miFmt(T.mi)} mi</b><small>${T.loop ? 'loop' : 'one way'}</small></div><div><b>${T.e ? kFt(T.e[0]) + ' ft' : '—'}</b><small>climb</small></div><div><b>${trTime(T)}</b><small>${T.loop ? 'around' : 'hiking, one way'}</small></div></div>
  ${trChart(T)}
  ${snow ? `<div class="warn">${snow}</div>` : ''}
  <div class="goRow"><a class="btn primary" href="https://www.google.com/maps/dir/?api=1&destination=${start[0]},${start[1]}" target="_blank" rel="noopener">Directions to the ${T.loop ? 'start' : 'low end'}</a>${is3d() ? '' : '<button class="btn" id="tr3d">See it in 3D</button>'}</div>${offBtn('t', T.i)}
  ${
    W.length
      ? `<h3 class="tH">Lakes on this trail</h3>${W.slice(0, 12)
          .map(
            w =>
              `<button class="wrow tw" data-tw="${T.W.indexOf(w)}"><i class="dot" style="margin-top:5px;background:${w[1] ? '#5fb0e0' : 'transparent'};border:2px solid ${w[1] ? '#2b7bbb' : '#7d8791'}"></i><span><b>${esc(w[0] || 'Unnamed lake')}</b><small>${w[1] ? 'Fish on record' : 'No fish record'}</small></span><span class="q">${w[2] >= 0 ? `${w[2].toFixed(1)}<small>mi in</small>` : ''}</span></button>`,
          )
          .join(
            '',
          )}${W.length > 12 ? `<p class="sub">And ${W.length - 12} more. Zoom in to see them.</p>` : ''}`
      : ''
  }
  ${
    T.S.length
      ? `<h3 class="tH">Fishing streams beside it</h3>${T.S.map(s => {
          const id = s[2] && S.byId[s[2]] ? s[2] : '';
          return `<${id ? `button data-tid="${esc(id)}"` : 'div'} class="wrow tw"><i class="dot" style="margin-top:5px;background:#5fb0e0;border:2px solid #2b7bbb"></i><span><b>${esc(s[0])}</b><small>${s[1] >= 0.3 ? `Close by for about ${s[1]} mi` : 'Crosses or touches it'}</small></span><span></span></${id ? 'button' : 'div'}>`;
        }).join('')}`
      : ''
  }
  <p class="sub" style="margin-top:14px">${[T.tot ? `${miFmt(T.tot)} mi counting side branches.` : '', T.e && T.e[1] > 200 && !T.loop ? `It also drops ${kFt(T.e[1])} ft along the way.` : '', moto ? 'Open to motor vehicles.' : '', T.use.includes('b') ? 'Bikes allowed.' : ''].filter(Boolean).join(' ')}</p>
  <p class="src">Trail map: USGS and the agency that runs the trail. Miles, climb and hiking time are our estimates, counted from the low end, which isn't always the trailhead. Check for closures before you go.</p>`;
  }
  function bindTrail(T) {
    $('#trBack').onclick = () => {
      closeTrail();
      renderPanel();
    };
    const d = $('#tr3d');
    if (d)
      d.onclick = async () => {
        await set3d(true);
        if (is3d()) openTrail(T);
      };
    $('#body')
      .querySelectorAll('[data-tid]')
      .forEach(b => (b.onclick = () => openWater(b.dataset.tid)));
    $('#body')
      .querySelectorAll('[data-tw]')
      .forEach(
        b =>
          (b.onclick = () => {
            const w = T.W[+b.dataset.tw];
            if (w[5] && S.byId[w[5]]) return openWater(w[5]);
            map.setView([w[3], w[4]], 15);
            if (innerWidth < 900) setPanel('min');
          }),
      );
  }
  // trails that reach a lake: by its id, or by where it is
  const trCell = ll => Math.floor(ll[0]) + '_' + Math.floor(ll[1]);
  async function trailsTo(ll, id) {
    const l = await trTile(trCell(ll)),
      o = [];
    for (const T of l) {
      const w = T.W.find(w => (id && w[5] === id) || km([w[3], w[4]], ll) < 0.12);
      if (w && (T.n || T.no)) o.push([T, w[2]]);
    }
    return o.sort((a, b) => (b[0].mi > 0.5) - (a[0].mi > 0.5) || a[0].mi - b[0].mi).slice(0, 6);
  }
  const trRow = (T, sub) =>
    `<button class="wrow tw" data-trail="${T.i}"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20 9 9l4 6 3-5 5 10Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg><span><b>${esc(trName(T))}</b><small>${sub}</small></span><span></span></button>`;
  async function fillTrails() {
    const w = S.byId[S.sel],
      el = $('#trailsHere');
    if (!w || !el) return;
    let h = '';
    if (w.isLake)
      h = (await trailsTo(w.ll, w.id))
        .map(([T, at]) =>
          trRow(
            T,
            trFacts(T) +
              (at > 0.2 && at < T.mi - 0.2 ? `. The lake is ${at.toFixed(1)} mi from the low end` : ''),
          ),
        )
        .join('');
    else {
      const ks = new Set(w.geo.map(trCell)),
        by = new Map();
      for (const k of ks)
        for (const T of await trTile(k)) {
          const s = T.S.find(s => s[2] === w.id);
          if (s && s[1] >= 0.3 && (T.n || T.no)) by.set(T, s[1]);
        }
      h = [...by]
        .sort((a, b) => b[1] - a[1])
        .slice(0, 8)
        .map(([T, mi]) => trRow(T, `Close to the river for about ${mi} mi`))
        .join('');
    }
    const e = $('#trailsHere');
    if (e && S.sel === w.id && h)
      e.innerHTML = `<h3>${w.isLake ? 'Trails to this lake' : 'Trails along this river'}</h3>${h}`;
  }
  let trN = 0;
  function trailSlot(ll) {
    const id = 'ts' + ++trN;
    trailsTo(ll).then(l => {
      const el = document.getElementById(id);
      if (!l.length || !el) return;
      el.innerHTML = `<div class="bigs"><b>Trails that reach it</b>${l
        .slice(0, 3)
        .map(
          ([T]) =>
            `<button class="lnk" data-trail="${T.i}">${esc(trName(T))}</button> <span class="sub">${trFacts(T)}</span>`,
        )
        .join('<br>')}</div>`;
      popFit();
    });
    return `<div id="${id}"></div>`;
  }
  const popFit = () => {
    const p = map._popup;
    if (p && p.isOpen()) {
      p._updateLayout();
      p._updatePosition();
      p._adjustPan();
    }
  };
  document.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('[data-trail],[data-pin],[data-pinid]');
    if (!t) return;
    const d = t.dataset;
    if (v3 && v3.unpop) v3.unpop();
    if (d.trail) {
      const T = TRAILS.get(+d.trail);
      if (!T) return;
      if (S.mode !== 'explore') {
        const s = S.sel;
        setMode('explore', false);
        S.sel = s;
      }
      openTrail(T);
    } else if (d.pin) {
      const [a, b] = d.pin.split(',').map(Number);
      map.closePopup();
      pinSheet({ ll: [a, b], n: '', note: '' });
    } else if (d.pinid) {
      const p = S.pins.find(x => x.id === +d.pinid);
      map.closePopup();
      if (p) pinSheet(p);
    }
  });

  /* ------------------------------------------------------------------ my spots: private pins, kept on this phone only */
  S.pins = LS.get('pins', []);
  const pinBtn = ll =>
    `<button class="lnk" data-pin="${(+ll[0]).toFixed(5)},${(+ll[1]).toFixed(5)}">Save to my spots</button>`;
  const PINSVG =
    '<svg width="30" height="36" viewBox="0 0 30 36" aria-hidden="true"><path d="M15 34C6 23 3 18.500 3 13.500a12 12 0 0 1 24 0C27 18.500 24 23 15 34Z" fill="#14304f" stroke="#fff" stroke-width="2"/><path d="m15 6.500 2.200 4.600 5 .7-3.600 3.500.9 5-4.500-2.400-4.500 2.400.9-5-3.600-3.500 5-.7Z" fill="#f0c95a"/></svg>';
  const pinCard = p =>
    `<div class="lp"><b>${esc(p.n)}</b><small>Saved ${md(p.t)}. Only you can see this.</small>${p.note ? `<p style="margin:6px 0;white-space:pre-wrap">${esc(p.note)}</p>` : ''}<div class="links">${navLinks(p.ll)}</div><button class="lnk" data-pinid="${p.id}">Edit or delete</button> ${offBtn('p', p.ll + ',' + p.n, 'lnk')}</div>`;
  function drawPins() {
    layerPins.clearLayers();
    for (const p of S.pins)
      layerPins.addLayer(
        L.marker(p.ll, {
          icon: L.divIcon({
            className: 'pinIco',
            html: PINSVG,
            iconSize: [30, 36],
            iconAnchor: [15, 35],
            popupAnchor: [0, -32],
          }),
          title: p.n,
          alt: p.n,
          zIndexOffset: 900,
        }).bindPopup(() => pinCard(p), { maxWidth: 290, autoPanPaddingTopLeft: [10, 194] }),
      );
    if (is3d() && v3.pins) v3.pins();
  }
  function savePins() {
    LS.set('pins', S.pins);
    drawPins();
    if (S.mode === 'explore' && !S.sel && !S.trail) renderPanel(true);
  }
  drawPins();
  const isoDay = (d = now()) =>
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  function sheet(html, label) {
    // one dialog for spots and reports
    let el = $('#kSheet');
    if (!el) {
      el = document.createElement('div');
      el.id = 'kSheet';
      el.setAttribute('role', 'dialog');
      el.setAttribute('aria-modal', 'true');
      document.body.append(el);
      el.addEventListener('click', e => {
        if (e.target === el) closeSheet();
      });
      el.addEventListener('keydown', e => {
        if (e.key === 'Escape') closeSheet();
      });
    }
    el.setAttribute('aria-label', label);
    el.innerHTML = `<form>${html}</form>`;
    el.hidden = false;
    return el;
  }
  const closeSheet = () => {
    const el = $('#kSheet');
    if (el) {
      el.hidden = true;
      el.innerHTML = '';
    }
  };
  function pinSheet(p) {
    const el = sheet(
      `<h2>${p.id ? 'Edit spot' : 'Save this spot'}</h2><label>Name<input name="n" maxlength="60" value="${esc(p.n)}" placeholder="Bend below the bridge" autocomplete="off"></label><label>Notes<textarea name="note" rows="4" maxlength="1000" placeholder="What worked, where to park">${esc(p.note)}</textarea></label><p class="src">Only on this phone. Nobody else can see it, and clearing your browser data erases it.</p><div class="goRow"><button class="btn primary" type="submit">Save</button><button class="btn" type="button" data-x>Cancel</button></div>${p.id ? '<button class="btn wide" type="button" data-del>Delete this spot</button>' : ''}`,
      'Save a spot',
    );
    const f = $('form', el);
    f.n.focus();
    $('[data-x]', el).onclick = closeSheet;
    f.onsubmit = e => {
      e.preventDefault();
      const o = {
        id: p.id || Date.now(),
        ll: p.ll,
        n: f.n.value.trim() || 'My spot',
        note: f.note.value.trim(),
        t: p.t || isoDay(),
      };
      S.pins = S.pins.filter(x => x.id !== o.id).concat(o);
      savePins();
      closeSheet();
      toast('Saved to my spots');
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
    };
    const d = $('[data-del]', el);
    if (d)
      d.onclick = () => {
        if (d.dataset.sure) {
          S.pins = S.pins.filter(x => x.id !== p.id);
          savePins();
          closeSheet();
          toast('Spot deleted');
        } else {
          d.dataset.sure = 1;
          d.textContent = 'Tap again to delete it for good';
        }
      };
  }
  const pinsHtml = () =>
    !S.pins.length
      ? ''
      : foldOf(
          'pins',
          'My spots',
          String(S.pins.length),
          `${S.pins
            .slice()
            .sort((a, b) => b.id - a.id)
            .map(
              p =>
                `<button class="wrow tw" data-pingo="${p.id}"><i class="dot" style="margin-top:5px;background:#f0c95a;border:2px solid #14304f"></i><span><b>${esc(p.n)}</b><small>${esc((p.note || '').split('\n')[0].slice(0, 60))}</small></span><span></span></button>`,
            )
            .join('')}<p class="src">Kept on this phone only.</p>`,
        );
  function goPin(p) {
    map.setView(p.ll, 15);
    if (innerWidth < 900) setPanel('min');
  }

  /* ------------------------------------------------------------------ angler reports: anyone can post, they show once approved */
  /* data/post.json holds the address of the small script that takes them in (_build/post). No address, no button. */
  S.ar = {};
  S.post = null;
  const HOW = { good: 'Fishing well', fair: 'Fair', slow: 'Slow', look: 'Just looked' },
    SAWN = { caught: 'Caught fish', saw: 'Saw fish', none: 'No fish seen' },
    WAT = {
      clear: 'Clear',
      stained: 'Stained',
      muddy: 'Muddy',
      open: 'Open, no ice',
      some: 'Some ice',
      iced: 'Iced over',
    };
  async function loadAngler() {
    if (!S.post) {
      const p = await fetchJSON('data/post.json').catch(() => null);
      if (!p || !/^https:\/\//.test(p.url || '')) return;
      S.post = p.url;
    }
    const use = l => {
      S.ar = {};
      const old = Date.now() - 45 * 864e5;
      for (const r of l) if (r && r.w && Date.parse(r.d) > old) (S.ar[r.w] = S.ar[r.w] || []).push(r);
    };
    use(LS.get('ar', []));
    sendQueued();
    try {
      const j = await fetchJSON(S.post, { timeout: 25000 });
      if (Array.isArray(j.r)) {
        LS.set('ar', j.r.slice(0, 400));
        use(j.r);
      }
    } catch {}
    if (S.sel && !S.trail && (S.ar[S.sel] || []).length) renderPanel(true);
  }
  function anglerHtml(w) {
    if (!S.post) return '';
    const l = (S.ar[w.id] || []).slice(0, 6);
    return `<h3>From anglers</h3>${l.map(r => `<div class="card"><b>${esc(HOW[r.h] || '')}${SAWN[r.f] ? '. ' + SAWN[r.f] : ''}</b> <span class="src">· ${md(r.d)}${r.by ? ', ' + esc(r.by) : ''}</span>${r.c ? `<p style="margin:6px 0 0">Caught: ${esc(r.c)}</p>` : ''}${r.n ? `<p style="margin:6px 0 0">${esc(r.n)}</p>` : ''}${WAT[r.k] ? `<p class="sub" style="margin:4px 0 0">Water: ${WAT[r.k].toLowerCase()}</p>` : ''}${r.x ? `<div class="flies"><span class="fly">${esc(r.x)}</span></div>` : ''}</div>`).join('') || '<p class="sub">No angler reports here in the last 45 days.</p>'}<button class="btn wide" data-post="${esc(w.id)}">Post a report</button>`;
  }
  function postSheet(w) {
    const pick = (k, l, o) =>
        `<fieldset><legend>${l}</legend><div class="fbtns">${Object.entries(o)
          .map(
            ([v, t]) =>
              `<button type="button" data-k="${k}" data-v="${v}" aria-pressed="false">${t}</button>`,
          )
          .join('')}</div></fieldset>`,
      ice = w.isLake || [11, 0, 1, 2].includes(now().getMonth());
    const el = sheet(
      `<h2>Report: ${esc(w.name)}</h2>${pick('h', 'How was it?', HOW)}${pick('f', 'Any fish?', SAWN)}<label>What did you catch?<input name="c" maxlength="120" placeholder="2 browns, 12 and 14 in"></label><label>What worked?<input name="x" maxlength="120" placeholder="Size 20 midge, silver spoon"></label>${pick('k', 'The water', ice ? WAT : { clear: WAT.clear, stained: WAT.stained, muddy: WAT.muddy })}<label>Anything else?<textarea name="n" rows="3" maxlength="500" placeholder="Crowds, road, bugs. Keep exact holes to yourself."></textarea></label><label>When<select name="d"><option value="0">Today</option><option value="1">Yesterday</option><option value="2">2 days ago</option><option value="3">3 days ago</option></select></label><label>First name or nickname, if you want<input name="by" maxlength="24" autocomplete="off"></label><input name="hp" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px"><p class="src">Everyone who opens Cutbank can see this once it's approved.</p><div class="goRow"><button class="btn primary" type="submit">Post</button><button class="btn" type="button" data-x>Cancel</button></div>`,
      'Post a report',
    );
    const f = $('form', el),
      v = {};
    $('[data-x]', el).onclick = closeSheet;
    el.querySelectorAll('[data-k]').forEach(
      b =>
        (b.onclick = () => {
          const on = v[b.dataset.k] === b.dataset.v;
          v[b.dataset.k] = on ? '' : b.dataset.v;
          el.querySelectorAll(`[data-k=${b.dataset.k}]`).forEach(x =>
            x.setAttribute('aria-pressed', x === b && !on),
          );
        }),
    );
    f.onsubmit = async e => {
      e.preventDefault();
      if (!v.h) return toast('Pick how it was first');
      const d = new Date(Date.now() - +f.d.value * 864e5),
        r = {
          w: w.id,
          wn: w.name,
          st: stOf(w),
          d: isoDay(d),
          h: v.h,
          f: v.f || '',
          k: v.k || '',
          c: f.c.value.trim(),
          x: f.x.value.trim(),
          n: f.n.value.trim(),
          by: f.by.value.trim(),
          hp: f.hp.value,
          id: Date.now().toString(36) + Math.random().toString(36).slice(2, 7),
        };
      LS.set('q', LS.get('q', []).concat(r));
      closeSheet();
      toast(
        (await sendQueued())
          ? "Thanks. It shows up once it's approved."
          : 'Saved. It will send when you have signal and open Cutbank.',
        4500,
      );
    };
  }
  let sending = null;
  const sendQueued = () =>
    sending ||
    (sending = (async () => {
      let ok = true;
      for (const r of LS.get('q', [])) {
        try {
          const a = await fetch(S.post, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain' },
            body: JSON.stringify(r),
          });
          const j = await a.json();
          if (!j.ok && !j.drop) throw Error('busy');
          LS.set(
            'q',
            LS.get('q', []).filter(x => x.id !== r.id),
          );
        } catch {
          ok = false;
        }
      }
      return ok;
    })().finally(() => {
      sending = null;
    }));
  addEventListener('online', () => S.post && sendQueued());

  document.head.append(
    Object.assign(document.createElement('style'), {
      textContent: `
.lnk{border:0;background:none;padding:6px 0;font:inherit;font-weight:700;color:#1d5f9a;text-decoration:underline;text-align:left}html[data-theme=dark] .lnk{color:#8fc3ef}.lp .bigs .lnk{font-size:14px}
#kSheet label.ck{display:flex;align-items:center;gap:10px;font-weight:600}#kSheet .ck input{width:22px;height:22px;min-height:0;margin:0;flex:none}
.trip{display:flex;align-items:center;gap:8px;padding:10px 0;border-bottom:1px solid var(--line)}.trip .tn{flex:1;border:0;background:none;text-align:left;padding:0;color:inherit}.trip .tn b,.trip .tn small{display:block}.trip .tn small{color:var(--mute);font-size:14px}.lnk+.lnk{margin-left:14px}
.pinIco{background:none;border:0}.pinIco svg{display:block;filter:drop-shadow(0 1px 2px rgba(0,0,0,.4))}
.trCh{width:100%;display:block;margin-top:12px}div.wrow{cursor:default}
#kSheet{position:fixed;inset:0;z-index:60;background:rgba(10,20,36,.5);display:flex;align-items:flex-end;justify-content:center}#kSheet form{position:relative;width:100%;max-width:480px;max-height:calc(100% - 40px - var(--safe-top));overflow:auto;background:var(--paper);color:var(--ink);border-radius:18px 18px 0 0;padding:18px 16px calc(18px + var(--safe-bot))}
@media(min-width:900px){#kSheet{align-items:center}#kSheet form{border-radius:18px}}
#kSheet h2{margin:0 0 6px;font-size:22px;line-height:1.15;font-weight:800}#kSheet label,#kSheet legend{display:block;font-weight:700;font-size:15px;margin-top:14px;padding:0}#kSheet fieldset{border:0;margin:14px 0 0;padding:0}#kSheet legend{margin:0}#kSheet .fbtns{margin-top:6px}#kSheet .fbtns button{min-height:44px}
#kSheet input,#kSheet textarea,#kSheet select{display:block;width:100%;margin-top:5px;min-height:46px;border:1px solid var(--line);border-radius:8px;padding:10px 12px;font:inherit;font-size:16px;font-weight:400;background:var(--card);color:inherit}`,
    }),
  );

  /* ------------------------------------------------------------------ location */
  let meMarker;
  function locate(quiet) {
    quiet = quiet === true;
    if (!navigator.geolocation) return quiet || toast('Location not available');
    $('#btnLocate').setAttribute('aria-pressed', 'true');
    navigator.geolocation.getCurrentPosition(
      p => {
        S.me = [p.coords.latitude, p.coords.longitude];
        if (meMarker) map.removeLayer(meMarker);
        meMarker = L.circleMarker(S.me, {
          radius: 8,
          color: '#fff',
          weight: 3,
          fillColor: '#1d6fa5',
          fillOpacity: 1,
          bubblingMouseEvents: false,
        })
          .addTo(map)
          .bindPopup(() => `<div class="lp"><b>You're here</b>${pinBtn(S.me)}</div>`);
        computeAll();
        if (S.mode === 'today') {
          renderPanel(quiet);
          if (!S.sel) fitToday();
          return;
        }
        if (!quiet) {
          map.setView(S.me, Math.max(map.getZoom(), 10));
          S.sort = 'near';
        }
        renderPanel(quiet);
      },
      () => {
        if (!quiet) toast("Couldn't get your location");
        $('#btnLocate').setAttribute('aria-pressed', 'false');
      },
      { enableHighAccuracy: true, timeout: 12000 },
    );
  }
  $('#btnLocate').onclick = () => locate();

  /* ------------------------------------------------------------------ offline */
  function tileXY(ll, z) {
    const n = 2 ** z,
      x = Math.floor(((ll.lng + 180) / 360) * n),
      r = (ll.lat * Math.PI) / 180,
      y = Math.floor(((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2) * n);
    return [x, y];
  }
  /* ------------------------------------------------------------------ offline trips */
  /* A trip is everything Cutbank needs in one area when there's no signal: maps, 3D, trails, lakes and roads.
     Each one gets its own storage, named trip-<id>, so app updates and map browsing never erase it. sw.js looks
     in there whenever a download fails. The list of trips (name, size, date) is kept like My spots.
       tripFiles()  -> list every file the area needs
       saveTrip()   -> download them, six at a time, and remember which ones made it
       overzoom()   -> with no signal, stretch a saved map tile when you zoom in past what was saved */
  const IMG = USGS + 'USGSImageryOnly/MapServer/tile/',
    ELEV = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/';
  S.trips = LS.get('trips', []);
  S.dl = null; // the download that's running, if there is one
  const canSave = 'caches' in window;

  // The area: a set of points and how many miles around each one. A lake is one point, a river is a string of them.
  function every(line, step) {
    const o = [line[0]];
    let d = 0;
    for (let i = 1; i < line.length; i++) {
      d += km(line[i - 1], line[i]) * 0.6214;
      if (d >= step) {
        o.push(line[i]);
        d = 0;
      }
    }
    o.push(line[line.length - 1]);
    return o.map(p => [+p[0].toFixed(4), +p[1].toFixed(4)]);
  }
  const areaOf = {
    spot: ll => ({ pts: [[+(+ll[0]).toFixed(4), +(+ll[1]).toFixed(4)]], r: 5 }),
    line: g => ({ pts: every(g, 0.6), r: 1.5 }),
  };
  // the box r miles around a point, as [south, west, north, east]
  const around = (p, r) => {
    const a = r / 69,
      b = a / Math.cos((p[0] * Math.PI) / 180);
    return [p[0] - a, p[1] - b, p[0] + a, p[1] + b];
  };
  const boxesOf = (A, r) => (A.box ? [A.box] : A.pts.map(p => around(p, r)));
  const outer = A => {
    const b = boxesOf(A, A.r);
    return [0, 1, 2, 3].map(i => Math[i < 2 ? 'min' : 'max'](...b.map(x => x[i])));
  };
  // every tile at zoom z that touches the boxes, each one once
  function tilesIn(boxes, z) {
    const s = new Set();
    for (const [a, b, c, d] of boxes) {
      const [x1, y1] = tileXY({ lat: c, lng: b }, z),
        [x2, y2] = tileXY({ lat: a, lng: d }, z);
      for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) s.add(x + ' ' + y);
    }
    return [...s].map(k => k.split(' ').map(Number));
  }
  const cellsOf = A => {
    const s = new Set();
    for (const [a, b, c, d] of boxesOf(A, A.r))
      for (let i = Math.floor(a); i <= Math.floor(c); i++)
        for (let j = Math.floor(b); j <= Math.floor(d); j++) s.add(i + '_' + j);
    return [...s];
  };
  const here = u => new URL(u, location.href.split(/[?#]/)[0]).href;

  // Step 1: list every file the area needs. k is the kind, so the size can be estimated before anything downloads.
  async function tripFiles(A, sat) {
    const out = [],
      wide = z => (z <= 9 ? 25 : z <= 11 ? Math.max(A.r, 10) : z === 16 ? A.r / 2 : A.r), // miles saved around the area at each zoom
      add = (k, zs, url) =>
        zs.forEach(z =>
          tilesIn(boxesOf(A, wide(z)), z).forEach(([x, y]) => out.push({ k, u: url(z, x, y) })),
        );
    add(
      'topo',
      [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16],
      (z, x, y) => `${USGS}USGSTopo/MapServer/tile/${z}/${y}/${x}`,
    );
    add('elev', [6, 7, 8, 9, 10, 11, 12, 13, 14], (z, x, y) => `${ELEV}${z}/${x}/${y}.png`);
    add('land', [8, 9, 10, 11, 12, 13, 14], (z, x, y) => `${SMA}${z}/${y}/${x}`);
    if (sat) add('sat', [8, 9, 10, 11, 12, 13, 14, 15, 16], (z, x, y) => `${IMG}${z}/${y}/${x}`);
    const [ti, li] = await Promise.all([trIndex(), restIndex()]);
    const f = [
      'data/trails/index.json',
      'data/all/index.json',
      'lib/maplibre-gl.js',
      'lib/maplibre-gl.css',
      'view3d.js',
    ];
    for (const k of cellsOf(A)) {
      if (ti && ti.has(k)) f.push(`data/trails/${k}.json`);
      if (li && li.has.has(k)) f.push(`data/all/${k}.json`);
    }
    f.forEach(u => out.push({ k: 'data', u: here(u) }));
    return out;
  }
  const TILEKB = { topo: 17, elev: 110, land: 3, sat: 26, data: 150 }; // average size of each kind, measured Dec 31, 2026
  const mbOf = l => l.reduce((a, f) => a + TILEKB[f.k], 0) / 1024;
  const mbTxt = m =>
    m < 1 ? 'under 1 MB' : m < 1000 ? Math.round(m) + ' MB' : (m / 1024).toFixed(1) + ' GB';

  // Colorado's public land comes as one picture of whatever is on screen, so a trip keeps one picture of its whole area
  const landUrl = id => `https://kype.offline/land/${id}`;
  async function saveLand(c, T) {
    const b = T.box;
    if (b[0] > COBOX[1][0] || b[2] < COBOX[0][0] || b[1] > COBOX[1][1] || b[3] < COBOX[0][1]) return;
    const p1 = L.CRS.EPSG3857.project(L.latLng(b[0], b[1])),
      p2 = L.CRS.EPSG3857.project(L.latLng(b[2], b[3])),
      w = p2.x - p1.x,
      h = p2.y - p1.y,
      k = 1800 / Math.max(w, h);
    const u = `${NDIS}LandAccess2025/MapServer/export?bbox=${p1.x},${p1.y},${p2.x},${p2.y}&bboxSR=3857&imageSR=3857&size=${Math.max(64, Math.round(w * k))},${Math.max(64, Math.round(h * k))}&format=png32&transparent=true&dpi=96&layers=show:0,5&f=image&trip=1`;
    const r = await fetch(u);
    if (!r.ok || !/image/.test(r.headers.get('content-type') || 'image')) throw Error('land');
    const bl = await r.blob();
    await c.put(landUrl(T.id), new Response(bl, { headers: { 'content-type': 'image/png' } }));
    return bl.size;
  }
  const landShown = L.layerGroup();
  async function showSavedLand() {
    const v = viewBox(0);
    for (const T of S.trips) {
      if (T.landOn || !hits(T.box, v)) continue;
      T.landOn = 1;
      const r = await (await caches.open('trip-' + T.id)).match(landUrl(T.id));
      if (r)
        landShown.addLayer(
          L.imageOverlay(
            URL.createObjectURL(await r.blob()),
            [
              [T.box[0], T.box[1]],
              [T.box[2], T.box[3]],
            ],
            {
              opacity: 0.42,
              interactive: false,
              pane: 'land',
            },
          ),
        );
    }
  }

  // Step 2: download the list. What's already in the trip is skipped, so an interrupted save picks up where it stopped.
  async function saveTrip(T) {
    if (S.dl) return toast('One save at a time. The other one is still going.');
    const dl = (S.dl = { id: T.id, done: 0, tot: 1, bytes: 0, stop: false });
    let lock = null,
      full = false,
      miss = 0,
      bad = 0; // failures in a row: bars but no real connection
    try {
      drawTrips();
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
      if (navigator.wakeLock) lock = await navigator.wakeLock.request('screen').catch(() => null); // keep the screen on so the phone doesn't pause it
      const c = await caches.open('trip-' + T.id),
        list = await tripFiles(T.area, T.sat),
        have = new Map();
      for (const k of await c.keys()) have.set(k.url, 1);
      const cells = roadCells(T.area);
      dl.tot = list.length + cells.length * 4 + 1;
      const q = list.slice();
      const worker = async () => {
        while (q.length && !dl.stop && !full) {
          const f = q.shift();
          if (!have.has(f.u)) {
            let ok = false;
            for (let t = 0; t < 3 && !ok && !dl.stop; t++) {
              try {
                // ?trip=1 tells sw.js to stay out of it, so the file isn't stored twice
                const r = await fetch(f.u + '?trip=1');
                if (r.status === 404 || r.status === 403) {
                  ok = true; // no tile there, which is normal at the edges
                  break;
                }
                if (!r.ok) throw Error(r.status);
                const b = await r.blob();
                try {
                  await c.put(
                    f.u,
                    new Response(b, { headers: { 'content-type': b.type || 'application/octet-stream' } }),
                  );
                } catch (e) {
                  full = true;
                  break;
                }
                dl.bytes += b.size;
                ok = true;
              } catch (e) {
                if (!navigator.onLine) dl.stop = true;
                else await new Promise(r => setTimeout(r, 500 * (t + 1)));
              }
            }
            if (ok) bad = 0;
            else {
              miss++;
              if (++bad >= 12) dl.stop = true;
            }
          }
          dl.done++;
          tripTick();
        }
      };
      await Promise.all(Array.from({ length: 6 }, worker));
      if (!dl.stop && !full) {
        try {
          dl.bytes += (await saveLand(c, T)) || 0;
        } catch (e) {
          miss++;
        }
        dl.done++;
        // roads: ask for them the normal way and keep a copy of each answer
        const puts = [];
        fetchJSON.keep = (u, r) => {
          if (!/api\.waterdata|dwr\.state|api\.weather/.test(u) && /^https:/.test(u))
            puts.push(
              r
                .blob()
                .then(
                  b => (
                    (dl.bytes += b.size),
                    c.put(u, new Response(b, { headers: { 'content-type': 'application/json' } }))
                  ),
                )
                .catch(() => {}),
            );
        };
        for (const x of cells) {
          if (dl.stop) break;
          RD.cells.delete(x[0] + ':' + x[1]);
          await loadRoadCell(x).catch(() => {});
          dl.done += 4;
          tripTick();
        }
        fetchJSON.keep = null;
        await Promise.all(puts);
      }
      let bytes = 0;
      for (const k of await c.keys()) bytes += +((await (await c.match(k)).blob()).size || 0);
      Object.assign(T, {
        mb: +(bytes / 1048576).toFixed(1),
        ok: !dl.stop && !full && miss <= list.length * 0.01,
        t: isoDay(),
        miss,
      });
    } catch (e) {
      console.warn(e);
      T.ok = false;
    } finally {
      fetchJSON.keep = null;
      if (lock) lock.release().catch(() => {});
    }
    S.dl = null;
    if (!S.trips.includes(T)) return void caches.delete('trip-' + T.id); // deleted while it was saving
    keepTrips();
    toast(
      T.ok
        ? `${T.n} is saved. It works with no signal.`
        : full
          ? 'Your phone is out of space for Cutbank. Delete an old trip and try again.'
          : `${T.n} didn't finish. Tap Resume when you have a good signal.`,
      5000,
    );
  }
  const roadCells = A => {
    const s = new Map();
    for (const b of boxesOf(A, Math.min(A.r, 5))) for (const x of cellsIn(...b)) s.set(x.join(), x);
    return [...s.values()].slice(0, 60);
  };
  const keepTrips = () => {
    LS.set(
      'trips',
      S.trips.map(({ landOn, ...t }) => t),
    );
    drawTrips();
  };

  // Step 3: what you see. The same list shows under Map layers and on Explore.
  const tripSub = T => {
    if (S.dl && S.dl.id === T.id)
      return `Saving, ${Math.floor((100 * S.dl.done) / S.dl.tot)}%. Keep Cutbank open.`;
    return T.ok ? `${mbTxt(T.mb)}${T.sat ? ' with satellite' : ''}, saved ${md(T.t)}` : 'Not finished';
  };
  const tripRows = () =>
    S.trips
      .map(
        T =>
          `<div class="trip"><button class="tn" data-tripgo="${T.id}"><b>${esc(T.n)}</b><small data-tripsub="${T.id}">${tripSub(T)}</small></button>${
            S.dl && S.dl.id === T.id
              ? `<button class="btn" data-tripstop="1">Stop</button>`
              : `${T.ok ? '' : `<button class="btn" data-tripres="${T.id}">Resume</button>`}<button class="btn" data-tripdel="${T.id}">Delete</button>`
          }</div>`,
      )
      .join('');
  const tripsHtml = () =>
    !S.trips.length
      ? ''
      : foldOf(
          'trips',
          'Saved for offline',
          String(S.trips.length),
          `<div class="tripList">${tripRows()}</div>`,
        );
  function drawTrips() {
    document.querySelectorAll('.tripList').forEach(e => (e.innerHTML = tripRows()));
    if (S.mode === 'explore' && !S.sel && !S.trail && !!S.trips.length !== !!$('#body .tripList'))
      renderPanel(true);
  }
  let tickAt = 0;
  function tripTick() {
    if (Date.now() - tickAt < 250 || !S.dl) return;
    tickAt = Date.now();
    const T = S.trips.find(t => t.id === S.dl.id);
    if (T) document.querySelectorAll(`[data-tripsub="${T.id}"]`).forEach(e => (e.textContent = tripSub(T)));
  }
  const offBtn = (kind, key, cls = 'btn wide') =>
    canSave ? `<button class="${cls}" data-off="${kind}:${esc(key)}">Save for offline</button>` : '';
  async function tripSheet(name, area) {
    if (!navigator.onLine) return toast('You need a signal to save a trip.');
    const el = sheet(
      `<h2>Save for offline</h2><p class="sub" style="margin:0">Maps, 3D, trails, lakes and roads for this area, so Cutbank works with no signal.</p><label>Name<input name="n" maxlength="60" value="${esc(name)}" autocomplete="off"></label><label class="ck"><input type="checkbox" name="sat"> Add satellite pictures</label><p class="sub" id="tripSize">Checking the size…</p><p class="src">Use Wi-Fi if you can. Flows and shop reports stay as they were the last time you had signal.</p><div class="goRow"><button class="btn primary" type="submit">Save</button><button class="btn" type="button" data-x>Cancel</button></div>`,
      'Save for offline',
    );
    const f = $('form', el),
      base = mbOf(await tripFiles(area, false)),
      withSat = mbOf(await tripFiles(area, true));
    const est =
        navigator.storage && navigator.storage.estimate
          ? await navigator.storage.estimate().catch(() => null)
          : null,
      free = est ? (est.quota - est.usage) / 1048576 : Infinity;
    const size = () => {
      const m = f.sat.checked ? withSat : base,
        e = $('#tripSize');
      if (e)
        e.textContent = `About ${mbTxt(m)}.${m > free ? ' That is more than this phone has free for Cutbank.' : ''}`;
    };
    $('[data-x]', el).onclick = closeSheet;
    f.sat.onchange = size;
    size();
    f.onsubmit = e => {
      e.preventDefault();
      if (S.dl) return toast('One save at a time. The other one is still going.');
      const T = {
        id: Date.now().toString(36),
        n: f.n.value.trim() || 'My trip',
        area,
        box: outer(area),
        sat: f.sat.checked,
        ok: false,
        mb: 0,
        t: isoDay(),
      };
      S.trips.unshift(T);
      keepTrips();
      closeSheet();
      toast('Saving. You can keep using Cutbank, just leave it open.', 4500);
      saveTrip(T);
    };
  }
  document.addEventListener('click', e => {
    const b =
      e.target.closest &&
      e.target.closest('[data-off],[data-tripgo],[data-tripdel],[data-tripres],[data-tripstop]');
    if (!b) return;
    const d = b.dataset,
      find = id => S.trips.find(t => t.id === id);
    if (d.off) {
      const [kind, key] = [d.off.slice(0, d.off.indexOf(':')), d.off.slice(d.off.indexOf(':') + 1)];
      if (kind === 'w') {
        const w = S.byId[key];
        tripSheet(w.name, w.isLake ? areaOf.spot(w.mid) : areaOf.line(w.geo));
      } else if (kind === 't') {
        const T = TRAILS.get(+key);
        tripSheet(trName(T), areaOf.line(trLines(T)[0]));
      } else {
        const [a, o, ...n] = key.split(',');
        map.closePopup();
        if (v3 && v3.unpop) v3.unpop();
        tripSheet(n.join(',') || 'My trip', areaOf.spot([a, o]));
      }
    } else if (d.tripgo) {
      const T = find(d.tripgo);
      $('#layers').classList.remove('open');
      if (S.mode !== 'explore' || S.sel) setMode('explore', false);
      map.fitBounds([
        [T.box[0], T.box[1]],
        [T.box[2], T.box[3]],
      ]);
      if (innerWidth < 900) setPanel('min');
    } else if (d.tripstop) {
      if (S.dl) S.dl.stop = true;
    } else if (d.tripres) saveTrip(find(d.tripres));
    else if (d.tripdel) {
      if (!b.dataset.sure) {
        b.dataset.sure = 1;
        b.textContent = 'Sure?';
        return;
      }
      S.trips = S.trips.filter(t => t.id !== d.tripdel);
      caches.delete('trip-' + d.tripdel);
      keepTrips();
      toast('Deleted. That space is free again.');
    }
  });

  // Step 4: with no signal, the map can ask for a tile closer in than what was saved. Cut that piece out of the
  // nearest saved tile and stretch it: blurry beats blank.
  const TILEKIND = {
    topo: (z, x, y) => [`${USGS}USGSTopo/MapServer/tile/${z}/${y}/${x}`],
    sat: (z, x, y) => [`${IMG}${z}/${y}/${x}`, `${USGS}USGSTopo/MapServer/tile/${z}/${y}/${x}`],
    land: (z, x, y) => [`${SMA}${z}/${y}/${x}`],
  };
  TILEKIND.otm = TILEKIND.topo;
  async function overzoom(kind, { z, x, y }) {
    if (!canSave || !S.trips.length) return null;
    const cs = await Promise.all(S.trips.map(T => caches.open('trip-' + T.id)));
    for (let k = 0; k <= 5 && z - k >= 6; k++)
      for (const u of TILEKIND[kind](z - k, x >> k, y >> k))
        for (const c of cs) {
          const r = await c.match(u);
          if (!r) continue;
          const im = await createImageBitmap(await r.blob()),
            n = 2 ** k,
            s = im.width / n,
            cv = document.createElement('canvas');
          cv.width = cv.height = 256;
          cv.getContext('2d').drawImage(im, (x % n) * s, (y % n) * s, s, s, 0, 0, 256, 256);
          return cv;
        }
    return null;
  }
  for (const k of Object.keys(BASES))
    BASES[k].layer.on('tileerror', e => {
      if (e.tile.kz) return;
      e.tile.kz = 1;
      overzoom(k, e.coords)
        .then(c => {
          if (c) e.tile.src = c.toDataURL('image/jpeg', 0.9);
        })
        .catch(() => {});
    });
  if (canSave)
    caches.keys().then(
      ks =>
        ks
          .filter(k => k.startsWith('trip-') && !S.trips.some(T => 'trip-' + T.id === k))
          .forEach(k => caches.delete(k)),
      () => {},
    ); // left over from a trip that's gone
  $('#btnSaveArea').onclick = () => {
    const b = viewBox(0);
    if ((b[2] - b[0]) * 69 > 22) return toast('Zoom in closer first. A save can cover about 20 miles.', 4000);
    $('#layers').classList.remove('open');
    tripSheet('My trip', { box: b.map(v => +v.toFixed(4)), r: 5 });
  };
  $('#btnClearTiles').onclick = () => {
    navigator.serviceWorker &&
      navigator.serviceWorker.controller &&
      navigator.serviceWorker.controller.postMessage({ type: 'clearTiles' });
    $('#offlineProg').textContent = 'Cleared. Your saved trips are still here.';
  };
  $('#offlineProg').insertAdjacentHTML('afterend', '<div class="tripList"></div>');
  drawTrips();
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('sw.js').catch(() => {});
  }
  addEventListener('online', () => loadLive());
  addEventListener('hashchange', () => {
    const m = location.hash.match(/w=([\w-]+)/);
    if (m && S.byId[m[1]] && S.sel !== m[1]) openWater(m[1]);
  });
  addEventListener('offline', () => {
    $('#status').classList.add('off');
    $('#status').textContent = 'Offline · showing saved data';
  });

  /* ------------------------------------------------------------------ boot */
  (async () => {
    buildLayerMenu();
    buildChips();
    const c = LS.get('live', null);
    if (c) {
      S.live = c.live;
      S.temps = c.temps;
      S.dwrMeta = c.dwrMeta || {};
      S.liveAt = c.at;
    }
    const P = Object.fromEntries(LIVE_ST.map(k => [k, null])),
      get1 = k => P[k] || (P[k] = fetchSt(k));
    if (S.st !== 'all' && S.st !== 'CO') get1(S.st);
    await loadStatic();
    const hid = (location.hash.match(/w=([\w-]+)/) || [])[1];
    if (S.st !== 'all' && S.st !== 'CO') mergeSt(S.st, await get1(S.st));
    const rest = LIVE_ST.filter(k => !S.fishBy[k]);
    if (hid && !S.byId[hid])
      for (const k of rest) {
        mergeSt(k, await get1(k));
        if (S.byId[hid]) break;
      }
    if (hid && S.byId[hid] && S.st !== 'all' && S.st !== stOf(S.byId[hid])) {
      S.st = 'all';
      buildChips();
    }
    computeAll();
    drawWaters();
    renderPanel();
    if (!overState.waters) OVER.waters.rem();
    applyLayers();
    const m = location.hash.match(/w=([\w-]+)/);
    if (m && S.byId[m[1]]) openWater(m[1]);
    const live = loadLive();
    // if you already said yes to location, use it without asking again
    if (navigator.permissions && navigator.permissions.query)
      navigator.permissions
        .query({ name: 'geolocation' })
        .then(x => {
          if (x.state === 'granted') locate(true);
        })
        .catch(() => {});
    // the other states follow, so the first screen doesn't wait for them
    for (const k of rest)
      if (!S.fishBy[k]) {
        mergeSt(k, await get1(k));
        if (S.st === 'all' || S.st === k) {
          computeAll();
          drawWaters();
          if (!S.sel) renderPanel(true);
        } else computeAll();
      }
    await live;
    loadAngler();
    loadClosures();
    if (overState.gauges) {
      drawGauges();
      zoomLayers();
    }
    setInterval(loadLive, 15 * 60e3);
  })();
})();
