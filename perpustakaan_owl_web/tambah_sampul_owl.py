
from pathlib import Path
from shutil import copy2
from datetime import datetime

from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD


# ============================================================
# KONFIGURASI
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

OWL_FILE = BASE_DIR / "perpustakaan_lengkap.owl"
IMAGE_DIR = BASE_DIR / "static" / "images"

PERP = Namespace("http://perpustakaan.com/")

# Individual buku dan nama file sampul
BOOK_COVERS = {
    "Buku001": "buku001.jpg",
    "Buku002": "buku002.jpg",
    "Buku003": "buku003.jpg",
    "Buku004": "buku004.jpg",
    "Buku005": "buku005.jpg",
}


# ============================================================
# VALIDASI FILE
# ============================================================

def validate_files():

    if not OWL_FILE.exists():
        raise FileNotFoundError(
            f"File OWL tidak ditemukan: {OWL_FILE}"
        )

    if not IMAGE_DIR.exists():
        raise FileNotFoundError(
            f"Folder gambar tidak ditemukan: {IMAGE_DIR}"
        )

    missing_images = []

    for filename in BOOK_COVERS.values():

        image_path = IMAGE_DIR / filename

        if not image_path.is_file():
            missing_images.append(filename)

    if missing_images:
        raise FileNotFoundError(
            "Sampul berikut belum ditemukan:\n"
            + "\n".join(missing_images)
        )


# ============================================================
# MEMBUAT BACKUP
# ============================================================

def create_backup():

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    backup_file = BASE_DIR / (
        f"perpustakaan_lengkap_backup_{timestamp}.owl"
    )

    copy2(OWL_FILE, backup_file)

    print(f"Backup berhasil dibuat: {backup_file.name}")


# ============================================================
# MENAMBAHKAN DATA PROPERTY GAMBAR SAMPUL
# ============================================================

def add_book_covers():

    print("=" * 55)
    print("       PERPUSOWL - PENAMBAHAN SAMPUL BUKU")
    print("=" * 55)

    validate_files()

    print("\nMembaca file OWL...")

    graph = Graph()

    graph.parse(
        str(OWL_FILE),
        format="xml"
    )

    print(f"Jumlah triple sebelum perubahan: {len(graph)}")

    # URI Data Property
    image_property = PERP.gambarSampul

    # Deklarasi Data Property
    graph.add((
        image_property,
        RDF.type,
        OWL.DatatypeProperty
    ))

    # Domain: buku
    graph.add((
        image_property,
        RDFS.domain,
        PERP.buku
    ))

    # Range: xsd:string
    graph.add((
        image_property,
        RDFS.range,
        XSD.string
    ))

    print("\nMenambahkan hubungan sampul buku...")

    for book_id, filename in BOOK_COVERS.items():

        individual = PERP[book_id]

        # Pastikan individual buku tersedia
        if (
            (individual, RDF.type, PERP.buku) not in graph
            and
            (individual, RDF.type, PERP.BukuFiksi) not in graph
            and
            (individual, RDF.type, PERP.BukuReferensi) not in graph
        ):
            raise ValueError(
                f"Individual {book_id} tidak ditemukan "
                "sebagai individu buku dalam OWL."
            )

        # Path relatif terhadap folder static
        relative_path = f"images/{filename}"

        # Hapus nilai lama agar tidak terjadi duplikasi
        graph.remove((
            individual,
            image_property,
            None
        ))

        # Tambahkan nilai baru
        graph.add((
            individual,
            image_property,
            Literal(relative_path, datatype=XSD.string)
        ))

        print(f"[OK] {book_id} -> {relative_path}")

    # ========================================================
    # SIMPAN PERUBAHAN DENGAN BACKUP
    # ========================================================

    create_backup()

    temporary_file = BASE_DIR / "perpustakaan_lengkap_temp.owl"

    print("\nMenyimpan perubahan OWL...")

    graph.serialize(
        destination=str(temporary_file),
        format="xml",
        encoding="utf-8"
    )

    # Ganti file lama setelah proses serialisasi berhasil
    temporary_file.replace(OWL_FILE)

    print("\n" + "=" * 55)
    print("           PROSES BERHASIL!")
    print("=" * 55)

    print(f"Jumlah triple sesudah perubahan: {len(graph)}")
    print(f"Data Property: {image_property}")
    print(f"Domain       : {PERP.buku}")
    print(f"Range        : {XSD.string}")

    print("\nSampul yang berhasil ditambahkan:")

    for book_id, filename in BOOK_COVERS.items():
        print(f"- {book_id}: images/{filename}")

    print("\nFile OWL berhasil diperbarui.")
    print("Backup OWL juga sudah dibuat.")


# ============================================================
# PROGRAM UTAMA
# ============================================================

if __name__ == "__main__":

    try:
        add_book_covers()

    except Exception as error:

        print("\n[ERROR]")
        print(error)
