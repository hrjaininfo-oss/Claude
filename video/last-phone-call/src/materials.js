// PBR material library. All surfaces are MeshStandardMaterial + injected GLSL (lightmap groups, cracks,
// wetness, dissolve, skin scattering, hair anisotropy, layered eyes, rain-covered glass, mirrors).
import * as T from 'three';
import { NOISE, AMBIENT, G } from './glsl.js';
const TL = new T.TextureLoader(); const cache = {}; export const pending = [];
export function tex(name, { srgb = false, repeat = true } = {}) {
  const k = name + srgb; if (cache[k]) return cache[k];
  let done; pending.push(new Promise(r => done = r)); const t = TL.load(`./assets/${name}`, done, undefined, () => { console.error('missing', name); done(); });
  if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = 4; return cache[k] = t;
}
const VPARS = /* glsl */`varying vec3 vWP;varying vec3 vOP;uniform float uT,uBreath,uWind;uniform vec4 uBulge[3];${NOISE}`;
/** kind: static | dyn | cloth | curtain | skin | hair | leaf */
export function patch(m, kind, o = {}) {
  m.customProgramCacheKey = () => kind + JSON.stringify(o.def || {}) + !!o.lm; m.userData.kind = kind;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, G, o.uniforms || {}); const inst = kind === 'leaf';
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${VPARS}${o.vpars || ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvOP=position;
        ${kind === 'static' ? `{vec3 q=(modelMatrix*vec4(position,1.)).xyz;float d=0.;for(int i=0;i<3;i++){float k=length((q-uBulge[i].xyz)*vec3(1.,.8,1.));d+=uBulge[i].w*exp(-k*k*7.)*(.75+.6*vn(q*9.+uT*1.3));}
          d+=uBreath*(vn(q*1.7+vec3(0.,uT*.5,0.))-.35)*.16;transformed+=normal*d;}` : ''}
        ${kind === 'curtain' ? `{float k=smoothstep(2.4,.2,(modelMatrix*vec4(position,1.)).y);transformed.z-=k*uWind*(.10+.16*vn(vec3(position.x*2.,position.y*1.4-uT*.8,uT*.9)));transformed.x+=k*uWind*.05*sin(uT*1.7+position.y*4.);}` : ''}
        ${inst ? `{vec3 b=(instanceMatrix*vec4(0.,0.,0.,1.)).xyz;float k=position.y*position.y*${(o.bend ?? .05).toFixed(3)};float g=vn(vec3(b.xz*.35-uT*vec2(1.6,.5),uT*.4))-.3;transformed.x+=uWind*k*(g*2.2+.25*sin(uT*7.+b.x*3.+position.y*4.));transformed.z+=uWind*k*g*.7;transformed+=normal*uWind*.02*sin(uT*9.+dot(position,vec3(13.)));}` : ''}
        ${o.vert || ''}`)
      .replace('#include <project_vertex>', `#include <project_vertex>\n{vec4 q=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq=instanceMatrix*q;\n#endif\nvWP=(modelMatrix*q).xyz;}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;varying vec3 vOP;uniform float uT,uSeed,uDis,uWet;uniform vec3 uDisC,uLA,uLB,uLC;uniform vec4 uCrack;${NOISE}${AMBIENT}${o.lm ? 'uniform sampler2D lmB,lmC;' : ''}${o.fpars || ''}`)
      .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>\nfloat disE=0.;if(uDis>0.){float n=fbm(vWP*3.5)*1.05+.25*vn(vWP*26.);float k=uDis*1.9-length(vWP-uDisC)*.16;if(n<k-.12)discard;disE=smoothstep(.16,.0,n-k+.12);}`)
      .replace('#include <map_fragment>', `#include <map_fragment>\n${kind === 'static' && o.def?.plaster ? `{float cd=length(vWP-uCrack.xyz);float ck=uCrack.w*2.2-cd;if(ck>-.4){float hh=texture2D(roughnessMap,vRoughnessMapUv*.8+.31).r,h2=texture2D(roughnessMap,vRoughnessMapUv*1.9+.13).r;float e=smoothstep(.0,.5,ck);float c1=smoothstep(.52,.36,hh-.10*e)*e+smoothstep(.50,.34,h2)*e*.6;diffuseColor.rgb*=1.-.93*clamp(c1,0.,1.);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(.55,.42,.40),e*.6);}}` : ''}${o.frag || ''}`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.rough || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.normal || ''}`)
      .replace('#include <lights_fragment_maps>', o.lm ? `irradiance+=PI*(pow(texture2D(lightMap,vLightMapUv).rgb,vec3(2.))*uLA+pow(texture2D(lmB,vLightMapUv).rgb,vec3(2.))*uLB+pow(texture2D(lmC,vLightMapUv).rgb,vec3(2.))*uLC)+uAmb;` : `{vec3 wn=inverseTransformDirection(geometryNormal,viewMatrix);irradiance+=PI*areaAmbient(vWP,wn);${o.amb || ''}}`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n#ifdef USE_ROUGHNESSMAP\n#endif\n{vec3 wn=inverseTransformDirection(geometryNormal,viewMatrix),wv=inverseTransformDirection(geometryViewDir,viewMatrix),rr=reflect(-wv,wn);vec3 sp=vec3(0);float rg=material.roughness;for(int i=0;i<4;i++){vec3 d=uEP[i]-vWP;float q=dot(d,d);d/=sqrt(q);float a=${kind === 'eye' ? '.968' : 'mix(.990,.35,sqrt(rg))'};sp+=uEC[i]*smoothstep(a-.10*rg-.004,1.,dot(rr,d))*(1.-rg)*1.6/(.6+q*.25);}float fr=.04+${kind === 'skin' ? '.42*(1.-.94*exp(-pow(vR.x/(.044*uEyeP.w),4.)-pow((vR.y-uEyeP.y+.055*uEyeP.w)/(.056*uEyeP.w),4.)))' : '.96'}*pow(1.-saturate(dot(wn,wv)),5.);reflectedLight.indirectSpecular+=(sp+uAmb*.5*(1.-rg))*mix(vec3(fr),material.specularColor,metalnessFactor)*${(o.spec ?? 1).toFixed(2)};}`)
      .replace('#include <opaque_fragment>', `${o.out || ''}\noutgoingLight=mix(outgoingLight,outgoingLight*.15+vec3(.35,.62,1.)*3.2*disE,disE);\n#include <opaque_fragment>`);
    if (o.brdf) s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>\n${o.brdf}`);
    if (o.brdf && o.pre) s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>\n${o.pre}`);
  }; return m;
}
const std = o => new T.MeshStandardMaterial(o);
export function surface(name, tint = 0xffffff, { rough = 1, metal = 0, ns = 1, rep = 1, kind = 'dyn', lm, normal = true } = {}) {
  const f = k => { const t = tex(`tex/${name}_${k}.webp`, { srgb: k === 'c' }); if (rep === 1) return t; const q = t.clone(); q.repeat.set(rep, rep); pending.push(new Promise(r => { const w = () => t.image ? (q.needsUpdate = true, r()) : setTimeout(w, 20); w(); })); return q; };
  const m = std({ map: f('c'), normalMap: normal ? f('n') : null, roughnessMap: f('r'), roughness: rough, metalness: metal, color: tint }); m.normalScale.set(ns, ns); return withLM(m, kind, lm, name);
}
const wet = `{float pud=smoothstep(.42,.60,fbm2(vWP.xz*.55+3.))*uWet;roughnessFactor=mix(roughnessFactor,mix(.34,.045,pud),uWet*(.55+.45*pud));diffuseColor.rgb*=mix(1.,.5,uWet*(.4+.6*pud));}`;
export function withLM(m, kind, lm, name) {
  const o = { lm: !!lm, def: { plaster: name === 'plaster', wet: name === 'soil' || name === 'concrete' }, rough: name === 'soil' || name === 'concrete' ? wet : '' };
  if (lm) { m.lightMap = lm[0]; m.lightMap.channel = 1; o.uniforms = { lmB: { value: lm[1] || lm[0] }, lmC: { value: lm[2] || lm[0] } }; }
  return patch(m, kind, o);
}
export const plain = (color, rough, metal = 0, kind = 'dyn', lm) => withLM(std({ color, roughness: rough, metalness: metal }), kind, lm, '');

