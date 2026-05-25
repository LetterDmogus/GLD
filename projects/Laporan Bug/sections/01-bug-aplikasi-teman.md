---
title: "Bab 1: Bug yang Ditemukan pada Aplikasi Teman"
css: |
  h2, h3 {text-align:left}
---

# BAB 1
# BUG YANG DITEMUKAN PADA APLIKASI TEMAN

Bab ini membahas berbagai temuan bug pada aplikasi yang dikembangkan oleh teman-teman. Pengujian dilakukan untuk memastikan fungsionalitas dan aspek pengalaman pengguna (User Experience) berjalan sesuai standar.

## 1.1 Aplikasi Inventory Sekolah (Brian)

Aplikasi ini digunakan untuk manajemen inventaris barang di lingkungan sekolah. Berikut adalah daftar bug yang ditemukan selama proses pengujian:

1. Masalah Overflow pada Detail Akun

Pada halaman detail akun, teks yang sangat panjang (seperti nama akun atau username dengan 200 karakter) tidak memiliki fitur *text wrap* atau *scroll horizontal*. Hal ini menyebabkan elemen tombol atau informasi penting lainnya terdorong keluar layar dan tidak dapat diakses oleh pengguna.

::: figure
src: images/brian-1.jpeg
caption: Bug Brian 1
:::

2. Logo Sistem Tidak Memiliki Batas Tinggi (Max-height)

Logo sistem yang diunggah tidak memiliki batasan tinggi maksimal (*max-height*) pada CSS. Akibatnya, jika pengguna mengunggah gambar dengan resolusi tinggi, logo tersebut akan memenuhi seluruh halaman dan menutupi navigasi utama, baik di halaman dashboard maupun login.

::: figure
src: images/brian-2.png
caption: Bug Brian 2
:::

3. Tabel Activity Log Mengalami Peregangan (Stretching)

Pada tabel log aktivitas, kolom nama barang tidak memiliki batasan lebar maksimal. Jika nama barang terlalu panjang, tabel akan melebar secara otomatis (stretch), merusak tata letak halaman dan memaksa pengguna melakukan *scroll* horizontal yang tidak perlu.

::: figure
src: images/brian-3.png
caption: Bug Brian 3
:::

4. Pesan Kesalahan Filter Kategori Tidak Konsisten

Saat melakukan pencarian pada filter kategori dengan input yang tidak ada di database, sistem menampilkan pesan "Barang tidak ditemukan". Hal ini kurang tepat karena yang sedang dicari adalah kategori, bukan barang spesifik. Pesan seharusnya lebih relevan seperti "Kategori tidak ditemukan".

::: figure
src: images/brian-4.png
caption: Bug Brian 4
:::

5. Ketidaksesuaian Kolom Filter dengan Tabel

Beberapa opsi pada filter kolom tidak sinkron dengan data yang ditampilkan di tabel utama. Hal ini menyebabkan kebingungan bagi pengguna saat mencoba memfilter data berdasarkan kolom tertentu yang ternyata tidak tersedia atau tidak berfungsi di tabel tersebut.

::: figure
src: images/brian-5.png
caption: Bug Brian 5
:::

6. Nilai '0' pada Jumlah Baris Tabel Menampilkan Semua Data

Saat pengguna memasukkan angka 0 pada input jumlah baris yang ingin ditampilkan, sistem justru menampilkan seluruh data yang ada. Secara logika UX, angka 0 seharusnya tidak menampilkan data atau menampilkan pesan peringatan, karena user bisa mengira sistem mengalami error.

7. Pesan Kesalahan pada Filter Ruangan

Sama halnya dengan filter kategori, pada filter ruangan, jika data tidak ditemukan maka pesan yang muncul tetap "Barang tidak ditemukan". Hal ini menunjukkan kurangnya validasi pesan error yang dinamis berdasarkan konteks pencarian.

::: figure
src: images/brian-7.png
caption: Bug Brian 7
:::

8. Pesan Kesalahan pada Filter Akun

Filter akun juga mengalami masalah serupa, di mana sistem memberikan informasi "Barang tidak ditemukan" untuk input akun yang tidak valid. Penyeragaman pesan error ini membuat informasi yang diterima pengguna menjadi menyesatkan.

