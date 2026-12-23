// Opens the branch's copy of Kype in a phone-sized browser with the real live services and saves screenshots to $OUT.
const {chromium}=require('playwright-core'),fs=require('fs'),http=require('http'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),OUT=process.env.OUT+'/shots/';fs.mkdirSync(OUT,{recursive:true});
const MT={'.js':'text/javascript','.json':'application/json','.html':'text/html','.png':'image/png','.svg':'image/svg+xml','.css':'text/css'};
http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=ROOT+p;if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MT[path.extname(f)]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(8099);
const ST=process.argv[2],lo=ST.toLowerCase(),C={
UT:{n:'Utah',hero:['middle-provo','green-a','strawberry-ut'],full:'middle-provo',ways:'logan-river',taps:[['logan_forest',[41.86,-111.60],14],['heber_private',[40.52,-111.43],14],['blm_desert',[39.0,-110.3],12],['ute_land',[40.45,-109.95],13],['provo_street',[40.234,-111.66],15]],maps:[['uintas',[40.68,-110.75],10],['border',[41.0,-111.0],8]]},
ID:{n:'Idaho',hero:['harriman-ranch','south-fork-upper','silver-creek-preserve','pend-oreille'],full:'harriman-ranch',ways:'lochsa',taps:[['lochsa_forest',[46.40,-115.25],14],['hailey_private',[43.47,-114.26],14],['blm_owyhee',[42.75,-116.3],12],['fort_hall',[43.03,-112.45],13],['boise_street',[43.615,-116.20],15]],maps:[['sawtooths',[44.05,-114.95],10],['border',[43.6,-111.2],8]]},
MT:{n:'Montana',hero:['missouri-holter','bighorn-upper','madison-upper'],full:'missouri-holter',ways:'rock-creek-mt',taps:[['rock_creek',[46.55,-113.70],14],['private_madison',[45.40,-111.72],14],['blm_mt',[45.1,-112.9],12],['flathead_res',[47.5,-114.2],12],['missoula_street',[46.872,-113.994],15]],maps:[['beartooths',[45.1,-109.6],10],['border',[45.0,-111.1],8]]}}[ST];
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
 const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true,serviceWorkers:'block'});
 const p=await c.newPage(),errs=[],fail={};p.on('pageerror',e=>errs.push(e.message));p.on('requestfailed',r=>{const h=new URL(r.url()).host;if(!/ABORTED/.test(r.failure().errorText))fail[h+' '+r.failure().errorText]=(fail[h+' '+r.failure().errorText]||0)+1});
 p.on('response',r=>{if(r.status()>=400)fail[new URL(r.url()).host+' '+r.status()]=(fail[new URL(r.url()).host+' '+r.status()]||0)+1});
 const S=ms=>p.waitForTimeout(ms),shot=n=>p.screenshot({path:OUT+n+'.jpg',type:'jpeg',quality:80});
 await p.goto('http://localhost:8099/');await p.click('#wGo');await p.waitForFunction(()=>/Live flows/.test(document.querySelector('#status').textContent),null,{timeout:60000}).catch(()=>console.log('no live flows'));await S(4000);
 console.log('status',await p.textContent('#status'));await shot('1_both');
 await p.click(`[data-st=${ST}]`);await S(5000);await shot('2_state');
 console.log('top',await p.$$eval('.wrow',a=>a.slice(0,14).map(x=>x.innerText.replace(/\n+/g,' | '))));
 const open=async id=>{await p.evaluate(i=>{location.hash='w='+i},id);await S(6000)};
 const st=await p.evaluate(async lo=>{const w=await (await fetch('data/'+lo+'/waters.json')).json(),o=[];for(const x of w){if(!x.gauge&&!x.near)continue;const id=x.gauge||x.near;const r=await fetch('https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/items?f=json&monitoring_location_id='+id+'&parameter_code=00060&skipGeometry=true').then(r=>r.json()).catch(()=>({}));const f=(r.features||[]).map(f=>f.properties).sort((a,b)=>b.time.localeCompare(a.time))[0];o.push([x.id,x.gauge?'own':'near',id,f?f.time.slice(0,10)+' '+f.value+' '+(f.qualifier||''):'NONE'].join(' '));await new Promise(r=>setTimeout(r,250))}return o},lo);console.log('gauges\n'+st.join('\n'));
 for(const id of C.hero){await open(id);console.log('\n##',id,(await p.innerText('.hero')).replace(/\n+/g,' | ').slice(0,900))}
 await open(C.full);await p.evaluate(()=>document.querySelector('#panel').classList.add('full'));await S(500);await shot('3_top');await p.evaluate(()=>document.querySelector('.tabs').scrollIntoView());await S(300);await shot('4_flies');
 await open(C.ways);await p.evaluate(()=>{document.querySelector('#panel').classList.add('full');[...document.querySelectorAll('.tab')].find(x=>x.textContent==='Access').click()});await S(45000);console.log('\nways in',(await p.innerText('#waysIn')).replace(/\n+/g,' | ').slice(0,900));await p.evaluate(()=>document.querySelector('.tabs').scrollIntoView());await shot('5_access');
 const tap=async(n,ll,z)=>{await p.evaluate(([ll,z])=>{document.querySelector('#panel').className='min';window.__map.setView(ll,z,{animate:false})},[ll,z]);await S(12000);await p.evaluate(ll=>window.__map.fire('click',{latlng:L.latLng(ll),containerPoint:L.point(0,0),layerPoint:L.point(0,0)}),ll);await S(22000);console.log('\ntap',n,(await p.evaluate(()=>(document.querySelector('.leaflet-popup-content')||{}).innerText||'none')).replace(/\n+/g,' | ').slice(0,900));await shot('tap_'+n)};
 for(const t of C.taps)await tap(...t);
 await p.evaluate(()=>window.__map.closePopup());for(const [n,ll,z] of C.maps){await p.evaluate(([ll,z])=>window.__map.setView(ll,z,{animate:false}),[ll,z]);await S(9000);await shot('m_'+n)}
 await p.click('[data-st=CO]').catch(()=>{});await S(4000);await shot('8_colorado');
 console.log('\nfailed requests',JSON.stringify(fail),'\npage errors',errs.length,[...new Set(errs)].slice(0,5));await b.close();process.exit(0)})().catch(e=>{console.error(e);process.exit(1)});
