# X-Ray Arcade (透视像素): Style Prompt

> True 3D worlds, really lit, squeezed through a chunky pixel grid and a limited palette, with an X-ray beam that can turn any shot inside out.

Made from a blank page, inspired by two pixel-art shorts the user brought; techniques from the Lemo-Opuscar core tools.
Default size: 1080×1920. 24 fps.

## 1. Essence, and what it is not

- **Volumes, not cut-outs.** Everything important is 3D geometry with moving light and shadow; it can be orbited, cut open and entered.
- **Pixels decide the finish.** 270×480 native, scaled ×4 with hard edges; every surface sits on an indexed colour ramp.
- **Outside and inside are the same world.** The beam, a section cut or a fly-in takes us from a person to the mechanism inside, and back.
- **A game that means it.** The interface tells the story: the gauge is the subject itself, breaking and being repaired.

Not flat 2D polygon art, not a console imitation (no scanlines, no dialog boxes), not smooth 3D under a mosaic filter, not gore: tissue is stylised, clean and colourful.

## 2. Materials & rendering

- **Grid**: 270×480 (portrait) or 480×270 (landscape), nearest-neighbour ×4. UI and type live on the same grid.
- **Two passes.** Pass 1 ray-marches signed-distance geometry into a G-buffer: light level, material, object id, view normal, depth. Pass 2 turns level + material into a palette colour and draws the ink.
- **Ink**: outer contour 2 px, `#160d2e`; where different objects touch, a line in the material's own darkest tones; inner convex edges one step lighter, creases one step darker.
- **Bands** with a narrow 4×4 Bayer transition (about a quarter of a band; skies and backgrounds twice that).
- **Light**: a wrapped key light with real shadows, two-tap ambient occlusion, and a rim light from the opposite side. Metal uses a banded fake reflection, never a smooth gradient.
- **X-ray**: density is summed along each ray (tissue low, bone high, marrow lower, metal opaque) and mapped to the phosphor ramp. It is a real integral, so overlaps brighten and thin things stay faint.
- **Bloom**: only the brightest pixels bleed, softly (about 20 %), over the hard grid. No grain.
- **Shapes** are plump and readable: big heads, thick limbs, chunky tools, oversized screw threads.

## 3. Colour logic

- **Each place owns a hue**: outside world = violet → coral → apricot → cream; operating theatre or workshop = teal; inside the body or machine = plum and crimson; X-ray = navy → cyan → white; time passing = violet-to-peach dawn.
- **Ramps shift hue**: shadows drift to indigo, highlights to cream. No greys, no pure black.
- **Precious colour**: gold `#ffbe2e` is for the thing that fixes the problem (screws) and for key words. Steel is blue.
- **State colours**, used the same way in type and gauge: mint `#4fdc9a` = whole, solved; yellow = in progress; red `#ff3f5f` = broken, danger.
- The hero wears one bold colour (yellow) that no background uses at that size.

## 4. Type & subtitles

- **One original bitmap alphabet**: heavy capitals, 7 px high, drawn at 2× for captions, 3× inside bursts, 1× for the interface, 4–5× on covers.
- **Captions**: two short lines around y 0.73–0.83, light-over-dark two-tone letters on an ink slab. The key word is coloured, or sits in a **solid tag** (yellow, mint or red with a darker foot).
- **Words pop in one by one** (0.09 s apart, overshoot); a payoff word waits for its event (LOCKED lands with the last screw).
- Aim for 7–16 letters a line, 2–3 s a caption. Plain words; a technical term gets a tag and a plain-language second line.
- **Bursts** (star shape, red with yellow edge) for one shouted word at an impact, at most two or three in a film.

## 5. Motion quality

- Characters, eyes and flicker **on twos** (12 fps); camera, light, tools and particles on ones.
- Anticipation and overshoot on type, plates, squashy creatures; mechanical things move linearly and stop dead.
- Impact = one to two white frames + burst + integer-pixel shake + square debris that shrinks 3 → 2 → 1 px.
- **Transitions**: the beam, a Bayer dissolve through one colour of the next scene, or a fly-in. No alpha fades.

