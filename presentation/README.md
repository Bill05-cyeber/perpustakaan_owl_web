# PerpusOWL Interactive Presentation

Website presentasi interaktif standalone untuk proyek PerpusOWL. Folder ini terpisah dari aplikasi Flask utama.

## Menjalankan secara lokal

1. Ekstrak folder `presentation` ke dalam root repository PerpusOWL.
2. Buka `presentation/index.html` menggunakan browser.
3. Tidak perlu menjalankan Flask, Python, database, atau memasang dependency.

Untuk pengalaman terbaik, gunakan browser desktop versi terbaru.

## Kontrol presentasi

- `←` / `→`: slide sebelumnya / berikutnya
- `PageUp` / `PageDown`: navigasi slide
- `F`: masuk/keluar fullscreen
- `Esc`: menutup panel daftar slide
- Tombol **Daftar slide**: memilih slide secara langsung

## Publikasi GitHub Pages

1. Commit dan push folder `presentation/` ke repository.
2. Buka **Settings → Pages** pada repository GitHub.
3. Pilih **Deploy from a branch**.
4. Pilih branch utama (misalnya `main`) dan folder `/ (root)`.
5. Simpan pengaturan.
6. Website presentasi dapat dibuka pada:
   `https://USERNAME.github.io/NAMA-REPOSITORY/presentation/`

Jika Pages dikonfigurasi menggunakan folder `/docs`, pindahkan/copy folder `presentation` ke lokasi yang ikut dipublikasikan atau atur sumber Pages sesuai struktur repository.

## Catatan pemeliharaan

- Website ini tidak mengimpor `app.py` dan tidak mengubah aplikasi Flask.
- Materi slide merupakan ringkasan presentasi proyek; sesuaikan bila data atau implementasi proyek berubah.
- Font Google Fonts membutuhkan koneksi internet. Jika offline, browser memakai fallback Arial.
- Folder `assets/images` dan `assets/diagrams` disiapkan untuk penambahan screenshot aplikasi, logo, atau diagram resmi proyek.
