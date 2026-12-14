# 03 Hasil Pengujian: Ultra Laundry

Dokumen ini memuat 18 skenario black-box, bukti yang diperiksa per skenario, keluaran pytest, bukti tampilan, dan batasan yang dicatat jujur. Aplikasi diuji pada aplikasi live dan salinan lokal; seluruh data adalah data simulasi.

## 1. Ringkasan pengujian

| Hal | Keterangan |
| --- | --- |
| Tanggal uji | 13 Desember 2026 |
| Lingkungan | Windows 11 (OneDrive), PowerShell, Python 3.14.7, Streamlit 1.66.1, pandas ≥ 2.2, Pillow ≥ 10, pytest ≥ 8 + `streamlit.testing.v1.AppTest` |
| Data awal | Database uji terpisah; database kosong menghasilkan 4 nota, 5 pelanggan, 15 layanan, omzet Rp117.000. Database demo live berisi 6 nota (Rp167.500). Data simulasi 120 hari dipakai untuk analisis KPI. |
| Akun demo | `admin` (Owner), `manager` (Manager), `deyra`/`haikal`/`latifa`/`reva` (Kasir) |
| Hasil black-box | 18 skenario dijalankan, 18 LULUS |
| Hasil pytest | 162 passed, 2 xfailed, 1 warning (136,88 detik pada run dokumen; 155,76 detik pada verifikasi akhir) |
| Temuan | 2 temuan: 1 diperbaiki (`COUNT(DISTINCT id_transaksi)`), 1 celah dicatat (`xfail(strict=True)`) |

Setiap skenario dijalankan pada database uji terpisah agar data demo tidak berubah. Hasil yang diharapkan ditulis dari aturan bisnis sebelum pengujian. Hasil aktual berisi pesan yang tampil dan nilai yang dibaca dari database.

## 2. Daftar skenario

| ID | Skenario | Peran | Status | Bukti |
| --- | --- | --- | --- | --- |
| S01 | Login valid | Owner | Lulus | AppTest + Gambar S01 |
| S02 | Login salah sandi | Semua | Lulus | AppTest |
| S03 | Ganti sandi sendiri | Owner | Lulus | `test_app.py` |
| S04 | Akses peran Owner | Owner | Lulus | AppTest + Gambar S04 |
| S05 | Akses peran Manager | Manager | Lulus | AppTest + Gambar S05 |
| S06 | Akses peran Kasir | Kasir | Lulus | AppTest + Gambar S06 |
| S07 | Kasir membuka master pelanggan | Kasir | Lulus | `test_hak_akses.py` |
| S08 | Manager mencatat nota | Manager | Lulus | `test_hak_akses.py` |
| S09 | Penolakan sisi server | Peran tidak berwenang | Lulus | `test_hak_akses.py` |
| S10 | Catat transaksi | Kasir | Lulus | `database.simpan_transaksi` |
| S11 | Validasi input | Manager + Kasir | Lulus | AppTest + database |
| S12 | Pembatalan nota + alasan | Manager | Lulus | AppTest + query audit |
| S13 | Filter periode kosong | Owner | Lulus | `test_laporan.py` |
| S14 | Kesesuaian angka kartu vs rincian | Owner | Lulus | `test_laporan.py` |
| S15 | Instalasi bersih folder baru | — | Lulus | Uji folder baru |
| S16 | Pemeriksaan URL live | Semua | Lulus | Pemeriksaan live + Gambar S01 |
| S17 | Suite pytest | — | Lulus | Keluaran pytest |
| S18 | Hapus pelanggan ber-nota | Manager | Lulus | Query database |

Cakupan wajib: login benar/salah (S01, S02), ganti sandi (S03), akses tiap peran (S04–S06), penolakan sisi server (S07–S09), pencatatan dan pembatalan dengan alasan (S10, S12), validasi input (S11), filter periode dan konsistensi KPI (S13, S14), instalasi bersih (S15), URL live (S16), pytest (S17), dan integritas foreign key (S18).

## 3. Rincian skenario

### S01 Login valid

| Bagian | Isi |
| --- | --- |
| Peran | Owner |
| Kondisi awal | Halaman login tampil; akun `admin` aktif. |
| Langkah | Buka aplikasi, isi username dan password, klik **Masuk**. |
| Input | `admin` / `admin123` |
| Hasil diharapkan | Masuk ke Beranda Owner; sidebar menampilkan nama dan peran. |
| Hasil aktual | `user=admin`, `role=owner`; menu Beranda, Laporan, Jejak Audit, Panduan Akses; 0 exception. |
| Status | **Lulus** |

