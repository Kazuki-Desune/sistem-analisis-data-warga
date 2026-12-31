-- Skema Database Sistem Analisis Laporan Data Warga
-- Engine: SQLite 3

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS warga (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nik TEXT NOT NULL UNIQUE,
    nama_lengkap TEXT NOT NULL,
    jenis_kelamin TEXT NOT NULL CHECK (jenis_kelamin IN ('Laki-laki', 'Perempuan')),
    tanggal_lahir TEXT NOT NULL,
    rt TEXT NOT NULL,
    rw TEXT NOT NULL,
    alamat TEXT NOT NULL,
    pendidikan TEXT NOT NULL CHECK (pendidikan IN (
        'Belum Sekolah', 'SD', 'SMP', 'SMA/SMK', 'D3', 'S1', 'S2/S3'
    )),
    pekerjaan TEXT NOT NULL,
    status_perkawinan TEXT NOT NULL CHECK (status_perkawinan IN (
        'Belum Kawin', 'Kawin', 'Cerai Hidup', 'Cerai Mati'
    )),
    penghasilan_bulanan INTEGER NOT NULL DEFAULT 0 CHECK (penghasilan_bulanan >= 0),
    status_ekonomi TEXT NOT NULL CHECK (status_ekonomi IN ('Mampu', 'Menengah', 'Pra-Sejahtera')),
    status_kependudukan TEXT NOT NULL DEFAULT 'Aktif' CHECK (status_kependudukan IN ('Aktif', 'Pindah', 'Meninggal')),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS laporan_warga (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_laporan TEXT NOT NULL UNIQUE,
    warga_id INTEGER REFERENCES warga(id) ON DELETE SET NULL,
    judul TEXT NOT NULL,
    kategori TEXT NOT NULL CHECK (kategori IN (
        'Infrastruktur', 'Kebersihan', 'Keamanan', 'Bantuan Sosial', 'Administrasi', 'Kesehatan'
    )),
    rt TEXT NOT NULL,
    rw TEXT NOT NULL,
    prioritas TEXT NOT NULL CHECK (prioritas IN ('Rendah', 'Sedang', 'Tinggi')),
    status TEXT NOT NULL DEFAULT 'Baru' CHECK (status IN ('Baru', 'Diproses', 'Selesai', 'Ditolak')),
    deskripsi TEXT NOT NULL,
    tanggal_laporan TEXT NOT NULL,
    tanggal_selesai TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_warga_rt_rw ON warga(rt, rw);
CREATE INDEX IF NOT EXISTS idx_warga_ekonomi ON warga(status_ekonomi);
CREATE INDEX IF NOT EXISTS idx_warga_status ON warga(status_kependudukan);
CREATE INDEX IF NOT EXISTS idx_laporan_kategori ON laporan_warga(kategori);
CREATE INDEX IF NOT EXISTS idx_laporan_status ON laporan_warga(status);
CREATE INDEX IF NOT EXISTS idx_laporan_rt_rw ON laporan_warga(rt, rw);
CREATE INDEX IF NOT EXISTS idx_laporan_tanggal ON laporan_warga(tanggal_laporan);
