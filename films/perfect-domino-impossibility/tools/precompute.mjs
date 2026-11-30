// Precompute: world layout → physics (two deterministic passes) → time-warp → camera → data files.
//   data/field.bin   per-domino static data + hit/fall times + colour
//   data/traj.bin    per-domino recorded tilt at every film frame it moves (CSR)
//   data/events.bin  every impact / landing in film time (for sound and particles)
//   data/meta.json   timeline anchors, camera path, counter, special indices
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { buildWorld } from '../src/formations.js';
import { Sim, EV, tipOmega, BETA_ANGLE } from '../src/physics.js';
import { PHYS, FPS, FRAMES, WORLD } from '../src/config.js';
import { makeWarp, CUE, frameSimTimes } from '../src/timeline.js';
import { buildCamera } from '../src/camera.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DATA = path.join(HERE, '..', 'data');
fs.mkdirSync(DATA, { recursive: true });
const T0 = Date.now();
const log = (...a) => console.log(`[${((Date.now() - T0) / 1000).toFixed(1)}s]`, ...a);

const F = buildWorld();
const M = F.meta;
log('world', F.N, 'dominoes');

// ---------- the script: pushes that are not domino-on-domino ----------
// t = 0: the white mote lands on domino #1, just over its tipping barrier (it teeters, then goes)
const MOTE_W = tipOmega() * 1.02;
function baseScript() { return [{ t: 0, fn: s => s.push(M.hero[0], MOTE_W) }]; }

// ---------- pass 1: discover the timeline and tune the gold sequence ----------
function newSim(script) { const s = new Sim(F, script); s.invI[M.gold] = 1 / PHYS.GOLD_MASS; return s; }
const firstImpact = sim => {
  const a = new Float64Array(F.N).fill(-1);
  for (let k = 0; k < sim.evT.length; k++) if (sim.evK[k] === EV.IMPACT && a[sim.evJ[k]] < 0) a[sim.evJ[k]] = sim.evT[k];
  return a;
};

