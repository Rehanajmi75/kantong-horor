# MODUL B — Produksi Video 2D Hybrid (Hemat Kredit Google Flow)

Modul ini menerima **1 file `epXX_naskah.md` yang sudah berstatus `LOCKED`** dari Modul A, lalu mengolahnya menjadi video vertikal **9:16 MP4** dengan alur 6 tahap yang hemat kredit dan anti-statis.

---

## 1. Blok Prompt Master (Copy-Paste + Lampirkan `epXX_naskah.md`)

```text
Proses file naskah yang saya lampirkan mengikuti MODUL B berikut:
1. Buat audio TTS narasi terlebih dahulu dari naskah tersebut dan catat durasi
   serta jeda aslinya (jangan menebak durasi sebelum audio jadi).
2. Dari alur cerita dan jeda audio TTS, petakan titik cutscene (CS). JANGAN
   mematok jumlah CS secara kaku (misalnya harus 10 CS).
3. Nilai setiap CS satu per satu:
   - [HERO — Google Flow]: CS yang membutuhkan gerakan objek/karakter asli
     agar dampak cerita/horornya maksimal (contoh: hantu melayang, rambut
     bergoyang, bayangan merayap, tangan bergerak, api tertiup keras).
   - [ATMOSFER — 2D Lokal Gratis]: CS yang cukup berupa gambar dengan efek
     gerak gratis tanpa kredit (zoom/pan pelan + kabut/hujan/debu/kedip cahaya).
4. Generate semua gambar kunci dulu dengan 1 Style Bible yang konsisten, lalu
   cek konsistensi gayanya sebelum mulai membuat video. Beri nama file rapi
   per CS (CS01_ATMOSFER.png, CS05_HERO.png, dst.).
5. Produksi video dipisah per CS sesuai kategorinya: uji 1 CS HERO paling
   krusial dulu di Google Flow sebelum lanjut ke CS HERO lainnya. Prompt
   Image-to-Video fokus pada GERAKAN OBJEK/KARAKTER (bukan sekadar zoom
   kamera), tanpa teks/subtitle di dalam video, dan tanpa darah/gore.
6. Siapkan daftar subtitle zona aman (minimal 160 px di atas tepi bawah layar).
```

---

## 2. Alur Eksekusi 6 Tahap

`1. Audio TTS & Jeda` → `2. Petakan CS` → `3. Nilai CS (HERO vs ATMOSFER)` → `4. Generate & Cek Semua Gambar` → `5. Produksi Video per CS (Tes 1 HERO Dulu)` → `6. Rakit + Sound Bed + Subtitle`

1. **Audio TTS & Peta Jeda**\
   Buat file audio narasi sekali jalan (WAV/MP3) sesuai nada di `epXX_naskah.md`. Catat durasi nyata dan jeda antar kalimat—ini jadi patokan durasi setiap CS.

   **Standar Suara Narator** (wajib untuk tahap 1, memakai TTS bawaan Gemini, tanpa ElevenLabs)

   *Karakter suara narator*
   * Perempuan dewasa, usia sekitar 30-an, penutur asli bahasa Indonesia dengan logat Indonesia yang natural, bukan logat asing atau logat Melayu.
   * Warna suara: rendah, hangat tapi muram (*somber*), sedikit serak halus, terdengar dekat seperti berbicara langsung ke telinga pendengar.
   * Kesan keseluruhan: orang yang sedang menceritakan kisah seram di malam hari dengan suara pelan, tenang, dan sedikit takut. Bukan penyiar berita, bukan gaya iklan, tidak ceria, tidak dramatis berlebihan, tidak teatrikal.

   *Cara membaca*
   * Tempo pelan dan stabil, kira-kira 2 sampai 2,5 kata per detik.
   * Jeda alami di antara kalimat. Jeda lebih panjang (sekitar 1 detik) di setiap baris kosong naskah, karena itu tanda pergantian adegan.
   * Pembuka (*hook*) dibaca setengah berbisik untuk menarik perhatian.
   * Bagian ketegangan naik: suara makin pelan dan tertahan, seperti menahan napas.
   * Klimaks: bisikan yang jelas dan tegang, jangan berteriak.
   * Penutup atau ajakan: kembali tenang dan pelan, sedikit misterius.
   * Istilah dan nama tempat lokal dibaca dengan pelafalan Indonesia yang benar. Kalau naskah punya ejaan khusus di bagian "Referensi Fakta / Pantangan", ikuti ejaan itu.

   *Konsistensi*
   * Pakai karakter suara yang sama persis untuk semua episode seri ini. Setelah satu suara disetujui, catat nama suara dan pengaturannya di `epXX_produksi.md` dan gunakan lagi untuk episode berikutnya.

   *Uji dulu sebelum satu episode penuh*
   * Buat 2 sampel pendek sekitar 5 detik dari kalimat pembuka naskah, masing-masing dengan pilihan suara bawaan yang paling cocok dengan deskripsi di atas. Sebutkan nama suaranya, lalu berhenti dan tunggu Raihan memilih.
   * Setelah disetujui, buat narasi utuh sekali jalan sebagai `epXX_narasi.wav` (WAV, 44,1 kHz). Catat durasi nyata dan jedanya di `epXX_produksi.md`, baru petakan cutscene.

