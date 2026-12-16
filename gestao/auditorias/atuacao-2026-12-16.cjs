const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
for(const w of [375,1440,320,768]){
const p=await b.newPage({viewport:{width:w,height:940},isMobile:w<900,hasTouch:true,reducedMotion:'reduce'});
p.setDefaultTimeout(6500);
for(const lang of ['pt/atuacao','en/our-work']){
await p.goto((process.argv[2]||require('url').pathToFileURL(process.cwd()+'/portal/dist/').href)+lang+'/index.html');
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
assert.equal(await p.locator('.work-records a').count(),3);
assert.equal(await p.locator('.work-topics a').count(),4);
assert.equal(await p.locator('a.work-email').getAttribute('href'),'mailto:administrativo@ibdcyber.org.br');
assert.equal(await p.locator('footer').count(),1);
if(lang==='pt/atuacao' && [375,1440].includes(w))await p.screenshot({path:process.env.TEMP+'/work'+w+'.jpg',fullPage:true});
if(w===1440)await p.locator('.side-nav a').last().click();
await p.locator('.work-records a').first().tap();
await p.waitForURL('**/front-debate-ia-ciberseguranca-2026-12-09/index.html');assert.equal(await p.locator('video').count(),3);
console.log(w,lang,'OK');
}
await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
