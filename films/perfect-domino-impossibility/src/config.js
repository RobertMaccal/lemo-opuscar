// Global constants shared by the simulation (Node), the renderer (browser) and the sound engine (Node).
// World units: one domino height = 1.

export const FPS = 30;
export const FRAMES = 1350;
export const DUR = FRAMES / FPS; // 45 s

// virtual canvas (layout units) and output size
export const VW = 540, VH = 960;
export const OUT_W = 1080, OUT_H = 1920;
export const SCALE = OUT_W / VW; // 2

// domino geometry (world units)
export const DOM = {
  H: 1.0,       // height
  W: 0.40,      // width (across the line)
  T: 0.16,      // thickness (along the line)
  D: 0.62,      // nominal pivot-to-pivot spacing along a line
  JITTER: 0.018 // seeded relative spacing jitter (keeps lines from ticking in perfect unison)
};

// physics
export const PHYS = {
  G: 204,            // gravity in heights / s^2 (≈ a 4.8 cm tabletop domino)
  DT: 1 / 1000,      // fixed timestep (sim seconds)
  ITER: 3,           // contact solver iterations per step
  FLOOR_E: 0.18,     // restitution when a domino lands flat
  BASE_E: 0.08,      // restitution when a rocking domino drops back on its base
  DAMP: 0.15,        // angular damping (1/s): air + pivot friction
  GOLD_MASS: 60.0,   // the gold domino is solid metal: sixty times the mass of a wooden one
  SETTLE_W: 0.2      // |ω| below which a resting domino may settle (rad/s)
};

// world layout
export const WORLD = {
  R_START: 4.0,       // radius of domino #1
  R_SPLIT1: 8.0,      // first split
  SPLIT_RHO: 1.45,    // ratio between consecutive split radii
  LEVELS: 8,          // number of doublings → 256 outward arms
  TAN_INF: 0.62,      // asymptotic tan(pitch) of the spiral arms
  R_CORE: 12,         // pitch tightens inside this radius
  G_MIN: 1.0,         // minimum gap between neighbouring arms near the centre
  R1: 160,            // outer radius of the spiral (arm tips)
  SECTORS: 16,        // ring sectors (feeds)
  ANN_R0: 165.0,      // sunburst annulus inner radius
  ANN_R1: 262,        // sunburst annulus outer radius (rim)
  ANN_LINES: 1152     // radial lines in the annulus
};

// palette: white → cyan → electric blue → purple → magenta → pink → red → orange → yellow → gold
export const PALETTE = [
  [244, 246, 250],
  [ 64, 232, 245],
  [ 46, 120, 255],
  [138,  76, 255],
  [222,  60, 235],
  [255,  92, 170],
  [255,  64,  72],
  [255, 140,  40],
  [255, 214,  50],
  [236, 180,  70]   // gold (metallic shading is added by the renderer)
];

export function paletteRGB(u) {
  // u in [0, 9]; smooth interpolation through the palette
  const n = PALETTE.length - 1;
  const x = Math.max(0, Math.min(n, u));
  const i = Math.min(n - 1, Math.floor(x)), f = x - i;
  const s = f * f * (3 - 2 * f);
  const a = PALETTE[i], b = PALETTE[i + 1];
  return [a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s];
}

// pitched layer: one note per palette colour (MIDI). C D E G A C D E … gold = low C
export const COLOR_NOTES = [72, 74, 76, 79, 81, 84, 86, 88, 91, 48];

export const BPM = 120;

// seeded randomness: every procedural choice goes through these
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function hash01(i, salt = 0) {
  let h = (i * 374761393 + salt * 668265263) >>> 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177) >>> 0;
  h = (h ^ (h >>> 16)) >>> 0;
  return h / 4294967296;
}
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
export const smoother = t => { t = clamp(t, 0, 1); return t * t * t * (t * (t * 6 - 15) + 10); };
