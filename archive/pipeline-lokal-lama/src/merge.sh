#!/usr/bin/env bash
set -euo pipefail

EP_DIR="${1:-episodes/ep01}"
BATCHES_JSON="$EP_DIR/batches.json"
PARTS_DIR="parts"
OUT_MP4="output/${EP_DIR##*/}_final.mp4"

mkdir -p "$PARTS_DIR" "$(dirname "$OUT_MP4")"

FPS_RENDER=$(node -e "const d=require('./$BATCHES_JSON'); console.log(d.fps_render ?? 12);")
FPS_OUT=$(node -e "const d=require('./$BATCHES_JSON'); console.log(d.fps_out ?? 24);")

BATCH_COUNT=$(node -e "const d=require('./$BATCHES_JSON'); console.log(d.batches.length);")
LIST_FILE="$PARTS_DIR/concat_list.txt"
: > "$LIST_FILE"

for ((i=0; i<BATCH_COUNT; i++)); do
  BATCH_ID=$(node -e "const d=require('./$BATCHES_JSON'); console.log(d.batches[$i].batch_id);")
  FOLDER=$(node -e "const d=require('./$BATCHES_JSON'); console.log(d.batches[$i].folder);")
  AUDIO_FILE="$EP_DIR/audio/${BATCH_ID}.wav"
  PART_OUT="$PARTS_DIR/${BATCH_ID}.mp4"

  if [ -f "$AUDIO_FILE" ]; then
    ffmpeg -y -framerate "$FPS_RENDER" -i "$FOLDER/frame_%05d.png" -i "$AUDIO_FILE" \
      -r "$FPS_OUT" -vf "scale=720:1280,format=yuv420p" \
      -c:v libx264 -preset veryfast -crf 23 -c:a aac -ar 48000 -ac 2 -shortest "$PART_OUT"
  else
    ffmpeg -y -framerate "$FPS_RENDER" -i "$FOLDER/frame_%05d.png" \
      -r "$FPS_OUT" -vf "scale=720:1280,format=yuv420p" \
      -c:v libx264 -preset veryfast -crf 23 -an "$PART_OUT"
  fi

  echo "file '$(pwd)/$PART_OUT'" >> "$LIST_FILE"
done

ffmpeg -y -f concat -safe 0 -i "$LIST_FILE" -c:v libx264 -preset veryfast -crf 23 -c:a aac -ar 48000 -ac 2 "$OUT_MP4"
echo "Merged -> $OUT_MP4"
