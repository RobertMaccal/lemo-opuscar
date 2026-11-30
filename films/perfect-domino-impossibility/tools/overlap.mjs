// Check that no two dominoes overlap unless one strikes the other
import { buildWorld } from '../src/formations.js';
import { DOM } from '../src/config.js';
const F = buildWorld();
const cell = 1.0, grid = new Map();
const key = (x, y) => (Math.floor(x / cell) + 2000) * 10000 + (Math.floor(y / cell) + 2000);
for (let i = 0; i < F.N; i++) { const k = key(F.x[i], F.y[i]); if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); }
const adj = (i, j) => { for (let e = F.nextStart[i]; e < F.nextStart[i + 1]; e++) if (F.next[e] === j) return true; for (let e = F.nextStart[j]; e < F.nextStart[j + 1]; e++) if (F.next[e] === i) return true; return false; };
let bad = 0, worst = []; const zoneBad = {};
for (let i = 0; i < F.N; i++) {
  const cx = Math.floor(F.x[i] / cell), cy = Math.floor(F.y[i] / cell);
  for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) {
    const l = grid.get((cx + dx + 2000) * 10000 + cy + dy + 2000); if (!l) continue;
    for (const j of l) { if (j <= i) continue; const d = Math.hypot(F.x[i] - F.x[j], F.y[i] - F.y[j]);
      if (d < 0.42 && !adj(i, j)) { bad++; const z = F.zone[i] + '-' + F.zone[j]; zoneBad[z] = (zoneBad[z] || 0) + 1; if (worst.length < 8) worst.push([i, j, d.toFixed(2), Math.hypot(F.x[i], F.y[i]).toFixed(1)]); } }
  }
}
console.log('close pairs (<0.42, not linked):', bad, zoneBad, worst);
// reachability from domino #1 + annulus starters + check every domino is reachable
const seen = new Uint8Array(F.N); const st = [F.meta.hero[0], ...F.meta.annStarts]; for (const s of st) seen[s] = 1;
while (st.length) { const i = st.pop(); for (let e = F.nextStart[i]; e < F.nextStart[i + 1]; e++) { const j = F.next[e]; if (!seen[j]) { seen[j] = 1; st.push(j); } } }
let un = 0; const unz = {}; for (let i = 0; i < F.N; i++) if (!seen[i]) { un++; unz[F.zone[i]] = (unz[F.zone[i]] || 0) + 1; }
console.log('unreachable', un, unz);
// edge distances
let dmin = 9, dmax = 0; for (let i = 0; i < F.N; i++) for (let e = F.nextStart[i]; e < F.nextStart[i + 1]; e++) { const j = F.next[e]; const d = (F.x[j] - F.x[i]) * Math.cos(F.yaw[i]) + (F.y[j] - F.y[i]) * Math.sin(F.yaw[i]); dmin = Math.min(dmin, d); dmax = Math.max(dmax, d); }
console.log('edge d range', dmin.toFixed(3), dmax.toFixed(3));
