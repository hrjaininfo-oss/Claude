// Real-time preview (needs a GPU browser): play / scrub / jump between shots, with the final mix when assets/mix_<part>.m4a exists.
export function ui(E, world, film) {
  const box = document.getElementById('ui'), el = (t, p = {}) => { const e = Object.assign(document.createElement(t), p); box.append(e); return e; }; box.textContent = ''; box.style.flexWrap = 'wrap'; box.style.alignItems = 'center';
  let part = 1, t = 0, playing = false, t0 = 0, wall = 0; const au = new Audio(); au.preload = 'auto';
  const sel = el('select', { ariaLabel: 'Part' }); for (const p of Object.values(film.parts)) sel.append(new Option(`Part ${p.id} – ${p.name || ''}`, p.id));
  const b = el('button', { textContent: '▶ Play' }), r = el('input', { type: 'range', min: 0, step: .01, ariaLabel: 'Time' }), jump = el('select', { ariaLabel: 'Shot' }), cap = el('label'), cc = Object.assign(document.createElement('input'), { type: 'checkbox', checked: true }), info = el('span'); r.style.width = '260px'; cap.append(cc, ' captions'); cc.onchange = () => { film.captions = cc.checked; draw(); };
  const draw = () => { film.frame(part, t); const s = film.shotAt(part, t); r.value = t; if (document.activeElement !== jump) jump.value = s.id; info.textContent = `${t.toFixed(1)} s · ${s.id} ${s.name}`; };
  const load = p => { part = p; t = 0; const P = film.parts[p]; r.max = P.dur - .05; jump.textContent = ''; for (const s of P.shots) jump.append(new Option(`${s.id} ${s.name}`, s.id)); au.src = `./assets/mix_${p}.m4a`; stop(); draw(); };
  const stop = () => { playing = false; au.pause(); b.textContent = '▶ Play'; }, seek = x => { t = x; try { au.currentTime = x; } catch { } t0 = x; wall = performance.now(); if (!playing) draw(); };
  const loop = () => { if (!playing) return; t = au.readyState > 2 && !au.paused ? au.currentTime : t0 + (performance.now() - wall) / 1000; if (t >= +r.max) { t = +r.max; stop(); } draw(); requestAnimationFrame(loop); };
  b.onclick = () => { if (playing) return stop(); if (t >= +r.max - .1) seek(0); playing = true; b.textContent = '❚❚ Pause'; t0 = t; wall = performance.now(); au.play().catch(() => { }); loop(); };
  r.oninput = () => seek(+r.value); sel.onchange = () => load(+sel.value); jump.onchange = () => { seek(film.parts[part].shots.find(s => s.id === jump.value).s + .01); jump.blur(); };
  addEventListener('keydown', e => { if (e.code === 'Space' && e.target === document.body) { e.preventDefault(); b.click(); } }); load(1);
}
