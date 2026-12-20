
from collections import defaultdict
from pathlib import Path, PurePosixPath

from flask import Flask, render_template, request, abort, url_for
from rdflib import Graph, Namespace, RDF, RDFS, OWL

from pellet_service import run_pellet_consistency_tests, PelletConfigurationError


# ==================================================
# KONFIGURASI
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
OWL_FILE = BASE_DIR / "perpustakaan_lengkap.owl"
IMAGE_DIR = BASE_DIR / "static" / "images"

PERP = Namespace("http://perpustakaan.com/")

app = Flask(__name__)


# ==================================================
# FUNGSI BANTU
# ==================================================

def local_name(term):
    if term is None:
        return ""

    value = str(term)
    return value.rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def literal_value(value):
    return str(value) if value is not None else ""


def load_graph():
    graph = Graph()
    graph.parse(str(OWL_FILE), format="xml")
    return graph


def safe_static_image_path(value, allowed_folder):
    """
    Memvalidasi lokasi gambar yang disimpan di OWL.

    Hanya menerima gambar di dalam:
    static/images/<allowed_folder>/

    Mengembalikan path relatif untuk url_for('static', filename=...)
    atau string kosong jika path tidak valid/tidak ditemukan.
    """

    raw = literal_value(value).strip().replace("\\", "/")

    if not raw:
        return ""

    path = PurePosixPath(raw)

    if path.is_absolute() or ".." in path.parts:
        return ""

    expected_parts = ["images", allowed_folder]

    if len(path.parts) < 3:
        return ""

    if list(path.parts[:2]) != expected_parts:
        return ""

    candidate = (
        BASE_DIR / "static" / Path(*path.parts)
    ).resolve()

    static_root = (BASE_DIR / "static").resolve()

    try:
        candidate.relative_to(static_root)
    except ValueError:
        return ""

    if not candidate.is_file():
        return ""

    return path.as_posix()


def safe_cover_path(value):
    """
    Memvalidasi cover buku di static/images/.
    """

    raw = literal_value(value).strip().replace("\\", "/")

    if not raw:
        return ""

    path = PurePosixPath(raw)

    if path.is_absolute() or ".." in path.parts:
        return ""

    if not path.parts or path.parts[0] != "images":
        return ""

    if len(path.parts) < 2:
        return ""

    candidate = (
        BASE_DIR / "static" / Path(*path.parts)
    ).resolve()

    static_root = (BASE_DIR / "static").resolve()

    try:
        candidate.relative_to(static_root)
    except ValueError:
        return ""

    if not candidate.is_file():
        return ""

    return path.as_posix()


# ==================================================
# MEMBANGUN DATA DARI ONTOLOGI
# ==================================================