let sim = newSim(baseScript());
const g = M.gold;
// run until the leaner strikes the gold
while (sim.st[g] === 0 && sim.t < 60) sim.step();
const T_L = sim.t;
log('gold struck at', T_L.toFixed(3));
// let the impact play out (it must not fall: brass)
const RATE5 = 0.25; // slow motion during the gold sequence (sim s per film s)
const simOf = film => T_L + (film - CUE.GOLD_ARRIVE) * RATE5;
const runTo = (s, t) => { while (s.t < t) s.step(); };
// measure the max tilt of the gold over a window after applying a push
function peakAfter(s, dw, window) {
  const snap = s.snapshot();
  s.om[g] += dw; s.activate(g);
  let peak = 0, tPeak = s.t; const tEnd = s.t + window;
  while (s.t < tEnd) { s.step(); if (s.th[g] > peak) { peak = s.th[g]; tPeak = s.t; } if (s.th[g] > 1.2) break; }
  s.restore(snap);
  return { peak, tPeak };
}
function tunePush(s, target, window = 0.6) {
  let lo = 0, hi = 3.0;
  for (let it = 0; it < 32; it++) { const m = (lo + hi) / 2; const p = peakAfter(s, m, window).peak; if (p < target) lo = m; else hi = m; }
  return lo;
}
const goldScript = [];
// tremble: three tiny taps (the leaner settling against it)
for (const [film, frac] of [[CUE.TREMBLE, 0.05], [CUE.TREMBLE + 0.16, 0.035], [CUE.TREMBLE + 0.34, 0.06]]) {
  const t = simOf(film); runTo(sim, t);
  const dw = tunePush(sim, BETA_ANGLE * frac, 0.25);
  goldScript.push({ t: sim.t, dw }); sim.om[g] += dw; sim.activate(g);
}
// lean 1: about half way to the edge, then it settles back
{ const t = simOf(CUE.LEAN1); runTo(sim, t); const dw = tunePush(sim, BETA_ANGLE * 0.5); goldScript.push({ t: sim.t, dw }); sim.om[g] += dw; sim.activate(g); }
// lean 2: right to the edge; it hangs there
let lean2;
{
  const t = simOf(CUE.LEAN2); runTo(sim, t);
  let target = 0.95, dw;
  for (;;) { dw = tunePush(sim, BETA_ANGLE * target, 0.8); lean2 = peakAfter(sim, dw, 2.5); if (lean2.peak < BETA_ANGLE || target < 0.6) break; target -= 0.02; }
  log('lean2 target', target.toFixed(2));
  goldScript.push({ t: sim.t, dw }); sim.om[g] += dw; sim.activate(g);
}
// the mote returns: it lands on the gold's top edge and tips it over
const T_M = simOf(CUE.MOTE2_HIT);
runTo(sim, T_M);
const gThAtMote = sim.th[g];
// smallest tap that tips it (×1.6 so it goes decisively), found the same way
let MOTE2_W; { let lo = 0, hi = 3; for (let it = 0; it < 30; it++) { const m = (lo + hi) / 2; if (peakAfter(sim, m, 1.5).peak > 1.2) hi = m; else lo = m; } MOTE2_W = hi * 1.6; }
log('mote tap', MOTE2_W.toFixed(3));
goldScript.push({ t: sim.t, dw: MOTE2_W }); sim.om[g] += MOTE2_W; sim.activate(g);
log('gold: lean2 peak', (lean2.peak / BETA_ANGLE).toFixed(3), 'β at', ((lean2.tPeak - T_L) / RATE5 + CUE.GOLD_ARRIVE).toFixed(2), 's; tilt at mote', (gThAtMote / BETA_ANGLE).toFixed(3), 'β');
// fall onto the trigger plate
while (!sim.landed[g] && sim.t < T_M + 3) sim.step();
const T_P = sim.t;
if (!sim.landed[g]) throw new Error('gold did not fall');
const T_TRIG = T_P + 0.14; // the plate drives the ring rail (mechanical linkage)
const ANN_W = 7.5;          // the rail pushes every first annulus domino
log('gold lands on plate at', T_P.toFixed(3), 'trigger at', T_TRIG.toFixed(3));

function fullScript() {
  const sc = baseScript();
  for (const gs of goldScript) sc.push({ t: gs.t, fn: s => { s.om[g] += gs.dw; s.activate(g); } });
  sc.push({ t: T_TRIG, fn: s => { for (const i of M.annStarts) s.push(i, ANN_W); } });
  sc.sort((a, b) => a.t - b.t);
  return sc;
}

// finish pass 1 with the complete script (re-run from scratch for exactness)
sim = newSim(fullScript());
sim.run(T_TRIG + 1, 200);
const E1 = firstImpact(sim);
log('pass 1 done at sim', sim.t.toFixed(2), 'events', sim.evT.length);

// key sim times
const t2 = E1[M.hero[1]];
const tSplit = E1[F.next[F.nextStart[M.splits[0].parent]]];
let tU = 0; for (const u of M.uturns) tU += E1[u]; tU /= M.uturns.length;
// rim: last annulus dominoes land
const lands = []; for (let k = 0; k < sim.evT.length; k++) if (sim.evK[k] === EV.LAND && F.zone[sim.evI[k]] === 4) lands.push(sim.evT[k]);
lands.sort((a, b) => a - b);
const T_RIM = lands[Math.floor(lands.length * 0.5)];
const T_RIM_LAST = lands[lands.length - 1];
log('#2 hit', t2.toFixed(3), 'split', tSplit.toFixed(3), 'U mean', tU.toFixed(2), 'rim', T_RIM.toFixed(3), 'last', T_RIM_LAST.toFixed(3));

