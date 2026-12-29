// Offline-quality renderer: every output frame is the average of N jittered sub-frames, which gives
// true anti-aliasing, motion blur, smooth volumetrics, soft shadows and dense depth-of-field from cheap passes.
import * as T from 'three';
import { NOISE, FSQ, G } from './glsl.js';
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
const quad = new T.Mesh(new T.PlaneGeometry(2, 2)); quad.frustumCulled = false; const qs = new T.Scene(); qs.add(quad); const qc = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const pass = (fragmentShader, uniforms, extra = {}) => new T.ShaderMaterial({ vertexShader: FSQ, fragmentShader, uniforms, depthTest: false, depthWrite: false, ...extra });
const rt = (w, h, o = {}) => new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: false, ...o });

export class Engine {
  constructor(canvas, W, H, { scale = .75, samples = 8 } = {}) {
    Object.assign(this, { W, H, scale, samples });
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
    r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false; r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.LinearSRGBColorSpace;
    const w = this.w = Math.round(W * scale), h = this.h = Math.round(H * scale);
    const depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType);
    this.main = rt(w, h, { depthBuffer: true, depthTexture, minFilter: T.LinearFilter }); this.vol = rt(w >> 1, h >> 1); this.comp = rt(w, h);
    this.acc = rt(W, H, { type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter });
    this.bl = []; let bw = W >> 1, bh = H >> 1; for (let i = 0; i < 6; i++) { this.bl.push(rt(bw, bh)); bw = Math.max(2, bw >> 1); bh = Math.max(2, bh >> 1); }
    this.camera = new T.PerspectiveCamera(40, W / H, .03, 60); this.scene = new T.Scene(); this.planars = [];
    this.fx = { exposure: 2.1, bloom: .5, vignette: .55, grain: .055, ca: .0016, glitch: 0, sat: 1, tint: [1, 1, 1], lift: [0, 0, 0], contrast: 1.06, fade: 0, white: 0, distort: .03, ao: .8, fog: .02, fogCol: [.4, .5, .7], fogNoise: .6, focus: 2, aperture: .03, scan: 0, pulse: 0, lensDirt: .3 };
    this.volLights = []; this.mk();
  }
  mk() {
    const U = v => ({ value: v }), D = this.main.depthTexture;
    this.mVol = pass(/* glsl */`precision highp sampler2DShadow;varying vec2 vUv;uniform sampler2D tD;uniform mat4 iVP;uniform vec3 cam;uniform float dens,nz,uT,seed;uniform vec3 amb;
      uniform sampler2DShadow s0,s1;uniform mat4 m0,m1;uniform vec3 p0,p1,d0,d1,c0,c1;uniform vec2 a0,a1;${NOISE}
      vec3 li(sampler2DShadow s,mat4 m,vec3 lp,vec3 ld,vec3 c,vec2 a,vec3 p,vec3 v){vec3 L=lp-p;float q=dot(L,L);L/=sqrt(q);float sp=smoothstep(a.y,a.x,dot(-L,ld));if(sp<=0.)return vec3(0);
        vec4 q4=m*vec4(p,1.);vec3 sc=q4.xyz/q4.w;float sh=texture(s,vec3(sc.xy,sc.z-.0008));float g=.6;float ct=dot(v,-L);float ph=(1.-g*g)/pow(1.+g*g-2.*g*ct,1.5)*.0796+.05;return c*sp*sh*ph/max(q,.15);}
      void main(){float z=texture2D(tD,vUv).x;vec4 w=iVP*vec4(vUv*2.-1.,z*2.-1.,1.);vec3 e=w.xyz/w.w,v=e-cam;float L=min(length(v),9.);v=normalize(v);const int N=14;float dt=L/float(N),j=h21(gl_FragCoord.xy+seed*61.7);vec3 a=vec3(0);float tr=1.;
        for(int i=0;i<N;i++){vec3 p=cam+v*(float(i)+j)*dt;float d=dens*mix(1.,fbm(p*1.6+vec3(uT*.05,-uT*.035,uT*.03))*2.1,nz);vec3 s=amb;s+=li(s0,m0,p0,d0,c0,a0,p,v);s+=li(s1,m1,p1,d1,c1,a1,p,v);a+=tr*s*d*dt;tr*=exp(-d*dt);}gl_FragColor=vec4(a,tr);}`,
      { tD: U(D), iVP: U(new T.Matrix4()), cam: U(new T.Vector3()), dens: U(0), nz: U(.6), uT: G.uT, seed: G.uSeed, amb: U(new T.Vector3()), ...Object.fromEntries([0, 1].flatMap(i => [['s' + i, U(null)], ['m' + i, U(new T.Matrix4())], ['p' + i, U(new T.Vector3())], ['d' + i, U(new T.Vector3())], ['c' + i, U(new T.Vector3())], ['a' + i, U(new T.Vector2())]])) });
    // AO + volumetrics + depth of field
    this.mComp = pass(/* glsl */`varying vec2 vUv;uniform sampler2D tC,tD,tV;uniform vec2 px,nf;uniform float ao,focus,ap,seed,tanF;${NOISE}
      float lin(vec2 u){float z=texture2D(tD,u).x*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));}
      vec3 vp(vec2 u,float z){return vec3((u*2.-1.)*vec2(px.y/px.x,1.)*tanF*z,z);}
      vec3 shade(vec2 u){vec4 v=texture2D(tV,u);return min(texture2D(tC,u).rgb,vec3(24.))*v.a+v.rgb;}
      float coc(float z){return clamp(abs(z-focus)/z*ap/tanF,0.,.045);}
      void main(){float z=lin(vUv),r=h21(gl_FragCoord.xy+seed*37.3)*6.283,o=0.;
        if(ao>0.&&z<30.){vec3 p=vp(vUv,z),dx=vp(vUv+vec2(px.x,0),lin(vUv+vec2(px.x,0)))-p,dx2=p-vp(vUv-vec2(px.x,0),lin(vUv-vec2(px.x,0))),dy=vp(vUv+vec2(0,px.y),lin(vUv+vec2(0,px.y)))-p,dy2=p-vp(vUv-vec2(0,px.y),lin(vUv-vec2(0,px.y)));
          if(abs(dx2.z)<abs(dx.z))dx=dx2;if(abs(dy2.z)<abs(dy.z))dy=dy2;vec3 n=normalize(cross(dy,dx));
          for(int i=0;i<7;i++){float a=r+float(i)*2.399,q=(float(i)+h21(gl_FragCoord.yx+seed))/7.;vec2 u=vUv+vec2(cos(a)*px.x/px.y,sin(a))*q*.17/(z*tanF);vec3 d=vp(u,lin(u))-p;float l=length(d);o+=max(0.,dot(n,d)/l-.12)*smoothstep(.34,.0,l);}o=1.-clamp(o/7.*2.4*ao,0.,.92);}else o=1.;
        float c=coc(z);vec3 s=shade(vUv)*o;float w=1.;
        if(ap>0.)for(int i=0;i<14;i++){float a=r+float(i)*2.399963,q=sqrt((float(i)+.5)/14.);float R=.022;vec2 k=vec2(cos(a),sin(a))*q*max(c,R*.8);vec2 u=vUv+k*vec2(px.x/px.y,1.);float zz=lin(u),cc=coc(zz);float l=length(k);float m=smoothstep(l*.9-.0006,l*1.1+.0006,zz<z-.02?cc:min(cc,c));s+=shade(u)*m*(cc>c?1.:o);w+=m;}
        gl_FragColor=vec4(s/w,1.);}`,
      { tC: U(this.main.texture), tD: U(D), tV: U(this.vol.texture), px: U(new T.Vector2(1 / this.w, 1 / this.h)), nf: U(new T.Vector2()), ao: U(1), focus: U(2), ap: U(0), seed: G.uSeed, tanF: U(1) });
    this.mAcc = pass(`varying vec2 vUv;uniform sampler2D t;uniform vec2 j;uniform float k;void main(){vec3 c=texture2D(t,vUv+j).rgb;gl_FragColor=vec4(c*k,k);}`, { t: U(this.comp.texture), j: U(new T.Vector2()), k: U(1) }, { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendEquation: T.AddEquation, transparent: true });
    this.mDown = pass(`varying vec2 vUv;uniform sampler2D t;uniform vec2 p;uniform float f;void main(){vec3 a=vec3(0);for(int i=-1;i<2;i++)for(int k=-1;k<2;k++)a+=texture2D(t,vUv+vec2(i,k)*p).rgb*(i==0&&k==0?.25:(i==0||k==0)?.125:.0625);if(f>0.){float l=max(a.r,max(a.g,a.b));a*=smoothstep(f*.6,f*1.8,l);}gl_FragColor=vec4(a,1.);}`, { t: U(null), p: U(new T.Vector2()), f: U(0) });
    this.mUp = pass(`varying vec2 vUv;uniform sampler2D t;uniform vec2 p;uniform float k;void main(){vec3 a=vec3(0);for(int i=-1;i<2;i++)for(int q=-1;q<2;q++)a+=texture2D(t,vUv+vec2(i,q)*p).rgb*(i==0&&q==0?.25:(i==0||q==0)?.125:.0625);gl_FragColor=vec4(a*k,1.);}`, { t: U(null), p: U(new T.Vector2()), k: U(1) }, { blending: T.AdditiveBlending, transparent: true });
    const F = this.fx; this.mFin = pass(/* glsl */`varying vec2 vUv;uniform sampler2D tA,tB,tO;uniform float expo,bloom,vig,grain,ca,gl,sat,con,fade,white,dist,scan,pulse,dirt,uT,cap;uniform vec3 tint,lift;uniform vec2 res;${NOISE}
      vec2 lens(vec2 u,float k){vec2 c=u-.5;c.x*=res.x/res.y;float r=dot(c,c);c*=1.+k*(r-.25);c.x*=res.y/res.x;return c+.5;}
      vec3 aces(vec3 x){const mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return clamp(b*x,0.,1.);}
      void main(){vec2 u=vUv;float g=gl;float tk=floor(uT*24.);
        if(g>0.){float b=floor(u.y*mix(8.,42.,h11(tk)));float r=h21(vec2(b,tk));u.x+=(r-.5)*step(1.-g*.55,h21(vec2(b+9.,tk*1.7)))*.16*g;u.x+=(vn2(vec2(u.y*90.,uT*30.))-.5)*.012*g;if(h11(tk*3.1)>1.-g*.25)u.y=fract(u.y+(h11(tk)-.5)*.08*g);}
        u=lens(u,dist);vec2 c=u-.5;float r2=dot(c,c);float k=ca*(1.+6.*r2)+gl*.010*h11(tk+4.);vec2 o=c*k*2.+vec2(gl*.006*(h11(tk+2.)-.5),0.);
        vec3 x=vec3(texture2D(tA,u+o).r,texture2D(tA,u).g,texture2D(tA,u-o).b);vec3 b=vec3(texture2D(tB,u+o*1.5).r,texture2D(tB,u).g,texture2D(tB,u-o*1.5).b);
        float sm=smoothstep(.45,.8,fbm2(vUv*vec2(3.,5.)))*.6+smoothstep(.62,.7,vn2(vUv*vec2(26.,44.)))*.5;x+=b*bloom*(1.+dirt*sm);
        x*=expo*tint;x*=1.-vig*smoothstep(.10,.62,r2*(1.+pulse*.5))*1.05;x=x+lift*(.02);x=aces(x*.9);float l=dot(x,vec3(.2126,.7152,.0722));
        x=mix(vec3(l),x,sat);vec3 sh=vec3(.90,1.0,1.10),hi=vec3(1.05,1.0,.94);x*=mix(sh,hi,smoothstep(.05,.7,l));x=pow(max(x,0.),vec3(1./2.2));x=mix(vec3(.38),x,con);
        if(scan>0.)x*=1.-scan*.35*(.5+.5*sin(vUv.y*res.y*1.6));
        float n=h21(gl_FragCoord.xy*.73+tk*17.3)+h21(gl_FragCoord.xy*.41+tk*5.1)-1.;x+=n*grain*(1.1-.7*l)*(1.+gl);x=mix(x,vec3(1.,1.,1.),white);x*=1.-fade;
        vec4 ov=texture2D(tO,vUv);x=mix(x,ov.rgb/max(ov.a,.001),ov.a*cap);gl_FragColor=vec4(clamp(x,0.,1.),1.);}`,
      { tA: U(this.acc.texture), tB: U(this.bl[0].texture), tO: U(null), res: U(new T.Vector2(this.W, this.H)), uT: G.uT, cap: U(1), ...Object.fromEntries(['expo', 'bloom', 'vig', 'grain', 'ca', 'gl', 'sat', 'con', 'fade', 'white', 'dist', 'scan', 'pulse', 'dirt'].map(k => [k, U(0)])), tint: U(new T.Vector3(1, 1, 1)), lift: U(new T.Vector3()) });
  }
  draw(m, target, clear = false) { quad.material = m; this.r.setRenderTarget(target); if (clear) { this.r.setClearColor(0, 0); this.r.clear(); } this.r.autoClear = false; this.r.render(qs, qc); this.r.autoClear = true; }
  /** world(t, sub) poses the scene; called once per sub-frame with real sub-frame time */
  frame(t, dt, world, overlay) {
    const { r, scene, camera: c, fx } = this, N = this.samples, m4 = new T.Matrix4(), v = new T.Vector3(), seed0 = Math.floor(t * 24) * 7.31;
    r.setRenderTarget(this.acc); r.setClearColor(0, 0); r.clear();
    for (let s = 0; s < N; s++) {
      const jx = halton(s + 1, 2) - .5, jy = halton(s + 1, 3) - .5; G.uSeed.value = (seed0 + s * 1.618) % 97; const ts = t + dt * .5 * (s + .5) / N; G.uT.value = ts;
      world(ts, s); c.aspect = this.W / this.H; c.updateProjectionMatrix(); c.updateMatrixWorld();
      const lights = this.lights || []; const home = lights.map(l => l.position.clone());
      lights.forEach((l, i) => { const a = 6.283 * halton(s + 1 + i * 3, 2), q = (l.userData.size ?? .03) * Math.sqrt(halton(s + 1, 3)); l.position.x += Math.cos(a) * q; l.position.y += Math.sin(a) * q; l.position.z += Math.cos(a * 2 + 1) * q; l.updateMatrixWorld(); l.target.updateMatrixWorld(); });
      // shadow maps: all live lights on the first pass, then two of them per pass in rotation (soft penumbrae still integrate over the frame)
      r.shadowMap.needsUpdate = true; const live = lights.filter(l => l.intensity > 0 || !l.shadow.map); lights.forEach(l => { const k = live.indexOf(l), up = k >= 0 && (s === 0 || live.length <= 2 || (k + s) % Math.ceil(live.length / 2) === 0); l.shadow.autoUpdate = false; l.shadow.needsUpdate = up; });
      for (const p of this.planars) if (p.active) { p.render(this); }
      c.setViewOffset(this.w, this.h, jx, jy, this.w, this.h); c.updateProjectionMatrix();
      r.setRenderTarget(this.main); r.setClearColor(this.bg ?? 0x000000, 1); r.clear(); r.render(scene, c);
      // volumetrics from up to two shadowed spots
      const V = this.mVol.uniforms, on = this.volLights.filter(l => l.shadow.map); m4.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse).invert(); V.iVP.value.copy(m4); c.getWorldPosition(V.cam.value); V.dens.value = on.length ? fx.fog : fx.fog * .5; V.nz.value = fx.fogNoise; V.amb.value.set(...fx.fogCol).multiplyScalar(fx.fogAmb ?? .02);
      for (const i of [0, 1]) { const l = on[i] || on[0]; if (!l) continue; const k = on[i] ? (l.userData.vol ?? 1) : 0; V['s' + i].value = l.shadow.map.depthTexture; V['m' + i].value.copy(l.shadow.matrix); l.getWorldPosition(V['p' + i].value); l.target.getWorldPosition(v); V['d' + i].value.copy(v).sub(V['p' + i].value).normalize(); V['c' + i].value.set(l.color.r, l.color.g, l.color.b).multiplyScalar(l.intensity * k); V['a' + i].value.set(Math.cos(l.angle * (1 - l.penumbra)), Math.cos(l.angle)); }
      if (on.length) this.draw(this.mVol, this.vol); else { r.setRenderTarget(this.vol); r.setClearColor(0, 1); r.clear(); }
      const C = this.mComp.uniforms; C.nf.value.set(c.near, c.far); C.ao.value = fx.ao; C.focus.value = fx.focus; C.ap.value = fx.aperture; C.tanF.value = Math.tan(c.fov * Math.PI / 360); this.draw(this.mComp, this.comp);
      this.mAcc.uniforms.j.value.set(-jx / this.w, jy / this.h); this.mAcc.uniforms.k.value = 1 / N; this.draw(this.mAcc, this.acc);
      c.clearViewOffset(); lights.forEach((l, i) => l.position.copy(home[i]));
    }
    // bloom pyramid
    const b = this.bl; let src = this.acc, sw = this.W, sh = this.H; b.forEach((d, i) => { const u = this.mDown.uniforms; u.t.value = src.texture; u.p.value.set(1 / sw, 1 / sh); u.f.value = i ? 0 : (fx.bloomTh ?? .7); this.draw(this.mDown, d); src = d; sw = d.width; sh = d.height; });
    for (let i = b.length - 1; i > 0; i--) { const u = this.mUp.uniforms; u.t.value = b[i].texture; u.p.value.set(1 / b[i].width, 1 / b[i].height); u.k.value = .85; this.draw(this.mUp, b[i - 1]); }
    const f = this.mFin.uniforms; f.expo.value = fx.exposure; f.bloom.value = fx.bloom * .22; f.vig.value = fx.vignette; f.grain.value = fx.grain; f.ca.value = fx.ca; f.gl.value = fx.glitch; f.sat.value = fx.sat; f.con.value = fx.contrast; f.fade.value = fx.fade; f.white.value = fx.white; f.dist.value = fx.distort; f.scan.value = fx.scan; f.pulse.value = fx.pulse; f.dirt.value = fx.lensDirt; f.tint.value.set(...fx.tint); f.lift.value.set(...fx.lift);
    f.tO.value = overlay; f.cap.value = overlay ? 1 : 0; G.uT.value = t; this.draw(this.mFin, null);
  }
}

