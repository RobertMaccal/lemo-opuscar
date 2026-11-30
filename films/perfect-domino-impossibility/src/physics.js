// Deterministic rigid-domino simulation.
//
// Each domino is a rigid slab H×T that topples forward about its front-bottom edge.
//   α = (3g / 4ρ) · sin(θ − β) − c·ω      ρ = ½·√(H² + T²) (pivot → centre of mass), β = atan(T/H)
// (for T → 0 this is α = 3g/(2H)·sin θ; a push smaller than the β barrier only rocks it back).
//
// Contacts are one-sided constraints between a domino i and each domino j it strikes:
//   θᵢ ≤ θⱼ + asin((d·cos θⱼ − T) / H)        (i's top edge rides on j's back face)
// solved with inelastic impulses (projected Gauss-Seidel), so momentum flows down the line.
// The first time the constraint closes is the collision: j starts to move and an impact event is logged.
// A domino that reaches θ = π/2 lands flat on the floor (restitution FLOOR_E).
//
// Fixed timestep, fixed iteration order: the same inputs always give the same result.

import { DOM, PHYS } from './config.js';

const { H, T } = DOM;
const RHO = 0.5 * Math.hypot(H, T), BETA = Math.atan2(T, H);
export const PHYS_K = (3 * PHYS.G) / (4 * RHO);
export const BETA_ANGLE = BETA;
const HALF_PI = Math.PI / 2;

// event kinds
export const EV = { IMPACT: 1, LAND: 2, BASE: 3, SCRIPT: 4 };

export class Sim {
  constructor(field, script) {
    this.f = field;
    const N = field.N;
    this.N = N;
    this.th = new Float64Array(N);
    this.om = new Float64Array(N);
    this.st = new Uint8Array(N);       // 0 idle, 1 active, 2 settled
    this.invI = new Float64Array(N).fill(1);
    this.counted = new Uint8Array(N);  // has been counted as fallen
    this.landed = new Uint8Array(N);
    this.activeSince = new Float64Array(N);
    // per-edge strike distance d (along i's heading)
    const E = field.next.length;
    this.ed = new Float64Array(E);
    for (let i = 0; i < N; i++) {
      const c = Math.cos(field.yaw[i]), s = Math.sin(field.yaw[i]);
      for (let e = field.nextStart[i]; e < field.nextStart[i + 1]; e++) {
        const j = field.next[e];
        this.ed[e] = (field.x[j] - field.x[i]) * c + (field.y[j] - field.y[i]) * s;
      }
    }
    this.active = [];
    this.t = 0;
    this.script = script || []; // [{t, fn(sim)}] sorted by t
    this.si = 0;
    // event log (growable typed storage)
    this.evT = []; this.evK = []; this.evI = []; this.evJ = []; this.evV = [];
    this.changed = null; // when an array, dominoes that settle or come to rest are pushed here
  }

  log(kind, i, j, v) { this.evT.push(this.t); this.evK.push(kind); this.evI.push(i); this.evJ.push(j); this.evV.push(v); }

  activate(i) {
    if (this.st[i] === 1) return;
    this.st[i] = 1; this.active.push(i); this.activeSince[i] = this.t;
    // anything resting against i has to follow it again
    const f = this.f;
    for (let e = f.prevStart[i]; e < f.prevStart[i + 1]; e++) { const p = f.prev[e]; if (this.st[p] === 2) { this.st[p] = 1; this.active.push(p); this.activeSince[p] = this.t; } }
  }
  push(i, dw) { this.activate(i); this.om[i] += dw * this.invI[i]; }

  count(i) { if (!this.counted[i]) { this.counted[i] = 1; return true; } return false; }

