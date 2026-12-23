# SO-ARM103 · Unseen Hand — Lengan robot untuk teleoperasi

[English](../en/README.md) · [繁體中文](../zh-TW/README.md) · [हिन्दी](../hi/README.md) · [Español](../es/README.md) · [Français](../fr/README.md) · [العربية](../ar/README.md) · [বাংলা](../bn/README.md) · [Русский](../ru/README.md) · [Português](../pt/README.md) · **Bahasa Indonesia** · [日本語](../ja/README.md)

**Perakitan dan pengabelan 3D** · [Lengan pemimpin · 21 langkah](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#L/prep) · [Lengan pengikut · 32 langkah](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#F/prep) · [Kabel kamera](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Gunakan **03 v0.2.2** bersama 01, 02 dan 04 dari v0.2.1. Proyek oranye sudah memuat satu F50I sebagai pengganti F50 pada gambar lama. Jika versi lama sudah dicetak, cukup cetak F50I. Klip motor lama tidak diperlukan.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Ungu](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Oranye](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Perakitan dan pengujian](BUILD.md) · [Katalog komponen](PARTS.md) · [Daftar periksa interaktif](../../print/v0.2.2/Checklist.html#id) · [Panduan bergambar](../../engineering/Guide_zh-TW.pdf)

<a id="f50i"></a>

## F50I · Dudukan penjepit dengan dudukan kamera B201 terintegrasi

[Halaman proyek](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=id) · [Periksa jarak lubang F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=id#checker) · [Pemasangan 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=id#service) · [Panduan berbahasa Mandarin tradisional](../f50i/F50_B201_Guide_zh-Hant.pdf)

**[Proyek oranye lengkap · 03](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf)** · [Hanya F50I](../f50i/print/F50I_Orange_B201_X1C_PETG.3mf) · [Pola ukuran asli · 1:1](../f50i/F50I_Fit_1to1.pdf) · [Sampel uji opsional](../f50i/optional_fit/TEST_ONLY_B201_M2p5.3mf)

| ![Dudukan penjepit dengan dudukan kamera B201 terintegrasi](../f50i/images/hero_1800.png) | ![B201 · M2.5 × 9 mm](../f50i/images/standoffs_1600.png) |
|---|---|

Ukur jarak antarpusat lubang bagian dalam pada papan B201 (IMX291) berukuran 38 × 38 × 1,5 mm, baik mendatar maupun tegak. Polanya harus persegi dengan sisi 27,8–29,2 mm. Angka 28 mm merupakan perkiraan dari foto. Kecocokan fisik belum diuji.

1. Cabut daya dan USB. Pasang F50I pada J5, lalu F6 dan F61. **Pasang F60 sebelum kamera** agar rangka tidak membentur lensa.
2. Di meja kerja, arahkan lensa ke Anda. Masukkan dua dari empat sekrup M2,5 × 5 mm dari depan melalui lubang dalam kiri atas dan kanan bawah. Pasang dua penjarak kuningan M2,5 × 9 mm dengan ulir dalam di kedua ujungnya di belakang papan.
3. Geser kamera ke bawah dengan jarak sekitar 2 mm antara ujung penjarak dan bidang miring. Sejajarkan dengan slot, rapatkan penjarak dan pasang dua sekrup lainnya dari belakang. Pastikan ruang untuk konektor cukup. Lewatkan kabel USB melalui bukaan tengah menuju F52 dan sisakan kelonggaran di pergelangan.

**UH02H · Skema warna J · Prototipe digital**

[Petunjuk perakitan dan pengujian](BUILD.md) · [Daftar komponen](../../engineering/01_inputs/BOM.csv) · [Proyek cetak](../../engineering/05_bambu/colors/)

![Tampak depan · SO-ARM103 · UH02H J](../../engineering/06_design/colors/J_cover.png)

Lengan pemandu berwarna ungu dan hijau dilengkapi pegangan. Lengan pengikut berwarna oranye dan merah dilengkapi penjepit sejajar.　[**Galeri · 18 PNG**](GALLERY.md)

Unseen Hand terdiri atas dua lengan robot untuk meja kerja. Operator menggerakkan pegangan pada lengan pemandu (*leader*, L) dan menekan tuas dengan jari. Lengan pengikut (*follower*, F) dirancang untuk meniru gerakan tersebut dan mengatur jarak antara dua rahang sejajar. Kedua rahang bergerak sama jauh ke arah berlawanan sehingga titik tengah bukaan tetap di tempat.

Desain ini mengadaptasi urutan sendi dan antarmuka servo [SO-101](https://github.com/TheRobotStudio/SO-ARM100) serta mekanisme penjepit paralel [SO-ARM 102](https://github.com/roboninecom/SO-ARM102). Proyek komunitas ini menyediakan desain mekanis, berkas produksi dan simulasi luring. Anda perlu menyiapkan perangkat lunak kendali serta mengalibrasi robot secara terpisah.

> **Batas pengujian.** Model sudah diperiksa secara digital. Keandalan cetakan, kekuatan kait dan kemampuan mengangkat 100 g masih perlu dibuktikan pada perangkat fisik. Hindari posisi terulur penuh, bahkan tanpa muatan. Konfirmasikan catu daya pemandu sebelum menghubungkannya.

**[Paket kerja · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Arsip teknik lengkap · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Nilai pemeriksaan berkas](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Arsip v0.2.0 masih memuat proyek lama 01 dan 03. Gunakan versi terbaru dari tautan di atas.

[00 · Sampel uji suaian](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · v0.2.2](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html#F50I)

## Mulai dari berkas yang sesuai

1. **Untuk mencetak**, ekstrak seluruh paket kerja lalu buka `J_Print/START.html`. Lihat dulu gambar baki dan persediaan filamen. Mulai dari sampel 00. Setelah toleransi sesuai, cetak keempat proyek bernomor 01–04 satu kali.
2. **Untuk merakit**, buka [penampil komponen](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/Service.html) dengan peramban yang mendukung WebGL 2. Tekan tombol kanan atas, cari kode, lalu periksa posisi pada rakitan. Simpan catatan sebagai JSON sebelum menutup halaman. Gunakan opsi penggabungan untuk melanjutkan. [Kartu kerja dua sisi](../../workshop/FieldCard_zh-TW.pdf) menyimpan tanda centang secara terpisah.
3. **Untuk mengubah desain**, gunakan direktori `engineering/` atau folder `v02/` dalam arsip teknik. Buka [halaman awal](../../engineering/START.html) dari disk lokal. Gunakan [STEP per komponen](../../engineering/04_cad/STEP/) untuk meninjau antarmuka dan [kode sumber](../../engineering/src/) untuk mengubah geometri. Model [penjepit](../f50i/reference/SO103_F50I_Gripper_40mm.step) sudah menjadi bagian lengan pengikut.

PDF teknis dan antarmuka asli menggunakan bahasa Tionghoa Tradisional. Kode Latin tetap sama. Misalnya, `F52` berarti penutup jalur kamera di ujung lengan pengikut, pada baki 1 proyek merah. Gambar perakitan yang masih memakai warna lama dapat dibaca dengan mencocokkan kode. Halaman HTML lokal harus dibuka setelah diunduh. Tampilan kode di GitHub tidak menjalankan simulasi.

## Empat proyek PETG

| Proyek Bambu Studio | Isi | Komponen | Baki | Filamen | Waktu |
|---|---|---:|---:|---:|---:|
| [01 Ungu](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) | Rangka L, pangkal pegangan, tuas | 11 | 2 | 442,50 g | 44 j 08 m |
| [02 Hijau](../../print/v0.2.1/02_Leader_Green_X1C_PETG_04_UH02H.3mf) | Pegangan L51 dan penutup | 9 | 2 | 61,55 g | 7 j 16 m |
| [03 Oranye](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) | Rangka F, dudukan penjepit dan transmisi · F50I | 18 | 4 | 469,53 g | 48 j 41 m |
| [04 Merah](../../print/v0.2.1/04_Follower_Red_X1C_PETG_04_UH02H.3mf) | Rahang F62L/R dan penutup | 18 | 2 | 74,72 g | 13 j 11 m |

Total **56 komponen, 10 baki, 1.048,30 g, 113 jam 15 menit** menurut hasil pengirisan. Angka mencakup struktur penyangga dan tepi pelekat, di luar sampel, alat bantu dan cetak ulang. Satu warna per proyek memungkinkan penggunaan satu gulung pada satu waktu tanpa AMS.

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
