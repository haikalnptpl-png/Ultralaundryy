# 01 ERD dan Kamus Data: Ultra Laundry

Dokumen ini disusun dari definisi skema pada `database.py` (konstanta `SKEMA`) dan diverifikasi langsung terhadap `laundry.db` (SQLite). ERD hanya memuat tabel dan relasi yang benar-benar ada; tidak ada tabel atau relasi tambahan.

## 1. Ringkasan rancangan

Basis data aplikasi memakai SQLite dengan 7 tabel dan 7 foreign key. Foreign key diaktifkan pada setiap koneksi (`PRAGMA foreign_keys = ON` di `database.koneksi()`).

| Tabel | Isi |
| --- | --- |
| `user` | Akun pengguna aplikasi beserta peran (`owner`, `manager`, `kasir`) dan status aktif. |
| `kategori` | Kelompok layanan, misalnya Pakaian, Karpet, Boneka, Selimut, Sprei. |
| `layanan` | Data master layanan per kategori beserta satuan, tarif, dan status aktif. |
| `pelanggan` | Data pelanggan (nama, nomor HP unik, alamat). |
| `transaksi` | Header nota: kode, tanggal, pelanggan, pembuat, status, dan jejak pembatalan. Total tidak disimpan. |
| `detail_transaksi` | Baris layanan pada nota: layanan, berat/qty, dan harga satuan yang dikunci saat transaksi. |
| `audit_log` | Jejak audit aksi penting: login/gagal login, CRUD master data, nota, pembatalan, dan perubahan akun. |

## 2. ERD

Satu ERD untuk seluruh sistem. Kotak tabel memuat primary key (PK), foreign key (FK), kolom unik (U), dan tipe data. Garis putus-putus menandai relasi opsional karena `audit_log.id_user` boleh `NULL`.

![ERD Ultra Laundry](erd/erd-ultra-laundry.png)

Sumber gambar: [`docs/erd/erd-ultra-laundry.png`](erd/erd-ultra-laundry.png) (salinan dari [`docs/erd.png`](erd.png)).

## 3. Ringkasan relasi

Relasi diambil dari `PRAGMA foreign_key_list` pada setiap tabel. Kardinalitas ditulis dari induk → anak.

| No | Tabel induk | Tabel anak | Foreign key | Kardinalitas | ON DELETE |
| --- | --- | --- | --- | --- | --- |
| 1 | `kategori` | `layanan` | `layanan.id_kategori` → `kategori.id_kategori` | 1 : 0..N | RESTRICT |
| 2 | `layanan` | `detail_transaksi` | `detail_transaksi.id_layanan` → `layanan.id_layanan` | 1 : 0..N | RESTRICT |
| 3 | `pelanggan` | `transaksi` | `transaksi.id_pelanggan` → `pelanggan.id_pelanggan` | 1 : 0..N | RESTRICT |
| 4 | `user` | `transaksi` | `transaksi.id_user` → `user.id_user` | 1 : 0..N | RESTRICT |
| 5 | `transaksi` | `detail_transaksi` | `detail_transaksi.id_transaksi` → `transaksi.id_transaksi` | 1 : 0..N* | CASCADE |
| 6 | `user` | `audit_log` | `audit_log.id_user` → `user.id_user` | 1 : 0..N (opsional) | SET NULL |
| 7 | `user` | `transaksi` | `transaksi.dibatalkan_oleh` → `user.id_user` | 1 : 0..N (opsional) | RESTRICT |

\* Aplikasi menolak nota tanpa baris, sehingga secara operasional `transaksi → detail_transaksi` adalah 1 : 1..N. Di level database jumlah minimum baris tidak dapat dinyatakan sebagai foreign key.

Aturan integritas:
- `ON DELETE CASCADE` pada `detail_transaksi.id_transaksi`: menghapus nota menghapus seluruh rinciannya.
- `ON DELETE RESTRICT` pada `layanan.id_kategori`, `detail_transaksi.id_layanan`, `transaksi.id_pelanggan`, `transaksi.id_user`, dan `transaksi.dibatalkan_oleh`: data induk yang masih dipakai tidak dapat dihapus.
- `ON DELETE SET NULL` pada `audit_log.id_user`: akun boleh dihapus tanpa menghapus jejak audit; `username` tetap tersimpan.
- `PRAGMA foreign_keys = ON` dijalankan pada setiap koneksi.

## 4. Kamus data