// ---------------------------------------------------------------- skin
export function skin({ tone = [.46, .265, .165], beard = .55, age = 0, map = 'aarav', brow = 1, uniforms = {} } = {}) {
  const u = { tC: { value: tex(`tex/skin_${map}_c.webp`, { srgb: true }) }, tH: { value: tex(`tex/skin_${map}_h.webp`) }, uTone: { value: new T.Vector3(...tone) }, uBeard: { value: beard }, uAge: { value: age }, uSweat: { value: 0 }, uTear: { value: 0 }, uPale: { value: 0 }, uFlush: { value: 0 }, uBrow: { value: brow }, uEyeP: { value: new T.Vector4(.032, 1.68, .13, 1) }, ...uniforms };
  const m = std({ color: 0xffffff, roughness: .5 }); m.userData.u = u; for (const k of ['tC', 'tH']) u[k].value.anisotropy = 8;
  return patch(m, 'skin', { uniforms: u, spec: 1.0,
    vpars: 'attribute vec4 _mask,_mask2;attribute vec3 rest;attribute vec2 huv;varying vec4 vM,vM2;varying vec3 vR;varying vec2 vS;', vert: 'vM=_mask;vM2=_mask2;vR=rest;vS=huv;',
    fpars: 'varying vec4 vM,vM2;varying vec3 vR;varying vec2 vS;uniform sampler2D tC,tH;uniform vec3 uTone;uniform float uBeard,uAge,uSweat,uTear,uPale,uFlush,uBrow;uniform vec4 uEyeP;float gCav;float poreH(vec3 p){return vn(p*760.)*.6+vn(p*1700.)*.4;}',
    frag: `{gCav=texture2D(tH,vS).r;vec3 px=texture2D(tC,vS).rgb/.30;float lum=dot(px,vec3(.3,.6,.1));px=mix(vec3(lum),px,1.12);px=mix(px,vec3(lum)*vec3(1.02,.84,.82),smoothstep(.25,.8,vM.x)*.72);vec3 c=uTone*pow(max(px,vec3(.02)),vec3(1.12));float n=fbm(vR*19.);c*=.93+.15*n;c=mix(c,c*vec3(1.08,.93,.88),smoothstep(.45,.72,vn(vR*52.))*.30);
      c=mix(c,c*vec3(1.13,.82,.76),clamp(vM.z*(.45+uFlush*.7),0.,1.));c=mix(c,c*vec3(.74,.66,.67),vM.w*.50);float lp=smoothstep(.30,.85,vM.x);c=mix(c,c*vec3(.90,.76,.74),lp*.60);
      float st=smoothstep(.50,.84,vn(vR*vec3(1150.,820.,1150.))*.6+vn(vR*2100.)*.55);c=mix(c,c*vec3(.50,.51,.56),vM.y*uBeard*(.30+.62*st)*(1.-lp));c*=mix(1.,.55+.90*gCav,.62+.3*uAge);
      {float k=uEyeP.x/.032,X=abs(vR.x)/k,Y=(vR.y-uEyeP.y)/k,u=(X-.0128)/.0405;float ar=u<.25?.0030*u/.25:u<.62?mix(.0030,.0058,(u-.25)/.37):mix(.0058,-.0010,(u-.62)/.38),th=u<.62?.0043:mix(.0040,.0014,(u-.62)/.38);float b=exp(-pow((Y-.0190-ar)/(th*.95),2.))*smoothstep(-.06,.20,u)*smoothstep(1.06,.86,u)*step(0.,vR.z-uEyeP.z+.05*k);c*=1.-uBrow*.58*b*(.6+.8*vn(vR*vec3(1500.,500.,900.)));}
      c=mix(c,vec3(.020,.015,.013),smoothstep(.30,1.05,vM2.x+.55*(vn(vR*vec3(900.,260.,900.))-.5))*.86*(1.-smoothstep(.02,.2,vM2.w)));c=mix(c,vec3(.20,.035,.035),smoothstep(.35,.7,vM2.y));c=mix(c,c*vec3(1.22,1.06,1.02),vM2.z*.6);
      float g=dot(c,vec3(.33));c=mix(c,vec3(g)*vec3(1.08,1.02,1.02)*1.12,uPale*.6);diffuseColor.rgb=c;}`,
    rough: `{float tz=exp(-pow(vR.x/(.022*uEyeP.w),2.))*smoothstep(-.06,.0,vR.y-uEyeP.y+.05);roughnessFactor=.60-.13*tz-.17*smoothstep(.3,.8,vM.x)+.10*vM.y+.25*vM2.x+.22*(.5-gCav);roughnessFactor=mix(roughnessFactor,.27,uSweat*(.45+.55*smoothstep(.45,.65,vn(vR*95.))));
      vec2 e=vec2(abs(vR.x)-uEyeP.x*1.02,vR.y-uEyeP.y)/uEyeP.w;float tr=smoothstep(.0042,.0015,abs(e.x+.004*sin(e.y*120.)))*smoothstep(-.008,-.014,e.y)*step(-.075*uTear-.01,e.y);roughnessFactor=mix(roughnessFactor,.07,tr*step(.01,uTear));roughnessFactor=mix(roughnessFactor,.62,smoothstep(.15,.5,vM2.y));}`,
    normal: `{vec3 p=vR;float h=poreH(p);vec3 dpx=dFdx(-vViewPosition),dpy=dFdy(-vViewPosition);float hx=dFdx(h),hy=dFdy(h);float px=length(dpx);float fine=smoothstep(.0011,.0003,px);vec2 ux=dFdx(vS),uy=dFdy(vS);float ks=.00135;float tx=(texture2D(tH,vS+ux).r-texture2D(tH,vS-ux).r)*.5*ks,ty=(texture2D(tH,vS+uy).r-texture2D(tH,vS-uy).r)*.5*ks;float kp=(.00011+.00008*uAge+.00016*vM.y+.00030*vM.x*(vn(vec3(p.x*900.,p.y*60.,1.))))*fine;
      vec3 r1=cross(dpy,normal),r2=cross(normal,dpx);float dt=dot(dpx,r1);vec3 gr=sign(dt)*((hx*kp+tx)*r1+(hy*kp+ty)*r2)*(1.-vM2.x*.8);normal=normalize(abs(dt)*normal-gr);}`,
    brdf: `void RE_Direct_Skin(const in IncidentLight L,const in vec3 P,const in vec3 N,const in vec3 V,const in vec3 Nc,const in PhysicalMaterial M,inout ReflectedLight R){RE_Direct_Physical(L,P,N,V,Nc,M,R);
      float d=dot(N,L.direction);vec3 w=vec3(.34,.13,.07);vec3 s=max(vec3(0.),(vec3(d)+w)/(1.+w));s=s*s*.92-max(d,0.)*max(d,0.)*.92+max(vec3(0.),s-max(d,0.))*.22;float bk=pow(saturate(dot(V,-normalize(L.direction+N*.35))),3.)*.10;R.directDiffuse+=L.color*(max(s,0.)*vec3(1.,.60,.48)+bk*vec3(1.,.25,.12)*(.06+1.2*vM2.w))*BRDF_Lambert(M.diffuseColor);
      vec3 H=normalize(L.direction+V);float nh=saturate(dot(N,H)),nl=saturate(d);float a2=.045;float D=a2/(3.1416*pow(nh*nh*(a2-1.)+1.,2.));R.directSpecular+=L.color*nl*D*.0055*(1.+5.*pow(1.-saturate(dot(V,H)),5.));}
      #undef RE_Direct\n#define RE_Direct RE_Direct_Skin\n`.replace(/\\n/g, '\n'),
    amb: 'irradiance*=vec3(1.05,.98,.94)*mix(1.,.62+.76*gCav,.8);' });
}
// ---------------------------------------------------------------- hair
export function hair(color = [.016, .011, .009], strands = 6, dens = 1, grey = 0, gloss = 1) {
  const m = std({ color: 0xffffff, roughness: .55, side: T.DoubleSide }); m.userData.u = { uHair: { value: new T.Vector3(...color) }, uGrey: { value: grey }, uStr: { value: strands }, uDen: { value: dens }, uGl: { value: gloss } };
  return patch(m, 'hair', { uniforms: m.userData.u, spec: .15, vpars: 'attribute float _rnd;attribute vec3 htan;attribute vec2 huv;varying float vRn;varying vec3 vHT;varying vec2 vHU;',
    vert: 'vRn=_rnd;vHU=huv;vHT=htan;\n#ifdef USE_SKINNING\nvHT=(getBoneMatrix(skinIndex.x)*vec4(htan,0.)).xyz;\n#endif\nvHT=(viewMatrix*vec4(vHT,0.)).xyz;',
    fpars: 'varying float vRn;varying vec3 vHT;varying vec2 vHU;uniform vec3 uHair;uniform float uGrey,uStr,uDen,uGl;vec3 gHT;float gHV;',
    frag: `{float x=vHU.x*uStr+vRn*37.;float id=floor(x)+floor(vRn*911.)*13.;float f=abs(fract(x)-.5)*2.;float ln=.62+.38*h11(id);float a=smoothstep(1.,.45,f+smoothstep(.2,1.,vHU.y/ln)*.75)*step(vHU.y,ln)*uDen;if(a<h21(gl_FragCoord.xy+uSeed*13.7))discard;
      float gr=step(1.-uGrey,h11(id+3.));vec3 c=uHair*(.55+.9*h11(id+7.))*(.55+.6*vHU.y);c=mix(c,vec3(.30,.30,.31),gr*.8);diffuseColor=vec4(c,1.);gHT=normalize(vHT);gHV=h11(id+1.);}`,
    normal: 'normal=normalize(cross(gHT,cross(normalize(vViewPosition),gHT))+normal*.35);',
    brdf: `void RE_Direct_Hair(const in IncidentLight L,const in vec3 P,const in vec3 N,const in vec3 V,const in vec3 Nc,const in PhysicalMaterial M,inout ReflectedLight R){float tl=dot(gHT,L.direction),sl=sqrt(max(0.,1.-tl*tl));vec3 H=normalize(L.direction+V);
      float s1=dot(normalize(gHT+N*(.10+.12*(gHV-.5))),H),s2=dot(normalize(gHT-N*(.16+.12*(gHV-.5))),H);float w=saturate(dot(N,L.direction)*.6+.4);float a=pow(max(0.,1.-s1*s1),60.),b=pow(max(0.,1.-s2*s2),14.);R.directDiffuse+=L.color*sl*w*M.diffuseColor*.32;R.directSpecular+=L.color*w*uGl*(a*.075*vec3(1.)+b*(M.diffuseColor*1.6+.004));}
      #undef RE_Direct
      #define RE_Direct RE_Direct_Hair
      ` });
}
// ---------------------------------------------------------------- eyes, mouth, cloth
export function eye(iris = [.095, .040, .016]) {
  const u = { uIris: { value: new T.Vector3(...iris) }, uPupil: { value: .17 }, uUp: { value: new T.Vector3(0, 1, 0) }, uVein: { value: .35 }, uDead: { value: 0 } }; const m = std({ color: 0xffffff, roughness: .06 }); m.userData.u = u;
  return patch(m, 'eye', { uniforms: u, spec: 1.6, vpars: 'attribute vec3 _local;varying vec3 vL;', vert: 'vL=_local;', fpars: 'varying vec3 vL;uniform vec3 uIris,uUp;uniform float uPupil,uVein,uDead;float gIris;',
    frag: `{vec3 l=normalize(vL);float r=l.z>0.?length(l.xy):2.;float a=atan(l.y,l.x);const float R=.505;float n=vn(vec3(l.xy*9.,1.));vec3 sc=vec3(.60,.565,.53);float ve=smoothstep(.50,.55,vn2(vec2(a*7.+vn2(l.xy*8.)*3.,r*5.)))*smoothstep(.55,1.,r);sc=mix(sc,vec3(.52,.16,.13),ve*uVein*.5);sc=mix(sc,vec3(.52,.30,.26),smoothstep(.7,1.05,abs(l.x))*.55);
      float fi=vn2(vec2(a*22.,r*7.))*.6+vn2(vec2(a*60.,r*5.+3.))*.4;float q=r/R;vec3 ir=uIris*(.45+1.5*fi)*mix(1.35,.55,smoothstep(.45,1.,q));ir=mix(ir,uIris*2.1+.02,smoothstep(.62,.42,q)*smoothstep(.30,.45,q)*.5);ir*=1.-.88*smoothstep(.80,1.,q);ir=mix(ir,vec3(.004),smoothstep(uPupil+.035,uPupil-.02,r));ir=mix(ir,vec3(.003),uDead);
      gIris=smoothstep(R+.035,R-.03,r);vec3 c=mix(sc,ir,gIris);vec3 wn=inverseTransformDirection(normalize(vNormal),viewMatrix);float up=dot(wn,uUp);c*=1.-.72*smoothstep(.02,.52,up)-.25*smoothstep(-.25,-.6,up);diffuseColor.rgb=c;}`,
    normal: '{vec3 l=normalize(vL);float r=l.z>0.?length(l.xy):2.;}', out: '{vec3 V=normalize(vViewPosition),Rf=reflect(-V,normalize(normal));float lit=clamp(dot(reflectedLight.directDiffuse+reflectedLight.indirectDiffuse,vec3(3.)),0.,1.);float g1=smoothstep(.972,.984,dot(Rf,normalize(vec3(-.38,.50,.80)))),g2=smoothstep(.985,.993,dot(Rf,normalize(vec3(.42,-.30,.86))));outgoingLight+=vec3(.75,.88,1.)*(g1*.55+g2*.10)*(.12+.88*lit)*(1.-uDead*.75);}' });
}
export const lash = () => { const m = std({ color: 0x050403, roughness: .7, side: T.DoubleSide }); return patch(m, 'lash', { spec: .1, vpars: 'attribute vec2 huv;varying vec2 vHU;', vert: 'vHU=huv;', fpars: 'varying vec2 vHU;', frag: '{float x=vHU.x*15.+.5*sin(vHU.x*31.)+vHU.y*.5;float id=floor(x);float ln=.55+.45*h11(id+40.);float f=abs(fract(x)-.5)*2.;float a=smoothstep(.42*(1.15-vHU.y/ln),.10*(1.-vHU.y/ln),f)*step(vHU.y,ln);a=max(a,smoothstep(.10,.0,vHU.y)*.8);if(a<h21(gl_FragCoord.xy+uSeed*9.1))discard;}' }); };
export const mouthMat = (c, r, both = false) => patch(std({ color: new T.Color(...c), roughness: r, side: both ? T.DoubleSide : T.FrontSide }), 'mouth', { spec: .5, amb: 'irradiance*=.45;', out: 'outgoingLight*=.28;' });
/** teeth: warm enamel, a dark seam between neighbours, gums at the root; aT = (angle round the arch, height above the biting edge, lower jaw) */
export const teethMat = () => patch(std({ color: new T.Color(.64, .53, .38), roughness: .24 }), 'teeth', { spec: .45, vpars: 'attribute vec3 aT;varying vec3 vT;', vert: 'vT=aT;', fpars: 'varying vec3 vT;',
  frag: '{float k=vT.x/.158,d=abs(fract(k+.5)-.5),sc=smoothstep(.02,.16,d);vec3 c=diffuseColor.rgb*mix(.30,1.,sc)*(.86+.28*h11(floor(k)+vT.z*31.));float gum=smoothstep(.0075,.0098,vT.y+.0022*(1.-sc));c=mix(c,vec3(.26,.075,.062),gum);c*=1.-.35*smoothstep(.25,.75,abs(vT.x));diffuseColor.rgb=c*mix(1.,.72,vT.z);}', amb: 'irradiance*=.35;', out: 'outgoingLight*=vec3(.36,.31,.27);' });
