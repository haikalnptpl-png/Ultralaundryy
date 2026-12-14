"""laporan.py — query pelaporan untuk Beranda dan Laporan.

Seluruh angka dihitung dinamis dari tabel ``transaksi`` dan
``detail_transaksi``; tidak ada kolom total tersimpan. Modul ini hanya berisi
pembacaan (SELECT) dan memakai koneksi SQLite dari ``database.py``.

Fungsi di sini dipakai ``app.py`` untuk halaman Beranda/Laporan. Untuk
kompatibilitas pengujian dan pemanggil lama, ``database.py`` menyediakan
wrapper tipis dengan nama yang sama.
"""

from __future__ import annotations

import calendar
from datetime import date

import database


def rentang_pembanding(mulai: str, sampai: str) -> tuple[str, str]:
    """Cari periode pembanding kalender yang setara dan tidak tumpang tindih."""
    awal = date.fromisoformat(mulai)
    akhir = date.fromisoformat(sampai)
    if awal > akhir:
        raise ValueError("Tanggal awal periode tidak boleh melewati tanggal akhir.")

    satu_bulan = (awal.year, awal.month) == (akhir.year, akhir.month)
    hari_terakhir = calendar.monthrange(akhir.year, akhir.month)[1]
    bulan_penuh = satu_bulan and awal.day == 1 and akhir.day == hari_terakhir
    bulan_berjalan = (
        satu_bulan and awal.day == 1 and akhir.day < hari_terakhir
    )
    if bulan_penuh or bulan_berjalan:
        tahun_sebelum, bulan_sebelum = (
            (awal.year - 1, 12) if awal.month == 1 else (awal.year, awal.month - 1)
        )
        hari_akhir = calendar.monthrange(tahun_sebelum, bulan_sebelum)[1]
        akhir_sebelum = date(
            tahun_sebelum,
            bulan_sebelum,
            hari_akhir if bulan_penuh else min(akhir.day, hari_akhir),
        )
        awal_sebelum = date(tahun_sebelum, bulan_sebelum, 1)
    else:
        panjang = (akhir - awal).days + 1
        akhir_sebelum = date.fromordinal(awal.toordinal() - 1)
        awal_sebelum = date.fromordinal(akhir_sebelum.toordinal() - panjang + 1)

    return awal_sebelum.isoformat(), akhir_sebelum.isoformat()


# ------------------------------------------------------------------- laporan

def ringkasan() -> dict:
    """Angka-angka ringkas untuk halaman Beranda.

    Seluruh nilai dihitung dari rincian transaksi, tidak ada yang disimpan.
    """
    with database.koneksi() as conn:
        row = conn.execute(
            """SELECT COUNT(DISTINCT t.id_transaksi) AS jumlah_transaksi,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total_pendapatan,
                      COALESCE(SUM(d.berat), 0) AS total_berat
                 FROM transaksi t
                 LEFT JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.status = 'aktif'"""
        ).fetchone()
        pelanggan = conn.execute("SELECT COUNT(*) FROM pelanggan").fetchone()[0]
        layanan = conn.execute("SELECT COUNT(*) FROM layanan WHERE aktif = 1").fetchone()[0]
        kategori = conn.execute("SELECT COUNT(*) FROM kategori").fetchone()[0]

        hari_ini = date.today().isoformat()
        harian = conn.execute(
            """SELECT COUNT(DISTINCT t.id_transaksi) AS jml,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total
                 FROM transaksi t
                 LEFT JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.tanggal = ? AND t.status = 'aktif'""",
            (hari_ini,),
        ).fetchone()

    jml_transaksi = row["jumlah_transaksi"] or 0
    total_pendapatan = database.bulat(row["total_pendapatan"] or 0)
    return {
        "jumlah_transaksi": jml_transaksi,
        "total_pendapatan": total_pendapatan,
        "total_berat": round(row["total_berat"] or 0, 1),
        "jumlah_pelanggan": pelanggan,
        "jumlah_layanan": layanan,
        "jumlah_kategori": kategori,
        "transaksi_hari_ini": harian["jml"] or 0,
        "pendapatan_hari_ini": database.bulat(harian["total"] or 0),
        "rata_rata_nota": database.bulat(total_pendapatan / jml_transaksi) if jml_transaksi else 0,
    }


def pendapatan_per_kategori() -> list[dict]:
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT k.nama_kategori,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total,
                      COALESCE(SUM(d.berat), 0) AS berat
                 FROM detail_transaksi d
                 JOIN layanan l ON l.id_layanan = d.id_layanan
                 JOIN kategori k ON k.id_kategori = l.id_kategori
                 JOIN transaksi t ON t.id_transaksi = d.id_transaksi
                WHERE t.status = 'aktif'
                GROUP BY k.id_kategori
                ORDER BY total DESC"""
        ))


def pendapatan_per_layanan() -> list[dict]:
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT l.nama_layanan, k.nama_kategori,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total,
                      COALESCE(SUM(d.berat), 0) AS berat
                 FROM detail_transaksi d
                 JOIN layanan l ON l.id_layanan = d.id_layanan
                 JOIN kategori k ON k.id_kategori = l.id_kategori
                 JOIN transaksi t ON t.id_transaksi = d.id_transaksi
                WHERE t.status = 'aktif'
                GROUP BY l.id_layanan
                ORDER BY total DESC"""
        ))


