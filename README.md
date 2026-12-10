# 🧺 ULTRA LAUNDRY
### Sistem Administrasi Transaksi Operasional

Aplikasi **Streamlit + SQLite** untuk mengelola operasional laundry: data pelanggan,
kategori & layanan beserta tarifnya, transaksi kasir lengkap dengan nota,
login multiuser berbasis peran, jejak audit, dan laporan berbasis periode.

🔗 **Demo online:** https://ultralaundryy.streamlit.app/

> ⚠️ Demo Streamlit Cloud memakai `laundry.db` yang ikut ter-commit.
> `database.inisialisasi()` sekarang **memperbaiki otomatis** DB lama yang rusak
> (mis. error `no such table: main.user_lama` akibat migrasi tabel `user` yang
> setengah jalan). Kalau halaman demo masih menampilkan error, buka
> **Manage app → Reboot app** di dashboard Streamlit Cloud agar kode & DB terbaru
> ikut ter-deploy.

---

## 🚀 Cara Menjalankan

### Opsi 1 — Langsung buka demo online ⭐
Kunjungi **https://ultralaundryy.streamlit.app/**. Tidak perlu install apa pun.

### Opsi 2 — Jalankan di lokal (Windows)

```bash
# Install dependensi
pip install -r requirements.txt

# Jalankan aplikasi
streamlit run app.py
```

Aplikasi terbuka di browser pada **http://localhost:8501**.
Data disimpan otomatis di file **`laundry.db`** (SQLite) di folder yang sama.

---

## 🔑 Akun Demo

| Peran | Username | Password |
|---|---|---|
| Owner | `admin` | `admin123` |
| Manager | `manager` | `Manajerksr0` |
| Kasir | `deyra` | `Deyraksr1` |
| Kasir | `haikal` | `Haikalksr2` |
| Kasir | `latifa` | `Latifaksr3` |
| Kasir | `reva` | `Revaksr4` |

> Khusus demo/tugas — segera ganti password sebelum aplikasi dipakai sungguhan.
> Tidak ada pendaftaran akun publik: akun baru hanya dibuat **Manager** lewat menu
> **🔐 Kelola Akun** (sesuai pemisahan tugas 3 peran).

---

## 🛡️ Matriks Izin Tindakan (3 Peran)

| Tindakan | Owner | Manager | Kasir |
|---|:---:|:---:|:---:|
| Menetapkan akun saat setup awal | ❌ | ✅ | ❌ |
| Melihat Beranda (ringkasan bisnis) | ✅ | ❌ | ❌ |
| Melihat Laporan | ✅ | ❌ | ❌ |
| Mengunduh Laporan | ✅ | ❌ | ❌ |
| Melihat Jejak Audit (log aktivitas) | ✅ | ❌ | ❌ |
| Mengelola Data Pelanggan | ❌ | ✅ | ❌ |
| Mengelola Kategori & Layanan | ❌ | ✅ | ❌ |
| Mengakses Dasbor Kasir | ❌ | ❌ | ✅ |
| Melakukan transaksi laundry (input pesanan & pembayaran) | ❌ | ❌ | ✅ |
| Mencetak / mengunduh nota transaksi | ❌ | ❌ | ✅ |
| Mengganti kata sandi sendiri | ✅ | ✅ | ✅ |
| Login dan keluar dari akun | ✅ | ✅ | ✅ |

**Tiga peran dengan pemisahan tugas tegas (tidak saling mewarisi):**

- **Owner** — baca-saja: membuka Beranda, Laporan (termasuk unduh), dan Jejak Audit.
  Owner tidak mencatat transaksi atau mengubah data bisnis.
- **Manager** — menetapkan akun saat setup awal, mengelola data pelanggan, kategori &
  layanan/harga, serta mengoreksi (membatalkan) nota lewat tab **Riwayat Transaksi**
  di Data Pelanggan. Manager tidak menjalankan transaksi kasir.
- **Kasir** — menjalankan dasbor kasir: mencatat transaksi, mencetak/mengunduh nota,
  melihat riwayat nota sendiri, dan mendaftarkan pelanggan baru langsung dari halaman
  Kasir saat nota pertama. Kasir tidak membuka laporan, master data, atau kelola akun.

> Izin didefinisikan satu kali di `IZIN` (dict tindakan → peran) pada `app.py`, lalu
> dipakai untuk menyusun menu **dan** dijaga ulang lewat `butuh()` di setiap aksi —
> jadi menyembunyikan menu saja tidak cukup untuk melewati aturan.

---

## 📁 Struktur File

| File | Isi |
|---|---|
| `app.py` | Antarmuka Streamlit: login, menu per peran, form, tabel, nota, laporan, audit, kelola akun |
| `database.py` | Lapisan data SQLite: skema tabel, seed data, CRUD, query pelaporan, audit log |
| `laundry.db` | Basis data SQLite (dibuat otomatis saat pertama dijalankan) |
| `test_app.py` | Pengujian otomatis dengan pytest (25 test) |
| `.streamlit/config.toml` | Konfigurasi tema (warna tombol, latar, font) |
| `jalankan.bat` | Launcher cepat untuk versi Streamlit (Windows) |
| `requirements.txt` | Daftar dependensi Python |


