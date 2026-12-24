// Rigged cast. Local units: feet at (0,0), adult-teen height ~470, head radius ~60.
const EX={ // brow raise, brow slant (+ = worried), lid cover, pupil scale, mouth curve (+ = smile), base open, eye size
 neutral:{b:0,a:0,l:.08,p:1,m:.15,o:0,e:1},happy:{b:.3,a:0,l:.1,p:1.05,m:.9,o:0,e:1},cocky:{b:.25,a:-.25,l:.18,p:1,m:.7,o:0,e:1},
 worried:{b:.5,a:.75,l:.02,p:.9,m:-.55,o:0,e:1.06},scared:{b:1,a:1,l:-.05,p:.62,m:-.8,o:.16,e:1.2},shock:{b:1.3,a:.7,l:-.1,p:.45,m:-.3,o:.5,e:1.32},
 brave:{b:-.25,a:-.7,l:.12,p:.95,m:-.15,o:0,e:1},sad:{b:.2,a:1,l:.28,p:1,m:-.8,o:0,e:.98},grim:{b:-.1,a:.35,l:.2,p:.9,m:-.4,o:0,e:.96},relief:{b:.3,a:.6,l:.45,p:1,m:.1,o:.2,e:.95}};
const exmix=(a,b,k)=>{const A=typeof a=='string'?EX[a]:a,B=typeof b=='string'?EX[b]:b,o={};for(const i in A)o[i]=lerp(A[i],B[i],clamp(k));return o};
const CAST={
 rahul:{skin:'#c98a5e',skin2:'#a96a45',hair:'#1f1518',hair2:'#4a3034',top:'#b3262e',top2:'#7f1822',pants:'#2f3d5c',shoe:'#e8e2d4',b:1,h:1,iris:'#5a3015'},
 aman:{skin:'#d9a273',skin2:'#b67c52',hair:'#33211b',hair2:'#6a4632',top:'#1f7f84',top2:'#13575d',pants:'#5a4a3c',shoe:'#6b3b22',b:.9,h:1.07,iris:'#4a2c18'},
 sameer:{skin:'#bf7f55',skin2:'#9b5f3d',hair:'#1a1214',hair2:'#443036',top:'#e0a02c',top2:'#a96f16',pants:'#4c5a3a',shoe:'#c8472f',b:1.32,h:.93,iris:'#4d2a14'},
 baba:{skin:'#a86f49',skin2:'#7f4e31',hair:'#e6e2da',hair2:'#ffffff',top:'#cfc4a8',top2:'#9c8f72',pants:'#e2d9c2',shoe:'#5b3a22',b:.95,h:.98,iris:'#54402e'},
 kaki:{skin:'#b57a52',skin2:'#8d5838',hair:'#8f8a88',hair2:'#c9c4c0',top:'#6b2747',top2:'#471830',pants:'#6b2747',shoe:'#5b3a22',b:.95,h:.92,iris:'#4a3020'}};
