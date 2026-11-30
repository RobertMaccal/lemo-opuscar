// Procedural sound: every impact sound is scheduled from the same event list the picture uses.
// Layers: wooden clicks (several timbres, round-robin), a pitched tine layer that follows the colours,
// a minimal original score (pads, analog pulse, bass, kick), ambience, the gold sequence, and the final THUNK.
// Pure DSP on Float32Arrays (Node), deterministic.

import { COLOR_NOTES, hash01, mulberry32, clamp, smooth, BPM } from './config.js';

export const SR = 48000;
const TAU = Math.PI * 2;
const mtof = m => 440 * Math.pow(2, (m - 69) / 12);

// ---------- primitives ----------
function biquad(type, f, q, sr = SR) {
  const w = TAU * f / sr, cs = Math.cos(w), sn = Math.sin(w), a = sn / (2 * q);
  let b0, b1, b2, a0, a1, a2;
  if (type === 'lp') { b0 = (1 - cs) / 2; b1 = 1 - cs; b2 = b0; a0 = 1 + a; a1 = -2 * cs; a2 = 1 - a; }
  else if (type === 'hp') { b0 = (1 + cs) / 2; b1 = -(1 + cs); b2 = b0; a0 = 1 + a; a1 = -2 * cs; a2 = 1 - a; }
  else { b0 = a; b1 = 0; b2 = -a; a0 = 1 + a; a1 = -2 * cs; a2 = 1 - a; } // band-pass (0 dB peak)
  const c = [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0];
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  return x => { const y = c[0] * x + c[1] * x1 + c[2] * x2 - c[3] * y1 - c[4] * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
}
// biquad low-pass whose cutoff can move without resetting its state
function lpVar(q) {
  let c = [1, 0, 0, 0, 0], x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  const f = x => { const y = c[0] * x + c[1] * x1 + c[2] * x2 - c[3] * y1 - c[4] * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
  f.set = fc => { const w = TAU * fc / SR, cs = Math.cos(w), a = Math.sin(w) / (2 * q), a0 = 1 + a; c = [(1 - cs) / 2 / a0, (1 - cs) / a0, (1 - cs) / 2 / a0, -2 * cs / a0, (1 - a) / a0]; };
  f.set(1000);
  return f;
}
function addMono(L, R, buf, at, gain, pan) {
  const i0 = Math.round(at * SR); const gl = gain * Math.cos((pan + 1) * Math.PI / 4), gr = gain * Math.sin((pan + 1) * Math.PI / 4);
  for (let k = 0; k < buf.length; k++) { const i = i0 + k; if (i < 0 || i >= L.length) continue; L[i] += buf[k] * gl; R[i] += buf[k] * gr; }
}

// ---------- foley bank ----------
// a wooden click: a sharp transient plus 3 damped resonant modes
function woodClick(rng, base, decay, bright) {
  const n = Math.round(SR * decay * 4);
  const out = new Float32Array(n);
  const modes = [[base, 1, decay], [base * (2.3 + rng() * 0.3), 0.55 * bright, decay * 0.6], [base * (4.1 + rng() * 0.6), 0.3 * bright, decay * 0.35]];
  const ph = modes.map(() => rng() * TAU);
  const hp = biquad('hp', 900, 0.7), bp = biquad('bp', base * 2.6, 1.2);
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    let s = 0;
    for (let m = 0; m < 3; m++) s += Math.sin(TAU * modes[m][0] * t + ph[m]) * modes[m][1] * Math.exp(-t / modes[m][2]);
    const nz = (rng() * 2 - 1) * Math.exp(-t / 0.0016);
    s = s * 0.55 + bp(hp(nz)) * 1.6 + nz * 0.25 * bright;
    out[k] = s * (1 - Math.exp(-t / 0.00025));
  }
  return norm(out, 0.9);
}
function metalTick(rng, base) {
  const n = Math.round(SR * 0.6); const out = new Float32Array(n);
  const ratios = [1, 2.76, 5.40, 8.93, 13.34];
  for (let k = 0; k < n; k++) {
    const t = k / SR; let s = 0;
    ratios.forEach((r, m) => { s += Math.sin(TAU * base * r * t + m) * Math.exp(-t / (0.22 / (1 + m * 0.6))) / (1 + m); });
    s += (rng() * 2 - 1) * Math.exp(-t / 0.002) * 0.4;
    out[k] = s;
  }
  return norm(out, 0.8);
}
function thunk(rng, f0, dur, noiseAmt) {
  const n = Math.round(SR * dur); const out = new Float32Array(n);
  const lp = biquad('lp', 700, 0.7);
  let ph = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    const f = f0 * (1 + 1.6 * Math.exp(-t / 0.018));
    ph += TAU * f / SR;
    const body = (Math.sin(ph) + 0.35 * Math.sin(2 * ph) + 0.12 * Math.sin(3 * ph)) * Math.exp(-t / (dur * 0.28));
    const nz = lp(rng() * 2 - 1) * Math.exp(-t / 0.03) * noiseAmt;
    out[k] = (body + nz) * (1 - Math.exp(-t / 0.0008));
  }
  return norm(out, 1);
}
function tine(f, dur = 0.5) {
  const n = Math.round(SR * dur); const out = new Float32Array(n);
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    out[k] = (Math.sin(TAU * f * t) + 0.18 * Math.sin(TAU * f * 3.01 * t) * Math.exp(-t / 0.05)) * Math.exp(-t / (dur * 0.3)) * (1 - Math.exp(-t / 0.002));
  }
  return out;
}
function creak(rng, dur) {
  const n = Math.round(SR * dur); const out = new Float32Array(n);
  const bp = biquad('bp', 520, 6), bp2 = biquad('bp', 1340, 9), lpc = biquad('lp', 1800, 0.7);
  let next = 0;
  for (let k = 0; k < n; k++) {
    const t = k / SR;
    let imp = 0;
    if (k >= next) { imp = 1; next = k + Math.round(SR * (0.004 + 0.007 * rng())); }
    const env = Math.sin(Math.PI * t / dur) ** 2;
    out[k] = lpc(bp(imp) * 2 + bp2(imp) * 1.2) * env;
  }
  return norm(out, 0.7);
}
function norm(b, p) { let m = 0; for (const v of b) m = Math.max(m, Math.abs(v)); if (m > 0) for (let i = 0; i < b.length; i++) b[i] *= p / m; return b; }

