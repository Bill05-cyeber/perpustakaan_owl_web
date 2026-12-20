
from pathlib import Path
from time import perf_counter
from uuid import uuid4

import owlready2
from owlready2 import World, sync_reasoner_pellet
from owlready2.base import (
    OwlReadyInconsistentOntologyError,
    OwlReadyJavaError,
)


# ============================================================
# KONFIGURASI JAVA DAN ONTOLOGI
# ============================================================

JAVA_EXE = Path(
    r"C:\Program Files\Eclipse Adoptium"
    r"\jdk-25.0.5.10002-hotspot\bin\java.exe"
)

MAIN_CLASS_NAMES = {
    "buku",
    "pengarang",
    "penerbit",
    "subjek",
    "anggota",
}


class PelletConfigurationError(RuntimeError):
    """Konfigurasi Java atau file ontologi untuk Pellet tidak tersedia."""


# ============================================================
# MEMUAT ONTOLOGI DALAM WORLD TERPISAH
# ============================================================

def _load_isolated_ontology(owl_file):
    """
    Memuat file OWL ke dalam World Owlready2 yang terpisah.

    Menggunakan owlready2.onto_path untuk menghindari masalah
    konversi file URI pada Windows.

    File OWL asli tidak dimodifikasi.
    """

    owl_file = Path(owl_file).resolve()

    # Pastikan file OWL tersedia.
    if not owl_file.is_file():
        raise PelletConfigurationError(
            f"File OWL tidak ditemukan: {owl_file}"
        )

    # Pastikan Java tersedia.
    if not JAVA_EXE.is_file():
        raise PelletConfigurationError(
            f"Java 25 tidak ditemukan: {JAVA_EXE}"
        )

    # Konfigurasi executable Java untuk Owlready2.
    owlready2.JAVA_EXE = str(JAVA_EXE)

    # Buat World terpisah agar pengujian tidak mengubah
    # graph RDFLib atau ontologi pada proses aplikasi utama.
    world = World()

    # Simpan konfigurasi path global sebelum diubah.
    original_onto_path = list(owlready2.onto_path)

    try:
        # Tambahkan direktori file OWL ke pencarian Owlready2.
        owl_directory = str(owl_file.parent)

        if owl_directory not in owlready2.onto_path:
            owlready2.onto_path.insert(0, owl_directory)

        # Muat berdasarkan nama file, bukan file URI.
        onto = world.get_ontology(owl_file.name).load()

        return world, onto

    except Exception:
        # Tutup World jika pemuatan gagal.
        world.close()
        raise

    finally:
        # Kembalikan konfigurasi path global seperti semula.
        owlready2.onto_path[:] = original_onto_path


# ============================================================
# MENJALANKAN PELLET REASONER
# ============================================================

def _run_pellet(onto):
    """
    Menjalankan Pellet pada ontologi yang diberikan.
    """

    sync_reasoner_pellet(
        [onto],
        infer_property_values=True,
        infer_data_property_values=True,
        debug=0,
    )


# ============================================================
# MENCARI PASANGAN KELAS DISJOINT
# ============================================================

def _find_disjoint_main_pair(onto):
    """
    Mengambil dua kelas utama dari axiom disjoint
    yang benar-benar terdapat pada file OWL.
    """

    for axiom in onto.disjoint_classes():

        candidates = [
            entity
            for entity in axiom.entities
            if getattr(entity, "name", "").lower()
            in MAIN_CLASS_NAMES
        ]

        if len(candidates) >= 2:
            return candidates[0], candidates[1]

    return None


# ============================================================
# PENGUJIAN KONSISTENSI PELLET
# ============================================================

