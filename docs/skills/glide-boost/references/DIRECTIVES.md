# 📊 Directive & Elemen Khusus (Directives Reference)

GLIDE menggunakan sistem directive berbasis `:::` untuk memudahkan pengaturan layout tanpa menulis kode HTML manual.

## 1. Gambar (`::: figure`)
Gunakan ini agar gambar memiliki nomor urut otomatis dan masuk ke Daftar Gambar (`[[TOF]]`).
```markdown
::: figure
src: images/diagram.png
caption: Skema Arsitektur Sistem
:::
```

## 2. Tabel (`::: table`)
Membuat tabel dengan label otomatis yang sinkron dengan Daftar Tabel (`[[LOT]]`).
```markdown
::: table
caption: Perbandingan Performa
| Fitur | Hasil |
|-------|-------|
| Speed | 10ms  |
:::
```
*Tips: Berikan baris kosong di atas tabel Markdown di dalam directive.*

## 3. Penyelarasan Data (`::: fields`)
Gunakan untuk biodata atau form yang titik duanya (`:`) harus sejajar rapi ke bawah.
```markdown
::: fields
Nama : Budi Santoso
NIM : 12345678
:::
```

## 4. Perataan Teks & Kontainer
Bungkus konten Anda dengan directive ini untuk mengubah perataan teks:
- **`::: center`**: Teks rata tengah.
- **`::: right`**: Teks rata kanan.
- **`::: justify`**: Teks rata kiri-kanan.
- **`::: note`**: Kotak catatan dengan border warna aksen.

## 5. Sistem List Stabil (`.glide-li`)
Untuk laporan formal yang membutuhkan indentasi list yang sangat presisi, GLIDE menggunakan class `.glide-li`. Secara otomatis, penomoran standar seperti `1. Item` akan dikonversi menjadi:
```html
<div class="glide-li">
    <span class="li-num">1.</span>
    <div class="li-content">Teks Item</div>
</div>
```
*Tip bagi Agen: Cukup tulis list standar `1. ` di Markdown, engine akan mengurus stabilitas layoutnya.*

## 6. Lampiran (`::: appendix`)
Menangani bagian lampiran dengan penomoran alfabetis otomatis.
```markdown
::: appendix
title: Kode Sumber
```python
print("Halo")
```
:::
```
Munculkan daftarnya dengan tag `[[LOA]]`.

## 7. Tag Daftar Otomatis
- **`[[TOC]]`**: Daftar Isi.
- **`[[TOF]]`**: Daftar Gambar.
- **`[[LOT]]`**: Daftar Tabel.
- **`[[LOA]]`**: Daftar Lampiran.
