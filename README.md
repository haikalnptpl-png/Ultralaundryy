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

## 📚 Dokumentasi & Data Simulasi

| Berkas | Isi |
|---|---|
| `docs/erd.png` | Satu ERD untuk seluruh sistem: 7 tabel, 6 foreign key, kardinalitas, dan relasi opsional. |
| `docs/01_erd_dan_kamus_data.pdf` | ERD lengkap + ringkasan relasi + kamus data per tabel (kolom, tipe, PK/FK, constraint, default, keterangan). |
| `tests/test_hak_akses.py` | Uji matriks izin dan penolakan akses untuk Owner, Manager, dan Kasir. |
| `seed_simulasi.py` | Pengisi data simulasi multi-periode yang idempoten (aman dijalankan berulang). |

### Mengisi data simulasi

```bash
# Pratinjau rencana tanpa mengubah database
python seed_simulasi.py --dry-run

# Isi 120 hari terakhir (14 hari terakhir selalu padat)
python seed_simulasi.py

# Periode dan jumlah pelanggan lain
python seed_simulasi.py --hari 180 --pelanggan 12

# Hapus hanya data simulasi
python seed_simulasi.py --hapus
```

- Kode nota simulasi berformat `SIM-YYYYMMDD-NNN`, sehingga eksekusi ulang
  **melewati nota yang sudah ada** dan tidak membuat duplikat.
- Pelanggan simulasi ditandai `[SIM]` dengan nomor HP khusus `0899...`.
- `--hapus` hanya menghapus nota `SIM-` dan pelanggan `[SIM]` yang tidak lagi
  memiliki nota; data nyata tidak disentuh.
- Skrip menulis langsung ke tabel transaksi/detail dan **tidak** membuat entri
  `audit_log`, karena pembuatan nota lewat skrip bukan aksi pengguna di UI.
- Untuk mencoba tanpa menyentuh database demo: salin `laundry.db`, lalu jalankan
  `python seed_simulasi.py --db salinan_laundry.db`.

Diverifikasi pada salinan `laundry.db` tanggal 13 Desember 2026: 120 hari
menghasilkan 86 nota simulasi; eksekusi kedua menambah 0 nota; `--hapus`
mengembalikan jumlah nota ke kondisi awal dan `PRAGMA foreign_key_check` tetap
bersih.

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
| `seed_simulasi.py` | Pengisi data simulasi multi-periode (idempoten; `--dry-run`, `--hapus`) |
| `laundry.db` | Basis data SQLite (dibuat otomatis saat pertama dijalankan) |
| `test_app.py` | Pengujian lapisan data dengan pytest (25 test) |
| `tests/test_hak_akses.py` | Pengujian matriks izin dan penolakan akses 3 peran (120 test; 2 xfail tercatat) |
| `tests/conftest.py` | Menambahkan root proyek ke `sys.path` agar impor `database`/`app` bekerja dari folder `tests/` |
| `docs/erd.png` | ERD seluruh sistem (7 tabel, 6 relasi) |
| `docs/01_erd_dan_kamus_data.pdf` | ERD + kamus data per tabel |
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

> **Batas lapisan.** RBAC ditegakkan di `app.py` (`IZIN`, `menu_untuk()`, `butuh()`).
> `database.py` adalah lapisan data yang tidak memeriksa peran; fungsi database
> bukan jalur akses pengguna dan tidak boleh dipanggil langsung dari luar aplikasi
> untuk melewati aturan.
>
> **Celah yang dicatat.** `halaman_panduan_akses()` belum memanggil
> `butuh("dasbor_owner")`; halaman itu hanya dijaga oleh menu dan dispatch
> `main()`. Isinya teks statis sehingga dampaknya rendah. Pengujian menandainya
> `xfail(strict=True)` agar celah terlihat dan otomatis menjadi peringatan bila
> kelak diperbaiki.


---

## 🗄️ ERD

![ERD Ultra Laundry](docs/erd.png)

