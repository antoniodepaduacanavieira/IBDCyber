const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const assert=require('node:assert/strict');
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless:true});
try {
for(const width of [375,1440]){
 const p=await b.newPage({viewport:{width,height:950},reducedMotion:'reduce'});
 p.setDefaultTimeout(6500);
 for(const lang of ['pt','en']){
 for(const local of [false,true]){
 const root=local?require('url').pathToFileURL(process.cwd()+'/portal/dist/').href:'http://127.0.0.1:4177/';
 await p.goto(root+lang+'/index.html');
 for(const page of ['home','article']){
 const area=p.locator('.cct-media');
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
 if(page==='home'){
  const lead=p.locator('.hearing-spotlight');
  assert.equal(await p.locator('video').count(),0);
  assert.doesNotMatch(await lead.innerText(),/Diego/i);
  if(!local && lang==='pt')await lead.screenshot({path:process.env.TEMP+'/home'+width+'.jpg'});
  await lead.locator('a').click();
  continue;
 }
 assert.equal(await p.locator('article > .cct-media:last-child').count(),1);
 assert.doesNotMatch(await p.locator('article').evaluate(a=>a.innerText.split(a.querySelector('.cct-media h2').innerText)[0]),/Diego/i);
 assert.match(await area.innerText(),/Diego de Araújo, (diretor-presidente do|president of) IBDCyber/);
 assert.ok((await p.locator('.cct-press').getAttribute('href')).includes('debatedores-pedem-agencia'));
 assert.ok((await p.locator('.cct-inner .button').getAttribute('href')).includes('awPkkn38wXU'));
 assert.ok((await p.locator('meta[property="og:image"]').getAttribute('content')).endsWith('cct-senado-2026.jpg'));
 const video=area.locator('video');
 await video.evaluate(async v=>{let i=new Image();i.src=v.poster;await i.decode()});
 if(!local && lang==='pt')await area.screenshot({path:process.env.TEMP+'/'+page+width+'.jpg'});
 await video.evaluate(async v=>{v.muted=true;await v.play()});
 await p.waitForFunction(()=>document.querySelector('video').currentTime>0.15);
 assert.ok(await video.evaluate(v=>v.duration>132 && v.duration<133 && v.videoWidth===1280));
 console.log(width,lang,local,page,'OK');

 }
 }
 }
 await p.close();
}
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
