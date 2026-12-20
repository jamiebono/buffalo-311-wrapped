// Renders a version of the page as a 1080x1920, 30 fps MP4 for Reels, Shorts, TikTok and Stories.
// Time is stepped frame by frame, so the animation is smooth however slow the machine is.
// Usage, from the repo root: node scripts/export_video.js <page.html> <out.mp4> [comma-separated card ids to skip]
const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),{spawn}=require('child_process');
const [,,pageArg,outArg,skipArg]=process.argv,FPS=30,DT=1000/FPS,W=540,H=960;
const LONG={'top-five':5,'top-songs':5,'busiest-day':4.5,'biggest-day':4.5,seasons:5,eras:5,clock:6,speed:5.5,tempo:5.5,changes:5.5,charts:5.5,neighborhoods:5.5,'sound-towns':5.5,weather:5.5,personality:5,summary:5,'your-top':4.5,'your-stats':5,'your-card':5,intro:4};
(async()=>{
  const out=path.resolve(outArg);fs.mkdirSync(path.dirname(out),{recursive:true});
  const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',String(FPS),'-c:v','mjpeg','-i','-',
    '-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=44100','-shortest',
    '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-vf','scale=1080:1920:flags=lanczos','-c:a','aac','-b:a','96k','-movflags','+faststart',out],{stdio:['pipe','inherit','inherit']});
  const b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:2});
  await p.clock.install();
  await p.goto('file://'+path.resolve(pageArg));
  await p.addStyleTag({content:`nav,#hint,.btn,details,#copied,#hcopied,select+*{display:none!important}
    section{padding:120px 34px 190px!important}#prog{top:64px!important;left:28px!important;right:28px!important}
    #deck{scroll-snap-type:none!important}`});
  await p.evaluate(()=>document.fonts.ready);
  const skip=(skipArg||'').split(',').filter(Boolean);
  const ids=(await p.$$eval('section',s=>s.map(x=>x.id))).filter(i=>!skip.includes(i));
  await p.evaluate(skip=>{skip.forEach(id=>{const e=document.getElementById(id);if(e)e.style.display='none'});document.querySelectorAll('#prog i').forEach((e,i,all)=>{if(i>=all.length-skip.length)e.style.display='none'})},skip);
  // scale each card's content to fill the frame: the largest zoom that doesn't overflow
  await p.evaluate(ids=>{const m=document.createElement('style');m.textContent='.r,.era,.era>*,.chip,.btn{transform:none!important;transition:none!important;animation:none!important}';document.head.append(m);
    const ph={total:'88,888',deptPct:'88',top1:'8,888',med:'8.8'},ns=[...document.querySelectorAll('[data-n]')];ns.forEach(e=>e.textContent=ph[e.dataset.n]||'8,888');
    for(const id of ids){const s=document.getElementById(id),c=s.firstElementChild;let best=.55;
      for(let z=.55;z<=1.9;z+=.05){c.style.zoom=z;const wide=[...c.querySelectorAll('h1,h2,.big,p,dd')].some(e=>e.scrollWidth>e.clientWidth+2);
        if(s.scrollHeight<=s.clientHeight+1&&!wide)best=z}
      c.style.zoom=best}
    ns.forEach(e=>e.textContent='0');m.remove()},ids);
  await p.evaluate(()=>{window.__t=new WeakMap()});
  let n=0;
  const frame=async()=>{
    await p.clock.runFor(DT);
    await p.evaluate(dt=>{for(const a of document.getAnimations()){let t=window.__t.get(a);if(t==null)t=0;a.pause();a.currentTime=t;window.__t.set(a,t+dt)}},DT);
    const buf=await p.screenshot({type:'jpeg',quality:93});
    if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));n++};
  for(let k=0;k<ids.length;k++){
    const id=ids[k];
    if(k){ // slide to the next card over 12 frames
      const [from,to]=await p.evaluate(id=>[deck.scrollLeft,document.getElementById(id).offsetLeft],id);
      for(let i=1;i<=12;i++){const e=1-(1-i/12)**3;await p.evaluate(x=>{deck.scrollLeft=x},from+(to-from)*e);await frame()}
    }
    await p.evaluate(id=>{location.hash=id;dispatchEvent(new Event('hashchange'));document.getElementById(id).classList.add('on')},id);
    const secs=Math.min(LONG[id]||4,+process.env.MAXS||99);for(let i=0;i<secs*FPS;i++)await frame();
    console.log(id,secs+'s');
  }
  ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();
  console.log('wrote',out,(n/FPS).toFixed(1)+'s',(fs.statSync(out).size/1e6).toFixed(1)+' MB');
})();