// ---------- the time-warp ----------
const anchors = [
  [0, -1.6],
  [CUE.MOTE_HIT, 0],
  [CUE.CLICK1, t2],
  [5.2, t2 + 0.24],
  [CUE.SPLIT, tSplit],
  [CUE.RIM, tU],
  [CUE.GOLD_ARRIVE, T_L],
  [CUE.GOLD_ARRIVE + 1.3, simOf(CUE.GOLD_ARRIVE + 1.3)],
  [CUE.MOTE2_HIT - 1.3, simOf(CUE.MOTE2_HIT - 1.3)],
  [CUE.MOTE2_HIT, T_M],
  [CUE.MOTE2_HIT + (T_P - T_M) / 0.32, T_P],
  [CUE.MOTE2_HIT + (T_P - T_M) / 0.32 + 0.5, T_TRIG],
  [CUE.THUNK, T_RIM],
  [45.0, T_RIM + 1.6]
];
// between anchors, sim time follows a designed rate shape (slow-motion opening, acceleration,
// time-lapse in the scale shots, slow motion again for the gold); dense samples → monotone spline
const RATE_SHAPE = [[0, 0.5], [3.3, 0.5], [4.05, 0.22], [5.4, 0.2], [8, 0.5], [12, 1.2], [20.5, 1.35], [24, 1.75], [27.2, 1.45], [29.2, 0.4], [29.7, 0.25],
  [35.5, 0.25], [36.6, 0.32], [37.6, 1.0], [41.4, 0.85], [45, 0.3]];
const wAt = t => { const R = RATE_SHAPE; if (t <= R[0][0]) return R[0][1]; for (let k = 1; k < R.length; k++) if (t <= R[k][0]) { const u = (t - R[k - 1][0]) / (R[k][0] - R[k - 1][0]); const e = u * u * (3 - 2 * u); return R[k - 1][1] + (R[k][1] - R[k - 1][1]) * e; } return R[R.length - 1][1]; };
const dense = [];
for (let a = 0; a < anchors.length - 1; a++) {
  const [ta, sa] = anchors[a], [tb, sb] = anchors[a + 1];
  const n = Math.max(2, Math.ceil((tb - ta) / 0.02));
  const cum = [0]; for (let q = 1; q <= n; q++) cum.push(cum[q - 1] + wAt(ta + (q - 0.5) * (tb - ta) / n));
  for (let q = 0; q < n; q++) dense.push([ta + q * (tb - ta) / n, sa + (sb - sa) * cum[q] / cum[n]]);
}
dense.push(anchors[anchors.length - 1]);
const warp = makeWarp(dense);
warp.anchors = anchors;
const fS = frameSimTimes(warp);
log('rates', [1, 3.5, 4.5, 6, 7.9, 8.1, 10, 12, 16, 20.4, 20.6, 24, 28, 29.6, 29.8, 33, 35.4, 35.8, 36.4, 37.0, 37.2, 38, 41.3, 41.5, 44].map(t => `${t}:${warp.rateAt(t).toFixed(2)}`).join(' '));

// ---------- pass 2: record tilts at every film frame ----------
sim = newSim(fullScript());
let fi = 0; while (fi < FRAMES && fS[fi] < 0) fi++;
const recF = [], recI = [], recQ = [];
const dirty = new Set();
const origAct = sim.activate.bind(sim);
sim.activate = i => { origAct(i); dirty.add(i); };
const tEndSim = fS[FRAMES - 1] + 0.01;
sim.changed = [];
while (fi < FRAMES && sim.t < tEndSim + 0.001) {
  sim.step();
  // anything that settled this step must be recorded once more
  if (sim.changed.length) { for (const i of sim.changed) dirty.add(i); sim.changed.length = 0; }
  while (fi < FRAMES && fS[fi] <= sim.t) {
    for (const i of sim.active) dirty.add(i);
    for (const i of dirty) { recF.push(fi); recI.push(i); recQ.push(Math.round(Math.min(1, Math.max(0, sim.th[i] / (Math.PI / 2))) * 65535)); }
    dirty.clear();
    fi++;
  }
}
log('pass 2 recorded', recF.length, 'samples; sim at', sim.t.toFixed(2));