---

## 🧭 Menu Navigasi

### 1. 🔐 Login
- Halaman login dengan username & password.
- Password disimpan sebagai **hash PBKDF2-HMAC-SHA256** (bukan teks asli).
- Sandi salah ditolak.

### 2. 🏠 Beranda (Owner)
Ringkasan operasional dengan `st.metric`: total omzet, jumlah nota, jumlah pelanggan,
layanan aktif, total qty dicuci, rata-rata per nota, dan nota hari ini.
Dilengkapi grafik pendapatan per kategori, per layanan, tren 14 hari, 5 transaksi
terbaru, dan pelanggan teratas. **Semua angka dihitung dinamis** dari
`detail_transaksi` — tidak ada total yang disimpan di database.

### 3. 📊 Laporan (Owner)
Laporan operasional berdasarkan **periode tanggal** yang dipilih:
- Total omzet, jumlah nota, total qty, rata-rata per nota.
- Grafik omzet harian.
- Grafik pendapatan per kategori.
- Daftar transaksi per periode (dapat diunduh CSV).
- Performa layanan per periode.

### 4. 👥 Data Pelanggan (Manager)
Halaman ini khusus **Manager** (Kasir mendaftarkan pelanggan baru langsung di halaman
Kasir). Tab yang tersedia:
- **Daftar** — cari & unduh CSV.
- **Tambah** — pelanggan baru.
- **Ubah** / **Hapus** — perbaikan data.
- **Riwayat Transaksi** — riwayat nota per pelanggan sekaligus tombol **Batalkan /
  koreksi nota** (kewenangan Manager).

Nomor HP **wajib unik** dan divalidasi 10–14 digit.

### 5. 🧺 Kategori & Layanan (Manager)
Master data dua tingkat. Kategori memiliki **layanan anak** dengan tarif per kg/pcs.
Layanan dapat di-nonaktifkan (tidak muncul di pilihan transaksi baru, tetapi nota
lama tetap utuh). Hanya Manager yang dapat mengubah harga, kategori, dan layanan.

### 6. 🛒 Kasir (Kasir)
Alur 3 langkah berstruktur (khusus peran **Kasir**):
1. **Data Nota** — pilih pelanggan, tanggal, kode nota otomatis per akun kasir.
   Pelanggan baru dapat didaftarkan lewat panel **➕ Pelanggan baru** di halaman ini.
2. **Tambah Cucian** — pilih kategori → layanan → berat/jumlah → tombol **➕ Tambah**
3. **Keranjang** — berat layanan yang sama otomatis **digabung**, total dihitung
   otomatis, lalu tekan **💾 SIMPAN NOTA**

Keranjang disimpan di `st.session_state` dan baru ditulis ke database saat nota
disimpan. Tersedia struk nota cetak (HTML) dan unduh nota (.TXT) / riwayat (.CSV).
Kasir hanya melihat riwayat nota miliknya dan tidak dapat membatalkan nota —
pembatalan/koreksi dilakukan **Manager** lewat **Data Pelanggan → Riwayat Transaksi**.

### 7. 🔐 Kelola Akun (Manager)
- Tambah akun Kasir atau Manager baru.
- Ubah peran akun (Kasir ↔ Manager).
- Aktifkan/nonaktifkan akun tanpa menghapus riwayat transaksinya.
- Reset sandi akun lain.
- Akun **Owner dikunci** dari halaman ini agar pemilik tidak bisa terkunci di luar.

### 8. 🔒 Jejak Audit (Owner)
Catatan seluruh aksi pengguna:
- Login/logout dan kegagalan login
- Pembuatan, perubahan, penghapusan data pelanggan/kategori/layanan
- Pembuatan dan **pembatalan** nota (beserta alasan)
- Perubahan peran, status akun, dan reset sandi

Filter tersedia berdasarkan aksi, entitas, dan jumlah baris.

### 9. 📘 Panduan Akses (Owner)
Ringkasan matriks izin tiga peran beserta penjelasan tugas masing-masing peran.

---

## 👤 Hak Akses Berbasis Peran

| Fitur | Kasir | Manager | Owner |
|---|:---:|:---:|:---:|
| Beranda | ❌ | ❌ | ✅ |
| Laporan | ❌ | ❌ | ✅ |
| Data Pelanggan | ❌ | ✅ | ❌ |
| Kategori & Layanan | ❌ | ✅ | ❌ |
| Kasir (catat nota) | ✅ | ❌ | ❌ |
| Kelola Akun | ❌ | ✅ | ❌ |
| Jejak Audit | ❌ | ❌ | ✅ |
| Panduan Akses | ❌ | ❌ | ✅ |
| Ubah password sendiri | ✅ | ✅ | ✅ |

