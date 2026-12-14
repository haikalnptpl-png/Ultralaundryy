"""seed_simulasi.py — pengisi data simulasi multi-periode yang idempoten.

Skrip ini membuat:

  * sejumlah pelanggan bertanda ``[SIM]`` dengan nomor HP khusus ``0899...``;
  * nota simulasi beberapa bulan ke belakang, dengan kepadatan lebih tinggi
    pada 14 hari terakhir;
  * rincian layanan yang harganya disalin dari tarif aktif saat nota dibuat.

Aman dijalankan berulang:

  * kode nota deterministik ``SIM-YYYYMMDD-NNN`` sehingga nota yang sudah ada
    dilewati, bukan diduplikasi;
  * pelanggan dicari berdasarkan nomor HP sebelum dibuat;
  * data nyata tidak diubah. Hanya baris bertanda ``SIM-`` / ``[SIM]`` yang
    dibuat atau (dengan ``--hapus``) dihapus.

Contoh:

    python seed_simulasi.py
    python seed_simulasi.py --hari 180 --pelanggan 12
    python seed_simulasi.py --dry-run
    python seed_simulasi.py --hapus
    python seed_simulasi.py --db salinan_laundry.db

Catatan: skrip menulis langsung ke tabel transaksi/detail_transaksi dan tidak
membuat entri ``audit_log`` untuk nota aktif. Nota simulasi yang dibatalkan
melewati jalur pembatalan normal agar status dan jejak audit ikut terisi.
"""

from __future__ import annotations

import argparse
import os
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import database

PREFIX_NOTA = "SIM-"
PREFIX_NAMA = "[SIM] "
PREFIX_ALAMAT = "[SIMULASI] "
PREFIX_HP = "0899"
NAMA_PELANGGAN_UJI = "TES-Pelanggan Baru"
NO_HP_PELANGGAN_UJI = "081777888999"


# ------------------------------------------------------------------ bantuan

def _hari_ini() -> date:
    return date.today()


