// Renders each story card as a 1080x1350 PNG (4:5, fits Instagram, LinkedIn and Facebook feeds)
// plus a 1200x630 link-preview image. Run from the repo root: node scripts/export_social.js
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{
  const root=path.resolve(__dirname,'..'),out=path.join(root,'social');fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch();
  const css=`#prog,nav,#hint,.btn,details,#copied{display:none!important}
   section{padding:34px 34px 54px!important}
   section::after{content:"Buffalo 311 Wrapped 2026 · data.buffalony.gov · github.com/jamiebono";position:absolute;left:34px;bottom:18px;font:600 12px Inter,sans-serif;}
   *{transition:none!important;animation-play-state:paused!important}.r{opacity:1!important;transform:none!important}`;
  const shoot=async(w,h,scale,ids,name)=>{
    const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:scale,reducedMotion:'reduce'});
    await p.goto('file://'+path.join(root,'index.html'));await p.addStyleTag({content:css});
    await p.evaluate(()=>document.fonts.ready);
    const all=await p.$$eval('section',s=>s.map(x=>x.id));
    for(const id of ids||all){
      const i=all.indexOf(id);
      const over=await p.evaluate(id=>{const s=document.getElementById(id);location.hash=id;dispatchEvent(new Event('hashchange'));s.classList.add('on');
        s.querySelectorAll('#map circle').forEach(c=>c.style.opacity=getComputedStyle(c).getPropertyValue('--o'));
        return s.scrollHeight-s.clientHeight},id);
      if(over>0)await p.evaluate(([id,k])=>{document.getElementById(id).firstElementChild.style.zoom=k},[id,Math.max(.6,(h-110)/(h-110+over+24))]);
      await p.waitForTimeout(1500);
      const f=name?name:`${String(i+1).padStart(2,'0')}-${id}.png`;
      await p.screenshot({path:path.join(out,f)});console.log(f,over>0?'(shrunk to fit)':'');
    }
    await p.close()};
  await shoot(540,675,2);
  await shoot(600,315,2,['total'],'link-preview.png');
  await b.close()})();