::: figure
src: images/brian-8.png
caption: Bug Brian 8
:::

9. Ukuran Font Hak Akses Tidak Responsif pada Mobile

Pada tampilan mobile, tabel atau list hak akses pada pengaturan role sulit dibaca karena ukuran font yang statis dan terlalu kecil. Diperlukan penerapan font-size dinamis agar tampilan tetap nyaman digunakan di perangkat dengan layar kecil.

::: figure
src: images/brian-9.png
caption: Bug Brian 9
:::

10. Kegagalan Filter Transaksi Tanpa Ruangan

Fungsi filter pada modul barang keluar yang ditujukan untuk menampilkan transaksi tanpa keterangan ruangan tidak berfungsi dengan benar. Sistem tetap menampilkan data secara acak atau tidak memfilter apa pun saat opsi tersebut dipilih.

11. Filter PIC Ruangan Terbatas pada PIC Utama

Pencarian atau filter berdasarkan Penanggung Jawab (PIC) di modul ruangan hanya mampu mendeteksi PIC utama. PIC sekunder atau pembantu tidak terdeteksi oleh sistem filter, sehingga menyulitkan pelacakan tanggung jawab barang.

12. Nilai Stok Opname Bisa Bernilai Negatif

Sistem tidak memiliki validasi untuk mencegah input angka negatif pada stok opname. Hal ini sangat fatal karena stok barang di gudang secara fisik tidak mungkin bernilai negatif, dan ini akan merusak laporan akurasi data inventaris.

::: figure
src: images/brian-12.png
caption: Bug Brian 12
:::

13. Modul Edit Stok Opname Tidak Bisa Mengganti Barang

Saat melakukan pengeditan pada data stok opname yang sudah ada, pengguna tidak diberikan opsi untuk mengganti referensi barang. Pengguna harus menghapus dan membuat data baru jika terjadi kesalahan pemilihan barang, yang mana ini sangat tidak efisien.

14. Export Ruangan Tidak Menyertakan PIC Sekunder

Fitur ekspor laporan ruangan ke format DOCX dan PDF tidak menyertakan nama penanggung jawab (PIC) sekunder. Laporan hanya menampilkan PIC utama, sehingga informasi yang dihasilkan menjadi tidak lengkap sesuai dengan data di sistem.

::: figure
src: images/brian-14.png
caption: Bug Brian 14
:::

15. Tampilan Log Edit Data Terpotong

Pada halaman log perubahan data, tampilan perbandingan antara "Data Lama" dan "Data Baru" seringkali terpotong atau tidak sejajar. Hal ini menyulitkan admin untuk melihat perbedaan spesifik dari data yang telah diubah.

::: figure
src: images/brian-15.png
caption: Bug Brian 15
:::

## 1.2 Aplikasi Family Tree (Nathalia)

Aplikasi ini merupakan platform untuk mendokumentasikan silsilah keluarga secara digital. Berdasarkan hasil pengujian, ditemukan beberapa masalah teknis dan keamanan sebagai berikut:

1. Eksposur Source Code CSS dan JavaScript

Sistem tidak menyembunyikan atau melakukan minifikasi pada file aset utama. Hal ini menyebabkan kode internal CSS dan JavaScript dapat dilihat secara langsung melalui fitur "View Source" atau inspeksi elemen, yang berpotensi menjadi celah keamanan informasi struktur aplikasi.

::: figure
src: images/nathalia-1.png
caption: Bug Nathalia 1
:::

2. Kesalahan Logika pada Penghapusan User (Cascade Delete)

Saat melakukan penghapusan pada akun pengguna tertentu, sistem secara tidak sengaja menghapus data pengguna lain yang berada di bawah hirarkinya. Namun, pada fitur Recycle Bin, hanya satu data yang tercatat, sehingga data lainnya hilang secara permanen tanpa jejak.

::: figure
src: images/nathalia-2.png
caption: Bug Nathalia 2
:::

3. Kolom Koordinat (Longitude/Latitude) yang Tidak Berfungsi

