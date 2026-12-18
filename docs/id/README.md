# SO-ARM103 · Unseen Hand — Lengan robot untuk teleoperasi

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · **Bahasa Indonesia** · [日本語](../ja/README.md)

> **[v0.2.1 · L10 / F10](../../print/v0.2.1/README.md)**　Rusuk tengah pada kedua dudukan putar kini menyatu dengan palang bawah. Ganti proyek 01 dan 03 dari arsip v0.2.0 sebelum mencetak. Jika komponen lain sudah dicetak, cukup cetak ulang L10 dan F10.
>
> [01 Ungu](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Oranye](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Perakitan dan pengujian](BUILD.md) · [Katalog komponen](PARTS.md) · [Daftar periksa interaktif](../../print/v0.2.1/Checklist.html#id) · [Panduan bergambar](../../engineering/Guide_zh-TW.pdf)

**UH02H · Skema warna J · Prototipe digital**

[Petunjuk perakitan dan pengujian](BUILD.md) · [Daftar komponen](../../engineering/01_inputs/BOM.csv) · [Proyek cetak](../../engineering/05_bambu/colors/)

![Tampak depan · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

Lengan pemandu berwarna ungu dan hijau dilengkapi pegangan. Lengan pengikut berwarna oranye dan merah dilengkapi penjepit sejajar.　[**Galeri · 18 PNG**](GALLERY.md)

Unseen Hand terdiri atas dua lengan robot untuk meja kerja. Operator menggerakkan pegangan pada lengan pemandu (*leader*, L) dan menekan tuas dengan jari. Lengan pengikut (*follower*, F) dirancang untuk meniru gerakan tersebut dan mengatur jarak antara dua rahang sejajar. Kedua rahang bergerak sama jauh ke arah berlawanan sehingga titik tengah bukaan tetap di tempat.

Desain ini mengadaptasi urutan sendi dan antarmuka servo [SO-101](https://github.com/TheRobotStudio/SO-ARM100) serta mekanisme penjepit paralel [SO-ARM 102](https://github.com/roboninecom/SO-ARM102). Proyek komunitas ini menyediakan desain mekanis, berkas produksi dan simulasi luring. Anda perlu menyiapkan perangkat lunak kendali serta mengalibrasi robot secara terpisah.

> **Batas pengujian.** Model sudah diperiksa secara digital. Keandalan cetakan, kekuatan kait dan kemampuan mengangkat 100 g masih perlu dibuktikan pada perangkat fisik. Hindari posisi terulur penuh, bahkan tanpa muatan. Konfirmasikan catu daya pemandu sebelum menghubungkannya.

**[Paket kerja · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Arsip teknik lengkap · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Nilai pemeriksaan berkas](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

[00 · Sampel uji suaian](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## Mulai dari berkas yang sesuai

1. **Untuk mencetak**, ekstrak seluruh paket kerja lalu buka `J_Print/START.html`. Lihat dulu gambar baki dan persediaan filamen. Mulai dari sampel 00. Setelah toleransi sesuai, cetak keempat proyek bernomor 01–04 satu kali. Berkas acuan lama memuat komponen yang sama.
2. **Untuk merakit**, buka [penampil komponen](../../workshop/Service.html) dengan peramban yang mendukung WebGL 2. Tekan tombol kanan atas, cari kode, lalu periksa posisi pada rakitan. Simpan catatan sebagai JSON sebelum menutup halaman. Gunakan opsi penggabungan untuk melanjutkan. [Kartu kerja dua sisi](../../workshop/FieldCard_zh-TW.pdf) menyimpan tanda centang secara terpisah.
3. **Untuk mengubah desain**, gunakan direktori `engineering/` atau folder `v02/` dalam arsip teknik. Buka [halaman awal](../../engineering/START.html) dari disk lokal. Gunakan [STEP per komponen](../../engineering/04_cad/STEP/) untuk meninjau antarmuka dan [kode sumber](../../engineering/src/) untuk mengubah geometri. Model [penjepit](../../engineering/04_cad/UH02H_ParallelTool.step) sudah menjadi bagian lengan pengikut.

PDF teknis dan antarmuka asli menggunakan bahasa Tionghoa Tradisional. Kode Latin tetap sama. Misalnya, `F52` berarti penutup jalur kamera di ujung lengan pengikut, pada baki 1 proyek merah. Gambar perakitan yang masih memakai warna lama dapat dibaca dengan mencocokkan kode. Halaman HTML lokal harus dibuka setelah diunduh. Tampilan kode di GitHub tidak menjalankan simulasi.

## Empat proyek PETG

| Proyek Bambu Studio | Isi | Komponen | Baki | Filamen | Waktu |
|---|---|---:|---:|---:|---:|
| [01 Ungu](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Rangka L, pangkal pegangan, tuas | 11 | 2 | 442,50 g | 44 j 08 m |
| [02 Hijau](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Pegangan L51 dan penutup | 9 | 2 | 61,55 g | 7 j 16 m |
| [03 Oranye](../../print/v0.2.1/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Rangka F, dudukan penjepit dan transmisi | 18 | 4 | 465,86 g | 47 j 38 m |
| [04 Merah](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Rahang F62L/R dan penutup | 18 | 2 | 74,72 g | 13 j 11 m |

Total **56 komponen, 10 baki, 1.044,63 g, 112 jam 12 menit** menurut hasil pengirisan. Angka mencakup struktur penyangga dan tepi pelekat, di luar sampel, alat bantu dan cetak ulang. Satu warna per proyek memungkinkan penggunaan satu gulung pada satu waktu tanpa AMS.

## Mengapa rangkanya bercabang?

Hasil 16 perhitungan optimasi topologi tiga dimensi dengan 2.234 iterasi dipakai untuk menentukan letak cabang. Saat cabang dibentuk kembali menjadi model padat yang bisa dicetak, permukaan kontak, lubang pemasangan, dudukan poros dan ruang kabel tetap dipertahankan. Bandingkan [sebaran material](../../engineering/06_design/Topology.html) dan [hasil desain](../../engineering/06_design/Studio.html).

Sebanyak 24 penutup dapat dibuka dari samping. Ada delapan untuk tiap rangkaian servo dan delapan untuk jalur kamera opsional pada F. Dibanding penutup pendek, luas proyeksi kabel servo yang terlihat turun sekitar 44,1% dalam 840 perbandingan. Dengan jalur kamera, penurunannya sekitar 40,9%. [Perbandingan per posisi](../../engineering/06_design/conceal/paths.html) mengukur keterlihatan, bukan panjang kabel. Lengkung bebas di dekat sendi sengaja dipertahankan.

## Mekanisme dan gerak

Gambar ini berasal dari model CAD dan simulasi gerak. Gaya jepit dan kapasitas beban masih perlu diukur pada prototipe fisik.

| ![Rangka bercabang pada lengan bawah L30](../images/j/02_Branch_frame.png) | ![Penutup kabel hijau yang dapat dilepas](../images/j/04_Cable_covers.png) |
|---|---|
| **Rangka bercabang pada lengan bawah L30**  <br>Rusuk rangka bercabang mengelilingi bukaan lalu menyatu di dudukan padat pada kedua ujungnya. | **Penutup kabel hijau yang dapat dilepas**  <br>Penutup bisa dilepas untuk memeriksa kabel servo. Kabel diberi kelonggaran agar sendi dapat berputar. |
| ![Komponen penjepit sejajar](../images/j/06_Parallel_gripper.png) | ![Simulasi penjepitan balok B1](../images/j/07_Grip_simulation.png) |
| **Komponen penjepit sejajar**  <br>Roda gigi F61 menggerakkan dua batang bergigi ke arah berlawanan. Kedua rahang meluncur pada pasangan batang pemandu yang sama. | **Simulasi penjepitan balok B1**  <br>Kedua rahang menutup secara simetris pada sisi selebar 40 mm sehingga titik tengah bukaan tetap di tempat. |
| ![Simulasi gerak kedua lengan](../images/j/01_Teleoperation.png) | ![Simulasi pemindahan melewati penghalang rendah](../images/j/08_Transfer_simulation.png) |
| **Simulasi gerak kedua lengan**  <br>Lengan oranye mengikuti posisi lengan ungu sambil menjepit balok biru. | **Simulasi pemindahan melewati penghalang rendah**  <br>Kubus dengan panjang rusuk 75 mm memperlihatkan celah antara permukaan bawah kubus dan penghalang selama pemindahan. |

[Galeri · 18 PNG](GALLERY.md)

Gunakan [simulasi gerakan](../../engineering/UnseenHand.html) dan [analisis beban](../../engineering/Engineering.html) untuk memilih posisi uji. Tinjau [ketentuan lisensi](../../LICENSING.md) dan pertahankan [atribusi serta catatan modifikasi](../../engineering/NOTICE.md) ketika menyebarluaskan hasil.

[Perakitan dan pengujian](BUILD.md) · [Katalog komponen](PARTS.md) · [Engineering](../../docs/ENGINEERING.md) · [GitHub Releases](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases) · [LICENSE](../../LICENSING.md)