/** Planar reflection: renders the world from the mirrored camera. before()/after() let a shot change what the glass shows. */
export class Planar {
  constructor(w, h) { this.rt = rt(w, h, { depthBuffer: true }); this.cam = new T.PerspectiveCamera(); this.matrix = new T.Matrix4(); this.active = false; this.p = new T.Vector3(); this.n = new T.Vector3(0, 0, 1); this.before = this.after = null; }
  render(E) {
    const c = E.camera, k = this.cam, n = this.n, p = this.p, R = q => q.addScaledVector(n, -2 * q.dot(n)), pos = c.getWorldPosition(new T.Vector3()), view = R(pos.clone().sub(p)).add(p); if (pos.clone().sub(p).dot(n) < 0) return;
    const f = new T.Vector3(0, 0, -1).transformDirection(c.matrixWorld), u = new T.Vector3(0, 1, 0).transformDirection(c.matrixWorld); k.position.copy(view); k.up.copy(R(u)); k.lookAt(view.clone().add(R(f))); k.near = c.near; k.far = c.far; k.updateMatrixWorld(); k.projectionMatrix.copy(c.projectionMatrix);
    this.matrix.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse);
    const pl = new T.Plane().setFromNormalAndCoplanarPoint(n, p).applyMatrix4(k.matrixWorldInverse), cp = new T.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), P = k.projectionMatrix, e = P.elements, q = new T.Vector4((Math.sign(cp.x) + e[8]) / e[0], (Math.sign(cp.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); cp.multiplyScalar(2 / cp.dot(q)); e[2] = cp.x; e[6] = cp.y; e[10] = cp.z + 1 - .003; e[14] = cp.w; k.projectionMatrixInverse.copy(P).invert();
    this.before?.(); const vis = (this.hide || []).map(o => [o, o.visible]); vis.forEach(([o]) => o.visible = false);
    E.r.setRenderTarget(this.rt); E.r.setClearColor(this.bg ?? 0, 1); E.r.clear(); E.r.render(E.scene, k); vis.forEach(([o, v]) => o.visible = v); this.after?.();
  }
}
