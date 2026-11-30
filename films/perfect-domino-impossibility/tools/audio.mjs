// Render the soundtrack from the event list → output/audio.wav (48 kHz, −14 LUFS, true peak −1 dB)
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { execFileSync, spawnSync } from 'child_process';
import { parseBin } from '../src/dominoField.js';
import { makeView } from '../src/camera.js';
import { renderAudio, wav } from '../src/sound.js';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const rd = f => { const b = fs.readFileSync(path.join(ROOT, 'data', f)); return parseBin(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
const field = rd('field.bin'), ev = rd('events.bin');
const meta = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'meta.json')));
const t0 = Date.now();
const [L, R] = renderAudio({ ev, field, meta, view: f => makeView(meta.cam, f) });
let pk = 0; for (let n = 0; n < L.length; n++) pk = Math.max(pk, Math.abs(L[n]), Math.abs(R[n]));
console.log('synth', ((Date.now() - t0) / 1000).toFixed(1) + 's', 'peak', pk.toFixed(3));
const raw = path.join(ROOT, 'output', 'audio_raw.wav'), out = path.join(ROOT, 'output', 'audio.wav');
fs.mkdirSync(path.dirname(raw), { recursive: true });
fs.writeFileSync(raw, wav(L, R));
// two-pass loudness normalisation
const LN = 'loudnorm=I=-14:TP=-1.0:LRA=11';
const p1 = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', raw, '-af', LN + ':print_format=json', '-f', 'null', '-'], { encoding: 'utf8' });
const j = JSON.parse(p1.stderr.slice(p1.stderr.lastIndexOf('{'), p1.stderr.lastIndexOf('}') + 1));
console.log('measured', j.input_i, 'LUFS, TP', j.input_tp);
const af = `${LN}:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true,aresample=48000`;
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ar', '48000', '-c:a', 'pcm_s16le', '-t', '45', out]);
const p2 = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
console.log(p2.stderr.split('Summary:')[1]?.replace(/\s+/g, ' ').trim());
