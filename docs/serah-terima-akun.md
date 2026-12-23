# Serah Terima Akun: Kantong Horor

Untuk Claude (atau agent lain) yang melanjutkan proyek ini dari akun baru tanpa riwayat chat. Ditulis 23 Des 2026 dari isi repo, Google Drive, dan uji rakit ulang ep02.

Dokumen ini berbeda dari [alur-serah-terima.md](alur-serah-terima.md), yang mengatur serah terima **per episode** antara Claude, Gemini, dan Raihan.

Tanda yang dipakai: **[dugaan]** = disimpulkan, belum dipastikan. **[belum dicek]** = tidak bisa diperiksa saat dokumen ini ditulis. Selain itu sudah dilihat langsung di repo atau Drive.

## 1. Ringkasan

- **Proyek:** seri video pendek vertikal "Horor Nusantara", satu cerita rakyat per provinsi, narasi perempuan berbahasa Indonesia, gambar tinta dan cat air 2D.
- **Repo ini:** hanya teks (naskah, sheet produksi, skrip). Video, audio, dan gambar ada di Google Drive, folder `kantong-horor`.
- **Posisi terakhir:** ep01 dan ep02 sudah jadi video. Tidak ada catatan bahwa salah satunya sudah tayang. ep03 belum dimulai.
- **Yang hilang:** file ep02 versi 1080p dan data peta pembuka (`peta_data.npz`). Lihat bagian 6.

### Urutan baca
1. Dokumen ini.
2. [AGENTS.md](../AGENTS.md), dengan koreksi peran di bagian 3.
3. [Modul A](modul-a-produksi-naskah.md) untuk naskah, [Modul B](modul-b-produksi-video.md) untuk video (bagian 6 spesifikasi, bagian 7 pembuka peta).
4. `episodes/ep02/ep02_produksi.md`, contoh episode paling lengkap.

Folder `archive/` adalah konsep lama. Abaikan, termasuk `ep01_final.mp4` di dalamnya: itu bukan versi yang dipakai.

## 2. Status per episode

| Episode | Naskah | Video | Tayang |
|---|---|---|---|
| **ep01 Palasik** (Sumatera Barat) | LOCKED, 22 Des | Ada di Drive: `ep01/ep01_final.mp4` (48,7 MB, 22 Des) | Tidak ada link tayang |
| **ep02 Indalau** (Kalimantan Utara) | LOCKED, 23 Des | VIDEO SIAP. Di Drive hanya versi cek 720p: `ep02/ep02_cek_v2.mp4` | Tidak ada link tayang |
| **ep03 dst.** | Belum ada | - | - |

**ep01**
- `ep01_produksi.md` di repo masih kosong dan bertuliskan `SIAP DIPRODUKSI`. Itu ketinggalan. Sheet yang terisi ada di Drive: `ep01_produksi_V2` dan `ep01_panduan_rakit_final`.
- Video final belum tercatat diperiksa terhadap Modul B bagian 6 **[belum dicek]**: filenya melebihi batas unduh 10 MB konektor Drive.
- Ada `ep01_thumbnail.jpg`. Draf judul, deskripsi, dan tag tidak ditemukan.
- `ep01_narasi.srt` dan file ambience/efek ep01 tidak ada di Drive.

**ep02**
- Dirakit Claude 23 Des tanpa kredit Google Flow: 113,3 detik, 1080×1920, 24 fps, -15,6 LUFS menurut catatan. Versi 2 memakai pembuka peta Tarakan.
- `ep02_final_v2.mp4` (1080p, 47,3 MB) dicatat ada di "folder berkas channel". File itu tidak ada di Drive maupun di akun baru, jadi kemungkinan hanya ada di akun Claude lama **[dugaan]**.
- Status belum `DICEK`. Persetujuan Raihan atas video akhir tidak tercatat.
- Draf publikasi: `ep02/ep02_publikasi-draf.md` di Drive, dengan thumbnail A dan B. **Belum disetujui.**
- `CS04` masih gambar v1. Raihan meminta sudut baru setelah kuota gambar reset (perkiraan 29–30 Des). Setelah itu Raihan meminta video dirakit dengan gambar yang ada, jadi tanyakan apakah penggantian ini masih perlu.
- Beberapa baris di `ep02_produksi.md` dan `ep02_suara.md` ketinggalan: antrean Flow, "belum ada (429)", dan "narasi belum diunggah". Kesebelas gambar dan narasinya sudah ada di Drive.