function spike(c,p){c.moveTo(p[0],p[1]);let x=p[0],y=p[1];for(let i=2;i<p.length;i+=4){const[a,b,d,e]=p.slice(i,i+4),mx=(x+d)/2,my=(y+e)/2,tx=lerp(mx,a,.74),ty=lerp(my,b,.74);c.quadraticCurveTo(lerp(x,tx,.35)+(tx-mx)*.22,lerp(y,ty,.35)+(ty-my)*.22,tx,ty);c.quadraticCurveTo(lerp(tx,d,.5)+(tx-mx)*.1,lerp(ty,e,.5)+(ty-my)*.1,d,e);x=d;y=e}c.closePath()}
function face(c,who,P,M){ // features; M = [open,wide,round,teeth]
  const C=CAST[who],e=P.ex,y=P.yaw,fy=(P.pitch||0)*12,fx=y*20,sq=o=>fx+o*(o*y>0?1-.38*abs(y):1+.03*abs(y));
  const old=who=='baba'||who=='kaki';
  // blush, sockets
  c.fillStyle=rgba('#d4523a',.16);for(const s of[-1,1]){c.beginPath();c.ellipse(sq(s*34),24+fy,12,8,0,0,TAU);c.fill()}
  for(const s of[-1,1]){const x=sq(s*23.5),k=s*y>0?1-.3*abs(y):1,ew=15.5*k*(1+(e.e-1)*.6),eh=17.5*e.e,ey=2+fy;
    c.fillStyle=rgba(C.skin2,.45);c.beginPath();c.ellipse(x,ey-3,ew+5,eh+4,0,0,TAU);c.fill();
    c.save();c.beginPath();c.ellipse(x,ey,ew,eh,0,0,TAU);c.fillStyle='#f7f3ea';c.fill();c.clip();
    c.fillStyle='rgba(60,50,90,.28)';c.beginPath();c.ellipse(x,ey-eh*1.05,ew*1.3,eh*.75,0,0,TAU);c.fill();
    const lx=x+(P.look[0]+y*.35)*6.5*k,ly=ey+P.look[1]*7+1,ir=9.2*Math.sqrt(e.p)*k**.5;
    if(P.dead){c.fillStyle='#050308';c.beginPath();c.ellipse(x,ey,ew,eh,0,0,TAU);c.fill();c.globalAlpha=.9;c.fillStyle='#fff';c.beginPath();c.arc(x,ey+1,1.7,0,TAU);c.fill();c.globalAlpha=1}
    else{c.fillStyle=C.iris;c.beginPath();c.ellipse(lx,ly,ir*.94,ir*1.08,0,0,TAU);c.fill();c.strokeStyle='#1c0e08';c.lineWidth=2;c.stroke();c.fillStyle=rgba('#d08a4c',.5);c.beginPath();c.ellipse(lx,ly+ir*.45,ir*.6,ir*.4,0,0,TAU);c.fill();
    c.fillStyle='#0a0506';c.beginPath();c.arc(lx,ly,4.9*e.p,0,TAU);c.fill();c.fillStyle='#fff';c.beginPath();c.arc(lx-3,ly-4,2.9,0,TAU);c.arc(lx+3.4,ly+3.4,1.4,0,TAU);c.fill()}
    const cov=clamp(e.l+(1-e.l)*P.blink,-.1,1);if(cov>0){c.fillStyle=mix(C.skin,C.skin2,.4);c.beginPath();const yy=ey-eh+cov*eh*1.75;c.moveTo(x-ew-3,ey-eh-4);c.lineTo(x+ew+3,ey-eh-4);c.lineTo(x+ew+3,yy-2-s*e.a*2);c.quadraticCurveTo(x,yy+5,x-ew-3,yy-2+s*e.a*2);c.fill();ln(c,[x-ew-3,yy-2+s*e.a*2,x,yy+5,x+ew+3,yy-2-s*e.a*2],3.4)}
    c.restore();
    c.lineCap='round';c.strokeStyle=INK;c.lineWidth=3.6;c.beginPath();c.ellipse(x,ey,ew,eh,0,Math.PI*1.08,Math.PI*1.92);c.stroke();c.lineWidth=1.8;c.strokeStyle=rgba(INK,.75);c.beginPath();c.ellipse(x,ey,ew,eh,0,Math.PI*.2,Math.PI*.8);c.stroke();
    if(old){ln(c,[x-10*k,ey+eh+5,x,ey+eh+9,x+11*k,ey+eh+4],1.8,rgba(C.skin2,.95));ln(c,[x+s*(ew+4),ey+2,x+s*(ew+10),ey-1],1.6,rgba(C.skin2,.95));ln(c,[x+s*(ew+4),ey+6,x+s*(ew+10),ey+8],1.6,rgba(C.skin2,.95))}
    // brow
    const by=-22+fy-e.b*7,sl=e.a*6,bw=17*k;c.strokeStyle=who=='baba'?'#e6e2da':who=='kaki'?'#6e6664':C.hair;c.lineWidth=who=='baba'?8:who=='kaki'?4:7;c.beginPath();c.moveTo(x-s*bw*.8,by-sl+(e.a<0?-e.a*-2:0));c.quadraticCurveTo(x+s*2,by-6-e.b,x+s*bw,by+sl*.7+2);c.stroke()}
  if(e.b>.8)for(const q of[0,1])ln(c,[sq(-14),-38+fy-q*6,fx,-41+fy-q*6,sq(14),-38+fy-q*6],1.6,rgba(C.skin2,.7));
  if(old){for(const q of[0,1,2])ln(c,[sq(-22),-34+fy-q*6,fx,-37+fy-q*6,sq(22),-34+fy-q*6],1.6,rgba(C.skin2,.8))}
  // nose
  const nx=fx+y*9;c.fillStyle=rgba(C.skin2,.5);c.beginPath();c.moveTo(nx-2,8+fy);c.lineTo(nx+9,25+fy);c.lineTo(nx-7,25+fy);c.fill();ln(c,[nx+(y<0?6:-6),23+fy,nx,29+fy,nx+(y<0?-7:7),22+fy],3,mix(C.skin2,INK,.55));
  // mouth
  const op=clamp(Math.max(M[0],e.o)),wd=M[1],rd=M[2],hw=(14+6.5*wd-6.5*rd+abs(e.m)*2.5)*(1-.18*abs(y)),mx=fx+y*4,my=40+fy,hh=op*21,cu=e.m*6*(1-op*.6);
  if(op<.07){ln(c,[mx-hw,my-cu*.6,mx,my+cu,mx+hw,my-cu*.6],3.6);ln(c,[mx-6,my+9,mx,my+11,mx+6,my+9],1.8,rgba(C.skin2,.8))}
  else{const p=c=>{c.moveTo(mx-hw,my-cu*.6);c.quadraticCurveTo(mx,my-hh*.55+cu*.3-2,mx+hw,my-cu*.6);c.bezierCurveTo(mx+hw*.95,my+hh*.75+2,mx+hw*.45,my+hh+2,mx,my+hh+2);c.bezierCurveTo(mx-hw*.45,my+hh+2,mx-hw*.95,my+hh*.75+2,mx-hw,my-cu*.6);c.closePath()};
    sh(c,p,'#3a0a12',0);c.save();c.beginPath();p(c);c.clip();c.fillStyle='#c4485a';c.beginPath();c.ellipse(mx,my+hh+3,hw*.75,hh*.55,0,0,TAU);c.fill();c.fillStyle='#f6f0e4';const th=Math.min(6,2+hh*.28);c.beginPath();c.moveTo(mx-hw,my-hh);c.lineTo(mx+hw,my-hh);c.lineTo(mx+hw,my-hh*.2+th*.6);c.quadraticCurveTo(mx,my-hh*.28+th,mx-hw,my-hh*.2+th*.6);c.fill();if(M[3]>.45){c.beginPath();c.ellipse(mx,my+hh+3,hw*.8,hh*.34+1,0,0,TAU);c.fill()}c.restore();sh(c,p,null,3.4);ln(c,[mx-6,my+hh+9,mx,my+hh+11,mx+6,my+hh+9],1.8,rgba(C.skin2,.8))}
  if(P.sweat)for(const[a,b,q]of[[-48,-26,0],[50,-12,.45],[-42,18,.75]]){const k=(P.t*.6+q)%1,x=a*(1-.2*abs(y))+fx*.5,yy=b+k*22;c.globalAlpha=(1-k)*P.sweat;sh(c,c=>{c.moveTo(x,yy-8);c.quadraticCurveTo(x+7,yy+3,x,yy+6);c.quadraticCurveTo(x-7,yy+3,x,yy-8)},'#cfeaff',1.6,'#4d7a99');c.globalAlpha=1}
}
function tuft(c,p){c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=4)c.quadraticCurveTo(p[i],p[i+1],p[i+2],p[i+3]);c.closePath()}
function head(c,who,P,M){
  const C=CAST[who],y=P.yaw,j=Math.max(M[0],P.ex.o)*6,cx=y*7;
  const skull=c=>{c.moveTo(-54,-16);c.bezierCurveTo(-56,-62,56,-62,54,-16);c.bezierCurveTo(56,14,cx+40,38+j*.6,cx+(who=='sameer'?28:19),55+j);c.quadraticCurveTo(cx,64+j,cx-(who=='sameer'?28:19),55+j);c.bezierCurveTo(cx-40,38+j*.6,-56,14,-54,-16)};
  const ear=s=>{const x=s*55-y*14*(s*y<0?-1:1)*(s*y<0?1:.2);const xx=s*y<0?s*(55-abs(y)*16):s*(53-abs(y)*10);sh(c,ell(xx,6,10,15,s*.15),C.skin);ln(c,[xx-s*2,-2,xx+s*5,5,xx-s*1,12],2,C.skin2)};
  const wv=sin(P.t*2.1)*2+(P.hairv||0);
  // back hair
  if(who=='kaki'&&!P.back)sh(c,c=>{c.moveTo(-60,40);c.bezierCurveTo(-84,-40,-50,-84,2,-82);c.bezierCurveTo(56,-82,84,-40,62,42);c.lineTo(74,96);c.lineTo(-74,96);c.closePath()},C.top);
  if(who=='rahul')sh(c,ell(0,-14,59,50),C.hair,0);
  if(P.back){sh(c,skull,C.skin);
    if(who=='baba'||who=='kaki'){turban(c,who,0,P);return}
    if(who=='sameer'){sh(c,curls(0,1),C.hair);return}
    ear(-1);ear(1);sh(c,c=>(who=='rahul'?spike:tuft)(c,[-58,8,-70,-40,-46,-58,-34,-80,-14,-72,8,-90,18,-72,48,-74,50,-50,70,-30,58,8,52,22,46,14,40,38,30,30,18,46,8,34,-8,48,-20,34,-34,40,-44,18,-52,24,-58,8]),C.hair);for(const x of[-30,-8,14,34])ln(c,[x,-50,x*1.15,-20,x*.9,12],2.4,C.hair2);return}
  if(abs(y)<.8||y<0)ear(1);if(abs(y)<.8||y>0)ear(-1);
  sh(c,skull,C.skin);
  c.save();c.beginPath();skull(c);c.clip();c.fillStyle=rgba(C.skin2,.55);c.beginPath();c.ellipse(cx,66+j,34,12,0,0,TAU);c.fill();c.fillStyle=rgba(C.skin2,.5);c.beginPath();c.ellipse(y*10,-52,64,24,0,0,TAU);c.fill();c.restore();
  if(who=='baba')beard(c,P,M,j,cx,1);
  face(c,who,P,M);
  const h=y*9;
  if(who=='rahul'){sh(c,c=>spike(c,[-57,10,-74,-26,-60,-46,-66,-66,-40,-66,-34,-92,-8,-78,14,-102,24,-78,56,-84,48,-56,74,-44,57,8,52,-6,49,-18,44+h*.4,-26,38+h,-22,30+h,-44,14+h,-20+wv,6+h,-40,-6+h,-23+wv,-18+h,-42,-28+h,-20,-38,-34,-46,-14,-52,-8,-57,10]),C.hair);for(const[a,b,d,e]of[[-40,-50,-12,-62],[-6,-60,24,-64],[30,-52,48,-42]])ln(c,[a,b,(a+d)/2,Math.min(b,e)-8,d,e],3.2,C.hair2);ln(c,[-30+h,-34,-20+h,-50,-4+h,-56],2.6,C.hair2)}
  if(who=='aman'){sh(c,c=>tuft(c,[-56,6,-68,-34,-44,-58,-16,-82,18,-74,62,-66,57,6,51,-8,50,-24,30+h,-22,6+h,-46,-20+h,-26,-42+h*.5,-28,-50,-16,-56,6]),C.hair);ln(c,[6+h,-46,-2+h,-62,-12,-68],3,INK);for(const q of[0,1,2])ln(c,[14+q*10+h,-44+q*3,32+q*6,-56+q*6,46+q*3,-38+q*9],2.6,C.hair2);ln(c,[-14+h,-42,-34,-50,-46,-26],2.6,C.hair2);
    // glasses
    const f=y*20,fy=(P.pitch||0)*12;for(const s of[-1,1]){const k=s*y>0?1-.32*abs(y):1,x=f+s*23.5*(s*y>0?1-.38*abs(y):1);c.beginPath();c.roundRect(x-20*k,-17+fy,40*k,38,13);c.fillStyle='rgba(190,225,255,.13)';c.fill();c.strokeStyle='#15101c';c.lineWidth=5;c.stroke();c.save();c.clip();c.fillStyle=`rgba(255,255,255,${P.glint??.22})`;c.beginPath();c.moveTo(x-14*k,-20+fy);c.lineTo(x-3*k,-20+fy);c.lineTo(x-16*k,24+fy);c.lineTo(x-27*k,24+fy);c.fill();c.restore()}
    ln(c,[f-4,0+fy,f,-4+fy,f+4,0+fy],4.5,'#15101c');if(y<.75)ln(c,[f+42*(y>0?1-.45*y:1),-2+fy,54,0],4.5,'#15101c');if(y>-.75)ln(c,[f-42*(y<0?1+.45*y:1),-2+fy,-54,0],4.5,'#15101c')}
  if(who=='sameer'){sh(c,curls(h,0),C.hair);for(const[a,b]of[[-34,-56],[-8,-68],[22,-66],[42,-48],[-14,-46],[14+h,-42]]){c.strokeStyle=C.hair2;c.lineWidth=2.6;c.beginPath();c.arc(a,b,7,Math.PI*.9,Math.PI*1.9);c.stroke()}}
  if(who=='baba'||who=='kaki')turban(c,who,1,P)}
