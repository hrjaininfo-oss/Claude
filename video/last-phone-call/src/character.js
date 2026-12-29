// Cast runtime: loads a procedural character GLB and drives it with a small control rig
// (pelvis, spine, look-at head, two-bone IK arms/legs, finger curls) plus a CPU facial-morph system.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as M from './materials.js';
const V = (a = 0, b = 0, c = 0) => new T.Vector3(a, b, c), Q = () => new T.Quaternion(); const E = new T.Euler();
const eu = (x = 0, y = 0, z = 0) => Q().setFromEuler(E.set(x, y, z, 'YXZ')); export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)); export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = t => { t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10); };
export const noise = (t, s = 0) => { const h = i => { const x = Math.sin((i + s * 57.3) * 127.1) * 43758.5453; return (x - Math.floor(x)) * 2 - 1; }, i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return lerp(h(i), h(i + 1), u); };
export const wob = (t, s, f = 1) => noise(t * f, s) * .65 + noise(t * f * 2.3, s + 9) * .35;
const basis = (d, n) => { const x = d.clone().normalize(), z = n.clone().addScaledVector(x, -n.dot(x)).normalize(), y = z.clone().cross(x); return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)); };
const raw = {}; const load = async n => raw[n] ??= fetch(`./assets/${n}.glb`).then(r => r.arrayBuffer());

export const REST = { pos: [0, 0, 0], yaw: 0, lean: [0, 0, 0], pelvis: [0, 0, 0], prot: [0, 0, 0], spine: [0, 0, 0], neck: [0, 0, 0], head: [0, 0, 0], shrug: [0, 0],
  handL: { p: [.27, .82, .04], f: [.05, -1, .08], n: [1, 0, .15], e: [.5, 0, -1] }, handR: { p: [-.27, .82, .04], f: [-.05, -1, .08], n: [-1, 0, .15], e: [-.5, 0, -1] },
  footL: { p: [.11, 0, .0], r: [0, .12, 0], k: [.15, 0, 1] }, footR: { p: [-.11, 0, .0], r: [0, -.12, 0], k: [-.15, 0, 1] }, curlL: .35, curlR: .35, thumbL: .2, thumbR: .2 };
export const pose = (o, b = REST) => { const r = { ...b }; for (const k in o) r[k] = (typeof o[k] === 'object' && !Array.isArray(o[k])) ? { ...b[k], ...o[k] } : o[k]; return r; };
export function mix(a, b, t) { if (t <= 0) return a; if (t >= 1) return b; const r = {}; for (const k in REST) { const x = a[k], y = b[k]; r[k] = typeof x === 'number' ? lerp(x, y, t) : Array.isArray(x) ? x.map((q, i) => lerp(q, y[i], t)) : { A: x, B: y, t }; } return r; }