## 6. Camera grammar

| Move | What it expresses |
|---|---|
| Tracking back in front of the hero | speed, confidence |
| Close-up with the threat in a reflection | we know before they do |
| Slow orbit around an object | weight, "look at this" |
| Locked section view | how it works; the one place a mechanism can be read |
| Crane along a repeated action | rhythm, progress |
| Fly-in to the micro world, pull-out | scale; repair happens inside |
| Freeze at the apex, then the beam | the reveal |

The subject stays between y 0.12 and 0.72. Nothing on the camera's side of the set may cross the lens.

## 7. Sound palette

- **Score**: band-limited pulse leads (12.5/25/50 %), 4-bit triangle bass, noise drums, detuned pulse pads, a soft bell. Original melodies; one motif in minor that returns in major.
- **The process plays the melody**: repeated actions (screws, bricks) are pitched and land on the grid, speeding up.
- **Foley**: inharmonic metal rings, filtered-noise cracks and scrapes, a two-formant chip scream, wet blips for cells, a swept hum for the beam.
- **True silence**, about half a second, before the main impact; a short one before the big run.
- No voice by default: captions carry the words. A narrator is possible if the film asks for one.
- −14 LUFS, true peak below 0 dB.

## 8. Native moves

- **The beam.** A sloped cyan scan line with yellow handles crosses the frame; behind it, X-ray. *Fits:* a phone, an engine, a suitcase, a fossil, a building's wiring.
- **The object gauge.** Top left, a small pixel drawing of the film's subject is the health bar: it breaks, is repaired and refills, with a percentage. *Fits:* a battery, a tooth, a bridge, a heart.
- **Section cut.** The front half disappears and a tool works through the layers. *Fits:* a lock, a tooth filling, a volcano, a rocket motor.
- **The tiny crew.** Cells or parts as small workers, each with one tool and one job. *Fits:* immune cells, bakers' yeast, data packets.
- **Brick by brick.** Material rebuilds itself as cubes on the beat. *Fits:* healing, construction, memory, savings.

## 9. Pitfalls of the medium

- Too much dither turns bands into noise → about 0.26 of a band.
- Ground seen at a grazing angle outlines itself in long black lines → raise its depth threshold.
- Rays that cross many empty cells run out of steps and leave white speckle → more steps and a safe overshoot at cell borders; don't accept near misses.
- X-ray steps coarser than the thinnest metal make it blotchy → sample finer than the plate.
- A prop reflected by the true reflected ray becomes a pillar in curved goggles → place it in lens coordinates.
- Terrain must scroll against the heading, or the hero moves backwards.
- Trees or props between a side camera and the hero → clear that side.
- Noses poking through a mask, teeth outside the lips, brows like horns → check faces enlarged.
- Type over a face: covers need separate zones for words, eyes and object. An "8" needs wide counters.
- Medical or technical facts: check them, and say when a method is one of several.

## 10. Engine

In `demo/`: `src/gl.js` (renderer: ramps, G-buffer, palette and ink pass, `project()` for overlays), `src/shaders.js` (geometry: femur with plate, screws, drill, forceps and wound; skier and mountain; big acting head, as hero or surgeon; micro world), `src/ui.js` (font, captions, gauge, chip, beam, bursts, sparks), `src/main.js` (shots), `src/timeline.js` (all times, captions and chips), `src/thumb.js` (covers), `mix.py` (score and foley), `master.py` (loudness and mux). WebGL2; runs on software rendering at about half a second a frame. Build notes: [DEMO.md](DEMO.md).

## 11. Variation space

Free in every film: subject, cast, places, season, gauge, structure, opening, ending, score. Far from our demo:

- Structures: **a countdown** inside a machine about to fail; **a descent** through layers, one shot deep; **two objects compared** side by side under one beam.
- Openings: already in X-ray, and we guess what it is; the gauge at 3 %; a tiny worker clocking in.
- Endings: the beam finds something unexpected; the crew goes home; the gauge gets a new slot.
