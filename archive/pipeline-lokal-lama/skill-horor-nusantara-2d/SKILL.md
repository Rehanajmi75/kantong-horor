---
name: horor-nusantara-2d
description: Produce 60-second 2D animated short-form horror episodes about Indonesian province ghosts and folklore in vertical 9:16 format using cutscene-grouped multi-batch CPU-safe rendering, per-cutscene TTS, and ffmpeg stitching. Use when planning scripts, storyboards, prompts, or render pipelines for the Indonesian horror anthology series.
---

# Horor Nusantara 2D

Create consistent, CPU-friendly 60-second 2D animated short-form horror episodes based on ghosts, myths, and folklore from Indonesian provinces.

## When to Use

- Writing narration scripts, cutscene lists, or storyboards for 60-second province horror episodes
- Generating or adapting HTML5 Canvas or SVG/JS prompts for cutscene-based batch rendering
- Enforcing GPU-less rendering constraints, 10-minute command timeouts, per-cutscene TTS, and ffmpeg merge rules

## Workflow

1. Confirm only the episode-specific inputs before drafting or rendering:
   - Target province and local ghost or folklore legend (offer 3 options or accept user input)
   - Visual style preset (silhouette and fog, noir horror comic, or dark parchment folklore)
   - Color mood (blood red and black, moss green and night fog, or dim sepia dusk)
   - Narration mode (deep male voice, quiet female voice, or text-only with ambient cues)

2. Plan the episode as discrete cutscenes (e.g., 8-12 cutscenes totaling ~60 seconds) and group into batches at natural shot boundaries:
   - Never split a single cutscene or narration sentence across batches
   - Cap each batch by CPU budget (default max_frames_per_batch: 260 at 12 fps), snapping to the nearest cutscene end
   - Keep the signature province intro in Batch 1 and the folklore takeaway plus comment hook at the end of the final batch

3. Generate audio per cutscene before rendering frames:
   - Synthesize TTS per cutscene, verify non-empty audio, and measure exact durations
   - Sync scene cuts, visual cues, and captions to each cutscene audio duration
   - Stop and report if TTS fails instead of guessing timestamps

4. Render each batch with CPU-safe defaults:
   - Save PNG frames into cutscene-indexed folders (e.g., frames/batch_01_cs01-03) for resumable retries
   - Use one headless browser instance and restart every 60 frames
   - Render one peak keyframe per batch for visual review before full batch capture
   - Keep safe margins of at least 80px left/right and 160px top/bottom

5. Convert and merge with ffmpeg:
   - Convert each batch from 12 fps to 24 fps MP4 paired with its concatenated batch audio
   - Concatenate parts using uniform codec, resolution (720x1280), pixel format, and audio sample rate

## Gotchas

- Avoid heavy particle systems, stacked blur filters, backdrop blur, or detailed cartoon anatomy that stall CPU rendering.
- Use radial vignette gradients and slow camera motion to simulate fog and dread.
- Lock visual seeds, typography, border colors, and camera framing across batches.
