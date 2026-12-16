const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
for(const w of [375,1440,320,768]){
const p=await b.newPage({viewport:{width:w,height:950},isMobile:w<900,hasTouch:true,reducedMotion:'reduce'});
p.setDefaultTimeout(4000);
for(const lang of ['pt/agenda','en/activity']){
await p.goto((process.argv[2]||require('url').pathToFileURL(process.cwd()+'/portal/dist/').href)+lang+'/index.html');
if(lang==='pt/agenda')await p.screenshot({path:process.env.TEMP+'/agenda'+w+'.jpg'});
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
const rows=p.locator('.agenda-entry:visible');
assert.equal(await rows.count(),9);
if(w<=850){
assert.equal(await p.locator('.event-calendar form').isVisible(),false);
await p.locator('.agenda-toggle').tap();
}
const q=p.locator('.event-calendar input');
for(const [v,n] of [['2025',4],['RSA',1],['zzzz',0],['',9]]){
await q.fill(v);assert.equal(await rows.count(),n);
}
await p.locator('.event-calendar select').selectOption({label:lang==='pt/agenda'?'Audiência pública':'Public hearing'});
assert.equal(await rows.count(),2);
await p.locator('.event-calendar button[type=reset]').click();
await p.waitForFunction(()=>document.querySelectorAll('.agenda-entry:not([hidden])').length===9);
await p.locator('.agenda-watch').tap();
await p.waitForURL('**/index.html#videos');
assert.equal(await p.locator('video').count(),3);
console.log(w,lang,'OK')
}
await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
