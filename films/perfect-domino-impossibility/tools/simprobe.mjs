import { buildWorld } from '../src/formations.js';
import { Sim, EV, tipOmega } from '../src/physics.js';
import { PHYS } from '../src/config.js';
const F = buildWorld(); const m = F.meta;
const sim = new Sim(F, [{ t: 0, fn: s => s.push(m.hero[0], tipOmega() * 1.02) }]);
sim.invI[m.gold] = 1 / PHYS.GOLD_MASS;
const t0 = Date.now(); let next = 5;
sim.run(0, +process.argv[2] || 3, s => { if (s.t >= next) { next += 5; let st2 = 0; for (let i = 0; i < 200; i++) st2 += s.st[m.hero[0] + i] === 2; console.log('t', s.t.toFixed(2), 'active', s.active.length, 'ev', s.evT.length, 'wall', Date.now() - t0, 'settled(first200)', st2, 'th', [0,1,2,3,10].map(k => s.th[m.hero[0]+k].toFixed(2)).join(','), 'om', [0,1,2].map(k=>s.om[m.hero[0]+k].toFixed(3)).join(',')); } });
