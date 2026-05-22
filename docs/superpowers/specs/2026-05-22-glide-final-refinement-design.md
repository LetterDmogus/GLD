# Design Spec: Glide Desktop (Folder-First & UI Refinement)

**Date:** 2026-05-22  
**Status:** Approved  
**Topic:** Architectural Pivot & UI Polish  

## 1. Goal
Menjadikan **folder** sebagai sumber data utama (Folder-First) agar kompatibel dengan AI Agent, menyediakan format `.gld` sebagai media berbagi, serta meningkatkan UX melalui navigasi yang lebih baik dan layout yang fleksibel.

## 2. Architecture: Folder-First
### 2.1 Workspace
- Semua proyek disimpan dan diedit langsung di folder `projects/[nama-projek]`.
- Tidak ada ekstraksi ke folder temporary untuk penggunaan normal.
- Memungkinkan AI Agent untuk memantau dan membantu pengeditan file secara langsung di filesystem.

### 2.2 Sharing (.gld Package)
- **Export:** Mengonversi folder proyek menjadi file `.gld` (ZIP) untuk distribusi.
- **Import:** Mengekstrak file `.gld` kembali ke dalam folder `projects/` agar bisa diedit.

## 3. UI Refinements
### 3.1 Sidebar Toggle
- Menambahkan tombol hamburger (☰) di toolbar.
- Fungsi: Menyembunyikan/menampilkan sidebar daftar file untuk memperluas area editor.
- Persistence: Status toggle disimpan di `localStorage`.

### 3.2 Navigation (Back Button)
- Menambahkan tombol "⬅ Back" di toolbar editor.
- Fungsi: Kembali ke Dashboard (rute `/`).
- Konfirmasi: Menampilkan dialog jika ada proses build atau simpan yang sedang berjalan.

### 3.3 Modal Scroll Fix
- Memperbaiki CSS modal agar konten Help yang panjang dapat di-scroll.
- CSS: `max-height: 85vh; overflow-y: auto;` pada `.modal-content`.

## 4. Technical Components
- **`glide_gui.py`**: Interaksi dengan `pywebview`, handle window events, dan dialog native.
- **`src/gld_next/server.py`**: Update API Dashboard untuk mendukung folder, implementasi rute editor, dan update UI HTML/CSS.
- **`src/gld_next/package.py`**: Logika kompresi/ekstraksi untuk fitur Export/Import.

## 5. Success Criteria
1. Editor langsung memanipulasi file di `projects/`.
2. Tombol Sidebar Toggle berfungsi dengan animasi halus.
3. Fitur Export menghasilkan file `.gld` yang valid.
4. UI terasa lebih lega dan profesional dengan navigasi yang jelas.

---
## Self-Review Fixes:
- Dipastikan transisi antar rute (Dashboard <-> Editor) mulus.
- Ditambahkan penanganan konflik nama folder saat melakukan Import .gld.
