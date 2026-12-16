# Ultra Laundry — Sistem Administrasi Transaksi

**URL aplikasi live:** https://ultralaundryy.streamlit.app/  
**Repositori:** https://github.com/haikalnptpl-png/Ultralaundryy  
**Riwayat commit:** [Lihat commit di branch `main`](https://github.com/haikalnptpl-png/Ultralaundryy/commits/main)

**Laporan kelompok (PDF):** [Kelompok 1 — Ultra Laundry](Kelompok%201_Ultra%20Laundry..pdf)

**Dokumen PDF:** [01 ERD & kamus data](docs/01_erd_dan_kamus_data.pdf) · [02 Matriks akses & dasbor](docs/02_matrik_akses_dan_analisis_dasbor.pdf) · [03 Hasil pengujian](docs/03_hasil_pengujian.pdf) · [04 Panduan pengguna](docs/04_panduan_pengguna.pdf)

Aplikasi web untuk mencatat operasional laundry: data pelanggan, kategori & layanan beserta tarif, transaksi kasir lengkap dengan nota, login multiuser berbasis peran, jejak audit, dan laporan berbasis periode. Masalah bisnis yang diselesaikan:

- Pencatatan masih berumpun di buku nota dan spreadsheet lepas, sehingga data sulit dipilah per kategori dan rawan salah hitung saat antrean ramai.
- Koreksi transaksi tidak meninggalkan jejak siapa yang mengubah, kapan, dan mengapa.
- Pemilik tidak punya ringkasan pendapatan per periode dan per layanan untuk memutuskan jadwal staf, stok bahan, dan prioritas layanan.

Sistem menggantinya dengan basis data relasional: pelanggan ditulis sekali, kategori & layanan menjadi pilihan baku bertarif, tarif disalin ke baris nota saat transaksi (kenaikan harga tidak mengubah nota lama), total dihitung otomatis, dan setiap aksi pengguna tercatat di `audit_log`.

Data di aplikasi demo dan dokumen ini adalah data simulasi (fiktif).

## Anggota kelompok

| Nama | NIM | Peran dalam tim |
| --- | --- | --- |
| Deyra Taftiar M. B | 4.52.24.3.06 | Ketua; analisis kebutuhan bisnis, koordinasi, laporan & presentasi |
| Haikal Ronaldo Napitupulu | 4.52.24.3.11 | Pengembang aplikasi: antarmuka Streamlit, RBAC, integrasi, deployment |
| Latifa Nafiah Putri | 4.52.24.3.14 | Basis data & backend: skema, query laporan, migrasi, seed simulasi |
| Revalia Apria Sisviyanti | 4.52.24.3.23 | Pengujian & mutu: pytest, uji black-box, tangkapan layar, panduan pengguna |

**Mata kuliah:** Pemograman Bisnis & Perancangan Sistem Administrasi  
**Dosen pengampu:** Dwi Budi Santoso, S.Kom., M.Kom  
**Institusi:** Politeknik Negeri Semarang

## Tiga peran pengguna dan akun demo

| Pola peran UAS | Peran di aplikasi | Tanggung jawab bisnis | Menu |
| --- | --- | --- | --- |
| Operasional/Pencatat | Kasir (`kasir`) | Mencatat transaksi harian: memilih/mendaftarkan pelanggan, menambah cucian, menyimpan nota, mencetak/mengunduh nota dan riwayat miliknya. | Kasir |
| Pengawas/Korektor | Manager (`manager`) | Menjaga master data pelanggan, kategori, layanan/harga, menetapkan akun, dan membatalkan/mengoreksi nota beserta alasannya. | Data Pelanggan, Kategori & Layanan, Kelola Akun |
| Pengambil Keputusan | Owner (`owner`) | Membaca Beranda, Laporan, Jejak Audit, dan Panduan Akses untuk menilai kinerja usaha. Baca-saja untuk data bisnis. | Beranda, Laporan, Jejak Audit, Panduan Akses |

| Peran | Username | Sandi |
| --- | --- | --- |
| Owner | `admin` | `admin123` |
| Manager | `manager` | `Manajerksr0` |
| Kasir | `deyra` | `Deyraksr1` |
| Kasir | `haikal` | `Haikalksr2` |
| Kasir | `latifa` | `Latifaksr3` |
| Kasir | `reva` | `Revaksr4` |

> Khusus demo/tugas — segera ganti sandi sebelum aplikasi dipakai sungguhan. Tidak ada pendaftaran akun publik: akun baru hanya dibuat Manager lewat menu **Kelola Akun**.

Pemeriksaan hak akses dilakukan di fungsi backend (`butuh()`), bukan hanya dengan menyembunyikan menu. Rincian matriks ada di [docs/02_matrik_akses_dan_analisis_dasbor.md](docs/02_matrik_akses_dan_analisis_dasbor.md).

## Dokumen

| Dokumen | Markdown | PDF |
| --- | --- | --- |
| 01 ERD dan kamus data | [docs/01_erd_dan_kamus_data.md](docs/01_erd_dan_kamus_data.md) | [docs/01_erd_dan_kamus_data.pdf](docs/01_erd_dan_kamus_data.pdf) |
| 02 Rancangan akses dan analisis dasbor | [docs/02_matrik_akses_dan_analisis_dasbor.md](docs/02_matrik_akses_dan_analisis_dasbor.md) | [docs/02_matrik_akses_dan_analisis_dasbor.pdf](docs/02_matrik_akses_dan_analisis_dasbor.pdf) |
| 03 Hasil pengujian | [docs/03_hasil_pengujian.md](docs/03_hasil_pengujian.md) | [docs/03_hasil_pengujian.pdf](docs/03_hasil_pengujian.pdf) |
| 04 Panduan pengguna | [docs/04_panduan_pengguna.md](docs/04_panduan_pengguna.md) | [docs/04_panduan_pengguna.pdf](docs/04_panduan_pengguna.pdf) |

## ERD

![ERD Ultra Laundry](docs/erd/erd-ultra-laundry.png)

Satu ERD untuk seluruh sistem, disusun dari `SKEMA` di `database.py` dan diverifikasi terhadap `laundry.db`: **7 tabel, 7 foreign key, tanpa relasi tambahan**. Sumber gambar: [`docs/erd/erd-ultra-laundry.png`](docs/erd/erd-ultra-laundry.png); berkas draw.io: [`docs/erd/erd-ultra-laundry.drawio`](docs/erd/erd-ultra-laundry.drawio). Kamus data lengkap ada di [docs/01_erd_dan_kamus_data.md](docs/01_erd_dan_kamus_data.md).

| Induk | Anak | Foreign key | Kardinalitas | ON DELETE |
| --- | --- | --- | --- | --- |
| `kategori` | `layanan` | `layanan.id_kategori` | 1 : 0..N | RESTRICT |
| `layanan` | `detail_transaksi` | `detail_transaksi.id_layanan` | 1 : 0..N | RESTRICT |
| `pelanggan` | `transaksi` | `transaksi.id_pelanggan` | 1 : 0..N | RESTRICT |
| `user` | `transaksi` | `transaksi.id_user` | 1 : 0..N | RESTRICT |
| `transaksi` | `detail_transaksi` | `detail_transaksi.id_transaksi` | 1 : 0..N* | CASCADE |
| `user` | `audit_log` | `audit_log.id_user` | 1 : 0..N (opsional) | SET NULL |

\* Aplikasi menolak nota tanpa baris, sehingga secara operasional `transaksi → detail_transaksi` adalah 1 : 1..N.

## Struktur folder

```text
Kelompok 1_Ultra Laundry..pdf  Laporan utama UAS kelompok
app.py                    Tampilan Streamlit, halaman per peran, dan dispatch
keamanan.py               Hash sandi PBKDF2, matriks IZIN, menu, dan penjaga butuh()
laporan.py                Query KPI, omzet, dan laporan per periode
database.py               Skema SQLite, CRUD, transaksi, akun, dan audit
seed_simulasi.py          Pengisi data simulasi multi-periode (idempoten)
test_app.py               Pengujian lapisan data (26 tes)
tests/                    Pengujian RBAC, laporan, dan seed (120 + 25 + 3 tes)
jalankan.bat              Launcher Windows untuk demo lokal
requirements.txt          Paket aplikasi + pytest
laundry.db                Database demo yang ter-commit
.streamlit/               Konfigurasi tema Streamlit
.vscode/                  Konfigurasi demo lokal (launch, task, settings)
assets/                   Logo aplikasi
docs/                     Dokumen 01–04 (Markdown + PDF)
docs/erd/                 ERD PNG dan sumber draw.io
docs/screenshot/panduan/  Tangkapan layar panduan pengguna
docs/screenshot/uji/      Tangkapan layar bukti pengujian
arsip/                    Berkas pengembangan & tangkapan layar lama (tidak dipakai)
```

Berkas pengembangan lama (`migrasi_skema.py`, `patch_*.py`, `tes_input_baru.py`, `ultralaundry.html`), catatan awal (`AGENTS.md`), dan tangkapan layar versi lama tidak dipakai runtime; semuanya disimpan di `arsip/` agar root repo tetap berisi berkas inti aplikasi.

## Menjalankan di komputer sendiri

Kebutuhan: **Python 3.12** dan **Streamlit 1.66.1** (dipasang lewat `requirements.txt`). Perintah di bawah untuk PowerShell di Windows; jalankan dari folder yang memuat `app.py`.

### 1. Buat lingkungan dan pasang paket

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Bila kebijakan eksekusi memblokir:
# Set-ExecutionPolicy -Scope Process Bypass

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Alternatif cepat: klik dua kali `jalankan.bat`. Launcher memakai `.venv` bila ada, lalu memakai Python sistem dan memasang `requirements.txt` otomatis bila Streamlit belum tersedia.

### 2. Jalankan pengujian otomatis

```powershell
python -m pytest -q
```

Tes memakai database sementara, sehingga `laundry.db` tidak tersentuh.

### 3. Mulai dari database baru

Jika `laundry.db` belum ada, aplikasi membuat skema, akun, kategori/layanan, dan data contoh awal (5 pelanggan dan 4 nota). Pelanggan/nota `[SIM]` dan pelanggan tes tidak dibuat otomatis. Beranda menghitung ulang KPI dari data aktif setiap kali halaman dimuat.

```powershell
Remove-Item laundry.db -ErrorAction SilentlyContinue
python -m streamlit run app.py
```

### 4. Isi data simulasi multi-periode

Hentikan aplikasi bila sedang berjalan.

```powershell
# Pratinjau rencana tanpa mengubah database
python seed_simulasi.py --dry-run

# Isi 120 hari terakhir (14 hari terakhir selalu padat)
python seed_simulasi.py

# Periode dan jumlah pelanggan lain
python seed_simulasi.py --hari 180 --pelanggan 12

# Hapus data simulasi dan pelanggan tes tanpa nota
python seed_simulasi.py --hapus

# Coba tanpa menyentuh database demo
python seed_simulasi.py --db salinan_laundry.db
```

- Kode nota simulasi berformat `SIM-YYYYMMDD-NNN`, sehingga eksekusi ulang **melewati nota yang sudah ada** dan tidak membuat duplikat.
- Pelanggan simulasi ditandai `[SIM]` dengan nomor HP khusus `0899...`.
- Beberapa nota simulasi ditandai batal melalui fungsi pembatalan normal sehingga status, alasan, waktu, pelaku, dan audit tercatat.
- `--hapus` menghapus nota `SIM-`, audit terkait, pelanggan `[SIM]`, dan `TES-Pelanggan Baru` jika tidak memiliki nota. Nota dan pelanggan lain tetap dipertahankan; pelanggan bertanda SIM yang memiliki nota non-SIM tidak dihapus.
- Nota aktif dibuat langsung sebagai data uji; nota simulasi yang dibatalkan memakai transaksi Manager agar jalur audit tetap konsisten.

### 5. Jalankan aplikasi

```powershell
python -m streamlit run app.py
```

Aplikasi terbuka di **http://localhost:8501**.

## Aplikasi live

Aplikasi di-deploy ke Streamlit Community Cloud dari repositori ini dengan berkas utama `app.py`. Database demo `laundry.db` ikut ter-commit agar penguji dapat langsung masuk tanpa menyiapkan data.

- `laundry.db` berisi 6 nota non-SIM bertanggal 12–19 Oktober 2026 dan 6 pelanggan; nota simulasi `SIM-` serta `TES-Pelanggan Baru` sudah dibersihkan. Jika file database tidak tersedia saat aplikasi mulai, hanya data awal standar yang dibuat—seed multi-periode tetap pilihan manual.
- Grafik, kartu KPI periode, dan ekspor laporan hanya menghitung nota aktif. Kartu kondisi sekarang tidak mengikuti filter tanggal; pembanding periode ditampilkan dengan rentang setara dan persentase tidak dihitung jika omzet pembanding nol.
- Kartu kondisi sekarang (jumlah pelanggan/layanan) dan KPI periode dihitung langsung dari basis data; setelah data berubah dan halaman dimuat ulang, Beranda mengikuti jumlah terbaru. Streamlit Cloud tidak menyimpan perubahan berkas secara permanen: setelah aplikasi di-reboot atau tidur, `laundry.db` dapat kembali ke versi repositori.
- Bila halaman demo menampilkan error setelah pembaruan, buka **Manage app → Reboot app** di dashboard Streamlit Cloud agar kode dan DB terbaru ikut ter-deploy.

## Sumber dan Alat Bantu

**Sumber rujukan:**

- Materi kuliah Pemograman Bisnis & Perancangan Sistem Administrasi (Modul 1–7) dan arahan dosen pengampu.
- Deskripsi proses bisnis dan data contoh Ultra Laundry dari laporan kelompok; bukan data pelanggan nyata.
- Dokumentasi resmi Python 3, Streamlit, SQLite, pandas, Pillow, dan pytest.

**Alat bantu:**

- **Streamlit** untuk antarmuka, **SQLite** untuk basis data, **pandas** untuk tabel, **Pillow** untuk memproses gambar.
- **pytest** dan `streamlit.testing.v1.AppTest` untuk pengujian otomatis.
- **ReportLab** dan **pypdf** dipakai di luar runtime untuk membuat dan memeriksa berkas PDF di `docs/`; keduanya **tidak** termasuk `requirements.txt` aplikasi.
- **Alat bantu AI (OpenCode dan GitHub Copilot)** digunakan untuk membantu draf dokumentasi, penelusuran konsistensi skema, dan pengujian. Seluruh perubahan dan angka yang dilaporkan tetap diverifikasi dengan kode, tes, dan query SQLite; data yang dipakai adalah simulasi.
