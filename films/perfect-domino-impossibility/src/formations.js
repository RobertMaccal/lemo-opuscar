// The world: one concentric machine centred on the gold domino.
//
//   zone 0  outward spiral arms: domino #1 → one line → binary splits (1 → 256 arms)
//   zone 1  ring tracks: 16 feed arms hook clockwise around the rim
//   zone 2  inward spiral arms, interleaved with the outward ones, branching off the ring tracks
//           and converging on the centre (the ones inside a split's V end there)
//   zone 3  the gold domino (centre), zone 5 the trigger plate (not a domino)
//   zone 4  the sunburst annulus: straight radial lines released by the trigger ring rail
//
// Every junction is physical: a split is one domino striking two side-by-side dominoes.

import { DOM, WORLD } from './config.js';
import { Path, FieldBuilder, bezier, arc } from './branching.js';

const { R_START, R_SPLIT1, SPLIT_RHO, LEVELS, TAN_INF, R_CORE, G_MIN, R1, SECTORS } = WORLD;

// ---------- the shared twist Ω(r): every arm follows φ = Ω(r) + offset ----------
// pitch tightens near the centre (a coil), opens outward, and flares to radial at the rim
export function tanPsi(r) {
  const base = Math.max(TAN_INF * r / (r + R_CORE), G_MIN / (Math.PI * Math.max(r, 0.3)));
  const x = Math.min(1, Math.max(0, (r - (R1 - 14)) / 14));
  return base + 5.0 * x * x * x * (x * (x * 6 - 15) + 10);
}
const OM_R0 = 0.8, OM_DR = 0.01, OM_N = Math.ceil((WORLD.ANN_R1 + 10 - OM_R0) / OM_DR);
const OM = new Float64Array(OM_N + 1);
for (let i = 1; i <= OM_N; i++) {
  const r = OM_R0 + (i - 0.5) * OM_DR;
  OM[i] = OM[i - 1] + OM_DR / (r * tanPsi(r));
}
export function Omega(r) {
  const x = (r - OM_R0) / OM_DR; const i = Math.max(0, Math.min(OM_N - 1, Math.floor(x))); const f = x - i;
  return OM[i] + (OM[i + 1] - OM[i]) * f;
}
export function armPoint(off, r) { const a = Omega(r) + off; return [r * Math.cos(a), r * Math.sin(a)]; }
function armTangentOut(off, r) {
  const a = armPoint(off, r), b = armPoint(off, r + 0.01);
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy); return [dx / l, dy / l];
}
// local outward spiral direction through point p
function spiralDir(x, y) {
  const r = Math.hypot(x, y), ux = x / r, uy = y / r; // outward
  const ps = Math.atan(tanPsi(r)), c = Math.cos(ps), s = Math.sin(ps);
  return [c * -uy + s * ux, c * ux + s * uy];
}
// points along an arm from rA to rB (either direction), arc step ≈ step
function armPts(off, rA, rB, step = 0.1) {
  const out = []; const dir = rB > rA ? 1 : -1;
  let r = rA;
  out.push(armPoint(off, r));
  while ((rB - r) * dir > 1e-9) {
    const dr = step * Math.sin(Math.atan(tanPsi(r)));
    r = dir > 0 ? Math.min(rB, r + dr) : Math.max(rB, r - dr);
    out.push(armPoint(off, r));
  }
  return out;
}

export const splitR = k => R_SPLIT1 * Math.pow(SPLIT_RHO, k - 1); // radius of split k (k = 1..LEVELS)

