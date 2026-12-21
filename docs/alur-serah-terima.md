# Alur Serah Terima per Episode

Dokumen ini usulan awal alur kerja repo `kantong-horor`. Nama folder Drive dan isian status di bawah masih usulan dan boleh diubah.

## Pembagian Peran

| Peran | Pelaku | Pegangan |
| --- | --- | --- |
| Alur keseluruhan, repo, produksi naskah | Claude | [Modul A](modul-a-produksi-naskah.md) |
| Produksi video dari naskah LOCKED sampai MP4 jadi | Agent Gemini | [Modul B](modul-b-produksi-video.md) |
| Cek hasil, judul, tag, hook, publish | Claude | dokumen ini, bagian 4 |
| Persetujuan naskah dan persetujuan tayang per batch | Raihan | - |

Repo ini hanya berisi teks (naskah, sheet produksi, catatan). File video, audio dan gambar hasil produksi disimpan di Google Drive, bukan di repo.

## 1. Struktur Folder per Episode

```
episodes/
  _template/            template kosong, salin untuk episode baru
    epXX_naskah.md
    epXX_produksi.md
  ep02/
    ep02_naskah.md      ditulis Claude (Modul A)
    ep02_produksi.md    diisi Gemini (Modul B)
```

Untuk episode baru, salin `episodes/_template/` ke `episodes/epXX/` dan ganti `XX` di nama file dengan nomor episode.

## 2. Status Naskah (Modul A)

Ditulis di baris `Status:` pada `epXX_naskah.md`.

- `DRAFT`: naskah masih dikerjakan atau menunggu persetujuan Raihan. Gemini tidak mengambil naskah ini.
- `LOCKED`: naskah sudah disetujui dan siap masuk Modul B. Setelah LOCKED, isi narasi tidak diubah lagi tanpa persetujuan Raihan.

## 3. Produksi Video (Modul B)

1. Gemini membaca repo dan mengambil episode yang naskahnya berstatus `LOCKED` dan bagian Serah Terima di `epXX_produksi.md` masih `BELUM`.
2. Gemini mengubah status serah terima menjadi `PROSES`, lalu mengerjakan 6 tahap Modul B. Jumlah cutscene mengikuti narasi dan jeda TTS, tidak dipatok.
3. Gemini mengisi sheet `epXX_produksi.md` sesuai template Modul B (peta CS, kategori HERO/ATMOSFER, prompt HERO, subtitle).
4. Semua file media disimpan di Google Drive. Usulan struktur folder:

   ```
   kantong-horor/
     epXX/
       epXX_final.mp4      video jadi 9:16
       epXX_narasi.wav     audio TTS
       gambar/             CSxx_ATMOSFER.png, CSxx_HERO.png
       klip/               CSxx_ATMOSFER.mp4, CSxx_HERO_flow.mp4
   ```

5. Setelah video jadi, Gemini menulis link Drive folder dan link `epXX_final.mp4` di bagian Serah Terima, lalu mengubah status menjadi `VIDEO SIAP`, dan push ke repo.

## 4. Cek dan Publish (Claude)

1. Claude mengambil episode berstatus `VIDEO SIAP`, mengunduh `epXX_final.mp4` dari link Drive, dan memeriksa video (durasi, urutan CS, sinkron narasi, subtitle, audio dan format) sesuai bagian 6 Modul B, Standar Spesifikasi Teknis Final.
2. Claude menyiapkan judul, tag, deskripsi dan analisis hook.
3. Claude mengirim satu batch ke Raihan untuk disetujui (judul, hook, jam tayang). Tidak ada yang tayang sebelum Raihan bilang ya untuk batch itu.
4. Setelah disetujui, Claude menjadwalkan atau menerbitkan ke YouTube dan Reels, lalu mengisi link tayang di `epXX_produksi.md` dan mengubah status menjadi `TERBIT`.

Status serah terima lengkap: `BELUM` → `PROSES` → `VIDEO SIAP` → `TERBIT`. Kalau Claude menemukan masalah saat cek, status dikembalikan ke `PROSES` dengan catatan revisi di bagian Serah Terima.

## 5. Yang Masih Terbuka

- Channel YouTube tujuan (Kantong Kiri atau channel terpisah) diputuskan nanti setelah beberapa video siap.
- Cara publish ke TikTok belum ada, dicari nanti.
- Nama dan struktur folder Drive di atas masih usulan.

## Catatan Episode Lama

`episodes/ep01/` (Palasik, Sumatera Barat) dan `output/ep01_final.mp4` dibuat sebelum alur ini, memakai renderer lokal lama di Mac (folder `src/` dan skill `horor-nusantara-2d`). Renderer dan skill itu sudah dihapus dari repo karena bertentangan dengan Modul A dan B, tapi masih bisa dilihat di riwayat git (commit `ebfc528`). File ep01 dibiarkan apa adanya dan belum punya `ep01_naskah.md`. Episode mulai ep02 mengikuti alur ini.
