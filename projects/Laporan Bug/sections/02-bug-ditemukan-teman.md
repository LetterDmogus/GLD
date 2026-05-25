---
title: "Bab 2: Bug yang Ditemukan Teman di Aplikasi Sendiri"
css: |
  h2, h3 {text-align:left}
---

# BAB 2
# BUG YANG DITEMUKAN PADA APLIKASI SENDIRI

Bab ini mendokumentasikan temuan bug pada Sistem Informasi Silsilah Keluarga yang dikembangkan oleh penulis. Temuan ini diperoleh melalui proses *peer-testing* yang dilakukan oleh rekan-rekan penguji.

## 2.1 Temuan Bug oleh Brian

1. Masalah Akses Halaman Wikipedia

Terdapat kendala teknis saat sistem mencoba memuat atau mengarahkan pengguna ke halaman rujukan Wikipedia eksternal. Hal ini mengakibatkan kegagalan navigasi atau tampilan halaman yang tidak sempurna.

::: figure
src: images/My-Bug/brian-1.jpeg
caption: Bug Brian 1
:::

2. Kegagalan Filter pada Log Aktivitas

Fungsi filter pada modul log aktivitas tidak memberikan respon yang sesuai saat kriteria pencarian diterapkan. Sistem tetap menampilkan seluruh data tanpa melakukan penyaringan berdasarkan input pengguna.

::: figure
src: images/My-Bug/brian-2.jpeg
caption: Bug Brian 2
:::

3. Masalah Visual Nama Panjang dan Karakter Limit

Sistem tidak memiliki batasan karakter (*character limit*) dan fitur *text wrapping* pada tampilan nama anggota keluarga. Nama yang terlalu panjang akan menimpa (*overlap*) kartu informasi lainnya, merusak tata letak silsilah secara keseluruhan.

::: figure
src: images/My-Bug/brian-3.jpeg
caption: Bug Brian 3
:::

4. Ketidakresponsifan Menu Sidebar pada Mobile

Setelah melakukan pembaruan sistem, menu "More" pada *sidebar* tampilan mobile menjadi tidak responsif. Pengguna kesulitan atau bahkan tidak dapat mengakses sub-menu yang tersembunyi di dalam kategori tersebut.

::: figure
src: images/My-Bug/brian-4.png
caption: Bug Brian 4
:::

5. Ketiadaan Breadcrumb pada Web Console

Halaman konsol administrasi tidak memiliki navigasi *breadcrumb*. Hal ini menyulitkan admin untuk melacak posisi halaman saat ini dan kembali ke kategori sebelumnya dengan cepat.

::: figure
src: images/My-Bug/brian-5.png
caption: Bug Brian 5
:::

6. Overflow Kontainer Album pada Tampilan Mobile

Daftar album foto pada perangkat mobile dapat melebar keluar dari batas kontainer utama jika memiliki judul yang panjang. Hal ini mengakibatkan tombol navigasi tambahan, seperti tombol "Tambah Foto", menjadi tidak terjangkau atau tidak terlihat.

::: figure
src: images/My-Bug/brian-6.png
caption: Bug Brian 6
:::

7. Masalah Fungsi Real-time pada Halaman Live Location

Meskipun halaman Live Location tersedia, sistem tidak menyediakan mekanisme teknis untuk mengambil atau memperbarui koordinat lokasi pengguna secara *live*. Data lokasi yang ditampilkan bersifat statis dan tidak dinamis.

8. Error 404 pada Fitur View Account di Live Location

Saat pengguna mencoba mengakses detail akun melalui halaman Live Location, sistem memberikan respon Error 404 (Not Found). Hal ini menunjukkan adanya kesalahan pada penulisan tautan (*URL mapping*) pada komponen tersebut.

::: figure
src: images/My-Bug/brian-8.png
caption: Bug Brian 8
:::

9. Validasi Tanggal Masa Depan pada Timeline Pribadi

Sistem mengizinkan pengguna untuk memasukkan tanggal di masa depan pada timeline riwayat hidup pribadi. Ketiadaan validasi rentang waktu ini menyebabkan integritas data sejarah anggota keluarga menjadi tidak logis.

::: figure
src: images/My-Bug/brian-9.jpg
caption: Bug Brian 9
:::

10. Kegagalan Proses Ekspor Gambar

Ditemukan banyak pesan kesalahan (*error*) saat pengguna mencoba menjalankan fitur ekspor silsilah ke dalam format gambar. Hal ini kemungkinan disebabkan oleh kegagalan proses *rendering* kanvas atau keterbatasan memori pada server.

::: figure
src: images/My-Bug/brian-10.jpg
caption: Bug Brian 10
:::