![Gambar S01](screenshot/uji/S01-login-valid.jpg)

*Gambar S01. Halaman login dan akun demo.*

### S02 Login salah sandi

| Bagian | Isi |
| --- | --- |
| Peran | Semua peran |
| Kondisi awal | Halaman login tampil; belum ada sesi. |
| Langkah | Isi username benar dan sandi salah, klik **Masuk**. |
| Input | `admin` / `sandi-salah` |
| Hasil diharapkan | Ditolak dengan pesan umum; tidak ada sesi dibuat. |
| Hasil aktual | Pesan **"Username atau password salah."**; `session_state.user` kosong. |
| Status | **Lulus** |

Bukti: AppTest login sandi salah.

### S03 Ganti sandi sendiri

| Bagian | Isi |
| --- | --- |
| Peran | Owner (berlaku untuk semua peran) |
| Kondisi awal | Sudah masuk sebagai `admin`. |
| Langkah | Buka **Ubah password**, isi sandi lama dan sandi baru dua kali, simpan; login ulang. |
| Input | Lama `admin123`, baru `SandiBaru123` |
| Hasil diharapkan | Sandi baru berlaku; sandi lama ditolak; yang tersimpan hanya hash. |
| Hasil aktual | `ubah_password()` mengembalikan `True`; login dengan sandi baru berhasil; sandi lama ditolak. |
| Status | **Lulus** |

Bukti: `database.ubah_password` + `cek_login`; `test_app.py::test_ubah_password`.

### S04 Akses peran Owner

| Bagian | Isi |
| --- | --- |
| Peran | Owner |
| Kondisi awal | Login `admin`. |
| Langkah | Buka seluruh menu sidebar. |
| Input | `admin` / `admin123` |
| Hasil diharapkan | Hanya 4 menu Owner; tidak ada menu operasional. |
| Hasil aktual | Beranda, Laporan, Jejak Audit, Panduan Akses; 0 exception. |
| Status | **Lulus** |

![Gambar S04](screenshot/uji/S04-owner-menu.jpg)

*Gambar S04. Beranda Owner dengan menu 4 peran baca-saja.*

### S05 Akses peran Manager

| Bagian | Isi |
| --- | --- |
| Peran | Manager |
| Kondisi awal | Login `manager`. |
| Langkah | Buka seluruh menu sidebar. |
| Input | `manager` / `Manajerksr0` |
| Hasil diharapkan | Hanya 3 menu Manager; tidak ada menu transaksi atau laporan Owner. |
| Hasil aktual | Data Pelanggan, Kategori & Layanan, Kelola Akun; 0 exception. |
| Status | **Lulus** |

![Gambar S05](screenshot/uji/S05-manager-menu.jpg)

*Gambar S05. Data Pelanggan pada area Manager.*

### S06 Akses peran Kasir

| Bagian | Isi |
| --- | --- |
| Peran | Kasir |
| Kondisi awal | Login `deyra`. |
| Langkah | Buka seluruh menu sidebar. |
| Input | `deyra` / `Deyraksr1` |
| Hasil diharapkan | Hanya menu Kasir; tidak ada master data, laporan, atau audit. |
| Hasil aktual | Menu Kasir; 0 exception. |
| Status | **Lulus** |

![Gambar S06](screenshot/uji/S06-kasir-menu.jpg)

*Gambar S06. Dasbor Kasir.*

### S07 Kasir membuka master pelanggan

| Bagian | Isi |
| --- | --- |
| Peran | Kasir |
| Kondisi awal | Login kasir; data pelanggan tersedia. |
| Langkah | Panggil halaman Data Pelanggan langsung tanpa lewat menu. |
| Input | `deyra` / `Deyraksr1` |
| Hasil diharapkan | Ditolak; data pelanggan tidak berubah. |
| Hasil aktual | Pesan **"Akses ditolak"**; jumlah pelanggan dan nota tetap. |
| Status | **Lulus** |

Bukti: `tests/test_hak_akses.py`.

### S08 Manager mencatat nota

| Bagian | Isi |
| --- | --- |
| Peran | Manager |
| Kondisi awal | Login manager; data pelanggan dan layanan tersedia. |
| Langkah | Panggil halaman Kasir langsung tanpa lewat menu. |
| Input | `manager` / `Manajerksr0` |
| Hasil diharapkan | Ditolak; tidak ada nota baru. |
| Hasil aktual | Pesan **"Akses ditolak"**; jumlah nota tetap. |
| Status | **Lulus** |

Bukti: `tests/test_hak_akses.py`.

### S09 Penolakan sisi server (bukan hanya menu)

