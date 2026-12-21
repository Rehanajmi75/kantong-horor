# MODUL A — Produksi Naskah Massal (Independen)

Modul ini **terpisah total** dari produksi TTS, gambar, maupun Google Flow. Pakai file ini kapan saja untuk bikin stok **5, 10, atau 30 naskah episode sekaligus** tanpa terikat kuota media atau biaya kredit.

---

## 1. Blok Prompt Master (Copy-Paste untuk Batch Naskah)

```text
Buatkan [JUMLAH] naskah cerita pendek untuk video vertikal 9:16 secara massal
menggunakan MODUL A berikut. Jangan buat prompt gambar, daftar cutscene, atau
prompt video dulu — fokus 100% pada kualitas cerita dan narasi siap baca TTS:

- Seri / Tema: [contoh: Horor Nusantara / Cerita Rakyat / Fakta Unik]
- Daftar Topik/Episode: [contoh: 1. Palasik (Sumbar), 2. Kuyang (Kaltim), ...]
- Target Durasi Baca: [contoh: 45–90 detik per episode, fleksibel]
- Gaya & Nada Narasi: [contoh: perempuan Indonesia, pelan, muram, santai]
- Batasan Konten: tanpa darah/gore, aman YouTube Shorts/TikTok/Reels.

Untuk setiap episode, pisahkan output dengan format template di bawah ini
dan simpan satu episode sebagai satu file (`epXX_naskah.md`).
```

---

## 2. Aturan Penulisan Naskah (Siap Masuk ke Modul B)

* **Tulis dengan bahasa tutur** (bukan bahasa artikel kaku), karena nanti akan dibacakan TTS apa adanya.
* **Beri baris kosong** setiap ada pergantian adegan/suasana/emosi — tanda ini nanti memudahkan Modul B saat memetakan titik jeda TTS dan *cutscene* (CS).
* **Hindari petunjuk teknis visual** (seperti *zoom in*, *camera pan*, *8 seconds*) di dalam paragraf narasi.
* **Simpan terpisah per episode** (`ep01_naskah.md`, `ep02_naskah.md`, dst.) dengan status `DRAFT` atau `LOCKED` supaya produksi video nanti hanya mengambil naskah yang sudah berstatus **`LOCKED`**.

---

## 3. Template Kosong (`epXX_naskah.md`)

```markdown
# [Nama Seri] Ep XX: [Judul / Daerah]

- Status: DRAFT  <!-- ubah ke LOCKED jika sudah siap masuk Modul B -->
- Tema / Emosi Utama: [contoh: mencekam, misterius, hangat, lucu]
- Nada Suara TTS: [contoh: perempuan Indonesia, pelan, rendah, setengah berbisik]
- Perkiraan Panjang: [contoh: ~60 detik / ~110 kata — menyesuaikan cerita]
- Catatan Hook / CTA: [contoh: tutup dengan pertanyaan daerah berikutnya]

## Ringkasan Cerita (1–2 kalimat)
[Inti konflik, klimaks, dan akhir cerita]

## Naskah Narasi Lengkap (Siap Baca TTS)
[Paragraf 1 — pembuka / hook.]

[Paragraf 2 — pengenalan suasana.]

[Paragraf 3 — konflik / ketegangan naik.]

[Paragraf 4 — klimaks.]

[Paragraf 5 — penutup / CTA.]

## Referensi Fakta / Pantangan (Opsional)
- [Contoh: tidak ada darah/gore; sebut istilah lokal dengan ejaan TTS yang benar]
```