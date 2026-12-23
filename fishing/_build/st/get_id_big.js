const {chromium}=require('playwright-core'),fs=require('fs');
(async()=>{const O=process.env.OUT+'/big/id';fs.mkdirSync(O,{recursive:true});const b=await chromium.launch({channel:'chrome'}),c=await b.newContext({acceptDownloads:true});let bad=0;
const one=async(p,k,u,btn,y)=>{for(let t=0;t<2;t++){try{await p.goto(u+y,{timeout:180000});const n=await p.locator(btn).count();if(!n){console.log(k,y,'no button',(await p.innerText('body')).slice(0,90).replace(/\s+/g,' '));return}
 const [d]=await Promise.all([p.waitForEvent('download',{timeout:240000}),p.click(btn)]);await d.saveAs(`${O}/${k}_${y}.csv`);console.log(k,y,fs.statSync(`${O}/${k}_${y}.csv`).size);return}catch(e){console.log(k,y,'ERR',String(e).slice(0,110))}}bad++};
const Y=[];for(let y=2026;y>=1956;y--)Y.push(y);
const run=async(k,u,btn)=>{const p=await c.newPage();for(const y of Y)await one(p,k,u,btn,y)};
await Promise.all([run('lake','https://idfg.idaho.gov/ifwis/LakeSurvey/Reports/LakeSurveyReport.aspx?eYear=','#ctl00_MainContent_btnLakeSurveyRptCSV'),run('stream','https://idfg.idaho.gov/ifwis/streamreports/multisurvey/StreamSurveyMultipleReport.aspx?eYear=','#btnStreamSurveyMultipleReportCSV')]);
await b.close();console.log('failed',bad)})().catch(e=>{console.log('ERR',String(e).slice(0,500));process.exit(0)});