def build_data(graph):

    class_iris = set(
        graph.subjects(RDF.type, OWL.Class)
    )

    object_properties = set(
        graph.subjects(RDF.type, OWL.ObjectProperty)
    )

    data_properties = set(
        graph.subjects(RDF.type, OWL.DatatypeProperty)
    )

    individuals = set(
        graph.subjects(RDF.type, OWL.NamedIndividual)
    )

    asserted_types = defaultdict(set)

    for individual in individuals:

        for cls in graph.objects(individual, RDF.type):

            if cls != OWL.NamedIndividual and cls in class_iris:
                asserted_types[individual].add(cls)

    inferred_types = defaultdict(set)
    inverse_assertions = set()

    # ==================================================
    # INFERENSI DOMAIN, RANGE, DAN INVERSE PROPERTY
    # ==================================================

    for prop in object_properties:

        domain = set(graph.objects(prop, RDFS.domain))
        range_ = set(graph.objects(prop, RDFS.range))

        inverses = set(graph.objects(prop, OWL.inverseOf))
        inverses.update(graph.subjects(OWL.inverseOf, prop))

        for subject, obj in graph.subject_objects(prop):

            if subject in individuals:

                for cls in domain:

                    if (
                        cls in class_iris
                        and cls not in asserted_types[subject]
                    ):
                        inferred_types[subject].add(cls)

            if obj in individuals:

                for cls in range_:

                    if (
                        cls in class_iris
                        and cls not in asserted_types[obj]
                    ):
                        inferred_types[obj].add(cls)

            for inv in inverses:
                inverse_assertions.add((obj, inv, subject))

    # ==================================================
    # PENGARANG PRODUKTIF
    # ==================================================

    productive_class = PERP.PengarangProduktif

    author_books = defaultdict(set)

    for book, author in graph.subject_objects(PERP.ditulisOleh):
        author_books[author].add(book)

    for author, book in graph.subject_objects(PERP.menulis):
        author_books[author].add(book)

    productive_authors = set()

    for author, books_for_author in author_books.items():

        if len(books_for_author) >= 2:

            productive_authors.add(author)

            if (
                productive_class in class_iris
                and productive_class not in asserted_types[author]
            ):
                inferred_types[author].add(productive_class)

    # ==================================================
    # INFERENSI SUBCLASS
    # ==================================================

    for individual, types in list(asserted_types.items()):

        for cls in list(types):

            for parent in graph.objects(cls, RDFS.subClassOf):

                if parent in class_iris and parent not in types:
                    inferred_types[individual].add(parent)

    # ==================================================
    # FUNGSI PEMBACA DATA PROPERTY
    # ==================================================

    def get_values(subject, prop):
        return list(graph.objects(subject, prop))

    def first_value(subject, prop, default=""):

        values = get_values(subject, prop)

        return literal_value(values[0]) if values else default

    def related_name(subject, prop):

        values = get_values(subject, prop)

        return local_name(values[0]) if values else "—"

    # ==================================================
    # DATA BUKU
    # ==================================================

    books = []

    for individual in sorted(
        individuals,
        key=lambda x: local_name(x).lower()
    ):

        types = asserted_types[individual] | inferred_types[individual]

        if not (
            PERP.buku in types
            or PERP.BukuFiksi in types
            or PERP.BukuReferensi in types
        ):
            continue

        cover_value = first_value(
            individual,
            PERP.gambarSampul,
            ""
        )

        books.append({

            "id": local_name(individual),

            "title": first_value(
                individual,
                PERP.judul,
                local_name(individual)
            ),

            "isbn": first_value(
                individual,
                PERP.isbn,
                "—"
            ),

            "year": first_value(
                individual,
                PERP.tahunTerbit,
                "—"
            ),

            "pages": first_value(
                individual,
                PERP.jumlahHalaman,
                "—"
            ),

            "author": related_name(
                individual,
                PERP.ditulisOleh
            ),

            "publisher": related_name(
                individual,
                PERP.diterbitkanOleh
            ),

            "subject": related_name(
                individual,
                PERP.bersubjek
            ),

            "cover": safe_cover_path(cover_value),

            "types": sorted(
                local_name(x)
                for x in (
                    asserted_types[individual]
                    | inferred_types[individual]
                )
            ),

        })

    # Memetakan URI buku ke data buku untuk profil pengarang.
    book_lookup = {
        PERP[book["id"]]: book
        for book in books
    }

    # ==================================================
    # DATA PENGARANG DAN PROFIL
    # ==================================================

    authors = []

    for individual in sorted(
        individuals,
        key=lambda x: local_name(x).lower()
    ):

        types = asserted_types[individual] | inferred_types[individual]

        if PERP.pengarang not in types:
            continue

        author_book_uris = author_books[individual]

        author_book_details = []

        for book_uri in author_book_uris:

            book_data = book_lookup.get(book_uri)

            if book_data:
                author_book_details.append(book_data)

        author_book_details.sort(
            key=lambda book: book["title"].lower()
        )

        photo_value = first_value(
            individual,
            PERP.fotoPengarang,
            ""
        )

        authors.append({

            "id": local_name(individual),

            "name": first_value(
                individual,
                PERP.namaPengarang,
                local_name(individual)
            ),

            "book_count": len(author_book_uris),

            "productive": individual in productive_authors,

            "books": sorted(
                local_name(book)
                for book in author_book_uris
            ),

            "book_details": author_book_details,

            "photo": safe_static_image_path(
                photo_value,
                "pengarang"
            ),

            "biography": first_value(
                individual,
                PERP.biografiPengarang,
                "Biografi pengarang belum tersedia."
            ),

            "birthplace": first_value(
                individual,
                PERP.tempatLahirPengarang,
                "Belum tersedia"
            ),

            "birth_date": first_value(
                individual,
                PERP.tanggalLahirPengarang,
                ""
            ),

        })

    # ==================================================
    # DATA ANGGOTA
    # ==================================================

    members = []

    for individual in sorted(
        individuals,
        key=lambda x: local_name(x).lower()
    ):

        types = asserted_types[individual] | inferred_types[individual]

        if (
            PERP.anggota not in types
            and PERP.Mahasiswa not in types
            and PERP.Dosen not in types
        ):
            continue

        members.append({

            "id": local_name(individual),

            "name": first_value(
                individual,
                PERP.namaAnggota,
                local_name(individual)
            ),

            "date": first_value(
                individual,
                PERP.tanggalDaftar,
                "—"
            ),

            "type": ", ".join(
                sorted(
                    local_name(x)
                    for x in types
                    if x in {
                        PERP.Mahasiswa,
                        PERP.Dosen,
                        PERP.anggota
                    }
                )
            ) or "Anggota",

        })

    # ==================================================
    # PENERBIT DAN SUBJEK
    # ==================================================

    publishers = sorted({
        book["publisher"]
        for book in books
        if book["publisher"] != "—"
    })

    subjects = sorted({
        book["subject"]
        for book in books
        if book["subject"] != "—"
    })

    # ==================================================
    # PEMERIKSAAN DISJOINT
    # ==================================================

    disjoint_pairs = set()

    for left, right in graph.subject_objects(OWL.disjointWith):

        disjoint_pairs.add((left, right))
        disjoint_pairs.add((right, left))

    consistency_issues = []

    for individual in individuals:

        all_types = (
            asserted_types[individual]
            | inferred_types[individual]
        )

        for left, right in disjoint_pairs:

            if left in all_types and right in all_types:

                consistency_issues.append({

                    "individual": local_name(individual),
                    "left": local_name(left),
                    "right": local_name(right),

                })

    # ==================================================
    # BARIS INFERENSI
    # ==================================================

    inferred_rows = []

    for individual, types in inferred_types.items():

        for cls in types:

            inferred_rows.append({

                "individual": local_name(individual),
                "type": local_name(cls),

            })

    # ==================================================
    # BARIS INVERSE PROPERTY
    # ==================================================

    inverse_rows = []

    for subject, prop, obj in sorted(
        inverse_assertions,
        key=lambda x: (
            local_name(x[0]),
            local_name(x[1]),
            local_name(x[2])
        )
    ):

        inverse_rows.append({

            "subject": local_name(subject),
            "property": local_name(prop),
            "object": local_name(obj),

        })

    # ==================================================
    # HASIL AKHIR
    # ==================================================

    return {

        "graph": graph,

        "books": books,

        "authors": authors,

        "members": members,

        "publishers": publishers,

        "subjects": subjects,

        "class_count": len(class_iris),

        "object_property_count": len(object_properties),

        "data_property_count": len(data_properties),

        "individual_count": len(individuals),

        "triple_count": len(graph),

        "productive_authors": [
            author for author in authors
            if author["productive"]
        ],

        "inferred_rows": sorted(
            inferred_rows,
            key=lambda x: (
                x["individual"],
                x["type"]
            )
        ),

        "inverse_rows": inverse_rows,

        "consistency_issues": consistency_issues,

        "inferred_type_count": len(inferred_rows),

        "consistency_ok": not consistency_issues,

    }


