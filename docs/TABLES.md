# 📊 Tabel, Gambar & Otomatisasi (Directives Reference)

GLIDE memiliki sistem cerdas untuk mengelola elemen dokumen yang kompleks secara otomatis.

## 1. Gambar (`::: figure`)
Gunakan directive ini agar gambar memiliki nomor urut otomatis dan masuk ke Daftar Gambar.
```markdown
::: figure
src: images/diagram.png
caption: Skema Arsitektur Sistem
:::
```

## 2. Tabel (`::: table`)
Membuat tabel dengan label otomatis yang sinkron dengan Daftar Tabel.
```markdown
::: table
caption: Perbandingan Performa
| Fitur | Hasil |
|-------|-------|
| Speed | 10ms  |
:::
```

## 3. Lampiran (`::: appendix`)
Menangani bagian lampiran dengan penomoran alfabetis (Lampiran A, B, ...).
```markdown
::: appendix
title: Kode Sumber
```python
print("Halo")
```
:::
```

## 4. Penyelarasan Teks (`::: fields`)
Gunakan ini untuk membuat daftar biodata atau form yang titik duanya (`:`) sejajar rapi ke bawah.
```markdown
::: fields
Nama : Budi Santoso
NIM : 12345678
Alamat : Jl. Merdeka No. 45, Jakarta Selatan
:::
```

## 5. Daftar Otomatis (Placeholders)
Gunakan tag ini untuk merender daftar secara instan:
- **`[[TOC]]`**: Daftar Isi (Table of Contents).
- **`[[TOF]]`**: Daftar Gambar (Table of Figures).
- **`[[LOT]]`**: Daftar Tabel (Table of Tables).
- **`[[LOA]]`**: Daftar Lampiran (List of Appendix).
- **`[[BIBLIOGRAPHY]]`**: Daftar Pustaka.

## 5. Referensi & Sitasi
Tambahkan kunci di `bibliography.yaml`, lalu panggil di Markdown:
- `Teks [@kunci].` -> Menjadi `Teks (Penulis, Tahun).` (APA) atau `Teks [1].` (IEEE).