function curls(h,bk){return c=>{const p=[];for(let i=0;i<=11;i++){const a=Math.PI*(1.04-i*1.08/11+0)+Math.PI;p.push([cos(-a+Math.PI)*-1,0])}
  // bumps around skull then a wavy hairline
  const B=[[-58,4],[-68,-20],[-60,-44],[-42,-62],[-18,-74],[8,-78],[34,-68],[54,-50],[66,-26],[58,4]];c.moveTo(-54,8);for(let i=0;i<B.length-1;i++){const[a,b]=B[i],[d,e]=B[i+1],mx=(a+d)/2,my=(b+e)/2,L=Math.hypot(mx,my+10)||1;c.quadraticCurveTo(mx+mx/L*20,my+(my+10)/L*20,d,e)}
  const F=bk?[[52,24],[36,40],[14,44],[-10,44],[-34,40],[-52,24],[-58,4]]:[[50,-8],[42+h*.5,-26],[24+h,-30],[6+h,-28],[-12+h,-32],[-30+h,-27],[-44+h*.5,-22],[-52,-6],[-58,4]];let q=[58,4];for(const f of F){c.quadraticCurveTo((q[0]+f[0])/2,(q[1]+f[1])/2+(bk?10:9),f[0],f[1]);q=f}c.closePath()}}
