# Rakit video penuh ep02 (2D, tanpa kredit)

Dipakai Claude pada 23 Des 2026 untuk `ep02_final.mp4`. Repo hanya menyimpan teks; gambar, suara, dan video ada di Drive `kantong-horor/ep02/`.

Susunan folder kerja: `r/` (isi folder ini), `in/` (gambar `CS01.png` dst. dari Drive, `A1.wav` … `S8.wav`, `ep02_narasi.wav`), `stok/out/` (dari Drive `_stok-suara`).

1. `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC k.c -o k.so -lm`
2. `python3 mk.py`: gambar CS03, 05, 06, 10, 11 dari potongan gambar AG.
3. `python3 selaras.py ../in/ep02_narasi.wav ep02_naskah.md k02.json`: cari waktu 26 kalimat dari jeda narasi. Diuji pada ep01: awal tiap CS cocok dengan `ep01_jeda` (selisih paling besar 0,1 dtk).
4. Narasi digeser 0,5 dtk (`adelay=500:all=1` → `../in/narasi_pas.wav`), begitu juga `kalimat.json` dan `ucap.json`. `kunci.json` = detik gerak dan efek khusus.
5. `NASKAH=ep02_naskah.md python3 waktu.py kalimat.json`, lalu `python3 sub.py`.
6. `python3 render.py gerak.mp4` (± 5 menit), `python3 mix.py ../in/narasi_pas.wav`, `python3 cekmix.py`.
7. `bash akhir.sh gerak.mp4 mix.wav ep02_final.mp4`: juga membuat salinan ringan `ep02_cek.mp4`.

## Versi 2: dengan pembuka peta

`waktu.json` sekarang punya adegan `peta` (0–6,1 dtk) sebelum `01`; `render.py` memanggil `../peta/petascene.py` (lihat `scripts/peta-pembuka/`). Hanya 385 frame pertama yang dirender ulang: `python3 render.py awal.mp4 0 16.5`, lalu `AWAL=awal.mp4 CEK=ep02_cek_v2.mp4 bash akhir.sh gerak.mp4 mix.wav ep02_final_v2.mp4`. `mix.wav` dan `sub.ass` sama persis dengan versi 1.
