# Petunjuk untuk Agent (baca ini dulu)

Repo ini berisi naskah dan alur produksi konten cerita horor. Repo hanya berisi teks. Video, audio, dan gambar disimpan di Google Drive.

## Abaikan folder archive/

Folder `archive/` berisi konsep produksi video lama yang memakai render lokal. **Jangan dipakai dan jangan diikuti.** Abaikan seluruh isinya.

## Pembagian Peran

- **Claude:** mengatur alur keseluruhan, mengelola repo, dan menulis naskah sesuai [Modul A](docs/modul-a-produksi-naskah.md). Setelah video siap, Claude memeriksa dan menerbitkan.
- **Gemini:** memproduksi video dari naskah berstatus `LOCKED` sesuai [Modul B](docs/modul-b-produksi-video.md). Video final dan semua file media disimpan di Google Drive, lalu link Drive ditulis di `epXX_produksi.md`.

## Mulai dari Sini

1. Baca [docs/alur-serah-terima.md](docs/alur-serah-terima.md) untuk status dan langkah serah terima.
2. Episode ada di `episodes/epXX/`. Template episode baru ada di `episodes/_template/`.
3. Gemini hanya mengambil episode yang `epXX_naskah.md`-nya berstatus `LOCKED` dan status Serah Terima di `epXX_produksi.md` masih `BELUM`.
4. Spesifikasi teknis video, audio, subtitle, dan aset mengikuti bagian 6 Modul B.
5. Suara narasi memakai TTS bawaan Gemini dan wajib mengikuti Standar Suara Narator di Modul B bagian 2, tahap 1.
6. Jangan commit file video, audio, atau gambar ke repo.
