# 02 Rancangan Akses dan Analisis Dasbor: Ultra Laundry

Dokumen ini menjelaskan tiga peran pengguna, matriks hak akses beserta alasan bisnisnya, jawaban empat pertanyaan uji dasbor, KPI periode versus kondisi saat ini, definisi pembanding setara, dan contoh keputusan dari angka simulasi. Isi matriks identik dengan `MATRIKS_IZIN` pada `keamanan.py` (dipakai `app.py`) dan diuji otomatis oleh `tests/test_hak_akses.py`.

## 1. Tiga peran pengguna

| Pola peran UAS | Peran di aplikasi | Tanggung jawab bisnis | Akun demo |
| --- | --- | --- | --- |
| Operasional/Pencatat | Kasir (`kasir`) | Mencatat transaksi harian: memilih atau mendaftarkan pelanggan, menambah cucian, menyimpan nota, mencetak/mengunduh nota dan riwayat miliknya. | `deyra` |
| Pengawas/Korektor | Manager (`manager`) | Menjaga master data pelanggan, kategori, layanan/harga, menetapkan akun, dan membatalkan/mengoreksi nota beserta alasannya. | `manager` |
| Pengambil Keputusan | Owner (`owner`) | Membaca Beranda, Laporan, Jejak Audit, dan Panduan Akses untuk menilai kinerja usaha. Baca-saja untuk data bisnis. | `admin` |

Satu akun memegang satu peran, disimpan di kolom `user.role`. Tidak ada peran yang mewarisi izin peran lain. Satu-satunya izin bersama adalah login/logout dan mengganti kata sandi sendiri.

## 2. Matriks hak akses

| Tindakan | Owner | Manager | Kasir |
| --- | :---: | :---: | :---: |
| Menetapkan akun saat setup awal | Tidak | Boleh | Tidak |
| Melihat Beranda (ringkasan bisnis) | Boleh | Tidak | Tidak |
| Melihat Laporan | Boleh | Tidak | Tidak |
| Mengunduh Laporan | Boleh | Tidak | Tidak |
| Melihat Jejak Audit (log aktivitas) | Boleh | Tidak | Tidak |
| Mengelola Data Pelanggan | Tidak | Boleh | Tidak |
| Mengelola Kategori & Layanan | Tidak | Boleh | Tidak |
| Mengakses Dasbor Kasir | Tidak | Tidak | Boleh |
| Melakukan transaksi laundry (input pesanan & pembayaran) | Tidak | Tidak | Boleh |
| Mencetak / mengunduh nota transaksi | Tidak | Tidak | Boleh |
| Mengganti kata sandi sendiri | Boleh | Boleh | Boleh |
| Login dan keluar dari akun | Boleh | Boleh | Boleh |

**Boleh** berarti menu tampil dan aksi diizinkan. **Tidak** berarti menu disembunyikan sekaligus aksi ditolak oleh `butuh()` di sisi server Streamlit.

## 3. Alasan bisnis pemisahan tugas

Pembagian peran mengikuti tiga prinsip: **least privilege** (hanya izin yang perlu), **segregation of duties** (pembuat transaksi terpisah dari pengoreksi dan penilai), dan **akuntabilitas** (setiap aksi tercatat di `audit_log`).

| Peran | Wewenang | Alasan bisnis |
| --- | --- | --- |
| Owner | Beranda, Laporan, unduh laporan, Jejak Audit, Panduan Akses. Baca-saja. | Pemilik menilai kinerja usaha. Bila Owner juga boleh mencatat atau menghapus transaksi, angka yang ia nilai dapat ia ubah sendiri sehingga laporan kehilangan kredibilitas. Karena itu Owner tidak menyentuh data operasional. |
| Manager | Menetapkan akun, mengelola pelanggan, kategori & layanan/harga, membatalkan/mengoreksi nota, Kelola Akun. | Manager menjaga mutu master data dan menjadi pihak yang mengoreksi kesalahan kasir. Manager sengaja tidak mencatat nota baru agar tidak terjadi satu orang membuat sekaligus menghapus jejak transaksi yang sama. Pembatalan menyediakan kolom alasan dan seluruh aksinya tercatat di audit. |
| Kasir | Dasbor Kasir: pilih/daftarkan pelanggan, mencatat nota, mencetak dan mengunduh nota serta riwayat miliknya. | Kasir adalah satu-satunya titik sentuh transaksi harian. Kasir tidak boleh mengubah tarif, menghapus nota, atau membuka laporan agar tidak ada peluang manipulasi harga dan omzet. Kasir hanya melihat riwayat nota yang ia buat. |