  step() {
    const { th, om, st, invI, f, ed } = this;
    const dt = PHYS.DT, K = PHYS_K, damp = PHYS.DAMP;
    // scripted pushes
    while (this.si < this.script.length && this.script[this.si].t <= this.t + 1e-12) { this.script[this.si].fn(this); this.si++; }
    const act = this.active;
    // 1. integrate (semi-implicit Euler)
    for (let a = 0; a < act.length; a++) {
      const i = act[a];
      let w = om[i] + (K * Math.sin(th[i] - BETA) - damp * om[i]) * dt;
      let q = th[i] + w * dt;
      if (q >= HALF_PI) {
        q = HALF_PI;
        if (w > 0) {
          if (!this.landed[i]) { this.landed[i] = 1; this.log(EV.LAND, i, -1, w); if (this.count(i)) {} }
          w = -PHYS.FLOOR_E * w;
        }
      } else if (q <= 0) {
        q = 0;
        if (w < 0) { if (w < -0.4) this.log(EV.BASE, i, -1, -w); w = -PHYS.BASE_E * w; }
      }
      th[i] = q; om[i] = w;
    }
    // 2. contacts
    const ns = f.nextStart, nx = f.next;
    for (let it = 0; it < PHYS.ITER; it++) {
      for (let a = 0; a < act.length; a++) {
        const i = act[a];
        for (let e = ns[i]; e < ns[i + 1]; e++) {
          const j = nx[e], d = ed[e];
          const tj = th[j];
          let s = (d * Math.cos(tj) - T) / H;
          if (s >= 1) continue;
          if (s < -1) s = -1;
          const lim = tj + Math.asin(s);
          if (th[i] <= lim) continue;
          // collision / resting contact
          if (st[j] === 0) {
            this.activate(j);
            this.log(EV.IMPACT, i, j, om[i]);
            this.count(i);
          }
          th[i] = lim;
          const fp = 1 - (d * Math.sin(tj) / H) / Math.sqrt(Math.max(1e-9, 1 - s * s));
          const c = om[i] - fp * om[j];
          if (c > 0) {
            if (st[j] === 2) { om[i] -= c; }
            else {
              const lam = c / (invI[i] + fp * fp * invI[j]);
              om[i] -= lam * invI[i];
              om[j] += lam * fp * invI[j];
            }
          }
        }
      }
    }
    this.t += dt;
    // 3. settle
    const minAge = 0.04;
    for (let a = act.length - 1; a >= 0; a--) {
      const i = act[a];
      if (Math.abs(om[i]) > PHYS.SETTLE_W || this.t - this.activeSince[i] < minAge) continue;
      let ok = false;
      if (th[i] >= HALF_PI - 1e-9) ok = true;
      else if (th[i] <= 1e-9) {
        // back at rest upright (a rocked domino that did not fall)
        if (K * Math.sin(th[i] - BETA) < 0) { st[i] = 0; om[i] = 0; act[a] = act[act.length - 1]; act.pop(); if (this.changed) this.changed.push(i); continue; }
      } else {
        // resting on the dominoes it leans on, which are themselves at rest
        let leaning = false, calm = true;
        for (let e = ns[i]; e < ns[i + 1]; e++) {
          const j = nx[e];
          const s = (ed[e] * Math.cos(th[j]) - T) / H;
          if (s < 1 && th[i] >= th[j] + Math.asin(Math.max(-1, s)) - 1e-6) { leaning = true; if (st[j] !== 2 && Math.abs(om[j]) > PHYS.SETTLE_W) calm = false; }
        }
        ok = leaning && calm;
      }
      if (ok) { st[i] = 2; om[i] = 0; act[a] = act[act.length - 1]; act.pop(); if (this.changed) this.changed.push(i); }
    }
  }

  // run until t ≥ tEnd and nothing moves (or a hard limit)
  run(tEnd, tMax = 120, onStep = null) {
    while ((this.t < tEnd || this.active.length || this.si < this.script.length) && this.t < tMax) {
      this.step();
      if (onStep) onStep(this);
    }
  }

  events() {
    return {
      t: Float64Array.from(this.evT), k: Uint8Array.from(this.evK),
      i: Int32Array.from(this.evI), j: Int32Array.from(this.evJ), v: Float32Array.from(this.evV)
    };
  }
}

// rocking threshold: initial ω that just carries a resting slab over its β barrier (no damping)
export function tipOmega() { return Math.sqrt(2 * PHYS_K * (1 - Math.cos(BETA))); }

// snapshot / restore (used to tune the scripted pushes on the gold domino deterministically)
Sim.prototype.snapshot = function () {
  return {
    th: this.th.slice(), om: this.om.slice(), st: this.st.slice(), counted: this.counted.slice(), landed: this.landed.slice(),
    activeSince: this.activeSince.slice(), active: this.active.slice(), t: this.t, si: this.si, ne: this.evT.length
  };
};
Sim.prototype.restore = function (s) {
  this.th.set(s.th); this.om.set(s.om); this.st.set(s.st); this.counted.set(s.counted); this.landed.set(s.landed);
  this.activeSince.set(s.activeSince); this.active = s.active.slice(); this.t = s.t; this.si = s.si;
  for (const a of [this.evT, this.evK, this.evI, this.evJ, this.evV]) a.length = s.ne;
};