### 4.1 Tabel `user`
Menyimpan akun pengguna dan perannya. Tidak ada pendaftaran publik; akun dibuat Manager melalui menu Kelola Akun.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_user` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Nomor unik akun. |
| `username` | TEXT | U | NOT NULL; UNIQUE (NOCASE); CHECK length(trim(username)) > 0 | — | Username login. Disimpan huruf kecil oleh `tambah_akun()`; pencarian tidak membedakan huruf besar/kecil. |
| `nama_lengkap` | TEXT | — | NOT NULL; CHECK length(trim(nama_lengkap)) > 0 | — | Nama lengkap yang tampil di antarmuka dan nota. |
| `password_hash` | TEXT | — | NOT NULL | — | Hash PBKDF2-HMAC-SHA256 600.000 iterasi, format `pbkdf2_sha256$iterasi$salt$hash`. Sandi asli tidak disimpan. |
| `role` | TEXT | — | NOT NULL; CHECK role IN ('owner','manager','kasir') | `'kasir'` | Peran RBAC: owner baca-saja, manager master data/akun, kasir transaksi. |
| `aktif` | INTEGER | — | NOT NULL; CHECK aktif IN (0,1) | `1` | 1 = aktif, 0 = nonaktif. Akun nonaktif tidak dapat login; riwayat transaksi tetap utuh. |
| `dibuat_pada` | TEXT | — | NOT NULL | `datetime('now','localtime')` | Waktu pembuatan akun. |
| `terakhir_login` | TEXT | — | NULL diizinkan | — | Diperbarui setiap login berhasil; NULL bila belum pernah login. |

### 4.2 Tabel `kategori`
Kategori induk layanan, mis. Pakaian, Karpet, Boneka, Selimut, Sprei.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_kategori` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Kunci utama kategori. |
| `nama_kategori` | TEXT | U | NOT NULL; UNIQUE (NOCASE); CHECK length(trim(nama_kategori)) > 0 | — | Nama kategori unik (case-insensitive). |
| `keterangan` | TEXT | — | NULL diizinkan | — | Deskripsi opsional. |

### 4.3 Tabel `layanan`
Layanan yang dijual di bawah sebuah kategori. Hanya layanan aktif yang muncul di halaman Kasir.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_layanan` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Kunci utama layanan. |
| `kode_layanan` | TEXT | U | NOT NULL; UNIQUE (NOCASE); CHECK length(trim(kode_layanan)) > 0 | — | Kode singkat layanan, mis. `LYN01-PAK`. |
| `nama_layanan` | TEXT | — | NOT NULL; CHECK length(trim(nama_layanan)) > 0 | — | Nama layanan yang tampil di kasir dan nota. |
| `satuan` | TEXT | — | NOT NULL; CHECK length(trim(satuan)) > 0 | `'kg'` | Satuan hitung: kg atau pcs. |
| `tarif_per_kg` | INTEGER | — | NOT NULL; CHECK typeof(tarif_per_kg)='integer' AND tarif_per_kg >= 0 | — | Tarif per kg/pcs. Disalin ke `detail_transaksi` saat nota dibuat. |
| `id_kategori` | INTEGER | FK | NOT NULL; FK → kategori.id_kategori ON DELETE RESTRICT | — | Kategori induk. Kategori yang masih punya layanan tidak dapat dihapus. |
| `aktif` | INTEGER | — | NOT NULL; CHECK aktif IN (0,1) | `1` | 1 = tampil di transaksi baru; 0 = disembunyikan, nota lama tetap utuh. |

### 4.4 Tabel `pelanggan`
Identitas pelanggan. Nomor HP wajib unik agar satu pelanggan tidak terdaftar ganda.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_pelanggan` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Kunci utama pelanggan. |
| `nama_pelanggan` | TEXT | — | NOT NULL; CHECK length(trim(nama_pelanggan)) > 0 | — | Nama pelanggan. |
| `no_hp` | TEXT | U | NOT NULL; UNIQUE (NOCASE); CHECK length(trim(no_hp)) > 0 | — | Nomor HP unik. Validasi aplikasi: hanya angka, 10–14 digit. |
| `alamat` | TEXT | — | NOT NULL; CHECK length(trim(alamat)) > 0 | `'-'` | Alamat; '-' bila dikosongkan. |

