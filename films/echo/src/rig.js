// The stickman rig: front view, two-bone IK for arms and legs (knees and elbows bend partly toward the camera,
// so only part of the bend shows in profile), smooth Catmull-Rom keyframe channels.
import { clamp, lerp, R, TO } from './config.js';

export const BODY = { thigh: 0.45, shin: 0.45, torso: 0.55, neck: 0.10, headR: 0.125, shoulder: 0.17, hip: 0.09, upper: 0.31, fore: 0.29 };

// ---- channels: keys [[t, v], ...]; cubic Hermite with Catmull-Rom tangents (optionally periodic) ----
export function track(keys, period = 0) {
  const n = keys.length;
  const T = keys.map(k => k[0]), V = keys.map(k => k[1]);
  const tan = i => {
    let i0 = i - 1, i1 = i + 1, t0, t1;
    if (period) {
      t0 = i0 < 0 ? T[n - 1] - period : T[i0]; const v0 = i0 < 0 ? V[n - 1] : V[i0];
      t1 = i1 >= n ? T[0] + period : T[i1]; const v1 = i1 >= n ? V[0] : V[i1];
      return (v1 - v0) / (t1 - t0);
    }
    if (i0 < 0) return (V[1] - V[0]) / (T[1] - T[0]);
    if (i1 >= n) return (V[n - 1] - V[n - 2]) / (T[n - 1] - T[n - 2]);
    return (V[i1] - V[i0]) / (T[i1] - T[i0]);
  };
  const M = keys.map((_, i) => tan(i));
  return t => {
    if (period) { t = ((t % period) + period) % period; }
    else { if (t <= T[0]) return V[0]; if (t >= T[n - 1]) return V[n - 1]; }
    let i = 0; while (i < n - 1 && t >= T[i + 1]) i++;
    let ta = T[i], tb, va = V[i], vb, ma = M[i], mb;
    if (i === n - 1) { tb = T[0] + period; vb = V[0]; mb = M[0]; } else { tb = T[i + 1]; vb = V[i + 1]; mb = M[i + 1]; }
    const h = tb - ta, u = (t - ta) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * h * ma + (-2 * u3 + 3 * u2) * vb + (u3 - u2) * h * mb;
  };
}

// two-bone IK in the picture plane; the joint swings outward by `side` with only `show` of its offset visible
function ik(ax, ay, bx, by, l1, l2, side, show) {
  let dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy);
  const dmax = l1 + l2 - 1e-4;
  if (d > dmax) { bx = ax + dx / d * dmax; by = ay + dy / d * dmax; dx = bx - ax; dy = by - ay; d = dmax; }
  const a = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
  const mx = ax + dx / d * a, my = ay + dy / d * a;
  const px = -dy / d * side, py = dx / d * side;
  return { jx: mx + px * h * show, jy: my + py * h * show, bx, by };
}

// pose channels → joints (relative to the root = centre between the feet on the support)
// c: { hipX, hipY, lean, hlx, hly, hrx, hry, flx, fly, frx, fry, head }
export function joints(c) {
  const B = BODY;
  const hip = [c.hipX, c.hipY];
  const nx = c.hipX + c.lean, ny = c.hipY + Math.sqrt(B.torso * B.torso - c.lean * c.lean);
  const sh = [nx, ny - 0.03];
  const head = [nx + c.lean * 0.15, ny + B.neck + B.headR + c.head * 0.02];
  const out = { hip, neck: [nx, ny], head };
  for (const s of [-1, 1]) {
    const S = [sh[0] + s * B.shoulder, sh[1]];
    const H = s < 0 ? [c.hlx, c.hly] : [c.hrx, c.hry];
    const a = ik(S[0], S[1], H[0], H[1], B.upper, B.fore, s < 0 ? 1 : -1, 0.55);
    const Hj = [hip[0] + s * B.hip, hip[1]];
    const F = s < 0 ? [c.flx, c.fly] : [c.frx, c.fry];
    const l = ik(Hj[0], Hj[1], F[0], F[1], B.thigh, B.shin, s < 0 ? -1 : 1, 0.42);
    const k = s < 0 ? 'L' : 'R';
    out['s' + k] = S; out['e' + k] = [a.jx, a.jy]; out['h' + k] = [a.bx, a.by];
    out['p' + k] = Hj; out['k' + k] = [l.jx, l.jy]; out['f' + k] = [l.bx, l.by];
  }
  return out;
}

