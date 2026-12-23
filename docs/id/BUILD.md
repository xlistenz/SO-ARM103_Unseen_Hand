# SO-ARM103 · Unseen Hand — Panduan perakitan dan pengujian

[English](../en/BUILD.md) · [繁體中文](../zh-TW/BUILD.md) · [हिन्दी](../hi/BUILD.md) · [Español](../es/BUILD.md) · [Français](../fr/BUILD.md) · [العربية](../ar/BUILD.md) · [বাংলা](../bn/BUILD.md) · [Русский](../ru/BUILD.md) · [Português](../pt/BUILD.md) · **Bahasa Indonesia** · [日本語](../ja/BUILD.md)

**Perakitan dan pengabelan 3D** · [Lengan pemimpin · 21 langkah](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#L/prep) · [Lengan pengikut · 32 langkah](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#F/prep) · [Kabel kamera](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/assembly/?lang=id#F/camroute)

> **[v0.2.2 · F50I · B201](README.md#f50i)**　Gunakan **03 v0.2.2** bersama 01, 02 dan 04 dari v0.2.1. Proyek oranye sudah memuat satu F50I sebagai pengganti F50 pada gambar lama. Jika versi lama sudah dicetak, cukup cetak F50I. Klip motor lama tidak diperlukan.
>
> [v0.2.1 · L10 / F10](../../print/v0.2.1/README.md) · [01 Ungu](../../print/v0.2.1/01_Leader_Purple_X1C_PETG_04_UH02H.3mf) · [03 Oranye](../../print/v0.2.2/03_Follower_Orange_X1C_PETG_04_UH02H.3mf) · [L10](../../print/v0.2.1/reprint/L10_Leader_Purple_X1C_PETG.3mf) · [F10](../../print/v0.2.1/reprint/F10_Follower_Orange_X1C_PETG.3mf)

[Ikhtisar](README.md) · [Katalog komponen](PARTS.md) · [Daftar periksa interaktif](../../print/v0.2.2/Checklist.html#id) · [Panduan bergambar](../../engineering/Guide_zh-TW.pdf)

## F50I · [Dudukan penjepit dengan dudukan kamera B201 terintegrasi](README.md#f50i)

Cabut daya dan USB. Pasang F50I pada J5, lalu F6 dan F61. **Pasang F60 sebelum kamera** agar rangka tidak membentur lensa.

Pisahkan pergelangan dari J4 dan biarkan J5 serta F6 tidak tersambung. Masukkan F6 dari sisi +X. Pasang empat sekrup belakang PA2 × 6, mulai dari 41 dan 48, lalu 47 dan 46 lewat lubang servis F40. Sambungkan J5 sebelum menutup pergelangan.

[Halaman proyek](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/?lang=id) · [Periksa jarak lubang F50I](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/START.html?lang=id#checker) · [Pemasangan 3D](https://xlistenz.github.io/SO-ARM103_Unseen_Hand/f50i/F50_B201_3D.html?lang=id#service) · [Panduan berbahasa Mandarin tradisional](../f50i/F50_B201_Guide_zh-Hant.pdf)

[Ikhtisar proyek](README.md) · [Panduan bergambar](../../engineering/Guide_zh-TW.pdf) · [Lembar pengujian](../../engineering/Fit_Check.html)

Gunakan panduan ini untuk UH02H, warna J. Cetak formulir dan gambar ukuran asli pada skala 100%. Ukur garis acuan sebelum menggunakan gambar sebagai mal. Dalam PDF asli berbahasa Tionghoa Tradisional, halaman 7–10 mencantumkan warna dan nomor baki, 45–67 membahas kabel dan kait, sedangkan 104–105 memuat pemeriksaan pengirisan dan torsi. Nomor komponen mengikuti huruf Latin pada [daftar cetak](../../print/v0.2.2/checks/parts.csv).

**[Paket kerja · 141 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_J_Workshop.zip)**　·　[Arsip teknik lengkap · 738 MB · v0.2.0](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/UnseenHand_UH02H_J_Full.zip)　·　[Nilai pemeriksaan berkas](https://github.com/xlistenz/SO-ARM103_Unseen_Hand/releases/download/v0.2.0/SHA256SUMS.txt)

> Arsip v0.2.0 masih memuat proyek lama 01 dan 03. Gunakan versi terbaru dari tautan di atas.

[00 · Sampel uji suaian](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf)　·　[A4 · PDF](../../workshop/FieldCard_zh-TW.pdf)　·　[3D · HTML](../../workshop/Service.html)

## 1. Periksa isi kit dan catu daya

Gunakan satu [SO-ARM101 Pro Kit](https://robotkingdom.com.tw/product/so-arm101-ai-arm-kit-pro-3d/) untuk kedua lengan. Cocokkan barang yang diterima dengan [daftar kebutuhan](../../engineering/01_inputs/BOM.csv). Jangan mengandalkan nama kit saja.

| Lokasi | Komponen yang diperlukan |
|---|---|
| L1, L3 | 2 servo STS3215-C044 |
| L2 | 1 servo C001 |
| L4–L6 | 3 servo C046 |
| F1–F6 | 6 servo C018 |
| Kedua lengan | 2 papan kendali XIAO, kabel DC dan USB-C untuk tiap papan, 4 klem meja, 12 kabel bus tiga inti |
| Sambungan | 12 cakram penggerak, 8 cakram belakang untuk J1–J4, 90 sekrup M3 × 6 dan 60 sekrup sadap sendiri PA2 × 6 |
| Tambahan khusus F | 2 batang halus Ø6 × 125 mm utuh dan 2 bantalan berflensa MF106 ukuran 6 × 10 × 3 mm |

**Putuskan catu daya dan USB saat merakit.** Pemasok mencantumkan adaptor 5 V untuk kit dengan servo pemandu 7,4 V. Rentang [C001 menurut produsen](https://ftservo.github.io/ftservo-wiki/products/models/st-3215-c001/main/) adalah 6–7,4 V. Catat model, tegangan, polaritas dan sambungan tiap papan serta adaptor. Minta pemasok mengonfirmasi kecocokannya sebelum menyalakan perangkat. Jangan menyambungkan catu 12 V pengikut ke pemandu.

## 2. Uji toleransi sebelum mencetak seluruh set

Buka [proyek 00](../../engineering/05_bambu/colors/Trials/00_Calibration_X1C_PETG_04_UH02H.3mf) secara utuh di Bambu Studio. Acuan pengirisan memakai X1 Carbon, nosel 0,4 mm, pelat PEI bertekstur dan Generic PETG. Suhu nosel 255 °C, pelat 70 °C, lapisan pertama 0,20 mm, rasio aliran 0,95 dan batas aliran volumetrik 10 mm³/s. Sesuaikan dengan karakteristik filamen dan hasil kalibrasi printer. Periksa [pengaturan tersimpan](../../engineering/05_bambu/saved_parameters.json) sebelum mengubah parameter.

- Cetak 00A untuk memeriksa suaian. Lanjutkan dengan 00B untuk transmisi dan 00C untuk cabang tipis. Ketiga baki berisi 28 sampel dengan perkiraan 97,78 g dan 14 jam 53 menit. Ulangi pemeriksaan yang relevan jika berganti gulung.
- Setelah dingin, bersihkan sisa penyangga. Periksa Q05 untuk tanda pemutihan pada kait poros. Gunakan Q06, Q07 dan Q10 untuk memastikan dudukan dan kebebasan bantalan. Ukur flensa asli. Diameter luar 11,2 mm dan tebal 0,60 mm masih berupa asumsi.
- Kaitan standar H menonjol 0,21 mm per sisi. Jika Q12 dan Q13 terlalu ketat setelah dibersihkan, uji sampel pendek VJ 0,16 mm dari [opsi suaian](../../engineering/05_bambu/options/). Hanya setelah lolos, gunakan [J016](../../engineering/05_bambu/colors/J016/) sebagai pengganti penutup yang perlu dilonggarkan. Jangan memasang dua lapis.
- Pertahankan orientasi, dinding, penguat lokal dan penyangga setiap benda dalam proyek 01–04. Sediakan sekitar 487 g ungu, 68 g hijau, 517 g oranye dan 83 g merah dengan cadangan 10%. Periksa [irisan penyangga](../../engineering/Supports.html), terutama belakang lengan dan dudukan L02/F02. Bersihkan alur tanpa melukai cabang.

## 3. Rakit kedua lengan

<p align="center">
  <img src="../../engineering/06_design/colors/J_L1.png" width="46%" alt="Pemandu">
  <img src="../../engineering/06_design/colors/J_F1.png" width="46%" alt="Pengikut">
</p>

1. Pisahkan komponen menurut L dan F. Siapkan 46 M3 dan 29 PA2 untuk L, 44 M3 dan 31 PA2 untuk F. [Tabel sekrup](../../engineering/01_inputs/Fasteners.csv) mencantumkan titik pemasangan. Sekrup tengah sudah dihitung. Periksa tinggi kepala dan panjang efektif sebelum memasang.
2. Tinjau urutan di [model rakitan](../../engineering/UnseenHand.html). Cocokkan bagian 00, 01 dan 02 untuk alas, penyangga dan papan kendali. Sisakan akses ke port. Pastikan kedua klem pada setiap alas mencengkeram tepi meja dengan mantap.
3. Pasangkan cakram penggerak dan cakram belakang sesuai sumbu. Pada J1–J4, pastikan sisi belakang dapat berputar bebas. Cocokkan meja putar 10 dan dudukan bahu 11, lalu pasang lengan atas 20, lengan bawah 30, dudukan 31 dan pergelangan 40. Topang segmen yang belum terkunci. Jangan memaksa sendi melewati batas.
4. Pasang kabel J5 sebelum menutup rakitan pergelangan. Pada L, periksa pangkal L50, pegangan L51 dan tuas L60. Pastikan kabel tidak terjepit ketika tuas bergerak. Pada F, siapkan dudukan F50I dan unit penjepit secara terpisah.

## 4. Selaraskan penjepit paralel

<p align="center">
  <img src="../../engineering/04_cad/illustrations/exG.png" width="30%" alt="F50–F65">
  <img src="../../engineering/04_cad/illustrations/seat.png" width="30%" alt="MF106 / F65">
  <img src="../../engineering/04_cad/illustrations/rods.png" width="30%" alt="F62L / F62R">
</p>

<p align="center">
  <img src="../../engineering/04_cad/illustrations/comb.png" width="30%" alt="T74">
  <img src="../../engineering/04_cad/illustrations/gauge.png" width="30%" alt="T82">
  <img src="../../engineering/04_cad/illustrations/engage.png" width="30%" alt="F61 / F63">
</p>

_Warna pada gambar membantu mengenali komponen. Gunakan daftar pelat J saat mencetak._

Gunakan [alat bantu](../../engineering/05_bambu/tools/) T74 dan T82 serta gambar bagian D. Arah sumbu G mengikuti koordinat penjepit. Perhatikan bahwa pandangan dari belakang membalik sisi kanan dan kiri pada layar.

1. Pasang empat sekrup belakang F50I. Cocokkan keempat tonjolan roda gigi F61 dengan lubang cakram penggerak. Pastikan semuanya bersentuhan merata sebelum memasang sekrup. Jika tidak sejajar, jangan mengoreksinya dengan mengencangkan sekrup. Beban yang terkonsentrasi pada satu tonjolan dapat merusaknya.
2. Letakkan dua MF106 pada F60 dengan flensa menghadap keluar ke F65. Gunakan dua bantalan penekan F65 dan dua M3 × 6. Tekanan hanya boleh mengenai cincin dalam. Cincin luar harus bebas berputar untuk menopang punggung batang gigi.
3. Lewatkan kedua batang Ø6 melalui kedua rahang F62L/R. Jarak antarsumbu 32 mm. Sejajarkan titik tengah batang dan hadapkan bidang jepit satu sama lain. Atur bukaan 74 mm. Masukkan T74 dari sisi ujung rahang dengan rusuk mengarah ke batang gigi.
4. Masukkan kedua F63 dari belakang, gigi menghadap pusat. Geser masing-masing 0,84 mm ke dalam untuk melewati flensa. Tunda pemasangan F64. Dudukkan kedua batang serentak pada keempat tumpuan. Jangan menekan ujung gigi atau memukul kait.
5. Tahan kedua batang gigi, tarik T74 lurus ke arah ujung rahang, pertahankan bukaan 74 mm. Geser setiap F63 kembali ke luar 0,84 mm sampai bahunya terkunci. Periksa keselarasan lubang persegi. Masukkan F64 dari jendela belakang dengan ujung sempit terlebih dahulu.
6. Buka simetris hingga 82 mm dan pasang T82. Cocokkan takik dengan jalur sekrup. Pastikan kedua sisi berjarak 41 mm dari pusat. Satukan F60 dan penggerak dengan F61 masuk ke kedua batang gigi bersamaan. Jika tersendat, pisahkan dan periksa kembali posisi gigi.
7. Pasang tiga PA2 × 6 pada bagian depan. Keluarkan T82 dan pastikan semua alat sudah dilepas. Bukaan geometris 0–84 mm memerlukan putaran sekitar 334,4°. Sisakan margin di kedua ujung saat menetapkan batas perangkat lunak.

## 5. Pasang dan rawat kabel

Ukur panjang lentur di antara ujung konektor sesuai [tabel kabel](../../engineering/01_inputs/BUS_lengths.csv). Model memakai 150 mm per ruas. Ruas 34 memerlukan sekitar 145,6 mm bagian lentur. Letakkan kabel dari samping lalu periksa lengkung bebas pada putaran alas, bahu, pergelangan dan ujung. Selubung acuan berdiameter 3,2 mm untuk bus servo dan 4 mm untuk jalur kamera sepanjang nominal 684 mm. Kamera, kabel, penjarak dan sekrup kamera tidak termasuk.

| Jalur | Kode penutup dari alas ke ujung |
|---|---|
| Bus L | L03 L04 L23 L22 L33 L32 L42 L43 |
| Bus F | F03 F04 F23 F22 F33 F32 F42 F43 |
| Kamera | F05 F13 F25 F24 F35 F34 F41 F52 |

Urutan di tabel menunjukkan posisi. Buka [simulasi pelepasan](../../workshop/Service.html) untuk arah gerak. Lepas kait F43 lalu angkat sekitar 2,5 mm sebelum menarik serong ke siku untuk menghindari kabel 56b. Untuk jalur kamera, buka F52 sebelum F41. Uji sepuluh siklus buka-pasang sambil memeriksa retak, bekas tekanan dan warna memutih.

## 6. Verifikasi dan kontribusi

Dengan sistem kendali terpisah dan catu yang sudah dikonfirmasi, periksa ID servo, titik nol, arah, batas gerak dan hubungan tuas dengan bukaan rahang. Mulai dengan gerakan pendek dan lambat tanpa kamera atau muatan. Hentikan bila kabel tertarik, kait lepas, rahang miring atau transmisi macet. Setelah tahap sebelumnya lolos, uji 50 g lalu 100 g dekat meja. Catat arus, suhu, lendutan, selip dan pengulangan pada [formulir pengujian](../../engineering/Fit_Check.html).

Pada lintasan datar 160 mm dengan 100 g, perkiraan puncak J2 dan J3 termasuk cadangan adalah 0,736 dan 0,786 N·m. Pada jangkauan geometris 482,8 mm, perkiraan tanpa beban mencapai 1,423 N·m, melampaui [torsi nominal C018](https://ftservo.github.io/ftservo-wiki/en/products/models/st-3215-c018/main/) sekitar 0,981 N·m. Penambahan kamera 30 g dan kabel 15 g menyisakan hanya 8 dari 18 skenario yang lolos pemeriksaan torsi. Hitung ulang sebelum mengubah beban.

Di direktori `engineering/` jalankan `python src/verify.py` dengan Python 3.12 tanpa opsi `-O`. Ikuti [panduan pembuatan ulang](../../engineering/src/README.md) untuk mengulangi pengirisan. Kerjakan perubahan pada salinan dan sertakan kode komponen, versi pengiris, parameter, hasil pengukuran serta langkah reproduksi. Bedakan hasil simulasi dari hasil pengujian fisik dan periksa [lisensi](../../LICENSING.md) sebelum mengirim perubahan.

![Penutup kabel · BUS / CAM](../../workshop/cable-map.png)

[Ikhtisar](README.md) · [Katalog komponen](PARTS.md) · [Daftar periksa interaktif](../../print/v0.2.2/Checklist.html#id) · [Panduan bergambar](../../engineering/Guide_zh-TW.pdf)
