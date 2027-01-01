/* Offline support: app shell + data precache, tile cache, network-first live APIs. */
const V = 'v68';
const SHELL = 'shell-' + V,
  DATA = 'data-' + V,
  TILES = 'tiles',
  API = 'api'; // not tied to the version, so updates don't erase roads and weather you've looked at
const SHELL_URLS = [
  './',
  'index.html',
  'app.js',
  'states.js',
  'view3d.js',
  'manifest.webmanifest',
  'icons/cutbank-180.png',
  'icons/cutbank-192.png',
  'icons/cutbank-512.png',
  'icons/cutbank-maskable-512.png',
  'cutbank-logo.svg',
  'kype-fish.png',
  'kype-topo.svg',
  'data/waters.json',
  'data/gauges.json',
  'data/usgs_sites.json',
  'data/medians.json',
  'data/hatches.json',
  'data/reports.json',
  'data/goldmedal.json',
  'data/spots.json',
  'data/ramps.json',
  'data/lakes.json',
  'data/seasonal.json',
  'data/lakeregs.json',
  'data/laketactics.json',
  'data/gaugeinfo.json',
  'data/fish.json',
  'data/big.json',
  'data/wx.json',
  'data/snow.json',
  'data/stocking.json',
  'data/wy/waters.json',
  'data/wy/lakes.json',
  'data/wy/gauges.json',
  'data/wy/usgs_sites.json',
  'data/wy/medians.json',
  'data/wy/gaugeinfo.json',
  'data/wy/seasonal.json',
  'data/wy/fish.json',
  'data/wy/rules.json',
  'data/wy/spots.json',
  'data/wy/ramps.json',
  'data/wy/streams.json',
  'data/wy/paa.json',
  'data/ut/waters.json',
  'data/ut/lakes.json',
  'data/ut/gauges.json',
  'data/ut/usgs_sites.json',
  'data/ut/medians.json',
  'data/ut/gaugeinfo.json',
  'data/ut/seasonal.json',
  'data/ut/fish.json',
  'data/ut/rules.json',
  'data/ut/spots.json',
  'data/ut/ramps.json',
  'data/ut/streams.json',
  'data/ut/paa.json',
  'data/id/waters.json',
  'data/id/lakes.json',
  'data/id/gauges.json',
  'data/id/usgs_sites.json',
  'data/id/medians.json',
  'data/id/gaugeinfo.json',
  'data/id/seasonal.json',
  'data/id/fish.json',
  'data/id/rules.json',
  'data/id/spots.json',
  'data/id/ramps.json',
  'data/id/streams.json',
  'data/id/paa.json',
  'data/mt/waters.json',
  'data/mt/lakes.json',
  'data/mt/gauges.json',
  'data/mt/usgs_sites.json',
  'data/mt/medians.json',
  'data/mt/gaugeinfo.json',
  'data/mt/seasonal.json',
  'data/mt/fish.json',
  'data/mt/rules.json',
  'data/mt/spots.json',
  'data/mt/ramps.json',
  'data/mt/streams.json',
  'data/mt/paa.json',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js',
  'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css',
];
const TILE_HOSTS = [
  's3.amazonaws.com',
  'basemap.nationalmap.gov',
  'server.arcgisonline.com',
  'tile.opentopomap.org',
  'a.tile.opentopomap.org',
  'b.tile.opentopomap.org',
  'c.tile.opentopomap.org',
];
const API_HOSTS = [
  'services6.arcgis.com',
  'services3.arcgis.com',
  'api.waterdata.usgs.gov',
  'dwr.state.co.us',
  'api.weather.gov',
  'ndismaps.nrel.colostate.edu',
  'services.arcgis.com',
  'services5.arcgis.com',
  // road ownership records (kept so roads you've looked at still show offline)
  'dtdapps.codot.gov',
  'apps.fs.usda.gov',
  'gis.blm.gov',
  'carto.nationalmap.gov',
  'overpass-api.de',
  'maps.mail.ru',
];
const MAX_API = 2500;
const MAX_TILES = 8000;

// Installing a new version: Cutbank can't run without these, so if one fails the old version stays put and we try again later.
const CORE = u => !u.startsWith('data/') && !u.startsWith('icons/');
self.addEventListener('install', e => {
  const get = (c, u) => c.add(u.startsWith('http') ? u : new Request(u, { cache: 'no-cache' }));
  e.waitUntil(
    caches
      .open(SHELL)
      .then(c => Promise.all(SHELL_URLS.map(u => (CORE(u) ? get(c, u) : get(c, u).catch(() => null)))))
      .then(() => self.skipWaiting()),
  );
});
// Then clear out the old version. Data files that didn't download just now are carried over from it first.
// Saved trips (trip-...) are never touched here.
self.addEventListener('activate', e => {
  e.waitUntil(
    (async () => {
      const old = (await caches.keys()).filter(
          k => ![SHELL, DATA, TILES, API].includes(k) && !k.startsWith('trip-'),
        ),
        c = await caches.open(SHELL);
      for (const u of SHELL_URLS)
        if (!(await c.match(u)))
          for (const k of old) {
            const r = await (await caches.open(k)).match(u);
            if (r) {
              await c.put(u, r);
              break;
            }
          }
      await Promise.all(old.map(k => caches.delete(k)));
      await self.clients.claim();
    })(),
  );
});

/* Trips saved for offline (app.js, "offline trips") each have their own storage named trip-<id>.
   Look for a file in all of them. Maps we can't save in bulk fall back to the USGS one for the same square. */