| Bagian | Isi |
| --- | --- |
| Peran | Peran tidak berwenang |
| Kondisi awal | Sesi peran tanpa izin. |
| Langkah | Manipulasi pemanggilan fungsi halaman. |
| Input | Pemanggilan halaman lintas peran |
| Hasil diharapkan | Guard `butuh()` menolak sebelum halaman dirender. |
| Hasil aktual | Pesan tampil; tidak ada query tulis; data identik sebelum/sesudah. |
| Status | **Lulus** |

Bukti: guard `butuh()` diuji `tests/test_hak_akses.py`.

### S10 Catat transaksi

| Bagian | Isi |
| --- | --- |
| Peran | Kasir |
| Kondisi awal | Login kasir; pelanggan dan layanan aktif tersedia. |
| Langkah | Pilih layanan, isi berat 2, simpan nota. |
| Input | Layanan tarif Rp16.000/kg, berat 2 |
| Hasil diharapkan | Nota tersimpan; total dihitung otomatis. |
| Hasil aktual | `NOTA-BUKTI-001`, 1 baris, total Rp32.000, jumlah nota 4 → 5. |
| Status | **Lulus** |

Bukti: `database.simpan_transaksi`.

### S11 Validasi input

| Bagian | Isi |
| --- | --- |
| Peran | Manager + Kasir |
| Kondisi awal | Form pelanggan dan form Kasir terbuka. |
| Langkah | Isi nomor HP `12ab`; isi berat `0`; simpan. |
| Input | HP `12ab`, berat `0` |
| Hasil diharapkan | Keduanya ditolak dengan pesan yang jelas. |
| Hasil aktual | HP ditolak UI (**"Nomor HP harus berupa angka dan terdiri dari 10 sampai 14 digit."**); berat 0 ditolak database. |
| Status | **Lulus** |

Bukti: AppTest form pelanggan; `database` menolak berat 0.

### S12 Pembatalan nota + alasan

| Bagian | Isi |
| --- | --- |
| Peran | Manager |
| Kondisi awal | Login manager; nota aktif tersedia. |
| Langkah | Riwayat Transaksi → pilih nota → centang konfirmasi → isi alasan → **Batalkan Nota**. |
| Input | Alasan "Salah input berat" |
| Hasil diharapkan | Nota hilang; `audit_log` aksi `BATAL` memuat alasan. |
| Hasil aktual | Nota hilang; `audit_log` `BATAL=1`; kolom `detail` memuat alasan. |
| Status | **Lulus** |

Bukti: AppTest Manager membatalkan nota + query `audit_log`.

### S13 Filter periode kosong

| Bagian | Isi |
| --- | --- |
| Peran | Owner |
| Kondisi awal | Tidak ada nota pada rentang yang dipilih. |
| Langkah | Pilih rentang 1–2 Januari 2020. |
| Input | `2020-01-01` s.d. `2020-01-02` |
| Hasil diharapkan | Kartu nol, tanpa error. |
| Hasil aktual | Omzet 0, nota 0, qty 0, rata-rata 0. |
| Status | **Lulus** |

Bukti: `database.omzet_rentang(2020-01-01, 2020-01-02) = 0`; `tests/test_laporan.py`.

### S14 Kesesuaian angka kartu vs rincian

| Bagian | Isi |
| --- | --- |
| Peran | Owner |
| Kondisi awal | Data contoh 4 nota. |
| Langkah | Bandingkan kartu omzet semua data dengan jumlah laporan per layanan. |
| Input | Preset **Semua Data** |
| Hasil diharapkan | Angka sama. |
| Hasil aktual | Kartu Rp117.000 = rincian Rp117.000; 4 nota. |
| Status | **Lulus** |

Bukti: `tests/test_laporan.py`.

### S15 Instalasi bersih folder baru

| Bagian | Isi |
| --- | --- |
| Peran | — |
| Kondisi awal | Folder kosong tanpa `laundry.db`. |
| Langkah | Salin `app.py`, `database.py`, `keamanan.py`, dan `laporan.py`, lalu jalankan `inisialisasi()`. |
| Input | Folder baru |
| Hasil diharapkan | DB otomatis dibuat; data awal lengkap. |
| Hasil aktual | 4 nota, 5 pelanggan, 15 layanan, omzet Rp117.000; file DB ada. |
| Status | **Lulus** |

Bukti: uji folder baru tanpa DB.

### S16 Pemeriksaan URL live

