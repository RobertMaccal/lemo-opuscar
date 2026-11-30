// Instagram cover: the opening moment (white domino, the mote falling) rendered by the real renderer
// with a closer camera, plus the title. → output/thumbnail.jpg (1080×1920) and output/thumbnail_4x5.jpg (grid crop)
import http from 'http'; import fs from 'fs'; import path from 'path';
import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { chromium } = createRequire(import.meta.url)('playwright');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => {
  const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r);
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.goto(`http://127.0.0.1:${srv.address().port}/index.html`);
await page.waitForFunction(() => window.READY || window.LOAD_ERROR);
const F = +(process.argv[2] || 98), Z = +(process.argv[3] || 200), OY = +(process.argv[4] || 640);
await page.evaluate(({ F, Z, OY }) => {
  const c = window.META.cam;
  c.zoom[F] = Z; c.oy[F] = OY; c.pitch[F] = 19 * Math.PI / 180;
  window.renderFrame(F);
  const cv = document.getElementById('c'), x = cv.getContext('2d');
  x.setTransform(1, 0, 0, 1, 0, 0);
  // tone curve: keep the blacks, lift the domino and the mote to a clean bright white
  const im = x.getImageData(0, 0, 1080, 1920), d = im.data, lut = new Uint8ClampedArray(256);
  for (let v = 0; v < 256; v++) { const u = v / 255; const w = Math.min(1, Math.max(0, (u - 0.16) / 0.3)), ws = w * w * (3 - 2 * w); lut[v] = 255 * (u * 0.8 * (1 - ws) + Math.min(1, Math.pow(u, 0.62) * 1.08) * ws); }
  for (let i = 0; i < d.length; i += 4) { d[i] = lut[d[i]]; d[i + 1] = lut[d[i + 1]]; d[i + 2] = lut[d[i + 2]]; }
  x.putImageData(im, 0, 0);
  // the mote's trail starts just under the title
  const g = x.createLinearGradient(0, 660, 0, 735);
  g.addColorStop(0, 'rgba(2,2,4,1)'); g.addColorStop(1, 'rgba(2,2,4,0)');
  x.fillStyle = g; x.fillRect(470, 300, 140, 435);
  x.fillStyle = 'rgba(2,2,4,1)'; x.fillRect(470, 300, 140, 360);
  x.textAlign = 'center'; x.textBaseline = 'alphabetic';
  x.shadowColor = 'rgba(0,0,0,0.9)'; x.shadowBlur = 30;
  // THE PERFECT / DOMINO / IMPOSSIBILITY
  x.fillStyle = 'rgba(255,255,255,0.82)';
  x.font = '600 46px Manrope'; x.letterSpacing = '19px';
  x.fillText('THE PERFECT', 540 + 9, 392);
  x.fillStyle = '#ffffff';
  x.font = '800 176px Manrope'; x.letterSpacing = '6px';
  x.fillText('DOMINO', 540 + 3, 562);
  x.fillStyle = '#ffffff';
  x.font = '700 70px Manrope'; x.letterSpacing = '12px';
  x.fillText('IMPOSSIBILITY', 540 + 6, 660);
  x.shadowBlur = 0;
}, { F, Z, OY });
const out = path.join(ROOT, 'output', 'thumbnail.jpg');
await page.screenshot({ path: out, type: 'jpeg', quality: 96, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
await page.screenshot({ path: path.join(ROOT, 'output', 'thumbnail_4x5.jpg'), type: 'jpeg', quality: 96, clip: { x: 0, y: 285, width: 1080, height: 1350 } });
console.log('wrote', out);
await browser.close(); srv.close();