**Mengapa satu lapis penjagaan tidak cukup.** Penjagaan berlapis: (1) menu disusun dari `IZIN` sehingga halaman terlarang tidak muncul; (2) setiap halaman dan aksi memanggil `butuh(tindakan)` di server, jadi mengetik URL atau memanipulasi session tidak cukup; (3) foreign key, `UNIQUE`, dan `CHECK` di SQLite menjaga integritas data; (4) `audit_log` mencatat login, pembuatan/pembatalan nota, perubahan data, dan perubahan akun.

## 4. Uji dasbor: empat pertanyaan (Siapa, Apa, Kapan, Lalu Apa)

| Pertanyaan | Jawaban pada Ultra Laundry | Bukti di aplikasi |
| --- | --- | --- |
| **Siapa** | Pengambil keputusan utama adalah **Owner** (pemilik usaha). Manager memakai laporan untuk mengendalikan master data; Kasir memakai ringkasan nota untuk pekerjaan harian. | Hanya Owner yang melihat Beranda, Laporan, dan Jejak Audit. |
| **Apa** | Tujuh kartu KPI: total omzet, jumlah nota, jumlah pelanggan, layanan aktif, total qty, rata-rata per nota, nota hari ini. Empat grafik: omzet per rentang, pendapatan per kategori, per layanan, tren 14 hari. Dua tabel: transaksi terbaru dan pelanggan teratas. | Beranda (Owner) dan Laporan (Owner) pada aplikasi live. |
| **Kapan** | Preset 7 hari, 30 hari, bulan ini, dan semua data, ditambah rentang tanggal kustom. Batas rentang inklusif di kedua ujung. Laporan memakai filter periode yang sama. | Tombol preset dan date input di Beranda/Laporan. |
| **Lalu apa** | Angka dipakai untuk keputusan operasional: jadwal staf, stok bahan, prioritas layanan, target omzet, dan program pelanggan. Contoh lengkap ada di bagian 7. | Bagian "Contoh keputusan" dokumen ini. |

Dasbor yang baik tidak berhenti pada "berapa". Setiap kartu harus menjawab siapa pembacanya, apa yang diukur, periode apa yang dibandingkan, dan tindakan apa yang menyusul. Karena itu Beranda dan Laporan memakai definisi angka yang sama: omzet = Σ(berat × harga_satuan) dari `detail_transaksi` untuk nota berstatus `aktif`, tanpa kolom total tersimpan.

Kartu **Periode Terpilih** (omzet, jumlah nota, qty, dan rata-rata per nota) berubah mengikuti filter tanggal. Kartu **Kondisi Saat Ini** seperti jumlah pelanggan dan layanan aktif tidak mengikuti filter tanggal. Pembanding otomatis memakai bulan sebelumnya untuk periode bulanan, serta rentang dengan jumlah hari yang sama untuk rentang kustom. Jika omzet periode pembanding nol, aplikasi menampilkan perubahan nominal dan tidak menghitung persentase.

## 5. KPI periode versus KPI kondisi saat ini

Angka di bawah berasal dari `laundry.db` setelah nota `[SIM]` dan pelanggan uji dibersihkan pada 14 Desember 2026. Data contoh yang tidak berlabel SIM tetap dipertahankan. Beranda membaca ulang database setiap pemuatan, jadi angka mengikuti transaksi yang tersisa atau ditambahkan.

