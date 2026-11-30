// renderFrame(f): draws film frame f. Pure function of f and the precomputed data.

import { FPS, VW, VH, SCALE, DOM, WORLD, paletteRGB, smooth, clamp, lerp, hash01 } from './config.js';
import { makeView } from './camera.js';
import { drawDomino, drawShadow, topPoint, corners } from './domino.js';
import { standingVis, fallenGlow, floorPool, lightVectors, shade, endFade, startFade } from './lighting.js';
import { drawEffects, drawMote } from './particles.js';
import { CUE, TEXTS } from './timeline.js';

const BG = '#020204';
const FAR_Z = 4.6;      // below this zoom (virtual px per unit) dominoes are drawn as instanced quads
const NB_U = 72, NB_K = 12; // colour buckets for the instanced pass

export function createRenderer(canvas, data) {
  const ctx = canvas.getContext('2d', { alpha: false });
  const { field, ev, meta } = data;
  const cam = meta.cam;
  const T = meta.times;
  const N = field.N;
  const gold = { x: field.x[meta.gold], y: field.y[meta.gold], yaw: field.yaw[meta.gold] };
  const hero0 = meta.hero[0];
  // instanced pass buffers
  const quad = new Float32Array(N * 8);
  const bucket = new Int32Array(N);
  const bCount = new Int32Array(NB_U * NB_K + 1);
  const bOrder = new Int32Array(N);
  const bColor = [];
  for (let u = 0; u < NB_U; u++) for (let k = 0; k < NB_K; k++) {
    const c = paletteRGB(u / (NB_U - 1) * 9);
    const kk = k / 6; // 0 .. 1.83
    let r = c[0] * Math.min(1, kk), g = c[1] * Math.min(1, kk), b = c[2] * Math.min(1, kk);
    if (kk > 1) { const w = (kk - 1) * 0.55; r += (255 - r) * w; g += (255 - g) * w; b += (255 - b) * w; }
    bColor.push(`rgb(${r | 0},${g | 0},${b | 0})`);
  }
  const vis = [];

  // brightness of domino i at time t (0 = invisible); also returns whether it is still standing
  // during the gold sequence the rest of the world sinks into darkness
  const goldSolo = t => smooth((t - 29.4) / 1.6) * (1 - smooth((t - (T.goldLands - 0.1)) / 0.9));
  function brightness(i, t) {
    const b = brightness0(i, t);
    if (field.zone[i] === 3) return b;
    const g = goldSolo(t);
    return g > 0 ? b * (1 - 0.8 * g) : b;
  }
  function brightness0(i, t) {
    const th = field.tHit[i];
    if (i === hero0) return t < th ? 0.95 * startFade(t) : fallenGlow(t, field.tFall[i]);
    if (t < th) {
      const v = standingVis(field.zone[i], th, t, T);
      return v * 0.62;
    }
    const s = standingVis(field.zone[i], th, th, T) * 0.62;
    const ramp = smooth((t - th) / 0.18);
    const k = lerp(s, 1, ramp);
    return t >= field.tFall[i] ? k * fallenGlow(t, field.tFall[i]) * 0.9 : k;
  }

  function renderFrame(f) {
    const t = f / FPS;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = BG; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    const view = makeView(cam, f);
    // tiny shake on the first close impacts
    if (view.z > 40) {
      let sh = 0;
      for (let e = Math.max(0, lowerBound(ev.t, t - 0.15)); e < ev.t.length && ev.t[e] <= t; e++) sh += Math.exp(-(t - ev.t[e]) / 0.045);
      if (sh > 0) { const a = Math.min(1.2, sh) * 0.7; view.ox += (hash01(f, 3) - 0.5) * a; view.oy += (hash01(f, 4) - 0.5) * a; }
    }
    rebind(view);
    const LV = lightVectors(cam, f);
    const fade = endFade(t);

    // floor pool of light
    const pool = floorPool(t, cam, f, gold);
    if (pool) {
      const X = view.X(pool.x, pool.y), Y = view.Y(pool.x, pool.y, 0);
      const R = pool.r * view.z;
      ctx.save(); ctx.translate(X, Y); ctx.scale(1, Math.max(0.12, view.sp));
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, R);
      g.addColorStop(0, `rgba(34,38,52,${0.85 * pool.k})`);
      g.addColorStop(0.45, `rgba(18,20,30,${0.6 * pool.k})`);
      g.addColorStop(1, 'rgba(2,2,4,0)');
      ctx.fillStyle = g; ctx.fillRect(-R, -R, 2 * R, 2 * R);
      ctx.restore();
    }

    // visible world rectangle
    const bb = worldBounds(view);
    const goldBright = brightness(meta.gold, t);
    if (view.z < FAR_Z) drawInstanced(view, f, t, bb, LV);
    else drawDetailed(view, f, t, bb, LV, pool);

    // the trigger plate, the linkage pulse and the rail
    drawTrigger(view, t, f);
    // gold glow
    drawGoldGlow(view, t, f, goldBright);

    // effects
    const det = smooth((view.z - 7) / 14);
    drawEffects(ctx, view, t, field, ev, det, { ripples: view.z > 18 });
    // the mote: once at the start, once for the gold
    {
      const P1 = topPoint(field.x[hero0], field.y[hero0], field.cosY[hero0], field.sinY[hero0], 0);
      drawMote(ctx, view, t, CUE.MOTE_DROP, CUE.MOTE_HIT, [P1[0] - field.cosY[hero0] * 0.05, P1[1] - field.sinY[hero0] * 0.05, P1[2] + 0.02]);
      const thg = field.theta(meta.gold, Math.round(CUE.MOTE2_HIT * FPS));
      const P2 = topPoint(gold.x, gold.y, field.cosY[meta.gold], field.sinY[meta.gold], thg);
      drawMote(ctx, view, t, CUE.MOTE2_HIT - 0.85, CUE.MOTE2_HIT, [P2[0], P2[1], P2[2] + 0.02]);
    }

    // vignette
    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    const vg = ctx.createRadialGradient(VW / 2, VH / 2, VH * 0.28, VW / 2, VH / 2, VH * 0.72);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, VW, VH);

    // end: everything fades to black except a gold glint at the centre (the loop frame)
    if (fade < 1) {
      ctx.fillStyle = `rgba(2,2,4,${1 - fade})`; ctx.fillRect(0, 0, VW, VH);
      const X = view.X(gold.x, gold.y), Y = view.Y(gold.x, gold.y, 0.1);
      const a = (1 - fade) * 0.8 * (1 - smooth((t - 44.75) / 0.25));
      const gr = ctx.createRadialGradient(X, Y, 0, X, Y, 9);
      gr.addColorStop(0, `rgba(255,230,160,${a})`); gr.addColorStop(0.3, `rgba(236,180,70,${a * 0.5})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = gr; ctx.fillRect(X - 9, Y - 9, 18, 18);
    }

    drawTexts(t, f);
  }

  // ---------- detailed (close) pass ----------
  function drawDetailed(view, f, t, bb, LV, pool) {
    vis.length = 0;
    field.forEachIn(bb[0], bb[1], bb[2], bb[3], i => {
      const k = brightness(i, t);
      if (k < 0.012) return;
      const X = view.X(field.x[i], field.y[i]);
      if (X < -40 || X > VW + 40) return;
      vis.push(i);
    });
    // far to near
    const dk = new Map();
    for (const i of vis) {
      const th = field.theta(i, f), r = 0.5 * Math.sin(th) * DOM.H;
      dk.set(i, view.depth(field.x[i] + field.cosY[i] * r, field.y[i] + field.sinY[i] * r) - 0.35 * Math.cos(th) * view.cp / Math.max(0.2, view.sp));
    }
    vis.sort((a, b) => dk.get(b) - dk.get(a));
    const detail = smooth((view.z - 6) / 16);
    // shadows inside the pool
    if (pool && detail > 0.02) {
      for (const i of vis) {
        const dx = field.x[i] - pool.x, dy = field.y[i] - pool.y;
        const fall = Math.max(0, 1 - Math.hypot(dx, dy) / pool.r);
        const k = brightness(i, t);
        const a = 0.55 * fall * pool.k * Math.min(1, k * 1.4) * detail;
        if (a > 0.01) drawShadow(ctx, view, field.x[i], field.y[i], field.cosY[i], field.sinY[i], field.theta(i, f), LV, a);
      }
    }
    const col = [0, 0, 0];
    for (const i of vis) {
      const k = brightness(i, t);
      const th = field.theta(i, f);
      const isGold = field.zone[i] === 3;
      col[0] = field.rgb[i * 3]; col[1] = field.rgb[i * 3 + 1]; col[2] = field.rgb[i * 3 + 2];
      let kk = k;
      if (t < field.tHit[i] && i !== hero0) {
        // standing, not yet struck: desaturated, dim
        const gsc = (col[0] + col[1] + col[2]) / 3;
        col[0] = lerp(gsc, col[0], 0.55); col[1] = lerp(gsc, col[1], 0.55); col[2] = lerp(gsc, col[2], 0.55);
      }
      if (kk > 1) { const w = (kk - 1) * 0.5; col[0] += (255 - col[0]) * w; col[1] += (255 - col[1]) * w; col[2] += (255 - col[2]) * w; kk = 1; }
      drawDomino(ctx, view, field.x[i], field.y[i], field.cosY[i], field.sinY[i], th, col, kk, detail, LV, isGold);
    }
  }

  // ---------- instanced (wide) pass ----------
  function drawInstanced(view, f, t, bb, LV) {
    bCount.fill(0);
    let n = 0;
    const { c, s, sp, cp, z, cx, cy, ox, oy } = view;
    const H = DOM.H, Tt = DOM.T, Wh = DOM.W / 2;
    const sUp = shade(LV.L[2]);
    const idx = [];
    field.forEachIn(bb[0], bb[1], bb[2], bb[3], i => {
      const k = brightness(i, t) * sUp;
      if (k < 0.03) return;
      const th = (f < field.f0[i]) ? 0 : (f >= field.f1[i] ? field.thFinal[i] : field.theta(i, f));
      const co = field.cosY[i], si = field.sinY[i];
      const px = field.x[i] + co * Tt / 2, py = field.y[i] + si * Tt / 2;
      const st = Math.sin(th), ct = Math.cos(th);
      const bx = px - co * Tt * ct, by = py - si * Tt * ct, bh = Tt * st;
      const tx = px + co * H * st, ty = py + si * H * st, thh = H * ct;
      // project
      let dx = bx - cx, dy = by - cy;
      const BX = ox + z * (c * dx + s * dy), BY = oy - z * ((-s * dx + c * dy) * sp + bh * cp);
      dx = tx - cx; dy = ty - cy;
      const TX = ox + z * (c * dx + s * dy), TY = oy - z * ((-s * dx + c * dy) * sp + thh * cp);
      if ((BX < -4 && TX < -4) || (BX > VW + 4 && TX > VW + 4) || (BY < -4 && TY < -4) || (BY > VH + 4 && TY > VH + 4)) return;
      const lx = -si * Wh, ly = co * Wh; // left
      const SX = z * (c * lx + s * ly), SY = -z * ((-s * lx + c * ly) * sp);
      const o = n * 8;
      quad[o] = BX + SX; quad[o + 1] = BY + SY; quad[o + 2] = BX - SX; quad[o + 3] = BY - SY;
      quad[o + 4] = TX - SX; quad[o + 5] = TY - SY; quad[o + 6] = TX + SX; quad[o + 7] = TY + SY;
      const qu = Math.min(NB_U - 1, Math.round(field.colU[i] / 9 * (NB_U - 1)));
      const qk = Math.min(NB_K - 1, Math.round(k * 6));
      const b = qu * NB_K + qk;
      bucket[n] = b; bCount[b + 1]++;
      n++;
    });
    for (let b = 0; b < NB_U * NB_K; b++) bCount[b + 1] += bCount[b];
    const fill = bCount.slice();
    for (let q = 0; q < n; q++) bOrder[fill[bucket[q]]++] = q;
    for (let b = 0; b < NB_U * NB_K; b++) {
      const a0 = bCount[b], a1 = bCount[b + 1];
      if (a1 === a0) continue;
      ctx.fillStyle = bColor[b];
      ctx.beginPath();
      for (let p = a0; p < a1; p++) {
        const o = bOrder[p] * 8;
        ctx.moveTo(quad[o], quad[o + 1]); ctx.lineTo(quad[o + 2], quad[o + 3]); ctx.lineTo(quad[o + 4], quad[o + 5]); ctx.lineTo(quad[o + 6], quad[o + 7]);
        ctx.closePath();
      }
      ctx.fill();
    }
  }

  function drawGoldGlow(view, t, f, k) {
    if (k < 0.05) return;
    const th = field.theta(meta.gold, f);
    const P = topPoint(gold.x, gold.y, field.cosY[meta.gold], field.sinY[meta.gold], th * 0.5);
    const X = view.X(P[0], P[1]), Y = view.Y(P[0], P[1], P[2] * 0.6);
    const R = Math.max(10, view.z * 1.15);
    const pulse = 0.85 + 0.15 * Math.sin(t * 3.1);
    const late = t > T.goldLands ? 0.6 + 0.4 * smooth((t - 41.5) / 1.5) : 1;
    const a = Math.min(1, k) * 0.22 * pulse * late;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const g = ctx.createRadialGradient(X, Y, 0, X, Y, R);
    g.addColorStop(0, `rgba(255,214,120,${a})`); g.addColorStop(0.4, `rgba(236,170,60,${a * 0.4})`); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(X - R, Y - R, 2 * R, 2 * R);
    ctx.restore();
  }

  function drawTrigger(view, t, f) {
    const pl = meta.plate;
    const near = smooth((t - 29.5) / 1.5);
    if (near <= 0) return;
    const hit = t - T.goldLands;
    // plate: a small dark metal square under where the gold will land
    {
      const co = Math.cos(pl.yaw), si = Math.sin(pl.yaw), h = 0.26;
      const pts = [[-h, -h], [h, -h], [h, h], [-h, h]].map(([a, b]) => [pl.x + co * a - si * b, pl.y + si * a + co * b]);
      const flash = hit > 0 ? Math.exp(-hit / 0.5) : 0;
      ctx.beginPath();
      pts.forEach((p, k) => { const X = view.X(p[0], p[1]), Y = view.Y(p[0], p[1], 0.01); if (k) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); });
      ctx.closePath();
      const base = 0.25 * near;
      ctx.fillStyle = `rgba(${40 + 215 * flash | 0},${38 + 170 * flash | 0},${34 + 80 * flash | 0},${Math.min(1, base + flash)})`;
      ctx.fill();
      ctx.strokeStyle = `rgba(200,170,110,${0.18 * near + 0.6 * flash})`; ctx.lineWidth = Math.max(0.5, view.z * 0.01); ctx.stroke();
    }
    if (hit < 0) return;
    // linkage pulse: 48 hidden spokes light up from the plate out to the rail
    const dur = T.trigger - T.goldLands;
    const u = clamp(hit / dur, 0, 1);
    const R0 = 1.0, R1 = WORLD.ANN_R0 - 0.6;
    const head = R0 + (R1 - R0) * (1 - Math.pow(1 - u, 1.6));
    const fadeOut = 1 - smooth((hit - dur) / 1.2);
    if (fadeOut <= 0) return;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const NS = 48;
    ctx.lineCap = 'round';
    for (let q = 0; q < NS; q++) {
      const a = q / NS * Math.PI * 2 + 0.03;
      const tail = Math.max(R0, head - 26);
      const X0 = view.X(Math.cos(a) * tail, Math.sin(a) * tail), Y0 = view.Y(Math.cos(a) * tail, Math.sin(a) * tail, 0.02);
      const X1 = view.X(Math.cos(a) * head, Math.sin(a) * head), Y1 = view.Y(Math.cos(a) * head, Math.sin(a) * head, 0.02);
      const g = ctx.createLinearGradient(X0, Y0, X1, Y1);
      g.addColorStop(0, 'rgba(255,200,90,0)'); g.addColorStop(1, `rgba(255,220,140,${0.55 * fadeOut})`);
      ctx.strokeStyle = g; ctx.lineWidth = 1.1; ctx.beginPath(); ctx.moveTo(X0, Y0); ctx.lineTo(X1, Y1); ctx.stroke();
    }
    // the rail ring flashes as it fires
    const rf = hit > dur ? Math.exp(-(hit - dur) / 0.35) : 0;
    if (rf > 0.01) {
      ctx.strokeStyle = `rgba(255,214,130,${0.7 * rf})`; ctx.lineWidth = 1.4;
      ctx.beginPath();
      for (let q = 0; q <= 200; q++) { const a = q / 200 * Math.PI * 2, r = WORLD.ANN_R0 - 0.5; const X = view.X(Math.cos(a) * r, Math.sin(a) * r), Y = view.Y(Math.cos(a) * r, Math.sin(a) * r, 0); if (q) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); }
      ctx.stroke();
    }
    ctx.restore();
  }

  // ---------- type ----------
  const fmt = n => n.toLocaleString('en-US');
  function drawTexts(t, f) {
    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    // counter
    const cnt = meta.counter[f];
    const cA = smooth((t - 4.0) / 0.35) * (1 - 0.45 * smooth((t - 29.6) / 1.0) * (1 - smooth((t - 36.6) / 0.8))) * (1 - smooth((t - 44.3) / 0.5));
    if (cA > 0.01) {
      ctx.font = '600 12.5px Manrope';
      ctx.letterSpacing = '2.6px';
      ctx.fillStyle = `rgba(236,238,244,${0.78 * cA})`;
      const pulse100k = t > meta.times.t100k ? Math.exp(-(t - meta.times.t100k) / 0.5) : 0;
      ctx.fillText('DOMINOES FALLEN: ' + fmt(cnt), VW / 2, 92);
      if (pulse100k > 0.01) {
        ctx.fillStyle = `rgba(255,214,120,${0.6 * pulse100k * cA})`;
        ctx.fillText('DOMINOES FALLEN: ' + fmt(cnt), VW / 2, 92);
      }
    }
    // titles
    for (const tx of TEXTS) {
      if (t < tx.t0 || t > tx.t1) continue;
      const a = smooth((t - tx.t0) / 0.32) * (1 - smooth((t - (tx.t1 - 0.4)) / 0.4));
      const rise = (1 - smooth((t - tx.t0) / 0.6)) * 6;
      ctx.font = '700 21px Manrope';
      ctx.letterSpacing = '5px';
      ctx.fillStyle = `rgba(250,250,252,${a})`;
      ctx.shadowColor = 'rgba(0,0,0,0.85)'; ctx.shadowBlur = 14;
      ctx.fillText(tx.text, VW / 2, 772 + rise);
      ctx.shadowBlur = 0;
    }
    ctx.letterSpacing = '0px';
  }

  return { renderFrame, ctx };
}

function lowerBound(arr, v) { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] < v) lo = m + 1; else hi = m; } return lo; }

// after shaking the view, rebuild its projection closures
function rebind(view) {
  const { c, s, sp, cp, z, cx, cy } = view;
  view.X = (x, y) => view.ox + z * (c * (x - cx) + s * (y - cy));
  view.Y = (x, y, h) => view.oy - z * ((-s * (x - cx) + c * (y - cy)) * sp + h * cp);
}

// world AABB of the screen (ground plane), padded for domino height
function worldBounds(view) {
  const { c, s, sp, cp, z, cx, cy, ox, oy } = view;
  const pad = 1.6, hpad = (cp / Math.max(0.1, sp)) * 1.2 + 1.2;
  const xs = [], ys = [];
  for (const [X, Y] of [[0, 0], [VW, 0], [0, VH], [VW, VH]]) {
    const xp = (X - ox) / z;
    for (const extra of [0, -hpad]) {
      const yp = (oy - Y) / (z * sp) + extra;
      xs.push(cx + c * xp - s * yp); ys.push(cy + s * xp + c * yp);
    }
  }
  return [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad];
}
