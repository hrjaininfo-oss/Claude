const FACEK={smile:.42,squintL:.12,squintR:.12};
const w=world,E0=E;const {Character}=await import('./src/character.js');
if(!w.mom){w.mom=await Character.load('mother',{gloss:.18,cloth:{top:0x8c2f3a,topTex:'fabric',pants:0x5a2430,vary:0},skin:{tone:[.46,.27,.175],beard:0,brow:.7}});w.kid=await Character.load('child',{cloth:{top:0xc9a640,topTex:'fabric',pants:0x35465e,vary:0},skin:{tone:[.47,.275,.175],beard:0,brow:.5},k:.8});E.scene.add(w.mom.group,w.kid.group);}
await Promise.all((await import('./src/materials.js')).pending);
if(!w.bd){w.bd=new T.Mesh(new T.SphereGeometry(.0052,16,16),new T.MeshStandardMaterial({color:0x7a0808,roughness:.5}));w.er=[0,1].map(()=>new T.Mesh(new T.SphereGeometry(.007,16,16),new T.MeshStandardMaterial({color:0xd8a040,roughness:.3})));E.scene.add(w.bd,...w.er);}
const M1=w.mom,K=w.kid,hy=K.rest.head.y,hyM=M1.rest.head.y;E.samples=16;
E.frame(1,1/24,(t,s)=>{w.reset();w.use('hospital');w.sets.hospital.visible=false;Object.assign(E.fx,{exposure:1.5,fade:0,fog:0,glitch:0,focus:2.0,aperture:.004,vignette:.5,bloom:.4,ca:.001,distort:0,grain:.03,sat:.7,tint:[1.12,1,.80],contrast:.95,scan:0,white:0,lift:[0,0,0]});
w.lightHospital({ceil:.0,dawn:.0,amb:[.16,.15,.13],key:{p:[1.6,2.6,3.2],t:[0,1.2,0],c:[1,.93,.8],i:34,a:.6},rim:{p:[-2,2.4,-1.6],t:[0,1.2,0],c:[1,.85,.6],i:14,a:.6},s2:{p:[-1.5,1.8,2.8],t:[0,1.1,0],c:[.9,.95,1],i:9,a:.6}});
E.bg=new T.Color(.20,.17,.10);
M1.visible=true;K.visible=true;
M1.apply({...Po.stand,pos:[.05,0,-.06],yaw:-.12,head:[.06,-.06,.10],handR:{p:[-.27,hy+.165-.16,.23],f:[-.3,-.35,.9],n:[-.5,.8,.2],e:[-1,-.2,-.2]}},{t:1});M1.setFace({...FACEK});
K.apply({...Po.stand,pos:[-.125,.045,.17],yaw:.06,head:[-.05,.05,-.12]},{t:1});K.setFace({...FACEK,smile:(FACEK.smile||0)+.12});
for(const o of [w.bd,...w.er])o.visible=true;M1.attach(w.bd,'head',[0,M1.rest.eye_l.y-hyM+.030,M1.rest.eye_l.z-M1.rest.head.z+.0175]);M1.attach(w.er[0],'head',[.071,-.012,.012]);M1.attach(w.er[1],'head',[-.071,-.012,.012]);const c=E.camera;const cy=(hy+M1.rest.head.y)/2-.02;c.position.set(-.05,cy-.02,2.05);c.lookAt(-.05,cy-.03,0);c.up.set(0,1,0);c.fov=23.5;},null);
M1.visible=K.visible=false;for(const o of [w.bd,...w.er])o.visible=false;E.bg=null;w.sets.hospital.visible=true;return [hy,M1.rest.head.y];
