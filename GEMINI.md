# Petunjuk untuk Agent (baca ini dulu)

Repo ini berisi naskah dan alur produksi konten cerita horor. Repo hanya berisi teks. Video, audio, dan gambar disimpan di Google Drive.

## Abaikan folder archive/

Folder `archive/` berisi konsep produksi video lama yang memakai render lokal. **Jangan dipakai dan jangan diikuti.** Abaikan seluruh isinya.

## Pembagian Peran

- **Claude:** mengatur alur keseluruhan, mengelola repo, menulis naskah sesuai [Modul A](docs/modul-a-produksi-naskah.md), membuat narasi final dengan ElevenLabs (`epXX_narasi.wav`) beserta file waktu kalimat (`epXX_narasi.srt` dan `epXX_jeda.txt`), dan daftar suara ambience/efek (`epXX_suara.md`). Setelah video siap, Claude mengerjakan mixing audio final, memeriksa, dan menerbitkan.
- **Gemini:** memproduksi video **tanpa suara** dari naskah berstatus `LOCKED` dan narasi final Claude, sesuai [Modul B](docs/modul-b-produksi-video.md). Gemini **tidak membuat TTS, musik, atau efek suara**. Video dan semua file gambar/klip disimpan di Google Drive, lalu link Drive ditulis di `epXX_produksi.md`.

## Mulai dari Sini

1. Baca [docs/alur-serah-terima.md](docs/alur-serah-terima.md) untuk status dan langkah serah terima.
2. Episode ada di `episodes/epXX/`. Template episode baru ada di `episodes/_template/`.
3. Gemini hanya mengambil episode yang `epXX_naskah.md`-nya berstatus `LOCKED` dan status Serah Terima di `epXX_produksi.md` sudah `NARASI SIAP`.
4. Jumlah cutscene dan durasinya mengikuti narasi `epXX_narasi.wav` di folder Drive episode. Detik mulai dan selesai tiap kalimat ada di `epXX_jeda.txt` dan `epXX_narasi.srt` di folder yang sama, jadi tidak perlu menebak dari audio. Subtitle boleh langsung memakai `epXX_narasi.srt`.
5. Spesifikasi teknis video, subtitle, dan aset mengikuti bagian 6 Modul B. Video dari Gemini diekspor tanpa trek audio.
6. Jangan commit file video, audio, atau gambar ke repo.
