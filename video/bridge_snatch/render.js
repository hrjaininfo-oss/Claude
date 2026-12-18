// Renders scene.html frame by frame with headless Chromium.
// Usage: THREE_JS=/path/to/three.module.js node render.js <outDir> [fps] [t1,t2,... for stills only]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const here = __dirname;
const outDir = path.resolve(process.argv[2] || 'frames');
const fps = Number(process.argv[3] || 30);
const stills = process.argv[4] ? process.argv[4].split(',').map(Number) : null;
const threePath = process.env.THREE_JS;
if (!threePath || !fs.existsSync(threePath)) { console.error('Set THREE_JS to three.module.js'); process.exit(1); }
fs.mkdirSync(outDir, { recursive: true });

const server = http.createServer((req, res) => {
  const url = req.url.split('?')[0];
  const file = url === '/lib/three.module.js' ? threePath : path.join(here, url === '/' ? 'scene.html' : url);
  if (!file.startsWith(here) && file !== threePath) { res.writeHead(403); return res.end(); }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': file.endsWith('.js') ? 'text/javascript' : 'text/html' });
    res.end(data);
  });
});

(async () => {
  await new Promise(r => server.listen(0, r));
  const port = server.address().port;
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(`http://127.0.0.1:${port}/scene.html`);
  await page.waitForFunction('window.ready === true', null, { timeout: 120000 });

  if (stills) {
    for (const t of stills) {
      await page.evaluate(v => window.renderAt(v), t);
      await page.screenshot({ path: path.join(outDir, `still_${t.toFixed(2)}.png`) });
    }
  } else {
    fs.writeFileSync(path.join(outDir, 'events.json'), JSON.stringify(await page.evaluate(() => window.getEvents())));
    const duration = await page.evaluate(() => window.DURATION);
    const n = Math.round(duration * fps);
    const t0 = Date.now();
    for (let i = 0; i < n; i++) {
      await page.evaluate(v => window.renderAt(v), i / fps);
      await page.screenshot({ path: path.join(outDir, `f_${String(i).padStart(5, '0')}.png`) });
      if (i % 30 === 0) console.log(`frame ${i}/${n}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  }
  await browser.close();
  server.close();
})();
