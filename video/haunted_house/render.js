// Renders shots to per-shot video files. usage: node render.js [--still outDir id:t ...] | [--workers N] [ids...]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),{spawn}=require('child_process');
const D=__dirname,TL=JSON.parse(fs.readFileSync(D+'/timeline.json','utf8')),F=[['Creepster','creepster-latin-400-normal'],['Tiro','tiro-devanagari-hindi-devanagari-400-normal'],['Kalam','kalam-devanagari-400-normal'],['Rozha','rozha-one-devanagari-400-normal']];
async function page(b){const p=await b.newPage();p.on('pageerror',e=>console.log('PAGE ERROR',e.message));await p.setContent('<body>');
  await p.addStyleTag({content:F.map(([n,f])=>`@font-face{font-family:${n};src:url(data:font/woff2;base64,${fs.readFileSync(`${D}/anim/fonts/${f}.woff2`).toString('base64')})}`).join('')});
  await p.addScriptTag({content:['lib','chars','sets','shots'].map(f=>fs.readFileSync(`${D}/anim/${f}.js`,'utf8')).join('\n')+`
  const _c=mk(W,H);async function frameAt(S,t,q){_c.setTransform(1,0,0,1,0,0);_c.globalAlpha=1;_c.globalCompositeOperation='source-over';_c.fillStyle='#000';_c.fillRect(0,0,W,H);_c.save();SH[S.id](_c,t,S);_c.restore();const b=await new Promise(r=>_c.canvas.toBlob(r,'image/jpeg',q));return await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result.split(',')[1]);f.readAsDataURL(b)})}`});
  await p.evaluate(async fs=>{for(const f of fs)await document.fonts.load('40px '+f,'A अ')},F.map(f=>f[0]));return p}
(async()=>{const a=process.argv.slice(2),b=await chromium.launch();
  if(a[0]=='--still'){const out=a[1];fs.mkdirSync(out,{recursive:true});const jobs=a.slice(2);await Promise.all([0,1,2,3].map(async()=>{const p=await page(b);while(jobs.length){const j=jobs.shift(),[id,t]=j.split(':'),S=TL.find(s=>s.id==id);const q=await p.evaluate(([S,t])=>frameAt(S,t,.9),[S,+t]);fs.writeFileSync(`${out}/${id}_${t}.jpg`,Buffer.from(q,'base64'))}}));await b.close();return}
  const n=a[0]=='--workers'?+a.splice(0,2)[1]:4;fs.mkdirSync(D+'/build/shots',{recursive:true});const jobs=TL.filter(s=>!a.length||a.includes(s.id)).sort((x,y)=>y.frames-x.frames);
  await Promise.all(Array.from({length:n},async()=>{while(jobs.length){const S=jobs.shift(),p=await page(b),t0=Date.now();
    const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r','24','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-r','24',`${D}/build/shots/${S.id}.mp4`],{stdio:['pipe','inherit','inherit']});
    for(let i=0;i<S.frames;i++){const q=await p.evaluate(([S,t])=>frameAt(S,t,.96),[S,i/24]);if(!ff.stdin.write(Buffer.from(q,'base64')))await new Promise(r=>ff.stdin.once('drain',r))}
    ff.stdin.end();await new Promise(r=>ff.on('close',r));await p.close();console.log(S.id,S.frames,((Date.now()-t0)/S.frames).toFixed(0)+'ms/f')}}));await b.close()})();
