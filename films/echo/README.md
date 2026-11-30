# ECHO

A 38-second vertical (1080×1920, 30 fps) film made entirely in code, with no voiceover.
A glowing stickman in the dark tries to reach a light far above him. He jumps and misses.
Then, every 2.5 seconds (one bar of music), a copy of him materializes on the floor, exactly as the whole tower hops up one level in unison and lands on its raised hands.
By the climax, ten of him stand in a rainbow column, and he takes the light. The echoes stream up into it, and he floats back down alone, holding it.

**The canon is real.** Echo *k* replays the hero's exact motion from 2.5·k seconds earlier, in the same place. The phrase is designed so that his feet at time *t* are exactly where his hands were at *t* − 2.5, which means the tower holds together by itself (`src/choreo.js`).

| File | Role |
|---|---|
| `src/config.js` | Timing (96 BPM, 2.5 s phrase, take-off phase, flight, gravity), palette |
| `src/rig.js` | Front-view stickman: two-bone IK for arms and legs, smooth Catmull-Rom keyframe channels (phrase cycle, prologue, hang, ending) |
| `src/choreo.js` | Every figure at time *t*, the light, the event list shared with the sound, and the precomputed camera |
| `src/renderer.js` | Glow strokes, glass-floor reflections, the light, birth rings, joint sparks, motion trails, the dissolve |
| `src/sound.js` | Loop-pedal score (one layer per echo: plucks, kick, bass, hats, bell melody, strings), landing chords with one note per figure, whooshes, birth pings, grab bloom, absorb chimes, wind, final chord |
| `src/export.js` | Offline frame capture in Chromium → ffmpeg (parallel segments), mux |

Build: `sh build.sh`. Preview: serve the folder and open `index.html?play`.
