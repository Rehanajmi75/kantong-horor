// Per-cutscene TTS for Horor Nusantara 2D.
//
//   node src/tts.mjs --episode-dir episodes/ep01 [--voice Damayanti] [--rate 150] [--tail 0.6] [--only cs03]
//
// For every cutscene: speak `narration` (falls back to `caption`) with macOS `say`,
// convert to 48 kHz stereo WAV at cs.audio_path, verify it is non-empty, and measure
// its exact length with ffprobe. Then sync the manifest to the audio:
//   audio_duration_sec  = measured length
//   duration_sec        = max(planned_duration_sec, audio + tail), snapped up to a whole frame
// The first run stores the original value as planned_duration_sec so reruns never drift.
// Any TTS failure stops the run with a non-zero exit (no guessed timestamps).
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execFileSync } from 'child_process';

const args = process.argv.slice(2);
const getArg = (flag, def = null) => {
  const i = args.indexOf(flag);
  return i >= 0 ? args[i + 1] : def;
};

const episodeDir = getArg('--episode-dir', 'episodes/ep01');
const manifestPath = path.join(episodeDir, 'manifest.json');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const tts = manifest.tts ?? {};
const voice = getArg('--voice', tts.voice ?? 'Damayanti');
const rate = Number(getArg('--rate', tts.rate ?? 150));
const tail = Number(getArg('--tail', tts.tail_sec ?? 0.6));
const only = getArg('--only', null);
const fps = manifest.fps_render ?? 12;

const run = (cmd, argv) => execFileSync(cmd, argv, { stdio: ['ignore', 'pipe', 'pipe'] }).toString().trim();
const probeDuration = (file) => Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]));

try {
  run('ffprobe', ['-version']);
} catch {
  console.error('[ERR] ffprobe not found. Install ffmpeg first (brew install ffmpeg).');
  process.exit(1);
}

const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'kh-tts-'));
const report = [];
let failed = false;

for (const cs of manifest.cutscenes) {
  if (only && cs.id !== only) continue;
  const text = (cs.narration ?? cs.caption ?? '').trim();
  const outWav = path.join(episodeDir, cs.audio_path ?? `audio/${cs.id}.wav`);
  fs.mkdirSync(path.dirname(outWav), { recursive: true });

  if (!text) {
    console.error(`[ERR] ${cs.id}: no narration or caption text.`);
    failed = true;
    break;
  }

  const aiff = path.join(tmpDir, `${cs.id}.aiff`);
  try {
    run('say', ['-v', voice, '-r', String(rate), '-o', aiff, text]);
    run('ffmpeg', ['-y', '-v', 'error', '-i', aiff, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', outWav]);
  } catch (e) {
    console.error(`[ERR] ${cs.id}: TTS/convert failed: ${e.stderr?.toString().trim() || e.message}`);
    failed = true;
    break;
  }

  const size = fs.existsSync(outWav) ? fs.statSync(outWav).size : 0;
  const dur = size > 1024 ? probeDuration(outWav) : 0;
  if (!(dur > 0.2)) {
    console.error(`[ERR] ${cs.id}: audio empty or too short (${size} bytes, ${dur}s).`);
    failed = true;
    break;
  }

  if (cs.planned_duration_sec == null) cs.planned_duration_sec = cs.duration_sec;
  const needed = Math.ceil((dur + tail) * fps) / fps;
  const newDur = Number(Math.max(cs.planned_duration_sec, needed).toFixed(4));
  const extended = newDur > cs.planned_duration_sec;
  cs.audio_duration_sec = Number(dur.toFixed(3));
  cs.duration_sec = newDur;
  report.push({ id: cs.id, words: text.split(/\s+/).length, audio: cs.audio_duration_sec, planned: cs.planned_duration_sec, final: newDur, extended });
}

fs.rmSync(tmpDir, { recursive: true, force: true });

if (failed) {
  console.error('[STOP] TTS failed; manifest not updated. Fix the cutscene above and rerun.');
  process.exit(1);
}

manifest.tts = { ...tts, engine: 'macos-say', voice, rate, tail_sec: tail };
fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n');

console.log(`voice=${voice} rate=${rate} tail=${tail}s fps=${fps}`);
for (const r of report) {
  const fill = ((r.audio / r.final) * 100).toFixed(0);
  console.log(`${r.id}  ${String(r.words).padStart(2)} words  audio ${r.audio.toFixed(2)}s  planned ${r.planned}s  -> ${r.final}s  (${fill}% spoken)${r.extended ? '  EXTENDED' : ''}`);
}
const total = manifest.cutscenes.reduce((a, c) => a + c.duration_sec, 0);
console.log(`episode length: ${total.toFixed(2)}s. Rerun the grouper so batches match the new durations.`);
