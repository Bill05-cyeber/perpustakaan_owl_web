# Website Perpustakaan Semantik berbasis OWL

Aplikasi Flask ini membaca data dari `perpustakaan_lengkap.owl` menggunakan RDFLib.
Ini adalah proyek demonstrasi terpisah; tidak menimpa proyek Flask RDF lama.

## Fitur
- Dashboard statistik ontologi dan katalog.
- Katalog buku dengan pencarian dan filter subjek.
- Detail buku, relasi pengarang, penerbit, dan subjek.
- Daftar pengarang dan anggota.
- Ringkasan kelas, object properties, dan data properties.
- Panel demonstrasi inferensi domain/range, inverse property, dan PengarangProduktif.
- Diagnostik konflik tipe terhadap pasangan kelas `owl:disjointWith`.

## Menjalankan di Windows
1. Ekstrak folder proyek.
2. Buka folder `perpustakaan_owl_web` di VS Code.
3. Buka terminal PowerShell.
4. Jalankan:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Jika PowerShell menolak aktivasi:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

5. Buka browser: http://127.0.0.1:5000

Alternatif: klik dua kali `run.bat`.

## Penting tentang inferensi
Halaman `/inferensi` menghitung demonstrasi aturan yang relevan dari data OWL (domain/range, inverseOf, dan jumlah buku per pengarang) agar hasilnya terlihat di website. Ini bukan pengganti Pellet dan bukan eksekusi reasoner OWL penuh. Validasi konsistensi formal tetap dilakukan di Protégé dengan Pellet.

## File ontologi
Website membaca `perpustakaan_lengkap.owl` yang berada di folder yang sama. Jangan hapus atau pindahkan file tersebut tanpa memperbarui path di `app.py`.
