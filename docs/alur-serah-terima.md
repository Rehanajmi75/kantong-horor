# Alur Serah Terima per Episode

Dokumen ini usulan awal alur kerja repo `kantong-horor`. Nama folder Drive dan isian status di bawah masih usulan dan boleh diubah.

## Pembagian Peran (untuk sementara)

Keputusan Raihan 22 Des 2026: untuk sementara Gemini menghasilkan semuanya, nanti diperbaiki kalau ada yang kurang pas. Workflow narasi ElevenLabs tidak dipakai untuk sementara.

| Peran | Pelaku | Pegangan |
| --- | --- | --- |
| Alur keseluruhan, repo, produksi naskah, usulan ambience dan efek (`epXX_suara.md`) | Claude | [Modul A](modul-a-produksi-naskah.md) |
| Narasi (TTS Gemini), file waktu kalimat, ambience, efek, subtitle dan video final dari naskah LOCKED | Agent Gemini | [Modul B](modul-b-produksi-video.md) |
| Cek video final, judul, tag, hook, publish | Claude | dokumen ini, bagian 5 |
| Persetujuan naskah, suara narator dan tayang per batch | Raihan | - |

Repo ini hanya berisi teks (naskah, sheet produksi, daftar suara, catatan). File video, audio dan gambar disimpan di Google Drive, bukan di repo.

**Stok suara bersama:** suara latar yang bisa dipakai ulang antar episode (anak main, pasar, tawa anak) ada di Drive `kantong-horor/_stok-suara/`. Cek [daftar stok suara](../stok-suara/daftar-suara.md) dulu sebelum mencari atau membuat suara baru, dan catat episode yang memakainya.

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
    ep02_suara.md       ditulis Claude (usulan ambience dan efek, acuan Gemini)
    ep02_produksi.md    diisi Gemini (Modul B), bagian Serah Terima diisi bersama
```

Google Drive (usulan nama folder, boleh diubah):

```
kantong-horor/
  epXX/
    epXX_narasi.wav               narasi bersih, TTS Gemini (Gemini)
    epXX_narasi.srt               subtitle, satu cue per kalimat (Gemini)
    epXX_jeda.txt                 detik mulai, selesai dan jeda tiap kalimat (Gemini)
    suara/                        ambience dan efek (Gemini)
    gambar/                       CSxx_ATMOSFER.png, CSxx_HERO.png (Gemini)
    klip/                         CSxx_ATMOSFER.mp4, CSxx_HERO_flow.mp4 (Gemini)
    epXX_final.mp4                video + narasi + ambience/efek + subtitle (Gemini)
```

Untuk episode baru, salin `episodes/_template/` ke `episodes/epXX/` dan ganti `XX` di nama file dengan nomor episode.

## 2. Status

Status naskah ditulis di baris `Status:` pada `epXX_naskah.md`:

- `DRAFT`: naskah masih dikerjakan atau menunggu persetujuan Raihan.
- `LOCKED`: naskah sudah disetujui. Setelah LOCKED, isi narasi tidak diubah lagi tanpa persetujuan Raihan.

Status serah terima ditulis di bagian Serah Terima pada `epXX_produksi.md`:

| Status | Artinya | Yang mengubah |
| --- | --- | --- |
| `BELUM` | Naskah belum LOCKED | - |
| `SIAP DIPRODUKSI` | Naskah sudah LOCKED, boleh diambil Gemini | Claude |
| `PROSES` | Gemini sedang mengerjakan Modul B | Gemini |
| `VIDEO SIAP` | `epXX_final.mp4`, narasi, `.srt` dan `jeda.txt` sudah ada di Drive | Gemini |
| `DICEK` | Claude sudah memeriksa video final terhadap Modul B bagian 6, menunggu persetujuan tayang Raihan | Claude |
| `TERBIT` | Sudah tayang | Claude |

Status `NARASI SIAP` dan `AUDIO FINAL` dari alur ElevenLabs tidak dipakai untuk sementara.

Kalau ada masalah, status dikembalikan ke tahap sebelumnya dengan catatan di Catatan Revisi.

## 3. Naskah dan Usulan Suara (Claude)

1. Claude menulis `epXX_naskah.md` sesuai Modul A. Setelah Raihan setuju, statusnya diubah menjadi `LOCKED`, lalu Claude membuat `epXX_produksi.md` dari template dengan status serah terima `SIAP DIPRODUKSI`.
2. Claude menulis `epXX_suara.md`: usulan ambience dan efek yang ditautkan ke baris naskah. Gemini boleh memakainya sebagai acuan saat mencampur audio.

## 4. Produksi Video Final (Gemini)

1. Gemini mengambil episode dengan naskah `LOCKED` dan status serah terima `SIAP DIPRODUKSI`, lalu mengubahnya menjadi `PROSES`.
2. Gemini membuat narasi dengan TTS bawaannya sesuai Standar Suara Narator di Modul B tahap 1, lalu menyimpan `epXX_narasi.wav`, `epXX_narasi.srt` dan `epXX_jeda.txt` di folder Drive episode.
3. Gemini mengerjakan tahap 2–6 Modul B. Jumlah cutscene mengikuti narasi dan jedanya, tidak dipatok. Ambience dan efek dicampur di bawah narasi.
4. Gemini mengisi sheet `epXX_produksi.md` (suara narator, peta CS, kategori HERO/ATMOSFER, prompt HERO, subtitle).
5. Gemini mengekspor `epXX_final.mp4` sesuai Modul B bagian 6 ke folder Drive episode, mengisi link di bagian Serah Terima, mengubah status menjadi `VIDEO SIAP`, lalu push ke repo.

## 5. Cek dan Publish (Claude)

1. Claude mengunduh `epXX_final.mp4` dan memeriksanya terhadap Modul B bagian 6: resolusi, fps, codec, durasi cocok dengan narasi, loudness -14 s/d -16 LUFS, narasi dominan, subtitle di zona aman, video dibuka peta lokasi (Modul B bagian 7), dan isi narasi sama dengan naskah `LOCKED` (dicocokkan dengan `epXX_narasi.srt`).
2. Kalau ada yang tidak sesuai, Claude menulis temuannya di Catatan Revisi dan mengembalikan status ke `PROSES`. Kalau sesuai, status menjadi `DICEK`.
3. Claude menyiapkan judul, tag, deskripsi dan analisis hook, lalu mengirim satu batch ke Raihan untuk disetujui (judul, hook, jam tayang). Tidak ada yang tayang sebelum Raihan bilang ya untuk batch itu.
4. Setelah disetujui, Claude menerbitkan ke YouTube dan Reels, mengisi Link Tayang, dan mengubah status menjadi `TERBIT`.

## 6. Yang Masih Terbuka

- Channel YouTube tujuan (Kantong Kiri atau channel terpisah) diputuskan nanti setelah beberapa video siap.
- Cara publish ke TikTok belum ada, dicari nanti.
- Nama dan struktur folder Drive di atas masih usulan.

## Arsip

Konsep produksi video lama yang memakai render lokal, beserta episode 01 (Palasik, Sumatera Barat), sudah dipindah ke `archive/pipeline-lokal-lama/`. Folder `archive/` tidak dipakai dan harus diabaikan. Episode baru mengikuti alur di dokumen ini.
