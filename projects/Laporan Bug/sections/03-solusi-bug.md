---
title: "Bab 3: Solusi Bug yang Ditemukan Teman"
css: |
  h2, h3 {text-align:left}
---

# BAB 3
# SOLUSI BUG YANG DITEMUKAN TEMAN

Bab ini menguraikan langkah-langkah perbaikan yang telah dilakukan untuk mengatasi temuan bug yang didokumentasikan pada Bab 2. Perbaikan difokuskan pada penguatan validasi, perbaikan logika bisnis, dan optimasi antarmuka pengguna.

## 3.1 Solusi Perbaikan atas Temuan Brian

1. Perbaikan Rendering Wikipedia

Kesalahan JavaScript pada proses rendering halaman Wikipedia telah diperbaiki. Sistem kini mampu memproses dan menampilkan konten rujukan eksternal dengan stabil dan tanpa error.

2. Optimasi Filter Log Aktivitas

Filter pada modul log aktivitas telah diperbarui menggunakan parameter pencarian nama dan IP address yang lebih spesifik, memastikan hasil penyaringan data lebih akurat.

3. Penerapan Text Wrap Global

Fitur *text wrap* telah diterapkan pada seluruh elemen antarmuka yang menampilkan teks dinamis. Hal ini mencegah terjadinya *overlap* teks pada kartu informasi anggota meskipun input memiliki karakter yang sangat panjang.

4. Perbaikan Posisi Popup Menu

Arah munculnya *popup menu* telah diubah menjadi arah atas (*upward*) untuk menghindari elemen menu keluar dari batas layar pada perangkat dengan resolusi tertentu.

5. Penambahan Breadcrumb Administrasi

Navigasi *breadcrumb* dengan label "Web Console" telah ditambahkan pada halaman administrasi untuk memudahkan pelacakan posisi halaman dan meningkatkan pengalaman navigasi admin.

6. Optimasi Tampilan Album dan Deskripsi

Penerapan fitur *text wrap* juga dilakukan pada nama album dan kolom deskripsi agar tampilan galeri tetap rapi dan informatif di berbagai ukuran layar.

7. Implementasi Tombol Update Lokasi

Tombol pembaruan lokasi telah ditambahkan pada fitur pemetaan, memungkinkan sistem untuk menangkap dan memperbarui koordinat lokasi pengguna secara manual.

8. Perbaikan Pemetaan Route Wikipedia

Kesalahan tautan pada fitur Live Location telah diperbaiki dengan mengarahkan *route* navigasi ke ID Wikipedia yang benar.

9. Validasi Rentang Waktu Timeline

Sistem kini dilengkapi dengan validasi input tanggal yang membatasi pengisian hanya untuk waktu lampau dan hari ini, mencegah adanya data riwayat masa depan yang tidak logis.

10. Perbaikan Mekanisme Fetch Gambar

Masalah teknis saat pengambilan (*fetching*) data gambar telah diselesaikan dengan mengoptimalkan protokol komunikasi antara *front-end* dan server penyimpanan.

11. Validasi Keamanan Relasi dan Penghapusan

Sistem kini menampilkan pesan peringatan (*alert*) dan memblokir proses jika terdapat relasi penghapusan yang mengarah pada akun admin itu sendiri.

12. Migrasi Fitur Pencarian Cerdas

Fitur lihat leluhur yang lama telah dihapus dan digantikan dengan sistem *Smart Search* yang lebih modern, efisien, dan terintegrasi langsung pada dashboard utama.

13. Restrukturisasi Sistem Role

Arsitektur database untuk sistem role telah diperbaiki untuk menangani referensi dari dua tabel yang berbeda (`employer` dan `family_member`) secara sinkron.

14. Implementasi Ikon Placeholder Lucide

Ikon error standar HTML telah digantikan dengan ikon tanda tanya yang lebih estetis dari pustaka *Lucide Icon* untuk menangani kegagalan pemuatan logo sosial media.

15. Proteksi Akun Admin pada Manajemen User

Tombol hapus pada akun admin sendiri telah dihilangkan dan sistem proteksi ditambahkan agar akun tersebut tidak terpengaruh oleh fitur hapus massal (*bulk delete*).

16. Perbaikan Sinkronisasi Data Biografi

Logika penyimpanan data pada modul biografi telah diperbaiki. Sinkronisasi antara nama field di *front-end* dan *back-end* kini sudah selaras, memastikan data tersimpan dengan benar ke database.

## 3.2 Solusi Perbaikan atas Temuan James

1. Penggunaan Input Telepon dengan Validasi

