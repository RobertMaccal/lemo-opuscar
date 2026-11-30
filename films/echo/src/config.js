// ECHO: global constants (metres, seconds). Shared by picture (browser) and sound (Node).
export const FPS = 30, DUR = 38, FRAMES = DUR * FPS;
export const VW = 540, VH = 960, OUT_W = 1080, OUT_H = 1920, SCALE = 2;

export const BPM = 96, BEAT = 60 / BPM, BAR = BEAT * 4;   // one bar = one phrase = 2.5 s
export const TR = 5.0;            // the canon starts (everything after this is replayed by the echoes)
export const P = BAR;             // phrase length
export const NPH = 10;            // phrases: hero + 9 echoes
export const TO = 1.75;           // take-off phase within a phrase
export const FLIGHT = P - TO;     // 0.75 s in the air
export const G = 9.0;             // gravity
export const R = 2.0;             // feet → raised hands: one level of the tower
export const V0 = R / FLIGHT + G * FLIGHT / 2; // take-off speed that lands exactly one level up
export const GRAB = TR + (NPH - 1) * P + TO + V0 / G; // the hero reaches the light at the apex of his last jump
export const ORB_Y = R * (NPH - 1) + V0 * V0 / (2 * G) + 2.05 + 0.1;
export const DESC0 = 33.0, LAND = 35.5;

export const PALETTE = [
  [255, 255, 255], [64, 232, 245], [46, 120, 255], [138, 76, 255], [222, 60, 235],
  [255, 92, 170], [255, 64, 72], [255, 140, 40], [255, 214, 50], [236, 180, 70]
];

export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
export const smoother = t => { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
export function hash01(i, salt = 0) {
  let h = (i * 374761393 + salt * 668265263) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0; h = (h ^ (h >>> 16)) >>> 0;
  return h / 4294967296;
}
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
