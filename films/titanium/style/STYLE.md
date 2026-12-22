# X-Ray Arcade (透视像素): style prompt (draft)
Made from a blank page, inspired by the user's two pixel-art shorts; nearest library style: 16-bit Pixel RPG (pixel-rpg).
Default size: 1080×1920.

## 1. Essence
Real 3D volumes, really lit, forced through a pixel grid and an indexed palette; an X-ray beam can turn any shot inside out.
Not flat 2D polygons, not a retro console imitation, not smooth 3D with a pixel filter.
## 2. Materials & rendering
270×480 native, ×4 nearest. Signed-distance geometry → G-buffer (level, material, normal, depth) → palette. 2 px ink contour outside, material-dark line inside, one-step highlights on convex edges. Narrow 4×4 Bayer transition between bands. Soft bloom over the hard grid from the brightest pixels only.
## 3. Colour logic
Every material is a ramp of 4–16 steps whose shadows drift to indigo and lights to cream. World = sunset violet/coral/apricot. Theatre = teal. Body = crimson/plum. X-ray = navy → cyan → white. Metal steel-blue, screws gold. Ink #160d2e, never black.
## 4. Type
Original heavy bitmap capitals at 2×, two tones, ink slab and drop. Two short lines; the keyword is coloured or sits in a solid tag. Words pop in one by one; late words land on their event.
## 5. Motion
Characters on twos (12 fps), camera and particles on ones. Overshoot on type and impacts. Integer-pixel shake.
## 6. Camera
Orbit, push, section cut, fly-in to the micro world, pull-out. The subject stays above the caption band (y 0.73).
## 7. Sound
Band-limited pulses, 4-bit triangle bass, noise drums. Foley from inharmonic metal rings. A physical process (screws, bricks) plays the melody. True silence before the main impact.
## 8. Native moves
**The beam**: a sloped scan line; behind it density is integrated along each ray. **The object gauge**: the health bar is the story's object and breaks, is repaired and refills with it. **Section cut**: the front half is removed to show a mechanism. **Tiny crew**: cells as workers with a tool and a job.
## 9. Pitfalls
Too much dither reads as noise (0.26 of a band). Grazing ground needs a higher outline threshold. X-ray marching must sample finer than the thinnest metal. Reflections of props: place in lens space, not by reflected ray. Keep the camera's side of the set clear. Scroll terrain against the heading.
## 10. Engine
`src/gl.js` (renderer, ramps, projection), `src/shaders.js` (scenes), `src/ui.js` (type, gauge, beam), `src/main.js` (direction), `src/timeline.js`, `mix.py`.
## 11. Variation space
Any injury, organ, machine or object with an inside; any season or place outside.