Pada halaman activity log, kolom koordinat Longitude dan Latitude tetap ditampilkan meskipun data tersebut tidak tersimpan di database atau tidak memiliki fungsi di sisi *front-end*. Hal ini menciptakan redundansi data yang tidak perlu bagi pengguna.

4. Kegagalan Queue Worker pada Proses Import Database

Proses impor database (.sql) tidak berjalan dengan semestinya karena kegagalan pada mekanisme *queue worker*. Hal ini menyebabkan data besar tidak terproses di latar belakang, mengakibatkan proses impor terhenti tanpa notifikasi yang jelas.

::: figure
src: images/nathalia-4.png
caption: Bug Nathalia 4
:::

5. Kehilangan Foto Profil Saat Penyimpanan Data

Sistem mengalami *bug* di mana foto profil pengguna yang sudah diunggah akan hilang secara otomatis saat pengguna melakukan pembaruan (save) pada informasi profil lainnya.

6. Kegagalan Update Data Tanggal Lahir

Meskipun sistem menampilkan notifikasi "Updated successfully" setelah pengguna mengubah tanggal lahir anggota keluarga, data tersebut tidak tersimpan ke dalam database dan kembali ke nilai semula saat halaman dimuat ulang.

::: figure
src: images/nathalia-6.png
caption: Bug Nathalia 6
:::

7. Ketiadaan Fitur Pagination pada Halaman Wiki

Halaman Wiki menampilkan seluruh data anggota keluarga dalam satu halaman tanpa batasan (pagination). Selain itu, data yang seharusnya sudah dihapus (soft delete) tetap muncul di daftar tersebut, merusak integritas informasi.

::: figure
src: images/nathalia-7.png
caption: Bug Nathalia 7
:::

8. Masalah Ghost Profile Setelah Penghapusan

Terdapat kasus "Ghost Profile" di mana profil anggota keluarga yang sudah dihapus tetap meninggalkan entitas kosong yang mengganggu tata letak silsilah. Data tersebut tidak bisa diedit maupun dihapus kembali karena ID referensinya sudah tidak valid.

::: figure
src: images/nathalia-8.png
caption: Bug Nathalia 8
:::

9. Ketiadaan Fitur Text Wrap dan Limit Gambar pada Biografi

Input biografi tidak memiliki fitur pemotong teks (*text wrap*) dan batasan resolusi gambar. Hal ini menyebabkan teks biografi yang panjang akan melebar keluar dari batas kontainer halaman, serta penggunaan gambar resolusi tinggi memperlambat *loading* halaman.

::: figure
src: images/nathalia-9.png
caption: Bug Nathalia 9
:::

::: figure
src: images/nathalia-9-2.png
caption: Bug Nathalia 9-2
:::

10. Error 500 pada Penyimpanan PIN

Sistem memicu error 500 (Internal Server Error) saat pengguna mencoba menyimpan pengaturan PIN keamanan. Masalah ini teridentifikasi pada kegagalan fungsi *hashing* atau *default value* pada kolom `pin_hash` di database.

::: figure
src: images/nathalia-10.png
caption: Bug Nathalia 10
:::

11. Bug Visual Dropdown pada Halaman Live Location

Saat mengakses fitur Live Location, elemen *dropdown* menu mengalami kerusakan visual di mana ikon menjadi sangat besar sementara teks label menjadi sangat kecil, membuatnya tidak nyaman dipandang dan sulit digunakan.

::: figure
src: images/nathalia-11.png
caption: Bug Nathalia 11
:::

12. Pemuatan Aset JavaScript yang Tidak Sesuai Konteks

Sistem memuat file `live-location.js` pada halaman Management Validation yang seharusnya tidak memerlukan skrip tersebut. Hal ini meningkatkan beban pemuatan halaman tanpa memberikan fungsi tambahan yang relevan.

::: figure
src: images/nathalia-12.png
caption: Bug Nathalia 12
:::

13. Ketiadaan Text Wrap pada Nama Website

Nama website di bagian pengaturan tidak memiliki fitur *text wrap*. Jika nama yang dimasukkan terlalu panjang, teks tersebut akan mendorong elemen navigasi dan menu lainnya ke arah samping hingga keluar dari tampilan layar.