def run_pellet_consistency_tests(owl_file):
    """
    Menjalankan tiga tahap pengujian:

    1. Memeriksa konsistensi ontologi asli.
    2. Membuat konflik pada dua kelas disjoint.
    3. Menghapus salah satu tipe konflik dan menguji ulang.

    Seluruh perubahan dilakukan pada World sementara.
    Tidak ada pemanggilan save(), sehingga file OWL asli
    tidak dimodifikasi.
    """

    world, onto = _load_isolated_ontology(owl_file)

    results = []
    all_started = perf_counter()

    try:

        # ====================================================
        # PENGUJIAN 1: ONTOLOGI ASLI
        # ====================================================

        started = perf_counter()

        try:
            _run_pellet(onto)

            results.append({
                "title": "Ontologi asli",
                "status": "consistent",
                "label": "CONSISTENT",
                "detail": (
                    "Pellet tidak menemukan kontradiksi "
                    "pada ontologi asli."
                ),
                "duration": round(
                    perf_counter() - started, 3
                ),
            })

        except OwlReadyInconsistentOntologyError:

            results.append({
                "title": "Ontologi asli",
                "status": "inconsistent",
                "label": "INCONSISTENT",
                "detail": (
                    "Pellet menemukan kontradiksi pada file "
                    "OWL asli. Pengujian konflik dihentikan."
                ),
                "duration": round(
                    perf_counter() - started, 3
                ),
            })

            return (
                results,
                round(perf_counter() - all_started, 3),
            )

        # ====================================================
        # CARI PASANGAN KELAS DISJOINT
        # ====================================================

        pair = _find_disjoint_main_pair(onto)

        if pair is None:

            results.append({
                "title": "Simulasi konflik disjoint",
                "status": "skipped",
                "label": "TIDAK DAPAT DIUJI",
                "detail": (
                    "Tidak ditemukan axiom disjoint yang "
                    "melibatkan minimal dua kelas utama "
                    "(Buku, Pengarang, Penerbit, Subjek, Anggota). "
                    "Periksa deklarasi disjoint di Protégé."
                ),
                "duration": 0,
            })

            return (
                results,
                round(perf_counter() - all_started, 3),
            )

        class_a, class_b = pair

        # Nama individu sementara dibuat unik.
        test_name = (
            f"PelletConflictTest_{uuid4().hex[:8]}"
        )

        # ====================================================
        # PENGUJIAN 2: SIMULASI KONFLIK DISJOINT
        # ====================================================

        # Buat individu sementara dengan dua tipe kelas
        # yang dinyatakan saling disjoint.
        with onto:
            test_individual = class_a(test_name)
            test_individual.is_a.append(class_b)

        started = perf_counter()
        conflict_found = False

        try:
            _run_pellet(onto)

        except OwlReadyInconsistentOntologyError:
            conflict_found = True

        if not conflict_found:

            results.append({
                "title": "Simulasi konflik disjoint",
                "status": "warning",
                "label": "KONFLIK TIDAK TERDETEKSI",
                "detail": (
                    f"Pellet tidak melaporkan inkonsistensi "
                    f"untuk individu {test_name}. "
                    "Periksa axiom disjoint dan assertion tipe."
                ),
                "duration": round(
                    perf_counter() - started, 3
                ),
                "individual": test_name,
                "class_a": class_a.name,
                "class_b": class_b.name,
            })

            return (
                results,
                round(perf_counter() - all_started, 3),
            )

        results.append({
            "title": "Simulasi konflik disjoint",
            "status": "inconsistent",
            "label": "INCONSISTENT — TERDETEKSI",
            "detail": (
                f"Pellet berhasil mendeteksi konflik: "
                f"individu sementara {test_name} diberi tipe "
                f"{class_a.name} dan {class_b.name}, "
                "padahal kedua kelas dinyatakan disjoint."
            ),
            "duration": round(
                perf_counter() - started, 3
            ),
            "individual": test_name,
            "class_a": class_a.name,
            "class_b": class_b.name,
        })

        # ====================================================
        # PENGUJIAN 3: SETELAH KONFLIK DIPERBAIKI
        # ====================================================

        # Hapus salah satu tipe yang bertentangan.
        test_individual.is_a.remove(class_b)

        started = perf_counter()

        try:
            _run_pellet(onto)

            results.append({
                "title": "Setelah konflik diperbaiki",
                "status": "consistent",
                "label": "CONSISTENT",
                "detail": (
                    f"Tipe {class_b.name} dihapus dari "
                    f"individu sementara {test_name}. "
                    "Pellet kembali menyatakan ontologi konsisten."
                ),
                "duration": round(
                    perf_counter() - started, 3
                ),
                "individual": test_name,
                "removed_type": class_b.name,
            })

        except OwlReadyInconsistentOntologyError:

            results.append({
                "title": "Setelah konflik diperbaiki",
                "status": "inconsistent",
                "label": "MASIH INCONSISTENT",
                "detail": (
                    "Pellet masih menemukan kontradiksi "
                    "setelah tipe konflik dihapus. "
                    "Mungkin terdapat konflik lain."
                ),
                "duration": round(
                    perf_counter() - started, 3
                ),
            })

        return (
            results,
            round(perf_counter() - all_started, 3),
        )

    finally:
        # Tutup World sementara.
        # Tidak menyimpan perubahan ke file OWL.
        world.close()