2. **Petakan Titik Cutscene (CS)**\
   Tandai di mana pergantian lokasi, emosi, atau informasi membutuhkan CS baru berdasarkan cerita dan ritme audio. **Jumlah CS sepenuhnya fleksibel mengikuti naskah.**
3. **Nilai Kategori Tiap CS (HERO vs ATMOSFER)**

| Kategori | Ciri-ciri CS | Metode Pembuatan | Biaya (Estimasi) |
| --- | --- | --- | --- |
| **HERO** | Ada **aksi/gerakan fisik** utama yang jadi daya tarik/klimaks cerita (kemunculan tokoh/hantu, rambut/kain berkibar, bayangan merayap, mata menyala, gerakan tangan/benda) | **Google Flow** (Image-to-Video dari gambar CS) | **10 kredit / CS** (Veo 3.1 Lite, 8 dtk) |
| **ATMOSFER** | Peta, *establishing shot*, lorong/pintu diam, benda mati, *close-up* tenang | **Render 2D lokal gratis** (Ken Burns + kabut, hujan, debu, kedip lampu, getaran singkat) | **0 kredit** |

4. **Generate & Cek Semua Gambar Kunci**
   * Buat gambar 9:16 untuk semua CS memakai 1 Style Bible yang sama.
   * Pilih 2–3 gambar terbaik sebagai *style reference* agar warna, garis tinta, dan pencahayaan seragam.
   * **Checkpoint:** periksa semua gambar dulu. Simpan dengan label jelas (`CS01_ATMOSFER.png`, `CS05_HERO.png`, dst.) sebelum masuk ke video.
5. **Produksi Video Dipisah per CS**
   * **Checkpoint HERO:** jalankan **1 CS HERO paling krusial dulu** di Google Flow (mode *Image-to-Video*, `Output Count = 1`, *Veo 3.1 Lite 720p — 8 detik*, matikan suara bawaan klip). Jika gerak & gayanya pas, baru lanjut ke CS HERO sisanya.
   * *Opsional draf:* untuk adegan sulit, tes di **Omni Flash 1.2 (360p, 1 kredit/detik)** dulu; jika cocok baru render 720p (**3 kredit/detik**) lalu *upscale* 1080p (gratis untuk klip ≤10 detik di paket berbayar).
   * **ATMOSFER:** render paralel secara lokal (Python/`ffmpeg` atau editor) dengan gerak kamera lambat + lapisan partikel. Simpan sebagai `CS01_ATMOSFER.mp4`, `CS05_HERO_flow.mp4`, dst.
6. **Rakit, Sound Bed & Subtitle**
   * Susun semua CS berurutan mengikuti jeda audio TTS.
   * Tambahkan *sound bed* tipis (drone rendah, hujan, efek ketukan/jantung).
   * Tempel subtitle di **sepertiga bawah, minimal 160 px di atas tepi bawah layar** (zona aman TikTok/Reels/Shorts).
   * Ekspor **9:16 MP4 (H.264, `yuv420p`, 24 fps, AAC 44,1 kHz)**.

---

## 3. Rumus Prompt Gerak Wajib (untuk CS HERO)

```text
[1. Gerak Subjek Utama] + [2. Gerak Sekunder/Lingkungan] + [3. Perubahan Cahaya] + [4. Gerak Kamera Pelan] + [5. Pengunci Gaya & Larangan]
```

* **Kurang pas:** *"Slow zoom in on the ghost outside the window."*
* **Tepat:** *"Outside the carved window, the floating head hovers slowly up and down and drifts closer toward the glass, its long wet black hair tendrils swaying and undulating softly in the wind. Its two red eyes gradually brighten and stare steadily. Thick cold fog rolls past, banana leaves sway, and the oil lamp flame flickers warmly on the sill. Slow push-in camera. Keep exact ink-and-watercolor style, no blood, no gore, no on-screen text."*

**Kata kerja gerak efektif:**

* Subjek: `hovers up and down`, `drifts closer`, `creeps upward`, `stretches across the wall`, `sways gently`, `turns slowly`, `sprinkles`, `shakes slightly`.
* Rambut/kain/asap: `undulates`, `billows`, `ripples`, `trails softly in the wind`, `swirls`, `rolls past`.
* Api/cahaya: `flickers violently`, `bends sideways from a draft`, `dims and brightens`, `pulses softly`, `gradually intensifies`.

---

## 4. Estimasi Kredit Google Flow (Referensi Desember 2026)