async function fromTrips(url) {
  const u = new URL(url);
  if (u.searchParams.get('v') === '3d' || u.origin === location.origin) u.search = '';
  const want = [u.href],
    T = 'https://basemap.nationalmap.gov/arcgis/rest/services/';
  let m = u.pathname.match(/World_Imagery\/MapServer\/tile\/(.+)$/);
  if (m) want.push(T + 'USGSImageryOnly/MapServer/tile/' + m[1], T + 'USGSTopo/MapServer/tile/' + m[1]);
  m = u.hostname.endsWith('opentopomap.org') && u.pathname.match(/^\/(\d+)\/(\d+)\/(\d+)\.png$/);
  if (m) want.push(`${T}USGSTopo/MapServer/tile/${m[1]}/${m[3]}/${m[2]}`);
  const names = (await caches.keys()).filter(k => k.startsWith('trip-'));
  for (const w of want)
    for (const k of names) {
      const r = await (await caches.open(k)).match(w);
      if (r) return r;
    }
  return null;
}
// The app's own saved copy of one of its files, newest storage first
async function mine(req, name) {
  for (const k of [name, SHELL, DATA]) {
    const r = await (await caches.open(k)).match(req, { ignoreSearch: true });
    if (r) return r;
  }
  return null;
}

async function cacheFirst(req, name) {
  const c = await caches.open(name);
  const hit = await c.match(req);
  if (hit) return hit;
  try {
    const r = await fetch(req);
    if (r.ok || r.type === 'opaque') c.put(req, r.clone());
    return r;
  } catch (e) {
    return (await fromTrips(req.url)) || Response.error();
  }
}
async function staleWhileRevalidate(req, name) {
  const c = await caches.open(name);
  const hit = await mine(req, name); // the install step saves data in the shell cache
  // only save it again if it changed: rewriting every data file on each open slowed phones down
  const tag = r => r && (r.headers.get('etag') || '').replace('W/', '');
  const net = fetch(req)
    .then(r => {
      if (r.ok && !(hit && tag(r) && tag(r) === tag(hit))) c.put(req, r.clone());
      return r;
    })
    .catch(() => null);
  if (hit) return hit;
  const slow = new Promise(res => setTimeout(() => res(null), 6000)), // weak signal: don't wait forever if a trip has it
    trip = await fromTrips(req.url);
  return (await (trip ? Promise.race([net, slow]) : net)) || trip || Response.error();
}
// app files and baked data: always try the network first so updates show on the next load,
// but give up after a few seconds (weak signal in the field) and use the saved copy
async function freshFirst(req, name, ms = 4000) {
  const c = await caches.open(name);
  const net = fetch(req).then(r => {
    if (r.ok) c.put(req, r.clone());
    return r;
  });
  const timer = new Promise(res => setTimeout(() => res(null), ms));
  try {
    const r = await Promise.race([net, timer]);
    if (r) return r;
  } catch (e) {}
  const hit = (await mine(req, name)) || (await fromTrips(req.url));
  if (hit) return hit;
  try {
    return await net;
  } catch (e) {
    return Response.error();
  }
}
async function networkFirst(req, name) {
  const c = await caches.open(name);
  try {
    const r = await fetch(req);
    if (r.ok) c.put(req, r.clone());
    return r;
  } catch (e) {
    return (await c.match(req)) || (await fromTrips(req.url)) || Response.error();
  }
}
async function trimCache(name, max) {
  const c = await caches.open(name);
  const ks = await c.keys();
  if (ks.length > max) for (const k of ks.slice(0, ks.length - max)) await c.delete(k);
}
let trimming = false;
async function trimTiles() {
  if (trimming) return;
  trimming = true;
  try {
    const c = await caches.open(TILES);
    const ks = await c.keys();
    if (ks.length > MAX_TILES) for (const k of ks.slice(0, ks.length - MAX_TILES)) await c.delete(k);
  } finally {
    trimming = false;
  }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.searchParams.has('trip')) return; // a trip is saving this itself (app.js)
  if (u.origin === location.origin) {
    // data that changes during the day: try the network briefly; everything else opens instantly from the saved copy
    // and refreshes in the background (new versions show on the next open)
    if (/\/data\/(reports|wx|snow|stocking|update_status|post)\.json/.test(u.pathname))
      return e.respondWith(freshFirst(req, DATA, 2500));
    if (u.pathname.includes('/data/')) return e.respondWith(staleWhileRevalidate(req, DATA));
    return e.respondWith(freshFirst(req, SHELL, 2500));
  }
  if (TILE_HOSTS.includes(u.hostname) && /\/tile\/|\.png$/.test(u.pathname)) {
    e.respondWith(cacheFirst(req, TILES));
    if (Math.random() < 0.02) trimTiles();
    return;
  }
  if (u.hostname === 'gis.blm.gov' && u.pathname.includes('/tile/'))
    return e.respondWith(cacheFirst(req, TILES));
  if (
    u.hostname === 'cdnjs.cloudflare.com' ||
    u.hostname.endsWith('gstatic.com') ||
    u.hostname === 'fonts.googleapis.com'
  )
    return e.respondWith(cacheFirst(req, SHELL));
  if (API_HOSTS.includes(u.hostname)) {
    e.respondWith(networkFirst(req, API));
    if (Math.random() < 0.02) trimCache(API, MAX_API);
    return;
  }
});

self.addEventListener('message', async e => {
  const d = e.data || {};
  if (d.type === 'clearTiles') {
    await caches.delete(TILES);
    return;
  }
});
