-- Data Awal (Seed) untuk Demo & Analisis Sistem Data Warga

INSERT OR IGNORE INTO warga (
    id, nik, nama_lengkap, jenis_kelamin, tanggal_lahir, rt, rw, alamat,
    pendidikan, pekerjaan, status_perkawinan, penghasilan_bulanan, status_ekonomi, status_kependudukan
) VALUES
(1, '3201011504820001', 'Budi Santoso', 'Laki-laki', '1982-04-15', '01', '01', 'Jl. Melati No. 12', 'S1', 'Karyawan Swasta', 'Kawin', 6500000, 'Menengah', 'Aktif'),
(2, '3201015208850002', 'Siti Aminah', 'Perempuan', '1985-08-22', '01', '01', 'Jl. Melati No. 12', 'SMA/SMK', 'Ibu Rumah Tangga', 'Kawin', 0, 'Menengah', 'Aktif'),
(3, '3201010311050003', 'Rizky Pratama', 'Laki-laki', '2005-11-03', '01', '01', 'Jl. Melati No. 12', 'SMA/SMK', 'Pelajar/Mahasiswa', 'Belum Kawin', 0, 'Menengah', 'Aktif'),
(4, '3201012002780004', 'Ahmad Fauzi', 'Laki-laki', '1978-02-20', '01', '01', 'Jl. Melati No. 18', 'SMP', 'Buruh', 'Kawin', 2100000, 'Pra-Sejahtera', 'Aktif'),
(5, '3201016107810005', 'Dewi Lestari', 'Perempuan', '1981-07-21', '01', '01', 'Jl. Melati No. 18', 'SD', 'Buruh', 'Kawin', 1400000, 'Pra-Sejahtera', 'Aktif'),
(6, '3201010809580006', 'Hendra Wijaya', 'Laki-laki', '1958-09-08', '02', '01', 'Jl. Kenanga No. 05', 'S1', 'Pensiunan', 'Kawin', 4200000, 'Menengah', 'Aktif'),
(7, '3201014403630007', 'Ratna Sari', 'Perempuan', '1963-03-04', '02', '01', 'Jl. Kenanga No. 05', 'SMA/SMK', 'Ibu Rumah Tangga', 'Kawin', 0, 'Menengah', 'Aktif'),
(8, '3201011205910008', 'Dimas Saputra', 'Laki-laki', '1991-05-12', '02', '01', 'Jl. Kenanga No. 09', 'S1', 'Wiraswasta', 'Kawin', 9500000, 'Mampu', 'Aktif'),
(9, '3201015810940009', 'Nadia Putri', 'Perempuan', '1994-10-18', '02', '01', 'Jl. Kenanga No. 09', 'S2/S3', 'PNS/ASN', 'Kawin', 7200000, 'Mampu', 'Aktif'),
(10, '3201011401190010', 'Alifandra Putra', 'Laki-laki', '2019-01-14', '02', '01', 'Jl. Kenanga No. 09', 'SD', 'Pelajar/Mahasiswa', 'Belum Kawin', 0, 'Mampu', 'Aktif'),
(11, '3201012706880011', 'Eko Prasetyo', 'Laki-laki', '1988-06-27', '02', '01', 'Jl. Kenanga No. 14', 'SMA/SMK', 'Wiraswasta', 'Kawin', 3200000, 'Menengah', 'Aktif'),
(12, '3201014912900012', 'Rina Marlina', 'Perempuan', '1990-12-09', '03', '01', 'Jl. Mawar No. 03', 'D3', 'Karyawan Swasta', 'Belum Kawin', 5400000, 'Menengah', 'Aktif'),
(13, '3201010504730013', 'Slamet Riyadi', 'Laki-laki', '1973-04-05', '03', '01', 'Jl. Mawar No. 07', 'SD', 'Buruh', 'Kawin', 1800000, 'Pra-Sejahtera', 'Aktif'),
(14, '3201016608760014', 'Sri Wahyuni', 'Perempuan', '1976-08-26', '03', '01', 'Jl. Mawar No. 07', 'SD', 'Ibu Rumah Tangga', 'Kawin', 0, 'Pra-Sejahtera', 'Aktif'),
(15, '3201011903100015', 'Bagas Riyadi', 'Laki-laki', '2010-03-19', '03', '01', 'Jl. Mawar No. 07', 'SMA/SMK', 'Pelajar/Mahasiswa', 'Belum Kawin', 0, 'Pra-Sejahtera', 'Aktif'),
(16, '3201012307840016', 'Wahyu Hidayat', 'Laki-laki', '1984-07-23', '03', '01', 'Jl. Mawar No. 11', 'S1', 'PNS/ASN', 'Kawin', 8100000, 'Mampu', 'Aktif'),
(17, '3201015001870017', 'Fitri Handayani', 'Perempuan', '1987-01-10', '03', '01', 'Jl. Mawar No. 11', 'S1', 'Karyawan Swasta', 'Kawin', 6800000, 'Mampu', 'Aktif'),
(18, '3201010708540018', 'Mbah Kartono', 'Laki-laki', '1954-08-07', '04', '02', 'Jl. Anggrek No. 02', 'SD', 'Belum/Tidak Bekerja', 'Cerai Mati', 800000, 'Pra-Sejahtera', 'Aktif'),
(19, '3201015505960019', 'Laila Nuraini', 'Perempuan', '1996-05-15', '04', '02', 'Jl. Anggrek No. 04', 'S1', 'Karyawan Swasta', 'Belum Kawin', 5900000, 'Menengah', 'Aktif'),
(20, '3201011111890020', 'Agus Setiawan', 'Laki-laki', '1989-11-11', '04', '02', 'Jl. Anggrek No. 08', 'SMA/SMK', 'Wiraswasta', 'Kawin', 4500000, 'Menengah', 'Aktif'),
(21, '3201016202920021', 'Yulia Kartika', 'Perempuan', '1992-02-22', '04', '02', 'Jl. Anggrek No. 08', 'D3', 'Karyawan Swasta', 'Kawin', 4800000, 'Menengah', 'Aktif'),
(22, '3201010909220022', 'Kirana Setiawan', 'Perempuan', '2022-09-09', '04', '02', 'Jl. Anggrek No. 08', 'Belum Sekolah', 'Belum/Tidak Bekerja', 'Belum Kawin', 0, 'Menengah', 'Aktif'),
(23, '3201013004790023', 'Joko Susilo', 'Laki-laki', '1979-04-30', '05', '02', 'Jl. Dahlia No. 01', 'SMP', 'Buruh', 'Cerai Hidup', 2200000, 'Pra-Sejahtera', 'Aktif'),
(24, '3201014106830024', 'Maya Sari', 'Perempuan', '1983-06-01', '05', '02', 'Jl. Dahlia No. 06', 'S1', 'Wiraswasta', 'Kawin', 11000000, 'Mampu', 'Aktif'),
(25, '3201011609800025', 'Arif Rahman', 'Laki-laki', '1980-09-16', '05', '02', 'Jl. Dahlia No. 06', 'S2/S3', 'PNS/ASN', 'Kawin', 9200000, 'Mampu', 'Aktif'),
(26, '3201015311610026', 'Sulastri', 'Perempuan', '1961-11-13', '05', '02', 'Jl. Dahlia No. 10', 'SMP', 'Belum/Tidak Bekerja', 'Cerai Mati', 950000, 'Pra-Sejahtera', 'Aktif'),
(27, '3201012808980027', 'Fajar Nugroho', 'Laki-laki', '1998-08-28', '01', '01', 'Jl. Melati No. 22', 'S1', 'Karyawan Swasta', 'Belum Kawin', 6100000, 'Menengah', 'Pindah'),
(28, '3201010402690028', 'Taufik Hidayat', 'Laki-laki', '1969-02-04', '04', '02', 'Jl. Anggrek No. 15', 'SMA/SMK', 'Wiraswasta', 'Kawin', 5200000, 'Menengah', 'Aktif');

