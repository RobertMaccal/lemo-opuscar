// Browser entry: window.renderFrame(f), window.render(t), DUR, READY
import { FPS, FRAMES, DUR, OUT_W, OUT_H } from './config.js';
import { createRenderer } from './renderer.js';
async function load() {
  const font = new FontFace('Manrope', 'url(fonts/Manrope.ttf)', { weight: '200 800' });
  document.fonts.add(await font.load());
  const canvas = document.getElementById('c');
  canvas.width = OUT_W; canvas.height = OUT_H;
  const R = createRenderer(canvas);
  window.renderFrame = f => R.renderFrame(Math.max(0, Math.min(FRAMES - 1, f | 0)));
  window.render = t => window.renderFrame(Math.round(t * FPS));
  window.DUR = DUR;
  window.renderFrame(0);
  window.READY = true;
  if (location.search.includes('play')) {
    const audio = new Audio('output/audio.wav'), btn = document.getElementById('play');
    btn.style.display = 'block';
    btn.onclick = () => { btn.style.display = 'none'; audio.currentTime = 0; audio.play().catch(() => {}); const t0 = performance.now(); const tick = now => { const t = audio.paused ? (now - t0) / 1000 : audio.currentTime; window.render(t); if (t < DUR) requestAnimationFrame(tick); else btn.style.display = 'block'; }; requestAnimationFrame(tick); };
  }
}
load().catch(e => { console.error(e); window.LOAD_ERROR = String(e && e.stack || e); });
