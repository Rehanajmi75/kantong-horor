# Prompt untuk Agent Gemini

Dua prompt ini dipakai ulang untuk setiap episode. Ganti `epXX` dengan nomor episode (misalnya `ep02`). Prompt 1 dijalankan setelah naskah `LOCKED` dan file episode ada di folder Drive. Prompt 2 dijalankan setelah Raihan mengecek hasil tahap 4.

## Prompt 1 — Tahap 0–4 (narasi, peta CS, gambar)

```
Kerjakan episode epXX dari folder Drive kantong-horor/epXX/. Jangan berhenti di pertanyaan opsi dan jangan minta konfirmasi, kecuali di TITIK HENTI di bawah.

0. Baca epXX_naskah.md (harus LOCKED) dan epXX_suara.md dari folder Drive epXX. Ubah status di epXX_produksi.md menjadi PROSES.

1. NARASI: pakai TTS bawaanmu dengan karakter suara yang sama seperti ep01 (perempuan Indonesia, pelan, rendah, muram, setengah berbisik), jeda natural di setiap baris kosong naskah. Hasilkan epXX_narasi.wav (narasi saja, tanpa latar), epXX_jeda.txt (detik mulai, selesai, dan jeda tiap kalimat), dan epXX_narasi.srt. Kalau TTS tidak bisa merender file di sesi ini, tulis alasannya di epXX_produksi.md lalu lanjut ke poin 2.

2. PETA CS: susun Style Bible singkat satu dunia (9:16, tanpa teks, tanpa darah/gore). Petakan cutscene dari jeda narasi, jumlahnya mengikuti cerita, bukan angka tetap. Video WAJIB dibuka CS00_PETA (Modul B bagian 7): zoom in terus dari peta Indonesia ke titik lokasi cerita, 5–7 detik, narasi tetap berjalan di atasnya; tulis label "EPISODE XX: PROVINSI" dan koordinat titiknya. Nilai tiap CS: [HERO — Google Flow] atau [ATMOSFER — 2D gratis]. Tulis estimasi kredit Flow (jumlah HERO x 10). Cocokkan patokan waktu A1–A6 dan S1–S8 di epXX_suara.md dengan detik narasi.

3. GAMBAR: generate semua gambar kunci 9:16 (CS01_ATMOSFER.png, CS05_HERO.png, dst.). Cek konsistensi gaya semua gambar dan buat ulang yang melenceng. Tulis prompt Image-to-Video 5 unsur untuk setiap CS HERO.

4. SIMPAN: semua file masuk folder Drive epXX (gambar ke subfolder gambar, audio ke subfolder suara). Perbarui epXX_produksi.md dengan Style Bible, tabel peta CS, prompt HERO, estimasi kredit, dan nama suara yang dipakai.

TITIK HENTI: setelah poin 4, berhenti dan laporkan. Jangan memakai kredit Google Flow sebelum saya setujui uji 1 CS HERO paling krusial.
```

## Prompt 2 — Tahap 5–6 (Flow, rakit, final)

```
Lanjutkan episode epXX dari folder Drive kantong-horor/epXX/. Gambar kunci, peta CS, dan prompt HERO di epXX_produksi.md sudah saya setujui.

5A. UJI 1 HERO: jalankan hanya 1 CS HERO paling krusial di Google Flow (Image-to-Video, Output Count = 1, Veo 3.1 Lite 720p, 8 detik, suara bawaan klip dimatikan). Simpan sebagai CSXX_HERO_flow.mp4 di subfolder klip.
TITIK HENTI: berhenti dan laporkan hasilnya. Jangan lanjut ke HERO lain sebelum saya setujui.

5B. Setelah saya setujui uji HERO: jalankan CS HERO sisanya dengan pengaturan yang sama. Buat semua CS ATMOSFER dengan gerak kamera pelan dan lapisan kabut, hujan, debu, atau kedip cahaya, 24 fps, durasi persis mengikuti rentang narasinya. Simpan semua klip di subfolder klip.

6. RAKIT:
- Buka video dengan CS00_PETA sesuai Modul B bagian 7: peta tinta kuno dari data peta asli (bukan gambar AI), kamera zoom in terus dari seluruh Indonesia sampai ke titik lokasi, cahaya merah di daerahnya, label "EPISODE XX: PROVINSI". Kalau klipnya belum ada, minta Claude membuatnya.
- Susun semua CS berurutan mengikuti epXX_jeda.txt, cross-fade 0,5–0,7 detik, fade-in awal 0,5–1 detik, fade-out akhir 1,5–2 detik.
- Pasang narasi, lalu ambience dan efek sesuai patokan waktu di epXX_suara.md. Ambience dan efek tipis, sekitar -18 sampai -24 dB di bawah narasi.
- Pasang subtitle dari epXX_narasi.srt: sepertiga bawah, minimal 160 px di atas tepi bawah, margin kiri-kanan 64–80 px, maksimal 2 baris, font sans-serif tebal dengan latar gelap tipis.
- Ekspor epXX_final.mp4: 9:16 (720x1280 atau 1080x1920), H.264 yuv420p, 24 fps konstan, CRF 20–24, +faststart, AAC 44,1 kHz, loudness -14 sampai -16 LUFS.
- Simpan epXX_final.mp4 di folder Drive epXX. Perbarui epXX_produksi.md dengan daftar klip, kredit Flow yang benar-benar terpakai, dan link file final. Ubah status menjadi VIDEO SIAP.
```