export function cloth(texName, tint, rep = 9, rough = 1, vary = 1) {
  const m = surface(texName, tint, { rep, rough, ns: .9 }); return patch(m, 'cloth', { spec: .25, fpars: 'uniform float uFold;float fold(vec3 p){vec3 q=p+.030*vec3(vn(p*7.),vn(p*7.+9.),vn(p*7.+17.));float a=1.-abs(2.*vn(q*vec3(7.,19.,7.)+3.)-1.),b=1.-abs(2.*vn(q*vec3(17.,34.,17.)+11.)-1.);return a*a*.0105+b*b*.0034;}',
    normal: '{float k=.40+.60*smoothstep(.17,.30,abs(vOP.x))+.55*smoothstep(1.18,1.02,vOP.y)*smoothstep(.85,.95,vOP.y);float h=fold(vOP)*k*uFold;vec3 dpx=dFdx(-vViewPosition),dpy=dFdy(-vViewPosition);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(dpy,normal),r2=cross(normal,dpx);float dt=dot(dpx,r1);vec3 gr=sign(dt)*(hx*r1+hy*r2);normal=normalize(abs(dt)*normal-gr);}', uniforms: { uFold: { value: 1 } }, out: '{float f=pow(1.-saturate(dot(normal,normalize(vViewPosition))),3.);outgoingLight+=diffuseColor.rgb*f*(reflectedLight.indirectDiffuse+reflectedLight.directDiffuse)*4.;}', rough: vary > .5 ? 'diffuseColor.rgb*=.82+.36*fbm(vOP*vec3(11.,7.,11.));' : 'diffuseColor.rgb=mix(diffuseColor.rgb,diffuse,.8);', def: { v: vary } });
}
// ---------------------------------------------------------------- glass, mirror, screens
const PV = /* glsl */`varying vec2 vUv;varying vec3 vW;varying vec4 vRP;varying vec3 vN;uniform mat4 uRM;void main(){vUv=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vRP=uRM*w;gl_Position=projectionMatrix*viewMatrix*w;}`;
export function rainGlass(planar) {
  const u = { uRM: { value: planar.matrix }, tR: { value: planar.rt.texture }, uRefl: { value: 1 }, uOut: { value: new T.Color(.010, .017, .032) }, uFlash: { value: 0 }, uRain: { value: 1 }, uFog: { value: .35 }, uHand: { value: 0 }, uT: G.uT, uSeed: G.uSeed };
  return new T.ShaderMaterial({ uniforms: u, vertexShader: PV, fragmentShader: /* glsl */`varying vec2 vUv;varying vec3 vW;varying vec4 vRP;varying vec3 vN;uniform sampler2D tR;uniform float uRefl,uFlash,uRain,uFog,uHand,uT;uniform vec3 uOut;${NOISE}
    vec3 drops(vec2 u,float sc,float sp){u*=vec2(sc,sc*.55);float col=floor(u.x);float o=h11(col*7.3+sc);u.y+=uT*sp*(.4+.8*o)+o*17.;vec2 id=floor(u),f=fract(u)-.5;vec3 r=vec3(h21(id),h21(id+4.),h21(id+9.));float w=u.y*6.;float x=(r.x-.5)*.6+.06*sin(w+3.*sin(w*.5));float y=(r.y-.5)*.5;vec2 p=(f-vec2(x,y))*vec2(1.,1.8);float d=length(p);float m=smoothstep(.17*(.5+r.z),.03,d)*step(.35,r.z);float tr=smoothstep(.05,.0,abs(f.x-x))*smoothstep(y,y+.45,f.y)*smoothstep(.5,.2,f.y)*step(.35,r.z)*.5;return vec3(p*m*2.2+vec2(f.x-x,0.)*tr,m+tr);}
    vec3 stat(vec2 u,float s){u*=s;vec2 id=floor(u),f=fract(u)-.5;vec2 r=h22(id);vec2 p=f-(r-.5)*.7;float k=fract(uT*.11+r.x);float m=smoothstep(.26*r.y,.0,length(p))*smoothstep(0.,.06,k)*smoothstep(1.,.7,k);return vec3(p*m*2.,m);}
    vec3 outside(vec2 u){vec3 c=uOut*(1.2+1.4*u.y);float t=smoothstep(.02,-.02,u.y-.40-.22*fbm2(vec2(u.x*3.+.02*sin(uT*.8+u.y*9.),1.))-.10*fbm2(u*vec2(14.,9.)+.15*sin(uT)));c*=1.-.8*t;
      for(int i=0;i<7;i++){float a=float(i);vec2 q=vec2(h11(a+2.),.16+.26*h11(a+31.));float d=length((u-q)*vec2(1.,.9));c+=mix(vec3(1.,.55,.2),vec3(.5,.7,1.),h11(a+5.))*smoothstep(.040+.02*h11(a),.030,d)*.075;}
      c+=vec3(.55,.68,1.)*uFlash*(.35+.8*fbm2(u*vec2(3.,5.)+4.))*(1.-.85*t);float rn=smoothstep(.80,1.,vn2(vec2(u.x*70.+u.y*6.,u.y*3.+uT*22.)));c+=vec3(.25,.33,.45)*rn*(.05+.6*uFlash);return c;}
    void main(){vec2 a=vUv*vec2(1.7,1.45);vec3 d=(drops(a,7.,.55)+drops(a+3.1,12.,.9)*.7+stat(a,34.)*.8+stat(a+1.7,60.)*.5)*uRain;vec2 n=d.xy;
      float fog=uFog*(.65+.5*fbm2(vUv*6.))*(1.-clamp(d.z,0.,1.));vec3 o=outside(vUv+n*.55);o=mix(o,uOut*2.6+vec3(.01,.016,.026)+vec3(.5,.62,.9)*uFlash*.30,fog);
      vec3 v=normalize(cameraPosition-vW);float fr=.06+.94*pow(1.-abs(dot(v,vN)),5.);vec2 rp=vRP.xy/vRP.w+n*.10;vec3 r=min(texture2D(tR,rp).rgb,vec3(6.));vec3 c=o+r*(fr*2.2+.28)*uRefl*(1.-.35*fog)+vec3(.8,.9,1.)*pow(clamp(d.z,0.,1.),3.)*(.010+.25*uFlash)*smoothstep(.0,.6,n.y*4.+.3);gl_FragColor=vec4(c,1.);}` });
}
export function mirrorMat(planar) {
  const u = { uRM: { value: planar.matrix }, tR: { value: planar.rt.texture }, uWarp: { value: 0 }, uBreak: { value: 0 }, uGlow: { value: 0 }, uT: G.uT };
  return new T.ShaderMaterial({ uniforms: u, vertexShader: PV, fragmentShader: /* glsl */`varying vec2 vUv;varying vec3 vW;varying vec4 vRP;varying vec3 vN;uniform sampler2D tR;uniform float uWarp,uBreak,uGlow,uT;${NOISE}
    void main(){vec2 q=vRP.xy/vRP.w;float e=min(min(vUv.x,1.-vUv.x)*.46,min(vUv.y,1.-vUv.y));vec2 w=vec2(vn2(vUv*vec2(5.,9.)+uT*.7)-.5,vn2(vUv*vec2(6.,8.)-uT*.6+9.)-.5)*uWarp*.10;q+=w;q+=.004*sin(vUv.y*60.+uT*5.)*uWarp;
      vec3 c=min(texture2D(tR,q).rgb,vec3(8.))*vec3(.86,.92,.92);float age=smoothstep(.10,.0,e-.05*fbm2(vUv*vec2(8.,14.)));c*=1.-.65*age;float sm=fbm2(vUv*vec2(4.,7.));c=mix(c,vec3(.02,.025,.03),.12*sm);c+=vec3(.4,.65,1.)*uGlow*(.12+smoothstep(.06,.0,e)*.8);gl_FragColor=vec4(c,1.);}` });
}
export function screenMat(texture, gain = 1) {
  const u = { t: { value: texture }, k: { value: gain }, uNoise: { value: 0 }, uTint: { value: new T.Vector3(1, 1, 1) }, uT: G.uT };
  return new T.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec2 vUv;varying vec3 vW;varying vec3 vN;void main(){vUv=uv;vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}', fragmentShader: `varying vec2 vUv;varying vec3 vW;varying vec3 vN;uniform sampler2D t;uniform float k,uNoise,uT;uniform vec3 uTint;${NOISE}
    void main(){vec2 u=vUv;float tk=floor(uT*18.);if(uNoise>0.)u.x+=(h21(vec2(floor(u.y*22.),tk))-.5)*.2*uNoise*step(.6,h21(vec2(floor(u.y*22.)+3.,tk)));vec3 c=pow(texture2D(t,u).rgb,vec3(2.2));c+=uNoise*.35*(h21(floor(u*vec2(160.,300.))+tk)-.3)*vec3(.6,.8,1.);vec3 v=normalize(cameraPosition-vW);float f=pow(1.-abs(dot(v,vN)),4.);gl_FragColor=vec4(max(c,0.)*k*uTint+vec3(.01,.014,.02)*(f+.15),1.);}` });
}
export const glow = (c, k = 1) => new T.MeshBasicMaterial({ color: new T.Color(...c).multiplyScalar(k), toneMapped: false });