| Item | Tarif / Jatah |
| --- | --- |
| **Veo 3.1 Lite (720p, 4/6/8 dtk)** | **10 kredit / klip** (flat) |
| **Omni Flash 1.2 (360p / 720p)** | **1 kredit/dtk** (360p) · **3 kredit/dtk** (720p) |
| **Kuota Harian (semua akun)** | **50 kredit/hari** (\~5 klip Veo Lite/hari) |
| **Google AI Pro (bulanan)** | **1.000 kredit/bulan** (+ 50/hari, \~100 klip Veo Lite/bulan) |

*Contoh: jika cerita butuh 4 CS HERO → **40 kredit**; jika hanya 2 CS HERO → **20 kredit**; jika 6 CS HERO → **60 kredit**. Selalu cek tarif terbaru di pengaturan Flow sebelum generate.*

---

## 5. Template Sheet Produksi (`epXX_produksi.md`)

```markdown
# Produksi Video — [Nama Seri] Ep XX: [Judul]

- Sumber Naskah: `epXX_naskah.md` (LOCKED)
- Audio TTS: `epXX_narasi.wav` (durasi: [XX,X] dtk)
- Jumlah CS: [sesuai peta jeda TTS]
- Estimasi Kredit Flow: [jumlah CS HERO] × 10 = [XX] kredit

## Style Bible Singkat
[4–6 baris aturan gaya visual, pencahayaan, dan larangan teks/gore]

## Peta & Penilaian Cutscene
| CS | Rentang TTS | Durasi | Kategori | File Gambar / Klip | Alasan & Fokus Gerakan | Subtitle (di atas 160 px) |
|---|---|---|---|---|---|---|
| 01 | 0.0–... | [dtk] | ATMOSFER / HERO | `CS01_ATMOSFER.png` | ... | ... |

## Prompt Image-to-Video (Khusus CS HERO)
- **CS XX (uji pertama):** [Rumus 5 unsur]
- **CS YY:** [Rumus 5 unsur]
```

---

## 6. Standar Spesifikasi Teknis Final

Gunakan spesifikasi ini sebagai patokan ekspor agar seluruh episode seragam, jernih di layar HP, dan siap unggah ke TikTok, YouTube Shorts, maupun Instagram Reels.

### Video Final (MP4)

| Parameter | Standar |
| --- | --- |
| **Rasio & Resolusi** | **9:16** — `720×1280` (ringan/hemat) atau `1080×1920` (Full HD akhir) |
| **Frame Rate** | **24 fps** (konstan) |
| **Container & Codec** | **MP4** · **H.264 (`libx264`)** · pixel format **`yuv420p`** |
| **Kualitas / Bitrate** | **CRF 20–24** (720p ≈ 1,5–3 Mbps · 1080p ≈ 4–6 Mbps) |
| **Optimasi Streaming** | Aktifkan **`+faststart`** agar cepat diputar di HP/sosmed |
| **Transisi & Fade** | *Cross-fade* antar CS **0,5–0,7 dtk** · *Fade-in* awal **0,5–1,0 dtk** · *Fade-out* akhir **1,5–2,0 dtk** |

### Audio Final

| Parameter | Standar |
| --- | --- |
| **Codec & Sample Rate** | **AAC** · **44,1 kHz** (atau 48 kHz) |
| **Channel & Bitrate** | **Mono** (narasi saja) atau **Stereo** (dengan *sound bed*) · **128–192 kbps** |
| **Loudness Target** | **-14 s/d -16 LUFS** (aman untuk platform video pendek) |
| **Balancing Audio** | Narasi TTS dominan & jernih; *sound bed* (drone/hujan/SFX) **tipis di latar belakang** (sekitar **-18 s/d -24 dB** di bawah narasi) |

### Subtitle & Zona Aman

| Parameter | Standar |
| --- | --- |
| **Batas Bawah** | Minimal **160 px di atas tepi bawah layar** (tidak tertutup tombol TikTok/Shorts/Reels) |
| **Margin Kiri-Kanan** | Minimal **64–80 px** dari tepi kiri dan kanan |
| **Tampilan** | Maksimal **2 baris per tampil**, font *sans-serif* tebal, latar gelap tipis semi-transparan agar kontras di adegan terang maupun gelap |

### Spesifikasi Aset Awal (Sebelum Rakit)

| Aset | Format Standar |
| --- | --- |
| **Gambar Kunci (`CSXX_*.png` / `.jpg`)** | Vertikal **9:16**, minimal `720×1280` (ideal `1080×1920`), **tanpa teks/watermark** |
| **Audio Narasi TTS (`epXX_narasi.wav`)** | **WAV** (24 kHz atau 44,1 kHz, *uncompressed*), 1 file utuh per episode |
| **Klip CS HERO (`CSXX_HERO_flow.mp4`)** | Vertikal **9:16**, **suara bawaan dimatikan**, durasi ≥ durasi segmen TTS-nya |
| **Klip CS ATMOSFER (`CSXX_ATMOSFER.mp4`)** | Vertikal **9:16**, **24 fps**, durasi persis mengikuti rentang segmen TTS-nya |