### 4.5 Tabel `transaksi`
Header nota. Total bayar tidak disimpan; dihitung dinamis dari `detail_transaksi`.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_transaksi` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Kunci utama nota. |
| `kode_nota` | TEXT | U | NOT NULL; UNIQUE (NOCASE); CHECK length(trim(kode_nota)) > 0 | — | Kode nota unik. Format normal: `NOTA-<USER>-NNN`; simulasi: `SIM-YYYYMMDD-NNN`. |
| `tanggal` | TEXT | — | NOT NULL; CHECK date(tanggal) IS NOT NULL AND date(tanggal)=tanggal | — | Tanggal nota ISO `YYYY-MM-DD`. |
| `id_pelanggan` | INTEGER | FK | NOT NULL; FK → pelanggan.id_pelanggan ON DELETE RESTRICT | — | Pelanggan pemilik nota. |
| `id_user` | INTEGER | FK | NOT NULL; FK → user.id_user ON DELETE RESTRICT | — | Kasir pembuat nota. (DB demo lama bisa berisi NULL; `inisialisasi()` mengisinya dengan id owner.) |
| `status` | TEXT | — | NOT NULL; CHECK IN ('aktif','dibatalkan') | `'aktif'` | Status transaksi. Nota batal disimpan, tetapi tidak dihitung dalam KPI/omzet. |
| `alasan_batal` | TEXT | — | NOT NULL | `''` | Alasan wajib yang diisi Manager saat membatalkan nota. |
| `dibatalkan_oleh` | INTEGER | FK | NULL diizinkan; FK → user.id_user ON DELETE RESTRICT | — | Manager yang membatalkan nota; kosong selama status aktif. |
| `dibatalkan_pada` | TEXT | — | NULL diizinkan | — | Waktu lokal server saat pembatalan; kosong selama status aktif. |

### 4.6 Tabel `detail_transaksi`
Baris layanan pada sebuah nota. Primary key gabungan mencegah layanan yang sama muncul dua kali dalam satu nota.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_transaksi` | INTEGER | PK, FK | NOT NULL; PK gabungan; FK → transaksi.id_transaksi ON DELETE CASCADE | — | Nota induk. Detail tetap ada setelah nota dibatalkan; cascade hanya berlaku bila nota secara administratif dihapus. |
| `id_layanan` | INTEGER | PK, FK | NOT NULL; PK gabungan; FK → layanan.id_layanan ON DELETE RESTRICT | — | Layanan yang dicuci. Layanan yang dipakai nota tidak dapat dihapus. |
| `berat` | REAL | — | NOT NULL; CHECK berat > 0 | — | Kuantitas kg/pcs sesuai satuan layanan. Layanan sama dalam satu nota digabung aplikasi. |
| `harga_satuan` | INTEGER | — | NOT NULL; CHECK typeof(harga_satuan)='integer' AND harga_satuan >= 0 | — | Salinan tarif saat nota dibuat; kenaikan tarif tidak mengubah nota lama. |

### 4.7 Tabel `audit_log`
Jejak audit seluruh aksi penting.

| Kolom | Tipe | Kunci | Constraint | Default | Keterangan |
| --- | --- | --- | --- | --- | --- |
| `id_audit` | INTEGER | PK | AUTOINCREMENT; NOT NULL | — | Kunci utama baris audit. |
| `waktu` | TEXT | — | NOT NULL | `datetime('now','localtime')` | Waktu aksi (waktu lokal server). |
| `id_user` | INTEGER | FK | NULL diizinkan; FK → user.id_user ON DELETE SET NULL | — | Akun pelaku. Menjadi NULL bila akun dihapus; username tetap tersimpan. |
| `username` | TEXT | — | NOT NULL | — | Snapshot username pelaku. |
| `aksi` | TEXT | — | NOT NULL; CHECK length(trim(aksi)) > 0 | — | Jenis aksi, mis. `LOGIN`, `GAGAL_LOGIN`, `CREATE`, `UPDATE`, `DELETE`, `BATAL`, `GAGAL_BATAL`. |
| `entitas` | TEXT | — | NOT NULL; CHECK length(trim(entitas)) > 0 | — | Entitas terkait, mis. `AUTH`, `PELANGGAN`, `TRANSAKSI`, `KATEGORI`, `LAYANAN`, `AKUN`. |
| `id_referensi` | TEXT | — | NULL diizinkan | — | ID/kode entitas terkait (teks). |
| `detail` | TEXT | — | NOT NULL | `'-'` | Keterangan tambahan. |

## 5. Jejak aktivitas transaksi

Pembuat, pembatal, waktu, alasan, dan status disimpan pada tabel `transaksi`; peristiwa pembatalan juga dicatat di `audit_log` dalam transaksi SQLite yang sama.

