# 🎨 Panduan Desain & Visual (Design Reference)

GLIDE dirancang untuk menghasilkan dokumen yang estetik dan rapi secara otomatis.

## 1. Tata Letak (Layouts)

Field `layout` di frontmatter menentukan struktur halaman:
- **`cover`**: Halaman sampul (tanpa nomor halaman, tanpa header/footer).
- **`front`**: Halaman pengantar (Penomoran Romawi di bawah-tengah).
- **`main`**: Halaman isi utama (Penomoran standar formal).

## 2. Directive Visual

Gunakan blok `:::` untuk mengatur tata letak teks dengan mudah:

- **Perataan**: `::: center`, `::: right`, `::: justify`.
- **Kotak Catatan**:
  ```markdown
  ::: note
  Informasi penting yang ingin Anda tonjolkan.
  :::
  ```

## 3. Variabel CSS Tersedia
Agen bisa menyarankan kustomisasi desain menggunakan variabel berikut:
- `var(--accent-color)` : Warna aksen proyek.
- `var(--font-family)` : Font utama dokumen.
- `var(--m-top)`, `var(--m-left)`, dsb : Margin yang sedang aktif.

## 4. Live Preview Realistis
Di editor, terdapat garis bantu margin dan pemisah halaman otomatis setiap 29.7cm (A4). Indikator transparan biru menunjukkan area margin.


### Contoh Kustomisasi:
```css
/* Mengubah warna semua teks tebal (bold) */
b, strong {
  color: var(--accent-color);
}

/* Mengatur gaya tabel */
table {
  border: 1px solid #ddd;
}
```

## 4. Live Preview Realistis
Di editor, Anda akan melihat garis bantu margin dan pemisah halaman otomatis setiap 29.7cm (A4). Indikator transparan biru menunjukkan area margin yang tidak boleh diisi teks.
