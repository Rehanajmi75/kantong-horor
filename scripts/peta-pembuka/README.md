# Pembuka peta lokasi (`CS00_PETA`)

Klip 1080×1920, 24 fps: kamera zoom in terus dari peta Indonesia ke titik lokasi. Aturannya di Modul B bagian 7. Tanpa kredit.

## Pakai untuk episode baru

Folder siap pakai ada di berkas channel `kantong-horor/peta/` (berisi juga `peta_data.npz`, yang tidak disimpan di repo).

1. Sekali saja: `gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC peta.c -o peta.so -lm`
2. Salin `peta-ep02.json` menjadi `peta-epXX.json`, ganti `nama`, `label`, `nama_titik`, `titik` (`[bujur, lintang]`). `lebar_akhir` = lebar pandangan akhir dalam derajat (4–8; provinsi besar pakai angka besar).
3. Cek: `python3 peta_klip.py peta-epXX.json cek.png 0.5,2.5,4,6`
4. Klip: `python3 peta_klip.py peta-epXX.json CS00_PETA.mp4`

`peta-ep01.json` adalah contoh kedua (Padang) yang dipakai untuk menguji bahwa alatnya bisa ganti lokasi.

## Sumber data dan batasnya

- Bentuk pulau dan batas: peta SVG negara dari simplemaps.com (Indonesia, Malaysia, Brunei, Filipina, Timor-Leste, dunia). Lisensinya bebas untuk pribadi dan komersial, kredit tidak wajib. Petanya tidak boleh dibagikan ulang apa adanya, jadi datanya tidak dimasukkan ke repo.
- Datanya masih 34 provinsi. Batas provinsi di Papua sengaja tidak digambar karena pemekaran 2022 belum ada. **Untuk episode Papua, perbarui datanya dulu.**
- Gunung, sungai, hutan, dan ombak adalah hiasan gambar tangan, letaknya kira-kira.
- `data.py` dan `susun.py` hanya untuk menyusun ulang `peta_data.npz` dari tangkapan peta mentah.
