import fs from 'fs';
import path from 'path';

const [,, manifestPath, outPath] = process.argv;
if (!manifestPath || !outPath) {
  console.error('Usage: node src/grouper.mjs <manifest.json> <batches.json>');
  process.exit(1);
}

const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const fpsRender = manifest.fps_render ?? 12;
const maxFrames = manifest.max_frames_per_batch ?? 260;

const batches = [];
let current = null;

const flush = () => {
  if (!current) return;
  const first = current.cutscene_ids[0];
  const last = current.cutscene_ids[current.cutscene_ids.length - 1];
  const idx = String(batches.length + 1).padStart(2, '0');
  current.batch_id = `batch_${idx}`;
  current.folder = `frames/batch_${idx}_${first}-${last}`;
  current.audio_out = `audio/batch_${idx}.wav`;
  batches.push(current);
  current = null;
};

for (const cs of manifest.cutscenes) {
  const frames = Math.max(1, Math.round((cs.duration_sec ?? 0) * fpsRender));
  if (frames > maxFrames) {
    console.warn(`[WARN] ${cs.id} (${frames} frames) exceeds max_frames_per_batch (${maxFrames}); isolating.`);
    flush();
    current = {
      cutscene_ids: [cs.id],
      total_frames: frames,
      total_duration_sec: Number((frames / fpsRender).toFixed(2)),
      cutscenes: [{ ...cs, frames }]
    };
    flush();
    continue;
  }

  if (!current) {
    current = {
      cutscene_ids: [cs.id],
      total_frames: frames,
      total_duration_sec: Number((frames / fpsRender).toFixed(2)),
      cutscenes: [{ ...cs, frames }]
    };
  } else if (current.total_frames + frames <= maxFrames) {
    current.cutscene_ids.push(cs.id);
    current.total_frames += frames;
    current.total_duration_sec = Number((current.total_frames / fpsRender).toFixed(2));
    current.cutscenes.push({ ...cs, frames });
  } else {
    flush();
    current = {
      cutscene_ids: [cs.id],
      total_frames: frames,
      total_duration_sec: Number((frames / fpsRender).toFixed(2)),
      cutscenes: [{ ...cs, frames }]
    };
  }
}
flush();

const result = {
  episode_id: manifest.episode_id,
  fps_render: fpsRender,
  fps_out: manifest.fps_out ?? 24,
  width: manifest.width ?? 720,
  height: manifest.height ?? 1280,
  max_frames_per_batch: maxFrames,
  total_batches: batches.length,
  batches
};

fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(result, null, 2));
console.log(`Generated ${batches.length} batches -> ${outPath}`);
