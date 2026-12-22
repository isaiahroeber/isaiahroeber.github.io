// Opens the branch's copy of Kype in a phone-sized browser with the real live services and saves screenshots to $OUT.
const {chromium}=require('playwright-core'),fs=require('fs'),http=require('http'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),OUT=process.env.OUT+'/shots/';fs.mkdirSync(OUT,{recursive:true});
const MT={'.js':'text/javascript','.json':'application/json','.html':'text/html','.png':'image/png','.svg':'image/svg+xml','.css':'text/css'};
http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';const f=ROOT+p;if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':MT[path.extname(f)]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(8099);
(async()=>{
 const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
 const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true,serviceWorkers:'block'});
 const p=await c.newPage(),errs=[],fail={};p.on('pageerror',e=>errs.push(e.message));p.on('requestfailed',r=>{const h=new URL(r.url()).host;if(!/ABORTED/.test(r.failure().errorText))fail[h+' '+r.failure().errorText]=(fail[h+' '+r.failure().errorText]||0)+1});
 p.on('response',r=>{if(r.status()>=400)fail[new URL(r.url()).host+' '+r.status()]=(fail[new URL(r.url()).host+' '+r.status()]||0)+1});
 const S=ms=>p.waitForTimeout(ms),shot=n=>p.screenshot({path:OUT+n+'.jpg',type:'jpeg',quality:80});
 await p.goto('http://localhost:8099/');await p.click('#wGo');await p.waitForFunction(()=>/Live flows/.test(document.querySelector('#status').textContent),null,{timeout:60000}).catch(()=>console.log('no live flows'));await S(4000);
 console.log('status',await p.textContent('#status'));await shot('1_both');
 await p.click('[data-st=WY]');await S(5000);await shot('2_wyoming');
 console.log('top',await p.$$eval('.wrow',a=>a.slice(0,14).map(x=>x.innerText.replace(/\n+/g,' | '))));
 const open=async id=>{await p.evaluate(i=>{location.hash='w='+i},id);await S(6000)};
 const st=await p.evaluate(async()=>{const w=await (await fetch('data/wy/waters.json')).json(),o=[];for(const x of w){if(!x.gauge&&!x.near)continue;const id=x.gauge||x.near;const r=await fetch('https://api.waterdata.usgs.gov/ogcapi/v0/collections/latest-continuous/items?f=json&monitoring_location_id='+id+'&parameter_code=00060&skipGeometry=true').then(r=>r.json()).catch(()=>({}));const f=(r.features||[]).map(f=>f.properties).sort((a,b)=>b.time.localeCompare(a.time))[0];o.push([x.id,x.gauge?'own':'near',id,f?f.time.slice(0,10)+' '+f.value+' '+(f.qualifier||''):'NONE'].join(' '));await new Promise(r=>setTimeout(r,250))}return o});console.log('gauges\n'+st.join('\n'));
 for(const id of ['grey-reef','lake-desmet']){await open(id);console.log('\n##',id,(await p.innerText('.hero')).replace(/\n+/g,' | ').slice(0,900))}
 await open('grey-reef');await p.evaluate(()=>document.querySelector('#panel').classList.add('full'));await S(500);await shot('3_greyreef');await p.evaluate(()=>document.querySelector('.tabs').scrollIntoView());await S(300);await shot('4_greyreef_flies');
 await open('greys-river');await p.evaluate(()=>{document.querySelector('#panel').classList.add('full');[...document.querySelectorAll('.tab')].find(x=>x.textContent==='Access').click()});await S(45000);console.log('\nways in',(await p.innerText('#waysIn')).replace(/\n+/g,' | ').slice(0,900));await p.evaluate(()=>document.querySelector('.tabs').scrollIntoView());await shot('5_greys_access');
 const tap=async(n,ll,z)=>{await p.evaluate(([ll,z])=>{document.querySelector('#panel').className='min';window.__map.setView(ll,z,{animate:false})},[ll,z]);await S(12000);await p.evaluate(ll=>window.__map.fire('click',{latlng:L.latLng(ll),containerPoint:L.point(0,0),layerPoint:L.point(0,0)}),ll);await S(22000);console.log('\ntap',n,(await p.evaluate(()=>(document.querySelector('.leaflet-popup-content')||{}).innerText||'none')).replace(/\n+/g,' | ').slice(0,900));await shot('tap_'+n)};
 await tap('greys_forest',[43.05,-110.85],14);await tap('private_platte',[42.60,-106.66],14);await tap('blm_sweetwater',[42.45,-108.75],13);await tap('casper_street',[42.849,-106.325],15);
 await p.evaluate(()=>{window.__map.closePopup();window.__map.setView([42.95,-109.75],10,{animate:false})});await S(9000);await shot('6_pinedale_map');
 await p.evaluate(()=>window.__map.setView([41.0,-106.4],9,{animate:false}));await S(9000);await shot('7_border');
 await p.click('[data-st=CO]').catch(()=>{});await S(4000);await shot('8_colorado');
 console.log('\nfailed requests',JSON.stringify(fail),'\npage errors',errs.length,[...new Set(errs)].slice(0,5));await b.close();process.exit(0)})().catch(e=>{console.error(e);process.exit(1)});
