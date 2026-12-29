import * as T from 'three';
import { Engine } from './engine.js'; import { World } from './world.js'; import { Overlay } from './screens.js'; import { G } from './glsl.js'; import * as C from './character.js'; import * as S from './screens.js'; import * as Po from './poses.js';
const q = new URLSearchParams(location.search), RENDER = q.has('render'), H = +(q.get('h') || (RENDER ? 1920 : 960)), W = Math.round(H * 9 / 16);
if (RENDER) document.body.classList.add('h');
const E = new Engine(document.getElementById('c'), W, H, { scale: +(q.get('scale') || (RENDER ? .75 : 1)), samples: +(q.get('ss') || (RENDER ? 8 : 1)) });
const need = q.get('sets') ? Object.fromEntries(q.get('sets').split(',').map(k => [k, 1])) : undefined;
const world = await World.create(E, need), ov = new Overlay(W, H); Object.assign(window, { E, world, ov, T, G, C, S, Po });
try { const { Film } = await import('./film.js'); window.film = new Film(E, world, ov); await film.init(); } catch (e) { if (!RENDER) throw e; window.filmError = String(e.stack || e); }
if (!RENDER) { const { ui } = await import('./player.js'); ui(E, world, film); }
window.ready = true;
