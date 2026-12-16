const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try {
 for(const width of [375,1440]){
  const p=await b.newPage({viewport:{width,height:950},reducedMotion:'reduce'});
  p.setDefaultTimeout(20000);
  for(const lang of ['pt','en']){
   const root=process.argv[2] || 'https://ibdcyber.org.br/';
   await p.goto(root+lang+'/index.html');
   assert.equal(await p.locator('video').count(),0);
   await p.locator('.hearing-spotlight a').click();
   await p.locator('a[href="#videos"]').click();
   const area=p.locator('main > .cct-media:last-child');
   const films=area.locator('video');
   assert.equal(await films.count(),3);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
   assert.equal(await films.evaluateAll(v=>v[0].offsetTop===v[2].offsetTop),width>925);
   assert.match(await area.innerText(),/Diego de Araújo, (diretor-presidente do|president of) IBDCyber/);
   assert.ok((await p.locator('.cct-press').getAttribute('href')).includes('debatedores-pedem-agencia'));
   assert.ok((await p.locator('.cct-inner a[href*="youtube"]').getAttribute('href')).includes('awPkkn38wXU'));
   if(lang==='pt')await area.screenshot({path:process.env.TEMP+'/gal'+width+'.jpg'});
   for(let i=0;i<3;i++){
    const video=films.nth(i);
    await video.evaluate(async v=>{let img=new Image();img.src=v.poster;await img.decode();v.muted=true;await v.play()});
    await p.waitForFunction(j=>document.querySelectorAll('video')[j].currentTime>0.12,i);
    assert.ok(Math.abs(await video.evaluate(v=>v.duration)-[581.5,2408.21,132.7][i])<0.1);
    assert.equal(await films.evaluateAll(v=>v.filter(el=>!el.paused).length),1);
   }
   console.log(width,lang,'OK');
  }
  await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

