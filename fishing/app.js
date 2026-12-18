/* Colorado Trout Water: live flows, access, regs & flies.
   Data: USGS Water Data API, Colorado DWR HydroBase REST, CPW Colorado Fishing Atlas (COMaP, SWAs, regs),
   PAD-US, NWS forecasts. Static data in /data is rebuilt by build/build.py. */
(() => {
'use strict';
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS = {get(k, d) { try { const v = localStorage.getItem('cofish.' + k); return v ? JSON.parse(v) : d; } catch { return d; } },
            set(k, v) { try { localStorage.setItem('cofish.' + k, JSON.stringify(v)); } catch {} }};
const CO_BBOX = [-109.1, 36.95, -102.0, 41.05];
const COLORS = {prime: '#1f9d55', good: '#1f9d55', open: '#178f8f', poor: '#d9622b', avoid: '#cf3e4f', unsafe: '#d9622b', snow: '#8b939c', noice: '#8b939c', cold: '#4b7bb8', lowok: '#d99a00', high: '#d99a00', low: '#cf3e4f', blown: '#cf3e4f', hot: '#cf3e4f', ice: '#4b7bb8', unk: '#8b939c', closed: '#cf3e4f'};
const LEVEL = ['', 'Light', 'Good', 'Peak'];
const LEVELC = ['#eee', '#cfe6d6', '#7cc596', '#1f9d55'];
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const S = {waters: [], byId: {}, gauges: {}, usgsSites: {}, medians: {}, hatches: null, reports: {items: {}}, gold: [], spots: null, ramps: null,
  live: {}, temps: {}, liveAt: 0, offline: false, me: null, filter: 'all', sort: 'best', sel: null, tab: 'flies', fav: new Set(LS.get('fav', [])),
  closures: [], stats: {}, series: {}, wx: {}, lakes: [], all: [], seasonal: {}, lakeRegs: [], lt: null, storage: {}, lakeByWc: {}};
const now = () => new Date();
const doy = (d = now()) => { const m = d.getMonth(), D = d.getDate(); return [0,31,60,91,121,152,182,213,244,274,305,335][m] + D - 1; };
const ago = t => { if (!t) return ''; const m = Math.round((Date.now() - t) / 60000); if (m < 1) return 'just now'; if (m < 60) return m + ' min ago'; const h = Math.round(m / 60); if (h < 48) return h + ' h ago'; return Math.round(h / 24) + ' days ago'; };
const fmtQ = q => q == null ? '—' : q >= 100 ? Math.round(q).toLocaleString() : q >= 10 ? q.toFixed(0) : q.toFixed(1);
const km = (a, b) => { const R = 6371, t = Math.PI / 180, dLa = (b[0] - a[0]) * t, dLo = (b[1] - a[1]) * t; const x = Math.sin(dLa / 2) ** 2 + Math.cos(a[0] * t) * Math.cos(b[0] * t) * Math.sin(dLo / 2) ** 2; return 2 * R * Math.asin(Math.sqrt(x)); };
const toast = (msg, ms = 2600) => { const t = $('#toast'); t.textContent = msg; t.style.display = 'block'; clearTimeout(toast.h); toast.h = setTimeout(() => t.style.display = 'none', ms); };
const fetchJSON = async (url, opt = {}) => { const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), opt.timeout || 20000); try { const r = await fetch(url, {signal: ctl.signal, headers: opt.headers}); if (!r.ok) throw new Error(r.status); return await r.json(); } finally { clearTimeout(to); } };
const usgsKey = () => LS.get('usgsKey', '');
const usgsUrl = u => usgsKey() ? u + (u.includes('?') ? '&' : '?') + 'api_key=' + encodeURIComponent(usgsKey()) : u;

