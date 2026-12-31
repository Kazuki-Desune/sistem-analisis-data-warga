"""Database initialization, CRUD operations, and analytics queries."""

from __future__ import annotations

import csv
import io
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DEFAULT_DB_PATH = DB_DIR / "warga.db"
SCHEMA_PATH = DB_DIR / "schema.sql"
SEED_PATH = DB_DIR / "seed.sql"

VALID_GENDER = {"Laki-laki", "Perempuan"}
VALID_EDUCATION = {"Belum Sekolah", "SD", "SMP", "SMA/SMK", "D3", "S1", "S2/S3"}
VALID_MARITAL = {"Belum Kawin", "Kawin", "Cerai Hidup", "Cerai Mati"}
VALID_ECONOMY = {"Mampu", "Menengah", "Pra-Sejahtera"}
VALID_RESIDENT_STATUS = {"Aktif", "Pindah", "Meninggal"}

VALID_REPORT_CATEGORY = {
    "Infrastruktur",
    "Kebersihan",
    "Keamanan",
    "Bantuan Sosial",
    "Administrasi",
    "Kesehatan",
}
VALID_PRIORITY = {"Rendah", "Sedang", "Tinggi"}
VALID_REPORT_STATUS = {"Baru", "Diproses", "Selesai", "Ditolak"}


