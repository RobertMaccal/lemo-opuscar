// Lighting: the world is dark; a standing domino is barely there until the wave reaches it.
// A fallen domino shows its full colour. A soft pool of light follows the action in the close shots.

import { smooth, clamp, lerp } from './config.js';

// how visible a standing (not yet struck) domino is, 0..1
export function standingVis(zone, tHit, t, T) {
  // "appears just in time": every domino lights up shortly before it is struck
  const lead = t < 6 ? 0.55 : 0.4;
  const near = smooth(1 - (tHit - t) / lead);
  let amb = 0;
  if (zone === 4) {
    // the hidden outer world: dark until the trigger, then revealed by a light ring running ahead of the wave
    const since = t - T.trigger;
    amb = since < 0 ? 0 : 0.10 * smooth(since / 0.8) + 0.5 * smooth(1 - (tHit - t) / 0.9);
  } else if (zone === 3) {
    amb = 0.16 * smooth((t - 10) / 4) + 0.84 * smooth((t - (T.goldStruck - 1.6)) / 1.4);
  } else {
    // the spiral structure is revealed as the camera pulls back (9–14 s)
    amb = 0.17 * smooth((t - 9.2) / 4.5);
  }
  return Math.max(near, amb);
}

// brightness of a fallen domino: a bright contact flash at the moment it strikes, settling to its colour
export function fallenGlow(t, tFall) {
  const a = t - tFall;
  if (a < 0) return 1;
  return 1 + 0.9 * Math.exp(-a / 0.12);
}

// pool of light on the floor (world position, radius, intensity)
export function floorPool(t, cam, f, gold) {
  // close shots only: opening line (0–11 s) and the gold (29–37 s)
  const open = smooth(t / 1.2) * (1 - smooth((t - 8.5) / 3.0));
  const g = smooth((t - 29.3) / 1.6) * (1 - smooth((t - 36.8) / 1.4));
  if (open < 0.003 && g < 0.003) return null;
  if (g > open) return { x: gold.x, y: gold.y, r: 3.2, k: g };
  return { x: cam.cx[f], y: cam.cy[f], r: 3.6 + t * 0.25, k: open };
}

// camera-relative light: from the upper left of the screen, above
export function lightVectors(cam, f) {
  const c = Math.cos(cam.yaw[f]), s = Math.sin(cam.yaw[f]);
  const Lc = [-0.48, -0.30, 0.82]; const n = Math.hypot(...Lc);
  const lx = Lc[0] / n, ly = Lc[1] / n, lz = Lc[2] / n;
  const L = [c * lx - s * ly, s * lx + c * ly, lz];
  const cp = Math.cos(cam.pitch[f]), sp = Math.sin(cam.pitch[f]);
  const V = [s * cp, -c * cp, sp];
  return { L, V };
}

export const shade = (nl) => 0.34 + 0.66 * clamp(nl, 0, 1);

// global fade for the loop frame at the end
export function endFade(t) { return 1 - smooth((t - 44.15) / 0.75); }
export function startFade(t) { return smooth((t - 0.12) / 0.9); }
