// Master timeline: film time ↔ simulation time (a smooth monotone time-warp),
// the beat grid, and the on-screen text cues.
//
// The physics runs in its own clock. The film plays it back through a warp: slow motion for the
// opening and the gold domino, faster playback for the scale shots. Every visual and audio event is
// converted from sim time to film time through this one function, so picture and sound share timestamps.

import { FPS, FRAMES, BPM } from './config.js';

// monotone cubic (Fritsch–Carlson) through anchor points [[t, s], ...]
export function makeWarp(anchors) {
  const n = anchors.length;
  const X = anchors.map(a => a[0]), Y = anchors.map(a => a[1]);
  const d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((Y[i + 1] - Y[i]) / (X[i + 1] - X[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], h = a * a + b * b;
    if (h > 9) { const tau = 3 / Math.sqrt(h); m[i] = tau * a * d[i]; m[i + 1] = tau * b * d[i]; }
  }
  function simAt(t) {
    if (t <= X[0]) return Y[0] + m[0] * (t - X[0]);
    if (t >= X[n - 1]) return Y[n - 1] + m[n - 1] * (t - X[n - 1]);
    let i = 0, hi = n - 1; while (hi - i > 1) { const mid = (i + hi) >> 1; if (X[mid] <= t) i = mid; else hi = mid; }
    const h = X[i + 1] - X[i], u = (t - X[i]) / h;
    const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
    return h00 * Y[i] + h10 * h * m[i] + h01 * Y[i + 1] + h11 * h * m[i + 1];
  }
  // inverse by bisection on the monotone function
  function filmAt(s) {
    let lo = X[0] - 100, hi = X[n - 1] + 100;
    for (let k = 0; k < 60; k++) { const mid = (lo + hi) / 2; if (simAt(mid) < s) lo = mid; else hi = mid; }
    return (lo + hi) / 2;
  }
  function rateAt(t) { return (simAt(t + 1e-3) - simAt(t - 1e-3)) / 2e-3; }
  return { simAt, filmAt, rateAt, anchors };
}

export const frameTime = f => f / FPS;
export const frameSimTimes = warp => { const a = new Float64Array(FRAMES); for (let f = 0; f < FRAMES; f++) a[f] = warp.simAt(f / FPS); return a; };

// beat grid
export const BEAT = 60 / BPM;
export const beatAt = t => t / BEAT;

// film-time cues (seconds)
export const CUE = {
  MOTE_DROP: 2.55,     // the white mote starts falling
  MOTE_HIT: 3.30,      // it touches domino #1 (sim t = 0)
  CLICK1: 4.05,        // #1 strikes #2
  SPLIT: 8.0,          // first split
  REVEAL: 12.0,        // pull back: the spiral
  RIM: 20.5,           // the wave reaches the rim (U-turns)
  BIG_PULL: 25.0,      // dramatic pullback
  GOLD_ARRIVE: 29.7,   // last wooden domino reaches the gold
  TREMBLE: 31.7,
  LEAN1: 32.4,
  LEAN2: 34.45,
  MOTE2_HIT: 35.55,    // the mote returns and tips the gold
  RELEASE: 36.6,       // trigger rail fires the annulus
  THUNK: 41.4,         // the rim lands
  TITLE: 41.9,         // "ONE FALL. EVERYTHING FALLS."
  FADE: 44.2           // fade to the loop frame
};

export const TEXTS = [
  { id: 'bigger', text: "IT'S GETTING BIGGER.", t0: 8.25, t1: 10.15 },
  { id: 'title', text: 'ONE FALL. EVERYTHING FALLS.', t0: CUE.TITLE, t1: 44.85 }
];