| Informasi | Lokasi pada skema | Keterangan |
| --- | --- | --- |
| Pembuat nota | `transaksi.id_user` → `user.id_user` | FK ke akun kasir. Nama/username diambil dengan join ke `user`. |
| Waktu transaksi | `transaksi.tanggal` | Tanggal nota ISO `YYYY-MM-DD`; dasar filter periode. |
| Status nota | `transaksi.status` | `'aktif'` atau `'dibatalkan'`; hanya nota aktif masuk laporan dan KPI. |
| Pembatal nota | `transaksi.dibatalkan_oleh` → `user.id_user` | Akun Manager tersimpan sebagai FK; label dan username ditampilkan melalui join. |
| Waktu pembatalan | `transaksi.dibatalkan_pada` | `datetime('now','localtime')` saat aksi dijalankan. |
| Alasan pembatalan | `transaksi.alasan_batal` | Wajib diisi; juga disalin ke rincian audit. |
| Audit pembatalan | `audit_log.aksi = 'BATAL'` | Baris audit dan perubahan status disimpan atomik pada koneksi yang sama. |
| Peran akun | `user.role` dan `user.aktif` | Role: owner/manager/kasir. Akun `aktif=0` tidak dapat login. |
| Login/perubahan data | `audit_log` | Mencakup LOGIN, GAGAL_LOGIN, CRUD master data, pembuatan nota, pembatalan, perubahan akun. |

Saat nota dibatalkan, baris nota dan rincian **tidak dihapus**. Status dan jejak pembatalan diperbarui, lalu audit dicatat; seluruh data tetap dapat ditelusuri dan nota batal tidak masuk rekap pendapatan.

## 6. Indeks dan integritas

| Nama indeks | Tabel | Kolom | Keterangan |
| --- | --- | --- | --- |
| `idx_transaksi_tanggal` | `transaksi` | `tanggal` | Non-unik; filter periode. |
| `idx_transaksi_pelanggan` | `transaksi` | `id_pelanggan` | Non-unik; join pelanggan. |
| `idx_transaksi_user` | `transaksi` | `id_user` | Non-unik; dibuat di `inisialisasi()`. |
| `idx_layanan_kategori` | `layanan` | `id_kategori` | Non-unik; join kategori. |
| `idx_detail_layanan` | `detail_transaksi` | `id_layanan` | Non-unik; join layanan. |
| `idx_audit_waktu` | `audit_log` | `waktu` | Non-unik; urutan audit. |
| `idx_audit_user` | `audit_log` | `id_user` | Non-unik; filter pelaku. |
| `idx_audit_aksi` | `audit_log` | `aksi` | Non-unik; filter aksi. |

Indeks unik dibuat otomatis oleh SQLite dari constraint UNIQUE/PK (`user.username`, `kategori.nama_kategori`, `layanan.kode_layanan`, `pelanggan.no_hp`, `transaksi.kode_nota`, PK gabungan `detail_transaksi`).

## 7. Catatan implementasi

- **Total tidak disimpan.** Omzet dihitung dinamis dengan `SUM(detail_transaksi.berat * detail_transaksi.harga_satuan)`.
- **Harga terkunci saat nota dibuat.** `detail_transaksi.harga_satuan` adalah salinan tarif saat transaksi disimpan.
- **Nomor HP unik.** `UNIQUE` pada `pelanggan.no_hp`; aplikasi juga memvalidasi angka 10–14 digit.
- **Primary key gabungan.** `detail_transaksi` memakai (`id_transaksi`, `id_layanan`); aplikasi menggabungkan qty layanan yang sama sebelum simpan.
- **RBAC tiga peran.** Matriks `IZIN`, `menu_untuk()`, dan penjaga `butuh()` berada di `keamanan.py`; `app.py` memanggilnya untuk setiap halaman. `database.py` tetap lapisan data yang tidak memeriksa peran.
- **Hash sandi terpisah.** Fungsi `buat_hash()` dan `verifikasi_password()` (PBKDF2-HMAC-SHA256, salt acak, perbandingan constant-time) berada di `keamanan.py` dan dipakai `database.py` saat membuat akun atau memeriksa login.
- **Perbedaan DB demo.** `laundry.db` ter-commit berasal dari versi skema lebih awal: beberapa CHECK baru ada di `SKEMA` sekarang dan `transaksi.id_user` pada DB demo bisa NULL; `inisialisasi()` mengisi NULL dengan akun owner. PK, FK, UNIQUE, dan tipe kolom sama.
- **Tidak ada relasi tambahan.** Relasi `kategori → layanan → detail_transaksi` bersifat transitif; tidak ada FK langsung dari `detail_transaksi` ke `kategori`.
