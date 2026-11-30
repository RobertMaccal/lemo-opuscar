// Impact effects, all derived from the event list (so they sit on exactly the same frames as the sound):
// tiny specks, a contact flash and a faint floor ripple. Deterministic: every speck is seeded by its event index.

import { hash01, clamp, DOM } from './config.js';
import { topPoint } from './domino.js';

const LIFE = 0.55;

function lowerBound(arr, v) { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] < v) lo = m + 1; else hi = m; } return lo; }

export function drawEffects(ctx, view, t, field, ev, detail, opts = {}) {
  if (detail <= 0.01) return;
  const a0 = lowerBound(ev.t, t - LIFE), a1 = lowerBound(ev.t, t + 1e-6);
  if (a1 - a0 > 900) return; // only the close shots use per-event effects
  const z = view.z;
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  for (let e = a0; e < a1; e++) {
    const age = t - ev.t[e];
    const i = ev.i[e], kind = ev.k[e];
    if (kind === 3) continue; // rocking on the base: sound only
    const co = field.cosY[i], si = field.sinY[i];
    const isGold = field.zone[i] === 3;
    // contact point: striker's top edge at contact (impact) or its far end on the floor (landing)
    let P;
    if (kind === 1) P = topPoint(field.x[i], field.y[i], co, si, 0.47);
    else P = topPoint(field.x[i], field.y[i], co, si, Math.PI / 2 - 0.05);
    const sx = view.X(P[0], P[1]), sy = view.Y(P[0], P[1], P[2]);
    if (sx < -60 || sx > 600 || sy < -60 || sy > 1020) continue;
    const c = isGold ? [255, 214, 120] : [field.rgb[i * 3], field.rgb[i * 3 + 1], field.rgb[i * 3 + 2]];
    const strength = clamp(Math.abs(ev.v[e]) / 6, 0.35, 1.6) * (isGold ? 2.2 : 1);
    // contact flash
    const fl = Math.exp(-age / 0.07) * detail * 0.55 * Math.min(1, strength);
    if (fl > 0.01) {
      const R = Math.max(2.5, z * 0.32 * (isGold ? 2.2 : 1));
      const gr = ctx.createRadialGradient(sx, sy, 0, sx, sy, R);
      gr.addColorStop(0, `rgba(255,255,255,${fl})`);
      gr.addColorStop(0.35, `rgba(${c[0]},${c[1]},${c[2]},${fl * 0.55})`);
      gr.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = gr; ctx.fillRect(sx - R, sy - R, 2 * R, 2 * R);
    }
    // floor ripple around the landing point / struck domino base
    if (opts.ripples) {
      const rr = (0.2 + 1.1 * Math.sqrt(age / LIFE)) * (isGold ? 2.4 : 1);
      const ra = (1 - age / LIFE) * 0.22 * detail;
      if (ra > 0.01) {
        const gx = kind === 1 ? field.x[i] + co * DOM.D : P[0], gy = kind === 1 ? field.y[i] + si * DOM.D : P[1];
        ctx.strokeStyle = `rgba(${c[0]},${c[1]},${c[2]},${ra})`;
        ctx.lineWidth = Math.max(0.5, z * 0.012);
        ctx.beginPath();
        for (let q = 0; q <= 40; q++) {
          const a = q / 40 * Math.PI * 2;
          const X = view.X(gx + Math.cos(a) * rr, gy + Math.sin(a) * rr), Y = view.Y(gx + Math.cos(a) * rr, gy + Math.sin(a) * rr, 0);
          if (q === 0) ctx.moveTo(X, Y); else ctx.lineTo(X, Y);
        }
        ctx.stroke();
      }
    }
    // specks
    const n = isGold ? 22 : 6;
    for (let q = 0; q < n; q++) {
      const h1 = hash01(e * 31 + q, 11), h2 = hash01(e * 31 + q, 12), h3 = hash01(e * 31 + q, 13), h4 = hash01(e * 31 + q, 14);
      const life = LIFE * (0.55 + 0.45 * h4);
      if (age > life) continue;
      const ang = h1 * Math.PI * 2;
      const sp = (0.35 + 1.1 * h2) * strength;
      const vx = Math.cos(ang) * sp, vy = Math.sin(ang) * sp, vz = (0.9 + 1.6 * h3) * strength;
      const wx = P[0] + vx * age, wy = P[1] + vy * age, wz = Math.max(0, P[2] + vz * age - 0.5 * 7.5 * age * age);
      const X = view.X(wx, wy), Y = view.Y(wx, wy, wz);
      const al = (1 - age / life) * detail * 0.9;
      const s = Math.max(0.55, z * 0.022 * (0.6 + h4));
      const mix = h3 > 0.5 ? 1 : 0.4;
      ctx.fillStyle = `rgba(${255 * mix + c[0] * (1 - mix) | 0},${255 * mix + c[1] * (1 - mix) | 0},${255 * mix + c[2] * (1 - mix) | 0},${al})`;
      ctx.fillRect(X - s / 2, Y - s / 2, s, s);
    }
  }
  ctx.restore();
}

// the white mote: falls from above onto a point (world), lands at tHit, bounces off and fades
export function drawMote(ctx, view, t, tDrop, tHit, P, alpha = 1) {
  if (t < tDrop || t > tHit + 0.6) return;
  let h, ox = 0, oy = 0, a = 1;
  if (t <= tHit) {
    const u = (t - tDrop) / (tHit - tDrop);
    h = P[2] + 3.2 * (1 - u * u);
  } else {
    const b = t - tHit;
    h = P[2] + 0.55 * b - 2.2 * b * b; ox = -0.35 * b; oy = 0.12 * b; a = 1 - b / 0.6;
    if (h < 0) h = 0;
  }
  const X = view.X(P[0] + ox, P[1] + oy), Y = view.Y(P[0] + ox, P[1] + oy, h);
  const r = Math.max(1.2, view.z * 0.028);
  ctx.save();
  ctx.globalCompositeOperation = 'lighter';
  const gr = ctx.createRadialGradient(X, Y, 0, X, Y, r * 5);
  gr.addColorStop(0, `rgba(255,255,255,${0.9 * a * alpha})`);
  gr.addColorStop(0.25, `rgba(220,240,255,${0.35 * a * alpha})`);
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = gr; ctx.fillRect(X - r * 5, Y - r * 5, r * 10, r * 10);
  // faint trail while falling
  if (t <= tHit) {
    const Yt = view.Y(P[0], P[1], h + 0.9);
    const lg = ctx.createLinearGradient(X, Y, X, Yt);
    lg.addColorStop(0, `rgba(255,255,255,${0.35 * alpha})`); lg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.strokeStyle = lg; ctx.lineWidth = r * 0.8; ctx.beginPath(); ctx.moveTo(X, Y); ctx.lineTo(X, Yt); ctx.stroke();
  }
  ctx.restore();
}
