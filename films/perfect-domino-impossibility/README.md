# The Perfect Domino Impossibility

A 45-second vertical (1080×1920, 30 fps) physics film made entirely in code. HTML5 Canvas does the picture, a custom deterministic rigid-domino simulation drives the motion, and procedural DSP produces the sound. There is no narration.

**Final film:** `output/perfect_domino_impossibility.mp4` (H.264 High, yuv420p, 30 fps, 1,350 frames; AAC 48 kHz stereo, −14 LUFS).

## The idea
One white domino sits in the dark. A falling mote tips it.

1. The wave runs along a gently curving line, then splits (one domino strikes two side-by-side dominoes) and keeps splitting. In the end there are 256 outward spiral arms.
2. At the rim, every outward arm makes a U-turn into the inward arm interleaved beside it.
3. The wave comes back in as a contracting ring, converging on a heavy **gold** domino that has stood in the dark at the centre since frame one.
4. The last wooden domino rests against the gold and the gold holds. It trembles, leans, hangs at 95% of its tipping angle, and is finally tipped by the same mote.
5. It falls onto a trigger plate. A mechanical linkage fires a ring rail that releases a sunburst of 1,152 radial lines hidden in the dark outside everything.

**292,071 dominoes, every one simulated.** The counter shows the true number that have fallen.

## Run it
```sh
sh build.sh            # precompute → audio → frames → mux   (or: npm run build)
open index.html?play   # interactive preview (serve the folder over http, e.g. npx serve)
node src/export.js stills 0 240 900 1300   # review stills → stills/
node tools/overlap.mjs # layout check: no overlapping dominoes, every domino reachable
```
Needs Node 20+, ffmpeg/ffprobe, and Playwright with Chromium.

## How it works
| File | Role |
|---|---|
| `src/config.js` | Constants: frame count, domino size (H 1, W 0.40, T 0.16, spacing 0.62), gravity, palette, seeded RNG |
| `src/formations.js` | The world. A shared spiral twist Ω(r), 8 levels of binary splits (each child steers off its parent by a solved turning profile), U-turns at the rim, inward arms ending inside each split's V, the gold at the centre, and the radial annulus |
| `src/branching.js` | Paths, Béziers, line placement with seeded spacing jitter, split heads, the contact graph (CSR) |
| `src/physics.js` | Rigid slab pivoting on its front edge: α = (3g/4ρ)·sin(θ−β) − cω. Contacts are one-sided constraints θᵢ ≤ θⱼ + asin((d·cosθⱼ − T)/H), solved with inelastic impulses (projected Gauss-Seidel, fixed 1 ms step). Includes floor landings, rocking back onto the base, and settling |
| `src/timeline.js` | Monotone time-warp, film time ↔ sim time (slow motion for the opening and the gold, faster playback for the scale shots), plus the cues and titles |
| `tools/precompute.mjs` | Runs the simulation twice. Pass 1 finds the timeline and tunes the gold's pushes; pass 2 records every domino's tilt at every frame. Writes `data/` |
| `src/camera.js` | Precomputed camera: eased yaw, pitch and log-zoom, plus a follow cam for the opening |
| `src/dominoField.js` | Loads the data, looks up tilt per frame, spatial grid for culling |
| `src/domino.js` | Box geometry, visible faces, shading, rounded corners, edge highlight, metal, soft shadows |
| `src/lighting.js` | Dominoes appear "just in time"; ambient reveal; flash on contact; floor pool; end fade |
| `src/particles.js` | Specks, contact flashes and floor ripples, all seeded from the event list; the mote |
| `src/renderer.js` | `renderFrame(f)`: detailed depth-sorted pass in close-up, instanced colour-bucketed quads in wide shots, then trigger linkage, gold glow and type |
| `src/sound.js` | Every click comes from the same event list as the picture. 18 wood-click variants plus knocks and double clicks; colour-pitched tines (C D E G A C D E, gold = low C); a score of pads, analog pulse, bass and kick; creaks, metal ticks, the THUNKs; reverb and bus compression |
| `src/export.js` | Offline frame capture in headless Chromium, piped to ffmpeg in parallel segments; mux |

Determinism: no `Math.random`, no clocks. All randomness is seeded, and `renderFrame(f)` depends only on `f` and the precomputed data.
