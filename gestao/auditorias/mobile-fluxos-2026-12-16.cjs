const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
const base=process.argv[2]||require('url').pathToFileURL(require('path').resolve('portal/dist')+'/').href;
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
const p=await b.newPage({isMobile:true,hasTouch:true,reducedMotion:'reduce'});
p.setDefaultTimeout(6000);
for(const lang of ['pt','en']){
 for(const [width,height] of [[320,640],[390,844],[768,1024],[844,390],[568,320],[980,600],[981,600]]){
 await p.setViewportSize({width,height});
 await p.goto(base+lang+'/index.html');
 const m=p.locator('.menu-toggle'),nav=p.locator('#navigation');
 if(width<=980){
 await m.tap();
 assert.equal(await nav.locator('a:visible').count(),7);
 const rect=await nav.boundingBox();
 assert.ok(rect.y+rect.height<=height+1,JSON.stringify({width,rect}));
 await p.keyboard.press('Escape');
 assert.equal(await nav.isVisible(),false);
 await m.tap();await p.locator('.hearing-spotlight h2').tap();
 assert.equal(await nav.isVisible(),false);
 await m.tap();await nav.locator('a').last().tap();
 await p.waitForURL('**/'+(lang==='pt'?'contato':'contact')+'/index.html');
 await p.goBack();await p.waitForSelector('.photo-carousel');
 assert.equal(await nav.isVisible(),false);
 }else assert.ok(await nav.isVisible());
 if(width===320){
 console.log('small',await p.locator('a:visible').evaluateAll(a=>a.filter(e=>e.getBoundingClientRect().height<36).map(e=>[e.parentElement.className,e.textContent.slice(0,40)])));
 }
 if(width===320||width===844||width===390){
 const total=await p.locator('[data-slide]').count();assert.equal(total,11);
for(let i=0;i<total;i++){
 const slide=p.locator('[data-slide]:visible img');
 await slide.evaluate(e=>e.decode());
 const r=await slide.boundingBox();
 assert.ok(r.width>80&&r.x>=0&&r.x+r.width<=width+1&&r.height<height);
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 await p.locator('[data-carousel-next]').tap();
 }
 await p.locator('.search-link').tap();
 await p.locator('#site-search').fill('RSA');
 await p.locator('.search-form button').tap();
 await p.waitForSelector('.search-results a');
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
 }
 console.log(width,lang,'ok')
 }
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