11. Celah Keamanan Penghapusan Diri Sendiri dan Relasi Terhubung

Terdapat celah logika di mana seorang Admin dapat menghapus akunnya sendiri melalui sistem. Selain itu, penghapusan tersebut dapat memicu hilangnya data relasi yang terhubung (seperti istri atau orang tua) secara tidak sengaja.

::: figure
src: images/My-Bug/brian-11.jpg
caption: Bug Brian 11
:::

12. Bug Navigasi pada Tombol Lihat Leluhur di Dashboard

Tombol "Lihat Leluhur" pada dashboard mengalami kesalahan navigasi. Alih-alih menampilkan silsilah leluhur secara spesifik, sistem justru mengarahkan pengguna kembali ke tampilan silsilah umum tanpa filter yang tepat.

::: figure
src: images/My-Bug/brian-12.jpg
caption: Bug Brian 12
:::

13. Error 503 pada Halaman Activity Log

Halaman log aktivitas sesekali memicu Error 503 (Service Unavailable). Hal ini mengindikasikan beban kerja database yang terlalu tinggi atau kegagalan koneksi saat sistem mencoba menarik data log yang berjumlah besar.

::: figure
src: images/My-Bug/brian-13.jpg
caption: Bug Brian 13
:::

14. Kesalahan Ikon pada Logo Sosial Media yang Tidak Ditemukan

Jika sistem gagal memuat logo platform sosial media tertentu, tampilan akan menampilkan ikon error mentah alih-alih menampilkan gambar *placeholder* standar yang lebih rapi.

::: figure
src: images/My-Bug/brian-14.jpg
caption: Bug Brian 14
:::

15. Inkonsistensi Proteksi User Management

Fitur perlindungan akun masih memiliki celah yang memungkinkan pengguna untuk menghapus akun mereka sendiri melalui modul User Management, yang seharusnya diproteksi untuk mencegah penguncian akses tak sengaja.

16. Kegagalan Penyimpanan Data Biografi

Setelah pengguna mengetik dan menekan tombol simpan pada modul biografi, data tersebut seringkali tidak tersimpan ke database. Informasi yang telah diketik akan hilang saat halaman dimuat ulang.

## 2.2 Temuan Bug oleh James

1. Kurangnya Validasi Format pada Input Nomor Telepon

Input nomor telepon pada pengaturan profil masih menerima karakter huruf dan simbol. Seharusnya, kolom ini hanya mengizinkan karakter numerik dengan validasi format nomor telepon yang benar.

2. Ketidakfungsian Tombol Detail pada Activity Log

Tombol untuk melihat rincian aktivitas pada tabel log tidak memberikan respon apapun saat diklik, sehingga admin tidak dapat melihat detail perubahan data yang terjadi.

## 2.3 Temuan Bug oleh Nicolas

1. Duplikasi Nama Album

Sistem tidak melakukan pengecekan keunikan nama album. Pengguna dapat membuat beberapa album dengan nama yang identik, yang dapat membingungkan dalam pengelolaan galeri foto keluarga.

::: figure
src: images/My-Bug/nicolas-1.jpg
caption: Bug Nicolas 1
:::

2. Kegagalan Sinkronisasi Search Bar Dashboard dengan Silsilah

Fitur pencarian anggota keluarga pada dashboard utama tidak berfungsi sebagaimana mestinya. Hasil pencarian tidak teraplikasi saat pengguna diarahkan ke halaman silsilah (/tree).

::: figure
src: images/My-Bug/nicolas-2.jpg
caption: Bug Nicolas 2
:::

3. Masalah Status Acara yang Selalu "Dalam Rencana"

Status acara keluarga tetap tertulis "Dalam Rencana" meskipun tanggal pelaksanaan acara tersebut sudah terlewati. Sistem tidak memiliki logika otomatis untuk mengubah status acara berdasarkan waktu server.

::: figure
src: images/My-Bug/nicolas-3.jpg
caption: Bug Nicolas 3
:::

4. Kehilangan Data Alamat pada Form Edit Anggota

Saat pengguna melakukan pengeditan data anggota pada halaman silsilah, kolom alamat seringkali tampil kosong meskipun data tersebut sebenarnya ada dan tampil pada panel informasi anggota.

::: figure
src: images/My-Bug/nicolas-4.jpg
caption: Bug Nicolas 4
:::

5. Keharusan Refresh Manual Setelah Update Data

Setiap kali pengguna melakukan pembaruan data anggota, perubahan tersebut tidak langsung tercermin pada *popup* edit. Pengguna harus melakukan *refresh* halaman secara manual untuk melihat data yang sudah diperbarui.