// A split child steers off the parent line: it turns by ±θ(s) = θmax·sin²(πs/L) relative to the
// local spiral direction, which shifts its angular offset; θmax is solved so the offset lands exactly
// on the child's arm. Turning left (+) lowers the pitch and moves the offset forward.
function steer(P0, offP, offC, L) {
  const sign = offC > offP ? 1 : -1;
  const run = (tm, keep) => {
    let x = P0[0], y = P0[1]; const pts = keep ? [[x, y]] : null;
    const n = Math.ceil(L / 0.08), ds = L / n;
    for (let i = 0; i < n; i++) {
      const sm = (i + 0.5) * ds; const th = sign * tm * Math.sin(Math.PI * sm / L) ** 2;
      const d = spiralDir(x, y); const c = Math.cos(th), s = Math.sin(th);
      x += (d[0] * c - d[1] * s) * ds; y += (d[0] * s + d[1] * c) * ds;
      if (keep) pts.push([x, y]);
    }
    const r = Math.hypot(x, y);
    let off = Math.atan2(y, x) - Omega(r);
    off += 2 * Math.PI * Math.round((offP - off) / (2 * Math.PI)); // unwrap near the parent offset
    return { pts, off, r };
  };
  let lo = 0, hi = 1.35;
  for (let it = 0; it < 40; it++) { const m = (lo + hi) / 2; const o = run(m, false).off; if ((o - offC) * sign < 0) lo = m; else hi = m; }
  const res = run((lo + hi) / 2, true); if (globalThis.STEER_DEBUG) console.log("steer", Math.hypot(P0[0], P0[1]).toFixed(1), offP.toFixed(4), offC.toFixed(4), "L", L.toFixed(1), "θmax", ((lo + hi) / 2).toFixed(3), "off", res.off.toFixed(4)); return res;
}

function distToPts(p, pts) { let m = 1e9; for (const q of pts) { const d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2; if (d < m) m = d; } return Math.sqrt(m); }
const wrap = a => { a %= 2 * Math.PI; return a < 0 ? a + 2 * Math.PI : a; };

