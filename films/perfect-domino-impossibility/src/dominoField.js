// The domino field as the renderer sees it: static layout, per-frame tilt lookups,
// colours and a spatial grid for culling. Loaded from the precomputed data files.

import { paletteRGB } from './config.js';

export function parseBin(buf) {
  const dv = new DataView(buf);
  const hl = dv.getUint32(0, true);
  const header = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, hl)));
  const base = 8 + hl + ((8 - ((8 + hl) % 8)) % 8);
  const out = {};
  const T = { Float32Array, Float64Array, Int32Array, Uint32Array, Uint16Array, Uint8Array, Int16Array };
  for (const [name, h] of Object.entries(header)) out[name] = new T[h.type](buf, base + h.offset, h.length);
  return out;
}

export class DominoField {
  constructor(bin) {
    Object.assign(this, bin);
    const N = this.N = bin.x.length;
    // static per-domino colour and quick tilt lookup
    this.rgb = new Uint8Array(N * 3);
    for (let i = 0; i < N; i++) { const c = paletteRGB(bin.colU[i]); this.rgb[i * 3] = c[0]; this.rgb[i * 3 + 1] = c[1]; this.rgb[i * 3 + 2] = c[2]; }
    this.f0 = new Int32Array(N).fill(1 << 30);
    this.f1 = new Int32Array(N).fill(-1);
    this.thFinal = new Float32Array(N);
    const K = (Math.PI / 2) / 65535;
    for (let i = 0; i < N; i++) {
      const s = bin.recStart[i], e = bin.recStart[i + 1];
      if (e > s) { this.f0[i] = bin.recFrame[s]; this.f1[i] = bin.recFrame[e - 1]; this.thFinal[i] = bin.recQ[e - 1] * K; }
    }
    this.cosY = new Float32Array(N); this.sinY = new Float32Array(N);
    for (let i = 0; i < N; i++) { this.cosY[i] = Math.cos(bin.yaw[i]); this.sinY[i] = Math.sin(bin.yaw[i]); }
    // spatial grid
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let i = 0; i < N; i++) { x0 = Math.min(x0, bin.x[i]); y0 = Math.min(y0, bin.y[i]); x1 = Math.max(x1, bin.x[i]); y1 = Math.max(y1, bin.y[i]); }
    const C = this.cell = 6;
    this.gx0 = x0 - 1; this.gy0 = y0 - 1;
    this.gw = Math.ceil((x1 - x0 + 2) / C); this.gh = Math.ceil((y1 - y0 + 2) / C);
    const cnt = new Int32Array(this.gw * this.gh + 1);
    const cellOf = i => Math.floor((bin.y[i] - this.gy0) / C) * this.gw + Math.floor((bin.x[i] - this.gx0) / C);
    for (let i = 0; i < N; i++) cnt[cellOf(i) + 1]++;
    for (let k = 0; k < this.gw * this.gh; k++) cnt[k + 1] += cnt[k];
    this.cellStart = cnt;
    this.cellIdx = new Int32Array(N);
    const fill = cnt.slice();
    for (let i = 0; i < N; i++) this.cellIdx[fill[cellOf(i)]++] = i;
  }

  // tilt (rad) of domino i at frame f
  theta(i, f) {
    if (f < this.f0[i]) return 0;
    if (f >= this.f1[i]) return this.thFinal[i];
    let lo = this.recStart[i], hi = this.recStart[i + 1] - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (this.recFrame[m] <= f) lo = m; else hi = m; }
    const k = this.recFrame[hi] <= f ? hi : lo;
    return this.recQ[k] * ((Math.PI / 2) / 65535);
  }

  // visit every domino whose cell overlaps the world AABB
  forEachIn(x0, y0, x1, y1, fn) {
    const C = this.cell;
    const cx0 = Math.max(0, Math.floor((x0 - this.gx0) / C)), cx1 = Math.min(this.gw - 1, Math.floor((x1 - this.gx0) / C));
    const cy0 = Math.max(0, Math.floor((y0 - this.gy0) / C)), cy1 = Math.min(this.gh - 1, Math.floor((y1 - this.gy0) / C));
    for (let cy = cy0; cy <= cy1; cy++) {
      const row = cy * this.gw;
      for (let cx = cx0; cx <= cx1; cx++) {
        const c = row + cx;
        for (let k = this.cellStart[c]; k < this.cellStart[c + 1]; k++) fn(this.cellIdx[k]);
      }
    }
  }
}
