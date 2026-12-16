const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
const base=process.argv[2]||require('url').pathToFileURL(require('path').resolve('portal/dist')+'/').href;
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
const p=await b.newPage({reducedMotion:'reduce'});
p.setDefaultTimeout(7000);
for(const lang of ['pt','en']){
for(const width of [981,1024,1280,1366,1440,1920,2560]){
const height=width<1400?768:width===1440?900:1080;
await p.setViewportSize({width,height});
await p.goto(base+lang+'/index.html');
const nav=p.locator('#navigation a');
assert.equal(await nav.count(),7);
await nav.first().focus();
for(let i=0;i<7;i++){
 assert.ok(await nav.nth(i).evaluate(el=>el===document.activeElement && getComputedStyle(el).outlineStyle!=='none'));
 await p.keyboard.press('Tab');
}
const sizes=[];
const total=await p.locator('[data-slide]').count();assert.equal(total,11);
for(let i=0;i<total;i++){
const slide=p.locator('[data-slide]:visible img');
await slide.evaluate(img=>img.decode());
assert.equal(await slide.evaluate(el=>getComputedStyle(el).objectFit),'contain');
const r=await slide.boundingBox();
assert.ok(r.width>100&&r.x+r.width<=width+1&&r.height<height);
const btn=p.locator('[data-carousel-next]');
sizes.push(Math.round((await btn.boundingBox()).y+await p.evaluate(()=>scrollY)));
await btn.click();
}
assert.ok(Math.max(...sizes)-Math.min(...sizes)<=1 && Math.max(...sizes)+40<=height,JSON.stringify({width,sizes}));console.log(lang,width,'OK');
if(width===1366)await p.screenshot({path:process.env.TEMP+'/notebook'+lang+'.jpg'});
}
await p.locator('.search-link').click();
await p.locator('#site-search').fill('RSA');
await p.keyboard.press('Enter');
await p.waitForSelector('.search-results a');
await p.locator('#navigation a').nth(2).click();
await p.locator('.filters input').fill('LGPD');
assert.ok(await p.locator('.resource:visible').count()>0);
await p.locator('.filters input').fill('zzzzzzzz');
assert.equal(await p.locator('.resource:visible').count(),0);
await p.locator('.filters button').click();
await p.waitForFunction(()=>document.querySelectorAll('.resource:not([hidden])').length===48);
await p.locator('.resource h3 a').first().click();
await p.waitForSelector('.source-box a');
await p.locator('.lang a[aria-label]').click();
await p.waitForURL('**/'+(lang==='pt'?'en/knowledge':'pt/conhecimento')+'/*/index.html');
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
