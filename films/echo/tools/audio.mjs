// Render the soundtrack from the event list → output/audio.wav (48 kHz, −14 LUFS, true peak −1 dB)
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { execFileSync, spawnSync } from 'child_process';


import { renderAudio, SR } from '../src/sound.js';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const t0 = Date.now();
const [L, R] = renderAudio();
function wav(L, R) { const N = L.length, buf = Buffer.alloc(44 + N * 4); buf.write('RIFF', 0); buf.writeUInt32LE(36 + N * 4, 4); buf.write('WAVE', 8); buf.write('fmt ', 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(N * 4, 40); for (let n = 0; n < N; n++) { buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[n])) * 32767), 44 + n * 4); buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[n])) * 32767), 46 + n * 4); } return buf; }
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
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-af', af, '-ar', '48000', '-c:a', 'pcm_s16le', '-t', '38', out]);
const p2 = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], { encoding: 'utf8' });
console.log(p2.stderr.split('Summary:')[1]?.replace(/\s+/g, ' ').trim());
