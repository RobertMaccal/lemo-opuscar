// renderFrame(f): black void, a glass floor that reflects, the light above, glowing stick figures.
import { FPS, VW, VH, SCALE, PALETTE, TR, P, NPH, GRAB, LAND, DESC0, ORB_Y, clamp, lerp, smooth, hash01 } from './config.js';
import { figures, figureAt, orbPos, events, cameraPath } from './choreo.js';
import { BODY } from './rig.js';

export function createRenderer(canvas) {
  const ctx = canvas.getContext('2d', { alpha: false });
  const cam = cameraPath();
  const EV = events();
  const lands = EV.filter(e => e.type === 'land' && !e.solo).map(e => e.t);

  let view;
  const X = x => VW / 2 + x * view.s;
  const Y = y => VH / 2 - (y - view.c) * view.s;

  const colorOf = k => PALETTE[k];
  const rgba = (c, a) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

  function strokeFigure(J, col, alpha, width, flip = false) {
    const y = flip ? (v => Y(-v)) : Y;
    const seg = (a, b) => { ctx.moveTo(X(a[0]), y(a[1])); ctx.lineTo(X(b[0]), y(b[1])); };
    ctx.beginPath();
    // spine + shoulders + pelvis
    ctx.moveTo(X(J.hip[0]), y(J.hip[1])); ctx.lineTo(X(J.neck[0]), y(J.neck[1]));
    seg(J.sL, J.sR); seg(J.pL, J.pR);
    // arms
    ctx.moveTo(X(J.sL[0]), y(J.sL[1])); ctx.lineTo(X(J.eL[0]), y(J.eL[1])); ctx.lineTo(X(J.hL[0]), y(J.hL[1]));
    ctx.moveTo(X(J.sR[0]), y(J.sR[1])); ctx.lineTo(X(J.eR[0]), y(J.eR[1])); ctx.lineTo(X(J.hR[0]), y(J.hR[1]));
    // legs
    ctx.moveTo(X(J.pL[0]), y(J.pL[1])); ctx.lineTo(X(J.kL[0]), y(J.kL[1])); ctx.lineTo(X(J.fL[0]), y(J.fL[1]));
    ctx.moveTo(X(J.pR[0]), y(J.pR[1])); ctx.lineTo(X(J.kR[0]), y(J.kR[1])); ctx.lineTo(X(J.fR[0]), y(J.fR[1]));
    ctx.strokeStyle = rgba(col, alpha); ctx.lineWidth = width; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.stroke();
    ctx.beginPath(); ctx.arc(X(J.head[0]), y(J.head[1]), BODY.headR * view.s, 0, Math.PI * 2);
    ctx.fillStyle = rgba(col, alpha); ctx.fill();
  }

  function drawFigure(J, col, alpha, glow, flip = false) {
    const w = Math.max(1.4, 0.072 * view.s);
    ctx.save();
    if (glow > 0) { ctx.shadowColor = rgba(col, 0.9 * glow); ctx.shadowBlur = Math.max(6, 0.35 * view.s) * glow; }
    strokeFigure(J, col, alpha, w, flip);
    ctx.restore();
    // hot white core
    const core = [lerp(col[0], 255, 0.65), lerp(col[1], 255, 0.65), lerp(col[2], 255, 0.65)];
    strokeFigure(J, core, alpha * 0.85, w * 0.42, flip);
  }

  function drawOrb(t, o, k) {
    const x = X(o[0]), y = Y(o[1]);
    const pulse = 0.88 + 0.12 * Math.sin(t * 2.6);
    const R0 = Math.max(3, 0.13 * view.s);
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    // light column toward the floor (before it is taken)
    if (t < GRAB + 0.4) {
      const a = 0.05 * k * (t < GRAB ? 1 : 1 - (t - GRAB) / 0.4);
      const g = ctx.createLinearGradient(0, y, 0, Y(0));
      g.addColorStop(0, `rgba(255,236,190,${a})`); g.addColorStop(1, 'rgba(255,236,190,0)');
      ctx.fillStyle = g; const w = R0 * 3.2; ctx.fillRect(x - w / 2, y, w, Y(0) - y);
    }
    const cap = Math.min(1, 9 / R0);
    for (const [rr0, a] of [[R0 * 14 * cap, 0.10], [R0 * 6 * Math.max(0.55, cap), 0.22], [R0 * 2.6, 0.5]]) {
      const rr = rr0;
      const g = ctx.createRadialGradient(x, y, 0, x, y, rr * pulse);
      g.addColorStop(0, `rgba(255,240,205,${a * k})`); g.addColorStop(1, 'rgba(255,200,120,0)');
      ctx.fillStyle = g; ctx.fillRect(x - rr, y - rr, rr * 2, rr * 2);
    }
    // thin rays
    ctx.strokeStyle = `rgba(255,240,210,${0.10 * k})`; ctx.lineWidth = 0.8;
    for (let i = 0; i < 6; i++) {
      const a = t * 0.12 + i * Math.PI / 3, L = R0 * (9 + 3 * Math.sin(t * 1.3 + i)) * cap;
      ctx.beginPath(); ctx.moveTo(x + Math.cos(a) * R0 * 1.6, y + Math.sin(a) * R0 * 1.6); ctx.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L); ctx.stroke();
    }
    ctx.restore();
    ctx.beginPath(); ctx.arc(x, y, R0, 0, Math.PI * 2); ctx.fillStyle = `rgba(255,252,240,${Math.min(1, k)})`; ctx.fill();
  }

  function renderFrame(f) {
    const t = f / FPS;
    view = { s: VH / cam.V[f], c: cam.C[f] };
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#020204'; ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(SCALE, 0, 0, SCALE, 0, 0);
    const fadeIn = smooth((t - 0.15) / 1.2);
    const grabFlash = t >= GRAB ? Math.exp(-(t - GRAB) / 0.45) : 0;
    const figs = figures(t);
    const o = orbPos(t);
    const orbK = fadeIn * (1 + 1.6 * grabFlash + 0.25 * smooth((t - GRAB) / 0.5) + 0.06 * figs.filter(F => F.dissolve >= 1).length) * (1 - 0.45 * smooth((t - LAND) / 0.8));

    // floor glow under the scene and the floor line
    const gy = Y(0);
    {
      const pool = ctx.createRadialGradient(VW / 2, gy, 0, VW / 2, gy, VW * 0.75);
      const near = t > DESC0 ? smooth((t - DESC0) / 2.5) * 0.25 : 0;
      pool.addColorStop(0, `rgba(40,44,60,${(0.35 + near) * fadeIn})`); pool.addColorStop(1, 'rgba(2,2,4,0)');
      ctx.save(); ctx.translate(0, gy); ctx.scale(1, 0.18); ctx.translate(0, -gy); ctx.fillStyle = pool; ctx.fillRect(0, gy - VW, VW, VW * 2); ctx.restore();
      const lg = ctx.createLinearGradient(0, 0, VW, 0);
      lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, `rgba(220,226,240,${0.32 * fadeIn})`); lg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = lg; ctx.fillRect(0, gy - 0.5, VW, 1);
    }

    // reflections (only near the floor), then fade them into the floor
    ctx.save();
    ctx.beginPath(); ctx.rect(0, gy, VW, VH - gy); ctx.clip();
    for (const F of figs) {
      if (F.dissolve >= 1) continue;
      const a = 0.16 * F.born * (1 - F.dissolve) * fadeIn;
      if (a > 0.01) drawFigure(F.J, colorOf(F.k), a, 0.5, true);
    }
    const rg = ctx.createLinearGradient(0, gy, 0, gy + 0.9 * view.s * 2.2);
    rg.addColorStop(0, 'rgba(2,2,4,0.2)'); rg.addColorStop(1, 'rgba(2,2,4,1)');
    ctx.fillStyle = rg; ctx.fillRect(0, gy, VW, VH - gy);
    ctx.restore();

    // the light (behind the hero once he holds it, it is drawn after)
    if (t < GRAB) drawOrb(t, o, orbK);

    // birth rings and landing sparks
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const F of figs) {
      if (!F.tb || F.frozen) continue;
      const a = t - F.tb;
      if (a >= 0 && a < 0.9) {
        const col = colorOf(F.k), rr = (0.2 + 1.8 * Math.sqrt(a / 0.9)) * view.s, al = (1 - a / 0.9) * 0.55;
        ctx.strokeStyle = rgba(col, al); ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.ellipse(X(0), gy, rr, rr * 0.16, 0, 0, Math.PI * 2); ctx.stroke();
        const fl = Math.exp(-a / 0.12);
        const g = ctx.createRadialGradient(X(0), gy - 0.9 * view.s, 0, X(0), gy - 0.9 * view.s, 1.6 * view.s);
        g.addColorStop(0, rgba(col, 0.5 * fl)); g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH);
      }
    }
    // every landing lights the joints where hands meet feet, travelling up the tower
    for (const tl of lands) {
      const a = t - tl; if (a < 0 || a > 0.5) continue;
      for (const F of figs) {
        if (F.k === 0 && t >= GRAB) continue;
        const lvlDelay = 0.012 * (NPH - F.k);
        const aa = a - lvlDelay; if (aa < 0) continue;
        const fl = Math.exp(-aa / 0.1) * 0.8;
        for (const p of [F.J.fL, F.J.fR]) {
          const g = ctx.createRadialGradient(X(p[0]), Y(p[1]), 0, X(p[0]), Y(p[1]), 0.32 * view.s);
          g.addColorStop(0, `rgba(255,255,255,${fl})`); g.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.fillStyle = g; ctx.fillRect(X(p[0]) - 0.32 * view.s, Y(p[1]) - 0.32 * view.s, 0.64 * view.s, 0.64 * view.s);
        }
      }
    }
    ctx.restore();

    // figures: trails while airborne, then the figure
    for (let q = figs.length - 1; q >= 0; q--) {
      const F = figs[q];
      const col = colorOf(F.k);
      const vis = F.born * (1 - F.dissolve) * fadeIn;
      if (vis <= 0.01) continue;
      if (F.air) {
        for (let s = 3; s >= 1; s--) {
          const J = figureAt(F.k, t - s * 0.028);
          drawFigure(J, col, vis * 0.1 * (4 - s) / 3, 0);
        }
      }
      // newborns draw in from the feet up
      if (F.born < 1) {
        ctx.save(); const top = Y(F.J.head[1] + 0.2), bot = Y(-0.05);
        ctx.beginPath(); ctx.rect(0, lerp(bot, top, F.born), VW, VH); ctx.clip();
        drawFigure(F.J, col, vis, 1.2); ctx.restore();
      } else drawFigure(F.J, col, vis * (F.k === 0 ? 1 : 0.92), F.k === 0 ? 1.15 : 0.95);
    }

    // dissolving echoes stream up into the light
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const F of figs) {
      if (F.dissolve <= 0 || F.dissolve >= 1) continue;
      const col = colorOf(F.k), u = F.dissolve;
      const pts = ['head', 'neck', 'hip', 'hL', 'hR', 'eL', 'eR', 'kL', 'kR', 'fL', 'fR', 'sL', 'sR'];
      for (let i = 0; i < 60; i++) {
        const a = F.J[pts[i % pts.length]], b = F.J[pts[(i * 7 + 3) % pts.length]], m = hash01(i, F.k);
        const sx = lerp(a[0], b[0], m * 0.5), sy = lerp(a[1], b[1], m * 0.5);
        const e = smooth(clamp(u * 1.25 - hash01(i, F.k + 50) * 0.25, 0, 1));
        const bend = Math.sin(e * Math.PI) * (hash01(i, F.k + 9) - 0.5) * 2.2;
        const x = lerp(sx, o[0], e) + bend, y = lerp(sy, o[1], e * e);
        const al = (1 - e * 0.7) * 0.9;
        ctx.fillStyle = rgba(col, al);
        const r = Math.max(0.8, 0.035 * view.s);
        ctx.fillRect(X(x) - r / 2, Y(y) - r / 2, r, r);
      }
    }
    ctx.restore();

    if (t >= GRAB) {
      drawOrb(t, o, orbK);
      if (grabFlash > 0.01) {
        const x = X(o[0]), y = Y(o[1]), rr = VH * (0.35 + 0.5 * (1 - grabFlash));
        ctx.save(); ctx.globalCompositeOperation = 'lighter';
        const g = ctx.createRadialGradient(x, y, 0, x, y, rr);
        g.addColorStop(0, `rgba(255,244,215,${0.55 * grabFlash})`); g.addColorStop(0.3, `rgba(255,214,150,${0.18 * grabFlash})`); g.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH); ctx.restore();
      }
    }

    // vignette
    const vg = ctx.createRadialGradient(VW / 2, VH / 2, VH * 0.3, VW / 2, VH / 2, VH * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.5)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, VW, VH);

    // title
    const ta = smooth((t - 36.2) / 0.7) * (1 - smooth((t - 37.6) / 0.4));
    if (ta > 0.01) {
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.font = '700 26px Manrope'; ctx.letterSpacing = '16px';
      ctx.fillStyle = `rgba(250,250,252,${ta})`;
      ctx.fillText('ECHO', VW / 2 + 8, 210);
      ctx.letterSpacing = '0px';
    }
    // end fade
    const ef = smooth((t - 37.55) / 0.45);
    if (ef > 0) { ctx.fillStyle = `rgba(2,2,4,${ef})`; ctx.fillRect(0, 0, VW, VH); }
  }
  return { renderFrame };
}