| KPI | Definisi | Periode 30 hari (15 Nov–14 Des 2026) | Kondisi saat ini (semua data aktif 12–19 Okt 2026) | Satuan |
| --- | --- | ---: | ---: | --- |
| Total omzet | Σ(berat × harga_satuan) baris nota | Rp0 | Rp167.500 | Rupiah |
| Jumlah nota | COUNT(DISTINCT id_transaksi) | 0 | 6 | nota |
| Total qty dicuci | Σ berat baris nota | 0 | 21,5 | kg/pcs |
| Rata-rata per nota | omzet ÷ jumlah nota | Rp0 | Rp27.917 | Rupiah |
| Omzet hari ini | omzet bertanggal 14 Des 2026 | Rp0 | Rp0 | Rupiah |
| Nota hari ini | nota bertanggal 14 Des 2026 | 0 | 0 | nota |
| Pelanggan terdaftar | COUNT(pelanggan) | 6 | 6 | pelanggan |
| Layanan aktif | layanan dengan `aktif = 1` | 15 | 15 | layanan |
| Kategori | COUNT(kategori) | 5 | 5 | kategori |

## 6. Definisi pembanding setara

- **Panjang periode sama.** 15 Nov–14 Des dibandingkan dengan 30 hari sebelumnya (16 Okt–14 Nov 2026), bukan dengan bulan berjalan yang baru 14 hari.
- **Batas inklusif dan tidak tumpang tindih.** 16 Okt–14 Nov dibandingkan dengan 15 Nov–14 Des; tidak ada tanggal yang dihitung dua kali.
- **Definisi metrik sama.** Omzet selalu Σ(berat × harga_satuan) dari nota berstatus aktif; nota batal tidak dihitung.
- **Populasi sama.** Semua kategori, layanan, dan pelanggan ikut dihitung; tidak ada filter kategori yang hanya diterapkan pada salah satu periode.
- **Bukan perbandingan data sintetis dengan data nyata.** Periode bersumber dari database demo yang sama.
- **Pembanding bukan nol.** Periode terdahulu memiliki dua nota sehingga persentase penurunan dapat dihitung; periode terbaru belum memiliki nota.

| Pembanding 30 hari | Omzet | Nota | Qty | Rata-rata/nota |
| --- | ---: | ---: | ---: | ---: |
| 16 Okt–14 Nov 2026 | Rp50.500 | 2 | 5,5 | Rp25.250 |
| 15 Nov–14 Des 2026 | Rp0 | 0 | 0 | Rp0 |
| Perubahan | −Rp50.500 (−100%) | −2 (−100%) | −5,5 (−100%) | −Rp25.250 (−100%) |

## 7. Contoh keputusan dan tindak lanjut dari data tersisa

| No | Temuan angka | Interpretasi | Keputusan / tindak lanjut | Penanggung jawab |
| --- | --- | --- | --- | --- |
| 1 | Tidak ada nota 15 Nov–14 Des; dua nota Rp50.500 tercatat pada 16 Okt–14 Nov. | Data terakhir hanya sampai 19 Oktober; angka kosong bukan bukti permintaan usaha nol. | Catat transaksi terbaru dan pastikan tanggal nota benar sebelum menyimpulkan tren. | Owner + Kasir |
| 2 | Karpet Rp82.000 dari 2 nota (49% omzet seluruh nota yang tersisa). | Sampel hanya dua nota; belum cukup untuk mengubah tarif atau kapasitas. | Pantau kategori selama periode berikutnya sebelum mengubah harga atau jadwal. | Manager |
| 3 | Pakaian Rp45.500 dari 2 nota; Selimut Rp30.000 dari 1 nota. | Riwayat kategori masih terbatas setelah data simulasi dibersihkan. | Gunakan grafik kategori sebagai pemantauan, bukan target operasional sampai data aktual terkumpul. | Owner |
| 4 | Enam pelanggan terdaftar; lima memiliki riwayat nota, satu belum bertransaksi. | Pelanggan tanpa nota tetap tercatat, tetapi tidak muncul pada peringkat pelanggan. | Konfirmasi data pelanggan sebelum memasukkan transaksi pertama. | Manager |

## 8. Catatan kejujuran data

Angka pada tabel KPI berasal dari database demo setelah pembersihan. Seed multi-periode tetap tersedia secara manual (`python seed_simulasi.py`), tetapi tidak dijalankan otomatis saat aplikasi baru dimulai. Untuk membersihkan kembali data seed dan pelanggan tes tanpa nota, jalankan `python seed_simulasi.py --hapus`; nota non-SIM dipertahankan.
