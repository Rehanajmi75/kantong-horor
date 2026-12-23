#!/bin/bash
# bash akhir.sh gerak.mp4 mix.wav KELUAR.mp4   (AWAL=awal.mp4 = ganti 385 frame pertama)   -> video penuh + salinan ringan ${CEK:-ep02_cek.mp4} (< 7,3 MB)
set -e; G=$1; A=$2; O=$3; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$G")
V="ass=sub.ass,format=yuv420p"
ffmpeg -v error -y -i "$G" -i "$A" ${AWAL:+-i "$AWAL"} -filter_complex "$([ -n "$AWAL" ] && echo "[2:v]trim=end_frame=385,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=385,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1,$V[v]" || echo "[0:v]$V[v]")" -map "[v]" -map 1:a -r 24 -c:v libx264 -preset slow -crf 21 -maxrate 9M -bufsize 18M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 44100 -ac 2 -movflags +faststart -shortest "$O"
B=$(python3 -c "print(int((7.2*8e6/$D-68000)/1000))")k
for p in 1 2; do ffmpeg -v error -y -i "$O" -vf scale=720:1280:flags=lanczos -c:v libx264 -preset slow -b:v $B -pass $p -passlogfile /tmp/cek $([ $p = 1 ] && echo "-an -f null /dev/null" || echo "-c:a aac -b:a 64k -movflags +faststart $(dirname $O)/${CEK:-ep02_cek.mp4}"); done
ls -la "$O" "$(dirname $O)/${CEK:-ep02_cek.mp4}"
