---
name: xray-arcade
description: Make an animated film in the user's own "X-Ray Arcade" (透视像素) style — the look of "Titanium", the broken femur / ORIF film: true 3D pixel art (real lit volumes on a 270×480 grid with an indexed palette and ink outlines), a sloped X-ray beam that reveals the inside of things, section cuts, tiny worker cells, a health bar shaped like the subject, chunky two-line captions with keyword tags, chiptune score in which the action plays the melody; vertical 1080×1920. Use whenever the user names this style, says "x-ray arcade", "my pixel style", "my 8-bit style", "the titanium style", "same style as the broken bone / femur / screws video", or asks for another film like that one.
---

# X-Ray Arcade

The user's own saved style (Lemo-Opuscar "my style"). Everything about the look is in the style folder:

- `my-styles/xray-arcade/STYLE.md` — the style prompt. Treat it exactly like a library `styles/<slug>/STYLE.md`: its invariants are fixed.
- `my-styles/xray-arcade/DEMO.md` and `demo/` — how the first film was built, and the reusable engine. Read them only **after** your treatment exists; never reuse the demo's story, shots or timings.
- `styleframe.jpg`, `modelsheet.jpg` (key shots), `cover.jpg`, `test.mp4` — the look.

## How to make a film in this style

Follow the normal workflow in `AGENTS.md` (brief → treatment → look → optional storyboard → produce → self-check → deliver), with these specifics:

1. **Brief.** The subject and what is inside it, facts to get right, length (about 40 s), voice or not (default: captions only). Check medical and technical facts, and tell the user when the method shown is one of several.
2. **Treatment.** `films/<name>/TREATMENT.md` with three candidate structures (DIRECTOR.md §4). Decide the gauge object, where the beam appears and what it finds.
3. **Engine.** Copy `my-styles/xray-arcade/demo/` into `films/<name>/`; never edit `my-styles/` for a film. In the copy, set `LIB` in `build.sh` to two levels up (`$HERE/../..`), `OUT` to `$HERE/out` and `NAME` to the film. Keep `gl.js`, the caption system, beam, bursts and head rig; replace `timeline.js`, the shots in `main.js`, the gauge drawing in `ui.js`, the geometry in `shaders.js` (add materials in `gl.js`), and the score and cues in `mix.py`.
4. **Look.** Contact sheets with `core/render/still.mjs … --size 1080x1920` and `sheet.py` for every shot, then 0.2 s strips of key actions. Check against STYLE.md §9.
5. **Reading time.** `core/render/readcheck.mjs … --q textonly`.
6. **Cover** (offer it): `src/thumb.js`, vertical and 16:9; separate zones for words, eyes and object, and check it at 120 px wide.
7. **Deliver** per DIRECTOR.md §11: `<name>.mp4` (24 fps, −14 LUFS), `.srt`, cover, `TREATMENT.md`, `CREDITS`, source with one-command `build.sh`. No LemoLab credit or watermark.
