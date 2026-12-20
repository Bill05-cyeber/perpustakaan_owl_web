
from pathlib import Path
from datetime import datetime

from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, XSD


# ==================================================
# KONFIGURASI
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

OWL_FILE = BASE_DIR / "perpustakaan_lengkap.owl"

PERP = Namespace("http://perpustakaan.com/")


# ==================================================
# DATA PROFIL PENGARANG
# ==================================================

PROFILES = {
    "AndreaHirata": {
        "foto": "images/pengarang/andrea_hirata.jpg",

        "biografi": (
            "Andrea Hirata adalah novelis Indonesia asal Belitung "
            "yang dikenal melalui novel Laskar Pelangi. Karya tersebut "
            "mengangkat kehidupan masyarakat Belitung dan pentingnya "
            "pendidikan. Ia menempuh pendidikan tinggi di bidang ekonomi "
            "di Universitas Indonesia dan melanjutkan studi di Eropa."
        ),

        "tempat_lahir": "Gantung, Belitung Timur, Kepulauan Bangka Belitung",

        # Sengaja dikosongkan karena terdapat perbedaan informasi
        # tahun lahir pada sumber biografi yang ditemukan.
        "tanggal_lahir": None
    },

    "TereLiye": {
        "foto": "images/pengarang/tere_liye.jpg",

        "biografi": (
            "Tere Liye merupakan nama pena Darwis, seorang penulis "
            "Indonesia yang dikenal melalui berbagai novel populer. "
            "Karya-karyanya memiliki beragam tema, termasuk keluarga, "
            "kehidupan, persahabatan, dan petualangan."
        ),

        "tempat_lahir": "Lahat, Sumatera Selatan",

        "tanggal_lahir": "1979-05-21"
    },

    "AhmadFuadi": {
        "foto": "images/pengarang/ahmad_fuadi.jpg",

        "biografi": (
            "Ahmad Fuadi adalah novelis, pekerja sosial, dan mantan "
            "wartawan Indonesia. Ia dikenal melalui trilogi Negeri "
            "5 Menara yang mengangkat pendidikan, perjuangan, dan "
            "semangat meraih cita-cita. Ia pernah menempuh pendidikan "
            "di Pondok Modern Gontor dan Universitas Padjadjaran, "
            "serta memperoleh beasiswa untuk melanjutkan studi "
            "di luar negeri."
        ),

        "tempat_lahir": "Bayur, Maninjau, Sumatera Barat",

        "tanggal_lahir": "1972-12-30"
    }
}


# ==================================================
# VALIDASI FILE
# ==================================================

if not OWL_FILE.exists():
    raise FileNotFoundError(
        f"File ontologi tidak ditemukan: {OWL_FILE}"
    )


print("=" * 60)
print("PENGISIAN DATA PROFIL PENGARANG PERPUSOWL")
print("=" * 60)


# ==================================================
# BACKUP ONTOLOGI
# ==================================================

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

backup_file = BASE_DIR / (
    f"perpustakaan_lengkap_backup_data_pengarang_{timestamp}.owl"
)

backup_file.write_bytes(OWL_FILE.read_bytes())

print(f"\nBackup dibuat: {backup_file.name}")


# ==================================================
# MEMUAT ONTOLOGI
# ==================================================

graph = Graph()

graph.parse(str(OWL_FILE), format="xml")

print(f"Triple sebelum perubahan: {len(graph)}")


# ==================================================
# MEMASUKKAN DATA PROFIL
# ==================================================

properties = {
    "foto": PERP.fotoPengarang,
    "biografi": PERP.biografiPengarang,
    "tempat_lahir": PERP.tempatLahirPengarang,
    "tanggal_lahir": PERP.tanggalLahirPengarang
}

for author_id, profile in PROFILES.items():

    author_uri = PERP[author_id]

    # Pastikan individual pengarang tersedia.
    if (
        (author_uri, RDF.type, PERP.pengarang)
        not in graph
    ):
        print(
            f"\n[PERINGATAN] Individual {author_id} "
            "tidak ditemukan sebagai Pengarang."
        )
        continue

    print(f"\nMemproses: {author_id}")

    # Foto
    graph.set((
        author_uri,
        properties["foto"],
        Literal(profile["foto"], datatype=XSD.string)
    ))

    # Biografi
    graph.set((
        author_uri,
        properties["biografi"],
        Literal(profile["biografi"], datatype=XSD.string)
    ))

    # Tempat lahir
    graph.set((
        author_uri,
        properties["tempat_lahir"],
        Literal(profile["tempat_lahir"], datatype=XSD.string)
    ))

    # Tanggal lahir
    if profile["tanggal_lahir"]:

        graph.set((
            author_uri,
            properties["tanggal_lahir"],
            Literal(
                profile["tanggal_lahir"],
                datatype=XSD.date
            )
        ))

    print("[OK] Foto")
    print("[OK] Biografi")
    print("[OK] Tempat lahir")

    if profile["tanggal_lahir"]:
        print("[OK] Tanggal lahir")
    else:
        print("[INFO] Tanggal lahir belum diisi")


# ==================================================
# MENYIMPAN ONTOLOGI
# ==================================================

graph.serialize(
    destination=str(OWL_FILE),
    format="xml"
)


# ==================================================
# VERIFIKASI HASIL
# ==================================================

print("\n" + "=" * 60)
print("VERIFIKASI DATA PROFIL")
print("=" * 60)

for author_id in PROFILES:

    author_uri = PERP[author_id]

    if (
        (author_uri, RDF.type, PERP.pengarang)
        not in graph
    ):
        continue

    print(f"\nPengarang: {author_id}")

    for property_name, property_uri in properties.items():

        values = list(graph.objects(author_uri, property_uri))

        if values:
            print(f"{property_name}: {values[0]}")
        else:
            print(f"{property_name}: Belum diisi")


print("\n" + "=" * 60)
print("PENGISIAN PROFIL SELESAI")
print("=" * 60)

print(f"Triple setelah perubahan: {len(graph)}")
print(f"File ontologi: {OWL_FILE}")
print(f"Backup: {backup_file}")
