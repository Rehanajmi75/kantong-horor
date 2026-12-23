# kantong-horor

Repo naskah dan alur produksi konten cerita horor (Shorts dan video panjang). Repo ini hanya berisi teks. Video, audio dan gambar disimpan di Google Drive.

- [Modul A: Produksi Naskah](docs/modul-a-produksi-naskah.md), dikerjakan Claude
- [Modul B: Produksi Video](docs/modul-b-produksi-video.md), untuk sementara narasi, ambience, efek dan video final dikerjakan agent Gemini dari naskah LOCKED
- **[Serah Terima Akun](docs/serah-terima-akun.md)**, baca ini dulu kalau melanjutkan dari akun baru: status sebenarnya, letak file, akses, dan langkah berikutnya
- [Alur Serah Terima per Episode](docs/alur-serah-terima.md), status, folder Drive dan langkah publish
- [Stok Suara Latar](stok-suara/daftar-suara.md), suara yang bisa dipakai ulang di episode mana pun, file di Drive `_stok-suara`
- [Prompt untuk Gemini](docs/prompt-gemini.md), dua prompt yang dipakai ulang tiap episode (tahap 0–4 dan tahap 5–6)
- Template episode baru: `episodes/_template/` (naskah, produksi, daftar suara)

Agent membaca [AGENTS.md](AGENTS.md) atau [GEMINI.md](GEMINI.md) lebih dulu.

Folder `archive/` berisi konsep produksi lokal lama dan episode 01. Arsip itu tidak dipakai dan harus diabaikan.

## Narasi ElevenLabs (tidak dipakai untuk sementara)

Untuk sementara narasi dibuat Gemini dengan TTS bawaannya (keputusan Raihan 22 Des 2026). Workflow di bawah disimpan untuk dipakai lagi nanti.

Narasi final dibuat Claude dengan workflow manual `.github/workflows/narasi-elevenlabs.yml` (mode `sampel` untuk memilih suara, mode `penuh` untuk narasi utuh). Hasilnya WAV 44,1 kHz sebagai artifact GitHub Actions, tidak pernah masuk repo. Mode `penuh` juga membuat `epXX_narasi.srt` dan `epXX_jeda.txt` (detik tiap kalimat dari endpoint ElevenLabs with-timestamps), yang ditaruh di folder Drive episode bersama WAV-nya.

Workflow ini butuh kunci ElevenLabs yang disimpan sebagai secret repo. Cara menambahkannya (cukup sekali):

1. Buka repo ini di GitHub, lalu **Settings** → **Secrets and variables** → **Actions**.
2. Tekan **New repository secret**.
3. Isi Name `ELEVENLABS_API_KEY` dan Secret dengan kunci API ElevenLabs, lalu **Add secret**.

Kunci hanya dibaca workflow dan tidak pernah ditampilkan.
