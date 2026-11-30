// Offline, deterministic export (Node). No screen recording: every frame is rendered by renderFrame(f)
// in headless Chromium and piped straight into ffmpeg.
//
//   node src/export.js stills <frame> [<frame> …] [--out dir]   review stills (JPEG)
//   node src/export.js video [--workers 3]                       → output/video.mp4 (H.264, yuv420p, 30 fps)
//   node src/export.js mux                                       video + output/audio.wav → output/perfect_domino_impossibility.mp4
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn, execFileSync } from 'child_process';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';
import { FPS, FRAMES, OUT_W, OUT_H } from './config.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'output');
fs.mkdirSync(OUT, { recursive: true });
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const cmd = args[0];

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.bin': 'application/octet-stream', '.ttf': 'font/ttf', '.wav': 'audio/wav' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); rsp.end(); return; }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
      fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

async function openPage(port) {
  const browser = await chromium.launch({ args: ['--disable-gpu-vsync', '--force-color-profile=srgb'] });
  const page = await browser.newPage({ viewport: { width: OUT_W, height: OUT_H }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(`http://127.0.0.1:${port}/index.html`);
  await page.waitForFunction(() => window.READY === true || window.LOAD_ERROR, null, { timeout: 180000 });
  const le = await page.evaluate(() => window.LOAD_ERROR);
  if (le || errors.length) throw new Error('page failed: ' + (le || errors.join('\n')));
  return { browser, page, errors };
}

async function grab(page) {
  return page.screenshot({ type: 'jpeg', quality: 94, clip: { x: 0, y: 0, width: OUT_W, height: OUT_H } });
}

async function stills() {
  const srv = await serve();
  const { browser, page, errors } = await openPage(srv.address().port);
  const dir = path.resolve(opt('--out', path.join(ROOT, 'stills')));
  fs.mkdirSync(dir, { recursive: true });
  const frames = args.slice(1).filter((a, k, all) => !a.startsWith('--') && all[k - 1] !== '--out').map(Number);
  for (const f of frames) {
    const t0 = Date.now();
    await page.evaluate(f => window.renderFrame(f), f);
    if (errors.length) throw new Error(errors.join('\n'));
    const ms = Date.now() - t0;
    const file = path.join(dir, `f${String(f).padStart(4, '0')}.jpg`);
    fs.writeFileSync(file, await grab(page));
    console.log(file, `${ms} ms`);
  }
  await browser.close(); srv.close();
}

async function video() {
  const WK = +opt('--workers', 4), SEG = 45;
  const srv = await serve();
  const port = srv.address().port;
  const segDir = path.join(OUT, '.segs'); fs.rmSync(segDir, { recursive: true, force: true }); fs.mkdirSync(segDir);
  const segs = []; for (let a = 0; a < FRAMES; a += SEG) segs.push([a, Math.min(FRAMES, a + SEG)]);
  let next = 0, done = 0; const t0 = Date.now();
  await Promise.all([...Array(WK)].map(async () => {
    const { browser, page, errors } = await openPage(port);
    while (next < segs.length) {
      const si = next++, [a, b] = segs[si];
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
        '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-r', String(FPS), `seg_${String(si).padStart(3, '0')}.mp4`], { cwd: segDir, stdio: ['pipe', 'inherit', 'inherit'] });
      const closed = new Promise(r => ff.on('close', r));
      for (let f = a; f < b; f++) {
        await page.evaluate(f => window.renderFrame(f), f);
        if (errors.length) throw new Error(`frame ${f}: ` + errors.join('\n'));
        const buf = await grab(page);
        if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      }
      ff.stdin.end();
      if (await closed !== 0) throw new Error(`ffmpeg failed on segment ${si}`);
      done++; console.log(`segment ${si} (${a}-${b - 1}) done  ${done}/${segs.length}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await browser.close();
  }));
  fs.writeFileSync(path.join(segDir, 'list.txt'), segs.map((_, i) => `file 'seg_${String(i).padStart(3, '0')}.mp4'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', path.join(OUT, 'video.mp4')], { cwd: segDir, stdio: 'inherit' });
  fs.rmSync(segDir, { recursive: true, force: true });
  srv.close();
  console.log('video done', ((Date.now() - t0) / 1000).toFixed(0) + 's');
}

function mux() {
  const v = path.join(OUT, 'video.mp4'), a = path.join(OUT, 'audio.wav'), o = path.join(OUT, 'perfect_domino_impossibility.mp4');
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', v, '-i', a, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-ac', '2', '-t', String(FRAMES / FPS), '-movflags', '+faststart', o], { stdio: 'inherit' });
  console.log('wrote', o);
}

if (cmd === 'stills') await stills();
else if (cmd === 'video') await video();
else if (cmd === 'mux') mux();
else { console.log('usage: node src/export.js stills <frames…> | video [--workers n] | mux'); process.exit(2); }
