# GLD (Generative Layout Document) - Next Generation
## GLIDE (Generative Layout IDE)

GLD Next (Generative Layout Document) adalah framework pembuatan dokumen berbasis Markdown yang modular, terinspirasi dari Slidev. Proyek ini beralih dari DOCX ke PDF menggunakan HTML/CSS (WeasyPrint) untuk fleksibilitas layout yang maksimal. Dikembangkan menggunakan **GLIDE** (Generative Layout IDE) untuk pengalaman penulisan dokumen yang modern.

## Fitur Utama
- **Modular Markdown:** Setiap bab/section adalah file `.md` terpisah.
- **YAML Frontmatter:** Pengaturan metadata dan layout per-halaman.
- **Modern Styling:** Kustomisasi penuh menggunakan CSS.
- **Live Preview:** Server web untuk melihat hasil perubahan secara instan.

## Struktur Proyek
- `gld.py`: CLI utama untuk mengelola project.
- `src/gld_next/`: Kode sumber inti (Parser, Renderer, Server).
- `themes/`: Folder berisi tema tampilan (HTML/CSS).
- `projects/`: Folder tempat menyimpan seluruh proyek laporan Anda.
- `docs/`: Panduan, referensi shortcut, dan theming.
- `legacy/`: Arsip kode GLD versi lama (Docx-based).

## Cara Penggunaan

### 1. Persiapan
Pastikan Python 3.12+ sudah terpasang. Gunakan virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Membuat Project Baru
```bash
python3 gld.py init projects/nama-project
```

### 3. Build PDF
```bash
python3 gld.py build projects/nama-project
```

### 4. Live Preview (Dev Mode)
```bash
python3 glide_gui.py --server --no-browser
```
Buka `http://localhost:8000` di browser.

---

## Legacy
Kode versi lama yang menggunakan `python-docx` telah dipindahkan ke folder `legacy/` untuk referensi pembelajaran.