def _buka_baca(path: Path) -> sqlite3.Connection:
    """Membuka database mode baca-saja untuk pratinjau."""
    uri = f"{path.resolve().as_uri()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _pastikan_tabel(conn: sqlite3.Connection) -> None:
    tabel = {
        r["name"] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    wajib = {"user", "kategori", "layanan", "pelanggan", "transaksi", "detail_transaksi"}
    hilang = wajib - tabel
    if hilang:
        raise SystemExit(
            "Database belum memiliki tabel: " + ", ".join(sorted(hilang)) +
            ". Jalankan aplikasi sekali atau tanpa --dry-run agar skema dibuat."
        )


def _muat_layanan(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute(
        """SELECT id_layanan, nama_layanan, satuan, tarif_per_kg
             FROM layanan
            WHERE aktif = 1
            ORDER BY id_layanan"""
    )]


def _muat_kasir(conn: sqlite3.Connection) -> list[dict]:
    return [dict(r) for r in conn.execute(
        """SELECT id_user, username
             FROM user
            WHERE role = 'kasir' AND aktif = 1
            ORDER BY id_user"""
    )]


def _pastikan_pelanggan_simulasi(conn: sqlite3.Connection, jumlah: int) -> int:
    """Membuat pelanggan simulasi bila belum ada; mengembalikan jumlah baru."""
    dibuat = 0
    for i in range(1, jumlah + 1):
        no_hp = f"{PREFIX_HP}{i:08d}"
        row = conn.execute(
            "SELECT id_pelanggan FROM pelanggan WHERE no_hp = ?", (no_hp,)
        ).fetchone()
        if row is None:
            conn.execute(
                """INSERT INTO pelanggan (nama_pelanggan, no_hp, alamat)
                   VALUES (?, ?, ?)""",
                (
                    f"{PREFIX_NAMA}Pelanggan {i:02d}",
                    no_hp,
                    f"{PREFIX_ALAMAT}Alamat pelanggan {i:02d}",
                ),
            )
            dibuat += 1
    return dibuat


def _daftar_pelanggan_simulasi(conn: sqlite3.Connection, batas: int) -> list[int]:
    return [
        r["id_pelanggan"] for r in conn.execute(
            """SELECT id_pelanggan
                 FROM pelanggan
                WHERE nama_pelanggan LIKE ? AND no_hp LIKE ?
                ORDER BY id_pelanggan
                LIMIT ?""",
            (f"{PREFIX_NAMA}%", f"{PREFIX_HP}%", batas),
        )
    ]


def _buat_rencana(hari: int, layanan: list[dict], n_pelanggan: int,
                  n_kasir: int, seed: int) -> list[dict]:
    """Membuat rencana nota deterministik dari tanggal, bukan dari isi DB."""
    rng = random.Random(seed)
    akhir = _hari_ini()
    rencana: list[dict] = []

    for mundur in range(hari - 1, -1, -1):
        tanggal = akhir - timedelta(days=mundur)
        if mundur < 14:
            # 14 hari terakhir selalu terisi, 2–3 nota per hari.
            jumlah_nota = 2 + (1 if mundur % 3 == 0 else 0)
        else:
            # Periode lebih lama: satu nota setiap dua hari.
            jumlah_nota = 1 if mundur % 2 == 0 else 0

        for urut in range(1, jumlah_nota + 1):
            kode = f"{PREFIX_NOTA}{tanggal:%Y%m%d}-{urut:03d}"
            jumlah_layanan = rng.randint(1, min(3, len(layanan)))
            pilihan = rng.sample(layanan, jumlah_layanan)
            items = []
            for lay in pilihan:
                if lay["satuan"] == "pcs":
                    qty = float(rng.choice((1, 2, 3, 4)))
                else:
                    qty = float(rng.choice((0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)))
                items.append({
                    "id_layanan": lay["id_layanan"],
                    "berat": qty,
                    "tarif": lay["tarif_per_kg"],
                })
            rencana.append({
                "kode": kode,
                "tanggal": tanggal.isoformat(),
                "pelanggan_idx": rng.randrange(n_pelanggan),
                "kasir_idx": rng.randrange(n_kasir),
                "items": items,
            })
    return rencana


def _ringkas_rencana(rencana: list[dict]) -> tuple[int, str, str]:
    if not rencana:
        return 0, "-", "-"
    tanggal = sorted(r["tanggal"] for r in rencana)
    return len(rencana), tanggal[0], tanggal[-1]


# ------------------------------------------------------------------ aksi

def hapus_data_simulasi(path: Path, dry_run: bool) -> None:
    if dry_run:
        with _buka_baca(path) as conn:
            _pastikan_tabel(conn)
            nota = conn.execute(
                "SELECT COUNT(*) FROM transaksi WHERE kode_nota LIKE ?",
                (f"{PREFIX_NOTA}%",),
            ).fetchone()[0]
            pel = conn.execute(
                """SELECT COUNT(*) FROM pelanggan p
                    WHERE p.nama_pelanggan LIKE ?
                      AND NOT EXISTS (
                          SELECT 1 FROM transaksi t
                           WHERE t.id_pelanggan = p.id_pelanggan
                             AND t.kode_nota NOT LIKE ?
                      )""",
                (f"{PREFIX_NAMA}%", f"{PREFIX_NOTA}%"),
            ).fetchone()[0]
            pel_tes = conn.execute(
                """SELECT COUNT(*) FROM pelanggan p
                    WHERE p.nama_pelanggan = ? AND p.no_hp = ?
                      AND NOT EXISTS (
                          SELECT 1 FROM transaksi t
                           WHERE t.id_pelanggan = p.id_pelanggan
                      )""",
                (NAMA_PELANGGAN_UJI, NO_HP_PELANGGAN_UJI),
            ).fetchone()[0]
            tes_tertahan = conn.execute(
                """SELECT COUNT(*) FROM pelanggan p
                    WHERE p.nama_pelanggan = ? AND p.no_hp = ?
                      AND EXISTS (
                          SELECT 1 FROM transaksi t
                           WHERE t.id_pelanggan = p.id_pelanggan
                      )""",
                (NAMA_PELANGGAN_UJI, NO_HP_PELANGGAN_UJI),
            ).fetchone()[0]
        print(
            f"[dry-run] Akan menghapus {nota} nota SIM, {pel} pelanggan SIM, "
            f"dan {pel_tes} pelanggan uji tanpa nota."
        )
        if tes_tertahan:
            print("Pelanggan uji yang memiliki nota akan dipertahankan.")
        return

    with database.koneksi() as conn:
        nota = conn.execute(
            "DELETE FROM transaksi WHERE kode_nota LIKE ?", (f"{PREFIX_NOTA}%",)
        ).rowcount
        audit = conn.execute(
            """DELETE FROM audit_log
                WHERE entitas = 'TRANSAKSI' AND id_referensi LIKE ?""",
            (f"{PREFIX_NOTA}%",),
        ).rowcount
        pel = conn.execute(
            """DELETE FROM pelanggan
                WHERE nama_pelanggan LIKE ?
                  AND NOT EXISTS (SELECT 1 FROM transaksi t
                                   WHERE t.id_pelanggan = pelanggan.id_pelanggan)""",
            (f"{PREFIX_NAMA}%",),
        ).rowcount
        pel_tes = conn.execute(
            """DELETE FROM pelanggan
                WHERE nama_pelanggan = ? AND no_hp = ?
                  AND NOT EXISTS (SELECT 1 FROM transaksi t
                                   WHERE t.id_pelanggan = pelanggan.id_pelanggan)""",
            (NAMA_PELANGGAN_UJI, NO_HP_PELANGGAN_UJI),
        ).rowcount
        tes_tertahan = conn.execute(
            """SELECT COUNT(*) FROM pelanggan p
                WHERE p.nama_pelanggan = ? AND p.no_hp = ?
                  AND EXISTS (
                      SELECT 1 FROM transaksi t
                       WHERE t.id_pelanggan = p.id_pelanggan
                  )""",
            (NAMA_PELANGGAN_UJI, NO_HP_PELANGGAN_UJI),
        ).fetchone()[0]
    print(
        f"Dihapus: {nota} nota simulasi, {audit} audit nota simulasi, "
        f"{pel} pelanggan simulasi, dan {pel_tes} pelanggan uji tanpa nota."
    )
    if tes_tertahan:
        print("Pelanggan uji dipertahankan karena masih memiliki nota.")
    print("Data nyata tidak disentuh.")


def pratinjau(path: Path, hari: int, jumlah_pelanggan: int, seed: int) -> None:
    with _buka_baca(path) as conn:
        _pastikan_tabel(conn)
        layanan = _muat_layanan(conn)
        kasir = _muat_kasir(conn)
        if not layanan:
            raise SystemExit("Tidak ada layanan aktif. Tambahkan layanan terlebih dahulu.")
        if not kasir:
            raise SystemExit("Tidak ada akun kasir aktif. Buat akun kasir terlebih dahulu.")
        rencana = _buat_rencana(hari, layanan, jumlah_pelanggan, len(kasir), seed)
        jumlah, awal, akhir = _ringkas_rencana(rencana)
        sudah = conn.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota LIKE ?", (f"{PREFIX_NOTA}%",)
        ).fetchone()[0]
        pel = conn.execute(
            "SELECT COUNT(*) FROM pelanggan WHERE nama_pelanggan LIKE ?",
            (f"{PREFIX_NAMA}%",),
        ).fetchone()[0]

    print("[dry-run] Tidak ada perubahan database.")
    print(f"Database          : {path}")
    print(f"Periode rencana   : {awal} s.d. {akhir} ({hari} hari)")
    print(f"Nota dalam rencana: {jumlah} ({len(layanan)} layanan aktif, {len(kasir)} kasir)")
    print(f"Nota simulasi kini: {sudah}")
    print(f"Pelanggan [SIM]   : {pel} (rencana memakai {jumlah_pelanggan})")
    print("Jalankan tanpa --dry-run untuk menulis data.")