// ---------- the canon phrase (one bar): land, absorb, hold, crouch, launch, fly ----------
const HW = BODY.shoulder; // hands sit right above the shoulders, feet right under the hands of the one below
const kHip = track([[0, 0.885], [0.30, 0.66], [0.66, 0.9], [0.92, 0.905], [1.16, 0.895], [1.5, 0.6], [1.75, 0.93], [1.95, 0.79], [2.25, 0.78], [2.5, 0.885]], 2.5);
// hands height above the feet while on a support: this is the spacing of the tower
const kHand = track([[0, R], [0.30, 1.72], [0.66, 1.985], [0.92, 1.99], [1.16, 1.98], [1.5, 1.68], [1.75, R]], 0);
const kTuck = track([[1.75, 0], [1.95, 0.13], [2.25, 0.12], [2.45, 0.0], [2.5, 0]], 0);
export function sway(ph) { return ph < TO ? 0.032 * Math.sin(Math.PI * ph / TO) : 0; }
export function handRel(ph) { return ph < TO ? kHand(ph) : 2.05; }
export function canonChannels(ph) {
  const hy = kHip(ph), s = sway(ph);
  const fly = ph >= TO;
  const tuck = fly ? kTuck(ph) : 0;
  const handY = fly ? hy + BODY.torso - 0.03 + 0.58 : kHand(ph);
  return {
    hipX: s * 0.3, hipY: hy, lean: s * 0.7, head: fly ? 1 : 0.6,
    hlx: -HW + s, hly: handY, hrx: HW + s, hry: handY,
    flx: -HW + 0.25 * tuck, fly: tuck, frx: HW - 0.25 * tuck, fry: tuck
  };
}

// ---------- prologue (hero only, not replayed): idle, look up, jump for the light, miss, land, try again ----------
const pk = (keys) => track(keys, 0);
const P_hip = pk([[0, 0.9], [1.4, 0.905], [2.1, 0.915], [2.62, 0.62], [3.0, 0.93], [3.2, 0.84], [3.75, 0.84], [3.9, 0.86], [4.15, 0.64], [4.5, 0.885], [4.8, 0.9], [5.0, 0.885]]);
const P_hlx = pk([[0, -0.21], [2.1, -0.22], [2.62, -0.38], [3.0, -0.12], [3.75, -0.1], [3.9, -0.3], [4.15, -0.36], [4.5, -0.22], [4.75, -0.24], [5.0, -HW]]);
const P_hly = pk([[0, 0.84], [1.4, 0.845], [2.1, 0.86], [2.62, 0.6], [3.0, 2.0], [3.75, 2.0], [3.9, 1.5], [4.15, 1.0], [4.5, 0.82], [4.75, 1.45], [5.0, R]]);
const P_hry = pk([[0, 0.84], [1.4, 0.845], [2.1, 0.86], [2.62, 0.6], [3.0, 2.08], [3.75, 2.06], [3.9, 1.5], [4.15, 1.0], [4.5, 0.82], [4.75, 1.45], [5.0, R]]);
const P_head = pk([[0, 0], [1.4, 0], [2.1, 1], [2.62, 0.6], [3.0, 1], [3.9, 0.8], [4.4, -0.8], [4.75, 0.8], [5, 0.6]]);
const P_tuck = pk([[3.0, 0], [3.2, 0.12], [3.7, 0.1], [3.88, 0], [5, 0]]);
export const PRO_TAKEOFF = 3.0, PRO_LAND = 3.9;
export function prologueChannels(t) {
  const fly = t > PRO_TAKEOFF && t < PRO_LAND;
  const tuck = fly ? P_tuck(t) : 0;
  const breathe = 0.006 * Math.sin(t * 2.4);
  return {
    hipX: 0, hipY: P_hip(t) + breathe, lean: 0, head: P_head(t),
    hlx: P_hlx(t), hly: P_hly(t) + breathe, hrx: -P_hlx(t), hry: P_hry(t) + breathe,
    flx: -HW - 0.02 * (t < 2.5 ? 1 : 0), fly: tuck, frx: HW + 0.02 * (t < 2.5 ? 1 : 0), fry: tuck
  };
}
export const proRootY = t => { if (t <= PRO_TAKEOFF || t >= PRO_LAND) return 0; const u = t - PRO_TAKEOFF, T = PRO_LAND - PRO_TAKEOFF, v = 9 * T / 2; return v * u - 4.5 * u * u; };

// ---------- hanging from the light, descent, landing, cradling it ----------
export function hangChannels(t, swing, legLag) {
  // relative to the root; root is placed so the hands meet the light
  const hy = 0.86 - 0.04 * legLag;
  return {
    hipX: 0, hipY: hy, lean: 0, head: 0.8,
    hlx: -0.09, hly: 2.05, hrx: 0.09, hry: 2.05,
    flx: -0.12 - 0.02 * legLag, fly: 0.05 + 0.12 * legLag, frx: 0.12 + 0.02 * legLag, fry: 0.03 + 0.1 * legLag
  };
}
const E_hip = pk([[35.5, 0.86], [35.78, 0.64], [36.15, 0.89], [38, 0.895]]);
const E_hy = pk([[35.5, 2.0], [35.78, 1.75], [36.15, 1.6], [36.75, 1.0], [38, 1.0]]);
const E_hx = pk([[35.5, 0.09], [36.15, 0.12], [36.75, 0.15], [38, 0.15]]);
export function endChannels(t) {
  const b = 0.006 * Math.sin(t * 2.2);
  return {
    hipX: 0, hipY: E_hip(t) + b, lean: 0, head: 0.2,
    hlx: -E_hx(t), hly: E_hy(t) + b, hrx: E_hx(t), hry: E_hy(t) + b,
    flx: -HW - 0.01, fly: 0, frx: HW + 0.01, fry: 0
  };
}
export const endOrbY = t => E_hy(t) + 0.13;