Satu ERD untuk seluruh sistem, disusun dari `SKEMA` di `database.py` dan
diverifikasi terhadap `laundry.db`: **7 tabel, 6 foreign key, tanpa relasi
tambahan**. Versi lengkap beserta kamus data ada di
[`docs/01_erd_dan_kamus_data.pdf`](docs/01_erd_dan_kamus_data.pdf).

| Induk | Anak | Foreign key | Kardinalitas | ON DELETE |
|---|---|---|---|---|
| `kategori` | `layanan` | `layanan.id_kategori` | 1 : 0..N | RESTRICT |
| `layanan` | `detail_transaksi` | `detail_transaksi.id_layanan` | 1 : 0..N | RESTRICT |
| `pelanggan` | `transaksi` | `transaksi.id_pelanggan` | 1 : 0..N | RESTRICT |
| `user` | `transaksi` | `transaksi.id_user` | 1 : 0..N | RESTRICT |
| `transaksi` | `detail_transaksi` | `detail_transaksi.id_transaksi` | 1 : 0..N* | CASCADE |
| `user` | `audit_log` | `audit_log.id_user` | 1 : 0..N (opsional) | SET NULL |

\* Aplikasi menolak nota tanpa baris, sehingga secara operasional transaksi →
detail adalah 1 : 1..N. Di level database, jumlah minimum baris tidak dapat
dinyatakan sebagai foreign key.

| Tabel | Kolom | Catatan |
|---|---|---|
| `user` | id_user, username, nama_lengkap, password_hash, role, aktif, dibuat_pada, terakhir_login | `username` UNIQUE; role `owner`/`manager`/`kasir` |
| `kategori` | id_kategori, nama_kategori, keterangan | `nama_kategori` UNIQUE |
| `layanan` | id_layanan, kode_layanan, nama_layanan, satuan, tarif_per_kg, **id_kategori**, aktif | `kode_layanan` UNIQUE, FK ke kategori |
| `pelanggan` | id_pelanggan, nama_pelanggan, **no_hp**, alamat | `no_hp` UNIQUE |
| `transaksi` | id_transaksi, kode_nota, tanggal, id_pelanggan, **id_user** | `kode_nota` UNIQUE; tanpa kolom total |
| `detail_transaksi` | id_transaksi, id_layanan, berat, **harga_satuan** | **PK gabungan (id_transaksi, id_layanan)** |
| `audit_log` | id_audit, waktu, id_user, username, aksi, entitas, id_referensi, detail | Jejak audit |

> **Catatan DB demo.** `laundry.db` yang ter-commit berasal dari versi skema lebih
> awal: beberapa `CHECK` baru ada di `SKEMA` sekarang, dan `transaksi.id_user`
> masih boleh `NULL`. `inisialisasi()` mengisi `NULL` dengan akun owner; database
> baru memakai definisi terbaru (`NOT NULL`). PK, FK, UNIQUE, dan tipe kolom sama.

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
# Pengujian lapisan data (25 test)
python -m pytest test_app.py -v

# Pengujian matriks izin & penolakan akses 3 peran
python -m pytest tests/test_hak_akses.py -v

# Seluruh pengujian
python -m pytest -q
```

Hasil terakhir pada 13 Desember 2026:

- `test_app.py`: **25 passed**.
- `tests/test_hak_akses.py`: **118 passed, 2 xfailed** (120 test). Kedua `xfail`
  adalah celah `halaman_panduan_akses()` yang sengaja dicatat, bukan kegagalan
  tak terduga.

Cakupan pengujian: autentikasi, tiga peran (kasir/manager/owner), ubah peran,
aktif/nonaktif akun, reset sandi, CRUD pelanggan/kategori/layanan, transaksi,
pembatalan nota, jejak audit, laporan periode, matriks `IZIN`, konsistensi
`MATRIKS_IZIN`, menu per peran, `butuh()`, penolakan halaman lintas peran, dan
menu sidebar nyata lewat `AppTest`.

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