def isi_data(path: Path, hari: int, jumlah_pelanggan: int, seed: int) -> None:
    database.inisialisasi()

    with database.koneksi() as conn:
        baru_pelanggan = _pastikan_pelanggan_simulasi(conn, jumlah_pelanggan)
        pelanggan = _daftar_pelanggan_simulasi(conn, jumlah_pelanggan)
        layanan = _muat_layanan(conn)
        kasir = _muat_kasir(conn)

    if len(pelanggan) != jumlah_pelanggan:
        raise SystemExit(
            f"Pelanggan simulasi hanya tersedia {len(pelanggan)} dari "
            f"{jumlah_pelanggan} yang diminta. Periksa data pelanggan bertanda [SIM]."
        )
    if not layanan:
        raise SystemExit("Tidak ada layanan aktif. Tambahkan layanan terlebih dahulu.")
    if not kasir:
        raise SystemExit("Tidak ada akun kasir aktif. Buat akun kasir terlebih dahulu.")

    rencana = _buat_rencana(hari, layanan, len(pelanggan), len(kasir), seed)
    jumlah, awal, akhir = _ringkas_rencana(rencana)

    dibuat = 0
    dilewati = 0
    omzet = 0
    dibatalkan = 0
    conn_baca = sqlite3.connect(database.PATH_DB)
    conn_baca.row_factory = sqlite3.Row
    try:
        for nota in rencana:
            ada = conn_baca.execute(
                "SELECT 1 FROM transaksi WHERE kode_nota = ?", (nota["kode"],)
            ).fetchone()
            if ada:
                dilewati += 1
                continue
            id_pelanggan = pelanggan[nota["pelanggan_idx"]]
            id_user = kasir[nota["kasir_idx"]]["id_user"]
            database.simpan_transaksi(
                nota["kode"], nota["tanggal"], id_pelanggan, id_user,
                [{"id_layanan": i["id_layanan"], "berat": i["berat"]} for i in nota["items"]],
            )
            dibuat += 1
            omzet += sum(i["berat"] * i["tarif"] for i in nota["items"])

        manager = next(
            (database.akun_ber_id(a["id_user"]) for a in database.daftar_akun()
             if a["role"] == "manager" and a["aktif"]),
            None,
        )
        if manager is None:
            raise RuntimeError("Tidak tersedia akun Manager aktif untuk seed pembatalan.")
        for indeks, nota in enumerate(rencana):
            if indeks % 17:
                continue
            info = database.info_nota(nota["kode"])
            if info and info["status"] == "aktif":
                database.batalkan_transaksi(
                    nota["kode"], "Pembatalan nota simulasi untuk pengujian", manager
                )
                dibatalkan += 1

        batas_14 = (_hari_ini() - timedelta(days=13)).isoformat()
        nota_14 = conn_baca.execute(
            """SELECT COUNT(*) FROM transaksi
                WHERE kode_nota LIKE ? AND tanggal >= ? AND status = 'aktif'""",
            (f"{PREFIX_NOTA}%", batas_14),
        ).fetchone()[0]
        total_sim = conn_baca.execute(
            "SELECT COUNT(*) FROM transaksi WHERE kode_nota LIKE ?", (f"{PREFIX_NOTA}%",)
        ).fetchone()[0]
        total_batal = conn_baca.execute(
            """SELECT COUNT(*) FROM transaksi
                WHERE kode_nota LIKE ? AND status = 'dibatalkan'""",
            (f"{PREFIX_NOTA}%",),
        ).fetchone()[0]
    finally:
        conn_baca.close()

    print(f"Database          : {path}")
    print(f"Periode rencana   : {awal} s.d. {akhir} ({hari} hari)")
    print(f"Pelanggan baru    : {baru_pelanggan} (total dipakai: {len(pelanggan)})")
    print(f"Nota dibuat       : {dibuat}")
    print(f"Nota dilewati     : {dilewati} (sudah ada, tidak diduplikasi)")
    print(f"Omzet nota baru   : Rp{omzet:,.0f}".replace(",", "."))
    print(f"Nota dibatalkan   : {dibatalkan} baru ({total_batal} total)")
    print(f"Total nota SIM    : {total_sim}")
    print(f"Nota 14 hari akhir: {nota_14}")
    print("Selesai. Jalankan ulang dengan argumen sama untuk memverifikasi idempotensi.")


