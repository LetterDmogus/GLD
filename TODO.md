# GLD Next Roadmap & TODO

## 🚀 High Priority: Realistic Preview
- [x] **Paged Preview Mode**: Ubah preview dari "one long scroll" menjadi "A4 Page View" seperti MS Word/Google Docs.
    - [x] Gunakan CSS `break-after: page` atau pembungkus per-halaman di preview.
    - [x] Tampilkan margin visual (garis putus-putus) yang akurat sesuai `config.yaml`.

## 📄 PDF Engine Enhancements (2-Pass Power)
- [x] **Advanced "Page X of Y"**: Implementasi total halaman dinamis di footer.
- [x] **External PDF Merge**: Fitur untuk menyisipkan PDF (lampiran/ttd) ke dalam build.
- [x] **Automatic Metadata**: Inject Author & Title dari config ke PDF properties.
- [x] **Watermarking**: Tambahkan layer "DRAFT" atau Logo instansi secara transparan.

## 🎓 Academic Features
- [x] **List of Tables (LOT)**: Otomatisasi daftar tabel seperti TOF.
- [x] **List of Appendix**: Penomoran lampiran otomatis.
- [x] **Citation Style Switcher**: Pilihan format sitasi (APA, IEEE, dsb) di config.

## 🛠️ Optimizations
- [ ] **Template Inheritance**: Gunakan `base.html` untuk Dashboard dan Editor.
- [ ] **Asset Caching**: Cache gambar agar proses build 2-pass lebih cepat.
