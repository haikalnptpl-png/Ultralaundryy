"""keamanan.py — hash sandi dan kendali akses berbasis peran (RBAC).

Modul ini memisahkan dua tanggung jawab keamanan dari lapisan data dan tampilan:

  * **Hash sandi** — PBKDF2-HMAC-SHA256 dengan salt acak per akun. Sandi asli
    tidak pernah disimpan; verifikasi memakai perbandingan constant-time.
  * **RBAC tiga peran** — matriks ``IZIN``, label peran, penyusun menu, dan
    penjaga aksi ``butuh()``. Aturan didefinisikan sekali di sini agar
    ``app.py`` dan pengujian tidak menduplikasi keputusan izin.

``database.py`` memakai fungsi hash dari modul ini, sedangkan ``app.py``
memakai matriks izin dan penjaga aksinya. ``database.py`` tetap lapisan data
yang tidak memeriksa peran.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets

# --------------------------------------------------------------- peran & izin

KASIR, MANAGER, OWNER = "kasir", "manager", "owner"

# Tindakan -> peran yang boleh melakukannya.
#
# Matriks ini mengikuti tabel hak akses 3 peran: pemisahan tugas yang tegas
# (separation of duties). Owner hanya membaca laporan, Manager hanya mengelola
# master data & akun, Kasir hanya menjalankan transaksi. Tidak ada peran yang
# mewarisi izin peran lain.
IZIN: dict[str, set[str]] = {
    # Dasbor operasional kasir (input pesanan & pembayaran)
    "lihat_operasional": {KASIR},
    # Mencatat nota masuk/keluar
    "catat_nota": {KASIR},
    "lihat_riwayat": {KASIR},
    # Data pelanggan: dikelola Manager (Kasir mendaftarkan pelanggan baru
    # langsung dari halaman Kasir saat nota pertama).
    "lihat_pelanggan": {MANAGER},
    "kelola_pelanggan": {MANAGER},
    # Master data barang/layanan (harga, kategori)
    "kelola_barang": {MANAGER},
    # Koreksi transaksi (koreksi data, bukan menjalankan transaksi)
    "batalkan_nota": {MANAGER},
    # Kelola akun orang lain (ditetapkan saat setup awal)
    "kelola_akun": {MANAGER},
    # Dasbor & laporan pemilik usaha
    "dasbor_owner": {OWNER},
    # Sandi sendiri
    "ubah_sandi": {KASIR, MANAGER, OWNER},
}

LABEL_PERAN = {KASIR: "Kasir", MANAGER: "Manager", OWNER: "Owner"}

# Ringkasan matriks izin — urutan kolom mengikuti tabel pada materi:
# Owner | Manager | Kasir.
MATRIKS_IZIN = [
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


# -------------------------------------------------------------------- hash sandi

_ITERASI_PBKDF2 = 600_000


def buat_hash(password: str) -> str:
    """Membuat hash PBKDF2-HMAC-SHA256 dengan salt acak per user.

    Format tersimpan: ``pbkdf2_sha256$<iterasi>$<salt_b64>$<hash_b64>``.
    """
    salt = secrets.token_bytes(16)
    hasil = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERASI_PBKDF2)
    return (f"pbkdf2_sha256${_ITERASI_PBKDF2}"
            f"${base64.b64encode(salt).decode()}"
            f"${base64.b64encode(hasil).decode()}")


def verifikasi_password(password: str, hash_tersimpan: str) -> bool:
    """Mencocokkan password dengan hash tersimpan secara constant-time."""
    try:
        algoritma, iterasi, salt_b64, hash_b64 = hash_tersimpan.split("$")
        if algoritma != "pbkdf2_sha256":
            return False
        salt = base64.b64decode(salt_b64)
        harapan = base64.b64decode(hash_b64)
        hasil = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterasi))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(hasil, harapan)


# ------------------------------------------------------------------- RBAC

def boleh(peran: str, tindakan: str) -> bool:
    """True bila peran memiliki izin untuk tindakan tersebut."""
    return peran in IZIN.get(tindakan, set())


def peran_sekarang() -> str:
    """Peran pengguna yang sedang masuk (string kosong bila belum login)."""
    import streamlit as st

    return (st.session_state.get("user") or {}).get("role", "")


def butuh(tindakan: str, peran: str | None = None) -> bool:
    """Penjaga aksi: tampilkan peringatan dan kembalikan False bila ditolak.

    ``peran`` dapat diberikan eksplisit oleh pemanggil (mis. ``app.butuh``).
    Bila tidak, peran dibaca dari sesi Streamlit.
    """
    import streamlit as st

    if peran is None:
        peran = peran_sekarang()
    if boleh(peran, tindakan):
        return True
    st.error(
        "🔒 **Akses ditolak.** Peran **"
        f"{LABEL_PERAN.get(peran, 'Tamu')}** tidak memiliki izin untuk tindakan ini."
    )
    return False


def menu_untuk(peran: str) -> list[str]:
    """Menyusun menu navigasi sesuai izin peran.

    Menu dibangun dari matriks ``IZIN`` sehingga tidak mungkin ada peran
    yang melihat menu untuk tindakan yang tidak boleh dilakukannya.
    """
    daftar: list[str] = []

    if boleh(peran, "dasbor_owner"):
        daftar.append("🏠  Beranda")
        daftar.append("📊  Laporan")

    if boleh(peran, "catat_nota"):
        daftar.append("🛒  Kasir")

    if boleh(peran, "lihat_pelanggan"):
        daftar.append("👥  Data Pelanggan")

    if boleh(peran, "kelola_barang"):
        daftar.append("🧺  Kategori & Layanan")

    if boleh(peran, "kelola_akun"):
        daftar.append("🔐  Kelola Akun")

    if boleh(peran, "dasbor_owner"):
        daftar.append("🔒  Jejak Audit")
        daftar.append("📘  Panduan Akses")

    return daftar or ["🛒  Kasir"]