**Cadangan:** `episodes/_cadangan/kuntilanak-pontianak/` (Kalimantan Barat), 168 kata, DRAFT.

## 3. Siapa mengerjakan apa

`AGENTS.md`, `GEMINI.md`, README, dan Modul B masih menulis pembagian 22 Des: Gemini membuat semuanya. Praktik terakhir di ep02 (23 Des) berbeda:

| Bagian | Tertulis (22 Des) | Terjadi di ep02 (23 Des) |
|---|---|---|
| Naskah dan daftar suara | Claude | Claude |
| Narasi | Gemini | Raihan, di Gemini web, suara `Kore` |
| Waktu kalimat (`jeda.txt`, `srt`) | Gemini | Claude, dihitung dari audio narasi |
| Gambar | Gemini | 6 oleh Antigravity (agent Gemini), 5 dirakit Claude |
| Ambience dan efek | Gemini | 9 CC0 oleh Antigravity, 2 ElevenLabs lewat workflow repo |
| Rakit video, subtitle, pembuka peta | Gemini | Claude, dengan skrip di repo |
| Persetujuan naskah, suara, tayang | Raihan | Raihan |

Belum ada keputusan tertulis bahwa pembagian ep02 berlaku untuk episode berikutnya. **Tanyakan ke Raihan sebelum ep03.**

## 4. Keputusan Raihan

| Tanggal | Keputusan |
|---|---|
| 22 Des | Untuk sementara Gemini membuat narasi, audio, dan video. Narasi ElevenLabs tidak dipakai. |
| 22 Des | Naskah ep01 dikunci. |
| 23 Des | ep02 memakai Indalau. Kuntilanak Pontianak menjadi cadangan. Naskah ep02 dikunci. |
| 23 Des | Suara narator `Kore`, menggantikan catatan `Leda`. |
| 23 Des | Jangan pakai ComfyUI lokal untuk gambar. |
| 23 Des | ep02: `A2` dan `S8` memakai suara ElevenLabs pilihannya, bukan file lama. |
| 23 Des | ep02 dirakit penuh dengan gerak 2D, tanpa kredit Flow. |
| 23 Des | Pembuka peta lokasi wajib di setiap episode (Modul B bagian 7). |
| 23 Des | Setiap video final disertai salinan cek di bawah 10 MB. |

**Aturan yang tetap berlaku**
- Naskah `LOCKED` tidak diubah tanpa persetujuan Raihan.
- Tidak ada yang tayang sebelum Raihan menyetujui judul, hook, dan jam tayangnya.
- Kredit ElevenLabs dan Google Flow dipakai hanya setelah Raihan mengizinkan jumlahnya.
- Jangan commit video, audio, atau gambar.
- Tanpa darah atau gore. Tidak menjelekkan suku, agama, atau daerah.

## 5. Letak semua bahan

**Google Drive `kantong-horor/`** (cari nama foldernya di Drive; link per file ep02 ada di `ep02_produksi.md` dan `ep02_suara.md`)

| Folder | Isi |
|---|---|
| `ep01/` | Video final, thumbnail, sheet V2, panduan rakit, `gambar/` (10), `klip/` (4 HERO), `suara/` (narasi dan jeda) |
| `ep02/` | Video cek v1 dan v2, sampel, draf publikasi, thumbnail A dan B, `gambar/` (11), `suara/` (narasi, jeda, srt, ambience, efek). `klip/` kosong |
| `_stok-suara/` | Suara yang bisa dipakai ulang. Daftarnya di [stok-suara/daftar-suara.md](../stok-suara/daftar-suara.md) |
| `ep03/` – `ep11/`, `_template/` | Folder kosong siap pakai |
| `daftar-provinsi-horor.xlsx` | Daftar kandidat. Versi teksnya [daftar-provinsi.md](daftar-provinsi.md) |

File dengan akhiran `_LAMA_jangan-dipakai`, `A2_sore_kampung.wav`, dan `S8_tawa_samar.wav` tidak dipakai lagi. Salinan naskah dan sheet di Drive bisa ketinggalan; yang berlaku adalah repo.

