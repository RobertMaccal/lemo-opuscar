// Geometry helpers for laying out domino lines, and the field builder that records
// dominoes and the "i strikes j" contact graph used by the physics.

import { DOM, hash01 } from './config.js';

// ---------- polylines ----------
export class Path {
  constructor(pts) {
    // drop duplicate points
    const p = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const q = p[p.length - 1];
      if (Math.hypot(pts[i][0] - q[0], pts[i][1] - q[1]) > 1e-6) p.push(pts[i]);
    }
    this.p = p;
    this.s = new Float64Array(p.length);
    for (let i = 1; i < p.length; i++) this.s[i] = this.s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    this.len = this.s[p.length - 1];
  }
  at(s) {
    const { p } = this, S = this.s;
    if (s <= 0) { const t = dirOf(p[0], p[1]); return { x: p[0][0] + t[0] * s, y: p[0][1] + t[1] * s, tx: t[0], ty: t[1] }; }
    if (s >= this.len) { const n = p.length; const t = dirOf(p[n - 2], p[n - 1]); const e = s - this.len; return { x: p[n - 1][0] + t[0] * e, y: p[n - 1][1] + t[1] * e, tx: t[0], ty: t[1] }; }
    let lo = 0, hi = p.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (S[m] <= s) lo = m; else hi = m; }
    const f = (s - S[lo]) / (S[hi] - S[lo]);
    const t = dirOf(p[lo], p[hi]);
    return { x: p[lo][0] + (p[hi][0] - p[lo][0]) * f, y: p[lo][1] + (p[hi][1] - p[lo][1]) * f, tx: t[0], ty: t[1] };
  }
  start() { return this.at(0); }
  end() { return this.at(this.len); }
}
function dirOf(a, b) { const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l]; }

// cubic Bézier from P0 heading d0 to P1 heading d1, as points
export function bezier(P0, d0, P1, d1, k = 0.38, step = 0.12) {
  const L = Math.hypot(P1[0] - P0[0], P1[1] - P0[1]);
  const h = L * k;
  const A = P0, B = [P0[0] + d0[0] * h, P0[1] + d0[1] * h], C = [P1[0] - d1[0] * h, P1[1] - d1[1] * h], D = P1;
  const n = Math.max(4, Math.ceil(L / step));
  const out = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, u = 1 - t;
    out.push([
      u * u * u * A[0] + 3 * u * u * t * B[0] + 3 * u * t * t * C[0] + t * t * t * D[0],
      u * u * u * A[1] + 3 * u * u * t * B[1] + 3 * u * t * t * C[1] + t * t * t * D[1]
    ]);
  }
  return out;
}

// circular arc around (cx, cy) from angle a0 to a1 at radius r
export function arc(cx, cy, r, a0, a1, step = 0.12) {
  const n = Math.max(2, Math.ceil(Math.abs(a1 - a0) * r / step));
  const out = [];
  for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; out.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); }
  return out;
}

// ---------- field builder ----------
export class FieldBuilder {
  constructor() {
    this.x = []; this.y = []; this.yaw = []; this.zone = []; this.line = []; this.rad = [];
    this.edges = []; // [i, j]
    this.lineCount = 0;
    this.seed = 1;
  }
  add(x, y, yaw, zone) {
    const i = this.x.length;
    this.x.push(x); this.y.push(y); this.yaw.push(yaw); this.zone.push(zone); this.line.push(this.lineCount);
    this.rad.push(Math.hypot(x, y));
    return i;
  }
  edge(i, j) { this.edges.push([i, j]); }

  // Place dominoes along a path at the nominal spacing (with seeded jitter).
  // opts.s0: arc length of the first domino; opts.sEnd: stop before this arc length
  // opts.prev: index (or array of indices) of domino(es) that strike the first one
  // opts.lateral: sideways offset of the whole line (for side-by-side split children)
  placeLine(path, zone, opts = {}) {
    const s0 = opts.s0 ?? 0, sEnd = opts.sEnd ?? path.len;
    const lat = opts.lateral ?? 0;
    let sp = opts.spacing ?? DOM.D;
    if (opts.exact) sp = (sEnd - s0) / Math.max(1, Math.round((sEnd - s0) / sp));
    const idx = [];
    const lineId = this.lineCount++;
    let s = s0, k = 0;
    while (s <= sEnd + 1e-9) {
      const q = path.at(s);
      const x = q.x - q.ty * lat, y = q.y + q.tx * lat;
      const i = this.add(x, y, Math.atan2(q.ty, q.tx), zone);
      idx.push(i);
      k++;
      const j = opts.exact ? 0 : (hash01(this.x.length, 7 + lineId % 97) - 0.5) * 2 * DOM.JITTER;
      s += sp * (1 + j);
      if (opts.maxCount && idx.length >= opts.maxCount) break;
    }
    for (let a = 1; a < idx.length; a++) this.edge(idx[a - 1], idx[a]);
    if (opts.prev != null && idx.length) {
      const pv = Array.isArray(opts.prev) ? opts.prev : [opts.prev];
      for (const p of pv) this.edge(p, idx[0]);
    }
    return idx;
  }

  last(idx) { return idx[idx.length - 1]; }
  posDir(i) { return { x: this.x[i], y: this.y[i], tx: Math.cos(this.yaw[i]), ty: Math.sin(this.yaw[i]) }; }

  // Two side-by-side dominoes directly in front of domino p: p's face strikes both.
  // Returns their positions (left, right) and the shared heading.
  splitHeads(p, gap = 0.035) {
    const q = this.posDir(p);
    const off = DOM.W / 2 + gap / 2;
    const cx = q.x + q.tx * DOM.D, cy = q.y + q.ty * DOM.D;
    return {
      L: [cx - q.ty * off, cy + q.tx * off],
      R: [cx + q.ty * off, cy - q.tx * off],
      dir: [q.tx, q.ty]
    };
  }

  finish() {
    const N = this.x.length;
    const f = {
      N,
      x: Float32Array.from(this.x), y: Float32Array.from(this.y), yaw: Float32Array.from(this.yaw),
      zone: Uint8Array.from(this.zone), line: Int32Array.from(this.line)
    };
    // CSR adjacency (next) and reverse (prev)
    const outDeg = new Int32Array(N + 1), inDeg = new Int32Array(N + 1);
    for (const [i, j] of this.edges) { outDeg[i + 1]++; inDeg[j + 1]++; }
    for (let i = 0; i < N; i++) { outDeg[i + 1] += outDeg[i]; inDeg[i + 1] += inDeg[i]; }
    const nxt = new Int32Array(this.edges.length), prv = new Int32Array(this.edges.length);
    const fo = outDeg.slice(), fi = inDeg.slice();
    for (const [i, j] of this.edges) { nxt[fo[i]++] = j; prv[fi[j]++] = i; }
    f.nextStart = outDeg; f.next = nxt; f.prevStart = inDeg; f.prev = prv;
    return f;
  }
}