/* ------------------------------------------------------------------ map */
const map = L.map('map', {zoomControl: false, preferCanvas: true, minZoom: 6, maxZoom: 18, worldCopyJump: false});
map.fitBounds([[36.99, -109.05], [41.0, -102.05]], innerWidth >= 900 ? {paddingTopLeft: [420, 90], paddingBottomRight: [10, 10]} : {paddingTopLeft: [5, 110], paddingBottomRight: [5, innerHeight * .44]});
L.control.zoom({position: 'bottomright'}).addTo(map);
L.control.scale({imperial: true, metric: false, position: 'bottomright'}).addTo(map);
const USGS = 'https://basemap.nationalmap.gov/arcgis/rest/services/';
const BASES = {
  topo: {name: 'USGS Topo', offline: true, layer: L.tileLayer(USGS + 'USGSTopo/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom: 16, maxZoom: 18, attribution: 'USGS The National Map'})},
  imgtopo: {name: 'USGS Imagery + Topo', offline: true, layer: L.tileLayer(USGS + 'USGSImageryTopo/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom: 16, maxZoom: 18, attribution: 'USGS The National Map'})},
  sat: {name: 'Satellite (Esri World Imagery)', layer: L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom: 19, maxZoom: 19, attribution: 'Esri, Maxar, Earthstar Geographics'})},
  otm: {name: 'OpenTopoMap (contours)', layer: L.tileLayer('https://{s}.tile.opentopomap.org/{z}/{x}/{y}.png', {subdomains: 'abc', maxNativeZoom: 17, maxZoom: 18, attribution: '© OpenStreetMap contributors, SRTM | OpenTopoMap (CC-BY-SA)'})},
};
let baseKey = LS.get('base', 'topo'); if (!BASES[baseKey]) baseKey = 'topo';
BASES[baseKey].layer.addTo(map);

// ArcGIS dynamic export as an image overlay (no extra library)
function dynLayer(url, layers, opacity) {
  const ov = L.imageOverlay('data:image/gif;base64,R0lGODlhAQABAAAAACw=', map.getBounds(), {opacity, interactive: false, zIndex: 3});
  let on = false;
  const upd = () => {
    if (!on) return;
    const b = map.getBounds(), sz = map.getSize();
    const p1 = L.CRS.EPSG3857.project(b.getSouthWest()), p2 = L.CRS.EPSG3857.project(b.getNorthEast());
    const src = `${url}/export?bbox=${p1.x},${p1.y},${p2.x},${p2.y}&bboxSR=3857&imageSR=3857&size=${sz.x},${sz.y}&format=png32&transparent=true&dpi=96&layers=show:${layers}&f=image`;
    const img = new Image(); img.onload = () => { ov.setUrl(src); ov.setBounds(b); }; img.src = src;
  };
  map.on('moveend', upd);
  return {layer: ov, add() { on = true; ov.addTo(map); upd(); }, remove() { on = false; map.removeLayer(ov); }};
}
const NDIS = 'https://ndismaps.nrel.colostate.edu/arcgis/rest/services/FishingAtlas2025/';
const publicLand = dynLayer(NDIS + 'LandAccess2025/MapServer', '0,5', 0.42);
const cpwRegs = dynLayer(NDIS + 'FishingInfo2025/MapServer', '9,33', 0.9);
const hydro = L.tileLayer(USGS + 'USGSHydroCached/MapServer/tile/{z}/{y}/{x}', {maxNativeZoom: 16, maxZoom: 18, opacity: .85, zIndex: 4});

const layerWaters = L.layerGroup().addTo(map);
const layerGold = L.layerGroup();
const layerGauges = L.layerGroup();
const layerSpots = L.layerGroup();
const layerRamps = L.layerGroup();
const layerClosures = L.layerGroup().addTo(map);
const OVER = {
  waters: {name: 'Featured rivers & lakes (colored by conditions)', on: true, add: () => layerWaters.addTo(map), rem: () => map.removeLayer(layerWaters)},
  public: {name: 'Public land & State Wildlife Areas', on: true, add: () => publicLand.add(), rem: () => publicLand.remove()},
  gauges: {name: 'All live stream gauges (cfs)', on: true, add: () => { drawGauges(); zoomLayers(); }, rem: () => map.removeLayer(layerGauges)},
  spots: {name: 'CPW fishing spots: streams & all lakes (zoom in)', on: true, add: async () => { await loadSpots(); zoomLayers(); }, rem: () => map.removeLayer(layerSpots)},
  gold: {name: 'Gold Medal water (CPW)', on: false, add: () => layerGold.addTo(map), rem: () => map.removeLayer(layerGold)},
  regs: {name: 'CPW special regulation stretches', on: false, add: () => cpwRegs.add(), rem: () => cpwRegs.remove()},
  hydro: {name: 'All streams & lakes (USGS hydrography)', on: false, add: () => hydro.addTo(map), rem: () => map.removeLayer(hydro)},
  ramps: {name: 'Boat ramps', on: false, add: async () => { await loadRamps(); layerRamps.addTo(map); }, rem: () => map.removeLayer(layerRamps)},
};
function zoomLayers() {
  const z = map.getZoom();
  if (overState.spots && S.spots && z >= 9) layerSpots.addTo(map); else map.removeLayer(layerSpots);
  if (overState.gauges && z >= 8) layerGauges.addTo(map); else map.removeLayer(layerGauges);
}
map.on('zoomend', () => zoomLayers());
const overState = Object.assign(Object.fromEntries(Object.entries(OVER).map(([k, v]) => [k, v.on])), LS.get('over', {}));

function buildLayerMenu() {
  $('#baseList').innerHTML = Object.entries(BASES).map(([k, b]) => `<label><input type="radio" name="base" value="${k}" ${k === baseKey ? 'checked' : ''}> ${esc(b.name)}</label>`).join('');
  $('#overList').innerHTML = Object.entries(OVER).map(([k, o]) => `<label><input type="checkbox" value="${k}" ${overState[k] ? 'checked' : ''}> ${esc(o.name)}</label>`).join('');
  $('#baseList').onchange = e => { map.removeLayer(BASES[baseKey].layer); baseKey = e.target.value; BASES[baseKey].layer.addTo(map); LS.set('base', baseKey); };
  $('#overList').onchange = e => { const k = e.target.value; overState[k] = e.target.checked; LS.set('over', overState); (overState[k] ? OVER[k].add : OVER[k].rem)(); };
  $('#usgsKey').value = usgsKey();
  $('#usgsKey').onchange = e => { LS.set('usgsKey', e.target.value.trim()); toast('Saved. Refreshing flows…'); loadLive(); };
}
$('#btnLayers').onclick = () => { const o = $('#layers').classList.toggle('open'); $('#btnLayers').setAttribute('aria-expanded', o); };
map.on('click', () => $('#layers').classList.remove('open'));

/* ------------------------------------------------------------------ data loading */
async function loadStatic() {
  const [waters, gauges, usgsSites, medians, hatches, reports, gold, lakes, seasonal, lakeRegs, lt, ginfo] = await Promise.all(
    ['waters', 'gauges', 'usgs_sites', 'medians', 'hatches', 'reports', 'goldmedal', 'lakes', 'seasonal', 'lakeregs', 'laketactics', 'gaugeinfo'].map(n => fetchJSON(`data/${n}.json`, {timeout: 30000}).catch(() => null)));
  S.waters = waters || []; S.gauges = gauges || {}; S.usgsSites = usgsSites || {}; S.medians = medians || {}; S.hatches = hatches; S.reports = reports || {items: {}}; S.gold = gold || [];
  S.seasonal = seasonal || {}; S.lakeRegs = lakeRegs || []; S.lt = lt; S.ginfo = ginfo || {};
  S.waters.forEach(w => { S.byId[w.id] = w; w.mid = w.geo[Math.floor(w.geo.length / 2)]; });
  S.lakes = (lakes || []).map(l => { l.isLake = true; l.center = l.c; delete l.c; l.mid = l.center || l.ll; l.geo = l.poly && l.poly.length ? l.poly.flat() : [l.ll];
    l.river = [l.name]; l.type = KIND[l.kind] || 'Lake'; S.byId[l.id] = l; if (l.wc) S.lakeByWc[l.wc] = l.id; return l; });
  S.all = S.waters.concat(S.lakes);
}
async function loadSpots() {
  if (S.spots) return;
  S.spots = await fetchJSON('data/spots.json').catch(() => []);
  for (const s of S.spots) {
    const m = L.circleMarker(s.ll, {radius: 5, color: '#0f4c81', weight: 2, fillColor: s.t === 'Water Body' ? '#a9d8f2' : '#fff', fillOpacity: 1, bubblingMouseEvents: false});
    m.bindPopup(() => spotPopup(s)); layerSpots.addLayer(m);
  }
}
async function loadRamps() {
  if (S.ramps) return;
  S.ramps = await fetchJSON('data/ramps.json').catch(() => []);
  for (const r of S.ramps) layerRamps.addLayer(L.circleMarker(r.ll, {radius: 6, color: '#5b3a8c', weight: 2, fillColor: '#d9c8f0', fillOpacity: 1, bubblingMouseEvents: false})
    .bindPopup(`<div class="lp"><b>Boat ramp: ${esc(r.n || r.p)}</b><small>${esc(r.p || '')} · ${esc(r.m || '')}</small><div class="links">${navLinks(r.ll)}</div></div>`));
}
function spotPopup(s) {
  return `<div class="lp"><b>${esc(s.p || s.n)}</b><small>${esc(s.w || '')} · ${esc(s.co || '')} County · ${s.e ? s.e.toLocaleString() + ' ft' : ''}</small>
  <div style="margin-top:6px">Access: <b style="display:inline">${esc(s.a || '—')}</b> · Pressure: <b style="display:inline">${esc(s.pr || '—')}</b></div>
  ${s.s && s.s !== 'No' ? `<div>Stocked: ${esc(s.s)}</div>` : ''}${s.gm === 'Yes' ? '<div><span class="gm">GOLD MEDAL</span></div>' : ''}
  ${s.sp && s.sp.length ? `<div><small>Fish (CPW): ${esc(s.sp.join(', '))}</small></div>` : ''}
  ${s.t === 'Water Body' ? `<div><small>Ice fishing (CPW): ${esc(s.ice || 'not listed')}${s.e ? ' · typical ice ' + esc(ICEWIN[band(s.e)]) : ''}</small></div>` : ''}
  ${s.rg && s.rg.length ? `<details><summary>Special regulations (CPW)</summary><ul class="tight">${s.rg.flatMap(i => (S.lakeRegs[i] || {}).regs || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul></details>` : ''}
  ${S.lakeByWc[s.wc] ? `<div class="links"><a href="#w=${S.lakeByWc[s.wc]}">Open lake guide</a></div>` : ''}
  <div class="links">${navLinks(s.ll)}${s.u && /^https:/.test(s.u) ? `<a href="${esc(s.u)}" target="_blank" rel="noopener">Property info</a>` : ''}${s.sv && /^https?:/.test(s.sv) ? `<a href="${esc(s.sv)}" target="_blank" rel="noopener">CPW survey</a>` : ''}</div>
  <small>Source: CPW Colorado Fishing Atlas</small></div>`;
}
const navLinks = (ll, z = 15) => `<a href="https://www.google.com/maps/dir/?api=1&destination=${ll[0]},${ll[1]}" target="_blank" rel="noopener">Directions</a>`
  + `<a href="https://earth.google.com/web/@${ll[0]},${ll[1]},2200a,2500d,35y,0h,45t,0r" target="_blank" rel="noopener">Google Earth</a>`
  + `<a href="https://caltopo.com/map.html#ll=${ll[0]},${ll[1]}&z=${z}&b=mbt" target="_blank" rel="noopener">CalTopo</a>`;

/* ------------------------------------------------------------------ live flows */
async function loadLive() {
  const st = $('#status'); st.textContent = 'Updating flows…';
  const bb = CO_BBOX.join(',');
  const usgs = fetchJSON(usgsUrl(`https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/items?f=json&bbox=${bb}&parameter_code=00060,00010&limit=10000&skipGeometry=true&properties=monitoring_location_id,parameter_code,value,time,qualifier`), {timeout: 25000});
  const dwr = fetchJSON('https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrystation/?format=json&parameter=DISCHRG&pageSize=50000&fields=abbrev,stationName,latitude,longitude,measValue,measDateTime,stationType,usgsStationId,parameter', {timeout: 25000});
  const [u, d] = await Promise.allSettled([usgs, dwr]);
  let ok = 0; const live = {}, temps = {}, dwrMeta = {};
  if (u.status === 'fulfilled') {
    ok++;
    for (const f of u.value.features || []) {
      // a site can carry several time series (old discontinued ones too): keep only the newest reading
      const p = f.properties, id = p.monitoring_location_id;
      const t = Date.parse(p.time), v = p.value == null ? null : parseFloat(p.value);
      if (p.parameter_code === '00060') { if (live[id] && live[id].t >= t) continue; live[id] = {q: v, t, qual: (p.qualifier || []).join(', '), src: 'USGS'}; }
      else if (p.parameter_code === '00010') { if (temps[id] && temps[id].t >= t) continue; temps[id] = v == null ? {c: null, t} : {c: v, f: v * 9 / 5 + 32, t}; }
    }
  }
  if (d.status === 'fulfilled') {
    ok++;
    for (const s of d.value.ResultList || []) {
      // the API also returns reservoir STORAGE (acre-feet) and secondary sensors: keep primary discharge at stream gages only
      if (s.stationType !== 'Stream Gage' || s.parameter !== 'DISCHRG') continue;
      const id = 'DWR:' + s.abbrev; dwrMeta[id] = s;
      if (s.measValue == null) continue;
      // DWR times are local (Mountain) with offset
      live[id] = {q: s.measValue, t: Date.parse(s.measDateTime), qual: '', src: 'DWR'};
    }
  }
  if (ok) {
    S.live = live; S.temps = temps; S.dwrMeta = dwrMeta; S.liveAt = Date.now(); S.offline = false;
    LS.set('live', {at: S.liveAt, live, temps, dwrMeta});
    st.classList.remove('off'); st.textContent = `Live flows · ${ago(S.liveAt)}`;
  } else {
    const c = LS.get('live', null);
    if (c) { S.live = c.live; S.temps = c.temps; S.dwrMeta = c.dwrMeta || {}; S.liveAt = c.at; }
    S.offline = true; st.classList.add('off'); st.textContent = c ? `Offline · flows from ${ago(c.at)}` : 'Offline · no flow data yet';
  }
  computeAll(); drawWaters(); if (overState.gauges) drawGauges(); renderPanel();
}
const fresh = g => !!g && g.q != null && g.q >= 0 && (Date.now() - g.t) < 36 * 3600e3;
const medianFor = (gid, d = doy()) => { const meta = S.gauges[gid]; const u = meta && meta.usgs || (gid.startsWith('USGS-') ? gid : null); const arr = (u && S.medians[u]) || S.medians[gid]; return arr ? arr[d] : null; };
const MON3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const fmtDate = t => { const d = new Date(t); return `${MON3[d.getMonth()]} ${d.getDate()}${d.getFullYear() !== now().getFullYear() ? ', ' + d.getFullYear() : ''}`; };
// why a gauge has no usable live number right now: {kind, short, long}
function gaugeWhy(gid) {
  if (!gid) return null;
  const g = S.live[gid], qual = (g && g.qual) || '', m = now().getMonth() + 1, info = S.ginfo[gid] || {}, dm = S.dwrMeta && S.dwrMeta[gid];
  const name = gName(gid);
  if (g && !/ICE|SEASONAL|BACKWATER|DISCONTINUED/i.test(qual) && Date.now() - g.t < 36 * 3600e3 && g.q != null && g.q >= 0) return null;
  const lastT = g && g.t ? g.t : info.last ? Date.parse(info.last[0] + 'T12:00:00-07:00') : dm && dm.measDateTime ? Date.parse(dm.measDateTime) : null;
  const lastQ = g && g.q != null && g.q >= 0 ? g.q : info.last ? info.last[1] : null;
  const lastTxt = lastT && lastQ != null ? ` Last reading: ${fmtQ(lastQ)} cfs on ${fmtDate(lastT)}.` : '';
  const season = info.season && info.season.length && info.season.length < 12 ? info.season : null;
  const back = season ? MON3[season[0] - 1] : 'spring';
  if (lastT && Date.now() - lastT > 400 * 864e5) return {kind: 'retired', short: 'Gauge retired', long: `${name} stopped reporting in ${new Date(lastT).getFullYear()}, so this water is always estimated from nearby gauges.`};
  if (/SEASONAL/i.test(qual) || (season && !season.includes(m))) return {kind: 'seasonal', short: 'Gauge off for winter', long: `${name} only runs part of the year${season ? ` (about ${MON3[season[0] - 1]}–${MON3[season[season.length - 1] - 1]})` : ''} and is off now; it should be back around ${back}.${lastTxt}`};
  if (/ICE|BACKWATER/i.test(qual)) return {kind: 'ice', short: 'Gauge iced', long: `${name} is flagged ice-affected by USGS, so it isn't reporting a number. That means ice at the gauge, and usually shelf ice along the river too.`};
  if (dm && dm.measValue == null && dm.measDateTime && Date.now() - Date.parse(dm.measDateTime) < 3 * 864e5) return {kind: 'ice', short: [11, 12, 1, 2, 3].includes(m) ? 'Gauge iced' : 'Gauge not reporting', long: `${name} is online but not reporting flow${[11, 12, 1, 2, 3].includes(m) ? ', which in winter almost always means ice at the gauge' : ''}.${lastTxt}`};
  return {kind: 'offline', short: 'Gauge offline', long: `${name} hasn't reported recently.${lastTxt}`};
}

function flowFor(w) {
  const g = S.live[w.gauge];
  const qual = g && g.qual || '';
  if (fresh(g) && !/ICE|SEASONAL|DISCONTINUED/i.test(qual)) return {q: g.q, t: g.t, est: false, gauge: w.gauge, qual};
  const e = w.est;
  const base = {est: true, gauge: w.gauge, qual};
  if (e) {
    // a reading older than 36 h (up to 7 days) still beats no estimate; it is flagged in the text
    const ok = g2 => g2 && g2.q != null && g2.q >= 0 && !/ICE|SEASONAL|BACKWATER/i.test(g2.qual || '');
    const L1 = id => { const r = S.live[id]; return ok(r) && (fresh(r) || Date.now() - r.t < 7 * 864e5) ? r : null; };
    const old = rs => { const t = Math.min(...rs.filter(Boolean).map(r => r.t)); return Date.now() - t > 36 * 3600e3 ? ` (uses a reading from ${Math.round((Date.now() - t) / 864e5)} days ago)` : ''; };
    if (e.m === 'index') {
      const r = L1(e.ref), mP = medianFor(w.gauge), mR = medianFor(e.ref);
      if (r && mP && mR) return {...base, q: r.q * mP / mR, t: r.t, how: `Estimated from ${gName(e.ref)} (${fmtQ(r.q)} cfs) using the two gauges' long-term medians for today${old([r])}.`, ref: e.ref};
    } else if (e.m === 'sum') {
      const rs = e.refs.map(L1);
      if (rs.every(Boolean)) return {...base, q: rs.reduce((a, r) => a + r.q, 0), t: Math.min(...rs.map(r => r.t)), how: 'Estimated by adding gauges: ' + e.refs.map(gName).join(' + ') + old(rs) + '.', ref: e.refs[0]};
      // some gauges iced or off: use their typical flow for today in place of the missing reading
      const meds = e.refs.map((id, i) => rs[i] ? null : medianFor(id));
      if (rs.some(Boolean) && rs.every((r, i) => r || meds[i] != null))
        return {...base, q: rs.reduce((a, r, i) => a + (r ? r.q : meds[i]), 0), t: Math.min(...rs.filter(Boolean).map(r => r.t)), partial: true, ref: e.refs.find((id, i) => rs[i]),
          how: 'Estimated by adding ' + e.refs.map((id, i) => rs[i] ? `${gName(id)} (live ${fmtQ(rs[i].q)} cfs)` : `${gName(id)} (typical ${fmtQ(meds[i])} cfs for today; gauge not reporting)`).join(' + ') + old(rs) + '.'};
    } else if (e.m === 'diff') {
      const a = L1(e.a), b = L1(e.b); if (a && b) return {...base, q: Math.max(0, a.q - b.q), t: Math.min(a.t, b.t), how: `Estimated as ${gName(e.a)} minus ${gName(e.b)}${old([a, b])}.`, ref: e.a};
    } else if (e.m === 'scale') {
      const r = L1(e.ref); if (r) return {...base, q: r.q * e.k, t: r.t, how: `Estimated as ${Math.round(e.k * 100)}% of ${gName(e.ref)} (${fmtQ(r.q)} cfs)${old([r])}.`, ref: e.ref};
    }
  }
  if (g && g.q != null && g.q >= 0 && !/ICE|SEASONAL|DISCONTINUED/i.test(qual) && Date.now() - g.t < 30 * 864e5) return {q: g.q, t: g.t, est: false, stale: !fresh(g), gauge: w.gauge, qual};
  // last resort: seasonal median at the primary gauge
  const info = S.ginfo[w.gauge];
  // a real reading from the last three weeks beats a long-term typical value
  if (info && info.last) { const lt = Date.parse(info.last[0] + 'T12:00:00-07:00');
    if (Date.now() - lt < 21 * 864e5 && Date.now() - lt > 36 * 3600e3) return {...base, q: info.last[1], t: null, typical: true, winterEst: true, how: `Rough estimate: the gauge's last reading (${fmtQ(info.last[1])} cfs on ${fmtDate(lt)}) before it stopped reporting.`}; }
  const m = medianFor(w.gauge);
  if (m != null) return {...base, q: m, t: null, how: `Showing the long-term median for today's date: typical, not current.`, typical: true};
  // gauge off for the season with no winter record: the last reading before it shut off is the best guide to baseflow
  if (info && info.last) {
    const lt = Date.parse(info.last[0] + 'T12:00:00-07:00');
    if (Date.now() - lt < 200 * 864e5) return {...base, q: info.last[1], t: null, typical: true, winterEst: true, how: `Rough estimate: the last reading before the gauge shut off (${fmtQ(info.last[1])} cfs on ${fmtDate(lt)}). Winter baseflow is usually at or a little below late-fall flow, and ice can hold some water back.`};
    if (info.fall != null) return {...base, q: info.fall, t: null, typical: true, winterEst: true, how: `Rough estimate from this gauge's typical late-season flow (${fmtQ(info.fall)} cfs).`};
  }
  return null;
}
const gName = id => (S.gauges[id] && S.gauges[id].name) || (S.usgsSites[id] && S.usgsSites[id][0]) || (S.dwrMeta && S.dwrMeta[id] && S.dwrMeta[id].stationName) || id;
const tempFor = w => { const ids = [w.gauge, S.gauges[w.gauge] && S.gauges[w.gauge].usgs].filter(Boolean); for (const id of ids) { const t = S.temps[id]; if (t && t.c != null && Date.now() - t.t < 36 * 3600e3) return t; } return null; };

function flowCondition(w, f, temp) {
  if (closureFor(w)) return {code: 'closed', label: 'Closure / advisory', color: COLORS.closed};
  if (!f || f.typical) { const why = gaugeWhy(w.gauge); return {code: 'unk', label: why ? why.short : f ? 'Typical (no live data)' : 'No flow data', color: COLORS.unk}; }
  if (/ICE/i.test(f.qual || '') && !f.est) return {code: 'ice', label: 'Ice-affected gauge', color: COLORS.ice};
  const [lo, ilo, ihi, hi] = w.flow, q = f.q;
  let c;
  const med = medianFor(w.gauge);
  if (q < ilo) {
    // seasonal context: winter base flows are naturally below summer "ideal" ranges
    // no typical value for winter (seasonal gauge): don't call normal winter baseflow "very low"
    if (q < lo && !(med && q >= 0.4 * med) && !(med == null && [10, 11, 0, 1, 2].includes(now().getMonth()))) c = {code: 'low', label: 'Very low'};
    else { const mon = MONTHS[now().getMonth()], r = med ? q / med : 0;
      c = {code: 'lowok', label: r >= 1.25 ? `Above normal for ${mon}` : r >= 0.85 ? `Typical ${mon} flow` : 'Low & clear'}; }
  }
  else if (q <= ihi) c = {code: 'prime', label: 'Prime flows'};
  else if (q < hi) c = {code: 'high', label: 'High: fish edges'};
  else c = {code: 'blown', label: 'Blown out / unsafe'};
  const mo = now().getMonth(), tail = /tailwater/i.test(w.type);
  // Dec-Feb: freestones run cold with shelf ice; fishable on warm afternoons but not "fishing well"
  if (['prime', 'lowok'].includes(c.code) && [11, 0, 1].includes(mo) && !tail) c = {code: 'cold', label: c.code === 'prime' ? 'Fishable (cold, check ice)' : 'Low & cold (check ice)'};
  if (temp && temp.f >= 70) c = {code: 'hot', label: 'Too warm for trout'};
  c.color = COLORS[c.code];
  return c;
}
function condition(w, f, temp) {
  const c = flowCondition(w, f, temp);
  if (c.code === 'closed') { w.alerts = seasonalFor(w); w.rv = repVerdict(w.id); return c; }
  return applyOverrides(w, c);
}
const BASESCORE = {good: 86, poor: 25, avoid: 5, prime: 80, cold: 48, lowok: 62, high: 52, low: 30, blown: 8, hot: 5, ice: 35, unk: 40, closed: 0};
function score(w) {
  const m = now().getMonth();
  const bugs = hatchList(w).map(b => b.m[m]).sort((a, b) => b - a).slice(0, 3);
  let s = BASESCORE[w.c.code] + bugs.reduce((a, b) => a + b, 0) * 1.5 + w.rating * 2;
  if (w.temp && w.temp.f >= 66) s -= 10;
  // season: tailwaters carry winter and runoff; freestones shine summer-fall
  const tail = /tailwater/i.test(w.type);
  if ([11, 0, 1].includes(m)) s += tail ? 10 : -10;
  if ([4, 5].includes(m)) s += tail ? 10 : -4;
  if (w.f && w.f.est) s -= 3;
  if ((w.alerts || []).some(a => a.level === 'limited')) s -= 10;
  return Math.max(0, Math.min(100, Math.round(s)));
}
function computeAll() {
  for (const w of S.waters) { w.f = flowFor(w); w.temp = tempFor(w); w.c = condition(w, w.f, w.temp); w.score = score(w); w.dist = S.me ? km(S.me, nearestPt(w, S.me)) : null; }
  for (const w of S.lakes) { w.c = lakeCondition(w); w.score = lakeScore(w); w.dist = S.me ? km(S.me, nearestPt(w, S.me)) : null; }
}
const nearestPt = (w, p) => { let best = w.geo[0], bd = 1e9; for (let i = 0; i < w.geo.length; i += 4) { const d = km(p, w.geo[i]); if (d < bd) { bd = d; best = w.geo[i]; } } return best; };

/* ------------------------------------------------------------------ hatches */
function hatchList(w) {
  const H = S.hatches; if (!H) return [];
  const prof = H.profiles[w.profile] || H.profiles.freestone_mid; const ov = H.overrides[w.id] || {};
  return prof.map(k => ({k, bug: H.bugs[k], m: ov[k] || H.bugs[k].m})).filter(b => b.bug && b.m.some(v => v > 0));
}

/* ------------------------------------------------------------------ drawing */
const lineOf = w => w.geo;
function drawWaters() {
  layerWaters.clearLayers(); layerGold.clearLayers();
  for (const g of S.gold) layerGold.addLayer(L.polyline(g.c, {color: '#c9971c', weight: 7, opacity: .55, interactive: false}));
  const vis = filtered();
  const ids = new Set(vis.map(w => w.id));
  for (const w of S.lakes) {
    if (!ids.has(w.id)) continue;
    const col = w.c.color, sel = S.sel === w.id;
    const open = e => { L.DomEvent.stopPropagation(e); openWater(w.id); };
    if (w.poly) {
      const pg = L.polygon(w.poly, {color: w.gm ? '#c9971c' : col, weight: sel ? 4 : w.gm ? 3 : 2, opacity: .95, fillColor: col, fillOpacity: sel ? .38 : .22, bubblingMouseEvents: false});
      pg.on('click', open); pg.bindTooltip(`${esc(w.name)} · ${esc(w.c.label)}`, {sticky: true}); layerWaters.addLayer(pg);
    }
    const mk = L.marker(w.center || w.ll, {icon: L.divIcon({className: 'lkPin' + (sel ? ' sel' : ''), html: `<i style="background:${col}"></i>`, iconSize: [18, 18], iconAnchor: [9, 9]}), keyboard: false});
    mk.on('click', open); mk.bindTooltip(esc(w.name), {direction: 'top', offset: [0, -8]}); layerWaters.addLayer(mk);
  }
  for (const w of S.waters) {
    if (!ids.has(w.id)) continue;
    const col = w.c.color, sel = S.sel === w.id;
    if (w.gm) layerWaters.addLayer(L.polyline(lineOf(w), {color: '#c9971c', weight: sel ? 13 : 10, opacity: .55, interactive: false}));
    // whole reach (unknown / private) dashed, public stretches solid
    layerWaters.addLayer(L.polyline(lineOf(w), {color: col, weight: sel ? 5 : 3.5, opacity: .9, dashArray: '5 7', interactive: false}));
    for (const p of w.pub) layerWaters.addLayer(L.polyline(p.c, {color: col, weight: sel ? 8 : 6, opacity: 1, interactive: false}));
    const hit = L.polyline(lineOf(w), {color: '#000', weight: 22, opacity: 0.001, bubblingMouseEvents: false});
    hit.on('click', e => { L.DomEvent.stopPropagation(e); openWater(w.id); });
    hit.bindTooltip(`${esc(w.name)} · ${w.f ? fmtQ(w.f.q) + ' cfs' : 'no data'}`, {sticky: true});
    layerWaters.addLayer(hit);
    // label marker at low zoom
    const mk = L.circleMarker(w.mid, {radius: sel ? 9 : 7, color: '#fff', weight: 2, fillColor: col, fillOpacity: 1, bubblingMouseEvents: false});
    mk.on('click', e => { L.DomEvent.stopPropagation(e); openWater(w.id); });
    mk.bindTooltip(esc(w.name), {direction: 'top'});
    layerWaters.addLayer(mk);
  }
}
let gaugeDrawn = false;
function drawGauges() {
  layerGauges.clearLayers();
  const add = (id, ll, name) => {
    const g = S.live[id]; if (!fresh(g)) return;
    const med = medianFor(id); const pct = med ? g.q / med : null;
    const col = pct == null ? '#2f6f9f' : pct < .5 ? '#cf3e4f' : pct < .8 ? '#d99a00' : pct <= 1.5 ? '#1f9d55' : '#2f6f9f';
    const m = L.circleMarker(ll, {radius: 4.5, color: '#fff', weight: 1.5, fillColor: col, fillOpacity: .95, bubblingMouseEvents: false});
    m.bindTooltip(`${fmtQ(g.q)} cfs`, {permanent: map.getZoom() >= 11, direction: 'right', className: 'gaugeLbl', offset: [4, 0]});
    m.bindPopup(() => gaugePopup(id, name, g, med));
    layerGauges.addLayer(m);
  };
  for (const [id, v] of Object.entries(S.usgsSites)) add(id, [v[1], v[2]], v[0]);
  const seen = new Set(Object.keys(S.usgsSites).map(k => k.slice(5)));
  for (const [id, s] of Object.entries(S.dwrMeta || {})) { if (s.stationType !== 'Stream Gage' || (s.usgsStationId && seen.has(s.usgsStationId))) continue; add(id, [s.latitude, s.longitude], s.stationName); }
  gaugeDrawn = true;
}
map.on('zoomend', () => { if (overState.gauges && gaugeDrawn) { const z = map.getZoom(); layerGauges.eachLayer(l => { const t = l.getTooltip(); if (!t) return; l.unbindTooltip(); l.bindTooltip(t.getContent(), {permanent: z >= 11, direction: 'right', className: 'gaugeLbl', offset: [4, 0]}); }); } });
function gaugePopup(id, name, g, med) {
  const url = id.startsWith('USGS-') ? `https://waterdata.usgs.gov/monitoring-location/${id}/` : `https://dwr.state.co.us/Tools/Stations/${id.slice(4)}`;
  const t = S.temps[id] && S.temps[id].c != null ? S.temps[id] : null;
  return `<div class="lp"><b>${esc(name)}</b><div style="font-size:18px;font-weight:800">${fmtQ(g.q)} cfs</div>
  ${med ? `<small>${Math.round(g.q / med * 100)}% of the median for today (${fmtQ(med)} cfs)</small><br>` : ''}${t ? `<small>Water ${t.f.toFixed(0)}°F</small><br>` : ''}
  <small>${esc(g.src)} · ${ago(g.t)}${g.qual ? ' · ' + esc(g.qual) : ''}</small><div class="links"><a href="${url}" target="_blank" rel="noopener">Gauge page</a></div></div>`;
}

/* ------------------------------------------------------------------ closures (CPW drought/voluntary) */
async function loadClosures() {
  const base = 'https://services5.arcgis.com/ttNGmDvKQA7oeDQ3/arcgis/rest/services/Drought_Related_Fishing_Regulations/FeatureServer/';
  const res = await Promise.allSettled([1, 2].map(l => fetchJSON(base + l + '/query?where=1%3D1&outFields=*&outSR=4326&f=geojson', {timeout: 15000})));
  S.closures = [];
  // CPW keeps ended closures in the layer, with "Dates" like "7/29/26 - 10/7/26" or "10/2/25 - current": keep only active ones
  const pd = s => { const m = String(s || '').trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})$/); if (!m) return null; const y = +m[3] < 100 ? 2000 + +m[3] : +m[3]; return new Date(y, +m[1] - 1, +m[2], 23, 59); };
  const active = p => { const parts = String(p.Dates || '').split('-'); if (parts.length < 2) return !!p.Water; const st = pd(parts[0]), en = parts.slice(1).join('-').trim(); if (st && st > now()) return false; if (/current|present|ongoing/i.test(en)) return true; const e = pd(en); return e ? e >= now() : false; };
  res.forEach((r, i) => { if (r.status !== 'fulfilled') return; for (const f of r.value.features || []) { if (!f.geometry || !f.properties || !f.properties.Water || !active(f.properties)) continue; S.closures.push({kind: (f.properties.Type || '') + ' closure', props: f.properties, geo: f.geometry}); } });
  layerClosures.clearLayers();
  for (const c of S.closures) {
    const gj = L.geoJSON(c.geo, {style: {color: '#cf3e4f', weight: 7, opacity: .9}, pointToLayer: (f, ll) => L.circleMarker(ll, {radius: 9, color: '#fff', weight: 2, fillColor: '#cf3e4f', fillOpacity: 1, bubblingMouseEvents: false}), bubblingMouseEvents: false});
    gj.bindPopup(closureHtml(c)); layerClosures.addLayer(gj);
  }
  if (S.closures.length) { computeAll(); drawWaters(); renderPanel(); }
}
function closureHtml(c) {
  const p = c.props, link = /^https:/.test(p.URL || '') ? p.URL : null;
  return `<b>${esc(c.kind.trim())}: ${esc(p.Water)}</b>${p.Location ? `<div>${esc(p.Location)}</div>` : ''}${p.Reason ? `<div>${esc(p.Reason)}</div>` : ''}${p.Dates ? `<div><small>${esc(p.Dates)}</small></div>` : ''}${link ? `<div class="links"><a href="${esc(link)}" target="_blank" rel="noopener">CPW notice</a></div>` : ''}`;
}
function closureFor(w) {
  if (!S.closures.length) return null;
  for (const c of S.closures) {
    const pts = []; const walk = a => typeof a[0] === 'number' ? pts.push([a[1], a[0]]) : a.forEach(walk); walk(c.geo.coordinates);
    const nm = String(c.props.Water || '').toLowerCase().replace(/river|creek/g, '').trim();
    if (nm && !w.river.some(r => r.toLowerCase().includes(nm.split(' ')[0]))) continue;
    for (let i = 0; i < pts.length; i += Math.max(1, Math.floor(pts.length / 60))) for (let j = 0; j < w.geo.length; j += 4) if (km(pts[i], w.geo[j]) < 0.4) return c;
  }
  return null;
}

/* ------------------------------------------------------------------ ownership check on map tap */
map.on('click', async e => {
  if (map.getZoom() < 11) { if (map.getZoom() >= 8) toast('Zoom in further, then tap to check land ownership'); return; }
  const ll = e.latlng, pt = `${ll.lng},${ll.lat}`;
  const pop = L.popup({maxWidth: 260}).setLatLng(ll).setContent('<small>Checking land ownership…</small>').openOn(map);
  const q = (url, fields) => fetchJSON(`${url}/query?geometry=${pt}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=${fields}&returnGeometry=false&f=json`, {timeout: 12000}).then(d => d.features || []).catch(() => null);
  const [comap, cpw] = await Promise.all([q(NDIS + 'LandAccess2025/MapServer/5', 'NAME,MANAGER_DETAIL,MGMT_DESCRIPTION,PUBLIC_ACCESS'), q(NDIS + 'LandAccess2025/MapServer/0', 'PropName,PropType,CPW_URL')]);
  let html = '', any = false;
  for (const f of cpw || []) { const a = f.attributes; any = true; html += `<div><b>${esc(a.PropName)}</b><small> · CPW ${esc(a.PropType)}</small>${a.CPW_URL && /^https:/.test(a.CPW_URL) ? ` <a href="${esc(a.CPW_URL)}" target="_blank" rel="noopener">rules</a>` : ''}</div>`; }
  for (const f of comap || []) { const a = f.attributes; any = true; html += `<div><b>${esc(a.NAME || a.MANAGER_DETAIL)}</b><small> · ${esc(a.MANAGER_DETAIL)}${a.MGMT_DESCRIPTION ? ' · ' + esc(a.MGMT_DESCRIPTION) : ''} · public access: ${esc(a.PUBLIC_ACCESS || '?')}</small></div>`; }
  if (comap === null && cpw === null) {
    const pad = await fetchJSON(`https://services.arcgis.com/v01gqwM5QqNysAAi/ArcGIS/rest/services/PADUS_Public_Access/FeatureServer/0/query?geometry=${pt}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=Unit_Nm,MngNm_Desc,Pub_Access,Category&returnGeometry=false&f=json`).then(d => d.features || []).catch(() => null);
    if (pad === null) { pop.setContent('<small>Couldn\'t reach land-ownership services (offline?). Turn on the public-land layer while you have signal.</small>'); return; }
    for (const f of pad) { const a = f.attributes; any = true; html += `<div><b>${esc(a.Unit_Nm)}</b><small> · ${esc(a.MngNm_Desc)} · ${esc({OA: 'open access', RA: 'restricted access', XA: 'closed', UK: 'unknown'}[a.Pub_Access] || a.Pub_Access)}</small></div>`; }
  }
  pop.setContent(`<div class="lp">${any ? '<b style="color:#1f9d55">Public land on record</b>' + html : '<b style="color:#cf3e4f">No public land on record here</b><small>Treat as private. In Colorado the landowner owns the streambed: do not wade, anchor or stand on it without permission.</small>'}
  <div class="links">${navLinks([ll.lat, ll.lng])}</div><small>COMaP / CPW / PAD-US. Boundaries are approximate; obey posted signs.</small></div>`);
});

/* ------------------------------------------------------------------ filters, list */
const REGIONS = ['South Platte & Front Range', 'Central Mountains', 'Gunnison & Southwest', 'North & Northwest'];
const CHIPS = [['all', 'All waters'], ['now', 'Fishing well now'], ['fav', 'Saved'], ['rivers', 'Rivers'], ['lakes', 'Lakes'], ['alpine', 'Alpine lakes'], ['gm', 'Gold Medal'], ['tail', 'Tailwaters'], ...REGIONS.map(r => ['r:' + r, r])];
const isNow = w => w.isLake ? (w.c.code === 'good' || (w.c.code === 'open' && ['spring', 'fall'].includes(w.season) && w.rating >= 4 && w.score >= 70))
                            : (['prime', 'lowok', 'good'].includes(w.c.code) && w.score >= 65);
function filtered() {
  const f = S.filter;
  return S.all.filter(w => f === 'all' || (f === 'now' && isNow(w)) || (f === 'gm' && w.gm) || (f === 'tail' && !w.isLake && /tailwater/i.test(w.type)) || (f === 'fav' && S.fav.has(w.id))
    || (f === 'rivers' && !w.isLake) || (f === 'lakes' && w.isLake) || (f === 'alpine' && w.isLake && w.kind === 'alpine') || (f.startsWith('r:') && w.region === f.slice(2)));
}
function buildChips() {
  $('#chips').innerHTML = CHIPS.map(([k, l]) => `<button class="chip" data-k="${esc(k)}" aria-pressed="${S.filter === k}">${esc(l)}</button>`).join('');
  $('#chips').onclick = e => { const b = e.target.closest('.chip'); if (!b) return; S.filter = b.dataset.k; buildChips(); drawWaters(); S.sel = null; renderPanel(); setPanel('mid'); };
}
function sorted(list) {
  const by = {best: (a, b) => b.score - a.score, near: (a, b) => (a.dist ?? 1e9) - (b.dist ?? 1e9), rating: (a, b) => b.rating - a.rating || b.score - a.score, name: (a, b) => a.name.localeCompare(b.name)}[S.sort];
  return list.slice().sort(by);
}
function stars(r) { const f = Math.floor(r), h = r - f >= .5; return '★'.repeat(f) + (h ? '½' : '') ; }
function renderList() {
  const list = sorted(filtered());
  const label = (CHIPS.find(c => c[0] === S.filter) || [])[1];
  return `<div class="listHead"><h2>${esc(label === 'All waters' ? 'Colorado rivers & lakes' : label)}</h2>
    <select id="sortSel" aria-label="Sort">${[['best', 'Best right now'], ['near', 'Nearest'], ['rating', 'Top rated'], ['name', 'A–Z']].map(([k, l]) => `<option value="${k}" ${S.sort === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
  <div class="sub">${list.length} ${['lakes', 'alpine'].includes(S.filter) ? 'lakes' : 'waters'} · flows ${S.offline ? 'saved ' : ''}${ago(S.liveAt)} · ${MONTHS[now().getMonth()]} hatches</div>
  <div class="legend"><span><i class="dot" style="background:${COLORS.prime}"></i>Prime / fishing well</span><span><i class="dot" style="background:${COLORS.lowok}"></i>Low or high</span><span><i class="dot" style="background:${COLORS.cold}"></i>Cold / ice season</span><span><i class="dot" style="background:${COLORS.open}"></i>Open water (lakes)</span><span><i class="dot" style="background:${COLORS.low}"></i>Poor / closed / unsafe</span><span><i class="dot" style="background:${COLORS.unk}"></i>No data / snowbound</span><span>Rivers: solid = public, dashed = private/unknown</span></div>
  ${list.map(w => `<button class="wrow" data-id="${w.id}"><i class="dot" style="background:${w.c.color}"></i>
    <span><b>${esc(w.name)}${w.gm ? '<span class="gm">GOLD</span>' : ''}${w.isLake ? `<span class="lkb">${w.kind === 'alpine' ? 'ALPINE' : 'LAKE'}</span>` : ''}</b><small>${esc(w.region)} · <span class="stars">${stars(w.rating)}</span>${w.dist != null ? ' · ' + Math.round(w.dist * .621) + ' mi' : ''}</small></span>
    <span class="q">${w.isLake ? `<span class="qs">${w.el ? w.el.toLocaleString() + ' ft' : 'lake'}</span>` : w.f ? (w.f.typical ? '~' + fmtQ(w.f.q) : fmtQ(w.f.q) + (w.f.est ? '*' : '')) : '—'}<small style="color:${w.c.color}">${esc(w.c.label)}</small></span></button>`).join('') || '<p class="sub">No waters match this filter right now.</p>'}
  <p class="src" style="margin-top:14px">Rivers: * estimated flow · ~ typical for today (gauge offline or iced). Lakes: ice status is the typical season for the lake's elevation unless a dated report says otherwise. Flows: USGS Water Data &amp; Colorado DWR (live). Access: CPW Fishing Atlas, COMaP, PAD-US. Regulations: CPW. Fly reports: local shops, summarized daily. Always confirm regulations and posted boundaries on the water.</p>`;
}

/* ------------------------------------------------------------------ detail */
async function openWater(id, fly = true) {
  const w = S.byId[id]; if (!w) return;
  S.sel = id; drawWaters(); renderPanel(); setPanel(innerWidth >= 900 ? 'mid' : 'mid');
  if (w.isLake && !S.spots) loadSpots().then(() => { if (S.sel === w.id) renderPanel(true); });
  if (fly) map.fitBounds(L.latLngBounds(w.geo).pad(w.isLake && w.geo.length < 3 ? 0 : .25), {maxZoom: w.isLake ? 14 : 18, paddingTopLeft: innerWidth >= 900 ? [430, 80] : [10, 120], paddingBottomRight: innerWidth >= 900 ? [20, 20] : [10, innerHeight * .46]});
  history.replaceState(null, '', '#w=' + id);
  loadDetailData(w);
}
async function loadDetailData(w) {
  if (w.isLake) {
    const jobs = [];
    if (w.dwr && !S.storage[w.id]) jobs.push(fetchStorage(w.dwr).then(s => S.storage[w.id] = s).catch(() => S.storage[w.id] = []));
    if (!S.wx[w.id]) jobs.push(fetchWx(w).then(x => S.wx[w.id] = x).catch(() => S.wx[w.id] = null));
    await Promise.all(jobs);
    if (S.sel === w.id) renderPanel(true);
    return;
  }
  const gid = (w.f && w.f.est && w.f.ref && !fresh(S.live[w.gauge])) ? w.f.ref : w.gauge;
  const meta = S.gauges[w.gauge]; const u = meta && meta.usgs;
  const jobs = [];
  if (!S.series[gid]) jobs.push(fetchSeries(gid).then(s => S.series[gid] = s).catch(() => S.series[gid] = []));
  if (u && !S.stats[u]) jobs.push(fetchJSON(`data/stats/${u}.json`).then(s => S.stats[u] = s).catch(() => S.stats[u] = null));
  if (!S.wx[w.id]) jobs.push(fetchWx(w).then(x => S.wx[w.id] = x).catch(() => S.wx[w.id] = null));
  await Promise.all(jobs);
  if (S.sel === w.id) renderPanel(true);
}
async function fetchSeries(id) {
  if (id.startsWith('USGS-')) {
    const d = await fetchJSON(usgsUrl(`https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?f=json&monitoring_location_id=${id}&parameter_code=00060&time=P7D&skipGeometry=true&properties=time,value&limit=3000`));
    return (d.features || []).map(f => [Date.parse(f.properties.time), parseFloat(f.properties.value)]).filter(p => !isNaN(p[1])).sort((a, b) => a[0] - b[0]);
  }
  const s = new Date(Date.now() - 7 * 864e5), ds = `${s.getMonth() + 1}%2F${s.getDate()}%2F${s.getFullYear()}`;
  const d = await fetchJSON(`https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrytimeserieshour/?format=json&abbrev=${id.slice(4)}&parameter=DISCHRG&startDate=${ds}&fields=measDate,measValue&pageSize=5000`);
  return (d.ResultList || []).filter(r => r.measValue != null).map(r => [Date.parse(r.measDate + '-07:00'), r.measValue]);
}
async function fetchWx(w) {
  const p = w.mid.map(v => v.toFixed(4));
  const pt = await fetchJSON(`https://api.weather.gov/points/${p[0]},${p[1]}`, {timeout: 12000});
  const fc = await fetchJSON(pt.properties.forecast, {timeout: 12000});
  return fc.properties.periods.slice(0, 6);
}
function trend(series) {
  if (!series || series.length < 4) return null;
  const last = series[series.length - 1], t0 = last[0] - 24 * 3600e3;
  let prev = series[0]; for (const p of series) if (p[0] <= t0) prev = p;
  const ch = (last[1] - prev[1]) / Math.max(1, prev[1]);
  return {ch, label: ch > .15 ? 'Rising' : ch < -.15 ? 'Dropping' : 'Steady', arrow: ch > .15 ? '↑' : ch < -.15 ? '↓' : '→'};
}
function sparkSVG(series, w) {
  if (!series || series.length < 2) return '<p class="sub">7-day history unavailable.</p>';
  const W = 600, H = 90, xs = series.map(p => p[0]), ys = series.map(p => p[1]);
  const [, ilo, ihi] = w.flow;
  const ymax = Math.max(...ys, ihi * 1.05), ymin = Math.min(0, ...ys);
  const X = t => (t - xs[0]) / (xs[xs.length - 1] - xs[0] || 1) * W, Y = v => H - 4 - (v - ymin) / (ymax - ymin || 1) * (H - 14);
  const pts = series.map(p => `${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(' ');
  const days = []; for (let t = new Date(xs[0]).setHours(24, 0, 0, 0); t < xs[xs.length - 1]; t += 864e5) days.push(t);
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Flow over the last 7 days">
    <rect x="0" y="${Y(ihi)}" width="${W}" height="${Math.max(0, Y(ilo) - Y(ihi))}" fill="#1f9d55" opacity=".12"/>
    ${days.map(t => `<line x1="${X(t)}" x2="${X(t)}" y1="0" y2="${H}" stroke="#999" stroke-opacity=".25" stroke-width="1"/>`).join('')}
    <polyline points="${pts}" fill="none" stroke="#1d6fa5" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>
    <div class="scaleLbl"><span>7 days ago</span><span>green band = ideal ${fmtQ(ilo)}–${fmtQ(ihi)} cfs</span><span>now</span></div>`;
}
function scaleBar(w) {
  const [lo, ilo, ihi, hi] = w.flow; const q = w.f && w.f.q;
  // piecewise positions: 0..lo -> 0..12%, lo..ilo -> 12..30, ilo..ihi -> 30..70, ihi..hi -> 70..88, >hi -> 88..100
  const pos = v => v <= lo ? v / lo * 12 : v <= ilo ? 12 + (v - lo) / (ilo - lo) * 18 : v <= ihi ? 30 + (v - ilo) / (ihi - ilo) * 40 : v <= hi ? 70 + (v - ihi) / (hi - ihi) * 18 : Math.min(99, 88 + (v - hi) / hi * 12);
  return `<div class="scale">${q != null ? `<i style="left:${pos(q).toFixed(1)}%"></i>` : ''}</div><div class="scaleLbl"><span>${fmtQ(lo)}</span><span>${fmtQ(ilo)}</span><span>${fmtQ(ihi)}</span><span>${fmtQ(hi)} cfs</span></div>`;
}
function tips(w) {
  const t = [], c = w.c.code, m = now().getMonth(), tf = w.temp && w.temp.f;
  if (c === 'blown') { t.push('Above the safe wading range. Stay off the water or fish only soft edges from the bank. Tailwaters are the best bet during runoff.'); }
  if (c === 'high') t.push('Higher than ideal: fish soft edges, inside bends and seams behind structure. Go heavier (stonefly + worm or streamer) on 3x-4x.');
  if (c === 'low' || c === 'lowok') t.push('Low, clear water: lengthen leaders (10-12 ft), drop to 6x-7x, downsize flies, approach from downstream and keep a low profile.');
  if (c === 'hot' || (tf && tf >= 66)) t.push(`Water is ${tf ? tf.toFixed(0) + '°F' : 'warm'}: fish dawn to late morning, land fish fast, keep them wet. Stop fishing trout at 70°F.`);
  if ((tf && tf < 40) || [11, 0, 1].includes(m)) t.push('Cold water: fish 10 am–3 pm when it warms, slow and deep in walking-speed runs. Midges rule; watch for rising fish in slick water mid-day.');
  if ([2, 3].includes(m)) t.push('Pre-runoff: cloudy afternoons bring BWOs; rainbows spawn. Fish eggs and nymphs below gravel redds, never on them.');
  if ([4, 5].includes(m) && !/tailwater/i.test(w.type)) t.push('Runoff season on freestones: if it\'s high and brown, head to a tailwater. As it drops and clears it can fish great.');
  if ([6, 7].includes(m)) t.push('Summer: dry-dropper rigs and terrestrials. Fish early and late on hot days.');
  if ([8, 9].includes(m)) t.push('Fall: BWOs on gray days and aggressive pre-spawn browns. Swing streamers on overcast days; avoid spawning redds.');
  const tr = trend(S.series[w.gauge]); if (tr && tr.ch > .3) t.push('Flows jumped in the last 24 h: expect dirtier water. Worms and streamers along the edges can shine.');
  return t;
}
function alternatives(w) {
  return S.waters.filter(o => o.id !== w.id && ['prime', 'good'].includes(o.c.code)).map(o => ({o, d: km(w.mid, o.mid)})).sort((a, b) => a.d - b.d).slice(0, 3);
}
function gStatus(w) {
  const f = w.f;
  if (f && !f.est && !f.typical && !f.stale) return '';
  const why = gaugeWhy(w.gauge);
  const m = now().getMonth(), tail = /tailwater/i.test(w.type);
  const icy = !tail && [10, 11, 0, 1, 2].includes(m) && why && ['ice', 'seasonal'].includes(why.kind);
  return (why ? `<p class="src"><b style="display:inline">Gauge status:</b> ${esc(why.long)}</p>` : '')
    + (icy ? `<p class="src"><b style="display:inline">Ice outlook:</b> in winter this water is often partly or mostly iced over. Open water is mostly in riffles, spring-fed runs and below dams. Check the latest report on the Flies tab before you drive.</p>` : '');
}
function renderDetail() {
  const w = S.byId[S.sel]; if (!w) return renderList();
  if (w.isLake) return renderLake(w);
  const f = w.f, c = w.c, meta = S.gauges[w.gauge] || {}, u = meta.usgs, st = u && S.stats[u];
  const d = doy(), pc = st && st.p && st.p[d];
  const med = pc ? pc[2] : medianFor(w.gauge);
  const series = S.series[(f && f.est && f.ref && !fresh(S.live[w.gauge])) ? f.ref : w.gauge];
  const tr = trend(series);
  const closure = closureFor(w);
  const wx = S.wx[w.id];
  let pctTxt = '';
  if (f && med && !f.typical) { const p = f.q / med; pctTxt = `${Math.round(p * 100)}% of normal for ${MONTHS[now().getMonth()]} ${now().getDate()}` + (pc ? ` (typical range ${fmtQ(pc[1])}–${fmtQ(pc[3])} cfs, ${st.n} yrs)` : ''); }
  const rv = w.rv, al = w.alerts || [];
  const verdict = {good: c.lowFlow ? 'A recent shop report says it is fishing well even though the gauge reads low (winter gauges are often ice-affected).' : 'A recent shop report says it is fishing well.', poor: `A recent shop report rates it poor right now. ${rv ? rv.r.summary : ''}`, avoid: `A recent shop report asks anglers to skip it for now. ${rv ? rv.r.summary : ''}`, prime: 'Flows are in the sweet spot. Go fish.', lowok: 'Fishable, but low and clear. Stealth and small flies.', cold: 'Winter freestone: fish the warmest hours (11 am to 3 pm) in slow, deep runs, and watch for shelf ice and slush. A tailwater will usually fish better until spring.', high: 'High but fishable from the edges if you wade carefully.', low: 'Very low water: tough fishing and stressed fish. Consider another river.', blown: 'Too high to wade safely. Try a tailwater (see below).', hot: 'Too warm: give the trout a break, or fish at dawn on a colder river.', ice: 'Gauge is iced up: flows are uncertain; expect shelf ice and slush.', unk: f && f.winterEst ? 'No live reading. The number shown is a rough estimate, not a measurement.' : f && f.typical ? 'No live reading, so the number shown is the typical flow for this date, not a measurement.' : 'No live reading and no good estimate. Check a shop report (Flies tab).', closed: closure ? 'There is a CPW closure or advisory on this water.' : (al.find(a => a.level === 'closed') || {}).text || (rv ? rv.r.summary : 'Closed.')}[c.code];
  const tabs = [['flies', 'Flies'], ['access', 'Access'], ['regs', 'Regs'], ['about', 'About']];
  return `<div class="dHead"><button class="iconBtn" id="back" aria-label="Back to list"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <h2>${esc(w.name)}</h2><button class="iconBtn" id="favBtn" aria-pressed="${S.fav.has(w.id)}" aria-label="${S.fav.has(w.id) ? 'Remove from saved' : 'Save this water'}">${S.fav.has(w.id) ? '★' : '☆'}</button></div>
  <div class="meta">${esc(w.region)} · ${esc(w.type)}${w.gm ? ' · <span class="gm">GOLD MEDAL</span>' : ''}<br><span class="stars">${stars(w.rating)}</span> ${w.rating}/5 quality · pressure ${esc(w.pressure.toLowerCase())} · ${w.mi} mi mapped</div>
  ${closure ? `<div class="alert">${closureHtml(closure)}</div>` : ''}
  ${alertsHtml(al)}
  <div class="hero">
    <div class="big"><span class="cfs">${f ? fmtQ(f.q) : '—'}</span><span class="sub">cfs${f && f.winterEst ? ' (rough estimate, not live)' : f && f.typical ? ' (typical for today, not live)' : f && f.est ? ' (estimated)' : ''}</span>
      <span class="pill" style="background:${c.color}">${esc(c.label)}</span>${tr && f && !f.typical ? `<span class="sub">${tr.arrow} ${tr.label} (24 h)</span>` : ''}</div>
    ${scaleBar(w)}
    ${pctTxt ? `<div class="sub" style="margin-top:6px">${esc(pctTxt)}</div>` : ''}
    <div class="facts"><div><b>${w.temp ? w.temp.f.toFixed(0) + '°F' : '—'}</b><small>water temp</small></div><div><b>${f && f.t ? ago(f.t) : '—'}</b><small>last reading</small></div><div><b>${w.score}</b><small>fish-now score</small></div></div>
    ${f && !f.typical ? sparkSVG(series, w) : ''}
    <p class="verdict">${esc(verdict)}</p>
    ${rv ? `<p class="src">${repLine(rv)}</p>` : ''}
    ${f && f.how ? `<p class="src">${esc(f.how)}</p>` : ''}
    ${gStatus(w)}
    <p class="src">Gauge: <a href="${esc(meta.url || '#')}" target="_blank" rel="noopener">${esc(gName(w.gauge))}</a>${f && f.qual ? ' · ' + esc(f.qual) : ''}${f && f.stale ? ' · reading is old' : ''}</p>
    ${wx ? `<div class="wx">${wx.map(p => `<div><b>${esc(p.name)}</b>${esc(p.temperature)}°${esc(p.temperatureUnit)} · ${esc(p.windSpeed)}<br>${esc(p.shortForecast)}</div>`).join('')}</div>` : ''}
    <p class="src">${wx ? 'Forecast: National Weather Service · ' : ''}<a href="https://forecast.weather.gov/MapClick.php?lat=${w.mid[0]}&lon=${w.mid[1]}" target="_blank" rel="noopener">${wx ? 'full forecast' : 'NWS forecast for this spot'}</a></p>
  </div>
  <div class="tabs" role="tablist">${tabs.map(([k, l]) => `<button class="tab" role="tab" data-tab="${k}" aria-selected="${S.tab === k}">${l}</button>`).join('')}</div>
  <div id="tabBody">${tabFor(S.tab, w)}</div>`;
}
function tabFlies(w) {
  const m = now().getMonth(), H = hatchList(w);
  let nowB = H.filter(b => b.m[m] >= 2).sort((a, b) => b.m[m] - a.m[m]); if (!nowB.length) nowB = H.filter(b => b.m[m] >= 1);
  const reps = (S.reports.items || {})[w.id] || [];
  const t = tips(w);
  const alt = ['blown', 'low', 'hot', 'ice', 'poor', 'avoid', 'closed'].includes(w.c.code) ? alternatives(w) : [];
  const flyRow = fl => `<span class="fly">${esc(fl[0])} <em>#${esc(fl[1])}</em></span>`;
  return `<div class="sec">
  ${reps.length ? `<h3>Latest shop report</h3>${reps.map(r => `<div class="card"><b>${esc(r.source)}</b> <span class="src">· ${esc(r.date)}</span><p style="margin:6px 0">${esc(r.summary)}</p>${r.flies && r.flies.length ? `<div class="flies">${r.flies.map(x => `<span class="fly">${esc(x)}</span>`).join('')}</div>` : ''}${/^https:/.test(r.url) ? `<div class="links"><a href="${esc(r.url)}" target="_blank" rel="noopener">Read full report</a></div>` : ''}</div>`).join('')}<p class="src">Reports summarized ${ago(Date.parse(S.reports.updated))}. Updated daily.</p>` : `<div class="card"><b>No recent shop report for this exact water.</b><p class="sub" style="margin:4px 0">Check: ${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' ' + w.river[0] + ' fishing report')}" target="_blank" rel="noopener">${esc(s)}</a>`).join(', ')}</p></div>`}
  <h3>Tactics for today's conditions</h3><ul class="tight">${t.map(x => `<li>${esc(x)}</li>`).join('')}${w.tactics.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
  ${alt.length ? `<div class="warn"><b>Fishing well nearby:</b> ${alt.map(a => `<a href="#w=${a.o.id}" data-go="${a.o.id}">${esc(a.o.name)}</a> (${Math.round(a.d * .621)} mi)`).join(' · ')}</div>` : ''}
  <h3>What's hatching in ${MONTHS[m]}</h3>
  ${nowB.map(b => `<div class="card"><div class="bug"><b>${esc(b.bug.name)}</b><span class="lvl" style="background:${LEVELC[b.m[m]]};color:${b.m[m] >= 3 ? '#fff' : '#12261f'}">${LEVEL[b.m[m]]}</span></div>
    <p class="sub" style="margin:4px 0">${esc(b.bug.tip)}</p><div class="flies">${b.bug.flies.map(flyRow).join('')}</div></div>`).join('')}
  <h3>Hatch calendar</h3>
  <div class="cal"><span></span>${MONTHS.map((x, i) => `<span class="h" style="${i === m ? 'font-weight:800;color:inherit' : ''}">${x[0]}</span>`).join('')}
  ${H.map(b => `<span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(b.bug.name.split(' (')[0])}</span>${b.m.map((v, i) => `<span class="c ${i === m ? 'now' : ''}" style="background:${LEVELC[v]}" title="${MONTHS[i]}: ${LEVEL[v] || 'none'}"></span>`).join('')}`).join('')}</div>
  <p class="src">Hatch timing is typical for this type of water and shifts with elevation, weather and snowpack.</p></div>`;
}
function tabAccess(w) {
  const pct = w.mi ? Math.min(100, Math.round(w.pubmi / w.mi * 100)) : 0;
  const short = m => { const [a, b] = String(m || '').split(' - '); return (a || '').replace(/\/.*$/, '').replace(/ - .*$/, '') + (b && !/General/.test(b) ? ' · ' + b : ''); };
  const groups = {};
  for (const p of w.pub) { const k = p.name + '|' + p.src; const g = groups[k] || (groups[k] = {name: p.name, mgr: short(p.mgr), acc: p.acc, url: p.url, mi: 0, n: 0, pts: [], c: p.c}); g.mi += p.mi; g.n++; g.pts.push(p.c[0], p.c[p.c.length - 1]); if (p.mi > (g.big || 0)) { g.big = p.mi; g.c = p.c; } }
  const segs = Object.values(groups).sort((a, b) => b.mi - a.mi);
  const mid = s => s.c[Math.floor(s.c.length / 2)];
  return `<div class="sec"><h3>Public vs. private</h3>
  <div class="pubbar" role="img" aria-label="${pct}% of mapped river runs through public land"><span style="width:${pct}%"></span></div>
  <div class="sub"><b style="color:var(--pub)">${w.pubmi} mi public</b> of ${w.mi} mi mapped (${pct}%). Green on the map = public stretches; dashed = private or unknown.</div>
  <div class="card">${esc(w.access)}</div>
  <h3>Public stretches</h3>
  ${segs.length ? `<div class="card">${segs.map(s => `<div class="seg"><span><b>${esc(s.name)}</b><br><small class="sub">${esc(s.mgr)} · ${s.mi.toFixed(1)} mi${s.n > 1 ? ' in ' + s.n + ' pieces' : ''}${s.acc === 'RA' ? ' · restricted access' : ''}</small></span><button class="btn" data-zoom='${esc(JSON.stringify(s.pts))}'>Show</button></div><div class="links" style="margin:-2px 0 8px">${navLinks(mid(s))}${s.url && /^https:/.test(s.url) ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">CPW rules</a>` : ''}</div>`).join('')}</div>` : '<p class="sub">No mapped public land along this stretch. Access may exist via easements, town parks or leases; check the notes above and posted signs.</p>'}
  ${w.spots.length ? `<h3>CPW access points</h3><div class="card">${w.spots.map(s => `<div class="seg"><span><b>${esc(s.n)}</b><br><small class="sub">Access ${esc(s.a || '?')} · pressure ${esc(s.pr || '?')}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(s.ll)}${s.u && /^https:/.test(s.u) ? `<a href="${esc(s.u)}" target="_blank" rel="noopener">Info</a>` : ''}</div>`).join('')}</div>` : ''}
  <div class="warn"><b>Colorado stream access:</b> private landowners own the streambed. Floating through without touching the bed or banks is generally tolerated, but you may not wade, anchor, stand on or fish from a private streambed or bank without permission. Public-land lines are approximate. Obey posted boundaries and check onX/CalTopo or CPW maps on the water.</div>
  <p class="src">Tap anywhere on the map to check land ownership at that spot (COMaP / CPW / PAD-US).</p></div>`;
}
function tabRegs(w) {
  return `<div class="sec"><h3>CPW special regulations</h3>
  ${w.regs.length ? w.regs.map(r => `<div class="card"><b>${esc(r.water)}</b><p class="sub" style="margin:2px 0 6px">${esc(r.area)}</p><ul class="tight">${r.regs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('') : '<div class="card">No special-regulation stretch is mapped on this reach. <b>Statewide regulations apply</b> (bag/possession limits, license required).</div>'}
  <p class="src">Regulation text is CPW's official wording, pulled from the Colorado Fishing Atlas and refreshed with each data update. Regulations change every April 1, so always verify in the current <a href="https://cpw.state.co.us/fishing" target="_blank" rel="noopener">CPW fishing brochure</a>.</p>
  <h3>Good to know</h3><ul class="tight"><li>Colorado fishing license required for anglers 16+.</li><li>Clean, drain and dry waders and boats: aquatic nuisance species (whirling disease, New Zealand mudsnails) are spread on gear.</li><li>CPW may issue voluntary or mandatory closures in hot, low water; these appear in red on the map when active.</li></ul></div>`;
}
function tabAbout(w) {
  const rep = (S.reports.items || {})[w.id];
  return `<div class="sec"><p>${esc(w.summary)}</p>
  <div class="card"><b>Best time:</b> ${esc(w.best)}<br><b>Species:</b> ${esc(w.species.join(', '))}<br><b>Ideal flows:</b> ${fmtQ(w.flow[1])}–${fmtQ(w.flow[2])} cfs (wading gets hard above ~${fmtQ(w.flow[3])})</div>
  <h3>Quality rating: ${w.rating}/5</h3><p class="sub">Our rating blends CPW status (Gold Medal / Quality Water), trout density and size reported by CPW surveys and shops, how much public water there is, and pressure. It's a guide's opinion, not a CPW grade.</p>
  <h3>Local fly shops</h3><div class="links">${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' fly shop Colorado')}" target="_blank" rel="noopener">${esc(s)}</a>`).join('')}</div>
  <h3>Open this spot in</h3><div class="links">${navLinks(w.mid, 14)}<a href="https://www.onxmaps.com/hunt/app" target="_blank" rel="noopener">onX</a></div>
  <p class="src" style="margin-top:14px">Map line: Esri USA Rivers &amp; Streams (NHD). Public land: CPW properties, COMaP v10, PAD-US 4. Flows: ${esc(gName(w.gauge))}. ${rep ? 'Shop reports: ' + esc(rep.map(r => r.source).join(', ')) + '.' : ''}</p></div>`;
}

/* ------------------------------------------------------------------ seasonal alerts, shop-report verdicts */
const KIND = {reservoir: 'Reservoir', natural: 'Natural lake', alpine: 'Alpine lake'};
const MON = {january: 1, february: 2, march: 3, april: 4, may: 5, june: 6, july: 7, august: 8, september: 9, october: 10, november: 11, december: 12};
const mmdd = d => (d.getMonth() + 1) * 100 + d.getDate();
const inRange = (from, to, d = now()) => { const f = +from.replace('-', ''), t = +to.replace('-', ''), x = mmdd(d); return f <= t ? x >= f && x <= t : x >= f || x <= t; };
const VRANK = {closed: 5, avoid: 4, poor: 3, fair: 2, good: 1};
const VLABEL = {closed: 'closed', avoid: 'skip it for now', poor: 'poor', fair: 'fair', good: 'fishing well'};
const repAge = r => /^\d{4}-\d{2}-\d{2}$/.test(r.date) ? (Date.now() - Date.parse(r.date + 'T12:00:00-07:00')) / 864e5 : null;
function repVerdict(id) {
  // newest dated report with a verdict, within 30 days (45 in winter, when shops post less often);
  // a recent "avoid"/"closed" outweighs a newer fair/poor report unless the newer one says it is fishing well
  const win = [11, 0, 1].includes(now().getMonth()) ? 45 : 30;
  const ok = ((S.reports.items || {})[id] || []).filter(r => r.verdict && VRANK[r.verdict] && repAge(r) != null && repAge(r) <= win).sort((a, b) => b.date.localeCompare(a.date));
  if (!ok.length) return null;
  let r = ok[0];
  const strong = ok.find(x => VRANK[x.verdict] >= 4);
  if (strong && r.verdict !== 'good' && VRANK[strong.verdict] > VRANK[r.verdict]) r = strong;
  return {v: r.verdict, r, age: Math.round(repAge(r))};
}
const repLine = rv => `Shop report: <b style="display:inline">${esc(VLABEL[rv.v])}</b> (${esc(rv.r.source)}, ${esc(rv.r.date)}${rv.r.rating ? ', rated ' + esc(rv.r.rating) : ''}${rv.age > 14 ? ', ' + rv.age + ' days old' : ''})${rv.r.ice ? ' · Ice: ' + esc(rv.r.ice) : ''}`;
function seasonalFor(w) {
  const out = (S.seasonal[w.id] || []).filter(s => inRange(s.from, s.to)).map(s => Object.assign({}, s));
  // CPW regulation text with a date-bounded fishing closure (usually for part of the water)
  const regs = w.isLake ? (w.rg || []).map(i => S.lakeRegs[i]).filter(Boolean) : (w.regs || []);
  const M = 'January|February|March|April|May|June|July|August|September|October|November|December';
  const re = new RegExp(`(?:fishing is prohibited|closed to (?:all )?fishing)[^.]*?(${M})\\s+(\\d{1,2})\\s+(?:through|to|until)\\s+(${M})\\s+(\\d{1,2})`, 'i');
  for (const r of regs) for (const t of r.regs || []) {
    const m = t.match(re); if (!m) continue;
    const f = String(MON[m[1].toLowerCase()]).padStart(2, '0') + '-' + m[2].padStart(2, '0'), to = String(MON[m[3].toLowerCase()]).padStart(2, '0') + '-' + m[4].padStart(2, '0');
    if (inRange(f, to)) out.push({level: 'limited', label: 'Seasonal closure on part of this water', text: `${r.water}${r.area ? ' (' + r.area + ')' : ''}: ${t}`});
  }
  return out;
}
function applyOverrides(w, c) {
  const al = w.alerts = seasonalFor(w);
  const rv = w.rv = repVerdict(w.id);
  const hard = al.find(a => a.level === 'closed');
  if (hard) return {code: 'closed', label: hard.label, color: COLORS.closed};
  if (rv) {
    if (rv.v === 'closed') return {code: 'closed', label: 'Closed (per shop report)', color: COLORS.closed};
    if (rv.v === 'avoid') return {code: 'avoid', label: 'Shop says skip it', color: COLORS.avoid};
    if (rv.v === 'poor') return {code: 'poor', label: 'Poor (shop report)', color: COLORS.poor};
    if (rv.v === 'good' && !['blown', 'hot', 'unsafe', 'snow', 'noice'].includes(c.code)) return {code: 'good', label: c.code === 'low' ? 'Low, but fishing well (shop)' : w.isLake ? 'Fishing well (report)' : 'Fishing well (shop report)', color: COLORS.good, lowFlow: c.code === 'low'};
  }
  return c;
}
const alertsHtml = al => al.map(a => `<div class="alert${a.level === 'info' ? ' info' : ''}"><b>${esc(a.label)}</b><div>${esc(a.text)}</div>${a.url && /^https:/.test(a.url) ? `<div class="links"><a href="${esc(a.url)}" target="_blank" rel="noopener">Source</a></div>` : ''}</div>`).join('');

/* ------------------------------------------------------------------ lakes */
// typical seasons by elevation band (Jan..Dec); "ice" = usually iced over, "freeze"/"thaw" = unreliable ice
const BANDS = {
  b0: ['winter', 'winter', 'spring', 'spring', 'spring', 'summer', 'summer', 'summer', 'fall', 'fall', 'fall', 'winter'],
  b1: ['ice', 'ice', 'thaw', 'spring', 'spring', 'summer', 'summer', 'summer', 'fall', 'fall', 'fall', 'freeze'],
  b2: ['ice', 'ice', 'ice', 'thaw', 'spring', 'spring', 'summer', 'summer', 'fall', 'fall', 'freeze', 'ice'],
  b3: ['ice', 'ice', 'ice', 'ice', 'thaw', 'spring', 'summer', 'summer', 'fall', 'fall', 'freeze', 'ice'],
  b4: ['ice', 'ice', 'ice', 'ice', 'ice', 'thaw', 'summer', 'summer', 'fall', 'freeze', 'ice', 'ice']};
const band = el => !el ? 'b2' : el < 6000 ? 'b0' : el < 7500 ? 'b1' : el < 9000 ? 'b2' : el < 10500 ? 'b3' : 'b4';
const ICEWIN = {b0: 'rarely safe (low elevation)', b1: 'about late Dec–Feb', b2: 'about Dec–Mar', b3: 'about Dec–Apr', b4: 'about Nov–May, often into June'};
const SEASONNAME = {ice: 'Ice season', freeze: 'Freeze-up', thaw: 'Ice-off', spring: 'Spring', summer: 'Summer', fall: 'Fall', winter: 'Winter (open)'};
const DRIVE_UP = new Set(['echo-lake-mbs', 'molas-lake', 'andrews-lake']);
const lakeRegText = w => (w.rg || []).flatMap(i => (S.lakeRegs[i] || {}).regs || []).join(' ');
function lakeCondition(w) {
  let season = BANDS[band(w.el)][now().getMonth()];
  // big reservoirs hold heat and freeze weeks later than small lakes at the same elevation
  if (season === 'ice' && (w.acres || 0) >= 2000 && now().getMonth() === BANDS[band(w.el)].indexOf('ice', 9)) season = 'freeze';
  w.season = season;
  const noIce = w.noIce = w.ice === 'No' || /ice fishing is prohibited/i.test(lakeRegText(w));
  w.noIceWhy = /ice fishing is prohibited/i.test(lakeRegText(w)) ? 'regs' : w.ice === 'No' ? 'cpw' : '';
  let c;
  if (w.kind === 'alpine' && !DRIVE_UP.has(w.id) && ['ice', 'freeze', 'thaw'].includes(season)) c = {code: 'snow', label: 'Snowbound (typical)'};
  else if (season === 'ice') c = noIce ? {code: 'noice', label: 'Iced over · no ice fishing'} : {code: 'ice', label: /Limited|Unsure/.test(w.ice) ? 'Ice season · unreliable ice' : 'Ice season · check ice'};
  else if (season === 'freeze') c = {code: 'unsafe', label: 'Ice forming · unsafe'};
  else if (season === 'thaw') c = {code: 'unsafe', label: 'Ice-off · unsafe ice'};
  else if (season === 'winter') c = {code: 'open', label: 'Open water · winter'};
  else c = {code: 'open', label: 'Open water · ' + season};
  c.color = COLORS[c.code];
  return applyOverrides(w, c);
}
const LBASE = {good: 85, open: 60, ice: 50, noice: 22, unsafe: 18, snow: 12, poor: 25, avoid: 5, closed: 0};
function lakeScore(w) {
  let s = (LBASE[w.c.code] ?? 40) + w.rating * 2;
  if (w.c.code === 'open' && ['spring', 'fall'].includes(w.season)) s += 10;
  if ((w.alerts || []).some(a => a.level === 'limited')) s -= 10;
  return Math.max(0, Math.min(100, Math.round(s)));
}
async function fetchStorage(abbrev) {
  const s = new Date(Date.now() - 35 * 864e5), ds = `${s.getMonth() + 1}%2F${s.getDate()}%2F${s.getFullYear()}`;
  const d = await fetchJSON(`https://dwr.state.co.us/Rest/GET/api/v2/telemetrystations/telemetrytimeseriesday/?format=json&abbrev=${encodeURIComponent(abbrev)}&parameter=STORAGE&startDate=${ds}&fields=measDate,measValue&pageSize=500`);
  return (d.ResultList || []).filter(r => r.measValue != null).map(r => [Date.parse(r.measDate.slice(0, 10) + 'T12:00:00-07:00'), r.measValue]).sort((a, b) => a[0] - b[0]);
}
function storageHtml(w) {
  if (!w.dwr) return '';
  const st = S.storage[w.id];
  const link = `<a href="https://dwr.state.co.us/Tools/Stations/${esc(w.dwr)}" target="_blank" rel="noopener">DWR station</a>`;
  if (!st) return `<p class="src">Loading reservoir storage… · ${link}</p>`;
  if (st.length < 2) return `<p class="src">Reservoir storage: no recent reading · ${link}</p>`;
  const last = st[st.length - 1], wk = st.find(p => p[0] >= last[0] - 7 * 864e5) || st[0], mo = st[0];
  const ch = (a, b) => { const d = a - b; return (d >= 0 ? '+' : '−') + Math.abs(Math.round(d)).toLocaleString(); };
  const W = 600, H = 60, xs = st.map(p => p[0]), ys = st.map(p => p[1]), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const X = t => (t - xs[0]) / (xs[xs.length - 1] - xs[0] || 1) * W, Y = v => H - 4 - (v - y0) / (y1 - y0 || 1) * (H - 10);
  return `<div class="sub" style="margin-top:8px"><b style="display:inline">${Math.round(last[1]).toLocaleString()} acre-ft</b> in storage · ${ch(last[1], wk[1])} in 7 days · ${ch(last[1], mo[1])} in ${Math.round((last[0] - mo[0]) / 864e5)} days</div>
  <svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Reservoir storage, last month"><polyline points="${st.map(p => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' ')}" fill="none" stroke="#178f8f" stroke-width="2.5" vector-effect="non-scaling-stroke"/></svg>
  <p class="src">Storage: ${esc(w.dwrName || w.dwr)} (Colorado DWR, ${ago(last[0])}). Falling storage means shrinking shorelines, and on ice it can mean cracks and pressure ridges. ${link}</p>`;
}
function lakeVerdict(w) {
  const c = w.c, rv = w.rv;
  if (c.code === 'closed') return (w.alerts.find(a => a.level === 'closed') || {}).text || (rv ? rv.r.summary : 'Closed.');
  if (c.code === 'good') return 'A recent report says it is fishing well.';
  if (c.code === 'poor' || c.code === 'avoid') return 'A recent report rates it poorly. ' + (rv ? rv.r.summary : '');
  if (c.code === 'snow') return 'High lake: usually frozen and snowbound now. Getting there means skis or snowshoes, often across avalanche terrain. Plan for July–September.';
  if (c.code === 'noice') return w.noIceWhy === 'regs' ? 'Usually iced over now, and CPW regulations prohibit ice fishing here.' : 'Usually iced over now, and CPW does not list it for ice fishing (it may be closed, unsafe or hard to reach in winter).';
  if (c.code === 'ice') return 'Usually iced over now. Nothing here measures ice: thickness changes daily and varies across the lake, so check a dated report and drill test holes as you go.';
  if (c.code === 'unsafe') return w.season === 'freeze' ? 'Ice is usually forming now and is not reliable. Stay off until it is clearly solid; shore fishing in open water near inlets can still work.' : 'Ice is usually breaking up now. Stay off it; ice-off fishing from shore starts as soon as the edges open.';
  if (w.season === 'winter') return 'Low lake that rarely holds safe ice: cold, open water. Slow, deep presentations.';
  return {spring: 'Open water. The weeks after ice-off are prime on most lakes, with fish cruising the shallows.', summer: 'Open water. Fish early and late; go deeper at midday.', fall: 'Open water. Fish move shallow and feed as the water cools.'}[w.season] || '';
}
function renderLake(w) {
  const c = w.c, rv = w.rv, al = w.alerts || [], wx = S.wx[w.id], b = band(w.el);
  const iceSeason = ['ice', 'freeze', 'thaw'].includes(w.season);
  const tabs = [['flies', 'Tactics'], ['access', 'Access'], ['regs', 'Regs'], ['about', 'About']];
  return `<div class="dHead"><button class="iconBtn" id="back" aria-label="Back to list"><svg width="18" height="18" viewBox="0 0 24 24"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
    <h2>${esc(w.name)}</h2><button class="iconBtn" id="favBtn" aria-pressed="${S.fav.has(w.id)}" aria-label="${S.fav.has(w.id) ? 'Remove from saved' : 'Save this water'}">${S.fav.has(w.id) ? '★' : '☆'}</button></div>
  <div class="meta">${esc(w.region)} · ${esc(w.type)}${w.gm ? ' · <span class="gm">GOLD MEDAL</span>' : ''}<br><span class="stars">${stars(w.rating)}</span> ${w.rating}/5 quality · ${w.el ? w.el.toLocaleString() + ' ft' : ''}${w.acres ? ' · ' + w.acres.toLocaleString() + ' acres' : ''}</div>
  ${alertsHtml(al)}
  <div class="hero">
    <div class="big"><span class="pill" style="background:${c.color}">${esc(c.label)}</span></div>
    <div class="facts"><div><b>${esc(SEASONNAME[w.season] || '')}</b><small>typical season now</small></div><div><b>${esc(w.noIceWhy === 'regs' ? 'Prohibited' : w.ice || '—')}</b><small>ice fishing (CPW)</small></div><div><b>${w.score}</b><small>fish-now score</small></div></div>
    <p class="verdict">${esc(lakeVerdict(w))}</p>
    ${rv ? `<p class="src">${repLine(rv)}</p>` : ''}
    <p class="src">Typical ice season at ${w.el ? w.el.toLocaleString() + ' ft' : 'this elevation'}: ${esc(ICEWIN[b])}. This is a typical window for the elevation, not a live ice report.</p>
    ${iceSeason && !w.noIce && w.kind !== 'alpine' ? `<div class="warn"><b>Ice safety (CPW rule of thumb):</b> 2 in. or less, stay off · 4 in. of good, clear ice for one person on foot · 6 in. for a snowmobile or ATV. Ice varies across a lake: drill test holes as you go and stay away from inlets, outlets, springs and pressure ridges. <a href="https://cpw.state.co.us/icefishingsafety" target="_blank" rel="noopener">CPW ice safety</a></div>` : ''}
    ${storageHtml(w)}
    ${wx ? `<div class="wx">${wx.map(p => `<div><b>${esc(p.name)}</b>${esc(p.temperature)}°${esc(p.temperatureUnit)} · ${esc(p.windSpeed)}<br>${esc(p.shortForecast)}</div>`).join('')}</div>` : ''}
    <p class="src">${wx ? 'Forecast: National Weather Service · ' : ''}<a href="https://forecast.weather.gov/MapClick.php?lat=${w.mid[0]}&lon=${w.mid[1]}" target="_blank" rel="noopener">${wx ? 'full forecast' : 'NWS forecast for this spot'}</a></p>
  </div>
  <div class="tabs" role="tablist">${tabs.map(([k, l]) => `<button class="tab" role="tab" data-tab="${k}" aria-selected="${S.tab === k}">${l}</button>`).join('')}</div>
  <div id="tabBody">${tabFor(S.tab, w)}</div>`;
}
function lakeTactics(w) {
  const T = S.lt, reps = (S.reports.items || {})[w.id] || [];
  let key = {freeze: 'fall', thaw: 'spring'}[w.season] || w.season, note = '';
  if (w.c.code === 'snow') { key = 'summer'; note = 'When it thaws (typically July–September):'; }
  else if (key === 'ice' && w.noIce) { key = 'spring'; note = 'No ice fishing here. After ice-off:'; }
  const groups = T ? T.order.filter(g => T.groups[g].species.some(s => (w.sp || []).includes(s))) : [];
  const sec = (title, arr) => arr && arr.length ? `<p style="margin:8px 0 2px"><b>${title}</b></p><ul class="tight">${arr.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
  const shops = (w.shops && w.shops.length ? w.shops : ['local fly shop']).map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' ' + w.name + ' fishing report')}" target="_blank" rel="noopener">${esc(s)}</a>`).join(', ');
  return `<div class="sec">
  ${reps.length ? `<h3>Latest report</h3>${reps.map(r => `<div class="card"><b>${esc(r.source)}</b> <span class="src">· ${esc(r.date)}${r.verdict ? ' · ' + esc(VLABEL[r.verdict]) : ''}</span>${r.ice ? `<p style="margin:6px 0 0"><b style="display:inline">Ice:</b> ${esc(r.ice)}</p>` : ''}<p style="margin:6px 0">${esc(r.summary)}</p>${r.flies && r.flies.length ? `<div class="flies">${r.flies.map(x => `<span class="fly">${esc(x)}</span>`).join('')}</div>` : ''}${/^https:/.test(r.url) ? `<div class="links"><a href="${esc(r.url)}" target="_blank" rel="noopener">Read full report</a></div>` : ''}</div>`).join('')}` : `<div class="card"><b>No recent report for this lake.</b><p class="sub" style="margin:4px 0">Search: ${shops}</p></div>`}
  <h3>Tactics now: ${esc(SEASONNAME[w.season] || '')}</h3>${note ? `<p class="sub">${esc(note)}</p>` : ''}
  ${groups.slice(0, 5).map(g => { const e = T.groups[g][key] || {}; const body = (key === 'ice' ? sec('Ice', e.ice) : '') + sec('Fly', e.fly) + sec('Spin & bait', e.spin);
    return body ? `<div class="card"><b>${esc(T.groups[g].name)}</b>${body}</div>` : ''; }).join('') || '<p class="sub">No species-specific tactics for this season.</p>'}
  ${w.tips && w.tips.length ? `<h3>On this lake</h3><ul class="tight">${w.tips.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
  <p class="src">Tactics are general for the species CPW lists here and the typical season at this elevation. Bait, second rods and snagging are legal only where the regulations allow them.</p></div>`;
}
function lakeAccess(w) {
  const pts = (S.spots || []).filter(s => s.wc && s.wc === w.wc);
  return `<div class="sec"><h3>Getting there</h3><div class="card">${esc(w.access)}${w.p ? `<br><small class="sub">CPW property: ${esc(w.p)}${w.u && /^https:/.test(w.u) ? ` · <a href="${esc(w.u)}" target="_blank" rel="noopener">rules &amp; info</a>` : ''}</small>` : ''}</div>
  <div class="links">${navLinks(w.ll)}</div>
  ${w.ramps && w.ramps.length ? `<h3>Boat ramps</h3><div class="card">${w.ramps.map(r => `<div class="seg"><span><b>${esc(r.n || r.p)}</b><br><small class="sub">${esc(r.p || '')}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(r.ll)}</div>`).join('')}</div>` : ''}
  ${pts.length ? `<h3>CPW access points</h3><div class="card">${pts.map(s => `<div class="seg"><span><b>${esc(s.p || s.n)}</b><br><small class="sub">Access ${esc(s.a || '?')} · pressure ${esc(s.pr || '?')} · boating ${esc(s.b || '?')}</small></span></div><div class="links" style="margin:-2px 0 8px">${navLinks(s.ll)}</div>`).join('')}</div>` : ''}
  <div class="card"><b>From CPW:</b> boating ${esc(w.b || '?')} · access ${esc((w.a || '?').toLowerCase())} · pressure ${esc((w.pr || '?').toLowerCase())}${w.st && w.st !== 'No' ? ' · stocked (' + esc(w.st.toLowerCase()) + ')' : ''}</div>
  ${w.kind === 'alpine' ? '<div class="warn"><b>High lakes:</b> afternoon lightning is common in summer, snow lingers on trails into July, and winter approaches cross avalanche terrain. Wilderness rules apply in many basins.</div>' : ''}
  <p class="src">State parks need a park pass; State Wildlife Areas need a license or SWA pass. Some water-supply reservoirs have their own permits and seasons.</p></div>`;
}
function lakeRegsTab(w) {
  const regs = (w.rg || []).map(i => S.lakeRegs[i]).filter(Boolean);
  return `<div class="sec"><h3>CPW special regulations</h3>
  ${regs.length ? regs.map(r => `<div class="card"><b>${esc(r.water)}</b>${r.area ? `<p class="sub" style="margin:2px 0 6px">${esc(r.area)}</p>` : ''}<ul class="tight">${r.regs.map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('') : '<div class="card">No special regulations are mapped for this lake. <b>Statewide regulations apply</b> (bag/possession limits, license required).</div>'}
  <p class="src">CPW's official wording from the Colorado Fishing Atlas, refreshed with each data update. Regulations change every April 1: check the current <a href="https://cpw.state.co.us/fishing" target="_blank" rel="noopener">CPW fishing brochure</a>.</p>
  <h3>Good to know</h3><ul class="tight"><li>License required for anglers 16+; a second-rod stamp lets you fish two lines where allowed.</li><li>Boats must be inspected for aquatic nuisance species at most reservoirs.</li><li>Ice shelters and vehicles on the ice may have their own rules at state parks.</li></ul></div>`;
}
function lakeAbout(w) {
  return `<div class="sec"><p>${esc(w.summary)}</p>
  <div class="card"><b>Best time:</b> ${esc(w.best)}<br><b>Fish (CPW):</b> ${esc((w.sp || []).join(', ') || 'not listed')}<br><b>Elevation:</b> ${w.el ? w.el.toLocaleString() + ' ft' : '—'}${w.acres ? ' · <b>Size:</b> about ' + w.acres.toLocaleString() + ' acres' : ''}</div>
  <h3>Quality rating: ${w.rating}/5</h3><p class="sub">A guide's opinion that blends CPW status (Gold Medal), fish size and numbers, access and pressure. It's not a CPW grade.</p>
  ${w.shops && w.shops.length ? `<h3>Local shops</h3><div class="links">${w.shops.map(s => `<a href="https://www.google.com/search?q=${encodeURIComponent(s + ' Colorado')}" target="_blank" rel="noopener">${esc(s)}</a>`).join('')}</div>` : ''}
  <h3>Open this spot in</h3><div class="links">${navLinks(w.mid, 14)}</div>
  <p class="src" style="margin-top:14px">Outline, species, ice-fishing flag and regulations: CPW Colorado Fishing Atlas. Storage: Colorado DWR. Typical ice seasons are estimates by elevation.</p></div>`;
}
function tabFor(k, w) {
  if (w.isLake) return ({flies: lakeTactics, access: lakeAccess, regs: lakeRegsTab, about: lakeAbout}[k] || lakeTactics)(w);
  return ({flies: tabFlies, access: tabAccess, regs: tabRegs, about: tabAbout}[k] || tabFlies)(w);
}

/* ------------------------------------------------------------------ panel */
let panelState = 'mid';
function setPanel(s) { panelState = s; const p = $('#panel'); p.classList.toggle('full', s === 'full'); p.classList.toggle('min', s === 'min'); }
function renderPanel(keepScroll) {
  const body = $('#body'), y = body.scrollTop;
  body.innerHTML = S.sel ? renderDetail() : renderList();
  if (keepScroll) body.scrollTop = y; else body.scrollTop = 0;
  bindPanel();
}
function bindPanel() {
  const body = $('#body');
  const sel = $('#sortSel'); if (sel) sel.onchange = e => { S.sort = e.target.value; if (S.sort === 'near' && !S.me) locate(); renderPanel(); };
  body.querySelectorAll('.wrow').forEach(b => b.onclick = () => openWater(b.dataset.id));
  const back = $('#back'); if (back) back.onclick = () => { S.sel = null; history.replaceState(null, '', location.pathname); drawWaters(); renderPanel(); };
  const fav = $('#favBtn'); if (fav) fav.onclick = () => { S.fav.has(S.sel) ? S.fav.delete(S.sel) : S.fav.add(S.sel); LS.set('fav', [...S.fav]); renderPanel(true); };
  body.querySelectorAll('.tab').forEach(t => t.onclick = () => { S.tab = t.dataset.tab; $('#tabBody').innerHTML = tabFor(S.tab, S.byId[S.sel]); body.querySelectorAll('.tab').forEach(x => x.setAttribute('aria-selected', x === t)); bindPanelInner(); });
  bindPanelInner();
}
function bindPanelInner() {
  $('#body').querySelectorAll('[data-go]').forEach(a => a.onclick = e => { e.preventDefault(); openWater(a.dataset.go); });
  $('#body').querySelectorAll('[data-zoom]').forEach(b => b.onclick = () => { map.fitBounds(L.latLngBounds(JSON.parse(b.dataset.zoom)).pad(.3)); if (innerWidth < 900) setPanel('min'); });
}
// drag handle for the bottom sheet
(() => {
  const g = $('#grab'); let y0 = null, moved = false;
  g.addEventListener('pointerdown', e => { y0 = e.clientY; moved = false; g.setPointerCapture(e.pointerId); });
  g.addEventListener('pointermove', e => { if (y0 != null && Math.abs(e.clientY - y0) > 8) moved = true; });
  g.addEventListener('pointerup', e => { if (y0 == null) return; const dy = e.clientY - y0; y0 = null;
    if (!moved) { setPanel(panelState === 'full' ? 'mid' : panelState === 'mid' ? 'full' : 'mid'); return; }
    if (dy < -40) setPanel(panelState === 'min' ? 'mid' : 'full'); else if (dy > 40) setPanel(panelState === 'full' ? 'mid' : 'min'); });
})();

/* ------------------------------------------------------------------ search */
function searchIdx(q) {
  q = q.toLowerCase().trim(); if (q.length < 2) return [];
  const out = [];
  for (const w of S.all) if ((w.name + ' ' + w.river.join(' ') + ' ' + w.region + (w.isLake ? ' lake reservoir ' + (w.sp || []).join(' ') : '')).toLowerCase().includes(q)) out.push({k: 'w', id: w.id, t: w.name, s: (w.isLake ? (w.kind === 'alpine' ? 'Alpine lake · ' : 'Lake · ') : '') + w.region});
  for (const [id, v] of Object.entries(S.usgsSites)) if (v[0].toLowerCase().includes(q)) out.push({k: 'g', id, t: v[0], s: 'USGS gauge', ll: [v[1], v[2]]});
  for (const s of S.spots || []) if (((s.p || '') + ' ' + (s.w || '')).toLowerCase().includes(q)) out.push({k: 's', t: s.p || s.n, s: (s.w || '') + ' · CPW access', ll: s.ll});
  return out.slice(0, 25);
}
$('#search').addEventListener('input', async e => {
  if (!S.spots) loadSpots();
  const r = searchIdx(e.target.value), box = $('#results');
  box.innerHTML = r.map((x, i) => `<button data-i="${i}"><b>${esc(x.t)}</b><small>${esc(x.s)}</small></button>`).join('');
  box.style.display = r.length ? 'block' : 'none';
  box.onclick = ev => { const b = ev.target.closest('button'); if (!b) return; const x = r[+b.dataset.i]; box.style.display = 'none'; $('#search').value = '';
    if (x.k === 'w') openWater(x.id); else { map.setView(x.ll, 14); if (innerWidth < 900) setPanel('min'); } };
});
$('#search').addEventListener('blur', () => setTimeout(() => $('#results').style.display = 'none', 200));

/* ------------------------------------------------------------------ location */
let meMarker;
function locate() {
  if (!navigator.geolocation) return toast('Location not available');
  $('#btnLocate').setAttribute('aria-pressed', 'true');
  navigator.geolocation.getCurrentPosition(p => {
    S.me = [p.coords.latitude, p.coords.longitude];
    if (meMarker) map.removeLayer(meMarker);
    meMarker = L.circleMarker(S.me, {radius: 8, color: '#fff', weight: 3, fillColor: '#1d6fa5', fillOpacity: 1}).addTo(map);
    map.setView(S.me, Math.max(map.getZoom(), 10)); S.sort = 'near'; computeAll(); renderPanel();
  }, () => { toast('Couldn\'t get your location'); $('#btnLocate').setAttribute('aria-pressed', 'false'); }, {enableHighAccuracy: true, timeout: 12000});
}
$('#btnLocate').onclick = locate;

/* ------------------------------------------------------------------ offline */
function tileXY(ll, z) { const n = 2 ** z, x = Math.floor((ll.lng + 180) / 360 * n), r = ll.lat * Math.PI / 180, y = Math.floor((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n); return [x, y]; }
$('#btnSaveArea').onclick = async () => {
  const b = BASES[baseKey].offline ? baseKey : 'topo';
  if (!('serviceWorker' in navigator) || !navigator.serviceWorker.controller) return toast('Offline saving needs the installed site (reload once).');
  const urls = [], z0 = Math.max(8, map.getZoom()), bnd = map.getBounds();
  const tpl = b === 'imgtopo' ? 'USGSImageryTopo' : 'USGSTopo';
  for (let z = z0; z <= Math.min(16, z0 + 3); z++) {
    const [x1, y1] = tileXY(bnd.getNorthWest(), z), [x2, y2] = tileXY(bnd.getSouthEast(), z);
    for (let x = x1; x <= x2; x++) for (let y = y1; y <= y2; y++) urls.push(`${USGS}${tpl}/MapServer/tile/${z}/${y}/${x}`);
  }
  if (urls.length > 3000) return toast(`That's ${urls.length} tiles. Zoom in closer (max 3,000).`, 4000);
  $('#offlineProg').textContent = `Saving ${urls.length} tiles…`;
  navigator.serviceWorker.controller.postMessage({type: 'prefetch', urls});
};
$('#btnClearTiles').onclick = () => { navigator.serviceWorker && navigator.serviceWorker.controller && navigator.serviceWorker.controller.postMessage({type: 'clearTiles'}); $('#offlineProg').textContent = 'Saved tiles cleared.'; };
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('sw.js').catch(() => {});
  navigator.serviceWorker.addEventListener('message', e => {
    const d = e.data || {};
    if (d.type === 'progress') $('#offlineProg').textContent = d.done >= d.total ? `Saved ${d.ok} of ${d.total} tiles for offline use.` : `Saving… ${d.done}/${d.total}`;
  });
}
addEventListener('online', () => loadLive());
addEventListener('hashchange', () => { const m = location.hash.match(/w=([\w-]+)/); if (m && S.byId[m[1]] && S.sel !== m[1]) openWater(m[1]); });
addEventListener('offline', () => { $('#status').classList.add('off'); $('#status').textContent = 'Offline · showing saved data'; });

/* ------------------------------------------------------------------ boot */
(async () => {
  buildLayerMenu(); buildChips();
  const c = LS.get('live', null); if (c) { S.live = c.live; S.temps = c.temps; S.dwrMeta = c.dwrMeta || {}; S.liveAt = c.at; }
  await loadStatic();
  computeAll(); drawWaters(); renderPanel();
  for (const [k, on] of Object.entries(overState)) if (on && k !== 'waters') OVER[k].add(); else if (!on && k === 'waters') OVER[k].rem();
  const m = location.hash.match(/w=([\w-]+)/); if (m && S.byId[m[1]]) openWater(m[1]);
  await loadLive();
  loadClosures();
  setInterval(loadLive, 15 * 60e3);
})();
})();
