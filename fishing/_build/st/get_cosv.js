const {chromium}=require('playwright-core'),fs=require('fs');
(async()=>{const O=process.env.OUT+'/cosv';fs.mkdirSync(O,{recursive:true});
const b=await chromium.launch({channel:'chrome'}).catch(()=>chromium.launch({executablePath:'/usr/bin/google-chrome'}));
const c=await b.newContext({acceptDownloads:true,viewport:{width:1300,height:900}}),p=await c.newPage();
const seen=[];p.on('response',async r=>{const u=r.url(),t=r.headers()['content-type']||'';if(/json/.test(t)&&/portal|asset|search|collection/i.test(u)){let x='';try{x=await r.text()}catch(e){}seen.push([u,x.length]);fs.writeFileSync(O+'/net_'+seen.length+'.json',x)}});
await p.goto('https://cpw.widencollective.com/portals/2xfhhjnf/FisherySurveySummaries',{timeout:90000});await p.waitForTimeout(15000);
console.log('json calls',seen.map(x=>x[0].slice(0,170)+' '+x[1]).join('\n'));
const dl=p.waitForEvent('download',{timeout:240000}).catch(e=>null);
await p.getByRole('button',{name:'Download all'}).click();await p.waitForTimeout(6000);
console.log('buttons',(await p.$$eval('button',a=>a.map(x=>x.innerText.trim()).filter(x=>x&&!/Select|Share/.test(x)))).slice(0,25).join(' | '));
for(const n of ['Download','Continue','Start download','OK']){const e=p.locator('[role=dialog] button',{hasText:n}).first();if(await e.count()){console.log('dialog button',n);await e.click().catch(()=>{});break}}
const d=await dl;if(d){await d.saveAs(O+'/all.zip');console.log('zip',d.suggestedFilename(),fs.statSync(O+'/all.zip').size)}else{console.log('no download',(await p.innerText('body')).slice(0,600))}
console.log('later calls',seen.slice(-6).map(x=>x[0].slice(0,200)+' '+x[1]).join('\n'));await b.close()})().catch(e=>{console.log('ERR',String(e).slice(0,600));process.exit(0)});
