"""Unit and HTTP integration tests for SiData Warga."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import app  # noqa: E402
import db  # noqa: E402


class SiDataWargaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test_warga.db"
        self.server = app.create_server(host="127.0.0.1", port=0, db_path=self.db_path, quiet=True)
        self.port = self.server.server_address[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tmp_dir.cleanup()

    def _request(self, method: str, path: str, payload: dict | None = None) -> tuple[int, str]:
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = Request(
            f"{self.base_url}{path}",
            data=data,
            method=method,
            headers={"Content-Type": "application/json"} if payload is not None else {},
        )
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, resp.read().decode("utf-8")
        except HTTPError as err:
            try:
                return err.code, err.read().decode("utf-8")
            finally:
                err.close()

    def test_seed_and_analytics_endpoint(self) -> None:
        status, body = self._request("GET", "/api/analytics")
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data["summary"]["total_warga_tercatat"], 28)
        self.assertEqual(data["summary"]["total_warga_aktif"], 27)
        self.assertEqual(data["summary"]["total_laporan"], 20)
        self.assertGreater(len(data["insights"]), 0)
        self.assertIn("01", data["filters"]["rt_options"])

        status_rt, body_rt = self._request("GET", "/api/analytics?rt=01")
        self.assertEqual(status_rt, 200)
        rt_data = json.loads(body_rt)
        self.assertEqual(rt_data["summary"]["total_warga_aktif"], 5)

    def test_warga_crud_and_validation(self) -> None:
        # Invalid NIK
        bad_status, bad_body = self._request(
            "POST",
            "/api/warga",
            {
                "nik": "123",
                "nama_lengkap": "Test",
                "jenis_kelamin": "Laki-laki",
                "tanggal_lahir": "1995-01-01",
                "rt": "1",
                "rw": "1",
                "alamat": "Jl. Test",
                "pendidikan": "S1",
                "pekerjaan": "Guru",
                "status_perkawinan": "Belum Kawin",
                "penghasilan_bulanan": 4000000,
                "status_ekonomi": "Menengah",
            },
        )
        self.assertEqual(bad_status, 400)
        self.assertIn("NIK", json.loads(bad_body)["error"])

        # Create valid warga
        create_status, create_body = self._request(
            "POST",
            "/api/warga",
            {
                "nik": "3201019999990099",
                "nama_lengkap": "Surya Kencana",
                "jenis_kelamin": "Laki-laki",
                "tanggal_lahir": "1995-05-10",
                "rt": "2",
                "rw": "1",
                "alamat": "Jl. Kenanga No. 99",
                "pendidikan": "S1",
                "pekerjaan": "Guru",
                "status_perkawinan": "Kawin",
                "penghasilan_bulanan": 5000000,
                "status_ekonomi": "Menengah",
            },
        )
        self.assertEqual(create_status, 201)
        warga = json.loads(create_body)["item"]
        self.assertEqual(warga["rt"], "02")
        wid = warga["id"]

        # Update warga
        upd_status, upd_body = self._request("PUT", f"/api/warga/{wid}", {"pekerjaan": "Dosen"})
        self.assertEqual(upd_status, 200)
        self.assertEqual(json.loads(upd_body)["item"]["pekerjaan"], "Dosen")

        # Delete warga
        del_status, _ = self._request("DELETE", f"/api/warga/{wid}")
        self.assertEqual(del_status, 200)

    def test_laporan_crud_and_status_transition(self) -> None:
        create_status, create_body = self._request(
            "POST",
            "/api/laporan",
            {
                "judul": "Pipa Air Bocor",
                "kategori": "Infrastruktur",
                "rt": "1",
                "rw": "1",
                "prioritas": "Tinggi",
                "deskripsi": "Pipa air bersih bocor di depan rumah nomor 10.",
                "tanggal_laporan": "2026-12-28",
            },
        )
        self.assertEqual(create_status, 201)
        lap = json.loads(create_body)["item"]
        self.assertTrue(lap["kode_laporan"].startswith("LAP-2026-"))
        self.assertIsNone(lap["tanggal_selesai"])

        # Mark as Selesai -> sets tanggal_selesai automatically
        patch_status, patch_body = self._request("PATCH", f"/api/laporan/{lap['id']}", {"status": "Selesai"})
        self.assertEqual(patch_status, 200)
        updated = json.loads(patch_body)["item"]
        self.assertEqual(updated["status"], "Selesai")
        self.assertIsNotNone(updated["tanggal_selesai"])

        # Delete laporan
        del_status, _ = self._request("DELETE", f"/api/laporan/{lap['id']}")
        self.assertEqual(del_status, 200)

    def test_static_and_csv_exports(self) -> None:
        html_status, html_body = self._request("GET", "/")
        self.assertEqual(html_status, 200)
        self.assertIn("SiData Warga", html_body)

        csv_status, csv_body = self._request("GET", "/api/export/warga.csv")
        self.assertEqual(csv_status, 200)
        self.assertIn("nik,nama_lengkap", csv_body)
        self.assertIn("Budi Santoso", csv_body)

        lap_csv_status, lap_csv_body = self._request("GET", "/api/export/laporan.csv")
        self.assertEqual(lap_csv_status, 200)
        self.assertIn("kode_laporan,judul", lap_csv_body)
        self.assertIn("LAP-2026-001", lap_csv_body)


if __name__ == "__main__":
    unittest.main()
