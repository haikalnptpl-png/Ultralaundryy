# 04 Panduan Pengguna: Ultra Laundry

Panduan ini menjelaskan alur penggunaan Ultra Laundry untuk Owner, Manager, dan Kasir, dengan tangkapan layar dari aplikasi live. Semua data pada gambar adalah data simulasi.

## 1. Sebelum mulai

Buka aplikasi lewat URL live **[https://ultralaundryy.streamlit.app/](https://ultralaundryy.streamlit.app/)**. Untuk aplikasi lokal, jalankan `streamlit run app.py`, lalu buka `http://localhost:8501`.

| Peran | Username | Sandi | Tugas utama |
| --- | --- | --- | --- |
| Owner | `admin` | `admin123` | Membaca Beranda, Laporan, Jejak Audit, dan Panduan Akses. |
| Manager | `manager` | `Manajerksr0` | Mengelola pelanggan, kategori & layanan, akun, dan membatalkan nota. |
| Kasir | `deyra` | `Deyraksr1` | Mencatat transaksi dan mencetak/mengunduh nota. |
| Kasir | `haikal` | `Haikalksr2` | Mencatat transaksi dan mencetak/mengunduh nota. |
| Kasir | `latifa` | `Latifaksr3` | Mencatat transaksi dan mencetak/mengunduh nota. |
| Kasir | `reva` | `Revaksr4` | Mencatat transaksi dan mencetak/mengunduh nota. |

Menu yang tampil berbeda untuk setiap peran:

| Peran | Menu |
| --- | --- |
| Owner | Beranda, Laporan, Jejak Audit, Panduan Akses |
| Manager | Data Pelanggan, Kategori & Layanan, Kelola Akun |
| Kasir | Kasir |

Tidak ada pendaftaran akun publik. Akun baru hanya dibuat Manager melalui menu **Kelola Akun**.

## 2. Masuk, ganti sandi, dan keluar

1. Di halaman login, isi **Username** dan **Password**, lalu klik **Masuk** (Gambar 1).
2. Setelah masuk, sidebar kiri menulis nama dan peran akun, misalnya "Administrator @admin · Owner (baca-saja laporan)".
3. Untuk mengganti sandi, buka **Ubah password** di sidebar, isi sandi lama, sandi baru, dan konfirmasi (minimal 6 karakter), lalu simpan.
4. Klik **Keluar** di sidebar setiap selesai bekerja, terutama di komputer bersama.

![Gambar 1](screenshot/panduan/01-login.jpg)

*Gambar 1. Halaman login dan tabel akun demo.*

## 3. Alur Owner (baca-saja)

Owner membuka **Beranda** untuk melihat kartu KPI dan grafik. Gunakan tombol **7 Hari**, **30 Hari**, **Bulan Ini**, atau **Semua Data**, lalu sesuaikan rentang tanggal bila perlu. Semua angka dihitung ulang dari rincian nota.

> **Catatan demo.** Database demo memuat transaksi simulasi lintas beberapa bulan, termasuk nota berstatus batal. Laporan dan grafik hanya menghitung nota aktif; gunakan **Semua Data** untuk rentang keseluruhan atau jalankan `python seed_simulasi.py` untuk memperbarui simulasi.

### 3.1 Beranda

Beranda menampilkan tujuh kartu KPI (total omzet, jumlah nota, jumlah pelanggan, layanan aktif, total qty, rata-rata per nota, nota hari ini), empat grafik (omzet per rentang, pendapatan per kategori, per layanan, tren 14 hari), dan dua tabel (transaksi terbaru, pelanggan teratas).

![Gambar 2](screenshot/panduan/02-owner-beranda.jpg)

*Gambar 2. Beranda Owner: kartu KPI, filter periode, dan grafik omzet.*

### 3.2 Laporan

Menu **Laporan** memakai filter periode yang sama dengan Beranda. Kartu omzet, jumlah nota, total qty, dan rata-rata per nota dihitung dari rincian nota pada periode terpilih. Grafik dan tabel di bawahnya mengikuti periode yang sama, sehingga angka kartu dan daftar transaksi selalu konsisten. Daftar transaksi dapat diunduh sebagai CSV.

![Gambar 3](screenshot/panduan/03-owner-laporan.jpg)

*Gambar 3. Laporan Operasional dengan filter periode.*

### 3.3 Jejak Audit

Menu **Jejak Audit** menampilkan siapa melakukan apa: login/gagal login, perubahan data pelanggan/kategori/layanan, pembuatan dan pembatalan nota beserta alasannya, perubahan peran/status akun, dan reset sandi. Gunakan filter aksi, entitas, dan jumlah baris untuk mempersempit daftar.

![Gambar 4](screenshot/panduan/04-owner-jejak-audit.jpg)

*Gambar 4. Jejak Audit: waktu, pengguna, aksi, dan entitas.*

### 3.4 Panduan Akses

Menu **Panduan Akses** menampilkan ringkasan matriks izin tiga peran beserta penjelasan tugas masing-masing.

![Gambar 5](screenshot/panduan/05-owner-panduan-akses.jpg)

*Gambar 5. Panduan Akses: matriks izin tiga peran.*

## 4. Alur Manager

Manager menjaga master data, menetapkan akun, dan mengoreksi nota. Manager tidak mencatat nota baru.

### 4.1 Data Pelanggan

Menu **Data Pelanggan** memiliki lima tab: **Daftar**, **Tambah**, **Ubah**, **Hapus**, dan **Riwayat Transaksi**. Nomor HP wajib unik, hanya angka, dan 10–14 digit. Pelanggan yang masih memiliki nota tidak dapat dihapus (aturan `ON DELETE RESTRICT`).

![Gambar 6](screenshot/panduan/06-manager-data-pelanggan.jpg)

*Gambar 6. Data Pelanggan (Manager) dengan lima tab.*

### 4.2 Membatalkan nota yang salah

1. Buka **Data Pelanggan → Riwayat Transaksi**.
2. Pilih pelanggan, lalu pilih nota pada panel **Batalkan / koreksi nota**.
3. Centang konfirmasi, isi **Alasan pembatalan**, lalu klik **Batalkan Nota**.
4. Nota berubah menjadi **dibatalkan** tetapi header dan rinciannya tetap tersimpan. Riwayat menampilkan pembuat, pembatal, waktu, dan alasan; **Jejak Audit** juga mencatat aksi tersebut.
5. Bila perlu, minta Kasir mencatat nota pengganti dengan kode baru.

### 4.3 Kategori & Layanan

Menu **Kategori & Layanan** mengatur master data dua tingkat. Kategori memiliki layanan anak dengan tarif per kg/pcs. Layanan dapat dinonaktifkan: layanan tidak muncul di pilihan transaksi baru, tetapi nota lama tetap utuh. Hanya Manager yang dapat mengubah harga, kategori, dan layanan.

![Gambar 7](screenshot/panduan/07-manager-kategori-layanan.jpg)

*Gambar 7. Kategori & Layanan: kategori induk dan tarif per layanan.*

### 4.4 Kelola Akun

Menu **Kelola Akun** dipakai untuk:
- menambah akun Kasir atau Manager baru;
- mengubah peran akun (Kasir ↔ Manager);
- mengaktifkan/menonaktifkan akun tanpa menghapus riwayat transaksinya;
- mereset sandi akun lain.

Akun **Owner dikunci** agar pemilik tidak bisa terkunci di luar. Manager tidak dapat mengubah peran akunnya sendiri.

![Gambar 8](screenshot/panduan/08-manager-kelola-akun.jpg)

*Gambar 8. Kelola Akun: tambah akun, ubah peran, reset sandi.*

## 5. Alur Kasir

Kasir adalah satu-satunya titik sentuh transaksi harian. Alurnya tiga langkah:

1. **Data Nota.** Pilih pelanggan dan tanggal; kode nota otomatis mengikuti akun kasir. Pelanggan baru dapat didaftarkan lewat panel **Pelanggan baru** (nama, nomor HP, alamat).
2. **Tambah Cucian.** Pilih kategori → layanan → isi berat/jumlah → klik **Tambah**. Layanan yang sama otomatis digabung.
3. **Keranjang.** Periksa daftar cucian; total dihitung otomatis; klik **Simpan Nota**.

Setelah tersimpan, nota dapat dicetak (HTML) atau diunduh (TXT); riwayat dapat diunduh (CSV). Kasir hanya melihat riwayat nota miliknya dan tidak dapat membatalkan nota.

![Gambar 9](screenshot/panduan/09-kasir-dasbor.jpg)

*Gambar 9. Dasbor Kasir: data nota, keranjang, dan total otomatis.*

## 6. Pesan yang mungkin muncul

| Pesan | Artinya | Yang dilakukan |
| --- | --- | --- |
| Username atau password salah. | Username/password tidak cocok, atau akun dinonaktifkan. | Periksa huruf besar-kecil sandi. Bila masih gagal, minta Manager memeriksa status akun. |
| Password lama salah. | Sandi lama yang diketik tidak sesuai. | Ketik ulang sandi yang dipakai saat masuk. |
| Password baru minimal 6 karakter. | Sandi baru terlalu pendek. | Gunakan minimal 6 karakter. |
| Konfirmasi password baru tidak sama. | Isian sandi baru dan ulangannya berbeda. | Ketik ulang keduanya dengan teliti. |
| Nomor HP harus berupa angka dan terdiri dari 10 sampai 14 digit. | Format nomor HP tidak valid. | Perbaiki nomor HP. |
| Nama, nomor HP, dan alamat wajib diisi. | Ada kolom pelanggan yang kosong. | Lengkapi semua kolom. |
| Kode nota wajib diisi. | Kode nota kosong. | Isi kode nota. |
| Nota wajib memuat minimal satu baris cucian. | Keranjang kosong saat menyimpan. | Tambahkan minimal satu layanan. |
| Berat harus lebih dari 0. / Jumlah harus lebih dari 0. | Qty tidak valid. | Isi qty lebih dari 0. |
| Akses ditolak. Peran ... tidak memiliki izin untuk tindakan ini. | Peran tidak berwenang. | Minta peran yang berwenang (lihat docs/02). |
| Nota yang dibatalkan masih terlihat di riwayat. | Pembatalan adalah soft-cancel; nota dipertahankan untuk jejak audit dan tidak masuk omzet. | Tinjau status, pembatal, waktu, dan alasan pembatalan. |
| Data sudah ada — kode layanan, nama kategori, atau nomor HP kembar. | Ada nilai `UNIQUE` yang bentrok. | Gunakan kode/nama/nomor HP lain. |
| Username ... sudah dipakai. | Username akun sudah ada. | Pilih username lain. |

## 7. Menjalankan lokal dan pemecahan masalah

**Menjalankan lokal (Windows/PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Aplikasi terbuka di `http://localhost:8501` dan membuat `laundry.db` otomatis bila belum ada. Untuk data simulasi multi-periode, hentikan aplikasi lalu jalankan `python seed_simulasi.py`. Alternatif cepat: klik dua kali `jalankan.bat`.

**Pemecahan masalah singkat:**

- **Data hilang setelah reboot Streamlit Cloud?** Itu batasan platform: file SQLite dapat kembali ke versi repositori. Masukkan ulang data demo atau jalankan seed pada salinan lokal.
- **Lupa sandi?** Manager dapat mereset sandi lewat **Kelola Akun**; akun Owner tidak dapat diubah dari halaman itu.
- **Ingin mengulang dari database kosong?** Hapus `laundry.db` lalu jalankan ulang aplikasi; data simulasi lintas 120 hari dibuat otomatis, termasuk beberapa nota batal untuk demonstrasi. Jumlah dan tanggal mengikuti tanggal seed.
- **Dasbor menampilkan Rp0?** Pastikan rentang tanggal mencakup transaksi simulasi; gunakan preset **Semua Data** pada Beranda.
