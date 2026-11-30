import { buildWorld } from '../src/formations.js';
import { Sim, EV, tipOmega, BETA_ANGLE } from '../src/physics.js';
import { PHYS } from '../src/config.js';
globalThis.GOLD_GAP = +(process.env.GAP || 1.02); import("../src/config.js").then(c => { if (process.env.MASS) c.PHYS.GOLD_MASS = +process.env.MASS; });
const F = buildWorld(); const M = F.meta; const g = M.gold, L = M.leaner;
const sim = new Sim(F, [{ t: 0, fn: s => s.push(M.hero[0], tipOmega() * 1.02) }]); sim.invI[g] = 1 / (+(process.env.MASS) || PHYS.GOLD_MASS);
while (sim.st[g] === 0 && sim.t < 60) sim.step();
console.log('struck', sim.t.toFixed(3), 'beta', BETA_ANGLE.toFixed(4));
const T = sim.t;
const pr = () => console.log((sim.t - T).toFixed(3), 'gold', (sim.th[g] / BETA_ANGLE).toFixed(3), 'β', sim.om[g].toFixed(3), 'st', sim.st[g], '| L', sim.th[L].toFixed(3), sim.om[L].toFixed(3), sim.st[L]);
for (let k = 0; k < 12; k++) { for (let n = 0; n < 50; n++) sim.step(); pr(); }
// push test
for (const dw of [0.05, 0.1, 0.2]) { const sn = sim.snapshot(); sim.om[g] += dw; sim.activate(g); let pk = 0; for (let n = 0; n < 1500; n++) { sim.step(); pk = Math.max(pk, sim.th[g]); } console.log('dw', dw, 'peak', (pk / BETA_ANGLE).toFixed(3), 'final', (sim.th[g]/BETA_ANGLE).toFixed(3)); sim.restore(sn); }