// ---------- reverb (stereo Schroeder: 4 combs + 2 allpasses per side) ----------
function reverb(inL, inR, size = 1, damp = 0.35, out = 0.3) {
  const N = inL.length, L = new Float32Array(N), R = new Float32Array(N);
  const combs = [1557, 1617, 1491, 1422, 1277, 1356], aps = [556, 441, 341];
  for (const [src, dst, spread] of [[inL, L, 0], [inR, R, 23]]) {
    const cs = combs.map(d => ({ buf: new Float32Array(Math.round((d + spread) * size * SR / 44100)), i: 0, f: 0 }));
    const as = aps.map(d => ({ buf: new Float32Array(Math.round((d + spread) * SR / 44100)), i: 0 }));
    const fb = 0.84;
    for (let n = 0; n < N; n++) {
      const x = (src[n]) * 0.015;
      let s = 0;
      for (const c of cs) { const y = c.buf[c.i]; c.f = y * (1 - damp) + c.f * damp; c.buf[c.i] = x + c.f * fb; c.i = (c.i + 1) % c.buf.length; s += y; }
      for (const a of as) { const y = a.buf[a.i]; const v = s + y * 0.5; a.buf[a.i] = v; a.i = (a.i + 1) % a.buf.length; s = y - v * 0.5; }
      dst[n] = s * out;
    }
  }
  return [L, R];
}

