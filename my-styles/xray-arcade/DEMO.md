# X-Ray Arcade: our demo

One example among many. Don't reuse its story, arc, shots, props or timings.

**Film**: *Titanium*, 42.6 s, 1080×1920, 24 fps, captions and score, no voice. `test.mp4`; cover in `cover.jpg`; key shots in `modelsheet.jpg`.

## Story
A skier hits a hidden rock; her femur bends and snaps under X-ray; open reduction and internal fixation with a plate and eight screws; clot, soft callus, bone laid brick by brick, remodelling; a year later she jumps the same rock and the beam shows the plate still inside.

## Shots (120 bpm)
slope 0 · goggles 2 · impact 4 · X-ray snap 5 · scream 9 · surgeon 10.5 · reduction 12.5 · plate 16 · section drill and screw 18 · screw run 22.5 · X-ray check 26 · clot 28 · soft callus 30.5 · bricks 32.5 · carving 35.5 · same rock 38.

## Score
D minor drive → silence → drone → tight theatre groove → seven pitched screws rising to F major → arpeggio that gains a layer per healing stage → full theme in F.

## Build
`sh my-styles/xray-arcade/demo/build.sh` writes to `my-styles/xray-arcade/out/` (or `$OUT`). Core install only; no samples, fonts or downloads.

| File | Does |
|---|---|
| `src/timeline.js` | cuts, hits, captions, chips: picture, sound and subtitles all read it |
| `src/main.js` | one function per shot: camera, parameters, 2D overlays |
| `src/shaders.js` | geometry; `U[]` parameters are listed above each scene |
| `src/gl.js` | ramps (add a material there), renderer, `project()` |
| `src/ui.js` | alphabet, captions, femur gauge, beam |
| `src/thumb.js` | cover: page with `?thumb=1`, `&v=1..3` for the wording |
| `mix.py`, `master.py` | score and foley; limiter, loudness, mux |

Reading-time check without rendering: `node core/render/readcheck.mjs <page> --size 1080x1920 --q textonly`.

## Medical notes
Femoral shaft fractures are most often nailed; plate and screws is a real alternative. Screws cross both cortices and none crosses the fracture. A bridging plate allows slight motion, so it heals with callus.
