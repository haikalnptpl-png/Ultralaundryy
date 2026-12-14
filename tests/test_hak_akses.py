"""tests/test_hak_akses.py — uji matriks izin dan penolakan akses 3 peran.

Pengujian ini menguji **lapisan antarmuka** (``app.py``) dan modul
``keamanan.py`` tempat RBAC ditegakkan: ``IZIN``, ``boleh()``, ``menu_untuk()``,
dan penjaga ``butuh()``. ``database.py`` adalah lapisan data yang tidak
memeriksa peran; ``app.py`` hanya meneruskan panggilan ke ``keamanan.py``.

Cakupan:

  * susunan ``IZIN`` dan ``MATRIKS_IZIN`` tidak saling bertentangan;
  * tidak ada peran yang mewarisi izin peran lain;
  * menu tiap peran hanya memuat halaman yang diizinkan;
  * ``butuh()`` menerima peran yang berwenang dan menolak sisanya;
  * setiap halaman terlindungi benar-benar berhenti sebelum merender data
    ketika peran tidak berwenang;
  * celah yang ditemukan ditandai ``xfail(strict=True)`` agar terlihat jelas
    dan otomatis menjadi peringatan bila kelak diperbaiki.

Jalankan dengan:

    python -m pytest tests/test_hak_akses.py -v
"""

from __future__ import annotations

import inspect
import os
import tempfile
from pathlib import Path

import pytest

import app
import database

PERAN = ("owner", "manager", "kasir")
ROOT = Path(__file__).resolve().parents[1]

# Matriks yang menjadi acuan bisnis. Duplikasi ini disengaja: bila app.py
# berubah tanpa sengaja, test ini gagal dan memaksa peninjauan ulang.
IZIN_DIHARAPKAN = {
    "lihat_operasional": {"kasir"},
    "catat_nota": {"kasir"},
    "lihat_riwayat": {"kasir"},
    "lihat_pelanggan": {"manager"},
    "kelola_pelanggan": {"manager"},
    "kelola_barang": {"manager"},
    "batalkan_nota": {"manager"},
    "kelola_akun": {"manager"},
    "dasbor_owner": {"owner"},
    "ubah_sandi": {"kasir", "manager", "owner"},
}

MATRIKS_DIHARAPKAN = [
    ("Menetapkan akun saat setup awal", False, True, False),
    ("Melihat Beranda (ringkasan bisnis)", True, False, False),
    ("Melihat Laporan", True, False, False),
    ("Mengunduh Laporan", True, False, False),
    ("Melihat Jejak Audit (log aktivitas)", True, False, False),
    ("Mengelola Data Pelanggan", False, True, False),
    ("Mengelola Kategori & Layanan", False, True, False),
    ("Mengakses Dasbor Kasir", False, False, True),
    ("Melakukan transaksi laundry (input pesanan & pembayaran)", False, False, True),
    ("Mencetak / mengunduh nota transaksi", False, False, True),
    ("Mengganti kata sandi sendiri", True, True, True),
    ("Login dan keluar dari akun", True, True, True),
]

# Label pada MATRIKS_IZIN -> tindakan pada IZIN. "Login/logout" tidak punya
# tindakan tersendiri karena semua peran boleh login.
PETA_MATRIKS = {
    "Menetapkan akun saat setup awal": "kelola_akun",
    "Melihat Beranda (ringkasan bisnis)": "dasbor_owner",
    "Melihat Laporan": "dasbor_owner",
    "Mengunduh Laporan": "dasbor_owner",
    "Melihat Jejak Audit (log aktivitas)": "dasbor_owner",
    "Mengelola Data Pelanggan": "lihat_pelanggan",
    "Mengelola Kategori & Layanan": "kelola_barang",
    "Mengakses Dasbor Kasir": "lihat_operasional",
    "Melakukan transaksi laundry (input pesanan & pembayaran)": "catat_nota",
    "Mencetak / mengunduh nota transaksi": "lihat_riwayat",
    "Mengganti kata sandi sendiri": "ubah_sandi",
}

MENU_DIHARAPKAN = {
    "owner": ["🏠  Beranda", "📊  Laporan", "🔒  Jejak Audit", "📘  Panduan Akses"],
    "manager": ["👥  Data Pelanggan", "🧺  Kategori & Layanan", "🔐  Kelola Akun"],
    "kasir": ["🛒  Kasir"],
}

