# Design Spec: Glide UI Refinement & Safety Features

**Date:** 2026-05-22  
**Status:** Draft  
**Topic:** UI Polish, Navigation, and Data Persistence  

## 1. Goal
Meningkatkan pengalaman pengguna (UX) Glide Desktop dengan menambahkan navigasi yang jelas, memperbaiki bug visual pada modal, dan memastikan integritas data melalui dialog konfirmasi keluar serta mekanisme auto-repack.

## 2. Navigation & UI Refinement
### 2.1 Back Button (Editor to Dashboard)
- Menambahkan tombol **"⬅ Back"** pada toolbar editor (paling kiri).
- Mengarahkan pengguna kembali ke rute `/` (Dashboard).
- Menampilkan dialog konfirmasi simpan jika ada perubahan yang belum di-repack.

### 2.2 Modal Scroll Fix
- Memperbaiki CSS pada `.modal-content` agar mendukung scroll saat konten melebihi tinggi layar.
- Perubahan: `max-height: 85vh; overflow-y: auto;`.

### 2.3 Documentation Update
- Mengperbarui konten help (`/api/help`) untuk menyertakan panduan penggunaan Dashboard dan penjelasan format file `.gld`.

## 3. Safety & Data Persistence
### 3.1 Native Exit Confirmation
- Menggunakan event `window.events.closing` pada `pywebview`.
- Menampilkan dialog native: "Apakah Anda ingin menyimpan perubahan ke file .gld sebelum keluar?".
- Opsi: **Simpan & Keluar**, **Jangan Simpan**, **Batal**.

### 3.2 Auto-Repack Mechanism
- Jika user memilih "Simpan", aplikasi akan:
    1. Memanggil fungsi `pack_project()` dari `src/gld_next/package.py`.
    2. Menimpa file `.gld` asli dengan data terbaru dari folder temporary.
- Jika user memilih "Jangan Simpan", aplikasi langsung tertutup tanpa mengupdate file `.gld`.

### 3.3 Cleanup
- Setelah aplikasi ditutup (setelah repack atau jika batal simpan), folder temporary di `/tmp/glide_proj_*` harus dihapus secara otomatis untuk menjaga kebersihan sistem.

## 4. Technical Components
- **`glide_gui.py`**: Implementasi logic intercept close, dialog native, dan pembersihan folder.
- **`src/gld_next/server.py`**: Update HTML toolbar, CSS modal, dan konten help.
- **`src/gld_next/package.py`**: Digunakan kembali untuk proses repack.

## 5. Success Criteria
1. Pengguna bisa kembali ke Dashboard dari Editor.
2. Konten Help yang panjang bisa di-scroll dengan lancar.
3. Data dalam file `.gld` selalu terupdate jika user memilih untuk menyimpan saat keluar.
4. Tidak ada folder sampah (`/tmp/glide_proj_*`) yang tertinggal setelah aplikasi ditutup.

---
## Self-Review Fixes:
- Ditambahkan detail mekanisme cleanup folder temporary.
- Dipastikan tombol Back memicu alur safety yang sama dengan tombol Exit aplikasi.