**Repo**

| Lokasi | Isi |
|---|---|
| `scripts/render-2d/ep02-penuh/` | Skrip rakit video ep02 |
| `scripts/peta-pembuka/` | Skrip pembuka peta, tanpa data petanya |
| `scripts/stok_suara.py`, `stok_campur.py`, `sfx_elevenlabs.py`, `narasi_elevenlabs.py` | Suara ElevenLabs |
| `.github/workflows/narasi-elevenlabs.yml` | Menjalankan skrip ElevenLabs. Mode narasi tidak dipakai, mode efek dan stok dipakai 23 Des |

**Branch:** `main` memuat semua pekerjaan sampai 23 Des 2026. Branch `claude/project-thread-*` sudah termasuk di dalamnya dan tidak perlu dibaca.

## 6. Merakit ulang ep02 1080p

**Hasil uji 23 Des 2026: bisa, tetapi tanpa pembuka peta.** Semua gambar, narasi, dan suara diunduh dari Drive, lalu seluruh langkah di bawah dijalankan sampai selesai. Hasilnya 1080×1920, 24 fps, 113,3 detik, -15,6 LUFS, 47,3 MB. Di luar pembuka, gambar yang dibandingkan cocok dengan `ep02_cek_v2.mp4`. Bagian peta (0–6,1 detik) gagal karena datanya tidak ada; bagian itu diisi `CS01`, sehingga belum memenuhi aturan pembuka peta.

### Bahan
Semua dari Drive, disalin dengan nama ini:

| Tujuan | Sumber di Drive |
|---|---|
| `in/CS01.png`, `CS02`, `CS04`, `CS07`, `CS08`, `CS09` | `ep02/gambar/CSxx_*.png` |
| `in/A1.wav`, `A3.wav`, `A5.wav` | `ep02/suara/A1_drone`, `A3_malam_hutan`, `A5_subuh` |
| `in/S1.wav`, `S2`, `S3`, `S4`, `S5`, `S7` | `ep02/suara/Sx_*.wav` |
| `in/ep02_narasi.wav` | `ep02/suara/` |
| `stok/out/anak-main-kampung_v1.wav`, `tawa-anak-samar_v2.wav` | `_stok-suara/` |

`CS03`, `05`, `06`, `10`, `11` dibuat ulang oleh `mk.py`. Alat: Python 3 dengan numpy dan Pillow, ffmpeg dengan libass, gcc, font Inter. Pembuka peta juga butuh font DejaVu Sans Bold dan Liberation Serif.

### Langkah
Salin isi `scripts/render-2d/ep02-penuh/` ke `r/`, sejajar dengan `in/` dan `stok/`. Jalankan dari `r/`:

```bash
gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC k.c -o k.so -lm
python3 mk.py
ffmpeg -i ../in/ep02_narasi.wav -af adelay=500:all=1 ../in/narasi_pas.wav
# TANPA PETA: buang adegan peta dari waktu.json
python3 -c "import json;w=json.load(open('waktu.json'));w['cs']=[c for c in w['cs'] if c[0]!='peta'];w['cs'][0][1]=0;json.dump(w,open('waktu.json','w'),ensure_ascii=False,indent=0)"
python3 sub.py
python3 render.py gerak.mp4
OPENBLAS_NUM_THREADS=1 python3 mix.py ../in/narasi_pas.wav && python3 cekmix.py
bash akhir.sh gerak.mp4 mix.wav ./ep02_final.mp4
```

`kalimat.json`, `ucap.json`, dan `waktu.json` di repo sudah memuat geseran 0,5 detik, jadi `selaras.py` dan `waktu.py` tidak perlu dijalankan lagi untuk ep02. Render gambar makan sekitar 5–10 menit. `OPENBLAS_NUM_THREADS=1` membuat `mix.py` selesai sekitar setengah menit; tanpa itu bisa macet bermenit-menit.

### Pembuka peta
Yang ada di repo hanya skrip dan titik lokasi (`peta-ep01.json`, `peta-ep02.json`). `peta_data.npz` tidak ada di repo atau Drive, dan tanpa file itu skripnya berhenti di awal. `susun.py` juga tidak bisa membuatnya lagi karena bahan mentahnya (`mentah/*.png`, `bn.npy`, `tl.npy`, `robin.npy`) ikut tidak ada.

