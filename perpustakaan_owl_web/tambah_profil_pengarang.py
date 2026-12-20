
from pathlib import Path
from datetime import datetime

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD


# ==================================================
# KONFIGURASI
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

OWL_FILE = BASE_DIR / "perpustakaan_lengkap.owl"

PERP = Namespace("http://perpustakaan.com/")


# ==================================================
# MEMERIKSA FILE ONTOLOGI
# ==================================================

if not OWL_FILE.exists():
    raise FileNotFoundError(
        f"File ontologi tidak ditemukan: {OWL_FILE}"
    )

print("=" * 55)
print("MENAMBAHKAN DATA PROPERTY PROFIL PENGARANG")
print("=" * 55)


# ==================================================
# MEMBUAT BACKUP
# ==================================================

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

backup_file = BASE_DIR / (
    f"perpustakaan_lengkap_backup_profil_{timestamp}.owl"
)

backup_file.write_bytes(OWL_FILE.read_bytes())

print(f"\nBackup berhasil dibuat:")
print(backup_file.name)


# ==================================================
# MEMUAT ONTOLOGI
# ==================================================

graph = Graph()

graph.parse(str(OWL_FILE), format="xml")

print(f"\nJumlah triple sebelum perubahan: {len(graph)}")


# ==================================================
# DEFINISI DATA PROPERTY
# ==================================================

properties = {
    "fotoPengarang": {
        "range": XSD.string,
        "label": "Foto Pengarang",
        "description": "Lokasi file foto pengarang."
    },

    "biografiPengarang": {
        "range": XSD.string,
        "label": "Biografi Pengarang",
        "description": "Informasi biografi pengarang."
    },

    "tempatLahirPengarang": {
        "range": XSD.string,
        "label": "Tempat Lahir Pengarang",
        "description": "Tempat kelahiran pengarang."
    },

    "tanggalLahirPengarang": {
        "range": XSD.date,
        "label": "Tanggal Lahir Pengarang",
        "description": "Tanggal lahir pengarang."
    }
}


# ==================================================
# MENAMBAHKAN DATA PROPERTY KE ONTOLOGI
# ==================================================

for property_name, information in properties.items():

    property_uri = PERP[property_name]

    graph.add((
        property_uri,
        RDF.type,
        OWL.DatatypeProperty
    ))

    graph.add((
        property_uri,
        RDFS.domain,
        PERP.pengarang
    ))

    graph.add((
        property_uri,
        RDFS.range,
        information["range"]
    ))

    graph.add((
        property_uri,
        RDFS.label,
        Literal(information["label"], lang="id")
    ))

    graph.add((
        property_uri,
        RDFS.comment,
        Literal(information["description"], lang="id")
    ))

    print(f"[OK] {property_name}")


# ==================================================
# MENYIMPAN ONTOLOGI
# ==================================================

graph.serialize(
    destination=str(OWL_FILE),
    format="xml"
)

print("\n" + "=" * 55)
print("PROSES SELESAI")
print("=" * 55)

print(f"Jumlah triple setelah perubahan: {len(graph)}")

print("\nData Property yang ditambahkan:")

for property_name, information in properties.items():
    print(f"- {property_name}")
    print(f"  Range: {information['range']}")

print("\nOntologi berhasil diperbarui:")
print(OWL_FILE)

print("\nBackup tersedia:")
print(backup_file)
