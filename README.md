# 🧺 ULTRA LAUNDRY
### Sistem Administrasi Transaksi Operasional

**Demo live:** [https://ultralaundryy.streamlit.app/](https://ultralaundryy.streamlit.app/)
**Repositori:** [https://github.com/haikalnptpl-png/Ultralaundryy](https://github.com/haikalnptpl-png/Ultralaundryy)

Aplikasi **Streamlit + SQLite** untuk mengelola operasional laundry: data pelanggan,
kategori & layanan beserta tarifnya, transaksi kasir lengkap dengan nota,
login multiuser berbasis peran, jejak audit, dan laporan berbasis periode.

---

## 🎯 Ringkasan Masalah Bisnis

Ultra Laundry mencatat pesanan di buku nota dan spreadsheet lepas. Satu baris memuat
nama, nomor HP, kategori, layanan, berat, dan harga sekaligus, sehingga:

1. **Data tidak atomik** — sulit dipilah per kategori dan sulit divalidasi.
2. **Hitungan manual** — rumus mudah terhapus atau bergeser saat antrean ramai,
   sehingga risiko salah hitung tinggi.
3. **Tidak ada riwayat terstruktur** — pesanan tidak terhubung lewat kunci identitas,
   sehingga riwayat pelanggan dan pendapatan per periode sulit ditelusuri.

Sistem ini menggantinya dengan basis data relasional: pelanggan ditulis sekali,
kategori & layanan menjadi pilihan baku bertarif, tarif disalin ke baris nota saat
transaksi (sehingga kenaikan harga tidak mengubah nota lama), total dihitung otomatis,
dan setiap aksi pengguna tercatat di jejak audit.

| Dampak lama | Perbaikan di sistem |
|---|---|
| Data berumpun dalam satu sel | Tujuh tabel ternormalisasi dengan PK/FK |
| Hitung manual rawan salah | Total = Σ(berat × harga_satuan), dihitung database |
| Riwayat tidak tertelusuri | Nota ber-kode, riwayat per pelanggan, laporan periode |
| Tidak ada kendali akses | 3 peran dengan pemisahan tugas + jejak audit |

---

## 👥 Anggota Kelompok dan Peran dalam Tim

| Nama | NIM | Peran dalam tim |
|---|---|---|
| Deyra Taftiar M.B | 4.52.24.3.06 | Ketua kelompok; analisis kebutuhan bisnis, koordinasi, laporan & presentasi |
| Haikal Ronaldo Napitupulu | 4.52.24.3.11 | Pengembang aplikasi: antarmuka Streamlit, RBAC, integrasi, deployment |
| Latifa Nafiah Putri | 4.52.24.3.14 | Basis data & backend: skema, query laporan, migrasi, seed simulasi |
| Revalia Apria Sisviyanti | 4.52.24.3.23 | Pengujian & mutu: pytest, uji black-box, tangkapan layar, panduan pengguna |

**Mata kuliah:** Pemograman Bisnis & Perancangan Sistem Administrasi  
**Dosen Pengampu:** Dwi Budi Santoso, S.Kom., M.Kom  
**Institusi:** Politeknik Negeri Semarang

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

## 🛡️ Tiga Peran dan Pemisahan Tugas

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

**Alasan bisnis pembagian tugas** (versi lengkap di
[`docs/02_matrik_akses_dan_analisis_dasbor.pdf`](docs/02_matrik_akses_dan_analisis_dasbor.pdf)):

- **Owner — baca-saja.** Pemilik menilai kinerja usaha. Bila Owner juga boleh mencatat
  atau menghapus transaksi, angka yang ia nilai dapat ia ubah sendiri sehingga laporan
  kehilangan kredibilitas. Owner membuka Beranda, Laporan (termasuk unduh), Jejak Audit,
  dan Panduan Akses.
- **Manager — master data dan koreksi.** Manager menjaga mutu data pelanggan, kategori,
  layanan/harga, menetapkan akun, dan mengoreksi nota lewat **Riwayat Transaksi**.
  Manager tidak mencatat nota baru agar tidak ada satu orang yang membuat sekaligus
  menghapus jejak transaksi yang sama.
- **Kasir — transaksi harian.** Kasir satu-satunya titik sentuh transaksi: memilih atau
  mendaftarkan pelanggan, mencatat nota, mencetak/mengunduh nota, dan melihat riwayat
  miliknya. Kasir tidak dapat mengubah tarif, menghapus nota, atau membuka laporan.

Prinsip yang dipakai: **least privilege**, **segregation of duties**, dan
**akuntabilitas** melalui `audit_log`. Izin didefinisikan satu kali di `IZIN`
(dict tindakan → peran) pada `app.py`, lalu dipakai untuk menyusun menu **dan** dijaga
ulang lewat `butuh()` di server — menyembunyikan menu saja tidak cukup.

---

## 🚀 Cara Menjalankan

### Opsi 1 — Langsung buka demo online ⭐

Kunjungi **[https://ultralaundryy.streamlit.app/](https://ultralaundryy.streamlit.app/)**.
Tidak perlu install apa pun.

> Demo Streamlit Cloud memakai `laundry.db` yang ikut ter-commit. Bila halaman demo
> menampilkan error setelah pembaruan, buka **Manage app → Reboot app** di dashboard
> Streamlit Cloud agar kode & DB terbaru ikut ter-deploy.

> **Saat demo:** `laundry.db` berisi 6 nota contoh bertanggal **12–19 Oktober 2026**
> (omzet Rp167.500). Karena hari ini 13 Desember 2026, preset **30 Hari** pada Beranda
> menampilkan Rp0. Klik **Semua Data** agar seluruh nota dan grafik tampil. Untuk data
> 30 hari yang penuh, jalankan `python seed_simulasi.py` pada salinan lokal.

### Opsi 2 — Jalankan di lokal (Windows / PowerShell)

Versi yang dipakai: **Python 3.14.7** dan **Streamlit 1.66.1**
(`requirements.txt` mengunci `streamlit==1.66.1`).

```powershell
# 1. Buat virtual environment
python -m venv .venv

# 2. Aktifkan (PowerShell)
.\.venv\Scripts\Activate.ps1
# Bila kebijakan eksekusi memblokir:
# Set-ExecutionPolicy -Scope Process Bypass

# 3. Pasang dependensi
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. Jalankan aplikasi
python -m streamlit run app.py
```

Aplikasi terbuka di **http://localhost:8501**. Alternatif cepat: klik dua kali
`jalankan.bat` (launcher Windows). Launcher memakai `.venv` bila ada, lalu memakai
Python sistem dan memasang `requirements.txt` otomatis bila Streamlit belum tersedia.

### Mulai dari database kosong

Hapus `laundry.db`, lalu jalankan aplikasi. `database.inisialisasi()` membuat ulang
skema dan data awal secara otomatis: **5 pelanggan, 5 kategori, 15 layanan, 4 nota,
omzet Rp117.000**.

### Mengisi data simulasi multi-periode

```bash
# Pratinjau rencana tanpa mengubah database
python seed_simulasi.py --dry-run

# Isi 120 hari terakhir (14 hari terakhir selalu padat)
python seed_simulasi.py

# Periode dan jumlah pelanggan lain
python seed_simulasi.py --hari 180 --pelanggan 12

# Hapus hanya data simulasi
python seed_simulasi.py --hapus

# Coba tanpa menyentuh database demo
python seed_simulasi.py --db salinan_laundry.db
```

- Kode nota simulasi berformat `SIM-YYYYMMDD-NNN`, sehingga eksekusi ulang
  **melewati nota yang sudah ada** dan tidak membuat duplikat.
- Pelanggan simulasi ditandai `[SIM]` dengan nomor HP khusus `0899...`.
- `--hapus` hanya menghapus nota `SIM-` dan pelanggan `[SIM]` yang tidak lagi
  memiliki nota; data nyata tidak disentuh.
- Skrip menulis langsung ke tabel transaksi/detail dan **tidak** membuat entri
  `audit_log`, karena pembuatan nota lewat skrip bukan aksi pengguna di UI.

Diverifikasi pada salinan `laundry.db` tanggal 13 Desember 2026: 120 hari
menghasilkan 86 nota simulasi; eksekusi kedua menambah 0 nota; `--hapus`
mengembalikan jumlah nota ke kondisi awal dan `PRAGMA foreign_key_check` tetap
bersih.

### Menjalankan pengujian

```bash
# Seluruh pengujian
python -m pytest -q

# Per berkas
python -m pytest test_app.py -v
python -m pytest tests/test_hak_akses.py -v
python -m pytest tests/test_laporan.py -v
```

Hasil terakhir 13 Desember 2026: **162 passed, 2 xfailed** (164 test),
sekitar 2–3 menit pada mesin uji (Windows 11, Python 3.14.7).

---

## 📁 Struktur Repositori

```text
Ultralaundryy/
├── .gitignore
├── .streamlit/
│   └── config.toml
├── .vscode/                  # konfigurasi demo lokal (launch & task)
├── README.md
├── requirements.txt
├── app.py                    # antarmuka Streamlit + RBAC
├── database.py               # skema, CRUD, laporan, audit
├── seed_simulasi.py          # pengisi data simulasi multi-periode
├── laundry.db                # database demo yang ter-commit
├── jalankan.bat              # launcher Windows
├── test_app.py               # 25 test lapisan data
├── tests/
│   ├── conftest.py
│   ├── test_hak_akses.py     # 120 test RBAC
│   └── test_laporan.py       # 19 test konsistensi laporan
├── docs/
│   ├── 01_erd_dan_kamus_data.pdf
│   ├── 02_matrik_akses_dan_analisis_dasbor.pdf
│   ├── 03_hasil_pengujian.pdf
│   ├── 04_panduan_pengguna.pdf
│   ├── erd.png
│   └── screenshot/           # 9 tangkapan layar aplikasi live
├── screenshots/              # arsip tangkapan layar lama (tidak dipakai di dokumen)
└── assets/
    └── logo.png
```

| Berkas | Isi |
|---|---|
| `app.py` | Antarmuka Streamlit: login, menu per peran, form, tabel, nota, laporan, audit, kelola akun |
| `database.py` | Lapisan data SQLite: skema tabel, seed data, CRUD, query pelaporan, audit log |
| `seed_simulasi.py` | Pengisi data simulasi multi-periode (idempoten; `--dry-run`, `--hapus`) |
| `test_app.py` | Pengujian lapisan data dengan pytest (25 test) |
| `tests/test_hak_akses.py` | Pengujian matriks izin dan penolakan akses 3 peran (120 test) |
| `tests/test_laporan.py` | Pengujian konsistensi angka laporan & filter periode (19 test) |
| `tests/conftest.py` | Menambahkan root proyek ke `sys.path` |
| `docs/` | ERD, kamus data, analisis dasbor, hasil pengujian, panduan pengguna, screenshot |
| `.streamlit/config.toml` | Konfigurasi tema (warna tombol, latar, font) |
| `jalankan.bat` | Launcher cepat untuk Streamlit (Windows) |

---

## 📚 Dokumentasi

| Dokumen | Isi |
|---|---|
| [`docs/01_erd_dan_kamus_data.pdf`](docs/01_erd_dan_kamus_data.pdf) | Satu ERD seluruh sistem + ringkasan relasi + kamus data tiap tabel (kolom, tipe, PK/FK, constraint, default, keterangan) + pemetaan jejak aktivitas transaksi (pembuat, pembatal, waktu, alasan) |
| [`docs/02_matrik_akses_dan_analisis_dasbor.pdf`](docs/02_matrik_akses_dan_analisis_dasbor.pdf) | Matriks hak akses + alasan bisnis, jawaban 4 pertanyaan dasbor, KPI periode vs kondisi saat ini, definisi pembanding, contoh keputusan |
| [`docs/03_hasil_pengujian.pdf`](docs/03_hasil_pengujian.pdf) | 18 skenario black-box (kondisi awal, langkah, input, hasil diharapkan, hasil aktual, status) + bukti per skenario + keluaran pytest |
| [`docs/04_panduan_pengguna.pdf`](docs/04_panduan_pengguna.pdf) | Alur singkat tiap peran beserta tangkapan layar utama |
| [`docs/erd.png`](docs/erd.png) | Gambar ERD (7 tabel, 6 relasi) |
| [`docs/screenshot/`](docs/screenshot/) | Tangkapan layar aplikasi live untuk login, Owner, Manager, dan Kasir |

---

## 📊 Ringkasan Isi Laporan

### 1. Matriks hak akses dan alasan bisnis

Matriks lengkap ada di bagian **Tiga Peran dan Pemisahan Tugas** di atas. Rincian
alasan, penjagaan berlapis, dan konsekuensinya ada di
[`docs/02`](docs/02_matrik_akses_dan_analisis_dasbor.pdf). Ringkasnya:

| Peran | Wewenang | Alasan |
|---|---|---|
| Owner | Beranda, Laporan, unduh, Audit, Panduan | Penilai kinerja tidak boleh mengubah data yang dinilai |
| Manager | Akun, pelanggan, kategori/layanan, koreksi nota | Penjaga master data dan pengoreksi, terpisah dari pencatat transaksi |
| Kasir | Dasbor Kasir, nota, riwayat sendiri | Titik sentuh transaksi; tanpa akses harga, hapus nota, atau laporan |

### 2. Jawaban empat pertanyaan uji dasbor

| Pertanyaan | Jawaban |
|---|---|
| **Siapa** | Pengambil keputusan utama: **Owner**. Manager memakai laporan untuk mengendalikan master data; Kasir memakai ringkasan nota untuk pekerjaan harian. |
| **Apa** | 7 KPI (omzet, nota, pelanggan, layanan aktif, qty, rata-rata/nota, nota hari ini), 4 grafik (omzet per rentang, per kategori, per layanan, tren 14 hari), 2 tabel (transaksi terbaru, pelanggan teratas). |
| **Kapan** | Preset 7 hari, 30 hari, bulan ini, semua data, dan rentang kustom; batas inklusif di kedua ujung; Laporan memakai filter periode yang sama. |
| **Lalu apa** | Angka dipakai untuk jadwal staf, stok bahan, prioritas layanan, target omzet, dan program pelanggan (contoh di poin 5). |

### 3. KPI periode vs KPI kondisi saat ini

Angka berikut berasal dari salinan `laundry.db` yang diisi
`seed_simulasi.py --hari 120 --pelanggan 12` (simulasi berakhir 13 Desember 2026).
Ini **data simulasi**, bukan data usaha nyata.

| KPI | Definisi | 30 hari (14 Nov–13 Des 2026) | Kondisi saat ini (semua data) |
|---|---|---:|---:|
| Total omzet | Σ(berat × harga_satuan) | Rp1.872.000 | Rp4.050.000 |
| Jumlah nota | COUNT(DISTINCT id_transaksi) | 41 | 92 |
| Total qty dicuci | Σ berat | 197 | 442 |
| Rata-rata per nota | omzet ÷ jumlah nota | Rp45.659 | Rp44.022 |
| Omzet hari ini | omzet 13 Des 2026 | Rp165.500 | Rp165.500 |
| Nota hari ini | nota 13 Des 2026 | 3 | 3 |
| Pelanggan | COUNT(pelanggan) | 19 | 19 |
| Layanan aktif | layanan dengan `aktif = 1` | 15 | 15 |

### 4. Definisi pembanding setara

- **Panjang periode sama:** 30 hari dibandingkan 30 hari sebelumnya
  (15 Okt–13 Nov 2026), bukan bulan berjalan yang baru 13 hari.
- **Batas inklusif dan tidak tumpang tindih:** 14 Nov–13 Des vs 15 Okt–13 Nov.
- **Definisi metrik sama:** omzet selalu Σ(berat × harga_satuan); nota yang dibatalkan
  sudah dihapus sehingga tidak dihitung pada periode mana pun.
- **Populasi sama:** semua kategori, layanan, dan pelanggan ikut dihitung.
- **Sumber sama:** kedua periode berasal dari dataset simulasi yang sama.

| Pembanding 30 hari | Omzet | Nota | Qty | Rata-rata/nota |
|---|---:|---:|---:|---:|
| 15 Okt–13 Nov 2026 | Rp663.000 | 17 | 74 | Rp39.000 |
| 14 Nov–13 Des 2026 | Rp1.872.000 | 41 | 197 | Rp45.659 |
| Perubahan | +182% | +141% | +166% | +17% |

### 5. Contoh keputusan dari angka simulasi

| Temuan | Interpretasi | Keputusan / tindak lanjut | Penanggung jawab |
|---|---|---|---|
| Omzet 30 hari naik 182% | Permintaan naik kuat | Tambah stok deterjen/pewangi dan satu staf akhir pekan; evaluasi 30 hari lagi | Owner + Manager |
| Boneka + Sprei = 46,7% omzet | Dua kategori menopang hampir separuh omzet | Prioritaskan slot Express, siapkan kemasan, buat bundling Boneka + Sprei | Manager |
| Cuci Sprei Express Rp275.000 (teratas) | Layanan cepat diminati | Jaga kapasitas mesin Express; upsell dari Reguler | Kasir |
| Rata-rata/nota naik 17% | Nilai transaksi membaik | Target Rp50.000/nota; dorong minimal 2 jenis cucian per nota | Owner |
| Karpet Rp292.000 dari 18 nota | Sering, tetapi nilai per nota terendah (Rp16.222) | Tinjau tarif dan buat promo minimal berat | Manager |
| Pelanggan 08: Rp656.000 dari 25 nota | Pelanggan loyal | Program loyalitas (mis. potongan setelah 10 nota) | Manager |

### 6. Jejak aktivitas transaksi sesuai skema aktual

ERD dan kamus data memuat tabel akun/pengguna, peran, serta jejak aktivitas transaksi.
Skema aktual **tidak** menyimpan kolom `pembatal` dan `alasan` di tabel `transaksi`;
keduanya direpresentasikan secara sengaja melalui `audit_log`:

| Informasi | Lokasi di skema aktual |
|---|---|
| Pembuat nota | `transaksi.id_user` → `user.id_user` (FK, nama kasir di-join) |
| Waktu transaksi | `transaksi.tanggal` (ISO `YYYY-MM-DD`) |
| Pembatal nota | baris `audit_log` dengan `aksi = 'BATAL'`; `id_user` = Manager yang membatalkan |
| Waktu pembatalan | `audit_log.waktu` (`datetime('now','localtime')`) |
| Alasan pembatalan | `audit_log.detail`, format `pelanggan=...; alasan=...` |
| Jejak login/perubahan data | `audit_log` (aksi, entitas, id_referensi, detail) |

Nota yang dibatalkan dihapus dari `transaksi` (detail ikut terhapus lewat
`ON DELETE CASCADE`), tetapi jejak pembatalannya tetap tersimpan di `audit_log`.
Pemetaan ini konsisten dengan kode `app.py` dan diuji pada
`tests/test_hak_akses.py` serta skenario S12 di `docs/03_hasil_pengujian.pdf`.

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
| `audit_log` | id_audit, waktu, id_user, username, aksi, entitas, id_referensi, detail | Jejak audit; `id_user` boleh NULL (SET NULL) |

> **Catatan DB demo.** `laundry.db` yang ter-commit berasal dari versi skema lebih
> awal: beberapa `CHECK` baru ada di `SKEMA` sekarang, dan `transaksi.id_user`
> masih boleh `NULL`. `inisialisasi()` mengisi `NULL` dengan akun owner; database
> baru memakai definisi terbaru (`NOT NULL`). PK, FK, UNIQUE, dan tipe kolom sama.

---

## 🧭 Menu Navigasi

### 1. 🔐 Login

- Halaman login dengan username & password.
- Password disimpan sebagai **hash PBKDF2-HMAC-SHA256** (bukan teks asli).
- Sandi salah ditolak; akun nonaktif tidak bisa login.

### 2. 🏠 Beranda (Owner)

Ringkasan operasional dengan `st.metric`: total omzet, jumlah nota, jumlah pelanggan,
layanan aktif, total qty dicuci, rata-rata per nota, dan nota hari ini.
Dilengkapi grafik pendapatan per kategori, per layanan, tren 14 hari, 5 transaksi
terbaru, dan pelanggan teratas. **Semua angka dihitung dinamis** dari
`detail_transaksi` — tidak ada total yang disimpan di database.

### 3. 📊 Laporan (Owner)

Laporan operasional berdasarkan **periode tanggal** yang dipilih:

- Total omzet, jumlah nota, total qty, rata-rata per nota.
- Grafik omzet harian dan pendapatan per kategori.
- Daftar transaksi per periode (dapat diunduh CSV).
- Performa layanan per periode.

### 4. 👥 Data Pelanggan (Manager)

Tab yang tersedia: **Daftar**, **Tambah**, **Ubah**, **Hapus**, dan
**Riwayat Transaksi**. Nomor HP **wajib unik** dan divalidasi 10–14 digit.
Pembatalan/koreksi nota dilakukan dari tab Riwayat Transaksi (kewenangan Manager,
wajib centang konfirmasi, alasan opsional, tercatat di audit).

### 5. 🧺 Kategori & Layanan (Manager)

Master data dua tingkat. Kategori memiliki **layanan anak** dengan tarif per kg/pcs.
Layanan dapat dinonaktifkan (tidak muncul di pilihan transaksi baru, tetapi nota
lama tetap utuh). Hanya Manager yang dapat mengubah harga, kategori, dan layanan.

### 6. 🛒 Kasir (Kasir)

Alur 3 langkah:

1. **Data Nota** — pilih pelanggan, tanggal, kode nota otomatis per akun kasir.
   Pelanggan baru dapat didaftarkan lewat panel **➕ Pelanggan baru**.
2. **Tambah Cucian** — pilih kategori → layanan → berat/jumlah → **➕ Tambah**.
3. **Keranjang** — layanan yang sama otomatis **digabung**, total dihitung
   otomatis, lalu tekan **💾 Simpan Nota**.

Tersedia struk nota cetak (HTML) dan unduh nota (.TXT) / riwayat (.CSV).
Kasir hanya melihat riwayat nota miliknya dan tidak dapat membatalkan nota.

### 7. 🔐 Kelola Akun (Manager)

- Tambah akun Kasir atau Manager baru.
- Ubah peran akun (Kasir ↔ Manager).
- Aktifkan/nonaktifkan akun tanpa menghapus riwayat transaksinya.
- Reset sandi akun lain.
- Akun **Owner dikunci** agar pemilik tidak bisa terkunci di luar.

### 8. 🔒 Jejak Audit (Owner)

Catatan seluruh aksi pengguna: login/logout dan kegagalan login, perubahan data
pelanggan/kategori/layanan, pembuatan dan **pembatalan** nota (beserta alasan),
perubahan peran/status akun, dan reset sandi. Filter berdasarkan aksi, entitas,
dan jumlah baris.

### 9. 📘 Panduan Akses (Owner)

Ringkasan matriks izin tiga peran beserta penjelasan tugas masing-masing peran.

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
python -m pytest -q
```

Hasil terakhir pada 13 Desember 2026:

| Berkas | Hasil |
|---|---|
| `test_app.py` | 25 passed |
| `tests/test_hak_akses.py` | 118 passed, 2 xfailed (120 test) |
| `tests/test_laporan.py` | 19 passed |
| **Total** | **162 passed, 2 xfailed** (164 test) |

Kedua `xfail` adalah celah `halaman_panduan_akses()` yang sengaja dicatat, bukan
kegagalan tak terduga. Cakupan: autentikasi, tiga peran, ubah peran, aktif/nonaktif
akun, reset sandi, CRUD pelanggan/kategori/layanan, transaksi, pembatalan nota,
jejak audit, laporan periode, matriks `IZIN`, menu per peran, `butuh()`, penolakan
halaman lintas peran, sidebar nyata lewat `AppTest`, serta konsistensi angka
laporan (kartu vs rincian, batas rentang inklusif, periode kosong).

> **Perbaikan yang ditemukan saat pengujian.** Sebelum pengujian laporan,
> `ringkasan()` memakai `COUNT(t.id_transaksi)` pada query yang di-join ke
> `detail_transaksi`, sehingga satu nota dengan dua layanan terhitung dua nota.
> Fungsi sekarang memakai `COUNT(DISTINCT t.id_transaksi)`, konsisten dengan
> `omzet_rentang()`. Dampaknya: kartu "Jumlah Nota" dan "Rata-rata per Nota" di
> Beranda kini benar untuk nota multi-layanan.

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

## 🖼️ Tangkapan Layar

Seluruh tangkapan layar diambil dari aplikasi live pada 13 Desember 2026 dan
disimpan di [`docs/screenshot/`](docs/screenshot/).

| Berkas | Halaman |
|---|---|
| `01_login.jpg` | Login & akun demo |
| `02_beranda_owner.jpg` | Beranda Owner (dasbor pengambil keputusan) |
| `03_laporan_owner.jpg` | Laporan Operasional |
| `04_jejak_audit_owner.jpg` | Jejak Audit |
| `05_panduan_akses_owner.jpg` | Panduan Akses |
| `06_data_pelanggan_manager.jpg` | Data Pelanggan (Manager) |
| `07_kategori_layanan_manager.jpg` | Kategori & Layanan (Manager) |
| `08_kelola_akun_manager.jpg` | Kelola Akun (Manager) |
| `09_kasir_kasir.jpg` | Dasbor Kasir |

![Beranda Owner](docs/screenshot/02_beranda_owner.jpg)

---

## 📖 Sumber dan Alat Bantu

**Sumber rujukan:**

- Materi kuliah Pemograman Bisnis & Perancangan Sistem Administrasi (Modul 1–7) dan
  arahan dosen pengampu.
- Deskripsi proses bisnis dan data contoh Ultra Laundry dari laporan kelompok;
  bukan data pelanggan nyata.
- Dokumentasi resmi Python 3, Streamlit, SQLite, pandas, Pillow, dan pytest.

**Alat bantu:**

- **Streamlit** untuk antarmuka, **SQLite** untuk basis data, **pandas** untuk tabel,
  **Pillow** untuk memproses gambar.
- **pytest** dan `streamlit.testing.v1.AppTest` untuk pengujian otomatis.
- **ReportLab** dan **pypdf** dipakai di luar runtime untuk membuat dan memeriksa
  berkas PDF di `docs/`; keduanya **tidak** termasuk `requirements.txt` aplikasi.
- **Alat bantu AI (OpenCode)** digunakan untuk menyusun draf dokumentasi, memeriksa
  konsistensi skema dengan kode, dan membantu menulis pengujian. Seluruh kode, angka,
  dan status pengujian diverifikasi dengan menjalankan aplikasi, `pytest`, dan query
  langsung ke SQLite; tidak ada tangkapan layar atau hasil uji yang direkayasa.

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
