import { buildWorld } from '../src/formations.js';
import { Sim, EV, tipOmega } from '../src/physics.js';
import { PHYS } from '../src/config.js';
const F = buildWorld(); const m = F.meta;
const sim = new Sim(F, [{ t: 0, fn: s => s.push(m.hero[0], tipOmega() * 1.02) }]);
sim.invI[m.gold] = 1 / PHYS.GOLD_MASS;
const t0 = Date.now(); let maxA = 0;
sim.run(0, 40, s => { if (s.active.length > maxA) maxA = s.active.length; });
console.log('sim t', sim.t.toFixed(2), 'wall', Date.now() - t0, 'ms', 'max active', maxA);
const E = sim.events(); const firstImpact = new Float64Array(F.N).fill(-1);
for (let k = 0; k < E.t.length; k++) if (E.k[k] === EV.IMPACT && firstImpact[E.j[k]] < 0) firstImpact[E.j[k]] = E.t[k];
console.log('hero hits', m.hero.map(i => firstImpact[i].toFixed(3)).join(' '));
const h = m.hero; // steady interval
const lvl0 = []; for (let i = h[0]; i < h[0] + 70; i++) lvl0.push(firstImpact[i]);
console.log('hero line 20..60 interval', ((lvl0[60] - lvl0[20]) / 40).toFixed(4));
for (const sp of m.splits.slice(0, 3)) console.log('split', sp.k, sp.r.toFixed(1), 'parent hit', firstImpact[sp.parent].toFixed(3));
let mx = 0, tR = 0; for (const u of m.uturns) { mx = Math.max(mx, firstImpact[u]); tR += firstImpact[u]; }
console.log('uturns mean', (tR / m.uturns.length).toFixed(2), 'max', mx.toFixed(2));
console.log('leaner hit', firstImpact[m.leaner].toFixed(3), 'gold hit', firstImpact[m.gold].toFixed(3), 'gold th', sim.th[m.gold].toFixed(4), 'st', sim.st[m.gold]);
let un = 0; for (let i = 0; i < F.N; i++) if (F.zone[i] !== 4 && F.zone[i] !== 3 && i !== m.hero[0] && firstImpact[i] < 0) un++;
console.log('region A never hit', un, 'counted', sim.counted.reduce((a, b) => a + b, 0));
