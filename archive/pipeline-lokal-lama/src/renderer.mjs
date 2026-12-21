import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { chromium } from 'playwright';

const args = process.argv.slice(2);
const getArg = (flag, def = null) => {
  const i = args.indexOf(flag);
  return i >= 0 ? args[i + 1] : def;
};
const hasFlag = (flag) => args.includes(flag);

const episodeDir = getArg('--episode-dir', 'episodes/ep01');
const batchesPath = path.join(episodeDir, 'batches.json');
const manifestPath = path.join(episodeDir, 'manifest.json');

const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const batchesData = JSON.parse(fs.readFileSync(batchesPath, 'utf8'));

const dryRun = hasFlag('--dry-run');
const keyframeOnly = hasFlag('--keyframe-only');
const resume = hasFlag('--resume');
const targetBatch = getArg('--batch', null);

const isValidPng = (filePath) => {
  if (!fs.existsSync(filePath)) return false;
  const stat = fs.statSync(filePath);
  if (stat.size < 100) return false;
  const fd = fs.openSync(filePath, 'r');
  const buf = Buffer.alloc(8);
  fs.readSync(fd, buf, 0, 8, 0);
  fs.closeSync(fd);
  return buf.equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]));
};

const selectedBatches = targetBatch
  ? batchesData.batches.filter((b) => b.batch_id === targetBatch || b.batch_id === `batch_${String(targetBatch).padStart(2, '0')}`)
  : batchesData.batches;

if (dryRun) {
  console.log(JSON.stringify(selectedBatches.map((b) => ({
    batch_id: b.batch_id,
    cutscene_ids: b.cutscene_ids,
    total_frames: b.total_frames,
    folder: b.folder
  })), null, 2));
  process.exit(0);
}

const width = manifest.width ?? 720;
const height = manifest.height ?? 1280;
const restartEvery = manifest.restart_browser_every ?? 60;
const safe = manifest.safe_zone ?? { left: 80, right: 80, top: 160, bottom: 160 };

const scenesPath = fileURLToPath(new URL('./scenes.js', import.meta.url));
const htmlContent = `<!doctype html><html><body style="margin:0;background:#09090b;overflow:hidden;">
<canvas id="c" width="${width}" height="${height}"></canvas></body></html>`;

let browser = null;
let page = null;
const launchBrowser = async () => {
  if (browser) await browser.close().catch(() => {});
  browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const context = await browser.newContext({ viewport: { width, height } });
  page = await context.newPage();
  await page.setContent(htmlContent);
  await page.addScriptTag({ path: scenesPath });
};

await launchBrowser();
let framesSinceRestart = 0;

for (const batch of selectedBatches) {
  const outDir = path.resolve(batch.folder);
  fs.mkdirSync(outDir, { recursive: true });

  const frameSpecs = [];
  let globalIdx = 1;
  for (const cs of batch.cutscenes) {
    const peakFrame = Math.max(1, Math.min(cs.frames, Math.round(cs.frames * (cs.visual_params?.peak_ratio ?? 0.6))));
    for (let f = 0; f < cs.frames; f++) {
      const frameNum = globalIdx++;
      const isPeak = (f + 1) === peakFrame;
      if (!keyframeOnly || isPeak) {
        frameSpecs.push({
          file: path.join(outDir, keyframeOnly ? `keyframe_${cs.id}.png` : `frame_${String(frameNum).padStart(5, '0')}.png`),
          cs,
          localFrame: f,
          totalFrames: cs.frames
        });
      }
    }
  }

  for (const spec of frameSpecs) {
    if (resume && !keyframeOnly && isValidPng(spec.file)) continue;
    if (framesSinceRestart >= restartEvery) {
      await launchBrowser();
      framesSinceRestart = 0;
    }
    await page.evaluate((state) => window.renderFrame(state), {
      width,
      height,
      palette: manifest.palette,
      province: manifest.province,
      seed: manifest.seed ?? 1,
      fps: manifest.fps_render ?? 12,
      cs: spec.cs,
      localFrame: spec.localFrame,
      totalFrames: spec.totalFrames,
      safe
    });
    await page.screenshot({ path: spec.file, type: 'png' });
    framesSinceRestart++;
  }
  console.log(`Batch ${batch.batch_id} done (${frameSpecs.length} PNGs).`);
}

if (browser) await browser.close().catch(() => {});
