"""test_app.py — Uji otomatis untuk lapisan data ULTRA LAUNDRY.

Pengujian ini menggunakan basis data sementara di memori (/tmp) agar tidak
mengubah ``laundry.db`` produksi. Fokus pengujian:

    * autentikasi multiuser (login, hash password, ubah password),
    * CRUD pelanggan, kategori, layanan,
    * transaksi dan detailnya (harga tersimpan saat nota dibuat),
    * pembatalan nota,
    * jejak audit,
    * pelaporan berbasis periode.

Jalankan dengan:

    python -m pytest test_app.py -v
"""

from __future__ import annotations

import os
import sqlite3
import tempfile
from pathlib import Path

import pytest

import database


# ------------------------------------------------------------------ fixture

@pytest.fixture(autouse=True)
def db_temporary():
    """Mengalihkan database ke file sementara untuk setiap test."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    original = database.PATH_DB
    database.PATH_DB = Path(path)
    database.inisialisasi()
    yield
    database.PATH_DB = original
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


# ------------------------------------------------------------------ auth

def test_user_awal_tersedia():
    owner = database.cek_login("admin", "admin123")
    assert owner is not None
    assert owner["role"] == "owner"

    manager = database.cek_login("manager", "Manajerksr0")
    assert manager is not None
    assert manager["role"] == "manager"

    kasir = database.cek_login("deyra", "Deyraksr1")
    assert kasir is not None
    assert kasir["role"] == "kasir"


# ------------------------------------------------------- peran & hak akses

def test_tiga_peran_didukung():
    """CHECK constraint role harus menerima kasir, manager, dan owner."""
    for peran in ("kasir", "manager", "owner"):
        database.tambah_akun(f"uji_{peran}", f"Uji {peran}", "sandi123", peran)
        akun = database.cek_login(f"uji_{peran}", "sandi123")
        assert akun["role"] == peran


def test_role_tidak_valid_ditolak():
    with pytest.raises(ValueError):
        database.tambah_akun("uji_salah", "Uji Salah", "sandi123", "superadmin")


def test_daftar_akun_urut_peran():
    akun = database.daftar_akun()
    peran = [a["role"] for a in akun]
    assert peran[0] == "owner"
    assert peran.index("manager") < peran.index("kasir")


def test_ubah_role_akun():
    kasir = database.cek_login("deyra", "Deyraksr1")
    assert database.ubah_role_akun(kasir["id_user"], "manager")
    assert database.akun_ber_id(kasir["id_user"])["role"] == "manager"

    assert database.ubah_role_akun(kasir["id_user"], "kasir")
    assert database.akun_ber_id(kasir["id_user"])["role"] == "kasir"


def test_ubah_role_tidak_valid_ditolak():
    kasir = database.cek_login("deyra", "Deyraksr1")
    with pytest.raises(ValueError):
        database.ubah_role_akun(kasir["id_user"], "admin")


def test_nonaktif_akun_tidak_bisa_login():
    kasir = database.cek_login("reva", "Revaksr4")
    assert database.set_aktif_akun(kasir["id_user"], False)
    assert database.cek_login("reva", "Revaksr4") is None

    assert database.set_aktif_akun(kasir["id_user"], True)
    assert database.cek_login("reva", "Revaksr4") is not None


def test_reset_password_oleh_manager():
    kasir = database.cek_login("latifa", "Latifaksr3")
    assert database.reset_password(kasir["id_user"], "sandibaru1")
    assert database.cek_login("latifa", "sandibaru1") is not None
    assert database.cek_login("latifa", "Latifaksr3") is None


def test_reset_password_terlalu_pendek():
    kasir = database.cek_login("latifa", "Latifaksr3")
    with pytest.raises(ValueError):
        database.reset_password(kasir["id_user"], "abc")


def test_lapisan_data_tidak_memeriksa_peran():
    """Lapisan data menerima ``id_user`` apa pun; RBAC ditegakkan di app.py.

    ``simpan_transaksi()`` tidak mengetahui peran. Halaman Kasir dijaga
    ``butuh("catat_nota")``, sehingga Manager tidak dapat mencapai fungsi ini
    lewat antarmuka. Test ini mendokumentasikan batas lapisan, bukan izin
    Manager untuk mencatat nota.
    """
    manager = database.cek_login("manager", "Manajerksr0")
    pel = database.tambah_pelanggan("Gita", "087777777777", "Jl. Teratai")
    kat = database.tambah_kategori("Pakaian Manager", "")
    lay = database.tambah_layanan("LYN-MGR", "Cuci Komplit Mgr", "kg", 7000, kat)

    id_trx = database.simpan_transaksi(
        "NOTA-MGR-001", "2026-12-07", pel, manager["id_user"],
        [{"id_layanan": lay, "berat": 2.0}],
    )
    assert id_trx > 0
    assert database.info_nota("NOTA-MGR-001")["username_kasir"] == "manager"


def test_login_gagal_password_salah():
    assert database.cek_login("admin", "salah") is None


def test_tambah_akun_dan_login():
    database.tambah_akun("kasir_baru", "Kasir Baru", "rahasia123", "kasir")
    user = database.cek_login("kasir_baru", "rahasia123")
    assert user is not None
    assert user["nama_lengkap"] == "Kasir Baru"


def test_ubah_password():
    user = database.cek_login("admin", "admin123")
    assert database.ubah_password(user["id_user"], "admin123", "adminbaru")
    assert database.cek_login("admin", "adminbaru") is not None
    assert database.cek_login("admin", "admin123") is None


# ------------------------------------------------------------------ pelanggan

def test_crud_pelanggan():
    idx = database.tambah_pelanggan("Andi", "081234567890", "Jl. Mawar")
    assert idx > 0

    data = database.pelanggan_ber_id(idx)
    assert data["nama_pelanggan"] == "Andi"

    assert database.ubah_pelanggan(idx, "Andi Wijaya", "081234567890", "Jl. Melati")
    data = database.pelanggan_ber_id(idx)
    assert data["nama_pelanggan"] == "Andi Wijaya"

    assert database.hapus_pelanggan(idx)
    assert database.pelanggan_ber_id(idx) is None


def test_no_hp_harus_unik():
    database.tambah_pelanggan("A", "081111111111", "Alamat A")
    with pytest.raises(sqlite3.IntegrityError):
        database.tambah_pelanggan("B", "081111111111", "Alamat B")


# ------------------------------------------------------------------ kategori & layanan

def test_crud_kategori_dan_layanan():
    id_kat = database.tambah_kategori("Sepatu", "Cucian sepatu")
    assert id_kat > 0

    id_lay = database.tambah_layanan("LYN-SEP", "Cuci Sepatu", "pcs", 15000, id_kat)
    assert id_lay > 0

    lay = database.layanan_ber_id(id_lay)
    assert lay["nama_layanan"] == "Cuci Sepatu"

    assert database.ubah_layanan(id_lay, "LYN-SEP", "Cuci Sepatu Express", "pcs", 20000, id_kat)
    lay = database.layanan_ber_id(id_lay)
    assert lay["tarif_per_kg"] == 20000

    # Kategori masih dipakai layanan, hapus ditolak.
    with pytest.raises(sqlite3.IntegrityError):
        database.hapus_kategori(id_kat)

    assert database.hapus_layanan(id_lay)
    assert database.hapus_kategori(id_kat)


# ------------------------------------------------------------------ transaksi

def test_simpan_transaksi_dan_total_dinamis():
    pel = database.tambah_pelanggan("Budi", "082222222222", "Jl. Kenanga")
    kat = database.tambah_kategori("Pakaian Test", "")
    lay = database.tambah_layanan("LYN-PAK", "Cuci Komplit", "kg", 7000, kat)
    owner = database.cek_login("admin", "admin123")

    id_trx = database.simpan_transaksi(
        "NOTA-TEST-001", "2026-12-01", pel, owner["id_user"],
        [{"id_layanan": lay, "berat": 3.0}],
    )
    assert id_trx > 0

    info = database.info_nota("NOTA-TEST-001")
    assert info["nama_pelanggan"] == "Budi"

    rincian = database.rincian_nota("NOTA-TEST-001")
    assert len(rincian) == 1
    assert rincian[0]["subtotal"] == 21000

    # Ubah tarif layanan, total nota lama tetap.
    database.ubah_layanan(lay, "LYN-PAK", "Cuci Komplit", "kg", 9000, kat)
    rincian = database.rincian_nota("NOTA-TEST-001")
    assert rincian[0]["harga_satuan"] == 7000
    assert rincian[0]["subtotal"] == 21000


def test_berat_sama_digabung():
    pel = database.tambah_pelanggan("Citra", "083333333333", "Jl. Anggrek")
    kat = database.tambah_kategori("Karpet Test", "")
    lay = database.tambah_layanan("LYN-KAR", "Cuci Karpet", "kg", 8000, kat)
    owner = database.cek_login("admin", "admin123")

    database.simpan_transaksi(
        "NOTA-TEST-002", "2026-12-02", pel, owner["id_user"],
        [{"id_layanan": lay, "berat": 2.0}, {"id_layanan": lay, "berat": 3.0}],
    )
    rincian = database.rincian_nota("NOTA-TEST-002")
    assert len(rincian) == 1
    assert rincian[0]["berat"] == 5.0


def test_pembatalan_menyimpan_nota_dan_jejak():
    pel = database.tambah_pelanggan("Dedi", "084444444444", "Jl. Cempaka")
    kat = database.tambah_kategori("Boneka Test", "")
    lay = database.tambah_layanan("LYN-BON", "Cuci Boneka", "pcs", 12000, kat)
    owner = database.cek_login("admin", "admin123")
    manager = database.cek_login("manager", "Manajerksr0")

    database.simpan_transaksi(
        "NOTA-TEST-003", "2026-12-03", pel, owner["id_user"],
        [{"id_layanan": lay, "berat": 2.0}],
    )
    assert database.info_nota("NOTA-TEST-003") is not None
    assert database.batalkan_transaksi("NOTA-TEST-003", "Salah input berat", manager)
    nota = database.info_nota("NOTA-TEST-003")
    assert nota["status"] == "dibatalkan"
    assert nota["alasan_batal"] == "Salah input berat"
    assert nota["username_pembatal"] == "manager"
    assert nota["dibatalkan_pada"]
    assert len(database.rincian_nota("NOTA-TEST-003")) == 1
    assert database.daftar_audit(aksi="BATAL")[0]["id_referensi"] == "NOTA-TEST-003"


def test_hanya_manager_aktif_dapat_membatalkan_nota():
    pel = database.tambah_pelanggan("Pelanggan Uji", "084444444445", "Jl. Uji")
    kasir = database.cek_login("deyra", "Deyraksr1")
    layanan = database.daftar_layanan_aktif()[0]
    database.simpan_transaksi(
        "NOTA-TEST-004", "2026-12-03", pel, kasir["id_user"],
        [{"id_layanan": layanan["id_layanan"], "berat": 1.0}],
    )

    with pytest.raises(PermissionError):
        database.batalkan_transaksi("NOTA-TEST-004", "Salah input", kasir)
    with pytest.raises(ValueError, match="wajib"):
        database.batalkan_transaksi(
            "NOTA-TEST-004", " ", database.cek_login("manager", "Manajerksr0")
        )
    assert database.info_nota("NOTA-TEST-004")["status"] == "aktif"


# ------------------------------------------------------------------ audit

def test_audit_tersimpan():
    database.catat_audit(1, "admin", "LOGIN", "AUTH", detail="uji")
    logs = database.daftar_audit()
    assert len(logs) == 1
    assert logs[0]["aksi"] == "LOGIN"
    assert logs[0]["username"] == "admin"


def test_ringkasan_audit():
    database.catat_audit(1, "admin", "CREATE", "TRANSAKSI", id_referensi="NOTA-1")
    database.catat_audit(1, "admin", "BATAL", "TRANSAKSI", id_referensi="NOTA-1")
    ringkas = database.ringkasan_audit()
    assert ringkas["transaksi"] == 1
    assert ringkas["pembatalan"] == 1


# ------------------------------------------------------------------ laporan

def test_laporan_periode():
    pel = database.tambah_pelanggan("Eka", "085555555555", "Jl. Dahlia")
    kat = database.tambah_kategori("Selimut Test", "")
    lay = database.tambah_layanan("LYN-SEL", "Cuci Selimut", "kg", 10000, kat)
    owner = database.cek_login("admin", "admin123")

    database.simpan_transaksi(
        "NOTA-DEC", "2026-12-05", pel, owner["id_user"],
        [{"id_layanan": lay, "berat": 4.0}],
    )

    omzet = database.omzet_rentang("2026-12-01", "2026-12-31")
    assert omzet["jumlah_transaksi"] == 1
    assert omzet["total_pendapatan"] == 40000

    per_kat = database.laporan_per_kategori_rentang("2026-12-01", "2026-12-31")
    assert len(per_kat) == 1
    assert per_kat[0]["total"] == 40000

    nota = database.daftar_nota(mulai="2026-12-01", sampai="2026-12-31")
    assert len(nota) == 1
    assert nota[0]["kode_nota"] == "NOTA-DEC"


# ------------------------------------------------------------------ batasan

def test_pelanggan_punya_nota_tidak_bisa_dihapus():
    pel = database.tambah_pelanggan("Fajar", "086666666666", "Jl. Sakura")
    kat = database.tambah_kategori("Sprei Test", "")
    lay = database.tambah_layanan("LYN-SPR", "Cuci Sprei", "pcs", 8000, kat)
    owner = database.cek_login("admin", "admin123")

    database.simpan_transaksi(
        "NOTA-FAJAR", "2026-12-06", pel, owner["id_user"],
        [{"id_layanan": lay, "berat": 1.0}],
    )
    with pytest.raises(sqlite3.IntegrityError):
        database.hapus_pelanggan(pel)


# ------------------------------------------------------------------ migrasi

def test_fk_user_lama_diperbaiki():
    """DB yang sempat setengah migrasi (FK menunjuk ``user_lama``) dipulihkan.

    Ini mereproduksi database bawaan repo yang membuat Streamlit gagal dengan
    ``no such table: main.user_lama`` saat menyimpan nota.
    """
    conn = sqlite3.connect(database.PATH_DB)
    conn.execute("PRAGMA foreign_keys = OFF")
    conn.execute("ALTER TABLE user RENAME TO user_lama")
    conn.executescript(
        """
        CREATE TABLE user (
            id_user        INTEGER PRIMARY KEY AUTOINCREMENT,
            username       TEXT NOT NULL UNIQUE COLLATE NOCASE,
            nama_lengkap   TEXT NOT NULL,
            password_hash  TEXT NOT NULL,
            role           TEXT NOT NULL DEFAULT 'kasir',
            aktif          INTEGER NOT NULL DEFAULT 1,
            dibuat_pada    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            terakhir_login TEXT
        );
        INSERT INTO user (id_user, username, nama_lengkap, password_hash, role, aktif)
            SELECT id_user, username, nama_lengkap, password_hash, role, aktif
              FROM user_lama;
        DROP TABLE user_lama;
        """
    )
    conn.commit()
    # Pastikan kondisi rusak benar-benar terjadi.
    assert "user_lama" in str(conn.execute("PRAGMA foreign_key_list(transaksi)").fetchall())
    conn.close()

    database.inisialisasi()

    conn = sqlite3.connect(database.PATH_DB)
    tabel_fk = {r[2] for r in conn.execute("PRAGMA foreign_key_list(transaksi)")}
    assert "user_lama" not in tabel_fk
    assert "user" in tabel_fk
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
    conn.close()

    # Operasi yang tadinya gagal kini berhasil.
    owner = database.cek_login("admin", "admin123")
    pel = database.tambah_pelanggan("Pulih", "087777000111", "Jl. Pulih")
    lay = database.daftar_layanan_aktif()[0]
    assert database.simpan_transaksi(
        "NOTA-PULIH-001", "2026-12-10", pel, owner["id_user"],
        [{"id_layanan": lay["id_layanan"], "berat": 1.0}],
    ) > 0


def test_bangun_ulang_user_tidak_merusak_fk():
    """Membangun ulang tabel user untuk peran ``manager`` tidak membuat FK yatim."""
    conn = sqlite3.connect(database.PATH_DB)
    conn.execute("PRAGMA foreign_keys = OFF")
    conn.executescript(
        """
        DROP TABLE user;
        CREATE TABLE user (
            id_user        INTEGER PRIMARY KEY AUTOINCREMENT,
            username       TEXT NOT NULL UNIQUE COLLATE NOCASE,
            nama_lengkap   TEXT NOT NULL,
            password_hash  TEXT NOT NULL,
            role           TEXT NOT NULL DEFAULT 'kasir'
                           CHECK (role IN ('owner', 'kasir')),
            aktif          INTEGER NOT NULL DEFAULT 1
                           CHECK (aktif IN (0, 1)),
            dibuat_pada    TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
            terakhir_login TEXT
        );
        """
    )
    conn.commit()
    conn.close()

    database.inisialisasi()

    conn = sqlite3.connect(database.PATH_DB)
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
    assert all(
        r[2] == "user"
        for r in conn.execute("PRAGMA foreign_key_list(transaksi)")
        if r[3] == "id_user"
    )
    assert "manager" in (
        conn.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='user'"
        ).fetchone()[0]
    )
    conn.close()
    assert database.cek_login("manager", "Manajerksr0") is not None