// CSR by domino (records are already in frame order)
const recStart = new Int32Array(F.N + 1);
for (const i of recI) recStart[i + 1]++;
for (let i = 0; i < F.N; i++) recStart[i + 1] += recStart[i];
const fillp = recStart.slice(0, F.N);
const rFrame = new Uint16Array(recF.length), rQ = new Uint16Array(recF.length);
for (let k = 0; k < recF.length; k++) { const i = recI[k], p = fillp[i]++; rFrame[p] = recF[k]; rQ[p] = recQ[k]; }

// ---------- per-domino times and colours ----------
const tHit = new Float32Array(F.N).fill(1e9), tFall = new Float32Array(F.N).fill(1e9);
const ev = sim.events();
for (let k = 0; k < ev.t.length; k++) {
  const i = ev.i[k];
  if (ev.k[k] === EV.IMPACT) { const j = ev.j[k]; const ft = warp.filmAt(ev.t[k]); if (tHit[j] > ft) tHit[j] = ft; if (tFall[i] > ft) tFall[i] = ft; }
  if (ev.k[k] === EV.LAND) { const ft = warp.filmAt(ev.t[k]); if (tFall[i] > ft) tFall[i] = ft; }
}
tHit[M.hero[0]] = CUE.MOTE_HIT;
// palette position: region A by film time of the hit, annulus by radius, gold = 9
const timeStops = [[3.9, 0], [6.2, 1], [8.6, 2], [11.5, 3], [15, 4], [18.5, 5], [22, 6], [25.5, 7], [29, 8]];
const uOfTime = t => { if (t <= timeStops[0][0]) return 0; for (let k = 1; k < timeStops.length; k++) if (t <= timeStops[k][0]) { const [a, ua] = timeStops[k - 1], [b, ub] = timeStops[k]; return ua + (ub - ua) * (t - a) / (b - a); } return 8; };
const colU = new Float32Array(F.N);
for (let i = 0; i < F.N; i++) {
  const z = F.zone[i];
  if (z === 3) colU[i] = 9;
  else if (z === 4) { const r = Math.hypot(F.x[i], F.y[i]); colU[i] = 0.3 + 8.7 * Math.pow(Math.min(1, Math.max(0, (r - WORLD.ANN_R0) / (WORLD.ANN_R1 - WORLD.ANN_R0))), 0.95); }
  else {
    // region A: outward arms run cool from the centre (white → cyan → blue → purple → magenta),
    // inward arms run warm back to the centre (pink → red → orange); the U-turns sit between
    const r = Math.hypot(F.x[i], F.y[i]);
    const x = Math.min(1, Math.max(0, (r - WORLD.R_START) / (WORLD.R1 - WORLD.R_START)));
    if (z === 0) colU[i] = 4.7 * Math.sqrt(x);
    else if (z === 1) colU[i] = 4.85;
    else colU[i] = 5.0 + 2.25 * Math.pow(1 - Math.min(1, r / WORLD.R1), 0.85);
  }
}

// ---------- counter ----------
const fallTimes = Array.from(tFall).filter(t => t < 1e8).sort((a, b) => a - b);
const counter = new Int32Array(FRAMES);
{ let p = 0; for (let f = 0; f < FRAMES; f++) { const t = f / FPS; while (p < fallTimes.length && fallTimes[p] <= t) p++; counter[f] = p; } }
log('fallen total', fallTimes.length, 'of', F.N, '; at 25 s', counter[25 * FPS], '; at 29 s', counter[29 * FPS], '; end', counter[FRAMES - 1]);
const t100k = fallTimes[99999];
log('100,000th domino falls at film', t100k?.toFixed(2));