export class Character {
  static async load(name, opt = {}) { const c = new Character(); await c.init(name, opt); return c; }
  async init(name, opt) {
    const buf = (await load(name)).slice(0), g = await new GLTFLoader().parseAsync(buf, ''); this.name = name; this.group = new T.Group(); this.root = new T.Matrix4(); this.face = {}; this.gaze = [0, 0]; this.parts = {};
    const ms = []; g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (o.isSkinnedMesh) ms.push(o); }); const sk = ms.find(m => m.name.startsWith('skin')) || ms[0];
    this.bones = {}; const bn = sk.skeleton.bones; this.rest = {}; bn.forEach((b, i) => { const p = new T.Matrix4().copy(sk.skeleton.boneInverses[i]).invert(); this.rest[b.name] = V().setFromMatrixPosition(p); this.bones[b.name] = b; });
    this.idx = bn.map(b => b.name); this.D = {}; this.P = {}; this.sm = {}; this.idx.forEach(n => { this.D[n] = Q(); this.P[n] = this.rest[n].clone(); this.sm[n] = new T.Matrix4(); });
    const R = this.rest; this.k = R.head.y / 1.60; this.neckLen = R.head.distanceTo(R.neck_01);
    const eyeY = R.eye_l.y, u = { uEyeP: { value: new T.Vector4(Math.abs(R.eye_l.x), eyeY, R.eye_l.z, (opt.k ?? 1)) } };
    this.mSkin = M.skin({ map: name, ...(opt.skin || {}), uniforms: u }); this.mEye = M.eye(opt.iris); this.mHair = M.hair(opt.hair, 6, 1, opt.grey || 0, opt.gloss ?? .42); this.mBrow = M.hair(opt.hair, 1, .95, (opt.grey || 0) * .6, .12);
    const cl = opt.cloth || {}, mats = { skin: this.mSkin, eye: this.mEye, hair: this.mHair, brows: this.mBrow, lash: M.lash(), teeth: M.teethMat(), mouthbag: M.mouthMat([.035, .008, .007], .95, true), tongue: M.mouthMat([.17, .042, .038], .55), cloth_top: M.cloth(cl.topTex || 'knit', cl.top ?? 0x16323b, 9, 1, cl.vary ?? 1), cloth_pants: M.cloth('fabric', cl.pants ?? 0x26282c, 9, 1, cl.vary ?? 1), cloth_coat: M.cloth('fabric', cl.coat ?? 0xb9bfc2, 10, 1, 0), glasses: M.plain(0x0a0a0b, .22), steth: M.plain(0x0c1118, .35) };
    const names = this.idx, bm = this.boneMatrices = new Float32Array(names.length * 16);
    for (const m of ms) {
      const n = m.name.replace(/_\d+$/, ''), mn = m.material.name.split('.')[0], ge = m.geometry, isHair = mn === 'hair'; const mt = n.startsWith('brows') ? mats.brows : mats[mn] || mats.cloth_top;
      if (ge.attributes.uv) { const a = ge.attributes.uv.array; if (!ge.userData.vf) { for (let i = 1; i < a.length; i += 2) a[i] = 1 - a[i]; ge.userData.vf = 1; } ge.setAttribute('huv', ge.attributes.uv); }
      if (mn === 'lash') { const p = ge.attributes.position, h = new Float32Array(p.count * 2), d = []; for (let i = 0; i < p.count; i++) { const x = p.getX(i), e = R[x > 0 ? 'eye_l' : 'eye_r'], q = V(x, p.getY(i), p.getZ(i)).sub(e); h[i * 2] = Math.atan2(q.y + .004, q.x * Math.sign(x)); d.push(q.length()); } const a = Math.min(...d), b = Math.max(...d); d.forEach((x, i) => h[i * 2 + 1] = (x - a) / (b - a)); ge.setAttribute('huv', new T.BufferAttribute(h, 2)); }
      if (mn === 'teeth') { const p = ge.attributes.position; for (let i = 0; i < p.count; i++) { p.setX(i, p.getX(i) * .82); p.setZ(i, p.getZ(i) - .0015); }
        // split the two jaws, drop the lower row behind the lip and store arch coordinates for the enamel shader
        const id = Array.from({ length: p.count }, (_, i) => i), find = i => { while (id[i] !== i) i = id[i] = id[id[i]]; return i; }, ix = ge.index.array, key = {}; for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i), p.getZ(i)].map(x => x.toFixed(5)).join(); if (k in key) id[find(i)] = find(key[k]); else key[k] = i; } for (let i = 0; i < ix.length; i += 3) { id[find(ix[i])] = find(ix[i + 1]); id[find(ix[i + 1])] = find(ix[i + 2]); }
        const jaw = {}; for (let i = 0; i < p.count; i++) { const j = jaw[find(i)] ??= { n: 0, y: 0, lo: 9, hi: -9, zb: 9 }; j.n++; j.y += p.getY(i); j.lo = Math.min(j.lo, p.getY(i)); j.hi = Math.max(j.hi, p.getY(i)); j.zb = Math.min(j.zb, p.getZ(i)); } const js = Object.values(jaw), mid = js.reduce((a, j) => a + j.y / j.n, 0) / js.length, aT = new Float32Array(p.count * 3); this.jaws = js.map(j => [j.n, j.lo, j.hi, j.zb]);
        for (let i = 0; i < p.count; i++) { const j = jaw[find(i)], low = j.y / j.n < mid; aT[i * 3] = Math.atan2(p.getX(i), p.getZ(i) - .097); aT[i * 3 + 1] = low ? j.hi - p.getY(i) : p.getY(i) - j.lo; aT[i * 3 + 2] = low ? 1 : 0; if (low) p.setY(i, p.getY(i) - .0022); } ge.setAttribute('aT', new T.BufferAttribute(aT, 3)); } if (mn === 'skin') ge.setAttribute('rest', ge.attributes.position.clone());
      if (opt.coat && mn === 'cloth_top') { const p = ge.attributes.position, ix = ge.index.array, k = []; for (let i = 0; i < ix.length; i += 3) if (Math.max(p.getZ(ix[i]), p.getZ(ix[i + 1]), p.getZ(ix[i + 2])) > -.005) k.push(ix[i], ix[i + 1], ix[i + 2]); ge.setIndex(k); }   // the shirt back is hidden by the coat
      if (isHair) { const p = ge.attributes.position, uv = ge.attributes.uv, ix = ge.index.array, tn = new Float32Array(p.count * 3), a = V(), b = V(), c = V(); for (let i = 0; i < ix.length; i += 3) { const [i0, i1, i2] = [ix[i], ix[i + 1], ix[i + 2]]; a.fromBufferAttribute(p, i0); b.fromBufferAttribute(p, i1).sub(a); c.fromBufferAttribute(p, i2).sub(a); const v0 = uv.getY(i0), dv1 = uv.getY(i1) - v0, dv2 = uv.getY(i2) - v0, du1 = uv.getX(i1) - uv.getX(i0), du2 = uv.getX(i2) - uv.getX(i0), d = du1 * dv2 - du2 * dv1; if (Math.abs(d) < 1e-9) continue; c.multiplyScalar(du1 / d).addScaledVector(b, -du2 / d); for (const q of [i0, i1, i2]) { tn[q * 3] += c.x; tn[q * 3 + 1] += c.y; tn[q * 3 + 2] += c.z; } } ge.setAttribute('htan', new T.BufferAttribute(tn, 3)); }
      let o = new T.SkinnedMesh(ge, mt); o.name = n; o.skeleton = m.skeleton; o.bindMode = 'detached'; o.bindMatrix.identity(); o.bindMatrixInverse.identity(); o.frustumCulled = false; o.castShadow = !['lash', 'eye', 'teeth', 'tongue', 'mouthbag'].includes(mn) && !n.startsWith('brows'); o.receiveShadow = true; o.matrixAutoUpdate = false;
      if (ge.morphAttributes.position) this.addMorphs(o, m.morphTargetDictionary); this.group.add(o); (this.parts[n] ??= []).push(o);
    }
    this.skel = sk.skeleton; const self = this; for (const m of ms) m.skeleton.update = function () { for (let i = 0; i < names.length; i++) self.sm[names[i]].toArray(this.boneMatrices, i * 16); this.boneTexture && (this.boneTexture.needsUpdate = true); }; this.skels = [...new Set(ms.map(m => m.skeleton))];
    const F = (s) => { const w = R['hand_' + s], f = R['middle_01_' + s].clone().sub(w), ac = R['index_01_' + s].clone().sub(R['pinky_01_' + s]); const n = s === 'l' ? ac.clone().cross(f) : f.clone().cross(ac); return { f, n: n.normalize() }; }; this.hr = { l: F('l'), r: F('r') };
    return this;
  }
  addMorphs(o, dict) {
    const ge = o.geometry, pos = ge.attributes.position, n = pos.count, base = pos.array.slice(), nb = ge.attributes.normal.array.slice(), ix = ge.index.array; const key = i => base[i * 3].toFixed(5) + base[i * 3 + 1].toFixed(5) + base[i * 3 + 2].toFixed(5), map = new Map(), weld = new Int32Array(n); for (let i = 0; i < n; i++) { const k = key(i); if (!map.has(k)) map.set(k, i); weld[i] = map.get(k); }
    const nrm = (p, touch) => { const N = new Float32Array(n * 3); for (let i = 0; i < ix.length; i += 3) { const a = weld[ix[i]], b = weld[ix[i + 1]], c = weld[ix[i + 2]]; if (touch && !(touch[a] || touch[b] || touch[c])) continue; const ax = p[b * 3] - p[a * 3], ay = p[b * 3 + 1] - p[a * 3 + 1], az = p[b * 3 + 2] - p[a * 3 + 2], bx = p[c * 3] - p[a * 3], by = p[c * 3 + 1] - p[a * 3 + 1], bz = p[c * 3 + 2] - p[a * 3 + 2], x = ay * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay * bx; for (const q of [a, b, c]) { N[q * 3] += x; N[q * 3 + 1] += y; N[q * 3 + 2] += z; } } for (let i = 0; i < n; i++) { const l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; N[i * 3] /= l; N[i * 3 + 1] /= l; N[i * 3 + 2] /= l; } return N; };
    const hair = !!ge.attributes.htan, targets = {}; for (const [name, k] of Object.entries(dict)) { const d = ge.morphAttributes.position[k].array, rel = ge.morphTargetsRelative, idx = [], touch = new Uint8Array(n), p = base.slice(); for (let i = 0; i < n; i++) { const dx = d[i * 3] - (rel ? 0 : base[i * 3]), dy = d[i * 3 + 1] - (rel ? 0 : base[i * 3 + 1]), dz = d[i * 3 + 2] - (rel ? 0 : base[i * 3 + 2]); if (Math.abs(dx) + Math.abs(dy) + Math.abs(dz) > 2e-6) { idx.push(i); touch[weld[i]] = 1; p[i * 3] += dx; p[i * 3 + 1] += dy; p[i * 3 + 2] += dz; } } if (!idx.length) continue;
      const N0 = hair ? null : nrm(base, touch), N1 = hair ? null : nrm(p, touch), dv = new Float32Array(idx.length * 6); idx.forEach((i, j) => { const w = weld[i]; for (let c = 0; c < 3; c++) { dv[j * 6 + c] = p[i * 3 + c] - base[i * 3 + c]; dv[j * 6 + 3 + c] = hair ? 0 : N1[w * 3 + c] - N0[w * 3 + c]; } }); targets[name] = { idx: new Uint32Array(idx), dv }; }
    ge.morphAttributes = {}; pos.setUsage(T.DynamicDrawUsage); (this.morphs ??= []).push({ ge, base, nb, targets });
  }
  setFace(w) {
    if (Character.sub > 0 && this.faced) return; this.faced = true;   // one facial solve per frame is enough (sub-frames only refine the body)
    for (const m of this.morphs || []) { const p = m.ge.attributes.position, q = m.ge.attributes.normal, a = p.array, b = q.array; a.set(m.base); b.set(m.nb); for (const k in w) { const x = w[k], t = m.targets[k]; if (!t || Math.abs(x) < .002) continue; const { idx, dv } = t; for (let i = 0, j = 0; i < idx.length; i++, j += 6) { const v = idx[i] * 3; a[v] += x * dv[j]; a[v + 1] += x * dv[j + 1]; a[v + 2] += x * dv[j + 2]; b[v] += x * dv[j + 3]; b[v + 1] += x * dv[j + 4]; b[v + 2] += x * dv[j + 5]; } } p.needsUpdate = q.needsUpdate = true; }
  }
  set visible(v) { this.group.visible = v; } get visible() { return this.group.visible; }
  /** resolve a hand spec to character space; sp: 'root' | 'head' | 'chest' | 'world' */
  hand(h, s) {
    if (h.A) { const a = this.hand(h.A, s), b = this.hand(h.B, s); return { p: a.p.lerp(b.p, h.t), q: a.q.slerp(b.q, h.t), e: a.e.lerp(b.e, h.t) }; }
    const p = V(...h.p), f = V(...h.f), n = V(...h.n), e = V(...h.e), r = this.hr[s]; let D = null, O = null;
    if (h.sp === 'head') { D = this.D.head; O = this.P.head; } else if (h.sp === 'chest') { D = this.D.spine_03; O = this.P.spine_03; }
    if (D) { p.applyQuaternion(D).add(O); f.applyQuaternion(D); n.applyQuaternion(D); e.applyQuaternion(D); }
    if (h.sp === 'world') { const iv = this.root.clone().invert(); p.applyMatrix4(iv); f.transformDirection(iv); n.transformDirection(iv); }
    return { p, q: basis(f, n).multiply(basis(r.f, r.n).invert()), e };
  }
  foot(h) { if (h.A) { const a = this.foot(h.A), b = this.foot(h.B); return { p: a.p.lerp(b.p, h.t), q: a.q.slerp(b.q, h.t), k: a.k.lerp(b.k, h.t) }; } return { p: V(...h.p), q: eu(...h.r), k: V(...h.k) }; }
  limb(a, b, c, tgt, pole, restHinge) {
    const { rest: R, P, D } = this, A = P[a], l1 = R[a].distanceTo(R[b]), l2 = R[b].distanceTo(R[c]), d = tgt.clone().sub(A); let L = d.length(); const mx = (l1 + l2) * .9985; if (L > mx) { d.multiplyScalar(mx / L); L = mx; } L = Math.max(L, Math.abs(l1 - l2) + .02); const dir = d.clone().normalize(), ca = clamp((l1 * l1 + L * L - l2 * l2) / (2 * l1 * L), -1, 1), pd = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize();
    const mid = A.clone().addScaledVector(dir, l1 * ca).addScaledVector(pd, l1 * Math.sqrt(1 - ca * ca)), end = A.clone().addScaledVector(dir, L), hinge = pd.clone().cross(dir).normalize(), r1 = R[b].clone().sub(R[a]), r2 = R[c].clone().sub(R[b]);
    D[a].copy(basis(mid.clone().sub(A), hinge).multiply(basis(r1, restHinge).invert())); P[b].copy(mid); D[b].copy(basis(end.clone().sub(mid), hinge).multiply(basis(r2, restHinge).invert())); P[c].copy(end);
  }
  child(n, p, q) { const { P, D, rest: R } = this; P[n].copy(R[n]).sub(R[p]).applyQuaternion(D[p]).add(P[p]); D[n].copy(D[p]); if (q) D[n].multiply(q); }
  apply(p, { look, lookW = 0, breathe = 1, t = 0, tremble = 0, gaze } = {}) {
    const { P, D, rest: R } = this; this.root.compose(V(...p.pos), eu(p.lean[0], p.yaw + p.lean[1], p.lean[2]), V(1, 1, 1));
    const br = Math.sin(t * 1.9 * (1 + tremble * .9)) * .5 + .5, B = breathe; D.Root.identity(); P.Root.copy(R.Root);
    P.pelvis.copy(R.pelvis).add(V(...p.pelvis)).add(V(wob(t, 1, .35) * .005, 0, wob(t, 2, .3) * .004)); D.pelvis.copy(eu(...p.prot));
    const s = p.spine.map(x => x / 3); this.child('spine_01', 'pelvis', eu(s[0], s[1], s[2])); this.child('spine_02', 'spine_01', eu(s[0] - br * .010 * B, s[1], s[2])); this.child('spine_03', 'spine_02', eu(s[0] - br * .016 * B, s[1] + wob(t, 3, .4) * .01, s[2]));
    const tr = tremble * .010; this.child('neck_01', 'spine_03', eu(p.neck[0] + br * .015 * B, p.neck[1], p.neck[2])); this.child('head', 'neck_01', eu(p.head[0] + wob(t, 4, .5) * .012 + noise(t * 11, 5) * tr, p.head[1] + wob(t, 6, .45) * .016 + noise(t * 12, 7) * tr, p.head[2] + wob(t, 8, .4) * .010));
    if (look && lookW > 0) { const w = V(...look).applyMatrix4(this.root.clone().invert()).sub(P.head.clone().add(V(0, .09, .06).applyQuaternion(D.head))).normalize(), base = D.spine_03, l = w.clone().applyQuaternion(base.clone().invert()), yaw = clamp(Math.atan2(l.x, l.z), -1.25, 1.25), pit = clamp(-Math.asin(clamp(l.y, -1, 1)), -.65, .75), h = base.clone().multiply(eu(pit * .92, yaw, 0)); D.head.slerp(h, lookW); D.neck_01.slerp(base.clone().multiply(eu(pit * .4, yaw * .45, 0)), lookW); this.P.head.copy(R.head).sub(R.neck_01).applyQuaternion(D.neck_01).add(P.neck_01); }
    // eyes: converge on gaze target, else small saccades
    const hq = D.head; let gx = this.gaze[0], gy = this.gaze[1]; if (gaze) { const e = V(...gaze).applyMatrix4(this.root.clone().invert()).sub(P.head.clone().add(V(0, .09, .06).applyQuaternion(hq))).applyQuaternion(hq.clone().invert()); gx = clamp(Math.atan2(e.x, e.z), -.6, .6); gy = clamp(-Math.atan2(e.y, Math.hypot(e.x, e.z)), -.42, .42); }
    const sc = Math.floor(t * 2.3 + noise(t * .7, 31) * .6); gx += noise(sc, 21) * .022; gy += noise(sc, 22) * .014; for (const q of 'lr') this.child('eye_' + q, 'head', eu(gy, gx + (q === 'l' ? -.018 : .018), 0)); this.gy = gy; this.mEye.userData.u.uUp.value.set(0, 1, 0).applyQuaternion(hq).transformDirection(this.root);
    for (const [q, S] of [['l', 'L'], ['r', 'R']]) {
      const sg = q === 'l' ? 1 : -1, h = this.hand(p['hand' + S], q), j = tremble * .0035; h.p.add(V(noise(t * 13, 40 + sg) * j, noise(t * 12, 42 + sg) * j, noise(t * 14, 44 + sg) * j)); const up = clamp((h.p.y - P.spine_03.y - .05) / .5), sh = p.shrug[q === 'l' ? 0 : 1] + up * .28 + br * .012 * B; this.child('clavicle_' + q, 'spine_03', eu(0, -sg * clamp((h.p.z - .15) * .5, 0, .25), sg * sh)); this.child('upperarm_' + q, 'clavicle_' + q);
      this.limb('upperarm_' + q, 'lowerarm_' + q, 'hand_' + q, h.p, h.e, V(0, -.25, -1).cross(R['hand_' + q].clone().sub(R['upperarm_' + q])).normalize()); D['hand_' + q].copy(h.q);
      const cu = p['curl' + S], th = p['thumb' + S], nn = this.hr[q].n, ff = this.hr[q].f.clone().normalize(), ax = nn.clone().cross(ff).normalize(); ['index', 'middle', 'ring', 'pinky'].forEach((f, i) => { const c0 = (Array.isArray(cu) ? cu[i] : cu) * (1 + i * .06) + noise(t * 1.3, 60 + i + sg) * .03; const a = Q().setFromAxisAngle(ax, c0 * 1.15), b = Q().setFromAxisAngle(ax, c0 * 1.45); this.child(`${f}_01_${q}`, 'hand_' + q, a); this.child(`${f}_02_${q}`, `${f}_01_${q}`, b); this.child(`${f}_03_${q}`, `${f}_02_${q}`, Q().setFromAxisAngle(ax, c0 * .9)); });
      const ta = Q().setFromAxisAngle(ff, -sg * th * .7).multiply(Q().setFromAxisAngle(ax, th * .35)); this.child(`thumb_01_${q}`, 'hand_' + q, ta); this.child(`thumb_02_${q}`, `thumb_01_${q}`, Q().setFromAxisAngle(ax, th * .4)); this.child(`thumb_03_${q}`, `thumb_02_${q}`, Q().setFromAxisAngle(ax, th * .5));
      this.child('thigh_' + q, 'pelvis'); const f = this.foot(p['foot' + S]), ank = R['foot_' + q], tgt = f.p.clone().add(V(0, ank.y, 0)); this.limb('thigh_' + q, 'calf_' + q, 'foot_' + q, tgt, f.k, V(0, 0, 1).cross(R['foot_' + q].clone().sub(R['thigh_' + q])).normalize()); D['foot_' + q].copy(f.q); this.child('ball_' + q, 'foot_' + q);
    }
    const m = new T.Matrix4(), one = V(1, 1, 1); for (const n of this.idx) { const r = R[n]; m.makeTranslation(-r.x, -r.y, -r.z); this.sm[n].compose(P[n], D[n], one).multiply(m).premultiply(this.root); }
  }
  /** world transform of a joint-attached object; off is given in rest-pose axes of that joint */
  attach(o, bone, off = [0, 0, 0], q = Q()) { o.matrixAutoUpdate = false; o.matrix.compose(V(...off).applyQuaternion(this.D[bone]).add(this.P[bone]), this.D[bone].clone().multiply(q), V(1, 1, 1)).premultiply(this.root); o.matrixWorldNeedsUpdate = true; }
  /** seat a flat object in the palm: screen faces away from the palm, long axis swung by tw from the finger direction */
  hold(o, s = 'r', { d = .092, out = .036, tw = .42, side = 0, scale = 1 } = {}) {
    const q = this.D['hand_' + s], f = this.hr[s].f.clone().applyQuaternion(q).normalize(), n = this.hr[s].n.clone().applyQuaternion(q); n.addScaledVector(f, -n.dot(f)).normalize(); const x = f.clone().cross(n), y = f.clone().multiplyScalar(Math.cos(tw)).addScaledVector(x, Math.sin(tw) * (s === 'r' ? 1 : -1)).normalize(), z = n.clone().negate(), xx = y.clone().cross(z);
    o.matrixAutoUpdate = false; o.matrix.makeBasis(xx, y, z).setPosition(this.P['hand_' + s].clone().addScaledVector(f, d).addScaledVector(n, -out).addScaledVector(x, side)).scale(V(scale, scale, scale)).premultiply(this.root); o.matrixWorldNeedsUpdate = true;
  }
  world(bone, off = [0, 0, 0]) { return V(...off).applyQuaternion(this.D[bone]).add(this.P[bone]).applyMatrix4(this.root); }
}

