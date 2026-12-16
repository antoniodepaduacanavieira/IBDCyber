const {chromium}=require(process.env.TEMP+'/ibd-supervisao-tools/node_modules/playwright');
const fs=require('fs'),path=require('path');
const dir=path.resolve('portal/dist');
const urls=fs.readdirSync(dir,{recursive:true}).filter(k=>k.endsWith('.html')).map(k=>k.replaceAll('\\','/'));
const base=process.argv[2]||require('url').pathToFileURL(dir+'/').href;
const out=[],errors=[],tiny={},touch={},imgs={},clips={};
(async()=>{
const b=await chromium.launch({executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'});
try{
const c=await b.newContext({isMobile:false,hasTouch:false,reducedMotion:'reduce'});
const queue=[...urls];
await Promise.all(Array.from({length:5},async()=>{
const p=await c.newPage();
p.on('pageerror',e=>errors.push([p.url(),e.message]));
while(queue.length){
 const k=queue.shift();
 await p.goto(base+k,{waitUntil:'domcontentloaded'});
 if(k==='index.html')continue;
 await p.evaluate(async()=>Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>null)})));
 for(const w of [981,1024,1280,1366,1440,1920,2560]){
 await p.setViewportSize({width:w,height:w<1400?768:w<1900?900:w<2500?1080:1440});
 const r=await p.evaluate(()=>{
 const W=document.documentElement.clientWidth;
 let m={width:W,overflow:document.documentElement.scrollWidth-W,tiny:[],touch:[],imgs:[],clips:[],outside:[]};
 for(const e of document.querySelectorAll('body *')){
 const z=e.getBoundingClientRect();
 if(z.width<=1||!z.height||e.closest('[hidden],.skip,.sr-only,[aria-hidden=true]'))continue;
 const s=getComputedStyle(e),tag=e.tagName;
 const id=[e.parentElement.className||e.parentElement.tagName,tag,e.className||''].join(' ').trim().slice(0,65);
 if(z.right>W+1||z.left< -1)m.outside.push([id,Math.round(z.left),Math.round(z.right)]);
 if(e.scrollWidth>e.clientWidth+3 && e.clientWidth>0 && !['IMG','SVG','VIDEO','INPUT','SELECT'].includes(tag))m.clips.push(id);
 const font=parseFloat(s.fontSize);
 if([...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&font<(/^(P|LI|INPUT|SELECT|DD)$/.test(tag)?16:14))m.tiny.push(id+' '+font);
 if(['BUTTON','A','SELECT','INPUT'].includes(tag)&&Math.min(z.width,z.height)<40)m.touch.push(id+' '+Math.round(z.width)+'x'+Math.round(z.height));
 if(tag==='IMG'&&(!e.naturalWidth||(s.objectFit==='fill'&&Math.abs((z.width/z.height)/(e.naturalWidth/e.naturalHeight)-1)>0.09)))m.imgs.push([id,e.getAttribute('src'),e.naturalWidth,e.naturalHeight,z.width,z.height]);
 }
 const links=[...document.querySelectorAll('#navigation a')].map(e=>e.getBoundingClientRect());
 if(document.querySelector('header') && (links.length!==7||links.some((r,i)=>r.height===0||i&&links[i-1].right>r.left)))m.clips.push('menu');
 for(const g of document.querySelectorAll('.article-layout,.filters,.small-grid,.masthead-grid,.footer-top,.cct-gallery,.spotlight-grid,.year-list,.practice-grid,.records-grid,.header-main')){
 const items=[...g.children].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect());
 if(items.some((r,i)=>items.slice(i+1).some(q=>Math.min(r.right,q.right)-Math.max(r.left,q.left)>2 && Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>2)))m.clips.push('overlap '+g.className);
 }
 return m;
 });
 if(r.overflow>0||r.outside.length||r.width!==w)out.push([k,w,r.width,r.overflow,r.outside.slice(0,4)]);
 for(const a of ['tiny','touch','imgs','clips'])for(let v of r[a]){let o={tiny,touch,imgs,clips}[a];let key=String(v);o[key]??=[0,k,w];o[key][0]++}
 }
}
}));
const results={pages:urls.length,out,errors,tiny,touch,imgs,clips};
fs.writeFileSync(process.env.TEMP+'/ibd-desktop.json',JSON.stringify(results));
console.log('pages',urls.length,'out',out.length,'js',errors.length,'tiny',Object.keys(tiny).length,'touch',Object.keys(touch).length,'images',Object.keys(imgs).length,'clips',Object.keys(clips).length);
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
