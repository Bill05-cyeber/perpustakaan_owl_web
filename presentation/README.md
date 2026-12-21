# PerpusOWL — Interactive Presentation

Website presentasi interaktif untuk proyek Web Semantik dan perancangan ontologi OWL perpustakaan.

## Isi presentasi

Presentasi terdiri dari 22 slide yang membahas: dasar Web Semantik, RDF dan OWL, persiapan Java/Protégé/Pellet/Python, class dan subclass, object property, domain/range/inverse, functional property, data property dan datatype XSD, individual, reasoning PengarangProduktif, pengujian konsistensi, integrasi RDFLib dan Flask, routing, pengujian akhir, serta kesimpulan proyek.

## Struktur

```text
presentation/
├── index.html
├── README.md
├── css/
│   └── style.css
└── js/
    └── presentation.js
```

## Menjalankan lokal

Buka `index.html` melalui browser. Tidak memerlukan backend, instalasi package, atau build step.

## Navigasi

- Tombol Sebelumnya/Selanjutnya atau tombol panah kiri/kanan untuk berpindah slide.
- `PageUp` dan `PageDown` juga dapat digunakan.
- Tekan `F` untuk fullscreen dan `Esc` untuk menutup daftar slide.
- Tombol Daftar slide membuka navigasi langsung ke materi yang dipilih.

## Publikasi GitHub Pages

Folder ini berada di root repository dan dapat diakses melalui `/presentation/` setelah perubahan di-commit dan di-push ke branch yang digunakan GitHub Pages.

## Catatan akademik

Hasil inferensi formal dan pemeriksaan konsistensi ontologi dilakukan dengan Pellet pada file OWL proyek. Website presentasi berfungsi sebagai media penjelasan; ia bukan pengganti eksekusi reasoner.
