# Daftar stok suara latar

Cek daftar ini dulu sebelum membuat atau mencari suara baru untuk episode lain. Kalau dipakai, tambahkan episodenya di kolom terakhir.

- **Lokasi file:** Google Drive `kantong-horor/_stok-suara/`. Repo hanya menyimpan daftar ini, resep (`stok-suara/resep.json`), dan skrip (`scripts/stok_suara.py`, `scripts/stok_campur.py`).
- **Sumber:** semuanya dibuat dengan ElevenLabs pada 23 Des 2026. Latar dan tawa memakai `eleven_text_to_sound_v3`, celetukan memakai `eleven_v3` dengan suara dari Voice Library. Bukan rekaman orang atau tempat nyata.
- **Lisensi:** mengikuti paket ElevenLabs Raihan. Pemakaian komersial (video beriklan) perlu paket berbayar. Jenis paketnya belum dicek karena kunci API tidak punya izin membacanya.
- **Kredit:** 838 total, sesuai statistik pemakaian ElevenLabs (658 efek suara, 180 celetukan).
- **Pemeriksaan:** durasi, level, dan nada sudah diukur. Belum ada yang didengar Claude, jadi kejelasan kata perlu dicek telinga.

## Urutan mencari suara
1. **Stok ini dulu.** Kalau sudah ada yang cocok, pakai lagi.
2. **Gratis.** Buat sendiri dengan ffmpeg atau Python (drone, angin, dengung, ketukan sederhana), atau pakai rekaman CC0. Catat sumber dan lisensinya. Dengarkan dari awal, karena rekaman arsip kadang dibuka suara penyiar.
3. **ElevenLabs.** Hanya untuk suara orang berbahasa Indonesia, dan hanya setelah Raihan mengizinkan jumlah kreditnya.

Suara baru yang bisa dipakai ulang disimpan ke `_stok-suara` dan ditambahkan ke daftar ini.

## Siap pakai
Latar: WAV 44,1 kHz stereo, -23 LUFS, puncak di bawah -3 dB, awal dan akhirnya menyambung sehingga bisa diulang. Saat mixing, turunkan ke 18-24 dB di bawah narasi.

| File | Isi | Durasi | Kredit | Dipakai di |
|---|---|---|---|---|
| `anak-main-kampung_v1.wav` | Anak-anak main sore di halaman kampung, ayam, langkah kecil, bola. Celetukan: "Ayo sini! Kejar aku! Tunggu, tunggu!", "Oper sini! Oper!", "Eh, sini dulu!", "Bolanya, bolanya! Giliran aku! Curang, ih!" | 17 dtk | 200 + celetukan | ep02 (A2) |
| `anak-main-kampung_v2.wav` | Anak-anak kejar-kejaran menjelang magrib, jangkrik awal. Celetukan: "Satu, dua, tiga, lari! Kena!", "Gol! Cepat, sembunyi!", "Ayo sini! Kejar aku!" | 17 dtk | 200 + celetukan | - |
| `pasar-tradisional_v1.wav` | Pasar tradisional pagi yang ramai. Celetukan: "Sayurnya, Bu, masih segar! Tiga ikat lima ribu! Boleh, dipilih!", "Berapa sekilo? Aduh, mahal amat. Dua puluh ribu saja, ya?", "Ikan, ikan segar! Belum bisa, Bu, modalnya segitu." | 17 dtk | 200 + celetukan | - |
| `tawa-anak-samar_v1.wav` | Tawa pelan seorang anak dari jauh (sebelumnya `S8_tawa_samar_v2a`), mono | 2,9 dtk | 29 | - |
| `tawa-anak-samar_v2.wav` | Dua tawa pendek bernada lebih tinggi (sebelumnya `S8_tawa_samar_v2b`), mono | 2,9 dtk | 29 | ep02 (S8) |

## Bahan terpisah
Dipakai kalau butuh latar tanpa kata, atau mau menaruh celetukan di waktu lain.

| File | Isi | Durasi | Kredit |
|---|---|---|---|
| `anak-main-kampung_v1_tanpa-celetukan.wav` | Latar v1 tanpa kata | 17 dtk | (termasuk di atas) |
| `anak-main-kampung_v2_tanpa-celetukan.wav` | Latar v2 tanpa kata | 17 dtk | (termasuk di atas) |
| `pasar-tradisional_v1_tanpa-celetukan.wav` | Latar pasar tanpa kata jelas | 17 dtk | (termasuk di atas) |
| `celetuk-anak-ceria.mp3` | "Ayo sini! Kejar aku! Tunggu, tunggu!" (suara Kak Ceria) | 2,9 dtk | 23 |
| `celetuk-anak-damayanti.mp3` | "Bolanya, bolanya! Giliran aku! Curang, ih!" (suara Damayanti) | 4,4 dtk | 26 |
| `celetuk-anak-cahaya.mp3` | "Eh, sini dulu! Satu, dua, tiga, lari! Kena!" (suara Cahaya) | 8,3 dtk | 30 |
| `celetuk-anak-alqis.mp3` | "Oper sini! Oper! Gol! Cepat, sembunyi!" (suara Alqis) | 5,6 dtk | 24 |
| `celetuk-pasar-penjual-ratih.mp3` | "Sayurnya, Bu, masih segar! Tiga ikat lima ribu! Boleh, dipilih!" (suara Ratih) | 4,5 dtk | 30 |
| `celetuk-pasar-pembeli-ningsih.mp3` | "Berapa sekilo? Aduh, mahal amat. Dua puluh ribu saja, ya?" (suara Ningsih) | 5,6 dtk | 23 |
| `celetuk-pasar-penjual-putra.mp3` | "Ikan, ikan segar! Belum bisa, Bu, modalnya segitu." (suara Putra) | 4,4 dtk | 24 |

Celetukan anak aslinya suara dewasa muda. Di latar siap pakai nadanya sudah dinaikkan dan dibuat jauh.
