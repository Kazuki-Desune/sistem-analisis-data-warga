"""Direct database unit tests (no network sockets required)."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import db  # noqa: E402


class DatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "unit_warga.db"
        db.init_db(db_path=self.db_path, seed_if_empty=True)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_analytics_and_filters(self) -> None:
        analytics = db.get_analytics(db_path=self.db_path)
        self.assertEqual(analytics["summary"]["total_warga_tercatat"], 28)
        self.assertEqual(analytics["summary"]["total_warga_aktif"], 27)
        self.assertEqual(analytics["summary"]["total_laporan"], 20)
        self.assertGreater(len(analytics["insights"]), 0)

        rt01 = db.get_analytics(db_path=self.db_path, rt="01")
        self.assertEqual(rt01["summary"]["total_warga_aktif"], 5)

    def test_warga_and_laporan_lifecycle(self) -> None:
        warga = db.create_warga(
            {
                "nik": "3201018888880088",
                "nama_lengkap": "Andi Wijaya",
                "jenis_kelamin": "Laki-laki",
                "tanggal_lahir": "1993-03-15",
                "rt": "2",
                "rw": "1",
                "alamat": "Jl. Kenanga No. 88",
                "pendidikan": "S1",
                "pekerjaan": "Wiraswasta",
                "status_perkawinan": "Kawin",
                "penghasilan_bulanan": 6000000,
                "status_ekonomi": "Menengah",
            },
            db_path=self.db_path,
        )
        self.assertEqual(warga["rt"], "02")
        updated_w = db.update_warga(warga["id"], {"pekerjaan": "Guru"}, db_path=self.db_path)
        self.assertIsNotNone(updated_w)
        self.assertEqual(updated_w["pekerjaan"], "Guru")

        lap = db.create_laporan(
            {
                "warga_id": warga["id"],
                "judul": "Perbaikan Lampu Gang",
                "kategori": "Infrastruktur",
                "rt": "02",
                "rw": "01",
                "prioritas": "Tinggi",
                "deskripsi": "Lampu gang padam sejak kemarin malam.",
                "tanggal_laporan": "2026-12-28",
            },
            db_path=self.db_path,
        )
        self.assertTrue(lap["kode_laporan"].startswith("LAP-2026-"))
        self.assertIsNone(lap["tanggal_selesai"])

        done = db.update_laporan(lap["id"], {"status": "Selesai"}, db_path=self.db_path)
        self.assertIsNotNone(done)
        self.assertIsNotNone(done["tanggal_selesai"])

        self.assertTrue(db.delete_laporan(lap["id"], db_path=self.db_path))
        self.assertTrue(db.delete_warga(warga["id"], db_path=self.db_path))

    def test_csv_exports(self) -> None:
        warga_csv = db.export_warga_csv(db_path=self.db_path)
        laporan_csv = db.export_laporan_csv(db_path=self.db_path)
        self.assertIn("Budi Santoso", warga_csv)
        self.assertIn("LAP-2026-001", laporan_csv)


if __name__ == "__main__":
    unittest.main()
