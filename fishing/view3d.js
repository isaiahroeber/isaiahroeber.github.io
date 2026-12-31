/* 3D terrain view of the main map. Loaded the first time someone taps 3D (app.js, "3d view").
   The flat Leaflet map stays underneath, hidden, and keeps choosing what to show; this draws the same waters on real terrain
   and the two follow each other. Elevation: AWS Terrain Tiles (USGS 3DEP here). Engine: lib/maplibre-gl.js */
window.kype3d = function (K) {
  'use strict';
  const { S, L, map, $, overState, layOn, openWater } = K,
    FC = f => ({ type: 'FeatureCollection', features: f });
  let m = null,
    on = false,
    hush = 0,
    drive = false,
    pop = null,
    padT = null,
    dataT = null,
    flyT = null;
  const xy = a => a.map(p => [p[1], p[0]]);

  /* a few public elevation tiles hold corrupted pixels that would stand up as false towers; smooth those as they load.
     The test is steeper than any real peak on all four sides at once. */
  async function repair(buf, z) {
    const im = await createImageBitmap(new Blob([buf]), {
        colorSpaceConversion: 'none',
        premultiplyAlpha: 'none',
      }),
      n = im.width,
      c = document.createElement('canvas');
    c.width = c.height = n;
    const x = c.getContext('2d', { willReadFrequently: true });
    x.drawImage(im, 0, 0);
    const I = x.getImageData(0, 0, n, n),
      d = I.data,
      h = new Float32Array(n * n);
    for (let i = 0; i < h.length; i++) h[i] = d[i * 4] * 256 + d[i * 4 + 1] + d[i * 4 + 2] / 256;
    const lim = Math.max(80, ((156543 * 0.78) / 2 ** z) * 5 * 1.6);
    let bad = 0;
    for (let r = 0; r < n; r++)
      for (let k = 0; k < n; k++) {
        const i = r * n + k,
          v = h[i],
          a = h[r * n + Math.max(0, k - 5)],
          b = h[r * n + Math.min(n - 1, k + 5)];
        if (Math.abs(v - a) < lim || Math.abs(v - b) < lim) continue;
        const e = h[Math.max(0, r - 5) * n + k],
          f = h[Math.min(n - 1, r + 5) * n + k],
          s = v > a ? 1 : -1;
        if (s * (v - a) > lim && s * (v - b) > lim && s * (v - e) > lim && s * (v - f) > lim) {
          const q = (a + b + e + f) / 4;
          d[i * 4] = q >> 8;
          d[i * 4 + 1] = q & 255;
          d[i * 4 + 2] = (q % 1) * 256;
          bad++;
        }
      }
    if (!bad) return buf;
    x.putImageData(I, 0, 0);
    return (await new Promise(r => c.toBlob(r, 'image/png'))).arrayBuffer();
  }
  maplibregl.addProtocol('kdem', async (p, ab) => {
    const k = p.url.slice(7),
      z = +k.split('/')[0],
      u = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/' + k + '.png';
    let r;
    for (let t = 0; ; t++) {
      try {
        r = await fetch(u, { signal: ab.signal });
        if (!r.ok) throw Error(r.status);
        break;
      } catch (e) {
        if (ab.signal.aborted || t > 1) throw e;
        await new Promise(s => setTimeout(s, 600));
      }
    }
    const b = await r.arrayBuffer();
    return { data: z >= 12 ? await repair(b, z) : b };
  });

  /* ---- where the open part of the screen is (the list covers the bottom on a phone, the left on a computer) */
  const pad = () => {
    const r = $('#panel').getBoundingClientRect();
    return innerWidth >= 900
      ? { left: Math.max(0, r.right), top: 60, right: 0, bottom: 0 }
      : {
          left: 0,
          right: 0,
          top: 110,
          bottom: Math.max(0, Math.min(innerHeight * 0.62, innerHeight - r.top)),
        };
  };
  const mid = () => {
    const p = pad();
    return L.point((p.left + innerWidth - p.right) / 2, (p.top + innerHeight - p.bottom) / 2);
  };
  const flatAt = () => map.containerPointToLatLng(mid());
  function moveFlat() {
    // 3D moved: put the hidden flat map over the same place
    const c = m.getCenter(),
      z = Math.max(map.getMinZoom(), Math.min(map.getMaxZoom(), Math.round(m.getZoom() + 1))),
      s = map.getSize(),
      q = mid();
    hush++;
    map.setView(map.unproject(map.project([c.lat, c.lng], z).subtract(q.subtract(s.divideBy(2))), z), z, {
      animate: false,
    });
    hush--;
  }
  map.on('moveend', () => {
    // something in the app moved the flat map (opened a water, searched, my location): follow it
    if (!on || hush) return;
    drive = true;
    clearTimeout(flyT);
    flyT = setTimeout(() => {
      // once the list has finished sliding
      if (!on) return;
      const c = flatAt();
      m.flyTo({
        center: [c.lng, c.lat],
        zoom: Math.min(15.5, Math.max(8.5, map.getZoom() - 0.7)),
        pitch: Math.max(m.getPitch(), 55),
        padding: pad(),
        duration: 1600,
      });
    }, 280);
  });

  /* ---- waters, from the same lists and colors as the flat map */
  const lineC = new WeakMap(),
    slim = w => {
      let g = lineC.get(w);
      if (!g)
        lineC.set(
          w,
          (g = xy(
            L.LineUtil.simplify(
              w.geo.map(p => {
                const q = L.point(p[1] * 0.78, p[0]);
                q.p = p;
                return q;
              }),
              6e-5,
            ).map(q => q.p),
          )),
        );
      return g;
    };
  const ring = a => {
    const r = xy(a),
      e = r[r.length - 1];
    if (r[0][0] !== e[0] || r[0][1] !== e[1]) r.push(r[0]);
    return r;
  };
  function waters() {
    if (!m || !m.getSource('rivers')) return;
    const ids = new Set(overState.waters === false ? [] : K.filtered().map(w => w.id));
    if (S.sel) ids.add(S.sel);
    const rv = [],
      lk = [],
      pt = [],
      lb = [];
    for (const w of S.all) {
      if (!ids.has(w.id)) continue;
      const p = {
        id: w.id,
        c: w.c.color,
        n: w.name,
        s: w.id === S.sel ? 1 : 0,
        g: w.c.code === 'good' || w.c.code === 'prime' ? 1 : 0,
      };
      if (w.isLake) {
        if (w.poly)
          for (const r of w.poly)
            if (r.length > 3)
              lk.push({
                type: 'Feature',
                properties: p,
                geometry: { type: 'Polygon', coordinates: [ring(r)] },
              });
        const c = w.center || w.ll;
        pt.push({ type: 'Feature', properties: p, geometry: { type: 'Point', coordinates: [c[1], c[0]] } });
      } else {
        rv.push({ type: 'Feature', properties: p, geometry: { type: 'LineString', coordinates: slim(w) } });
        lb.push({
          type: 'Feature',
          properties: p,
          geometry: { type: 'Point', coordinates: [w.mid[1], w.mid[0]] },
        });
      }
    }
    m.getSource('rivers').setData(FC(rv));
    m.getSource('lakes').setData(FC(lk));
    m.getSource('lakept').setData(FC(pt));
    m.getSource('names').setData(FC(lb.concat(pt)));
  }
  /* small lakes, streams and access points: whatever the flat map would be showing right here */
  let dots = [];
  function smalls() {
    if (!m || !m.getSource('dots')) return;
    const p = [],
      l = [],
      a = [],
      tr = [],
      ts = [];
    dots = [];
    for (const o of K.SMALL) {
      if (!o.in || !map.hasLayer(o.grp)) continue;
      const q = o.l.options || {};
      if (o.l.getRadius) {
        const g = o.l.getLatLng();
        p.push({
          type: 'Feature',
          properties: {
            i: dots.push(o) - 1,
            f: q.fill === false ? '#ffffff' : q.fillColor || '#fff',
            o: q.fillOpacity ?? 1,
            e: q.color || '#0f4c81',
            r: Math.max(4, q.radius || 4),
          },
          geometry: { type: 'Point', coordinates: [g.lng, g.lat] },
        });
      } else if (K.layerTrails && o.grp === K.layerTrails) {
        const i = dots.push(o) - 1;
        for (const s of K.trLines(o.l.tr))
          if (s.length > 1)
            tr.push({
              type: 'Feature',
              properties: { i, c: q.color },
              geometry: { type: 'LineString', coordinates: xy(s) },
            });
      } else if (o.l.getLatLngs && o.grp !== K.layerPaa) {
        const g = o.l.getLatLngs();
        for (const s of Array.isArray(g[0]) ? g : [g])
          if (s.length > 1)
            l.push({
              type: 'Feature',
              properties: { i: dots.push(o) - 1, c: q.color || '#2f6f9f' },
              geometry: { type: 'LineString', coordinates: s.map(v => [v.lng, v.lat]) },
            });
      } else if (o.grp === K.layerPaa) {
        const flat = g => (g.length && g[0].lat !== undefined ? [g] : g.flatMap(flat));
        for (const s of flat(o.l.getLatLngs()))
          if (s.length > 2)
            a.push({
              type: 'Feature',
              properties: {},
              geometry: { type: 'Polygon', coordinates: [ring(s.map(v => [v.lat, v.lng]))] },
            });
      }
    }
    if (S.trail)
      for (const s of K.trLines(S.trail))
        if (s.length > 1)
          ts.push({ type: 'Feature', properties: {}, geometry: { type: 'LineString', coordinates: xy(s) } });
    m.getSource('trails').setData(FC(tr));
    m.getSource('trsel').setData(FC(ts));
    const rd = [];
    if (map.hasLayer(K.layerRoads))
      K.layerRoads.eachLayer(o => {
        const c = o.options.color;
        if (c === '#fff') return;
        const g = o.getLatLngs();
        for (const s of Array.isArray(g[0]) ? g : [g])
          if (s.length > 1)
            rd.push({
              type: 'Feature',
              properties: { c, d: o.options.dashArray ? 1 : 0 },
              geometry: { type: 'LineString', coordinates: s.map(v => [v.lng, v.lat]) },
            });
      });
    m.getSource('roads').setData(FC(rd));
    m.getSource('dots').setData(FC(p));
    m.getSource('streams').setData(FC(l));
    m.getSource('paa').setData(FC(a));
  }
  const refresh = () => {
    clearTimeout(dataT);
    dataT = setTimeout(() => {
      if (on) {
        waters();
        smalls();
        look();
        pins();
      }
    }, 60);
  };

  /* ---- base map, theme and land shading */
  function look() {
    if (!m || !m.getLayer('topo')) return;
    const b = K.base(),
      dark = document.documentElement.dataset.theme === 'dark',
      sat = b === 'sat';
    for (const k of ['topo', 'sat', 'otm'])
      m.setLayoutProperty(k, 'visibility', k === b ? 'visible' : 'none');
    for (const k of ['topo', 'otm']) m.setPaintProperty(k, 'raster-brightness-max', dark ? 0.74 : 1);
    m.setPaintProperty('hs', 'hillshade-exaggeration', sat ? 0.3 : 0.22);
    m.setLayoutProperty('land', 'visibility', layOn('public') ? 'visible' : 'none');
    m.setPaintProperty('land', 'raster-opacity', sat ? 0.28 : 0.36);
  }
  const lw = (a, b, c) => ['interpolate', ['linear'], ['zoom'], 7, a, 11, b, 15, c];
  const raster = (u, z, a) => ({ type: 'raster', tiles: [u], tileSize: 256, maxzoom: z, attribution: a });
  const topo =
    'https://basemap.nationalmap.gov/arcgis/rest/services/USGSTopo/MapServer/tile/{z}/{y}/{x}?v=3d';
  const style = () => ({
    version: 8,
    sources: {
      topo: raster(topo, 16, 'USGS The National Map'),
      sat: raster(
        'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}?v=3d',
        18,
        'Imagery: Esri, Maxar, Earthstar Geographics',
      ),
      otm: {
        ...raster('', 16, '© OpenStreetMap contributors, SRTM | OpenTopoMap (CC-BY-SA)'),
        tiles: ['a', 'b', 'c'].map(s => `https://${s}.tile.opentopomap.org/{z}/{x}/{y}.png?v=3d`),
      },
      land: raster(K.SMA + '{z}/{y}/{x}?v=3d', 16, 'BLM surface ownership'),
      dem: {
        type: 'raster-dem',
        tiles: ['kdem://{z}/{x}/{y}'],
        encoding: 'terrarium',
        tileSize: 256,
        maxzoom: 14,
        attribution: 'Elevation: USGS 3DEP, AWS Terrain Tiles',
      },
      dem2: {
        type: 'raster-dem',
        tiles: ['kdem://{z}/{x}/{y}'],
        encoding: 'terrarium',
        tileSize: 256,
        maxzoom: 13,
      },
      ...Object.fromEntries(
        ['rivers', 'lakes', 'lakept', 'names', 'dots', 'streams', 'paa', 'roads', 'trails', 'trsel'].map(
          k => [k, { type: 'geojson', data: FC([]), tolerance: 0.3 }],
        ),
      ),
    },
    layers: [
      { id: 'bg', type: 'background', paint: { 'background-color': '#cfd6cb' } },
      ...['topo', 'sat', 'otm'].map(k => ({
        id: k,
        type: 'raster',
        source: k,
        layout: { visibility: 'none' },
        paint: { 'raster-fade-duration': 150 },
      })),
      {
        id: 'land',
        type: 'raster',
        source: 'land',
        minzoom: 7,
        layout: { visibility: 'none' },
        paint: { 'raster-opacity': 0.36 },
      },
      {
        id: 'hs',
        type: 'hillshade',
        source: 'dem2',
        paint: {
          'hillshade-shadow-color': 'rgba(10,20,44,.8)',
          'hillshade-highlight-color': 'rgba(255,244,214,.35)',
          'hillshade-accent-color': 'rgba(10,20,44,.15)',
          'hillshade-illumination-anchor': 'map',
        },
      },
      {
        id: 'paa',
        type: 'fill',
        source: 'paa',
        paint: { 'fill-color': '#22a558', 'fill-opacity': 0.3, 'fill-outline-color': '#15803d' },
      },
      {
        id: 'roadcase',
        type: 'line',
        source: 'roads',
        layout: { 'line-cap': 'round' },
        paint: { 'line-color': '#fff', 'line-width': lw(1, 3, 7), 'line-opacity': 0.8 },
      },
      {
        id: 'road1',
        type: 'line',
        source: 'roads',
        filter: ['==', ['get', 'd'], 0],
        layout: { 'line-cap': 'round' },
        paint: { 'line-color': ['get', 'c'], 'line-width': lw(0.8, 2, 4) },
      },
      {
        id: 'road2',
        type: 'line',
        source: 'roads',
        filter: ['==', ['get', 'd'], 1],
        paint: { 'line-color': ['get', 'c'], 'line-width': lw(0.8, 2, 4), 'line-dasharray': [2.5, 1.8] },
      },
      {
        id: 'trails',
        type: 'line',
        source: 'trails',
        paint: { 'line-color': ['get', 'c'], 'line-width': lw(1, 2, 3.2), 'line-dasharray': [2.2, 1.6] },
      },
      {
        id: 'streams',
        type: 'line',
        source: 'streams',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': ['get', 'c'], 'line-width': lw(1, 1.8, 3), 'line-opacity': 0.9 },
      },
      {
        id: 'lakes',
        type: 'fill',
        source: 'lakes',
        paint: { 'fill-color': ['get', 'c'], 'fill-opacity': ['case', ['==', ['get', 's'], 1], 0.45, 0.25] },
      },
      {
        id: 'lakeline',
        type: 'line',
        source: 'lakes',
        paint: { 'line-color': ['get', 'c'], 'line-width': ['case', ['==', ['get', 's'], 1], 4, 2] },
      },
      {
        id: 'rcase',
        type: 'line',
        source: 'rivers',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': '#fff', 'line-opacity': 0.9, 'line-width': lw(3, 6, 10) },
      },
      {
        id: 'rsel',
        type: 'line',
        source: 'rivers',
        filter: ['==', ['get', 's'], 1],
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': '#0f1d30', 'line-width': lw(5, 9, 13) },
      },
      {
        id: 'rivers',
        type: 'line',
        source: 'rivers',
        layout: { 'line-cap': 'round', 'line-join': 'round', 'line-sort-key': ['get', 'g'] },
        paint: { 'line-color': ['get', 'c'], 'line-width': lw(2, 4, 7) },
      },
      {
        id: 'trcase',
        type: 'line',
        source: 'trsel',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': '#fff', 'line-width': lw(5, 8, 11) },
      },
      {
        id: 'trsel',
        type: 'line',
        source: 'trsel',
        layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': '#c2410c', 'line-width': lw(3, 4.5, 6.5) },
      },
      {
        id: 'dots',
        type: 'circle',
        source: 'dots',
        paint: {
          'circle-radius': ['+', ['get', 'r'], 1],
          'circle-color': ['get', 'f'],
          'circle-opacity': ['max', 0.25, ['get', 'o']],
          'circle-stroke-color': ['get', 'e'],
          'circle-stroke-width': 2,
        },
      },
      {
        id: 'lakept',
        type: 'circle',
        source: 'lakept',
        minzoom: 7,
        paint: {
          'circle-radius': ['interpolate', ['linear'], ['zoom'], 7, 3, 11, 7],
          'circle-color': ['get', 'c'],
          'circle-stroke-color': '#fff',
          'circle-stroke-width': 2,
        },
      },
      {
        id: 'names',
        type: 'symbol',
        source: 'names',
        minzoom: 9.6,
        layout: {
          'text-field': ['get', 'n'],
          'text-font': ['Overpass Bold'],
          'text-size': 14,
          'text-offset': [0, -1.2],
          'text-anchor': 'bottom',
          'text-max-width': 9,
          'symbol-sort-key': ['-', 0, ['get', 's']],
        },
        paint: { 'text-color': '#14304f', 'text-halo-color': 'rgba(255,255,255,.95)', 'text-halo-width': 2 },
      },
    ],
    terrain: { source: 'dem', exaggeration: 1 },
    sky: {
      'sky-color': '#5b93cf',
      'horizon-color': '#dbe8f4',
      'fog-color': '#c9d9e8',
      'sky-horizon-blend': 0.6,
      'horizon-fog-blend': 0.6,
      'fog-ground-blend': 0.8,
    },
  });

  function tap(e) {
    $('#layers').classList.remove('open');
    if (pop) {
      pop.remove();
      pop = null;
    }
    const p = e.point,
      near = (ids, r) =>
        m.queryRenderedFeatures(
          [
            [p.x - r, p.y - r],
            [p.x + r, p.y + r],
          ],
          { layers: ids },
        )[0];
    const f =
      near(['lakept', 'names'], 9) ||
      near(['dots'], 11) ||
      near(['rivers'], 12) ||
      near(['lakes'], 2) ||
      near(['trails'], 11) ||
      near(['streams'], 9);
    if (S.trail && !(f && dots[f.properties.i] && dots[f.properties.i].l.tr === S.trail)) K.closeTrail();
    if (!f) {
      if (K.pinBtn && K.layOn('pins') && m.getZoom() > 10.5)
        card(
          e.lngLat,
          `<div class="lp"><b>This spot</b><small>${[m.queryTerrainElevation(e.lngLat)].map(h => (h > 1 ? Math.round(h * 3.28084).toLocaleString() + ' ft' : '')).join('')}</small>${K.pinBtn([e.lngLat.lat, e.lngLat.lng])}</div>`,
        );
      return;
    }
    if (f.properties.id) {
      if (f.properties.id !== S.sel) openWater(f.properties.id);
      return;
    }
    const o = dots[f.properties.i];
    if (o && o.l.tr) return K.openTrail(o.l.tr, false);
    const b = o && o.l.getPopup && o.l.getPopup();
    if (!b) return;
    let h = b.getContent();
    if (typeof h === 'function') h = h(o.l);
    card(e.lngLat, h);
  }
  function card(at, h, off = 0) {
    if (pop) pop.remove();
    pop = new maplibregl.Popup({
      maxWidth: '290px',
      className: 'pop3d',
      offset: off,
      padding: { top: 110 },
    }).setLngLat(at);
    if (typeof h === 'string') pop.setHTML(h);
    else pop.setDOMContent(h);
    pop.addTo(m);
    const r = pop.getElement().getBoundingClientRect(),
      dx = r.left < 10 ? r.left - 10 : r.right > innerWidth - 10 ? r.right - innerWidth + 10 : 0,
      dy = r.top < 118 ? r.top - 118 : 0; // slide the map if the card runs off the screen
    if (dx || dy) m.panBy([dx, dy], { duration: 250 });
  }
  let flags = [];
  function pins() {
    // my spots
    flags.forEach(f => f.remove());
    flags = [];
    if (!m || !K.layerPins || !map.hasLayer(K.layerPins)) return;
    for (const p of S.pins) {
      const el = document.createElement('div');
      el.innerHTML = K.PINSVG;
      el.className = 'pinIco';
      el.setAttribute('aria-label', p.n);
      el.onclick = e => {
        e.stopPropagation();
        card({ lng: p.ll[1], lat: p.ll[0] }, K.pinCard(p), 34);
      };
      flags.push(
        new maplibregl.Marker({ element: el, anchor: 'bottom' }).setLngLat([p.ll[1], p.ll[0]]).addTo(m),
      );
    }
  }
  /* ---- keep the camera above ground. The engine stops re-reading ground height after an automatic move (its _elevationFreeze flag),
     so elevation that loads late would leave the view under the mountain; and a steep tilt in a tight valley can back into the hill behind you. */
  const thaw = () => {
    if (m && !m.isMoving() && m._elevationFreeze) {
      m._elevationFreeze = false;
      m.triggerRepaint();
    }
  };
  function above() {
    if (!on || m.isMoving() || m._elevationFreeze) return;
    const c = m.getCenter(),
      e = m.queryTerrainElevation(c),
      p0 = m.getPitch();
    if (!(e > 1) || p0 < 5) return;
    const d = (m.transform.getCameraAltitude() - m.getCenterElevation()) / Math.cos((p0 * Math.PI) / 180),
      b = ((m.getBearing() + 180) * Math.PI) / 180;
    for (let p = p0; p >= 0; p -= 3) {
      const t = (p * Math.PI) / 180,
        r = d * Math.sin(t),
        g = m.queryTerrainElevation([
          c.lng + (r * Math.sin(b)) / (111320 * Math.cos((c.lat * Math.PI) / 180)),
          c.lat + (r * Math.cos(b)) / 111320,
        ]);
      if (g != null && e + d * Math.cos(t) < g + Math.max(60, d * 0.04)) continue;
      if (p < p0) {
        drive = true;
        m.easeTo({ pitch: Math.max(0, p - 2), duration: 500 });
      }
      return;
    }
  }
  const grounded = async (ms = 6000) => {
    for (const t = Date.now(); on && Date.now() - t < ms;) {
      if (m.queryTerrainElevation(m.getCenter()) > 1) return;
      /* 0 = not loaded yet; nowhere here is at sea level */ await new Promise(r => setTimeout(r, 120));
    }
  };
  function open(c) {
    if (on) return;
    const el = $('#map3d'),
      z = Math.max(9.2, map.getZoom() - 1);
    el.hidden = false;
    try {
      m = new maplibregl.Map({
        container: el,
        style: style(),
        center: [c.lng, c.lat],
        zoom: z,
        pitch: 0,
        minZoom: 6.5,
        maxZoom: 16.5,
        maxPitch: 78,
        pixelRatio: Math.min(devicePixelRatio || 1, 2),
        attributionControl: { compact: true },
        fadeDuration: 150,
        maxTileCacheZoomLevels: 3,
      });
    } catch (e) {
      el.hidden = true;
      m = null;
      throw e;
    }
    on = true;
    window.__map3d = m;
    m.setPadding(pad());
    if (innerWidth >= 900)
      m.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'bottom-right');
    m.on('error', e => console.warn('3D', e.error && e.error.message));
    m.on('click', tap);
    let shut = 0;
    m.on('sourcedata', () => {
      if (shut > 3) return;
      const a = el.querySelector('.maplibregl-ctrl-attrib.maplibregl-compact-show');
      if (a) {
        shut++;
        a.classList.remove('maplibregl-compact-show');
        a.removeAttribute('open');
      }
    }); // credits start folded behind the (i)
    m.on('style.load', () => {
      look();
      waters();
      smalls();
      pins();
      grounded().then(() => {
        if (on && !m.isMoving() && m.getPitch() < 5) {
          m._elevationFreeze = false;
          m.triggerRepaint();
          m.once('render', () => m.easeTo({ pitch: 62, zoom: z + 0.2, duration: 1500 }));
        }
      });
    });
    m.on('idle', () => {
      thaw();
      above();
    });
    m.on('movestart', e => {
      if (e.originalEvent) {
        drive = false;
        clearTimeout(flyT);
        if (K.foldList) setTimeout(K.foldList, 0);
      }
    });
    m.on('moveend', () => {
      if (!on) return;
      drive = false;
      setTimeout(thaw, 0);
      moveFlat();
      clearTimeout(padT);
      padT = setTimeout(smalls, 350);
    });
    m.on('rotate', () => {
      $('#btnNorth').firstElementChild.style.transform = `rotate(${-m.getBearing()}deg)`;
      $('#btnNorth').classList.toggle('on', Math.abs(m.getBearing()) > 4);
    });
    return m;
  }
  function close() {
    if (!on) return;
    moveFlat();
    on = false;
    clearTimeout(padT);
    clearTimeout(dataT);
    clearTimeout(flyT);
    drive = false;
    if (pop) pop.remove();
    pop = null;
    $('#btnNorth').classList.remove('on');
    m.remove();
    m = null;
    $('#map3d').hidden = true;
    $('#map3d').innerHTML = '';
  }
  return {
    open,
    close,
    refresh,
    pins,
    unpop: () => {
      if (pop) {
        pop.remove();
        pop = null;
      }
    },
    smalls: () => {
      clearTimeout(padT);
      padT = setTimeout(smalls, 200);
    },
    look,
    isOn: () => on,
    repad: () => on && !drive && m.easeTo({ padding: pad(), duration: 250 }),
    north: () => m && m.easeTo({ bearing: 0, duration: 500 }),
  };
};