Aksi tanpa izin ditolak oleh antarmuka **dan** dijaga ulang di sisi aksi lewat
fungsi `butuh()` — menyembunyikan menu saja tidak cukup.


---

## 🗄️ ERD

```
USER ──1:N──> TRANSAKSI
   │
   └─1:N──> AUDIT_LOG

KATEGORI ──1:N──> LAYANAN ──1:N──┐
    ▲                              │
    └──────────────────────────────┼──> DETAIL_TRANSAKSI ──N:1──> TRANSAKSI
                    (lewat layanan)│        PK: (id_transaksi,     │
PELANGGAN ──1:N──> TRANSAKSI      │             id_layanan)      │
    no_hp UNIQUE                   └── harga_satuan (salinan tarif)
```

| Tabel | Kolom | Catatan |
|---|---|---|
| `user` | id_user, username, nama_lengkap, password_hash, role, aktif | `username` UNIQUE; role `owner`/`manager`/`kasir` |
| `kategori` | id_kategori, nama_kategori, keterangan | `nama_kategori` UNIQUE |
| `layanan` | id_layanan, kode_layanan, nama_layanan, satuan, tarif_per_kg, **id_kategori**, aktif | `kode_layanan` UNIQUE, FK ke kategori |
| `pelanggan` | id_pelanggan, nama_pelanggan, **no_hp**, alamat | `no_hp` UNIQUE |
| `transaksi` | id_transaksi, kode_nota, tanggal, id_pelanggan, **id_user** | `kode_nota` UNIQUE |
| `detail_transaksi` | id_transaksi, id_layanan, berat, **harga_satuan** | **PK gabungan (id_transaksi, id_layanan)** |
| `audit_log` | id_audit, waktu, id_user, username, aksi, entitas, id_referensi, detail | Jejak audit |

---

## ✅ Aturan Bisnis yang Divalidasi

| Aturan | Perilaku |
|---|---|
| Berat ≤ 0 | Ditolak |
| Nomor HP bukan angka / < 10 digit | Ditolak |
| Nomor HP kembar | Ditolak (UNIQUE) |
| Kode nota kembar | Ditolak (UNIQUE) |
| Kode layanan / nama kategori kembar | Ditolak (UNIQUE) |
| Hapus layanan yang dipakai nota lama | Ditolak (ON DELETE RESTRICT) |
| Hapus pelanggan yang punya nota | Ditolak (ON DELETE RESTRICT) |
| Hapus kategori yang punya layanan | Ditolak (ON DELETE RESTRICT) |
| Berat layanan sama dalam 1 nota | Digabung otomatis |
| Nota tanpa baris | Ditolak |
| Kenaikan tarif | Nota lama **tidak** berubah (harga tersimpan di baris detail) |
| Aksi tanpa izin peran | Ditolak oleh UI dan dijaga ulang lewat `butuh()` |
| Pembatalan nota | Hanya Manager yang boleh |
| Owner mengubah data bisnis | Ditolak — Owner bersifat baca-saja |
| Manager mengubah peran Owner | Ditolak — akun Owner dikunci |
| Akun dinonaktifkan | Tidak bisa login, riwayat transaksi tetap utuh |

---

## 🧪 Verifikasi Otomatis

```bash
# Jalankan seluruh pengujian (25 test)
python -m pytest test_app.py -v
```

Cakupan pengujian: autentikasi, tiga peran (kasir/manager/owner), ubah peran,
aktif/nonaktif akun, reset sandi, CRUD pelanggan/kategori/layanan, transaksi,
pembatalan nota, jejak audit, dan laporan periode.

Foreign key SQLite (`PRAGMA foreign_keys = ON`) selalu aktif, sehingga seluruh
aturan referensi benar-benar ditegakkan oleh mesin database — bukan sekadar
validasi di antarmuka.

---

## 🛣️ Roadmap Proyek Menuju UAS

| Pertemuan | Modul | Status |
|---|---|---|
| 09 | Catat transaksi | ✅ |
| 10 | Status, rekap & CSV | ✅ |
| 11 | Login & sandi aman | ✅ |
| 12 | Hak akses & jejak audit | ✅ |
| 13 | Dasbor & laporan periode | ✅ |
| 14 | Uji aplikasi otomatis | ✅ |
| 15 | Siapkan demo & deploy | ✅ |

---

## 👥 Kelompok 1

| Nama | NIM |
|---|---|
| Deyra Taftiar M.B | 4.52.24.3.06 |
| Haikal Ronaldo Napitupulu | 4.52.24.3.11 |
| Latifa Nafiah Putri | 4.52.24.3.14 |
| Revalia Apria Sisviyanti | 4.52.24.3.23 |

**Mata Kuliah:** Pemograman Bisnis & Perancangan Sistem Administrasi
**Dosen Pengampu:** Dwi Budi Santoso, S.Kom., M.Kom
