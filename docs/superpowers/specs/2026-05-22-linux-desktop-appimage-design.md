# Design Spec: GLD Next Desktop App (Linux AppImage)

**Date:** 2026-05-22  
**Status:** Draft  
**Topic:** Desktop GUI Implementation for Linux  

## 1. Goal
Membangun antarmuka grafis (GUI) untuk GLD Next yang membungkus Web IDE saat ini ke dalam satu jendela aplikasi mandiri (Desktop App) dan mendistribusikannya sebagai **AppImage** di Linux.

## 2. Architecture
Aplikasi akan menggunakan pola **Hybrid WebView**:
- **Backend Thread:** Menjalankan server FastAPI (`src/gld_next/server.py`) pada port dinamis.
- **Frontend Window:** Menggunakan `pywebview` untuk menampilkan UI dari server lokal tersebut.
- **Engine:** GTK3 (Webkit2Gtk) sebagai backend browser di Linux.

## 3. Components
### 3.1 `gld_gui.py` (New)
Entry point utama untuk versi desktop.
- Menggunakan `socket` untuk mencari port acak yang tersedia.
- Menjalankan server FastAPI menggunakan `threading.Thread`.
- Menginisialisasi `webview.create_window` dengan URL `http://localhost:PORT`.
- Menangani `on_closed` event untuk memastikan server dimatikan secara bersih.

### 3.2 `src/gld_next/server.py` (Modified)
- Penyesuaian agar fungsi `start_server` tidak menggunakan loop yang memblokir jika dipanggil dari thread GUI.

### 3.3 Packaging (AppImage)
- Menggunakan **PyInstaller** untuk membuat bundle binary.
- Menggunakan **AppImageTool** atau `pkg2appimage` untuk membungkus binary, icon, dan metadata menjadi satu file `.AppImage`.

## 4. User Experience (UX)
- User menjalankan satu file `.AppImage`.
- Tidak ada terminal yang terbuka.
- Aplikasi langsung muncul dengan editor GLD Next.
- Integrasi dialog file native untuk memilih folder proyek.

## 5. Success Criteria
1. Aplikasi dapat dijalankan tanpa terminal di Linux.
2. Fitur Live Preview tetap berfungsi normal di dalam WebView.
3. Aplikasi menutup semua proses (Python & Server) saat jendela utama ditutup.
4. Menghasilkan satu file portable `.AppImage`.

---
## Self-Review Fixes:
- Ditambahkan detail penggunaan port dinamis untuk menghindari konflik.
- Ditambahkan mekanisme pembersihan (shutdown) server.
