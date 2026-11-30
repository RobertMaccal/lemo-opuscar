// Choreography: where every figure is at time t. The hero performs; echo k replays the hero exactly,
// 2.5·k seconds later, in the same place. Each new echo is born on the ground at the moment the whole tower
// lands, so it catches everyone above it. All timing is shared with the sound (events()).
import { FPS, FRAMES, TR, P, NPH, TO, G, R, V0, GRAB, ORB_Y, DESC0, LAND, clamp, lerp, smooth, smoother } from './config.js';
import { joints, canonChannels, handRel, sway, prologueChannels, proRootY, hangChannels, endChannels, endOrbY, PRO_TAKEOFF, PRO_LAND } from './rig.js';

// hero pose at hero-time tau (≥ TR) inside the canon: root position + channels
function canon(tau) {
  const j = Math.floor((tau - TR) / P), ph = tau - TR - j * P;
  let x, y;
  if (ph < TO) { y = j * handRel(ph); x = j * sway(ph); }
  else { const u = ph - TO; y = j * R + V0 * u - 0.5 * G * u * u; x = 0; }
  return { x, y, c: canonChannels(ph), j, ph, air: ph >= TO };
}

const place = (x, y, J) => { const o = {}; for (const k in J) o[k] = [x + J[k][0], y + J[k][1]]; return o; };
function rotateAbout(J, px, py, a) {
  const c = Math.cos(a), s = Math.sin(a), o = {};
  for (const k in J) { const dx = J[k][0] - px, dy = J[k][1] - py; o[k] = [px + c * dx - s * dy, py + s * dx + c * dy]; }
  return o;
}

// the light
export function orbPos(t) {
  if (t < GRAB) return [0, ORB_Y];
  if (t < DESC0) return [0, ORB_Y];
  if (t < LAND) { const u = smoother((t - DESC0) / (LAND - DESC0)); return [0, lerp(ORB_Y, 2.0 + 0.13, u)]; }
  return [0, endOrbY(t)];
}

// hero at time t (absolute joints) + flags
export function hero(t) {
  if (t < TR) { const J = place(0, proRootY(t), joints(prologueChannels(t))); return { J, air: t > PRO_TAKEOFF && t < PRO_LAND }; }
  if (t < GRAB) { const s = canon(t); return { J: place(s.x, s.y, joints(s.c)), air: s.air }; }
  if (t < LAND) {
    const o = orbPos(t);
    const since = t - GRAB;
    const vy = t > DESC0 ? (orbPos(t).at ?? 0) : 0;
    // descent: the legs trail behind, then reach for the floor
    const desc = clamp((t - DESC0) / (LAND - DESC0), 0, 1);
    const legLag = Math.sin(Math.PI * desc) * 0.9 + 0.35 * Math.exp(-since / 0.6);
    const swing = 0.16 * Math.exp(-since / 1.4) * Math.sin(2 * Math.PI * since / 1.55) + 0.05 * Math.sin(Math.PI * desc) * Math.sin(since * 3);
    const C = hangChannels(t, swing, legLag);
    const J0 = place(o[0], o[1] - 0.13 - 2.05, joints(C));
    return { J: rotateAbout(J0, o[0], o[1] - 0.13, swing), air: true, hang: true };
  }
  return { J: place(0, 0, joints(endChannels(t))), air: false };
}

// every figure at time t: [{k, J, born, air, frozen, dissolve}]
export function figures(t) {
  const out = [];
  const h = hero(t);
  out.push({ k: 0, J: h.J, air: h.air, born: 1, dissolve: 0, hang: h.hang });
  for (let k = 1; k < NPH; k++) {
    const tb = TR + P * k;
    if (t < tb) break;
    const frozen = t >= GRAB;
    const tau = (frozen ? GRAB : t) - P * k;
    const s = canon(tau);
    const d0 = GRAB + 0.35 + (NPH - 1 - k) * 0.17;
    out.push({ k, J: place(s.x, s.y, joints(s.c)), air: s.air && !frozen, born: smooth((t - tb) / 0.16), tb, frozen, dissolve: clamp((t - d0) / 0.95, 0, 1), d0 });
  }
  return out;
}

// trail sample for a moving figure (the same figure a moment earlier)
export function figureAt(k, t) {
  if (k === 0) return hero(t).J;
  const s = canon(Math.min(t, GRAB) - P * k); return place(s.x, s.y, joints(s.c));
}

// shared event list (film seconds) for the sound
export function events() {
  const ev = [];
  ev.push({ t: PRO_TAKEOFF, type: 'takeoff', n: 1 }, { t: PRO_LAND, type: 'land', n: 1, solo: true });
  for (let j = 0; j < NPH; j++) {
    const t0 = TR + P * j;
    const n = j + 1; // figures in the tower during phrase j
    ev.push({ t: t0 + TO, type: 'takeoff', n });
    if (j < NPH - 1) { ev.push({ t: t0 + P, type: 'land', n, level: j + 1 }); ev.push({ t: t0 + P, type: 'birth', k: j + 1 }); }
  }
  ev.push({ t: GRAB, type: 'grab' });
  for (let k = NPH - 1; k >= 1; k--) ev.push({ t: GRAB + 0.35 + (NPH - 1 - k) * 0.17 + 0.95, type: 'absorb', k });
  ev.push({ t: DESC0, type: 'descend' }, { t: LAND, type: 'touchdown' });
  return ev.sort((a, b) => a.t - b.t);
}

// precomputed camera: visible height V (metres) and centre y
export function cameraPath() {
  const V = new Float32Array(FRAMES), C = new Float32Array(FRAMES);
  let v = 30, c = 13.6;
  for (let f = 0; f < FRAMES; f++) {
    const t = f / FPS;
    let tv, tc;
    if (t < 1.7) { tv = 30; tc = 13.6; }
    else if (t < TR + 1.2) {
      const jump = smooth((t - 2.6) / 0.6) * (1 - smooth((t - 4.0) / 0.8));
      tv = 7.4 + 1.4 * jump; tc = tv / 2 - 0.9 + 0.5 * jump;
    } else if (t < GRAB + 0.2) {
      // keep the whole tower in frame, plus room above the hero; show the light as it gets close
      const s = canon(Math.min(t, GRAB - 1e-3));
      const top = s.j * R + 2.4;
      tv = clamp(top + 3.4, 7.4, 26.4); tc = tv / 2 - 0.9;
    } else if (t < DESC0) {
      // once the echoes have gone into the light, move in on him hanging there
      const u = smooth((t - (GRAB + 1.6)) / 1.4);
      tv = lerp(26.4, 9.0, u); tc = lerp(26.4 / 2 - 0.9, ORB_Y - 2.6, u);
    }
    else {
      const o = orbPos(t);
      tv = lerp(9.0, 6.4, smoother((t - DESC0) / (LAND - DESC0 + 0.4)));
      tc = Math.max(tv / 2 - 0.9, o[1] - 1.1);
      if (t > LAND) { tv = lerp(6.4, 5.6, smooth((t - LAND) / 2.5)); tc = tv / 2 - 0.9 + 0.15; }
    }
    const k = t < 1.7 ? 1 : t < 3.2 ? 0.07 : t < DESC0 ? 0.06 : 0.16;
    if (f === 0) { v = tv; c = tc; }
    v += (tv - v) * k; c += (tc - c) * k;
    V[f] = v; C[f] = c;
  }
  return { V, C };
}