// ---------- the score ----------
const BEAT = 60 / BPM, BAR = BEAT * 4;
// chord per bar (MIDI notes), from 8 s
const CH = { Am: [57, 60, 64], F: [53, 57, 60], C: [48, 55, 60, 64], G: [55, 59, 62], Csus: [48, 55, 60, 62] };
function chordAt(t, T) {
  if (t < 8) return CH.Csus;
  if (t >= T.trigger - 0.05) return CH.C;
  const bar = Math.floor((t - 8) / BAR);
  return [CH.Am, CH.F, CH.C, CH.G][bar % 4];
}
function bassRootAt(t, T) {
  if (t >= T.trigger - 0.05) return 36;
  const bar = Math.floor((t - 8) / BAR);
  return [33, 29, 36, 31][bar % 4];
}

function score(L, R, T, dur) {
  const N = L.length, rng = mulberry32(77);
  // music level envelope (0..1): builds, drops out for the gold, returns for the release
  const lvl = t => {
    const build = 0.35 + 0.65 * smooth((t - 8) / 20);
    const drop = 1 - smooth((t - 28.9) / 0.9);
    const back = smooth((t - (T.trigger - 0.25)) / 0.5) * (1 - smooth((t - (T.rim + 0.2)) / 3.2));
    return Math.max(build * drop, back * 1.15);
  };
  // pads: detuned saws through a slowly breathing low-pass
  {
    const phs = new Float64Array(24).map(() => rng());
    let cut = 600; const lpA = lpVar(0.6), lpB = lpVar(0.6);
    for (let n = 0; n < N; n++) {
      const t = n / SR;
      if (n % 64 === 0) {
        const open = t < 29 ? 500 + 1500 * smooth((t - 4) / 24) : 900 + 2600 * smooth((t - T.trigger) / 2);
        cut = open * (1 + 0.15 * Math.sin(t * 0.7));
        lpA.set(cut); lpB.set(cut * 1.05);
      }
      const ch = chordAt(t, T);
      let sl = 0, sr = 0;
      ch.forEach((m, k) => {
        for (let d = 0; d < 2; d++) {
          const idx = k * 2 + d, f = mtof(m + 12 * (k === 0 && m < 50 ? 1 : 0)) * (1 + (d ? 0.0045 : -0.0045));
          phs[idx] = (phs[idx] + f / SR) % 1;
          const v = 2 * phs[idx] - 1;
          if (d) sr += v; else sl += v;
        }
      });
      const amp = 0.022 * (0.25 + 0.75 * smooth(t / 3)) * lvl(t) * (t > 29 && t < T.trigger - 0.3 ? 0 : 1) + 0.02 * smooth((t - 0.2) / 3) * (1 - smooth((t - 6) / 4));
      L[n] += lpA(sl) * amp; R[n] += lpB(sr) * amp;
    }
  }
  // analog pulse: 8ths from 5 s, 16ths from 12 s, arpeggiating the chord, filter opening
  {
    for (let t0 = 5; t0 < dur; ) {
      const step = t0 < 12 ? BEAT / 2 : BEAT / 4;
      const inGold = t0 > 29.0 && t0 < T.trigger - 0.02;
      const after = t0 > T.rim + 1.6;
      if (!inGold && !after) {
        const ch = chordAt(t0, T), k = Math.round((t0 - 5) / step);
        const m = ch[(k * (t0 < 12 ? 1 : 3)) % ch.length] + 12 + (k % 8 === 7 ? 12 : 0);
        const f = mtof(m), n = Math.round(SR * step * 0.9);
        const cut = 700 + 2400 * smooth((t0 - 6) / 22) + (t0 > T.trigger ? 2000 : 0);
        const lp = biquad('lp', cut, 2.2);
        const buf = new Float32Array(n); let ph = rng();
        for (let q = 0; q < n; q++) { ph = (ph + f / SR) % 1; const sq = ph < 0.5 ? 1 : -1; buf[q] = lp(sq * 0.6 + (2 * ph - 1) * 0.4) * Math.exp(-q / SR / (step * 0.35)) * (1 - Math.exp(-q / SR / 0.003)); }
        const g = 0.03 * lvl(t0) * (t0 < 8 ? smooth((t0 - 5) / 3) : 1);
        addMono(L, R, buf, t0, g, Math.sin(k * 1.3) * 0.35);
      }
      t0 += step;
    }
  }
  // bass: from 8 s, root per bar, sine + harmonics, side-chained by the kick
  {
    let ph = 0;
    for (let n = Math.round(8 * SR); n < N; n++) {
      const t = n / SR;
      const inGold = t > 29.0 && t < T.trigger - 0.05;
      if (inGold || t > T.rim + 2.5) { ph = 0; continue; }
      const f = mtof(bassRootAt(t, T));
      ph += TAU * f / SR;
      const bt = ((t - 8) % BEAT) / BEAT;
      const duck = t > 20 ? 0.55 + 0.45 * smooth(bt * 3) : 1;
      const s = Math.sin(ph) + 0.4 * Math.sin(2 * ph) + 0.18 * Math.sin(3 * ph);
      const g = 0.075 * lvl(t) * smooth((t - 8) / 0.5) * duck;
      L[n] += s * g; R[n] += s * g;
    }
  }
  // kick on the beat from 20 s; hats from 24 s; back for the release
  {
    const kick = thunk(mulberry32(5), 46, 0.45, 0.15), hat = new Float32Array(Math.round(SR * 0.05));
    const hp = biquad('hp', 7000, 0.7), r2 = mulberry32(9);
    for (let q = 0; q < hat.length; q++) hat[q] = hp(r2() * 2 - 1) * Math.exp(-q / SR / 0.012);
    for (let b = 0; b * BEAT < dur; b++) {
      const t = b * BEAT;
      const on = (t >= 20 && t < 29) || (t >= T.trigger && t < T.rim - 0.05);
      if (on) addMono(L, R, kick, t, 0.16 * lvl(t), 0);
      if ((t >= 24 && t < 29) || (t >= T.trigger + 1 && t < T.rim - 0.3)) addMono(L, R, hat, t + BEAT / 2, 0.035, 0.3);
    }
  }
}

