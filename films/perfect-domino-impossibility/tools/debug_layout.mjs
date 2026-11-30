// Debug: top-down dot plot of the layout → PNG via ffmpeg
import { buildWorld } from '../src/formations.js';
import fs from 'fs'; import { execFileSync } from 'child_process';
const t0 = Date.now();
const F = buildWorld();
console.log('N', F.N, 'edges', F.next.length, 'ms', Date.now() - t0);
const zc = [0,0,0,0,0,0]; for (let i = 0; i < F.N; i++) zc[F.zone[i]]++;
console.log('zones', zc, 'gold', F.meta.gold, 'leaner', F.meta.leaner);
console.log('splits', F.meta.splits.slice(0, 4));
const [cx, cy, sc, S] = (process.argv[2] || '0,0,1.9,1000').split(',').map(Number);
const img = Buffer.alloc(S * S * 3);
const col = [[80,200,255],[255,80,80],[255,200,60],[255,255,255],[120,255,120],[255,0,255]];
for (let i = 0; i < F.N; i++) {
  const c = col[F.zone[i]];
  const dx = Math.cos(F.yaw[i]), dy = Math.sin(F.yaw[i]);
  const n = Math.max(2, Math.ceil(sc * 0.5));
  for (let a = 0; a <= n; a++) for (let b = 0; b <= n; b++) {
    const u = -0.08 + 0.16 * a / n, v = -0.2 + 0.4 * b / n; // standing footprint T x W
    const wx = F.x[i] + dx * u - dy * v, wy = F.y[i] + dy * u + dx * v;
    const x = Math.round(S / 2 + (wx - cx) * sc), y = Math.round(S / 2 - (wy - cy) * sc);
    if (x < 0 || y < 0 || x >= S || y >= S) continue;
    const o = (y * S + x) * 3; img[o] = c[0]; img[o + 1] = c[1]; img[o + 2] = c[2];
  }
}
const out = process.argv[3] || 'data/layout.png';
fs.writeFileSync('data/tmp.ppm', Buffer.concat([Buffer.from(`P6 ${S} ${S} 255\n`), img]));
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', 'data/tmp.ppm', out]);
console.log('wrote', out);