// ---------- hero front for the follow camera ----------
const heroLine = F.line[M.hero[0]];
const kids = []; for (let e = F.nextStart[M.splits[0].parent]; e < F.nextStart[M.splits[0].parent + 1]; e++) kids.push(F.line[F.next[e]]);
const byLine = new Map();
for (let i = 0; i < F.N; i++) { const l = F.line[i]; if (l === heroLine || kids.includes(l)) { if (!byLine.has(l)) byLine.set(l, []); byLine.get(l).push(i); } }
function lineFront(l, t) {
  const arr = byLine.get(l); let best = arr[0];
  for (const i of arr) if (tHit[i] <= t) best = i;
  return best;
}
function front(t) {
  if (t < 4.0) return { x: F.x[M.hero[0]], y: F.y[M.hero[0]], dir: F.yaw[M.hero[0]] };
  const h = lineFront(heroLine, t);
  const splitT = tHit[F.next[F.nextStart[M.splits[0].parent]]];
  if (t < splitT || !kids.length) return { x: F.x[h], y: F.y[h], dir: F.yaw[h] };
  const a = lineFront(kids[0], t), b = lineFront(kids[1], t);
  return { x: (F.x[a] + F.x[b]) / 2, y: (F.y[a] + F.y[b]) / 2, dir: F.yaw[M.splits[0].parent] };
}
const cam = buildCamera({ start: { x: F.x[M.hero[0]], y: F.y[M.hero[0]], yaw: F.yaw[M.hero[0]] }, gold: { x: F.x[g], y: F.y[g], yaw: F.yaw[g] }, front, cue: CUE });

// ---------- write ----------
function writeBin(file, parts) {
  const header = {}; let off = 0; const bufs = [];
  for (const [name, arr] of parts) {
    const pad = (8 - (off % 8)) % 8; if (pad) { bufs.push(Buffer.alloc(pad)); off += pad; }
    header[name] = { type: arr.constructor.name, offset: off, length: arr.length };
    const b = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength); bufs.push(b); off += b.length;
  }
  const hj = Buffer.from(JSON.stringify(header)); const hl = Buffer.alloc(8); hl.writeUInt32LE(hj.length, 0);
  const hpad = Buffer.alloc((8 - ((8 + hj.length) % 8)) % 8);
  fs.writeFileSync(file, Buffer.concat([hl, hj, hpad, ...bufs]));
}
writeBin(path.join(DATA, 'field.bin'), [
  ['x', F.x], ['y', F.y], ['yaw', F.yaw], ['zone', F.zone], ['colU', colU], ['tHit', tHit], ['tFall', tFall],
  ['recStart', recStart], ['recFrame', rFrame], ['recQ', rQ]
]);
// events in film time (impacts and landings), sorted
const evOut = [];
for (let k = 0; k < ev.t.length; k++) if (ev.k[k] === EV.IMPACT || ev.k[k] === EV.LAND || ev.k[k] === EV.BASE) evOut.push([warp.filmAt(ev.t[k]), ev.k[k], ev.i[k], ev.v[k]]);
evOut.sort((a, b) => a[0] - b[0]);
writeBin(path.join(DATA, 'events.bin'), [
  ['t', Float32Array.from(evOut.map(e => e[0]))], ['k', Uint8Array.from(evOut.map(e => e[1]))],
  ['i', Int32Array.from(evOut.map(e => e[2]))], ['v', Float32Array.from(evOut.map(e => e[3]))]
]);
const meta = {
  N: F.N, anchors, counter: Array.from(counter),
  cam: Object.fromEntries(Object.entries(cam).map(([k, v]) => [k, Array.from(v, x => +x.toFixed(5))])),
  hero: M.hero, gold: g, leaner: M.leaner, plate: M.plate, annStarts: M.annStarts.length,
  times: {
    t2: warp.filmAt(t2), split: warp.filmAt(tSplit), uturn: warp.filmAt(tU), goldStruck: warp.filmAt(T_L), mote2: warp.filmAt(T_M),
    goldLands: warp.filmAt(T_P), trigger: warp.filmAt(T_TRIG), rim: warp.filmAt(T_RIM), rimLast: warp.filmAt(T_RIM_LAST), t100k
  },
  goldScript: goldScript.map(gs => ({ film: warp.filmAt(gs.t), dw: gs.dw })),
  rate: Array.from({ length: FRAMES }, (_, f) => +warp.rateAt(f / FPS).toFixed(4))
};
fs.writeFileSync(path.join(DATA, 'meta.json'), JSON.stringify(meta));
log('times', JSON.stringify(meta.times));
log('wrote data/*.bin, data/meta.json');
