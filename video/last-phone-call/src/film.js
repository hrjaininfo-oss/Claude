// The film runtime: builds the timeline from the recorded voices, evaluates the active shot for any time t,
// and composites captions / titles. Any frame can be rendered independently, so rendering is parallel and resumable.
import * as T from 'three'; import { G } from './glsl.js'; import * as S from './screens.js'; import { Character, FACE, blend, visemeFace, blinkAt, lerp, clamp, ease, wob, noise } from './character.js'; import * as Po from './poses.js';
export const FPS = 24;
export const sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const v3 = (a, b, t) => a.map((x, i) => lerp(x, b[i], t));
/** camera move through keys [u, pos, look, fov, roll]; eased between keys */
export const path = (...k) => u => { let i = 0; while (i < k.length - 2 && u > k[i + 1][0]) i++; const a = k[i], b = k[Math.min(i + 1, k.length - 1)], t = a === b ? 0 : ease((u - a[0]) / (b[0] - a[0])); return { p: v3(a[1], b[1], t), l: v3(a[2], b[2], t), f: lerp(a[3], b[3], t), r: lerp(a[4] || 0, b[4] || 0, t) }; };
/** constant-speed drift (never settles, keeps every shot alive) */
export const dolly = (a, b) => u => ({ p: v3(a[0], b[0], u), l: v3(a[1], b[1], u), f: lerp(a[2], b[2], u), r: lerp(a[3] || 0, b[3] || 0, u) });

/** split long captions at sentence ends / commas, max ~62 characters */
const chunks = c => { if (c.length <= 62) return [c]; const o = []; for (const p of c.split(/(?<=[।?!…]|\.\.\.|,)\s+/)) { if (p.length > 62) { const w = p.split(' '), n = Math.ceil(p.length / 62), per = Math.ceil(w.length / n); for (let i = 0; i < n; i++) o.push(w.slice(i * per, (i + 1) * per).join(' ')); } else if (o.length && (o[o.length - 1] + p).length < 40) o[o.length - 1] += ' ' + p; else o.push(p); } return o; };