6. Kesalahan Logika Status Kelahiran

Sistem terkadang memberikan label status "Belum Lahir" pada profil anggota keluarga secara acak atau tidak sesuai dengan data tanggal lahir yang sebenarnya.

::: figure
src: images/My-Bug/nicolas-6.jpg
caption: Bug Nicolas 6
:::

7. Masalah Teknis pada Fitur Forgot Password

Fitur pemulihan kata sandi memicu pesan kesalahan teknis saat diakses. Hal ini menghambat pengguna yang kehilangan akses untuk memulihkan akun mereka secara mandiri.

::: figure
src: images/My-Bug/nicolas-7.jpg
caption: Bug Nicolas 7
:::

## 2.4 Temuan Bug oleh Hendrik

1. Error pada Spam Klik Tombol Admin/Wafat

Sistem memicu kesalahan (*error*) jika pengguna melakukan klik secara cepat dan berulang (*spam click*) pada tombol "Jadikan Admin" atau "Tandai Wafat". Hal ini disebabkan oleh penanganan permintaan asinkron yang tidak sinkron.

::: figure
src: images/My-Bug/hendrik-1.jpeg
caption: Bug Hendrik 1
:::

2. Overflow Deskripsi Acara pada Tabel

Teks deskripsi acara keluarga tidak memiliki batasan tampilan, sehingga teks yang panjang akan melewati batas garis tabel dan merusak visualisasi data laporan.

::: figure
src: images/My-Bug/hendrik-2.jpeg
caption: Bug Hendrik 2
:::

## 2.5 Temuan Bug oleh Nickent

1. Kesalahan Posisi Simbol Chevron pada Filter

Ikon/simbol chevron pada menu filter di setiap tabel muncul di luar kotak yang seharusnya. Hal ini merupakan *bug* visual pada CSS *styling* komponen tabel.

2. Duplikasi Data pada CRUD Sosial Media

Modul pengelolaan sosial media mengizinkan adanya data nama platform yang duplikat. Tidak adanya validasi keunikan nama menyebabkan redundansi informasi pada profil anggota.

3. Masalah Tampilan Terpotong pada Mobile

Beberapa komponen UI utama seperti kalender, tabel manajemen anggota, modal tambah akun, dan log aktivitas terpotong pada tampilan mobile. Elemen-elemen tersebut tidak dapat digeser (*scrollable*), sehingga sebagian informasi tidak dapat diakses.

::: figure
src: images/My-Bug/nickent-3.jpeg
caption: Bug Nickent 3
:::

4. Kesalahan Profil dan Akurasi Respon Chatbot

Foto profil chatbot seringkali mengalami kegagalan muat. Selain itu, chatbot gagal mengenali atau memberikan jawaban yang akurat mengenai data anggota keluarga yang sebenarnya tersedia di dalam sistem.

## 2.6 Temuan Bug oleh Jovian

1. Kerentanan Cross-Site Scripting (XSS) pada Form Surat

Input subjek pada modul surat (/letters) tidak melakukan sanitasi terhadap tag HTML. Pengguna dapat memasukkan skrip berbahaya seperti `<script>alert('xss')</script>` yang dapat dieksekusi oleh browser.

2. Kegagalan Memuat Foto pada Galeri Detail

Beberapa foto di dalam album galeri tidak muncul dan hanya menampilkan kotak abu-abu kosong. Hal ini menunjukkan adanya kegagalan referensi path gambar atau proses *thumbnailing* yang tidak sempurna.

3. Ketidakfungsian Ikon Edit pada Detail Acara

Tombol edit yang direpresentasikan dengan ikon gear pada detail acara keluarga tidak memberikan respon atau fungsi apapun saat diklik oleh pengguna.

4. Ketiadaan Konfirmasi pada Perubahan Permission Role

Sistem langsung menyimpan perubahan izin (*permission*) role tanpa adanya jendela konfirmasi tambahan. Hal ini meningkatkan risiko kesalahan konfigurasi hak akses akibat klik yang tidak disengaja.

5. Ketidakkonsistenan Bahasa pada Antarmuka (UI)

Terdapat campuran penggunaan bahasa Indonesia dan Inggris pada beberapa bagian UI, seperti tulisan “hours from now”. Hal ini mengurangi tingkat profesionalitas dan kenyamanan penggunaan aplikasi.

6. Masalah Responsivitas Kalender dan Tabel pada Mobile

Komponen kalender dan berbagai tabel manajemen data terpotong saat dibuka melalui perangkat mobile dan tidak mendukung fungsi geser (*horizontal scroll*).

7. Kegagalan Logika Pencarian pada Chatbot AI