Pilihannya, dari yang paling disarankan:
1. **Ambil dari akun lama:** seluruh folder `kantong-horor/peta/` di berkas channel. Simpan di Drive. Untuk rakit ep02 versi 2, taruh sebagai `peta/` di samping `r/`, salin `peta-ep02.json` menjadi `peta/peta.json`, lalu kompilasi `peta.c` menjadi `peta.so` (perintahnya di `scripts/peta-pembuka/README.md`). Dengan peta, langkah "TANPA PETA" dilewati.
2. **Susun data baru** dari peta berlisensi bebas (misalnya Natural Earth), dalam bentuk yang dibaca `lukis.py`: `sl`, `si`, `dp`, `sw`, `kotak`. Perlu pekerjaan baru, dan hasilnya tidak akan sama persis.
3. **Khusus ep02:** ambil 0–6 detik pertama dari `ep02_cek_v2.mp4` lalu perbesar ke 1080p. Lebih buram, dan subtitle sudah menempel di gambarnya, jadi subtitle bagian itu jangan ditempel dua kali.

Karena pembuka peta wajib, **ep03 juga tertahan** sampai data ini ada lagi.

## 7. Akses yang dibutuhkan

Hanya nama. Nilai rahasia tidak pernah ditulis di repo ini, yang bersifat publik.

| Akses | Untuk | Catatan |
|---|---|---|
| GitHub, izin tulis ke repo ini | Commit naskah dan status | Membaca tidak butuh akses |
| Google Drive berisi `kantong-horor` | Semua media | File dimiliki lebih dari satu akun Google Raihan. Konektor Claude membatasi unduhan 10 MB per file |
| Secret repo `ELEVENLABS_API_KEY` | Workflow efek dan stok suara | Sudah terpasang dan jalan 23 Des. Tersimpan di GitHub, jadi tidak ikut hilang saat pindah akun Claude |
| Gemini web (akun Raihan) | Narasi suara `Kore`, gambar | Dijalankan Raihan |
| Google Flow | Klip HERO, 10 kredit per klip | Tidak dipakai di ep02 |
| YouTube, Instagram, TikTok | Tayang | Akun tujuan, jadwal, dan cara tayang tidak dicatat di repo ini. Tanyakan ke Raihan sebelum menjadwalkan apa pun |

## 8. Yang masih terbuka

**Perlu keputusan Raihan**
- Channel YouTube untuk horor: digabung atau terpisah.
- Persetujuan video ep02 dan judul, deskripsi, serta thumbnail-nya.
- ep01: disetujui tayang atau masih ada perbaikan.
- `CS04` ep02 diganti gambar baru atau tetap.
- Pembagian kerja mulai ep03 (bagian 3).
- Cerita ep03. Usulan urutan ada di akhir [daftar-provinsi.md](daftar-provinsi.md), dimulai dari Kuntilanak Pontianak yang naskahnya sudah ada.

**Perlu dicek**
- Lisensi: jenis paket ElevenLabs Raihan belum diketahui, padahal video beriklan butuh paket berbayar (`A2` dan `S8` ep02).
- Telinga: `S3` dan `S7` ep02 ditandai perlu didengar ulang.
- Batas provinsi di Papua pada data peta masih versi lama. Perbarui sebelum episode Papua.

## 9. Langkah berikutnya

1. Dari akun lama, selamatkan `ep02_final_v2.mp4` dan folder `kantong-horor/peta/`, lalu simpan keduanya di Drive.
2. Kalau tidak bisa, rakit ulang ep02 dengan bagian 6 dan pilih jalan untuk petanya.
3. Periksa ep01 dan ep02 terhadap Modul B bagian 6, lalu ubah statusnya menjadi `DICEK`.
4. Siapkan draf publikasi ep01, lalu ajukan ep01 dan ep02 ke Raihan dalam satu batch.
5. Setelah channel tujuan diputuskan dan Raihan setuju, tayangkan dan isi Link Tayang.
6. Mulai ep03 dari naskah.

Kalau keadaan berubah, perbarui bagian 2, 6, dan 8 di dokumen ini pada commit yang sama.
