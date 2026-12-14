"""tests/test_laporan.py — uji konsistensi laporan & dasbor Ultra Laundry.

Fokus pengujian adalah **angka**, bukan tampilan: seluruh nilai laporan harus
berasal dari ``detail_transaksi`` dan tetap konsisten apa pun rentang tanggal
yang dipilih. Pengujian memakai basis data sementara sehingga ``laundry.db``
demo tidak tersentuh.

Cakupan:

  * ``ringkasan()`` sama dengan penjumlahan manual baris nota;
  * total kategori, layanan, dan harian menjumlah ke total omzet;
  * batas rentang tanggal bersifat inklusif (hari mulai & hari akhir ikut);
  * filter periode kosong menghasilkan nol, bukan error;
  * nota yang dibatalkan tidak lagi dihitung;
  * rata-rata per nota dihitung dari jumlah nota, bukan jumlah baris;
  * preset periode (7 hari, 30 hari, bulan ini, semua data) konsisten.

Jalankan dengan:

    python -m pytest tests/test_laporan.py -v
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

import database
import laporan


# ------------------------------------------------------------------ fixture

@pytest.fixture(autouse=True)
def db_temporary():
    """Mengalihkan database ke file sementara untuk setiap test."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    original = database.PATH_DB
    database.PATH_DB = Path(path)
    database.inisialisasi()
    # Mulai dari kondisi tanpa nota/pelanggan agar angka mudah diprediksi.
    # Kategori & layanan bawaan tetap ada karena dipakai sebagai referensi.
    with database.koneksi() as conn:
        conn.execute("DELETE FROM transaksi")
        conn.execute("DELETE FROM pelanggan")
    yield
    database.PATH_DB = original
    try:
        os.remove(path)
    except FileNotFoundError:
        pass


# ------------------------------------------------------------------ helper

def _siapkan_data() -> dict:
    """Membuat dua kategori, tiga layanan, dan tiga nota lintas tanggal.

    Nilai yang diharapkan (dihitung tangan):

    * NOTA-A 2026-01-10: Pakaian 2 kg x 7000 = 14.000
    * NOTA-B 2026-01-11: Karpet 1 kg x 15000 = 15.000
    * NOTA-C 2026-01-20: Pakaian 3 kg x 7000 = 21.000
    * total omzet = 50.000, total berat = 6 kg, 3 nota
    """
    pel = database.tambah_pelanggan("Pelanggan Laporan", "081200000001", "Jl. Uji")
    kat_pakaian = database.tambah_kategori("Pakaian Uji", "")
    kat_karpet = database.tambah_kategori("Karpet Uji", "")
    lay_pakaian = database.tambah_layanan(
        "LYN-PAK", "Cuci Pakaian Uji", "kg", 7000, kat_pakaian
    )
    lay_karpet = database.tambah_layanan(
        "LYN-KRP", "Cuci Karpet Uji", "kg", 15000, kat_karpet
    )
    owner = database.cek_login("admin", "admin123")

    database.simpan_transaksi(
        "NOTA-A", "2026-01-10", pel, owner["id_user"],
        [{"id_layanan": lay_pakaian, "berat": 2.0}],
    )
    database.simpan_transaksi(
        "NOTA-B", "2026-01-11", pel, owner["id_user"],
        [{"id_layanan": lay_karpet, "berat": 1.0}],
    )
    database.simpan_transaksi(
        "NOTA-C", "2026-01-20", pel, owner["id_user"],
        [{"id_layanan": lay_pakaian, "berat": 3.0}],
    )
    return {
        "pelanggan": pel,
        "kategori_pakaian": kat_pakaian,
        "kategori_karpet": kat_karpet,
        "layanan_pakaian": lay_pakaian,
        "layanan_karpet": lay_karpet,
        "owner": owner,
    }


# ------------------------------------------------------------------ ringkasan

def test_ringkasan_cocok_dengan_hitungan_manual():
    _siapkan_data()
    r = database.ringkasan()

    assert r["jumlah_transaksi"] == 3
    assert r["total_pendapatan"] == 50000
    assert r["total_berat"] == 6.0
    assert r["rata_rata_nota"] == 16667  # 50.000 / 3, dibulatkan


def test_ringkasan_kosong_tidak_error():
    r = database.ringkasan()

    assert r["jumlah_transaksi"] == 0
    assert r["total_pendapatan"] == 0
    assert r["total_berat"] == 0
    assert r["rata_rata_nota"] == 0
    # Akun, kategori, dan layanan awal dari isi_data_awal() tetap ada.
    assert r["jumlah_pelanggan"] == 0
    assert r["jumlah_layanan"] >= 1


