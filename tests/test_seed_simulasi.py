from __future__ import annotations

import sqlite3
from pathlib import Path

import database
import seed_simulasi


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
