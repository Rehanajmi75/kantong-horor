# Petunjuk untuk Agent (baca ini dulu)

Repo ini berisi naskah dan alur produksi konten cerita horor. Repo hanya berisi teks. Video, audio, dan gambar disimpan di Google Drive.

**Melanjutkan dari akun baru atau tanpa riwayat chat?** Baca [docs/serah-terima-akun.md](docs/serah-terima-akun.md) dulu. Di sana ada status sebenarnya per episode, dan pembagian kerja yang terjadi di ep02 (berbeda dari bagian Pembagian Peran di bawah).

## Abaikan folder archive/

Folder `archive/` berisi konsep produksi video lama yang memakai render lokal. **Jangan dipakai dan jangan diikuti.** Abaikan seluruh isinya.

## Pembagian Peran (untuk sementara)

Keputusan Raihan 22 Des 2026: untuk sementara Gemini menghasilkan semuanya, nanti diperbaiki kalau ada yang kurang pas.

- **Claude:** mengatur alur keseluruhan, mengelola repo, menulis naskah sesuai [Modul A](docs/modul-a-produksi-naskah.md) dan daftar usulan ambience/efek (`epXX_suara.md`, boleh dipakai Gemini sebagai acuan). Setelah video final siap, Claude memeriksanya terhadap bagian 6 Modul B, lalu menerbitkan setelah Raihan setuju.
- **Gemini:** dari naskah berstatus `LOCKED`, membuat narasi dengan TTS bawaannya (perempuan, Bahasa Indonesia, pelan dan muram, suara sama dengan audio ep01 Palasik), file waktu kalimat (`epXX_narasi.srt` dan `epXX_jeda.txt`), ambience, efek suara, subtitle dan video final `epXX_final.mp4`, sesuai [Modul B](docs/modul-b-produksi-video.md). Semua file disimpan di Google Drive, lalu link Drive ditulis di `epXX_produksi.md`.
- Workflow narasi ElevenLabs (`.github/workflows/narasi-elevenlabs.yml`) **tidak dipakai untuk sementara**.

## Mulai dari Sini

1. Baca [docs/alur-serah-terima.md](docs/alur-serah-terima.md) untuk status dan langkah serah terima.
   Prompt kerja per episode ada di [docs/prompt-gemini.md](docs/prompt-gemini.md): Prompt 1 untuk tahap 0–4, Prompt 2 untuk tahap 5–6.
2. Episode ada di `episodes/epXX/`. Template episode baru ada di `episodes/_template/`.
3. Gemini hanya mengambil episode yang `epXX_naskah.md`-nya berstatus `LOCKED`.
4. Buat narasi dulu, lalu simpan `epXX_narasi.wav`, `epXX_narasi.srt` dan `epXX_jeda.txt` di folder Drive episode. Jumlah cutscene dan durasinya mengikuti narasi itu. Subtitle boleh langsung memakai `epXX_narasi.srt`.
5. Spesifikasi teknis video, audio, subtitle, dan aset mengikuti bagian 6 Modul B.
6. Jangan commit file video, audio, atau gambar ke repo.