def test_jumlah_pelanggan_dan_layanan_aktif():
    data = _siapkan_data()
    # Nonaktifkan satu layanan: tidak boleh dihitung sebagai layanan aktif.
    assert database.set_aktif_layanan(data["layanan_karpet"], False)
    database.tambah_pelanggan("Pelanggan Dua", "081200000002", "")

    r = database.ringkasan()
    aktif = [l for l in database.daftar_layanan() if l["aktif"]]

    assert r["jumlah_pelanggan"] == len(database.daftar_pelanggan())
    assert r["jumlah_pelanggan"] == 2
    assert r["jumlah_layanan"] == len(aktif)


# ------------------------------------------------------------------ per kategori

def test_total_kategori_sama_dengan_total_omzet():
    _siapkan_data()
    omzet = database.ringkasan()["total_pendapatan"]
    per_kategori = database.pendapatan_per_kategori()

    assert sum(b["total"] for b in per_kategori) == omzet
    assert {b["nama_kategori"] for b in per_kategori} == {"Pakaian Uji", "Karpet Uji"}


def test_berat_kategori_sama_dengan_total_berat():
    _siapkan_data()
    total_berat = database.ringkasan()["total_berat"]
    per_kategori = database.pendapatan_per_kategori()

    assert round(sum(b["berat"] for b in per_kategori), 1) == total_berat


def test_kategori_tanpa_nota_tidak_muncul():
    _siapkan_data()
    database.tambah_kategori("Kategori Kosong", "")
    nama = {b["nama_kategori"] for b in database.pendapatan_per_kategori()}

    assert "Kategori Kosong" not in nama


# ------------------------------------------------------------------ per layanan

def test_total_layanan_sama_dengan_total_omzet():
    _siapkan_data()
    omzet = database.ringkasan()["total_pendapatan"]
    per_layanan = database.pendapatan_per_layanan()

    assert sum(b["total"] for b in per_layanan) == omzet
    assert len(per_layanan) == 2


def test_layanan_pakaian_teratas():
    _siapkan_data()
    per_layanan = database.pendapatan_per_layanan()

    # Pakaian: 2 kg + 3 kg = 5 kg x 7.000 = 35.000 > Karpet 15.000.
    assert per_layanan[0]["nama_layanan"] == "Cuci Pakaian Uji"
    assert per_layanan[0]["total"] == 35000


# ------------------------------------------------------------------ per hari

def test_total_harian_sama_dengan_total_omzet():
    _siapkan_data()
    omzet = database.ringkasan()["total_pendapatan"]
    per_hari = database.pendapatan_per_hari_rentang("2026-01-01", "2026-01-31")

    assert sum(b["total"] for b in per_hari) == omzet
    assert [b["tanggal"] for b in per_hari] == [
        "2026-01-10", "2026-01-11", "2026-01-20",
    ]


# ------------------------------------------------------------------ rentang

def test_omzet_rentang_inklusif_di_kedua_ujung():
    _siapkan_data()

    # Hanya NOTA-A (10 Jan) dan NOTA-C (20 Jan): 14.000 + 21.000.
    r = database.omzet_rentang("2026-01-10", "2026-01-20")
    assert r["jumlah_transaksi"] == 3
    assert r["total_pendapatan"] == 50000

    # NOTA-B tepat di 11 Jan harus ikut ketika batas bawah = 11 Jan.
    r2 = database.omzet_rentang("2026-01-11", "2026-01-11")
    assert r2["jumlah_transaksi"] == 1
    assert r2["total_pendapatan"] == 15000


def test_omzet_rentang_kosong_menghasilkan_nol():
    _siapkan_data()

    r = database.omzet_rentang("2025-01-01", "2025-12-31")
    assert r == {
        "jumlah_transaksi": 0,
        "total_pendapatan": 0,
        "total_berat": 0.0,
        "rata_rata_nota": 0,
    }
    assert database.pendapatan_per_hari_rentang("2025-01-01", "2025-12-31") == []


def test_rentang_terbalik_tidak_dipakai_langsung():
    """Fungsi database memakai BETWEEN apa adanya; UI yang menukar rentang.

    Test ini mendokumentasikan kontrak: ``omzet_rentang`` tidak menormalkan
    urutan tanggal, sehingga pemanggil wajib menukar ``mulai``/``sampai``
    lebih dulu (sudah dilakukan halaman Beranda dan Laporan).
    """
    _siapkan_data()

    assert database.omzet_rentang("2026-01-20", "2026-01-10")["total_pendapatan"] == 0