def siapkan_database_baru(
    path: Path, hari: int = 120, jumlah_pelanggan: int = 8, seed: int = 20260101
) -> bool:
    """Bangun database demo lengkap di berkas sementara sebelum memasangnya."""
    path = path.resolve()
    if path.exists() and path.stat().st_size > 0:
        return False

    sementara = path.with_name(f".{path.name}.{os.getpid()}.menyiapkan")
    sementara.unlink(missing_ok=True)
    tujuan_awal = database.PATH_DB
    database.PATH_DB = sementara
    try:
        isi_data(sementara, hari, jumlah_pelanggan, seed)
    except BaseException:
        sementara.unlink(missing_ok=True)
        raise
    finally:
        database.PATH_DB = tujuan_awal

    if path.exists() and path.stat().st_size > 0:
        sementara.unlink(missing_ok=True)
        return False
    os.replace(sementara, path)
    return True


# ------------------------------------------------------------------ CLI

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Isi data simulasi Ultra Laundry (idempoten, beberapa bulan)."
    )
    parser.add_argument("--db", type=Path, default=None,
                        help="Path database SQLite (default: laundry.db proyek).")
    parser.add_argument("--hari", type=int, default=120,
                        help="Panjang periode mundur dalam hari (default: 120, minimal 14).")
    parser.add_argument("--pelanggan", type=int, default=8,
                        help="Jumlah pelanggan simulasi yang dipakai (default: 8).")
    parser.add_argument("--seed", type=int, default=20260101,
                        help="Seed RNG agar isi deterministik (default: 20260101).")
    parser.add_argument("--hapus", action="store_true",
                        help="Hapus nota SIM-, pelanggan [SIM], dan pelanggan uji tanpa nota.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Tampilkan rencana tanpa mengubah database.")
    args = parser.parse_args()

    if args.hari < 14:
        parser.error("--hari minimal 14 agar 14 hari terakhir selalu tercakup.")
    if args.pelanggan < 1:
        parser.error("--pelanggan minimal 1.")

    path = (args.db or database.PATH_DB)
    path = path.expanduser()
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    database.PATH_DB = path

    if args.hapus:
        if not path.exists():
            raise SystemExit(f"Database tidak ditemukan: {path}")
        hapus_data_simulasi(path, args.dry_run)
        return

    if args.dry_run:
        if not path.exists():
            raise SystemExit(f"Database tidak ditemukan: {path}")
        pratinjau(path, args.hari, args.pelanggan, args.seed)
        return

    isi_data(path, args.hari, args.pelanggan, args.seed)


if __name__ == "__main__":
    main()
