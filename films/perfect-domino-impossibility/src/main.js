// Browser entry: loads the precomputed data, builds the renderer and exposes the frame contract
//   window.renderFrame(frameIndex)  — draws one frame (deterministic)
//   window.render(t)                — same, by time in seconds (frame = round(t·30))
//   window.DUR, window.READY
import { FPS, FRAMES, DUR, OUT_W, OUT_H } from './config.js';
import { DominoField, parseBin } from './dominoField.js';
import { createRenderer } from './renderer.js';

async function load() {
  const font = new FontFace('Manrope', 'url(fonts/Manrope.ttf)', { weight: '200 800' });
  document.fonts.add(await font.load());
  const [fb, eb, meta] = await Promise.all([
    fetch('data/field.bin').then(r => r.arrayBuffer()),
    fetch('data/events.bin').then(r => r.arrayBuffer()),
    fetch('data/meta.json').then(r => r.json())
  ]);
  const field = new DominoField(parseBin(fb));
  const ev = parseBin(eb);
  const canvas = document.getElementById('c');
  canvas.width = OUT_W; canvas.height = OUT_H;
  const R = createRenderer(canvas, { field, ev, meta });
  window.renderFrame = f => R.renderFrame(Math.max(0, Math.min(FRAMES - 1, f | 0)));
  window.render = t => window.renderFrame(Math.round(t * FPS));
  window.DUR = DUR;
  window.META = meta;
  window.renderFrame(0);
  window.READY = true;
  // interactive preview: ?play plays in real time (with the soundtrack if it has been rendered)
  if (location.search.includes('play')) {
    const audio = new Audio('output/audio.wav');
    let t0 = null;
    const btn = document.getElementById('play');
    btn.style.display = 'block';
    btn.onclick = () => { btn.style.display = 'none'; audio.currentTime = 0; audio.play().catch(() => {}); t0 = performance.now(); requestAnimationFrame(tick); };
    function tick(now) {
      const t = audio.currentTime > 0 && !audio.paused ? audio.currentTime : (now - t0) / 1000;
      window.render(t % DUR);
      if (t < DUR) requestAnimationFrame(tick); else btn.style.display = 'block';
    }
  }
}
load().catch(e => { console.error(e); document.title = 'ERROR ' + e.message; window.LOAD_ERROR = String(e && e.stack || e); });