export function buildWorld() {
  const B = new FieldBuilder();
  const meta = { splits: [], annStarts: [], hero: [], uturns: [] };

  // ---------- outward tree ----------
  const leaves = [];   // level-LEVELS arms: { off, idx }
  const kidsAt = [];   // children polylines grouped by split, for clearing the inward arms
  function grow(k, off, prevIdx, startPt, offParent) {
    const rEnd = k < LEVELS ? splitR(k + 1) : R1;
    let pts;
    if (k === 0) pts = armPts(off, R_START, rEnd);
    else {
      const r0 = Math.hypot(startPt[0], startPt[1]);
      const sinp = Math.sin(Math.atan(tanPsi(r0)));
      let L = Math.min(0.72 * Math.max(rEnd - r0, 0.3 * r0) / sinp, 26), st;
      for (let t = 0; t < 12; t++) { st = steer(startPt, offParent, off, L); if (Math.abs(st.off - off) < 1e-3) break; L *= 1.2; }
      if (Math.abs(st.off - off) > 1e-3) throw new Error('steer did not converge at r=' + r0.toFixed(1));
      const rStop = Math.max(rEnd, st.r + 1.5);
      pts = st.pts.concat(armPts(off, st.r + 0.05, rStop).slice(1));
    }
    const path = new Path(pts);
    const idx = B.placeLine(path, 0, { prev: prevIdx });
    if (k === 0) meta.hero = idx.slice(0, 12);
    if (k === LEVELS) { leaves.push({ off, idx }); return pts; }
    // split: the last domino strikes two side-by-side dominoes
    const last = B.last(idx);
    const h = B.splitHeads(last);
    const n1 = 1 << (k + 1);
    meta.splits.push({ k: k + 1, parent: last, r: Math.hypot(B.x[last], B.y[last]) });
    const a = grow(k + 1, off + Math.PI / n1, last, h.L, off);
    const b = grow(k + 1, off - Math.PI / n1, last, h.R, off);
    kidsAt.push({ k: k + 1, off, pts: [a, b] });
    return pts;
  }
  grow(0, 0, null);

  // ---------- rim: every outward arm makes a U-turn into the inward arm clockwise of it ----------
  const NIN = 1 << LEVELS;
  const inArms = new Map();
  for (let j = 0; j < NIN; j++) {
    let b;
    if (j === NIN / 2) b = 0; else if (j === 0) b = 1;
    else { let v = 0, t = j; while (t % 2 === 0) { t /= 2; v++; } b = LEVELS - v; }
    inArms.set(j, { j, off: 2 * Math.PI * j / NIN, b });
  }
  for (const lf of leaves) {
    const cOff = lf.off - Math.PI / NIN;
    const j = ((Math.round(cOff / (2 * Math.PI / NIN)) % NIN) + NIN) % NIN;
    const ia = inArms.get(j);
    const last = B.last(lf.idx);
    const P0 = [B.x[last], B.y[last]], d0 = [Math.cos(B.yaw[last]), Math.sin(B.yaw[last])];
    const rT = Math.hypot(P0[0], P0[1]);
    const P1 = armPoint(ia.off, rT), t1 = armTangentOut(ia.off, rT);
    const chord = Math.hypot(P1[0] - P0[0], P1[1] - P0[1]);
    const S0 = [P0[0] + d0[0] * 0.5, P0[1] + d0[1] * 0.5];
    const uPts = bezier(S0, d0, P1, [-t1[0], -t1[1]], 0.667 * Math.max(1, (chord) / Math.hypot(P1[0] - S0[0], P1[1] - S0[1])), 0.05);
    const uIdx = B.placeLine(new Path(uPts), 1, { prev: last, spacing: 0.5, exact: true });
    meta.uturns.push(uIdx[0]);
    ia.head = { prev: B.last(uIdx), r: rT };
  }

  // ---------- inward arms ----------
  let goldPrev = -1, goldPath = null;
  for (const ia of inArms.values()) {
    if (!ia.head) throw new Error('in-arm without a feed ' + ia.j);
    const rStart = ia.head.r - 0.45;
    let rEnd = ia.b === 0 ? 1.75 : splitR(ia.b);
    let pts = armPts(ia.off, rStart, rEnd);
    if (ia.b >= 1) {
      // stop before the V's children (clearance 0.8)
      const kid = kidsAt.find(q => q.k === ia.b && Math.abs(Math.atan2(Math.sin(q.off - ia.off), Math.cos(q.off - ia.off))) < 1e-6);
      let cut = pts.length;
      if (kid) for (let i = 0; i < pts.length; i++) {
        if (distToPts(pts[i], kid.pts[0]) < 0.8 || distToPts(pts[i], kid.pts[1]) < 0.8) { cut = i; break; }
      }
      pts = pts.slice(0, Math.max(2, cut));
    }
    if (ia.b === 0) {
      // final approach to the gold domino at the centre
      const E = pts[pts.length - 1];
      const ed = (() => { const P = pts[pts.length - 2]; const dx = E[0] - P[0], dy = E[1] - P[1], l = Math.hypot(dx, dy); return [dx / l, dy / l]; })();
      const gdir = [-E[0] / Math.hypot(E[0], E[1]), -E[1] / Math.hypot(E[0], E[1])];
      const pre = [-gdir[0] * DOM.D, -gdir[1] * DOM.D];
      pts = pts.concat(bezier(E, ed, pre, gdir, 0.4).slice(1));
      goldPath = pts;
    }
    const idx = B.placeLine(new Path(pts), 2, { prev: ia.head.prev, exact: ia.b === 0 });
    if (ia.b === 0) goldPrev = B.last(idx);
  }

  // ---------- gold domino (centre) ----------
  {
    const E = goldPath[goldPath.length - 1], P = goldPath[goldPath.length - 2];
    const gx = 0, gy = 0;
    const yaw = Math.atan2(E[1] - P[1], E[0] - P[0]);
    // place the leaner exactly one spacing behind the gold
    const L = goldPrev;
    const GAP = +(globalThis.GOLD_GAP ?? 1.02); // the last wooden domino stands well back: it reaches the gold low down, nearly flat
    B.x[L] = gx - Math.cos(yaw) * GAP; B.y[L] = gy - Math.sin(yaw) * GAP; B.yaw[L] = yaw;
    const gi = B.add(gx, gy, yaw, 3);
    B.edge(L, gi);
    meta.gold = gi; meta.leaner = L;
    meta.plate = { x: gx + Math.cos(yaw) * 0.72, y: gy + Math.sin(yaw) * 0.72, yaw };
  }

  // ---------- sunburst annulus ----------
  {
    const { ANN_R0, ANN_R1, ANN_LINES } = WORLD;
    const a0 = Math.PI / ANN_LINES;
    for (let j = 0; j < ANN_LINES; j++) {
      const a = a0 + 2 * Math.PI * j / ANN_LINES;
      const pts = [[ANN_R0 * Math.cos(a), ANN_R0 * Math.sin(a)], [ANN_R1 * Math.cos(a), ANN_R1 * Math.sin(a)]];
      const idx = B.placeLine(new Path(pts), 4, {});
      meta.annStarts.push(idx[0]);
    }
  }

  const field = B.finish();
  field.meta = meta;
  return field;
}