# Halaman yang sudah memanggil butuh(...) di baris pertama.
HALAMAN_TERJAGA = [
    ("halaman_beranda", "dasbor_owner"),
    ("halaman_laporan", "dasbor_owner"),
    ("halaman_audit", "dasbor_owner"),
    ("halaman_pelanggan", "lihat_pelanggan"),
    ("halaman_kategori_layanan", "kelola_barang"),
    ("halaman_kasir", "catat_nota"),
    ("halaman_kelola_akun", "kelola_akun"),
]

KASUS_BOLEH = [
    (peran, tindakan, peran in peran_yang_boleh)
    for tindakan, peran_yang_boleh in IZIN_DIHARAPKAN.items()
    for peran in PERAN
]

KASUS_MENOLAK = []
for _nama, _tindakan in HALAMAN_TERJAGA:
    for _peran in PERAN:
        if _peran not in IZIN_DIHARAPKAN[_tindakan]:
            KASUS_MENOLAK.append((_nama, _tindakan, _peran))


# ------------------------------------------------------------------ fixture

@pytest.fixture
def db_sementara():
    """DB sementara hanya untuk test yang benar-benar menjalankan aplikasi."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    asli = database.PATH_DB
    database.PATH_DB = Path(path)
    database.inisialisasi()
    try:
        yield Path(path)
    finally:
        database.PATH_DB = asli
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


# ------------------------------------------------------------------ izin

def test_izin_hanya_memuat_tiga_peran_sah():
    assert set(app.IZIN) == set(IZIN_DIHARAPKAN)
    for peran_yang_boleh in app.IZIN.values():
        assert peran_yang_boleh <= set(PERAN), "IZIN memuat peran yang tidak dikenal"


@pytest.mark.parametrize("tindakan,peran_diharapkan", IZIN_DIHARAPKAN.items())
def test_izin_sesuai_pemisahan_tugas(tindakan, peran_diharapkan):
    assert app.IZIN[tindakan] == set(peran_diharapkan)


def test_tidak_ada_peran_yang_mewarisi_izin_peran_lain():
    aksi = {
        peran: {tindakan for tindakan, peran_yang_boleh in app.IZIN.items()
                if peran in peran_yang_boleh}
        for peran in PERAN
    }
    assert aksi["owner"] == {"dasbor_owner", "ubah_sandi"}
    assert aksi["manager"] == {
        "lihat_pelanggan", "kelola_pelanggan", "kelola_barang",
        "batalkan_nota", "kelola_akun", "ubah_sandi",
    }
    assert aksi["kasir"] == {"lihat_operasional", "catat_nota", "lihat_riwayat", "ubah_sandi"}
    # Hanya ubah sandi yang dimiliki bersama; tidak ada aksi operasional bersama.
    assert aksi["owner"] & aksi["manager"] & aksi["kasir"] == {"ubah_sandi"}
    assert aksi["owner"] & aksi["kasir"] == {"ubah_sandi"}
    assert aksi["manager"] & aksi["kasir"] == {"ubah_sandi"}


@pytest.mark.parametrize("peran,tindakan,diharapkan", KASUS_BOLEH)
def test_boleh(peran, tindakan, diharapkan):
    assert app.boleh(peran, tindakan) is diharapkan


@pytest.mark.parametrize("peran", PERAN)
def test_boleh_tindakan_tidak_dikenal_selalu_false(peran):
    assert app.boleh(peran, "aksi_yang_tidak_ada") is False


@pytest.mark.parametrize("peran", ("", "tamu", "admin", "superadmin", "Owner"))
def test_peran_tidak_dikenal_tidak_punya_izin_operasional(peran):
    for tindakan in app.IZIN:
        if tindakan != "ubah_sandi":
            assert app.boleh(peran, tindakan) is False


def test_tabel_matriks_identik_dengan_acuan():
    assert [tuple(baris) for baris in app.MATRIKS_IZIN] == MATRIKS_DIHARAPKAN


@pytest.mark.parametrize("label,tindakan", PETA_MATRIKS.items())
def test_matriks_konsisten_dengan_izin(label, tindakan):
    baris = next(b for b in app.MATRIKS_IZIN if b[0] == label)
    diharapkan = tuple(peran in app.IZIN[tindakan] for peran in ("owner", "manager", "kasir"))
    assert baris[1:] == diharapkan, f"baris '{label}' tidak cocok dengan IZIN['{tindakan}']"


# ------------------------------------------------------------------ menu

@pytest.mark.parametrize("peran,menu", MENU_DIHARAPKAN.items())
def test_menu_hanya_memuat_halaman_yang_diizinkan(peran, menu):
    assert app.menu_untuk(peran) == menu


def test_menu_peran_asing_tidak_membuka_izin():
    # menu_untuk() memakai fallback "Kasir" agar UI tidak kosong, tetapi
    # halaman Kasir tetap dijaga butuh("catat_nota") dan menolak peran asing.
    assert app.menu_untuk("tamu") == ["🛒  Kasir"]
    assert app.boleh("tamu", "catat_nota") is False


# ------------------------------------------------------------------ butuh

@pytest.mark.parametrize("peran,tindakan,diharapkan", KASUS_BOLEH)
def test_butuh_menegakkan_izin(monkeypatch, peran, tindakan, diharapkan):
    pesan: list[str] = []
    monkeypatch.setattr(app, "peran_sekarang", lambda: peran)
    monkeypatch.setattr(app.st, "error", lambda teks, **_: pesan.append(str(teks)))

    assert app.butuh(tindakan) is diharapkan
    if diharapkan:
        assert pesan == []
    else:
        assert len(pesan) == 1
        assert "Akses ditolak" in pesan[0]
        assert app.LABEL_PERAN[peran] in pesan[0]


# ------------------------------------------------------------------ halaman

@pytest.mark.parametrize("nama,tindakan,peran", KASUS_MENOLAK)
def test_halaman_menolak_peran_tidak_berwenang(monkeypatch, nama, tindakan, peran):
    pesan: list[str] = []
    monkeypatch.setattr(app, "peran_sekarang", lambda: peran)
    monkeypatch.setattr(app.st, "error", lambda teks, **_: pesan.append(str(teks)))

    # Fungsi harus langsung kembali setelah butuh() menolak, tanpa menyentuh
    # database atau merender data halaman.
    assert getattr(app, nama)() is None
    assert pesan, f"{nama} tidak menampilkan pesan penolakan untuk peran {peran}"
    assert "Akses ditolak" in pesan[0]
    assert app.LABEL_PERAN[peran] in pesan[0]


@pytest.mark.parametrize("nama,tindakan", HALAMAN_TERJAGA)
def test_halaman_memanggil_butuh(nama, tindakan):
    sumber = inspect.getsource(getattr(app, nama))
    assert f'butuh("{tindakan}")' in sumber, (
        f"{nama} tidak memanggil butuh('{tindakan}') — akses dapat lolos bila "
        "menu atau session_state dimanipulasi."
    )


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Celah teridentifikasi: halaman_panduan_akses() belum memanggil "
        "butuh('dasbor_owner'). Halaman ini hanya dijaga menu_untuk() dan "
        "dispatch main(), sehingga pemanggilan langsung tidak ditolak. "
        "Halaman hanya berisi teks statis, jadi dampaknya rendah; xfail ini "
        "akan berubah menjadi XPASS bila penjaga ditambahkan."
    ),
)
@pytest.mark.parametrize("peran", ["manager", "kasir"])
def test_panduan_akses_belum_menolak_non_owner(monkeypatch, peran):
    pesan: list[str] = []
    monkeypatch.setattr(app, "peran_sekarang", lambda: peran)
    monkeypatch.setattr(app.st, "error", lambda teks, **_: pesan.append(str(teks)))

    app.halaman_panduan_akses()
    assert pesan, "halaman_panduan_akses tidak menampilkan pesan penolakan"


# ------------------------------------------------------- uji antarmuka nyata

def _akun_demo(peran: str) -> dict:
    akun = {
        "owner": ("admin", "admin123"),
        "manager": ("manager", "Manajerksr0"),
        "kasir": ("deyra", "Deyraksr1"),
    }[peran]
    user = database.cek_login(*akun)
    assert user is not None and user["role"] == peran
    return user


def test_sidebar_hanya_menampilkan_menu_per_peran(db_sementara):
    """Menjalankan app.py sungguhan lewat AppTest untuk tiga peran."""
    from streamlit.testing.v1 import AppTest

    for peran in PERAN:
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
        at.session_state["user"] = _akun_demo(peran)
        at.session_state["keranjang"] = []
        at.run()

        assert not at.exception, f"app.py error untuk peran {peran}: {at.exception}"
        assert at.sidebar.radio, f"sidebar tidak dirender untuk peran {peran}"
        opsi = list(at.sidebar.radio[0].options)
        assert opsi == app.menu_untuk(peran), (
            f"menu sidebar peran {peran} tidak sesuai matriks: {opsi}"
        )