function beard(c,P,M,j,cx,f){const o=j*1.6;sh(c,c=>tuft(c,[-52,8,-58,40,-40,58,-34,84,-20,80+o,-10,112,cx,104+o,14,112,22,80+o,38,84,42,56,58,40,52,8,46,22,34+cx,26,18+cx,24,cx*2,27,-18+cx,24,-34+cx,26,-46,22,-52,8]),'#e6e2da');for(const x of[-26,-12,4,18,30])ln(c,[x+cx,58,x*.9+cx,74,x*.6+cx,88+o],2,'#b4aea6')}
function turban(c,who,front,P){
  if(who=='baba'){sh(c,c=>{c.moveTo(-60,-14);c.bezierCurveTo(-82,-60,-44,-104,4,-102);c.bezierCurveTo(56,-102,82,-58,60,-14);c.quadraticCurveTo(P.yaw*10,-40+(front?0:30),-60,-14)},'#b5482a');for(const[a,b,d,e,f,g]of[[-60,-22,-20,-74,40,-92],[-52,-16,0,-58,62,-66],[-66,-44,-40,-84,0,-100],[-30,-28,20,-44,66,-40]])ln(c,[a,b,d,e,f,g],3,'#6e2413');
    if(front){const y=P.yaw,x=y*24,o=0;sh(c,c=>tuft(c,[x,29,x+14,24,x+34,40,x+20,42,x,37,x-20,42,x-34,40,x-14,24,x,29]),'#f2eee6',3)}}
  else if(front){sh(c,c=>{c.moveTo(-60,44);c.bezierCurveTo(-86,-40,-48,-86,2,-84);c.bezierCurveTo(54,-84,86,-40,62,44);c.bezierCurveTo(54,20,60,-20,40+P.yaw*10,-38);c.quadraticCurveTo(P.yaw*14,-54,-38+P.yaw*10,-38);c.bezierCurveTo(-60,-20,-52,20,-60,44)},CAST.kaki.top);ln(c,[-52,30,-62,-30,-32+P.yaw*10,-46],4,'#d9a441');ln(c,[-32+P.yaw*10,-46,P.yaw*14,-60,34+P.yaw*10,-46],4,'#d9a441');ln(c,[34+P.yaw*10,-46,64,-30,55,30],4,'#d9a441');
    const x=P.yaw*20;c.fillStyle='#c3162a';c.beginPath();c.arc(x,-24+(P.pitch||0)*12,4.5,0,TAU);c.fill();ln(c,[x+P.yaw*9+7,26,x+P.yaw*9+10,30],3,'#ffd76a')}
  else sh(c,ell(0,-8,64,72),CAST.kaki.top)}
