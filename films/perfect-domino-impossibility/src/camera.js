// Precomputed camera path. Orthographic camera with yaw (world rotation on screen),
// pitch (elevation of the view: 90° = straight down) and zoom (virtual px per world unit).
// Every channel is eased; zoom is interpolated in log space so pushes and pulls feel even.

import { FPS, FRAMES, VW, VH, clamp, smooth, smoother, lerp } from './config.js';

const DEG = Math.PI / 180;
const easeIO = t => smoother(t);
const easeOut = t => { t = clamp(t, 0, 1); return 1 - Math.pow(1 - t, 3); };
const easeIn = t => { t = clamp(t, 0, 1); return t * t * t; };

// keyframed channel: [[t, value, ease], ...] — ease applies to the segment ending at that key
function channel(keys) {
  return t => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      if (t <= keys[i][0]) {
        const [t0, v0] = keys[i - 1], [t1, v1, e] = keys[i];
        const u = (t - t0) / (t1 - t0);
        return lerp(v0, v1, (e || easeIO)(u));
      }
    }
    return keys[keys.length - 1][1];
  };
}

// angle that puts world direction `dir` at screen angle `scr` (radians, 0 = right, +90° = up/away)
const yawFor = (dir, scr) => dir - scr;
const unwrapNear = (a, ref) => a + 2 * Math.PI * Math.round((ref - a) / (2 * Math.PI));

export function buildCamera(ctx) {
  // ctx: { start: {x, y, yaw}, gold: {x, y, yaw}, front(t) → {x, y, dir}, cue }
  const { start, gold, front, cue } = ctx;
  const N = FRAMES;
  const cam = { cx: new Float32Array(N), cy: new Float32Array(N), zoom: new Float32Array(N), yaw: new Float32Array(N), pitch: new Float32Array(N), ox: new Float32Array(N), oy: new Float32Array(N) };

  // --- zoom (log) ---
  const Z = channel([
    [0, Math.log(58)],
    [3.3, Math.log(92), easeIO],
    [4.6, Math.log(100), easeIO],
    [6.4, Math.log(58), easeIO],
    [8.0, Math.log(34), easeIO],
    [10.2, Math.log(17), easeIO],
    [12.0, Math.log(11), easeIO],
    [19.6, Math.log(3.05), easeIO],
    [24.4, Math.log(2.75), easeIO],
    [26.6, Math.log(1.52), easeIO],
    [29.0, Math.log(1.46), easeIO],
    [31.4, Math.log(92), t => easeIO(easeIn(t) * 0.35 + easeIO(t) * 0.65)],
    [35.6, Math.log(122), easeIO],
    [36.6, Math.log(116), easeIO],
    [40.9, Math.log(0.985), t => 1 - Math.pow(1 - clamp(t, 0, 1), 3.2)],
    [45.0, Math.log(0.95), easeIO]
  ]);
  // --- pitch (deg) ---
  const P = channel([
    [0, 17], [3.3, 19], [5.0, 21], [8.0, 38], [12.0, 62], [17.0, 84], [29.0, 86],
    [31.2, 34, t => easeIO(t)], [35.6, 26], [36.6, 27], [39.9, 86], [45.0, 89]
  ]);
  // --- screen offset of the target (virtual px from centre; + up) ---
  const OY = channel([[0, -40], [3.3, -30], [5.0, -10], [8.0, 0], [29.0, 0], [31.2, -55], [35.6, -48], [36.6, -40], [38.9, 0], [45, 0]]);

  // follow target for the opening line: smoothed front
  const sm = { x: start.x, y: start.y };
  const followK = t => (t < 4.2 ? 0.0 : t < 6 ? 0.06 : 0.1);
  const yaw0 = yawFor(start.yaw, 52 * DEG);
  let yawF = yaw0;
  for (let f = 0; f < N; f++) {
    const t = f / FPS;
    // target position
    const fr = front(t);
    const k = followK(t);
    sm.x += (fr.x - sm.x) * k; sm.y += (fr.y - sm.y) * k;
    // yaw follows the direction of travel during the line, eased
    if (t > 4.4 && t < 9.5) { const want = unwrapNear(yawFor(fr.dir, 52 * DEG), yawF); yawF += (want - yawF) * 0.035; }
    // blends: line → centre of the world → gold
    const toWorld = smooth((t - 9.0) / 6.0);       // 9–15 s: centre on the spiral
    const toGold = smooth((t - 29.0) / 2.2);        // 29–31.2 s: push to the gold
    const tx = lerp(lerp(sm.x, 0, toWorld), gold.x, toGold);
    const ty = lerp(lerp(sm.y, 0, toWorld), gold.y, toGold);
    // yaw: after the line, a slow rotation; for the gold, frame its fall direction
    const spin = (t - 9.5) * 2.2 * DEG;
    let yaw = t < 9.5 ? yawF : yawF + spin;
    const yawGold = unwrapNear(yawFor(gold.yaw, 38 * DEG), yawF + (29 - 9.5) * 2.2 * DEG);
    const gBlend = smooth((t - 29.0) / 2.4);
    yaw = lerp(yaw, yawGold + (t - 31.4) * 0.6 * DEG, gBlend);
    const after = smooth((t - 36.6) / 5.0);
    yaw += after * 14 * DEG;
    cam.cx[f] = tx; cam.cy[f] = ty; cam.zoom[f] = Math.exp(Z(t)); cam.pitch[f] = P(t) * DEG; cam.yaw[f] = yaw;
    cam.ox[f] = VW / 2; cam.oy[f] = VH / 2 - OY(t);
  }
  return cam;
}

// projection used by both renderer and sound (stereo pan)
export function makeView(cam, f) {
  const c = Math.cos(cam.yaw[f]), s = Math.sin(cam.yaw[f]);
  const sp = Math.sin(cam.pitch[f]), cp = Math.cos(cam.pitch[f]);
  const z = cam.zoom[f], cx = cam.cx[f], cy = cam.cy[f], ox = cam.ox[f], oy = cam.oy[f];
  return {
    c, s, sp, cp, z, cx, cy, ox, oy,
    // world (x, y, h) → virtual screen
    X: (x, y) => ox + z * (c * (x - cx) + s * (y - cy)),
    Y: (x, y, h) => oy - z * ((-s * (x - cx) + c * (y - cy)) * sp + h * cp),
    depth: (x, y) => (-s * (x - cx) + c * (y - cy))
  };
}
