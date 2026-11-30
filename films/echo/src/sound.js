// ECHO soundtrack: every sound is placed from the choreography's event list.
// The music is a loop pedal: each new echo adds one layer. Each landing is a chord with one note per figure,
// strummed up the tower. 96 BPM, one bar per phrase, E minor: Em – C – G – D.
import { BPM, BEAT, BAR, TR, NPH, GRAB, DESC0, LAND, DUR, clamp, smooth, mulberry32 } from './config.js';
import { events } from './choreo.js';

export const SR = 48000;
const TAU = Math.PI * 2, N = Math.round(DUR * SR);
const mtof = m => 440 * Math.pow(2, (m - 69) / 12);

function lpVar(q) {
  let c = [1, 0, 0, 0, 0], x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  const f = x => { const y = c[0] * x + c[1] * x1 + c[2] * x2 - c[3] * y1 - c[4] * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; return y; };
  f.set = (fc, type = 'lp') => {
    const w = TAU * Math.min(fc, SR * 0.45) / SR, cs = Math.cos(w), a = Math.sin(w) / (2 * q), a0 = 1 + a;
    if (type === 'lp') c = [(1 - cs) / 2 / a0, (1 - cs) / a0, (1 - cs) / 2 / a0, -2 * cs / a0, (1 - a) / a0];
    else if (type === 'hp') c = [(1 + cs) / 2 / a0, -(1 + cs) / a0, (1 + cs) / 2 / a0, -2 * cs / a0, (1 - a) / a0];
    else c = [a / a0, 0, -a / a0, -2 * cs / a0, (1 - a) / a0];
  };
  f.set(1000); return f;
}
const filt = (type, fc, q = 0.7) => { const f = lpVar(q); f.set(fc, type); return f; };
function add(L, R, buf, at, g, pan = 0) {
  const i0 = Math.round(at * SR), gl = g * Math.cos((pan + 1) * Math.PI / 4), gr = g * Math.sin((pan + 1) * Math.PI / 4);
  for (let k = 0; k < buf.length; k++) { const i = i0 + k; if (i >= 0 && i < L.length) { L[i] += buf[k] * gl; R[i] += buf[k] * gr; } }
}
const norm = (b, p = 1) => { let m = 0; for (const v of b) m = Math.max(m, Math.abs(v)); if (m) for (let i = 0; i < b.length; i++) b[i] *= p / m; return b; };
const gen = (dur, fn) => { const n = Math.round(dur * SR), o = new Float32Array(n); for (let k = 0; k < n; k++) o[k] = fn(k / SR, k); return o; };

// ---------- instruments ----------
const rng = mulberry32(96);
const mallet = (m, dur = 1.6) => { const f = mtof(m); return gen(dur, t => (Math.sin(TAU * f * t) + 0.25 * Math.sin(TAU * f * 3.98 * t) * Math.exp(-t / 0.04) + 0.1 * Math.sin(TAU * f * 2 * t)) * Math.exp(-t / (dur * 0.32)) * (1 - Math.exp(-t / 0.0015))); };
const bell = (m, dur = 2.4) => { const f = mtof(m); return gen(dur, t => (Math.sin(TAU * f * t) + 0.5 * Math.sin(TAU * f * 2.756 * t) * Math.exp(-t / 0.5) + 0.25 * Math.sin(TAU * f * 5.404 * t) * Math.exp(-t / 0.2)) * Math.exp(-t / (dur * 0.35)) * (1 - Math.exp(-t / 0.002))); };
function pluck(m, dur = 0.9, bright = 0.5) { // Karplus–Strong
  const f = mtof(m), n = Math.round(dur * SR), P = Math.max(2, Math.round(SR / f)), buf = new Float32Array(P), o = new Float32Array(n);
  for (let i = 0; i < P; i++) buf[i] = rng() * 2 - 1;
  let idx = 0, prev = 0;
  for (let k = 0; k < n; k++) { const v = buf[idx]; const nv = (v * (0.5 + bright * 0.5) + prev * (0.5 - bright * 0.5)) * 0.996; prev = v; buf[idx] = nv; idx = (idx + 1) % P; o[k] = v * (1 - Math.exp(-k / SR / 0.002)); }
  return norm(o, 0.8);
}
const thud = (f0 = 70, dur = 0.5) => { let ph = 0; const lp = filt('lp', 600); return norm(gen(dur, t => { ph += TAU * f0 * (1 + 1.2 * Math.exp(-t / 0.02)) / SR; return Math.sin(ph) * Math.exp(-t / (dur * 0.25)) + lp(rng() * 2 - 1) * Math.exp(-t / 0.012) * 0.5; })); };
function whoosh(dur, f0, f1, q = 1.2) { const bp = lpVar(q); return norm(gen(dur, (t, k) => { if (k % 32 === 0) bp.set(f0 * Math.pow(f1 / f0, t / dur), 'bp'); return bp(rng() * 2 - 1) * Math.sin(Math.PI * t / dur) ** 2; })); }
const ping = m => { const f = mtof(m); return gen(1.8, t => (Math.sin(TAU * f * t) + 0.35 * Math.sin(TAU * f * 2.01 * t) + 0.2 * Math.sin(TAU * f * 3.47 * t) * Math.exp(-t / 0.15)) * Math.exp(-t / 0.55) * (1 - Math.exp(-t / 0.001))); };
const swellRev = (dur, m) => { const f = mtof(m); const hp = filt('hp', 2500); return gen(dur, t => { const u = t / dur; return (Math.sin(TAU * f * t) * 0.8 + hp(rng() * 2 - 1) * 0.12) * u * u * u; }); };
const kick = thud(52, 0.42);
const hat = (() => { const hp = filt('hp', 7500); return gen(0.06, t => hp(rng() * 2 - 1) * Math.exp(-t / 0.014)); })();

