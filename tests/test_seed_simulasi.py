from __future__ import annotations

import sqlite3
from pathlib import Path

import database
import seed_simulasi


def test_inisialisasi_database_baru_tidak_mengisi_data_simulasi(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "laundry.db"
    monkeypatch.setattr(database, "PATH_DB", path)

    database.inisialisasi()

    with sqlite3.connect(path) as conn:
        jumlah_pelanggan = conn.execute(
            "SELECT COUNT(*) FROM pelanggan"
        ).fetchone()[0]
        jumlah_nota = conn.execute(
            "SELECT COUNT(*) FROM transaksi"
        ).fetchone()[0]
        pelanggan_sim = conn.execute(
            "SELECT COUNT(*) FROM pelanggan WHERE substr(nama_pelanggan, 1, 6) = '[SIM] '"
        ).fetchone()[0]
        nota_sim = conn.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota LIKE 'SIM-%'"
        ).fetchone()[0]

    assert (jumlah_pelanggan, jumlah_nota) == (5, 4)
    assert pelanggan_sim == nota_sim == 0


def test_seed_database_baru_multi_periode_dan_idempoten(tmp_path: Path, monkeypatch):
    path = tmp_path / "laundry.db"
    monkeypatch.setattr(database, "PATH_DB", path)

    assert seed_simulasi.siapkan_database_baru(path, hari=35, jumlah_pelanggan=3, seed=17)
    assert path.is_file()
    seed_simulasi.isi_data(path, hari=35, jumlah_pelanggan=3, seed=17)

    with sqlite3.connect(path) as conn:
        jumlah, aktif, batal, bulan = conn.execute(
            """SELECT COUNT(*), SUM(status = 'aktif'),
                      SUM(status = 'dibatalkan'),
                      COUNT(DISTINCT substr(tanggal, 1, 7))
                 FROM transaksi WHERE kode_nota LIKE 'SIM-%'"""
        ).fetchone()
        jumlah_audit = conn.execute(
            """SELECT COUNT(*) FROM audit_log
                WHERE aksi = 'BATAL' AND id_referensi LIKE 'SIM-%'"""
        ).fetchone()[0]
        jejak = conn.execute(
            """SELECT COUNT(*) FROM transaksi
                WHERE kode_nota LIKE 'SIM-%' AND status = 'dibatalkan'
                  AND length(alasan_batal) > 0 AND dibatalkan_oleh IS NOT NULL
                  AND dibatalkan_pada IS NOT NULL"""
        ).fetchone()[0]

    assert jumlah > 0 and aktif > 0 and batal > 0 and bulan >= 2
    assert jumlah_audit == jejak == batal


def test_hapus_simulasi_dan_pelanggan_uji_menjaga_data_non_simulasi(
    tmp_path: Path, monkeypatch
):
    path = tmp_path / "laundry.db"
    monkeypatch.setattr(database, "PATH_DB", path)
    seed_simulasi.siapkan_database_baru(path, hari=35, jumlah_pelanggan=3, seed=17)
    id_uji = database.tambah_pelanggan(
        seed_simulasi.NAMA_PELANGGAN_UJI,
        seed_simulasi.NO_HP_PELANGGAN_UJI,
        "Alamat uji",
    )
    sebelum = database.ringkasan()
    with database.koneksi() as conn:
        nota_asli = conn.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota NOT LIKE 'SIM-%'"
        ).fetchone()[0]

    seed_simulasi.hapus_data_simulasi(path, dry_run=False)

    with database.koneksi() as conn:
        nota_sisa = conn.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota NOT LIKE 'SIM-%'"
        ).fetchone()[0]
        nota_sim = conn.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota LIKE 'SIM-%'"
        ).fetchone()[0]
        pelanggan_sim = conn.execute(
            "SELECT COUNT(*) FROM pelanggan WHERE substr(nama_pelanggan, 1, 6) = '[SIM] '"
        ).fetchone()[0]
        pelanggan_uji = conn.execute(
            "SELECT COUNT(*) FROM pelanggan WHERE id_pelanggan = ?", (id_uji,)
        ).fetchone()[0]
        audit_sim = conn.execute(
            "SELECT COUNT(*) FROM audit_log WHERE id_referensi LIKE 'SIM-%'"
        ).fetchone()[0]
    sesudah = database.ringkasan()

    assert nota_sisa == nota_asli == 4
    assert nota_sim == pelanggan_sim == pelanggan_uji == audit_sim == 0
    assert sesudah["jumlah_pelanggan"] == sebelum["jumlah_pelanggan"] - 4
    assert sesudah["jumlah_transaksi"] == 4