Tipe input nomor telepon telah diganti menjadi format numerik khusus disertai dengan validasi ketat di sisi *back-end* untuk mencegah masuknya karakter non-angka.

2. Resolusi Error Otomatis pada Detail Log

Masalah pada tombol detail log aktivitas merupakan dampak dari *bug* sistem lain. Dengan selesainya perbaikan pada sistem utama, fungsi tombol ini kembali normal secara otomatis.

## 3.3 Solusi Perbaikan atas Temuan Nicolas

1. Implementasi Constraint Unique pada Judul Acara

Database kini menerapkan aturan *Unique Constraint* pada kolom judul acara keluarga untuk mencegah adanya duplikasi data acara yang identik.

2. Perbaikan Navigasi Filter Nama

Tautan pencarian pada dashboard telah dialihkan dari halaman silsilah (/tree) ke halaman Wikipedia anggota yang memiliki dukungan filter nama secara penuh.

3. Kategorisasi Status Acara Keluarga

Sistem kini memiliki logika otomatis untuk membagi daftar acara ke dalam tiga kategori: Acara Lampau, Acara Berlangsung, dan Acara Mendatang berdasarkan waktu server.

4. Standarisasi Format Nama Lokasi

Sistem *back-end* kini menyimpan data lokasi menggunakan nama daerah lengkap, bukan singkatan, sehingga proses pengolahan data untuk tampilan di *front-end* menjadi lebih akurat.

5. Implementasi Auto-Refresh Form

Fitur penyegaran formulir otomatis telah ditambahkan setelah pengguna melakukan proses penambahan atau pembaruan data anggota, memastikan status data selalu terbaru.

6. Perbaikan Logika Perhitungan Umur

Logika pengecekan umur telah diperbaiki. Sistem kini mampu menangani anggota keluarga yang baru lahir dengan keterangan waktu yang lebih akurat menggunakan fungsi *DiffForHumans*.

7. Sinkronisasi Referensi Email User

Masalah pada pemulihan kata sandi telah diperbaiki dengan memperbarui logika pengambilan data email agar merujuk pada tabel pengguna yang tepat di versi terbaru aplikasi.

## 3.4 Solusi Perbaikan atas Temuan Hendrik

1. Stabilisasi Kolom Database Activity Log

Masalah error pada penulisan log aktivitas telah diatasi dengan mengubah status kolom Longitude (lng) dan Latitude (ltd) menjadi *NOT NULL* dengan nilai default, menjaga integritas query logging.

2. Penerapan Text Wrap pada Deskripsi Acara

Tata letak tabel acara kini sudah terlindungi dari kerusakan visual berkat penerapan fitur pemotong teks otomatis pada kolom deskripsi.

## 3.5 Solusi Perbaikan atas Temuan Nickent

1. Perbaikan Dimensi Navigasi Pagination

Lebar (*width*) dari tombol-tombol navigasi halaman telah disesuaikan agar tetap proporsional dan tidak keluar dari batas kontainer tabel.

2. Validasi Keunikan Nama Sosial Media

Sistem kini memastikan setiap jenis platform sosial media yang ditambahkan bersifat unik di dalam database untuk menghindari redundansi informasi.

3. Optimasi Responsivitas Mobile

Beberapa komponen UI yang sebelumnya terpotong pada layar kecil telah dioptimalkan lebar dan skalanya agar lebih fleksibel dan *mobile-friendly*.

4. Pembaruan Visual dan Logika Chatbot

Foto profil chatbot telah digantikan dengan ikon Lucide yang lebih stabil. Selain itu, agen AI telah dilatih ulang untuk memberikan respon instan berdasarkan data faktual yang ada di sistem.

## 3.6 Solusi Perbaikan atas Temuan Jovian

1. Implementasi Escaping JavaScript

Celah keamanan XSS pada modul surat telah ditutup dengan menerapkan fungsi *escaping* pada seluruh input teks sebelum ditampilkan kembali di halaman.

2. Optimasi Proxy Gambar Eksternal

Mekanisme pengambilan gambar dari server eksternal telah diperbaiki, memastikan seluruh foto di dalam galeri dapat dimuat dengan sempurna tanpa kendala akses.

3. Perbaikan Sinkronisasi Load Modal

Kesalahan logika pada saat pemuatan (*loading*) jendela modal telah diperbaiki di sisi JavaScript, memastikan elemen modal muncul dengan data yang lengkap.

4. Penambahan Dialog Konfirmasi

Sistem kini menampilkan jendela konfirmasi (*confirmation alert*) sebelum pengguna melakukan penyimpanan perubahan data penting untuk mencegah kesalahan operasional.