export class Film {
  constructor(E, w, ov) { this.E = E; this.w = w; this.ov = ov; this.last = {}; this.captions = true; this.vid = document.createElement('canvas'); this.vid.width = 432; this.vid.height = 768; }
  async init() {
    const [script, lines] = await Promise.all(['production/script.json', 'assets/voice/lines.json'].map(f => fetch(f).then(r => r.json()))); this.script = script; this.lines = lines; const { SHOTS } = await import('./shots.js'); this.parts = {};
    for (const p of script.parts) { let t = p.id === 1 ? .5 : .6; const L = {}, list = []; for (const l of p.lines) { t += l.pre || 0; const d = lines[l.id]?.dur ?? l.say.length / 13; L[l.id] = { ...l, s: t, e: t + d, vis: lines[l.id]?.vis, env: lines[l.id]?.env }; list.push(L[l.id]); t += d + l.gap; }
      const at = (id, k = 0, off = 0) => { const q = L[`p${p.id}_${id}`]; if (!q) throw new Error('no line ' + id); return lerp(q.s, q.e, k) + off; }, dur = t + 4.4, sh = SHOTS[p.id].map(s => ({ ...s, s: s.at(at) })).sort((a, b) => a.s - b.s); sh[0].s = 0; sh.forEach((s, i) => { s.e = i + 1 < sh.length ? sh[i + 1].s : t; s.d = s.e - s.s; }); this.parts[p.id] = { ...p, L, list, shots: sh, end: t, dur, at }; }
  }
  timeline() { return Object.values(this.parts).map(p => ({ id: p.id, name: p.name, dur: p.dur, end: p.end, lines: p.list.map(({ id, who, s, e, cap }) => ({ id, who, s, e, cap })), shots: p.shots.map(s => ({ id: s.id, set: s.set, s: s.s, e: s.e, name: s.name, cam: s.camNote, light: s.lightNote, vfx: s.vfx, action: s.action, sfx: (s.sfx || []).map(x => { const [a, ...r] = x; return [typeof a === 'function' ? a(p.at) : s.s + a, ...r]; }) })) })); }
  /** 60 Hz viseme row for whoever of `whos` is speaking at t */
  speech(P, whos, t) { for (const l of P.list) if (whos.includes(l.who) && t >= l.s && t < l.e && l.vis) { const f = (t - l.s) * 60, i = Math.min(l.vis.length - 1, f | 0), j = Math.min(l.vis.length - 1, i + 1), k = f - (f | 0); return { v: l.vis[i].map((x, q) => lerp(x, l.vis[j][q], k)), env: lerp(l.env[i], l.env[j], k), l }; } return null; }
  /** performance helper: expression + lip-sync + blinks + micro-movement */
  face(ch, base, t, { who = [], seed = 0, blink = 1, rate = .28, amp = 1, live = 1 } = {}) { const s = who.length ? this.speech(this.P, who, t) : null, b = blink * blinkAt(t, seed, rate); const f = blend([base, 1], [FACE.neutral, 1]); if (s) { const m = visemeFace(s.v, amp), damp = 1 - .75 * clamp(s.env * 1.5); for (const k of ['open', 'partLate', 'retract', 'grimace', 'frown', 'press']) if (f[k]) f[k] *= damp; for (const k in m) f[k] = (f[k] || 0) + m[k]; f.browUp = (f.browUp || 0) + s.env * .10; } if (live) { f.browInner = (f.browInner || 0) + wob(t, seed + 50, .8) * .06; f.flare = (f.flare || 0) + .10 + .10 * Math.sin(t * 1.9); f.slit = (f.slit || 0) + wob(t, seed + 60, .6) * .04; } const gz = Math.max(0, ch.gy || 0) * .9; f.blinkL = clamp((f.blinkL || 0) + b + gz, 0, 1); f.blinkR = clamp((f.blinkR || 0) + b * .98 + gz, 0, 1); if (b > .2) { f.wideL = (f.wideL || 0) * (1 - b); f.wideR = (f.wideR || 0) * (1 - b); } ch.setFace(f); return s; }
  phoneGlow(k = 1, c = [.45, .68, 1], off = .07, ear = 0) { if (ear) { off = .016; k *= .10; } const w = this.w, m = w.phone.matrix; w.phone.updateMatrix && w.phone.matrixAutoUpdate && w.phone.updateMatrix(); const p = new T.Vector3(0, .01, off).applyMatrix4(m); w.phoneL.position.copy(p); w.phoneL.color.setRGB(...c); w.phoneL.intensity = .085 * k; w.phoneL.distance = ear ? .12 : 0; }
  shotAt(part, t) { const s = this.parts[part].shots; let i = 0; while (i < s.length - 1 && t >= s[i + 1].s) i++; return s[i]; }
  pose(part, t, sub, shot) {
    const P = this.P = this.parts[part], w = this.w, E = this.E; shot ||= this.shotAt(part, t); const x = t - shot.s, u = clamp(x / shot.d); Character.sub = sub; w.reset(); w.use(shot.set);
    Object.assign(E.fx, { exposure: 3.1, bloom: .5, vignette: .55, grain: .05, ca: .0014, glitch: 0, sat: .96, tint: [1, 1, 1], contrast: 1.06, fade: 0, white: 0, distort: .03, ao: .8, fog: .02, fogCol: [.35, .5, .8], fogAmb: .02, fogNoise: .6, scan: 0, pulse: 0, lensDirt: .3 }, shot.set === 'hospital' ? { exposure: 1.3, fog: .010, vignette: .42, sat: .9 } : shot.set === 'exterior' ? { exposure: 2.6, fog: .012 } : {});
    const c = { w, E, P, t, x, u, d: shot.d, sub, film: this, at: P.at, say: k => { const l = P.L[`p${part}_${k}`]; return clamp((t - l.s) / (l.e - l.s)); }, on: k => { const l = P.L[`p${part}_${k}`]; return t >= l.s && t < l.e; } }; shot.act(c);
    const cm = (typeof shot.cam === 'function' ? shot.cam(u, c) : shot.cam), h = shot.hand ?? .6, C = E.camera; const n = (s, f = .5) => wob(t, s, f); C.position.set(cm.p[0] + n(11) * .010 * h, cm.p[1] + n(12) * .010 * h, cm.p[2] + n(13) * .010 * h); C.up.set(0, 1, 0); const l = new T.Vector3(cm.l[0] + n(14, .7) * .010 * h, cm.l[1] + n(15, .7) * .012 * h, cm.l[2]); if (cm.shake) { const s = cm.shake * .6; C.position.x += noise(t * 10, 1) * s; C.position.y += noise(t * 11, 2) * s; l.y += noise(t * 16, 3) * s; } C.lookAt(l); C.rotateZ(cm.r || 0); C.fov = cm.f; C.near = cm.near || .03;
    E.fx.focus = cm.foc ?? (shot.focus ? C.position.distanceTo(new T.Vector3(...(typeof shot.focus === 'function' ? shot.focus(c) : shot.focus))) : C.position.distanceTo(l)); E.fx.aperture = cm.ap ?? shot.ap ?? .010; shot.post?.(c, E.fx);
    if (x < .10 && shot.cut === 'glitch') E.fx.glitch = Math.max(E.fx.glitch, .8 * (1 - x / .10)); if (shot.in && x < shot.in) E.fx.fade = Math.max(E.fx.fade, 1 - x / shot.in); if (shot.out && shot.e - t < shot.out) E.fx.fade = Math.max(E.fx.fade, 1 - (shot.e - t) / shot.out);
    if (t > P.end) E.fx.fade = 1;
  }
  overlay(part, t) {
    const P = this.parts[part]; let cap = null, a = 0, who, card = null; if (this.captions) for (const l of P.list) if (t >= l.s - .05 && t < l.e + Math.min(.35, l.gap)) { cap = l.cap; who = l.who; a = clamp((t - l.s + .05) / .12) * clamp((l.e + Math.min(.35, l.gap) - t) / .12); const ch = chunks(cap); if (ch.length > 1) { const k = clamp((t - l.s) / (l.e - l.s), 0, .999) * cap.length; let n = 0; for (const x of ch) { n += x.length + 1; if (k < n) { cap = x; break; } } } }
    const ts = P.shots.find(s => s.title); if (ts) { const x = t - ts.s - (ts.titleAt || 0), d = 2.9; if (x > 0 && x < d) card = { a: clamp(x / .35) * clamp((d - x) / .5), y: .115, lines: [{ s: 'THE LAST', z: 60, ls: 26 - x * 3, w: 300, c: '#dfe7f2' }, { s: 'PHONE CALL', z: 104, ls: 8 + x * 1.5, w: 800, c: '#fff', glow: 'rgba(90,150,255,.35)', dy: 112 }, { s: `PART ${part}  ·  ${P.name_hi}`, z: 42, w: 600, c: '#ff8d84', dy: 84 }] }; }
    if (t > P.end + .5) { const x = t - P.end - .5, L = P.end_text.split('\n'); card = { a: clamp(x / .5) * clamp((P.dur - t) / .35), y: .40, lines: [...L.map((s, i) => ({ s, z: 66, w: 700, c: '#fff', dy: i ? 98 : 0, glow: 'rgba(90,140,220,.3)' })), { s: P.end_sub, z: 46, w: 600, c: '#ff8d84', dy: 130 }] }; cap = null; }
    return this.ov.caption(cap, a, who, card);
  }
  /** render one finished frame to the canvas */
  frame(part, t, opt = {}) {
    const P = this.parts[part], sh = this.shotAt(part, t), E = this.E; this.P = P;
    if (sh.video && t < P.end) { const n = E.samples; E.samples = 1; const vs = P.shots.find(s => s.id === sh.video) || Object.values(this.parts).flatMap(p => p.shots).find(s => s.id === sh.video); E.frame(t, 1 / FPS, (tt, s) => { this.pose(part, tt, s, { ...vs, s: t - 1, e: t + 5, d: 6, sync: 1 }); }, null); this.vid.getContext('2d').drawImage(E.r.domElement, 0, 0, 432, 768); E.samples = n; }
    const ov = this.overlay(part, t); if (t > P.end + .1) { const n = E.samples; E.samples = 1; E.frame(t, 1 / FPS, (tt, s) => this.pose(part, Math.min(tt, P.end + .2), s, sh), ov); E.samples = n; return; } E.frame(t, 1 / FPS, (tt, s) => this.pose(part, Math.min(tt, sh.e - 1e-4), s, sh), ov);
  }
}