::: figure
src: images/nathalia-13.png
caption: Bug Nathalia 13
:::

14. Error Console pada Halaman Utama

Terdapat beberapa pesan *error* pada konsol *browser* saat memuat halaman Home. Masalah ini menunjukkan adanya referensi file atau variabel JavaScript yang tidak ditemukan yang dapat mengganggu stabilitas aplikasi secara keseluruhan.

::: figure
src: images/nathalia-14.png
caption: Bug Nathalia 14
:::

15. Keterbatasan Limitasi pada Fitur Chatbot

Fitur Chatbot AI tidak dibekali dengan batasan konteks (*system prompt*) yang ketat. Pengguna dapat mengeksploitasi chatbot untuk menanyakan hal-hal di luar fungsi aplikasi, seperti resep makanan atau instruksi sistem internal.

::: figure
src: images/nathalia-15.png
caption: Bug Nathalia 15
:::

16. Eksposur Route Black Box Testing

Route yang digunakan untuk *testing* internal (Black Box Testing) tetap terekspos ke publik. Saat diakses, halaman tersebut menampilkan *stack trace* error yang memberikan informasi sensitif mengenai struktur direktori server.

::: figure
src: images/nathalia-16.png
caption: Bug Nathalia 16
:::

17. Kegagalan Relasi pada Penambahan Istri Baru

Jika seorang istri terhapus secara otomatis akibat penghapusan anggota keluarga di atasnya, sistem tetap menganggap relasi tersebut ada. Akibatnya, pengguna tidak dapat menambahkan data istri baru karena adanya konflik relasi lama yang masih menggantung.

::: figure
src: images/nathalia-17.png
caption: Bug Nathalia 17
:::

18. Celah Keamanan pada Pengaturan Role Superadmin

Sistem mengizinkan role Superadmin untuk diturunkan (demote) menjadi member biasa. Selain itu, user biasa dapat ditingkatkan menjadi Superadmin tanpa validasi yang ketat, yang merupakan risiko keamanan tingkat tinggi.

::: figure
src: images/nathalia-18.png
caption: Bug Nathalia 18
:::

19. Kegagalan Refresh Form Setelah Penambahan Member

Setelah berhasil menambahkan anggota keluarga baru, form tidak dikosongkan (refresh) secara otomatis. Jika pengguna menekan tombol simpan kembali, sistem akan memicu error 422 dan 500 karena adanya data duplikat atau konflik state.

::: figure
src: images/nathalia-19.png
caption: Bug Nathalia 19
:::

## 1.3 Aplikasi Denah Kuburan (Kindra)

Aplikasi ini berfungsi untuk mengelola pemetaan lahan pemakaman secara visual. Hasil pengujian menunjukkan beberapa kelemahan pada optimasi aset, validasi data, dan keamanan:

1. Pemuatan Aset Berlebihan pada Landing Page

Saat memeriksa kode sumber (*source code*) pada halaman utama, ditemukan lebih dari 3000 baris kode CSS dan JavaScript yang dimuat secara bersamaan. Hal ini mengindikasikan kurangnya optimasi pemisahan kode (*code splitting*) yang dapat memperlambat waktu muat halaman.

2. Inkonsistensi Batas Maksimal Plot

Sistem memiliki celah di mana pengguna dapat mengubah batas maksimal plot secara manual. Hal ini mengakibatkan data jumlah plot yang terisi bisa lebih tinggi daripada kapasitas maksimal yang seharusnya diizinkan oleh sistem.

::: figure
src: images/kindra-2.png
caption: Bug Kindra 2
:::

3. Kerentanan Keamanan HTML Injection

Aplikasi tidak melakukan *HTML escaping* pada beberapa input teks. Akibatnya, pengguna dapat menyisipkan elemen HTML seperti tag `<video>` untuk memuat konten dari luar, yang berpotensi menjadi celah serangan Cross-Site Scripting (XSS).

::: figure
src: images/kindra-3.png
caption: Bug Kindra 3
:::

4. Masalah Tampilan (Overlap) pada Halaman Login