// ---------- assemble ----------
export function renderAudio({ ev, field, meta, view }) {
  const dur = 45;
  const N = Math.round(dur * SR);
  const L = new Float32Array(N), R = new Float32Array(N);           // dry foley
  const ML = new Float32Array(N), MR = new Float32Array(N);         // music
  const SL = new Float32Array(N), SR_ = new Float32Array(N);        // reverb send
  const T = meta.times;
  const rng = mulberry32(2024);
  // click bank: light clicks, deeper knocks, sharp double clicks
  const light = Array.from({ length: 18 }, (_, k) => woodClick(rng, 1500 + 1300 * rng(), 0.010 + 0.006 * rng(), 0.6 + 0.5 * rng()));
  const deep = Array.from({ length: 8 }, (_, k) => woodClick(rng, 700 + 350 * rng(), 0.02 + 0.01 * rng(), 0.5));
  const dbl = light.slice(0, 4).map(c => { const o = new Float32Array(c.length + Math.round(SR * 0.009)); o.set(c); for (let i = 0; i < c.length; i++) o[i + Math.round(SR * 0.009)] += c[i] * 0.55; return o; });
  const tickM = metalTick(rng, 1320), tickG = metalTick(rng, 980);
  const goldThunk = thunk(rng, 38, 1.6, 0.6), rimThunk = thunk(rng, 33, 2.6, 0.9), release = thunk(rng, 52, 1.1, 0.5);
  // pan from the event's screen position
  const panOf = (i, t) => { const f = Math.max(0, Math.min(1349, Math.round(t * 30))); const v = view(f); return clamp((v.X(field.x[i], field.y[i]) / 540) * 2 - 1, -0.85, 0.85); };

  // impacts: dense moments are thinned per 6 ms bin with energy-preserving gain
  const BIN = 0.006, CAP = 5;
  const bins = new Map();
  for (let e = 0; e < ev.t.length; e++) {
    const k = ev.k[e]; if (k === 3) continue;
    const b = Math.floor(ev.t[e] / BIN); if (!bins.has(b)) bins.set(b, []); bins.get(b).push(e);
  }
  // density envelope (events per second, smoothed) to shape the cascade's level
  for (const [b, list] of bins) {
    const n = list.length, use = Math.min(CAP, n);
    for (let u = 0; u < use; u++) {
      const e = list[Math.floor(u * n / use)];
      const t = ev.t[e] + (u ? hash01(e, 5) * BIN : 0);
      const i = ev.i[e], z = field.zone[i];
      if (z === 3) continue; // the gold has its own sounds
      const vel = clamp(Math.abs(ev.v[e]) / 7, 0.25, 1.3);
      const dense = Math.sqrt(n / use);
      // level: single impacts are loud and individual; the cascade grows like a swell, never a wall
      const g = (t < 12 ? 0.42 : 0.17) * vel * Math.min(2.4, dense) / Math.sqrt(use) * (t > 29 && t < 36.6 ? 0.25 : 1);
      const h = hash01(e, 9);
      const isLand = ev.k[e] === 2;
      const buf = isLand ? deep[Math.floor(h * deep.length)] : (h < 0.12 ? dbl[Math.floor(h * 33) % dbl.length] : light[Math.floor(h * light.length)]);
      const pan = n > 40 ? (h * 2 - 1) * 0.7 : panOf(i, t);
      addMono(L, R, buf, t, g * (isLand ? 0.8 : 1) * (0.8 + 0.4 * hash01(e, 21)), pan);
      addMono(SL, SR_, buf, t, g * 0.25, pan);
    }
  }
  // pitched layer: each colour has a note; close-up impacts ring their own note, the cascade is quantised to 16ths
  {
    const step = BEAT / 4;
    for (let s = 3.5; s < dur; s += step) {
      const a = lowerBound(ev.t, s), b = lowerBound(ev.t, s + step);
      if (b <= a) continue;
      if (s > 29 && s < 37) continue;
      const e = a + Math.floor((b - a) / 2);
      const i = ev.i[e]; if (field.zone[i] === 3) continue;
      const ci = Math.min(8, Math.round(field.colU[i]));
      const close = s < 9.5;
      const notes = [COLOR_NOTES[ci], COLOR_NOTES[Math.max(0, ci - 1)], COLOR_NOTES[ci] - 12, COLOR_NOTES[Math.min(8, ci + 1)]];
      const k = Math.round(s / step);
      const m = close ? COLOR_NOTES[ci] : notes[[0, 2, 1, 0, 3, 0, 2, 1][k % 8]];
      const cnt = b - a;
      const g = close ? 0.05 : 0.022 + 0.012 * Math.min(1, Math.log10(1 + cnt) / 3);
      const tt = close ? ev.t[a] : s; // close: exactly on the impact; cascade: on the grid
      const buf = tine(mtof(m), close ? 0.7 : 0.35);
      addMono(ML, MR, buf, tt, g, close ? panOf(i, tt) : Math.sin(k) * 0.4);
      addMono(SL, SR_, buf, tt, g * 0.6, 0);
    }
  }
  // the cascade is darkened as it thickens, so it swells like rain on wood instead of hissing
  {
    const dens = new Float32Array(Math.ceil(dur * 100) + 1);
    for (let e = 0; e < ev.t.length; e++) { const k = Math.floor(ev.t[e] * 100); if (k >= 0 && k < dens.length) dens[k] += 100; }
    let sm = 0; const env = new Float32Array(dens.length);
    for (let k = 0; k < dens.length; k++) { sm += (dens[k] - sm) * 0.06; env[k] = sm; }
    const fl = lpVar(0.7), fr = lpVar(0.7);
    for (let n = 0; n < N; n++) {
      if (n % 48 === 0) { const d = env[Math.min(env.length - 1, Math.floor(n / SR * 100))]; const fc = 14000 / (1 + Math.pow(d / 1500, 0.6)); fl.set(Math.max(2800, fc)); fr.set(Math.max(2800, fc)); }
      L[n] = fl(L[n]); R[n] = fr(R[n]);
    }
  }
  // the motes, the gold sequence, the release, the rim
  addMono(L, R, tickM, 3.30, 0.10, 0); addMono(SL, SR_, tickM, 3.30, 0.06, 0);
  for (const gs of meta.goldScript) { const c = creak(mulberry32(Math.round(gs.film * 100)), 0.22 + gs.dw * 0.4); addMono(L, R, c, gs.film - 0.04, 0.035 + Math.min(0.08, gs.dw * 0.05), 0.1); }
  addMono(L, R, tickG, 29.72, 0.16, -0.1); addMono(SL, SR_, tickG, 29.72, 0.12, 0);            // wood meets metal
  addMono(L, R, tickM, 35.55, 0.12, 0); addMono(SL, SR_, tickM, 35.55, 0.1, 0);                 // the mote
  addMono(L, R, goldThunk, T.goldLands, 0.75, 0); addMono(SL, SR_, goldThunk, T.goldLands, 0.5, 0);
  addMono(L, R, tickG, T.goldLands, 0.3, 0);
  addMono(L, R, release, T.trigger, 0.6, 0); addMono(SL, SR_, release, T.trigger, 0.4, 0);
  addMono(L, R, rimThunk, T.rim, 0.95, 0); addMono(SL, SR_, rimThunk, T.rim, 0.7, 0);
  // riser into the release
  {
    const t0 = T.goldLands, t1 = T.trigger, n = Math.round((t1 - t0 + 0.05) * SR), r2 = mulberry32(41);
    let ph = 0;
    for (let q = 0; q < n; q++) {
      const u = q / n, f = 220 * Math.pow(4, u); ph += TAU * f / SR;
      const s = (Math.sin(ph) * 0.4 + (r2() * 2 - 1) * 0.3) * u * u * 0.07;
      const i = Math.round(t0 * SR) + q; if (i < N) { ML[i] += s; MR[i] += s; }
    }
  }
  // ambience: very faint dark room air, gone during the gold silence
  {
    const lp = biquad('lp', 300, 0.5), lp2 = biquad('lp', 300, 0.5), r2 = mulberry32(3);
    for (let n = 0; n < N; n++) { const t = n / SR; const a = 0.006 * smooth(t / 2) * (1 - 0.7 * smooth((t - 29) / 1) * (1 - smooth((t - 36.5) / 1))); L[n] += lp(r2() * 2 - 1) * a; R[n] += lp2(r2() * 2 - 1) * a; }
  }
  score(ML, MR, T, dur);
  // reverb on the send + music
  for (let n = 0; n < N; n++) { SL[n] += ML[n] * 0.5; SR_[n] += MR[n] * 0.5; }
  const [RL, RR] = reverb(SL, SR_, 1.15, 0.3, 1.0);
  const outL = new Float32Array(N), outR = new Float32Array(N);
  for (let n = 0; n < N; n++) { outL[n] = L[n] + ML[n] + RL[n]; outR[n] = R[n] + MR[n] + RR[n]; }
  // gentle bus compression (peak follower) + soft limiter
  let env = 0;
  for (let n = 0; n < N; n++) {
    const a = Math.max(Math.abs(outL[n]), Math.abs(outR[n]));
    env = a > env ? env + (a - env) * 0.02 : env * 0.99993;
    const g = env > 0.5 ? Math.pow(0.5 / env, 0.45) : 1;
    outL[n] = Math.tanh(outL[n] * g * 1.1) / 1.1; outR[n] = Math.tanh(outR[n] * g * 1.1) / 1.1;
  }
  // fade the very end to silence
  for (let n = Math.round(44.4 * SR); n < N; n++) { const k = 1 - (n / SR - 44.4) / 0.6; outL[n] *= k; outR[n] *= k; }
  return [outL, outR];
}

function lowerBound(arr, v) { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (arr[m] < v) lo = m + 1; else hi = m; } return lo; }

export function wav(L, R) {
  const N = L.length, buf = Buffer.alloc(44 + N * 4);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12);
  buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(N * 4, 40);
  for (let n = 0; n < N; n++) { buf.writeInt16LE(Math.round(clamp(L[n], -1, 1) * 32767), 44 + n * 4); buf.writeInt16LE(Math.round(clamp(R[n], -1, 1) * 32767), 46 + n * 4); }
  return buf;
}