def pelanggan_teratas() -> list[dict]:
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT p.nama_pelanggan, p.no_hp,
                      COUNT(t.id_transaksi) AS jumlah_nota,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total
                 FROM pelanggan p
                 JOIN transaksi t ON t.id_pelanggan = p.id_pelanggan
                 JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.status = 'aktif'
                GROUP BY p.id_pelanggan
                ORDER BY total DESC"""
        ))


def transaksi_terbaru(batas: int = 5) -> list[dict]:
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT t.kode_nota, t.tanggal, p.nama_pelanggan,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total
                 FROM transaksi t
                 JOIN pelanggan p ON p.id_pelanggan = t.id_pelanggan
                 LEFT JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.status = 'aktif'
                GROUP BY t.id_transaksi
                ORDER BY t.tanggal DESC, t.id_transaksi DESC
                LIMIT ?""",
            (batas,),
        ))


def pendapatan_per_hari(jumlah_hari: int = 14) -> list[dict]:
    """Pendapatan harian untuk grafik tren pada halaman Beranda."""
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT t.tanggal,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total
                 FROM transaksi t
                 JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.tanggal >= date('now', ?)
                  AND t.status = 'aktif'
                GROUP BY t.tanggal
                ORDER BY t.tanggal""",
            (f"-{jumlah_hari} days",),
        ))


def omzet_rentang(mulai: str, sampai: str) -> dict:
    """Ringkasan omzet untuk rentang tanggal tertentu (inklusif).

    ``mulai`` dan ``sampai`` berupa string ISO 'YYYY-MM-DD'. Seluruh nilai
    dihitung dinamis dari detail_transaksi, sama seperti ringkasan().
    """
    with database.koneksi() as conn:
        row = conn.execute(
            """SELECT COUNT(DISTINCT t.id_transaksi) AS jumlah_transaksi,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total_pendapatan,
                      COALESCE(SUM(d.berat), 0) AS total_berat
                 FROM transaksi t
                 LEFT JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.tanggal BETWEEN ? AND ? AND t.status = 'aktif'""",
            (mulai, sampai),
        ).fetchone()
    jml = row["jumlah_transaksi"] or 0
    total = database.bulat(row["total_pendapatan"] or 0)
    return {
        "jumlah_transaksi": jml,
        "total_pendapatan": total,
        "total_berat": round(row["total_berat"] or 0, 1),
        "rata_rata_nota": database.bulat(total / jml) if jml else 0,
    }


def pendapatan_per_hari_rentang(mulai: str, sampai: str) -> list[dict]:
    """Pendapatan harian dalam rentang tanggal (inklusif) untuk grafik omzet."""
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT t.tanggal,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total
                 FROM transaksi t
                 JOIN detail_transaksi d ON d.id_transaksi = t.id_transaksi
                WHERE t.tanggal BETWEEN ? AND ? AND t.status = 'aktif'
                GROUP BY t.tanggal
                ORDER BY t.tanggal""",
            (mulai, sampai),
        ))


def laporan_per_kategori_rentang(mulai: str, sampai: str) -> list[dict]:
    """Pendapatan dan qty per kategori dalam rentang tanggal."""
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT k.nama_kategori,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total,
                      COALESCE(SUM(d.berat), 0) AS berat,
                      COUNT(DISTINCT t.id_transaksi) AS jumlah_nota
                 FROM detail_transaksi d
                 JOIN layanan l ON l.id_layanan = d.id_layanan
                 JOIN kategori k ON k.id_kategori = l.id_kategori
                 JOIN transaksi t ON t.id_transaksi = d.id_transaksi
                WHERE t.tanggal BETWEEN ? AND ? AND t.status = 'aktif'
                GROUP BY k.id_kategori
                ORDER BY total DESC""",
            (mulai, sampai),
        ))


def laporan_per_layanan_rentang(mulai: str, sampai: str) -> list[dict]:
    """Pendapatan dan qty per layanan dalam rentang tanggal."""
    with database.koneksi() as conn:
        return database._baris(conn.execute(
            """SELECT l.nama_layanan, k.nama_kategori,
                      COALESCE(SUM(d.berat * d.harga_satuan), 0) AS total,
                      COALESCE(SUM(d.berat), 0) AS berat,
                      COUNT(DISTINCT t.id_transaksi) AS jumlah_nota
                 FROM detail_transaksi d
                 JOIN layanan l ON l.id_layanan = d.id_layanan
                 JOIN kategori k ON k.id_kategori = l.id_kategori
                 JOIN transaksi t ON t.id_transaksi = d.id_transaksi
                WHERE t.tanggal BETWEEN ? AND ? AND t.status = 'aktif'
                GROUP BY l.id_layanan
                ORDER BY total DESC""",
            (mulai, sampai),
        ))


def rentang_tanggal_transaksi() -> tuple[str | None, str | None]:
    """Tanggal transaksi terawal dan terakhir, untuk preset 'Semua Data'."""
    with database.koneksi() as conn:
        row = conn.execute(
            """SELECT MIN(tanggal) AS awal, MAX(tanggal) AS akhir
                 FROM transaksi WHERE status = 'aktif'"""
        ).fetchone()
    return row["awal"], row["akhir"]