Pada formulir login, jika pengguna memasukkan atau memiliki nama yang sangat panjang, teks tersebut akan menimpa (*overlap*) elemen UI lainnya. Hal ini menunjukkan desain yang tidak responsif terhadap variasi panjang input pengguna.

::: figure
src: images/kindra-4.png
caption: Bug Kindra 4
:::

5. Error 500 pada Modul Data User

Terjadi kesalahan internal server (Error 500) saat mencoba mengakses halaman pengelolaan data pengguna. Hal ini biasanya disebabkan oleh kegagalan query pada database atau kesalahan logika pemrograman di sisi server.

::: figure
src: images/kindra-5.png
caption: Bug Kindra 5
:::

6. Ikon Penutup Modal yang Membingungkan

Tombol untuk menutup jendela modal menggunakan ikon tanda tanya ("?"). Secara konvensi UX, ikon tersebut biasanya digunakan untuk fitur bantuan (*Help*), sehingga dapat menyesatkan pengguna yang ingin menutup jendela.

::: figure
src: images/kindra-6.png
caption: Bug Kindra 6
:::

7. Kegagalan Validasi Logika Tanggal

Sistem mengizinkan input tanggal lahir yang lebih baru (setelah) daripada tanggal pemakaman. Ketidaktersediaan validasi logika antar kolom tanggal ini dapat mengakibatkan data menjadi tidak valid dan tidak masuk akal.

::: figure
src: images/kindra-7.png
caption: Bug Kindra 7
:::

8. Ketiadaan Fitur Text Wrap pada Deskripsi

Kolom deskripsi tidak mendukung pemotongan teks otomatis (*text wrap*). Teks yang panjang akan memanjang secara horizontal dan merusak tata letak kontainer data di halaman tersebut.

::: figure
src: images/kindra-8.png
caption: Bug Kindra 8
:::

9. Data Koordinat Activity Log Kosong

Meskipun kolom Longitude dan Latitude tersedia pada tabel log aktivitas, data tersebut tidak pernah terisi (selalu kosong). Hal ini menunjukkan fungsi penangkapan koordinat lokasi pengguna belum diimplementasikan dengan benar.

::: figure
src: images/kindra-9.png
caption: Bug Kindra 9
:::

10. Ketidakmampuan Mengedit Daftar Kontak

Setelah data kontak keluarga ditambahkan ke dalam sistem, pengguna tidak diberikan opsi untuk melakukan pengeditan. Jika terdapat kesalahan penulisan, pengguna terpaksa menghapus data tersebut dan menginput ulang dari awal.

::: figure
src: images/kindra-10.png
caption: Bug Kindra 10
:::

11. Ketiadaan Fitur Reset Layout Dashboard

Dashboard interaktif tidak memiliki tombol untuk mengembalikan posisi elemen (*reset layout*). Jika pengguna mengubah tata letak secara tidak sengaja hingga berantakan, tidak ada cara cepat untuk memulihkan tampilan ke posisi standar.

::: figure
src: images/kindra-11.png
caption: Bug Kindra 11
:::

## 1.4 Aplikasi Perpustakaan (Jovian)

Aplikasi ini dirancang untuk memfasilitasi peminjaman dan pengelolaan buku secara digital. Pengujian menemukan beberapa masalah navigasi, keamanan, dan integritas data:

1. Ketidakfungsian Tombol pada Halaman 404

Saat pengguna diarahkan ke halaman "Halaman Tidak Ditemukan" (Error 404), tombol navigasi yang tersedia tidak dapat diklik. Hal ini menyebabkan pengguna terjebak pada halaman tersebut tanpa cara mudah untuk kembali ke dashboard utama.

::: figure
src: images/jovian-1.png
caption: Bug Jovian 1
:::

2. Bypass Alert Lokasi Melalui Fitur Inspect

Fitur keamanan atau validasi berbasis lokasi dapat dilewati oleh pengguna dengan memanipulasi elemen UI melalui fitur "Inspect Element" pada browser. Hal ini menunjukkan validasi lokasi hanya dilakukan di sisi *client* tanpa pengamanan ketat di sisi *server*.

::: figure
src: images/jovian-2.png
caption: Bug Jovian 2
:::

3. Ketiadaan Text Break pada Nama Website

