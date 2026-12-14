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

Dasbor yang baik tidak berhenti pada "berapa". Setiap kartu harus menjawab siapa pembacanya, apa yang diukur, periode apa yang dibandingkan, dan tindakan apa yang menyusul. Karena itu Beranda dan Laporan memakai definisi angka yang sama: omzet = Σ(berat × harga_satuan) dari `detail_transaksi`, tanpa kolom total tersimpan.

## 5. KPI periode versus KPI kondisi saat ini

Angka di bawah berasal dari salinan `laundry.db` yang diisi `seed_simulasi.py --hari 120 --pelanggan 12` (simulasi berakhir 13 Desember 2026). Ini **data simulasi**, bukan data usaha nyata, dan dipakai agar dosen dapat mereproduksi angka yang sama.

| KPI | Definisi | Periode 30 hari (14 Nov–13 Des 2026) | Kondisi saat ini (semua data 17 Agu–13 Des 2026) | Satuan |
| --- | --- | ---: | ---: | --- |
| Total omzet | Σ(berat × harga_satuan) baris nota | Rp1.872.000 | Rp4.050.000 | Rupiah |
| Jumlah nota | COUNT(DISTINCT id_transaksi) | 41 | 92 | nota |
| Total qty dicuci | Σ berat baris nota | 197 | 442 | kg/pcs |
| Rata-rata per nota | omzet ÷ jumlah nota | Rp45.659 | Rp44.022 | Rupiah |
| Omzet hari ini | omzet bertanggal 13 Des 2026 | Rp165.500 | Rp165.500 | Rupiah |
| Nota hari ini | nota bertanggal 13 Des 2026 | 3 | 3 | nota |
| Pelanggan terdaftar | COUNT(pelanggan) | 19 | 19 | pelanggan |
| Layanan aktif | layanan dengan `aktif = 1` | 15 | 15 | layanan |
| Kategori | COUNT(kategori) | 5 | 5 | kategori |

## 6. Definisi pembanding setara

- **Panjang periode sama.** 30 hari dibandingkan dengan 30 hari sebelumnya (15 Okt–13 Nov 2026), bukan dengan bulan berjalan yang baru 13 hari.
- **Batas inklusif dan tidak tumpang tindih.** 14 Nov–13 Des dan 15 Okt–13 Nov; tidak ada tanggal yang dihitung dua kali.
- **Definisi metrik sama.** Omzet selalu Σ(berat × harga_satuan); nota yang dibatalkan sudah dihapus sehingga tidak ikut terhitung pada kedua periode.
- **Populasi sama.** Semua kategori, layanan, dan pelanggan ikut dihitung; tidak ada filter kategori yang hanya diterapkan pada salah satu periode.
- **Bukan perbandingan data sintetis dengan data nyata.** Kedua periode berasal dari dataset simulasi yang sama.

| Pembanding 30 hari | Omzet | Nota | Qty | Rata-rata/nota |
| --- | ---: | ---: | ---: | ---: |
| 15 Okt–13 Nov 2026 | Rp663.000 | 17 | 74 | Rp39.000 |
| 14 Nov–13 Des 2026 | Rp1.872.000 | 41 | 197 | Rp45.659 |
| Perubahan | +Rp1.209.000 (+182%) | +24 (+141%) | +123 (+166%) | +Rp6.659 (+17%) |

## 7. Contoh keputusan dan tindak lanjut dari angka simulasi

| No | Temuan angka | Interpretasi | Keputusan / tindak lanjut | Penanggung jawab |
| --- | --- | --- | --- | --- |
| 1 | Omzet 30 hari Rp1.872.000 vs Rp663.000 periode sebelumnya (+182%). | Permintaan naik kuat, bukan fluktuasi kecil. | Tambah stok deterjen/pewangi dan jadwalkan satu staf tambahan pada akhir pekan; evaluasi ulang setelah 30 hari. | Owner + Manager |
| 2 | Boneka Rp466.000 (14 nota) dan Sprei Rp409.000 (17 nota) = 46,7% omzet 30 hari. | Dua kategori ini menopang hampir separuh omzet. | Prioritaskan slot Express untuk Boneka/Sprei, siapkan kemasan khusus, dan buat paket bundling Boneka + Sprei. | Manager |
| 3 | Cuci Sprei Express Rp275.000 dari 10 nota menjadi layanan tertinggi. | Layanan cepat diminati dan memberi nilai per nota tinggi. | Jaga kapasitas mesin Express; tawarkan upsell dari Reguler ke Express saat pelanggan menyerahkan cucian. | Kasir |
| 4 | Rata-rata per nota naik Rp39.000 → Rp45.659 (+17%). | Nilai transaksi membaik, bukan hanya jumlah nota. | Targetkan rata-rata Rp50.000 bulan depan; dorong minimal 2 jenis cucian per nota. | Owner |
| 5 | Karpet Rp292.000 dari 18 nota (rata-rata Rp16.222/nota, terendah). | Sering dicuci tetapi nilai per nota kecil. | Tinjau tarif Karpet dan buat promo minimal berat; fokuskan promosi pada kategori bernilai lebih tinggi. | Manager |
| 6 | Pelanggan teratas [SIM] Pelanggan 08: Rp656.000 dari 25 nota. | Ada pelanggan loyal berulang. | Buat program loyalitas sederhana (mis. potongan setelah 10 nota) dan catat preferensi layanannya. | Manager |

## 8. Catatan kejujuran data

Angka pada dokumen ini dihasilkan dari **salinan database simulasi**, bukan dari database demo yang ter-commit. Database demo berisi 6 nota contoh bertanggal 12–19 Oktober 2026 senilai Rp167.500; database kosong yang baru diinisialisasi berisi 4 nota senilai Rp117.000. Untuk mereproduksi angka simulasi: `python seed_simulasi.py --dry-run` lalu `python seed_simulasi.py`. Skrip bersifat idempoten (kode `SIM-YYYYMMDD-NNN`), sehingga dijalankan berulang tidak membuat duplikat.