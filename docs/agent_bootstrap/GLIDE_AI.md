# GLIDE Project AI Assistant Guide
## GLIDE (Generative Layout IDE)

GLD Next (Generative Layout Document) adalah framework pembuatan dokumen berbasis Markdown yang dirancang untuk kecepatan, estetika, dan kepatuhan terhadap standar laporan formal (khususnya standar Indonesia). Aplikasi pengembangannya menggunakan **GLIDE** (Generative Layout IDE).

## 1. Struktur Proyek
Proyek GLD Next terdiri dari:
- `config.yaml`: Pengaturan global (judul, penulis, gaya standar).
- `themes/`: Folder berisi tema tampilan (HTML/CSS).
- `cover.md`: File khusus untuk halaman sampul.
- `sections/`: Folder berisi bab-bab laporan.
- `images/`: Folder untuk aset gambar.

---

## 2. Pengaturan Global (`config.yaml`)
Gunakan file ini untuk mengatur gaya dasar seluruh dokumen:

```yaml
title: "Laporan Tugas"
author: "Nama Anda"
theme: "default"                # Nama folder di dalam folder themes/
accent_color: "#000000"           # Warna judul & aksen (Hex)
...
```

---

## 3. Sistem Tema (Theme Engine)
GLD Next mendukung sistem tema modular. Setiap tema berada di dalam folder `themes/[nama-tema]/`.
- File utama tema harus bernama `layout.html`.
- Anda bisa mengganti tampilan seluruh laporan hanya dengan mengubah field `theme` di `config.yaml`.

font_family: "'Times New Roman', serif"
font_size: "12pt"

# Layout Standar Indonesia (4-4-3-3)
margin_top: "3cm"
margin_bottom: "3cm"
margin_left: "4cm"
margin_right: "3cm"
line_spacing: 1.5                # Spasi antar baris
paragraph_spacing: "1em"         # Jarak antar paragraf
heading_spacing: "1em"           # Jarak setelah judul
first_line_indent: "1cm"         # Indentasi baris pertama paragraf
list_indent: "1cm"               # Indentasi untuk daftar (list)
text_align: "justify"            # Perataan teks global

# Custom CSS Global
css: |
  p { color: #333; }
  b { color: var(--accent-color); }
heading_align: "center"          # Perataan judul global
page_number_style: "decimal"     # decimal, lower-roman
```

---

## 3. Metadata Per-Halaman (Frontmatter)
Setiap file `.md` bisa memiliki pengaturan unik di bagian atasnya:

```markdown
---
title: "Bab 1: Pendahuluan"
layout: "default"               # cover, front, default
margin_left: "3cm"              # Menimpa setting global
line_spacing: 1.0               # Menimpa setting global
page_style: "lower-roman"       # i, ii, iii
page_pattern: "center"          # none, center, formal
---
```

---

## 4. Sistem Penomoran Otomatis (`page_pattern`)
Sistem akan otomatis mengatur posisi nomor halaman berdasarkan `layout`:

- **`cover`**: Tanpa nomor halaman.
- **`front`**: Nomor selalu di **Bawah-Tengah** (Cocok untuk Kata Pengantar/Daftar Isi).
- **`formal`** (Default):
    - Halaman pertama section: **Bawah-Tengah**.
    - Halaman selanjutnya: **Kanan-Atas**.

---

## 5. Custom Directives (Slidev-Style)
Gunakan sintaks `:::` untuk mengatur layout konten dengan mudah tanpa HTML:

```markdown
::: center
Teks ini akan berada di tengah.
:::

::: right
Teks ini akan rata kanan.
:::

::: note
Ini adalah kotak catatan dengan border aksen.
:::
```

---

## 6. Fitur Canggih

### Support HTML
Anda bisa menulis tag HTML langsung di dalam Markdown (pastikan ada baris kosong sebelum/sesudah tag).
```html
<div class="text-center">Teks Tengah Manual</div>
```

### Scoped CSS
Anda bisa menyisipkan CSS khusus hanya untuk satu file `.md`:
```markdown
---
css: |
  background-color: #f0f0f0;
  p { color: red; }
---
```

### Gambar
Gunakan format standar Markdown. Gambar akan otomatis ter-render di Web Preview dan PDF.
```markdown
![Deskripsi](images/foto.png)
```

---

## 7. Fitur Otomatis (TOC & Sitasi)

### Daftar Isi (TOC)
Gunakan placeholder `[[TOC]]` di file `.md` manapun (biasanya `sections/00-daftar-isi.md`).
- Sistem akan otomatis mengambil Judul H1, H2, dan H3 dari seluruh dokumen.
- Nomor halaman akan otomatis terisi saat di-export ke PDF.

### Sitasi & Daftar Pustaka
1. Buat file **`bibliography.yaml`** di root project. Contoh format:
```yaml
buku1:
  author: "Sutejo, B."
  year: "2023"
  title: "Panduan Python"
  text: "Sutejo, B. (2023). Panduan Python. Jakarta: Gramedia."
```
2. Gunakan di Markdown: `Teks laporan [@buku1].` -> Akan jadi `Teks laporan (Sutejo, 2023).`
3. Gunakan placeholder `[[BIBLIOGRAPHY]]` di akhir laporan untuk menampilkan daftar lengkap pustaka yang digunakan.

## 8. WeasyPrint
Paged Media engine. Supports `@page`, `page-break-before`, etc.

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