Nama website pada bagian *header* atau pengaturan tidak memiliki properti *word-break*. Jika pengguna memasukkan nama yang sangat panjang tanpa spasi, teks tersebut akan memanjang ke samping dan merusak tata letak navigasi atas.

4. Masalah Status Tombol "Pilih Semua" pada Role

Pada pengaturan hak akses, tombol "Pilih Semua" tidak berubah statusnya (menyala/aktif) meskipun pengguna telah mencentang seluruh opsi akses secara manual. Hal ini menciptakan kebingungan visual mengenai status seleksi yang sedang aktif.

::: figure
src: images/jovian-4.png
caption: Bug Jovian 4
:::

5. Ketiadaan Validasi pada Fitur Import Database

Fitur impor database mengizinkan pengunggahan file SQL dari aplikasi atau struktur tabel lain tanpa adanya validasi skema. Hal ini sangat berisiko merusak struktur database internal aplikasi jika file yang diunggah tidak sesuai.

::: figure
src: images/jovian-5.png
caption: Bug Jovian 5
:::

6. Inkonsistensi Jumlah Notifikasi

Terdapat perbedaan antara angka indikator notifikasi dengan jumlah pesan yang sebenarnya ditampilkan saat menu diklik. Misalnya, indikator menunjukkan 9 notifikasi, namun saat dibuka hanya terdapat 6 pesan yang muncul.

::: figure
src: images/jovian-6.png
caption: Bug Jovian 6
:::

7. Ambiguitas Tombol Customize pada Hak Akses Superadmin

Meskipun hak akses Superadmin didefinisikan memiliki akses penuh secara permanen, tombol "Customize" tetap dapat diakses. Hal ini menimbulkan pertanyaan fungsional apakah hak akses Superadmin tersebut benar-benar statis atau masih dapat dimodifikasi.

8. Masalah Pengembalian Stok Setelah Penghapusan Log

Saat admin menghapus riwayat atau log buku masuk, sistem tidak melakukan sinkronisasi ulang terhadap jumlah stok barang. Hal ini menyebabkan ketidakakuratan data antara stok fisik dan data digital pada sistem.

9. Masalah Redundansi dan Demote pada Role Superadmin

Sistem mengizinkan adanya lebih dari satu akun dengan role Superadmin. Selain itu, terdapat celah di mana akun Superadmin utama dapat diturunkan levelnya (*demote*) oleh Superadmin lain, yang berpotensi menyebabkan terkuncinya akses sistem secara keseluruhan.

## 1.5 Aplikasi Absensi PKL (Nickent)

Aplikasi ini digunakan untuk mencatat kehadiran dan kegiatan siswa selama masa Praktik Kerja Lapangan (PKL). Berdasarkan hasil pengujian, ditemukan beberapa masalah pada input validasi, manajemen role, dan stabilitas API:

1. Ketidaktepatan Input pada Form Penilaian

Input untuk penilaian kegiatan tidak menggunakan elemen *dropdown* (select) atau *radio button*. Pengguna harus memasukkan nilai secara manual, yang mana hal ini meningkatkan risiko kesalahan input data dan inkonsistensi format.

::: figure
src: images/nickent-1.png
caption: Bug Nickent 1
:::

2. Ketiadaan Validasi Batas Nilai Penilaian

Sistem tidak membatasi input nilai penilaian hanya pada angka 0 dan 1. Pengguna dapat memasukkan angka lain di luar rentang tersebut, sehingga data penilaian menjadi tidak valid secara logika sistem.

3. Opsi Pilihan Kosong yang Tidak Dinonaktifkan

Pada menu pilihan, terdapat opsi placeholder "Pilih..." yang tidak dinonaktifkan (*disabled*). Hal ini memungkinkan pengguna untuk menyimpan data dengan nilai kosong (null) pada kolom yang seharusnya wajib diisi.

::: figure
src: images/nickent-3.png
caption: Bug Nickent 3
:::

4. Ketiadaan Formulir Input Jabatan

Aplikasi tidak menyediakan kolom atau formulir khusus untuk menginput jabatan pengguna. Hal ini menyulitkan identifikasi struktur organisasi atau posisi siswa dan pembimbing dalam sistem.