| Bagian | Isi |
| --- | --- |
| Peran | Semua |
| Kondisi awal | Aplikasi ter-deploy di Streamlit Community Cloud. |
| Langkah | Buka URL, cek login, akun demo, dan login tiga peran. |
| Input | `https://ultralaundryy.streamlit.app/` |
| Hasil diharapkan | Halaman tampil; tidak ada exception. |
| Hasil aktual | Login tampil; 6 akun demo tampil; Owner, Manager, dan Kasir dapat masuk. |
| Status | **Lulus** |

Bukti: pemeriksaan live 13 Desember 2026; Gambar S01.

### S17 Suite pytest

| Bagian | Isi |
| --- | --- |
| Peran | — |
| Kondisi awal | Repositori lengkap; dependensi terpasang. |
| Langkah | Jalankan `python -m pytest -q`. |
| Input | — |
| Hasil diharapkan | Seluruh test lulus. |
| Hasil aktual | 162 passed, 2 xfailed, 1 warning; 136,88 detik (run dokumen). |
| Status | **Lulus** |

Bukti: keluaran pytest di bagian 4.

### S18 Hapus pelanggan ber-nota

| Bagian | Isi |
| --- | --- |
| Peran | Manager |
| Kondisi awal | Pelanggan memiliki nota. |
| Langkah | Hapus pelanggan tersebut. |
| Input | ID pelanggan ber-nota |
| Hasil diharapkan | Ditolak oleh foreign key `RESTRICT`. |
| Hasil aktual | `IntegrityError`; pelanggan tetap ada. |
| Status | **Lulus** |

Bukti: `database.hapus_pelanggan` untuk pelanggan ber-nota.

## 4. Bukti pytest

Perintah:

```bash
python -m pytest -q
```

Keluaran ringkas:

```text
162 passed, 2 xfailed, 1 warning in 136.88s (0:02:16)
```

Cakupan: autentikasi dan hash sandi, CRUD pelanggan/kategori/layanan, transaksi dan detail, pembatalan, audit, laporan per periode, konsistensi ringkasan, matriks `IZIN`, menu per peran, `butuh()`, penolakan lintas peran, serta sidebar nyata lewat AppTest.

> Verifikasi akhir 13 Desember 2026 juga menghasilkan **162 passed, 2 xfailed** dalam 155,76 detik. Setelah modul `keamanan.py` dan `laporan.py` dipisahkan, uji ulang 14 Desember 2026 tetap menghasilkan **162 passed, 2 xfailed** dalam 258,62 detik. Selisih waktu berasal dari kondisi mesin, bukan perbedaan hasil.

## 5. Bukti tampilan

![Halaman login](screenshot/uji/S01-login-valid.jpg)

*Halaman login dan akun demo.*

![Dasbor Kasir](screenshot/uji/S06-kasir-menu.jpg)

*Dasbor Kasir (peran kasir).*

## 6. Catatan dan batasan yang dicatat jujur

- **Celah yang diketahui.** `halaman_panduan_akses()` belum memanggil `butuh('dasbor_owner')`; halaman ini hanya dijaga menu dan dispatch `main()`. Isinya teks statis sehingga dampaknya rendah. Dua test menandainya `xfail(strict=True)` agar celah terlihat dan otomatis menjadi peringatan bila kelak diperbaiki.
- **Batas lapisan RBAC.** Pemeriksaan peran berada di `keamanan.py` dan dipanggil oleh setiap halaman `app.py` (server Streamlit). `database.py` adalah lapisan data yang tidak memeriksa peran; fungsi database bukan jalur akses pengguna dan tidak diekspos sebagai API publik.
- **Database demo lama.** `laundry.db` yang ter-commit berasal dari versi skema lebih awal: beberapa CHECK baru dan `transaksi.id_user NOT NULL` baru berlaku pada database yang dibuat ulang. `inisialisasi()` mengisi NULL dengan akun owner sehingga data lama tetap aman.
- **Streamlit Cloud.** File SQLite dapat kembali ke versi repositori saat aplikasi di-reboot. Untuk demo, data yang baru dimasukkan lewat UI bisa hilang setelah reboot; ini batasan platform, bukan bug aplikasi.
- **Peringatan pytest.** Satu peringatan berasal dari pandas di dalam Streamlit (`DataFrame.reset_index(inplace=True)`), bukan dari kode proyek.
- **Angka simulasi.** Angka KPI di docs/02 berasal dari salinan database simulasi, bukan dari database demo yang ter-commit. Database demo berisi 6 nota bertanggal 12–19 Oktober 2026; preset **30 Hari** pada Beranda menampilkan Rp0 karena hari uji 13 Desember 2026. Klik **Semua Data** untuk melihat seluruh nota.