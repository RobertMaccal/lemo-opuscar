// One domino: a rigid box W×T×H that pivots about its front-bottom edge.
// Geometry, visible faces, flat shading with rounded corners and an upper-edge highlight.

import { DOM } from './config.js';
import { shade } from './lighting.js';

const { W, T, H } = DOM;
// local corners (a along heading from the pivot, z up), each with left/right side
const AZ = [[0, 0], [0, H], [-T, H], [-T, 0]];
// faces as corner indices (corner k: AZ index * 2 + side(0 left, 1 right))
const FACES = [
  { c: [0, 2, 3, 1], n: 'front' },
  { c: [6, 7, 5, 4], n: 'back' },
  { c: [2, 4, 5, 3], n: 'top' },
  { c: [0, 6, 4, 2], n: 'left' },
  { c: [1, 3, 5, 7], n: 'right' },
  { c: [0, 1, 7, 6], n: 'bottom' }
];

// world corners → out (8 × [x, y, h])
export function corners(x, y, co, si, th, out) {
  const ct = Math.cos(th), st = Math.sin(th);
  const px = x + co * (T / 2), py = y + si * (T / 2); // pivot (front-bottom edge, centre)
  const sx = -si, sy = co;                            // left
  for (let k = 0; k < 4; k++) {
    const a = AZ[k][0], z = AZ[k][1];
    const a2 = a * ct + z * st, z2 = -a * st + z * ct;
    const bx = px + co * a2, by = py + si * a2;
    out[k * 2][0] = bx + sx * (W / 2); out[k * 2][1] = by + sy * (W / 2); out[k * 2][2] = z2;
    out[k * 2 + 1][0] = bx - sx * (W / 2); out[k * 2 + 1][1] = by - sy * (W / 2); out[k * 2 + 1][2] = z2;
  }
  return out;
}

export function faceNormals(co, si, th) {
  const ct = Math.cos(th), st = Math.sin(th);
  const front = [co * ct, si * ct, -st];
  const top = [co * st, si * st, ct];
  const left = [-si, co, 0];
  return {
    front, back: [-front[0], -front[1], -front[2]], top, bottom: [-top[0], -top[1], -top[2]],
    left, right: [si, -co, 0]
  };
}

const C8 = Array.from({ length: 8 }, () => [0, 0, 0]);
const S8 = Array.from({ length: 8 }, () => [0, 0]);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

const rgbStr = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

// Draw a domino in detail. view: projection; col: [r,g,b] 0..255; k: brightness multiplier;
// detail 0..1 blends in rounded corners and the edge highlight; metal: gold treatment.
export function drawDomino(ctx, view, x, y, co, si, th, col, k, detail, LV, metal = false, alpha = 1) {
  corners(x, y, co, si, th, C8);
  for (let q = 0; q < 8; q++) { S8[q][0] = view.X(C8[q][0], C8[q][1]); S8[q][1] = view.Y(C8[q][0], C8[q][1], C8[q][2]); }
  const N = faceNormals(co, si, th);
  const rad = detail * Math.max(0.6, W * view.z * 0.11);
  ctx.lineJoin = 'round';
  for (const F of FACES) {
    const n = N[F.n];
    const vis = dot(n, LV.V);
    if (vis <= 0.004) continue;
    let s = shade(dot(n, LV.L));
    let r = col[0] * s * k, g = col[1] * s * k, b = col[2] * s * k;
    if (metal) {
      // polished metal: darker body, a broad warm sheen and a hot specular from the half vector
      const hx = LV.L[0] + LV.V[0], hy = LV.L[1] + LV.V[1], hz = LV.L[2] + LV.V[2], hl = Math.hypot(hx, hy, hz);
      const nh = Math.max(0, (n[0] * hx + n[1] * hy + n[2] * hz) / hl);
      const sp = Math.pow(nh, 22), sheen = Math.pow(nh, 3);
      const base = 0.42 + 0.35 * s;
      r = (150 * base + 120 * sheen + 255 * sp) * k; g = (104 * base + 92 * sheen + 240 * sp) * k; b = (34 * base + 30 * sheen + 200 * sp) * k;
    }
    const c = rgbStr(Math.min(255, r), Math.min(255, g), Math.min(255, b), alpha);
    const p = F.c;
    ctx.beginPath();
    ctx.moveTo(S8[p[0]][0], S8[p[0]][1]);
    ctx.lineTo(S8[p[1]][0], S8[p[1]][1]);
    ctx.lineTo(S8[p[2]][0], S8[p[2]][1]);
    ctx.lineTo(S8[p[3]][0], S8[p[3]][1]);
    ctx.closePath();
    ctx.fillStyle = c; ctx.fill();
    if (rad > 0.3) { ctx.strokeStyle = c; ctx.lineWidth = rad; ctx.stroke(); }
  }
  // highlight along the upper (top-front) edge when the top face is visible
  if (detail > 0.05 && dot(N.top, LV.V) > 0) {
    const a = S8[2], b = S8[3];
    ctx.strokeStyle = rgbStr(255, 255, 255, 0.35 * detail * Math.min(1, k) * alpha);
    ctx.lineWidth = Math.max(0.5, view.z * 0.035);
    ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
  }
}

// soft shadow on the floor: corners projected along the light onto h = 0, convex hull
const G8 = Array.from({ length: 8 }, () => [0, 0]);
export function drawShadow(ctx, view, x, y, co, si, th, LV, alpha) {
  corners(x, y, co, si, th, C8);
  const L = LV.L; const lz = Math.max(0.25, L[2]);
  for (let q = 0; q < 8; q++) {
    const h = C8[q][2];
    const gx = C8[q][0] - L[0] / lz * h, gy = C8[q][1] - L[1] / lz * h;
    G8[q][0] = view.X(gx, gy); G8[q][1] = view.Y(gx, gy, 0);
  }
  const hull = convexHull(G8);
  ctx.beginPath(); ctx.moveTo(hull[0][0], hull[0][1]);
  for (let q = 1; q < hull.length; q++) ctx.lineTo(hull[q][0], hull[q][1]);
  ctx.closePath();
  ctx.fillStyle = `rgba(0,0,0,${alpha})`;
  ctx.fill();
}

function convexHull(pts) {
  const p = pts.map(q => [q[0], q[1]]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  up.pop(); lo.pop();
  return lo.concat(up);
}

// screen-space anchor points for effects
export function topPoint(x, y, co, si, th) {
  const px = x + co * (T / 2), py = y + si * (T / 2);
  return [px + co * H * Math.sin(th), py + si * H * Math.sin(th), H * Math.cos(th)];
}