function reverb(inL, inR, size = 1.2, damp = 0.3) {
  const L = new Float32Array(N), R = new Float32Array(N);
  const combs = [1557, 1617, 1491, 1422, 1277, 1356], aps = [556, 441, 341];
  for (const [src, dst, spread] of [[inL, L, 0], [inR, R, 23]]) {
    const cs = combs.map(d => ({ b: new Float32Array(Math.round((d + spread) * size * SR / 44100)), i: 0, f: 0 }));
    const as = aps.map(d => ({ b: new Float32Array(Math.round((d + spread) * SR / 44100)), i: 0 }));
    for (let n = 0; n < N; n++) {
      const x = src[n] * 0.015; let s = 0;
      for (const c of cs) { const y = c.b[c.i]; c.f = y * (1 - damp) + c.f * damp; c.b[c.i] = x + c.f * 0.86; c.i = (c.i + 1) % c.b.length; s += y; }
      for (const a of as) { const y = a.b[a.i], v = s + y * 0.5; a.b[a.i] = v; a.i = (a.i + 1) % a.b.length; s = y - v * 0.5; }
      dst[n] = s;
    }
  }
  return [L, R];
}

// ---------- harmony ----------
const CH = [[52, 55, 59], [48, 52, 55], [55, 59, 62], [50, 54, 57]]; // Em C G D
const barOf = t => Math.floor((t - TR) / BAR);
const chordAt = t => t < TR ? [52, 59, 64] : t >= GRAB ? [55, 59, 62, 66, 69] : CH[((barOf(t) % 4) + 4) % 4];
const rootAt = t => [40, 36, 43, 38][((barOf(t) % 4) + 4) % 4];
const layer = t => (t < TR ? -1 : Math.min(NPH - 1, barOf(t)));   // number of echoes in the tower
const tones = (ch, n) => { const out = []; for (let i = 0; out.length < n; i++) out.push(ch[i % ch.length] + 12 * Math.floor(i / ch.length)); return out; };

