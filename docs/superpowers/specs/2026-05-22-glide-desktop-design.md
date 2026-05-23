# Design Spec: Glide (Generative Layout IDE) Desktop

**Date:** 2026-05-22  
**Status:** Approved (Conceptual)  
**Rebranding:** GLD Next -> **Glide**

## 1. Goal
Membangun aplikasi desktop bernama **Glide** (Generative Layout IDE) yang menyediakan antarmuka pengelola proyek (Dashboard) dan editor dokumen berbasis Markdown (**Generative Layout Document**). Mendukung format file tunggal `.gld` untuk kemudahan berbagi aset.

## 2. Architecture
### 2.1 Hybrid WebView
- **Core:** Python (FastAPI + Mistune + WeasyPrint).
- **UI Window:** `pywebview` (Edge WebView2 pada Windows, Webkit2Gtk pada Linux).
- **Communication:** Localhost HTTP server pada port dinamis.

### 2.2 File Management Layer
Glide mendukung dua cara membuka proyek:
1. **.gld File (Standard):** Aplikasi mengekstrak file `.gld` (ZIP) ke folder temporer, melakukan autosave ke folder tersebut, dan melakukan repack kembali ke file `.gld` saat ditutup/disimpan.
2. **Folder (Advanced):** Membuka folder proyek secara langsung (seperti struktur lama). Berguna untuk developer atau proyek besar yang asetnya dikelola manual.

## 3. User Interface (UI)
### 3.1 Dashboard (The Gateway)
- **Project Grid:** Menampilkan kartu proyek `.gld` yang baru dibuka.
- **Search & Filter:** Mencari proyek berdasarkan nama.
- **Actions:** 
    - `+ Create New Project` (Membuat file .gld baru).
    - `Open Folder (Advanced)` (Memilih folder via native dialog).
    - `Delete Project` (Menghapus file/referensi).

### 3.2 Editor (The Workbench)
- Menggunakan UI Web IDE yang sudah ada (CodeMirror + Live Preview).
- Integrasi tombol "Export PDF" dan "Save/Pack Project".

## 4. Technical Components
- **`glide_gui.py`**: Entry point utama. Mengelola threading server dan jendela WebView.
- **`src/gld_next/server.py`**: Tambahan endpoint `/api/projects` untuk manajemen dashboard.
- **`src/gld_next/package.py` (New)**: Modul untuk kompresi/ekstraksi `.gld` (ZIP).

## 5. Deployment
- **Linux:** Standalone Binary atau AppImage.
- **Metadata:** `.desktop` entry dengan icon Glide.

---
## Self-Review Fixes:
- Ditambahkan logika penanganan folder temporer untuk file `.gld`.
- Dipastikan rute dashboard `/dashboard` menjadi halaman default saat startup.
