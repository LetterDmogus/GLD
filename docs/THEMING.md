# 🎨 Panduan Gaya (Theming Reference)

Gunakan daftar class dan variabel berikut untuk mengubah tampilan laporan Anda melalui blok `css:` di `config.yaml` atau Frontmatter `.md`.

## 1. Variabel Global (CSS Variables)
Anda bisa memanggil variabel ini di dalam CSS Anda:
- `var(--accent-color)` : Warna utama (dari config).
- `var(--font-family)` : Jenis huruf utama.
- `var(--font-size)`   : Ukuran huruf utama.
- `var(--line-spacing)` : Spasi antar baris.

---

## 2. Komponen Utama
Targetkan class ini untuk mengubah layout besar:
- `.section`       : Kontainer satu halaman penuh.
- `.section-cover` : Khusus untuk halaman Sampul.
- `.section-front` : Khusus untuk halaman depan (Kata Pengantar, dll).

---

## 3. Daftar Isi (TOC)
- `.toc-h1` : Baris judul tingkat 1 di Daftar Isi.
- `.toc-h2` : Baris judul tingkat 2 di Daftar Isi.
- `.toc-h3` : Baris judul tingkat 3 di Daftar Isi.
- `.toc-leader` : Titik-titik penghubung judul ke nomor.
- `.page-num`   : Angka nomor halaman di Daftar Isi.

---

## 4. Gambar & Tabel
- `.figure-container` : Kotak pembungkus gambar + caption.
- `.figure-caption`   : Teks label gambar (misal: "Gambar 1.1").
- `img`               : Elemen gambar itu sendiri.

---

## 5. Daftar Pustaka & Catatan
- `.bibliography` : Area Daftar Pustaka.
- `.note`         : Kotak catatan dari directive `::: note`.

---

## 6. Utilitas Teks
Class pembantu untuk perataan:
- `.text-left`    : Rata kiri.
- `.text-center`  : Rata tengah.
- `.text-right`   : Rata kanan.
- `.text-justify` : Rata kiri-kanan.

---

### Contoh Penggunaan:
```css
/* Membuat semua judul tingkat 2 di Daftar Isi berwarna biru */
.toc-h2 {
  color: blue;
  padding-left: 20pt;
}

/* Memberikan bingkai pada kotak catatan */
.note {
  border: 2px solid var(--accent-color);
  background-color: #f9f9f9;
}
```
