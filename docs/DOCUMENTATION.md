# 📘 Dokumentasi Resmi GLIDE

Selamat datang di pusat bantuan GLIDE (Generative Layout IDE). Dokumentasi ini telah dibagi menjadi beberapa bagian untuk memudahkan Anda menemukan informasi.

## 🧭 Menu Navigasi

### 1. [⚙️ Konfigurasi & Proyek](CONFIG.md)
Pelajari cara mengatur `config.yaml`, mengelola metadata *frontmatter*, dan mengatur identitas dokumen Anda.

### 2. [🎨 Desain & Tata Letak](DESIGN.md)
Panduan visual tentang sistem tema, manajemen margin, perataan teks, dan fitur Live Preview realistis.

### 3. [📊 Tabel, Gambar & Otomatisasi](TABLES.md)
Cara menggunakan directive `::: figure`, `::: table`, `::: appendix`, serta cara menghasilkan Daftar Isi/Gambar secara otomatis.

### 4. [⌨️ Keyboard Shortcuts](SHORTCUTS.md)
Daftar pintasan tombol untuk mempercepat penulisan Anda di dalam IDE.

---

## 🚀 Memulai Cepat (Quick Start)

### Jalankan IDE
Buka terminal di folder proyek Anda dan ketik:
```bash
python gld.py dev .
```

### Build PDF Final
Gunakan tombol **Rocket** di navbar IDE, atau jalankan perintah:
```bash
python gld.py build .
```

### Struktur Folder
- `sections/`: Taruh file Markdown (`.md`) atau PDF lampiran di sini.
- `images/`: Folder khusus untuk semua aset gambar Anda.
- `config.yaml`: Otak dari pengaturan dokumen Anda.