// ------------------------------------------------------------------ expressions
export const FACE = {
  neutral: {}, calm: { browInner: .05 }, worried: { browInner: .65, browDown: .25, wideL: .15, wideR: .15, frown: .25 }, fear: { browInner: .9, browUp: .55, wideL: .85, wideR: .85, retract: .35, partLate: .25, flare: .4, platysma: .25, open: .10 }, terror: { browInner: 1, browUp: .8, wideL: 1.1, wideR: 1.1, retract: .55, grimace: .35, open: .42, flare: .7, platysma: .7 },
  puzzled: { browDown: .45, browInner: .35, slit: .22, press: .15 }, laugh: { smile: .75, slit: .35, browOuter: .3, open: .14, partLate: .3 }, focus: { browDown: .35, slit: .15 }, cry: { browInner: 1, browDown: .3, slit: .30, frown: .45, grimace: .22, lipUp: .15, flare: .25 }, dead: { slit: .05, wideL: .2, wideR: .2 }, sinister: { browDown: .55, smile: .60, slit: .12, press: .1 }, shock: { browUp: .9, browInner: .4, wideL: 1, wideR: 1, open: .30, flare: .3 }, asleep: { blinkL: 1, blinkR: 1 }, kind: { smile: .25, browInner: .2 },
};
export const blend = (...a) => { const r = {}; for (const [f, w] of a) for (const k in f) r[k] = (r[k] || 0) + f[k] * w; return r; };
/** visemes: Float32 rows [open, round, wide, press, teeth] at 60 Hz */
export function visemeFace(v, amp = 1) { const [o, r, w, p, t] = v; return { open: o * .62 * amp, purse: r * .75 * amp, protrude: r * .45 * amp, retract: w * .40 * amp, partLate: (w * .22 + t * .30) * amp, press: p * .8, part: t * .25 * amp, lipUp: o * .08 }; }
export function blinkAt(t, seed = 0, rate = .28) { const c = Math.floor(t * rate + seed * .37), h = Math.sin((c + seed * 13.1) * 91.7) * 43758.5453, at = (c + .15 + .7 * (h - Math.floor(h)) - seed * .37) / rate, d = t - at; return d < 0 || d > .26 ? 0 : d < .07 ? d / .07 : d < .11 ? 1 : 1 - (d - .11) / .15; }
