# Alur Serah Terima per Episode

Dokumen ini usulan awal alur kerja repo `kantong-horor`. Nama folder Drive dan isian status di bawah masih usulan dan boleh diubah.

## Pembagian Peran

| Peran | Pelaku | Pegangan |
| --- | --- | --- |
| Alur keseluruhan, repo, produksi naskah | Claude | [Modul A](modul-a-produksi-naskah.md) |
| Narasi final ElevenLabs dan daftar suara (ambience, efek) | Claude | [Modul B](modul-b-produksi-video.md) tahap 1, `epXX_suara.md` |
| Produksi video tanpa suara dari naskah LOCKED dan narasi final | Agent Gemini | [Modul B](modul-b-produksi-video.md) |
| Mixing audio final, cek hasil, judul, tag, hook, publish | Claude | dokumen ini, bagian 5 |
| Persetujuan naskah, suara narator dan tayang per batch | Raihan | - |

Repo ini hanya berisi teks (naskah, sheet produksi, daftar suara, catatan). File video, audio dan gambar disimpan di Google Drive, bukan di repo.

## 1. Struktur Folder per Episode

Repo:

```
episodes/
  _template/            template kosong, salin untuk episode baru
    epXX_naskah.md
    epXX_produksi.md
    epXX_suara.md
  ep02/
    ep02_naskah.md      ditulis Claude (Modul A)
    ep02_suara.md       ditulis Claude (ambience dan efek)
    ep02_produksi.md    diisi Gemini (Modul B), bagian Serah Terima diisi bersama
```

Google Drive (usulan nama folder, boleh diubah):

```
kantong-horor/
  epXX/
    epXX_narasi.wav               narasi final (Claude)
    epXX_narasi.srt               subtitle, satu cue per kalimat (Claude)
    epXX_jeda.txt                 detik mulai, selesai dan jeda tiap kalimat (Claude)
    suara/                        ambience dan efek (Claude)
    gambar/                       CSxx_ATMOSFER.png, CSxx_HERO.png (Gemini)
    klip/                         CSxx_ATMOSFER.mp4, CSxx_HERO_flow.mp4 (Gemini)
    epXX_video_tanpa_suara.mp4    video + subtitle, tanpa audio (Gemini)
    epXX_final.mp4                video + audio final (Claude)
```

Untuk episode baru, salin `episodes/_template/` ke `episodes/epXX/` dan ganti `XX` di nama file dengan nomor episode.

## 2. Status

Status naskah ditulis di baris `Status:` pada `epXX_naskah.md`:

- `DRAFT`: naskah masih dikerjakan atau menunggu persetujuan Raihan.
- `LOCKED`: naskah sudah disetujui. Setelah LOCKED, isi narasi tidak diubah lagi tanpa persetujuan Raihan.

Status serah terima ditulis di bagian Serah Terima pada `epXX_produksi.md`:

| Status | Artinya | Yang mengubah |
| --- | --- | --- |
| `BELUM` | Naskah belum LOCKED atau narasi belum dibuat | - |
| `NARASI SIAP` | Narasi final, file waktu kalimat (`.srt`, `jeda.txt`) dan daftar suara sudah ada di Drive | Claude |
| `PROSES` | Gemini sedang mengerjakan Modul B | Gemini |
| `VIDEO SIAP` | Video tanpa suara sudah ada di Drive | Gemini |
| `AUDIO FINAL` | Audio sudah di-mix dan digabung jadi `epXX_final.mp4` | Claude |
| `TERBIT` | Sudah tayang | Claude |

Kalau ada masalah, status dikembalikan ke tahap sebelumnya dengan catatan di Catatan Revisi.

## 3. Narasi dan Daftar Suara (Claude)

1. Setelah naskah `LOCKED`, Claude membuat narasi final dengan workflow `.github/workflows/narasi-elevenlabs.yml`, mengikuti Standar Suara Narator di Modul B tahap 1. Suara narator dipilih Raihan dulu dari sampel 5 detik (Meraki atau Naya), lalu dipakai sama untuk semua episode.
2. Claude menulis `epXX_suara.md`: ambience dan efek yang ditautkan ke baris naskah dan detik narasi. Suara gratis CC0 atau bebas royalti dipakai dulu. Suara buatan AI hanya kalau tidak ada yang cocok, dan kreditnya perlu izin Raihan.
3. Claude menaruh `epXX_narasi.wav`, `epXX_narasi.srt`, `epXX_jeda.txt` dan file suara di folder Drive episode, mengisi link Narasi dan Folder Drive, lalu mengubah status menjadi `NARASI SIAP`.

## 4. Produksi Video (Gemini)

1. Gemini mengambil episode dengan naskah `LOCKED` dan status serah terima `NARASI SIAP`.
2. Gemini mengubah status menjadi `PROSES`, lalu mengerjakan 6 tahap Modul B dari narasi final Claude. Detik tiap kalimat dan jedanya dibaca dari `epXX_jeda.txt` dan `epXX_narasi.srt`. Jumlah cutscene mengikuti narasi dan jedanya, tidak dipatok.
3. Gemini mengisi sheet `epXX_produksi.md` (peta CS, kategori HERO/ATMOSFER, prompt HERO, subtitle).
4. Gemini mengekspor `epXX_video_tanpa_suara.mp4` (subtitle ada, audio tidak ada) ke folder Drive episode, mengisi link Video Tanpa Suara, mengubah status menjadi `VIDEO SIAP`, lalu push ke repo.

## 5. Audio Final dan Publish (Claude)

1. Claude mengunduh video tanpa suara, mencocokkan durasinya dengan narasi, lalu mixing narasi, ambience dan efek sesuai Modul B bagian 6 (narasi dominan, latar -18 s/d -24 dB di bawahnya, loudness -14 s/d -16 LUFS).
2. Claude menggabungkan audio dengan video menjadi `epXX_final.mp4`, memeriksanya terhadap Modul B bagian 6, menaruhnya di Drive, mengisi link Video Final, dan mengubah status menjadi `AUDIO FINAL`.
3. Claude menyiapkan judul, tag, deskripsi dan analisis hook, lalu mengirim satu batch ke Raihan untuk disetujui (judul, hook, jam tayang). Tidak ada yang tayang sebelum Raihan bilang ya untuk batch itu.
4. Setelah disetujui, Claude menerbitkan ke YouTube dan Reels, mengisi Link Tayang, dan mengubah status menjadi `TERBIT`.

## 6. Yang Masih Terbuka

- Channel YouTube tujuan (Kantong Kiri atau channel terpisah) diputuskan nanti setelah beberapa video siap.
- Cara publish ke TikTok belum ada, dicari nanti.
- Nama dan struktur folder Drive di atas masih usulan.

## Arsip

Konsep produksi video lama yang memakai render lokal, beserta episode 01 (Palasik, Sumatera Barat), sudah dipindah ke `archive/pipeline-lokal-lama/`. Folder `archive/` tidak dipakai dan harus diabaikan. Episode baru mengikuti alur di dokumen ini.
