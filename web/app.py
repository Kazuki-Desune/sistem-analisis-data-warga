"""HTTP server and REST API for Sistem Analisis Laporan Data Warga."""

from __future__ import annotations

import argparse
import json
import mimetypes
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import db

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


class AppHandler(BaseHTTPRequestHandler):
    """REST API and static file request handler."""

    server_version = "SiDataWarga/1.0"

    @property
    def db_path(self) -> Path:
        return getattr(self.server, "db_path", db.DEFAULT_DB_PATH)

    def log_message(self, format: str, *args: Any) -> None:
        """Emit concise server logs unless silenced during tests."""
        if getattr(self.server, "quiet", False):
            return
        super().log_message(format, *args)

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_csv(self, filename: str, content: str) -> None:
        # Include UTF-8 BOM so Microsoft Excel renders Indonesian characters cleanly
        body = ("\ufeff" + content).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict[str, Any]:
        length_header = self.headers.get("Content-Length", "0")
        try:
            length = int(length_header)
        except ValueError as exc:
            raise ValueError("Content-Length tidak valid.") from exc
        if length <= 0:
            raise ValueError("Body JSON tidak boleh kosong.")
        if length > 1_048_576:
            raise ValueError("Ukuran payload terlalu besar (maksimal 1 MB).")
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("Format JSON tidak valid.") from exc
        if not isinstance(data, dict):
            raise ValueError("Payload JSON harus berupa object.")
        return data

    def _serve_static(self, req_path: str) -> None:
        rel_path = "index.html" if req_path in ("", "/") else req_path.lstrip("/")
        candidate = (STATIC_DIR / rel_path).resolve()
        static_root = STATIC_DIR.resolve()
        if static_root not in candidate.parents and candidate != static_root:
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Akses ditolak."})
            return
        if not candidate.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Halaman atau aset tidak ditemukan."})
            return

        content_type, _ = mimetypes.guess_type(str(candidate))
        if not content_type:
            content_type = "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"

        data = candidate.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        def param(name: str) -> str:
            return qs.get(name, [""])[0]

        try:
            if path == "/api/health":
                self._send_json(HTTPStatus.OK, {"status": "ok", "database": str(self.db_path.name)})
                return

            if path == "/api/analytics":
                data = db.get_analytics(db_path=self.db_path, rt=param("rt"), rw=param("rw"))
                self._send_json(HTTPStatus.OK, data)
                return

            if path == "/api/warga":
                items = db.list_warga(
                    db_path=self.db_path,
                    search=param("search"),
                    rt=param("rt"),
                    rw=param("rw"),
                    status_ekonomi=param("status_ekonomi"),
                    status_kependudukan=param("status_kependudukan"),
                )
                self._send_json(HTTPStatus.OK, {"items": items, "total": len(items)})
                return

            if path == "/api/laporan":
                items = db.list_laporan(
                    db_path=self.db_path,
                    search=param("search"),
                    kategori=param("kategori"),
                    status=param("status"),
                    prioritas=param("prioritas"),
                    rt=param("rt"),
                    rw=param("rw"),
                )
                self._send_json(HTTPStatus.OK, {"items": items, "total": len(items)})
                return

            if path == "/api/export/warga.csv":
                self._send_csv("data-warga.csv", db.export_warga_csv(self.db_path))
                return

            if path == "/api/export/laporan.csv":
                self._send_csv("laporan-warga.csv", db.export_laporan_csv(self.db_path))
                return

            if path.startswith("/api/"):
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint API tidak ditemukan."})
                return

            self._serve_static(path)
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            payload = self._read_json_body()
            if path == "/api/warga":
                created = db.create_warga(payload, db_path=self.db_path)
                self._send_json(HTTPStatus.CREATED, {"item": created, "message": "Data warga berhasil ditambahkan."})
                return
            if path == "/api/laporan":
                created = db.create_laporan(payload, db_path=self.db_path)
                self._send_json(HTTPStatus.CREATED, {"item": created, "message": "Laporan warga berhasil dibuat."})
                return
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint API tidak ditemukan."})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def _handle_update(self) -> None:
        path = urlparse(self.path).path
        warga_match = re.fullmatch(r"/api/warga/(\d+)", path)
        laporan_match = re.fullmatch(r"/api/laporan/(\d+)", path)

        try:
            payload = self._read_json_body()
            if warga_match:
                updated = db.update_warga(int(warga_match.group(1)), payload, db_path=self.db_path)
                if not updated:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Data warga tidak ditemukan."})
                    return
                self._send_json(HTTPStatus.OK, {"item": updated, "message": "Data warga berhasil diperbarui."})
                return

            if laporan_match:
                updated = db.update_laporan(int(laporan_match.group(1)), payload, db_path=self.db_path)
                if not updated:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Laporan warga tidak ditemukan."})
                    return
                self._send_json(HTTPStatus.OK, {"item": updated, "message": "Laporan warga berhasil diperbarui."})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint API tidak ditemukan."})
        except ValueError as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})

    def do_PUT(self) -> None:  # noqa: N802
        self._handle_update()

    def do_PATCH(self) -> None:  # noqa: N802
        self._handle_update()

    def do_DELETE(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        warga_match = re.fullmatch(r"/api/warga/(\d+)", path)
        laporan_match = re.fullmatch(r"/api/laporan/(\d+)", path)

        try:
            if warga_match:
                deleted = db.delete_warga(int(warga_match.group(1)), db_path=self.db_path)
                if not deleted:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Data warga tidak ditemukan."})
                    return
                self._send_json(HTTPStatus.OK, {"message": "Data warga berhasil dihapus."})
                return

            if laporan_match:
                deleted = db.delete_laporan(int(laporan_match.group(1)), db_path=self.db_path)
                if not deleted:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Laporan warga tidak ditemukan."})
                    return
                self._send_json(HTTPStatus.OK, {"message": "Laporan warga berhasil dihapus."})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint API tidak ditemukan."})
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: Path = db.DEFAULT_DB_PATH,
    quiet: bool = False,
) -> ThreadingHTTPServer:
    """Initialize SQLite DB and create configured HTTP server."""
    db.init_db(db_path=db_path, seed_if_empty=True)
    server = ThreadingHTTPServer((host, port), AppHandler)
    server.db_path = db_path  # type: ignore[attr-defined]
    server.quiet = quiet  # type: ignore[attr-defined]
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Server Web Analisis Laporan Data Warga")
    parser.add_argument("--host", default="127.0.0.1", help="Host address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port server (default: 8000)")
    parser.add_argument("--db", default=str(db.DEFAULT_DB_PATH), help="Path file database SQLite")
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port, db_path=Path(args.db))
    print(f"Server Analisis Data Warga berjalan di http://{args.host}:{args.port}")
    print(f"Database SQLite: {args.db}")
    print("Tekan Ctrl+C untuk menghentikan server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