5. Lokalisasi Bahasa Antarmuka

Bahasa sistem telah disetel sepenuhnya ke Bahasa Indonesia (ID), termasuk pada fungsi keterangan waktu (*DiffForHumans*), untuk menjaga konsistensi komunikasi.

6. Penyesuaian Lebar Kontainer Mobile

Seluruh kontainer data utama telah dikonfigurasi agar menyesuaikan lebar layar perangkat secara otomatis, menghilangkan masalah tampilan terpotong.

7. Peningkatan Akurasi Pencarian Chatbot

Logika pencarian data pada Chatbot AI telah dioptimalkan untuk memastikan agen AI mampu mendeteksi dan menginformasikan keberadaan data anggota keluarga dengan akurat.

## 3.7 Solusi Perbaikan atas Temuan Nathalia

1. Sinkronisasi Variabel Global Aplikasi

Masalah tampilan variabel mentah pada judul website telah diselesaikan dengan melakukan sinkronisasi ulang konfigurasi environment sistem.

2. Proteksi Loading pada Tombol Hapus

Tombol konfirmasi hapus kini akan dinonaktifkan secara otomatis saat proses sedang berlangsung (*loading state*) untuk mencegah pengiriman permintaan ganda oleh pengguna.

3. Perbaikan Logika Referensi Role User

Logika di sisi *back-end* telah diperbarui agar tidak mewajibkan pengiriman data role saat melakukan pengeditan profil, karena hak akses bersifat tetap dan dikelola secara terpisah.

4. Pemetaan Route Penghapusan Sosial Media

Tautan (*endpoint*) untuk fungsi penghapusan data sosial media telah diperbaiki, sehingga fitur hapus satuan maupun massal kini berfungsi normal.

5. Penanganan Error File Tidak Ditemukan

Sistem kini memiliki penanganan khusus untuk menampilkan halaman Error 404 yang informatif jika aset gambar pada pengaturan *landing page* gagal ditemukan di server.

6. Deaktivasi Fitur Export PDF Sementara

Berdasarkan pertimbangan teknis mengenai kendala path publik pada server hosting, fitur ekspor ke format PDF untuk sementara dinonaktifkan demi stabilitas aplikasi.

7. Implementasi Redirect Wikipedia Asli

Tautan navigasi pada halaman Wikipedia anggota kini secara otomatis mengarahkan pengguna ke halaman sumber Wikipedia yang sebenarnya saat diklik.

## 3.8 Solusi Perbaikan atas Temuan Jonathan

1. Implementasi Scroll Horizontal pada Log

Masalah teks terpotong pada kolom log aktivitas telah diatasi dengan mengaktifkan fitur *horizontal scroll* pada elemen tabel tersebut.

## 3.9 Solusi Perbaikan atas Temuan Bryan

1. Perbaikan Teleport Element pada Modal

Efek penggelapan layar (*overlay*) saat modal dibuka kini sudah mencakup seluruh bagian halaman, termasuk *sidebar*, dengan memperbaiki fungsi *teleport* CSS.

2. Penyesuaian Display Format Waktu

Sistem telah disetel untuk hanya menampilkan data tanggal pada daftar acara keluarga, sesuai dengan fungsi input yang tersedia, untuk menjaga konsistensi informasi.

3. Optimasi Query Pencarian Email

Mekanisme pencarian email pengguna telah dioptimalkan untuk memindai kedua tabel referensi (`employer` dan `family_member`) secara efisien saat melakukan reset password.

4. Kalibrasi Fungsi Perbandingan Waktu

Kesalahan perhitungan selisih waktu pada fungsi *DiffForHumans* telah diperbaiki, sehingga status waktu kematian anggota keluarga kini tampil dengan benar.

5. Perbaikan Visual Garis Hubung Silsilah

Warna garis penghubung untuk kasus *single parent* telah diubah dari merah menjadi hijau untuk memberikan representasi visual yang lebih positif dan akurat sesuai status data.

## 3.10 Solusi Perbaikan atas Temuan Jeslyn

1. Perbaikan Lokasi Penyimpanan Email

Masalah kegagalan pembuatan akun baru telah diatasi dengan memastikan data email admin baru tersimpan ke tabel `employer` yang tepat.

2. Optimasi Pemuatan Aset Vite

Kesalahan pemuatan modul pada lingkungan produksi telah diperbaiki dengan mengonfigurasi ulang mekanisme *build* pada Vite, menghilangkan masalah layar putih saat pemuatan halaman.