Chatbot AI seringkali memberikan jawaban "Data tidak ditemukan" saat ditanya mengenai informasi anggota keluarga yang secara faktual terdaftar di dalam database.

## 2.7 Temuan Bug oleh Nathalia

1. Penggunaan Variabel Mentah pada Title Website

Judul website (*browser title*) masih menampilkan nama variabel mentah `${APP_NAME}` alih-alih menampilkan nama aplikasi yang sebenarnya dari konfigurasi lingkungan.

2. Error 404 pada Modal Hapus User Akibat Spam Klik

Jika pengguna melakukan klik berulang pada tombol konfirmasi hapus di modal manajemen user, sistem akan mengarahkan pengguna ke halaman Error 404.

3. Pesan Kesalahan Validasi Role yang Tidak Tepat

Muncul pesan kesalahan "The Selected Role Is Invalid" saat pengguna mencoba melakukan pengeditan pada data user, meskipun pilihan role yang diambil berasal dari opsi yang disediakan sistem.

4. Ketidakfungsian Tombol Delete pada Sosial Media

Tombol hapus pada modul pengelolaan sosial media (/admin/social-medias) sama sekali tidak berfungsi, sehingga admin tidak dapat membersihkan data sosial media yang tidak valid.

5. Kehilangan Foto pada Pengaturan Landing Page

Foto-foto rujukan pada bagian pengaturan *landing page* (Wise Tree) tampil kosong atau hilang, sehingga admin tidak dapat meninjau visualisasi halaman utama sebelum diterbitkan.

6. Kegagalan Ekspor PDF pada Halaman Wiki

Sistem memicu kesalahan teknis saat pengguna mencoba menjalankan fitur ekspor ke format PDF melalui halaman Wikipedia anggota keluarga.

7. Kesalahan Tautan pada Halaman Kebijakan dan Penyangkalan

Tautan untuk Kebijakan Privasi, Wikipedia, dan Penyangkala (*Disclaimer*) secara keliru mengarah ke halaman yang tidak relevan (kue stroberi), menunjukkan adanya kesalahan fatal pada pemetaan *link* internal.

## 2.8 Temuan Bug oleh Jonathan

1. Pemotongan Teks pada Kolom Log Aktivitas

Deskripsi aktivitas pada kolom log terpotong secara visual sebelum teks tersebut selesai. Hal ini menyulitkan pemantauan riwayat perubahan data secara lengkap.

::: figure
src: images/My-Bug/jonathan-1.jpeg
caption: Bug Jonathan 1
:::

## 2.9 Temuan Bug oleh Bryan

1. Masalah Visual Overlay pada Modal

Saat sebuah modal dibuka, *sidebar* tidak ikut menjadi gelap bersama sisa halaman lainnya. Hal ini merusak fokus visual pengguna dan konsistensi efek *overlay* pada aplikasi.

2. Ketiadaan Input Waktu pada Acara Keluarga

Meskipun sistem menampilkan waktu mulai acara pada daftar, tidak tersedia kolom input waktu pada formulir pembuatan acara bagi admin, dan hanya tanggal.

3. Error 500 pada Fitur Reset Password

Penggunaan fitur reset kata sandi pengguna memicu Error 500 (Internal Server Error) pada sisi server, menghambat proses pemulihan akses akun secara manual.

4. Kesalahan Logika Penentuan Waktu Kematian

Sistem memberikan keterangan "Meninggal tahun lalu" untuk anggota keluarga yang tercatat wafat pada hari yang sama dengan waktu penginputan. Hal ini merupakan kesalahan perhitungan selisih waktu pada sistem.

5. Kesalahan Warna Garis Penghubung pada Single Parent

Garis penghubung antara orang tua dan anak berwarna merah jika anak tersebut hanya memiliki satu orang tua yang terdaftar (*single parent*). Penggunaan warna merah biasanya melambangkan error, sehingga pemberian warna ini dapat menyesatkan persepsi pengguna.

## 2.10 Temuan Bug oleh Jeslyn

1. Kegagalan Pembuatan Akun Baru

Terjadi kesalahan sistem saat admin mencoba membuat akun pengguna baru melalui modul manajemen user. Akun tidak berhasil dibuat dan sistem menampilkan pesan error yang tidak spesifik.

::: figure
src: images/My-Bug/jeslyn-1.jpeg
caption: Bug Jeslyn 1
:::

2. Masalah Layar Putih (White Screen) pada Timeline Sejarah

Saat mengakses halaman timeline sejarah, layar berubah menjadi putih total tanpa adanya elemen apapun yang dimuat. Pengguna harus melakukan *reload* untuk kembali ke dashboard utama.