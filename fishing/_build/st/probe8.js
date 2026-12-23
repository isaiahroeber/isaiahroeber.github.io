const {chromium}=require('playwright-core');
(async()=>{const b=await chromium.launch({channel:'chrome'}),p=await (await b.newContext({viewport:{width:1300,height:900}})).newPage();
p.on('request',r=>{if(r.method()==='POST'&&/fishMT|ifwis|idfg/.test(r.url()))console.log('POST',r.url(),(r.postData()||'').slice(0,700))});
p.on('response',async r=>{const t=r.headers()['content-type']||'';if(/json/.test(t)&&/fishMT\/reports|ifwis|idfg/.test(r.url())){const x=await r.text().catch(()=>'');console.log('RESP',r.url().slice(0,160),x.length,x.slice(0,900))}});
const S=ms=>p.waitForTimeout(ms);
for(const u of ['https://myfwp.mt.gov/fishMT/waterbody/41346','https://myfwp.mt.gov/fishMT/waterbody/39735']){await p.goto(u,{timeout:90000}).catch(e=>console.log(String(e).slice(0,100)));await S(6000);
 console.log('TITLE',await p.title(),await p.$$eval('#collection tbody tr',a=>a.length).catch(()=>-1));
 await p.evaluate(()=>{try{loadCollectionDatatable()}catch(e){console.log(e)}});await S(6000);
 await p.evaluate(()=>{const r=document.querySelectorAll('#collection tbody tr');r.forEach(x=>x.click())});await S(1500);
 for(const f of ['loadSpeciesSummarySurveySecYearDataTable'])await p.evaluate(f=>{try{window[f]()}catch(e){}},f);await S(7000);}
for(const u of ['https://idfg.idaho.gov/ifwis/streamreports/multisurvey/','https://fishandgame.idaho.gov/ifwis/LakeSurvey/Reports/']){await p.goto(u,{timeout:90000}).catch(e=>console.log(String(e).slice(0,100)));await S(5000);
 console.log('ID',p.url(),await p.title(),(await p.innerText('body').catch(()=>'')).replace(/\s+/g,' ').slice(0,1200));
 console.log(await p.$$eval('form,select,input,button,a.btn',a=>a.slice(0,60).map(x=>x.tagName+' '+(x.id||'')+' '+(x.name||'')+' '+(x.type||'')+' '+(x.action||'')+' '+(x.tagName==='SELECT'?x.options.length+' opts '+[...x.options].slice(0,4).map(o=>o.value+'='+o.text).join(';'):(x.value||x.innerText||'').slice(0,40))).join('\n')).catch(()=>''));}
await b.close()})().catch(e=>{console.log('ERR',String(e).slice(0,500));process.exit(0)});
