# SiData Warga — Web Analisis Laporan Data Warga & Database SQLite

Aplikasi web sederhana untuk mengelola dan menganalisis data kependudukan warga serta laporan/aduan warga secara real-time menggunakan backend Python (library standar) dan database **SQLite**.

## Fitur Utama

1. **Dashboard Analisis & Visualisasi**
   - Filter wilayah berdasarkan **RW** dan **RT**.
   - **KPI Ringkasan**: Total warga aktif, rasio gender, rata-rata usia, jumlah warga Pra-Sejahtera & Lansia, total laporan warga, dan tingkat penyelesaian laporan.
   - **Insight Otomatis**: Ringkasan temuan penting yang dihitung langsung dari database.
   - **Grafik Interaktif (SVG)**:
     - Tren laporan bulanan (Total masuk vs Selesai)
     - Proporsi kategori laporan warga
     - Sebaran warga & laporan per RT/RW
     - Distribusi kelompok usia
     - Profil status ekonomi & pendidikan
     - Pekerjaan dominan & status laporan
2. **Manajemen Data Warga (CRUD + Pencarian & Filter)**
   - Tambah, edit, hapus, cari berdasarkan NIK/nama/alamat/pekerjaan, dan filter berdasarkan RT, status ekonomi, atau status kependudukan.
3. **Manajemen Laporan Warga (CRUD + Ubah Status Cepat)**
   - Buat laporan baru dengan nomor kode otomatis (`LAP-YYYY-XXX`), kaitkan dengan warga terdaftar, ubah status langsung (`Baru`, `Diproses`, `Selesai`, `Ditolak`), dan hitung durasi penyelesaian otomatis.
4. **Export & Cetak**
   - Export data warga ke CSV (`/api/export/warga.csv`)
   - Export laporan warga ke CSV (`/api/export/laporan.csv`)
   - Mode cetak laporan langsung dari browser (`Cetak`).

## Struktur Proyek

```text
.
├── app.py                 # Server HTTP & REST API (Python stdlib)
├── db.py                  # Modul koneksi SQLite, CRUD, validasi, dan query analitik
├── run.bat                # Launcher cepat untuk Windows
├── database/
│   ├── schema.sql         # Skema tabel SQLite (warga & laporan_warga)
│   ├── seed.sql           # Data awal contoh (28 warga & 20 laporan)
│   └── warga.db           # File database SQLite (otomatis dibuat saat start)
├── static/
│   ├── index.html         # Antarmuka web dashboard
│   ├── styles.css         # Styling responsif & mode cetak
│   └── app.js             # Logika UI, grafik SVG, & komunikasi API
└── tests/
    └── test_app.py        # Pengujian unit & integrasi API
```

## Cara Menjalankan di Lokal

Pastikan Python 3.10+ tersedia (diuji pada Python 3.14.5). Tidak perlu instalasi package tambahan.

### Opsi 1: Melalui Terminal
```powershell
python app.py --host 127.0.0.1 --port 8000
```
Atau jika menggunakan Python di `.local\bin`:
```powershell
& "$env:USERPROFILE\.local\bin\python3.14.exe" app.py --host 127.0.0.1 --port 8000
```
Lalu buka browser ke: `http://127.0.0.1:8000`

### Opsi 2: Klik ganda `run.bat` (Windows)
Klik dua kali file `run.bat`, lalu buka `http://127.0.0.1:8000`.

## Menjalankan Pengujian Otomatis

```powershell
python -m unittest discover -s tests -v
```

## Endpoint REST API

- `GET /api/health` — Cek status server dan database
- `GET /api/analytics?rt=&rw=` — Ringkasan metrik, grafik, dan insight otomatis
- `GET /api/warga` — Daftar data warga (mendukung `search`, `rt`, `rw`, `status_ekonomi`, `status_kependudukan`)
- `POST /api/warga` — Tambah warga baru
- `PUT /api/warga/{id}` — Perbarui data warga
- `DELETE /api/warga/{id}` — Hapus data warga
- `GET /api/laporan` — Daftar laporan warga (mendukung `search`, `kategori`, `status`, `prioritas`, `rt`, `rw`)
- `POST /api/laporan` — Buat laporan baru
- `PATCH /api/laporan/{id}` — Ubah status/detail laporan
- `DELETE /api/laporan/{id}` — Hapus laporan
- `GET /api/export/warga.csv` — Unduh CSV data warga
- `GET /api/export/laporan.csv` — Unduh CSV laporan warga

## Panduan Upload ke GitHub

Jika Git sudah terpasang dan Anda sudah login ke akun GitHub:

```bash
git init
git add .
git commit -m "feat: web analisis laporan data warga dengan database SQLite"
git branch -M main
git remote add origin https://github.com/<username>/<nama-repo>.git
git push -u origin main
```
