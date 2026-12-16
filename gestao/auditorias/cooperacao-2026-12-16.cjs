const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
for(const width of [375,1440,320,768,900]){
const p=await b.newPage({viewport:{width,height:900},isMobile:width<850,hasTouch:true,reducedMotion:'reduce'});
p.setDefaultTimeout(6500);
for(const lang of ['pt/cooperacao','en/cooperation']){
await p.goto((process.argv[2]||require('url').pathToFileURL(process.cwd()+'/portal/dist/').href)+lang+'/index.html');
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
assert.equal(await p.locator('.cooperation-options dt').count(),4);
assert.equal(await p.locator('.proposal-example').count(),1);
assert.equal(await p.locator('.work-email').getAttribute('href'),'mailto:administrativo@ibdcyber.org.br');
assert.equal(await p.locator('.cta-band').count(),0);
assert.equal(await p.locator('footer').count(),1);
if(lang==='pt/cooperacao' && [375,1440].includes(width))await p.screenshot({path:process.env.TEMP+'/coop'+width+'.jpg',fullPage:true});
if(width===1440){await p.locator('.side-nav a').last().click();await p.waitForURL('**/index.html#section-3')}
await p.locator('.lang a[aria-label]').tap();
await p.waitForURL('**/'+(lang.startsWith('pt')?'en/cooperation':'pt/cooperacao')+'/index.html');
console.log(width,lang,'OK')
}
await p.close()
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