def get_data():
    return build_data(load_graph())


# ==================================================
# DASHBOARD
# ==================================================

@app.route("/")
def index():

    data = get_data()

    return render_template(
        "index.html",
        data=data,
        active="dashboard"
    )


# ==================================================
# KATALOG BUKU
# ==================================================

@app.route("/buku")
def book_list():

    data = get_data()

    q = request.args.get("q", "").strip().lower()

    subject = request.args.get("subjek", "").strip()

    books = [

        book for book in data["books"]

        if (

            not q

            or q in book["title"].lower()

            or q in book["author"].lower()

            or q in book["isbn"].lower()

        )

        and (
            not subject
            or book["subject"] == subject
        )

    ]

    return render_template(

        "books.html",

        data=data,

        books=books,

        q=q,

        selected_subject=subject,

        active="books"

    )


@app.route("/buku/<book_id>")
def book_detail(book_id):

    data = get_data()

    book = next(
        (
            book for book in data["books"]
            if book["id"] == book_id
        ),
        None
    )

    if not book:
        abort(404)

    return render_template(

        "book_detail.html",

        data=data,

        book=book,

        active="books"

    )


# ==================================================
# DAFTAR PENGARANG
# ==================================================

@app.route("/pengarang")
def author_list():

    data = get_data()

    return render_template(

        "authors.html",

        data=data,

        active="authors"

    )


# ==================================================
# DETAIL PROFIL PENGARANG
# ==================================================

@app.route("/pengarang/<author_id>")
def author_detail(author_id):

    data = get_data()

    author = next(

        (
            author for author in data["authors"]
            if author["id"] == author_id
        ),

        None

    )

    if not author:
        abort(404)

    return render_template(

        "author_detail.html",

        data=data,

        author=author,

        active="authors"

    )


# ==================================================
# ANGGOTA
# ==================================================

@app.route("/anggota")
def member_list():

    data = get_data()

    return render_template(
        "members.html",
        data=data,
        active="members"
    )


# ==================================================
# ONTOLOGI
# ==================================================

@app.route("/ontologi")
def ontology_view():

    data = get_data()

    return render_template(
        "ontology.html",
        data=data,
        active="ontology"
    )


# ==================================================
# INFERENSI
# ==================================================

@app.route("/inferensi")
def inference_view():

    data = get_data()

    return render_template(
        "inference.html",
        data=data,
        active="inference"
    )


# ==================================================
# KONSISTENSI PELLET
# ==================================================

@app.route("/konsistensi", methods=["GET", "POST"])
def consistency_view():

    results = None
    total_duration = None
    error_message = None

    if request.method == "POST":

        try:

            results, total_duration = (
                run_pellet_consistency_tests(OWL_FILE)
            )

        except PelletConfigurationError as exc:

            error_message = str(exc)

        except Exception as exc:

            app.logger.exception(
                "Kesalahan saat menjalankan Pellet"
            )

            error_message = f"Pellet gagal dijalankan: {exc}"

    return render_template(

        "consistency.html",

        results=results,

        total_duration=total_duration,

        error_message=error_message,

        active="consistency"

    )


# ==================================================
# HALAMAN 404
# ==================================================

@app.errorhandler(404)
def not_found(error):

    return render_template("404.html"), 404


# ==================================================
# MENJALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":

    if not OWL_FILE.exists():

        raise FileNotFoundError(
            f"File ontologi tidak ditemukan: {OWL_FILE}"
        )

    app.run(debug=True)