function hand(c,x,y,a,C,grip){c.save();c.translate(x,y);c.rotate(-a);sh(c,c=>{c.moveTo(-9,-4);c.bezierCurveTo(-13,8,-11,22,-3,25);c.bezierCurveTo(6,27,11,18,10,-4)},C.skin,4);if(!grip){ln(c,[-3,14,-3,24],2,C.skin2);ln(c,[3,14,3,24],2,C.skin2)}sh(c,c=>{c.moveTo(8,0);c.quadraticCurveTo(17,6,13,15);c.quadraticCurveTo(8,16,6,8)},C.skin,3.4);c.restore()}
// P: x,y,s,flip,yaw,pitch,tilt,side(0 front..1 profile),back,lean,ex,m,blink,look,aL/aR=[shoulder,elbow],legs={mode,ph,amp},holdL/holdR(c),t
function body(c,who,P){
  P={yaw:0,pitch:0,tilt:0,side:0,lean:0,look:[0,0],aL:[-.12,-.12],aR:[.12,.12],legs:{mode:'stand'},t:0,ex:'neutral',m:[0,0,0,0],...P};
  if(typeof P.ex=='string')P.ex=EX[P.ex];
  const C=CAST[who],b=C.b,sd=P.side,t=P.t,seed=who.length*1.7+who.charCodeAt(0);
  const bp=(t+seed)%3.4,bl2=bp<.16?sin(bp/.16*Math.PI):0;P.blink=P.blink??bl2;
  const br=sin(t*2.2+seed)*(P.pant?5:1.6)*(P.pant?sin(t*9)*.6+.6:1);
  c.save();c.translate(P.x||0,P.y||0);const s=P.s||1;c.scale(s*(P.flip?-1:1),s);c.scale(1,C.h);
  const L=P.legs,robe=who=='baba'||who=='kaki';
  const hw=lerp(19,5,sd)*b,hipY=-178,th=86,sn=86;let feet=[],lift=0,legsP=[];
  for(const q of[-1,1]){const p=(L.ph||0)+(q>0?Math.PI:0),A=L.amp??1;let a1=q*.05*(1-sd),a2=0,k=1;
    if(L.mode=='walk'){if(sd>.4){a1=sin(p)*.5*A;a2=-Math.max(0,sin(p+1.9))*.95*A}else k=1-Math.max(0,sin(p))*.2*A}
    if(L.mode=='run'){if(sd>.4){a1=sin(p)*.95*A+.18;a2=-(Math.max(0,sin(p+2.2))*1.7+.25)*A}else k=1-Math.max(0,sin(p))*.44*A}
    if(L.mode=='sit'){a1=2.05+q*.1;a2=-1.85-q*.16}
    if(L.mode=='kneel'){a1=q>0?1.45:.1;a2=q>0?-1.5:-1.6}
    const x0=q*hw,kx=x0+sin(a1)*th*k+(sd<.4?q*(1-k)*22:0),ky=hipY+cos(a1)*th*k,fx=kx+sin(a1+a2)*sn*k-(sd<.4?q*(1-k)*14:0),fy=ky+cos(a1+a2)*sn*k;legsP.push([x0,hipY,kx,ky,fx,fy,a1+a2,q,k])}
  lift=-6-Math.max(...legsP.map(l=>l[5]));if(robe)lift=-9;if(L.mode=='run')lift-=abs(cos(L.ph||0))*16*(L.amp??1);if(L.mode=='walk')lift-=abs(cos(L.ph||0))*3;
  c.translate(0,lift);
  const leg=l=>{const[x0,y0,kx,ky,fx,fy,an,q]=l;limb(c,[x0,y0,kx,ky,fx,fy],38*Math.sqrt(b),25*Math.sqrt(b),l[7]<0&&sd>.4?mix(C.pants,INK,.35):C.pants);
    c.save();c.translate(fx,fy);c.rotate(sd>.4?-an*.75:0);if(sd>.4)sh(c,c=>{c.moveTo(-14,-8);c.lineTo(13,-8);c.bezierCurveTo(20,0,40,2,40,14);c.lineTo(-15,14);c.closePath()},C.shoe);else sh(c,c=>{c.moveTo(-14,-9);c.lineTo(14,-9);c.bezierCurveTo(24,6,q>0?28:18,16,16,17);c.lineTo(-16,17);c.bezierCurveTo(q>0?-18:-28,16,-24,6,-14,-9)},C.shoe);ln(c,sd>.4?[-14,9,38,9]:[-19,11,19,11],3,mix(C.shoe,INK,.5));c.restore()};
  c.save();
  if(robe)for(const q of[-1,1])sh(c,ell(q*24+4,-2,24,12),C.shoe);
  if(!robe){leg(legsP[0]);leg(legsP[1])}
  c.translate(0,hipY);c.rotate(P.lean);c.translate(0,-hipY);
  const sw=lerp(47,26,sd)*b,shY=-300-br*.4;
  const arm=(q,A,hold)=>{const x0=q*sw*.92,a=A[0],e=A[1],x1=x0+sin(a)*58,y1=shY+12+cos(a)*58,x2=x1+sin(a+e)*56,y2=y1+cos(a+e)*56;const shade=(q<0&&sd>.4)||P.back&&0;const col=shade?mix(C.top,INK,.35):C.top;
    hand(c,x2,y2,a+e,C,hold);limb(c,[x0,shY+12,x1,y1,x2,y2],34*Math.sqrt(b),25*Math.sqrt(b),col);
    c.save();c.translate(x2,y2);c.rotate(-(a+e));sh(c,c=>c.roundRect(-14*Math.sqrt(b),-9,28*Math.sqrt(b),11,4),C.top2,3.5);if(hold){c.translate(0,14);hold(c,a+e)}c.restore();ln(c,[x1-6,y1-8,x1+2,y1-3,x1+7,y1-8],2.2,C.top2)};
  const far=sd>.4?-1:0;
  if(P.back||sd>.4||P.armsBehind){arm(-1,P.aL,P.holdL);if(P.back||P.armsBehind)arm(1,P.aR,P.holdR)}
  // backpack behind
  if(who!='sameer'&&!robe&&!P.back)sh(c,c=>c.roundRect(-sw*.95-(sd>.4?22:0),shY+4,sw*1.9-(sd>.4?14:0),96,20),who=='rahul'?'#3d4a2c':'#6a4326');
  // torso
  const wy=robe?-20:-172,ww=robe?62:lerp(41,30,sd)*b;
  sh(c,c=>{c.moveTo(-15,shY-12);c.bezierCurveTo(-30,shY-8,-sw*.9,shY-8,-sw,shY+14);c.bezierCurveTo(-sw-2-(b>1.2?14:0),shY+60,-ww-(b>1.2?12:0),-220,-ww,wy);c.quadraticCurveTo(0,wy+14,ww,wy);c.bezierCurveTo(ww+(b>1.2?12:0)+(sd>.4&&b>1.2?10:0),-220,sw+2+(b>1.2?14:0),shY+60,sw,shY+14);c.bezierCurveTo(sw*.9,shY-8,30,shY-8,15,shY-12);c.closePath()},C.top);
  const o=sd*16;
  if(P.back){if(who=='rahul'||who=='aman'){sh(c,c=>c.roundRect(-34*b,shY+2,68*b,108,20),who=='rahul'?'#56683c':'#8a5a34');sh(c,c=>c.roundRect(-24*b,shY+56,48*b,42,9),who=='rahul'?'#46552f':'#6f4526',3.4);ln(c,[-34*b,shY+38,0,shY+48,34*b,shY+38],3)}else ln(c,[0,shY+20,2,-240,0,-185],2.4,C.top2)}
  else if(who=='rahul'){sh(c,c=>{c.moveTo(o-14,shY-10);c.lineTo(o+14,shY-10);c.lineTo(o+13,wy+5);c.lineTo(o-13,wy+5);c.closePath()},'#ece6d8',3.4);ln(c,[o-14,shY-10,o-13,wy+5],5,C.top2);ln(c,[o+14,shY-10,o+13,wy+5],5,C.top2);sh(c,c=>{c.moveTo(-34,shY-6);c.quadraticCurveTo(o,shY+26,34,shY-6);c.quadraticCurveTo(30,shY-24,0,shY-22);c.quadraticCurveTo(-30,shY-24,-34,shY-6)},C.top2);ln(c,[-10+o,shY+8,-11+o,shY+34],2.6,'#ece6d8');ln(c,[10+o,shY+8,11+o,shY+34],2.6,'#ece6d8');for(const q of[-1,1]){ln(c,[q*(sw-14)+o*.4,shY-2,q*(sw-12)+o*.4,shY+50,q*(sw-9),shY+98],9,INK);ln(c,[q*(sw-14)+o*.4,shY-2,q*(sw-12)+o*.4,shY+50,q*(sw-9),shY+98],5,'#56683c')}ln(c,[-34,-198,-20,-204],3,C.top2);ln(c,[34,-198,20,-204],3,C.top2)}
  else if(who=='aman'){sh(c,c=>{c.moveTo(-20,shY-14);c.lineTo(o,shY+20);c.lineTo(20,shY-14);c.lineTo(28,shY+4);c.lineTo(o+5,shY+30);c.lineTo(o,shY+20);c.lineTo(o-5,shY+30);c.lineTo(-28,shY+4);c.closePath()},'#ece6d8',3.4);for(const q of[0,1]){ln(c,[-sw+3,shY+64+q*12,0,shY+72+q*12,sw-3,shY+64+q*12],4,q?'#d8b25a':C.top2)}for(let x=-30;x<=30;x+=10)ln(c,[x*b,wy-6,x*b,wy+4],2,C.top2);ln(c,[sw-10,shY-2,0,-235,-ww+4,-192],10,INK);ln(c,[sw-10,shY-2,0,-235,-ww+4,-192],6,'#8a5a34')}
  else if(who=='sameer'){sh(c,c=>{c.moveTo(-32,shY-6);c.quadraticCurveTo(o,shY+22,32,shY-6);c.quadraticCurveTo(24,shY-22,0,shY-20);c.quadraticCurveTo(-24,shY-22,-32,shY-6)},C.top2);sh(c,c=>{c.moveTo(o-34,-222);c.lineTo(o+34,-222);c.lineTo(o+42,-184);c.lineTo(o-42,-184);c.closePath()},C.top2,3.4);sh(c,c=>{for(let i=0;i<10;i++){const a=i*Math.PI/5-Math.PI/2,r=i%2?8:18;c[i?'lineTo':'moveTo'](o+cos(a)*r,-252+sin(a)*r)}c.closePath()},'#f7efdb',3);ln(c,[-ww-5,-200,-ww+8,-206],2.4,C.top2);ln(c,[ww+5,-200,ww-8,-206],2.4,C.top2)}
  else if(who=='baba'){ln(c,[o,shY,o,-190],3,C.top2);for(const y of[-280,-262,-244]){c.fillStyle='#7b6a4a';c.beginPath();c.arc(o,y,3,0,TAU);c.fill()}for(const x of[-34,-12,16,38])ln(c,[x*.7,-170,x,-110,x*1.2,-46],2.6,C.top2);sh(c,c=>{c.moveTo(-sw-6,shY+10);c.quadraticCurveTo(-20,shY-30,24,shY-14);c.lineTo(sw+4,shY+14);c.bezierCurveTo(20,shY+40,-10,-220,-26,-120);c.lineTo(-58,-124);c.bezierCurveTo(-54,-200,-60,-260,-sw-6,shY+10)},'#6a4a36');ln(c,[-46,-140,-40,-210,-14,-262],2.6,'#4a3022');ln(c,[-56,-134,-28,-130],4,'#d9a441')}
  else if(who=='kaki'){sh(c,c=>{c.moveTo(-sw-4,shY+6);c.quadraticCurveTo(0,shY-34,sw+4,shY+6);c.bezierCurveTo(30,shY+70,0,-190,-46,-110);c.lineTo(-60,-120);c.bezierCurveTo(-56,-200,-58,-260,-sw-4,shY+6)},'#8a3560');ln(c,[sw,shY+14,16,-215,-46,-112],4,'#d9a441');for(const x of[-30,-8,16,38])ln(c,[x*.7,-170,x,-110,x*1.2,-46],2.6,C.top2);ln(c,[-ww+3,wy-8,0,wy+6,ww-3,wy-8],5,'#d9a441')}
  // neck + head
  c.save();c.translate(o*.6,shY-14);if(!robe)limb(c,[0,6,0,-6,0,-18],34,32,C.skin2);
  c.translate(0,-70);c.translate(0,50);c.rotate(P.tilt);c.translate(0,-50);c.translate(0,-br*.3);if(P.tremble)c.translate(nz(t*26,seed)*P.tremble,nz(t*26,seed+9)*P.tremble);
  head(c,who,{...P,t},P.m);c.restore();
  if(!P.back&&!P.armsBehind){if(sd<=.4)arm(-1,P.aL,P.holdL);arm(1,P.aR,P.holdR)}
  c.restore();c.restore()}
