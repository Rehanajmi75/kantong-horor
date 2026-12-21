// Build one WAV per batch for merge.sh.
//
//   node src/batch_audio.mjs --episode-dir episodes/ep01
//
// Each cutscene's WAV is padded with silence (or trimmed) to exactly frames / fps_render
// seconds, the same length its frames occupy, then the cutscenes are joined in order
// into <episode-dir>/<batch.audio_out> (audio/batch_XX.wav). Keeping every cutscene to
// its frame length is what holds narration and cuts in sync after merging.
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const args = process.argv.slice(2);
const i = args.indexOf('--episode-dir');
const episodeDir = i >= 0 ? args[i + 1] : 'episodes/ep01';
const batches = JSON.parse(fs.readFileSync(path.join(episodeDir, 'batches.json'), 'utf8'));
const fps = batches.fps_render ?? 12;

const probe = (file) =>
  Number(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).toString().trim());

for (const b of batches.batches) {
  const inputs = [];
  const chains = [];
  b.cutscenes.forEach((cs, k) => {
    const wav = path.join(episodeDir, cs.audio_path ?? `audio/${cs.id}.wav`);
    if (!fs.existsSync(wav)) {
      console.error(`[ERR] ${b.batch_id}: missing ${wav}. Run src/tts.mjs first.`);
      process.exit(1);
    }
    const d = (cs.frames / fps).toFixed(6);
    inputs.push('-i', wav);
    chains.push(`[${k}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=${d},atrim=0:${d}[a${k}]`);
  });
  const labels = b.cutscenes.map((_, k) => `[a${k}]`).join('');
  const filter = `${chains.join(';')};${labels}concat=n=${b.cutscenes.length}:v=0:a=1[out]`;
  const out = path.join(episodeDir, b.audio_out);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  execFileSync('ffmpeg', ['-y', '-v', 'error', ...inputs, '-filter_complex', filter, '-map', '[out]', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s16le', out]);
  const got = probe(out);
  const want = b.total_frames / fps;
  const ok = Math.abs(got - want) < 0.02;
  console.log(`${b.batch_id}  ${b.cutscene_ids.join(',')}  ${got.toFixed(3)}s (frames ${want.toFixed(3)}s) ${ok ? 'OK' : 'MISMATCH'}`);
  if (!ok) process.exitCode = 1;
}
