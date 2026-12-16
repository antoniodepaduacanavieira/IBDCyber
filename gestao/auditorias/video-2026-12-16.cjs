const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
 try {
 for(const width of [320,375,434,768,844,1024,1440]){
  const p=await b.newPage({isMobile:width<980,hasTouch:true,viewport:{width,height:width===844?390:width<600?740:950},reducedMotion:'reduce'});
  p.setDefaultTimeout(20000);
  for(const lang of ['pt','en']){
   const root=process.argv[2] || 'https://ibdcyber.org.br/';
   await p.goto(root+lang+'/index.html');
   assert.equal(await p.locator('video').count(),0);
   const link=p.getByRole('link',{name:lang==='pt'?'Assista aos vídeos':'Watch the videos',exact:true});
   assert.ok((await link.boundingBox()).height>=44);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
   assert.ok((await p.locator('.hearing-actions .text-link').getAttribute('href')).endsWith('/index.html'));
   if(lang==='pt')await p.locator('.hearing-spotlight').screenshot({path:process.env.TEMP+'/cta'+width+'.jpg'});
   await link.tap();
   await p.waitForURL('**/index.html#videos');
   await p.waitForFunction(()=>{const r=document.querySelector('#videos h2')?.getBoundingClientRect();return r && r.top>=0 && r.bottom<innerHeight});
   await p.waitForFunction(()=>document.querySelector('video').getBoundingClientRect().top<innerHeight);
   const area=p.locator('main > .cct-media:last-child');
   const films=area.locator('video');
   assert.equal(await films.count(),3);
   const full=area.locator('.cct-note a');
   assert.equal(await full.getAttribute('href'),'https://www.youtube.com/watch?v=awPkkn38wXU');
   assert.ok((await full.innerText()).includes(lang==='pt'?'Assista à audiência completa na TV Senado':'Watch the full hearing on TV Senado'));
   const expected=lang==='en'?['IBDCyber_resumo_curto_legendas_EN.mp4','IBDCyber_resumo_40min_720p_legendas_EN.mp4','diego-cct-2026-EN.mp4']:['IBDCyber_resumo_curto_site_legendado.mp4','IBDCyber_resumo_40min_720p_legendado.mp4','assets/diego-cct-2026.mp4'];
   for(const [i,file] of expected.entries()){
    assert.equal(await films.nth(i).getAttribute('src'),'../../../'+file);
    assert.equal(await area.locator('.cct-caption a').nth(i).getAttribute('href'),'../../../'+file);
   }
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
    const box=await video.boundingBox();
    assert.ok(box.x>=0 && box.x+box.width<=width && Math.abs(box.width/box.height-16/9)<0.02);
    if(width<=925)assert.ok(box.width<=480);
    assert.equal(await video.evaluate(v=>getComputedStyle(v).objectFit),'contain');
    assert.equal(await films.evaluateAll(v=>v.filter(el=>!el.paused).length),1);
   }
   console.log(width,lang,'OK');
  }
  await p.close();
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
