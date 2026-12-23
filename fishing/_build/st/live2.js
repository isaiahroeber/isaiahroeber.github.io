// like live_test.js, but runs the steps in live2_steps.txt
process.argv[2]='UT';
const s0=require('fs').readFileSync(__dirname+'/live_test.js','utf8'),i0=s0.indexOf(" await p.goto("),j0=s0.indexOf(" console.log('\\nfailed requests'");
eval(s0.slice(0,i0)+require('fs').readFileSync(__dirname+'/live2_steps.txt','utf8')+s0.slice(j0));