INSERT OR IGNORE INTO laporan_warga (
    id, kode_laporan, warga_id, judul, kategori, rt, rw, prioritas, status, deskripsi, tanggal_laporan, tanggal_selesai
) VALUES
(1, 'LAP-2026-001', 1, 'Lampu Jalan Mati di Pertigaan Melati', 'Infrastruktur', '01', '01', 'Tinggi', 'Selesai', 'Dua titik lampu PJU mati sejak tiga hari lalu sehingga jalan gelap pada malam hari.', '2026-07-04', '2026-07-07'),
(2, 'LAP-2026-002', 4, 'Pengajuan Bantuan Sembako Lansia & Pra-Sejahtera', 'Bantuan Sosial', '01', '01', 'Tinggi', 'Selesai', 'Pendataan ulang keluarga pra-sejahtera untuk penyaluran bantuan tahap III.', '2026-07-12', '2026-07-18'),
(3, 'LAP-2026-003', 8, 'Saluran Drainase Tersumbat Sampah Plastik', 'Kebersihan', '02', '01', 'Tinggi', 'Selesai', 'Selokan depan blok B tersumbat dan meluap saat hujan deras.', '2026-08-03', '2026-08-05'),
(4, 'LAP-2026-004', 12, 'Pengurusan Surat Pengantar Domisili', 'Administrasi', '03', '01', 'Rendah', 'Selesai', 'Permohonan surat pengantar RT/RW untuk pembaruan data KTP.', '2026-08-14', '2026-08-15'),
(5, 'LAP-2026-005', 13, 'Atap Pos Ronda Bocor Perlu Perbaikan', 'Infrastruktur', '03', '01', 'Sedang', 'Selesai', 'Beberapa genteng pos kamling RT 03 pecah terkena angin kencang.', '2026-08-22', '2026-08-29'),
(6, 'LAP-2026-006', 18, 'Permintaan Pemeriksaan Kesehatan Lansia Keliling', 'Kesehatan', '04', '02', 'Tinggi', 'Selesai', 'Mohon jadwal kunjungan kader posyandu lansia untuk cek tensi warga rentan.', '2026-09-02', '2026-09-06'),
(7, 'LAP-2026-007', 20, 'Penambahan Jadwal Pengangkutan Sampah', 'Kebersihan', '04', '02', 'Sedang', 'Selesai', 'Volume sampah rumah tangga meningkat di akhir pekan, mohon armada tambah hari Sabtu.', '2026-09-10', '2026-09-15'),
(8, 'LAP-2026-008', 23, 'Pengajuan KIP Anak Sekolah Kurang Mampu', 'Bantuan Sosial', '05', '02', 'Tinggi', 'Selesai', 'Verifikasi data keluarga untuk pengajuan bantuan pendidikan anak.', '2026-09-19', '2026-09-26'),
(9, 'LAP-2026-009', 6, 'Pohon Rawan Tumbang di Tepi Jalan Kenanga', 'Keamanan', '02', '01', 'Tinggi', 'Selesai', 'Dahan pohon besar mulai menyentuh kabel listrik, perlu pemangkasan segera.', '2026-10-05', '2026-10-08'),
(10, 'LAP-2026-010', 16, 'Perbaikan Jalan Berlubang Depan Gang Mawar', 'Infrastruktur', '03', '01', 'Tinggi', 'Diproses', 'Lubang cukup dalam membahayakan pengendara motor saat malam.', '2026-10-18', NULL),
(11, 'LAP-2026-011', 26, 'Fogging Nyamuk Demam Berdarah', 'Kesehatan', '05', '02', 'Tinggi', 'Selesai', 'Ditemukan 2 kasus gejala DBD di sekitar RT 05, warga mengusulkan fogging massal.', '2026-10-25', '2026-10-28'),
(12, 'LAP-2026-012', 19, 'Penerangan Gang Sempit RT 04 Kurang Terang', 'Keamanan', '04', '02', 'Sedang', 'Diproses', 'Usulan pemasangan lampu sensor gerak di lorong belakang RT 04.', '2026-11-04', NULL),
(13, 'LAP-2026-013', 24, 'Kerja Bakti Pembersihan Bak Sampah Komunal', 'Kebersihan', '05', '02', 'Sedang', 'Selesai', 'Perlu penggantian tutup bak sampah komunal yang sudah rusak.', '2026-11-11', '2026-11-14'),
(14, 'LAP-2026-014', 11, 'Pembaruan Data Kartu Keluarga', 'Administrasi', '02', '01', 'Rendah', 'Selesai', 'Pembaruan anggota keluarga baru lahir untuk pencatatan kependudukan.', '2026-11-20', '2026-11-21'),
(15, 'LAP-2026-015', 5, 'Bantuan Perbaikan Saluran Air Rumah Warga', 'Infrastruktur', '01', '01', 'Sedang', 'Diproses', 'Pipa pembuangan utama warga RT 01 mengalami kebocoran di sambungan.', '2026-12-02', NULL),
(16, 'LAP-2026-016', 28, 'Usulan Penambahan CCTV Portal RW 02', 'Keamanan', '04', '02', 'Sedang', 'Baru', 'Untuk meningkatkan keamanan keluar-masuk kendaraan malam hari.', '2026-12-10', NULL),
(17, 'LAP-2026-017', 14, 'Pendataan Penerima Subsidi Listrik/LPG', 'Bantuan Sosial', '03', '01', 'Tinggi', 'Baru', 'Memohon verifikasi ulang data DTKS untuk keluarga berpenghasilan rendah.', '2026-12-15', NULL),
(18, 'LAP-2026-018', 21, 'Penumpukan Sampah Liar di Lahan Kosong', 'Kebersihan', '04', '02', 'Tinggi', 'Diproses', 'Ada pembuangan sampah liar di lahan kosong ujung Jl. Anggrek.', '2026-12-20', NULL),
(19, 'LAP-2026-019', 2, 'Permohonan Layanan Posyandu Balita Tambahan', 'Kesehatan', '01', '01', 'Rendah', 'Baru', 'Penambahan vitamin dan penimbangan balita untuk awal tahun.', '2026-12-24', NULL),
(20, 'LAP-2026-020', 27, 'Laporan Permohonan Surat Pindah Keluar', 'Administrasi', '01', '01', 'Rendah', 'Ditolak', 'Berkas fotokopi KK belum dilampirkan saat pengajuan awal.', '2026-12-26', '2026-12-27');