export function renderAudio() {
  const L = new Float32Array(N), R = new Float32Array(N), ML = new Float32Array(N), MR = new Float32Array(N), SL = new Float32Array(N), SR_ = new Float32Array(N);
  const music = (b, at, g, pan = 0, wet = 0.5) => { add(ML, MR, b, at, g, pan); add(SL, SR_, b, at, g * wet, pan); };
  const fx = (b, at, g, pan = 0, wet = 0.3) => { add(L, R, b, at, g, pan); add(SL, SR_, b, at, g * wet, pan); };

  // ----- events: foley and the landing chords -----
  for (const e of events()) {
    if (e.type === 'takeoff') fx(whoosh(0.55, 300, 2400), e.t - 0.08, 0.05 + 0.025 * Math.sqrt(e.n), 0, 0.2);
    if (e.type === 'land') {
      fx(thud(e.solo ? 64 : 58 + e.n, 0.55), e.t, e.solo ? 0.35 : 0.22 + 0.04 * Math.sqrt(e.n), 0, 0.15);
      if (!e.solo) {
        // one note per figure, strummed up the tower; the chord grows with every echo
        const ts = tones(chordAt(e.t + 0.01), e.n + 1).map(m => m + 12);
        ts.forEach((m, i) => music(mallet(m, 1.8), e.t + i * 0.012, 0.055 / Math.sqrt(1 + i * 0.15), (i % 2 ? 1 : -1) * 0.12 * i / ts.length, 0.6));
      }
    }
    if (e.type === 'birth') {
      fx(swellRev(0.35, 88), e.t - 0.35, 0.05, 0, 0.6);
      fx(ping(88 + [0, 2, 4, 7, 9, 12, 14, 16, 19][(e.k - 1) % 9] - 12), e.t, 0.09, 0, 0.8);
    }
    if (e.type === 'absorb') fx(bell([95, 93, 91, 88, 86, 83, 81, 79, 76][NPH - 1 - e.k], 2.0), e.t, 0.07, (e.k % 2 ? 0.3 : -0.3), 1.0);
    if (e.type === 'touchdown') fx(thud(56, 0.8), e.t, 0.3, 0, 0.3);
  }
  // prologue: the lonely jump and the light's shimmer
  fx(whoosh(0.7, 250, 2600), 2.9, 0.09, 0, 0.3);
  // grab: bloom, boom, shimmer
  fx(thud(38, 2.2), GRAB, 0.6, 0, 0.6);
  { const hp = filt('hp', 5000); fx(gen(3.5, t => hp(rng() * 2 - 1) * Math.exp(-t / 0.55) * (1 - Math.exp(-t / 0.01))), GRAB, 0.028, 0, 0.6); }
  tones([55, 59, 62, 66, 69], 9).forEach((m, i) => music(bell(m + 12, 4.5), GRAB + i * 0.025, 0.05, (i % 2 ? 0.4 : -0.4), 1.0));
  // descent wind
  fx(whoosh(LAND - DESC0 + 0.3, 1800, 350, 0.8), DESC0, 0.09, 0, 0.4);
  // riser into the grab
  { const bp = lpVar(1.5); const t0 = GRAB - 2.4; fx(gen(2.4, (t, k) => { if (k % 32 === 0) bp.set(400 * Math.pow(12, t / 2.4), 'bp'); return bp(rng() * 2 - 1) * (t / 2.4) ** 2; }), t0, 0.07, 0, 0.5); }

  // ----- the loop pedal: layers enter one per echo -----
  // pad (always), from a drone in the prologue to the chords
  {
    const ph = new Float64Array(16), fl = lpVar(0.6), fr = lpVar(0.6);
    for (let n = 0; n < N; n++) {
      const t = n / SR;
      if (n % 64 === 0) { const ly = layer(t); const cut = t < GRAB ? 500 + 220 * Math.max(0, ly) : 2600 * Math.exp(-(t - GRAB) / 4) + 700; fl.set(cut); fr.set(cut * 1.04); }
      const ch = chordAt(t); let sl = 0, sr = 0;
      ch.forEach((m, i) => { for (let d = 0; d < 2; d++) { const id = i * 2 + d; ph[id] = (ph[id] + mtof(m) * (1 + (d ? 0.004 : -0.004)) / SR) % 1; const v = 2 * ph[id] - 1; if (d) sr += v; else sl += v; } });
      const end = t > LAND ? 1 - smooth((t - LAND - 0.5) / 2.0) * 0.6 : 1;
      const a = 0.02 * smooth((t - 0.3) / 2.5) * end * (t > GRAB ? 1.3 : 1);
      ML[n] += fl(sl) * a; MR[n] += fr(sr) * a;
    }
  }
  // grid layers
  const step16 = BEAT / 4;
  for (let s = 0; TR + s * step16 < GRAB - 0.02; s++) {
    const t = TR + s * step16, ly = layer(t), beat = s % 4 === 0, b = Math.floor(s / 4);
    const ch = chordAt(t);
    if (beat && b % 4 === 0) music(thud(45, 0.6), t, 0.06, 0, 0.1);                                   // heartbeat sub on the bar
    if (ly >= 1 && (ly >= 6 || s % 2 === 0)) { const m = tones(ch, 6)[[0, 2, 4, 1, 3, 5, 2, 4][s % 8]] + 12; music(pluck(m, 0.9, 0.55), t, 0.07, (s % 4 - 1.5) * 0.25, 0.4); }
    if (ly >= 2 && beat && (ly >= 8 || b % 2 === 0)) music(kick, t, 0.22, 0, 0.05);
    if (ly >= 4 && s % 4 === 2) music(hat, t, 0.05, 0.25, 0.1);
    if (ly >= 5 && beat && b % 2 === 0) { const mel = [76, 79, 83, 81, 79, 76, 74, 71]; music(bell(mel[(b / 2) % 8] + (ly >= 8 ? 12 : 0), 1.8), t, 0.045, -0.2, 0.9); }
  }
  // bass (from the 4th echo), strings (from the 7th)
  {
    let ph = 0; const sph = new Float64Array(8); const sf = lpVar(0.7); sf.set(1800);
    for (let n = Math.round(TR * SR); n < Math.round(GRAB * SR); n++) {
      const t = n / SR, ly = layer(t);
      if (ly >= 3) { ph += TAU * mtof(rootAt(t)) / SR; const bt = ((t - TR) % BEAT) / BEAT; const g = 0.06 * (ly >= 8 ? 0.6 + 0.4 * smooth(bt * 3) : 1) * smooth((t - (TR + 3 * BAR)) / 0.4); const v = Math.sin(ph) + 0.35 * Math.sin(2 * ph) + 0.15 * Math.sin(3 * ph); ML[n] += v * g; MR[n] += v * g; }
      if (ly >= 7) { const ch = chordAt(t); let v = 0; ch.forEach((m, i) => { sph[i] = (sph[i] + mtof(m + 12) * (1 + 0.003 * Math.sin(t * 5 + i)) / SR) % 1; v += 2 * sph[i] - 1; }); const g = 0.016 * smooth((t - (TR + 7 * BAR)) / 3); const s = sf(v) * g; ML[n] += s; MR[n] += s; SL[n] += s; SR_[n] += s; }
    }
  }
  // final chord: E major add9 rising out of the landing
  [40, 52, 56, 59, 66, 68].forEach((m, i) => music(bell(m + (i ? 12 : 0), 5), LAND + 0.05 + i * 0.03, i ? 0.04 : 0.06, (i % 2 ? 0.3 : -0.3), 1.0));
  // light hum in the prologue
  { const f = mtof(88); for (let n = 0; n < Math.round(6 * SR); n++) { const t = n / SR; const v = Math.sin(TAU * f * t + 0.3 * Math.sin(TAU * 5 * t)) * 0.006 * smooth(t / 1.5) * (1 - smooth((t - 4) / 2)); L[n] += v; R[n] += v; } }

  for (let n = 0; n < N; n++) { SL[n] += ML[n] * 0.4; SR_[n] += MR[n] * 0.4; }
  const [RL, RR] = reverb(SL, SR_);
  const oL = new Float32Array(N), oR = new Float32Array(N);
  let env = 0;
  for (let n = 0; n < N; n++) {
    let l = L[n] + ML[n] + RL[n], r = R[n] + MR[n] + RR[n];
    const a = Math.max(Math.abs(l), Math.abs(r)); env = a > env ? env + (a - env) * 0.02 : env * 0.99993;
    const g = env > 0.45 ? Math.pow(0.45 / env, 0.45) : 1;
    oL[n] = Math.tanh(l * g * 1.1) / 1.1; oR[n] = Math.tanh(r * g * 1.1) / 1.1;
  }
  for (let n = Math.round((DUR - 0.6) * SR); n < N; n++) { const k = (N - n) / (0.6 * SR); oL[n] *= k; oR[n] *= k; }
  return [oL, oR];
}