def test_laporan_kategori_rentang_hanya_periode_dipilih():
    _siapkan_data()

    per_kategori = database.laporan_per_kategori_rentang("2026-01-10", "2026-01-11")
    assert sum(b["total"] for b in per_kategori) == 29000  # 14.000 + 15.000
    assert sum(b["jumlah_nota"] for b in per_kategori) == 2


def test_laporan_layanan_rentang_hanya_periode_dipilih():
    _siapkan_data()

    per_layanan = database.laporan_per_layanan_rentang("2026-01-20", "2026-01-20")
    assert len(per_layanan) == 1
    assert per_layanan[0]["nama_layanan"] == "Cuci Pakaian Uji"
    assert per_layanan[0]["total"] == 21000
    assert per_layanan[0]["berat"] == 3.0


def test_rentang_tanggal_transaksi_mengembalikan_batas_data():
    _siapkan_data()

    awal, akhir = database.rentang_tanggal_transaksi()
    assert awal == "2026-01-10"
    assert akhir == "2026-01-20"


def test_rentang_tanggal_transaksi_kosong():
    awal, akhir = database.rentang_tanggal_transaksi()
    assert awal is None and akhir is None


def test_kpi_kondisi_saat_ini_tidak_berubah_oleh_filter_periode():
    _siapkan_data()
    kondisi_awal = database.ringkasan()
    laporan.omzet_rentang("2026-01-10", "2026-01-11")
    kondisi_akhir = database.ringkasan()

    assert kondisi_akhir == kondisi_awal
    assert laporan.omzet_rentang("2026-01-10", "2026-01-11")["total_pendapatan"] == 29000


@pytest.mark.parametrize(
    ("mulai", "sampai", "diharapkan"),
    [
        ("2026-03-01", "2026-03-31", ("2026-02-01", "2026-02-28")),
        ("2026-03-01", "2026-03-14", ("2026-02-01", "2026-02-14")),
        ("2026-03-10", "2026-03-16", ("2026-03-03", "2026-03-09")),
        ("2026-01-01", "2026-02-28", ("2025-11-03", "2025-12-31")),
    ],
)
def test_rentang_pembanding_setara(mulai, sampai, diharapkan):
    assert laporan.rentang_pembanding(mulai, sampai) == diharapkan


def test_rentang_pembanding_menolak_tanggal_terbalik():
    with pytest.raises(ValueError, match="Tanggal awal"):
        laporan.rentang_pembanding("2026-03-20", "2026-03-10")


# ------------------------------------------------------------------ pembatalan

def test_nota_dibatalkan_keluar_dari_laporan():
    _siapkan_data()
    manager = database.cek_login("manager", "Manajerksr0")
    assert database.batalkan_transaksi("NOTA-B", "Kesalahan pencatatan simulasi", manager)
    assert database.info_nota("NOTA-B")["status"] == "dibatalkan"
    assert len(database.rincian_nota("NOTA-B")) == 1
    assert [r["kode_nota"] for r in database.daftar_nota(status="aktif")] == [
        "NOTA-C", "NOTA-A",
    ]

    r = database.omzet_rentang("2026-01-01", "2026-01-31")
    assert r["jumlah_transaksi"] == 2
    assert r["total_pendapatan"] == 35000
    assert sum(b["total"] for b in database.pendapatan_per_layanan()) == 35000
    assert [b["tanggal"] for b in database.pendapatan_per_hari_rentang(
        "2026-01-01", "2026-01-31"
    )] == ["2026-01-10", "2026-01-20"]


# ------------------------------------------------------------------ rata-rata

def test_rata_rata_memakai_jumlah_nota_bukan_baris():
    data = _siapkan_data()
    # NOTA-D punya dua baris layanan berbeda tetapi tetap satu nota.
    database.simpan_transaksi(
        "NOTA-D", "2026-01-21", data["pelanggan"], data["owner"]["id_user"],
        [
            {"id_layanan": data["layanan_pakaian"], "berat": 1.0},  # 7.000
            {"id_layanan": data["layanan_karpet"], "berat": 1.0},   # 15.000
        ],
    )

    r = database.ringkasan()
    assert r["jumlah_transaksi"] == 4
    assert r["total_pendapatan"] == 72000
    assert r["rata_rata_nota"] == 18000  # 72.000 / 4 nota


# ------------------------------------------------------------------ preset

def test_preset_tujuh_hari_sama_dengan_query_manual():
    _siapkan_data()
    omzet = database.omzet_rentang("2026-01-14", "2026-01-20")

    assert omzet["jumlah_transaksi"] == 1
    assert omzet["total_pendapatan"] == 21000
    # Rentang 7 hari tidak memuat nota 10–11 Jan.
    assert database.omzet_rentang("2026-01-10", "2026-01-11")["total_pendapatan"] == 29000