@contextmanager
def get_connection(db_path: Path = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection and always close it cleanly on exit."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DEFAULT_DB_PATH, seed_if_empty: bool = True) -> None:
    """Initialize database schema and optionally load initial seed data."""
    with get_connection(db_path) as conn:
        schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(schema_sql)

        if seed_if_empty:
            warga_count = conn.execute("SELECT COUNT(*) FROM warga").fetchone()[0]
            if warga_count == 0 and SEED_PATH.exists():
                seed_sql = SEED_PATH.read_text(encoding="utf-8")
                conn.executescript(seed_sql)
        conn.commit()


def _calculate_age(birth_date_str: str, reference_date: date | None = None) -> int | None:
    """Calculate age in full years from YYYY-MM-DD birth date."""
    try:
        dob = datetime.strptime(birth_date_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None
    ref = reference_date or date.today()
    age = ref.year - dob.year - ((ref.month, ref.day) < (dob.month, dob.day))
    return max(age, 0)


def _age_group(age: int | None) -> str:
    """Map numeric age into demographic age brackets."""
    if age is None:
        return "Tidak Diketahui"
    if age < 12:
        return "Anak (<12 th)"
    if age < 18:
        return "Remaja (12-17 th)"
    if age <= 35:
        return "Dewasa Muda (18-35 th)"
    if age <= 59:
        return "Dewasa (36-59 th)"
    return "Lansia (60+ th)"


def _normalize_rt_rw(value: str) -> str:
    """Pad single-digit RT/RW values to two digits (e.g. '1' -> '01')."""
    cleaned = str(value).strip()
    if cleaned.isdigit() and len(cleaned) == 1:
        return f"0{cleaned}"
    return cleaned


def validate_warga_payload(data: dict[str, Any], partial: bool = False) -> dict[str, Any]:
    """Validate and normalize resident payload."""
    required = [
        "nik",
        "nama_lengkap",
        "jenis_kelamin",
        "tanggal_lahir",
        "rt",
        "rw",
        "alamat",
        "pendidikan",
        "pekerjaan",
        "status_perkawinan",
        "penghasilan_bulanan",
        "status_ekonomi",
    ]
    cleaned: dict[str, Any] = {}

    if not partial:
        missing = [field for field in required if field not in data or str(data[field]).strip() == ""]
        if missing:
            raise ValueError(f"Field wajib belum diisi: {', '.join(missing)}")

    if "nik" in data:
        nik = str(data["nik"]).strip()
        if not nik.isdigit() or len(nik) != 16:
            raise ValueError("NIK harus berupa 16 digit angka.")
        cleaned["nik"] = nik

    if "nama_lengkap" in data:
        nama = str(data["nama_lengkap"]).strip()
        if len(nama) < 2:
            raise ValueError("Nama lengkap minimal 2 karakter.")
        cleaned["nama_lengkap"] = nama

    if "jenis_kelamin" in data:
        jk = str(data["jenis_kelamin"]).strip()
        if jk not in VALID_GENDER:
            raise ValueError("Jenis kelamin harus 'Laki-laki' atau 'Perempuan'.")
        cleaned["jenis_kelamin"] = jk

    if "tanggal_lahir" in data:
        tgl = str(data["tanggal_lahir"]).strip()
        try:
            datetime.strptime(tgl, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Format tanggal lahir harus YYYY-MM-DD.") from exc
        cleaned["tanggal_lahir"] = tgl

    if "rt" in data:
        rt = _normalize_rt_rw(data["rt"])
        if not rt:
            raise ValueError("RT tidak boleh kosong.")
        cleaned["rt"] = rt

    if "rw" in data:
        rw = _normalize_rt_rw(data["rw"])
        if not rw:
            raise ValueError("RW tidak boleh kosong.")
        cleaned["rw"] = rw

    if "alamat" in data:
        alamat = str(data["alamat"]).strip()
        if not alamat:
            raise ValueError("Alamat tidak boleh kosong.")
        cleaned["alamat"] = alamat

    if "pendidikan" in data:
        pendidikan = str(data["pendidikan"]).strip()
        if pendidikan not in VALID_EDUCATION:
            raise ValueError(f"Pendidikan tidak valid. Pilihan: {', '.join(sorted(VALID_EDUCATION))}")
        cleaned["pendidikan"] = pendidikan

    if "pekerjaan" in data:
        pekerjaan = str(data["pekerjaan"]).strip()
        if not pekerjaan:
            raise ValueError("Pekerjaan tidak boleh kosong.")
        cleaned["pekerjaan"] = pekerjaan

    if "status_perkawinan" in data:
        sp = str(data["status_perkawinan"]).strip()
        if sp not in VALID_MARITAL:
            raise ValueError(f"Status perkawinan tidak valid. Pilihan: {', '.join(sorted(VALID_MARITAL))}")
        cleaned["status_perkawinan"] = sp

    if "penghasilan_bulanan" in data:
        try:
            income = int(data["penghasilan_bulanan"])
        except (TypeError, ValueError) as exc:
            raise ValueError("Penghasilan bulanan harus berupa angka.") from exc
        if income < 0:
            raise ValueError("Penghasilan bulanan tidak boleh negatif.")
        cleaned["penghasilan_bulanan"] = income

    if "status_ekonomi" in data:
        se = str(data["status_ekonomi"]).strip()
        if se not in VALID_ECONOMY:
            raise ValueError(f"Status ekonomi tidak valid. Pilihan: {', '.join(sorted(VALID_ECONOMY))}")
        cleaned["status_ekonomi"] = se

    if "status_kependudukan" in data:
        sk = str(data["status_kependudukan"]).strip()
        if sk not in VALID_RESIDENT_STATUS:
            raise ValueError(f"Status kependudukan tidak valid. Pilihan: {', '.join(sorted(VALID_RESIDENT_STATUS))}")
        cleaned["status_kependudukan"] = sk
    elif not partial:
        cleaned["status_kependudukan"] = "Aktif"

    return cleaned


def validate_laporan_payload(data: dict[str, Any], partial: bool = False) -> dict[str, Any]:
    """Validate and normalize citizen report payload."""
    required = ["judul", "kategori", "rt", "rw", "prioritas", "deskripsi"]
    cleaned: dict[str, Any] = {}

    if not partial:
        missing = [field for field in required if field not in data or str(data[field]).strip() == ""]
        if missing:
            raise ValueError(f"Field wajib laporan belum diisi: {', '.join(missing)}")

    if "warga_id" in data:
        raw_wid = data["warga_id"]
        if raw_wid in (None, "", 0, "0"):
            cleaned["warga_id"] = None
        else:
            try:
                cleaned["warga_id"] = int(raw_wid)
            except (TypeError, ValueError) as exc:
                raise ValueError("warga_id harus berupa angka.") from exc

    if "judul" in data:
        judul = str(data["judul"]).strip()
        if len(judul) < 4:
            raise ValueError("Judul laporan minimal 4 karakter.")
        cleaned["judul"] = judul

    if "kategori" in data:
        kat = str(data["kategori"]).strip()
        if kat not in VALID_REPORT_CATEGORY:
            raise ValueError(f"Kategori tidak valid. Pilihan: {', '.join(sorted(VALID_REPORT_CATEGORY))}")
        cleaned["kategori"] = kat

    if "rt" in data:
        cleaned["rt"] = _normalize_rt_rw(data["rt"])

    if "rw" in data:
        cleaned["rw"] = _normalize_rt_rw(data["rw"])

    if "prioritas" in data:
        prio = str(data["prioritas"]).strip()
        if prio not in VALID_PRIORITY:
            raise ValueError("Prioritas harus Rendah, Sedang, atau Tinggi.")
        cleaned["prioritas"] = prio

    if "status" in data:
        st = str(data["status"]).strip()
        if st not in VALID_REPORT_STATUS:
            raise ValueError("Status laporan tidak valid.")
        cleaned["status"] = st
    elif not partial:
        cleaned["status"] = "Baru"

    if "deskripsi" in data:
        desc = str(data["deskripsi"]).strip()
        if len(desc) < 5:
            raise ValueError("Deskripsi laporan minimal 5 karakter.")
        cleaned["deskripsi"] = desc

    if "tanggal_laporan" in data and str(data["tanggal_laporan"]).strip():
        tgl = str(data["tanggal_laporan"]).strip()
        try:
            datetime.strptime(tgl, "%Y-%m-%d")
        except ValueError as exc:
            raise ValueError("Format tanggal_laporan harus YYYY-MM-DD.") from exc
        cleaned["tanggal_laporan"] = tgl
    elif not partial:
        cleaned["tanggal_laporan"] = date.today().isoformat()

    if "tanggal_selesai" in data:
        raw_end = data["tanggal_selesai"]
        if raw_end in (None, ""):
            cleaned["tanggal_selesai"] = None
        else:
            tgl_end = str(raw_end).strip()
            try:
                datetime.strptime(tgl_end, "%Y-%m-%d")
            except ValueError as exc:
                raise ValueError("Format tanggal_selesai harus YYYY-MM-DD.") from exc
            cleaned["tanggal_selesai"] = tgl_end

    return cleaned


def list_warga(
    db_path: Path = DEFAULT_DB_PATH,
    search: str = "",
    rt: str = "",
    rw: str = "",
    status_ekonomi: str = "",
    status_kependudukan: str = "",
) -> list[dict[str, Any]]:
    """Return filtered resident records enriched with computed age."""
    query = "SELECT * FROM warga WHERE 1=1"
    params: list[Any] = []

    if search.strip():
        like = f"%{search.strip()}%"
        query += " AND (nama_lengkap LIKE ? OR nik LIKE ? OR alamat LIKE ? OR pekerjaan LIKE ?)"
        params.extend([like, like, like, like])
    if rt.strip():
        query += " AND rt = ?"
        params.append(_normalize_rt_rw(rt))
    if rw.strip():
        query += " AND rw = ?"
        params.append(_normalize_rt_rw(rw))
    if status_ekonomi.strip():
        query += " AND status_ekonomi = ?"
        params.append(status_ekonomi.strip())
    if status_kependudukan.strip():
        query += " AND status_kependudukan = ?"
        params.append(status_kependudukan.strip())

    query += " ORDER BY rt ASC, nama_lengkap ASC"

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()

    results = []
    for row in rows:
        item = dict(row)
        age = _calculate_age(item["tanggal_lahir"])
        item["usia"] = age
        item["kelompok_usia"] = _age_group(age)
        results.append(item)
    return results


def create_warga(data: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Insert a new resident record."""
    cleaned = validate_warga_payload(data, partial=False)
    columns = ", ".join(cleaned.keys())
    placeholders = ", ".join("?" for _ in cleaned)

    with get_connection(db_path) as conn:
        try:
            cur = conn.execute(
                f"INSERT INTO warga ({columns}) VALUES ({placeholders})",
                list(cleaned.values()),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("NIK sudah terdaftar di database.") from exc

        row = conn.execute("SELECT * FROM warga WHERE id = ?", (cur.lastrowid,)).fetchone()
    item = dict(row)
    item["usia"] = _calculate_age(item["tanggal_lahir"])
    item["kelompok_usia"] = _age_group(item["usia"])
    return item


def update_warga(warga_id: int, data: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    """Update an existing resident record."""
    cleaned = validate_warga_payload(data, partial=True)
    if not cleaned:
        raise ValueError("Tidak ada data yang diperbarui.")

    assignments = ", ".join(f"{col} = ?" for col in cleaned)
    params = [*cleaned.values(), warga_id]

    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT id FROM warga WHERE id = ?", (warga_id,)).fetchone()
        if not existing:
            return None
        try:
            conn.execute(f"UPDATE warga SET {assignments} WHERE id = ?", params)
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("NIK sudah digunakan oleh warga lain.") from exc
        row = conn.execute("SELECT * FROM warga WHERE id = ?", (warga_id,)).fetchone()
    item = dict(row)
    item["usia"] = _calculate_age(item["tanggal_lahir"])
    item["kelompok_usia"] = _age_group(item["usia"])
    return item


def delete_warga(warga_id: int, db_path: Path = DEFAULT_DB_PATH) -> bool:
    """Delete a resident record by ID."""
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM warga WHERE id = ?", (warga_id,))
        conn.commit()
        return cur.rowcount > 0


def list_laporan(
    db_path: Path = DEFAULT_DB_PATH,
    search: str = "",
    kategori: str = "",
    status: str = "",
    prioritas: str = "",
    rt: str = "",
    rw: str = "",
) -> list[dict[str, Any]]:
    """Return filtered citizen reports joined with reporter name."""
    query = """
        SELECT l.*, w.nama_lengkap AS nama_pelapor, w.nik AS nik_pelapor
        FROM laporan_warga l
        LEFT JOIN warga w ON l.warga_id = w.id
        WHERE 1=1
    """
    params: list[Any] = []

    if search.strip():
        like = f"%{search.strip()}%"
        query += " AND (l.judul LIKE ? OR l.kode_laporan LIKE ? OR l.deskripsi LIKE ? OR w.nama_lengkap LIKE ?)"
        params.extend([like, like, like, like])
    if kategori.strip():
        query += " AND l.kategori = ?"
        params.append(kategori.strip())
    if status.strip():
        query += " AND l.status = ?"
        params.append(status.strip())
    if prioritas.strip():
        query += " AND l.prioritas = ?"
        params.append(prioritas.strip())
    if rt.strip():
        query += " AND l.rt = ?"
        params.append(_normalize_rt_rw(rt))
    if rw.strip():
        query += " AND l.rw = ?"
        params.append(_normalize_rt_rw(rw))

    query += " ORDER BY l.tanggal_laporan DESC, l.id DESC"

    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def _generate_report_code(conn: sqlite3.Connection, tanggal_laporan: str) -> str:
    """Generate unique report code such as LAP-2026-021."""
    year = tanggal_laporan[:4]
    prefix = f"LAP-{year}-"
    rows = conn.execute(
        "SELECT kode_laporan FROM laporan_warga WHERE kode_laporan LIKE ?",
        (f"{prefix}%",),
    ).fetchall()
    max_num = 0
    for r in rows:
        parts = str(r["kode_laporan"]).split("-")
        if len(parts) == 3 and parts[2].isdigit():
            max_num = max(max_num, int(parts[2]))
    return f"{prefix}{max_num + 1:03d}"


def create_laporan(data: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Insert a new citizen report."""
    cleaned = validate_laporan_payload(data, partial=False)

    with get_connection(db_path) as conn:
        if cleaned.get("warga_id") is not None:
            exists = conn.execute("SELECT id FROM warga WHERE id = ?", (cleaned["warga_id"],)).fetchone()
            if not exists:
                raise ValueError("Pelapor (warga_id) tidak ditemukan di database.")

        cleaned["kode_laporan"] = _generate_report_code(conn, cleaned["tanggal_laporan"])
        if cleaned.get("status") in {"Selesai", "Ditolak"} and not cleaned.get("tanggal_selesai"):
            cleaned["tanggal_selesai"] = date.today().isoformat()

        columns = ", ".join(cleaned.keys())
        placeholders = ", ".join("?" for _ in cleaned)
        cur = conn.execute(
            f"INSERT INTO laporan_warga ({columns}) VALUES ({placeholders})",
            list(cleaned.values()),
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT l.*, w.nama_lengkap AS nama_pelapor, w.nik AS nik_pelapor
            FROM laporan_warga l
            LEFT JOIN warga w ON l.warga_id = w.id
            WHERE l.id = ?
            """,
            (cur.lastrowid,),
        ).fetchone()
    return dict(row)


def update_laporan(laporan_id: int, data: dict[str, Any], db_path: Path = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    """Update a citizen report status or details."""
    cleaned = validate_laporan_payload(data, partial=True)
    if not cleaned:
        raise ValueError("Tidak ada data laporan yang diperbarui.")

    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT * FROM laporan_warga WHERE id = ?", (laporan_id,)).fetchone()
        if not existing:
            return None

        if cleaned.get("warga_id") is not None:
            exists = conn.execute("SELECT id FROM warga WHERE id = ?", (cleaned["warga_id"],)).fetchone()
            if not exists:
                raise ValueError("Pelapor (warga_id) tidak ditemukan.")

        new_status = cleaned.get("status", existing["status"])
        if new_status in {"Selesai", "Ditolak"} and "tanggal_selesai" not in cleaned and not existing["tanggal_selesai"]:
            cleaned["tanggal_selesai"] = date.today().isoformat()
        elif new_status in {"Baru", "Diproses"} and "tanggal_selesai" not in cleaned:
            cleaned["tanggal_selesai"] = None

        assignments = ", ".join(f"{col} = ?" for col in cleaned)
        conn.execute(
            f"UPDATE laporan_warga SET {assignments} WHERE id = ?",
            [*cleaned.values(), laporan_id],
        )
        conn.commit()
        row = conn.execute(
            """
            SELECT l.*, w.nama_lengkap AS nama_pelapor, w.nik AS nik_pelapor
            FROM laporan_warga l
            LEFT JOIN warga w ON l.warga_id = w.id
            WHERE l.id = ?
            """,
            (laporan_id,),
        ).fetchone()
    return dict(row)


def delete_laporan(laporan_id: int, db_path: Path = DEFAULT_DB_PATH) -> bool:
    """Delete a citizen report by ID."""
    with get_connection(db_path) as conn:
        cur = conn.execute("DELETE FROM laporan_warga WHERE id = ?", (laporan_id,))
        conn.commit()
        return cur.rowcount > 0


def _count_by(items: list[dict[str, Any]], key: str) -> list[dict[str, Any]]:
    """Aggregate list of dicts by key descending by count."""
    counts: dict[str, int] = {}
    for item in items:
        label = str(item.get(key) or "Tidak Diketahui")
        counts[label] = counts.get(label, 0) + 1
    return [
        {"label": label, "count": count}
        for label, count in sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    ]


def get_analytics(
    db_path: Path = DEFAULT_DB_PATH,
    rt: str = "",
    rw: str = "",
) -> dict[str, Any]:
    """Compute comprehensive demographic and report analytics."""
    all_warga = list_warga(db_path=db_path, rt=rt, rw=rw)
    all_laporan = list_laporan(db_path=db_path, rt=rt, rw=rw)

    active_warga = [w for w in all_warga if w["status_kependudukan"] == "Aktif"]
    ages = [w["usia"] for w in active_warga if w["usia"] is not None]
    incomes = [w["penghasilan_bulanan"] for w in active_warga if w["penghasilan_bulanan"] > 0]

    laki_count = sum(1 for w in active_warga if w["jenis_kelamin"] == "Laki-laki")
    perempuan_count = sum(1 for w in active_warga if w["jenis_kelamin"] == "Perempuan")
    pra_sejahtera = sum(1 for w in active_warga if w["status_ekonomi"] == "Pra-Sejahtera")
    lansia_count = sum(1 for w in active_warga if (w["usia"] or 0) >= 60)

    age_order = [
        "Anak (<12 th)",
        "Remaja (12-17 th)",
        "Dewasa Muda (18-35 th)",
        "Dewasa (36-59 th)",
        "Lansia (60+ th)",
    ]
    age_map = {label: 0 for label in age_order}
    for w in active_warga:
        grp = w["kelompok_usia"]
        age_map[grp] = age_map.get(grp, 0) + 1
    distribusi_usia = [{"label": lbl, "count": age_map[lbl]} for lbl in age_order]

    rt_counts: dict[str, dict[str, Any]] = {}
    for w in active_warga:
        key = f"RT {w['rt']} / RW {w['rw']}"
        if key not in rt_counts:
            rt_counts[key] = {"label": key, "rt": w["rt"], "rw": w["rw"], "warga": 0, "pra_sejahtera": 0, "laporan": 0}
        rt_counts[key]["warga"] += 1
        if w["status_ekonomi"] == "Pra-Sejahtera":
            rt_counts[key]["pra_sejahtera"] += 1

    for l in all_laporan:
        key = f"RT {l['rt']} / RW {l['rw']}"
        if key not in rt_counts:
            rt_counts[key] = {"label": key, "rt": l["rt"], "rw": l["rw"], "warga": 0, "pra_sejahtera": 0, "laporan": 0}
        rt_counts[key]["laporan"] += 1

    distribusi_wilayah = sorted(rt_counts.values(), key=lambda x: (x["rw"], x["rt"]))

    total_laporan = len(all_laporan)
    selesai_count = sum(1 for l in all_laporan if l["status"] == "Selesai")
    diproses_count = sum(1 for l in all_laporan if l["status"] == "Diproses")
    baru_count = sum(1 for l in all_laporan if l["status"] == "Baru")
    ditolak_count = sum(1 for l in all_laporan if l["status"] == "Ditolak")
    prioritas_tinggi_aktif = sum(
        1 for l in all_laporan if l["prioritas"] == "Tinggi" and l["status"] in {"Baru", "Diproses"}
    )

    completion_rate = round((selesai_count / total_laporan) * 100, 1) if total_laporan else 0.0

    resolution_days: list[int] = []
    for l in all_laporan:
        if l["status"] == "Selesai" and l["tanggal_laporan"] and l["tanggal_selesai"]:
            try:
                start = datetime.strptime(l["tanggal_laporan"], "%Y-%m-%d").date()
                end = datetime.strptime(l["tanggal_selesai"], "%Y-%m-%d").date()
                diff = (end - start).days
                if diff >= 0:
                    resolution_days.append(diff)
            except ValueError:
                pass
    avg_resolution_days = round(sum(resolution_days) / len(resolution_days), 1) if resolution_days else 0.0

    monthly_map: dict[str, dict[str, Any]] = {}
    for l in all_laporan:
        ym = str(l["tanggal_laporan"])[:7]
        if ym not in monthly_map:
            monthly_map[ym] = {"bulan": ym, "total": 0, "selesai": 0}
        monthly_map[ym]["total"] += 1
        if l["status"] == "Selesai":
            monthly_map[ym]["selesai"] += 1
    tren_bulanan = sorted(monthly_map.values(), key=lambda x: x["bulan"])

    # Generate automatic insights
    insights: list[str] = []
    if active_warga:
        pra_pct = round((pra_sejahtera / len(active_warga)) * 100, 1)
        insights.append(
            f"Terdapat {len(active_warga)} warga aktif ({laki_count} laki-laki, {perempuan_count} perempuan) "
            f"dengan {pra_sejahtera} warga ({pra_pct}%) berkategori Pra-Sejahtera."
        )
    if distribusi_wilayah:
        top_wilayah = max(distribusi_wilayah, key=lambda x: x["laporan"])
        if top_wilayah["laporan"] > 0:
            insights.append(
                f"Wilayah dengan aktivitas laporan tertinggi adalah {top_wilayah['label']} "
                f"({top_wilayah['laporan']} laporan)."
            )
    laporan_kategori = _count_by(all_laporan, "kategori")
    if laporan_kategori:
        top_kat = laporan_kategori[0]
        insights.append(
            f"Kategori laporan paling dominan adalah {top_kat['label']} sebanyak {top_kat['count']} laporan "
            f"dari total {total_laporan} laporan."
        )
    if prioritas_tinggi_aktif > 0:
        insights.append(
            f"Perhatian: ada {prioritas_tinggi_aktif} laporan berprioritas Tinggi yang masih berstatus Baru/Diproses."
        )
    elif total_laporan > 0:
        insights.append("Seluruh laporan berprioritas Tinggi telah tertangani dengan baik.")

    with get_connection(db_path) as conn:
        rt_options = [r[0] for r in conn.execute("SELECT DISTINCT rt FROM warga ORDER BY rt").fetchall()]
        rw_options = [r[0] for r in conn.execute("SELECT DISTINCT rw FROM warga ORDER BY rw").fetchall()]

    return {
        "summary": {
            "total_warga_tercatat": len(all_warga),
            "total_warga_aktif": len(active_warga),
            "laki_laki": laki_count,
            "perempuan": perempuan_count,
            "rata_rata_usia": round(sum(ages) / len(ages), 1) if ages else 0.0,
            "lansia_count": lansia_count,
            "pra_sejahtera_count": pra_sejahtera,
            "rata_rata_penghasilan": round(sum(incomes) / len(incomes)) if incomes else 0,
            "total_laporan": total_laporan,
            "laporan_selesai": selesai_count,
            "laporan_diproses": diproses_count,
            "laporan_baru": baru_count,
            "laporan_ditolak": ditolak_count,
            "tingkat_penyelesaian": completion_rate,
            "rata_rata_hari_selesai": avg_resolution_days,
            "prioritas_tinggi_aktif": prioritas_tinggi_aktif,
        },
        "charts": {
            "distribusi_usia": distribusi_usia,
            "distribusi_wilayah": distribusi_wilayah,
            "status_ekonomi": _count_by(active_warga, "status_ekonomi"),
            "pendidikan": _count_by(active_warga, "pendidikan"),
            "pekerjaan": _count_by(active_warga, "pekerjaan"),
            "laporan_kategori": laporan_kategori,
            "laporan_status": _count_by(all_laporan, "status"),
            "laporan_prioritas": _count_by(all_laporan, "prioritas"),
            "tren_bulanan": tren_bulanan,
        },
        "insights": insights,
        "filters": {
            "rt_options": rt_options,
            "rw_options": rw_options,
        },
    }


def export_warga_csv(db_path: Path = DEFAULT_DB_PATH) -> str:
    """Export all resident records as CSV string."""
    rows = list_warga(db_path=db_path)
    buf = io.StringIO()
    fieldnames = [
        "id",
        "nik",
        "nama_lengkap",
        "jenis_kelamin",
        "tanggal_lahir",
        "usia",
        "rt",
        "rw",
        "alamat",
        "pendidikan",
        "pekerjaan",
        "status_perkawinan",
        "penghasilan_bulanan",
        "status_ekonomi",
        "status_kependudukan",
    ]
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    return buf.getvalue()


def export_laporan_csv(db_path: Path = DEFAULT_DB_PATH) -> str:
    """Export all citizen report records as CSV string."""
    rows = list_laporan(db_path=db_path)
    buf = io.StringIO()
    fieldnames = [
        "id",
        "kode_laporan",
        "judul",
        "kategori",
        "prioritas",
        "status",
        "rt",
        "rw",
        "nama_pelapor",
        "tanggal_laporan",
        "tanggal_selesai",
        "deskripsi",
    ]
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in fieldnames})
    return buf.getvalue()
