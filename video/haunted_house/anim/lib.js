// Drawing helpers: seeded randomness, easing, ink-outlined shapes, cel lighting, atmosphere.
const W=1920,H=1080,TAU=Math.PI*2,INK='#0d0914';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,k)=>a+(b-a)*k;
const ss=(a,b,x)=>{const k=clamp((x-a)/(b-a));return k*k*(3-2*k)};          // smoothstep
const io=k=>{k=clamp(k);return k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2};
const back=k=>{k=clamp(k);const c=1.7;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const sin=Math.sin,cos=Math.cos,abs=Math.abs;
function rng(seed){let a=seed*7919+13;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const nz=(t,s=0)=>{const f=i=>{const x=sin(i*127.1+s*311.7)*43758.5453;return x-Math.floor(x)};const i=Math.floor(t),k=t-i,u=k*k*(3-2*k);return lerp(f(i),f(i+1),u)*2-1};
function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d',{willReadFrequently:true});x.lineJoin=x.lineCap='round';return x}
const _cache={};const cached=(k,w,h,f)=>_cache[k]||(_cache[k]=(()=>{const c=mk(w,h);f(c,w,h);return c.canvas})());
function rgba(h,a){const n=parseInt(h.slice(1),16);return`rgba(${n>>16},${n>>8&255},${n&255},${a})`}
function mix(a,b,k){const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=p(a),y=p(b);return'#'+x.map((v,i)=>Math.round(lerp(v,y[i],k)).toString(16).padStart(2,'0')).join('')}
function lg(c,x0,y0,x1,y1,...st){const g=c.createLinearGradient(x0,y0,x1,y1);st.forEach((s,i)=>Array.isArray(s)?g.addColorStop(s[0],s[1]):g.addColorStop(i/(st.length-1),s));return g}
function rg(c,x,y,r,...st){const g=c.createRadialGradient(x,y,0,x,y,r);st.forEach((s,i)=>Array.isArray(s)?g.addColorStop(s[0],s[1]):g.addColorStop(i/(st.length-1),s));return g}
function glow(c,x,y,r,col,a=1,mode='lighter'){c.save();c.globalCompositeOperation=mode;c.fillStyle=rg(c,x,y,r,[0,rgba(col,a)],[.35,rgba(col,a*.42)],[.7,rgba(col,a*.1)],[1,rgba(col,0)]);c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
// closed ink shape
function sh(c,f,fill,lw=4.5,ink=INK){c.beginPath();f(c);if(fill){c.fillStyle=fill;c.fill()}if(lw){c.strokeStyle=ink;c.lineWidth=lw;c.stroke()}}
function ln(c,pts,lw=3,col=INK){c.beginPath();c.moveTo(pts[0],pts[1]);if(pts.length==6)c.quadraticCurveTo(pts[2],pts[3],pts[4],pts[5]);else if(pts.length==8)c.bezierCurveTo(...pts.slice(2));else for(let i=2;i<pts.length;i+=2)c.lineTo(pts[i],pts[i+1]);c.strokeStyle=col;c.lineWidth=lw;c.stroke()}
const poly=(...p)=>c=>{c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.closePath()};
const ell=(x,y,a,b=a,r=0)=>c=>{c.ellipse(x,y,Math.max(a,.01),Math.max(b,.01),r,0,TAU)};
function limb(c,pts,w0,w1,fill,ol=4.5){ // tapered 2-segment limb
  const [ax,ay,bx,by,cx,cy]=pts;
  const seg=(x0,y0,r0,x1,y1,r1)=>{const a=Math.atan2(y1-y0,x1-x0)+Math.PI/2,s=sin(a),k=cos(a);c.moveTo(x0+k*r0,y0+s*r0);c.lineTo(x1+k*r1,y1+s*r1);c.arc(x1,y1,r1,a,a-Math.PI,true);c.lineTo(x0-k*r0,y0-s*r0);c.arc(x0,y0,r0,a+Math.PI,a,true)};
  const m=(w0+w1)/2,d=o=>{c.beginPath();seg(ax,ay,w0/2+o,bx,by,m/2+o);c.fill();c.beginPath();seg(bx,by,m/2+o,cx,cy,w1/2+o);c.fill()};
  c.fillStyle=INK;d(ol);c.fillStyle=fill;d(0)}
// ---- cel lighting: draw actor on its own layer, multiply ambience, add shadow side + rim light
const LA=[],layer=i=>LA[i]||(LA[i]=mk(W,H));
function lit(c,draw,L={}){
  const A=layer(0),B=layer(1),C=layer(2);
  for(const x of[A,B,C]){x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-over';x.globalAlpha=1;x.clearRect(0,0,W,H)}
  A.save();A.setTransform(c.getTransform());draw(A);A.restore();
  C.drawImage(A.canvas,0,0);
  const strip=(dx,dy,col)=>{B.globalCompositeOperation='copy';B.drawImage(C.canvas,0,0);B.globalCompositeOperation='source-in';B.fillStyle=col;B.fillRect(0,0,W,H);B.globalCompositeOperation='destination-out';B.drawImage(C.canvas,dx,dy);A.globalCompositeOperation='source-atop';A.drawImage(B.canvas,0,0)};
  A.setTransform(1,0,0,1,0,0);
  if(L.shadow)strip(L.shadow[1],L.shadow[2],L.shadow[0]);
  if(L.amb){A.globalCompositeOperation='multiply';A.fillStyle=typeof L.amb=='function'?L.amb(A):L.amb;A.fillRect(0,0,W,H);A.globalCompositeOperation='destination-in';A.drawImage(C.canvas,0,0)}
  if(L.rim)strip(-L.rim[1],-L.rim[2],L.rim[0]);
  if(L.rim2)strip(-L.rim2[1],-L.rim2[2],L.rim2[0]);
  c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=L.alpha??1;if(L.blur)c.filter=`blur(${L.blur}px)`;c.drawImage(A.canvas,0,0);c.restore()}
// ---- atmosphere
const fogTex=(seed,col)=>cached('fog'+seed+col,2400,700,(c,w,h)=>{const r=rng(seed);for(let i=0;i<150;i++){const x=r()*w,y=h*.25+r()*h*.55,R=70+r()*190,a=.02+r()*.06;for(const o of[-w,0,w]){c.save();c.translate(x+o,y);c.scale(2.1,.55);c.fillStyle=rg(c,0,0,R,rgba(col,a*1.7),rgba(col,a*.6),rgba(col,0));c.fillRect(-R,-R,2*R,2*R);c.restore()}}});
function fog(c,t,y,h,a,col='#9fb8cc',sp=30,seed=1){const T=fogTex(seed,col);c.save();c.globalAlpha=a;const o=((t*sp)%2400+2400)%2400;for(let x=-o;x<W+900;x+=2400)c.drawImage(T,x-300,y,2400,h);c.restore()}
function vignette(c,a=.75,col='#030208'){c.save();c.globalAlpha=a;c.drawImage(cached('vig'+col,480,270,(x,w,h)=>{const g=x.createRadialGradient(w/2,h*.48,h*.38,w/2,h/2,w*.62);g.addColorStop(0,rgba(col,0));g.addColorStop(.6,rgba(col,.45));g.addColorStop(1,rgba(col,1));x.fillStyle=g;x.fillRect(0,0,w,h)}),0,0,W,H);c.restore()}
function motes(c,t,n,col,a=.5,seed=5){const r=rng(seed);c.save();c.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const x=(r()*W+t*(8+r()*18)+40*sin(t*.5+i))%W,y=((r()*H-t*(4+r()*12))%H+H)%H,s=1.5+r()*3.5;c.fillStyle=rgba(col,a*(.4+.6*abs(sin(t*1.3+i*2))));c.beginPath();c.arc(x,y,s,0,TAU);c.fill()}c.restore()}
function flat(c,col,a){c.save();c.setTransform(1,0,0,1,0,0);c.globalAlpha=a;c.fillStyle=col;c.fillRect(0,0,W,H);c.restore()}
function grade(c,col,a,mode='multiply'){c.save();c.setTransform(1,0,0,1,0,0);c.globalCompositeOperation=mode;c.globalAlpha=a;c.fillStyle=col;c.fillRect(0,0,W,H);c.restore()}
// camera: centre (x,y) of world at zoom z; d = parallax depth (1 = subject plane)
function cam(c,K,d,f){c.save();c.translate(W/2,H/2);const z=1+(K.z-1)*(d<1?lerp(.55,1,d):d);c.rotate(K.r||0);c.scale(z,z);c.translate(-(960+(K.x-960)*d),-(540+(K.y-540)*d));f(c);c.restore()}
function shake(K,t,a){return{...K,x:K.x+nz(t*9,1)*a,y:K.y+nz(t*9,2)*a,r:(K.r||0)+nz(t*7,3)*a*.0006}}
function bats(c,t,n,cx,cy,R,s=1,seed=3){const r=rng(seed);for(let i=0;i<n;i++){const p=r()*TAU,sp=.5+r()*.7,rx=R*(.4+r()*.8),ry=R*(.15+r()*.35),a=t*sp+p,x=cx+cos(a)*rx,y=cy+sin(a*1.6+p)*ry,k=s*(.5+r()*.9)*(1+.25*sin(a)),f=sin(t*17+i*2.1);
  c.save();c.translate(x,y);c.rotate(cos(a)*.25);c.scale(k,k);c.fillStyle='#07060d';c.beginPath();c.moveTo(0,-5);for(const q of[1,-1]){c.moveTo(0,-6);c.quadraticCurveTo(q*14,-10-f*18,q*34,-4-f*24);c.quadraticCurveTo(q*28,2-f*10,q*24,6-f*10);c.quadraticCurveTo(q*18,0-f*5,q*13,8-f*3);c.quadraticCurveTo(q*7,3,0,10);c.closePath()}c.fill();c.beginPath();c.ellipse(0,1,5,9,0,0,TAU);c.moveTo(-5,-6);c.lineTo(-4,-14);c.lineTo(0,-8);c.lineTo(4,-14);c.lineTo(5,-6);c.fill();c.restore()}}
