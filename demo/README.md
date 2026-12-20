# PerpusOWL — Demo Statis

Folder ini adalah versi demo publik yang dibuat dari proyek PerpusOWL asli. Data `data.json` diekstrak menggunakan fungsi `build_data()` pada `app.py` terhadap `perpustakaan_lengkap.owl`. Template dan stylesheet asli menjadi acuan tampilan; gambar sampul dan foto pengarang disalin dari `static/images`.

## Menjalankan lokal

Buka `index.html` melalui server statis sederhana (misalnya VS Code Live Server), atau jalankan dari root repositori:

```powershell
python -m http.server 8000
```

Kemudian buka `http://localhost:8000/demo/`.

## Batasan demo

- Dashboard, katalog, pencarian/filter, detail buku, daftar/profil pengarang, anggota, struktur ontologi, dan demonstrasi inferensi tersedia di browser.
- Data merupakan snapshot dari file OWL saat demo dibuat; perubahan pada OWL lokal tidak otomatis tersinkron ke demo.
- Demo ini tidak menjalankan backend Flask, Python, Owlready2, Java, atau Pellet.
- Fitur pengujian konsistensi Pellet hanya dijelaskan; tidak ada hasil uji reasoner yang dipalsukan.
- Tidak ada operasi tambah/edit/hapus atau penyimpanan data.

Aplikasi Flask asli tidak diubah dan tetap menjadi versi penuh untuk dijalankan secara lokal.