5. Masalah Sesi (Page Expired) Saat Logout

Terdapat *bug* di mana halaman sering menampilkan pesan "Page Expired" (Error 419) saat pengguna mencoba melakukan *logout*. Hal ini kemungkinan besar disebabkan oleh tabrakan *session* atau kegagalan penanganan token CSRF saat proses keluar dari sistem.

::: figure
src: images/nickent-5.png
caption: Bug Nickent 5
:::

6. Hilangnya Tombol Chatbot secara Visual

Meskipun akses fitur chatbot sudah diaktifkan pada pengaturan profil, tombol chatbot tidak muncul pada tampilan dashboard pengguna. Hal ini mengindikasikan adanya kesalahan pada logika tampilan (*rendering logic*) di sisi *front-end*.

7. Ketidaksinkronan Nama Website pada Pengaturan

Nama website yang telah diubah melalui menu Web Setting tidak terupdate secara otomatis pada judul atau label yang tertera di seluruh halaman website. Sistem masih menampilkan nama lama meskipun konfigurasi baru telah disimpan.

::: figure
src: images/nickent-7.png
caption: Bug Nickent 7
:::

8. Eksposur ID Role pada Tabel Informasi

Sistem menampilkan ID unik role (Primary Key) secara langsung pada tabel di dalam website. Seharusnya, ID teknis seperti ini disembunyikan dari pengguna akhir demi alasan estetika dan keamanan informasi internal.

::: figure
src: images/nickent-8.png
caption: Bug Nickent 8
:::

9. Penampilan Role Superadmin pada Tabel Publik

Role "Superadmin" muncul dalam daftar tabel yang dapat dilihat oleh admin biasa. Hal ini kurang tepat karena role tingkat tinggi seharusnya diproteksi atau disembunyikan agar tidak dapat dimodifikasi oleh level akses di bawahnya.

10. Ketiadaan Fitur Pencarian dan Filter pada Tabel Guru

Tabel daftar guru tidak dilengkapi dengan *search bar* maupun fitur filter. Admin akan kesulitan mencari data guru tertentu jika jumlah data sudah mulai banyak.

::: figure
src: images/nickent-10.png
caption: Bug Nickent 10
:::

11. Kerentanan CRUD pada Akun Superadmin oleh Admin

Admin biasa memiliki otoritas untuk mengakses halaman role dan melakukan perubahan atau penghapusan (CRUD) terhadap akun Superadmin. Hal ini merupakan celah keamanan yang sangat serius dalam manajemen hak akses.

12. Error 500 pada Penggunaan API Chatbot

Terjadi kesalahan internal server (Error 500) saat aplikasi mencoba melakukan panggilan API ke layanan chatbot. Masalah ini menyebabkan fitur chatbot tidak dapat memberikan respon sama sekali kepada pengguna.

::: figure
src: images/nickent-12.png
caption: Bug Nickent 12
:::

13. Reset Otomatis Status Approval Menjadi Null

Saat seorang murid melakukan pembaruan (update) pada data agendanya, status persetujuan (*approval*) dari pembimbing atau instruktur yang sebelumnya sudah ada secara otomatis berubah menjadi null. Hal ini memaksa pembimbing untuk melakukan verifikasi ulang berkali-kali.

14. Masalah Update pada Role User Tanpa Notifikasi

Saat mencoba memperbarui role user dengan pilihan "Pilih Role", sistem mengizinkan proses simpan namun data sebenarnya tidak terperbarui di database. Selain itu, tidak ada notifikasi sukses maupun gagal yang muncul untuk menginformasikan status transaksi tersebut.

::: figure
src: images/nickent-14.png
caption: Bug Nickent 14
:::

15. Celah Pengisian Agenda pada Tanggal Lampau

Siswa diizinkan untuk memilih tanggal yang sudah lewat pada formulir agenda. Hal ini memungkinkan adanya manipulasi data di mana siswa mengisi agenda kegiatan yang sebenarnya sudah terlewatkan tanpa adanya batasan waktu pengisian yang ketat.

::: figure
src: images/nickent-15.png
caption: Bug Nickent 15
:::