const actor=(c,who,P,L)=>lit(c,A=>body(A,who,P),L);
// ---- the girl. th = rotation: PI = facing away, 0 = facing camera
function girl(c,P){const{t=0,th=0,x=0,y=0,s=1}=P,sw=sin(t*1.3)*4,F=cos(th),fx=sin(th)*46;c.save();c.translate(x,y);c.scale(s,s);
  const D='#dfe3ea',D2='#9fa8ba',S='#c7ced6',HR='#0c0a12';
  for(const q of[-1,1]){limb(c,[q*14,-90,q*13,-45,q*12,-8],16,11,S,4);sh(c,ell(q*14,-3,11,7),S,4)}
  const hang=c=>{c.moveTo(-16,-262);c.bezierCurveTo(-36,-250,-34,-200,-34,-170);c.bezierCurveTo(-46,-130,-62,-90,-68+sw,-52);for(let i=0;i<9;i++){const a=-68+sw+i*15.5;c.lineTo(a+6,-52+(i%2?4:20)+sin(t*2+i)*3);c.lineTo(a+15.5,-54+(i%3)*4)}c.bezierCurveTo(62,-90,46,-130,34,-170);c.bezierCurveTo(34,-200,36,-250,16,-262);c.closePath()};
  const aa=P.reach||0;for(const q of[-1,1]){const X=q*30,x1=X+q*(12+aa*34),y1=-205-aa*40,x2=x1+q*(4+aa*26),y2=y1+48-aa*104;limb(c,[X,-246,x1,y1,x2,y2],13,9,S,4);for(const k of[-1,0,1])ln(c,[x2,y2,x2+k*4,y2+(aa>.5?-14:14)],4.5,INK),ln(c,[x2,y2,x2+k*4,y2+(aa>.5?-13:13)],2.6,S);sh(c,c=>{c.moveTo(X-q*10,-256);c.quadraticCurveTo(X+q*14,-262,X+q*16,-222);c.lineTo(X-q*6,-218);c.closePath()},D,4)}
  sh(c,hang,D);for(const k of[-34,-14,8,30])ln(c,[k*.5,-168,k*.9,-120,k*1.4+sw,-62],2.6,D2);ln(c,[-34,-172,0,-160,34,-172],7,'#5d1f2c');sh(c,c=>{c.moveTo(-22,-256);c.quadraticCurveTo(0,-240,22,-256);c.lineTo(26,-246);c.quadraticCurveTo(0,-224,-26,-246);c.closePath()},'#f2f4f8',3);
  c.save();c.globalAlpha=.55;c.fillStyle='#4a3038';for(const[a,b,r]of[[-30,-80,9],[22,-110,6],[40,-70,8],[-8,-130,5]]){c.beginPath();c.ellipse(a,b,r,r*.7,a,0,TAU);c.fill()}c.restore();
  c.save();c.translate(0,-312);c.rotate((P.tilt||0));
  // hair mass
  sh(c,c=>{c.moveTo(-50,-10);c.bezierCurveTo(-56,-66,56,-66,50,-10);c.bezierCurveTo(56,50,58+sw,100,44+sw,138);c.lineTo(34+sw,120);c.lineTo(24+sw,146);c.lineTo(8,124);c.lineTo(-10,148);c.lineTo(-22+sw,122);c.lineTo(-38+sw,142);c.bezierCurveTo(-60,90,-54,50,-50,-10)},HR);
  if(F>0){ // face visible
    c.save();c.beginPath();c.ellipse(fx*.75,2,36*Math.max(.12,F)+4,46,0,0,TAU);c.fillStyle='#d3dae0';c.fill();c.lineWidth=4;c.strokeStyle=INK;c.stroke();c.clip();
    c.fillStyle='rgba(70,80,120,.35)';c.beginPath();c.ellipse(fx*.75,38,40,18,0,0,TAU);c.fill();
    for(const q of[-1,1]){const X=fx*.9+q*16*F;c.fillStyle=rg(c,X,0,20,[0,'rgba(20,6,20,1)'],[.6,'rgba(40,14,40,.85)'],[1,'rgba(60,30,60,0)']);c.fillRect(X-20,-20,40,42);c.fillStyle='#020104';c.beginPath();c.ellipse(X,1,10*F+1,12.5,0,0,TAU);c.fill();c.fillStyle=P.eye||'#fff';c.beginPath();c.arc(X,2,2.6+(P.glare||0)*2,0,TAU);c.fill();
      ln(c,[X-2,13,X+1,24,X-1,34+sin(t)*1],2,'rgba(20,8,20,.75)')}
    const sm=P.smile||0,mx=fx*.9;c.beginPath();c.moveTo(mx-(8+sm*13)*F,25-sm*7);c.quadraticCurveTo(mx,27+sm*(P.open?26:9),mx+(8+sm*13)*F,25-sm*7);if(P.open){c.quadraticCurveTo(mx,27,mx-(8+sm*13)*F,25-sm*7);c.fillStyle='#14040a';c.fill()}c.strokeStyle='#1a0812';c.lineWidth=3;c.stroke();
    if(P.m){c.fillStyle='#14040a';c.beginPath();c.ellipse(mx,29,(7+4*P.m[1])*F,1+P.m[0]*9,0,0,TAU);c.fill()}
    c.restore();
    // curtains
    const g=20*F;sh(c,c=>{c.moveTo(2,-52);c.bezierCurveTo(-60,-52,-54,20,-48,60);c.quadraticCurveTo(-40,70,-30,60);c.bezierCurveTo(fx-30*F-14,20,fx-g,-20,fx*.5+4,-46);c.closePath()},HR,3);sh(c,c=>{c.moveTo(-2,-52);c.bezierCurveTo(60,-52,54,20,48,62);c.quadraticCurveTo(38,72,30,60);c.bezierCurveTo(fx+32*F+12,20,fx+g*.6,-10,fx*.5-2,-46);c.closePath()},HR,3)}
  for(const q of[-38,-24,28,40])ln(c,[q*.5,-46,q*1.05,0,q+sw*.5,96],2,'#33304a');
  if(F<=0)for(const q of[-12,2,14])ln(c,[q*.3,-48,q*.8,10,q+sw*.5,110],2,'#33304a');
  c.restore();c.restore()}
